# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy"]
# ///
"""
The splines and lines that form.py makes the car's skins of.

A `Skin` is a height over a simple base, as a cubic B-spline. Of all those that pass near its places, it takes the one whose curvature changes the
least, as a bent spline of a boat builder does. That makes reflections flow. Where the car has a crease, the skin may bend there for free.

`ring` is the height over a wall that goes around half the car, `hood`, `glass`, `roof`, and `gate` are heights over a plane.
"""
import json
from pathlib import Path

import numpy as np
from scipy.interpolate import BSpline, CubicSpline, RegularGridInterpolator, UnivariateSpline
from scipy.ndimage import gaussian_filter1d, spline_filter
from scipy.signal import savgol_filter
from scipy.sparse import csr_matrix, diags, kron
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree

HERE = Path(__file__).parent


class Axis:
    def __init__(self, low, high, step):
        cells = round((high - low) / step)
        self.low, self.high, self.cells, self.n = low, high, cells, cells + 3
        self.knots = low + (high - low) / cells * np.arange(-3, cells + 4)

    def at(self, x, order=0):
        x = np.clip(np.asarray(x, float), self.low, self.high - 1e-9)
        return csr_matrix(BSpline.design_matrix(x, self.knots, 3)) if not order else csr_matrix(BSpline(self.knots, np.eye(self.n), 3).derivative(order)(x))


