"""
The rest that one opens, tops up, or hears from the engine bay of a Prius Plus (ZVW40, left-hand drive): fuse box with the jump terminal, engine
computer, brake fluid tank with the brake booster unit, washer tank with both pumps, and both horns.

    blender/make.sh bay-electrics-and-fluids

In the bay's millimeters (blender/bay.py). `FUSE` is the fuse box's own frame: x to the car's left, y to the rear, z up out of its lid.
"""
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
from bay import LAYOUT, axes, bolts, clamps, drum, hose, inside_out, knurled, neck, part, pillow, plug, spout, stack, tab, toward, vessel
import details as D
from kit import Geo, begin, box, carve, cast, circle, fillet, finish, frame, lathe, loft, node, rect, revolve, shrink, size, slab, spline, tube

BLACK, GRAIN, ALU = 'plastic-black', 'plastic-black-grained', 'aluminum-cast'
UP = toward((0, 0, 0), (0, 1, 0), (1, 0, 0))


def I(x=0, y=0, z=0):
    return Matrix.Translation((x, y, z))


# ---------------------------------------------------------------- The fuse box

FUSE_AT = size((646, 806, 199), 'measured', 'the lid\'s rim and corners in three photos of this car with known cameras, ± 6')
LEAN = size(11, 'measured', 'the lid is 44 mm lower in front than at the rear')
FUSE = toward(FUSE_AT, (0, math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))), (1, 0, 0))
LID = size([(-78, 117), (54, 117), (61, 100), (60, -108), (50, -118), (-52, -118), (-62, -108), (-61, 82), (-70, 92), (-78, 94)], 'measured', 'its outline from above, in the same photos: it steps out at its rear corner beside the engine computer')


def around(by=0):
    """The box's outline, `by` inside the lid's. Shrunk before its corners get round, so that they stay whole."""
    corners = [Vector(p) for p in LID]
    return fillet(shrink(corners, by) if by else corners, max(3, 10 - by * 0.5), 4)


def fuse_lid():
    g = Geo()
    outline = around()
    pillow(g, GRAIN, FUSE, outline, 0, 42, edge=10, draft=2.5, caps=(False, True))
    g.put(inside_out(pillow(Geo(), BLACK, FUSE, around(2.5), 1, 39.5, edge=9, draft=2.5, caps=(False, True))), I())
    loft(g, BLACK, [[FUSE @ Vector((p.x, p.y, z)) for p in around(by)] for by, z in ((0.2, 5), (-3.5, 4), (-3.5, 0), (2.6, 0))], (False, False))
    # Which fuse is what, on the lid's inside.
    D.label(g, FUSE @ I(0, -8, 39.4) @ Matrix.Rotation(math.pi, 4, 'X') @ Matrix.Rotation(math.pi / 2, 4, 'Z'), 'fuse-box', 150)
    for x, y, way in ((-6, -121.5, (0, -1, 0)), (20, 120.5, (0, 1, 0))):
        box(catch := Geo(), BLACK, x - 13, x + 13, *sorted((y, y + way[1] * 5)), -12, 8, 1)
        g.put(catch, FUSE)
    return g


def fuse_case():
    """The box: outer walls, a deck with walls between its fields, and the lower half that hangs below."""
    g = Geo()
    pillow(g, BLACK, FUSE, around(1), -58, 0, edge=0, foot=5, caps=(True, False))
    g.put(inside_out(pillow(Geo(), BLACK, FUSE, around(3.4), -26, 0, edge=0, caps=(True, False))), I())
    pillow(g, BLACK, FUSE, around(10), -78, -55, edge=0, foot=8, caps=(True, False))
    # The deck, and a socket around whatever plugs into it: its rim stands around a relay's foot, and its slots take the blades.
    slab(g, BLACK, around(3), 2, FUSE @ I(0, 0, -26), bevel=0.2, both=False)
    for x, y, w, h in [spot[1:5] for spot in RELAYS] + [(*plan(247, 606), 16, 31), (*plan(335, 643), 21, 34), (*plan(247, 739), 14, 30), (*plan(289, 768), 13, 13), (*plan(327, 800), 14, 30)]:
        outer, inner_ = rect(x - w / 2 - 1.4, x + w / 2 + 1.4, y - h / 2 - 1.4, y + h / 2 + 1.4, 1, 2), rect(x - w / 2 - 0.2, x + w / 2 + 0.2, y - h / 2 - 0.2, y + h / 2 + 0.2, 0.6, 2)
        slab(g, BLACK, outer, 11, FUSE @ I(0, 0, -25), [inner_], 0.3)
    # Walls between its fields, by the photos: beside both long relays.
    for (x0, y0), (x1, y1) in ((plan(217, 512), plan(217, 800)), (plan(389, 594), plan(389, 850)), (plan(141, 800), plan(217, 800)), (plan(389, 594), plan(450, 594)), (plan(306, 842), plan(389, 842))):
        slab(g, BLACK, rect(min(x0, x1) - 0.9, max(x0, x1) + 0.9, min(y0, y1) - 0.9, max(y0, y1) + 0.9), 22, FUSE @ I(0, 0, -25), bevel=0.3, both=False)
    # The post for the cable from the rear, askew in its corner, and two white plugs beside it.
    x, y = plan(189, 851)
    box(one := Geo(), BLACK, -13, 13, -13, 13, -26, -12, 1.2)
    lathe(one, 'steel-zinc-plated', [(8.4, -12), (8.4, -10.6), (4, -10.4), (4, -2), (3, -1), (0.05, -1)], I(), 24)
    g.put(one, FUSE @ I(x, y, 0) @ Matrix.Rotation(math.radians(42), 4, 'Z'))
    D.hexhead(g, FUSE @ I(x, y, -10.4), 12, 6)
    for px, py, w, h in ((272, 890, 17, 32), (224, 928, 13, 27)):
        x, y = plan(px, py)
        D.body(g, 'plastic-white', FUSE, rect(x - w / 2, x + w / 2, y - h / 2, y + h / 2, 1.5, 2), -25, -7, 1, wall=1.4)
        D.ribs(g, 'plastic-white', FUSE, x - w / 2 + 2, x + w / 2 - 2, y - h / 2 + 3, y + h / 2 - 3, 0.8, 4, 0, -7, 1.2)
    for x, y, way in ((-60, 40, (-1, 0, 0)), (62, -20, (1, 0, 0)), (0, -117, (0, -1, 0))):
        tab(g, BLACK, FUSE @ Vector((x + way[0] * 16, y + way[1] * 16, -44)), FUSE.to_3x3() @ Vector((0, 0, 1)), FUSE.to_3x3() @ -Vector(way), 20, 22, 6, 7, 14)
    return g


def plan(px, py):
    """A place on the catalog's plan of the box (84L536), in its pixels, as (left, to the rear) in the box. Its four walls are the scale. ± 4 mm: it isn't quite to scale."""
    return -61 + (px - 141) * 0.391, 116 - (py - 506) * 0.459


