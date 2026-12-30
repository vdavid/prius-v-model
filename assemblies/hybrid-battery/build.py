"""
The hybrid battery of a Prius Plus (ZVW40, lithium-ion, 56 cells), built from the named sizes below:

    blender/make.sh hybrid-battery

X counts from the front-most point of the case. Everything is drawn by this script: no picture and no hand-made file
goes in. See CLAUDE.md beside this.
"""
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
from bay import carve, inside_out, toward
from details import bolt, clip, facing, flag, has, hexhead, label, loom, molded, pins, plug, raised, rib, ribs, seam_line, taped, tie, wires
from kit import Geo, Press, Profile, begin, box, circle, fillet, finish, frame, lathe, loft, mesh_of, node, rect, sheet, size, slab, tube

# ---------------------------------------------------------------- Sizes

CASE_LENGTH = size(830, 'published', 'case without the air ducts behind it')
FLANGE_WIDTH = size(220, 'published', 'over the floor flanges')
TOTAL_HEIGHT = size(370, 'published', "from the guides' pins below the floor up to the nuts on the lid. Toyota gives no end points: the brackets that we took for the top stand only 20 mm above the lid")
CELL = size((14, 111, 112), 'published', 'one cell: along the car, across, up')
CELLS_PER_BLOCK = size(7, 'published', 'the battery ECU has eight chips that watch seven cells each')
BLOCKS_PER_STACK = size(4, 'measured', 'two stacks of 28 cells')

BODY = size(92, 'measured', 'half the width of the tall box')
LID = size(336, 'measured', 'height of the tall box; three photos fitted together say 338')
SHELL_FRONT = size(236, 'measured', 'where the tall box starts; the fit says 234')
NOSE_TOP = size(186, 'measured', 'height of the low nose')
SHIELD = size((174, 186, 220, 264), 'measured', 'the step from the nose up to the lid: foot, neck, shoulder, end')
WINDOW = size((58, 144, 2, 72), 'measured', "the service plug's hole in the nose: X from, X to, Y from, Y to")
PITCH = size(17.5, 'measured', 'from cell to cell; 17 to 18')
STACK_FRONT = size(268, 'measured', "front of the first cell; the straps' places fit within 10")
STACK_FLOOR = size((22, 170), 'measured', 'bottom of the lower and the upper cells')
RECESS = size((308, 743, 145, 218, 7), 'measured', "the sides' long recess: X from, X to, Z from, Z to, depth")
RECESS_RIBS = size(((442, 476), (589, 624)), 'measured', 'what divides the recess into three')
SIDE_BOLTS = size(((339, 173), (417, 203), (494, 174), (535, 202), (569, 175), (650, 204), (718, 177)), 'measured', 'X, Z')
LOW_RIBS = size((348, 476, 590, 700), 'measured', 'X of the ribs across the band below; off one photo')
LOW_BOLTS = size(((415, 48), (532, 48), (645, 48)), 'measured', 'X, Z')
SIDE_BRACKETS = size((393, 670), 'measured', 'X of the two small bridges in the recess, at Z 177')
TOP_STEPS = size(((321, 345), (391, 466), (535, 603), (703, 760)), 'measured', 'the pressed fields along the upper edge')
CREASE = size(66, 'measured', 'below it, the sides step in')
FLANGE_HOLES = size((120, 456, 818), 'measured', 'X of the holes that bolt the pack to the floor')
FLANGE_BOLTS = size((47, 222, 358, 514, 669), 'measured', 'X')
LID_BRACKETS = size((405, 670), 'measured', 'X of the two brackets on the lid')
BRACKET_HIGH = size(18, 'measured', 'how far their ears stand above the lid; two photos')
GUIDES = size((120, 590), 'guessed', "X of the two plastic guides below the floor: only the catalog's dashed lines say where")
LABEL_LEFT = size((298, 497, 228, 288), 'measured', 'X from, X to, Z from, Z to')
LABEL_RIGHT = size((412, 764, 228, 291), 'measured', 'X from, X to, Z from, Z to')
MOUTH = size((33, 98, 69, (76, 227)), 'measured', 'rear air openings: width, height, distance from the middle, heights')
RAIL = size((150, 168), 'measured', 'the steel rail between the stacks')
BUS_ROW = size((35, 30, 18), 'measured', 'orange covers: distance from the middle, width, height')
ECU = size((38, 186, 28, 152), 'measured', 'X from, X to, Z from, Z to; it stands along the left wall')

DUCT_DEPTH = size(58, 'guessed', 'how far the rear ducts stick out')
DUCT_FOOT = size((8, -42), 'guessed', 'how low the left and the right duct reach')
CHANNEL = size((59, 82), 'guessed', "the air channels beside the cells: inner and outer distance from the middle")
END_PLATE = size(768, 'guessed', 'X of the pressed plates behind the stacks')
CELL_LOOK = size('plain aluminum, vent in the middle of the lid', 'guessed', 'no photo of a bare cell from this pack')
RELAY_BLOCK = size((4, 180, -48, 82, 12, 103), 'guessed', 'black junction block: X, Y, Z from and to')
SENSORS = size(((1, 338), (1, 545), (0, 545)), 'guessed', 'stack and X of the temperature sensors. That there are three, and where, is a guess')
HOOD = size((-75, -20, 64, 22, 98), 'measured', 'steel hood over the cables: front, Y from, Y to, Z from, Z to. Off the photo from above: as long as it is wide')
POLES = size((24, 66, (10.5, 33.5), 30), 'guessed', "the two poles for the car's cable: X, Z, Y of each, and how far they lean to the front. The cable's lugs are 23 apart")
FOOT = size(((94, 134), (-40, -6), 812), 'guessed', "mouth of the intake duct's foot: Y, Z, and its front end. The catalog's drawing shows it 60 mm lower than the other duct, turned to the front, and farther out")

# Which block sits where isn't published, so this table is ASSUMED: 1 to 4 in the lower stack from front to rear, and
# 5 to 8 in the upper one, back to the front. (stack, place from the front, whether cell 1 is the front one)
BLOCKS_ASSUMED = True
BLOCKS = {
    1: (0, 0, True), 2: (0, 1, True), 3: (0, 2, True), 4: (0, 3, True),
    5: (1, 3, False), 6: (1, 2, False), 7: (1, 1, False), 8: (1, 0, False),
}  # fmt: skip


# ---------------------------------------------------------------- The parts


def wave(x, phase=0):
    """The floor flange's wavy edge: wide where a bolt goes through."""
    near = min(abs(x - b) for b in (*FLANGE_HOLES, *FLANGE_BOLTS))
    t = max(0, min(1, (near - 10) / 26))
    return 9 * t * t * (3 - 2 * t)


def side_shell(side):
    """The tall box's pressed side with its floor flange, and the nose's side plate in front of it."""
    geo = Geo()
    place = lambda u, a, b: (u, side * a, b)
    half = FLANGE_WIDTH / 2
    bend = Profile([(half, 2), (BODY, 2), (BODY, LID), (BODY - 22, LID)], [0, 7, 11, 0], 4, 1)
    z = lambda value: bend.where(1, value, 25)
    x0, x1, z0, z1, deep = RECESS
    # One long field, with two ribs left standing across it.
    presses = [Press(rect(x0, x1, z(z0), z(z1), [24, 28, 28, 24]), -deep, 13)]
    presses += [Press(rect(a - 4, b + 4, z(z0), z(z1), 9, 3), deep * 0.8, 13) for a, b in RECESS_RIBS]
    # The notches along the top run over its edge.
    presses += [Press(rect(a, b, z(LID - 38), bend.length + 12, 7, 3), -4, 6) for a, b in TOP_STEPS]
    presses += [Press(rect(SHELL_FRONT + 26, 862, z(12), z(CREASE), [4, 4, 12, 12]), -5, 8)]
    presses += [Press(rect(x - 9, x + 9, z(12), z(CREASE), 7, 3), 4, 6) for x in LOW_RIBS]
    presses += [Press(circle(CASE_LENGTH + 4, z(183), 27, 20), -5, 8)]
    presses += [Press(rect(SHELL_FRONT - 20, SHELL_FRONT + 22, z(20), bend.length + 12, 6, 3), -4, 7)]
    edge = [Vector((x, wave(x))) for x in range(SHELL_FRONT, CASE_LENGTH + 1, 11)]
    if edge[-1].x < CASE_LENGTH:
        edge.append(Vector((CASE_LENGTH, 0)))
    outline = edge + [Vector((CASE_LENGTH, bend.length)), Vector((SHELL_FRONT, bend.length))]
    holes = [circle(x, 10, 5.5) for x in FLANGE_HOLES if x > SHELL_FRONT]
    sheet(geo, 'steel-galvanized', outline, place, presses, holes, bend)

    for x, height in SIDE_BOLTS:
        bolt(geo, (x, side * (BODY - deep), height), (0, side, 0), washer=17, dab='label-blue')
    for x, height in LOW_BOLTS:
        bolt(geo, (x, side * (BODY - 5), height), (0, side, 0), washer=17, dab='label-blue')
    for x in SIDE_BRACKETS:
        hat = Profile([(x - 30, 1.4), (x - 15, 1.4), (x - 12, 11), (x + 12, 11), (x + 15, 1.4), (x + 30, 1.4)], [0, 2, 2, 2, 2, 0], 1, -1)
        ends = fillet([(168, 0), (187, 0), (187, hat.length), (168, hat.length)], 7, 3)
        sheet(geo, 'steel-zinc-plated', ends, lambda u, a, b: (a, side * (BODY - deep + b), u), (), [circle(177, hat.length / 2, 3.5, 10)], hat)
        for foot in (x - 23, x + 23):
            lathe(geo, 'steel-galvanized', [(4, 0), (3, 1.6)], frame((foot, side * (BODY - deep + 1.4), 177), (1, 0, 0), (0, 0, -side)), 10)
    for x in FLANGE_BOLTS:
        bolt(geo, (x, side * (half - 10), 2), (0, 0, 1), washer=17, dab='label-blue')
    for x in (334, 705):
        box(geo, 'steel-galvanized', x - 8, x + 8, min(side * 87, side * 97), max(side * 87, side * 97), 34, 38, 1)
        box(geo, 'steel-galvanized', x - 8, x + 8, min(side * 94, side * 97), max(side * 94, side * 97), 34, 48, 1)

    # The danger labels: Japanese on the left, English and French with the bin on the right.
    a, b, c, d = LABEL_LEFT if side < 0 else LABEL_RIGHT
    label(geo, frame(((a + b) / 2, side * (BODY + 0.15), (c + d) / 2), (-side, 0, 0), (0, 0, 1)), 'hybrid-battery-a' if side < 0 else 'hybrid-battery-b')
    return geo


