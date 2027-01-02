"""
What the climate system has under the hood of a Prius Plus (ZVW40): electric compressor with its orange cable, condenser with receiver,
refrigerant lines, pressure sensor, service ports, and the heater's hoses with the cold area version's steel pipes.

    blender/make.sh climate-bay

All in the car's millimeters: x to its left, y up from the ground, z to the front. ROUTES has every line, and how sure its way is.
There is no pump for the heater: the engine's own electric pump pushes the coolant through it. The catalog lists none.
"""
import json
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
import bay  # noqa: E402
import details as D  # noqa: E402
from bay import clamps, neck, part, rod, toward, vessel  # noqa: E402
from kit import Geo, begin, box, cast, circle, fillet, finish, lathe, node, rect, revolve, size, slab  # noqa: E402

V = Vector
ALU, CAST, RUB, BLACK, STEEL, FINS = 'aluminum-machined', 'aluminum-cast', 'rubber', 'plastic-black', 'steel-galvanized', 'aluminum-fins'
P = lambda *points: [V(p) for p in points]

# ---------------------------------------------------------------- Sizes

COMP = size({'long': 222.4, 'high': 132}, 'published', 'Denso DCP51011, for our number')
AXIS = size((-261, 316, 1782), 'measured', 'x and z in a photo from below, ± 15. Its height is a guess, ± 30: below the water pump, above the oil pan\'s lowest line')
CORE = size({'wide': 675, 'high': 292, 'deep': 20}, 'published', 'Nissens 940361. Others say 655 to 682 by 274 to 293')
COND = size((0, 386, 2056), 'guessed', 'below the inverter\'s radiator and in front of the engine\'s, as the drawing has it, ± 25')
BORES = size({'in': 15.5, 'out': 10.2}, 'published', 'three makers of condensers')
RECEIVER = size({'x': 388, 'r': 18, 'low': 226, 'high': 648}, 'measured', 'from two photos of used ones, by the core\'s width, ± 8')
SUCTION, LIQUID = size(16, 'guessed', 'pipe with a 18.2 mm seal'), size(8, 'guessed', 'pipe with a 10.3 mm seal')
HEATER = size(19, 'guessed', 'pipes for a clamp of 25 mm: 17 inside, by Valeo')


# ---------------------------------------------------------------- Lines

IN, OUT = V((-354, 295, COND[2])), V((-354, 247, COND[2]))
LOW = V((-352, 344, 1826))  # discharge, on the end with the label
HIGH = V((-168, 346, 1826))  # suction, on the end with the high voltage plug
# Where both lines pass beside the coolant tank: ten places that two photos of this car share, 5 to 9 mm apart (blender/our-bay.mjs).
JOINT = V((-493, 820, 1613))
VALVE = V((-126, 792, 1138))  # the expansion valve's face, at the firewall
BLOCK = V((-488, 811, 1478))
AHEAD = V((-0.5, 0, 0.866))  # the block lies askew: its port is farther to the right than its sensor
SENSOR, PORT = BLOCK - AHEAD * 17, BLOCK + AHEAD * 20
GROMMET = V((150, 743, 1112))
_up = V((0, 0.957, -0.287))
# The tops of the exhaust gas cooler's two pipes, front and rear: assemblies/intake.
EGR = [V((131.5, 750.4, 1406.5)) + _up * 60, V((126.7, 718.8, 1301.2)) + _up * 60]
HEAD = V((62, 690, 1430))
WARMER_IN, WARMER_OUT = V((90, 262, 842)), V((75, 324, 860))

ROUTES = {
    # name: (way, how thick, wall, material, what we know of it)
    'heater-hose-in': (P(HEAD, HEAD + V((18, 0, 0)), (120, 672, 1428), (170, 650, 1408), (182, 646, 1345), (166, 652, 1272), (161, 664, 1206), (156, 692, 1162), (152, 716, 1144), (150, 720, 1130)), 25, 3.4, 'spring-clamp-9613842501', 'ends'),
    'heater-hose-out': (P((150, 766, 1132), (149, 768, 1150), (142, 784, 1166), (118, 796, 1170), (94, 790, 1168), (82, 772, 1166), (80, 754, 1166)), 25, 3.4, 'spring-clamp-9613842501', 'ends'),
    'heater-hose-egr-rear': (P((96, 735, 1185.5), (103, 743.4, 1195.5), (115, 766, 1214), (124, 792, 1238), (127, 803, 1260), EGR[1] + _up * 14, EGR[1] - _up * 14), 25, 3.4, 'spring-clamp-9613842501', 'ends'),
    'heater-hose-egr-front': (P(EGR[0] - _up * 14, EGR[0] + _up * 4, (130.5, 820.5, 1371), (121, 823, 1352), (107, 828, 1336), (94, 826, 1322)), 24, 3, 'spring-clamp-9613842501', 'ends'),
    'heater-hose-joint': (P((66, 816, 1268), (58, 810, 1250), (48, 804, 1214), (44, 782, 1178), (44, 754, 1166)), 25, 3.4, 'spring-clamp-9613842501', 'ends'),
    'heater-hose-warmer-in': (P((84, 518, 1150), (86, 500, 1146), (112, 456, 1110), (164, 398, 1040), (182, 330, 960), (160, 282, 902), (112, 265, 876), (93, 262.8, 858), (90.2, 262, 842), (90, 261.2, 828)), 23, 3.5, 'spring-clamp-9613842501', 'ends'),
    'heater-hose-warmer-out': (P((44, 518, 1150), (46, 500, 1146), (72, 464, 1112), (110, 404, 1040), (112, 356, 950), (88, 330, 896), (77, 326, 874), (75, 324, 846)), 24, 2.9, 'spring-clamp-9613842501', 'ends'),
}
DISCHARGE = P(LOW + V((0, 0.4, 8)), LOW + V((0, 1, 20)), (-354, 349, 1852), (-366, 354, 1862), (-394, 354, 1866), (-416, 351, 1870), (-424, 348, 1880), (-426, 346, 1890))
DISCHARGE_HOSE = P((-436, 336, 1942), (-448, 326, 1968), (-458, 306, 1998), (-460, 292, 2036), (-446, 290, 2078), (-404, 294, 2102))
SUCTION_HOSE = P((-198, 258, 1866), (-240, 240, 1862), (-310, 238, 1850), (-390, 252, 1842), (-446, 302, 1842), (-470, 390, 1840), (-476, 480, 1818), (-478, 566, 1770), (-486, 640, 1722))
SUCTION_PIPE = P(JOINT + V((0, 0, -0.8)), JOINT + V((0, 0, -14)), (-488, 819, 1580), (-470, 813, 1542), (-454, 808, 1519), (-449, 782, 1506), (-446, 740, 1493), (-434, 706, 1452), (-408, 706, 1380), (-398, 740, 1300), (-384, 776, 1232), (-350, 792, 1186), (-280, 798, 1166), (-190, 803, 1163), (-162, 804, 1162.4), (-142, 804, 1162), (-130.7, 804, 1157.3), (-126, 804, 1146), VALVE + V((0, 12, -4)))
LIQUID_LOW = P(OUT + V((0, 0, 18)), OUT + V((0, 0, 32)), (-360, 247, 2097), (-376, 247, 2096), (-398, 247, 2086), (-440, 249, 2070), (-478, 262, 2010), (-487, 330, 1936), (-485, 430, 1880), (-485, 486, 1852), (-503, 540, 1820), (-508, 632, 1730), (-521, 700, 1702), (-520, 780, 1666), (-518, 814, 1634), (-518, 824, 1598), (-517, 822, 1566), (-511, 814, 1528), BLOCK + AHEAD * 36, BLOCK + AHEAD * 22)
LIQUID_HIGH = P(BLOCK - AHEAD * 24, BLOCK - AHEAD * 40, (-456, 802, 1424), (-446, 790, 1396), (-434, 776, 1360), (-420, 770, 1300), (-398, 768, 1230), (-350, 768, 1168), (-280, 772, 1144), (-190, 776, 1140), (-146, 779, 1156), (-126, 780, 1150), VALVE + V((0, -12, -4)))
CABLE = P((-150, 386, 1772), (-128, 386, 1772), (-104, 376, 1768), (-60, 352, 1766), (0, 344, 1774), (56, 366, 1796), (86, 424, 1825), (92, 500, 1834), (118, 530, 1834), (150, 562, 1808), (157, 600, 1792), (152, 640, 1778), (138, 660, 1774), (160, 662, 1772))


