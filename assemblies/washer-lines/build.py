"""
The washers' lines of a Prius Plus (ZVW40): hoses from both pumps to the nozzles, their joints, the valve in the hood, rubbers, clips, and the rain sensor.

    blender/make.sh washer-lines

All in the car's millimeters: x to its left, y up, z to the front. The ways are in plan.py, found by blender/room.py. What's on the hood and the tailgate
hangs on them (joins.json), with a bending piece at each hinge.
"""
import json
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
sys.path.insert(0, os.path.join(HERE, '../body'))
import bay  # noqa: E402
import details as D  # noqa: E402
import numpy as np  # noqa: E402
import shape  # noqa: E402
from bay import hose, part, pillow, rod, toward  # noqa: E402
from kit import Geo, begin, carve, fillet, finish, flex, lathe, loft, node, rect, revolve, size, slab, spline  # noqa: E402

V = Vector
with open(os.path.join(HERE, 'routes.json')) as file:
    WAY = {name.removeprefix('washer-hose-'): [V(p) for p in one['line']] for name, one in json.load(file).items()}

THICK = size({'wide': (9.6, 5.9), 'thin': (7, 3.9)}, 'guessed', "hoses: outer and inner width. Toyota's numbers for the pumps' hoses are 90099-62…, and for the others 90099-33…, which may be tenths of a millimeter inside")
PIPE = {'wide': (6.5, 3.8), 'thin': (4.6, 2.5)}
WIDE = ('front-1', 'rear-1', 'rear-2')
PUMP = {'front-1': V((-589.6, 366, 1873)), 'rear-1': V((-633.6, 361, 1878))}  # where their pipes end (assemblies/bay-electrics-and-fluids)
DOWN = V((0.2, -1, -0.1)).normalized()
HOOD, GATE = V((0, 1008, 1276)), V((0, 1481, -1826))  # the hinges' axes, by assemblies/body


def kind(name):
    return 'wide' if name in WIDE else 'thin'


def even(line, step=16):
    """The way without its steps: the grid's corners rounded off, and both ends straight for as long as a pipe is in them."""
    # The planner's first step is from the place that was asked for to its grid, which makes a hook.
    points = [line[0].copy(), *[p.copy() for p in line[1:-1] if (p - line[0]).length > 14 and (p - line[-1]).length > 14], line[-1].copy()]
    for _ in range(3):
        points = [points[0], *[(a + b * 2 + c) / 4 for a, b, c in zip(points, points[1:], points[2:])], points[-1]]
    points = [V(p) for p in spline(points, step)]
    a, b = (points[2] - points[0]).normalized(), (points[-1] - points[-3]).normalized()
    inner = [p for p in points if (p - points[0]).length > 20 and (p - points[-1]).length > 20]
    return [points[0], points[0] + a * 6, points[0] + a * 12, *inner, points[-1] - b * 12, points[-1] - b * 6, points[-1]]


LINE = {name: even(way) for name, way in WAY.items()}
for _name, _tip in PUMP.items():
    LINE[_name] = [_tip - DOWN * 17, _tip - DOWN * 6, _tip + DOWN * 4, *LINE[_name][1:]]


INSIDE = {}  # the middle of each way through a joint or nozzle, from the hose's end inward


# At a hinge both hoses look at each other, so that the piece between them bends in one soft curve.
for _a, _b in (('front-2', 'front-3'), ('rear-5', 'rear-6')):
    _p, _q = LINE[_a][-1], LINE[_b][0]
    _way = (_q - _p).normalized()
    LINE[_a] = [*[p for p in LINE[_a][:-3] if (p - _p).length > 40], _p - _way * 12, _p - _way * 6, _p]
    LINE[_b] = [_q, _q + _way * 6, _q + _way * 12, *[p for p in LINE[_b][3:] if (p - _q).length > 34]]


# The pillar's hose ends just inside the tailgate, at an elbow, 90 mm behind the hinge.
_line = [V(p) for p in spline(LINE['rear-6'], 8)]
LINE['rear-6-start'], LINE['rear-6'] = _line[:12], _line[13:]