def nose_side(side):
    """The nose's side plate: the left cover panel, or the second shield on the right. Deeply stepped, since a flat one this thin would drum."""
    geo = Geo()
    place = lambda u, a, b: (u, side * a, b)
    half = FLANGE_WIDTH / 2
    low = Profile([(half, 2.5), (BODY + 0.6, 2.5), (BODY + 0.6, LID)], [0, 7, 0], 4, 1)
    y = lambda value: low.where(1, value, 25)
    end = SHELL_FRONT + 14
    shape = [(1, 112), (1, 162), (12, NOSE_TOP - 6), (176, NOSE_TOP - 6), (182, 240), (198, 264), (end, 256)]
    top = fillet([(14, y(40)), *((a, y(b)) for a, b in shape), (end, y(22))], [18, 20, 14, 10, 12, 14, 12, 8, 0], 3)
    edge = [Vector((x, wave(x))) for x in range(24, end, 9)] + [Vector((end, wave(end)))]
    outline = edge + top[::-1]
    if side < 0:
        pad = fillet([(46, y(168)), (140, y(166)), (184, y(210)), (220, y(208)), (220, y(108)), (204, y(66)), (62, y(44)), (28, y(84))], [18, 24, 18, 18, 18, 20, 20, 20], 4)
        pads = [Press(pad, 8, 13)]
        bolts = [(230, 86), (27, 48), (15, 138)]
    else:
        pads = [
            Press(fillet([(30, y(166)), (106, y(166)), (106, y(120)), (26, y(120))], 12, 4), 7, 11),
            Press(fillet([(92, y(40)), (150, y(108)), (162, y(108)), (150, y(40))], 8, 4), 5, 8),
            Press(fillet([(172, y(40)), (180, y(160)), (222, y(200)), (224, y(40))], 12, 4), 7, 11),
            Press(circle(60, y(74), 19, 18), 5, 6),
        ]
        bolts = [(236, 60), (128, 140), (15, 138)]
    sheet(geo, 'steel-galvanized', outline, place, pads, [circle(121, 10, 5.5)], low)
    for x, height in bolts:
        bolt(geo, (x, side * (BODY + 0.6), height), (0, side, 0))

    return geo


def guide():
    """A plastic guide below the floor: a ribbed funnel whose pin finds its hole in the car's floor, so that 34 kg come down in the right place."""
    geo = Geo()
    ring = lambda x, y, z, r=2: [Vector((p.x, p.y, z)) for p in rect(-x, x, -y, y, r, 2)]
    loft(geo, 'plastic-black', [ring(24, 20, 0), ring(24, 20, -2), ring(17, 13, -2.2), ring(10, 8, -9), ring(9, 7, -9), ring(16, 12, -1), ring(22, 18, 0)], (False, False))
    lathe(geo, 'plastic-black', [(3, -14), (5.6, -12), (6, -8), (0.1, -7.9)], Matrix.Identity(4), 12)
    for k in range(10):
        box(piece := Geo(), 'plastic-black', 8, 21, -0.6, 0.6, -5, -1.9, 0)
        geo.put(piece, Matrix.Rotation(math.radians(36 * k), 4, 'Z'))
    return has(geo, 'molding', 'ribs')


def plug_cover():
    """The plastic lid over the service plug (the catalog's fifth shield): a shallow hood with a slanted front."""
    geo = Geo()
    a, b, c, d = WINDOW
    top = NOSE_TOP + 36
    rows = [(NOSE_TOP + 4.5, a - 8, b + 32, c - 4, d + 4, 8), (NOSE_TOP + 14, a - 6, b + 31, c - 3, d + 3, 9), (top - 5, a + 4, b + 28, c, d, 10), (top - 1.4, a + 10, b + 24, c + 4, d - 4, 10), (top, a + 16, b + 19, c + 9, d - 9, 9)]
    ring = lambda z, x0, x1, y0, y1, r, by: [Vector((p.x, p.y, z - (by if by and z > NOSE_TOP + 10 else 0))) for p in rect(x0 + by, x1 - by, y0 + by, y1 - by, r - by, 4)]
    loft(geo, 'plastic-black', [*[ring(*row, 1.8) for row in rows[::-1]], *[ring(*row, 0) for row in rows]], (True, True))
    for x in (a + 26, b - 14, b + 4):
        rib(geo, 'plastic-black', Matrix.Translation((x, 0, top - 0.3)), (0, c + 16), (0, d - 16), 2, 1.2)
    return has(geo, 'molding', 'ribs')


def case_top():
    geo = Geo()
    x0, x1 = SHIELD[3] - 12, CASE_LENGTH - 2
    place = lambda u, v, h: (v, u, LID + 1.6 + h)
    presses = [Press(rect(-46, 70, a, b, 9, 3), 3, 6) for a, b in ((290, 372), (438, 515), (530, 636), (704, 790))]
    sheet(geo, 'steel-galvanized', rect(-80, 80, x0, x1, 5, 3), place, presses)
    for x in (276, 532, 816):
        bolt(geo, (x, -62, LID + 1.6), (0, 0, 1), stud=17)
        bolt(geo, (x + (18 if x == 532 else 0), 72, LID + 1.6), (0, 0, 1), stud=17)
    for x in LID_BRACKETS:
        # A low strip with a foot at each end, and beside each foot an ear with a hole, one step higher.
        low, ear, strip = LID + 3, LID + BRACKET_HIGH, LID + 9
        hat = Profile([(-80, low), (-66, low), (-62, ear), (-38, ear), (-33, strip), (33, strip), (38, ear), (62, ear), (66, low), (80, low)], [0, 3, 3, 3, 3, 3, 3, 3, 3, 0], 2, -1)
        middle, half = hat.length / 2, hat.length / 2
        shape = [(x - 17, 0), (x + 17, 0), (x + 17, 18), (x + 24, 24), (x + 24, 50), (x + 14, 60), (x + 14, 2 * half - 60), (x + 24, 2 * half - 50), (x + 24, 2 * half - 24), (x + 17, 2 * half - 18), (x + 17, 2 * half),
                 (x - 17, 2 * half), (x - 17, 2 * half - 18), (x - 24, 2 * half - 24), (x - 24, 2 * half - 50), (x - 14, 2 * half - 60), (x - 14, 60), (x - 24, 50), (x - 24, 24), (x - 17, 18)]  # fmt: skip
        ridge = [Press(rect(x - 6, x + 6, middle - 30, middle + 30, 5, 3), 2, 4)]
        ears = [circle(x, s, 4, 12) for s in (hat.where(0, -50, 40), 2 * half - hat.where(0, -50, 40))]
        sheet(geo, 'steel-galvanized', fillet(shape, 4, 2), lambda u, a, b: (u, a, b), ridge, [circle(x, 8, 3.2, 10), circle(x, 2 * half - 8, 3.2, 10), *ears], hat)
        for y in (-73, 73):
            lathe(geo, 'steel-galvanized', [(4.5, 0), (3.4, 1.8)], frame((x + 9, y, low + 1), (1, 0, 0), (0, 1, 0)), 10)
    # The two tongues at the rear that the ducts hang on.
    for y in (-34, 34):
        slab(geo, 'steel-galvanized', fillet([(y - 14, LID - 34), (y + 14, LID - 34), (y + 14, LID + 1), (y - 14, LID + 1)], [11, 11, 0, 0], 3), 1.6, frame((CASE_LENGTH - 3, 0, 0), (0, 1, 0), (0, 0, 1)), [circle(y, LID - 20, 4, 10)], 0.4)
    label(geo, frame((331, -13, LID + 4.75), (1, 0, 0), (0, 1, 0)), 'hybrid-battery-c')
    return geo


