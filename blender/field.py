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


def mesh(outline, holes=(), step=9.0, rim=()):
    """Points within an outline, closer together near its edge (`rim`: distances from it), and the triangles between them. The first len(outline) are the outline's."""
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
    points, faces = mesh(outline, holes, step, rim)
    lay(geo, mat, points, faces, height, False)
    lay(geo, mat, points, faces, lambda p: height(p) + thick, True)
    for loop, inner in [(np.asarray(outline, float), False), *((np.asarray(h, float), True) for h in holes)]:
        y = height(loop)
        n = len(loop)
        low, high = [Vector((p[0], h, p[1])) for p, h in zip(loop, y)], [Vector((p[0], h + thick, p[1])) for p, h in zip(loop, y)]
        turn = sum(loop[i - 1][0] * loop[i][1] - loop[i][0] * loop[i - 1][1] for i in range(n)) > 0
        geo.add(low + high, [(i, (i + 1) % n, n + (i + 1) % n, n + i)[:: 1 if turn == inner else -1] for i in range(n)], mat)
    return geo


def disc(x, z, r, n=20):
    return np.array([[x + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)] for k in range(n)])


def volume(points, faces, low, high, wall):
    """Liters between two skins with a wall taken off, over their triangles."""
    p = points[np.array(faces)]
    a = np.abs((p[:, 1, 0] - p[:, 0, 0]) * (p[:, 2, 1] - p[:, 0, 1]) - (p[:, 1, 1] - p[:, 0, 1]) * (p[:, 2, 0] - p[:, 0, 0])) / 2
    middle = p.mean(1)
    return float((a * np.maximum(0, high(middle) - low(middle) - 2 * wall)).sum() / 1e6)
