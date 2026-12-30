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
from details import bolt, clip, facing, flag, has, hexhead, loom, molded, pins, plug, raised, rib, ribs, seam_line, sticker, taped, tie, wires
from kit import Geo, Press, Profile, begin, box, circle, fillet, finish, frame, lathe, loft, mesh_of, node, rect, sheet, size, slab, tube

# ---------------------------------------------------------------- Sizes

CASE_LENGTH = size(830, 'published', 'case without the air ducts behind it')
FLANGE_WIDTH = size(220, 'published', 'over the floor flanges')
TOTAL_HEIGHT = size(370, 'published', 'up to the brackets on the lid')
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
LABEL_LEFT = size((298, 497, 228, 288), 'measured', 'X from, X to, Z from, Z to')
LABEL_RIGHT = size((412, 764, 228, 291), 'measured', 'X from, X to, Z from, Z to')
MOUTH = size((33, 98, 69, (76, 227)), 'measured', 'rear air openings: width, height, distance from the middle, heights')
RAIL = size((150, 168), 'measured', 'the steel rail between the stacks')
BUS_ROW = size((35, 30, 18), 'measured', 'orange covers: distance from the middle, width, height')
ECU = size((38, 186, 28, 152), 'measured', 'X from, X to, Z from, Z to; it stands along the left wall')

