"""
The big pressed pans: both floors, the step between them, and the wall to the engine. Each is one sheet over a plane, with its height as a
sum of fields (relief.py), its real openings, and beads. build.py calls `pans(geo)`.

- **Heights and openings follow what hangs below, stands on, or goes through them.** Heights are guesses, ± 15 mm.
- **Beads**: that they're there, and which way they run, is off the catalog's drawings (sections 5304 and 5801). How many, how wide, and how
  high is what such pans usually have. They stand up into the carpet, so nothing below them has less room.

Places are [left, up, front] in mm, as in build.py.
"""
import numpy as np

from kit import size
from members import TIRE_ROOM
from relief import Relief, relief

PAINT = 'paint-car'
PAN = size(0.8, 'guessed', 'pans of the floor and the wall to the engine: 0.7 to 0.8 mm is usual')
HOLES = size([(-245, 1003, 14), (-66, 878, 46)], 'measured', 'holes in the tunnel and its side, by what passes: the heater box’s drain hose, and the high-voltage cable below its plate')
REAR_HOLES = size([(-392, -640, 20)], 'measured', 'hole in the rear floor for the 12 V cable’s grommet')
WALL_HOLES = size([(323, 649, 25), (-560, 760, 25), (621, 803, 11)], 'measured', 'holes in the front wall for the grommets of the harnesses, and of the hood lock’s cable')


class Plane:
    """A flat `skin` for relief(): (u, v) lies along `a` and `b` from `at`, and a depth goes against `n`."""

    def __init__(self, at, a, b, n):
        self.at, self.a, self.b, self.n = (np.array(one, float) for one in (at, a, b, n))

    def __call__(self, uv, lift=0):
        uv = np.asarray(uv, float).reshape(-1, 2)
        many = lambda one: np.repeat(one[None], len(uv), 0)
        return self.at + uv[:, :1] * self.a + uv[:, 1:] * self.b + self.n * lift, many(self.n), many(self.a), many(self.b)


# Seen as (x, z), with the depth as its height above the ground.
GROUND = Plane((0, 0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0))


class Bead:
    """A groove from place to place, `wide` in all, `high` above the sheet, with round ends."""

    def __init__(self, a, b, wide=34, high=5):
        self.a, self.b, self.wide, self.high = np.array(a, float), np.array(b, float), wide, high

    def far(self, uv):
        s = np.clip(((uv - self.a) @ (self.b - self.a)) / max(1e-9, (self.b - self.a) @ (self.b - self.a)), 0, 1)
        return np.linalg.norm(uv - (self.a + s[:, None] * (self.b - self.a)), axis=1)

    def __call__(self, uv):
        t = np.clip((self.wide / 2 - self.far(uv)) / (0.3 * self.wide), 0, 1)
        return self.high * t * t * (3 - 2 * t)

    def lines(self):
        way = self.b - self.a
        way = way / max(1e-9, np.linalg.norm(way))
        side = np.array([-way[1], way[0]])
        out = []
        for r in (self.wide / 2, self.wide * 0.35, self.wide * 0.2):
            turn = np.linspace(0, np.pi, 7)
            line = [self.b + r * (side * np.cos(t) + way * np.sin(t)) for t in turn] + [self.a + r * (-side * np.cos(t) - way * np.sin(t)) for t in turn]
            # Long sides in steps, too.
            loop = []
            for p, q in zip(line, line[1:] + line[:1]):
                n = max(1, int(np.linalg.norm(q - p) / 16))
                loop += [p + (q - p) * k / n for k in range(n)]
            out.append((np.array(loop), np.ones(len(loop), bool)))
        return out


class Height:
    """The pan itself, as a function of (x, z), with the lines where it bends."""

    def __init__(self, f, lines=()):
        self.f, self.bends = f, lines

    def __call__(self, uv):
        return self.f(uv[:, 0], uv[:, 1])

    def lines(self):
        out = []
        for whole in self.bends:
            whole = np.array(whole, float)
            way = np.gradient(whole, axis=0)
            aside = np.stack([-way[:, 1], way[:, 0]], 1) / np.maximum(1e-9, np.linalg.norm(way, axis=1))[:, None]
            # One on each side of the bend, so that light breaks at it, and not somewhere in the flat beside it.
            for d in (-1.3, 1.3):
                line = whole + aside * d
                many = [line[k] + (line[k + 1] - line[k]) * t for k in range(len(line) - 1) for t in np.linspace(0, 1, max(1, int(np.linalg.norm(line[k + 1] - line[k]) / 14)) + 1)[:-1]] + [line[-1]]
                keep = np.ones(len(many), bool)
                keep[-1] = False
                out.append((np.array(many), keep))
        return out


def rect(x0, x1, z0, z1):
    return np.array([[x0, z0], [x1, z0], [x1, z1], [x0, z1]], float)


