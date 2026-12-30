"""
What's bolted and plugged onto the engine of a Prius Plus: the fuel rail with its four injectors and the hose from the car, the valve and hoses
that lead the tank's vapor into the engine, the crankcase's ventilation, the throttle's warm water, sensors, a hanger, and rubber and foam bits.

    blender/make.sh engine-outside

In the bay's millimeters (blender/bay.py), or in the engine's axes with `under=ENGINE`. The rail's place is from a photo of this car's bay. The
hoses' ends are at their ports, and `blender/route.mjs` found the ways between: see `ROUTES`, and CLAUDE.md beside this.
"""
import json
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
from bay import ENGINE, bolts, clamps, drum, hose, neck, part, pillow, screwed, tab, toward  # noqa: E402
from kit import Geo, begin, box, carve, circle, fillet, finish, lathe, loft, node, rect, revolve, size, slab, spline, tube  # noqa: E402

BLACK, RUB, ZINC, BARE, ALU, TAN = 'plastic-black', 'rubber', 'steel-zinc-plated', 'steel-bare', 'aluminum-machined', 'plastic-yellow'
P = lambda *points: [Vector(p) for p in points]
I = lambda x=0, y=0, z=0: Matrix.Translation((x, y, z))

# ---------------------------------------------------------------- Fuel

CYL = [87.5 * k for k in range(4)]
# The same numbers as in assemblies/engine-core/engine_small.py, whose holes they go into.
TOP, WAY = size(((-42.5, 160.5), (0.82, 0.57)), 'measured', 'the rail in the photo of this car\'s bay, ± 6, and the port that they have to reach')
_n = math.hypot(*WAY)
OUT = Vector((0, WAY[0] / _n, WAY[1] / _n))  # from the port up and to the front, along the injectors
ACROSS = Vector((0, WAY[1] / _n, -WAY[0] / _n))  # square to it, up and to the rear
RAIL = size({'x': (-20, 283), 'half': 11, 'high': 19, 'ears': (28, 230), 'out': 22}, 'measured', 'photos of three used ones, by the 87.5 mm between its holes, ± 4')


def on_axis(s, x=0.0, aside=0.0):
    """In the engine's axes: `s` mm above an injector's upper end, `aside` to the rear."""
    return Vector((x, *TOP)) + OUT * s + ACROSS * aside


def rail():
    """A pressed steel box with four round openings below, two ears, and the pipe that ends in a plug-in joint."""
    g, (x0, x1), h = Geo(), RAIL['x'], RAIL['half']
    m = 'steel-galvanized'
    place = ENGINE @ toward(on_axis(-1), OUT, (1, 0, 0))
    up = -1 if (toward((0, 0, 0), OUT, (1, 0, 0)).to_3x3() @ Vector((0, 1, 0))).dot(ACROSS) < 0 else 1
    body = pillow(Geo(), m, place, rect(x0, x1, -h, h, 5), 0, RAIL['high'], edge=5, foot=2)
    room = pillow(Geo(), m, place, rect(x0 + 2, x1 - 2, -h + 2, h - 2, 4), 2.2, RAIL['high'] - 2, edge=4)
    cups = [revolve(Geo(), m, [(0, -9), (8.4, -9), (8.4, 4), (0, 4)], place @ I(x), 28) for x in CYL]
    holes = [revolve(Geo(), m, [(0, -10), (6.9, -10), (6.9, 8), (0, 8)], place @ I(x), 28) for x in CYL]
    end = ENGINE @ Vector((x1, *on_axis(9)[1:]))
    pipe = [end - Vector((2, 0, 0)), *PIPE]
    line = spline(pipe, 5)
    outer = _bar(line, 4)
    carve(g, m, [body, *cups, outer], [room, *holes, _bar(line, 3, 3)])
    for x in RAIL['ears']:
        ear = [Vector((x - 13, up * (h - 2))), Vector((x + 13, up * (h - 2))), *[Vector((x + 9 * math.cos(a), up * (RAIL['out'] + 9 * math.sin(a)))) for a in (0.2, 0.9, 1.57, 2.24, 2.94)]]
        slab(g, m, ear if up > 0 else ear[::-1], 3, place @ I(0, 0, 0.6), [circle(x, up * RAIL['out'], 4.4, 18)], 0.5)
    # The seam where its two halves are welded, and the pipe's foot.
    ring = lambda by, z: [place @ Vector((p.x, p.y, z)) for p in rect(x0 - by, x1 + by, -h - by, h + by, 5 + by)]
    loft(g, m, [ring(0.9, 7.4), ring(0.9, 9), ring(-1, 9), ring(-1, 7.4), ring(0.9, 7.4)], (False, False))
    at = PIPE[-2]
    revolve(g, m, [(3.9, -1), (5.6, -0.4), (5.6, 0.4), (3.9, 1)], toward(PIPE[-1] + Vector((0, 9, 1.2)), (0, -1, -0.15)), 20)
    slab(g, m, fillet([Vector(p) for p in ((-7, -4), (22, -7), (22, 9), (-7, 5))], 4, 2), 2, toward((108, 640, 236), (0, 0, 1), (-1, 0, 0)), [circle(15, 1, 4.2, 16)], 0.4)
    g.details.update(['weld', 'pipe', 'pressing'])
    return g


