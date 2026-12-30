"""
Builds the three seats of the second row, with rails, belts, and buckles, with Blender. They slide, recline, and fold flat. Run by
blender/make.sh. Sources: docs/measurements/seats.md. Places are [left, up, front] in the car's mm.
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

M, G = ROWS['middle'], ROWS['floor']
HY, HZ = M['hinge']
FRONT_FLOOR, REAR_FLOOR = G['carpet'], G['rear_carpet']
LOW = Back((HY, HZ), M['lean'])
FY, FZ = LOW.at(M['fold_at'], 0)
UP = Back((FY, FZ), M['lean'])
# How far the back's rear lies behind the fold's pin: so that it ends at `top` when it's flat.
BEHIND = M['top'] - FY
MEANT = [('look-middle-headrest', 'look-middle-seat'), ('middle-belt', 'middle-belt'), ('look-middle-seat', 'middle-buckle'), ('look-middle-seat', 'middle-seat'), ('look-middle-seat-left-back', 'look-middle-seat-left-lever'), ('look-middle-seat-right-back', 'look-middle-seat-right-lever'), ('look-middle-seat-center-back', 'look-middle-seat-center-lever')]


def cushion(geo, x, half):
    seat = Flat((HY, HZ))
    on = pad(geo, SKIN, seat, [(48, -10), (150, -2), (300, 8), (400, 20), (458, 2)], [(48, -88), (250, -84), (380, -70), (458, -28)], [(48, half - 8), (200, half), (380, half), (458, half - 12)], x, wing=6)
    seams(geo, on, 56, 430, 0.56, smile=250)


def frame_(geo, x, half):
    """What slides: both upper rails, the plates that carry the cushion, and the bars between them."""
    for hand in (-1, 1):
        at = x + hand * (half - 114)
        box(geo, STEEL, -HZ - 420, -HZ + 40, -(at + 10), -(at - 10), REAR_FLOOR + 19, REAR_FLOOR + 41, 2)
        slab(geo, STEEL, [(-30, -110), (430, -110), (400, -88), (60, -90), (0, -72), (-32, -80)], 3, frame(C(at + hand * 12, HY, HZ), C(0, 0, 1), C(0, 1, 0)))
        plate = x + hand * (half - 6)
        slab(geo, STEEL, fillet([(-34, -100), (46, -100), (40, 10), (22, 30), (-22, 30), (-38, 0)], 12), 4, frame(C(plate, HY, HZ), C(0, 0, 1), C(0, 1, 0)))
        bar(geo, STEEL, [C(at, HY - 100, HZ + 5), C((at + plate) / 2, HY - 98, HZ + 5), C(plate, HY - 98, HZ + 5)], 7)
    for z in (20, 390):
        bar(geo, STEEL, [C(x - half + 60, HY - 74, HZ + z), C(x, HY - 74, HZ + z), C(x + half - 60, HY - 74, HZ + z)], 9)


def rails(geo, x, half):
    for hand in (-1, 1):
        at = x + hand * (half - 114)
        rail = [(-21, 0), (21, 0), (21, 30), (13, 30), (13, 4), (-13, 4), (-13, 30), (-21, 30)]
        loft(geo, 'steel-galvanized', [[C(at + a, REAR_FLOOR + 12 + b, z) for a, b in rail] for z in (HZ + 625, HZ - 95)])
        # The front foot steps down to the lower floor, the rear one lies on the upper.
        z = HZ + 625
        rows = [(z - 34, REAR_FLOOR + 12), (z + 4, REAR_FLOOR + 6), (z + 26, FRONT_FLOOR + 50), (z + 34, FRONT_FLOOR + 14), (z + 48, FRONT_FLOOR + 4), (z + 72, FRONT_FLOOR + 4)]
        strip(geo, STEEL, [(at, b, a) for a, b in rows], 40, 5, (1, 0, 0))
        slab(geo, STEEL, rect(-20, 20, -40, 20, 10), 4, frame(C(at, REAR_FLOOR + 4, HZ - 90), C(1, 0, 0), C(0, 0, 1)))


def covers(geo, x, half, outer):
    """Plastic along both sides. The outer one stands up around the hinges and holds the lever and the button."""
    high = fillet([(-78, -98), (-84, 20), (-78, 108), (-48, 140), (-6, 138), (22, 96), (40, 30), (110, -34), (430, -34), (446, -60), (420, -104)], [16, 40, 30, 22, 22, 40, 40, 50, 12, 14, 24])
    low = fillet([(-66, -98), (-72, 20), (-62, 90), (-34, 112), (0, 108), (18, 70), (30, 10), (80, -50), (360, -52), (370, -98)], [16, 40, 26, 18, 18, 30, 30, 40, 10, 10])
    for hand in (-1, 1):
        tall = outer and hand > 0
        slab(geo, PLASTIC, high if tall else low, 16 if tall else 7, frame(C(x + hand * (half + (9 if tall else 4)), HY, HZ), C(0, 0, 1), C(0, 1, 0)), bevel=4 if tall else 2)


def back(geo, x, half, plate):
    on = pad(geo, SKIN, UP, [(-60, -6), (-10, 32), (150, 38), (330, 32), (480, 14)], [(-60, -BEHIND + 14), (0, -BEHIND), (380, -BEHIND), (480, -BEHIND + 14)], [(-60, half - 24), (40, half - 14), (300, half - 10), (420, half - 24), (480, half - 42)], x, wing=9)
    seams(geo, on, -30, 440, 0.56, smile=330)
    slab(geo, SKIN, rect(-half + 52, half - 52, 30, 400, 26), 6, frame(UP(x, 0, -BEHIND + 1), C(-1, 0, 0), UP.way), bevel=2.5)
    block(geo, PLASTIC, tuple((lambda y, z: (plate, y, z))(*UP.at(470, -22))), (0, UP.c, -UP.s), (1, 0, 0), (74, 66, 30), 6)


def lever(geo, plate):
    y, z = UP.at(488, -14)
    block(geo, PLASTIC, (plate, y, z), (0, UP.c, -UP.s), (1, 0, 0), (52, 36, 7), 2.5)


def seat(name, x, half, outer):
    """`outer`: the side that the levers are on. The seat between has its shoulder lever on the car's left."""
    node(f'{name}-group', 'middle-row', C(0, 0, 0))
    geo = Geo()
    rails(geo, x, half)
    node(f'{name}-rails', f'{name}-group', C(x, REAR_FLOOR, HZ), geo)
    spots = [(x + hand * (half - 114), y, HZ + z) for hand in (-1, 1) for y, z in ((FRONT_FLOOR + 6.6, 684), (REAR_FLOOR + 6.1, -112))]
    for k, spot in enumerate(spots, 1):
        bolts(f'{name}-bolt-{k}', f'{name}-group', [spot])
    geo = Geo()
    cushion(geo, x, half)
    frame_(geo, x, half)
    covers(geo, x, half, outer)
    moving(name, f'{name}-group', (x, REAR_FLOOR + 30, HZ), geo)
    above = name
    if outer:
        geo = Geo()
        for hand in (-1, 1):
            at = x + hand * (half - 13)
            slab(geo, STEEL, [Vector((26 * math.cos(t), 26 * math.sin(t))) for t in np.linspace(math.pi, 2 * math.pi, 12)] + [Vector((20, 78)), Vector((14, 92)), Vector((-14, 92)), Vector((-20, 78))], 4, frame(LOW(at, 0, 0), C(0, LOW.s, LOW.c), LOW.way))
        bar(geo, STEEL, [LOW(x - half + 15, 0, 0), LOW(x, 0, 0), LOW(x + half - 15, 0, 0)], 7)
        moving(f'{name}-tilt', name, (x, HY, HZ), geo)
        above = f'{name}-tilt'
    plate = x + (half - 78 if outer else half - 62)
    geo = Geo()
    back(geo, x, half, plate)
    for hand in (-1, 1):
        at = x + hand * (half - 19)
        slab(geo, STEEL, rect(-14, 14, -14, 130, 13), 4, frame(UP(at, 0, 0), C(0, UP.s, UP.c), UP.way))
    moving(f'{name}-back', above, (x, FY, FZ), geo)
    geo = Geo()
    lever(geo, plate)
    y, z = UP.at(484, -34)
    moving(f'{name}-lever', f'{name}-back', (plate, y, z), geo)
    headrest(name.replace('seat', 'headrest'), f'{name}-back', UP, (482, -18), x, [(6, 44), (60, 60), (108, 54), (138, 34)], [(6, -28), (70, -42), (138, -18)], [(6, 104), (60, 124), (110, 116), (138, 92)], posts=58, long_=130)
    if outer:
        geo = Geo()
        slab(geo, PLASTIC, fillet([(-14, -20), (92, 2), (100, 16), (80, 22), (-10, 22)], 9), 14, frame(C(x + half + 24, HY - 30, HZ + 90), C(0, 0, 1), C(0, 1, 0)), bevel=3)
        moving(f'{name}-side-lever', name, (x + half + 24, HY - 26, HZ + 90), geo)
        geo = Geo()
        block(geo, 'plastic-black', (x + half + 14, HY + 92, HZ - 28), LOWWAY, (0, LOW.s, LOW.c), (24, 16, 40), 4)
        moving(f'{name}-fold-button', name, (x + half + 14, HY + 92, HZ - 28), geo)
    geo = Geo()
    y = REAR_FLOOR + 27
    r = half - 149
    bar(geo, STEEL, [C(x - r, y, HZ + 270), C(x - r, y, HZ + 400), C(x - r + 30, y - 6, HZ + 484), C(x + r - 30, y - 6, HZ + 484), C(x + r, y, HZ + 400), C(x + r, y, HZ + 270)], 5.5)
    moving(f'{name}-slide-bar', name, (x, y, HZ + 270), geo)


