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
from bay import ENGINE, bolts, clamps, drum, hose, inside_out, mount, neck, part, pillow, plug, rod, spout, stack, tab, toward, turned_out, vessel
from kit import Geo, begin, box, carve, cast, circle, fillet, finish, frame, lathe, loft, node, rect, revolve, shrink, size, slab, spline, tube

BLACK, GRAIN, ALU, FIN = 'plastic-black', 'plastic-black-grained', 'aluminum-cast', 'steel-zinc-plated'


def I(x=0, y=0, z=0):
    return Matrix.Translation((x, y, z))


SLOPE = size(16, 'measured', 'the seam of the air box, in the scan')
AIR = toward((24, 773.5, 415), (0, math.cos(math.radians(SLOPE)), math.sin(math.radians(SLOPE))), (1, 0, 0))
FLANGE = size({'x': 100, 'y': 113}, 'measured', 'half the seam, in the scan')
LID = size({'x': (-81, 71), 'rear': 76, 'front': -100, 'high': 61, 'low': 40}, 'measured', 'the lid\'s raised part, in the scan')
FILTER = size({'wide': 187, 'long': 221, 'high': 39}, 'published', 'febi 183995 and Herth+Buss J1322113')
DUCT = size({'y': 51, 'z': 30, 'r': 33}, 'measured', 'the lid\'s outlet: 63 across inside, in the scan; how far back, in two photos of this car')


def sheared(low, high, y0, y1):
    """A frame on the air box whose heights slope from `low` at y0 to `high` at y1, for z = 1."""
    slope = (high - low) / (y1 - y0)
    m = Matrix.Identity(4)
    m[2][1] = slope
    m[2][3] = low - slope * y0
    return AIR @ m


# ---------------------------------------------------------------- The air box


SENSOR = AIR @ toward((-97, DUCT['y'] + DUCT['r'] + 3, DUCT['z']), (0, 1, 0), (1, 0, 0))


def lid():
    g = Geo()
    fx, fy = FLANGE['x'], FLANGE['y']
    top = sheared(LID['low'], LID['high'], LID['front'], LID['rear'])
    x0, x1 = LID['x']
    outline = fillet([(x0, LID['front']), (x1, LID['front']), (x1, LID['rear']), (x0, LID['rear'])], 13, 5)
    low = [AIR @ Vector((p.x * 1.02, p.y * 1.02, 8)) for p in outline]
    foot = [AIR @ Vector((p.x * 1.02, p.y * 1.02, 2)) for p in outline]
    rows = [foot, low] + [[top @ Vector((p.x, p.y, z)) for p in (shrink(outline, by) if by else outline)] for by, z in ((0, -9), (1, -5), (3.5, -2), (8, 0))]
    room = [[AIR @ Vector((p.x, p.y, 0)) for p in shrink(outline, 2.6)]] + [[top @ Vector((p.x, p.y, z - 2.6)) for p in shrink(outline, by + 2.6)] for by, z in ((0, -9), (8, 0))]
    # The tube that runs along its rear and out to the right.
    y, z, r = DUCT['y'], DUCT['z'], DUCT['r']
    # Over the filter it widens to the front until it's one with the raised part: from above one sees a broad back, and no pipe.
    wide = lambda x: 34 * min(1, max(0, (x + 84) / 34)) ** 0.7
    line = lambda x, by, sink=0: [AIR @ Vector((x, y + (r - by) * math.cos(t) - (wide(x) if math.cos(t) < -1e-6 else 0), z - sink + (r - by) * math.sin(t) - (0.31 * wide(x) if math.cos(t) < -1e-6 and math.sin(t) > 0 else 0))) for t in (2 * math.pi * k / 28 for k in range(28))]
    tube_ = loft(Geo(), GRAIN, [line(68, 9), line(65, 3), line(58, 0), *(line(x, 0) for x in (-50, -56, -62, -68, -74, -80, -84)), line(-104, 0), line(-106, 1), line(-137, 1), line(-138, 2)])
    probe = revolve(Geo(), GRAIN, [(0, -12), (10.9, -12), (10.9, 14), (0, 14)], SENSOR, 24)
    seat = slab(Geo(), BLACK, fillet([(-118, -16), (-76, -16), (-76, 16), (-118, 16)], 5), 8, AIR @ toward((0, y + r - 5, z), (0, 1, 0), (1, 0, 0)), bevel=0.8)
    vessel(g, GRAIN, [loft(Geo(), GRAIN, rows), tube_, seat], [loft(Geo(), GRAIN, room), loft(Geo(), GRAIN, [line(60, 12), line(55, 4), *(line(x, 3) for x in (-50, -56, -62, -68, -74, -80, -84)), line(-140, 3.5)]), probe])
    loft(g, BLACK, [line(-124, 1), line(-125, -1.2), line(-128, -1.2), line(-129, 1), line(-124, 1)], (False, False))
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
    return g


def case():
    """The lower half: shallow at the rear, and a deep funnel in front, with the inlet's spigot on its right."""
    g = Geo()
    fx, fy = FLANGE['x'], FLANGE['y']
    rim = slab(Geo(), BLACK, rect(-fx, fx, -fy, fy, 7), 6, AIR @ I(0, 0, -7), bevel=0.8)
    # A shallow tray, and a deep funnel below its front half.
    tray, funnel = rect(-fx + 6, fx - 6, -fy + 6, fy - 6, 9, 4), rect(-fx + 6, fx - 10, -fy + 6, -12, 12, 5)
    ring = lambda line, by, z, lean=0: [AIR @ Vector((p.x + lean, p.y, z)) for p in (shrink(line, by) if by else line)]
    down = ((0.5, -20, 0), (4, -70, 0), (14, -120, -5), (20, -150, -8), (24, -160, -9), (31, -164, -9))
    corner = lambda by, rows, line, wide: [[AIR @ Vector((p.x + lean, p.y, z)) for p in rect(line[0] + s + by, line[1] - s - by, line[2] + s + by, line[3] - s - by, max(1, wide - s - by), 5)] for s, z, lean in rows]
    fun, thick = (-fx + 6, fx - 10, -fy + 6, -12), 2.6
    inner = [(s, z + (thick if k == 5 else 0), lean) for k, (s, z, lean) in enumerate(down) if k != 4]
    way, start = INLET[-1] - INLET[-2], Vector(INLET[-1])
    spigot = lambda r, a, b: revolve(Geo(), BLACK, [(0, a), (r, a), (r, b), (0, b)], toward(start, way), 36)
    solids = [rim, loft(Geo(), BLACK, [ring(tray, 0, -6), ring(tray, 1, -28), ring(tray, 4, -33), ring(tray, 8, -35)]), loft(Geo(), BLACK, corner(0, down, fun, 12)), spigot(41, -13, 60)]
    top_ = loft(Geo(), BLACK, [[AIR @ Vector((p.x, p.y, z)) for p in rect(-fx + 9 + by, fx - 9 - by, -fy + 9 + by, fy - 9 - by, 6 - by, 4)] for z, by in ((1, 0), (-26, 0.4), (-32.2, 5))])
    vessel(g, BLACK, solids, [top_, loft(Geo(), BLACK, corner(thick, [(0.5, -30, 0), *inner[1:]], fun, 12)), spigot(38.5, -14, 40)])
    for k in range(7):
        x = -84 + 28 * k
        slab(g, BLACK, [(0, 0), (11, 0), (0, -22)], 1.8, AIR @ frame((x, -fy + 6, -7), (0, -1, 0), (0, 0, 1)), bevel=0.2)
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
    lathe(g, BLACK, [(10.6, -12), (10.6, 0)], place, 24)
    revolve(g, 'rubber', [(10.2, -8), (11.3, -8), (11.3, -5), (10.2, -5)], place, 24)
    box(probe := Geo(), BLACK, -7, 7, -6, 6, -38, -10, 1)
    box(probe, 'steel-bare', -2, 2, -1, 1, -46, -37, 0.4)
    box(probe, BLACK, -7, -4, -6, 6, -56, -37, 0.6)
    g.put(probe, place)
    for s in (1, -1):
        slab(g, 'steel-galvanized', fillet([(-6, 0), (6, 0), (6, 17), (-6, 17)], 5), 1.6, place @ I(s * 20, s * 9 - 8, 0), [circle(0, 9, 2.4, 10)], bevel=0.3)
    plug(g, place @ Vector((0, -17, 7)), place.to_3x3() @ Vector((0, -1, 0)), place.to_3x3() @ Vector((0, 0, 1)), 20, 13, 26, 5)
    return g


