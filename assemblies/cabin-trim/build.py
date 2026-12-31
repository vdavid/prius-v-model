"""
Builds what lines the cabin with Blender: headlining, pillars, sill plates, kick panels, sun visors, grab handles, lamps, mirror, and curtain
airbags. Run by blender/make.sh. All follows the body's skins (assemblies/body/shape.py): edges lie on the door openings' flanges, and the
headlining hangs below the roof. How far below was measured in three places: CLAUDE.md. Places are [left, up, front] in the car's mm.
"""
import math
import os
import sys

sys.dont_write_bytecode = True
FOLDER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(FOLDER, '../body'))
sys.path.insert(0, os.path.join(FOLDER, '../../blender'))
from kit import *  # noqa: E402, F403
from seats import C  # noqa: E402
from cabin import *  # noqa: E402, F403
from cabin import more  # noqa: E402
import airbags  # noqa: E402
import shape  # noqa: E402
import skin as sk  # noqa: E402

ROOT = 'cabin-trim'
CLOTH, GRAY, BLACK, GRAIN, GLOSS = 'fabric-gray', 'plastic-trim-gray', 'plastic-black', 'plastic-black-grained', 'plastic-black-gloss'
HANDS = ((1, 'left'), (-1, 'right'))
MEANT = [('curtain-airbag', 'curtain-airbag-'), ('headlining', 'visor-holder'), ('headlining', 'grip-foot'), ('headlining', 'look-grip'), ('headlining', 'map-lamp'), ('headlining', 'room-lamp'), ('headlining', 'headlining-clip'), ('headlining', 'mount-visor'), ('headlining', 'look-visor'), ('map-lamp', 'look-map'), ('grip-foot', 'look-grip'),
         ('pillar-', 'pillar-'), ('look-visor', 'look-visor'), ('look-visor', 'visor-'), ('inner-mirror-foot', 'look-inner-mirror'), ('headlining', 'pillar-'), ('sill-', 'sill-'), ('sill-', 'pillar-'), ('quarter-trim', 'third-belt'), ('headlining', 'middle-belt'), ('front-belt', 'pillar-center'), ('quarter-trim', 'body-shell'), ('curtain-airbag', 'headlining'), ('curtain-airbag', 'grip-foot'), ('curtain-airbag', 'pillar-front'), ('curtain-airbag', 'quarter-trim'), ('look-coat', 'grip-foot'), ('inner-mirror-foot', 'windshield-camera')]
UNDER = size(56, 'measured', 'headlining below the roof’s outer skin, in the middle: 55 at the map lamp and 58 at the room lamp by fitted photos, 50 by the published load height')


def opening(front):
    """The flange around a door opening that the trims meet: places along it, from the body's lines."""
    on, level, between, up, low = shape.on, shape.level, shape.between, shape.upper, shape.lower
    if front:
        line = sk.join(on('door-front'), on('door-sill'), on('door-mid', back=True), between(up, shape.B_TOP, shape.BAR_TOP), between(low, shape.BAR_LOW, shape.BELT_F))
    else:
        line = sk.join(on('door-mid'), on('door-rear'), [level(up, -1010)], between(up, shape.C_TOP, shape.B_TOP))
    loop = sk.even(sk.rounded(line, 18), 14, True)
    return shape.ring(sk.moved(shape.ring, loop, 35), -76)[0]


FRONT, REAR = opening(True), opening(False)


def edge(loop, axis, value, where):
    """Where an opening's edge has a height (axis 1) or a place along the car (axis 2), on the side that `where` picks."""
    pick = loop[[bool(where(p)) for p in loop]]
    order = np.argsort(pick[:, axis])
    pick = pick[order]
    return np.array([np.interp(value, pick[:, axis], pick[:, k]) for k in range(3)])


top_f = lambda z: edge(FRONT, 2, z, lambda p: p[1] > 1130 and p[2] > -150)
top_r = lambda z: edge(REAR, 2, z, lambda p: p[1] > 1380)
b_front = lambda y: edge(FRONT, 1, y, lambda p: p[2] < -60 and 372 < p[1] < 1400)
b_rear = lambda y: edge(REAR, 1, y, lambda p: -240 < p[2] and 350 < p[1] < 1400)
c_rear = lambda y: edge(REAR, 1, y, lambda p: p[2] < -900 and p[1] < 1400)
sill_f = lambda z: edge(FRONT, 2, z, lambda p: p[1] < 372)
sill_r = lambda z: edge(REAR, 2, z, lambda p: p[1] < 372)
roof_y = lambda z, x=0: float(shape.S['roof-low'](np.array([[abs(x), z]], float))[0][0][1])


def lining_edge(z):
    """The headlining's side edge: along the door openings, then above the quarter window."""
    if z > -150:
        p = top_f(min(z, 520))
        return p[0] - 5, p[1] - 3
    if z > -1000:
        p = top_r(max(min(z, -230), -960))
        return p[0] - 5, p[1] - 3
    a = top_r(-960)
    k = min(1, (-1000 - z) / 130)
    return a[0] - 5 + k * 34 - max(0, (-1500 - z)) * 0.06, a[1] - 3 - k * 12 - max(0, (-1500 - z)) * 0.07


STATIONS = [520, 480, 440, 400, 300, 180, 60, -60, -200, -350, -500, -650, -800, -950, -1050, -1150, -1300, -1450, -1600, -1720, -1810]


def lining_row(z):
    ex, ey = lining_edge(z)
    glass_side = z > 440
    mid = roof_y(min(z, 500)) - UNDER - (-max(0, z - 390) * 0.16) - (max(0, -1660 - z) * 0.10)
    line = [(0, mid), (190, mid - 3), (360, mid - 12), (0.80 * ex + 0, mid - 30), (0.91 * ex, 0.45 * mid + 0.55 * ey + 6), (ex, ey)]
    return [(s * x, y, z) for s in (1,) for x, y in line]


LINING = Surf([(z, [(-x, y, q) for x, y, q in lining_row(z)[:0:-1]] + lining_row(z)) for z in STATIONS[::-1]], (0, -1, 0), 220)


