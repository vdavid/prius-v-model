"""
What the engine and the transaxle hang on: a mount on each side that carries them, and one in front and one behind that keep them from rocking.
Each is rubber in a steel frame, with a bracket on the engine's side.

    blender/make.sh engine-mounts

In the car's millimeters: x to its left, y up from the ground, z to the front. Where each stands is in frame/points.json. Bolts turn.
See CLAUDE.md beside this for what is measured and what isn't.
"""
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
import bay  # noqa: E402
from bay import pillow, bolts, drum, part, toward  # noqa: E402
from engine import in_car as on_engine  # noqa: E402
from kit import Geo, begin, box, carve, cast, circle, fillet, finish, loft, node, revolve, size, slab  # noqa: E402

BLACK, IRON, ALU, RUB, BARE, ZINC = 'paint-black', 'iron-cast', 'aluminum-cast', 'rubber', 'steel-bare', 'steel-zinc-plated'

FRONT = size(Vector((85, 281, 1829)), 'measured', 'its bushing: across and along by the frame\'s point, ± 35 and 40. The height is its own size on the front member')
REAR = size(Vector((85, 352, 1226)), 'measured', 'its bushing: across by the frame\'s point, ± 16. It has to clear the steering rack below, so the height is a guess')
RIGHT = size(Vector((-416, 755, 1632)), 'measured', 'its stud, whose top ends at 783, in two photos of this very car with known cameras, ± 6')
LEFT = size(Vector((356, 626, 1545)), 'guessed', 'over the transaxle, below the inverter: the only free room there. No photo shows it in place')
FRONT_SIZE = size({'wide': 70, 'hole': 14, 'apart': 95}, 'published', 'makers of the front mount')


def flat(points, x0, x1, holes=(), mat=BLACK, bevel=0.8, geo=None):
    """A plate that stands across the car: its outline as (z, y), from x0 to x1. `holes`: (z, y, radius)."""
    place = toward((min(x0, x1), 0, 0), (1, 0, 0), (0, 0, 1))
    return slab(Geo() if geo is None else geo, mat, [Vector((z, -y)) for z, y in points], abs(x1 - x0), place, [circle(z, -y, r, 20) for z, y, r in holes], bevel)


def face(points, z0, z1, holes=(), mat=BLACK, bevel=0.8, geo=None):
    """A plate that looks to the front: its outline as (x, y), from z0 to z1."""
    return slab(Geo() if geo is None else geo, mat, [Vector(p) for p in points], abs(z1 - z0), toward((0, 0, min(z0, z1)), (0, 0, 1), (1, 0, 0)), [circle(x, y, r, 20) for x, y, r in holes], bevel)


def level(points, y0, y1, holes=(), mat=BLACK, bevel=0.8, geo=None):
    """A plate that lies: its outline as (x, z)."""
    return slab(Geo() if geo is None else geo, mat, [Vector((x, -z)) for x, z in points], abs(y1 - y0), toward((0, min(y0, y1), 0), (0, 1, 0), (1, 0, 0)), [circle(x, -z, r, 20) for x, z, r in holes], bevel)


def ring(geo, mat, r0, r1, half, place):
    return revolve(geo, mat, [(r0, -half), (r1, -half), (r1, half), (r0, half)], place, 48)


def bushing(geo, at, way, hole, core, outer, half, start=0):
    """Core, rubber with its two windows, and the steel ring around it."""
    place = toward(at, way)
    ring(geo, ALU, hole / 2, core, half + 4, place)
    ring(geo, BLACK, outer - 2.4, outer, half, place)
    windows = [[Vector((r * math.cos(a), r * math.sin(a))) for r, a in [(outer - 5, m + (k / 8 - 0.5) * 1.9) for k in range(9)] + [(core + 5, m - (k / 8 - 0.5) * 1.5) for k in range(9)]] for m in (start + math.pi / 2, start - math.pi / 2)]
    slab(geo, RUB, circle(0, 0, outer - 2.3, 48), 2 * half - 6, place @ Matrix.Translation((0, 0, 3 - half)), [circle(0, 0, core - 0.1, 32), *windows], 1)
    geo.details.update(['molding', 'pressing'])
    return geo


