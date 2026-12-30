"""
The thick cable of a Prius Plus (ZVW40) under the car, number 82164-47161: orange from the inverter to the hybrid battery between the seats, and black
from there to the 12 V battery in the rear right corner. With its channels, the rubber plate where it comes through the tunnel's roof, and what holds it.

    blender/make.sh floor-cable

In the car's millimeters: x to its left, y up, z to the front. Its way is in plan.py, laid by blender/room.py into routes.json.
Shapes follow three sellers' photos of this very number (private/photos/by-number/82164-47161).
"""
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
import bay  # noqa: E402
import details as D  # noqa: E402
import electrics as E  # noqa: E402
from bay import bolts, part, toward  # noqa: E402
from kit import Geo, begin, box, finish, lathe, loft, node, rect, size, slab  # noqa: E402

V = Vector
WAY = E.routes(os.path.join(HERE, 'routes.json'))
ORANGE = size(23, 'guessed', 'sleeve around both orange cables, as on the inverter\'s end: its length in a photo by its width')
BLACK = size(15.8, 'guessed', 'sleeve of the 12 V cable under the floor')
INSIDE = size(12.5, 'guessed', 'the same cable inside, in tape')
PLATE = (-78, 412, 878)
ROOF = 412  # the tunnel's underside at the plate's rear edge


def orange():
    g = Geo()
    down, tray = WAY['orange-down'], WAY['orange-tray']
    D.loom(g, [*down[:-2], *E.part_of(tray, 0, 30)], ORANGE, 'cable-orange')
    D.skin(g, 'cable-orange', D.along(E.part_of(tray, 25, -25), 8), 9.5, 12)
    D.loom(g, [*E.part_of(tray, -30, -4), *WAY['orange-tunnel'][2:], V((-100, 392, 903)), V(PLATE) + V((0, -14, 6))], ORANGE, 'cable-orange')
    D.loom(g, [V(PLATE) + V((3, 20, -8)), *[p for p in WAY['orange-cabin'][1:-1] if p.z > 668], V((-23, 424, 652))], ORANGE, 'cable-orange')
    # The worker's marks in tape, where the channels start.
    for line, at in ((down, -40), (WAY['orange-tunnel'], 40), (WAY['orange-tunnel'], -70)):
        D.taped(g, E.part_of(line, at, at + 26), ORANGE + 1.4)
    p, q = down[2], down[3]
    D.tie(g, p, q - p, ORANGE)
    D.flag(g, V(down[1]).lerp(V(down[2]), 0.6), q - p, ORANGE, aside=2.2)
    return D.has(g, 'plug')


def rubber_plate():
    """The round rubber lid over the hole in the tunnel's roof, with a steel ring for three nuts, a neck below, and one above."""
    g = Geo()
    down = toward((PLATE[0], ROOF, PLATE[2]), (0, -1, 0), (0, 0, 1))
    corners = [V((66 * math.cos(math.radians(a)), 66 * math.sin(math.radians(a)))) for a in (30, 150, 270)]
    outline = [c + V((13 * math.cos(math.radians(a + t)), 13 * math.sin(math.radians(a + t)))) for c, a in zip(corners, (30, 150, 270)) for t in (-60, -30, 0, 30, 60)]
    slab(g, 'steel-galvanized', outline, 2, down, [[V((c.x + 3.4 * math.cos(t), c.y + 3.4 * math.sin(t))) for t in (math.radians(30 * k) for k in range(12))] for c in corners], 0.4)
    lathe(g, 'rubber', [(56, 2), (56, 6), (53, 8), (36, 9), (30, 13), (24, 24), (18, 27), (15, 36), (11, 36)], down, 36)
    for k in range(12):
        D.rib(g, 'rubber', down @ Matrix.Rotation(math.radians(30 * k), 4, 'Z'), (34, 0), (53, 0), 2.6, 2.2, 7.4)
    up = toward((PLATE[0], ROOF + 6, PLATE[2]), (0, 1, 0), (0, 0, 1))
    lathe(g, 'rubber', [(47, -8), (47, 0.6), (50, 1), (50, 3.5), (30, 6), (20, 14), (14, 17), (11, 17)], up, 36)
    return D.has(g, 'bolts', 'pressing', 'flange', 'holes')


