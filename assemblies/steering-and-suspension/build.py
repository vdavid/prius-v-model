"""
The steering and suspension of a Prius Plus (ZVW40, 16-inch wheels):

    blender/make.sh steering-and-suspension

All places are in the car's axes, [left, up, front] in mm from the ground between the axles, and `C` turns them into the build's frame
(X to the rear, Y to the right, Z up). points.json has the pivots, linkage.mjs solves how they move. What exists on both sides is drawn
on the left only: right.mjs makes the other. The brakes and wheels hang on the knuckle and on the rear arm: joins.json. See CLAUDE.md.
"""
import json
import math
import os
import sys

import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
import field
from bay import CAR, inside_out
from details import has, label, plug, raised, seam_line, spot_welds, sticker, weld, wires
from kit import Geo, begin, box, cast, circle, fastener, fillet, finish, flex, frame, lathe, loft, node, rect, revolve, size, slab, spline, tube

with open(os.path.join(HERE, 'points.json'), encoding='utf8') as file:
    P = json.load(file)

I = Matrix.Identity(4)
BLACK, STEEL, ZINC, IRON, RUBBER, ALU = 'paint-black', 'steel-bare', 'steel-zinc-plated', 'iron-cast', 'rubber', 'aluminum-cast'
OUT, FRONT, UP = Vector((0, -1, 0)), Vector((-1, 0, 0)), Vector((0, 0, 1))  # to the car's left, to the front, up


def C(x, y, z):
    return Vector((-z, -x, y))


def pt(name):
    return C(*P[name])


def V(*v):
    return Vector(v)


# ---------------------------------------------------------------- Sizes

F_SPRING = size({'wire': 13.2, 'outer': 170}, 'published', 'and 363 mm long when free')
R_SPRING = size({'wire': 13.2, 'outer': 127, 'turns': 6.8, 'end': 71}, 'published', 'and 325 mm long when free')
F_BUSH, R_BUSH = size((66, 41.2), 'published', 'the arm\'s front bushing: length, diameter'), size((60, 75), 'published', 'the rear one')
BEARING = size({'outer': 104.5, 'inner': 75, 'high': 13.8}, 'published', 'strut bearing')
RACK_BOOT = size({'long': 182, 'big': 60, 'small': 16}, 'published')
BAR = size(23, 'published', 'the bar\'s bushing has that hole')
LINK_ROD = size(12, 'published')
CAN, BELL = size(86, 'published', 'inner drive shaft joint'), size(85, 'published', 'outer one')
BOOT_IN, BOOT_OUT = size((25, 80, 101), 'published', 'small end, big end, length'), size((26, 88, 105), 'published')
STOP = size((59, 84), 'published', 'the front bump stop\'s box')
BEAM_BUSH = size((69, 79), 'published', 'its box')
TUBE = size(52, 'measured', 'the strut\'s tube, beside a ruler')
FRONT_LONG = size(167, 'measured', 'the front spring under load: 225 beside a ruler at full droop, less 58')
WHEEL_R = size(192.5, 'measured', 'the steering wheel, to the outside of its rim: 385 wide and 347 high, off a fitted cabin photo, ± 12')
# The subframe's holes, fitted: frame/points.json.
P_FRONT, P_REAR, P_RAIL, P_RACK = (447, 400, 1279), (331, 205, 973), (388, 170, 1441), (257, 225, 1156)
# The knuckle, as frame/knuckle.mjs fitted it: X to the rear, Y inward from the hub's face, Z up, with the caliper's holes above each other.
KN = size({'hub': 58.5, 'angles': (121, 71, 239, 312), 'back': 36, 'lugs': (-65, 75, -75, 22, 35), 'eye': 30, 'steer': (131, 58, -1, 20), 'ball': (9, 43, -98, -77)}, 'measured')

# ---------------------------------------------------------------- Drawing helpers


def upright(at, up, toward=None):
    """A matrix at `at` whose z is `up`, and whose x points as much as possible `toward` a direction."""
    up = Vector(up).normalized()
    toward = Vector(toward) if toward is not None else up.orthogonal()
    x = (toward - up * toward.dot(up)).normalized()
    return frame(at, x, up.cross(x))


def T(x, y, z):
    return Matrix.Translation((x, y, z))


def spin(degrees):
    return Matrix.Rotation(math.radians(degrees), 4, 'Z')


def polar(r, degrees):
    return V(r * math.cos(math.radians(degrees)), r * math.sin(math.radians(degrees)))


def polar3(r, degrees, z):
    return polar(r, degrees).to_3d() + V(0, 0, z)


def rod(a, b, r0, r1=None, n=20, mat=IRON):
    """A closed cylinder or cone between two places."""
    a, b = Vector(a), Vector(b)
    r1 = r0 if r1 is None else r1
    return revolve(Geo(), mat, [(0, 0), (r0, 0), (r1, (b - a).length), (0, (b - a).length)], upright(a, b - a), n)


