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
from cabin import hermite, more  # noqa: E402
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
b_front = lambda y: edge(FRONT, 1, y, lambda p: p[2] < -60 and 372 < p[1])
b_rear = lambda y: edge(REAR, 1, y, lambda p: -240 < p[2] and 350 < p[1])
c_rear = lambda y: edge(REAR, 1, y, lambda p: p[2] < -900)
sill_f = lambda z: edge(FRONT, 2, z, lambda p: p[1] < 372)
sill_r = lambda z: edge(REAR, 2, z, lambda p: p[1] < 372)
roof_y = lambda z, x=0: shape.ceiling(x, z)


def lining_edge(z):
    """The headlining's side edge: along the door openings, then above the quarter window."""
    if z > -150:
        p = top_f(min(z, 520))
        return p[0] - 6.2, p[1] - 3.8
    if z > -1000:
        p = top_r(max(min(z, -230), -960))
        return p[0] - 6.2, p[1] - 3.8
    a = top_r(-960)
    k = min(1, (-1000 - z) / 130)
    return a[0] - 5 + k * 34 - max(0, (-1500 - z)) * 0.06, a[1] - 3 - k * 12 - max(0, (-1500 - z)) * 0.07


GLASS = shape.glass(shape.on('pillar-a', shape.glass), -14)[0]
glass_edge = lambda z: np.array(edge(GLASS, 2, z, lambda p: True))
UPPER = shape.on('windshield-upper', shape.glass, True)
UPPER = UPPER[np.argsort(UPPER[:, 0])]
# The windshield's upper edge: how far to the front, by how far from the middle.
glass_top = lambda x: float(np.interp(abs(x), UPPER[:, 0], UPPER[:, 1]))
ease = lambda t: (lambda c: c * c * (3 - 2 * c))(min(1.0, max(0.0, t)))
# The roof's front beam hangs lowest in the middle.
under_glass = lambda x, z: float(shape.glass(np.array([[abs(x), z]], float))[0][0][1]) - 21 - 15 * ease((400 - abs(x)) / 300)
STATIONS = [640, 605, 570, 545, 520, 495, 470, 445, 420, 395, 365, 330, 300, 240, 180, 60, -60, -200, -350, -500, -650, -800, -950, -1050, -1150, -1300, -1450, -1600, -1720, -1810]


def across(a, b, bulge):
    a, b = np.array(a, float), np.array(b, float)
    out = np.array([-1, -0.18 if a[1] > 1000 else 0, 0]) * bulge
    return [a, a + (b - a) * 0.12 + out * 0.72, a + (b - a) * 0.34 + out, a + (b - a) * 0.66 + out, a + (b - a) * 0.88 + out * 0.72, b]


def pillar_row(z, bulge=26):
    """The windshield pillar's cover across, from the glass down to the door opening."""
    return across(glass_edge(z) + [-20, -10, 0], top_f(z) + [-4, 0, 0], bulge)


def lining_row(z):
    """
    Across the car, from the middle to the side edge. In front it rises to just below the windshield's edge, and at the sides it wraps down over
    the top of the pillar's cover, as in the photos.
    """
    ex, ey = lining_edge(z)
    mid = roof_y(min(z, 500)) - UNDER - (-max(0, z - 390) * 0.16) - (max(0, -1660 - z) * 0.10)
    line = np.array([(0, mid), (190, mid - 3), (360, mid - 12), (0.80 * ex, mid - 30), (0.91 * ex, 0.45 * mid + 0.55 * ey + 6), (ex, ey)])
    # Two more between the last ones, so that the front can be a corner.
    t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    line = np.vstack([line[:5], hermite(t, line, t[4] + (t[5] - t[4]) * np.array([1 / 3, 2 / 3])), line[5:]])
    front = ease((z - 270) / 180)
    if front:
        row = pillar_row(z, 29)
        a, b, c, d = row[:4]
        top = lambda x: (x, line[2][1] - 11 + (under_glass(x, max(z, glass_top(x))) - line[2][1] + 11) * ease((z - glass_top(x) + 130) / 130))
        new = np.array([line[0], line[1], line[2], top(490), np.array(top(a[0] - 26)) - [0, 5], b[:2] + [0, -5], (c[:2] + d[:2]) / 2, (ex, ey + 1)])
        line = line + (new - line) * front
    for k in range(3):
        x = line[k][0]
        line[k][1] += (under_glass(x, max(z, glass_top(x))) - line[k][1]) * ease((z - glass_top(x) + 70) / 70)
    return [(x, y, z) for x, y in line]


