"""
The linings of the side doors: the molded sheet with its soft cap below the window, the soft part with the shelf for an elbow, the armrest with its strip and
switches, the pocket, and the speaker with its grille. build.py hands over its names (`use`) and calls what's here.

A lining is one height over an upright plane (`Face`): fields with sharp outlines, and what blends between them. Front: outlines off a straight photo of this
very part (doors/lining-f2.jpg), in the photo's pixels, +- 10 mm. Which field stands out how far: off a shape that TripoSG made of another straight one
(doors/lining-f3.jpg). Rear: outlines off the photo across the cabin (cabin/uk-13-big.jpg), through a plane fitted to the belt, the handle's bowl, and the
speaker's hole, +- 15 mm. Its foot, hidden by the seat, follows the front one and a photo of the open door (seats/rj-353795.jpg).
"""
import numpy as np

import skin as flat


def use(names):
    """Takes over what build.py has drawn up: its materials, places, and helpers. A name that's defined here stays."""
    globals().update({k: v for k, v in names.items() if not k.startswith('__') and k != 'linings' and k not in globals()})


def photo(x, y):
    """The front lining's own photo, straight on and 1,200 pixels wide, to z and y: its edges are the door's."""
    return -161.6 + 0.92417 * x, 1111.3 - 0.92417 * y


def px(*points):
    return [photo(*p) for p in points]


