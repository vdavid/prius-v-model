"""
Builds what the seats stand on and fold level with, with Blender: carpet with its pads and mats, deck boards, the boxes and tools below them,
the trim beside the load space, hooks, sill plate, and the luggage cover, which moves from below the floor to its place and rolls out. Run by blender/make.sh. Sources: docs/measurements/seats.md. Places are [left, up, front] in the car's mm.
"""
import math
import os
import sys

sys.dont_write_bytecode = True
FOLDER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(FOLDER, '../body'))
sys.path.insert(0, os.path.join(FOLDER, '../lamps'))
sys.path.insert(0, os.path.join(FOLDER, '../../blender'))
from kit import *  # noqa: E402, F403
from seats import *  # noqa: E402, F403
import details as more  # noqa: E402
import shape  # noqa: E402
from tail_shape import room as tail_room  # noqa: E402

G = ROWS['floor']
TOP, TAIL, LOW, HIGH = G['top'], G['tail'], G['carpet'], G['rear_carpet']
ARCH, WIDEST = G['between_arches'] / 2, G['widest'] / 2
FRONT = -1764  # where the deck board begins
MEANT = [*[(f'deck-trim-{side}', f'{lid}-{side}') for side in ('left', 'right') for lid in ('deck-trim-lid', 'deck-trim-front-cover', 'lamp-service-lid')], ('deck-trim-left', 'deck-trim-cap-left'), ('deck-trim-right', 'deck-trim-cap-right'), ('trunk-outlet-lid', 'deck-cup-holder-right'), ('cabin-carpet', 'floor-number-lid'), ('deck-cup-holder-left', 'deck-trim-left'), ('deck-cup-holder-right', 'deck-trim-right'), ('jack', 'tool-holder'), ('wheel-nut-wrench', 'tool-holder'), ('jack-handle', 'tool-holder'), ('tire-', 'tool-holder'), ('towing-eyelet', 'tool-holder'),
         ('deck-side-box', 'luggage-cover'), ('lamp-service-lid-left', 'deck-trim-left'), ('lamp-service-lid-right', 'deck-trim-right'), ('cabin-carpet', 'floor-mat'), ('floor-mat-front-left', 'floor-mat-hook'), ('cabin-carpet', 'carpet-clip'), ('cabin-carpet', 'floor-mat-hook'),
         ('deck-trim-left', 'luggage-cover-bracket-left'), ('deck-trim-right', 'luggage-cover-bracket-right'), ('cargo-hook', 'look-cargo-ring'), ('deck-side-board-left', 'deck-trim-left'), ('deck-side-board-right', 'deck-trim-right'), ('luggage-cover', 'luggage-cover'), ('luggage-cover-bar', 'luggage-cover-bracket')]


def wall(y, z, deep):
    return float(shape.ring(shape.at(z, y)[None], -deep)[0][0][0])


def flat(geo, mat, outline, top, thick, bevel=1.5):
    """A board: its outline as (left, front), its upper face at `top`."""
    slab(geo, mat, outline, thick, frame(C(0, top - thick / 2, 0), C(1, 0, 0), C(0, 0, 1)), bevel=bevel)


# What stands through the carpet: the hybrid battery, and the grille of its fan below the right front seat, as (x0, x1, z0, z1).
THROUGH = [(-113, 113, -315, 660), (-142, -113, -315, -150), (-535, -395, -168, -62)]


# Openings for the front seats' feet, below their hoods: their middles from the car's middle, and from where to where.
FEET, FEET_Z = (170, 580), ((372, 462), (-282, -198))
# Where the carpet lies over something: a line in (left, front), how far it bulges to each side of it, and how high. By what lies there in our model.
BULGES = [([(-135, 930), (-85, 820), (-22, 665), (-22, 540)], 46, 36)]
# Under the second row the carpet lies almost as high as the rails, which run in slots of it, as in Toyota UK's photo from the side: their middles, from the car's middle.
RAILS = (82, 347, 547)
DECK = size(479, 'measured', 'carpet under the second row: a few mm below the cushions, so that the rails stand out by 18 mm. By the photo from the side, +- 10')
# Where it steps up to there, in front of the sheet's own step.
STEP = -364


def bulge(x, z):
    out = 0.0
    for line, wide, high in BULGES:
        for (x0, z0), (x1, z1) in zip(line, line[1:]):
            t = min(1, max(0, ((x - x0) * (x1 - x0) + (z - z0) * (z1 - z0)) / max(1e-9, (x1 - x0) ** 2 + (z1 - z0) ** 2)))
            far = math.hypot(x - x0 - t * (x1 - x0), z - z0 - t * (z1 - z0)) / wide
            # Flat above what it covers, then down in a soft curve.
            t = min(1, max(0, (1.7 - far) / 1.1))
            out = max(out, high * t * t * (3 - 2 * t))
    return out


# In front of the seats the carpet lies lower than under them, where a cross member carries the rails.
FOOT = size(312, 'measured', 'front footwell’s carpet: Toyota’s inside height of 1,220 mm below the lining, +- 15. The accelerator needs it, too, and the sheet below is at 256')


def bare_ground(x, z):
    """How high the carpet lies: footwells between the tunnel and the sills, a slope for the feet in front, and a step before the second row."""
    a = abs(x)
    base = LOW - 2.5 - (LOW - 2.5 - FOOT) * ease((z - 432) / 40) if z > STEP + 24 else DECK - (DECK - LOW) * ease((z - STEP) / 22) - (DECK - HIGH + 1) * ease((-1040 - z) / 40)
    middle = float(np.interp(z, [STEP, STEP + 22, 514, 532, 550, 580, 800, 1000], [DECK, LOW - 2.5, LOW - 2.5, 385, 413, 418, 425, 482]))
    if z < STEP:
        middle = -1e9
    # Up the toe board, softly.
    toe = 0.0 if z < 780 else 166 * ((min(z, 1000) - 780) / 220) ** 1.95 + max(0, z - 1000) * 1.5
    y = base + toe
    if middle > y:
        y += (middle - y) * (1 - ease((a - 212 + 30 * ease((z - 800) / 60)) / 26))
    # The scuff plates hold its edge down at the sills.
    y -= (11 if z > STEP else 0) * ease((a - 636) / 40)
    # At the kick panels it climbs up the car's side, and behind the front seats' feet and before the second row it's pressed down into wells.
    y += 74 * ease((a - 648) / 34) * ease((z - 700) / 90)
    y -= 7 * ease((a - 300) / 24) * ease((610 - a) / 24) * ease((z + 352) / 16) * ease((-292 - z) / 14)
    # Under the second row it's stamped into fields, which keep the sheet from drumming.
    if z < STEP - 20:
        y -= 3 * max(ease((a - c + w) / 7) * ease((c + w - a) / 7) for c, w in ((0, 48), (212, 96), (447, 60))) * ease((z + 960) / 10) * ease((STEP - 40 - z) / 10) * (z > -690 or x > 0)
    # Over the battery's fan and its duct, below the right front seat.
    y += 8 * ease((x + 620) / 30) * ease((-330 - x) / 30) * ease((z + 260) / 25) * ease((60 - z) / 25)
    # The accelerator's foot hangs lowest there.
    y -= 20 * math.exp(-(((x - 210) / 44) ** 4) - ((z - 912) / 50) ** 2) + 26 * math.exp(-(((x - 222) / 44) ** 4)) * ease((z - 930) / 60)
    # Molded carpet over pads is never quite flat.
    return y + 0.5 * math.sin(x / 61 + 1.3 * math.sin(z / 97)) * math.sin(z / 73) * (z > -370)


