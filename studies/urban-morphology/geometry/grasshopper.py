"""Rhino 8 / Grasshopper Python 3 component. Use a metre-based document.
Inputs: File (string, absolute path to metrics.json), Shift (integer, 0 or 6).
Outputs: Masses, Parcel, Names, Frontage, Area.
"""
import json
import Rhino.Geometry as rg
with open(str(File),encoding='utf-8') as fp: options=json.load(fp)
if float(Shift) not in (0.,6.):raise ValueError('Select 0 or 6 m')
data=next(v for v in options if v['shift_west_m']==float(Shift))
Masses=[];Names=[]
for name,parts in data['wings'].items():
    for j,(x,y,X,Y,n) in enumerate(parts):
        domain=rg.BoundingBox(rg.Point3d(x,y,0),rg.Point3d(X,Y,3.4*n))
        Masses.append(rg.Box(domain).ToBrep())
        Names.append(name+str(j+1))
Parcel=rg.Rectangle3d(rg.Plane.WorldXY,rg.Interval(-82.,82.),rg.Interval(-60.,60.)).ToNurbsCurve()
Frontage=data['passage_at_quay_m']
Area=data['indicative_floor_area_m2']