LINING = Surf([(z, [(-x, y, q) for x, y, q in lining_row(z)[:0:-1]] + lining_row(z)) for z in STATIONS[::-1]], (0, -1, 0), 220, wraps=True)


def dense(l, step=22):
    return [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(l, l[1:] + l[:1]) for t in np.linspace(0, 1, max(2, round(math.dist(a, b) / step) + 1))[:-1]]


def on_lining(l, step=16):
    """A loop given as (left, front)."""
    return [(z, LINING.find(z, x, 0)) for x, z in dense(l, step)]


# Where the headlining ends on the pillar's cover, as (front, up), from the door to the glass.
SEAM = size([(299, 1346), (325, 1341), (355, 1338), (390, 1336), (425, 1336), (460, 1339), (490, 1346), (510, 1357), (522, 1371)], 'measured', 'the seam between headlining and pillar cover: one fitted photo, met with our surfaces, ± 20')
VISOR_Z, VISOR_X = (282, 430), (150, 515)


def headlining():
    L = LINING.long
    tail = lambda x: -1776 + 2 * (abs(x) / 540) ** 2
    # In front it ends just inside the windshield's edge. At the sides it goes around the corner of the view and down over the pillar's cover, to the
    # door: read off cabin/uk-1-big.jpg through its fitted camera, ± 20.
    seam = [(z, LINING.find(z, y, 1, (0.8, 1))) for z, y in SEAM]
    # In the middle it makes way for the mirror's foot.
    ahead = lambda x: -16 + 30 * ease((abs(x) - 50) / 110)
    top = [(glass_top(x) + ahead(x), LINING.find(glass_top(x) + ahead(x), x, 0, (0.5, 1))) for x in np.linspace(0, 515, 24)]
    # Between them a round corner.
    (z0, v0), (z1, v1) = seam[-1], top[-1]
    round_ = smooth_line([seam[-2], seam[-1], (z0 + 1, v0 + (v1 - v0) * 0.25), (z0 - 5, v0 + (v1 - v0) * 0.46), (z0 - 17, v0 + (v1 - v0) * 0.66), (z0 - 32, v0 + (v1 - v0) * 0.83), top[-1], top[-2]], 60)[0]
    keep = [k for k in range(60) if v1 + 4 < round_[k][1] < v0 - 4]
    top += [tuple(round_[k]) for k in keep[::-1][::4]]
    half = [(z, L - 3) for z in np.linspace(tail(540), SEAM[0][0] - 8, 78)] + seam + top[::-1]
    outline = [(z, L - v) for z, v in half] + [(z, v) for z, v in half[::-1]][1:]
    outline = outline[::-1] + [(tail(k * 555), 3 + (L - 6) * (k / 1.97 + 0.5)) for k in np.linspace(-0.985, 0.985, 41)[::-1]][1:-1][::-1]
    wells = []
    for s, _ in HANDS:
        x0, x1 = VISOR_X
        wells.append((on_lining([(s * (x0 - 6), VISOR_Z[0] - 6), (s * (x1 + 8), VISOR_Z[0] - 10), (s * (x1 - 6), VISOR_Z[1] - 16), (s * (x0 - 6), VISOR_Z[1] + 6)]), 7, 9, 18))
    holes = [on_lining([(-88, 366), (88, 366), (98, 352), (106, 300), (105, 204), (94, 194), (-94, 194), (-105, 204), (-106, 300), (-98, 352)]), on_lining([(-52, -496), (52, -496), (52, -576), (-52, -576)]), on_lining([(-380, -1143), (-480, -1143), (-480, -1217), (-380, -1217)])]  # the last one for the middle belt's reel
    geo = panel(Geo(), LINING, CLOTH, outline, wells, holes, 5, 4, uv=True, corner=14, grid=30, step=9, back='foam')
    # The dark joint between it and the pillars' covers, a thin line in the photos.
    for flip in (lambda v: v, lambda v: L - v):
        p, n, *_ = LINING(np.array([(z, flip(v)) for z, v in seam]))
        tube(geo, 'foam', [C(*q) for q in p + n * 4.2 + [0, -0.4, 0]], 0.9, 12, 6)
    # The plate around the slot that the middle belt comes out of. A light one shows in cabin/uk-13-big.jpg, its size is by eye.
    at = LINING.spot(-1180, LINING.find(-1180, -430, 0), 0, up=(0, 0, 1))
    more.body(geo, GRAY, at, rect(-60, 60, -46, 46, 12), -3, 23, 5)
    prism(geo, BLACK, at, -36, 36, -9, 9, 21, 23.3, 1)
    node('headlining', ROOT, C(0, 1500, -600), more.has(geo, 'weave', 'molding'), out=[0, -0.35, 0])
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
            top = [C(x, roof_y(z, x) - 10, z) for x in np.linspace(-half, half, 15)]
            low = [C(x, roof_y(z, x) - 10 - (4 + 5 * abs(math.sin(z / 40))), z) for x in np.linspace(half, -half, 15)]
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
        pts = across(a, b, bulge[k] if isinstance(bulge, (list, tuple)) else bulge)
        rows.append((k * 60, [(s * p[0], p[1], p[2]) for p in pts]))
    return Surf(rows, (-s, 0, 0), 120)