# ---------------------------------------------------------------- From the air box to the throttle

# Four photos of a used manifold, fitted together by its ports (photos.mjs), have the throttle's flange here, ± 16. Its bolts' long side runs along the
# car, so its cover looks to the car's right and the water's nozzle to the left, as Toyota's drawing 223038F has it too. How far it leans forward follows from
# where the hose comes down from the elbow. The fit says 29 ± 5 degrees.
THROTTLE = Vector((0, 0, 0))  # it's drawn here, with its cover to the front, and `SEAT` puts it into its place
THROTTLE_AT = size(Vector((-168, 497, 371)), 'measured', 'see above')
_lean = math.atan2(434 - THROTTLE_AT.z, 690 - THROTTLE_AT.y)
OUT = Vector((0, math.cos(_lean), math.sin(_lean)))
SEAT = Matrix((Vector((0, -OUT.z, OUT.y)), OUT, Vector((-1, 0, 0)))).transposed().to_4x4()
SEAT.translation = THROTTLE_AT


def core(points, radii, by, n=28, over=2.0):
    """The room in a `duct` as a closed shape, or its outside with `by` 0: for `carve`."""
    g = duct(points, radii, BLACK, 1, n)
    half = len(g.verts) // n // 2
    rows = [g.verts[(half + k) * n:(half + k + 1) * n] for k in range(half)]
    middles = [sum(row, Vector()) / n for row in rows]
    rows = [[c + (p - c) * (1 - by / (p - c).length) for p in row] for c, row in zip(middles, rows)]
    if over:
        a, b = (middles[0] - middles[1]).normalized() * over, (middles[-1] - middles[-2]).normalized() * over
        rows = [[p + a for p in rows[0]], *rows, [p + b for p in rows[-1]]]
    return loft(Geo(), BLACK, rows)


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
ELBOW = [_exit, _exit + _way * 24, Vector((-150, 822, 374)), Vector((-164, 811, 385)), Vector((-166, 796, 396)), Vector((-164.5, 774, 408))]  # its lower clamp is where two photos of this car have its screw: blender/our-bay.mjs


def elbow():
    """The rubber elbow (17881), with two rings for its clamps and the stub for the crankcase's hose."""
    radii = [35.2, 35.6, 37.5, 37.5, 37, 36.5]
    stub, bore = neck((-176, 818, 366), (-0.05, 0.5, -0.9), 27, 16.4, 36, 0.5, inward=6, deep=16)
    g = carve(Geo(), 'rubber', [core(ELBOW, radii, 0, over=0), stub], [core(ELBOW, radii, 3.5), bore], 50)
    for at, way in ((ELBOW[1] - _way * 2, _way), (ELBOW[-1], ELBOW[-2] - ELBOW[-1])):
        revolve(g, 'rubber', [(36.5, -1), (40, 0), (40, 3), (36.5, 4)], toward(at, way), 36)
    return g


def union():
    """The plastic pipe piece in the elbow's stub, that the crankcase's hose goes onto."""
    return spout(Geo(), BLACK, Vector((-176, 818, 366)) + Vector((-0.05, 0.5, -0.9)).normalized() * 24, (-0.05, 0.5, -0.9), 17, 13, 40)


def silencer():
    """The small black box in the way down (17894)."""
    g, way, radii = Geo(), [(-165, 791, 398.6), (-164.4, 768, 411), (-164, 744, 424), (-163, 720, 430), (-163, 700, 434)], [33.6, 33.8, 34, 34, 33.4]
    up, side = toward((0, 0, 0), (0, 1, 0), (1, 0, 0)), lambda by: fillet([(-150 + by, -486 + by), (-92 - by, -486 + by), (-92 - by, -432 - by), (-150 + by, -432 - by)], 10 - by)
    # The box beside the way is empty, and open to it.
    vessel(g, GRAIN, [core(way, radii, 0, over=0), pillow(Geo(), GRAIN, up, side(0), 734, 814, edge=8, foot=6)], [core(way, radii, 3), pillow(Geo(), GRAIN, up, side(3), 737, 811, edge=6, foot=4)])
    box(g, BLACK, -152, -120, 726, 772, 424, 462, 3, 2)
    return g


