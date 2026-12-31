"""
What the three rows of seats and the load floor share: where each row sits, and how to draw cushions, headrests, belts, and frames.
On top of kit.py. Everything is given in the car's millimeters, [left, up, front], and `C` leads into the build's frame.

`ROWS` is the one place for hinges, leans, and folded shapes: builds, tests, `third-row.mjs`, and the load-space sums read it from
seats.json, so that a better number moves everything.
"""
import json
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

import kit
import details
from kit import Geo, circle, fastener, fillet, frame, lathe, loft, mesh_of, node, rect, slab, tube

with open(os.path.join(kit.HERE, 'seats.json'), encoding='utf8') as _file:
    ROWS = json.load(_file)
SKIN, PLASTIC, STEEL, CARPET, BELT, THREAD = 'leather-black', 'plastic-black-grained', 'paint-black', 'carpet-black', 'belt-webbing', 'thread-gray'


def C(x, y, z):
    """The car's [left, up, front] in the build's frame."""
    return Vector((-z, -x, y))


def car_node(name, parent, at, geo=None, **extras):
    return node(name, parent, C(*at), geo, **extras)


def moving(name, parent, at, geo=None, **extras):
    """A node that moves: its shape is in look-<name>, so that its origin stays on the pivot."""
    node(name, parent, C(*at), **extras)
    if geo:
        node(f'look-{name}', name, C(*at), geo)


class Back:
    """A seatback's own directions: `up` along it from its hinge, `out` to where one sits. It leans back by `lean` degrees."""

    def __init__(self, hinge, lean):
        self.y, self.z = hinge
        self.lean = lean
        self.s, self.c = math.sin(math.radians(lean)), math.cos(math.radians(lean))

    def __call__(self, x, up, out):
        return C(x, *self.at(up, out))

    def at(self, up, out):
        """(height, front) of a place."""
        return self.y + out * self.s + up * self.c, self.z + out * self.c - up * self.s

    @property
    def way(self):
        """Along the back, up."""
        return C(0, self.c, -self.s)


class Flat:
    """A cushion's directions: `up` runs to the front, `out` upward, from its rear end."""

    def __init__(self, at):
        self.y, self.z = at

    def __call__(self, x, up, out):
        return C(x, self.y + out, self.z + up)


def curve(points, soft=0.07):
    """A smooth line through (a, value) points."""
    a, v = np.array(points, float).T
    fine = np.linspace(a[0], a[-1], 400)
    raw = np.interp(fine, a, v)
    n = max(1, int(400 * soft))
    kernel = np.hanning(2 * n + 1)
    # Mirrored at the ends, so that they stay where they are.
    ends = np.concatenate([2 * raw[0] - raw[n:0:-1], raw, 2 * raw[-1] - raw[-2 : -n - 2 : -1]])
    smooth = np.convolve(ends, kernel / kernel.sum(), 'valid')
    return lambda at: float(np.interp(at, fine, smooth))


def ease(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def pad(geo, mat, place, front, rear, half, x=0, wing=0, round_=34, power=5.5, rows=44, around=56, wing_from=0.55):
    """
    Upholstery: a closed, soft block between a `front` and a `rear` line, each as (up, out) points, and `half` as wide as (up, half width)
    says. `wing`: how far the side bolsters stand out. Returns where its front face is: `on(up, share of the half width)`.
    """
    lo, hi = front[0][0], front[-1][0]
    f, r, w = curve(front), curve(rear), curve(half)

    def section(up):
        near = min(up - lo, hi - up)
        k = math.sqrt(max(0, 1 - (1 - min(1, near / round_)) ** 2))
        middle, thick = (f(up) + r(up)) / 2, (f(up) - r(up)) / 2
        return middle, thick * k, w(up) - (1 - k) * round_ * 0.7

    def point(up, turn):
        middle, thick, wide = section(up)
        c, s = math.cos(turn), math.sin(turn)
        across = math.copysign(abs(c) ** (2 / power), c)
        out = math.copysign(abs(s) ** (2 / power), s)
        bolster = wing * ease((abs(across) - wing_from) / 0.3) * max(0, out) * min(1, min(up - lo, hi - up) / 60)
        return place(x + across * wide, up, middle + out * thick + bolster)

    ups = [lo + (hi - lo) * (0.5 - 0.5 * math.cos(math.pi * min(1, max(0, k / rows)))) for k in range(rows + 1)]
    ups[0] += 0.05
    ups[-1] -= 0.05
    # Even steps around the outline, or the flat faces get none.
    dense = np.linspace(0, 2 * math.pi, 721)
    ring = np.array([[math.copysign(abs(math.cos(t)) ** (2 / power), math.cos(t)) * 2.4, math.copysign(abs(math.sin(t)) ** (2 / power), math.sin(t))] for t in dense])
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1))])
    turns = np.interp(np.linspace(0, run[-1], around, endpoint=False), run, dense)
    piece = Geo()
    loft(piece, mat, [[point(up, t) for t in turns] for up in ups])
    soft = Geo()
    soft.add(piece.verts, piece.faces, mat, sharp=180)
    geo.put(soft, Matrix.Identity(4))

    def on(up, share, above=0.0):
        a = min(1, abs(share))
        turn = math.acos(math.copysign(a ** (power / 2), share)) if share else math.pi / 2
        spot = point(up, turn)
        return spot + (place(0, up, 1) - place(0, up, 0)) * above

    return on


