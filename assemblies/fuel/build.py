"""
The fuel system of a Prius Plus (ZVW40): tank with its pump, level sender and vapor canister inside, bands, heat shield, filler neck with cap, lines to
the engine, and what unlocks the lid.

    blender/make.sh fuel

In the car's millimeters: x to its left, y up from the ground, z to the front from between the axles. The tank's shape is in tank.py.
"""
import json
import math
import os
import sys

import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '../../blender'))
import bay  # noqa: E402
import field  # noqa: E402
import tank  # noqa: E402

sys.path.insert(0, os.path.join(HERE, '../body'))
import shape  # noqa: E402
from bay import bolts, clamps, drum, hose, inside_out, neck, part, pillow, plug, rod, screwed, stack, toward, vessel  # noqa: E402
from kit import Geo, begin, box, carve, circle, fastener, fillet, finish, lathe, loft, node, rect, revolve, shrink, size, slab, spline, tube  # noqa: E402

V = Vector
UP = (0, 1, 0)
DARK, WHITE, STEEL, ZINC, RUBBER = 'plastic-black', 'plastic-white', 'steel-galvanized', 'steel-zinc-plated', 'rubber'

size({'wide': 1037, 'long': 538}, 'measured', 'the tank, in three of NHTSA\'s photos from below: ± 15')
TOP = size(368, 'guessed', 'so that it holds the published 45 l and 15% of air. Photos of used tanks alone say 60 ± 28 more')
HOLDS = tank.holds(TOP)
print(f'The tank holds {HOLDS:.1f} l inside its walls, for 45 published and some air.')
assert 49.5 < HOLDS < 54, HOLDS
low, high = tank.low(TOP), tank.high(TOP)
at_low = lambda x, z: float(low(np.array([[x, z]], float))[0])
at_high = lambda x, z: float(high(np.array([[x, z]], float))[0])
PX, PZ = tank.PUMP
HOLE = size(64, 'measured', 'half the opening for the pump, in a photo from above: ± 4')
RING = V((PX, TOP + 3, PZ))
STUB = size([V((335, 277, -926)), V((338, 281, -972))], 'measured', 'the filler\'s end on the tank: ± 20, in height ± 40')
HOSE = size([(337, 280, -945), (342, 288, -1000), (350, 330, -1062), (353, 372, -1118), (354, 383, -1140)], 'guessed', 'ends are known')
PIPE = size([(353, 375, -1122), (357, 393, -1185), (362, 394, -1262), (390, 393, -1420), (430, 402, -1590), (480, 470, -1684), (550, 600, -1696), (640, 745, -1664), (728, 842, -1624), (770, 874, -1609)], 'guessed', 'over the rear beam and past the wheel house. Both ends and one place between are known')
BREATHER = size([(318, 393, -1120), (322, 400, -1185), (327, 402, -1262), (355, 402, -1420), (394, 414, -1590), (444, 492, -1694), (516, 622, -1708), (612, 772, -1682), (712, 874, -1645), (764, 902, -1622)], 'guessed')
THIN = size([(287, 419, -1100), (291, 417, -1185), (298, 409, -1262), (326, 409, -1420), (366, 420, -1590), (424, 508, -1702), (500, 640, -1716), (596, 790, -1694), (700, 902, -1656), (768, 926, -1590)], 'guessed')
# Its end, its rubber cup, and the lid's pin go along with the quarter panel.
NECK = V((770 + shape.beside(-1606, 930, 805.2), 874, -1609))
PIPE[-1] = tuple(NECK)
OUT = V((0.965, 0.262, 0)).normalized()
# The three pipe ends on the pump's lid: from the pump's middle to the left and to the front, their way, and their radius outside and inside.
_y = TOP + 13 + 16
PORTS = {'fuel': ((9, 11), V((1, 0, 0.6)).normalized(), 3.6, 2.2), 'vapor': ((12, -10), V((1, 0, 0.05)).normalized(), 4.1, 2.6), 'air': ((-10, -30), V((0.5, 0, -1)).normalized(), 4.0, 2.6)}
_from = lambda name, d: V((PX + PORTS[name][0][0], _y, PZ + PORTS[name][0][1])) + PORTS[name][1] * d
PORT_FUEL, PORT_VAPOR = [tuple(_from('fuel', d)) for d in (14, 46)], [tuple(_from('vapor', d)) for d in (14, 54)]
# Both lines: left, up, front. The straight middle and its three holders are in NHTSA's photos (± 12). What's before and behind follows Toyota's drawing.
MAIN = size([*PORT_FUEL, (90, 384, -560), (300, 382, -560), (440, 366, -556), (489, 330, -482), (468, 280, -446), (392, 240, -392), (326, 233, -330), (326, 233, -180), (324, 233, 200), (322, 233, 676), (322, 236, 850), (326, 258, 940), (326, 280, 1040), (322, 336, 1126), (312, 560, 1132), (252, 640, 1142)], 'measured')
VAPOR = size([*PORT_VAPOR, (150, 386, -640), (330, 385, -622), (471, 364, -590), (540, 300, -486), (470, 246, -416), (398, 233, -372), (338, 233, -318), (338, 233, -180), (336, 233, 200), (334, 233, 676), (334, 236, 850), (338, 258, 940), (338, 280, 1040), (334, 336, 1126), (330, 560, 1132), (352, 650, 1142)], 'measured')
CLIPS = size([850, 676, 202, -181, -300], 'measured', 'the middle three: ± 15')
SHIELD = size([(24, -397), (20, -485), (-35, -574), (-60, -712), (-50, -828), (0, -862), (12, -978), (-214, -978), (-212, -861), (-208, -684), (-240, -636), (-252, -588), (-236, -493), (-238, -384)], 'measured', 'the heat shield, in two photos: ± 12')
PUSH = size([(-29, -496), (-231, -562), (-179, -855), (-36, -890)], 'measured', 'its four clips, near and far view together: ± 12')
LEVER = size((640, 560, 900), 'guessed', 'the lever that opens the lid: ± 100')
PIN = V((788 + shape.beside(-1690, 894, 807.7), 894, -1690))