def lower_hose():
    """The rubber hose down to the throttle (17882), with one fold so that engine and air box can move."""
    way = [Vector((-163, 706, 433)), Vector((-163, 692, 433.5)), Vector((-163.6, 676, 430)), THROTTLE_AT + OUT * 142 + Vector((2, 0, 0)), THROTTLE_AT + OUT * 88, THROTTLE_AT + OUT * 62]
    g = duct(way, [36, 36, 36, 36, 35, 35], 'rubber')
    for d, r in ((122, 40.5), (113, 40.5)):
        revolve(g, 'rubber', [(35, -5), (r - 1, -3), (r, 0), (r - 1, 3), (35, 5)], toward(THROTTLE_AT + OUT * d + Vector((1, 0, 0)), OUT), 36)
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
        lathe(Geo(), ALU, [(0.01, 0), (39, 0), (39, 44), (0.01, 44)], up, 40), lathe(Geo(), ALU, [(0.01, 40), (32, 40), (32, 82), (0.01, 82)], up, 40),
        pillow(Geo(), ALU, up, fillet([(-42, -40), (42, -40), (42, 40), (-42, 40)], 13), 0, 10, edge=0),
        pillow(Geo(), ALU, up, fillet([(-46, -44), (66, -44), (66, -24), (-46, -24)], 8), 2, 52, edge=0),
        pillow(Geo(), ALU, up, fillet([(28, -40), (62, -40), (62, 26), (28, 26)], 12), 6, 46, edge=0),
        drum(Geo(), ALU, (x - 34, y + 26, z + 4), (-1, 0, 0), 13, 18)
    ]
    for a, b in THROTTLE_BOLTS:
        shapes.append(lathe(Geo(), ALU, [(0.01, 0), (8.5, 0), (7.5, EAR), (0.01, EAR)], up @ I(-a, -b, 0), 16))  # it's mirrored below
    cuts = [lathe(Geo(), ALU, [(0.01, -6), (28, -6), (28, 95), (0.01, 95)], up, 40)]
    g = cast(Geo(), ALU, shapes, 7000, cuts, voxel=1.4, soften=3)
    revolve(g, 'aluminum-machined', [(27.4, 1), (28.4, 1), (28.4, 81), (27.4, 81)], up, 48)
    face = toward((x, y, z + 44), (0, 0, 1), (1, 0, 0))
    pillow(g, BLACK, face, fillet([(-48, 0), (68, 0), (68, 40), (48, 54), (-30, 54), (-48, 40)], [8, 8, 10, 14, 14, 10]), 0, 15, edge=3)
    revolve(g, BLACK, [(16, 14), (22, 14), (22, 17), (16, 17)], face @ I(-22, 27, 0), 28)
    for k in range(10):
        t = 2 * math.pi * k / 10
        box(rib := Geo(), BLACK, 22, 27, -0.8, 0.8, 13, 16.5, 0.3)
        g.put(rib, face @ I(-22, 27, 0) @ Matrix.Rotation(t, 4, 'Z'))
    plug(g, (x + 40, y + 50, z + 52), (0, 1, 0), (0, 0, 1), 34, 13, 20, 0)
    # Two nozzles for warm coolant, by photos of two used ones: one up, one to the rear. It's mirrored below.
    for at, way, long in (((x + 49, y + 46, z - 31), (0, 1, 0), 34), ((x + 49, y + 31, z - 46), (0, 0, -1), 28)):
        spout(g, 'aluminum-machined', at, way, 8.8, 6, long, 0.6)
    drum(g, 'steel-bare', (x - 53, y + 26, z), (1, 0, 0), 5, 3, 0.4, 14)
    # Drawn the other way around: from its cover, the photos have motor and plug on the left, and the bore on the right.
    return Geo().put(g, Matrix.Translation((x, 0, 0)) @ Matrix.Scale(-1, 4, (1, 0, 0)) @ Matrix.Translation((-x, 0, 0)))


THROTTLE_BOLTS = size([(40, 23), (30, -36), (-40, -23), (-30, 36)], 'measured', 'x and z from its bore, by photos of used ones, ± 4: the rectangle is turned by 10 degrees against the cover')
EAR = size(38, 'guessed', 'how high its ears are: the drawing 223038F has bolts of 50 mm there, which leaves 12 for the thread')


PLATE_AT = size(41, 'measured', 'how far the plate is above the manifold\'s face: the middle of a body of 82 mm, which Nissens publishes, by photos')


def butterfly():
    """The plate and its shaft. At 0 it's nearly closed, 6 degrees open, as without power."""
    g = Geo()
    x, y, z = THROTTLE
    middle = Vector((x, y + PLATE_AT, z))
    a = math.radians(6)
    place = toward(middle, (-math.sin(a), math.cos(a), 0), (0, 0, 1))
    slab(g, 'steel-bare', circle(0, 0, 27.1, 44), 2, place @ I(0, 0, -1), bevel=0.5)
    lathe(g, 'steel-bare', [(0.01, -31), (4.4, -31), (4.4, 31), (0.01, 31)], toward(middle, (0, 0, 1)), 16)
    lathe(g, 'steel-zinc-plated', [(3.4, 0), (3.4, 5), (2.4, 5.8)], place, 14)
    return g


# ---------------------------------------------------------------- The inlet

INLET = [Vector(p) for p in ((-556, 686, 418), (-506, 685, 436), (-434, 686, 464), (-350, 688, 496), (-270, 691, 511), (-200, 694, 513), (-150, 692, 505), (-118, 690, 494), (-96, 688, 484))]
CAVE = size([(-493, 364), (-462, 408), (-306, 471), (-205, 472), (-192, 463), (-228, 362), (-250, 350), (-440, 350)], 'measured', 'the big silencer from above: the scan and one photo')


RADII = [22, 30, 30, 16, 14, 20, 16, 20][::-1]
DEEP = [(-493, 364), (-462, 408), (-400, 437), (-400, 350), (-440, 350)]


def inlet():
    """The smooth inlet of cars from 2013 on, with the big black silencer box that hides the manifold."""
    g = Geo()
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
    slope = lambda p: 822 + (-p.y - 375) * -0.4 if -p.y > 350 else 832
    around_ = lambda points, by: fillet(shrink([Vector((x, -z)) for x, z in points][::-1], by) if by else [(x, -z) for x, z in points][::-1], [max(1, r - by) for r in RADII[:len(points)]], 5)
    level = lambda points, rows: loft(Geo(), GRAIN, [[Vector((p.x, y(p) if callable(y) else y, -p.y)) for p in around_(points, by)] for by, y in rows])
    high = lambda d: lambda p: slope(p) + d
    # Its room is one with the inlet, through a short neck: how it's joined shows in no photo. It has a deep corner on the car's right.
    solids = [# A rim runs around it, 26 below its back, as wide as a finger.
              level(CAVE, [(0, 750), (0, high(-30)), (1.5, high(-28)), (3, high(-27)), (15, high(-26)), (17.5, high(-24)), (20, high(-9)), (22, high(-4)), (26, high(-1)), (30, high(0))]), level(CAVE, [(12, 742), (9, 742.6), (4, 746.4), (1, 751.9), (-1, 752.4), (-1, 758), (0.5, 758.5)]), level(DEEP, [(12, 646), (4, 650), (1, 660), (0, 756)])]
    rooms = [level(CAVE, [(3, 756), (3.5, high(-33)), (19, high(-30)), (21, high(-26)), (23.5, high(-11)), (29, high(-4))]), level(CAVE, [(13, 745), (7, 748.4), (4, 754), (3, 757)]), level(DEEP, [(12, 649.5), (4, 654), (3.5, 757)])]
    radii = [40, 35, 34, 34, 34, 34, 35, 36, 36]
    up = lambda r, a, b: revolve(Geo(), BLACK, [(0, a), (r, a), (r, b), (0, b)], toward((-380, 687, 485.5), (0, 58, -58)), 24)
    vessel(g, BLACK, [core(INLET, radii, 0, 32, 0), up(15, 26, 86), *solids], [core(INLET, radii, 2.5, 32), up(12, 0, 95), *rooms], sharp=35)
    for at in CAVE_FEET:
        tab(g, BLACK, at, (0, 1, 0), (0, 0, 1), 32, 26, 7, 7, 15)
    # What the coolant hoses' clip is bolted to, behind the clip.
    box(g, BLACK, -336, -308, 730, 753, 452, 472, 2)
    return g


CAVE_FEET = size([(-262, 792, 342), (-452, 768, 336)], 'measured', 'two ears: the left one is in the scan, the other by a photo of a used one')


# ---------------------------------------------------------------- The manifold

