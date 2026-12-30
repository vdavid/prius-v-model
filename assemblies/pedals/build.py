"""
What the driver's feet work in a Prius Plus (ZVW40, left-hand drive): brake pedal, accelerator, and the parking brake's pedal with its
front cable and the equalizer that shares the pull between both rear cables.

    blender/make.sh pedals

In the car's millimeters: x to its left, y up from the ground, z to the front from between the axles. The brake pedal is built around the
booster's rod (assemblies/bay-electrics-and-fluids), whose eye its pin goes through: move the booster, and EYE moves along.
"""
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
import bay
from details import has, raised, rib, sticker, weld
from bay import bolts, drum, part, pillow, plug, screwed, stack, tab, toward
from kit import Geo, begin, box, circle, fillet, finish, flex, frame, lathe, loft, node, rect, revolve, size, slab, spline, tube

BLACK, GRAIN, SHEET, DARK, ZINC = 'plastic-black', 'plastic-black-grained', 'steel-galvanized', 'paint-black', 'steel-zinc-plated'
CAR = Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # bay.py's helpers draw in the car's axes here
LEFT, UP, FRONT = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def side(x):
    """A frame for a sheet that stands along the car: its x is to the front, its y up, and it's drawn from x to the car's right."""
    return frame((x, 0, 0), (0, 0, 1), (0, 1, 0))


def ribbon(points, wide):
    """An outline around a line in (front, up), as wide as `wide` says along it."""
    line = spline([Vector((a, b, 0)) for a, b in points], 12)
    left, right = [], []
    for i, p in enumerate(line):
        way = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        w = wide(i / (len(line) - 1)) / 2
        left.append((p.x - way.y * w, p.y + way.x * w))
        right.append((p.x + way.y * w, p.y - way.x * w))
    return [Vector(p) for p in left + right[::-1]]


def coil(a, b, radius, wire, turns, hook=9):
    """A tension spring from `a` to `b`, with a straight hook at each end."""
    a, b = Vector(a), Vector(b)
    way = (b - a).normalized()
    s = way.orthogonal().normalized()
    u = way.cross(s)
    start, long = a + way * hook, (b - a).length - 2 * hook
    points = [a, a + way * (hook - 2)]
    points += [start + way * long * k / (turns * 8) + (s * math.cos(math.pi * k / 4) + u * math.sin(math.pi * k / 4)) * radius for k in range(turns * 8 + 1)]
    return tube(Geo(), 'steel-bare', [*points, b - way * (hook - 2), b], wire, 4, 6)


# ---------------------------------------------------------------- Brake pedal

EYE = size((356, 767, 1117), 'guessed', 'the booster rod\'s eye, as its model has it: ± 50 in the car')
PIVOT = size(Vector((356, 850, 1131)), 'guessed', 'above the eye. The lever ratio of 4.4 follows from it: typical for a pedal with a booster')
PAD = size(Vector((345, 545, 925)), 'guessed', 'inside the frame\'s range: 330 ± 50, 480 ± 60, 900 ± 70')
WALL = size(1193, 'guessed', 'the booster\'s nuts press here')
PAD_WAY = Vector((0, 0.47, -0.88)).normalized()  # what the foot presses against looks up and to the rear
BRAKE_LINE = [(1138, 866), (1131, 850), (1117, 767), (1085, 688), (1030, 622), (970, 572), (936, 550)]


