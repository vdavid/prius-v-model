"""
The plastic covers under a Prius Plus (ZVW40): below the engine with its flap for oil changes, below the subframe, beside the engine, and four below the floor.

    blender/make.sh under-covers

In the car's millimeters: x to its left, y up from the ground, z to the front from between the axles. Shapes are read off photos of the loose parts, and
where there's none (the rear floor covers), Toyota's drawing by eye.
"""
import math
import os
import sys

import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
import bay  # noqa: E402
import field  # noqa: E402
from bay import bolts, mount, part, toward  # noqa: E402
from details import has, raised, rib  # noqa: E402
from kit import Geo, begin, circle, fastener, finish, loft, node, rect, revolve, size, slab, spline  # noqa: E402

V = Vector
DOWN, UP = (0, -1, 0), (0, 1, 0)
SKIN = 'plastic-black-grained'
UNDER = size(176, 'guessed', 'the engine\'s cover: under the oil pan (224), over the published ground clearance (158 on unloaded tires)')
FLOOR = size(207, 'guessed', 'the floor\'s covers: under the fuel lines (229), level with the sill\'s edge (195 ± 25)')
PLATE = size([(-210, 1294), (206, 1294), (168, 1172), (-178, 1172)], 'measured', 'the plate under the subframe, in a photo from below: ± 15')

# Every sheet is read off a photo of the loose part, in that photo's pixels, seen from below with the front up. `Photo` turns them into the car's mm.


class Photo:
    def __init__(self, x, z):
        """`x` and `z`: (the pixel, its place in mm, mm per pixel)."""
        self.x, self.z = x, z

    def __call__(self, *spots):
        (px, x, sx), (py, z, sz) = self.x, self.z
        return [(x + (u - px) * sx, z - (v - py) * sz) for u, v in spots]

    def one(self, u, v):
        return self((u, v))[0]


def outline(points, r=14, step=7):
    from kit import fillet
    return field.even(np.array([[p.x, p.y] for p in fillet([V(p) for p in points], r, 5)]), step)


def letters(geo, height, x, z, text, tall, turn=0.0, high=1.2):
    """Raised letters on a cover's lower side, read from below with the front up. `turn` in degrees."""
    a = math.radians(turn)
    y = float(height(np.array([[x, z]], float))[0])
    return raised(geo, SKIN, toward((x, y, z), DOWN, (math.cos(a), 0, math.sin(a))), text, tall, high)


class Tilted(Photo):
    """A flat thing that the camera saw at an angle: fitted to pixels whose places are known."""

    def __init__(self, pairs):
        rows = [row for (u, v), (x, z) in pairs for row in ([u, v, 1, 0, 0, 0, -u * x / 1000, -v * x / 1000, x], [0, 0, 0, u, v, 1, -u * z / 1000, -v * z / 1000, z])]
        rows = np.array(rows, float)
        self.m = np.linalg.lstsq(rows[:, :8] / [1000, 1000, 1, 1000, 1000, 1, 1000, 1000], rows[:, 8], rcond=None)[0]
        self.off = max(math.dist(self.one(*pixel), place) for pixel, place in pairs)

    def __call__(self, *spots):
        a, b, c, d, e, f, g, h = self.m
        out = []
        for u, v in spots:
            w = 1 + (g * u + h * v) / 1e6
            out.append((float((a * u / 1000 + b * v / 1000 + c) / w), float((d * u / 1000 + e * v / 1000 + f) / w)))
        return out


# The number 51410-12105, which sellers give for this car's 51410-47040 too. Its holes are where NHTSA's photo from below has something to hold them
# (frame/straight.mjs): four screws of the lower bumper panel, three holes in the crossmember, two in each side member, three in the subframe.
ENGINE = Tilted([((273, 60), (-340, 2030)), ((497, 55), (-100, 2028)), ((677, 53), (88, 2028)), ((845, 46), (265, 2037)), ((260, 178), (-383, 1890)), ((557, 172), (-38, 1895)), ((855, 168), (305, 1897)),
                 ((1045, 294), (470, 1750)), ((1042, 425), (455, 1607)), ((135, 392), (-470, 1640)), ((145, 558), (-455, 1460)), ((370, 727), (-198, 1310)), ((580, 727), (-12, 1310)), ((818, 716), (197, 1310))])
