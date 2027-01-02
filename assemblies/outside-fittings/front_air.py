"""
What leads the air behind the front bumper, and what holds the bumper's corners: the tray behind the lower grille with a wall at each end, the walls beside the radiators,
the ducts that close the bumper's corners before the wheels, the crash boxes behind the beam, and the brackets around them.

The walls beside the radiators are off photos of used ones (53294-47030 and 53293-47040, the numbers next to this car's): their notch fits around the bumper's beam, and
that gives both their scale and their place. All else is the catalog's drawing 523052W, by eye. In the car's millimeters: left, up, front.
"""
import math

import numpy as np

import bay
import details as D
import field as F
from kit import Geo, Matrix, Vector, box, circle, fillet, frame, loft, rect, size, slab
from shape import L, at, on, ring

V = Vector
BLACK, GRAIN, FOAM, STEEL = 'plastic-black', 'plastic-black-grained', 'foam', 'steel-galvanized'
WALL_X = size(421, 'guessed', 'how far left the walls beside the radiators stand: beside the condenser and its dryer')
NOTCH = size(1.05, 'measured', "mm per pixel of the photo of a used wall: its notch is as high as the bumper's beam with 4 mm around it, +- 5%. The notch itself is drawn 20 mm higher than the photo's, since our beam is")


def bump(d, wide, high, soft):
    """A ridge around a line: `d` is how far away points are."""
    return high * F.ramp(-d, -wide, -wide + soft)


# (up its length, to the front) in the photo's pixels, from the middle of its lower end.
OUTLINE = [(-6, -40), (7, 38), (70, 42), (144, 39), (177, 34), (180, 10), (185, -12), (200, -18), (258, -18), (272, -10), (276, 8), (284, 20), (321, 13), (401, 2), (396, -14), (357, -60), (328, -86), (294, -106), (262, -112), (240, -112), (222, -132), (200, -139), (178, -136), (160, -112), (153, -90)]


def spot(u, v):
    """The photo's place as (front, up) in the car."""
    return 2070.5 + (v + 17) * NOTCH, 455 + (u - 229) * NOTCH


def side_wall(b):
    line = np.array([spot(*p) for p in OUTLINE])
    channel = np.array([spot(*p) for p in ((16, -2), (100, -4), (178, -10))])
    lobe = np.array([spot(*p) for p in ((250, -90), (290, -86), (330, -62), (376, -14), (318, -4), (284, 4), (264, -14))])
    knob = np.array([spot(186, -58)])

    def height(q):
        h = 14 * F.ramp(-F.off(q, channel, closed=False), -26, -14)
        inside_ = F.within(q, lobe)
        h = np.maximum(h, np.where(inside_, 9 * F.ramp(F.off(q, lobe), 0, 9), 0))
        h = np.maximum(h, 10 * F.ramp(-np.linalg.norm(q - knob, axis=1), -34, -14))
        return h

    geo, flat = Geo(), Geo()
    F.plate(flat, GRAIN, line, height, 2.2, step=4.5)
    # The plate's own axes are across, height, along: here to the front, to the left, and up.
    turn = Matrix(((0, 1, 0, WALL_X), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1)))
    geo.put(flat, turn)
    here = Matrix(((0, 0, 1, WALL_X), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))
    # Foam along its rear edge and its lower half's rear, pressed against the support and the radiators.

    def strip(points, wide, thick, x):
        p = [V((x, spot(*q)[1], spot(*q)[0])) for q in points]
        fine = [q[0] if isinstance(q, tuple) else q for q in D.along(p, 14)]
        rows = []
        for i, c in enumerate(fine):
            d = (fine[min(i + 1, len(fine) - 1)] - fine[max(i - 1, 0)]).normalized()
            n = V((1, 0, 0)).cross(d) * wide / 2
            rows.append([c + n + V((-thick / 2, 0, 0)), c + n + V((thick / 2, 0, 0)), c - n + V((thick / 2, 0, 0)), c - n + V((-thick / 2, 0, 0))])
        loft(geo, FOAM, rows)
    strip(((398, -10), (357, -60), (328, -86), (294, -106), (262, -112), (240, -112), (222, -132), (200, -139), (178, -136), (160, -112)), 8, 12, WALL_X + 1)
    strip(((150, -96), (75, -72), (-4, -46)), 16, 7, WALL_X - 1)
    # Ribs between channel and edge, a clip to the beam above and below the notch, and a holder for a wire.
    for u in (40, 80, 120, 160):
        (z0, y), (z1, y1) = spot(u, 14), spot(u, 36)
        D.rib(geo, GRAIN, here, (z0, y), (z1, y1), 8, 2, 1)
    for u in (290, 316, 342):
        (z0, y), (z1, y1) = spot(u, -70), spot(u, -6)
        D.rib(geo, GRAIN, here, (z0, y), (z1, y1), 6, 2, 8)
    for u, v in ((172, 32), (284, 20)):
        z, y = spot(u, v)
        D.clip(geo, BLACK, bay.toward((WALL_X + 3, y, z - 6), (0, 0, 1)), 0, 0, 8, 12)
    b.put('radiator-side-deflector', D.has(geo, 'molding', 'ribs', 'clips'), (WALL_X, 420, 2060), out=(0.12, 0, 0.05))


