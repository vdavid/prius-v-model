"""
The inverter of a Prius Plus (ZVW40) with all that's bolted onto it: lid, control plug, orange cables, coolant ports, tank, and tray.

    blender/make.sh inverter

Two frames, both in mm: the bay's (blender/bay.py), and `INV`, the inverter's own: x to the car's left, y to the rear, z up out of its
lid. It sits tilted forward by 18 degrees, so `INV` leads into the bay. Sizes in it were read off a laser scan of the same casting
(docs/measurements/inverter.md), as places and diameters of features. The scan's surface isn't in here.
"""
import json
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
sys.path.insert(0, HERE)
from bay import LAYOUT, axes, bolts, hose, knurled, neck, part, pillow, spout, stack, tab, toward, vessel
import details as D
import inverter_inside as inside
from kit import Geo, Press, begin, box, carve, cast, circle, fillet, finish, frame, lathe, loft, node, rect, revolve, sheet, shrink, size, slab, spline, tube

TILT = size(18, 'measured', 'the scan of the inverter, laid onto the scan of a bay')
_c, _s = math.cos(math.radians(TILT)), math.sin(math.radians(TILT))
# Rear is -z in the bay, so its y and z turn together around the car's left.
INV = axes((1, 0, 0), (0, _s, -_c), (0, _c, _s), (337, 680, 400))

LID = size([(-144, 72), (-54.5, 69), (43.5, 69), (155, 70), (154, 37.5), (36.5, 34), (-61, 34), (-132.5, -5), (-100, -68.5)], 'measured', 'nine lid bolts')
SEAM = size([(-163, 84), (-44, 107), (56, 107), (174, 84), (180, 15), (157, -97), (91, -122), (6.5, -134), (-120, -133), (-168, -122), (-170, -12)], 'measured', 'eleven bolts between the two castings')
PAN = size([(-150, -117), (-13, -119), (88, -118), (154, -96), (174, 9), (168, 83), (56, 98), (-43, 98), (-149, 86), (-165, -12)], 'measured', 'ten bolts of the lower pan')
PLUG = size([(-8, 89), (-108, 89), (-6, 26), (-111, 26)], 'measured', 'four bolts of the control plug: y and z')
FEET = size([(-191, -114), (27, 120), (191, -18)], 'measured', 'three feet')
TOP, LID_AT, SEAM_AT, PAN_AT, BOTTOM = size((116, 94, -25, -62, -98), 'measured', 'heights: raised cover, lid, seam, pan, underside')
PORT = size({'outer': 16.7, 'right': (-86, -24), 'left': (46, -20.6), 'reach': (-212, 204)}, 'measured')
OVAL = size([(93, 67), (-5, 67)], 'measured', 'the two motor cables: x and z')
ROUND = size((-92, 66), 'measured', 'the cable from the battery')
A = 'aluminum-cast'


def I(x=0, y=0, z=0):
    return Matrix.Translation((x, y, z))


def ball(at, r, h, way=(0, 0, 1), top=None):
    """A closed post for `cast`."""
    return revolve(Geo(), A, [(0, 0), (r, 0), (top or r, h), (0, h)], toward(at, way), 20)


def block(outline, z0, z1, draft=0.0, place=None):
    return pillow(Geo(), A, place or I(), outline, z0, z1, edge=0, draft=draft)


def spoke(x, y, z, high, wide):
    """A web from a bolt's post inward."""
    inner = Vector((-x, -y, 0)).normalized()
    return block(rect(-2, 26, -wide, wide), 0, high, place=frame((x, y, z), inner, Vector((0, 0, 1)).cross(inner)))


FRONT = toward((0, -119, 0), (0, -1, 0), (1, 0, 0))
LEFT = toward((166, 0, 0), (1, 0, 0), (0, -1, 0))
REAR = toward((0, 82, 0), (0, 1, 0), (-1, 0, 0))


WATER = size({'x': (-124, 128), 'y': (-95, 60), 'z': (-18, -9), 'pitch': 14, 'wall': 5}, 'guessed', 'nobody shows it open. Under the power modules, from port to port, with straight ribs between')


def water():
    """The coolant's way through the floor of the upper casting: along both ends, between ribs, and out to both ports."""
    (x0, x1), (y0, y1), (z0, z1) = WATER['x'], WATER['y'], WATER['z']
    out = [block(rect(x0, x0 + 24, y0, y1), z0, z1), block(rect(x1 - 24, x1, y0, y1), z0, z1)]
    n = int((y1 - y0 + WATER['wall']) / WATER['pitch'])
    for k in range(n):
        y = y0 + k * WATER['pitch']
        out.append(block(rect(x0 + 5, x1 - 5, y, y + WATER['pitch'] - WATER['wall']), z0, z1))
    for side, way, room in (('right', -1, x0 + 10), ('left', 1, x1 - 10)):
        y, z = PORT[side]
        turn = Vector((152 * way, y, z))
        up = Vector((room, y, (z0 + z1) / 2)) - turn
        out += [ball(turn - Vector((2 * way, 0, 0)), 6.25, 40, (way, 0, 0)), ball(turn - up * 0.08, 5.6, up.length * 1.1, up)]
    return out