size(ENGINE.off, 'measured', 'how far the engine cover\'s holes are from what holds them, at worst')
ENGINE_EDGE = [(235, 50), (298, 46), (306, 74), (374, 74), (380, 42), (764, 42), (770, 68), (802, 68), (806, 37), (880, 36), (888, 62), (945, 62), (1028, 134), (1040, 215), (1068, 217), (1068, 264), (1056, 290), (1050, 392), (1056, 430), (1052, 546), (1026, 550),
               (1012, 530), (978, 572), (972, 590), (926, 612), (908, 664), (868, 700), (832, 728), (590, 742), (545, 738), (360, 745), (346, 722), (286, 686), (266, 650), (250, 616), (212, 604), (208, 570), (136, 575), (127, 552), (121, 400), (118, 240), (128, 230), (152, 228), (160, 140)]
ENGINE_CLIPS = [(135, 392), (145, 558), (1045, 294), (1042, 425), (1041, 537), (370, 727), (818, 716), (557, 172), (522, 657), (555, 657), (128, 256)]
ENGINE_BOLTS = [(260, 178), (855, 168)]
VENT_CLIPS = [(810, 187), (913, 187), (787, 341)]


def engine_cover():
    p = ENGINE
    # It comes down a little to pass below the subframe and the arms.
    h = field.Relief(lambda q: UNDER - 4 * field.ramp(-q[:, 1], -1500, -1420))
    # The step behind the front edge, and the raised strips at the edges, which lie on the members.
    h.field(p((120, 20), (1080, 20), (1080, 78), (960, 78), (895, 74), (800, 80), (385, 80), (300, 84), (232, 84), (120, 160)), 12, 9, 4)
    h.field(p((90, 215), (146, 215), (140, 345), (152, 390), (150, 470), (158, 530), (150, 600), (90, 600)), 9, 8, 6)
    h.field(p((1090, 205), (1040, 205), (1034, 330), (1022, 380), (1026, 470), (1018, 520), (1000, 545), (1000, 600), (1090, 600)), 9, 8, 6)
    h.field(p((180, 588), (262, 588), (282, 636), (330, 676), (412, 700), (516, 700), (516, 760), (200, 760)), 0.5, 8, 9)
    h.field(p((556, 760), (556, 700), (800, 690), (862, 664), (890, 620), (912, 590), (985, 574), (1020, 640), (900, 760)), 0.5, 8, 9)
    # Fields that bulge down between the beads.
    h.field(p((152, 216), (584, 216), (598, 254), (660, 284), (660, 450), (548, 450), (548, 384), (150, 384)), -5, 6)
    h.field(p((150, 394), (536, 394), (536, 436), (300, 436), (288, 520), (150, 520)), -5, 6)
    h.field(p((322, 496), (492, 496), (492, 690), (420, 690), (342, 664), (322, 640)), -7, 7)
    h.field(p((588, 486), (742, 486), (742, 640), (790, 676), (588, 688)), -7, 7)
    h.field(p((692, 358), (1018, 358), (1018, 452), (692, 452)), -5, 6)
    h.field(p((780, 482), (1012, 482), (1000, 540), (960, 570), (780, 570)), -5, 6)
    h.field(p((490, 236), (584, 236), (618, 334), (606, 350), (454, 350), (468, 300)), 2, 5)
    # Beads, which stand up on the other side.
    for line, half in (([(507, 440), (507, 626)], 9), ([(570, 440), (570, 642)], 9), ([(318, 478), (498, 478)], 8), ([(582, 466), (1022, 466)], 8), ([(305, 440), (305, 520), (296, 548), (296, 596)], 9), ([(675, 290), (675, 456)], 7),
                       ([(762, 476), (762, 626)], 8), ([(772, 584), (960, 578)], 6), ([(241, 240), (228, 368)], 8), ([(410, 238), (404, 332)], 8), ([(178, 388), (536, 388)], 4), ([(800, 262), (948, 262)], 3), ([(705, 296), (742, 284)], 9)):
        h.band(p(*line), half, 7, 6)
    x, z = p.one(670, 206)
    h.cup(x, z, 92, 2.5, 8)
    # Seats: square for the bolts and what's screwed on, round for the feet that keep the sheet off its neighbors.
    for u0, v0, u1, v1 in ((227, 150, 292, 204), (536, 150, 578, 192), (832, 140, 880, 190), (916, 148, 964, 186), (706, 310, 744, 346), (714, 496, 754, 532)):
        # The two below the engine's lower bar reach up to its ears.
        h.field(p((u0, v0), (u1, v0), (u1, v1), (u0, v1)), 9.5 if u0 in (706, 714) else 15, 6, 6)
    for u, v in ((190, 428), (507, 467), (570, 467), (290, 547), (402, 662), (505, 615), (617, 627), (850, 367), (987, 365), (972, 518), (760, 605), (228, 368), (242, 241), (410, 240), (543, 222), (746, 285)):
        x, z = p.one(u, v)
        h.cup(x, z, 14, 4, 5).cup(x, z, 7, 7, 4)
    # Room below the bolts of the side rails.
    for s in (1, -1):
        h.field([(s * 338, 1478), (s * 432, 1478), (s * 432, 1412), (s * 338, 1412)], -8, 8, 10)
    # The vent's bay, and the tab that joins the two sides of the slit.
    h.field(p((772, 176), (930, 176), (1000, 246), (992, 272), (940, 346), (772, 356), (762, 330), (782, 256)), 5, 5)
    h.field(p((508, 642), (570, 642), (570, 672), (508, 672)), 8, 4, 3)
    slit = [(180, 387), (539, 387), (539, 727), (537, 727), (537, 389), (180, 389)]
    holes = [outline(p(*slit), 0.4, 6), field.disc(*p.one(670, 206), 82, 60)]
    holes += [outline(p(*corners), r, 5) for corners, r in (([(804, 210), (944, 210), (970, 230), (950, 250), (820, 248)], 12), ([(780, 273), (912, 275), (900, 332), (784, 330)], 9), ([(890, 84), (952, 86), (950, 116), (888, 112)], 15), ([(659, 622), (732, 624), (731, 681), (660, 681)], 11),
                                                                       ([(780, 619), (850, 619), (846, 650), (822, 682), (764, 678), (762, 642)], 13), ([(455, 637), (489, 637), (489, 674), (455, 674)], 4), ([(433, 653), (445, 653), (445, 673), (433, 673)], 5))]
    holes += [field.disc(*p.one(u, v), 13, 24) for u, v in ((312, 363), (408, 425), (632, 422), (260, 495), (258, 590), (985, 417), (927, 508))]
    holes += [field.disc(*p.one(u, v), 4.6, 14) for u, v in ((273, 60), (497, 55), (677, 53), (845, 46), (580, 727))]
    geo = field.plate(Geo(), SKIN, outline(p(*ENGINE_EDGE), 9), h, 2.2, holes, 9)
    for u, v, text, tall, turn in ((370, 172, '>PP+PE<', 17, 0), (455, 194, 'FOR SERVICE', 9, 0), (438, 596, 'FOR SERVICE', 10, 0), (722, 98, 'CTR', 12, 0), (541, 292, '51441', 11, 90)):
        letters(geo, h, *p.one(u, v), text, tall, turn)
    return has(geo, 'molding', 'bosses', 'ribs'), h