def ground(x, z):
    return bare_ground(x, z) + bulge(x, z)


# Tufts on a molded back with felt under it. Shops that sell molded carpets give 2 to 2.5 kg a square meter, and 12 to 20 mm.
THICK = size(14, 'guessed', 'carpet with its felt')



def thick(x, z):
    """Without its felt over the seats' bolts and over the ducts along the tunnel."""
    bare = (-560 < x < -370 and z < -600) or -346 < z < -225 or 405 < z < 475 or (abs(x) < 345 and (z > 400 or -110 < z < 20)) or (x < -110 and -240 < z < -55)
    return 5.5 if bare else THICK


def carpet():
    geo = Geo()
    xs = sorted({*np.arange(-690, 691, 11.5).round(1).tolist(), 690.0, *(h * v for h in (1, -1) for v in (212, 222, 228, 234, 240, 246, 256, 652, 676)), *(v for one in THROUGH for v in one[:2]), *(h * f + d for h in (1, -1) for f in FEET for d in (-28, 28)), 330, 545, -385, -640, *(h * r + d for h in (1, -1) for r in RAILS for d in (-25, 25))})
    zs = sorted({*np.arange(-1160, 1080, 13).tolist(), 1080, *np.arange(432, 474, 8).tolist(), *np.arange(STEP - 4, STEP + 30, 4).tolist(), *np.arange(-1084, -1036, 8).tolist(), *np.arange(412, 480, 8).tolist(), *(v for one in THROUGH for v in one[2:]), *(v for one in FEET_Z for v in one)})
    index, verts, faces = {}, [], []

    def spot(i, k, low):
        key = (i, k, low)
        if key not in index:
            index[key] = len(verts)
            verts.append(C(xs[i], ground(xs[i], zs[k]) - thick(xs[i], zs[k]) * low, zs[k]))
        return index[key]

    # Slots: for the feet of the front seats, the rails behind, and where the cable to the 12 V battery comes out.
    def there(i, k):
        if not (0 <= i < len(xs) - 1 and 0 <= k < len(zs) - 1):
            return False
        x, z = (xs[i] + xs[i + 1]) / 2, (zs[k] + zs[k + 1]) / 2
        # Up the front wall it goes only where neither pedals nor the heater are in the way.
        if z > 1000 and not (330 < x < 545 or -640 < x < -385 and z < 1052):
            return False
        if z > 945 and abs(x) < 160:
            return False
        return not any(x0 < x < x1 and z0 < z < z1 for x0, x1, z0, z1 in THROUGH) and not any(abs(abs(x) - f) < 28 and z0 < z < z1 for f in FEET for z0, z1 in FEET_Z) and not (abs(x) > 555 and z < -1010) and not (-540 < x < -440 and z < -905) and not (abs(x) > 652 and z < STEP + 10) and not (z < STEP + 24 and any(abs(abs(x) - r) < 25 for r in RAILS))

    for i in range(len(xs) - 1):
        for k in range(len(zs) - 1):
            if not there(i, k):
                continue
            a, b, c, d = (i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1)
            faces.append([spot(*p, 0) for p in (a, d, c, b)])
            faces.append([spot(*p, 1) for p in (a, b, c, d)])
            for p, q, near in ((a, b, (i, k - 1)), (b, c, (i + 1, k)), (c, d, (i, k + 1)), (d, a, (i - 1, k))):
                if not there(*near):
                    faces.append([spot(*p, 0), spot(*q, 0), spot(*q, 1), spot(*p, 1)])
    n = (verts[faces[0][1]] - verts[faces[0][0]]).cross(verts[faces[0][2]] - verts[faces[0][0]])
    if n.z < 0:
        faces = [f[::-1] for f in faces]
    geo.add(verts, faces, CARPET, sharp=50)
    # The rest for the left foot: a ribbed pad on the slope beside the sill.
    pad = lambda x, z, up: C(x, ground(x, z) + up, z)
    for x0, x1, up, mat in ((566, 648, 20, 'rubber'), *((x, x + 5, 23, 'rubber') for x in range(574, 640, 12))):
        inset = 0 if up == 20 else 10
        zs_ = np.linspace(862 + inset, 984 - inset, 12)
        loft(geo, mat, [[pad(x0, z, 0), pad(x0 + 1.5, z, up - 1.5), pad(x0 + 3, z, up), pad(x1 - 3, z, up), pad(x1 - 1.5, z, up - 1.5), pad(x1, z, 0)][::1 if inset == 0 else 1] for z in zs_])
    more.has(geo, 'ribs')
    node('cabin-carpet', 'load-floor', C(0, LOW, 0), geo)
    pads()
    # The lid over the number stamped into the floor.
    geo = Geo()
    m = more.facing(C(-500, ground(-500, 330) + 0.5, 330), C(0, 1, 0), C(1, 0, 0))
    more.body(geo, 'plastic-black', m, rect(-62, 62, -17, 17, 5, 4), -2, 2.5, 1.4)
    node('floor-number-lid', 'load-floor', C(-500, LOW, 330), more.has(geo, 'molding', 'clips', 'ribs'))
    for k, (x, z) in enumerate(((646, 640), (-646, 640), (646, -340), (-646, -340)), 1):
        geo = Geo()
        lathe(geo, 'plastic-black', [(11, 0), (10.6, 1.4), (7, 2.6), (0.1, 2.8)], more.facing(C(x, ground(x, z) + 0.2, z), C(0, 1, 0)), 24)
        lathe(geo, 'plastic-black', [(3, -9), (4.4, -6), (3.2, -3), (3.2, 0)], more.facing(C(x, ground(x, z), z), C(0, 1, 0)), 12)
        node(f'carpet-clip-{k}', 'load-floor', C(x, LOW, z), more.has(geo, 'clips'))


def under(x, z):
    """The carpet's underside."""
    return ground(x, z) - thick(x, z)


def sheet_below(x, z):
    """The body's floor: flat in the footwells, up the toe board, and higher below the second row (assemblies/body-shell)."""
    if z < STEP:
        return 442.0
    return 257.0 + max(0, z - 902) * 0.37 + (3.6 if abs(abs(x) - 460) < 200 else 0)


