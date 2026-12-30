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

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
from kit import Geo, begin, box, cast, circle, fastener, fillet, finish, flex, frame, lathe, node, revolve, size, slab, tube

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


def coil(wire, turns, z0, z1, radius, place, flat=0.75, step=20, start=0.0, n=10):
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
    return Geo().add(verts, faces, BLACK, sharp=85)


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
    return geo.put(box(Geo(), ZINC, r - 0.5, r + 5, -5, 5, z + 0.5, z + wide - 0.5, 1.2), place)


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


def subframe():
    """Two pressed halves welded into a box, as four shops' photos and NHTSA's from below show it. Its holes are fitted, its beads are by eye."""
    x, z = P['armRear'][0], P['armRear'][2]
    half = [(0, z + 196), (118, z + 202), (205, z + 178), (258, z + 128), (268, z + 45), (300, z - 60), (292, z - 118), (240, z - 95), (150, z - 45), (0, z - 18)]
    shapes = [plate(half + [(-a, b) for a, b in reversed(half) if a], 174, 232)]
    px, _, pz = P['armFront']
    cuts = [rod(C(a, 120, z + b), C(a, 320, z + b), r) for a, b, r in ((42, 184, 13), (117, 184, 13), (42, 55, 14), (137, 50, 14))]
    # The stabilizer bar runs through it, in a channel that is open below.
    cuts.append(bar(C(-500, 168, B[2]), C(500, 168, B[2]), 104, 76, mat=BLACK))
    for s in (1, -1):
        c = lambda a, y, b: C(s * a, y, b)
        # The post at the front mount, on a swept arm.
        fx, fy, fz = P_FRONT
        shapes += chain([(c(262, 206, z + 170), 48, 46), (c(296, 250, z + 206), 46, 56), (c(385, 310, z + 210), 48, 52), (c(fx - 8, 336, fz), 48, 44)], BLACK)
        shapes.append(rod(c(fx, 300, fz), c(fx, fy, fz), 21, mat=BLACK))
        # The rear lobe: two plates that hold the arm's rear bushing between them, joined behind and inward.
        lobe = [(255, z + 92), (330, z + 78), (x + 38, z + 40), (x + 46, z - 5), (x + 34, z - 60), (P_REAR[0] + 40, z - 128), (P_REAR[0] - 20, z - 132), (268, z - 100)]
        lobe = [(s * a, b) for a, b in lobe]
        shapes += [plate(lobe, 234, 243), plate(lobe, 161, 170), bar(c(300, 202, z - 74), c(x + 20, 202, z - 80), 74, 24, mat=BLACK), bar(c(272, 202, z + 80), c(278, 202, z - 90), 74, 30, mat=BLACK)]
        shapes.append(rod(c(P_REAR[0], 165, P_REAR[2]), c(P_REAR[0], P_REAR[1] + 32, P_REAR[2]), 19, mat=BLACK))
        # The front corner: a box around the arm's front bushing, open to the wheel, and the shelf for the side rail's bolts.
        shapes += [bar(c(268, 203, z + 120), c(296, 205, pz + 40), 68, 60, 80, 24, mat=BLACK)]
        shapes += [bar(c(286, 205, pz + 45), c(px + 40, 205, pz + 45), 80, 12, mat=BLACK), bar(c(286, 205, pz - 45), c(px + 26, 205, pz - 45), 80, 12, mat=BLACK), bar(c(290, 205, pz + 50), c(288, 205, pz - 50), 80, 12, mat=BLACK)]
        rx, rz = P_RAIL[0], P_RAIL[2]
        shapes.append(plate([(s * a, b) for a, b in ((285, pz + 42), (px + 42, pz + 42), (rx + 40, rz - 6), (rx + 38, rz + 22), (rx - 42, rz + 24), (300, pz + 66))], 165, 176))
        cuts += [rod(c(fx, 280, fz), c(fx, 420, fz), 8.5), rod(c(P_REAR[0], 120, P_REAR[2]), c(P_REAR[0], 300, P_REAR[2]), 8), rod(c(x, 120, z), c(x, 300, z), 8.6)]
        cuts += [rod(c(px, 202, pz - 90), c(px, 202, pz + 90), 8.6), rod(c(P_RACK[0], 120, P_RACK[2]), c(P_RACK[0], 300, P_RACK[2]), 7.6), rod(c(160, 100, z + 140), c(160, 300, z + 140), 9)]
        cuts += [rod(c(rx + a, 120, rz + b), c(rx + a, 220, rz + b), 6.6) for a, b in ((17, 0), (-17, 2))]
    # The tab for the front mount's rod.
    shapes.append(plate([(80, z + 190), (132, z + 190), (126, z + 312), (86, z + 312)], 172, 180))
    return cast(Geo(), BLACK, shapes, 42000, cuts, voxel=2.4, soften=3)