def bracket():
    """Two walls that stand on the booster's studs, and a roof with an ear for the bolt into the cowl."""
    g = Geo()
    f = toward((356, 767, WALL), (0, 0, -1), (1, 0, 0))
    # Two feet on each side, around the booster's neck, with a waist between them.
    half = [(22, -40), (27, -58), (56, -60), (61, -38), (58, -18), (47, 0), (58, 18), (61, 38), (56, 58), (27, 60), (22, 44)]
    base = fillet([*half, *((-x, y) for x, y in reversed(half))], 7, 3)
    slab(g, SHEET, base, 2.6, f, [circle(0, 0, 30, 28), *(circle(x, y, 4.6, 12) for x in (-38, 38) for y in (-38, 38))], 0.5)
    # It's a deep channel, open to the foot: two walls that lean over the feet, and a web between them on the front and top. Off photos of three used ones.
    rear = [(1040, 904), (1066, 886), (1092, 860), (1104, 834), (1110, 806), (1128, 776), (1156, 744), (1176, 722)]
    ahead = [(1191, 724), (1191, 838), (1176, 862), (1150, 890), (1116, 906), (1066, 912), (1036, 912)]
    wall = fillet([*rear, *ahead], [3, 14, 20, 20, 24, 24, 20, 4, 6, 14, 20, 24, 20, 8, 3], 4)
    for x in (328, 386.4):
        slab(g, SHEET, wall, 2.4, side(x), [circle(PIVOT.z, PIVOT.y, 6.2, 16), circle(1166, 790, 12, 18), circle(1078, 894, 5, 14)], 0.5)
    web = spline([Vector((0, y, z)) for z, y in ((1191, 838), (1176, 863), (1150, 891), (1116, 907.4), (1066, 913.4), (1020, 913))], 7)
    rings = []
    for i, p in enumerate(web):
        way = (web[min(i + 1, len(web) - 1)] - web[max(i - 1, 0)]).normalized()
        out = Vector((0, -way.z, way.y))
        out = out if out.y > 0 or out.z > 0 else -out
        # Its corners are round, and its end is a narrower tongue.
        wide = 30.7 if p.z > 1050 else 30.7 - 9 * ((1050 - p.z) / 30) ** 2
        rings.append([Vector((356.9 + x, p.y, p.z)) + out * d for x, d in ((-wide, -3), (-wide + 1.6, 0.4), (-wide + 5, 2.4), (wide - 5, 2.4), (wide - 1.6, 0.4), (wide, -3), (wide - 2.4, -3), (wide - 5, 0), (-wide + 5, 0), (-wide + 2.4, -3))])
    loft(g, SHEET, rings)
    # Beads: one along the web, one on each foot.
    bead = web[4:-8]
    loft(g, SHEET, [[Vector((356.9 + x, p.y, p.z)) + Vector((0, 0.7, 0.7)) * d for x, d in ((-7, 2.6), (-4, 5), (4, 5), (7, 2.6))] for p in bead])
    # The walls' free edges are turned outward. On the left the stroke sensor needs the room.
    for x, s, edges in ((328, -1, (rear,)), (386.4, 1, (rear[:2], rear[5:]))):
        for edge in edges:
            line = spline([Vector((x - (2.4 if s < 0 else 0), y, z)) for z, y in edge], 8)
            loft(g, SHEET, [[p, p + LEFT * s * 7, p + LEFT * s * 7 + FRONT * 2, p + FRONT * 2] for p in line])
    for y in (709, 825):
        for x in (320, 392):
            g.put(rib(Geo(), SHEET, toward((x, y, WALL - 2.6), (0, 0, -1), LEFT), (-7, 0), (7, 0), 2, 6), Matrix.Identity(4))
    box(shape := Geo(), SHEET, 327, 386, 728, 730.4, 1172, 1190, 0.5)
    g.put(shape, Matrix.Identity(4))
    has(g, 'pressing', 'beads', 'flange', 'holes', 'weld')
    # The axle that the pedal turns on.
    lathe(g, ZINC, [(0.01, 0), (9, 0), (9, 5), (6, 5), (6, 68), (8.5, 68), (8.5, 74), (0.01, 74)], toward((394, PIVOT.y, PIVOT.z), -LEFT), 18)
    # Two studs for the stroke sensor.
    for y, z in SENSOR_HOLES:
        lathe(g, ZINC, [(3, 0), (3, 19), (2.4, 20)], toward((388, y, z), LEFT), 10)
    # The tab that the stop lamp switch sits in, and the one for the spring.
    slab(g, SHEET, fillet([(-40, -13), (14, -13), (14, 13), (-40, 13)], 4, 2), 2.4, frame((356, SWITCH.y, SWITCH.z), (1, 0, 0), (0, 0.94, 0.34)), [circle(0, 0, 6.3, 14)], 0.5)
    slab(g, SHEET, fillet([(1098, 868), (1040, 866), (1040, 850), (1070, 850), (1100, 838)], 4, 2), 2.4, side(328), [circle(1047, 858, 3, 10)], 0.4)
    return g


SENSOR_HOLES = ((886, 1108), (822, 1156))
SWITCH = Vector((356, 816, 1096))


def brake_pedal():
    """An arm of pressed steel with a turned rim, on a sleeve, with the plate that the pad is pulled over."""
    g = Geo()
    line = ribbon(BRAKE_LINE, lambda t: 30 - 8 * t)
    slab(g, DARK, line, 5, side(358.5), [circle(EYE[2], EYE[1], 5.1, 14)], 0.6)
    # The rim makes it stiff. It leaves the first 100 mm free, where the rod's fork reaches around the arm.
    low = [(1100, 716), (1085, 688), (1030, 622), (970, 572), (940, 552)]
    outer = ribbon(low, lambda t: 25 - 3 * t)
    inner = ribbon(low, lambda t: 20 - 3 * t)
    n = len(outer) // 2
    for a, b in ((outer[:n], inner[:n]), (outer[n:], inner[n:])):
        slab(g, DARK, [*a, *b[::-1]], 17, side(364.5), (), 0.6)
    drum(g, ZINC, (381, PIVOT.y, PIVOT.z), -LEFT, 11, 50)
    place = toward(PAD - PAD_WAY * 11, PAD_WAY, LEFT)
    slab(g, DARK, fillet([(-36, -20), (36, -20), (36, 20), (-36, 20)], 6, 3), 3, place, (), 0.6)
    # From the arm's plane over to the pad's middle.
    loft(g, DARK, [[Vector((x0, y, z)) + Vector((dx, dy, 0)) for dx, dy in ((-3, -9), (3, -9), (3, 9), (-3, 9))] for x0, y, z in ((356, 566, 962), (349, 552, 940), (347, 545, 934))])
    slab(g, DARK, fillet([(1092, 836), (1092, 802), (1112, 800), (1122, 836)], 4, 2), 3, side(357.5), (), 0.5)
    slab(g, DARK, fillet([(1098, 742), (1078, 740), (1076, 726), (1100, 722)], 4, 2), 3, side(350), [circle(1083, 733, 2.6, 10)], 0.4)
    return has(g, 'pressing', 'flange', 'holes', 'weld')