def pad(name, outline, low, high, steps=(), holes=(), mat='foam', step=9.0):
    """
    A pad of felt or foam: all of `outline` (left, front) between two heights over the floor. `steps`: (x0, x1, z0, z1, mm lower on top), for what
    lies on it.
    """
    from kit import depth_in
    loop = fillet([Vector(p) for p in outline], 14, 4)
    x0, x1, z0, z1 = min(p.x for p in loop), max(p.x for p in loop), min(p.y for p in loop), max(p.y for p in loop)
    xs, zs = np.linspace(x0, x1, max(4, round((x1 - x0) / step))), np.linspace(z0, z1, max(4, round((z1 - z0) / step)))
    inside_ = lambda x, z: depth_in(loop, x, z) > -step * 0.45 and not any(a < x < b and c < z < d for a, b, c, d in holes)

    def top(x, z):
        y = high(x, z)
        for a, b, c, d, down in steps:
            y -= down * ease((x - a) / 6) * ease((b - x) / 6) * ease((z - c) / 6) * ease((d - z) / 6)
        # Its edge is pressed thin.
        return max(low(x, z) + 3, y - 5 * (1 - ease((depth_in(loop, x, z) + 2) / 12)))

    grid = np.array([[tuple(C(x, top(x, z), z)) for x in xs] for z in zs])
    floor = np.array([[tuple(C(x, low(x, z), z)) for x in xs] for z in zs])
    skip = np.array([[not inside_(x, z) for x in xs] for z in zs])
    geo = shell(Geo(), mat, grid, 5, skip, around=False, sharp=50, low=floor)
    more.has(geo, 'molding')
    node(name, 'load-floor', C((x0 + x1) / 2, float(np.mean([low(x0, z0), high(x0, z0)])), (z0 + z1) / 2), geo)


def pads():
    """
    Eight pads below the carpet, by the drawing. They make the floor level over ducts, wires, and beads, and swallow noise: each fills what's left
    between sheet and carpet where it lies.
    """
    low, high = lambda x, z: sheet_below(x, z) + 1.5, lambda x, z: under(x, z) - 1.5
    for name, hand in (('left', 1), ('right', -1)):
        flip = lambda pts, hand=hand: [(x * hand, z) for x, z in pts][:: hand]
        cut = lambda *all_, hand=hand: [(min(a * hand, b * hand), max(a * hand, b * hand), c, d, *rest) for a, b, c, d, *rest in all_]
        # In front: a plate with two sunken fields, and an arm up beside the tunnel.
        pad(f'floor-pad-front-{name}', flip([(348, 478), (632, 478), (636, 640), (620, 800), (470, 800), (352, 790)]), lambda x, z: 276.0 + max(0, z - 902) * 0.37, high, cut((380, 500, 520, 640, 7), (520, 610, 560, 760, 5)))
        # Behind the front seats: a plate with a bar across it, and two tongues between the seat's feet.
        pad(f'floor-pad-rear-{name}', flip([(372, -348), (610, -348), (610, -292), (566, -290), (566, -236), (516, -236), (516, -288), (440, -288), (440, -236), (376, -236)]) if hand > 0 else flip([(396, -348), (610, -348), (610, -292), (546, -290), (546, -262), (500, -262), (500, -288), (440, -288), (396, -288)]),
            lambda x, z: 266.0, high, cut((400, 590, -330, -300, 6)))
    # Below the seat in the middle, on the raised floor.
    pad('floor-pad-center', [(-62, -516), (62, -516), (62, -396), (-62, -396)], low, high, [(-30, 80, -490, -440, 6)])
    # Three thick ones carry the carpet where the floor slopes up to the front wall. The driver's side has two, with a gap for the pedals' cables.
    pad('front-wall-pad-driver', [(352, 872), (488, 872), (488, 1062), (352, 1062)], low, high, [(372, 450, 900, 1010, 12)])
    pad('front-wall-pad-rest', [(574, 850), (644, 850), (644, 950), (574, 950)], low, high, [(588, 630, 870, 930, 8)])
    pad('front-wall-pad-passenger', [(-606, 866), (-352, 866), (-352, 1030), (-536, 1030), (-606, 950)], low, high, [(-580, -490, 890, 980, 10), (-460, -372, 910, 1000, 10)])
    # A felt mantle over the hybrid battery's nose, below the console: it keeps the fan's and the relays' noise in.
    line = [(328, 702), (352, 697), (368, 686), (382, 668), (404, 628), (424, 598), (442, 577), (560, 574), (586, 568), (596, 540)]
    rows = []
    for z, y in line:
        rows.append([tuple(C(a, y - d, z)) for a, d in ((-92, 7), (-88, 1.5), (-80, 0), (-40, 1), (0, 0), (40, 1), (80, 0), (88, 1.5), (92, 7))])
    geo = shell(Geo(), 'foam', np.array(rows), 3, around=False, sharp=60)
    node('console-silencer', 'load-floor', C(0, 574, 460), more.has(geo, 'molding'))


def mats():
    """Black rubber mats with a rim and ribs, as this car has. The driver's hangs on two hooks, so that it can't slide below the pedals."""
    for name, outline in (('front', [(262, 470), (600, 470), (630, 580), (628, 780), (560, 838), (318, 838), (262, 780)]),):
        geo = Geo()
        loop = fillet(outline, 26, 5)
        lift = lambda x, z, up: C(x, ground(x, z) + up, z)
        xs, zs = np.arange(262, 632, 8.0), np.arange(470, 873, 8.0)
        from kit import depth_in
        verts, index, faces = [], {}, []
        deep = {(i, k): depth_in(loop, x, z) for i, x in enumerate(xs) for k, z in enumerate(zs)}

        def spot(i, k):
            if (i, k) not in index:
                d = deep[i, k]
                # The rim stands up, and within it a grid of ribs.
                rib = 2.2 if (i % 5 == 0 or k % 5 == 0) else 0
                up = 9 if d < 10 else 9 - 6 * ease((d - 10) / 9) if d < 19 else 3 + rib
                index[i, k] = len(verts)
                verts.append(lift(xs[i], zs[k], up))
            return index[i, k]

        inside_ = lambda i, k: all(deep.get(p, -1) > -1 for p in ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1)))
        for i in range(len(xs) - 1):
            for k in range(len(zs) - 1):
                if inside_(i, k):
                    faces.append([spot(i, k), spot(i, k + 1), spot(i + 1, k + 1), spot(i + 1, k)])
        n = (verts[faces[0][1]] - verts[faces[0][0]]).cross(verts[faces[0][2]] - verts[faces[0][0]])
        geo.add(verts, faces if n.z > 0 else [f[::-1] for f in faces], 'rubber', sharp=35)
        ring = [Vector((p.x, p.y)) for p in shrink(loop, 3)]
        tube(geo, 'rubber', [lift(p.x, p.y, 4.4) for p in ring + ring[:1]], 4.2, step=14, n=8)
        more.has(geo, 'ribs')
        node(f'floor-mat-{name}-left', 'load-floor', C(440, LOW, float(zs.mean())), geo)
        mirrored(f'mirror-floor-mat-{name}', bpy.data.objects[f'floor-mat-{name}-left'], ('left', 'right'), 'load-floor')
    for k, x in enumerate((330, 540), 1):
        geo = Geo()
        m = more.facing(C(x, ground(x, 494) + 5, 494), C(0, 1, 0), C(1, 0, 0))
        lathe(geo, 'plastic-black', [(16, -4), (16, 1), (13, 3), (0.1, 3)], m, 28)
        more.body(geo, 'plastic-black', m, rect(-4, 4, -13, 13, 3, 4), 2, 7, 1.5)
        node(f'floor-mat-hook-{k}', 'load-floor', C(x, LOW, 494), more.has(geo, 'clips'))