# ---------------------------------------------------------------- In front


def front_mount():
    """A pressed frame on the front member, with a heavy rubber-coated block on a stalk: a weight that swings against the engine's shake."""
    x, y, z = FRONT
    geo, w, low = Geo(), FRONT_SIZE['wide'] / 2 - 9, 224.4
    bushing(geo, FRONT, (1, 0, 0), FRONT_SIZE['hole'], 13, 32, w + 4)
    outline = [(z - 38, low + 3), (z + 34, low + 3), (z + 36, y - 6), (z + 29, y + 27), (z + 12, y + 38), (z - 12, y + 38), (z - 29, y + 27), (z - 37, y - 6)]
    for s in (1, -1):
        flat(outline, x + s * w - 1.3, x + s * w + 1.3, [(z, y, 31.5)], geo=geo)
    holes = [(x, z + s * FRONT_SIZE['apart'] / 2, 6.4) for s in (1, -1)]
    level(fillet([(x - w - 6, z - 62), (x + w + 6, z - 62), (x + w + 6, z + 62), (x - w - 6, z + 62)], 7, 3), low, low + 3, holes, geo=geo)
    box(geo, BLACK, x - 6, x + 6, y + 30, y + 44, z - 7, z + 7, 1.5)
    # The block, with its pointed side to the front.
    block = [(z - 34, y + 42), (z + 26, y + 42), (z + 33, y + 50), (z + 38, y + 74), (z + 12, y + 68), (z - 30, y + 68), (z - 34, y + 62)]
    flat(block, x - 19, x + 19, mat=RUB, bevel=3, geo=geo)
    for s in (1, -1):
        slab(geo, RUB, fillet([Vector(p) for p in ((-13, -15), (13, -15), (13, 15), (-13, 15))], 4, 3), 6, toward((x + s * (w + 7), y - 4, z - 34 * s), (s, 0, 0), (0, 0, 1)), (), 1)
    return geo


CASE_FRONT = 1757.2  # the face of its three lugs on the transaxle
FRONT_HOLES = size([(75, 443), (118, 443), (72, 371)], 'measured', 'the lugs on the transaxle: assemblies/transaxle/photos.mjs, ± 5, and their face ± 8')


def front_bracket():
    """A plate on the transaxle's three lugs, two above and one below, and two cheeks from it down to the bushing. No photo shows it: the ends are known."""
    x, y, z = FRONT
    geo, w, f = Geo(), 35.4, CASE_FRONT
    cheek = [(z + 17, y + 6), (z + 13, y + 17), (z - 22, y + 104), (f + 12, 424), (f, 428), (f, 359), (f + 14, 344), (z - 12, y - 15), (z + 8, y - 16), (z + 17, y - 6)]
    for s in (1, -1):
        window = [Vector((a, -b)) for a, b in ((f + 16, 392), (f + 18, 364), (z - 24, 332), (z - 16, 340), (z - 34, 384))]
        slab(geo, BLACK, fillet([Vector((a, -b)) for a, b in cheek], 5, 3), 3.6, toward((x + s * w - (1.8), 0, 0), (1, 0, 0), (0, 0, 1)), [circle(z, -y, 7.3, 24), window], 0.8)
    face(fillet([(x - w, 356), (x + w, 356), (x + w + 14, 428), (x + w + 14, 458), (x - w + 9, 458), (x - w, 440)], 5, 3), f, f + 3.6, [(a, b, 5.4) for a, b in FRONT_HOLES], geo=geo)
    box(geo, BLACK, x - w, x + w, 418, 421.6, f + 1, f + 14, 0.8)
    geo.details.update(['pressing', 'weld'])
    return geo


# ---------------------------------------------------------------- Behind