def vent():
    """The louvered panel in the cover's openings below the transaxle. Toyota's drawing gives its three clips, and the cover's photo its three holes and three slots."""
    p = ENGINE
    h = field.Relief(lambda q: UNDER - 2 + 0 * q[:, 0])
    h.field(p((796, 200), (920, 200), (972, 246), (968, 262), (926, 322), (800, 326), (800, 262)), -5, 5)
    slots = []
    for k, v in enumerate((214, 238, 262, 286, 310)):
        for u0, u1 in ((806, 846), (854, 894), (902, 938 - 6 * max(0, k - 2))):
            if k == 0 and u0 > 900:
                continue
            h.field(p((u0, v - 9), (u1, v - 9), (u1, v + 6), (u0, v + 6)), 3, 7, 2)
            slots.append(outline(p((u0 + 3, v - 11), (u1 - 3, v - 11), (u1 - 3, v - 8), (u0 + 3, v - 8)), 1, 5))
    edge = [(796, 176), (822, 176), (832, 192), (898, 192), (904, 176), (926, 176), (938, 206), (978, 236), (992, 252), (984, 268), (966, 266), (936, 318), (946, 330), (930, 340), (912, 330), (806, 334), (800, 352), (776, 352), (774, 330), (788, 316), (790, 262), (776, 252), (790, 238), (792, 204)]
    return has(field.plate(Geo(), SKIN, outline(p(*edge), 6, 5), h, 2, slots, 7), 'molding', 'bosses', 'ribs'), h