class Skin:
    """Heights h(u, v). `add` takes places with their heights, and how sure they are in mm."""

    def __init__(self, u, v, step=14, mirror=(), front=0):
        """`step`: how far apart the knots are, or (along u, along v)."""
        self.front = front
        step, up = step if isinstance(step, tuple) else (step, step)
        self.u, self.v = Axis(*u, step), Axis(*v, up)
        self.rows, self.right, self.creases = [], [], []
        for end in mirror:
            # Level across the car's middle.
            vs = np.linspace(self.v.low, self.v.high, self.v.n * 2)
            for order, w in ((1, 1000), (3, 1000 * step * step)):
                self.rows.append(kron(self.u.at([end], order), self.v.at(vs)) * w)
                self.right.append(np.zeros(len(vs)))

    def pick(self, u, v, du=0, dv=0):
        def four(axis, x, order):
            x = np.clip(np.asarray(x, float), axis.low, axis.high - 1e-9)
            k = np.clip(((x - axis.low) / (axis.high - axis.low) * axis.cells).astype(int), 0, axis.cells - 1)[:, None] + np.arange(4)
            return k, np.asarray(axis.at(x, order)[np.repeat(np.arange(len(x)), 4), k.ravel()]).reshape(-1, 4)

        (i, p), (j, q) = four(self.u, u, du), four(self.v, v, dv)
        n = len(i)
        return csr_matrix(((p[:, :, None] * q[:, None]).ravel(), (np.repeat(np.arange(n), 16), (i[:, :, None] * self.v.n + j[:, None]).ravel())), shape=(n, self.u.n * self.v.n))

    def add(self, u, v, h, sure=1.5, du=0, dv=0):
        sure = np.broadcast_to(np.asarray(sure, float), np.shape(u))
        self.rows.append(diags(1 / sure) @ self.pick(u, v, du, dv))
        self.right.append(np.asarray(h, float) / sure)

    def crease(self, points, wide=16, free=0.02):
        self.creases.append((np.asarray(points, float), wide, free))

    def solve(self, stiff=0.1, plate=0.02, where=None, soft=(None, None), firm=None):
        """
        `where(u, v)` is 1 where the skin matters: outside, it's only held loosely. `soft`: how stiff it is along u and along v in each of its cells,
        0 to 1. A fold that runs along u needs only v to be soft, and stays straight.
        `firm(u, v)`: how many times stiffer it is than elsewhere.
        """
        u = (self.u.knots[3:-4] + self.u.knots[4:-3]) / 2
        v = (self.v.knots[3:-4] + self.v.knots[4:-3]) / 2
        U, V = np.meshgrid(u, v, indexing='ij')
        w = np.ones(U.shape)
        for points, wide, free in self.creases:
            fine = np.concatenate([np.linspace(a, b, 12) for a, b in zip(points[:-1], points[1:])])
            far = cKDTree(fine).query(np.stack([U, V], -1).reshape(-1, 2))[0].reshape(U.shape)
            w = np.minimum(w, free + (1 - free) * np.clip((far - wide * 0.4) / wide, 0, 1) ** 2)
        if where is not None:
            w = w * np.where(where(U, V), 1, 0.05)
        if firm is not None:
            w = w * firm(U, V)
        along, up = (diags(np.sqrt((w if one is None else w * one).ravel())) for one in soft)
        cell = np.sqrt((u[1] - u[0]) * (v[1] - v[0]))
        scale = 120.0
        A = {k: self.u.at(u, k) for k in range(4)}
        B = {k: self.v.at(v, k) for k in range(4)}
        normal, right = diags(np.full(self.u.n * self.v.n, 1e-9)).tocsr(), 0
        for one, r in zip(self.rows, self.right):
            one = csr_matrix(one)
            normal, right = normal + one.T @ one, right + one.T @ r
        for i, j, many, size in ((3, 0, 1, scale * scale / 10), (2, 1, 3, scale * scale / 10), (1, 2, 3, scale * scale / 10), (0, 3, 1, scale * scale / 10), (2, 0, 1, scale * plate), (1, 1, 2, scale * plate), (0, 2, 1, scale * plate)):
            one = (along if i >= j else up) @ kron(A[i], B[j], format='csr') * np.sqrt(many) * cell * size * stiff
            normal = normal + one.T @ one
        self.c = splu(normal.tocsc(), permc_spec='MMD_AT_PLUS_A', options={'SymmetricMode': True}, diag_pivot_thresh=0.01).solve(right).reshape(self.u.n, self.v.n)
        return self

    def finer(self):
        """The very same surface with its knots half as far apart along u, so that a crisp fold has room."""
        new = Skin.__new__(Skin)
        new.__dict__.update(self.__dict__)
        new.u = Axis(self.u.low, self.u.high, (self.u.high - self.u.low) / self.u.cells / 2)
        new.c = np.zeros((new.u.n, self.v.n))
        new.c[::2], new.c[1::2] = (self.c[:-1] + self.c[1:]) / 2, (self.c[:-2] + 6 * self.c[1:-1] + self.c[2:]) / 8
        return new

    def combed(self, low, high, wide=45):
        """
        Smooth along a band between two lines, given as (u, v): what runs along it stays, such as a fold, and what ripples across its way goes. A fold askew to
        the knots gets ribs otherwise.
        """
        u = np.arange(max(low[:, 0].min(), high[:, 0].min()), min(low[:, 0].max(), high[:, 0].max()), 4.0)
        a, b = (gaussian_filter1d(np.interp(u, *line[np.argsort(line[:, 0])].T), 12, mode='nearest') for line in (low, high))
        t = np.linspace(-0.3, 1.35, 80)
        h = np.array([self(u, a + k * (b - a)) for k in t])
        less = savgol_filter(h, 2 * int(wide / 4) + 1, 3, axis=1) - h
        soft = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
        less *= soft((t + 0.3) / 0.3)[:, None] * soft((1.35 - t) / 0.2)[:, None] * soft((u - u[0]) / 80) * soft((u[-1] - u) / 80)
        at = RegularGridInterpolator((t, u), less, bounds_error=False, fill_value=0)
        return self.plus(lambda uv: at(np.stack([(uv[:, 1] - np.interp(uv[:, 0], u, a)) / np.interp(uv[:, 0], u, b - a), uv[:, 0]], 1)))

    def plus(self, more):
        """Adds a shape of its own, given as `more(uv)` in mm."""
        u, v = (np.linspace(one.low, one.high, one.cells + 1) for one in (self.u, self.v))
        h = more(np.stack(np.meshgrid(u, v, indexing='ij'), -1).reshape(-1, 2)).reshape(len(u), -1)
        self.c = self.c + spline_filter(np.pad(h, 1, mode='reflect', reflect_type='odd'), 3, mode='mirror')
        return self

    def __call__(self, u, v):
        return self.pick(u, v) @ self.c.ravel()

    def seen(self, photo, pixels):
        """Where the places at `pixels` of a photo lie on the skin, on the car's left: as (u, v)."""
        from cameras import every, project

        one = json.loads((HERE / 'cameras.json').read_text())['photos'][photo]
        found = []
        us, vs = np.meshgrid(np.linspace(self.u.low, self.u.high, 300), np.linspace(self.v.low, self.v.high, 160), indexing='ij')
        for _ in range(1):
            grid = np.stack([us.ravel(), vs.ravel()], 1)
            pic = project(one['camera'], one['size'], self.place(grid))
            front = np.ones(len(grid), bool) if len(self.creases) == 0 or self.u.high < 1000 else grid[:, 0] < (1500 if photo == 'press-front' else 4300)
            for px in np.asarray(pixels, float):
                uv = grid[np.where(front, ((pic - px) ** 2).sum(1), 1e12).argmin()].copy()
                for _ in range(8):
                    around = np.stack([uv, uv + [1, 0], uv + [0, 1]])
                    q = project(one['camera'], one['size'], self.place(around))
                    uv += np.clip(np.linalg.lstsq((q[1:] - q[0]).T, px - q[0], rcond=None)[0], -10, 10)
                found.append(uv)
        return np.array(found)

    def place(self, uv):
        u, v = np.asarray(uv, float).T
        h = self(u, v)
        if self.u.high > 1000:
            k = np.clip(np.interp(u, ALONG, np.arange(len(ALONG))), 0, len(ALONG) - 1)
            at = lambda a: np.stack([np.interp(k, np.arange(len(ALONG)), a[:, i]) for i in (0, 1)], 1)
            flat = at(PATH) + at(OUT) * h[:, None]
            return np.stack([flat[:, 0], v, flat[:, 1]], 1)
        return np.stack([u, v, h if self.front == 1 else -h], 1) if self.front else np.stack([u, h, v], 1)

    def store(self):
        return np.array([self.u.low, self.u.high, self.u.cells, self.v.low, self.v.high, self.v.cells]), self.c.astype(np.float32)