def flat(points, r=0):
    return fillet(points, r) if r else [V(p) for p in points]


def ring_at(p, way=UP):
    return toward(p, way)


# ---------------------------------------------------------------- Tank


def between(line, under, over, step, rim):
    """A closed body between two heights over an outline."""
    points, faces = field.mesh(line, (), step, rim)
    n, m = len(points), len(line)
    a, b = under(points), over(points)
    g = Geo()
    verts = [V((x, y, z)) for (x, z), y in zip(points, a)] + [V((x, y, z)) for (x, z), y in zip(points, b)]
    skin = [[int(v) for v in f] for f in faces] + [[int(v) + n for v in f][::-1] for f in faces]
    side = [[k, (k + 1) % m, (k + 1) % m + n, k + n] for k in range(m)]
    # Which way around: the side's first edge has to run against the skin's.
    has_ = {(f[k], f[(k + 1) % 3]) for f in skin[:len(faces)] for k in range(3)}
    if (0, 1) in has_:
        side = [f[::-1] for f in side]
    g.add(verts, [*skin, *side], DARK, sharp=50)
    return g


def shell():
    """The blow-molded tank: a hollow body with a wall, open at the pump, at the filler's stub, and at the breather's valve."""
    g = Geo()
    w = tank.WALL
    rim = (1, 3, 6, 11, 18, 27, 38, 52, 66, 84, 104)
    inner = np.array([[p.x, p.y] for p in shrink([V(p) for p in tank.LINE], w)])
    outside = between(tank.LINE, low, high, 6, rim)
    # On its slopes, a wall straight down would be too thin: so the room keeps away from what's around, too.
    around = [np.array([w * math.cos(t), w * math.sin(t)]) for t in (math.pi * k / 4 for k in range(8))]
    floor_ = lambda p: np.maximum(low(p) + w, np.max([low(p + d) for d in around], 0) + w * 0.6)
    roof = lambda p: np.minimum(high(p) - w, np.min([high(p + d) for d in around], 0) - w * 0.6)
    middle = lambda p: (floor_(p) + roof(p)) / 2
    room = between(inner, lambda p: np.minimum(floor_(p), middle(p) - 0.5), lambda p: np.maximum(roof(p), middle(p) + 0.5), 6, (3, 8, 15, 25, 40, 60, 85))
    up = toward((PX, 0, PZ), UP)
    y = at_high(PX + HOLE + 1, PZ)
    collar = [(0, y - 20), (HOLE + 7, y - 20), *[(HOLE + 7 + (1.6 if k % 2 else 0), y + 1 + k * 1.7) for k in range(9)], (HOLE + 6, TOP + 11), (0, TOP + 11)]
    way = (STUB[1] - STUB[0]).normalized()
    stub = [(0, -14), (36, -14), (36, 2), (30, 5), (21, 8), (21, 40), (22.5, 43), (21, 47), (0, 47)]
    x, z = tank.VENT
    top = at_high(x, z)
    valve = [(0, top - 12), (27, top - 12), (27, top + 3), (17, top + 6), (17, TOP + 7), (14, TOP + 9), (0, TOP + 9)]
    out = V((0.1, 0.05, -1)).normalized()
    pipe = V((x, TOP + 1, z)) + out * 6
    vessel(g, DARK, [outside, revolve(Geo(), DARK, collar, up, 64), revolve(Geo(), DARK, stub, toward(STUB[0], way), 32), revolve(Geo(), DARK, valve, toward((x, 0, z), UP), 28)],
           [room, revolve(Geo(), DARK, [(0, y - 30), (HOLE, y - 30), (HOLE, TOP + 12), (0, TOP + 12)], up, 64), revolve(Geo(), DARK, [(0, -46), (18, -46), (18, 48), (0, 48)], toward(STUB[0], way), 32),
            revolve(Geo(), DARK, [(0, top - 20), (11, top - 20), (11, TOP + 5), (0, TOP + 5)], toward((x, 0, z), UP), 24)], [neck(pipe, out, 14, 10, 30, 0.8, inward=2)])
    return g


def breather():
    """Corrugated in the middle, with a brown end that goes onto the filler's thin pipe."""
    g = Geo()
    x, z = tank.VENT
    line = [(x + 1, TOP + 2.6, z - 26), (x + 6, TOP + 3, z - 90), (60, TOP + 6, -1000), (150, TOP + 14, -1052), (232, 388, -1078), (268, 391, -1084)]
    hose(g, line, 19, 2.9, DARK, 6, 16, ridge=1.8, pitch=5)
    # The end has to lie along the filler's pipe for as long as that's in it, or its wall crosses the pipe's.
    p, q = V(BREATHER[0]), V(BREATHER[1])
    way = (q - p).normalized()
    hose(g, [(258, 390, -1082.5), (282, 391.5, -1086), (301, 392, -1091), (313, 392.6, -1102), p - way * 6, p + way * 6, p + way * 22], 24, 2.8, RUBBER)
    return g


def pad(k):
    x, z = tank.PADS[k]
    y = at_high(x, z)
    return box(Geo(), 'foam', x - 30, x + 30, y - 0.5, y + 7, z - 30, z + 30, 1.5), (x, y, z)