def case_front():
    """Toyota's "shield": the nose's cover, which steps up to the lid."""
    geo = Geo()
    foot, neck, shoulder, end = SHIELD
    top = LID + 4
    bend = Profile([(1, 44), (1, NOSE_TOP), (foot, NOSE_TOP + 2), (neck, 288), (shoulder, top), (end, top)], [0, 14, 9, 22, 14, 0], 4, -1)
    half = BODY + 2
    a, b, c, d = WINDOW
    on = lambda x: bend.where(0, x, 150)
    hole = fillet([(c, on(a)), (d, on(a)), (d, on(b)), (c + 14, on(b)), (c + 14, on(b) - 12), (c, on(b) - 12)], 5, 3)
    presses = [
        # The half with the plug lies lower, and a ridge runs down the front.
        Press(rect(-6, 82, on(18), on(160), [6, 6, 12, 12]), -4, 7),
        Press(fillet([(-42, 12), (-22, 12), (-28, 118), (-34, 118)], 3, 3), 5, 5),
        Press(rect(-34, 40, bend.where(1, 214, 150), bend.where(1, 316, 150), 12), -3, 7),
    ]
    sheet(geo, 'steel-galvanized', fillet([(-half, 26), (-half + 12, 26), (-half + 12, 0.5), (half, 0.5), (half, bend.length), (-half, bend.length)], [0, 0, 0, 0, 0, 0], 1), lambda u, p, q: (p, u, q), presses, [hole, rect(-16, 60, 8, 50, 10, 3), rect(-71, -47, 6, 15, 3, 2)], bend, (-half, half, 9))
    # Its cheeks.
    for side in (-1, 1):
        shape = fillet([(foot + 7, NOSE_TOP - 12), (neck + 8.5, 286), (shoulder + 4, top - 8.6), (end, top - 8.6), (end, 300), (250, 262), (244, 216), (214, 200), (204, NOSE_TOP - 12)], [4, 14, 9, 0, 6, 12, 12, 10, 4], 3)
        sheet(geo, 'steel-galvanized', shape, lambda u, v, h: (u, side * (half - 0.2 + h), v), [Press(circle(224, 238, 15, 16), -1.8, 4)])
        bolt(geo, (224, side * (half - 1.8), 238), (0, side, 0))
    # The arch that the high-voltage cables come out under: open below, as in the photo from above.
    front, y0, y1, z0, z1 = HOOD
    arch = [(y0, z0), *[(p.x, p.y) for p in fillet([(y0, z0), (y0, z1), (y1, z1), (y1, z0)], [0, 20, 20, 0], 5)[1:-1]], (y1, z0)]
    row = lambda x, by: [Vector((x, y + (by if y < (y0 + y1) / 2 else -by) * (1 if z > z0 else 1), z - (by if z > z0 + 1 else 0))) for y, z in arch]
    rows = [row(4, 0), row(front, 0), row(front, 1.4), row(4, 1.4)]
    m = len(arch)
    faces = [(k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i) for k in range(3) for i in range(m - 1)]
    geo.add([v for one in rows for v in one], [f[::-1] for f in faces], 'steel-galvanized')
    # A small arch beside it, where the plug to the car's own wiring comes out.
    small = [(-74, 22), *[(p.x, p.y) for p in fillet([(-74, 22), (-74, 60), (-44, 60), (-44, 22)], [0, 9, 9, 0], 4)[1:-1]], (-44, 22)]
    line = lambda x, by: [Vector((x, y + (by if y < -59 else -by), z - (by if z > 23 else 0))) for y, z in small]
    rows, m = [line(3, 0), line(-9, 0), line(-9, 1.4), line(3, 1.4)], len(small)
    geo.add([v for one in rows for v in one], [(k * m + i, (k + 1) * m + i, (k + 1) * m + i + 1, k * m + i + 1) for k in range(3) for i in range(m - 1)], 'steel-galvanized')
    # The brown sensor on its bracket, with the white plug on its side.
    slope = facing((neck - 2.4, 36, 226), (-1, 0, 0.12), (0, 1, 0))
    sheet(geo, 'steel-zinc-plated', fillet([(-26, -14), (26, -14), (26, 36), (10, 36), (6, 22), (-6, 22), (-10, 36), (-26, 36)], [4, 4, 7, 7, 4, 4, 7, 7], 3), lambda u, v, h: slope @ Vector((u, v, 2 + h)), [Press(rect(-20, 20, -9, 15, 5, 3), 4, 4)], [circle(k * 18, 28, 3, 10) for k in (-1, 1)])
    molded(geo, slope, rect(-46, 38, -10, 12, 2, 2), 6, 20, 'wire-brown', edge=1.5, lip=0, clips=2)
    plug(geo, slope @ Vector((-42, 1, 13)), slope.to_3x3() @ Vector((-1, 0, 0)), (-1, 0, 0), 14, 10, 20, 'plastic-white', ways=0)
    # Holders for the wiring that passes by, each on its small bracket.
    for (x, y, z), way, up in (((152, -52, NOSE_TOP + 2), (1, 0, 0), (0, 0, 1)), ((neck + 2, -50, 262), (0, 1, 0), (-1, 0, 0.12))):
        holder = facing((x, y, z), up, way)
        sheet(geo, 'steel-zinc-plated', fillet([(-30, -8), (14, -8), (14, 8), (-30, 8)], 7, 3), lambda u, v, h: holder @ Vector((u, v, 1.6 + h)), [Press(rect(-12, 10, -5, 5, 4, 3), 1.5, 3)], [circle(-22, 0, 3, 10)])
        body = Geo()
        loft(body, 'plastic-black', [[holder @ Vector((p.x, p.y, h)) for p in rect(-24 + by, 24 - by, -4.5 + by, 4.5 - by, 2, 2)] for by, h in ((0, 3), (0, 7), (1, 8))])
        geo.put(body, Matrix.Identity(4))
        clip(geo, 'plastic-black', holder, 0, 0, 6, 9, 7.4)
    for x, y in ((40, -74), (150, 72), (24, 68)):
        lathe(geo, 'steel-zinc-plated', [(4, 0), (3.4, 1.2), (1.6, 1.4)], facing((x, y, NOSE_TOP + 1.2), (0, 0, 1)), 14)
    label(geo, frame((124, -23, NOSE_TOP + 2.2), (0, 1, 0), (-1, 0, 0)), 'service-plug-caution')
    return geo


def case_base():
    geo = Geo()
    half = FLANGE_WIDTH / 2
    xs = list(range(16, CASE_LENGTH, 9)) + [CASE_LENGTH]
    edge = lambda x: half - 1 - max(wave(x), 26 * max(0, 1 - (x - 16) / 22) ** 2)
    outline = [Vector((x, edge(x))) for x in xs] + [Vector((x, -edge(x))) for x in reversed(xs)]
    presses = [Press(rect(a, b, -66, 66, 12), 4, 8) for a, b in ((50, 220), (262, 420), (440, 598), (618, 776))]
    holes = [circle(x, s * (half - 10), 5.5) for x in FLANGE_HOLES for s in (-1, 1)]
    sheet(geo, 'steel-galvanized', outline, lambda u, v, h: (u, v, 0.2 + h), presses, holes)
    # The cross members that the lower stack stands on.
    for x in (290, 510, 735):
        box(geo, 'steel-zinc-plated', x - 14, x + 14, -78, 78, 2, 20, 3)
    return geo


def cell_mesh():
    """One cell around its own middle, terminals up."""
    geo = Geo()
    thick, wide, tall = CELL
    t, w, h = thick / 2, wide / 2, tall / 2
    outline = lambda by: rect(-t + by, t - by, -w + by, w - by, 2.2 - by, 1)
    # A can with a lid that sits a little deeper than its seam.
    rings = [(0.8, -h), (0, -h + 0.8), (0, h - 0.9), (0.9, h), (1.9, h - 0.9)]
    loft(geo, 'aluminum-machined', [[(p.x, p.y, z) for p in outline(by)] for by, z in rings])
    raised = lambda x, y0, y1, up: loft(geo, 'aluminum-machined', [[(p.x, p.y, z) for p in rect(-x + by, x - by, y0 + by, y1 - by, 1.4, 1)] for by, z in ((0, h - 1), (0.6, h - 0.9 + up))], (False, True))
    raised(3.4, -9, 9, 0.9)
    for y in (-BUS_ROW[0], BUS_ROW[0]):
        raised(4.4, y - 8, y + 8, 2.4)
        lathe(geo, 'aluminum-machined', [(2.6, 1), (2.2, 13)], frame((0, y, h), (1, 0, 0), (0, 1, 0)), 6)
    return geo


def spacers_mesh():
    """The black frames of one block, around its middle: they hold seven cells apart, and air passes between their ribs."""
    geo = Geo()
    _, wide, tall = CELL
    w, h = wide / 2, tall / 2
    long = CELLS_PER_BLOCK * PITCH / 2
    gap = PITCH - CELL[0]
    for k in range(CELLS_PER_BLOCK):
        x = -long + (k + 1) * PITCH - gap / 2
        box(geo, 'plastic-black', x - 0.5, x + 0.5, -w + 1, w - 1, -h + 1, h - 1, 0)
        # The lowest and the highest rib close the gap: air has to go straight across, from one side's channel to the other's.
        for z in (-h + 4, *(-h + 21 + r * 17.5 for r in range(5)), h - 8):
            box(geo, 'plastic-black', x - gap / 2 + 0.05, x + gap / 2 - 0.05, -w - 0.6, w + 0.6, z - 1.3, z + 1.3, 0)
    for side in (-1, 1):
        for z0, z1 in ((-h - 1.5, -h + 10), (h - 12, h - 0.5)):
            box(geo, 'plastic-black', -long, long, min(side * (w - 2.7), side * (w + 2.4)), max(side * (w - 2.7), side * (w + 2.4)), z0, z1, 0)
            for k in range(CELLS_PER_BLOCK if z0 > 0 else 0):
                x = -long + (k + 0.5) * PITCH - gap / 2
                box(geo, 'plastic-black', x - 4.6, x + 4.6, min(side * (w + 1), side * (w + 3.6)), max(side * (w + 1), side * (w + 3.6)), z0 + 2.5, z1 - 2.5, 0)
    return geo