def ways(name):
    """Which way a hose looks out of its two ends."""
    line = LINE[name]
    return (line[0] - line[1]).normalized(), (line[-1] - line[-2]).normalized()


def piece(name):
    outer, inner = THICK[kind(name)]
    return hose(Geo(), LINE[name], outer, (outer - inner) / 2, 'rubber', 6, 12)


def fitting(ends, more=lambda middle: []):
    """A plastic joint between hoses: a pipe with a barb in each, as `(place, way out of the hose, kind)`, that meet in a thicker middle."""
    g = Geo()
    middle = sum((p + way * 3 for p, way, _ in ends), V((0, 0, 0))) / len(ends)
    solids, bores = more(middle), []
    for p, way, what in ends:
        outer, bore = PIPE[what]
        line = [p - way * 11, p - way * 4, p + way * 3, middle]
        INSIDE[tuple(round(v, 2) for v in p)] = [q for q in spline(line, 3)]
        solids.append(rod(line, outer, 3, 16))
        bores.append(rod(line, bore, 3, 12, 0.6))
        solids.append(revolve(Geo(), 'plastic-black', [(0, -10), (outer / 2 - 0.3, -10), (outer / 2 + 0.7, -7), (outer / 2, -6.6), (0, -6.6)], toward(p, way), 16))
        solids.append(revolve(Geo(), 'plastic-black', [(0, 0.6), (outer / 2 + 1.7, 0.6), (outer / 2 + 1.7, 2.2), (0, 2.2)], toward(p, way), 16))
    big = max(PIPE[what][0] for *_, what in ends) / 2 + 1.1
    ball = [(0.0, -big), *[(big * math.sin(t), -big * math.cos(t)) for t in (math.pi * k / 10 for k in range(1, 10))], (0.0, big)]
    solids.append(revolve(Geo(), 'plastic-black', ball, Matrix.Translation(middle), 20))
    bores.append(revolve(Geo(), 'plastic-black', [(r * 0.45, z * 0.45) for r, z in ball], Matrix.Translation(middle), 16))
    carve(g, 'plastic-black', solids, bores)
    return D.has(g, 'pipe', 'molding', 'clamps'), middle


def between(a, b):
    return fitting([(LINE[a][-1], ways(a)[1], kind(a)), (LINE[b][0], ways(b)[0], kind(b))])


def valve():
    """Where the hood's hose splits: a valve that lets water through only under pressure, so that the hoses stay full and don't drip."""
    ends = [(LINE['front-4'][-1], ways('front-4')[1], 'thin'), (LINE['front-5'][0], ways('front-5')[0], 'thin'), (LINE['front-6'][0], ways('front-6')[0], 'thin')]
    way = ends[0][1]
    # Its round housing with a flat lid, around the fitting's middle.
    g, middle = fitting(ends, lambda middle: [revolve(Geo(), 'plastic-black', [(0, -5), (8, -5), (8.6, -4.2), (8.6, 3), (9.4, 3.4), (9.4, 5), (0, 5)], toward(middle, way), 28)])
    D.rib(g, 'plastic-black', toward(middle + way * 5, way), (-7, 6), (7, 6), 1.4, 1.2)
    return D.has(g, 'molding', 'ribs'), middle


AIM = size(17, 'guessed', "how many degrees up the front jets leave. A photo of this car shows the heads' direction within 8 degrees. Lower, more than a fifth of a fan hits the resting wipers, and higher, more of the passenger's lands above that wiper's reach. Toyota has the nozzle for 2 degrees more and 2 less")


