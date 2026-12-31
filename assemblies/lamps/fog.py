"""
The front fog lamps, by photos of a used one with this car's number (81211-47010) from in front and behind: a silver can with a glass, a black yoke with four ears around it, a
bulb with an elbow at its neck, and a screw with a white gear to aim it. How big it is follows from the opening in the bumper: +- 4 mm.
"""
import math

import numpy as np

import details as D
import electrics as E
from bay import toward
from kit import Geo, Matrix, Vector, box, circle, fillet, frame, lathe, revolve, slab
from shape import mask
from skin import car

V = Vector
BLACK, WHITE, CHROME, CAN = 'plastic-black', 'plastic-white', 'chrome', 'aluminum-cast'
MEANT = [('front-fog-lamp', 'front-fog-lamp')]


def bowl(c, way):
    """The mirror with its upright facets, the silver outside, and the neck for the bulb."""
    geo = Geo()
    here = toward(car(c), car(way), car((1, 0, 0)))
    n = 72
    rows = []
    for r, h in ((38.4, -18), (37.6, -27), (34, -40), (26, -52), (17, -60), (12, -62)):
        # Upright steps throw the light to both sides, and hardly up.
        rows.append([here @ V((r * math.cos(t), r * math.sin(t), h + (0.9 if int((r * math.cos(t) + 60) / 6.5) % 2 else -0.9) * (12 < r < 38))) for t in (2 * math.pi * k / n for k in range(n))])
    geo.add([q for row in rows for q in row], [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(rows) - 1) for i in range(n)], CHROME, sharp=12)
    revolve(geo, CAN, [(38.4, -18), (41.6, -18), (41.6, -30), (39, -40), (29, -55), (19, -64), (17.5, -66), (17.5, -80), (13.4, -80), (13.4, -65), (27, -55), (36, -41), (39, -27)], here, 48)
    # The cap before the bulb: nobody looks straight into its wire.
    lathe(geo, BLACK, [(0.05, -29), (8, -30), (9.4, -33), (9.4, -39), (8.2, -39), (8.2, -34), (0.05, -31)], here, 28)
    for a in (0.5, 2.6, 4.7):
        D.rib(geo, CHROME, here @ Matrix.Rotation(a, 4, 'Z'), (9, 0), (30, 0), 1.6, 1.2, -38)
    return D.has(geo, 'casting', 'ribs')


def glass(c, way):
    geo = Geo()
    here = toward(car(c), car(way), car((1, 0, 0)))
    lathe(geo, 'lamp-clear', [(38.6, -26), (38.6, -18), (37, -15.4), (28, -12.6), (14, -10.8), (0.05, -10.2)], here, 56)
    # The fine ribs of its lower rim.
    for k in range(40):
        t = math.radians(190 + 160 * k / 39)
        D.rib(geo, 'lamp-clear', here @ Matrix.Rotation(t, 4, 'Z'), (29.5, 0), (36.5, 0), 0.7, 1.1, -14.6)
    return D.has(geo, 'glass', 'ribs')


def yoke(c, way):
    """The black part: a ring that the can turns in, two cheeks to its rear, four ears, and the seat of the aiming screw at its outer side."""
    geo = Geo()
    here = toward(car(c), car(way), car((1, 0, 0)))
    # The trim's black ring around the glass, which the bumper's opening shows.
    revolve(geo, BLACK, [(51, -6), (49, -20), (44, -26), (39.6, -26), (39.6, -28), (45, -28), (51, -21), (53, -6)], here, 48)
    revolve(geo, BLACK, [(43, -32), (47.5, -32), (47.5, -42), (43, -42)], here, 48)
    for s in (-1, 1):
        box(cheek := Geo(), BLACK, s * 33 - 13, s * 33 + 13, -3 if s > 0 else -16, 30, -56, -53, 0.8)
        geo.put(cheek, here)
        for x in (s * 22, s * 44):
            D.rib(geo, BLACK, here, (x, -2 if s > 0 else -15), (x, 29), 14, 2.2, -54)
    D.body(geo, BLACK, here @ Matrix.Translation((0, 0, -60)), fillet([(-44, 26), (44, 26), (34, 42), (-34, 42)], 4, 3), 0, 20, 2, wall=2.2)
    ears = [((-17, 62), (-17, 40)), ((17, 62), (17, 40)), ((-20, -55), (-18, -40)), ((20, -55), (18, -40))]
    for (x, y), (u, v) in ears:
        way_ = V((x - u, y - v)).normalized()
        side = V((-way_.y, way_.x)) * 7
        slab(geo, BLACK, fillet([V((u, v)) + side, V((u, v)) - side, V((x, y)) - side + way_ * 6, V((x, y)) + side + way_ * 6], 4, 3), 4, here @ Matrix.Translation((0, 0, -40)), [[V(p) for p in circle(x, y, 3.4, 14)]], 0.5)
        for s in (-1, 1):
            a, e = V((u, v)) + side * s * 0.82, V((x, y)) + side * s * 0.82
            D.rib(geo, BLACK, here, tuple(a), tuple(e), 5, 1.6, -36.4)
    # The box at the outer side, with the screw's bearing.
    D.body(geo, BLACK, here @ Matrix.Translation((56, -14, -62)), fillet([(-12, -16), (8, -16), (12, -8), (12, 14), (4, 20), (-12, 20)], 3, 3), 0, 34, 2, wall=2.2)
    return D.has(geo, 'molding', 'ribs', 'holes', 'bosses')