def upper():
    """The upper casting: a box with a raised front, flanges for all plugs, and ribs on its front."""
    base = [(-160, 82), (166, 82), (166, -60), (150, -90), (112, -106), (77, -108), (74, -119), (-138, -119), (-152, -100), (-160, 0)]
    shapes = [
        block(base, SEAM_AT, 80, 3),
        block([(-157, 80), (160, 80), (160, 18), (-157, 18)], 40, LID_AT - 3, 1),
        block([(-156, 30), (-80, 30), (-80, -108), (-140, -108), (-156, -96)], 40, 90, 1.5),
        pillow(Geo(), A, I(), fillet([(-88, 22), (163, 22), (163, -57), (136, -60), (134, -98), (-88, -101)], [8, 12, 16, 10, 14, 8]), 30, TOP, edge=9, draft=2),
        block([(-170, 90), (174, 90), (180, 15), (170, -84), (90, -125), (-124, -128), (-172, -122)], SEAM_AT, SEAM_AT + 6),
        box(Geo(), A, -157, -140, -112, -2, 20, 94, 0)
    ]
    for x, y in SEAM:
        shapes += [ball((x, y, SEAM_AT), 9.5, 9, top=8.5), spoke(x, y, SEAM_AT, 7, 8)]
    for x, z in OVAL:
        shapes.append(block(fillet([(-37, -19.5), (37, -19.5), (37, 19.5), (-37, 19.5)], 18, 6), 0, 20, place=toward((x, 76, z), (0, 1, 0))))
    shapes.append(ball((ROUND[0], 74, ROUND[1]), 32, 17, (0, 1, 0)))
    for x in (-122, -64, -46, 35, 52, 133):
        shapes += [ball((x, 85, 66), 8, 18), block(rect(x - 7, x + 7, 72, 86), 60, 82)]
    shapes += [ball((152, 90, 74), 8.5, 15), block(rect(143, 160, 74, 90), 66, 88)]
    # The tab at its right rear, the round hole for the air conditioning's cable, and the eye beside it.
    shapes.append(block(fillet([(-150, 70), (-133, 70), (-133, 112), (-150, 118)], 4), 80, 86))
    shapes += [ball((-160, 47, 63), 27, 8, (-1, 0, 0)), ball((-150, 47, 63), 27, 14), ball((-150, 47, 63), 27, 11, (-1, 0, 0)), ball((-150, 10.5, 51), 11, 18, (-1, 0, 0))]
    for y, z in PLUG:
        shapes.append(ball((-157, y, z), 9, 20, (1, 0, 0)))
    # Posts on the front that hold the bracket, and the eye at the front right.
    for x in (-76, 77):
        shapes.append(ball((x, -100, 60), 6.5, 55, top=9))
    shapes += [ball((-150, -128, 50), 8, 17, (1, 0, 0)), ball((-150, -118, 50), 13, 10, (1, 0, 0))]
    shapes += [ball((-131, *PORT['right']), 21, 48, (-1, 0, 0)), ball((131, *PORT['left']), 21, 44, (1, 0, 0))]
    # Ribs on the front, 4 mm high, and the frames around its two blind covers.
    for x in (-92, -42, 23, 58):
        shapes.append(block(rect(x - 1.8, x + 1.8, -20, 72), -4, 3.5, place=FRONT))
    for z in (17, 46):
        shapes += [block(rect(-132, 74, z - 1.8, z + 1.8), -4, 3.5, place=FRONT), block(rect(74, 135, z - 1.8, z + 1.8), -16, -8, place=FRONT)]
    shapes.append(block(rect(106, 110, -16, 68), -16, -8, place=FRONT))
    shapes.append(block(fillet([(-36, 32), (16, 32), (16, 67), (-36, 67)], 4), -4, 2.5, place=FRONT))
    shapes.append(block(fillet([(-101, -25), (-13, -25), (-13, 19), (-101, 19)], [2, 2, 21, 21], 6), -4, 5, place=FRONT))
    shapes.append(block(rect(69, 72.5, 11, 51), -4, 13, place=FRONT))
    shapes.append(block(fillet([(-3, -24), (65, -24), (65, 21), (-3, 21)], [2, 2, 24, 24], 6), -6, 11, place=LEFT))
    for x in (118, 68, 17, -31, -80, -118):
        shapes.append(block(rect(-x - 1.6, -x + 1.6, -22, 46), -4, 2.5, place=REAR))
    cuts = [block(fillet([(-33, -15), (33, -15), (33, 15), (-33, 15)], 14.5, 6), 0, 70, place=toward((x, 40, z), (0, 1, 0))) for x, z in OVAL]
    cuts += [ball((ROUND[0], 40, ROUND[1]), 22.5, 70, (0, 1, 0)), ball((-130, 47, 63), 21, 50, (-1, 0, 0))]
    cuts.append(block(fillet([(-97, -22), (-17, -22), (-17, 14), (-97, 14)], 17, 6), 0.5, 20, place=FRONT))
    cuts.append(block(fillet([(1, -21), (61, -21), (61, 17), (1, 17)], [2, 2, 20, 20], 6), 4, 30, place=LEFT))
    cuts += water()
    # The room for its boards and capacitors, which aren't drawn: a real one weighs 13 kg with all that, so it's a shell of about 6 mm.
    cuts.append(block([(-146, 70), (-146, -92), (-130, -108), (68, -108), (106, -98), (142, -82), (157, -56), (157, 70)], -1, 84))
    cuts.append(block([(-80, 14), (154, 14), (154, -52), (128, -56), (126, -90), (-80, -92)], 60, TOP - 7))
    cuts.append(block([(-160, 85), (175, 85), (175, 22.8), (-90, 22.8), (-90, -84), (-160, -84)], LID_AT - 0.2, 140))
    cuts.append(block(fillet([(2, 80), (64, 80), (64, 130), (2, 130)], 5), 5, 40, place=FRONT))
    g = cast(Geo(), A, shapes, 26000, cuts, voxel=1.5, soften=3)
    D.label(g, I(-124, -82, LID_AT), 'inverter-type')
    return g


def blind_covers():
    """A rubber plug in the front, and a steel plate on the left, where nothing goes in on this car."""
    g = Geo()
    pillow(g, 'rubber', FRONT, fillet([(-96, -21), (-18, -21), (-18, 13), (-96, 13)], 16.5, 6), 0, 3, edge=1.5)
    revolve(g, 'rubber', [(13, 2.5), (14.5, 2.5), (14.5, 4), (13, 4)], FRONT @ I(-57, -4, 0), 24)
    pillow(g, 'steel-galvanized', LEFT, fillet([(8, -17), (54, -17), (57, -8), (57, 6), (50, 15), (12, 15), (5, 6), (5, -8)], 4), 4, 7, edge=1)
    return g


def lower():
    """The middle casting: it holds the cooler, three feet, and the ears for the clips behind."""
    rim = [(-154, 90), (170, 90), (174, 40), (168, -60), (150, -92), (100, -114), (80, -122), (-150, -122), (-160, -100), (-160, 60)]
    shapes = [block(rim, PAN_AT, PAN_AT + 7), block(rim, SEAM_AT - 6, SEAM_AT), block([(x * 0.965, y * 0.96) for x, y in rim], PAN_AT, SEAM_AT)]
    for x, y in SEAM:
        shapes += [ball((x, y, SEAM_AT - 13), 7.5, 13, top=9), spoke(x, y, SEAM_AT - 7, 7, 7)]
    for x, y in PAN:
        shapes += [ball((x, y, PAN_AT), 8.5, 17, top=7.5), spoke(x, y, PAN_AT, 6, 7)]
    for (x, y), way in zip(FEET, ((1, 0.35), (0, -1), (-1, -0.1))):
        shapes.append(ball((x, y, -57), 10.5, 11))
        along = Vector((*way, 0)).normalized()
        across = Vector((0, 0, 1)).cross(along)
        for turn in (-31, 31):
            arm = along * 44 + across * turn
            shapes.append(block(rect(0, arm.length, -4.5, 4.5), 0, 10, place=frame((x, y, -57), arm, Vector((0, 0, 1)).cross(arm))))
        shapes.append(block([Vector((x, y)) + along.to_2d() * d + across.to_2d() * w for d, w in ((0, -9), (44, -36), (44, 36), (0, 9))], -57, -53))
    for x in (-100, -62):
        shapes += [ball((x, 111, -28), 8, 17), block(rect(x - 8, x + 8, 85, 111), -28, -16)]
    cuts = [ball((190 if way > 0 else -190, *PORT[side]), 22, 60, (-way, 0, 0)) for side, way in (('right', -1), ('left', 1))]
    # Below the water, it's a frame around the converter's coils, open to the pan.
    cuts.append(block([(-140, 78), (-146, -88), (-136, -108), (74, -108), (96, -100), (140, -82), (156, -56), (160, 40), (158, 78)], PAN_AT - 5, SEAM_AT - 6))
    cuts += [ball((x, y, -70), 4.6, 40) for x, y in FEET] + [ball((x, 111, -40), 3.4, 40) for x in (-100, -62)]
    return cast(Geo(), A, shapes, 16000, cuts, voxel=1.4, soften=3)


