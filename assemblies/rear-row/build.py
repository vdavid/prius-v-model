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
import details as more  # noqa: E402
import shape  # noqa: E402

T = ROWS['third']
HY, HZ = T['hinge']
EAR, KNEE, FOOT = T['ear'], T['knee'], T['foot']
X, HALF = T['x'] + 3, 232
UP = Back((HY, HZ), T['lean'])
# How far the back's rear lies behind its hinge, so that it ends at the load floor when it's flat.
BEHIND = T['top'] - HY
BASE = 456  # the body's floor under this row, and a bit
ARM = HALF - 42
MEANT = [('look-third-seat-left-arm', 'look-third-seat-left-cushion'), ('look-third-seat-right-arm', 'look-third-seat-right-cushion'), ('third-seat-left-headrest-support', 'look-third-seat-left-back'), ('third-seat-right-headrest-support', 'look-third-seat-right-back'), ('look-third-headrest', 'third-seat'), ('look-third-buckle', 'look-third-buckle'), ('look-third-belt', 'look-third-buckle'), ('third-belt-left-low', 'look-third-seat-left-cushion'), ('third-belt-right-low', 'look-third-seat-right-cushion'), ('look-third-seat-left-arm', 'third-seat-base'), ('look-third-seat-right-arm', 'third-seat-base'), ('look-third-headrest', 'look-third-seat'), ('third-belt', 'third-belt'), ('third-seat-base', 'third-seat-bolt'), ('look-third-seat-left-back', 'look-third-seat-left-lever'), ('look-third-seat-right-back', 'look-third-seat-right-lever')]


def link(geo, x, a, b, wide=11, thick=4, mat=STEEL):
    """A flat bar between two pins, given as (up, front)."""
    p, q = C(x, *a), C(x, *b)
    far = (q - p).length
    along = (q - p).normalized()
    outline = [Vector((wide * math.cos(t), wide * math.sin(t))) for t in np.linspace(math.pi / 2, 3 * math.pi / 2, 9)] + [Vector((far + wide * math.cos(t), wide * math.sin(t))) for t in np.linspace(-math.pi / 2, math.pi / 2, 9)]
    slab(geo, mat, outline, thick, frame(p, along, C(1, 0, 0).cross(along)))


def back(geo):
    on = Pad(geo, UP, [(-62, -18), (-20, 2), (150, 15), (330, 15), (430, 6), (465, -4)], [(-62, -BEHIND + 6), (0, -BEHIND + 4), (465, -BEHIND + 4)], [(-62, HALF - 26), (70, HALF - 24), (130, HALF + 2), (330, HALF + 2), (420, HALF - 6), (465, HALF - 26)],
             seams=[(-62, 0.5), (60, 0.46), (180, 0.42), (280, 0.46), (360, 0.58), (465, 0.68)], crosses=[(285, 36, 0.47)], bolster=[(-62, 2), (100, 7), (280, 9), (465, 0)], puff=3.5, x=X, round_=22, power=5)
    on.dress(-52, 458)
    slab(geo, CARPET, fillet([(-HALF + 24, -66), (HALF - 24, -66), (HALF - 24, 84), (HALF + 2, 100), (HALF + 2, 452), (-HALF - 2, 452), (-HALF - 2, 100), (-HALF + 24, 84)], [14, 14, 6, 6, 14, 14, 6, 6]), 4, frame(UP(X, 0, -BEHIND), C(-1, 0, 0), UP.way), bevel=1.5)
    # The strap that pulls it up again from the boot, near its outer edge.
    strip(geo, BELT, [(X + HALF - 62, *UP.at(up, out)) for up, out in ((250, -BEHIND - 2), (262, -BEHIND - 7), (320, -BEHIND - 9), (378, -BEHIND - 7), (390, -BEHIND - 2))], 24, 2, (1, 0, 0))
    block(geo, PLASTIC, (X + HALF - 52, *UP.at(452, -34)), (0, UP.c, -UP.s), (1, 0, 0), (66, 60, 30), 6)
    # The ears that the cushion hangs on.
    for hand in (-1, 1):
        link(geo, X + hand * (ARM + 22), (HY, HZ), EAR, 12)