def brake_pad():
    """The rubber, with its herringbone."""
    place = toward(PAD - PAD_WAY * 12, PAD_WAY, LEFT)
    g = pillow(Geo(), 'rubber', place, fillet([(-42, -27), (42, -27), (42, 24), (36, 28), (-36, 28), (-42, 24)], 6, 3), 0, 12, 4, 2)
    for row in range(-3, 4):
        for k in range(6):
            a, b = -34 + 11.6 * k, -34 + 11.6 * (k + 1)
            lift = 4 if k % 2 else -4
            y = row * 6.4
            loft(g, 'rubber', [[place @ Vector((x, yy + dy, zz)) for dy, zz in ((-1.4, 11), (1.4, 11), (0.9, 13.4), (-0.9, 13.4))] for x, yy in ((a, y - lift / 2), (b, y + lift / 2))])
    return has(g, 'ribs')


def rod_pin():
    return lathe(Geo(), ZINC, [(0.01, 0), (6.5, 0), (6.5, 2.4), (4, 2.6), (4, 29), (3.2, 30), (0.01, 30)], toward((371, EYE[1], EYE[2]), -LEFT), 16)


def rod_pin_clip():
    x, y, z = 343.4, EYE[1], EYE[2]
    return has(tube(Geo(), 'steel-bare', [(x, y + 13, z - 2), (x, y + 4, z), (x, y - 7, z), (x - 1, y - 11, z + 3), (x - 1, y - 7, z + 6), (x - 5.4, y, z + 5), (x - 1, y + 8, z + 6)], 0.8, 2, 6), 'clips')


def stroke_sensor():
    """89510-47050: a white body on two ears, with its connector. Its lever has the pedal's own axis."""
    g = Geo()
    a, b = (Vector((388.9, y, z)) for y, z in SENSOR_HOLES)
    mid = Vector((388.9, PIVOT.y, PIVOT.z))
    along = (a - b).normalized()
    f = toward(mid, LEFT, along)
    # A white frame with an ear at each end. The ears are deep, with a steel sleeve in each slot.
    slab(g, 'plastic-white', fillet([(-40, -10), (-22, -15), (22, -15), (40, -10), (40, 10), (22, 16), (-22, 16), (-40, 10)], 5, 3), 5, f, (), 0.8)
    for x in ((a - mid).dot(along), (b - mid).dot(along)):
        slot = rect(x - 6.6, x + 6.6, -4.4, 4.4, 4.3, 5)
        slab(g, 'plastic-white', rect(x - 14, x + 14, -11.5, 11.5, 9, 6), 6.6, f, [slot], 0.8)
        slab(g, 'steel-galvanized', slot, 6.8, f, [rect(x - 5, x + 5, -3.4, 3.4, 3.3, 5)], 0.2)
    # On it the black housing, D-shaped, with the plug on its flat side, and a white lid with a rim.
    shape = lambda r, flat: [Vector((r * math.cos(math.radians(t)), r * math.sin(math.radians(t)))) for t in range(0, 181, 12)] + [Vector((-r, flat + 5)), Vector((-r + 5, flat)), Vector((r - 5, flat)), Vector((r, flat + 5))]
    pillow(g, BLACK, f, shape(21.5, -25), 5, 17, 1)
    pillow(g, 'plastic-white', f, shape(22.4, -24), 17, 23, 3)
    slab(g, BLACK, rect(-23.5, -20, 2, 9), 13, f @ Matrix.Translation((0, 0, 5)), (), 0.5)
    # The little socket beside it, for the pin that holds the lever while the sensor is fitted.
    slab(g, 'plastic-white', rect(-36, -25, -22, -9, 2, 3), 13, f, [rect(-33.5, -27.5, -19, -12, 1, 2)], 0.6)
    down = f.to_3x3() @ Vector((0, -1, 0))
    raised(g, 'plastic-gray', f @ Matrix.Translation((0, 6, 22.9)) @ Matrix.Rotation(math.pi, 4, 'Z'), 'B', 12, 0.3)
    raised(g, 'plastic-gray', f @ Matrix.Translation((0, -14, 22.9)) @ Matrix.Rotation(math.pi, 4, 'Z'), '89510', 5, 0.3)
    raised(g, 'plastic-gray', f @ Matrix.Translation((0, -8, 22.9)) @ Matrix.Rotation(math.pi, 4, 'Z'), '-47050', 5, 0.3)
    has(g, 'molding', 'letters', 'holes')
    return plug(g, mid + LEFT * 11 + down * 24, down, LEFT, 22, 16, 30, 4)