def tray(b):
    """53113: from the lower grille back to the condenser's foot: a floor with ribs, and a wall at each end that turns in to the wall beside the radiators."""
    fore = lambda x: 2238 - 0.000185 * x * x
    xs = np.linspace(-468, 468, 49)
    line = np.array([*((x, fore(x)) for x in xs), *((x, 2084) for x in xs[::-3])])

    def floor(q):
        y = 235 + (q[:, 1] - 2084) * 0.2
        rib = np.abs((q[:, 0] + 468) % 78 - 39)
        # Ribs run with the air, and a step across keeps water from the road out.
        return y + 5 * F.ramp(-rib, -15, -4) * F.ramp(q[:, 1], 2092, 2104) * F.ramp(fore(q[:, 0]) - q[:, 1], 6, 20) - 6 * F.ramp(-np.abs(q[:, 1] - 2150), -14, -4)

    geo = Geo()
    F.plate(geo, BLACK, line, floor, 2.2, step=4.5)
    for s in (1, -1):
        # The wall at its end, seen from above, and its upper edge, which lies below the beam.
        path = [(471, fore(471) - 2), (471, 2150), (436, 2122), (434, 2086)]
        inner = [(x - 2.2, z) for x, z in path]
        rows = [[V((s * x, y, z)) for x, z in [*path, *inner[::-1]]] for y in (236, 250, 300, 350, 400)]
        loft(geo, BLACK, rows if s > 0 else [row[::-1] for row in rows])
        top = [(471, fore(471) - 2), (471, 2150), (436, 2122), (434, 2086), (452, 2086), (454, 2116), (484, 2142), (484, 2160)]
        slab(geo, BLACK, [V((s * x, z)) for x, z in top], 2.2, Matrix(((1, 0, 0, 0), (0, 0, 1, 399), (0, 1, 0, 0), (0, 0, 0, 1))), (), 0.3)
        for y in (280, 330, 372):
            box(geo, BLACK, *sorted((s * 471, s * 477)), y - 1, y + 1, 2146, fore(471) - 30, 0.3)
        D.boss(geo, BLACK, bay.toward((s * 446, 340, 2126), (s * 0.6, 0, -0.8)), 0, 0, 9, 4)
    for x in (-390, -234, -78, 78, 234, 390):
        D.clip(geo, BLACK, bay.toward((x, 235 + (fore(x) - 2084) * 0.2 - 3, fore(x) - 14), (0, -1, 0)), 0, 0, 10, 12)
    b.put('front-air-frame', D.has(geo, 'molding', 'ribs', 'clips'), (0, 250, 2150), out=(0, 0, 0.3))


