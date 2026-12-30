"""
The way of the air into a Prius Plus' engine (ZVW40): inlet with its silencer box, air box with filter and air flow sensor, hoses, throttle,
intake manifold, and what leads exhaust gas back into it: valve, cooler, and pipe.

    blender/make.sh intake

In the bay's millimeters (blender/bay.py). `AIR` is the air box's own frame, tilted forward by 16 degrees: x to the car's left, y to the
rear, z up out of the filter, 0 in the middle of the seam. `ENGINE` is the engine's.
"""
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
from bay import ENGINE, bolts, clamps, drum, hose, inside_out, mount, neck, part, pillow, plug, rod, spout, stack, tab, toward, vessel
from kit import Geo, begin, box, carve, cast, circle, fillet, finish, frame, lathe, loft, node, rect, revolve, shrink, size, slab, spline, tube

BLACK, GRAIN, ALU = 'plastic-black', 'plastic-black-grained', 'aluminum-cast'


def I(x=0, y=0, z=0):
    return Matrix.Translation((x, y, z))


SLOPE = size(16, 'measured', 'the seam of the air box, in the scan')
AIR = toward((24, 773.5, 415), (0, math.cos(math.radians(SLOPE)), math.sin(math.radians(SLOPE))), (1, 0, 0))
FLANGE = size({'x': 100, 'y': 113}, 'measured', 'half the seam, in the scan')
LID = size({'x': (-81, 71), 'rear': 76, 'front': -100, 'high': 61, 'low': 40}, 'measured', 'the lid\'s raised part, in the scan')
FILTER = size({'wide': 187, 'long': 221, 'high': 39}, 'published', 'febi 183995 and Herth+Buss J1322113')
DUCT = size({'y': 45, 'z': 30, 'r': 33}, 'measured', 'the lid\'s outlet: 63 across inside, in the scan')


def sheared(low, high, y0, y1):
    """A frame on the air box whose heights slope from `low` at y0 to `high` at y1, for z = 1."""
    slope = (high - low) / (y1 - y0)
    m = Matrix.Identity(4)
    m[2][1] = slope
    m[2][3] = low - slope * y0
    return AIR @ m


# ---------------------------------------------------------------- The air box


def lid():
    g = Geo()
    fx, fy = FLANGE['x'], FLANGE['y']
    top = sheared(LID['low'], LID['high'], LID['front'], LID['rear'])
    x0, x1 = LID['x']
    outline = fillet([(x0, LID['front']), (x1, LID['front']), (x1, LID['rear']), (x0, LID['rear'])], 13, 5)
    low = [AIR @ Vector((p.x * 1.02, p.y * 1.02, 8)) for p in outline]
    rows = [low] + [[top @ Vector((p.x, p.y, z)) for p in (shrink(outline, by) if by else outline)] for by, z in ((0, -9), (1, -5), (3.5, -2), (8, 0))]
    loft(g, GRAIN, rows, (False, True))
    g.put(inside_out(loft(Geo(), BLACK, [[AIR @ Vector((p.x, p.y, 3)) for p in shrink(outline, 2.5)]] + [[top @ Vector((p.x, p.y, z - 2.5)) for p in shrink(outline, by + 2.5)] for by, z in ((0, -9), (8, 0))], (False, True))), I())
    # The tube that runs along its rear and out to the right.
    y, z, r = DUCT['y'], DUCT['z'], DUCT['r']
    way = toward((62, 0, 0), (-1, 0, 0), (0, 1, 0))
    line = lambda x, by, sink=0: [AIR @ Vector((x, y + (r - by) * math.cos(t), z - sink + (r - by) * math.sin(t))) for t in (2 * math.pi * k / 28 for k in range(28))]
    loft(g, GRAIN, [line(66, 14), line(60, 4), line(52, 0), line(-104, 0)], (True, False))
    loft(g, BLACK, [line(-104, 0), line(-106, 1), line(-137, 1), line(-138, 2), line(-138, 3.5), line(-100, 3.5), line(-60, 4)], (False, True))
    loft(g, BLACK, [line(-124, 1), line(-125, -1.2), line(-128, -1.2), line(-129, 1)], (False, False))
    # The rim, with stiffening webs all around it.
    slab(g, BLACK, rect(-fx, fx, -fy, fy, 7), 6, AIR @ I(0, 0, 1.5), [rect(x0 + 3, x1 - 3, LID['front'] + 3, LID['rear'] - 3, 10)], bevel=0.8)
    loft(g, BLACK, [[AIR @ Vector((p.x, p.y, h)) for p in rect(-fx + by, fx - by, -fy + by, fy - by, 7)] for by, h in ((0, 7), (0, 15), (2.4, 15), (2.4, 7.5))], (False, False))
    for k in range(6):
        for side, edge in ((-1, x0), (1, x1)):
            at = -88 + k * 32
            slab(g, BLACK, [(0, 0), (abs(side * fx - edge) - 1, 0), (0, 24 + k * 2)], 1.8, AIR @ frame((edge, at + 0.9, 7), (side, 0, 0), (0, 0, 1)), bevel=0.2)
    for k in range(5):
        x = x0 + 14 + k * 31
        slab(g, BLACK, [(0, 0), (12, 0), (0, 24)], 1.8, AIR @ frame((x, LID['front'], 7), (0, -1, 0), (0, 0, 1)), bevel=0.2)
        slab(g, BLACK, [(0, 0), (34, 0), (0, 34)], 1.8, AIR @ frame((x, LID['rear'] - 1, 7), (0, 1, 0), (0, 0, 1)), bevel=0.2)
    # Three tongues at the rear that hook into the case, and the seat of the sensor.
    for x in (-72, 0, 72):
        box(hook := Geo(), BLACK, x - 9, x + 9, fy - 3, fy + 9, 2, 9, 1)
        box(hook, BLACK, x - 7, x + 7, fy + 5, fy + 9, -9, 4, 1)
        g.put(hook, AIR)
    slab(g, BLACK, fillet([(-118, -16), (-76, -16), (-76, 16), (-118, 16)], 5), 8, AIR @ toward((0, y + r - 5, z), (0, 1, 0), (1, 0, 0)), [circle(-97, 0, 11, 20)], bevel=0.8)
    return g


