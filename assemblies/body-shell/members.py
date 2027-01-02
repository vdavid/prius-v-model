"""
What makes the shell stiff: the inner sheets, reinforcements, rails, cross members, and roof bows, which the outer skin hides. build.py calls
`members(geo)`, and all of it is one welded piece with the rest.

- **Which sheets there are, and how they run**, is off the catalog's drawings of the bare body (sections 5304, 5305, 5503, 5801, 6101, 6104).
  They have no sizes. **Where they stand follows the outer skin, the openings, and what else is in the car**: by eye, ± 20 mm.
- **How thick each is (`T`) is a guess by its kind**, never by its weight.

Places are [left, up, front] in mm from the ground midway between the axles, as in build.py. Rows run along a part, and each row across it.
"""
import math
import os
import sys

import numpy as np

from kit import size
from relief import Along, Relief, relief
from shape import *  # noqa: F403
from skin import car, even, moved, rounded
import skin as sk

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../lamps'))
import tail_shape as tail

PAINT = 'paint-car'
T = size({'rail': 1.8, 'rear rail': 1.6, 'sill': 1.4, 'pillar': 1.6, 'inner': 0.8, 'cross': 1.2, 'bow': 0.7, 'wall': 0.8, 'wheel house': 0.8, 'tower': 2.0, 'quarter': 0.7, 'second': 1.2, 'gusset': 1.6, 'plate': 2.0, 'apron': 0.8}, 'guessed',
         'sheets of the shell, by what is usual in cars of its size. Known from others: a Camry’s front rails are welded from 2.0 and 1.7 mm (CIC, July 2011, about Toyota’s CRIB 158), and a Focus’ center pillar has a 2.0 and a 1.4 mm sheet behind its skin (marklines rep1516)')


def bent(ctrl, step, r):
    """Cross sections with rounded bends: all points, and each one's place along and across, counted in rows and in points of a row."""
    n, m = ctrl.shape[:2]
    legs = np.linalg.norm(np.diff(ctrl, axis=1), axis=2)
    # How far from a corner its bend starts, as a share of the leg on each side.
    way = np.diff(ctrl, axis=1) / np.maximum(legs, 1e-9)[..., None]
    share = np.zeros((n, m, 2))
    for j in range(1, m - 1):
        turn = np.arccos(np.clip((way[:, j - 1] * way[:, j]).sum(1), -1, 1))
        d = np.minimum(r * np.tan(np.minimum(turn, 2.6) / 2), 0.42 * np.minimum(legs[:, j - 1], legs[:, j]))
        share[:, j] = np.stack([d / np.maximum(legs[:, j - 1], 1e-9), d / np.maximum(legs[:, j], 1e-9)], 1)
    out, vs = [], []
    for j in range(m):
        if 0 < j < m - 1:
            a = ctrl[:, j] + (ctrl[:, j - 1] - ctrl[:, j]) * share[:, j, :1]
            c = ctrl[:, j] + (ctrl[:, j + 1] - ctrl[:, j]) * share[:, j, 1:]
            sharp = np.degrees(np.arccos(np.clip((way[:, j - 1] * way[:, j]).sum(1), -1, 1))).max()
            for s in np.linspace(0, 1, 2 if sharp < 12 else 3 if sharp < 50 else 4) if r and sharp > 2 else [0.5]:
                out.append(a * (1 - s) ** 2 + 2 * s * (1 - s) * ctrl[:, j] + c * s * s)
                vs.append(j - share[:, j, 0].mean() * (1 - s) + share[:, j, 1].mean() * s)
        else:
            out.append(ctrl[:, j]), vs.append(float(j))
        if j < m - 1:
            a = ctrl[:, j] + (ctrl[:, j + 1] - ctrl[:, j]) * share[:, j, 1:]
            c = ctrl[:, j + 1] + (ctrl[:, j] - ctrl[:, j + 1]) * share[:, j + 1, :1]
            v0, v1 = j + share[:, j, 1].mean(), j + 1 - share[:, j + 1, 0].mean()
            k = max(1, math.ceil(np.linalg.norm(c - a, axis=1).max() / step))
            for s in np.linspace(0, 1, k + 1)[1:-1]:
                out.append(a + (c - a) * s), vs.append(v0 + (v1 - v0) * s)
    return np.stack(out, 1), np.array(vs)


def through(rows, us, soft):
    """The rows at `us`, straight between two of them, or as a soft curve that never swings past a row."""
    at = np.arange(len(rows), dtype=float)
    k = np.clip(us.astype(int), 0, len(rows) - 2)
    t = (us - k)[:, None, None]
    line = rows[k] * (1 - t) + rows[k + 1] * t
    if not soft or len(rows) < 3:
        return line
    gap = np.maximum(np.linalg.norm(np.diff(rows, axis=0), axis=2).max(1), 1e-6)[:, None, None]
    d = np.diff(rows, axis=0) / gap
    slope = np.concatenate([d[:1], np.where(d[:-1] * d[1:] > 0, 2 * d[:-1] * d[1:] / np.where(d[:-1] * d[1:] > 0, d[:-1] + d[1:], 1), 0), d[-1:]])
    h = gap[k]
    return (2 * t**3 - 3 * t**2 + 1) * rows[k] + (t**3 - 2 * t**2 + t) * h * slope[k] + (3 * t**2 - 2 * t**3) * rows[k + 1] + (t**3 - t**2) * h * slope[k + 1]


