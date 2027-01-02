"""
Painted panels: pieces cut out of one smooth, fitted skin, so that light runs across a gap as on a real car.

`load(path)` reads the skins that a fit stored (assemblies/body/fit/surface.py). A `Skin` gives a place and its exact normal for
two coordinates, so a panel's shading never comes from its triangles. Millimeters in the car's axes [left, up, front]; `car` turns
that into a build's frame.
"""
import math

import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt


def car(p):
    """[left, up, front] to a build's frame (X to the rear, Y to the right, Z up)."""
    return Vector((-p[2], -p[0], p[1]))


def cubic(t, order=0):
    if order == 0:
        return np.stack([(1 - t) ** 3, 3 * t**3 - 6 * t**2 + 4, -3 * t**3 + 3 * t**2 + 3 * t + 1, t**3], -1) / 6
    return np.stack([-((1 - t) ** 2), 3 * t**2 - 4 * t, -3 * t**2 + 2 * t + 1, t**2], -1) / 2


class Skin:
    """`shape` turns (u, v, h) into a place: over a wall around the car, or over a plane."""

    def __init__(self, at, c, kind, path=None):
        self.u0, self.u1, self.nu, self.v0, self.v1, self.nv = at
        self.c, self.kind = c.astype(float), kind
        self.du, self.dv = (self.u1 - self.u0) / self.nu, (self.v1 - self.v0) / self.nv
        if path is not None:
            self.path = path
            self.along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
            way = np.gradient(path, axis=0)
            self.turn = np.unwrap(np.arctan2(way[:, 0], way[:, 1]))

    def height(self, u, v):
        """The height, and how it changes along u and v."""
        a, b = np.clip((u - self.u0) / self.du, 0, self.nu - 1e-9), np.clip((v - self.v0) / self.dv, 0, self.nv - 1e-9)
        i, j = a.astype(int), b.astype(int)
        s, t = a - i, b - j
        box = self.c[i[:, None, None] + np.arange(4)[None, :, None], j[:, None, None] + np.arange(4)[None, None]]
        su, tu, sv, tv = cubic(s), cubic(s, 1) / self.du, cubic(t), cubic(t, 1) / self.dv
        return [np.einsum('ni,nij,nj->n', p, box, q) for p, q in ((su, sv), (tu, sv), (su, tv))]

    def __call__(self, uv, lift=0):
        """Places, normals, and the two directions along the skin, for an array of (u, v). `lift` moves out along the normal."""
        uv = np.asarray(uv, float).reshape(-1, 2)
        u, v = uv.T
        h, hu, hv = self.height(u, v)
        n = len(u)
        if self.kind == 'wall':
            turn = np.interp(u, self.along, self.turn)
            bend = np.interp(u, self.along, np.gradient(self.turn, self.along))
            way = np.stack([np.sin(turn), np.zeros(n), np.cos(turn)], 1)
            out = np.stack([-np.cos(turn), np.zeros(n), np.sin(turn)], 1)
            base = np.stack([np.interp(u, self.along, self.path[:, 0]), v, np.interp(u, self.along, self.path[:, 1])], 1)
            place = base + out * h[:, None]
            # `out` turns by `bend` along the way.
            a = way * (1 + h * bend)[:, None] + out * hu[:, None]
            b = np.array([0, 1, 0]) + out * hv[:, None]
        else:
            zero = np.zeros(n)
            one = np.ones(n)
            place, a, b = {
                'top': lambda: (np.stack([u, h, v], 1), np.stack([one, hu, zero], 1), np.stack([zero, hv, one], 1)),
                'rear': lambda: (np.stack([u, v, -h], 1), np.stack([one, zero, -hu], 1), np.stack([zero, one, -hv], 1)),
                'front': lambda: (np.stack([u, v, h], 1), np.stack([one, zero, hu], 1), np.stack([zero, one, hv], 1)),
            }[self.kind]()
        normal = np.cross(a, b)
        normal /= np.linalg.norm(normal, axis=1, keepdims=True)
        flip = {'wall': 1, 'top': np.sign(normal[:, 1:2]), 'rear': -np.sign(normal[:, 2:3]), 'front': np.sign(normal[:, 2:3])}[self.kind]
        if self.kind == 'wall':
            flip = np.sign((normal * out).sum(1, keepdims=True))
        normal = normal * flip
        return place + normal * np.reshape(lift, (-1, 1)), normal, a, b

    def onto(self, p):
        """Places near the skin to its (u, v)."""
        p = np.asarray(p, float).reshape(-1, 3)
        if self.kind != 'wall':
            return p[:, [0, 2]] if self.kind == 'top' else p[:, [0, 1]]
        k = np.argmin(((self.path[None] - p[:, None, [0, 2]]) ** 2).sum(2), 1)
        turn = self.turn[k]
        rel = p[:, [0, 2]] - self.path[k]
        return np.stack([self.along[k] + rel[:, 0] * np.sin(turn) + rel[:, 1] * np.cos(turn), p[:, 1]], 1)

    def seen(self, eye, ways, start):
        """Where rays from `eye` meet the skin, as (u, v): Newton from `start`, one guess for all."""
        eye, ways = np.asarray(eye, float), np.asarray(ways, float)
        uv = np.repeat(np.asarray(start, float)[None], len(ways), 0)
        far = np.linalg.norm(self(uv)[0] - eye, axis=1)
        for _ in range(60):
            place, _, a, b = self(uv)
            miss = eye + ways * far[:, None] - place
            step = np.linalg.solve(np.stack([a, b, -ways], 2), miss[..., None])[..., 0]
            step = np.clip(step, -120, 120)
            uv += step[:, :2]
            far += step[:, 2]
        return uv


