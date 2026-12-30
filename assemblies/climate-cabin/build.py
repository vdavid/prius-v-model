"""
The heater and air conditioning box behind a Prius Plus's (ZVW40, left-hand drive) dashboard, with the blower case beside it: evaporator,
heater core, electric heater, four flaps with their servo motors, fan, cabin filter with its lid, and the climate computer.

    blender/make.sh climate-cabin

All in the car's millimeters: x to its left, y up, z to the front. The case is walls of 2.5 mm, drawn as lines from the side (`strip`), so
the way of the air is a real room: fan > evaporator > past the heater core or through it > one of three openings.
"""
import math
import os
import random
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '../../blender'))
import bay  # noqa: E402
import details as D  # noqa: E402
from bay import neck, part, rod, toward, vessel  # noqa: E402
from kit import Geo, begin, box, carve, circle, fillet, finish, lathe, loft, node, rect, revolve, size, slab  # noqa: E402
from plan import CHANNEL, DEFROST, DRUM, FACE, FAN, FILTER, FOOT, X  # noqa: E402

V = Vector
CASE, BLACK, ALU, FOAM, RUB = 'plastic-white', 'plastic-black', 'aluminum-machined', 'foam', 'rubber'
P = lambda *points: [V(p) for p in points]
T = 2.5  # the case's wall

# ---------------------------------------------------------------- Sizes

HEATER = size({'high': 154, 'wide': 197, 'deep': 26}, 'published', 'Abakus and Thermotec, for our number. NRF: 210 wide and 32 deep. Valeo: 189 by 154 by 22')
HEATER_PIPE = size({'out': 19, 'in': 16.4}, 'published', 'Valeo says 17')
EVAPORATOR = size({'high': 245, 'wide': 250, 'deep': 38}, 'guessed', 'by a photo of the regular Prius\' one, whose fins have the usual pitch, ± 20')
WARMER = size({'long': 200, 'wide': 60, 'deep': 14}, 'measured', 'by the heater core\'s width, which the drawing gives it too: ± 10')
CABIN_FILTER = size({k: FILTER[k] for k in ('wide', 'long', 'high')}, 'published', 'Herth+Buss, Febi, and Hengst: 215 by 193 to 194 by 29 to 31')
WHEEL = size({'r': FAN['r'], 'inner': 61, 'high': 78}, 'measured', 'one photo beside a ruler, ± 6')
BOX = size({'wide': 2 * X + 5}, 'guessed', 'a photo of the regular Prius without its dashboard gives width to height as 0.9')

SHAFTS = {'temperature': (945, 763), 'face': (936, 888.6), 'foot': (872.5, 813), 'defrost': (1007, 888.6)}  # (z, y)


# ---------------------------------------------------------------- Shapes


def side(x):
    """Draws from the side: an outline's x is the car's z, its y is up, and thickness goes to the car's right from `x`."""
    return toward((x, 0, 0), (-1, 0, 0), (0, 0, 1))


def plan(y):
    """Draws from above: an outline's x is the car's x, its y the car's -z, and thickness goes up from `y`."""
    return toward((0, y, 0), (0, 1, 0), (1, 0, 0))


def strip(points, thick=T, closed=False):
    """A line made into a wall: its outline, `thick` across, with sharp corners kept."""
    points = [V((*p, 0)) for p in points]
    n = len(points)
    left, right = [], []
    for i, p in enumerate(points):
        a = points[i - 1] if i or closed else None
        b = points[(i + 1) % n] if i < n - 1 or closed else None
        ways = [(p - a).normalized() if a is not None else None, (b - p).normalized() if b is not None else None]
        ways = [w for w in ways if w is not None]
        normals = [V((-w.y, w.x, 0)) for w in ways]
        middle = sum(normals, V((0, 0, 0))).normalized()
        by = thick / 2 / max(0.5, middle.dot(normals[0]))
        left.append(p + middle * by)
        right.append(p - middle * by)
    return [(p.x, p.y) for p in (*left, *reversed(right))]


def wall(g, points, x0=X, x1=-X, mat=CASE, thick=T):
    """A wall of the case, seen from the side, right across it."""
    return slab(g, mat, strip(points, thick), x0 - x1, side(x0), bevel=0.4)


def turn_rib(g, at, long=10, r=5):
    """A screw's post with its screw, on the case's outer side, looking to the rear."""
    lathe(g, CASE, [(r + 1, 0), (r, 1), (r, long)], toward(at, (0, 0, -1)), 18)
    lathe(g, 'steel-zinc-plated', [(4.4, long), (4.4, long + 1.4), (3, long + 2.6)], toward(at, (0, 0, -1)), 16)


OUTLINE = [(1084, 894), (1093, 886), (1095, 760), (1095, 540), (1088, 520), (1056, 505.5), (1000, 503.5), (890, 508), (872, 516), (867, 530), (867, 774)]
HIDE = [(z, y) for z, y in ((1084, 896), (1095, 889), (1097, 760), (1097, 538), (1090, 517), (1056, 503.5), (1000, 501.5), (890, 506), (870, 514), (865, 530), (865, 885), (871, 896))]


def heater_case():
    """The box's shell and its inner walls."""
    g = Geo()
    # Its floor has a hole over the drain's nipple.
    wall(shell := Geo(), OUTLINE)
    carve(g, CASE, [shell], [revolve(Geo(), CASE, [(0, -24), (5.5, -24), (5.5, 24), (0, 24)], toward((-70, 500, 1012), (0, 1, 0)), 20)])
    wall(g, [(867, 814), (867, 884), (870, 893)])  # between the openings for the feet and the face
    wall(g, [(934, 894), (1008, 894)])  # between face and windshield
    wall(g, [(1095, 766), (1016, 763)])  # above the evaporator
    wall(g, [(945, 692), (945, 577), (867, 571)])  # in front of the heater core and below it
    wall(g, [(949, 768), (931, 768), (922, 760), (922, 745)], thick=2)  # over the gap in front of the heater core
    # The channel to the feet.
    c = CHANNEL
    wall(g, [(867, c['top']), (c['back'] + 6, c['top']), (c['back'], c['top'] - 6), (c['back'], c['low'] + 4)])
    for s in (1, -1):
        x = sorted((s * c['half'], s * X))
        wall(g, [(c['back'], c['low'] + 4), (c['back'] + 4, c['low']), (867, c['low'])], x[1], x[0])
    slope = [(c['back'], c['low'] + 5), (c['back'], c['bottom'])]
    wall(g, slope, c['half'] + T, -c['half'] - T)
    wall(g, [(866.6, 534), (866.6, c['bottom'] - 0.4)], c['half'] + T, -c['half'] - T)
    for s in (1, -1):
        slab(g, CASE, [(c['back'], c['bottom']), (867, c['bottom']), (867, c['low'] + 1), (c['back'], c['low'] + 1)], T, side(s * c['half'] + (T if s > 0 else 0)), bevel=0.3)
    # Both side plates: holes for the fan's air, the pipes, the shafts, and the electric heater.
    shaft = [circle(z, y, 4.15, 16) for z, y in SHAFTS.values()]
    air = rect(1058, 1090, 545, 748, 5)
    pipes = [circle(908, 590.5, 9.7, 24), circle(908, 727.5, 9.7, 24)]
    slab(g, CASE, HIDE, T, side(X + T), [*shaft, *pipes], 0.5)
    slab(g, CASE, HIDE, T, side(-X), [air, *shaft, rect(884, 914, 755, 773, 3)], 0.5)
    # What makes it a molded case: the seam in its middle, ribs, posts with screws, clips, and the numbers that the mold leaves.
    for z0, z1, y0, y1 in ((861.5, 865.5, 822, 884), (861.5, 865.5, 520, 768)):
        box(g, CASE, -4, 4, y0, y1, z0, z1, 0.8)
    for x in (-128, -96, 96, 128):
        box(g, CASE, x - 0.9, x + 0.9, 524, 766, 860, 865.8, 0.4)
    for y in (560, 640, 712):
        for s in (1, -1):
            box(g, CASE, *sorted((s * 67, s * 150)), y - 0.9, y + 0.9, 860, 865.8, 0.4)
    for y in (836, 866):
        box(g, CASE, -150, 150, y - 0.9, y + 0.9, 860.5, 865.8, 0.4)
    for at in ((-142, 874, 865.5), (142, 874, 865.5), (-142, 536, 865.5), (142, 536, 865.5), (-108, 600, 865.5), (108, 600, 865.5)):
        turn_rib(g, at)
    # Its three brackets to the dashboard's beam, with bolts.
    for x, y in ((-118, 902), (118, 902)):
        slab(g, CASE, fillet([(-14, -16), (14, -16), (14, 14), (-14, 14)], 5), 5, toward((x, y, 866), (0, 0, -1), (1, 0, 0)), [circle(0, 3, 3.6, 14)], 0.6)
        D.bolt(g, (x, y + 3, 861), (0, 0, -1), 6)
        for s in (-9, 9):
            box(g, CASE, x + s - 1, x + s + 1, y - 14, y + 8, 866, 871.5, 0.4)
    D.raised(g, CASE, toward((-105, 675, 864.5), (0, 0, -1), (-1, 0, 0)), '>PP-T20<', 7)
    D.label(g, toward((108, 660, 864.6), (0, 0, -1), (-1, 0, 0)), 'unread-code', 36)
    for y in (560, 610, 660, 710, 850):
        for x in (X + T, -X - T):
            way = 1 if x > 0 else -1
            if way > 0 or y < 540 or y > 760:
                D.clip(g, CASE, toward((x, y, 1078), (way, 0, 0), (0, 0, 1)), wide=10, long=16)
    # A rim around the lower half, where the tray is screwed on.
    for x in (X + T, -X - T):
        way = 1 if x > 0 else -1
        box(g, CASE, *sorted((x, x + way * 5)), 532, 535, 868, 1094, 0.6)
    # The feet of the wall in front of the defroster's opening, and the drain's nipple.
    solid, bore = neck((-70, 503, 1012), (0, -1, 0), 14, 11, 10, 0.4, inward=2, deep=8)
    vessel(g, CASE, [solid], [bore])
    return D.has(g, 'molding', 'ribs', 'bosses', 'clips', 'letters', 'sticker')