def sheet(geo, rows, t, holes=(), step=(45, 26), flips=(1, -1), side=1, r=7, soft=False, beads=()):
    """
    A pressed sheet of the thickness `t` through rows of places, closed all around. It lies on the `side` that `rows × across` points to.
    `holes`: (along, across, radius), counted in rows and in points of a row, such as 1.5, 2.5: midway between them. Each has a drawn-in rim.
    `beads`: ((along, across), (along, across), width, height): a groove from one place to another, away from the sheet's `side` if its height is below 0.
    `r`: how round its bends across are. `soft`: also round from row to row.
    """
    ctrl = np.array(rows, float)
    if holes or beads:
        step = tuple(min(s, max(9, 1.1 * min([h[2] for h in holes] + [0.6 * b[2] for b in beads]))) for s in step)
    split = lambda gaps, s: np.concatenate([np.linspace(k, k + 1, max(1, math.ceil(g / s)) + 1)[:-1] for k, g in enumerate(gaps)] + [[len(gaps)]])
    us = split(np.linalg.norm(np.diff(ctrl, axis=0), axis=2).max(1), min(step[0], 22) if soft else step[0])
    lines, vs = bent(ctrl, step[1], r)
    p = through(lines, us, soft)

    def at(u, v):
        i = min(int(np.searchsorted(us, u, 'right')) - 1, len(us) - 2)
        j = min(int(np.searchsorted(vs, v, 'right')) - 1, len(vs) - 2)
        a, b = (u - us[i]) / (us[i + 1] - us[i]), (v - vs[j]) / (vs[j + 1] - vs[j])
        return (p0[i, j] * (1 - a) + p0[i + 1, j] * a) * (1 - b) + (p0[i, j + 1] * (1 - a) + p0[i + 1, j + 1] * a) * b

    p0 = p.copy()
    if beads:
        out = np.zeros_like(p)
        face = np.cross(p[1:, 1:] - p[:-1, :-1], p[1:, :-1] - p[:-1, 1:])
        for a, b in ((0, 0), (0, 1), (1, 0), (1, 1)):
            out[a : p.shape[0] - 1 + a, b : p.shape[1] - 1 + b] += face
        out /= np.maximum(np.linalg.norm(out, axis=2), 1e-9)[..., None]
        high = np.zeros(p.shape[:2])
        for a, b, wide, h in beads:
            a, b = at(*a), at(*b)
            s = np.clip(((p - a) @ (b - a)) / max(1e-9, (b - a) @ (b - a)), 0, 1)
            far = np.linalg.norm(p - (a + s[..., None] * (b - a)), axis=2)
            f = np.clip((wide / 2 - far) / (0.32 * wide), 0, 1)
            one = h * f * f * (3 - 2 * f)
            high = np.where(np.abs(one) > np.abs(high), one, high)
        p = p + out * (high * side)[..., None]
    n, m = p.shape[:2]
    gone = np.zeros((n - 1, m - 1), bool)
    middle = (p[:-1, :-1] + p[1:, 1:] + p[1:, :-1] + p[:-1, 1:]) / 4
    for u, v, r in holes:
        c = at(u, v)
        mine = np.linalg.norm(middle - c, axis=2) < r + 0.15 * step[1]
        gone |= mine
        rim = np.zeros((n, m), bool)
        for a, b in ((0, 0), (0, 1), (1, 0), (1, 1)):
            rim[a : n - 1 + a, b : m - 1 + b] |= mine
        way = p - c
        far = np.maximum(np.linalg.norm(way, axis=2), 1e-3)
        p = np.where(rim[..., None], c + way / far[..., None] * r, p)
    # Normals by area, so that a bend's edge moves out along its middle.
    normal = np.zeros_like(p)
    face = np.cross(p[1:, 1:] - p[:-1, :-1], p[1:, :-1] - p[:-1, 1:])
    face /= np.maximum(np.linalg.norm(face, axis=2), 1e-9)[..., None]
    for a, b in ((0, 0), (0, 1), (1, 0), (1, 1)):
        normal[a : n - 1 + a, b : m - 1 + b] += face
    size_ = np.linalg.norm(normal, axis=2)
    normal /= np.maximum(size_, 1e-9)[..., None]
    # In a bend the two sheets' faces stay `t` apart.
    more = np.clip(np.where(size_ > 0, 4 / np.maximum(size_, 1e-9), 1), 1, 1.5)
    more[[0, -1]] = 1
    more[:, [0, -1]] = 1
    q = p + normal * (t * side * more)[..., None]
    index = lambda i, j: i * m + j
    faces, edges = [], set()
    for i in range(n - 1):
        for j in range(m - 1):
            if not gone[i, j]:
                f = (index(i, j), index(i, j + 1), index(i + 1, j + 1), index(i + 1, j))
                faces.append(f)
                edges |= set(zip(f, f[1:] + f[:1]))
    k = n * m
    rims = [(b, a, a + k, b + k) for a, b in edges if (b, a) not in edges]
    all_ = [*faces, *(tuple(v + k for v in f[::-1]) for f in faces), *rims]
    used = sorted({v for f in all_ for v in f})
    to = {v: i for i, v in enumerate(used)}
    points = np.vstack([p.reshape(-1, 3), q.reshape(-1, 3)])[used]
    for flip in flips:
        # `faces` look away from the second side, seen in the car's axes; the kit's frame keeps that, and a mirror turns it round.
        way = -side * flip
        geo.add([car(v * [flip, 1, 1]) for v in points], [tuple(to[v] for v in f[::way]) for f in all_], PAINT, sharp=35)


def hat(geo, path, across, up, wide, high, t, flange=16, holes=(), slope=8, flips=(1, -1), **more):
    """A channel with two flanges: `path` along the middle of its open side, `across` it, `up` toward its closed face. `wide` and `high` may differ per place."""
    across, up = np.array(across, float), np.array(up, float)
    n = len(path)
    wide, high = np.broadcast_to(wide, n), np.broadcast_to(high, n)
    rows = [[np.array(p, float) + across * a + up * b for a, b in ((-w / 2 - flange, 0), (-w / 2, 0), (-w / 2 + slope, h), (w / 2 - slope, h), (w / 2, 0), (w / 2 + flange, 0))] for p, w, h in zip(path, wide, high)]
    sheet(geo, rows, t, holes, flips=flips, **more)


# ---------------------------------------------------------------- Sides

def sills(geo):
    """
    The box below the doors: an inner channel, a reinforcement behind the side's outer panel, and walls across it at the pillars. All meet at
    the edge that the door's seal sits on, and at the one below, where a jack lifts. In its lowest face are the drains.
    """
    zs = (985, 866, 850, 500, 250, 0, -95, -205, -500, -740, -960)
    # Lower at the center pillar's foot, which has its foam there.
    edge = lambda z: 331 if z in (-95, -205) else 340 if z > 860 else 343
    # In front it meets the front pillar's wall, which stands further out.
    out = lambda x, y, z: x + (13 if z > 860 and y > 315 else 0)
    inner = [(745, 343), (743, 319), (704, 313), (700, 300), (702, 232), (712, 224), (757, 221), (761, 203)]
    outer = [(747, 343), (748, 320), (760, 306), (781, 288), (783, 262), (771, 236), (764, 226), (763, 203)]
    # At its rear end the wheel's house takes the upper outer edge.
    sheet(geo, [[(out(x, y, z), min(y, edge(z)), z) for x, y in inner] for z in zs], T['sill'] - 0.2, [(k + 0.5, 4.5, 9) for k in range(10)] + [(k + 0.5, 5.5, 8) for k in range(10)], side=1, beads=[((k + 0.15, 3.5), (k + 0.85, 3.5), 30, -5) for k in range(10)])
    sheet(geo, [[(out(x, y, z), min(y, edge(z)), z) for x, y in outer] for z in zs], T['sill'], [(k + 0.5, 3.5, 9) for k in range(10)], side=-1)
    for z in (800, 600, 330, 40, -150, -420, -700):
        # Its edges fold over, where it's welded in.
        face = [(706, 236), (706, 306), (746, 312), (777, 286), (778, 264), (767, 240)]
        middle = np.mean(face, axis=0)
        rows = [[(x, y, z + d) for x, y in face + face[:1]] for d in (-11, 0)] + [[(*(middle + (np.array(q) - middle) * 0.3), z) for q in face + face[:1]]]
        sheet(geo, rows, T['second'], side=1, r=3)