# The wall's way seen from above, as [left, front]: straight sides, and round, wide corners. The skin's heights are measured from it.
def wall(step=2.0):
    side, front, rear, r = 850, 2240, -2240, 620
    turn = np.linspace(0, np.pi / 2, 400)
    f = np.stack([side - r + r * np.sin(turn), front - r + r * np.cos(turn)], 1)
    b = np.stack([side - r + r * np.cos(turn), rear + r - r * np.sin(turn)], 1)
    path = np.concatenate([np.linspace([0, front], f[0], 100)[:-1], f, np.linspace(f[-1], b[0], 1500)[1:-1], b, np.linspace(b[-1], [0, rear], 100)[1:]])
    along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    s = np.linspace(0, along[-1], int(along[-1] / step) + 1)
    # A softened change from straight to round, or the change itself would show in the paint.
    path = np.stack([np.interp(s, along, path[:, k]) for k in (0, 1)], 1)
    wide = int(200 / step)
    kernel = np.hanning(2 * wide + 1)
    kernel /= kernel.sum()
    padded = np.concatenate([path[wide:0:-1] * [-1, 1], path, path[-2:-wide - 2:-1] * [-1, 1]])
    path = np.stack([np.convolve(padded[:, k], kernel, 'valid') for k in (0, 1)], 1)
    return path


PATH = wall()
WAY = np.gradient(PATH, axis=0)
WAY /= np.linalg.norm(WAY, axis=1, keepdims=True)
OUT = np.stack([-WAY[:, 1], WAY[:, 0]], 1)
ALONG = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(PATH, axis=0), axis=1))])


def onto(p):
    """Places [left, up, front] to (along the wall, up, height)."""
    p = np.asarray(p, float).reshape(-1, 3)
    flat = p[:, [0, 2]]
    k = np.array([np.argmin(((PATH - q) ** 2).sum(1)) for q in flat])
    rel = flat - PATH[k]
    return ALONG[k] + (rel * WAY[k]).sum(1), p[:, 1], (rel * OUT[k]).sum(1)


