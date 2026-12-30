"""
Builds both license plates with their holders, with Blender. Letters are traced off David's own plate (trace.py, letters.json), and
the plate's picture is labels/license-plate.svg. Run by blender/make.sh.

Places are [left, up, front] in mm from the ground midway between the axles. A plate itself is drawn flat: x to its right as one
reads it, y up from its middle, z out of it, 0 on the sheet's face.
"""
import json
import math
import os
import sys

import numpy as np

sys.dont_write_bytecode = True
FOLDER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(FOLDER, '../body'))
sys.path.insert(0, os.path.join(FOLDER, '../../blender'))
from details import label  # noqa: E402
from kit import *  # noqa: E402, F403
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.geometry import delaunay_2d_cdt  # noqa: E402
from shape import *  # noqa: E402, F403
from skin import car  # noqa: E402
import skin as sk  # noqa: E402

PLATE = size([520, 110], 'published', 'license plate')
SHEET = size(1.0, 'published', 'its sheet, by DIN 74069')
RAISED = size(1.3, 'guessed', 'how far letters and rim stand out: the slope around them is about 1.1 mm wide in photos')
# The holder, on the plate beside it in the photos: how far it reaches past the plate, and its flap in front of the lower edge.
PAST = size({'side': 8, 'top': 10, 'bottom': 10}, 'measured', 'holder: past the plate')
FLAP = size({'front': (-226, 227, -65, -57), 'rear': (-225, 229, -75.5, -49.5)}, 'measured', 'flap of the holder, x and y')
TABS = (-204, -52, 66, 178)
DEEP = size(5, 'guessed', "holder's back, behind the sheet")


def sheet_of(geo, place):
    """One pressed sheet: rim and letters stand out in front, and are hollow behind."""
    w, h = PLATE
    with open(os.path.join(FOLDER, 'letters.json')) as file:
        letters = json.load(file)
    ring = lambda by, z: ([Vector(p) for p in rect(-w / 2 + by, w / 2 - by, -h / 2 + by, h / 2 - by, 10 - by, 6)], z)
    loops = [ring(0, 0), ring(1.4, RAISED), ring(3.4, RAISED), ring(4.4, 0)]
    for one in letters.values():
        for key, z in (('foot', 0), ('top', RAISED)):
            loops += [([Vector((x - w / 2, h / 2 - y)) for x, y in line], z) for line in one[key]]
    points, edges, high = [], [], []
    for line, z in loops:
        base = len(points)
        points += line
        high += [z] * len(line)
        edges += [(base + i, base + (i + 1) % len(line)) for i in range(len(line))]
    found, _, tris, origin, *_ = delaunay_2d_cdt(points, edges, [], 0, 1e-5)
    if not all(origin):
        raise ValueError('two lines of the plate cross')
    z = [high[one[0]] for one in origin]
    tris = [t if (found[t[1]] - found[t[0]]).cross(found[t[2]] - found[t[0]]) > 0 else t[::-1] for t in map(tuple, tris)]
    face = [Vector((p.x, p.y, z[i])) for i, p in enumerate(found)]
    uvs = [[(found[i].x / w + 0.5, found[i].y / h + 0.5) for i in t] for t in tris]
    geo.add([place @ p for p in face], tris, 'label:license-plate', sharp=25, uvs=uvs)
    back = [Vector((p.x, p.y, p.z - SHEET)) for p in face]
    geo.add([place @ p for p in back], [t[::-1] for t in tris], 'aluminum-machined', sharp=25)
    edge = loops[0][0]
    n = len(edge)
    geo.add([place @ Vector((p.x, p.y, d)) for d in (-SHEET, 0) for p in edge], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], 'aluminum-machined', sharp=40)


def holder(geo, place, which):
    """A black tray with a wall around the sheet, tabs that hold it, and a flap along its lower edge."""
    w, h = PLATE
    out = (-w / 2 - PAST['side'], w / 2 + PAST['side'], -h / 2 - PAST['bottom'], h / 2 + PAST['top'])
    at = lambda z: place @ Matrix.Translation((0, 0, z))
    slab(geo, 'plastic-black', rect(*out, 14), DEEP - SHEET - 0.1, at(-DEEP), bevel=0.8)
    slab(geo, 'plastic-black', rect(*out, 14), SHEET + 1.8, at(-SHEET - 0.1), holes=[rect(-w / 2 - 0.8, w / 2 + 0.8, -h / 2 - 0.8, h / 2 + 0.8, 10)], bevel=0.7)
    for x in TABS:
        slab(geo, 'plastic-black', rect(x - 11, x + 11, h / 2 - 2.6, h / 2 + 4, 1), 1.4, at(RAISED + 0.1), bevel=0.4)
    for side in (-1, 1):
        a, b = sorted((side * (w / 2 - 2.6), side * (w / 2 + 4)))
        slab(geo, 'plastic-black', rect(a, b, 26, 40, 1), 1.4, at(RAISED + 0.1), bevel=0.4)
    x0, x1, y0, y1 = FLAP[which]
    slab(geo, 'plastic-black', rect(x0 - 3, x1 + 3, y0 - 1, y1 + 1, 2), 3.2, at(RAISED + 0.6), bevel=0.8)
    if which == 'rear':
        label(geo, at(RAISED + 3.8) @ Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, 0)), 'plate-holder-cabonline')


def hang(which, parent, middle, lean):
    """Plate and holder at `middle`, where the holder's back touches the car. `lean`: how far their face looks up."""
    way = 1 if which == 'front' else -1
    out = np.array([0, math.sin(lean), way * math.cos(lean)])
    up = np.array([0, math.cos(lean), -way * math.sin(lean)])
    a, b = car(np.cross(up, out)), car(up)
    place = Matrix((a, b, a.cross(b))).transposed().to_4x4()
    place.translation = car(np.array(middle) + out * DEEP)
    geo = Geo()
    holder(geo, place, which)
    node(f'plate-holder-{which}', parent, car(middle), geo)
    geo = Geo()
    sheet_of(geo, place)
    node(f'license-plate-{which}', f'plate-holder-{which}', car(np.array(middle) + out * DEEP), geo)


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def build():
    begin((0, 0, 0))
    from importlib import util

    spec = util.spec_from_file_location('body_build', os.path.join(FOLDER, '../body/build.py'))
    body = util.module_from_spec(spec)
    spec.loader.exec_module(body)
    node('license-plates')
    hang('front', 'license-plates', [0, 476, 2300], 0)
    node('plates-on-tailgate', 'license-plates', car(body.HINGE['tailgate']))
    # The same hollow as `tail()` in the body's build. The plate lies on its upper edge, which stands out most.
    recess = lambda uv: 24 * smooth((335 - np.abs(uv[:, 0])) / 45) * smooth((uv[:, 1] - 768) / 50) * smooth((965 - uv[:, 1]) / 30)
    spots = np.array([[x, y] for x in (0, 130, 262) for y in (812, 868, 924)], float)
    x, n = sk.press(gate, recess)(*gate(spots)[:2], spots)
    lean = math.atan2(-(x[2, 2] - x[0, 2]), 112)
    out = np.array([0, math.sin(lean), -math.cos(lean)])
    hang('rear', 'plates-on-tailgate', x[1] + out * (max((x - x[1]) @ out) + 0.5), lean)


if __name__ == '__main__':
    build()
    finish(os.path.join(FOLDER, 'license-plates.glb'))
