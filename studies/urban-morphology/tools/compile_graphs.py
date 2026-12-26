"""Rebuild the native UI and API graphs from ComfyUI 0.50.0 node types."""
from pathlib import Path
import json
P=Path(__file__).resolve().parents[1]
DB=json.loads((P/'tools/node_types.json').read_text(encoding='utf-8'))
def ref(num,slot=0):return [str(num),slot]
class Graph:
    def __init__(self):
        self.nodes=[];self.links=[];self.groups=[];self.api={}
    def zone(self,x,y,w,h,title,colour='#435f70'):
        self.groups.append(dict(id=len(self.groups)+1,title=title,bounding=[x,y,w,h],color=colour,font_size=24,flags={}))
    def n(self,idx,ty,title,x,y,w,h,/,**args):
        spec=DB[ty]
        assert set(spec['input']['required']).issubset(args),(ty,args)
        assert str(idx) not in self.api
        self.api[str(idx)]={'class_type':ty,'inputs':args,'_meta':{'title':title}}
        node=dict(id=idx,type=ty,pos=[x,y],size=[w,h],flags={},order=len(self.nodes),mode=0,inputs=[],outputs=[],title=title,properties={'Node name for S&R':ty,'cnr_id':'comfy-core'},widgets_values=[])
        def kind(k):return 'IMAGE' if k=='COMFY_MATCHTYPE_V3' else k
        for section in ['required','optional']:
            for name in spec['input_order'].get(section,[]):
                info=spec['input'][section][name]
                t=info[0];v=args.get(name)
                if t in ('STRING','INT','FLOAT','BOOLEAN','COMBO') or isinstance(t,list):
                    if v is not None:node['widgets_values'].append(v)
                    if len(info)>1 and isinstance(info[1],dict) and info[1].get('control_after_generate'):
                        node['widgets_values'].append('fixed')
                    continue
                inp={'name':name,'type':kind(t),'link':None}
                if v is not None:
                    out=next(n for n in self.nodes if n['id']==int(v[0]))['outputs'][v[1]]
                    l=len(self.links)+1
                    self.links.append([l,int(v[0]),v[1],idx,len(node['inputs']),kind(t)])
                    inp['link']=l;out['links'].append(l)
                node['inputs'].append(inp)
        for pos,t in enumerate(spec['output']):
            node['outputs'].append(dict(name=spec['output_name'][pos],type=kind(t),slot_index=pos,links=[]))
        if ty=='LoadImage':node['widgets_values'].append('image')
        if 'Loader' in ty or ty=='LoadImage':node.update(color='#22383f',bgcolor='#2e4549')
        if ty=='SaveImage':node.update(color='#412d24',bgcolor='#50352a')
        self.nodes.append(node)
        return ref(idx)
    def load(self,i,t,x,y,file,h=350):return self.n(i,'LoadImage',t,x,y,305,h,image='um_'+file+'.png')
    def save(self,i,t,x,y,src,file,h=355):return self.n(i,'SaveImage',t,x,y,342,h,images=src,filename_prefix='UrbanMorphology/'+file)
    def scale(self,i,t,x,y,src,width=512,height=384):return self.n(i,'ImageScale',t,x,y,265,143,image=src,upscale_method='area',width=width,height=height,crop='disabled')
    def done(self,name):
        ui=dict(last_node_id=max(n['id'] for n in self.nodes),last_link_id=len(self.links),nodes=self.nodes,links=self.links,groups=self.groups,config={},extra={'ds':{'scale':.36,'offset':[130,160]}},version=.4)
        for folder,d in (('api',self.api),('workflow',ui)):
            (P/folder/(name+'.json')).write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        print(name,len(ui['nodes']),len(ui['links']))

