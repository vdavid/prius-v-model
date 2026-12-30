"""
What one touches for the oil of a Prius Plus (ZVW40) from 2017 on: the filter that screws on, its bracket, the drain plug, and the dipstick with
its tube. The pan and the engine are in assemblies/engine-core, the filler cap in assemblies/spark-plug-area.

    blender/make.sh oil

In the bay's millimeters (blender/bay.py). `FILTER` is the filter's own frame, z out of the engine, 0 where its gasket presses.
"""
import json
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
from bay import LAYOUT, bolts, drum, hose, part, pillow, screwed, tab, toward
from kit import Geo, begin, box, carve, cast, circle, fillet, finish, lathe, loft, node, rect, revolve, size, slab, spline, tube

ALU = 'aluminum-cast'


def I(x=0, y=0, z=0):
    return Matrix.Translation((x, y, z))


CAN = size({'wide': 65.5, 'high': 71, 'edges': 14}, 'published', 'Biltema 50-2077, the one on this car')
THREAD = size(19.05, 'published', '3/4 inch, 16 turns to the inch')
SEAT = size(Vector((-326, 262, 95)), 'measured', 'behind the pan, on the car\'s right: a photo from below, ± 15. Its height is a guess, ± 20')
WAY = size((0.9, -0.42, 0), 'measured', 'to the car\'s left and down: one sees its end from below, about 25 degrees')
FILTER = toward(SEAT, WAY, (0, 0, 1))
DRAIN = size((-184, 200.5, 191), 'measured', 'the photo from below, laid on the pan: ± 10')
STICK = size([(-326, 729, 303), (-315, 718, 305), (-311, 699, 306), (-320, 655, 303), (-327, 604, 298), (-306, 545, 288), (-270, 494, 287), (-226, 444, 300), (-181, 411, 322), (-162, 380, 330), (-163, 344, 322)], 'measured', 'its handle in two photos of this car with fitted cameras (blender/our-bay.mjs), ± 5. The way below is a guess')


def can():
    """A steel can with 14 flutes at its end, and the plate with holes around the thread."""
    g = Geo()
    m = 'paint-black'
    r, h = CAN['wide'] / 2, CAN['high']
    n = CAN['edges'] * 6
    flute = lambda by, z: [FILTER @ Vector(((r - by - 1.5 * abs(math.sin(CAN['edges'] * math.pi * k / n)) ** 3) * math.cos(2 * math.pi * k / n), (r - by - 1.5 * abs(math.sin(CAN['edges'] * math.pi * k / n)) ** 3) * math.sin(2 * math.pi * k / n), z)) for k in range(n)]
    ring = lambda by, z: [FILTER @ Vector(((r - by) * math.cos(2 * math.pi * k / n), (r - by) * math.sin(2 * math.pi * k / n), z)) for k in range(n)]
    shell = loft(Geo(), m, [ring(2.2, 2.2), ring(0, 3), ring(0, 7), ring(1.4, 8.5), ring(1.4, h - 22), flute(1.2, h - 19), flute(1.6, h - 7), flute(4, h - 2.5), ring(9, h - 0.4), ring(13, h)])
    # Hollow, with its paper around a pipe with holes. Its plate is drawn below.
    carve(g, m, [shell], [revolve(Geo(), m, [(0, 1), (r - 2.9, 1), (r - 2.9, h - 23), (r - 5, h - 20), (r - 5, h - 7), (r - 12, h - 3), (0, h - 3)], FILTER, 48)])
    revolve(g, 'paper-filter', [(13.5, 16), (25, 16), (25, h - 10), (13.5, h - 10)], FILTER, 60)
    for z in (14.4, h - 10):
        revolve(g, 'steel-galvanized', [(9.9 if z < 20 else 0, z), (25.4, z), (25.4, z + 1.6), (9.9 if z < 20 else 0, z + 1.6)], FILTER, 40)
    lathe(g, m, [(0.01, h), (12, h), (10, h - 1.8), (0.01, h - 1.8)], FILTER, 24)
    under = FILTER @ Matrix.Rotation(math.pi, 4, 'X')
    slab(g, 'steel-galvanized', circle(0, 0, r - 2.4, 48), 1.4, under @ I(0, 0, -3.4), [circle(0, 0, THREAD / 2 + 0.4, 24), *[circle(18.5 * math.cos(t), 18.5 * math.sin(t), 3.2, 12) for t in (2 * math.pi * k / 8 for k in range(8))]], bevel=0.3)
    revolve(g, 'steel-galvanized', [(THREAD / 2 + 0.3, 3.4), (THREAD / 2 + 2, 3.4), (THREAD / 2 + 2, 14.8), (THREAD / 2 + 0.3, 14.8)], FILTER, 24)
    revolve(g, 'label-white', [(r - 1.35, 24), (r - 1.25, 24), (r - 1.25, 42), (r - 1.35, 42)], FILTER, 48, start=20, end=200)
    return g