PORT = size({'y': -111, 'z': 141, 'high': 30, 'wide': 52}, 'measured', 'the fit of used heads: assemblies/spark-plug-area/photos.mjs')
CYL = [87.5 * k for k in range(4)]
PLENUM = size({'y': 607, 'z': 311, 'r': 40, 'flat': 27 / 40, 'x': (-318, 30)}, 'measured', 'its lug by the same fit, ± 10, and how deep it is by the throttle\'s nozzle that stands in front of it')
FACE = ENGINE @ toward((0, PORT['y'], PORT['z']), (0, 0, 1), (1, 0, 0))
MOUNTS = size([(-44, -11), (43.75, 11), (131.25, -11), (218.75, 11), (306.5, -11)], 'measured', 'the same fit, ± 1. A used head has the same: low at both ends, and up and down between the ports')


WALL = size(3.2, 'guessed', 'how thick the manifold is')
CRANK_GAS = (-58, 569, 311), (0, -1, 0)
VAPOR_IN = tuple(THROTTLE_AT - OUT * 23 + Vector((38, 0, 0))), (1, 0, 0)
GAS = (706, 306)  # up and to the front: where the exhaust gas comes in, and runs along all four pipes


def gas_ways():
    """
    How the exhaust gas gets to each cylinder: one way splits in two, and each half again, so that all four are equally long. Owners who opened the
    newer manifold (17120-37054, which the catalog gives this car) describe it so. The old one had one straight way with four holes, and its first
    cylinders got less when it clogged. Where the ways lie in the plastic is ours: below the four pipes, where photos show a long box.
    """
    xs = [(FACE @ Vector((x, 0, 10))).x for x in CYL]
    mid, halves = (xs[1] + xs[2]) / 2, ((xs[0] + xs[1]) / 2, (xs[2] + xs[3]) / 2)
    a, b, c = (660, 295), (662, 307.5), (676, 300)
    at = lambda x, p: Vector((x, *p))
    run = lambda points, r: rod(points, 2 * r, 5, 16)
    first = [at(54.8, (707.5, GAS[1])), at(54.8, (694, 304.5)), at(54.5, (674, 299)), at(47, a), at(30, a), at(mid - 4, a)]
    rooms = [run([at(63, GAS), at(51, GAS)], 6.5), run(first, 4.3), run([at(mid, (a[0], a[1] - 2)), at(mid, (661, 301)), at(mid, (b[0], b[1] + 1))], 4.6), run([at(halves[0] - 3.5, b), at(halves[1] + 3.5, b)], 4)]
    for k, half in enumerate(halves):
        two = xs[2 * k : 2 * k + 2]
        rooms += [run([at(half, (b[0] - 1, b[1])), at(half, (669, 304)), at(half, (c[0] + 1, c[1]))], 4), run([at(two[0] - 3, c), at(two[1] + 3, c)], 4)]
        rooms += [run([at(x, (c[0] - 1, c[1])), at(x, (686, 302)), at(x, (699, 306))], 3.2) for x in two]
    solids = [box(Geo(), BLACK, xs[0] - 12, 50, 650, 688, 287, 314, 4, 2), run([at(53, (704, 305)), at(53, (690, 304)), at(52, (672, 299)), at(45, a), at(30, a)], 9.5)]
    return solids, rooms


def manifold():
    """One hollow piece: the big room, four pipes over the top of it, and the arm to the throttle. Its inside follows the outside, which photos show."""
    g = Geo()
    m = BLACK
    r_ = lambda x, by: rect(x - PORT['wide'] / 2 + by, x + PORT['wide'] / 2 - by, -PORT['high'] / 2 + by, PORT['high'] / 2 - by, 11)
    solids, rooms = [slab(Geo(), m, fillet([(-60, -26), (-40, -42), (300, -42), (322, -20), (322, 40), *[(x + a, y) for x in CYL[::-1] for a, y in ((20, 40), (14, 25), (-14, 25), (-20, 40))], (-60, 40)], 5), 12, FACE, [circle(x, y, 4.4, 14) for x, y in MOUNTS], bevel=1)], []
    n = 24
    for x in CYL:
        start = FACE @ Vector((x, 0, 10))
        car = start.x
        line = spline([start, FACE @ Vector((x, 4, 36)), (car, 712, 306), (car, 704, 328), (car, 678, 341), (car, 645, 336), (car, 615, 316)], 7)
        both = ([], [])
        for i, p in enumerate(line):
            way = (line[min(i + 1, len(line) - 1)] - line[max(0, i - 1)]).normalized()
            side = Vector((1, 0, 0))
            up = way.cross(side).normalized()
            t = min(1, i / 6)
            w, h = 28 + 5 * t, 17 + 5 * t
            for rows, by in zip(both, (0, WALL)):
                rows.append([p + side * (w - by) * math.copysign(abs(math.cos(a)) ** 0.7, math.cos(a)) + up * (h - by) * math.copysign(abs(math.sin(a)) ** 0.7, math.sin(a)) for a in (2 * math.pi * k / n for k in range(n))])
        rows, inner = both
        solids.append(loft(Geo(), m, rows))
        rooms += [loft(Geo(), m, inner[1:]), loft(Geo(), m, [[FACE @ Vector((p.x, p.y, z)) for p in r_(x, 3)] for z in (-1, 13)]), loft(Geo(), m, inner[:4])]
        # Ribs over the hump.
        for i in range(3, len(rows) - 3, 2):
            c = sum(rows[i], Vector()) / n
            way = (line[i + 1] - line[i - 1]).normalized()
            solids.append(loft(Geo(), m, [[c + (p - c) * 1.11 + way * d for p in rows[i]] for d in (-0.8, 0.8)]))
    x0, x1 = PLENUM['x']
    # An oval, flatter along the car than it's high.
    body = toward((x0, PLENUM['y'], PLENUM['z']), (1, 0, 0), (0, 0, 1)) @ Matrix.Diagonal((PLENUM['flat'], 1, 1, 1))
    r = PLENUM['r']
    drum_ = lambda by: [(0, by), (r - 12, by), (r - 3 - by, 5 + by), (r - by, 14 + by / 2), (r - by, x1 - x0 - 14 - by / 2), (r - 3 - by, x1 - x0 - 5 - by), (r - 12, x1 - x0 - by), (0, x1 - x0 - by)]
    solids.append(revolve(Geo(), m, drum_(0), body, 36))
    rooms.append(revolve(Geo(), m, drum_(WALL), body, 36))
    solids += [revolve(Geo(), m, [(0, z), (r + 3.5, z + 0.4), (r + 3.5, z + 1.6), (0, z + 2)], body, 36) for z in (20 + k * 21.5 for k in range(15))]
    for k in range(9):
        t = math.radians(-60 + 22 * k)
        solids.append(Geo().put(box(Geo(), m, r - 1, r + 3.5, -0.9, 0.9, 14, x1 - x0 - 14, 0.3), body @ Matrix.Rotation(t, 4, 'Z')))
    # The arm to the throttle: a wide neck from the room's bottom down below the throttle's flange.
    tx = THROTTLE_AT.x
    under = THROTTLE_AT - OUT * 27
    line = spline([(tx, 600, 308), (tx, 565, 302), (tx, 525, 304), (tx, under.y + 8, 318), (tx, under.y - 1, 340), under], 5)
    both = ([], [])
    for i, p in enumerate(line):
        t = i / (len(line) - 1)
        way = (line[min(i + 1, len(line) - 1)] - line[max(0, i - 1)]).normalized()
        up = way.cross(Vector((1, 0, 0))).normalized()
        for rows, by in zip(both, (0, WALL)):
            rows.append([p + Vector((1, 0, 0)) * (52 - 14 * t - by) * math.cos(q) + up * (21 - by) * math.sin(q) for q in (2 * math.pi * k / 28 for k in range(28))])
    solids.append(loft(Geo(), m, both[0]))
    rooms.append(loft(Geo(), m, both[1][1:-1]))
    up = SEAT @ toward((0, 0, 0), (0, 1, 0), (1, 0, 0))
    solids += [revolve(Geo(), m, [(0, -44), (24, -44), (36, -36), (40, -20), (38, -5), (0, -5)], up, 32), slab(Geo(), m, fillet([(-48, -44), (48, -44), (48, 44), (-48, 44)], 13), 11, up @ I(0, 0, -11.5), [circle(a, -b, 3.6, 12) for a, b in THROTTLE_BOLTS], bevel=1)]
    rooms.append(revolve(Geo(), m, [(0, -40.5), (22, -40.5), (33, -34), (36.5, -20), (28.5, -12), (28.5, 1), (0, 1)], up, 32))
    # The flange for the exhaust gas on its left end, and the ways that spread it over all four pipes.
    y, z = GAS
    solids += [slab(Geo(), m, fillet([(-24, -14), (24, -14), (24, 14), (-24, 14)], 9), 12, toward(EGR[0] - Vector((12, 0, 0)), (1, 0, 0), (0, 0, 1)), bevel=0.8), box(Geo(), m, EGR[0].x - 46, EGR[0].x - 11, y - 13, y + 13, z - 14, z + 14, 4, 2)]
    more_solid, more_room = gas_ways()
    solids += more_solid
    rooms += more_room
    # A nozzle on top for the brakes, which this car leaves closed.
    blind, _ = neck((-235, 618, 335), (0, 0.6, 0.8), 14, 10, 30, inward=6)
    # Two more for hoses: the crankcase's gas comes in below, and the tank's vapor from the left, right below the throttle.
    more = [neck(*CRANK_GAS, 10.8, 7, 27, 0.8, inward=8, deep=14), neck(*VAPOR_IN, 8.8, 6, 26, 0.7, inward=10, deep=16)]
    vessel(g, m, [*solids, blind], rooms, more, sharp=35)
    revolve(g, 'rubber', [(29, -2), (32, -2), (32, 2.6), (29, 2.6)], up, 40)
    return g