def lower_pan():
    """The pressed black pan under it."""
    rim = fillet([(-157, 92), (175, 92), (180, 60), (174, -84), (152, -104), (102, -108), (96, -125), (-157, -125), (-172, -14), (-157, 0)], [6, 6, 10, 20, 10, 6, 6, 8, 6, 10])
    well = fillet([(-147, 80), (152, 80), (158, 72), (158, -60), (128, -98), (88, -98), (74, -112), (-14, -114), (-108, -114), (-146, -78)], [16, 10, 8, 40, 16, 14, 20, 6, 20, 30], 5)
    down = I(0, 0, PAN_AT) @ Matrix.Rotation(math.pi, 4, 'X')
    grooves = [Press(rect(x0, x1, y0, y1, 3), -2, 3) for x0, x1, y0, y1 in ((-16, -6, -66, 98), (-140, -20, 14, 24), (-2, 150, 14, 24), (-140, -20, -36, -26), (-2, 150, -36, -26), (-98, -88, -66, 98), (56, 66, -66, 98))]
    walls = Press([(p.x, -p.y) for p in well], PAN_AT - BOTTOM, 13)
    return sheet(Geo(), 'paint-black', [(p.x, -p.y) for p in rim], lambda u, a, b: down @ Vector((u, a, b)), [walls, *grooves], [circle(x, -y, 3.4, 10) for x, y in PAN], rim=1.6)


def lid():
    """The black steel lid over the cable ends, with its raised bead that holds the seal."""
    g = Geo()
    edge = fillet([(-153, 79), (164, 79), (164, 30), (150, 28), (50, 24), (36, 24), (22, 26), (-46, 26), (-61, 23.5), (-78, 26), (-88, 18), (-89, -66), (-91, -78), (-104, -80), (-112, -62), (-125, -50), (-125, -28), (-141, -12), (-142, 0), (-130, 14), (-143, 36), (-144, 58), (-153, 64)], [6, 6, 5, 5, 8, 10, 8, 8, 10, 8, 8, 10, 9, 9, 8, 6, 6, 9, 9, 8, 6, 6, 4])
    place = I(0, 0, LID_AT)
    slab(g, 'paint-black', edge, 2.6, place, [circle(x, y, 3.5, 12) for x, y in LID], bevel=0.5)
    bead = [(-117, 73), (-77, 73), (-55, 57.5), (-33, 71), (18, 71), (45, 56), (67, 69), (127, 69), (147, 61), (150, 45), (140, 37), (67, 37), (35, 47), (23, 38), (-37, 38), (-62, 47), (-92, 28), (-97, 14), (-96, -44), (-108, -58), (-120, -46), (-120, 6), (-136, 29), (-137, 62)]
    tube(g, 'paint-black', [(x, y, LID_AT + 2.6) for x, y in [*bead, bead[0]]], 3.2, 5, 10)
    for x in (98, 114):
        lathe(g, 'paint-black', [(3, 0), (2.4, 1.4)], place @ I(x, 52, 2.6), 14)
    return g


def guard():
    """The black plastic guard over the raised front, which this car's inverter has and the scanned one hasn't."""
    g = Geo()
    m = 'plastic-black-grained'
    pillow(g, m, I(), fillet([(-86, 23), (168, 23), (170, -58), (158, -78), (140, -84), (138, -92), (122, -91), (-84, -89)], [5, 10, 14, 8, 8, 6, 8, 5]), TOP + 0.5, TOP + 6, edge=3)
    pillow(g, m, I(), fillet([(164.5, 18), (171, 18), (171, -56), (164.5, -56)], 3), 72, TOP + 4, edge=2)
    pillow(g, m, I(), fillet([(138, -64), (166, -62), (160, -90), (138, -102)], 3), 104, TOP + 3, edge=2)
    D.label(g, I(-34.5, -9, TOP + 6), 'inverter-warning')
    return g


def front_bracket():
    """The plate between the two front posts."""
    outline = fillet([(-88, -91.5), (88, -91.5), (89, -112), (58, -115), (42, -124), (-6, -124), (-24, -113), (-88, -112)], [8, 8, 8, 10, 6, 6, 10, 8])
    # Its rim is pressed up.
    g = slab(Geo(), 'paint-black', outline, 5.2, I(0, 0, 115.2), [shrink([Vector(p) for p in outline], 2.4)], bevel=0.8)
    return slab(g, 'paint-black', shrink([Vector(p) for p in outline], 1.8), 2.6, I(0, 0, 115.2), [circle(-76, -100, 3.6, 12), circle(77, -100, 3.6, 12), circle(31, -114, 4.5, 14)], bevel=0.5)


# On the right side: x to the front, y up, z out of it. A mirror, so that numbers read as in the scan.
RIGHT = axes((0, -1, 0), (0, 0, 1), (-1, 0, 0), (-160, 0, 0))


def control_plug():
    """The big plug for the control wires, bolted onto the right side."""
    g = Geo()
    outer = fillet([(0, 98), (110, 98), (118, 90), (118, 74), (112, 66), (113, 44), (120, 34), (120, 24), (112, 17), (102, 17), (92, 23), (14, 23), (4, 17), (-4, 17), (-3, 36), (4, 46), (4, 72), (-3, 82)], 4, 3)
    hole = [Vector(p) for p in ((30, 80), (86, 80), (100, 68), (100, 44), (86, 30), (30, 30), (18, 44), (18, 68))]
    slab(g, 'plastic-black', outer, 7, RIGHT, [hole, *[circle(-y, z, 3.3, 12) for y, z in PLUG]], bevel=0.8)
    pillow(g, 'plastic-black', RIGHT, hole, 0.4, 1.4, edge=0)
    slab(g, 'plastic-black', shrink(hole, -4), 5, RIGHT @ I(0, 0, 6), [shrink(hole, -1)], bevel=0.8)
    for x0, x1, pins in ((28, 72, 12), (78, 99, 5)):
        slab(g, 'plastic-black', rect(x0, x1, 45, 70, 4), 8, RIGHT @ I(0, 0, 1), [rect(x0 + 2.5, x1 - 2.5, 47.5, 67.5, 3)], bevel=0.5)
        for i in range(pins):
            for j in range(3):
                x, z = x0 + 6 + (x1 - x0 - 12) * i / (pins - 1), 52 + 5.5 * j
                slab(g, 'steel-bare', rect(x - 0.5, x + 0.5, z - 0.5, z + 0.5), 5.5, RIGHT @ I(0, 0, 1.2), bevel=0)
    return g