BLUE, ROSE, DARK = 'label-blue', 'wire-brown', 'plastic-gray'
# Which relay sits where, and how big: name, left, to the rear, width, depth, how far it stands above the box's rim, and color. The plan names them, and three
# photos of a used box show the same pattern: four blue ones and one at the corner (90987-02027), a brown one (-04004) beside another blue one, and two big gray ones (-02025).
RELAYS = [(name, *plan(px, py), w, h, up, m) for name, px, py, w, h, up, m in (
    ('water-pump', 128, 536, 14, 18, 1, BLUE), ('fan-3', 345, 531, 20, 15, 1, BLUE), ('park-lock', 406, 531, 20, 15, 1, BLUE), ('fan-1', 345, 571, 20, 15, 1, BLUE), ('running-light', 406, 571, 20, 15, 1, BLUE),
    ('fan-2', 325, 905, 14, 20, 1, ROSE), ('horn', 368, 905, 14, 20, 1, BLUE), ('dimmer', 285, 976, 23, 25, 8, DARK), ('ignition', 351, 976, 23, 25, 8, DARK),
    ('integration-1', 184, 660, 21, 118, 6, DARK), ('integration-2', 419, 721, 19, 112, 0, BLACK))]


def relay_(name, x, y, w, h, up, m):
    """A cube with a foot and its blades. The two long ones join several relays in one case, whose plugs go in from above or below."""
    g = Geo()
    place = FUSE @ I(x, y, -24)
    high = 24 + up
    if name.startswith('integration'):
        first = name.endswith('1')
        # The first one is cut off at its front corner, the second has four fuses of its own.
        outline = [(-w / 2, -h / 2), (w / 2 - 4, -h / 2), (w / 2, -h / 2 + 5), (w / 2, h / 2), (-w / 2, h / 2)] if first else rect(-w / 2, w / 2, -h / 2, h / 2, 2, 2)
        D.body(g, m, place, outline, 2, high, 1.4, 0, 1)
        D.seam_line(g, m, place, outline, 9)
        for k in range(9):
            box(pin := Geo(), 'copper', -5, 5, -h / 2 + 9 + k * (h - 18) / 8 - 0.4, -h / 2 + 9 + k * (h - 18) / 8 + 0.4, -1, 2.4, 0.1)
            g.put(pin, place)
        if first:
            D.ribs(g, m, place, -w / 2 + 2, w / 2 - 2, -h / 2 + 8, h / 2 - 4, 0.9, 7, 0, high - 0.2, 1.4)
        for k, py in enumerate(() if first else (633, 685, 738, 790)):
            fuse(g, *plan(423, py), ('label-red', 'label-blue', 'label-red', 'label-yellow')[k], 8)
        return D.has(g, 'molding')
    D.body(g, m, place, rect(-w / 2, w / 2, -h / 2, h / 2, 1.4, 2), 3, high, 1.1, 0, 0.8)
    D.body(g, m, place, rect(-w / 2 + 0.6, w / 2 - 0.6, -h / 2 + 0.6, h / 2 - 0.6, 1, 2), 0, 3.2, 0.3, 0, 0)
    for a, b in ((-0.28, 0), (0.28, 0), (0, 0.3), (0, -0.3)):
        box(pin := Geo(), 'copper', a * w - 0.4, a * w + 0.4, b * h - 2, b * h + 2, -5, 0.2, 0.1)
        g.put(pin, place)
    for k in (-1, 1):
        slab(g, 'label-gray', rect(-w * 0.28, w * 0.28, k * 2 - 0.5, k * 2 + 0.5, 0.2, 2), 0.1, place @ I(0, 0, high), bevel=0)
    return D.has(g, 'molding')


def fuse(g, x, y, m, up=0):
    """A small blade fuse: a colored grip with its two blades below."""
    box(one := Geo(), m, x - 5.4, x + 5.4, y - 1.8, y + 1.8, -14 + up, -6 + up, 0.5)
    box(one, m, x - 3.4, x + 3.4, y - 1.4, y + 1.4, -20 + up, -13 + up, 0.4)
    for s in (-3.8, 3.8):
        box(one, 'steel-bare', x + s - 1.3, x + s + 1.3, y - 0.4, y + 0.4, -26 + up, -14 + up, 0)
    return g.put(one, FUSE)


def fuses():
    """The small blade fuses in their rows, by the plan, and the bigger ones in their housings. Their colors are the usual ones, in an order of ours: the real lid says which is which."""
    g = Geo()
    colors = ['label-red', 'wire-brown', 'label-red', 'label-blue', 'label-red', 'label-yellow', 'wire-brown', 'label-red', 'label-white', 'wire-brown']
    rows = [(286, 579), (286, 594), (286, 610), (286, 625), (286, 640), (286, 664), (286, 679), (286, 695), (286, 711), (286, 726), (286, 741), (249, 649), (249, 664), (249, 679), (249, 694),
            (367, 690), (367, 706), (367, 726), (367, 741), (367, 757), (367, 795), (367, 811), (367, 835), (330, 726), (330, 741), (330, 757), (328, 860), (367, 860)]
    for k, spot in enumerate(rows):
        fuse(g, *plan(*spot), colors[k % len(colors)])
    # Two stand the other way.
    for py in (624, 658):
        one = fuse(Geo(), 0, 0, 'label-red')
        x, y = plan(376, py)
        g.put(one, FUSE @ I(x, y, 0) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ FUSE.inverted())
    # A bridge where another version of the car has a fuse (82824).
    x, y = plan(330, 706)
    box(one := Geo(), 'plastic-white', x - 5, x + 5, y - 2, y + 2, -22, -9, 0.5)
    g.put(one, FUSE)
    # The bigger ones are cubes with a clear window, two in a pair or long ones for thick wires.
    for px, py, w, h, m in ((247, 591, 15, 14.4, 'label-yellow'), (247, 622, 15, 14.4, 'label-yellow'), (335, 627, 19, 15.6, 'label-yellow'), (335, 661, 19, 15.6, 'label-yellow'), (247, 739, 13, 29, 'label-red'), (289, 768, 12, 12, 'label-red'), (327, 800, 13, 29, 'label-red')):
        x, y = plan(px, py)
        D.body(g, m, FUSE, rect(x - w / 2, x + w / 2, y - h / 2, y + h / 2, 1, 2), -24, -3, 1)
        slab(g, 'lamp-clear', rect(x - w / 2 + 2.4, x + w / 2 - 2.4, y - h / 2 + 2.4, y + h / 2 - 2.4, 1, 2), 0.3, FUSE @ I(0, 0, -3), bevel=0)
        for s_ in (-1, 1):
            box(one := Geo(), 'steel-bare', *sorted((x + s_ * (w / 2 - 3), x + s_ * (w / 2 - 4.6))), y - 2.4, y + 2.4, -4, -2.4, 0)
            g.put(one, FUSE)
    return g