def whole(face, inset=2.0):
    """The outline of all of a surface."""
    u0, u1 = face.t[0] + 1, face.t[-1] - 1
    L = face.long - inset
    return dense([(u0, inset), (u1, inset), (u1, L), (u0, L)], 20)


def pillars():
    for s, side in HANDS:
        # The one beside the windshield, down to the dashboard. Its lower half goes above the small window, and a leg goes behind that.
        up = lambda z: shape.ring((shape.level(shape.upper, z) + [0, float(np.interp(z, (880, 985), (-13, -4)))])[None], -72)[0][0]
        # Its upper end reaches up behind the headlining, which lies on it.
        st = []
        for z in (268, 299, 340, 390, 440, 490):
            high = np.interp(z, *np.array(SEAM).T) + 26
            v = np.linspace(LINING.find(z, high, 1, (0.8, 1)), LINING.long, 6)
            p, n, *_ = LINING(np.stack([np.full(6, float(z)), v], 1))
            # Beside the door it stands a bit off the steel.
            st.append((z, p + n * 6.5 - np.outer(np.linspace(0, 1.6, 6), [1, 0, 0])))
        for z in (535, 560, 610, 655, 735, 830, 910, 985, 1050):
            st.append((z, np.array(pillar_row(z) if z < 700 else across(glass_edge(z) + [-14, -10, 0], up(z), float(np.interp(z, (735, 830, 910, 985, 1050), (25, 26, 29, 31, 28)))))))
        face = Surf([(k * 45, [(s * p[0], p[1], p[2]) for p in row]) for k, (z, row) in enumerate(st)], (-s, 0, 0), 120)
        geo = panel(Geo(), face, GRAY, whole(face), (), (), 2.6, 3, uv=True, corner=8, clips=4, letters='>PP<', grid=20, step=11)
        node(f'pillar-front-{side}', ROOT, C(s * 640, 1200, 780), more.has(geo), out=[-s * 0.16, 0.02, -0.12])
        # A block between it and the steel gives way when a head hits the cover.
        geo = Geo()
        more.body(geo, 'plastic-white', face.spot(425, face.long * 0.3, -4) @ Matrix.Rotation(math.pi, 4, 'Y'), rect(-34, 34, -8, 8, 3), 0, 9, 1)
        node(f'pillar-front-spacer-{side}', ROOT, C(s * 620, 1240, 700), more.has(geo, 'molding', 'ribs', 'shape'), out=[-s * 0.1, 0.02, -0.08])
        # The leg between the door and the small window: flat beside the door, and turned out to the glass at the window's clear part. Its upper end
        # lies behind the pillar's cover, where the real one is one piece with it.
        f = lambda y: edge(FRONT, 1, y, lambda p: p[2] > 640 and 900 < p[1] < 1180)
        pane_x = lambda y, z: float(shape.ring(shape.at(z, y)[None], -13)[0][0][0])
        st = []
        for k, (y, end) in enumerate(((1203, 846), (1190, 848), (1174, 852), (1158, 858), (1140, 857), (1115, 858), (1090, 859), (1064, 861))):
            a = f(min(y, 1165)) + [-7, 0, 27]
            if y > 1165:
                a = np.array([a[0] - 6, y, a[2]])
            deep = pane_x(y, end) - (0 if y < 1150 else 8) if y < 1165 else a[0] + (14 if y < 1180 else 2)
            z = a[2]
            a[0] -= 1.5
            row = [(a[0], y, z), (a[0] - 4, y, z + 9), (a[0] - 3, y, z + (end - z) * 0.4), (a[0] + (deep - a[0]) * 0.12, y, z + (end - z) * 0.68), (a[0] + (deep - a[0]) * 0.45, y, z + (end - z) * 0.88), (deep, y, end)]
            st.append((k * 40, [(s * p[0], p[1], p[2]) for p in row]))
        face = Surf(st, (-s, 0, -0.2), 120)
        geo = panel(Geo(), face, GRAY, whole(face), (), (), 2.2, 1.5, uv=True, corner=4, letters='>PP<', grid=14, step=8)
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
        # Its upper end goes up behind the headlining's edge, which hides it.
        st = [(b_front(y) + [by, 0, 0], b_rear(y) + [by, 0, 0]) for y, by in ((1436, 1), (1412, -5), (1385, -9), (1300, -9), (1210, -9), (1120, -9), (1030, -9))]
        st[0] = tuple(p + [-4, 24, 0] for p in st[0])
        # The opening's corner is round, and the cover goes straight up past it.
        foot, way = st[3][0], st[3][0] - st[4][0]
        st = [(np.array([a[0], a[1], min(a[2], foot[2] + way[2] / way[1] * (a[1] - foot[1]) + 3)]), b) for a, b in st]
        face = strip_(st, [2, 7, 10, 15, 18, 19, 18], s)
        L = face.long
        slot = dense([(216, L * 0.56), (310, L * 0.56), (310, L * 0.76), (216, L * 0.76)], 16)
        geo = panel(Geo(), face, GRAY, whole(face), [(slot, 4, 4, 6)], [dense([(224, L * 0.60), (302, L * 0.60), (302, L * 0.71), (224, L * 0.71)], 12)], 2.6, 3, uv=True, corner=6, clips=4, letters='>PP<', grid=14, step=9)
        node(f'pillar-center-upper-{side}', ROOT, C(s * 620, 1200, -160), more.has(geo), out=[-s * 0.2, 0.05, 0])
        ys = (1022, 940, 850, 740, 620, 520, 440, 380)
        st = [(b_front(y) + [-9, 0, 0], b_rear(y) + [-9, 0, 0 if y > 560 else -24]) for y in ys]
        face = strip_(st, [18, 20, 21, 22, 28, 52, 74, 78], s)
        L = face.long
        geo = panel(Geo(), face, GRAIN, whole(face), [(dense([(70, L * 0.2), (190, L * 0.2), (190, L * 0.8), (70, L * 0.8)], 16), 3, 8, 12)], (), 2.8, 3, uv=True, corner=8, clips=6, letters='>PP<', grid=16, step=10)
        node(f'pillar-center-lower-{side}', ROOT, C(s * 720, 700, -150), more.has(geo), out=[-s * 0.2, 0, 0])


