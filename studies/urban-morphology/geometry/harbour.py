"""Build the West Quay context from an OSM API 0.6 map.json extract.

python -m pip install "shapely>=2.1" pyproj rhino3dm==8.17.0
python studies/urban-morphology/geometry/harbour.py map.json
python render.py

The JSON snapshot is sufficient for normal offline website builds. No tile server,
place search or user metadata is used by the browser.
"""
import json
import math
import sys
from collections import Counter
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import rhino3dm as r
from pyproj import Transformer
from shapely import get_parts
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import polygonize, split, unary_union
from blocks import blocks, H

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / 'dist/work/urban-morphology'
SOURCE = 'https://api.openstreetmap.org/api/0.6/map.json?bbox=30.220,59.924,30.255,59.934'
CREDIT = '© OpenStreetMap contributors · https://www.openstreetmap.org/copyright'
LICENSE = 'https://opendatacommons.org/licenses/odbl/1-0/'
FRAME = '+proj=aeqd +lat_0=59.929 +lon_0=30.2375 +datum=WGS84 +units=m +no_defs'
WINDOW = box(-320, -320, 320, 320)
PLOT = Polygon([(-82,58), (-82,34), (-53,7), (-82,-25), (-82,-56), (36,-56),
                (41,-46), (52,-46), (82,-12), (82,58)])
AXIS = LineString([(0,86), (0,-80)])
ROAD = dict(primary=12, secondary=10, tertiary=9, residential=6, unclassified=6,
            service=4.8, pedestrian=4, living_street=4, footway=1.6, path=1.4, cycleway=1.8)


# Two exhibition halls and their link. Present on the as-mapped layer only.
REPLACED={'relation/3238974', 'relation/3238975', 'relation/3238977'}


def fit(width):
    # Preserve the measured S1 corners. The hall cuts across two outer returns,
    # and a footway turns diagonally between D and the terminal.
    m = blocks(width-12)
    m['A'][1][1] = 30
    m['B'][1][3] = -15
    m['D'][1][2] = 50
    m['D'][2][:4] = [36,-41,50,-21]
    return m


def height(tags):
    for key, factor in [('height', 1), ('building:levels', 3.2)]:
        try:
            v = float(tags.get(key,'').rstrip(' m').replace(',','.'))
            if 0 < v < 150:
                return round(v * factor, 2), key
        except ValueError:
            pass
    return 3.2, 'proxy'


def rings(p):
    def xy(line):
        return [[round(x,2), round(y,2)] for x,y in line.coords]
    if p.geom_type=='LineString':
        return xy(p)
    p = orient(p)
    return [xy(r) for r in [p.exterior,*p.interiors]]