def control_connectors():
    """The two gray connectors of the control wires, with the black cap that turns the wires upward."""
    g = Geo()
    for x0, x1 in ((28, 72), (78, 99)):
        pillow(g, 'plastic-gray', RIGHT, rect(x0 + 2.7, x1 - 2.7, 47.7, 67.3, 3), 6.9, 24, edge=0)
        pillow(g, 'plastic-gray', RIGHT, rect(x0 - 1, x1 + 1, 44, 71, 4), 11, 26, edge=2)
    pillow(g, 'plastic-black', RIGHT, fillet([(26, 42), (101, 42), (101, 73), (26, 73)], 6), 26, 40, edge=5)
    return g


def port(way):
    """A coolant port's pipe."""
    y, z = PORT['right' if way < 0 else 'left']
    start = -166 if way < 0 else 161
    return spout(Geo(), 'aluminum-machined', (start, y, z), (way, 0, 0), PORT['outer'], 12.5, abs(PORT['reach'][way > 0] - start), 1.2)


def elbow(way, to):
    """The quick connector on a port (G922K): it turns the way to where the hose comes from, `to`."""
    g = Geo()
    y, z = PORT['right' if way < 0 else 'left']
    tip = PORT['reach'][way > 0]
    place = toward((tip - way * 19, y, z), (way, 0, 0))
    middle = Vector((tip + way * 8, y, z))
    shell = revolve(Geo(), 'plastic-black', [(0, 0), (14.5, 0), (15.5, 1), (15.5, 17), (13, 19), (13, 33), (11, 36), (0, 36)], place, 28)
    vessel(g, 'plastic-black', [shell], [revolve(Geo(), 'plastic-black', [(0, -1), (9, -1), (9, 21), (7, 22), (7, 32), (0, 32)], place, 28)], [neck(middle + Vector(to) * 6, to, 20, 14, 36, 1.2, inward=5, deep=8)])
    # The rubber ring around the port's pipe.
    revolve(g, 'rubber', [(8.1, 0.6), (9.3, 0.6), (9.3, 8.5), (8.1, 8.5)], place, 28)
    for k in (1, -1):
        box(g, 'plastic-white', tip - way * 11 - 3.5, tip - way * 11 + 3.5, y - 5, y + 5, *sorted((z + k * 14.5, z + k * 18)), 0.8)
    return g


def rings(line, half, n=24):
    """Ellipses along a line, whose half width (across the car) and half height at each place are `half(distance)`."""
    side, d, out = Vector((1, 0, 0)), 0, []
    for i, p in enumerate(line):
        d += (p - line[i - 1]).length if i else 0
        way = (line[min(i + 1, len(line) - 1)] - line[max(0, i - 1)]).normalized()
        side = (side - way * side.dot(way)).normalized()
        up = way.cross(side)
        a, b = half(d)
        out.append((d, [p + side * math.cos(2 * math.pi * k / n) * a + up * math.sin(2 * math.pi * k / n) * b for k in range(n)]))
    return out


# Its middle, off two photos of this car with known cameras (blender/our-bay.mjs), ± 6, up to where it turns to the car's right behind the wrap. From
# there on it's hidden: the real one runs on behind the engine, and ours turns down early, beside the EGR cooler, to where floor-cable begins.
DC = [(245, 781, 317), (241, 793, 290), (237, 804, 266), (239, 815, 244), (249, 820, 222), (260, 818, 194), (268, 813, 166), (275, 809, 126), (277, 811, 100), (271, 818, 82), (260, 824, 76), (234, 825, 74), (214, 818, 66), (208, 798, 50), (222, 764, 44), (262, 720, 50)]
GEN = [(332, 788, 288), (326, 779, 268), (310, 766, 254), (285, 758, 240), (255, 750, 218), (233, 746, 196), (216, 731, 170), (210, 712, 142), (210, 688, 128), (216, 655, 136), (224, 625, 142)]
with open(os.path.join(HERE, '../transaxle/layout.json'), encoding='utf8') as _file:
    _case = json.load(_file)['motorCable']
# The middle of the flange on the transaxle's rear side. From the transaxle's frame into the bay's.
REAR_ROOM = Vector((60.5 + _case['left'], 397 + _case['up'], 199 - _case['rear']))
MOT = [(430, 788, 288), (415, 779, 264), (392, 773, 246), (360, 760, 240), (325, 744, 242), (292, 722, 232), (272, 700, 212), (264, 672, 180), (252, 644, 130), (226, 616, 60), (208, 588, -10), (206, 548, -76), (226, 500, -112), (264, 462, -118), (302, 444, -112), (334, 446, -98), REAR_ROOM + Vector((0, -8, -80))]


def high_voltage():
    """The orange cable from the battery: a round plug with a collar, its rubber boot, and the sleeve behind it, with a strap."""
    g = Geo()
    place = INV @ toward((ROUND[0], 91, ROUND[1]), (0, 1, 0), (1, 0, 0))
    lathe(g, 'plastic-orange', [(21.5, -14), (21.5, 0.3), (31, 0.3), (33, 1.3), (33, 5), (31, 6)], place, 32)
    lathe(g, 'plastic-black', [(33.5, 5), (34.5, 6), (34.5, 18), (28, 19)], place, 36)
    for k in range(6):
        box(tooth := Geo(), 'plastic-black', 32, 38, -7, 7, 4, 17, 1.2)
        g.put(tooth, place @ Matrix.Rotation(math.radians(60 * k + 15), 4, 'Z'))
    line = spline([place @ Vector((0, 0, 12)), *DC[1:]], 3)
    # The boot is as wide as its plug up to a black cuff, and goes into it with a round shoulder.
    wide = lambda d: 27.5 if d < 40 else 27.5 - 13 * (1 - math.sqrt(max(0, 1 - ((d - 40) / 20) ** 2))) if d < 60 else 13.0
    whole = rings(line, lambda d: (wide(d),) * 2)
    at = lambda far: next(k for k, (d, _) in enumerate(whole) if d >= far)
    loft(g, 'cable-orange', [ring for _, ring in whole[:at(60) + 1]])
    loft(g, 'cable-orange', [ring for _, ring in whole[at(60):]])
    along = lambda k: toward(line[k], line[k + 1] - line[k], (1, 0, 0))
    # The holder: two half rings with ribs around them, joined by snap hooks, with the generator's cable in its other half.
    cuff = along(at(66))
    lathe(g, 'plastic-black', [(13, -11), (24, -11), (25.5, -10), (25.5, -7), (22.5, -6.5), (22.5, 6.5), (25.5, 7), (25.5, 10), (24, 11), (13, 11)], cuff, 36)
    for turn in (20, 110, 200, 290):
        D.clip(g, 'plastic-black', cuff @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ I(0, 22.5, 0) @ Matrix.Rotation(math.radians(-90), 4, 'X'), 0, 0, 10, 13)
    # Tape between the holder and the open orange, then the soft wrap that keeps it from rattling.
    loft(g, 'tape-black', [ring for _, ring in rings(line[at(77):at(98)], lambda d: (14.2, 14.2))])
    first, last = at(140), at(226)
    loft(g, 'foam', [ring for _, ring in rings(line[first:last], lambda d: (17, 16))])
    return g