def screw(c, way):
    """The aiming screw: turned from below through the bumper, its white gear tips the can up or down."""
    geo = Geo()
    here = toward(car(c), car(way), car((1, 0, 0))) @ Matrix.Translation((56, -26, -66)) @ Matrix.Rotation(math.pi, 4, 'Y')
    lathe(geo, 'steel-zinc-plated', [(0.05, -36), (2.6, -36), (2.6, 0), (0.05, 0)], here, 14)
    lathe(geo, WHITE, [(0.05, -3), (7, -3), (9, 0), (9, 5), (5, 6), (0.05, 6)], here, 24)
    for a in range(12):
        D.rib(geo, WHITE, here @ Matrix.Rotation(math.pi / 6 * a, 4, 'Z'), (8, 0), (10.6, 0), 4.4, 2.2, 0.3)
    return D.has(geo, 'machined')


def bulb(c, way):
    """A halogen bulb of 19 W on an elbow with a square plug, as in the photo from behind."""
    geo = Geo()
    here = toward(car(c), car(way), car((1, 0, 0)))
    E.bulb(geo, here @ Matrix.Translation((0, 0, -66)), 10.5, 25, 9, 8)
    lathe(geo, 'rubber', [(13, -68), (15, -69), (13, -70)], here, 24)
    lathe(geo, BLACK, [(0.05, -64), (6, -65), (12.6, -66), (12.6, -80), (18.4, -80), (18.4, -86), (15, -88), (15, -94), (0.05, -94)][::-1], here, 28)
    D.body(geo, BLACK, here @ Matrix.Translation((0, -7, -84)) @ Matrix.Rotation(math.pi, 4, 'Y'), fillet([(-13, -19), (13, -19), (13, 14), (-13, 14)], 3, 3), 0, 22, 2, 0.5, 2)
    r = here.to_3x3()
    D.plug(geo, here @ V((0, -25, -95)), r @ V((0, -1, 0)), r @ V((0, 0, -1)), 21, 15, 18, 'plastic-gray', ways=2, tail=9)
    return D.has(geo, 'molding', 'plug')


def bolt(c, way):
    here = toward(car(c), car(way), car((1, 0, 0)))
    r = here.to_3x3()
    return D.bolt(Geo(), here @ V((17, 62, -42)), r @ V((0, 0, -1)), 5, washer=True, stud=0)


def build(b):
    p, *_ = mask(np.array([[533.0, 359.0]]))
    c, way = p[0], np.array([0.12, 0, 1.0]) / math.hypot(0.12, 1)
    b.pair('front-fog-lamp-housing', yoke(c, way), c - way * 40)
    b.pair('front-fog-lamp-inside', bowl(c, way), c - way * 30, out=[0, 0, 0.06])
    b.pair('front-fog-lamp', glass(c, way), c - way * 14, out=[0, 0, 0.1])
    b.pair('front-fog-lamp-screw', screw(c, way), c - way * 60 + (56, -26, 0), out=[0, -0.02, -0.06])
    b.pair('front-fog-lamp-bulb', bulb(c, way), c - way * 70, out=[0, 0, -0.08])
    b.pair('front-fog-lamp-bolt', bolt(c, way), c - way * 42 + (17, 62, 0), out=[0, 0, -0.05])