g=Graph();n=g.n
g.zone(0,10,674,940,'01    /    Fixed camera')
g.zone(702,10,770,940,'02    /    Material & depth','#715936')
g.zone(1502,10,712,940,'03    /    Controlled sampling')
g.zone(2244,10,400,940,'04    /    Review','#824934')
model=g.load(1,'01    /    Measured model',30,100,'base_model')
image=g.scale(2,'Model reference',377,175,model)
Z=g.load(3,'02    /    Camera depth',30,558,'base_depth')
depth=g.scale(4,'Depth reference',377,633,Z)
ckpt=n(5,'CheckpointLoaderSimple','Stable Diffusion 1.5',728,110,326,100,ckpt_name='v1-5-pruned-emaonly.safetensors')
lat=n(6,'VAEEncode','Original image latent',728,360,315,78,pixels=image,vae=ref(5,2))
txt=n(7,'CLIPTextEncode','Architectural brief',1095,100,344,242,clip=ref(5,1),text='architectural competition illustration, aerial architectural scale model of an urban waterfront masterplan, courtyard housing, pale limestone facades, subtle terracotta cladding, shaded recessed windows, trees in courtyards, light grey flat roofs, stone promenade, muted green river, Nordic daylight, precise architectural detail')
neg=n(8,'CLIPTextEncode','Exclusions',1095,414,344,146,clip=ref(5,1),text='text, watermark, label, signature, skyscraper, curved roof, noisy, distorted, busy, haze, bridge, clouds')
control=n(9,'ControlNetLoader','SD 1.5   /   Depth v1.1',728,742,321,95,control_net_name='control_v11f1p_sd15_depth_fp16.safetensors')
c=n(10,'ControlNetApplyAdvanced','Depth constraint',1095,650,344,222,positive=txt,negative=neg,control_net=control,image=depth,strength=.92,start_percent=0.,end_percent=.92,vae=ref(5,2))
sam=n(11,'KSampler','Fixed seed   /   2407',1540,258,307,325,model=ckpt,positive=c,negative=ref(10,1),latent_image=lat,seed=2407,steps=8,cfg=5.5,sampler_name='dpmpp_2m',scheduler='karras',denoise=.53)
result=n(12,'VAEDecode','Raw generation',1902,287,265,82,samples=sam,vae=ref(5,2))
g.save(13,'Review image',2272,98,result,'sd_base')
edge=n(14,'Canny','Depth discontinuities',1867,729,308,122,image=depth,low_threshold=.1,high_threshold=.25)
g.save(15,'Check edges',2272,550,edge,'edges_base')
g.done('01_depth_study')

g=Graph();n=g.n
for base,flag,y in [(0,'base',10),(10,'revision',514)]:
    g.zone(0,y,1760,470,'01    /    Original — 12 m' if not base else '02    /    Revision — 18 m','#456170' if not base else '#7b533d')
    a=g.load(base+1,'Model',32,y+84,flag+'_model')
    b=g.load(base+2,'Depth',377,y+84,flag+'_depth')
    d=g.scale(base+3,'Align image',723,y+91,a,1024,768)
    e=g.scale(base+4,'Align depth',723,y+284,b,1024,768)
    f=n(base+5,'Canny','Depth edges',1030,y+279,280,118,image=e,low_threshold=.10,high_threshold=.25)
    mix=n(base+6,'ImageBlend','Overlay',1030,y+84,280,135,image1=d,image2=f,blend_factor=.83,blend_mode='screen')
    g.save(base+7,'Check projection',1379,y+84,mix,'plate_'+flag)
g.done('00_projection')

g=Graph();n=g.n
g.zone(0,10,661,960,'01    /    Projected silhouettes')
g.zone(686,10,652,960,'02    /    Editable area','#7b5938')
g.zone(1364,10,668,960,'03    /    Feather & clip')
g.zone(2055,10,704,960,'04    /    Local edit','#715936')
g.zone(2786,10,405,960,'05    /    Audit','#854833')
m=[]
for offset,state,y in [(0,'base',95),(3,'revision',565)]:
    a=g.load(1+offset,state.title()+' silhouette',25,y,state+'_mask')
    b=g.scale(2+offset,'Register to view',364,y+2,a)
    m.append(n(3+offset,'ImageToMask','Read silhouette',364,y+218,265,93,image=b,channel='red'))