BRACE = [(290, 1268), (238, 1268), (225, 1128)]


def brace():
    """The plate below that carries the stabilizer bar's bushing: 52255 and 52256."""
    outline = [(333, 1286), (296, 1126), (268, 1106), (226, 1112), (176, 1146), (214, 1282)]
    geo = plate(outline, 154, 158, BLACK, [*(circle(*p, 6.8, 14) for p in BRACE), circle(P_RACK[0], P_RACK[2], 15, 18)], 0.8)
    for (a, b), (c, d) in (((331, 1284), (295, 1128)), ((216, 1280), (178, 1146))):
        geo.put(bar(C(a, 150, b), C(c, 150, d), 14, 4, mat=BLACK), I)
    return geo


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
    """A box of two pressed sheets, 30 mm high, with a collar in its oval hole."""
    outline = fillet([(A[0] + out, A[2] - rear) for rear, out in ARM_EDGE], 7, 3)
    oval = [(A[0] + 131 + 25 * math.cos(math.radians(d)), A[2] - 50 + 31 * math.sin(math.radians(d))) for d in range(0, 360, 15)]
    holes = [circle(P['armRear'][0], P['armRear'][2], 39.5, 36), oval, *(circle(A[0] + out, A[2] - rear, r, 16) for rear, out, r in ARM_HOLES)]
    y = A[1]
    geo = plate(outline, y - 17, y + 13, BLACK, holes, 3)
    long, r = F_BUSH[0] - 8, F_BUSH[1] / 2
    revolve(geo, BLACK, [(r, -long / 2), (r + 4, -long / 2), (r + 4, long / 2), (r, long / 2)], upright(pt('armFront'), FRONT), 32)
    r = R_BUSH[1] / 2
    return revolve(geo, BLACK, [(r, -24), (r + 4, -24), (r + 4, 22), (r, 22)], Matrix.Translation(pt('armRear')), 40)


def arm_bushings():
    """Rubber that turns with the arm outside, and stands still inside. Drawn as one: it gives way by itself."""
    long, r = F_BUSH[0] / 2, F_BUSH[1] / 2
    place = upright(pt('armFront'), FRONT)
    one = revolve(Geo(), RUBBER, [(12.5, -long + 2), (r, -long + 4), (r, long - 4), (12.5, long - 2)], place, 32)
    revolve(one, STEEL, [(8.15, -long), (12.5, -long), (12.5, long), (8.15, long)], place, 24)
    high, r = R_BUSH[0] / 2, R_BUSH[1] / 2
    place = Matrix.Translation(pt('armRear'))
    two = revolve(Geo(), RUBBER, [(13, -25), (22, -21), (r - 2, -16), (r - 2, 16), (22, 20), (13, 25)], place, 36)
    revolve(two, STEEL, [(8.15, -high), (13, -high), (13, high), (8.15, high)], place, 24)
    revolve(two, BLACK, [(r - 2, -22), (r, -22), (r, 22), (r - 2, 22)], place, 40)
    return one, two