def rear_mount():
    """It steps over the steering rack: one foot before it, two behind."""
    x, y, z = REAR
    geo, low = Geo(), 240.2
    bushing(geo, REAR, (1, 0, 0), 12.6, 13, 35, 28, 0.3)
    for s in (1, -1):
        wall = [(z + 41, low + 3), (z + 41, y), (z + 32, y + 31), (z, y + 43), (z - 32, y + 31), (z - 57, y - 6), (1137, low + 34), (1118, low + 3), (1146, low + 3), (1150, low + 26), (1163, 316), (1206, 312), (1218, 300), (z - 6, low + 3)]
        flat(wall, x + s * 25 - 1.4, x + s * 25 + 1.4, [(z, y, 34.5)], geo=geo)
    level(fillet([(x - 44, 1220), (x + 44, 1220), (x + 44, 1262), (x - 44, 1262)], 9, 3), low, low + 3.4, [(x + s * 35, 1242, 6.4) for s in (1, -1)], geo=geo)
    level(fillet([(x - 48, 1112), (x + 48, 1112), (x + 40, 1147), (x - 40, 1147)], 9, 3), low, low + 3.4, [(x + s * 36, 1128, 6.4) for s in (1, -1)], geo=geo)
    face([(x - 24, y + 36.4), (x + 24, y + 36.4), (x + 24, y + 39), (x - 24, y + 39)], z - 12, z + 12, geo=geo)
    return geo


def rear_bracket():
    x, y, z = REAR
    geo, w = Geo(), 38
    cheek = [(z - 15, y + 8), (z - 8, y + 15), (z + 12, y + 16), (1290, 396), (1290, 306), (1278, 304), (z + 10, y - 16), (z - 8, y - 15), (z - 15, y - 8)]
    for s in (1, -1):
        slab(geo, BLACK, fillet([Vector((a, -b)) for a, b in cheek], 5, 3), 4, toward((x + s * w - 2, 0, 0), (1, 0, 0), (0, 0, 1)), [circle(z, -y, 6.4, 24)], 0.8)
    face(fillet([(x - w - 2, 302), (x + w + 2, 302), (x + w + 2, 398), (x - w - 2, 398)], 5, 3), 1289, 1293, [(a, b, 5.4) for a, b in REAR_HOLES] + [(x, 350, 9)], geo=geo)
    box(geo, BLACK, x - 24, x + 24, 391, 395, 1262, 1289, 1)
    for a, b in REAR_HOLES:
        revolve(geo, BLACK, [(5.4, 0), (9, 0), (9, 14), (5.4, 14)], toward((a, b, 1292.8), (0, 0, 1)), 20)
    geo.details.update(['pressing', 'weld'])
    return geo


REAR_HOLES = size([(63, 318), (107, 318), (63, 382), (107, 382)], 'guessed', 'four bolts, says the drawing')
DAMPER = size(Vector((25, 372, 1272)), 'guessed', 'on the bracket\'s side, by the drawing 11G266B')


def rear_damper():
    """A lump of iron in rubber on a stud: it's tuned to one note of the engine, and swings in its place."""
    geo, place = Geo(), toward(DAMPER, (1, 0, 0))
    revolve(geo, IRON, [(8, 0), (22, 0), (24, 2), (24, 24), (22, 26), (8, 26)], place, 36)
    revolve(geo, RUB, [(4.2, 1), (8.2, 1), (8.2, 25), (4.2, 25)], place, 24)
    revolve(geo, ZINC, [(0, -7), (3.9, -7), (3.9, 21), (0, 21)], place, 20)
    revolve(geo, BLACK, [(3.9, 26), (13, 26), (13, 28), (3.9, 28)], place, 24)
    slab(geo, ZINC, [Vector((6.9 * math.cos(k * math.pi / 3), 6.9 * math.sin(k * math.pi / 3))) for k in range(6)], 6.4, place @ Matrix.Translation((0, 0, -6.4)), [circle(0, 0, 3.9, 16)], 0.5)
    return geo


# ---------------------------------------------------------------- On the right, at the engine's chain end

SHELF = size([(-415, 1574), (-416, 1632), (-431, 1649)], 'measured', 'the bolt behind, the stud, and what holds the front corner, in the same photos: ± 6')
TOP = size(731, 'measured', 'so that the bolt\'s head and the stud\'s end are as high as there: 766 and 783, ± 5')
# The aluminum arm's outline from above, in the same photos: x and z.
ARM = size([(-437, 1551), (-446, 1578), (-461, 1591), (-461, 1636), (-440, 1656), (-409, 1652), (-398, 1621), (-405, 1594), (-399, 1573), (-406, 1557), (-420, 1549)], 'measured', 'see above, ± 5')
ON_COVER = size([(-124, 133), (-207, 108), (-141, 48)], 'guessed', 'below the arm: nothing of the bracket shows above it in the photos. y and z on the timing cover')


