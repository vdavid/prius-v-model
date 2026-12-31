"""
The 12 V battery in the boot of a Prius Plus (ZVW40), behind the right rear wheel: battery, tray, hold-down bracket, both cables, and the hose that
leads its gas outside.

    blender/make.sh battery-12v

`BAT` is the battery's own frame, in mm: x along its length to the front, y across it, z up, 0 in the middle of its foot.
"""
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
from bay import LAYOUT, axes, bolts, drum, hose, inside_out, part, pillow, screwed, spout, toward
from kit import Geo, begin, box, circle, fillet, finish, frame, lathe, loft, node, rect, revolve, shrink, size, slab, tube

SIZE = size({'long': 238, 'wide': 129, 'case': 203, 'high': 227}, 'published', 'Yuasa S46B24R. The case\'s height is the usual one of this type')
# A photo through the tailgate shows the boot the same on both sides, with a level board over this corner. So all of it, with the hood on plus, stands below that board, whose
# underside is at 699: its foot is on the floor.
PLACE = size((-638, 451, -1850), 'measured', 'the frame\'s battery-12v-center, from Toyota\'s rescue sheet, ± 80. Its height: between the floor and the board over it, + 0 - 10')
TURN = size(12, 'measured', 'the rescue sheet has it turned by about 12 degrees')
_c, _s = math.cos(math.radians(TURN)), math.sin(math.radians(TURN))
# The frame's places are the car's, and the bay counts from the front axle.
_at = (PLACE[0], PLACE[1] - LAYOUT['lift'], PLACE[2] + LAYOUT['axle'] + LAYOUT.get('back', 0))
BAT = axes((_s, 0, _c), (_c, 0, -_s), (0, 1, 0), _at)
# x to the front and z up make y the car's left. The body's side is at -y.
L, W, H = SIZE['long'] / 2, SIZE['wide'] / 2, SIZE['case']
POST = size({'plus': (-L + 28, W - 24), 'minus': (L - 28, W - 24)}, 'guessed', 'layout 1: with the posts toward you, plus is on the left. Which way it stands in the car isn\'t known')
THIN = size({'plus': 14.7, 'minus': 13.0}, 'guessed', 'T3, the thin posts of Japanese batteries, at their top')


def I(x=0, y=0, z=0):
    return Matrix.Translation((x, y, z))


WALL = size(2.5, 'guessed', 'walls of the case: molded ones are 2 to 3 mm')
PLATES = size(140, 'guessed', 'height of the plates: they stand on the floor of the case, and leave room above for the bars that join them')
_step = (2 * L - 6 - WALL) / 6
ROOMS = [(-L + 3 + WALL + k * _step, -L + 3 + (k + 1) * _step) for k in range(6)]


def cells():
    """Six packs of lead plates, with mats of glass wool between them that hold the acid, and the lead bars on top that join plates of a kind."""
    g = Geo()
    for x0, x1 in ROOMS:
        for k in range(11):
            a, b = x0 + 0.4 + (x1 - x0 - 0.8) * k / 11, x0 + 0.4 + (x1 - x0 - 0.8) * (k + 1) / 11
            box(one := Geo(), 'steel-bare' if k % 2 else 'plastic-white', a, b, -W + 4 + WALL, W - 4 - WALL, WALL + 1, WALL + 1 + PLATES - (0 if k % 2 else 3), 0)
            g.put(one, BAT)
        for y in (-22, 22):
            box(bar := Geo(), 'steel-bare', x0 + 3, x1 - 3, y - 7, y + 7, WALL + PLATES + 1, WALL + PLATES + 9, 1)
            g.put(bar, BAT)
    return g