def ball_joint():
    """The forged plate on the arm, with the cup for the ball. Its three holes are fitted, the rest is from four photos."""
    b, y = pt('ball'), A[1] + 13
    shapes = [rod(b + V(0, 0, -21), b + V(0, 0, 15), 24, 26)]
    for rear, out in LUGS:
        p = arm_at(rear, out)
        p.z = y
        shapes += [rod(p, p + V(0, 0, 10), 15), bar(p + V(0, 0, 5), V(b.x, b.y + 22, y + 2), 10, 24, 8, 34)]
    geo = cast(Geo(), IRON, shapes, 5000, [rod(arm_at(r, o, -40), arm_at(r, o, 60), 6.05) for r, o in LUGS], voxel=1.1, soften=4)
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


def strut_tube():
    """Tube, spring seat, and the two cheeks around the knuckle. Lengths beside a ruler: +- 5 mm."""
    r = TUBE / 2
    bolts = [S.inverted() @ C(*p) for p in P['strutBolts']]
    top, low = sorted(bolts, key=lambda p: -p.z)
    geo = revolve(Geo(), BLACK, [(12, -204), (r - 1, -204), (r, -206), (r, low.z - 38), (0, low.z - 38), (0, low.z - 34), (12, low.z - 34)], S, 40)
    seat = [(r, SEAT - 40), (r + 8, SEAT - 26), (40, SEAT - 16), (56, SEAT - 11), (88, SEAT - 9), (95, SEAT - 3), (96, SEAT + 6), (93.5, SEAT + 6), (92.5, SEAT - 1), (86, SEAT - 6), (56, SEAT - 8), (42, SEAT - 13), (r + 11, SEAT - 22), (r + 2.4, SEAT - 40)]
    revolve(geo, BLACK, seat, S, 56)
    outline = [(-8, top.z + 34), (18, top.z + 32), (top.x - 6, top.z + 21), (top.x + 12, top.z + 20), (top.x + 21, top.z + 6), (top.x + 20, top.z - 12), (top.x + 9, (top.z + low.z) / 2), (low.x + 20, low.z + 12), (low.x + 21, low.z - 6), (low.x + 10, low.z - 20), (18, low.z - 30), (-8, low.z - 30)]
    holes = [circle(p.x, p.z, 8.6, 20) for p in (top, low)] + [circle(top.x - 24, (top.z + low.z) / 2, 5, 12)]
    for y in (CHEEK - KN['eye'] / 2 - 5.6, CHEEK + KN['eye'] / 2 + 0.6):
        # Its outline lies in the strut's x and z, and it's 5 mm thick along y.
        slab(geo, BLACK, [V(a, b) for a, b in outline], 5, S @ Matrix(((1, 0, 0, 0), (0, 0, -1, y + 5), (0, 1, 0, 0), (0, 0, 0, 1))), holes, 0.8)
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
    geo = slab(Geo(), BLACK, outline, 3.5, S @ T(0, 0, 8), [circle(0, 0, 30, 36)], 0.6)
    revolve(geo, BLACK, [(30, 5), (49, 5), (45, -7), (48, -7), (52, 4), (52, 10), (41, 11), (41, 13), (32, 16), (30, 16)], S, 48)
    revolve(geo, RUBBER, [(11, -6), (29, -5), (30, 5), (30, 14), (11, 16)], S, 40)
    revolve(geo, STEEL, [(7.2, -8), (11, -8), (11, 17), (7.2, 17)], S, 24)
    for a in (90, 210, 330):
        p = polar(62, a)
        lathe(geo, ZINC, [(8, 5), (8, 8.2), (5, 8.2), (5, 25), (4, 26.5)], S @ T(p.x, p.y, 0), 14)
    b = BEARING
    bearing = revolve(Geo(), 'plastic-black', [(b['inner'] / 2 + 2, -7.4), (50, -7.4), (b['outer'] / 2, -10), (b['outer'] / 2, -17), (46, -7.4 - b['high']), (b['inner'] / 2 + 2, -7.4 - b['high'])], S, 48)
    return geo, bearing