def nozzle(name):
    """
    A front nozzle, by a photo of this car's open hood and the drawing's side view: a plate below the hood's inner sheet, a flat head that reaches out
    from it to the rear, right below the hood's edge, and a pipe that goes up through the sheet to the hose. Its slot makes a fan.
    """
    g = Geo()
    end, way = LINE[name][-1], ways(name)[1]
    up, out = math.sin(math.radians(AIM)), -math.cos(math.radians(AIM))
    out, side = V((0, up, out)), V((1, 0, 0))
    # On the lower side of the hood's inner sheet, which goes along with the skin.
    seat = V(((end + way * 21).x, 1030.4 + float(shape.hood(np.array([[366.0, 1460.0]]))[0][0][1]) - 1047.1, 1460))
    here = bay.axes(side, out.cross(side), out, seat + V((math.copysign(8, -seat.x), -5.6, 1)))  # both photos of a head show it nearer to the car's middle than its plate
    flat = bay.axes(side, V((0, 0.13, -0.99)).normalized(), side.cross(V((0, 0.13, -0.99))).normalized(), seat)
    high = 1 if flat.to_3x3().col[2].y > 0 else -1
    plate = pillow(Geo(), 'plastic-black', flat, fillet([(-14, -8), (14, -8), (14, 7), (-14, 7)], 2, 3), *sorted((-0.3 * high, -3 * high)), 0.6, 0.6)
    head = pillow(Geo(), 'plastic-black', here, fillet([(-8.5, -3.6), (8.5, -3.6), (8.5, 3.6), (-8.5, 3.6)], 1.2, 3), -8, 20, 0.8, 1.2)
    top = here @ V((0, 0, -1))
    line = [end - way * 11, end - way * 4, end + way * 4, V((seat.x, end.y, seat.z)) - way * 4, V((seat.x, end.y - 3.5, seat.z)), top.lerp(V((seat.x, end.y, seat.z)), 0.3), top]
    INSIDE[tuple(round(v, 2) for v in end)] = [*spline(line, 3), here @ V((0, 0, 18)), here @ V((0, 0, 28))]
    room = pillow(Geo(), 'plastic-black', here, rect(-6, 6, -2, 2, 1, 2), -4, 15, 0.5, 0.5)
    # A sunk window in the head's front, and the slot itself: 1.5 mm² is what makes a jet of what such a pump gives.
    window = pillow(Geo(), 'plastic-black', here, rect(-5.5, 5.5, -1.7, 1.7, 0.4, 2), 18.4, 21, 0.1)
    slit = pillow(Geo(), 'plastic-black', here, rect(-1.5, 1.5, -0.25, 0.25, 0.1, 1), 14, 19, 0.05)
    carve(g, 'plastic-black', [plate, head, rod(line, PIPE['thin'][0], 3, 16)], [rod(line, PIPE['thin'][1], 3, 12, 0.6), room, window, slit])
    # Two springy legs that snap into the sheet. They break when one pulls it out: the catalog says that it isn't used twice.
    for x in (-10.5, 10.5):
        leg = Geo()
        slab(leg, 'plastic-black', fillet([(-1.8, -0.5), (1.8, -0.5), (1.8, 4), (0, 6), (-1.8, 4)], [0, 0, 1, 1, 1], 2), 1.4, Matrix.Identity(4), (), 0.2)
        g.put(leg, seat_up(flat, high) @ Matrix.Translation((x, 0, 0)))
    return D.has(g, 'molding', 'clips')


def seat_up(flat, high):
    """The seat's frame with y away from the plate, into the hood."""
    x, y, z = flat.to_3x3().col
    return bay.axes(x, z * high, x.cross(z * high), flat.translation)


def rear_nozzle():
    """The rear one comes down through the spoiler, and sprays onto the glass below."""
    g = Geo()
    end, way = LINE['rear-7'][-1], ways('rear-7')[1]
    foot = V((83.5, 1434.4, -1985.6))  # below the floor of the notch in the spoiler's lower panel: `nozzle` in assemblies/body/body_spoiler.py
    line = [end - way * 11, end - way * 4, end + way * 2, foot + V((0, 17, 0))]
    down = toward(foot, (0, -1, 0), (1, 0, 0))
    solids = [rod(line, PIPE['thin'][0], 3, 16), revolve(Geo(), 'plastic-black', [(0, -21), (4.6, -21), (4.6, 0), (9.5, 0), (9, 2.4), (6, 5), (0, 5)], down, 28)]
    jet = V((0, -0.93, 0.37)).normalized()
    start = foot + V((0, 1, 0))
    INSIDE[tuple(round(v, 2) for v in end)] = [*spline(line, 3), start, start + jet * 9, start + jet * 18]
    cuts = [rod(line, PIPE['thin'][1], 3, 12, 0.6), revolve(Geo(), 'plastic-black', [(0, -19), (2.2, -19), (2.2, 1), (0, 1)], down, 16), rod([start, start + jet * 6, start + jet * 14], 1.7, 3, 10)]
    carve(g, 'plastic-black', solids, cuts)
    # The rubber that seals the hole in the spoiler.
    revolve(g, 'rubber', [(4.6, -5), (8.6, -5), (8.6, -3.6), (6.6, -3.2), (6.6, -0.6), (9, -0.3), (9, 0), (4.6, 0)], down, 28)
    return D.has(g, 'molding', 'clips')