def right_bracket():
    """A cast iron triangle on the timing cover, with a shelf that the mount sits on."""
    spots = [Vector(on_engine(-134, y, z)) for y, z in ON_COVER]
    shapes, cuts = [], []
    for spot, (y, _) in zip(spots, ON_COVER):
        back = -3 if y > -80 else -26  # the cover bulges around the timing gear, and lies deeper below
        shapes.append(revolve(Geo(), IRON, [(0, back), (12, back), (13, 0), (11, 18), (0, 18)], toward(spot, (-1, 0, 0)), 24))
        cuts.append(revolve(Geo(), IRON, [(0, -30), (5.4, -30), (5.4, 30), (0, 30)], toward(spot, (-1, 0, 0)), 20))
    rib = lambda a, b, wide, high: shapes.append(Geo().put(box(Geo(), IRON, -wide / 2, wide / 2, -high / 2, high / 2, 0, (b - a).length, 1.5), toward(a, b - a, (1, 0, 0))))
    into = Vector((-6, 0, 0))
    for a, b in ((0, 1), (1, 2), (2, 0)):
        rib(spots[a] + into, spots[b] + into, 9, 13)
    for (x, z), foot in zip(SHELF, (2, 0, 1)):
        rib(spots[foot] + Vector((-9, 0, 0)), Vector((x, TOP - 12, z)), 12, 16)
        shapes.append(revolve(Geo(), IRON, [(0, 0), (12, 0), (12, 16), (0, 16)], toward((x, TOP - 16, z), (0, 1, 0)), 24))
        cuts.append(revolve(Geo(), IRON, [(0, 0), (5.6, 0), (5.6, 40), (0, 40)], toward((x, TOP - 30, z), (0, 1, 0)), 20))
    (a, b), (c, d) = SHELF[0], SHELF[-1]
    rib(Vector((a, TOP - 7, b)), Vector((c, TOP - 7, d)), 21, 12)
    return cast(Geo(), IRON, shapes, 9000, cuts, 1.6, 4)