def port_seals():
    """The four orange seals between manifold and head."""
    g = Geo()
    for x in CYL:
        w, h = PORT['wide'] / 2 + 1, PORT['high'] / 2 + 1
        slab(g, 'plastic-orange', rect(x - w - 2.4, x + w + 2.4, -h - 2.4, h + 2.4, 14, 6), 2.6, FACE @ I(0, 0, -1.6), [rect(x - w, x + w, -h, h, 12, 6)], bevel=0.7)
    return g


# ---------------------------------------------------------------- Exhaust gas, back into the intake

# From the manifold, below the head's water hose, to the valve's outlet. That hangs 90 mm below the motor's axis and looks to the front: the drawing
# 250482E, and three photos of used valves for how far, ± 10.
EGR = [Vector(p) for p in ((62, 706, 306), (80, 707, 305), (104, 699, 296), (124, 677, 274), (145, 656, 244), (152, 648, 214), (154, 647, 188))]
EGR_WAY, EGR_EARS = Vector((0.08, 0, -1)), (0.25, 1, 0.02)
VALVE = size((130, 752, 140.5), 'measured', 'by the motor\'s left screw, which shows in a photo of this car with a known camera: ± 8, and its depth ± 15')
# The two bolts between cooler and valve stand in line with the valve's lower arm: 26 to the left for 50 down, by photos of three used valves. The
# drawing has the same, and the two at the exhaust manifold one above the other.
VALVE_EARS, HOT_EARS = Vector((0.46, -0.89, 0)), Vector((0, 1, 0))
# The cooler's wide faces lean to the car's left at the top: by its slats against the flange in two owners' photos, ± 12 degrees.
COOLER_LEAN = size(28, 'guessed', 'see above')
STROKE = size(5, 'guessed', 'how far the plunger opens. Its ring then lets as much through as the pipe behind it: a hole of 22 mm has 345 mm² around it at 5 mm, and the pipe 302')
SEAT_AT = -28  # the plunger's seat, along the motor's axis from VALVE
COOLER = size([(134, 742, 92), (124.2, 677.1, -124.3)], 'guessed', 'behind the valve, toward the exhaust. Its length is by photos, its lean isn\'t known')


def egr_pipe():
    g = Geo()
    hose(g, EGR, 19, 1.4, 'steel-bare', 4, 20)
    for at, way in ((EGR[0], (1, 0, 0)), (EGR[-1], EGR_WAY)):
        place = toward(at, way, EGR_EARS if at is EGR[-1] else (0, 0, 1))
        slab(g, 'steel-bare', fillet([(-27, -8), (-12, -15), (12, -15), (27, -8), (27, 8), (12, 15), (-12, 15), (-27, 8)], 6), 7, place @ I(0, 0, 0 if at is EGR[0] else -7), [circle(0, 0, 7.9, 20), circle(-19, 0, 3.4, 12), circle(19, 0, 3.4, 12)], bevel=0.7)
    return g


MOTOR_WAY = Vector((0, 0.28, 0.96))  # away from the cooler's flange, as photos of three used ones have it


