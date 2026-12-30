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
sys.path.insert(0, FOLDER)
sys.path.insert(0, os.path.join(FOLDER, '../body'))
sys.path.insert(0, os.path.join(FOLDER, '../../blender'))
from kit import *  # noqa: E402, F403
from shape import *  # noqa: E402, F403
from skin import car, even, moved, panel, rounded  # noqa: E402
import skin as sk  # noqa: E402
import members  # noqa: E402

PAINT, LINER = 'paint-car', 'plastic-black-grained'
# What's bolted to it, goes through it in a rubber, or presses on it.
MEANT = [('body-shell', name) for name in ('front-belt-left-adjuster', 'front-belt-right-adjuster', 'look-cowl-reinforcement-bolt', 'cowl-side-brace', 'front-door-hinge', 'rear-door-hinge', 'front-door-striker', 'rear-door-striker', 'front-door-opening-seal', 'rear-door-opening-seal', 'front-door-seal', 'rear-door-seal', 'tailgate-seal', 'tailgate-strut-bracket',
                                           'front-door-check-strap-bracket', 'rear-door-check-strap-bracket', 'tailgate-hinge-body', 'tailgate-striker', 'front-strut-mount', 'front-strut-bearing', 'front-spring-seat', 'rear-spring-upper-pad',
                                           'front-seat-left-bolt', 'front-seat-right-bolt', 'middle-seat-left-bolt', 'middle-seat-right-bolt', 'middle-seat-center-bolt', 'third-seat-bolt', 'accelerator-bolt', 'front-belt-left-guide', 'front-belt-right-guide', 'middle-belt-left-guide', 'middle-belt-right-guide',
                                           'parking-brake-cable', 'parking-brake-equalizer', 'parking-brake-tunnel-bracket', 'brake-tube-clip', 'rear-speed-wire-bend', 'exhaust-hanger', 'brake-booster', 'brake-pedal-bracket', 'roof-pad', 'engine-side-cover', 'tailgate-sill-plate', 'brake-tube-floor', 'air-duct-end', 'middle-belt', 'kick-panel', 'headlining', 'tailgate-garnish', 'cabin-carpet')]


def band(geo, skin_, loop, rows, open_ends=False, flips=(1, -1), more=lambda uv: 0.0, wide=lambda uv: np.zeros(len(uv)), closes=False, face=None, push=None):
    """A frame around an opening: rows of (inset, depth) from the skin's edge inward. `more(uv)`: how much deeper it lies at a place, `wide(uv)`: how much further in it ends, and `push(uv)`: how much further out of the car its deep outer side stands."""
    loop = even(rounded(loop, 18), 14, not open_ends)
    lines = []
    if closes:
        # Up to the side panel's edge, where the frame lies too deep to meet it.
        k = np.clip((loop[:, 1] - 1225) / 20, 0, 1)[:, None]
        p, n, *_ = skin_(moved(skin_, loop, 3 - 10 * k))
        lines.append(p - n * (29 - 15 * k))
    for inset, deep in rows:
        # Beside that deep side the rear door's front edge swings in, so it stands back a bit.
        back_ = 9 * np.clip(face(loop) / 30, 0, 1) * (deep < 60) * (inset < 20) if face else 0.0
        p, n, *_ = skin_(moved(skin_, loop, inset + np.reshape(wide(loop) * (inset > 27) + back_, (-1, 1))))
        down = np.reshape(more(loop) if deep < 60 else 0.0, (-1, 1))
        if face:
            # A deep, flat side: `face(uv)` mm more between the frame's outer edge and its step.
            down = down + np.reshape(face(loop), (-1, 1)) * min(1, max(0, (deep - 26) / 31))
        lines.append(p - n * (deep + down) + (np.outer(push(loop), [1, 0, 0]) if push and deep < 60 else 0))
    n = len(loop)
    for flip in flips:
        verts = [car(q * [flip, 1, 1]) for line in lines for q in line]
        faces = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(lines) - 1) for i in range(n - (1 if open_ends else 0))]
        # Seen from the opening, in whichever way round the loop runs.
        turn = 1 if (sk.area(loop) > 0) == (flip > 0) else -1
        geo.add(verts, [f[::turn] for f in faces], PAINT, sharp=50)
    return lines[0]


