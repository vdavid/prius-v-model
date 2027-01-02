"""
Both door mirrors of a Prius Plus (ZVW40), from the inside out: the cast foot on the door, the folding motor on it, the housing on that, and what the
housing holds: the glass with its adjuster, the turn signal, and the painted cover.

    blender/make.sh door-mirrors

In the car's millimeters: x to its left, y up, z to the front. The left one is drawn, and the right one has the same meshes below a node that mirrors.
The outside follows mirror_head.py, which fit/fit.py read off eight photos. What there is inside is the catalog's drawing 87C875C, and how it looks
is the teardown of a sibling's mirror: CLAUDE.md.
"""
import importlib.util
import math
import os
import sys

import numpy as np
from mathutils import Matrix, Vector

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '../body'), os.path.join(HERE, '../../blender')]
import bpy  # noqa: E402
import details as D  # noqa: E402
import mirror_head as H  # noqa: E402
from bay import axes, toward  # noqa: E402
from gears import *  # noqa: E402, F403
from kit import Geo, begin, box, circle, fillet, finish, lathe, loft, mesh_of, node, rect, revolve, size, slab, spline, standard, to_blender, tube  # noqa: E402
import shape  # noqa: E402
from skin import car  # noqa: E402

V = Vector
BLACK, GRAIN, PAINT, CAST, STEEL, ZINC, WHITE, CLEAR = 'plastic-black', 'plastic-black-grained', 'paint-car', 'aluminum-cast', 'steel-bare', 'steel-zinc-plated', 'plastic-white', 'lamp-clear'
TO_KIT = Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))

PIVOT = size([858, 998, 880], 'guessed', 'the axis it folds around, and the height of the ring it stands on: in the middle of the foot, under the housing')
GLASS = size([916, 1075, 811], 'measured', "the glass's middle, off three photos from behind: 167 x 123 mm, ± 5")
YAW = size(3, 'guessed', 'how far the glass looks to the car at rest, in degrees, as its rim does')
BALL = size([916, 1075, 821], 'guessed', 'the ball it tilts on: behind its middle')
RODS = size({'tilt': [916, 1051], 'swing': [892, 1075]}, 'guessed', "where the adjuster's two rods push: below and beside the ball, 24 mm away")
GAP = size(0.5, 'guessed', 'half a gap between two covers')
WALL = size(2.3, 'guessed', 'walls of molded covers')

MEANT = [('mirror-cover-', 'mirror-housing-'), ('mirror-bolt', 'mirror-base'), ('mirror-hinge-screw', 'mirror-'), ('mirror-housing-screw', 'mirror-'), ('mirror-arm-screw', 'mirror-'), ('mirror-adjuster-screw', 'mirror-'), ('mirror-lamp-screw', 'mirror-'),
         ('mirror-foot-', 'mirror-base'), ('mirror-gasket', 'mirror-'), ('mirror-harness', 'mirror-'), ('mirror-wires', 'mirror-'), ('mirror-lamp-body', 'mirror-turn-signal'), ('mirror-lamp-', 'mirror-housing-'), ('mirror-turn-signal', 'mirror-housing-'),
         ('mirror-glass-', 'mirror-glass-'), ('mirror-ball', 'mirror-'), ('mirror-rod', 'mirror-'), ('mirror-fold-', 'mirror-fold-'), ('mirror-fold-', 'mirror-post'), ('mirror-post', 'mirror-'), ('mirror-adjuster', 'mirror-housing-'), ('mirror-lamp-foam', 'mirror-'), ('mirror-plug', 'mirror-harness'), ('mirror-clip', 'mirror-')]


# ---------------------------------------------------------------- Tools


def bare(grid):
    """The outward direction at each point of a grid of rows around the head."""
    p = np.asarray(grid, float)
    n = np.cross(np.gradient(p, axis=1), np.gradient(p, axis=0))
    long = np.linalg.norm(n, axis=2, keepdims=True)
    return n / np.maximum(long, 1e-9)


def walled(geo, mat, grid, thick, closed=False, skip=lambda p, k: False, sharp=38, inner=None, normals=True):
    """
    A wall: `grid[i][k]`, rows around and columns across, is its outer face, and it's `thick` toward its back. Cells whose middle `skip` names are left out,
    and every open edge gets its narrow side. `normals`: smooth ones, by the grid itself; else by angle.
    """
    p = np.asarray(grid, float)
    n = bare(p)
    if closed:
        big = np.concatenate([p[-2:-1], p, p[1:2]])
        n = bare(big)[1:-1]
    q = p - n * thick
    rows, cols = p.shape[:2]
    solid = np.array([[not skip((p[i, k] + p[i + 1, k + 1]) / 2, k) for k in range(cols - 1)] for i in range(rows - 1)])
    at = lambda i, k: i * cols + k
    front, back, rim = [], [], []
    for i in range(rows - 1):
        for k in range(cols - 1):
            if not solid[i, k]:
                continue
            a, b, c, d = at(i, k), at(i, k + 1), at(i + 1, k + 1), at(i + 1, k)
            front.append((a, b, c, d))
            back.append((d, c, b, a))
            wrap = lambda j: j % (rows - 1) if closed else j
            for (di, dk), (s, t) in (((0, -1), (d, a)), ((0, 1), (b, c)), ((-1, 0), (a, b)), ((1, 0), (c, d))):
                j, m = wrap(i + di), k + dk
                if 0 <= j < rows - 1 and 0 <= m < cols - 1 and solid[j, m]:
                    continue
                rim.append((s, t))
    size_ = rows * cols
    P, Q = [car(x) for x in p.reshape(-1, 3)], [car(x) for x in q.reshape(-1, 3)]
    N = [(car(v) - car((0, 0, 0))).normalized() if np.linalg.norm(v) > 0.5 else None for v in n.reshape(-1, 3)]
    fine = normals and all(v is not None for v in N)
    geo.add(P, front, mat, normals=N if fine else None, sharp=sharp)
    geo.add(Q, back, inner or mat, normals=[-v for v in N] if fine else None, sharp=sharp)
    geo.add(P + Q, [(t, s, s + size_, t + size_) for s, t in rim], mat, sharp=20)
    return geo


def kitted(geo):
    """What was drawn in the car's millimeters, in the kit's."""
    return Geo().put(geo, TO_KIT)


def pair(name, at, geo=None, on=None, look=False, shape=None, way=None, **extras):
    """A node on both sides, with one mesh that's already in the kit's frame. `on`: what carries it, without its side. `shape`: from the library."""
    data = mesh_of(name, geo, car(at)) if geo else None
    for hand in ('left', 'right'):
        above = f'{on}-{hand}' if on else f'door-mirrors-on-front-door-{hand}'
        if shape:
            standard(f'{name}-{hand}', above, car(at), shape, car(way) - car((0, 0, 0)), **extras)
        elif look:
            node(f'{name}-{hand}', above, car(at), **extras)
            node(f'look-{name}-{hand}', f'{name}-{hand}', car(at), mesh=data)
        else:
            node(f'{name}-{hand}', above, car(at), mesh=data, **extras)
        if not on:
            # The whole mirror goes along with the door's skin, and all that hangs on this node with it.
            bpy.data.objects[f'{name}-{hand}'].location += to_blender(car(ON_SKIN)) - to_blender(car((0, 0, 0)))