class Side:
    """The body's side, seen from within: `relief` takes it as it is, and the rest of a `Surf` comes along."""

    def __init__(self, s):
        self.s = s

    def __call__(self, uv):
        p, n, a, b = shape.ring(np.asarray(uv, float).reshape(-1, 2))
        m = np.array([self.s, 1, 1])
        # Beside the headlining it leans in, so that its upper edge lies behind that.
        lean = np.clip(p[:, 1] - 1345, 0, None) * np.clip((p[:, 2] + 1330) / 120, 0, 1) * 0.2
        return (p - np.stack([lean, 0 * lean, 0 * lean], 1)) * m, n * m, a * m, b * m

    spot = Surf.spot


def quarter():
    """Around the window beside the third row: one piece from the rear door to the tailgate, and a rail above it."""
    at = lambda z, y: tuple(shape.at(z, y))
    for s, side in HANDS:
        face = Side(s)
        # A height on this trim, as one on the painted skin outside of it, which lies up to 30 mm higher.
        def within(z, y):
            v = y
            for _ in range(6):
                p, n, *_ = shape.ring(shape.at(z, v)[None])
                v += y - (p - n * 77)[0][1]
            return tuple(shape.at(z, v))

        # It covers the black print around the window but for its inner 6 mm, and turns out to the glass there. At the top it's open: a U, whose ends
        # go up behind the headlining and the rail.
        pane = sk.even(sk.rounded(np.array(shape.pane('quarter')), 25), 14, True)
        hole = sk.moved(shape.ring, pane, 52)
        around = [tuple(p) for p in sk.moved(shape.ring, pane, 30)]
        spots = shape.ring(hole)[0]
        front = int(np.argmax(np.where(spots[:, 2] > -1200, hole[:, 1], -1e9)))
        hole, spots = np.roll(hole, -front, 0), np.roll(spots, -front, 0)
        if spots[4][2] < spots[0][2] - 40:
            hole, spots = np.roll(hole[::-1], 1, 0), np.roll(spots[::-1], 1, 0)
        top = within(-1100, 1428)[1]
        go = [k for k in range(len(hole)) if hole[k, 1] < top]
        stop = next((k for k in range(go[0] + 25, len(hole)) if hole[k, 1] > 1411), go[-1])
        inner = [tuple(p) for p in hole[go[0]: stop]]
        z_ = spots[stop - 1][2]
        # It ends in front of the channel that the tailgate's gas strut stands in, and beside the rear door just behind its seal.
        door = [(y, c_rear(y)[2] - (14 if y < 1200 else 14 + 7 * ease((y - 1200) / 150))) for y in (1104, 1150, 1200, 1250, 1300, 1340, 1375, 1402, 1424)]
        outline = [within(z, y) if y > 1200 else at(z, y) for y, z in door] + inner + [at(z_, 1424), at((z_ - 1700) / 2, 1418), at(-1700, 1405), at(-1702, 1310), at(-1722, 1240), at(-1780, 1180), at(-1822, 1140), at(-1868, 1104), at(-1800, 1104), at(-1500, 1104)]
        geo = panel(Geo(), face, GRAY, outline, [(around, 28, 18, 12)], (), 2.8, 4, uv=True, corner=10, sunk=-74, letters='>PP<', grid=24, step=12)
        for q in (at(-1300, 1118), at(-1560, 1118), at(-1790, 1122), within(-1092, 1290), within(-1070, 1370), at(-1712, 1290)):
            more.clip(geo, 'plastic-black', face.spot(*q, -79) @ Matrix.Rotation(math.pi, 4, 'Y') @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Translation((0, 5, 0)), long=11)
        node(f'quarter-trim-{side}', ROOT, C(s * 650, 1250, -1500), more.has(geo), out=[-s * 0.2, 0, 0])
        rows = []
        for z in (-1085, -1200, -1350, -1500, -1640, -1696):
            ex, ey = lining_edge(z)
            q = shape.ring(shape.at(z, 1416)[None], -78)[0][0]
            a, b = np.array([ex + (15 if z > -1300 else 11), ey + 16, z]), np.array([q[0], q[1] if q[1] < ey - 6 else ey - 14, z])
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
        for z in (470, 410, 350, 200, 50, -100, -300, -550, -800, -1000, -1200):
            ex, ey = lining_edge(min(z, 520))
            line.append(C(s * (ex + -6), ey + 33 - (max(0, z - 520) * 0.45), z))
        # The bag, rolled up and held by tape. 2 m² of coated cloth weigh 0.5 kg, and fill a roll of this size to two thirds.
        bag = more.taped(Geo(), line, 21, 'tape-cloth', 0.05)
        geo = Geo()
        for k in range(1, len(line) - 1):
            p = line[k]
            slab(geo, 'steel-galvanized', fillet([(-13, -6), (13, -6), (13, 24), (-13, 24)], 4), 1.6, more.facing(p + C(s * 13.5, 0, 0), C(s, 0, 0), C(0, 0, 1)), [circle(0, 16, 3.6, 12)])
        a, b = C(s * (lining_edge(-1230)[0] + 6), lining_edge(-1230)[1] + 32, -1230), C(s * (lining_edge(-1480)[0] - 10), lining_edge(-1480)[1] + 34, -1480)
        gas = airbags.tube_generator(15, (b - a).length, more.facing(b, a - b), 2.5, fill=0.3)
        more.plug(gas, b, (b - a).normalized(), C(0, 1, 0), 14, 10, 14, 'plastic-yellow', 2)
        # Its pipe into the bag.
        tube(gas, 'steel-galvanized', [a, a + (a - b).normalized() * 30], 6)
        for t in (0.25, 0.75):
            tube_ = a.lerp(b, t)
            slab(geo, 'steel-galvanized', fillet([(-9, -17), (9, -17), (9, 32), (-9, 32)], 4), 1.6, more.facing(tube_ + C(s * 18.5, 0, 0), C(s, 0, 0), b - a), [circle(0, 24, 3.6, 12)])
        more.label(gas, more.facing(a.lerp(b, 0.5) + C(-s * 15.2, 0, 0), C(-s, 0, 0)), 'unread-tag', 36)
        node(f'curtain-airbag-{side}', ROOT, C(s * 540, 1470, -300), more.has(geo, 'molding', 'pressing'), out=[-s * 0.1, -0.2, 0])
        node(f'curtain-airbag-bag-{side}', f'curtain-airbag-{side}', C(s * 540, 1470, -300), bag)
        node(f'curtain-airbag-inflator-{side}', f'curtain-airbag-{side}', a.lerp(b, 0.5), gas)