union=n(7,'MaskComposite','Union of both positions',715,242,272,163,destination=m[0],source=m[1],x=0,y=0,operation='add')
grow=n(8,'GrowMask','Extend by 12 px',1025,253,273,110,mask=union,expand=12,tapered_corners=True)
vis=n(9,'MaskToImage','Expanded mask',713,582,264,70,mask=grow)
blur=n(10,'ImageBlur','Soft boundary',1025,569,267,126,image=vis,blur_radius=7,sigma=3.)
soft=n(12,'ImageToMask','Alpha',1394,126,279,99,image=blur,channel='red')
threshold=n(13,'ThresholdMask','Remove alpha below 1%',1724,126,273,99,mask=soft,value=.01)
lock=n(14,'MaskComposite','Limit feather to the zone',1394,362,294,173,destination=soft,source=threshold,x=0,y=0,operation='multiply')
vis=n(15,'MaskToImage','Final edit mask',1723,401,273,72,mask=lock)
g.save(11,'Inspect mask',1634,581,vis,'area',335)
orig=g.load(19,'Original generation',2084,95,'sd_base')
edit=g.load(20,'Revised generation',2084,559,'sd_revision')
img=n(16,'ImageCompositeMasked','Apply local edit',2420,290,301,168,destination=orig,source=edit,mask=lock,x=0,y=0,resize_source=False)
diff=n(21,'ImageBlend','Absolute difference',2420,668,300,127,image1=orig,image2=img,blend_factor=1.,blend_mode='difference')
g.save(18,'Local result',2816,98,img,'locked')
g.save(17,'Difference',2816,550,diff,'delta')
g.done('02_local_revision')

g=Graph();n=g.n
g.zone(0,10,767,1030,'01    /    FLUX.2 Klein 4B')
g.zone(795,10,682,1030,'02    /    Image reference','#735938')
g.zone(1500,10,663,1030,'03    /    Distilled sampling')
g.zone(2191,10,400,1030,'04    /    Material study','#854833')
net=n(1,'UNETLoader','Klein 4B   /   Distilled',32,102,330,117,unet_name='flux-2-klein-4b-fp8.safetensors',weight_dtype='default')
te=n(2,'CLIPLoader','Qwen 3   /   4B',32,344,330,138,clip_name='qwen_3_4b_fp4_flux2.safetensors',type='flux2',device='default')
vae=n(3,'VAELoader','FLUX.2 autoencoder',398,557,331,103,vae_name='flux2-vae.safetensors')
a=g.load(4,'18 m   /   Revised model',32,620,'revision_model')
b=g.scale(5,'Image reference',409,807,a)
l=n(6,'VAEEncode','Reference latent',820,808,276,80,pixels=b,vae=vae)
p=n(7,'CLIPTextEncode','Edit instructions',395,110,336,328,clip=te,text='Photograph this exact architectural model as a real Nordic waterfront neighbourhood in the golden light of a clear October afternoon. Preserve the aerial camera, building footprints, flat roofs, open courtyards, promenade and piers. Subtle red brick on the front left, warm stone on the other blocks, deep window reveals, autumn trees, calm blue green water. No lettering.')
cond=n(8,'ReferenceLatent','Image-conditioned edit',833,315,292,95,conditioning=p,latent=l)
guider=n(9,'BasicGuider','Distilled guidance',1154,159,284,76,model=net,conditioning=cond)
noise=n(10,'RandomNoise','Fixed seed',1154,347,284,98,noise_seed=2407)
s=n(11,'KSamplerSelect','Solver',1154,533,284,88,sampler_name='euler')
sigmas=n(12,'Flux2Scheduler','FLUX.2 schedule',1154,695,284,140,steps=4,width=512,height=384)
em=n(13,'EmptyFlux2LatentImage','Target latent',1528,795,277,137,width=512,height=384,batch_size=1)
pred=n(14,'SamplerCustomAdvanced','Sample',1528,276,277,172,noise=noise,guider=guider,sampler=s,sigmas=sigmas,latent_image=em)
result=n(15,'VAEDecode','Decode edit',1851,386,270,87,samples=pred,vae=vae)
g.save(16,'Reference study',2220,278,result,'flux_revision')
g.done('03_flux_reference')

