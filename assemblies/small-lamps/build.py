"""
The small lamps of a Prius Plus (ZVW40), and all bulbs: footwells, glove box, trunk, and what stands behind the big lamps' housings, such as sockets, seals,
leveling motors, and repair brackets. Also the last small parts in the fuse box and the gear lever's unit.

    blender/make.sh small-lamps

In the car's millimeters: x to its left, y up, z to the front. Each stands at the nearest place with room behind or in its lamp (`uv run blender/room.py free`).
Bulbs have the usual look and about the size of their kind, by the watts in the catalog.
"""
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
import bay  # noqa: E402
import details as D  # noqa: E402
import electrics as E  # noqa: E402
from bay import part, toward  # noqa: E402
from electrics import facing, shifted  # noqa: E402
from hangs import hang  # noqa: E402
from kit import Geo, begin, box, circle, finish, lathe, node, rect, size, slab  # noqa: E402

V = Vector
BLACK, GRAY, WHITE = 'plastic-black', 'plastic-gray', 'plastic-white'
FLIP = Matrix.Scale(-1, 4, (1, 0, 0))
W5W = size((10, 19, 9), 'guessed', 'glass, length, and foot of a small wedge bulb, as they usually are')
W21W = size((20, 28, 15), 'guessed', 'the same of a 21 W wedge bulb')
SIDES = ('left', 'right')


def twice(name, root, spot, geo, **extras):
    out = extras.pop('out', None)
    for side, sign in zip(SIDES, (1, -1)):
        part(f'{name}-{side}', root, (spot[0] * sign, *spot[1:]), geo if sign > 0 else Geo().put(geo, FLIP), **({'out': [out[0] * sign, *out[1:]]} if out else {}), **extras)


def wedge(at, out, kind=W5W, mat='glass-clear', socket=True):
    """A bulb without a metal cap, in its socket."""
    glass, long, base = kind
    here = toward(at, out)
    g = E.bulb(Geo(), here, glass, long, base, 7, mat)
    if socket:
        r = glass / 2 + 2
        lathe(g, GRAY, [(r - 1.6, -2), (r, -2), (r, -8), (r + 2, -8), (r + 2, -10), (r - 1, -11), (r - 1.4, -14), (0.05, -14)], here, 20)
    return g


def festoon(at, along, long=31, thick=8):
    """A bulb with a metal cap at both ends, C5W and its like."""
    g = Geo()
    here = toward(at, along)
    h = long / 2
    lathe(g, 'glass-clear', [(thick * 0.36, -h + 6), (thick * 0.5, -h + 9), (thick * 0.5, h - 9), (thick * 0.36, h - 6)], here, 18)
    for s in (-1, 1):
        lathe(g, 'steel-zinc-plated', [(thick * 0.42, s * (h - 7)), (thick * 0.42, s * (h - 2)), (1.2, s * h), (0.05, s * h)][::s], here, 16)
    D.skin(g, 'steel-zinc-plated', D.along([here @ V((0, 0, -h + 6)), here @ V((0, 0, h - 6))], 6), 0.3, 5)
    return D.has(g, 'glass')


def lamp_box(at, face, wide, long, high, seed):
    """A small lamp that snaps into a hole: a clear lens in a black box, with a wedge bulb behind it and a plug at its end."""
    g = Geo()
    here = facing(at, face)
    D.body(g, BLACK, here, rect(-wide / 2, wide / 2, -long / 2, long / 2, 2, 2), 0, high - 3, 0.8, 0.5, 1)
    slab(g, 'lamp-clear', rect(-wide / 2 + 2, wide / 2 - 2, -long / 2 + 2, long / 2 - 2, 2, 2), 3.2, shifted(here, 0, 0, high - 3.4), (), 0.8)
    D.ribs(g, 'lamp-clear', here, -wide / 2 + 4, wide / 2 - 4, -long / 2 + 3, long / 2 - 3, 0.5, 6, 0, high - 0.2, 0.6)
    for s in (-1, 1):
        D.clip(g, BLACK, here @ Matrix.Translation((s * wide / 2, 0, high * 0.4)) @ Matrix(((0, 0, s, 0), (s, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))), wide=5, long=min(7, high * 0.7))
    rot = here.to_3x3()
    D.plug(g, here @ V((0, long / 2 - 1, high * 0.4)), rot @ V((0, 1, 0)), rot @ V((0, 0, -1)), 12, min(8, high * 0.6), 11, WHITE, ways=2, tail=9, lock=None)
    return D.has(g, 'molding')