def _bar(line, r, over=0.0, n=16):
    """A closed bar along a finished line."""
    line = [Vector(p) for p in line]
    if over:
        line = [line[0] + (line[0] - line[1]).normalized() * over, *line, line[-1] + (line[-1] - line[-2]).normalized() * over]
    side, rings = None, []
    for i, p in enumerate(line):
        way = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        side = way.orthogonal() if side is None else side
        side = (side - way * side.dot(way)).normalized()
        up = way.cross(side)
        rings.append([p + (side * math.cos(2 * math.pi * k / n) + up * math.sin(2 * math.pi * k / n)) * r for k in range(n)])
    return loft(Geo(), 'steel-galvanized', rings)


PIPE = P((27, 773, 267), (52, 747, 262), (71, 707, 252), (94, 667, 246), (110, 626, 238), (110, 600, 232))


def injector():
    """Drawn at cylinder 1. A tan plastic body around the coil, its plug at a slant, and a steel nose with a thin tip."""
    g = Geo()
    place = ENGINE @ toward(on_axis(0), -OUT, (1, 0, 0))
    revolve(g, TAN, [(2, 0), (5, 0), (5.2, 0.6), (5.2, 2.2), (4.3, 2.4), (4.3, 6), (6.6, 6.2), (6.6, 8), (7.4, 9), (7.4, 44), (7.7, 44.4), (7.7, 47), (2, 47)], place, 28)
    revolve(g, RUB, [(6.2, 47), (7.9, 47), (7.9, 52.5), (6.2, 52.5)], place, 28)
    revolve(g, BARE, [(2, 47), (6.9, 47), (6.9, 60), (4.9, 62), (4.9, 75), (4.3, 76), (4.3, 80), (2, 80)], place, 28)
    revolve(g, BLACK, [(0, 79.4), (3.6, 79.4), (3.6, 80.4), (0, 80.4)], place, 20)
    # The plug looks up and to the rear, with the wires' connector on it.
    way = ENGINE.to_3x3() @ (ACROSS * 0.7 + OUT * 0.8)
    at = place @ Vector((0, 0, 24))
    socket = toward(at, way, (1, 0, 0))
    carve(g, TAN, [slab(Geo(), TAN, fillet([Vector(p) for p in ((-7.5, -6), (7.5, -6), (7.5, 6), (-7.5, 6))], 3, 3), 25, socket, (), 0.6)], [revolve(Geo(), TAN, [(0, -9), (2.1, -9), (2.1, 90), (0, 90)], place, 28)])  # the fuel's way stays free
    pillow(g, 'plastic-gray', socket, rect(-8.6, 8.6, -7.2, 7.2, 3), 19, 39, edge=2)
    for s in (1, -1):
        c = socket @ Vector((s * 3, 0, 36))
        tube(g, RUB, [c, c + way.normalized() * 12, c + way.normalized() * 20 + Vector((14, 2, 0))], 1.3, 4, 6)
    g.details.update(['plug'])
    return g


def injector_ring():
    place = ENGINE @ toward(on_axis(-4.2), OUT, (1, 0, 0))
    return revolve(Geo(), RUB, [(4.2 + 1.35 + 1.35 * math.cos(a), 1.35 * math.sin(a)) for a in [2 * math.pi * k / 12 for k in range(12)]], place, 28)


def injector_seat():
    """The rubber that the injector's nose stands on: it seals the port, and keeps its ticking out of the head."""
    place = ENGINE @ toward(on_axis(-71.6), OUT, (1, 0, 0))
    return revolve(Geo(), RUB, [(4.9, 0.6), (5.6, 0), (7.8, 0), (8.5, 0.7), (8.5, 5.3), (7.8, 6), (5.6, 6), (4.9, 5.4)], place, 28)


def rail_spacer():
    place = ENGINE @ toward(on_axis(-0.6, RAIL['ears'][0], RAIL['out']), -OUT, (1, 0, 0))
    return revolve(Geo(), BLACK, [(4.4, 0), (8, 0), (8.6, 0.6), (8.6, 21.4), (8, 22), (4.4, 22)], place, 24)


FUEL = P((110, 616, 235.6), (110, 603, 232.6), (110, 597, 231), (115, 596, 200), (125, 597, 157), (137, 592, 113), (148, 584, 70), (160, 584, 26), (171, 589, -17), (182, 597, -61), (194, 606, -103), (207, 617, -146), (220, 629, -188), (237, 632, -224), (252, 615, -228), (261.5, 602.3, -229.6))


