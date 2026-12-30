"""
The linings of the side doors: the molded sheet with its soft cap below the window, the insert, the armrest with its switches, the pocket, and the
speaker with its grille. build.py hands over its names (`use`) and calls what's here.

Front: off a straight photo of this very part, a used one (doors/lining-f2.jpg), in the photo's pixels. Rear: off the photo across the cabin
(cabin/lhd-13.jpg), whose scale is known at two places, the inner handle and the speaker: +- 25 mm.
"""
import numpy as np


def use(names):
    """Takes over what build.py has drawn up: its materials, places, and helpers."""
    globals().update({k: v for k, v in names.items() if not k.startswith('__') and k != 'linings'})


def photo(x, y):
    """The front lining's own photo, in pixels, to z and y: it's straight on, and its edges are the door's."""
    return -88 + (x - 68) * 1.083, 337 + (715 - y) * 1.083


def px(*points):
    return [photo(*p) for p in points]


SILVER, SOFT = 'plastic-silver', 'plastic-soft-black'
# The armrest's upper edge: rear end, seam to the soft part, front tip.
SHELF = {'front': px((92, 314), (357, 306), (738, 282)), 'rear': [(-1160, 806), (-692, 806), (-385, 826)]}
# Around the edge, without the top, which follows the window: from the rear corner down and around to the front one.
EDGE = {'front': px((72, 65), (80, 165), (90, 300), (105, 400), (130, 500), (165, 585), (215, 660), (262, 700), (320, 712), (600, 713), (800, 716), (870, 712), (915, 692), (940, 650), (949, 600), (938, 500), (928, 400), (924, 330), (898, 260), (862, 205), (832, 160), (818, 125), (806, 97)), 'rear': None}
FIELDS = {
    'front': {
        'cap': px((40, 160), (75, 163), (300, 140), (500, 122), (660, 108), (830, 98), (830, 30), (40, 30)),
        'insert': px((104, 152), (300, 141), (500, 124), (357, 306), (92, 314), (100, 200)),
        'arch': px((812, 60), (800, 110), (762, 150), (746, 205), (762, 275), (805, 330), (860, 385), (900, 430), (1000, 480), (1000, 60)),
        'rest': px((738, 282), (727, 328), (692, 368), (620, 396), (520, 404), (430, 400), (365, 361), (60, 359), (60, 314), (357, 306), (388, 304), (394, 328), (502, 322), (508, 298)),
        'panel': px((60, 346), (358, 346), (400, 420), (450, 497), (530, 555), (620, 580), (715, 597), (872, 606), (868, 760), (60, 760)),
        'pocket': px((400, 392), (408, 422), (452, 492), (532, 550), (622, 575), (712, 588), (712, 470), (700, 372), (620, 384), (520, 392)),
        'bulge': px((648, 606), (648, 470), (656, 350), (690, 335), (800, 340), (866, 366), (904, 450), (922, 620)),
        'grille': px((716, 592), (716, 440), (742, 404), (796, 388), (850, 396), (882, 440), (898, 608)),
    },
    'rear': {
        'cap': [(-1400, 948), (-1010, 957), (-583, 980), (-385, 988), (-100, 992), (-100, 1300), (-1400, 1300)],
        'insert': [(-583, 978), (-1010, 955), (-1290, 946), (-1290, 806), (-692, 806), (-655, 880)],
        'arch': None,
        'rest': [(-385, 826), (-392, 796), (-425, 762), (-480, 742), (-560, 736), (-690, 764), (-1050, 770), (-1050, 806), (-692, 806), (-662, 808), (-656, 784), (-536, 788), (-530, 816)],
        'panel': [(-1290, 780), (-684, 780), (-655, 705), (-605, 625), (-530, 560), (-450, 515), (-385, 490), (-100, 440), (-100, 200), (-1290, 200)],
        'pocket': [(-650, 712), (-600, 632), (-528, 566), (-450, 522), (-392, 500), (-392, 640), (-440, 760), (-560, 750), (-640, 760)],
        'bulge': [(-452, 420), (-452, 700), (-440, 758), (-272, 760), (-200, 710), (-100, 640), (-100, 415)],
        'grille': [(-376, 452), (-376, 590), (-350, 636), (-300, 656), (-256, 640), (-238, 600), (-240, 446)],
    },
}
LAMP = px((318, 644), (318, 676), (388, 676), (388, 644))
CLIPS = {'front': [(800, 800), (835, 640), (842, 470), (790, 372), (560, 352), (380, 352), (130, 376), (0, 560), (-42, 800)], 'rear': None}
# How far toward the cabin each field stands before the sheet: guesses, by the shadows, with the seats' and the lifter's room.
REST, PANEL, REACH = {'front': 62, 'rear': 46}, {'front': 20, 'rear': 10}, {'front': 58, 'rear': 44}
# Behind the switches the armrest is open, a bowl to pull the door shut by.
BOWL = {'front': px((392, 0), (505, 0)), 'rear': [(-655, 0), (-540, 0)]}