def screw(at, way, long=10, r=2.0, head=4.2, torx=False):
    """A self-tapping screw: `at` is under its head, `way` points out of the hole."""
    here = toward(at, way)
    g = lathe(Geo(), ZINC, [(head, 0), (head, 1.2), (head * 0.8, 2.4), (head * 0.3, 2.9), (0.05, 2.9)], here, 18)
    lathe(g, ZINC, [(0.05, -long - 1), (r * 0.55, -long), (r, -long + 2), (r, 0)], here, 12)
    for k in range(int(long / 1.6)):
        lathe(g, ZINC, [(r, -1.4 - 1.6 * k), (r * 1.22, -1.0 - 1.6 * k), (r, -0.6 - 1.6 * k)], here, 12)
    for turn in (0, 60, 120) if torx else (0, 90):
        box(slot := Geo(), 'paint-black', -head * 0.5, head * 0.5, -0.45, 0.45, 2.6, 3.0, 0)
        g.put(slot, here @ Matrix.Rotation(math.radians(turn), 4, 'Z'))
    return kitted(D.has(g, 'thread'))


# ---------------------------------------------------------------- The outside, off photos


def cover():
    """The painted cover: one piece from its rim to the front. Its fold, and the tongue beside the lamp, are in the skin's own lines."""
    a = np.linspace(-np.pi, np.pi, 181)
    f0 = H.edge(a) + GAP / 80
    t = np.r_[0, 0.006, 0.02, np.linspace(0.05, 1, 44)[:-1], 0.99, 0.998]
    t = np.sort(t)
    grid = [[H.place(x, s + (math.pi / 2 - s) * k, -0.7 * max(0, 1 - k / 0.012) ** 2) for k in t] for x, s in zip(a, f0)]
    g = walled(Geo(), PAINT, grid, WALL, closed=True)
    # Its middle, where all rows meet.
    ring = [row[-1] for row in grid[:-1]]
    for back in (0, WALL):
        mid = H.place(0, math.pi / 2) - [0, 0, back]
        pts = [car(np.array(p) - [0, 0, back]) for p in ring] + [car(mid)]
        n = len(ring)
        up = car((0, 0, 1)) - car((0, 0, 0))
        g.add(pts, [((k + 1) % n, n, k) if back else (k, n, (k + 1) % n) for k in range(n)], PAINT, normals=[up if not back else -up] * (n + 1))
    h = Geo()
    # Eight claws behind it, that snap over the housing's rim.
    for x in np.radians([-168, -146, 8, 35, 62, 90, 120, 155]):
        p, q = H.place(x, float(H.edge(x)) + 0.10, -WALL), H.place(x, float(H.edge(x)) + 0.10, -WALL - 8)
        inward = V(q - p).normalized()
        here = toward(p, inward, V((-math.sin(x), math.cos(x), 0)))
        box(claw := Geo(), PAINT, -4, 4, -0.9, 0.9, -0.6, 3.6, 0.3)
        box(claw, PAINT, -4, 4, -1.9, 0.9, 2.4, 3.6, 0.3)
        h.put(claw, here)
    g.put(kitted(h), Matrix.Identity(4))
    return D.has(g, 'molding', 'clips', 'parting-line')


def wall_at(x, y, back=9.0):
    """The housing's front wall at a place seen from the front."""
    a, h = math.atan2(y - H.MIDDLE[1], x - H.MIDDLE[0]), math.hypot(x - H.MIDDLE[0], y - H.MIDDLE[1])
    lo, hi = 0.0, math.pi / 2
    for _ in range(30):
        mid = (lo + hi) / 2
        p = H.place(a, mid, -back, fold=False)
        lo, hi = (mid, hi) if math.hypot(p[0] - H.MIDDLE[0], p[1] - H.MIDDLE[1]) > h else (lo, mid)
    return float(H.place(a, lo, -back, fold=False)[2])


ARM = [(884, 1040, 853.6), (872, 1112, 853.6), (904, 1123, 853.6)]
LUGS = [(884, 1054), (946, 1104), (942, 1043)]  # the adjuster's three ears
LAMP_SCREWS = [(918, 1037), (985, 1054)]


def holes_in_wall(p, column):
    x, y, z = p
    if y < 1015 and math.hypot(x - PIVOT[0], z - PIVOT[2]) < 34:
        return True  # the post comes up here
    if column < 18:
        return False  # the rim and the outside
    if x < 909 and y < 1066:
        return True  # the folding motor reaches through here
    if abs(x - 916) < 17 and abs(y - 1075) < 13:
        return True  # behind the adjuster: its wires
    if abs(x - 955) < 11 and abs(y - 1056) < 7:
        return True  # the lamp's plug
    return abs(x - 985) < 9 and abs(y - 1082) < 10 or abs(x - 838) < 11 and abs(y - 1100) < 9


def housing():
    """
    The black housing: the rim around the glass and a funnel behind it, the lower side below the lamp, the step that the cover sits on, and a front wall
    with openings and ribs, which nobody sees until the cover is off.
    """
    a = np.linspace(-np.pi, np.pi, 289)
    grid = []
    for x in a:
        o, e = float(H.opening(x)), float(H.edge(x)) - GAP / 80
        lamp = H.LAMP[0] - 0.02 < x < H.LAMP[1] + 0.02
        top = float(H.low(min(max(x, H.LAMP[0]), H.LAMP[1]))) - GAP / 80 if lamp else e
        if top > e:
            top = e
        rim = H.place(x, o, 0, fold=False)
        mid = np.array([*GLASS[:2], 0])
        deep = lambda by, z: np.array([*(mid + (rim - mid) * by)[:2], z])
        row = [deep(0.6, max(826.5, rim[2] + 27)), deep(0.8, max(826.5, rim[2] + 27)), deep(1.0, rim[2] + 25), deep(1.025, rim[2] + 20), deep(1.035, rim[2] + 15), deep(1.03, rim[2] + 7), deep(1.008, rim[2] + 1.2), rim + [0, 0, 0.0]]
        row += [H.place(x, o + (top - o) * k, 0, fold=False) for k in (0.05, 0.12, 0.25, 0.4, 0.55, 0.7, 0.85, 1)]
        deep_in = 15 - 9 * min(1, max(0, (x + 0.85) / 0.35))  # less at the tip, where the glass comes near
        row += [H.place(x, top + 0.004, -4 if not lamp else -deep_in, fold=False)]
        if lamp:
            row += [H.place(x, top + (e - top) * 0.5 + 0.004, -deep_in - 1, fold=False), H.place(x, e + 0.03, -deep_in, fold=False)]
        else:
            row += [H.place(x, top + 0.03, -7, fold=False), H.place(x, top + 0.05, -8.4, fold=False)]
        s = e + 0.09
        row += [H.place(x, s + (math.pi / 2 - 0.03 - s) * k, -9, fold=False) for k in np.linspace(0, 1, 44)]
        grid.append(row)
    g = walled(Geo(), GRAIN, grid, WALL - 0.3, closed=True, skip=holes_in_wall, normals=False, sharp=40, inner=BLACK)
    h = Geo()
    # A hole in the lowest place lets rain out.
    lathe(h, 'paint-black', [(2.5, -0.4), (2.5, 0.3), (0.05, 0.3)], toward(H.place(-1.75, float(H.opening(-1.75)) + 0.25, 0, fold=False), (0, -1, 0)), 12)
    # Ribs between the wall and the cover.
    for line in ([(895, 1085), (925, 1092), (955, 1094), (990, 1092)], [(900, 1050), (905, 1075), (908, 1100), (908, 1118)], [(965, 1064), (968, 1085), (966, 1105), (962, 1120)], [(925, 1056), (940, 1058)], [(850, 1080), (875, 1084), (895, 1085)], [(1000, 1062), (998, 1080), (992, 1096)]):
        pts = [V((*line[0], 0)).lerp(V((*line[-1], 0)), k / 8) for k in range(9)] if len(line) == 2 else [V((float(np.interp(s, range(len(line)), [q[0] for q in line])), float(np.interp(s, range(len(line)), [q[1] for q in line])), 0)) for s in np.linspace(0, len(line) - 1, 13)]
        rows = []
        for k, q in enumerate(pts):
            d = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
            side = V((-d.y, d.x, 0)) * 0.8
            z = wall_at(q.x, q.y)
            rows.append([V((*(q + side)[:2], z - 0.8)), V((*(q + side)[:2], z + 4)), V((*(q - side)[:2], z + 4)), V((*(q - side)[:2], z - 0.8))])
        loft(h, BLACK, rows)
    # What holds the adjuster, the arm, and the lamp.
    for x, y in LUGS:
        z = wall_at(x, y)
        revolve(h, BLACK, [(1.7, 847), (4.2, 847), (4.8, z), (1.7, z)], Matrix.Translation((x, y, 0)), 18)
    for x, y, z in ARM[1:]:
        far = wall_at(x, y)
        revolve(h, BLACK, [(1.7, z + 4.2), (4.2, z + 4.2), (4.8, far), (1.7, far)], Matrix.Translation((x, y, 0)), 18)
    for x, y in LAMP_SCREWS:
        z = wall_at(x, y, 12)
        revolve(h, BLACK, [(1.6, z - 5), (3.9, z - 5), (3.6, z), (1.6, z)], Matrix.Translation((x, y, 0)), 16)
    # The ring that it turns on, around the motor's foot.
    here = toward((PIVOT[0], PIVOT[1], PIVOT[2]), (0, 1, 0))
    revolve(h, BLACK, [(21.6, 5.5), (28, 5.5), (28, 7.5), (21.6, 7.5)], here, 40)
    g.put(kitted(h), Matrix.Identity(4))
    return D.has(g, 'molding', 'ribs', 'holes', 'bosses', 'drain', 'clips')


