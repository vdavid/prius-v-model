"""
The plastic covers under a Prius Plus (ZVW40): below the engine with its flap for oil changes, below the subframe, beside the engine, and four below the floor.

    blender/make.sh under-covers

In the car's millimeters: x to its left, y up from the ground, z to the front from between the axles. Shapes follow Toyota's drawings by eye.
"""
import os
import sys

import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
import bay  # noqa: E402
import field  # noqa: E402
from bay import bolts, drum, mount, part, toward  # noqa: E402
from kit import Geo, begin, circle, fastener, finish, node, revolve, size  # noqa: E402

V = Vector
DOWN = (0, -1, 0)
SKIN = 'plastic-black-grained'
UNDER = size(176, 'guessed', 'the engine\'s cover: under the oil pan (224), over the published ground clearance (158 on unloaded tires)')
FLOOR = size(207, 'guessed', 'the floor\'s covers: under the fuel lines (229), level with the sill\'s edge (195 ± 25)')
FLAP = size((-345, -95, 1492, 1640), 'guessed', 'over drain plug and oil filter, whose places are known to 15 mm')
PLATE = size([(-210, 1294), (206, 1294), (168, 1172), (-178, 1172)], 'measured', 'the plate under the subframe, in a photo from below: ± 15')


def outline(points, r=14):
    from kit import fillet
    return field.even(np.array([[p.x, p.y] for p in fillet([V(p) for p in points], r, 5)]), 9)


def ribs(p, lines, deep=6, half=5, soft=7):
    y = np.zeros(len(p))
    for line in lines:
        y = np.maximum(y, deep * (1 - field.ramp(field.off(p, np.array(line, float), False), half, half + soft)))
    return y


def seats(p, spots, high, r=11, foot=20):
    """Raised or lowered places around fasteners, up to `high` over the sheet."""
    y = np.zeros(len(p))
    for x, z in spots:
        y = np.maximum(y, high * (1 - field.ramp(np.linalg.norm(p - [x, z], axis=1), r, r + foot)))
    return y


ENGINE_CLIPS = [(-520, 2040), (-190, 2050), (190, 2050), (520, 2040), (-545, 1880), (545, 1880), (-505, 1690), (505, 1690), (-420, 1508), (420, 1508), (60, 1500)]
ENGINE_BOLTS = [(-350, 2045), (350, 2045)]
FLAP_CLIPS = [(-325, 1620), (-115, 1620), (-220, 1510)]


def engine_cover():
    lines = [[(x, 2010), (x * 0.92, 1560)] for x in (-440, -330, 330, 440)] + [[(-250, 1990), (-250, 1720)], [(-60, 1990), (-40, 1560)], [(120, 1990), (120, 1560)], [(230, 1990), (220, 1560)], [(-480, 1800), (480, 1800)]]
    height = lambda p: UNDER + 30 * field.ramp(p[:, 1], 1985, 2070) + ribs(p, lines) + 7 * field.ramp(np.abs(p[:, 0]), 470, 560)
    line = outline([(-560, 2085), (560, 2085), (578, 1900), (548, 1700), (476, 1482), (-476, 1482), (-548, 1700), (-578, 1900)], 26)
    x0, x1, z0, z1 = FLAP
    hole = outline([(x0 + 28, z0 + 26), (x1 - 28, z0 + 26), (x1 - 28, z1 - 26), (x0 + 28, z1 - 26)], 12)
    # Holes that let water out.
    slots = [field.disc(x, z, 7, 16) for x, z in ((-150, 1900), (20, 1900), (290, 1650), (30, 1690))]
    return field.plate(Geo(), SKIN, line, height, 2.2, [hole, *slots], 7), height


def flap():
    x0, x1, z0, z1 = FLAP
    height = lambda p: UNDER - 3 + ribs(p, [[(x, z0 + 20), (x, z1 - 20)] for x in (-290, -220, -150)], 2.4, 4, 5)
    return field.plate(Geo(), SKIN, outline([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], 16), height, 2, (), 6), height


def subframe_plate():
    height = lambda p: 166 + ribs(p, [[(-90, 1190), (-100, 1270)], [(90, 1190), (100, 1270)]], 4, 5, 6)
    return field.plate(Geo(), SKIN, outline(PLATE, 14), height, 2, (), 7), height


SIDE_CLIPS = [(1600, 440), (1760, 455), (1930, 440), (1930, 235), (1700, 225)]


def side_cover(flip):
    """Stands between engine and wheel. Drawn lying, x along the car and z up, then set upright."""
    bulge = lambda p: 12 * field.ramp(-field.off(p, np.array([[1585, 215], [1950, 215], [1950, 470], [1585, 470]], float)), -60, -20) * -1 + ribs(p, [[(1660, 250), (1660, 420)], [(1860, 250), (1860, 420)]], 7, 6, 8)
    flat = field.plate(Geo(), SKIN, outline([(1585, 212), (1955, 212), (1962, 470), (1720, 478), (1585, 455), (1560, 330)], 24), bulge, 2.2, (), 8)
    turn = Matrix(((0, flip, 0, flip * 514), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1)))
    return Geo().put(flat, turn) if flip > 0 else Geo().put(flat, turn)


