# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy"]
# ///
"""
Lays smooth skins through the car's lines. form.py calls it, with more places per skin. For the hood, nose, and lower panel it's all there is.

A skin is a height over a simple base, as a cubic B-spline with a knot every 14 mm. Of all those that pass near the lines, it
takes the one whose curvature changes the least, as a bent spline of a boat builder does. That makes reflections flow. Where
the car has a crease, the skin may bend there for free.

`ring` is the height over a wall that goes around half the car, `hood`, `glass`, `roof`, and `gate` are heights over a plane.
"""
import json
from pathlib import Path

import numpy as np
from scipy.interpolate import BSpline
from scipy.sparse import csr_matrix, diags, kron, vstack
from scipy.sparse.linalg import splu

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
        self.front = front
        self.u, self.v = Axis(*u, step), Axis(*v, step)
        self.rows, self.right, self.creases = [], [], []
        for end in mirror:
            # Level across the car's middle.
            vs = np.linspace(self.v.low, self.v.high, self.v.n * 2)
            for order, w in ((1, 1000), (3, 1000 * step * step)):
                self.rows.append(kron(self.u.at([end], order), self.v.at(vs)) * w)
                self.right.append(np.zeros(len(vs)))

    def pick(self, u, v, du=0, dv=0):
        a, b = self.u.at(u, du), self.v.at(v, dv)
        n = a.shape[0]
        return csr_matrix((np.concatenate([(a[i].data[:, None] * b[i].data).ravel() for i in range(n)]), (np.repeat(np.arange(n), [a[i].nnz * b[i].nnz for i in range(n)]), np.concatenate([(a[i].indices[:, None] * self.v.n + b[i].indices).ravel() for i in range(n)]))), shape=(n, self.u.n * self.v.n))

    def add(self, u, v, h, sure=1.5, du=0, dv=0):
        sure = np.broadcast_to(np.asarray(sure, float), np.shape(u))
        self.rows.append(diags(1 / sure) @ self.pick(u, v, du, dv))
        self.right.append(np.asarray(h, float) / sure)

    def crease(self, points, wide=16, free=0.02):
        self.creases.append((np.asarray(points, float), wide, free))

    def solve(self, stiff=0.1, plate=0.02, where=None):
        """`where(u, v)` is 1 where the skin matters: outside, it's only held loosely."""
        u = (self.u.knots[3:-4] + self.u.knots[4:-3]) / 2
        v = (self.v.knots[3:-4] + self.v.knots[4:-3]) / 2
        U, V = np.meshgrid(u, v, indexing='ij')
        w = np.ones(U.shape)
        for points, wide, free in self.creases:
            fine = np.concatenate([np.linspace(a, b, 12) for a, b in zip(points[:-1], points[1:])])
            far = np.min((U[..., None] - fine[:, 0]) ** 2 + (V[..., None] - fine[:, 1]) ** 2, axis=2) ** 0.5
            w = np.minimum(w, free + (1 - free) * np.clip((far - wide * 0.4) / wide, 0, 1) ** 2)
        if where is not None:
            w = w * np.where(where(U, V), 1, 0.05)
        w = diags(np.sqrt(w.ravel()))
        cell = np.sqrt((u[1] - u[0]) * (v[1] - v[0]))
        scale = 120.0
        A = {k: self.u.at(u, k) for k in range(4)}
        B = {k: self.v.at(v, k) for k in range(4)}
        rows = list(self.rows)
        for i, j, many in ((3, 0, 1), (2, 1, 3), (1, 2, 3), (0, 3, 1)):
            rows.append(w @ kron(A[i], B[j]) * np.sqrt(many) * cell * scale * scale * stiff / 10)
        for i, j, many in ((2, 0, 1), (1, 1, 2), (0, 2, 1)):
            rows.append(w @ kron(A[i], B[j]) * np.sqrt(many) * cell * scale * plate * stiff)
        big = csr_matrix(vstack(rows))
        right = np.concatenate([*self.right, np.zeros(big.shape[0] - sum(len(r) for r in self.right))])
        normal = (big.T @ big).tocsc()
        self.c = splu(normal + diags(np.full(normal.shape[0], 1e-9)).tocsc(), permc_spec='MMD_AT_PLUS_A', options={'SymmetricMode': True}, diag_pivot_thresh=0.01).solve(big.T @ right).reshape(self.u.n, self.v.n)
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
# 25 to 40 mm above it, as the photo from straight ahead shows. Behind -1300 it's where three photos from behind see it, two of them of this
# car: they agree within 2 to 5 pixels of 1,600. By eye it had been 50 mm too low there, with a dent in front of the spoiler.
SEAM = np.array([[600, 1424, 470], [572, 1468, 300], [545, 1528, 0], [530, 1556, -400], [520, 1555, -800], [517, 1553, -1100], [518, 1552, -1300], [517, 1545, -1400], [512, 1536, -1500], [505, 1527, -1600], [500, 1517, -1700], [499, 1508, -1815]], float)