def boards():
    geo = Geo()
    flat(geo, CARPET, rect(-478, 478, TAIL + 12, FRONT, 10), TOP, 16, 3)
    # The hollow for a finger at its rear edge, and the plastic strip that it hinges on.
    flat(geo, 'plastic-black', rect(-48, 48, TAIL + 20, TAIL + 46, 10), TOP + 0.6, 1.4, 0.5)
    for x in (-300, 0, 300):
        more.clip(geo, 'plastic-black', more.facing(C(x, TOP - 16, FRONT - 10), C(0, -1, 0)))
    tube(geo, 'rubber', [C(0, TOP + 0.1, TAIL + 50), C(0, TOP + 0.1, FRONT - 3)], 0.9, step=60, n=6)
    more.has(geo, 'molding', 'ribs')
    moving('deck-board', 'load-floor', (0, TOP - 14, FRONT - 4), geo)
    # Both reach to the wall behind the arch. The 12 V battery stands under the right one.
    ends = [(774, -1878), (744, -1862), (556, -1802)]
    for hand, side in ((1, 'left'), (-1, 'right')):
        geo, one = Geo(), Geo()
        flat(one, CARPET, fillet([(482, FRONT - 26), (482, TAIL + 12), (546, TAIL + 12), (552, -2076), (690, -2066), (774, -2044), *ends], [6, 6, 10, 10, 16, 16, 16, 16, 30]), TOP, 14, 3)
        geo.put(one, Matrix.Scale(hand, 4, C(1, 0, 0)))
        more.has(geo, 'molding', 'shape', 'ribs')
        node(f'deck-side-board-{side}', 'load-floor', C(hand * 600, TOP, -1950), geo)


def tub(geo, mat, x0, x1, z0, z1, low, high, lean=18, wall_=3, rim=14, hole=None):
    """An open box with walls that lean out, and a rim."""
    ring_ = lambda d, y, r: [C(p.x, y, p.y) for p in rect(x0 - d, x1 + d, z0 - d, z1 + d, r, 5)]
    rows = [ring_(rim, high - 2, 34), ring_(rim, high, 34), ring_(0, high, 26), ring_(-lean, low + wall_, 22), ring_(-lean, low, 22), ring_(-wall_, high - 4, 26)]
    # Its floor closes the inside, and its underside the outside.
    n = len(rows[0])
    verts = [v for row in rows for v in row]
    order = [0, 1, 2, 3]
    faces = [(a * n + k, a * n + (k + 1) % n, b * n + (k + 1) % n, b * n + k) for a, b in zip(order, order[1:]) for k in range(n)]
    if hole:
        inner_ = [C(p.x, low + wall_, p.y) for p in rect(*hole, 22, 5)]
        faces += [(3 * n + k, 3 * n + (k + 1) % n, len(verts) + (k + 1) % n, len(verts) + k) for k in range(n)]
        verts += inner_
    else:
        faces += [tuple(3 * n + k for k in range(n))]
    geo.add(verts, faces, mat, sharp=40)


# Where the center box goes deep. Behind it, in the rest of the body's hollow, lies the holder with the tools: that's why the holder is a half moon.
DEEP = (-1945, FRONT - 52)


def trays():
    geo = Geo()
    # 345 deep from the load floor's upper face. Wide on top, narrow where it goes deep.
    size(345, 'published', 'tray under the load floor')
    tub(geo, PLASTIC, -440, 440, TAIL + 42, FRONT - 22, 454, TOP - 95, hole=(-262, 262, *DEEP))
    tub(geo, PLASTIC, -262, 262, *DEEP, TOP - G['tray'], 457, 8, rim=0)
    # Ribs that stiffen its walls, and letters where the mold says what it's made of.
    for k in range(-4, 5):
        for z, way in ((TAIL + 46, 1), (FRONT - 26, -1)):
            tube(geo, PLASTIC, [C(k * 90, TOP - 100, z), C(k * 90, 470, z + way * 15)], 2.2, step=60, n=6)
    for k in (-1, 0, 1):
        tube(geo, PLASTIC, [C(k * 130, 452, DEEP[0] + 4), C(k * 130, TOP - G['tray'] + 10, DEEP[0] + 11)], 2.2, step=60, n=6)
    more.raised(geo, PLASTIC, more.facing(C(150, TOP - G['tray'] + 3, -1880), C(0, 1, 0), C(1, 0, 0)), '>PP<', 12, 0.6)
    more.has(geo, 'molding', 'shape')
    node('deck-tray', 'load-floor', C(0, TOP - 95, -1940), geo)
    geo = Geo()
    tub(geo, PLASTIC, -566, -470, -2042, -1978, 600, TOP - 24, 12)
    more.has(geo, 'molding', 'shape', 'ribs')
    node('deck-side-box', 'load-floor', C(-518, 690, -2010), geo)


