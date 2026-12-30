# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy"]
# ///
"""
Lays smooth skins through the car's lines:

    uv run assemblies/body/fit/surface.py      # skins.npz, and how far each line is from its skin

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
        from cameras import project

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


def soft(points, n=41):
    points = np.asarray(points, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))])
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(s, points)(np.linspace(0, s[-1], n))


# What no line says, by the published height, the crash test's side view, and the view from behind. See CLAUDE.md.
DITCH = soft([[637, 1427, 485], [612, 1500, 150], [597, 1540, -250], [588, 1553, -650], [578, 1548, -1100], [562, 1527, -1500], [548, 1503, -1790]])
ROOF = soft([[0, 1447, 560], [0, 1499, 300], [0, 1531, 100], [0, 1558, -80], [0, 1577, -280], [0, 1588, -550], [0, 1589, -750], [0, 1584, -1050], [0, 1572, -1300], [0, 1549, -1650], [0, 1538, -1790]])
HOOD = soft([[0, 1057, 1409], [0, 1017, 1629], [0, 976, 1780], [0, 921, 1957], [0, 868, 2090], [0, 831, 2172]])
GLASS = soft([[0, 1447, 560], [0, 1360, 760], [0, 1262, 960], [0, 1150, 1160], [0, 1032, 1345]])


def depth_error(name, pixel=2.5):
    """
    How far each place of a line may be off in the skin's height, when what was read is off by `pixel` of 1,600. A line that all photos
    see from nearly the same side is sharp across and vague in depth, and the skin has to know: such a line must not dent it.
    """
    from cameras import project

    told = json.loads((HERE / 'curves.json').read_text())
    photos = json.loads((HERE / 'cameras.json').read_text())['photos']
    sides = {k: v.get('side', 1) for k, v in json.loads((HERE / 'points.json').read_text())['photos'].items()}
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
FOLDS = [
    ('press-front', pixels([[1290, 868], [1400, 893], [1540, 930]]), 5, 0.05),
    ('press-front', pixels([[1540, 930], [1350, 1012], [1225, 1120]]), 5, 0.05),
    ('press-front', pixels([[1570, 1710], [1660, 1655], [1755, 1610]]), 7, 0.05),
    # The fold along the side, above the handles, which gives all shut lines their kink.
    ('press-f34', pixels([[-250, 655], [0, 630], [300, 598], [700, 555], [1135, 513], [1500, 478], [1785, 452], [1900, 446]], (3750, 2150), 0.6842), 3, 0.05),
]


def laid(name, skin):
    """
    A line moved onto its skin, to where the photos still show it at the same place. Moved straight in, a gap that one photo sees from
    the side would shift by as much as the skin is off.
    """
    from cameras import project

    told = json.loads((HERE / 'curves.json').read_text())
    photos = json.loads((HERE / 'cameras.json').read_text())['photos']
    sides = {k: v.get('side', 1) for k, v in json.loads((HERE / 'points.json').read_text())['photos'].items()}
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
        for k, end in ((0, told[name]['ends'][0]), (-1, told[name]['ends'][1])):
            if end:
                ends.setdefault((end, homes.get(name, 'ring')), []).append((name, k, line[k].copy()))
    for all_ in ends.values():
        middle = np.mean([p for _, _, p in all_], 0)
        for name, k, p in all_:
            fade = ((1 - np.arange(41) / 40) ** 2)[:: 1 if k == 0 else -1, None]
            moved[name] = moved[name] + (middle - p) * fade
    return moved


def make():
    skins = {}
    ring = Skin((0, ALONG[-1]), (150, 1620), mirror=(0, ALONG[-1] - 1e-6))
    on = ['hood-front', 'lamp-upper', 'lamp-lower', 'lamp-back', 'fender-bumper', 'grille-upper', 'grille-lower', 'mask-edge', 'bumper-bottom', 'arch-front-a', 'arch-front-b',
          'slot-outer', 'slot-inner', 'hood-side', 'pillar-a', 'dlo-upper', 'dlo-lower', 'door-front', 'door-mid', 'door-sill', 'door-rear', 'arch-rear-a', 'arch-rear-b', 'sill-low',
          'tailgate-side', 'taillamp-front', 'taillamp-bottom', 'quarter-bumper', 'valance', 'reflector-outer', 'ledge']
    sure = {'arch-rear-a': 6, 'arch-rear-b': 3, 'sill-low': 4, 'bumper-bottom': 4, 'arch-front-a': 3, 'slot-inner': 6, 'grille-upper': 4, 'grille-lower': 5, 'tailgate-side': 4, 'pillar-a': 4, 'ledge': 25, 'valance': 25}
    for name in on:
        ring.add(*onto(LINES[name]), np.clip(depth_error(name), max(5, sure.get(name, 2)), max(14, sure.get(name, 2))))
    ring.add(*onto(DITCH), 8)
    # Both photos from behind look from the same angle, so how far back the bumper reaches is vague. Its overhang is published: 920 mm
    # behind the wheels' middle at -1390 is -2310 for its rearmost part. And nothing is wider than 1,775 mm.
    ring.add(*onto([[x, y, -2306 + x * x * 1.1e-4 + abs(y - 500) * 0.06] for x in (0, 120, 240, 360) for y in (430, 500, 570)]), 2)
    ring.add(*onto([[887, y, z] for z in (1680, 1760) for y in (420, 500, 580)]), 2)
    ring.crease(np.stack(onto(LINES['dlo-lower'][:38])[:2], 1), 14)
    top = np.concatenate([np.stack(onto(LINES['hood-front'][::-1])[:2], 1), np.stack(onto(LINES['lamp-upper'][:14][::-1])[:2], 1), np.stack(onto(LINES['hood-side'][::-1])[:2], 1), np.stack(onto(LINES['pillar-a'][::-1])[:2], 1), np.stack(onto(DITCH)[:2], 1), [[ALONG[-1], 1500]]])
    order = np.argsort(top[:, 0])
    inside = lambda u, v: v < np.interp(u, top[order, 0], top[order, 1]) + 25
    ring.solve(1.5, where=inside)
    # Folds that only show as an edge of light, read off the photo from straight ahead: the light falls to both sides of them.
    for photo, fold, rise, sharp in FOLDS:
        uv = ring.seen(photo, fold)
        ring.add(*uv.T, ring(*uv.T) + rise, 2)
        ring.crease(uv, 12, sharp)
    ring.solve(1.5, where=inside)
    skins['ring'] = ring

    def plane(line):
        line = np.asarray(line)
        return line[:, 0], line[:, 2], line[:, 1]

    hood = Skin((0, 800), (1180, 2300), mirror=(0,))
    for line, how in ((LINES['hood-front'], 1.5), (LINES['hood-side'], 1.5), (LINES['lamp-upper'][:14], 1.5), (LINES['hood-rear'], 4), (HOOD, 6)):
        hood.add(*plane(line), how)
    hood.solve()
    uv = hood.seen('press-front', VEE)
    hood.add(*uv.T, hood(*uv.T) + 4, 2)
    hood.crease(uv, 20, 0.08)
    skins['hood'] = hood.solve()
    glass = Skin((0, 800), (380, 1460), mirror=(0,))
    for line, how in ((LINES['windshield-upper'], 6), (LINES['pillar-a'][:34], 2), (GLASS, 5)):
        glass.add(*plane(line), how)
    skins['glass'] = glass.solve()
    roof = Skin((0, 680), (-1900, 640), mirror=(0,))
    for line, how in ((LINES['windshield-upper'], 6), (DITCH, 6), (ROOF, 6)):
        roof.add(*plane(line), how)
    skins['roof'] = roof.solve(1.5)
    gate = Skin((0, 780), (600, 1500), mirror=(0,), front=-1)
    for name, how in (('tailgate-side', 2), ('tailgate-bottom', 2), ('rear-glass-side', 2), ('rear-glass-low', 2), ('taillamp-inner', 6), ('tail-crease', 2)):
        line = LINES[name]
        gate.add(line[:, 0], line[:, 1], -line[:, 2], how)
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


if __name__ == '__main__':
    skins = make()
    ring = skins['ring']
    for name, line in LINES.items():
        u, v, h = onto(line)
        miss = ring(u, v) - h
        near = {'ring': miss}
        for one, (a, b, c) in {'hood': (0, 2, 1), 'glass': (0, 2, 1), 'roof': (0, 2, 1), 'gate': (0, 1, 2)}.items():
            near[one] = skins[one](line[:, a], line[:, b]) - line[:, c] * (-1 if one == 'gate' else 1)
        best = min(near, key=lambda k: np.abs(near[k]).mean())
        vague = f', depth +- {np.median(depth_error(name)):.0f}' if best == 'ring' else ''
        print(f'{name:18} {best:6} {np.sqrt((near[best]**2).mean()):6.1f} mm, at worst {np.abs(near[best]).max():6.1f}{vague}')
    homes = {'hood-front': 'hood', 'hood-side': 'hood', 'hood-rear': 'hood', 'windshield-upper': 'glass', 'pillar-a': 'glass', 'tailgate-side': 'gate', 'tailgate-bottom': 'gate',
             'rear-glass-side': 'gate', 'rear-glass-low': 'gate', 'taillamp-inner': 'gate', 'tail-crease': 'gate', 'mask-foot': 'mask', 'lip': 'mask'}
    moved = {k: laid(k, skins[homes.get(k, 'ring')]) for k in LINES}
    moved = tie(moved, homes)
    print('Moved onto their skins by at most:', ', '.join(f'{k} {np.linalg.norm(moved[k] - LINES[k], axis=1).max():.0f}' for k in LINES))
    # The check that counts: how far the panels' edges lie from what the photos show, at the car's distance.
    from cameras import project

    told = json.loads((HERE / 'curves.json').read_text())
    photos = json.loads((HERE / 'cameras.json').read_text())['photos']
    sides = {k: v.get('side', 1) for k, v in json.loads((HERE / 'points.json').read_text())['photos'].items()}
    every = {}
    for name, line in moved.items():
        for crop, seen in told['curves'][name]['views'].items():
            c = told['crops'][crop]
            one = photos[c['photo']]
            q = project(one['camera'], one['size'], line * [sides[c['photo']], 1, 1])
            fine = np.concatenate([np.linspace(a, b, 8) for a, b in zip(q[:-1], q[1:])])
            far = np.linalg.norm(np.median(line, 0) * [sides[c['photo']], 1, 1] - np.array(one['camera'][:3]) * 1000)
            miss = [np.linalg.norm(fine - p, axis=1).min() for p in np.array(seen) * c['scale'] + c['at']]
            every.setdefault(c['photo'], []).extend(np.array(miss) * far / one['camera'][6] / one['size'][0])
    for photo, miss in [*every.items(), ('all', np.concatenate(list(every.values())))]:
        print(f'Edges in {photo:14} off by {np.median(miss):4.1f} mm in half of {len(miss)} places, under {np.percentile(miss, 90):5.1f} in nine of ten')
    (HERE / 'laid.json').write_text('{\n' + ',\n'.join(f'"{k}": {json.dumps(np.round(v, 1).tolist())}' for k, v in moved.items()) + '\n}\n')
    np.savez_compressed(HERE / 'skins.npz', path=PATH, **{f'{k}_{part}': value for k, one in skins.items() for part, value in zip(('at', 'c'), one.store())})
