"""The board of all details in blender/details.py, one sample each: `blender/make.sh details`. Not part of the car. Add yours here when you add one."""
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
from details import (
    boot, bolt, clip, facing, fins, flag, hose, housing, loom, molded, pipe, plug, pressed, seam_line, spot_line, spot_welds, sticker, taped, tie, weld, wires, worm_clamp, ear_clamp, spring_clamp, raised, boss, rib,
)
from kit import Geo, begin, box, circle, finish, node, rect

# X runs to the viewer's right, Y away from them, Z up.
begin((0, 0, 0))
node('details', None, (0, 0, 0))
UP = Matrix.Identity(4)


def show(name, geo, at):
    turn = Matrix.Rotation(-math.pi / 2, 4, 'Z')
    node(name, 'details', turn @ Vector(at), Geo().put(geo, turn @ Matrix.Translation(at)))


g = Geo()
loom(g, [(-70, 0, 6), (-25, -14, 6), (20, 12, 6), (70, 0, 6)], 13)
flag(g, (-42, -11.5, 6), (1, -0.2, 0), 13, aside=0.6)
loom(g, [(-70, 26, 5), (0, 34, 5), (70, 24, 5)], 10, 'plastic-black')
loom(g, [(-70, 48, 5), (0, 44, 5), (70, 50, 5)], 10, near=False)
show('loom', g, (0, 0, 0))

g = Geo()
taped(g, [(-70, 0, 7), (-20, 12, 7), (25, -8, 7), (70, 0, 7)], 14)
tie(g, (20, -7, 7), (1, -0.2, 0), 14.5)
taped(g, [(-70, 26, 5), (0, 32, 5), (70, 28, 5)], 10, 'tape-cloth')
wires(g, [(-70, 48, 5), (0, 44, 5), (70, 50, 5)], 7)
show('tape-and-wires', g, (170, 0, 0))

g = Geo()
hose(g, [(-70, 0, 14), (-20, 0, 14), (25, 14, 14), (40, 55, 14)], 27, clamps='spring', stripe='label-white', aside=1.2)
pipe(g, [(-104, 0, 14), (-58, 0, 14)], 20)
show('hose-spring-clamp', g, (360, 0, 0))

g = Geo()
hose(g, [(-60, 0, 14), (0, 0, 14), (60, 0, 14)], 27, clamps='worm', aside=1.3)
hose(g, [(-60, 45, 8), (0, 45, 8), (60, 45, 8)], 14, 2.5, clamps='ear', aside=1.3)
show('hose-worm-and-ear', g, (530, 0, 0))

g = Geo()
plug(g, (0, -26, 9), (0, 1, 0), (0, 0, 1), 18, 12, 26, ways=4, seal='label-blue')
plug(g, (40, -26, 9), (0, 1, 0), (0, 0, 1), 34, 14, 26, 'plastic-white', ways=10, wire=1.5)
plug(g, (-44, -26, 12), (0, 1, 0), (0, 0, 1), 26, 18, 38, 'plastic-orange', ways=0, mate=10)
show('plugs', g, (0, -120, 0))

g = Geo()
boot(g, (-55, 0, 34), (55, 0, 34), 14, 30, 6, clamps='ear')
show('boot', g, (170, -120, 0))

g = Geo()
housing(g, UP, rect(-48, 48, -34, 34, 9), 0, 34, bolts=[(-50, -36), (50, -36), (50, 36), (-50, 36)], letters='AL-SI 12', flange=9)
show('housing', g, (360, -120, 0))

g = Geo()
housing(g, UP, rect(-48, 48, -34, 34, 9), 0, 26, bolts=[(-50, -36), (50, -36), (50, 36), (-50, 36)], rib_grid=(4, 2))
fins(g, 'aluminum-cast', UP, -92, -66, -30, 30, 16)
boss(g, 'aluminum-cast', UP, 80, 0, 22, 8, gussets=4, face='aluminum-machined')
show('housing-ribs-fins-boss', g, (530, -120, 0))

g = Geo()
molded(g, UP, rect(-55, 55, -36, 36, 10), 0, 24, letters='>PP-T20<', clips=6)
show('molded', g, (0, -260, 0))

g = Geo()
molded(g, UP, rect(-55, 55, -36, 36, 10), 0, 20, 'plastic-black-grained', rib_grid=(7, 0), clips=4)
show('molded-ribs', g, (170, -260, 0))

g = Geo()
pressed(g, 'steel-galvanized', rect(-62, 62, -40, 40, 8), lambda u, v, h: (u, v, 12 + h), beads=[((-30, -16), (30, -16)), ((-30, 14), (30, 14), 14, -3)], seats=[(-50, -28), (50, -28), (50, 28), (-50, 28)], flange=10, spots=spot_line((-34, 32), (34, 32), 22))
bolt(g, (-50, -28, 13.5), (0, 0, 1), 6, dab='label-blue')
bolt(g, (50, -28, 13.5), (0, 0, 1), 6, stud=16)
show('pressed', g, (360, -260, 0))

g = Geo()
box(g, 'paint-black', -60, 60, -34, 34, 0, 3, 0.5)
box(g, 'paint-black', -60, 60, -2, 2, 0, 34, 0.5)
weld(g, [(-50, -2, 3), (50, -2, 3)], (0, -1, 1), 5)
bolt(g, (-40, -22, 3), (0, 0, 1), 8, '8T')
bolt(g, (-10, -22, 3), (0, 0, 1), 10, '10T')
bolt(g, (24, -22, 3), (0, 0, 1), 12, '7T', washer=False)
show('weld-and-bolts', g, (530, -260, 0))

g = Geo()
box(g, 'steel-galvanized', -62, 62, -40, 40, 0, 4, 1)
sticker(g, Matrix.Translation((-8, 14, 4)), 100, 38, 'warning')
sticker(g, Matrix.Translation((-28, -22, 4)), 56, 22, 'code')
sticker(g, Matrix.Translation((30, -22, 4)), 44, 24, 'text', seed=4)
show('stickers', g, (0, -390, 0))
finish(os.path.join(HERE, 'details.glb'))
