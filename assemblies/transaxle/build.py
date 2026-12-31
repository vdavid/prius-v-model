"""
The transaxle of a Prius Plus: P410 with drive motor 5JM. Damper, both motors, the power split, the motor's reduction, the counter shaft,
the final drive with the differential, the oil pump, the parking lock, and the case around them. Everything that turns has a node.

    blender/make.sh transaxle

It's drawn in its own frame, and `T` leads into the car: x up and y to the front from the input shaft's axis, z to the car's left from the
face that meets the engine. So angles count from up toward the front, and all three shafts run along z.

Where a number along z or a radius has the note `section`, it was read off the cross section in Toyota's own paper (toyota-evs24-p410), good
to about 2 mm. See CLAUDE.md beside this.
"""
import json
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
sys.path.insert(0, HERE)
import kit
import transaxle_small as bits
from kit import Geo, begin, box, carve, cast, circle, drilled, fastener, finish, lathe, node, rect, revolve, shrink, size, slab, tube
from engine import CRANK, REAR, in_car
from bay import LAYOUT, bolts, neck, part, toward, vessel
from gears import Gear, across, bevel, helical, helix_for, shifts

with open(os.path.join(HERE, 'layout.json'), encoding='utf8') as file:
    L = json.load(file)
# From the bay's millimeters to the car's.
BAY_UP, BAY_BACK = LAYOUT['lift'], -LAYOUT['axle'] - LAYOUT.get('back', 0)
TEETH, NORMAL = L['teeth'], L['normal']

# ---------------------------------------------------------------- Frames

# To the car's left, up, to the front, from the ground in the middle between the axles: on the crank's axis, where the engine's block ends.
FACE = in_car(REAR, *CRANK)
T = Matrix(((0, -1, 0, -FACE[2]), (0, 0, -1, -FACE[0]), (1, 0, 0, FACE[1]), (0, 0, 0, 1)))
_a = math.radians(180 + L['below'])  # from front, over up, to where the differential lies
FINAL = Vector((L['across'] * math.sin(_a), L['across'] * math.cos(_a), 0))
_along = (L['toCounter'] ** 2 - L['toFinal'] ** 2 + L['across'] ** 2) / (2 * L['across'])
_aside = math.sqrt(L['toCounter'] ** 2 - _along ** 2)
_way = FINAL.normalized()
# Above the line between the other two shafts, as the case is drawn in the catalog.
COUNTER = _way * _along + Vector((-_way.y, _way.x, 0)) * _aside
COUNTER = COUNTER if COUNTER.x > (_way * _along).x else _way * _along - Vector((-_way.y, _way.x, 0)) * _aside
TO_COUNTER = math.atan2(COUNTER.y, COUNTER.x)
TO_FINAL = math.atan2(FINAL.y - COUNTER.y, FINAL.x - COUNTER.x)


class HERE_:
    """This file, for transaxle_small.py: it asks for frames, places, and helpers by name."""
    def __getattr__(self, name):
        return globals()[name]


HERE_ = HERE_()
CABLES = {name: (x - FACE[0], z - FACE[2]) for name, (x, z) in L['cables'].items()}  # where the motors' orange cables come in, on top


def at(x=0, y=0, z=0):
    return T @ Matrix.Translation((x, y, z))


def shaft(spot, z=0):
    return at(spot[0], spot[1], z)


O = Vector((0, 0, 0))

# ---------------------------------------------------------------- Sizes, in mm

LONG = size(372, 'published', 'overall length')
MG1 = {'outer': size(246, 'published', 'stator'), 'inner': size(152.7, 'published', 'stator'), 'rotor': size(151.3, 'published', 'rotor'), 'hole': size(90, 'published', 'rotor'), 'long': size(27, 'published', 'stator'), 'z': size((78, 105), 'measured', 'section'), 'coils': size((58, 123), 'measured', 'section')}
MG2 = {'outer': size(264, 'published', 'stator'), 'inner': size(161.9, 'published', 'stator'), 'rotor': size(160.4, 'published', 'rotor'), 'hole': size(51, 'published', 'rotor'), 'slots': 48, 'deep': size(30.9, 'published', 'slots'), 'long': size(50.8, 'published', 'stator'), 'z': size((278, 328.8), 'measured', 'section'), 'coils': size((243.5, 362), 'measured', 'section')}
MAGNET = size((49.3, 17.9, 7.2), 'published', 'of the motor')
SPLIT = size((158, 178), 'measured', 'section: teeth of the power split')
MOTOR = size((203, 233), 'measured', 'section: teeth of the reduction')
DRIVE = size((184, 210.4), 'measured', 'section: counter gears')
PINION = size((147, 180.4), 'measured', 'section: final gears')
MIDDLE = size(116.6, 'measured', 'section: the differential\'s pin')
BEARINGS = size({'generator': (77.5, 140), 'motor': (256.5, 370), 'ring': (159, 220), 'counter': (132.7, 226), 'final': (52.5, 180)}, 'measured', 'section')
# Where each begins, its bore, and its outside. The bores are in Toyota's numbers (90311-40037, 90311-50045), and are what the joints' maker says.
# Places and outsides are guesses: right outside the bearings, so that the joints have room before the case.
SEALS, SEAL = size({'right': (26, 40, 58), 'left': (191, 50, 70)}, 'guessed', 'see above'), 8
DAMPER = size(36.4, 'measured', 'section')
JOINT = size(169, 'measured', 'section: where the case parts')
COVER = size(341, 'measured', 'section: the rear cover')

# ---------------------------------------------------------------- Teeth: true involutes, with modules that fit the shaft distances

_n, _m = NORMAL['counter'], 2 * L['toCounter'] / (TEETH['counterDrive'] + TEETH['counterDriven'])
_h = helix_for(_n, _m)
_p = across(_n, _h)[1]
G_DRIVE = Gear(TEETH['counterDrive'], _m, _p, _n, helix=_h, at=TO_COUNTER)
G_DRIVEN = Gear(TEETH['counterDriven'], _m, _p, _n, helix=_h, at=G_DRIVE.mate(TEETH['counterDriven'], TO_COUNTER))

_n, _m = NORMAL['final'], 2 * L['toFinal'] / (TEETH['pinion'] + TEETH['final'])
_h = helix_for(_n, _m)
_p = across(_n, _h)[1]
G_PINION = Gear(TEETH['pinion'], _m, _p, _n, helix=_h, at=TO_FINAL)
G_FINAL = Gear(TEETH['final'], _m, _p, _n, helix=_h, at=G_PINION.mate(TEETH['final'], TO_FINAL))


def planetary(sun, planet, ring, many, module, orbit, normal):
    """The sun, the ring, and each planet as (angle, Gear). The sun's first tooth points up."""
    helix = helix_for(normal, module)
    pressure = across(normal, helix)[1]
    # The planets keep the plain profile, and sun and ring make up for the shaft distance.
    s = Gear(sun, module, pressure, normal, shifts(sun, planet, module, pressure, orbit), helix=helix)
    planets = []
    for k in range(many):
        way = 2 * math.pi * k / many
        planets.append((way, Gear(planet, module, pressure, normal, at=s.mate(planet, way), helix=helix)))
    r = Gear(ring, module, pressure, normal, shifts(planet, ring, module, pressure, orbit, True), ring=True, at=planets[0][1].inside(ring, 0), helix=helix)
    return s, planets, r


S_SUN, S_PLANETS, S_RING = planetary(TEETH['sun'], TEETH['planet'], TEETH['ring'], 4, L['module'], L['orbit'], NORMAL['split'])
M_SUN, M_PLANETS, M_RING = planetary(TEETH['motorSun'], TEETH['motorPlanet'], TEETH['motorRing'], 5, 2 * L['motorOrbit'] / (TEETH['motorSun'] + TEETH['motorPlanet']), L['motorOrbit'], NORMAL['motor'])

# ---------------------------------------------------------------- Drawing helpers

STEEL = 'steel-bare'


def ring(geo, mat, r0, r1, z0, z1, place, n=48, edge=0.6):
    """A ring, or with r0 = 0 a disc, with broken edges."""
    e = min(edge, (r1 - r0) / 3, (z1 - z0) / 3)
    if r0 <= 0:
        return revolve(geo, mat, [(0, z0), (r1 - e, z0), (r1, z0 + e), (r1, z1 - e), (r1 - e, z1), (0, z1)], place, n)
    return revolve(geo, mat, [(r0, z0 + e), (r0 + e, z0), (r1 - e, z0), (r1, z0 + e), (r1, z1 - e), (r1 - e, z1), (r0 + e, z1), (r0, z1 - e)], place, n)


def solid(r, z0, z1, spot=O, r2=None, n=48):
    """A closed cone or cylinder for `cast`, in the transaxle's own frame."""
    return revolve(Geo(), 'aluminum-cast', [(0, z0), (r, z0), (r if r2 is None else r2, z1), (0, z1)], Matrix.Translation((spot[0], spot[1], 0)), n)


def ball_bearing(name, parent, spot, z, bore, outer, wide, balls):
    """Inner ring with cage and balls, and the outer ring, as one part: only the shaft shows that it turns."""
    geo, mid, r = Geo(), (bore + outer) / 4, (outer - bore) / 2 * 0.3
    p = shaft(spot, z)
    groove = lambda side: [(mid + side * math.sqrt(max(0, r * r - x * x)) * 0.98, x) for x in (-r * 0.75, -r * 0.4, 0, r * 0.4, r * 0.75)]
    w = wide / 2
    revolve(geo, STEEL, [(bore / 2, -w + 0.6), (bore / 2 + 0.6, -w), (mid - r * 0.6, -w), *groove(-1), (mid - r * 0.6, w), (bore / 2 + 0.6, w), (bore / 2, w - 0.6)], p, 48)
    revolve(geo, STEEL, [(outer / 2 - 0.6, -w), (outer / 2, -w + 0.6), (outer / 2, w - 0.6), (outer / 2 - 0.6, w), (mid + r * 0.6, w), *groove(1)[::-1], (mid + r * 0.6, -w)], p, 48)
    for k in range(balls):
        a = 2 * math.pi * k / balls
        arc = [(r * math.sin(math.pi * i / 8), -r * math.cos(math.pi * i / 8)) for i in range(9)]
        revolve(geo, STEEL, arc, p @ Matrix.Translation((mid * math.cos(a), mid * math.sin(a), 0)), 12)
    return node(name, parent, p.translation, geo)