def tools():
    """The holder of foam in the body's hollow, with what the manual (p494 to 496) shows in it. Its shapes and places are by eye, off those drawings."""
    y = 345
    rear = lambda x: -2124 + 74 * (x / 268) ** 2
    outline = [Vector((x, rear(x))) for x in np.linspace(-268, 268, 25)] + [Vector((268, -1956)), Vector((-268, -1956))]
    geo = Geo()
    lay_ = frame(C(0, y, 0), C(1, 0, 0), C(0, 0, 1))
    up = lay_.to_3x3() @ Vector((0, 0, 1))
    side = 1 if up.z > 0 else -1
    m = more.facing(C(0, y, 0), C(0, 1, 0), C(1, 0, 0))
    flip = 1 if (m.to_3x3() @ Vector((0, 1, 0))).dot(C(0, 0, 1)) > 0 else -1
    put = lambda pts: [Vector((p[0], p[1] * flip)) for p in (pts if flip > 0 else pts[::-1])]
    more.body(geo, 'foam', m, put(outline), 0, 14, 4, steps=3)
    # Walls between the hollows.
    for x0, x1, z0, z1, high in ((-268, -222, -2058, -1984, 62), (-20, 40, -2106, -1984, 58), (224, 262, -2050, -1984, 60), (-206, -150, -2042, -2034, 46), (-90, -40, -2042, -2034, 46), (80, 200, -1984, -1977, 40), (-160, -60, -1980, -1975, 40)):
        more.body(geo, 'foam', m, put(rect(x0, x1, z0, z1, min(6, (z1 - z0) / 2.5, (x1 - x0) / 2.5), 3)), 10, high, 3, steps=3)
    node('tool-holder', 'load-floor', C(0, y, -2040), more.has(geo, 'molding', 'ribs', 'shape'))
    # The scissor jack, folded: a foot, a saddle, four arms, and the screw with its eye.
    geo = Geo()
    a, z, low = -100, -2009, y + 15
    more.body(geo, 'steel-zinc-plated', m, put(rect(a - 48, a + 48, z - 24, z + 24, 6, 3)), 15, 19, 1)
    more.body(geo, 'steel-zinc-plated', m, put(rect(a - 24, a + 24, z - 20, z + 20, 5, 3)), 78, 84, 1.5)
    for hand in (-1, 1):
        for y0, y1 in ((low + 10, low + 34), (low + 58, low + 34)):
            p, q = C(a + hand * 14, y0, z), C(a + hand * 118, y1, z)
            along = (q - p).normalized()
            for off in (-15, 15):
                slab(geo, 'steel-zinc-plated', rect(-8, (q - p).length + 8, -10, 10, 8, 4), 2.2, frame(p + C(0, 0, off), along, C(0, 0, 1).cross(along)), holes=[circle(0, 0, 4, 14), circle((q - p).length, 0, 4, 14)])
        lathe(geo, 'steel-bare', [(7, -19), (7, 19), (0.1, 19)], more.facing(C(a + hand * 118, low + 34, z), C(0, 0, 1)), 18)
        for y0 in (low + 10, low + 58):
            lathe(geo, 'steel-bare', [(5, -18), (5, 18), (0.1, 18)], more.facing(C(a + hand * 14, y0, z), C(0, 0, 1)), 14)
    tube(geo, 'steel-bare', [C(a - 122, low + 34, z), C(a + 130, low + 34, z)], 5, step=200, n=14, ridge=0)
    slab(geo, 'steel-bare', fillet([(-9, -9), (9, -9), (9, 9), (-9, 9)], 7, 4), 5, frame(C(a + 136, low + 34, z), C(1, 0, 0), C(0, 1, 0)), holes=[circle(0, 0, 5, 16)])
    node('jack', 'load-floor', C(a, low, z), more.has(geo, 'machined'))
    # Its handle with the hook, and the wrench for the wheel nuts beside it, along the straight edge.
    geo = Geo()
    tube(geo, 'steel-zinc-plated', [C(-250, y + 22, -1966), C(120, y + 22, -1966), C(150, y + 22, -1966), C(164, y + 34, -1966), C(150, y + 42, -1966)], 4.5, step=10, n=12)
    node('jack-handle', 'load-floor', C(-50, y + 22, -1966), geo)
    geo = Geo()
    tube(geo, 'steel-zinc-plated', [C(-236, y + 48, -1966), C(-120, y + 48, -1966), C(-20, y + 48, -1966)], 7, step=8, n=14)
    lathe(geo, 'steel-zinc-plated', [(9, -2), (14, 6), (14, 30), (11, 30), (11, 12), (0.1, 12)], more.facing(C(-26, y + 48, -1966), C(1, 0, 0)), 6)
    node('wheel-nut-wrench', 'load-floor', C(-120, y + 48, -1966), geo)
    # The eyelet: a ring on a thread.
    geo = Geo()
    ring = [C(243 + 17 * math.cos(t), y + 78, -2012 + 17 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)]
    loft(geo, 'steel-zinc-plated', [[p + (p - C(243, y + 78, -2012)).normalized() * 5 * math.cos(q) + C(0, 1, 0) * 5 * math.sin(q) for q in np.linspace(0, 2 * math.pi, 10, endpoint=False)] for p in ring])
    lathe(geo, 'steel-zinc-plated', [(6, 0), (6, 8), (8, 9), (8, 14), (6.4, 15), *[(6.4 if k % 2 else 7.6, 16 + 1.4 * k) for k in range(26)], (0.1, 53)], more.facing(C(243, y + 78, -2030), C(0, 0, -1)), 16)
    node('towing-eyelet', 'load-floor', C(243, y + 78, -2012), geo)
    # The compressor in its flat case, with its cable and gauge under a lid.
    geo = Geo()
    c, d = 130, -2042
    more.body(geo, 'plastic-black', m, put(rect(c - 82, c + 82, d - 56, d + 56, 14, 5)), 15, 70, 8, steps=5)
    slab(geo, 'plastic-black-grained', rect(c - 70, c + 20, d - 44, d + 44, 8, 4), 1.4, frame(C(0, y + 70.6, 0), C(1, 0, 0), C(0, 0, 1)), bevel=0.5)
    lathe(geo, 'plastic-gray', [(17, 69), (17, 72), (14, 73.5), (0.1, 73.5)], more.facing(C(c + 50, y, d + 22), C(0, 1, 0)), 28)
    more.label(geo, more.facing(C(c - 25, y + 71.6, d), C(0, 1, 0), C(1, 0, 0)), 'unread-tag', 60)
    more.has(geo, 'plug', 'bosses')
    node('tire-repair-compressor', 'load-floor', C(c, y + 40, d), geo)
    # The bottle of sealant with its hose.
    geo = Geo()
    n, b = y + 45, -2074
    rows = [[C(x, n + r * 0.92 * math.sin(t), b + r * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)] for x, r in ((-214, 8), (-211, 20), (-200, 28), (-190, 29.5), (-90, 29.5), (-78, 27), (-70, 19), (-66, 17))]
    loft(geo, 'plastic-white', rows)
    lathe(geo, 'plastic-black', [(21, 0), (21, 20), (18, 23), (0.1, 23)], more.facing(C(-66, n, b), C(1, 0, 0)), 28)
    tube(geo, 'rubber', [C(-52, n + 18, b), C(-80, n + 33, b + 4), C(-150, n + 33, b + 6), C(-205, n + 27, b - 2)], 4, step=9, n=10)
    more.label(geo, more.facing(C(-140, n, b + 29.7), C(0, 0, 1), C(-1, 0, 0)), 'unread-warning', 70)
    node('tire-sealant', 'load-floor', C(-140, n, b), geo)


def inner(z):
    """How far from the middle the side trim is at the load floor's height."""
    # The arch's box ends in a wall that faces the tailgate, and behind it the room is wide, on both sides, as in two photos through the tailgate.
    line = [(TAIL, 554), (-2078, 562), (-2066, 700), (-2042, WIDEST + 3), (-1868, WIDEST + 3), (-1850, 760), (-1792, 548), (-1770, ARCH + 1), (-1310, ARCH + 1), (-1292, 560), (-1282, 632)]
    # Round where the wall turns around the arch.
    soft = 26 * ease((z + 1960) / 60) * ease((-1335 - z) / 30)
    x = np.mean([np.interp(z + d, *zip(*line)) for d in np.linspace(-soft, soft, 15)])
    return min(float(x), wall(TOP, z, 26))


def leaned(y, z):
    """The front end of the arch's box leans back at the top, so that the second row's backs can recline beside it."""
    return z - 52 * ease((y - 735) / 130) * ease((z + 1500) / 190)


CUP = (ARCH + 88, -1392)  # the hole for a cup in the shelf over the wheel arch