def stroke_lever():
    """The black lever that a pin on the pedal takes along. It turns within the body's rear."""
    g = drum(Geo(), BLACK, (381.4, PIVOT.y, PIVOT.z), LEFT, 7, 5)
    slab(g, BLACK, fillet([(1125, 852), (1137, 852), (1128, 814), (1118, 814)], 2, 2), 2, side(383.4), (), 0.3)
    return has(g, 'molding', 'shape')


def stop_switch():
    """84340: it's screwed into the bracket, and its plunger rests on the pedal's plate."""
    way = Vector((0, -0.34, 0.94)).normalized()
    g = drum(Geo(), 'plastic-white', SWITCH - way * 22, way, 11, 20)
    lathe(g, 'plastic-white', [(6, 0), (6, 13)], toward(SWITCH - way * 3, way), 16)
    for k in range(6):
        revolve(g, 'plastic-white', [(5.8, 2 * k), (6.2, 0.6 + 2 * k), (5.8, 1.2 + 2 * k)], toward(SWITCH - way * 3, way), 16)
    raised(g, 'plastic-white', toward(SWITCH - way * 12 + LEFT * 10.7, LEFT, way), '84340', 4, 0.5)
    has(g, 'molding', 'letters', 'shape')
    lathe(g, 'steel-bare', [(2.4, 0), (2.4, 7), (1.6, 8)], toward(SWITCH + way * 9, way), 10)
    return plug(g, SWITCH - way * 21, -way, UP, 20, 14, 26, 4, mat='plastic-white')


# ---------------------------------------------------------------- Accelerator

GAS = size(Vector((224, 566, 1052)), 'guessed', 'the axis that it turns around, right of the brake pedal')
GAS_PAD = size(Vector((222, 440, 925)), 'guessed', 'inside the frame\'s range: 230 ± 60, 440 ± 70, 920 ± 80')
GAS_BOLTS = [(268, 612, 1092), (184, 536, 1092)]


def gas_body():
    """78110-47100: a black box with a star of ribs, five bolts through its lid, a plug on top, and two ears for its bolts."""
    g = Geo()
    f = side(246)
    # Off a photo seen square on, in (front, up): lobes for the screws, and a waist where the arm comes out.
    edge = [(1065, 621), (1048, 624), (1022, 621), (1010, 604), (1004, 590), (1010, 576), (1006, 562), (1030, 540), (1036, 520), (1062, 518), (1068, 546), (1074, 568), (1074, 606)]
    outline = fillet(edge, [8, 6, 12, 8, 9, 8, 8, 8, 8, 4, 10, 8, 14], 4)
    slab(g, BLACK, outline, 41, f, (), 2)
    middle = Vector((1042, 574))
    grown = lambda k: [middle + (Vector((z, y)) - middle) * k for z, y in outline]
    slab(g, BLACK, grown(0.965), 3, side(248.8), (), 0.8)
    slab(g, BLACK, grown(1.03), 2.4, side(246.2), (), 0.6)
    # A wheel of eight ribs in a round dish, where the arm's axle ends.
    revolve(g, BLACK, [(15.5, 2.6), (18, 2.6), (18, 4), (17, 4.4), (15.5, 4.2)], toward((246, GAS.y, GAS.z), LEFT), 32)
    for k in range(8):
        slab(g, BLACK, rect(-1.1, 1.1, 5, 15.8), 1.6, side(250.4) @ Matrix.Translation((GAS.z, GAS.y, 0)) @ Matrix.Rotation(math.tau * k / 8, 4, 'Z'), (), 0.2)
    revolve(g, BLACK, [(3, 2.6), (6, 2.6), (6, 4.6), (3, 4.6)], toward((246, GAS.y, GAS.z), LEFT), 20)
    for z, y in ((1057, 616), (1019, 611), (1015, 572), (1052, 530)):
        drum(g, BLACK, (248.2, y, z), LEFT, 7.2, 1.8)
        lathe(g, ZINC, [(5, 0), (5, 1.6), (4.2, 2.6), (2, 2.6), (1.6, 1.4), (0.01, 1.4)], toward((249.8, y, z), LEFT), 18)
    raised(g, BLACK, toward((249, 592, 1040), LEFT, -FRONT), '>PBT<', 5, 0.5)
    # Its back: a flange against the wall, with an ear up on the left and one down on the right.
    slab(g, BLACK, fillet([(1066, 532), (1066, 612), (1086, 606), (1086, 540)], 3, 2), 36, side(244), (), 1)
    slab(g, BLACK, fillet([(204, 522), (172, 522), (172, 549), (202, 562), (206, 620), (252, 626), (281, 624), (281, 600), (250, 588), (246, 522)], 8, 4), 7, frame((0, 0, 1085), LEFT, UP), [circle(x, y, 5, 16) for x, y, _ in GAS_BOLTS], 0.8)
    has(g, 'molding', 'letters', 'bosses')
    plug(g, (224, 620, 1040), UP, LEFT, 24, 17, 24, 6, wire=1.4)
    return g