def battery():
    """A gray case with a black lid, six caps under one strip, two thin posts, and a grip."""
    g = Geo()
    pillow(g, 'plastic-gray', BAT, rect(-L + 3, L - 3, -W + 3, W - 3, 5), 0, H - 26, edge=0, foot=3)
    # Six rooms in one row, between walls of the case.
    for x0, x1 in ROOMS:
        pillow(room := Geo(), 'plastic-gray', BAT, rect(x0, x1, -W + 3 + WALL, W - 3 - WALL, 2), WALL, H - 29, edge=0)
        g.put(inside_out(room), I())
    for s in (1, -1):
        for x in (-L + 16, L - 16):
            box(rib := Geo(), 'plastic-gray', x - 7, x + 7, *sorted((s * (W - 4), s * (W - 1.4))), 6, H - 32, 1)
            g.put(rib, BAT)
    slab(g, 'label-white', rect(-70, 70, 60, 150, 4), 0.4, BAT @ toward((0, W - 3, 0), (0, 1, 0), (-1, 0, 0)), bevel=0.05)
    slab(g, 'label-blue', rect(-70, 70, 122, 150, 4), 0.3, BAT @ toward((0, W - 2.6, 0), (0, 1, 0), (-1, 0, 0)), bevel=0.05)
    pillow(g, 'plastic-black', BAT, rect(-L, L, -W, W, 6), H - 27, H - 4, edge=2, foot=1.5)
    pillow(g, 'plastic-black', BAT, fillet([(-L + 6, -W + 6), (L - 6, -W + 6), (L - 6, W - 46), (-L + 6, W - 46)], 6), H - 5, H + 4, edge=2)
    for k in range(6):
        lathe(g, 'plastic-black', [(10, 3), (10, 5.4), (9, 6), (0.01, 6)], BAT @ I(-L + 28 + k * (2 * L - 56) / 5, -10, H), 20)
        slab(g, 'plastic-gray', rect(-6, 6, -1, 1), 0.6, BAT @ I(-L + 28 + k * (2 * L - 56) / 5, -10, H + 6), bevel=0.1)
    for (x, y), d in ((POST['plus'], THIN['plus']), (POST['minus'], THIN['minus'])):
        lathe(g, 'plastic-black', [(15, -5), (15, 1), (12, 3)], BAT @ I(x, y, H), 24)
        lathe(g, 'steel-bare', [(d / 2 + 1, 2), (d / 2, SIZE['high'] - H - 1), (d / 2 - 1, SIZE['high'] - H)], BAT @ I(x, y, H), 24)
    # Plus and minus, pressed into the lid.
    for (x, y), plus in ((POST['plus'], True), (POST['minus'], False)):
        side = 26 if plus else -26
        slab(g, 'label-red' if plus else 'label-white', rect(-6, 6, -1.4, 1.4), 0.6, BAT @ I(x + side, y, H - 4), bevel=0.1)
        if plus:
            slab(g, 'label-red', rect(-1.4, 1.4, -6, 6), 0.62, BAT @ I(x + side, y, H - 4), bevel=0.1)
    # The strap to carry it, lying flat.
    rows = []
    for k in range(13):
        t = k / 12
        x = (-L + 8) + (2 * L - 16) * t
        rows.append([BAT @ Vector((x, -W + 12 + o + 8 * math.sin(math.pi * t), H + 5.5 + 5 * math.sin(math.pi * t) + z)) for o, z in ((-9, 0), (9, 0), (9, 2), (-9, 2))])
    loft(g, 'plastic-black', rows)
    # The nozzle that its gas leaves through, on its rear end.
    spout(g, 'plastic-black', BAT @ Vector((-L + 1, -W + 26, H - 14)), BAT.to_3x3() @ Vector((-1, 0, 0)), 7, 4, 12, 0.4, 14)
    return g


def plate(g, outline, z, thick=1.6, holes=()):
    return slab(g, 'steel-galvanized', outline, thick, BAT @ I(0, 0, z), holes, bevel=0.3)


BOLTS = [(-40, -20), (52, 34), (62, -30)]
STUD = (0, -W - 14)
ARM = (0, W + 17)