# 51442-12270, from below. Its front holes are the subframe's, and its rear ones the bolts that show in NHTSA's photo.
SUBFRAME = Photo((487, -9, size(0.478, 'measured', 'mm per pixel: three holes of the subframe, ± 2%')), (212, 1310, size(0.492, 'measured', 'from the front holes to the rear ones: ± 3%')))
SUBFRAME_CLIPS = [(91, 208), (487, 212), (915, 210)]


def subframe_plate():
    p = SUBFRAME
    h = field.Relief(lambda q: 168 + 0 * q[:, 0])
    h.field(p((52, 250), (940, 250), (884, 452), (842, 452), (800, 462), (764, 474), (590, 470), (560, 444), (432, 444), (404, 470), (232, 474), (196, 446), (98, 446)), -9, 7, 8)
    h.field(p((354, 160), (440, 160), (440, 262), (354, 262)), -5, 4, 3)
    h.field(p((434, 456), (548, 456), (548, 540), (434, 540)), -5, 4, 3)
    for u in (324, 663):
        h.field(p((u - 15, 264), (u + 15, 264), (u + 13, 458 if u < 500 else 452), (u - 17, 458 if u < 500 else 452)), -7.4, 2, 1)
    edge = [(48, 200), (60, 178), (104, 176), (124, 188), (880, 188), (900, 182), (936, 188), (954, 212), (946, 254), (906, 448), (892, 478), (834, 522), (636, 522), (608, 514), (578, 522), (172, 522), (112, 480), (98, 452), (44, 250)]
    holes = [field.disc(*p.one(u, v), 6, 18) for u, v in ((147, 394), (497, 408), (851, 394))]
    holes += [field.disc(*p.one(u, v), 2.6, 10) for u, v in ((162, 266), (160, 296), (498, 270), (498, 300), (837, 268), (840, 298))]
    holes += [outline(p((178, 485), (202, 485), (202, 500), (178, 500)), 3.4, 3), field.disc(*p.one(806, 492), 3.8, 14)]
    geo = field.plate(Geo(), SKIN, outline(p(*edge), 6, 5), h, 2.2, holes, 7)
    for u, v, text, tall in ((498, 285, '51442', 6), (498, 317, '>PP+E/P-TD20<', 7), (792, 350, '344W', 13)):
        letters(geo, h, *p.one(u, v), text, tall, 0, 0.6)
    # Two ribs across its upper side.
    for v in (268, 298):
        (x0, z0), (x1, _) = p((66, v), (924, v))
        rib(geo, SKIN, toward((0, 160.6, z0 + 6), UP, (1, 0, 0)), (x0, 0), (x1, 0), 7, 2)
    return has(geo, 'molding', 'bosses'), h