def bar(a, b, w0, h0, w1=None, h1=None, side=(0, 0, 1), mat=IRON):
    """A closed block between two places: `w` along `side`, `h` across it."""
    a, b = Vector(a), Vector(b)
    w1, h1 = w0 if w1 is None else w1, h0 if h1 is None else h1
    way = (b - a).normalized()
    s = Vector(side)
    s = (s - way * s.dot(way)).normalized()
    t = way.cross(s)
    verts = [p + s * (u * w / 2) + t * (v * h / 2) for p, w, h in ((a, w0, h0), (b, w1, h1)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return Geo().add(verts, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat)


def chain(points, mat=IRON):
    """Blocks end to end: (place, height, width) each."""
    return [bar(a[0], b[0], a[1], a[2], b[1], b[2], mat=mat) for a, b in zip(points, points[1:])]


def plate(outline, y0, y1, mat=BLACK, holes=(), bevel=1.5):
    """A level plate: its outline as (x, z) of the car, between two heights."""
    flat = Matrix(((0, -1, 0, 0), (-1, 0, 0, 0), (0, 0, -1, y1), (0, 0, 0, 1)))
    return slab(Geo(), mat, [V(*p) for p in outline], y1 - y0, flat, [[V(*p) for p in hole] for hole in holes], bevel)


def coil(wire, turns, z0, z1, radius, place, flat=0.75, step=20, start=0.0, n=14, marks=()):
    """A spring around z, from z0 to z1 (its outsides). `radius(t)` is that of the wire's middle, t from 0 to 1. Its end turns lie close."""
    low, high = z0 + wire / 2, z1 - wire / 2
    count = int(turns * 360 / step)

    def rise(t):
        """Slow over the first and last `flat` turn."""
        part = lambda x: x * x / (2 * flat) if x < flat else x - flat / 2
        full = turns - flat
        return (part(turns * t) if t < 0.5 else full - part(turns * (1 - t))) / full

    line, middle = [], []
    for k in range(count + 1):
        t = k / count
        p = polar(radius(t), start + 360 * turns * t)
        z = low + (high - low) * rise(t)
        line.append(place @ V(p.x, p.y, z))
        middle.append(place @ V(0, 0, z))
    verts, faces = [], []
    for i, p in enumerate(line):
        way = (line[min(i + 1, count)] - line[max(i - 1, 0)]).normalized()
        out = p - middle[i]
        out = (out - way * out.dot(way)).normalized()
        up = way.cross(out)
        verts += [p + (out * math.cos(2 * math.pi * k / n) + up * math.sin(2 * math.pi * k / n)) * wire / 2 for k in range(n)]
    for i in range(count):
        faces += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
    faces += [tuple(range(n))[::-1], tuple(range(len(verts) - n, len(verts)))]
    geo = Geo().add(verts, faces, BLACK, sharp=85)
    for t0, t1, mat in marks:
        # Paint that says which spring it is, once around the wire.
        a, b = int(count * t0), int(count * t1)
        some = [line[i] + (verts[i * n + k] - line[i]) * 1.025 for i in range(a, b + 1) for k in range(n)]
        geo.add(some, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(b - a) for k in range(n)], mat, sharp=85)
    return geo


def bellows(z0, z1, r0, r1, folds, deep, place, thick=1.6, neck=8, end=None):
    """A hollow rubber boot between two necks. r0 and r1 are its inner radii at the ends, and its folds stand out by `deep`. With `end`, the last neck is that narrow."""
    end = r1 if end is None else end
    out = [(r0 + thick, z0), (r0 + thick, z0 + neck)]
    for k in range(folds):
        for t, d in ((0.12, 0.55), (0.45, 1), (0.6, 1), (0.93, 0)):
            far = (k + t) / folds
            out.append((r0 + (r1 - r0) * far + thick + deep * d, z0 + neck + (z1 - z0 - 2 * neck) * far))
    out += [(end + thick, z1 - neck), (end + thick, z1)]
    return revolve(Geo(), RUBBER, out + [(r - thick, z) for r, z in reversed(out)], place, 28, sharp=35)


def band(r, wide, place, z=0.0):
    """A clamp around a boot, with its ear."""
    geo = revolve(Geo(), ZINC, [(r, z), (r + 0.9, z), (r + 0.9, z + wide), (r, z + wide)], place, 28)
    # The pinched ear, the bent end of the band, and its hook.
    geo.put(box(Geo(), ZINC, r - 0.5, r + 5, -5, 5, z + 0.5, z + wide - 0.5, 1.2), place)
    geo.put(revolve(Geo(), ZINC, [(r + 0.8, z + 0.4), (r + 1.6, z + 0.4), (r + 1.6, z + wide - 0.4), (r + 0.8, z + wide - 0.4)], I, 24, 12, 75), place)
    return has(geo.put(box(Geo(), ZINC, r + 1.4, r + 2.6, -1.5, 1.5, z + wide * 0.3, z + wide * 0.7, 0.3), place @ spin(62)), 'clamp')


def screw(name, parent, seat, way, d, wrench, length, **extras):
    """A bolt. `way` points from the metal to its head: that's the +x of the node, along which it comes out."""
    way = Vector(way).normalized()
    node(f'mount-{name}', parent, seat, aim=way)
    node(name, f'mount-{name}', seat, **extras)
    node(f'look-{name}', name, seat, fastener(Geo(), upright(seat, way), wrench, d * 0.8, d, length, wrench * 1.45, 1.2))


def nut(name, parent, seat, way, d, wrench, high, flange=None, crown=0, stud=0, **extras):
    """The same for a nut. `crown`: slots for a split pin. `stud`: how far a thread that belongs to it stands out."""
    way = Vector(way).normalized()
    node(f'mount-{name}', parent, seat, aim=way)
    node(name, f'mount-{name}', seat, **extras)
    place, geo, r = upright(seat, way), Geo(), wrench / math.sqrt(3)
    revolve(geo, ZINC, [(d / 2, 0), ((flange or wrench * 1.45) / 2, 0), ((flange or wrench * 1.45) / 2, 1.6), (wrench * 0.56, 3), (d / 2, 3)], place, 24)
    lathe(geo, ZINC, [(r, 2.4), (r, high - r * 0.1), (r * 0.88, high)], place, 6)
    for k in range(6 if crown else 0):
        geo.put(box(Geo(), ZINC, d / 2, wrench / 2 - 0.6, -2.6, 2.6, high - 0.5, high + crown, 0.6), place @ spin(60 * k + 30))
    if stud:
        lathe(geo, ZINC, [(d / 2 - 0.3, high - 1), (d / 2 - 0.3, high + stud - 1), (d / 2 - 1.3, high + stud)], place, 14)
    node(f'look-{name}', name, seat, geo)


def splines(geo, place, r, z0, z1, count, deep=1.0, mat='iron-machined'):
    """Teeth along a shaft that's `r` at their tips, from z0 to z1."""
    ring = []
    for k in range(count * 4):
        a = 2 * math.pi * k / (count * 4)
        far = r if k % 4 in (0, 1) else r - deep
        ring.append(V(far * math.cos(a), far * math.sin(a), 0))
    loft(geo, mat, [[place @ V(p.x * f, p.y * f, z) for p in ring] for z, f in ((z0, 0.94), (z0 + 1.2, 1), (z1 - 1.2, 1), (z1, 0.94))])
    return has(geo, 'teeth', 'machined')


def ground(geo, place, r, z0, z1, mat='iron-machined'):
    """A surface that a lathe left bright, just over the raw one."""
    revolve(geo, mat, [(r - 0.6, z0), (r + 0.15, z0 + 0.4), (r + 0.15, z1 - 0.4), (r - 0.6, z1)], place, 40)
    return has(geo, 'machined')


# ---------------------------------------------------------------- Frames of the slanted things

FOOT = sum((C(*p) for p in P['strutBolts']), V(0, 0, 0)) / 2 + V(0, P['strutInward'], 0)
STRUT = (pt('strutTop') - FOOT).normalized()
S = upright(pt('strutTop'), STRUT, OUT)  # z up along the strut, x outward, y to the front or rear
SEAT = -27 - FRONT_LONG  # where the spring stands, below the upper bearing
CHEEK = sum((S.inverted() @ C(*p)).y for p in P['strutBolts']) / 2

HUB_FACE = P['wheel'][0] + 39 - 62
K = Matrix.Translation(C(HUB_FACE, P['wheel'][1], P['wheel'][2])) @ Matrix.Rotation(math.radians(11.3), 4, 'Y')


def on_knuckle(x, y, z):
    return K @ V(x, y, z)


# ---------------------------------------------------------------- Front subframe


# Both sheets of the subframe on the car's left, as (left, front): off NHTSA's photo from below and two photos of used ones from above, straightened
# by their fitted cameras (frame/straight.mjs): +- 8 mm. The front edge starts in the middle, and the rear one ends there.
SUB_FRONT = [(0, 1350), (225, 1350), (256, 1361), (274, 1386), (282, 1412), (318, 1420), (346, 1434), (362, 1466), (430, 1468), (440, 1424), (436, 1400), (424, 1386)]
SUB_SIDE = [(352, 1352), (300, 1340), (299, 1300), (296, 1250), (300, 1190), (318, 1163), (372, 1136), (404, 1114), (414, 1080), (412, 1010), (398, 985), (366, 975), (356, 948), (331, 938), (304, 950), (292, 930), (286, 904), (262, 893), (240, 904), (235, 934)]
SUB_REAR = [(222, 962), (200, 993), (150, 1027), (92, 1046), (0, 1056)]


def both(points):
    """An outline that starts and ends in the middle, with its other side."""
    return [*points, *((-x, z) for x, z in reversed(points) if x)]


def edged(points, r=10, step=7):
    return field.even(np.array([[p.x, p.y] for p in fillet([V(*p) for p in points], r, 5)]), step)


def pressed_sheet(outline, relief, thick, holes=(), step=9):
    """One sheet of steel, painted: `relief` gives its lower side over the car's x and z."""
    return Geo().put(field.plate(Geo(), BLACK, outline, relief, thick, holes, step, (2.0, 5.0)), CAR)


def subframe():
    """Two pressed sheets, welded together around their edge, with a post on a swept arm at each front corner."""
    x, z = P['armRear'][0], P['armRear'][2]
    px, _, pz = P['armFront']
    fx, fy, fz = P_FRONT
    sides = (1, -1)
    m = lambda s, points: [(s * a, b) for a, b in points]
    # The lower sheet. Its flange is at 190; the front box hangs a little below, and the lobes hold the arms' rear bushings.
    low = field.Relief(lambda q: 190 + 0 * q[:, 0])
    low.field(both([(0, 1334), (212, 1334), (246, 1346), (260, 1372), (272, 1400), (320, 1408), (356, 1424), (500, 1400), (500, 1340), (344, 1336), (336, 1296), (0, 1296)]), -9, 7, 10)
    low.field([(-500, 1286), (500, 1286), (500, 1290), (-500, 1290)], -9, 4, 0)
    low.field(both([(0, 1150), (168, 1150), (300, 1160), (330, 1146), (500, 1146), (500, 960), (340, 992), (310, 1000), (276, 985), (252, 1000), (206, 1036), (150, 1056), (96, 1070), (0, 1080)]), -22, 14, 14)
    for s in sides:
        low.field(m(s, [(296, 1138), (330, 1150), (374, 1124), (500, 1120), (500, 985), (372, 996), (330, 1020), (300, 1060)]), -29, 8, 12)
        low.cup(s * x, z, 27, -26, 4)
        low.field(m(s, [(300, 1372), (500, 1372), (500, 1500), (355, 1500), (340, 1428), (300, 1414)]), -10, 6, 6)
        low.field(m(s, [(300, 1424), (500, 1424), (500, 1500), (300, 1500)]), -5, 5, 0)
        low.field(m(s, [(296, 1352), (500, 1352), (500, 1374), (296, 1374)]), -13, 4, 0)
        low.band(m(s, [(270, 1080), (238, 1010)]), 9, -15, 6)
        low.band(m(s, [(205, 1090), (222, 1118)]), 5, -14, 5)
        low.cup(s * P_REAR[0], P_REAR[2], 23, -26, 6)
        low.cup(s * 262, 918, 18, -8, 4)
        low.field(m(s, [(312, 1322), (352, 1322), (352, 1312), (312, 1312)]), -2, 3, 2)
    # The stabilizer bar runs through it, in a channel that is open below.
    low.field([(-500, 1164), (500, 1164), (500, 1284), (-500, 1284)], 34, 15, 0)
    low.field([(-14, 1340), (-46, 1340), (-46, 1294), (-14, 1294)], -5, 4, 3)
    ways = [circle(40, 1130, 18.5, 24), circle(137, 1120, 18.5, 24), circle(-175, 1097, 5, 12), *(circle(a, 1310, 6, 16) for a in (-198, -12, 197))]
    holes = [np.array([[p.x, p.y] for p in one]) for one in ways]
    for s in sides:
        holes += [field.disc(s * a, b, r, 18) for a, b, r in ((x, z, 8.6), (P_RAIL[0] + 17, P_RAIL[2], 6.6), (P_RAIL[0] - 17, P_RAIL[2] + 2, 6.6), (P_RACK[0], P_RACK[2], 10), (262, 918, 12), (91, 1062, 4.5), (245, 955, 4.5), (P_REAR[0], P_REAR[2], 8.2))]
        holes.append(edged(m(s, [(340, 1322), (312, 1319), (312, 1314), (340, 1315)]), 2, 4))
    edge = edged(both(SUB_FRONT + SUB_SIDE + SUB_REAR))
    geo = pressed_sheet(edge, low, 2.8, holes, 9)

    # The upper one: a deck with beads across, a wall down to the flange in front and behind, and open where the arms go in.
    high = field.Relief(lambda q: 193.2 + 0 * q[:, 0])
    deck = [(0, 1296), (120, 1294), (186, 1296), (212, 1300), (276, 1318), (300, 1392), (500, 1420), (500, 1000), (380, 1012), (340, 1034), (290, 1046), (232, 1052), (176, 1076), (110, 1094), (0, 1100)]
    high.field(both(deck), 37, 26, 16)
    for s in sides:
        high.field(m(s, [(322, 1156), (374, 1130), (500, 1130), (500, 1024), (372, 1026), (338, 1048), (300, 1088), (300, 1132)]), 43, 7, 14)
        high.band(m(s, [(300, 1118), (262, 1100), (214, 1112), (178, 1128)]), 2, 42, 9)
        high.cup(s * P_RACK[0], P_RACK[2], 20, 40, 5)
        high.field(m(s, [(300, 1420), (300, 1376), (500, 1380), (500, 1424)]), 41, 6, 6)
        high.band(m(s, [(294, 1288), (322, 1260)]), 12, 38, 12)
    high.field([(-134, 1282), (152, 1282), (152, 1142), (-134, 1142)], 40, 5, 9)
    for b in (1228, 1200, 1172):
        high.band([(-96, b), (120, b)], 3, 43.5, 6)
    high.cup(80, z + 184, 12, 34, 6)
    top = [field.disc(a, z + b, r, 20) for a, b, r in ((42, 184, 13), (117, 184, 13), (42, 55, 14), (137, 50, 14), (214, 24, 8), (236, 12, 4))]
    for s in sides:
        top += [field.disc(s * a, b, r, 18) for a, b, r in ((x, z, 8.6), (P_RACK[0], P_RACK[2], 7.6), (160, z + 140, 6), (212, z + 134, 5), (200, z + 78, 6))]
    # Without the shelf for the side rail, and shorter behind: the tube of the rear bolt and the ear belong to the lower sheet.
    upper = [*SUB_FRONT[:5], (318, 1416), (424, 1412), (424, 1386), *SUB_SIDE[:9], (404, 1050), (392, 1016), (350, 1000), (300, 1000), (268, 985), (238, 985), (215, 1000), (165, 1032), (95, 1052), (0, 1062)]
    geo.put(pressed_sheet(edged(both(upper)), high, 2.8, top, 9), I)

    for s in sides:
        c = lambda a, y, b: C(s * a, y, b)
        # Walls that carry the arm's front bushing between them, and the wall behind the bushing.
        for b, a0, a1, y0, y1 in ((pz + 45, 290, px + 40, 178, 236), (pz - 45, 296, px + 26, 178, 232)):
            slab(geo, BLACK, fillet([(a0, y0), (a1, y0), (a1, y1 - 14), (a1 - 16, y1), (a0, y1)], 6, 3), 5, frame(c(0, 0, b + 2.5), V(0, -s, 0), V(0, 0, 1)) if s > 0 else frame(c(0, 0, b - 2.5), V(0, 1, 0), V(0, 0, 1)), [circle(px, 202, 8.6, 18)], 0.6)
        geo.put(bar(c(292, 208, pz + 48), c(292, 208, pz - 48), 56, 3, mat=BLACK), I)
        # The post at the front mount: a swept arm of two shells with a seam between them, and a tube that flares at its top.
        path = [(250, 233, 1238, 62, 14), (292, 254, 1250, 56, 26), (336, 288, 1277, 70, 34), (384, 315, 1281, 62, 40), (424, 326, 1281, 54, 50), (446, 334, 1279, 44, 46)]
        line = [c(*row[:3]) for row in path]
        rings, seam = [], [[], []]
        for k, (at, row) in enumerate(zip(line, path)):
            way = (line[min(k + 1, 5)] - line[max(k - 1, 0)]).normalized()
            side = way.cross(UP).normalized()
            up = side.cross(way)
            wide, tall = row[3] / 2, row[4] / 2
            rings.append([at + side * p.x + up * p.y for p in rect(-wide, wide, -tall, tall, 13, 4)])
            for list_, e in zip(seam, (1, -1)):
                list_.append((at + side * e * (wide - 1) - up * tall * 0.35, side * e, up))
        loft(geo, BLACK, rings)
        for rows in seam:
            loft(geo, BLACK, [[p - u * 2.6, p + o * 9 - u * 2.6, p + o * 9 + u * 2.6, p + u * 2.6] for p, o, u in rows])
        revolve(geo, BLACK, [(8.5, 0), (20, 0), (20, fy - 308), (22, fy - 303), (26, fy - 300), (26, fy - 298), (18, fy - 298), (8.5, fy - 304)], upright(c(fx, 298, fz), UP), 32)
        revolve(geo, BLACK, [(8.2, 0), (18, 0), (18, P_REAR[1] + 32 - 165), (8.2, P_REAR[1] + 32 - 165)], upright(c(P_REAR[0], 165, P_REAR[2]), UP), 28)
        revolve(geo, BLACK, [(8.6, -2), (17, -2), (17, 59.4), (8.6, 59.4)], upright(c(P_RACK[0], 170.5, P_RACK[2]), UP), 24)
        weld(geo, spline([c(284, 236, 1212), c(258, 234, 1203), c(228, 233, 1211), c(217, 233, 1240), c(226, 233, 1266), c(254, 234, 1275)], 6), UP, 6, BLACK)
        ring = [upright(c(P_REAR[0], 0, P_REAR[2]), UP) @ V(p.x, p.y, 169) for p in circle(0, 0, 19, 26)]
        weld(geo, ring + ring[:1], UP, 5, BLACK)
        # Spots every 40 mm along the flange.
        spot_welds(geo, [c(a, 196.1, 1343) for a in range(20, 220, 40)] + [c(a, 196.1, b) for a, b in ((60, 1062), (112, 1053), (152, 1040), (188, 1016), (218, 984))], UP, 2.8, BLACK)
    # The tab for the front mount's rod.
    tab = field.Relief(lambda q: 174 + 0 * q[:, 0]).field([(60, 1350), (160, 1350), (160, 1300), (60, 1300)], 18, 14, 4)
    geo.put(pressed_sheet(edged([(74, 1318), (140, 1318), (134, 1350), (128, 1382), (88, 1382), (82, 1350)], 6, 6), tab, 5, [field.disc(100, 1366, 7.5, 18), field.disc(72 + 50, 1366, 3.5, 12)], 7), I)
    return has(geo, 'pressing', 'holes', 'beads', 'flange', 'spot-welds', 'weld')


BRACE = [(290, 1268), (238, 1268), (225, 1128)]


def brace():
    """The plate below that carries the stabilizer bar's bushing: 52255 and 52256. Its long edges are bent up."""
    outline = [(340, 1290), (346, 1278), (302, 1120), (290, 1110), (222, 1110), (178, 1146), (214, 1290)]
    relief = field.Relief(lambda q: 154 + 0 * q[:, 0])
    edges = ([(341, 1300), (314, 1185)], [(216, 1300), (190, 1195)])
    low = relief.base
    relief.base = lambda q: low(q) + sum(9 * (1 - field.ramp(field.off(q, np.array(line, float), False), 3, 9)) for line in edges)
    relief.field([(306, 1250), (232, 1250), (214, 1180), (286, 1180)], 3.4, 7, 8)
    for a, b in BRACE:
        relief.cup(a, b, 14, 0, 5)
    relief.cup(P_RACK[0], P_RACK[2], 17, 0, 4)
    holes = [*(field.disc(a, b, 6.8, 16) for a, b in BRACE), field.disc(P_RACK[0], P_RACK[2], 15, 20), field.disc(262, 1216, 5, 14)]
    return has(pressed_sheet(edged(outline, 8, 6), relief, 4, holes, 7), 'pressing', 'holes', 'beads', 'flange', 'spot-welds')


# ---------------------------------------------------------------- What closes the frame in front

# The cross member below the radiator, off NHTSA's photo from below: +- 8 mm. Its height is what's left between the radiator's feet and the cover below.
MEMBER = (196, 224)
MEMBER_BOLTS = [(462, 1905), (498, 1905)]
BAR_BOLTS = [(98, 1770), (100, 1366)]


def cross_member():
    """Two sheets welded into a box, with a wavy lip in front, broad ends for the side rails, and a tongue that carries the engine's lower bar."""
    y0, y1 = MEMBER
    front = [(x, 1944 + 3.5 * math.cos(x / 25 * 2 * math.pi)) for x in range(-425, 426, 5)]
    edge = [*front, (438, 1972), (470, 1980), (520, 1976), (526, 1950), (526, 1872), (430, 1870), (340, 1864), (200, 1851), (168, 1846), (163, 1826), (142, 1800), (124, 1764), (116, 1744), (66, 1742), (46, 1782), (14, 1818), (-14, 1830), (-20, 1838), (-150, 1845), (-300, 1858), (-430, 1870), (-526, 1872), (-526, 1950), (-520, 1976), (-470, 1980), (-438, 1972)]
    low = field.Relief(lambda q: y0 + 0 * q[:, 0])
    low.band([(-420, 1878), (-150, 1857), (0, 1850)], 2, 2.5, 4).band([(180, 1862), (420, 1878)], 2, 2.5, 4)
    for x in (36, 122):
        low.cup(x, 1903, 14, 2.5, 5)
    low.band([(30, 1826), (72, 1752)], 5, 4, 5).band([(142, 1826), (112, 1752)], 5, 4, 5)
    low.field([(-8, 1938), (-8, 1840), (6, 1840), (6, 1938)], 1.2, 2, 1)
    low.field([(160, 1938), (160, 1840), (174, 1840), (174, 1938)], 1.2, 2, 1)
    high = field.Relief(lambda q: y0 + 4 + 0 * q[:, 0])
    top = y1 - y0 - 4
    high.field([(-600, 1931), (600, 1931), (600, 1840), (164, 1838), (136, 1800), (112, 1762), (70, 1762), (48, 1790), (10, 1826), (-20, 1826), (-20, 1800), (-600, 1800)], top, 11, 6)
    for x in (-250, 250):
        high.band([(x - 70, 1890), (x + 70, 1890)], 7, top - 4, 6)
    slot = lambda x, z, wide, tall: edged([(x - wide / 2, z - tall / 2), (x + wide / 2, z - tall / 2), (x + wide / 2, z + tall / 2), (x - wide / 2, z + tall / 2)], tall / 2 - 0.5, 4)
    holes = [slot(-153, 1896, 53, 24), slot(-70, 1895, 46, 34)] + [field.disc(x, z, r, 24 if r > 9 else 14) for x, z, r in ((-250, 1895, 7), (-221, 1893, 3), (-38, 1896, 4), (80, 1900, 17), (195, 1903, 16), (278, 1899, 4), (308, 1901, 8), (382, 1898, 4), (80, 1818, 16), (18, 1874, 5), (140, 1874, 5), (80, 1857, 4), (-390, 1892, 3), (BAR_BOLTS[0][0], BAR_BOLTS[0][1], 7))]
    holes += [field.disc(s * x, z, r, 16) for s in (1, -1) for x, z, r in (*((x, z, 6.8) for x, z in MEMBER_BOLTS), (462, 1952, 7), (500, 1952, 7))]
    geo = Geo().put(field.shell(Geo(), BLACK, edged(edge, 1, 5), low, high, holes, 9, (2.0, 5.0)), CAR)
    # The room between the two sheets.
    within = edged([(-520, 1921), (520, 1921), (520, 1876), (430, 1874), (340, 1869), (165, 1856), (150, 1822), (126, 1788), (52, 1788), (18, 1826), (-20, 1848), (-150, 1856), (-300, 1864), (-430, 1874), (-520, 1876)], 5, 8)
    grown = [np.array([(p - h.mean(0)) * (1 + 3 / np.linalg.norm(h - h.mean(0), axis=1).min()) + h.mean(0) for p in h]) for h in holes if field.within(h, within).all()]
    grown = [h for h in grown if field.within(h, within).all() and field.off(h, within).min() > 1]
    geo.put(inside_out(field.shell(Geo(), BLACK, within, lambda q: y0 + 4.5 + 0 * q[:, 0], lambda q: y1 - 6 + 0 * q[:, 0], grown, 14, ())), CAR)
    weld(geo, [C(x, y0 - 0.2, z) for x, z in ((-16, 1838), (-16, 1936))], -UP, 4, BLACK)
    spot_welds(geo, [C(x, y0 - 0.1, 1937) for x in range(-400, 401, 40)], -UP, 2.4, BLACK)
    return has(geo, 'pressing', 'holes', 'beads', 'flange', 'spot-welds', 'weld')


def side_rail():
    """A hat-shaped channel from the cross member to the subframe's shelf: its floor is what one sees from below. The right one is taken as its mirror."""
    edge = [(520, 1924), (440, 1926), (430, 1912), (428, 1860), (431, 1800), (427, 1700), (420, 1600), (411, 1510), (402, 1466), (368, 1454), (360, 1430), (372, 1424), (408, 1424), (434, 1430), (448, 1452), (456, 1500), (466, 1600), (474, 1700), (479, 1790), (488, 1850), (520, 1884)]
    floor = lambda q: 188.6 + 4.4 * field.ramp(q[:, 1], 1470, 1880) - 0 * q[:, 0]
    h = field.Relief(floor)
    # Its sides go up, and end in a narrow flange with small scallops.
    h.band([(434, 1848), (437, 1800), (433, 1700), (426, 1600), (418, 1512), (413, 1478)], 4, 32, 6)
    h.band([(478, 1842), (472, 1790), (467, 1700), (459, 1600), (449, 1506), (443, 1474)], 4, 32, 6)
    h.band([(455, 1720), (447, 1590)], 5, 3, 5)
    slot = lambda x, z: edged([(x - 9, z - 15), (x + 9, z - 15), (x + 9, z + 15), (x - 9, z + 15)], 8, 4)
    holes = [slot(456, 1836), field.disc(456, 1792, 11, 22), slot(440, 1622)] + [field.disc(x, z, r, 14) for x, z, r in ((455, 1755, 4), (452, 1712, 4.5), (437, 1560, 4), (*MEMBER_BOLTS[0], 6.8), (*MEMBER_BOLTS[1], 6.8), (P_RAIL[0] + 17, P_RAIL[2], 6.6), (P_RAIL[0] - 17, P_RAIL[2] + 2, 6.6))]
    geo = pressed_sheet(edged(edge, 8, 6), h, 2.6, holes, 8)
    return has(geo, 'pressing', 'holes', 'beads', 'flange', 'spot-welds')


def lower_bar():
    """51408: a flat bar below the engine, from the cross member's tongue to the subframe's tab, with two ears."""
    h = field.Relief(lambda q: 180 + 8.6 * field.ramp(q[:, 1], 1378, 1420) + 4 * field.ramp(q[:, 1], 1715, 1752))
    h.band([(98, 1440), (97, 1700)], 3, -1.6, 3)
    edge = [(76, 1788), (120, 1788), (122, 1756), (111, 1738), (111, 1724), (136, 1722), (142, 1708), (134, 1696), (111, 1695), (110, 1530), (137, 1528), (144, 1514), (136, 1502), (110, 1501), (110, 1420), (124, 1386), (124, 1356), (76, 1356), (76, 1386), (86, 1420), (85, 1738), (74, 1756)]
    geo = pressed_sheet(edged(edge, 5, 6), h, 3, [*(field.disc(x, z, 6.8, 16) for x, z in BAR_BOLTS), field.disc(131, 1709, 4.5, 14), field.disc(132, 1515, 4.5, 14)], 7)
    # A washer plate is welded on at its rear end.
    for x, z in BAR_BOLTS[1:]:
        weld(geo, [C(x + 17 * math.cos(math.radians(a)), h(np.array([[x, z]]))[0] + 3, z + 17 * math.sin(math.radians(a))) for a in range(0, 361, 24)], UP, 3, BLACK)
    return has(geo, 'pressing', 'holes', 'beads', 'flange', 'weld')


# ---------------------------------------------------------------- Lower arm

A = P['armFront']


def arm_at(rear, out, y=0.0):
    """On the arm, from the middle of its front bushing, as frame/arm.mjs counts."""
    return C(A[0] + out, A[1] + y, A[2] - rear)


# Read off a photo of the arm seen square on, and laid out by its fitted holes: (rear, out).
ARM_EDGE = [(-24, 22), (-24, 80), (-40, 135), (-62, 190), (-77, 246), (-78, 300), (-72, 345), (-44, 345), (-34, 326), (4, 326), (12, 348), (32, 346), (29, 258), (47, 204), (98, 152), (165, 118), (235, 92), *((295 + 47 * math.cos(math.radians(a)), 32 + 47 * math.sin(math.radians(a))) for a in range(100, -121, -20)), (205, 20), (142, 57), (82, 78), (56, 77), (36, 60), (26, 22)]
ARM_HOLES = [(-29, 235, 11), (-23, 156, 7), (86, 102, 5), (112, 113, 11), (205, 64, 9)]
LUGS = [(-62, 334), (6, 336), (-28, 296)]  # the ball joint's nuts in front and behind, and its bolt


def lower_arm():
    """A box of two pressed sheets with round shoulders and a seam between them. It's arched between ball joint and bushings, and has a collar in its oval hole."""
    line = edged([(A[0] + out, A[2] - rear) for rear, out in ARM_EDGE], 7, 5)
    oval = np.array([(A[0] + 131 + 25 * math.cos(math.radians(d)), A[2] - 50 + 31 * math.sin(math.radians(d))) for d in range(0, 360, 12)])
    bush = field.disc(P['armRear'][0], P['armRear'][2], 39.5, 44)
    holes = [bush, oval, *(field.disc(A[0] + out, A[2] - rear, r, 18) for rear, out, r in ARM_HOLES)]
    y = A[1]

    def arch(q):
        """Highest around the oval hole, by two photos from the side: 9 mm."""
        far = np.hypot((q[:, 0] - A[0] - 165) / 120, (q[:, 1] - A[2] + 60) / 130)
        return 9 * (1 - field.ramp(far, 0.25, 1))

    edge = lambda q: field.off(q, line)
    high = field.Relief(lambda q: y + 1 + arch(q) + field.rounding(edge(q), 12))
    low = field.Relief(lambda q: y - 5 + 0.5 * arch(q) - field.rounding(edge(q), 12))
    # A lip around the oval hole, a groove along the arm to the rear, and a flat step where the ball joint's plate lies.
    x, z = A[0] + 131, A[2] - 50
    ring = [(x + 34 * math.cos(math.radians(d)), z + 40 * math.sin(math.radians(d))) for d in range(0, 361, 15)]
    high.band(ring, 2, 2.5, 5)
    low.band(ring, 2, -2.5, 5)
    along = [(A[0] + out, A[2] - rear) for rear, out in ((60, 125), (120, 92), (190, 58))]
    low.band(along, 5, 5, 9)
    for rear, out, r in ARM_HOLES:
        low.cup(A[0] + out, A[2] - rear, r + 3, 2, 4)
        high.cup(A[0] + out, A[2] - rear, r + 3, -2, 4)
    geo = Geo().put(field.shell(Geo(), BLACK, line, low, high, holes, 8), CAR)
    # The seam: the upper sheet's edge lies over the lower one's.
    n = len(line)
    way = np.roll(line, -1, 0) - np.roll(line, 1, 0)
    side = np.stack([way[:, 1], -way[:, 0]], 1) / np.linalg.norm(way, axis=1)[:, None]
    side = side if not field.within(line[:1] + side[:1], line)[0] else -side
    lift = arch(line) * 0.75
    rings = [[C(p[0] + d * o[0], y - 2 + u + h, p[1] + d * o[1]) for p, o, h in zip(line, side, lift)] for d, u in ((-0.6, -2.6), (1.4, -2.2), (1.8, 0.2), (1.2, 1.8), (-0.6, 2.2))]
    geo.add([p for one in rings for p in one], [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i)[::-1] for k in range(4) for i in range(n)], BLACK, sharp=50)
    long, r = F_BUSH[0] - 8, F_BUSH[1] / 2
    revolve(geo, BLACK, [(r, -long / 2), (r + 4, -long / 2), (r + 4, long / 2), (r, long / 2)], upright(pt('armFront'), FRONT), 32)
    for s in (1, -1):
        weld(geo, [pt('armFront') + V(s * 21, *polar(r + 3.5, a)) for a in range(130, 231, 10)], OUT, 5, BLACK)
    r = R_BUSH[1] / 2
    revolve(geo, BLACK, [(r, -25), (r + 4, -25), (r + 4, 23), (r, 23)], Matrix.Translation(pt('armRear')), 40)
    return has(geo, 'pressing', 'weld', 'holes', 'casting', 'machined')