def corner_ducts(b):
    """52821: a broad T that closes the bumper's corner before the wheel: its arm reaches in to the headlamp's foot, its stem goes down along the bumper's side."""
    edge = lambda y, z: float(ring(at(z, y)[None])[0][0][0]) - 7
    front = lambda x: 1816 + (860 - x) * 0.17
    outer = [(edge(y, front(850)), y) for y in np.linspace(236, 606, 14)]
    line = np.array([*outer, (760, 612), (640, 606), (604, 592), (600, 520), (616, 500), (690, 484), (724, 452), (734, 400), (738, 300), (744, 236)])

    def height(q):
        x, y = q.T
        h = front(x)
        # A deep field in the arm, two upright ones in the stem, and an edge all around.
        arm = np.array([(628, 516), (636, 590), (800, 592), (806, 520)])
        stem = np.array([(752, 262), (750, 470), (782, 476), (784, 262)])
        side = np.array([(800, 262), (798, 476), (826, 478), (828, 262)])
        for one, deep in ((arm, 14), (stem, 12), (side, 12)):
            h = h + np.where(F.within(q, one), deep * F.ramp(F.off(q, one), 0, 12), 0)
        return -(h + 7 * F.ramp(-F.off(q, line), -7, -1))

    geo, flat = Geo(), Geo()
    F.plate(flat, BLACK, line, height, 2.2, step=4.5)
    geo.put(flat, Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1))))
    z = lambda x: front(x)
    for x, y0, y1 in ((680, 520, 588), (740, 520, 588), (766, 290, 460), (812, 290, 460)):
        box(geo, BLACK, x - 1, x + 1, y0, y1, z(x) + 8, z(x) + 24, 0.4)
    spots = [(790, 560), (842, 330)]
    b.put('front-air-duct', D.has(geo, 'molding', 'ribs', 'clips'), (780, 440, z(780)), out=(0.15, 0, 0.1))
    b.many('front-air-duct-clip', b.rivet, b.both([((x, y, z(x) - 3.4 + (0 if x > 800 else 14)), (0, 0, -1)) for x, y in spots]))


def crash_box(b, beam):
    """57013: a box of thin sheet with beads across it. They start the folds, so that it crushes evenly and takes the push."""
    geo = Geo()
    x0, x1, y0, y1, a, e = 452, 530, 413, 497, 2006.5, beam(491) - 34
    rows = []
    n = 25
    for z in np.linspace(a, e, n):
        s = (z - a) / (e - a)
        dent = 3.6 * max(0, math.sin(s * math.pi * 7)) if 0.08 < s < 0.94 else 0
        rows.append([V((x, y, z)) for x, y in rect(x0 + dent, x1 - dent, y0 + dent * 0.5, y1 - dent * 0.5, 9, 3)])
    inner = [[V((491 + (p.x - 491) * 0.955, 455 + (p.y - 455) * 0.955, p.z)) for p in row] for row in rows]
    loft(geo, 'paint-black', [*rows, *inner[::-1], rows[0]], (False, False))
    slab(geo, 'paint-black', rect(434, 548, 404, 506, 8, 3), 3, Matrix.Translation((0, 0, 2003)), (), 0.5)
    for x, y in ((441, 413), (541, 413), (441, 497), (541, 497)):
        D.bolt(geo, V((x, y, 2006)), V((0, 0, 1)), 8)
    for z in (a + 14, a + 40):
        D.spot_welds(geo, [V((x0 - 0.2, 455, z))], V((-1, 0, 0)), 1.6, 'paint-black')
    b.put('front-beam-foot', D.has(geo, 'pressing', 'beads', 'holes', 'bolt'), (491, 455, 2005), out=(0, 0, 0.2))


def bracket_wings(geo, p, n):
    """52115: the bracket at the upper end of the bumper's edge: a shelf with ribs and three holes, which is screwed to the fender's edge below the headlamp."""
    a, b_ = p[0], p[min(len(p) - 1, 9)]
    if a[1] < p[-1][1]:
        a, b_ = p[-1], p[-min(len(p), 10)]
    along = V(b_ - a)
    long = along.length
    along.normalize()
    inward = -V(n[0])
    inward = (inward - along * inward.dot(along)).normalized()
    here = frame(V(a) + inward * 24, along, inward)
    slab(geo, BLACK, fillet([(0, 0), (long, 0), (long * 0.86, 20), (long * 0.4, 42), (8, 46), (0, 38)], 5, 3), 2.4, here, [circle(18, 30, 3.4, 14), circle(long * 0.42, 24, 6, 16), circle(long * 0.72, 12, 3.4, 14)], 0.4)
    for s in (0.1, 0.3, 0.55, 0.8):
        D.rib(geo, BLACK, here, (long * s, 1), (long * s, 14 + 14 * (1 - s)), 11, 2, 1)
    return geo