def spring_seat():
    """The upper seat, which holds the dust boot: it turns with the spring."""
    geo = revolve(Geo(), BLACK, [(14, -21.6), (46, -21.6), (62, -23), (66, -26), (66, -29), (63, -27), (46, -24.5), (36, -24.5), (36, -36), (33.6, -36), (33.6, -24), (14, -24)], S, 48)
    return revolve(geo, RUBBER, [(40, -24.8), (62, -27.4), (66, -29.4), (64, -30), (42, -27)], S, 48)


def bump_stop():
    r, high = STOP[0] / 2, STOP[1]
    rings = [(r - 3, -25)]
    for k in range(4):
        z = -28 - k * high / 4.4
        rings += [(r - k * 2.5, z), (r - k * 2.5, z - 12), (r - 5 - k * 2.5, z - 15.5)]
    return revolve(Geo(), 'foam', [*rings, (r - 13, -25 - high), (11.8, -25 - high), (11.8, -25)], S, 32)


def front_spring():
    """How many turns, and how its ends narrow, is from three photos."""
    r = (F_SPRING['outer'] - F_SPRING['wire']) / 2
    radius = lambda t: r - 24 * max(0, (t - 0.78) / 0.22) ** 1.5 - 10 * max(0, (0.12 - t) / 0.12) ** 1.5
    return coil(F_SPRING['wire'], 4.4, SEAT, SEAT + FRONT_LONG - 3.5, radius, S, start=200)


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
    # The stop beside the bushing.
    return revolve(geo, ALU, [(BAR / 2, 0), (BAR / 2 + 4.5, 0), (BAR / 2 + 4.5, 9), (BAR / 2, 9)], upright(C(B[0] + 32, B[1], B[2]), OUT), 24)


def stabilizer_bush():
    """52 x 60 mm by three makers, below a clamp."""
    b = C(*B)
    bow = lambda r, turns: [polar(r, a) + V(0, 5) for a in turns]
    outline = [V(-30, -24), V(30, -24), V(30, -14), *bow(21, range(-10, 191, 20)), V(-30, -14)]
    geo = slab(Geo(), RUBBER, outline, 52, frame(b + V(0, 26, 0), -FRONT, UP) @ T(0, 0, 0), [circle(0, 0, BAR / 2, 24)], 1)
    clip = [V(-46, -26), V(-46, -23), V(-24, -23), *bow(24, range(190, -11, -20)), V(24, -23), V(46, -23), V(46, -26), V(21.6, -26), *bow(21.4, range(-10, 191, 20)), V(-21.6, -26)]
    return geo, slab(Geo(), BLACK, clip, 34, frame(b + V(0, 17, 0), -FRONT, UP), (), 0.3)


def link():
    """360 mm between its joints, by eight makers."""
    ends = pt('linkLow'), pt('linkTop')
    geo, pins = rod(*ends, LINK_ROD / 2, n=16, mat=ALU), Geo()
    for p in ends:
        revolve(geo, ALU, [(0, -11), (13, -11), (15, -8), (15, 7), (0, 7)], upright(p, OUT), 24)
        lathe(pins, ZINC, [(6, 5), (6, 17), (11, 17), (11, 20), (6, 20), (6, 47), (5, 48)], upright(p, OUT), 16)
        pins.put(small_boot(p, OUT, 14, 7, 6, 17), I)
    return geo, pins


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
    return cast(Geo(), ALU, shapes, 24000, cuts, voxel=1.5, soften=4)


def rack():
    """The toothed bar. Its teeth are only drawn around the pinion, 7 mm apart, by eye."""
    half = P['rackEnd'][0] - 12
    geo = lathe(Geo(), STEEL, [(13, -half), (14, -half + 1), (14, half - 1), (13, half)], across(0), 28)
    for k in range(-14, 15):
        geo.put(box(Geo(), STEEL, -1.7, 1.7, -8, 8, 9, 13.9, 0.4), frame(C(P['pinion'][0] + 7 * k, RACK_Y, RACK_Z), OUT, UP))
    return geo