SILVER, SOFT = 'plastic-silver', 'plastic-soft-black'
# The armrest's upper edge, from its rear end to its tip, and the seam where the soft part meets the silver strip.
SHELF = {'front': px((118, 367), (425, 361), (850, 320)), 'rear': [(-1130, 772), (-706, 790), (-365, 806)]}
EDGE = {'front': px((78, 75), (83, 190), (97, 240), (111, 420), (128, 540), (155, 640), (197, 730), (250, 795), (318, 834), (420, 839), (700, 837), (900, 836), (1000, 833), (1036, 815), (1072, 772), (1096, 705), (1108, 600), (1100, 480), (1090, 375), (1062, 290), (1005, 218), (975, 180), (960, 128), (945, 114)), 'rear': None}
FIELDS = {
    'front': {
        # Where the soft cap below the window ends, from the rear to the front. It runs out to nothing there.
        'seam': px((60, 186), (122, 180), (360, 158), (585, 146), (750, 134), (945, 118), (1200, 100)),
        'insert': px((40, 188), (122, 180), (360, 158), (585, 146), (556, 205), (508, 270), (455, 330), (428, 361), (40, 368)),
        'rest': px((40, 368), (425, 361), (850, 320), (866, 332), (862, 352), (838, 384), (798, 402), (480, 410), (430, 420), (40, 422)),
        'under': px((300, 340), (870, 318), (874, 352), (846, 420), (790, 452), (700, 470), (600, 477), (510, 470), (455, 440), (428, 418), (300, 410)),
        'panel': px((40, 425), (430, 425), (470, 502), (520, 576), (600, 640), (700, 674), (832, 694), (1056, 709), (1200, 716), (1200, 950), (40, 950)),
        'bulge': px((790, 760), (790, 545), (800, 492), (838, 448), (900, 424), (985, 414), (1080, 440), (1200, 480), (1200, 760)),
        'crown': px((840, 760), (840, 530), (852, 494), (888, 466), (950, 450), (1000, 474), (1040, 530), (1062, 620), (1066, 760)),
        'grille': px((838, 694), (838, 530), (850, 497), (890, 470), (950, 455), (1003, 483), (1038, 540), (1050, 610), (1054, 708)),
        'bump': px((522, 578), (530, 535), (560, 514), (598, 514), (624, 540), (632, 600), (632, 700), (560, 680)),
        # The curve at the dashboard's end, where the lining falls back.
        'arch': px((1000, 40), (938, 132), (886, 172), (860, 230), (880, 296), (940, 350), (1000, 400), (1046, 450), (1082, 530), (1300, 560), (1300, 40)),
        'fallen': px((1000, 80), (940, 160), (906, 194), (886, 240), (906, 292), (960, 346), (1020, 410), (1052, 460), (1085, 540), (1300, 560), (1300, 80)),
        # Inside of this it stands up from the flange that lies on the door.
        'wall': px((60, 0), (88, 190), (104, 240), (122, 420), (146, 550), (192, 668), (248, 742), (312, 790), (420, 802), (1000, 806), (1048, 786), (1078, 742), (1084, 640), (1066, 560), (1028, 420), (988, 280), (957, 128), (940, 0)),
        'slope': px((40, 380), (215, 425), (300, 515), (420, 600), (560, 652), (700, 690), (832, 700), (755, 783), (740, 900), (40, 900)),
        'bowl': px((571, 221), (727, 221), (704, 290), (584, 290)),
    },
    'rear': {
        'seam': [(-1400, 960), (-1088, 982), (-842, 998), (-604, 1007), (-393, 1014), (0, 1018)],
        'insert': [(-604, 1007), (-842, 998), (-1088, 982), (-1400, 960), (-1400, 760), (-706, 790), (-700, 834), (-675, 884), (-635, 953)],
        'rest': [(-1400, 760), (-706, 790), (-365, 808), (-354, 799), (-358, 778), (-380, 764), (-430, 758), (-689, 741), (-1400, 734)],
        'under': [(-800, 800), (-354, 810), (-352, 780), (-369, 746), (-398, 716), (-440, 696), (-556, 692), (-640, 702), (-691, 706), (-800, 730)],
        'panel': [(-1400, 700), (-689, 704), (-660, 656), (-630, 606), (-580, 545), (-510, 480), (-430, 425), (-350, 390), (-299, 376), (-227, 372), (-184, 398), (-60, 420), (-60, 200), (-1400, 200)],
        'bulge': [(-398, 440), (-396, 585), (-376, 630), (-326, 652), (-262, 650), (-219, 630), (-60, 560), (-60, 440)],
        'crown': [(-370, 462), (-370, 552), (-354, 592), (-308, 610), (-262, 604), (-236, 574), (-224, 462)],
        'grille': [(-363, 477), (-363, 550), (-348, 587), (-304, 602), (-262, 596), (-240, 568), (-230, 474)],
        'bump': None, 'arch': None, 'fallen': None, 'slope': None,
        'wall': None,
        'bowl': [(-411, 957), (-555, 957), (-534, 893), (-423, 893)],
    },
}
LAMP = px((372, 760), (372, 789), (456, 789), (456, 760))
CLIPS = {'front': [(800, 800), (835, 640), (842, 470), (790, 372), (560, 352), (380, 352), (130, 376), (0, 560), (-42, 800)], 'rear': None}
# How far each field stands out toward the cabin, from the upright wall behind armrest and pocket. The order of heights is off the shape that TripoSG made of the
# front lining's other photo (doors/lining-f3.jpg), which has 85 to 95 mm there: taken at 0.7, what the seats and the switches leave.
OUT = {'front': {'rest': 66, 'panel': 52, 'bulge': 50, 'cap': 24}, 'rear': {'rest': 58, 'panel': 46, 'bulge': 34, 'cap': 22}}
# The wall itself: heights, and how far from the car's middle it is there.
WALL = {'front': ([300, 460, 540, 740, 800, 950, 1100], [702, 696, 684, 684, 708, 716, 722]), 'rear': ([300, 420, 540, 740, 790, 950, 1100], [704, 700, 692, 692, 698, 692, 688])}
# Where the fields' distances count from, and how far the cap leans back at the window: the rear door's frame leaves it less room.
FROM_, DROP = {'front': 706.0, 'rear': 700.0}, {'front': 38, 'rear': 10}
FAR = 900.0


class Upright_:
    """An upright plane beside the car, as a skin: u is z, v is y. The lining is drawn on it, straight, and not on the leaning door."""

    def __call__(self, uv, lift=0):
        uv = np.asarray(uv, float).reshape(-1, 2)
        n = len(uv)
        one = lambda *v: np.tile(np.array(v, float), (n, 1))
        return np.stack([np.full(n, FAR), uv[:, 1], uv[:, 0]], 1) + one(1, 0, 0) * np.reshape(lift, (-1, 1)), one(1, 0, 0), one(0, 0, 1), one(0, 1, 0)


plane = Upright_()