def dense(l, step=22):
    return [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(l, l[1:] + l[:1]) for t in np.linspace(0, 1, max(2, round(math.dist(a, b) / step) + 1))[:-1]]


def on_lining(l, step=16):
    """A loop given as (left, front)."""
    return [(z, LINING.find(z, x, 0)) for x, z in dense(l, step)]


VISOR_Z, VISOR_X = (282, 430), (150, 515)


def headlining():
    L = LINING.long
    nose = lambda x: 492 - 46 * (abs(x) / 560) ** 2.2
    tail = lambda x: -1776 + 2 * (abs(x) / 540) ** 2
    xs = np.linspace(-0.985, 0.985, 41)
    outline = []
    for z in np.linspace(tail(540), nose(560), 90):
        outline.append((z, 3))
    front_ = [(nose(k * 575), 3 + (L - 6) * (k / 1.97 + 0.5)) for k in xs]
    outline += front_[1:-1]
    for z in np.linspace(nose(560), tail(540), 90):
        outline.append((z, L - 3))
    outline += [(tail(k * 555), 3 + (L - 6) * (k / 1.97 + 0.5)) for k in xs[::-1]][1:-1]
    wells = []
    for s, _ in HANDS:
        x0, x1 = VISOR_X
        wells.append((on_lining([(s * (x0 - 6), VISOR_Z[0] - 6), (s * (x1 + 8), VISOR_Z[0] - 10), (s * (x1 - 6), VISOR_Z[1] - 16), (s * (x0 - 6), VISOR_Z[1] + 6)]), 7, 9, 18))
    holes = [on_lining([(-112, 372), (112, 372), (108, 196), (-108, 196)]), on_lining([(-52, -496), (52, -496), (52, -576), (-52, -576)]), on_lining([(-380, -1143), (-480, -1143), (-480, -1217), (-380, -1217)])]  # the last one for the middle belt's reel
    geo = panel(Geo(), LINING, CLOTH, outline, wells, holes, 5, 4, uv=True, corner=14, grid=30, step=15, back='foam')
    node('headlining', ROOT, C(0, 1500, -600), more.has(geo, 'weave'), out=[0, -0.35, 0])
    pin = lathe(Geo(), GRAY, [(11, 0), (10.6, 1.5), (7, 3), (0.1, 3.4)], Matrix.Identity(4), 24)
    lathe(pin, GRAY, [(3, -16), (4.4, -10), (3, -3), (3, 0)], Matrix.Identity(4), 12)
    more.has(pin, 'clips')
    for k, x in enumerate((-440, -220, 0, 220, 440)):
        at = LINING.spot(-1752, LINING.find(-1752, x, 0), 0, up=(0, 0, 1))
        node(f'headlining-clip-{k + 1}', ROOT, at.translation, Geo().put(pin, at), out=[0, -0.45, -0.05])
    # What lies between lining and roof: felt that stops its drumming.
    for name, z0, z1, half in (('front', -40, 270, 400), ('center', -540, -110, 420), ('rear', -1580, -620, 400)):
        rows = []
        for z in np.linspace(z0, z1, 12):
            top = [C(x, roof_y(z, x) - 12, z) for x in np.linspace(-half, half, 15)]
            low = [C(x, roof_y(z, x) - 12 - (4 + 5 * abs(math.sin(z / 40))), z) for x in np.linspace(half, -half, 15)]
            rows.append(top + low)
        node(f'roof-pad-{name}', ROOT, C(0, 1540, (z0 + z1) / 2), more.has(loft(Geo(), 'foam', rows)), out=[0, -0.12, 0])