def pinion():
    place = upright(PINION, PIN_UP)
    geo = lathe(Geo(), STEEL, [(7, -27), (8, -26), (8, -18), (8, 24), (10, 26), (10, 70), (8.5, 71), (8.5, 96), (7.5, 98)], place, 24)
    for k in range(8):
        geo.put(box(Geo(), STEEL, 7, 10.4, -1.6, 1.6, -16, 16, 0.6), place @ spin(45 * k))
    return geo


def tie_rod():
    return lathe(Geo(), STEEL, [(7, -17), (14, -14), (17.5, -6), (17.5, 4), (13, 13), (8, 17), (7.5, 24), (7.5, ROD_OUT - 60), (9.5, ROD_OUT - 56), (9.5, ROD_OUT - 26), (7.5, ROD_OUT - 24), (7.5, ROD_OUT + 32), (6.5, ROD_OUT + 33)], upright(ROD_AT, ROD_WAY), 24)


def rack_end():
    """The rack's end holds the tie rod's inner ball."""
    return revolve(Geo(), STEEL, [(0, -24), (16, -24), (20, -20), (20, 8), (17.8, 8), (17.8, -14), (0, -18)], across(P['rackEnd'][0]), 28)


def rod_end():
    """The forged outer end: M15 x 1.5 inside, bent around the wheel. 205 mm long by its maker's box."""
    long = (ROD_END - ROD_AT).length
    start, bend = ROD_AT + ROD_WAY * ROD_OUT, V(14, 0, -4)
    line = [start, start + ROD_WAY * 44, ROD_AT + ROD_WAY * (long - 90) + bend, ROD_AT + ROD_WAY * (long - 45) + bend * 0.7, ROD_END + V(0, 6, -3)]
    shapes = [tube(Geo(), BLACK, line, 11.5, 8, 14), rod(ROD_END + V(0, 0, -17), ROD_END + V(0, 0, 11), 17, 18)]
    return cast(Geo(), BLACK, shapes, 5000, [rod(start - ROD_WAY * 5, start + ROD_WAY * 38, 7.6)], voxel=1.1, soften=3)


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
    return geo.put(box(Geo(), STEEL, 6, 24, -9, 9, 78, 98, 3), place)


def intermediate_shaft():
    """45260: two universal joints on a shaft that can slide together. Its length follows from where its ends are, which is a guess."""
    long = (HIGH - LOW).length
    geo = revolve(Geo(), STEEL, [(8, 40), (17, 40), (17, long * 0.58), (18.5, long * 0.58), (18.5, long * 0.63), (11, long * 0.63), (11, long - 40), (8, long - 40)], upright(LOW, MIDDLE), 24)
    for at, away, other in ((LOW, MIDDLE, PIN_UP), (HIGH, -MIDDLE, COL)):
        ways = pin_ways(other, away)
        geo.put(yoke(at, away, ways[1]), I)
        for way in ways:
            geo.put(rod(at - way * 20.5, at + way * 20.5, 5.4, n=14, mat=STEEL), I)
    return geo


def column_shaft():
    """What turns with the wheel: the upper joint's yoke, and the shaft with its splines."""
    geo = yoke(HIGH, COL, pin_ways(COL, MIDDLE)[0])
    return lathe(geo, STEEL, [(9, 44), (11, 45), (11, COL_LONG - 62), (9, COL_LONG - 58), (8.5, COL_LONG - 26), (6, COL_LONG - 24), (6, COL_LONG - 4), (5, COL_LONG - 3)], upright(HIGH, COL), 24)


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
        slab(geo, 'steel-galvanized', fillet([(-30, -30), (30, -30), (34, 46), (-34, 46)], 6, 3), 3, frame(at(s * 34 + 1.5, 0, z), axes @ V(0, 0, 1), axes @ V(0, 1, 0)), [circle(0, 0, 5.2, 12)], 0.5)
    return geo