class Both:
    """A skin over the car's middle, for a sheet that differs on its two sides: u below 0 is the mirror picture."""

    def __init__(self, skin):
        self.skin = skin

    def __call__(self, uv, lift=0):
        uv = np.asarray(uv, float).reshape(-1, 2)
        hand = np.where(uv[:, :1] < 0, -1.0, 1.0)
        place, normal, a, b = self.skin(np.abs(uv) * [1, 0] + uv * [0, 1], lift)
        flip = np.concatenate([hand, np.ones((len(uv), 2))], 1)
        # A step along u goes the other way over there.
        return place * flip, normal * flip, a * flip * hand, b * flip


def load(path):
    data = np.load(path)
    kinds = {'ring': 'wall', 'gate': 'rear', 'mask': 'front'}
    return {k[:-3]: Skin(data[k], data[k[:-3] + '_c'], kinds.get(k[:-3], 'top'), data['path'] if k == 'ring_at' else None) for k in data.files if k.endswith('_at')}


# ---------------------------------------------------------------- Outlines, as arrays of (u, v)


def join(*parts, near=1e-6):
    """Lines one after another into one closed outline, without the doubled ends."""
    out = []
    for part in parts:
        for p in np.asarray(part, float):
            if not out or np.linalg.norm(p - out[-1]) > max(near, 0.5):
                out.append(p)
    while np.linalg.norm(out[0] - out[-1]) < 0.5:
        out.pop()
    return np.array(out)


def even(line, step, closed=False):
    """Points at even steps. Keeps corners sharper than 25 degrees."""
    line = np.asarray(line, float)
    if closed:
        line = np.vstack([line, line[:1]])
    d = np.diff(line, axis=0)
    size = np.linalg.norm(d, axis=1)
    line, d, size = line[np.r_[True, size > 1e-9]], d[size > 1e-9], size[size > 1e-9]
    way = d / size[:, None]
    along = np.r_[0, np.cumsum(size)]
    keep = [0] + [i + 1 for i in range(len(way) - 1) if way[i] @ way[i + 1] < math.cos(math.radians(25))] + [len(line) - 1]
    out = []
    for a, b in zip(keep[:-1], keep[1:]):
        n = max(1, round((along[b] - along[a]) / step))
        for s in np.linspace(along[a], along[b], n + 1)[:-1]:
            out.append([np.interp(s, along, line[:, k]) for k in (0, 1)])
    if not closed:
        out.append(line[-1])
    return np.array(out)