def run(osm):
    nodes, ways, relations = {}, {}, []
    to_xy = Transformer.from_crs(4326,FRAME,always_xy=True)
    for e in osm['elements']:
        if e['type']=='node':
            nodes[e['id']]=to_xy.transform(e['lon'], e['lat'])
        elif e['type']=='way':
            ways[e['id']] = e
        elif e['type']=='relation':
            relations.append(e)
    # Along the straight section of the quay, then perpendicular into the site.
    x0,y0 = nodes[8100047424]
    x1,y1 = nodes[8100047426]
    angle = math.atan2(y1-y0,x1-x0)
    c,s = math.cos(angle),math.sin(angle)
    def local(p):
        x,y = p[0]-x0,p[1]-y0
        return (c*x+s*y-92,-s*x+c*y-80)
    def world(x,y):
        a,b = x+92,y+80
        lon,lat = to_xy.transform(x0+a*c-b*s,y0+a*s+b*c,direction='INVERSE')
        return round(lon,8),round(lat,8)
    lines = {i:LineString([local(nodes[n]) for n in w['nodes']]) for i,w in ways.items()}
    seam = lines[194296661]
    water, = [g for g in split(WINDOW, seam).geoms if g.contains(Point(0,-95))]
    assert not PLOT.intersects(water)
    assert abs(seam.intersection(LineString([(0,0),(0,-93)])).y+80)<0.15
    items=[]
    def add(kind, key, geometry, **props):
        geom = geometry if geometry.is_valid else geometry.buffer(0)
        if not geom.intersects(WINDOW):
            return
        for g in get_parts(geom.intersection(WINDOW)):
            if g.geom_type=='Polygon' and g.area>.4:
                items.append((kind,key,orient(g),props))
            if g.geom_type=='LineString' and g.length>.15:
                items.append((kind,key,g,props))
    add('water','way/194296661',water)
    add('quay','way/194296661',seam)
    def building(key, shape, tags):
        if tags['building'] in ('roof','construction','ruins'):
            return
        h,source = height(tags)
        add('building',key,shape,height_m=h,height_source=source,
            in_proposal=key not in REPLACED,ref_osm=tags.get('ref',''))
    # Some blocks have courtyards or multiple outer rings split between ways.
    members=set()
    for rel in relations:
        tags=rel.get('tags',{})
        if 'building' not in tags or tags.get('type')!='multipolygon':
            continue
        segments = [m for m in rel['members'] if m['type']=='way']
        if not any(m['ref'] in lines and lines[m['ref']].intersects(WINDOW) for m in segments):
            continue
        def polygons(inner):
            segments_xy = [lines[m['ref']] for m in segments if (m['role']=='inner')==inner]
            return unary_union(list(polygonize(segments_xy)))
        part=polygons(False).difference(polygons(True))
        assert not part.is_empty, rel['id']
        building('relation/'+str(rel['id']),part,tags)
        members.update(m['ref'] for m in segments)
    for i,w in ways.items():
        t = w.get('tags',{})
        line = lines[i]
        key = 'way/'+str(i)
        if not line.intersects(WINDOW):
            continue
        if 'building' in t and line.is_ring and i not in members:
            building(key,Polygon(line),t)
        if line.is_ring and (t.get('leisure') in ('park','garden') or
                             t.get('landuse') in ('grass','forest') or t.get('natural')=='wood'):
            add('green',key,Polygon(line))
        if line.is_ring and t.get('man_made')=='pier':
            add('pier',key,Polygon(line))
        road=t.get('highway')
        if road in ROAD and t.get('area')!='yes' and 'tunnel' not in t:
            add('path' if ROAD[road]<3 else 'street',key,line,width_proxy_m=ROAD[road])
    items.sort(key=lambda t:(t[0],t[1]))
    assert {i for k,i,g,p in items if k=='building' and PLOT.intersects(g)}==REPLACED
    stock=unary_union([g for kind,i,g,p in items if kind=='building' and i not in REPLACED])
    circulation=unary_union([g for kind,i,g,p in items if kind in ('street','path')])
    assert not stock.intersects(PLOT)
    assert not circulation.intersects(PLOT)
    scheme = {w:fit(w) for w in range(12,19)}
    hall, = [g for _,key,g,_ in items if key=='way/60989198']
    clearance = {}
    for width,m in scheme.items():
        brick=unary_union([box(*q[:4]) for q in m['B']])
        clearance[width]=round(brick.distance(hall),1)
        footprints=[box(*q[:4]) for group in m.values() for q in group]
        proposed=unary_union(footprints)
        assert PLOT.contains(proposed)
        assert proposed.area==sum(b.area for b in footprints)
        assert not proposed.intersects(AXIS)
        assert m['D'][0][0]-m['B'][0][2]==width
        print(width, 'm / clearance from building, route centreline (m)',
              round(stock.distance(proposed),2),round(circulation.distance(proposed),2))
    parts=sum(scheme[15].values(),[])
    gfa=sum((X-x)*(Y-y)*n for x,y,X,Y,n in parts)
    print(PLOT.area, proposed.area, gfa, 'm²', world(0,0))
    buildings={i:p['height_source'] for kind,i,g,p in items if kind=='building'}
    print('Buildings:',len(buildings),Counter(buildings.values()))
    print('Features:',Counter(t[0] for t in items))
    # Only the geometry and dimensional inputs survive the import.
    data=dict(credit=CREDIT,license=LICENSE,source=SOURCE,origin=world(0,0),
              angle=round(math.degrees(angle),6),area=PLOT.area,baseFloorArea=gfa,
              footprint=proposed.area,clearance=clearance,buildingCount=len(buildings),wings=scheme,
              plot=rings(PLOT)[0],route=rings(AXIS),buildings=[],water=rings(water),
              roads=[],green=[],piers=[],quay=[])
    for kind,key,shape,props in items:
        simple=rings(shape.simplify(.28))
        if kind=='building':
            data['buildings'].append([props['height_m'],simple,key in REPLACED])
        elif kind in ('path','street'):
            data['roads'].append([props['width_proxy_m'],simple])
        elif kind in ('green','pier','quay'):
            data['piers' if kind=='pier' else kind].append(simple)
    (HERE/'harbour.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
    study=[('boundary','study/plot',PLOT,dict(area_m2=PLOT.area)),('axis','study/walk',AXIS,{})]
    for name,group in scheme[15].items():
        for j,(x,y,X,Y,n) in enumerate(group):
            study.append(('proposal','study/'+name+str(j+1),box(x,y,X,Y),dict(storeys=n,height_m=n*H)))
    def geographic(g):
        coords=rings(g)
        if g.geom_type=='Polygon':
            xy=[[world(x,y) for x,y in line] for line in coords]
        else:
            xy=[world(x,y) for x,y in coords]
        return dict(type=g.geom_type,coordinates=xy)
    features=[dict(type='Feature',properties=dict(layer=k,ref=i,**p),
                   geometry=geographic(geom)) for k,i,geom,p in items+study]
    geo=dict(type='FeatureCollection',attribution=CREDIT,license=LICENSE,source=SOURCE,features=features)
    metadata=f"""WEST QUAY    /    VASILYEVSKY ISLAND    /    2026
Grigorii Goykalov · Independent concept study · 15 m option
https://goykalov.github.io/goikalov-architecture/work/urban-morphology/#plan

This speculative alternative replaces the mapped footprints of halls 1 and 2
and their link. Hall 3 stays. The three replaced meshes are on the hidden
as-mapped layer in Rhino. All three are included in GeoJSON, flagged with
in_proposal=false. The project boundary is a design choice. It is not a land parcel, a survey
or a statement about development rights. The proposed walk stops short of
the Nalichnaya carriageway. The public route is a design proposal.

West_Quay_Site.3dm · metres, Z up. Curves on separate context layers,
massing meshes and 12 editable proposal solids. S1 = (0, 5, 1.65).
West_Quay_Site.geojson · WGS84 longitude / latitude. Same 15 m proposal.
Local origin (lon, lat) {world(0,0)}. Local X = {data['angle']} degrees
counterclockwise from east in {FRAME}.
Frame anchored at OSM node 8100047424, 92 m toward 8100047426 and
80 m inland. Clip 640 × 640 m. Context is a December 2026 OSM extract.
Building outline count {len(buildings)}. Existing heights use tagged metres
or 3.2 m per tagged storey. Untagged buildings use a one-storey proxy.
Street widths are illustrative. Site area {PLOT.area} m², gross floor area
proxy {gfa} m², footprint {proposed.area} m², excluding mapped buildings.
The original ComfyUI views were made before site fitting.

{CREDIT}
OpenStreetMap data and adapted spatial database under ODbL 1.0:
{LICENSE}
Source: {SOURCE}
The site boundary, proposed path and proposed blocks are design overlays.
"""
    path=OUT/'West_Quay_Site.3dm'
    rhino(items+study,metadata,path)
    with ZipFile(OUT/'West_Quay_Site.zip','w',compression=ZIP_DEFLATED) as z:
        z.writestr('README.txt',metadata)
        z.writestr('West_Quay_Site.geojson',json.dumps(geo,ensure_ascii=False,separators=(',',':')))
        z.write(path,path.name)
    path.unlink()


def rhino(items,metadata,path):
    model=r.File3dm()
    model.Settings.ModelUnitSystem=r.UnitSystem.Meters
    model.ApplicationName='West Quay'
    model.Strings['West Quay']=metadata
    layers={}
    for name,rgb in dict(water=(88,137,156),quay=(58,94,105),street=(113,112,106),
                         path=(163,151,143),green=(119,139,112),pier=(127,100,86),
                         building=(155,150,143),as_mapped=(176,155,148),boundary=(181,66,34),axis=(212,80,40),
                         proposal=(65,66,59),brick=(197,95,58)).items():
        layer=r.Layer()
        layer.Name=name
        layer.Visible=name!="as_mapped"
        layer.Color=(*rgb,255)
        layers[name]=model.Layers.Add(layer)
    for kind,key,g,p in items:
        a=r.ObjectAttributes()
        a.LayerIndex=layers['as_mapped' if key in REPLACED else 'brick' if key.startswith('study/B') else kind]
        a.Name=key
        for k,v in p.items():
            a.SetUserString(k,str(v))
        if kind=='proposal':
            x,y,X,Y=g.bounds
            b=r.BoundingBox(r.Point3d(x,y,0),r.Point3d(X,Y,p['height_m']))
            model.Objects.AddBrep(r.Brep.CreateFromBoundingBox(b),a)
        elif kind=='building':
            from shapely import constrained_delaunay_triangles
            mesh=r.Mesh()
            h=p['height_m']
            index={}
            def vertex(x,y,z):
                if (x,y,z) not in index:
                    index[x,y,z]=mesh.Vertices.Add(x,y,z)
                return index[x,y,z]
            for ring in [g.exterior,*g.interiors]:
                for (x,y),(X,Y) in zip(ring.coords,ring.coords[1:]):
                    mesh.Faces.AddFace(vertex(x,y,0),vertex(X,Y,0),vertex(X,Y,h),vertex(x,y,h))
            for tri in get_parts(constrained_delaunay_triangles(g)):
                pts=orient(tri).exterior.coords[:3]
                mesh.Faces.AddFace(*(vertex(*pt,h) for pt in pts))
                mesh.Faces.AddFace(*(vertex(*pt,0) for pt in reversed(pts)))
            mesh.Normals.ComputeNormals()
            mesh.Compact()
            assert mesh.IsValid and mesh.IsClosed, key
            model.Objects.AddMesh(mesh,a)
        else:
            line=g.exterior if g.geom_type=='Polygon' else g
            model.Objects.AddPolyline([r.Point3d(x,y,0) for x,y in line.coords],a)
    assert model.Write(str(path),7)


if __name__=='__main__':
    run(json.loads(Path(sys.argv[1]).read_text()))