# Floor covers: outline, ribs, and the places of clip pairs, long clips, bolt, and small clip.
FRONT = size([(200, 850), (330, 905), (600, 880), (688, 800), (690, 240), (205, 240)], 'guessed', 'by the small picture of the whole car in the drawing: ± 60')
REAR = size([(205, 226), (690, 226), (690, -250), (640, -340), (450, -318), (215, -335)], 'guessed', 'as above')
COVERS = {
    'front-left': (1, FRONT, {'pair': [(600, 850)], 'long': [(260, 280), (630, 280)], 'bolt': [(420, 868)], 'small': [(240, 838)]}),
    'front-right': (-1, FRONT, {'pair': [(600, 850)], 'long': [(260, 280), (630, 280)], 'bolt': [(420, 868)], 'small': [(240, 838)]}),
    'rear-left': (1, REAR, {'pair': [(440, -60), (640, -240)], 'nut': [(560, 190)]}),
    'rear-right': (-1, REAR, {'pair': [(440, -60)]})
}


def floor_cover(flip, points, spots):
    points = [(flip * x, z) for x, z in points]
    z0, z1 = min(z for _, z in points), max(z for _, z in points)
    lines = [[(flip * x, z0 + 45), (flip * x, z1 - 75)] for x in (250, 340, 430, 520, 610)] + [[(flip * 230, (z0 + z1) / 2), (flip * 660, (z0 + z1) / 2)]]
    places = [(flip * x, z) for group in spots.values() for x, z in group]
    height = lambda p: FLOOR + np.maximum(ribs(p, lines, 7, 6, 8) * (np.abs(np.abs(p[:, 0]) - 331) > 26), 0) - 0 * p[:, 0] + seats(p, places, 6)
    return field.plate(Geo(), SKIN, outline(points, 22), height, 2.4, [field.disc(x, z, 4.4, 14) for x, z in places], 7), height


def at(height, x, z):
    return V((x, float(height(np.array([[x, z]], float))[0]), z))


def grommet(p):
    """The white half of a clip pair, which sits in the floor."""
    return revolve(Geo(), 'plastic-white', [(4.6, 3), (12, 3), (12, 5), (8, 5.5), (8, 16), (4.6, 16)], toward(p, (0, 1, 0)), 20)


def pin(p, r=11, long=17):
    g = drum(Geo(), 'plastic-black', p, (0, -1, 0), r, 2.6, 0.8, 24)
    return drum(g, 'plastic-black', p - V((0, 1, 0)), (0, 1, 0), 4, long, 1.5, 14)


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
        part('engine-under-cover', root, (0, UNDER, 1780), geo, out=[0, -0.16, 0])
        bolts('engine-under-cover-clip', root, [at(height, *p) for p in ENGINE_CLIPS], DOWN, 'push-clip-9046707220', way=[0, -0.24, 0])
        for k, p in enumerate(ENGINE_BOLTS, 1):
            on = mount(f'mount-engine-under-cover-bolt-{k}', root, at(height, *p), DOWN)
            spot = at(height, *p)
            part(f'engine-under-cover-bolt-{k}', on, spot, fastener(Geo(), toward(spot, DOWN), 10, 5, 3, 16, 9), moves=True, out=bay.turned_out(on, [0, -0.24, 0]))
        geo, height = flap()
        part('engine-under-cover-flap', root, (-220, UNDER - 3, 1566), geo, out=[0, -0.3, 0])
        bolts('engine-under-cover-flap-clip', root, [at(height, *p) for p in FLAP_CLIPS], DOWN, 'push-clip-9046707220', way=[0, -0.36, 0])
        geo, height = subframe_plate()
        part('subframe-under-cover', root, (-10, 166, 1220), geo, out=[0, -0.16, 0])
        bolts('subframe-under-cover-clip', root, [at(height, *p) for p in ((-135, 1186), (134, 1186), (0, 1280))], DOWN, 'push-clip-9046707220', way=[0, -0.24, 0])
        for side, flip in (('left', 1), ('right', -1)):
            part(f'engine-side-cover-{side}', root, (flip * 514, 340, 1760), side_cover(flip), out=[flip * 0.16, -0.05, 0])
            bolts(f'engine-side-cover-{side}-clip', root, [V((flip * 516.5, y, z)) for z, y in SIDE_CLIPS], (flip, 0, 0), 'push-clip-9046707220', way=[flip * 0.24, -0.05, 0])
        groups = {'pair': [], 'long': [], 'bolt': [], 'small': [], 'nut': []}
        for name, (flip, points, spots) in COVERS.items():
            geo, height = floor_cover(flip, points, spots)
            part(f'floor-cover-{name}', root, (flip * 450, FLOOR, sum(z for _, z in points) / len(points)), geo, out=[0, -0.16, 0])
            for kind, places in spots.items():
                groups[kind] += [at(height, flip * x, z) for x, z in places]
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


# Clips sit in their holes.
MEANT = [('engine-under-cover', 'engine-under-cover'), ('subframe-under-cover', ''), ('engine-side-cover', 'engine-side-cover'), ('floor-cover', 'floor-cover'), ('look-floor-cover', ''), ('look-engine-under-cover', '')]


if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'under-covers.glb'))