# ---------------------------------------------------------------- The turn signal


def lamp_top(a):
    """The lens's upper edge: as far from the cover's rim where that climbs as where it's level."""
    return min(float(H.edge(a + 0.036 * math.sin(k))) - 0.038 * math.cos(k) for k in np.linspace(-1.5, 1.5, 13))


LAMP_FROM = next(a for a in np.linspace(*H.LAMP, 400) if lamp_top(a) > float(H.low(a)) + 0.02)


def lamp_rows(n, out, start=0.0, stop=0.0, up=0.0, down=0.0):
    """`(a, lower f, upper f)` along the lamp, shrunk by so much of its length and by angles at both edges."""
    long = H.LAMP[1] - LAMP_FROM
    for a in np.linspace(LAMP_FROM + start * long, H.LAMP[1] - stop * long, n):
        lo, hi = float(H.low(a)) + down, lamp_top(a) - up
        yield a, lo, max(hi, lo + 0.005)


def lens_at(a, lo, hi, k, out):
    return H.lens(a, k, out, lo, hi)


def lens():
    """Clear and smooth outside. Inside it has long steps, which one sees as fine lines."""
    rows = [[lens_at(a, lo, hi, k, out) for k, out in ((0.03, -6), (0, -1), (0.02, -0.2), *((k, 0) for k in np.linspace(0.06, 0.94, 9)), (0.98, -0.2), (1, -1), (0.97, -6))] for a, lo, hi in lamp_rows(90, 0)]
    g = walled(Geo(), CLEAR, rows, 1.6, normals=False, sharp=42)
    h = Geo()
    for k in (0.2, 0.36, 0.52, 0.68, 0.84):
        loft(h, CLEAR, [[V(lens_at(a, lo, hi, k + s, d)) for s, d in ((-0.02, -1.4), (0.02, -1.4), (0.02, -2.4), (-0.02, -1.9))] for a, lo, hi in lamp_rows(60, 0, start=0.05, stop=0.17)])
    # The outer end has upright ribs, for light to the side.
    for a, lo, hi in list(lamp_rows(26, 0, start=0.84, stop=0.02))[::2]:
        tube(h, CLEAR, [V(lens_at(a, lo, hi, k, -1.8)) for k in (0.1, 0.4, 0.65, 0.9)], 0.5, 4, 5)
    g.put(kitted(h), Matrix.Identity(4))
    return D.has(g, 'molding', 'ribs', 'lens')


def lamp_body():
    """What carries the lens: a gray tub with a white reflector in four long steps, and ears for its screws."""
    rows = [[lens_at(a, lo, hi, k, d) for k, d in ((0.0, -2.6), (0.03, -6.2), (0.25, -6.6), (0.27, -5.4), (0.48, -6), (0.5, -4.8), (0.73, -5.4), (0.75, -4.2), (0.97, -4.8), (1.0, -2.6))] for a, lo, hi in lamp_rows(70, 0, start=0.01, stop=0.02, up=0.012, down=0.012)]
    g = walled(Geo(), 'plastic-gray', rows, -1, normals=False, sharp=25, inner='plastic-white')
    h = Geo()
    # The steps' edges, which one sees through the lens as fine lines.
    for k, d in ((0.26, -5.2), (0.49, -4.6), (0.74, -4)):
        tube(h, 'plastic-gray', [V(lens_at(a, lo, hi, k, d)) for a, lo, hi in lamp_rows(50, 0, start=0.03, stop=0.16, up=0.012, down=0.012)], 0.45, 5, 5)
    # What gives the light sits behind the reflector's inner end, where one can't see it.
    for k in (0.2, 0.3, 0.4):
        a, lo, hi = list(lamp_rows(11, 0))[int(k * 10)]
        p = lens_at(a, lo, hi, 0.5, -7.6)
        lathe(h, 'plastic-yellow', [(1.8, -2), (1.8, 0), (1.2, 0.8), (0.05, 1)], toward(p, V(H.way(a, (lo + hi) / 2))), 12)
    for x, y in LAMP_SCREWS:
        z = wall_at(x, y, 12)
        low = H.place(math.atan2(y - H.MIDDLE[1], x - H.MIDDLE[0]), float(H.edge(math.atan2(y - H.MIDDLE[1], x - H.MIDDLE[0]))) - 0.03, -12, fold=False)
        slab(h, 'plastic-gray', fillet([(-5, -5), (5, -5), (5, 5), (-5, 5)], 2, 3), 2.2, Matrix.Translation((x, y, z + 1.1)), [circle(0, 0, 2.3, 12)], 0.3)
        way = V((low[0] - x, low[1] - y, low[2] - z - 1))
        if way.length > 5:
            tube(h, 'plastic-gray', [V((x, y - 4, z + 1)), V((x, y, z + 1)) + way * 0.6, V((x, y, z + 1)) + way], 2.4, 3, 6)
    # The socket that its plug goes into.
    p = (955, 1050, wall_at(955, 1050, 12))
    box(h, BLACK, p[0] - 8, p[0] + 8, p[1] - 5, p[1] + 5, p[2] - 8, p[2] + 2, 0.8)
    g.put(kitted(h), Matrix.Identity(4))
    return D.has(g, 'molding', 'bosses', 'holes', 'reflector', 'plug', 'bulb')


