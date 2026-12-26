"""Blender 4.3.2 / run blender -b -t 6 -P geometry/build.py -- base final"""
import sys,random,math,bpy,bmesh
from pathlib import Path
from mathutils import Vector
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from blocks import *
name,mode=sys.argv[sys.argv.index('--')+1:][:2]
assert name in ('base','w13','w14','middle','w16','w17','revision') and mode in ('passes','final','preview','street','river')
shift={'base':0,'w13':1,'w14':2,'middle':3,'w16':4,'w17':5,'revision':6}[name]
inp=here.parent/'input'
inp.mkdir(exist_ok=True)
sc=bpy.context.scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
sc.render.engine='CYCLES'
sc.cycles.device='CPU'
sc.cycles.samples=1 if mode=='passes' else 4 if mode=='preview' else 12
sc.cycles.max_bounces=3
sc.cycles.diffuse_bounces=2
sc.cycles.use_denoising=False
sc.render.dither_intensity=0
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.color_depth='8'
sc.render.use_stamp=False
sc.render.use_file_extension=True
sc.view_settings.view_transform='Standard' if mode=='passes' else 'AgX'
if mode!='passes':sc.view_settings.look='AgX - Medium High Contrast'
bpy.ops.object.camera_add()
cam=sc.camera=bpy.context.object
cam.name='West Quay / fixed camera'
cam.data.type='ORTHO'
cam.data.ortho_scale=241
cam.data.clip_end=900
target=Vector((0,-7,7))
cam.location=target+Vector((94,-245,225))
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
def render(label,w):
    sc.render.resolution_x=w;sc.render.resolution_y=w*3//4
    sc.render.filepath=str(inp/('um_'+name+'_'+label+'.png'))
    bpy.ops.render.render(write_still=True)
def mesh(k,verts,faces,mat):
    me=bpy.data.meshes.new(k)
    me.from_pydata(verts,[],faces);me.update()
    ob=bpy.data.objects.new(k,me)
    sc.collection.objects.link(ob);me.materials.append(mat)
    return ob
buf={};mats={};group='Site'
def box(k,a,b,c,d,lo,hi):
    v,f=buf.setdefault((group,k),([],[]))
    u=len(v)
    v.extend([(x,y,z) for z in (lo,hi) for x,y in ((a,b),(c,b),(c,d),(a,d))])
    for poly in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
        f.append(tuple(u+i for i in poly))
def flush():
    for (g,k),(v,f) in buf.items():mesh(g+' / '+k,v,f,mats[k])
    buf.clear()
ctx=[(-134,-57,-96,-12,24),(-142,8,-98,58,28),(98,-52,144,-10,24),(97,8,142,54,18)]
for j,(x,X) in enumerate([(-139,-96),(-80,-27),(-14,22),(38,78),(96,140)]):
    ctx.extend([(x,71,X,96,[29,23,15,25,30][j]),(x,96,x+14,146,24),(x+20,112,X,142,21)])
B=blocks(shift)
if mode=='passes':
    for k in ('depth','white','black'):
        ma=mats[k]=bpy.data.materials.new(k)
        ma.use_nodes=True
        t=ma.node_tree;em=t.nodes.new('ShaderNodeEmission')
        t.links.new(em.outputs[0],t.nodes.get('Material Output').inputs['Surface'])
        v=1. if k=='white' else 0.
        em.inputs[0].default_value=(v,v,v,1)
        if k=='depth':
            info=t.nodes.new('ShaderNodeCameraData')
            curve=t.nodes.new('ShaderNodeMapRange')
            for i,x in enumerate((445.,235.,0.,1.)):curve.inputs[i+1].default_value=x
            t.links.new(info.outputs['View Z Depth'],curve.inputs[0]);t.links.new(curve.outputs[0],em.inputs[0])
    box('depth',-300,-66,300,250,-2,0)
    box('depth',-300,-300,300,-66,-2,-1)
    for x,y,X,Y,h in ctx:box('depth',x,y,X,Y,0,h)
    for group,wings in B.items():
        for x,y,X,Y,n in wings:box('depth',x,y,X,Y,0,n*H)
    flush()
    render('depth',1024)
    for ob in list(sc.objects):
        if ob.type=='MESH':ob.data.materials[0]=mats['white' if ob.name.startswith('B /') else 'black']
    render('mask',1024)
    raise SystemExit(0)
