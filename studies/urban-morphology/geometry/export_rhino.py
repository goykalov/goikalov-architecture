"""Run with Python and rhino3dm. Solids and dimensions in metres."""
from blocks import *
import rhino3dm as r
for pos,name in enumerate(['base','w13','w14','middle','w16','w17','revision']):
    m=r.File3dm()
    m.Settings.ModelUnitSystem=r.UnitSystem.Meters
    def layer(title,rgb):
        l=r.Layer();l.Name=title;l.Color=(*rgb,255);m.Layers.Add(l);return len(m.Layers)-1
    def attr(title,idx):
        a=r.ObjectAttributes();a.Name=title;a.LayerIndex=idx;return a
    for k,parts in blocks(pos).items():
        idx=layer('Block '+k,(190,82,43) if k=='B' else (175,176,170))
        for i,(x,y,X,Y,n) in enumerate(parts):
            b=r.Brep.CreateFromBox(r.Box(r.BoundingBox(r.Point3d(x,y,0),r.Point3d(X,Y,n*H))))
            assert b.IsSolid and b.IsValid
            a=attr(f'{k}{i+1} - {n} storeys',idx)
            a.SetUserString('Storeys',str(n))
            m.Objects.AddBrep(b,a)
    idx=layer('Site',(57,125,131))
    def ln(a,b,n):m.Objects.AddLine(r.Point3d(*a,0),r.Point3d(*b,0),attr(n,idx))
    pts=[(-82,-60),(82,-60),(82,60),(-82,60)]
    for a,b in zip(pts,pts[1:]+pts[:1]):ln(a,b,'Site boundary')
    ln((-125,-66),(125,-66),'Quay edge')
    ln((-6-pos,-51),(6,-51),str(12+pos)+' m opening')
    path=Path(__file__).with_name(name+'.3dm')
    assert m.Write(str(path),8)
    check=r.File3dm.Read(str(path))
    geo=[obj.Geometry for obj in check.Objects if isinstance(obj.Geometry,r.Brep)]
    assert len(geo)==12 and all(o.IsValid and o.IsSolid for o in geo)
    print(path.name,len(geo),check.Settings.ModelUnitSystem)