def side_wall(geo, left):
    """The molded wall over the wheel arch, drawn on the car's left. `left`: with room for the fuel filler and its lid's cable."""
    zs = sorted({round(float(z), 1) for z in [*sorted({*np.linspace(TAIL, -1755, 56).tolist(), -2093, -2091, -2078, -2066, -2042, -1990, -1955}), *np.linspace(-1740, -1310, 40), *np.linspace(-1880, -1756, 26), -1301, -1294, -1289, -1285, -1282]})
    rows, most = [], []
    for z in zs:
        x, out = inner(z), wall(1000, z, 62) - 15 * left * (z > -1780)  # the fuel lid's cable passes behind the left one
        low = HIGH + 24 if z > -1770 else TOP - 18
        # On the left its foot makes room for the filler pipe's cover.
        low += 125 * ease((z + 1710) / 30) * ease((-1530 - z) / 30) * left
        shelf = 915 if z > -1880 else 915 + (-1880 - z) * 0.1
        # At the tailgate's seal it's sharper.
        k = ease((z + 2060) / 60)
        edge = min(x + 30 + 4 * k, out - 12)
        # Its foot leans in, the edge over the arch is round, and the shelf falls a bit to the wall.
        line = fillet([(x - 0.5, low), (x + 0.5, TOP + 10), (x + 9 + 3 * k, shelf - 40 - 20 * k), (min(x + 26 + 6 * k, edge), shelf), (max(edge + 4, out - 14), shelf + 7), (out, shelf + 30), (wall(1090, z, (62 + 3 * ease((z + 1420) / 40)) if z > -1950 else 67), 1090)], [0, 30, 40 + 30 * k, 16 + 12 * k, 12, 24, 0], 7)
        run = np.concatenate([[0], np.cumsum([(b - a).length for a, b in zip(line, line[1:])])])
        at = np.linspace(0, run[-1], 46)
        xs, ys = np.interp(at, run, [p.x for p in line]), np.interp(at, run, [p.y for p in line])
        if z < -1780:
            # Inside of the body's skin, which it came through behind the wheel, and before the panel behind the tail lamp. The published 1,580 mm of width are here.
            most.append([min(wall(y, z, 6.6 if z > -2040 else 4.1), tail_room(y, z) - 1.6) for y in ys])
        else:
            most.append([1e4] * len(ys))
        rows.append(list(zip(xs, ys)))
    # As far out as body and lamp allow, but in one smooth line: the panel can't follow each step behind it.
    most, reach = np.array(most), 2
    near = lambda k, i: most[max(0, k - reach) : k + reach + 1, max(0, i - reach) : i + reach + 1]
    least = np.array([[near(k, i).min() for i in range(most.shape[1])] for k in range(len(zs))])
    soft = lambda k, i: float(least[max(0, k - reach) : k + reach + 1, max(0, i - reach) : i + reach + 1].mean())
    rows = [[(lambda s: (min(x, soft(k, i)) * s + min(x, most[k, i] + 1.6) * (1 - s), y))(ease((zs[k] + 2066) / 26)) for i, (x, y) in enumerate(row)] if zs[k] < -1780 else row for k, row in enumerate(rows)]
    # From the lamp's panel on it only comes closer to the opening, and ends where the tailgate's seal begins.
    for k in range(max(k for k, z in enumerate(zs) if z < -2050), -1, -1):
        rows[k] = [(min(a[0], b[0]), a[1]) for a, b in zip(rows[k], rows[k + 1])]
    verts = [C(x, y, leaned(y, z)) for z, row in zip(zs, rows) for x, y in row]
    n = len(rows[0])
    middle = lambda k, i: (leaned(rows[k][i][1], (zs[k] + zs[k + 1]) / 2), sum(rows[a][b][0] for a in (k, k + 1) for b in (i, i + 1)) / 4, rows[k][i][1])
    hole = lambda k, i: (lambda z, x, y: y > 880 and y < 960 and math.hypot(x - CUP[0], z - CUP[1]) < 47)(*middle(k, i))
    # And the one for the boot's lamp, on the left.
    lamp = lambda k, i: (lambda z, x, y: left and abs(z + 1745) < 38 and abs(y - 1040) < 13)(*middle(k, i))
    grid = np.array([tuple(v) for v in verts]).reshape(len(zs), n, 3)
    ways = grid_normals(grid, around=False)
    # Its back is away from the cabin: outward, and below the shelf.
    ways *= np.where((-ways[:, :, 1] + 0.6 * -ways[:, :, 2]) > 0, 1, -1)[:, :, None]
    # Thinner at the tailgate's seal, and where pipes pass close behind it.
    thin = np.array([[0.3 if z < -2030 else 0.4 if p[1] < -695 else 1.0 if p[2] < TOP - 20 or p[2] > 930 else 2.0 for p in row] for z, row in zip(zs, grid)])[:, :, None]
    gone = np.zeros((len(zs), n), bool)
    gone |= np.array([[z < -2092 and p[2] > TOP + 40 for p in row] for z, row in zip(zs, grid)])
    open_ = {(k, i) for k in range(len(zs) - 1) for i in range(n - 1) if hole(k, i) or lamp(k, i)}
    for k, i in open_:
        # A quad is left out when all its corners are marked, so mark only what lies wholly inside.
        gone[k, i] = all(q in open_ for q in ((k - 1, i - 1), (k - 1, i), (k, i - 1)))
    gone |= np.array([[880 < p[2] < 960 and math.hypot(-p[1] - CUP[0], -p[0] - CUP[1]) < 53 for p in row] for row in grid])
    shell(geo, PLASTIC, grid, 2.2, gone, around=False, sharp=70, low=grid + ways * thin)
    return zs, rows


