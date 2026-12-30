"""
Pressed and molded sheets that follow a painted skin from behind: a door's inner frame, its lining, a tailgate's. Their depth is a sum of
fields, each a closed outline with a slope along its edge, so a shelf, a bowl, or a rim is one line of code:

    field = Relief(8, Step(rim, 36, 14), Step(shelf, 60, 5))
    relief(geo, skin, 'steel-bare', outline, field, 1, holes=[…])

Outlines are (u, v) on a `Skin` (skin.py), and depths are mm from the skin to the inside. The mesh has lines where each slope starts and
ends, so edges stay clean at any angle.
"""
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from skin import area, car, edge_far, even, inside, rounded


def clean(loop):
    """Without points that fall together or turn back on themselves, as they do where an outline was pushed against a line."""
    loop = np.asarray(loop, float)
    while True:
        loop = apart(loop)
        a, b = np.roll(loop, 1, 0) - loop, np.roll(loop, -1, 0) - loop
        spike = (a * b).sum(1) > 0.94 * np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1)
        if not spike.any():
            return loop
        loop = np.delete(loop, int(np.argmax(spike)), 0)


def apart(loop):
    keep = [loop[0]]
    for p in loop[1:]:
        if np.linalg.norm(p - keep[-1]) > 0.5:
            keep.append(p)
    while np.linalg.norm(keep[0] - keep[-1]) < 0.5:
        keep.pop()
    return np.array(keep)


def calm(loop, times=6, corner=25.0, axis=None):
    """
    Takes the small waves out of a closed outline and keeps its corners. An outline that's moved far into itself (`moved`) needs it: half a
    millimeter of unrest in the line becomes 3 mm when it's moved by 35. Points on u = `axis` stay.
    """
    loop = clean(loop)
    # A corner shows over three points to each side, noise doesn't.
    a, b = loop - np.roll(loop, 3, 0), np.roll(loop, -3, 0) - loop
    turn = np.degrees(np.arccos(np.clip((a * b).sum(1) / np.maximum(1e-9, np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1)), -1, 1)))
    free = np.clip(1 - (turn - corner) / corner, 0, 1)[:, None] * 0.5
    if axis is not None:
        free[np.abs(loop[:, 0] - axis) < 1] = 0
    for _ in range(times):
        loop = loop + ((np.roll(loop, 1, 0) + np.roll(loop, -1, 0)) / 2 - loop) * free
    return loop


class Step:
    """`by` mm deeper within `loop`, over a slope `soft` wide, inward from the loop. `round_`: its corners."""

    def __init__(self, loop, by, soft=8.0, round_=12.0, step=9.0):
        self.loop = even(rounded(clean(loop), round_), step, True)
        self.by, self.soft = by, soft

    def far(self, uv):
        return edge_far(self.loop, uv) * np.where(inside(self.loop, uv), 1, -1)

    def __call__(self, uv):
        t = np.clip(self.far(uv) / self.soft, 0, 1)
        return self.by * t * t * (3 - 2 * t)

    def lines(self):
        """Where it starts and ends, wherever that isn't too narrow, and one every 6 mm between: with fewer, light breaks up into patches."""
        a = self.loop
        way = np.roll(a, -1, 0) - np.roll(a, 1, 0)
        side = np.stack([-way[:, 1], way[:, 0]], 1) / np.maximum(1e-9, np.linalg.norm(way, axis=1))[:, None] * (1 if area(a) > 0 else -1)
        out = [(a, np.ones(len(a), bool))]
        n = max(2, round(self.soft / 6))
        for share in np.arange(1, n + 1) / n:
            b = a + side * self.soft * share
            out.append((b, self.far(b) > self.soft * share * 0.93))
        return out


class Along:
    """A depth given by hand, as a function of (u, v), such as a slow curve. Without lines of its own."""

    def __init__(self, f):
        self.f = f

    def __call__(self, uv):
        return self.f(uv)

    def lines(self):
        return []


class Relief:
    def __init__(self, base, *steps):
        self.base, self.steps = base, steps

    def __call__(self, uv):
        uv = np.asarray(uv, float).reshape(-1, 2)
        return self.base + sum((one(uv) for one in self.steps), np.zeros(len(uv)))