def fuel_hose():
    """A nylon tube in a rubber sleeve, with a plug-in joint at each end."""
    g = hose(Geo(), FUEL, 15, 3.8, RUB, 6, 18)
    for at, way in ((FUEL[0], FUEL[0] - FUEL[1]), (FUEL[-1], FUEL[-1] - FUEL[-2])):
        revolve(g, BLACK, [(4.4, -16), (8, -16), (9.4, -14), (9.4, 0), (11, 1), (11, 13), (9.6, 14), (4.4, 14)], toward(at, way), 24)
    g.details.update(['hose'])
    return g


def joint_lock(at, way, long):
    """The plastic clip that keeps a plug-in joint from being pulled apart by accident."""
    g, place = Geo(), toward(at, way)
    revolve(g, BLACK, [(11.2, 0), (13.4, 0), (13.4, long), (11.2, long)], place, 28, start=-125, end=125)
    for s in (1, -1):
        box(tab_ := Geo(), BLACK, -14, -4, s * 11.4 - 1.4, s * 11.4 + 1.4, 1, long - 1, 0.5)
        g.put(tab_, place)
    box(tab_ := Geo(), BLACK, 12.6, 17, -5, 5, 2, long - 2, 1)
    g.put(tab_, place)
    g.details.update(['clips'])
    return g


def sleeve(line, r):
    """A second skin of ribbed plastic around a stretch of the hose, where it could rub."""
    return hose(Geo(), line, 2 * r, 1.6, BLACK, ridge=0.9, pitch=5)


# ---------------------------------------------------------------- The tank's vapor

VALVE = size(Vector((66, 662, 352)), 'guessed', 'at the manifold\'s left end, where the drawing 178449C bolts it on')


VALVE_WAY = [VALVE + Vector(p) for p in ((0, -39, 0), (0, -20, 0), (0, -2, 0), (2, 7, 0), (8, 12.6, 0), (16, 14, 0), (38, 14, 0))]


def purge_valve():
    """A coil that opens a small gate: a molded body with a light lid, a pipe below, one at its side, and its plug."""
    g = Geo()
    place = toward(VALVE, (0, -1, 0), (1, 0, 0))
    # Its way is open, as when the coil has lifted the gate.
    outline = lambda pts, r: fillet([Vector(p) for p in pts], r, 3)
    low, side = VALVE + Vector((0, -15, 0)), VALVE + Vector((14, 14, 0))
    pipe = lambda at, way: revolve(Geo(), BLACK, [(0, -4), (4.6, -4), (4.6, 12), (5.4, 14), (5.4, 16), (4.4, 21), (0, 21)], toward(at, way), 20)
    carve(g, BLACK, [pillow(Geo(), BLACK, place, outline(((-15, -17), (15, -17), (17, 0), (15, 17), (-15, 17), (-17, 0)), 5), -20, 14, edge=2, foot=2), pipe(low, (0, -1, 0)), pipe(side, (1, 0, 0))],
          [_bar(spline(VALVE_WAY, 2), 3, 1)])
    slab(g, 'plastic-gray', outline(((-17, -20), (17, -20), (20, 0), (17, 20), (-17, 20), (-20, 0)), 6), 4, place @ I(0, 0, 14), [circle(0, 0, 4.3, 20)], 0.8)
    socket = toward(VALVE + Vector((0, 8, 15)), (0, 0.35, 1), (1, 0, 0))
    slab(g, BLACK, rect(-10, 10, -7.5, 7.5, 3, 3), 20, socket, [rect(-8, 8, -5.5, 5.5, 2, 3)], 0.6)
    g.details.update(['plug', 'molding'])
    return g


def purge_bracket():
    g = Geo()
    m = 'steel-galvanized'
    x, y, z = VALVE
    slab(g, m, fillet([Vector(p) for p in ((-15, -12), (15, -12), (15, 14), (9, 20), (-9, 20), (-15, 14))], 4, 2), 2, toward((x - 1, y + 20.4, z), (0, 1, 0), (1, 0, 0)), [circle(0, 0, 3.2, 14)], 0.4)
    slab(g, m, fillet([Vector(p) for p in ((-13, -46), (13, -46), (13, 1.5), (-13, 1.5))], 4, 2), 2, toward((x - 19.5, y + 21, z), (1, 0, 0), (0, 0, 1)), [circle(0, -36, 4.3, 16)], 0.4)
    g.details.update(['pressing'])
    return g


VAPOR_PIPE = P((112, 812, 239), (112, 817, 224), (112, 826, 200), (112, 830, 170), (112, 830, 110), (112, 828, 60), (112, 827, 30))