# The 18 m image provides the common context. Project both footprints from S1
# and substitute the narrower alternative only inside their feathered union.
g=Graph();n=g.n
g.zone(0,0,660,924,'01    /    Projected block B')
g.zone(692,0,682,924,'02    /    Footprint and reflections','#79543a')
g.zone(1406,0,706,924,'03    /    Limit the transition')
g.zone(0,957,1380,540,'04    /    Register the 12 m facade','#79543a')
g.zone(1406,957,706,540,'05    /    Fixed 18 m plate')
g.zone(2144,0,757,1497,'06    /    Review the substitution','#805337')
m=[]
for i,state,title,y in [(1,'base','12 m',97),(3,'revision','18 m',528)]:
    matte=g.load(i,title+'   /   B matte',26,y,state+'_street_mask',321)
    m.append(n(i+1,'ImageToMask',title+'   /   Coverage',372,y+84,248,90,image=matte,channel='red'))
union=n(5,'MaskComposite','B in either position',737,164,276,160,destination=m[0],source=m[1],x=0,y=0,operation='add')
apron=n(6,'SolidMask','Wet pavement   /   648 × 304',737,569,274,127,value=1.,width=648,height=304)
region=n(7,'MaskComposite','Include reflection zone',1060,179,282,172,destination=union,source=apron,x=888,y=720,operation='add')
grow=n(8,'GrowMask','12 px edge allowance',1060,470,280,112,mask=region,expand=12,tapered_corners=True)
vis=n(9,'MaskToImage','Show transition',1060,733,280,70,mask=grow)
blur=n(10,'ImageBlur','Soften the perimeter',1444,734,283,121,image=vis,blur_radius=10,sigma=4.)
soft=n(11,'ImageToMask','Alpha channel',1444,465,276,93,image=blur,channel='red')
cut=n(12,'ThresholdMask','Exclude values below 1%',1444,138,276,111,mask=soft,value=.01)
alpha=n(13,'MaskComposite','Protected background',1787,276,283,166,destination=soft,source=cut,x=0,y=0,operation='multiply')
vis=n(14,'MaskToImage','Inspect edit zone',1787,110,282,65,mask=alpha)
raw=g.load(15,'12 m   /   Image draft',29,1055,'street_narrow',389)
strip=n(16,'ImageCrop','Right side   /   x = 840',385,1098,265,153,image=raw,width=696,height=1024,x=840,y=0)
reg=n(17,'ImageScale','Fit to model   /   672 px',710,1098,267,156,image=strip,upscale_method='lanczos',width=672,height=1024,crop='disabled')
aligned=n(18,'ImageCompositeMasked','Anchor right at x = 864',1034,1098,312,169,destination=raw,source=reg,x=864,y=0,resize_source=False)
plate=g.load(19,'18 m   /   Fixed context',1440,1055,'street_open',389)
out=n(20,'ImageCompositeMasked','Insert 12 m alternative',1787,1098,293,168,destination=plate,source=aligned,mask=alpha,x=0,y=0,resize_source=False)
delta=n(21,'ImageBlend','Absolute RGB difference',2179,719,285,122,image1=plate,image2=out,blend_factor=1.,blend_mode='difference')
g.save(22,'Edit mask',2514,100,vis,'street_area',370)
g.save(23,'Pixel difference',2514,581,delta,'street_delta',370)
g.save(24,'12 m   /   Matched view',2514,1059,out,'street_matched',370)
g.done('04_street')