# ---------------------------------------------------------------- Shapes


def drum(geo, mat, at, way, radius, length, edge=1.0, n=24):
    """A round bar, really closed at both ends, so that `vessel` and `cast` can join and cut with it."""
    return revolve(geo, mat, [(0, 0), (radius - edge, 0), (radius, edge), (radius, length - edge), (radius - edge, length), (0, length)], toward(at, way), n)


def on(matrix):
    """The way `kit.sheet` wants a place: a function of (x, y, z)."""
    return lambda x, y, z: matrix @ V((x, y, z))


def ring(geo, at, way, inner, outer):
    """A seal, by the drawing's table."""
    r, t = (inner + outer) / 4, (outer - inner) / 4
    return revolve(geo, RUB, [(r + t * math.cos(a), t * math.sin(a)) for a in (2 * math.pi * k / 10 for k in range(10))], toward(at, way), 24)


def flange(geo, at, way, side, bore, long=25, wide=13, thick=12, collar=5):
    """The block at a line's end: it carries the pipe and one M6 bolt beside it. `at` is on its sealing face, `way` points back along the pipe, `side` to the bolt."""
    place = toward(at, way, side)
    outline = [(-wide * math.cos(t), wide * math.sin(t)) for t in (math.radians(-90 + 180 * k / 10) for k in range(11))]
    outline += [(long * 0.62, wide * 0.8), (long + 5, 8.5), (long + 8.5, 5), (long + 8.5, -5), (long + 5, -8.5), (long * 0.62, -wide * 0.8)]
    slab(geo, ALU, outline, thick, place, [circle(0, 0, bore / 2, 20), circle(long, 0, 3.4, 12)], 1.0)
    revolve(geo, ALU, [(bore / 2, thick - 0.5), (bore / 2 + 3.5, thick - 0.5), (bore / 2 + 2.6, thick + collar), (bore / 2, thick + collar)], place, 20)
    revolve(geo, ALU, [(bore / 2 - 1.3, -6), (bore / 2 - 0.1, -6), (bore / 2 - 0.1, 0.4), (bore / 2 + 0.4, 0.8), (bore / 2 + 0.4, thick - 2), (bore / 2 - 1.3, thick - 2)], place, 20)
    ring(geo, at - V(way).normalized() * 3, way, bore - 0.6, bore + 3)
    D.bolt(geo, place @ V((long, 0, thick)), way, 6)
    return D.has(geo, 'bolt')


def crimp(geo, at, way, outer, long=30):
    """The aluminum sleeve pressed onto a hose's end, with its two grooves."""
    r = outer / 2 + 1.2
    rows = [(0, r - 2.5), (1.5, r), (7, r), (8.5, r - 1.3), (12, r - 1.3), (13.5, r), (17, r), (18.5, r - 1.3), (22, r - 1.3), (23.5, r), (long - 1.5, r), (long, r - 2.5)]
    revolve(geo, ALU, [(outer / 2 - 3.6, 0), *[(b, a) for a, b in rows], (outer / 2 - 3.6, long)], toward(at, way), 28)
    return D.has(geo, 'clamp')


def service_port(geo, at, up=(0, 1, 0), tall=22, r=7):
    """A valve to fill and empty it, without its cap."""
    drum(geo, 'copper', V(at) + V(up) * 4, up, 2.6, tall - 10, 0.4, 14)
    revolve(geo, ALU, [(2.5, -8), (r + 1, -8), (r + 1, 0), (r, 1), (r, tall - 8), (r - 1.4, tall - 7), (r - 1.4, tall - 5), (r, tall - 4), (r - 0.6, tall), (2.5, tall)], toward(at, up), 24)