def at_length(line, s):
    """A place along a line, and which way it goes there."""
    gone = 0
    for a, b in zip(line, line[1:]):
        long = (b - a).length
        if gone + long >= s:
            return a.lerp(b, (s - gone) / long), (b - a).normalized()
        gone += long
    return line[-1], (line[-1] - line[-2]).normalized()


def holder(name, share, look, tongues):
    """A clip: a snap ring around the hose, and a fir-tree pin that goes into a hole of the sheet, on the side that `look` says."""
    g = Geo()
    line = LINE[name]
    p, way = at_length(line, share * sum((b - a).length for a, b in zip(line, line[1:])))
    outer = THICK[kind(name)][0] / 2
    up = V(look)
    up = (up - way * up.dot(way)).normalized()
    side = way.cross(up)
    revolve(g, 'plastic-black', [(outer, -4), (outer + 1.5, -4), (outer + 1.5, 4), (outer, 4)], bay.axes(side, up, side.cross(up), p), 20, start=-215, end=35)
    pin = toward(p + up * (outer + 1.2), up)
    lathe(g, 'plastic-black', [(6.4, 0), (6.4, 1), (2, 1.6), (2, 3), (3, 3.6), (1.9, 5), (2.8, 5.6), (1.7, 7), (2.4, 7.6), (0.8, 9.4)], pin, 14)
    for k in range(tongues):
        tongue = Geo()
        slab(tongue, 'plastic-black', fillet([(-3.4, 4), (3.4, 4), (3.4, 26), (-3.4, 26)], [0, 0, 3, 3], 3), 1, Matrix.Identity(4), (), 0.2)
        g.put(tongue, pin @ Matrix.Rotation(math.pi * k, 4, 'Z'))
    return D.has(g, 'clips', 'molding'), p


def rubber_ring(name, s, wide, folds=1):
    """A grommet around a hose where it goes through a sheet, with `folds` when the hose moves there."""
    g = Geo()
    p, way = at_length(LINE[name], s)
    inner = THICK[kind(name)][0] / 2 - 0.2
    out = [(inner, -8), (wide * 0.6, -8)]
    for k in range(folds):
        out += [(wide, -7 + 5 * k), (wide, -5 + 5 * k), (wide * 0.72, -4 + 5 * k), (wide * 0.72, -3 + 5 * k)]
    end = 5 * (folds - 1)
    revolve(g, 'rubber', [*out, (wide * 1.05, -2 + end), (wide * 0.8, 3 + end), (inner + 1.6, 9 + end), (inner, 9 + end)], toward(p, way), 28)
    return D.has(g, 'molding'), p


SENSOR = size(((-95, 1393.6, 640), (0.145, -0.901, -0.408)), 'guessed', "the rain sensor: on the glass beside the camera's cover, where the wipers sweep. The windshield's black field reaches out to the car's right there in a photo of this car, and that fits a sensor (assemblies/glass). ± 20")