def case():
    """The lower half: shallow at the rear, and a deep funnel in front, with the inlet's spigot on its right."""
    g = Geo()
    fx, fy = FLANGE['x'], FLANGE['y']
    slab(g, BLACK, rect(-fx, fx, -fy, fy, 7), 6, AIR @ I(0, 0, -7), [rect(-fx + 9, fx - 9, -fy + 9, fy - 9, 6)], bevel=0.8)
    # A shallow tray, and a deep funnel below its front half. Each has an inner wall too, since one looks into it with the filter out.
    tray, funnel = rect(-fx + 6, fx - 6, -fy + 6, fy - 6, 9, 4), rect(-fx + 6, fx - 10, -fy + 6, -12, 12, 5)
    ring = lambda line, by, z, lean=0: [AIR @ Vector((p.x + lean, p.y, z)) for p in (shrink(line, by) if by else line)]
    loft(g, BLACK, [ring(tray, 0, -7), ring(tray, 1, -28), ring(tray, 4, -33), ring(tray, 9, -35)], (False, True))
    down = ((0.5, -20, 0), (4, -70, 0), (14, -120, -5), (20, -150, -8), (24, -160, -9), (31, -164, -9))
    loft(g, BLACK, [ring(funnel, by, z, lean) for by, z, lean in down], (False, True))
    thick = 2.6
    floor = [p for p in shrink(tray, thick + 1)]
    g.put(inside_out(loft(Geo(), BLACK, [ring(tray, thick, -1), ring(tray, thick + 1, -30)], (False, False))), I())
    slab(g, BLACK, floor, 1.2, AIR @ I(0, 0, -31.5), [shrink(funnel, thick + 3)], bevel=0.3)
    g.put(inside_out(loft(Geo(), BLACK, [ring(funnel, thick + 3, -30.5), *[ring(funnel, by + thick, z + thick, lean) for by, z, lean in down[1:]]], (False, True))), I())
    for k in range(7):
        x = -84 + 28 * k
        slab(g, BLACK, [(0, 0), (11, 0), (0, -22)], 1.8, AIR @ frame((x, -fy + 6, -7), (0, -1, 0), (0, 0, 1)), bevel=0.2)
    way = INLET[-1] - INLET[-2]
    start = Vector(INLET[-1])
    revolve(g, BLACK, [(38.5, -13), (41, -13), (41, 60), (38.5, 60)], toward(start, way), 36)
    # Catches for the two clips, the rear hooks, three ears, and the long arm to the rear left.
    for side in (1, -1):
        box(catch := Geo(), BLACK, *sorted((side * fx, side * (fx + 6))), CLIP_Y - 11, CLIP_Y + 11, -14, -5, 1)
        g.put(catch, AIR)
    for x in (-72, 0, 72):
        box(eye := Geo(), BLACK, x - 13, x + 13, fy, fy + 14, -9, -4, 1)
        g.put(eye, AIR)
    for at, along, long in zip(FEET, ((-1, 0, 0), (0, 0, -1), (0, 0.2, 1)), (24, 18, 82)):
        tab(g, BLACK, at, (0, 1, 0), along, long, 24, 7, 7, 15)
    box(g, BLACK, FEET[2][0] - 12, FEET[2][0] - 9, FEET[2][1] - 14, FEET[2][1] + 4, FEET[2][2], FEET[2][2] + 78, 0.8)
    box(g, BLACK, FEET[2][0] + 9, FEET[2][0] + 12, FEET[2][1] - 14, FEET[2][1] + 4, FEET[2][2], FEET[2][2] + 78, 0.8)
    drum(g, 'rubber', (6, 590, 470), (0, 1, 0), 9, 22)
    return g


CLIP_Y = -62
FEET = size([(126, 734, 480), (-30, 736, 536), (92, 760, 232)], 'guessed', 'three ears of the case. The long one to the rear is in two photos')


def clip(side):
    """A spring clip of steel, that swings on the case and snaps over the lid's rim. In the air box's frame, 0 at its hinge."""
    g = Geo()
    m = 'steel-bare'
    x = lambda v: side * v
    line = [(0, 0), (4, 4), (4.5, 14), (1.5, 23), (-4, 26.5), (-8, 25), (-7, 28.5), (-1, 31), (7, 38), (9, 47)]
    rows = [[Vector((x(a), y, b)) for y in (-8, 8)] for a, b in line]
    verts = [p for row in rows for p in row]
    g.add(verts, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(rows) - 1)], 'steel-galvanized', sharp=35)
    lathe(g, m, [(0.01, -10), (1.8, -10), (1.8, 10), (0.01, 10)], toward((0, 0, 0), (0, 1, 0)), 10)
    return Geo().put(g, AIR @ I(side * (FLANGE['x'] + 5), CLIP_Y, -9))


def element():
    """The paper filter: folds across a frame of foam."""
    g = Geo()
    w, l, h = FILTER['wide'] / 2, FILTER['long'] / 2, FILTER['high']
    slab(g, 'foam', rect(-w, w, -l, l, 5), 7.5, AIR @ I(0, 0, -5.5), [rect(-w + 11, w - 11, -l + 11, l - 11, 3)], bevel=1.5)
    folds = 68
    long = l - 11.5
    verts = [AIR @ Vector((x, -long + 2 * long * k / folds, 1 if k % 2 else 2 - h)) for k in range(folds + 1) for x in (-w + 11.5, w - 11.5)]
    g.add(verts, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(folds)], 'paper-filter', sharp=10)
    g.add(verts, [(2 * k + 2, 2 * k + 3, 2 * k + 1, 2 * k) for k in range(folds)], 'paper-filter', sharp=10)
    for x in (-w + 11.5, w - 11.5):
        box(edge := Geo(), 'foam', x - 1, x + 1, -long, long, 2 - h, 1, 0.4)
        g.put(edge, AIR)
    return g