class Pad:
    """
    Upholstery as it's sewn: a closed, soft block like `pad`, whose face has valleys where panels meet, with the foam swelling between them.

    `front`, `rear`: lines of (up, out) points. `half`: (up, half width). `seams`: (up, share of the half width) of the seam pair that runs
    along it; the mesh follows them, so that a valley is as sharp as in leather. `fade`: (up, 0 to 1), where that pair is sewn in at all.
    `crosses`: seams across, each (up in the middle, how much higher it is at its ends, share where it ends). `bolster`: (up, mm) that the sides
    stand out. `puff`: how much the middle swells. `rear_relief(up, share)`: mm that the rear face stands out. `at(up, share)` gives (place, way out).
    """

    def __init__(self, geo, place, front, rear, half, seams=((0, 0.56), (1, 0.56)), fade=None, crosses=(), bolster=None, puff=3.0, x=0.0, round_=34, power=5.5, step=9.0, deep=1.0, mat=SKIN, rear_relief=None, edge=0.955, wrinkle=0.35, cover=None, gone=None):
        """`cover`: only the sewn cover, this thick, open where `gone(up, x, out, face)` says so (`face` is 1 in front and -1 behind). `foam` then fills it."""
        self.place, self.x, self.round, self.power, self.puff, self.deep, self.edge, self.wrinkle = place, x, round_, power, puff, deep, edge, wrinkle
        self.lo, self.hi = front[0][0], front[-1][0]
        self.f, self.r, self.w, self.sew = curve(front), curve(rear), curve(half), curve(seams)
        self.fade = curve(fade) if fade else lambda up: 1.0
        self.bolster = curve(bolster) if bolster else lambda up: 0.0
        self.crosses, self.rear_relief = crosses, rear_relief
        self.geo, self.within = geo, 0.0
        wide = max(b for _, b in half)
        middle = self.sew((self.lo + self.hi) / 2)
        near = [0, 1.5, 3.2, 5.5, 9, 14, 21]
        # Columns: close to the seams, then even, and around the edge by angle.
        shares = {0.0, *(middle + h * d / wide for d in near for h in (-1, 1))}
        shares |= set(np.arange(0, 0.9, step / wide).tolist())
        shares = sorted(s for s in shares if 0 <= s < 0.9)
        shares = [s for k, s in enumerate(shares) if k == 0 or s - shares[k - 1] > 1.0 / wide]
        start = math.acos(0.9 ** (power / 2))
        dense = np.linspace(start, 0, 200)
        ring = np.array([[math.cos(t) ** (2 / power) * 2.4, abs(math.sin(t)) ** (2 / power)] for t in dense])
        run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1))])
        turns = np.interp(np.linspace(0, run[-1], 12), run, dense)
        self.middle = middle
        quarter = [(s, None) for s in shares] + [(None, t) for t in turns]
        # Rows: close to the seams across, and to both ends.
        rows = set(np.arange(self.lo, self.hi, step).tolist()) | {self.hi} | {end + h * d for end, h in ((self.lo, 1), (self.hi, -1)) for d in (0.05, 0.8, 2.5, 5, 9, 14, 20)}
        rows |= {c[0] + h * d for c in crosses for d in near for h in (-1, 1)}
        rows = sorted(r for r in rows if self.lo + 0.04 <= r <= self.hi - 0.04)
        rows = [r for k, r in enumerate(rows) if k == 0 or r - rows[k - 1] > (0.7 if min(r - self.lo, self.hi - r) > 3 else 0.3)]
        self.quarter, self.rows = quarter, rows
        n = len(quarter)
        self.face = np.array([[1] * n + [-1] * (2 * n - 2) + [1] * (n - 2)] * len(rows))
        self.grid = self.inside(0)
        self.normals = grid_normals(self.grid)
        if cover:
            self.cover = cover
            skip = np.zeros(self.face.shape, bool)
            for i, row in enumerate(rows):
                for k in range(self.face.shape[1]):
                    skip[i, k] = gone(row, *self.where(self.grid[i, k])[1:], self.face[i, k])
            shell(geo, mat, self.grid, cover, skip, self.normals, low=self.inside(cover))
            # Both ends close to a slit of a few mm, which is sewn shut.
            for i, turn in ((0, -1), (-1, 1)):
                if not skip[i].any():
                    ring = [Vector(p) for p in self.grid[i]]
                    way = self.place(0, 1, 0) - self.place(0, 0, 0)
                    n = sum(((ring[k] - ring[0]).cross(ring[k + 1] - ring[0]) for k in range(1, len(ring) - 1)), Vector())
                    geo.add(ring, [tuple(range(len(ring)))[:: 1 if n.dot(way) * turn > 0 else -1]], mat)
            return
        piece = Geo()
        loft(piece, mat, [[Vector(p) for p in ring] for ring in self.grid])
        soft = Geo()
        soft.add(piece.verts, piece.faces, mat, sharp=180)
        geo.put(soft, Matrix.Identity(4))

    def inside(self, deep):
        """The same skin `deep` mm further in, as a (rows, columns) table. Skins of different depths never cross, also in valleys and at both ends."""
        self.within, quarter, loops = deep, self.quarter, []
        for row in self.rows:
            # Counted around: right half from the middle out, then the rear, then the left half back in.
            right = [self.spot(row, one, 1, 1) for one in quarter]
            back = [self.spot(row, one, -1, 1) for one in quarter[-2::-1]] + [self.spot(row, one, -1, -1) for one in quarter[1:]]
            left = [self.spot(row, one, 1, -1) for one in quarter[-2:0:-1]]
            loops.append([tuple(p) for p in right + back + left])
        self.within = 0.0
        return np.array(loops)

    def where(self, p):
        """(up, x, out) of a place. The build's y runs to the car's right, so -y is its left."""
        zero, up, out = (np.array(tuple(self.place(0, *one))) for one in ((0, 0), (1, 0), (0, 1)))
        return (p - zero) @ (up - zero), -p[1] - self.x, (p - zero) @ (out - zero)

    def foam(self, geo, floor, gap=1.2, least=11.0, mat='foam-seat', lo=None):
        """
        The molded foam below the cover: closed, with a hollow from behind for what carries it. `floor(up, x)` says how far out that hollow
        goes there, as `out`, or None where the foam keeps its own rear. `lo`: it's cut off flat there.
        """
        grid = self.inside(self.cover + gap)
        out = np.array(tuple(self.place(0, 0, 1) - self.place(0, 0, 0)))
        zero = np.array(tuple(self.place(0, 0, 0)))
        n = grid.shape[1]
        for i in range(len(grid)):
            ring = grid[i].copy()
            for k in range(n):
                p = ring[k]
                up, off, here = self.where(p)
                inset = self.cover + gap
                goal = min(self.hi - inset, max(self.lo + inset if lo is None else lo, up))
                if goal != up:
                    p = ring[k] = grid[i, k] = p + np.array(tuple(self.place(0, 1, 0) - self.place(0, 0, 0))) * (goal - up)
                    up, off, here = self.where(p)
                level = floor(up, off)
                if level is None:
                    continue
                if self.face[i, k] > 0:
                    continue
                # The front face right across from it, so that the foam never gets thinner than `least`.
                beside = sorted((j for j in range(n) if self.face[i, j] > 0), key=lambda j: abs(ring[j, 1] - p[1]))[:4]
                front = min((ring[j] - zero) @ out for j in beside)
                room = front - here
                goal = min(max(level, here), here + max(0, room - least, room * 0.85))
                grid[i, k] = p + out * (goal - here)
        loops = [[Vector(p) for p in ring] for ring in grid]
        piece = Geo()
        loft(piece, mat, loops)
        geo.put(piece, Matrix.Identity(4))
        return self

    def mat(self, geo, along, share, deep=0.3, thick=0.5, mat='fabric-gray', wire='wire-brown'):
        """A heater mat between cover and foam: `along` is (from, to) of its rows. Its wire runs back and forth on it."""
        rows = [i for i, r in enumerate(self.rows) if along[0] <= r <= along[1]]
        n = self.grid.shape[1]
        off = lambda k: (-self.grid[len(self.grid) // 2, k, 1] - self.x) / self.w(self.rows[len(self.rows) // 2])
        cols = sorted((k for k in range(n) if self.face[0, k] > 0 and abs(off(k)) < share), key=off)
        spots, out = self.inside(self.cover + deep)[np.ix_(rows, cols)], self.normals[np.ix_(rows, cols)]
        shell(geo, mat, spots, thick, normals=out, around=False, low=self.inside(self.cover + deep + thick)[np.ix_(rows, cols)])
        # The wire, as a flat line along every sixth column, turning at the ends.
        line = []
        lanes = np.linspace(2, len(cols) - 3, 9).astype(int)
        for j, k in enumerate(lanes):
            lane = [Vector(spots[i, k] - out[i, k] * thick) for i in range(1, len(rows) - 1, 3)]
            line += lane[:: -1 if j % 2 else 1]
        tube(geo, wire, line, 0.55, step=12, n=5)
        return self

    def relief(self, up, share):
        """How far the face stands out there, in mm, against the plain block."""
        s, w, f = abs(share), self.w(up), self.sew(up)
        on = self.fade(up) * self.deep
        d = (s - f) * w
        z = -on * (3.0 * math.exp(-((d / 3.2) ** 2)) + 4.0 * math.exp(-((d / 17) ** 2)))
        z += self.puff * (math.cos(math.pi / 2 * min(1, s / f)) if s < f else 0)
        if s > f:
            z += self.bolster(up) * ease((s - f) / max(0.05, (1 - f) * 0.55))
        for middle, rise, end in self.crosses:
            if s < end + 0.05:
                d = up - middle - rise * (s / end) ** 2
                z -= self.deep * (2.6 * math.exp(-((d / 3.2) ** 2)) + 3.6 * math.exp(-((d / 17) ** 2))) * min(1, max(0, (end + 0.02 - s) * w / 9))
        d = (s - self.edge) * w * 1.6
        z -= self.deep * 1.6 * math.exp(-((d / 3) ** 2))
        # Leather never lies quite flat.
        z += self.wrinkle * (math.sin(up / 23 + 2 * math.sin(share * w / 31)) * math.sin(share * w / 19 + 1.7 * math.sin(up / 37)) + 0.5 * math.sin(up / 11 + 3 * math.sin(share * w / 23 + up / 59)))
        return z

    def spot(self, row, one, face, hand):
        share, turn = one
        up = row
        if turn is None:
            across = share
            out = (1 - across**self.power) ** (1 / self.power)
        else:
            across, out = max(0.0, math.cos(turn)) ** (2 / self.power), abs(math.sin(turn)) ** (2 / self.power)
        if face > 0 or self.rear_relief:
            for middle, rise, end in self.crosses if face > 0 else ():
                up += rise * min(1, (across / end) ** 2) * math.exp(-(((row - middle) / 75) ** 2))
            f = self.sew(up)
            m = self.middle
            across = across * f / m if across < m else f + (across - m) * (1 - f) / (1 - m)
            if turn is None:
                out = max(0.0, 1 - across**self.power) ** (1 / self.power)
        return self.point(up, across * hand, out * face)

    def point(self, up, share, out):
        up = min(self.hi - 0.04, max(self.lo + 0.04, up))
        near = min(up - self.lo, self.hi - up)
        k = math.sqrt(max(0, 1 - (1 - min(1, near / self.round)) ** 2))
        middle, thick = (self.f(up) + self.r(up)) / 2, (self.f(up) - self.r(up)) / 2
        wide = self.w(up) - (1 - k) * self.round * 0.7
        z = middle + out * thick * k
        if self.within:
            # Near the rim it goes down as far as on top, as long as there's enough below, or it would show in the groove that runs there.
            z -= math.copysign(self.within * k * max(abs(out), min(0.8, abs(out) * thick * 0.5 / self.within)), out)
            z -= 2.2 * math.exp(-((((abs(share) - self.edge) * self.w(up)) / 4) ** 2)) * max(0, out)
        if out > 0:
            z += self.relief(up, share) * out * min(1, near / 26)
        elif self.rear_relief:
            z -= self.rear_relief(up, share) * -out * min(1, near / 26)
        if self.within:
            up += self.within * max(0, 1 - near / self.round) ** 2 * (1 if up - self.lo < self.hi - up else -1)
        # Only the rim comes in, since a bolster's steep flank would come out of the skin above it.
        return self.place(self.x + share * wide - self.within * min(1, 0.3 + k) * math.copysign(abs(share) ** 10, share), up, z)

    def at(self, up, share, above=0.0, face=1):
        """A place on the face, and the way out of it."""
        go = lambda u, s: self.point(u, s, face * max(0.0, 1 - min(1, abs(s)) ** self.power) ** (1 / self.power))
        u0, u1 = max(self.lo, up - 2), min(self.hi, up + 2)
        s0, s1 = max(-0.999, share - 0.012), min(0.999, share + 0.012)
        n = (go(u1, share) - go(u0, share)).cross(go(up, s1) - go(up, s0))
        inward = go(up, share) - self.place(self.x + share * self.w(up) * 0.5, up, (self.f(up) + self.r(up)) / 2)
        n = n.normalized() if n.length > 1e-6 else inward.normalized()
        if n.dot(inward) < 0:
            n = -n
        return go(up, share) + n * above, n

    def on(self, up, share, above=0.0):
        return self.at(up, share, above)[0]

    def stitch(self, line, aside=0.0, face=1, long=4.2, gap=2.0, thick=0.5, mat=THREAD):
        """Single stitches along (up, share) places, `aside` mm beside them."""
        ups, shares = np.array(line, float).T
        many = max(40, len(line) * 12)
        t = np.linspace(0, len(line) - 1, many)
        a, b = (np.interp(t, range(len(line)), v) for v in (ups, shares))
        # Beside the line on the face itself, since a seam lies in a valley.
        wide = np.array([self.w(u) for u in a])
        du, db = np.gradient(a), np.gradient(b) * wide
        far = np.hypot(du, db) + 1e-9
        a, b = a - aside * db / far, b + aside * du / far / wide
        spots = [self.at(float(u), float(s), 0.15, face) for u, s in zip(a, b)]
        sew(self.geo, spots, 0, long, gap, thick, mat)

    def double(self, line, apart=4.6, face=1, **more):
        for hand in (-1, 1):
            self.stitch(line, hand * apart, face, **more)

    def dress(self, lo=None, hi=None, edge=True, across=True):
        """The stitching that all of this car's leather seats have: two rows beside each long seam, and two around the edge."""
        lo, hi = self.lo + 10 if lo is None else lo, self.hi - 8 if hi is None else hi
        for hand in (-1, 1):
            ups = [u for u in np.linspace(lo, hi, 26) if self.fade(u) > 0.35]
            self.double([(u, hand * self.sew(u)) for u in ups])
            if edge:
                self.double([(u, hand * self.edge) for u in np.linspace(self.lo + 24, self.hi - 22, 22)], 3.6)
        if edge and across:
            for u in (self.hi - 13, self.hi - 5):
                self.stitch([(u, s) for s in np.linspace(-0.93, 0.93, 24)])
        return self


def grid_normals(grid, around=True):
    """The way out at each place of a (rows, columns) grid, by its neighbors. `around`: the columns close to a ring."""
    along = np.gradient(grid, axis=0)
    if around:
        across = np.roll(grid, -1, 1) - np.roll(grid, 1, 1)
    else:
        across = np.gradient(grid, axis=1)
    n = np.cross(along, across)
    n /= np.linalg.norm(n, axis=2)[:, :, None] + 1e-12
    if around:
        middle = grid.mean(axis=1, keepdims=True)
        if (n * (grid - middle)).sum() < 0:
            n = -n
    return n


def shell(geo, mat, grid, thick, skip=None, normals=None, around=True, sharp=180, inner=None, low=None):
    """
    A skin with a thickness: through `grid`, a (rows, columns) table of places, and `thick` below it, against its normals. Quads whose corners
    are all in `skip` are left out, so that it can have openings, and every edge is closed. `around`: the columns close to a ring. `low`: its other side, when that isn't simply `thick` below.
    """
    grid = np.asarray(grid, float)
    normals = grid_normals(grid, around) if normals is None else normals
    rows, cols = grid.shape[:2]
    low = grid - normals * thick if low is None else low
    skip = np.zeros((rows, cols), bool) if skip is None else skip
    quads, edges = [], {}
    for i in range(rows - 1):
        for k in range(cols if around else cols - 1):
            j = (k + 1) % cols
            if skip[i, k] and skip[i, j] and skip[i + 1, k] and skip[i + 1, j]:
                continue
            quad = (i * cols + k, i * cols + j, (i + 1) * cols + j, (i + 1) * cols + k)
            quads.append(quad)
            for a, b in zip(quad, quad[1:] + quad[:1]):
                if (b, a) in edges:
                    del edges[(b, a)]
                else:
                    edges[(a, b)] = True
    top, bottom, out = [Vector(p) for p in grid.reshape(-1, 3)], [Vector(p) for p in low.reshape(-1, 3)], normals.reshape(-1, 3)
    good = 0.0
    for a, b, c, d in quads[:: max(1, len(quads) // 400)]:
        good += (top[b] - top[a]).cross(top[d] - top[a]).dot(Vector(out[a]))
    turn = 1 if good > 0 else -1
    geo.add(top, [q[::turn] for q in quads], mat, sharp=sharp)
    geo.add(bottom, [q[::-turn] for q in quads], inner or mat, sharp=sharp)
    n = len(top)
    geo.add(top + bottom, [(b, a, n + a, n + b)[::turn] for a, b in edges], mat, sharp=40)
    return geo


def sew(geo, spots, aside=0.0, long=4.2, gap=2.0, thick=0.5, mat=THREAD):
    """Stitches along (place, way out) pairs: short, round-topped pieces that dive into the leather at both ends."""
    places = np.array([tuple(p) for p, _ in spots])
    outs = np.array([tuple(n) for _, n in spots])
    ways = np.gradient(places, axis=0)
    ways /= np.linalg.norm(ways, axis=1)[:, None] + 1e-9
    sides = np.cross(ways, outs)
    places = places + sides * aside
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(places, axis=0), axis=1))])
    starts = np.arange(gap, run[-1] - long, long + gap)
    pick = lambda table, at: np.stack([np.interp(at, run, table[:, k]) for k in range(3)], 1)
    verts, faces = [], []
    a, m, b = (pick(places, starts + long * k) for k in (0, 0.5, 1))
    o, s = pick(outs, starts + long / 2), pick(sides, starts + long / 2)
    for k in range(len(starts)):
        n = len(verts)
        low, top = o[k] * -0.25, o[k] * thick
        verts += [Vector(v) for v in (a[k] + low - s[k] * thick, a[k] + low + s[k] * thick, m[k] - s[k] * thick + low, m[k] + s[k] * thick + low, m[k] + top - s[k] * thick * 0.5, m[k] + top + s[k] * thick * 0.5, b[k] + low - s[k] * thick, b[k] + low + s[k] * thick)]
        faces += [tuple(n + i for i in f) for f in ((0, 1, 5, 4), (4, 5, 7, 6), (0, 4, 2), (2, 4, 6), (1, 3, 5), (3, 7, 5))]
    if verts:
        # Which way is out? The first top face says.
        v = verts
        n = (v[1] - v[0]).cross(v[5] - v[0])
        if n.dot(Vector(o[0])) < 0:
            faces = [f[::-1] for f in faces]
        geo.add(verts, faces, mat, sharp=60)
    geo.details.update(['stitches'])
    return geo