def wall(geo, mat, points, thick=1.5, flips=(1, -1)):
    """A flat or bent sheet through rows of places, on both sides of the car."""
    for flip in flips:
        rows = [[car(np.array(p, float) * [flip, 1, 1]) for p in row] for row in points]
        n = len(rows[0])
        geo.add([v for row in rows for v in row], [(k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i)[::flip] for k in range(len(rows) - 1) for i in range(n - 1)], mat, sharp=40)


def openings(geo):
    rows = size([(-2, 15), (2, 40), (11, 57), (30, 58), (31, 74)], 'guessed', 'frame of the door openings')
    front = sk.join(on('door-front'), on('door-sill'), on('door-mid', back=True), between(upper, B_TOP, BAR_TOP), between(lower, BAR_LOW, BELT_F))
    rear = sk.join(on('door-mid'), on('door-rear'), [level(upper, -1010)], between(upper, C_TOP, B_TOP))
    # A door's front edge swings in when it opens, up to 40 mm.
    ahead = lambda start: lambda uv: 34 * np.clip((start + 60 - uv[:, 0]) / 40, 0, 1) * (uv[:, 1] < 1010)
    band(geo, ring, front, rows, more=ahead(on('door-front')[:, 0].max()), face=pillar_face)
    band(geo, ring, rear, rows, more=ahead(on('door-mid')[:, 0].max()))
    # Behind the front hinges: the post that carries them, with an edge for the door's seal.
    line = even(on('door-front'), 24)
    line = line[(line[:, 1] > 330) & (line[:, 1] < 930)]
    rows_ = [ring(line + [d, 0])[0] - ring(line + [d, 0])[1] * deep for d, deep in ((31, 74), (100, 74), (104, 85))]
    wall(geo, PAINT, [row.tolist() for row in rows_])
    # Behind the gap between the rear door and the quarter window.
    a, b = level(lower, -1246), level(upper, -1014)
    strip_ = np.array([a - [40, 0], a + [40, 0], b + [40, 0], b - [40, 0]])
    p, *_ = ring(strip_, -42)
    for flip in (1, -1):
        geo.add([car(q * [flip, 1, 1]) for q in p], [(0, 1, 2, 3)[::flip]], LINER)
        # Its rear edge comes up to the window, so that what runs in at the gap goes down, and not around it.
        up_ = ring(strip_[1:3], -9)[0]
        geo.add([car(q * [flip, 1, 1]) for q in (p[1], up_[0], up_[1], p[2])], [(0, 1, 2, 3)[::flip]], LINER)
    # Around the tailgate: from the glass's upper edge down to the bumper, across the middle.
    whole = sk.join(on('tailgate-bottom', gate, True), on('tailgate-side', gate, True), on('taillamp-inner', gate)[2:22], on('rear-glass-side', gate)[1:], [[545, 1438], [505, 1458], [0, 1476]])
    edge = band(geo, gate, whole[::-1], [(4, 30), (8, 50), (13, 58), (28, 59), (39, 62), (42, 62), (43, 106)], open_ends=True, closes=True, more=lambda uv: (100 * gutter(uv[:, 1]) + 58 * np.clip((uv[:, 1] - 1180) / 70, 0, 1)) * np.clip((uv[:, 0] - 440) / 60, 0, 1), push=lambda uv: (32 + 34 * np.clip((uv[:, 1] - 1290) / 60, 0, 1)) * (1 - 0.6 * np.clip((uv[:, 1] - 1416) / 36, 0, 1)) * np.clip((uv[:, 1] - 1240) / 50, 0, 1) * np.clip((uv[:, 0] - 470) / 50, 0, 1), wide=lambda uv: 22 * np.clip((uv[:, 1] - 740) / 60, 0, 1) + 26 * gutter(uv[:, 1]) * np.clip((uv[:, 0] - 440) / 60, 0, 1))
    # Between it and the roof's end, under the hinges: the gutter that leads rain to both sides.
    top = edge[(edge[:, 1] > 1405) & (edge[:, 0] >= -1)]
    top = top[np.argsort(top[:, 0])]
    top[0, 0] = 0
    # Under the roof only: from its edge on the side panel comes down.
    across = np.minimum(top[:, 0], DITCH_LINE[-1][0] - 26)
    ends = np.stack([across, roof(np.stack([across, np.full(len(top), -1758.0)], 1))[0][:, 1] - 13, np.full(len(top), -1758.0)], 1)
    # Deep enough for the spoiler's front edge, which dips under the roof as the tailgate opens.
    low = (top + ends) / 2 - [0, 64, 0]
    wall(geo, PAINT, [top.tolist(), low.tolist(), (ends - [0, 62, 0]).tolist(), ends.tolist()])


