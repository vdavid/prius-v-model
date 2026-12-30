"""
What runs from the brake booster of a Prius Plus (ZVW40, left-hand drive) to its four corners: tubes, unions, clips, and hoses, the pump that
feeds the booster, the parking brake's two rear cables, and the wheels' speed sensors with their cables.

    blender/make.sh brake-lines

In the car's millimeters: x to its left, y up from the ground, z to the front from between the axles. `lines.json` has what the crash lab's
photos from below show. `front-left-lines` and `rear-left-lines` are the left corners, and right.mjs mirrors them; tubes are drawn for both
sides, since they differ. What a knuckle or the axle's arm carries is below `front-line-knuckle` and `rear-line-arm`.
"""
import json
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
import bay
from details import boot, has, raised, rib, sticker, taped
from bay import bolts, clamps, drum, hose, part, pillow, plug, spout, stack, tab, toward
from kit import Geo, begin, box, cast, circle, fillet, finish, flex, frame, lathe, node, rect, revolve, size, slab, spline, tube

CAR = Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # bay.py's helpers draw in the car's axes here
BLACK, ALU, SHEET, DARK, ZINC = 'plastic-black', 'aluminum-cast', 'steel-galvanized', 'paint-black', 'steel-zinc-plated'
LEFT, UP, FRONT = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
with open(os.path.join(HERE, 'lines.json'), encoding='utf8') as file:
    LINES = {name: [Vector(p) for p in points] for name, points in json.load(file).items() if isinstance(points, list)}
# Both floor tubes meet their hoses straight: their last corner lies within what the photos allow (± 15).
for _one in ('tubeRight', 'tubeLeft'):
    _end = LINES[_one][-1]
    LINES[_one][-2] = _end + Vector((math.copysign(1.5, _end.x), 0, 17))
with open(os.path.join(HERE, '../brakes-and-wheels/layout.json'), encoding='utf8') as file:
    HOLD = {corner: Vector(one['hose'][-1]) for corner, one in json.load(file).items()}

TUBE = size(2.38, 'published', 'steel brake tube is 4.76 mm across, for M10x1 unions') + 0.2
BORE = size(1.68, 'published', 'a wall of 0.7 mm is usual for 4.76 mm tube, and `TUBE` is drawn 0.2 thicker')
WAYS = {}  # each line's middle, for the test in blender/leak-systems.mjs
NUT = size(10, 'published', 'the wrench on an M10x1 union')


def line(points, radius=TUBE, mat=SHEET, nuts=(True, True), bend=22, name=None):
    """A steel tube: straight between its bends, with a union nut on each end."""
    points = [Vector(p) for p in points]
    path = [points[0]]
    for a, b, c in zip(points, points[1:], points[2:]):
        r = min(bend, (a - b).length * 0.45, (c - b).length * 0.45)
        p, q = b + (a - b).normalized() * r, b + (c - b).normalized() * r
        path += [p.lerp(b, t).lerp(b.lerp(q, t), t) for t in (k / 5 for k in range(6))]
    path.append(points[-1])
    # `tube` smooths through its points, so they have to be close together.
    dense = [path[0]]
    for a, b in zip(path, path[1:]):
        n = max(1, round((b - a).length / 30))
        dense += [a.lerp(b, k / n) for k in range(1, n + 1) if (b - a).length > 0.01]
    if name:
        WAYS[name] = [[round(c, 1) for c in p] for p in spline(dense, 9)]
    g = hose(Geo(), dense, 2 * radius, radius - BORE, mat, 9, 12)
    for wanted, at, to in ((nuts[0], points[0], points[1]), (nuts[1], points[-1], points[-2])):
        if wanted:
            way = (to - at).normalized()
            wide = NUT / 2 / math.cos(math.pi / 6)
            revolve(g, ZINC, [(BORE + 0.2, -7), (5, -7), (5, 2), (BORE + 0.2, 2)], toward(at, way), 16)
            revolve(g, ZINC, [(TUBE, 2), (wide, 2), (wide, 12), (TUBE + 1, 15), (TUBE, 15)], toward(at, way), 6, sharp=30)
    return has(g, 'pipe', 'shape')


def rubber(points, r=5.2, cuffs=(24, 24), mat='rubber', name=None):
    """A brake hose with the steel sleeves that grip its ends."""
    points = [Vector(p) for p in points]
    if name:
        WAYS[name] = [[round(c, 1) for c in p] for p in spline(points, 7)]
    g = hose(Geo(), points, 2 * r, r - 1.6, mat, 7, 14)
    for at, to, long in ((points[0], points[1], cuffs[0]), (points[-1], points[-2], cuffs[1])):
        if long:
            revolve(g, ZINC, [(5, -1), (5.4, -1), (6.8, 0), (6.8, long), (5.6, long + 1), (5, long + 1)], toward(at, to - at), 16)
            # Where the sleeve is squeezed onto the rubber.
            for k in (0.35, 0.65):
                revolve(g, ZINC, [(6.6, long * k - 1.6), (7.3, long * k - 1), (7.3, long * k + 1), (6.6, long * k + 1.6)], toward(at, to - at), 8)
    return has(g, 'pipe', 'shape')


def bent(name, parent, geo, ends, start, stop, **extras):
    flex(name, parent, Geo().put(geo, CAR), ends, CAR @ Vector(start), CAR @ Vector(stop), **extras)


def along(points, share):
    """A place on a line by its share of the length, and the way there."""
    whole = spline(points, 6)
    i = min(len(whole) - 2, max(1, round(share * (len(whole) - 1))))
    return whole[i], (whole[i + 1] - whole[i - 1]).normalized()


def nearest(points, z, after=0):
    """A place on a line by its z, and the way there."""
    whole = spline(points, 4)[after:]
    i = min(range(1, len(whole) - 1), key=lambda k: abs(whole[k].z - z))
    return whole[i], (whole[i + 1] - whole[i - 1]).normalized()


def u_clip(at, way, across):
    """90468-08035: the fork that locks a hose's end into its bracket."""
    f = toward(at, way, across)
    outline = [(-13, -11), (13, -11), (13, 13), (7, 13), (6.6, 0), (4.6, -4.6), (0, -6.6), (-4.6, -4.6), (-6.6, 0), (-7, 13), (-13, 13)]
    return has(slab(Geo(), ZINC, outline, 1.4, f, (), 0.3), 'clips')


