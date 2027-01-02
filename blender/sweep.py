"""
Opens every door and lid of an assembly in small steps, and finds where its sheets cut through others:

    /opt/homebrew/bin/blender -b --factory-startup -P blender/sweep.py -- body [front-door-turn …]

For panels: clash.py asks how deep a corner lies inside a closed body, and a panel is an open sheet without an inside. Here triangles of
what moves are cut with those of everything else, also of what hangs on the assembly by its joins.json. What already touches at rest,
such as a glass in its seal, isn't counted. Prints each pair with the angle where the cut is longest, and its length in mm.
"""
import importlib.util
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
name, *only = sys.argv[sys.argv.index('--') + 1 :]


def build(other, first):
    spec = importlib.util.spec_from_file_location(other.replace('-', '_'), os.path.join(ROOT, 'assemblies', other, 'build.py'))
    module = importlib.util.module_from_spec(spec)
    # Some hand themselves to their own helpers by name, as lamps does.
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    if not first:
        # Its own `begin` would empty Blender.
        module.begin = lambda zero: None
    module.build()
    bpy.context.view_layer.update()


build(name, True)
joins = os.path.join(ROOT, 'assemblies', name, 'joins.json')
for other, onto in (json.load(open(joins, encoding='utf8')) if os.path.exists(joins) else {}).items():
    build(other, False)
    for one, above in onto.items():
        thing, at = bpy.data.objects[one], bpy.data.objects[one].matrix_world.copy()
        thing.parent = bpy.data.objects[above]
        thing.matrix_parent_inverse = Matrix.Identity(4)
        thing.matrix_local = bpy.data.objects[above].matrix_world.inverted() @ at
bpy.context.view_layer.update()

joints = []
for file in sorted(one for one in os.listdir(os.path.join(ROOT, 'parts')) if one.endswith('.json')):
    data = json.load(open(os.path.join(ROOT, 'parts', file), encoding='utf8'))
    if isinstance(data, dict):
        joints += [motion for a in data.get('assemblies', []) for part in a.get('parts', []) for motion in part.get('motion', [])]
# Only what this assembly and those on it brought along, and joints that turn.
things = {thing.name: thing for thing in bpy.data.objects}
meshes = [thing for thing in things.values() if thing.type == 'MESH']


def tree(thing):
    m = thing.matrix_world
    points = [m @ v.co * 1000 for v in thing.data.vertices]
    faces = [tuple(p.vertices) for p in thing.data.polygons]
    return BVHTree.FromPolygons(points, faces), points, faces


still = {thing.name: tree(thing) for thing in meshes}
found = 0
for joint in joints:
    nodes = [joint['node']] if 'node' in joint else joint.get('nodes', [])
    nodes = [one for one in nodes if one in things]
    if joint['joint'] != 'turn' or not nodes or (only and joint['id'] not in only) or not joint['limits'].get('max'):
        continue
    x, y, z = joint['axis']['value']
    # glTF's axes are Blender's, turned: its (x, y, z) is (x, -z, y) there.
    axis = Vector((x, -z, y))
    thing = things[nodes[0]]
    moving = {one.name for one in [thing, *thing.children_recursive] if one.type == 'MESH'}
    rest = thing.matrix_basis.copy()
    worst = {}
    touching = None
    low, high = joint['limits'].get('min') or 0, joint['limits']['max']
    for step in range(13):
        # Small angles first: a door hits its neighbor in the first few degrees.
        angle = low + (high - low) * (step / 12) ** 1.7
        thing.matrix_basis = rest @ Matrix.Rotation(math.radians(angle), 4, axis)
        bpy.context.view_layer.update()
        cuts = {}
        for one in moving:
            now, points, faces = tree(things[one])
            for other in still:
                if other in moving:
                    continue
                pairs = now.overlap(still[other][0])
                if pairs:
                    spots = [sum((points[i] for i in faces[a]), Vector()) / len(faces[a]) for a, _ in pairs]
                    size = Vector([max(s[k] for s in spots) - min(s[k] for s in spots) for k in range(3)]).length
                    cuts[one, other] = len(pairs), size, spots[len(spots) // 2]
        if step == 0:
            touching = cuts
            continue
        for pair, (count, size, spot) in cuts.items():
            if count > touching.get(pair, (0,))[0] * 1.5 + 4 and size > worst.get(pair, (0,))[0]:
                worst[pair] = size, angle, spot
    thing.matrix_basis = rest
    bpy.context.view_layer.update()
    print(f"{joint['id']}, {low} to {high}: " + ('clear' if not worst else f'{len(worst)} cuts'))
    found += len(worst)
    for (one, other), (size, angle, spot) in sorted(worst.items(), key=lambda item: -item[1][0]):
        print(f'  {size:6.0f} mm long at {angle:5.1f}  {one} / {other}, near [{spot.x:.0f}, {spot.z:.0f}, {-spot.y:.0f}]')
print(f'{found} cuts')