DUCT_DEPTH = size(58, 'guessed', 'how far the rear ducts stick out')
DUCT_FOOT = size((-20, -8), 'guessed', 'how low the left and the right duct reach')
CHANNEL = size((59, 82), 'guessed', "the air channels beside the cells: inner and outer distance from the middle")
END_PLATE = size(768, 'guessed', 'X of the pressed plates behind the stacks')
CELL_LOOK = size('plain aluminum, vent in the middle of the lid', 'guessed', 'no photo of a bare cell from this pack')
RELAY_BLOCK = size((8, 176, -48, 82, 12, 88), 'guessed', 'black junction block: X, Y, Z from and to')
HOOD = size((-30, -20, 64, 22, 96), 'guessed', 'steel sleeve for the cables: front, Y from, Y to, Z from, Z to')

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

    # The nose's side plate.
    low = Profile([(half, 2.5), (BODY + 0.6, 2.5), (BODY + 0.6, LID)], [0, 7, 0], 4, 1)
    y = lambda value: low.where(1, value, 25)
    end = SHELL_FRONT + 14
    shape = [(1, 112), (1, 162), (12, NOSE_TOP - 6), (176, NOSE_TOP - 6), (182, 240), (198, 264), (end, 256)]
    top = fillet([(14, y(40)), *((a, y(b)) for a, b in shape), (end, y(22))], [18, 20, 14, 10, 12, 14, 12, 8, 0], 3)
    edge = [Vector((x, wave(x))) for x in range(24, end, 9)] + [Vector((end, wave(end)))]
    outline = edge + top[::-1]
    if side < 0:
        pad = fillet([(46, y(168)), (140, y(166)), (184, y(210)), (220, y(208)), (220, y(108)), (204, y(66)), (62, y(44)), (28, y(84))], [14, 24, 14, 14, 14, 18, 18, 18], 4)
        pads = [Press(pad, 4.5, 8)]
        bolts = [(230, 86), (27, 48), (15, 138)]
    else:
        pads = [
            Press(fillet([(30, y(166)), (106, y(166)), (106, y(120)), (26, y(120))], 12, 4), 4, 7),
            Press(fillet([(92, y(40)), (150, y(108)), (162, y(108)), (150, y(40))], 8, 4), 4, 7),
            Press(fillet([(172, y(40)), (180, y(160)), (222, y(200)), (224, y(40))], 12, 4), 4, 7),
            Press(circle(60, y(74), 19, 18), 4, 6),
        ]
        bolts = [(236, 60), (128, 140), (15, 138)]
    sheet(geo, 'steel-galvanized', outline, place, pads, [circle(121, 10, 5.5)], low)
    for x, height in bolts:
        bolt(geo, (x, side * (BODY + 0.6), height), (0, side, 0))

    # The warning label: its fields and bars for its words, no copied text.
    a, b, c, d = LABEL_LEFT if side < 0 else LABEL_RIGHT
    sticker(geo, frame(((a + b) / 2, side * (BODY + 0.15), (c + d) / 2), (-side, 0, 0), (0, 0, 1)), b - a, d - c, 'warning')
    return geo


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
        top = TOTAL_HEIGHT - 1.4
        low = LID + 3
        hat = Profile([(-82, low), (-71, low), (-66, top), (-46, top), (-39, low + 8), (39, low + 8), (46, top), (66, top), (71, low), (82, low)], [0, 4, 4, 5, 5, 5, 5, 4, 4, 0], 2, -1)
        outline = fillet([(x - 20, 0), (x + 20, 0), (x + 20, hat.length), (x - 20, hat.length)], 6, 3)
        middle = hat.length / 2
        ridge = [Press(rect(x - 11, x + 11, middle - 42, middle + 42, 7, 3), 2.6, 5)]
        sheet(geo, 'steel-galvanized', outline, lambda u, a, b: (u, a, b), ridge, [circle(x, 9, 3.5, 10), circle(x, hat.length - 9, 3.5, 10)], hat)
    # The two tongues at the rear that the ducts hang on.
    for y in (-34, 34):
        slab(geo, 'steel-galvanized', fillet([(y - 14, LID - 34), (y + 14, LID - 34), (y + 14, LID + 1), (y - 14, LID + 1)], [11, 11, 0, 0], 3), 1.6, frame((CASE_LENGTH - 3, 0, 0), (0, 1, 0), (0, 0, 1)), [circle(y, LID - 20, 4, 10)], 0.4)
    sticker(geo, frame((331, -13, LID + 4.75), (1, 0, 0), (0, 1, 0)), 70, 34, 'code', seed=2)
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
    sheet(geo, 'steel-galvanized', fillet([(-half, 26), (-half + 12, 26), (-half + 12, 0.5), (half, 0.5), (half, bend.length), (-half, bend.length)], [0, 0, 0, 0, 0, 0], 1), lambda u, p, q: (p, u, q), presses, [hole], bend, (-half, half, 9))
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
    sticker(geo, frame((124, -23, NOSE_TOP + 2.2), (0, 1, 0), (-1, 0, 0)), 40, 58, 'warning', 'plastic-orange', seed=3)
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
        for r in range(5):
            z = -h + 21 + r * 17.5
            box(geo, 'plastic-black', x - gap / 2 + 0.05, x + gap / 2 - 0.05, -w - 0.6, w + 0.6, z - 1.3, z + 1.3, 0)
    for side in (-1, 1):
        for z0, z1 in ((-h - 1.5, -h + 10), (h - 12, h - 0.5)):
            box(geo, 'plastic-black', -long + 0.3, long - 0.3, min(side * (w - 0.5), side * (w + 2.4)), max(side * (w - 0.5), side * (w + 2.4)), z0, z1, 0)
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
    box(geo, 'steel-zinc-plated', STACK_FRONT - 8, STACK_FRONT - 1, -56, 56, floor - 2, top + 1, 2)
    box(geo, 'steel-zinc-plated', rear, rear + 6, -56, 56, floor - 2, top + 1, 2)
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
    """The black air channels along one side of both stacks, up to their mouths in the rear."""
    geo = Geo()
    inner, outer = CHANNEL
    wide, tall, off, heights = MOUTH
    for tier, floor in enumerate(STACK_FLOOR):
        lo, hi = floor + 6, floor + CELL[2] - 13
        bend = Profile([(inner + 3, lo), (outer, lo), (outer, hi), (inner + 3, hi)], [0, 8, 8, 0], 3, 1)
        v = lambda z: bend.where(1, z, 20)
        ribs = [Press(rect(STACK_FRONT + 14, 752, v(lo + 16 + k * 24), v(lo + 28 + k * 24), 5, 3), -1.6, 4) for k in range(3)]
        sheet(geo, 'plastic-black', rect(STACK_FRONT - 4, 764, 0, bend.length), lambda u, a, b: (u, side * a, b), ribs, (), bend)
        z0, z1 = heights[tier] - tall / 2, heights[tier] + tall / 2
        y0, y1 = off - wide / 2, off + wide / 2
        ring = lambda x, grow, a=y0, b=y1, c=z0, d=z1: [(x, side * p.x, p.y) for p in rect(a - grow, b + grow, c - grow, d + grow, 9 + grow, 3)]
        start = [(764, side * p.x, p.y) for p in rect(inner + 2, outer, lo, hi, 8, 3)]
        loft(geo, 'plastic-black', [start, ring(776, 0), ring(CASE_LENGTH - 5, 0), ring(CASE_LENGTH - 4, 0.5), ring(CASE_LENGTH - 1, 0.5), ring(CASE_LENGTH, -0.6), ring(CASE_LENGTH, -1.6), ring(CASE_LENGTH - 2, -2.2), ring(766, -2.2)], (False, False))
    return geo