def visor(s, side):
    x0, x1 = VISOR_X
    z = VISOR_Z[1] - 8
    at_ = lambda x, zz: LINING(np.array([[zz, LINING.find(zz, x, 0)]]))[0][0]
    a, b = at_(s * (x1 - 18), z - 8) + [0, -9, 0], at_(s * (x0 + 14), z) + [0, -9, 0]
    a, b = C(*a), C(*b)
    way = (b - a).normalized() * (1 if s > 0 else -1)
    # It turns around its rod, and around the corner that holds the rod.
    corner = a
    down = C(0, -1, 0)
    node(f'mount-visor-{side}', ROOT, corner, aim=down, out=[0, -0.3, -0.1])
    node(f'visor-arm-{side}', f'mount-visor-{side}', corner)
    geo = Geo()
    lathe(geo, GRAY, [(17, 9), (17, 3), (14, -2), (8, -6), (0.1, -6)], more.facing(corner, C(0, 1, 0)), 28)
    inward = (b - a).normalized()
    tube(geo, 'steel-zinc-plated', [a, a.lerp(b, 0.12), a.lerp(b, 0.24)], 3.6, 12, 12)
    node(f'look-visor-arm-{side}', f'visor-arm-{side}', corner, more.has(geo, 'molding'))
    node(f'mount-visor-flap-{side}', f'visor-arm-{side}', corner, aim=way)
    node(f'visor-{side}', f'mount-visor-flap-{side}', corner)
    # The flap: a cushioned board in cloth. Its hinge side is in front.
    geo = Geo()
    face_down = lambda x, zz: at_(s * x, zz) + [0, -9, 0]
    rows = []
    outline = fillet([(x0, VISOR_Z[1] - 2), (x1 - 34, VISOR_Z[1] - 10), (x1 - 30, VISOR_Z[1] - 26), (x1 - 2, VISOR_Z[1] - 30), (x1 + 2, VISOR_Z[0] + 4), (x0, VISOR_Z[0])], [14, 6, 8, 12, 26, 26], 5)
    mid = np.array([(x0 + x1) / 2, (VISOR_Z[0] + VISOR_Z[1]) / 2])
    for shrink_, lift in ((0.0, 0), (0.0, 0.0), (0.012, 4.5), (0.05, 7), (0.2, 7.8), (0.4, 8.2), (0.6, 8.4), (0.8, 8.5), (0.995, 8.6)):
        rows.append([C(*(face_down(*(np.array(p) + (mid - np.array(p)) * shrink_)) + [0, -lift, 0])) for p in outline])
    under = [[C(*(face_down(*(np.array(p) + (mid - np.array(p)) * k)) + [0, lift, 0])) for p in outline] for k, lift in ((0.995, 5.6), (0.8, 5.6), (0.6, 5.6), (0.4, 5.6), (0.2, 5.6), (0.05, 5.5), (0.012, 3.5))]
    loft(geo, CLOTH, under + rows[1:], (True, True))
    # The mirror under its sliding lid, on the side that shows when it's down.
    c = np.array([(x0 + x1) / 2 - 10, (VISOR_Z[0] + VISOR_Z[1]) / 2 + 8])
    # Flat, so it lies in the plane of three places of the flap.
    p1, p2, p3 = (C(*face_down(*(c + d))) for d in (np.array([-88, 0]), np.array([88, 0]), np.array([0, 44])))
    n = (p2 - p1).cross(p3 - p1).normalized()
    n = n if n.z > 0 else -n
    up = C(*face_down(*c)) + n * 6
    here = more.facing(up, n, p2 - p1)
    slab(geo, GRAY, rect(-88, 88, -44, 44, 9), 3, here @ Matrix.Translation((0, 0, 0)), [rect(-66, 66, -34, 34, 5)])
    prism(geo, 'chrome', here, -66, 66, -34, 34, -1, 1.2, 0.3)
    if s < 0:
        # The passenger's has the airbag's warning on both sides, by the manual: in the middle of the plain side, and small beside the mirror.
        q1, q2, q3 = (C(*(face_down(mid[0] + dx, mid[1] + dz) + [0, -11.2, 0])) for dx, dz in ((-60, -27), (60, -27), (0, 27)))
        n_ = (q2 - q1).cross(q3 - q1).normalized()
        n_ = n_ if n_.z < 0 else -n_
        more.label(geo, more.facing((q1 + q2) / 4 + q3 / 2, n_, p2 - p1), 'visor-airbag')
        more.label(geo, here @ Matrix.Translation((122, 0, 0)), 'visor-airbag', 62)
    node(f'look-visor-{side}', f'visor-{side}', corner, more.has(geo, 'stitches', 'molding', 'weave'))
    lid = slab(Geo(), GRAY, rect(-67, 67, -35, 35, 4), 1.6, here @ Matrix.Translation((0, 0, 1.6)))
    prism(lid, GRAY, here, 52, 60, -14, 14, 3, 4.6, 0.8)
    node(f'visor-mirror-lid-{side}', f'visor-{side}', here.translation)
    node(f'look-visor-mirror-lid-{side}', f'visor-mirror-lid-{side}', here.translation, more.has(lid, 'molding'))
    # The clip that holds its inner end, and the small lamp above it.
    p = at_(s * (x0 - 4), z)
    geo = Geo()
    lathe(geo, GRAY, [(13, 5), (13, 0), (11, -4), (0.1, -4)], more.facing(C(*p), C(0, 1, 0)), 24)
    q = C(*p) + C(0, -8, 0)
    for d in (-6.4, 6.4):
        prism(geo, GRAY, more.facing(q, C(0, -1, 0), C(1, 0, 0)), -9, 9, d - 1.4, d + 1.4, -7, 8, 0.8)
    node(f'visor-holder-{side}', ROOT, C(*p), more.has(geo, 'molding'), out=[0, -0.32, -0.05])
    lamp_at = LINING.spot(270, LINING.find(270, s * 335, 0), 0, up=(0, 0, 1))
    geo = Geo()
    more.body(geo, GRAY, lamp_at, rect(-29, 29, -13, 13, 5), -3, 3, 1.5)
    more.body(geo, 'lamp-clear', lamp_at, rect(-23, 23, -8, 8, 3), 1.5, 4.2, 1)
    prism(geo, GRAY, lamp_at, -25, 25, -10, 10, -14, -3, 1)
    more.plug(geo, lamp_at @ Vector((0, 0, -14)), lamp_at.to_3x3() @ Vector((1, 0, 0)), lamp_at.to_3x3() @ Vector((0, 0, -1)), 12, 7, 12, 'plastic-white', 2)
    node(f'vanity-lamp-{side}', ROOT, lamp_at.translation, more.has(geo, 'molding'), out=[0, -0.34, 0.05])