def right_mount():
    """An aluminum arm on the bracket goes into a steel cup with rubber. The cup stands on three legs on the body."""
    x, y, z = RIGHT
    geo, base = Geo(), TOP + 0.2
    # The arm: a flat casting with a rounded rim, a boss at each bolt, and a tongue into the cup.
    flat_ = lambda points, low, high, edge: pillow(Geo(), ALU, toward((0, base, 0), (0, 1, 0), (1, 0, 0)), [Vector((a, -b)) for a, b in points], low, high, edge=edge)
    tongue = [(-512, 1594), (-512, 1632), (-452, 1636), (-452, 1590)]
    arm = [flat_(fillet([Vector(p) for p in ARM], 7, 3), 0, 17, 4), flat_(tongue, 1, 15, 3)]
    arm += [revolve(Geo(), ALU, [(0, 0), (14.5, 0), (14.5, 18), (13, 20), (0, 20)], toward((a, base, b), (0, 1, 0)), 28) for a, b in SHELF[:2]]
    arm.append(revolve(Geo(), ALU, [(0, 0), (8, 0), (7, 19), (0, 19)], toward((-424, base, 1596), (0, 1, 0)), 20))
    holes = [revolve(Geo(), ALU, [(0, -2), (r, -2), (r, 40), (0, 40)], toward((a, base, b), (0, 1, 0)), 20) for a, b, r in (*((a, b, 6.3) for a, b in SHELF), (-424, 1596, 4))]
    cast(geo, ALU, arm, 7000, holes, 1.5, 3)
    # The cup: a pressed shell, open toward the engine, with rubber around the arm's end.
    cx, cz = -500, 1613
    ring_ = lambda grow, h, r: [Vector((p.x, h, p.y)) for p in fillet([Vector(q) for q in ((cx - 34 - grow, cz - 38 - grow), (cx + 30 + grow, cz - 38 - grow), (cx + 30 + grow, cz + 38 + grow), (cx - 34 - grow, cz + 38 + grow))], r, 6)]
    shell = loft(Geo(), BLACK, [ring_(0, TOP - 25, 26), ring_(0, TOP + 32, 26), ring_(-5, TOP + 41, 24), ring_(-14, TOP + 45, 18)])
    room = loft(Geo(), BLACK, [ring_(-3, TOP - 33, 24), ring_(-3, TOP + 30, 24), ring_(-8, TOP + 38, 20), ring_(-16, TOP + 41, 16)])
    carve(geo, BLACK, [shell], [room, box(Geo(), BLACK, cx + 10, cx + 50, base - 8, base + 26, cz - 25, cz + 25, 0), revolve(Geo(), BLACK, [(0, 0), (9, 0), (9, 40), (0, 40)], toward((cx, TOP + 25, cz), (0, 1, 0)), 24)])
    carve(geo, RUB, [loft(Geo(), RUB, [ring_(-3.2, TOP - 20, 24), ring_(-3.2, TOP + 26, 24)])], [box(Geo(), RUB, -522, -450, base, base + 17, cz - 22, cz + 23, 0), box(Geo(), RUB, cx - 20, cx + 60, base + 20, base + 25, cz - 22, cz + 22, 0)])
    # The legs, each a channel that bends down to its bolt on the body.
    for spot, start in zip(RIGHT_FEET, ((cx - 10, TOP + 3, cz - 34), (cx - 10, TOP + 3, cz + 34), (cx - 22, TOP - 14, cz - 2))):
        a, b = Vector(start), Vector(spot)
        mid = Vector((a.x + (b.x - a.x) * 0.5, a.y - 2, a.z + (b.z - a.z) * 0.6))
        across = Vector((b.x - a.x, 0, b.z - a.z)).normalized().cross(Vector((0, 1, 0)))
        rows = [[p + across * w * wide + Vector((0, h, 0)) for w, h in ((-1, 0), (-1, 11), (1, 11), (1, 0))] for p, wide in ((a, 21), (mid, 18), (b + Vector((0, 6, 0)), 16), (b, 15))]
        loft(geo, BLACK, rows)
        revolve(geo, BLACK, [(6.4, 0), (15, 0), (15, 3.4), (6.4, 3.4)], toward(b - Vector((0, 0, 0)) + Vector((b.x - a.x, 0, b.z - a.z)).normalized() * 9, (0, 1, 0)), 28)
    geo.details.update(['pressing', 'weld', 'molding'])
    return geo


RIGHT_FEET = size([(-520, 690, 1545), (-508, 700, 1674), (-500, 680, 1612)], 'guessed', 'three bolts, says the drawing. The coolant tank leaves only this room')


def right_stud():
    x, y, z = RIGHT
    return revolve(Geo(), ZINC, [(0, TOP - 39), (4, TOP - 39), (5, TOP - 37), (5, TOP - 1), (6, TOP), (6, y + 21), (4.6, y + 23), (4.6, y + 27), (3, y + 28), (0, y + 28)], toward((x, 0, z), (0, 1, 0)), 20)


# ---------------------------------------------------------------- On the left, over the transaxle


def left_mount():
    """An arched plate on the body's rail, with a steel loop on it that holds the rubber."""
    x, y, z = LEFT
    geo, rail = Geo(), x + 66
    outline = [(z - 82, y - 46), (z - 64, y - 50), (z - 34, y - 34), (z, y - 30), (z + 34, y - 34), (z + 64, y - 50), (z + 82, y - 46), (z + 86, y + 10), (z + 70, y + 32), (z - 70, y + 32), (z - 86, y + 10)]
    holes = [(z + s * a, y + b, 6.5) for s in (1, -1) for a, b in ((72, -30), (66, 14))]
    slots = [[Vector((z + s * a, -(y + b))) for a, b in ((38, -12), (46, -12), (46, 18), (38, 18))] for s in (1, -1)]
    slab(geo, BLACK, fillet([Vector((a, -b)) for a, b in outline], 7, 3), 3.4, toward((rail, 0, 0), (1, 0, 0), (0, 0, 1)), [circle(a, -b, r, 20) for a, b, r in holes] + slots, 1)
    bushing(geo, LEFT, (0, 0, 1), 10.6, 12, 36, 24)
    for s in (1, -1):
        strap = [(x - 33, y - 25), (x - 40, y), (x - 33, y + 28), (x, y + 43), (rail - 14, y + 38), (rail, y + 26), (rail, y - 24), (rail - 12, y - 24), (x + 28, y - 35), (x, y - 43)]
        face(fillet([Vector(p) for p in strap], 6, 3), z + s * 22 - 1.4, z + s * 22 + 1.4, [(x, y, 35.6)], geo=geo)
    level(fillet([(x - 12, z - 18), (rail + 2, z - 18), (rail + 2, z + 18), (x - 12, z + 18)], 5, 3), y + 38, y + 41, [(x + 20, z, 6)], geo=geo)
    geo.details.update(['pressing', 'weld'])
    return geo


