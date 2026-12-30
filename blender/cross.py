"""
The geometry behind cross.mjs, which calls it: which pieces run through each other. It gets them in the car's millimeters.

What may touch is said in two places. Within an assembly it's `MEANT` in its build.py, where a bolt of the shared library needs no entry. All else is
in overlaps.json, with a reason and the most that's fine, in mm: a hose over its port, or an overlap that nobody could settle yet.
Whatever is deeper, or not in there, is listed, and then it ends with 1. `--only` lists pairs with a part of these assemblies, and
`--all` also what overlaps.json explains.

A depth is how far a point of one lies inside the other, in mm, with the place where that's deepest, as (left, up, front). It looks at
corners, and all over the triangles that cross, every 2 mm, so a thin sheet through a hose counts too. A ray counts skins by which way they look,
so bodies of several overlapping pieces are solid, and a box with an inner wall is hollow.

Where a hybrid part may touch something, it's measured against what the build drew for it: only what goes deeper than that is listed.
"""
import importlib.util
import json
import os
import sys

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE)
from meant import fits, too_wide

file, *args = sys.argv[sys.argv.index('--') + 1:]
only, neighbors = (args[args.index(flag) + 1].split(',') if flag in args else [] for flag in ('--only', '--neighbors'))
LEAST = 1.0
RAYS = [Vector(way).normalized() for way in ((0.31, 0.52, 0.79), (-0.83, 0.21, 0.47), (0.17, -0.88, -0.41), (0.62, 0.11, -0.77), (-0.41, -0.35, 0.84))]