def fins(g, x0, x1, y0, y1, z0, z1, tubes, deep=1.0, into=8, folds=60, mat='steel-galvanized'):
    """A core with flat, hollow tubes that stand upright and reach `into` both tanks, and folded fins between them."""
    step = (x1 - x0) / tubes
    for k in range(tubes):
        x = x0 + step * (k + 0.5)
        slab(g, ALU, rect(-0.9, 0.9, z0, z1, 0.8, 2), y1 - y0 + 2 * into, Matrix(((1, 0, 0, x), (0, 0, -1, y1 + into), (0, 1, 0, 0), (0, 0, 0, 1))), [rect(-0.5, 0.5, z0 + 1.2, z1 - 1.2, 0.4, 2)], 0.05)
    for k in range(tubes + 1):
        a, b = x0 + step * (k - 0.5) + 0.9 if k else x0, x0 + step * (k + 0.5) - 0.9 if k < tubes else x1
        verts = [V((b if i % 2 else a, y0 + (y1 - y0) * i / folds, z)) for i in range(folds + 1) for z in (z0 + deep, z1 - deep)]
        g.add(verts, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(folds)], mat, sharp=10)


def tank(g, x0, x1, y, z, high, deep, slots, necks=(), bores=()):
    """A core's end tank: a hollow bar with round sides, slots for the tubes on one face (`slots`: up or down, their places), and pipe ends."""
    solid = slab(Geo(), ALU, rect(z - deep / 2, z + deep / 2, y - high / 2, y + high / 2, min(high, deep) * 0.35, 4), x1 - x0, side(x1), bevel=0.8)
    room = slab(Geo(), ALU, rect(z - deep / 2 + 1.6, z + deep / 2 - 1.6, y - high / 2 + 1.6, y + high / 2 - 1.6, min(high, deep) * 0.28, 4), x1 - x0 - 4, side(x1 - 2), bevel=0.2)
    way, xs, d = slots
    cut = [box(Geo(), ALU, x - 0.55, x + 0.55, *sorted((y + way * high * 0.2, y + way * (high / 2 + 2))), z - d, z + d, 0.02) for x in xs]
    vessel(g, ALU, [solid], [room, *cut, *bores], necks)


def evaporator():
    """The cold one: upright tubes between two double tanks, both pipes on the upper right, and the foam that seals it into the box."""
    g = Geo()
    w, z, d = EVAPORATOR['wide'] / 2, 1034, EVAPORATOR['deep'] / 2
    low, high = 512, 512 + EVAPORATOR['high']
    n = 30
    fins(g, -w, w, low + 24, high - 24, z - d + 1, z + d - 1, n, folds=64)
    xs = [-w + 2 * w * (k + 0.5) / n for k in range(n)]
    # The two pipes open into the upper tank's right end. The wall that splits it into a cold and a warm side isn't drawn.
    ways = [rod(P((-w - 5, high - 8, 1044), (-w + 1, high - 8, 1044), (-w + 6, high - 8, 1044)), 12.6), rod(P((-w - 5, high - 17, 1026), (-w + 1, high - 17, 1026), (-w + 6, high - 17, 1026)), 5.6, n=16)]
    for y, way in ((high - 12, -1), (low + 12, 1)):
        tank(g, -w - 2, w + 2, y, z, 24, 2 * d, (way, xs, d - 6), bores=ways if way < 0 else ())
        for k in range(9):
            for e in (-1, 1):
                box(g, ALU, -w + 12 + k * 28, -w + 14 + k * 28, y - 8, y + 8, *sorted((z + e * (d - 0.4), z + e * (d + 0.8))), 0.3)
    for x in (-w - 1, w + 1):
        box(g, ALU, x - 0.7, x + 0.7, low + 20, high - 20, z - d + 1, z + d - 1, 0.3)
    # Pipes: out of the upper tank's end, through the side plate, and forward to the valve.
    from_, to = V((-w - 1, high - 8, 1044)), V((-126, 804, 1125))
    big = P(from_, (-136, 749, 1046), (-146, 756, 1056), (-147, 772, 1068), (-140, 792, 1082), (-128, 803, 1098), (-126, 804, 1112), to)
    small = P((-w - 1, high - 17, 1026), (-135, 740, 1028), (-143, 748, 1044), (-139, 764, 1062), (-131, 776, 1080), (-126, 780, 1096), (-126, 780, 1112), (-126, 780, 1125))
    D.pipe(g, big, 15.8, beads=(False, False))
    D.pipe(g, small, 8, beads=(False, False), n=12, wall=1.2)
    for at, r in ((to, 9.1), (small[-1], 7.6)):
        revolve(g, RUB, [(r - 2.2, -9), (r - 0.4, -9), (r - 0.4, -6.5), (r - 2.2, -6.5)], toward(at, (0, 0, 1)), 20)
    # Foam: below, beside, and on top.
    box(g, FOAM, -X + 1, X - 1, high, 762.5, z - 16, z + 16, 0.6)
    # In three pieces: water from in front of the evaporator runs between them to the drain.
    for a, b in ((-X + 1.5, -82), (-58, 44), (60, X - 1.5)):
        box(g, FOAM, a, b, 508, 512, z - 14, z + 14, 1)
    for s in (1, -1):
        box(g, FOAM, *sorted((s * (w + 2.5), s * (X - 1))), 512, high - 26, z - 13, z + 13, 1)
        box(g, FOAM, *sorted((s * (w + 2.5), s * (X - 1))), high - 26, 760, z - 3.5 if s < 0 else z - 13, z + 1.5 if s < 0 else z + 13, 1)
    return D.has(g, 'casting', 'machined', 'pipe')