def duct(side):
    """The tall black duct behind one side: it joins the upper and the lower opening, and goes down to the floor."""
    geo = Geo()
    foot = DUCT_FOOT[0 if side < 0 else 1]
    back = CASE_LENGTH + DUCT_DEPTH
    front = CASE_LENGTH + 2
    # Height, front, rear, and inner and outer edge. The left one ends wider.
    flare = -7 if side < 0 else -5
    levels = [
        (foot, front - 2, back + 4 + flare, 42 - flare, 96), (foot + 12, front - 2, back + 5 + flare, 42 - flare, 96),
        (58, front, back + 5, 46, 95), (112, front, back + 2, 47, 94), (138, front, back - 5, 48, 93), (170, front, back - 6, 48, 93),
        (196, front, back - 2, 48, 93), (250, front, back - 4, 48, 93), (278, front, back - 8, 49, 92), (290, front, back - 14, 50, 91), (312, front, back - 38, 51, 90), (317, front + 2, back - 45, 54, 87),
    ]  # fmt: skip
    loft(geo, 'plastic-black', [[(p.x, side * p.y, z) for p in rect(a, b, c, d, min(12, (b - a) / 2.3), 3)] for z, a, b, c, d in levels], (True, True))
    # Blow-molded in two halves: the seam runs down its middle, front and rear, and its name stands on it.
    for k in (0, 1):
        ends = [(front - 0.4 if k == 0 else [a, b, c, d][1] + 0.5, side * (c + d) / 2, z) for z, a, b, c, d in levels[1:-1]]
        for (xa, ya, za), (xb, yb, zb) in zip(ends, ends[1:]):
            loft(geo, 'plastic-black', [[(x + w * (1 if k else -1), y + t, z) for w, t in ((-0.6, -0.8), (0.5, -0.4), (0.5, 0.4), (-0.6, 0.8))] for x, y, z in ((xa, ya, za), (xb, yb, zb))], (False, False))
    outer = frame((front + (back - front) / 2 - 2, side * 93.3, 226), (-side, 0, 0), (0, 0, 1))
    raised(geo, 'plastic-black', outer, 'LH' if side < 0 else 'RH', 14, 1.4)
    raised(geo, 'plastic-black', outer @ Matrix.Translation((0, -20, 0)), '>PE-HD<', 5, 0.8)
    has(geo, 'molding', 'parting-line')
    # The tongue that bolts it to the case.
    box(geo, 'plastic-black', front, front + 5, *sorted((side * 23, side * 62)), LID - 52, LID - 8, 2)
    bolt(geo, (front + 5, side * 34, LID - 20), (1, 0, 0))
    return geo