LOWWAY = (0, LOW.c, -LOW.s)


def wall(y, z, deep):
    return float(shape.ring(shape.at(z, y)[None], -deep)[0][0][0])


def belts():
    z, high, low = -1112, 1270, 560
    inner = lambda y, more=0: wall(y, z, 124 + more)
    geo = Geo()
    block(geo, 'plastic-black', (inner(high, 6), high, z), (0, 1, 0), (0, 0, 1), (70, 16, 44), 6)
    node('middle-belt-left-guide', 'middle-row', C(inner(high, 6), high, z), geo)
    geo = Geo()
    block(geo, 'plastic-black', (inner(1010, -46), 1010, z - 52), (0, 1, 0), (0, 0, 1), (60, 46, 80), 6)
    node('middle-belt-left-reel', 'middle-row', C(inner(1010, -46), 1010, z - 52), geo)
    geo = Geo()
    strip(geo, BELT, [(inner(1052, -46), 1052, z - 52), (inner(1160, -24), 1160, z - 30), (inner(high - 6, 0), high - 6, z - 4)])
    strip(geo, BELT, [(inner(y, 16), y, z + (high - y) * 0.05) for y in (high - 8, 1080, 860, 680, low + 6)])
    tongue(geo, (inner(900, 16), 900, z + 18), (0, 1, 0))
    block(geo, 'steel-bare', (inner(low, 16), low, z + 36), (0, 1, 0), (0, 0, 1), (34, 4, 34), 1)
    node('middle-belt-left', 'middle-row', C(inner(900), 900, z), geo)
    for one in ('middle-belt-left-guide', 'middle-belt-left-reel', 'middle-belt-left'):
        mirrored(f'mirror-{one}', bpy.data.objects[one], ('left', 'right'), 'middle-row')
    # The middle belt comes out of the roof, and its lower tongue unhooks from the seat. Drawn stowed in its pocket.
    z = -1180
    under = lambda x: float(shape.roof(np.array([[abs(x), z]]))[0][0][1]) - 52
    geo = Geo()
    block(geo, 'plastic-black', (-430, under(430) - 2, z), (1, 0, 0), (0, 0, 1), (62, 44, 88), 6)
    node('middle-belt-roof-reel', 'middle-row', C(-430, under(430), z), geo)
    geo = Geo()
    strip(geo, BELT, [(x, under(x), z) for x in (-388, -300, -210, -130)])
    block(geo, 'plastic-black', (-122, under(122), z), (1, 0, 0), (0, 0, 1), (58, 12, 30), 4)
    block(geo, 'steel-bare', (-92, under(92), z), (1, 0, 0), (0, 0, 1), (26, 2.4, 34), 0.8)
    node('middle-belt-center', 'middle-row', C(-250, under(250), z), geo)