# The mirror's front as (right, up) from its middle, off cabin/uk-4-big.jpg, which looks straight at it, and by-number/87810-0WW30: right half only.
MIRROR = size([(0, 41), (60, 39.5), (100, 37), (114.5, 35), (126, 28.5), (133, 18), (137.5, -2), (137, -16), (133, -28), (124, -35), (112, -38), (74, -39.5), (40, -40.5), (33, -43.5), (26, -46.8), (13, -47.3), (0, -47.3)], 'measured', 'the inner mirror’s outline: scaled by its width of 276, ± 2')
MIRROR_GLASS = size([(0, 31.8), (60, 30.5), (108, 27.8), (120, 25.6), (126, 20.5), (129, 10), (130, -4), (129, -18), (126, -26), (119, -29.6), (100, -30), (50, -30), (0, -30)], 'measured', 'its glass: 260 wide, 62 high, ± 2')
MIRROR_DEEP = size(33, 'guessed', 'the inner mirror from glass to back: 25 to 40, by the drawing. No photo from the side')


def half_round(points, n):
    """A soft closed line through half an outline, from its top over the right to its foot, and its mirror picture."""
    half, _ = smooth_line(points, n)
    return np.vstack([half, half[-2:0:-1] * [-1, 1]])[::-1]


def toward_line(loop, middle, points):
    """Where the ways from `middle` through `points` cross a closed line around it."""
    out = []
    for p in points:
        way = (p - middle) / np.linalg.norm(p - middle)
        a, b = loop - middle, np.roll(loop, -1, 0) - middle
        side = a[:, 0] * way[1] - a[:, 1] * way[0], b[:, 0] * way[1] - b[:, 1] * way[0]
        for k in np.flatnonzero(side[0] * side[1] <= 0):
            t = side[0][k] / (side[0][k] - side[1][k]) if side[0][k] != side[1][k] else 0
            q = a[k] + (b[k] - a[k]) * t
            if q @ way > 0:
                out.append(middle + q)
                break
    return np.array(out)