def gas_pedal():
    """The arm leaves the box below, bends to the rear, and ends in the long ribbed pad."""
    g = Geo()
    line = [(1056, 562), (1040, 512), (1000, 484), (964, 470), (944, 452)]
    slab(g, BLACK, ribbon(line, lambda t: 24 - 3 * t), 14, side(231), (), 1.5)
    # It gets deep behind the pad, like a fin.
    slab(g, BLACK, fillet([(962, 494), (890, 398), (900, 380), (930, 384), (962, 424), (998, 474)], 5, 3), 9, side(228.5), (), 1.2)
    drum(g, BLACK, (243, GAS.y, GAS.z), -LEFT, 11, 38)
    f = toward(GAS_PAD, Vector((0, 0.62, -0.78)), LEFT)
    outline = fillet([(-20, -66), (20, -66), (26, -52), (26, 54), (18, 66), (-18, 66), (-26, 54), (-26, -52)], 6, 3)
    pillow(g, GRAIN, f, outline, -14, 0, 3, 3)
    for k in range(6):
        x = -17.5 + 7 * k
        slab(g, 'rubber', rect(x - 1.6, x + 1.6, -56 + abs(x) * 0.4, 56 - abs(x) * 0.4, 1.4, 2), 1.8, f, (), 0.4)
    return has(g, 'molding', 'ribs', 'shape')


# ---------------------------------------------------------------- Parking brake

FOOT = size(Vector((560, 640, 1000)), 'guessed', 'the axis of the parking brake\'s pedal, on the wall beside the driver\'s left foot')
FOOT_PAD = size(Vector((552, 505, 915)), 'guessed', 'inside the frame\'s range: 550 ± 70, 520 ± 80, 930 ± 80')
PULL = size(28.6, 'guessed', 'how far from the axis the cable hooks in: 30 degrees pull the 15 mm that the shoes\' levers need')
HOOK = FOOT + FRONT * PULL
EQUALIZER = size(Vector((0, 338, 10)), 'measured', 'on the tunnel, under the plate between the seats, as a Prius v without its console shows. Along the car it follows from the rear cables\' published lengths and their way under the car: ± 30')
CABLE = [Vector(p) for p in ((560, 548, 1028.6), (560, 505, 1028), (557, 430, 1006), (546, 345, 955), (520, 290, 890), (470, 262, 800), (380, 250, 705), (290, 252, 630), (190, 272, 565), (100, 312, 490), (24, 338, 400), (0, 338, 320), (0, 338, 157))]


def foot_bracket():
    """Two sheets around the pedal's axis, bolted to the wall on the left, with a toothed arc that holds the pedal."""
    g = Geo()
    inner = fillet([(960, 700), (1040, 704), (1052, 640), (1046, 556), (1012, 552), (990, 600), (956, 640)], [10, 10, 16, 6, 10, 14, 12], 4)
    for x in (541, 580):
        slab(g, DARK, inner, 2.4, side(x), [circle(FOOT.z, FOOT.y, 6.2, 16), circle(1022, 672, 9, 16)], 0.5)
    slab(g, DARK, fillet([(541, 700), (578, 700), (578, 660), (541, 660)], 4, 2), 2.4, frame((0, 0, 1040), (1, 0, 0), (0, 1, 0)), (), 0.4)
    # What the cable's end sits in.
    slab(g, DARK, fillet([(538, 1012), (582, 1012), (582, 1046), (538, 1046)], 4, 2), 2.6, toward((0, 552, 0), UP, LEFT) @ Matrix.Diagonal((1, -1, 1, 1)), [circle(560, 1028.6, 7, 14)], 0.4)
    for y, z in ((716, 984), (548, 1004)):
        slab(g, DARK, fillet([(-15, -20), (15, -20), (15, 20), (-15, 20)], 7, 3), 2.6, toward((590, y, z), LEFT, FRONT), [circle(0, 0, 4.6, 12)], 0.5)
        box(shape := Geo(), DARK, 577, 592, *((y - 19, y - 9) if y > 600 else (y + 9, y + 19)), z - 10, z + 10, 1)
        g.put(shape, Matrix.Identity(4))
    slab(g, DARK, fillet([(-16, -18), (16, -18), (16, 18), (-16, 18)], 7, 3), 2.6, toward((560, 706, 1062), FRONT, LEFT), [circle(0, 0, 4.6, 12)], 0.5)
    box(shape := Geo(), DARK, 548, 572, 689, 696, 1036, 1064, 1)
    g.put(shape, Matrix.Identity(4))
    lathe(g, ZINC, [(0.01, 0), (8, 0), (8, 4), (6, 4), (6, 48), (8, 48), (8, 51), (0.01, 51)], toward((586, FOOT.y, FOOT.z), -LEFT), 18)
    # The arc's teeth: the pawl on the pedal drops into them.
    arc = []
    for k in range(25):
        t = math.radians(118 + 2 * k)
        for r, dt in ((58, 0), (54, 0.9)):
            arc.append((FOOT.z + r * math.cos(t + math.radians(dt)), FOOT.y + r * math.sin(t + math.radians(dt))))
    arc += [(FOOT.z + 44 * math.cos(math.radians(168 - 5 * k)), FOOT.y + 44 * math.sin(math.radians(168 - 5 * k))) for k in range(11)]
    slab(g, 'steel-bare', arc, 3, side(577), (), 0.2)
    return has(g, 'pressing', 'holes', 'flange', 'weld', 'teeth')