def cable_foot(g, at):
    """The cable's other end: a cast shoe on the transaxle's top, with two bolts."""
    place = toward((at.x, 579.4, at.z), (0, 1, 0), (1, 0, 0))
    pillow(g, A, place, fillet([(-21, -11), (21, -11), (21, 11), (-21, 11)], 8, 4), 3.6, 24, edge=3, draft=1.5)
    slab(g, A, fillet([Vector(p) for p in ((-32, -9), (32, -9), (32, 9), (-32, 9))], 8, 3), 6, place @ I(0, 0, 3.6), bevel=0.8)
    for s in (1, -1):
        D.bolt(g, place @ Vector((s * 26, 0, 9.6)), Vector((0, 1, 0)), 6)
    revolve(g, 'plastic-black', [(11, 22), (15, 22), (14, 34), (11, 36)], place, 28)


def cable_shoe(g):
    """The drive motor's cable ends in a long cast shoe on the transaxle's rear side: wide at its flange with four bolts, and round at its end."""
    place = toward(REAR_ROOM + Vector((0, 0, -1.4)), (0, 0, -1), (0, 1, 0))  # its x up
    slab(g, A, fillet([Vector(p) for p in ((-46, -24), (-30, -34), (30, -34), (48, -26), (48, 26), (30, 34), (-30, 34), (-46, 24))], 7, 3), 8, place, bevel=0.8)
    oval = lambda h, w, z: [place @ Vector((h * math.copysign(abs(math.cos(t)) ** 0.7, math.cos(t)), w * math.copysign(abs(math.sin(t)) ** 0.7, math.sin(t)), z)) for t in [2 * math.pi * k / 32 for k in range(32)]]
    loft(g, A, [oval(36, 23, 6), oval(35, 22, 20), oval(32, 20, 62), oval(30, 18.5, 66), oval(22, 13, 66.5)], (True, True))
    revolve(g, 'plastic-black', [(11, 64), (15, 64), (14, 84), (11, 86)], place @ I(-8, 0, 0), 28)
    for x, y in ((38, -25), (38, 25), (-37, -25), (-37, 25)):
        D.bolt(g, place @ Vector((x, y, 8)), Vector((0, 0, -1)), 6)


def motor_cable(points, socket):
    """One of the two cables to the transaxle: an aluminum shoe bolted to the inverter, a steel braid, and three wires in an orange sleeve."""
    g = Geo()
    x, z = socket
    place = INV @ toward((x, 96, z), (0, 1, 0), (-1, 0, 0))
    pillow(g, A, place, fillet([(-36, -18.5), (36, -18.5), (36, 18.5), (-36, 18.5)], 17, 6), 0.4, 24, edge=3, draft=1.5)
    pillow(g, 'rubber', place, fillet([(-31, -13), (31, -13), (31, 13), (-31, 13)], 12.5, 6), -14, 0.4, edge=0)
    # Its plate reaches up over the inverter's edge, to its two bolts.
    slab(g, 'aluminum-machined', fillet([(x - 49, 77), (x + 49, 77), (x + 49, 96), (x + 34, 104), (x - 34, 104), (x - 49, 96)], 4), 4, INV @ I(0, 0, 84.2), [circle(x - 41, 85, 3.5, 12), circle(x + 41, 85, 3.5, 12)], bevel=0.6)
    slab(g, 'aluminum-machined', rect(-33, 33, 14, 22), 5, place @ I(0, 0, 3), bevel=0.8)
    line = spline([place @ Vector((0, 0, 22)), place @ Vector((0, 0, 34)), *points], 4)
    whole = rings(line, lambda d: tuple(a * (1 - min(1, d / 56)) + 12.5 * min(1, d / 56) for a in (31, 14)))
    braid = [ring for d, ring in whole if d < 60]
    middle = [sum(ring, Vector()) / len(ring) for ring in braid]
    loft(g, 'cable-orange', [[m + (q - m) * 0.93 for q in ring] for m, ring in zip(middle, braid)])
    for turn in (1, -1):
        for s in range(12):
            tube(g, 'steel-galvanized', [ring[(s * 2 + turn * k) % 24] for k, ring in enumerate(braid)], 0.7, 5, 4)
    tail = [p for p, (d, _) in zip(line, whole) if d >= 54]
    hose(g, tail, 23, 3, 'cable-orange', ridge=1.2, pitch=6)
    lathe(g, 'plastic-black', [(12, 0), (14, 1), (14, 11), (12, 12)], toward(tail[0], tail[1] - tail[0]), 20)
    if socket == OVAL[0]:
        cable_shoe(g)
    else:
        cable_foot(g, Vector(points[-1]))
    return g


# Around the inverter, in the car's millimeters: its corners by three photos of this car with known cameras, ± 6. From the control plug along the right
# side and the rear edge, and down between the engine computer and the fuse box. The two ends are guesses.
HARNESS = size([(160, 750, 1846), (149, 748, 1826), (147, 757, 1795), (147, 768, 1765), (145, 788, 1738), (144, 814, 1713), (152, 837, 1695), (170, 850, 1685), (200, 856, 1682), (260, 857, 1684), (340, 857, 1685), (430, 857, 1687), (487, 857, 1688), (516, 852, 1682), (542, 850, 1668), (560, 858, 1640), (565, 866, 1602), (568, 867, 1573), (562, 861, 1556), (565, 846, 1546), (566, 826, 1546)], 'measured', 'see above')


def harness():
    """The black bundle of control wires, in tape: its two clips hold it on the inverter's rear edge. One branch goes to the engine computer's front plug."""
    g = Geo()
    shift = Vector((0, LAYOUT['lift'], -LAYOUT['axle'] - LAYOUT.get('back', 0)))
    line = [Vector(p) - shift for p in HARNESS]
    D.taped(g, spline(line, 6), 19, n=16)
    D.taped(g, spline([Vector(p) - shift for p in ((564, 864, 1566), (557, 858, 1553), (550, 853, 1548))], 4), 13)
    # The soft sleeve on the right side, and the smooth conduit on the rear edge.
    D.skin(g, 'rubber', D.along(spline([line[3] + Vector((0, 8, -8)), line[3], line[2], line[2] + Vector((0, -3, 12))], 4), 4), 12, 16)
    D.skin(g, 'plastic-black', D.along(spline(line[8:13], 6), 6), 10.4, 20)
    for at, foot in ((Vector((195, 855.6, 1682)) - shift, 22), (Vector((487, 857, 1688)) - shift, 30)):
        D.tie(g, at, (1, 0, 0), 21.4, wide=9)
        box(g, 'plastic-black', at.x - 13, at.x + 13, at.y - foot, at.y - 10, at.z + 2, at.z + 20, 1.5)
        box(g, 'plastic-black', at.x - 9, at.x + 9, at.y - 12, at.y - 8, at.z - 6, at.z + 14, 1)
    return g