# The camera's cover and the mirror's foot were drawn 73 mm further to the front, and go along with the camera's window in the glass.
BACK = 691 - shape.CAMERA_SPOT[1]


def camera_cover():
    """The cover of the camera behind the windshield. Its left edge and its nose follow the black field on the glass, off two photos of this car."""
    y = lambda z, x=0: float(shape.glass(np.array([[abs(x), z - BACK]], float))[0][0][1]) - 12.5
    geo = Geo()
    # Hollow and open to the glass: the camera (assemblies/sensors) and its bracket are inside.
    rows, inner = [], []
    for z, left, right, h in ((742, 40, -44, 6), (730, 56, -66, 44), (690, 62, -100, 68), (650, 62, -112, 70), (628, 60, -112, 62), (622, 54, -106, 52)):
        mid, w = (left + right) / 2, (left - right) / 2
        u, d = w - 3, max(h - 3, 2)
        # The mirror's foot goes in above its rear end. The real one has a notch there.
        low = 30 * ease((672 - z) / 26)
        inner.append([C(mid + x, yy, min(738, max(625, z)) - BACK) for x, yy in ((-u, y(z, mid - u) - low), (u, y(z, mid + u) - low), (u * 0.95, y(z) - d * 0.7), (u * 0.7, y(z) - d), (-u * 0.7, y(z) - d), (-u * 0.95, y(z) - d * 0.7))])
        rows.append([C(mid + x, yy, z - BACK) for x, yy in ((-w, y(z, mid - w) - low), (w, y(z, mid + w) - low), (w * 0.95, y(z) - h * 0.7), (w * 0.7, y(z) - h), (-w * 0.7, y(z) - h), (-w * 0.95, y(z) - h * 0.7))])
    loft(geo, GRAIN, rows)
    geo.put(more.within(loft(Geo(), BLACK, inner)), Matrix())
    lathe(geo, GLOSS, [(9, -2), (9, 1), (7, 2.5), (0.1, 2.5)], more.facing(C(0, y(724) - 36, 727 - BACK), C(0, 0.1, 1)), 24)
    more.raised(geo, BLACK, more.facing(C(-20, y(650) - 70, 650 - BACK), C(0, -1, -0.1)), '>PC<', 6)
    node('windshield-camera', ROOT, C(0, y(660), 660 - BACK), more.has(geo, 'molding'), out=[0, -0.05, -0.2])


