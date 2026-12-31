"""
The spoiler over the rear window: a plate that goes on from the roof, a winglet at each side whose edge stands 13 mm higher, and a panel below that slants in toward the
glass. Between that panel's front edge and the plate's it's open: there it sits on the tailgate, by four studs, two clips, and a pin in the middle.

Its edges are fit/spoiler.py's, moved 4 mm forward: the crash lab's photo from the side has them 15 to 30 mm further forward than four photos from behind, whose cameras
agree within 8 mm. In [left, up, front] mm, the left half from the middle out. build.py draws it, and lamps, washer-lines, and outside-fittings read their places here.
"""
import numpy as np

import skin as sk  # noqa: E402
from kit import *  # noqa: F403
from details import facing
from shape import BOW, gate, ring, roof, roof_end, side
from skin import car

PAINT, INNER = 'paint-car', 'plastic-black'
WALL = size(2.8, 'guessed', 'wall of the spoiler: usual for painted plastic of this size')
# How far down the plate's front edge lies against the roof's.
GAP = size(5.0, 'measured', 'gap between the spoiler and what’s around it')

# Its upper edge at the rear: the lip, from station 5 to 6 the step up to the winglet, whose edge then runs out and falls. At station 8 the crease reaches it.
UPPER = size([(0, 1471.5, -2065), (80, 1471.5, -2063.5), (160, 1471, -2059), (240, 1470.5, -2052.5), (310, 1470.8, -2042.5), (354, 1472, -2034), (390, 1485, -2034), (447, 1483, -2021), (493, 1478, -1994), (515, 1462.5, -1961), (538, 1445, -1927)], 'measured',
             'roof spoiler: its upper edge at the rear, off eleven photos. Across and up they agree within 3 mm, along the car it’s ± 15')
# Its lower edge at the rear, where the panel below begins.
LOWER = size([(0, 1465, -2066.5), (80, 1465, -2065), (160, 1464.5, -2060.5), (240, 1463.5, -2053), (310, 1462, -2043.5), (354, 1460.8, -2036.5), (388, 1459.3, -2033.5), (441, 1455, -2021), (479, 1450, -2001), (512, 1440.5, -1961), (537, 1428, -1922)], 'measured',
             'roof spoiler: its lower edge at the rear, off the same photos')
# Where the panel below ends, before the glass.
UNDER = size([(0, 1430, -1973), (80, 1428, -1971.5), (160, 1426.5, -1968), (240, 1425.5, -1962.5), (310, 1424.5, -1954.5), (354, 1423.5, -1948), (386, 1422.5, -1942.5), (436, 1420.5, -1933.5), (470, 1419, -1925), (502, 1418, -1915), (530, 1417, -1906.5)], 'measured',
             'roof spoiler: the front edge of its lower panel, off the same photos')
# The stop lamp's window in that panel: half its width, and how far down the panel it goes. Four photos with fitted cameras have its corners within 5 mm.
LAMP = size((123, 0.025, 0.38), 'measured', 'stop lamp: half its width, and where in the panel it is, from the rear edge')
# A notch in the panel's front edge, on the left: in six photos, within 10 mm.
NOTCH = size((55, 112, 0.80), 'measured', 'notch in the spoiler’s lower panel, where the washer’s nozzle sits: from, to, and how deep')
# What holds it: how far from the middle, off three loose ones, and at which height it meets the tailgate, by its frame.
HOLDS = size({'stud-out': (448, 1463), 'stud-in': (214, 1461), 'clip': (340, 1456), 'pin': (-26, 1461), 'seal': (152, 1452)}, 'measured', 'spoiler’s studs, clips, pin, and the seal around its cable: ± 6 across, by eye up and down')


def pchip(x, y, at):
    """Monotone cubic through places, so that nothing swings past them."""
    x, y, at = np.asarray(x, float), np.asarray(y, float), np.asarray(at, float)
    h = np.diff(x)
    d = np.diff(y, axis=0) / h[:, None]
    m = np.zeros_like(y)
    w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
    with np.errstate(divide='ignore', invalid='ignore'):
        mean = (w1 + w2)[:, None] / (w1[:, None] / d[:-1] + w2[:, None] / d[1:])
    m[1:-1] = np.where(d[:-1] * d[1:] > 0, mean, 0)
    m[0], m[-1] = d[0], d[-1]
    k = np.clip(np.searchsorted(x, at, 'right') - 1, 0, len(h) - 1)
    t, g = ((at - x[k]) / h[k])[:, None], h[k][:, None]
    return (1 + 2 * t) * (1 - t) ** 2 * y[k] + t * (1 - t) ** 2 * g * m[k] + t * t * (3 - 2 * t) * y[k + 1] + t * t * (t - 1) * g * m[k + 1]