def band(line, front, rear):
    """A steel band with a rubber strip on it, along the tank's lower face, with a flat eye at each end."""
    steel, rub = Geo(), Geo()
    pts = field.even(np.vstack([line, line[::-1][1:]]), 12)
    n = len(pts) // 2 + 1
    path = [p for p in pts[:n] if tank.LINE[:, 1].min() < p[1] < tank.LINE[:, 1].max() and field.off(np.array([p]), tank.LINE)[0] > 24 and field.within(np.array([p]), tank.LINE)[0]]
    under = [V((p[0], at_low(*p), p[1])) for p in path]
    a, b = V(front), V(rear)
    first, last = under[0], under[-1]
    whole = [a + V((0, 0, 16)), a + V((0, 0, -10)), a + V((0, -14, -18)), V((first.x, first.y + 4, first.z + 16)), *under, V((last.x, last.y + 4, last.z - 16)), b + V((0, -14, 18)), b + V((0, 0, 10)), b + V((0, 0, -16))]
    def strip(geo, mat, line_, wide, thick, gap):
        rows = []
        for i, p in enumerate(line_):
            way = (line_[min(i + 1, len(line_) - 1)] - line_[max(i - 1, 0)]).normalized()
            side = V((1, 0, 0))
            up = side.cross(way).normalized()
            up = up if up.y > 0 else -up
            rows.append([p + side * s * wide / 2 - up * (gap + t * thick) for s, t in ((-1, 0), (1, 0), (1, 1), (-1, 1))])
        return loft(geo, mat, rows)
    strip(steel, 'paint-black', whole, 34, 1.8, 5.6)
    strip(rub, RUBBER, under, 40, 2.8, 2.7)
    return steel, rub, [a - V((0, 5, -4)), b - V((0, 5, 4))]


def heat_shield():
    g = Geo()
    line = field.even(np.array(SHIELD, float), 8)
    height = lambda p: tank.BOTTOM - 9 + 44 * tank.tunnel(p) + 0.5 * np.sin(p[:, 0] * 0.55) * np.sin(p[:, 1] * 0.55)
    field.plate(g, STEEL, line, height, 0.8, [field.disc(x, z, 4) for x, z in PUSH], 5, (2,))
    return g, height


def push_nut(p, way=(0, -1, 0)):
    return revolve(Geo(), DARK, [(3, 0), (13, 0.4), (13.5, 1.2), (6, 3.4), (3, 3.4)], toward(p, way), 24)


# ---------------------------------------------------------------- What hangs in the tank


FLANGE = TOP + 13
IN = size({'cup': 45, 'cupLow': 210, 'cupHigh': 298, 'filter': 38}, 'guessed', 'it has to go through the opening, and reach the bottom')


def lock_ring():
    """24 grips, turned with a claw wrench."""
    g = Geo()
    y0, y1 = TOP - 3, TOP + 20
    n = 24 * 4
    around = lambda y, deep: [V((PX + (HOLE + 17 + (deep if k % 4 < 2 else 0)) * math.cos(2 * math.pi * k / n), y, PZ + (HOLE + 17 + (deep if k % 4 < 2 else 0)) * math.sin(2 * math.pi * k / n))) for k in range(n)]
    inner = lambda y, r: [V((PX + r * math.cos(2 * math.pi * k / n), y, PZ + r * math.sin(2 * math.pi * k / n))) for k in range(n)]
    loft(g, WHITE, [inner(y0, HOLE + 10), around(y0, 0), around(y0 + 1, 4), around(y1 - 2, 4), around(y1, 0), inner(y1, HOLE - 3), inner(y1 - 5, HOLE - 3), inner(y1 - 5, HOLE + 10), inner(y0, HOLE + 10)], (False, False))
    return g


def port(name, r, low_):
    """A bore or a bar from `low_` up through one of the lid's pipe ends and out along it."""
    p = _from(name, 0)
    return [rod([V((p.x, low_, p.z)), V((p.x, p.y - 3, p.z))], 2 * r, 5, 16, 3), rod([p - PORTS[name][1] * 2, p + PORTS[name][1] * 29], 2 * r, 5, 16, 1.5)]


def plate():
    """The lid of the opening, with three pipe ends and the plug, and the two halves of a frame below it."""
    g = Geo()
    f = toward((PX, 0, PZ), UP, (1, 0, 0))
    disc = revolve(Geo(), DARK, [(0, FLANGE), (HOLE + 1.5, FLANGE), (HOLE + 1.5, FLANGE + 2.5), (HOLE - 5, FLANGE + 2.6), (HOLE - 6, FLANGE + 6.4), (0, FLANGE + 6.4)], f, 56)
    solids, bores = [disc], []
    for name, (_, way, r, inside) in PORTS.items():
        p = _from(name, 0)
        solids += [revolve(Geo(), DARK, [(0, -11), (r + 4, -11), (r + 4, 6), (0, 6)], toward(p, UP), 24), revolve(Geo(), DARK, [(0, 0), (r, 0), (r, 30), (0, 30)], toward(p, way), 24)]
        bores += port(name, inside, FLANGE + 5 if name == 'fuel' else FLANGE - 2)
    # The fuel comes up in the middle, out of the filter, and goes over to its pipe end inside the lid.
    p = _from('fuel', 0)
    bores += [rod([V((PX, FLANGE, PZ)), V((PX, FLANGE + 3, PZ))], 4.6, 2, 16, 1), rod([V((PX, FLANGE + 3, PZ)), V((p.x, FLANGE + 3, p.z))], 4.4, 4, 16, 1.5)]
    carve(g, DARK, solids, bores)
    plug(g, (PX - 22, FLANGE + 6, PZ + 22), UP, (0, 0, 1), 26, 14, 16)
    for t in (-0.8, 0.4, 1.1):
        c, s = math.cos(t), math.sin(t)
        drum(g, DARK, (PX + 54 * c, 296, PZ + 54 * s), UP, 4.5, FLANGE - 295, 0.6, 12)
    return g