def mirror():
    """
    87810-0WW30: a zinc foot on the glass with its plug on a tab, a ball in a collar, a short tube, and a second ball deep in the housing's back.
    Behind the glass the housing is a bowl with round edges, and in front a rounded frame that widens to a chin with the key and two lamps.
    """
    camera_cover()
    middle = size((-10, 1343, 462), 'measured', 'the mirror’s middle, ± 13, 16, and 45: two fitted photos say 1342 up and 460 to the front, and the older reading 1350 and 486')
    face = more.facing(C(*middle), C(0.16, -0.04, -1), C(-1, 0, 0))
    out, glass = half_round(MIRROR, 90), half_round(MIRROR_GLASS, 90)
    socket = np.array([0, 7.0])
    lip = toward_line(glass, np.zeros(2), out)
    # Both ends of the housing are rounder than its long sides.
    inset = lambda by: np.array([[p.x, p.y] for p in more.grown([Vector(p) for p in out], -by)]) if by else out
    circle_ = lambda r: socket + (out - socket) / np.linalg.norm(out - socket, axis=1)[:, None] * r
    ring = lambda points, z: [face @ Vector((p[0], p[1], z)) for p in points]
    D = MIRROR_DEEP
    rows = [ring(circle_(r), z) for r, z in ((3, -9), (12, -9.5), (19, -14), (22.5, -22), (23.5, -D + 1.2), (24.6, -D))]
    back = inset(13)
    rows += [ring(circle_(24.6) + (back - circle_(24.6)) * t, -D + 0.2 * t) for t in (0.35, 0.7, 1.0)]
    rows += [ring(inset(by), -z) for by, z in ((9, D - 1.2), (5.5, D - 3.4), (2.6, D - 7), (0.8, D - 12.5), (0.2, D - 19), (0, 10), (0, 8.2), (0.7, 7.9), (0.7, 7.3), (0, 7), (0, 3))]
    rows += [ring(out + (lip - out) * t, z) for t, z in ((0.06, -1), (0.2, 0.6), (0.42, 1.5), (0.68, 1.3), (0.9, 0.3), (0.98, -1.2), (1.0, -3))]
    geo = Geo()
    loft(geo, GRAIN, rows, (True, False))
    slab(geo, 'chrome', [Vector(p) for p in more.grown([Vector(p) for p in glass], 0.4)], 3, face @ Matrix.Translation((0, 0, -4.4)), bevel=0.2)
    # The chin: the key that turns the dimming on and off, the lamp that says so, and the eye for light from behind.
    prism(geo, BLACK, face, -8.5, 8.5, -44.4, -39.8, -1, 2.6, 0.7)
    text(geo, face @ Matrix.Translation((0, -42.1, 2.6)), 'AUTO', 2.6)
    for x, mat in ((-18, 'label-yellow'), (18, 'lamp-frosted')):
        prism(geo, GLOSS, face, x - 3.2, x + 3.2, -44.6, -39.6, -1, 1.5, 0.5)
        prism(geo, mat, face, x - 2.3, x + 2.3, -43.8, -40.4, 0, 1.9, 0.4)
    # In its back, the eye for the light ahead, toward the car's left.
    behind = face @ Matrix.Translation((-80, -7, -D)) @ Matrix.Rotation(math.pi, 4, 'Y')
    prism(geo, GLOSS, behind, -7, 7, -7, 7, -2, 0.6, 1)
    prism(geo, 'lamp-frosted', behind, -4.6, 4.6, -4.6, 4.6, -1, 1, 0.6)
    more.raised(geo, GRAIN, face @ Matrix.Translation((62, 4, -D)) @ Matrix.Rotation(math.pi, 4, 'Y'), '87810-0WW30', 3.4, 0.3)
    ball = face @ Vector((*socket, -19))
    node('inner-mirror', ROOT, ball, out=[0, -0.1, -0.32])
    node('look-inner-mirror', 'inner-mirror', ball, more.has(geo, 'molding'))

    # The foot, flat on the glass.
    spot_ = shape.glass(np.array([[5.0, 641.0 - BACK]]))
    n = C(*(spot_[1][0] * [0, 1, 1])).normalized()
    top = C(-10, spot_[0][0][1] - 11, 641 - BACK)
    here = more.facing(top, -n, C(-1, 0, 0))
    # The collar hangs at its rear end.
    rear = 1 if (here.to_3x3() @ Vector((0, 1, 0))).dot(C(0, 0, -1)) > 0 else -1
    here = here @ Matrix.Rotation(0 if rear > 0 else math.pi, 4, 'Z')
    # The tab with the plug is on the car's right.
    side = 1 if (here.to_3x3() @ Vector((1, 0, 0))).dot(C(-1, 0, 0)) > 0 else -1
    geo = Geo()
    more.body(geo, 'aluminum-cast', here, [(-17, -25), (17, -25), (20, -6), (20, 18), (12, 26), (-12, 26), (-20, 18), (-20, -6)], 0, 8, 1.2)
    for x in (-9, 9):
        prism(geo, 'aluminum-cast', here, x - 2.2, x + 2.2, -20, 20, 7, 12, 0.8)
    prism(geo, 'aluminum-cast', here, *sorted((side * 16, side * 56)), -14, 2, 1, 4.5, 0.8)
    prism(geo, BLACK, here, *sorted((side * 38, side * 56)), -8, 8, 3, 15, 0.8)
    upper = here @ Vector((0, 19, 32))
    way = (ball - upper).normalized()
    cup = more.facing(upper, way)
    lathe(geo, BLACK, [(13, -12), (16, -9), (19, -5), (21.5, -4), (22, 0), (21.5, 6), (19, 9.5), (15.5, 9.5), (14.5, 5), (12.5, 2)], cup, 40)
    for k in range(4):
        t = math.pi / 4 + k * math.pi / 2
        prism(geo, BLACK, cup @ Matrix.Rotation(t, 4, 'Z'), 13, 20, -3.5, 3.5, -14, -5, 0.8)
    far = (ball - upper).length
    lathe(geo, 'plastic-black-gloss', [(0.1, -11), (6, -9.4), (10, -5), (11.2, 0), (10.6, 5), (9.6, 9), (9.2, 14), (9.2, far - 16), (8.2, far - 11), (7, far - 8), (9.6, far - 4.5), (10.6, far), (9, far + 5.5), (5, far + 9), (0.1, far + 10)], cup, 32)
    wire = [here @ Vector((side * 40, 6, 11)), here @ Vector((side * 32, 13, 15)), here @ Vector((side * 23, 16, 18)), upper + way * 5 + C(-18, 0, 0)]
    tube(geo, 'rubber', wire, 2.2, 5, 8)
    node('inner-mirror-foot', ROOT, top, more.has(geo, 'molding'), out=[0, -0.1, -0.24])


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
