"""
The rear wiper of a Prius Plus (ZVW40): the motor behind the tailgate's lining, its shaft through a rubber in the window, the arm, and the blade.

    blender/make.sh rear-wiper

Drawn in the wiper's own axes, seen from behind the car: u to the car's right, v up along the glass, w out along the shaft, all from where the shaft
comes through the glass. `glass.json` says where that is, and what the glass below the blade is like (glass.mjs).
"""
import json
import importlib.util
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
import bay  # noqa: E402
import details as D  # noqa: E402
from bay import part, pillow, toward  # noqa: E402
from kit import Geo, Press, begin, box, cast, circle, fillet, finish, flex, lathe, loft, node, rect, revolve, sheet, size, slab, tube  # noqa: E402

V = Vector
with open(os.path.join(HERE, 'glass.json')) as file:
    ONE = json.load(file)
_out = V(ONE['out']).normalized()
_right = _out.cross(V((-1, 0, 0))).cross(_out).normalized()
OWN = bay.axes(_right, _out.cross(_right), _out, V(ONE['hole']))
I = Matrix.Identity(4)

FEET = size(((-52, -37), (46, -80), (152, 23)), 'measured', "the motor's three rubber feet, from the shaft: u and v. Off three sellers' photos by eye, with the rubbers as 20 mm: ± 10")
DEEP = size((-46, -74), 'guessed', "the gear housing's front and rear, seen from the glass: what the shaft's length in the photos leaves")
TILT = size(140, 'guessed', 'how far it sweeps')


def spot_on(one, x, y, z):
    """A place of the blade at rest: `x` from its hook outward, `y` to its lower side, `z` over the glass that's below it."""
    c, m, near, far = one['rest']
    way = V(one['slope']).normalized()
    side = V((way.y, -way.x))
    return V((*(V(one['hook']) + way * x + side * y), c + m * x + (near if x < 0 else far) * x * x + z))


def pulled(geo, mat, x0, x1, section, step=12):
    """What `section(x)` gives as (y, z), drawn along the blade."""
    n = max(2, int(abs(x1 - x0) / step))
    return loft(geo, mat, [[spot_on(ONE, x, y, z) for y, z in section(x)] for x in (x0 + (x1 - x0) * k / n for k in range(n + 1))])