def ramp(t, r=0.16):
    """From 0 to 1 in a straight line with rounded ends: a molded edge, where a smoothstep looks melted."""
    t = np.clip(t, 0, 1)
    k = 1 / (1 - r)
    return np.where(t < r, k * t * t / (2 * r), np.where(t > 1 - r, 1 - k * (1 - t) ** 2 / (2 * r), k * (t - r / 2)))


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def curved(loop, corner=38.0, parts=5):
    """A closed outline through its points in one smooth line. It keeps corners sharper than `corner` degrees."""
    a = np.asarray(loop, float)
    before, after = a - np.roll(a, 1, 0), np.roll(a, -1, 0) - a
    la, lb = np.linalg.norm(before, axis=1), np.linalg.norm(after, axis=1)
    turn = np.degrees(np.arccos(np.clip((before * after).sum(1) / (la * lb), -1, 1)))
    way = before / la[:, None] ** 2 + after / lb[:, None] ** 2
    way /= np.maximum(1e-9, np.linalg.norm(way, axis=1))[:, None]
    out = []
    for i in range(len(a)):
        j = (i + 1) % len(a)
        d0 = after[i] / lb[i] if turn[i] > corner else way[i]
        d1 = after[i] / lb[i] if turn[j] > corner else way[j]
        for t in np.linspace(0, 1, parts + 1)[:-1]:
            out.append(a[i] * (2 * t**3 - 3 * t**2 + 1) + d0 * lb[i] * (t**3 - 2 * t**2 + t) + a[j] * (3 * t**2 - 2 * t**3) + d1 * lb[i] * (t**3 - t**2))
    return np.array(out)


def far(loop, uv):
    return flat.edge_far(loop, uv) * np.where(inside(loop, uv), 1, -1)


def along(loop, by):
    """An outline moved into itself, and which of its points still have their distance to it."""
    way = np.roll(loop, -1, 0) - np.roll(loop, 1, 0)
    side = np.stack([-way[:, 1], way[:, 0]], 1) / np.maximum(1e-9, np.linalg.norm(way, axis=1))[:, None] * (1 if flat.area(loop) > 0 else -1)
    out = loop + side * by
    return out, np.abs(flat.edge_far(loop, out) - abs(by)) < 0.06 * abs(by) + 0.05