def foam():
    """A strip of foam above the lens: it fills the slit to the cover, so that no wind whistles through."""
    g = Geo()
    line = [V(H.place(a, hi + 0.035, -4.2, fold=False)) for a, lo, hi in lamp_rows(50, 0, start=0.02, stop=0.02)]
    rows = []
    for k, p in enumerate(line):
        out = (p - V(H.MIDDLE)).normalized()
        along = (line[min(k + 1, 49)] - line[max(k - 1, 0)]).normalized()
        up = along.cross(out).normalized()
        rows.append([p + up * s + out * t for s, t in ((-1.4, -1.6), (1.4, -1.6), (1.4, 1.6), (-1.4, 1.6))])
    loft(g, 'foam', rows)
    return kitted(g)


# ---------------------------------------------------------------- Glass and adjuster


def tilted(x, y, z):
    """A place by the glass's own axes: across, up, and to its back, from its middle."""
    c, s = math.cos(math.radians(YAW)), math.sin(math.radians(YAW))
    return V((GLASS[0] + x * c + z * s, GLASS[1] + y, GLASS[2] - x * s * 1 + z * c))


GLASS_LINE = [((x - GLASS[0]), (y - GLASS[1])) for x, y, _ in H.GLASS]


def round_line(points, by=1.0, less=0.0, n=80):
    """The outline as an even, smooth, closed line."""
    p = np.array(points, float)
    a = np.arctan2(p[:, 1], p[:, 0])
    order = np.argsort(a)
    a, r = a[order], np.hypot(*p.T)[order]
    t = np.linspace(-np.pi, np.pi, n, endpoint=False)
    fine = np.linspace(-np.pi, np.pi, 720, endpoint=False)
    v = np.interp(fine, np.r_[a[-1] - 2 * np.pi, a, a[0] + 2 * np.pi], np.r_[r[-1], r, r[0]])
    k = np.exp(-0.5 * (np.arange(-30, 31) / 3) ** 2)
    v = np.convolve(np.r_[v[-30:], v, v[:30]], k / k.sum(), 'valid')
    r = np.interp(t, np.r_[fine, np.pi], np.r_[v, v[0]]) * by - less
    return [(q * math.cos(x), q * math.sin(x)) for q, x in zip(r, t)]


def plate(geo, mat, line, z0, z1, sag=1400.0, rings=6, holes=()):
    """A slightly bulged plate by the glass's axes: `z` counts to its back."""
    bend = lambda x, y: (x * x + y * y) / 2 / sag
    n = len(line)
    for z, up in ((z0, False), (z1, True)):
        pts = [tilted(x * k / rings, y * k / rings, z + bend(x * k / rings, y * k / rings)) for k in range(1, rings + 1) for x, y in line] + [tilted(0, 0, z)]
        faces = [((k - 1) * n + i, (k - 1) * n + (i + 1) % n, k * n + (i + 1) % n, k * n + i) for k in range(1, rings) for i in range(n)] + [(rings * n, (i + 1) % n, i) for i in range(n)]
        geo.add(pts, [f[::-1] if up else f for f in faces], mat, sharp=60)
    rim = [tilted(x, y, z + bend(x, y)) for z in (z0, z1) for x, y in line]
    geo.add(rim, [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], mat, sharp=60)
    return geo


def glass():
    g = plate(Geo(), 'chrome', round_line(GLASS_LINE, 1.0, 1.4), 0, 2.0)
    # Outside this line the glass bulges more, and shows more.
    a, b = V((972 - GLASS[0], 1106 - GLASS[1])), V((957 - GLASS[0], 1018 - GLASS[1]))
    side = (b - a).normalized().orthogonal() * 0.25
    bend = lambda p: (p.x**2 + p.y**2) / 2800
    pts = [a.lerp(b, k / 12) + s for k in range(13) for s in (side, -side)]
    face = [tilted(p.x, p.y, bend(p) - 0.12) for p in pts]
    for lift, turn in ((0, 1), (0.03, -1)):
        g.add([p + V((0, 0, lift)) for p in face], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2)[::turn] for k in range(12)], 'paint-black', sharp=60)
    return kitted(D.has(g, 'print'))


def holder():
    """The black plate that the glass is glued into, with the heater between them, its two terminals, and the frame that snaps onto the adjuster."""
    line = round_line(GLASS_LINE, 1.0, 0.9)
    g = plate(Geo(), BLACK, line, 2.05, 4.0)
    bend = lambda x, y: (x * x + y * y) / 2800
    n = len(line)
    rows = []
    for x, y in [*line, line[0]]:
        r = math.hypot(x, y)
        rows.append([tilted(x * (r + d) / r, y * (r + d) / r, z + bend(x, y)) for d, z in ((0.05, -0.2), (0.9, -0.2), (1.2, 0.6), (1.2, 4), (0.05, 4))])
    loft(g, BLACK, rows, (False, False))
    for x0, x1, y0, y1 in ((-27, 27, 17, 19), (-27, 27, -19, -17), (-27, -25, -19, 19), (25, 27, -19, 19)):
        box(wall := Geo(), BLACK, x0, x1, y0, y1, 3.6, 7.6, 0.4)
        g.put(wall, axes(tilted(1, 0, 0) - tilted(0, 0, 0), tilted(0, 1, 0) - tilted(0, 0, 0), tilted(0, 0, 1) - tilted(0, 0, 0), tilted(0, 0, 0)))
    lie = axes(tilted(1, 0, 0) - tilted(0, 0, 0), tilted(0, 1, 0) - tilted(0, 0, 0), tilted(0, 0, 1) - tilted(0, 0, 0), tilted(0, 0, 0))
    for y in (26, 33):
        box(tongue := Geo(), 'copper', -46, -38, y - 1.6, y + 1.6, 4.6, 5.4, 0.1)
        g.put(tongue, lie)
    for x, y in ((-20, 27), (12, 29), (-16, -27), (16, -27)):
        D.clip(g, BLACK, lie, x, y, 7, 5, 4.2)
    D.raised(g, BLACK, lie @ Matrix.Translation((8, 38, 4.6)), 'SR1400', 5, 0.4)
    return kitted(D.has(g, 'molding', 'ribs', 'clips', 'letters', 'holes', 'terminals'))


def white_plate():
    """The adjuster's white plate, which the holder snaps onto. A steel spring in its middle presses it onto the ball."""
    lie = axes(tilted(1, 0, 0) - tilted(0, 0, 0), (0, 1, 0), tilted(0, 0, 1) - tilted(0, 0, 0), V((BALL[0], BALL[1], BALL[2] - 1.5)))
    g = Geo()
    cuts = [circle(0, 0, 9, 24), rect(-19, -12, 9, 12, 0.6, 2), rect(12, 19, 9, 12, 0.6, 2), rect(-19, -12, -12, -9, 0.6, 2), rect(12, 19, -12, -9, 0.6, 2), circle(-15, 0, 2.4, 12), circle(15, 0, 2.4, 12)]
    slab(g, WHITE, rect(-24, 24, -16, 16, 2, 3), 2.2, lie, cuts, 0.3)
    revolve(g, WHITE, [(7, 1), (9.4, 1), (9.4, 4.5), (7, 4.5)], lie, 28)
    for x in (-21.5, 21.5):
        D.rib(g, WHITE, lie, (x, -14), (x, 14), 3, 1.4, 1)
    return kitted(D.has(g, 'molding', 'ribs', 'holes', 'clips'))