def canister():
    """The chamber with activated carbon: a crescent around the filter, and a flat room under the lid that both of its pipe ends come down into. The catalog's drawing shows it as a ribbed drum under the lid."""
    g = Geo()
    f = toward((PX, 0, PZ), UP, (1, 0, 0))
    r0, r1, y0, y1 = IN['filter'] + 4, 56, 306, FLANGE - 8
    crescent = lambda by, a, b, up_: loft(Geo(), DARK, [[f @ V((r * math.cos(t), r * math.sin(t), y)) for r, y in ((r0 + by, y0 + by), (r1 - by, y0 + by), (r1 - by, up_), (r0 + by, up_))] for t in [math.radians(a + (b - a) * k / 40) for k in range(41)]])
    flat_ = lambda by: revolve(Geo(), DARK, [(11 + by, 356 + by), (47 - by, 356 + by), (47 - by, y1 - by), (11 + by, y1 - by)], f, 48)
    pipes = [revolve(Geo(), DARK, [(0, y1 - 4), (PORTS[one][3] + 1.8, y1 - 4), (PORTS[one][3] + 1.8, FLANGE + 0.6), (0, FLANGE + 0.6)], toward((_from(one, 0).x, 0, _from(one, 0).z), UP), 20) for one in ('vapor', 'air')]
    bores = [revolve(Geo(), DARK, [(0, y1 - 6), (PORTS[one][3], y1 - 6), (PORTS[one][3], FLANGE + 2), (0, FLANGE + 2)], toward((_from(one, 0).x, 0, _from(one, 0).z), UP), 20) for one in ('vapor', 'air')]
    # The tank's vapor comes in below.
    t = math.radians(190)
    spot = f @ V(((r0 + r1) / 2 * math.cos(t), (r0 + r1) / 2 * math.sin(t), 0))
    carve(g, DARK, [crescent(0, 95, 285, y1 - 1), flat_(0), *pipes], [crescent(1.6, 98, 282, y1 - 3), flat_(1.6), *bores, revolve(Geo(), DARK, [(0, y0 - 2), (4.4, y0 - 2), (4.4, y0 + 4), (0, y0 + 4)], toward((spot.x, 0, spot.z), UP), 18)])
    for t in range(100, 285, 14):
        a = math.radians(t)
        p = f @ V((56 * math.cos(a), 56 * math.sin(a), 0))
        box(g, DARK, p.x - 1.4, p.x + 1.4, 310, FLANGE - 12, p.z - 1.4, p.z + 1.4, 0.4)
    return g


def filter_():
    """A round box with folded paper in it. The fuel comes in from the pump below, and leaves through the middle of the lid."""
    r = IN['filter']
    f = toward((PX, 0, PZ), UP)
    solids = [revolve(Geo(), WHITE, [(0, 262), (r - 4, 262), (r, 266), (r, 340), (r + 1.5, 342), (r + 1.5, 350), (r - 3, 354), (0, 354)], f, 40), revolve(Geo(), WHITE, [(0, 350), (7, 350), (7, FLANGE + 0.5), (0, FLANGE + 0.5)], f, 24)]
    g = carve(Geo(), WHITE, solids, [revolve(Geo(), WHITE, [(0, 264.4), (r - 5, 264.4), (r - 2.4, 267), (r - 2.4, 349), (r - 5, 351.6), (0, 351.6)], f, 40), revolve(Geo(), WHITE, [(0, 258), (4.8, 258), (4.8, 266), (0, 266)], f, 24), revolve(Geo(), WHITE, [(0, 350), (2.6, 350), (2.6, FLANGE + 2), (0, FLANGE + 2)], f, 20)])
    # The paper, in folds.
    folds = [V((q * math.cos(math.pi * k / 24), q * math.sin(math.pi * k / 24))) for k in range(48) for q in ((r - 5,) if k % 2 else (r - 16,))]
    slab(g, 'paper-filter', folds, 74, f @ Matrix.Translation((0, 0, 270)), [circle(0, 0, r - 18, 32)], 0.1)
    return g


def pump():
    """The electric pump, with a way through its middle: past its wheel and its motor, as such pumps have it."""
    f = toward((PX, 0, PZ), UP)
    bore = lambda: revolve(Geo(), DARK, [(0, 200), (3, 200), (3, 275), (0, 275)], f, 20)
    g = carve(Geo(), 'steel-bare', [revolve(Geo(), 'steel-bare', [(0, 220), (17, 220), (19, 222), (19, 246), (17, 248), (0, 248)], f, 36)], [bore()])
    carve(g, DARK, [revolve(Geo(), DARK, [(0, 247), (17, 247), (17, 252), (9, 253), (5, 254), (5, 268), (0, 268)], f, 28)], [bore()])
    pillow(g, 'paper-filter', toward((PX, 214.5, PZ), UP), rect(-30, 30, -22, 22, 14), 0, 5, 2, 2)
    return carve(g, DARK, [revolve(Geo(), DARK, [(0, 218.5), (10, 218.5), (10, 221.5), (0, 221.5)], f, 24)], [bore()])


def cup():
    """The small tank around the pump, which keeps fuel there in a bend."""
    r, y0, y1 = IN['cup'], IN['cupLow'], IN['cupHigh']
    g = revolve(Geo(), 'plastic-gray', [(0, y0), (r, y0), (r, y1), (r - 2, y1), (r - 2, y0 + 2), (0, y0 + 2)], toward((PX, 0, PZ), UP), 48)
    return box(g, 'plastic-gray', PX + r - 2, PX + r + 5, y0 + 40, y1 - 3, PZ - 9, PZ + 9, 1)


SENDER = V((PX + IN['cup'] + 14, 280, PZ))
ARM = size(120, 'guessed', 'its float has to reach top and bottom')