def bus_row(shifted):
    """One row of clip-together orange covers over a stack, the plates in them, and the nuts. Every plate joins two cells."""
    geo = Geo()
    _, wide, tall = BUS_ROW
    count = BLOCKS_PER_STACK * CELLS_PER_BLOCK
    half = count * PITCH / 2
    center = lambda k: -half + k * PITCH + CELL[0] / 2
    groups = [[0], *[[k, k + 1] for k in range(1, count - 1, 2)], [count - 1]] if shifted else [[k, k + 1] for k in range(0, count, 2)]
    for cells in groups:
        a, b = center(cells[0]) - PITCH / 2 + 0.6, center(cells[-1]) + PITCH / 2 - 0.6
        holes = [rect(center(k) - 5.6, center(k) + 5.6, -7, 6) for k in cells]
        slab(geo, 'plastic-orange', rect(a, b, -wide / 2, wide / 2), 3, frame((0, 0, 7), (1, 0, 0), (0, 1, 0)), holes, 0.6, False)
        # The tall outer wall with its clip, and the low inner one.
        box(geo, 'plastic-orange', a, b, wide / 2 - 2.4, wide / 2, -4, tall - 1.5, 0.7)
        box(geo, 'plastic-orange', (a + b) / 2 - 5, (a + b) / 2 + 5, wide / 2 - 0.4, wide / 2 + 1.6, 0, tall - 5, 0)
        box(geo, 'plastic-orange', a + 1.5, b - 1.5, wide / 2 - 7, wide / 2 - 2, 9.6, tall, 0)
        box(geo, 'plastic-orange', a, b, -wide / 2, -wide / 2 + 2, 0, tall - 5, 0)
        box(geo, 'copper', a + 3.5, b - 3.5, -8.5, 7.5, 2.2, 4, 0)
        for k in cells:
            hexhead(geo, frame((center(k), 0, 4), (1, 0, 0), (0, 1, 0)), 10, 5.5, grade='4T')
    return has(geo, 'molding', 'clips')


STACK_LENGTH = BLOCKS_PER_STACK * CELLS_PER_BLOCK * PITCH
STACK_MIDDLE = STACK_FRONT + STACK_LENGTH / 2


def stack_frame(tier):
    """What presses 28 cells together: end plates, the strips along the edges, and a strap after every seventh cell."""
    geo = Geo()
    floor = STACK_FLOOR[tier]
    middle, top = floor + CELL[2] / 2, floor + CELL[2]
    rear = STACK_FRONT + STACK_LENGTH
    box(geo, 'steel-zinc-plated', STACK_FRONT - 8, STACK_FRONT + 0.2, -58, 58, floor - 2, top + 1, 2)
    box(geo, 'steel-zinc-plated', rear, rear + 6, -58, 58, floor - 2, top + 1, 2)
    for x in (-18, 18):
        for z in (30, 82):
            bolt(geo, (STACK_FRONT - 8, x * 1.6, floor + z), (-1, 0, 0))
    for side in (-1, 1):
        y = sorted((side * 58.2, side * 60))
        for z0, z1 in ((floor + 1, floor + 4), (top - 3, top + 1)):
            box(geo, 'steel-zinc-plated', STACK_FRONT - 6, rear + 5, *y, z0, z1, 0.6)
        for k in range(1, BLOCKS_PER_STACK):
            x = STACK_FRONT + k * CELLS_PER_BLOCK * PITCH - (PITCH - CELL[0]) / 2
            box(geo, 'steel-zinc-plated', x - 5, x + 5, *sorted((side * 58, side * 60.6)), floor, top - 1, 0.8)
            box(geo, 'steel-zinc-plated', x - 9, x + 9, *sorted((side * 58, side * 63)), top - 9, top - 3, 1)
    # The pressed plate that closes the stack behind, between the two air openings.
    base = floor - 6
    place = lambda u, v, h: (END_PLATE + h, u, v)
    outline = fillet([(-52, base), (52, base), (52, base + 118), (66, base + 126), (66, base + 142), (-66, base + 142), (-66, base + 126), (-52, base + 118)], [0, 0, 6, 6, 4, 4, 6, 6], 3)
    presses = [Press(fillet([(-36, base + 16), (36, base + 16), (36, base + 112), (-36, base + 112)], 14), 9, 11), Press(rect(-24, 24, base + 58, base + 74, 7), -4, 6)]
    sheet(geo, 'steel-zinc-plated', outline, place, presses)
    for y in (-22, 22):
        for z in (30, 98):
            bolt(geo, (END_PLATE + 9, y, base + z), (1, 0, 0))
    # Its foot, bolted to what it stands on.
    foot = [Vector((p.x, p.y)) for p in fillet([(-60, END_PLATE), (60, END_PLATE), (52, 806), (20, 812), (0, 800), (-20, 812), (-52, 806)], [0, 0, 8, 8, 14, 8, 8], 3)]
    slab(geo, 'steel-zinc-plated', foot, 1.6, frame((0, 0, base), (0, 1, 0), (-1, 0, 0)) @ Matrix.Diagonal((1, -1, 1, 1)), (), 0.4)
    for y in (-34, 34):
        bolt(geo, (797, y, base + 1.6), (0, 0, 1), stud=16)
    return geo


def rails():
    """The steel rails between the stacks: the upper one stands on them."""
    geo = Geo()
    low, high = RAIL
    dips = (300, 455, 545, 690)
    for side in (-1, 1):
        bend = Profile([(80, low - 14), (80, high), (56, high)], [0, 5, 0], 3, 1)

        def edge(x):
            t = max(0, 1 - min(abs(x - d) for d in dips) / 36)
            return 14 * (1 - t * t * (3 - 2 * t))

        xs = list(range(252, 770, 12)) + [772]
        outline = [Vector((x, edge(x))) for x in xs] + [Vector((772, bend.length)), Vector((252, bend.length))]
        sheet(geo, 'steel-zinc-plated', outline, lambda u, a, b: (u, side * a, b), (), [circle(d, 9, 3.6, 10) for d in dips], bend)
        # The feet of the upper stack, which the case's side bolts reach.
        for x in (417, 535, 650):
            tab = fillet([(x - 21, high - 2), (x + 21, high - 2), (x + 21, high + 18), (x + 7, high + 18), (x + 5, high + 23), (x - 5, high + 23), (x - 7, high + 18), (x - 21, high + 18)], [5, 5, 5, 2, 2, 2, 2, 5], 2)
            place = frame((0, side * 80.4, 0), (1, 0, 0), (0, 0, 1)) if side < 0 else Matrix(((1, 0, 0, 0), (0, 0, 1, 80.4), (0, 1, 0, 0), (0, 0, 0, 1)))
            slab(geo, 'steel-zinc-plated', tab, 2, place, [circle(x, high + 8, 4, 10)], 0.5)
    for x in (300, 510, 725):
        box(geo, 'steel-zinc-plated', x - 12, x + 12, -78, 78, high - 7, high - 1.5, 1.5)
    return geo


def channel(side):
    """The black air channels along one side of both stacks, up to their mouths in the rear. Air comes in on the right, goes between the cells, and leaves on the left."""
    geo = Geo()
    inner, outer = CHANNEL
    wide, tall, off, heights = MOUTH
    edge = inner + 2
    for tier, floor in enumerate(STACK_FLOOR):
        lo, hi = floor + 6, floor + 102
        shape = fillet([(edge, lo), (outer, lo), (outer, hi), (edge, hi), (edge, hi - 1.8), (outer - 1.8, hi - 1.8), (outer - 1.8, lo + 1.8), (edge, lo + 1.8)], [0, 8, 8, 0, 0, 6.2, 6.2, 0], 3)
        loft(geo, 'plastic-black', [[(x, side * p.x, p.y) for p in shape] for x in (STACK_FRONT - 4, 763)])
        for k in range(3):
            rib(geo, 'plastic-black', frame((0, side * (outer - 0.1), 0), (1, 0, 0), (0, 0, -side)), (STACK_FRONT + 14, -side * (lo + 24 + k * 24)), (752, -side * (lo + 24 + k * 24)), 1.5, 5)
        # It's closed in front, and foam seals it against the stack, or the air would take the short way around the cells.
        box(geo, 'plastic-black', STACK_FRONT - 7, STACK_FRONT - 4, *sorted((side * 58, side * outer)), lo, hi, 0.6)
        for x0, x1, a, b in ((STACK_FRONT - 4, 762, lo - 3, lo + 1), (STACK_FRONT - 4, 762, hi - 1.5, hi + 1), (STACK_FRONT - 4, STACK_FRONT + 0.5, lo - 4, hi + 2), (757, 765, lo - 4, hi + 2)):
            box(geo, 'foam', x0, x1, *sorted((side * (57.4 if x1 - x0 > 20 else 55.4), side * (edge + 1))), a, b, 0)
        z0, z1 = heights[tier] - tall / 2, heights[tier] + tall / 2
        y0, y1 = off - wide / 2, off + wide / 2
        ring = lambda x, grow, a=y0, b=y1, c=z0, d=z1: [(x, side * p.x, p.y) for p in rect(a - grow, b + grow, c - grow, d + grow, 9 + grow, 3)]
        start = lambda x, by: [(x, side * p.x, p.y) for p in rect(edge + by / 4, outer - by, lo + by, hi - by, [1, 8 - by, 8 - by, 1], 3)]
        rings = [start(762, 0), ring(776, 0), ring(CASE_LENGTH - 5, 0), ring(CASE_LENGTH - 4, 0.5), ring(CASE_LENGTH - 1, 0.5), ring(CASE_LENGTH, -0.6), ring(CASE_LENGTH, -1.4), ring(776, -1.8), start(762, 1.8)]
        loft(geo, 'plastic-black', [r[::-1] for r in (*rings, rings[0])], (False, False))
    return geo


