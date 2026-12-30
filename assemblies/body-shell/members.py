"""
What makes the shell stiff: the inner sheets, reinforcements, rails, cross members, and roof bows, which the outer skin hides. build.py calls
`members(geo)`, and all of it is one welded piece with the rest.

- **Which sheets there are, and how they run**, is off the catalog's drawings of the bare body (sections 5304, 5305, 5503, 5801, 6101, 6104).
  They have no sizes. **Where they stand follows the outer skin, the openings, and what else is in the car**: by eye, ± 20 mm.
- **How thick each is (`T`) is a guess by its kind**, never by its weight.

Places are [left, up, front] in mm from the ground midway between the axles, as in build.py. Rows run along a part, and each row across it.
"""
import math

import numpy as np

from kit import size
from relief import Along, Relief, relief
from shape import *  # noqa: F403
from skin import car, even, moved, rounded
import skin as sk

PAINT = 'paint-car'
T = size({'rail': 1.8, 'rear rail': 1.6, 'sill': 1.4, 'pillar': 1.6, 'inner': 0.8, 'cross': 1.2, 'bow': 0.7, 'wall': 0.8, 'wheel house': 0.8, 'tower': 2.0, 'quarter': 0.7}, 'guessed',
         'sheets of the shell, by what is usual in cars of its size. Known: a Camry’s front rails are welded from 2.0 and 1.7 mm (CIC, July 2011, about Toyota’s CRIB 158)')


def sheet(geo, rows, t, holes=(), step=(45, 26), flips=(1, -1), side=1):
    """
    A bent sheet of the thickness `t` through rows of places, closed all around. It lies on the `side` that `rows × across` points to.
    `holes`: (along, across, radius), counted in rows and in points of a row, such as 1.5, 2.5: midway between them.
    """
    ctrl = np.array(rows, float)
    if holes:
        step = tuple(min(s, max(9, 1.1 * min(h[2] for h in holes))) for s in step)
    split = lambda gaps, s: np.concatenate([np.linspace(k, k + 1, max(1, math.ceil(g / s)) + 1)[:-1] for k, g in enumerate(gaps)] + [[len(gaps)]])
    us = split(np.linalg.norm(np.diff(ctrl, axis=0), axis=2).max(1), step[0])
    vs = split(np.linalg.norm(np.diff(ctrl, axis=1), axis=2).max(0), step[1])

    def at(u, v):
        i, j = min(int(u), len(ctrl) - 2), min(int(v), ctrl.shape[1] - 2)
        a, b = u - i, v - j
        return (ctrl[i, j] * (1 - a) + ctrl[i + 1, j] * a) * (1 - b) + (ctrl[i, j + 1] * (1 - a) + ctrl[i + 1, j + 1] * a) * b

    p = np.array([[at(u, v) for v in vs] for u in us])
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
    """A box of two channels below the doors, open to the front and rear. In its lowest face are the drains."""
    zs = (985, 500, 0, -500, -960)
    sheet(geo, [[(704, 312, z), (700, 300, z), (703, 222, z), (703, 211, z)] for z in zs], T['sill'] - 0.2, [(0.5, 1.5, 16), (1.5, 1.5, 16), (2.5, 1.5, 16), (3.5, 1.5, 16)], side=1)
    sheet(geo, [[(706, 311, z), (760, 291, z), (770, 283, z), (771, 240, z), (752, 219, z), (706, 219, z), (706, 211, z)] for z in zs], T['sill'], [(k + 0.5, 4.5, 12) for k in range(4)], side=-1)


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
    for z, low in zip(zs, flange_line(upper, zs, 30, 72)):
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
            strong.append([flange_line(upper, [z], 27, 64)[0], skin_(0.12, 30), skin_(0.4, 15), skin_(0.8, 13), top + [2, 3, 0]])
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
    sheet(geo, inner, T['pillar'] - 0.4, [(2.5, 1.5, 13), (5.5, 1.5, 13), (8.5, 1.5, 10)], side=1)
    sheet(geo, strong, T['pillar'], side=1)