def sender():
    x, y, z = SENDER
    g = box(Geo(), DARK, x - 12, x - 5, y - 32, y + 16, z - 13, z + 13, 1.2)
    box(g, 'steel-zinc-plated', x - 5.2, x - 4.4, y - 24, y - 6, z - 9, z + 9, 0.2)
    tube(g, 'wire-blue', [(x - 8, y + 16, z - 5), (x - 8, y + 60, z - 12), (PX + 22, FLANGE - 2, PZ - 14)], 1.1)
    return tube(g, 'wire-brown', [(x - 8, y + 16, z + 5), (x - 8, y + 60, z + 8), (PX + 22, FLANGE - 2, PZ - 8)], 1.1)


def arm():
    x, y, z = SENDER
    g = drum(Geo(), WHITE, (x, y, z - 6), (0, 0, 1), 4, 12)
    tube(g, 'steel-bare', [(x, y, z + 5), (x + 8, y, z + 7), (x + ARM - 30, y, z + 7), (x + ARM - 4, y, z + 5), (x + ARM, y, z + 1), (x + ARM, y, z - 22)], 1.3)
    return pillow(g, DARK, toward((x + ARM, y - 8, z - 8), UP), rect(-14, 14, -20, 20, 5), 0, 16, 2, 2)


def regulator():
    p = V((PX - 24, 249, PZ + 24))
    return lathe(Geo(), 'steel-zinc-plated', [(4, -17), (4, -10), (7, -9), (7, -4), (10, -3), (10, 5), (7.5, 7), (0.01, 7)], toward(p, UP), 24)


# ---------------------------------------------------------------- Filler


# On the neck's upper side: where the breather's thick pipe ends in it, and the stub for the thin one.
_over = (V((0, 1, 0)) - OUT * OUT.y).normalized()
THIN_IN = NECK - OUT * 4 + _over * 19 + V((0, 0, 6))  # below the cap


def filler_pipe():
    """Steel: the pipe with its wide neck, and the breather beside it, which ends in the neck."""
    g = Geo()
    f = toward(NECK, OUT)
    air = [*[V(p) for p in BREATHER[:-1]], V(BREATHER[-1]).lerp(NECK, 0.12), NECK + OUT * 7 + _over * 12]
    vessel(g, 'paint-black', [rod([V(p) for p in PIPE], 38, 8, 28), rod(air, 19, 8, 20), revolve(Geo(), DARK, [(0, -14), (20, -14), (20, -3), (27, 6), (31, 9), (31, 17), (33, 17.5), (33, 20), (0, 20)], f, 40)],
           [rod([V(p) for p in PIPE], 35.2, 8, 28, 2), rod(air, 16.6, 8, 20, 1), revolve(Geo(), DARK, [(0, -8), (17.6, -8), (17.6, 0), (25, 9), (25, 21), (0, 21)], f, 40)], [neck(THIN_IN, _over, 6.6, 4.4, 22, 0.5, inward=4, deep=8)])
    for k in (2, 4, 7):
        a, b = V(PIPE[k]), V(BREATHER[k])
        box(g, 'steel-bare', *sorted((a.x - 8, b.x + 8)), min(a.y, b.y) - 1, min(a.y, b.y) + 1, a.z - 8, a.z + 8, 0.3)
    return g


CAP = NECK + OUT * 20


def cap():
    f = toward(CAP, OUT, (0, 0, 1))
    g = lathe(Geo(), DARK, [(0.01, -19), (20, -19), (23, -16), (23, -0.4), (0.01, -0.4)], f, 32)
    revolve(g, DARK, [(0, 0.2), (39, 0.2), (40, 2), (40, 6), (37, 8), (0, 8)], f, 56)
    pillow(g, DARK, f, [(-34, -7), (34, -7), (36, 0), (34, 7), (-34, 7), (-36, 0)], 7.5, 19, 3, 0, 1)
    return g


def tether():
    f = toward(CAP, OUT, (0, 0, 1))
    return tube(Geo(), DARK, [f @ V(p) for p in ((38, 6, 3), (48, 26, -2), (52, 44, -10), (40, 58, -14))], 1.6)


def rubber_cup():
    """Closes the gap between the neck and the body's bowl."""
    return revolve(Geo(), RUBBER, [(31.4, 2), (35, 2), (36, 10), (41, 13), (43, 10), (48, 14), (50, 11), (58, 18), (60, 18), (60, 21), (56, 21), (50, 15), (48, 17.5), (43, 13.5), (41, 16.5), (34, 14), (31.4, 14)], toward(NECK, OUT), 56)


def wire_ring(r, high_, thick=1.1):
    return revolve(Geo(), 'steel-bare', [(r, high_), (r + thick, high_ - thick), (r + 2 * thick, high_), (r + thick, high_ + thick)], toward(NECK, OUT), 48, 8, 352)


def holder(lines, at, normal, wide=16, mat=DARK):
    """A plastic block with a groove for each pipe: `lines` are (place, radius)."""
    g = Geo()
    way = V(normal).normalized()
    for p, r in lines:
        revolve(g, mat, [(r + 0.2, -wide / 2), (r + 3, -wide / 2), (r + 3, wide / 2), (r + 0.2, wide / 2)], toward(p, way), 18, 0, 360)
    a, b = V(lines[0][0]), V(lines[-1][0])
    for (p, r), (q, s) in zip(lines, lines[1:]):
        p, q = V(p), V(q)
        d = (q - p).normalized()
        a, b = p + d * (r + 2), q - d * (s + 2)
        if (b - a).dot(d) > 0.5:
            f = toward(a, d, way)
            box(one := Geo(), mat, -wide / 2, wide / 2, -3, 3, 0, (b - a).length, 0.5)
            g.put(one, f)
    return g


def on_line(points, z, step=4):
    line = spline(points, step)
    k = min(range(1, len(line) - 1), key=lambda i: abs(line[i].z - z))
    return line[k], (line[k + 1] - line[k - 1]).normalized()


# ---------------------------------------------------------------- Lid