def column_motor():
    """The assist motor below the gearbox. By photos."""
    place = upright(in_column(58, -20, 62), CP.to_3x3() @ V(0, -1, 0), COL)
    geo = revolve(Geo(), ALU, [(0, 0), (47, 0), (47, 12), (42, 14), (0, 14)], place, 40)
    revolve(geo, STEEL, [(0, 14), (42, 14), (42, 74), (39, 79), (16, 79), (15, 84), (0, 84)], place, 40)
    for a in (40, 220):
        p = polar(48, a)
        geo.put(rod(place @ V(p.x, p.y, 0), place @ V(p.x, p.y, 14), 9, mat=ALU), I)
    return geo.put(box(Geo(), 'plastic-black', 36, 62, -17, 17, 20, 48, 3), place)


def column_lever():
    z, at = COL_LONG - 230, in_column
    geo = tube(Geo(), BLACK, [at(-42, 0, z), at(-56, -8, z + 8), at(-60, -40, z + 40), at(-58, -64, z + 74)], 5, 8, 8)
    geo.put(rod(at(-46, 0, z), at(46, 0, z), 5, mat=ZINC), I)
    return geo.put(box(Geo(), 'plastic-black', -16, 16, -6, 6, -14, 14, 4), CP @ T(-58, -70, z + 82))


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
    ring = revolve(Geo(), BLACK, [(can - 8, -41.6), (can - 1, -41.6), (can + 1, -39.6), (can + 1, -36.4), (can + 0.2, -36.4), (can - 1, -40), (can - 8, -40)], inner, 40)
    start, end = 118 if side == 'left' else 130, whole - 116
    body = [(12.5, start), (13, start + 6), (12, end - 60), (12.5, end)] if side == 'left' else [(12.5, start), (21, start + 20), (21, end - 24), (12.5, end)]
    shaft = lathe(Geo(), BLACK, [(11, -14), (12, -12), (12, start - 6), *body, (12.5, whole - 14), (11, whole - 12)], line, 28)
    spider = revolve(Geo(), STEEL, [(12, -14), (17, -14), (17, 14), (12, 14)], line, 24)
    for k in range(3):
        spider.put(revolve(Geo(), STEEL, [(0, 14), (8, 14), (8, 20), (16, 20), (16, 32), (13, 35), (0, 35)], line @ spin(120 * k) @ frame((0, 0, 0), (0, 1, 0), (0, 0, 1)), 20), I)
    mid, r = (start + (end - start) * 0.62, 12.6) if side == 'left' else (278, 21)
    at = line @ T(0, 0, mid)
    weight = revolve(Geo(), RUBBER, [(r, -36), (r + 4, -36), (r + 4, -26), (max(25, r + 6), -24), (max(27, r + 9), -20), (max(27, r + 9), 20), (max(25, r + 6), 24), (r + 4, 26), (r + 4, 36), (r, 36)], at, 32)
    for z in (-34, 28):
        weight.put(band(r + 4, 6, at, z), I)
    boots = bellows(24, 24 + BOOT_IN[2], can + 0.6, BOOT_IN[0] / 2, 6, 6, line, neck=9), bellows(whole - 14 - BOOT_OUT[2], whole - 14, BOOT_OUT[0] / 2, BELL / 2 + 0.6, 6, 6, line, neck=9)
    clamps = band(can + 2.3, 7, line, 25), band(BOOT_IN[0] / 2 + 1.7, 7, line, 16 + BOOT_IN[2]), band(BOOT_OUT[0] / 2 + 1.7, 7, line, whole - 13 - BOOT_OUT[2]), band(BELL / 2 + 2.3, 7, line, whole - 22)
    return a, b, way, whole, geo, ring, shaft, spider, weight, boots, clamps