def vapor_pipe():
    """A thin steel pipe along the head's left end, with a foot on the head cover."""
    g = hose(Geo(), VAPOR_PIPE, 9, 1, 'steel-galvanized', 5, 16)
    for k in (0, -1):
        at, way = VAPOR_PIPE[k], VAPOR_PIPE[0] - VAPOR_PIPE[1] if k == 0 else VAPOR_PIPE[-1] - VAPOR_PIPE[-2]
        revolve(g, 'steel-galvanized', [(4.3, -9), (5.3, -8), (4.3, -7)], toward(at, way), 20)
    slab(g, 'steel-galvanized', fillet([Vector(p) for p in ((-46, -10), (6, -8), (6, 8), (-46, 10))], 5, 2), 2, toward((112, 824.2, 150), (0, 1, 0), (1, 0, 0)), [circle(-38, 0, 4.3, 16)], 0.4)
    slab(g, 'steel-galvanized', rect(-8, 8, 0, 26, 3), 2, toward((117, 826, 150), (1, 0, 0), (0, 0, 1)), [circle(0, 18, 3.4, 14)], 0.4)
    return g


# ---------------------------------------------------------------- Hoses. Between their ends, the ways are route.mjs's: 3 mm clear of everything, and only that is known.

ROUTES = {
    'vapor-hose-front': (P((83, 676, 352), (100, 676, 352), (117, 707, 338), (121, 747, 316), (121, 772, 290), (115, 792, 264), (112, 808, 244), (112, 816, 228)), 15, 3.2, 'spring-clamp-9613341300'),
    'vapor-hose-rear': (P((112, 827.6, 44), (112, 827, 22), (132, 813, -14), (161, 791, -43), (191, 770, -72), (221, 748, -101), (251, 727, -129), (282, 705, -158), (312, 684, -186), (343, 663, -214), (358, 650, -227), (354, 634, -228), (350, 616, -228.4)), 15, 3.7, 'spring-clamp-9613251100'),
    'vapor-hose-manifold': (P((66, 645, 352), (66, 634, 352), (66, 620, 352), (58, 607, 355), (38, 592, 360), (4, 566, 362), (-31, 532, 363), (-62, 494, 364), (-88, 476, 364), (-106, 474.9, 363.9), (-118, 474.9, 363.9)), 15, 3.2, 'spring-clamp-9613341300'),
    'crankcase-valve-hose': (P((-100.2, 555.5, 269.8), (-100.2, 560.8, 281.7), (-97, 562, 296), (-86, 550, 314), (-72, 531, 324), (-61, 524, 319), (-58, 535, 312), (-58, 550, 311), (-58, 563, 311)), 18, 3.8, 'spring-clamp-9613641501'),
    'throttle-water-hose-1': (P((-103, 541.7, 334), (-94, 541.7, 334), (-84, 542, 336), (-66, 545, 346), (-46, 549, 344), (-14, 552, 328), (20, 558, 308), (48, 578, 294), (70, 604, 280), (100, 602, 274), (131, 612, 258), (142, 632, 220), (128, 650, 194), (92, 653, 188), (74, 653, 188)), 15, 3.3, 'spring-clamp-9613741501'),
    'throttle-water-hose-2': (P((-137, 573, 344.2), (-137, 579.7, 346.4), (-137, 592.1, 350.4), (-137, 604.5, 354.5), (-130, 614, 358), (-90, 607, 356), (-56, 607, 354), (-8, 608, 352), (34, 613, 341), (61, 631, 310), (87, 650, 279), (112, 662, 246), (119, 665, 203), (124, 671, 162), (129, 682, 120), (126, 687, 96), (114, 686, 88), (100, 686, 88)), 15, 3.3, 'spring-clamp-9613741501'),
}

# ---------------------------------------------------------------- Ventilation

COVER = size([(128, -190), (250, -184), (286, -196), (286, -290), (246, -300), (128, -300), (110, -262)], 'guessed', 'on the block\'s front, toward the transaxle, by the drawing 121130A')
COVER_BOLTS = [(146, -198), (208, -193), (278, -204), (278, -282), (206, -292), (136, -292), (120, -258)]
PCV = Vector((168, -251, 98))