def egr_valve():
    """
    The valve's aluminum body, with its step motor straight across from the cooler: so in the car it looks to the front, under the engine's cover.
    The drawing 250482E has it so, and one of its two screws shows beside the cover in this car's photo. The outlet to the manifold is an elbow below.
    """
    c, d = Vector(VALVE), MOTOR_WAY.normalized()
    end = EGR[-1]
    knee = Vector((end.x - 1, end.y, c.z + 6))
    shapes = [
        drum(Geo(), ALU, c - d * 48, d, 24, 54), drum(Geo(), ALU, c - d * 4, d, 26.5, 34), box(Geo(), ALU, c.x - 24, c.x + 24, c.y - 22, c.y + 18, c.z - 28, c.z + 18, 0),
        rod([c, c.lerp(knee, 0.5), knee], 29, 4, 20), rod([knee - Vector((0, 0, 12)), knee, end + Vector((0, 0, -4))], 32, 4, 20), drum(Geo(), ALU, knee - Vector((0, 16, 0)), (0, 1, 0), 17, 34),
        pillow(Geo(), ALU, toward(end - EGR_WAY.normalized() * -9, -EGR_WAY, EGR_EARS), fillet([(-28, -9), (-12, -15), (12, -15), (28, -9), (28, 9), (12, 15), (-12, 15), (-28, 9)], 7), 0, 9, edge=0),
        pillow(Geo(), ALU, toward(COOLER[0], (0, 0.28, 0.96), VALVE_EARS), fillet([(-34, -12), (-14, -24), (14, -24), (34, -12), (34, 12), (14, 24), (-14, 24), (-34, 12)], 8), 0, 9, edge=0),
        # The motor's seat, with an ear for each screw.
        pillow(Geo(), ALU, toward(c + d * 22, d, (1, 0, 0)), fillet([(-34, -7), (-20, -20), (20, -20), (34, -7), (34, 7), (20, 20), (-20, 20), (-34, 7)], 6), 0, 8, edge=0)
    ]
    # A boss with a hole beside the body, and two on top.
    cuts = []
    for at, way in ((c + Vector((30, -12, 2)), (0.3, 0.6, 0.7)), (c + Vector((-14, 20, -6)), (0, 1, 0)), (c + Vector((16, 20, -14)), (0, 1, 0))):
        shapes.append(drum(Geo(), ALU, Vector(at) - Vector(way).normalized() * 9, way, 9, 18))
        cuts.append(drum(Geo(), ALU, Vector(at) - Vector(way).normalized() * 4, way, 3.8, 20))
    # The gas's way: in from the cooler, through the seat's ring into the room behind it, and down the arm to the pipe.
    seat = c + d * SEAT_AT
    cuts += [drum(Geo(), ALU, c - d * 54, d, 17, 54 + SEAT_AT, 0), drum(Geo(), ALU, seat - d, d, 15.5, 30, 2), rod([c - d * 8, c.lerp(knee, 0.6), knee, end + EGR_WAY.normalized() * -6], 17, 4, 20)]
    g = cast(Geo(), ALU, shapes, 9000, cuts, voxel=1.4, soften=3)
    on = toward(seat, d, (1, 0, 0))
    revolve(g, 'steel-bare', [(11, 0), (18.5, 0), (18.5, 3.5), (12, 3.5)], on, 40)
    # The stem's guide, a spring that pulls it shut, and the motor's windings around its rotor.
    revolve(g, 'steel-bare', [(3.6, 26), (7, 26), (7, 40), (3.6, 40)], on, 24)
    coil = [on @ Vector((8.6 * math.cos(t), 8.6 * math.sin(t), 52 + 9 * t / (2 * math.pi * 4))) for t in (2 * math.pi * 4 * k / 96 for k in range(97))]
    tube(g, 'steel-bare', coil, 0.8, 8)
    revolve(g, 'copper', [(15.5, 67), (21.5, 67), (21.5, 86), (15.5, 86)], on, 32)
    place = toward(c + d * 30, d, (1, 0, 0))
    lathe(g, BLACK, [(27, 0), (27, 4), (23.5, 6), (23.5, 32), (20, 36), (9, 36), (9, 38), (0.01, 38)], place, 32)
    slab(g, BLACK, fillet([(-35, -5), (-22, -20), (22, -20), (35, -5), (35, 5), (22, 20), (-22, 20), (-35, 5)], 6), 4, place, bevel=0.6)
    for s in (1, -1):
        # Pan heads with a cross.
        revolve(g, 'steel-zinc-plated', [(0, 4), (5, 4), (4.6, 6.4), (3, 7.2), (0, 7.2)], place @ I(29 * s, 0, 0), 20)
        for t in (0, math.pi / 2):
            slab(g, 'plastic-black', rect(-2.4, 2.4, -0.5, 0.5), 0.12, place @ I(29 * s, 0, 7.15) @ Matrix.Rotation(t + 0.4, 4, 'Z'), bevel=0)
    turn = math.radians(80)
    out = place.to_3x3() @ Vector((math.cos(turn), math.sin(turn), 0))
    plug(g, place @ Vector((20 * math.cos(turn), 20 * math.sin(turn), 20)), out, d, 26, 18, 24, 6, 'plastic-gray')
    # The black strap on its rear: it goes to the head.
    slab(g, BLACK, fillet([(-12, -10), (46, -10), (52, 4), (30, 10), (-12, 10)], 5), 2.4, toward(c + Vector((-22, 12, -30)), (-1, 0.3, 0), (0, 0.6, -1)), [circle(0, 0, 4, 12), circle(42, -2, 3.6, 12)], bevel=0.4)
    return g


def plunger():
    """A disc on a long stem. Its rotor turns on the stem's thread and pushes it open, toward the cooler. Owners who took theirs apart describe it. Sizes by the hole."""
    d = MOTOR_WAY.normalized()
    on = toward(Vector(VALVE) + d * SEAT_AT, d, (1, 0, 0))
    g = lathe(Geo(), 'steel-bare', [(0.01, -4.5), (9, -4.5), (13.2, -2.6), (13.2, -1.2), (10.4, 1.6), (4.6, 4.5), (3, 9), (3, 60), (2.6, 61), (0.01, 61)], on, 40)
    # Its thread, which the rotor turns on.
    for k in range(14):
        revolve(g, 'steel-bare', [(2.6, 62 + 1.6 * k), (3.6, 62.8 + 1.6 * k), (2.6, 63.6 + 1.6 * k)], on, 16)
    lathe(g, 'steel-bare', [(0.01, 61), (2.7, 61), (2.7, 85), (0.01, 85)], on, 16)
    return g


def rotor():
    """The step motor's magnet, with a plastic middle on the stem's thread."""
    d = MOTOR_WAY.normalized()
    on = toward(Vector(VALVE) + d * SEAT_AT, d, (1, 0, 0))
    g = revolve(Geo(), 'iron-cast', [(8, 68), (14.6, 68), (14.6, 85), (8, 85)], on, 32)
    revolve(g, 'plastic-white', [(3.9, 66), (8, 66), (8, 87), (3.9, 87)], on, 24)
    # The little ramp that stops it when the valve is shut.
    slab(g, 'plastic-white', [(4.2, -2), (8, -2), (8, 2), (4.2, 2)], 2.4, on @ I(0, 0, 87), bevel=0.3)
    return g


# Makers' sizes: 34 mm inside for the first (Blue Print, febi), 19.6 and 57 long (febi, Ajusa), 97 long and 0.5 thick (Ajusa), 22 and 28.5 (febi).
EGR_GASKETS = size({'valve': (17, 33.5), 'pipe': (9.8, 28.5), 'cooler': (17, 48.5), 'inlet': (11, 14.25)}, 'published', 'half the hole and half the length')