def push_clip(at, way, out=UP, twin=0):
    """A plastic clip that holds one or two tubes and is pushed into the body: its foot points along `out`."""
    way, out = Vector(way).normalized(), Vector(out)
    out = (out - way * way.dot(out)).normalized()
    f = toward(at, way, out.cross(way))
    wide = 8 + twin
    g = slab(Geo(), BLACK, fillet([(-wide, -7), (wide, -7), (wide, 7), (-wide, 7)], 2, 2), 14, f @ Matrix.Translation((0, 0, -7)), [circle(x, 0, TUBE + 0.1, 14) for x in ((-twin / 2, twin / 2) if twin else (0,))], 0.5)
    lathe(g, BLACK, [(9, 7), (10, 8.4), (3.4, 8.6), (3.4, 14), (4.4, 15), (2, 21)], toward(at, out), 14)
    return has(g, 'clips', 'molding')


def band(at, way, r, reach=26, wide=16, mat=SHEET, ear=None):
    """A sheet band around a cable or hose, with an ear for its bolt. Returns where the bolt presses, too."""
    way = Vector(way).normalized()
    ear = Vector(ear) if ear is not None else way.cross(UP)
    ear = (ear - way * way.dot(ear)).normalized()
    normal = ear.cross(way)
    if normal.y > 0:
        normal = -normal
    g = revolve(Geo(), mat, [(r, -wide / 2), (r + 1.6, -wide / 2), (r + 1.6, wide / 2), (r, wide / 2)], toward(at, way), 20)
    end = Vector(at) + ear * reach - normal * r
    tab(g, mat, end, normal, -ear, reach - 2, wide, 1.8, 7)
    return has(g, 'clamp', 'pressing', 'flange', 'holes'), end + normal * 1.8, normal


# ---------------------------------------------------------------- From the booster to the front

BLOCK = size(Vector((318, 767, 1400)), 'guessed', 'the ports on the booster\'s front block, by the line diagram: which one feeds which wheel is a guess')
PORT = {name: BLOCK + Vector((0, y, z)) for name, y, z in (('front-right', 14, -16), ('rear-right', 14, 0), ('front-left', 14, 16), ('rear-left', -12, -10), ('pump', -12, 12))}
WAY = size(Vector((185, 560, 1206)), 'guessed', 'where the two joints for the rear tubes sit on the firewall')
UNION = size(Vector((462, 600, 1330)), 'guessed', 'where the front hose starts, on the wheel house\'s inner wall')
RIGHT = Vector((-1, 1, 1))


def flip(points):
    return [Vector((-p[0], p[1], p[2])) for p in points]


FRONT_RIGHT = [PORT['front-right'], (300, 781, 1384), (284, 752, 1330), (270, 700, 1240), (232, 690, 1215), (100, 690, 1202), (-200, 690, 1202), (-380, 690, 1202), (-436, 686, 1240), (-450, 676, 1290), (-462, 656, 1329), *flip([UNION])]
FRONT_LEFT = [PORT['front-left'], (302, 781, 1416), (292, 752, 1424), (296, 690, 1410), (318, 648, 1382), (372, 644, 1350), (424, 646, 1330), (450, 652, 1330), (462, 640, 1330), UNION]
TO_PUMP = [PORT['pump'], (302, 755, 1412), (278, 738, 1404), (276, 680, 1392), (286, 648, 1340), (320, 646, 1296), (343, 643, 1278), (347, 614, 1276)]
REAR_1 = [PORT['rear-right'], (296, 781, 1398), (270, 750, 1330), (236, 700, 1238), (190, 660, 1212), (176, 630, 1206), (176, 584, 1206)]
REAR_2 = [PORT['rear-left'], (298, 755, 1388), (276, 738, 1332), (250, 690, 1240), (220, 678, 1200), (196, 660, 1190), (194, 626, 1200), (194, 584, 1206)]


def joint_block():
    """90412-10279: a sheet on the firewall with two joints, one for each rear tube."""
    g = slab(Geo(), SHEET, fillet([(-24, -20), (24, -20), (24, 20), (-24, 20)], 4, 3), 2, frame((185, 560, 1194), (1, 0, 0), (0, 1, 0)), (), 0.4)
    slab(g, SHEET, fillet([(-12, 18), (12, 18), (12, 46), (0, 54), (-12, 46)], 4, 3), 2, frame((185, 560, 1194), (1, 0, 0), (0, 1, 0)), [circle(0, 38, 3.4, 12)], 0.4)
    for x in (176, 194):
        revolve(g, ZINC, [(4.9, -24), (7.5, -24), (7.5, 24), (4.9, 24)], toward((x, 560, 1206), UP), 6, sharp=30)
    return has(g, 'machined', 'pressing', 'holes')


def hold_bracket(x):
    """The bracket on the wheel house's wall that the hose's upper end sits in."""
    s = 1 if x > 0 else -1
    g = slab(Geo(), SHEET, fillet([(-15, -14), (15, -14), (15, 16), (-15, 16)], 4, 3), 2.4, toward((x, 576, 1330), UP, LEFT), [circle(0, 0, 7.4, 16)], 0.4)
    slab(g, SHEET, fillet([(-16, 0), (16, 0), (16, 34), (-16, 34)], 5, 3), 2.4, frame((x - s * 15, 576, 1330), (0, 0, s), (0, 1, 0)), [circle(0, 22, 3.4, 12)], 0.4)
    return has(g, 'pressing', 'flange', 'holes')


# ---------------------------------------------------------------- The pump that feeds the booster

# Toyota's instructions for changing it (toyota-d0h) draw it in place: it lies across the car, under the booster and the fluid's tank. Its block is on the
# engine's side with the fuel tubes beside it, both cans point to the left, and their studs go through a sheet there, one beside the bulkhead and
# one in front of it. The drive motor's cable passes below and beside it. No numbers there, so its place is the room that all of that leaves.
AT = size(Vector((403, 571, 1240)), 'guessed', 'see above: ± 50. That it lies across the car, and which end is where, is sure')
PUMP = Vector((420, 505, 1266))  # where it's drawn, with its cans to the front. `PLACE` turns it and moves it to `AT`.
PLACE = Matrix.Translation(AT) @ Matrix(((0, 0, 1, 0), (0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 0, 1))) @ Matrix.Translation(-PUMP)