GUARD = size({'lattice': [(-174, 32), (-158, 31), (-141, 8), (-141, -19), (-167, -21), (-179, -5)], 'bolt': (-148, -18), 'top': 107}, 'measured', 'corners of its lattice in two photos of this car, on the inverter\'s own axes, ± 3')


def harness_guard():
    """The black plastic guard at the inverter's right side, which holds the control wires: a lattice around its bolt, and a post up to the harness's clip."""
    g, m, top = Geo(), 'plastic-black', GUARD['top']
    place = I(0, 0, top - 9)
    corners = [Vector(p) for p in GUARD['lattice']]
    slab(g, m, corners, 9, place, [shrink(corners, 2.2)], bevel=0.4)
    bar = lambda a, b, wide=1.8: slab(g, m, [Vector(a) + n * wide / 2 * s for n in [(Vector(b) - Vector(a)).orthogonal().normalized()] for s in (1, -1)] + [Vector(b) + n * wide / 2 * s for n in [(Vector(b) - Vector(a)).orthogonal().normalized()] for s in (-1, 1)], 8, place, (), 0.3)
    for a, b in (((-170, 18.5), (-172, -22)), ((-164.5, 18.5), (-166, -30)), ((-175, 7.5), (-150, 7.5)), ((-176, -4.5), (-142, -4.5)), ((-177, -16.5), (-158, -16.5)), ((-158, 17.5), (-159, -30)), ((-158, 7.5), (-144, -4.5)), ((-159, -4.5), (-152, -11.5))):
        bar(a, b)
    x, y = GUARD['bolt']
    ring = lambda r0, r1, z0, z1: revolve(g, m, [(r0, z0), (r1, z0), (r1, z1), (r0, z1)], I(x, y, 0), 28)
    ring(3.4, 7.6, top - 9, top - 1.5)
    ring(10.6, 12.4, top - 9, top)
    for k in range(8):
        t = math.pi / 4 * k + 0.4
        if y + 12 * math.sin(t) > -31 and x + 12 * math.cos(t) < -141.5:
            bar((x + 7 * math.cos(t), y + 7 * math.sin(t)), (x + 11 * math.cos(t), y + 11 * math.sin(t)), 1.6)
    lathe(g, 'steel-zinc-plated', [(8, top - 1.5), (8, top - 0.3), (5.8, top), (5.8, top + 4.4), (5, top + 5.4)], I(x, y, 0), 6)
    # The post along the casting's edge, in two lengths, and its end that turns to the harness's clip.
    slab(g, m, fillet([Vector(p) for p in ((-177, 17.5), (-163, 17.5), (-163, 63.5), (-176, 63.5))], 1.5, 2), 8, I(0, 0, top - 15), bevel=0.8)
    slab(g, m, fillet([Vector(p) for p in ((-176, 64.5), (-163, 64.5), (-161, 83.5), (-134, 99.5), (-134, 111.5), (-160, 111.5), (-175, 87.5))], 3, 2), 8, I(0, 0, top - 17), bevel=0.8)
    return g


def power_out():
    """The 12 V output at the rear: its insulator, the stud, and the black cable under a cap."""
    g = Geo()
    place = toward((106, 90, -45), (0, 1, 0), (-1, 0, 0))
    pillow(g, 'plastic-black', place, fillet([(-40, -11), (40, -11), (40, 11), (-40, 11)], 10), 0, 8, edge=2)
    for s in ([-17, 17, -18, 16, 8, 34, 4], [-40, 12, -26, -4, 20, 46, 3]):
        box(cap := Geo(), 'plastic-black', *s, 2)
        g.put(cap, place)
    start = place @ Vector((-34, -15, 34))
    tube(g, 'rubber', [start, start + Vector((20, 2, -3)), start + Vector((50, 0, -14)), start + Vector((66, -4, -36))], 7.5, 6, 12)
    return g


def skin(g, mat, rows):
    """A bent sheet through rows of points."""
    n, m = len(rows), len(rows[0])
    faces = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)]
    return g.add([Vector(p) for row in rows for p in row], faces, mat, sharp=50)


def tray():
    """The pressed steel tray that carries the inverter by its three feet, and the tank behind it."""
    g = Geo()
    m = 'steel-galvanized'
    foot = [INV @ Vector((x, y, -60)) for x, y in FEET]
    up = (INV.to_3x3() @ Vector((0, 0, 1))).normalized()
    # A hat-shaped beam from the right foot, below the pan, to the left foot.
    line = spline([foot[0], foot[0] + Vector((22, -34, -8)), Vector((260, 534, 430)), Vector((400, 536, 420)), foot[2] + Vector((-16, -36, 4)), foot[2]], 10)
    n = len(line)
    rows = []
    for i, p in enumerate(line):
        way = (line[min(i + 1, n - 1)] - line[max(0, i - 1)]).normalized()
        side = way.cross(up).normalized()
        top = side.cross(way).normalized()
        bulge = max(0, math.sin(math.pi * i / (n - 1)))
        half, deep = 15 + 40 * bulge ** 1.5, 5 + 13 * bulge
        rows.append([p + side * a + top * b for a, b in ((-half - 9, -deep), (-half - 2, -deep), (-half, -2), (-half + 4, 0), (-half * 0.3, 0), (-half * 0.15, -5), (half * 0.15, -5), (half * 0.3, 0), (half - 4, 0), (half, -2), (half + 2, -deep), (half + 9, -deep))])
    skin(g, m, rows)
    # The arm to the rear foot, and on to the tank's front tab.
    rear = [Vector((345, 529, 400)), Vector((366, 530, 330)), Vector((364, 590, 282)), foot[1], Vector((358, 700, 244)), Vector((359, 728, 220)), Vector((359, 752, 203.5))]
    line = spline(rear, 8)
    rows = []
    for i, p in enumerate(line):
        way = (line[min(i + 1, len(line) - 1)] - line[max(0, i - 1)]).normalized()
        side = Vector((1, 0, 0))
        side = (side - way * side.dot(way)).normalized()
        top = way.cross(side)
        w = 30 - 16 * i / len(line)
        rows.append([p + side * a + top * b for a, b in ((-w, -8), (-w, 0), (-w * 0.4, 0), (-w * 0.3, 3), (w * 0.3, 3), (w * 0.4, 0), (w, 0), (w, -8))])
    skin(g, m, rows)
    # The shelf under the tank, with its brace.
    slab(g, m, fillet([(-50, -200), (48, -200), (70, -158), (88, -148), (90, -107), (60, -105), (30, -102), (-36, -96), (-50, -110)], 7), 2.2, toward((372, 646.6, 0), (0, 1, 0), (1, 0, 0)), [circle(-20, -150, 13), circle(75, -123, 4.6, 14)], bevel=0.5)
    for p in foot:
        lathe(g, 'steel-zinc-plated', [(7, -8), (7, -2)], toward(p, up), 6)
    return g