JUMP = size((-12, 100), 'measured', "its screw on the catalog's plan (84L536), and the long red flap beside the four blue relays in a photo of a used box, ± 4")


def jump_terminal():
    """The metal tongue for the red clamp of a jump cable, in its red socket."""
    g = Geo()
    x, y = JUMP
    box(one := Geo(), 'label-red', x - 13, x + 13, y - 7.4, y + 7.4, -24, -2, 1.5)
    box(one, 'copper', x - 11, x + 1, y - 4, y + 5, -4, 12, 1)
    g.put(one, FUSE)
    lathe(g, 'steel-zinc-plated', [(5, -2), (5, 3), (3.5, 4)], FUSE @ I(x + 7, y, 0), 6)
    return g


def jump_flap():
    g = Geo()
    x, y = JUMP
    pillow(g, 'label-red', FUSE, rect(x - 14, x + 14, y - 8.4, y + 8.4, 3), -4, 18, edge=3, caps=(False, True))
    g.put(inside_out(pillow(Geo(), 'label-red', FUSE, rect(x - 12.4, x + 12.4, y - 6.8, y + 6.8, 2), -4, 16, edge=2, caps=(False, True))), I())
    lathe(g, 'label-red', [(0.01, -13), (2.6, -13), (2.6, 13), (0.01, 13)], FUSE @ toward((x, y + 8.4, -3), (1, 0, 0)), 12)
    return g


# ---------------------------------------------------------------- The engine's computer

# In the car's millimeters less the bay's shift. x along its top edge to the front, y up its ribbed side, z out of that side, toward the coolant tank.
def _computer_frame():
    along = Vector((0.0917, -0.0367, 0.995)).normalized()
    out = Vector((-1, 0.1, 0.09))
    out = (out - along * out.dot(along)).normalized()
    return axes(along, out.cross(along), out, Vector((505, 816, 1541)) - Vector((0, LAYOUT['lift'], -LAYOUT['axle'] - LAYOUT.get('back', 0))))


COMPUTER = size({'long': (-114, 114), 'low': -84, 'thick': 34}, 'measured', 'its top edge, its label, and both plugs in three photos of this car with known cameras, ± 5. How far down it goes is a guess: the strut\'s tower is below')
COMPUTER_AT = _computer_frame()


def computer():
    """
    An aluminum box that stands upright between the coolant tank and the fuse box, its ribbed side to the tank. Both plugs go in from above: the
    rear one under a black hood, the front one with its wires in the open. Each has a gray lever that pulls it in.
    """
    g, E = Geo(), COMPUTER_AT
    (a, b), low = COMPUTER['long'], COMPUTER['low']
    # Its lower rear corner is cut off where our strut tower's sheet is: a guess, like all of its lower edge.
    side = lambda by, cut, long, first=0: fillet([Vector(p) for p in ((a + by + first, -by), (a + by + first, cut), (a + long, low + by), (b - by, low + by), (b - by, -by))], 4, 3)
    pillow(g, ALU, E, side(0, low + 22, 30), -15, 0, edge=2)
    slab(g, ALU, rect(a, b, -4.5, 0.5, 2), 2.4, E @ I(0, 0, -0.4), bevel=0.8, both=False)
    slab(g, ALU, rect(a, a + 4, low + 24, 0, 1.5), 2.2, E @ I(0, 0, -0.4), bevel=0.6, both=False)
    slab(g, ALU, rect(b - 4, b, low, 0, 1.5), 2.2, E @ I(0, 0, -0.4), bevel=0.6, both=False)
    for y in (-32, -60):
        slab(g, ALU, rect(a + 18, b - 3, y - 1.4, y + 1.4), 5, E @ I(0, 0, -0.4), bevel=1, both=False)
    for x in (-72, -14, 36, 82):
        slab(g, ALU, rect(x - 0.9, x + 0.9, low + 5, -4), 3, E @ I(0, 0, -0.4), bevel=0.7, both=False)
    # The black half with the sockets, and the seal between both.
    slab(g, 'rubber', side(1, -30, 34), 4, E @ I(0, 0, -18.6), bevel=0.4)
    pillow(g, BLACK, E, side(0.8, -16, 40, 12), -COMPUTER['thick'], -18.4, edge=2)
    slab(g, 'label-white', rect(36, 70, -29, -14, 1), 0.4, E @ I(0, 0, -0.3), bevel=0.05)
    for k, x in enumerate((42, 47)):
        slab(g, 'plastic-black', rect(x, x + (4 if k else 2), -26, -17), 0.1, E @ I(0, 0, 0.2), bevel=0)
    # Two bolts at its rear end, with the bracket's ear between them.
    for y in (-20, -42):
        lathe(g, 'steel-zinc-plated', [(6.4, 0), (6.4, 1.2), (4.8, 1.4), (4.8, 5), (3.8, 6)], E @ I(a + 7, y, 2.2), 6)
    # The rear plug: its housing, the lever, and the black hood that leads its wires to the rear.
    housing = lambda x0, x1, high: pillow(g, BLACK, E @ Matrix.Rotation(-math.pi / 2, 4, 'X'), rect(x0, x1, 3, 33, 3), -2, high, edge=2)
    housing(-79, 0, 34)
    lever(g, E, -80, 2, 50)
    pillow(g, BLACK, E @ Matrix.Rotation(-math.pi / 2, 4, 'X'), rect(-76, 42, 7, 36, 9), 30, 46, edge=4)
    hood = [E @ Vector(p) for p in ((36, 50, -22), (24, 57, -22), (0, 60, -22), (-50, 61, -22), (-84, 64, -22))]
    D.skin(g, BLACK, D.along(spline(hood, 6), 5), 14.5, 20)
    way = [E @ Vector(p) for p in ((-80, 64, -22), (-94, 72, -29), (-102, 75, -31), (-108, 73, -31), (-113, 64, -30))]
    D.taped(g, spline(way, 6), 25)
    D.tie(g, E @ Vector((-83, 64, -22)), (E.to_3x3() @ Vector((1, 0, 0))), 29)
    # The front plug, with a bow of its lever over the end, and its wires.
    housing(37, 108, 22)
    lever(g, E, 36, 112, 38)
    bow = [rect(-3 - 10 * k - 8, -3 - 10 * k, 23, 34, 1) for k in range(3)]
    slab(g, 'plastic-gray', fillet([Vector(p) for p in ((-36, 18), (0, 18), (0, 39), (-36, 39))], 4, 3), 4, E @ I(108, 0, 0) @ Matrix(((0, 0, 1, 0), (0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 0, 1))) @ Matrix.Rotation(math.pi, 4, 'Y'), bow, bevel=0.6)
    for k in range(9):
        start = E @ Vector((44 + 6 * k, 20, -24 + 6 * (k % 3 - 1)))
        D.skin(g, ('plastic-white', 'wire-blue', 'label-red', 'rubber', 'wire-brown', 'plastic-white')[k % 6], D.along(spline([start, start + Vector((2, 14, -4)), E @ Vector((30 - k, 38 + (k % 3) * 3, -34 - k)), WIRES_END + Vector((k % 3 - 1, (k % 2) * 3, 0))], 6), 4), 0.9, 6)
    return g