def sensor():
    """The air flow sensor: its probe hangs in the lid's tube, a flat black head is outside."""
    g = Geo()
    place = AIR @ toward((-97, DUCT['y'] + DUCT['r'] + 3, DUCT['z']), (0, 1, 0), (1, 0, 0))
    slab(g, BLACK, fillet([(-15, -17), (15, -17), (15, 19), (-15, 19)], 4), 14, place, bevel=1.2)
    lathe(g, BLACK, [(10.8, -12), (10.8, 0)], place, 24)
    box(probe := Geo(), BLACK, -7, 7, -6, 6, -38, -10, 1)
    box(probe, 'steel-bare', -2, 2, -1, 1, -46, -37, 0.4)
    box(probe, BLACK, -7, -4, -6, 6, -56, -37, 0.6)
    g.put(probe, place)
    for s in (1, -1):
        slab(g, 'steel-galvanized', fillet([(-6, 0), (6, 0), (6, 17), (-6, 17)], 5), 1.6, place @ I(s * 20, s * 9 - 8, 0), [circle(0, 9, 2.4, 10)], bevel=0.3)
    plug(g, place @ Vector((0, -17, 7)), place.to_3x3() @ Vector((0, -1, 0)), place.to_3x3() @ Vector((0, 0, 1)), 20, 13, 26, 5)
    return g


SENSOR = AIR @ toward((-97, DUCT['y'] + DUCT['r'] + 3, DUCT['z']), (0, 1, 0), (1, 0, 0))


# ---------------------------------------------------------------- From the air box to the throttle

THROTTLE = size((-163, 576, 434), 'guessed', 'below the small silencer, where the manifold\'s arm ends: no photo shows it in place')


def duct(points, radii, mat, wall=3.5, n=28, extra=0):
    """A wide hose with a radius at each point."""
    g = Geo()
    line = spline([Vector(p) for p in points], 6)
    total = len(line) - 1
    side = Vector((0, 1, 0))
    outer, inner = [], []
    for i, p in enumerate(line):
        way = (line[min(i + 1, total)] - line[max(0, i - 1)]).normalized()
        side = (side - way * side.dot(way)).normalized()
        up = way.cross(side)
        t = i / total * (len(radii) - 1)
        k = min(int(t), len(radii) - 2)
        r = radii[k] + (radii[k + 1] - radii[k]) * (t - k)
        for rows, by in ((outer, 0), (inner, wall)):
            rows.append([p + (side * math.cos(2 * math.pi * j / n) + up * math.sin(2 * math.pi * j / n)) * (r - by) for j in range(n)])
    loft(g, mat, [*inner[::-1], *outer, inner[-1]], (False, False))
    return g


_exit = AIR @ Vector((-112, DUCT['y'], DUCT['z']))
_way = (AIR.to_3x3() @ Vector((-1, 0, 0))).normalized()
ELBOW = [_exit, _exit + _way * 24, Vector((-150, 822, 374)), Vector((-165, 804, 386)), Vector((-166, 782, 404)), Vector((-164, 764, 416))]


def elbow():
    """The rubber elbow (17881), with two rings for its clamps and the stub for the crankcase's hose."""
    g = duct(ELBOW, [37.5, 37, 37.5, 37.5, 37, 36.5], 'rubber')
    for at, way in ((ELBOW[1] - _way * 2, _way), (ELBOW[-1], ELBOW[-2] - ELBOW[-1])):
        revolve(g, 'rubber', [(36.5, -1), (40, 0), (40, 3), (36.5, 4)], toward(at, way), 36)
    spout(g, 'rubber', (-176, 818, 366), (-0.05, 0.5, -0.9), 27, 19, 36, 0.5)
    spout(g, BLACK, (-178, 832, 336), (-0.05, 0.4, -0.95), 18, 13, 34)
    return g


def silencer():
    """The small black box in the way down (17894)."""
    g = duct([(-164, 768, 415), (-164, 744, 424), (-163, 720, 430), (-163, 700, 434)], [33, 34, 34, 33], BLACK, 3)
    pillow(g, GRAIN, toward((0, 0, 0), (0, 1, 0), (1, 0, 0)), fillet([(-150, -486), (-92, -486), (-92, -432), (-150, -432)], 10), 734, 814, edge=8, foot=6)
    box(g, BLACK, -152, -120, 726, 772, 424, 462, 3, 2)
    return g


def lower_hose():
    """The rubber hose down to the throttle (17882), with one fold so that engine and air box can move."""
    g = duct([(-163, 706, 433), (-163, 690, 434), (-163, 678, 434), (-163, 660, 434), (-163, 626, 434)], [36, 36, 36, 36, 36], 'rubber')
    for y, r in ((664, 40.5), (655, 40.5)):
        revolve(g, 'rubber', [(35, -5), (r - 1, -3), (r, 0), (r - 1, 3), (35, 5)], toward((-163, y, 434), (0, 1, 0)), 36)
    return g