def ecu():
    geo = Geo()
    x0, x1, z0, z1 = ECU
    # Its frame: x up, y to the rear, z out of the lid.
    up = frame((0, -86, 0), (0, 0, 1), (1, 0, 0))
    lid = lambda by, h: [up @ Vector((p.x, p.y, h)) for p in rect(z0 + by, z1 - by, x0 + by, x1 - by, 12, 4)]
    loft(geo, 'aluminum-cast', [lid(0.6, 0), lid(0, 0.6), lid(0, 4.4), lid(0.6, 5), lid(5, 5.2), lid(6.5, 7), lid(8, 14), lid(10, 21), lid(13, 24.5), lid(18, 26)])
    seam_line(geo, 'aluminum-cast', up, rect(z0, z1, x0, x1, 12, 4), 2.6)
    loft(geo, 'aluminum-cast', [[up @ Vector((p.x, p.y, h)) for p in rect(z0 + 9, z1 - 9, x0 + 9, x1 - 9, 9)] for h in (0.2, -2.6)], (False, True))
    pins(geo, 'aluminum-cast', up, [(z0 + 24, x0 + 26), (z0 + 24, x1 - 26), (z1 - 26, x0 + 26)], 25.7)
    reading = up @ Matrix.Translation(((z0 + z1) / 2, (x0 + x1) / 2, 26)) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi, 4, 'Z')
    sticker(geo, reading @ Matrix.Translation((-22, 14, 0.05)), 58, 24, 'code', seed=7)
    raised(geo, 'aluminum-cast', reading @ Matrix.Translation((30, -26, -0.1)), '>ADC12<', 6)
    for x in (x0 + 12, x1 - 12):
        bolt(geo, (x, -83, z1 + 7), (0, 1, 0), stud=13)
        slab(geo, 'aluminum-cast', rect(z1 - 8, z1 + 15, x - 10, x + 10, 6, 3), 3, up, (), 0.6)
    # One long orange connector takes the cells' sense wires, the white one goes to the car.
    plug(geo, (134.5, -73, z1 - 9), (0, 0, 1), (0, 1, 0), 68, 14, 19, 'plastic-orange', ways=26, wire=1.3, tail=10)
    for k in range(4):
        rib(geo, 'plastic-orange', frame((114.2 + k * 13.6, -66.2, z1 - 8), (0, 0, 1), (-1, 0, 0)), (0, 0), (16, 0), 1.6, 1.8)
    for k in range(3):
        x = x0 + 32 + k * 42
        loft(geo, 'aluminum-cast', [[(p.x, -88.5 - h, p.y) for p in rect(x - 15 + by, x + 15 - by, z0 + 13 + by, z0 + 40 - by, 11 - by, 4)] for by, h in ((0, -0.4), (0.6, 1), (2.5, 2.2))], (False, True))
    plug(geo, (72, -73, z1 - 9), (0, 0, 1), (0, 1, 0), 31, 14, 17, 'plastic-white', ways=9, wire=1.5, tail=16)
    return has(geo, 'casting', 'machined')


def relays():
    geo = Geo()
    x0, x1, y0, y1, z0, z1 = RELAY_BLOCK
    flat = Matrix.Translation((0, 0, 0))
    black = lambda a, b, c, d, low, high, **more: molded(geo, flat, rect(a, b, c, d, 3, 2), low, high, edge=2, wall=2, **{'lip': 0, 'clips': 0, 'draft': 0.6, **more})
    black(x0 + 34, x1, y0, y1, z0, z0 + 34, lip=2.5, clips=6)
    black(x0, x0 + 38, y0 + 26, y1 - 6, z0, z0 + 22, clips=2)
    # Three relays side by side, and the current sensor behind them.
    for k in range(3):
        a, top = x0 + 42 + k * 31, z1 - (0 if k < 2 else 14)
        black(a, a + 28, y0 + 5, y0 + 47, z0 + 32, top, rib_grid=(0, 3))
        for y in (y0 + 16, y0 + 36):
            rib(geo, 'plastic-black', frame((a - 0.1, y, z0 + 34), (0, 0, 1), (0, 1, 0)), (0, 0), (top - z0 - 38, 0), 1.2, 1.4)
    sticker(geo, frame((x0 + 56, y0 + 4.7, z0 + 52), (1, 0, 0), (0, 0, 1)), 20, 26, 'code', seed=5)
    black(x0 + 138, x1 - 4, y0 + 6, y0 + 44, z0 + 32, z1 - 24, clips=2)
    # The two poles that the car's cables bolt to, each between walls.
    for y in (4, 50):
        slab(geo, 'steel-zinc-plated', rect(x0 + 5, x0 + 31, y - 13, y + 13, 2, 1), 2.4, frame((0, 0, z0 + 21), (1, 0, 0), (0, 1, 0)), (), 0.6)
        bolt(geo, (x0 + 18, y, z0 + 23.4), (0, 0, 1), 6, stud=17)
    for y in (-16, 27, 72):
        black(x0 + 2, x0 + 34, y - 3, y + 3, z0 + 18, z0 + 38)
    # The service plug's black socket on its orange base: open on top, with ribs around it.
    a, b, c, d = WINDOW
    # By the photo from the front right: a big relay carries a thin orange frame, and the wide socket stands in that.
    low = z1 + 10
    black(a - 6, b + 14, c - 4, d + 3, z0 + 32, low, clips=4, lip=2)
    sticker(geo, frame(((a + b) / 2, c - 4.4, (z0 + 32 + low) / 2), (1, 0, 0), (0, 0, 1)), 52, 26, 'text', seed=9)
    molded(geo, flat, rect(a + 2, b - 2, c + 3, d - 3, 3, 2), low - 1, low + 9, 'plastic-orange', edge=1, wall=2, lip=3, clips=0, draft=0.4)
    for x in (a + 12, b - 28):
        for y, way in ((c + 2.4, -1), (d - 2.4, 1)):
            slab(geo, 'plastic-orange', rect(-8, 8, 0, 34, 2, 2), 2.4, frame((x + 8, y, low - 2), (-way, 0, 0), (0, 0, 1)), [rect(-3, 3, 8, 26, 1, 1)], 0.4)
    ring = lambda z, grow: [(p.x, p.y, z) for p in rect(a + 2 - grow, b - 2 + grow, c + 4 - grow, d - 4 + grow, 4 + grow, 2)]
    loft(geo, 'plastic-black', [ring(low + 8, 0), ring(NOSE_TOP - 9, 0), ring(NOSE_TOP - 8, -1), ring(NOSE_TOP - 8, -2.5), ring(low + 14, -3)], (False, True))
    for x in (a + 18, a + 43, b - 18):
        for y, way in ((c + 4.1, -1), (d - 4.1, 1)):
            rib(geo, 'plastic-black', frame((x, y, low + 12), (0, 0, 1), (-way, 0, 0)), (0, 0), (NOSE_TOP - low - 23, 0), 1.4, 1.8)
    return has(geo, 'molding', 'plug')