def tray():
    """The steel tray: a cross with turned-up ends that the battery stands in, and a tall post for the bracket."""
    g = Geo()
    m = 'steel-galvanized'
    plate(g, fillet([(-L - 4, -40), (-60, -46), (-38, -W - 26), (38, -W - 26), (60, -46), (L + 4, -40), (L + 4, 40), (60, 48), (-60, 48), (-L - 4, 40)], 9), -4, 1.8, [*[circle(x, y, 3.6, 12) for x, y in BOLTS], circle(-14, 10, 13, 20)])
    for s in (1, -1):
        for y in (-26, 26):
            slab(g, m, fillet([(-13, 0), (13, 0), (13, 44), (-13, 44)], [0, 0, 5, 5]), 1.8, BAT @ frame((s * (L + 2.4), y, -3), (0, s, 0), (0, 0, 1)), bevel=0.3)
    # The post: a sheet folded to a channel, narrower to the top, with a threaded rod.
    y = STUD[1]
    rows = []
    for z, w in ((-2, 30), (40, 26), (120, 19), (178, 13)):
        rows.append([BAT @ Vector((a, y + b, z)) for a, b in ((-w - 6, -9), (-w, -9), (-w * 0.7, 6), (w * 0.7, 6), (w, -9), (w + 6, -9))])
    verts = [p for row in rows for p in row]
    g.add(verts, [(i * 6 + j, i * 6 + j + 1, (i + 1) * 6 + j + 1, (i + 1) * 6 + j) for i in range(3) for j in range(5)], m, sharp=25)
    lathe(g, 'steel-zinc-plated', [(4.6, 150), (4.6, 196), (3, 198), (3, 222), (2.4, 223)], BAT @ I(0, y - 1, 0), 14)
    return g


def bracket():
    """The bar across the battery's top. It hooks on the post's rod, and its other end comes down to a bolt."""
    g = Geo()
    m = 'steel-galvanized'
    z = H + 13
    y0, y1 = STUD[1], ARM[1]
    line = [(y0 - 14, z), (y0 + 20, z), (y1 - 5, z), (y1, z - 5), (y1, z - 104), (y1 + 4, z - 108), (y1 + 24, z - 108)]
    rows = []
    for k, (y, h) in enumerate(line):
        w = 17 if k < 5 else 14
        up = Vector((0, 0, 1)) if k < 3 else Vector((0, 1, 0)) if k in (3, 4) else Vector((0, 0, 1))
        rows.append([BAT @ (Vector((a, y, h)) + up * b) for a, b in ((-w, 6 if k < 5 else 0), (-w, 0), (-w * 0.35, 0), (0, -2 if k < 5 else 0), (w * 0.35, 0), (w, 0), (w, 6 if k < 5 else 0))])
    n = len(rows[0])
    g.add([p for row in rows for p in row], [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n - 1)], m, sharp=25)
    slab(g, m, rect(-12, 12, -12, 12, 3), 1.4, BAT @ I(0, y0 - 1, z - 0.8), [circle(0, 0, 3.6, 12)], bevel=0.2)
    return g


def clamp_ring(g, x, y, d, m='steel-zinc-plated'):
    """A split ring around a post, with its bolt."""
    place = BAT @ I(x, y, H + 5)
    revolve(g, m, [(d / 2 + 0.4, 0), (d / 2 + 4, 0), (d / 2 + 4, 13), (d / 2 + 0.4, 13)], place, 28, start=100, end=440)
    for s in (1, -1):
        box(ear := Geo(), m, *sorted((s * 2, s * 5)), d / 2 + 2, d / 2 + 17, 1, 12, 0.6)
        g.put(ear, place)


def negative():
    """The minus clamp with its black cable to the body. Its bolt takes a 14 mm wrench here, as its owner found."""
    g = Geo()
    x, y = POST['minus']
    clamp_ring(g, x, y, THIN['minus'] + 1.4)
    place = BAT @ I(x, y, H + 5)
    box(shoe := Geo(), 'steel-zinc-plated', 6, 34, -7, 7, 4, 9, 1)
    g.put(shoe, place)
    start = BAT @ Vector((x + 30, y, H + 12))
    way = BAT.to_3x3()
    drum(g, 'rubber', start - way @ Vector((6, 0, 0)), way @ Vector((1, 0, 0)), 7.5, 18)
    tube(g, 'rubber', [start, start + way @ Vector((26, 2, 2)), start + way @ Vector((52, 16, -14)), start + way @ Vector((60, 30, -60)), start + way @ Vector((58, 40, -130)), start + way @ Vector((52, 44, -196))], 6, 7, 12)
    end = start + way @ Vector((52, 44, -196))
    slab(g, 'copper', fillet([(-9, -9), (9, -9), (7, 22), (-7, 22)], [8, 8, 2, 2]), 2, toward(end + way @ Vector((0, 4, -14)), way @ Vector((0, 1, 0)), way @ Vector((1, 0, 0))), [circle(0, 0, 4.2, 12)], bevel=0.3)
    return g