def foot_pedal():
    g = Geo()
    line = [(FOOT.z, FOOT.y), (982, 590), (950, 540), (922, 512)]
    slab(g, DARK, ribbon(line, lambda t: 26 - 5 * t), 4, side(562), (), 0.6)
    drum(g, ZINC, (574, FOOT.y, FOOT.z), -LEFT, 11, 28)
    slab(g, DARK, fillet([(FOOT.z - 14, FOOT.y - 12), (HOOK.z + 9, HOOK.y - 9), (HOOK.z + 9, HOOK.y + 9), (FOOT.z - 14, FOOT.y + 14)], 6, 3), 4, side(556), [circle(HOOK.z, HOOK.y, 4.2, 12)], 0.6)
    f = toward(FOOT_PAD - Vector((0, 0.55, -0.83)) * 8, (0, 0.55, -0.83), LEFT)
    slab(g, DARK, fillet([(-24, -17), (24, -17), (24, 17), (-24, 17)], 5, 3), 3, f, (), 0.5)
    loft(g, DARK, [[Vector(c) + Vector((dx, dy, 0)) for dx, dy in ((-2.5, -8), (2.5, -8), (2.5, 8), (-2.5, 8))] for c in ((560, 522, 934), (555, 508, 921))])
    # The pawl.
    slab(g, 'steel-bare', fillet([(963, 652), (945, 664), (940, 660), (956, 640)], 2, 2), 3, side(572), (), 0.4)
    return has(g, 'pressing', 'holes', 'flange', 'weld')


def foot_pad():
    f = toward(FOOT_PAD - Vector((0, 0.55, -0.83)) * 9, (0, 0.55, -0.83), LEFT)
    g = pillow(Geo(), 'rubber', f, fillet([(-28, -20), (28, -20), (28, 20), (-28, 20)], 6, 3), 0, 9, 3, 2)
    for k in range(5):
        y = -13 + 6.5 * k
        slab(g, 'rubber', rect(-22, 22, y - 1.3, y + 1.3, 1, 2), 1.6, f @ Matrix.Translation((0, 0, 9)), (), 0.3)
    return has(g, 'ribs')


def foot_switch():
    g = Geo()
    box(shape := Geo(), 'plastic-white', 546, 560, 678, 698, 1002, 1026, 1.5)
    g.put(shape, Matrix.Identity(4))
    lathe(g, 'steel-bare', [(2, 0), (2, 7), (1.2, 8)], toward((553, 678, 1012), -UP), 10)
    raised(g, 'plastic-white', toward((560, 689, 1014), LEFT, -FRONT), '84550', 3.6, 0.4)
    return has(plug(g, (553, 688, 1003), (0, 0, -1), UP, 11, 12, 18, 1, mat='plastic-white'), 'molding', 'shape', 'letters')


def front_wire():
    """The cable's own end: a threaded rod through the pedal's lever, held by two nuts."""
    g = lathe(Geo(), ZINC, [(3, -74), (3, 15), (2.4, 16)], toward(HOOK, UP), 12)
    return has(drum(g, ZINC, HOOK - LEFT * 7, LEFT, 4.1, 14), 'machined', 'shape', 'holes')


def adjusting_nut(low, high, wrench):
    return revolve(Geo(), ZINC, [(3.02, low), (wrench / 2, low), (wrench / 2, high), (3.02, high)], toward(HOOK, UP), 6)


def front_cable():
    """The outer tube, with the thick rubber where it passes the feet, and its two end pieces."""
    g = tube(Geo(), 'rubber', CABLE, 4.6, 10, 12)
    line = spline(CABLE, 10)
    tube(g, 'rubber', line[14:40:3], 6.6, 10, 12)
    lathe(g, ZINC, [(6.5, 0), (6.5, 14), (9, 14), (9, 17), (6.5, 17), (6.5, 24)], toward(CABLE[0] - UP * 12, UP), 14)
    lathe(g, ZINC, [(6, 0), (6, 30)], toward(CABLE[-1] + FRONT * 22, -FRONT), 14)
    return has(g, 'machined', 'shape')


def saddle(at, way):
    """A clip that holds the cable to the floor, with its ear."""
    way = Vector(way).normalized()
    across = way.cross(UP).normalized()
    f = frame(at, across, way.cross(across))
    g = revolve(Geo(), SHEET, [(6.7, -8), (8.2, -8), (8.2, 8), (6.7, 8)], toward(at, way), 20)
    end = Vector(at) + across * 24 - UP * 6.6
    tab(g, SHEET, end, UP, -across, 20, 18, 1.8, 8.6)
    return has(g, 'clamp'), end + UP * 1.8