# 51444-12050, a used one of a Prius Plus, seen from the wheel: front to the left. Its height is foreshortened.
SIDE = Photo((100, 1962, size(-0.467, 'guessed', 'mm per pixel: as long as it was by the drawing, ± 10%')), (535, 214, size(0.57, 'guessed', 'and up, for a camera that looks down by 35 degrees')))
SIDE_CLIPS = [(865, 120), (455, 141), (225, 458), (507, 476), (777, 497)]


def side_cover(flip):
    """Stands between engine and wheel. Drawn lying, x along the car and z up, then set upright: its height is how far it stands out to the wheel."""
    p = SIDE
    h = field.Relief(lambda q: 0 * q[:, 0])
    h.field(p((168, 228), (206, 222), (330, 160), (430, 150), (440, 190), (600, 200), (860, 150), (884, 250), (826, 470), (740, 470), (700, 462), (590, 482), (556, 430), (470, 430), (440, 474), (290, 470), (240, 420), (188, 440), (128, 440)), 9, 9, 10)
    h.field(p((226, 216), (330, 158), (420, 150), (440, 178), (340, 188), (246, 226)), -7, 7, 4)
    h.band(p((254, 246), (226, 400)), 9, 17, 6).band(p((454, 214), (452, 440)), 11, 17, 6)
    # Where the wheel's side bulges around the drive shaft and its boots.
    h.field(p((620, 230), (800, 190), (850, 250), (806, 430), (700, 440), (640, 380)), 18, 34, 26)
    h.band(p((668, 232), (756, 296)), 5, 26, 10).band(p((700, 318), (652, 396)), 7, 8, 12)
    for u, v in SIDE_CLIPS:
        h.cup(*p.one(u, v), 9, 0, 6)
    edge = [(156, 236), (212, 212), (220, 188), (322, 142), (336, 128), (490, 128), (500, 136), (690, 126), (856, 98), (880, 108), (886, 140), (908, 226), (902, 300), (870, 430), (838, 500), (824, 536), (748, 530), (732, 494), (642, 488), (628, 520), (440, 498), (250, 482), (170, 478), (102, 470)]
    flat = field.plate(Geo(), 'plastic-black', outline(p(*edge), 6), h, 2.2, (), 7)
    turn = Matrix(((0, flip, 0, flip * 505), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1)))
    geo = Geo().put(flat, turn)
    for u, v, text, tall, down in ((516, 285, '>PE-HD<', 17, 1), (350, 322, '344W', 15, 0), (348, 370, '51444' if flip > 0 else '51443', 9, 0)):
        z, y = p.one(u, v)
        out = float(h(np.array([[z, y]]))[0]) + 2.2
        x = V((0, -1, 0)) if down else V((0, 0, -flip))
        raised(geo, 'plastic-black', toward((flip * (505 + out), y, z), (flip, 0, 0), x), text, tall, 0.8)
    return has(geo, 'molding', 'bosses', 'ribs')


