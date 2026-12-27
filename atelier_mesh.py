"""Export unrolled carving coordinates from the matching Barocco Atelier source checkout."""
from array import array
from collections import Counter
import json
from pathlib import Path
import math
import sys
import struct
import zlib

folder = Path(__file__).parent / "dist/work/baroque-atelier"
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
from palace_sketch import SketchSurface, carve_sketch, sketch_checked
from palace_carving import carving_fraction


class Flat(SketchSurface):
    def frame(self, u, v, lift=0, slab_height=None):
        return u, v, lift


class Mesh:
    def __init__(self, formula):
        self.carving = carving_fraction(formula)
        self.carved_pieces = 0
        self.zones = Counter()
        self.vertices, self.faces = array('f'), array('I')

    def mesh(self, material, zone, vertices, faces):
        start = len(self.vertices) // 3
        self.vertices.extend(x for point in vertices for x in point)
        before = len(self.faces)
        for face in faces:
            a, b, c = face[:3]
            self.faces.extend((start+a, start+b, start+c))
            if len(face) == 4:
                self.faces.extend((start+a, start+c, start+face[3]))
        self.zones[zone.split(' · ')[0]] += (len(self.faces)-before)//3


def read(key):
    return json.loads((folder/'recipes'/(key+'.json')).read_text(encoding="utf-8"))


def generate(key, expected):
    recipe = read(key+'.recipe')
    export = recipe['export']
    surface = Flat([m*1000 for m in export['size_m']])
    sketch = sketch_checked(recipe['sketch'])
    model = Mesh(export['carving_pct'])
    carve_sketch(model, sketch, surface, export['detail'], export['relief'])
    lines = [[surface.uv(p) for p in line] for line in sketch['guides']]
    lengths = [round(sum(math.dist(p,q) for p,q in zip(line,line[1:]))/1000,3) for line in lines]
    print(key, len(model.vertices)//3, model.carved_pieces, model.zones, lengths)
    assert model.zones == expected['triangles_by_zone'] and model.carved_pieces == expected['guide_pieces']
    assert lengths == expected['guide_lengths_m']
    if sys.byteorder != "little":
        model.vertices.byteswap()
        model.faces.byteswap()
    payload = struct.pack('<II',len(model.vertices),len(model.faces))+model.vertices.tobytes()+model.faces.tobytes()
    (Path.cwd()/(key+'.mesh')).write_bytes(payload)
    print('coverage', min(model.vertices[1::3]),max(model.vertices[1::3]),min(model.vertices[2::3]),max(model.vertices[2::3]))
    print('zipped',len(zlib.compress(payload,9)))

for key, expected in read('guide-comparison').items():
    generate(key, expected)