def lever():
    x, y, z = LEVER
    return pillow(Geo(), DARK, toward((x, y, z), (0, 0.3, -1), (1, 0, 0)), rect(-14, 14, -26, 6, 5), 0, 9, 3, 1)


def retainer():
    f = toward(PIN - V((0, 0, 16)), (0, 0, 1))
    return revolve(Geo(), DARK, [(4.2, 0), (11, 0), (11, 9), (15, 10), (15, 12.5), (9, 13), (4.2, 13)], f, 24)


def build():
    begin((0, 0, 0))
    with bay.in_car():
        draw()


def joined(points, k, into=0.0):
    """A line cut in two at its k-th point, both straight there. The second one starts `into` mm inside the first."""
    p, d = V(points[k]), (V(points[k + 1]) - V(points[k - 1])).normalized()
    return [*points[:k], p - d * 26, p - d * 10, p], [p - d * into, p + d * 10, p + d * 24, *points[k + 1:]]


def vapor_line():
    return joined(VAPOR, 6, 14)[1]


def fresh_line():
    return [_from('air', 13), _from('air', 24), _from('air', 40), V((0, TOP + 30, -760)), V((60, TOP + 32, -900)), V((190, TOP + 38, -1010)), V((262, 414, -1062)), V((287, 419, -1100)), V((291, 418.5, -1118))]


def thin_line():
    return [*[V(p) for p in THIN[:-2]], THIN_IN + _over * 40 + V((-34, 0, -10)), THIN_IN + _over * 34 + V((-8, 0, -2)), THIN_IN + _over * 18, THIN_IN + _over * 7]