class Face:
    """The lining's face: how far before the plane at `FAR` it lies, toward the cabin."""

    def __init__(self, d):
        self.d, self.out, fields = d, OUT[d.which], FIELDS[d.which]
        round_ = {'insert': 3, 'rest': 7, 'under': 16, 'panel': 14, 'bulge': 30, 'crown': 26, 'grille': 14, 'bump': 16, 'arch': 24, 'fallen': 24, 'slope': 30, 'bowl': 9}
        self.loops = {k: even(rounded(clean(curved(fields[k])), r), 6 if k in ('rest', 'under') else 8, True) for k, r in round_.items() if fields[k]}
        # The soft part's shelf ends at the strip with a wall, and goes on below.
        self.loops['shelf'] = np.array([(z, y - 90 if y < np.interp(z, *np.array(sorted(SHELF[d.which])).T) + 1 else y + 90 * (y > 990)) for z, y in np.array(fields['insert'], float)])
        self.edge = outline(d)
        if fields['wall']:
            wall = curved(fields['wall'])
        else:
            wall = along(self.edge, 18)[0]
            wall[wall[:, 1] > 1000, 1] += 60
        self.loops['wall'] = even(rounded(clean(calm(wall, 4)), 26), 8, True)
        self.seam = np.array(sorted(fields['seam']))
        self.top = np.array(sorted(SHELF[d.which]))
        self.frame, self.flange = frame_of(d)

    def belt(self, z):
        return np.array([self.d.belt_y(one) for one in np.linspace(-1310, 960, 80)])[np.clip(((np.asarray(z) + 1310) / 2270 * 79).round().astype(int), 0, 79)]

    def __call__(self, uv):
        uv = np.asarray(uv, float).reshape(-1, 2)
        z, y = uv.T
        l, out, zero = self.loops, self.out, np.zeros(len(uv))
        of = {k: far(v, uv) for k, v in l.items()}
        # Behind the rear seat's side the rear door has no room, and its armrest runs out.
        out = {k: v * (1 - 0.95 * smooth((-840 - z) / 130)) for k, v in out.items()}
        if not self.d.front:
            # The seat's side lever stands close to it.
            out['panel'] = out['panel'] * (1 - 0.35 * smooth((-700 - z) / 110))
        seam, top = np.interp(z, *self.seam.T), np.interp(z, *self.top.T)
        # Above the armrest: a hollow that comes out toward the cap, and in the soft part a round shelf to lean on.
        width = np.clip(self.belt_line(z) - seam, 1, None)
        cap = 4 + out['cap'] * np.clip(width / 95, 0, 1)
        under_cap = cap * np.clip(1 - (seam - y) / 95, 0, 1) ** 2
        roll = np.interp(y - top, [0, 5, 12, 22, 36, 55, 80, 120], [1, 0.97, 0.84, 0.56, 0.27, 0.09, 0.02, 0]) * out['rest']
        c = np.clip((y - seam) / width, 0, 1.2)
        high = np.where(y > seam, cap + 3 - (10 + DROP[self.d.which] * np.clip(width / 95, 0, 1)) * c**1.7 * np.clip(width / 95, 0.12, 1), under_cap)
        high = np.maximum(high, np.where(y >= top - 1, roll, 0) * ramp(of['shelf'] / 5))
        # The armrest's face, and its underside, which runs back to the wall in a hollow curve.
        inner, rim = of['rest'], of['under']
        back = np.clip(rim / np.maximum(1e-6, rim + np.maximum(0, -inner)), 0, 1)
        low = out['rest'] * np.where(rim > 0, back**1.5 * (1.0), 0) * (y < top + 1)
        low = np.maximum(low, out['rest'] * ramp((inner + 5 * (y > top - 12)) / 5) * (y <= top))
        # The panel below leans back toward its foot, and more so behind the crease across it.
        lean = np.clip(top - 60 - y, 0, 400) * (0.15 if self.d.front else 0.16) + (np.clip(of['slope'], 0, 160) * 0.05 if 'slope' in of else 0)
        if self.d.front:
            # In front of the pocket it stays before the speaker's foot.
            lean = lean - np.maximum(0, lean - 29) * smooth((z - 440) / 120)
        # Around the speaker: where it stands on the panel's edge, the two are flush.
        t = np.clip(of['bulge'] / np.maximum(1e-6, of['bulge'] + np.maximum(0, -of['crown'])), 0, 1)
        t = t * t * (3 - 2 * t)
        low = np.maximum(low, out['bulge'] * t * np.clip(1 - of['panel'], 0, 1))
        low = np.maximum(low, (out['panel'] + 8 * np.clip((y - top + 170) / 110, 0, 1) - lean) * np.maximum(ramp(of['panel'] / 11), t * np.clip(of['panel'], 0, 1)))
        h = np.where(y > top, high, low)
        # What's shallow: where a bottle leans, and the curve at the dashboard's end.
        bump = 11 * ramp(of['bump'] / 16) * np.clip(-of['panel'] / 2, 0, 1) if 'bump' in of else zero
        if 'arch' in of:
            t = np.clip(of['arch'] / np.maximum(1e-6, of['arch'] + np.maximum(0, -of['fallen'])), 0, 1)
            curve = np.where(of['arch'] < 0, 9 * np.clip(1 + of['arch'] / 45, 0, 1) ** 2, 9 - 22 * t * t * (3 - 2 * t))
            bump = bump + curve
            h = h + np.where(y > top, curve, 0)
        h = h - 3.5 * ramp(of['grille'] / 3)
        # Around the handle's bowl it sinks in.
        h = h - 5 * np.clip(1 + of['bowl'] / 26, 0, 1) ** 2 * (h < 40)
        # Seams: around the soft part, and along the panel's top.
        for one, deep in (('insert', 2.2), ('panel', 2.0)):
            h = h - deep * np.clip(1 - np.abs(of[one]) / 2.2, 0, 1)
        wall, from_ = FAR - np.interp(y, *WALL[self.d.which]) - (0 if self.d.front else 9 * smooth((-740 - z) / 120) * (y < 790)), FAR - FROM_[self.d.which]
        # Above the armrest all stands out from the wall. Below it the wall comes forward, and what stands out ends where it would without that.
        a, b = wall + bump, from_ + h
        total = np.where(y > top, wall + h, (a + b + np.sqrt((a - b) ** 2 + 9)) / 2 - 0.4)
        flange, frame = self.flange(uv) + 5, self.frame(uv)
        total = flange + np.maximum(0, total - flange) * ramp(of['wall'] / 15, 0.25)
        a, b = total, frame + 3.2
        return (a + b + np.sqrt((a - b) ** 2 + 16)) / 2

    def belt_line(self, z):
        if not hasattr(self, 'line'):
            zs = np.linspace(-1320, 970, 60)
            self.line = zs, np.array([self.d.belt_y(one) for one in zs])
        return np.interp(z, *self.line)

    def lines(self):
        """Lines of points where the face bends."""
        out = []
        widths = {'insert': (-2.2, 0, 2.2, 6), 'rest': (0, 0.8, 2.5, 4.2, 5), 'panel': (-2.2, 0, 1, 2.2, 5.5, 9.2, 11), 'under': (0, 10, 20), 'bulge': (0, 9, 18, 27), 'crown': (-9, 0), 'grille': (0, 3), 'shelf': (0, 0.8, 2.5, 4.2, 5),
                  'bump': (0, 2.5, 8, 13.5, 16), 'arch': (-20, -9, 0, 9, 18), 'fallen': (0,), 'wall': (0, 3.7, 7.5, 11.3, 15), 'slope': (0,), 'bowl': (-26, -16, -8)}
        for name, loop in self.loops.items():
            for by in widths[name]:
                out.append(along(loop, by) if by else (loop, np.ones(len(loop), bool)))
        zs = np.arange(-1300, 960, 9.0)
        for by in (-2, 0, 2, 9, 20):
            out.append((np.stack([zs, np.interp(zs, *self.seam.T) + by], 1), np.r_[np.ones(len(zs) - 1, bool), False]))
        for by in (5, 12, 22, 36, 55):
            line = np.stack([zs, np.interp(zs, *self.top.T) + by], 1)
            out.append((line, inside(self.loops['insert'], line) & np.r_[np.ones(len(zs) - 1, bool), False]))
        return out

    @property
    def steps(self):
        return [self]

    def at(self, z, y):
        """The place on the face, in the car's millimeters."""
        return np.array([FAR - float(self(np.array([[z, y]]))[0]), y, z])