# 58166-47020, the left front one, new, from below. Its two long clips are behind, its bolt and a clip at the front inner corner, and a pair at the outer one.
FLOOR_FRONT = Photo((45, 205, size(0.67, 'guessed', 'mm per pixel: from the tunnel\'s rail to the sill, ± 8%')), (590, 926, size(0.65, 'guessed', 'from behind the subframe to where the rear one starts')))
FRONT_EDGE = [(64, 592), (112, 590), (150, 624), (216, 634), (226, 606), (252, 606), (256, 664), (350, 680), (366, 704), (560, 692), (572, 656), (606, 646), (644, 664), (652, 712), (606, 792), (592, 850), (596, 1056), (690, 1206), (764, 1310), (772, 1440), (770, 1652), (44, 1676), (40, 960), (42, 760), (58, 740)]
REAR_EDGE = [(44, 1690), (770, 1690), (780, 1760), (776, 2380), (716, 2470), (640, 2496), (560, 2440), (400, 2440), (330, 2500), (120, 2520), (44, 2440)]
# Which spots each has: pairs of clip and grommet, long clips, bolt, small clip, nut.
FRONT_SPOTS = {'pair': [(606, 688)], 'long': [(238, 1566), (646, 1546)], 'bolt': [(291, 714)], 'small': [(92, 604)]}
COVERS = {
    'front-left': (1, FRONT_EDGE, FRONT_SPOTS),
    'front-right': (-1, FRONT_EDGE, FRONT_SPOTS),
    'rear-left': (1, REAR_EDGE, {'pair': [(400, 2050), (690, 2330)], 'nut': [(560, 1740)]}),
    'rear-right': (-1, REAR_EDGE, {'pair': [(400, 2050)]})
}


def floor_cover(name):
    """Three long beads that swing outward to the front wheel, a joint across, and a wall around that steps up to the floor."""
    flip, edge, spots = COVERS[name]
    p = lambda *some: [(flip * x, z) for x, z in FLOOR_FRONT(*some)]
    front = name.startswith('front')
    h = field.Relief(lambda q: FLOOR + 0 * q[:, 0])
    if front:
        beads = [[(140, 690), (142, 1000), (156, 1280), (222, 1510)], [(356, 1180), (376, 1400), (430, 1640)], [(464, 760), (474, 960), (560, 1200), (640, 1500)]]
        fields = [([(222, 784), (360, 784), (360, 1140), (226, 1130)], -3), ([(60, 830), (108, 830), (112, 1268), (60, 1268)], -3), ([(60, 1296), (150, 1296), (190, 1440), (60, 1440)], -3), ([(250, 676), (346, 690), (346, 770), (250, 770)], 12), ([(56, 752), (112, 752), (112, 818), (56, 818)], 12), ([(56, 1550), (112, 1550), (112, 1626), (56, 1626)], 12)]
        cross = [[(50, 1282), (740, 1282)], [(170, 782), (590, 782)]]
        dots = [(78, 954), (294, 953), (533, 953), (98, 1478), (299, 1472), (512, 1466), (701, 1462), (420, 770)]
        clamps = [(62, 1006), (62, 1212), (62, 1416), (552, 884), (650, 1160)]
    else:
        beads = [[(222, 1720), (300, 1960), (340, 2200), (350, 2400)], [(430, 1720), (500, 1960), (536, 2200), (540, 2400)], [(610, 1720), (680, 1960), (700, 2240)], [(120, 1720), (160, 1960), (170, 2400)]]
        fields = [([(60, 1830), (110, 1830), (130, 2080), (60, 2080)], -3), ([(560, 2110), (660, 2110), (670, 2220), (570, 2220)], -3), ([(200, 2130), (300, 2130), (306, 2380), (210, 2380)], -3)]
        cross = [[(50, 2096), (770, 2096)], [(50, 1800), (770, 1800)]]
        dots = [(90, 1960), (250, 2030), (420, 1900), (600, 2060), (470, 2300), (250, 2300), (740, 1900)]
        clamps = [(62, 1760), (62, 2000), (62, 2240), (756, 1960), (756, 2200)]
    for corners, high in fields:
        h.field(p(*corners), high, 6, 6)
    for line in cross:
        h.band(p(*line), 1.2, 3.5, 3)
    for line in beads:
        smooth = [(q.x, q.y) for q in spline([V((x, z, 0)) for x, z in p(*line)], 25)]
        h.band(smooth, 13, 7, 5)
    for u, v in clamps:
        x, z = p((u, v))[0]
        h.band([(x - 14, z), (x + 14, z)], 5, 10, 5)
    # The outer wall: the last centimeter steps up.
    round_ = outline(p(*edge), 14)
    wall = lambda q: 12 * (1 - field.ramp(field.off(q, round_), 4, 13))
    low = h.base
    h.base = lambda q: low(q) + wall(q)
    seats = [p(spot)[0] for group in spots.values() for spot in group]
    for kind, group in spots.items():
        for spot in group:
            x, z = p(spot)[0]
            h.cup(x, z, 25 if kind in ('pair', 'long') else 14, 9, 7)
    if not front:
        # Its two towers in front and one behind reach up to the floor's studs.
        for spot in ((250, 1740), (560, 1740), (640, 2420)):
            x, z = p(spot)[0]
            h.cup(x, z, 15, 20, 16)
    holes = [field.disc(x, z, 4.4, 14) for x, z in seats] + [field.disc(*p(dot)[0], 5, 14) for dot in dots]
    geo = field.plate(Geo(), SKIN, round_, h, 2.4, holes, 9, (2.0, 5.0, 9.0))
    text = [(400, 940, '58166' if flip > 0 else '58165', 14, 90), (300, 1360, 'FR', 30, 0)] if front else [(430, 1990, 'FR', 30, 0), (410, 2320, '58168' if flip > 0 else '58167', 14, 90)]
    for u, v, word, tall, turn in text:
        letters(geo, h, *p((u, v))[0], word, tall, turn)
    return has(geo, 'molding', 'bosses', 'ribs'), h