HOLES = size([(-245, 1003, 14), (-66, 878, 46)], 'measured', 'holes in the tunnel and its side, by what passes: the heater box’s drain hose, and the high-voltage cable below its plate')
REAR_HOLES = size([(-392, -640, 20)], 'measured', 'hole in the rear floor for the 12 V cable’s grommet')
WALL_HOLES = size([(323, 649, 25), (-560, 760, 25), (621, 803, 11)], 'measured', 'holes in the front wall for the grommets of the harnesses, and of the hood lock’s cable')


PAN = size(0.8, 'guessed', 'pans of the floor and the wall to the engine: 0.7 to 0.8 mm is usual')


def floor(geo):
    """The pans, bent around what hangs below them: a tunnel over the exhaust, a high part over the tank and the rear axle, and a tray behind it. Heights are guesses."""
    def at_(x0, x1, y0, y1, z0, z1, mat=PAINT):
        # At its lower or rear side.
        ends = [[x0, x1], [y0, y1], [z0, z1]]
        thin = min(ends, key=lambda one: one[1] - one[0])
        thin[1] = thin[0] + min(PAN, thin[1] - thin[0])
        (x0, x1), (y0, y1), (z0, z1) = ends
        box(geo, mat, -z1, -z0, -x1, -x0, y0, y1, 0.4)

    def pan(rows, holes=(), thick=PAN, upright=False):
        """A sheet through cross sections from the front to the rear, each from the right to the left. `holes`: (x, z, radius), each with its rim.
        `upright`: a wall, whose sections are given from below upward, with z where a floor has its height."""
        put = (lambda x, h, z: car([x, z, h])) if upright else (lambda x, h, z: car([x, h, z]))
        def split(line, n):
            line = np.array(line, float)
            at = np.concatenate([[0], np.cumsum(np.maximum(np.linalg.norm(np.diff(line, axis=0), axis=1), 1e-6))])
            return np.vstack([np.linspace(line[k], line[k + 1], c + 1)[: c + (k == len(n) - 1)] for k, c in enumerate(n)])
        # As many steps in each cross section, so that they join up.
        many = [max(1, int(max(np.linalg.norm(np.subtract(line[k + 1], line[k])) for _, line in rows) / 14)) for k in range(len(rows[0][1]) - 1)]
        grid, zs = [], []
        for (z0, a), (z1, b) in zip(rows[:-1], rows[1:]):
            a, b = split(a, many), split(b, many)
            c = max(1, int(abs(z1 - z0) / 14))
            for t in np.linspace(0, 1, c + 1)[:-1]:
                grid.append(a + (b - a) * t), zs.append(z0 + (z1 - z0) * t)
        grid.append(split(rows[-1][1], many)), zs.append(rows[-1][0])
        grid, zs = np.array(grid), np.array(zs)
        n, m = grid.shape[:2]
        # The points nearest to a hole move onto its rim.
        gone = np.zeros((n - 1, m - 1), bool)
        zz = np.repeat(zs[:, None], m, 1)
        for x, z, r in holes:
            d = np.stack([grid[..., 0] - x, zz - z], -1)
            far = np.linalg.norm(d, axis=-1)
            inside_ = far < r + 5
            for i in range(n - 1):
                for j in range(m - 1):
                    gone[i, j] |= np.linalg.norm([(grid[i, j, 0] + grid[i + 1, j + 1, 0]) / 2 - x, (zs[i] + zs[i + 1]) / 2 - z]) < r + 3
            edge = np.zeros((n, m), bool)
            for i, j in np.argwhere(gone & (np.linalg.norm(np.stack([(grid[:-1, :-1, 0] + grid[1:, 1:, 0]) / 2 - x, (zz[:-1, :-1] + zz[1:, 1:]) / 2 - z], -1), axis=-1) < r + 3)):
                edge[i : i + 2, j : j + 2] = True
            for i, j in np.argwhere(edge):
                if far[i, j] > 1e-3:
                    grid[i, j, 0], zz[i, j] = x + d[i, j, 0] / far[i, j] * r, z + d[i, j, 1] / far[i, j] * r
        top = [put(grid[i, j, 0], grid[i, j, 1] + thick, zz[i, j]) for i in range(n) for j in range(m)]
        low = [put(grid[i, j, 0], grid[i, j, 1], zz[i, j]) for i in range(n) for j in range(m)]
        faces, count = [], {}
        for i in range(n - 1):
            for j in range(m - 1):
                if not gone[i, j]:
                    q = (i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j)
                    faces.append(q)
                    for a, b in zip(q, q[1:] + q[:1]):
                        count[a, b] = True
        k = n * m
        rims = [(b, a, a + k, b + k) for a, b in count if (b, a) not in count]
        up = (top[faces[0][1]] - top[faces[0][0]]).cross(top[faces[0][3]] - top[faces[0][0]]).dot(top[0] - low[0]) > 0
        flip = (lambda f: f) if up else (lambda f: f[::-1])
        geo.add(top + low, [flip(f) for f in faces] + [flip(tuple(v + k for v in f[::-1])) for f in faces] + [flip(r) for r in rims], PAINT, sharp=40)

    def section(half, top, low, out=705):
        side = [(half + 22, low), (half + 8, low + 14), (half, top - 22), (half - 22, top)]
        return [(-out, low), *[(-x, y) for x, y in side], *reversed(side), (out, low)]

    # On the right, the hybrid battery's cooling duct lies in a trough beside the tunnel's flat.
    trough = [(-705, 254.5), (-224, 254.5), (-218, 292), (-60, 292), (-55, 337), (172, 337), (194, 315), (202, 268), (216, 254.5), (705, 254.5)]
    # The flat carries the battery, up to z 672, under the console's cup holders.
    pan([(1112, section(222, 505, 335, 640)), (1000, section(204, 470, 290)), (900, section(194, 411, 254.5)), (745, section(214, 401, 254.5)), (710, section(214, 401, 254.5)), (672, section(196, 338, 254.5)), (-84, section(194, 337, 254.5)), (-89, trough), (-318, trough)], HOLES)
    # Behind it two air ducts come up beside each other.
    for x0, x1 in ((-186, -100), (-20, 20), (100, 186)):
        at_(x0, x1, 334, 337, -366, -316)
    for flip in (1, -1):
        # The step in front of the tank.
        at_(*sorted((flip * 194, flip * 668)), 286, 443, -372, -364)
        at_(*sorted((flip * 285, flip * 440)), 444, 448, -1500, -1290)
        # Over the springs, and from there out to the wheel's house.
        at_(*sorted((flip * 440, flip * 497)), 470, 474, -1500, -1290)
        at_(*sorted((flip * 497, flip * 634)), 470, 474, -1424, -1240)
        at_(*sorted((flip * 560, flip * 646)), 440, 443, -1770, -1545)
    # The wall behind the engine. On the left it stands further in front behind the brake pedal, with holes for the steering shaft and the booster's rod.
    for x0, x1, y0, y1, z in ((216, 234, 335, 880, 1108), (234, 296, 494, 880, 1108), (296, 304, 335, 880, 1108), (432, 600, 335, 880, 1108),
                              (300, 336, 688, 868, 1194), (372, 436, 688, 868, 1194), (336, 372, 688, 750, 1194), (336, 372, 784, 868, 1194)):
        at_(x0, x1, y0, y1, z, z + (8 if z < 1150 else 3))
    for x0, x1, y0, y1 in ((-640, -216, 330, 880), (304, 432, 335, 688), (600, 640, 335, 880)):
        pan([(y0, [(x0, 1108), (x1, 1108)]), (y1, [(x0, 1108), (x1, 1108)])], [h for h in WALL_HOLES if x0 < h[0] < x1], upright=True)
    for x in (298, 430):
        at_(x, x + 6, 688, 868, 1108, 1197)
    at_(300, 436, 682, 690, 1108, 1197)
    # The middle of that wall, with openings for the heater's pipes on the left and the expansion valve on the right (assemblies/climate-cabin).
    for x0, x1, y0, y1 in ((-222, -146, 500, 880), (-146, -106, 500, 762), (-146, -106, 844, 880), (-106, 125, 500, 880), (125, 176, 500, 694), (125, 176, 792, 880), (176, 222, 500, 880)):
        at_(x0, x1, y0, y1, 1108, 1116)
    # Between them, with openings for the two air ducts to the rear.
    for x0, x1, y0, y1 in ((-184, -100, 338, 443), (-42, 42, 338, 443), (100, 184, 338, 443)):
        at_(x0, x1, y0, y1, -372, -364)
    pan([(-382, [(-680, 440), (680, 440)]), (-1010, [(-680, 440), (680, 440)])], REAR_HOLES)
    for x0, x1 in ((-668, -100), (-42, 42), (100, 668)):
        at_(x0, x1, 440, 443, -386, -364)
    at_(-560, 560, 440, 443, -1300, -1010)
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