def map_lamp():
    """The unit behind the mirror: two lamps with their lenses as keys, the switch, the microphone, and a box for glasses that folds down."""
    size((1414, 377), 'measured', 'its lower front edge: seen in two photos, ± 16 and ± 35')
    lie = lambda l: on_lining(l, 14)
    outline = [(-104, 366), (-60, 384), (60, 384), (104, 366), (113, 300), (112, 200), (100, 188), (-100, 188), (-112, 200), (-113, 300)]
    box_ = [(-92, 268), (92, 268), (94, 200), (-94, 200)]
    lens = lambda s: [(s * 40, 352), (s * 90, 346), (s * 94, 292), (s * 48, 288)]
    geo = panel(Geo(), LINING, GRAY, lie(outline), [(lie([(-34, 372), (34, 372), (38, 290), (-38, 290)]), 3, 5, 12)], [lie(box_), lie(lens(1)), lie(lens(-1))], 3, 4, uv=True, corner=10, sunk=-12, grid=11, step=7, clips=4, letters='>PC+ABS<')
    at = LINING.spot(330, LINING.find(330, 0, 0), 9, up=(0, 0, 1))
    lathe(geo, GRAY, [(22, -2), (22, 1.5), (20, 3), (0.1, 3)], at, 36)
    prism(geo, BLACK, at, -9, 9, -5, 5, 2.5, 6, 1.2)
    text(geo, at @ Matrix.Translation((0, 11, 3)), 'OFF  DOOR  ON', 3, BLACK)
    for k in range(3):
        prism(geo, BLACK, at, -5, 5, -18 + 3 * k, -16.8 + 3 * k, -1, 3.2, 0.3)
    back = LINING.spot(280, LINING.find(280, 0, 0), -4, up=(0, 0, 1))
    prism(geo, GRAY, back, -100, 100, -78, 76, -30, 3, 3)
    more.plug(geo, back @ Vector((60, 60, -30)), back.to_3x3() @ Vector((0, 0, -1)), back.to_3x3() @ Vector((0, 1, 0)), 22, 9, 14, 'plastic-white', 8)
    node('map-lamp', ROOT, C(0, 1425, 280), more.has(geo), out=[0, -0.36, 0])
    for s, side in HANDS:
        at = LINING.spot(320, LINING.find(320, s * 69, 0), 12, up=(0, 0, 1))
        name = f'map-lamp-lens-{side}'
        node('mount-' + name, 'map-lamp', at.translation, aim=at.to_3x3() @ Vector((0, 0, 1)), out=[0, -0.05, 0])
        node(name, 'mount-' + name, at.translation)
        geo = panel(Geo(), LINING, 'lamp-clear', lie([(x * 0.985 + s * 1, z) for x, z in lens(s)]), (), (), 2, 1.5, uv=True, corner=8, sunk=-12, grid=14, step=8)
        prism(geo, GRAY, at, -8, 8, -5, 5, -2.2, 1.4, 0.5)
        more.raised(geo, 'lamp-clear', at @ Matrix.Translation((0, -16, -2)), '12V 5W', 4, 0.3)
        node('look-' + name, name, at.translation, more.has(geo, 'molding'))
    hinge = LINING.spot(203, LINING.find(203, 0, 0), 6, up=(0, 0, 1)).translation
    node('map-lamp-glasses-box', 'map-lamp', hinge)
    geo = panel(Geo(), LINING, GRAY, lie([(x * 0.985, 234 + (z - 234) * 0.97) for x, z in box_]), (), (), 2.5, 3, uv=True, corner=8, sunk=-12, grid=14, step=8, clips=2)
    at = LINING.spot(234, LINING.find(234, 0, 0), 0, up=(0, 0, 1))
    for x0, x1, y0, y1 in ((-86, -83, -28, 24), (83, 86, -28, 24), (-86, 86, -30, -27)):
        prism(geo, BLACK, at, x0, x1, y0, y1, -24, 9, 0.8)
    node('look-map-lamp-glasses-box', 'map-lamp-glasses-box', hinge, more.has(geo))


def room_lamp():
    size((1520, -550), 'measured', 'the room lamp’s lower face: one fitted photo and the car’s middle, ± 20 and ± 40')
    at = LINING.spot(-536, LINING.find(-536, 0, 0), 0, up=(0, 0, 1))
    geo = Geo()
    more.body(geo, GRAY, at, rect(-60, 60, -46, 46, 14), -4, 6, 3)
    more.body(geo, 'lamp-clear', at, rect(-52, 26, -38, 38, 10), 3, 9, 3)
    prism(geo, GRAY, at, -48, 48, -36, 36, -24, -3, 2)
    more.plug(geo, at @ Vector((20, 0, -24)), at.to_3x3() @ Vector((1, 0, 0)), at.to_3x3() @ Vector((0, 0, -1)), 16, 8, 14, 'plastic-white', 3)
    for y in (-36, 36):
        more.clip(geo, GRAY, at @ Matrix.Translation((0, y, -14)) @ Matrix.Rotation(-math.copysign(math.pi / 2, y), 4, 'X'))
    more.raised(geo, GRAY, at @ Matrix.Translation((42, -32, 6)), '8W', 4, 0.3)
    node('room-lamp', ROOT, at.translation, more.has(geo, 'molding'), out=[0, -0.42, 0])
    key = at @ Vector((41, 0, 5))
    node('mount-room-lamp-switch', 'room-lamp', key, aim=at.to_3x3() @ Vector((0, 1, 0)))
    node('room-lamp-switch', 'mount-room-lamp-switch', key)
    node('look-room-lamp-switch', 'room-lamp-switch', key, more.has(prism(Geo(), BLACK, at, 34, 49, -9, 9, 4, 11, 2), 'molding'))
    at = shape.ring(shape.at(-1700, 1060)[None], -66)


def grips():
    """Four handles that spring back up. The rear ones have a coat hook."""
    for s, side in HANDS:
        for name, z, hook in (('front', 130, False), ('rear', -770, True)):
            ex, ey = lining_edge(z)
            half = 88
            # Where the lining is steep above the door.
            v = LINING.find(z, s * (ex - 28), 0)
            place = lambda dz: LINING.spot(z + dz, LINING.find(z + dz, s * (lining_edge(z + dz)[0] - 26), 0), 0, up=(0, 1, 0))
            for dz, end in ((half, 'a'), (-half, 'b')):
                at = place(dz)
                geo = Geo()
                more.body(geo, GRAY, at, rect(-15, 15, -13, 13, 5), -3, 9, 3)
                more.clip(geo, GRAY, at @ Matrix.Translation((0, 0, -10)))
                more.raised(geo, GRAY, at @ Matrix.Translation((0, 0, 9)), 'o', 3, 0.2)
                node(f'grip-foot-{name}-{side}-{end}', ROOT, at.translation, more.has(geo, 'molding'), out=[-s * 0.1, -0.35, 0])
            a, b = place(half) @ Vector((0, 4, 7)), place(-half) @ Vector((0, 4, 7))
            c = (a + b) / 2
            way = (a - b).normalized()
            node(f'mount-grip-{name}-{side}', ROOT, c, aim=way, out=[-s * 0.1, -0.38, 0])
            node(f'grip-{name}-{side}', f'mount-grip-{name}-{side}', c)
            m = place(0)
            z_, y_ = m.to_3x3() @ Vector((0, 0, 1)), m.to_3x3() @ Vector((0, 1, 0))
            # At rest it lies against the lining, its bar above the pivots.
            path = more.along([a, a + y_ * 14 + z_ * 6 - way * 4, a + y_ * 30 + z_ * 9 - way * 20, c + y_ * 34 + z_ * 10, b + y_ * 30 + z_ * 9 + way * 20, b + y_ * 14 + z_ * 6 + way * 4, b], 7)
            geo = Geo()
            loft(geo, GRAY, [[p + u * 9 * math.cos(t) + w * 7 * math.sin(t) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)] for p, u, w, *_ in path])
            for p in (a, b):
                lathe(geo, GRAY, [(7, -9), (7, 9), (0.1, 9)], more.facing(p, way), 18)
            node(f'look-grip-{name}-{side}', f'grip-{name}-{side}', c, more.has(geo, 'molding'))
            if hook:
                at = place(-half + 34)
                hp = at @ Vector((0, -4, 6))
                node(f'mount-coat-hook-{side}', ROOT, hp, aim=way, out=[-s * 0.1, -0.42, 0])
                node(f'coat-hook-{side}', f'mount-coat-hook-{side}', hp)
                geo = Geo()
                tube(geo, GRAY, [at @ Vector(q) for q in ((0, -4, 6), (0, -14, 7), (0, -20, 13), (0, -15, 20))], 3.4, 3, 10)
                prism(geo, GRAY, at, -9, 9, -8, 6, 0, 6, 2)
                node(f'look-coat-hook-{side}', f'coat-hook-{side}', hp, more.has(geo, 'molding'))