def rain_sensor():
    g, tape, cover = Geo(), Geo(), Geo()
    at, way = SENSOR
    on_glass = shape.rides(shape.glass, (at[0], at[2] - 65), ((-95, 1399.6, 640), (-0.1468, 0.905, 0.3994)))
    at, way = on_glass @ V(at), on_glass.to_3x3() @ V(way)
    here = toward(V(at), way, (1, 0, 0))
    slab(tape, 'glass-clear', rect(-15, 15, -11, 11, 5, 4), 1, here, (), 0.2)
    D.body(g, 'plastic-black', here @ Matrix.Translation((0, 0, 1.2)), rect(-17, 17, -14, 14, 6, 4), 0, 11, 2, 0.6, 2)
    D.plug(g, here @ V((0, -14, 7)), here.to_3x3() @ V((0, -1, 0)), way, 13, 8, 14, 'plastic-white', ways=3, wire=1.4, tail=12)
    D.label(g, here @ Matrix.Translation((0, 3, 12.25)), 'unread-tag', 20)
    ring = lambda by, z: [here @ V((p.x, p.y, z)) for p in rect(-21 + by, 21 - by, -34 + by, 18 - by, 7 - by / 2, 4)]
    loft(cover, 'plastic-black-grained', [ring(0, 1), ring(0.6, 8), ring(3, 14), ring(6, 16.6), ring(6.5, 15), ring(4.6, 13), ring(2.2, 8), ring(1.6, 1), ring(0, 1)], (False, False))
    loft(cover, 'plastic-black-grained', [ring(5.8, 15), ring(5.8, 16.6)])
    return D.has(g, 'molding', 'plug', 'sticker', 'bosses'), tape, D.has(cover, 'molding', 'clips', 'parting-line'), V(at)


MEANT = [
    ('washer-hose-', 'washer-joint-'), ('washer-hose-', 'washer-elbow-'), ('washer-hose-', 'washer-valve'), ('washer-hose-front-5', 'washer-nozzle-right'), ('washer-hose-front-7', 'washer-nozzle-left'), ('washer-hose-rear-7', 'washer-nozzle-rear'), ('washer-hose-', 'washer-hose-front-bend'), ('washer-hose-', 'washer-hose-rear-bend'), ('washer-hose-', 'washer-clip-'), ('washer-hose-', 'washer-rubber-'),
    ('rain-sensor', 'rain-sensor'), ('washer-joint-', 'washer-rubber-'),
]