def battery_end():
    """What goes into the battery: a flat orange boot, a white comb, and two copper lugs."""
    g = Geo()
    way = (V((-22, 411, 556)) - V((-23, 424, 655))).normalized()
    start = V((-23, 424, 655))
    side = V((1, 0, 0))
    up = side.cross(way).normalized()
    up = up if up.y > 0 else -up
    D.has(g, 'tape')
    ring = lambda s, w, h, r: [start + way * s + side * p.x + up * p.y for p in rect(-w / 2, w / 2, -h / 2, h / 2, r, 4)]
    loft(g, 'plastic-orange', [ring(-14, 23.6, 23.6, 11), ring(4, 25, 25, 11.5), ring(16, 38, 26, 9), ring(24, 46, 27, 6), ring(52, 48, 27, 5), ring(54, 50, 29, 5), ring(60, 50, 29, 5), ring(61, 47, 26, 5)])
    here = Matrix((side, up, way)).transposed().to_4x4()
    here.translation = start + way * 60
    white = Geo()
    box(white, 'plastic-white', -21, 21, -10, 10, 0, 12, 1.2)
    for x in (-11.5, 11.5):
        box(white, 'plastic-white', x - 8, x + 8, -8, 9, 11, 26, 1)
        for k in range(4):
            box(white, 'plastic-white', x - 8.6, x + 8.6, 8, 10, 13 + k * 3.4, 14.4 + k * 3.4, 0.2)
    g.put(white, here)
    for x in (-11.5, 11.5):
        # Each lug is bent down onto its pole's plate, which leans to the front by 30 degrees.
        lean = bay.axes(V((1, 0, 0)), V((0, 0.5, -0.866)), V((0, 0.866, 0.5)), V((-22 + x, 411, 556)))
        lean = lean if (lean.to_3x3() @ V((0, 0, 1))).y > 0 and lean.determinant() > 0 else bay.axes(V((-1, 0, 0)), V((0, 0.5, -0.866)), V((0, 0.866, 0.5)), V((-22 + x, 411, 556)))
        eye = [V((-5, -11)), V((5, -11)), *(V((7 * math.cos(t), 7 * math.sin(t))) for t in (math.radians(-40 + 26 * k) for k in range(11)))]
        slab(g, 'copper', eye, 2, lean, [[V((3.3 * math.cos(t), 3.3 * math.sin(t))) for t in (math.radians(30 * k) for k in range(12))]], 0.3)
        strip = [start + way * 84 + V((x, -2, 0)), start + way * 88 + V((x, -3, 0)), lean @ V((0, -11, 1))]
        loft(g, 'copper', [[p + V((a, b, 0)) for a, b in ((-5, -1), (5, -1), (5, 1), (-5, 1))] for p in strip])
    return D.has(g, 'plug')


def black():
    """The 12 V cable: in a sleeve below the floor, and in tape inside, up to the battery's fuse."""
    g = Geo()
    out, floor, cabin = WAY['black-out'], WAY['black-floor'], WAY['black-cabin']
    D.loom(g, [*out[:-1], *floor[2:-1], V((-392, 432, -636))], BLACK, 'plastic-black')
    D.taped(g, cabin, INSIDE)
    for s in range(200, int(E.length(cabin)) - 60, 380):
        q = E.part_of(cabin, s, s + 30)
        D.tie(g, q[0], V(q[-1]) - V(q[0]), INSIDE + 0.6)
    # Its eye, on the battery's side fuse.
    end, before = V(cabin[-1]), V(cabin[-2])
    way = (end - before).normalized()
    lathe(g, 'copper', [(0.1, -4), (6.2, -4), (6.2, 12), (0.1, 12)], toward(end, way), 14)
    slab(g, 'copper', [V((12 + 9 * math.cos(t), 9 * math.sin(t))) for t in (math.radians(20 * k) for k in range(18))], 2.4, bay.axes(way, way.orthogonal(), way.cross(way.orthogonal()), end + way * 8), [[V((12 + 4.2 * math.cos(t), 4.2 * math.sin(t))) for t in (math.radians(30 * k) for k in range(12))]], 0.3)
    return D.has(g, 'plug')


def black_front():
    """The branch to the jump terminal in the fuse box."""
    g = Geo()
    line = WAY['black-fuse-box']
    D.loom(g, line, 11, 'plastic-black')
    end, before = V(line[-1]), V(line[-2])
    D.plug(g, end, (before - end).normalized(), (1, 0, 0), 20, 16, 24, 'plastic-black', ways=0)
    return g


def saddle(z):
    """A pressed strap that holds the black cable against the floor, with its two bolts, as in NHTSA's photo from below."""
    line = WAY['black-floor']
    p = min((q for a, b in zip(line, line[1:]) for q in (V(a).lerp(V(b), k / 20) for k in range(21))), key=lambda q: abs(q.z - z))
    g, r, top = Geo(), BLACK / 2 + 1.2, 248.4
    low = p.y - r
    E.bracket(g, 'steel-galvanized', [(p.x - 38, top, z), (p.x - r - 7, top, z), (p.x - r, low + 5, z), (p.x - r + 5, low, z), (p.x + r - 5, low, z), (p.x + r, low + 5, z), (p.x + r + 7, top, z), (p.x + 38, top, z)], 34, (0, 0, -1), 1.6, [(0, 0.45), (6, 0.55)])
    return p, g