def ball():
    """The ball, its screw, and the copper-colored spring star under the screw's head."""
    here = toward(BALL, (0, 0, -1))
    g = revolve(Geo(), STEEL, [(1.6, -7), (6.6, -5), (6.9, -2), (6.3, 1), (1.6, 1)], here, 28)
    star = [(math.cos(t) * r, math.sin(t) * r) for t, r in ((math.pi / 8 * k, 7.6 if k % 4 in (0, 1) else 4.6) for k in range(16))]
    slab(g, 'copper', star, 0.5, here @ Matrix.Translation((0, 0, 2.2)), [circle(0, 0, 1.6, 10)], 0)
    lathe(g, ZINC, [(3, 2.5), (3, 3.4), (2, 4.4), (0.05, 4.5)], here, 14)
    return kitted(g)


BOX = fillet([(-30, -22), (-14, -31), (18, -31), (31, -14), (31, 20), (12, 31), (-18, 31), (-30, 20)], [8, 8, 9, 10, 9, 9, 8, 8], 4)


def adjuster():
    """The box behind the glass: two small motors, each with a worm and a nut that pushes a rod. Two half shells with ribs, and three ears."""
    here = Matrix.Translation((GLASS[0], GLASS[1], 0))
    g = Geo()
    # A shell that's open to the front, so that what's inside can be seen without its lid.
    holes = [circle(RODS['tilt'][0] - GLASS[0], RODS['tilt'][1] - GLASS[1], 3.2, 14), circle(RODS['swing'][0] - GLASS[0], RODS['swing'][1] - GLASS[1], 3.2, 14), circle(0, 0, 4, 14)]
    slab(g, BLACK, BOX, 2, here @ Matrix.Translation((0, 0, 828.5)), holes, 0.4)
    n = len(BOX)
    for shrunk, turn in ((0, 1), (1.8, -1)):
        line = D.grown(BOX, -shrunk)
        g.add([V((GLASS[0] + p[0], GLASS[1] + p[1], z)) for z in (828.5, 846) for p in line], [(i, (i + 1) % n, n + (i + 1) % n, n + i)[::turn] for i in range(n)], BLACK, sharp=40)
    for x, y in LUGS:
        revolve(g, BLACK, [(2.1, 838), (5, 838), (5, 846.5), (2.1, 846.5)], Matrix.Translation((x, y, 0)), 18)
        c = V((GLASS[0], GLASS[1], 842))
        way = (V((x, y, 842)) - c).normalized()
        for s in (-3, 3):
            tube(g, BLACK, [V((x, y, 842)) - way * 14 + way.cross(V((0, 0, 1))) * s, V((x, y, 842)) - way * 3 + way.cross(V((0, 0, 1))) * s], 1.2, 5, 6)
    return kitted(D.has(g, 'molding', 'ribs', 'bosses', 'holes', 'seam-line'))


def lid():
    here = Matrix.Translation((GLASS[0], GLASS[1], 0))
    g = slab(Geo(), BLACK, BOX, 2, here @ Matrix.Translation((0, 0, 847.2)), (), 0.4)
    D.raised(g, BLACK, here @ Matrix.Translation((0, 14, 848.1)), '>POM<', 4, 0.4)
    for x0, y0 in ((-14, -20), (12, 6)):
        for (a, b), (c, d) in (((-7, -6), (7, -6)), ((7, -6), (7, 6)), ((-7, 6), (-7, -6))):
            D.rib(g, BLACK, here @ Matrix.Translation((x0, y0, 848)), (a, b), (c, d), 2.4, 1.2)
    return kitted(D.has(g, 'molding', 'ribs', 'clips', 'letters'))


def small_motor(at, way, long=20.0, r=6.0):
    """A direct-current motor, flat on two sides, with its worm."""
    here = toward(at, way)
    g = lathe(Geo(), ZINC, [(r, 0), (r, long), (r - 1.2, long + 0.8), (2, long + 0.8), (2, long + 2)], here, 24)
    lathe(g, WHITE, [(0.05, -1.4), (r - 1, -1.4), (r - 1, 0)], here, 24)
    lathe(g, STEEL, [(1, long + 2), (1, long + 12), (0.6, long + 12.4)], here, 10)
    turns = 5
    line = [here @ V((1.7 * math.cos(2 * math.pi * turns * k / 60), 1.7 * math.sin(2 * math.pi * turns * k / 60), long + 3 + 8 * k / 60)) for k in range(61)]
    tube(g, 'plastic-gray', line, 0.7, 2, 5)
    lathe(g, 'plastic-gray', [(1.6, long + 2.6), (1.6, long + 11.6)], here, 12)
    return kitted(D.has(g, 'shaft', 'worm'))


def rod(at):
    """A threaded rod with a ball at its end, and the wheel around it that the worm turns."""
    x, y = at
    here = Matrix.Translation((x, y, 0))
    g = lathe(Geo(), WHITE, [(0.05, 819.6), (1.6, 820), (2.3, 821.6), (1.6, 823.4), (1.5, 824), (2.4, 825), (2.4, 844), (1.8, 844.6), (0.05, 844.6)], here, 16)
    for k in range(9):
        lathe(g, WHITE, [(2.4, 828 + 1.6 * k), (2.9, 828.6 + 1.6 * k), (2.4, 829.2 + 1.6 * k)], here, 14)
    return kitted(D.has(g, 'thread'))


def rod_wheel(at):
    x, y = at
    g = revolve(Geo(), 'plastic-gray', [(3.0, 832), (8, 832), (8, 838), (3.0, 838)], Matrix.Translation((x, y, 0)), 30)
    for k in range(24):
        box(tooth := Geo(), 'plastic-gray', 7.8, 9, -0.55, 0.55, 832.2, 837.8, 0.1)
        g.put(tooth, Matrix.Translation((x, y, 0)) @ Matrix.Rotation(2 * math.pi * k / 24, 4, 'Z'))
    return kitted(D.has(g, 'teeth'))


# ---------------------------------------------------------------- Folding


UP = toward(PIVOT, (0, 1, 0))  # z is up along the pivot, x to the car's left


def fold_case():
    """The folding motor's case: a round can around the post, a flat box for motor and worm beside it, and the arm that carries the housing."""
    g = Geo()
    revolve(g, BLACK, [(18.2, 6), (20.5, 6), (20.5, 48), (18.2, 48)], UP, 48)
    revolve(g, BLACK, [(8.4, 6), (18.4, 6), (18.4, 8), (8.4, 8)], UP, 40)
    # The box beside it, open on top: its lid is a part of its own.
    for a in ((882, 904, 1022, 1024, 862, 880), (902, 904, 1022, 1044, 862, 880), (878, 904, 1022, 1044, 860.5, 862.5), (878, 904, 1022, 1044, 878.5, 880.5)):
        box(g, BLACK, *a, 0.4)
    # The triangular arm behind the front wall, with ribs along its edges.
    arm = [(p[0] - 884, p[1] - 1040) for p in ((872, 1050), (864, 1116), (908, 1130), (912, 1118), (892, 1062), (892, 1040), (880, 1036))]
    where = Matrix.Translation((884, 1040, 855))
    slab(g, BLACK, fillet(arm, [3, 5, 5, 5, 6, 5, 3], 3), 2.6, where, [circle(p[0] - 884, p[1] - 1040, 2.3, 12) for p in ARM[1:]] + [circle(0, 14, 5.4, 16)] + [fillet([(-8, 34), (-10, 58), (6, 62), (0, 36)], 2, 2)], 0.4)
    for a, b in (((-10, 14), (-17, 66)), ((8, 24), (25, 74)), ((-6, 78), (12, 84))):
        D.rib(g, BLACK, where, a, b, 4, 1.6, -5.2)
    # A strut down to the housing's floor, where the one screw from below goes in.
    revolve(g, BLACK, [(1.7, 1008), (4.2, 1008), (4.2, 1022), (1.7, 1022)], toward((893, 0, 872), (0, 1, 0)), 16)
    D.raised(g, BLACK, toward((858, 1028, 859.4), (0, 0, -1)), '12V', 5, 0.5)
    return kitted(D.has(g, 'molding', 'ribs', 'bosses', 'holes', 'letters', 'bolts'))