def strip_(stations, bulge, s):
    """A pillar's cover: at each station from one edge to the other, standing `bulge` mm into the cabin in the middle."""
    rows = []
    for k, (a, b) in enumerate(stations):
        a, b = np.array(a, float), np.array(b, float)
        out = np.array([-1, -0.18 if a[1] > 1000 else 0, 0]) * (bulge[k] if isinstance(bulge, (list, tuple)) else bulge)
        pts = [a, a + (b - a) * 0.12 + out * 0.72, a + (b - a) * 0.34 + out, a + (b - a) * 0.66 + out, a + (b - a) * 0.88 + out * 0.72, b]
        rows.append((k * 60, [(s * p[0], p[1], p[2]) for p in pts]))
    return Surf(rows, (-s, 0, 0), 120)


def whole(face, inset=2.0):
    """The outline of all of a surface."""
    u0, u1 = face.t[0] + 1, face.t[-1] - 1
    L = face.long - inset
    return dense([(u0, inset), (u1, inset), (u1, L), (u0, L)], 20)


def pillars():
    glass_edge = lambda z: np.array(edge(GLASS, 2, z, lambda p: True))
    for s, side in HANDS:
        # The one beside the windshield, down to the dashboard. Its lower half goes above the small window, and a leg goes behind that.
        up = lambda z: shape.ring((shape.level(shape.upper, z) + [0, -6])[None], -72)[0][0]
        st = []
        for z in (505, 560, 610, 655):
            st.append((glass_edge(z) + [-14, -10, 0], top_f(z) + [-4, 0, 0]))
        for z in (735, 830, 910, 985, 1050):
            st.append((glass_edge(z) + [-14, -10, 0], up(z)))
        face = strip_(st, 20, s)
        geo = panel(Geo(), face, GRAY, whole(face), (), (), 2.6, 3, uv=True, corner=8, clips=4, letters='>PP<', grid=20, step=11)
        node(f'pillar-front-{side}', ROOT, C(s * 640, 1200, 780), more.has(geo), out=[-s * 0.16, 0.02, -0.12])
        # A block between it and the steel gives way when a head hits the cover.
        geo = Geo()
        more.body(geo, 'plastic-white', face.spot(110, face.long * 0.5, -4) @ Matrix.Rotation(math.pi, 4, 'Y'), rect(-34, 34, -8, 8, 3), 0, 9, 1)
        node(f'pillar-front-spacer-{side}', ROOT, C(s * 620, 1240, 700), more.has(geo, 'molding', 'ribs', 'shape'), out=[-s * 0.1, 0.02, -0.08])
        f = lambda y: edge(FRONT, 1, y, lambda p: p[2] > 640 and 900 < p[1] < 1180)
        low = lambda z, y: shape.ring(shape.at(z, y)[None], -74)[0][0]
        st = [(f(1165) + [-12, 0, 5], up(758)), (f(1120) + [-12, 0, 5], low(790, 1120)), (f(1086) + [-12, 0, 5], low(806, 1086))]
        face = strip_(st, 13, s)
        geo = panel(Geo(), face, GRAY, whole(face), (), (), 2.6, 3, uv=True, corner=6, clips=2, letters='>PP<', grid=14, step=9)
        node(f'pillar-front-leg-{side}', ROOT, C(s * 670, 1080, 780), more.has(geo), out=[-s * 0.16, 0.02, -0.12])
        # Below the small window: a ledge down to the dashboard's end.
        st = []
        for z in (850, 940, 1030, 1110):
            o = shape.ring((shape.level(shape.lower, z) + [0, 12])[None], -58)[0][0]
            st.append((o, np.array([min(o[0] - 12, 703), 1056 - max(0, z - 1000) * 0.05, z])))
        face = Surf([(k * 80, [(s * p[0], p[1], p[2]) for p in (a, a + (b - a) * 0.3 + [0, 9, 0], a + (b - a) * 0.7 + [0, 9, 0], b)]) for k, (a, b) in enumerate(st)], (-s * 0.3, 1, 0), 80)
        geo = panel(Geo(), face, GRAIN, whole(face), (), (), 2.4, 2.5, uv=True, corner=6, clips=2, letters='>PP<', grid=14, step=9)
        node(f'pillar-front-ledge-{side}', ROOT, C(s * 680, 1030, 980), more.has(geo), out=[-s * 0.12, 0.1, -0.05])
        # Between the doors: the upper half with the belt's slot, and the lower one over the belt's reel.
        st = [(b_front(y) + [-9, 0, 0], b_rear(y) + [-9, 0, 0]) for y in (1385, 1300, 1210, 1120, 1030)]
        face = strip_(st, [10, 15, 18, 19, 18], s)
        L = face.long
        slot = dense([(96, L * 0.56), (190, L * 0.56), (190, L * 0.76), (96, L * 0.76)], 16)
        geo = panel(Geo(), face, GRAY, whole(face), [(slot, 4, 4, 6)], [dense([(104, L * 0.60), (182, L * 0.60), (182, L * 0.71), (104, L * 0.71)], 12)], 2.6, 3, uv=True, corner=6, clips=4, letters='>PP<', grid=14, step=9)
        node(f'pillar-center-upper-{side}', ROOT, C(s * 620, 1200, -160), more.has(geo), out=[-s * 0.2, 0.05, 0])
        ys = (1022, 940, 850, 740, 620, 520, 440, 380)
        st = [(b_front(y) + [-9, 0, 0], b_rear(y) + [-9, 0, 0 if y > 560 else -24]) for y in ys]
        face = strip_(st, [18, 20, 21, 22, 28, 52, 74, 78], s)
        L = face.long
        geo = panel(Geo(), face, GRAIN, whole(face), [(dense([(70, L * 0.2), (190, L * 0.2), (190, L * 0.8), (70, L * 0.8)], 16), 3, 8, 12)], (), 2.8, 3, uv=True, corner=8, clips=6, letters='>PP<', grid=16, step=10)
        node(f'pillar-center-lower-{side}', ROOT, C(s * 720, 700, -150), more.has(geo), out=[-s * 0.2, 0, 0])