def separator_cover():
    """A ribbed lid on a room in the block's side, where oil drops out of the crankcase's gas."""
    g = Geo()
    place = ENGINE @ toward((0, 0, 82.2), (0, 0, 1), (1, 0, 0))
    slab(g, 'aluminum-cast', fillet([Vector(p) for p in COVER], 10, 3), 6, place, [circle(x, y, 3.4, 14) for x, y in COVER_BOLTS], 1)
    pillow(g, 'aluminum-cast', place, fillet([Vector(p) for p in ((146, -206), (252, -204), (262, -216), (262, -272), (252, -282), (146, -282), (132, -258))], 10, 3), 5, 12, edge=4, draft=2)
    revolve(g, 'aluminum-cast', [(0, 4), (15, 4), (13, 15), (0, 15)], place @ I(PCV.x, PCV.y, 0), 28)
    for a, b in (((134, -198), (278, -282)), ((278, -204), (136, -292))):
        a, b = Vector(a), Vector(b)
        way = (b - a).normalized()
        box(rib := Geo(), 'aluminum-cast', 0, (b - a).length, -1.4, 1.4, 5, 13.4, 0.8)
        g.put(rib, place @ I(a.x, a.y, 0) @ Matrix.Rotation(math.atan2(way.y, way.x), 4, 'Z'))
    return g


def crankcase_valve():
    """The PCV valve: screwed in, with a spring-loaded cone inside that lets more gas pass when the engine works, and little at idle."""
    place = toward(PCV, (0, 0.18, 1), (1, 0, 0))
    g = revolve(Geo(), BARE, [(4, -10), (7.6, -10), (8, -9), (8, 0), (10, 0), (10, 1.4), (4, 1.4)], place, 28)
    lathe(g, BARE, [(10.4, 1.4), (10.4, 8), (9.2, 9)], place, 6)
    revolve(g, BARE, [(3.4, 8), (7, 8), (7, 13), (6, 14), (6, 24), (6.8, 26), (6.8, 28), (5.8, 32), (3.4, 32)], place, 24)
    return g


# ---------------------------------------------------------------- Sensors


def vacuum_sensor():
    """It measures the pressure in the manifold: a flat black block with two feet, a nose in the manifold's room, and its plug."""
    g = Geo()
    place = MAP_AT
    slab(g, BLACK, fillet([Vector(p) for p in ((-24, -6), (-13, -13), (13, -13), (24, -6), (24, 6), (13, 13), (-13, 13), (-24, 6))], 4, 2), 9, place, [circle(s * 18, 0, 3.2, 14) for s in (1, -1)], 0.8)
    for s in (1, -1):
        revolve(g, 'copper', [(3.1, -0.2), (4.6, -0.2), (4.6, 9.2), (3.1, 9.2)], place @ I(s * 18), 16)
    slab(g, BLACK, fillet([Vector(p) for p in ((-10, -10), (10, -10), (10, 10), (-10, 10))], 3, 2), 6, place @ I(0, 0, 8), (), 1)
    revolve(g, BLACK, [(0, 0.5), (5.4, 0.5), (5.4, -9), (4.6, -10), (4.6, -14), (0, -14)], place, 24)
    socket = place @ toward((0, 9, 7), (0, 1, 0.1), (1, 0, 0))
    slab(g, BLACK, rect(-11, 11, -5.5, 5.5, 2, 3), 22, socket, [rect(-9.2, 9.2, -3.8, 3.8, 1.5, 3)], 0.6)
    g.details.update(['plug', 'molding'])
    return g


MAP_AT = toward((-290, 582.4, 336.6), (0, -0.427, 0.904), (1, 0, 0))

TEMP = Vector((326.7, -121, 12))


def water_sensor():
    """A brass screw with a thin tip in the coolant, and a white plug."""
    place = toward(TEMP + Vector((2, 0, 0)), (1, 0, 0), (0, 0, 1))
    g = revolve(Geo(), 'copper', [(0, -25), (2.6, -25), (3, -24), (3, -13), (5.8, -12), (5.8, 0), (0, 0)], place, 24)
    lathe(g, 'copper', [(11, 0), (11, 8), (9.6, 9)], place, 6)
    revolve(g, 'copper', [(0, 8), (8, 8), (8, 12), (0, 12)], place, 24)
    slab(g, 'plastic-white', fillet([Vector(p) for p in ((-9, -7.5), (9, -7.5), (9, 7.5), (-9, 7.5))], 3, 3), 23, place @ I(0, 0, 11), [fillet([Vector(p) for p in ((-7, -5.6), (7, -5.6), (7, 5.6), (-7, 5.6))], 2, 3)], 0.6)
    g.details.update(['plug'])
    return g


# ---------------------------------------------------------------- Bits


def hanger():
    """A hook of thick sheet on the head's front corner, that a crane lifts the engine by."""
    g = Geo()
    place = ENGINE @ toward((HANGER.x, HANGER.y, HANGER.z), (0, 0, 1), (1, 0, 0))
    hook = [(-13, -12), (13, -12), (12, 20), (18, 32), (18, 46), (8, 57), (-8, 59), (-19, 52), (-19, 41), (-10, 41), (-7, 48), (3, 47), (8, 41), (7, 34), (-4, 24), (-12, 14)]
    slab(g, 'steel-galvanized', fillet([Vector(p) for p in hook], 4, 3), 4.5, place, [circle(0, 0, 5.3, 20)], 0.8)
    revolve(g, 'steel-galvanized', [(5.3, -HANGER_POST), (9, -HANGER_POST), (9, 0.2), (5.3, 0.2)], place, 24)
    return g