def fold_cap():
    g = revolve(Geo(), 'plastic-gray', [(0.05, 48.2), (20.5, 48.2), (20.5, 50), (18, 52), (12, 52.6), (0.05, 52.6)], UP, 48)
    box(g, 'plastic-gray', 879, 904, 1044.2, 1046, 860.5, 880.5, 0.5)
    box(g, WHITE, 890, 901, 1046, 1052, 866, 873, 0.6)
    return kitted(D.has(g, 'molding', 'plug', 'clips'))


def post():
    """The steel post that all turns on: a flange with three threads for the screws from below, and four bumps that hold the mirror open or folded."""
    g = revolve(Geo(), STEEL, [(5.2, 0), (17.4, 0), (17.4, 4), (8, 5), (8, 44), (5.2, 44)], UP, 44)
    for k in range(4):
        t = math.pi / 2 * k + 0.5
        box(bump := Geo(), STEEL, 9.6, 16, -2.6, 2.6, 3.6, 5.6, 0.7)
        g.put(bump, UP @ Matrix.Rotation(t, 4, 'Z'))
    revolve(g, STEEL, [(7.8, 40.5), (10.6, 40.5), (10.6, 41.7), (7.8, 41.7)], UP, 32)
    return kitted(D.has(g, 'turned', 'thread'))


def wheel():
    """The worm wheel on the post. It stands still: the worm walks around it, and takes the mirror along."""
    g = revolve(Geo(), WHITE, [(8.2, 9), (15.6, 9), (15.6, 17), (8.2, 17)], UP, 48)
    for k in range(40):
        box(tooth := Geo(), WHITE, 15.4, 17.2, -0.62, 0.62, 9.3, 16.7, 0.15)
        g.put(tooth, UP @ Matrix.Rotation(2 * math.pi * k / 40, 4, 'Z'))
    for k in range(4):
        box(bump := Geo(), WHITE, 9.6, 15, -2.6, 2.6, 8.4, 9.6, 0.5)
        g.put(bump, UP @ Matrix.Rotation(math.pi / 2 * k + 0.5, 4, 'Z'))
    return kitted(D.has(g, 'teeth'))


def spring():
    """Presses the wheel onto the post's bumps, hard enough for wind and soft enough for a hand."""
    line = [UP @ V((12.2 * math.cos(t), 12.2 * math.sin(t), 19 + 20.5 * k / 150)) for k in range(151) for t in (2 * math.pi * 5.5 * k / 150,)]
    return kitted(tube(Geo(), STEEL, line, 1.35, 3, 8))


# ---------------------------------------------------------------- The foot on the door


BASE = [(777, 968, 878), (784, 951, 897), (800, 929, 912), (811, 914, 911), (816, 909, 900), (815, 912, 872), (812, 918, 848), (800, 938, 836), (786, 958, 828), (775, 978, 826), (773, 983, 838), (774, 977, 860)]
_b = np.array(BASE, float)
MID = _b.mean(0)
OUT = V(np.linalg.svd(_b - MID)[2][2])
OUT = OUT if OUT.x > 0 else -OUT
ACROSS = V((0, 0, 1))
ACROSS = (ACROSS - OUT * ACROSS.dot(OUT)).normalized()
FLAT = axes(ACROSS, OUT.cross(ACROSS), OUT, V(MID))  # x to the front, y down along the door, z away from it
_flat = [FLAT.inverted() @ V(p) for p in BASE]
FOOT_LINE = [(p.x, p.y) for p in _flat]
BOSSES = [(-14, -24), (24, 14), (-10, 14)]  # threads for the bolts, by the base's axes
PINS = [(5, 20), (-16, -5)]


def on_skin():
    """How far the whole mirror moves so that its foot stands on the door: its places are off photos, and the skin below it has been fitted again since."""
    p, n, *_ = shape.ring(shape.ring.onto(_b))
    way = n.mean(0) / np.linalg.norm(n.mean(0))
    return way * (1.6 - float(((_b - p) * n).sum(1).mean()))


ON_SKIN = on_skin()
print('mirror: moved', np.round(ON_SKIN, 1).tolist(), 'mm onto the door')