def nut(g, x, y, d):
    """The bolt of a clamp, across its ears, seen along x."""
    place = BAT @ toward((x - 9, y + d / 2 + 11, H + 11.5), (1, 0, 0), (0, 0, 1))
    lathe(g, 'steel-zinc-plated', [(3, 0), (3, 22), (2.4, 23)], place, 12)
    lathe(g, 'steel-zinc-plated', [(8.08, -1.6), (8.08, 4), (7, 5)], place, 6)
    return g


def positive():
    """The block of fuses that sits on the plus post (82675): a clamp, a black body, and a stud for the thick cable."""
    g = Geo()
    x, y = POST['plus']
    clamp_ring(g, x, y, THIN['plus'] + 1.4)
    nut(g, x, y, THIN['plus'] + 1.4)
    box(body := Geo(), 'plastic-black', x - 24, x + 24, y - 46, y - 14, H + 5, H + 24, 2.5, 2)
    box(body, 'plastic-black', x - 52, x - 22, y - 44, y + 8, H - 2, H + 20, 2.5, 2)
    for k in range(4):
        box(body, 'label-gray', x - 50, x - 24, y - 40 + 11 * k, y - 33 + 11 * k, H + 19, H + 22, 0.6)
    g.put(body, BAT)
    slab(g, 'copper', rect(x - 8, x + 8, y - 40, y - 6, 2), 2, BAT @ I(0, 0, H + 23.8), bevel=0.3)
    lathe(g, 'steel-zinc-plated', [(4, 25), (4, 36), (3, 37)], BAT @ I(x, y - 30, H), 12)
    return g


def positive_cable():
    """The thick cable from the front of the car, with its fuse holder that hooks over the block's side (82164)."""
    g = Geo()
    x, y = POST['plus']
    way = BAT.to_3x3()
    slab(g, 'copper', fillet([(-10, -10), (10, -10), (10, 30), (-10, 30)], [8, 8, 2, 2]), 2.2, BAT @ I(x, y - 30, H + 26), [circle(0, 0, 4.3, 14)], bevel=0.3)
    box(body := Geo(), 'plastic-black', x - 13, x + 13, y - 4, y + 34, H + 25, H + 38, 2, 2)
    box(body, 'plastic-black', x - 13, x + 13, W + 2, W + 20, H - 48, H + 36, 2.5, 2)
    g.put(body, BAT)
    a = BAT @ Vector((x, W + 11, H - 46))
    hose(g, [a, a + way @ Vector((0, 1, -36)), a + way @ Vector((10, 8, -90)), a + way @ Vector((34, 22, -140)), a + way @ Vector((70, 34, -160))], 17, 2.4, 'rubber', ridge=0.8, pitch=5)
    return g


def cover():
    """The black hood over plus (82821), with a red plus on it."""
    g = Geo()
    x, y = POST['plus']
    outline = fillet([(x - 56, y - 50), (x + 28, y - 50), (x + 28, W + 24), (x - 18, W + 24), (x - 18, y + 14), (x - 56, y + 14)], 6)
    pillow(g, 'plastic-black', BAT, outline, H + 14, H + 36, edge=6, draft=1.5, caps=(False, True))
    g.put(inside_out(pillow(Geo(), 'plastic-black', BAT, shrink(outline, 2), H + 14.5, H + 34, edge=5, draft=1.5, caps=(False, True))), I())
    for w, h in ((9, 2), (2, 9)):
        slab(g, 'label-red', rect(x - w, x + w, y - 18 - h, y - 18 + h), 0.6, BAT @ I(0, 0, H + 36), bevel=0.1)
    return g


def vent():
    """The hose for the battery's gas: an elbow on its nozzle, and a rubber plug that goes through the car's floor."""
    g = Geo()
    way = BAT.to_3x3()
    a = BAT @ Vector((-L - 6, -W + 26, H - 14))
    line = [a, a + way @ Vector((-14, 0, 0)), a + way @ Vector((-26, 0, -12)), a + way @ Vector((-30, 6, -46)), a + way @ Vector((-18, 14, -96)), a + way @ Vector((-28, 12, -140)), a + way @ Vector((-34, 9, -188))]
    drum(g, 'plastic-black', a + way @ Vector((4, 0, 0)), way @ Vector((-1, 0, 0)), 6, 20, 1.5, 16)
    hose(g, line, 11, 2.4, step=5)
    lathe(g, 'rubber', [(6, -14), (9, -12), (16, -2), (16, 2), (11, 5), (11, 9), (14, 11), (8, 22), (6, 24)], toward(line[-1], (0, -1, 0)), 24)
    return g