def left_bracket():
    """A plate on the transaxle's top with two ears that hold the bushing's bolt."""
    x, y, z = LEFT
    geo, low = Geo(), CASE_TOP + 0.4
    level(fillet([(x - 48, z - 48), (x + 34, z - 48), (x + 34, z + 40), (x + 10, z + 62), (x - 48, z + 62)], 9, 3), low, low + 4.4, [(a, b, 5.4) for a, b in LEFT_HOLES], geo=geo)
    for s in (1, -1):
        ear = [(x - 34, low + 3), (x + 30, low + 3), (x + 17, y + 8), (x + 8, y + 16), (x - 8, y + 16), (x - 17, y + 8)]
        face(fillet([Vector(p) for p in ear], 6, 3), z + s * 31.4 - 2.2, z + s * 31.4 + 2.2, [(x, y, 5.4)], geo=geo)
    geo.details.update(['pressing', 'weld'])
    return geo


CASE_TOP = size(568, 'measured', 'the transaxle\'s case as it\'s drawn, with its bosses')
LEFT_HOLES = size([(322, 1512), (322, 1594), (376, 1520)], 'guessed', 'three bolts, says the drawing')


def build():
    begin((0, 0, 0))
    root = 'engine-mounts'
    node(root)
    with bay.in_car():
        x, y, z = FRONT
        part('engine-mount-front', root, FRONT, front_mount(), out=[0, -0.02, 0.16])
        part('engine-mount-front-bracket', root, (x, 400, CASE_FRONT), front_bracket(), out=[0, 0.04, 0.05])
        bolts('engine-mount-front-foot-bolt', root, [(x, 196, z + s * FRONT_SIZE['apart'] / 2) for s in (1, -1)], (0, -1, 0), 'bolt-91672l1230', way=[0, -0.08, 0.16])
        bolts('engine-mount-front-bracket-bolt', root, [(a, b, CASE_FRONT + 3.7) for a, b in FRONT_HOLES], (0, 0, 1), 'bolt-9167281025', way=[0, 0.04, 0.1])
        long_bolt('engine-mount-front-bolt', root, (x + 37.4, y, z), (1, 0, 0), 14, 92, 19, [0.12, 0, 0.16])

        x, y, z = REAR
        part('engine-mount-rear', root, REAR, rear_mount(), out=[0, 0.02, -0.16])
        part('engine-mount-rear-bracket', root, (x, 350, 1303), rear_bracket(), out=[0, 0.05, -0.05])
        part('engine-mount-rear-damper', root, DAMPER, rear_damper(), out=[-0.1, 0.05, -0.05])
        bolts('engine-mount-rear-bracket-bolt', root, [(a, b, 1288.9) for a, b in REAR_HOLES], (0, 0, -1), 'bolt-91552k1025', way=[0, 0.05, -0.12])
        bolts('engine-mount-rear-foot-bolt', root, [(x + s * 35, 243.7, 1242) for s in (1, -1)], (0, 1, 0), 'bolt-91552l1230', way=[0, 0.08, -0.16])
        bolts('engine-mount-rear-foot-nut', root, [(x + s * 36, 243.7, 1128) for s in (1, -1)], (0, 1, 0), 'nut-9415121241', way=[0, 0.08, -0.16])
        long_bolt('engine-mount-rear-bolt', root, (x + 40.2, y, z), (1, 0, 0), 12, 92, 17, [0.12, 0.02, -0.16])

        x, y, z = RIGHT
        part('engine-mount-right', root, (-468, TOP + 13, z), right_mount(), out=[-0.08, 0.16, 0])
        part('engine-mount-right-bracket', root, (-395, TOP - 30, 1610), right_bracket(), out=[-0.06, 0.02, 0])
        part('engine-mount-right-stud', root, RIGHT, right_stud(), out=[-0.06, 0.09, 0])
        bolts('engine-mount-right-nut', root, [(x, TOP + 20.4, z)], (0, 1, 0), 'nut-9415121241', way=[-0.08, 0.24, 0])
        bolts('engine-mount-right-arm-bolt', root, [(SHELF[0][0], TOP + 20.4, SHELF[0][1])], (0, 1, 0), 'bolt-91552l1255', way=[-0.08, 0.24, 0])
        bolts('engine-mount-right-foot-bolt', root, [foot_of(k) for k in range(3)], (0, 1, 0), 'bolt-91552l1230', way=[-0.08, 0.22, 0])
        spots = [Vector(on_engine(-134, b, c)) + Vector((-18.2, 0, 0)) for b, c in ON_COVER]
        bolts('engine-mount-right-bracket-bolt', root, spots, (-1, 0, 0), 'bolt-9155281080', way=[-0.16, 0.02, 0])

        x, y, z = LEFT
        part('engine-mount-left', root, LEFT, left_mount(), out=[0.08, 0.14, 0])
        part('engine-mount-left-bracket', root, (x, CASE_TOP, z), left_bracket(), out=[0, 0.05, 0])
        bolts('engine-mount-left-bracket-bolt', root, [(a, CASE_TOP + 4.9, b) for a, b in LEFT_HOLES], (0, 1, 0), 'bolt-9167281025', way=[0, 0.09, 0])
        bolts('engine-mount-left-foot-bolt', root, [(x + 65.9, y + b, z + s * a) for s in (1, -1) for a, b in ((72, -30), (66, 14))], (-1, 0, 0), 'bolt-91553l1230', way=[-0.04, 0.14, 0])
        long_bolt('engine-mount-left-bolt', root, (x, y, z + 33.8), (0, 0, 1), 10, 82, 14, [0, 0.05, 0.12])