# Where those wires come out of the harness that runs around the inverter (assemblies/inverter): the same photos, ± 5.
WIRES_END = size(Vector((550, 852, 1548)), 'measured', 'the same') - Vector((0, LAYOUT['lift'], -LAYOUT['axle'] - LAYOUT.get('back', 0)))


def lever(g, E, x0, x1, high):
    """The gray lever beside a plug: a plate with a row of windows and a step at its end."""
    outline = [(x0, high - 16), (x0 + 7, high), (x1 - 14, high), (x1, high - 5), (x1, high - 34), (x1 - 12, high - 38), (x1 - 22, high - 22), (x0 + 12, high - 26)]
    windows = [rect(x0 + 18 + 5.4 * k, x0 + 21 + 5.4 * k, high - 12, high - 4) for k in range(7)]
    slab(g, 'plastic-gray', fillet([Vector(p) for p in outline], 2, 2), 3.4, E @ I(0, 0, -2.6), windows, bevel=0.5)
    # Folded over the plug: its y looks away from the tank.
    slab(g, 'plastic-gray', rect(x0 + 8, x1 - 14, 0, 14, 2), 2.4, E @ I(0, high - 2.4, -2.4) @ Matrix.Rotation(-math.pi / 2, 4, 'X'), bevel=0.4)


# ---------------------------------------------------------------- Brakes

NECK = size((384, 905, 70), 'measured', 'two photos: ± 6')
FLUID = size({'low': (318, 452, -4, 97), 'high': (346, 452, 10, 95), 'y': (806, 850, 903)}, 'measured', 'its label’s four corners in two photos of this car with fitted cameras, ± 5: its face is at z 1461 in the car. The depth by used ones')


def brake_rows(inset, top=None):
    """`inset` in from its wall, also where that lies nearly flat: at its foot, its step, and its roof."""
    a0, a1, b0, b1 = FLUID['low']
    c0, c1, d0, d1 = FLUID['high']
    y0, y1, y2 = FLUID['y']
    rows = [(y0, a0 + 24, a1 - 14, b0 + 20, b1 - 12, 10), (y0 + 14, a0 + 6, a1 - 4, b0 + 6, b1 - 3, 11), (y0 + 22, a0, a1, b0, b1, 11), (y1 - 6, a0, a1, b0, b1, 11), (y1 + 1, a0 + 7, a1 - 1, b0 + 7, b1 - 1, 11), (y1 + 4, c0, c1 - 2, d0, d1 - 2, 11), (y2 - 9, c0 + 2, c1 - 3, d0 + 2, d1 - 3, 11), (y2 - 2, c0 + 6, c1 - 7, d0 + 6, d1 - 7, 9), (y2, c0 + 12, c1 - 13, d0 + 12, d1 - 13, 6)]
    out = []
    for y, x0, x1, z0, z1, r in rows:
        if top and y > top:
            out.append((top, *out[-1][1:]))
            break
        flat = inset if not out else -inset if y1 - 7 < y < y1 + 5 or y > y2 - 3 else 0
        out.append((y + flat, x0 + inset, x1 - inset, -(z1 - inset), -(z0 + inset), max(2, r - inset)))
    return out


WALL = size(2.2, 'guessed', 'how thick a molded tank is')
_spouts = [((388, 816, 8), (0, -0.3, -1)), ((430, 818, 8), (0.2, -0.2, -1))]


def brake_tank():
    g = Geo()
    m = 'plastic-tank'
    x, y, z = NECK
    round_ = lambda r, low, high: revolve(Geo(), m, [(0, low), (r, low), (r, high), (0, high)], UP @ I(x, -z, y), 32)
    # Two pipe ends for the booster's hoses, one below for the pump's (assemblies/brake-lines), and a blind one, since nothing hangs on it here.
    necks = [neck(at, way, 13, 9, 34, 0.8, inward=9) for at, way in _spouts]
    necks.append(neck((432, 806.7, 72.5), (13, -25, 8), 10.2, 7, 25, 0.5, 16, inward=5))
    blind, _ = neck((330, 822, 20), (-0.6, -0.1, -0.8), 13, 9, 34, 0.8, inward=4)
    vessel(g, m, [stack(Geo(), m, UP, brake_rows(0), 4), round_(25, -15, 14), blind], [stack(Geo(), m, UP, brake_rows(WALL), 4), round_(22, -12, 15)], necks)
    a0, a1, b0, b1 = FLUID['low']
    y1 = FLUID['y'][0] + 30
    ring = lambda by, y: [Vector((p.x, y, -p.y)) for p in rect(a0 - by, a1 + by, -(b1 + by), -(b0 - by), 11 + by, 4)]
    loft(g, m, [ring(-0.5, y1 - 2.4), ring(4, y1 - 2), ring(4, y1 + 2), ring(-0.5, y1 + 2.4), ring(-0.5, y1 - 2.4)], (False, False))
    tab(g, m, (292, 850, 92), (0, 1, 0), (1, -0.1, 0), 40, 24, 5, 7, 14)
    tab(g, m, (474, 858, 40), (0, 1, 0), (-1, 0, 0), 32, 24, 5, 7, 14)
    D.label(g, toward((397, 875, 94.4), (0, 0, 1), (1, 0, 0)), 'brake-danger')
    for h in (889, 868):
        box(g, m, 434, 447, h - 0.7, h + 0.7, 91, 94, 0.3)
    # The wire of its level switch.
    tube(g, 'rubber', [(452, 836, 60), (464, 842, 62), (482, 862, 50), (504, 868, 30), (512, 860, 12)], 2.6, 5, 8)
    plug(g, (512, 860, 12), (0.2, -0.6, -0.8), (0, 1, 0), 14, 10, 26, 0, 'plastic-gray')
    return g


def brake_cap():
    """The cap: a wide black disc with a dome of rubber in it. This car's was new in 2023."""
    g = Geo()
    x, y, z = NECK
    place = UP @ I(x, -z, y)
    carve(g, BLACK, [knurled(Geo(), BLACK, place, 28, 1, 18, 40, 0.9)], [revolve(Geo(), BLACK, [(0, 0), (25.4, 0), (25.4, 14.6), (0, 14.6)], place, 36)])
    # The rubber that sits on the neck's edge.
    revolve(g, 'rubber', [(0, 13.8), (25.2, 13.8), (25.2, 14.8), (0, 14.8)], place, 36)
    lathe(g, BLACK, [(24, 17), (23, 19), (13.5, 19.4), (13, 25), (11, 27), (5, 28), (0.01, 28)], place, 32)
    slab(g, 'label-yellow', [(18.5 + 5 * math.cos(t), 5 * math.sin(t)) for t in (math.pi / 4 * k + math.pi / 8 for k in range(8))], 0.4, place @ I(0, 0, 19), bevel=0.08)
    return g