def build():
    begin((0, 0, 0))
    node('middle-row')
    outer, center = M['x']
    size([445, 410], 'measured', 'widths of the seats, off the rescue sheet')
    seat('middle-seat-left', outer, 214, True)
    buckle('middle-buckle-left', 'middle-seat-left', (outer - 223, HY - 70, HZ + 20), (outer - 223, HY + 60, HZ + 64))
    mirrored('middle-row-mirror', bpy.data.objects['middle-seat-left-group'], ('left', 'right'), 'middle-row')
    seat('middle-seat-center', center, 196, False)
    buckle('middle-buckle-center', 'middle-seat-center', (-205, HY - 70, HZ + 126), (-205, HY + 55, HZ + 168))
    buckle('middle-buckle-center-hook', 'middle-seat-center', (205, HY - 70, HZ + 126), (205, HY + 55, HZ + 168))
    belts()


_folds = {f'middle-seat-{s}-{j}': by for s in ('left', 'right') for j, by in (('tilt', M['tilt']), ('fold', M['fold']))}
CYCLES = {
    'outer seats: tip forward, then fold': [{f'middle-seat-{s}-tilt': M['tilt'] * min(1, k / 4), f'middle-seat-{s}-fold': M['fold'] * max(0, (k - 4) / 7)} for k in range(12) for s in ('left',)],
    'middle seat folds': [{'middle-seat-center-fold': 110 * k / 11} for k in range(12)],
}

if __name__ == '__main__':
    build()
    finish(os.path.join(FOLDER, 'middle-row.glb'))
