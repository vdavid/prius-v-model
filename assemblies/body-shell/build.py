"""
Builds the body under its outer panels, as one piece, with Blender: frames of the door and tailgate openings, sills, floor, wheel houses,
and the sides of the engine bay. The openings follow the panels' own lines (assemblies/body/shape.py), inset. Everything else is plain, and
by eye. Run by blender/make.sh.

Places are [left, up, front] in mm from the ground midway between the axles.
"""
import math
import os
import sys

import numpy as np

sys.dont_write_bytecode = True
FOLDER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(FOLDER, '../body'))
sys.path.insert(0, os.path.join(FOLDER, '../../blender'))
from kit import *  # noqa: E402, F403
from shape import *  # noqa: E402, F403
from skin import car, even, moved, panel, rounded  # noqa: E402
import skin as sk  # noqa: E402

PAINT, LINER = 'paint-car', 'plastic-black-grained'
MEANT = []


def band(geo, skin_, loop, rows, open_ends=False, flips=(1, -1)):
    """A frame around an opening: rows of (inset, depth) from the skin's edge inward."""
    loop = even(rounded(loop, 18), 14, not open_ends)
    lines = []
    for inset, deep in rows:
        p, n, *_ = skin_(moved(skin_, loop, inset))
        lines.append(p - n * deep)
    n = len(loop)
    for flip in flips:
        verts = [car(q * [flip, 1, 1]) for line in lines for q in line]
        faces = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(rows) - 1) for i in range(n - (1 if open_ends else 0))]
        # Seen from the opening, in whichever way round the loop runs.
        turn = 1 if (sk.area(loop) > 0) == (flip > 0) else -1
        geo.add(verts, [f[::turn] for f in faces], PAINT, sharp=50)


def wall(geo, mat, points, thick=1.5):
    """A flat or bent sheet through rows of places, on both sides of the car."""
    for flip in (1, -1):
        rows = [[car(np.array(p, float) * [flip, 1, 1]) for p in row] for row in points]
        n = len(rows[0])
        geo.add([v for row in rows for v in row], [(k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i)[::flip] for k in range(len(rows) - 1) for i in range(n - 1)], mat, sharp=40)


def openings(geo):
    rows = size([(-2, 15), (2, 34), (12, 52), (30, 56), (31, 84)], 'guessed', 'frame of the door openings')
    front = sk.join(on('door-front'), on('door-sill'), on('door-mid', back=True), between(upper, B_TOP, BAR_TOP), between(lower, BAR_LOW, BELT_F))
    rear = sk.join(on('door-mid'), on('door-rear'), [level(upper, -1010)], between(upper, C_TOP, B_TOP))
    for loop in (front, rear):
        band(geo, ring, loop, rows)
    # The pillar between the doors, behind both.
    line = np.vstack([on('door-mid', back=True), [B_TOP]])
    line = even(line, 24)
    post = np.vstack([line + [-30, 0], (line + [30, 0])[::-1]])
    for flip in (1, -1):
        p, n, *_ = ring(post, -56)
        k = len(line)
        geo.add([car(q * [flip, 1, 1]) for q in p], [(i, i + 1, 2 * k - 2 - i, 2 * k - 1 - i)[::flip] for i in range(k - 1)], PAINT)
    # Behind the gap between the rear door and the quarter window.
    a, b = level(lower, -1246), level(upper, -1014)
    strip_ = np.array([a - [40, 0], a + [40, 0], b + [40, 0], b - [40, 0]])
    p, *_ = ring(strip_, -14)
    for flip in (1, -1):
        geo.add([car(q * [flip, 1, 1]) for q in p], [(0, 1, 2, 3)[::flip]], LINER)
    # Around the tailgate: from the glass's upper edge down to the bumper, across the middle.
    whole = sk.join(on('tailgate-bottom', gate, True), on('tailgate-side', gate, True), on('taillamp-inner', gate)[2:22], on('rear-glass-side', gate)[1:], [[0, L['rear-glass-side'][-1][1] + 22]])
    band(geo, gate, whole[::-1], [(4, 30), (12, 46), (34, 50), (36, 96)], open_ends=True)