BOOSTER = size((356, 742, -165), 'guessed', 'on the firewall in front of the brake pedal: no photo shows it in place, ± 50')
B = toward(BOOSTER, (0, 0, 1), (1, 0, 0))  # x to the left, y up, z to the front


NOZZLES = [(22, 122), (28, 160)]
# The ports of the brake tubes, as assemblies/brake-lines has them in the car's millimeters: up and to the front.
TUBE_PORTS = [(781, 1384), (781, 1400), (781, 1416), (755, 1390), (755, 1412)]
TUBE_PORTS = [Vector((318, y - LAYOUT['lift'], z + LAYOUT['axle'] + LAYOUT.get('back', 0))) for y, z in TUBE_PORTS]


def closed(at, way, r, long):
    """A plain closed cylinder, for cuts."""
    return revolve(Geo(), ALU, [(0, 0), (r, 0), (r, long), (0, long)], toward(at, way), 20)


def booster():
    """The brake booster with its valves and computer: a block of aluminum, 47050-47781, with a pressure chamber on top."""
    s = 1 if (B.to_3x3() @ Vector((0, 1, 0))).y > 0 else -1
    q = lambda x, y, z: B @ Vector((x, s * y, z))
    shapes = [box(Geo(), ALU, *sorted((q(-46, 0, 0).x, q(42, 0, 0).x)), BOOSTER[1] - 48, BOOSTER[1] + 26, BOOSTER[2] + 26, BOOSTER[2] + 178, 0),
              drum(Geo(), ALU, q(0, 0, 4), (0, 0, 1), 34, 40, 2), drum(Geo(), ALU, q(-8, -8, 150), (0, 0, 1), 27, 92, 3),
              box(Geo(), ALU, BOOSTER[0] - 34, BOOSTER[0] + 30, BOOSTER[1] - 30, BOOSTER[1] + 34, BOOSTER[2] + 170, BOOSTER[2] + 226, 0)]
    # The chamber lies across, on top, with a round lid on its right end.
    shapes += [drum(Geo(), ALU, q(-62, 66, 58), (1, 0, 0), 31, 118, 4), drum(Geo(), ALU, q(50, 74, 58), (1, 0.1, 0), 20, 46, 4), box(Geo(), ALU, BOOSTER[0] - 24, BOOSTER[0] + 24, BOOSTER[1] + 10, BOOSTER[1] + 60, BOOSTER[2] + 34, BOOSTER[2] + 82, 0)]
    for k in range(4):
        shapes.append(drum(Geo(), ALU, q(-32 + 22 * k, 20, 112 + 18 * (k % 2)), (0, 1, 0), 9, 16, 1))
    # Inside, as far as the fluid goes: the main cylinder, a way into it from each nozzle, and one out to the front block's ports. Nobody shows it open.
    way = Vector((0.5, 0.8, 0.1)).normalized()
    cuts = [drum(Geo(), ALU, q(0, 0, 46), (0, 0, 1), 11, 168, 0.1)]
    for x, z in NOZZLES:
        at, foot = q(x, 24, z), q(0, 0, z)
        cuts += [closed(at + way * 6, -way, 4.5, 14), closed(at - way * 5, foot - (at - way * 5), 3.4, (foot - at).length)]
    # In front, the tubes' ports open into a wider room. In the real one valves sit between them.
    cuts.append(drum(Geo(), ALU, q(0, 0, 176), (0, 0, 1), 18, 40, 0.1))
    # The chamber on top is a cylinder with a piston and springs, not a rod of metal: its lid is 48 across.
    cuts.append(drum(Geo(), ALU, q(-58, 66, 58), (1, 0, 0), 23, 104, 1))
    shapes += [closed(at + Vector((-1, 0, 0)), (1, 0, 0), 7.8, 12) for at in TUBE_PORTS]
    cuts += [closed(at + Vector((-4, 0, 0)), (1, 0, 0), 6, 34) for at in TUBE_PORTS]
    g = cast(Geo(), ALU, shapes, 15000, cuts, voxel=1.7, soften=3)
    for at in TUBE_PORTS:
        revolve(g, 'aluminum-machined', [(4.7, 0), (7.6, 0), (7.6, 28), (1.9, 28), (1.9, 7), (4.7, 7)], toward(at + Vector((-1.2, 0, 0)), (1, 0, 0)), 20)
    drum(g, 'aluminum-machined', q(-66, 66, 58), (1, 0, 0), 24, 6, 1.5, 32)
    slab(g, 'paint-black', fillet([(-50, -50), (50, -50), (50, 50), (-50, 50)], 12), 5, B, [circle(0, 0, 27, 32), *[circle(a, b, 4.4, 12) for a in (-38, 38) for b in (-38, 38)]], bevel=0.8)
    for a in (-38, 38):
        for b in (-38, 38):
            lathe(g, 'steel-zinc-plated', [(4, -30), (4, 4)], B @ I(a, b, 0), 12)
    # Its computer hangs below, with ribs and the wide plug on the car's left.
    box(g, 'aluminum-machined', BOOSTER[0] - 48, BOOSTER[0] + 40, BOOSTER[1] - 62, BOOSTER[1] - 47, BOOSTER[2] + 40, BOOSTER[2] + 156, 1)
    down = UP @ I(BOOSTER[0] - 4, -BOOSTER[2] - 97, BOOSTER[1] - 92)
    pillow(g, ALU, down, rect(-46, 46, -63, 63, 5), 0, 31, edge=3)
    D.insides(g, ALU, down, rect(-46, 46, -63, 63, 5), 0, 31)
    for k in range(14):
        z = BOOSTER[2] + 44 + 8 * k
        box(g, ALU, BOOSTER[0] - 44, BOOSTER[0] + 36, BOOSTER[1] - 98, BOOSTER[1] - 90, z - 1.2, z + 1.2, 0.5)
    box(g, BLACK, BOOSTER[0] + 40, BOOSTER[0] + 66, BOOSTER[1] - 88, BOOSTER[1] - 54, BOOSTER[2] + 48, BOOSTER[2] + 136, 4, 2)
    for k, m in ((0, 8), (1, 30), (2, -18), (3, -40)):
        lathe(g, 'steel-zinc-plated', [(6, 0), (6, 5), (4.6, 6)], toward(q(m, 27, 108 + 14 * (k % 2)), (0, 1, 0)), 6)
    for line in ([q(-36, 92, 74), q(-40, 112, 96), q(-30, 100, 130), q(-20, 60, 150), q(-16, 32, 156)], [q(10, 92, 74), q(12, 108, 98), q(14, 80, 128), q(16, 34, 136)]):
        tube(g, 'steel-galvanized' if line[0].x < BOOSTER[0] - 20 else 'paint-black', line, 3, 5, 10)
    # The two nozzles for the tank's hoses.
    for x, z in NOZZLES:
        spout(g, 'plastic-white', q(x, 24, z) - way * 6, way, 13, 9, 36, 0.8)
    return g