def gasket():
    return revolve(Geo(), 'rubber', [(27.2, 0), (31.2, 0), (31.2, 3.6), (27.2, 3.6)], FILTER, 48)


def union():
    """The threaded pipe, with a hexagon inside to turn it."""
    g = Geo()
    r = THREAD / 2
    rows = []
    for k in range(64):
        z = -14 + 27 * k / 63
        rows.append((r - (0.9 if k % 4 in (0, 3) and z > 1 else 0), z))
    revolve(g, 'steel-zinc-plated', [(6.6, -14.6), (r - 1, -14.6), *rows, (6.6, 13)], FILTER, 24)
    slab(g, 'steel-zinc-plated', circle(0, 0, r - 0.8, 24), 1.4, FILTER @ I(0, 0, 13), [circle(0, 0, 6.6, 6)], bevel=0.3)
    return g


# Its face lies on the timing cover's, whose outside is 104 in front of the first cylinder. How far out the bracket reaches isn't in any photo.
FACE = -373
PLATE = toward((FACE, 262, 95), (1, 0, 0), (0, 0, 1))  # its x is the front, its y down or up: see `at`
_up = 1 if (PLATE.to_3x3() @ Vector((0, 1, 0))).y > 0 else -1
HOLES = [(12, 129), (-20, 74), (39, 46), (-38, 42)]


AXIS = Vector(WAY).normalized()


def closed(a, b, r, over):
    """A plain closed cylinder from a to b, `over` mm longer at both ends."""
    a, b = Vector(a), Vector(b)
    way = (b - a).normalized()
    return revolve(Geo(), ALU, [(0, 0), (r, 0), (r, (b - a).length + 2 * over), (0, (b - a).length + 2 * over)], toward(a - way * over, way), 20)