HANGER = Vector((-38, -58, 147))
HANGER_POST = size(32, 'guessed', 'how far it stands off the head, so that it clears the camshafts\' housing')


def pad(low, high, mat='foam'):
    return box(Geo(), mat, low[0], high[0], low[1], high[1], low[2], high[2], 1.5)


def ecu_bracket():
    """A small bent sheet that the engine's computer is bolted to."""
    g = Geo()
    x, y, z = ECU_AT
    m = 'steel-galvanized'
    slab(g, m, fillet([Vector(p) for p in ((-26, -14), (26, -14), (26, 14), (12, 20), (-12, 20), (-26, 14))], 4, 2), 1.8, toward((x, y, z), (-1, 0, 0), (0, 0, 1)), [circle(-17, 0, 3.4, 14), circle(17, 0, 3.4, 14)], 0.4)
    slab(g, m, fillet([Vector(p) for p in ((-26, 0), (26, 0), (20, 34), (-8, 34))], 4, 2), 1.8, toward((x, y - 13, z), (0, -1, 0), (0, 0, 1)), [circle(6, 24, 3.4, 14)], 0.4)
    slab(g, m, rect(-10, 10, 0, 16, 2), 1.8, toward((x - 33, y - 14, z + 6), (-1, 0, 0), (0, 0, 1)), [circle(0, 9, 3.2, 14)], 0.4)
    g.details.update(['pressing'])
    return g


ECU_AT = size(Vector((575, 668, 112)), 'guessed', 'in the bay\'s left rear corner, by the drawing 84F644A: ± 100')