# ---------------------------------------------------------------- The tank, in the bay's frame

CAP_AT = size((347, 859, 171), 'measured', 'the neck: its label in two photos of this car with known cameras, ± 4')
TANK = size({'x': (326, 431), 'z': (108, 200), 'low': 692, 'seam': 786, 'high': 854}, 'measured', 'the seam\'s rim and the roof\'s corners in two photos of this car with known cameras, which meet within 4 mm. So it\'s 92 deep: photos of loose ones said 108, and the room in front of the brake fluid tank 87')
# Both nozzles are on its left side: where they leave the wall, and their way. The upper one is metal, and set into the wall.
TANK_UP, TANK_LOW = size((Vector((418, 757, 176)), Vector((418, 706, 179))), 'measured', 'their hoses\' clamps in the same photos, ± 6')
TANK_WAY = Vector((0.8, -0.2, 0.57)).normalized()
TANK_UP_WAY = Vector((0.56, -0.08, 0.82)).normalized()
ARM = size(Vector((447, 652, 123)), 'measured', 'the lower arm\'s hole, below the rear edge and outside of the left side: photos of loose ones, ± 10')
UP = toward((0, 0, 0), (0, 1, 0), (1, 0, 0))


def tank_shape(inset, top=None):
    """The rows of the tank's outline, `inset` in from its wall, up to `top`: for the tank, and for its fluid."""
    x0, x1 = TANK['x']
    z0, z1 = TANK['z']
    rows = [(TANK['low'], 18, 16, 12), (TANK['low'] + 4, 12, 10, 14), (TANK['low'] + 14, 8, 7, 15), (TANK['seam'] - 3, 7, 5, 16), (TANK['seam'] + 3, 7, 5, 16), (TANK['high'] - 26, 8, 8, 16), (TANK['high'] - 9, 10, 12, 16), (TANK['high'] - 2, 14, 18, 14), (TANK['high'], 20, 26, 10)]
    out = []
    for k, (y, a, b, r) in enumerate(rows):
        last = top and y >= top
        if last:
            was = rows[k - 1]
            t = (top - was[0]) / (y - was[0])
            y, a, b = top, was[1] + (a - was[1]) * t, was[2] + (b - was[2]) * t
        out.append((y + (inset if k == 0 else 0), x0 + a + inset, x1 - a - inset, -(z1 - b - inset), -(z0 + b + inset), max(2, r - inset)))
        if last:
            break
    return out


WALL = size(2.2, 'guessed', 'how thick a blow-molded tank is')


def tank():
    g = Geo()
    m = 'plastic-tank'
    x0, x1 = TANK['x']
    z0, z1 = TANK['z']
    round_ = lambda r, low, high: revolve(Geo(), m, [(0, low), (r, low), (r, high), (0, high)], UP @ I(CAP_AT[0], -CAP_AT[2], CAP_AT[1]), 28)
    high = lambda rows: [(y - (WALL if k == len(rows) - 1 else 0), *rest) for k, (y, *rest) in enumerate(rows)]
    pipe, way = TANK_UP, TANK_UP_WAY
    # The metal pipe is set into its wall.
    vessel(g, m, [stack(Geo(), m, UP, tank_shape(0), 5), round_(20, -26, 12)], [stack(Geo(), m, UP, high(tank_shape(WALL)), 5), round_(17, -20, 13)], [neck(TANK_LOW, TANK_WAY, 19.6, 15, 40)], [revolve(Geo(), m, [(0, -2), (9, -2), (9, 40), (0, 40)], toward(pipe, way), 24)])
    ring = lambda by, y: [Vector((p.x, y, -p.y)) for p in rect(x0 + 5 - by, x1 - 5 + by, -(z1 - 5 + by), -(z0 + 5 - by), 16 + by, 5)]
    D.label(g, toward((x1 - 5.6, TANK['seam'] + 32, (z0 + z1) / 2), (1, 0, 0), (0, 1, 0)), 'inverter-coolant', 50)
    loft(g, m, [ring(-0.5, TANK['seam'] - 2.5), ring(5, TANK['seam'] - 2), ring(5, TANK['seam'] + 2), ring(-0.5, TANK['seam'] + 2.5), ring(-0.5, TANK['seam'] - 2.5)], (False, False))
    # The front tab on the tray's arm, and the foot at the rear.
    tab(g, m, (359, 748, 204), (0, 0, 1), (0, 1, 0), 30, 24, 5, 7, 15)
    box(g, m, 349, 369, 758, 784, 189, 208, 2)
    # The lower arm leaves the bottom's rear edge on the nozzles' side, goes down, and bends outward to a flat foot.
    shape = [Vector((408, 700, 122)), Vector((408, 684, 121)), Vector((411, 668, 122)), Vector((419, 656.5, 123)), Vector((432, 653, 123)), ARM + Vector((-8, 0, 0))]
    line = spline(shape, 5)
    rows = []
    for i, p in enumerate(line):
        d = (line[min(i + 1, len(line) - 1)] - line[max(0, i - 1)]).normalized()
        side, n = Vector((0, 0, 1)), d.cross(Vector((0, 0, 1))).normalized()
        w = 12
        rows.append([p + side * a + n * b for a, b in ((-w, -3), (w, -3), (w, 3), (-w, 3))])
    loft(g, m, rows, (True, True))
    slab(g, m, circle(0, 0, 13, 28), 6, toward(ARM - Vector((0, 3, 0)), (0, 1, 0)), [circle(0, 0, 5, 16)], 0.6)
    revolve(g, 'steel-zinc-plated', [(4.2, -3.4), (5.2, -3.4), (5.2, 3.4), (4.2, 3.4)], toward(ARM, (0, 1, 0)), 20)
    spout(g, 'aluminum-machined', pipe, way, 19.6, 15.6, 46)
    for y in (806, 768):
        box(g, m, 352, 376, y - 0.8, y + 0.8, z1 - 7, z1 - 4.2, 0.3)
    return g


