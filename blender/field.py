"""
Shapes that are a height over an outline: a blow-molded tank, a heat shield, a floor cover. Give the outline in x and z, and heights as functions of points
(numpy, n x 2); the skin's points and its smooth normals come from here. In the car's millimeters or any other frame whose y is up.
"""
import math

import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt


def smooth(points, step=9.0):
    """A closed, rounded line through the points (Catmull-Rom), in even steps."""
    p = np.asarray(points, float)
    t = np.linspace(0, 1, 24, endpoint=False)[:, None]
    fine = []
    for i in range(len(p)):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % len(p)], p[(i + 2) % len(p)]
        fine.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    return even(np.vstack(fine), step)


def even(line, step):
    """The same closed line in even steps."""
    line = np.vstack([line, line[:1]])
    along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    at = np.linspace(0, along[-1], max(8, round(along[-1] / step)), endpoint=False)
    return np.stack([np.interp(at, along, line[:, k]) for k in (0, 1)], 1)


def off(points, line, closed=True):
    """How far points are from a line."""
    a = np.asarray(line, float)
    b = np.roll(a, -1, 0) if closed else a[1:]
    a = a if closed else a[:-1]
    best = np.full(len(points), 1e9)
    for p, q in zip(a, b):
        d = q - p
        t = np.clip(((points - p) @ d) / max(1e-9, d @ d), 0, 1)
        best = np.minimum(best, np.linalg.norm(points - p - t[:, None] * d, axis=1))
    return best


def within(points, line):
    a, b = np.asarray(line, float), np.roll(np.asarray(line, float), -1, 0)
    x, y = points[:, 0], points[:, 1]
    out = np.zeros(len(points), bool)
    for p, q in zip(a, b):
        cross = (p[1] > y) != (q[1] > y)
        with np.errstate(divide='ignore', invalid='ignore'):
            out ^= cross & (x < (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1]) + p[0])
    return out


def ramp(value, start, stop):
    """0 before `start`, 1 after `stop`, and soft between."""
    t = np.clip((value - start) / (stop - start), 0, 1)
    return t * t * (3 - 2 * t)


class Relief:
    """
    A sheet's height as steps on top of each other, read off a photo one after the other. It's a function of points, for `plate`:

        height = Relief(lambda p: 176 + 0 * p[:, 0]).field(corners, 8).band(line, 9, 6).cup(x, z, 12, 10)

    Each step takes what's within it to `high` above the base, with a wall `slope` wide around it. Later ones win, and equal heights run into
    each other without a seam, so bands may cross. `lines()` says where it bends, so that `mesh` has points there: walls stay crisp on a coarse grid.
    """

    def __init__(self, base):
        self.base, self.steps = base, []

    def field(self, corners, high, slope=5.0, r=8.0):
        """A closed area with round corners. The wall lies inside it."""
        from kit import fillet
        line = np.array([[p.x, p.y] for p in fillet([Vector(p) for p in corners], r, 4)]) if r else np.asarray(corners, float)
        self.steps.append((line, True, 0.0, high, slope))
        return self

    def band(self, line, half, high, slope=5.0):
        """A bead or a rib along an open line: `half` its width on top, plus the walls."""
        self.steps.append((np.asarray(line, float), False, half, high, slope))
        return self

    def cup(self, x, z, r, high, slope=5.0):
        """A round seat."""
        return self.band([(x, z), (x + 0.01, z)], r, high, slope)

    def __call__(self, p):
        base = self.base(p)
        y = np.zeros(len(p))
        for line, closed, half, high, slope in self.steps:
            reach = half + slope + 1
            near = np.flatnonzero(np.all((p > line.min(0) - reach) & (p < line.max(0) + reach), axis=1))
            if not len(near):
                continue
            q = p[near]
            far = off(q, line, closed)
            part = ramp(np.where(within(q, line), far, -far), 0, slope) if closed else 1 - ramp(far, half, half + slope)
            y[near] = y[near] * (1 - part) + high * part
        return base + y

    def lines(self, step=5.0):
        """Rows of points along the top and the foot of every wall."""
        out = []
        for line, closed, half, _, slope in self.steps:
            if closed:
                line = even(line, step)
                way = np.roll(line, -1, 0) - np.roll(line, 1, 0)
                side = np.stack([-way[:, 1], way[:, 0]], 1) / np.maximum(1e-9, np.linalg.norm(way, axis=1))[:, None]
                side = side if within(line[:1] + side[:1] * 0.5, line)[0] else -side
                out += [line + side * d for d in (0, slope / 2, slope)]
                continue
            for d in (half, half + slope / 2, half + slope):
                ring = []
                for a, b in zip(line[:-1], line[1:]):
                    way = (b - a) / max(1e-9, np.linalg.norm(b - a))
                    side = np.array([-way[1], way[0]]) * d
                    count = max(1, round(np.linalg.norm(b - a) / step))
                    ring += [a + (b - a) * k / count + s * side for k in range(count + 1) for s in (1, -1)]
                for end, way in ((line[0], line[0] - line[1]), (line[-1], line[-1] - line[-2])):
                    turn = math.atan2(way[1], way[0])
                    n = max(4, round(math.pi * d / step))
                    ring += [end + d * np.array([math.cos(t), math.sin(t)]) for t in (turn + math.pi * (k / n - 0.5) for k in range(n + 1))]
                ring = np.array(ring)
                out.append(ring[off(ring, line, False) > d * 0.98])
        return out