PLUG_HINGE = (WINDOW[0] + 20, 38, NOSE_TOP + 17)


def service_plug():
    """The plug without its lever, by eight photos of three used ones: a bridge with two square sockets that hang down, and the small interlock plug beside it."""
    geo = Geo()
    a, b, c, d = WINDOW
    x0, x1, y0, y1 = a + 12, b - 12, c + 18, d - 18
    top = NOSE_TOP + 12
    here = Matrix.Identity(4)
    molded(geo, here, rect(x0, x1, y0, y1, 4, 3), NOSE_TOP - 4, top, 'plastic-orange', edge=2.5, wall=2.2, lip=0, clips=0, draft=0.5)
    for low, high in ((x0 + 1, x0 + 19), (x1 - 19, x1 - 1)):
        ring = lambda z, by: [Vector((p.x, p.y, z)) for p in rect(low + by, high - by, y0 + 2 + by, y1 - 2 - by, 1.5, 2)]
        loft(geo, 'plastic-orange', [ring(NOSE_TOP - 30, 2.2), ring(NOSE_TOP - 44, 2.2), ring(NOSE_TOP - 44, 0.3), ring(NOSE_TOP - 43.5, 0), ring(NOSE_TOP - 2, 0)][::-1], (False, True))
        for y, way in ((y0 + 2, -1), (y1 - 2, 1)):
            for x in (low + 5, high - 5):
                rib(geo, 'plastic-orange', frame((x, y, NOSE_TOP - 43), (0, 0, 1), (-way, 0, 0)), (0, 0), (38, 0), 3, 2)
    # Between the lever's arms: the step, its thumb plate, and the word on it.
    molded(geo, here, rect(x0 + 6, x0 + 44, y0 + 3, y1 - 3, 2, 2), top - 0.5, top + 3, 'plastic-orange', edge=1.2, wall=1, lip=0, clips=0)
    raised(geo, 'plastic-orange', frame((x1 - 9, (y0 + y1) / 2, top), (0, 1, 0), (-1, 0, 0)), 'UNLOCK', 6, 0.5)
    plug(geo, (x1 - 22, y0 - 4, top - 6), (1, 0, 0), (0, 0, 1), 13, 13, 20, 'plastic-orange', ways=0, lock='top')
    sticker(geo, frame((x0 + 25, (y0 + y1) / 2, top + 3.05), (0, 1, 0), (-1, 0, 0)), y1 - y0 - 8, 34, 'warning', 'plastic-orange', seed=6)
    # The pins that the lever's arms turn on.
    for y, way in ((y0, -1), (y1, 1)):
        lathe(geo, 'plastic-orange', [(5, -1), (5, 3), (4.4, 3.6)], frame((PLUG_HINGE[0], y, PLUG_HINGE[2] - 8), (1, 0, 0), (0, 0, -way)), 16)
    return has(geo, 'molding')