def draw():
    root = 'fuel'
    node(root)
    part('fuel-tank', root, (0, 280, -690), shell(), out=[0, -0.12, 0])
    part('fuel-tank-breather', 'fuel-tank', (tank.VENT[0], TOP, tank.VENT[1]), breather())
    for k in range(4):
        geo, spot = pad(k)
        part(f'fuel-tank-pad-{k + 1}', 'fuel-tank', spot, geo, out=[0, 0.03, 0])
    for side, line, front, rear in (('left', tank.BANDS[0], (234, 292, -398), (259, 336, -1112)), ('right', tank.BANDS[1], (-302, 292, -398), (-292, 306, -986))):
        steel, rub, ends = band(line, front, rear)
        name = f'fuel-tank-band-{side}'
        part(name, root, front, steel, out=[0, -0.28, 0])
        part(f'{name}-strip', name, front, rub, out=[0, 0.02, 0])
        bolts(f'{name}-bolt', root, ends, (0, -1, 0), 'bolt-91673a1025', way=[0, -0.34, 0])
    geo, height = heat_shield()
    part('fuel-tank-shield', root, (-120, 200, -690), geo, out=[0, -0.2, 0])
    for k, (x, z) in enumerate(PUSH, 1):
        part(f'fuel-tank-shield-clip-{k}', root, (x, float(height(np.array([[x, z]]))[0]), z), push_nut((x, float(height(np.array([[x, z]]))[0]) - 0.6, z)), moves=True, out=[0, -0.24, 0])
    # The pump and all that comes out with it.
    screwed('fuel-tank-ring', root, RING, UP, lock_ring(), out=[0, 0.34, 0])
    part('fuel-tank-gasket', root, (PX, FLANGE - 2, PZ), revolve(Geo(), RUBBER, [(HOLE - 1, FLANGE - 2.4), (HOLE + 6, FLANGE - 2.4), (HOLE + 6, FLANGE + 0.3), (HOLE - 1, FLANGE + 0.3)], toward((PX, 0, PZ), UP), 48), out=[0, 0.1, 0])
    part('fuel-pump-plate', root, (PX, FLANGE, PZ), plate(), moves=True, out=[0, 0.3, 0])
    on = 'fuel-pump-plate'
    part('fuel-canister', on, (PX, 340, PZ), canister(), out=[-0.09, 0, 0])
    part('fuel-filter', on, (PX, 310, PZ), filter_(), out=[0, -0.05, 0])
    part('fuel-pump', on, (PX, 230, PZ), pump(), out=[0, -0.16, 0])
    f = toward((PX, 0, PZ), UP)
    part('fuel-pump-spacer', on, (PX, 255, PZ), revolve(Geo(), RUBBER, [(5.2, 253.5), (9, 253.5), (9, 257.5), (5.2, 257.5)], f, 24), out=[0, -0.1, 0])
    part('fuel-pump-o-ring', on, (PX, 259, PZ), revolve(Geo(), RUBBER, [(5.1, 258), (6.3, 257.8), (7.5, 259), (6.3, 260.2), (5.1, 260)], f, 24), out=[0, -0.08, 0])
    part('fuel-pressure-regulator', on, (PX - 24, 249, PZ + 24), regulator(), out=[-0.05, -0.08, 0.05])
    part('fuel-suction-support', on, (PX, 300, PZ), revolve(Geo(), DARK, [(39.2, 298), (41.5, 298), (41.5, 303), (39.2, 303)], f, 36, -30, 80), out=[0.05, 0, 0.05])
    part('fuel-pump-cup', on, (PX, 250, PZ), cup(), out=[0, -0.26, 0])
    part('fuel-level-sender', on, SENDER, sender(), out=[0.08, 0, 0])
    part('fuel-level-arm', 'fuel-level-sender', SENDER, arm(), moves=True)
    harness = tube(Geo(), 'wire-blue', [(PX + 24, FLANGE - 1, PZ - 44), (PX + 44, 335, PZ - 31), (PX + 33, 285, PZ - 29), (PX + 30, 254, PZ - 26), (PX + 9, 253, PZ - 9)], 1.4)
    tube(harness, 'wire-brown', [(PX + 20, FLANGE - 1, PZ - 47), (PX + 41, 335, PZ - 35), (PX + 30, 285, PZ - 33), (PX + 27, 254, PZ - 29), (PX + 5, 253, PZ - 12)], 1.4)
    part('fuel-pump-harness', on, (PX + 40, 330, PZ + 30), harness, out=[0.04, 0, 0.09])
    # The filler.
    part('fuel-filler-hose', root, HOSE[1], hose(Geo(), HOSE, 46, 4.4), out=[0.04, -0.06, -0.02])
    for k, (p, way) in enumerate(bay.ends(HOSE), 1):
        geo = revolve(Geo(), ZINC, [(23.2, -5), (24, -5), (24, 5), (23.2, 5)], toward(p + way * 14, way), 40)
        spot = toward(p + way * 14, way) @ V((26, 0, 0))
        drum(geo, ZINC, spot - V((0, 9, 0)), UP, 3.4, 18, 0.5, 10)
        part(f'fuel-filler-hose-clamp-{k}', root, p + way * 14, geo, out=[0.06, -0.06, -0.02])
    part('fuel-filler-pipe', root, PIPE[4], filler_pipe(), out=[0.12, 0.05, -0.1])
    thin = thin_line()
    part('fuel-breather-thin', root, THIN[3], hose(Geo(), thin, 8, 1, 'paint-black', 6, 10), out=[0.1, 0.09, -0.12])
    fresh = fresh_line()
    part('fuel-canister-hose', root, (100, TOP + 14, -760), hose(Geo(), fresh, 13, 2.8), out=[0, 0.12, 0])
    clamp = lambda p, r: revolve(Geo(), ZINC, [(r, -4), (r + 0.9, -4), (r + 0.9, 4), (r, 4)], toward(p, (0.5, 0, -0.85)), 24)
    part('fuel-breather-clamp', root, (322, 392.6, -1121), clamp((322, 392.6, -1121), 12.2), out=[0.04, 0.05, 0])
    screwed('fuel-cap', root, CAP, OUT, cap(), out=[0.24, 0.06, 0])
    part('fuel-cap-gasket', 'fuel-cap', CAP, revolve(Geo(), RUBBER, [(24, -3.5), (28.5, -3.5), (28.5, 0.5), (24, 0.5)], toward(CAP, OUT), 40), out=[0, -0.02, 0])
    part('fuel-cap-tether', root, CAP, tether(), out=[0.2, 0.05, 0])
    part('fuel-filler-shield', root, NECK, rubber_cup(), out=[0.15, 0.04, 0])
    part('fuel-filler-shield-ring-1', root, NECK, wire_ring(35.3, 6), out=[0.11, 0.03, 0])
    part('fuel-filler-shield-ring-2', root, NECK, wire_ring(60.2, 19.5), out=[0.18, 0.05, 0])
    for name, k in (('fuel-filler-clamp', 3), ('fuel-breather-holder', 5)):
        p, way = V(PIPE[k]), (V(PIPE[k + 1]) - V(PIPE[k - 1])).normalized()
        put = lambda pts: min(spline(pts, 3), key=lambda q: abs((q - p).dot(way)) + (q - p).length * 0.2)
        part(name, root, p, holder([(p, 19), (put(BREATHER), 9.5), (put(THIN), 4)], p, way), out=[-0.06, 0.03, 0])
    s = V((468, 512, -1650))
    part('fuel-filler-support-lower', root, s, slab(Geo(), STEEL, flat([(-26, -30), (30, -24), (34, 26), (-20, 34)], 6), 2, toward(s, (0.75, 0.1, 0.65)), [circle(-10, -12, 5.2), circle(14, 12, 3.4)]), out=[-0.04, 0.02, 0.1])
    s2 = V((482, 544, -1648))
    part('fuel-filler-support-upper', root, s2, slab(Geo(), STEEL, flat([(-24, -26), (26, -18), (30, 40), (-14, 44)], 6), 2, toward(s2, (0.75, 0.1, 0.65)), [circle(4, -8, 3.4)]), out=[-0.02, 0.04, 0.13])
    part('fuel-filler-protector', root, (530, 520, -1640), pillow(Geo(), DARK, toward((526, 561, -1632), (0.55, 0.1, 0.83)), fillet([(-46, -60), (52, -70), (62, 66), (-30, 74)], 12), 0, 5, 1.5, 1), out=[0.02, 0, 0.18])
    # Lines to the engine.
    part('fuel-tank-tube', root, MAIN[3], hose(Geo(), joined(MAIN, 5)[0], 9, 1.2, DARK, 6, 12), out=[0, 0.1, 0])
    way = (V(MAIN[6]) - V(MAIN[4])).normalized()
    joint = revolve(Geo(), WHITE, [(4.35, -14), (7, -14), (8.5, -12.5), (8.5, 14.5), (7, 16), (3.85, 16), (3.85, 0), (4.35, 0)], toward(MAIN[5], way), 24)
    part('fuel-tank-tube-lock', root, MAIN[5], joint, out=[0.03, 0.03, 0])
    clip = box(Geo(), WHITE, PX + 18, PX + 42, FLANGE + 19, FLANGE + 21, PZ + 14, PZ + 36, 0.6)
    box(clip, WHITE, PX + 18, PX + 20, FLANGE + 8, FLANGE + 20, PZ + 22.4, PZ + 36, 0.4)  # beside the tube
    part('fuel-tube-clip', root, (PX + 30, FLANGE + 19, PZ + 25), clip, out=[0, 0.42, 0])
    part('fuel-tank-vapor-tube', root, VAPOR[2], hose(Geo(), joined(VAPOR, 6)[0], 10.5, 1.5, DARK, 6, 12), out=[0, 0.12, 0])
    part('fuel-main-line', root, MAIN[10], hose(Geo(), joined(MAIN, 5)[1], 8, 1, 'plastic-gray', 8, 12), out=[0, -0.08, 0])
    part('fuel-vapor-line', root, VAPOR[10], hose(Geo(), vapor_line(), 8, 1, 'plastic-gray', 8, 12), out=[0, -0.08, 0])
    for name, spots in (('fuel-line-holder-front', [CLIPS[0]]), ('fuel-line-holder', CLIPS[1:4]), ('fuel-line-holder-rear', [CLIPS[4]])):
        for k, z in enumerate(spots, 1):
            (p, way), (q, _) = on_line(MAIN, z), on_line(VAPOR, z)
            geo = holder([(p, 4), (q, 4)], p, way, 20)
            box(geo, DARK, p.x - 28, p.x - 6, p.y - 5, p.y + 6, z - 10, z + 10, 1)
            box(geo, DARK, (p.x + q.x) / 2 - 7, (p.x + q.x) / 2 + 7, p.y + 5, p.y + 11, z - 7, z + 7, 1)
            part(name if len(spots) == 1 else f'{name}-{k}', root, p, geo, out=[0, -0.14, 0])
    for k, y in enumerate((420, 540), 1):
        near = lambda pts: min(spline(pts, 4)[-120:], key=lambda q: abs(q.y - y) + (0 if q.z > 1110 else 99))
        p, q = near(MAIN), near(VAPOR)
        part(f'fuel-line-holder-bay-{k}', root, p, holder([(p, 4), (q, 4)], p, UP, 16), out=[0, 0, 0.06])
    # The lid's lock.
    part('fuel-lid-lever', root, LEVER, lever(), moves=True, out=[-0.02, 0, -0.08])
    part('fuel-lid-retainer', root, PIN, retainer(), out=[-0.03, 0, -0.05])
    part('fuel-lid-pin', root, PIN, drum(Geo(), DARK, PIN - V((0, 0, 24)), (0, 0, 1), 4, 36, 2), moves=True, out=[-0.03, 0, 0.05])
    cable = [V(LEVER) + V((0, 4, 14)), (672, 470, 890), (716, 362, 760), (726, 346, 600), (724, 346, -200), (724, 348, -760), (722, 480, -920), (700, 700, -1040), (690, 765, -1230), (694, 850, -1450), (727, 940, -1590), (733, 965, -1650), (758 + shape.beside(-1762, 945, 789.3), 945, -1762), (776 + PIN.x - 788, 899, -1746), PIN - V((0, 0, 24))]
    part('fuel-lid-cable', root, (727, 346, 0), tube(Geo(), DARK, cable, 3, 10, 10), out=[-0.1, 0, 0])