def outer_bell(b):
    """The outer joint: 85 mm across, with 26 teeth on its stub, by its maker."""
    place, r = upright(b, OUT), BELL / 2
    geo = revolve(Geo(), STEEL, [(r - 6, -24), (r, -24), (r, 22), (r - 4, 28), (32, 34), (32, 46), (13.9, 48.6), (13.9, 74), (0, 74), (0, 30), (24, 26), (r - 6, 12)], place, 48)
    revolve(geo, BLACK, [(32, 36), (44, 36), (44.4, 42), (42, 42), (42, 38.5), (32, 38.5)], place, 40)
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
    shapes += chain([(c(574, 306, -1022), 60, 58), (c(556, 285, -1090), 74, 66), (c(556, 280, -1180), 88, 84), (c(590, 292, -1245), 84, 80), (c(662, 316, -1325), 84, 72), (c(708, 326, -1390), 96, 60)], BLACK)
    shapes += [rod(beside(690, 0, 0), beside(HUB_REAR, 0, 0), 52, n=36, mat=BLACK), bar(c(556, 278, -1180), c(470, 277, -1180), 74, 92, mat=BLACK)]
    shapes.append(slab(Geo(), BLACK, fillet([(-62, -60), (62, -60), (64, 62), (-60, 64)], 18, 4), 9, frame(beside(HUB_REAR - 9, 0, 0), V(1, 0, 0), UP) @ Matrix.Rotation(0, 4, 'Z'), (), 1))
    ears = [polar(84, 25) + V(-t * math.sin(math.radians(25)), t * math.cos(math.radians(25))) for t in (56, -56)]
    for p in ears:
        side = V(-p.y, 0, p.x)
        shapes += [rod(beside(714.6, *p), beside(727, *p), 15, mat=BLACK), bar(beside(720.5, *p), beside(712, *(p * 0.55)), 32, 11, 60, 24, side, BLACK)]
    # The spring's pan, and the webs that carry it.
    sx, sy, sz = P['springLow']
    pan = [(26, -9), (66, -9), (74, -4), (75, 30), (70, 30), (69, -2), (64, -4), (26, -4)]
    shapes += [revolve(Geo(), BLACK, pan, Matrix.Translation(c(sx, sy, sz)), 48), bar(c(sx + 62, sy + 12, sz + 4), c(690, 292, -1378), 100, 26, 80, 50, (1, 0, 0), BLACK), bar(c(sx + 20, sy + 12, sz + 66), c(560, 262, -1200), 70, 20, 60, 40, (0, 1, 0), BLACK)]
    # The damper's fork.
    dx, dy, dz = P['damperLow']
    shapes += [bar(c(dx + s * 25, dy - 14, dz - 6), c(dx + s * 28, dy + 58, dz + 62), 40, 6, 74, 6, (1, 0, 0), BLACK) for s in (1, -1)]
    shapes.append(bar(c(dx - 20, dy + 40, dz + 66), c(dx + 60, dy + 60, dz + 66), 50, 14, mat=BLACK))
    cuts = [rod(eye - EYE * 60, eye + EYE * 60, 39.6, n=36), rod(beside(680, 0, 0), beside(800, 0, 0), 38.5, n=36), rod(c(sx, sy - 30, sz), c(sx, sy + 30, sz), 25.5, n=28)]
    cuts += [rod(beside(700, *p), beside(760, *p), 5.7) for p in ears] + [rod(beside(HUB_REAR - 20, *polar(54, 45 + 90 * k)), beside(HUB_REAR + 10, *polar(54, 45 + 90 * k)), 6.4) for k in range(4)]
    cuts += [rod(c(dx - 60, dy, dz), c(dx + 60, dy, dz), 6.4), *(rod(D_LOW, D_LOW + Matrix.Rotation(math.radians(a), 3, 'Y') @ DAMP * 170, 30) for a in (-9, 0, 9)), bar(c(dx - 21.6, dy, dz), c(dx + 21.6, dy, dz), 74, 74, mat=BLACK), rod(c(sx, sy + 3, sz), c(sx, sy + 260, sz + 6), 68, n=36)]
    return cast(Geo(), BLACK, shapes, 34000, cuts, voxel=2, soften=3)