def wheel_houses(geo, ends=(1390, -1390), flips=(1, -1), steel=False):
    """The liners, parts of their own that assemblies/outside-fittings draws: from the rolled edge of each arch into a tunnel around the wheel, so that nobody looks past it into the body.
    `steel`: the rear wheel's house itself, 7 mm around the liner. The damper stands in a pocket of it, which the liner leaves open."""
    r = size(372, 'guessed', 'wheel houses: 46 mm around the tire')
    for z, arch in ((1390, sk.join(on('arch-front-a'), on('arch-front-b'))), (-1390, sk.join(on('arch-rear-a'), on('arch-rear-b')))):
        if z not in ends:
            continue
        front = z > 0
        edge = ring(even(arch, 12), -13)[0]
        turn = np.unwrap(np.arctan2(edge[:, 1] - 326, edge[:, 2] - z))
        order = np.argsort(turn)
        edge, turn = edge[order], turn[order]
        t = np.linspace(turn[0], turn[-1], 90)
        lip = np.stack([np.interp(t, turn, edge[:, k]) for k in range(3)], 1)
        far = np.hypot(lip[:, 1] - 326, lip[:, 2] - z)
        cross = lambda x, r_: [[a, 326 + q * math.sin(b), z + q * math.cos(b)] for a, q, b in zip(np.broadcast_to(x, len(t)), np.broadcast_to(r_, len(t)), t)]
        tunnel = np.maximum(r, far + 4)
        if not front:
            # The 12 V battery stands right behind it.
            tunnel = np.where(np.sin(t) > 0.3, np.minimum(tunnel, 374), tunnel)
        along, up = tunnel * np.cos(t), np.sin(t) > 0
        if front:
            # At full lock the tire's edge comes in to 488 mm from the middle. Above the wheel the liner ends at the spring.
            above = (np.sin(t) > np.where(along > 0, 0.5, 0.3))
            inner, hole = np.where(above, 676, 466), np.where(above, tunnel, 212)
        else:
            # The damper stands in a pocket. In front of the wheel the axle's arm comes through, and behind it the filler's pipe passes inside.
            pocket = up & (np.abs(along + (87 if steel else 72)) < (124 if steel else 104))
            arm = (np.cos(t) > 0.25) & (np.sin(t) < 0.45)
            ahead = (np.cos(t) > 0.25) & up
            # Above the arm it's closed again: else one looks from outside at the floor over the tank.
            open_ = arm | (ahead & (np.sin(t) < 0.66))
            inner, hole = np.where(pocket, 499 if steel else 652, np.where(open_, 690, np.where(ahead, 668, 652))), np.where(open_ | (pocket & (not steel)), tunnel, 240)
            if steel:
                tunnel, inner = tunnel + 2, np.where(pocket, inner, inner - 7)
                hole = np.where(open_ | (np.sin(t) < 0.12), tunnel - 8, 200 + 0 * t)
                wide = lip[:, 0] - 40
                rows = [cross(wide, tunnel), cross(np.minimum(wide, inner + 12), tunnel), cross(inner, np.maximum(tunnel - 14, hole)), cross(inner, hole)]
                keep = (np.sin(t) > -0.15) | (z + tunnel * np.cos(t) < z)
                members.sheet(geo, [[list(p) for p, k in zip(row, keep) if k] for row in rows], members.T['wheel house'], side=-1)
                continue
        start = lip[:, 0].min() - 30
        wall(geo, LINER, [lip.tolist(), (lip - [9, 0, 0]).tolist(), cross(start, tunnel), cross(np.minimum(start, inner + 12), tunnel), cross(inner, np.maximum(tunnel - 14, hole)), cross(inner, hole)], flips=flips)