def build():
    begin((0, 0, 0))
    root, hood, gate = 'washer-lines', 'washer-lines-on-hood', 'washer-lines-on-tailgate'
    node(root)
    part(hood, root, HOOD)
    part(gate, root, GATE)
    on = lambda name: hood if name in ('front-3', 'front-4', 'front-5', 'front-6', 'front-7') else gate if name in ('rear-6-start', 'rear-6', 'rear-7') else root
    for name in list(LINE):
        part(f'washer-hose-{name}', on(name), LINE[name][len(LINE[name]) // 2], piece(name), out=[0, 0.03, 0])
    # The two that bend at the hinges.
    for name, a, b, holds in (('front-bend', 'front-2', 'front-3', hood), ('rear-bend', 'rear-5', 'rear-6-start', gate)):
        p, q, u, w = LINE[a][-1], LINE[b][0], ways(a)[1], ways(b)[0]
        long = (q - p).length * 0.4
        outer, inner = THICK['thin']
        g = hose(Geo(), [p - u * 0.8, p + u * long * 0.5, p + u * long, q + w * long, q + w * long * 0.5, q - w * 0.8], outer + 0.06, (outer - inner) / 2, 'rubber', 5, 12)
        LINE[name] = [p, p + u * long * 0.5, p + u * long, q + w * long, q + w * long * 0.5, q]
        flex(f'washer-hose-{name}', root, Geo().put(g, bay.BAY), [root, holds], bay.BAY @ p, bay.BAY @ q)
    for name, a, b in (('washer-joint-front', 'front-1', 'front-2'), ('washer-elbow-front-right', 'front-3', 'front-4'), ('washer-elbow-front-left', 'front-6', 'front-7'), ('washer-joint-rear-1', 'rear-1', 'rear-2'), ('washer-joint-rear-2', 'rear-2', 'rear-3'), ('washer-elbow-rear', 'rear-6-start', 'rear-6'), ('washer-joint-rear-5', 'rear-6', 'rear-7')):
        g, p = between(a, b)
        part(name, on(b), p, g, out=[0, 0.06, 0])
    # Between the sill's hose and the pillar's there's a piece of 40 mm with a joint at each end.
    a, b = LINE['rear-3'][-1], LINE['rear-5'][0]
    way = (b - a).normalized()
    LINE['rear-4'] = [a.lerp(b, 0.5) - way * 20 + way * 10 * k for k in range(5)]
    part('washer-hose-rear-4', root, LINE['rear-4'][2], piece('rear-4'), out=[0, 0.03, 0])
    for name, one, two in (('washer-joint-rear-3', 'rear-3', 'rear-4'), ('washer-joint-rear-4', 'rear-4', 'rear-5')):
        g, p = between(one, two)
        part(name, root, p, g, out=[0, 0.06, 0])
    g, p = valve()
    part('washer-valve', hood, p, g, out=[0, -0.06, 0])
    for name, one in (('washer-nozzle-right', 'front-5'), ('washer-nozzle-left', 'front-7')):
        part(name, hood, LINE[one][-1], nozzle(one), out=[0, -0.05, -0.06])
    part('washer-nozzle-rear', gate, LINE['rear-7'][-1], rear_nozzle(), out=[0, -0.06, 0])
    clips = [('hood-1', 'front-4', 0.15, (0, 1, 0), 1), ('hood-2', 'front-6', 0.1, (0, 1, 0), 1), ('hood-3', 'front-6', 0.8, (0, 1, 0), 1), ('hood-4', 'front-6', 0.45, (0, 1, 0), 2), ('hood-5', 'front-4', 0.6, (0, 1, 0), 1), ('hood-6', 'front-3', 0.1, (0, 1, 0), 0),
             ('cowl', 'rear-2', 0.8, (-1, 0, 0), 1), ('pillar-1', 'rear-5', 0.62, (-1, 0, 0), 2), ('pillar-2', 'rear-5', 0.86, (0, 1, 0), 1), ('gate-1', 'rear-6', 0.45, (0, -1, 0), 1), ('gate-2', 'rear-6', 0.72, (0, -1, 0), 1)]  # fmt: skip
    for name, one, share, look, tongues in clips:
        g, p = holder(one, share, look, tongues)
        part(f'washer-clip-{name}', on(one), p, g, out=[0, 0.03, 0])
    for name, one, s, wide, folds in (('cowl', 'rear-3', 26, 13, 1), ('gate', 'rear-6', 280, 9, 3)):
        g, p = rubber_ring(one, s, wide, folds)
        part(f'washer-rubber-{name}', on(one), p, g, out=[0, 0.04, 0])
    g, tape, cover, p = rain_sensor()
    part('rain-sensor', root, p, g, out=[0, -0.05, -0.03])
    part('rain-sensor-tape', root, p, tape, out=[0, -0.02, 0])
    part('rain-sensor-cover', root, p, cover, out=[0, -0.1, -0.06])


def chain(names):
    """The middle of the whole way that water takes, for the test: along each hose, and through what joins it to the next."""
    out = []
    for k, name in enumerate(names):
        line = spline(LINE[name], 6)
        a, b = (INSIDE.get(tuple(round(v, 2) for v in p)) for p in (line[0], line[-1]))
        if k and a:
            out += a[::-1]
        out += [p for p in line if (p - line[0]).length > (11 if k and a else 0) and (p - line[-1]).length > (11 if b else 0)]
        if b:
            out += b
    return [[round(v, 2) for v in p] for p in out]


if __name__ == '__main__':
    with bay.in_car():
        build()
    way_in = ('front-1', 'front-2', 'front-bend', 'front-3', 'front-4')
    with open(os.path.join(HERE, 'ways.json'), 'w') as to:
        json.dump({'right nozzle': chain([*way_in, 'front-5']), 'left nozzle': chain([*way_in, 'front-6', 'front-7']), 'rear nozzle': chain(['rear-1', 'rear-2', 'rear-3', 'rear-4', 'rear-5', 'rear-bend', 'rear-6-start', 'rear-6', 'rear-7'])}, to)
    finish(os.path.join(HERE, 'washer-lines.glb'))
