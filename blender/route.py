"""
Finds a way for a hose around everything that's in its way. node blender/route.mjs calls it, and says how.

It walks through the free space on a grid of 6 mm (A*), keeps away from what's near, and then pulls the line smooth. All in the car's millimeters.
"""
import heapq
import json
import math
import os
import sys

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

file, *_ = sys.argv[sys.argv.index('--') + 1:]
with open(file + '.json', encoding='utf8') as said, open(file + '.bin', 'rb') as data:
    asked, pieces = json.load(said)
    things = []
    for one in pieces:
        points = np.frombuffer(data.read(4 * one['points']), np.float32).reshape(-1, 3)
        faces = np.frombuffer(data.read(4 * one['faces']), np.uint32).reshape(-1, 3)
        things.append((one['name'], points, faces))
os.remove(file + '.json')
os.remove(file + '.bin')
points, faces, whose = [], [], []
for k, (_, p, f) in enumerate(things):
    faces += (f + len(points)).tolist()
    whose += [k] * len(f)
    points += p.tolist()
TREE = BVHTree.FromPolygons(points, faces)
GRID, WISH = 6.0, 10.0


def room(p, most=60.0):
    """How far it is to the nearest skin, and whose."""
    _, _, face, far = TREE.find_nearest(p, most)
    return (most, None) if face is None else (far, things[whose[face]][0])


def leg(start, goal, radius):
    """The cheapest way between two places."""
    key = lambda p: tuple(round(v / GRID) for v in p)
    spot = lambda k: Vector(k) * GRID
    a, b = key(start), key(goal)
    cost, came, known = {a: 0.0}, {}, {}
    todo = [(0.0, a)]
    steps = [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)]
    while todo:
        _, here = heapq.heappop(todo)
        if here == b:
            break
        if len(cost) > 400000:
            return None
        for step in steps:
            there = tuple(h + s for h, s in zip(here, step))
            if there not in known:
                free = room(spot(there), radius + WISH)[0] - radius
                near = min((spot(there) - start).length, (spot(there) - goal).length)
                known[there] = None if free < 2 and near > 25 else 1 + 3 * max(0, 1 - free / WISH) ** 2
            if known[there] is None:
                continue
            now = cost[here] + math.hypot(*step) * GRID * known[there]
            if now < cost.get(there, 1e9):
                cost[there], came[there] = now, here
                heapq.heappush(todo, (now + (spot(there) - goal).length, there))
    else:
        return None
    line = [b]
    while line[-1] in came:
        line.append(came[line[-1]])
    return [start, *[spot(k) for k in line[::-1][1:-1]], goal]


def smooth(line, radius, fixed):
    """Shortens and rounds it, as long as nothing comes nearer than 3 mm."""
    # Even steps first.
    out = [line[0]]
    for p in line[1:]:
        while (p - out[-1]).length > 8:
            out.append(out[-1] + (p - out[-1]).normalized() * 8)
    out.append(line[-1])
    for _ in range(400):
        for i in range(2, len(out) - 2):
            if any((out[i] - f).length < 8 for f in fixed):
                continue
            want = (out[i - 2] * -1 + out[i - 1] * 4 + out[i + 1] * 4 + out[i + 2] * -1) / 6 * 0.5 + (out[i - 1] + out[i + 1]) / 2 * 0.5
            free, before = room(want, radius + 5)[0], room(out[i], radius + 5)[0]
            if free > radius + 3 or free >= before:
                out[i] = want
    return out


for hose in asked:
    radius, way = hose['radius'], [Vector(p) for p in hose['points']]
    line = way[:2]
    for a, b in zip(way[1:-2], way[2:-1]):
        part = leg(a, b, radius)
        if not part:
            print(f"{hose['name']}: no way from {tuple(round(v) for v in a)} to {tuple(round(v) for v in b)}")
            line = None
            break
        line += part[1:]
    if not line:
        continue
    line.append(way[-1])
    line = smooth(line, radius, way[1:-1])
    # A point every 40 mm is enough for the spline.
    kept, since = [line[0], line[1]], 0
    for p, q in zip(line[1:-2], line[2:-1]):
        since += (q - p).length
        if since > 40:
            kept.append(q)
            since = 0
    kept = [p for p in kept if (p - line[-1]).length > 22] + [line[-1]]
    off = hose['back']
    tight = {}
    for p in line[2:-2]:
        free, name = room(p)
        if name and free - radius < 12 and free - radius < tight.get(name, 99):
            tight[name] = free - radius
    print(f"{hose['name']}: {sum((q - p).length for p, q in zip(line, line[1:])):.0f} mm long, " + ', '.join(f'{far:.0f} from {name}' for name, far in sorted(tight.items(), key=lambda one: one[1])[:6]))
    print('  P(' + ', '.join('(' + ', '.join(f'{v + o:.0f}' for v, o in zip(p, off)) + ')' for p in kept) + ')')