def expansion_valve():
    """A block of aluminum between the evaporator's pipes and the lines under the hood, with its capsule on top."""
    g = Geo()
    x, y, z = -126, 792, 1129
    rooms = [rod(P((x, y + s, z - 14), (x, y + s, z), (x, y + s, z + 14)), r * 2, n=20) for s, r in ((12, 8), (-12, 4))]
    vessel(g, ALU, [box(Geo(), ALU, x - 14, x + 14, y - 26, y + 27, z - 8.5, z + 8.5, 1.2)], rooms)
    lathe(g, 'steel-bare', [(8, 0), (8, 3), (14, 6), (15, 8), (15, 11), (8, 14), (3, 14.5)], toward((x, y + 26.5, z), (0, 1, 0)), 28)
    lathe(g, 'copper', [(1.6, 14), (1.6, 18), (1, 20)], toward((x, y + 26.5, z), (0, 1, 0)), 12)
    D.bolt(g, (x + 9, y, z - 8.5), (0, 0, -1), 5)
    D.label(g, toward((x + 14.2, y - 8, z), (1, 0, 0), (0, 0, -1)), 'unread-tag', 13)
    return D.has(g, 'machined', 'casting', 'sticker', 'plug', 'bolt', 'holes')


def heater_core():
    """The warm one: upright tubes between two tanks, both pipes out of their left ends and forward through the firewall, and its foam frame."""
    g = Geo()
    w, z, d = HEATER['wide'] / 2, 908, HEATER['deep'] / 2
    low, high = 582, 582 + HEATER['high']
    n = 24
    fins(g, -w, w, low + 17, high - 17, z - d + 1, z + d - 1, n, folds=52)
    xs = [-w + 2 * w * (k + 0.5) / n for k in range(n)]
    for y, way in ((high - 8.5, -1), (low + 8.5, 1)):
        solid, bore = neck((w - 2, y, z), (1, 0, 0), HEATER_PIPE['out'], HEATER_PIPE['in'], 20, 0, inward=0, deep=10)
        tank(g, -w, w, y, z, 17, 2 * d, (way, xs, d - 5), [(solid, bore)])
    r = HEATER_PIPE['out']
    line = {'low': P((w + 14, low + 8.5, z), (142, 590.5, z), (160, 597, 906), (166, 625, 908), (169, 660, 925), (169, 690, 975), (167, 712, 1050), (163, 719, 1086), (152, 720, 1122), (150, 720, 1152)),
            'high': P((w + 14, high - 8.5, z), (142, 727.5, z), (162, 728, 916), (166, 732, 950), (167, 742, 1010), (167, 756, 1058), (163, 765, 1088), (152, 766, 1122), (150, 766, 1152))}
    for one in line.values():
        D.pipe(g, one, r, beads=(False, True), n=20, wall=(r - HEATER_PIPE['in']) / 2)
    # The black foam around the end with the pipes, and what fills the box beside it.
    for s in (1, -1):
        # On the left the pipes themselves fill what's above and below.
        y0, y1 = (low + 18.6, high - 18.6) if s > 0 else (low - 1, high + 1)
        box(g, FOAM, *sorted((s * (w + 0.5), s * (w + 9))), max(low, y0), min(high, y1), z - d - 1, z + d + 1, 1.5)
        box(g, FOAM, *sorted((s * (w + 9), s * (X - 0.5))), y0, y1, z - 5, z + 5, 1)
        for e in (-1, 1) if s > 0 else ():
            box(g, FOAM, w + 0.5, w + 9, low, high, *sorted((z + e * 9.8, z + e * (d + 1))), 0.6)
    # And a collar of it on each pipe, in the case's holes.
    for y in (low + 8.5, high - 8.5):
        revolve(g, FOAM, [(r / 2 - 0.4, -2.4), (r / 2 + 1.6, -2.4), (r / 2 + 1.6, 3.6), (r / 2 - 0.4, 3.6)], toward((X, y, z), (1, 0, 0)), 24)
    box(g, FOAM, -X + 1, X - 1, high - 1, 747, z + d - 6, z + d + 2.5, 0.6)
    box(g, FOAM, -X + 1, X - 1, 572, low + 1, z - 8, z + 8, 0.6)
    return D.has(g, 'casting', 'machined', 'pipe')


def grommet():
    """The rubber plate that seals both pipes in the firewall."""
    g = Geo()
    place = toward((150, 743, 1118), (0, 0, 1), (1, 0, 0))
    slab(g, RUB, rect(-24, 24, -47, 47, 22, 8), 7, place, [circle(0, s * 23, 9.6, 24) for s in (1, -1)], 2)
    slab(g, RUB, rect(-20, 20, -43, 43, 19, 8), 22, place @ Matrix.Translation((0, 0, -15)), [circle(0, s * 23, 9.6, 24) for s in (1, -1)], 1.5)
    for s in (1, -1):
        revolve(g, RUB, [(9.6, 5), (15, 5), (13, 7), (11.5, 8.5), (9.6, 8.5)], place @ Matrix.Translation((0, s * 23, 0)), 28)
    return g


def warmer():
    """The electric heater for cold starts: four rows of fins between flat rods, a black frame, a white head with the makers' label, and its wires."""
    g = Geo()
    long, wide, deep = WARMER['long'], WARMER['wide'], WARMER['deep']
    c, s = math.cos(math.radians(13)), math.sin(math.radians(13))
    # Across: from the rear wall down to the front.
    place = Matrix(((0, -1, 0, 0), (s, 0, c, 762.5), (-c, 0, s, 898), (0, 0, 0, 1)))
    row = (wide - 8) / 4
    at = lambda x, y, z: place @ V((x, y, z))
    for k in range(5):
        v = -wide / 2 + 4 + row * k
        box(rib := Geo(), ALU if k in (0, 4) else 'plastic-gray', v - 1, v + 1, -long / 2, long / 2, -deep / 2, deep / 2, 0.3)
        g.put(rib, place)
        if k < 4:
            verts = [at(v + (row - 1.2 if i % 2 else 1.2), -long / 2 + long * i / 110, h) for i in range(111) for h in (-deep / 2 + 0.6, deep / 2 - 0.6)]
            g.add(verts, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(110)], 'steel-galvanized', sharp=10)
    for y0, y1 in ((-long / 2 - 9, -long / 2), (long / 2, long / 2 + 6)):
        box(end := Geo(), BLACK, -wide / 2, wide / 2, y0, y1, -deep / 2 - 1.5, deep / 2 + 1.5, 1)
        g.put(end, place)
    # What closes the rest of the box's width.
    box(fill := Geo(), BLACK, -wide / 2 + 1, wide / 2 - 1, -X + 1, -long / 2 - 8, -4, 4, 0.6)
    box(fill, BLACK, -wide / 2 + 1, wide / 2 - 1, long / 2 + 5, X - 0.5, -4, 4, 0.6)
    g.put(fill, place)
    # `place`'s y points to the car's right: the head sits outside of the box there.
    box(head := Geo(), CASE, -13, 13, X - 1, X + 16, -7, 7, 1.5)
    box(head, BLACK, -20, 20, X + 3, X + 6, -12, 12, 1)
    g.put(head, place)
    D.label(g, place @ toward((0, X + 16.2, 0), (0, 1, 0), (1, 0, 0)), 'unread-tag', 22)
    start = place @ V((0, X + 12, 6))
    D.taped(g, P(start, start + V((-4, -8, 0)), (-164, 720, 890), (-162, 660, 886), (-162, 612, 882)), 7, 'tape-cloth')
    D.wires(g, P((-162, 616, 882), (-163, 600, 882), (-164, 584, 882)), 6, 2)
    for k in range(2):
        D.plug(g, (-165, 562, 874 + 17 * k), (0, 1, 0), (-1, 0, 0), 15, 14, 22, CASE, 0)
    return D.has(g, 'plug', 'sticker', 'molding', 'bolt', 'holes')


