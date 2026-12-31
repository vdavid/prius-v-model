"""
Finds parts that poke through each other, at rest and at both ends of every joint in the parts list:

    /opt/homebrew/bin/blender -b --factory-startup -P blender/clash.py -- brakes-and-wheels [least mm, 0.5]

It builds the assembly, but writes nothing. A depth is how far a corner of one mesh lies inside the other, in mm. At rest it
lists every pair that isn't in the build's `MEANT` (meant.py). For a joint it lists what gets worse by moving, with
everything that's coupled to it (couplings.mjs has the rules).

    … -- engine-core 0.3 cycles

A build's `CYCLES` names whole cycles: { 'one turn of the engine': [{ 'crankshaft-turn': 0 }, { 'crankshaft-turn': 5 }, …] }. Each pose is
tried, and the worst depth of each pair is listed with the pose where it's worst.
"""
import importlib.util
import json
import math
import os
import subprocess
import sys

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
args = sys.argv[sys.argv.index('--') + 1 :]
cycles = 'cycles' in args
name, least = ([one for one in args if one != 'cycles'] + ['0.5'])[:2]
least = float(least)
spec = importlib.util.spec_from_file_location('build', os.path.join(ROOT, 'assemblies', name, 'build.py'))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.build()
# What hangs on it: joins.json says which node goes where.
joins = os.path.join(ROOT, 'assemblies', name, 'joins.json')
for other, onto in (json.load(open(joins, encoding='utf8')) if os.path.exists(joins) else {}).items():
    spec = importlib.util.spec_from_file_location(other.replace('-', '_'), os.path.join(ROOT, 'assemblies', other, 'build.py'))
    second = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(second)
    # Its own `begin` would empty Blender.
    second.begin = lambda zero: None
    second.build()
    module.MEANT = getattr(module, 'MEANT', []) + getattr(second, 'MEANT', [])
    module.UNLOADED = {*getattr(module, 'UNLOADED', ()), *getattr(second, 'UNLOADED', ())}
    bpy.context.view_layer.update()
    for one, above in onto.items():
        thing, at = bpy.data.objects[one], bpy.data.objects[one].matrix_world.copy()
        thing.parent = bpy.data.objects[above]
        thing.matrix_parent_inverse = Matrix.Identity(4)
        thing.matrix_local = bpy.data.objects[above].matrix_world.inverted() @ at
# What comes from the shared library is only an empty node in a build.
sys.path.insert(0, os.path.join(ROOT, 'factory'))
for thing in [thing for thing in bpy.data.objects if 'shape' in thing]:
    from kit import Geo, mesh_of
    from shapes import make

    one, thing.name = thing.name, thing.name + '@'
    drawn = bpy.data.objects.new(one, mesh_of(one, make(Geo(), thing['shape'], Matrix.Identity(4)), (0, 0, 0)))
    bpy.context.scene.collection.objects.link(drawn)
    drawn.parent = thing
bpy.context.view_layer.update()

with open(os.path.join(ROOT, 'parts/couplings.json'), encoding='utf8') as source:
    couplings = json.load(source)
sys.path.insert(0, os.path.join(ROOT, 'blender'))
from meant import fits

meant = getattr(module, 'MEANT', [])
joints = []
for file in sorted(os.listdir(os.path.join(ROOT, 'parts'))):
    if not file.endswith('.json'):
        continue
    with open(os.path.join(ROOT, 'parts', file), encoding='utf8') as source:
        data = json.load(source)
    if isinstance(data, dict):
        joints += [motion for a in data.get('assemblies', []) for part in a.get('parts', []) for motion in part.get('motion', [])]

things = {thing.name: thing for thing in bpy.data.objects}
meshes = [thing for thing in things.values() if thing.type == 'MESH']
rest = {thing.name: thing.matrix_local.copy() for thing in things.values()}