def booster_rod():
    """The boot and the fork that the pedal pushes. The rod slides."""
    g = Geo()
    back = toward(BOOSTER, (0, 0, -1), (1, 0, 0))
    lathe(g, 'steel-zinc-plated', [(0.01, -10), (6, -10), (6, 66), (0.01, 66)], back, 14)
    lathe(g, 'steel-zinc-plated', [(9, 50), (9, 58), (8, 59)], back, 6)
    for x in (-10, 7.6):
        slab(g, 'steel-galvanized', fillet([(62, -9), (98, -9), (98, 9), (62, 9)], [2, 8, 8, 2]), 2.4, back @ frame((x, 0, 0), (0, 0, 1), (0, 1, 0)), [circle(88, 0, 4.2, 12)], bevel=0.4)
    slab(g, 'steel-galvanized', rect(-10, 10, -9, 9, 2), 2.6, back @ I(0, 0, 62), bevel=0.4)
    return g


def booster_boot():
    g = Geo()
    back = toward(BOOSTER, (0, 0, -1), (1, 0, 0))
    rows = [(27, 0)]
    for k in range(6):
        rows += [(26 - k * 1.8, 5 + 8 * k), (19 - k * 1.8, 9 + 8 * k)]
    lathe(g, 'rubber', [*rows, (7, 56)], back, 28)
    return g


_ways = [Vector(w).normalized() for _, w in _spouts]
_nozzles = [Vector((BOOSTER[0] + x, BOOSTER[1] + 24, BOOSTER[2] + z)) for x, z in NOZZLES]
_up = Vector((0.5, 0.8, 0.1)).normalized()
BRAKE_HOSES = [[Vector(_spouts[0][0]) + _ways[0] * 10, Vector(_spouts[0][0]) + _ways[0] * 34, Vector((396, 800, -44)), _nozzles[0] + _up * 26, _nozzles[0] + _up * 8],
               [Vector(_spouts[1][0]) + _ways[1] * 10, Vector(_spouts[1][0]) + _ways[1] * 32, Vector((432, 802, -20)), Vector((420, 796, -10)), _nozzles[1] + _up * 26, _nozzles[1] + _up * 8]]


def tank_bracket():
    """The sheet that carries the brake fluid tank."""
    g = Geo()
    m = 'steel-galvanized'
    slab(g, m, fillet([(297, -106), (311, -106), (330, -60), (452, -50), (486, -54), (486, -26), (440, -20), (326, -24), (297, -70)], 5), 2.2, UP @ I(0, 0, 800), [circle(292, -92, 4, 12), circle(474, -40, 4, 12)], bevel=0.4)
    for x, z in ((292, 92), (474, 40)):
        # The left post stands beside the orange cable's wrap.
        slab(g, m, rect(-5 if x < 400 else -10, 7 if x < 400 else 10, 0, 48 if x < 400 else 56, 2), 2.2, toward((x + (11 if x < 400 else 0), 801, z - 12), (0, 0, 1), (1, 0, 0)), bevel=0.4)
        slab(g, m, rect(x - 12, x + 12, -z - 13, -z + 14, 3), 2.2, UP @ I(0, 0, 847.6 if x < 400 else 855.6), [circle(x, -z, 3.6, 12)], bevel=0.4)
    return g


# ---------------------------------------------------------------- Washers

WASHER_CAP = size((-456, 783, 514), 'measured', 'the scan, and the photo of a Prius v: ± 6')
WASHER = size((-616, 330, 560), 'guessed', 'in front of the right front wheel, behind the bumper: no photo shows it in place, ± 50')


def washer_shape(inset=0, top=None):
    """The tank from below up: a narrow foot for the pumps, and a wide body. Its outline has five corners."""
    x, y, z = WASHER
    body = [(-78, -74), (30, -96), (92, -40), (84, 62), (-62, 84)]
    rows = []
    for h, k, move in ((0, 0.4, (-10, -14)), (6, 0.5, (-10, -14)), (52, 0.56, (-8, -12)), (92, 0.93, (0, 0)), (98, 0.98, (0, 0)), (104, 1, (0, 0)), (210, 0.96, (0, 2)), (222, 0.92, (0, 2)), (227, 0.8, (0, 2))):
        if top and h > top:
            rows.append([Vector((p.x, y + top, p.z)) for p in rows[-1]])
            break
        ring = fillet([(a * k + move[0], b * k + move[1]) for a, b in body], 20 * k + 3, 5)
        ring = shrink(ring, inset) if inset else ring
        rows.append([Vector((x + p.x, y + h + (inset if not rows else -inset if h > 200 else 0), z - p.y)) for p in ring])
    return rows


PUMPS = size([(-596, 366, 520), (-640, 360, 524)], 'guessed', 'side by side at the foot of the tank, one for each window, as on used ones')
PUMP_WAY = Vector((0.25, 0, -1)).normalized()


def washer_tank():
    g = Geo()
    m = 'plastic-tank'
    x, y, z = WASHER
    bosses = [pillow(Geo(), m, toward(Vector(at) - PUMP_WAY * 30, PUMP_WAY), circle(0, 0, 21, 24), 0, 28, edge=2) for at in PUMPS]
    # Open at the filler's seal, and where each pump is pushed in.
    holes = [closed((x + 40, y + 200, z + 26), (0, 1, 0), 19.5, 40), *(closed(Vector(at) - PUMP_WAY * 26, PUMP_WAY, 14, 32) for at in PUMPS)]
    vessel(g, m, [loft(Geo(), m, washer_shape()), *bosses], [loft(Geo(), m, washer_shape(WALL))], (), holes)
    seam = lambda by, h: [Vector((x + p.x, y + h, z - p.y)) for p in fillet([(-78 - by, -74 - by), (30 + by * 0.4, -96 - by), (92 + by, -40), (84 + by, 62 + by * 0.6), (-62 - by, 84 + by)], 23, 5)]
    loft(g, m, [seam(-0.5, 101), seam(4, 101.5), seam(4, 105.5), seam(-0.5, 106), seam(-0.5, 101)], (False, False))
    for at, along, long in (((x + 128, y + 250, z - 60), (-0.75, -0.5, 0.2), 74), ((x - 98, y + 140, z + 30), (1, 0, -0.2), 34), ((x + 84, y + 30, z + 24), (-1, 0.2, 0), 40)):
        tab(g, m, at, (0, 0.1, 1), along, long, 26, 6, 7.5, 15)
    return g


def washer_seal():
    """The rubber that the filler's pipe is pushed into."""
    x, y, z = WASHER
    return D.has(revolve(Geo(), 'rubber', [(18.4, 0), (26, 0), (26, 4), (23, 5), (23, 9), (18.4, 9)], toward((x + 40, y + 223, z + 26), (0, 1, 0)), 32), 'molding')