def at(height, x, z):
    return V((x, float(height(np.array([[x, z]], float))[0]), z))


def grommet(p):
    """The white half of a clip pair, which sits in the floor: a collar on four legs that spread when the pin goes in."""
    on = toward(p, UP)
    g = revolve(Geo(), 'plastic-white', [(4.6, 3), (12, 3), (12.4, 3.4), (12.4, 4.6), (12, 5), (8, 5.4), (7.6, 7), (4.6, 7)], on, 24)
    for k in range(4):
        leg = on @ Matrix.Rotation(math.pi / 2 * k, 4, 'Z')
        loft(g, 'plastic-white', [[leg @ V((x, y, z)) for x, y in ((r - 1.6, -2.6), (r, -2.6), (r, 2.6), (r - 1.6, 2.6))] for z, r in ((6.6, 7.2), (9, 7.6), (12.5, 8.6), (13.6, 8.2), (17, 6.4))])
    return has(g, 'clips')


def pin(p, r=11, long=17):
    """The black half: a flat head with a slot for a screwdriver across, and a barbed shaft."""
    on = toward(p, DOWN)
    g = Geo()
    slab(g, 'plastic-black', circle(0, 0, r, 28), 2.6, on, [rect(-r * 0.55, r * 0.55, -1.2, 1.2, 0.5, 2)], 0.6)
    revolve(g, 'plastic-black', [(0, -0.2), (r * 0.7, -0.2), (r * 0.7, 0.8), (0, 0.8)], on, 24)
    up = toward(p, UP)
    revolve(g, 'plastic-black', [(0, 0), (4, 0), (4, long * 0.45), (4.4, long * 0.5), (3.4, long * 0.62), (4.2, long * 0.68), (2.6, long), (0, long)], up, 16)
    return has(g, 'clips')


def clips(name, root, spots, draw):
    """Clips of our own shape: each pulls out downward."""
    for k, p in enumerate(spots, 1):
        on = f'{name}-{k}' if len(spots) > 1 else name
        part(on, root, p, draw(p), moves=True, out=[0, -0.22, 0])