def pipe(geo, mat, points, radius, wall=1.6, step=12, n=14):
    """A steel tube along `points`, hollow as real ones are, so that it weighs what it should."""
    return details.hollow(geo, mat, details.along(points, step), lambda s, t: radius, radius - wall, n)


def bar(geo, mat, points, radius=11, n=10):
    tube(geo, mat, points, radius, step=24, n=n)


def headrest(name, parent, back, base, x, front, rear, half, posts=65, long_=150, wing=0, flap=None, **more):
    """
    A headrest on its two posts. `mount-<name>` points along the back, so the joint of `name` slides along [1, 0, 0]. `base` is where its
    posts enter the back, as (up, out). `front`, `rear`, and `half` count from there. `flap`: a second pad like it, which hangs over the back's front.
    """
    up, out = base
    at = back(x, up, out)
    node(f'mount-{name}', parent, at, aim=back.way)
    node(name, f'mount-{name}', at)
    geo = Geo()
    lift = lambda points: [(up + a, out + b) for a, b in points]
    lo, hi = up + front[0][0], up + front[-1][0]
    share = more.pop('seam', 0.8)
    pad_ = Pad(geo, back, lift(front), lift(rear), [(up + a, b) for a, b in half], [(lo, share), (hi, share)], x=x, round_=more.pop('round_', 34), power=more.pop('power', 4.2), step=8, puff=2, edge=2, wrinkle=0.2, rear_relief=lambda u, s: -2.5 * math.exp(-(((abs(s) - share) * 110 / 4) ** 2)), **more)
    for face in (1, -1):
        for hand in (-1, 1):
            pad_.double([(u, hand * share) for u in np.linspace(lo + 5, hi - 3, 16)], 4.2, face)
    if flap:
        under = Pad(geo, back, lift(flap[0]), lift(flap[1]), [(up + a, b) for a, b in flap[2]], [(up + flap[0][0][0], share), (up + flap[0][-1][0], share)], x=x, round_=16, power=4.2, step=8, puff=2, edge=2, wrinkle=0.2)
        for hand in (-1, 1):
            under.double([(u, hand * share) for u in np.linspace(up + flap[0][0][0] + 5, up + flap[0][-1][0] - 5, 12)], 4.2)
    for hand in (-1, 1):
        tube(geo, 'chrome', [back(x + hand * posts, up + a, out) for a in (-long_, -long_ / 2, front[0][0] + 22)], 5, step=40, n=12)
        # Notches that hold it at each height.
        for k in range(4):
            tube(geo, 'plastic-black', [back(x + hand * posts, up - 26 - 17 * k + d, out) for d in (-1.2, 0, 1.2)], 5.15, step=2, n=12)
    details.has(geo, 'shape')
    node(f'look-{name}', name, at, geo)


