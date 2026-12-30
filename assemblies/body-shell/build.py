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


def band(geo, skin_, loop, rows, open_ends=False, flips=(1, -1), more=lambda uv: 0.0):
    """A frame around an opening: rows of (inset, depth) from the skin's edge inward. `more(uv)`: how much deeper it lies at a place."""
    loop = even(rounded(loop, 18), 14, not open_ends)
    lines = []
    for inset, deep in rows:
        p, n, *_ = skin_(moved(skin_, loop, inset))
        lines.append(p - n * (deep + np.reshape(more(loop) if deep < 60 else 0.0, (-1, 1))))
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
    # A door's front edge swings in when it opens, up to 40 mm.
    ahead = lambda start: lambda uv: 34 * np.clip((start + 60 - uv[:, 0]) / 40, 0, 1) * (uv[:, 1] < 1010)
    band(geo, ring, front, rows, more=ahead(on('door-front')[:, 0].max()))
    band(geo, ring, rear, rows)
    # Behind the front hinges: the post that carries them, with an edge for the door's seal.
    line = even(on('door-front'), 24)
    line = line[(line[:, 1] > 330) & (line[:, 1] < 930)]
    rows_ = [ring(line + [d, 0])[0] - ring(line + [d, 0])[1] * deep for d, deep in ((31, 84), (100, 84), (104, 96))]
    wall(geo, PAINT, [row.tolist() for row in rows_])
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
    """The pans, bent around what hangs below them: a tunnel over the exhaust, a high part over the tank and the rear axle, and a tray behind it. Heights are guesses."""
    def at_(x0, x1, y0, y1, z0, z1, mat=PAINT):
        box(geo, mat, -z1, -z0, -x1, -x0, y0, y1, 3)

    def pan(rows, thick=6):
        """Cross sections from the front to the rear, each from the right to the left."""
        loft(geo, PAINT, [[car([x, y, z]) for z, line in [row] for x, y in line] + [car([x, y + thick, row[0]]) for x, y in reversed(row[1])] for row in rows])

    def section(half, top, low, out=705):
        side = [(half + 22, low), (half + 8, low + 14), (half, top - 22), (half - 22, top)]
        return [(-out, low), *[(-x, y) for x, y in side], *reversed(side), (out, low)]

    pan([(1112, section(222, 505, 335, 640)), (1000, section(222, 470, 290)), (900, section(222, 415, 250)), (560, section(222, 405, 250)), (470, section(222, 400, 250)), (440, section(196, 338, 250)), (-366, section(186, 338, 250))])
    for flip in (1, -1):
        at_(*sorted((flip * 700, flip * 790)), 215, 335, -960, 985)
        # The wall behind the engine, and the step in front of the tank.
        at_(*sorted((flip * 216, flip * 640)), 330, 880, 1108, 1116)
        at_(*sorted((flip * 188, flip * 700)), 250, 447, -372, -364)
        at_(*sorted((flip * 285, flip * 560)), 440, 447, -1500, -1290)
    # The middle of that wall, with openings for the heater's pipes on the left and the expansion valve on the right (assemblies/climate-cabin).
    for x0, x1, y0, y1 in ((-222, -146, 500, 880), (-146, -106, 500, 762), (-146, -106, 844, 880), (-106, 125, 500, 880), (125, 176, 500, 694), (125, 176, 792, 880), (176, 222, 500, 880)):
        at_(x0, x1, y0, y1, 1108, 1116)
    at_(-190, 190, 338, 447, -372, -364)
    at_(-700, 700, 440, 447, -1010, -364)
    at_(-560, 560, 440, 447, -1300, -1010)
    at_(-560, -285, 440, 447, -2140, -1490)
    # On the left the filler comes up behind the axle.
    at_(285, 322, 440, 447, -2140, -1490)
    # Under the third row, then lower for the tray below the load floor (assemblies/load-floor).
    at_(-290, 290, 372, 380, -1766, -1290)
    at_(-290, 290, 340, 380, -1772, -1764)
    at_(-290, 290, 340, 348, -2140, -1766)
    for x in (-290, 283):
        at_(x, x + 7, 372, 447, -1766, -1290)
        at_(x, x + 7, 340, 447, -2140, -1766)
    at_(-290, 290, 366, 447, -1297, -1290)


def wheel_houses(geo):
    """The liners: from the rolled edge of each arch into a tunnel around the wheel, so that nobody looks past it into the body."""
    r = size(372, 'guessed', 'wheel houses: 46 mm around the tire')
    # At full lock the front tire's edge comes in to 488 mm from the middle.
    for z, inner, arch in ((1390, 470, sk.join(on('arch-front-a'), on('arch-front-b'))), (-1390, 555, sk.join(on('arch-rear-a'), on('arch-rear-b')))):
        edge = ring(even(arch, 12), -13)[0]
        turn = np.unwrap(np.arctan2(edge[:, 1] - 326, edge[:, 2] - z))
        order = np.argsort(turn)
        edge, turn = edge[order], turn[order]
        t = np.linspace(turn[0], turn[-1], 60)
        lip = np.stack([np.interp(t, turn, edge[:, k]) for k in range(3)], 1)
        far = np.hypot(lip[:, 1] - 326, lip[:, 2] - z)
        cross = lambda x, r_: [[x, 326 + q * math.sin(a), z + q * math.cos(a)] for q, a in zip(np.broadcast_to(r_, len(t)), t)]
        tunnel = np.maximum(r, far + 4)
        front = z > 0
        # Above the front wheel's middle the liner ends at the strut's tower, and the inner wall has a wide hole for the axle's parts.
        tower = front & (np.abs(tunnel * np.cos(t) - (1340 - z)) < 150) & (np.sin(t) > 0)
        inward = lambda x, r_: [[max(p[0], 655) if up else p[0], *p[1:]] for p, up in zip(cross(x, r_), np.broadcast_to(tower, len(t)))]
        # The rear axle's arm leaves the house to the front, low down.
        hole = 205 if front else np.where((np.cos(t) > 0.25) & (np.sin(t) < 0.45), tunnel, 240)
        wall(geo, LINER, [lip.tolist(), (lip - [9, 0, 0]).tolist(), cross(lip[:, 0].min() - 30, tunnel), inward(inner + 40, tunnel), inward(inner, np.maximum(np.where(tower, tunnel, tunnel - 40), hole)), inward(inner, np.where(tower, tunnel, hole))])
        wall(geo, PAINT, [cross(lip[:, 0].min() - 32, tunnel + 5), inward(inner - 2, tunnel + 5)])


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
    finish(glb('body-shell'))