class Solid:
    def __init__(self, thing, matrix, points=None):
        self.points = points or [matrix @ v.co for v in thing.data.vertices]
        self.faces = [p.vertices[:] for p in thing.data.polygons]
        self.tree = BVHTree.FromPolygons(self.points, self.faces, epsilon=0)
        self.low = [min(p[k] for p in self.points) for k in range(3)]
        self.high = [max(p[k] for p in self.points) for k in range(3)]

    def near(self, other):
        return all(self.low[k] <= other.high[k] and other.low[k] <= self.high[k] for k in range(3))


RAYS = [Vector(way).normalized() for way in ((0.91, 0.31, 0.27), (-0.23, 0.87, -0.43), (0.17, -0.38, 0.91))]


def inside(tree, p):
    """By counting how often a ray leaves: works without knowing which way the faces look. Two of three rays decide."""
    votes = 0
    for way in RAYS:
        spot, count = p, 0
        while count < 200:
            hit = tree.ray_cast(spot, way)[0]
            if hit is None:
                break
            spot, count = hit + way * 1e-6, count + 1
        votes += count % 2
    return votes >= 2


class Deep(float):
    """A depth in mm, and where it is: [left, up, front] of the assembly's own file."""

    at = ''


def depth(a, b):
    """In mm. Only corners of triangles that cross count, so a small part wholly inside another isn't seen."""
    hits = a.tree.overlap(b.tree)
    worst = 0
    for one, other, ids in ((a, b, {i for i, _ in hits}), (b, a, {j for _, j in hits})):
        for p in {v: one.points[v] for i in ids for v in one.faces[i]}.values():
            far = other.tree.find_nearest(p)[3] * 1000
            if far > max(worst, least * 0.5) and inside(other.tree, p):
                worst = Deep(far)
                worst.at = f'[{p.x * 1000:.0f}, {p.z * 1000:.0f}, {-p.y * 1000:.0f}]'
    return worst


def world(thing, moved):
    matrix = moved.get(thing.name, rest[thing.name])
    return world(thing.parent, moved) @ matrix if thing.parent else matrix


def solid(thing, moved):
    made = Solid(thing, world(thing, moved))
    if 'flex' not in thing or not moved:
        return made
    # As pack.mjs and three.js do it: each point goes along with both ends, by its share.
    moves = [world(things[end], moved) @ world(things[end], {}).inverted() for end in thing['flex']]
    x0, y0, z0, x1, y1, z1 = thing['along']
    start, way = Vector((x0, -z0, y0)), Vector((x1 - x0, z0 - z1, y1 - y0))
    lying = world(thing, {})
    points = []
    for v in thing.data.vertices:
        p = lying @ v.co
        t = min(max((p - start).dot(way) / way.length_squared, 0), 1)
        t = t if thing['straight'] else t * t * (3 - 2 * t)
        points.append((moves[0] @ p) * (1 - t) + (moves[1] @ p) * t)
    return Solid(thing, None, points)


still = {thing.name: solid(thing, {}) for thing in meshes}


def side(thing):
    while thing:
        if 'side' in thing:
            return thing['side']
        thing = thing.parent


def season(thing):
    while thing:
        if 'season' in thing:
            return thing['season']
        thing = thing.parent


def pairs(some, solids):
    out = {}
    for i, a in enumerate(meshes):
        for b in meshes[i + 1 :]:
            if (some and a.name not in some and b.name not in some) or not solids[a.name].near(solids[b.name]):
                continue
            # Alternatives, such as two sets of wheels, or the left and the right drive shaft, are never there at once.
            if season(a) and season(b) and season(a) != season(b) or side(a) and side(b) and side(a) != side(b):
                continue
            if any(fits(pair, a.name, b.name) for pair in meant):
                continue
            d = depth(solids[a.name], solids[b.name])
            if d >= least:
                out[a.name, b.name] = d
    return out


base = pairs(None, still)
print('At rest:')
for (a, b), d in sorted(base.items(), key=lambda one: -one[1]):
    print(f'  {d:5.1f} mm  {a} / {b} at {d.at}')