def bracket():
    """An aluminum casting: a triangle that's bolted to the engine, and the round head that the filter presses on."""
    at = lambda x, y: (x, y * _up)
    flange = fillet([at(*p) for p in ((-50, 6), (-50, 46), (-30, 80), (2, 142), (22, 142), (52, 40), (52, 0), (30, -34), (-26, -34))], [10, 14, 14, 12, 12, 14, 14, 14, 14])
    shapes = [pillow(Geo(), ALU, PLATE, flange, -11, 0, edge=0)]
    back = FILTER @ Matrix.Rotation(math.pi, 4, 'X')
    shapes += [lathe(Geo(), ALU, [(0.01, 0.4), (34, 0.4), (34, 9), (31, 13), (30, 26), (24, 36), (12, 42), (0.01, 42)], back, 40)]
    # Two oil ways rise from the head to the holes with rings.
    for a, b, r in (((-381, 272, 95), (FACE - 13, 356, 112), 10), ((-381, 264, 106), (FACE - 15, 312, 74), 8)):
        shapes.append(drum(Geo(), ALU, Vector(a), Vector(b) - Vector(a), r, (Vector(b) - Vector(a)).length + 6, 3))
    # The oil comes in at the lower ring, runs down outside the plate, and goes around the thread into the filter. It comes back through the thread,
    # and up to the other ring. Both ways are plausible, by the two rings and the two blind plugs.
    side = Vector((0, 0, -19))
    into, back_ = [(FACE - 12, 306, 77), SEAT + side - AXIS * 60, SEAT + side - AXIS * 2], [SEAT - AXIS * 4, SEAT - AXIS * 63, (FACE - 12, 346, 111)]
    shapes += [closed(a, b, 9.5, 2) for a, b in zip(into, into[1:])] + [closed(a, b, 10.5, 2) for a, b in zip(back_[1:], back_[2:])] + [closed(SEAT - AXIS * 36, SEAT - AXIS * 62, 11, 0)]
    for x, y in HOLES:
        shapes.append(lathe(Geo(), ALU, [(0.01, -20), (9, -20), (9, 0), (0.01, 0)], PLATE @ I(*at(x, y), 0), 16))
    for a, way in (((-374, 238, 104), (-0.4, -1, 0.2)), ((-386, 264, 78), (-1, -0.3, -0.2))):
        shapes.append(drum(Geo(), ALU, Vector(a) - Vector(way).normalized() * 10, way, 15, 20, 1))
    cuts = [lathe(Geo(), ALU, [(0.01, -30), (4.4, -30), (4.4, 10), (0.01, 10)], PLATE @ I(*at(x, y), 0), 14) for x, y in HOLES]
    cuts += [lathe(Geo(), ALU, [(0.01, -6), (THREAD / 2 - 0.6, -6), (THREAD / 2 - 0.6, 16), (0.01, 16)], back, 20)]
    cuts += [revolve(Geo(), ALU, [(14, -4), (24, -4), (24, 5), (14, 5)], back, 30)]
    cuts += [closed(a, b, 4.6, 1) for way in (into, back_) for a, b in zip(way, way[1:])]
    cuts += [closed((FACE - 12, y, z), (FACE + 4, y, z), 5, 0) for y, z in ((346, 111), (306, 77))]
    g = cast(Geo(), ALU, shapes, 11000, cuts, voxel=1.4, soften=4)
    revolve(g, 'aluminum-machined', [(24.6, 0), (33.4, 0), (33.4, 0.6), (24.6, 0.6)], FILTER @ I(0, 0, -0.62), 48)
    return g


def rings():
    """Two rings of rubber between bracket and engine."""
    g = Geo()
    for y, z in ((346, 111), (306, 77)):
        revolve(g, 'rubber', [(7, -2.4), (10.4, -2.4), (10.4, 2.4), (7, 2.4)], toward((FACE, y, z), (1, 0, 0)), 24)
    return g


def blind_plug(at, way):
    """A plug with a hexagon inside that closes a drilled oil way (90341-20002), and its ring."""
    g = Geo()
    place = toward(at, way)
    lathe(g, 'steel-zinc-plated', [(10, -10), (10, 0), (13.5, 0), (13.5, 3), (12.5, 4)], place, 24)
    slab(g, 'steel-zinc-plated', circle(0, 0, 12.4, 24), 1.6, place @ I(0, 0, 3.6), [circle(0, 0, 5.8, 6)], bevel=0.4)
    slab(g, 'paint-black', circle(0, 0, 6, 12), 0.3, place @ I(0, 0, 1.6 + 2.2), bevel=0.05)
    return g


def drain():
    """The drain plug: M12, a 14 mm head with a flange."""
    g = Geo()
    place = toward(DRAIN, (0, -1, 0))
    m = 'steel-zinc-plated'
    lathe(g, m, [(5, -14), (6, -13), (6, 2), (11, 2), (11, 3.4), (9, 4.4)], place, 28)
    lathe(g, m, [(8.08, 3.4), (8.08, 11), (7, 12)], place, 6)
    return g