def build():
    begin((0, 0, 0))
    with bay.in_car():
        root = 'under-covers'
        node(root)
        geo, height = engine_cover()
        part('engine-under-cover', root, (0, UNDER, 1640), geo, out=[0, -0.16, 0])
        bolts('engine-under-cover-clip', root, [at(height, *p) for p in ENGINE(*ENGINE_CLIPS)], DOWN, 'push-clip-9046707220', way=[0, -0.24, 0])
        for k, p in enumerate(ENGINE(*ENGINE_BOLTS), 1):
            on = mount(f'mount-engine-under-cover-bolt-{k}', root, at(height, *p), DOWN)
            spot = at(height, *p)
            part(f'engine-under-cover-bolt-{k}', on, spot, fastener(Geo(), toward(spot, DOWN), 10, 5, 3, 16, 9), moves=True, out=bay.turned_out(on, [0, -0.24, 0]))
        geo, height = vent()
        x, z = ENGINE.one(880, 262)
        part('engine-under-cover-flap', root, (x, UNDER - 3, z), geo, out=[0, -0.3, 0])
        bolts('engine-under-cover-flap-clip', root, [at(height, *p) for p in ENGINE(*VENT_CLIPS)], DOWN, 'push-clip-9046707220', way=[0, -0.36, 0])
        geo, height = subframe_plate()
        part('subframe-under-cover', root, (-10, 168, 1240), geo, out=[0, -0.16, 0])
        bolts('subframe-under-cover-clip', root, [at(height, *p) for p in SUBFRAME(*SUBFRAME_CLIPS)], DOWN, 'push-clip-9046707220', way=[0, -0.24, 0])
        for side, flip in (('left', 1), ('right', -1)):
            part(f'engine-side-cover-{side}', root, (flip * 505, 340, 1760), side_cover(flip), out=[flip * 0.16, -0.05, 0])
            bolts(f'engine-side-cover-{side}-clip', root, [V((flip * 507.5, y, z)) for z, y in SIDE(*SIDE_CLIPS)], (flip, 0, 0), 'push-clip-9046707220', way=[flip * 0.24, -0.05, 0])
        groups = {'pair': [], 'long': [], 'bolt': [], 'small': [], 'nut': []}
        for name, (flip, edge, spots) in COVERS.items():
            geo, height = floor_cover(name)
            part(f'floor-cover-{name}', root, (flip * 450, FLOOR, 580 if name.startswith('front') else -60), geo, out=[0, -0.16, 0])
            for kind, places in spots.items():
                groups[kind] += [at(height, flip * x, z) for x, z in FLOOR_FRONT(*places)]
        for k, p in enumerate(groups['pair'], 1):
            part(f'floor-cover-grommet-{k}', root, p, grommet(p), out=[0, 0.05, 0])
        clips('floor-cover-pin', root, groups['pair'], pin)
        clips('floor-cover-long-clip', root, groups['long'], lambda p: pin(p, 13, 24))
        bolts('floor-cover-clip', root, groups['small'], DOWN, 'push-clip-9046707214', way=[0, -0.24, 0])
        for k, p in enumerate(groups['bolt'], 1):
            on = mount(f'mount-floor-cover-bolt-{k}', root, p, DOWN)
            part(f'floor-cover-bolt-{k}', on, p, fastener(Geo(), toward(p, DOWN), 12, 6, 4, 20, 11), moves=True, out=bay.turned_out(on, [0, -0.24, 0]))
        for p in groups['nut']:
            on = mount('mount-floor-cover-nut', root, p, DOWN)
            part('floor-cover-nut', on, p, revolve(Geo(), 'steel-zinc-plated', [(3, 0), (10, 0), (10, 1.6), (5.8, 1.8), (5.8, 7), (3, 7)], toward(p, DOWN), 24), moves=True, out=bay.turned_out(on, [0, -0.24, 0]))


# Clips sit in their holes, also in those of the subframe.
MEANT = [('front-subframe', 'engine-under-cover-clip'), ('front-subframe', 'subframe-under-cover-clip'), ('engine-under-cover', 'engine-under-cover'), ('engine-side-cover', 'engine-side-cover'), ('floor-cover', 'floor-cover')]


if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'under-covers.glb'))