def cushion(geo):
    seat = Flat((HY, HZ))
    on = Pad(geo, seat, [(46, -2), (150, -4), (300, 10), (430, 34), (512, 12)], [(46, -76), (250, -72), (400, -44), (512, -8)], [(46, HALF - 28), (120, HALF - 12), (380, HALF - 7), (460, HALF - 16), (512, HALF - 44)],
             seams=[(46, 0.46), (200, 0.46), (360, 0.52), (512, 0.62)], crosses=[(262, 26, 0.48)], bolster=[(46, 1), (250, 5), (430, 4), (512, 0)], puff=3.5, x=X, round_=28, power=4.6)
    on.dress(54, 498)
    for hand in (-1, 1):
        x = X + hand * (ARM + 15)
        link(geo, x, EAR, (EAR[0] - 78, EAR[1] + 30), 10, 3)
        link(geo, x, (EAR[0] - 78, EAR[1] + 30), KNEE, 10, 3)
    for y, z in ((EAR[0] - 78, EAR[1] + 30), KNEE):
        bar(geo, STEEL, [C(X - ARM - 15, y, z), C(X, y, z), C(X + ARM + 15, y, z)], 7)


def base(geo):
    """The frame on the floor that carries both seats."""
    for x in (-X - ARM, -X + ARM - 10, X - ARM + 10, X + ARM):
        loft(geo, STEEL, [[C(x + a, b, z) for a, b in ((-20, BASE), (-20, BASE + 14), (20, BASE + 14), (20, BASE), (18, BASE), (18, BASE + 12), (-18, BASE + 12), (-18, BASE))] for z in (HZ - 22, FOOT[1] + 46)])
    for z in (HZ + 20, FOOT[1] - 30):
        bar(geo, STEEL, [C(-X - ARM, BASE + 8, z), C(0, BASE + 8, z), C(X + ARM, BASE + 8, z)], 7)
    for side in (-1, 1):
        for hand in (-1, 1):
            # Up to the back's hinge, beside it, and to the arm's foot.
            x = side * X + hand * (HALF - 22 if side * hand > 0 else HALF - 14)
            slab(geo, STEEL, fillet([(HZ + 18, BASE + 8), (HZ + 46, BASE + 8), (HZ + 14, HY + 4), (HZ - 14, HY + 4)], [4, 4, 20, 20]), 4, frame(C(x, 0, 0), C(0, 0, 1), C(0, 1, 0)))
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
    m = upright(lever, (0, UP.c, -UP.s), (1, 0, 0))
    more.body(geo, PLASTIC, m, rect(-23, 23, -17, 17, 6, 5), -4, 4, 2.5, steps=4)
    for k in range(4):
        more.rib(geo, PLASTIC, m, (-16, -9 + 5 * k), (16, -9 + 5 * k), 0.8, 1.4, z=4)
    more.has(geo, 'molding', 'bosses')
    moving(f'{name}-lever', f'{name}-back', (X + HALF - 52, *UP.at(466, -46)), geo)
    geo = Geo()
    sleeves(geo, UP, (468, -24), X - 24, 52)
    node(f'{name}-headrest-support', f'{name}-back', UP(X - 24, 468, -24), geo)
    headrest('third-headrest-left', f'{name}-back', UP, (468, -24), X - 24, [(4, 74), (30, 78), (52, 62)], [(4, -26), (30, -28), (52, -14)], [(4, 118), (30, 122), (52, 112)], posts=52, long_=130, round_=18,
             flap=([(-84, 62), (-40, 74), (14, 76)], [(-84, 40), (-40, 50), (14, 50)], [(-84, 108), (-40, 118), (14, 120)]))
    # The cover around its outer hinge.
    geo = Geo()
    m = more.facing(C(X + HALF + 4, HY, HZ), C(1, 0, 0), C(0, 0, 1))
    up = 1 if (m.to_3x3() @ Vector((0, 1, 0))).z > 0 else -1
    # It ends above the fuel filler's pipe, which passes below it.
    outline = [(-52, -42), (-58, 20), (-40, 58), (0, 72), (40, 58), (54, 10), (58, -42)]
    more.body(geo, PLASTIC, m, fillet([Vector((a, b * up)) for a, b in (outline if up < 0 else outline[::-1])], [8, 30, 30, 40, 30, 30, 8], 6), 0, 10, 5, draft=3, steps=4)
    lathe(geo, PLASTIC, [(20, 9), (20, 11.5), (17, 13), (0.1, 13)], m, 28)
    more.has(geo, 'clips', 'ribs')
    node(f'{name}-hinge-cover', f'{name}-group', C(X + HALF + 6, HY, HZ), geo)
    buckle('third-buckle-left', 'rear-row', (9.3, HY - 92, HZ + 120), (9.3, HY + 66, HZ + 104), turn=True)