def drain_gasket():
    return revolve(Geo(), 'aluminum-machined', [(6.3, 0), (10.6, 0), (10.6, 2), (6.3, 2)], toward(DRAIN, (0, -1, 0)), 32)


TOP = (Vector(STICK[0]) - Vector(STICK[1])).normalized()


def stick():
    """The dipstick: a yellow ring, a rubber stop, and a thin steel band in its tube, with two marks at its end."""
    g = Geo()
    m = 'plastic-yellow'
    top = Vector(STICK[0])
    # It leans to the car's right, and its ring lies nearly flat.
    place = toward(top, TOP, (0, 0, 1))
    lathe(g, 'plastic-black', [(3.4, -1), (6.4, 0), (6.4, 9), (5, 14), (5, 32)], place, 16)
    lathe(g, m, [(5, 30), (6.2, 31), (5.6, 38), (4, 39)], place, 16)
    loop = [place @ Vector((17 * math.sin(t), 0, 54 - 17 * math.cos(t))) for t in (2 * math.pi * k / 28 for k in range(29))]
    rows = []
    for i, p in enumerate(loop):
        way = (loop[(i + 1) % 28] - loop[i - 1 if i else 27]).normalized()
        side = place.to_3x3() @ Vector((0, 1, 0))
        out = way.cross(side)
        rows.append([p + out * 4 * math.cos(q) + side * 3 * math.sin(q) for q in (2 * math.pi * k / 10 for k in range(10))])
    loft(g, m, rows, (False, False))
    line = spline([top - TOP * 3, *STICK[1:], (-168, 300, 306), (-176, 262, 280), (-184, 226, 254)], 6)
    side = Vector((1, 0, 0))
    for i in range(len(line) - 1):
        way = (line[i + 1] - line[i]).normalized()
    tube(g, 'steel-bare', line, 1.4, 6, 6)
    for k in (-3, -6):
        drum(g, 'steel-bare', line[k], line[k + 1] - line[k], 2.5, 3, 0.4, 10)
    return g


def stick_ring():
    """The O-ring under the handle: it closes the tube, which would suck in air beside it otherwise."""
    return revolve(Geo(), 'rubber', [(3, -6), (6, -6), (6, -3), (4.6, -1), (3, -1)], toward(STICK[0], TOP, (1, 0, 0)), 18)


def tube_ring():
    """The O-ring that seals the tube's lower end in the engine."""
    smooth = spline([Vector(STICK[0]) - TOP * 6.4, *STICK[1:]], 5)
    return revolve(Geo(), 'rubber', [(5, -5), (7.4, -4.6), (7.4, 0), (5, 1)], toward(smooth[-1], smooth[-1] - smooth[-2]), 20)


def stick_tube():
    """The steel tube with its bead, its two feet, and the rubber ring that seals it in the engine."""
    g = Geo()
    line = [Vector(STICK[0]) - TOP * 6.4, *STICK[1:]]
    hose(g, line, 10.5, 1.2, 'steel-galvanized', 5, 18)
    smooth = spline(line, 5)
    for k in (5, -6):
        revolve(g, 'steel-galvanized', [(5, -1.4), (6.6, 0), (5, 1.4)], toward(smooth[k], smooth[k + 1] - smooth[k]), 18)
    m = 'steel-galvanized'
    tab(g, m, (-316, 556, 279.5), (0, 0, 1), (-0.1, 0.2, 0), 14, 20, 2.4, 7)
    slab(g, m, rect(-10, 10, 0, 7, 2), 2.4, toward((-318, 566, 279.5), (0.4, 1, 0), (1, 0, 0)), bevel=0.4)
    tab(g, m, (-140, 420, 311), (0, 0, 1), (-1, 0, 0), 26, 20, 2.4, 7)
    return g