def soft(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def bow():
    """The gap beside the quarter panel, from the roof's corner down to the window's, that far inside the panel's edge."""
    line = side()
    near = sk.moved(ring, line, -GAP)[[int(np.argmin(np.linalg.norm(line - p, axis=1))) for p in BOW]]
    low = ring(near)[0][::-1]
    x, z = roof_end()[-1]
    # A little back: photos show a small black notch there, and without it the corner would swing down into the side panel.
    corner = np.array([x - 0.5, roof(np.array([[x, z]]))[0][0][1] - 3, z - GAP - 6])
    return np.vstack([corner, low])


class Shape:
    """All lines at any station: 0 in the middle, 5 to 6 the step, 8 the crease, 11 the lower corner at the side."""

    def __init__(self):
        self.bow = bow()
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.bow, axis=0), axis=1))]
        self.bow_at = s / s[-1]
        self.tip = self.bow[-1] + [-1.0, 0, -1.5]
        self.upper = np.vstack([UPPER, self.tip])
        self.lower = np.vstack([LOWER, self.tip + [-7, -1.5, 1]])
        self.under = np.vstack([UNDER, self.tip + [-13, -3, 2]])

    def rear(self, t):
        a = np.abs(t)
        k = np.arange(12)
        out = np.where((a < 5)[:, None], pchip(k[:6], self.upper[:6], np.minimum(a, 5)), np.where((a > 6)[:, None], np.where((a > 8)[:, None], pchip(k[8:], self.upper[8:], np.maximum(a, 8)), pchip(k[6:9], self.upper[6:9], np.clip(a, 6, 8))),
                       self.upper[5] + (self.upper[6] - self.upper[5]) * np.clip(a - 5, 0, 1)[:, None]))
        return out

    def low(self, t):
        return pchip(np.arange(12), self.lower, np.abs(t))

    def edge(self, t):
        return pchip(np.arange(12), self.under, np.abs(t))

    def front(self, t):
        """Along the roof's edge to station 8, and from there down the bow at the side."""
        a = np.abs(t)
        corner = self.bow[0]
        x = np.interp(a, np.arange(9), [0, 81, 162, 243, 315, 361, 398, 452, corner[0]])
        end = roof_end()
        z = pchip(end[:, 0], end[:, 1:], np.minimum(x, end[-1, 0]))[:, 0] - GAP
        y = roof(np.stack([x, z], 1))[0][:, 1] - 0.4
        top = np.stack([x, y, z], 1)
        near = np.clip((a - 7.2) / 0.8, 0, 1)[:, None] ** 2
        top = top + (corner - np.array([corner[0], roof(corner[None, [0, 2]])[0][0][1] - 0.4, corner[2]])) * near
        t_ = np.clip((a - 8) / 3, 0, 1)
        low = np.stack([np.interp(t_, self.bow_at, self.bow[:, k]) for k in range(3)], 1)
        return np.where((a <= 8)[:, None], top, low)

    def top(self, t, s):
        """The painted plate: from the roof's edge (0) to its rear one (1). It leaves the roof along its slope, and flattens out a little before its lip."""
        t, s = np.broadcast_arrays(np.asarray(t, float), np.asarray(s, float))
        a, b = self.front(t), self.rear(t)
        run = np.abs(b[:, 2] - a[:, 2])
        wing = soft((np.abs(t) - 5) / 1.2)
        da = np.stack([0 * run, -0.13 * run, -run], 1)
        db = np.stack([0 * run, -(0.20 - 0.10 * wing) * run, -run], 1)
        s_ = s[:, None]
        h = (2 * s_**3 - 3 * s_**2 + 1) * a + (s_**3 - 2 * s_**2 + s_) * da + (3 * s_**2 - 2 * s_**3) * b + (s_**3 - s_**2) * db
        h[:, 0] = a[:, 0] + (b[:, 0] - a[:, 0]) * s
        # Beside the crease it's one flat face down to the edge, a little full in its middle.
        flat = a + (b - a) * s_ + np.array([0.5, 0.35, -0.2]) * (10 * s * (1 - s) * np.clip((np.abs(t) - 8) / 0.6, 0, 1) * np.clip((11 - np.abs(t)) / 2, 0, 1))[:, None]
        mix = np.clip((np.abs(t) - 7.4) / 0.6, 0, 1)[:, None]
        return h * (1 - mix) + flat * mix

    def below(self, t, s):
        """The lower panel, from the rear edge (0) to the front one (1): steep at first, where the lamp is, then flatter."""
        t, s = np.broadcast_arrays(np.asarray(t, float), np.asarray(s, float))
        a, b = self.low(t), self.edge(t)
        mid = a + (b - a) * np.array([1, 0.80, 0.17])
        s_ = s[:, None]
        return (1 - s_) ** 2 * a + 2 * s_ * (1 - s_) * mid + s_**2 * b