def duct(side):
    """
    The tall black duct behind one side: it joins the upper and the lower opening. The right one brings the air: its foot reaches below the floor and
    turns to the front, where the long duct from the fan plugs in. The left one lets the warm air out at the carpet.
    """
    geo = Geo()
    back, front = CASE_LENGTH + DUCT_DEPTH, CASE_LENGTH + 2
    foot = DUCT_FOOT[0 if side < 0 else 1]
    wide, tall, off, heights = MOUTH
    low = [(foot, front, back - 3, 49, 96), (foot + 12, front, back - 2, 49, 96), (44, front, back - 2, 48, 95)] if side < 0 else [(foot, front, back - 12, 93, 136), (foot + 12, front, back - 6, 93, 136), (-4, front, back, 90, 134), (30, front, back + 2, 50, 104)]
    # Height, front, rear, and inner and outer edge: a waist between the two openings, and a wedge on top.
    levels = [*low, (62, front, back + 5, 46, 95), (112, front, back + 2, 47, 94), (138, front, back - 10, 49, 92), (170, front, back - 11, 49, 92),
              (196, front, back - 2, 48, 93), (250, front, back - 4, 48, 93), (278, front, back - 10, 49, 92), (290, front, back - 18, 50, 91), (312, front, back - 42, 51, 90), (319, front, back - 48, 54, 87)]  # fmt: skip
    wall = 2
    ring = lambda z, a, b, c, d, by=0: [(p.x, side * p.y, z) for p in rect(a + by, b - by, c + by, d - by, [1.5, max(1.5, min(12, (b - a) / 2.3) - by), max(1.5, min(12, (b - a) / 2.3) - by), 1.5], 3)]
    prism = lambda mat, x0, x1, y0, y1, z0, z1, r: loft(Geo(), mat, [[(x, side * p.x, p.y) for p in rect(y0, y1, z0, z1, r, 3)] for x in (x0, x1)])
    solids = [loft(Geo(), 'plastic-black', [ring(*row) for row in levels])]
    inside = [row for row in levels if levels[0][0] + 6 < row[0] < levels[-1][0] - 6]
    room = [loft(Geo(), 'plastic-black', [ring(levels[0][0] + wall, *levels[0][1:], wall), *[ring(*row, wall) for row in inside], ring(levels[-1][0] - wall, *levels[-1][1:], wall)])]
    y0, y1 = off - wide / 2, off + wide / 2
    cuts = [prism('plastic-black', front - 4, front + 6, y0 + 1, y1 - 1, z - tall / 2 + 1, z + tall / 2 - 1, 8) for z in heights]
    if side > 0:
        (a, b), (c, d), x = FOOT
        solids.append(prism('plastic-black', x, front + 5, a, b, c, d, 6))
        room.append(prism('plastic-black', x - 4, front + 6, a + wall, b - wall, c + wall, d - wall, 5))
    else:
        cuts += [prism('plastic-black', back - 12, back + 12, 56 + k * 12, 65 + k * 12, foot + 7, foot + 40, 3) for k in range(3)]
    carve(geo, 'plastic-black', solids, [*room, *cuts])
    # Foam around both openings, pressed against the channels' mouths.
    for z in heights:
        slab(geo, 'foam', rect(y0 - 5, y1 + 5, z - tall / 2 - 5, z + tall / 2 + 5, 11, 3), 2.6, frame((front - 2.5, 0, 0), (0, side, 0), (0, 0, side)) @ Matrix.Diagonal((1, side, 1, 1)), [rect(y0 + 0.5, y1 - 0.5, z - tall / 2 + 0.5, z + tall / 2 - 0.5, 8, 3)], 0)
    # Blow-molded in two halves: the seam runs down its rear, and its name stands on it.
    ends = [(b + 0.5, side * (c + d) / 2, z) for z, a, b, c, d in levels[2:-1]]
    for (xa, ya, za), (xb, yb, zb) in zip(ends, ends[1:]):
        loft(geo, 'plastic-black', [[(x + w, y + t, z) for w, t in ((-0.6, -0.8), (0.5, -0.4), (0.5, 0.4), (-0.6, 0.8))] for x, y, z in ((xa, ya, za), (xb, yb, zb))], (False, False))
    outer = frame((front + (back - front) / 2 - 4, side * 93, 226), (-side, 0, 0), (0, 0, 1))
    raised(geo, 'plastic-black', outer, 'LH' if side < 0 else 'RH', 14, 1.4)
    raised(geo, 'plastic-black', outer @ Matrix.Translation((0, -20, 0)), '>PE-HD<', 5, 0.8)
    has(geo, 'molding', 'parting-line')
    # The tongue that hangs on the case, and the strap that joins the two ducts in the middle, with its screw.
    ear = fillet([(side * 48, LID - 34), (side * 21, LID - 34), (side * 21, LID - 6), (side * 58, LID - 6), (side * 62, LID - 24), (side * 62, LID - 34)], [2, 8, 11, 6, 3, 2], 3)
    flat = lambda x: Matrix(((0, 0, 1, x), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    slab(geo, 'plastic-black', ear, 3, flat(front), (), 0.6)
    bolt(geo, (front + 3, side * 34, LID - 20), (1, 0, 0))
    x = front + (14 if side > 0 else 17.2)
    slab(geo, 'plastic-black', fillet([(side * 51, 143), (side * -9, 143), (side * -9, 165), (side * 51, 169)], [1, 9, 9, 1], 3), 3, flat(x), (), 0.6)
    if side < 0:
        bolt(geo, (x + 3, 0, 154), (1, 0, 0))
    return geo


def ecu():
    geo = Geo()
    x0, x1, z0, z1 = ECU
    # Its frame: x up, y to the rear, z out of the lid.
    up = frame((0, -86, 0), (0, 0, 1), (1, 0, 0))
    lid = lambda by, h: [up @ Vector((p.x, p.y, h)) for p in rect(z0 + by, z1 - by, x0 + by, x1 - by, 12, 4)]
    loft(geo, 'aluminum-cast', [lid(0.6, 0), lid(0, 0.6), lid(0, 5), lid(0.8, 5.8)])
    seam_line(geo, 'aluminum-cast', up, rect(z0, z1, x0, x1, 12, 4), 2.6)

    def field(by, h, c=17):
        """The lid's raised field, which leaves out the four corners: the screws are sunk there."""
        a, b, y0, y1 = z0 + by, z1 - by, x0 + by, x1 - by
        shape = [(a + c, y0), (b - c, y0), (b - c, y0 + c), (b, y0 + c), (b, y1 - c), (b - c, y1 - c), (b - c, y1), (a + c, y1), (a + c, y1 - c), (a, y1 - c), (a, y0 + c), (a + c, y0 + c)]
        return [up @ Vector((p.x, p.y, h)) for p in fillet(shape, [6, 6, 9, 6] * 3, 3)]

    loft(geo, 'aluminum-cast', [field(2, 5.4), field(2.6, 7), field(5, 18), field(7, 24), field(9.5, 25.6), field(12, 26)], (False, True))
    for z in (z0 + 10, z1 - 10):
        for x in (x0 + 10, x1 - 10):
            bolt(geo, up @ Vector((z, x, 5.8)), (0, 1, 0), 5)
    pins(geo, 'aluminum-cast', up, [(z0 + 32, x0 + 26), (z0 + 32, x1 - 26), (z1 - 32, x0 + 26)], 25.7)
    reading = up @ Matrix.Translation(((z0 + z1) / 2, (x0 + x1) / 2, 26)) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi, 4, 'Z')
    label(geo, reading @ Matrix.Translation((-22, 14, 0.05)), 'unread-code')
    raised(geo, 'aluminum-cast', reading @ Matrix.Translation((30, -26, -0.1)), '>ADC12<', 6)
    # The slanted steel strap behind it, which holds it on the case by two nuts.
    strap = fillet([(z0 - 14, x0 - 4), (z0 + 4, x0 - 18), (z0 + 24, x0 - 14), (z1 + 14, x1 - 6), (z1 + 16, x1 + 18), (z1 - 4, x1 + 20), (z0 + 2, x0 + 24)], 9, 3)
    slab(geo, 'steel-galvanized', strap, 1.6, up @ Matrix.Translation((0, 0, -2.2)), [circle(z0 - 1, x0 - 6, 3.4, 12), circle(z1 + 5, x1 + 8, 3.4, 12)], 0.4)
    for z, x in ((z0 - 1, x0 - 6), (z1 + 5, x1 + 8)):
        bolt(geo, up @ Vector((z, x, -0.6)), (0, 1, 0), stud=10)
    # One long orange connector with four rows of wires takes the cells' sense wires, the white one goes to the car.
    plug(geo, (134.5, -73, z1 - 9), (0, 0, 1), (0, 1, 0), 68, 14, 19, 'plastic-orange', ways=0)
    for k in range(4):
        molded(geo, frame((109.5 + k * 16.7, -73, z1 + 8), (1, 0, 0), (0, 1, 0)), rect(-7.6, 7.6, -6.4, 6.4, 1, 2), 0, 4.5, 'plastic-orange', edge=0.6, wall=1, lip=0, clips=0)
        rib(geo, 'plastic-orange', frame((109.5 + k * 16.7, -66.2, z1 - 8), (0, 0, 1), (-1, 0, 0)), (0, 0), (16, 0), 1.6, 1.8)
    plug(geo, (72, -73, z1 - 9), (0, 0, 1), (0, 1, 0), 31, 14, 17, 'plastic-white', ways=9, wire=1.5, tail=16)
    # The second white socket, low on its front edge. Nothing is plugged in there on the photos.
    molded(geo, frame((x0 + 9, -72, z0 + 32), (0, 1, 0), (0, 0, 1)), rect(-8, 8, -9, 9, 1.4, 2), 0, 13, 'plastic-white', edge=0.8, wall=1.6, lip=0, clips=0)
    return has(geo, 'casting', 'machined', 'plug')


def relays():
    """The junction block: a black tray with the car's two poles, two big relays, a small one with its resistor, the current sensor, and the plug's socket."""
    geo = Geo()
    x0, x1, y0, y1, z0, z1 = RELAY_BLOCK
    flat = Matrix.Identity(4)
    black = lambda a, b, c, d, low, high, r=3, **more: molded(geo, flat, rect(a, b, c, d, r, 3), low, high, edge=2, wall=2, **{'lip': 0, 'clips': 0, 'draft': 0.6, **more})
    # The tray, round in front, with a sunk screw in each front corner.
    tray = fillet([(x0, y0 + 12), (x0 + 16, y0), (x1, y0), (x1, y1), (x0 + 16, y1), (x0, y1 - 12)], [16, 12, 4, 4, 12, 16], 4)
    molded(geo, flat, tray, z0, z0 + 16, edge=3, wall=2.2, lip=2.5, clips=8, draft=0.8)
    # Its front is a deep block between the two screws, which carries the poles.
    molded(geo, flat, fillet([(x0 + 2, -8), (x0 + 12, -14), (x0 + 40, -14), (x0 + 40, 58), (x0 + 12, 58), (x0 + 2, 52)], [9, 6, 2, 2, 6, 9], 4), z0 + 14, z0 + 35, edge=2.5, wall=2, lip=0, clips=0, draft=1)
    for y in (y0 + 14, y1 - 14):
        bolt(geo, (x0 + 18, y, z0 + 16), (0, 0, 1), 5)
    # The poles stand slanted, each on a flat steel plate, with walls beside them so that no tool can bridge them.
    px, pz, ys, lean = POLES
    slope = lambda y, back=0: toward((px, y, pz), (-math.sin(math.radians(lean)), 0, math.cos(math.radians(lean))), (0, 1, 0)) @ Matrix.Translation((0, 0, -back))
    for y in ys:
        molded(geo, slope(y, 34), rect(-10.4, 10.4, -12, 12, 2, 2), 0, 31.4, edge=1.2, wall=2, lip=0, clips=0, draft=0.4)
        slab(geo, 'steel-zinc-plated', rect(-9.4, 9.4, -10, 10, 3, 1), 2.4, slope(y, 2.4), (), 0.6)
        lathe(geo, 'steel-zinc-plated', [(3, 0), (3, 14), (2.4, 15)], slope(y), 14)
    for y in (ys[0] - 12.2, sum(ys) / 2, ys[1] + 12.2):
        slab(geo, 'plastic-black', fillet([(-13, -28), (13, -28), (13, 5), (-9, 5)], 2, 2), 1.4, slope(y - 0.7) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))), (), 0.3)
    # Two big relays, one for each pole, with their type labels to the computer's side.
    for k in range(2):
        a = x0 + 42 + k * 47
        black(a, a + 44, y0 + 12, y0 + 68, z0 + 14, z1, 2, rib_grid=(0, 0))
        label(geo, frame((a + 22, y0 + 11.6, (z0 + 14 + z1) / 2 + 2), (1, 0, 0), (0, 0, 1)), 'battery-relay')
        for y in (y0 + 26, y0 + 54):
            rib(geo, 'plastic-black', frame((a - 0.1 if k == 0 else a + 44.1, y, z0 + 16), (0, 0, 1), (0, 1 if k == 0 else -1, 0)), (0, 0), (z1 - z0 - 20, 0), 1.2, 1.4)
        # Copper from the pole to its relay.
        box(geo, 'copper', px + 12, a + 8, ys[k] + 1 - 6, ys[k] + 1 + 6, z0 + 17.5, z0 + 19.5, 0.3)
    # The small relay and the long resistor: they fill the inverter gently before the big ones close.
    black(x0 + 137, x0 + 160, y0 + 8, y0 + 34, z0 + 14, z0 + 56, 1.5)
    loft(geo, 'plastic-white', [[Vector((p.x, p.y, z)) for p in rect(x0 + 139 + by, x0 + 152 - by, y0 + 42 + by, y0 + 100 - by, 1.5, 2)] for by, z in ((0.6, z0 + 22), (0, z0 + 22.6), (0, z0 + 33.4), (0.6, z0 + 34))])
    for y in (y0 + 45, y0 + 97):
        box(geo, 'copper', x0 + 144, x0 + 147, y - 0.6, y + 0.6, z0 + 14, z0 + 23, 0)
    # The current sensor: a ring that the thick copper goes through, without touching it.
    block = [rect(-14, 14, -11, 11, 2, 2)]
    slab(geo, 'plastic-black', block[0], 12, frame((x0 + 156, y0 + 114, z0 + 33), (0, 1, 0), (0, 0, 1)), [rect(-8, 8, -4, 4, 1, 1)], 0.8)
    box(geo, 'copper', x0 + 120, x1 - 3, y0 + 107, y0 + 121, z0 + 32, z0 + 34, 0.3)
    plug(geo, (x0 + 162, y0 + 114, z0 + 45), (0, 0, 1), (1, 0, 0), 14, 8, 14, 'plastic-gray', ways=3)
    # The service plug's socket: long and narrow, open on top, in an orange frame on the relays.
    a, b, c, d = WINDOW
    c, d = c + 14, d - 14
    low = z1 + 4
    frame_ = rect(a - 2, b + 8, c - 5, d + 5, 3, 3)
    molded(geo, flat, frame_, z1 - 3, low + 5, 'plastic-orange', edge=1, wall=2, lip=2, clips=4, draft=0.4)
    for x in (a + 12, b - 28):
        for y, way in ((c - 0.6, -1), (d + 0.6, 1)):
            slab(geo, 'plastic-orange', rect(-8, 8, 0, 34, 2, 2), 2.4, frame((x + 8, y, low), (-way, 0, 0), (0, 0, 1)), [rect(-3, 3, 8, 26, 1, 1)], 0.4)
    ring = lambda z, grow: [(p.x, p.y, z) for p in rect(a + 2 - grow, b - 2 + grow, c - grow, d + grow, 3 + grow, 2)]
    loft(geo, 'plastic-black', [ring(low + 4, 0), ring(NOSE_TOP - 9, 0), ring(NOSE_TOP - 8, -0.6), ring(NOSE_TOP - 8, -2), ring(low + 8, -2)], (False, True))
    for x in (a + 18, a + 43, b - 18):
        for y, way in ((c, -1), (d, 1)):
            rib(geo, 'plastic-black', frame((x, y, low + 8), (0, 0, 1), (-way, 0, 0)), (0, 0), (NOSE_TOP - low - 20, 0), 1.4, 1.8)
    # Inside: a wall between its halves, and the copper forks that the plug bridges.
    box(geo, 'plastic-black', (a + b) / 2 - 1, (a + b) / 2 + 1, c + 2, d - 2, low + 8, NOSE_TOP - 50, 0.3)
    for x in (a + 21, b - 21):
        for y in ((c + d) / 2 - 5, (c + d) / 2 + 5):
            box(geo, 'copper', x - 4, x + 4, y - 1, y + 1, low + 8, NOSE_TOP - 46, 0.3)
    # The interlock's small gray plug, on its side.
    plug(geo, (b + 4, c - 6, low + 16), (1, 0, 0), (0, 0, 1), 15, 13, 20, 'plastic-gray', ways=2)
    return has(geo, 'molding', 'plug')