def ring_at(points, n=48, soft=1.4):
    """A closed line through points, evenly spaced and rounded."""
    p = np.array([*points, points[0]], float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    fine = np.linspace(0, s[-1], 240, endpoint=False)
    q = np.stack([np.interp(fine, s, p[:, k]) for k in range(3)], 1)
    k = np.exp(-0.5 * (np.arange(-24, 25) / (soft * 5)) ** 2)
    q = np.stack([np.convolve(np.r_[q[-24:, j], q[:, j], q[:24, j]], k / k.sum(), 'valid') for j in range(3)], 1)
    return q[:: 240 // n]


# Where the foot ends below the housing, in the same order as BASE: from the inner rear corner's front, forward along the cover, around, and back.
TOP = [(801, 1008, 884), (822, 999.4, 903), (850, 998.8, 911), (872, 999, 904), (883, 993, 892), (888, 992.5, 876), (883, 990, 858), (866, 990, 846), (845, 991.5, 841), (824, 994.6, 842), (810, 1000.5, 850), (802, 1006, 867)]


def foot():
    """The black cover of the foot: from the flat side on the door it bends up and out to the ring below the housing."""
    low, high = ring_at(BASE, soft=0.8) + np.array(OUT) * 1.3, ring_at(TOP) - np.array([0, 1.9, 0])
    # Lined up where both rings are nearest to the front.
    rows = []
    out, up = np.array(OUT), np.array([0.25, 0.97, 0.0])
    for t in np.linspace(0, 1, 15):
        h = (2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t, 3 * t**2 - 2 * t**3, t**3 - t**2)
        rows.append(h[0] * low + h[1] * out * 62 + h[2] * high + h[3] * up * 46)
    rows = [r.tolist() for r in rows]
    grid = np.array([[r[i % len(r)] for r in rows] for i in range(len(rows[0]) + 1)])
    probe = bare(grid)[10, 7]
    if probe @ (grid[10, 7] - grid[:, 7].mean(0)) < 0:
        grid = grid[::-1]
    g = walled(Geo(), GRAIN, grid, WALL, closed=True, normals=False, sharp=36, inner=BLACK)
    # A lid with a collar around the cast neck, so that nobody sees metal in the slit below the housing.
    collar = Geo()
    lid = []
    for x, y, z in [*high, high[0]]:
        d = V((x - PIVOT[0], z - PIVOT[2])).normalized()
        lid.append([V((x, y - 2.6, z)), V((PIVOT[0] + d.x * 20.4, PIVOT[1] - 10, PIVOT[2] + d.y * 20.4)), V((PIVOT[0] + d.x * 20.4, PIVOT[1] - 12, PIVOT[2] + d.y * 20.4)), V((x, y - 4.6, z))])
    loft(collar, GRAIN, lid, (False, False))
    revolve(collar, GRAIN, [(19.4, -10), (20.6, -10), (20.6, 4.9), (19.4, 4.9)], UP, 40)
    g.put(kitted(collar), Matrix.Identity(4))
    return D.has(g, 'molding', 'clips', 'parting-line')


def gasket():
    """The rubber between foot and door: it keeps water out of the bolts' holes, and the metal off the paint."""
    g = Geo()
    line = [V((p.x, p.y)) for p in (FLAT.inverted() @ V(q) for q in ring_at(BASE))]
    slab(g, 'rubber', D.grown(line, 0.6), 2.2, FLAT @ Matrix.Translation((0, 0, 2.2)), [circle(x, y, 7.2, 18) for x, y in BOSSES] + [circle(5, -4, 6.6, 18)] + [circle(x, y, 3.6, 12) for x, y in PINS], 0.4)
    return kitted(D.has(g, 'molding', 'holes'))


def base():
    """The die-cast foot: a ribbed plate on the door with three threads, two pins that find their holes, and a neck up to the ring that the post stands on."""
    from kit import cast
    shapes = []
    small = D.grown([V((p.x, p.y)) for p in (FLAT.inverted() @ V(q) for q in ring_at(BASE, 24))], -5)
    shapes.append(slab(Geo(), CAST, small, 5, FLAT @ Matrix.Translation((0, 0, 2.7)), (), 1))
    ring = lambda at, x, y, a, b: [V(at) + V(x) * (a * math.cos(t)) + V(y) * (b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
    c, u = FLAT @ V((0, 2, 4)), FLAT.to_3x3()
    neck = [ring(c, u.col[0], u.col[1], 30, 17), ring(c + OUT * 14 + V((3, 6, 2)), u.col[0], u.col[1], 24, 14), ring(V((836, 970, 878)), (0, 0, 1), V((-0.6, 0.8, 0)), 20, 15), ring(V((853, 986, 880)), (0, 0, 1), V((-0.95, 0.3, 0)), 20, 19), ring(V((858, 993, 880)), (0, 0, 1), (-1, 0, 0), 18.5, 18.5), ring(V((858, 997.6, 880)), (0, 0, 1), (-1, 0, 0), 18.5, 18.5)]
    shapes.append(loft(Geo(), CAST, neck))
    for x, y in BOSSES:
        shapes.append(lathe(Geo(), CAST, [(7.6, -9), (7.6, 8), (7, 10)], FLAT @ Matrix.Translation((x, y, 0)), 20))
    # A way for the wires, from the door up through the post.
    way = [V((858, 1006, 880)), V((857, 990, 880)), V((845, 973, 879)), FLAT @ V((5, -4, 22)), FLAT @ V((5, -4, 6)), FLAT @ V((5, -4, -14))]
    cuts = [loft(Geo(), CAST, rows) for rows in [[ring_around(p, d, 5.6) for p, d in lined(spline(way, 5))]]]
    cuts += [lathe(Geo(), CAST, [(2.5, -12), (2.5, 7)], FLAT @ Matrix.Translation((x, y, 0)), 14) for x, y in BOSSES]
    for k in range(3):
        t = 2 * math.pi * k / 3 + 0.4
        cuts.append(lathe(Geo(), CAST, [(2.7, -30), (2.7, 6)], UP @ Matrix.Translation((12.6 * math.cos(t), 12.6 * math.sin(t), 0)), 12))
    g = Geo()
    cast(g, CAST, [kitted(s) for s in shapes], 5200, [closed_lathe(c) for c in cuts], 1.4)
    h = Geo()
    for x, y in BOSSES:
        revolve(h, 'aluminum-machined', [(3.0, -9.4), (7.0, -9.4), (7.0, -8.6), (3.0, -8.6)], FLAT @ Matrix.Translation((x, y, 0)), 22)
    for x, y in PINS:
        lathe(h, CAST, [(0.05, -9), (2.2, -9), (2.9, -6.5), (3, 3)], FLAT @ Matrix.Translation((x, y, 0)), 14)
    g.put(kitted(h), Matrix.Identity(4))
    return D.has(g, 'casting', 'ribs', 'holes', 'bosses', 'machined', 'thread')


def ring_around(p, d, r, n=16):
    f = toward(p, d)
    return [f @ V((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), 0)) for k in range(n)]


def lined(points):
    return [(p, points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]) for i, p in enumerate(points)]


def closed_lathe(geo):
    return kitted(geo)


def clip():
    """A white arrow that holds the mirror in the door while its bolts go in."""
    here = FLAT @ Matrix.Translation((21, -6, 0)) @ Matrix.Rotation(math.pi, 4, 'X')
    g = slab(Geo(), WHITE, rect(-4, 4, -4, 4, 1, 3), 1.6, here @ Matrix.Translation((0, 0, -1)), (), 0.2)
    for s in (-1, 1):
        loft(g, WHITE, [[here @ V((s * (x + a), b, z)) for a, b in ((0, -2), (1.3, -2), (1.3, 2), (0, 2))] for x, z in ((0.6, 0), (3.6, 8), (0.8, 13))])
    return kitted(D.has(g, 'clips'))


# ---------------------------------------------------------------- Wires


def wires_line():
    return [V((858, 1040, 880)), V((858, 1006, 880)), V((857, 990, 880)), V((845, 973, 879)), FLAT @ V((5, -4, 22)), FLAT @ V((5, -4, 6)), FLAT @ V((5, -4, -14)), FLAT @ V((2, 4, -26)), V((764, 926, 846))]


def harness():
    """Seven wires in a sleeve, up through the post, so that folding only twists them."""
    line = spline(wires_line(), 5)
    g = tube(Geo(), 'rubber', line, 3.9, 4, 14)
    D.taped(g, line[-9:], 5.2, 'tape-cloth')
    return kitted(D.has(g, 'sleeve', 'wires'))


def plug_():
    g = Geo()
    end = wires_line()[-1]
    way = V((0, 0, 1))
    D.plug(g, end - way * 22, way, (-1, 0, 0), 22, 12, 20, WHITE, ways=7, tail=8)
    return kitted(D.has(g, 'plug', 'wires'))


def wires():
    """From the post's end to the folding motor, the heater, the adjuster, and the lamp: seven wires, four plugs."""
    g = Geo()
    top = V((858, 1050.8, 880))
    lines = [([top + V((0, -4, 0)), V((868, 1058, 876)), V((888, 1062, 871)), V((895, 1056, 870))], ('wire-blue', 'cable-orange')),
             ([top + V((0, -4, 2)), V((868, 1066, 870)), V((862, 1092, 846)), V((866, 1108, 830)), V((873, 1105, 821))], (WHITE, 'label-red')),
             ([top + V((0, -4, -2)), V((868, 1064, 878)), V((888, 1072, 873)), V((906, 1074, 866)), V((915, 1070, 856)), V((916, 1068, 849))], ('wire-brown', 'label-red', 'wire-blue')),
             ([top + V((0, -4, 1)), V((870, 1060, 882)), V((900, 1062, 877)), V((930, 1060, 866)), V((955, 1052, wall_at(955, 1050, 12) - 10))], (WHITE, 'label-red'))]
    for line, colors in lines:
        for k, mat in enumerate(colors):
            off = V((0.0, 1.5 * (k - (len(colors) - 1) / 2), 0.9 * (k % 2)))
            tube(g, mat, [p + off for p in spline(line, 6)], 0.75, 5, 6)
    box(g, 'plastic-orange', 891.5, 899, 1052.4, 1058, 867, 872.5, 1)  # the rubber seal of the folding motor's plug
    box(g, BLACK, 910, 922, 1064, 1072, 848.6, 853, 0.6)
    p = wall_at(955, 1050, 12)
    box(g, BLACK, 948.5, 961.5, 1046, 1054, p - 19, p - 8.2, 0.8)
    return kitted(D.has(g, 'wires', 'plug'))


# ---------------------------------------------------------------- All together


def build():
    begin((0, 0, 0))
    # The fit starts from the head of another's model of the car, so that one gets its credit.
    node('door-mirrors', borrowed='surface', **{'import': 'sketchfab-prius-v'})
    spec = importlib.util.spec_from_file_location('body_build', os.path.join(HERE, '../body/build.py'))
    body = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(body)
    hinge = body.HINGE['front-door']
    node('door-mirrors-right', 'door-mirrors').scale = (-1, 1, 1)
    node('door-mirrors-on-front-door-left', 'door-mirrors', car(hinge))
    node('door-mirrors-on-front-door-right', 'door-mirrors-right', car(hinge))
    out = lambda *v: {'out': list(v)}
    # What stays on the door.
    pair('mirror-base', PIVOT, base(), **out(0.03, -0.05, 0))
    pair('mirror-gasket', MID, gasket(), **out(-0.04, -0.07, 0))
    pair('mirror-clip', tuple(FLAT @ V((21, -6, 0))), clip(), on='mirror-base', **out(-0.05, 0.02, 0))
    for k, (x, y) in enumerate(BOSSES, 1):
        way = -OUT
        pair(f'mirror-bolt-{k}', tuple(FLAT @ V((x, y, -10.6))), shape='bolt-9167180616', way=tuple(way), on='mirror-base', **out(-0.09, -0.04, 0))
    pair('mirror-foot', tuple(MID), foot(), **out(0.06, -0.12, 0.02))
    pair('mirror-harness', tuple(MID), harness(), **out(-0.05, -0.16, 0))
    pair('mirror-plug', (764, 926, 846), plug_(), on='mirror-harness', **out(-0.05, -0.03, 0))
    pair('mirror-post', PIVOT, post(), on='mirror-base', **out(0, 0.05, 0))
    pair('mirror-fold-wheel', PIVOT, wheel(), on='mirror-post', **out(0, 0.03, 0))
    pair('mirror-fold-spring', PIVOT, spring(), on='mirror-post', **out(0, 0.055, 0))
    for k in range(3):
        t = 2 * math.pi * k / 3 + 0.4
        p = UP @ V((12.6 * math.cos(t), 12.6 * math.sin(t), -6))
        pair(f'mirror-hinge-screw-{k + 1}', tuple(p), screw(p, (0, -1, 0), 9, 2.4, 4.4, True), on='mirror-base', **out(0.0, -0.06, 0.04))
    # What folds.
    pair('mirror', PIVOT)
    pair('mirror-fold-motor', PIVOT, fold_case(), on='mirror', **out(-0.05, 0.12, 0))
    pair('mirror-fold-cap', PIVOT, fold_cap(), on='mirror-fold-motor', **out(-0.02, 0.06, 0))
    pair('mirror-fold-drive', (893, 1030, 870.5), small_motor((893, 1030, 870.5), (0, 1, 0), 10, 6.2), on='mirror-fold-motor', **out(0.05, 0.05, 0))
    pair('mirror-housing', PIVOT, housing(), on='mirror')
    pair('mirror-cover', PIVOT, cover(), on='mirror', **out(0.02, 0.06, 0.16))
    for k, p in enumerate(ARM[1:], 1):
        spot = (p[0], p[1], p[2])
        pair(f'mirror-arm-screw-{k}', spot, screw(spot, (0, 0, -1), 11, 1.6, 3.6), on='mirror', **out(-0.02, 0.04, -0.07))
    p = (893, 1004, 872)
    pair('mirror-housing-screw', p, screw(p, (0, -1, 0), 12, 1.6, 3.6), on='mirror', **out(0.02, -0.05, 0))
    # The adjuster and the glass.
    pair('mirror-adjuster', BALL, adjuster(), on='mirror', **out(0.0, 0.0, -0.12))
    pair('mirror-adjuster-lid', BALL, lid(), on='mirror-adjuster', **out(0.0, 0.0, 0.05))
    for k, (x, y) in enumerate(LUGS, 1):
        pair(f'mirror-adjuster-screw-{k}', (x, y, 838), screw((x, y, 838), (0, 0, -1), 14, 1.6, 3.8), on='mirror', **out((x - 916) / 900, (y - 1075) / 900, -0.17))
    for name, spot, way in (('tilt', RODS['tilt'], (-1, 0, 0)), ('swing', RODS['swing'], (0, 1, 0))):
        x, y = spot
        long = 9
        place_ = V((x, y, 836.4)) - V(way) * (long + 7) + V(way).cross(V((0, 0, 1))) * 10
        pair(f'mirror-adjuster-motor-{name}', tuple(place_), small_motor(place_, way, long, 5.4), on='mirror-adjuster', **out(*(0.03 * v for v in (place_ - V((916, 1075, 835))).normalized()[:2]), 0.02))
        pair(f'mirror-rod-{name}', (x, y, 830), rod(spot), on='mirror-adjuster', look=True, **out(0, 0, -0.025))
        pair(f'mirror-rod-wheel-{name}', (x, y, 835), rod_wheel(spot), on='mirror-adjuster', look=True, **out(0, 0, 0.02))
    pair('mirror-ball', BALL, ball(), on='mirror-adjuster', look=True, **out(0, 0, -0.05))
    pair('mirror-glass-plate', BALL, white_plate(), on='mirror-ball', look=True, **out(0, 0, -0.03))
    pair('mirror-glass-holder', BALL, holder(), on='mirror-glass-plate', **out(0, 0, -0.05))
    pair('mirror-glass', GLASS, glass(), on='mirror-glass-holder', **out(0, 0, -0.05))
    # The lamp.
    pair('mirror-lamp-body', (965, 1020, 855), lamp_body(), on='mirror', **out(0.04, -0.08, 0.07))
    pair('mirror-turn-signal', (965, 1020, 855), lens(), on='mirror-lamp-body', **out(0.02, -0.04, 0.05))
    pair('mirror-lamp-foam', (965, 1035, 860), foam(), on='mirror-lamp-body', **out(0, 0.035, 0.02))
    for k, (x, y) in enumerate(LAMP_SCREWS, 1):
        z = wall_at(x, y, 12) + 2.2
        pair(f'mirror-lamp-screw-{k}', (x, y, z), screw((x, y, z), (0, 0, 1), 6, 1.5, 3.5), on='mirror', **out(0.04, -0.03, 0.12))
    pair('mirror-wires', PIVOT, wires(), on='mirror', **out(0.02, 0.17, 0.02))


if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'door-mirrors.glb'))