LINES = {k: np.array(v) for k, v in json.loads((HERE / 'lines.json').read_text()).items()}
if (HERE / 'hood-lines.json').exists():
    LINES |= {k: np.array(v) for k, v in json.loads((HERE / 'hood-lines.json').read_text()).items()}
# Several heights in the hood's middle, and no line.
FIELD = LINES.pop('hood-field', None)


def soft(points, n=41):
    points = np.asarray(points, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))])
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(s, points)(np.linspace(0, s[-1], n))


# The seam between roof and sides, as [left, up, front]: from the windshield's upper corner to the tailgate. The roof is highest in the middle,
# 25 to 30 mm above it: the photo from straight ahead shows seam and sky's edge, and in five photos a seam any higher sticks out into the sky. Behind -1300 it's where three photos from behind see it, two of them of this
# car: they agree within 2 to 5 pixels of 1,600. By eye it had been 50 mm too low there, with a dent in front of the spoiler.
SEAM = [[600, 1424, 470], [572, 1468, 300], [545, 1528, 0], [530, 1557, -400], [521, 1562, -800], [518, 1558, -1100], [518, 1552, -1300], [517, 1545, -1400], [512, 1536, -1500], [505, 1527, -1600], [500, 1517, -1700], [499, 1508, -1815]]


def slow(points, n=80, off=20):
    """One slow curve along z that passes within a mm or two of these places: straight pieces between them would fold the sheet."""
    p = np.array(points, float)[::-1]
    z = np.linspace(p[-1, 2], p[0, 2], n)
    return np.stack([*(UnivariateSpline(p[:, 2], p[:, k], k=4, s=off)(z) for k in (0, 1)), z], 1)


SEAM = slow(SEAM)


def seam(ring):
    """The roof's seam in space: where the side's skin is as far out as `SEAM` says."""
    z = np.linspace(SEAM[0, 2], SEAM[-1, 2], 41)
    x = np.interp(-z, -SEAM[:, 2], SEAM[:, 0])
    x = np.convolve(np.pad(x, 4, mode='reflect', reflect_type='odd'), np.hanning(11)[1:-1] / np.hanning(11)[1:-1].sum(), 'valid')
    u = np.arange(ALONG[np.argmin(np.abs(PATH[:, 1] - 700) + 1e6 * (PATH[:, 0] < 700))], ALONG[-1] - 500, 6.0)
    uv = np.stack(np.meshgrid(u, np.arange(1330, 1600, 0.5), indexing='ij'), -1).reshape(-1, 2)
    places = ring.place(uv)
    line = []
    for a, b in zip(x, z):
        far = (places[:, 0] - a) ** 2 + (places[:, 2] - b) ** 2
        # Above the seam nothing holds the ring, and it may come by the same place once more, higher up. So it's the one that goes on from the last.
        if line:
            goal, give = (2 * line[-1][1] - line[-2][1], 9) if len(line) > 1 else (line[-1][1], 30)
            far = np.where(np.abs(places[:, 1] - goal) < give, far, 1e9)
        line.append(places[np.argmin(far)])
    line = np.array(line)
    bump = np.abs(np.diff(line[:, 1], 2)).max()
    assert bump < 12, f'the roof seam jumps by {bump:.0f} mm'
    return line


def depth_error(name, pixel=2.5):
    """
    How far each place of a line may be off in the skin's height, when what was read is off by `pixel` of 1,600. A line that all photos
    see from nearly the same side is sharp across and vague in depth, and the skin has to know: such a line must not dent it.
    """
    from cameras import every, project

    told = json.loads((HERE / 'curves.json').read_text())
    photos = every()
    sides = {k: v['side'] for k, v in photos.items()}
    line = LINES[name]
    along = np.gradient(line, axis=0)
    along /= np.maximum(np.linalg.norm(along, axis=1, keepdims=True), 1e-9)
    k = np.array([np.argmin(((PATH - q) ** 2).sum(1)) for q in line[:, [0, 2]]])
    out = np.stack([OUT[k, 0], np.zeros(len(k)), OUT[k, 1]], 1)
    over = np.cross(along, out)
    over /= np.maximum(np.linalg.norm(over, axis=1, keepdims=True), 1e-9)
    known = np.zeros((len(line), 2, 2))
    for crop in told['curves'][name]['views']:
        photo = told['crops'][crop]['photo']
        one, flip = photos[photo], np.array([sides[photo], 1, 1])
        see = lambda p: project(one['camera'], one['size'], p * flip) * 1600 / one['size'][0]
        zero = see(line)
        way = see(line + along) - zero
        across = np.stack([-way[:, 1], way[:, 0]], 1) / np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
        j = np.stack([((see(line + d) - zero) * across).sum(1) for d in (out, over)], 1) / pixel
        known += j[:, :, None] * j[:, None, :]
    known += np.eye(2) * 1e-4
    return np.sqrt(np.linalg.inv(known)[:, 0, 0])