def temperature_sensors():
    """Three small sensors that the battery's computer listens to. Each sits in a clip on the cells' lids, with two thin wires."""
    geo = Geo()
    for tier, x in SENSORS:
        top = STACK_FLOOR[tier] + CELL[2]
        y = -13
        box(geo, 'plastic-black', x - 6, x + 6, y - 5, y + 5, top + 0.3, top + 3.4, 0.6)
        lathe(geo, 'plastic-gray', [(2.6, 0), (2.6, 11), (1.2, 13)], frame((x + 5, y, top + 5.4), (0, 1, 0), (0, 0, 1)), 12)
        clip(geo, 'plastic-black', Matrix.Translation((x - 1, y, top + 3.2)), 0, 0, 5, 7)
        front = [(x + 4, y, top + 5.4), (x - 14, y - 1, top + 6)]
        while front[-1][0] > 330:
            front.append((front[-1][0] - 60, y - 1 + (len(front) % 2), top + 6.4))
        wires(geo, [*front, (274, -18, top + 7), (252, -30, top + 6)], 2, 1.2, ('rubber', 'plastic-white'), 40)
    return has(geo, 'plug', 'clips')


PLUG_HINGE = (WINDOW[0] + 20, 38, NOSE_TOP + 17)


def service_plug():
    """The plug without its lever, by eight photos of three used ones: a bridge with a deep square socket at each end, with rails that lead it in."""
    geo = Geo()
    a, b, c, d = WINDOW
    x0, x1, y0, y1 = a + 8, b - 10, c + 18, d - 18
    top = NOSE_TOP + 14
    here = Matrix.Identity(4)
    molded(geo, here, rect(x0, x1, y0, y1, 2.5, 3), NOSE_TOP - 4, top, 'plastic-orange', edge=1.4, wall=2.2, lip=0, clips=0, draft=0.4)
    for low, high, inner in ((x0 + 0.6, x0 + 24, 1), (x1 - 24, x1 - 0.6, -1)):
        ring = lambda z, by: [Vector((p.x, p.y, z)) for p in rect(low + by, high - by, y0 + 1.5 + by, y1 - 1.5 - by, 2.4, 2)]
        loft(geo, 'plastic-orange', [ring(NOSE_TOP - 20, 2.2), ring(NOSE_TOP - 44, 2), ring(NOSE_TOP - 44, 0.3), ring(NOSE_TOP - 43.5, 0), ring(NOSE_TOP - 2, 0)][::-1], (False, True))
        # Two rails on each side, near the inner edge: they find their grooves before the contacts meet.
        for y, way in ((y0 + 1.5, -1), (y1 - 1.5, 1)):
            for step in (2.4, 6.6):
                x = (high if inner > 0 else low) - inner * step
                rib(geo, 'plastic-orange', frame((x, y, NOSE_TOP - 43), (0, 0, 1), (-way, 0, 0)), (0, 0), (39, 0), 2.6, 1.6)
        box(geo, 'copper', (low + high) / 2 - 4, (low + high) / 2 + 4, 37.4, 38.6, NOSE_TOP - 38, NOSE_TOP - 18, 0.2)
    # The word where the lever starts, and the label, which reads from the front.
    raised(geo, 'plastic-orange', frame((x1 - 9, (y0 + y1) / 2, top), (0, -1, 0), (1, 0, 0)), 'UNLOCK', 7, 0.5)
    label(geo, frame((x0 + 24.5, (y0 + y1) / 2, top + 0.05), (0, -1, 0), (1, 0, 0)), 'service-plug', 33)
    # The pins that the lever's arms turn on.
    for y, way in ((y0, -1), (y1, 1)):
        lathe(geo, 'plastic-orange', [(5, -1), (5, 3), (4.4, 3.6)], frame((PLUG_HINGE[0], y, PLUG_HINGE[2] - 8), (1, 0, 0), (0, 0, -way)), 16)
    return has(geo, 'molding')