def rounded(loop, radius, steps=5, axis=None):
    """Round corners. `radius`: one for all, for corners sharper than 25 degrees. Those on u = `axis` stay: the other half follows there."""
    loop = np.asarray(loop, float)
    out = []
    n = len(loop)
    for i in range(n):
        p, a, b = loop[i], loop[i - 1] - loop[i], loop[(i + 1) % n] - loop[i]
        la, lb = np.linalg.norm(a), np.linalg.norm(b)
        a, b = a / la, b / lb
        half = math.acos(max(-1, min(1, a @ b))) / 2
        if half > math.radians(77) or radius <= 0 or (axis is not None and abs(p[0] - axis) < 1):
            out.append(p)
            continue
        reach = min(radius / math.tan(half), la * 0.45, lb * 0.45)
        for t in np.linspace(0, 1, steps + 1):
            out.append((1 - t) ** 2 * (p + a * reach) + 2 * t * (1 - t) * p + t * t * (p + b * reach))
    return np.array(out)


def area(loop):
    x, y = np.asarray(loop).T
    return float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y) / 2)


def inside(loop, points):
    points = np.atleast_2d(points)
    a, b = loop, np.roll(loop, -1, 0)
    hit = np.zeros(len(points), bool)
    for p, q in zip(a, b):
        if p[1] == q[1]:
            continue
        cross = (p[1] > points[:, 1]) != (q[1] > points[:, 1])
        hit ^= cross & (points[:, 0] < (q[0] - p[0]) * (points[:, 1] - p[1]) / (q[1] - p[1]) + p[0])
    return hit


def edge_far(loop, points):
    a, b = loop, np.roll(loop, -1, 0)
    best = np.full(len(points), 1e9)
    for p, q in zip(a, b):
        d = q - p
        t = np.clip(((points - p) @ d) / max(d @ d, 1e-9), 0, 1)
        best = np.minimum(best, np.linalg.norm(points - p - t[:, None] * d, axis=1))
    return best


def moved(skin, loop, by, lift=0.0, round_=0):
    """An outline moved `by` mm into its own side, measured on the skin."""
    loop = np.asarray(loop, float)
    sign = 1 if area(loop) > 0 else -1
    _, normal, a, b = skin(loop)

    def across(d):
        """From a step along the outline to the step into it."""
        t = a * d[:, :1] + b * d[:, 1:]
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        side = np.cross(normal, t)
        # Which way round the skin's coordinates go, seen from outside.
        hand = np.sign((np.cross(a, b) * normal).sum(1, keepdims=True))
        return side * hand * sign

    before, after = across(loop - np.roll(loop, 1, 0)), across(np.roll(loop, -1, 0) - loop)
    m = before + after
    m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9)
    m = m * (by / np.maximum(0.45, (m * before).sum(1, keepdims=True)))
    g = np.stack([np.stack([(a * a).sum(1), (a * b).sum(1)], 1), np.stack([(a * b).sum(1), (b * b).sum(1)], 1)], 1)
    r = np.stack([(a * m).sum(1), (b * m).sum(1)], 1)
    return loop + np.linalg.solve(g, r[..., None])[..., 0]