def pixels(points, at=(3350, 2150), scale=0.78947):
    return np.asarray(points, float) * scale + at


VEE = pixels([[440, 590], [560, 470], [690, 340], [830, 215]])


# The bumpers' folds, as places on the ring, and how hard each is: {name: (line, how far it stands out in mm, how wide, how round its top is, which part of
# its length it runs out over at its start and at its end)}. Where they run is off photos, and how hard they are is by eye, from how the light breaks there.
FOLDS = {
    # From the slot's top to the black panel's corner. Photos press-f34, press-front, wm-2016, and this car's front: hard at the slot, rounder toward the panel.
    'hip': ([[850, 684], [770, 656], [666, 620], [577, 587], [498, 552]], 11, 150, 7, 0.22, 0.3),
    # Down along the slot and the running light, where the front turns into the side: press-front, press-f34, this car's front.
    'slot': ([[770, 656], [811, 608], [841, 525], [851, 452], [859, 390], [862, 335]], 9, 130, 7, 0.35, 0.75),
    # A valley that deepens toward the light's foot, below which the chin comes forward: press-front, wm-2016, this car's front.
    'chin': ([[680, 259], [730, 271], [790, 287], [835, 298]], -2, 75, 12, 0.5, 0.5),
    # The nose's brow over the grille's opening, and the lip below it, both running out toward the lamps: press-f34, press-front.
    'brow': ([[400, 726], [270, 698], [197, 686], [126, 671], [60, 647], [0, 640]], 4, 80, 6, 0.45, 0.0),
    'lip': ([[420, 694], [366, 669], [256, 648], [188, 634], [106, 617], [45, 609], [0, 608]], 4, 80, 6, 0.45, 0.0),
    # The tail's corner, from the lamp down to the reflector: press-r34, and this car from both sides.
    'tail': ([[4897, 850], [4906, 760], [4909, 663], [4909, 590], [4908, 500], [4911, 440]], 16, 160, 7, 0.0, 0.5),
}
# Lines that the ring follows at its ends, where the facelift changed the source: {line: how sure its depth is, in mm}. They lead the skin, and none may dent it.
NOSE = {'hood-front': 4, 'lamp-upper': 8, 'lamp-lower': 8, 'lamp-back': 8, 'fender-bumper': 8, 'grille-upper': 8, 'grille-lower': 8, 'mask-edge': 5, 'bumper-bottom': 6, 'arch-front-a': 5, 'slot-outer': 8, 'slot-inner': 10, 'drl-outer': 8, 'drl-inner': 10}
TAIL = {'arch-rear-a': 4, 'valance': 5, 'ledge': 5, 'bumper-corner': 4, 'quarter-bumper': 12, 'taillamp-bottom': 12}


def ends(skin):
    """The front and rear bumpers' places for the ring."""
    for name, sure in (NOSE | TAIL).items():
        skin.add(*onto(LINES[name]), np.maximum(depth_error(name) * 0.6, sure))
    # Along the roof's seam, where the source's sheet rolls in, or beside the spoiler is no use at all.
    z = np.arange(430, -1816, -15.0)
    skin.add(*onto(np.stack([np.interp(-z, -SEAM[:, 2], SEAM[:, k]) for k in (0, 1)] + [z], 1)), 0.7)