def washer_bush(at):
    """The rubber that each pump is pushed into: it seals the tank, and holds the pump without a screw."""
    return D.has(revolve(Geo(), 'rubber', [(12.2, -3), (20, -3), (20, 5), (12.2, 5)], toward(Vector(at) + PUMP_WAY * -1, PUMP_WAY), 24), 'molding')


def washer_stick():
    """The stick below the cap that shows how much is left."""
    a = Vector(WASHER_CAP)
    g = tube(Geo(), 'plastic-white', [a + Vector((10, -2, 6)), a + Vector((8, -60, 6)), a + Vector((-14, -100, 14)), a + Vector((-62, -152, 38))], 2, 8, 8)
    return D.has(g, 'molding')


def washer_filler():
    """The neck from the cap down to the tank, in three pieces that slide into each other."""
    x, y, z = WASHER
    a, b = Vector(WASHER_CAP), Vector((x + 40, y + 222, z + 26))
    line = [a + Vector((0, -6, 0)), a + Vector((0, -40, 2)), a + Vector((-16, -88, 12)), a + Vector((-70, -150, 40)), b + Vector((0, 48, 0)), b + Vector((0, 22, 0)), b + Vector((0, -14, 0))]
    g = Geo()
    m = 'plastic-white'
    hose(g, line, 38, 2.4, m, 6, 24)
    revolve(g, m, [(18, -37), (26, -34), (30, -30), (33, -6), (33, 0), (30.5, 0), (30.5, -6), (27.5, -29), (23, -32), (18, -34)], toward(a, (0, 1, 0)), 40)
    revolve(g, m, [(19, 0), (23, 0), (23, 26), (19, 26)], toward(a + Vector((0, -50, 3)), (-0.1, -1, 0.1)), 28)
    tab(g, m, a + Vector((-56, -16, -8)), (0, 1, 0), (1, 0, 0), 28, 20, 4, 7)
    return g


def washer_cap():
    """The lid: a flap of black plastic with a tongue to lift it, on a strap."""
    g = Geo()
    place = UP @ I(WASHER_CAP[0], -WASHER_CAP[2], WASHER_CAP[1])
    lathe(g, BLACK, [(33.4, -5), (34.5, -4), (34.5, 2.5), (33, 4), (28, 4), (27, 3), (0.01, 3)], place, 44)
    revolve(g, BLACK, [(27, -14), (29.4, -14), (30, -4), (27, -4)], place, 36)
    # The rubber that closes the neck's edge.
    revolve(g, 'rubber', [(29.6, -0.6), (33.4, -0.6), (33.4, 3.4), (29.6, 3.4)], place, 44)
    slab(g, BLACK, fillet([(-9, 30), (9, 30), (9, 44), (-9, 44)], 5), 3, place, bevel=0.6)
    # A sign: a windshield as an arc, with drops.
    arc = [(22 * math.sin(t), -2 + 14 * math.cos(t)) for t in (math.radians(-50 + 10 * k) for k in range(11))]
    tube(g, 'plastic-gray', [place @ Vector((a, b, 3.2)) for a, b in arc], 0.9, 3, 5)
    tube(g, 'plastic-gray', [place @ Vector((a * 0.62, b * 0.5 - 8, 3.2)) for a, b in arc], 0.9, 3, 5)
    for k in range(5):
        lathe(g, 'plastic-gray', [(1.1, 3), (0.7, 3.8)], place @ I(-12 + 6 * k, 17 - abs(k - 2) * 1.6, 0), 8)
    return g


def washer_pump(at, m='rubber'):
    """A pump the size of a thumb: a white sieve, a rubber seal, the motor, its nozzle, and its plug."""
    g = Geo()
    place = toward(Vector(at), PUMP_WAY, (1, 0, 0))
    s = 1 if (place.to_3x3() @ Vector((0, 1, 0))).y > 0 else -1
    revolve(g, 'plastic-white', [(6, -26), (11, -26), (12, -25), (12, -21), (6, -21)], place, 24)
    shell = revolve(Geo(), BLACK, [(0, -22), (12.4, -22), (12.4, 2), (18, 3), (18, 7), (15.5, 9), (15.5, 30), (13, 33), (0, 33)], place, 28)
    # The room of its wheel. The motor above it is one solid piece.
    room = revolve(Geo(), BLACK, [(0, -23), (9, -23), (9, 18), (0, 18)], place, 24)
    vessel(g, BLACK, [shell], [room], [neck(place @ Vector((0, -s * 12, 14)), (0.2, -1, -0.1), 6.6, 3.8, 24, 0.5, 14, inward=2, deep=6)])
    for z in (-14, -8):
        revolve(g, 'rubber', [(12.4, z - 1.4), (14.3, z), (12.4, z + 1.4)], place, 24)
    plug(g, place @ Vector((0, s * 10, 22)), place.to_3x3() @ Vector((0, s * 1, 0.2)), PUMP_WAY, 18, 13, 26, 2, 'plastic-gray')
    return g


# ---------------------------------------------------------------- Horns

HORNS = size([(28, 560, 722), (290, 520, 726)], 'guessed', 'behind the grille, high tone in the middle and low tone on the car\'s left, as the drawing has them: ± 60')


def horn(at, bracket, deep):
    """A flat horn: a black disc with a chrome rim, a pin in its middle, and a steel strap."""
    g = Geo()
    place = toward(at, (0, 0, 1), (1, 0, 0))
    lathe(g, 'paint-black', [(0.01, -22 - deep), (17, -22 - deep), (19, -20 - deep), (20, -14), (38, -9), (43, -4), (44, -1)], place, 44)
    revolve(g, 'steel-bare', [(43, -2.4), (45.6, -2.4), (45.6, 2.4), (43, 2.4)], place, 48)
    lathe(g, 'paint-black', [(44, 1), (43, 5), (36, 8), (26, 8.4), (20, 3), (9, 2.4), (8, 7), (0.01, 7)], place, 44)
    lathe(g, 'steel-zinc-plated', [(4, 6), (4, 9.4), (3, 10)], place, 6)
    back = toward(Vector(at) + Vector((0, 0, -23 - deep)), (0, 0, -1), (1, 0, 0))
    lathe(g, 'steel-zinc-plated', [(8, 2.6), (8, 8), (6.4, 9.4)], back, 6)
    way = Vector((bracket[0], bracket[1], 0)).normalized()
    strap = toward(back.translation, (0, 0, -1), way)
    slab(g, 'paint-black', fillet([(-13, -13), (84, -13), (92, -5), (92, 5), (84, 13), (-13, 13)], 3), 2.6, strap, [circle(80, 0, 5, 16)], bevel=0.4)
    plug(g, Vector(at) + Vector((-36, -28, -16)), (-0.6, -0.5, -0.4), (0, 0, 1), 18, 12, 24, 2)
    return g