def Over(d, base, *steps):
    """The sheet, wherever that's not behind the door's frame: at the rear lower corner the lining's rim lies on the frame's field."""
    frame = Relief(8, *d.frame_steps)

    own = Relief(base, *steps)

    class Lying(Relief):
        def __call__(self, uv):
            a, b = own(uv), frame(uv) + 16
            return (a + b + np.sqrt((a - b) ** 2 + 60)) / 2

    # The frame's steps are only there for their lines.
    return Lying(base, *steps, *(one for one in d.frame_steps if isinstance(one, Step)))


def outline(d):
    if not d.front:
        return d.inset(39, 82, -5)
    loop = even(rounded(poly(EDGE['front']), 30), 12, True)
    y = belt(loop)
    high = loop[:, 1] > np.minimum(y - 45, 960)
    loop[high, 1] = np.minimum(loop[high, 1], y[high] - 5)
    # The top follows the window.
    a, b = poly([EDGE['front'][-1], EDGE['front'][0]])
    us = np.linspace(a[0], b[0], 60)
    top = np.stack([us, belt(np.stack([us, us], 1)) - 5], 1)
    side = poly(EDGE['front'])[1:-1]
    return calm(np.vstack([top, side]), 3)


def lining(d):
    name, top = d.name, SHELF[d.which]
    (za, ya), (zm, ym), (zb, yb) = top
    fields = FIELDS[d.which]
    edge = outline(d)
    z, y = INNER[d.which]
    round_ = {'grille': 22, 'pocket': 34, 'insert': 8, 'rest': 16, 'panel': 26, 'bulge': 40, 'cap': 2}
    shapes = {k: even(rounded(poly(fields[k]), r), 9, True) for k, r in round_.items()}
    line = poly(top)
    line = line[np.argsort(line[:, 0])]
    # The bowl: there the armrest's back is lower, and the silver strip stands in front of it.
    lo, hi = sorted(U(z_, 0)[0] for z_, _ in BOWL[d.which])
    rest = Step(shapes['rest'], REST[d.which], 9, 10)
    seam = U(zm, 0)[0]

    def under(uv):
        """The armrest falls back to the field: its lower side is slanted, less so along the soft part."""
        t = np.clip((np.interp(uv[:, 0], *line.T) - uv[:, 1] - 14) / 58, 0, 1)
        front = np.clip((uv[:, 0] - seam) * np.sign(U(zb, 0)[0] - seam) / 60, 0, 1)
        return -((38 if d.front else 26) + 18 * front) * t * t * (3 - 2 * t) * np.clip(rest.far(uv) / 6, 0, 1)

    # From under the belt's lip and the rim out to the field.
    inner = moved(ring, even(edge, 12, True), 20)
    inner[:, 1] = np.where(inner[:, 1] > belt(inner) - 40, belt(inner) - 6, inner[:, 1])
    main = Step(calm(inner, 3), d.lining - 58, 18, 40)
    levels = slim(d)
    if d.front:
        # In front of the curve the lining falls back toward the dashboard's end.
        levels[2] = Step(poly(fields['arch']), min(0, DEEP - 132), 46, 40)
        # Toward its foot it runs out in one long slope, where the frame has a step.
        levels[3] = Step(poly([(1000, 470), (620, 470), (540, 600), (420, 690), (-250, 690), (-250, 150), (1000, 150)]), DEEP - d.deep, 190, 20)
    field = Over(
        d,
        58,
        main,
        *(Within(one, main) for one in levels),
        Within(rest, main),
        Along(under),
        Within(Step(shapes['panel'], PANEL[d.which], 13, 0), main),
        # Around the speaker, and over the lifter's motor behind it.
        Within(Step(shapes['bulge'], MOTOR_ROOM[d.which] - 2, 26, 0), main),
        Step(shapes['pocket'], -3, 14, 0),
        Step(shapes['grille'], -4, 5, 0),
        # The insert is a cushion: it stands out a little, with a groove around it.
        Step(shapes['insert'], 6, 9, 0),
        Within(Step(shapes['cap'], 9, 7, 0), main),
    )

    def cover(uv):
        cap, soft = inside(shapes['cap'], uv), inside(shapes['insert'], uv) | (inside(shapes['rest'], uv) & ((uv[:, 0] - seam) * np.sign(U(zb, 0)[0] - seam) < 0))
        return [SOFT if c else LEATHER if s else GRAIN for c, s in zip(cap, soft)]

    holes = [poly([(z + 69, y - 34), (z + 54, y + 42), (z - 67, y + 37), (z - 55, y - 42)]), moved(ring, shapes['grille'], 7)] + ([poly(LAMP)] if d.front else [])
    geo = relief(Geo(), ring, cover, edge, field, 2.5, holes=holes, grid=14, corner=30 if d.front else 70, hem=3)
    d.lined = field
    clips(d)
    # What isn't seen: posts for the clips, and ribs behind the armrest.
    for z_, y_ in CLIPS[d.which]:
        q = F(z_, y_, float(field(np.array([U(z_, y_)]))[0]) - 2)
        lathe(geo, GRAIN, [(9, 0), (6, 1), (6, 7), (4, 8)], q, 16)
    for t in np.linspace(0.12, 0.88, 12):
        z_ = za + (zb - za) * t
        y_ = np.interp(z_, [za, zm, zb], [ya, ym, yb]) - 30
        bar(geo, GRAIN, F(z_, y_, d.lining), (-0.7, 0.7), (-6, 22), (-2, 5), 0.2)
    more.has(geo, 'molding', 'bosses', 'ribs')
    pair(f'{name}-lining', car(d.hinge), geo, d.on)
    # The speaker's grille: a net of thin bars.
    inner = moved(ring, shapes['grille'], 5)
    low, high = inner.min(0), inner.max(0)
    geo = Geo()
    for tilt in (0.6, -0.6):
        for c in np.arange(low[0] - 300, high[0] + 300, 6.0):
            v = np.arange(low[1], high[1], 5.0)
            net = np.stack([c + tilt * (v - low[1]), v], 1)
            ends = np.flatnonzero(np.diff(np.r_[False, inside(inner, net), False].astype(int)))
            for i0, i1 in zip(ends[::2], ends[1::2]):
                if i1 - i0 > 3:
                    some = net[[*range(i0, i1 - 1, 5), i1 - 1]]
                    p, n, *_ = ring(some)
                    p = p - n * (field(some) + 1)[:, None]
                    loft(geo, GRAIN, [[car(a + b * k + np.array([0, 0, s])) for s, k in ((-0.9, 0), (0.9, 0), (0.9, 1.4), (-0.9, 1.4))] for a, b in zip(p, n)])
    pair(f'{name}-speaker-grille', car(ring(np.array([inner.mean(0)]), -d.lining)[0][0]), geo, f'{name}-lining')
    armrest(d)
    if d.front:
        zc, yc = np.mean(LAMP, 0)
        f = F(zc, yc, float(field(np.array([U(zc, yc)]))[0]) + 2.5)
        geo = bar(Geo(), 'lamp-clear', f, (-37, 37), (-16.5, 16.5), (-1, 2), 0.6)
        bar(geo, BLACK, f, (-34, 34), (-14, 14), (2, 16), 2)
        more.plug(geo, f @ Vector((30, 0, 9)), f.to_3x3() @ Vector((1, 0, 0)), f.to_3x3() @ Vector((0, 0, 1)), 12, 8, 16, ways=2)
        pair(f'{name}-courtesy-lamp', f.translation, geo, f'{name}-lining')