def flap(shaft, tips, name, lever=None):
    """A plate that turns on a shaft along the car's x: `tips` are its ends as (z, y) in its rest pose, with foam lips. `lever`: an arm outside, on the left."""
    g = Geo()
    z, y = SHAFTS[name]
    revolve(g, BLACK, [(0, -X - 6), (4, -X - 6), (4, X + 14), (0, X + 14)], toward((0, y, z), (1, 0, 0)), 16)
    for tz, ty in tips:
        slab(g, BLACK, strip([(z, y), (tz, ty)], 2.4), 2 * X - 1.4, side(X - 0.7), bevel=0.5)
        way = V((tz - z, ty - y)).normalized()
        a, b = V((tz, ty)) - way * 7, V((tz, ty))
        slab(g, FOAM, strip([(a.x, a.y), (b.x, b.y)], 5), 2 * X - 1, side(X - 0.5), bevel=0.6)
        # The lip runs along both sides too, up to the case.
        for x in (X - 0.1, -X + 1.7):
            slab(g, FOAM, strip([(z + way.x * 2, y + way.y * 2), (b.x, b.y)], 4), 1.6, side(x), bevel=0.2)
        for x in (-100, -50, 0, 50, 100):
            slab(g, BLACK, strip([(z + way.x * 3, y + way.y * 3), (tz - way.x * 9, ty - way.y * 9)], 5.4), 1.6, side(x + 0.8), bevel=0.3)
    if lever:
        slab(g, CASE, [*[(z + 7 * math.cos(t), y + 7 * math.sin(t)) for t in (2 * math.pi * k / 18 for k in range(18))]], 5, side(X + 13), bevel=0.6)
        lz, ly = lever
        slab(g, CASE, strip([(z, y), (z + lz, y + ly)], 7), 4, side(X + 12.5), bevel=0.6)
        lathe(g, CASE, [(3, 0), (3, 2.4), (2.4, 3)], toward((X + 12.4, y + ly, z + lz), (1, 0, 0)), 14)
    return D.has(g, 'molding', 'ribs', 'holes', 'bosses')


# ---------------------------------------------------------------- Servo motors


def wheel_outline(radius, teeth, module, phase=0.0, start=0.0, end=360.0, back=None):
    """A gear's outline around (0, 0), or a sector with teeth from `start` to `end` degrees and a rounded back of radius `back`."""
    pitch = 360 / teeth
    points = []
    k = 0
    while start + k * pitch < end - 1e-6:
        middle = start + (k + 0.5) * pitch + phase
        for r, a in ((radius - 1.25 * module, -0.40), (radius + module, -0.15), (radius + module, 0.15), (radius - 1.25 * module, 0.40)):
            t = math.radians(middle + a * pitch)
            points.append((r * math.cos(t), r * math.sin(t)))
        k += 1
    if back:
        points += [(back * math.cos(math.radians(t)), back * math.sin(math.radians(t))) for t in range(int(end + phase) + 40, int(start + phase) + 330, 20)]
    return points


def gear(g, at, x, thick, outline, hub=8, spokes=(), hole=None):
    """A white plastic gear, seen from the car's left at (z, y): with a hub, and raised lines on it."""
    place = toward((x, at[1], at[0]), (-1, 0, 0), (0, 0, 1))
    slab(g, CASE, outline, thick, place, [hole] if hole else (), 0.3)
    front = toward((x, at[1], at[0]), (1, 0, 0), (0, 0, -1))
    revolve(g, CASE, [(2.6, -thick), (hub, -thick), (hub, 3), (hub - 1, 3.6), (2.6, 3.6)], front, 24)
    lathe(g, 'steel-zinc-plated', [(2.6, 0), (2.6, 3.8), (1, 4)], front, 14)
    for r, a, b in spokes:
        revolve(g, CASE, [(r - 0.7, -0.2), (r + 0.7, -0.2), (r + 0.5, 1.1), (r - 0.5, 1.1)], front, 40, 180 - b, 180 - a)
    return D.has(g, 'molding', 'teeth', 'machined', 'holes', 'ribs')


def servo(at, x, out, turned=0.0, metal=False):
    """
    A servo motor's black box, 75 by 66 by 27: a round part around the shaft, a hump for the motor, a socket, three or four ears with screws.
    `at`: its shaft as (z, y). `x`: the face with the shaft. `out`: +1 when it lies to the car's left of that face.
    """
    g = Geo()
    # x up the box, away from the socket.
    place = toward((x, at[1], at[0]), (out, 0, 0), (0, math.cos(turned), math.sin(turned)))
    outline = fillet([(-42, -31), (6, -33), (28, -22), (33, 0), (26, 22), (6, 32), (-42, 30)], 7)
    D.body(g, BLACK, place, outline, 0, 20, 2, draft=1)
    D.seam_line(g, BLACK, place, outline, 9)
    D.body(g, BLACK, place, fillet([(-40, -26), (-14, -26), (-14, 22), (-40, 22)], 4), 19, 27, 2.5, draft=2)
    lathe(g, BLACK, [(24, 19.5), (23, 21), (11, 21), (10, 22.5), (6, 22.5), (6, 20)], place, 36)
    lathe(g, 'copper', [(5.6, 20), (5.6, 22.8), (4, 22.8), (4, 20)], place, 20)
    socket = place @ Matrix.Translation((-30, 30, 10))
    slab(g, BLACK, rect(-10, 10, -6.5, 6.5, 2), 13, socket @ Matrix.Rotation(-math.pi / 2, 4, 'X'), [rect(-8.4, 8.4, -5, 5, 1)], 0.4)
    ears = [(-49, -24, 4), (-49, 22, 4), (24, -28, 3), (30, 24, 3)]
    for ex, ey, r in ears:
        D.boss(g, BLACK, place, ex, ey, 9, 4.6, 10.5, gussets=0)
        slab(g, BLACK, strip([(ex, ey), (ex * 0.72, ey * 0.72)], 9), 6, place, bevel=0.6)
        lathe(g, 'steel-zinc-plated', [(4.4, 9), (4.4, 10.4), (3, 11.6)], place @ Matrix.Translation((ex, ey, 0)), 16)
    if metal:
        plate = fillet([(-44, -36), (30, -36), (42, -20), (42, 30), (12, 40), (-44, 34)], 8)
        slab(g, 'steel-galvanized', plate, 1.4, place @ Matrix.Translation((0, 0, -2.6)), [circle(0, 0, 9, 20), circle(34, 22, 3, 12), circle(-37, -29, 3, 12)], 0.2)
    D.raised(g, BLACK, place @ Matrix.Translation((-26, -2, 27)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), 'DAMPER 12V', 4.4, 0.5)
    return D.has(g, 'molding', 'plug', 'letters', 'bosses')


# Two gears each: the servo's own, and the one that it turns. (z, y) of the shafts, tooth module, and teeth.
MODULE = 2.0
TEMP = {'at': (900, 823), 'teeth': 60, 'pinion': 15}
MODE = {'at': (1066, 842), 'cam': (1022, 846)}


