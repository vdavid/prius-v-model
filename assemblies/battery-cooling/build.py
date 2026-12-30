"""
What cools the hybrid battery of a Prius Plus (ZVW40): the air grille under the right front seat, the fan below it on its bracket, and the long duct to
the battery's rear. The two ducts behind the battery are in assemblies/hybrid-battery.

    blender/make.sh battery-cooling

All in the car's millimeters: x to its left, y up, z to the front. The fan is drawn around its own axis: FAN's x to the car's left, y to its rear, z up.
"""
import json
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
import bay  # noqa: E402
import details as D  # noqa: E402
from bay import part, pillow, toward  # noqa: E402
from kit import Geo, Press, area, begin, box, carve, circle, fillet, finish, lathe, loft, node, rect, revolve, sheet, shrink, size, slab  # noqa: E402

V = Vector
BLACK = 'plastic-black'
with open(os.path.join(HERE, '../../frame/points.json')) as file:
    BATTERY = V(next(p['at'] for p in json.load(file)['points'] if p['id'] == 'hybrid-battery-floor'))

# ---------------------------------------------------------------- Sizes

CENTER = size((-465, -110), 'guessed', "the fan's axis, x and z: under the right front seat between its rails, behind the bar that slides it. A mechanic's film shows it near the sill")
FLOOR = size(257, 'guessed', "the sheet that the bracket stands on, from the shell's guessed floor")
LOW, HIGH = size((264, 334), 'guessed', "the fan's housing: what fits between the floor and the carpet, 87 mm")
WHEEL = size((37, 48, 43), 'measured', "the wheel: inner and outer radius, and blades. Off the film, by the bracket's rubbers beside it")
INLET = size(44, 'measured', "radius of the fan's mouth; the same film")
PLATE = size(336, 'guessed', "the bracket's plate, just below the carpet")
GRILLE = size((70, 48, 341), 'guessed', 'half its width, its height, and where it stands')
OUTLET = size((32, 85, 100), 'guessed', "the fan's outlet: from, to, and how far from the axis")
FOOT = size(((-114, 322, -232), 20, 17), 'guessed', "the mouth of the battery's intake duct, in assemblies/hybrid-battery: middle of its front end, and half its width and height") 
AT = toward((CENTER[0], 0, CENTER[1]), (0, 1, 0), (1, 0, 0))
EARS = [(198, 90), (292, 90), (8, 92)]


def scroll(by=0.0, far=0.0):
    """The housing's outline from above: a wall that gets farther from the wheel as more air joins, up to the outlet to the car's left."""
    spots = [(math.radians(50 - 320 * k / 40), 58 + 27 * k / 40 - by) for k in range(41)]
    low, high, end = OUTLET
    return [*[V((r * math.cos(t), r * math.sin(t))) for t, r in spots], V((end + far, high - by)), V((end + far, low + by)), V((46 - by, low + by + 4))]


