"""
Everything that comes off for the spark plugs of a Prius Plus (ZVW40, left-hand drive): wipers, cowl, engine cover, coils, plugs.

    blender/make.sh spark-plug-area

Four frames, all in mm:
- the build's own, as kit.py has it: X to the rear, Y to the right, Z up. The file's origin is the car's, on the ground.
- the bay's: x to the car's left, y up, z to the front from the front axle, as in docs/measurements/engine-bay.md. `BAY` leads out, and
  lifts everything by `lift` and moves it back by `back`, since the scan's height counts from another car's ground (frame/CLAUDE.md).
- the engine's: x along the cylinders from number 1, y up along the cylinders, z to the front, 0 on the head cover's rim, in the middle of the plug wells. `up(x, y, z)`
  stands on it with its own z along the plugs, x along the cylinders, and y to the rear.
- the wiper link's: u from the right spindle to the left one, v up along the glass, w out along the spindles. `LINK` leads out.

Where the last two are is in layout.json, which photos.mjs and linkage.mjs read too. See CLAUDE.md beside this.
"""
import json
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
sys.path.insert(0, os.path.join(HERE, '../body'))
import field
import kit
import numpy as np
import shape
from details import has, label
from kit import Geo, begin, box, carve, cast, circle, fastener, fillet, finish, flex, lathe, loft, node, rect, revolve, size, slab, tube

with open(os.path.join(HERE, 'layout.json'), encoding='utf8') as file:
    LAYOUT = json.load(file)
with open(os.path.join(HERE, 'blades.json'), encoding='utf8') as file:
    BLADES = json.load(file)  # where the arms lie, and the glass below each blade, by blades.mjs

# ---------------------------------------------------------------- Frames

BAY = Matrix(((0, 0, -1, LAYOUT['axle'] + LAYOUT['back']), (-1, 0, 0, 0), (0, 1, 0, LAYOUT['lift']), (0, 0, 0, 1)))


def axes(x, y, z, at):
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = Vector(at)
    return m


E, L = LAYOUT['engine'], LAYOUT['link']
_c, _s = math.cos(math.radians(E['lean'])), math.sin(math.radians(E['lean']))
ENGINE = axes((1, 0, 0), (0, _c, -_s), (0, _s, _c), (E['x'], E['y'], E['z']))
_right, _left = Vector(L['right']), Vector(L['left'])
# The wells lean more than the cylinders: up here they're 18 mm behind the bores, and down there the plug has to be in the chamber's middle.
WELLS = ENGINE @ Matrix.Rotation(math.radians(-E['wells']), 4, 'X')
SPAN = (_left - _right).length
_u = (_left - _right).normalized()
_t = Vector((0, math.cos(math.radians(L['tilt'])), math.sin(math.radians(L['tilt']))))
_n = _u.cross(_t.cross(_u)).normalized()
LINK = axes(_u, _n.cross(_u), _n, _right)
UP = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))


def at(x, y, z):
    return Matrix.Translation((x, y, z))


def turn(degrees, axis='Z'):
    return Matrix.Rotation(math.radians(degrees), 4, axis)


def up(x=0, y=0, z=0):
    return at(x, y, z) @ UP


def well(k):
    """As `up`, at cylinder k + 1, leaning with its well."""
    return at(BORE * k, 0, 0) @ turn(-E['wells'], 'X') @ UP


def moved(geo, matrix):
    return Geo().put(geo, matrix)


def mount(name, parent, frame, spot, out):
    """A node that never moves, turned so that its own y looks along `out` and its x along the frame's x. Library shapes stand on it."""
    x = (frame.to_3x3() @ Vector((1, 0, 0))).normalized()
    y = (frame.to_3x3() @ Vector(out)).normalized()
    world = lambda v: Vector((v.x, -v.z, v.y))
    wanted = Matrix((world(x), world(y.cross(x)), world(y))).transposed()
    above = kit.aimed.get(parent, Matrix.Identity(3))
    thing = node(name, parent, BAY @ frame @ Vector(spot))
    thing.rotation_euler = (above.transposed() @ wanted).to_euler()
    kit.aimed[name] = wanted


meshes = {}


def many(name, parent, frame, spot, key, geo, **extras):
    """One of several equal parts that move: they share a mesh. `geo` draws it at 0, in the turned frame `frame @ spot`."""
    m = frame @ spot
    middle = BAY @ m.translation
    node(name, parent, middle, **extras)
    if key not in meshes:
        meshes[key] = node(f'look-{name}', name, middle, moved(geo, BAY @ m)).data
    else:
        node(f'look-{name}', name, middle, mesh=meshes[key])


def part(name, parent, frame, spot, geo=None, moves=False, **extras):
    """A node at a place in one of the frames. With `moves` its shape goes into look-<name>, so its origin stays on the pivot."""
    spot = BAY @ frame @ Vector(spot)
    shape = moved(geo, BAY @ frame) if geo else None
    if not moves:
        return node(name, parent, spot, shape, **extras)
    node(name, parent, spot, **extras)
    if shape:
        node(f'look-{name}', name, spot, shape)


def small(name, parent, frame, spot, shape, **extras):
    """A bolt from the library of small parts: an empty node, and an app hangs the shape on it."""
    node(name, parent, BAY @ frame @ Vector(spot), shape=shape, **extras)


I = Matrix.Identity(4)

# ---------------------------------------------------------------- Sizes

BORE = size(E['bore'], 'published', 'between two cylinders: bore 80.5 and a wall of 7')
WELL = size({'top': 29.5, 'outer': 21.5, 'inner': 16}, 'measured')
COIL = size({'whole': 176}, 'published')
STICK = size({'below': 152, 'tube': 11.7, 'boot': 8.5, 'collar': 20.5}, 'measured')
PLUG = size({'thread': 6, 'reach': 26.5, 'hex': 14}, 'published')
PLUG_TOP = size(50.6, 'measured', 'above its seat, off a picture of the NGK plug with the same thread')
SEAT = size(-124, 'guessed', 'how deep the plug sits: its tip has to be in the chamber, above the piston. The coil as measured ends 14 mm lower than this leaves room for')
CAP = size((14.2, 54.2, 70.7), 'measured')
BLADE_LEFT, BLADE_RIGHT = size(700, 'published', 'the blades on this car since 2026; blades.mjs has them'), size(400, 'published')
COIL_BOLT = [(-28.5, 18)] * 3 + [(-28, -16)]

# ---------------------------------------------------------------- Surfaces: grids that need few points


def skin(geo, mat, xs, rows, keep=lambda i, j: True, thick=2.0, sharp=35):
    """
    A sheet over a grid. `rows(x)` gives the places from the rear to the front at each x; `keep(i, j)` leaves holes. It gets a
    back, so that it's there from below too, and an edge around everything that's open.
    """
    grid = [[Vector(p) for p in rows(x)] for x in xs]
    n, m = len(grid), len(grid[0])
    flat = {}
    for i in range(n - 1):
        for j in range(m - 1):
            a, b, c, d = grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]
            way = (c - a).cross(d - b)
            if keep(i, j) and way.length > 0.5:
                flat[i, j] = way.normalized()
    lean = {}
    for (i, j), way in flat.items():
        for spot in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)):
            lean[spot] = lean.get(spot, Vector()) + way
    index = {spot: k for k, spot in enumerate(lean)}
    top = [grid[i][j] for i, j in index]
    below = [grid[i][j] - lean[i, j].normalized() * thick for i, j in index]
    faces = [tuple(index[s] for s in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))) for i, j in flat]
    geo.add(top, faces, mat, sharp=sharp)
    geo.add(below, [f[::-1] for f in faces], mat, sharp=sharp)
    edges = {(f[k], f[(k + 1) % 4]) for f in faces for k in range(4)}
    count = len(top)
    geo.add(top + below, [(b, a, a + count, b + count) for a, b in edges if (b, a) not in edges], mat, sharp=1)
    return geo