def between(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


# ---------------------------------------------------------------- Fan and filter


def spiral():
    """The fan's case, seen from above, from the outlet's inner wall around the wheel to its outer wall: (x, z)."""
    line = [(-212, 1047), (-262, 1046)]
    for k in range(37):
        s = k / 36
        turn = math.radians(50 - 320 * s)
        r = 86 + 31 * s
        line.append((FAN['x'] + r * math.cos(turn), FAN['z'] + r * math.sin(turn)))
    return [*line, (-290, 1090), (-212, 1090)]


def blower_case():
    """Fan case below, the filter's frame in the middle, and the round intake on top with its two openings: fresh air in front, the cabin's behind."""
    g = Geo()
    line = [(x, -z) for x, z in spiral()]
    low, high = FAN['low'], FAN['high']
    slab(g, CASE, strip(line, T), high - low, plan(low), bevel=0.3)
    # Floor and roof of the fan's room follow the same line, a bit wider.
    middle = V((FAN['x'], -FAN['z']))
    grow = [(p[0] + (p[0] - middle.x) * 0.028, p[1] + (p[1] - middle.y) * 0.028) for p in line[2:-2]]
    lid = [(-212, -1044), (-264, -1044), *grow[1:], (-290, -1093), (-212, -1093)]
    slab(g, CASE, lid, T, plan(low - T), [circle(middle.x, middle.y, 80, 48)], 0.4)
    slab(g, CASE, lid, T, plan(high), [circle(middle.x, middle.y, 58, 48)], 0.4)
    revolve(g, CASE, [(58, 0), (60.5, 0), (61, -3), (63, -5), (62, -6), (60, -4.4), (58, -1)], toward((middle.x, high, FAN['z']), (0, 1, 0)), 48)
    # From the fan's outlet to the box's opening, which is twice as high.
    ring = lambda x, z0, z1, y0, y1, by=0.0: [V((x, y, z)) for z, y in ((z0 - by, y0 - by), (z1 + by, y0 - by), (z1 + by, y1 + by), (z0 - by, y1 + by))]
    a, b = (-213, 1048.3, 1088.7, low, high), (-158, 1060, 1088, 547, 746)
    steps = [tuple(p + (q - p) * (0 if t == 0 else t) for p, q in zip(a, b)) for t in (0, 0.25, 0.5, 0.75, 1)]
    inside, outside = [ring(*s) for s in steps], [ring(*s, T) for s in steps]
    loft(g, CASE, [*outside, *reversed(inside), outside[0]], (False, False))
    slab(g, CASE, rect(1050, 1096, 536, 757, 8), 3.5, side(-X - T - 0.2), [rect(1060, 1088, 547, 746, 4)], 0.5)
    # The filter's frame: four walls, open at the rear for the filter, and a rim that it lies on.
    f = FILTER
    x0, x1, z0, z1 = f['x'] - 112, f['x'] + 112, 874, 1084
    y0, y1 = f['y'] - f['high'] / 2, f['y'] + f['high'] / 2
    walls = lambda low, high, rear: [slab(g, CASE, strip([(x0, -z0), (x0, -z1), (x1, -z1), (x1, -z0)], T), high - low, plan(low), bevel=0.3)] + ([slab(g, CASE, strip([(x0, -z0), (x1, -z0)], T), high - low, plan(low), bevel=0.3)] if rear else [])
    walls(high + T - 0.5, y0 - 1, True)
    walls(y0 - 1.5, y1 + 1.5, False)
    walls(y1 + 1, 806, True)
    slab(g, CASE, rect(x0 - 1, x1 + 1, -z1 - 1, -z0 + 1, 2), T, plan(high - 0.2), [circle(middle.x, middle.y, 62, 48)], 0.3)
    for y in (y0 - 3.2, y1 + 0.8):
        slab(g, CASE, rect(x0, x1, -z1, -z0, 1), 2.4, plan(y), [rect(x0 + 9, x1 - 9, -z1 + 14, -z0 - 7, 3)], 0.3)
    # The intake: two half-round ends, the strip between the openings, and lips.
    c, r = DRUM, DRUM['r'] + 3
    arc = lambda a, b, r_=r: [(c['z'] + r_ * math.cos(math.radians(t)), c['y'] + r_ * math.sin(math.radians(t))) for t in range(a, b + 1, 5)]
    ends = [*arc(0, 170, r + T / 2), (z0 - 1, 816), (z0 - 1, 804), (z1 + 0.6, 804)]
    for x in (x1 + T / 2, x0 + T / 2):
        slab(g, CASE, ends, T, side(x), [circle(c['z'], c['y'] + 4, 4.6, 14)], 0.4)
    slab(g, CASE, strip(arc(75, 105)), x1 - x0, side(x1), bevel=0.3)
    slab(g, CASE, strip([(z0, 804), (z0, 812), *arc(170, 175)[::-1]]), x1 - x0, side(x1), bevel=0.3)
    # Fresh air: a short square neck to the firewall, with a foam seal.
    top, low_ = 893.5, 811
    slab(g, CASE, strip([(1005, top - 3), (1012, top), (1102, top)]), x1 - x0, side(x1), bevel=0.3)
    slab(g, CASE, strip([(1070, low_), (1102, low_)]), x1 - x0, side(x1), bevel=0.3)
    for x in (x1 + T / 2, x0 + T / 2):
        slab(g, CASE, [(1040, low_ - 1), (1102, low_ - 1), (1102, top + 1.2), (998, top + 1.2), (998, top - 8)], T, side(x), bevel=0.3)
    box(g, FOAM, x0 - 3, x1 + 3, top + 1.2, top + 10, 1090, 1105, 2)
    box(g, FOAM, x0 - 3, x1 + 3, low_ - 9, low_ - 1.2, 1090, 1105, 2)
    for x in (x0 - 9, x1 + 1.4):
        box(g, FOAM, x, x + 8, low_ - 9, top + 10, 1090, 1105, 2)
    # The cabin's air comes in between ribs.
    for t in range(118, 170, 13):
        p, q = [(c['z'] + s * math.cos(math.radians(t)), c['y'] + s * math.sin(math.radians(t))) for s in (r - 0.5, r + 5)]
        slab(g, CASE, strip([p, q], 2), x1 - x0, side(x1), bevel=0.3)
    for x in (x0 + 45, f['x'], x1 - 45):
        slab(g, CASE, strip(arc(105, 175, r + 2.5), 5), 2, side(x + 1), bevel=0.3)
    # Ribs outside, screw posts, clips, letters.
    for x in (x0 + 26, x0 + 72, x1 - 72, x1 - 26):
        box(g, CASE, x - 0.9, x + 0.9, 682, y0 - 6, z0 - 7, z0 - 1, 0.4)
    for y in (700, 734):
        box(g, CASE, x0, x1, y - 0.9, y + 0.9, z0 - 7, z0 - 1, 0.4)
    for x in (x0 + 4, x1 - 4):
        for y in (688, 744):
            turn_rib(g, (x, y, z0 - 1), 9, 4.6)
    for t in (120, 165, 210, 250):
        a = math.radians(-t)
        spot = V((middle.x + 108 * math.cos(a), low - 3, FAN['z'] + 108 * math.sin(a)))
        lathe(g, CASE, [(5.6, 0), (4.8, 1), (4.8, 90)], toward(spot, (0, 1, 0)), 14)
        lathe(g, 'steel-zinc-plated', [(4.2, 0), (4.2, 1.4), (3, 2.6)], toward(spot, (0, -1, 0)), 14)
    for z in (920, 980, 1040):
        D.clip(g, CASE, toward((x0 - T / 2, 798, z), (-1, 0, 0), (0, 0, 1)), wide=10, long=16)
    D.raised(g, CASE, toward((f['x'], 718, z0 - 1.2), (0, 0, -1), (-1, 0, 0)), '>PP-T20<', 7)
    # Its ears: to the box, and to the body.
    for x, y, z in ((-190, 772, 868), (x0 - 12, 720, 868)):
        slab(g, CASE, fillet([(-12, -14), (12, -14), (12, 14), (-12, 14)], 5), 5, toward((x, y, z), (0, 0, -1), (1, 0, 0)), [circle(0, 0, 3.6, 14)], 0.6)
        box(g, CASE, *((x - 30, x + 4) if x > -300 else (x + 4, x + 16)), y - 3, y + 3, z, z + 8, 0.5)
        D.bolt(g, (x, y, z - 5), (0, 0, -1), 6)
    return D.has(g, 'molding', 'ribs', 'bosses', 'clips', 'letters', 'bolt')


def drum_flap():
    """A piece of a cylinder on a shaft: it closes either the fresh air's opening or the cabin's."""
    g = Geo()
    c = DRUM
    x0, x1 = FILTER['x'] - 110.4, FILTER['x'] + 110.4
    arc = [(c['z'] + (c['r'] - 1) * math.cos(math.radians(t)), c['y'] + 4 + (c['r'] - 5) * math.sin(math.radians(t))) for t in range(102, 180, 5)]
    slab(g, BLACK, strip(arc, 2.2), x1 - x0, side(x1), bevel=0.3)
    for x in (x1, x0 + 2.2):
        slab(g, BLACK, [(c['z'] + 6, c['y']), *arc, (c['z'] - 6, c['y'] - 4)][::1], 2.2, side(x), bevel=0.3)
    for t in (arc[0], arc[-1]):
        slab(g, FOAM, strip([(t[0] - 2.5, t[1]), (t[0] + 2.5, t[1])], 5), x1 - x0, side(x1), bevel=0.8)
    revolve(g, BLACK, [(0, x0 - 12), (4, x0 - 12), (4, x1 + 5), (0, x1 + 5)], toward((0, c['y'] + 4, c['z']), (1, 0, 0)), 16)
    # The arm that the servo's lever pushes, on the right.
    for by in (-4.2, 4.2):
        t = math.radians(INTAKE['rest'])
        a, b = V((math.cos(t), math.sin(t))), V((-math.sin(t), math.cos(t)))
        f = V((c['z'], c['y'] + 4))
        slab(g, CASE, strip([f + b * by + a * (6 if by > 0 else 4), f + b * by + a * 74], 2.2), 4, side(x0 - 8), bevel=0.4)
        if by > 0:
            for d in (4, 74):
                slab(g, CASE, strip([f + a * d - b * 5, f + a * d + b * 5], 3 if d > 10 else 5), 4, side(x0 - 8), bevel=0.4)
    return D.has(g, 'molding', 'ribs', 'holes', 'bosses')


# The intake's servo: its lever's pin runs in the slot of the flap's arm. `servo` and `flap` are the shafts as (z, y), `rest` the arm's angle.
INTAKE = {'servo': (930, 776), 'flap': (DRUM['z'], DRUM['y'] + 4), 'lever': 54.0, 'half': 63.4}
_far = math.dist(INTAKE['servo'], INTAKE['flap'])
_line = math.degrees(math.atan2(INTAKE['flap'][1] - INTAKE['servo'][1], INTAKE['flap'][0] - INTAKE['servo'][0]))


def intake_arm(turned):
    """How far the flap has turned when the servo's lever has turned by that much, in degrees."""
    def angle(lever):
        t = math.radians(_line + lever)
        z, y = INTAKE['servo'][0] + INTAKE['lever'] * math.cos(t) - INTAKE['flap'][0], INTAKE['servo'][1] + INTAKE['lever'] * math.sin(t) - INTAKE['flap'][1]
        return math.degrees(math.atan2(y, z)) % 360
    return angle(-INTAKE['half']) - angle(turned - INTAKE['half'])


INTAKE['rest'] = math.degrees(math.atan2(INTAKE['servo'][1] + INTAKE['lever'] * math.sin(math.radians(_line - INTAKE['half'])) - INTAKE['flap'][1], INTAKE['servo'][0] + INTAKE['lever'] * math.cos(math.radians(_line - INTAKE['half'])) - INTAKE['flap'][0]))


def fan_wheel():
    g = Geo()
    up = plan(0) @ Matrix.Translation((FAN['x'], -FAN['z'], 0))
    low = FAN['low'] + 3
    r, inner, high = WHEEL['r'], WHEEL['inner'], WHEEL['high']
    n = 43
    # A bowl that rises to the hub in its middle.
    revolve(g, 'plastic-gray', [(7, low + 44), (9, low + 44), (14, low + 40), (24, low + 22), (44, low + 9), (r, low + 3), (r, low), (44, low + 6), (22, low + 20), (12, low + 37), (7, low + 38)], up, 64)
    revolve(g, 'plastic-gray', [(r - 1.2, low + high - 14), (r + 1.6, low + high - 14), (r + 1.6, low + high), (r - 1.2, low + high)], up, 64)
    for k in range(n):
        a = 2 * math.pi * k / n
        points = []
        for t in range(6):
            s = t / 5
            rr, aa = inner + (r - inner) * s, a - 0.16 * math.sin(s * math.pi * 0.55)
            points.append((rr * math.cos(aa), rr * math.sin(aa)))
        slab(g, 'plastic-gray', strip(points, 1.2), high - 3, up @ Matrix.Translation((0, 0, low + 2)), bevel=0.2)
    for k in range(8):
        a = 2 * math.pi * k / 8
        D.rib(g, 'plastic-gray', up, (10 * math.cos(a), 10 * math.sin(a)), (26 * math.cos(a), 26 * math.sin(a)), 14, 1.4, low + 20)
    revolve(g, 'plastic-yellow', [(3.2, low + 38), (8, low + 38), (8, low + 50), (6.5, low + 52), (3.2, low + 52)], up, 24)
    lathe(g, 'copper', [(3.2, low + 50), (3.2, low + 54), (2, low + 55)], up, 14)
    return D.has(g, 'molding', 'ribs', 'holes')


def fan_motor():
    """The black plate that closes the fan's room from below: ribs, three ears, the motor's cap with its cooling duct, and the socket of its controller."""
    g = Geo()
    down = toward((FAN['x'], FAN['low'] - T, FAN['z']), (0, -1, 0), (1, 0, 0))
    revolve(g, BLACK, [(0, 2.5), (90, 2.5), (91, 1.5), (91, 0), (84, 0), (82, -2), (78, -2), (76, 0), (0, 0)], down, 64)
    revolve(g, BLACK, [(86.5, 2), (89.5, 2), (89, 11), (87, 11)], down, 64)
    for k in range(36):
        a = 2 * math.pi * k / 36
        D.rib(g, BLACK, down, (40 * math.cos(a), 40 * math.sin(a)), (87 * math.cos(a), 87 * math.sin(a)), 8, 1.4, 2)
    lathe(g, BLACK, [(37, 2), (36, 34), (33, 38), (10, 39.5), (0.1, 39.5)], down, 48)
    # The duct that blows air over the motor.
    D.body(g, BLACK, down, fillet([(-22, 8), (22, 8), (17, 96), (-17, 96)], 6), 2, 30, 6, draft=3)
    D.body(g, BLACK, down, fillet([(-15, 80), (15, 80), (15, 100), (-15, 100)], 6), 2, 40, 5, draft=3)
    D.body(g, BLACK, down, fillet([(-62, 14), (-24, 14), (-24, 66), (-62, 66)], 4), 2, 22, 3)
    slab(g, BLACK, rect(-62, -34, 20, 50, 3), 14, down @ Matrix.Translation((0, 0, 21)), [rect(-59, -37, 23, 47, 2)], 0.5)
    for k in range(3):
        box(pin := Geo(), 'copper', -50, -46, 27 + 7 * k, 28 + 7 * k, 22, 32, 0.1)
        g.put(pin, down)
    D.body(g, BLACK, down, fillet([(26, 14), (60, 14), (60, 70), (26, 70)], 5), 2, 13, 2)
    for x, y in ((-48, 10), (-48, 72), (52, 76), (30, -20)):
        lathe(g, 'steel-zinc-plated', [(4.5, 0), (4.5, 1.4), (3, 2.6)], down @ Matrix.Translation((x, y, 9 if y < 0 else 13 if x > 0 else 4)), 16)
    for a in (-90, 30, 150):
        t = math.radians(a)
        c, s = math.cos(t), math.sin(t)
        slab(g, BLACK, [(88 * c - 14 * s, 88 * s + 14 * c), (100 * c - 8 * s, 100 * s + 8 * c), (104 * c, 104 * s), (100 * c + 8 * s, 100 * s - 8 * c), (88 * c + 14 * s, 88 * s - 14 * c)], 3.5, down, bevel=0.5)
        D.boss(g, BLACK, down, 96 * c, 96 * s, 9, 4.8, 10, z=2)
    D.raised(g, BLACK, down @ Matrix.Translation((0, -14, 39.6)), '12V', 7, 0.5)
    return D.has(g, 'molding', 'plug', 'letters', 'bosses', 'ribs')


def cabin_filter():
    """Folded paper in a frame of felt, as Mann's FP 1919 has it: gray with charcoal."""
    g = Geo()
    f = FILTER
    x0, x1 = f['x'] - f['wide'] / 2, f['x'] + f['wide'] / 2
    y0, y1, z0, z1 = f['y'] - f['high'] / 2, f['y'] + f['high'] / 2, f['z'] - f['long'] / 2, f['z'] + f['long'] / 2
    n = 62
    line = [(x0 + 2 + (x1 - x0 - 4) * k / n, y1 - 2 if k % 2 else y0 + 2) for k in range(n + 1)]
    verts = [V((x, y, z)) for x, y in line for z in (z0 + 2, z1 - 2)]
    faces = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]
    g.add(verts, faces, 'paper-filter', sharp=10)
    for x in (x0, x1 - 2.4):
        box(g, 'fabric-gray', x, x + 2.4, y0, y1, z0, z1, 0.5)
    for z in (z0, z1 - 2.4):
        box(g, 'fabric-gray', x0, x1, y0, y1, z, z + 2.4, 0.5)
    # The arrow that says which way the air goes: down.
    arrow = [(-2, 9), (2, 9), (2, -1), (6, -1), (0, -9), (-6, -1), (-2, -1)]
    slab(g, 'plastic-black', arrow, 0.2, toward((f['x'] + 70, f['y'], z0 - 0.1), (0, 0, -1), (-1, 0, 0)), bevel=0.02)
    return D.has(g, 'molding', 'ribs', 'holes', 'clips', 'letters')