def sleeves(geo, back, base, x, posts=65):
    """The plastic guides that a headrest's posts slide in, one with its button."""
    up, out = base
    for hand in (-1, 1):
        at = details.facing(back(x + hand * posts, up - 7, out), back.way, C(1, 0, 0))
        details.body(geo, 'plastic-black', at, rect(-15, 15, -11, 11, 9, 5), 0, 9, 2.5)
        lathe(geo, 'plastic-black', [(9, 8), (8.5, 11), (5.4, 11)], at, 20)
        if hand > 0:
            details.body(geo, 'plastic-black', at @ Matrix.Translation((17, 0, 0)), rect(-4, 5, -5.5, 5.5, 2, 3), 1, 6.5, 1)
    details.has(geo, 'molding', 'clips', 'ribs')


def strip(geo, mat, points, wide=47, thick=1.4, across=(0, 0, 1)):
    """A flat belt along a line in the car's places. `across` is the way its width runs, for all of it or per point."""
    spots = [C(*p) for p in points]
    line = kit.spline(spots, 24)
    given = [C(*a) for a in across] if isinstance(across[0], (tuple, list)) else [C(*across)] * len(spots)
    lengths = np.concatenate([[0], np.cumsum([(b - a).length for a, b in zip(spots, spots[1:])])])
    run = np.concatenate([[0], np.cumsum([(b - a).length for a, b in zip(line, line[1:])])])
    run *= lengths[-1] / run[-1]
    rows = []
    for k, p in enumerate(line):
        way = (line[min(k + 1, len(line) - 1)] - line[max(k - 1, 0)]).normalized()
        side = Vector([float(np.interp(run[k], lengths, [g[a] for g in given])) for a in range(3)])
        side = (side - way * side.dot(way)).normalized()
        up = way.cross(side)
        rows.append([p + side * a * wide / 2 + up * b * thick / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    loft(geo, mat, rows)


def block(geo, mat, at, way, side, size, edge=4):
    """A box with round edges: `size` is (along `side`, across, along `way`), all from the middle `at`, in the car's places."""
    m = frame(C(*at), C(*side), C(*way).cross(C(*side)))
    piece = Geo()
    a, b, c = (one / 2 for one in size)
    kit.box(piece, mat, -a, a, -b, b, -c, c, edge, steps=2)
    geo.put(piece, m)


def upright(at, way, side):
    """A matrix at a place in the car whose z runs along `way`, and whose x along `side`."""
    return details.facing(C(*at), C(*way), C(*side))


def buckle(name, parent, foot, top, side=(0, 0, 1), turn=False, stiff=False):
    """
    A buckle on its stalk, from `foot` to `top`: a molded box with its slot, and the red button, `<name>-button`, which slides in along
    [1, 0, 0]. With `turn` all of it can fold down around its foot. `stiff`: on a steel strap in a sleeve, as beside the front seats.
    """
    geo = Geo()
    a, b = Vector(foot), Vector(top)
    way = (b - a).normalized()
    neck = b - way * 60
    if stiff:
        strip(geo, STEEL, [tuple(a), tuple((a + neck) / 2), tuple(neck)], 24, 3, side)
        strip(geo, 'plastic-black', [tuple(a + way * 26), tuple((a + neck) / 2 + way * 10), tuple(neck + way * 3)], 30, 11, side)
    else:
        strip(geo, BELT, [tuple(a), tuple((a + neck) / 2), tuple(neck)], 30, 3, side)
    m = upright(tuple(neck), tuple(way), side)
    details.body(geo, 'plastic-black', m, rect(-20, 20, -10, 10, 5, 5), 0, 58, 3.5, draft=1.2, steps=4)
    details.body(geo, 'plastic-black', m, rect(-14, 14, -7, 7, 4, 4), -9, 1, 2)
    # The slot's mouth beside the button, and the collar around both.
    details.body(geo, 'rubber', m, rect(-14.5, 14.5, -7.4, -4.2, 1, 2), 57, 58.4, 0.3)
    details.body(geo, 'plastic-black', m, rect(-16.5, -15, -7.5, 7.5, 0.5, 2), 56, 60, 0.4)
    details.body(geo, 'plastic-black', m, rect(15, 16.5, -7.5, 7.5, 0.5, 2), 56, 60, 0.4)
    lathe(geo, 'steel-zinc-plated', [(11, 0), (11, 4), (9, 7), (0.1, 7)], details.facing(C(*(a + way * 4)) , C(*Vector(side).cross(way))), 18)
    details.has(geo, 'molding', 'bosses')
    (moving if turn else car_node)(name, parent, foot, geo)
    press = Geo()
    details.body(press, 'label-red', m, rect(-14.4, 14.4, -3.8, 7.2, 1.6, 3), 48, 59.4, 1.2, steps=3)
    details.raised(press, 'label-white', m @ Matrix.Translation((0, 1.7, 59.4)), 'PRESS', 3.2, 0.12)
    out = C(*way)
    node(f'mount-{name}-button', name, C(*b), aim=-out)
    node(f'{name}-button', f'mount-{name}-button', C(*b))
    node(f'look-{name}-button', f'{name}-button', C(*b), press)


def tongue(geo, at, way, side=(0, 0, 1)):
    """The metal plate that goes into the buckle, `way` from its slot, in a black grip that the belt runs through."""
    m = upright(at, way, side)
    slab(geo, 'steel-bare', fillet([(-12, 6), (12, 6), (12, 40), (9, 46), (-9, 46), (-12, 40)], [1, 1, 2, 3, 3, 2]), 2.4, m @ Matrix.Rotation(math.pi / 2, 4, 'X'), holes=[rect(-7, 7, 22, 34, 1.5)])
    grip = Geo()
    slab(grip, 'plastic-black', fillet([(-31, -13), (31, -13), (30, 4), (16, 14), (-16, 14), (-30, 4)], [6, 6, 8, 5, 5, 8], 5), 10, m @ Matrix.Rotation(math.pi / 2, 4, 'X'), holes=[rect(-25, 25, -7, -1, 2)], bevel=2.6)
    geo.put(grip, Matrix.Identity(4))
    details.has(geo, 'molding')


def guide(geo, at, out, along=(0, 0, 1), cover=True):
    """The loop over the shoulder that a belt runs through: a coated steel ring on its bolt, `out` into the cabin. `at` is where the belt bends."""
    m = upright(at, out, along)
    flip = 1 if (m.to_3x3() @ Vector((0, 1, 0))).z > 0 else -1
    put = lambda pts: [Vector((x, y * flip)) for x, y in (pts if flip > 0 else pts[::-1])]
    slab(geo, 'plastic-black', fillet(put([(-34, -13), (34, -13), (33, 6), (17, 30), (11, 52), (-11, 52), (-17, 30), (-33, 6)]), 7, 5), 7, m @ Matrix.Translation((0, 0, -1)), holes=[fillet(put([(-26, -5), (26, -5), (24, 2), (-24, 2)]), 2.2, 3)], bevel=2.2)
    if cover:
        details.body(geo, 'plastic-black', m @ Matrix.Translation((0, 40 * flip, 0)), circle(0, 0, 14, 28), 0, 10, 4, steps=4)
    details.has(geo, 'pressing', 'flange', 'bolt', 'molding')


def reel(name, parent, at, up, axis, wide=62, tight=True):
    """
    A belt's reel: a steel frame around the spool, which turns by itself as `<name>-spool` around `axis`, the spring's box on one end, the
    locking wheel's on the other with its pawl, `<name>-pawl`, and the charge that pulls it tight in a crash when `tight`.
    """
    m = upright(at, axis, up)  # x up, z along the spool
    geo = Geo()
    half = wide / 2
    side = lambda z: slab(geo, 'steel-galvanized', fillet([(-34, -24), (30, -24), (34, 0), (30, 24), (-34, 24)], [5, 8, 12, 8, 5], 4), 2, m @ Matrix.Translation((0, 0, z)), holes=[circle(0, 0, 9, 24)])
    side(-half + 2), side(half - 2)
    slab(geo, 'steel-galvanized', rect(-34, 28, -half + 2, half - 2, 2), 2, m @ Matrix.Translation((0, -25, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'), holes=[rect(-14, 14, -14, 14, 6)])
    slab(geo, 'steel-galvanized', fillet([(-62, -13), (-30, -20), (-30, 20), (-62, 13)], [10, 2, 2, 10], 5), 2.5, m @ Matrix.Translation((0, -25, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'), holes=[circle(-50, 0, 5.6, 20)])
    details.body(geo, 'plastic-black', m @ Matrix.Translation((0, 0, half)), circle(0, 0, 25, 32), 0, 11, 3, draft=4)
    details.body(geo, 'plastic-black', m @ Matrix.Translation((0, 0, -half)) @ Matrix.Rotation(math.pi, 4, 'X'), fillet([(-28, -24), (22, -24), (27, 0), (22, 24), (-28, 24)], 8, 5), 0, 14, 3, draft=4)
    if tight:
        lathe(geo, 'steel-zinc-plated', [(8, -34), (9, -32), (9, 26), (7, 30), (0.1, 30)], m @ Matrix.Translation((2, 33, 0)), 20)
        up_, out = C(*up).normalized(), C(*axis).normalized()
        details.plug(geo, m @ Vector((2, 33, 30)), out, up_, 12, 9, 12, 'plastic-yellow', 2, tail=8)
    else:
        details.plug(geo, m @ Vector((-20, 22, half + 2)), C(*axis), C(*up), 10, 7, 9, 'plastic-black', 2, tail=6)
    details.label(geo, m @ Matrix.Translation((0, 0, half + 11.1)), 'unread-tag', 30)
    details.has(geo, 'pressing', 'bolt', 'sticker')
    node(name, parent, C(*at), geo)
    # The spool: a roll of belt between two toothed wheels.
    roll = Geo()
    lathe(roll, BELT, [(20.5, -23.5), (20.5, 23.5)], m, 48)
    for z in (-26, 24):
        teeth = [Vector((r * math.cos(t), r * math.sin(t))) for k in range(24) for r, t in ((19.5, 2 * math.pi * k / 24), (22.5, 2 * math.pi * (k + 0.75) / 24))]
        slab(roll, 'steel-bare', teeth, 2, m @ Matrix.Translation((0, 0, z + 1)), bevel=0.2)
    lathe(roll, 'iron-machined', [(6, -half + 1), (6, half - 1), (0.1, half - 1)], m, 16)
    node(f'mount-{name}-spool', name, C(*at), aim=C(*axis))
    node(f'{name}-spool', f'mount-{name}-spool', C(*at))
    node(f'look-{name}-spool', f'{name}-spool', C(*at), roll)
    pawl = Geo()
    pin = m @ Vector((-26, 0, -25))
    slab(pawl, 'steel-bare', fillet([(-4, -5), (3, -13), (6, -11), (4, 4), (-4, 5)], 1.5, 3), 3, m @ Matrix.Translation((-26, 0, -25)), bevel=0.4)
    node(f'mount-{name}-pawl', name, pin, aim=C(*axis))
    node(f'{name}-pawl', f'mount-{name}-pawl', pin)
    node(f'look-{name}-pawl', f'{name}-pawl', pin, pawl)


MOTION = {}


def riding(name, parent, spot, rides):
    """
    Nodes that carry a tongue along with a seat that was moved: one slide per (what, joint of the seat, way, [(joint's value, mm)]). How far
    each goes depends on how far the belt is pulled, too: at rest the tongue hangs at the car's side. Returns the lowest one.
    """
    for what, _, way, _ in rides:
        node(f'mount-{name}-{what}', parent, C(*spot), aim=C(*way))
        node(f'{name}-{what}', f'mount-{name}-{what}', C(*spot))
        parent = f'{name}-{what}'
    return parent


def ridden(rides, pulls):
    """For MOTION: each ride as a grid, over the pull at `pulls` = [(mm, share of the way)] and the seat's joint."""
    return {what: {'input': joint, 'grid': {'a': [a for a, _ in pulls], 'b': [b for b, _ in line], 'out': [[round(f * mm, 2) for _, mm in line] for _, f in pulls]}} for what, joint, _, line in rides}


def worn(name, parent, over, stow, into, anchor, swing=(0, 0, 1), bow=110, hump=(0, 0, 0), wide=47, across=(0, 0, 1), end=None, core=24, chest=0, ahead=(0, 0, 1), low=None, twist=(0, 0), rides=()):
    """
    The part of a belt that a person pulls: from the guide at `over` to the tongue, which hangs at `stow` until it goes into the buckle, whose
    top and way out are `into`, and from there down to `anchor`. `<name>-chest` does
    the same for the part over the chest. `low` is the node that its lower end is bolted to, when that's a seat. Both lengths are skins between their ends, so they reach wherever the tongue goes.

    `rides`: what the seat's own joints add, see `riding`.

    `<name>-pull` slides the tongue along [1, 0, 0]. What follows it, by tables in `MOTION`: `<name>-round` leads it around whoever sits there
    by `hump`, `<name>-tongue` turns it into the buckle, `<name>-lap` turns by `bow` degrees around `swing`, which bends the lap belt over the thighs
    (a skin's middle swings out when one end turns), and the reel gives out as much as that takes.
    """
    top, out = Vector(into[0]), Vector(into[1]).normalized()
    stow, over, anchor, hump = Vector(stow), Vector(over), Vector(anchor), Vector(hump)
    last = top + out * 13
    way = last - stow
    node(f'mount-{name}-pull', riding(name, parent, stow, rides), C(*stow), aim=C(*way))
    node(f'{name}-pull', f'mount-{name}-pull', C(*stow))
    above = f'{name}-pull'
    if hump.length > 1:
        node(f'mount-{name}-round', above, C(*stow), aim=C(*hump))
        node(f'{name}-round', f'mount-{name}-round', C(*stow))
        above = f'{name}-round'
    down = (anchor - stow).normalized()
    turn = down.rotation_difference(-out)
    axis, angle = turn.to_axis_angle()
    node(f'mount-{name}-tongue', above, C(*stow), aim=C(*axis))
    node(f'{name}-tongue', f'mount-{name}-tongue', C(*stow))
    geo = Geo()
    tongue(geo, tuple(stow), tuple(down), tuple(across))
    node(f'look-{name}-tongue', f'{name}-tongue', C(*stow), geo)
    node(f'mount-{name}-lap', above, C(*stow), aim=C(*swing))
    node(f'{name}-lap', f'mount-{name}-lap', C(*stow))
    from kit import flex
    geo = Geo()
    strip(geo, BELT, [tuple(over.lerp(stow, k)) for k in np.linspace(0, 1, 12)], wide, across=across)
    held = end or parent
    if chest:
        # Its upper end turns a bit, so that the middle bows out in front of the backrest.
        node(f'mount-{name}-chest', held, C(*over), aim=C(*(last - over).cross(Vector(ahead)).normalized()))
        node(f'{name}-chest', f'mount-{name}-chest', C(*over))
        held = f'{name}-chest'
    ends = [held, above]
    for k, (by, what) in enumerate(zip(twist, ('upper', 'lower'))):
        if by:
            # Around the belt's own line, so that it lies flat on a chest. The loop on the pillar swings for the same reason.
            spot = C(*(stow if k else over))
            node(f'mount-{name}-{what}', ends[k], spot, aim=C(*(stow - over)))
            node(f'{name}-{what}', f'mount-{name}-{what}', spot)
            ends[k] = f'{name}-{what}'
    flex(f'{name}-shoulder', parent, geo, ends, C(*over), C(*stow), straight=True)
    geo = Geo()
    strip(geo, BELT, [tuple(stow.lerp(anchor, k)) for k in np.linspace(0, 1, 16)], wide, across=across)
    flex(f'{name}-low', parent, geo, [f'{name}-lap', low or parent], C(*stow), C(*anchor), straight=True)
    geo = Geo()
    # The lower end, sewn around its plate, on its bolt.
    side = Vector(across).normalized()
    face = tuple(side.cross(-down))
    m = details.facing(C(*anchor), C(*face), C(*across))
    slab(geo, 'steel-bare', rect(-21, 21, -20, 14, 8, 4), 2.6, m, holes=[circle(0, -9, 5.8, 16)])
    details.has(geo, 'stitches')
    node(f'{name}-end', low or parent, C(*anchor), geo)
    # What follows, by how far the tongue has come.
    far = way.length
    lengths, rounds = [], []
    s = Vector(swing).normalized()
    from mathutils import Quaternion
    for k in range(13):
        f = k / 12
        lead = math.sin(math.pi * f) ** 0.8 if 0 < f < 1 else 0
        t = stow + way * f + hump * lead
        lap = [(t + Quaternion(s, math.radians(bow * f)) @ ((anchor - stow) * g)) * (1 - g) + anchor * g for g in np.linspace(0, 1, 30)]
        lengths.append((over - t).length + sum((b - a).length for a, b in zip(lap, lap[1:])))
        rounds.append(hump.length * lead)
    at = [round(far * k / 12, 2) for k in range(13)]
    MOTION[name] = {
        'far': round(far, 2), 'pays_out': round(lengths[-1] - lengths[0], 1),
        'round': [[a, round(r, 2)] for a, r in zip(at, rounds)] if hump.length > 1 else None,
        'tongue': [[a, round(math.degrees(angle) * ease(a / far), 2)] for a in at],
        'chest': [[0, 0], [round(far, 2), chest]] if chest else None,
        **{what: [[0, 0], [round(far, 2), by]] if by else None for by, what in zip(twist, ('upper', 'lower'))},
        'lap': [[0, 0], [round(far, 2), bow]],
        'rides': ridden(rides, [(0, 0), (round(far, 2), 1)]),
        'spool': [[a, round(math.degrees((l - lengths[0]) / core), 1)] for a, l in zip(at, lengths)],
    }


def write_motion(folder):
    """For the parts list: what each joint does while a belt is pulled. The tests compare it with parts/couplings.json."""
    with open(os.path.join(folder, 'belts.json'), 'w', encoding='utf8') as file:
        file.write('{\n' + ',\n'.join(f'{json.dumps(k)}: {json.dumps(v)}' for k, v in MOTION.items()) + '\n}\n')


_bolt = {}


def slide_lock(name, k, parent, x, hand, rail, top, z, wide, drop=16):
    """
    One of the two locks of a seat that's slid by hand, `<name>-<k>`: a plate whose teeth stand in the lower rail's slots until the bar tips it out,
    and its bearings on the upper rail. `rail`: how far that is from the seat's middle `x`. `top`: the upper rail's top. `wide`: half of the lower one. `drop`: how far the teeth
    are below that top, less 15.
    The joint's axis is [1, 0, 0], and minus is open.
    """
    geo = Geo()
    off, y = rail - wide - 4, top - 15
    put = lambda a, b, c: C(x + hand * a, b, z + c)
    teeth = [(-52, 0), (52, 0), (52, 9)]
    for n in range(4):
        c = 30 - 20 * n
        teeth += [(c + 3, 9), (c + 3, 17), (c - 3, 17), (c - 3, 9)]
    teeth += [(-52, 9)]
    slab(geo, 'steel-bare', [Vector(p) for p in teeth], 2.5, frame(put(off - 6, y - drop, 0), C(0, 0, 1), C(hand, 0, 0)))
    slab(geo, 'steel-bare', rect(-52, 52, 0, drop + 4, 2, 2), 2.5, frame(put(off - 6, y - drop - 2, 0), C(0, 0, 1), C(0, 1, 0)))
    lathe(geo, 'steel-zinc-plated', [(3.5, -58), (3.5, 58)], details.facing(put(off - 4, y + 3, 0), C(0, 0, 1)), 12)
    details.has(geo, 'teeth', 'pressing')
    node(f'mount-{name}-{k}', parent, put(off - 4, y + 3, 0), aim=C(0, 0, hand))
    moving(f'{name}-{k}', f'mount-{name}-{k}', (x + hand * (off - 4), y + 3, z), geo)
    geo = Geo()
    for s in (-55, 55):
        slab(geo, STEEL, rect(-7, 9, -8, 16, 2, 2), 2, frame(put(off - 4, y + 3, s), C(-hand, 0, 0), C(0, 1, 0)))
        loft(geo, STEEL, [[put(a, b, s + c) for a, b in ((rail - 27, y + 17), (rail - 10, y + 17), (rail - 10, y + 15.2), (rail - 27, y + 15.2))] for c in (0, 12)])
    details.has(geo, 'pressing', 'flange', 'holes')
    node(f'{name}-bearing-{k}', parent, put(off, y, 0), geo)


def bolts(name, parent, spots, way=(0, 1, 0), size=(14, 7.5, 10, 25, 21)):
    """Equal flange bolts, `<name>-1` and on: (wrench, head, thread, length, flange). They share one mesh."""
    for k, spot in enumerate(spots, 1):
        geo = Geo()
        out = C(*way).normalized()
        fastener(geo, Matrix.Translation(C(*spot)) @ Vector((0, 0, 1)).rotation_difference(out).to_matrix().to_4x4(), *size[:4], flange=size[4])
        car_node(name if len(spots) == 1 else f'{name}-{k}', parent, spot, geo)


def mirrored(name, source, renames, parent=None):
    """The whole tree below `source` once more, on the car's other side: the same meshes below one node that mirrors. `renames` is (old, new) in the names."""
    top = node(name, parent, C(0, 0, 0))
    top.scale = (-1, 1, 1)
    bpy.context.view_layer.update()

    def copy(thing, above):
        old, new = renames
        assert old in thing.name, f'{thing.name} has no {old} to rename'
        twin = bpy.data.objects.new(thing.name.replace(old, new), thing.data)
        bpy.context.scene.collection.objects.link(twin)
        # So that more can hang on it, still given as if it were on the source's side.
        kit.world[twin.name], kit.aimed[twin.name] = kit.world[thing.name], kit.aimed[thing.name]
        twin.parent = above
        twin.location, twin.rotation_mode = thing.location, thing.rotation_mode
        twin.rotation_euler, twin.scale = thing.rotation_euler, thing.scale
        for key in thing.keys():
            twin[key] = [one.replace(old, new) for one in thing[key]] if key == 'flex' else thing[key]
        if 'along' in thing:
            # The skin's ends are places in the car, so they change sides too: both share one mesh with its weights.
            twin['along'] = [-v if k % 3 == 0 else v for k, v in enumerate(thing['along'])]
        for child in thing.children:
            copy(child, twin)

    copy(source, top)
    return top