def egr_gasket(which):
    """A thin steel sheet with a bead around its hole. The bead reaches into both sides, whose castings are rough here."""
    g, (hole, half) = Geo(), EGR_GASKETS[which]
    if which == 'inlet':
        return revolve(g, 'plastic-orange', [(8.4, -2.2), (half - 2, -2.2), (half - 2, -0.1), (half, -0.1), (half, 0.7), (8.4, 0.7)], toward(EGR[0], (1, 0, 0)), 32)
    a, b = (Vector(p) for p in COOLER)
    way = (b - a).normalized()
    if which == 'pipe':
        place, bead = toward(EGR[-1], EGR_WAY, EGR_EARS), (8.4, 12.5, 2)
        outline = [(-half, -7), (-11, -14), (11, -14), (half, -7), (half, 7), (11, 14), (-11, 14), (-half, 7)]
        bolts_at = 19
    else:
        place = toward(a, way, VALVE_EARS) @ I(0, 0, 0.3) if which == 'valve' else toward(b, way, HOT_EARS)
        bead, bolts_at = (17.2, 19.5, 2.4) if which == 'valve' else (15, 18, 0.5), 29 if which == 'valve' else 37
        outline = [(-half, -8), (-14, -23), (14, -23), (half, -8), (half, 8), (14, 23), (-14, 23), (-half, 8)]
    slab(g, 'steel-bare', fillet([Vector(p) for p in outline], 5, 3), 0.5, place @ I(0, 0, -0.25), [circle(0, 0, bead[1] - 0.4, 32), *(circle(s * bolts_at * (0.86 if which == 'valve' else 1), 0, 3.4, 14) for s in (1, -1))], bevel=0.05)
    revolve(g, 'steel-bare', [(bead[0], -bead[2]), (bead[1], -bead[2]), (bead[1], bead[2]), (bead[0], bead[2])], place, 32)
    return g


PORTS_AT = lambda long: (58, long - 58)  # along the cooler, where the heater's two hoses go on


def egr_cooler():
    """The exhaust gas cooler: a flat steel box between two flanges, with flat gas tubes full of fins inside, water around them, and four water pipes."""
    g = Geo()
    m = 'steel-bare'
    a, b = (Vector(p) for p in COOLER)
    way = (b - a).normalized()
    long = (b - a).length
    lean = math.radians(COOLER_LEAN)
    # x across the box, from one wide face to the other, and y along them, up.
    place = toward(a, way, (math.cos(lean), -math.sin(lean), 0))
    ROWS = ((8, 17, 17, 16), (14, 18, 19, 14), (34, 22, 33, 6), (92, 22, 33, 6), (98, 24, 35, 6), (124, 24, 35, 6), (130, 22, 33, 6), (long - 36, 22, 33, 6), (long - 14, 18, 19, 14), (long - 8, 17, 17, 16))
    skin = lambda rows: loft(Geo(), m, [[place @ Vector((p.x, p.y, z)) for p in rect(-w, w, -h, h, r, 5)] for z, w, h, r in rows])
    up = way.cross(Vector((1, 0, 0))).normalized()
    up = up if up.y > 0 else -up
    # Inside: a room for the gas at both ends, flat tubes between them, and water around the tubes. Owners' photos through the flange show slats with
    # fins between them, about six. Four of them here, so that both the gas and the water get through on the test's cubes.
    low, high = 34, long - 36
    gas = [skin([(2, 14.5, 14.5, 14), (13, 15.5, 16, 12), (low - 2, 19, 29, 5)]), skin([(high + 2, 19, 29, 5), (long - 13, 15.5, 16, 12), (long - 2, 14.5, 14.5, 14)])]
    room = skin([(low + 2, 20, 31, 5), (high - 2, 20, 31, 5)])
    FLAT, TALL, SPOTS = 2.9, 27, (-14.7, -4.9, 4.9, 14.7)
    ends = [neck(a + way * z + up * 20, up, 20, 17, 40, 0.8, inward=8) for z in PORTS_AT(long)]
    # The thermostat's hose comes to its side.
    side = a + way * 52 + Vector((-32, 0, 0))
    pipe = [side + Vector((17, 1, 0)), side + Vector((-4, -2, 2)), (87, 714, 52), (86, 698, 68), (90, 684, 92), (94, 671, 116), (94, 658, 134)]
    # A small nozzle on that pipe, for the throttle's water.
    small = neck((94, 686, 88), (1, 0, 0), 9, 6, 28, 0.7, inward=6, deep=12)
    slot = lambda x, z: loft(Geo(), m, [[place @ Vector((x + p.x, p.y, h)) for p in rect(-FLAT, FLAT, -TALL, TALL, 1.5, 2)] for h in (z - 4, z + 4)])
    vessel(g, m, [skin(ROWS), rod(pipe, 21, 4, 20)], [*gas, room, rod(pipe, 17.6, 4, 20, 2)], [*ends, small], [slot(x, z) for x in SPOTS for z in (low, high)])
    for x in SPOTS:
        ring = lambda by, z: [place @ Vector((x + p.x, p.y, z)) for p in rect(-FLAT - by, FLAT + by, -TALL - by, TALL + by, 1.5 + by, 2)]
        loft(g, m, [ring(-0.15, low - 4), ring(0.35, low - 4), ring(0.35, high + 4), ring(-0.15, high + 4), ring(-0.15, low - 4)], (False, False))
        # The fins: one thin sheet, folded to and fro between both walls.
        fold = [(x + (FLAT - 0.3) * (-1) ** k, -TALL + 1 + k * (2 * TALL - 2) / 12) for k in range(13)]
        for (x0, y0), (x1, y1) in zip(fold, fold[1:]):
            loft(g, FIN, [[place @ Vector((px + dx, py + dy, z)) for px, py, dx, dy in ((x0, y0, 0, 0), (x1, y1, 0, 0), (x1, y1, 0, 0.3), (x0, y0, 0, 0.3))] for z in (low, high)])
    flange = fillet([(-38, -11), (-14, -26), (14, -26), (38, -11), (38, 11), (14, 26), (-14, 26), (-38, 11)], 8)
    slab(g, m, flange, 7.5, toward(a, way, VALVE_EARS) @ I(0, 0, 0.6), [circle(0, 0, 16, 24), circle(-29, 0, 4.4, 12), circle(29, 0, 4.4, 12)], bevel=0.8)
    hot = fillet([(-46, -9), (-16, -22), (16, -22), (46, -9), (46, 9), (16, 22), (-16, 22), (-46, 9)], 8)
    slab(g, m, hot, 7.5, toward(a, way, HOT_EARS) @ I(0, 0, long - 8), [circle(0, 0, 16, 24), circle(-37, 0, 4.4, 12), circle(37, 0, 4.4, 12)], bevel=0.8)
    # Its dimples: they hold the sheet off the tubes.
    for x, y, z in ((1, 16, 48), (1, -16, 48), (1, 0, 66), (1, 16, 84), (1, -16, 84)):
        out = (place.to_3x3() @ Vector((x, 0, 0))).normalized()
        drum(g, m, place @ Vector((21.8 * x, y, z)), out, 3.4, 1.2, 0.4, 10)
    tab(g, m, a + way * 120 + Vector((52, 22, 0)), (0, 1, 0), (-1, -0.2, 0), 26, 22, 3, 8.6)
    return g


VENT = [Vector(p) for p in ((-178.1, 839, 328), (-179, 847.5, 313), (-180, 851, 296), (-180, 836, 274), (-181, 822, 256), (-182, 815, 231))]

# ---------------------------------------------------------------- Together