def U(z):
    """Where along the side's skin a place `z` to the front is. The skin counts from the nose to the rear."""
    return ring.onto(np.stack([np.full(np.size(z), 850.0), np.zeros(np.size(z)), np.ravel(z)], 1))[:, 0].reshape(np.shape(z))


def flange_line(line, zs, inset, deep):
    """Places on the edge of an opening's frame: `inset` mm into the opening from `line`, `deep` mm behind the skin, at each z."""
    line = line[np.argsort(line[:, 0])]
    out = []
    for u in U(np.array(zs, float)):
        y = np.interp(u, *line.T)
        slope = (np.interp(u + 20, *line.T) - np.interp(u - 20, *line.T)) / 40
        uv = np.array([[u, y]]) + inset * np.array([[slope, -1]]) / math.hypot(slope, 1)
        p, n, *_ = ring(uv)
        out.append((p - n * deep)[0])
    return np.array(out)


def roof_rails(geo):
    """The tube above the doors, from the front pillar's foot to the rear pillar: an inner sheet, and a reinforcement between it and the skin."""
    zs = np.array([1010, 930, 850, 760, 660, 560, 450, 330, 200, 60, -80, -220, -360, -520, -680, -840, -980, -1120, -1260, -1400, -1540, -1660])
    pillar = on('pillar-a')
    pillar = pillar[np.argsort(pillar[:, 0])]
    inner, strong = [], []
    rear = lambda z: float(np.clip((-960 - z) / 120, 0, 1))
    for z, low in zip(zs, np.array([flange_line(upper, [z], 30, np.interp(z, [740, 820, 850], [72, 58, 48]))[0] for z in zs])):
        u = float(U(z))
        if u < pillar[-1, 0]:
            top_uv = np.array([[u, np.interp(u, *pillar.T)]])
            p, n, *_ = ring(top_uv + [0, -4])
            top = (p - n * 20)[0]
        else:
            order = np.argsort(DITCH_LINE[:, 2])
            top = np.array([np.interp(z, DITCH_LINE[order, 2], DITCH_LINE[order, k]) for k in (0, 1)] + [z]) + [-3, -17, 0]
        v0 = np.interp(u, *upper[np.argsort(upper[:, 0])].T)
        if rear(z):
            # Above the fixed window the frame is thinner.
            low = low * (1 - rear(z)) + flange_line(upper, [z], 6, 13)[0] * rear(z)
        v1 = ring.onto([top])[0][1]
        skin_ = lambda share, deep: (lambda p, n, *_: (p - n * deep)[0])(*ring(np.array([[u, v0 + (v1 - v0) * share]])))
        a, b = skin_(0.35, 42 - 30 * rear(z)), skin_(0.75, 34 - 20 * rear(z))
        near = 0.6 + 0.36 * rear(z)
        inner.append([low, a * near + (low * 0.65 + top * 0.35) * (1 - near), b * near + (low * 0.25 + top * 0.75) * (1 - near), top])
        if z > -1000:
            strong.append([flange_line(upper, [z], 27, np.interp(z, [740, 820, 850], [64, 54, 44]))[0], skin_(0.12, 30), skin_(0.4, 15), skin_(0.8, 13), top + [2, 3, 0]])
    sheet(geo, inner, T['inner'] + 0.2, [(k + 0.5, 1.5, 11) for k in range(4, 17, 2)], side=1)
    sheet(geo, strong, 1.2, [(k + 0.5, 2.5, 9) for k in range(5, 16, 3)], side=1)


def center_pillars(geo):
    """Between the doors: the inner sheet, and a channel of very strong steel in the box that the doors' frames make."""
    line = on('door-mid', back=True)
    line = line[np.argsort(line[:, 1])]
    ys = np.array([330, 400, 480, 560, 660, 760, 860, 950, 1030])
    mid = [np.array([np.interp(y, line[:, 1], line[:, 0]), y]) for y in ys]
    mid = np.array(mid + [mid[-1] + (np.array(B_TOP) - [0, 20] - mid[-1]) * t for t in (0.33, 0.66, 1)])
    inner, strong = [], []
    for uv in mid:
        f = float(pillar_face(uv[None])[0])
        spot = lambda d, deep: (lambda p, n, *_: (p - n * deep)[0])(*ring(uv[None] - [d, 0]))
        inner.append([spot(30, 69 + f), spot(12, 66 + 0.8 * f), spot(-12, 60 + 0.45 * f), spot(-30, 69)])
        strong.append([spot(22, 62 + 0.6 * f), spot(16, 60 + 0.25 * f), spot(-4, 60 + 0.1 * f), spot(-10, 74 + 0.2 * f)])
    sheet(geo, inner, T['pillar'] - 0.4, [(2.5, 1.5, 13), (6.1, 2.6, 14), (8.5, 1.5, 10)], side=1)
    # The switch of the courtesy light goes through both sheets.
    sheet(geo, strong, T['pillar'], [(6.1, 1.5, 16)], side=1)


TIRE_ROOM = size([(705, 1002), (612, 1004), (583, 1018), (543, 1048), (510, 1078), (476, 1105)], 'guessed', 'where the floor and the wall beside the feet end: 6 to 10 mm outside of the tire at full lock, whose way the suspension’s model gives')


def front_pillars(geo):
    """From the sill to the windshield: the inner sheet beside the feet, which closes the box behind the front hinges, and the wall to the wheel's arch."""
    ys = (232, 330, 420, 480, 540, 610, 700, 780, 880, 935)
    x = lambda y: float(np.interp(y, [232, 480, 700, 800, 935], [757, 757, 752, 742, 728]))
    # Beside the feet it makes room for the tire at full lock, and above that it goes straight on.
    share = lambda y: float(np.interp(y, [420, 580], [1, 0]))
    high = np.array([(700, 1022), (676, 1024), (656, 1025), (640, 1026), (634, 1060), (628, 1104)], float)
    rows = [[(x(y), y, 874), (x(y), y, 880), (x(y), y, 1000), *((*(high[k] + (np.array(TIRE_ROOM[k]) - high[k]) * share(y)),) for k in range(6))] for y in ys]
    rows = [[p if len(p) == 3 else (p[0], y, p[1]) for p in row] for row, y in zip(rows, ys)]
    sheet(geo, rows, T['wall'] + 0.2, [(5.5, 1.5, 24), (7.2, 1.5, 24)], side=1, r=14, beads=[((1.2, 5.5), (3.2, 5.5), 24, -4)])
    # The channel that takes a crash's load from the fender's apron to the door's belt line.
    zs = (965, 1090, 1220, 1360)
    sheet(geo, [[(698, 930, z), (722, 930, z), (731, 921, z), (729, 876, z), (720, 868, z), (698, 868, z)] for z in zs], 1.2, [(0.5, 2.5, 12), (1.5, 2.5, 12)], side=-1)