ROWS = np.r_[0, 0.02, np.linspace(0.06, 0.94, 23), 0.975, 0.993]
PANEL = np.r_[0.0, LAMP[1], np.linspace(LAMP[1], LAMP[2], 7)[1:], np.linspace(LAMP[2], NOTCH[2], 7)[1:], 0.87, 0.94, 1.0]


def station(shape, x, line='below', s=0.2):
    """The station whose place on the lower panel is `x` mm from the middle."""
    t = np.linspace(0, 8, 1601)
    return float(np.interp(x, shape.below(t, np.full(1601, s))[:, 0], t))


def draw():
    """Its painted shell: plate and lower panel, 2.8 mm thick, with the lamp's window and the notch."""
    shape = Shape()
    lamp = station(shape, LAMP[0])
    cuts = [station(shape, x, s=0.95) for x in NOTCH[:2]]
    half = np.unique(np.r_[np.linspace(0, 4.9, 50), 4.97, 5.03, np.linspace(5.1, 5.9, 9), 5.97, 6.03, np.linspace(6.12, 7.9, 20), 7.96, 8.04, np.linspace(8.12, 11, 26), lamp])
    half = np.sort(np.r_[half[np.min(np.abs(half[:, None] - np.array([lamp])), 1) > 0.03], lamp])
    plus = np.sort(np.r_[half[np.min(np.abs(half[:, None] - np.array(cuts)), 1) > 0.03], cuts])
    t = np.r_[-half[:0:-1], plus]
    n = len(t)
    hand = np.where(t < 0, -1.0, 1.0)[:, None] * [1, 0, 0] + [0, 1, 1]
    rows = [shape.top(t, np.full(n, s)) for s in ROWS]
    # Its rear edge: a round lip, and at the winglet a hollow face with a ledge below, which is the lip going on.
    a, low = shape.rear(t), shape.low(t)
    wing = (soft((np.abs(t) - 5) / 1.1) * soft((9.5 - np.abs(t)) / 2.2))[:, None]
    fade = np.clip((11 - np.abs(t)) / 1.5, 0, 1)[:, None]
    rows += [a + np.array([0, -0.5, -0.5]) * fade, a + np.array([0, -1.6, -0.4]) * fade]
    for q, deep in ((0.28, 4.5), (0.50, 7.0), (0.68, 6.5), (0.80, 1.5)):
        rows.append(a + (low - a) * q + np.array([0, 0, 1]) * deep * wing)
    rows += [low + np.array([0, 1.4, -0.3]) * fade]
    first = len(rows)
    rows += [shape.below(t, np.full(n, s)) for s in PANEL]
    outer = np.stack(rows, 1) * hand[:, None]
    count = outer.shape[1]
    # Its inner side, a wall further in, as normals of the outer grid say.
    du, dv = np.gradient(outer, axis=0), np.gradient(outer, axis=1)
    normal = np.cross(du * [1, 1, 1], dv)
    normal /= np.maximum(np.linalg.norm(normal, axis=2, keepdims=True), 1e-9)
    middle = outer.mean((0, 1))
    sign = np.sign(((outer - middle) * normal)[len(t) // 2, :10].sum())
    inner = outer - normal * sign * WALL
    # In the lip both walls would cross: there the inner one keeps in front of it.
    back = 14 * np.clip((10.6 - np.abs(t)) / 2, 0.15, 1)[:, None]
    inner[..., 2] = np.maximum(inner[..., 2], shape.rear(t)[:, None, 2] + back)
    geo = Geo()
    window = lambda i, k: abs(t[i]) <= lamp + 1e-6 and abs(t[i + 1]) <= lamp + 1e-6 and LAMP[1] - 1e-6 <= PANEL[k - first] and PANEL[k + 1 - first] <= LAMP[2] + 1e-6 if k >= first and k + 1 < count else False
    notch = lambda i, k: cuts[0] - 1e-6 <= t[i] and t[i + 1] <= cuts[1] + 1e-6 and PANEL[k - first] >= NOTCH[2] - 1e-6 if k >= first and k + 1 < count else False
    solid = [[not (window(i, k) or notch(i, k)) for k in range(count - 1)] for i in range(n - 1)]
    at = lambda i, k: i * count + k
    face = [(at(i, k), at(i, k + 1), at(i + 1, k + 1), at(i + 1, k)) for i in range(n - 1) for k in range(count - 1) if solid[i][k]]
    sk_ = lambda grid: [car(p) for row in grid for p in row]
    geo.add(sk_(outer), face, PAINT, sharp=38)
    geo.add(sk_(inner), [f[::-1] for f in face], INNER, sharp=38)
    # What closes it wherever a wall ends: its rim, the window's, and the notch's.
    rim = []
    both = sk_(outer) + sk_(inner)
    m = n * count
    is_ = lambda i, k: 0 <= i < n - 1 and 0 <= k < count - 1 and solid[i][k]
    for i in range(n - 1):
        for k in range(count - 1):
            if solid[i][k]:
                for (p, q), other in (((at(i, k), at(i, k + 1)), (i - 1, k)), ((at(i, k + 1), at(i + 1, k + 1)), (i, k + 1)), ((at(i + 1, k + 1), at(i + 1, k)), (i + 1, k)), ((at(i + 1, k), at(i, k)), (i, k - 1))):
                    if not is_(*other):
                        rim.append((q, p, p + m, q + m))
    geo.add(both, rim, PAINT, sharp=30)
    # At its sides a wall goes in along the body's edge, so that nobody looks into it at the gap.
    way = np.linspace(8.05, 10.95, 24)
    edge = shape.front(way)
    deep = 24 * np.clip((11 - way) / 0.8, 0.1, 1)[:, None]
    for flip in (1, -1):
        near = edge + np.array([-1.0, -1.0, -0.6])
        wall = np.stack([near, near + np.array([-0.72, -0.62, 0.30]) * deep], 1) * [flip, 1, 1]
        verts = [car(p) for row in wall for p in row]
        geo.add(verts, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)[::flip] for i in range(len(way) - 1)], INNER)
    towers(geo, shape)
    return geo