def gears():
    """The die-cast housing: a worm turns a wheel inside, and a sector makes to and fro out of it. So the arm needs no rods."""
    g = Geo()
    front, rear = DEEP
    outline = fillet([(-24, -8), (-14, 22), (16, 22), (46, 14), (58, -4), (56, -44), (36, -62), (8, -56), (-18, -36)], [14, 16, 12, 10, 8, 10, 16, 16, 14], 4)
    shapes = [pillow(Geo(), 'aluminum-cast', I, outline, rear, front - 2, 3, 0, 1)]
    shapes.append(revolve(Geo(), 'aluminum-cast', [(0, rear + 4), (15, rear + 4), (13.5, front + 6), (12.5, front + 14), (9, front + 17), (8.6, -13), (7.8, -11), (0, -11)], I, 32))
    middle = Matrix.Translation((26, -20, 0))
    shapes.append(revolve(Geo(), 'aluminum-cast', [(0, rear + 6), (30, rear + 6), (28, front - 1), (0, front - 1)], middle, 36))
    cast(g, 'aluminum-cast', shapes, 5200, (), 1.4)
    # The star of ribs over the wheel, and the screws around it.
    for k in range(6):
        D.rib(g, 'aluminum-cast', middle @ Matrix.Translation((0, 0, front - 1.6)) @ Matrix.Rotation(math.pi / 3 * k + 0.3, 4, 'Z'), (3, 0), (25, 0), 3.4, 3)
    lathe(g, 'steel-bare', [(4.4, front - 1), (4.4, front + 2), (3.4, front + 2.6)], middle, 14)
    for u, v in ((-14, -22), (14, 17), (47, 6), (30, -55)):
        lathe(g, 'aluminum-cast', [(5, rear + 4), (5, front), (4.2, front + 1)], Matrix.Translation((u, v, 0)), 14)
        lathe(g, 'steel-zinc-plated', [(3.2, front + 1), (3.2, front + 2.4), (2.4, front + 3)], Matrix.Translation((u, v, 0)), 10)
    # The motor itself: a flat steel can, held by a clip.
    lie = toward(V((56, -10, (front + rear) / 2 + 3)), (1, 0, 0), (0, 0, 1))
    ring = lambda z, by: [lie @ V((p.x, p.y, z)) for p in rect(-14 + by, 14 - by, -21 + by, 21 - by, 12 - by, 5)]
    loft(g, 'steel-zinc-plated', [ring(-4, 0), ring(48, 0), ring(51, 1.4), ring(52, 4)], (False, True))
    lathe(g, 'steel-zinc-plated', [(8, 51.5), (8, 57), (6.4, 58.6)], lie, 20)
    loft(g, 'aluminum-cast', [[lie @ V((p.x, p.y, z)) for p in rect(-16, 16, -24, 24, 12, 5)] for z in (-7, 0)])
    for y in (-26, 26):
        box(clip := Geo(), 'steel-bare', -10, 10, y - 1, y + 1, -9, 6, 0.4)
        g.put(clip, lie)
    # The black box with its circuit and socket: it stops the arm where it's parked.
    case = fillet([(52, -34), (112, -34), (112, -52), (98, -66), (52, -66)], [2, 2, 3, 3, 2], 2)
    D.body(g, 'plastic-black', I, case, rear + 5, front + 5, 1.6, 0.8, 1)
    D.seam_line(g, 'plastic-black', I, case, front - 6, 0.6, 1.2)
    sock = toward(V((74, -65, rear + 15)), (0, -1, 0), (1, 0, 0))
    for x0, x1, y0, y1 in ((-14, 14, -8, -6.4), (-14, 14, 6.4, 8), (-14, -12.4, -8, 8), (12.4, 14, -8, 8)):
        box(wall := Geo(), 'plastic-black', x0, x1, y0, y1, 0, 13, 0.3)
        g.put(wall, sock)
    for k in range(5):
        box(pin := Geo(), 'copper', -9 + 4.5 * k - 1, -9 + 4.5 * k + 1, -0.4, 0.4, 0, 9, 0)
        g.put(pin, sock)
    D.raised(g, 'plastic-black', Matrix.Translation((82, -50, front + 4.9)), '>PA66-GF30<', 4.4, 0.4)
    return D.has(g, 'casting', 'bolts', 'plug', 'letters', 'thread')


def carrier():
    """The pressed plate behind the housing, with three raised arms to its rubber feet."""
    g = Geo()
    rear = DEEP[1]
    (ax, ay), (bx, by), (cx, cy) = FEET
    line = [(ax - 17, ay - 14), (ax + 16, ay - 18), (-6, -58), (bx - 18, by + 6), (bx - 18, by - 16), (bx + 18, by - 16), (bx + 20, by + 10), (96, -44), (128, -14), (cx - 4, cy - 20), (cx + 17, cy - 12), (cx + 15, cy + 17), (cx - 16, cy + 17), (118, 16), (60, 22), (10, 28), (-26, 14), (ax - 16, ay + 16)]
    feet = [Press(circle(x, y, 19, 20), 15, 9) for x, y in FEET]
    beads = [Press(rect(20, 92, -34, -14, 9, 4), 3, 4), Press(rect(-10, 14, -34, -2, 8, 4), -2.6, 4)]
    sheet(g, 'steel-zinc-plated', fillet(line, [8, 6, 14, 10, 8, 8, 14, 20, 16, 8, 9, 9, 8, 12, 14, 14, 12, 8], 3), lambda u, v, h: V((u, v, rear - 1.6 + h)), [*feet, *beads], [circle(x, y, 6.5, 14) for x, y in FEET])
    for x, y in FEET:
        here = Matrix.Translation((x, y, rear + 13.4))
        revolve(g, 'rubber', [(3.6, -7), (10, -7), (10, -2), (6.4, -1.4), (6.4, 1.8), (10, 2.4), (10, 8), (8, 9.2), (3.6, 9.2)], here, 24)
        for k in range(8):
            D.rib(g, 'rubber', here @ Matrix.Translation((0, 0, 8.8)) @ Matrix.Rotation(math.pi / 4 * k, 4, 'Z'), (5, 0), (8.6, 0), 1, 1.6)
        D.bolt(g, V((x, y, rear + 6)), (0, 0, -1), 6)
    return D.has(g, 'pressing', 'bolts', 'holes')


def shaft():
    g = Geo()
    lathe(g, 'steel-bare', [(4, -34), (4, 4), (4.6, 4.2), (3.9, 14), (3, 14.4), (3, 21.4), (2.4, 22)], I, 24)
    return g