def feet(geo):
    """What makes the pillars' feet and heads wide, and the channels that carry the doors' hinges and close the rear pillars."""
    # Behind the front hinges.
    ys = (300, 420, 560, 700, 840, 960)
    d = lambda y: float(np.interp(y, [300, 560, 840, 960], [0, 0, -4, -22]))
    sheet(geo, [[(758 + d(y), y, 870), (772 + d(y), y, 875), (772 + d(y), y, 908), (759 + d(y), y, 920), (759 + d(y), y, 944)] for y in ys], T['pillar'], [(0.5, 1.5, 14), (2.5, 1.5, 14)], side=1)
    # The center pillar stands on the sill with a wide foot.
    sheet(geo, [[(705, 312, z), (706, 330, z), (710, 331 + 24 * k, z)] for z, k in ((60, 0.02), (-20, 0.12), (-70, 0.55), (-100, 1), (-160, 1), (-200, 0.55), (-250, 0.12), (-330, 0.02))], T['pillar'] - 0.4, side=1)
    # Along the rear door's rear edge, from the wheel's house to the roof.
    line = on('door-rear')
    line = line[np.argsort(line[:, 1])]
    rows = []
    for y in (None, 780, 860, 940, 1020, 1090, 1122, 1146):
        # Its lowest edge stands on the wheel's house.
        arch = lambda d: 324 + math.sqrt(375**2 - (-1163 - d + 1390) ** 2)
        u = float(np.interp(y or 690, line[:, 1], line[:, 0]))
        spot = lambda d, deep: (lambda p, n, *_: (p - n * deep)[0])(*ring(np.array([[u + d, y or arch(d)]], float)))
        # From the edge that the door's seal sits on, so that what runs in at the window's corner stays in the pillar.
        rows.append([spot(-28, 76), spot(33, 72), spot(44, 60), spot(100, 54), spot(112, 40), spot(128, 38)])
    # No holes: this one keeps the cabin dry.
    sheet(geo, rows, 1.0, side=1, beads=[((1.2, 2.5), (2.8, 2.5), 26, -4), ((3.2, 2.5), (4.8, 2.5), 26, -4)])
    # Its foot, down to the sill's end and back to the wheel's house: what runs down inside the pillar stays outside of the cabin.
    rows = []
    for y in (404, 440, 490, 550, 620, 690, 724):
        u = float(np.interp(y, line[:, 1], line[:, 0]))
        back = float(U(-1390 + math.sqrt(max(0, 368**2 - (y - 326) ** 2)))) - u
        spot = lambda d, deep: (lambda p, n, *_: (p - n * deep)[0])(*ring(np.array([[u + d, y]], float)))
        rows.append([spot(-28, 76), spot(20, 74), spot(34 + (back - 34) * 0.5, 74), spot(max(back, 44) + 8, 74)])
    sheet(geo, rows, 1.0, side=1, soft=True)


# The lines along the tailgate opening's frame, which build.py's `openings` leaves here.
FRAME = []
# The gutter below the roof's end: its rear edge on the frame, its bottom, and the foot of its front wall. Left half, from the middle out.
GUTTER = []


def strut_channels(geo):
    """
    The panel behind the tail lamp (61031 and 61032), one sheet with the front wall of the channel for the tailgate's gas strut above it: from the frame of the
    tailgate's opening out to the skin. It keeps rain from the roof's end out of the cabin. Beside the channel it comes back to the lamp, whose seal and nuts it holds, with
    an opening for the bulbs' sockets. Its lines are shared: assemblies/lamps/tail_shape.py.
    """
    given = np.array(((694, 740, -2075), (690, 780, -2074), (676, 820, -2072), (664, 850, -2069), (642, 880, -2069), (610, 912, -2060), (598, 950, -2040), (590, 992, -2010), (582, 1040, -1975), (575, 1090, -1905), (565, 1141, -1841), (561, 1183, -1807), (550, 1232, -1766), (528, 1270, -1737), (486, 1300, -1724), (477, 1334, -1748), (462, 1375, -1757), (446, 1416, -1757), (446, 1486, -1757)), float)
    # Close together where the frame bends (its edge jumps forward by 60 mm around y 985), and wherever the lamp's back does.
    ys = sorted({*given[:, 1], *((given[1:, 1] + given[:-1, 1]) / 2)[given[:-1, 1] < 1300], *np.arange(955.0, 1050.0, 4.0), 1060.0, 1110.0, 1150.0, 1200.0})
    rows = []
    for a in (np.array([np.interp(y, given[:, 1], given[:, k]) for k in range(3)]) for y in ys):
        y = a[1]
        # The channel's front wall.
        z = a[2] + float(np.interp(y, [992, 1060, 1185, 1230], [0, 42, 40, 0]))
        u = float(U(z))
        for _ in range(4):
            # The skin leans, so its place at that height is further in front.
            u += float(ring(np.array([[u, min(y, 1500)]], float))[0][0][2]) - z
        out = lambda deep: (lambda p, n, *_: (p - n * deep)[0])(*ring(np.array([[u, min(y, 1500)]], float)))
        # From the frame's edge, wherever that is farthest in front at this height.
        near = [p + (q - p) * (y - p[1]) / (q[1] - p[1]) for line in FRAME for p, q in zip(line[:-1], line[1:]) if p[0] > 400 and min(p[1], q[1]) <= y < max(p[1], q[1])]
        low = [q for q in near if q[0] > 565] if y < 1030 else near
        edge = max(low, key=lambda q: q[2]) + [0, 0, 0.6] if low and y < 1300 else a
        a, b = np.array([a[0], y, z]), out(3.6)
        if y < 1225:
            (x0, near_), (x1, _), (xc, zc), (x2, front) = tail.panel_line(max(y, 760))
            # Under the lamp the frame's edge and this panel are welded to each other.
            x0 = max(x0, edge[0] + 6)
            if y < 1034:
                step = [edge + (np.array([x0, y, near_]) - edge) * t for t in (0.3, 0.6)]
            else:
                step = [a, np.array([606.0, y, z])]
            rows.append([edge, *step, np.array([x0, y, near_]), np.array([x1, y, near_]), np.array([xc, y, zc]), np.array([x2, y, front]), np.array([x2 - 1, y, front + 14])])
        else:
            rows.append([edge, a, a + (b - a) * 0.15 + [0, 0, 0.6 * (b - a)[2]], a + (b - a) * 0.4 + [0, 0, 0.5 * (b - a)[2] + 6], a + (b - a) * 0.6 + [0, 0, 0.4 * (b - a)[2] + 5], a + (b - a) * 0.8 + [0, 0, 0.2 * (b - a)[2] + 3], b, out(3.2) + [0, 0, 14]])
    from kit import carve, circle, frame, slab
    from mathutils import Matrix, Vector
    one = Geo_()
    sheet(one, rows, T['inner'], flips=(1,), side=1, r=0)
    tall = math.hypot(1, tail.SLOPE)
    place = frame(car(tail.on_flat(0, 0, tail.FOAM - 15)[0]), car((1, 0, 0)), car((0, 1, tail.SLOPE)))
    cuts = [slab(Geo_(), PAINT, [Vector((x, y * tall)) for x, y in tail.opening(3)], 30, place, bevel=0)]
    for x, y in tail.STUDS:
        cuts.append(slab(Geo_(), PAINT, circle(0, 0, 3.6, 14), 24, frame(car((x, y, float(tail.flat(y)) + tail.FOAM - 12)), car((1, 0, 0)), car((0, 1, 0))), bevel=0))
    both = carve(Geo_(), PAINT, [one], cuts, sharp=35)
    for hand in (1, -1):
        geo.put(both, Matrix.Scale(hand, 4, (0, 1, 0)))
    # Its inner corner, between the roof's gutter and the opening's frame. Its upper edge lies on the gutter wherever that runs: with numbers of its own it stood
    # 5 to 20 mm below after the roof moved, and what ran to the gutter's end came back into the cabin over the headlining.
    top = [(lambda q: (446.0, float(q[1]), float(q[2])))([np.interp(446, line[:, 0], line[:, k]) for k in range(3)]) for line in GUTTER[::-1]]
    sheet(geo, [top, [(462, 1375, -1757), (452, 1372, -1806), (446, 1378, -1868)], [(477, 1334, -1748), (462, 1340, -1800), (452, 1338, -1846)]], T['inner'], side=1, r=0)