def cross_beam():
    """The half of the beam between the arms: an upside-down U, 82 mm wide as seen from below, that twists."""
    out = [(-41, -70), (-41, -8), (-34, 6), (-20, 12), (20, 12), (34, 6), (41, -8), (41, -70)]
    inner = [(37, -70), (37, -9), (31, 2), (19, 8), (-19, 8), (-31, 2), (-37, -9), (-37, -70)]
    # It flares into the arm.
    rows = [[C(x, 312 + b, -1180 - a * (1 + 0.12 * max(0, (x - 380) / 110))) for a, b in out + inner] for x in (0, *range(20, 500, 24))]
    n, m = 16, len(rows)
    faces = [(i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n) for i in range(m - 1) for k in range(n)]
    faces += [(i * n + k, i * n + k + 1, i * n + n - 2 - k, i * n + n - 1 - k)[::1 if i else -1] for i in (0, m - 1) for k in range(7)]
    return Geo().add([p for row in rows for p in row], faces, BLACK, sharp=30)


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
    return coil(R_SPRING['wire'], R_SPRING['turns'], 8, SPRING_LONG - 12, radius, SP, start=30)


def spring_pads():
    """Rubber below and above: 88 mm across, by their makers' boxes."""
    top = SPRING_LONG
    return revolve(Geo(), RUBBER, [(27, -3.4), (44, -3.4), (44, 8), (27, 8)], SP, 36), revolve(Geo(), RUBBER, [(26.5, top), (45, top), (45, top - 12), (35, top - 12), (34, top - 24), (26.5, top - 24)], SP, 36)


D_LOW, D_HIGH = pt('damperLow'), pt('damperHigh')
DAMP = (D_HIGH - D_LOW).normalized()
D = upright(D_HIGH, DAMP, OUT)


def damper_tube():
    r, low = 22.5, -(D_HIGH - D_LOW).length + 19
    geo = revolve(Geo(), BLACK, [(0, low), (r - 3, low), (r, low + 3), (r, -168), (r - 2, -165), (7, -165), (7, -160), (0, -160)], D, 32)
    eye = upright(D_LOW, OUT)
    revolve(geo, BLACK, [(15, -20), (20, -20), (20, 20), (15, 20)], eye, 32)
    revolve(geo, RUBBER, [(9, -19), (15, -19), (15, 19), (9, 19)], eye, 28)
    return revolve(geo, STEEL, [(6.2, -21.4), (9, -21.4), (9, 21.4), (6.2, 21.4)], eye, 24)


def damper_top():
    """Its rod, the long cover with the bump stop in it, and the rubber mount below the body."""
    shaft = lathe(Geo(), 'chrome', [(5.5, -300), (6.25, -299), (6.25, -14), (5, -13), (5, 32), (4, 33)], D, 18)
    cover = revolve(Geo(), RUBBER, [(8, -8), (24, -8), (27, -12), (27, -18), (23, -22), (27, -26), (27, -34), (25, -38), (29, -42), (29, -238), (26.5, -238), (26.5, -46), (22, -40), (8, -36)], D, 36)
    mount = revolve(Geo(), RUBBER, [(6.4, -7), (26, -7), (28, -3), (28, 3), (17, 6), (14, 14), (6.4, 14)], D, 32)
    return shaft, cover, revolve(mount, ZINC, [(6.4, 14), (19, 14), (19, 17), (6.4, 17)], D, 28)


# ---------------------------------------------------------------- Put it together


def front_center(root):
    top, middle = 'front-axle-center', C(0, RACK_Y, RACK_Z)
    node(top, root, (0, 0, 0))
    node('front-subframe', top, C(0, 200, P['armRear'][2]), subframe(), out=[0, -0.42, -0.1])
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
    node('front-strut-rod', 'front-strut-lean', top, lathe(Geo(), 'chrome', [(10, -330), (11, -328), (11, -9), (7, -8.4), (7, 29), (6, 30.5)], S, 24))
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
    boot = bellows(0, BOOT_LONG, r0 - 0.4, 18, 13, 4.2, upright(start, BOOT_END - start), neck=10, end=r1 - 0.4)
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
    a, b, way, whole, can, ring, shaft, spider, weight, boots, clamps = shaft_parts(side)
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