def taper_bearing(name, parent, z, side):
    """A tapered roller bearing of the differential. `side` says where its rollers' thin ends point."""
    geo, p = Geo(), shaft(FINAL, z)
    s = lambda x: side * x
    revolve(geo, STEEL, [(25, s(-9)), (34, s(-9)), (34, s(-7.5)), (29.5, s(7)), (30, s(8.5)), (25, s(8.5))], p, 48)
    revolve(geo, STEEL, [(40.5, s(-7.5)), (43, s(-7.5)), (43, s(8)), (35.8, s(8))], p, 48)
    for k in range(20):
        a = 2 * math.pi * k / 20
        tilt = Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((35, 0, 0)) @ Matrix.Rotation(math.radians(-side * 17), 4, 'Y')
        lathe(geo, STEEL, [(3.6, -7), (3.6, -6.9), (2.7, 6.6), (2.4, 6.8)] if side > 0 else [(2.7, -6.8), (3.6, 6.6), (3.4, 6.8)], p @ tilt, 10)
    return node(name, parent, p.translation, geo)


def turning(name, parent, spot, z, geo=None, **extras):
    """A node on a shaft, and its look below it."""
    p = shaft(spot, z).translation
    node(name, parent, p, **extras)
    if geo:
        node(f'look-{name}', name, p, geo)


def spline(geo, r0, r1, z0, z1, place, teeth):
    """Teeth that a hub slides onto: a short straight gear."""
    pts = []
    for k in range(teeth):
        a = 2 * math.pi * k / teeth
        w = math.pi / teeth
        pts += [Vector((r * math.cos(a + b * w), r * math.sin(a + b * w))) for r, b in ((r0, -0.95), (r1, -0.5), (r1, 0.5), (r0, 0.95))]
    return slab(geo, STEEL, pts, z1 - z0, place @ Matrix.Translation((0, 0, z0)), (), 0.05)


# ---------------------------------------------------------------- First shaft