def plug_handle():
    """The lever, folded flat: two deep arms whose bent slots pull the plug out, a loop to hold, and the square interlock plug on one arm. It turns on its two round pins, on PLUG_HINGE."""
    geo = Geo()
    x, y, z = PLUG_HINGE
    wide = 24
    for side in (-1, 1):
        arm = fillet([(x - 9, z - 10), (x - 4, z - 12), (x + 8, z - 19), (x + 24, z - 19), (x + 46, z - 5), (x + 46, z + 5), (x - 9, z + 5)], [4, 3, 6, 6, 5, 1, 3], 3)
        # The slot starts flat, so that the lever moves a while before the plug does: that opens the interlock first.
        slot = [(x + 4 + 20 * math.sin(t), z - 17 + 15 * math.cos(t)) for t in (math.radians(8 + 9 * k) for k in range(9))]
        slot += [(x + 4 + 15.6 * math.sin(t), z - 17 + 10.6 * math.cos(t)) for t in (math.radians(80 - 9 * k) for k in range(9))]
        flat = frame((0, y + side * wide + (0 if side < 0 else 3.4), 0), (1, 0, 0), (0, 0, 1))
        slab(geo, 'plastic-orange', arm, 3.4, flat, [[Vector(p) for p in slot], circle(x + 36, z - 5, 2, 10)], 0.4)
        # Its rims, above and along the slanted edge.
        out = y + side * (wide + 3.4)
        box(geo, 'plastic-orange', x - 8, x + 46, *sorted((out - side, out + side * 1.8)), z + 2.6, z + 5, 0.5)
        lathe(geo, 'plastic-orange', [(5.6, 0), (5.6, 1.6), (4.8, 2.4)], frame((x, y + side * (wide + 3.2), z), (1, 0, 0), (0, 0, -side)), 16)
    outline = fillet([(x + 38, y - wide - 1), (x + 90, y - wide + 1), (x + 90, y + wide - 1), (x + 38, y + wide + 1)], [3, 21, 21, 3], 8)
    window = fillet([(x + 52, y - wide + 3.5), (x + 85, y - wide + 5.5), (x + 85, y + wide - 5.5), (x + 52, y + wide - 3.5)], [3, 16.5, 16.5, 3], 8)
    slab(geo, 'plastic-orange', outline, 10, frame((0, 0, z - 5), (1, 0, 0), (0, 1, 0)), [window], 0.8)
    # The small snap at the loop's tip.
    lathe(geo, 'plastic-orange', [(2, -1), (2, 4), (1.4, 4.6)], frame((x + 90, y, z), (0, 1, 0), (0, 0, 1)), 10)
    # The interlock's plug: only when it's in does the car let the relays close.
    shell = [rect(x + 6, x + 20, y - wide - 12, y - wide + 0.5, 1.2, 2), rect(x + 8, x + 18, y - wide - 10, y - wide - 1.5, 0.6, 2)]
    ring = lambda one, h: [Vector((p.x, p.y, h)) for p in one]
    loft(geo, 'plastic-orange', [ring(shell[1], z - 14), ring(shell[1], z - 23), ring(shell[0], z - 23), ring(shell[0], z - 8.6), ring(shell[1], z - 8)], (True, True))
    box(geo, 'plastic-orange', x + 19.5, x + 27, y - wide - 8, y - wide + 0.5, z - 18, z - 9, 0.8)
    return has(geo, 'molding', 'holes')


def wiring():
    """Orange sleeves hold the high voltage, and thin wires in one of them tell the ECU every cell's voltage."""
    geo = Geo()
    top = STACK_FLOOR[1] + CELL[2] + 12
    # From the junction block up to the upper stack, down to the lower one, and from the service plug to both.
    loom(geo, [(150, 30, 80), (178, 34, 104), (200, 34, 150), (214, 30, 220), (232, 24, 276), (262, 12, top + 4), (300, 6, top + 6)], 13)
    loom(geo, [(168, 58, 70), (196, 62, 100), (212, 59, 119)], 11.6)
    loom(geo, [(213, 58, 172), (224, 44, 226), (236, 30, 282), (262, 33, top + 4)], 11.6)
    loom(geo, [(160, 6, 62), (192, 4, 74), (222, 14, 104), (240, 30, 132), (262, 35, 146)], 11.6)
    # The long connector between them, with its deep ribs: twice as thick as the sleeves.
    plug(geo, (213, 60, 146), (0.02, -0.04, 1), (-1, 0, 0), 40, 32, 44, 'plastic-orange', ways=0, mate=8)
    plug(geo, (213, 60, 146), (0, 0, -1), (-1, 0, 0), 35, 27, 34, 'plastic-orange', ways=0, lock=None)
    for y in (48, 55, 65, 72):
        rib(geo, 'plastic-orange', frame((198.4, y, 150), (0, 0, 1), (0, 1, 0)), (0, 0), (34, 0), 2, 2.4)
    # The long cable over the upper stack, between its two rows of covers.
    loom(geo, [(300, 6, top + 6), (360, 2, top + 5), (460, -1, top + 4), (565, 0, top + 4)], 12, near=False)
    # The same over the lower stack.
    low = STACK_FLOOR[0] + CELL[2] + 7
    loom(geo, [(262, 6, low + 4), (300, 2, low), (460, -1, low), (565, 0, low)], 11, near=False)
    # The sense wires: in a sleeve from both stacks, and open just before the ECU's connector.
    loom(geo, [(256, -34, top + 3), (238, -34, 270), (226, -42, 214), (212, -48, 188), (198, -52, 180)], 21)
    taped(geo, [(206, -50, 184), (198, -52, 180), (186, -57, 172)], 22, 'plastic-orange')
    tie(geo, (212, -48, 190), (0.7, 0.2, 0.6), 21.6)
    # The trunk opens like a fan: a short branch in its own sleeve for each row of the connector.
    for k in range(5):
        if k == 4:
            break
        x = 109.5 + k * 16.7
        start, knee = (188, -58 + (k - 1.5) * 2.5, 173), (x + 14, -66, 177 + (k % 2) * 3)
        if k in (1, 2):
            loom(geo, [start, (172, -61, 175 + k), knee], 9)
        else:
            wires(geo, [start, (172, -61, 175 + k), knee], 7, 1.5, twist=70)
        wires(geo, [(knee[0] + 2, knee[1], knee[2] - 0.5), knee, (x + 4, -72, 176), (x, -73, 163)], 7, 1.5, twist=60)
    for at, way, aside in (((214, 30, 220), (0.2, -0.1, 1), -1.5), ((226, -42, 214), (0.4, 0.3, 1), 1.5)):
        flag(geo, at, way, 13.6 if at[1] > 0 else 21.4, aside=aside)
    # The black one to the car's own wiring, in tape and a sleeve, and its white connector.
    wires(geo, [(72, -73, 168), (76, -70, 176), (92, -62, 176)], 7, 1.5, twist=60)
    taped(geo, [(88, -64, 176), (110, -52, 172), (140, -44, 165)], 9)
    loom(geo, [(138, -45, 166), (160, -40, 160), (206, -28, 150), (222, -26, 134)], 9.4, 'plastic-black')
    tie(geo, (160, -40, 160), (1, 0.15, -0.2), 9.8)
    plug(geo, (222, -26, 106), (0, 0, 1), (-1, 0, 0), 22, 17, 24, 'plastic-white', ways=0, mate=8)
    return geo