GLASS = shape.glass(shape.on('pillar-a', shape.glass), -14)[0]


class Side:
    """The body's side, seen from within: `relief` takes it as it is, and the rest of a `Surf` comes along."""

    def __init__(self, s):
        self.s = s

    def __call__(self, uv):
        p, n, a, b = shape.ring(np.asarray(uv, float).reshape(-1, 2))
        m = np.array([self.s, 1, 1])
        return p * m, n * m, a * m, b * m

    spot = Surf.spot


def quarter():
    """Around the window beside the third row: one piece from the rear door to the tailgate, and a rail above it."""
    at = lambda z, y: tuple(shape.at(z, y))
    for s, side in HANDS:
        face = Side(s)
        c = lambda y: c_rear(y)[2]
        # It ends in front of the channel that the tailgate's gas strut stands in.
        outline = [at(c(y) - 14, y) for y in (1104, 1150, 1200, 1250, 1300, 1350)] + [at(-1110, 1392), at(-1180, 1408), at(-1400, 1412), at(-1600, 1408), at(-1700, 1395), at(-1702, 1310), at(-1722, 1240), at(-1780, 1180), at(-1822, 1140), at(-1868, 1104), at(-1800, 1104), at(-1500, 1104)]
        hole = [tuple(p) for p in shape.pane('quarter')]
        around = [tuple(p) for p in sk.moved(shape.ring, np.array(hole), -14)]
        geo = panel(Geo(), face, GRAY, outline, [(around, 22, 14, 12)], [hole], 2.8, 4, uv=True, corner=16, sunk=-74, clips=9, letters='>PP<', grid=24, step=12)
        node(f'quarter-trim-{side}', ROOT, C(s * 650, 1250, -1500), more.has(geo), out=[-s * 0.2, 0, 0])
        rows = []
        for z in (-1085, -1200, -1350, -1500, -1640, -1712):
            ex, ey = lining_edge(z)
            q = shape.ring(shape.at(z, 1416)[None], -78)[0][0]
            a, b = np.array([ex - 2, ey + 2, z]), np.array([q[0], q[1] if q[1] < ey - 6 else ey - 14, z])
            rows.append((z, [(s * p[0], p[1], p[2]) for p in (a, a + (b - a) * 0.4 + [-7, -6, 0], b)]))
        face = Surf(rows[::-1], (-s, -0.6, 0), 60)
        geo = panel(Geo(), face, GRAY, whole(face), (), (), 2.4, 2, uv=True, corner=4, clips=4, letters='>PP<', grid=16, step=10)
        node(f'quarter-rail-{side}', ROOT, C(s * 580, 1420, -1440), more.has(geo), out=[-s * 0.16, -0.1, 0])


def rear_step(s, line):
    """
    The ribbed step at a rear door, off Toyota UK's photo from the side (cabin/uk-13-big.jpg, brightened): low along the door, high beside the seat, and between them
    a wall in a wave, which swings from the seat's rail out to the door. In front a raised corner ends it beside the rail. Read with the seat's length as the scale, +- 25.
    """
    zs = [*np.arange(-900, -420, 16), *np.arange(-420, -360, 5), *np.arange(-360, -214, 14), -215]
    inner = size(648, 'guessed', 'rear step: its inner edge, beside the seat’s outer rail')
    ease = lambda t: (lambda c: c * c * (3 - 2 * c))(min(1, max(0, t)))
    top, low = [], []
    count = 60
    for z in zs:
        e = line(z)
        # In front it ends beside the front seat's rail.
        inner_ = inner - 28 * ease((z + 380) / 50)
        for k in range(count):
            t = k / (count - 1)
            x = inner_ + (e[0] + 4 - inner_) * t
            out = e[0] - x
            foot = 368 + 3 * ease((x - 676) / 26)
            # The wave: the wall's foot, from the car's middle.
            wave = float(np.interp(z, [-930, -860, -760, -680, -600, -540, -430, -400, -364], [794, 764, 730, 717, 714, 713, 712, 702, 700]))
            up = ease((-366 - z) / 14) * ease((wave - x) / 24)
            y = foot + (466 - foot) * up
            # A round lip at the door, over the flange.
            y = max(y, e[1] + 19 - 0.03 * max(0, out - 6) ** 2 - 0.3 * max(0, 4 - out) ** 2)
            # Below, long ribs run along the door. Above, they run askew, as the wave does there.
            low_, high = up < 0.02 and out > 22 and z < -250 and x > wave + 8, up > 0.98 and -880 < z < -620 and x - inner > 8
            if (low_ and (e[0] - x) % 17 < 4) or (high and ((x - inner) - 0.55 * (z + 620)) % 30 < 5):
                y += 1.8
            top.append(C(s * x, y, z))
            low.append(C(s * x, y - 2.6, z))
    n = len(top)
    faces = []
    for i in range(len(zs) - 1):
        for k in range(count - 1):
            q = (i * count + k, i * count + k + 1, (i + 1) * count + k + 1, (i + 1) * count + k)
            faces += [q, tuple(v + n for v in q[::-1])]
    edge_ = [*range(count), *(i * count + count - 1 for i in range(1, len(zs))), *(((len(zs) - 1) * count + k) for k in range(count - 2, -1, -1)), *(i * count for i in range(len(zs) - 2, 0, -1))]
    faces += [(b, a, a + n, b + n) for a, b in zip(edge_, edge_[1:] + edge_[:1])]
    verts = top + low
    if (verts[faces[0][1]] - verts[faces[0][0]]).cross(verts[faces[0][2]] - verts[faces[0][1]]).z < 0:
        faces = [f[::-1] for f in faces]
    geo = Geo()
    geo.add(verts, faces, GRAIN, sharp=40)
    more.has(geo, 'ribs')
    return geo