# One in the other on purpose: hoses on their pipes, holders around lines, the thread of the ring, foam and rubber that give way.
MEANT = [('fuel-tank', 'fuel-tank-pad'), ('fuel-tank', 'fuel-tank-band'), ('fuel-tank', 'fuel-tank-breather'), ('fuel-tank', 'fuel-filler-hose'), ('look-fuel-tank-ring', 'fuel-tank'), ('fuel-tank-breather', 'fuel-filler-pipe'), ('fuel-filler-hose', 'fuel-filler-pipe'), ('fuel-canister-hose', 'fuel-breather-thin'),
         ('fuel-canister-hose', 'look-fuel-pump-plate'), ('fuel-tank-tube', 'look-fuel-pump-plate'), ('fuel-tank-vapor-tube', 'look-fuel-pump-plate'), ('fuel-main-line', 'fuel-tank-tube'), ('fuel-vapor-line', 'fuel-tank-vapor-tube'), ('look-fuel-cap', 'fuel-filler-pipe'), ('fuel-cap-gasket', 'fuel-filler-pipe'), ('fuel-tank-tube', 'fuel-tank-tube-lock'), ('fuel-tank-shield', 'fuel-tank-shield-clip'), ('fuel-breather-clamp', ''), ('fuel-cap-tether', 'fuel-filler-shield'), ('fuel-pump-harness', 'look-fuel-pump-plate'), ('fuel-lid-cable', 'look-fuel-lid-pin'), ('fuel-line-holder', 'fuel-'), ('fuel-line-holder', 'brake-tube-floor'), ('fuel-tube-clip', 'look-fuel-pump-plate'), ('fuel-pump', 'fuel-tank$'), ('fuel-pump-cup', 'fuel-level-sender'), ('fuel-pump-cup', 'fuel-pump-harness'), ('fuel-breather-thin', 'fuel-filler-shield'), ('fuel-filler-pipe', 'fuel-filler-shield'), ('fuel-cap-tether', 'look-fuel-cap'), ('look-fuel-tank-band', 'fuel-tank-band')]


if __name__ == '__main__':
    build()
    # The lines' middles, for the test in blender/leak-systems.mjs.
    up = lambda name: [V((_from(name, 0).x, FLANGE - 14, _from(name, 0).z)), _from(name, 0) - V((0, 3, 0)), _from(name, 0) + PORTS[name][1] * 4]
    ways = {'fuel': [V((PX, 340, PZ)), V((PX, FLANGE + 3, PZ)), V((_from('fuel', 0).x, FLANGE + 3, _from('fuel', 0).z)), *up('fuel')[1:], *spline(joined(MAIN, 5)[0], 6)], 'fuel-line': spline(joined(MAIN, 5)[1], 8), 'vapor': [*up('vapor'), *spline(joined(VAPOR, 6)[0], 6)], 'vapor-line': spline(vapor_line(), 8), 'air': [*up('air'), *(p for p in spline(fresh_line(), 10) if p.z > -1094)], 'thin': spline(thin_line(), 4)}
    with open(os.path.join(HERE, 'ways.json'), 'w', encoding='utf8') as out_:
        json.dump({name: [[round(c, 1) for c in p] for p in way] for name, way in ways.items()}, out_, separators=(',', ':'))
        out_.write('\n')
    finish(os.path.join(HERE, 'fuel.glb'))
