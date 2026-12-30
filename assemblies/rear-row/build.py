"""
Builds the two seats of the third row, with belts and buckles, with Blender. Their backs fold level with the load floor, and the cushions
sink out of the way on four bars (linkage.mjs). Run by blender/make.sh. Sources: docs/measurements/seats.md. Places are [left, up, front] in the car's mm.
"""
import math
import os
import sys

sys.dont_write_bytecode = True
FOLDER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(FOLDER, '../body'))
sys.path.insert(0, os.path.join(FOLDER, '../../blender'))
from kit import *  # noqa: E402, F403
from seats import *  # noqa: E402, F403
import shape  # noqa: E402

T = ROWS['third']
HY, HZ = T['hinge']
EAR, KNEE, FOOT = T['ear'], T['knee'], T['foot']
X, HALF = T['x'] + 3, 232
UP = Back((HY, HZ), T['lean'])
# How far the back's rear lies behind its hinge, so that it ends at the load floor when it's flat.
BEHIND = T['top'] - HY
BASE = 449  # the body's floor under this row, and a bit
ARM = HALF - 42
MEANT = [('look-third-headrest', 'look-third-seat'), ('third-belt', 'third-belt'), ('third-seat-base', 'third-seat-bolt'), ('look-third-seat-left-back', 'look-third-seat-left-lever'), ('look-third-seat-right-back', 'look-third-seat-right-lever')]


def link(geo, x, a, b, wide=11, thick=4, mat=STEEL):
    """A flat bar between two pins, given as (up, front)."""
    p, q = C(x, *a), C(x, *b)
    far = (q - p).length
    along = (q - p).normalized()
    outline = [Vector((wide * math.cos(t), wide * math.sin(t))) for t in np.linspace(math.pi / 2, 3 * math.pi / 2, 9)] + [Vector((far + wide * math.cos(t), wide * math.sin(t))) for t in np.linspace(-math.pi / 2, math.pi / 2, 9)]
    slab(geo, mat, outline, thick, frame(p, along, C(1, 0, 0).cross(along)))


def back(geo):
    on = pad(geo, SKIN, UP, [(-62, -14), (-20, 8), (150, 20), (330, 20), (465, 2)], [(-62, -BEHIND + 6), (0, -BEHIND + 4), (465, -BEHIND + 4)], [(-62, HALF - 26), (70, HALF - 24), (130, HALF + 2), (330, HALF + 2), (465, HALF - 10)], X, wing=5, round_=22)
    seams(geo, on, 10, 420, 0.56, smile=300)
    slab(geo, CARPET, fillet([(-HALF + 24, -66), (HALF - 24, -66), (HALF - 24, 84), (HALF + 2, 100), (HALF + 2, 452), (-HALF - 2, 452), (-HALF - 2, 100), (-HALF + 24, 84)], [14, 14, 6, 6, 14, 14, 6, 6]), 4, frame(UP(X, 0, -BEHIND), C(-1, 0, 0), UP.way), bevel=1.5)
    # The strap that pulls it up again from the boot, near its outer edge.
    strip(geo, BELT, [(X + HALF - 62, *UP.at(up, out)) for up, out in ((250, -BEHIND - 2), (262, -BEHIND - 7), (320, -BEHIND - 9), (378, -BEHIND - 7), (390, -BEHIND - 2))], 24, 2, (1, 0, 0))
    block(geo, PLASTIC, (X + HALF - 52, *UP.at(452, -34)), (0, UP.c, -UP.s), (1, 0, 0), (66, 60, 30), 6)
    # The ears that the cushion hangs on.
    for hand in (-1, 1):
        link(geo, X + hand * (ARM + 22), (HY, HZ), EAR, 12)


def cushion(geo):
    seat = Flat((HY, HZ))
    on = pad(geo, SKIN, seat, [(46, 2), (150, 0), (300, 14), (430, 38), (512, 18)], [(46, -76), (250, -72), (400, -44), (512, -8)], [(46, HALF - 28), (120, HALF - 12), (380, HALF - 7), (512, HALF - 12)], X, wing=5, round_=28)
    seams(geo, on, 54, 480, 0.56, smile=300)
    for hand in (-1, 1):
        x = X + hand * (ARM + 15)
        link(geo, x, EAR, (EAR[0] - 78, EAR[1] + 30), 10, 3)
        link(geo, x, (EAR[0] - 78, EAR[1] + 30), KNEE, 10, 3)
    for y, z in ((EAR[0] - 78, EAR[1] + 30), KNEE):
        bar(geo, STEEL, [C(X - ARM - 15, y, z), C(X, y, z), C(X + ARM + 15, y, z)], 7)


def base(geo):
    """The frame on the floor that carries both seats."""
    for x in (-X - ARM, -X + ARM - 10, X - ARM + 10, X + ARM):
        loft(geo, STEEL, [[C(x + a, b, z) for a, b in ((-20, 0 + BASE), (20, BASE), (20, BASE + 14), (-20, BASE + 14))] for z in (HZ - 60, FOOT[1] + 46)])
    for z in (HZ + 20, FOOT[1] - 30):
        bar(geo, STEEL, [C(-X - ARM, BASE + 8, z), C(0, BASE + 8, z), C(X + ARM, BASE + 8, z)], 7)
    for side in (-1, 1):
        for hand in (-1, 1):
            # Up to the back's hinge, beside it, and to the arm's foot.
            x = side * X + hand * (HALF - 6 if side * hand > 0 else HALF - 14)
            slab(geo, STEEL, fillet([(HZ - 40, BASE + 8), (HZ + 46, BASE + 8), (HZ + 24, HY + 16), (HZ - 20, HY + 16)], [4, 4, 20, 20]), 4, frame(C(x, 0, 0), C(0, 0, 1), C(0, 1, 0)))
            x = side * X + hand * (ARM - 6)
            slab(geo, STEEL, fillet([(FOOT[1] - 26, BASE + 8), (FOOT[1] + 26, BASE + 8), (FOOT[1] + 13, FOOT[0] + 12), (FOOT[1] - 13, FOOT[0] + 12)], [3, 3, 11, 11]), 4, frame(C(x, 0, 0), C(0, 0, 1), C(0, 1, 0)))