def smooth(x, a, b):
    t = max(0, min(1, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def bump(x, a, b, soft):
    return smooth(x, a, a + soft) * (1 - smooth(x, b - soft, b))


# The cowl's long lines across the car, each (y, z) at x: fitted to two or three photos each.


def glass(x):
    """The cowl's rear edge: right below the rubber under the windshield's lower edge, wherever the body's skins have that."""
    up, front = shape.windshield_foot(x)
    return up - 20.5 - LAYOUT['lift'], front + 3 + LAYOUT['axle'] + LAYOUT['back']


def ridge(x):
    t = x / 600
    return 1003 + 6 * t - 13 * t**4, 29 - 108 * t**2 + 30 * t**4


def seal(x):
    t = x / 600
    return 972 - 7 * t**4, 111 - 86 * t**2 - 25 * t**4


def lip(x):
    t = x / 600
    return 925 - 32 * t**2, 142 - 114 * t**2


def mix(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


# ---------------------------------------------------------------- Cowl plastic

SLOT, OPEN = size((10, 4.6), 'measured', 'how far apart the slots are, and how wide: this car\'s photo from the front, whose camera is known. 42 slots on 422 mm')
LOUVER_XS = [-613, -590, -570] + [x + d for x in range(-550, 592, SLOT) for d in (0, OPEN)] + [598, 613]
PANEL = [0, 0.14, 0.24, 0.30, 0.40, 0.46, 0.56, 0.66, 0.86, 1]
# Down the front: four rows of slots, each with a lip below. By the same photo, all along the car within 0.02.
WALL = [0.12, 0.235, 0.27, 0.30, 0.365, 0.48, 0.505, 0.53, 0.57, 0.68, 0.71, 0.74, 0.79, 0.90, 1]
LIPS = (0.27, 0.505, 0.71)
ROWS = {0: ((-551, 370), (428, 591)), 4: ((-551, 258),), 8: ((-551, 248),), 12: ((-551, 240),)}


def louver_rows(x):
    g, r, s, l = glass(x), ridge(x), seal(x), lip(x)
    valley = 967 + 8 * (x / 600) ** 2
    low = (936, r[1] + (s[1] - r[1]) * 0.62)
    # Where the brake fluid tank stands, the front hangs higher.
    k = bump(x, 318, 548, 60)
    l = mix(l, (s[0] - 24, s[1] + 8), k)
    out = []
    for f in PANEL[:-1]:
        y = g[0] + (valley - g[0]) * min(1, f / 0.66) if f <= 0.66 else valley + 9
        out.append((y, g[1] + (r[1] - g[1]) * f))
    out.append(r)
    out += [(y - 0.6, z + 2.4) if f in LIPS else (y, z) for f in WALL for y, z in (mix(r, low, f),)]
    out += [(s[0] - 13, s[1] - 10), (s[0] - 8, s[1] - 4), (s[0] - 8, s[1] + 4), (l[0] + 8, l[1] - 7), (l[0], l[1])]
    return [(x, *p) for p in out]


def louver():
    first = len(PANEL)
    holes = [(L['right'][0], _right), (L['left'][0], _left)]

    def keep(i, j):
        x = (LOUVER_XS[i] + LOUVER_XS[i + 1]) / 2
        middle = [sum(p[k] for p in (louver_rows(LOUVER_XS[a])[b] for a in (i, i + 1) for b in (j, j + 1))) / 4 for k in range(3)]
        if j < first - 1 and any((Vector(middle) - spot).length < 24 or (LINK.inverted() @ Vector(middle) - LINK.inverted() @ spot).to_2d().length < 27 for _, spot in holes):  # round about each spindle's axis, however high the plastic is there
            return False
        if abs(LOUVER_XS[i + 1] - LOUVER_XS[i] - OPEN) > 0.01:
            return True
        # One more row behind the ridge, where it falls to the panel.
        if j == first - 2:
            return not -551 < x < -60
        return not any(a < x < b for a, b in ROWS.get(j - first, ()))

    geo = skin(Geo(), 'plastic-black-grained', LOUVER_XS, louver_rows, keep, 2.2)
    for _, spot in holes:
        ring = Geo()
        slab(ring, 'plastic-black-grained', circle(0, 0, 33, 24), 1.6, I, [circle(0, 0, 18, 20)], 0.4)
        geo.put(ring, LINK @ at(*(LINK.inverted() @ spot)) @ at(0, 0, -1))
    # Its ears at both ends, which the push clips go through.
    for s in (-1, 1):
        skin(geo, 'plastic-black-grained', [598, 630, 647] if s > 0 else [-647, -630, -598], lambda x: [(x, 906, 6), (x, 899, 22), (x, 898, 56)], thick=2.2)
    return geo


def hood_seal():
    line = [(x, seal(x)[0], seal(x)[1]) for x in range(-600, 601, 75)]
    return tube(Geo(), 'rubber', line, 8.5, 55, 8)


def side_cover(s):
    """The small corner piece between the cowl and the fender."""
    xs = [s * 621, s * 634, s * 648][::s]  # its inner edge leaves the wiper arm's root free
    rows = lambda x: [(x, glass(x)[0], glass(x)[1]), (x, 1001 + (abs(x) - 612) * 0.2, -115), (x, 986, -65)]
    return skin(Geo(), 'plastic-black-grained', xs, rows, thick=2.2)


def push_clip():
    geo = Geo()
    lathe(geo, 'plastic-black', [(4, 0), (9, 0), (9, 1.6), (4.5, 2.6)], I, 14)
    lathe(geo, 'plastic-black', [(3.6, -1), (3.6, 14), (1.5, 18)], turn(180, 'X'), 8)
    return geo


# ---------------------------------------------------------------- Metal tray


def tray_front(x):
    """Its front edge: under the plastic's, with a deep bay around the brake fluid tank."""
    y, z = lip(x)
    k = bump(x, 285, 566, 105)
    return y - 9 - 12 * k, z - 6 - k * (z + 28)


def tray_rows(x):
    t = x / 600
    y1, z1 = tray_front(x)
    y0, z0 = 856 + 35 * t**2, -194 - 12 * t**2
    # Both ends are shallow in the photos: they lie over the strut towers, whose nuts reach 897. Over the brake booster it's a little higher too.
    floor = 851 + 50 * smooth(abs(x), 425, 482) - 14 * smooth(abs(x), 625, 655) + 6 * bump(x, 280, 345, 28)
    front = min(z1 - 84, 34)
    front = max(front, -120)
    inner = (floor, z0 + 34)
    ends = smooth(abs(x), 440, 490)
    return [(x, *p) for p in ((y0 + 14, z0 - 4), (y0, z0), (y0, z0 + 16), inner, mix(inner, (floor + 5, front), 0.33), mix(inner, (floor + 5, front), 0.66), (floor + 3, front), (y1 - 26 + 32 * ends, z1 - 52), (y1 - 5 + 14 * ends, z1 - 24), (y1 + 8 * ends, z1 - 14), (y1 + 8 * ends, z1))]


TRAY_XS = [-659, -640, -615, -585, -550, -500, -430, -424, -388, -360, -290, -220, -150, -80, -10, 60, 130, 200, 260, 300, 325, 345, 362, 380, 388, 406, 424, 445, 468, 490, 508, 526, 545, 566, 590, 615, 640, 655]


def to_link(p):
    return LINK.inverted() @ Vector(p)


DRAIN = size((388, 424), 'measured', 'holes in the tray for the rain: how far from the middle')


def tray():
    # Used trays have a long hole with a chute near each end of their rear groove, 450 mm to each side by a straight photo. In ours the groove rises
    # over the strut towers there, so they are at its lowest place, 45 mm further in.
    hole = lambda i, j: j == 3 and DRAIN[0] <= abs(TRAY_XS[i] + TRAY_XS[i + 1]) / 2 <= DRAIN[1]
    geo = skin(Geo(), 'paint-black', TRAY_XS, tray_rows, keep=lambda i, j: not hole(i, j), thick=1.2)
    for s in (1, -1):
        (_, y, z0), (_, _, z1) = tray_rows(s * DRAIN[0])[3:5]
        z1 = min(z1, z0 + 40)
        a, b = sorted((s * DRAIN[0], s * DRAIN[1]))
        for one in ([(a, z0), (b, z0)], [(a, z1), (b, z1)]):
            skin(geo, 'paint-black', [a, b], lambda x: [(x, y + 1, one[0][1]), (x, y - 22, one[0][1])], thick=1)
        for x in (a, b):
            skin(geo, 'paint-black', [x, x + 1], lambda q: [(q, y + 1, z0), (q, y - 22, z0), (q, y - 22, z1), (q, y + 1, z1)], thick=1)
    # The brackets that the wiper link is bolted to: one on the floor, one at the left end.
    foot = LINK @ Vector((*L['mountRight'][:2], L['mountRight'][2] - 13))
    x, y, z = foot
    skin(geo, 'paint-black', [x - 55, x - 52, x - 40, x - 8, x + 8, x + 40, x + 52, x + 55], lambda q: [(q, 852, -85), (q, y - 2 if abs(q - x) < 53 else 852, -62), (q, y + 4 if abs(q - x) < 53 else 854, z - 14), (q, y - 10 if abs(q - x) < 53 else 854, z + 14), (q, y - 34 if abs(q - x) < 53 else 854, 34), (q, 854, 50)], thick=1.5, sharp=20)
    x, y, z = LINK @ Vector((*L['mountLeft'][:2], L['mountLeft'][2] - 13))
    skin(geo, 'paint-black', [x - 24, x, x + 14], lambda q: [(q, 880, -170), (q, y - 14, z - 26), (q, y + 13, z + 26), (q, 884, 0)], thick=1.5, sharp=20)
    return geo


def insulator():
    """The felt mat under the tray's middle."""
    xs = [-330, -250, -150, -50, 50, 150, 230, 285]
    return skin(Geo(), 'rubber', xs, lambda x: [(x, 848, -150), (x, 848, -60), (x, 849, 8), (x, 871, 48)], thick=6)


def reinforcement():
    xs = [27, 29, 40, 54, 65, 67]
    hump = lambda x, y: y + (11 if 38 < x < 56 else 0)
    return skin(Geo(), 'paint-black', xs, lambda x: [(x, 905, -214), (x, hump(x, 882), -206), (x, hump(x, 866), -170), (x, hump(x, 860), -130), (x, 855, -112), (x, 855, -88)], thick=1.6, sharp=20)


TRAY_BOLTS = [((-601, 893, -205), 0), ((-83, 858, -186), 0), ((222, 862, -188), 0), ((600, 893, -207), 0), ((-622, 902, 32), 0), ((-650, 884, -36), 0), ((624, 902, 32), 0), ((645, 884, -16), 0)]
REINFORCEMENT_BOLTS = [((47, 855, -100), 'up'), ((35, 894, -212), 'front'), ((59, 894, -212), 'front')]


def small_bolt():
    """90119-06786 and 90119-06864: M6 with a fixed washer. Only the thread is known from the number."""
    return fastener(Geo(), I, 10, 5.4, 6, 16, 16)


# ---------------------------------------------------------------- Wiper link

LEVER_W, CRANK_W, ROD_W, TIE_W, TUBE_W = -62, -84, -73, -48, -98
D = SPAN


def bar(geo, mat, points, w0, w1, wide=9):
    """A flat lever around its pins, in the link's u and v."""
    a, b = Vector(points[0]), Vector(points[-1])
    way = (b - a).normalized()
    side = Vector((-way.y, way.x)) * wide
    outline = [a - side, *(b + (side * -math.cos(k) + way * wide * math.sin(k)) for k in (0, 0.6, 1.2, 1.57, 1.94, 2.54, 3.14)), a + side, *(a + (side * math.cos(k) - way * wide * math.sin(k)) for k in (0.6, 1.2, 1.57, 1.94, 2.54))]
    return slab(geo, mat, outline, w1 - w0, at(0, 0, w0), (), 0.6)


def ball(geo, spot, w, mat='plastic-white'):
    return lathe(geo, mat, [(6.5, -5), (8.5, -1), (8, 3), (5, 6)], at(*spot, w), 12)


def rod(p, q, w):
    geo = Geo()
    a, b = Vector((*p, w)), Vector((*q, w))
    way = (b - a).normalized()
    tube(geo, 'steel-galvanized', [a + way * 16, a.lerp(b, 0.5), b - way * 16], 5.5, 400, 8)
    for end in (a, b):
        revolve(geo, 'steel-galvanized', [(6.5, -4), (12, -4), (12, 4), (6.5, 4)], at(*end), 14)
        ball(geo, end[:2], w)
    return geo


def link_frame():
    geo = Geo()
    tube(geo, 'steel-galvanized', [(6, -4, -42), (30, -10, -60), (62, -11, TUBE_W + 4), (100, -11, TUBE_W), (200, -11, TUBE_W), (270, -11, TUBE_W), (D - 128, -11, TUBE_W + 6), (D - 80, -10, -72), (D - 36, -8, -50), (D - 6, -4, -42)], 12, 22, 10)
    for u, end in ((0, L['mountRight']), (D, L['mountLeft'])):
        revolve(geo, 'steel-galvanized', [(8.2, -56), (13, -56), (13, -8), (8.2, -8)], at(u, 0, 0), 16)
        bar(geo, 'steel-galvanized', [(u, 0), end[:2]], -58, -46, 10)
        # The rubber that the bolt goes through.
        revolve(geo, 'rubber', [(4.2, -12), (13, -12), (14.5, -8), (12, -3), (14.5, 3), (13, 8), (4.2, 8)], at(*end), 16)
        # The black shield over the spindle.
        revolve(geo, 'plastic-black', [(17, -6), (19, -6), (36, -34), (34, -34)], at(u, 0, 0), 14, start=195, end=345)
    return geo


def motor():
    geo = Geo()
    mat = 'aluminum-cast'
    (u, v), low = L['shaft'], -120
    gear = [Vector(p) for p in ((94, 12), (112, 2), (140, 4), (170, -4), (200, 6), (216, 30), (206, 70), (190, 88), (120, 88), (98, 74))]
    slab(geo, mat, fillet(gear, 8, 3), 20, at(0, 0, -109), (), 1.5)
    slab(geo, 'plastic-black', fillet([p + (Vector((155, 44)) - p) * 0.08 for p in gear], 12, 3), 12, at(0, 0, low), (), 3)
    lathe(geo, mat, [(15, -98), (13, -90), (9, -88)], at(u, v, 0), 16)
    # The motor's can lies along the tube.
    lie = at(94, 44, -103) @ turn(-90, 'Y')
    lathe(geo, 'paint-black', [(29, 0), (29, 4), (25, 8), (25, 58), (22, 62), (7, 63), (6, 72)], lie, 22)
    lathe(geo, mat, [(27, -9), (30, -3), (30, 0)], lie, 22)
    # The saddle that holds the tube.
    box(geo, mat, 138, 196, -26, 4, TUBE_W - 13, TUBE_W + 8, 3)
    box(geo, 'plastic-black', 206, 240, 48, 76, low + 6, low + 26, 2)
    # The bracket with the rubber pin, which slides into the body behind it.
    ru, rv, rw = L['rubber']
    slab(geo, 'steel-galvanized', [(ru - 30, 76), (ru + 30, 76), (ru + 22, rv - 8), (ru - 22, rv - 8)], 3, at(0, 0, rw - 2), (), 0.5)
    return lathe(geo, 'rubber', [(12, 0), (12, 5), (8, 7), (8, 13), (11, 15), (10, 20), (5, 23)], at(ru, rv - 10, rw) @ turn(-90, 'X'), 14)


def crank():
    geo = bar(Geo(), 'steel-galvanized', [L['shaft'], L['crank']], CRANK_W - 2, CRANK_W + 2, 11)
    lathe(geo, 'steel-zinc-plated', [(7, CRANK_W + 2), (7, CRANK_W + 7), (6, CRANK_W + 8)], at(*L['shaft'], 0), 6)
    # The spring takes the play out of the joints, so that the arms don't knock where they turn around.
    a, b = Vector((*L['shaft'], CRANK_W + 6)), Vector((*L['crank'], CRANK_W + 6))
    aside = Vector((0, 0, 1)).cross((b - a).normalized()) * 9
    spring(geo, a.lerp(b, 0.05) + aside, a.lerp(b, 0.72) + aside, 3.4, 1.3, 8)
    return has(geo, 'machined', 'bolts')


def motor_clamp():
    """The curved plate that presses the motor's saddle onto the tube, with its two long bolts."""
    geo = Geo()
    lie = axes(Vector((0, -1, 0)), Vector((0, 0, 1)), Vector((-1, 0, 0)), (167, -11, TUBE_W))
    revolve(geo, 'steel-galvanized', [(12.2, -30), (14.4, -30), (14.4, 30), (12.2, 30)], lie, 28, start=-80, end=48)
    for u in (149, 185):
        box(geo, 'steel-galvanized', u - 9, u + 9, -36, -24, TUBE_W - 1.4, TUBE_W, 0.6)
        lathe(geo, 'steel-zinc-plated', [(5, TUBE_W), (5, TUBE_W + 1), (5, TUBE_W + 1), (5.4, TUBE_W + 5.4), (4.8, TUBE_W + 6)], at(u, -34, 0), 6)
        lathe(geo, 'steel-zinc-plated', [(3, TUBE_W - 3.4), (3, TUBE_W - 2)], at(u, -31, 0), 8)
    return has(geo, 'bolts', 'pressing')


def spindle(u, side):
    geo = Geo()
    lathe(geo, 'steel-bare', [(8, LEVER_W - 2), (8, 2), (7.2, 3), (6.6, 17), (5, 18), (5, 27), (4.2, 28)], at(u, 0, 0), 16)
    if side == 'left':
        tie, pin = (Vector((u, 0)) + Vector(L[k]) for k in ('tieLeft', 'rodPin'))
        bar(geo, 'steel-galvanized', [(u, 0), tie], LEVER_W - 2, LEVER_W + 2, 13)
        bar(geo, 'steel-galvanized', [tie, pin], LEVER_W - 2.2, LEVER_W + 1.8, 11)
    else:
        bar(geo, 'steel-galvanized', [(u, 0), L['tieRight']], LEVER_W - 2, LEVER_W + 2, 12)
    return geo


# ---------------------------------------------------------------- Wiper arms

ARMS = {
    # In the link's u and v from the spindle: the hinge, and where the hook holds the blade. `w`: at the hinge, in between, and the clip on the blade's back.
    side: {'u': u, 'hinge': one['hinge'], 'hook': one['hook'], 'w': (42.5, middle, one['rest'][0] + 17), 'slope': one['slope'], 'halves': one['halves'], 'rest': one['rest'], 'bow': bow}
    for (side, one), u, middle, bow in zip(BLADES.items(), (0, D), (38.5, 45.5), (12, 26))
}


def spring(geo, a, b, radius, wire, turns, mat='steel-bare'):
    """A coil spring from `a` to `b`, with a straight hook at each end."""
    a, b = Vector(a), Vector(b)
    way = (b - a).normalized()
    side = way.orthogonal().normalized()
    up = way.cross(side)
    n = int(turns * 9)
    line = [a.lerp(b, 0.12 + 0.76 * k / n) + (side * math.cos(2 * math.pi * turns * k / n) + up * math.sin(2 * math.pi * turns * k / n)) * radius for k in range(n + 1)]
    return tube(geo, mat, [a, a.lerp(b, 0.09), *line, a.lerp(b, 0.91), b], wire / 2, 4, 5)


def along(points, widths, talls, geo, mat='paint-black'):
    """A pressed channel with broken edges through places in the link's frame."""
    sections = []
    points = [Vector(p) for p in points]
    for k, p in enumerate(points):
        way = (points[min(k + 1, len(points) - 1)] - points[max(k - 1, 0)]).normalized()
        side = Vector((0, 0, 1)).cross(way).normalized()
        high = way.cross(side)
        a, h = widths[k] / 2, talls[k]
        # Pressed steel, open below, where the spring lies.
        sections.append([p + side * s * a + high * z for s, z in ((-1, 0), (-1, h * 0.55), (-0.6, h), (0.6, h), (1, h * 0.55), (1, 0), (0.86, 0), (0.86, h * 0.5), (0.5, h - 1.8), (-0.5, h - 1.8), (-0.86, h * 0.5), (-0.86, 0))])
    return loft(geo, mat, sections)


def arm_head(one):
    geo, u = Geo(), one['u']
    hu, hv = one['hinge']
    w = one['w'][0]
    foot = 6 if u == 0 else 8.4  # over the cowl's plastic
    revolve(geo, 'paint-black', [(7.4, foot), (15, foot), (16.5, foot + 1.6), (16.5, 17), (9, 17), (7.4, 15)], at(u, 0, 0), 20)
    along([(u - 10, hv * 0.1, 15), (u - 32, hv * 0.34, 30), (u + hu * 0.62, hv * 0.62, w - 7), (u + hu, hv, w - 7)], [27, 24, 25, 25], [8, 9, 12, 14], geo)
    return geo


def arm_cap(one):
    geo, u = Geo(), one['u']
    hu, hv = one['hinge']
    way = math.degrees(math.atan2(hv, hu))
    outline = [Vector((14 * math.cos(math.radians(d)), 14 * math.sin(math.radians(d)))) for d in range(-90, 91, 20)] + [Vector((-24, 13)), Vector((-24, -13))]
    return slab(geo, 'plastic-black', outline, 11, at(u, 0, 19) @ turn(way + 180), (), 2.5, both=False)


def arm_outer(one):
    geo, u = Geo(), one['u']
    a, b = Vector(one['hinge']), Vector(one['hook'])
    w0, w1, w2 = one['w']
    bow = Vector((0, one['bow']))

    def spot(t, w):
        p = a.lerp(b, t) - bow * math.sin(math.pi * min(1, t / 0.85)) * (1 if t < 0.85 else 0)
        return (u + p.x, p.y, w)

    along([spot(0, w0 - 7), spot(0.12, w0 - 2), spot(0.3, w0 * 0.45 + w1 * 0.55 - 2), spot(0.5, w1 - 2), spot(0.68, w1 - 1)], [29, 30, 27, 21, 13], [14, 13, 11, 9, 7], geo)
    # The spring that presses the blade onto the glass, from the hinge's far side to a pin in the arm, and the hinge's pin.
    spring(geo, spot(0.03, w0 - 4), spot(0.34, w0 * 0.4 + w1 * 0.6 + 1), 4.6, 1.6, 17)
    way = (b - a).normalized()
    pin = at(u + a.x, a.y, w0) @ turn(math.degrees(math.atan2(way.y, way.x))) @ turn(90, 'X')
    lathe(geo, 'steel-zinc-plated', [(3.4, -15.6), (3.4, 15.6), (2.6, 16.4)], pin, 12)
    # A flat bar, riveted into the arm and bent into a hook at its end.
    bar_ = [spot(0.6, w1 + 1.5), spot(0.72, w1 + 1.5), spot(0.84, w1 + 1.5), spot(0.9, (w1 + w2) / 2 + 2), spot(0.95, w2 + 1), spot(1.0, w2 + 1), spot(1.02, w2)]
    line = [Vector(p) for p in bar_]
    rows = []
    for k, p in enumerate(line):
        ahead = (line[min(k + 1, len(line) - 1)] - line[max(k - 1, 0)]).normalized()
        side = Vector((0, 0, 1)).cross(ahead).normalized()
        rows.append([p + side * x + ahead.cross(side) * z for x, z in ((-4.5, 0), (4.5, 0), (4.5, 3), (-4.5, 3))])
    loft(geo, 'paint-black', rows)
    lathe(geo, 'paint-black', [(3, 0), (2, 1.6)], at(*spot(0.64, w1 + 5.6)), 10)
    return has(geo, 'bolts', 'pressing', 'holes')


# The blade across: y to its lower side, z up from the glass. A steel strip on each side of the rubber's neck keeps it bent, and the cover is a spoiler.
LIP = [(-0.5, 0.1), (0.5, 0.1), (0.9, 4), (1.6, 6.4), (3.6, 7), (3.6, 8.2), (1.1, 8.6), (1.1, 10), (3.4, 10), (3.4, 11.6), (-3.4, 11.6), (-3.4, 10), (-1.1, 10), (-1.1, 8.6), (-3.6, 8.2), (-3.6, 7), (-1.6, 6.4), (-0.9, 4)]
COVER = [(-7, 8.8), (-7.6, 11), (-6, 14), (0.5, 21), (2.5, 21.4), (4.4, 19), (7.4, 11.4), (7, 8.8), (5.4, 8.8), (5.4, 12.2), (-5.4, 12.2), (-5.4, 8.8)]


def blade_spot(one, x, y, z):
    """A place of the blade at rest: `x` from its hook outward, `y` to its lower side, `z` over the glass that's below it."""
    c, m, near, far = one['rest']
    way = Vector(one['slope'])
    side = Vector((way.y, -way.x))
    return Vector((*(Vector((one['u'] + one['hook'][0], one['hook'][1])) + way * x + side * y), c + m * x + (near if x < 0 else far) * x * x + z))


def drawn(geo, one, mat, section, x0, x1, ends=()):
    """`section` pulled along the blade. `ends`: (x, how big) where it gets smaller."""
    n = max(2, int(abs(x1 - x0) / 12))
    xs = sorted({x0 + (x1 - x0) * k / n for k in range(n + 1)} | {x for x, _ in ends}, reverse=x1 < x0)
    big = dict(ends)
    low = min(z for _, z in section)
    return loft(geo, mat, [[blade_spot(one, x, y * big.get(x, 1), low + (z - low) * big.get(x, 1)) for y, z in section] for x in xs])


def blade_clip(one):
    """The blade's middle: a housing with the slot for the arm's hook, and the button that lets go of it."""
    geo = Geo()
    drawn(geo, one, 'plastic-black', [(-8.6, 8.4), (-9.2, 11), (-7.4, 17), (-6, 24), (6, 24), (7.4, 17), (9.2, 11), (8.6, 8.4)], -30, 30, ((-30, 0.86), (-27, 1), (27, 1), (30, 0.86)))
    drawn(geo, one, 'plastic-gray', [(-4.4, 23.6), (-4, 26), (4, 26), (4.4, 23.6)], 8, 24)
    for side in (-1, 1):
        lathe(geo, 'plastic-black', [(3.4, 0), (3.4, 1.4), (2.6, 2)], axes(Vector((0, 0, 1)), Vector((-side * one['slope'][0], -side * one['slope'][1], 0)), Vector((side * one['slope'][1], -side * one['slope'][0], 0)), blade_spot(one, 0, side * 7.6, 15)), 12)
    return has(geo, 'molding', 'holes')


def blade_half(one, outward):
    """One half: its cover with the joint in its middle and its end cap, both steel strips, and the rubber."""
    end = one['halves'][1] if outward else -one['halves'][0]
    s = 1 if outward else -1
    cover, strips, rubber = Geo(), Geo(), Geo()
    middle = end * 0.52
    drawn(cover, one, 'plastic-black', COVER, 31 * s, middle - s * 0.6)
    drawn(cover, one, 'plastic-black', [(y * 0.93, z - 0.5 if z > 9 else z) for y, z in COVER], middle - s, middle + s)
    drawn(cover, one, 'plastic-black', COVER, middle + s * 0.6, end - s * 14)
    cap = [(-7.8, 7.6), (-8.2, 11), (-6.4, 14.4), (0.4, 21.6), (2.6, 22), (4.8, 19.4), (8, 11.4), (7.8, 7.6)]
    drawn(cover, one, 'plastic-black', cap, end - s * 13.6, end + s * 2, ((end - s * 4, 0.92), (end, 0.72), (end + s * 2, 0.5)))
    for y in (-2.5, 2.5):
        drawn(strips, one, 'steel-bare', [(y - 1.3, 8.8), (y + 1.3, 8.8), (y + 1.3, 9.8), (y - 1.3, 9.8)], 0, end - s * 3)
    drawn(rubber, one, 'rubber', LIP, 0, end - s * 1)
    return has(cover, 'molding', 'clips'), strips, has(rubber, 'molding')


def arm_nut():
    """90182-10006: M10, and Toyota's 14 mm wrench."""
    geo = Geo()
    revolve(geo, 'steel-zinc-plated', [(5.1, 0), (9.6, 0), (9.6, 1.6), (5.1, 1.6)], I, 18)
    return lathe(geo, 'steel-zinc-plated', [(14 / math.sqrt(3), 1.5), (14 / math.sqrt(3), 8.6), (7, 9.6)], I, 6)


# ---------------------------------------------------------------- Engine cover

#: Ridge and hollow together, and the ridge alone: counted over eleven in a photo of this car's cover with a known camera (blender/our-bay.mjs).
RIB, RIDGE = 13.9, 7.2
SLOPE = math.tan(math.radians(E['lean']))
RECESS = (-309, -192, 109, 225)


def cover_edge(x):
    """Its rear and front edge at x."""
    rear = 83 if -300 <= x <= -8 else 126 if x > 8 else 126 - 43 * max(0, 1 - (x + 8) / 16) if x > -8 else 112 + (-300 - x) * 0.38
    front = 277 if x > -278 else 277 - 49 * smooth(-x, 278, 325)
    return rear, front


def cover_height(z):
    points = [(83, 845), (124, 845), (133, 868), (150, 875), (192, 875), (215, 872), (233, 865), (255, 846), (277, 825)]
    for (a, ya), (b, yb) in zip(points, points[1:]):
        if z <= b:
            return ya + (yb - ya) * max(0, (z - a) / (b - a))
    return points[-1][1]


def engine_cover():
    """
    One molded sheet in silver paint. Hollows run across it, and end in front of the plate, behind the emblem, and at the pocket around the oil cap.
    Its left and right ends roll over into short walls, and the wide hose from the air box comes out through a gap in front.
    """
    mat = 'wheel-silver'
    zs = np.linspace(60, 300, 481)
    soft = np.convolve(np.pad([cover_height(z) for z in zs], 20, 'edge'), np.hanning(27) / np.hanning(27).sum(), 'same')[20:-20]
    step = lambda x: field.ramp(-x, 278, 325)
    pocket = np.array([[p.x, p.y] for p in fillet([Vector(p) for p in ((RECESS[0], RECESS[2]), (RECESS[1], RECESS[2]), (RECESS[1], RECESS[3]), (RECESS[0], RECESS[3]))], 17, 5)])

    def base(p):
        x, z = p[:, 0], p[:, 1]
        # On the right end, the front face starts 49 mm further back.
        z = z + step(x) * np.maximum(0, z - 192) * 49 / 40
        ends = np.minimum(x + 392 + 5, 174 - x)
        return np.interp(z, zs, soft) - 13 + field.rounding(np.clip(ends, 0, 13), 13) - 2 * field.ramp(-x, 330, 392)

    top = field.Relief(base)
    hollow = lambda x, z0, z1, wide=RIB - RIDGE: top.field([(x, z0), (x + wide, z0), (x + wide, z1), (x, z1)], -2.6, 1.7, 1.6)
    for k in range(24):
        x = -180 + RIB * k + RIDGE
        if x > 72:
            hollow(x, 100, 300)
        elif x > -45:
            hollow(x, 131, 229)
        elif x > -127:
            hollow(x, 131, 236 if -110 < x < -62 else 246)
            hollow(x, 262 if -110 < x < -62 else 256, 300)
        elif x > -146:
            hollow(x, 131, 300)
        else:
            hollow(x, 131, 243)
    for k in range(7):
        hollow(-296 + 14.4 * k, 229, 300, 7.2)
    for k in range(5):
        hollow(-382 + 14.6 * k, 128 if k else 134, 211, 7.0)
    drawn = top.__call__
    # Two lines per hollow, its rim and its foot: a third between them would be thinned out.
    bends = lambda: [one for k, one in enumerate(top.lines(4.0)) if k % 3 != 1]

    def low(p):
        y = drawn(p)
        in_ = np.where(field.within(p, pocket), field.off(p, pocket), 0)
        floor = 810 + (p[:, 1] - 155) * SLOPE
        # Its rear wall lies back, and the others stand steep.
        part = field.ramp(in_, 0.5, 9 + 12 * field.ramp(150 - p[:, 1], 0, 40))
        return y * (1 - part) + floor * part

    class Cover(field.Relief):
        def __call__(self, p):
            return low(p)

        def lines(self, step=5.0):
            shrink = [field.even(pocket, 5) * (1 - k) + np.array([-250.5, 167]) * k for k in (0.03, 0.08, 0.14, 0.2, 0.27)]
            return bends() + shrink + [np.stack([np.full(40, x), np.linspace(100, 275, 40)], 1) for x in (-390, -387, -382, 172, 169, 164)]

    front, rear = [], []
    xs = [-392, -380, -360, -340, *np.arange(-326, -276, 6), -270, -240, -215, -192]
    front = [(x, cover_edge(x)[1]) for x in xs] + [(-191.5, 259.4), (-146.5, 259.4), (-146, 277)] + [(x, 277) for x in range(-130, 174, 16)] + [(174, 277)]
    rear = [(174, 128)] + [(x, 126) for x in range(160, 8, -16)] + [(8, 126), (-1, 100), (-10, 83)] + [(x, 83) for x in range(-24, -300, -16)] + [(x, cover_edge(x)[0]) for x in (-302, -330, -360, -380, -392)]
    line, hole, geo = np.array(front + rear, float), field.disc(-253, 157, 39, 40), Geo()
    points, faces = field.mesh(line, (hole,), 8, (1.5,), Cover(base).lines())
    # Edges by angle: a hollow's wall is one narrow strip, whose own light would get lost in smooth normals.
    field.lay(geo, mat, points, faces, low, False, True)
    field.lay(geo, mat, points, faces, lambda p: low(p) + 2.5, True, True)
    for loop, turned in ((line, False), (hole, True)):
        y, n = low(loop), len(loop)
        geo.add([Vector((p[0], h + up, p[1])) for up in (0, 2.5) for p, h in zip(loop, y)], [(i, (i + 1) % n, n + (i + 1) % n, n + i)[:: -1 if turned else 1] for i in range(n)], mat)
    # Three white marks behind the plate, each at the end of a comb of fine lines.
    for x in (64, 78.5, 93):
        y = float(low(np.array([[x, 201.0]]))[0]) + 2.5
        geo.add([Vector((x + a, y + 0.9, 201 + b)) for a, b in ((-3.6, -3), (3.6, -3), (3.6, 3), (-3.6, 3))], [(0, 3, 2, 1)], 'label-white')
    for x, z0, z1, way, deep in ((-392, cover_edge(-392)[0], cover_edge(-392)[1], 1, 1.5), (174, 128, 277, -1, 24)):
        rows = []
        for z in np.linspace(z0, z1, 24):
            y = float(low(np.array([[x, z]], float))[0]) + 2.4
            rows.append([(x, y, z), (x + 0.8 * way, y - deep, z), (x + 3.2 * way, y - deep, z), (x + 2.4 * way, y - 1, z)])
        loft(geo, mat, rows)
    return geo


def ellipse_ring(geo, mat, place, x, y, rx, ry, wide, high, thin=0.55):
    """A flat, polished ring that swells: `wide` at its sides, and `thin` times that above and below."""
    rows = []
    for d in range(0, 361, 8):
        c, s_ = math.cos(math.radians(d)), math.sin(math.radians(d))
        w = wide * (thin + (1 - thin) * c * c) / 2
        rows.append([place @ Vector((x + (rx + a * w) * c, y + (ry + a * w) * s_, z)) for a, z in ((-1, 0), (-0.8, high * 0.75), (0, high), (0.8, high * 0.75), (1, 0))])
    return loft(geo, mat, rows, (False, False))


def cover_plate():
    """The plate in front, set into the cover, with its words, and Toyota's rings beside it. Both measured: 107 by 59, and 75 by 50 mm."""
    a, b = Vector((0, cover_height(233) + 2.5, 233)), Vector((0, cover_height(274) + 2.5, 274))
    way = (b - a).normalized()
    out = Vector((1, 0, 0)).cross(-way)
    middle = a.lerp(b, 0.5) + out * 2.6
    m = axes((1, 0, 0), -way, out, (15.5, *middle.yz))
    geo = slab(Geo(), 'wheel-silver', rect(-55, 55, -30.5, 30.5, 2, 3), 1.6, m, (), 0.5)
    slab(geo, 'paint-black', rect(-53.8, 53.8, -29.4, 29.4, 1.2, 2), 0.15, m @ Matrix.Translation((0, 0, 1.6)), (), 0.05)
    label(geo, m @ Matrix.Translation((-1.5, -1.5, 1.8)), 'hybrid-synergy-drive', 106.4)
    m = axes((1, 0, 0), -way, out, (-85, *(middle + out * 0.8).yz))
    for x, y, rx, ry, wide, thin in ((0, 0, 35.5, 23.5, 5.0, 0.6), (0, 0.5, 8.2, 21.5, 5.4, 0.55), (0, 11.2, 24.5, 9.8, 4.6, 0.8)):
        ellipse_ring(geo, 'chrome', m, x, y, rx, ry, wide, 2.4, thin)
    return geo


# ---------------------------------------------------------------- Engine

COVER_BOLTS = [(-90.6, -114.9), (-7.8, -106.9), (61, -102.7), (190.1, -104.3), (332.3, -104.5), (-134.3, 12.1), (-113.6, 140.9), (-31.4, 155.5), (65.1, 138), (201.8, 136.6), (316.2, 138.1), (349.2, 57)]
STUDS = [(231, 16.5, 35), (-31.4, 137, 22), (345, 110, 22)]
OUTLINE = [(-134, -102), (-120, -116), (-60, -110), (330, -107), (352, -88), (352, 128), (330, 140), (-20, 140), (-42, 152), (-120, 148), (-134, 134)]


def flat(points):
    """Engine places (x, z) as an outline for `up()`."""
    return [Vector((x, -z)) for x, z in points]


def solid(mat, rings, n=24):
    """A closed round shape for `cast`: `lathe` leaves the bottom open."""
    return revolve(Geo(), mat, [(0.01, rings[0][1]), *rings, (0.01, rings[-1][1])], I, n)


def head_cover():
    mat = 'aluminum-cast'
    plate = lambda outline, y0, y1, bevel=0.01: slab(Geo(), mat, outline, y1 - y0, up(0, y0, 0), (), bevel)
    dome = lambda x0, x1, z0, z1, y1, r=12, bevel=6: plate(fillet(flat([(x0, z0), (x1, z0), (x1, z1), (x0, z1)]), r, 3), 2, y1, bevel)
    shapes = [plate(fillet(flat(OUTLINE), 8, 2), 0, 9), dome(-118, 340, -96, 130, 24, 14, 8), dome(-112, 335, -90, -24, 28, 12, 10)]
    # Over the chain it's higher: both sprockets reach 23 above the rim, by the camshafts' places in Toyota's section.
    shapes.append(dome(-127, -42, -98, 132, 37, 12, 7))
    shapes += [dome(80, 238, 28, 102, 62, 14, 10), moved(solid(mat, [(42, 0), (35.5, 18), (34, 36)], 28), up(CAP[0], 0, CAP[2]))]
    shapes += [moved(solid(mat, [(12, 0), (12, 9)], 14), up(x, 0, z)) for x, z in COVER_BOLTS]
    shapes += [moved(solid(mat, [(WELL['outer'] + 3, 0), (WELL['outer'], 27)], 24), well(k)) for k in range(4)]
    shapes += [moved(solid(mat, [(8, 0), (7, 30.2)], 12), well(k) @ at(a, -b, 0)) for k, (a, b) in enumerate(COIL_BOLT)]
    shapes += [moved(solid(mat, [(8, 0), (7, y - 6)], 12), up(x, 0, z)) for x, z, y in STUDS]
    # A grid of ribs keeps the flat field behind the plugs from ringing: three along, and one every 30 mm across. The filler stands in a square seat, and a
    # rib runs from there to the front, as in seven photos of a used one.
    shapes += [plate(flat([(16, z - 1.8), (264, z - 1.8), (264, z + 1.8), (16, z + 1.8)]), 20, 31.2, 0.8) for z in (-82, -64, -46)]
    shapes += [plate(flat([(x - 1.8, -88), (x + 1.8, -88), (x + 1.8, -40), (x - 1.8, -40)]), 20, 30.4, 0.8) for x in range(18, 265, 35)]
    shapes += [dome(CAP[0] - 41, CAP[0] + 41, 34, 122, 25.4, 9, 3), plate(flat([(66, 24), (70, 24), (70, 126), (66, 126)]), 10, 26.5, 0.8)]
    shapes += [moved(solid(mat, [(6.5, 10), (5.5, y)], 12), up(x, 0, z)) for x, z, y in ((250, 112, 31), (176, 116, 28), (300, 40, 30))]
    # The housing of the valve timing's oil valve, at the chain end.
    shapes.append(moved(solid(mat, [(17, -40), (17, 44)], 16), up(-66, 26, 68) @ turn(90, 'X')))
    shapes.append(moved(solid(mat, [(11, 0), (10.5, 18)], 14), up(236, 44, 84) @ turn(90, 'X')))
    # The breather's pipe looks to the front, below the notch that the engine cover has for its hose.
    shapes.append(moved(solid(mat, [(12, 0), (12, 14)], 16), up(85, 14, 118) @ turn(90, 'X')))
    cuts = [moved(solid(mat, [(18.5, -10), (18.5, 60)], 24), well(k)) for k in range(4)]
    # It's a shell: camshafts, sprockets, and the timing gear turn inside. The wells stay, and so does what the filler and the bolts sit in.
    wells = [circle(BORE * k, 0, WELL['outer'] + 4.5, 28) for k in range(4)]
    room = lambda x0, x1, z0, z1, y0, y1, holes=(): slab(Geo(), mat, fillet(flat([(x0, z0), (x1, z0), (x1, z1), (x0, z1)]), 8, 3), y1 - y0, up(0, y0, 0), holes, 0.01)
    cuts += [room(-113, 314, -90, 124, -6, 18.5, wells), room(-122.5, -48, -92, 127, -6, 32), room(85, 233, 34, 97, 10, 57), moved(solid(mat, [(28, -4), (28, 60)], 28), up(CAP[0], 0, CAP[2]))]
    geo = cast(Geo(), mat, shapes, 7000, cuts, voxel=2.4, soften=3)
    for k in range(4):
        revolve(geo, 'aluminum-machined', [(WELL['inner'], WELL['top'] - 14), (WELL['inner'], WELL['top']), (WELL['outer'], WELL['top']), (WELL['outer'], WELL['top'] - 6), (19, WELL['top'] - 14)], well(k), 28)
    # Its seal, on the camshafts' housing and the timing cover: the real one lies in a groove.
    ring = lambda points, y0, y1: slab(Geo(), mat, flat(points), y1 - y0, up(0, y0, 0), (), 0.01)
    carve(geo, 'rubber', [ring([(-128.8, -107.5), (323, -107.5), (323, 141), (-128.8, 141)], -2.8, 3)], [ring([(-124.3, -102.5), (-70, -102.5), (-70, -93), (313, -93), (313, 126), (-70, 126), (-70, 137), (-124.3, 137)], -6, 6)])
    for k, (a, b) in enumerate(COIL_BOLT):
        revolve(geo, 'aluminum-machined', [(3, 28), (6.6, 28), (6.6, 31), (3, 31)], well(k) @ at(a, -b, 0), 12)
    revolve(geo, 'steel-galvanized', [(6.5, -10), (8.4, -10), (8.4, 30), (9.2, 32), (8.4, 36), (6.5, 38)], up(85, 14, 128) @ turn(90, 'X'), 20)
    lathe(geo, 'steel-zinc-plated', [(8, 0), (8, 12), (9, 14), (8, 16)], up(236, 44, 100) @ turn(90, 'X') @ turn(180, 'X'), 14)
    lathe(geo, 'steel-bare', [(14, 0), (14, 20), (12, 22)], up(-64, 28, 30) @ turn(-90, 'X') @ turn(35, 'X'), 16)
    box(geo, 'plastic-black', -72, -52, 42, 60, 2, 22, 2)
    return geo


def ball_stud():
    geo = Geo()
    lathe(geo, 'steel-zinc-plated', [(5.8, -6), (5.8, 0), (3, 1), (3, 5), (4.6, 7), (4.8, 10), (3, 13)], I, 10)
    return geo


def oil_cap():
    geo = Geo()
    lathe(geo, 'plastic-black', [(28, 36), (28, 40), (33.5, 41), (33.5, 47), (31, 48)], up(CAP[0], 0, CAP[2]), 28)
    grip = box(Geo(), 'plastic-black', -29, 29, -8, 8, 46, CAP[1], 2.5)
    return geo.put(grip, up(CAP[0], 0, CAP[2]) @ turn(-55))


def oil_cap_gasket():
    return revolve(Geo(), 'rubber', [(26.5, 34.2), (32, 34.2), (32, 37.4), (26.5, 37.4)], up(CAP[0], 0, CAP[2]), 28)


def coil(turned):
    """Upright at its well, with its eye toward `turned` (degrees in `up`'s plane)."""
    geo, top = Geo(), WELL['top']
    revolve(geo, 'rubber', [(12, 0.2), (WELL['outer'] - 0.4, 0.2), (WELL['outer'], 2), (STICK['collar'], 8), (12, 8)], at(0, 0, top), 24)
    lathe(geo, 'plastic-black', [(14.5, 9), (15, 0.5), (15, -8), (13, -9)][::-1], at(0, 0, top), 18)
    b, r = STICK['below'], STICK['tube']
    lathe(geo, 'steel-bare', [(r, 5), (r, 92)], at(0, 0, top) @ turn(180, 'X'), 18)
    lathe(geo, 'rubber', [(r + 1.2, 91), (r + 1.2, 97), (r, 98), (r, 116), (10, 122), (10, 136), (STICK['boot'], 139), (STICK['boot'], b - 1), (7.6, b)], at(0, 0, top) @ turn(180, 'X'), 16)
    block = Geo()
    slab(block, 'plastic-black', fillet([(16, -13), (16, 13), (9, 17), (-13, 17), (-16, 12), (-16, -12), (-13, -17), (9, -17)], 2, 2), COIL['whole'] - b - 8, at(0, 0, 8), (), 1.2)
    far = math.hypot(*COIL_BOLT[0])
    slab(block, 'plastic-black', fillet([(8, -13), (far, -8), (far + 7, -4), (far + 7, 4), (far, 8), (8, 13)], 3, 2), 11, at(0, 0, 2), [circle(far, 0, 3.4, 12)], 0.8)
    plug = slab(Geo(), 'plastic-black', rect(-13, 13, -8, 8, 3, 2), 27, at(-12, 0, 17) @ turn(-90, 'Y') @ turn(-12, 'Y') @ turn(90), (), 0.8)
    block.put(plug, I)
    return geo.put(block, at(0, 0, top) @ turn(turned))


def coil_plug():
    """The wires' connector, pushed onto the coil's plug, with the start of its cable."""
    geo = slab(Geo(), 'label-gray', rect(-15, 15, -10, 10, 3, 2), 24, at(-33, 0, 21.5) @ turn(-90, 'Y') @ turn(-12, 'Y') @ turn(90), (), 1)
    return tube(geo, 'plastic-black', [(-56, 0, 26), (-63, 1, 25), (-70, 4, 20), (-73, 9, 12)], 4.5, 9, 7)


def spark_plug():
    geo = Geo()
    s = SEAT
    # Down from the seat: the thread as rings, so that it reads as one.
    rings = [(PLUG['thread'], 0.0)]
    for k in range(10):
        rings += [(PLUG['thread'], 2 + k * 2.4), (5.4, 3.2 + k * 2.4)]
    lathe(geo, 'steel-zinc-plated', [*rings, (5.2, PLUG['reach'])], at(0, 0, s) @ turn(180, 'X'), 16)
    lathe(geo, 'plastic-white', [(2.2, 20), (2, 28), (1, 28.5)], at(0, 0, s) @ turn(180, 'X'), 8)
    lathe(geo, 'steel-bare', [(0.3, 28), (0.3, 30.5)], at(0, 0, s) @ turn(180, 'X'), 6)
    tube(geo, 'steel-bare', [(4.6, 0, s - 26), (4.6, 0, s - 30.5), (3.4, 0, s - 32.1), (0, 0, s - 32.3)], 0.9, 1.6, 5)
    revolve(geo, 'steel-zinc-plated', [(6, 0), (8.6, 0), (9, 1), (8.6, 2), (6, 2)], at(0, 0, s), 18)
    lathe(geo, 'steel-zinc-plated', [(8.6, 2), (8.6, 6), (7, 7.5), (7, 8.5)], at(0, 0, s), 18)
    r = PLUG['hex'] / math.sqrt(3)
    lathe(geo, 'steel-zinc-plated', [(6.5, 8), (r, 8), (r, 14.6), (r * 0.88, 15.6)], at(0, 0, s), 6)
    lathe(geo, 'plastic-white', [(5.3, 15), (5.3, 26), (4.8, 26.6), (5.2, 27.4), (4.7, 28.4), (5.1, 29.4), (4.6, 30.4), (5, 31.4), (4.4, 32.4), (4.4, 41)], at(0, 0, s), 14)
    return lathe(geo, 'steel-bare', [(3, 41), (3, 44), (2.4, 45), (3.1, 46.5), (3.1, 49.6), (2, PLUG_TOP)], at(0, 0, s), 10)


# ---------------------------------------------------------------- Putting it together


def wipers(top):
    mount('mount-wiper-link', top, LINK, (0, 0, 0), (0, 0, 1))
    node('wiper-link', 'mount-wiper-link', out=[0, 0.22, 0.1])
    part('wiper-link-frame', 'wiper-link', LINK, (0, 0, -50), link_frame())
    part('wiper-motor', 'wiper-link', LINK, (*L['shaft'], -120), motor(), out=[0, -0.1, 0.05])
    part('wiper-motor-clamp', 'wiper-link', LINK, (167, -11, TUBE_W + 10), motor_clamp(), out=[0, 0.08, 0.04])
    part('wiper-crank', 'wiper-link', LINK, (*L['shaft'], CRANK_W), crank(), True)
    pins = {side: Vector((one['u'], 0)) for side, one in ARMS.items()}
    rod_pin, tie = pins['left'] + Vector(L['rodPin']), pins['left'] + Vector(L['tieLeft'])
    part('wiper-crank-rod', 'wiper-crank', LINK, (*L['crank'], ROD_W), rod(L['crank'], rod_pin, ROD_W), True)
    for side, one in ARMS.items():
        spin = f'wiper-spindle-{side}'
        part(spin, 'wiper-link', LINK, (one['u'], 0, LEVER_W), spindle(one['u'], side), True)
        part(f'wiper-arm-{side}', spin, LINK, (one['u'], 0, 3), arm_head(one), out=[0, 0.16, 0])
        many(f'wiper-arm-nut-{side}', spin, LINK, at(one['u'], 0, 17), 'nut', arm_nut(), out=[0, 0.25, 0])
        part(f'wiper-arm-cap-{side}', spin, LINK, (one['u'], 0, 19), arm_cap(one), out=[0, 0.31, 0])
        a, b = Vector(one['hinge']), Vector(one['hook'])
        way = (b - a).normalized()
        # Turning around this axis lifts the arm off the glass.
        lift = f'mount-wiper-arm-{side}-lift'
        spot = (one['u'] + a.x, a.y, one['w'][0])
        node(lift, f'wiper-arm-{side}', BAY @ LINK @ Vector(spot), aim=(BAY @ LINK).to_3x3() @ Vector((way.y, -way.x, 0)))
        # The spring lets it down onto the glass, wherever that is, and a hand lifts it off.
        part(f'wiper-arm-{side}-press', lift, LINK, spot)
        part(f'wiper-arm-{side}-outer', f'wiper-arm-{side}-press', LINK, spot, arm_outer(one), True)
        blade = f'wiper-blade-{side}'
        hook, lies = blade_spot(one, 0, 0, 14), Vector(one['slope'])
        node(f'mount-{blade}', f'wiper-arm-{side}-outer', BAY @ LINK @ hook, aim=(BAY @ LINK).to_3x3() @ Vector((lies.y, -lies.x, 0)), out=[0, 0.05, 0])
        part(blade, f'mount-{blade}', LINK, hook, blade_clip(one), True)
        # Both halves bend: each hangs between the middle and an empty node that turns with the glass's curve.
        for name, outward in (('heel', False), ('tip', True)):
            part(f'{blade}-{name}', blade, LINK, hook)
            end = blade_spot(one, one['halves'][1] if outward else -one['halves'][0], 0, 14)
            for what, geo in zip(('blade', 'strips', 'rubber'), blade_half(one, outward)):
                flex(f'wiper-{what}-{side}-{name}' + ('-cover' if what == 'blade' else ''), blade, Geo().put(geo, BAY @ LINK), [blade, f'{blade}-{name}'], BAY @ LINK @ hook, BAY @ LINK @ end, straight=True, out=[0, {'blade': 0.03, 'strips': 0.01, 'rubber': -0.02}[what], 0])
    part('wiper-tie-rod', 'wiper-spindle-left', LINK, (*tie, TIE_W), rod(tie, L['tieRight'], TIE_W), True)
    for k, end in enumerate((L['mountRight'], L['mountLeft']), 1):
        spot = Vector(end) + Vector((0, 0, 8))
        many(f'wiper-link-bolt-{k}', 'mount-wiper-link', LINK, at(*spot), 'link-bolt', small_bolt(), out=[0, 0.3, 0.1])


def cowl(top):
    part('cowl-louver', top, I, (0, 950, 40), louver(), out=[0, 0.34, 0.26])
    part('hood-seal', 'cowl-louver', I, (0, 972, 100), hood_seal(), out=[0, 0.05, 0.06])
    for side, s in (('right', -1), ('left', 1)):
        part(f'cowl-side-cover-{side}', top, I, (s * 640, 1000, -90), side_cover(s), out=[0.12 * s, 0.34, 0.26])
        spot = (s * 632, 901, 40)
        many(f'cowl-clip-{side}', top, I, at(*spot) @ UP, 'clip', push_clip(), out=[0, 0.42, 0.26])
    part('cowl-tray', top, I, (0, 850, -30), tray(), out=[0, 0.05, 0.06])
    part('cowl-tray-insulator', 'cowl-tray', I, (0, 830, -30), insulator(), out=[0, -0.05, 0])
    bolt = small_bolt()
    for k, (spot, _) in enumerate(TRAY_BOLTS, 1):
        many(f'cowl-tray-bolt-{k}', top, I, at(*spot) @ UP, 'bolt-up', bolt, out=[0, 0.12, 0.06])
    part('cowl-reinforcement', top, I, (47, 860, -150), reinforcement(), out=[0, 0.12, -0.02])
    for k, (spot, way) in enumerate(REINFORCEMENT_BOLTS, 1):
        many(f'cowl-reinforcement-bolt-{k}', top, I, at(*spot) @ (UP if way == 'up' else I), f'bolt-{way}', bolt, out=[0, 0.17, -0.02] if way == 'up' else [0, 0.12, 0.06])


def engine(top):
    part('engine-cover', top, I, (-110, 850, 170), engine_cover(), out=[0, 0.13, 0.12])
    part('engine-cover-badge', 'engine-cover', I, (-30, 850, 250), cover_plate())
    mount('mount-engine', top, ENGINE, (0, 0, 0), (0, 1, 0))
    # The head itself is in engine-core.
    mount('mount-wells', top, WELLS, (0, 0, 0), (0, 1, 0))
    part('head-cover', 'mount-engine', ENGINE, (110, 10, 15), head_cover())
    for k, (x, y, z) in enumerate(STUDS, 1):
        many(f'engine-cover-stud-{k}', 'mount-engine', ENGINE, up(x, z, y), 'stud', ball_stud())
    for k, (x, z) in enumerate(COVER_BOLTS, 1):
        small(f'head-cover-bolt-{k}', 'mount-engine', ENGINE, (x, 9, z), 'bolt-9155180625')
    small('head-cover-long-bolt', 'mount-engine', ENGINE, (49, 27.8, -0.4), 'bolt-9155180670')
    part('oil-filler-cap', 'mount-engine', ENGINE, (CAP[0], 40, CAP[2]), oil_cap(), True)
    part('oil-filler-cap-gasket', 'oil-filler-cap', ENGINE, (CAP[0], 36, CAP[2]), oil_cap_gasket())
    plug = moved(spark_plug(), at(0, 0, -SEAT))
    for k in range(4):
        n, x = k + 1, BORE * k
        # Nothing to see: for whoever builds the pistons and valves.
        node(f'cylinder-{n}', 'mount-engine', BAY @ ENGINE @ Vector((x, 0, 0)))
        a, b = COIL_BOLT[k]
        eye = math.degrees(math.atan2(-b, a))
        many(f'spark-plug-{n}', 'mount-wells', WELLS, up(x, SEAT, 0), 'plug', plug, out=[0, 0, 0])
        many(f'ignition-coil-{n}', 'mount-wells', WELLS, up(x, WELL['top'], 0), f'coil-{b > 0}', moved(coil(eye), at(0, 0, -WELL['top'])), out=[0, 0.06, 0])
        part(f'ignition-coil-connector-{n}', f'ignition-coil-{n}', WELLS, (x, WELL['top'] + 20, 0), moved(coil_plug(), up(x, WELL['top'], 0) @ turn(eye)))
        small(f'ignition-coil-bolt-{n}', 'mount-wells', WELLS, (x + a, WELL['top'] + 13, b), 'bolt-9155180625', out=[0, 0.1, 0])


# What touches or goes into each other on purpose, by the start of their names: for blender/clash.py.
MEANT = [
    ('look-spark-plug', 'cylinder-head$'),
    ('wiper-link-frame', 'cowl-tray$'),
    ('head-cover-bolt', 'camshaft-housing'), ('head-cover-bolt', 'timing-cover'), ('head-cover-long-bolt', 'camshaft-cap-'),
    ('head-cover', 'ignition-coil-bolt'), ('head-cover', 'head-cover-'), ('head-cover', 'look-engine-cover-stud'), ('head-cover', 'look-oil-filler-cap'), ('oil-filler-cap-gasket', 'head-cover$'), ('oil-filler-cap-gasket', 'look-oil-filler-cap'), ('cylinder-head', 'head-cover-'),
    ('look-ignition-coil', 'look-spark-plug'), ('ignition-coil-connector', 'look-ignition-coil'), ('wiper-link-frame', 'wiper-motor'), ('wiper-link-frame', 'look-wiper-'), ('wiper-arm-cap', 'wiper-arm'), ('look-wiper-arm', 'wiper-'), ('wiper-blade-', 'wiper-strips-'), ('wiper-blade-', 'wiper-rubber-'), ('wiper-strips-', 'wiper-rubber-'), ('wiper-blade-', 'look-wiper-blade-'), ('look-wiper-blade-', 'wiper-strips-'), ('look-wiper-blade-', 'wiper-rubber-'), ('wiper-motor-clamp', 'wiper-link-frame'), ('wiper-motor-clamp', 'wiper-motor$'), ('look-wiper-crank', 'look-wiper-crank-rod'),
    ('look-cowl-', 'cowl-'), ('cowl-tray', 'cowl-tray-insulator'), ('look-wiper-arm-nut', 'look-wiper-spindle')
]


def build():
    meshes.clear()
    begin((0, 0, 0))
    node('spark-plug-area', None, (0, 0, 0))
    cowl('spark-plug-area')
    wipers('spark-plug-area')
    engine('spark-plug-area')


if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'spark-plug-area.glb'))