palette={'quay':'CDC7BB','walk':'E4DECF','ctx':'E1DCD0','street':'A8A7A2','water':'68989B','light':'F6F3E9','gray':'B7B4AB','lime':'E6DACA','red':'B14E2A','clay':'D06F40','glass':'526064','dark':'364348','olive':'819456','sage':'A3A871','tree':'658148','forest':'526B3F','wood':'966544','lawn':'ADB987','stone':'BBA590','roof':'D7D2C5'}
def color(h):return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
for k,rgb in palette.items():
    ma=mats[k]=bpy.data.materials.new(k)
    ma.use_nodes=True
    p=ma.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=color(rgb);ma.diffuse_color=color(rgb)
    p.inputs['Roughness'].default_value=.36 if k in ('glass','water') else .81
    if k=='water':
        t=ma.node_tree;n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1.5
        co=t.nodes.new('ShaderNodeTexCoord');bump=t.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.18;bump.inputs['Distance'].default_value=.043
        t.links.new(co.outputs['Object'],n.inputs[0]);t.links.new(n.outputs[0],bump.inputs['Height']);t.links.new(bump.outputs[0],p.inputs['Normal'])
world=sc.world
world.use_nodes=True
world.node_tree.nodes.get('Background').inputs[0].default_value=(.82,.88,1,1)
world.node_tree.nodes.get('Background').inputs[1].default_value=1.13
bpy.ops.object.light_add(type='SUN',location=(-105,-83,185))
sun=bpy.context.object;sun.data.energy=4.;sun.data.color=(1.0,.905,.795)
sun.data.angle=.15;sun.rotation_euler=(-sun.location).to_track_quat('-Z','Y').to_euler()
box('quay',-300,-66,300,300,-2,0)
box('water',-270,-210,260,-66,-2,-.98)
box('walk',-230,-66,230,-50,0,.07)
box('light',-230,-66.12,230,-65.5,-.55,.17)
for x in (-88.5,88.5):box('street',x-4.8,-56,x+4.8,270,0,.04)
for y in (0,62.2):box('street',-255,y-3.7,255,y+3.7,0,.048)
for x in range(-156,156,8):
    for y in (0,62.2):box('light',x,y-.07,x+3.2,y+.07,.048,.056)
for x,y,X,Y,h in ctx:box('ctx',x,y,X,Y,0,h)
for x in (-30,22):
    box('walk',x-1.5,-77,x+1.5,-65,-1.2,.06)
    box('wood',x-6,-79,x+9,-76,-1.2,.07)
    for j in (-5,8):box('dark',x+j,-79,x+j+.42,-78.6,-1,.52)
box('walk',-14,-70,12,-64,-1.2,.12)
for j in range(4):box('stone',-13,-70-j*.56,11,-69.4-j*.56,-1.3,.04-.22*j)
box('walk',-5.7,-54,5.7,61,0,.054)
for x,y,X,Y in PARKS:
    box('lawn',x,y,X,Y,0,.10)
    box('walk',x+2,y+2,X-2,Y-2,.1,.12)
    box('lawn',x+4,y+4,X-4,Y-4,.12,.17)
rand=random.Random(77)
for group,parts in B.items():
    for j,(x,y,X,Y,n) in enumerate(parts):
        z=n*H
        trim,band=('red','clay') if group=='B' else ('lime','light') if group!='C' else ('stone','lime')
        box('glass',x+.35,y+.35,X-.35,Y-.35,0,z-.15)
        for l in range(1,n+1):
            top=l*H
            box(band,x,y,X,Y,top-.49,top)
            box(trim,x-.075,y-.075,X+.075,Y+.075,top-.10,top+.05)
        for axis in [True,False]:
            low,up=(x,X) if axis else (y,Y)
            aa,bb=(y,Y) if axis else (x,X)
            bays=max(1,round((up-low)/3.2))
            for outer,direction in [(aa,1),(bb,-1)]:
                def pane(k,p,q,a,b,z1,z2):
                    u,v=sorted([outer+direction*a,outer+direction*b])
                    if axis:box(k,p,u,q,v,z1,z2)
                    else:box(k,u,p,v,q,z1,z2)
                pane(trim,low,up,0,.3,z,z+.38)
                for l in range(bays+1):
                    mid=low+.18+(up-low-.36)*l/bays
                    pane(trim,mid-.18,mid+.18,0,.55,0,z+.21)
                    if l==bays:continue
                    mid+=(up-low-.36)/bays/2
                    pane('dark',mid-.037,mid+.037,.285,.42,.12,z)
                    for fl in range(1,n):
                        if rand.random()<.29:pane('gray' if group!='B' else 'wood',mid-.68,mid+.75,.255,.314,fl*H,(fl+1)*H-.57)
        box('roof',x+.32,y+.32,X-.32,Y-.32,z,z+.065)
        if X-x>19:box('gray',x+4,y+4,x+10,y+7,z+.065,z+.82)
        else:box('gray',x+3,y+4,x+6,y+8,z+.065,z+.82)
        box('light',x+4.1,y+4.12,x+5.7,y+5.9,z+.82,z+.94)