def proud(uv):
    """The bumpers' folds, to add to a ring without them."""
    return sum(ridge(uv, np.array(line, float), high, wide, round_, ends=(first, last), power=2.5) for line, high, wide, round_, first, last in FOLDS.values())


def firm(u, v):
    """Where only lines lead the ring, and no surface, it's far stiffer: each of them is off by some mm, and it has to run between them."""
    soft = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    return np.exp(np.log(FIRM[0]) * soft((1250 - u) / 200) + np.log(FIRM[1]) * soft((u - 4250) / 200) * soft((900 - v) / 100))


FIRM = (12, 20)


def folds():
    corner = np.stack(onto(LINES['bumper-corner'])[:2], 1)
    return [(corner[corner[:, 1] < 720], 30, 0.02)]


def windows():
    """Along the side windows' edges the paint runs on smoothly: what the source has there is frames and rubber."""
    # Over the upper edge the rail's fold is 45 mm away, and has to stay one.
    return np.vstack([np.linspace(a, b, 12) for k, by in (('dlo-lower', 0), ('dlo-upper', -22)) for uv in [np.stack(onto(LINES[k])[:2], 1) + [0, by]] for a, b in zip(uv[:-1], uv[1:])])


def ridge(uv, line, high, wide, round_=5.0, ends=(0.0, 0.0), power=3):
    """A low fold along `line`, `high` mm: steepest at its top, and gone without a bend `wide` mm away. Within `ends` (parts of its length) it runs out."""
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    fine = CubicSpline(s, line)(np.linspace(0, s[-1], 800))
    far, k = cKDTree(fine).query(uv)
    far = np.sqrt(far**2 + round_**2) - round_
    t = k / (len(fine) - 1)
    soft = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
    t = (soft(t / ends[0]) if ends[0] else 1.0) * (soft((1 - t) / ends[1]) if ends[1] else 1.0)
    return high * np.clip(1 - far / wide, 0, 1) ** power * t


def mask():
    """The black panel below the bumper: from its edge to the plate, back into the grille, and out again to the lip."""
    mask = Skin((0, 760), (150, 620), mirror=(0,), front=1)
    for name, how in (('mask-edge', 2), ('lip', 3), ('mask-foot', 5)):
        mask.add(LINES[name][:, 0], LINES[name][:, 1], LINES[name][:, 2], how)
    for x in np.linspace(0, 260, 8):
        mask.add([x, x], [420, 532], [2286 - x * x * 1.2e-4, 2284 - x * x * 1.2e-4], 3)
    mask.crease(LINES['lip'][:, :2], 14)
    return mask.solve(1.5)


def laid(name, skin):
    """
    A line moved onto its skin, to where the photos still show it at the same place. Moved straight in, a gap that one photo sees from
    the side would shift by as much as the skin is off.
    """
    from cameras import every, project

    told = json.loads((HERE / 'curves.json').read_text())
    photos = every()
    sides = {k: v['side'] for k, v in photos.items()}
    line = LINES[name]
    if skin.u.high > 1000:
        uv = np.stack(onto(line)[:2], 1)
    else:
        uv = line[:, [0, 1]] if skin.front else line[:, [0, 2]]
    first = uv.copy()
    along = np.gradient(uv, axis=0)
    along /= np.maximum(np.linalg.norm(along, axis=1, keepdims=True), 1e-9)
    for _ in range(6):
        left, right = np.zeros((len(uv), 2, 2)), np.zeros((len(uv), 2))
        for crop in told['curves'][name]['views']:
            photo = told['crops'][crop]['photo']
            one, flip = photos[photo], np.array([sides[photo], 1, 1])
            see = lambda p: project(one['camera'], one['size'], p * flip) * 1600 / one['size'][0]
            want, now = see(line), see(skin.place(uv))
            way = np.gradient(want, axis=0)
            across = np.stack([-way[:, 1], way[:, 0]], 1) / np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
            j = np.stack([((see(skin.place(uv + d)) - now) * across).sum(1) for d in ([1, 0], [0, 1])], 1)
            r = ((want - now) * across).sum(1)
            left += j[:, :, None] * j[:, None, :]
            right += j * r[:, None]
        # Along the line nothing is known, so it stays where it was, and nothing runs away.
        hold = along[:, :, None] * along[:, None, :] * 0.05 + np.eye(2) * 0.002
        left += hold
        right += np.einsum('nij,nj->ni', hold, first - uv)
        uv = uv + np.clip(np.linalg.solve(left, right[..., None])[..., 0], -15, 15)
    if told['curves'][name].get('middle'):
        uv[-1, 0] = 0 if line[-1, 2] > 0 or skin.u.high < 1000 else ALONG[-1] - 1e-6
    return skin.place(uv)