def disc(x, z, r, n=20):
    return np.array([[x + r * np.cos(t), z + r * np.sin(t)] for t in np.linspace(0, 2 * np.pi, n, endpoint=False)])


# ---------------------------------------------------------------- Front floor

#         z,  half width of the tunnel, its top, floor beside it
TUNNEL = ((1112, 222, 505, 335), (1000, 204, 470, 290), (900, 194, 411, 254.5), (745, 214, 401, 254.5), (710, 214, 401, 254.5), (672, 196, 338, 254.5), (-84, 194, 337, 254.5), (-400, 194, 337, 254.5))
# On the right, the hybrid battery's cooling duct lies in a trough beside the tunnel's flat.
TROUGH = np.array([(-224, 254.5), (-218, 292), (-60, 292), (-55, 337), (172, 337), (194, 315), (202, 268), (216, 254.5)], float)


def floor_height(x, z):
    t = np.array(TUNNEL)[::-1]
    half, top, low = (np.interp(z, t[:, 0], t[:, k]) for k in (1, 2, 3))
    a = np.abs(x)
    side = np.clip((half + 22 - a) / 14, 0, 1) * 14 + np.clip((half + 8 - a) / 8, 0, 1) * (top - low - 36) + np.clip((half - a) / 22, 0, 1) * 22
    tunnel = low + side
    trough = np.interp(x, TROUGH[:, 0], TROUGH[:, 1])
    s = np.clip((-84 - z) / 8, 0, 1)
    return tunnel * (1 - s) + trough * s


def front_floor(geo):
    t = np.array(TUNNEL, float)
    front = t[:7]
    bends = [[(flip * (h + d), z) for z, h, *_ in front] for flip in (1, -1) for d in (22, 8, 0, -22)]
    bends += [[(-700, z), (700, z)] for z in (1000, 900)] + [[(-230, z), (230, z)] for z in (745, 710, 672, -84, -92)]
    bends += [[(x, -92), (x, -364)] for x in TROUGH[:, 0]]
    beads = []
    for flip in (1, -1):
        # Between the cross members, beside the member below the floor.
        for z0, z1 in ((-290, -118), (38, 252), (408, 640), (690, 850)):
            for x in (300, 352, 556, 612):
                beads.append(Bead((flip * x, z0), (flip * x, z1), 36, 3 if z1 < 0 else 4))
        # Up the slope in front of the feet.
        for x, z in ((330, 1060), (560, 985)):
            beads.append(Bead((flip * x, 925), (flip * (x - 10), z), 40, 4))
    # Across the battery's flat.
    beads += [Bead((-20, z), (140, z), 34, -4) for z in (60, 180, 300, 420, 540)]
    corner = [*TIRE_ROOM[:-1], (TIRE_ROOM[-1][0], 1109.6)]
    outline = [*corner[::-1], (705, -366), (-705, -366), *((-x, z) for x, z in corner)]
    # Behind it two air ducts come up beside each other. The service holes have their covers in other assemblies.
    holes = [disc(x, z, r) for x, z, r in HOLES] + [rect(-100, -20, -362, -318), rect(20, 100, -362, -318)]
    relief(geo, GROUND, PAINT, outline, Relief(0, Height(floor_height, bends), *beads), PAN, holes=holes, grid=22, corner=8, step=14)


# ---------------------------------------------------------------- Step and rear floor