def frame_of(d):
    """How far the inner frame reaches toward the cabin, over z and y: what the lining has to stay before. Its small steps are evened out."""
    frame = Relief(8, *d.frame_steps)
    us, vs = np.arange(d.outline[:, 0].min() - 30, d.outline[:, 0].max() + 30, 6.0), np.arange(270, 1130, 6.0)
    uv = np.array([[u, v] for v in vs for u in us])
    p, n, *_ = ring(uv)
    p = p - n * frame(uv)[:, None]
    cell, z0, y0 = 12.0, p[:, 2].min(), 270.0
    i, j = ((p[:, 2] - z0) / cell).astype(int), np.clip((p[:, 1] - y0) / cell, 0, 200).astype(int)
    grid = np.full((i.max() + 1, j.max() + 1), np.nan)
    order = np.argsort(p[:, 0])[::-1]
    grid[i[order], j[order]] = FAR - p[order, 0]
    for _ in range(12):
        gap = np.isnan(grid)
        if not gap.any():
            break
        near = np.stack([np.roll(grid, s, a) for a in (0, 1) for s in (1, -1)])
        with np.errstate(all='ignore'):
            import warnings
            with warnings.catch_warnings():
                warnings.simplefilter('ignore')
                grid = np.where(gap, np.nanmean(near, 0), grid)
    grid = np.nan_to_num(grid, nan=60.0)

    def soften(a, times):
        for _ in range(times):
            pad = np.pad(a, 1, mode='edge')
            a = (pad[1:-1, 1:-1] * 4 + 2 * (pad[2:, 1:-1] + pad[:-2, 1:-1] + pad[1:-1, 2:] + pad[1:-1, :-2]) + pad[2:, 2:] + pad[:-2, 2:] + pad[2:, :-2] + pad[:-2, :-2]) / 16
        return a

    pad = np.pad(grid, 1, mode='edge')
    wide = np.max([pad[1 + a : pad.shape[0] - 1 + a, 1 + b : pad.shape[1] - 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)], 0)

    # Close to the frame for what may not touch it, and an even one for the flange that lies on it.
    near_, even_ = np.maximum(soften(wide, 2), grid), soften(grid, 40)

    def depth(uv, soft):
        a, b = np.clip((uv[:, 0] - z0) / cell - 0.5, 0, soft.shape[0] - 1.001), np.clip((uv[:, 1] - y0) / cell - 0.5, 0, soft.shape[1] - 1.001)
        i, j = a.astype(int), b.astype(int)
        s, t = a - i, b - j
        s, t = s * s * (3 - 2 * s), t * t * (3 - 2 * t)
        return soft[i, j] * (1 - s) * (1 - t) + soft[i + 1, j] * s * (1 - t) + soft[i, j + 1] * (1 - s) * t + soft[i + 1, j + 1] * s * t

    return (lambda uv: depth(uv, near_)), (lambda uv: depth(uv, even_))