def fan():
    g = Geo()
    outside = pillow(Geo(), BLACK, AT, scroll(), LOW, HIGH, 5, 4, 0, 3)
    mouth = revolve(Geo(), BLACK, [(0, HIGH - 4), (INLET + 7, HIGH - 4), (INLET + 7, HIGH + 1), (INLET + 3, HIGH + 5), (0, HIGH + 5)], AT, 48)
    room = pillow(Geo(), BLACK, AT, scroll(2.2, 6), LOW + 2.2, HIGH - 2.2, 1, 1, 0, 1)
    bore = revolve(Geo(), BLACK, [(0, HIGH - 8), (INLET, HIGH - 8), (INLET, HIGH + 1), (INLET + 2.4, HIGH + 9), (0, HIGH + 9)], AT, 48)
    shaft = revolve(Geo(), BLACK, [(0, LOW - 2), (26, LOW - 2), (26, LOW + 6), (0, LOW + 6)], AT, 32)
    carve(g, BLACK, [outside, mouth], [room, bore, shaft])
    # Where its two halves meet, with the snaps that hold them, and a rim around the outlet.
    D.seam_line(g, BLACK, AT, scroll()[:41], (LOW + HIGH) / 2, 0.8, 1.6)
    for k in (4, 12, 20, 28, 36):
        t, r = math.radians(50 - 8 * k), 58 + 27 * k / 40
        D.clip(g, BLACK, toward(AT @ V((r * math.cos(t), r * math.sin(t), (LOW + HIGH) / 2)), AT.to_3x3() @ V((math.cos(t), math.sin(t), 0)), AT.to_3x3() @ V((-math.sin(t), math.cos(t), 0))), 0, 0, 8, 12)
    # Three ears with rubbers, since a fan that touches steel hums.
    for deg, r in EARS:
        t = math.radians(deg)
        ear = AT @ Matrix.Translation((r * math.cos(t), r * math.sin(t), 0)) @ Matrix.Rotation(t, 4, 'Z')
        slab(g, BLACK, fillet([(-24, -11), (4, -9), (10, 0), (4, 9), (-24, 11)], [0, 8, 8, 8, 0], 4), 4, ear @ Matrix.Translation((0, 0, HIGH - 12)), [circle(0, 0, 5.4, 16)], 0.5)
        revolve(g, 'rubber', [(3.4, HIGH - 14), (8, HIGH - 14), (8, HIGH - 12.2), (5.2, HIGH - 12.2), (5.2, HIGH - 7.8), (8, HIGH - 7.8), (8, HIGH + 1.6), (3.4, HIGH + 1.6)], ear, 20)
    # Its plug, on the outer side.
    D.plug(g, AT @ V((-72, 34, LOW + 34)), AT.to_3x3() @ V((-0.9, 0.42, 0)), (0, 1, 0), 22, 13, 22, 'plastic-white', ways=4, wire=1.6, tail=14)
    D.label(g, toward(AT @ V((0, -79.2, LOW + 24)), AT.to_3x3() @ V((0, -1, 0)), (1, 0, 0)), 'unread-tag')
    return D.has(g, 'molding', 'parting-line', 'clips', 'plug', 'bosses')


def motor():
    """A flat motor in the wheel's hub: only its can's lower end shows from below."""
    g = Geo()
    revolve(g, 'steel-zinc-plated', [(0, LOW - 1), (22, LOW - 1), (24, LOW + 1), (24, LOW + 26), (21, LOW + 29), (6, LOW + 29), (6, LOW + 33), (0, LOW + 33)], AT, 40)
    revolve(g, BLACK, [(24, LOW + 2.4), (31, LOW + 2.4), (31, LOW + 5), (24, LOW + 5)], AT, 40)
    lathe(g, 'steel-bare', [(2.5, LOW + 32), (2.5, LOW + 43)], AT, 12)
    for k in range(3):
        t = math.radians(120 * k + 20)
        D.bolt(g, AT @ V((27.5 * math.cos(t), 27.5 * math.sin(t), LOW + 5)), (0, 1, 0), 5)
    return D.has(g, 'machined')


def wheel():
    """The drum of blades: air comes in through its middle and is thrown outward. Its five spokes reach over the motor."""
    g = Geo()
    inner, outer, blades = WHEEL
    low, high = LOW + 6.5, HIGH - 6
    revolve(g, 'plastic-gray', [(26.5, low), (outer, low), (outer, low + 1.8), (29, low + 1.8), (27.5, low + 30), (11, low + 34), (11, low + 32), (25.6, low + 28.4)], AT, 48)
    lathe(g, 'plastic-gray', [(4, low + 27.5), (11, low + 31.5), (11, low + 35), (5, low + 37), (5, low + 39)], AT, 24)
    for k in range(5):
        spoke = AT @ Matrix.Rotation(2 * math.pi * k / 5, 4, 'Z')
        box(one := Geo(), 'plastic-gray', 9, 27, -2.4, 2.4, low + 31, low + 34.8, 0.8)
        g.put(one, spoke)
    revolve(g, 'plastic-gray', [(outer - 2.4, high - 3), (outer + 0.6, high - 3), (outer + 0.6, high), (outer - 2.4, high)], AT, 48)
    # Each blade is bent forward, the way the wheel turns: clockwise from above.
    arc = [(inner + (outer - inner) * s, -0.06 * s - 0.13 * s * s) for s in (0, 0.33, 0.66, 1)]
    face = [V((r * math.cos(a), r * math.sin(a))) for r, a in arc]
    outline = [*face, *[V((p.x * math.cos(0.022) - p.y * math.sin(0.022), p.x * math.sin(0.022) + p.y * math.cos(0.022))) for p in reversed(face)]]
    blade = Geo()
    slab(blade, 'plastic-gray', outline, high - low - 2, Matrix.Translation((0, 0, low + 1)), (), 0)
    for k in range(blades):
        g.put(blade, AT @ Matrix.Rotation(2 * math.pi * k / blades, 4, 'Z'))
    return D.has(g, 'molding', 'ribs')