def placed(g):
    return Geo().put(g, PLACE)


def way_(v):
    return PLACE.to_3x3() @ Vector(v)



MOTOR, TANK = PUMP + Vector((-39, 0, 0)), PUMP + Vector((41, 0, 0))


def pump():
    """47070-12020: a motor and a black pressure tank side by side on one block of aluminum, each on a stud."""
    g = Geo()
    z0, z1 = PUMP.z - 78, PUMP.z - 40
    shapes = [box(Geo(), ALU, -z1, -z0, -(PUMP.x + 72), -(PUMP.x - 74), PUMP.y - 26, PUMP.y + 26, 0), box(Geo(), ALU, -z1 + 2, -z0 + 6, -(PUMP.x + 30), -(PUMP.x - 40), PUMP.y - 34, PUMP.y + 38, 0)]
    shapes += [Geo().put(drum(Geo(), ALU, MOTOR - FRONT * 80, FRONT, 38, 48, 3), CAR), Geo().put(drum(Geo(), ALU, TANK - FRONT * 76, FRONT, 26, 40, 3), CAR)]
    shapes += [Geo().put(drum(Geo(), ALU, PUMP + Vector((s * 66, 14, -60)), Vector((s, 0, 0)), 11, 16, 2), CAR) for s in (-1, 1)]
    # The pressure tube's port. What's further in isn't drawn.
    end, way = PLACE.inverted() @ Vector(TO_PUMP[-1]), UP
    port = Geo().put(revolve(Geo(), ALU, [(0, -10), (4.7, -10), (4.7, 40), (0, 40)], toward(end, way), 20), CAR)
    g.put(cast(Geo(), ALU, shapes, 5000, [port], voxel=1.8), CAR.inverted())
    lathe(g, 'aluminum-machined', [(37, -34), (37, 42), (33, 50), (30, 51), (12, 52), (0.01, 52)], toward(MOTOR, FRONT), 36)
    lathe(g, DARK, [(26, -40), (36, -36), (38.5, -28), (38.5, 40), (35, 50), (26, 56), (12, 57), (0.01, 57)], toward(TANK, FRONT), 36)
    revolve(g, 'label-yellow', [(38.4, -14), (38.8, -14), (38.8, 26), (38.4, 26)], toward(TANK, FRONT), 24, 20, 150)
    # The warning on the tank, in black bars on yellow, the seam around the motor's can, and the two screws and plugs in the block.
    for z in range(-10, 24, 4):
        revolve(g, 'label-gray', [(38.7, z), (38.95, z), (38.95, z + 1.6), (38.7, z + 1.6)], toward(TANK, FRONT), 20, 30, 78 + 40 * (z % 3 > 0))
    revolve(g, 'aluminum-machined', [(36.8, -30), (38.4, -29.4), (38.4, -26.6), (36.8, -26)], toward(MOTOR, FRONT), 36)
    for x, y in ((-60, 18), (-60, -18), (22, 28), (60, -18)):
        lathe(g, ZINC, [(6, 0), (6, 4), (5, 5)], toward((PUMP.x + x, PUMP.y + y, z0 + 0.4), -FRONT), 6)
    raised(g, ALU, toward((PUMP.x - 20, PUMP.y - 26, z0 + 18), -UP, LEFT), '1M-4', 8, 0.8)
    has(g, 'sticker', 'bolt', 'letters')
    for at, z in ((MOTOR, 50), (TANK, 55)):
        lathe(g, ZINC, [(4, z), (4, z + 30), (3, z + 31)], toward(at, FRONT), 12)
    # Two plugs on the motor's side, a pipe for the tank's hose, and the port of the pressure tube.
    for y in (-10, 14):
        plug(g, MOTOR + Vector((-34, y, -22)), (-1, 0, 0), UP, 20, 14, 26, 2, mat='plastic-gray')
    spout(g, ZINC, INLET, UP, 9.5, 6, 26)
    revolve(g, ZINC, [(5, -8), (8, -8), (8, 8), (5, 8)], toward(end, way), 6, sharp=30)
    return g


INLET = PUMP + Vector((14, 34, -58))
_in = PLACE @ INLET
FEED = [(436, 825, 1444), (449, 800, 1452), (464, 745, 1448), (470, 692, 1412), (471, 670, 1362), (466, 662, 1318), (436, 652, 1282), (386, 648, 1244), _in + UP * 36 + LEFT * 6, _in + UP * 18, _in + UP * 4]
WALLS = (PUMP.z + 58, PUMP.z - 94)


def pump_bracket():
    """44590: a trough of black sheet, with two ears that the pump's studs reach through on rubber, and three feet."""
    g = Geo()
    z = WALLS[0] + 6
    ears = [(PUMP.x - 68, 452), (PUMP.x + 70, 452), (PUMP.x + 70, 512), (PUMP.x + 58, 530), (PUMP.x + 24, 530), (PUMP.x + 12, 500), (PUMP.x - 10, 500), (PUMP.x - 22, 530), (PUMP.x - 56, 530), (PUMP.x - 68, 512)]
    slab(g, DARK, fillet(ears, [6, 6, 14, 14, 14, 10, 10, 14, 14, 14], 4), 2.6, frame((0, 0, z), LEFT, UP), [circle(p.x, p.y, 13, 20) for p in (MOTOR, TANK)], 0.5)
    slab(g, DARK, fillet([(PUMP.x - 68, -z), (PUMP.x + 70, -z), (PUMP.x + 60, -WALLS[1]), (PUMP.x - 58, -WALLS[1])], [2, 2, 14, 14], 3), 2.6, frame((0, 452, 0), LEFT, -FRONT), [circle(PUMP.x, -PUMP.z, 22, 20), circle(PUMP.x - 38, -(WALLS[1] + 26), 6.4, 14), circle(PUMP.x + 38, -(WALLS[1] + 26), 6.4, 14)], 0.5)
    # Up beside the block, toward the second bracket.
    slab(g, DARK, fillet([(-(WALLS[1] + 4), 450), (-(WALLS[1] + 40), 450), (-(WALLS[1] + 34), 548), (-(WALLS[1] + 10), 548)], 6, 3), 2.6, frame((PUMP.x + 84, 0, 0), -FRONT, UP), [circle(-(WALLS[1] + 22), 536, 3.6, 12)], 0.5)
    box(shape := Geo(), DARK, PUMP.x + 60, PUMP.x + 86.6, 450, 453, WALLS[1] + 6, WALLS[1] + 40, 0.8)
    g.put(shape, Matrix.Identity(4))
    for x, y, zz, way in FEET:
        slab(g, DARK, fillet([(-16, -18), (16, -18), (16, 18), (-16, 18)], 8, 3), 2.6, toward((x, y, zz), way, FRONT), [circle(0, 0, 4.6, 14)], 0.5)
    for x in (PUMP.x - 36, PUMP.x + 40):
        g.put(rib(Geo(), DARK, frame((x, 454.4, 0), -FRONT, LEFT), (-(WALLS[1] + 44), 0), (-(WALLS[0] - 16), 0), 3, 8), Matrix.Identity(4))
    has(g, 'pressing', 'beads', 'flange', 'holes')
    for (x, y, zz, _), up in zip(FEET, (14, 14)):
        box(shape := Geo(), DARK, x - 2, x + 2, y + up, 453, zz - 14, zz + 14, 0.8)
        g.put(shape, Matrix.Identity(4))
    return g