def horn_bolt(at, bracket, deep):
    return Vector(at) + Vector((bracket[0], bracket[1], 0)).normalized() * 80 + Vector((0, 0, -25.8 - deep))


STRAPS = [((0, 1), 0), ((0.3, 1), 3)]

# ---------------------------------------------------------------- Together

# Meant: caps on necks, plugs in their sockets, hoses over nozzles, fluids in tanks, and fuses in their deck.
MEANT = [
    *((name, '') for name in ('washer-tank-bolt', 'brake-tank-bolt', 'fuse-box-bolt', 'brake-booster-nut', 'horn-bolt', 'brake-fluid-hose-1-clamp', 'brake-fluid-hose-2-clamp')),
    ('fuse-box-', 'fuse-box$'), ('jump-terminal', 'fuse-box$'), ('look-jump-terminal', 'jump-terminal'), ('look-jump-terminal', 'fuse-box'), ('look-brake-fluid-cap', 'brake-fluid-tank$'), ('brake-fluid$', 'brake-fluid-tank$'),
    ('brake-fluid-hose', 'brake-fluid-tank$'), ('brake-fluid-hose', 'brake-booster$'), ('brake-booster-boot', 'brake-booster'), ('brake-booster-boot', 'look-brake-booster-rod'), ('look-brake-booster-rod', 'brake-booster$'),
    ('washer-', 'washer-tank$'), ('washer-pump-', 'washer-fluid'), ('washer-pump-front$', 'washer-pump-rubber-front$'), ('washer-pump-rear$', 'washer-pump-rubber-rear$'), ('washer-level-stick$', 'washer-filler'), ('washer-level-stick$', 'look-washer-cap'), ('washer-filler-seal$', 'washer-filler$'), ('look-washer-cap', 'washer-filler'), ('horn-', 'horn-'),
]


def build():
    begin((0, 0, 0))
    root = 'bay-electrics-and-fluids'
    node(root)
    part('fuse-box', root, FUSE_AT, fuse_case(), out=[0.12, 0, 0])
    part('fuse-box-lid', root, FUSE_AT, fuse_lid(), out=[0.12, 0.22, 0.03])
    for one in RELAYS:
        part(f'fuse-box-relay-{one[0]}', 'fuse-box', FUSE @ Vector((one[1], one[2], -10)), relay_(*one), out=[0, 0.08, 0.01])
    part('fuse-box-fuses', 'fuse-box', FUSE_AT, fuses(), out=[0, 0.05, 0.01])
    part('jump-terminal', 'fuse-box', FUSE @ Vector((*JUMP, 0)), jump_terminal())
    part('jump-terminal-flap', 'fuse-box', FUSE @ Vector((JUMP[0], JUMP[1] + 8.4, -3)), jump_flap(), moves=True)
    up = FUSE.to_3x3() @ Vector((0, 0, 1))
    bolts('fuse-box-bolt', root, [FUSE @ Vector((x, y, -37.6)) for x, y in ((-76, 40), (78, -20), (0, -133))], up, 'bolt-9155180616', way=[0.12, 0.08, 0])
    part('engine-computer', root, COMPUTER_AT.translation, computer(), out=[0.03, 0.16, 0])

    part('brake-fluid-tank', root, (386, 850, 60), brake_tank(), out=[0, 0.12, 0])
    part('brake-fluid', 'brake-fluid-tank', (386, 810, 60), stack(Geo(), 'fluid-brake', UP, brake_rows(2, 885), 4))
    part('brake-fluid-cap', 'brake-fluid-tank', NECK, brake_cap(), moves=True, out=[0, 0.08, 0])
    part('brake-tank-bracket', root, (386, 810, 50), tank_bracket(), out=[0, 0.04, 0.02])
    bolts('brake-tank-bolt', root, [(292, 855.4, 92), (474, 863.4, 40)], (0, 1, 0), 'bolt-91631g0612', way=[0, 0.2, 0])
    part('brake-booster', root, BOOSTER, booster(), out=[0, -0.06, 0])
    part('brake-booster-boot', 'brake-booster', BOOSTER, booster_boot())
    part('brake-booster-rod', 'brake-booster', BOOSTER, booster_rod(), moves=True)
    bolts('brake-booster-nut', root, [B @ Vector((a, b, -12)) for a in (-38, 38) for b in (-38, 38)], (0, 0, -1), 'nut-9415180800', way=[0, -0.06, -0.12])
    for k, line in enumerate(BRAKE_HOSES, 1):
        part(f'brake-fluid-hose-{k}', root, line[2], hose(Geo(), line, 18, 2.9), out=[0.06, 0.04, 0])
        clamps(f'brake-fluid-hose-{k}-clamp', root, line, 'spring-clamp-9613741501', 6)

    part('washer-tank', root, WASHER, washer_tank(), out=[-0.1, -0.05, 0])
    part('washer-fluid', 'washer-tank', WASHER, loft(Geo(), 'label-blue', washer_shape(4, 165)))
    part('washer-filler', root, Vector(WASHER_CAP) + Vector((0, -60, 0)), washer_filler(), out=[-0.02, 0.06, 0])
    hinge = Vector(WASHER_CAP) + Vector((0, 0, 34))
    part('washer-filler-seal', root, Vector(WASHER) + Vector((40, 225, 26)), washer_seal(), out=[0, 0.02, 0])
    part('washer-level-stick', root, Vector(WASHER_CAP) + Vector((8, -60, 6)), washer_stick(), out=[-0.02, 0.1, 0])
    part('washer-cap', root, Vector((WASHER_CAP[0], WASHER_CAP[1], WASHER_CAP[2] - 34)), washer_cap(), moves=True, out=[-0.02, 0.14, 0])
    for name, at in zip(('front', 'rear'), PUMPS):
        part(f'washer-pump-{name}', root, at, washer_pump(at), out=[-0.08, -0.05, -0.08])
        part(f'washer-pump-rubber-{name}', root, at, washer_bush(at), out=[-0.05, -0.03, -0.05])
    x, y, z = WASHER
    bolts('washer-tank-bolt', root, [(x + 128, y + 250.6, z - 53.9), (x - 98, y + 140.6, z + 36.1), (x + 84, y + 30.6, z + 30.1)], (0, 0.1, 1), 'bolt-9155180616', way=[-0.1, -0.05, 0.08])

    for name, at, (bracket, deep) in zip(('high', 'low'), HORNS, STRAPS):
        part(f'horn-{name}', root, at, horn(at, bracket, deep), out=[0, 0, 0.08])
    bolts('horn-bolt', root, [horn_bolt(at, bracket, deep) + Vector((0, 0, 2.8)) for at, (bracket, deep) in zip(HORNS, STRAPS)], (0, 0, 1), 'bolt-91671a0816', way=[0, 0, 0.13])


if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'bay-electrics-and-fluids.glb'))