def filter_lid():
    """The lid at the rear of the filter's frame, with a tongue on its left and a snap hook on its right."""
    g = Geo()
    f = FILTER
    place = toward((f['x'], f['y'], 875), (0, 0, -1), (-1, 0, 0))
    outline = rect(-111, 111, -18, 18, 3)
    slab(g, CASE, outline, 3, place, bevel=0.8)
    slab(g, CASE, rect(-109, 109, -13.4, 13.4, 2), 5, place @ Matrix.Translation((0, 0, -2.4)), [rect(-107, 107, -11.4, 11.4, 1)], 0.3)
    slab(g, CASE, rect(-104, 104, -13, 13, 4), 3, place @ Matrix.Translation((0, 0, 2.6)), [rect(-102, 102, -11, 11, 3)], 0.4)
    D.ribs(g, CASE, place, -100, 100, -11, 11, 2.6, 7, 0, 2.8)
    # In `place`, x points to the car's right.
    box(hook := Geo(), CASE, 110, 121, -9, 9, 0, 3, 0.6)
    box(hook, CASE, 117, 120, -9, 9, -10, 3, 0.6)
    box(hook, CASE, 119, 126, -7, 7, 1, 3.2, 0.6)
    for y in (-10, 10):
        box(hook, CASE, -120, -110, y - 4, y + 4, 0, 2.6, 0.5)
    g.put(hook, place)
    D.raised(g, CASE, place @ Matrix.Translation((0, 0, 3)) @ Matrix.Translation((-62, 0, 0)), 'FILTER', 6)
    return D.has(g, 'molding', 'ribs', 'clips', 'letters')