def outline(d):
    """In z and y. The top follows the window."""
    if d.front:
        a, b = np.array(EDGE['front'])[[-1, 0]]
        zs = np.linspace(a[0], b[0], 60)
        loop = np.vstack([np.stack([zs, [d.belt_y(z) - 5 for z in zs]], 1), curved(EDGE['front'], 30)[5:-10]])
        return even(rounded(clean(loop), 12), 9, True)
    loop = ring(d.inset(48, 92, -5))[0][:, [2, 1]]
    # Its upper rear corner stays inside of the seal, too.
    high = loop[:, 1] > 1030
    loop[high, 0] = np.maximum(loop[high, 0], -1206)
    # Round at its lower front corner, as the seal around it.
    r = 120.0
    c = np.array([loop[loop[:, 1] < 600, 0].max() - r, loop[:, 1].min() + r])
    past = (loop[:, 0] > c[0]) & (loop[:, 1] < c[1])
    way = loop[past] - c
    loop[past] = c + way * np.minimum(1, r / np.linalg.norm(way, axis=1))[:, None]
    return even(calm(loop, 3), 9, True)


def face(d):
    if not hasattr(d, 'face'):
        d.face = Face(d)
    return d.face


def lying(d, z, y, deep=0.0):
    """A matrix on the lining's face, upright: x to the rear, y up, z out of the car. `deep`: mm behind the face."""
    p = face(d).at(z, y)
    return upright(p + np.array([deep, 0, 0]))


def lining(d):
    name = d.name
    f = face(d)
    clips(d)
    l = f.loops
    soft = lambda uv: inside(l['insert'], uv) | (uv[:, 1] > np.interp(uv[:, 0], *f.seam.T))
    cover = lambda uv: [SOFT if c else GRAIN for c in soft(uv)]
    holes = [l['bowl'], along(l['grille'], 7)[0]] + ([np.array(LAMP)] if d.front else [])
    geo = relief(Geo(), plane, cover, f.edge, f, 2.5, holes=holes, grid=11, corner=5, step=8, hem=3)
    # What isn't seen: posts for the clips, and ribs behind the armrest.
    for z_, y_ in CLIPS[d.which]:
        long = float(f(np.array([[z_, y_]]))[0] - f.frame(np.array([[z_, y_]]))[0]) - 1
        lathe(geo, GRAIN, [(8, 3), (7, 5), (6, max(6, long - 6)), (5, max(8, long))], lying(d, z_, y_), 16)
    (za, _), _, (zb, _) = SHELF[d.which]
    for t in np.linspace(0.12, 0.88, 12):
        z_ = za + (zb - za) * t
        bar(geo, GRAIN, lying(d, z_, float(np.interp(z_, *f.top.T)) - 24, 2), (-0.7, 0.7), (-12, 14), (0, 34), 0.2)
    more.has(geo, 'molding', 'bosses', 'ribs')
    pair(f'{name}-lining', car(d.hinge), geo, d.on)
    grille(d, f)
    armrest(d)
    if d.front:
        zc, yc = np.mean(LAMP, 0)
        m = lying(d, zc, yc, 2.5)
        w, h = (LAMP[2][0] - LAMP[0][0]) / 2 - 1, (LAMP[0][1] - LAMP[1][1]) / 2 - 1
        geo = bar(Geo(), 'lamp-clear', m, (-w, w), (-h, h), (-1, 2), 0.6)
        bar(geo, BLACK, m, (3 - w, w - 3), (2.5 - h, h - 2.5), (2, 16), 2)
        more.plug(geo, m @ Vector((30, 0, 9)), m.to_3x3() @ Vector((1, 0, 0)), m.to_3x3() @ Vector((0, 0, 1)), 12, 8, 16, ways=2)
        pair(f'{name}-courtesy-lamp', m.translation, geo, f'{name}-lining')