def dash_beam(geo):
    """Across the wall to the engine, on its front side: it ties the two rails together."""
    for a, b in ((-640, -232), (440, 640)):
        xs = np.linspace(a, b, 5)
        sheet(geo, [[(x, y, z) for y, z in ((600, 1110), (614, 1110), (618, 1128), (672, 1128), (676, 1110), (690, 1110))] for x in xs], 1.4, flips=(1,), side=1)


def towers(geo, rows):
    """Around the front springs: thick, since each carries a corner of the car."""
    sheet(geo, rows, T['tower'], side=-1, r=2, beads=[((1.1, v), (1.85, v), 26, 4) for v in (1.5, 4.5, 25.5, 28.5, 31.5)])


def quarters(geo):
    """The inner sheet behind the rear doors: from the wheel house up to the window, and beside the tailgate up to the roof."""
    rear_door = on('door-rear')
    rear_door = rear_door[np.argsort(rear_door[:, 1])]
    front = lambda y: float(np.interp(y, rear_door[:, 1], rear_door[:, 0])) + 33
    window = lower[np.argsort(lower[:, 0])]
    sill = lambda u: float(np.interp(u, *window.T)) - 1
    end = window[-1]
    top = [[u, sill(u)] for u in np.linspace(front(1130) + 6, end[0] - 25, 12)]
    at_ = lambda z, y: [float(U(z)), y]
    # Below, it stands on the wheel's house.
    arch = lambda z: 324 + math.sqrt(375**2 - (z + 1390) ** 2)
    outline = np.array([[front(y), y] for y in (680, 800, 900, 1000, 1100)] + top + [[end[0] + 6, end[1] - 1], [end[0] + 6, end[1] + 20], at_(-1775, end[1] + 16), at_(-1782, 1200), at_(-1830, 1000), at_(-1840, 940), at_(-1836, 800), at_(-1836, 700), *(at_(z, arch(z)) for z in np.linspace(-1690, -1210, 13))])
    depth = Along(lambda uv: -8 * np.clip((uv[:, 1] - 1160) / 60, 0, 1))
    both = []
    for hand in (1, -1):
        holes = [oval(-1385, 965, 52, 70), oval(-1520, 1040, 40, 44), oval(-1740, 830, 44, 40), oval(-1300, 800, 34, 30)]
        if hand > 0:
            # The filler's pipe goes in at the fuel flap.
            holes += [oval(-1598, 862, 84, 84), oval(-1750, 953, 34, 30)]
        one = Geo_()
        relief(one, ring, PAINT, outline, Relief(34, depth), T['quarter'], holes=holes, grid=30, corner=18, step=18)
        both.append((one, hand))
    from mathutils import Matrix
    for one, hand in both:
        geo.put(one, Matrix.Scale(-1, 4, (0, 1, 0)) if hand < 0 else Matrix.Identity(4))


def Geo_():
    from kit import Geo
    return Geo()


def oval(z, y, a, b, n=28):
    return np.array([[float(U(z)) + a * math.cos(t), y + b * math.sin(t)] for t in np.linspace(0, 2 * math.pi, n, endpoint=False)])


# ---------------------------------------------------------------- Roof

def roof_bows(geo):
    """Channels across, glued to the roof: the windshield's upper frame, five bows, and the frame above the tailgate."""
    order = np.argsort(DITCH_LINE[:, 2])
    half = lambda z: float(np.interp(z, DITCH_LINE[order, 2], DITCH_LINE[order, 0])) - 14
    for z, wide, high, t in ((-60, 74, 13, T['bow']), (-330, 60, 12, T['bow']), (-600, 96, 14, 1.2), (-880, 60, 12, T['bow']), (-1130, 74, 13, T['bow']), (-1420, 60, 12, T['bow']), (-1674, 66, 13, T['bow'])):
        xs = np.linspace(-half(z), half(z), 21)
        rows = []
        for x in xs:
            y = lambda s: float(roof(np.array([[abs(x), z + s]]))[0][0][1]) - 4
            rows.append([(x, y(s) - d, z + s) for s, d in ((-wide / 2 - 14, 0), (-wide / 2, 0), (-wide / 2 + 9, high), (wide / 2 - 9, high), (wide / 2, 0), (wide / 2 + 14, 0))])
        sheet(geo, rows, t, [(k + 0.5, 2.5, 13) for k in (2, 6, 13, 17)], flips=(1,), side=1)
    line = on('windshield-upper', roof)
    line = line[np.argsort(line[:, 0])]
    rows = []
    for x in np.linspace(-line[-1, 0] + 12, line[-1, 0] - 12, 21):
        z = float(np.interp(abs(x), *line.T))
        y = lambda s: float(roof(np.array([[abs(x), min(z - 2, z + s)]]))[0][0][1])
        # The roof gets narrower toward the rear, and the frame stays between its moldings.
        row = [(x, y(0) - 12, z - 4), (x, y(-22) - 13, z - 24), (x, y(-34) - 25, z - 34), (x, y(-84) - 25, z - 84), (x, y(-96) - 6, z - 96), (x, y(-112) - 5, z - 112)]
        rows.append([(max(-half(c), min(half(c), a)), b, c) for a, b, c in row])
    sheet(geo, rows, T['bow'] + 0.1, [(k + 0.5, 2.5, 14) for k in (3, 7, 12, 16)], flips=(1,), side=-1)