APRON = size(676, 'guessed', 'aprons beside the engine: outside of the fuse box’s foot and the coolant tank, which reach 665 mm from the middle')
# Around the spring: its axis at two heights, [left, up, front], and the tower's radius there.
TOWER = size([(563, 723, 1345, 98), (557, 850, 1332, 91), (557, 862, 1329, 84), (557, 867, 1328, 80), (556, 880, 1325, 78), (556, 908, 1322, 74)], 'measured', 'strut towers: around the springs and their mounts of the suspension’s own model')


def bay(geo):
    """The aprons beside the engine, the strut towers, and the rail that carries the fender."""
    zs = np.r_[np.linspace(1120, 1400, 12), np.linspace(1424, 1790, 14)]
    # Above the wheel house, and low where fuse box and coolant tank stand on it.
    foot = lambda z: 326 + math.sqrt(max(0.0, 388**2 - (z - 1390) ** 2)) if abs(z - 1390) < 388 else 326
    top = lambda z: float(np.interp(z, [1120, 1375, 1430, 1790], [935, 925, 728, 726]))
    foot_ = lambda z: min(foot(z), top(z) - 6)
    wall(geo, PAINT, [[[APRON, max(420, foot_(z)), z] for z in zs], [[APRON, top(z) - 3, z] for z in zs], [[APRON + 4, top(z), z] for z in zs], [[694, top(z) + 1, z] for z in zs]])
    for flip in (1, -1):
        # Its inner front side is flat where the brake fluid's tank stands.
        flat = lambda t, y: 34 * smooth_((y - 862) / 5) * max(0.0, math.cos(t - 2.28)) ** 4
        turn = np.linspace(0, 2 * math.pi, 37)
        rows = [[(x + (q - flat(t, y)) * math.cos(t), y, z + (q - flat(t, y)) * math.sin(t)) for t in turn] for x, y, z, q in TOWER]
        x, y, z, _ = TOWER[-1]
        rows += [[(x + q * math.cos(t), y + d, z + q * math.sin(t)) for t in turn] for q, d in ((40, 1), (38, -3))]
        members.towers(geo, rows)
        break