def panel(geo, skin, mat, outline, holes=(), gap=3.6, edge=1.6, flange=11, grid=17, thick=0, lift=0.0, corner=3, step=9, mirror=False, back=None, bump=None, folds=4.0, hem=None):
    """
    A pressed panel: the skin within `outline`, half a `gap` smaller, with its edge rolled in by the radius `edge` and folded in by
    `flange` mm, as the hem of a door. `thick` draws its back too, that far behind. `holes` have the same edge. `mirror`: also the other
    half, for a panel across the car's middle, whose outline has one side on u = 0, or on the u that `mirror` says. `bump(places, normals, uv)` may change both.
    `hem`: {'wide': how far the outer edge folds back behind the panel, 'slots': [(u, v), …] where water runs out, 'long': their length}.
    """
    geo.details.update(['hem'])
    loops = [np.asarray(l, float) for l in (outline, *holes)]
    loops = [l if (area(l) > 0) == (k == 0) else l[::-1] for k, l in enumerate(loops)]
    axis = 0.0 if mirror is True else None if mirror is False else mirror
    loops = [even(rounded(l, corner, axis=axis), step, True) for l in loops]
    middle = [np.abs(l[:, 0] - axis) < 1.0 if mirror is not False else np.zeros(len(l), bool) for l in loops]

    def shrink(l, by, flat):
        new = moved(skin, l, by)
        if mirror is not False and flat.any():
            # On the car's middle a point only moves along it.
            new[flat, 0] = axis
        return new

    rows = []
    for angle in (90, 60, 30, 0):
        a = math.radians(angle)
        rows.append((gap / 2 + edge * (1 - math.cos(a)), edge * (1 - math.sin(a)), a))
    rows.append((gap / 2, edge + flange, 0.0))
    inner = [shrink(l, rows[0][0], f) for l, f in zip(loops, middle)]
    # The field: a grid within, away from the edge.
    low, high = inner[0].min(0), inner[0].max(0)

    def lattice(grid):
        us = np.arange(low[0] + grid * 0.37, high[0], grid)
        vs = np.arange(low[1] + grid * 0.41, high[1], grid * 0.87)
        return np.array([(u + (grid / 2 if k % 2 else 0), v) for k, v in enumerate(vs) for u in us]).reshape(-1, 2)

    field = lattice(grid)
    if len(field) and folds:
        # Three times as many where the skin turns by more than `folds` degrees within a triangle: at folds and bowls. At 2.5 the body's file was a seventh bigger, and looked the same.
        tight = lattice(grid / 3)

        def way(uv):
            p, n, *_ = skin(uv)
            return bump(p, n, uv)[1] if bump else n

        here = way(tight)
        turn = lambda uv, n, far: np.min([(way(uv + d) * n).sum(1) for d in np.array([[1, 0], [-1, 0], [0, 1], [0, -1]]) * far], 0)
        fold = turn(tight, here, grid / 2) < math.cos(math.radians(folds))
        # And again three times as many along a crisp fold: wider triangles would draw it as a staircase.
        crisp = tight[fold][turn(tight[fold], here[fold], grid / 5) < math.cos(math.radians(folds))]
        field = np.vstack([field, tight[fold], *(crisp + np.array(d) * grid / 9 for d in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)))])
        _, one = np.unique(np.round(field / (grid / 10)).astype(int), axis=0, return_index=True)
        field = field[np.sort(one)]
    if len(field):
        good = inside(inner[0], field)
        for hole in inner[1:]:
            good &= ~inside(hole, field)
        for l in inner:
            good[good] &= edge_far(l, field[good]) > step * 0.62
        field = field[good]
    points = np.vstack([*inner, field])
    edges = []
    base = 0
    for l in inner:
        edges += [(base + i, base + (i + 1) % len(l)) for i in range(len(l))]
        base += len(l)
    found, _, tris, back_ids, *_ = delaunay_2d_cdt([Vector(p) for p in points], edges, [], 0, 1e-7)
    found = np.array([list(p) for p in found])
    tris = np.array([t for t in tris if len(t) == 3])
    centers = found[tris].mean(1)
    good = inside(inner[0], centers)
    for hole in inner[1:]:
        good &= ~inside(hole, centers)
    tris = tris[good]

    def put(places, normals, faces, name):
        for flip in ((1, -1) if mirror is not False else (1,)):
            scale = np.array([flip, 1, 1])
            # To the build's frame. It's a turn and no mirror, so only `flip` changes the way round.
            p, n = [car(q) for q in places * scale], [car(q) for q in normals * scale]
            ready = []
            for f in faces:
                w = (p[f[1]] - p[f[0]]).cross(p[f[2]] - p[f[0]])
                m = n[f[0]] + n[f[1]] + n[f[2]]
                ready.append(tuple(f) if w.dot(m) > 0 else tuple(f[::-1]))
            geo.add(p, ready, name, n)

    place, normal, *_ = skin(found, lift)
    if bump:
        place, normal = bump(place, normal, found)
    put(place, normal, tris.tolist(), mat)
    if thick:
        put(place - normal * thick, -normal, tris.tolist(), back or mat)
    for l, flat in zip(loops, middle):
        rings = []
        for by, deep, a in rows:
            uv = shrink(l, by, flat)
            p, n, *_ = skin(uv, lift)
            if bump:
                p, n = bump(p, n, uv)
            rings.append((p - n * deep, n, a))
        fold = hem if hem and l is loops[0] else None
        if fold:
            p, n, *_ = skin(shrink(l, gap / 2 + fold['wide'], flat), lift)
            rings.append((p - n * (edge + flange + 0.6), n, 0.0))
        # The rim's direction: from the skin's edge outward.
        out = rings[3][0] + rings[3][1] * rings[3][1].shape[0] * 0 - (rings[0][0] - rings[0][1] * 0)
        out -= rings[0][1] * (out * rings[0][1]).sum(1, keepdims=True)
        out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)
        n = len(l)
        places = np.vstack([r[0] for r in rings])
        normals = np.vstack([r[1] * math.sin(r[2]) + out * math.cos(r[2]) for r in rings])
        faces = []
        for k in range(len(rings) - 1):
            for i in range(n):
                j = (i + 1) % n
                if flat[i] and flat[j]:
                    continue
                if fold and k >= 3 and any(np.linalg.norm((l[i] + l[j]) / 2 - slot) < fold['long'] / 2 for slot in fold['slots']):
                    continue
                q = (k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i)
                faces += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
        put(places, normals, faces, mat)
        if thick:
            # The hem's inner face, back to the field: the edge isn't paper.
            flangeless = rings[-1]
            put(np.vstack([flangeless[0], flangeless[0] - out * 1.4, rings[3][0] - out * 1.4 - rings[3][1] * thick]), np.vstack([-flangeless[1], -out, -out]), [f for k in range(2) for i in range(n) for j in [(i + 1) % n] if not (flat[i] and flat[j]) for f in ((k * n + i, k * n + j, (k + 1) * n + j), (k * n + i, (k + 1) * n + j, (k + 1) * n + i))], back or mat)
    return geo