def sills():
    for s, side in HANDS:
        for name, line, z0, z1 in (('front', sill_f, -60, 868), ('rear', sill_r, -900, -215)):
            stations = np.linspace(z0, z1, 9)
            rows, cap = [], []
            for z in stations:
                e = line(z)
                floor = (314 if z > 450 else 352) if name == 'front' else (352 if z > -380 else 461)
                deep = 62 if name == 'front' else 74
                drop = min(e[1] + 6, 372)
                rows.append((z, [(s * x, y, z) for x, y in ((e[0] + 4, e[1] + 15), (e[0] - 8, e[1] + 20), (e[0] - deep * 0.6, e[1] + 18), (e[0] - deep, max(floor + 5, e[1] - 6 if floor < 400 else floor + 5)), (e[0] - deep - 6, floor))]))
                o = shape.ring(sk.moved(shape.ring, np.array([shape.at(z, 330)]), 0) if False else shape.at(z, 318)[None], -12)[0][0]
                cap.append((z, [(s * x, y, z) for x, y in ((o[0] - 52, 300), (o[0] - 58, 310), (e[0] + 6, e[1] + 4))]))
            face = Surf(rows, (-s * 0.4, 1, 0), 90)
            L = face.long
            wells = [([(z, v) for z, v in dense([(z0 + 60, L * (0.2 + 0.12 * k)), (z1 - 60, L * (0.2 + 0.12 * k)), (z1 - 60, L * (0.23 + 0.12 * k)), (z0 + 60, L * (0.23 + 0.12 * k))], 40)], -1.2, 1.2, 1) for k in range(3)]
            geo = panel(Geo(), face, GRAIN, whole(face), wells, (), 2.6, 2.5, uv=True, corner=8, clips=5, letters='>PP<', grid=22, step=12) if name == 'front' else rear_step(s, line)
            node(f'sill-plate-{name}-{side}', ROOT, C(s * 710, 360, (z0 + z1) / 2), more.has(geo), out=[-s * 0.1, 0.18, 0])
            face = Surf(cap, (s * 0.4, 1, 0), 60)
            geo = panel(Geo(), face, 'plastic-black', whole(face, 1), (), (), 1.4, 1, uv=True, corner=4, grid=30, step=16)
            node(f'sill-plate-outside-{name}-{side}', ROOT, C(s * 765, 310, (z0 + z1) / 2), more.has(geo), out=[s * 0.14, 0.1, 0])
        # Beside the feet, in front of the door.
        rows = []
        for z in (856, 890, 940, 1010, 1070):
            # Its foot follows the carpet up the slope.
            foot = min(374, 322 + 166 * (max(0, z - 780) / 220) ** 1.95)
            q = [shape.ring(shape.at(min(z, 1000), y)[None], -114 - max(0, z - 900) * 0.18)[0][0][0] for y in (610, 520, 430, 372)]
            rows.append((z, [(s * min(x, 731), y, z) for x, y in zip(q, (616, 520, 430, foot))]))
        face = Surf(rows, (-s, 0, 0), 90)
        L = face.long
        geo = panel(Geo(), face, GRAIN, whole(face), [(dense([(880, L * 0.15), (1040, L * 0.15), (1040, L * 0.85), (880, L * 0.85)], 24), 5, 12, 16)], (), 2.6, 3, uv=True, corner=16, clips=4, letters='>PP<', grid=20, step=12)
        node(f'kick-panel-{side}', ROOT, C(s * 725, 480, 950), more.has(geo), out=[-s * 0.16, 0, -0.1])


def curtain_airbags():
    """Folded above the doors, behind the lining's edge, with the gas generator in the rear."""
    for s, side in HANDS:
        line = []
        for z in (600, 480, 350, 200, 50, -100, -300, -550, -800, -1000, -1200):
            ex, ey = lining_edge(min(z, 520))
            line.append(C(s * (ex + (-6 if z < 520 else 8)), ey + 33 - (max(0, z - 520) * 0.45), z))
        # The bag, rolled up and held by tape. 2 m² of coated cloth weigh 0.5 kg, and fill a roll of this size to two thirds.
        bag = more.taped(Geo(), line, 21, 'tape-cloth', 0.05)
        geo = Geo()
        for k in range(1, len(line) - 1):
            p = line[k]
            slab(geo, 'steel-galvanized', fillet([(-13, -9), (13, -9), (13, 24), (-13, 24)], 4), 1.6, more.facing(p + C(s * 11, 0, 0), C(s, 0, 0), C(0, 0, 1)), [circle(0, 16, 3.6, 12)])
        a, b = C(s * (lining_edge(-1230)[0] + 6), lining_edge(-1230)[1] + 32, -1230), C(s * (lining_edge(-1480)[0] - 10), lining_edge(-1480)[1] + 34, -1480)
        gas = airbags.tube_generator(15, (b - a).length, more.facing(b, a - b), 2.5, fill=0.3)
        more.plug(gas, b, (b - a).normalized(), C(0, 1, 0), 14, 10, 14, 'plastic-yellow', 2)
        # Its pipe into the bag.
        tube(gas, 'steel-galvanized', [a, a + (a - b).normalized() * 30], 6)
        for t in (0.25, 0.75):
            tube_ = a.lerp(b, t)
            slab(geo, 'steel-galvanized', fillet([(-9, -17), (9, -17), (9, 32), (-9, 32)], 4), 1.6, more.facing(tube_ + C(s * 16.5, 0, 0), C(s, 0, 0), b - a), [circle(0, 24, 3.6, 12)])
        more.label(gas, more.facing(a.lerp(b, 0.5) + C(-s * 15.2, 0, 0), C(-s, 0, 0)), 'unread-tag', 36)
        node(f'curtain-airbag-{side}', ROOT, C(s * 540, 1470, -300), more.has(geo, 'molding', 'pressing'), out=[-s * 0.1, -0.2, 0])
        node(f'curtain-airbag-bag-{side}', f'curtain-airbag-{side}', C(s * 540, 1470, -300), bag)
        node(f'curtain-airbag-inflator-{side}', f'curtain-airbag-{side}', a.lerp(b, 0.5), gas)