def grommet():
    """The rubber around the shaft: it seals the hole in the window, and keeps the shaft from touching the glass."""
    g = Geo()
    revolve(g, 'rubber', [(4.3, -16), (9.6, -16), (9.6, -8), (20, -7), (20, -4.6), (13, -4.2), (13, 0.2), (21, 0.4), (21, 1.8), (13, 4.6), (7, 5.4), (4.3, 5)], I, 40)
    return D.has(g, 'molding')


HINGE, HOOK = V(ONE['hinge']), V(ONE['hook'])
WAY = (HOOK - HINGE).normalized()
HIGH = 21  # the hinge's pin over the glass at the shaft


def head():
    """The arm's root on the shaft's teeth, below the cap."""
    g = Geo()
    revolve(g, 'paint-black', [(4.1, 7), (12, 7), (12, 13), (10, 14.4), (4.1, 14.4)], I, 28)
    ring = lambda x, w, low, high: [V((x, WAY.y * x / WAY.x + y, z)) for y, z in ((-w, low), (w, low), (w, high - 2), (w - 2, high), (-w + 2, high), (-w, high - 2))]
    loft(g, 'paint-black', [ring(-6, 9, 8, 14), ring(-24, 9.5, 9, 15), ring(-40, 9, 14, 23), ring(HINGE.x, 8.4, 16, 25)])
    return D.has(g, 'casting', 'holes')


def cap():
    """The lid over the nut: it's hinged on the arm, and has its slot for a screwdriver."""
    g = Geo()
    rows = lambda by, up: [[V((x, WAY.y * x / WAY.x + y * (w - by), 6.4 + z * (h - up))) for y, z in ((-1, 0), (-1, 0.55), (-0.82, 0.86), (-0.4, 1), (0.4, 1), (0.82, 0.86), (1, 0.55), (1, 0))] for x, w, h in ((21 - by, 9, 9), (18 - by, 14, 15), (6, 17.6, 21), (-20, 18, 24), (HINGE.x + 5, 17.4, 25))]
    outside, inside = rows(0, 0), rows(1.8, 1.8)
    loft(g, 'plastic-black', [*outside, *inside[::-1], outside[0]], (False, False))
    pillow(g, 'plastic-black', Matrix.Translation((0, 0, 0)), rect(17.4, 20.4, -8, 8, 1, 2), 6.6, 15, 1)
    return D.has(g, 'molding', 'clips', 'parting-line')


def nut():
    g = Geo()
    lathe(g, 'steel-zinc-plated', [(8, 14.4), (8, 15.8), (5.8, 16)], I, 20)
    lathe(g, 'steel-zinc-plated', [(5.77, 15.8), (5.77, 19.6), (5, 20.2)], I, 6)
    return g