def equalizer():
    """46302: a rod that hooks onto the front cable, and a bridge that both rear cables hang in. It tilts, so both sides get the same pull."""
    g = lathe(Geo(), ZINC, [(3, 0), (3, 64)], toward(EQUALIZER, FRONT), 12)
    slab(g, ZINC, fillet([(-32, -8), (32, -8), (22, 10), (-22, 10)], 4, 3), 3, toward(EQUALIZER + UP * 4, UP, LEFT), [circle(0, 0, 3.4, 12)], 0.5)
    slab(g, ZINC, fillet([(-32, -8), (32, -8), (22, 10), (-22, 10)], 4, 3), 3, toward(EQUALIZER - UP * 7, UP, LEFT), [circle(0, 0, 3.4, 12)], 0.5)
    box(shape := Geo(), ZINC, -30, 30, EQUALIZER.y - 5, EQUALIZER.y + 5, EQUALIZER.z + 6, EQUALIZER.z + 9, 0.5)
    g.put(shape, Matrix.Identity(4))
    # What the front cable's flat end hooks into.
    slab(g, ZINC, fillet([(-9, 0), (9, 0), (9, 26), (-9, 26)], 4, 2), 3, toward(EQUALIZER + FRONT * 62 - UP * 1.5, UP, LEFT) @ Matrix.Diagonal((1, -1, 1, 1)), [circle(0, 14, 4, 12)], 0.4)
    tube(g, 'steel-bare', [EQUALIZER + FRONT * z for z in (76, 100, 140, 175)], 1.6, 10, 8)
    # Both rear cables' own wires, up to where they go into their tubes.
    for x in (-22, 22):
        drum(g, ZINC, EQUALIZER + Vector((x, -2, -2)), UP, 5, 5)
        tube(g, 'steel-bare', [EQUALIZER + Vector((x, 0, z)) for z in (-4, -60, -120, -192)], 1.6, 20, 8)
    return has(g, 'machined', 'holes', 'casting')


def tunnel_bracket():
    """What the front cable's tube ends in, and both rear ones, on the tunnel. Nobody lists it: part of the floor."""
    g = Geo()
    for z, xs in ((EQUALIZER.z + 154, (0,)), (EQUALIZER.z - 164, (-22, 22))):
        wide = 26 + max(xs)
        slab(g, SHEET, fillet([(-wide, 316), (wide, 316), (wide, 352), (-wide, 352)], 6, 3), 2.4, frame((0, 0, z), (1, 0, 0), (0, 1, 0)), [circle(x, 338, 6.2, 14) for x in xs], 0.5)
        box(shape := Geo(), SHEET, -wide, wide, 314, 316.4, z, z + 26, 0.5)
        g.put(shape, Matrix.Identity(4))
    return has(g, 'pressing', 'flange', 'holes')


# ---------------------------------------------------------------- Together

MEANT = [('brake-pedal-pad', 'look-brake-pedal'), ('brake-pedal-pin', 'brake-pedal-bracket$'), ('brake-pedal-pin', 'look-brake-pedal$'), ('brake-pedal-pin', 'brake-pedal-pin'), ('brake-pedal-bracket', 'brake-booster-nut'), ('brake-pedal-bracket', 'look-brake-pedal'), ('brake-stroke-sensor', 'brake-pedal-bracket$'), ('look-brake-stroke-lever', 'brake-stroke-sensor'), ('look-brake-stroke-lever', 'brake-pedal-bracket$'), ('look-brake-stroke-lever', 'look-brake-pedal$'), ('look-brake-pedal$', 'stop-lamp-switch'), ('stop-lamp-switch', 'brake-pedal-bracket'),
         ('look-accelerator-pedal', 'accelerator-body'), ('parking-brake-pedal-pad', 'look-parking-brake-pedal'), ('look-parking-brake-pedal', 'parking-brake-pedal-bracket'), ('look-parking-brake-front-wire', 'parking-brake-'), ('look-parking-brake-front-wire', 'look-parking-brake-'), ('parking-brake-adjusting-nut', ''),
         ('parking-brake-cable-front', 'parking-brake-tunnel-bracket'), ('parking-brake-cable-front', 'parking-brake-pedal-bracket'), ('look-parking-brake-equalizer', 'parking-brake-cable-front'), ('brake-pedal-spring', 'brake-pedal-'), ('brake-pedal-spring', 'look-brake-pedal$'), ('parking-brake-pedal-spring', 'parking-brake-pedal-'), ('parking-brake-pedal-spring', 'look-parking-brake-pedal$'), ('parking-brake-pedal-spring', 'parking-brake-switch$'),
         ('parking-brake-cable-saddle', 'parking-brake-cable'), ('parking-brake-tunnel-bracket', 'parking-brake-cable-rear'), ('parking-brake-cable-clamp', ''), ('parking-brake-switch', 'parking-brake-pedal-bracket')]
CYCLES = {
    'the brake pedal over its whole way': [{'brake-pedal-turn': 2.5 * k} for k in range(9)],
    'the parking brake over its whole way': [{'parking-pedal-turn': 5 * k} for k in range(7)],
    'the accelerator over its whole way': [{'accelerator-pedal-turn': 3 * k} for k in range(6)]
}


def spring(name, a, b, ends, radius, wire, turns, **extras):
    a, b = Vector(a), Vector(b)
    geo = Geo().put(coil(a, b, radius, wire, turns), bay.BAY)
    flex(name, 'pedals', geo, ends, bay.BAY @ a, bay.BAY @ b, straight=True, **extras)