# ---------------------------------------------------------------- Floor and front

def floor_members(geo):
    # Below the seats' rails, from the tunnel to the sill. Low where the air duct and the cable beside the sill pass over them.
    for z in SEATS:
        for hand in (1, -1):
            xs, hs = (212, 316, 330, 610, 628, 698), (9, 9, 72, 72, 12, 12)
            if hand < 0 and z < 0:
                # The blower that cools the hybrid battery stands in a gap of it.
                xs, hs = (212, 316, 330, 394, 404, 578, 588, 610, 628, 698), (9, 9, 72, 72, 5, 5, 72, 72, 12, 12)
            rows = [[(x, 257 + d * h, z + s) for s, d in ((-58, 0), (-42, 0), (-34, 1), (34, 1), (42, 0), (58, 0))] for x, h in zip(xs, hs)]
            sheet(geo, rows, T['cross'], [(2.4, 2.5, 16), (2.6 if len(xs) < 7 else 6.5, 2.5, 16)], flips=(hand,), side=-1)
    # Behind the step: the beam that carries the second row's front feet.
    hat(geo, [(x, 400, -374) for x in (120, 300, 480, 664)], (0, 1, 0), (0, 0, -1), 60, 26, T['cross'], flange=12, holes=[(0.5, 2.5, 13), (2.5, 2.5, 13)], side=-1)
    # What closes the step to a box, in front of the tank.
    hat(geo, [(x, 331, -372) for x in (232, 420, 560, 676)], (0, 1, 0), (0, 0, -1), 54, 17, T['cross'], flange=12, holes=[(0.5, 2.5, 13), (1.5, 2.5, 13)], side=-1)
    # Between the rear rails, behind the axle's arms.
    hat(geo, [(x, 439, -1210) for x in np.linspace(-505, 505, 9)], (0, 0, 1), (0, -1, 0), 48, 30, T['cross'], flange=10, flips=(1,), holes=[(k + 0.5, 2.5, 17) for k in range(0, 8, 2)], side=-1)
    # Across behind the tank.
    hat(geo, [(x, 439, -985) for x in np.linspace(-560, 560, 9)], (0, 0, 1), (0, -1, 0), 74, 23, T['cross'], flips=(1,), holes=[(k + 0.5, 2.5, 15) for k in (1, 3, 4, 6)], side=-1)
    # The rear rails begin beside the sill, below the edge of the high floor.
    path = [((652, 438, -440), 50), ((650, 438, -640), 62), ((634, 438, -780), 62), ((612, 438, -880), 60)]
    hat(geo, [p for p, _ in path], (1, 0, 0), (0, -1, 0), 54, [h for _, h in path], T['rear rail'], flange=12, holes=[(0.5, 2.5, 13), (1.5, 2.5, 13)], side=1, soft=True)
    # A second layer in them, over the axle's arms and under the springs' seats.
    path = [((612, 436, -870), 54, 55), ((585, 436, -1000), 60, 55), ((555, 436, -1120), 62, 45), ((552, 436, -1180), 62, 35)]
    hat(geo, [p for p, *_ in path], (1, 0, 0), (0, -1, 0), [w for _, w, _ in path], [h for *_, h in path], T['second'], flange=4, side=1, r=5)
    # The rear rails: from the sill's end in and up over the springs, and on to the bumper.
    path = [((612, 438, -880), 70, 60), ((585, 438, -1000), 76, 60), ((555, 438, -1120), 78, 50), ((552, 438, -1190), 78, 40)]
    hat(geo, [p for p, *_ in path], (1, 0, 0), (0, -1, 0), [w for _, w, _ in path], [h for *_, h in path], T['rear rail'], holes=[(1.5, 2.5, 15)], side=1)
    path = [((548, 470, -1225), 76, 48), ((548, 474, -1300), 76, 48), ((548, 474, -1412), 76, 48)]
    hat(geo, [p for p, *_ in path], (1, 0, 0), (0, 1, 0), [w for _, w, _ in path], [h for *_, h in path], T['rear rail'], holes=[(1.5, 2.5, 15)], side=-1)
    hat(geo, [(534, 438, z) for z in (-1530, -1680, -1850, -2040)], (1, 0, 0), (0, -1, 0), 76, 34, T['rear rail'], holes=[(k + 0.5, 2.5, 15) for k in range(3)], side=1)


SEATS = size((330, -40), 'guessed', 'cross members under the front seats: at the bolts of their rails')


def rear_wall(geo):
    """Below the tailgate: from the floor to the edge that its seal sits on, in front of the bumper's beam."""
    xs = np.array([0, 150, 300, 442, 455, 560, 620, 690])
    z = lambda x: float(np.interp(x, [0, 442, 455, 700], [-2124, -2122, -2050, -2046]))
    rows = [[(x, 342 if x < 285 else 440, z(x)), (x, 470, z(x)), (x, 550, z(x)), (x, 592, z(x)), (x, 612, z(x) - 34), (x, 652, -2160 if x < 600 else z(x) - 60)] for x in xs]
    both = [[(-x, y, w) for x, y, w in row] for row in rows[:0:-1]] + rows
    sheet(geo, both, T['quarter'], [(2.5, 1.5, 20), (11.5, 1.5, 20), (5.5, 1.5, 24), (8.5, 1.5, 24)], flips=(1,), side=1)


def rear_bar(geo):
    """Across the rear wall, on its inner side: what the tailgate's lock is bolted to."""
    xs = np.linspace(-436, 436, 9)
    sheet(geo, [[(x, y, -2122 + d) for y, d in ((500, 0), (514, 0), (520, 8), (574, 8), (580, 0), (591, 0))] for x in xs], T['cross'], [(k + 0.5, 2.5, 13) for k in range(0, 8, 2)], flips=(1,), side=-1, r=4)