def front_pillars(geo):
    """From the sill to the windshield: the inner sheet beside the feet, which closes the box behind the front hinges, and the wall to the wheel's arch."""
    ys = (232, 330, 480, 640, 780, 880, 935)
    x = lambda y: float(np.interp(y, [232, 480, 700, 800, 935], [757, 757, 752, 742, 728]))
    rows = [[(x(y), y, 874), (x(y), y, 880), (x(y), y, 1000), (x(y) - 6, y, 1026), (700, y, 1022), (640, y, 1026), (628, y, 1104)] for y in ys]
    sheet(geo, rows, T['wall'] + 0.2, [(2.5, 1.5, 24), (3.5, 1.5, 24)], side=1)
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
    for y in (716, 780, 860, 940, 1020, 1090):
        u = float(np.interp(y, line[:, 1], line[:, 0]))
        spot = lambda d, deep: (lambda p, n, *_: (p - n * deep)[0])(*ring(np.array([[u + d, y]], float)))
        rows.append([spot(33, 72), spot(44, 60), spot(100, 54), spot(112, 40), spot(128, 38)])
    sheet(geo, rows, 1.0, [(1.5, 1.5, 16), (3.5, 1.5, 16)], side=1)


def strut_channels(geo):
    """The front wall of the channel for the tailgate's gas strut, from the frame of the opening out to the skin. It keeps rain from the roof's end out of the cabin."""
    rows = []
    for a in ((592, 912, -2056), (588, 950, -2032), (588, 992, -2002), (582, 1040, -1975), (575, 1090, -1905), (565, 1141, -1841), (561, 1183, -1807), (550, 1232, -1766), (528, 1270, -1737), (486, 1300, -1724), (477, 1334, -1748), (462, 1375, -1757), (446, 1416, -1757), (446, 1486, -1757)):
        # In front of the tail lamp, which reaches in beside the channel.
        z = a[2] + float(np.interp(a[1], [912, 992, 1060, 1185, 1230], [0, 0, 42, 40, 0]))
        u = float(U(z))
        for _ in range(4):
            # The skin leans, so its place at that height is further in front.
            u += float(ring(np.array([[u, min(a[1], 1500)]], float))[0][0][2]) - z
        out = lambda deep: (lambda p, n, *_: (p - n * deep)[0])(*ring(np.array([[u, min(a[1], 1500)]], float)))
        a, b = np.array(a, float), out(9)
        rows.append([a, a + (b - a) * 0.15 + [0, 0, 0.6 * (b - a)[2]], a + (b - a) * 0.5 + [0, 0, 0.5 * (b - a)[2] + 6], b, out(8) + [0, 0, 14]])
    sheet(geo, rows, T['inner'], side=1)
    # Its inner corner, between the roof's gutter and the opening's frame.
    sheet(geo, [[(446, 1418, -1757), (446, 1414, -1806), (446, 1444, -1850)], [(462, 1375, -1757), (452, 1372, -1806), (446, 1378, -1868)], [(477, 1334, -1748), (462, 1340, -1800), (452, 1338, -1846)]], T['inner'], side=1)


def dash_beam(geo):
    """Across the wall to the engine, on its front side: it ties the two rails together."""
    for a, b in ((-640, -232), (440, 640)):
        xs = np.linspace(a, b, 5)
        sheet(geo, [[(x, y, z) for y, z in ((600, 1110), (614, 1110), (618, 1128), (672, 1128), (676, 1110), (690, 1110))] for x in xs], 1.4, flips=(1,), side=1)


def towers(geo, rows):
    """Around the front springs: thick, since each carries a corner of the car."""
    sheet(geo, rows, T['tower'], side=-1)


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
    outline = np.array([[front(y), y] for y in (716, 800, 900, 1000, 1100)] + top + [[end[0] + 6, end[1] - 1], [end[0] + 6, end[1] + 20], at_(-1775, end[1] + 16), at_(-1782, 1200), at_(-1830, 1000), at_(-1840, 940), at_(-1836, 800), at_(-1836, 716)])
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
        rows.append([(x, y(0) - 12, z - 4), (x, y(-22) - 13, z - 24), (x, y(-34) - 25, z - 34), (x, y(-84) - 25, z - 84), (x, y(-96) - 6, z - 96), (x, y(-112) - 5, z - 112)])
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
    # Under the floor, in one line with the front rails, to the step in front of the tank.
    zs = (1008, 980, 800, 600, 400, 200, 0, -200, -340)
    hat(geo, [(455, 253, z) for z in zs], (1, 0, 0), (0, -1, 0), 84, 19, T['rear rail'], flange=14, holes=[(k + 0.5, 2.5, 13) for k in range(1, 8)], side=1)
    # Under the pedals' feet and in front of them the floor is double, where the front rails push on it.
    sheet(geo, [[(x, 256.5, z) for x in (394 - (1080 - z) * 0.18, 460, 580, 690)] for z in (1040, 900, 720, 560)], 1.2, [(1.5, 1.5, 18), (0.5, 2.5, 14)], side=-1)
    # Behind the step: the beam that carries the second row's front feet.
    hat(geo, [(x, 400, -374) for x in (120, 300, 480, 664)], (0, 1, 0), (0, 0, -1), 60, 26, T['cross'], flange=12, holes=[(0.5, 2.5, 13), (2.5, 2.5, 13)], side=-1)
    # Across behind the tank, and behind the axle.
    hat(geo, [(x, 439, -985) for x in np.linspace(-560, 560, 9)], (0, 0, 1), (0, -1, 0), 74, 23, T['cross'], flips=(1,), holes=[(k + 0.5, 2.5, 15) for k in (1, 3, 4, 6)], side=-1)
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