def band(at, way, r, screw_way):
    """A worm clamp of two wires with a screw, as on the hoses of the air box."""
    g = Geo()
    place = toward(at, way, screw_way)
    for z in (-3.4, 3.4):
        revolve(g, 'steel-galvanized', [(r, z - 1.2), (r + 2.4, z - 1.2), (r + 2.4, z + 1.2), (r, z + 1.2)], place, 40, start=9, end=351)
    for s in (1, -1):
        box(ear := Geo(), 'steel-galvanized', r, r + 13, *sorted((s * 6, s * 8)), -6, 6, 0.4)
        g.put(ear, place)
    along = place @ frame((r + 8, 0, 0), (1, 0, 0), (0, 0, 1))
    lathe(g, 'steel-bare', [(0.01, -20), (2.6, -20), (2.6, 14), (0.01, 14)], along, 10)
    lathe(g, 'steel-zinc-plated', [(6, 8), (6, 13), (4.8, 14)], along, 6)
    return g


def throttle():
    """The throttle body: an aluminum ring with its motor and gears under a black cover in front."""
    x, y, z = THROTTLE
    up = toward(THROTTLE, (0, 1, 0), (1, 0, 0))
    shapes = [
        lathe(Geo(), ALU, [(0.01, 0), (39, 0), (39, 44), (0.01, 44)], up, 40), lathe(Geo(), ALU, [(0.01, 40), (32, 40), (32, 64), (0.01, 64)], up, 40),
        pillow(Geo(), ALU, up, fillet([(-42, -40), (42, -40), (42, 40), (-42, 40)], 13), 0, 10, edge=0),
        pillow(Geo(), ALU, up, fillet([(-46, -44), (66, -44), (66, -24), (-46, -24)], 8), 2, 52, edge=0),
        pillow(Geo(), ALU, up, fillet([(28, -40), (62, -40), (62, 26), (28, 26)], 12), 6, 46, edge=0),
        drum(Geo(), ALU, (x - 34, y + 26, z + 4), (-1, 0, 0), 13, 18)
    ]
    for a, b in ((-34, -32), (34, -32), (34, 32), (-34, 32)):
        shapes.append(lathe(Geo(), ALU, [(0.01, 0), (8.5, 0), (7.5, 26), (0.01, 26)], up @ I(a, b, 0), 16))
    cuts = [lathe(Geo(), ALU, [(0.01, -6), (28, -6), (28, 80), (0.01, 80)], up, 40)]
    g = cast(Geo(), ALU, shapes, 7000, cuts, voxel=1.4, soften=3)
    revolve(g, 'aluminum-machined', [(27.4, 1), (28.4, 1), (28.4, 63), (27.4, 63)], up, 48)
    face = toward((x, y, z + 44), (0, 0, 1), (1, 0, 0))
    pillow(g, BLACK, face, fillet([(-48, 0), (68, 0), (68, 40), (48, 54), (-30, 54), (-48, 40)], [8, 8, 10, 14, 14, 10]), 0, 15, edge=3)
    revolve(g, BLACK, [(16, 14), (22, 14), (22, 17), (16, 17)], face @ I(-22, 27, 0), 28)
    for k in range(10):
        t = 2 * math.pi * k / 10
        box(rib := Geo(), BLACK, 22, 27, -0.8, 0.8, 13, 16.5, 0.3)
        g.put(rib, face @ I(-22, 27, 0) @ Matrix.Rotation(t, 4, 'Z'))
    plug(g, (x + 40, y + 50, z + 52), (0, 1, 0), (0, 0, 1), 34, 13, 20, 0)
    for at, way in (((x + 40, y + 44, z - 4), (0.2, 1, -0.2)), ((x + 60, y + 30, z - 14), (1, 0.2, 0))):
        spout(g, 'aluminum-machined', at, way, 10.5, 7, 28, 0.6)
    drum(g, 'steel-bare', (x - 53, y + 26, z), (1, 0, 0), 5, 3, 0.4, 14)
    return g


def butterfly():
    """The plate and its shaft. At 0 it's nearly closed, 6 degrees open, as without power."""
    g = Geo()
    x, y, z = THROTTLE
    middle = Vector((x, y + 26, z))
    a = math.radians(6)
    place = toward(middle, (0, math.cos(a), math.sin(a)), (1, 0, 0))
    slab(g, 'steel-bare', circle(0, 0, 27.1, 44), 2, place @ I(0, 0, -1), bevel=0.5)
    lathe(g, 'steel-bare', [(0.01, -31), (4.4, -31), (4.4, 31), (0.01, 31)], toward(middle, (1, 0, 0)), 16)
    lathe(g, 'steel-zinc-plated', [(3.4, 0), (3.4, 5), (2.4, 5.8)], place, 14)
    return g


# ---------------------------------------------------------------- The inlet

INLET = [Vector(p) for p in ((-556, 686, 418), (-506, 685, 436), (-434, 686, 464), (-350, 688, 496), (-270, 691, 511), (-200, 694, 513), (-150, 692, 505), (-118, 690, 494), (-96, 688, 484))]
CAVE = size([(-493, 364), (-462, 408), (-315, 474), (-205, 474), (-191, 464), (-228, 362), (-250, 350), (-440, 350)], 'measured', 'the big silencer from above: the scan and one photo')