FEET = [(PUMP.x + 62, 424, PUMP.z + 24, LEFT), (PUMP.x + 62, 424, PUMP.z - 40, LEFT)]


def pump_strap():
    """44595: the second bracket, from the first one up, with a short foot toward the bulkhead."""
    x = PUMP.x + 87
    g = slab(Geo(), DARK, fillet([(-(WALLS[1] + 8), 520), (-(WALLS[1] + 36), 520), (-(WALLS[1] + 32), 556), (-(WALLS[1] + 12), 556)], 5, 3), 2.4, frame((x, 0, 0), -FRONT, UP), [circle(-(WALLS[1] + 22), 536, 3.6, 12)], 0.5)
    return has(slab(g, DARK, fillet([(-15, -(WALLS[1] + 12)), (-15, -(WALLS[1] + 32)), (2.4, -(WALLS[1] + 32)), (2.4, -(WALLS[1] + 12))], 4, 3), 2.4, frame((x, 553.6, 0), LEFT, -FRONT), [circle(-6, -(WALLS[1] + 22), 3.6, 12)], 0.5), 'pressing', 'flange', 'holes')


def bush(at, way, r=17, hole=6.4, thick=12):
    """A rubber ring with notches: its groove holds the sheet."""
    f = toward(at, way)
    g = revolve(Geo(), 'rubber', [(hole, -thick / 2), (r, -thick / 2), (r, -2), (13, -1.6), (13, 1.6), (r, 2), (r, thick / 2), (hole, thick / 2)], f, 28)
    for k in range(8):
        t = math.tau * k / 8
        slab(g, 'rubber', rect(-2, 2, r - 2, r + 1), 3, f @ Matrix.Rotation(t, 4, 'Z') @ Matrix.Translation((0, 0, 2.4)), (), 0.3)
    return g


def collar(at, way):
    return revolve(Geo(), ZINC, [(4.2, -9), (6.3, -9), (6.3, 8), (10, 8), (10, 9.6), (4.2, 9.6)], toward(at, way), 18)


# ---------------------------------------------------------------- What the front wheel takes along

STRUT = Vector((570.5, 592, 1359.6))  # the tube's middle, at the height of the ear


def strut_ear():
    """The ear on the strut that the hose passes through, with the sleeve that grips it."""
    out = HOLD['front'] - STRUT
    out.y = 0
    far, out = out.length, out.normalized()
    side = UP.cross(out)
    g = slab(Geo(), ZINC, fillet([(-13, 24), (13, 24), (13, far + 12), (-13, far + 12)], [2, 2, 9, 9], 3), 2.6, frame((STRUT.x, 596, STRUT.z), side, out), [circle(0, far, 6.6, 16)], 0.4)
    slab(g, ZINC, fillet([(-13, -26), (13, -26), (13, 6), (-13, 6)], 5, 3), 2.6, frame(STRUT + out * 24.4 + UP * -1, side, UP), [circle(0, -14, 4.6, 14)], 0.4)
    has(g, 'clips', 'pressing', 'holes', 'flange')
    return g, STRUT + out * 27 + UP * -15, out


HOSE_FRONT = [HOLD['front'] + Vector((-0.1, -4, -1)), HOLD['front'] + Vector((-0.7, -30, -7)), (592, 538, 1420), (570, 496, 1424), (524, 463, 1402), (481, 492, 1357), (462, 546, 1336), (462, 587, 1330)]
SENSOR = size(Vector((712, 414, 1385)), 'guessed', 'on the knuckle, above the hub, between its bolts: no photo shows it in place')
SENSOR_WAY = (Vector((752, 344, 1386)) - SENSOR).normalized()
WIRE_LOW = [SENSOR - SENSOR_WAY * 16, (692, 452, 1372), (668, 484, 1332), (642, 520, 1318), (618, 566, 1352), (612, 606, 1378)]
WIRE_BEND = [(612, 606, 1378), (606, 636, 1374), (594, 652, 1322), (554, 608, 1276), (510, 632, 1254), (494, 706, 1262)]
WIRE_BODY = [(494, 706, 1262), (486, 740, 1250), (482, 778, 1236), (482, 812, 1226)]


def speed_sensor():
    """89542-12080: a plastic body with a flange, whose tip reads the magnets in the hub's bearing."""
    f = toward(SENSOR, SENSOR_WAY, LEFT)
    g = lathe(Geo(), BLACK, [(0.01, -14), (6, -14), (8.5, -12), (8.5, 0), (8.9, 2), (8.9, 25), (8, 27), (0.01, 27)], f, 20)
    slab(g, BLACK, fillet([(-11, -11), (11, -11), (11, 26), (-11, 26)], [9, 9, 10, 10], 3), 5, f @ Matrix.Translation((0, 0, -2)), [circle(0, 17, 3.4, 12)], 0.6)
    return has(g, 'molding', 'holes', 'letters', 'bosses'), f @ Vector((0, 17, -2)), -SENSOR_WAY