def arm():
    """The molded arm: a long, tapering shell with ribs and the spring inside, and claws for the blade at its end."""
    g = Geo()
    long = (HOOK - HINGE).length
    end = spot_on(ONE, 0, 0, 20).z
    side = V((-WAY.y, WAY.x))

    def ring(s, w, h, by=0.0):
        p = HINGE + WAY * s
        base = HIGH - 8.5 + (end - HIGH + 8.5 - 6) * min(1, s / (long - 14))
        return [V((*(p + side * y * (w - by)), base + z * (h - by) + (0 if z else -0.0))) for y, z in ((-1, 0), (-1, 0.5), (-0.7, 0.9), (-0.2, 1), (0.5, 0.96), (0.9, 0.66), (1, 0.3), (1, 0))]

    shape = [(-6, 16.6, 19.5), (14, 17, 19.5), (50, 15, 18), (110, 12, 16), (160, 9.4, 15), (long - 16, 7.6, 12.6), (long + 6, 6.6, 11)]
    outside, inside = [ring(*one) for one in shape], [ring(s, w, h, 1.9) for s, w, h in shape]
    loft(g, 'plastic-black', [*outside, *inside[::-1], outside[0]], (False, False))
    low = lambda s: HIGH - 8.5 + (end - HIGH + 2.5) * min(1, s / (long - 14))
    # Ribs in zigzag, seen from below.
    for k, (s0, s1) in enumerate(((66, 86), (86, 106), (106, 126), (126, 146), (146, 162))):
        a, b = HINGE + WAY * s0 + side * (7 if k % 2 else -7) * 0.9, HINGE + WAY * s1 + side * (-7 if k % 2 else 7) * 0.9
        across = (b - a).normalized()
        slab(g, 'plastic-black', [(0, 1.5), ((b - a).length, 1.5), ((b - a).length, 11), (0, 11)], 1.4, bay.axes(V((*across, 0)), V((0, 0, 1)), V((*across, 0)).cross(V((0, 0, 1))), V((*a, low((s0 + s1) / 2)))), (), 0)
    # The spring that presses it onto the glass, and the hinge's pin.
    a, b = V((*(HINGE + WAY * 4), HIGH - 6)), V((*(HINGE + WAY * 58), low(58) + 7))
    way, up = (b - a).normalized(), V((0, 0, 1))
    u = way.cross(up).normalized()
    line = [a.lerp(b, 0.14 + 0.72 * k / 117) + (u * math.cos(2 * math.pi * 13 * k / 117) + way.cross(u) * math.sin(2 * math.pi * 13 * k / 117)) * 4 for k in range(118)]
    tube(g, 'steel-bare', [a, a.lerp(b, 0.1), *line, a.lerp(b, 0.9), b], 0.75, 4, 5)
    lathe(g, 'steel-bare', [(2.5, -17.6), (2.5, 17.6), (2, 18)], toward(V((*HINGE, HIGH)), V((*side, 0))), 14)
    # The claws over the blade's pin.
    for y in (-1, 1):
        p = HOOK + side * y * 6.4
        slab(g, 'plastic-black', fillet([(-9, -7), (3, -7), (8, 0), (6, 6), (-9, 6)], [2, 4, 4, 2, 2], 3), 1.8, bay.axes(V((*WAY, 0)), V((0, 0, 1)), V((*WAY, 0)).cross(V((0, 0, 1))), V((*p, end - 5)) + V((*side, 0)) * 0.9), [circle(0, -2, 2.3, 12)], 0.3)
    return D.has(g, 'molding', 'ribs', 'holes', 'letters')


LIP = [(-0.45, 0.1), (0.45, 0.1), (0.8, 3.4), (1.4, 5.4), (3.2, 5.9), (3.2, 7), (1, 7.4), (1, 8.4), (3, 8.4), (3, 9.8), (-3, 9.8), (-3, 8.4), (-1, 8.4), (-1, 7.4), (-3.2, 7), (-3.2, 5.9), (-1.4, 5.4), (-0.8, 3.4)]


def blade():
    """The stiff plastic yoke: high in its middle, with claws around the rubber."""
    g = Geo()
    near, far = ONE['halves']

    def section(x):
        t = min(1, abs(x) / (near if x < 0 else far))
        w, h = 6.6 - 1.6 * t, 17.5 - 7 * t ** 0.8 + (2.5 if abs(x) < 16 else 0)
        # The glass falls away below it, and the yoke doesn't bend: so it stands farther off where the rubber has to reach.
        return [(-w, 7.4), (-w, 10), (-w * 0.7, h), (w * 0.7, h), (w, 10), (w, 7.4), (w - 1.6, 7.4), (w - 1.6, 10.4), (-w + 1.6, 10.4), (-w + 1.6, 7.4)]

    pulled(g, 'plastic-black', -near * 0.94, far * 0.94, section, 9)
    for x in (-near * 0.9, -near * 0.45, far * 0.45, far * 0.9):
        pulled(g, 'plastic-black', x - 5, x + 5, lambda _: [(-6.6, 6.2), (-6.6, 9), (-5, 12), (5, 12), (6.6, 9), (6.6, 6.2), (3.6, 6.2), (3.6, 9.9), (-3.6, 9.9), (-3.6, 6.2)], 5)
    way = V(ONE['slope']).normalized()
    side = V((way.y, -way.x, 0))
    lathe(g, 'plastic-black', [(2.1, -8), (2.1, 8)], toward(spot_on(ONE, 0, 0, 13), side), 14)
    return D.has(g, 'molding', 'clips', 'holes', 'ribs')


def rubber(outward):
    g = Geo()
    end = ONE['halves'][1] if outward else -ONE['halves'][0]
    pulled(g, 'rubber', 0, end, lambda _: LIP)
    for y in (-2.1, 2.1):
        pulled(g, 'steel-bare', 0, end * 0.97, lambda _: [(y - 1, 7.5), (y + 1, 7.5), (y + 1, 8.3), (y - 1, 8.3)])
    return D.has(g, 'molding')