def wall(y, z, deep):
    return float(shape.ring(shape.at(z, y)[None], -deep)[0][0][0])


def belts():
    high, z = 1300, -1660
    inner = wall(high, z, 92)
    low = (HALF + X + 7, 560, HZ + 190)
    over = (inner, high, z)
    geo = Geo()
    guide(geo, over, (-1, 0, 0))
    node('third-belt-left-guide', 'rear-row', C(*over), geo)
    at = (inner + 30, 1010, z + 70)
    reel('third-belt-left-reel', 'rear-row', at, (0, 1, 0), (0, 0, 1))
    geo = Geo()
    strip(geo, BELT, [(at[0] - 21, 1010, at[2]), (at[0] - 20, 1056, at[2]), (inner + 18, 1180, z + 34), (inner + 3, high - 5, z - 1), over])
    node('third-belt-left', 'rear-row', C(inner, 1150, z), geo)
    # It hangs beside the seat, held to the trim by its clip.
    stow = (HALF + X + 6, 945, HZ + 128)
    geo = Geo()
    m = more.facing(C(stow[0] - 3, 985, HZ + 118), C(-1, 0, 0), C(0, 0, 1))
    more.body(geo, 'plastic-black', m, rect(-30, 30, -9, 9, 4, 4), -9, -4, 1.5)
    more.body(geo, 'plastic-black', m, rect(-30, -26, -9, 9, 1, 2), -6, 8, 1)
    more.body(geo, 'plastic-black', m, rect(-30, 8, -9, 9, 3, 3), 6, 9, 1)
    more.has(geo, 'clips', 'ribs')
    node('third-belt-left-hanger', 'rear-row', C(stow[0], 985, HZ + 118), geo)
    foot, top = Vector((9.3, HY - 92, HZ + 120)), Vector((9.3, HY + 66, HZ + 104))
    worn('third-belt-left', 'rear-row', over, stow, (top, top - foot), low, bow=84, chest=22, twist=(50, 85), hump=(0, 40, 130))


def build():
    begin((0, 0, 0))
    node('rear-row')
    geo = Geo()
    base(geo)
    node('third-seat-base', 'rear-row', C(0, BASE, HZ), geo)
    bolts('third-seat-bolt', 'rear-row', [(side * (X + hand * ARM), BASE + 16, z) for side in (1, -1) for hand in (1,) for z in (FOOT[1] + 34, HZ + 4)] + [(0 + side * (X - ARM + 10), BASE + 16, FOOT[1] + 34) for side in (1, -1)])
    seat()
    belts()
    mirrored('rear-row-mirror', bpy.data.objects['third-seat-left-group'], ('left', 'right'), 'rear-row')
    pulled = [f'third-belt-left-{one}' for one in ('shoulder', 'low', 'end', 'hanger')] + ['mount-third-belt-left-pull', 'mount-third-belt-left-chest']
    for one in ('third-buckle-left', 'third-belt-left-guide', 'third-belt-left-reel', 'third-belt-left', *pulled):
        mirrored(f'mirror-{one}', bpy.data.objects[one], ('left', 'right'), 'rear-row')


CYCLES = {'both backs fold, buckles stowed': [{'third-seat-left-fold': by, 'third-seat-right-fold': by, 'third-buckle-left-stow': 90, 'third-buckle-right-stow': 90} for by in np.linspace(-T['recline'], T['fold'], 16).tolist()]}

if __name__ == '__main__':
    build()
    write_motion(FOLDER)
    finish(os.path.join(FOLDER, 'rear-row.glb'))