def cowl(geo):
    """The gutter's wall below the windshield, from the dashboard's wall up to the edge that the glass is glued on."""
    xs = (0, 70, 140, 210, 285, 303, 370, 433, 451, 520, 590, 640, 690)
    both = []
    for x in (*(-x for x in xs[:0:-1]), *xs):
        z, y = (float(np.interp(abs(x), [0, 300, 560, 620, 690], v)) for v in ([1273, 1261, 1202, 1184, 1158], [22, 18, 22, 30, 30]))
        # As far below the glass as the glue and the rubber are thick.
        y = windshield_foot(min(abs(x), 655))[0] - y
        low = float(np.interp(abs(x), [0, 440, 560, 690], [880, 880, 905, 915]))
        # Behind the brake pedal the wall below stands further in front.
        pedal = 300 < x < 436
        foot = [(x, 871, 1196), (x, 884, 1190), (x, 908, 1172)] if pedal else [(x, 868, 1106), (x, 882, 1110), (x, low + 4, 1137)]
        both.append([*foot, (x, 962, min(1156 if pedal else 1164, z - 36)), (x, y - 22, z - 44), (x, y - 5, z - 22), (x, y - 6, z + 6)])
    sheet(geo, both, T['wall'], flips=(1,), side=1)


#            z,   middle, low, high, half
RAIL = size(((1990, 480, 440, 506, 26), (1884, 484, 434, 476, 25), (1852, 516, 468, 502, 22), (1812, 518, 470, 512, 23), (1690, 511, 486, 541, 26), (1650, 509, 488, 572, 29), (1550, 506, 482, 566, 28), (1460, 477, 424, 482, 25), (1320, 477, 416, 470, 25), (1240, 470, 416, 480, 24), (1190, 458, 408, 460, 21), (1160, 453, 394, 460, 20), (1130, 447, 372, 540, 24), (1112, 446, 334, 540, 26)), 'guessed',
            'front rails: their middle, lower and upper face, and half their width, between transaxle, mounts, and the tire at full lock')


def front_rails(geo):
    """Beside the engine: a closed box from the bumper's beam to the wall, with a plate at its front end, and a second and third layer inside."""
    beads = [((k + 0.1, 2.5), (k + 0.9, 2.5), 16, -3) for k in (4, 7, 8)]
    # The inner part is a channel, whose two flanges stand up and down.
    sheet(geo, [[(m - h, up + 13, z), (m - h, up, z), (m - h, (low + up) / 2, z), (m - h, low, z), (m - h, low - 13, z)] for z, m, low, up, h in RAIL], T['rail'], [(k + 0.5, 1.5, 9) for k in (0, 2, 5, 7, 9)], side=1, soft=True)
    sheet(geo, [[(m - h + 2, up + 13, z), (m - h + 2, up, z), (m + h, up - 6, z), (m + h, low + 6, z), (m - h + 2, low, z), (m - h + 2, low - 13, z)] for z, m, low, up, h in RAIL], T['rail'] - 0.2, [(k + 0.5, 2.5, 11) for k in (1, 3, 5, 9)], side=-1, soft=True, beads=beads)
    # Inside, where the engine's mounts and the subframe hang on it, and along its rear, down to the floor.
    sheet(geo, [[(m - h + 18, up - 4, z), (m - h + 5, up - 6, z), (m - h + 5, low + 6, z), (m - h + 18, low + 4, z)] for z, m, low, up, h in RAIL[2:9]], T['gusset'], side=-1, soft=True, r=5)
    sheet(geo, [[(m - h + 8, up - 9, z), (m + h - 4, up - 11, z), (m + h - 4, low + 11, z), (m - h + 8, low + 9, z)] for z, m, low, up, h in RAIL[7:]], T['gusset'], side=-1, soft=True, r=5)
    # Walls across it.
    for k in (2, 5, 8, 10):
        z, m, low, up, h = RAIL[k]
        sheet(geo, [[(m - h + 9, y, z + d), (m, y, z + d), (m + h - 7, y, z + d)] for y, d in ((low + 12, 9), (low + 12, 0), (up - 13, 0), (up - 13, 9))], T['second'], side=1, r=4)
    # The plate that the bumper's beam is bolted to: it goes up and down beyond the rail, with its edges folded to the rear.
    face = [(434, 414), (434, 498), (446, 506), (520, 506), (530, 498), (530, 414), (520, 406), (446, 406)]
    middle = np.array([482, 473])
    ringed = lambda k, z: [(*(middle + (np.array(q) - middle) * k), z) for q in face + face[:1]]
    sheet(geo, [ringed(1.0, 1976), ringed(1.0, 1992), ringed(0.55, 1992), ringed(0.3, 1992)], T['plate'], side=1, r=0)


def rail_feet(geo):
    """Behind the front rails: they go on below the feet's slope and the floor, and a box ties each to the sill."""
    floor_ = lambda z: float(np.interp(z, [900, 1000, 1112], [253.6, 289, 334]))
    path = [(1106, 456, 30), (1060, 455, 32), (1000, 454, 30), (940, 454, 24), (900, 455, 19), (700, 455, 19), (500, 455, 19), (300, 455, 19), (100, 455, 19), (-100, 455, 19), (-340, 455, 19)]
    rows = lambda more, r: [[(x + dx * w, floor_(z) + dy * (h - more) - (0 if dy else 0), z) for dx, dy in ((-1.5, 0), (-1, 0), (-0.86, -1), (0.86, -1), (1, 0), (1.5, 0))] for z, x, h in path[r] for w in [26 if z > 960 else 42 - more]]
    sheet(geo, rows(0, slice(0, 11)), T['rear rail'], [(k + 0.5, 2.5, 12) for k in (4, 5, 6, 7, 8, 9)], side=1, soft=True)
    # The second layer in it, as far as the first cross member.
    sheet(geo, [[(x + dx * w, floor_(z) - 2.5 + dy * (h - 5), z) for dx, dy in ((-1, 0), (-0.86, -1), (0.86, -1), (1, 0))] for z, x, h in path[:7] for w in [22 if z > 960 else 38]], T['second'], side=1, soft=True, r=5)
    # The torque box: from there out to the sill, below the feet.
    xs = (482, 520, 610, 696)
    sheet(geo, [[(x, floor_(z) - d, z) for z, d in ((984, 0), (970, 0), (962, 32), (884, 15), (876, 0), (862, 0))] for x in xs], T['sill'], [(1.5, 2.5, 14)], side=1, beads=[((0.3, 2.5), (1.1, 2.5), 26, -4)])
    # Where the seats' cross members meet it.
    for z in SEATS:
        sheet(geo, [[(x, 253.6 - d, z + s) for s, d in ((-40, 0), (-28, 0), (-22, 14), (22, 14), (28, 0), (40, 0))] for x in (516, 600, 696)], T['cross'], side=-1, r=5)