def rear_lamp():
    g = lamp_box((2, 1121, -2100), 'up', 84, 38, 20, 5)
    return g


# ---------------------------------------------------------------- Behind the headlights


def leveling_motor():
    """The motor that tilts the headlight's lens: a flat black box with gray insides, and a threaded rod with a ball."""
    g = Geo()
    here = facing((623, 700, 1770), 'front')
    D.body(g, BLACK, here, rect(-21, 21, -27, 27, 6, 4), 0, 15, 1.5, 1, 1)
    D.seam_line(g, BLACK, here, rect(-21, 21, -27, 27, 6, 4), 8)
    D.body(g, GRAY, here @ Matrix.Rotation(math.pi, 4, 'Y'), rect(-18, 18, -24, 22, 5, 3), 0, 8, 1.5, 0, 2)
    lathe(g, BLACK, [(12, 14), (12, 19), (10, 21), (5, 21)], here, 24)
    for a in range(6):
        D.rib(g, BLACK, here @ Matrix.Rotation(math.radians(60 * a), 4, 'Z'), (9, 0), (14, 0), 4, 1.6, 15)
    lathe(g, 'steel-zinc-plated', [(3, 20), (3, 27), (1.6, 28), (1.6, 29.4), (3, 31), (2.4, 33), (0.05, 34)], here, 14)
    rot = here.to_3x3()
    D.plug(g, here @ V((8, -24, 2)), rot @ V((0, -1, 0)), rot @ V((0, 0, -1)), 18, 13, 20, GRAY, ways=3, tail=12, mate=3)
    D.raised(g, BLACK, shifted(here, 0, -18, 15), '>PBT<', 4, 0.3)
    return D.has(g, 'bosses')


def ring_seal():
    g = Geo()
    here = facing((623, 700, 1789), 'front')
    D.skin(g, 'rubber', D.along([here @ V((14.6 * math.cos(t), 14.6 * math.sin(t), 0)) for t in (math.radians(10 * k) for k in range(37))], 3), 1.6, 8)
    return g


def rear_cap():
    """The round lid on the housing's back, for reaching the lamp."""
    g = Geo()
    here = facing((702, 760, 1618), 'rear') @ Matrix.Scale(0.8, 4)
    lathe(g, BLACK, [(33, 0), (35, 0), (35, 9), (33, 11), (26, 11.6), (24, 9), (0.05, 9)], here, 40)
    for a in range(12):
        D.rib(g, BLACK, here @ Matrix.Rotation(math.radians(30 * a), 4, 'Z'), (34, 0), (36.6, 0), 8, 2.4, 1)
    D.rib(g, BLACK, here, (-20, 0), (20, 0), 6, 4, 8.9)
    return D.has(g, 'molding', 'clips', 'ribs')


def headlamp_cord():
    g = Geo()
    line = [(462, 736, 1962), (476, 728, 1950), (490, 726, 1936), (504, 722, 1930)]
    D.taped(g, line, 6, n=8)
    D.plug(g, line[0], V((0.75, -0.45, -0.5)), (0, 1, 0), 18, 14, 18, GRAY, ways=0, mate=3)
    D.plug(g, line[-1], V((-1, 0.2, 0.3)), (0, 1, 0), 13, 11, 12, GRAY, ways=0, lock=None)
    return g


def mount(at, face, turn, seed):
    """A repair bracket: the small leg that a broken lamp housing gets screwed on in place of its own."""
    g = Geo()
    here = facing(at, face, turn)
    slab(g, BLACK, rect(-12, 12, -8, 8, 3, 3), 3, here, [[V(p) for p in circle(-6, 0, 2.4, 12)], [V(p) for p in circle(6, 0, 2.4, 12)]], 0.5)
    box(leg := Geo(), BLACK, -10, 10, 6, 9, 0, 14, 0.8)
    box(leg, BLACK, -1.2, 1.2, -6, 7, 2, 11, 0.4)
    g.put(leg, here)
    for x in (-6, 6):
        D.hexhead(g, shifted(here, x, 0, 3), 5.5, 2.4, 8, '4T')
    return D.has(g, 'bolts', 'pressing', 'ribs', 'holes', 'molding')