def build():
    begin((0, 0, 0))
    bay.BAY = CAR
    root = 'pedals'
    node(root)
    part('brake-pedal-bracket', root, PIVOT, bracket(), out=[0, 0.05, 0.06])
    part('brake-pedal', root, PIVOT, brake_pedal(), moves=True, out=[0, -0.06, -0.1])
    part('brake-pedal-pad', 'brake-pedal', PAD, brake_pad(), out=[0, 0.02, -0.05])
    part('brake-pedal-pin', 'brake-pedal', EYE)
    part('look-brake-pedal-pin', 'brake-pedal-pin', EYE, rod_pin(), out=[0.07, 0, 0])
    part('brake-pedal-pin-clip', 'brake-pedal-pin', EYE, rod_pin_clip(), out=[-0.05, 0, 0])
    spring('brake-pedal-spring', (326.8, 858, 1047), (348.5, 733, 1083), (root, 'brake-pedal'), 6, 0.9, 16, out=[-0.08, 0, 0])
    part('brake-stroke-sensor', root, PIVOT, stroke_sensor(), out=[0.1, 0, 0])
    part('brake-stroke-lever', root, PIVOT, stroke_lever(), moves=True, out=[0.05, 0, 0])
    bolts('brake-stroke-sensor-nut', root, [(395.9, y, z) for y, z in SENSOR_HOLES], LEFT, 'nut-9415180600', way=[0.14, 0, 0])
    part('stop-lamp-switch', root, SWITCH, stop_switch(), out=[0, 0.03, -0.08])
    bolts('brake-pedal-top-bolt', root, [(356, 915.6, 1062)], UP, 'bolt-9155180820', way=[0, 0.1, 0])

    part('accelerator-body', root, GAS, gas_body(), out=[0, 0, 0.05])
    part('accelerator-pedal', root, GAS, gas_pedal(), moves=True, out=[0, -0.05, -0.06])
    bolts('accelerator-bolt', root, [(x, y, z - 7) for x, y, z in GAS_BOLTS], -FRONT, 'bolt-9155480622', way=[0, 0, -0.08])

    part('parking-brake-pedal-bracket', root, FOOT, foot_bracket(), out=[0.05, 0.03, 0.03])
    part('parking-brake-pedal', root, FOOT, foot_pedal(), moves=True, out=[0, 0, -0.1])
    part('parking-brake-pedal-pad', 'parking-brake-pedal', FOOT_PAD, foot_pad(), out=[0, 0.01, -0.04])
    spring('parking-brake-pedal-spring', (553, 691, 1034), (557, 614, 986), (root, 'parking-brake-pedal'), 6.5, 1.0, 10, out=[-0.06, 0, 0])
    part('parking-brake-switch', root, FOOT, foot_switch(), out=[-0.05, 0.03, 0])
    bolts('parking-brake-pedal-bolt', root, [(588.4, 716, 984), (588.4, 548, 1004)], -LEFT, 'bolt-9167480818', way=[-0.08, 0, 0])
    bolts('parking-brake-pedal-nut', root, [(560, 706, 1062)], -FRONT, 'nut-9415180800', way=[0, 0.02, -0.08])
    part('parking-brake-front-wire', root, HOOK, front_wire(), moves=True)
    for k, (low, high, wrench) in enumerate(((4.4, 12, 11), (12.2, 17.2, 11)), 1):
        part(f'parking-brake-adjusting-nut-{k}', 'parking-brake-front-wire', HOOK + UP * low, moves=False)
        part(f'look-parking-brake-adjusting-nut-{k}', f'parking-brake-adjusting-nut-{k}', HOOK + UP * low, adjusting_nut(low, high, wrench), out=[0, 0.03 * k, 0])
    part('parking-brake-cable-front', root, CABLE[0], front_cable(), out=[0, 0.05, 0])
    line = spline(CABLE, 10)
    for k, i in enumerate((36, 58, 78), 1):
        way = line[i + 1] - line[i - 1]
        g, ear = saddle(line[i], way)
        part(f'parking-brake-cable-saddle-{k}', root, line[i], g, out=[0, 0.09, 0])
        bolts(f'parking-brake-cable-bolt-{k}', root, [ear], UP, 'bolt-9167480818', way=[0, 0.14, 0])
    way = line[48] - line[46]
    part('parking-brake-cable-clamp', root, line[47], box_clamp(line[47], way), out=[0, 0.09, 0])
    part('parking-brake-equalizer', root, EQUALIZER, equalizer(), moves=True, out=[0, 0.08, 0])
    part('parking-brake-tunnel-bracket', root, (0, 316, 20), tunnel_bracket())


def box_clamp(at, way):
    """46411: a plastic block around the front cable."""
    f = toward(at, way, Vector(way).cross(UP))
    g = Geo()
    slab(g, BLACK, fillet([(-10, -11), (10, -11), (10, 9), (-10, 9)], 2, 2), 16, f @ Matrix.Translation((0, 0, -8)), [circle(0, 0, 4.7, 16)], 0.6)
    return has(g, 'clamp')


if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'pedals.glb'))