def mirror():
    size((-10, 1350, 510, 280, 90), 'measured', 'the mirror: middle and size, seen in two photos, ± 13, 16, 45. They say 486 to the front, where the headlining is')
    # Its foot on the glass, with the camera's housing beside it.
    y = lambda z, x=0: float(shape.glass(np.array([[abs(x), z]], float))[0][0][1]) - 12.5
    geo = Geo()
    # Hollow and open to the glass: the camera (assemblies/sensors) and its bracket are inside.
    rows, inner = [], []
    for z, w, h in ((742, 40, 6), (730, 60, 44), (690, 64, 68), (640, 64, 70), (612, 60, 62), (606, 54, 52)):
        t = y(z)
        u, d = max(w - 3, 5), max(h - 3, 2)
        inner.append([C(x, yy, min(738, max(610, z))) for x, yy in ((-u, t), (u, t), (u * 0.94, t - d * 0.7), (u * 0.6, t - d), (-u * 0.6, t - d), (-u * 0.94, t - d * 0.7))])
        rows.append([C(x, yy, z) for x, yy in ((-w, t), (w, t), (w * 0.94, t - h * 0.7), (w * 0.6, t - h), (-w * 0.6, t - h), (-w * 0.94, t - h * 0.7))])
    loft(geo, BLACK, rows)
    geo.put(more.within(loft(Geo(), BLACK, inner)), Matrix())
    lathe(geo, GLOSS, [(9, -2), (9, 1), (7, 2.5), (0.1, 2.5)], more.facing(C(0, y(724) - 36, 727), C(0, 0.1, 1)), 24)
    more.plug(geo, C(20, y(606) - 24, 603), C(0, 0.4, -1), C(0, 1, 0), 18, 9, 14, 'plastic-white', 10)
    more.raised(geo, BLACK, more.facing(C(0, y(650) - 70, 650), C(0, -1, -0.1)), '>PC<', 6)
    node('windshield-camera', ROOT, C(0, y(660), 660), more.has(geo, 'molding'), out=[0, -0.05, -0.2])
    ball = C(-10, 1368, 540)
    geo = Geo()
    foot = C(-62, y(622, 62) + 2, 622)
    lathe(geo, 'plastic-black', [(17, -9), (17, -2), (13, 0), (0.1, 0)], more.facing(foot, C(0, 0.9, 0.5)), 24)
    path = more.along([foot, foot + C(6, -22, -10), ball + C(-14, 16, 14), ball], 5)
    loft(geo, BLACK, [[p + a * 9 * math.cos(t) + b * 6.5 * math.sin(t) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)] for p, a, b, *_ in path])
    lathe(geo, 'steel-bare', [(0.1, -9), (6, -6.5), (9, 0), (6, 6.5), (0.1, 9)], more.facing(ball, C(0, 0, -1)), 20)
    node('inner-mirror-foot', ROOT, foot, more.has(geo, 'molding'), out=[0, -0.1, -0.24])
    # The head, turned a little to the driver. It tilts on the ball.
    node('inner-mirror', ROOT, ball, out=[0, -0.1, -0.32])
    face = more.facing(C(-10, 1350, 510), C(0.16, -0.04, -1), C(-1, 0, 0))
    out = [(-138, -8), (-134, 30), (-118, 39), (0, 46), (118, 39), (134, 30), (138, -8), (128, -33), (110, -39), (52, -42), (30, -48), (-30, -48), (-52, -42), (-110, -39), (-128, -33)]
    line, _ = smooth_line([*out, out[0]], 70)
    line = [Vector((p[0], p[1])) for p in line[:-1]]
    geo = Geo()
    ring = lambda k, z: [face @ Vector((p.x * k, p.y * (1 - (1 - k) * 1.6), -z)) for p in line]
    loft(geo, BLACK, [ring(0.5, 30), ring(0.86, 26), ring(0.97, 12), ring(1.0, -2), ring(1.0, -7), ring(0.985, -9), ring(0.95, -9), ring(0.945, -7.5)][::-1][::1], (False, True))
    glass = [Vector((p.x * 0.95, p.y * (1 - 0.05 * 1.6))) for p in line]
    slab(geo, 'chrome', glass, 1.2, face @ Matrix.Translation((0, 0, 6.2)), bevel=0.2)
    lathe(geo, 'label-yellow', [(2.4, 0), (2.4, 0.6), (0.1, 0.6)], face @ Matrix.Translation((16, -43, 9)), 12)
    node('look-inner-mirror', 'inner-mirror', ball, more.has(geo, 'molding'))


def build():
    begin((0, 0, 0))
    node(ROOT)
    headlining()
    for s, side in HANDS:
        visor(s, side)
    for part in (map_lamp, room_lamp, grips, pillars, quarter, sills, curtain_airbags, mirror):
        part()


if __name__ == '__main__':
    build()
    finish(os.path.join(FOLDER, 'cabin-trim.glb'))