MEANT = [
    ('rear-wiper-motor$', 'rear-wiper-shaft'), ('rear-wiper-motor$', 'rear-wiper-motor-bracket'), ('rear-wiper-motor$', 'rear-wiper-grommet'), ('rear-wiper-grommet$', 'rear-wiper-shaft'), ('rear-wiper-shaft', 'look-rear-wiper-arm'), ('rear-wiper-shaft', 'rear-wiper-nut'),
    ('rear-wiper-nut$', 'look-rear-wiper-arm'), ('rear-wiper-cap$', 'look-rear-wiper-arm'), ('rear-wiper-cap$', 'rear-wiper-arm'), ('rear-wiper-cap$', 'rear-wiper-shaft'), ('rear-wiper-cap$', 'rear-wiper-nut'), ('look-rear-wiper-arm', 'rear-wiper-arm'), ('look-rear-wiper-arm$', 'look-rear-wiper-arm-outer'), ('look-rear-wiper-arm-outer', 'look-rear-wiper-blade'), ('look-rear-wiper-blade', 'rear-wiper-rubber-'), ('rear-wiper-grommet$', 'look-rear-wiper-arm'),
]


def build():
    begin((0, 0, 0))
    whole = bay.BAY @ OWN
    turned = lambda way: whole.to_3x3() @ V(way)
    root = 'rear-wiper'
    node(root)
    # Around the body's own hinge, wherever that is by now.
    spec = importlib.util.spec_from_file_location('body_build', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../body/build.py'))
    body = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(body)
    node('rear-wiper-on-tailgate', root, bay.BAY @ V(body.HINGE['tailgate']))
    top = 'rear-wiper-on-tailgate'
    part('rear-wiper-motor', top, (26, -20, -60), gears(), under=OWN, out=[0, 0.02, 0.18])
    part('rear-wiper-motor-bracket', 'rear-wiper-motor', (40, -20, -78), carrier(), under=OWN, out=[0, 0, 0.05])
    part('rear-wiper-grommet', top, (0, 0, 0), grommet(), under=OWN, out=[0, 0.02, -0.03])
    # The arm turns around the shaft: positive angles lift it off its resting place, over the top.
    pivot = whole @ V((0, 0, 14))
    node('mount-rear-wiper-arm', top, pivot, aim=turned((0, 0, -1)))
    arm_ = 'rear-wiper-arm'
    part(arm_, 'mount-rear-wiper-arm', (0, 0, 14), head(), moves=True, under=OWN)
    part('rear-wiper-shaft', arm_, (0, 0, 0), shaft(), under=OWN)
    part('rear-wiper-nut', arm_, (0, 0, 14.4), nut(), under=OWN, out=[0, 0.05, -0.07])
    part('rear-wiper-cap', arm_, (0, 0, 20), cap(), under=OWN, out=[0, 0.08, -0.12])
    pin = V((*HINGE, HIGH))
    node('mount-rear-wiper-arm-lift', arm_, whole @ pin, aim=turned((WAY.y, -WAY.x, 0)))
    part('rear-wiper-arm-press', 'mount-rear-wiper-arm-lift', pin, under=OWN)
    part('rear-wiper-arm-outer', 'rear-wiper-arm-press', pin, arm(), moves=True, under=OWN)
    lies = V(ONE['slope']).normalized()
    hook = spot_on(ONE, 0, 0, 13)
    node('mount-rear-wiper-blade', 'rear-wiper-arm-outer', whole @ hook, aim=turned((lies.y, -lies.x, 0)), out=[0, 0.02, -0.05])
    part('rear-wiper-blade', 'mount-rear-wiper-blade', hook, blade(), moves=True, under=OWN)
    for name, outward in (('heel', False), ('tip', True)):
        part(f'rear-wiper-{name}', 'rear-wiper-blade', hook, under=OWN)
        end = spot_on(ONE, ONE['halves'][1] if outward else -ONE['halves'][0], 0, 13)
        flex(f'rear-wiper-rubber-{name}', 'rear-wiper-blade', Geo().put(rubber(outward), whole), ['rear-wiper-blade', f'rear-wiper-{name}'], whole @ hook, whole @ end, straight=True, out=[0, 0.01, 0.03])


if __name__ == '__main__':
    with bay.in_car():
        build()
    finish(os.path.join(HERE, 'rear-wiper.glb'))