def label():
    """The square sign on its side: no words, a crossed-out bin as two bars."""
    g = Geo()
    place = BAT @ toward((-L + 34, -W + 2.6, 96), (0, -1, 0), (1, 0, 0))
    slab(g, 'label-white', rect(-24, 24, -38, 38, 1), 0.4, place, bevel=0.05)
    for s in (1, -1):
        slab(g, 'paint-black', rect(-34, 34, -0.8, 0.8), 0.2, place @ I(0, 0, 0.4) @ Matrix.Rotation(s * 0.95, 4, 'Z'), bevel=0.03)
    slab(g, 'paint-black', fillet([(-10, -14), (10, -14), (13, 14), (-13, 14)], 2), 0.15, place @ I(0, 0, 0.4), bevel=0.03)
    return g


# Meant: clamps grip their posts, the tray's rod goes through the bracket, and the hose sits on its nozzle.
MEANT = [*((name, '') for name in ('battery-12v-clamp-bolt', 'battery-12v-clamp-nut', 'battery-12v-tray-bolt', 'look-battery-12v-negative-nut', 'battery-12v-positive-nut')), ('battery-12v-vent-hose', 'battery-12v$'), ('battery-12v-plate', 'battery-12v$'), ('battery-12v-positive-', 'battery-12v$'), ('battery-12v-positive-', 'battery-12v-positive-'), ('battery-12v-negative-clamp', 'battery-12v$'), ('battery-12v-clamp', 'battery-12v-tray')]


def build():
    begin((0, 0, 0))
    root = 'battery-12v-area'
    node(root)
    part('battery-12v', root, BAT @ Vector((0, 0, 100)), battery(), out=[0, 0.12, 0])
    part('battery-12v-cells', 'battery-12v', BAT @ Vector((0, 0, 72)), cells())
    part('battery-12v-plate', 'battery-12v', BAT @ Vector((-L + 34, -W, 96)), label())
    part('battery-12v-tray', root, BAT @ Vector((0, 0, 0)), tray())
    part('battery-12v-clamp', root, BAT @ Vector((0, 0, H + 13)), bracket(), out=[0, 0.3, 0])
    part('battery-12v-vent-hose', root, BAT @ Vector((-L - 30, -W + 26, 120)), vent(), out=[0, 0.1, -0.12])
    x, y = POST['minus']
    part('battery-12v-negative-clamp', root, BAT @ Vector((x, y, H + 10)), negative(), out=[0, 0.2, 0.12])
    d = THIN['minus'] + 1.4
    lead = BAT.to_3x3() @ Vector((-1, 0, 0))
    screwed('battery-12v-negative-nut', root, BAT @ Vector((x, y + d / 2 + 11, H + 11.5)), lead, nut(Geo(), x, y, d), out=[0, 0.2, 0.2])
    part('battery-12v-positive-block', root, BAT @ Vector((*POST['plus'], H + 10)), positive(), out=[0, 0.24, -0.1])
    part('battery-12v-positive-cable', root, BAT @ Vector((POST['plus'][0], W, H)), positive_cable(), out=[0.1, 0.3, -0.14])
    part('battery-12v-positive-cover', root, BAT @ Vector((*POST['plus'], H + 40)), cover(), out=[0, 0.44, -0.12])
    up = (0, 1, 0)
    bolts('battery-12v-positive-nut', root, [BAT @ Vector((POST['plus'][0], POST['plus'][1] - 30, H + 28.3))], up, 'nut-9415180801', way=[0, 0.36, -0.1])
    bolts('battery-12v-clamp-nut', root, [BAT @ Vector((0, STUD[1] - 1, H + 13.7))], up, 'nut-9415180600', way=[0, 0.4, 0])
    bolts('battery-12v-clamp-bolt', root, [BAT @ Vector((0, ARM[1] + 14, H - 94.6))], up, 'bolt-91621j0612', way=[0.05, 0.22, 0])
    bolts('battery-12v-tray-bolt', root, [BAT @ Vector((a, b, -2)) for a, b in BOLTS], up, 'bolt-91621j0612', way=[0, 0.05, 0])


if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'battery-12v.glb'))