BRACKET = [(-104, -92), (-60, -112), (76, -112), (104, -84), (104, 14), (82, 20), (78, 60), (50, 92), (-60, 104), (-104, 84)]
LEGS = [((-104, -56), (-1, 0)), ((62, -112), (0, -1)), ((-104, 48), (-1, 0))]


def bracket():
    """A pressed plate that hangs the fan and carries the grille. A ring and a wave are pressed into it, or a sheet this wide would ring like a drum."""
    g = Geo()
    outline = fillet(BRACKET, 10, 3)
    ears = [(r * math.cos(math.radians(d)), r * math.sin(math.radians(d))) for d, r in EARS]
    presses = [Press(circle(0, 0, 66, 36), -3, 5), Press(circle(0, 0, 57, 36), 3, 4)]
    sheet(g, 'steel-galvanized', outline, lambda u, v, h: AT @ V((u, v, PLATE + h)), presses, [circle(0, 0, INLET + 7.5, 36), *[circle(x, y, 3.6, 10) for x, y in ears], circle(-88, -4, 5, 12), circle(-60, 86, 5, 12), circle(64, -96, 4, 12)])
    for (x, y), (ox, oy) in LEGS:
        along = V((-oy, ox, 0))
        place = AT @ Matrix(((along.x, 0, ox, x), (along.y, 0, oy, y), (0, 1, 0, 0), (0, 0, 0, 1)))
        slab(g, 'steel-galvanized', fillet([(-17, FLOOR), (17, FLOOR), (15, PLATE + 0.6), (-15, PLATE + 0.6)], [0, 0, 0, 0], 1), 1.6, place, (), 0.3)
        foot = AT @ Matrix(((along.x, ox, 0, x), (along.y, oy, 0, y), (0, 0, 1, FLOOR), (0, 0, 0, 1)))
        if foot.determinant() < 0:
            foot = foot @ Matrix.Diagonal((-1, 1, 1, 1))
        slab(g, 'steel-galvanized', fillet([(-17, 0), (17, 0), (17, 27), (-17, 27)], [0, 0, 9, 9], 4), 1.6, foot, [circle(0, 15, 4.5, 14)], 0.3)
        for k in (-9, 9):
            D.rib(g, 'steel-galvanized', place @ Matrix.Translation((k, 0, 1.6)), (0, FLOOR + 6), (0, PLATE - 5), 3, 1.6)
    for x, y in ears:
        D.bolt(g, AT @ V((x, y, PLATE)), (0, 1, 0), 6)
    # The foam between the plate and the fan's mouth.
    revolve(g, 'foam', [(INLET + 7, PLATE - 5), (INLET + 13, PLATE - 5), (INLET + 13, PLATE - 0.2), (INLET + 7, PLATE - 0.2)], AT, 40)
    return D.has(g, 'pressing', 'bolts', 'holes')


def arch(s, by=0.0, drop=0.0):
    """The hood's outline across the car at `s` (0 in front, 1 at its rear end): it falls and gets narrower to the rear, so that a foot slides over it."""
    wide, high, base = GRILLE
    w, h = wide * (1 - 0.42 * s ** 2.2) - by, high * math.sqrt(max(0.02, 1 - s ** 1.9)) - by
    y = -46 + 107 * s
    return [AT @ V((w * math.cos(t), y, base + (max(1.2, h * math.sin(t) ** 0.55) if 0 < t < math.pi - 1e-6 else -drop))) for t in (math.pi * k / 24 for k in range(25))]