# ---------------------------------------------------------------- Electrics


def computer():
    """The climate computer on the box's lower left: a black case with a wide white socket and a ribbed ear."""
    g = Geo()
    place = toward((X + T + 5, 592, 973), (1, 0, 0), (0, 1, 0))
    outline = rect(-58, 42, -52, 52, 4)
    D.body(g, BLACK, place, outline, 0, 26, 2.5)
    D.seam_line(g, BLACK, place, outline, 12)
    box(face := Geo(), CASE, -62, -57, -46, 46, 5, 21, 0.8)
    for k in range(3):
        box(face, 'paint-black', -62.3, -61.8, -42 + 30 * k, -16 + 30 * k, 8, 18, 0.1)
    for k in (-34, 34):
        box(face, BLACK, -52, -36, k - 7, k + 7, 25, 27.5, 0.8)
    g.put(face, place)
    slab(g, BLACK, fillet([(6, 50), (30, 50), (28, 76), (8, 76)], 5), 5, place, [circle(18, 68, 3.4, 14)], 0.6)
    D.ribs(g, BLACK, place, 8, 28, 52, 62, 9, 3, 0, 4)
    D.bolt(g, place @ V((18, 68, 5)), (1, 0, 0), 5)
    D.label(g, place @ Matrix.Translation((18, -14, 26.1)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), 'computer-climate')
    return D.has(g, 'molding', 'plug', 'sticker', 'bolt')


def harness():
    """The box's own wires: from the computer to the servo motors, the evaporator's sensor, and the fan."""
    g = Geo()
    trunk = P((173, 511, 973), (177, 509, 990), (188, 512, 1034), (196, 560, 1068), (198, 640, 1080), (200, 720, 1090), (204, 776, 1080), (206, 790, 1030))
    D.taped(g, trunk, 9)
    for line in (P((206, 790, 1030), (206, 786, 1000), (205, 772, 960), (202, 768, 930), (196, 774, 908)), P((206, 790, 1030), (206, 800, 1052), (203, 800, 1074))):
        D.taped(g, line, 6)
    front = P((196, 560, 1068), (190, 520, 1062), (152, 499, 1046), (60, 497.5, 1042), (-60, 497.5, 1042), (-160, 497, 1040), (-196, 540, 1020), (-215, 556, 1000), (-250, 545, 985))
    D.taped(g, front, 8)
    D.plug(g, (173, 529, 973), (0, -1, 0), (1, 0, 0), 24, 14, 20, CASE, 0)
    for at, way in ((front[1], (0.6, 0.5, 0.4)), (trunk[2], (0, 1, 0.2)), (front[5], (1, 0, 0.1))):
        D.tie(g, at, way, 9)
    return D.has(g, 'tape', 'plug')


def cold_sensor():
    """A small sensor clipped into the evaporator's fins, with a thin wire."""
    g = Geo()
    x, y, z = 40, 640, 1012
    box(g, CASE, x - 14, x + 14, y - 5, y + 5, z - 6, z - 1, 1)
    for s in (-9, 9):
        lathe(g, CASE, [(1.6, 0), (1.2, 7)], toward((x + s, y, z - 2), (0, 0, 1)), 10)
    lathe(g, 'copper', [(2.4, 0), (2.4, 12), (1, 14)], toward((x, y, z - 3), (0, 0, 1)), 12)
    D.wires(g, P((x + 14, y, z - 4), (90, 645, 1004), (130, 650, 1000), (149, 652, 1000)), 2, 1.8)
    return D.has(g, 'plug', 'sticker', 'molding', 'bosses', 'letters')


def drain_hose():
    """The evaporator's water runs over the tunnel to the passenger's side, and out through the floor."""
    g = Geo()
    points = P((-70, 500, 1012), (-72, 488, 1011), (-79, 479, 1010), (-92, 476, 1008), (-150, 480, 1004), (-216, 488, 1003), (-240, 468, 1003), (-245, 410, 1003), (-245, 340, 1003), (-245, 268, 1003))
    return D.hose(g, points, 17, 1.4, clamps=None, sides=(True, False))


def drain_grommet():
    g = revolve(Geo(), RUB, [(8.4, -6), (13, -6), (13, -2.5), (17, -2.5), (17, 2.5), (8.4, 2.5)], toward((-245, 294, 1003), (0, 1, 0)), 28)
    return g


# Each servo through its whole way, for `make.sh climate-cabin --cycles`.
CYCLES = {
    'temperature': [{'temperature-servo-gear-turn': 22.5 * k / 8} for k in range(9)],
    'mode': [{'mode-servo-gear-turn': 156 * k / 12} for k in range(13)],
    'intake': [{'intake-servo-lever-turn': 126 * k / 9} for k in range(10)],
}
MEANT = [
    ('evaporator', 'heater-box$'), ('evaporator', 'expansion-valve'), ('evaporator', 'evaporator-sensor'), ('heater-core', 'heater-box$'), ('heater-core', 'heater-core-grommet'), ('electric-heater', 'heater-box$'),
    ('look-temperature-flap', 'heater-box$'), ('look-face-flap', 'heater-box$'), ('look-foot-flap', 'heater-box$'), ('look-windshield-flap', 'heater-box$'), ('look-intake-flap', 'blower-case'), ('look-temperature-flap', 'electric-heater'),
    ('temperature-servo', 'look-temperature-servo-gear'), ('mode-servo', 'look-mode-servo-gear'), ('intake-servo', 'look-intake-servo-lever'), ('intake-servo', 'blower-case'), ('mode-servo', 'heater-box$'), ('temperature-servo', 'heater-box$'),
    ('look-mode-cam', 'heater-box$'), ('look-temperature-flap', 'look-temperature-servo-gear'), ('blower-motor$', 'blower-case'), ('look-blower-wheel', 'blower-motor$'), ('cabin-filter-lid', 'blower-case'), ('cabin-filter$', 'blower-case'),
    ('climate-computer', 'heater-box$'), ('climate-harness', 'climate-computer'), ('climate-harness', 'heater-box$'), ('heater-box-drain-hose', 'heater-box$'), ('heater-box-drain-grommet', 'heater-box-drain-hose'), ('blower-case', 'heater-box$'), ('evaporator-sensor', 'heater-box$'),
    ('blower-motor-screw', 'blower-motor$'), ('blower-motor-screw', 'blower-case'), ('intake-flap', 'intake-servo-lever'),
]