def foot_of(k):
    a = Vector(((-480, 790, 1603), (-480, 790, 1683), (-500, 800, 1643))[k])
    b = Vector(RIGHT_FEET[k])
    return b + Vector((b.x - a.x, 0, b.z - a.z)).normalized() * 9 + Vector((0, 3.6, 0))


def long_bolt(name, parent, at, way, d, long, wrench, out):
    """The bolt through a bushing. It's a special one, so it's drawn here."""
    from bay import screwed
    from kit import fastener
    screwed(name, parent, at, way, fastener(Geo(), toward(at, way), wrench, d * 0.7, d, long, wrench * 1.4), out=out)


_MOUNTS = ('front', 'rear', 'right', 'left')
MEANT = [
    *((f'engine-mount-{one}-', f'engine-mount-{one}') for one in _MOUNTS), *((f'look-engine-mount-{one}-bolt', f'engine-mount-{one}') for one in _MOUNTS),
    # Bolts in their threads.
    ('engine-mount-front-bracket-bolt', 'transaxle-housing'), ('engine-mount-rear-bracket-bolt', 'transaxle-housing'), ('engine-mount-left-bracket-bolt', 'transaxle-case'), ('engine-mount-left-bracket$', 'transaxle-case'), ('engine-mount-rear-bracket$', 'transaxle-housing'),
    ('engine-mount-right-bracket-bolt', 'timing-cover'), ('engine-mount-right-bracket-bolt', 'cylinder-head$'), ('engine-mount-right-bracket-bolt', 'cylinder-block'), ('engine-mount-right-bracket-bolt', 'camshaft-housing$'), ('engine-mount-right-bracket$', 'timing-cover'),
    ('engine-mount-front-foot-bolt', 'front-crossmember'), ('engine-mount-front-foot-bolt', 'engine-lower-bar'), ('engine-mount-rear-foot-bolt', 'front-subframe'), ('engine-mount-rear-foot-nut', 'front-subframe'),
]

if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'engine-mounts.glb'))