def cap(mat, r, tall):
    """A service port's cap, with grips."""
    g = Geo()
    place = toward((0, 0, 0), (0, 1, 0))
    outline = [((r - (0.5 if k % 2 else 0)) * math.cos(2 * math.pi * k / 40), (r - (0.5 if k % 2 else 0)) * math.sin(2 * math.pi * k / 40)) for k in range(40)]
    slab(g, mat, outline, tall - 2, place, [circle(0, 0, r - 1.8, 20)], 0.5)
    lathe(g, mat, [(r - 0.6, tall - 3.5), (r - 0.4, tall - 1.5), (r - 2, tall)], place, 32)
    return D.has(g, 'ribs', 'molding', 'holes')


def compressor():
    """Denso ES27C. Scroll and outlet are on the end with the label, motor and inlet on the other, and its inverter sits on top under a lid."""
    g = Geo()
    x, y, z = AXIS
    x0, x1 = x - COMP['long'] / 2, x + COMP['long'] / 2 - 14
    lie = toward((x0, y, z), (1, 0, 0), (0, 1, 0))
    long = x1 - x0
    body = revolve(Geo(), CAST, [(0, 0), (30, 0), (43, 3), (49, 10), (50.5, 34), (55, 37), (55, 50), (51, 53), (50, 120), (49, long - 26), (44, long - 8), (32, long - 1), (0, long)], lie, 48)
    solids = [body]
    for a in (35, 105, 160, 215, 285, 335):
        t = math.radians(a)
        solids.append(drum(Geo(), CAST, (x0 + 26, y + 50 * math.cos(t), z + 50 * math.sin(t)), (1, 0, 0), 8, 34, 1.5, 14))
    # The room of its inverter, and its lid's rim.
    top = AXIS[1] - 48 + COMP['high']
    rim = fillet([(x0 + 62, z - 50), (x0 + 84, z - 58), (x1 - 4, z - 58), (x1 + 4, z - 40), (x1 + 4, z + 26), (x1 - 14, z + 50), (x0 + 96, z + 52), (x0 + 62, z + 30)], 10)
    up = lambda h: Matrix(((1, 0, 0, 0), (0, 0, 1, h), (0, 1, 0, 0), (0, 0, 0, 1)))
    solids.append(slab(Geo(), CAST, rim, top - 14 - (y + 10), up(y + 10), bevel=2))
    # Three long eyes that its bolts to the block go through.
    self_eyes = [(x0 + 58, y - 44, z - 44, z + 50), (x1 - 52, y - 46, z - 44, z + 54), (x0 + 48, y + 48, z - 44, z + 34)]
    for a, b, c0, c1 in self_eyes:
        solids.append(drum(Geo(), CAST, (a, b, c0), (0, 0, 1), 10.5, c1 - c0, 1.5, 20))
        solids.append(box(Geo(), CAST, a - 5, a + 5, min(b, y), max(b, y), z - 26, z + 26, 2))
    # The two ports' shoulders.
    for at in (LOW, HIGH):
        solids.append(drum(Geo(), CAST, at + V((0, -4, -44)), (0, 0.05, 1), 15, 45, 2, 24))
        solids.append(drum(Geo(), CAST, at + V((-1, 21, -40)), (0, 0.02, 1), 9, 39, 2, 16))
    cuts = [revolve(Geo(), CAST, [(0, 12), (30, 12), (34, 18), (34, long - 14), (30, long - 5), (0, long - 5)], lie, 36)]
    for at, r in ((LOW, 6.5), (HIGH, 7.5)):
        cuts.append(revolve(Geo(), CAST, [(0, -50), (r, -50), (r, 3), (0, 3)], toward(at, (0, 0.05, 1)), 24))
        cuts.append(revolve(Geo(), CAST, [(0, -16), (2.8, -16), (2.8, 3), (0, 3)], toward(at + V((-1, 21, 0)), (0, 0, 1)), 12))
    for a, b, c0, c1 in self_eyes:
        cuts.append(revolve(Geo(), CAST, [(0, -3), (4.6, -3), (4.6, c1 - c0 + 3), (0, c1 - c0 + 3)], toward((a, b, c0), (0, 0, 1)), 16))
    cast(g, CAST, solids, 26000, cuts, 1.3, 4)
    # What's machined: both ports' faces and the eyes' ends.
    for at, r in ((LOW, 6.5), (HIGH, 7.5)):
        revolve(g, ALU, [(r, 0), (13, 0), (13, 1.3), (r, 1.3)], toward(at, (0, 0.05, 1)), 28)
    for a, b, c0, c1 in self_eyes:
        for c, s in ((c0, -1), (c1, 1)):
            revolve(g, ALU, [(4.6, -0.5), (9.4, -0.5), (9.4, 0.5), (4.6, 0.5)], toward((a, b, c), (0, 0, s)), 24)
        # Their bolts into the block.
        D.bolt(g, (a, b, c1 + 0.5), (0, 0, 1), 8)
    for a in (35, 105, 160, 215, 285, 335):
        t = math.radians(a)
        D.bolt(g, (x0 + 26, y + 50 * math.cos(t), z + 50 * math.sin(t)), (-1, 0, 0), 6, washer=False)
    # The lid: a gasket's black line, a leaning rim, pads around its Torx screws, and a hump.
    slab(g, RUB, rim, 1.2, up(top - 14.2), bevel=0.2)
    D.body(g, CAST, up(top - 13), rim, 0, 9, 3, draft=6)
    inner = fillet([(x0 + 84, z - 40), (x1 - 22, z - 40), (x1 - 22, z + 20), (x0 + 96, z + 30)], 9)
    D.body(g, CAST, up(top - 5), inner, 0, 5, 2.5, draft=20)
    for a, b in ((x0 + 72, z - 40), (x0 + 72, z + 24), (x1 - 8, z - 48), (x1 - 6, z + 30), (x0 + 104, z + 44)):
        D.boss(g, CAST, up(top - 6), a, b, 4, 5, 12)
        lathe(g, 'steel-zinc-plated', [(4.6, 4), (4.6, 5.6), (3, 6.6)], up(top - 6) @ Matrix.Translation((a, b, 0)), 16)
    lathe(g, CAST, [(6, 0), (5, 9), (3, 11)], up(top - 1) @ Matrix.Translation((x0 + 118, z - 4, 0)), 20)
    for a in range(3):
        D.rib(g, CAST, up(top - 2), (x0 + 92 + 26 * a, z - 34), (x0 + 92 + 26 * a, z + 14), 2, 2.4)
    # The high voltage socket, cast in one with the lid.
    sleeve = toward((x1 - 24, top - 8, z - 10), (1, 0, 0), (0, 0, 1))
    slab(g, CAST, rect(-20, 20, -11, 11, 4), COMP['long'] / 2 + x - (x1 - 24), sleeve, [rect(-17, 17, -8, 8, 3)], 0.8)
    box(g, 'plastic-orange', x1 - 20, x1 - 6, top - 14, top - 2, z - 25, z + 5, 1)
    # The low voltage socket: black, upright, six pins.
    base = up(top - 4) @ Matrix.Translation((x0 + 74, z - 14, 0))
    slab(g, BLACK, rect(-15, 15, -10, 10, 3), 4, base)
    slab(g, BLACK, rect(-13, 13, -8, 8, 2.5), 18, base @ Matrix.Translation((0, 0, 3)), [rect(-11, 11, -6, 6, 2)], 0.5)
    for k in range(6):
        box(g, ALU, x0 + 74 - 8 + 3.2 * k - 0.5, x0 + 74 - 8 + 3.2 * k + 0.5, top, top + 12, z - 14.6, z - 13.6, 0.1)
    # Label and drain screw on the round end.
    D.label(g, toward((x0 - 0.2, y + 6, z), (-1, 0, 0), (0, 0, 1)), 'compressor-type')
    lathe(g, 'steel-zinc-plated', [(8, 0), (8, 1.4), (6.5, 2)], toward((x0 + 1, y - 26, z + 10), (-1, 0, 0)), 24)
    return D.has(g, 'casting', 'machined', 'sticker', 'bolt', 'plug')