def step(geo):
    """In front of the tank: from the front floor up to the rear one."""
    at = Plane((0, 0, -368), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    outline = [(-680, 442), (-680, 256), (-222, 256), (-216, 294), (-62, 294), (-56, 339), (174, 339), (196, 317), (204, 270), (218, 256), (680, 256), (680, 442)]
    holes = [rect(-100, -42, 344, 436), rect(42, 100, 344, 436)]
    beads = [Bead((flip * x, 290), (flip * x, 410), 44, 6) for flip in (1, -1) for x in (270, 350, 560, 640)]
    relief(geo, at, PAINT, outline, Relief(0, *beads), PAN, holes=holes, grid=22, corner=4, step=12)


# Behind the axle a tray hangs below the load floor (assemblies/load-floor), and under the third row's feet the pan is lower, too.
WELL = size({'half': 290, 'feet': 372, 'tray': 340}, 'guessed', 'low middle of the rear floor: under the third row’s feet, and around the load floor’s tray')


def rear_height(x, z):
    a = np.abs(x)
    down = np.clip((WELL['half'] - a) / 9, 0, 1) * np.clip((-1288 - z) / 9, 0, 1)
    tray = np.clip((-1762 - z) / 9, 0, 1)
    spring = np.maximum(np.clip((a - 456) / 4, 0, 1) * np.clip((-1288 - z) / 4, 0, 1), np.clip((a - 491) / 10, 0, 1) * np.clip((-1236 - z) / 8, 0, 1)) * np.clip((z + 1502) / 8, 0, 1)
    return 440 - down * (440 - WELL['feet'] + tray * (WELL['feet'] - WELL['tray'])) + 27 * spring


FILLER = size((330, 556, -1660, -1490), 'guessed', 'opening behind the left rear wheel where the filler’s pipe goes down to the tank')


def rear_floor(geo):
    half = WELL['half']
    bends = [[(flip * x, -1292), (flip * x, -2136)] for flip in (1, -1) for x in (half, half - 9)]
    bends += [[(-half, z), (half, z)] for z in (-1288, -1297, -1762, -1771)]
    bends += [[(flip * x, z0), (flip * x, z1)] for flip in (1, -1) for x, z0, z1 in ((456, -1288, -1502), (460, -1292, -1494), (491, -1236, -1288), (501, -1244, -1292))]
    bends += [[(flip * x0, z), (flip * x1, z)] for flip in (1, -1) for x0, x1, z in ((491, 634, -1236), (501, 634, -1244), (456, 491, -1288), (460, 501, -1292), (460, 562, -1494), (456, 562, -1502))]
    beads = [Bead((x, -440), (x, -900), 46, 5) for x in (-600, -500, -300, -200, 200, 300, 500, 600)]
    beads += [Bead((-260, z), (260, z), 44, -5) for z in (-1390, -1490, -1590, -1690)]
    beads += [Bead((x, -1830), (x, -2080), 44, 4) for x in (-200, -100, 0, 100, 200)]
    beads += [Bead((flip * 380, -1720), (flip * 380, -2080), 44, 5) for flip in (1, -1)] + [Bead((flip * 480, -1800), (flip * 480, -2080), 44, 5) for flip in (1, -1)]
    outline = [(680, -370), (680, -1006), (562, -1012), (562, -1234), (634, -1240), (634, -1424), (497, -1426), (497, -1504), (562, -1546), (562, -2138)]
    outline = outline + [(-x, z) for x, z in outline[::-1]]
    holes = [disc(x, z, r) for x, z, r in REAR_HOLES] + [rect(-100, -42, -388, -374), rect(42, 100, -388, -374), rect(*FILLER)]
    relief(geo, GROUND, PAINT, outline, Relief(0, Height(rear_height, bends), *beads), PAN, holes=holes, grid=22, corner=6, step=14)


# ---------------------------------------------------------------- The wall to the engine

def dash(geo):
    """On the left it stands further in front behind the brake pedal, with holes for the steering shaft and the booster's rod."""
    at = Plane((0, 0, 1108), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    box = rect(299, 437, 684, 869)
    def pocket(x, y):
        return -86 * np.clip(np.minimum(np.minimum(x - 299, 437 - x), np.minimum(y - 684, 890 - y)) / 6, 0, 1)
    bends = [[(299, 880), (299, 684), (437, 684), (437, 880)], [(305, 880), (305, 690), (431, 690), (431, 880)]]
    under = lambda x: float(floor_height(np.array([x]), np.array([1108.0]))[0]) - 3
    half = float(np.interp(1108, [1000, 1112], [204, 222]))
    xs = [478, 440, 400, 300, half + 22, half + 8, half, half - 22, 100, 0]
    low = [(636, 600), (572, 516), (486, 422)] + [(x, under(x)) for x in xs]
    outline = low + [(-x, y) for x, y in low[-2::-1]] + [(-640, 878), (640, 878)]
    # Close around the shaft, whose rubber cover we don't have.
    shaft = np.array([[268 + 25 * np.sign(np.cos(t)) * abs(np.cos(t)) ** 0.5, 446.5 + 43 * np.sign(np.sin(t)) * abs(np.sin(t)) ** 0.5] for t in np.linspace(0, 2 * np.pi, 28, endpoint=False)])
    # Openings: the heater's pipes on the left, the expansion valve on the right (assemblies/climate-cabin), the shaft, and the booster's rod.
    holes = [disc(*h) for h in WALL_HOLES] + [rect(-146, -106, 762, 844), rect(125, 176, 694, 792), shaft, rect(337, 371, 750, 784)]
    beads = [Bead((x0, y), (x1, y), 40, high) for x0, x1, y, high in (
        (-480, -400, 540, -6), (-460, -400, 470, -6), (-380, -200, 830, -6), (-610, -420, 830, -6), (-90, 100, 560, -6), (-90, 100, 830, -6), (-90, 100, 720, -6),
        (470, 600, 830, -6), (380, 450, 540, -6), (380, 450, 470, -6), (470, 600, 760, -6))]
    beads += [Bead((x, 400), (x, 560), 40, -6) for x in (-300, -360)]
    relief(geo, at, PAINT, outline, Relief(0, Height(pocket, bends), *beads), PAN, holes=holes, grid=22, corner=4, step=14)


def pans(geo):
    for one in (front_floor, step, rear_floor, dash):
        one(geo)