# Meant: threads and rings sit in what they close, and the stick in its tube.
MEANT = [('look-oil-filter', 'oil-filter'), ('oil-filter-union', 'oil-filter-bracket'), ('oil-filter-union', 'look-oil-filter'), ('look-oil-drain-plug', 'oil-pan'), ('look-oil-drain-plug', 'oil-drain-gasket'), ('oil-filter-bracket-', 'oil-filter-bracket$'), ('oil-filter-bracket-bolt', ''), ('oil-filter-bracket-bolt', 'timing-cover$'), ('oil-filter-bracket-rings', 'timing-cover$'), ('look-oil-dipstick', 'oil-dipstick-tube'), ('oil-dipstick-ring', 'oil-dipstick-tube'), ('oil-dipstick-ring', 'look-oil-dipstick'), ('oil-dipstick-tube-ring', 'oil-dipstick-tube$'), ('oil-dipstick-tube-ring', 'crankcase-lower$'), ('oil-dipstick-tube-ring', 'look-oil-dipstick'), ('oil-dipstick-tube-bolt', ''), ('oil-dipstick-tube-bolt', 'cylinder-block$'), ('look-oil-dipstick', 'crankcase-lower$'), ('oil-filter-gasket', '')]


def build():
    begin((0, 0, 0))
    root = 'oil'
    node(root)
    part('oil-filter-bracket', root, (FACE, 290, 95), bracket())
    part('oil-filter-bracket-rings', root, (FACE, 326, 95), rings(), out=[0.06, 0, 0])
    for k, (at, way) in enumerate((((-378, 228, 106), (-0.4, -1, 0.2)), ((-396, 261, 76), (-1, -0.3, -0.2))), 1):
        part(f'oil-filter-bracket-plug-{k}', root, at, blind_plug(at, way), out=[v * 0.05 for v in way])
    bolts('oil-filter-bracket-bolt', root, [PLATE @ Vector((x, y * _up, -20)) for x, y in HOLES], (-1, 0, 0), 'bolt-91551f0835', way=[-0.09, 0, 0])
    part('oil-filter-union', root, SEAT, union(), out=[0.045, -0.021, 0])
    screwed('oil-filter', root, SEAT, WAY, can(), out=[0.13, -0.06, 0])
    part('oil-filter-gasket', 'oil-filter', SEAT, gasket())
    screwed('oil-drain-plug', root, DRAIN, (0, -1, 0), drain(), out=[0, -0.08, 0])
    part('oil-drain-gasket', root, DRAIN, drain_gasket(), out=[0, -0.04, 0])
    screwed('oil-dipstick', root, STICK[0], TOP, stick(), out=[0, 0.3, 0.02])
    part('oil-dipstick-ring', 'oil-dipstick', STICK[0], stick_ring())
    part('oil-dipstick-tube', root, STICK[4], stick_tube())
    part('oil-dipstick-tube-ring', root, STICK[-1], tube_ring(), out=[0, -0.02, 0])
    bolts('oil-dipstick-tube-bolt', root, [(-316, 556, 281.9), (-140, 420, 313.4)], (0, 0, 1), 'bolt-9155180616', way=[0, 0, 0.05])


if __name__ == '__main__':
    build()
    # The middle of the dipstick's tube and on into the pan, for the test in blender/leak-systems.mjs: the stick in it leaves less room than its cubes.
    line = spline([Vector(STICK[0]) - TOP * 6.4, *STICK[1:]], 5)
    line += [line[-1] + Vector((-5, -44, -16)).normalized() * d for d in (12, 24, 36, 48)]
    with open(os.path.join(HERE, 'ways.json'), 'w', encoding='utf8') as out:
        json.dump({'oil-dipstick-tube': [[round(p.x, 1), round(p.y + LAYOUT['lift'], 1), round(p.z - LAYOUT['axle'] - LAYOUT.get('back', 0), 1)] for p in line[4:]]}, out, separators=(',', ':'))
        out.write('\n')
    finish(os.path.join(HERE, 'oil.glb'))
