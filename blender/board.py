"""The shapes of the material board (board.mjs): a ball, a bent sheet, and a turned disc, 5 cm each, before a checkered card."""
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit import Geo, Press, Profile, begin, box, circle, finish, frame, lathe, node, rect, sheet

# Only its texture coordinates matter: the board swaps it for each material.
SAMPLE = 'iron-machined'

begin((0, 0, 0))
geo = Geo()
ball = [(26 * math.sin(math.pi * k / 24), 26 - 26 * math.cos(math.pi * k / 24)) for k in range(24)] + [(0.2, 52)]
lathe(geo, SAMPLE, ball, Matrix.Translation((-22, -40, 0)), 48)
bend = Profile([(0, 0), (0, 50), (-34, 62)], [0, 9, 0], 6)
sheet(geo, SAMPLE, rect(-28, 28, 0, bend.length, 4), lambda u, a, b: (8 - a, -u, b), [Press(rect(-17, 17, 14, 40, 7), -3, 5)], [circle(22, 6, 2.5)], bend)
disc = [(5, 0), (29, 0), (30, 1), (30, 6), (29, 7), (13, 7), (12, 8), (12, 13), (11, 14), (5, 14)]
lathe(geo, SAMPLE, disc, frame((-14, 40, 30.5), (0, 1, 0), (0.35, 0, 1)) @ Matrix.Scale(-1, 4, (0, 0, 1)), 64)
node('sample', geo=geo)

card = Geo()
for i in range(16):
    for k in range(7):
        box(card, ('label-white', 'label-gray')[(i + k) % 2], 44, 45, -80 + 10 * i, -70 + 10 * i, 10 * k, 10 * k + 10, 0)
node('behind', geo=card)
finish(sys.argv[-1])