def wire(points, r=2.5):
    return has(tube(Geo(), 'rubber', [Vector(p) for p in points], r, 8, 8), 'wires', 'tape')


def grommet(at, way, r=14):
    return lathe(Geo(), 'rubber', [(3, -12), (7, -10), (r, -2), (r, 0), (r - 3, 1), (r - 3, 3), (r - 1, 4), (r - 4, 9), (3, 10)], toward(at, way), 20)


# ---------------------------------------------------------------- What the rear axle takes along

REAR_UNION = LINES['tubeLeft'][-1]
ARM_HOLD = size(Vector((474, 276, -1056)), 'measured', 'where a strap on the axle holds the first rear hose: NHTSA\'s photo from below')
HOSE_REAR = [REAR_UNION + FRONT * -4, REAR_UNION + FRONT * -26, (481, 266, -998), (477, 270, -1026), ARM_HOLD + FRONT * 4]
ARM_TUBE = [ARM_HOLD + FRONT * -1, (471, 278, -1082), (466, 312, -1104), (464, 366, -1136), (470, 388, -1180), (504, 390, -1232), (560, 380, -1290), HOLD['rear'] + Vector((-10, -11, 24)), HOLD['rear'] + Vector((-2.2, -2.4, 5.4))]
WIRE_HUB = [(728, 330, -1390), (706, 340, -1386), (680, 400, -1340), (640, 432, -1300), (586, 424, -1220), (556, 420, -1130), (548, 416, -1060)]
WIRE_REAR = [(548, 416, -1060), (546, 424, -1030), (540, 420, -985), (536, 440, -950), (530, 480, -935)]
WIRE_IN = [(530, 480, -935), (524, 540, -930), (520, 610, -935), (518, 668, -950)]


def arm_strap():
    """The end of the first hose, bolted to the axle by its ear."""
    g = slab(Geo(), ZINC, fillet([(-14, -13), (14, -13), (14, 13), (-14, 13)], 4, 3), 2.4, frame(ARM_HOLD, LEFT, UP), [circle(0, 0, 6.6, 16)], 0.4)
    slab(g, ZINC, fillet([(10, -9), (60, 1), (60, 19), (10, 9)], 4, 2), 2.4, frame(ARM_HOLD, LEFT, UP), [circle(48, 8, 4.4, 12)], 0.4)
    return has(g, 'clamp', 'pressing', 'holes', 'flange')


TUBE_END = LINES['cableArm'][-1]


def rear_wire():
    """What the cable pulls: its wire, with the ball that sits in the lever's hook."""
    end = Vector((769.6, 269, -1431))
    g = tube(Geo(), 'steel-bare', [end, end.lerp(TUBE_END, 0.5), TUBE_END, TUBE_END + (end - TUBE_END) * -0.2], 1.6, 8, 8)
    drum(g, ZINC, end - LEFT * 4.5, LEFT, 4, 9, 0.6)
    # The spring that pushes the lever back.
    turns = []
    a, b = end + FRONT * 5, end.lerp(TUBE_END, 0.8)
    for k in range(9 * 8 + 1):
        t = k / (9 * 8)
        turns.append(a.lerp(b, t) + LEFT * 4.6 * math.cos(math.pi * k / 4) + UP * 4.6 * math.sin(math.pi * k / 4))
    return has(g, 'machined', 'shape', 'holes'), turns


def cable(points, r=5.0, thick=()):
    """The cable's outer tube, with a thicker rubber on part of it."""
    g = tube(Geo(), 'rubber', points, r, 8, 12)
    for a, b in thick:
        whole = spline(points, 8)
        n = len(whole) - 1
        tube(g, 'rubber', whole[round(a * n):round(b * n) + 1:2], r + 1.8, 8, 12)
    return has(g, 'machined', 'shape')


# ---------------------------------------------------------------- Together

MEANT = [('front-brake-union', 'front-brake-hose'), ('front-brake-union', 'brake-tube'), ('front-brake-union', 'front-hose-'), ('brake-tube-floor', 'rear-hose-bracket'), ('brake-tube-floor', 'rear-brake-hose'), ('brake-tube', 'brake-hose'), ('brake-tube', 'brake-tube'), ('brake-tube', 'brake-line-way'), ('brake-tube', 'front-hose-bracket'), ('brake-tube-clip', ''), ('brake-hose-clip', ''), ('brake-tube-bracket', 'brake-tube'), ('brake-booster', 'brake-tube-'), ('look-parking-brake-equalizer', 'parking-brake-cable-rear'), ('parking-cable-arm', 'look-rear-axle-arm'), ('parking-cable-bolt-arm', 'look-rear-axle-arm'), ('parking-cable-spring', 'look-parking-brake-adjuster'), ('brake-tube-clamp', ''),
         ('front-brake-hose', 'front-hose-ear'), ('front-brake-hose', 'front-hose-bracket'), ('rear-brake-hose', 'rear-hose-strap'), ('brake-tube-arm', 'rear-brake-hose'), ('brake-tube-arm', 'brake-tube'), ('brake-tube-arm', 'look-rear-axle-arm'), ('brake-pump$', 'brake-pump-'), ('brake-pump-', 'brake-pump-'), ('brake-tube-pump', 'brake-pump'), ('speed-sensor', 'speed-sensor'), ('front-speed-sensor', 'look-front-knuckle'),
         ('parking-cable', 'parking-cable'), ('parking-cable', 'parking-brake-cable-rear'), ('parking-cable', 'look-parking-brake-rear-wire'), ('parking-cable-bolt', ''), ('parking-cable-arm', 'parking-brake-plate'), ('parking-cable-saddle-arm', 'look-rear-axle-arm'),
         ('parking-cable-spring', 'look-parking-brake-lever'), ('parking-cable-spring', 'look-parking-brake-shoe'), ('look-parking-brake-rear-wire', 'look-parking-brake-shoe'), ('look-parking-brake-rear-wire', 'look-parking-brake-lever'), ('look-parking-brake-rear-wire', 'parking-brake-plate'), ('parking-cable-spring', 'parking-brake-plate'), ('parking-brake-cable-rear', 'parking-brake-cable-rear'),
         ('front-hose-ear', 'look-front-strut'), ('rear-speed-wire', 'rear-speed-wire'), ('rear-speed-wire-arm', 'look-rear-axle-arm'), ('rear-speed-wire-arm', 'rear-hub-body'), ('front-speed-wire', 'front-speed-wire'), ('front-speed-wire', 'front-speed-sensor'), ('rear-hose-strap', 'look-rear-axle-arm')]
