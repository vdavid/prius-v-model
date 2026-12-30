"""
Which parts of different assemblies run through each other. node blender/bay.mjs --cross calls it:

    blender -b --factory-startup -P blender/cross.py -- inverter cooling …

It reads the finished .glb files, without the shared library's bolts. A depth is how far a corner of one lies inside the other, in mm, with the
place where it's deepest, in the bay's millimeters. **A shape with a gap in its skin can give a false alarm**: look at the place first.
"""
import json
import os
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
LAYOUT = json.load(open(os.path.join(ROOT, 'assemblies/spark-plug-area/layout.json'), encoding='utf8'))
BACK = LAYOUT['axle'] + LAYOUT.get('back', 0)
bpy.ops.wm.read_factory_settings(use_empty=True)
items = []
for name in sys.argv[sys.argv.index('--') + 1:]:
    before = set(bpy.data.objects)
    folder = os.path.join(ROOT, 'assemblies', name)
    bpy.ops.import_scene.gltf(filepath=os.path.join(folder, next(f for f in os.listdir(folder) if f.endswith('.glb'))))
    bpy.context.view_layer.update()
    for thing in set(bpy.data.objects) - before:
        if thing.type != 'MESH':
            continue
        verts = [thing.matrix_world @ v.co * 1000 for v in thing.data.vertices]
        tree = BVHTree.FromPolygons(verts, [tuple(p.vertices) for p in thing.data.polygons])
        items.append((name, thing.name.split('.')[0], verts, tree, [min(v[k] for v in verts) for k in range(3)], [max(v[k] for v in verts) for k in range(3)]))


def inside(tree, place):
    """Whether a ray out of it meets the skin an odd number of times."""
    hits, at, way = 0, place.copy(), Vector((0.31, 0.52, 0.79)).normalized()
    for _ in range(60):
        hit = tree.ray_cast(at, way)[0]
        if hit is None:
            break
        hits, at = hits + 1, hit + way * 0.01
    return hits % 2 == 1


found = []
for i, a in enumerate(items):
    for b in items[i + 1:]:
        if a[0] == b[0] or any(a[4][k] > b[5][k] or b[4][k] > a[5][k] for k in range(3)) or not a[3].overlap(b[3]):
            continue
        deep, where = 0, None
        for x, y in ((a, b), (b, a)):
            for p in x[2][::max(1, len(x[2]) // 1500)]:
                if all(y[4][k] <= p[k] <= y[5][k] for k in range(3)):
                    away = y[3].find_nearest(p)[3]
                    if away > deep and inside(y[3], p):
                        deep, where = away, p
        if where:
            found.append((deep, f'{a[1]} / {b[1]}', f'x {where.x:.0f} y {where.z - LAYOUT["lift"]:.0f} z {-where.y + BACK:.0f}'))
for deep, pair, where in sorted(found, reverse=True):
    if deep >= 1:
        print(f'{deep:7.1f} mm  {pair}, at {where}')