def seat():
    name = 'third-seat-left'
    node(f'{name}-group', 'rear-row', C(0, 0, 0))
    geo = Geo()
    back(geo)
    moving(f'{name}-back', f'{name}-group', (X, HY, HZ), geo)
    geo = Geo()
    cushion(geo)
    moving(f'{name}-cushion', f'{name}-back', (X, *EAR), geo)
    geo = Geo()
    for hand in (-1, 1):
        link(geo, X + hand * (ARM + 7), FOOT, KNEE)
    bar(geo, STEEL, [C(X - ARM - 7, *FOOT), C(X, *FOOT), C(X + ARM + 7, *FOOT)], 6)
    moving(f'{name}-arm', f'{name}-group', (X, *FOOT), geo)
    geo = Geo()
    lever = (X + HALF - 52, *UP.at(470, -30))
    block(geo, PLASTIC, lever, (0, UP.c, -UP.s), (1, 0, 0), (46, 34, 7), 2.5)
    moving(f'{name}-lever', f'{name}-back', (X + HALF - 52, *UP.at(466, -46)), geo)
    headrest('third-headrest-left', f'{name}-back', UP, (468, -24), X - 24, [(4, 74), (30, 78), (52, 62)], [(4, -26), (30, -28), (52, -14)], [(4, 118), (30, 122), (52, 112)], posts=52, long_=130, round_=18,
             flap=([(-84, 62), (-40, 74), (14, 76)], [(-84, 40), (-40, 50), (14, 50)], [(-84, 108), (-40, 118), (14, 120)]))
    # The cover around its outer hinge.
    geo = Geo()
    slab(geo, PLASTIC, fillet([(-52, -150), (-58, 20), (-40, 58), (0, 72), (40, 58), (54, 10), (60, -150)], [8, 30, 30, 40, 30, 30, 8]), 10, frame(C(X + HALF + 9, HY, HZ), C(0, 0, 1), C(0, 1, 0)), bevel=3)
    node(f'{name}-hinge-cover', f'{name}-group', C(X + HALF + 6, HY, HZ), geo)
    buckle('third-buckle-left', 'rear-row', (9.3, HY - 92, HZ + 120), (9.3, HY + 66, HZ + 104), turn=True)


def wall(y, z, deep):
    return float(shape.ring(shape.at(z, y)[None], -deep)[0][0][0])


def belts():
    high, z = 1300, -1660
    inner = wall(high, z, 92)
    low = (HALF + X + 7, 560, HZ + 190)
    geo = Geo()
    block(geo, 'plastic-black', (inner, high, z), (0, 1, 0), (0, 0, 1), (72, 18, 44), 6)
    node('third-belt-left-guide', 'rear-row', C(inner, high, z), geo)
    geo = Geo()
    reel = (inner + 30, 1010, z + 70)
    block(geo, 'plastic-black', reel, (0, 1, 0), (0, 0, 1), (62, 46, 84), 6)
    node('third-belt-left-reel', 'rear-row', C(*reel), geo)
    geo = Geo()
    strip(geo, BELT, [(reel[0] - 6, 1052, reel[2]), (inner + 18, 1180, z + 34), (inner, high - 6, z)])
    # Held against the trim by its hanger, then down over the wheel arch to the floor.
    strip(geo, BELT, [(inner - 14, high - 8, z + 4), (inner - 26, 1160, z + 36), (600, 1035, HZ + 90), (518, 952, HZ + 130), (low[0], 890, HZ + 150), (low[0], 740, HZ + 176), low])
    tongue(geo, (600, 1035, HZ + 90), (0.45, 0.85, -0.25))
    block(geo, 'steel-bare', (low[0], low[1] - 8, low[2]), (0, 1, 0), (0, 0, 1), (32, 4, 34), 1)
    node('third-belt-left', 'rear-row', C(inner, 1000, z), geo)


def build():
    begin((0, 0, 0))
    node('rear-row')
    geo = Geo()
    base(geo)
    node('third-seat-base', 'rear-row', C(0, BASE, HZ), geo)
    bolts('third-seat-bolt', 'rear-row', [(side * (X + hand * ARM), BASE + 16, z) for side in (1, -1) for hand in (1,) for z in (FOOT[1] + 34, HZ - 48)] + [(0 + side * (X - ARM + 10), BASE + 16, FOOT[1] + 34) for side in (1, -1)])
    seat()
    belts()
    mirrored('rear-row-mirror', bpy.data.objects['third-seat-left-group'], ('left', 'right'), 'rear-row')
    for one in ('third-buckle-left', 'third-belt-left-guide', 'third-belt-left-reel', 'third-belt-left'):
        mirrored(f'mirror-{one}', bpy.data.objects[one], ('left', 'right'), 'rear-row')


CYCLES = {'both backs fold, buckles stowed': [{'third-seat-left-fold': by, 'third-seat-right-fold': by, 'third-buckle-left-stow': 90, 'third-buckle-right-stow': 90} for by in np.linspace(-T['recline'], T['fold'], 16).tolist()]}

if __name__ == '__main__':
    build()
    finish(os.path.join(FOLDER, 'rear-row.glb'))