DB['WestQuayView']={
    'input_order':{'required':['reference','return_plate','opening']},
    'input':{'required':{'reference':['IMAGE'],'return_plate':['IMAGE'],
                         'opening':['INT',{'default':15,'min':12,'max':18,'step':1}]}},
    'output':['IMAGE','MASK','IMAGE'],'output_name':['View','Edit support','B depth']}

def daylight(g,opening):
    g.zone(0,10,380,960,'01   /   S1 source plates')
    src=g.load(1,'18 m   /   Long face',35,100,'daylight',362)
    tex=g.load(2,'12 m   /   Return',35,555,'return',362)
    g.zone(410,10,385,960,'02   /   Translate B','#714637')
    wall=g.n(3,'WestQuayView','Passage width in metres',445,192,310,145,reference=src,return_plate=tex,opening=opening)
    g.nodes[-1]['properties'].pop('cnr_id')
    return src,wall

g=Graph();n=g.n
src,wall=daylight(g,15)
vis=n(7,'MaskToImage','Support as RGB',445,512,310,85,mask=ref(3,1))
delta=n(9,'ImageBlend','Difference from source',445,735,310,139,image1=src,image2=wall,blend_factor=1.,blend_mode='difference')
g.zone(825,10,820,960,'03   /   Check the two planes','#466454')
g.save(4,'Street view',864,100,wall,'daylight_view',362)
g.save(5,'Edit support',1260,100,vis,'daylight_area',362)
g.save(6,'Inverse depth   /   B only',864,555,ref(3,2),'daylight_depth',362)
g.save(8,'RGB delta',1260,555,delta,'daylight_delta',362)
g.done('05_daylight')

g=Graph();n=g.n
src,wall=daylight(g,18)
crop=dict(x=1024,y=280,width=512,height=512)
image=n(4,'ImageCrop','Window study',450,440,302,160,image=wall,**crop)
depth=n(16,'ImageCrop','Depth crop',450,700,302,160,image=ref(3,2),**crop)
g.zone(825,10,770,960,'03   /   Test the cladding','#406359')
ckpt=n(5,'CheckpointLoaderSimple','SD 1.5',852,115,326,100,ckpt_name='v1-5-pruned-emaonly.safetensors')
lat=n(6,'VAEEncode','Window study',852,410,315,82,pixels=image,vae=ref(5,2))
txt=n(7,'CLIPTextEncode','Material',1196,112,362,226,clip=ref(5,1),text='architectural photograph, oblique street view of a contemporary residential building clad with dark weathered bronze metal window frames, dark green patinated copper rainscreen cladding, vertical standing seams, deep reveals, glass reflections, stone paving, soft overcast northern daylight, muted, detailed')
neg=n(8,'CLIPTextEncode','Exclusions',1196,430,362,156,clip=ref(5,1),text='text, watermark, render, red brick, terracotta, fantasy, car, figure, oversaturated, noise')
control=n(9,'ControlNetLoader','Depth v1.1',852,743,322,100,control_net_name='control_v11f1p_sd15_depth_fp16.safetensors')
c=n(10,'ControlNetApplyAdvanced','Inverse depth of B',1196,652,362,242,positive=txt,negative=neg,control_net=control,image=depth,strength=.85,start_percent=0.,end_percent=.90,vae=ref(5,2))
g.zone(1630,10,380,960,'04   /   Sample')
sam=n(11,'KSampler','Fixed seed   /   2407',1665,158,310,340,model=ckpt,positive=c,negative=ref(10,1),latent_image=lat,seed=2407,steps=10,cfg=5.5,sampler_name='dpmpp_2m',scheduler='karras',denoise=.49)
result=n(12,'VAEDecode','Raw generation',1665,655,310,90,samples=sam,vae=ref(5,2))
g.zone(2040,10,1160,960,'05   /   Inspect the crop','#755541')
for i,x,title,pixels,stem in [(14,2070,'01    /   Input',image,'base'),(15,2450,'02    /   Depth',depth,'depth'),(13,2828,'03    /   Sample',result,'test')]:
    g.save(i,title,x,220,pixels,'material_'+stem,476)
g.done('06_material')