def build():
    begin((0, 0, 0))
    root = 'climate-cabin'
    node(root)
    part('heater-box', root, (0, 700, 980), heater_case(), out=[0, 0, 0])
    part('evaporator', root, (0, 634, 1034), evaporator(), out=[0, -0.42, 0.02])
    part('evaporator-sensor', root, (40, 640, 1010), cold_sensor(), out=[0, -0.42, -0.08])
    part('expansion-valve', root, (-126, 792, 1129), expansion_valve(), out=[0, 0, 0.12])
    part('heater-core', root, (0, 659, 908), heater_core(), out=[0.42, 0, 0])
    part('heater-core-grommet', root, (150, 743, 1118), grommet(), out=[0, 0, 0.1])
    part('electric-heater', root, (0, 762, 898), warmer(), out=[-0.02, 0, -0.26])
    way = [0.12, 0.2, -0.04]
    flaps = {'temperature-flap': ('temperature', [(945, 697)], None), 'face-flap': ('face', [(936, 823.2)], (10, -16)), 'foot-flap': ('foot', [(872.5, 779)], (-12, 14)), 'windshield-flap': ('defrost', [(1080, 888.6)], (5, -9))}
    for name, (shaft, tips, lever) in flaps.items():
        z, y = SHAFTS[shaft]
        geo = flap(shaft, tips, shaft, lever)
        if name == 'temperature-flap':
            gear(geo, (z, y), X + 12.5, 7, wheel_outline(MODULE * TEMP['pinion'] / 2, TEMP['pinion'], MODULE, between((z, y), TEMP['at']) - 12))
        part(name, root, (0, y, z), geo, moves=True, out=[0, 0.24 + 0.02 * len(name), 0])

    # Temperature: a big sector on the servo turns the small gear on the flap's shaft.
    a = between(TEMP['at'], SHAFTS['temperature'])
    pitch = 360 / TEMP['teeth']
    sector = wheel_outline(MODULE * TEMP['teeth'] / 2, TEMP['teeth'], MODULE, 0, a - 5.5 * pitch, a + 9.5 * pitch, 17)
    geo = gear(Geo(), TEMP['at'], X + 12.5, 6, sector, 9, [(24, a - 20, a + 45), (36, a - 26, a + 50), (48, a - 28, a + 52)], circle(28 * math.cos(math.radians(a + 20)), 28 * math.sin(math.radians(a + 20)), 5, 16))
    part('temperature-servo-gear', root, (X + 10, TEMP['at'][1], TEMP['at'][0]), geo, moves=True, out=[0.14, 0, 0])
    part('temperature-servo', root, (X + 20, TEMP['at'][1], TEMP['at'][0]), servo(TEMP['at'], X + 17, 1, 2.6), out=[0.24, 0, 0])
    # Vents: a round gear on the servo, and a wheel with grooves on the box that moves the three flaps' arms.
    a = between(MODE['at'], MODE['cam'])
    far = math.dist(MODE['at'], MODE['cam'])
    m = far * 2 / 46
    n1, n2 = 20, 26
    geo = gear(Geo(), MODE['at'], X + 12.5, 7, wheel_outline(m * n1 / 2, n1, m, 0, a - 180 / n1, a - 180 / n1 + 360), 7, [(m * n1 / 2 - 5, 0, 359)])
    part('mode-servo-gear', root, (X + 10, MODE['at'][1], MODE['at'][0]), geo, moves=True, out=[0.14, 0, 0.03])
    part('mode-servo', root, (X + 20, MODE['at'][1], MODE['at'][0]), servo(MODE['at'], X + 17, 1, 0.12, True), out=[0.24, 0, 0.03])
    geo = gear(Geo(), MODE['cam'], X + 10.5, 5, wheel_outline(m * n2 / 2, n2, m, 180 / n2, a + 180 - 180 / n2, a + 180 - 180 / n2 + 360), 6, [(m * n2 / 2 - 6, 20, 150), (m * n2 / 2 - 13, 150, 330)])
    part('mode-cam', root, (X + 8, MODE['cam'][1], MODE['cam'][0]), geo, moves=True, out=[0.1, 0, 0.03])

    part('blower-case', root, (FAN['x'], 740, FAN['z']), blower_case(), out=[-0.34, 0, 0])
    part('intake-flap', root, (FILTER['x'], DRUM['y'] + 4, DRUM['z']), drum_flap(), moves=True, out=[-0.34, 0.2, 0])
    part('blower-motor', root, (FAN['x'], FAN['low'] - 4, FAN['z']), fan_motor(), out=[-0.34, -0.24, 0])
    part('blower-wheel', 'blower-motor', (FAN['x'], FAN['low'], FAN['z']), fan_wheel(), moves=True, out=[0, 0.1, 0])
    screws = mount_screws(root)
    part('cabin-filter', root, (FILTER['x'], FILTER['y'], FILTER['z']), cabin_filter(), out=[-0.34, 0, -0.26])
    part('cabin-filter-lid', root, (FILTER['x'], FILTER['y'], 873), filter_lid(), out=[-0.34, 0, -0.36])
    # Fresh or recirculated: a lever pushes the round flap's arm.
    at = INTAKE['servo']
    geo = Geo()
    t = math.radians(_line - INTAKE['half'])
    pin = (at[0] + INTAKE['lever'] * math.cos(t), at[1] + INTAKE['lever'] * math.sin(t))
    slab(geo, CASE, strip([at, pin], 10), 4, side(-456), bevel=0.8)
    for q, r in ((at, 9), (pin, 5.5)):
        lathe(geo, CASE, [(r, 0), (r, 5), (r - 1, 6)], toward((-460.5, q[1], q[0]), (1, 0, 0)), 22)
    lathe(geo, CASE, [(3, 0), (3, 11), (2.4, 12)], toward((-458, pin[1], pin[0]), (1, 0, 0)), 14)
    part('intake-servo-lever', root, (-457, at[1], at[0]), D.has(geo, 'molding', 'holes', 'ribs'), moves=True, out=[-0.42, 0, 0])
    part('intake-servo', root, (-466, at[1], at[0]), servo(at, -464, -1, math.pi - 0.2), out=[-0.52, 0, 0])

    part('climate-computer', root, (170, 592, 973), computer(), out=[0.3, -0.05, 0])
    part('climate-harness', root, (200, 640, 1078), harness(), out=[0.34, -0.12, 0.05])
    part('heater-box-drain-hose', root, (-214, 480, 1006), drain_hose(), out=[0, -0.12, 0.06])
    part('heater-box-drain-grommet', root, (-245, 294, 1003), drain_grommet(), out=[0, -0.2, 0.06])


def mount_screws(root):
    """Three screws hold the fan's motor, from below."""
    on = bay.mount('mount-blower-motor-screw', root, (FAN['x'], FAN['low'] - 14, FAN['z']), (0, -1, 0))
    for k, a in enumerate((-90, 30, 150), 1):
        t = math.radians(a)
        down = toward((FAN['x'], FAN['low'] - T, FAN['z']), (0, -1, 0), (1, 0, 0))
        spot = down @ V((96 * math.cos(t), 96 * math.sin(t), 11.2))
        geo = Geo()
        lathe(geo, 'steel-zinc-plated', [(4.8, 0), (4.8, 1.5), (3.4, 3), (0.2, 3.2)], toward(spot, (0, -1, 0)), 18)
        lathe(geo, 'steel-zinc-plated', [(2.4, 0.2), (2.4, 14), (0.6, 17)], toward(spot, (0, 1, 0)), 12)
        slab(geo, 'paint-black', [(-2.6, -0.5), (-0.5, -0.5), (-0.5, -2.6), (0.5, -2.6), (0.5, -0.5), (2.6, -0.5), (2.6, 0.5), (0.5, 0.5), (0.5, 2.6), (-0.5, 2.6), (-0.5, 0.5), (-2.6, 0.5)], 0.1, toward(spot + V((0, -3.2, 0)), (0, -1, 0)), bevel=0.01)
        part(f'blower-motor-screw-{k}', on, spot, D.has(geo, 'shape'), moves=True)


if __name__ == '__main__':
    with bay.in_car():
        build()
    finish(os.path.join(HERE, 'climate-cabin.glb'))
