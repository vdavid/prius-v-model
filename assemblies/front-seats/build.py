"""
Builds both front seats with rails, height arms, belts, and buckles, with Blender. Run by blender/make.sh. Shapes: the rescue sheet's side
and top view, Toyota UK's photos, and the catalog's drawings (docs/measurements/seats.md). Places are [left, up, front] in the car's mm.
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

F = ROWS['front']
X, (HY, HZ), LEAN = F['x'], F['hinge'], F['lean']
RAIL = 205  # how far each rail is from the seat's middle
# Upholstery touches what holds it, and posts stand in their guides.
MEANT = [('look-front-headrest', 'look-front-seat'), ('front-buckle', 'look-front-seat'), ('front-belt', 'front-belt'), ('look-front-seat', 'look-front-seat-left-arm'), ('look-front-seat', 'look-front-seat-right-arm')]


def wall(y, z, deep):
    """A place inside the car's side, `deep` below the paint."""
    return float(shape.ring(shape.at(z, y)[None], -deep)[0][0][0])


def cushion(geo):
    seat = Flat((HY, HZ))
    size(520, 'measured', 'front seat width, off the rescue sheet')
    on = pad(geo, SKIN, seat, [(62, -14), (150, -4), (260, 14), (380, 50), (460, 84), (510, 58)], [(62, -92), (180, -96), (330, -82), (440, -46), (510, 0)], [(62, 226), (200, 252), (400, 258), (510, 240)], X, wing=16)
    seams(geo, on, 70, 470, 0.58, smile=300)
    # The pan that carries it, on both sides down to the arms.
    for hand in (-1, 1):
        x = X + hand * (RAIL + 24)
        slab(geo, STEEL, [(-90, -95), (-70, -20), (40, -88), (330, -88), (400, -60), (420, -100), (330, -134), (-60, -134)], 3, frame(C(x, HY, HZ), C(0, 0, 1), C(0, 1, 0)))
    for z in (-15, 300):
        bar(geo, STEEL, [C(X - RAIL - 14, HY - 118, HZ + z), C(X, HY - 118, HZ + z), C(X + RAIL + 14, HY - 118, HZ + z)])


def shield(geo):
    """The plastic cover on the seat's outer side, around the hinge."""
    outline = fillet([(-105, -40), (-100, 40), (-60, 88), (-5, 85), (30, 20), (120, -20), (300, -28), (420, 0), (462, -20), (440, -78), (330, -112), (-40, -122), (-90, -100)], [18, 30, 30, 26, 40, 60, 60, 18, 18, 30, 40, 30, 20])
    slab(geo, PLASTIC, outline, 15, frame(C(X + 262, HY, HZ), C(0, 0, 1), C(0, 1, 0)), bevel=4)


def back(geo):
    place = Back((HY, HZ), LEAN)
    on = pad(geo, SKIN, place, [(-36, 4), (60, 48), (170, 60), (330, 46), (480, 40), (605, 8)], [(-36, -46), (100, -62), (300, -78), (480, -62), (605, -26)], [(-36, 218), (80, 244), (300, 258), (450, 246), (540, 214), (605, 170)], X, wing=26)
    seams(geo, on, 0, 540, 0.56, smile=400)
    # The pocket on its rear.
    pocket = frame(place(X, 190, -76), C(-1, 0, 0), place.way)
    slab(geo, SKIN, rect(-165, 165, -110, 90, 24), 7, pocket, bevel=3)
    # The hinges.
    for hand in (-1, 1):
        lathe(geo, STEEL, [(38, 0), (38, 9), (30, 12)], frame(C(X + hand * 247, HY, HZ), C(0, 1, 0), C(0, 0, hand * 1)) if hand > 0 else frame(C(X - 247, HY, HZ), C(0, 0, 1), C(0, 1, 0)), 24)