def thin(points, gap):
    """Leaves out points closer than `gap` to one before them."""
    seen, out = {}, []
    for p in points:
        x, z = int(p[0] // gap), int(p[1] // gap)
        if any((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 < gap * gap for i in (-1, 0, 1) for j in (-1, 0, 1) for q in seen.get((x + i, z + j), ())):
            continue
        seen.setdefault((x, z), []).append(p)
        out.append(p)
    return np.array(out).reshape(-1, 2)


def mesh(outline, holes=(), step=9.0, rim=(), lines=()):
    """Points within an outline, closer together near its edge (`rim`: distances from it) and along `lines`, and the triangles between them. The first len(outline) are the outline's."""
    outline = np.asarray(outline, float)
    loops = [outline, *(np.asarray(h, float) for h in holes)]
    lo, hi = outline.min(0), outline.max(0)
    xs, zs = np.arange(lo[0], hi[0], step), np.arange(lo[1], hi[1], step)
    grid = np.array([[x + (step / 2 if k % 2 else 0), z] for k, z in enumerate(zs) for x in xs])
    near = np.min([off(grid, loop) for loop in loops], 0)
    keep = [grid[(near > max([0, *rim]) + step * 0.6) & within(grid, outline) & ~np.any([within(grid, h) for h in loops[1:]] or [np.zeros(len(grid), bool)], 0)]]
    way = np.roll(outline, -1, 0) - np.roll(outline, 1, 0)
    side = np.stack([-way[:, 1], way[:, 0]], 1) / np.linalg.norm(way, axis=1)[:, None]
    if not within(outline[:1] + side[:1], outline)[0]:
        side = -side
    for d in rim:
        ring = outline + side * d
        keep.append(ring[(np.min([off(ring, loop) for loop in loops], 0) > d * 0.93) & within(ring, outline)])
    if len(lines):
        extra = thin(np.vstack(lines), 1.6)
        clear = max([0, *rim]) + 0.8
        extra = extra[within(extra, outline) & (np.min([off(extra, loop) for loop in loops], 0) > clear) & ~np.any([within(extra, h) for h in loops[1:]] or [np.zeros(len(extra), bool)], 0)]
        cells = {}
        for x, z in extra:
            cells.setdefault((int(x // step), int(z // step)), []).append((x, z))
        free = lambda p: not any((p[0] - x) ** 2 + (p[1] - z) ** 2 < (step * 0.45) ** 2 for i in (-1, 0, 1) for j in (-1, 0, 1) for x, z in cells.get((int(p[0] // step) + i, int(p[1] // step) + j), ()))
        keep[0] = keep[0][[free(p) for p in keep[0]]] if len(keep[0]) else keep[0]
        keep.append(extra)
    points = np.vstack([*loops, *keep])
    edges, base = [], 0
    for loop in loops:
        edges += [(base + i, base + (i + 1) % len(loop)) for i in range(len(loop))]
        base += len(loop)
    found, _, faces, *_ = delaunay_2d_cdt([Vector(p) for p in points], edges, [], 0, 1e-4)
    found = np.array([list(p) for p in found])
    middle = np.array([found[list(f)].mean(0) for f in faces])
    good = within(middle, outline) & ~np.any([within(middle, h) for h in loops[1:]] or [np.zeros(len(middle), bool)], 0)
    return found, [f for f, ok in zip(faces, good) if ok]


def lay(geo, mat, points, faces, height, up=True, sharp=False):
    """Puts one skin into a Geo: `height(points)` gives y. `up`: which way it faces."""
    y = height(points)
    e = 0.05
    gx = (height(points + [e, 0]) - height(points - [e, 0])) / (2 * e)
    gz = (height(points + [0, e]) - height(points - [0, e])) / (2 * e)
    n = np.stack([-gx, np.ones(len(points)), -gz], 1)
    n = n / np.linalg.norm(n, axis=1)[:, None] * (1 if up else -1)
    turned = []
    for a, b, c in faces:
        p, q, r = points[a], points[b], points[c]
        # In x and z, seen from above: counterclockwise means that the normal looks down.
        down = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]) > 0
        turned.append((a, b, c) if down != up else (c, b, a))
    verts = [Vector((p[0], h, p[1])) for p, h in zip(points, y)]
    return geo.add(verts, turned, mat, None if sharp else [Vector(v) for v in n])


def plate(geo, mat, outline, height, thick, holes=(), step=9.0, rim=(2.0,)):
    """A pressed or molded sheet: `height` is its lower face, `thick` goes up. Its edges are closed."""
    points, faces = mesh(outline, holes, step, rim, height.lines() if isinstance(height, Relief) else ())
    lay(geo, mat, points, faces, height, False)
    lay(geo, mat, points, faces, lambda p: height(p) + thick, True)
    for loop, inner in [(np.asarray(outline, float), False), *((np.asarray(h, float), True) for h in holes)]:
        y = height(loop)
        n = len(loop)
        low, high = [Vector((p[0], h, p[1])) for p, h in zip(loop, y)], [Vector((p[0], h + thick, p[1])) for p, h in zip(loop, y)]
        turn = sum(loop[i - 1][0] * loop[i][1] - loop[i][0] * loop[i - 1][1] for i in range(n)) > 0
        geo.add(low + high, [(i, (i + 1) % n, n + (i + 1) % n, n + i)[:: 1 if turn == inner else -1] for i in range(n)], mat)
    return geo


def rounding(distance, r):
    """How far a rounded edge has come up from its foot: 0 at the outline, `r` once `distance` is `r`, a quarter circle between."""
    t = np.clip(1 - distance / r, 0, 1)
    return r * np.sqrt(np.maximum(0, 1 - t * t))


def shell(geo, mat, outline, low, high, holes=(), step=9.0, rim=(1.5, 4.0, 8.0)):
    """A closed box of two pressed halves, or any body that's a floor and a roof over one outline: `low` and `high` are its two heights. Holes go through."""
    lines = [one for h in (low, high) if isinstance(h, Relief) for one in h.lines()]
    points, faces = mesh(outline, holes, step, rim, lines)
    lay(geo, mat, points, faces, low, False)
    lay(geo, mat, points, faces, high, True)
    for loop, inner in [(np.asarray(outline, float), False), *((np.asarray(h, float), True) for h in holes)]:
        n = len(loop)
        foot, top = [Vector((p[0], h, p[1])) for p, h in zip(loop, low(loop))], [Vector((p[0], h, p[1])) for p, h in zip(loop, high(loop))]
        turn = sum(loop[i - 1][0] * loop[i][1] - loop[i][0] * loop[i - 1][1] for i in range(n)) > 0
        geo.add(foot + top, [(i, (i + 1) % n, n + (i + 1) % n, n + i)[:: 1 if turn == inner else -1] for i in range(n)], mat)
    return geo


def disc(x, z, r, n=20):
    return np.array([[x + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)] for k in range(n)])


def volume(points, faces, low, high, wall):
    """Liters between two skins with a wall taken off, over their triangles."""
    p = points[np.array(faces)]
    a = np.abs((p[:, 1, 0] - p[:, 0, 0]) * (p[:, 2, 1] - p[:, 0, 1]) - (p[:, 1, 1] - p[:, 0, 1]) * (p[:, 2, 0] - p[:, 0, 0])) / 2
    middle = p.mean(1)
    return float((a * np.maximum(0, high(middle) - low(middle) - 2 * wall)).sum() / 1e6)