def grille(d, f):
    """The speaker's grille: a net of thin bars, 6 mm apart."""
    inner = along(f.loops['grille'], 5)[0]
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
                    p = plane(some)[0] - np.array([1, 0, 0]) * (f(some) + 1)[:, None]
                    loft(geo, GRAIN, [[car(a + np.array([k, 0, s])) for s, k in ((-0.9, 0), (0.9, 0), (0.9, 1.4), (-0.9, 1.4))] for a in p])
    pair(f'{d.name}-speaker-grille', car(f.at(*inner.mean(0))), geo, f'{d.name}-lining')


def clips(d):
    if not CLIPS['rear']:
        CLIPS['rear'] = [(p[2], p[1]) for p in SEEN['rear-door clips']]
    # None closer to the lining's edge than its foot is wide.
    edge = outline(d)
    for k, one in enumerate(CLIPS[d.which]):
        gap = far(edge, np.array([one]))[0]
        if gap < 15:
            inner = along(edge, 15)[0]
            CLIPS[d.which][k] = tuple(inner[np.argmin(np.linalg.norm(inner - one, axis=1))])


# Between the soft part and the switches the armrest is open, a hollow to pull the door shut by. Then the panel with the switches, up to the tip.
HOLLOW = {'front': tuple(photo(x, 0)[0] for x in (432, 566)), 'rear': (-699, -585)}