def arm_bushings():
    """Rubber that turns with the arm outside, and stands still inside. Drawn as one: it gives way by itself."""
    long, r = F_BUSH[0] / 2, F_BUSH[1] / 2
    place = upright(pt('armFront'), FRONT)
    one = revolve(Geo(), RUBBER, [(12.5, -long + 2), (r, -long + 4), (r, long - 4), (12.5, long - 2)], place, 32)
    revolve(one, STEEL, [(8.15, -long), (12.5, -long), (12.5, long), (8.15, long)], place, 24)
    high, r = R_BUSH[0] / 2, R_BUSH[1] / 2
    place = Matrix.Translation(pt('armRear'))
    # Two crescents are open between its core and its shell, so it's soft along the car and stiff across.
    two = revolve(Geo(), RUBBER, [(13, -25), (20, -22), (23, -16), (23, 15), (20, 21), (13, 25)], place, 36)
    revolve(two, RUBBER, [(r - 9, -15), (r - 2, -17), (r - 2, 17), (r - 9, 15)], place, 40)
    for a in (55, 235):
        revolve(two, RUBBER, [(22, -14), (r - 8, -14), (r - 8, 14), (22, 14)], place, 14, a, a + 70)
    revolve(two, STEEL, [(8.15, -high), (13, -high), (13, high), (8.15, high)], place, 24)
    revolve(two, BLACK, [(r - 2, -22), (r, -22), (r, 22), (r - 2, 22)], place, 40)
    return one, two


def ball_joint():
    """The forged plate on the arm, with the cup for the ball. Its three holes are fitted, the rest is from four photos."""
    b, y = pt('ball'), A[1] + 13
    shapes = [rod(b + V(0, 0, -21), b + V(0, 0, 13), 24, 25)]
    for rear, out in LUGS:
        p = arm_at(rear, out)
        p.z = y
        shapes += [rod(p, p + V(0, 0, 10), 15), bar(p + V(0, 0, 5), V(b.x, b.y + 22, y + 2), 10, 24, 8, 34)]
    geo = cast(Geo(), IRON, shapes, 5000, [*(rod(arm_at(r, o, -40), arm_at(r, o, 60), 6.05) for r, o in LUGS), rod(b + V(0, 0, 13.4), b + V(0, 0, 50), 31, 34, 28)], voxel=1.1, soften=4)
    for r, o in LUGS:
        p = arm_at(r, o)
        revolve(geo, 'iron-machined', [(6.2, y + 9.4 - p.z), (12, y + 9.4 - p.z), (12, y + 10.3 - p.z), (6.2, y + 10.3 - p.z)], Matrix.Translation(p), 24)
    revolve(geo, 'iron-machined', [(12, 12.2), (22, 12.2), (22, 13.2), (12, 13.2)], Matrix.Translation(b), 28)
    has(geo, 'machined')
    return revolve(geo, ZINC, [(0, -23), (17, -23), (19, -20.5), (0, -20.5)], Matrix.Translation(b), 28)


def pin(at, up, r0, r1, z0, z1, thread, tip):
    """A tapered pin on its ball, with its thread."""
    return lathe(Geo(), STEEL, [(4, -11), (9, -9), (12.5, -2), (12.5, 3), (9, 9.5), (r0 - 1, 12), (r0, z0), (r1, z1), (thread / 2, z1 + 1), (thread / 2, tip - 1.5), (thread / 2 - 1.5, tip)], upright(at, up), 24)


def small_boot(at, up, r0, r1, z0, z1):
    """The rubber cap around a ball joint's pin."""
    wide = z1 - z0
    return revolve(Geo(), RUBBER, [(r0, z0), (r0 + 2, z0 + wide * 0.35), (r1 + 5, z1 - 2), (r1 + 4, z1), (r1, z1), (r1, z1 - 3), (r0 - 2, z0 + wide * 0.3), (r0 - 2, z0)], upright(at, up), 28)


# ---------------------------------------------------------------- Knuckle


def knuckle():
    """By eight used ones: the holes are fitted to 2 or 3 mm across, and to 7 along the axle. The ribs between them are by eye."""
    k = on_knuckle
    along = V(1, 0, 0)
    ring = lambda profile: Geo().put(revolve(Geo(), IRON, profile, I, 56), K @ frame((0, 0, 0), (0, 0, 1), (1, 0, 0)))  # its z is inward
    back = KN['back']
    spots = [polar(KN['hub'], a) for a in KN['angles']]
    shapes = [ring([(45, 0), (63, 0), (63, 26), (58, 30), (45, 30)])]
    shapes += [rod(k(p.x, 0, p.y), k(p.x, back, p.y), 15) for p in spots]
    lx, z1, z2, y0, y1 = KN['lugs']
    for z, p in ((z1, spots[0]), (z2, spots[2])):
        shapes += [rod(k(lx, y0, z), k(lx, y1, z), 15.5), bar(k(lx, (y0 + y1) / 2, z), k(p.x, 29, p.y), 24, 12, 34, 13)]
    # Up to the strut: a column that leans inward, and two eyes with a bridge between them.
    eyes = [C(*p) for p in P['strutBolts']]
    half = V(KN['eye'] / 2, 0, 0)
    shapes += [rod(p - half, p + half, 17.5) for p in eyes]
    shapes += [bar(k(4, 19, 46), k(2, 40, 78), 46, 34, 42, 38, along), bar(k(2, 36, 68), eyes[1] + V(3, 0, -10), 44, 40, 26, 34, along)]
    shapes += [bar(eyes[1] + V(2, 0, -6), eyes[0], 24, 24, 24, 22, along), bar(eyes[0], eyes[1], 20, 26, side=along)]
    # The steering arm, and the eye for the ball joint below.
    tx, ty, tz0, tz1 = KN['steer']
    shapes += [rod(k(tx, ty, tz0), k(tx, ty, tz1), 17), bar(k(48, 18, 2), k(88, 34, 4), 60, 34, 34, 26), bar(k(86, 33, 4), k(tx - 6, ty - 3, 9), 32, 28, 19, 26)]
    jx, jy, jz0, jz1 = KN['ball']
    shapes += [rod(k(jx, jy, jz0), k(jx, jy, jz1), 18.5), bar(k(-10, 20, -50), k(jx - 4, 30, -86), 34, 74, 34, 44, (0, 1, 0)), bar(k(20, 18, -50), k(jx + 4, 32, -84), 30, 60, 30, 36, (0, 1, 0))]
    cuts = [rod(k(p.x, -10, p.y), k(p.x, 60, p.y), 6.6, n=16) for p in spots] + [rod(k(lx, 0, z), k(lx, 60, z), 6.6, n=16) for z in (z1, z2)]
    cuts += [ring([(0, -20), (45.2, -20), (45.2, 60), (0, 60)]), *(rod(p - half * 3, p + half * 3, 8.7) for p in eyes)]
    cuts += [rod(k(tx, ty, tz0 - 12), k(tx, ty, tz1 + 12), 7.4, 6.0), rod(k(jx, jy, jz0 - 12), k(jx, jy, jz1 + 12), 9.0, 7.3)]
    cuts += [rod(k(tx, ty, tz1), k(tx, ty, tz1 + 30), 21), rod(k(tx, ty, tz0 - 30), k(tx, ty, tz0), 21), rod(k(jx, jy, jz1), k(jx, jy, jz1 + 20), 17)]
    geo = cast(Geo(), IRON, shapes, 26000, cuts, voxel=1.3, soften=5)
    face = lambda at, up, r0, r1: revolve(geo, 'iron-machined', [(r0, -2), (r1, -2), (r1, 0.3), (r0, 0.3)], upright(at, up), 24)
    for p in spots:
        face(k(p.x, back, p.y), k(0, 1, 0) - k(0, 0, 0), 6.6, 13)
    for p in eyes:
        for s in (1, -1):
            face(p + half * s, half * s, 8.7, 16)
    return geo