CYCLES = {'the parking brake over its whole way': [{'parking-pedal-turn': 5 * k} for k in range(7)]}


def ring_bolt(name, parent, spots, out, shape, way):
    bolts(name, parent, spots, out, shape, way=way)


def front_corner(root):
    s = 'front-left-lines'
    node(s, root, CAR @ UNION)
    n = 'front-line-knuckle'
    node(n, s, CAR @ HOLD['front'])
    g, at, out = strut_ear()
    part('front-hose-ear', n, HOLD['front'], g, out=[0.08, 0, 0.05])
    bolts('front-hose-ear-bolt', n, [at], out, 'bolt-9155180818', way=[0.1, 0, 0.12])
    bent('front-brake-hose-upper', s, rubber(HOSE_FRONT, name='front-brake-hose-upper'), (n, s), HOSE_FRONT[0], HOSE_FRONT[-1], out=[-0.02, -0.08, 0.1])
    part('front-brake-union', s, UNION, revolve(Geo(), ZINC, [(5, -16), (7.2, -16), (7.2, -24), (6.6, -24), (6.6, -16), (6.6, -16)][:3] + [(9, -14), (9, 0), (5, 0)], toward(UNION, UP), 6, sharp=30).put(has(revolve(Geo(), 'iron-machined', [(5, -15), (8, -15), (8, -14), (5, -14)], toward(UNION, UP), 20), 'machined'), Matrix.Identity(4)))
    part('brake-hose-clip-front', s, (462, 582, 1330), u_clip((462, 578.6, 1330), UP, FRONT), out=[0, 0, 0.06])
    g, at, out = speed_sensor()
    part('front-speed-sensor', n, SENSOR, g, out=[0.02, 0.08, -0.04])
    bolts('front-speed-sensor-bolt', n, [at], out, 'bolt-91671a0616', way=[0, 0.1, -0.08])
    low = wire(WIRE_LOW)
    for share in (0.42, 0.97):
        at, way = along(WIRE_LOW, share)
        revolve(low, 'rubber', [(2.4, -6), (5.5, -5), (5.5, 5), (2.4, 6)], toward(at, way), 12)
    at, way = along(WIRE_LOW, 0.97)
    tab(low, SHEET, Vector(at) + Vector((-14, 0, 8)), (0, 1, 0), (0.86, 0, -0.5), 14, 12, 1.6, 5)
    part('front-speed-wire-low', n, WIRE_LOW[2], low, out=[0.06, 0.02, -0.06])
    bent('front-speed-wire-bend', s, wire(WIRE_BEND), (n, s), WIRE_BEND[0], WIRE_BEND[-1], out=[0.02, 0.06, -0.08])
    up = wire(WIRE_BODY)
    up.put(grommet(WIRE_BODY[1], Vector(WIRE_BODY[2]) - Vector(WIRE_BODY[1])), Matrix.Identity(4))
    plug(up, WIRE_BODY[-1], Vector(WIRE_BODY[-1]) - Vector(WIRE_BODY[-2]), UP, 18, 13, 26, 0)
    band_, at, out = band(WIRE_BODY[0], (-0.5, 0.75, -0.2), 5.6, 18, 12, ear=(-0.4, -0.2, 1))
    up.put(band_, Matrix.Identity(4))
    part('front-speed-wire-body', s, WIRE_BODY[1], up, out=[-0.02, 0.1, -0.06])
    bolts('front-speed-wire-bolt', s, [at], out, 'bolt-91671a0616', way=[0, -0.04, 0.06])