def dent(skin, center, half, deep, soft=0.35, tilt=0.0):
    """
    For `bump` of a panel: a field pressed in by `deep` mm (out, when negative), `half` (across, up) from its `center` to its foot, with a
    slope that takes `soft` of that. Its corners are round.
    """
    center, half = np.asarray(center, float), np.asarray(half, float)
    c, s = math.cos(tilt), math.sin(tilt)

    def height(uv):
        d = (uv - center) @ np.array([[c, -s], [s, c]]) / half
        r = (np.abs(d) ** 5).sum(1) ** 0.2
        t = np.clip((1 - r) / soft, 0, 1)
        return deep * t**3 * (10 - 15 * t + 6 * t * t)

    return press(skin, height)


def press(skin, height):
    """For `bump`: any depth as a function of (u, v), with the normals that belong to it."""

    def bump(places, normals, uv):
        e = 0.25
        _, _, a, b = skin(uv)
        h = height(uv)
        hu = (height(uv + [e, 0]) - height(uv - [e, 0])) / (2 * e)
        hv = (height(uv + [0, e]) - height(uv - [0, e])) / (2 * e)
        g = np.stack([np.stack([(a * a).sum(1), (a * b).sum(1)], 1), np.stack([(a * b).sum(1), (b * b).sum(1)], 1)], 1)
        w = np.linalg.solve(g, np.stack([hu, hv], 1)[..., None])[..., 0]
        out = normals + a * w[:, :1] + b * w[:, 1:]
        return places - normals * h[:, None], out / np.linalg.norm(out, axis=1, keepdims=True)

    return bump


def both(*bumps):
    def bump(places, normals, uv):
        for one in bumps:
            places, normals = one(places, normals, uv)
        return places, normals

    return bump