def seat(side='left'):
    name = f'front-seat-{side}'
    node('front-seats')
    node(f'{name}-group', 'front-seats', C(0, 0, 0))
    # What's bolted to the floor.
    geo = Geo()
    for hand in (-1, 1):
        x = X + hand * RAIL
        rail = [(-24, 352), (24, 352), (24, 378), (15, 378), (15, 356), (-15, 356), (-15, 378), (-24, 378)]
        loft(geo, 'steel-galvanized', [[C(x + a, b, z) for a, b in rail] for z in (440, -235)])
        for z, way in ((455, 1), (-250, -1)):
            slab(geo, STEEL, rect(-22, 22, -26, 34, 12), 5, frame(C(x, 334 if way > 0 else 336, z), C(1, 0, 0), C(0, 0, way)), holes=[circle(0, 14, 6)])
            slab(geo, STEEL, rect(-20, 20, 0, 24), 4, frame(C(x, 334, z - way * 24), C(1, 0, 0), C(0, 1, 0)))
    node(f'{name}-rails', f'{name}-group', C(X, 352, 0), geo)
    for k, (z, way) in enumerate(((455, 1), (-250, -1)), 1):
        for j, hand in enumerate((-1, 1)):
            bolts(f'{name}-bolt-{2 * k - 1 + j}', f'{name}-group', [(X + hand * RAIL, 341.5, z + way * 14)])
    # The slide.
    geo = Geo()
    for hand in (-1, 1):
        x = X + hand * RAIL
        box(geo, STEEL, -400, 210, -(x + 11), -(x - 11), 360, 398, 2)
    moving(name, f'{name}-group', (X, 360, 0), geo)
    # The arms lift the cushion and keep it level: four of the same length, two axles.
    a0, L_ = math.radians(F['arm_from']), F['arm']
    for which, end in (('rear', HZ - 15), ('front', HZ + 300)):
        foot = (HY - 118 - L_ * math.sin(a0), end + L_ * math.cos(a0))
        geo = Geo()
        for hand in (-1, 1):
            x = X + hand * (RAIL + 15)
            p, q = C(x, foot[0], foot[1]), C(x, HY - 118, end)
            along, up = (q - p).normalized(), C(1, 0, 0)
            side_ = up.cross(along)
            slab(geo, STEEL, [*[Vector((14 * math.cos(t), 14 * math.sin(t))) for t in np.linspace(math.pi / 2, 3 * math.pi / 2, 9)], *[Vector((L_ + 14 * math.cos(t), 14 * math.sin(t))) for t in np.linspace(-math.pi / 2, math.pi / 2, 9)]], 5, frame(p, along, side_))
        moving(f'{name}-arm-{which}', name, (X, *foot), geo)
    geo = Geo()
    cushion(geo)
    shield(geo)
    moving(f'{name}-cushion', f'{name}-arm-rear', (X, HY - 118, HZ - 15), geo)
    geo = Geo()
    back(geo)
    moving(f'{name}-back', f'{name}-cushion', (X, HY, HZ), geo)
    headrest(f'front-headrest-{side}', f'{name}-back', Back((HY, HZ), LEAN), (592, -8), X,
             [(28, 36), (110, 48), (190, 52), (248, 46)], [(28, -32), (110, -46), (200, -40), (248, -22)], [(28, 118), (110, 140), (190, 130), (248, 98)])
    # The buckle rides on the seat's inner side.
    buckle(f'front-buckle-{side}', f'{name}-cushion', (X - 268, HY - 85, HZ + 25), (X - 276, HY + 92, HZ + 62))


def controls():
    """What the seats don't share: the driver's is electric, the passenger's has a lever and a bar."""
    geo = Geo()
    block(geo, PLASTIC, (X + 283, HY - 48, HZ + 250), (0, 0, 1), (0, 1, 0), (16, 14, 92), 5)
    block(geo, PLASTIC, (X + 283, HY - 12, HZ + 160), (0, 0.97, -0.24), (0, 0.24, 0.97), (18, 14, 62), 5)
    node('front-seat-power-switch', 'front-seat-left-cushion', C(X + 280, HY - 40, HZ + 210), geo)
    geo = Geo()
    lathe(geo, PLASTIC, [(17, 0), (17, 6), (13, 9)], frame(C(X + 276, HY - 45, HZ + 110), C(0, 1, 0), C(0, 0, 1)), 24)
    node('front-seat-lumbar-switch', 'front-seat-left-cushion', C(X + 276, HY - 45, HZ + 110), geo)
    geo = Geo()
    slab(geo, PLASTIC, fillet([(-22, -16), (95, -4), (105, 10), (90, 18), (-10, 20)], 9), 14, frame(C(X + 278, HY - 20, HZ + 60), C(0, 0, 1), C(0, 1, 0)), bevel=3)
    moving('front-seat-recline-lever', 'front-seat-right-cushion', (X + 285, HY - 20, HZ + 60), geo)
    geo = Geo()
    y = HY - 150
    bar(geo, STEEL, [C(X - RAIL + 20, y, HZ + 260), C(X - RAIL + 22, y, HZ + 400), C(X - 120, y + 6, HZ + 505), C(X + 120, y + 6, HZ + 505), C(X + RAIL - 22, y, HZ + 400), C(X + RAIL - 20, y, HZ + 260)], 6)
    moving('front-seat-slide-bar', 'front-seat-right', (X, y, HZ + 260), geo)


def belts():
    for side in ('left',):
        z = -178
        low, high = 410, 1175
        inner = lambda y, more=0: wall(y, z, 112 + more)
        geo = Geo()
        block(geo, 'plastic-black', (inner(low), low, z), (0, 1, 0), (0, 0, 1), (62, 58, 92), 6)
        node('front-belt-left-reel', 'front-seats', C(inner(low), low, z), geo)
        geo = Geo()
        block(geo, 'plastic-black', (inner(high, 8), high, z), (0, 1, 0), (0, 0, 1), (72, 16, 40), 6)
        node('front-belt-left-guide', 'front-seats', C(inner(high, 8), high, z), geo)
        geo = Geo()
        strip(geo, BELT, [(inner(y), y, z) for y in (low + 46, 650, 900, high - 10)])
        strip(geo, BELT, [(inner(y, 14), y, z + (high - y) * 0.03) for y in (high - 10, 950, 700, 480, 392)])
        tongue(geo, (inner(840, 14), 840, z + 10), (0, 1, 0))
        block(geo, 'steel-bare', (inner(388, 14), 388, z + 24), (0, 1, 0), (0, 0, 1), (34, 4, 34), 1)
        node('front-belt-left', 'front-seats', C(inner(900), 900, z), geo)


def build():
    begin((0, 0, 0))
    seat()
    mirrored('front-seats-mirror', bpy.data.objects['front-seat-left-group'], ('left', 'right'), 'front-seats')
    controls()
    belts()
    for one in ('front-belt-left-reel', 'front-belt-left-guide', 'front-belt-left'):
        mirrored(f'mirror-{one}', bpy.data.objects[one], ('left', 'right'), 'front-seats')


if __name__ == '__main__':
    build()
    finish(os.path.join(FOLDER, 'front-seats.glb'))