def rear_corner(root):
    s = 'rear-left-lines'
    node(s, root, CAR @ REAR_UNION)
    n = 'rear-line-arm'
    node(n, s, CAR @ ARM_HOLD)
    bent('rear-brake-hose-inner', s, rubber(HOSE_REAR, 5.2, (20, 18), name='rear-brake-hose-inner'), (s, n), HOSE_REAR[0], HOSE_REAR[-1], out=[0, -0.08, 0])
    part('rear-hose-strap', n, ARM_HOLD, arm_strap(), out=[-0.03, -0.06, 0.02])
    bolts('rear-hose-strap-bolt', n, [ARM_HOLD + Vector((48, 8, 2.4))], FRONT, 'bolt-9155180818', way=[0, 0, 0.1])
    part('brake-hose-clip-body', s, REAR_UNION, u_clip(REAR_UNION + FRONT * -8, FRONT, LEFT), out=[0, -0.05, 0.02])
    part('brake-hose-clip-arm', n, ARM_HOLD, u_clip(ARM_HOLD + FRONT * 4, FRONT, LEFT), out=[0, -0.05, 0.02])
    g = slab(Geo(), SHEET, fillet([(-14, -14), (14, -14), (14, 14), (-14, 14)], 4, 3), 2.4, toward(REAR_UNION + FRONT * -6, FRONT, LEFT), [circle(0, 0, 7.4, 16)], 0.4)
    slab(g, SHEET, fillet([(-14, 12), (14, 12), (14, 40), (-14, 40)], 4, 3), 2.4, toward(REAR_UNION + FRONT * -6, FRONT, LEFT), (), 0.4)
    has(g, 'pressing', 'flange', 'holes')
    part('rear-hose-bracket', s, REAR_UNION, g)
    part('brake-tube-arm', n, ARM_TUBE[4], line(ARM_TUBE, bend=30, name='brake-tube-arm'), out=[-0.02, 0.1, 0])
    at, way = along(ARM_TUBE, 0.66)
    g, bolt_at, out = band(at, way, TUBE + 1.4, 20, 14, ear=(1, -0.1, 0.3))
    revolve(g, 'rubber', [(TUBE, -8), (TUBE + 1.4, -8), (TUBE + 1.4, 8), (TUBE, 8)], toward(at, way), 14)
    part('brake-tube-clamp-9', n, at, g, out=[0.02, 0.13, 0])
    bolts('brake-tube-clamp-nut', n, [bolt_at], -out, 'nut-9415180600', way=[0.02, 0.17, 0])

    ends_ = (LINES['cableArm'][0], LINES['cableArm'][4])
    for side in ('left', 'right'):
        whole = LINES['cableLeft'] if side == 'left' else flip(LINES['cableRight'])
        name = f'parking-brake-cable-rear-{side}'
        g = cable(whole, 5, ((0.62, 0.72),))
        lathe(g, ZINC, [(6.4, -4), (6.4, 26), (5.2, 28)], toward(whole[0], whole[1] - whole[0]), 14)
        for k in range(3):
            revolve(g, ZINC, [(6.2, 6 + 6 * k), (7, 6.8 + 6 * k), (7, 9.2 + 6 * k), (6.2, 10 + 6 * k)], toward(whole[0], whole[1] - whole[0]), 8)
        part(name, s, whole[4], g, side=side, out=[0, -0.12, 0])
        for k, z in enumerate((-262, -470, -755, -925), 1):
            at, way = nearest(whole, z)
            g, bolt_at, out = band(at, way, 5.2, 24, 18, ear=(1, 0.05, 0))
            part(f'parking-cable-saddle-{side}-{k}', s, at, g, side=side, out=[0, -0.14, 0])
            part(f'parking-cable-bolt-place-{side}-{k}', s, bolt_at, None, side=side)
            bolts(f'parking-brake-cable-rear-bolt-{side}-{k}', f'parking-cable-bolt-place-{side}-{k}', [bolt_at], out, 'bolt-9167180614', way=[0, -0.18, 0])
    bent('parking-cable-bend', s, cable(LINES['cableArm'][:5], 6.6), (s, n), *ends_, out=[0, -0.12, 0])
    arm = LINES['cableArm'][4:]
    g = cable(arm, 5)
    lathe(g, ZINC, [(6.6, -3), (6.6, 24), (5.2, 26)], toward(arm[-1], arm[-2] - arm[-1]), 14)
    slab(g, SHEET, fillet([(-10, -10), (10, -10), (10, 30), (-10, 30)], 6, 3), 2, toward(arm[-1] + Vector((-8, 0, 8)), arm[-2] - arm[-1], UP), [circle(0, 0, 6.7, 14), circle(0, 21, 3.4, 12)], 0.4)
    part('parking-cable-arm', n, arm[1], g, out=[0, -0.12, 0])
    at, way = arm[0], (arm[1] - arm[0]).normalized()
    g, bolt_at, out = band(at, way, 6.8, 26, 18, ear=(1, 0.2, 0.6))
    part('parking-cable-saddle-arm', n, at, g, out=[0, -0.15, 0])
    bolts('parking-cable-bolt-arm', n, [bolt_at], out, 'bolt-9167180614', way=[0, -0.19, 0])
    f = toward(arm[-1] + Vector((-8, 0, 8)), arm[-2] - arm[-1], UP)
    bolts('parking-cable-bolt-plate', n, [f @ Vector((0, 21, 2))], f.col[2].to_3d(), 'bolt-91611g0612', way=[-0.04, 0, 0.08])
    g, turns = rear_wire()
    part('parking-brake-rear-wire', n, (769.6, 269, -1431), g, moves=True, out=[0, -0.03, -0.05])
    bent('parking-cable-spring', n, tube(Geo(), 'steel-bare', turns, 0.7, 3, 5), ('parking-brake-rear-wire', n), turns[0], turns[-1], straight=True, out=[0, -0.03, -0.05])

    hub = wire(WIRE_HUB)
    plug(hub, WIRE_HUB[0], Vector(WIRE_HUB[0]) - Vector(WIRE_HUB[1]), UP, 18, 16, 18, 0)
    for share in (0.45, 0.8):
        at, way = along(WIRE_HUB, share)
        revolve(hub, 'rubber', [(2.4, -6), (6, -5), (6, 5), (2.4, 6)], toward(at, way), 12)
    part('rear-speed-wire-arm', n, WIRE_HUB[2], hub, out=[0, 0.12, 0])
    bent('rear-speed-wire-bend', s, wire(WIRE_REAR), (n, s), WIRE_REAR[0], WIRE_REAR[-1], out=[0, 0.12, 0])
    up = wire(WIRE_IN)
    up.put(grommet(WIRE_IN[1], UP, 16), Matrix.Identity(4))
    plug(up, WIRE_IN[-1], (0, 1, -0.2), FRONT, 18, 13, 24, 0)
    slab(up, SHEET, fillet([(-8, -8), (40, -8), (40, 8), (-8, 8)], 4, 2), 2, toward((530, 500, -940), LEFT, FRONT), [circle(16, 0, 3.4, 12), circle(33, 0, 3.4, 12)], 0.4)
    part('rear-speed-wire-body', s, WIRE_IN[1], up, out=[0, 0.14, 0])
    f = toward((530, 500, -940), LEFT, FRONT)
    bolts('rear-speed-wire-nut', s, [f @ Vector((x, 0, 2)) for x in (16, 33)], LEFT, 'nut-9415010641', way=[0.05, 0.14, 0])