def u_shield():
    """The horseshoe of plastic around the hole behind the front seats (82818B), under the carpet."""
    g = Geo()
    here = toward((-392, 448.4, -640), (0, 1, 0), (1, 0, 0))
    arc = [V((46 * math.cos(math.radians(a)), 46 * math.sin(math.radians(a)))) for a in range(-50, 231, 20)]
    back = [V((26 * math.cos(math.radians(a)), 26 * math.sin(math.radians(a)))) for a in range(230, -51, -20)]
    slab(g, 'plastic-gray', [*arc, *back], 3, here, (), 0.6)
    for a in range(-30, 211, 30):
        D.rib(g, 'plastic-gray', here @ Matrix.Rotation(math.radians(a), 4, 'Z'), (28, 0), (44, 0), 3, 1.6, 2.8)
    return D.has(g, 'molding', 'ribs', 'clips')


def grommet():
    g = Geo()
    lathe(g, 'rubber', [(8, -26), (12, -26), (15, -8), (27, -4), (27, 0), (22, 1), (22, 5), (26, 6), (26, 9), (14, 11), (11, 20), (6.5, 20)], toward((-392, 441, -640), (0, 1, 0)), 28)
    return g


# Meant: cables lie in their channels, plates sit on what comes through them, and ends hold on to sleeves.
MEANT = [('high-voltage-cable-floor', 'high-voltage-cable-tray'), ('high-voltage-cable-floor', 'high-voltage-cable-plate'), ('high-voltage-cable-floor', 'high-voltage-cable-end'),
         ('low-voltage-cable$', 'low-voltage-cable-tray'), ('low-voltage-cable$', 'low-voltage-cable-strap'), ('low-voltage-cable$', 'low-voltage-cable-grommet'), ('low-voltage-cable$', 'low-voltage-cable-shield'),
         ('low-voltage-cable-grommet', 'low-voltage-cable-shield'), ('high-voltage-cable-floor', 'low-voltage-cable-branch'), ('low-voltage-cable-branch', 'high-voltage-cable-tray'), ('low-voltage-cable$', 'high-voltage-cable-floor'),
         ('high-voltage-cable-plate-nut', ''), ('high-voltage-cable-tray-nut', '')]


def build():
    begin((0, 0, 0))
    root = 'floor-cable'
    node(root)
    with bay.in_car():
        tray = E.part_of(WAY['orange-tray'], 14, -14)
        part('high-voltage-cable-floor', root, WAY['orange-down'][0], orange(), out=[0, -0.1, 0])
        part('high-voltage-cable-tray', root, tray[0], E.trough(Geo(), tray, 32, 27, (0, 0, 1), feet=((90, 1), (250, 1)), clips=3), out=[0, 0, 0.05])
        part('high-voltage-cable-tray-lid', root, tray[-1], E.trough(Geo(), tray, 32, 27, (0, 0, 1), lid=True, clips=3), out=[0, 0, 0.12])
        part('high-voltage-cable-plate', root, PLATE, rubber_plate(), out=[0, -0.06, 0])
        spots = [(PLATE[0] + 66 * math.sin(math.radians(a)) * s, ROOF - 3.4, PLATE[2] + 66 * math.cos(math.radians(a))) for a, s in ((30, -1), (150, -1), (270, -1))]
        bolts('high-voltage-cable-plate-nut', root, spots, (0, -1, 0), 'nut-9017906178', way=[0, -0.14, 0])
        part('high-voltage-cable-end', root, (-22, 414, 612), battery_end(), out=[0, 0.05, 0.05])
        part('low-voltage-cable', root, WAY['black-out'][0], black(), out=[0, -0.1, 0])
        part('low-voltage-cable-branch', root, WAY['black-fuse-box'][0], black_front(), out=[0, 0.1, 0])
        for k, z in enumerate((620, 480, 60), 1):
            p, g = saddle(z)
            part(f'low-voltage-cable-strap-{k}', root, p, g, out=[0, -0.08, 0])
        floor = WAY['black-floor']
        whole = E.length(floor)
        part('low-voltage-cable-tray', root, (-315, 238, -100), E.trough(Geo(), E.part_of(floor, whole - 680, whole - 390), 25, 19, (0, 1, 0), mat='plastic-gray', feet=((50, 1), (250, 1)), clips=3), out=[0, -0.07, 0])
        part('low-voltage-cable-grommet', root, (-392, 441, -640), grommet(), out=[0, 0.04, 0])
        part('low-voltage-cable-shield', root, (-392, 448, -640), u_shield(), out=[0, 0.08, 0])


if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'floor-cable.glb'))