def floor(geo):
    for flip in (1, -1):
        at_ = lambda x0, x1, y0, y1, z0, z1, mat=PAINT: box(geo, mat, -z1, -z0, *sorted((-flip * x0, -flip * x1)), y0, y1, 4)
        at_(0, 705, 205, 212, -930, 1010)
        at_(700, 790, 215, 335, -960, 985)
        at_(0, 560, 372, 380, -2120, -925)
        at_(0, 560, 205, 380, -932, -924)
        # The wall behind the engine.
        at_(0, 640, 300, 880, 1108, 1116)


def wheel_houses(geo):
    r = size(368, 'guessed', 'wheel houses: 42 mm around the tire')
    for z, inner in ((1390, 545), (-1390, 590)):
        turn = np.linspace(-0.12, math.pi + 0.12, 28)
        cross = lambda x, r_: [[x, 326 + r_ * math.sin(t), z + r_ * math.cos(t)] for t in turn]
        out = 852
        # The liner, then the flat inner wall down to the hub's hole.
        wall(geo, LINER, [cross(out, r), cross(inner + 40, r), cross(inner, r - 40), cross(inner, 150)])
        wall(geo, PAINT, [cross(out - 1, r + 5), cross(inner - 2, r + 5)])


def bay(geo):
    """The aprons beside the engine, the strut towers, the rail that carries the fender, and the beam in front with the hood's lock."""
    front, rear = 2020, 1118
    top = lambda z: float(np.interp(z, [1118, 1374, 1720, 2020], [950, 960, 860, 770]))
    zs = np.linspace(rear, front, 16)
    wall(geo, PAINT, [[[600 - 90 * smooth_((z - 1750) / 250), 400, z] for z in zs], [[610 - 90 * smooth_((z - 1750) / 250), top(z) - 24, z] for z in zs], [[622 - 90 * smooth_((z - 1750) / 250), top(z), z] for z in zs], [[690 - 110 * smooth_((z - 1700) / 300), top(z) + 2, z] for z in zs], [[694 - 110 * smooth_((z - 1700) / 300), top(z) - 40, z] for z in zs]])
    tower = size([546, 905, 1318], 'guessed', 'strut towers, by the frame of hard points')
    for flip in (1, -1):
        c = car(np.array(tower) * [flip, 1, 1])
        loft(geo, PAINT, [[c + Vector((r * math.cos(t), r * math.sin(t), h)) for t in np.linspace(0, 2 * math.pi, 32, endpoint=False)] for r, h in ((104, -330), (98, -20), (84, 0), (34, 2), (30, -6))], caps=(False, True))
    rows = [[car([x, 742 + dy - 0.00006 * x * x, 2046 - 0.00042 * x * x + dz]) for dy, dz in ((0, -26), (22, -22), (22, 22), (0, 26), (-22, 22), (-22, -22))] for x in np.linspace(-560, 560, 24)]
    loft(geo, PAINT, rows)


def smooth_(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def roof_inside(geo):
    """The roof's four cross bars."""
    rows = []
    for z in (-1650, -1100, -560, -60):
        half = float(np.interp(z, DITCH_LINE[::-1, 2], DITCH_LINE[::-1, 0])) - 18
        xs = np.linspace(-half, half, 20)
        y = roof(np.stack([np.abs(xs), np.full(20, z)], 1))[0][:, 1]
        rows.append([[car([x, h - 14 - d, z + s]) for d, s in ((0, -32), (12, -22), (12, 22), (0, 32))] for x, h in zip(xs, y)])
    for one in rows:
        loft(geo, PAINT, one)


def build():
    begin((0, 0, 0))
    geo = Geo()
    openings(geo)
    floor(geo)
    wheel_houses(geo)
    bay(geo)
    roof_inside(geo)
    node('body-shell', None, None, geo)


if __name__ == '__main__':
    build()
    finish(os.path.join(FOLDER, 'body-shell.glb'))