# Meant: hoses over their pipes, bolts in their threads, the filter between both halves, and the sensor in its tube.
MEANT = [('egr-valve-gasket', 'egr-'), ('egr-pipe-gasket', 'egr-'), ('egr-cooler-gasket', 'egr-cooler$'), ('egr-inlet-gasket', 'intake-manifold$'), ('egr-inlet-gasket', 'egr-pipe$'), ('air-hose-union', 'air-hose-elbow$'), ('air-hose-union', 'crankcase-hose$'), ('air-hose-elbow', 'look-air-box-lid'), ('air-hose-elbow', 'air-silencer-small$'), ('air-hose-elbow', 'crankcase-hose$'), ('air-hose-lower', 'air-silencer-small$'), ('air-hose-lower', 'throttle-body$'), ('air-hose-clamp-', 'air-hose-'), ('air-hose-clamp-', 'air-silencer-small$'), ('air-hose-clamp-throttle', 'throttle-body$'), ('air-hose-clamp-lid', 'look-air-box-lid'), ('air-hose-clamp-lid', 'air-flow-sensor$'),
         ('air-inlet', 'air-box-case'), ('intake-manifold$', 'throttle-body$'), ('air-filter', 'air-box-case'), ('air-filter', 'look-air-box-lid'), ('air-flow-sensor$', 'look-air-box-lid'), ('air-flow-sensor$', 'air-hose-elbow'), ('air-flow-sensor-bolt', ''), ('air-box-clip', ''), ('look-air-box-clip', ''), ('look-throttle-plate', 'throttle'), ('look-air-box-lid', 'air-box-case'), ('crankcase-hose$', 'look-air-box-lid'), ('crankcase-hose$', 'head-cover$'), ('crankcase-hose-clamp', ''), ('crankcase-hose-clamp', 'head-cover$'),
         ('intake-manifold-seal', ''), ('egr-pipe', 'egr-valve'), ('look-egr-valve-plunger', 'egr-valve'), ('look-egr-valve-plunger', 'egr-cooler$'), ('look-egr-valve-rotor', 'egr-valve'), ('egr-pipe', 'intake-manifold$'), ('egr-cooler', 'egr-valve'), *((f'{one}-bolt', '') for one in ('air-box', 'air-inlet', 'intake-manifold', 'throttle-body', 'air-flow-sensor', 'egr-pipe', 'egr-valve'))]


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
    part('air-hose-union', root, Vector((-176, 818, 366)), union(), out=[-0.05, 0.34, -0.05])
    part('air-hose-clamp-lid', root, ELBOW[1], band(ELBOW[1] - _way * 2, _way, 40, (0, 0.2, 1)), out=[0.02, 0.36, 0])
    part('air-hose-clamp-elbow', root, ELBOW[-1], band(ELBOW[-1] + Vector((0, 13, -8)), ELBOW[-2] - ELBOW[-1], 39.4, (0.6, 0.2, 0.8)), out=[-0.05, 0.23, 0.03])
    part('air-silencer-small', root, (-163, 740, 434), silencer(), out=[-0.05, 0.17, 0.05])
    part('air-hose-lower', root, (-163, 680, 434), lower_hose(), out=[-0.05, 0.1, 0.05])
    part('air-hose-clamp-upper', root, (-163, 698, 434), band((-163, 701, 432.5), (0, 1, 0), 36, (0.3, 0, 1)), out=[-0.05, 0.13, 0.07])
    part('air-hose-clamp-throttle', root, THROTTLE_AT + OUT * 73, band(THROTTLE_AT + OUT * 72, OUT, 36.4, (0.3, 0, 1)), out=[-0.05, 0.07, 0.07])
    part('air-inlet', root, (-300, 740, 460), inlet(), out=[-0.14, 0.14, 0.1])
    part('crankcase-hose', root, VENT[2], hose(Geo(), VENT, 24, 3.9), out=[-0.05, 0.36, -0.08])
    clamps('crankcase-hose-clamp', root, VENT, 'spring-clamp-9613641901', 8)

    # Below this mount, the throttle's axes are those that it's drawn in, also for its hybrid.
    seat = mount('mount-throttle', root, THROTTLE_AT, OUT, SEAT.col[0].to_3d())
    part('throttle-body', seat, THROTTLE_AT, Geo().put(throttle(), SEAT), out=turned_out(seat, [-0.02, 0.03, 0.06]))
    part('throttle-plate', 'throttle-body', SEAT @ Vector((0, PLATE_AT, 0)), Geo().put(butterfly(), SEAT), moves=True)
    part('intake-manifold', root, (-130, 640, 340), manifold(), out=[0, -0.12, 0.12])
    part('intake-manifold-seal', root, FACE @ Vector((131, 0, 0)), port_seals(), out=[0, -0.1, 0.06])
    f = (0, 0, 1)
    bolts('intake-manifold-bolt', root, [FACE @ Vector((x, y, 12.2)) for x, y in MOUNTS], FACE.to_3x3() @ Vector(f), 'bolt-9155180835', way=[0, -0.1, 0.2])
    bolts('throttle-body-bolt', root, [SEAT @ Vector((a, EAR, b)) for a, b in THROTTLE_BOLTS], OUT, 'bolt-9167180650', way=[-0.02, 0.12, 0.06])

    part('egr-valve', root, VALVE, egr_valve(), out=[0.12, 0.1, 0])
    # Its axis is the motor's: [0, 1, 0] below this mount.
    inside = mount('mount-egr-valve', 'egr-valve', VALVE, MOTOR_WAY)
    part('egr-valve-plunger', inside, VALVE, plunger(), moves=True, out=[0, -0.07, 0])
    part('egr-valve-rotor', inside, VALVE, rotor(), moves=True, out=[0, 0.07, 0])
    for name, which, at, out in (('egr-valve-gasket', 'valve', COOLER[0], [0.12, 0.08, -0.05]), ('egr-pipe-gasket', 'pipe', EGR[-1], [0.1, 0.08, 0.03]), ('egr-cooler-gasket', 'cooler', COOLER[1], [0.12, 0.02, -0.18]), ('egr-inlet-gasket', 'inlet', EGR[0], [0.04, 0.03, 0.05])):
        part(name, root, at, egr_gasket(which), out=out)
    part('egr-pipe', root, EGR[2], egr_pipe(), out=[0.08, 0.05, 0.05])
    part('egr-cooler', root, COOLER[0], egr_cooler(), out=[0.12, 0.04, -0.12])
    way = Vector(EGR_WAY).normalized()
    bolts('egr-pipe-bolt', root, [EGR[0] + Vector((7.1, 0, s * 19)) for s in (1, -1)], (1, 0, 0), 'bolt-9155180616', way=[0.14, 0.05, 0.05])
    on = toward(EGR[-1], EGR_WAY, EGR_EARS)
    bolts('egr-valve-bolt', root, [on @ Vector((s * 19, 0, -7.1)) for s in (1, -1)], -way, 'bolt-9155180616', way=[0.1, 0.07, 0.1])
    feet = [Vector(p) for p in FEET]
    bolts('air-box-bolt', root, [p + Vector((0, 7.4, 0)) for p in feet], (0, 1, 0), 'bolt-9155180625', way=[0, 0.1, 0])
    bolts('air-inlet-bolt', root, [Vector(p) + Vector((0, 7.4, 0)) for p in CAVE_FEET], (0, 1, 0), 'bolt-9155180625', way=[-0.14, 0.24, 0.1])


if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'intake.glb'))