def lamp_foot():
    """The block on the bumper's beam that the headlight's nose rests on (52126-47010)."""
    g = Geo()
    here = facing((476, 620, 2034), 'up')
    D.body(g, BLACK, here, rect(-28, 28, -24, 24, 4, 3), 0, 44, 2, 1, 4)
    D.ribs(g, BLACK, here, -22, 22, -18, 18, 3, 3, 2, 43.8, 1.6)
    for s in (-1, 1):
        E.ear(g, here, s * 24, -14, 0 if s > 0 else 180, 10, 14, 6.4, 3, BLACK)
        for y in (-22, 22):
            D.rib(g, BLACK, here @ Matrix.Translation((s * 14, y, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), (-1.5, 0), (1.5, 0), 34, 2, 2)
    return D.has(g, 'molding', 'pressing')


def foot_screw():
    g = Geo()
    D.hexhead(g, facing((476, 667, 2034), 'up'), 8, 4, 14, '4T')
    return g


def fog_bulb():
    """The halogen bulb of a front fog lamp: a slim glass on a plastic elbow with its plug."""
    g = Geo()
    here = facing((527, 361, 2150), 'front')
    E.bulb(g, shifted(here, 0, 0, 8), 11, 26, 10, 4)
    lathe(g, 'plastic-gray', [(13, -4), (13, 1), (10, 2), (10, 6), (6, 8)], here, 24)
    lathe(g, 'rubber', [(10.4, 2.4), (11.6, 3.4), (10.4, 4.4)], here, 24)
    rot = here.to_3x3()
    D.plug(g, here @ V((0, -8, -2)), rot @ V((0, -1, 0)), rot @ V((0, 0, -1)), 17, 11, 14, GRAY, ways=2, tail=9)
    return D.has(g, 'molding')


# ---------------------------------------------------------------- Behind the tail lamps

BOARD_X = 566


def bulb_board():
    """The gray board that carries the tail lamp's bulbs: it unscrews from inside, with its contacts and plug."""
    g = Geo()
    here = facing((BOARD_X, 936, -2004), 'left')
    outline = [(-22, -54), (18, -54), (24, -20), (16, 8), (20, 54), (-14, 54), (-20, 14), (-26, -20)]
    D.body(g, GRAY, here, outline, 0, 6, 1.2, 0.5, 1)
    D.ribs(g, GRAY, here @ Matrix.Rotation(math.pi, 4, 'Y'), -16, 16, -44, 44, 3, 5, 1, -0.1, 1.6)
    for y in (-32, 0, 34):
        lathe(g, GRAY, [(14, 5), (14, 9), (11.6, 9), (11.6, 5)], shifted(here, 0, y), 24)
        slab(g, 'copper', rect(-10, 10, y - 2, y + 2, 1, 2), 0.6, shifted(here, 0, 0, 6), (), 0.1)
    rot = here.to_3x3()
    D.plug(g, here @ V((0, 18, -1)), rot @ V((0, 0, -1)), rot @ V((0, 1, 0)), 24, 13, 15, WHITE, ways=6, tail=10)
    return D.has(g, 'molding')


def board_bulb(y, mat):
    return wedge((BOARD_X + 8, 936 + y, -2004), (1, 0, 0), (17, 22, 14), mat, socket=False)


def board_seal():
    """The foam ring between that board and the lamp."""
    g = Geo()
    here = facing((BOARD_X + 6.4, 936, -2004), 'left')
    outline = [V(p) for p in ((-22, -54), (18, -54), (24, -20), (16, 8), (20, 54), (-14, 54), (-20, 14), (-26, -20))]
    slab(g, 'foam', D.grown(outline, 0.5), 2, here, [D.grown(outline, -4)], 0.3)
    return g


def stud_seal():
    """A foam ring on a stud of the tail lamp, where that goes through the body."""
    g = Geo()
    for at in ((612, 1102, -1950), (612, 880, -2120)):
        here = facing(at, 'left')
        slab(g, 'foam', [V(p) for p in circle(0, 0, 9, 20)], 5, here, [[V(p) for p in circle(0, 0, 3.4, 14)]], 0.6)
    return g


def lamp_guide(at, long):
    """The pin that guides the tail lamp into its hole in the body, in a snap sleeve."""
    g = Geo()
    here = facing(at, 'rear')
    lathe(g, WHITE, [(0.05, -long / 2), (2.4, -long / 2), (4.6, -long / 2 + 5), (4.6, 0), (6.6, 0.4), (6.6, 2.4), (4, 3), (4, long / 2), (0.05, long / 2)], here, 18)
    for a in range(4):
        D.rib(g, WHITE, here @ Matrix.Rotation(math.pi / 2 * a, 4, 'Z'), (3.6, 0), (6, 0), 5, 1.2, -5)
    return D.has(g, 'clips')


def plate_socket():
    g = Geo()
    here = toward((167, 960, -2171), (0, -1, 0))
    lathe(g, GRAY, [(5, 4), (7, 4), (7, -4), (9, -4), (9, -6), (6, -7), (6, -12), (0.05, -12)], here, 20)
    rot = here.to_3x3()
    D.wires(g, [here @ V((0, 0, -11)), here @ V((3, 0, -17))], 2, 1.6)
    return D.has(g, 'clips', 'plug', 'wires')


# ---------------------------------------------------------------- What else was missing


def lever_bush(at, big):
    g = Geo()
    here = facing(at, 'up')
    lathe(g, WHITE, [(3, -6), (5, -6), (5, 0), (big, 0.4), (big, 3), (3, 3)], here, 18)
    for s in (-1, 1):
        box(slot := Geo(), WHITE, *sorted((s * 4.6, s * 6)), -1.4, 1.4, -6, -2, 0.3)
        g.put(slot, here)
    return D.has(g, 'machined', 'molding', 'bosses')


def lever_bulb():
    return E.bulb(Geo(), facing((62, 814, 656), 'up'), 5, 11, 5, 5)


def lever_bulb_cap():
    g = Geo()
    here = facing((62, 814, 656), 'up')
    lathe(g, 'plastic-orange', [(3.2, 1), (4, 1), (4, 11), (2.4, 13.4), (0.05, 13.8)], here, 16)
    return D.has(g, 'molding', 'clips', 'ribs')


# Meant: bulbs stand in their boards, seals lie on them, and a cap sits on its bulb.
MEANT = [('tail-bulb-', 'tail-bulb-'), ('headlamp-level-', 'headlamp-level-'), ('headlamp-foot', 'headlamp-foot'), ('shift-lamp-', 'shift-lamp-'), ('trunk-lamp', 'trunk-lamp'), ('plate-lamp-', 'plate-lamp-')]


def build():
    begin((0, 0, 0))
    root = 'small-lamps'
    node(root)
    with bay.in_car():
        part('foot-lamp-left', root, (419, 637, 861), lamp_box((419, 643, 861), 'down', 40, 22, 14, 1), out=[0, -0.05, 0])
        part('foot-lamp-right', root, (-421, 595, 861), lamp_box((-421, 601, 861), 'down', 40, 22, 14, 2), out=[0, -0.05, 0])
        part('glove-box-lamp', root, (-403, 859, 789), lamp_box((-403, 866, 789), 'down', 40, 22, 14, 3), out=[0, -0.05, 0])
        # In the tailgate's lining: nothing of the body is there, and as a part of it the opening tailgate would hit it.
        gate = hang('small-lamps', root, ['tailgate'])['tailgate']
        part('trunk-lamp', gate, (2, 1129, -2100), rear_lamp(), out=[0, 0.05, 0.05])
        part('trunk-lamp-bulb', gate, (2, 1131, -2100), festoon((2, 1131, -2100), (1, 0, 0)), out=[0, 0.08, 0.08])
        twice('map-lamp-bulb', root, (65, 1445, 300), wedge((65, 1441, 298), (0, 0.2, 1), (9.5, 15, 8), socket=False), out=[0, -0.06, 0])
        part('room-lamp-bulb', root, (2, 1546, -534), festoon((2, 1546, -534), (1, 0, 0), 31, 9), out=[0, -0.06, 0])
        twice('vanity-lamp-bulb', root, (338, 1462, 276), festoon((338, 1462, 276), (1, 0, 0), 29, 6), out=[0, -0.06, 0])
        twice('courtesy-lamp-bulb', root, (728, 412, 210), wedge((728, 412, 200), (0, 0, 1), (9.5, 17, 8), socket=False), out=[-0.06, 0, 0])
        twice('turn-signal-bulb', root, (542, 694, 2004), wedge((542, 694, 1996), (0, 0, 1), (18, 24, 14), 'plastic-orange'), out=[0, 0, -0.08])
        twice('headlamp-cord', root, (476, 730, 1950), headlamp_cord(), out=[0, 0, -0.08])
        twice('headlamp-cap', root, (702, 760, 1614), rear_cap(), out=[0, 0, -0.08])
        twice('headlamp-level-motor', root, (623, 700, 1785), leveling_motor(), out=[0, 0, -0.1])
        twice('headlamp-level-seal', root, (623, 700, 1789), ring_seal(), out=[0, 0, -0.05])
        twice('headlamp-foot', root, (476, 646, 2034), lamp_foot(), out=[0, -0.06, 0])
        twice('headlamp-foot-screw', root, (476, 667, 2034), foot_screw(), out=[0, 0.05, 0])
        for name, at, face, turn in (('inner', (598, 800, 1900), 'up', 90), ('upper', (641, 847, 1809), 'up', 90), ('rear', (713, 873, 1647), 'up', 90), ('lower', (563, 752, 1983), 'down', 0), ('outer', (701, 832, 1696), 'down', 90)):
            twice(f'headlamp-mount-{name}', root, at, mount(at, face, turn, 1), out=[0, 0.05 if face == 'up' else -0.05, 0])
        twice('front-fog-lamp-bulb', root, (527, 361, 2157), fog_bulb(), out=[0, 0, -0.08])
        twice('tail-bulb-board', root, (BOARD_X, 936, -2004), bulb_board(), out=[-0.1, 0, 0])
        twice('tail-bulb-seal', root, (BOARD_X + 7, 936, -2004), board_seal(), out=[-0.05, 0, 0])
        twice('tail-bulb-turn', root, (BOARD_X + 8, 970, -2004), board_bulb(34, 'plastic-orange'), out=[-0.06, 0, 0])
        part('tail-bulb-fog', root, (BOARD_X + 8, 904, -2004), board_bulb(-32, 'glass-clear'), out=[-0.06, 0, 0])
        part('tail-bulb-reverse', root, (-BOARD_X - 8, 904, -2004), Geo().put(board_bulb(-32, 'glass-clear'), FLIP), out=[0.06, 0, 0])
        twice('tail-lamp-stud-seal', root, (612, 1102, -1950), stud_seal(), out=[0.03, 0, 0])
        twice('tail-lamp-guide-upper', root, (617, 1177, -1890), lamp_guide((617, 1177, -1890), 22), out=[0, 0, -0.04])
        twice('tail-lamp-guide-lower', root, (618, 865, -2106), lamp_guide((618, 865, -2104), 20), out=[0, 0, -0.04])
        twice('plate-lamp-socket', gate, (167, 954, -2172), plate_socket(), out=[0, 0.04, 0])
        twice('plate-lamp-bulb', gate, (167, 946, -2172), wedge((167, 955, -2171), (0, -1, 0), (9, 12, 8), socket=False), out=[0, -0.04, 0])
        part('shift-lever-bush', root, (65, 895, 663), lever_bush((65, 895, 663), 7), out=[0, 0.04, 0])
        part('shift-lever-insert', root, (131, 883, 681), lever_bush((131, 883, 681), 6.4), out=[0, 0.04, 0])
        part('shift-lamp-bulb', root, (62, 814, 656), lever_bulb(), out=[0, 0.03, 0])
        part('shift-lamp-cap', root, (62, 820, 656), lever_bulb_cap(), out=[0, 0.05, 0])


if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'small-lamps.glb'))