def tubes(root):
    for name, points, way in (('front-right', FRONT_RIGHT, [0, 0.12, 0]), ('front-left', FRONT_LEFT, [0.02, 0.1, 0]), ('pump', TO_PUMP, [-0.06, 0, 0]), ('rear-1', REAR_1, [-0.06, 0.05, 0]), ('rear-2', REAR_2, [-0.03, 0.05, 0]),
                              ('floor-right', LINES['tubeRight'], [0, -0.1, 0]), ('floor-left', LINES['tubeLeft'], [0, -0.1, 0])):
        part(f'brake-tube-{name}', root, Vector(points[3]), line(points, bend=26, name=f'brake-tube-{name}'), out=way)
    part('brake-line-way', root, WAY, joint_block(), out=[0, 0, 0.05])
    bolts('brake-line-way-bolt', root, [(185, 598, 1196)], FRONT, 'bolt-91671a0616', way=[0, 0, 0.1])
    for x, side in ((462, 'left'), (-462, 'right')):
        part(f'front-hose-bracket-{side}', root, (x, 576, 1330), hold_bracket(x))
    # The clips, by the numbers in the catalog's diagram.
    for name, points, share in (('1', REAR_1, 0.30), ('2', REAR_1, 0.55)):
        (a, way), (b, _) = along(points, share), along(REAR_2, share)
        mid = (a + b) / 2
        across = (a - b) - way * way.dot(a - b)
        f = toward(mid, way, across)
        half = across.length / 2
        g = slab(Geo(), BLACK, fillet([(-half - 6, -7), (half + 6, -7), (half + 6, 7), (-half - 6, 7)], 2, 2), 14, f @ Matrix.Translation((0, 0, -7)), [circle(x, 0, TUBE + 0.1, 14) for x in (-half, half)], 0.5)
        # It snaps shut: a tongue over the seam, with grips on both ends.
        for x in (-half - 6, half + 6):
            slab(g, BLACK, rect(x - 1, x + 1, -4, 4), 10, f @ Matrix.Translation((0, 0, -5)), (), 0.3)
        slab(g, BLACK, rect(-3, 3, 6.6, 9), 8, f @ Matrix.Translation((0, 0, -4)), (), 0.4)
        part(f'brake-tube-clip-{name}', root, mid, has(g, 'clips', 'molding'), out=[0, 0.05, 0.04])
    at, way = along(FRONT_RIGHT, 0.885)
    part('brake-tube-clip-3', root, at, has(grommet(at, way, 19), 'clips'), out=[0.04, 0.12, 0])
    for name, x in (('4', -240), ('5', 60)):
        part(f'brake-tube-clip-{name}', root, (x, 690, 1202), push_clip((x, 690, 1202), LEFT, -FRONT), out=[0, 0.12, 0.05])
    at, way = along(FRONT_LEFT, 0.55)
    part('brake-tube-clip-6', root, at, push_clip(at, way, UP), out=[0, 0.14, 0])
    for name, share, reach in (('7', 0.5, 24), ('8', 0.66, 30), ('9', 0.8, 26)):
        at, way = along(TO_PUMP, share)
        g, bolt_at, out = band(at, way, TUBE + 0.1, reach, 14, ear=(-1, 0.1, 0.2))
        part(f'brake-tube-bracket-{name}', root, at, g, out=[-0.09, 0, 0])
        bolts(f'brake-tube-bracket-bolt-{name}', root, [bolt_at], out, 'bolt-9167180614', way=[-0.1, -0.04, 0])
    for name, points, share, shape in (('10', FRONT_LEFT, 0.8, 'bolt-91671a0616'), ('11', FRONT_LEFT, 0.66, 'bolt-9167180614')):
        at, way = along(points, share)
        g, bolt_at, out = band(at, way, TUBE + 0.1, 22, 14, ear=(0, 0.3, -1))
        part(f'brake-tube-clamp-{name}', root, at, g, out=[0, 0.13, -0.03])
        bolts(f'brake-tube-clamp-bolt-{name}', root, [bolt_at], out, shape, way=[0, 0.1, -0.06])
    right, left = LINES['tubeRight'], LINES['tubeLeft']
    spots = [('14', right, -486), ('15-1', right, -364), ('15-2', right, -600), ('15-3', right, -712), ('15-4', left, -446), ('12', left, -600), ('15-5', left, -719)]
    for name, points, z in spots:
        at, way = nearest(points, z)
        part(f'brake-tube-clip-{name}', root, at, push_clip(at, way, UP), out=[0, -0.13, 0])


def pump_parts(root):
    left = way_(FRONT)
    part('brake-pump', root, AT, placed(pump()), out=[0, 0.1, 0])
    part('brake-pump-bracket', root, AT - UP * 50, placed(pump_bracket()), out=[0, -0.06, 0])
    part('brake-pump-strap', root, PLACE @ (PUMP + LEFT * 91), placed(pump_strap()), out=[0, 0.02, -0.07])
    z = WALLS[0] + 7.3
    for k, at in enumerate((MOTOR, TANK), 1):
        spot = PLACE @ Vector((at.x, at.y, z))
        part(f'brake-pump-bush-{k}', root, spot, bush(spot, left), out=[0.05, 0, 0])
        part(f'brake-pump-collar-{k}', root, spot, collar(spot, left), out=[0.08, 0, 0])
        cushion = PLACE @ Vector((PUMP.x + (-38 if k == 1 else 38), 462, WALLS[1] + 26))
        g = lathe(Geo(), 'rubber', [(6, -7.4), (15, -7), (17, -3), (17, 5), (13, 9), (0.01, 9.4)], toward(cushion, UP), 24)
        lathe(g, ZINC, [(3, -22), (3, -6)], toward(cushion, UP), 10)
        part(f'brake-pump-cushion-{k}', root, cushion, g, out=[0, 0.03, 0])
    bolts('brake-pump-nut', root, [PLACE @ Vector((at.x, at.y, z + 9.6)) for at in (MOTOR, TANK)], left, 'nut-9415180800', way=[0.12, 0, 0])
    bolts('brake-pump-bracket-nut', root, [PLACE @ Vector((x + 2.6, y, zz)) for x, y, zz, _ in FEET], way_(LEFT), 'nut-9415180800', way=[0, -0.06, -0.08])
    bolts('brake-pump-strap-nut', root, [PLACE @ Vector((PUMP.x + 89.4, 536, WALLS[1] + 22))], way_(LEFT), 'nut-9415180600', way=[0, 0, -0.12])
    part('brake-pump-hose', root, Vector(FEED[2]), hose(Geo(), FEED, 13.5, 2.4), out=[0.05, 0.08, 0])
    clamps('brake-pump-hose-clamp', root, [Vector(p) for p in FEED], 'spring-clamp-9613741501', 8)


def build():
    begin((0, 0, 0))
    bay.BAY = CAR
    root = 'brake-lines'
    node(root)
    tubes(root)
    pump_parts(root)
    front_corner(root)
    rear_corner(root)


if __name__ == '__main__':
    build()
    with open(os.path.join(HERE, 'ways.json'), 'w', encoding='utf8') as out_:
        json.dump(WAYS, out_, separators=(',', ':'))
        out_.write('\n')
    finish(os.path.join(HERE, 'brake-lines.glb'))