def compressor_plug():
    g = Geo()
    x1 = AXIS[0] + COMP['long'] / 2
    top = AXIS[1] - 48 + COMP['high']
    at = toward((x1 - 12, top - 8, AXIS[2] - 10), (1, 0, 0), (0, 0, 1))
    slab(g, 'plastic-orange', rect(-16.4, 16.4, -7.4, 7.4, 3), 12.5, at)
    slab(g, 'plastic-orange', rect(-21, 21, -12, 12, 5), 22, at @ Matrix.Translation((0, 0, 12.3)), bevel=1.6)
    D.ribs(g, 'plastic-orange', at @ Matrix.Translation((0, 11.7, 20)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'), -14, 14, -6, 8, 1.4, 5)
    lathe(g, 'plastic-orange', [(11, 34), (11, 38), (9, 40), (9, 46)], at, 24)
    D.loom(g, P((x1 + 28, top - 8, AXIS[2] - 10), (x1 + 34, top - 8, AXIS[2] - 10), (x1 + 38, top - 8.2, AXIS[2] - 10)), 15.8)
    return D.has(g, 'plug', 'molding')


def cable():
    """The orange cable to the inverter: two wires in a ribbed sleeve, with the ties that hold it."""
    g = Geo()
    start = AXIS[0] + COMP['long'] / 2
    top = AXIS[1] - 48 + COMP['high']
    points = P((start + 32, top - 8, AXIS[2] - 10), *CABLE[2:])
    D.loom(g, points, 15.8)
    for at, way in ((points[3], (1, 0.05, 0)), (points[7], (0.1, 1, 0.05))):
        D.tie(g, at, way, 16)
    D.label(g, toward(points[5] + V((0, 0, 8.2)), (0, 0, 1), (0.9, 0.4, 0)), 'unread-tag', 22)
    return D.has(g, 'loom', 'plug')


def condenser():
    """Flat tubes with folded fins between two round headers, side plates, the two blocks for the lines on the right, and brackets on top."""
    g = Geo()
    x, y, z = COND
    w, h, d = CORE['wide'] / 2, CORE['high'] / 2, CORE['deep'] / 2
    n = 36
    step = CORE['high'] / n
    for k in range(n):
        at = y - h + step * (k + 0.5)
        # A tube is a flat hollow bar.
        slab(g, FINS, rect(-d + 1, d - 1, -0.95, 0.95, 0.9, 2), 2 * w + 6, toward((x - w - 3, at, z), (1, 0, 0), (0, 0, 1)), [rect(-d + 2, d - 2, -0.55, 0.55)], 0.05)
    folds = 210
    for k in range(n - 1):
        low, high = y - h + step * (k + 0.5) + 0.95, y - h + step * (k + 1.5) - 0.95
        verts = [V((x - w + 2 * w * i / folds, high if i % 2 else low, c)) for i in range(folds + 1) for c in (z - d + 1.4, z + d - 1.4)]
        g.add(verts, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(folds)], FINS, sharp=10)
    for s in (h, -h):
        box(g, FINS, -w - 4, w + 4, y + s - 1, y + s + 1, z - d, z + d, 0.4)
        for e in (-1, 1):
            box(g, FINS, -w - 4, w + 4, *sorted((y + s, y + s - math.copysign(5, s))), *sorted((z + e * d, z + e * (d - 1.2))), 0.3)
    # Headers: round tubes, hollow, the tubes' ends open into them.
    slots = lambda side: [box(Geo(), ALU, *sorted((side * (w - 6), side * (w + 10))), y - h + step * (k + 0.5) - 0.7, y - h + step * (k + 0.5) + 0.7, z - d + 1.5, z + d - 1.5, 0.05) for k in range(n)]
    for side in (1, -1):
        c = side * (w + 9)
        solids = [drum(Geo(), ALU, (c, y - h - 8, z), (0, 1, 0), 12, 2 * h + 16, 1.5, 32)]
        room = [drum(Geo(), ALU, (c, y - h - 5, z), (0, 1, 0), 10, 2 * h + 10, 0.4, 32)]
        solid = [box(Geo(), ALU, *sorted((side * (w - 1), side * (w + 2))), y - h, y + h, z - 9, z + 9, 0.4)]
        if side < 0:
            for at, r in ((IN, BORES['in'] / 2), (OUT, BORES['out'] / 2)):
                block = toward(at + V((0, 0, -9)), (0, 0, 1), (-1, 0, 0))
                solids.append(slab(Geo(), ALU, [(-14, -13), (24, -11), (30, -6), (30, 6), (24, 11), (-14, 13)], 25, block, bevel=1))
                room.append(revolve(Geo(), ALU, [(0, 6), (r, 6), (r, 26), (0, 26)], block, 24))
                room.append(revolve(Geo(), ALU, [(0, 13), (2.6, 13), (2.6, 26), (0, 26)], block @ Matrix.Translation((22, 0, 0)), 12))
            # Between the gas's way in and the liquid's way out the header is closed.
            low, high = (IN[1] + OUT[1]) / 2 - 1.5, (IN[1] + OUT[1]) / 2 + 1.5
            room = [drum(Geo(), ALU, (c, y - h - 5, z), (0, 1, 0), 10, low - (y - h - 5), 0.4, 32), drum(Geo(), ALU, (c, high, z), (0, 1, 0), 10, y + h + 5 - high, 0.4, 32), *room[1:]]
        else:
            # Two short ducts into the receiver.
            for at in (y - h + 20, y - h + 62):
                solids.append(drum(Geo(), ALU, (c, at, z), (1, 0, 0.12), 7, RECEIVER['x'] - c, 0.5, 16))
                room.append(drum(Geo(), ALU, (c, at, z), (1, 0, 0.12), 4.5, RECEIVER['x'] - c + 6, 0.4, 16))
            solids.append(drum(Geo(), ALU, (RECEIVER['x'], RECEIVER['low'], z + 4), (0, 1, 0), RECEIVER['r'], RECEIVER['high'] - RECEIVER['low'], 5, 40))
            room.append(drum(Geo(), ALU, (RECEIVER['x'], RECEIVER['low'] - 5, z + 4), (0, 1, 0), RECEIVER['r'] - 2.2, RECEIVER['high'] - RECEIVER['low'] - 4, 3, 40))
        vessel(g, ALU, solids + solid, room + slots(side))
        for k in range(n):
            for e in (-1, 1):
                box(g, ALU, *sorted((side * (w - 1.6), side * (w + 0.4))), *sorted((y - h + step * (k + 0.5) + e * 0.8, y - h + step * (k + 0.5) + e * 1.9)), z - d + 0.4, z + d - 0.4, 0.3)
        # A pin below for its cushion.
        drum(g, ALU, (c, y - h - 20, z), (0, 1, 0), 6, 14, 1.5, 20)
        # The bracket on top, two holes for its bolts to the inverter's radiator.
        plate = toward((side * (w + 4), y + h + 26, z - 10), (0, 0, 1), (side, 0, 0))
        slab(g, STEEL, fillet([(-24, -30), (12, -30), (16, -18), (16, 34), (-14, 34), (-24, 18)], 5), 2.5, plate, [circle(-3, 22, 3.5), circle(-3, 0, 3.5), rect(4, 11, -22, -8, 2)], 0.5)
        box(g, STEEL, *sorted((side * (w - 18), side * (w + 18))), y + h - 1, y + h + 1.5, z - 10, z + 9, 0.5)
        for v in (22, 0):
            D.bolt(g, plate @ V((-3, v, 2.5)), (0, 0, 1), 6)
    # The receiver's strap, and its label.
    revolve(g, ALU, [(RECEIVER['r'] - 0.3, -9), (RECEIVER['r'] + 1.6, -9), (RECEIVER['r'] + 1.6, 9), (RECEIVER['r'] - 0.3, 9)], toward((RECEIVER['x'], y + h + 12, z + 4), (0, 1, 0)), 32)
    box(g, STEEL, w + 6, RECEIVER['x'] - RECEIVER['r'] + 1, y + h + 4, y + h + 20, z - 10, z - 7.5, 0.4)
    D.label(g, toward((RECEIVER['x'], 480, z + 4 + RECEIVER['r'] + 0.15), (0, 0, 1), (0, 1, 0)), 'unread-tag', 28)
    return D.has(g, 'casting', 'machined', 'bolt', 'pressing', 'pipe', 'holes', 'beads')


def dryer():
    """The dryer's bag of granules, and the plug under the receiver that lets it out."""
    g = Geo()
    x, z = RECEIVER['x'], COND[2] + 4
    drum(g, 'fabric-gray', (x, RECEIVER['low'] + 40, z), (0, 1, 0), 12, 190, 5, 24)
    plug = toward((x, RECEIVER['low'] - 4, z), (0, 1, 0))
    lathe(g, BLACK, [(12, 0), (15.4, 1), (15.4, 9), (14, 10), (14, 13), (15.4, 14), (15.4, 30), (12, 32), (12, 42)], plug, 36)
    ring(g, V((x, RECEIVER['low'] + 7.5, z)), (0, 1, 0), 27.6, 31.4)
    slab(g, 'paint-black', circle(0, 0, 5, 6), 0.4, toward((x, RECEIVER['low'] - 4.3, z), (0, -1, 0)), bevel=0.1)
    return D.has(g, 'molding', 'ribs', 'holes')


def cushion(side):
    at = V((side * (CORE['wide'] / 2 + 9), COND[1] - CORE['high'] / 2 - 21, COND[2]))
    return revolve(Geo(), RUB, [(6.2, 0), (12.6, 0), (12.6, 5), (11, 6.5), (11, 15), (9.5, 16.5), (6.2, 16.5)], toward(at, (0, 1, 0)), 28)


def discharge():
    """Compressor to condenser: a flange, the muffler that calms the gas, and a rubber hose with pressed sleeves."""
    g = Geo()
    flange(g, LOW, (0, 0.05, 1), (0, 1, 0), 13, 21)
    D.pipe(g, DISCHARGE, 13, beads=(False, False))
    a, b = DISCHARGE[-1], DISCHARGE_HOSE[0]
    way = (b - a).normalized()
    revolve(g, ALU, [(6.4, -6), (7.6, -6), (8, 0), (18, 6), (21, 10), (21, 38), (18, 42), (8, 47), (7.6, 54), (6.2, 54), (6.4, 47), (16.5, 41), (19.5, 37), (19.5, 11), (16.5, 7), (6.4, 1)], toward(a, way), 40)
    line = DISCHARGE_HOSE
    D.hollow(g, RUB, D.along(line, 4), lambda s, t: 9.5, 5.6, 20)
    crimp(g, line[0] - way * 6, way, 19)
    last = (line[-2] - line[-1]).normalized()
    crimp(g, line[-1] - last * 6, last, 19)
    # Straight for as long as it's in the hose, and only then around the corner: a kink there opens its wall.
    tail = P(line[-1] + last * 6, line[-1] - last * 4, line[-1] - last * 13, (-379, 295, 2110), (-365, 295, 2106), (-356, 295, 2096), IN + V((0, 0, 28)), IN + V((0, 0, 19)))
    D.pipe(g, tail, 13, beads=(False, False))
    flange(g, IN + V((0, 0, 16.5)), (0, 0, 1), (-1, 0, 0), 13, 22)
    # A strip of green tape marks it as the hose for HFC-134a.
    revolve(g, 'label-yellow', [(9.4, 0), (9.75, 0), (9.75, 18), (9.4, 18)], toward(line[3], line[4] - line[2]), 24)
    return D.has(g, 'hose', 'clamp', 'pipe')


def sleeve(g, points, outer=27, wall=5):
    """Black foam rubber around the cold pipe, so that no water drips off it."""
    return D.hollow(g, RUB, D.along(points, 5), lambda s, t: outer / 2 - (1.2 if s < 1 else 0), outer / 2 - wall, 20)


def suction_hose():
    """Firewall side to compressor: a pipe with foam around it above, a rubber hose with pressed sleeves, and a pipe with a flange."""
    g = Geo()
    line = SUCTION_HOSE
    D.hollow(g, RUB, D.along(line, 5), lambda s, t: 11.5, 7.2, 20)
    a, b = (line[1] - line[0]).normalized(), (line[-2] - line[-1]).normalized()
    crimp(g, line[0] - a * 6, a, 23)
    crimp(g, line[-1] - b * 6, b, 23)
    D.pipe(g, P(HIGH + V((0, 0.4, 8)), HIGH + V((0, 1, 22)), (-168, 336, 1864), (-172, 292, 1872), (-184, 266, 1870), line[0] - a * 4), SUCTION, beads=(False, False))
    flange(g, HIGH, (0, 0.05, 1), (0, 1, 0), SUCTION, 21)
    up = P(line[-1] - b * 4, (-491, 690, 1710), (-496, 740, 1700), (-498, 780, 1684), (-496, 806, 1664), JOINT + V((-1, -2, 32)), JOINT + V((0, 0, 20)), JOINT + V((0, 0, 7)))
    D.pipe(g, up, SUCTION, beads=(False, False))
    sleeve(g, up[1:4], 25, 4.4)
    flange(g, JOINT, (0, 0, 1), (0, 1, 0), SUCTION, 21, thick=11)
    revolve(g, 'label-yellow', [(11.4, 0), (11.75, 0), (11.75, 18), (11.4, 18)], toward(line[-3], line[-2] - line[-4]), 24)
    return D.has(g, 'hose', 'clamp', 'pipe')


def suction_pipe():
    """Expansion valve to the joint beside the coolant tank, mostly inside foam, with the low side's service port."""
    g = Geo()
    line = SUCTION_PIPE
    D.pipe(g, line, SUCTION, beads=(False, False))
    slab(g, ALU, [(-13, -13), (13, -13), (13, 13), (9, 30), (-9, 30), (-13, 13)], 9, toward(JOINT, (0, 0, -1), (1, 0, 0)), [circle(0, 0, SUCTION / 2, 20), circle(0, 21, 2.6, 12)], 1)
    sleeve(g, line[4:9])
    sleeve(g, line[9:14])
    service_port(g, line[3] + V((0, 8, 0)), (0, 1, 0), 18, 6)
    # The plate at the firewall that presses both pipes into the valve.
    slab(g, ALU, fillet([(-15, -26), (15, -26), (15, 28), (-15, 28)], 6), 8, toward(VALVE + V((0, 0, 1)), (0, 0, 1), (1, 0, 0)), [circle(0, 12, SUCTION / 2, 20), circle(0, -12, LIQUID / 2, 16)], 1)
    D.bolt(g, VALVE + V((9, 0, 9)), (0, 0, 1), 6)
    return D.has(g, 'pipe')


def liquid():
    """Condenser to expansion valve: a thin pipe, and the block with the high side's service port and the pressure sensor's seat."""
    g = Geo()
    for line in (LIQUID_LOW, LIQUID_HIGH):
        D.pipe(g, line, LIQUID, beads=(False, False), n=12, wall=1.2)
    flange(g, OUT + V((0, 0, 16.5)), (0, 0, 1), (-1, 0, 0), LIQUID, 22, 10, 9)
    lie = toward(BLOCK, AHEAD, (0, 1, 0))
    seat, port = toward(SENSOR + V((0, 9, 0)), (0, 1, 0)), toward(PORT + V((0, 9, 0)), (0, 1, 0))
    vessel(g, ALU, [slab(Geo(), ALU, rect(-9, 9, -11, 11, 1.5), 60, lie @ Matrix.Translation((0, 0, -31)), (), 1), revolve(Geo(), ALU, [(0, -2), (8.5, -2), (8.5, 10), (0, 10)], seat, 24), revolve(Geo(), ALU, [(0, -2), (7.4, -2), (7.4, 24), (0, 24)], port, 24)],
           [rod(P(BLOCK - AHEAD * 36, BLOCK, BLOCK + AHEAD * 34), 6, n=16), revolve(Geo(), ALU, [(0, -10), (3, -10), (3, 12), (0, 12)], seat, 16), revolve(Geo(), ALU, [(0, -10), (2.4, -10), (2.4, 26), (0, 26)], port, 16)])
    drum(g, 'copper', PORT + V((0, 14, 0)), (0, 1, 0), 2.5, 14, 0.4, 14)
    # Where it's clipped to the suction pipe and to the body.
    for at, way in ((LIQUID_HIGH[8], (1, 0, 0)), (LIQUID_LOW[10], (0, 0.72, -0.69))):
        revolve(g, BLACK, [(LIQUID / 2 - 0.1, -8), (LIQUID / 2 + 3, -8), (LIQUID / 2 + 3, 8), (LIQUID / 2 - 0.1, 8)], toward(at, way), 20)
    return D.has(g, 'pipe', 'clips')


def sensor():
    """The pressure sensor on the high side: M11, a 22 mm hexagon, three pins."""
    g = Geo()
    place = toward(SENSOR + V((0, 19.5, 0)), (0, 1, 0))
    D.hexhead(g, place, 22, 9, mat=ALU)
    revolve(g, ALU, [(2, -8), (5.2, -8), (5.2, 0), (2, 0)], place, 20)
    drum(g, ALU, place @ V((0, 0, -7)), (0, 1, 0), 2.4, 6, 0.2, 14)
    lathe(g, BLACK, [(10, 9), (10, 14), (9, 15), (9, 34), (8, 35)], place, 28)
    return D.has(g, 'plug', 'machined', 'molding', 'bosses', 'letters')


def sensor_plug():
    g = Geo()
    place = SENSOR + V((0, 70, 0))
    D.plug(g, place - V((0, 22, 0)), (0, 1, 0), (0, 0, 1), 20, 20, 26, BLACK, 3, 1.8, 24)
    return g


def hose_clip():
    """Two halves that hold the suction hose to the body beside the engine, in rubber."""
    g = Geo()
    at = SUCTION_HOSE[-2]
    way = (SUCTION_HOSE[-1] - SUCTION_HOSE[-3]).normalized()
    revolve(g, RUB, [(11.6, -9), (15.5, -9), (15.5, 9), (11.6, 9)], toward(at, way), 28)
    D.pressed(g, STEEL, fillet([(-9, -14), (9, -14), (9, 34), (-9, 34)], 4), on(toward(at + V((-15.6, 6, 0)), (-1, 0, 0), way)), holes=[circle(0, 26, 3.4, 12)], thick=2)
    revolve(g, STEEL, [(15.5, -9), (17.2, -9), (17.2, 9), (15.5, 9)], toward(at, way), 28, 30, 330)
    D.bolt(g, at + V((-17.8, 28, 3)), (-1, 0, 0), 6)
    return D.has(g, 'pressing', 'bolt', 'holes', 'flange')


def pipe_clip():
    """The bracket that carries the suction pipe behind the coolant tank: a steel foot, and a snap ring of plastic."""
    g = Geo()
    at = SUCTION_PIPE[9]
    way = (SUCTION_PIPE[10] - SUCTION_PIPE[8]).normalized()
    revolve(g, BLACK, [(13.6, -8), (17, -8), (17, 8), (13.6, 8)], toward(at, way), 28)
    D.pressed(g, STEEL, fillet([(-9, -10), (9, -10), (9, 44), (-9, 44)], 4), on(toward(at + V((0, -17.2, 0)), (-0.1, -1, 0), way)), holes=[circle(0, 36, 3.4, 12)], thick=2)
    return D.has(g, 'pressing', 'holes', 'clips', 'flange')


def water_pipes():
    """The cold area version's steel pipes at the firewall: down to the exhaust's heat recovery and back, with a branch to the exhaust gas cooler."""
    g = Geo()
    down, back = P((80, 768, 1166), (80, 740, 1166), (80, 660, 1158), (82, 570, 1150), (84, 500, 1150)), P((44, 768, 1166), (44, 740, 1166), (44, 660, 1158), (44, 570, 1150), (44, 500, 1150))
    branch = P((80, 716, 1164), (87, 726, 1174), (95, 734, 1184), (102, 742, 1194), (109, 750, 1204))
    over = lambda line, b, n: rod(line, b, n=n, over=4)
    vessel(g, STEEL, [rod(down, HEATER, n=24), rod(branch, HEATER, n=20)], [over(down, HEATER - 2.6, 24), rod([*branch, branch[-1] + (branch[-1] - branch[-2])], HEATER - 4.6, n=20)])
    vessel(g, STEEL, [rod(back, HEATER, n=24)], [over(back, HEATER - 2.6, 24)])
    for line in (down, back):
        for k, sign in ((0, -1), (-1, 1)):
            revolve(g, STEEL, [(9.3, 0), (10.6, 1), (10.6, 2.4), (9.3, 3.4)], toward(line[k] + V((0, sign * 9, 0)), (0, 1, 0)), 24)
    # Two feet to the body, one with a nut and one with a bolt.
    for y, stud in ((636, 8), (560, 0)):
        D.pressed(g, STEEL, fillet([(-18, -10), (62, -10), (62, 10), (-18, 10)], 6), on(toward((40, y, 1132 if y > 600 else 1128), (0, 0, 1), (1, 0, 0))), holes=[circle(22, 0, 3.4, 12)], thick=2.2)
        for x in (44, 81):
            box(g, STEEL, x - 7, x + 7, y - 8, y + 8, 1130, 1147, 1)
        D.bolt(g, (62, y, 1135 if y > 600 else 1131), (0, 0, 1), 6, stud=stud)
    return D.has(g, 'pipe', 'pressing', 'bolt')


def joint():
    """The black joint between two hoses, with the seat of the temperature sensor on top."""
    g = Geo()
    a, b = V((102, 828, 1332)), V((60, 812, 1256))
    way = (b - a).normalized()
    middle = (a + b) / 2
    up = (V((0, 1, 0)) - way * way.y).normalized()
    long = (b - a).length
    vessel(g, BLACK, [drum(Geo(), BLACK, a + way * 26, way, 12.5, long - 52, 1.5, 24), drum(Geo(), BLACK, middle, up, 11, 26, 1.5, 24)], [drum(Geo(), BLACK, a - way * 2, way, 7.5, long + 4, 0.1, 20), drum(Geo(), BLACK, middle, up, 7, 30, 0.1, 20)],
           [neck(a + way * 27, -way, HEATER, 15, 27, 1.2, deep=2), neck(b - way * 27, way, HEATER, 15, 27, 1.2, deep=2)])
    for t in (0, math.pi):
        D.rib(g, BLACK, toward(middle, up, way), (12 if t == 0 else -24, 0), (24 if t == 0 else -12, 0), 4)
    return D.has(g, 'molding', 'ribs', 'bosses', 'pipe', 'letters', 'holes', 'clamp'), middle, up


def joint_sensor():
    _, middle, up = joint()
    g = Geo()
    place = toward(middle + up * 26.5, up)
    lathe(g, 'copper', [(3, -24), (4, -22), (6.8, -20), (6.8, -1)], place, 20)
    D.hexhead(g, place, 17, 5, mat='copper')
    lathe(g, BLACK, [(7, 5), (7, 9), (8.5, 10), (8.5, 19), (7.5, 20)], place, 24)
    return D.has(g, 'plug', 'machined', 'molding', 'bosses', 'letters')


# What each line ends on. It may touch nothing else, in any assembly: blender/cross.mjs tells.
PORTS = {
    'heater-hose-in': ('cylinder-head', 'heater-core'),
    'heater-hose-egr-front': ('egr-cooler', 'heater-joint'), 'heater-hose-egr-rear': ('egr-cooler', 'heater-pipes'), 'heater-hose-out': ('heater-pipes', 'heater-core'), 'heater-hose-joint': ('heater-joint', 'heater-pipes'),
    'heater-hose-warmer-in': ('front-pipe', 'heater-pipes'), 'heater-hose-warmer-out': ('heat-recovery-pipe', 'heater-pipes'), 'compressor-cable': ('inverter-cooler', 'compressor-plug'),
    'discharge-hose': ('compressor', 'condenser'), 'suction-hose': ('compressor', 'suction-pipe'), 'liquid-pipe': ('condenser',),
}
# Meant: lines sit in their ports, clamps on their hoses, bolts and brackets in what they hold.
LINES = ['compressor$', 'condenser$', 'discharge-hose', 'suction-hose$', 'suction-pipe$', 'liquid-pipe']
MEANT = [
    *((a, b) for k, a in enumerate(LINES) for b in LINES[k + 1:]), ('compressor-plug', 'compressor$'), ('compressor-cable', 'compressor-plug'), ('condenser-dryer', 'condenser$'), ('condenser-cushion', 'condenser$'),
    ('refrigerant-hose-clip', 'suction-hose'), ('refrigerant-pipe-clip', 'suction-pipe'), ('pressure-sensor', 'liquid-pipe'), ('pressure-sensor', 'pressure-sensor'), ('service-', 'liquid-pipe'), ('service-', 'suction-pipe'),
    *((f'{hose}-clamp', port) for hose, ports in PORTS.items() for port in ports), ('heater-joint-sensor', 'heater-joint$'), ('heater-hose', 'heater-hose'), ('heater-hose', 'heater-pipes'), ('heater-hose', 'heater-joint$'),
]


def build():
    begin((0, 0, 0))
    root = 'climate-bay'
    node(root)
    part('compressor', root, AXIS, compressor(), out=[-0.02, -0.06, 0.1])
    part('compressor-plug', root, CABLE[0], compressor_plug(), out=[0.12, -0.06, 0.1])
    part('compressor-cable', root, CABLE[4], cable(), out=[0.16, -0.02, 0.1])
    part('condenser', root, COND, condenser(), out=[0, 0, 0.2])
    part('condenser-dryer', 'condenser', (RECEIVER['x'], RECEIVER['low'], COND[2] + 4), dryer(), out=[0, -0.22, 0])
    for side, name in ((1, 'left'), (-1, 'right')):
        part(f'condenser-cushion-{name}', root, (side * (CORE['wide'] / 2 + 9), COND[1] - CORE['high'] / 2 - 18, COND[2]), cushion(side), out=[0, -0.05, 0.2])
    part('discharge-hose', root, DISCHARGE_HOSE[2], discharge(), out=[-0.12, -0.04, 0.1])
    part('suction-hose', root, SUCTION_HOSE[4], suction_hose(), out=[-0.2, 0, 0.02])
    part('suction-pipe', root, SUCTION_PIPE[5], suction_pipe(), out=[-0.1, 0.12, 0])
    part('liquid-pipe', root, LIQUID_LOW[10], liquid(), out=[-0.28, 0, 0.04])
    part('pressure-sensor', 'liquid-pipe', SENSOR + V((0, 20, 0)), sensor(), out=[0, 0.05, 0])
    part('pressure-sensor-plug', 'liquid-pipe', SENSOR + V((0, 48, 0)), sensor_plug(), out=[0, 0.09, 0])
    caps = {'service-cap-low': ('suction-pipe', SUCTION_PIPE[3] + V((0, 16, 0)), 8, 18), 'service-cap-high': ('liquid-pipe', PORT + V((0, 18, 0)), 9.6, 24)}
    for name, (on, at, r, tall) in caps.items():
        geo = Geo().put(cap('plastic-black', r, tall), Matrix.Translation(at))
        part(name, on, at, geo, moves=True, out=[0, 0.06, 0])
    part('refrigerant-hose-clip', root, SUCTION_HOSE[-2], hose_clip(), out=[-0.26, 0.02, 0])
    part('refrigerant-pipe-clip', root, SUCTION_PIPE[9], pipe_clip(), out=[-0.1, 0.02, 0])
    part('heater-pipes', root, (62, 640, 1155), water_pipes(), out=[0, 0.02, 0.05])
    part('heater-joint', root, (81, 830, 1294), joint()[0], out=[0, 0.14, 0])
    part('heater-joint-sensor', 'heater-joint', joint()[1] + joint()[2] * 26, joint_sensor(), out=[0, 0.06, 0])
    for name, (points, outer, wall, clamp, _) in ROUTES.items():
        part(name, root, points[len(points) // 2], D.has(D.hose(Geo(), points, outer, wall, clamps=None), 'clamp'), out=[0.12, 0.06, 0])
        clamps(f'{name}-clamp', root, points, clamp, 9)


if __name__ == '__main__':
    with bay.in_car():
        build()
    finish(os.path.join(HERE, 'climate-bay.glb'))