def build():
    begin((0, 0, 0))
    root = 'engine-outside'
    node(root)
    part('fuel-rail', root, ENGINE @ on_axis(9, 131), rail(), out=[0, 0.12, 0.14])
    first, ring_, foot = injector(), injector_ring(), injector_seat()
    away = lambda x: Matrix.Translation(ENGINE.to_3x3() @ Vector((x, 0, 0)))
    for k, x in enumerate(CYL, 1):
        shift = away(x)
        part(f'fuel-injector-{k}', root, ENGINE @ on_axis(0, x), Geo().put(first, shift), out=[0, 0.07, 0.08])
        part(f'fuel-injector-ring-{k}', f'fuel-injector-{k}', ENGINE @ on_axis(-4, x), Geo().put(ring_, shift), out=[0, 0.02, 0.02])
        part(f'fuel-injector-seat-{k}', root, ENGINE @ on_axis(-70, x), Geo().put(foot, shift), out=[0, 0.03, 0.035])
    for k, x in enumerate(RAIL['ears'], 1):
        part(f'fuel-rail-spacer-{k}', root, ENGINE @ on_axis(-10, x, RAIL['out']), Geo().put(rail_spacer(), away(x - RAIL['ears'][0])), out=[0, 0.07, 0.08])
    way = ENGINE.to_3x3() @ OUT
    bolts('fuel-rail-bolt', root, [ENGINE @ on_axis(2.8, x, RAIL['out']) for x in RAIL['ears']], way, 'bolt-91551l0845', way=[0, 0.2, 0.22])
    part('fuel-hose', root, FUEL[5], fuel_hose(), out=[0.12, 0.04, 0])
    way = (FUEL[-1] - FUEL[-2]).normalized()
    part('fuel-hose-lock-rear', root, FUEL[-1], joint_lock(FUEL[-1], way, 13), out=[0.16, 0.04, 0])
    way = (FUEL[0] - FUEL[1]).normalized()
    part('fuel-hose-lock-front', root, FUEL[0], joint_lock(FUEL[0], way, 13), out=[0.16, 0.04, 0.02])
    line = spline(FUEL, 6)
    third = len(line) // 5
    part('fuel-hose-sleeve-front', root, line[third], sleeve(line[third - 7:third + 7], 9.7), out=[0.16, 0.06, 0])
    part('fuel-hose-sleeve-rear', root, line[-3 * third // 2], sleeve(line[-3 * third // 2 - 9:-3 * third // 2 + 9], 9.7), out=[0.16, 0.06, 0])

    part('vapor-valve', root, VALVE, purge_valve(), out=[0.1, 0.02, 0.1])
    part('vapor-valve-bracket', root, VALVE + Vector((-18, 20, 0)), purge_bracket(), out=[0.06, 0.06, 0.1])
    part('vapor-pipe', root, VAPOR_PIPE[3], vapor_pipe(), out=[0.06, 0.12, 0])
    bolts('vapor-pipe-bolt', root, [(74, 826.4, 150)], (0, 1, 0), 'bolt-9167180820', way=[0.06, 0.18, 0])
    for name, (points, outer, wall, clamp) in ROUTES.items():
        part(name, root, points[len(points) // 2], hose(Geo(), points, outer, wall, step=5), out=[0.1, 0.06, 0.08] if not name.startswith('throttle') else [0, 0.05, 0.16])
        clamps(f'{name}-clamp', root, points, clamp, 7)

    part('crankcase-separator-cover', root, ENGINE @ Vector((200, -245, 84)), separator_cover(), out=[0, 0, 0.14])
    bolts('crankcase-separator-cover-bolt', root, [ENGINE @ Vector((x, y, 88.3)) for x, y in COVER_BOLTS], ENGINE.to_3x3() @ Vector((0, 0, 1)), 'bolt-9155180620', way=[0, 0, 0.2])
    screwed('crankcase-valve', root, PCV, (0, 0.18, 1), crankcase_valve(), under=ENGINE, out=[0, 0.02, 0.2])

    part('manifold-pressure-sensor', root, MAP_AT.translation, vacuum_sensor(), out=[0, -0.05, 0.12])
    bolts('manifold-pressure-sensor-bolt', root, [MAP_AT @ Vector((18, 0, 9.2))], (0, -0.427, 0.904), 'bolt-9155180616', way=[0, -0.09, 0.16])
    screwed('coolant-temperature-sensor', root, TEMP, (1, 0, 0), water_sensor(), under=ENGINE, out=[0.12, 0, 0])
    part('coolant-temperature-sensor-gasket', root, ENGINE @ TEMP, revolve(Geo(), ALU, [(6, 0), (10, 0), (10, 2), (6, 2)], ENGINE @ toward(TEMP, (1, 0, 0)), 24), out=[0.07, 0, 0])

    part('engine-hanger', root, ENGINE @ HANGER, hanger(), out=[-0.02, 0.1, 0.1])
    bolts('engine-hanger-bolt', root, [ENGINE @ (HANGER + Vector((0, 0, 4.6)))], ENGINE.to_3x3() @ Vector((0, 0, 1)), 'bolt-9155281050', way=[-0.02, 0.1, 0.18])
    # Under the engine cover's three studs.
    for k, at in enumerate(STUDS, 1):
        part(f'engine-cover-cushion-{k}', root, at, revolve(Geo(), RUB, [(4.9, 0), (9, 0), (10, 1), (10, 3), (7.4, 4), (7.4, 9), (9.6, 10), (9.6, 12), (4.9, 12)], toward(at, STUD_WAY), 24), out=[0, 0.1, 0])
    part('head-cover-bolt-washer', root, LONG_BOLT, revolve(Geo(), BARE, [(3.2, -2.2), (7, -2.2), (7, 0), (3.2, 0)], toward(LONG_BOLT, STUD_WAY), 24), out=[0, 0.08, 0])
    part('radiator-drain-ring', root, DRAIN, revolve(Geo(), RUB, [(4.4 + 1.2 + 1.2 * math.cos(a), 1.2 * math.sin(a)) for a in [2 * math.pi * k / 10 for k in range(10)]], toward(DRAIN, (0, 0, -1)), 24), out=[0, -0.05, -0.05])
    part('coolant-tank-grommet', root, TANK_FOOT, revolve(Geo(), RUB, [(5, -8), (9, -8), (12, -6), (12, -2.4), (9.6, -2), (9.6, 0), (13, 0.4), (13, 3), (5, 3)], toward(TANK_FOOT, (0, 1, 0)), 24), out=[-0.1, -0.06, 0])
    for k, (low, high) in enumerate(FOAM, 1):
        part(f'radiator-foam-{k}', root, (Vector(low) + Vector(high)) / 2, pad(low, high), out=FOAM_OUT[k - 1])
    part('engine-computer-bracket', root, ECU_AT, ecu_bracket(), out=[0, 0.12, 0])


STUD_WAY = Vector((0, 0.9715, -0.2372))
STUDS = [Vector((x, y - 25, z - 1370)) + STUD_WAY * 3.5 for x, y, z in ((-37, 834.5, 1475.5), (-300, 850, 1595.4), (77, 843.5, 1569.4))]
LONG_BOLT = Vector((-219, 796, 91))
DRAIN = Vector((326, 248, 584))
TANK_FOOT = size(Vector((-600, 617, 222)), 'guessed', 'below the tank\'s bottom')
# Foam between radiator, frame, and body, so that air can't take the way around the core.
FOAM = size([((-330, 664, 640), (330, 676, 648)), ((-150, 208, 596), (-30, 218, 624)), ((-374, 300, 590), (-366, 420, 612)), ((300, 664, 652), (324, 684, 664))], 'guessed', 'by the drawing 166330I, which only says which side')
FOAM_OUT = [[0, 0.2, 0.05], [0, -0.1, 0.05], [-0.1, 0, 0.05], [0.05, 0.2, 0.1]]

PORTS = {
    'vapor-hose-front': ('vapor-valve', 'vapor-pipe'), 'vapor-hose-rear': ('vapor-pipe',), 'vapor-hose-manifold': ('vapor-valve', 'intake-manifold'),
    'crankcase-valve-hose': ('look-crankcase-valve', 'intake-manifold'), 'throttle-water-hose-1': ('throttle-body', 'cylinder-head'), 'throttle-water-hose-2': ('throttle-body', 'egr-cooler'),
}
MEANT = [
    ('fuel-rail$', 'fuel-injector-'), ('fuel-injector-', 'fuel-injector-'), ('fuel-injector-seat-', 'cylinder-head$'), ('fuel-injector-', 'cylinder-head$'), ('fuel-rail-spacer-', 'fuel-rail$'), ('fuel-rail-bolt', 'fuel-rail'), ('fuel-rail-bolt', 'camshaft-housing$'), ('fuel-rail-bolt', 'cylinder-head$'), ('fuel-rail-spacer-', 'camshaft-housing$'),
    ('fuel-hose', 'fuel-hose'), ('fuel-hose$', 'fuel-rail$'), ('fuel-hose$', 'fuel-main-line'), ('vapor-hose-rear', 'fuel-vapor-line'),
    ('vapor-valve$', 'vapor-valve-bracket'), ('vapor-pipe-bolt', 'vapor-pipe$'), ('vapor-pipe-bolt', 'head-cover$'), ('vapor-valve-bracket', 'intake-manifold$'),
    *((one, f'{port}$') for name, ports in PORTS.items() for one in (name, f'{name}-clamp') for port in ports if port != 'throttle-body'), *((f'{name}-clamp', f'{name}$') for name in PORTS),
    ('look-crankcase-valve', 'crankcase-valve-hose'), ('look-crankcase-valve', 'crankcase-separator-cover'), ('crankcase-separator-cover-bolt', 'crankcase-separator-cover'), ('crankcase-separator-cover-bolt', 'cylinder-block'), ('crankcase-separator-cover$', 'cylinder-block'), ('look-crankcase-valve', 'cylinder-block'),
    ('manifold-pressure-sensor', 'intake-manifold$'), ('manifold-pressure-sensor-bolt', 'manifold-pressure-sensor'), ('look-coolant-temperature-sensor', 'cylinder-head$'), ('coolant-temperature-sensor-gasket', 'cylinder-head$'), ('look-coolant-temperature-sensor', 'coolant-temperature-sensor-gasket'),
    ('engine-hanger', 'cylinder-head$'), ('engine-hanger-bolt', 'engine-hanger'), ('engine-hanger', 'camshaft-housing$'), ('engine-hanger-bolt', 'cylinder-head$'), ('engine-hanger-bolt', 'camshaft-housing$'),
    ('engine-cover-cushion-', 'engine-cover'), ('engine-cover-cushion-', 'look-engine-cover-stud'), ('head-cover-bolt-washer', 'head-cover'), ('radiator-drain-ring', 'radiator$'), ('radiator-drain-ring', 'look-radiator-drain-cock'), ('coolant-tank-grommet', 'coolant-tank$'), ('radiator-foam-', 'radiator'),
]

if __name__ == '__main__':
    build()
    from engine import PLACE  # noqa: E402
    # The middles of the hoses that carry fuel and vapor, in the car's millimeters, for the test in blender/leak-systems.mjs.
    car = lambda points: [[round(p.x, 1), round(p.y + PLACE['lift'], 1), round(p.z - PLACE['axle'] - PLACE.get('back', 0), 1)] for p in points]
    ways = {**{f'injector-{k}': car([ENGINE @ on_axis(8, x), ENGINE @ on_axis(-20, x), ENGINE @ on_axis(-68, x)]) for k, x in enumerate(CYL, 1)}, 'fuel-hose': car(spline(FUEL, 10)), 'fuel-rail-pipe': car(spline([ENGINE @ Vector((RAIL['x'][1] - 20, *on_axis(9)[1:])), *PIPE], 6)), 'vapor-pipe': car(spline(VAPOR_PIPE, 10)),
            'vapor-valve': car(spline(VALVE_WAY[::-1], 4)), **{name: car(spline(ROUTES[name][0], 4)) for name in ('vapor-hose-front', 'vapor-hose-rear', 'vapor-hose-manifold')}}
    with open(os.path.join(HERE, 'ways.json'), 'w', encoding='utf8') as out:
        json.dump(ways, out, separators=(',', ':'))
        out.write('\n')
    finish(os.path.join(HERE, 'engine-outside.glb'))