def grille():
    """The first duct: a hood in the carpet whose mouth looks to the front. The grid keeps out paper and toys, and is the only filter that the catalog knows."""
    g = Geo()
    wide, high, base = GRILLE
    plate = fillet([(-104, -14), (-84, -34), (-78, -64), (78, -64), (84, -34), (96, -14), (96, 6), (72, 24), (54, 44), (30, 66), (-62, 70), (-84, 20), (-104, 8)], [9, 8, 10, 10, 8, 9, 9, 9, 9, 8, 14, 10, 9], 3)
    solid = pillow(Geo(), BLACK, AT, plate, PLATE + 1.6, base + 1, 1, 0, 0, 2)
    steps = (0, 0.2, 0.4, 0.6, 0.8, 0.93)
    hood = loft(Geo(), BLACK, [arch(s, 0, 1.4) for s in steps])
    room = loft(Geo(), BLACK, [[p + AT.to_3x3() @ V((0, -8, 0)) for p in arch(0, 2.4, 0.4)], *[arch(s, 2.4, 0.4) for s in steps[:-1]], arch(0.9, 2.4, 0.4)])
    bore = revolve(Geo(), BLACK, [(0, PLATE - 4), (INLET + 4, PLATE - 4), (INLET + 4, base + 3), (0, base + 3)], AT, 40)
    carve(g, BLACK, [solid, hood], [room, bore])
    # The grid: 11 fields wide and four high.
    for k in range(1, 12):
        x = -wide + 2 * wide * k / 12
        top = (high - 1) * max(0.0, 1 - (x / wide) ** 2) ** 0.275
        box(one := Geo(), BLACK, x - 0.8, x + 0.8, -45, -39, base - 0.4, base + top, 0.3)
        g.put(one, AT)
    for k in range(1, 4):
        z = base + high * k / 4
        w = wide * math.sqrt(max(0.0, 1 - ((z - base) / high) ** (1 / 0.275))) if k else wide
        box(one := Geo(), BLACK, -w + 1, w - 1, -44, -40, z - 0.8, z + 0.8, 0.3)
        g.put(one, AT)
    for x, y in ((-92, -3), (84, -4), (-46, 56)):
        lathe(g, BLACK, [(8.5, base + 0.8), (8.5, base + 2), (6, base + 3), (3, base + 2.6)], AT @ Matrix.Translation((x, y, 0)), 20)
    return D.has(g, 'molding', 'clips')


def ring(row, grow=0.0):
    """A rounded cross section, `grow` mm bigger on each side."""
    c, u, v = (V(p) for p in row)
    a, b = u.length + grow, v.length + grow
    x, y = u.normalized(), v.normalized()
    return [c + x * p.x + y * p.y for p in rect(-a, a, -b, b, 6 + grow, 4)]


_x = CENTER[0] + OUTLET[2]
_z = CENTER[1] - (OUTLET[0] + OUTLET[1]) / 2
_h = (HIGH - LOW) / 2 + 0.5
_w = (OUTLET[1] - OUTLET[0]) / 2 + 0.5
_f, _a, _b = FOOT
WAY = [  # middle, half its width, half its height
    ((_x - 14, LOW + _h - 0.5, _z), (0, 0, -_w), (0, _h, 0)), ((_x + 3, LOW + _h - 0.5, _z), (0, 0, -_w), (0, _h, 0)), ((_x + 26, 303, _z + 1), (0, 0, -25), (0, 28, 0)), ((_x + 62, 312, _z + 8), (2, 0, -25), (0, 21, 0)),
    ((-245, 316, -152), (2, 0, -26), (0, 18, 0)), ((-190, 318, -147), (0, 0, -26), (0, 17, 0)), ((-146, 320, -156), (-12, 0, -21), (0, 17, 0)), ((-121, 322, -184), (-19, 0, -8), (0, 17, 0)),
    ((_f[0], _f[1], _f[2] + 16), (-_a - 0.15, 0, 0), (0, _b + 0.15, 0)), ((_f[0], _f[1], _f[2] - 11), (-_a - 0.15, 0, 0), (0, _b + 0.15, 0)),
]  # fmt: skip