def relief(geo, skin, mat, outline, field, thick, holes=(), grid=14.0, corner=10.0, step=9.0, mirror=False, back=None, hem=0.0):
    """
    The sheet, with both faces and closed edges. `mat`: a name, or a function that gives one per place (n x 2) for an insert in another
    material. `mirror`: also the half at -u, for a sheet across the car's middle whose outline has a side on u = 0. `hem`: how far its
    edge folds toward the skin.
    """
    loops = [even(rounded(clean(l), corner if k == 0 else 6, axis=0.0 if mirror else None), step, True) for k, l in enumerate((outline, *holes))]
    lines = [one for s in field.steps for one in s.lines()]
    points, edges = list(loops), []
    base = 0
    for l in loops:
        edges += [(base + i, base + (i + 1) % len(l)) for i in range(len(l))]
        base += len(l)
    def clear(p, room):
        good = inside(loops[0], p)
        for h in loops[1:]:
            good &= ~inside(h, p)
        for l in loops:
            good &= edge_far(l, p) > room
        return good
    taken = []
    for line, ok in lines:
        keep = ok & clear(line, 1.5)
        points.append(line)
        # Points that aren't wanted stay in the list, without a line: triangles outside are dropped, and those inside do no harm.
        points[-1] = line[keep]
        index = np.cumsum(keep) - 1 + base
        edges += [(int(index[i]), int(index[(i + 1) % len(line)])) for i in range(len(line)) if keep[i] and keep[(i + 1) % len(line)]]
        base += int(keep.sum())
        taken.append(line[keep])
    low, high = loops[0].min(0), loops[0].max(0)
    us, vs = np.arange(low[0], high[0], grid), np.arange(low[1], high[1], grid * 0.87)
    spots = np.array([(u + (grid / 2 if k % 2 else 0), v) for k, v in enumerate(vs) for u in us])
    spots = spots[clear(spots, step * 0.7)]
    for line in taken:
        if len(line):
            near = np.min(np.linalg.norm(spots[:, None] - line[None], axis=2), 1)
            spots = spots[near > step * 0.62]
    points.append(spots)
    found, _, tris, *_ = delaunay_2d_cdt([Vector(p) for p in np.vstack(points)], edges, [], 0, 1e-6)
    found = np.array([list(p) for p in found])
    tris = np.array([t for t in tris if len(t) == 3])
    middle = found[tris].mean(1)
    good = inside(loops[0], middle)
    for h in loops[1:]:
        good &= ~inside(h, middle)
    tris, middle = tris[good], middle[good]
    names = [mat] * len(tris) if isinstance(mat, str) else list(mat(middle))

    def lying(uv, more=0.0):
        """Places and normals of the face toward the cabin, `more` mm deeper."""
        d, e = field(uv), 0.3
        p, n, a, b = skin(uv)
        hu = (field(uv + [e, 0]) - field(uv - [e, 0])) / (2 * e)
        hv = (field(uv + [0, e]) - field(uv - [0, e])) / (2 * e)
        g = np.stack([np.stack([(a * a).sum(1), (a * b).sum(1)], 1), np.stack([(a * b).sum(1), (b * b).sum(1)], 1)], 1)
        w = np.linalg.solve(g, np.stack([hu, hv], 1)[..., None])[..., 0]
        out = n + a * w[:, :1] + b * w[:, 1:]
        return p - n * (d + more)[:, None], -out / np.linalg.norm(out, axis=1, keepdims=True), n

    inner, normal, _ = lying(found, thick)
    outer, _, _ = lying(found)
    for flip in ((1, -1) if mirror else (1,)):
        scale = np.array([flip, 1, 1])
        for places, normals, cover in ((inner, normal, None), (outer, -normal, back)):
            p, n = [car(q) for q in places * scale], [car(q) for q in normals * scale]
            for name in dict.fromkeys(names):
                faces = []
                for f, one in zip(tris.tolist(), names):
                    if one == name:
                        w = (p[f[1]] - p[f[0]]).cross(p[f[2]] - p[f[0]])
                        faces.append(tuple(f) if w.dot(n[f[0]] + n[f[1]] + n[f[2]]) > 0 else tuple(f[::-1]))
                used = sorted({i for f in faces for i in f})
                new = {old: k for k, old in enumerate(used)}
                geo.add([p[i] for i in used], [tuple(new[i] for i in f) for f in faces], cover or name, [n[i] for i in used])
        for k, l in enumerate(loops):
            a, _, n = lying(l, thick)
            b, _, _ = lying(l)
            b = b + n * (hem if k == 0 else 0)
            m = len(l)
            for i in range(m):
                j = (i + 1) % m
                if mirror and abs(l[i][0]) < 1 and abs(l[j][0]) < 1:
                    continue
                q = [car(x * scale) for x in (a[i], a[j], b[j], b[i])]
                # Away from the sheet: out of the outline, or into a hole.
                mid = car(a[i] * scale) * 0
                inward = car(skin(np.array([(l[i] + l[j]) / 2 + np.array([-(l[j] - l[i])[1], (l[j] - l[i])[0]]) * (0.02 if area(l) > 0 else -0.02)]))[0][0] * scale) - car(skin(np.array([(l[i] + l[j]) / 2]))[0][0] * scale)
                way = (q[1] - q[0]).cross(q[2] - q[0])
                wrong = way.dot(inward) > 0
                if k:
                    wrong = not wrong
                geo.add(q, [(3, 2, 1, 0) if wrong else (0, 1, 2, 3)], back or names[0])
    return geo