def plug_handle():
    """The lever, folded flat: two arms with the slots that pull the plug, and a loop to hold. It turns on its two round pins, which sit on PLUG_HINGE."""
    geo = Geo()
    x, y, z = PLUG_HINGE
    wide = 24
    for side in (-1, 1):
        arm = fillet([(x - 9, z - 12), (x + 26, z - 12), (x + 44, z - 1), (x + 44, z + 5), (x - 9, z + 5)], [5, 5, 4, 1, 4], 3)
        slot = fillet([(x - 3, z - 9), (x + 14, z - 9), (x + 30, z - 1), (x + 24, z + 1.5), (x + 11, z - 4), (x - 3, z - 4)], 2, 2)
        place = frame((0, y + side * wide + (0 if side < 0 else 3.4), 0), (1, 0, 0), (0, 0, 1))
        slab(geo, 'plastic-orange', arm, 3.4, place, [slot], 0.5)
        lathe(geo, 'plastic-orange', [(5.6, 0), (5.6, 1.6), (4.8, 2.4)], frame((x, y + side * (wide + (3.2 if side < 0 else 3.2)), z), (1, 0, 0), (0, 0, -side)), 16)
    outline = fillet([(x + 38, y - wide - 1), (x + 84, y - wide + 1), (x + 84, y + wide - 1), (x + 38, y + wide + 1)], [3, 20, 20, 3], 8)
    window = fillet([(x + 48, y - wide + 3.5), (x + 79, y - wide + 5.5), (x + 79, y + wide - 5.5), (x + 48, y + wide - 3.5)], [3, 15.5, 15.5, 3], 8)
    slab(geo, 'plastic-orange', outline, 11, frame((0, 0, z - 5), (1, 0, 0), (0, 1, 0)), [window], 0.8)
    # The rib around the loop's rim, and the bar that joins the arms.
    box(geo, 'plastic-orange', x + 38, x + 42, y - wide, y + wide, z - 5, z + 5, 1)
    box(geo, 'plastic-orange', x + 83, x + 87, y - 2.5, y + 2.5, z - 1.5, z + 2.5, 0.8)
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
    # The plug in the middle of one, both halves.
    plug(geo, (212.5, 58.5, 142), (0.02, -0.04, 1), (-1, 0, 0), 30, 23, 34, 'plastic-orange', ways=0, mate=6)
    plug(geo, (212.5, 58.5, 142), (0, 0, -1), (-1, 0, 0), 26, 19, 26, 'plastic-orange', ways=0, lock=None)
    # The long cable over the upper stack, between its two rows of covers.
    loom(geo, [(300, 6, top + 6), (360, 2, top + 5), (460, -1, top + 4), (565, 0, top + 4)], 12, near=False)
    # The sense wires: in a sleeve from both stacks, and open just before the ECU's connector.
    loom(geo, [(256, -34, top + 3), (238, -34, 270), (224, -42, 214), (208, -52, 190), (196, -60, 182)], 14)
    taped(geo, [(203, -55, 186), (196, -60, 182), (186, -64, 179)], 15.4, 'plastic-orange')
    for k in range(5):
        x = 107 + k * 13.6
        wires(geo, [(188, -63 + (k - 2) * 1.5, 179), (176 - (4 - k) * 5, -66 + k, 180 + (k % 2) * 3), (x + 4, -73, 180), (x, -73, 169)], 6, 1.4, twist=60)
    for at, way, aside in (((214, 30, 220), (0.2, -0.1, 1), -1.5), ((224, -42, 214), (0.4, 0.3, 1), 1.5)):
        flag(geo, at, way, 13.6, aside=aside)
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
    node('case-base', 'case', (middle, 0, 0), case_base(), out=[0, -0.14, 0])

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


if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'battery.glb'))