def busbar_lid():
    """The black sheet over the rear part of the upper stack's covers."""
    geo = Geo()
    z = STACK_FLOOR[1] + CELL[2] + BUS_ROW[2] + 1
    holes = [rect(x, x + 14, y, y + 4) for x, y in ((590, 10), (640, -24), (690, 14), (730, -20))]
    slab(geo, 'plastic-black', fillet([(562, -30), (572, -36), (756, -36), (756, 36), (572, 36), (562, 30)], 4, 2), 2, frame((0, 0, z), (1, 0, 0), (0, 1, 0)), holes, 0.6)
    return geo


# ---------------------------------------------------------------- Put it together


def build():
    middle = CASE_LENGTH / 2
    begin((middle, 0, 0))
    # `out` is the way a part comes off, in meters: x to the car's left, y up, z to the front. For exploded views only: it isn't a motion of the real part.
    table = {str(k): {'stack': ('lower', 'upper')[s], 'place': p + 1, 'cellOneInFront': f} for k, (s, p, f) in BLOCKS.items()}
    node('battery', None, (middle, 0, 0), blocks=table, blocksAssumed=BLOCKS_ASSUMED)

    node('case', 'battery')
    node('case-top', 'case', (middle, 0, LID), case_top(), out=[0, 0.24, 0])
    node('case-front', 'case', (130, 0, NOSE_TOP), case_front(), out=[0, 0.16, 0.2])
    node('case-sides', 'case')
    node('case-side-left', 'case-sides', (middle, -BODY, 160), side_shell(-1), out=[0.3, 0, 0])
    node('case-side-right', 'case-sides', (middle, BODY, 160), side_shell(1), out=[-0.3, 0, 0])
    node('case-nose-left', 'case-sides', (120, -BODY, 100), nose_side(-1), out=[0.3, 0, 0.1])
    node('case-nose-right', 'case-sides', (120, BODY, 100), nose_side(1), out=[-0.3, 0, 0.1])
    node('case-base', 'case', (middle, 0, 0), case_base(), out=[0, -0.14, 0])
    under = mesh_of('guide', guide(), (0, 0, 0))
    for name, x in zip(('front', 'rear'), GUIDES):
        node(f'battery-guide-{name}', 'case', (x, 0, 0), mesh=under, out=[0, -0.22, 0])
    node('plug-cover', 'case', (100, 38, NOSE_TOP + 5), plug_cover(), out=[0, 0.42, 0.2])

    node('frame', 'battery')
    node('frame-lower', 'frame', (STACK_MIDDLE, 0, STACK_FLOOR[0]), stack_frame(0), out=[0, 0, 0])
    node('frame-upper', 'frame', (STACK_MIDDLE, 0, STACK_FLOOR[1]), stack_frame(1), out=[0, 0.1, 0])
    node('rails', 'frame', (STACK_MIDDLE, 0, RAIL[1]), rails(), out=[0, 0.05, 0])

    cell, spacers = mesh_of('cell', cell_mesh(), (0, 0, 0)), mesh_of('spacers', spacers_mesh(), (0, 0, 0))
    span = CELLS_PER_BLOCK * PITCH
    for number, (stack, place, forward) in BLOCKS.items():
        name = f'block-{number}'
        at = Vector((STACK_FRONT + (place + 0.5) * span, 0, STACK_FLOOR[stack] + CELL[2] / 2))
        node(name, 'battery', at, stack=('lower', 'upper')[stack], out=[0, 0.1 * stack, 0])
        for k in range(CELLS_PER_BLOCK):
            slot = k if forward else CELLS_PER_BLOCK - 1 - k
            node(f'cell-{number}-{k + 1}', name, at + Vector((-span / 2 + slot * PITCH + CELL[0] / 2, 0, 0)), mesh=cell)
        node(f'spacers-{number}', name, at, mesh=spacers)

    node('busbars', 'battery')
    rows = [mesh_of('bus-row-a', bus_row(False), (0, 0, 0)), mesh_of('bus-row-b', bus_row(True), (0, 0, 0))]
    for tier, tier_name in enumerate(('lower', 'upper')):
        top = STACK_FLOOR[tier] + CELL[2]
        node(f'busbars-{tier_name}', 'busbars', (STACK_MIDDLE, 0, top), out=[0, 0.05 + 0.11 * tier, 0])
        for k, side in enumerate((1, -1)):
            row = node(f'busbars-{tier_name}-{"right" if side > 0 else "left"}', f'busbars-{tier_name}', (STACK_MIDDLE, side * BUS_ROW[0], top), mesh=rows[k])
            row.rotation_euler = (0, 0, 0 if side > 0 else math.pi)
    node('busbar-lid', 'busbars', (659, 0, 301), busbar_lid(), out=[0, 0.2, 0])

    node('wiring', 'battery', (210, 0, 180), wiring(), out=[0, 0.08, 0.1])
    node('temperature-sensors', 'battery', (415, -13, 290), temperature_sensors(), out=[0, 0.14, 0])
    node('ecu', 'battery', (112, -72, 90), ecu(), out=[0.14, 0.06, 0.16])
    node('relays', 'battery', (90, 20, 50), relays(), out=[0, 0, 0.2])
    node('service-plug', 'battery', (100, 38, NOSE_TOP), service_plug(), out=[0, 0.3, 0.2])
    # Turning it around +x lifts its far end. How far it goes is in the parts list, not here.
    node('service-plug-handle', 'service-plug', PLUG_HINGE)
    node('look-service-plug-handle', 'service-plug-handle', PLUG_HINGE, plug_handle())

    node('air-channels', 'battery')
    node('ducts', 'battery')
    for side, name in ((-1, 'left'), (1, 'right')):
        node(f'air-channel-{name}', 'air-channels', (STACK_MIDDLE, side * 74, 150), channel(side), out=[-side * 0.15, 0, 0])
        node(f'duct-{name}', 'ducts', (858, side * 70, 150), duct(side), out=[0, 0, -0.14])


# What's meant to touch: for clash.py and cross.py (blender/meant.py says how to write it).
MEANT = [
    # The covers sit on the cells' terminals, and the spacers' edges carry them.
    ('busbars-', 'cell-'), ('busbars-', 'spacers-'), ('busbars-', 'frame-'), ('spacers-', 'frame-'), ('spacers-', 'cell-'), ('temperature-sensors$', 'cell-'), ('temperature-sensors$', 'spacers-'),
    ('air-channel-', 'frame-'), ('air-channel-', 'rails$'), ('air-channel-', 'spacers-'), ('air-channel-', 'cell-'), ('duct-', 'air-channel-'), ('duct-left$', 'duct-right$'),
    ('wiring$', 'relays$'), ('wiring$', 'ecu$'), ('wiring$', 'busbars-'), ('wiring$', 'busbar-lid$'), ('wiring$', 'temperature-sensors$'), ('service-plug$', 'relays$'), ('service-plug-handle$', 'service-plug$'), ('service-plug-handle$', 'relays$'),
    ('case-', 'case-'), ('duct-', 'case-'), ('frame-', 'case-'), ('rails$', 'case-'), ('rails$', 'frame-'), ('battery-guide-', 'case-base$'), ('ecu$', 'case-'), ('relays$', 'case-base$'), ('plug-cover$', 'case-front$'),
    # The lid comes off before anybody turns the lever.
    ('service-plug-handle$', 'plug-cover$'),
]


if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'battery.glb'))
