"""West Quay / ComfyUI 0.50.0. All requests go to the local loopback address."""
import argparse,hashlib,json,os,sys,time,uuid
from pathlib import Path
from http.client import HTTPConnection
from urllib.parse import urlencode
ROOT=Path(__file__).resolve().parents[1]
JOBS={
'daylight':('05_daylight',{'4':'daylight_view','5':'daylight_area','6':'daylight_depth','8':'daylight_delta'}),
'copper':('06_material',{'13':'copper_test','14':'copper_base','15':'copper_depth'}),
'material':('06_material',{'13':'material_test','14':'material_base','15':'material_depth'}),
'street':('04_street',{'22':'street_area','23':'street_delta','24':'street_matched'}),
'plates':('00_projection',{'7':'plate_base','17':'plate_revision'}),
'base':('01_depth_study',{'13':'sd_base','15':'edges_base'}),
'revision':('01_depth_study',{'13':'sd_revision','15':'edges_revision'}),
'no_depth':('01_depth_study',{'13':'sd_no_depth','15':'edges_no_depth'}),
'local':('02_local_revision',{'17':'delta','18':'locked','11':'area'}),
'flux':('03_flux_reference',{'16':'flux_revision'})}
def read(f):return json.loads(f.read_text(encoding='utf-8'))
def write(f,d):f.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def digest(b):return hashlib.sha256(b).hexdigest()
def request(route,data=None,mime='application/json',image=False):
    if isinstance(data,dict):data=json.dumps(data).encode()
    con=HTTPConnection('127.0.0.1',int(os.getenv('COMFY_PORT','8188')),timeout=120)
    try:
        con.request('POST' if data is not None else 'GET','/api/'+route,data,{'Content-Type':mime} if data is not None else {})
        r=con.getresponse();b=r.read()
        if r.status!=200:raise RuntimeError(str(r.status)+' '+b[:2300].decode(errors='replace'))
        return b if image else json.loads(b)
    finally:con.close()
def upload(path):
    token=uuid.uuid4().hex;b=path.read_bytes();name='um_'+digest(b)[:15]+'.png'
    data=(f'--{token}\r\nContent-Disposition: form-data; name="image"; filename="{name}"\r\nContent-Type: image/png\r\n\r\n').encode()+b+f'\r\n--{token}--\r\n'.encode()
    r=request('upload/image',data,'multipart/form-data; boundary='+token)
    return (r.get('subfolder','').strip('/')+'/'+r['name']).lstrip('/')
def health():
    d=request('system_stats')
    return {'version':d['system']['comfyui_version'],'device':d['devices'][0]['type']}
def check():
    catalog=request('object_info')
    result={'engine':health(),'graphs':{},'issues':[]}
    for f in sorted((ROOT/'api').glob('*.json')):
        g=read(f);missing=[]
        for node in g.values():
            typ=node['class_type']
            if typ not in catalog:missing.append(typ);continue
            fields=catalog[typ]['input']['required']
            for key,val in node['inputs'].items():
                if key in ('clip_name','unet_name','ckpt_name','control_net_name','vae_name'):
                    opts=fields[key]
                    names=opts[0] if isinstance(opts[0],list) else opts[1].get('options',[])
                    if val not in names:missing.append(val)
        result['graphs'][f.stem]={'node_count':len(g),'missing':missing}
        result['issues']+=missing
    return result
def graph(job,seed,folder):
    fn,outs=JOBS[job];api=read(ROOT/'api'/(fn+'.json'));ui=read(ROOT/'workflow'/(fn+'.json'))
    inputs={}
    for i,node in api.items():
        p=node['inputs'];t=node['class_type']
        widgets=next(z for z in ui['nodes'] if str(z['id'])==i)['widgets_values']
        if t=='LoadImage':
            name=p['image']
            if job in ('revision','no_depth'):name=name.replace('um_base_','um_revision_')
            src=ROOT/'input'/name
            if job=='local' and name.startswith('um_sd_') and (folder/name[3:]).is_file():src=folder/name[3:]
            p['image']=widgets[0]=upload(src)
            inputs[i]={'name':src.name,'sha256':digest(src.read_bytes())}
        if t=='ControlNetApplyAdvanced' and job=='no_depth':p['strength']=widgets[0]=0.
        if t=='KSampler':p['seed']=widgets[0]=seed
        if job=='copper' and t=='KSampler':p['denoise']=widgets[-1]=.72
        if t=='RandomNoise':p['noise_seed']=widgets[0]=seed
        if i in outs:p['filename_prefix']=widgets[0]='UrbanMorphology/'+outs[i]
    return api,ui,inputs
def submit(job,api,ui=None):
    payload={'prompt':api,'client_id':str(uuid.uuid4())}
    if ui:payload['extra_data']={'extra_pnginfo':{'workflow':ui}}
    start=time.monotonic()
    key=request('prompt',payload)['prompt_id']
    print(job,key,flush=True,file=sys.stderr)
    for _ in range(3600):
        entry=request('history/'+key).get(key)
        if entry:break
        time.sleep(1)
    else:raise TimeoutError('Review the queue. A timeout does not cancel a job.')
    if entry['status']['status_str']!='success':raise RuntimeError(str(entry['status'])[-2600:])
    return key,round(time.monotonic()-start,2),entry['outputs']
def png(entry):
    image=entry['images'][0]
    data=request('view?'+urlencode({k:image[k] for k in ('filename','subfolder','type')}),image=True)
    assert data.startswith(b'\x89PNG')
    return data
def execute(job,folder,seed=2407,opening=None):
    if not 0<=seed<=2**53-1:raise ValueError('Seed must be a nonnegative integer below 2^53')
    fn,outs=JOBS[job];folder.mkdir(parents=True,exist_ok=True)
    meta=health()
    api,ui,inputs=graph(job,seed,folder)
    if opening is not None:
        if job!='daylight' or opening not in range(12,19):raise ValueError(opening)
        api['3']['inputs']['opening']=opening
        next(n for n in ui['nodes'] if n['id']==3)['widgets_values'][0]=opening
    key,sec,out=submit(job,api,ui)
    r={'job':job,'graph':fn,'seed':seed if job not in ('local','plates','street','daylight') else None,'engine':meta,'prompt_id':key,'queue_to_completion_seconds':sec,'inputs':inputs,'artifacts':{}}
    if job=='daylight':r['width_m']=api['3']['inputs']['opening']
    for i,stem in outs.items():
        b=png(out[i]);name=stem+'.png';(folder/name).write_bytes(b);r['artifacts'][name]=digest(b)
    write(folder/(job+'.json'),r)
    return r
def run(stage,seed=2407):
    if stage=='check':return check()
    jobs={'pair':['base','revision','local'],'all':['plates','base','revision','local','no_depth','flux','street','daylight','material']}.get(stage,[stage])
    if any(job not in JOBS for job in jobs):raise ValueError(stage)
    path=ROOT/'runs'/(time.strftime('%Y%m%d_%H%M%S')+'_'+uuid.uuid4().hex[:6])
    outputs=[execute(job,path,seed) for job in jobs]
    return {'folder':str(path.relative_to(ROOT)),'jobs':outputs}
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('stage',choices=['check','pair','all',*JOBS])
    a.add_argument('--seed',type=int,default=2407)
    a.add_argument('--port',type=int,default=int(os.getenv('COMFY_PORT','8188')))
    args=a.parse_args()
    os.environ['COMFY_PORT']=str(args.port)
    print(json.dumps(run(args.stage,args.seed),indent=2))