def aprons(geo):
    """Beside the engine, from the rail out and up to the member that carries the fender, in front of the spring's tower and behind it."""
    zs = np.array([r[0] for r in RAIL])[::-1]
    at = lambda z, k: float(np.interp(z, zs, np.array([r[k] for r in RAIL])[::-1]))
    foot = lambda z: 326 + math.sqrt(max(0.0, 388**2 - (z - 1390) ** 2)) if abs(z - 1390) < 388 else 326
    for one in ((1764, 1730, 1690, 1640, 1590, 1540, 1510, 1494), (1228, 1200, 1170, 1145, 1126)):
        rows = []
        for z in one:
            side, up = at(z, 1) + at(z, 4), at(z, 3)
            top = float(np.interp(z, [1240, 1375, 1440, 1790], [935, 925, 727, 726]))
            shoulder = max(up + 42, foot(z) - (22 if z > 1390 else 16))
            rows.append([(side + 2.5, up - 34, z), (side + 2.5, up + 2, z), (side + 2.5 + (664 - side) * 0.5, up + (shoulder - up) * 0.55, z), (APRON - 14, shoulder, z), (APRON, min(top - 14, shoulder + 16), z), (APRON, top - 3, z), (APRON + 5, top, z), (694, top, z)])
        far = len(one) - 1
        sheet(geo, rows, T['apron'], [(1.5, 2.5, 20), (far - 1.5, 2.5, 16)], side=-1, soft=True, r=12, beads=[((0.4 + k, 2.2), (0.4 + k, 3.0), 24, 5) for k in range(far) if k % 2 == 0])
    # The part above the wheel, outside of the tower.
    sheet(geo, [[(APRON, 716 if abs(z - 1390) < 70 else foot(z) + 2, z), (APRON, top - 3, z), (APRON + 5, top, z), (694, top, z)] for z, top in ((1470, 727), (1440, 727), (1425, 752), (1400, 838), (1380, 922), (1350, 925), (1290, 930), (1220, 935))], T['apron'], side=-1, soft=True, r=5)
    # Up to the wall and over the pillar's top, so that what runs off the cowl stays outside.
    sheet(geo, [[(APRON, 610, z), (APRON, 932, z), (APRON + 5, 935, z), (729, 936, z)] for z in (1134, 1118, 1105)], T['apron'], side=-1, r=4)
    sheet(geo, [[(x, 936.5, z) for x in (628, 680, 729)] for z in (1106, 1060, 1012)], T['apron'], side=-1, r=0)
    # From the cowl's end back to the door's frame: the pillar's front side, up to the windshield's corner.
    end = lambda y: float(np.interp(y, [930, 962, 1037, 1054], [1133, 1122, 1115, 1136]))
    sheet(geo, [[(738, y, 928), (737, y, 960), (733, y, 1010), (727, y, 1080), (710, y, end(y) - 4), (688, y, end(y) + 1)] for y in (932, 962, 1000, 1037, 1068)], T['second'], [(1.5, 2.5, 11)], side=-1, r=14)
    # The channel outside that carries the fender, low beside the engine and high behind the lamp.
    path = ((1790, 700, 727), (1640, 700, 727), (1500, 706, 727), (1440, 708, 730), (1420, 726, 768), (1398, 776, 842), (1376, 846, 918), (1356, 868, 929))
    sheet(geo, [[(678.5, up, z), (704, up, z), (711, up - 7, z), (709, low + 6, z), (702, low, z), (678.5, low, z)] for z, low, up in path], T['second'], [(0.5, 2.5, 6)], side=-1, soft=True, r=5)
    # Plates between rail and tower, in front of the spring and behind it.
    for z, way in ((1455, 1), (1229, -1)):
        side, up = at(z, 1), at(z, 3)
        # The harness and the pump's bracket pass inside of the rear one.
        x0, x1 = (side - 16, side + 24) if way > 0 else (side + 49, side + 67)
        sheet(geo, [[(x0 - 4, y, z - 8 * way), (x0, y, z), (x1, y, z), (x1 + 6, y, z - 8 * way)] for y in (up - (30 if way > 0 else 4), up + 30, up + 130, 721)], T['gusset'], [(1.5, 1.5, 9)], side=way, r=4)


APRON = size(676, 'guessed', 'aprons beside the engine: outside of the fuse box’s foot and the coolant tank, which reach 665 mm from the middle')


def corners(geo):
    """Behind the rear wheels: the floor goes out and up to the side, which makes the wells for the 12 V battery and for small things."""
    # The 12 V battery's gas hose goes out through the rearmost hole.
    rows = [[(559, 441, z), (650, 441, z), (out - 18, 446, z), (out - 3, 476, z), (out, 600, z), (out + 6, 726, z)] for z, out in ((-1772, 782), (-1850, 782), (-1940, 780), (-2046, 770))]
    sheet(geo, rows, T['quarter'], [(0.5, 1.5, 14), (1.5, 1.5, 14), (2.55, 1.46, 17)], side=1)


def pillars_behind(geo):
    """Beside the third row: the sheets between the side's skin and its inner one, in front of the fixed window and behind it, up to the roof."""
    window = lower[np.argsort(lower[:, 0])]
    rear = on('door-rear')
    rear = rear[np.argsort(rear[:, 1])]
    edge = lambda y: float(np.interp(y, rear[:, 1], rear[:, 0]))
    from mathutils import Matrix
    end = window[-1]
    for outline, deep, t in (
        # From the wheel's house up to the window, behind the rear door.
        ([[edge(y) + 50, y] for y in (740, 830, 920, 1010, 1090)] + [[edge(1090) + 150, 1100], [edge(1000) + 170, 980], [edge(900) + 220, 860], [edge(760) + 300, 760]], 22, T['second']),
        # From the window's rear corner down beside the tail lamp.
        ([[end[0] - 150, end[1] - 60], [end[0] - 10, end[1] - 22], [float(U(-1760)), 1150], [float(U(-1770)), 1010], [float(U(-1770)), 960], [float(U(-1700)), 960], [float(U(-1640)), 1040]], 20, T['quarter'])):
        one = Geo_()
        relief(one, ring, PAINT, np.array(outline, float), Relief(deep), t, grid=26, corner=14, step=16)
        geo.put(one, Matrix.Identity(4))
        geo.put(one, Matrix.Scale(-1, 4, (0, 1, 0)))


def members(geo, which=None):
    for one in (sills, roof_rails, center_pillars, front_pillars, feet, strut_channels, dash_beam, quarters, roof_bows, floor_members, rear_wall, corners, cowl, front_rails, rail_feet, aprons, pillars_behind, rear_bar):
        if not which or one.__name__ in which:
            one(geo)