def trims():
    geo = Geo()
    zs, rows = side_wall(geo, True)
    # Lines where its pieces meet: a panel that hides the belt's lower end, by Toyota UK's photos.
    face = lambda z, y, lift=0.4: C(float(np.interp(y, [p[1] for p in rows[int(np.argmin(np.abs(np.array(zs) - z)))][:26]], [p[0] for p in rows[int(np.argmin(np.abs(np.array(zs) - z)))][:26]])) - lift, y, leaned(y, z))
    # The deep pocket below the left side board, molded onto it.
    tub(geo, PLASTIC, 590, 740, -2020, -1860, 600, TOP - 20, 8, 2.2, 8)
    for z in (-1360, -1500, -1650):
        more.clip(geo, 'plastic-white', more.facing(C(inner(z) + 24, 850, z), C(1, 0, 0)))
    more.has(geo, 'molding', 'ribs')
    node('deck-trim-left', 'load-floor', C(ARCH, TOP, -1400), geo)
    geo, flat_ = Geo(), Geo()
    side_wall(flat_, False)
    geo.put(flat_, Matrix.Scale(-1, 4, C(1, 0, 0)))
    for z in (-1360, -1500, -1650):
        more.clip(geo, 'plastic-white', more.facing(C(-inner(z) - 24, 850, z), C(-1, 0, 0)))
    more.has(geo, 'molding', 'ribs')
    node('deck-trim-right', 'load-floor', C(-ARCH, TOP, -1400), geo)

    # The plate with the cup holder, set into the shelf.
    geo = Geo()
    x0, x1 = ARCH + 34, ARCH + 146
    m = frame(C(0, 921, 0), C(1, 0, 0), C(0, 0, 1))
    slab(geo, 'plastic-soft-black', fillet([(x0 + 4, -1346), (x1, -1346), (x1, -1520), (x0 + 24, -1580), (x0 + 4, -1560)], [18, 16, 20, 14, 22], 6), 7, m, holes=[[Vector((CUP[0] + 40 * math.cos(t), CUP[1] + 40 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]], bevel=2.6)
    revolve(geo, 'plastic-black', [(0, -62), (33, -62), (36, -58), (40.4, 0), (39, 0.5), (34.6, -56), (32, -59.5), (0, -59.5)], more.facing(C(CUP[0], 920, CUP[1]), C(0, 1, 0)), 40)
    for z in (-1360, -1540):
        more.clip(geo, 'plastic-black', more.facing(C(x0 + 16, 918, z), C(0, -1, 0)))
    node('deck-cup-holder-left', 'load-floor', C(CUP[0], 921, CUP[1]), more.has(geo, 'molding', 'ribs'))
    mirrored('mirror-deck-cup-holder', bpy.data.objects['deck-cup-holder-left'], ('left', 'right'), 'load-floor')

    # The right one has the lid of a 12 V outlet beside the cup.
    geo = Geo()
    m = more.facing(C(-(ARCH + 88), 925, -1478), C(0, 1, 0), C(1, 0, 0))
    lathe(geo, 'plastic-black', [(17, 0), (17, 2.4), (15.6, 4), (0.1, 4.4)], m, 32)
    more.raised(geo, 'label-white', m @ Matrix.Translation((0, 0, 4.3)), '12V', 5, 0.12)
    node('trunk-outlet-lid', 'load-floor', C(-(ARCH + 88), 925, -1478), more.has(geo, 'molding', 'clips'))
    # Round caps over the screws of the side walls.
    for k, (y, z) in enumerate(((770, -1640), (850, -1310)), 1):
        geo = Geo()
        lathe(geo, PLASTIC, [(11, -1), (11, 1), (9.6, 2), (0.1, 2.2)], more.facing(face(z, y, 0), C(-1, 0, 0)), 24)
        node(f'deck-trim-cap-left-{k}', 'load-floor', face(z, y, 0), more.has(geo, 'molding', 'clips', 'ribs'))
        mirrored(f'mirror-deck-trim-cap-{k}', bpy.data.objects[f'deck-trim-cap-left-{k}'], ('left', 'right'), 'load-floor')

    # A square lid in the wall over the arch: behind it are the belt's lower bolt and the wall's own.
    for name, (y, z, w, h) in {'deck-trim-lid': (782, -1560, 34, 40), 'deck-trim-front-cover': (1010, -1420, 9, 17)}.items():
        geo = Geo()
        at_ = face(z, y, 0) if y < 900 else C(wall(1000, z, 77) - 3, y, z)
        m = more.facing(at_, C(-1, 0, 0), C(0, 0, 1))
        more.body(geo, PLASTIC, m, rect(-w, w, -h, h, 6 if w > 20 else 3, 5), -0.8, 1.8, 0.8, steps=3)
        slab(geo, 'rubber', rect(-w * 0.3, w * 0.3, h - 6, h - 3, 1, 3), 0.4, m @ Matrix.Translation((0, 0, 1.8)))
        for a in (-0.6, 0.6):
            more.clip(geo, 'plastic-white', m @ Matrix.Translation((w * a, 0, -1)) @ Matrix.Rotation(math.pi, 4, 'X'), wide=5, long=7)
        node(f'{name}-left', 'load-floor', at_, more.has(geo, 'molding', 'clips', 'ribs'))
        mirrored(f'mirror-{name}', bpy.data.objects[f'{name}-left'], ('left', 'right'), 'load-floor')
    # The lid in the side wall that leads to the tail lamp's bulbs: broad, with a field of louvers and a finger hole.
    geo = Geo()
    # In the wall before the tail lamp, right in front of its two sockets.
    x, y = 678, 876
    z = next(z for z, row in zip(zs, rows) if z > -2085 and np.interp(y, [p[1] for p in row], [p[0] for p in row]) > x) + 1
    m = more.facing(C(x, y, z), C(0, 0, 1), C(1, 0, 0))
    more.body(geo, PLASTIC, m, rect(-37, 37, -40, 40, 9, 5), -1, 3, 1.6, steps=3)
    for k in range(9):
        more.rib(geo, PLASTIC, m, (-31, -30 + 6 * k), (6, -30 + 6 * k), 1.8, 2.6, z=3)
    more.rib(geo, PLASTIC, m, (12, -34), (12, 26), 1.4, 1.6, z=3)
    slab(geo, 'rubber', rect(-10, 10, 32, 37, 2, 4), 0.5, m @ Matrix.Translation((0, 0, 3.1)))
    node('lamp-service-lid-left', 'load-floor', C(x, y, z), more.has(geo, 'molding', 'clips'))
    mirrored('mirror-lamp-service-lid', bpy.data.objects['lamp-service-lid-left'], ('left', 'right'), 'load-floor')


def small():
    # The sill: ribs along it take the scratches, and a hollow in its middle lets the lock reach its striker.
    geo = Geo()
    base = [(TAIL + 8, TOP - 3), (TAIL + 2, TOP + 1), (TAIL - 6, TOP + 2)]
    for k in range(5):
        z = TAIL - 11 - 8 * k
        base += [(z, TOP + 2 - 0.5 * k), (z - 1.4, TOP + 3.6 - 0.5 * k), (z - 3.4, TOP + 3.6 - 0.5 * k), (z - 4.8, TOP + 2 - 0.5 * k)]
    base += [(TAIL - 54, TOP - 3), (TAIL - 60, TOP - 12), (TAIL - 63, TOP - 28), (TAIL - 64, TOP - 70)]
    dip = lambda x: 1 - ease((abs(x) - 44) / 34)
    loft(geo, PLASTIC, [[C(x, y - 13 * dip(x) * (TAIL - 58 < z < TAIL - 4), z) for z, y in base] + [C(x, y - 4 - 13 * dip(x) * (TAIL - 58 < z < TAIL - 4), z + 3) for z, y in base[::-1]] for x in sorted({*np.linspace(-552, 552, 40).tolist(), *np.linspace(-84, 84, 25).tolist()})])
    for x in (-450, -150, 150, 450):
        more.clip(geo, 'plastic-white', more.facing(C(x, TOP - 6, TAIL - 30), C(0, -1, 0)))
    more.has(geo, 'pressing', 'molding', 'ribs', 'flange', 'bosses')
    node('tailgate-sill-plate', 'load-floor', C(0, TOP, TAIL - 30), geo)
    for name, at, way in (('cargo-hook-left-rear', (503, TOP + 2, TAIL + 48), 'up'), ('cargo-hook-left-front', (ARCH + 1, 822, -1430), 'side')):
        geo = Geo()
        # An oval bowl with its rim stays, the ring folds down into it.
        m = more.facing(C(*at), C(0, 1, 0) if way == 'up' else C(-1, 0, 0), C(1, 0, 0) if way == 'up' else C(0, 0, 1))
        more.body(geo, 'plastic-black', m, rect(-21, 21, -31, 31, 19, 8), -1, 2.6, 1.6, steps=4)
        slab(geo, 'rubber', rect(-17, 17, -27, 27, 16, 8), 0.5, m @ Matrix.Translation((0, 0, 2.7)))
        more.bolt(geo, m @ Vector((0, 0, 2.6)), m.to_3x3() @ Vector((0, 0, 1)), 6)
        more.has(geo, 'pressing', 'flange')
        node(name, 'load-floor', C(*at), geo)
        geo = Geo()
        x, y, z = at
        spot = (lambda a, b: (x + b, y + 7, z + a)) if way == 'up' else (lambda a, b: (x - 7, y - b, z + a))
        bar(geo, 'chrome', [C(*spot(15 * math.cos(t), 13 + 14 * math.sin(t))) for t in np.linspace(-math.pi / 2, 1.5 * math.pi, 25)], 3)
        moving(name.replace('hook', 'ring'), name, spot(0, 0), more.has(geo, 'machined', 'casting'))
        mirrored(f'mirror-{name}', bpy.data.objects[name], ('left', 'right'), 'load-floor')


# The luggage cover: stowed below the boards, or behind the second row with its bar hooked in at the tailgate. [up, front] in the car's mm.
STOWED, HUNG, PULLED = (TOP - 56, TAIL + 74), (893, -1330), 672


def luggage_cover():
    y, z = STOWED
    way = C(0, HUNG[0] - y, HUNG[1] - z)
    node('mount-luggage-cover', 'load-floor', C(0, y, z), aim=way)
    node('luggage-cover', 'mount-luggage-cover', C(0, y, z))
    geo = Geo()
    # The case: a tube with a flat side, open along its rear for the sheet.
    outline = [(25 * math.cos(t) - (3 if math.cos(t) < 0 else 0), 25 * math.sin(t)) for t in np.linspace(math.radians(195), math.radians(525), 26)]
    loft(geo, 'plastic-black', [[C(x, y + b, z + a) for a, b in outline] + [C(x, y + b * 0.88, z + a * 0.88) for a, b in outline[::-1]] for x in (-468, 468)])
    for hand in (-1, 1):
        m = more.facing(C(hand * 467, y, z), C(hand, 0, 0), C(0, 0, 1))
        more.body(geo, 'plastic-black', m, rect(-29, 29, -27, 27, 9, 5), 0, 22, 4, steps=4)
        more.body(geo, 'plastic-black', m, rect(-14, 14, -20, 14, 5, 4), 20, 31, 3)
    more.has(geo, 'molding', 'ribs', 'bosses')
    node('look-luggage-cover', 'luggage-cover', C(0, y, z), geo)
    # What rolls up in it.
    roll = Geo()
    lathe(roll, 'fabric-black', [(15, -455), (15, 455)], more.facing(C(0, y, z), C(1, 0, 0)), 32)
    lathe(roll, 'aluminum-machined', [(9, -462), (9, 462), (0.1, 462)], more.facing(C(0, y, z), C(1, 0, 0)), 20)
    node('mount-luggage-cover-roller', 'luggage-cover', C(0, y, z), aim=C(1, 0, 0))
    node('luggage-cover-roller', 'mount-luggage-cover-roller', C(0, y, z))
    node('look-luggage-cover-roller', 'luggage-cover-roller', C(0, y, z), roll)
    # The flap in front with four straps for the headrests' posts. It folds over the case.
    hinge = (y + 25, z + 14)
    flap = Geo()
    slab(flap, 'fabric-black', rect(-440, 440, 0, 88, 12, 5), 2.4, frame(C(0, hinge[0] + 2, hinge[1]), C(1, 0, 0), C(0, 0, -1)), bevel=0.8)
    for x in (-330, -130, 130, 330):
        slab(flap, 'plastic-black', fillet([(-16, -6), (16, -6), (16, 26), (6, 26), (6, 8), (-6, 8), (-6, 26), (-16, 26)], [3, 3, 4, 3, 5, 5, 3, 4], 4), 3, frame(C(x, hinge[0] + 5, hinge[1] - 70), C(1, 0, 0), C(0, 0, -1)), bevel=0.8)
    more.has(flap, 'stitches')
    node('mount-luggage-cover-flap', 'luggage-cover', C(0, *hinge), aim=C(1, 0, 0))
    node('luggage-cover-flap', 'mount-luggage-cover-flap', C(0, *hinge))
    node('look-luggage-cover-flap', 'luggage-cover-flap', C(0, *hinge), flap)
    # The bar at the sheet's end, and the sheet between, which gets as long as the bar is pulled.
    back = z - 40
    rod = Geo()
    more.body(rod, 'plastic-black', more.facing(C(0, y - 5, back), C(0, 1, 0), C(1, 0, 0)), rect(-486, 486, -9, 9, 7, 4), 0, 9, 2.5, steps=3)
    more.body(rod, 'plastic-black', more.facing(C(0, y - 5, back - 12), C(0, 1, 0), C(1, 0, 0)), rect(-50, 50, -14, 10, 10, 5), 1, 8, 2, steps=3)
    node('mount-luggage-cover-bar', 'luggage-cover', C(0, y, back), aim=C(0, 0, 1))
    node('luggage-cover-bar', 'mount-luggage-cover-bar', C(0, y, back))
    node('look-luggage-cover-bar', 'luggage-cover-bar', C(0, y, back), more.has(rod, 'molding', 'bosses', 'ribs'))
    sheet_ = Geo()
    loft(sheet_, 'fabric-black', [[C(x, y + b, one) for x, b in ((-462, 0.7), (462, 0.7), (462, -0.7), (-462, -0.7))] for one in np.linspace(z - 23, back + 6, 14)])
    from kit import flex
    flex('luggage-cover-sheet', 'load-floor', sheet_, ['luggage-cover', 'luggage-cover-bar'], C(0, y, z - 23), C(0, y, back + 6), straight=True)
    # The brackets in the side walls that the bar's ends hook into.
    end = HUNG[1] - 40 - PULLED
    geo = Geo()
    # They stand on the pillar beside the opening.
    x = 620
    m = more.facing(C(x, HUNG[0] - 4, end), C(-1, 0, 0), C(0, 0, 1))
    more.body(geo, 'plastic-black', m, rect(-22, 22, -20, 20, 6, 4), -4, 3, 1.5)
    far = x
    box(geo, 'plastic-black', -end - 13, -end + 13, -far, -482, HUNG[0] - 18, HUNG[0] - 9, 2)
    box(geo, 'plastic-black', -end - 13, -end + 13, -489, -482, HUNG[0] - 18, HUNG[0] - 2, 2)
    node('luggage-cover-bracket-left', 'load-floor', C(x, HUNG[0], end), more.has(geo, 'clips', 'ribs', 'molding'))
    mirrored('mirror-luggage-cover-bracket', bpy.data.objects['luggage-cover-bracket-left'], ('left', 'right'), 'load-floor')
    print('luggage cover: way', round(way.length, 1), 'roller', round(math.degrees(PULLED / 15), 1))


def build():
    begin((0, 0, 0))
    node('load-floor')
    carpet()
    mats()
    boards()
    trays()
    tools()
    trims()
    small()
    luggage_cover()


if __name__ == '__main__':
    build()
    finish(os.path.join(FOLDER, 'load-floor.glb'))