def towers(geo, shape):
    """What it stands on the tailgate with: a box around each stud and clip, from the plate down, and the floor of the notch, which carries the washer's nozzle."""
    grid = shape.top(np.repeat(np.linspace(0, 7.8, 60), 40), np.tile(np.linspace(0.05, 0.95, 40), 60))
    grid = np.vstack([grid, grid * [-1, 1, 1]])
    for name in ('stud-out', 'stud-in', 'clip', 'pin'):
        for hand in (1, -1) if name != 'pin' else (1,):
            p, n = hold(name)
            along = (grid - p) @ n
            aside = np.linalg.norm(grid - p - along[:, None] * n, axis=1)
            up = float(along[aside < 16].min()) - WALL - 1
            f = facing(car((p - n * 4) * [hand, 1, 1]), car(n * [hand, 1, 1]), car([1, 0, 0]))
            w, d = (13, 10) if name[:4] == 'stud' else (10, 8)
            for x0, x1, y0, y1 in ((-w, w, -d, -d + 2.2), (-w, w, d - 2.2, d), (-w, -w + 2.2, -d, d), (w - 2.2, w, -d, d)):
                slab(geo, INNER, [Vector(q) for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], up, f, (), 0.3)
            slab(geo, INNER, [Vector(q) for q in ((-w, -d), (w, -d), (w, d), (-w, d))], 2.4, f, [circle(0, 0, 3.4 if name[:4] == 'stud' else 4.2, 16)], 0.3)
            if name[:4] == 'stud':
                # M6, and through the tailgate's frame.
                lathe(geo, 'steel-zinc-plated', [(3, -10), (3, 2.4), (6.5, 2.4), (6.5, 5), (0, 5)], f, 14)
    a, b = NOTCH[:2]
    c, n = nozzle(shape)
    f = facing(car(c + n * 5), car(n), car([1, 0, 0]))
    slab(geo, INNER, [Vector(q) for q in ((-(b - a) / 2 - 3, -14), ((b - a) / 2 + 3, -14), ((b - a) / 2 + 3, 13), (-(b - a) / 2 - 3, 13))], 2, f, [circle(0, 0, 5.2, 20)], 0.3)


def nozzle(shape):
    """Where the rear window's washer looks out: in the notch's middle, and the panel's upper side there."""
    t = station(shape, sum(NOTCH[:2]) / 2, s=0.9)
    p, q, r = (shape.below(np.array([t]), np.array([s]))[0] for s in (0.9, 0.88, 0.92))
    n = np.cross(r - q, [1, 0, 0])
    n /= np.linalg.norm(n)
    return p, n * (1 if n[1] > 0 else -1)


def hold(name, hand=1):
    """A place where it meets the tailgate, and the way out of the tailgate there."""
    x, y = HOLDS[name]
    place, normal, *_ = gate(np.array([[x, y]], float))
    return place[0] * [hand, 1, 1], normal[0] * [hand, 1, 1]