def meant(name):
    """The build's own `MEANT`, and what its hoses have to reach, `PORTS`. Loading a build draws nothing."""
    spec = importlib.util.spec_from_file_location(name.replace('-', '_') + '_build', os.path.join(ROOT, 'assemblies', name, 'build.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    ports = getattr(module, 'PORTS', {})
    # Some builds use that name for places.
    return getattr(module, 'MEANT', []), ports if isinstance(ports, dict) and all(isinstance(port, str) for all_of in ports.values() for port in all_of) else {}


class Solid:
    def __init__(self, said, points, faces, solid):
        self.name, self.assembly, self.bolt = said['name'], said['assembly'], said['bolt']
        self.hybrid, self.drawn = said.get('hybrid', False), said.get('drawn', False)
        self.points = [Vector(p) for p in points.tolist()]
        self.faces = faces.tolist()
        self.tree = BVHTree.FromPolygons(self.points, self.faces)
        self.solid = BVHTree.FromPolygons(self.points, solid.tolist()) if len(solid) else None
        self.low, self.high = points.min(0).tolist(), points.max(0).tolist()

    def holds(self, p):
        return all(self.low[k] <= p[k] <= self.high[k] for k in range(3))

    def inside(self, p):
        if not self.solid:
            return False
        votes = 0
        for way in RAYS:
            at, skins = p, 0
            for _ in range(80):
                spot, normal, _, _ = self.solid.ray_cast(at, way)
                if spot is None:
                    break
                skins, at = skins + (1 if normal.dot(way) > 0 else -1), spot + way * 0.002
            votes += skins > 0
        # One stray skin may fool one ray.
        return votes >= 4


def spots(a, b, ids):
    """Points of `a` to try: corners within the other's box, and those that come up when each triangle that crosses it is cut into four, down to 2 mm."""
    near = [p for p in a.points if b.holds(p)]
    yield from near[::max(1, len(near) // 1500)]
    ids = sorted(ids)
    todo = [tuple(a.points[k] for k in a.faces[i]) for i in ids[::max(1, len(ids) // 3000)]]
    left = 20000
    while todo and left:
        p, q, r = todo.pop()
        middle = (p + q + r) / 3
        yield middle
        left -= 1
        size = max((p - middle).length, (q - middle).length, (r - middle).length)
        # What's far from the other's skin is all in or all out.
        if size > 1.2 and b.tree.find_nearest(middle, size + 0.1)[0]:
            x, y, z = (p + q) / 2, (q + r) / 2, (r + p) / 2
            todo[:0] = [(p, x, z), (x, q, y), (z, y, r), (x, y, z)]


def depth(a, b):
    hits = a.tree.overlap(b.tree)
    if not hits:
        return 0, None
    deep, where = 0, None
    for x, y, ids in ((a, b, {i for i, _ in hits}), (b, a, {j for _, j in hits})):
        for p in spots(x, y, ids):
            away = y.tree.find_nearest(p)[3] if y.holds(p) else 0
            if away > max(deep, LEAST / 2) and y.inside(p):
                deep, where = away, p
    return deep, where


def load():
    with open(file + '.json', encoding='utf8') as said, open(file + '.bin', 'rb') as data:
        solids = []
        for one in json.load(said):
            points = np.frombuffer(data.read(4 * one['points']), np.float32).reshape(-1, 3)
            faces = np.frombuffer(data.read(4 * one['faces']), np.uint32).reshape(-1, 3)
            solid = np.frombuffer(data.read(4 * one['solid']), np.uint32).reshape(-1, 3)
            solids.append(Solid(one, points, faces, solid))
    os.remove(file + '.json')
    os.remove(file + '.bin')
    return solids, {name: meant(name) for name in {one.assembly for one in solids}}


def main():
    solids, said = load()
    ours = {}
    for one in solids:
        if one.drawn:
            ours.setdefault(one.name, []).append(one)
    solids = [one for one in solids if not one.drawn]
    allowed = {name: pairs for name, (pairs, _) in said.items()}
    with open(os.path.join(HERE, 'overlaps.json'), encoding='utf8') as file:
        known = json.load(file)
    found, used = [], set()
    by_name = {one.name: one for one in solids}
    for name, hose, port in [(name, hose, port) for name, (_, ports) in said.items() if not only or name in only for hose, all_of in ports.items() for port in all_of]:
        # A port of an assembly that isn't here can't be looked at.
        if port not in by_name and name in neighbors:
            continue
        if hose not in by_name or port not in by_name or not by_name[hose].tree.overlap(by_name[port].tree):
            found.append((99, f'{hose} / {port}', "nowhere: the hose doesn't reach its port", False))
    for name, pairs in allowed.items():
        for one, other in pairs:
            if name not in neighbors and too_wide((one, other)):
                allowed[name] = [pair for pair in allowed[name] if pair != (one, other)]
                found.append((99, f"{name}'s MEANT has ('{one}', '{other}')", 'the whole assembly: name what it touches instead', False))

    def deeper(a, b):
        """For a pair that may touch, with a hybrid in it: how deep, where, and how deep it was as we drew it. None when it's no deeper."""
        deep, where = depth(a, b)
        if deep < LEAST or any(one.hybrid and one.name not in ours for one in (a, b)):
            return None
        was = max((depth(one, other)[0] for one in (ours[a.name] if a.hybrid else [a]) for other in (ours[b.name] if b.hybrid else [b])), default=0)
        return (deep, where, was) if deep >= was + LEAST else None

    for i, a in enumerate(solids):
        for b in solids[i + 1:]:
            if only and a.assembly not in only and b.assembly not in only:
                continue
            if a.assembly in neighbors and b.assembly in neighbors:
                continue
            if any(a.low[k] > b.high[k] or b.low[k] > a.high[k] for k in range(3)):
                continue
            same = a.assembly == b.assembly
            may = same and (a.bolt or b.bolt or any(fits(pair, a.name, b.name) for pair in allowed[a.assembly]))
            # Names are the same nowhere else in the car, so a pair with two names holds between assemblies too.
            may = may or not same and any(fits(pair, a.name, b.name) for name in (a.assembly, b.assembly) for pair in allowed[name] if all(pair))
            entry = next((one for one in known if fits(one['pair'], a.name, b.name)), None)
            if a.hybrid or b.hybrid:
                more = deeper(a, b)
                if entry and more:
                    used.add(id(entry))
                if more and (may or entry):
                    deep, where, was = more
                    found.append((deep, f'{a.name} / {b.name}', f'({where.x:.0f}, {where.y:.0f}, {where.z:.0f}), hybrid: {was:.1f} mm as we drew it', False))
                    continue
            if may:
                continue
            deep, where = depth(a, b)
            if deep < LEAST:
                continue
            if entry:
                used.add(id(entry))
            fine = entry and deep <= entry['most'] + 0.5
            if fine and '--all' not in args:
                continue
            said = '' if not entry else f' ({entry["why"]})' if fine else f', known up to {entry["most"]}'
            found.append((deep, f'{a.name} / {b.name}', f'({where.x:.0f}, {where.y:.0f}, {where.z:.0f}){said}', fine))
    for deep, pair, where, _ in sorted(found, reverse=True):
        print(f'{deep:7.1f} mm  {pair}, at {where}')
    if not only:
        for one in known:
            if id(one) not in used and all(any(fits((name, ''), s.name, 'x') for s in solids) for name in one['pair']) and not all(any(fits((name, ''), s.name, 'x') for s in solids if s.assembly in neighbors) for name in one['pair']):
                print(f'    0.0 mm  {one["pair"][0]} / {one["pair"][1]} is in overlaps.json, and they no longer touch')
    if any(one.hybrid for one in solids):
        print('hybrids: ' + ', '.join(sorted(one.name for one in solids if one.hybrid)))
    print(f'{len(solids)} pieces, {sum(not one[3] for one in found)} overlaps that nobody explained')
    sys.stdout.flush()
    os._exit(1 if any(not one[3] for one in found) else 0)


main()