def inlet():
    """The smooth inlet of cars from 2013 on, with the big black silencer box that hides the manifold."""
    g = duct(INLET, [40, 35, 34, 34, 34, 34, 35, 36, 36], BLACK, 2.5, 32)
    for k, i in enumerate((8, 24, 40, 56)):
        line = spline(INLET, 6)
        revolve(g, BLACK, [(33, -1.5), (36.5, -1.5), (36.5, 1.5), (33, 1.5)], toward(line[i], line[i + 1] - line[i]), 32)
    # The window with felt behind it, that lets sound out.
    line = spline(INLET, 6)
    a, b = line[14], line[26]
    way = (b - a).normalized()
    top = toward((a + b) / 2 + Vector((0, 26, 0)), (0, 1, 0), way)
    slab(g, BLACK, rect(-40, 40, -19, 19, 4), 11, top, [rect(-35 + 24 * k, -14 + 24 * k, y0, y0 + 14, 2) for k in range(3) for y0 in (-16, 2)], bevel=0.6)
    slab(g, 'foam', rect(-36, 36, -17, 17, 3), 8.5, top, bevel=0.3)
    # The seal at the air box.
    revolve(g, 'foam', [(36, -20), (38.4, -20), (38.4, -8), (36, -8)], toward(INLET[-1], INLET[-2] - INLET[-1]) @ I(0, 0, 14), 32)
    up = toward((0, 0, 0), (0, 1, 0), (1, 0, 0))
    outline = fillet([(x, -z) for x, z in CAVE], [22, 30, 30, 16, 14, 20, 16, 20], 5)
    if sum(outline[i - 1].x * outline[i].y - outline[i].x * outline[i - 1].y for i in range(len(outline))) < 0:
        outline.reverse()
    slope = lambda p: 822 + (-p.y - 375) * -0.4 if -p.y > 350 else 832
    rows = [[Vector((p.x, 757, -p.y)) for p in outline], [Vector((p.x, 760, -p.y)) for p in outline]]
    for by, d in ((2, -9), (4, -4), (8, -1), (14, 0)):
        rows.append([Vector((p.x, slope(p) + d, -p.y)) for p in shrink(outline, by)])
    loft(g, GRAIN, rows, (False, True))
    loft(g, BLACK, [[Vector((p.x, y, -p.y)) for p in shrink(outline, by)] for by, y in ((-5, 752), (-5, 758), (0.5, 758.5))], (False, False))
    # Below: shallow, with a deep corner on the car's right.
    foot = lambda p: 742 - 96 / (1 + math.exp((p.x + 400) / 9))
    rows = []
    for by, share in ((-1, 0), (1, 0.1), (4, 0.6), (9, 0.95), (15, 1)):
        rows.append([Vector((p.x, 753 + (foot(p) - 753) * share, -p.y)) for p in shrink(outline, by)])
    loft(g, BLACK, rows, (False, True))
    for at in CAVE_FEET:
        tab(g, BLACK, at, (0, 1, 0), (0, 0, 1), 32, 26, 7, 7, 15)
    # What the coolant hoses' clip is bolted to, behind the clip.
    box(g, BLACK, -336, -308, 730, 753, 452, 472, 2)
    return g


CAVE_FEET = size([(-262, 792, 342), (-452, 768, 336)], 'measured', 'two ears: the left one is in the scan, the other by a photo of a used one')


# ---------------------------------------------------------------- The manifold

PORT = size({'y': -111, 'z': 141, 'high': 30, 'wide': 52}, 'measured', 'the fit of used heads: assemblies/spark-plug-area/photos.mjs')
CYL = [87.5 * k for k in range(4)]
PLENUM = size({'y': 612, 'z': 352, 'r': 41, 'x': (-318, 30)}, 'guessed', 'below the air box, in front of the head')
FACE = ENGINE @ toward((0, PORT['y'], PORT['z']), (0, 0, 1), (1, 0, 0))
MOUNTS = [(-46, 28), (43.75, -30), (131.25, 30), (218.75, -30), (308, 28)]


def manifold():
    g = Geo()
    m = BLACK
    slab(g, m, fillet([(-60, -26), (-40, -42), (300, -42), (322, -20), (322, 40), (-60, 40)], 10), 12, FACE, [rect(x - PORT['wide'] / 2 + 3, x + PORT['wide'] / 2 - 3, -PORT['high'] / 2 + 3, PORT['high'] / 2 - 3, 11) for x in CYL] + [circle(x, y, 4.4, 14) for x, y in MOUNTS], bevel=1)
    n = 24
    for x in CYL:
        start = FACE @ Vector((x, 0, 10))
        car = start.x
        line = spline([start, FACE @ Vector((x, 4, 36)), (car, 712, 312), (car, 698, 342), (car, 668, 364), (car, 636, 366), (car, 614, 352)], 7)
        rows = []
        for i, p in enumerate(line):
            way = (line[min(i + 1, len(line) - 1)] - line[max(0, i - 1)]).normalized()
            side = Vector((1, 0, 0))
            up = way.cross(side).normalized()
            t = min(1, i / 6)
            w, h = 28 + 5 * t, 17 + 5 * t
            rows.append([p + side * w * math.copysign(abs(math.cos(a)) ** 0.7, math.cos(a)) + up * h * math.copysign(abs(math.sin(a)) ** 0.7, math.sin(a)) for a in (2 * math.pi * k / n for k in range(n))])
        loft(g, m, rows, (False, True))
        # Ribs over the hump.
        for i in range(3, len(rows) - 3, 2):
            c = sum(rows[i], Vector()) / n
            way = (line[i + 1] - line[i - 1]).normalized()
            loft(g, m, [[c + (p - c) * k + way * d for p in rows[i]] for k, d in ((0.99, -0.8), (1.11, -0.7), (1.11, 0.7), (0.99, 0.8))], (False, False))
    x0, x1 = PLENUM['x']
    body = toward((x0, PLENUM['y'], PLENUM['z']), (1, 0, 0), (0, 0, 1))
    r = PLENUM['r']
    lathe(g, m, [(0.01, 0), (r - 12, 0), (r - 3, 5), (r, 14), (r, x1 - x0 - 14), (r - 3, x1 - x0 - 5), (r - 12, x1 - x0), (0.01, x1 - x0)], body, 36)
    for k in range(15):
        revolve(g, m, [(r - 1, 0), (r + 3.5, 0.4), (r + 3.5, 1.6), (r - 1, 2)], body @ I(0, 0, 20 + k * 21.5), 36)
    for k in range(9):
        t = math.radians(-60 + 22 * k)
        box(rib := Geo(), m, r - 1, r + 3.5, -0.9, 0.9, 14, x1 - x0 - 14, 0.3)
        g.put(rib, body @ Matrix.Rotation(t, 4, 'Z'))
    # The arm to the throttle: a wide neck that ends in a square flange.
    tx, ty, tz = THROTTLE
    line = spline([(tx, 588, 350), (tx, 564, 380), (tx, 546, 412), (tx, 540, 440)], 6)
    rows = []
    for i, p in enumerate(line):
        t = i / (len(line) - 1)
        a, b = 52 - 14 * t, 32
        way = Vector((0, -0.5 + 0.2 * t, 1)).normalized()
        up = way.cross(Vector((1, 0, 0))).normalized()
        rows.append([p + Vector((1, 0, 0)) * a * math.cos(q) + up * b * math.sin(q) * 0.72 for q in (2 * math.pi * k / 28 for k in range(28))])
    loft(g, m, rows)
    up = toward((tx, ty, tz), (0, 1, 0), (1, 0, 0))
    lathe(g, m, [(0.01, -44), (24, -44), (36, -36), (40, -20), (38, -11)], up, 32)
    slab(g, m, fillet([(-43, -41), (43, -41), (43, 41), (-43, 41)], 12), 11, up @ I(0, 0, -11.5), [circle(0, 0, 28.5, 32), *[circle(a, b, 3.6, 12) for a in (-34, 34) for b in (-32, 32)]], bevel=1)
    # The flange for the exhaust gas on its left end, a nozzle on top for the brakes that this car leaves closed, and one for the crankcase.
    slab(g, m, fillet([(-24, -14), (24, -14), (24, 14), (-24, 14)], 9), 12, toward(EGR[0] - Vector((12, 0, 0)), (1, 0, 0), (0, 0, 1)), [circle(0, 0, 10, 20)], bevel=0.8)
    box(g, m, EGR[0].x - 46, EGR[0].x - 11, EGR[0].y - 13, EGR[0].y + 13, EGR[0].z - 14, EGR[0].z + 14, 4, 2)
    spout(g, m, (-235, 640, 380), (0, 0.6, 0.8), 14, 10, 30)
    return g