def armrest(d):
    """The silver strip along the armrest's edge, the hollow behind it, and the panel with its switches."""
    name, f = d.name, face(d)
    (_, _), (zm, _), (zb, _) = SHELF[d.which]
    h0, h1 = HOLLOW[d.which]
    out = OUT[d.which]['rest']
    top = lambda z: float(np.interp(z, *f.top.T))
    wall = lambda y: float(np.interp(y, *WALL[d.which]))
    # Toward its tip the armrest gets narrow, in a round curve.
    span = lambda z: math.sqrt(max(0.02, 1 - max(0.0, 1 - (zb + 5 - z) / 62) ** 2))
    edge = lambda z: wall(top(z)) - (wall(top(z)) - FROM_[d.which] + out + 0.6) * span(z)
    P = lambda z, x, y: car(np.array([x, y, z]))
    zs = np.r_[np.linspace(zm + 5, zb - 60, 22), np.linspace(zb - 50, zb + 3, 12)]
    geo = Geo()
    # The strip: flat on top, 26 mm wide, and rolled over the edge down to where the dark face starts.
    wide = lambda z: 27 - 9 * np.clip((z - h1) / (zb - h1), 0, 1)
    loft(geo, SILVER, [[P(z, edge(z) + s * span(z), top(z) + h) for s, h in ((wide(z), 2), (wide(z), 9), (wide(z) - 2, 10.2), (12, 9.6), (4, 8), (-1.5, 5.5), (-4, 1), (-4.6, -5), (-4.4, -14), (-1, -16), (4, -14))] for z in zs])
    # The panel, a little higher than the strip, with a round front corner toward the hollow, and the hollow's walls and floor.
    keys = np.r_[h1, h1 + 1.5, h1 + 5, h1 + 11, zs[zs > h1 + 14]]
    up = lambda z: 14 - 9 * max(0.0, 1 - (z - h1) / 11) ** 2 - 3 * np.clip((z - (zb - 90)) / 90, 0, 1)
    loft(geo, 'plastic-gray', [[P(z, x, top(z) + h) for x, h in ((wall(top(z)) + 1, 0), (wall(top(z)) + 1, up(z)), (edge(z) + (wide(z) + 1.5) * span(z), up(z)), (edge(z) + (wide(z) - 1) * span(z), up(z) - 2.5), (edge(z) + (wide(z) - 1) * span(z), 0))] for z in keys])
    deep = [z for z in np.linspace(h0, h1 + 4, 8)]
    loft(geo, BLACK, [[P(z, x, top(z) + h) for x, h in ((wall(top(z)) + 1, -34), (wall(top(z)) + 1, 2), (wall(top(z)) - 1.5, 2), (wall(top(z)) - 3, -30), (edge(z) + 24, -30), (edge(z) + 23, 4), (edge(z) + 20, 4), (edge(z) + 20, -34))] for z in deep])
    pair(f'{name}-armrest-plate', P(*((lambda z: (z, edge(z) + 20, top(z)))((h1 + zb) / 2))), geo, f'{name}-lining')

    def key(z, s):
        """On the panel, `s` mm from the wall toward the cabin: x to the front, y to the left, z up."""
        rise = (top(z + 5) - top(z - 5)) / 10
        way = Vector((-1, 0, rise)).normalized()
        side = Vector((0, 0, 1)).cross(way).normalized()
        return frame_(P(z, wall(top(z)) - s, top(z) + up(z)), way, side)

    # For the driver from the rear: four window keys, two lock keys, and the mirrors' knob. One key for everybody else.
    sets = {'left': [(h1 + 74, 12), (h1 + 74, 34), (h1 + 32, 12), (h1 + 32, 34)] if d.front else [(zb - 100, 20)], 'right': [(zb - 150 if d.front else zb - 100, 20)]}
    for hand in HANDS:
        spots = sets[hand]
        four = len(spots) > 1
        z0, z1 = min(z for z, _ in spots) - 21, max(z for z, _ in spots) + 21
        m = key((z0 + z1) / 2, 22.5 if four else 20)
        half, w = (z1 - z0) / 2, 23 if four else 13
        geo = bar(Geo(), GRAIN, m, (-half, half), (-w, w), (-30, -1.2), 1)
        # A rim around each pair of keys.
        for zc in sorted({z for z, _ in spots}):
            for a0, a1, b0, b1 in ((-19, 19, w - 1.5, w), (-19, 19, -w, 1.5 - w), (-19, -17.5, -w, w), (17.5, 19, -w, w)):
                bar(geo, BLACK, key(zc, 22.5 if four else 20), (a0, a1), (b0, b1), (-2, 0.7), 0.3)
        if four:
            # The lock key and the window lock. The mirrors' knob in front of them is in assemblies/sensors.
            for zc in (h1 + 108, h1 + 124):
                bar(geo, BLACK, key(zc, 24), (-5.5, 5.5), (-14, 14), (-6, 3), 1.5)
        more.plug(geo, m @ Vector((half - 6, 0, -24)), m.to_3x3() @ Vector((1, 0, 0)), m.to_3x3() @ Vector((0, 0, -1)), 20, 10, 20, ways=8 if four else 4)
        pair(f'{name}-window-switch', m.translation, geo, f'{name}-lining', hands=(hand,))
        for k, (z, s) in enumerate(spots, 1):
            m = key(z, s)
            geo = loft(Geo(), BLACK, [[m @ Vector((x, a, c)) for a, c in ((-9.5, -3), (9.5, -3), (9.5, h), (8, h + 1), (-8, h + 1), (-9.5, h))] for x, h in ((-15, 3.8), (-9, 2.4), (2, 1.8), (10, 3), (15, 5))])
            pair(f'{name}-window-key', m.translation, geo, f'{name}-window-switch', look=True, hands=(hand,), tail=f'-{k}' if four else '')
    if d.front:
        return
    # The sunshade's case lies along the window, on the cap's upper edge.
    rows = []
    for z in np.linspace(-330, -1000, 24):
        x, y, _ = f.at(z, f.belt_line(z) - 21)
        rows.append([P(z, x + a, y + h) for a, h in ((-3, -3), (-7, -2), (-9, 5), (-7, 13), (-4, 15), (-3, 13), (-3, 0))])
    y = f.belt_line(-670) - 21
    m = upright(f.at(-670, y))
    pair(f'{name}-sunshade-case', m.translation, loft(Geo(), GRAIN, rows), f'{name}-lining')
    pair(f'{name}-sunshade-pull', m.translation, bar(Geo(), GRAIN, m, (-22, 22), (1, 12), (-15, -8), 1.5), f'{name}-lining')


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
        # In the frame's hole, with its head behind the lining.
        spot = np.array([[z, y]])
        at = lying(d, z, y, max(9.0, float((face(d)(spot) - face(d).frame(spot))[0]) + 1)).translation
        for hand in HANDS:
            standard(f'{d.name}-lining-clip-{hand}-{k}', f'{d.on}-{hand}', at, 'panel-clip-9046709206', car([-1, 0, 0]))
    z, y = INNER[d.which]
    _, (zm, ym), _ = SHELF[d.which]
    for k, (a, b, deep) in enumerate(((z - 30, y + 2, 14), (zm + 20, ym - 24, 6)), 1):
        m = lying(d, a, b, deep)
        for hand in HANDS:
            full = f'{d.name}-lining-screw-{hand}-{k}'
            node(full, f'{d.on}-{hand}', m.translation)
            standard(f'look-{full}', full, m.translation, 'screw-9356855016', car([-1, 0, 0]))