def crest(ring, x, z):
    """The places on the ring at (x, z), for what faces up: where it's `x` far out."""
    out = []
    for a, b in zip(x, z):
        v = np.arange(950, 1500, 0.5)
        u = onto([[a, 1100, b]])[0][0]
        p = ring.place(np.stack([np.full(len(v), u), v], 1))
        out.append(p[np.flatnonzero(p[:, 0] >= a)[-1]])
    return np.array(out)


def even(line, n):
    """The same line with `n` places at even steps."""
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    return np.stack([np.interp(np.linspace(0, s[-1], n), s, line[:, k]) for k in range(3)], 1)


def header(glass):
    """The windshield's upper edge on its skin, as one slow curve: near the middle it runs across the photos' view, and point by point it slid along itself."""
    line = laid('windshield-upper', glass)
    side = line[line[:, 0] > 100]
    x = np.linspace(line[0, 0], 0, len(line))
    return glass.place(np.stack([x, np.polyval(np.polyfit(side[:, 0] ** 2, side[:, 2], 1), x * x)], 1))


def tie(moved, homes):
    """Lines that meet still do: each end goes to the middle of all that share it, and takes its line along."""
    told = json.loads((HERE / 'curves.json').read_text())['curves']
    ends = {}
    for name, line in moved.items():
        if name not in told:
            continue
        for k, end in ((0, told[name]['ends'][0]), (-1, told[name]['ends'][1])):
            if end:
                ends.setdefault((end, homes.get(name, 'ring')), []).append((name, k, line[k].copy()))
    for all_ in ends.values():
        middle = np.mean([p for _, _, p in all_], 0)
        for name, k, p in all_:
            fade = ((1 - np.arange(41) / 40) ** 2)[:: 1 if k == 0 else -1, None]
            moved[name] = moved[name] + (middle - p) * fade
    return moved


# Where a line lies. The front pillar and the fender stand 20 to 30 mm above the glass and the hood's end, and the photos see their edges.
HOMES = {'hood-front': 'hood', 'hood-rear': 'hood', 'windshield-upper': 'glass', 'tailgate-side': 'gate', 'tailgate-bottom': 'gate',
         'rear-glass-side': 'gate', 'rear-glass-low': 'gate', 'taillamp-inner': 'gate', 'tail-crease': 'gate', 'mask-foot': 'mask', 'lip': 'mask'}