def cap():
    g = Geo()
    place = UP @ I(CAP_AT[0], -CAP_AT[2], CAP_AT[1])
    carve(g, 'plastic-black', [knurled(Geo(), 'plastic-black', place, 23, 0, 20)], [revolve(Geo(), 'plastic-black', [(0, -1), (20.4, -1), (20.4, 13), (0, 13)], place, 28)])
    # The rubber that sits on the neck's edge.
    revolve(g, 'rubber', [(0, 11.9), (20.2, 11.9), (20.2, 13.2), (0, 13.2)], place, 28)
    D.label(g, place @ I(0, 0, 20), 'coolant-cap', 37)
    return g


# ---------------------------------------------------------------- Together

# Meant: bolts sit in their threads, cables and pipes end in their sockets, and fluid and cap touch the tank.
MEANT = [*inside.MEANT, *((f'{name}-bolt', '') for name in ('inverter-lid', 'inverter-seam', 'inverter-pan', 'inverter-control-plug', 'inverter-front-bracket', 'motor-cable', 'high-voltage-cable', 'inverter-tray', 'inverter-tank', 'inverter-tank-foot')), ('inverter-coolant$', 'inverter-coolant-tank$'), ('inverter-coolant-cap', 'inverter-coolant-tank$'), ('inverter-port-', 'inverter-housing$'), ('inverter-port-', 'inverter-cooler$'), ('inverter-port-', 'inverter-hose-connector-'), ('inverter-control-', 'inverter-control-'), ('inverter-blind-covers', 'inverter-housing'), ('inverter-cooler$', 'inverter-housing$'), ('inverter-pan$', 'inverter-cooler$'), ('inverter-tray$', 'inverter-cooler$'), ('inverter-tray$', 'inverter-coolant-tank$'),
         ('inverter-harness$', 'inverter-harness-guard$'), ('inverter-harness$', 'inverter-control-connectors$'), ('inverter-harness$', 'engine-computer$'), ('inverter-harness-guard$', 'inverter-control-plug$'), ('generator-cable$', 'inverter-housing$'), ('motor-cable$', 'inverter-housing$'), ('high-voltage-cable$', 'inverter-housing$')]

def build():
    begin((0, 0, 0))
    root = 'inverter'
    node(root)
    part('inverter-housing', root, (0, 0, 0), upper(), under=INV, out=[0, 0.16, 0])
    part('inverter-blind-covers', 'inverter-housing', (0, 0, 0), blind_covers(), under=INV)
    part('inverter-cooler', root, (0, 0, -43), lower(), under=INV)
    inside.add(root, INV)
    part('inverter-pan', root, (0, 0, -80), lower_pan(), under=INV, out=[0, -0.12, 0.03])
    part('inverter-lid', root, (0, 45, LID_AT), lid(), under=INV, out=[0, 0.3, 0.02])
    part('inverter-guard', root, (40, -40, TOP), guard(), under=INV, out=[0, 0.34, 0.24])
    part('inverter-front-bracket', root, (0, -100, TOP), front_bracket(), under=INV, out=[0, 0.2, 0.3])
    part('inverter-control-plug', root, (-157, -55, 57), control_plug(), under=INV, out=[-0.12, 0.16, 0])
    part('inverter-control-connectors', root, (-170, -55, 57), control_connectors(), under=INV, out=[-0.24, 0.16, 0])
    part('inverter-port-right', 'inverter-cooler', (-172, *PORT['right']), port(-1), under=INV)
    part('inverter-port-left', 'inverter-cooler', (170, *PORT['left']), port(1), under=INV)
    part('inverter-hose-connector-right', root, (-212, *PORT['right']), elbow(-1, (0, -0.3, -0.95)), under=INV, out=[-0.09, 0, 0])
    part('inverter-hose-connector-left', root, (204, *PORT['left']), elbow(1, (0.6, 0.774, 0.117)), under=INV, out=[0.09, 0, 0])
    part('inverter-power-output', root, (106, 90, -45), power_out(), under=INV, out=[0.02, -0.02, -0.2])
    part('high-voltage-cable', root, DC[0], high_voltage(), out=[-0.1, 0.12, -0.28])
    part('generator-cable', root, GEN[0], motor_cable(GEN, OVAL[1]), out=[0, 0.05, -0.26])
    part('motor-cable', root, MOT[0], motor_cable(MOT, OVAL[0]), out=[0.12, 0.08, -0.26])
    part('inverter-harness', root, (320, 826, 312), harness(), out=[0, 0.42, -0.12])
    part('inverter-harness-guard', root, (-172, 30, 96), harness_guard(), under=INV, out=[-0.2, 0.28, -0.04])
    part('inverter-tray', root, (337, 520, 420), tray(), out=[0, -0.3, 0])
    part('inverter-coolant-tank', root, (376, 780, 150), tank(), out=[0.06, 0.12, -0.4])
    part('inverter-coolant', 'inverter-coolant-tank', (376, TANK['low'], 150), stack(Geo(), 'fluid-coolant', UP, tank_shape(2.2, 815), 5))
    part('inverter-coolant-cap', 'inverter-coolant-tank', CAP_AT, cap(), moves=True, out=[0, 0.08, 0])

    z = (0, 0, 1)
    bolts('inverter-lid-bolt', root, [(x, y, LID_AT + 2.6) for x, y in LID], z, 'bolt-9167380622', INV, [0, 0.36, 0.04])
    bolts('inverter-seam-bolt', root, [(x, y, SEAM_AT + 9) for x, y in SEAM], z, 'bolt-9167380622', INV, [0, 0.22, 0.05])
    bolts('inverter-pan-bolt', root, [(x, y, PAN_AT - 1.7) for x, y in PAN], (0, 0, -1), 'bolt-9167380616', INV, [0, -0.17, 0.04])
    bolts('inverter-control-plug-bolt', root, [(-167, y, z) for y, z in PLUG], (-1, 0, 0), 'bolt-9167380622', INV, [-0.17, 0.16, 0])
    bolts('inverter-front-bracket-bolt', root, [(-76, -100, 117.8), (77, -100, 117.8)], z, 'bolt-9167380622', INV, [0, 0.24, 0.32])
    bolts('motor-cable-bolt', root, [(x, 85, 88.2) for x in (-46, 36, 52, 134)], z, 'bolt-9167380622', INV, [0.05, 0.18, -0.24])
    bolts('high-voltage-cable-bolt', root, [(-122, 85, 84), (-64, 85, 84)], z, 'bolt-9167380622', INV, [-0.1, 0.2, -0.24])
    bolts('inverter-tray-bolt', root, [(x, y, -46) for x, y in FEET], z, 'bolt-9167180820', INV, [0, 0.03, 0.0])
    bolts('inverter-tank-bolt', root, [(359, 748, 209.3)], (0, 0, 1), 'bolt-9167380622', way=[0.06, 0.12, -0.33])
    bolts('inverter-tank-foot-bolt', root, [ARM + Vector((0, 3.4, 0))], (0, 1, 0), 'bolt-9167380622', way=[0.06, 0.18, -0.44])


if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'inverter.glb'))