def clips(d):
    if not CLIPS['rear']:
        CLIPS['rear'] = [(p[2], p[1]) for p in SEEN['rear-door clips']]


def armrest(d):
    """The plate on the armrest with its switches, the silver strip along it, and the rear doors' sunshade."""
    name = d.name
    (za, ya), (zm, ym), (zb, yb) = SHELF[d.which]
    # In front the lifter's arms pass right behind.
    IN = 13 if d.front else 4
    zs = np.linspace(zb - 6, zm + 2, 34)
    p, n, *_ = ring(np.array([U(z, np.interp(z, [za, zm, zb], [ya, ym, yb])) for z in zs]), -(d.lining + 3))
    up_ = np.array([0, 1.0, 0])
    span = abs(zb - zm)
    # The tip is round, seen from above.
    reach = [REACH[d.which] * math.sqrt(max(0.05, 1 - max(0, 1 - i * span / (len(p) - 1) / 34) ** 2)) + 6 for i in range(len(p))]
    geo, b0 = Geo(), BOWL[d.which][0 if d.front else 1][0]
    b0, b1 = max(z for z, _ in BOWL[d.which]), min(z for z, _ in BOWL[d.which])
    whole = lambda i, s, h: car(p[i] - n[i] * (s + IN) + up_ * h)
    # The flat with the switches, up to the bowl, and a narrow bridge behind it.
    for stretch in ([i for i, z in enumerate(zs) if z >= b0], [i for i, z in enumerate(zs) if z <= b1]):
        if len(stretch) > 1:
            loft(geo, 'plastic-gray', [[whole(i, s, h) for s, h in ((0, 1), (0, 7), (reach[i] - 14, 7), (reach[i] - 12, 5), (reach[i] - 12, 1))] for i in stretch])
    # The bowl's floor and the strip with its wall.
    loft(geo, BLACK, [[whole(i, s, h) for s, h in ((0, -24), (0, -21), (reach[i] - 12, -21), (reach[i] - 12, -24))] for i, z in enumerate(zs) if b1 - 8 <= z <= b0 + 8])
    loft(geo, SILVER, [[whole(i, reach[i] + s, h) for s, h in ((-14, 0), (-14, 7), (-11, 8.5), (-4, 6), (0, 0), (1, -7), (-1, -11), (-6, -11))] for i in range(len(p))])
    pair(f'{name}-armrest-plate', car(p.mean(0)), geo, f'{name}-lining')

    def key(i, s):
        """x to the front, z up."""
        way = car(p[i - 1] - p[i + 1]).normalized()
        across = Vector((0, 0, 1)).cross(way)
        return frame_(car(p[i] - n[i] * (s + IN) + up_ * 9.5), way, across)

    # For the driver from the rear: four window keys, two locks, and the mirrors' knob. One key for everybody else.
    at = lambda z: int(np.argmin(abs(zs - z)))
    sets = {'left': [(at(b0 + 62), 12), (at(b0 + 62), 33), (at(b0 + 24), 12), (at(b0 + 24), 33)] if d.front else [(at(zb - 62), 22)], 'right': [(at(zb - 80 if d.front else zb - 62), 22)]}
    for hand in HANDS:
        spots = sets[hand]
        four = len(spots) > 1
        i0, i1 = min(i for i, _ in spots) - 2, max(i for i, _ in spots) + 2
        m = key((i0 + i1) // 2, 22)
        half, wide = float(np.linalg.norm(p[i1] - p[i0])) / 2 - 3, 22 if four else 13
        geo = bar(Geo(), GRAIN, m, (-half, half), (-wide, wide), (-28, -1.8), 1.5)
        if four:
            # The window lock and the door lock, then the mirrors' knob and what chooses the side.
            for s in (14, 30):
                bar(geo, BLACK, key(at(b0 + 100), s), (-8, 8), (-7, 7), (-6, 1.5), 1.5)
            knob = key(at(b0 + 134), 24)
            lathe(geo, BLACK, [(12, -5), (12, 1), (9, 3.5), (0, 3)], knob, 28)
            bar(geo, BLACK, key(at(b0 + 158), 24), (-5, 5), (-13, 13), (-6, 0.5), 1.5)
        more.plug(geo, m @ Vector((half - 6, 0, -22)), m.to_3x3() @ Vector((1, 0, 0)), m.to_3x3() @ Vector((0, 0, -1)), 20, 10, 20, ways=8 if four else 4)
        pair(f'{name}-window-switch', m.translation, geo, f'{name}-lining', hands=(hand,))
        for k, (i, s) in enumerate(spots, 1):
            m = key(i, s)
            geo = loft(Geo(), BLACK, [[m @ Vector((x, a, c)) for a, c in ((-9, -3), (9, -3), (9, h), (7.6, h + 1), (-7.6, h + 1), (-9, h))] for x, h in ((-13, 3.4), (-8, 2.6), (2, 2.2), (9, 3), (13, 4.5))])
            pair(f'{name}-window-key', m.translation, geo, f'{name}-window-switch', look=True, hands=(hand,), tail=f'-{k}' if four else '')
    if d.front:
        return
    rows = []
    for z in np.linspace(-300, -1040, 24):
        q, n, *_ = ring(np.array([U(z, d.belt_y(z) + 1)]))
        rows.append([car(q[0] - n[0] * s + up_ * h) for s, h in ((52, -4), (52, 5), (56, 8), (70, 6), (72, 0), (70, -4))])
    pair(f'{name}-sunshade-case', car(S(-670, d.belt_y(-670), 60)), loft(Geo(), GRAIN, rows), f'{name}-lining')
    m = upright(S(-670, d.belt_y(-670) + 9, 62))
    pair(f'{name}-sunshade-pull', m.translation, bar(Geo(), GRAIN, m, (-22, 22), (-1, 11), (-3, 3), 1.5), f'{name}-lining')


def speaker(d):
    z, y, a, b = SPEAKER[d.which]
    f = F(z, y, under_skin(d, z, y) + (4 if d.front else 1))
    wide = f @ Matrix.Diagonal((a / 88, b / 88, 1, 1))
    back = turn(f, 180, 'X') @ Matrix.Diagonal((a / 88, b / 88, 1, 1))
    geo = Geo()
    # Its ring on the frame, the cone, and basket and magnet toward the outside of the car.
    revolve(geo, GRAIN, [(74, 1), (95, 1), (95, 4), (90, 6), (76, 6)], back, 56)
    lathe(geo, 'rubber', [(77, 5), (71, 9), (66, 6)], back, 48)
    lathe(geo, BLACK, [(66, 6), (24, -12), (22, -8), (8, -4)], back, 48)
    lathe(geo, GRAIN, [(82, 1), (76, 8), (40, 30), (33, 32)], wide, 48)
    lathe(geo, STEEL, [(33, 28), (33, 42), (30, 44)], f, 36)
    for t in np.linspace(math.pi / 4, 2.25 * math.pi, 4, endpoint=False):
        lathe(geo, ZINC, [(3, 4), (3, 6.4), (2, 7)], shift(back, *polar(t, 91)), 12)
    more.plug(geo, f @ Vector((26 * a / 88, 40 * b / 88, 26)), f.to_3x3() @ Vector((1, 0.4, 0)), f.to_3x3() @ Vector((0, 0, 1)), 14, 9, 18, ways=2)
    pair(f'{d.name}-speaker', f.translation, geo, d.on)


def lining_fasteners(d):
    """What holds the lining: clips along its edge, a screw behind the handle, and one below the grip."""
    for k, (z, y) in enumerate(CLIPS[d.which], 1):
        p, n, *_ = ring(np.array([U(z, y)]), -(under_skin(d, z, y) + 1))
        for hand in HANDS:
            standard(f'{d.name}-lining-clip-{hand}-{k}', f'{d.on}-{hand}', car(p[0]), 'panel-clip-9046709206', car(-n[0]))
    z, y = INNER[d.which]
    _, (zm, ym), _ = SHELF[d.which]
    for k, (a, b, deep) in enumerate(((z - 30, y + 2, under_skin(d, z - 30, y + 2, True) - 8), (zm + 20, ym - 24, d.lining + 20)), 1):
        p, n, *_ = ring(np.array([U(a, b)]), -deep)
        for hand in HANDS:
            full = f'{d.name}-lining-screw-{hand}-{k}'
            node(full, f'{d.on}-{hand}', car(p[0]))
            standard(f'look-{full}', full, car(p[0]), 'screw-9356855016', car(-n[0]))