def below(thing):
    return [thing, *(one for child in thing.children for one in below(child))]


def nodes_of(j):
    return [n for n in ([j['node']] if 'node' in j else j.get('nodes', [])) if n in things]


def poses(given):
    """Where each set of joints puts the nodes, and all that follow them: couplings.mjs and motions.mjs know how."""
    made = subprocess.run(['node', os.path.join(ROOT, 'blender/couplings.mjs'), '--poses'], input=json.dumps(given), capture_output=True, text=True, check=True)
    return [{n: placed(n, one) for n, one in pose.items() if n in things} for pose in json.loads(made.stdout)]


def placed(name, pose):
    x, y, z = pose['slide']
    sx, sy, sz = pose.get('scale', (1, 1, 1))
    ax, ay, az = pose.get('about', (1, 0, 0))
    move = Matrix.Translation((x, -z, y)) @ Matrix.Rotation(math.radians(pose.get('turn', 0)), 4, Vector((ax, -az, ay)))
    return rest[name] @ move @ Matrix.Diagonal((sx, sz, sy, 1))


def moves(thing, moved):
    return thing is not None and (thing.name in moved or moves(thing.parent, moved))


def tried(moved):
    """Which pairs are worse than at rest, with a pose."""
    some = {thing.name for n in moved for thing in below(things[n]) if thing.type == 'MESH'}
    # Whatever hangs between two nodes follows if one of them moved.
    some |= {thing.name for thing in meshes if 'flex' in thing and any(moves(things[end], moved) for end in thing['flex'])}
    solids = {**still, **{one: solid(things[one], moved) for one in some}}
    return {pair: d for pair, d in pairs(some, solids).items() if d > base.get(pair, 0) + least} if some else {}


if cycles:
    for title, given in getattr(module, 'CYCLES', {}).items():
        worst = {}
        for joints_at, moved in zip(given, poses(given)):
            for pair, d in tried(moved).items():
                if d > worst.get(pair, (0,))[0]:
                    worst[pair] = d, joints_at
        print(f'{title}, {len(given)} poses: ' + ('fine' if not worst else ''))
        for (a, b), (d, at) in sorted(worst.items(), key=lambda one: -one[1][0]):
            print(f'  {d:5.1f} mm  {a} / {b}, at ' + ', '.join(f'{k} {v:g}' for k, v in at.items()))
    sys.stdout.flush()
    os._exit(0)

by_id = {j['id']: j for j in joints}
driven = set()
for c in couplings:
    if any(one in by_id and nodes_of(by_id[one]) for one in [c.get('input'), *c.get('inputs', [])]):
        driven |= {c['output'], c.get('rod')}
todo = []
for j in joints:
    limits = j.get('limits') or {}
    if not nodes_of(j) or j['id'] in driven or j['joint'] not in ('turn', 'slide', 'screw', 'shrink'):
        continue
    if not (j.get('axis') or {}).get('value') or j['joint'] == 'screw' and not (j.get('pitch_mm') or {}).get('value'):
        continue
    # A shaft without limits is tried in eight places. Of several equal nodes, one is enough.
    ends = [limits[k] for k in ('min', 'max') if limits.get(k)] or ([45 * k + 9 for k in range(8)] if j['joint'] == 'turn' and 'min' not in limits else [])
    todo += [(j['id'], j['id'] if 'node' in j else f'{j["id"]}/{nodes_of(j)[0]}', by) for by in ends]
for (title, joint, by), moved in zip(todo, poses([{joint: by} for _, joint, by in todo])):
    worse = tried(moved)
    print(f'{title} at {by:g}: ' + ('fine' if not worse else ''))
    for (a, b), d in sorted(worse.items(), key=lambda one: -one[1]):
        print(f'  {d:5.1f} mm  {a} / {b}, at rest {base.get((a, b), 0):.1f}, at {d.at}')
sys.stdout.flush()