def seam(ring):
    """The roof's seam in space: where the side's skin is as far out as `SEAM` says."""
    z = np.linspace(SEAM[0, 2], SEAM[-1, 2], 41)
    x = np.interp(-z, -SEAM[:, 2], SEAM[:, 0])
    x = np.convolve(np.pad(x, 4, mode='reflect', reflect_type='odd'), np.hanning(11)[1:-1] / np.hanning(11)[1:-1].sum(), 'valid')
    u = np.arange(ALONG[np.argmin(np.abs(PATH[:, 1] - 700) + 1e6 * (PATH[:, 0] < 700))], ALONG[-1] - 500, 6.0)
    uv = np.stack(np.meshgrid(u, np.arange(1330, 1600, 2.0), indexing='ij'), -1).reshape(-1, 2)
    places = ring.place(uv)
    return places[[np.argmin((places[:, 0] - a) ** 2 + (places[:, 2] - b) ** 2) for a, b in zip(x, z)]]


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
# The V goes on below the hood's gap, to the emblem.
VEE_LOW = pixels([[285, 766], [360, 680], [440, 590]])


def ridge(uv, line, tops, wide=110.0, soft=6.0):
    """How high a fold stands over the smooth skin: a roof along `line`, from `tops[0]` mm at its first point to `tops[1]` at its last, that ends `wide` mm away."""
    uv, line = np.asarray(uv, float), np.asarray(line, float)
    along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    best, top = np.full(len(uv), 1e12), np.zeros(len(uv))
    for a, b, s0, s1 in zip(line[:-1], line[1:], along[:-1], along[1:]):
        t = np.clip(((uv - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
        far = ((uv - a - t[:, None] * (b - a)) ** 2).sum(1)
        part = (s0 + t * (s1 - s0)) / along[-1]
        top = np.where(far < best, tops[0] + (tops[1] - tops[0]) * part * part * (3 - 2 * part), top)
        best = np.minimum(best, far)
    return top * np.exp(-(np.sqrt(best + soft * soft) - soft) / wide * 1.6)
NOSE = (0, 1320), (150, 1100)
NOSE_LINES = ('hood-front', 'lamp-upper', 'lamp-lower', 'lamp-back', 'fender-bumper', 'grille-upper', 'grille-lower', 'mask-edge', 'bumper-bottom', 'arch-front-a', 'slot-outer', 'slot-inner', 'drl-outer', 'drl-inner')
# Read off a cut-out of the photo from straight ahead: 1,700 pixels wide from (3350, 2300), drawn 760 wide.
front = lambda points: pixels(points, (3350, 2300), 1700 / 760)
HIP = front([[566, 252], [520, 284], [470, 314], [420, 342]])
CHIN = front([[528, 550], [562, 523], [600, 499], [626, 482]])


def nose(ring):
    """
    The front bumper, with a knot every 7 mm and its folds: from the slot's top to the black panel's corner (the hip, which is
    round), and at the foot (the chin). `ring` is too stiff for it: it runs through the lines' average, like a balloon.
    """
    skin = Skin(*NOSE, step=7, mirror=(0,))
    line = {}
    for name in NOSE_LINES:
        line[name] = u, v, h = onto(LINES[name])
        # How far out the wheel's edge is comes from the photo from straight ahead (`sure` in curves.json), so it's no guess.
        skin.add(u, v, h, 2.5 if name == 'arch-front-a' else np.clip(depth_error(name) * 0.5, 2.0, 9.0))
    # Behind the wheel's edge and above the lamps the big skin rules.
    us, vs = (a.ravel() for a in np.meshgrid(np.arange(20, 1320, 24.0), np.arange(160, 1100, 24.0), indexing='ij'))
    back = us > np.interp(vs, [220, 370, 652, 736, 1100], [1100, 1100, 1225, 1020, 1210])
    skin.add(us[back], vs[back], ring(us[back], vs[back]), 0.7)
    top = (vs > 960) & ~back
    skin.add(us[top], vs[top], ring(us[top], vs[top]), 25)
    slot = {k: np.stack(line[k][:2], 1) for k in ('slot-outer', 'slot-inner', 'drl-outer', 'drl-inner')}
    for one in slot.values():
        skin.crease(one, 10, 0.004)
    # Between the slot's edges is a hole, so the paint may step there.
    middle = (slot['slot-outer'][::4] + slot['slot-inner'][::4]) / 2
    skin.crease(np.vstack([middle, (slot['drl-outer'][::4] + slot['drl-inner'][::4]) / 2]), 14, 0.004)
    skin.crease(np.stack(line['mask-edge'][:2], 1), 8, 0.05)
    skin.solve(0.35)
    ends = lambda uv, a, b: np.linspace(a, b, len(uv))
    for name, fold, rise in (('hip', HIP, 13.0), ('chin', CHIN, 9.0)):
        uv = skin.seen('press-front', fold)
        flat = skin(*uv.T)
        height = ends(uv, flat[0], flat[-1]) if name == 'hip' else flat
        skin.add(*uv.T, np.maximum(height, flat) + rise * np.sin(np.linspace(0.15, 0.85, len(uv)) * np.pi), 1.5)
        skin.crease(uv, *((22, 0.05) if name == 'hip' else (7, 0.006)))
        print(f'{name}: {np.round(uv).astype(int).tolist()}')
    skin.solve(0.35)
    for name in NOSE_LINES:
        u, v, h = line[name]
        print(f'  nose, {name:14} {np.sqrt(((skin(u, v) - h) ** 2).mean()):5.1f} mm off, depth +- {np.median(depth_error(name)):.0f}')
    return skin


TAIL = (4150, ALONG[-1]), (150, 1000)
TAIL_LINES = {'arch-rear-a': 1.2, 'valance': 2, 'ledge': 3, 'strip-low': 14, 'bumper-corner': 2}


def tail_top(u):
    """How high the rear bumper reaches at `u`: to the side panel, and then to the lamp."""
    line = np.vstack([np.stack(onto(LINES[k])[:2], 1) for k in ('quarter-bumper', 'taillamp-bottom')])
    line = line[np.argsort(line[:, 0])]
    return np.interp(u, *line.T)


def tail(ring):
    """
    The rear bumper, with a knot every 7 mm and the crisp corner beside the reflector. `ring` had only the lines around the side to go
    by, and one of them, the wheel's edge, was read off photos from the side, which don't say how far out it is: 35 mm too far in, so
    the side was bent in. Now its edges come from this car's own photos, and between the wheel and the corner the side is straight
    along the car, with a slight bulge, as its reflections are: photos show the ground up to 640 mm high, and above it the sky.
    """
    skin = Skin(*TAIL, step=7, mirror=(ALONG[-1] - 1e-6,))
    line = {}
    for name, sure in TAIL_LINES.items():
        line[name] = u, v, h = onto(LINES[name])
        skin.add(u, v, h, sure)
    # Above its gap the side panel and the lamp rule.
    us, vs = (a.ravel() for a in np.meshgrid(np.arange(4155, ALONG[-1], 16.0), np.arange(160, 1000, 16.0), indexing='ij'))
    over = vs > tail_top(us) + 8
    skin.add(us[over], vs[over], ring(us[over], vs[over]), np.where(us[over] < 4860, 0.8, 4))
    # The side, from the wheel to the corner.
    a, b = (np.asarray(LINES[k]) for k in ('arch-rear-a', 'bumper-corner'))
    places = []
    for y in np.arange(300, 641, 34.0):
        p, q = (np.array([np.interp(y, one[::-1, 1], one[::-1, k]) for k in (0, 2)]) for one in (a, b))
        out = np.array([-(q - p)[1], (q - p)[0]]) / np.linalg.norm(q - p)
        for t in np.linspace(0.12, 0.9, 9):
            x, z = p + (q - p) * t + out * 5 * 4 * t * (1 - t)
            if y > np.interp(-z, -LINES['valance'][:, 2], LINES['valance'][:, 1]) + 12:
                places.append([x, y, z])
    skin.add(*onto(places), 3)
    # The rear face, from its upper edge to the black strip.
    low, high = LINES['valance'][::-1], LINES['ledge'][::-1]
    for x in np.arange(0, 521, 40.0):
        p, q = ([np.interp(x, one[:, 0], one[:, k]) for k in (1, 2)] for one in (low, high))
        skin.add(*onto([[x, p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t - 12 * t * (1 - t)] for t in (0.25, 0.5, 0.75)]), 3)
    corner = np.stack(line['bumper-corner'][:2], 1)
    skin.crease(corner[corner[:, 1] < 720], 20, 0.002)
    skin.solve(1.2)
    for name in TAIL_LINES:
        u, v, h = line[name]
        print(f'  tail, {name:15} {np.sqrt(((skin(u, v) - h) ** 2).mean()):5.1f} mm off')
    print(f'  tail, side            {np.sqrt(((skin(*onto(places)[:2]) - onto(places)[2]) ** 2).mean()):5.1f} mm off')
    return skin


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


def make(forms, finer):
    """`forms`: more places per skin, as (u, v, height), that count more than lines whose depth is vague.
    `finer(name, skin)` may add detail to one before its neighbors are laid beside it."""
    skins = {}
    more = lambda name, skin: skin.add(*forms[name], 0.8 if len(forms[name][0]) > 500 else 1.5) if name in forms else None
    ring = Skin((0, ALONG[-1]), (150, 1620), mirror=(0, ALONG[-1] - 1e-6))
    on = ['hood-front', 'lamp-upper', 'lamp-lower', 'lamp-back', 'fender-bumper', 'grille-upper', 'grille-lower', 'mask-edge', 'bumper-bottom', 'arch-front-a', 'arch-front-b',
          'slot-outer', 'slot-inner', 'hood-side', 'pillar-a', 'dlo-upper', 'dlo-lower', 'door-front', 'door-mid', 'door-sill', 'door-rear', 'arch-rear-a', 'arch-rear-b', 'sill-low',
          'tailgate-side', 'taillamp-front', 'taillamp-bottom', 'taillamp-inner', 'quarter-bumper', 'valance', 'reflector-outer', 'ledge', 'bumper-corner']
    sure = {'taillamp-inner': 6, 'arch-rear-a': 6, 'arch-rear-b': 3, 'sill-low': 4, 'bumper-bottom': 4, 'arch-front-a': 3, 'slot-inner': 6, 'grille-upper': 4, 'grille-lower': 5, 'tailgate-side': 4, 'pillar-a': 4, 'ledge': 25, 'valance': 25}
    for name in on:
        ring.add(*onto(LINES[name]), np.clip(depth_error(name), max(5, sure.get(name, 2)), max(14, sure.get(name, 2))))
    # Both photos from behind look from the same angle, so how far back the bumper reaches is vague. Its overhang is published: 920 mm
    # behind the wheels' middle at -1390 is -2310 for its rearmost part. And nothing is wider than 1,775 mm.
    ring.add(*onto([[x, y, -2306 + x * x * 1.1e-4 + abs(y - 500) * 0.06] for x in (0, 120, 240, 360) for y in (430, 500, 570)]), 2)
    ring.add(*onto([[887, y, z] for z in (1680, 1760) for y in (420, 500, 580)]), 2)
    ring.crease(np.stack(onto(LINES['dlo-lower'][:38])[:2], 1), 14)
    top = np.concatenate([np.stack(onto(LINES['hood-front'][::-1])[:2], 1), np.stack(onto(LINES['lamp-upper'][:14][::-1])[:2], 1), np.stack(onto(LINES['hood-side'][::-1])[:2], 1), np.stack(onto(LINES['pillar-a'][::-1])[:2], 1), np.array([[1810, 1420], [2300, 1530], [3300, 1580], [4300, 1530]]), [[ALONG[-1], 1500]]])
    order = np.argsort(top[:, 0])
    inside = lambda u, v: v < np.interp(u, top[order, 0], top[order, 1]) + 25
    more('ring', ring)
    ring.solve(1.5, where=inside)
    skins['ring'] = ring = finer('ring', ring)

    def plane(line):
        line = np.asarray(line)
        return line[:, 0], line[:, 2], line[:, 1]

    hood = Skin((0, 800), (1180, 2300), mirror=(0,))
    side = LINES['hood-side']
    for line, how in ((LINES['hood-front'], 1.5), (side[side[:, 2] > LINES['hood-rear'][0, 2]], 1.5), (LINES['lamp-upper'][:14], 1.5), (LINES['hood-rear'], 2), (LINES['hood-fold'], 1.5), (FIELD, 5)):
        hood.add(*plane(line), how)
    # In front of the wipers it lies flatter, from a fold on.
    hood.crease(LINES['hood-fold'][:, [0, 2]], 16, 0.05)
    hood.solve()
    from form import Fine

    u, v = np.linspace(0, 800, 201), np.linspace(1180, 2300, 281)
    flat = np.stack(np.meshgrid(u, v, indexing='ij'), -1).reshape(-1, 2)
    line = hood.seen('press-front', VEE)
    line = np.vstack([line[0] + (line[0] - line[1]) * 0.5, line])
    skins['hood'] = Fine(hood, u, v, (hood(*flat.T) + ridge(flat, line, (10, 3), 90, 1.5) + ridge(flat, LINES['hood-fold'][::-1][:, [0, 2]], (8, 4), 55, 1.5)).reshape(len(u), -1))
    glass = Skin((0, 800), (380, 1460), mirror=(0,))
    for line, how in ((LINES['windshield-upper'], 6), (LINES['pillar-a'][:34], 2)):
        glass.add(*plane(line), how)
    more('glass', glass)
    skins['glass'] = glass.solve()
    roof = Skin((0, 680), (-1900, 640), mirror=(0,))
    for line, how in ((LINES['windshield-upper'], 6), (seam(ring), 1)):
        roof.add(*plane(line), how)
    more('roof', roof)
    skins['roof'] = roof.solve(1.5)
    gate = Skin((0, 780), (600, 1500), mirror=(0,), front=-1)
    for name, how in (('tailgate-side', 2), ('tailgate-bottom', 2), ('rear-glass-side', 2), ('rear-glass-low', 2), ('taillamp-inner', 6), ('tail-crease', 2)):
        line = LINES[name]
        gate.add(line[:, 0], line[:, 1], -line[:, 2], how)
    more('gate', gate)
    gate.crease(LINES['rear-glass-low'][:, :2], 14)
    gate.crease(LINES['tail-crease'][:, :2], 14)
    skins['gate'] = gate.solve(0.6)
    # The black panel below the bumper: from its edge to the plate, back into the grille, and out again to the lip.
    mask = Skin((0, 760), (150, 620), mirror=(0,), front=1)
    for name, how in (('mask-edge', 2), ('lip', 3), ('mask-foot', 5)):
        mask.add(LINES[name][:, 0], LINES[name][:, 1], LINES[name][:, 2], how)
    for x in np.linspace(0, 260, 8):
        mask.add([x, x], [420, 532], [2286 - x * x * 1.2e-4, 2284 - x * x * 1.2e-4], 3)
    mask.crease(LINES['lip'][:, :2], 14)
    skins['mask'] = mask.solve(1.5)
    return skins


HOMES = {'hood-front': 'hood', 'hood-side': 'hood', 'hood-rear': 'hood', 'windshield-upper': 'glass', 'pillar-a': 'glass', 'tailgate-side': 'gate', 'tailgate-bottom': 'gate',
         'rear-glass-side': 'gate', 'rear-glass-low': 'gate', 'taillamp-inner': 'gate', 'tail-crease': 'gate', 'mask-foot': 'mask', 'lip': 'mask'}


def write(skins, laid_to, skins_to):
    """Moves the lines onto the skins, says how far their edges are from the photos, and stores both."""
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
    moved = tie(moved, homes)
    # The front pillar's edge is one slow curve. Moved point by point it had waves of 2 to 6 mm, which show against the sky.
    edge = moved['pillar-a']
    last = int(np.argmax(edge[:, 2] > 1230))
    z = (edge[:last, 2] - 850) / 400
    edge[:last, :2] = np.stack([np.polyval(np.polyfit(z, edge[:last, k], 3), z) for k in (0, 1)], 1)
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