group='Landscape'
rng=random.Random(2407)
def tree(x,y,sz):
    x+=rng.uniform(-.43,.43);y+=rng.uniform(-.43,.43)
    box('wood',x-.10,y-.10,x+.1,y+.1,.14,sz*.62)
    for j in range(3):
        r=sz*rng.uniform(.17,.27)
        X,Y,Z=x+rng.uniform(-.8,.8),y+rng.uniform(-.75,.75),sz*rng.uniform(.56,.82)
        bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1)
        bm.verts.index_update()
        v,f=buf.setdefault((group,rng.choice(['olive','sage','tree','forest','tree'])),([],[]));index=len(v)
        for point in bm.verts:
            u,w,h=point.co*r*rng.uniform(.85,1.16)
            v.append((X+u,Y+w,Z+1.27*h))
        for face in bm.faces:f.append(tuple(index+z.index for z in face.verts))
        bm.free()
for a,b,c,d in PARKS:
    for i in range(3):
        for j in range(3):tree(a+3+(c-a-6)*i/2,b+3+(d-b-6)*j/2,rng.uniform(5,10))
for i in range(-144,145,6):
    if abs(i)<15:continue
    tree(i,-55,rng.uniform(4.8,7.8))
    box('lawn',i-2.4,-57.1,i+2.4,-52.75,.07,.18)
    if i%12==0:box('wood',i-1.6,-58,i+1.6,-57.45,.1,.57)
for i in (-79,79):
    for y in range(-46,55,7):
        if abs(y)>5:tree(i,y,rng.uniform(6,9))
for i in range(70):
    x,y=rng.uniform(-82,82),rng.uniform(-64,-59)
    box('dark',x-.15,y-.14,x+.15,y+.14,.07,1.42)
    box('stone',x-.12,y-.12,x+.12,y+.12,1.42,1.71)
for x,y in [(-61,2),(-27,2),(17,-2),(50,2),(28,63),(-23,60)]:
    box('dark',x-2.12,y-.85,x+2.12,y+.85,.06,.87)
    box('light',x-2.15,y-.87,x+2.15,y+.87,.52,.91)
    box('glass',x-1.2,y-.8,x+1.26,y+.8,.91,1.4)
    box('light',x-1.2,y-.8,x+1.26,y+.8,1.4,1.49)
flush()
if mode=='river':
    # Survey station S2 on the water. Keep the verticals parallel.
    cam.name='S2 / river frontage'
    cam.data.type='PERSP'
    cam.data.lens=30
    cam.data.sensor_width=36
    cam.data.shift_y=.047
    cam.location=Vector((-25,-198,3.15))
    cam.rotation_euler=Vector((22,150,0)).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x=1944
    sc.render.resolution_y=864
    sc.cycles.samples=6
    sc.render.filepath=str(inp/('um_'+name+'_river.png'))
    bpy.ops.render.render(write_still=True)
    raise SystemExit(0)
if mode=='street':
    # Survey station S1 on the north pavement, looking due south.
    cam.name='S1 / crossing to the river'
    cam.data.type='PERSP'
    cam.data.lens=27
    cam.data.sensor_width=36
    cam.data.shift_y=.102
    cam.location=Vector((0,5,1.65))
    cam.rotation_euler=Vector((0,-1,0)).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x=1536
    sc.render.resolution_y=1024
    sc.cycles.samples=6
    sc.render.filepath=str(inp/('um_'+name+'_street.png'))
    bpy.ops.render.render(write_still=True)
    # Project actual, visible facade silhouettes including reveals and parapets.
    sc.view_settings.view_transform='Standard'
    sc.view_settings.look='None'
    sc.world.node_tree.nodes.get('Background').inputs[1].default_value=0.
    sc.cycles.samples=2
    for ob in list(sc.objects):
        if ob.type=='LIGHT':ob.hide_render=True
    for white in [False,True]:
        mat=bpy.data.materials.new('Street matte '+str(int(white)))
        mat.use_nodes=True
        nodes=mat.node_tree
        em=nodes.nodes.new('ShaderNodeEmission')
        em.inputs[0].default_value=(float(white),)*3+(1.,)
        nodes.links.new(em.outputs[0],nodes.nodes.get('Material Output').inputs[0])
        for ob in sc.objects:
            if ob.type=='MESH' and ob.name.startswith('B /')==white:ob.data.materials[0]=mat
    sc.render.filepath=str(inp/('um_'+name+'_street_mask.png'))
    bpy.ops.render.render(write_still=True)
    raise SystemExit(0)
if mode=='final':
    sc.render.filepath='//../input/um_'+name+'_model.png'
    bpy.ops.wm.save_as_mainfile(filepath=str(here/(name+'.blend')),compress=True)
render('model' if mode=='final' else 'preview',1792 if mode=='final' else 864)