def lamp_support(geo, flip):
    """From the apron to the lock's beam, below the lamp. Bolted, so it's a part of its own: assemblies/outside-fittings."""
    loft(geo, PAINT, [[car([flip * (a + d), 712 + h, b]) for d, h in ((-8, -9), (8, -9), (8, 9), (-8, 9))][::flip] for a, b in ((667, 1794), (636, 1846), (556, 1912))], caps=(False, False))


def lock_beam(geo):
    """The beam in front with the hood's lock, bolted too."""
    rows = [[car([x, 742 + dy - 0.00006 * x * x, 2046 - 0.00042 * x * x + dz]) for dy, dz in ((0, -26), (22, -22), (22, 22), (0, 26), (-22, 22), (-22, -22))] for x in np.linspace(-560, 560, 24)]
    loft(geo, PAINT, rows, caps=(False, False))


def smooth_(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def build():
    begin((0, 0, 0))
    geo = Geo()
    openings(geo)
    floor(geo)
    bay(geo)
    wheel_houses(geo, ends=(-1390,), steel=True)
    members.members(geo, os.environ.get('ONLY', '').split(',') if os.environ.get('ONLY') else None)
    node('body-shell', None, None, geo, **FROM)


if __name__ == '__main__':
    build()
    finish(os.path.join(FOLDER, 'body-shell.glb'))