def port_seals():
    """The four orange seals between manifold and head."""
    g = Geo()
    for x in CYL:
        w, h = PORT['wide'] / 2 + 1, PORT['high'] / 2 + 1
        slab(g, 'plastic-orange', rect(x - w - 2.4, x + w + 2.4, -h - 2.4, h + 2.4, 14, 6), 2.6, FACE @ I(0, 0, -1.6), [rect(x - w, x + w, -h, h, 12, 6)], bevel=0.7)
    return g


# ---------------------------------------------------------------- Exhaust gas, back into the intake

EGR = [Vector(p) for p in ((62, 706, 306), (78, 710, 303), (92, 728, 280), (106, 737, 252), (120, 749, 222), (130, 755, 196))]
VALVE = size((144, 748, 140.5), 'measured', 'its body and screw in a photo of this car: ± 12')
COOLER = size([(134, 742, 92), (124.2, 677.1, -124.3)], 'guessed', 'behind the valve, toward the exhaust. Its length is by photos, its lean isn\'t known')


def egr_pipe():
    g = Geo()
    hose(g, EGR, 19, 1.4, 'steel-bare', 4, 20)
    for at, way in ((EGR[0], (1, 0, 0)), (EGR[-1], (0.25, 0, -1))):
        place = toward(at, way, (0, 1, 0.2) if at is EGR[-1] else (0, 0, 1))
        slab(g, 'steel-bare', fillet([(-27, -8), (-12, -15), (12, -15), (27, -8), (27, 8), (12, 15), (-12, 15), (-27, 8)], 6), 7, place @ I(0, 0, 0 if at is EGR[0] else -7), [circle(0, 0, 7.9, 20), circle(-19, 0, 3.4, 12), circle(19, 0, 3.4, 12)], bevel=0.7)
    return g


def egr_valve():
    """The valve's aluminum body, with its step motor on the car's left."""
    x, y, z = VALVE
    c = Vector(VALVE)
    shapes = [
        box(Geo(), ALU, x - 28, x + 20, y - 24, y + 20, z - 30, z + 32, 0), drum(Geo(), ALU, c + Vector((-10, 0, 20)), (0, 0, 1), 20, 34),
        drum(Geo(), ALU, c + Vector((0, 0, -20)), (0, -0.05, -1), 22, 24), drum(Geo(), ALU, c + Vector((0, 4, 0)), (1, 0.25, 0), 27, 26),
        pillow(Geo(), ALU, toward(c + Vector((-8, 4, 48)), (0.25, 0, 1), (0, 1, 0)), fillet([(-28, -10), (28, -10), (28, 10), (-28, 10)], 8), 0, 9, edge=0),
        pillow(Geo(), ALU, toward(COOLER[0], (0, 0.28, 0.96), (1, 0.6, 0)), fillet([(-34, -12), (-14, -24), (14, -24), (34, -12), (34, 12), (14, 24), (-14, 24), (-34, 12)], 8), 0, 9, edge=0)
    ]
    for at, way in ((c + Vector((-22, 16, 26)), (0, 1, 0)), (c + Vector((-22, 18, -16)), (0, 1, 0)), (c + Vector((14, -26, -20)), (0.3, -1, 0))):
        shapes.append(drum(Geo(), ALU, at, way, 9, 16))
    g = cast(Geo(), ALU, shapes, 7000, [], voxel=1.4, soften=3)
    way = Vector((1, 0.25, 0)).normalized()
    place = toward(c + Vector((0, 4, 0)) + way * 25.5, way, (0, 0, 1))
    lathe(g, BLACK, [(27, 0), (27, 4), (23.5, 6), (23.5, 32), (20, 36), (9, 36), (9, 38), (0.01, 38)], place, 32)
    slab(g, BLACK, fillet([(-33, -8), (33, -8), (33, 8), (-33, 8)], 8), 4, place, bevel=0.6)
    for s in (1, -1):
        lathe(g, 'steel-zinc-plated', [(5, 4), (5, 5.6), (3.6, 7.4)], place @ I(29 * s, 0, 0), 16)
    plug(g, place @ Vector((-20, 0, 20)), place.to_3x3() @ Vector((-1, 0, 0)), way, 26, 18, 30, 6, 'plastic-gray')
    slab(g, 'steel-galvanized', fillet([(-12, -10), (56, -10), (62, 4), (40, 10), (-12, 10)], 5), 2.4, toward(c + Vector((4, 22, -44)), (0.4, 1, 0), (0, 0.2, -1)), [circle(0, 0, 4, 12)], bevel=0.4)
    return g