def damper():
    """Lining, torque limiter, two plates with springs between them, and the hub. Bolted to the flywheel through its rim."""
    geo, z = Geo(), DAMPER
    p = at()
    rim = [(118.5 * math.cos(2 * math.pi * k / 6 + 0.3), 118.5 * math.sin(2 * math.pi * k / 6 + 0.3)) for k in range(6)]
    drilled(geo, 'steel-galvanized', [(129, 0), (129, -2.5)], [(0, 0, [(86, 0), (86, -2.5)])] + [(x, y, [(5.5, 0), (5.5, -2.5)]) for x, y in rim], 96, at(0, 0, z - 9))
    ring(geo, 'steel-galvanized', 128.6, 129.4, z - 11.5, z - 9, p, 96, 0.2)
    ring(geo, 'steel-galvanized', 85.6, 88, z - 11.5, z + 5, p, 96)
    ring(geo, 'steel-galvanized', 85.6, 106, z + 3.4, z + 5.4, p, 96)
    ring(geo, 'brake-pad', 84, 106, z - 2.8, z - 0.2, p, 96)
    ring(geo, 'brake-pad', 84, 106, z + 0.8, z + 3.4, p, 96)
    ring(geo, STEEL, 70, 108, z - 0.2, z + 0.8, p, 96, 0.1)
    # The two plates with a window for each spring.
    for low, high in ((z - 13, z - 10.5), (z + 10.5, z + 13)):
        windows = []
        for k in range(4):
            a = math.pi / 2 * k + math.pi / 4
            c, s = math.cos(a), math.sin(a)
            windows.append([Vector((50 * c - s * x - c * y, 50 * s + c * x - s * y)) for x, y in ((-19, -9), (19, -9), (19, 9), (-19, 9))])
        slab(geo, 'steel-galvanized', circle(0, 0, 74, 96), high - low, at(0, 0, low), [circle(0, 0, 21, 32), *windows], 0.4)
    ring(geo, 'steel-galvanized', 71.5, 74, z - 11, z + 11, p, 96)
    for k in range(4):
        a = math.pi / 2 * k + math.pi / 4
        place = at(0, 0, z) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((50, 0, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'X')
        coil = [place @ Vector((7.5 * math.cos(t), 7.5 * math.sin(t), -18 + 36 * t / (2 * math.pi * 6))) for t in [i * math.pi / 5 for i in range(61)]]
        tube(geo, STEEL, coil, 1.9, 4, 8)
        # The small plate that the hub drives, with a pocket for each spring.
    star = []
    for k in range(4):
        a = math.pi / 2 * k
        star += [Vector((r * math.cos(a + b), r * math.sin(a + b))) for r, b in ((30, -0.62), (62, -0.38), (64, 0), (62, 0.38), (30, 0.62))]
    slab(geo, STEEL, star, 5, at(0, 0, z - 2.5), [circle(0, 0, 13.5, 32)], 0.5)
    ring(geo, STEEL, 13.4, 20.5, z - 18, z + 16, p, 48)
    return geo


def damper_bolts():
    geo = Geo()
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.3
        fastener(geo, at(118.5 * math.cos(a), 118.5 * math.sin(a), DAMPER - 9), 12, 6, 8, 18, 17)
    return geo


def input_shaft():
    """Shaft, hub, and both plates that carry the four planets. Oil comes through its middle."""
    geo, p = Geo(), at()
    a, b = SPLIT
    revolve(geo, STEEL, [(3, 15), (11.2, 15), (12.2, 16), (12.2, 48), (10.5, 50), (10.5, a - 12), (12.2, a - 11), (12.2, b + 1.5), (45, b + 1.5), (45, b + 6), (16, b + 6), (16, b + 14), (8, b + 14), (8, b + 17), (3, b + 17)], p, 48)
    spline(geo, 11, 13.2, 18, 46, p, 24)
    # The other plate, which leaves the sun's room, and the four posts between them.
    ring(geo, STEEL, 25, 45, a - 6, a - 1.5, p, 64)
    for k in range(4):
        w = math.pi / 2 * k
        post = [Vector((r * math.cos(w + math.pi / 4 + s), r * math.sin(w + math.pi / 4 + s))) for r, s in ((29, -0.1), (43.5, -0.16), (43.5, 0.16), (29, 0.1))]
        slab(geo, STEEL, post, b - a + 4, at(0, 0, a - 2), (), 0.6)
        lathe(geo, STEEL, [(5.4, a - 7), (5.4, a - 6.9), (5.4, b + 6.5), (5, b + 7)], at(L['orbit'] * math.cos(w), L['orbit'] * math.sin(w)), 20)
        lathe(geo, STEEL, [(5, 0), (5.4, 0.1)], at(L['orbit'] * math.cos(w), L['orbit'] * math.sin(w), a - 7) @ Matrix.Rotation(math.pi, 4, 'X'), 20)
    return geo


def planet(gear, zs, bore, hand, spot):
    """A small gear with its needles, drawn at its place on the carrier."""
    geo = Geo()
    helical(geo, STEEL, gear, *zs, bore + 2.2, at(*spot), hand, 8)
    ring(geo, STEEL, bore + 1.9, bore + 2.25, *zs, at(*spot), 28, 0.1)
    for k in range(14):
        a = 2 * math.pi * k / 14
        lathe(geo, STEEL, [(0.95, zs[0] + 1), (0.95, zs[1] - 1)], at(spot[0] + (bore + 1) * math.cos(a), spot[1] + (bore + 1) * math.sin(a)), 6)
    return geo


def sun():
    """The power split's sun and the hollow shaft to the generator's rotor are splined together."""
    geo, p = Geo(), at()
    helical(geo, STEEL, S_SUN, *SPLIT, 14.4, p, 1, 8)
    revolve(geo, STEEL, [(13.6, 60), (15.8, 60), (15.8, 84.4), (17, 84.6), (17, 148), (16.2, 149), (16.2, SPLIT[0] - 0.2), (14.4, SPLIT[0] - 0.2), (14.4, SPLIT[1]), (13.6, SPLIT[1])], p, 48)
    return geo


def laminations(geo, outline, holes, zs):
    slab(geo, 'steel-bare', outline, zs[1] - zs[0], at(0, 0, zs[0]), holes, 0.3)


def rotor(m, bolts):
    """The rotor's sheets with a V of magnets for each of the eight poles, the end plates, and the hub."""
    geo, (a, b) = Geo(), m['z']
    r = m['rotor'] / 2
    long, wide, thick = MAGNET
    holes, magnets = [circle(0, 0, m['hole'] / 2, 64)], []
    for k in range(8):
        pole = math.pi / 4 * k
        for s in (1, -1):
            # Both magnets of a pole lean outward from its middle.
            place = Matrix.Rotation(pole, 4, 'Z') @ Matrix.Translation((r - 13, s * 11.8, 0)) @ Matrix.Rotation(s * math.radians(72), 4, 'Z')
            corners = lambda grow: [(place @ Vector((x * (wide / 2 + grow), y * (thick / 2 + grow), 0))).xy for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            holes.append(corners(0.5))
            magnets.append(corners(0))
        if m is MG2:
            holes.append([Vector((c.x + 46 * math.cos(pole + math.pi / 8), c.y + 46 * math.sin(pole + math.pi / 8))) for c in circle(0, 0, 8, 20)])
    laminations(geo, circle(0, 0, r, 160), holes, (a, b))
    for one in magnets:
        slab(geo, 'iron-cast', one, b - a - 0.6, at(0, 0, a + 0.3), (), 0.2)
    for low, high in ((a - 1.6, a - 0.05), (b + 0.05, b + 1.6)):
        slab(geo, 'aluminum-machined', circle(0, 0, r - 21, 96), high - low, at(0, 0, low), [circle(0, 0, m['hole'] / 2, 64)], 0.3)
    return geo


def generator_rotor():
    geo, (a, b) = rotor(MG1, 0), MG1['z']
    # The hub is a cup, which leaves room for the bearing.
    revolve(geo, STEEL, [(17.1, a + 7), (28.4, a + 7), (28.4, b - 9), (41, b - 9), (41, a - 5), (44.9, a - 5), (44.9, b + 1.5), (47, b + 1.5), (47, b + 4), (17.1, b + 4)], at(), 64)
    return geo


def stator_two():
    """48 slots, with the winding's two thick ends. Bolted into the case with three ears."""
    geo, (a, b) = Geo(), MG2['z']
    r0, r1, r2 = MG2['inner'] / 2, MG2['inner'] / 2 + MG2['deep'], MG2['outer'] / 2
    inner = []
    for k in range(MG2['slots']):
        mid = 2 * math.pi * k / MG2['slots']
        half, wide = math.pi / MG2['slots'], 3.1
        # Tooth tip, then the slot: narrow at the mouth, straight inside, so the teeth get wider outward.
        inner += [Vector((r * math.cos(mid + t), r * math.sin(mid + t))) for r, t in ((r0, 0), (r0, half - 1 / r0), (r0 + 1, half - 1 / r0), (r0 + 2, half - wide / r0), (r1, half - wide / r1), (r1, half + wide / r1), (r0 + 2, half + wide / r0), (r0 + 1, half + 1 / r0), (r0, half + 1 / r0))]
    ears = []
    for k in range(3):
        a0 = 2 * math.pi * k / 3 + 0.5
        ears.append((a0, 0.115))
    outer = []
    for k in range(180):
        t = 2 * math.pi * k / 180
        near = min(abs((t - a0 + math.pi) % (2 * math.pi) - math.pi) for a0, _ in ears)
        outer.append(Vector(((r2 + 8.5 * max(0, 1 - (near / 0.13) ** 2)) * math.cos(t), (r2 + 8.5 * max(0, 1 - (near / 0.13) ** 2)) * math.sin(t))))
    bolts = [[Vector((r2 * math.cos(a0) + c.x, r2 * math.sin(a0) + c.y)) for c in circle(0, 0, 5, 14)] for a0, _ in ears]
    laminations(geo, outer, [inner, *bolts], (a, b))
    for k in range(MG2['slots']):
        mid = 2 * math.pi * (k + 0.5) / MG2['slots']
        c, s = math.cos(mid), math.sin(mid)
        bar = [Vector((r * c - w * s, r * s + w * c)) for r, w in ((r0 + 2.6, -2.7), (r1 - 0.4, -2.7), (r1 - 0.4, 2.7), (r0 + 2.6, 2.7))]
        slab(geo, 'copper', bar, b - a + 12, at(0, 0, a - 6), (), 0.2)
    for low, high in ((MG2['coils'][0], a - 3), (b + 3, MG2['coils'][1])):
        # The wires' ends, tied into a round bundle: strands that wind around the ring.
        steps, mid, wide, tall = 96, (r0 + 3 + r1 - 1) / 2, (r1 - r0 - 5) / 2, (high - low) / 2
        core = [(mid + wide * 0.9 * math.copysign(abs(math.cos(t)) ** 0.6, math.cos(t)), (low + high) / 2 + tall * 0.94 * math.copysign(abs(math.sin(t)) ** 0.6, math.sin(t))) for t in [math.pi * (i + 0.5) / 10 for i in range(20)]]
        revolve(geo, 'copper', core, at(), steps)
        for k in range(48):
            way = []
            for i in range(9):
                t = math.pi * i / 8 * 2 + 0.2
                turn = 2 * math.pi * (k + i * 0.6) / 48
                rr = mid + wide * math.copysign(abs(math.cos(t)) ** 0.6, math.cos(t))
                zz = (low + high) / 2 + tall * math.copysign(abs(math.sin(t)) ** 0.6, math.sin(t))
                way.append(at() @ Vector((rr * math.cos(turn), rr * math.sin(turn), zz)))
            tube(geo, 'copper', way, 1.5, 6, 5)
    return geo


def stator_one():
    """Twelve teeth, each with a coil of its own."""
    geo, (a, b) = Geo(), MG1['z']
    r0, r2 = MG1['inner'] / 2, MG1['outer'] / 2
    back = r2 - 14
    inner = []
    half, tooth = math.pi / 12, 10.5
    for k in range(12):
        mid = math.pi / 6 * k
        inner += [Vector((r * math.cos(mid + t), r * math.sin(mid + t))) for r, t in ((r0, -half + 2.4 / r0), (r0, 0), (r0, half - 2.4 / r0), (r0 + 2.5, half - 2.4 / r0), (r0 + 5, tooth / r0), (back, tooth / back), (back, half), (back, 2 * half - tooth / back), (r0 + 5, 2 * half - tooth / r0), (r0 + 2.5, 2 * half - half + 2.4 / r0))]
    outer = []
    ears = [2 * math.pi * k / 3 + EARS for k in range(3)]
    for k in range(180):
        t = 2 * math.pi * k / 180
        near = min(abs((t - a0 + math.pi) % (2 * math.pi) - math.pi) for a0 in ears)
        r = r2 + 8 * max(0, 1 - (near / 0.13) ** 2)
        outer.append(Vector((r * math.cos(t), r * math.sin(t))))
    bolts = [[Vector((r2 * math.cos(a0) + c.x, r2 * math.sin(a0) + c.y)) for c in circle(0, 0, 5, 14)] for a0 in ears]
    laminations(geo, outer, [inner, *bolts], (a, b))
    low, high = MG1['coils']
    for k in range(12):
        turn = at(0, 0, (a + b) / 2) @ Matrix.Rotation(math.pi / 6 * k, 4, 'Z')
        # Frames of wire around the tooth, a layer beside the other: along the tooth's length, radii between its tip and the back.
        for i in range(8):
            r = r0 + 9 + i * (back - r0 - 12) / 7
            wide = tooth + 1.2
            for layer in range(3):
                x, z = wide + 1.6 + layer * 2.9 * (0.75 + 0.05 * i), (b - a) / 2 + 3 + layer * 4.6
                way = [turn @ Vector((r, x * c, z * s)) for c, s in ((1, 0.8), (0.8, 1), (0, 1), (-0.8, 1), (-1, 0.8), (-1, 0), (-1, -0.8), (-0.8, -1), (0, -1), (0.8, -1), (1, -0.8), (1, 0), (1, 0.79))]
                tube(geo, 'copper', way, 1.3, 14, 5)
        for s in (1, -1):
            box_ = slab(Geo(), 'plastic-white', rect(r0 + 5, back - 1, -tooth - 0.6, tooth + 0.6, 1.5), 2, Matrix.Translation((0, 0, s * ((b - a) / 2 + 1.1) - 1)), (), 0.2)
            geo.put(box_, turn)
    # All of it is cast into a gray compound full of aluminum oxide, which leads the heat out (`ornl-2010-prius`, PDF p54). It lies between the coils, so they still show.
    for k in range(12):
        turn = at() @ Matrix.Rotation(math.pi / 6 * (k + 0.5), 4, 'Z')
        far = lambda r: r * math.tan(half) - (tooth + 12) / math.cos(half) * (0.75 + 0.25 * (back - r) / (back - r0))
        wedge = [Vector((back - 1, -max(far(back - 1), 1))), Vector((back - 1, max(far(back - 1), 1))), Vector((r0 + 8, max(far(r0 + 8), 1))), Vector((r0 + 8, -max(far(r0 + 8), 1)))]
        slab(geo, 'plastic-gray', wedge, high - low - 4, turn @ Matrix.Translation((0, 0, low + 2)), (), 0.5)
    ring(geo, 'plastic-black', back - 4, r2 - 4, b + 2, b + 9, at(), 96)
    return geo


def compound():
    """One piece with two rings of teeth inside, the counter drive gear and the parking gear outside, and a bearing at each end."""
    geo, p = Geo(), at()
    # A ring's teeth lean the same way as its planets', and a gear beside another the other way.
    helical(geo, STEEL, S_RING, SPLIT[0] - 1, SPLIT[1] + 1, 52, p, -1, 8, sum(SPLIT) / 2)
    helical(geo, STEEL, M_RING, MOTOR[0] - 1, MOTOR[1] + 1, 57, p, -1, 10, sum(MOTOR) / 2)
    helical(geo, STEEL, G_DRIVE, *DRIVE, 68, p, 1, 6)
    r = BEARINGS['ring']
    revolve(geo, STEEL, [(52, SPLIT[0] - 1), (55, r[0] - 7), (57.5, r[0] - 7), (57.5, r[0] + 7), (61, r[0] + 7), (61, 181), (68, 183), (68, DRIVE[1]), (62.4, DRIVE[1] + 1), (62.4, r[1] + 9), (60, MOTOR[1] + 1), (57, MOTOR[1] + 1), (57, MOTOR[0] - 1), (54, MOTOR[0] - 4), (52, SPLIT[1] + 4), (52, SPLIT[1] + 1)], p, 96)
    # The parking gear: teeth with slanted sides that push the pawl out until the car nearly stands.
    many, outline = PARK['teeth'], []
    for k in range(many):
        mid = 2 * math.pi * k / many + PARK['phase']
        w = math.pi / many
        outline += [Vector((q * math.cos(mid + t * w), q * math.sin(mid + t * w))) for q, t in ((PARK['root'], -0.58), (PARK['tip'], -0.36), (PARK['tip'], 0.36), (PARK['root'], 0.58))]
    slab(geo, STEEL, outline, PARK['z'][1] - PARK['z'][0], at(0, 0, PARK['z'][0]), [circle(0, 0, 60.5, 96)], 0.6)
    return geo


PARK = {'teeth': size(18, 'guessed', 'the parking gear'), 'phase': math.radians(-8),  # so that at rest the arm's tooth stands in front of a gap
         'root': 63, 'tip': size(70.5, 'guessed', 'section shows its place'), 'z': size((168.5, 181), 'measured', 'section')}


def motor_sun():
    """The reduction's sun on the end of the motor's hollow shaft."""
    geo, p = Geo(), at()
    helical(geo, STEEL, M_SUN, *MOTOR, 15, p, 1, 10)
    revolve(geo, STEEL, [(11.5, MOTOR[0]), (15, MOTOR[0]), (15, MOTOR[1]), (17.4, MOTOR[1] + 1), (17.4, 265), (20, 266), (20, 270), (25.4, 271), (25.4, MG2['z'][1] + 2), (22.5, MG2['z'][1] + 3), (22.5, 360), (20, 361), (20, 380), (15, 380), (15, 340), (17.5, 335), (17.5, 285), (11.5, 278)], p, 48)
    return geo


def reduction_carrier():
    """Stands still: its ears sit in the case. Five pins carry the motor's planets."""
    geo, p, (a, b) = Geo(), at(), MOTOR
    slab(geo, STEEL, circle(0, 0, 48, 80), 4, at(0, 0, a - 5.5), [circle(0, 0, 24, 48)], 0.5)
    slab(geo, STEEL, circle(0, 0, 54, 80), 5, at(0, 0, b + 1.5), [circle(0, 0, 24, 48)], 0.5)
    for k in range(5):
        w = 2 * math.pi * k / 5
        post = [Vector((r * math.cos(w + math.pi / 5 + s), r * math.sin(w + math.pi / 5 + s))) for r, s in ((27, -0.06), (47, -0.17), (47, 0.17), (27, 0.06))]
        slab(geo, STEEL, post, b - a + 5, at(0, 0, a - 2), (), 0.6)
        x, y = L['motorOrbit'] * math.cos(w), L['motorOrbit'] * math.sin(w)
        lathe(geo, STEEL, [(5.9, a - 6), (6.4, a - 5.6), (6.4, b + 6.6), (6, b + 7)], at(x, y), 20)
    # Splined into the case all around.
    teeth = []
    for k in range(24):
        a0 = 2 * math.pi * k / 24
        teeth += [Vector((r * math.cos(a0 + t), r * math.sin(a0 + t))) for r, t in ((55, -0.09), (59, -0.05), (59, 0.05), (55, 0.09))]
    slab(geo, STEEL, teeth, 4, at(0, 0, b + 2), [circle(0, 0, 53.5, 80)], 0.3)
    return geo


# ---------------------------------------------------------------- Second and third shaft


def counter():
    geo, p = Geo(), shaft(COUNTER)
    helical(geo, STEEL, G_DRIVEN, *DRIVE, 72, p, -1, 6)
    helical(geo, STEEL, G_PINION, *PINION, 22, p, 1, 10)
    (z0, z1), (a, b), (c, d) = BEARINGS['counter'], PINION, DRIVE
    mid = (c + d) / 2
    # The driven gear is a thin wheel pressed onto the shaft.
    revolve(geo, STEEL, [(17.2, c - 3), (24, c - 3), (24, mid - 6), (30, mid - 5), (66, mid - 5), (72, c + 3), (72, d - 3), (66, mid + 5), (30, mid + 5), (24, mid + 6), (24, d + 1), (17.2, d + 1)], p, 96)
    revolve(geo, STEEL, [(9, z0 - 9), (14.9, z0 - 9), (14.9, z0 + 8), (20, z0 + 8.4), (22, a), (22, b), (20, b + 1), (17, b + 2), (17, z1 + 10), (9, z1 + 10)], p, 48)
    return geo


def final_gear():
    """The big gear, bolted to the flange of the differential's case, and the case itself with its two windows and the pin."""
    geo, p, (a, b) = Geo(), shaft(FINAL), PINION
    helical(geo, STEEL, G_FINAL, a, b, 97, p, -1, 6)
    bolts = [(72 * math.cos(2 * math.pi * k / 10), 72 * math.sin(2 * math.pi * k / 10)) for k in range(10)]
    web = 171
    revolve(geo, STEEL, [(97, a), (97, b), (94, b - 1), (90, web), (84, web), (84, web - 11), (90, web - 12), (94, a + 1)], p, 120)
    drilled(geo, STEEL, [(84, web), (84, web - 11)], [(0, 0, [(57, web), (57, web - 11)])] + [(x, y, [(5.6, web), (5.6, web - 11)]) for x, y in bolts], 120, p)
    for x, y in bolts:
        fastener(geo, p @ Matrix.Translation((x, y, web)), 14, 7.5, 10, 24, 19)
    # The case: necks for the bearings, a flange, and a ball around the small gears, open on two sides.
    m, wall = MIDDLE, 51
    flange = [(57, web - 11.2), (82, web - 11.2), (82, web - 25), (62, web - 27)]
    left = [(18.2, web + 18.5), (25, web + 18.5), (25, web - 1), (34, web - 2), (40, web - 11.2)]
    right = [(25, m - 77), (18.2, m - 77)]
    shell = [(wall * math.cos(t), m + wall * math.sin(t)) for t in [math.radians(d) for d in (38, 25, 10, 0, -10, -25, -40, -52)]]
    inside = [(43 * math.cos(t), m + 43 * math.sin(t)) for t in [math.radians(d) for d in (-62, -45, -25, 0, 25, 45, 62)]]
    outline = [*left, *flange, *shell, (31, m - 48), (25, m - 50), *right, (18.2, m - 40), *inside, (18.2, m + 40)]
    # Two windows let the gears in: the shell is only there around the pin and opposite of it.
    for start in (-52, 128):
        revolve(geo, 'iron-cast', outline, p, 26, start, start + 104)
    for start in (52, 232):
        revolve(geo, 'iron-cast', [*left, *flange, (56, web - 27), (52, m + 31), (18.2, m + 40)], p, 19, start, start + 76)
        revolve(geo, 'iron-cast', [(31, m - 48), (25, m - 50), *right, (18.2, m - 40), (28, m - 40)], p, 19, start, start + 76)
    lathe(geo, STEEL, [(7.6, -55), (8.6, -54), (8.6, 54), (7.6, 55)], p @ Matrix.Translation((0, 0, m)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'), 24)
    lathe(geo, STEEL, [(8.6, 55), (7.6, 55.2)], p @ Matrix.Translation((0, 0, m)) @ Matrix.Rotation(-math.pi / 2, 4, 'Y'), 24)
    return geo


REACH = size((38, 22), 'measured', 'section: how far the bevel teeth reach from the middle')


def cone_gear(teeth, others, z, sign, at_, back, hub, bore):
    """A side gear or a small one. Its axis is z of the frame `z`, and its teeth lie at positive z."""
    geo = Geo()
    _, cone, module = bevel(geo, STEEL, teeth, others, *REACH, z, at_)
    outer, inner = REACH
    d = module * 1.1 / outer
    low, high = cone - d, cone + module * 0.9 / outer
    spot = lambda r, t: (r * math.sin(t), r * math.cos(t))
    a, b = spot(inner, low), spot(outer, low)
    e, f = spot(inner, high), spot(outer, high)
    # Behind the teeth, and in front of them: closed rings from their feet to their tips.
    revolve(geo, STEEL, [(bore, a[1] - 1), (a[0] + 0.1, a[1]), (b[0] + 0.05, b[1]), (b[0] - 0.5, b[1] + 4), (hub, back), (bore, back)], z, 48)
    return geo


def differential_gears():
    m = shaft(FINAL, MIDDLE)
    up = Matrix(((0, 0, 1, 0), (0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 0, 1)))  # its z points up, its x to the right
    down = Matrix(((0, 0, -1, 0), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))
    left, right = Matrix.Identity(4), Matrix(((1, 0, 0, 0), (0, -1, 0, 0), (0, 0, -1, 0), (0, 0, 0, 1)))
    s, k = TEETH['side'], TEETH['small']
    gap = math.pi / k
    return {
        'side-gear-left': cone_gear(s, k, m @ left, 1, 0, 34, 23, 14),
        'side-gear-right': cone_gear(s, k, m @ right, 1, 0, 34, 23, 14),
        'differential-pinion-upper': cone_gear(k, s, m @ up, 1, gap, 36.5, 18, 9),
        'differential-pinion-lower': cone_gear(k, s, m @ down, 1, gap, 36.5, 18, 9),
    }


# ---------------------------------------------------------------- Oil pump and parking lock

PUMP = {'z': size((385, 393), 'measured', 'section'), 'inner': 9, 'e': 1.3}


def pump_rotors():
    """A rotor with nine lobes in one with ten pockets, whose middle lies aside. The shape follows from rolling, so they touch and never cut."""
    n, e = PUMP['inner'], PUMP['e']
    big, pin = e * (n + 1) * 1.6, 3.6
    inner = []
    for k in range(180):
        t = 2 * math.pi * k / 180
        # The path of the outer rotor's round pocket, seen from the inner one, less that pocket's radius.
        psi = math.atan2(-math.sin(n * t), big / (e * (n + 1)) - math.cos(n * t))
        inner.append(Vector((big * math.cos(t) - (pin + 0.35) * math.cos(t + psi) - e * math.cos((n + 1) * t), big * math.sin(t) - (pin + 0.35) * math.sin(t + psi) - e * math.sin((n + 1) * t))))
    outer = []
    for k in range(n + 1):
        mid = 2 * math.pi * k / (n + 1)
        c = Vector((big * math.cos(mid), big * math.sin(mid)))
        for i in range(6, -7, -1):
            t = mid + math.pi + i * math.radians(13)
            outer.append(Vector((c.x + pin * math.cos(t), c.y + pin * math.sin(t))))
        t = mid + math.pi / (n + 1)
        outer.append(Vector(((big - 0.2) * math.cos(t), (big - 0.2) * math.sin(t))))
    a, b = PUMP['z']
    one, two = Geo(), Geo()
    slab(one, STEEL, inner, b - a, at(0, 0, a), [circle(0, 0, 5, 24)], 0.2)
    # The outer rotor sits aside by `e`, so that both touch on one side.
    slab(two, STEEL, circle(e, 0, big + pin + 3, 72), b - a, at(0, 0, a), [[Vector((p.x + e, p.y)) for p in outer]], 0.2)
    return one, two, big + pin + 3


def pump_shaft():
    return revolve(Geo(), STEEL, [(1.6, SPLIT[1] + 10), (2.9, SPLIT[1] + 10), (2.9, SPLIT[1] + 19), (4.9, SPLIT[1] + 21), (4.9, PUMP['z'][1]), (1.6, PUMP['z'][1])], at(), 24)


def pump_cover(r):
    shapes = [solid(r + 8, 379.2, 399, O), solid(12, 379.2, 392, (r + 6, 20)), solid(12, 379.2, 392, (-r - 4, 18)), solid(12, 379.2, 392, (0, -r - 9)), solid(12, 379.2, 392, (8, r + 9)), solid(13, 379.2, 405, (-14, -30)), solid(11, 379.2, 396, (-46, -8))]
    cuts = [solid(r + 1.4, 376, PUMP['z'][1] + 0.6, (PUMP['e'], 0))]
    local = cast(Geo(), 'aluminum-cast', shapes, 6000, cuts, 1.4, 4)
    geo = Geo().put(local, T)
    for x, y in ((r + 6, 20), (-r - 4, 18), (0, -r - 9), (8, r + 9)):
        fastener(geo, at(x, y, 392), 10, 5.5, 8, 15, 15)
    return geo


PAWL = {'turn': (math.radians(150), 96)}
PAWL['spot'] = Vector((PAWL['turn'][1] * math.cos(PAWL['turn'][0]), PAWL['turn'][1] * math.sin(PAWL['turn'][0]), 0))


def pawl():
    """The arm that drops into the parking gear. Drawn lifted, as while driving."""
    spot, (a, b) = PAWL['spot'], PARK['z']
    way = math.atan2(spot.y, spot.x)
    c, s = math.cos(way), math.sin(way)
    q = lambda r, t: Vector((spot.x - r * c + t * s, spot.y - r * s - t * c))
    outline = [q(-9, -6), q(8, -9), q(12, 0), q(15, 24), q(32.5, 34.5), q(33, 41), q(20, 50), q(5, 55), q(-5, 42)]
    return slab(Geo(), STEEL, outline, b - a - 1, at(0, 0, a + 0.5), [[Vector((spot.x + p.x, spot.y + p.y)) for p in circle(0, 0, 5.2, 20)]], 0.8)


# ---------------------------------------------------------------- Case


# The hybrid system's coolant goes through two rooms in front of the motors. Three covers close them, in the bay's millimeters (blender/bay.py).
# Which pipe is on which cover, and how they sit to each other: the drawings 390218H, 390521A, and 84B989D. Across and along, by a photo from below
# (NHTSA's P024, frame/below.mjs): the lower cover's bolts and its plug, the lower pipe in front of the generator, and the lower one in front of the motor.
# Heights, and the front covers' outlines and bolts: eight photos of used ones (photos.mjs), ± 5. The motor's cover hides an L-shaped room.
_plug = L['coolant']['drain']
LOWER = size({'at': _plug[1], 'plug': (_plug[0], _plug[2]), 'bolts': [(131, 295), (182, 295), (121, 230), (191, 230), (125, 170), (187, 170)]}, 'measured', 'a photo from below, ± 15. The two rear bolts are guesses')
# Each pipe: x, y, and z of its cover's face. The height is worked out from how far apart they are drawn: ± 40.
PIPES = size(L['coolant']['pipes'], 'measured', 'photos.mjs, ± 5')
PIPE_LONG = L['coolant']['pipeLong']
FRONT = [(112, 266), (200, 266), (207, 274), (212, 376), (140, 378), (112, 330)]
SIDE = [(322, 362), (354, 360), (372, 350), (374, 319), (400, 319), (410, 440), (406, 502), (396, 510), (262, 506), (260, 414), (296, 398)]
FRONT_BOLTS = [(122, 276), (196, 278), (200, 318), (201, 367), (148, 367), (122, 318)]
SIDE_BOLTS = [(272.5, 493), (334.5, 500), (395, 490), (270.5, 424), (307.5, 408), (331.5, 372), (388.5, 372), (394, 432), (387, 331), (360, 371)]  # the last two are guesses: the drawing has ten


# Where the coolant runs in the castings, in the bay's millimeters: x, y, and z from and to. Nobody shows them open, so they're a guess that fits:
# between the covers' bolts, as deep as the wall around the stators lets them, and with one way from the lower room up to the generator's.
WATER = size([((136, 272, 246), (184, 356, 341)), ((129, 202, 182), (178, 219, 286)), ((146, 212, 250), (176, 274, 284)), ((298, 424, 290), (388, 484, 345)), ((346, 384, 290), (376, 430, 345))], 'guessed', 'see above')
BULGE = size(10, 'guessed', 'how far the covers bulge over their rooms, for the water')


def _own(low, high, edge=4):
    """A box in the bay's millimeters, in the transaxle's own frame."""
    own = lambda x, y, z: (y + BAY_UP - FACE[1], z + BAY_BACK - FACE[2], x - FACE[0])
    (a, c, e), (b, d, f) = own(*low), own(*high)
    return box(Geo(), 'aluminum-cast', a, b, c, d, e, f, edge)


def pads():
    """What the case has behind those covers: a flange with threads around each room, and thin walls around the water."""
    around = lambda one, by=7: ([v - by for v in one[0]], [v + by for v in one[1][:2]] + [one[1][2]])
    # Only as far to the front as the covers' faces.
    front, low, up_, side, upper = WATER
    walls = [(around(front)[0], [*around(front)[1][:2], 338]), (around(side)[0], [*around(side)[1][:2], 342]), (around(upper)[0], [*around(upper)[1][:2], 342]), (around(up_)[0], [*around(up_)[1][:2], up_[1][2] + 7])]
    flanges = [((112, 266, 326), (212, 378, 338)), ((262, 398, 330), (406, 506, 342)), ((322, 362, 330), (406, 420, 342)), ((113, LOWER['at'], 160), (199, LOWER['at'] + 24, 304))]
    eye = lambda x, y, z: Geo().put(solid(9, -24, -7.5, O, None, 20), Matrix(((0, 1, 0, y + BAY_UP - FACE[1]), (0, 0, 1, z + BAY_BACK - FACE[2]), (1, 0, 0, x - FACE[0]), (0, 0, 0, 1))))
    return [_own(*one) for one in (*walls, *flanges)] + [eye(*spot, 345) for spot in FRONT_BOLTS] + [eye(*spot, 349) for spot in SIDE_BOLTS]


def water():
    """The coolant's rooms, one wall away from the generator's and the motor's."""
    keep = solid(GENERATOR_ROOM + WALL, 0, 200)
    keep = Geo().put(keep, Matrix.Identity(4)).put(solid(143, 199, 400), Matrix.Identity(4))
    return [carve(Geo(), 'aluminum-cast', [_own(*one, 0)], [keep]) for one in WATER]


# Where the two front covers bulge: clear of their bolts.
FRONT_ROOM = [(136, 272), (182, 272), (186, 300), (186, 356), (162, 356), (136, 326)]
SIDE_ROOM = [(344, 385), (376, 385), (382, 400), (382, 440), (390, 448), (390, 476), (380, 486), (288, 486), (284, 440), (316, 422)]


def ledge(outline, inset, low, high, place):
    return slab(Geo(), 'aluminum-cast', shrink([Vector(p) for p in outline], inset), high - low, place @ Matrix.Translation((0, 0, low)), bevel=1)


def seal_bead(g, outline, inset, place, high=6):
    """The liquid gasket between a cover and the casting: it fills what the rough casting leaves. `place`: its z looks away from the casting."""
    outline = [Vector(p) for p in outline]
    return slab(g, 'rubber', shrink(outline, inset - 5), high, place @ Matrix.Translation((0, 0, 0.3 - high)), [shrink(outline, inset)], bevel=0.3)


def cover_front(outline, bulging, holes, face, pipes):
    """One of the covers that look to the front, with its two pipes. It bulges over the water."""
    g, m = Geo(), 'aluminum-cast'
    place = toward((0, 0, face - 7), (0, 0, 1), (1, 0, 0))
    outline = [Vector(p) for p in outline]
    heads = [solid_at(10.5, 7, 40, x, y, place) for x, y in holes]
    bulge = carve(Geo(), m, [ledge(bulging, 0, 3, 7 + BULGE, place)], heads)
    room = carve(Geo(), m, [ledge(bulging, 4, -2, 3 + BULGE, place)], [solid_at(14, 3.5, 40, x, y, place) for x, y in holes])
    foot = [revolve(Geo(), m, [(0, 0), (15, 0), (15, BULGE + 2), (11, BULGE + 5), (10, BULGE + 6), (0, BULGE + 6)], toward((*PIPES[name][:2], face - 1), (0, 0, 1)), 28) for name in pipes]
    vessel(g, m, [slab(Geo(), m, outline, 7, place, [circle(x, y, 4.5, 14) for x, y in holes], bevel=0.8), bulge, *foot], [room], [neck(PIPES[name], (0, 0, 1), 20, 15, PIPE_LONG[name], deep=PIPES[name][2] - face + 8) for name in pipes])
    return seal_bead(g, bulging, 4, place)


def solid_at(r, z0, z1, x, y, place):
    return revolve(Geo(), 'aluminum-cast', [(0, z0), (r, z0), (r, z1), (0, z1)], place @ Matrix.Translation((x, y, 0)), 24)


def cover_lower():
    """The cover under the housing. The coolant's drain plug sits in it."""
    g, m = Geo(), 'aluminum-cast'
    y = LOWER['at']
    place = toward((0, y, 0), (0, -1, 0), (1, 0, 0))
    flat = lambda x, z: (x, z if (place.to_3x3() @ Vector((0, 1, 0))).z > 0 else -z)
    x, z = LOWER['plug']
    slab(g, m, [flat(*p) for p in ((112, 160), (198, 160), (202, 230), (194, 306), (120, 306), (110, 230))], 7, place, [circle(*flat(*p), 4.5, 14) for p in LOWER['bolts']] + [circle(*flat(x, z), 9.3, 28)], bevel=0.8)
    (x0, _, z0), (x1, _, z1) = WATER[1]
    seal_bead(g, [flat(*p) for p in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], 0, place)
    revolve(g, m, [(9.3, 6), (17, 6), (17, 12), (9.3, 12)], toward((x, y, z), (0, -1, 0)), 28)
    return g


def rear_bolts():
    """The rear cover's, as (up, front): seven that a photo shows, and the lower half of a circle."""
    return [(up, front) for front, up in REAR_BOLTS] + [(x, y) for x, y in bolt_circle(12, 151, 0.13) if x < -20]


def bolt_circle(many, r, start=0.0):
    return [(r * math.cos(2 * math.pi * k / many + start), r * math.sin(2 * math.pi * k / many + start)) for k in range(many)]


# The case's outlines as (front, up) from the input shaft. The bell's are off the photo c-1, whose camera photos.mjs fits, at the engine's face, ± 4.
# The bolts of both seams are off the drawing 390218H, which fits the 13 holes of that plate within 3 mm, and off the same photo: they agree within 8.
BELL = size([(6, 188), (-48, 181), (-81, 173), (-98, 165), (-104, 154), (-135, 155), (-143, 148), (-146, 100), (-149, 64), (-158, 39), (-164, 25), (-171, 0), (-171, -14), (-160, -24), (-146, -38), (-134, -68), (-125, -81), (-123, -109), (-106, -124), (-88, -136), (-84, -148), (-64, -155), (-46, -159), (-26, -161), (-6, -160), (17, -165), (39, -159), (66, -147), (93, -139), (124, -115), (129, -100), (146, -71), (152, -55), (168, -34), (168, -12), (185, 4), (187, 29), (183, 50), (171, 59), (164, 55), (153, 69), (151, 86), (138, 95), (129, 97), (99, 127), (87, 138), (90, 163), (76, 173), (58, 165), (46, 171), (44, 180), (31, 184)], 'measured', 'see above')
BELL_IN = size([(7, 182), (-38, 176), (-77, 167), (-89, 157), (-94, 136), (-112, 122), (-123, 116), (-129, 98), (-136, 71), (-140, 40), (-143, 15), (-149, -7), (-147, -24), (-136, -45), (-125, -78), (-120, -89), (-103, -101), (-89, -117), (-61, -136), (-31, -150), (19, -155), (41, -137), (75, -123), (99, -112), (118, -93), (131, -77), (142, -58), (138, -45), (140, -30), (149, -17), (166, 1), (164, 35), (146, 59), (118, 87), (86, 122), (73, 133), (45, 142), (36, 151), (28, 166), (22, 176)], 'measured', 'see above')
LONG_BOLTS = size([(-131, 168), (-210, 151), (-265, 95), (-275, 40), (-304, -43), (-303, -128), (-233, -193), (-135, -190)], 'measured', 'see above')
SHORT_BOLTS = size([(102, 144), (167, 77), (184, -13), (169, -74), (162, -150), (116, -166), (-15, -183), (-55, -183)], 'measured', 'the drawing alone')
SEAM = [LONG_BOLTS[0], *LONG_BOLTS[1:], *SHORT_BOLTS[::-1]]
# The cover between the bell and the generator: its outline and bolts off the same photo, its dome off Toyota's section.
COVER_RIM = size([(-61, 163), (2, 169), (22, 168), (25, 150), (48, 137), (84, 118), (111, 92), (133, 67), (150, 44), (163, 21), (158, 5), (135, -29), (134, -64), (110, -97), (100, -111), (84, -114), (36, -137), (14, -146), (-26, -147), (-59, -135), (-113, -90), (-133, -30), (-148, -12), (-140, 14), (-135, 53), (-116, 107), (-95, 126), (-87, 149), (-79, 160)], 'measured', 'see above')
COVER_BOLTS = size([(-78, 146), (-104, 102), (-124, 53), (-136, -12), (-108, -81), (-55, -125), (20, -135), (94, -100), (125, -57), (155, 20), (107, 82), (50, 126), (14, 160)], 'measured', 'see above')
# The rear cover isn't round: it reaches over the room where the drive motor's cable ends, and its bolts sit in tabs. As (front, up), off the photo c-3 through
# its fitted camera (2 px off), ± 4. The bolts on its lower half don't show, so they're on the circle: a guess.
LOBE = size([(-60, 60), (-60, 126), (-67, 122), (-85, 119), (-94, 127), (-108, 139), (-118, 139), (-127, 131), (-137, 136), (-149, 131), (-157, 114), (-170, 105), (-181, 92), (-182, 60), (-185, 25), (-170, 16), (-146, 4), (-127, -16), (-100, -30), (-60, 0)], 'measured', 'the same way')
LOBE_IN = [(-50, 60), (-50, 110), (-85, 104), (-125, 112), (-144, 111), (-158, 96), (-167, 80), (-170, 34), (-158, 29), (-140, 18), (-118, -2), (-98, -14), (-50, 0)]  # its room: inside of the bolts
REAR_BOLTS = size([(100, 86), (32, 134), (-46, 134), (-93, 117), (-138, 124), (-170, 93), (134, 14)], 'measured', 'the same way')
REAR_RIBS = [((75, 102), (40, 83)), ((40, 83), (-107, 46)), ((-107, 46), (-164, 38)), ((104, 65), (40, 83)), ((40, 83), (-48, 102)), ((50, 122), (40, 83)), ((40, 83), (29, 56)), ((105, 57), (35, 39)), ((-107, 46), (-92, -9)), ((-48, 100), (-31, 68))]
# The right drive shaft's corner, as the engine's side sees it.
CORNER = size([(-253, -8), (-257, -124), (-112, -124), (-140, 3)], 'measured', 'the same photo, 26 mm behind the engine\'s face')
# The front mount's three lugs: how far to the left and up, and where their face is.
MOUNT, MOUNT_FACE = size([(15, 21), (58, 21), (12, -51)], 'measured', 'photos.mjs, ± 5'), size(188.2, 'measured', 'the same, 193 ± 8, and the bell\'s corner beside them')
WALL = size(5.5, 'measured', 'section: 4 to 6 mm')
GENERATOR_ROOM = size(125.5, 'measured', 'section')
EARS = math.pi / 2  # where the generator's three ears find room below its cover's rim
SEAT = 68  # where that cover sits, from the engine's face: section


def prism(outline, z0, z1, by=0.0, mat='aluminum-cast'):
    """An outline of (front, up) along the shafts. `by`: that much smaller."""
    points = [Vector((up, front)) for front, up in outline]
    return slab(Geo(), mat, shrink(points, by) if by else points, z1 - z0, Matrix.Translation((0, 0, z0)), (), 0)


def tube_of(r0, r1, z0, z1, spot=O):
    """What holds a bearing: a ring that grows out of a wall."""
    return revolve(Geo(), 'aluminum-cast', [(r0, z0), (r1, z0), (r1, z1), (r0, z1)], Matrix.Translation((spot[0], spot[1], 0)), 48)


def generator_cover():
    """The thin cover that parts the bell, which is dry, from the generator's room. It holds the seal and the first bearing."""
    geo = Geo()
    revolve(geo, 'aluminum-cast', [(23, 51.8), (76, 51.8), (80, 50), (105, 50.4), (117, 54), (124.5, 62.5), (126, 62.5), (126, 67.6), (121, 67.6), (113.5, 57.6), (105, 55.6), (80, 55.2), (76, 57), (35, 57), (35, 84), (29.05, 84), (29.05, 70.6), (25, 70.6), (25, 58), (23, 57)], at(), 96)
    points = [Vector((up, front)) for front, up in COVER_RIM]
    holes = [circle(up, front, 4.4, 14) for front, up in COVER_BOLTS]
    slab(geo, 'aluminum-cast', points, 5.1, at(0, 0, 62.5), [circle(0, 0, 125.6, 96), *holes], 0.8)
    slab(geo, 'rubber', shrink(points, 1.5), 1.6, at(0, 0, 67.1), [circle(0, 0, 127.5, 96), *holes], 0.2)
    geo.details.update(['casting'])
    return geo


def case():
    """
    Two castings that part at z = 169, and the cover behind the drive motor. The outline from the side is measured, and all along the shafts follows the
    section: outside shapes, less the rooms, which leave 5 to 6 mm between them. `kept` is what stands in the rooms and holds bearings.
    """
    c, f, w = COUNTER, FINAL, WALL
    # ------------ Outside
    outside = [prism(BELL, 0.5, 13), prism(BELL_IN, 0.5, SEAT + w, -w), solid(GENERATOR_ROOM + w, SEAT - 4, 134),
               prism(CORNER, 25, 108), solid(52, 40, 57, f), solid(52, 56, 104, f, 73), solid(73, 103, 134, f, 80), solid(80, 130, 140, f, 118), solid(50, SEALS['right'][0] - 2, 42, f), solid(95, 104, 172, c),
               prism(SEAM, 131, 194, 2), prism(SEAM, 158, 180), solid(118, 134, 194, f),
               solid(138, 125, 250), solid(143, 236, COVER), solid(93.5, 170, 213.5, c), solid(93.5, 213, 235, c, 56), solid(50, 224, 242, c), solid(57, 186, SEALS['left'][0] + SEAL + 1, f)]
    outside += [solid(12, 0.5, 30, (x, y), 9, 20) for x, y in bits.ENGINE_BOLTS]
    outside += [solid(12, z, 192, (up, front), None, 20) for spots, z in ((LONG_BOLTS, 137.3), (SHORT_BOLTS, 152.3)) for front, up in spots]
    outside += [Geo().put(solid(12.5, 145, MOUNT_FACE, O, None, 24), Matrix(((0, 1, 0, up), (0, 0, 1, 0), (1, 0, 0, z), (0, 0, 0, 1)))) for z, up in MOUNT]
    throw = Vector((54, 92, 0)).normalized()
    window = lambda r, a, b: Geo().put(solid(r, 0, b - a, O, None, 24), toward((c.x + throw.x * a, c.y + throw.y * a, 197), throw))
    outside.append(window(15, 74, 104))
    outside += [solid(9, SEAT, SEAT + 20, (up, front), None, 20) for front, up in COVER_BOLTS]
    tank = Geo()
    slab(tank, 'aluminum-cast', TANK, 96, Matrix.Translation((0, 0, 128)), (), 3)
    outside.append(tank)
    outside += [solid(11, 322, COVER, (x, y), None, 20) for x, y in rear_bolts()]
    # Up to the cable's flange, whose shoe sits flat on it, and all of it only behind the shoe.
    outside.append(carve(Geo(), 'aluminum-cast', [prism(LOBE, 246, COVER)], [box(Geo(), 'aluminum-cast', -20, 140, -220, -L['motorCable']['rear'], 230, L['motorCable']['left'] + 46, 0)]))
    for k in range(9):
        a = math.radians(-100 + 25 * k)
        outside.append(Geo().put(box(Geo(), 'aluminum-cast', 128, 153, -2.5, 2.5, 60, 330, 1), Matrix.Rotation(a, 4, 'Z')))
    foot = box(Geo(), 'aluminum-cast', f.x - 131, f.x - 28, -150, 78, 126, 194, 4)
    outside.append(foot)
    outside.append(solid(15, 186, 201, (f.x - 99.6, 16)))  # the strainer's outlet
    outside += pads()
    # What the parking motor stands on, in front of the drive motor's wall: photos.mjs. Below the L-shaped cover, and flush with its face. Only the
    # lever's part is a room; beyond it there's a face on two ribs.
    outside += [box(Geo(), 'aluminum-cast', -134, -36, 60, 143, 204, 280, 5), box(Geo(), 'aluminum-cast', -134, -36, 131, 143, 270, 352, 4), box(Geo(), 'aluminum-cast', -134, -128, 40, 140, 270, 340, 1), box(Geo(), 'aluminum-cast', -46, -40, 90, 140, 270, 340, 1)]
    outside += [Geo().put(solid(15, 0, 28, O, 13, 28), bits.motor_frame(*spot)) for spot in bits.MOTOR_BOLTS]
    outside.append(Geo().put(solid(27, 0, 26, O, 25, 32), bits.motor_frame(*bits.SHAFT)))
    # Behind, the drive motor's cable comes in through a thick flange.
    c0 = L['motorCable']
    outside.append(box(Geo(), 'aluminum-cast', c0['up'] - 54, c0['up'] + 52, -c0['rear'], -60, c0['left'] - 42, c0['left'] + 38, 8))

    # ------------ The rooms with oil or air
    gears = [prism(SEAM, 131 + w, JOINT + 5, 10), solid(89.5, 104 + w, 152, c), prism(SEAM, JOINT, 194 - w, 10), solid(112.5, 139.5, 194 - w, f), solid(132, 134 + w - 8, 236), carve(Geo(), 'aluminum-cast', [solid(88, 150, 211, c), solid(88, 210.9, 229, c, 50)]), solid(42, 221, 236, c)]
    inner = Geo()
    slab(inner, 'aluminum-cast', [Vector(p) for p in TANK_IN], 82, Matrix.Translation((0, 0, 135)), (), 2)
    sump = box(Geo(), 'aluminum-cast', f.x - 124, f.x - 40, -143, 71, 132, 194 - w, 3)
    arm = PAWL['spot']
    tall = Geo()
    slab(tall, 'aluminum-cast', shrink([Vector(p) for p in TANK], 1), 130, Matrix.Translation((0, 0, 110)), (), 0)
    wet = lambda one: _own([v - w for v in one[0]], [v + w for v in one[1]], 0)
    kept = [solid(GENERATOR_ROOM + w, 60, 126 + w), tube_of(70.1, 76, 125, 167), tube_of(35.1, 41, 125, 148),
            tube_of(37.6, 43.5, 104, 142, c), tube_of(30, 43.5, 104, 122, c), tube_of(75.1, 81, 213, 240), tube_of(37.6, 43.5, 215, 240, c), tube_of(43.1, 49, 171, 200, f),
            solid(9, 125, 162, arm), solid(9, 186, 240, arm), solid(15, 186, 201, (f.x - 99.6, 16)), *(wet(one) for one in WATER),
            *(solid(8, 184, 200, f + Vector((104.6 * math.cos(math.radians(a)), 104.6 * math.sin(math.radians(a)), 0))) for a in (77, 127)),  # the oil separator's screws
            # Where the parking rod's cone runs: a wall behind its plate, and the room of the lever.
            box(Geo(), 'aluminum-cast', -112, -72, 50, 104, 199, 240, 0), box(Geo(), 'aluminum-cast', -112, -103, 48, 100, 178, 240, 0),
            *(solid(9.5, 100, 200, (up, front)) for front, up in (*LONG_BOLTS, *SHORT_BOLTS)), *(box(Geo(), 'aluminum-cast', -215, up, front - 9.5, front + 9.5, 100, 200, 0) for front, up in SHORT_BOLTS[-2:])]
    # The counter gear throws oil into the tank through a window, and what runs into the drive motor's room gets out through a hole low in its wall.
    # Both are guesses: some such way has to be there.
    oil = [carve(Geo(), 'aluminum-cast', [one], [tall, *kept]) for one in gears] + [window(9, 66, 116), solid(7, 225, 250, (-118, -20))] + [carve(Geo(), 'aluminum-cast', [sump], kept)]
    ears = lambda z0, z1, r, start: [solid(15, z0, z1, (r * math.cos(2 * math.pi * k / 3 + start), r * math.sin(2 * math.pi * k / 3 + start)), None, 20) for k in range(3)]
    hub = [tube_of(60.6, 66, 236, 251), tube_of(36.1, 66, 246, 251), tube_of(36.1, 42, 246, 264)]
    rooms = [prism(BELL_IN, -5, SEAT), solid(GENERATOR_ROOM, SEAT - 6, 126), solid(23, 120, 150), solid(35.2, 133, 150), solid(43.4, 44, 60.5, f), carve(Geo(), 'aluminum-cast', [prism(CORNER, 25 + w + 1, 107, w), solid(46.5, 44, 57, f), solid(46.5, 56, 104, f, 67.5)], [prism(BELL_IN, -9, SEAT + w, -w), solid(GENERATOR_ROOM + w, 60, 126 + w)]), solid(67.5, 103, 134, f, 74.5), solid(74.5, 132, 141, f, 112.5), solid(30, 0, 230, f), solid(43.2, 170, 189.6, f),
             solid(SEALS['left'][2] / 2, 190, 230, f), solid(SEALS['right'][2] / 2, 0, SEALS['right'][0] + SEAL + 1, f), carve(Geo(), 'aluminum-cast', [solid(137, 241.5, 350)], hub), solid(60.4, 230, 246), solid(26.4, 226, 262), solid(38, 122.6, 141, c), solid(38, 217, 237, c), inner, *oil]
    # The lever turns outside the drive motor's wall, and its rod runs along it to the pawl.
    rooms += [solid(27, 163, 199, (-80, 70)), carve(Geo(), 'aluminum-cast', [box(Geo(), 'aluminum-cast', -118, -52, 100, 136.5, 210, 274, 0)], [solid(142, 236, 400)]), box(Geo(), 'aluminum-cast', -104, -76, 57, 80, 186, 232, 2), box(Geo(), 'aluminum-cast', -114, -84, 72, 118, 209, 233, 2)]
    rooms.append(Geo().put(solid(12.6, 19, 60, O, None, 28), bits.motor_frame(*bits.SHAFT)))
    rooms.append(Geo().put(solid(5.3, -10, 60, O, None, 24), bits.motor_frame(*bits.SHAFT)))
    # The room where the cable's three ends are screwed to the windings, wider behind its flange.
    rooms.append(box(Geo(), 'aluminum-cast', c0['up'] - 36, c0['up'] + 36, -c0['rear'] - 20, -100, c0['left'] - 24, c0['left'] + 22, 4))
    rooms.append(box(Geo(), 'aluminum-cast', c0['up'] - 47, c0['up'] + 45, -c0['rear'] + 11, -100, c0['left'] - 35, c0['left'] + 31, 4))
    # What the three plugs close, and the way into the pump's cover.
    rooms += [Geo().put(solid(8.8, 0, long, O, None, 24), toward(at_, way)) for at_, way, long in (((f.x - 2, f.y - 57, 22), (0, 0, 1), 50), ((f.x - 124, f.y + 6, 160), (1, 0, 0), 16), ((160, 34, 208), (1, 0, 0), 24))]
    rooms.append(carve(Geo(), 'aluminum-cast', [prism(LOBE_IN, c0['left'] - 24, 350)], hub))
    rooms += water()
    # Holes for the bolts of the stators come with the ears' rooms.
    outside += ears(SEAT, 124, 134, EARS) + ears(245, 350, 141, 0.5)
    rooms += ears(SEAT - 6, 122, 125, EARS) + ears(268, 345, 133, 0.5)
    away = lambda z0, z1: box(Geo(), 'aluminum-cast', -420, 320, -420, 320, z0, z1, 0)
    front = cast(Geo(), 'aluminum-cast', outside, 60000, [*rooms, away(JOINT, 500)], 1.8, 3)
    rear = cast(Geo(), 'aluminum-cast', outside, 56000, [*rooms, away(-50, JOINT + 0.3), away(COVER, 500)], 1.8, 3)
    cover_out = [*ears(COVER, 350, 141, 0.5), solid(146, COVER, 352, O, 143), solid(143, 350, 368, O, 110), solid(108, 366, 371.8, O, 100), solid(50, 360, 374)] + [solid(11, COVER, 354, (x, y), None, 20) for x, y in rear_bolts()] + [prism(LOBE, COVER, 353), prism(LOBE_IN, 350, 366, -2)]
    for (f0, u0), (f1, u1) in REAR_RIBS:
        a, b = Vector((u0, f0, 0)), Vector((u1, f1, 0))
        cover_out.append(Geo().put(box(Geo(), 'aluminum-cast', -3, (b - a).length + 3, -3.4, 3.4, 352, 373, 1), Matrix.Translation(a) @ Matrix.Rotation(math.atan2(b.y - a.y, b.x - a.x), 4, 'Z')))
    cover_in = [*ears(330, 345, 133, 0.5), solid(137, 330, 350, O, 135), solid(134, 348, 364.5, O, 104), prism(LOBE_IN, 330, 349), prism(LOBE_IN, 348, 361, 4), solid(36.4, 360, 376.5), solid(21, 370, 380)]
    cover = cast(Geo(), 'aluminum-cast', [*cover_out, solid(44, 362, 379)], 22000, [*cover_in, away(200, COVER + 0.3)], 2.0, 3)
    # Liquid gasket where the castings meet, some mm into both: along the seam, and around the tank on top.
    low_, high_ = JOINT - 3, JOINT + 3
    disc = lambda r, z0, z1, spot=O: solid(r, z0, z1, spot, None, 48)
    tank_ = lambda by: slab(Geo(), 'rubber', shrink([Vector(p) for p in TANK_IN], -by), 6 + (by < 1) * 2, Matrix.Translation((0, 0, low_ - (by < 1))), bevel=0.01)
    sump_ = lambda by: box(Geo(), 'rubber', f.x - 124 - by, f.x - 40 + by, -143 - by, 71 + by, low_ - (by < 1), high_ + (by < 1), 0)
    front = Geo().put(front, Matrix.Identity(4))
    carve(front, 'rubber', [prism(SEAM, low_, high_, 4), disc(116, low_, high_, f), tank_(5), sump_(5)], [prism(SEAM, low_ - 1, high_ + 1, 9), disc(112.8, low_ - 1, high_ + 1, f), tank_(0.4), sump_(0.4)])
    ear_ = lambda r, z0, z1: [solid(r, z0, z1, (133 * math.cos(2 * math.pi * k / 3 + 0.5), 133 * math.sin(2 * math.pi * k / 3 + 0.5)), None, 24) for k in range(3)]
    carve(cover, 'rubber', [disc(143.5, COVER - 3, COVER + 3), *ear_(20, COVER - 3, COVER + 3), prism(LOBE_IN, COVER - 2.9, COVER + 2.9, -6)], [disc(137.3, COVER - 4, COVER + 4), *ear_(15.3, COVER - 4, COVER + 4), prism(LOBE_IN, COVER - 4, COVER + 4, -0.4)])
    return tuple(Geo().put(one, T) for one in (front, rear, cover))


# The tank on top that catches the oil, as (up, front), outside and inside.
TANK = [(96, -78), (178, -62), (182, 40), (150, 78), (96, 70)]
TANK_IN = [(102, -70), (172, -56), (176, 36), (146, 72), (102, 64)]


def case_bolts():
    """Their heads look to the engine: the drawing 390218H shows them from there, eight of 50 mm and eight of 35."""
    geo = Geo()
    for spots, z, long in ((LONG_BOLTS, 137, 50), (SHORT_BOLTS, 152, 35)):
        for front, up in spots:
            fastener(geo, at(up, front, z) @ Matrix.Rotation(math.pi, 4, 'X'), 12, 6.5, 10, long, 18)
    return geo


def generator_cover_bolts():
    geo = Geo()
    for front, up in COVER_BOLTS:
        fastener(geo, at(up, front, 62.5) @ Matrix.Rotation(math.pi, 4, 'X'), 10, 5.5, 8, 20, 15)
    return geo


def cover_bolts():
    geo = Geo()
    for x, y in rear_bolts():
        fastener(geo, at(x, y, 354), 10, 5.5, 8, 24, 15)
    return geo


def stator_bolts(r, start, z, length, down):
    geo = Geo()
    for k in range(3):
        a = 2 * math.pi * k / 3 + start
        place = at(r * math.cos(a), r * math.sin(a), z)
        fastener(geo, place if not down else place @ Matrix.Rotation(math.pi, 4, 'X'), 12, 6.5, 8, length, 17)
    return geo


def seal(spot, z, bore, outer, wide):
    geo = Geo()
    ring(geo, 'rubber', bore / 2, outer / 2, z, z + wide, shaft(spot), 48, 1)
    return geo


# ---------------------------------------------------------------- Putting it together


def build():
    begin((0, 0, 0))
    top = 'transaxle'
    node(top, None, (0, 0, 0))
    out = lambda z: [z, 0, 0]

    turning('input-damper', top, O, DAMPER, damper(), out=out(-0.32))
    node('input-damper-bolts', top, at(0, 0, DAMPER - 9).translation, damper_bolts(), out=out(-0.36))
    turning('power-split-carrier', top, O, sum(SPLIT) / 2, input_shaft(), out=out(-0.12))
    for k, (way, gear) in enumerate(S_PLANETS):
        spot = Vector((L['orbit'] * math.cos(way), L['orbit'] * math.sin(way), 0))
        turning(f'power-split-planet-{k + 1}', 'power-split-carrier', spot, sum(SPLIT) / 2, planet(gear, SPLIT, 5.5, -1, spot))
    turning('power-split-sun', top, O, sum(SPLIT) / 2, sun(), out=out(-0.19))
    node('generator-rotor', 'power-split-sun', at(0, 0, 90).translation, generator_rotor(), out=out(-0.02))
    node('generator-stator', top, at(0, 0, 90).translation, stator_one(), out=out(-0.25))
    node('generator-stator-bolts', 'generator-stator', at(0, 0, 77).translation, stator_bolts(MG1['outer'] / 2, EARS, MG1['z'][0], 45, True))
    turning('ring-gear', top, O, 195, compound(), out=out(-0.02))
    turning('motor-sun', top, O, 218, motor_sun(), out=out(0.16))
    node('motor-rotor', 'motor-sun', at(0, 0, 303).translation, rotor(MG2, 0))
    node('motor-stator', top, at(0, 0, 303).translation, stator_two(), out=out(0.32))
    node('motor-stator-bolts', 'motor-stator', at(0, 0, 330).translation, stator_bolts(MG2['outer'] / 2, 0.5, MG2['z'][1], 78, False))
    node('reduction-carrier', top, at(0, 0, 218).translation, reduction_carrier(), out=out(0.08))
    for k, (way, gear) in enumerate(M_PLANETS):
        spot = Vector((L['motorOrbit'] * math.cos(way), L['motorOrbit'] * math.sin(way), 0))
        turning(f'motor-planet-{k + 1}', 'reduction-carrier', spot, sum(MOTOR) / 2, planet(gear, MOTOR, 6.5, -1, spot))

    turning('counter-gear', top, COUNTER, 180, counter(), out=[0.02, 0.1, -0.12])
    m = shaft(FINAL, MIDDLE).translation
    turning('differential', top, FINAL, MIDDLE, final_gear(), out=[0.02, -0.06, -0.24])
    gears = differential_gears()
    for side in ('upper', 'lower'):
        name = f'differential-pinion-{side}'
        node(name, 'differential', m)
        node(f'look-{name}', name, m, gears[name])
    for side, x in (('left', 0.1), ('right', -0.1)):
        name = f'side-gear-{side}'
        node(name, top, m, out=[0.02 + x, -0.06, -0.24])
        node(f'look-{name}', name, m, gears[name])

    b = BEARINGS
    ball_bearing('bearing-generator-right', top, O, b['generator'][0], 32, 58, 13, 9)
    ball_bearing('bearing-generator-left', top, O, b['generator'][1], 34, 70, 14, 9)
    ball_bearing('bearing-ring-right', top, O, b['ring'][0], 115, 140, 13, 22)
    ball_bearing('bearing-ring-left', top, O, b['ring'][1], 124.8, 150, 13, 22)
    ball_bearing('bearing-motor-right', top, O, b['motor'][0], 34.8, 72, 14, 9)
    ball_bearing('bearing-motor-left', top, O, b['motor'][1], 40, 72, 12, 10)
    ball_bearing('bearing-counter-right', top, COUNTER, b['counter'][0], 30, 75, 17, 8)
    ball_bearing('bearing-counter-left', top, COUNTER, b['counter'][1], 34, 75, 17, 8)
    taper_bearing('bearing-differential-right', top, b['final'][0], -1)
    taper_bearing('bearing-differential-left', top, b['final'][1], 1)

    one, two, r = pump_rotors()
    turning('oil-pump-shaft', top, O, 300, pump_shaft(), out=out(0.42))
    turning('oil-pump-rotor-inner', 'oil-pump-shaft', O, 389, one, out=out(0.03))
    turning('oil-pump-rotor-outer', top, Vector((PUMP['e'], 0, 0)), 389, two, out=out(0.48))
    node('oil-pump-cover', top, at(0, 0, 385).translation, pump_cover(r), out=out(0.55))
    turning('parking-pawl', top, PAWL['spot'], 175, pawl(), out=[0, -0.1, 0.1])
    node('parking-pawl-shaft', top, shaft(PAWL['spot'], 175).translation, lathe(Geo(), STEEL, [(4.5, 150), (5, 150.5), (5, 199), (4.5, 199.5)], shaft(PAWL['spot']), 20), out=[0, -0.1, 0.1])

    front, rear, cover = case()
    node('transaxle-housing', top, at(0, 0, 80).translation, front, out=out(-0.55))
    node('transaxle-generator-cover', top, at(0, 0, 60).translation, generator_cover(), out=out(-0.45))
    node('transaxle-generator-cover-bolts', top, at(0, 0, 62).translation, generator_cover_bolts(), out=out(-0.5))
    node('transaxle-case', top, at(0, 0, 250).translation, rear, out=out(0.7))
    node('transaxle-rear-cover', top, at(0, 0, 360).translation, cover, out=out(0.95))
    node('transaxle-case-bolts', top, at(0, 0, 137).translation, case_bolts(), out=out(-0.62))
    node('transaxle-cover-bolts', top, at(0, 0, 354).translation, cover_bolts(), out=out(1.02))
    node('input-shaft-seal', top, at(0, 0, 53).translation, seal(O, 50, 26.4, 45, 7), out=out(-0.4))
    for side, way in (('right', -0.6), ('left', 0.75)):
        z, bore, outer = SEALS[side]
        node(f'differential-seal-{side}', top, shaft(FINAL, z + SEAL / 2).translation, seal(FINAL, z, bore, outer + 2, SEAL), out=out(way))

    part('transaxle-coolant-cover-lower', top, (LOWER['plug'][0], LOWER['at'], LOWER['plug'][1]), cover_lower(), out=[0, -0.12, 0])
    part('transaxle-coolant-cover-generator', top, PIPES['in'], cover_front(FRONT, FRONT_ROOM, FRONT_BOLTS, 345, ('in', 'to-motor')), out=[0, 0, 0.12])
    part('transaxle-coolant-cover-motor', top, PIPES['out'], cover_front(SIDE, SIDE_ROOM, SIDE_BOLTS, 349, ('from-generator', 'out')), out=[0, 0, 0.12])
    bolts('transaxle-coolant-cover-lower-bolt', top, [(x, LOWER['at'] - 7, z) for x, z in LOWER['bolts']], (0, -1, 0), 'bolt-9155180820', way=[0, -0.16, 0])
    bolts('transaxle-coolant-cover-generator-bolt', top, [(x, y, 345) for x, y in FRONT_BOLTS], (0, 0, 1), 'bolt-9155180820', way=[0, 0, 0.2])
    bolts('transaxle-coolant-cover-motor-bolt', top, [(x, y, 349) for x, y in SIDE_BOLTS], (0, 0, 1), 'bolt-9155180820', way=[0, 0, 0.2])
    bits.add(HERE_, top)


MEANT = [
    *bits.MEANT,
    # Pressed or splined into each other, or bolts in their threads.
    ('look-power-split-carrier', 'look-power-split-planet-'), ('reduction-carrier', 'look-motor-planet-'), ('look-power-split-sun', 'generator-rotor'), ('look-motor-sun', 'motor-rotor'),
    ('bearing-', 'look-'), ('bearing-', 'transaxle-'), ('transaxle-', 'transaxle-'), ('-stator-bolts', ''), ('generator-stator', 'generator-stator-bolts'), ('motor-stator', 'motor-stator-bolts'),
    ('generator-stator-bolts', 'transaxle-'), ('motor-stator-bolts', 'transaxle-'), ('look-input-damper', 'input-damper-bolts'), ('look-input-damper', 'look-power-split-carrier'),
    ('input-shaft-seal', ''), ('differential-seal-', ''), ('look-differential', 'look-differential-pinion-'), ('parking-pawl-shaft', 'transaxle-'), ('parking-pawl-shaft', 'look-parking-pawl'), ('reduction-carrier', 'transaxle-'), ('oil-pump-cover', 'transaxle-'),
    ('look-oil-pump-shaft', 'look-oil-pump-rotor-inner'), ('look-oil-pump-shaft', 'look-power-split-carrier'), ('bearing-', 'generator-rotor'), ('bearing-', 'motor-rotor'), ('bearing-', 'reduction-carrier'),
]

_steps = lambda joint, whole, n: [{joint: whole * k / n} for k in range(n)]
# Each gear pair once through a whole tooth, and the parts that aren't round once around.
CYCLES = {
    'rolling, engine off: a tooth of the ring gear': _steps('ring-gear-turn', 360 / 54, 9),
    'engine running, car standing: a tooth of the power split': _steps('power-split-carrier-turn', 360 / 108, 9),
    'in a bend: one wheel turns, the case stands': [{'differential-turn': 0, 'side-gear-left-turn': 360 / 14 * k / 8} for k in range(8)],
    'once around': _steps('ring-gear-turn', 360, 8) + _steps('power-split-carrier-turn', 360, 8),
}

if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'transaxle.glb'))
