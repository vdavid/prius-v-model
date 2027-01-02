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
sys.path.insert(0, os.path.join(HERE, '../body'))
import bay  # noqa: E402
import details as D  # noqa: E402
import electrics as E  # noqa: E402
from bay import part, toward  # noqa: E402
from electrics import facing, shifted  # noqa: E402
from hangs import hang  # noqa: E402
import shape  # noqa: E402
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


TRUNK = (719, 1040, -1745)


def rear_lamp():
    """In the boot's left side wall, up beside the belt's reel (816177D has it there), with its lens flush."""
    return lamp_box(TRUNK, 'right', 84, 34, 20, 5)


# ---------------------------------------------------------------- In front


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


# ---------------------------------------------------------------- At the rear


# Over the plate everything goes along with the tailgate's skin.
PLATE = -2191 + shape.behind(145, 939, -2190.6)


def plate_socket():
    g = Geo()
    here = toward((150, 944, PLATE), (1, 0, 0))
    lathe(g, GRAY, [(0.05, 4), (5, 4), (5.4, -4), (7, -4), (7, -6), (5, -7), (5, -12), (0.05, -12)][::-1], here, 20)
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
MEANT = [('headlamp-foot', 'headlamp-foot'), ('shift-lamp-', 'shift-lamp-'), ('trunk-lamp', 'trunk-lamp'), ('plate-lamp-', 'plate-lamp-'), ('license-plate-lamps', 'plate-lamp-'), ('deck-trim-left', 'trunk-lamp')]


def build():
    begin((0, 0, 0))
    root = 'small-lamps'
    node(root)
    with bay.in_car():
        part('foot-lamp-left', root, (419, 637, 861), lamp_box((419, 643, 861), 'down', 40, 22, 14, 1), out=[0, -0.05, 0])
        part('foot-lamp-right', root, (-421, 595, 861), lamp_box((-421, 601, 861), 'down', 40, 22, 14, 2), out=[0, -0.05, 0])
        # Below the upper box, over the lower one's opening.
        part('glove-box-lamp', root, (-403, 881, 763), lamp_box((-403, 888, 763), 'down', 40, 22, 14, 3), out=[0, -0.05, 0])
        gate = hang('small-lamps', root, ['tailgate'])['tailgate']
        part('trunk-lamp', root, (709, 1040, -1745), rear_lamp(), out=[-0.05, 0, 0])
        part('trunk-lamp-bulb', root, (712, 1040, -1745), wedge((708, 1040, -1756), (0, 0, 1), (9.5, 15, 8), socket=False), out=[-0.08, 0, 0])
        twice('map-lamp-bulb', root, (65, 1445, 300), wedge((65, 1441, 298), (0, 0.2, 1), (9.5, 15, 8), socket=False), out=[0, -0.06, 0])
        part('room-lamp-bulb', root, (2, 1546, -534), festoon((2, 1546, -534), (1, 0, 0), 31, 9), out=[0, -0.06, 0])
        twice('vanity-lamp-bulb', root, (338, 1462, 276), festoon((338, 1462, 276), (1, 0, 0), 29, 6), out=[0, -0.06, 0])
        twice('courtesy-lamp-bulb', root, (728, 412, 210), wedge((728, 412, 200), (0, 0, 1), (9.5, 17, 8), socket=False), out=[-0.06, 0, 0])
        twice('headlamp-foot', root, (476, 646, 2034), lamp_foot(), out=[0, -0.06, 0])
        twice('headlamp-foot-screw', root, (476, 667, 2034), foot_screw(), out=[0, 0.05, 0])
        twice('plate-lamp-socket', gate, (146, 944, PLATE), plate_socket(), out=[-0.05, 0.02, 0])
        twice('plate-lamp-bulb', gate, (162, 944, PLATE), wedge((154, 944, PLATE), (1, 0, 0), (8, 14, 7), socket=False), out=[-0.03, 0.02, 0])
        part('shift-lever-bush', root, (65, 895, 663), lever_bush((65, 895, 663), 7), out=[0, 0.04, 0])
        part('shift-lever-insert', root, (131, 883, 681), lever_bush((131, 883, 681), 6.4), out=[0, 0.04, 0])
        part('shift-lamp-bulb', root, (62, 814, 656), lever_bulb(), out=[0, 0.03, 0])
        part('shift-lamp-cap', root, (62, 820, 656), lever_bulb_cap(), out=[0, 0.05, 0])


if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'small-lamps.glb'))
