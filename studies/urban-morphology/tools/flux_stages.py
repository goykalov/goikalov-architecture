"""Optional two-process FLUX.2 runner for memory-limited systems. See README."""
import sys,shutil,argparse
from run import ROOT,read,write,request,submit,png,digest,health,upload,Path
def split(phase,instance,folder):
    filename='WestQuay_Preencoded.safetensors'
    api=read(ROOT/'api/03_flux_reference.json')
    if phase=='text':
        ops={k:api[k] for k in ('2','7')}
        ops['21']={'class_type':'SaveConditioning','inputs':{'conditioning':['7',0],'filename_prefix':'WestQuayCache/appearance'}}
    else:
        ops={k:v for k,v in api.items() if k not in ('2','7')}
        ops['21']={'class_type':'ConditioningLoader','inputs':{'conditioning_name':filename}}
        ops['8']['inputs']['conditioning']=['21',0]
        src=ROOT/'input'/ops['4']['inputs']['image']
        ops['4']['inputs']['image']=upload(src)
    folder.mkdir(exist_ok=True,parents=True)
    info=health()
    key,seconds,out=submit('flux_'+phase,ops)
    r=dict(job='flux_'+phase,prompt_id=key,engine=info,queue_to_completion_seconds=seconds,seed=2407 if phase=='image' else None)
    if phase=='text':
        f=max((instance/'output/WestQuayCache').glob('appearance*.safetensors'),key=lambda p:p.stat().st_mtime_ns)
        dest=instance/'models/embeddings'/filename
        r['conditioning_checksum']=digest(f.read_bytes())
        if dest.exists() and digest(dest.read_bytes())!=r['conditioning_checksum']:
            raise FileExistsError('Move your previous cache to a backup before retrying. '+str(dest))
        if not dest.exists():shutil.copyfile(f,dest)
    else:
        data=png(out['16'])
        (folder/'flux_revision.png').write_bytes(data)
        r['artifacts']={'flux_revision.png':digest(data)}
        r['inputs']={'4':{'name':src.name,'sha256':digest(src.read_bytes())}}
        ops['4']['inputs']['image']=src.name
    write(folder/('stage_'+phase+'.json'),ops)
    write(folder/('flux_'+phase+'.json'),r);print(r)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('stage',choices=['text','image'])
    a.add_argument('comfy_root',type=Path)
    args=a.parse_args()
    split(args.stage,args.comfy_root,ROOT/'runs/flux_stages')