def write(skins, laid_to, skins_to, pillar):
    """`pillar`: the front pillar's edge at the windshield, as places. Moves the lines onto the skins, says how far their edges are from the photos, and stores both."""
    ring = skins['ring']
    told = json.loads((HERE / 'curves.json').read_text())
    for name, line in LINES.items():
        if name not in told['curves']:
            continue
        u, v, h = onto(line)
        miss = ring(u, v) - h
        near = {'ring': miss}
        for one, (a, b, c) in {'hood': (0, 2, 1), 'glass': (0, 2, 1), 'roof': (0, 2, 1), 'gate': (0, 1, 2)}.items():
            near[one] = skins[one](line[:, a], line[:, b]) - line[:, c] * (-1 if one == 'gate' else 1)
        best = min(near, key=lambda k: np.abs(near[k]).mean())
        vague = f', depth +- {np.median(depth_error(name)):.0f}' if best == 'ring' else ''
        print(f'{name:18} {best:6} {np.sqrt((near[best]**2).mean()):6.1f} mm, at worst {np.abs(near[best]).max():6.1f}{vague}')
    homes = HOMES
    # The black strip's lower edge stands out from the skin, and shape.py says by how much.
    moved = {k: laid(k, skins[homes.get(k, 'ring')]) if k in told['curves'] and k != 'strip-low' else v for k, v in LINES.items()}
    moved['windshield-upper'] = header(skins['glass'])
    moved = tie(moved, homes)
    # Round the tail lamp's lower corner the line runs across every photo's view at once, and its places landed in a heap. So it's one slow curve there, from the
    # tailgate's side up to where the lamp's edge is sure again. Its sharpest place, 633 out, is where the heap's inner ones lie.
    lamp = moved['taillamp-inner']
    k = int(np.argmax(lamp[:, 1] > 945))
    way = np.array([moved['tailgate-side'][0, :2], [642, 850], [635.5, 861], [633, 882], [634, 912], *lamp[k : k + 2, :2]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))])
    lamp[: k + 1] = skins['gate'].place(CubicSpline(s, way)(np.linspace(0, s[-2], k + 1)))
    # The fender's edge at the hood and the front pillar's at the windshield are two slow curves, seen from above. Moved point by point they had waves of 2 to
    # 20 mm, since both run along a crest. So the crest says how high they are.
    side, edge = moved['hood-side'], moved['pillar-a']
    z = np.linspace(side[0, 2], 1400, 25)
    curve = lambda line, low, high, z, deg: np.polyval(np.polyfit(*((line[(line[:, 2] > low) & (line[:, 2] < high)][:, k] - (1000 if k == 2 else 0)) for k in (2, 0)), deg), z - 1000)
    first = crest(ring, curve(side, 1330, 1720, z, 2), z)
    moved['hood-side'] = even(np.vstack([first, side[side[:, 2] > 1405]]), len(side))
    z = np.linspace(edge[0, 2], side[0, 2], len(edge))
    x = np.polyval(np.polyfit((pillar[:, 2] - 800) / 300, pillar[:, 0], 4), (z - 800) / 300)
    x += (moved['hood-side'][0, 0] - x[-1]) * np.clip((z - z[-1]) / 250 + 1, 0, 1) ** 2
    moved['pillar-a'] = crest(ring, x, z)
    moved['seam'] = seam(ring)
    print('Moved onto their skins by at most:', ', '.join(f'{k} {np.linalg.norm(moved[k] - LINES[k], axis=1).max():.0f}' for k in LINES))
    # The check that counts: how far the panels' edges lie from what the photos show, at the car's distance.
    from cameras import every, project

    told = json.loads((HERE / 'curves.json').read_text())
    photos = every()
    sides = {k: v['side'] for k, v in photos.items()}
    every = {}
    for name, line in moved.items():
        if name not in told['curves']:
            continue
        for crop, seen in told['curves'][name]['views'].items():
            c = told['crops'][crop]
            one = photos[c['photo']]
            whole = np.vstack([line, (line * [-1, 1, 1])[-2::-1]]) if told['curves'][name].get('over') else line
            q = project(one['camera'], one['size'], whole * [sides[c['photo']], 1, 1])
            fine = np.concatenate([np.linspace(a, b, 8) for a, b in zip(q[:-1], q[1:])])
            far = np.linalg.norm(np.median(line, 0) * [sides[c['photo']], 1, 1] - np.array(one['camera'][:3]) * 1000)
            miss = [np.linalg.norm(fine - p, axis=1).min() for p in np.array(seen) * c['scale'] + c['at']]
            every.setdefault(c['photo'], []).extend(np.array(miss) * far / one['camera'][6] / one['size'][0])
    for photo, miss in [*every.items(), ('all', np.concatenate(list(every.values())))]:
        print(f'Edges in {photo:14} off by {np.median(miss):4.1f} mm in half of {len(miss)} places, under {np.percentile(miss, 90):5.1f} in nine of ten')
    laid_to.write_text('{\n' + ',\n'.join(f'"{k}": {json.dumps(np.round(v, 1).tolist())}' for k, v in moved.items()) + '\n}\n')
    np.savez_compressed(skins_to, path=PATH, **{f'{k}_{part}': value for k, one in skins.items() for part, value in zip(('at', 'c'), one.store())})