def cowl(geo):
    """The gutter's wall below the windshield, from the dashboard's wall up to the edge that the glass is glued on."""
    xs = np.linspace(0, 690, 12)
    rows = []
    for x in xs:
        z, y = (float(np.interp(x, [0, 300, 560, 620, 690], v)) for v in ([1273, 1261, 1202, 1184, 1158], [1034, 1036, 1032, 1042, 1059]))
        low = float(np.interp(x, [0, 440, 560, 690], [880, 880, 905, 915]))
        rows.append([(x, 868, 1106), (x, 882, 1110), (x, low + 4, 1137), (x, 962, min(1164, z - 36)), (x, y - 22, z - 44), (x, y - 5, z - 22), (x, y - 6, z + 6)])
    both = [[(-x, y, w) for x, y, w in row] for row in rows[:0:-1]] + rows
    sheet(geo, both, T['wall'], flips=(1,), side=1)


def front_rails(geo):
    """Beside the engine: a closed box from the bumper's beam to the wall, where it turns down below the floor."""
    #        z,   middle, low, high, half
    path = ((1990, 480, 440, 506, 26), (1884, 484, 434, 466, 24), (1852, 518, 470, 502, 21), (1812, 518, 470, 508, 22), (1690, 511, 486, 540, 25), (1650, 509, 488, 572, 29), (1550, 506, 482, 566, 28), (1460, 477, 422, 478, 24), (1320, 477, 416, 468, 24), (1190, 480, 414, 488, 24), (1160, 484, 400, 492, 25), (1130, 500, 380, 556, 34), (1112, 484, 330, 520, 38))
    sheet(geo, [[(m - h, up + 12, z), (m - h, up, z), (m - h, low, z), (m - h, low - 12, z)] for z, m, low, up, h in path], T['rail'], [(0.5, 1.5, 18), (2.5, 1.5, 18), (4.5, 1.5, 18)], side=1)
    sheet(geo, [[(m - h + 2, up + 12, z), (m - h + 2, up, z), (m + h, up - 6, z), (m + h, low + 6, z), (m - h + 2, low, z), (m - h + 2, low - 12, z)] for z, m, low, up, h in path], T['rail'] - 0.2, [(1.5, 2.5, 18), (3.5, 2.5, 18)], side=-1)
    # A second layer inside, where the engine's mounts and the subframe hang on it.
    sheet(geo, [[(m - h + 16, up - 3, z), (m - h + 5, up - 6, z), (m - h + 5, low + 6, z), (m - h + 16, low + 3, z)] for z, m, low, up, h in path[2:9]], 1.6, side=-1)


def corners(geo):
    """Behind the rear wheels: the floor goes out and up to the side, which makes the wells for the 12 V battery and for small things."""
    rows = [[(559, 441, z), (650, 443, z), (out - 36, 460, z), (out - 8, 500, z), (out, 600, z), (out + 6, 726, z)] for z, out in ((-1772, 782), (-1850, 782), (-1940, 782), (-2046, 776))]
    sheet(geo, rows, T['quarter'], [(0.5, 1.5, 14), (1.5, 1.5, 14)], side=1)


def members(geo, which=None):
    for one in (sills, roof_rails, center_pillars, front_pillars, feet, strut_channels, dash_beam, quarters, roof_bows, floor_members, rear_wall, corners, cowl, front_rails):
        if not which or one.__name__ in which:
            one(geo)