def smooth(rows, steps=5):
    rows = [[V(p) for p in row] for row in rows]
    out = []
    for i in range(len(rows) - 1):
        a, b, c, d = rows[max(i - 1, 0)], rows[i], rows[i + 1], rows[min(i + 2, len(rows) - 1)]
        for k in range(steps):
            t = k / steps
            out.append([(q * 2 + (r - p) * t + (p * 2 - q * 5 + r * 4 - s) * t * t + (q * 3 - p - r * 3 + s) * t**3) / 2 for p, q, r, s in zip(a, b, c, d)])
    return [*out, rows[-1]]


def long_duct():
    """From the fan to the battery's rear corner: flat, since it has to pass between the seat's inner rail and the floor."""
    g = Geo()
    straight = [WAY[0], *smooth(WAY[1:-1]), WAY[-1]]
    inside, outside = [ring(r) for r in straight], [ring(r, 1.8) for r in straight]
    a, b = outside[0], outside[1]
    middle = sum(a, V((0, 0, 0))) / len(a)
    k = max(range(len(a)), key=lambda i: (a[(i + 1) % len(a)] - a[i]).length)
    if (a[(k + 1) % len(a)] - a[k]).cross(b[k] - a[k]).dot(a[k] - middle) < 0:
        inside, outside = [r[::-1] for r in inside], [r[::-1] for r in outside]
    loft(g, BLACK, [*outside, *reversed(inside), outside[0]], (False, False))
    rows = [[V(p) for p in row] for row in straight]
    for side in (1, -1):
        D.skin(g, BLACK, D.along([r[0] + r[1].normalized() * side * (r[1].length + 2) for r in rows], 14), 0.9, 6)
    # Two ears with clips hold it on the floor.
    for at, way in (((-262, 298, -122), (0, 0, 1)), ((-206, 298, -182), (0, 0, -1))):
        place = bay.axes(V((1, 0, 0)), V(way), V((1, 0, 0)).cross(V(way)), V(at))
        up = place if (place.to_3x3() @ V((0, 0, 1))).y > 0 else bay.axes(V((-1, 0, 0)), V(way), V((-1, 0, 0)).cross(V(way)), V(at))
        slab(g, BLACK, fillet([(-10, -8), (10, -8), (10, 12), (-10, 12)], [0, 0, 9, 9], 4), 2.4, up, (), 0.4)
        lathe(g, BLACK, [(8, 2.4), (8, 3.6), (5.6, 4.6), (2.6, 4.2)], up @ Matrix.Translation((0, 3, 0)), 20)
    D.raised(g, BLACK, bay.axes(V((-1, 0, 0)), V((0, 0, 1)), V((0, 1, 0)), V((-214, 335.6, -150))), '>PP<', 9, 0.6)
    return D.has(g, 'molding', 'parting-line', 'clips')


MEANT = [
    ('battery-blower$', 'battery-blower-bracket$'), ('battery-blower$', 'battery-blower-motor$'), ('battery-blower-motor$', 'look-battery-blower-wheel'), ('battery-blower$', 'battery-intake-duct-2$'),
    ('battery-intake-duct-1$', 'battery-blower-bracket$'), ('battery-intake-duct-1$', 'battery-blower$'),
]


def build():
    begin((0, 0, 0))
    root = 'battery-cooling'
    x, z = CENTER
    node(root)
    part('battery-intake-duct-1', root, (x, GRILLE[2], z), grille(), out=[0, 0.16, 0])
    part('battery-blower-bracket', root, (x, PLATE, z), bracket(), out=[0, 0.08, 0])
    part('battery-blower', root, (x, LOW, z), fan(), out=[0, 0, 0])
    part('battery-blower-motor', 'battery-blower', (x, LOW, z), motor(), out=[0, -0.08, 0])
    part('battery-blower-wheel', 'battery-blower-motor', (x, LOW + 20, z), wheel(), moves=True)
    part('battery-intake-duct-2', root, (-240, 316, -152), long_duct(), out=[0.05, -0.02, -0.12])


if __name__ == '__main__':
    with bay.in_car():
        build()
    finish(os.path.join(HERE, 'battery-cooling.glb'))