# ---------------------------------------------------------------- Strut


WALLS = size({'tube': 2.6, 'inner': 1.5}, 'guessed', 'walls of a strut and a damper with two tubes: 2 to 3 mm outside, 1.2 to 2 inside')
BORE = size(32, 'guessed', 'the piston: common ones are 30 and 32 mm')


def strut_tube():
    """Tube, spring seat, and the two cheeks around the knuckle. Lengths beside a ruler: +- 5 mm."""
    r = TUBE / 2
    bolts = [S.inverted() @ C(*p) for p in P['strutBolts']]
    top, low = sorted(bolts, key=lambda p: -p.z)
    # Two tubes: the piston runs in the inner one, and oil goes in and out of the room between them.
    foot = low.z - 38
    geo = revolve(Geo(), BLACK, [(12, -204), (r - 1, -204), (r, -206), (r, foot), (0, foot), (0, foot + 4), (r - WALLS['tube'], foot + 4), (r - WALLS['tube'], -210), (12, -210)], S, 40)
    revolve(geo, STEEL, [(BORE / 2, foot + 9), (BORE / 2 + WALLS['inner'], foot + 9), (BORE / 2 + WALLS['inner'], -211), (BORE / 2, -211)], S, 32)
    # The rod's guide with its seal, pressed into the top.
    revolve(geo, STEEL, [(11.3, -230), (r - WALLS['tube'] - 0.1, -230), (r - WALLS['tube'] - 0.1, -212), (11.3, -212)], S, 32)
    # The seat: a cone welded to the tube, and a wavy pan on it with a rolled rim, water holes, and the step where the spring's end stops.
    cone = [(r, SEAT - 40), (r + 8, SEAT - 26), (40, SEAT - 16), (57, SEAT - 11.5), (57, SEAT - 8.8), (42, SEAT - 13), (r + 11, SEAT - 22), (r + 2.4, SEAT - 40)]
    revolve(geo, BLACK, cone, S, 56)
    pan = field.Relief(lambda q: SEAT - 11.3 + 0 * q[:, 0] + 15 * field.ramp(np.hypot(q[:, 0] - 3, q[:, 1]), 89.5, 95.5))
    ring = lambda far, a0, a1: [(far * math.cos(math.radians(a)), far * math.sin(math.radians(a))) for a in range(a0, a1 + 1, 12)]
    pan.band(ring(74, 20, 332), 7, 2.4, 5)
    pan.band([(52 * math.cos(math.radians(a)) + 3, 52 * math.sin(math.radians(a))) for a in range(150, 211, 12)], 3, -3, 4)
    edge = np.array([(3 + (98 + 5 * max(0, math.cos(a)) ** 4) * math.cos(a), 98 * math.sin(a)) for a in (2 * math.pi * k / 84 for k in range(84))])
    slots = [field.disc(66 * math.cos(a), 66 * math.sin(a), 5.5, 16) for a in (0.5, 2.3, 4.2, 5.6)]
    geo.put(field.plate(Geo(), BLACK, edge, pan, 2.6, [field.disc(0, 0, 50, 48), *slots], 7, (2.5, 5.0, 7.5, 10.0, 12.5)), S @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    weld(geo, [S @ polar3(r + 2, a, SEAT - 40) for a in range(0, 361, 12)], -STRUT, 5, BLACK)
    outline = [(-8, top.z + 34), (18, top.z + 32), (top.x - 6, top.z + 21), (top.x + 12, top.z + 20), (top.x + 21, top.z + 6), (top.x + 20, top.z - 12), (top.x + 9, (top.z + low.z) / 2), (low.x + 20, low.z + 12), (low.x + 21, low.z - 6), (low.x + 10, low.z - 20), (18, low.z - 30), (-8, low.z - 30)]
    holes = [circle(p.x, p.z, 8.6, 20) for p in (top, low)] + [circle(top.x - 24, (top.z + low.z) / 2, 5, 12)]
    for y in (CHEEK - KN['eye'] / 2 - 5.6, CHEEK + KN['eye'] / 2 + 0.6):
        # Its outline lies in the strut's x and z, and it's 5 mm thick along y.
        slab(geo, BLACK, [V(a, b) for a, b in outline], 5, S @ Matrix(((1, 0, 0, 0), (0, 0, -1, y + 5), (0, 1, 0, 0), (0, 0, 0, 1))), holes, 0.8)
    for a0, a1 in ((60, 84), (276, 300)):
        weld(geo, [S @ polar3(r, a, top.z + 34) for a in range(a0 - 60, a1 + 60, 10)], STRUT, 5, BLACK)
    has(geo, 'pressing', 'holes', 'weld', 'flange')
    # The sheet that wraps the tube and joins both cheeks behind it.
    return revolve(geo, BLACK, [(r + 0.4, low.z - 30), (r + 5, low.z - 30), (r + 5, top.z + 33), (r + 0.4, top.z + 33)], S, 24, 84, 276)


def link_ear():
    """A bent plate on the tube's front side. The link's pin goes through it from the car's middle."""
    hook = pt('linkTop') + V(0, -24, 0)
    ahead = OUT.cross(STRUT).normalized()
    outline = fillet([(-27, -26), (27, -26), (27, 12), (14, 22), (-14, 22), (-27, 12)], 8, 4)
    geo = slab(Geo(), BLACK, outline, 4, frame(hook, STRUT, ahead), [circle(0, 0, 6.3, 16)], 0.6)
    for s in (-1, 1):
        geo.put(bar(hook + STRUT * 27 * s - ahead * 30 + OUT * 10, hook + STRUT * 27 * s + ahead * 8 + OUT * 6, 24, 4, 10, 4, OUT, BLACK), I)
    return geo


def strut_mount():
    """The rubber mount below the body, with its three studs, and the bearing that lets the strut turn."""
    outline = [polar(r, a + d) for a in (90, 210, 330) for r, d in ((78, -14), (78, 14), (56, 42), (56, 78))]
    geo = slab(Geo(), BLACK, outline, 3.5, S @ T(0, 0, 8), [circle(0, 0, 30, 36), *(circle(polar(66, a).x, polar(66, a).y, 4, 12) for a in (150, 270))], 0.6)
    has(geo, 'pressing', 'holes', 'flange')
    revolve(geo, BLACK, [(30, 5), (49, 5), (45, -7), (48, -7), (52, 4), (52, 10), (41, 11), (41, 13), (32, 16), (30, 16)], S, 48)
    revolve(geo, RUBBER, [(11, -6), (29, -5), (30, 5), (30, 14), (11, 16)], S, 40)
    revolve(geo, STEEL, [(7.2, -8), (11, -8), (11, 17), (7.2, 17)], S, 24)
    for a in (90, 210, 330):
        p = polar(62, a)
        lathe(geo, ZINC, [(8, 5), (8, 8.2), (5, 8.2), (5, 25), (4, 26.5)], S @ T(p.x, p.y, 0), 14)
    b = BEARING
    bearing = revolve(Geo(), 'plastic-black', [(b['inner'] / 2 + 2, -7.4), (50, -7.4), (b['outer'] / 2, -10), (b['outer'] / 2, -17), (46, -7.4 - b['high']), (b['inner'] / 2 + 2, -7.4 - b['high'])], S, 48)
    seam_line(bearing, 'plastic-black', S, circle(0, 0, b['outer'] / 2 - 0.2, 48), -13.5)
    for a in range(0, 360, 60):
        p = polar(b['outer'] / 2 - 1.5, a)
        bearing.put(box(Geo(), 'plastic-black', -4, 4, -2.2, 2.2, -17, -12, 0.6), S @ T(p.x, p.y, 0) @ spin(a + 90))
    return geo, has(bearing, 'molding', 'shape')


def spring_seat():
    """The upper seat, which holds the dust boot: it turns with the spring."""
    geo = revolve(Geo(), BLACK, [(14, -21.6), (46, -21.6), (62, -23), (66, -26), (66, -29), (63, -27), (46, -24.5), (36, -24.5), (36, -36), (33.6, -36), (33.6, -24), (14, -24)], S, 48)
    for a in range(0, 360, 60):
        p = polar(54, a)
        geo.put(revolve(Geo(), BLACK, [(0, -21), (5, -21.2), (7, -22.6), (7, -24), (0, -24)], S @ T(p.x, p.y, 0), 14), I)
    has(geo, 'pressing', 'beads', 'flange', 'shape')
    return revolve(geo, RUBBER, [(40, -24.8), (62, -27.4), (66, -29.4), (64, -30), (42, -27)], S, 48)


def bump_stop():
    r, high = STOP[0] / 2, STOP[1]
    rings = [(r - 3, -25)]
    for k in range(4):
        z = -28 - k * high / 4.4
        rings += [(r - k * 2.5, z), (r - k * 2.5, z - 12), (r - 5 - k * 2.5, z - 15.5)]
    return has(revolve(Geo(), 'foam', [*rings, (r - 13, -25 - high), (11.8, -25 - high), (11.8, -25)], S, 32), 'molding', 'ribs', 'shape')


def front_spring():
    """How many turns, and how its ends narrow, is from three photos."""
    r = (F_SPRING['outer'] - F_SPRING['wire']) / 2
    radius = lambda t: r - 24 * max(0, (t - 0.78) / 0.22) ** 1.5 - 10 * max(0, (0.12 - t) / 0.12) ** 1.5
    return coil(F_SPRING['wire'], 4.4, SEAT, SEAT + FRONT_LONG - 3.5, radius, S, start=200, step=12, marks=((0.46, 0.475, 'label-blue'), (0.66, 0.675, 'label-red')))


# ---------------------------------------------------------------- Stabilizer bar and link

B = P['barAxis']


def stabilizer_half():
    """Its left half, from the car's middle on: the right side has the same one, mirrored, and the bar twists between them."""
    e = P['linkLow']
    line = [(0, 0, 0), (120, 0, 0), (240, 0, 0), (300, 0, 0), (322, 3, 4), (342, 14, 26), (360, 36, 62), (384, 55, 102), (422, 62, 142), (470, 62, 182), (515, 58, 212), (545, 50, 236)]
    line = [C(x, B[1] + y, B[2] + z) for x, y, z in line] + [C(551, e[1] + 3, e[2] - 20)]
    geo = tube(Geo(), BLACK, line, BAR / 2, 14, 20)
    # Its end is pressed flat, with a hole for the link's pin.
    slab(geo, BLACK, fillet([(-30, -11), (8, -15), (17, -8), (17, 8), (8, 15), (-30, 11)], 5, 4), 9, frame(C(547.5, e[1], e[2]), FRONT, -UP), [circle(0, 0, 6.2, 16)], 1.5)
    # Two dots of paint, as on a used one, and the stop beside the bushing.
    ground(geo, upright(C(8, B[1], B[2]), OUT), BAR / 2 + 0.1, 0, 14, 'label-red')
    has(geo, 'casting', 'shape', 'holes')
    return revolve(geo, ALU, [(BAR / 2, 0), (BAR / 2 + 4.5, 0), (BAR / 2 + 4.5, 9), (BAR / 2, 9)], upright(C(B[0] + 32, B[1], B[2]), OUT), 24)


def stabilizer_bush():
    """52 x 60 mm by three makers, below a clamp."""
    b = C(*B)
    bow = lambda r, turns: [polar(r, a) + V(0, 5) for a in turns]
    outline = [V(-30, -24), V(30, -24), V(30, -14), *bow(21, range(-10, 191, 20)), V(-30, -14)]
    geo = slab(Geo(), RUBBER, outline, 52, frame(b + V(0, 26, 0), -FRONT, UP) @ T(0, 0, 0), [circle(0, 0, BAR / 2, 24)], 1)
    clip = [V(-46, -26), V(-46, -23), V(-24, -23), *bow(24, range(190, -11, -20)), V(24, -23), V(46, -23), V(46, -26), V(21.6, -26), *bow(21.4, range(-10, 191, 20)), V(-21.6, -26)]
    return geo, has(slab(Geo(), BLACK, clip, 34, frame(b + V(0, 17, 0), -FRONT, UP), (), 0.3), 'clamp', 'pressing')


def link():
    """360 mm between its joints, by eight makers."""
    ends = pt('linkLow'), pt('linkTop')
    geo, pins = rod(*ends, LINK_ROD / 2, n=16, mat=ALU), Geo()
    for p in ends:
        revolve(geo, ALU, [(0, -11), (13, -11), (15, -8), (15, 7), (0, 7)], upright(p, OUT), 24)
        lathe(pins, ZINC, [(6, 5), (6, 17), (11, 17), (11, 20), (6, 20), (6, 47), (5, 48)], upright(p, OUT), 16)
        pins.put(small_boot(p, OUT, 14, 7, 6, 17), I)
    return has(geo, 'casting', 'machined', 'shape'), has(pins, 'machined', 'shape')


# ---------------------------------------------------------------- Steering rack

_, RACK_Y, RACK_Z = P['rackEnd']
HOUSE = 286  # the housing's ends, from the car's middle
ROD_AT, ROD_END = pt('rackEnd'), pt('rodEnd')
ROD_WAY = (ROD_END - ROD_AT).normalized()
BOOT_LONG = 155  # as built in; free it's 182
ROD_OUT = (ROD_END - ROD_AT).length - 180  # where the outer end starts on the rod
BOOT_END = ROD_AT + ROD_WAY * (HOUSE - 14 + BOOT_LONG - P['rackEnd'][0])
PINION = pt('pinion')
PIN_UP = (pt('lowerJoint') - PINION).normalized()


def across(x, way=OUT):
    return upright(C(x, RACK_Y, RACK_Z), way)


def rack_housing():
    """After the catalog's drawing: a tube with ribs, a tower for the pinion, and two feet. Only the boots' ends and the bolts are known."""
    end = RACK_BOOT['big'] / 2
    shapes = [rod(C(-HOUSE + 20, RACK_Y, RACK_Z), C(HOUSE - 20, RACK_Y, RACK_Z), 23, mat=ALU)]
    shapes += [bar(C(-190 + 60 * k, RACK_Y, RACK_Z), C(-186 + 60 * k, RACK_Y, RACK_Z), 54, 54, mat=ALU) for k in range(6)]
    cuts = [rod(C(-300, RACK_Y, RACK_Z), C(300, RACK_Y, RACK_Z), 14.5), rod(PINION - PIN_UP * 28, PINION + PIN_UP * 90, 14)]
    for s in (1, -1):
        shapes.append(revolve(Geo(), ALU, [(0, 60), (24, 60), (end - 1, 0), (end - 1, -26), (0, -26)], across(s * (HOUSE - 26), OUT * -s), 36))
        foot = lambda y: C(s * P_RACK[0], y, P_RACK[2])
        shapes += [rod(foot(RACK_Y - 31), foot(RACK_Y + 24), 17, mat=ALU), bar(foot(RACK_Y - 4), C(s * P_RACK[0], RACK_Y, RACK_Z), 34, 40, mat=ALU)]
        cuts += [rod(foot(150), foot(400), 7.4), rod(C(s * (HOUSE - 62), RACK_Y, RACK_Z), C(s * (HOUSE + 20), RACK_Y, RACK_Z), 22.5)]
    guide = PIN_UP.cross(OUT).normalized()
    guide = guide if guide.x > 0 else -guide
    shapes += [rod(PINION - PIN_UP * 34, PINION + PIN_UP * 46, 25, mat=ALU), rod(PINION + PIN_UP * 40, PINION + PIN_UP * 66, 23, 21, mat=ALU), rod(PINION, PINION + guide * 44, 21, mat=ALU)]
    geo = cast(Geo(), ALU, shapes, 26000, cuts, voxel=1.5, soften=4)
    # Faces and screws that a machine made: at the feet, around the pinion, and the cap over the spring that presses the rack to it.
    for s in (1, -1):
        for y in (RACK_Y + 24, RACK_Y - 31):
            revolve(geo, 'aluminum-machined', [(7.5, -0.6), (16, -0.6), (16, 0.35), (7.5, 0.35)], upright(C(s * P_RACK[0], y, P_RACK[2]), UP if y > RACK_Y else -UP), 32)
    cap = upright(PINION + guide * 44, guide)
    lathe(geo, 'aluminum-machined', [(19, -1), (19, 3), (18, 4)], cap, 24)
    lathe(geo, ZINC, [(12, 3), (12, 7), (11, 8)], cap, 6)
    revolve(geo, 'rubber', [(10.4, 65), (21, 65), (21, 67), (15, 69), (10.4, 69)], upright(PINION, PIN_UP), 28)
    label(geo, upright(C(40, RACK_Y + 0.4, RACK_Z), FRONT, OUT) @ T(0, 0, 23.2), 'unread-code', 34)
    return has(geo, 'casting', 'machined', 'bosses')


def rack():
    """The toothed bar. Its teeth are only drawn around the pinion, 7 mm apart, by eye."""
    half = P['rackEnd'][0] - 12
    geo = lathe(Geo(), STEEL, [(13, -half), (14, -half + 1), (14, half - 1), (13, half)], across(0), 28)
    for k in range(-14, 15):
        geo.put(box(Geo(), STEEL, -1.7, 1.7, -8, 8, 9, 13.9, 0.4), frame(C(P['pinion'][0] + 7 * k, RACK_Y, RACK_Z), OUT, UP))
    ground(geo, across(0), 13.95, -half + 40, half - 40)
    return has(geo, 'teeth', 'machined')


def pinion():
    place = upright(PINION, PIN_UP)
    geo = lathe(Geo(), STEEL, [(7, -27), (8, -26), (8, -18), (8, 24), (10, 26), (10, 70), (8.5, 71), (8.5, 96), (7.5, 98)], place, 24)
    # Eight teeth that run around it slowly, a ball bearing's seat, and splines for the shaft above.
    for k in range(8):
        for t in range(8):
            geo.put(box(Geo(), STEEL, 7, 10.4, -1.6, 1.6, -16 + 4 * t, -11.8 + 4 * t, 0.5), place @ spin(45 * k + 3.4 * t))
    ground(geo, place, 10, 30, 62)
    return splines(geo, place, 8.6, 74, 95, 30, 0.7)


def tie_rod():
    geo = lathe(Geo(), STEEL, [(7, -17), (14, -14), (17.5, -6), (17.5, 4), (13, 13), (8, 17), (7.5, 24), (7.5, ROD_OUT - 60), (9.5, ROD_OUT - 56), (9.5, ROD_OUT - 26), (7.5, ROD_OUT - 24), (7.5, ROD_OUT + 32), (6.5, ROD_OUT + 33)], upright(ROD_AT, ROD_WAY), 24)
    # Its thread, and two flats for a wrench.
    for k in range(18):
        z = ROD_OUT - 20 + 1.5 * k
        revolve(geo, STEEL, [(6.6, z - 0.7), (7.6, z), (6.6, z + 0.7)], upright(ROD_AT, ROD_WAY), 20)
    lathe(geo, STEEL, [(10.4, ROD_OUT - 50), (11, ROD_OUT - 49), (11, ROD_OUT - 34), (10.4, ROD_OUT - 33)], upright(ROD_AT, ROD_WAY), 6)
    return has(geo, 'machined', 'casting')


def rack_end():
    """The rack's end holds the tie rod's inner ball."""
    return revolve(Geo(), STEEL, [(0, -24), (16, -24), (20, -20), (20, 8), (17.8, 8), (17.8, -14), (0, -18)], across(P['rackEnd'][0]), 28)


def rod_end():
    """The forged outer end: M15 x 1.5 inside, bent around the wheel. 205 mm long by its maker's box."""
    long = (ROD_END - ROD_AT).length
    start, bend = ROD_AT + ROD_WAY * ROD_OUT, V(14, 0, -4)
    line = [start, start + ROD_WAY * 44, ROD_AT + ROD_WAY * (long - 90) + bend, ROD_AT + ROD_WAY * (long - 45) + bend * 0.7, ROD_END + V(0, 6, -3)]
    shapes = [tube(Geo(), BLACK, line, 11.5, 8, 14), rod(ROD_END + V(0, 0, -17), ROD_END + V(0, 0, 11), 17, 18)]
    geo = cast(Geo(), BLACK, shapes, 6000, [rod(start - ROD_WAY * 5, start + ROD_WAY * 38, 7.6)], voxel=1.1, soften=3)
    # The lid that's pressed in below the ball, and the ground end around the thread.
    revolve(geo, ZINC, [(0, -18.6), (10, -18.6), (12, -17.4), (14, -17.4), (14, -16), (0, -16)], Matrix.Translation(ROD_END), 24)
    revolve(geo, 'iron-machined', [(7.6, -0.4), (11, -0.4), (11.4, 0.4), (7.6, 0.4)], upright(start, ROD_WAY), 24)
    return has(geo, 'machined')


# ---------------------------------------------------------------- Column

LOW, HIGH, WHEEL = pt('lowerJoint'), pt('upperJoint'), pt('steeringWheel')
COL = (WHEEL - HIGH).normalized()
MIDDLE = (HIGH - LOW).normalized()
COL_LONG = (WHEEL - HIGH).length


def yoke(at, away, pin_way, r=13):
    """One half of a universal joint: a sleeve `away` from the cross, and two cheeks on its pin."""
    place = upright(at, away, pin_way)
    geo = Geo()
    for s in (1, -1):
        slab(geo, STEEL, fillet([(-r, -r), (r, -r), (r, 24), (-r, 24)], 8, 4), 6, place @ frame((s * 17 - 3, 0, 0), (0, 1, 0), (0, 0, 1)), [circle(0, 0, 5.5, 14)], 0.8)
    return revolve(geo, STEEL, [(9.2, 18), (19, 18), (20, 22), (16, 34), (16, 46), (9.2, 46)], place, 24)


def pin_ways(first, second):
    """The cross's two pins: each square to its own shaft."""
    a = first.cross(second).normalized()
    return a, second.cross(a).normalized()


def lower_shaft():
    """45221: a sleeve on the pinion's splines, and a spline of its own in the joint above."""
    place, top = upright(PINION, PIN_UP), (LOW - PINION).length
    geo = revolve(Geo(), STEEL, [(8.6, 70), (15, 70), (15, 112), (11, 118), (11, top - 48), (8.8, top - 46), (8.8, top - 20), (0, top - 20), (0, 100), (8.6, 100)], place, 24)
    for x in (-11.5, 11.5):
        geo.put(box(Geo(), STEEL, 6, 24, x - 2.5, x + 2.5, 78, 98, 1), place)
    geo.put(rod(place @ V(17, -15, 88), place @ V(17, 15, 88), 4, mat=ZINC), I)
    lathe(geo, ZINC, [(6.6, 0), (6.6, 6), (6, 6.6)], upright(place @ V(17, -14, 88), place.to_3x3() @ V(0, -1, 0)), 6)
    return splines(geo, place, 9.6, top - 46, top - 22, 28, 0.7)


def intermediate_shaft():
    """45260: two universal joints on a shaft that can slide together. Its length follows from where its ends are, which is a guess."""
    long = (HIGH - LOW).length
    geo = revolve(Geo(), STEEL, [(8, 40), (17, 40), (17, long * 0.58), (18.5, long * 0.58), (18.5, long * 0.63), (11, long * 0.63), (11, long - 40), (8, long - 40)], upright(LOW, MIDDLE), 24)
    for at, away, other in ((LOW, MIDDLE, PIN_UP), (HIGH, -MIDDLE, COL)):
        ways = pin_ways(other, away)
        geo.put(yoke(at, away, ways[1]), I)
        for way in ways:
            geo.put(rod(at - way * 20.5, at + way * 20.5, 5.4, n=14, mat=STEEL), I)
            for e in (-1, 1):
                revolve(geo, 'iron-machined', [(0, 0), (4.6, 0), (4.6, 0.5), (0, 0.5)], upright(at + way * 20.4 * e, way * e), 18)
    return splines(geo, upright(LOW, MIDDLE), 12.2, long * 0.635, long - 44, 32, 0.8)


def column_shaft():
    """What turns with the wheel: the upper joint's yoke, and the shaft with its splines."""
    geo = yoke(HIGH, COL, pin_ways(COL, MIDDLE)[0])
    return lathe(geo, STEEL, [(9, 44), (11, 45), (11, COL_LONG - 62), (9, COL_LONG - 58), (8.5, COL_LONG - 26), (6, COL_LONG - 24), (6, COL_LONG - 4), (5, COL_LONG - 3)], upright(HIGH, COL), 24) and splines(geo, upright(HIGH, COL), 9.1, COL_LONG - 56, COL_LONG - 28, 36, 0.6)


CP = upright(HIGH, COL, -OUT)  # x to the car's right, y up from the column, z to the driver


def in_column(x, y, z):
    return CP @ V(x, y, z)


def column_housing():
    """After six used ones: gearbox at the lower end, the tilting bracket around the tube, and two ears for the body."""
    at = in_column
    shapes = [rod(at(0, 0, 48), at(0, 0, 100), 46, mat=ALU), rod(at(0, 0, 96), at(0, 0, 128), 40, 25, mat=ALU), rod(at(58, -22, 62), at(58, 26, 62), 30, mat=ALU), bar(at(0, 0, 74), at(60, 0, 68), 44, 56, side=COL, mat=ALU)]
    shapes += [bar(at(s * 30, 24, 62), at(s * 30, 62, 52), 22, 14, side=COL, mat=ALU) for s in (1, -1)]
    geo = cast(Geo(), ALU, shapes, 12000, [rod(at(0, 0, 40), at(0, 0, 130), 12), rod(at(-60, 62, 52), at(60, 62, 52), 5.2), rod(at(0, 0, 40), at(0, 0, 56), 24)], voxel=1.4, soften=4)
    z = COL_LONG
    revolve(geo, STEEL, [(20, 126), (22, 126), (22, z - 210), (27, z - 206), (27, z - 92), (30, z - 90), (30, z - 78), (13, z - 78), (13, z - 84), (24, z - 86), (24, z - 204), (20, z - 206)], CP, 32)
    # The sheet that holds it to the body, above the tube, with a cheek on each side.
    z -= 230
    axes = CP.to_3x3()
    slab(geo, 'steel-galvanized', fillet([(-76, -34), (76, -34), (76, 34), (-76, 34)], 8, 4), 3, frame(at(0, 48, z), axes @ V(1, 0, 0), axes @ V(0, 0, 1)), [circle(s * 60, 0, 6, 14) for s in (1, -1)], 0.5)
    for s in (1, -1):
        lathe(geo, ZINC, [(7, 0), (7, 3), (6.2, 3.6)], upright(at(s * 60, 49.5, z), axes @ V(0, 1, 0)), 6)
        slab(geo, 'steel-galvanized', fillet([(-30, -30), (30, -30), (34, 46), (-34, 46)], 6, 3), 3, frame(at(s * 34 + 1.5, 0, z), axes @ V(0, 0, 1), axes @ V(0, 1, 0)), [circle(0, 0, 5.2, 12)], 0.5)
    revolve(geo, 'aluminum-machined', [(38, 45.4), (45, 45.4), (45, 47.8), (38, 47.8)], CP, 48)
    for a in (30, 150, 270):
        p = polar(41, a)
        lathe(geo, ZINC, [(5.8, 45.6), (5.8, 41), (5, 40.4)], CP @ T(p.x, p.y, 0), 6)
    label(geo, frame(at(0, 22.4, COL_LONG - 160), axes @ V(0, 0, 1), axes @ V(-1, 0, 0)), 'unread-code', 46)
    return has(geo, 'machined', 'bosses')


def column_motor():
    """The assist motor below the gearbox. By photos."""
    place = upright(in_column(58, -20, 62), CP.to_3x3() @ V(0, -1, 0), COL)
    geo = revolve(Geo(), ALU, [(0, 0), (47, 0), (47, 12), (42, 14), (0, 14)], place, 40)
    revolve(geo, STEEL, [(0, 14), (42, 14), (42, 74), (39, 79), (16, 79), (15, 84), (0, 84)], place, 40)
    for a in (40, 220):
        p = polar(48, a)
        geo.put(rod(place @ V(p.x, p.y, 0), place @ V(p.x, p.y, 14), 9, mat=ALU), I)
    geo.put(box(Geo(), 'plastic-black', 36, 56, -17, 17, 20, 48, 3), place)
    plug(geo, place @ V(57, 0, 34), place.to_3x3() @ V(1, 0, 0), place.to_3x3() @ V(0, 0, 1), 26, 16, 20, 'plastic-gray', 2, 3, 24)
    for a in (40, 220):
        p = polar(48, a)
        lathe(geo, ZINC, [(5.8, 14), (5.8, 19), (5, 19.6)], place @ T(p.x, p.y, 0), 6)
    label(geo, frame(place @ V(0, -42.3, 46), place.to_3x3() @ V(1, 0, 0), place.to_3x3() @ V(0, 0, 1)), 'unread-tag', 30)
    return has(geo, 'casting', 'bosses')


def column_lever():
    z, at = COL_LONG - 230, in_column
    geo = tube(Geo(), BLACK, [at(-42, 0, z), at(-56, -8, z + 8), at(-60, -40, z + 40), at(-58, -64, z + 74)], 5, 8, 8)
    geo.put(rod(at(-46, 0, z), at(46, 0, z), 5, mat=ZINC), I)
    for s, e in ((-1, -46), (1, 46)):
        lathe(geo, ZINC, [(7, 0), (7, 5), (6.2, 6)], upright(at(e, 0, z), CP.to_3x3() @ V(s, 0, 0)), 6)
    return has(geo.put(box(Geo(), 'plastic-black', -16, 16, -6, 6, -14, 14, 4), CP @ T(-58, -70, z + 82)), 'molding', 'bolt')


def steering_wheel():
    """The leather rim on its cast frame. Spokes, keys, and the airbag hang on it: assemblies/steering-wheel. Its outline is off a photo seen square on."""
    place, n = upright(WHEEL, COL, -OUT), 16
    wide, high = WHEEL_R - 15, WHEEL_R - 34  # lower than wide, and flat below
    line = [polar(1, 90 - 5 * k) for k in range(72)]
    line = [V(p.x * wide, max(p.y, -0.965) * high, 0) for p in line]
    soft = 'leather-black'
    verts = []
    for p in line:
        out = V(p.x / wide ** 2, p.y / high ** 2, 0).normalized()
        verts += [place @ (p + out * (15 * math.cos(2 * math.pi * j / n)) + V(0, 0, 16.5 * math.sin(2 * math.pi * j / n))) for j in range(n)]
    faces = [(i * n + j, ((i + 1) % 72) * n + j, ((i + 1) % 72) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(72) for j in range(n)]
    geo = Geo().add(verts, faces, soft, sharp=80)
    # The seam on its inner side, a stitch every 5 mm.
    for i in range(72):
        p, q = line[i], line[(i + 1) % 72]
        for t in (0, 1 / 3, 2 / 3):
            at = p.lerp(q, t)
            out = V(at.x / wide ** 2, at.y / high ** 2, 0).normalized()
            stitch = frame(V(0, 0, 0), V(0, 0, 1), out)
            stitch.translation = at - out * 14.6
            geo.put(box(Geo(), 'rubber', -2.6, 2.6, -0.9, 0.9, -0.5, 0.5, 0.3), place @ stitch)
    for s in (1, -1):
        # The spokes to the sides are covered in leather, those below are metal under silver covers.
        cast(geo, soft, [bar(place @ V(s * 92, 10, -14), place @ V(s * (wide - 2), 12, -2), 22, 40, 20, 46, COL)], 1400, voxel=2, soften=6)
        cast(geo, 'aluminum-cast', [bar(place @ V(s * 26, -10, -22), place @ V(s * 100, 14, -14), 14, 40, 14, 34, COL), bar(place @ V(s * 40, -20, -20), place @ V(s * 66, -high * 0.95, -4), 12, 26, 12, 22, COL)], 1200, voxel=2, soften=4)
    revolve(geo, 'aluminum-cast', [(9, -44), (24, -44), (34, -30), (34, -16), (9, -16)], place, 36)
    geo.details |= {'stitches', 'casting', 'machined'}
    return geo


# ---------------------------------------------------------------- Drive shafts


def shaft_parts(side):
    """Lengths are off a photo with a ruler (left, +- 4 mm), and by proportion (right). z runs from the inner joint's middle outward."""
    a, b = C(*P['shaftInner'][side]), pt('shaftOuter')
    way, whole = (b - a).normalized(), (b - a).length
    line, inner, can = upright(a, way), upright(a, OUT), CAN / 2
    # The can with three tracks, and its stub into the transaxle: where the seal runs (50 and 40 mm by its maker), then thinner, then its splines.
    seal, neck, end = (25, -62.5, 118) if side == 'left' else (20, -68, 128)
    outline = [polar(can if abs(d) < 34 else can - 5.5, 120 * k + d) for k in range(3) for d in (-60, -40, -30, -15, 0, 15, 30, 40)]
    geo = slab(Geo(), STEEL, outline, 70, inner @ T(0, 0, -36), [[p * 0.88 for p in outline]], 1)
    revolve(geo, STEEL, [(0, -32), (can - 6, -32), (can - 6, -40), (34, -40), (28, -44), (seal, -48), (seal, neck), (17.6, neck - 2), (17.6, -84), (13.6, -86), (13.6, 2 - end), (12, -end), (0, -end)], inner, 40)
    ground(geo, inner, seal, -61, -49)
    splines(geo, inner, 13.7, 4 - end, -87, 26, 0.8)
    has(geo, 'casting')
    ring = revolve(Geo(), BLACK, [(can - 8, -41.6), (can - 1, -41.6), (can + 1, -39.6), (can + 1, -36.4), (can + 0.2, -36.4), (can - 1, -40), (can - 8, -40)], inner, 40)
    has(ring, 'pressing', 'machined', 'casting')
    start, end = 118 if side == 'left' else 130, whole - 116
    body = [(12.5, start), (13, start + 6), (12, end - 60), (12.5, end)] if side == 'left' else [(12.5, start), (21, start + 20), (21, end - 24), (12.5, end)]
    shaft = lathe(Geo(), BLACK, [(11, -14), (12, -12), (12, start - 6), *body, (12.5, whole - 14), (11, whole - 12)], line, 28)
    for z in (start - 4, end + 4):
        revolve(shaft, BLACK, [(12, z - 3), (13.6, z - 2), (13.6, z + 2), (12, z + 3)], line, 28)
    ground(shaft, line, 12.1, -12, 8)
    has(shaft, 'casting')
    spider = revolve(Geo(), STEEL, [(12, -14), (17, -14), (17, 14), (12, 14)], line, 24)
    for k in range(3):
        spider.put(revolve(Geo(), STEEL, [(0, 14), (8, 14), (8, 20), (16, 20), (16, 32), (13, 35), (0, 35)], line @ spin(120 * k) @ frame((0, 0, 0), (0, 1, 0), (0, 0, 1)), 20), I)
    mid, r = (start + (end - start) * 0.62, 12.6) if side == 'left' else (278, 21)
    at = line @ T(0, 0, mid)
    weight = revolve(Geo(), RUBBER, [(r, -36), (r + 4, -36), (r + 4, -26), (max(25, r + 6), -24), (max(27, r + 9), -20), (max(27, r + 9), 20), (max(25, r + 6), 24), (r + 4, 26), (r + 4, 36), (r, 36)], at, 32)
    has(weight, 'molding', 'shape')
    straps = Geo().put(band(r + 4, 6, at, -34), I).put(band(r + 4, 6, at, 28), I)
    # A wire in a groove at the can's mouth keeps the rollers from pulling out. An open ring near the stub's end snaps in behind the side gear.
    lip = [p * 0.872 for p in outline]
    stop = tube(Geo(), STEEL, [inner @ V(p.x, p.y, 31) for p in lip[1:]], 1.1, 5, 8)
    tip = -118 if side == 'left' else -128
    snap = revolve(Geo(), STEEL, [(12.4, tip + 5), (14.6, tip + 5), (14.6, tip + 6.6), (12.4, tip + 6.6)], inner, 32, 25, 335)
    boots = bellows(24, 24 + BOOT_IN[2], can + 0.6, BOOT_IN[0] / 2, 6, 6, line, neck=9), bellows(whole - 14 - BOOT_OUT[2], whole - 14, BOOT_OUT[0] / 2, BELL / 2 + 0.6, 6, 6, line, neck=9)
    clamps = band(can + 2.3, 7, line, 25), band(BOOT_IN[0] / 2 + 1.7, 7, line, 16 + BOOT_IN[2]), band(BOOT_OUT[0] / 2 + 1.7, 7, line, whole - 13 - BOOT_OUT[2]), band(BELL / 2 + 2.3, 7, line, whole - 22)
    return a, b, way, whole, geo, ring, shaft, spider, weight, boots, clamps, (straps, stop, snap)


def outer_bell(b):
    """The outer joint: 85 mm across, with 26 teeth on its stub, by its maker."""
    place, r = upright(b, OUT), BELL / 2
    geo = revolve(Geo(), STEEL, [(r - 6, -24), (r, -24), (r, 22), (r - 4, 28), (32, 34), (32, 46), (13.9, 48.6), (13.9, 74), (0, 74), (0, 30), (24, 26), (r - 6, 12)], place, 48)
    revolve(geo, BLACK, [(32, 36), (44, 36), (44.4, 42), (42, 42), (42, 38.5), (32, 38.5)], place, 40)
    splines(geo, place, 14.2, 49, 73, 26, 1.0)
    ground(geo, place, 32, 37, 45)
    has(geo, 'casting')
    # The ball cage, as far as one sees it past the bar.
    return revolve(geo, STEEL, [(15, -13), (28, -13), (32, 0), (28, 13), (15, 13)], place, 32)


# ---------------------------------------------------------------- Rear axle

RB = P['beamBush']
HUB_REAR = 811.5 - 57.6  # the face of the plate that the brakes sit on
EYE = V(0.34, 1, 0).normalized()  # the bushing's axis: its bolt comes from outside. How slanted is by eye


def rear_arm():
    """The left arm with all that's welded to it. Bushing, spring seat, hub, and damper are fitted places, the sheets between them are by eye."""
    c, eye = C, pt('beamBush')
    _, hy, hz = P['hubRear']
    beside = lambda x, back, up: c(x, hy + up, hz - back)  # beside the hub's axis: `back` to the rear
    shapes = [rod(eye - EYE * 33, eye + EYE * 33, 43.5, n=36, mat=BLACK)]
    seam = []
    # The arm itself: one swept hollow of two pressed halves, narrow behind the bushing and widest where the beam goes in.
    way = [(575, 309, -1004, 56, 52), (570, 303, -1045, 60, 56), (558, 291, -1105, 72, 64), (554, 283, -1165, 88, 78), (570, 285, -1222, 90, 80), (610, 298, -1282, 80, 74), (660, 314, -1336, 72, 70), (704, 325, -1392, 66, 70)]
    shapes.append(swept(way, seam))
    shapes += [rod(beside(690, 0, 0), beside(HUB_REAR, 0, 0), 52, n=36, mat=BLACK), bar(c(556, 278, -1180), c(470, 277, -1180), 74, 92, mat=BLACK)]
    shapes.append(slab(Geo(), BLACK, fillet([(-62, -60), (62, -60), (64, 62), (-60, 64)], 18, 4), 9, frame(beside(HUB_REAR - 9, 0, 0), V(1, 0, 0), UP) @ Matrix.Rotation(0, 4, 'Z'), (), 1))
    ears = [polar(84, 25) + V(-t * math.sin(math.radians(25)), t * math.cos(math.radians(25))) for t in (56, -56)]
    for p in ears:
        side = V(-p.y, 0, p.x)
        shapes += [rod(beside(714.6, *p), beside(727, *p), 15, mat=BLACK), bar(beside(720.5, *p), beside(712, *(p * 0.55)), 32, 11, 60, 24, side, BLACK)]
    # The spring's pan, and the webs that carry it.
    sx, sy, sz = P['springLow']
    shapes += [bar(c(618, 258, -1330), c(690, 292, -1378), 74, 40, 80, 50, (1, 0, 0), BLACK), bar(c(540, 250, -1262), c(560, 262, -1200), 70, 24, 60, 40, (0, 1, 0), BLACK)]
    # The damper's fork.
    dx, dy, dz = P['damperLow']
    shapes += [bar(c(dx + s * 25, dy - 14, dz - 6), c(dx + s * 28, dy + 58, dz + 62), 40, 6, 74, 6, (1, 0, 0), BLACK) for s in (1, -1)]
    shapes.append(bar(c(dx - 20, dy + 40, dz + 66), c(dx + 60, dy + 60, dz + 66), 50, 14, mat=BLACK))
    cuts = [rod(eye - EYE * 60, eye + EYE * 60, 39.6, n=36), rod(beside(680, 0, 0), beside(800, 0, 0), 38.5, n=36), rod(c(sx, sy - 30, sz), c(sx, sy + 30, sz), 25.5, n=28)]
    cuts += [rod(beside(700, *p), beside(760, *p), 5.7) for p in ears] + [rod(beside(HUB_REAR - 20, *polar(54, 45 + 90 * k)), beside(HUB_REAR + 10, *polar(54, 45 + 90 * k)), 6.4) for k in range(4)]
    cuts += [rod(c(dx - 60, dy, dz), c(dx + 60, dy, dz), 6.4), *(rod(D_LOW, D_LOW + Matrix.Rotation(math.radians(a), 3, 'Y') @ DAMP * 170, 30) for a in (-9, 0, 9)), bar(c(dx - 21.6, dy, dz), c(dx + 21.6, dy, dz), 74, 74, mat=BLACK), rod(c(sx, sy + 3, sz), c(sx, sy + 260, sz + 6), 68, n=36)]
    geo = cast(Geo(), BLACK, shapes, 36000, cuts, voxel=2, soften=4)
    # What's inside: it's welded from sheet, 3 mm thick, so the rooms in it are walls that look inward.
    w = 3
    inner = [swept([(x, y, z, wide - 2 * w, tall - 2 * w) for x, y, z, wide, tall in way]), bar(c(556, 278, -1180), c(470 + w, 277, -1180), 74 - 2 * w, 92 - 2 * w, mat=BLACK)]
    inner += [bar(c(618 + w, 258, -1330), c(690, 292, -1378), 74 - 2 * w, 40 - 2 * w, 80 - 2 * w, 50 - 2 * w, (1, 0, 0), BLACK), bar(c(540, 250, -1262), c(560, 262, -1200), 70 - 2 * w, 24 - 2 * w, 60 - 2 * w, 40 - 2 * w, (0, 1, 0), BLACK)]
    keep = [rod(eye - EYE * 60, eye + EYE * 60, 43.5 + w, n=36), rod(beside(680, 0, 0), beside(800, 0, 0), 38.5 + w + 2, n=36), rod(c(sx, sy + 3, sz), c(sx, sy + 260, sz + 6), 68 + w, n=36), rod(c(sx, sy - 60, sz), c(sx, sy + 40, sz), 25.5 + w, n=28)]
    keep += [bar(c(HUB_REAR - 9 - w, hy, hz), c(HUB_REAR + 40, hy, hz), 200, 200, mat=BLACK), bar(c(dx - 21.6 - w, dy, dz), c(dx + 21.6 + w, dy, dz), 74 + 2 * w, 74 + 2 * w, mat=BLACK)]
    keep += [rod(D_LOW, D_LOW + Matrix.Rotation(math.radians(a), 3, 'Y') @ DAMP * 170, 30 + w) for a in (-9, 0, 9)]
    geo.put(inside_out(cast(Geo(), BLACK, inner, 14000, keep, voxel=2, soften=4)), I)
    geo.put(spring_pan(), I)
    # Seams: along the arm's lower side, around the bushing, and where the beam goes in.
    weld(geo, seam[2:-5], OUT, 5, BLACK)
    for s in (-24, 24):
        ring = [eye + EYE * s + V(-math.cos(math.radians(a)), 0, math.sin(math.radians(a))) * 44 for a in range(130, 231, 9)]
        weld(geo, ring, EYE * (1 if s > 0 else -1), 5, BLACK)
    weld(geo, [c(472, 312 + up, -1180 - back) for back, up in ((-47, -34), (-48, -8), (-41, 9), (-24, 15), (0, 15), (24, 15), (41, 9), (48, -8), (47, -34))], -OUT, 5, BLACK)
    return has(geo, 'pressing', 'flange', 'holes', 'weld')


def swept(rows, seam=None, corner=0.42, mat=BLACK):
    """A closed body along a curve: (x, y, z of the car, width, height) of each round-cornered section, smooth between them."""
    line = spline([C(*row[:3]) for row in rows], 14)
    along_ = np.concatenate([[0], np.cumsum([(b - a).length for a, b in zip(line, line[1:])])])
    near = [min(range(len(line)), key=lambda k: (line[k] - C(*row[:3])).length) for row in rows]
    at_ = [along_[k] for k in near]
    wide, tall = (np.interp(along_, at_, [row[k] for row in rows]) for k in (3, 4))
    rings = []
    for k, p in enumerate(line):
        way = (line[min(k + 1, len(line) - 1)] - line[max(k - 1, 0)]).normalized()
        side = way.cross(UP).normalized()
        up = side.cross(way)
        if seam is not None:
            seam.append(p + side * (wide[k] / 2 - 0.5) - up * tall[k] * 0.05)
        rings.append([p + side * q.x + up * q.y for q in rect(-wide[k] / 2, wide[k] / 2, -tall[k] / 2, tall[k] / 2, min(wide[k], tall[k]) * corner, 5)])
    return loft(Geo(), mat, rings)


def spring_pan():
    """The bowl below the spring, one sheet with the gusset that carries it: its outline and holes are off photos from both sides."""
    sx, sy, sz = P['springLow']
    around = [(sx + 86 * math.cos(math.radians(a)), sz + 86 * math.sin(math.radians(a))) for a in range(150, 301, 15)]
    edge = [(600, -1250), (548, -1200), (478, -1206), (446, -1236), (432, -1290), *around, (592, -1418), (640, -1402), (700, -1420), (716, -1396), (662, -1326)]
    h = field.Relief(lambda q: 241 + 0 * q[:, 0])
    h.cup(sx, sz, 67, -41, 11).cup(sx, sz, 31, -34, 6)
    h.band([(478, -1238), (548, -1232)], 5, -6, 7).band([(630, -1330), (672, -1376)], 8, -6, 7)
    holes = [field.disc(sx, sz, 25.5, 32)] + [field.disc(sx + 49 * math.cos(math.radians(a)), sz + 49 * math.sin(math.radians(a)), 7, 16) for a in range(20, 380, 60)] + [field.disc(500, -1228, 6, 14)]
    geo = pressed_sheet(edged(edge, 14, 6), h, 3.5, holes, 8)
    return geo


def cross_beam():
    """The half of the beam between the arms: an upside-down U, 82 mm wide as seen from below, that twists."""
    half = [(47.5, -70), (43, -64), (41, -52), (40.5, -10), (38, 0), (32, 7), (22, 11), (10, 12)]
    under = [(6, 8), (20, 7), (29.5, 3), (34, -3), (36.5, -12), (37, -52), (39, -62), (44, -68)]
    out = [(-a, b) for a, b in half] + half[::-1]
    inner = under[::-1] + [(-a, b) for a, b in under]
    # It flares into the arm, and its legs get shorter there. The lips below are rolled outward.
    flare = lambda x: field.ramp(np.array(x, float), 340, 480)
    rows = [[C(x, 312 + b * (1 - 0.3 * flare(x) * (b < -20)), -1180 - a * (1 + 0.16 * flare(x))) for a, b in out + inner] for x in (0, *range(20, 500, 24))]
    n, m = 32, len(rows)
    faces = [(i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n) for i in range(m - 1) for k in range(n)]
    faces += [(i * n + k, i * n + k + 1, i * n + n - 2 - k, i * n + n - 1 - k)[::1 if i else -1] for i in (0, m - 1) for k in range(15)]
    return has(Geo().add([p for row in rows for p in row], faces, BLACK, sharp=30), 'pressing', 'flange', 'shape')


def beam_bush():
    w = BEAM_BUSH[0]
    place = upright(pt('beamBush') - EYE * (w / 2), EYE)
    geo = revolve(Geo(), RUBBER, [(15, 6), (39.4, 3), (43, 1), (43, 1.9), (39.4, 5), (39.4, w - 6), (30, w - 4), (15, w - 8)], place, 36)
    return revolve(geo, STEEL, [(7.4, 0), (15, 0), (15, w), (7.4, w)], place, 24)


SP = upright(pt('springLow'), pt('springHigh') - pt('springLow'), OUT)
SPRING_LONG = (pt('springHigh') - pt('springLow')).length


def rear_spring():
    mid, end = (R_SPRING['outer'] - R_SPRING['wire']) / 2, (R_SPRING['end'] + R_SPRING['wire']) / 2
    radius = lambda t: mid - (mid - end) * max(0, 1 - min(t, 1 - t) / 0.17) ** 1.4
    return coil(R_SPRING['wire'], R_SPRING['turns'], 8, SPRING_LONG - 12, radius, SP, start=30, step=12, marks=((0.5, 0.51, 'label-yellow'),))


def spring_pads():
    """Rubber below and above: 88 mm across, by their makers' boxes."""
    top = SPRING_LONG
    return revolve(Geo(), RUBBER, [(27, -3.4), (44, -3.4), (44, 8), (27, 8)], SP, 36), revolve(Geo(), RUBBER, [(26.5, top), (45, top), (45, top - 12), (35, top - 12), (34, top - 24), (26.5, top - 24)], SP, 36)


D_LOW, D_HIGH = pt('damperLow'), pt('damperHigh')
DAMP = (D_HIGH - D_LOW).normalized()
D = upright(D_HIGH, DAMP, OUT)


def damper_tube():
    r, low = 22.5, -(D_HIGH - D_LOW).length + 19
    # Hollow, with the inner tube that the piston runs in.
    geo = revolve(Geo(), BLACK, [(0, low), (r - 3, low), (r, low + 3), (r, -168), (r - 2, -165), (7, -165), (7, -170), (r - 2, -170), (r - 2, low + 4), (0, low + 4)], D, 32)
    revolve(geo, STEEL, [(12.5, low + 8), (14, low + 8), (14, -171), (12.5, -171)], D, 28)
    revolve(geo, STEEL, [(6.6, -192), (r - 2.1, -192), (r - 2.1, -171.5), (6.6, -171.5)], D, 28)
    eye = upright(D_LOW, OUT)
    revolve(geo, BLACK, [(15, -20), (20, -20), (20, 20), (15, 20)], eye, 32)
    revolve(geo, RUBBER, [(9, -19), (15, -19), (15, 19), (9, 19)], eye, 28)
    weld(geo, [D @ polar3(17, a, low + 1) for a in range(0, 361, 20)], -DAMP, 5, BLACK)
    # The maker's label around the tube, as on all five photos. It reads along the tube.
    label(geo, D @ T(r + 0.05, 0, low + 90) @ frame((0, 0, 0), (0, 0, 1), (0, -1, 0)), 'shock-absorber', bend=r, across='y')
    has(geo, 'sticker', 'weld', 'shape', 'pressing', 'machined')
    return revolve(geo, STEEL, [(6.2, -21.4), (9, -21.4), (9, 21.4), (6.2, 21.4)], eye, 24)


def damper_top():
    """Its rod, the long cover with the bump stop in it, and the rubber mount below the body."""
    shaft = lathe(Geo(), 'chrome', [(5.5, -300), (6.25, -299), (6.25, -14), (5, -13), (5, 32), (4, 33)], D, 18)
    cover = revolve(Geo(), RUBBER, [(8, -8), (24, -8), (27, -12), (27, -18), (23, -22), (27, -26), (27, -34), (25, -38), (29, -42), (29, -60), (30, -62), (30, -66), (29, -68), (29, -206), *((29 + 1.1 * (k % 2), -206 - 3.2 * k) for k in range(1, 9)), (29, -238), (26.5, -238), (26.5, -46), (22, -40), (8, -36)], D, 36)
    mount = revolve(Geo(), RUBBER, [(6.4, -7), (26, -7), (28, -3), (28, 3), (17, 6), (14, 14), (6.4, 14)], D, 32)
    has(cover, 'molding', 'ribs', 'shape')
    has(mount, 'molding', 'shape')
    return shaft, cover, revolve(mount, ZINC, [(6.4, 14), (19, 14), (19, 17), (6.4, 17)], D, 28)


# ---------------------------------------------------------------- Put it together


def front_center(root):
    top, middle = 'front-axle-center', C(0, RACK_Y, RACK_Z)
    node(top, root, (0, 0, 0))
    node('front-subframe', top, C(0, 200, P['armRear'][2]), subframe(), out=[0, -0.42, -0.1])
    node('front-crossmember', top, C(0, 210, 1900), cross_member(), out=[0, -0.3, 0.3])
    node('engine-lower-bar', top, C(98, 187, 1570), lower_bar(), out=[0, -0.42, 0.1])
    for k, (x, z) in enumerate(BAR_BOLTS, 1):
        screw(f'engine-lower-bar-bolt-{k}', top, C(x, 192.4 if k == 1 else 174, z), -UP, 12, 17, 24, out=[0, -0.5, 0.1])
    node('steering-rack-housing', top, middle, rack_housing(), out=[0, 0.16, -0.32])
    node('steering-rack', top, middle, out=[0, 0.24, -0.4])
    node('look-steering-rack', 'steering-rack', middle, rack())

    node('mount-steering-pinion', top, PINION, aim=PIN_UP, out=[0, 0.3, -0.36])
    node('steering-pinion', 'mount-steering-pinion', PINION)
    node('look-steering-pinion', 'steering-pinion', PINION, pinion())
    node('steering-lower-shaft', 'steering-pinion', LOW, lower_shaft().put(yoke(LOW, -PIN_UP, pin_ways(PIN_UP, MIDDLE)[0]), I), out=[0.08, 0, 0])
    node('mount-intermediate-shaft', top, LOW, aim=MIDDLE, out=[0, 0.42, -0.5])
    node('intermediate-shaft', 'mount-intermediate-shaft', LOW)
    node('look-intermediate-shaft', 'intermediate-shaft', LOW, intermediate_shaft())

    node('steering-column', top, HIGH, column_housing(), out=[0, 0.5, -0.62])
    node('steering-column-motor', top, HIGH, column_motor(), out=[-0.1, 0.4, -0.62])
    node('steering-column-lever', top, HIGH, column_lever(), out=[0, 0.4, -0.64])
    node('mount-steering-wheel', top, WHEEL, aim=COL, out=[0, 0.5, -0.62])
    node('steering-wheel', 'mount-steering-wheel', WHEEL)
    node('steering-column-shaft', 'steering-wheel', HIGH, column_shaft(), out=[0.06, 0, 0])
    node('look-steering-wheel', 'steering-wheel', WHEEL, steering_wheel(), out=[0.2, 0, 0])


def subframe_side(s):
    screw('subframe-front-bolt', s, C(P_FRONT[0], 298, P_FRONT[2]), -UP, 14, 19, 118, out=[0, -0.5, 0])
    screw('subframe-rear-bolt', s, C(P_REAR[0], 161, P_REAR[2]), -UP, 14, 19, 95, out=[0, -0.5, -0.1])
    node('front-side-rail', s, C(450, 200, 1680), side_rail(), out=[0, -0.36, 0.2])
    for k, (x, z) in enumerate((*MEMBER_BOLTS, (P_RAIL[0] + 17, P_RAIL[2]), (P_RAIL[0] - 17, P_RAIL[2] + 2)), 1):
        screw(f'front-side-rail-bolt-{k}', s, C(x, 193 if k < 3 else 180, z), -UP, 12, 17, 28 if k < 3 else 20, out=[0, -0.5, 0.2])
    node('front-subframe-brace', s, C(255, 156, 1196), brace(), out=[0, -0.5, -0.1])
    for k, (x, z) in enumerate(BRACE, 1):
        screw(f'subframe-brace-bolt-{k}', s, C(x, 154, z), -UP, 12, 17, 28, out=[0, -0.58, -0.1])
    screw('steering-rack-bolt', s, C(P_RACK[0], RACK_Y + 24, P_RACK[2]), UP, 14, 19, RACK_Y + 24 - 150, out=[0, 0.34, -0.32])
    nut('steering-rack-nut', s, C(P_RACK[0], 173.5, P_RACK[2]), -UP, 14, 19, 14, out=[0, -0.54, -0.1])


def arm_side(s):
    front, rear, ball = pt('armFront'), pt('armRear'), pt('ball')
    node('mount-front-lower-arm', s, front, aim=front - rear)
    n = 'front-lower-arm'
    node(n, 'mount-front-lower-arm', front)
    # Below a slanted mount, `out` counts in that mount's own axes: x to the front here, y up, z to the right.
    node(f'look-{n}', n, front, lower_arm(), out=[0, -0.2, 0])
    one, two = arm_bushings()
    node(f'{n}-front-bushing', n, front, one, out=[0.12, -0.2, 0])
    node(f'{n}-rear-bushing', n, rear, two, out=[0, -0.12, 0])
    node('front-ball-joint', n, ball, ball_joint(), out=[0, -0.08, -0.08])
    node('front-ball-joint-boot', n, ball, small_boot(ball, UP, 23, 9.5, 13, 27), out=[0, -0.03, -0.08])
    for k, lug in enumerate(LUGS[:2], 1):
        nut(f'front-ball-joint-nut-{k}', n, arm_at(*lug, -17), -UP, 12, 17, 11, stud=9, out=[0.12, 0, 0])
    screw('front-ball-joint-bolt', n, arm_at(*LUGS[2], -17), -UP, 12, 17, 38, out=[0.12, 0, 0])
    screw(f'{n}-front-bolt', s, front + V(-51.4, 0, 0), FRONT, 16, 22, 122, out=[0.2, 0, 0])
    screw(f'{n}-rear-bolt', s, C(P['armRear'][0], 161, P['armRear'][2]), -UP, 16, 22, 100, out=[0.36, 0, 0])
    nut(f'{n}-rear-nut', s, C(P['armRear'][0], 243, P['armRear'][2]), UP, 16, 22, 15, out=[0.05, 0, 0])


def strut_side(s):
    """It hangs from its bearing: rake, lean, turn, and slide, one node each. Its bolts' `out` count along them."""
    top, at = pt('strutTop'), lambda x, y, z: S @ V(x, y, z)
    mount, bearing = strut_mount()
    node('front-strut-mount', s, top, mount, out=[0, 0.34, 0])
    node('front-strut-bearing', s, top, bearing, out=[0, 0.27, 0])
    for k, a in enumerate((90, 210, 330), 1):
        p = polar(62, a)
        nut(f'front-strut-mount-nut-{k}', s, at(p.x, p.y, 13.5), STRUT, 10, 14, 10, out=[0.4, 0, 0])
    node('front-strut-rake', s, top)
    node('front-strut-lean', 'front-strut-rake', top)
    nut('front-strut-rod-nut', 'front-strut-lean', at(0, 0, 17.2), STRUT, 14, 19, 11, out=[0.44, 0, 0])
    node('front-strut-rod', 'front-strut-lean', top, has(lathe(Geo(), 'chrome', [(10, -330), (11, -328), (11, -9), (7, -8.4), (7, 29), (6, 30.5)], S, 24), 'machined'))
    node('mount-front-strut', 'front-strut-lean', top, aim=STRUT)
    node('front-strut-turn', 'mount-front-strut', top)
    node('front-spring-seat', 'front-strut-turn', top, spring_seat(), out=[0.2, 0, 0])
    node('front-bump-stop', 'front-strut-turn', at(0, 0, -25), bump_stop(), out=[0.06, 0, 0])
    foot = at(0, 0, SEAT)
    node('front-strut', 'front-strut-turn', foot)
    node('look-front-strut', 'front-strut', foot, strut_tube().put(link_ear(), I))
    node('front-spring-pad', 'front-strut', foot, revolve(Geo(), RUBBER, [(44, SEAT - 5.4), (86, SEAT - 5.4), (88, SEAT - 0.2), (44, SEAT - 0.2)], S, 48), out=[0.03, 0, 0])
    ends = 'front-strut-turn', 'front-strut'
    flex('front-spring', s, front_spring(), ends, at(0, 0, SEAT + FRONT_LONG - 10), at(0, 0, SEAT + 7), straight=True, out=[0.32, 0.1, 0])
    flex('front-strut-boot', s, bellows(-190, -26, 28.6, 33, 11, 7, S, thick=1.4, neck=9), ends, at(0, 0, -36), at(0, 0, -182), straight=True, out=[0.55, 0.1, 0])

    hub = on_knuckle(0, 0, 0)
    node('front-knuckle', 'front-strut', hub)
    node('look-front-knuckle', 'front-knuckle', hub, knuckle())
    y = S.to_3x3() @ V(0, 1, 0)
    ahead = -1 if y.x > 0 else 1  # which way along the strut's y is the car's front
    for k, p in enumerate(P['strutBolts'], 1):
        p = S.inverted() @ C(*p)
        middle = at(p.x, CHEEK, p.z)
        far = KN['eye'] / 2 + 5.7
        screw(f'front-knuckle-bolt-{k}', 'front-strut', middle + y * ahead * far, y * ahead, 17, 22, 62, out=[0.12, 0, 0])
        nut(f'front-knuckle-nut-{k}', 'front-strut', middle - y * ahead * far, -y * ahead, 17, 22, 16, out=[0.12, 0, 0])
    for name, ball, (x, inward, z0, z1), (r0, r1, thread, wrench, crown) in (('front-ball-joint', pt('ball'), KN['ball'], (9, 7.4, 14, 22, 6)), ('front-tie-rod', ROD_END, KN['steer'], (7.4, 6.2, 12, 19, 5))):
        low, high = on_knuckle(x, inward, z0), on_knuckle(x, inward, z1)
        way = (high - ball).normalized()
        node(f'{name}-pin', 'front-knuckle', ball, pin(ball, way, r0, r1, (low - ball).length, (high - ball).length, thread, (high - ball).length + 19), out=[-0.05, 0, 0])
        nut(f'{name}-castle-nut', 'front-knuckle', high + way * 0.4, way, thread, wrench, 11, crown=crown, out=[0.05, 0, 0])


def steering_side(s):
    node('steering-rack-end', s, ROD_AT)
    node('look-steering-rack-end', 'steering-rack-end', ROD_AT, rack_end(), out=[0, 0.08, -0.3])
    node('front-tie-rod-swing', 'steering-rack-end', ROD_AT)
    n = 'front-tie-rod'
    node(n, 'front-tie-rod-swing', ROD_AT)
    node(f'look-{n}', n, ROD_AT, tie_rod(), out=[0.04, 0.08, -0.3])
    node(f'{n}-end', n, ROD_END, rod_end(), out=[0.14, 0.08, -0.3])
    node(f'{n}-end-boot', n, ROD_END, small_boot(ROD_END, UP, 16.5, 8, 10, 21), out=[0.14, 0.12, -0.3])
    nut(f'{n}-lock-nut', n, ROD_AT + ROD_WAY * (ROD_OUT - 0.6), -ROD_WAY, 15, 22, 11, flange=24, out=[-0.09, 0.08, 0.3])
    start, r0, r1 = C(HOUSE - 14, RACK_Y, RACK_Z), RACK_BOOT['big'] / 2, RACK_BOOT['small'] / 2
    boot = bellows(0, BOOT_LONG, r0 - 0.4, 21.5, 13, 4.2, upright(start, BOOT_END - start), neck=10, end=r1 - 0.4)
    way = (BOOT_END - start).normalized()
    flex('steering-rack-boot', s, boot, (s, n), start + way * 12, BOOT_END - way * 12, out=[0.02, 0.24, -0.4])
    node('steering-rack-boot-clamp', s, start, band(r0 + 1.3, 8, across(HOUSE - 13)), out=[-0.02, 0.24, -0.4])
    node('steering-rack-boot-clip', n, BOOT_END, band(r1 + 1.3, 6, upright(BOOT_END - ROD_WAY * 8, ROD_WAY)), out=[0.06, 0.24, -0.4])


def stabilizer_side(s):
    axis, low = C(*B), pt('linkLow')
    node('front-stabilizer-bar', s, axis)
    node('look-front-stabilizer-bar', 'front-stabilizer-bar', axis, stabilizer_half(), out=[0, -0.3, 0.1])
    bush, clamp = stabilizer_bush()
    node('front-stabilizer-bushing', s, axis, bush, out=[0, -0.36, 0.1])
    node('front-stabilizer-clamp', s, axis, clamp, out=[0, -0.24, 0.1])
    node('front-stabilizer-link-swing', 'front-stabilizer-bar', low)
    node('front-stabilizer-link', 'front-stabilizer-link-swing', low)
    geo, pins = link()
    node('look-front-stabilizer-link', 'front-stabilizer-link', low, geo, out=[-0.05, 0, 0.24])
    node('front-stabilizer-link-pins', 'front-stabilizer-link', low, pins, out=[-0.05, 0, 0.24])
    nut('front-stabilizer-link-nut-1', 'front-stabilizer-bar', low + V(0, -30, 0), OUT, 12, 17, 10, out=[0.06, 0, 0])
    nut('front-stabilizer-link-nut-2', 'front-strut', pt('linkTop') + V(0, -28.4, 0), OUT, 12, 17, 10, out=[0.06, 0, 0])


def drive_shaft(s, side):
    """Both sides' shafts are drawn on the left: they differ in length, and `side` says which one to show where."""
    n = f'drive-shaft-{side}'
    a, b, way, whole, can, ring, shaft, spider, weight, boots, clamps, (straps, stop, snap) = shaft_parts(side)
    node(f'{n}-inner', s, a, side=side)
    node(f'look-{n}-inner', f'{n}-inner', a, can, out=[-0.05, 0.1, 0.4])
    node(f'{n}-dust-ring', f'{n}-inner', a, ring, out=[-0.12, 0.1, 0.4])
    node(f'{n}-plunge', s, a, side=side)
    node(f'{n}-swing', f'{n}-plunge', a)
    node(f'{n}-tilt', f'{n}-swing', a)
    node(f'mount-{n}', f'{n}-tilt', a, aim=way)
    node(n, f'mount-{n}', a)
    node(f'look-{n}', n, a, shaft, out=[0.06, 0.1, 0.4])
    node(f'{n}-rollers', n, a, spider, out=[0.0, 0.1, 0.4])
    node(f'{n}-damper', n, a, weight, out=[0.06, 0.2, 0.4])
    node(f'{n}-damper-clamps', n, a, straps, out=[0.06, 0.28, 0.4])
    node(f'{n}-inner-stop-ring', f'{n}-inner', a, stop, out=[-0.01, 0.1, 0.4])
    node(f'{n}-snap-ring', f'{n}-inner', a, snap, out=[-0.16, 0.1, 0.4])
    node(f'mount-{n}-outer', 'front-knuckle', b, aim=OUT, side=side)
    node(f'{n}-outer', f'mount-{n}-outer', b)
    node(f'look-{n}-outer', f'{n}-outer', b, outer_bell(b), out=[-0.03, -0.1, 0.36])
    flex(f'{n}-inner-boot', s, boots[0], (f'{n}-inner', n), a + way * 33, a + way * (15 + BOOT_IN[2]), side=side, out=[0.02, 0.1, 0.4])
    flex(f'{n}-outer-boot', s, boots[1], (n, f'{n}-outer'), a + way * (whole - 5 - BOOT_OUT[2]), a + way * (whole - 23), side=side, out=[0.08, 0.1, 0.4])
    for k, (clamp, on) in enumerate(zip(clamps, (f'{n}-inner', n, n, f'{n}-outer')), 1):
        node(f'{n}-clamp-{k}', on, b if k == 4 else a, clamp, out=[-0.03, -0.1, 0.36] if k == 4 else [0.02, 0.1, 0.4])


def rear_side(root):
    s, bush = 'rear-left-side', pt('beamBush')
    node(s, root, (0, 0, 0))
    node('rear-axle-arm', s, bush)
    node('look-rear-axle-arm', 'rear-axle-arm', bush, rear_arm())
    node('rear-axle-middle', s, C(0, RB[1], RB[2]))
    flex('rear-axle-beam', s, cross_beam(), ('rear-axle-middle', 'rear-axle-arm'), C(0, 280, -1180), C(480, 280, -1180), straight=True)
    node('rear-axle-bushing', s, bush, beam_bush(), out=[-0.02, 0, 0.12])
    screw('rear-axle-bolt', s, bush - EYE * 36, -EYE, 14, 19, 96, out=[0.14, 0, 0])
    pad, top = spring_pads()
    flex('rear-spring', s, rear_spring(), ('rear-axle-arm', s), SP @ V(0, 0, 14), SP @ V(0, 0, SPRING_LONG - 18), straight=True, out=[0, 0.12, 0])
    node('rear-spring-lower-pad', 'rear-axle-arm', pt('springLow'), pad, out=[0, 0.05, 0])
    node('rear-spring-upper-pad', s, pt('springHigh'), top, out=[0, 0.2, 0])
    shaft, cover, mount = damper_top()
    node('rear-damper-swing', s, D_HIGH)
    node('rear-damper-lean', 'rear-damper-swing', D_HIGH)
    node('rear-damper-rod', 'rear-damper-lean', D_HIGH, shaft, out=[0, 0.1, -0.12])
    node('rear-damper-cover', 'rear-damper-lean', D_HIGH, cover, out=[0, 0.24, -0.12])
    node('rear-damper-mount', s, D_HIGH, mount, out=[0, 0.34, -0.12])
    nut('rear-damper-nut', s, D @ V(0, 0, 17.2), DAMP, 10, 14, 9, out=[0.42, 0, 0])
    node('mount-rear-damper', 'rear-damper-lean', D_LOW, aim=DAMP)
    node('rear-damper', 'mount-rear-damper', D_LOW)
    node('look-rear-damper', 'rear-damper', D_LOW, damper_tube(), out=[-0.05, 0, -0.12])
    screw('rear-damper-bolt', 'rear-axle-arm', D_LOW + V(0, 29, 0), V(0, 1, 0), 12, 17, 66, out=[0.1, 0, 0])
    nut('rear-damper-lower-nut', 'rear-axle-arm', D_LOW + V(0, -29, 0), OUT, 12, 17, 12, out=[0.1, 0, 0])


# What touches or goes into each other on purpose, by the start of their names: for blender/clash.py.
MEANT = [
    ('front-side-rail', 'look-front-side-rail-bolt'), ('front-crossmember', 'look-front-side-rail-bolt'), ('front-subframe', 'look-front-side-rail-bolt'), ('engine-lower-bar', 'look-engine-lower-bar-bolt'), ('front-crossmember', 'look-engine-lower-bar-bolt'), ('front-subframe', 'look-engine-lower-bar-bolt'),
    ('front-crossmember', 'look-engine-under-cover-bolt'), ('front-crossmember', 'engine-under-cover-clip'), ('front-side-rail', 'engine-under-cover-clip'), ('front-crossmember', 'radiator-cushion'),
    ('look-steering-rack-bolt', 'look-steering-rack-nut'), ('look-rear-axle-arm', 'rear-caliper-bracket'),
    # Threads, pins, and presses.
    ('front-subframe', 'look-subframe'), ('front-subframe', 'look-steering-rack-'), ('front-subframe', 'look-front-lower-arm-'), ('steering-rack-housing', 'look-steering-rack-bolt'), ('front-subframe', 'front-stabilizer-clamp'),
    ('look-steering-rack', 'look-steering-rack-end'), ('look-steering-rack', 'look-steering-pinion'), ('look-steering-rack', 'steering-rack-housing'), ('look-steering-pinion', 'steering-'), ('steering-lower-shaft', 'look-'),
    ('look-steering-wheel', 'steering-column-shaft'), ('steering-column', 'steering-column'), ('look-intermediate-shaft', 'steering-'), ('look-rear-damper', 'rear-damper-rod'), ('rear-damper-', 'rear-damper-'), ('look-rear-damper', 'look-rear-damper'), ('look-rear-damper-nut', 'rear-damper'),
    ('front-stabilizer-link', 'look-front-stabilizer-link'), ('look-front-stabilizer-bar', 'look-front-stabilizer-link-nut'), ('front-stabilizer-bushing', 'front-stabilizer-clamp'), ('look-front-stabilizer-bar', 'front-stabilizer-'), ('look-front-strut', 'front-stabilizer-link-pins'), ('look-front-strut', 'look-front-stabilizer-link-nut'),
    ('look-front-knuckle', 'look-front-hub-body-bolt'), ('look-front-knuckle', 'look-front-bracket-bolt'), ('look-front-knuckle', 'front-hub-body'), ('look-front-knuckle', 'look-front-strut'), ('look-front-knuckle', 'look-front-knuckle-'), ('look-front-strut', 'look-front-knuckle-'),
    ('look-front-lower-arm', 'front-'), ('look-front-lower-arm', 'look-front-ball-joint'), ('front-lower-arm-', 'look-front-lower-arm-'), ('look-rear-axle-arm', 'look-rear-hub-bearing-bolt'), ('look-rear-axle-arm', 'look-rear-bracket-bolt'), ('look-rear-axle-arm', 'rear-hub-body'), ('look-rear-axle-arm', 'rear-axle-'), ('look-rear-axle-arm', 'look-rear-damper-'), ('rear-axle-bushing', 'look-rear-axle-bolt'),
    ('look-rear-axle-arm', 'rear-spring-lower-pad'), ('rear-spring', 'rear-spring-'), ('front-spring', 'front-spring-'), ('front-strut-', 'front-'), ('front-strut-', 'look-front-strut'), ('front-bump-stop', 'front-'),
    # Ball joints and boots.
    ('front-ball-joint', 'front-ball-joint'), ('front-ball-joint', 'look-front-ball-joint'), ('front-tie-rod-', 'front-tie-rod-'), ('look-front-tie-rod', 'look-steering-rack'), ('front-tie-rod-', 'look-front-tie-rod'), ('look-front-knuckle', 'front-ball-joint-pin'), ('look-front-knuckle', 'front-tie-rod-pin'), ('look-front-knuckle', 'look-front-ball-joint-castle-nut'), ('look-front-knuckle', 'look-front-tie-rod-castle-nut'),
    ('steering-rack-boot', 'steering-rack-'), ('steering-rack-boot', 'look-front-tie-rod'), ('steering-rack-boot', 'look-steering-rack-end'),
    *((f'drive-shaft-{side}', f'{look}drive-shaft-{side}') for side in ('left', 'right') for look in ('', 'look-')), ('look-drive-shaft-left', 'look-drive-shaft-left'), ('look-drive-shaft-right', 'look-drive-shaft-right'),
    ('look-drive-shaft-left-outer', 'look-front-hub'), ('look-drive-shaft-right-outer', 'look-front-hub'), ('look-drive-shaft-left-outer', 'look-drive-shaft-nut'), ('look-drive-shaft-right-outer', 'look-drive-shaft-nut')
]

STEER, BUMP, DROOP = 595.8, 11.55, -9.08
CYCLES = {
    'lock to lock, at three heights': [{'steering-wheel-turn': STEER * k / 6, 'front-lower-arm-swing': arm} for arm in (DROOP, 0, BUMP) for k in range(-6, 7)],
    'the front wheel over its whole way': [{'front-lower-arm-swing': DROOP + (BUMP - DROOP) * k / 8} for k in range(9)],
    'the rear wheel over its whole way': [{'rear-axle-arm-swing': -9.32 + (11.58 + 9.32) * k / 8} for k in range(9)],
    'one turn of the drive shafts, steered left': [{'side-gear-left-turn': 20 * k, 'side-gear-right-turn': 20 * k, 'steering-wheel-turn': STEER} for k in range(18)]
}


def build():
    begin((0, 0, 0))
    root, s = 'steering-and-suspension', 'front-left-side'
    node(root, None, (0, 0, 0))
    front_center(root)
    node(s, root, (0, 0, 0))
    for part in (subframe_side, arm_side, strut_side, steering_side, stabilizer_side):
        part(s)
    for side in ('left', 'right'):
        drive_shaft(s, side)
    rear_side(root)


if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'steering-and-suspension.glb'))