PORTS_AT = lambda long: (58, long - 58)  # along the cooler, where the heater's two hoses go on


def egr_cooler():
    """The exhaust gas cooler: a flat steel box between two flanges, with four water pipes."""
    g = Geo()
    m = 'steel-bare'
    a, b = (Vector(p) for p in COOLER)
    way = (b - a).normalized()
    long = (b - a).length
    place = toward(a, way, (1, 0, 0))
    ROWS = ((8, 17, 17, 16), (14, 19, 18, 14), (34, 33, 22, 6), (92, 33, 22, 6), (98, 35, 24, 6), (124, 35, 24, 6), (130, 33, 22, 6), (long - 36, 33, 22, 6), (long - 14, 19, 18, 14), (long - 8, 17, 17, 16))
    skin = lambda rows: loft(Geo(), m, [[place @ Vector((p.x, p.y, z)) for p in rect(-w, w, -h, h, r, 5)] for z, w, h, r in rows])
    up = (place.to_3x3() @ Vector((0, 1, 0))).normalized()
    up = up if up.y > 0 else -up
    # Inside, as such coolers are built: a room for the gas at both ends, tubes between them, and water around the tubes. No photo shows it.
    low, high = 34, long - 36
    gas = [skin([(2, 14.5, 14.5, 14), (13, 16, 15.5, 12), (low - 2, 29, 19, 5)]), skin([(high + 2, 29, 19, 5), (long - 13, 16, 15.5, 12), (long - 2, 14.5, 14.5, 14)])]
    room = skin([(low + 2, 31, 20, 5), (high - 2, 31, 20, 5)])
    spots = [(x, y) for x in (-24, -12, 0, 12, 24) for y in (-10, 10)]
    hole = lambda x, y, z: revolve(Geo(), m, [(0, z - 4), (4.9, z - 4), (4.9, z + 4), (0, z + 4)], place @ I(x, y, 0), 16)
    ends = [neck(a + way * z + up * 20, up, 20, 17, 40, 0.8, inward=2) for z in PORTS_AT(long)]
    # The thermostat's hose comes to its side.
    side = a + way * 52 + Vector((-32, 0, 0))
    pipe = [side + Vector((6, 0, 0)), side + Vector((-10, -2, 4)), (91, 690, 74), (93, 680, 104), (94, 668, 122), (94, 658, 134)]
    vessel(g, m, [skin(ROWS), rod(pipe, 21, 4, 20)], [*gas, room, rod(pipe, 17.6, 4, 20, 2)], ends, [hole(x, y, z) for x, y in spots for z in (low, high)])
    for x, y in spots:
        revolve(g, m, [(4.4, low - 4), (5.2, low - 4), (5.2, high + 4), (4.4, high + 4)], place @ I(x, y, 0), 16)
    flange = fillet([(-38, -11), (-14, -26), (14, -26), (38, -11), (38, 11), (14, 26), (-14, 26), (-38, 11)], 8)
    for z in (0.6, long - 8):
        slab(g, m, flange, 7.5, place @ I(0, 0, z) @ Matrix.Rotation(math.radians(35), 4, 'Z'), [circle(0, 0, 16, 24), circle(-29, 0, 4.4, 12), circle(29, 0, 4.4, 12)], bevel=0.8)
    for k in range(6):
        drum(g, m, a + way * (50 + 24 * k) + Vector((33, 0, 0)), (1, 0, 0), 3.4, 1.2, 0.4, 10)
    tab(g, m, a + way * 120 + Vector((52, 22, 0)), (0, 1, 0), (-1, -0.2, 0), 26, 22, 3, 8.6)
    return g


VENT = [Vector(p) for p in ((-180, 846, 306), (-180, 847, 292), (-180, 836, 274), (-181, 822, 256), (-182, 815, 231))]

# ---------------------------------------------------------------- Together

# Meant: hoses over their pipes, bolts in their threads, the filter between both halves, and the sensor in its tube.
MEANT = [('air-hose-elbow', 'look-air-box-lid'), ('air-hose-elbow', 'air-silencer-small$'), ('air-hose-elbow', 'crankcase-hose$'), ('air-hose-lower', 'air-silencer-small$'), ('air-hose-lower', 'throttle-body$'), ('air-hose-clamp-', 'air-hose-'), ('air-hose-clamp-', 'air-silencer-small$'), ('air-hose-clamp-throttle', 'throttle-body$'), ('air-hose-clamp-lid', 'look-air-box-lid'), ('air-hose-clamp-lid', 'air-flow-sensor$'),
         ('air-inlet', 'air-box-case'), ('intake-manifold$', 'throttle-body$'), ('air-filter', 'air-box-case'), ('air-filter', 'look-air-box-lid'), ('air-flow-sensor$', 'look-air-box-lid'), ('air-flow-sensor$', 'air-hose-elbow'), ('air-flow-sensor-bolt', ''), ('air-box-clip', ''), ('look-air-box-clip', ''), ('look-throttle-plate', 'throttle'), ('look-air-box-lid', 'air-box-case'), ('crankcase-hose$', 'look-air-box-lid'), ('crankcase-hose$', 'head-cover$'), ('crankcase-hose-clamp', ''), ('crankcase-hose-clamp', 'head-cover$'),
         ('intake-manifold-seal', ''), ('egr-pipe', 'egr-valve'), ('egr-pipe', 'intake-manifold$'), ('egr-cooler', 'egr-valve'), *((f'{one}-bolt', '') for one in ('air-box', 'air-inlet', 'intake-manifold', 'throttle-body', 'air-flow-sensor', 'egr-pipe', 'egr-valve'))]


def build():
    begin((0, 0, 0))
    root = 'intake'
    node(root)
    hinge = AIR @ Vector((0, FLANGE['y'] + 7, 0))
    part('air-box-case', root, (24, 700, 440), case())
    part('air-filter', root, AIR @ Vector((0, 0, 0)), element(), out=[0, 0.13, 0.03])
    part('air-box-lid', root, hinge, lid(), moves=True, out=[0, 0.26, 0.05])
    for name, side in (('left', 1), ('right', -1)):
        at = Vector((side * (FLANGE['x'] + 5), CLIP_Y, -9))
        on = mount(f'mount-air-box-clip-{name}', root, at, (0, 1, 0), (1, 0, 0), under=AIR)
        part(f'air-box-clip-{name}', on, AIR @ at, clip(side), moves=True)
    part('air-flow-sensor', 'air-box-lid', SENSOR.translation, sensor(), out=[0, 0.05, -0.09])
    d = SENSOR.to_3x3() @ Vector((0, 0, 1))
    bolts('air-flow-sensor-bolt', 'air-box-lid', [SENSOR @ Vector((20, 10, 1.6)), SENSOR @ Vector((-20, -8, 1.6))], d, 'screw-9356014010', way=[0, 0.05, -0.13])

    part('air-hose-elbow', root, ELBOW[2], elbow(), out=[-0.05, 0.3, 0])
    part('air-hose-clamp-lid', root, ELBOW[1], band(ELBOW[1] - _way * 11, _way, 37.6, (0, 0.2, 1)), out=[0.02, 0.36, 0])
    part('air-hose-clamp-elbow', root, ELBOW[-1], band(ELBOW[-1] + Vector((0, 11, -7)), ELBOW[-2] - ELBOW[-1], 37.4, (0.6, 0.2, 0.8)), out=[-0.05, 0.23, 0.03])
    part('air-silencer-small', root, (-163, 740, 434), silencer(), out=[-0.05, 0.17, 0.05])
    part('air-hose-lower', root, (-163, 680, 434), lower_hose(), out=[-0.05, 0.1, 0.05])
    part('air-hose-clamp-upper', root, (-163, 698, 434), band((-163, 701, 432.5), (0, 1, 0), 36, (0.3, 0, 1)), out=[-0.05, 0.13, 0.07])
    part('air-hose-clamp-throttle', root, (-163, 640, 434), band((-163, 639, 434), (0, 1, 0), 36.4, (0.3, 0, 1)), out=[-0.05, 0.07, 0.07])
    part('air-inlet', root, (-300, 740, 460), inlet(), out=[-0.14, 0.14, 0.1])
    part('crankcase-hose', root, VENT[2], hose(Geo(), VENT, 24, 3.5), out=[-0.05, 0.36, -0.08])
    clamps('crankcase-hose-clamp', root, VENT, 'spring-clamp-9613641901', 8)

    part('throttle-body', root, THROTTLE, throttle(), out=[-0.02, 0.03, 0.06])
    part('throttle-plate', 'throttle-body', (THROTTLE[0], THROTTLE[1] + 26, THROTTLE[2]), butterfly(), moves=True)
    part('intake-manifold', root, (-130, 640, 340), manifold(), out=[0, -0.12, 0.12])
    part('intake-manifold-seal', root, FACE @ Vector((131, 0, 0)), port_seals(), out=[0, -0.1, 0.06])
    f = (0, 0, 1)
    bolts('intake-manifold-bolt', root, [FACE @ Vector((x, y, 12.2)) for x, y in MOUNTS], FACE.to_3x3() @ Vector(f), 'bolt-9155180835', way=[0, -0.1, 0.2])
    x, y, z = THROTTLE
    bolts('throttle-body-bolt', root, [(x + a, y + 26, z + b) for a in (-34, 34) for b in (-32, 32)], (0, 1, 0), 'bolt-9155180625', way=[-0.02, 0.12, 0.06])

    part('egr-valve', root, VALVE, egr_valve(), out=[0.12, 0.1, 0])
    part('egr-pipe', root, EGR[2], egr_pipe(), out=[0.08, 0.05, 0.05])
    part('egr-cooler', root, COOLER[0], egr_cooler(), out=[0.12, 0.04, -0.12])
    way = Vector((0.25, 0, -1)).normalized()
    bolts('egr-pipe-bolt', root, [EGR[0] + Vector((7.1, 0, s * 19)) for s in (1, -1)], (1, 0, 0), 'bolt-9155180616', way=[0.14, 0.05, 0.05])
    on = toward(EGR[-1], (0.25, 0, -1), (0, 1, 0.2))
    bolts('egr-valve-bolt', root, [on @ Vector((s * 19, 0, -7.1)) for s in (1, -1)], -way, 'bolt-9155180616', way=[0.1, 0.07, 0.1])
    feet = [Vector(p) for p in FEET]
    bolts('air-box-bolt', root, [p + Vector((0, 7.4, 0)) for p in feet], (0, 1, 0), 'bolt-9155180625', way=[0, 0.1, 0])
    bolts('air-inlet-bolt', root, [Vector(p) + Vector((0, 7.4, 0)) for p in CAVE_FEET], (0, 1, 0), 'bolt-9155180625', way=[-0.14, 0.24, 0.1])


if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'intake.glb'))
