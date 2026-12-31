"""
The liners in the four wheel arches: molded shells 1.6 mm thick, with ribs, fields, and clips. Where they run (around the tire, with room for full lock and a full bump) is
`wheel_houses` in assemblies/body-shell, and this file gives them their relief, which only ever goes away from the front wheels.

Which features there are, and how many clips, is off the catalog's three views of the front one (537208B) and its small picture of the rear one (614237F). How such a
shell looks is in photos of the front liner of the Prius beside it (53875-47030, 53876-47030). Angles go around the wheel: 0 is to the front, 90 up. No photo of this
car's own turned up, so where each rib is, is by eye: +- 40 mm along the arch.
"""
import math

import numpy as np

import details as D
from kit import Geo, box
from skin import car

SHELL = 1.6
AXLE = 326.0


def ease(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def field(a, b, a0, a1, b0, b1, high, soft=9.0):
    """A raised field between two places along the arch and two across, in mm, with sloped sides."""
    inside = np.minimum(np.minimum(a - a0, a1 - a), np.minimum(b - b0, b1 - b))
    return high * ease(inside / soft)


def front(deg, x, wall):
    """How far out the front one stands, at an angle, a place across, and a depth down its inner wall (0 on the tread)."""
    a = np.radians(deg) * 415
    at = lambda d: math.radians(d) * 415
    h = np.zeros_like(a)
    up = lambda *one: np.maximum(h, field(a, x, *one))
    # Across the arch: ribs that stop before both edges.
    for d, w in ((54, 16), (70, 18), (104, 14), (118, 16), (131, 14), (145, 16)):
        h = up(at(d) - w, at(d) + w, 718, 806, 13, 9)
    # The flat box on top, with a smaller one in it, and the wedge before it: room for the washer's hose and the fender's sheet.
    h = up(at(80), at(97), 718, 806, 9)
    h = np.maximum(h, np.where(h > 8.5, field(a, x, at(83), at(94), 732, 792, 14, 6), 0))
    wedge = 60 * np.clip((a - at(57)) / (at(67) - at(57)), 0, 1)
    h = np.maximum(h, field(a, x, at(57), at(67), 760 - wedge / 2, 760 + wedge / 2, 14, 7))
    # In front of the wheel, where it's wide: three upright ribs with round ends, and a slanted one above them.
    for x0, top in ((560, 24), (632, 14), (704, 20)):
        h = up(at(-14), at(top), x0 - 15, x0 + 15, 14)
    h = np.maximum(h, field(a - (x - 600) * 0.35, x, at(31), at(35.5), 540, 660, 13, 7))
    # Behind the wheel two, down to the sill.
    for x0 in (640, 730):
        h = up(at(163), at(192), x0 - 16, x0 + 16, 11)
    # A groove along its outer edge, all around: it keeps the thin edge straight.
    h = np.maximum(h, field(x, a, 812, 830, -1e4, 1e4, 4, 6))
    # And the inner wall in front: a big flat field.
    w = field(a, wall, at(-9), at(12), 28, 130, 4, 10)
    # Where the body's sheets come close at its inner corner, it stays 2 mm nearer to the wheel.
    h = h - (9 + 8 * (deg > 150)) * ease((612 - x) / 25)
    # Its lower rear end stands off the body, so that water behind it runs out below.
    h = h - 12 * ease((deg - 164) / 8) * ease((x - 600) / 30)
    return h * (wall <= 0) + (w - 3.4) * (wall > 0)


def rear(deg, x, wall):
    """The rear one lies in a steel house, so its ribs go toward the wheel: softer ones, and mostly along the arch. Its inner wall lies closer to the steel, off the tire."""
    a = np.radians(deg) * 372
    at = lambda d: math.radians(d) * 372
    h = np.zeros_like(a)
    for x0 in (700, 738, 776):
        h = np.maximum(h, field(x, a, x0 - 11, x0 + 11, at(38), at(150), 5, 9))
    for d in (52, 78, 104, 128):
        h = np.maximum(h, field(a, x, at(d) - 12, at(d) + 12, 672, 812, 7, 9))
    for x0 in (700, 760):
        h = np.maximum(h, field(a, x, at(156), at(186), x0 - 14, x0 + 14, 6, 9))
    return (-3.2 - h - 1.5 * ease((deg - 132) / 8)) * (wall <= 0) + 3.4 * ease(wall / 16) * (wall > 0)


def shell(geo, mat, rows, z, relief, thick=SHELL, flip=1):
    """A closed sheet through the six lines that `wheel_houses` gives, from the arch's edge over the tread to the inner wall's end."""
    rows = np.array(rows, float)
    count = rows.shape[1]
    parts = [2, 4, 40, 3, 14]
    lines, walls = [], []
    for k, n in enumerate(parts):
        t = np.linspace(0, 1, n + 1)[: None if k == len(parts) - 1 else -1]
        for s in t:
            lines.append(rows[k] * (1 - s) + rows[k + 1] * s)
            walls.append(np.linalg.norm(rows[4] - rows[5], axis=1) * s if k == 4 else np.zeros(count))
    p, wall = np.array(lines), np.array(walls)
    y, w = p[..., 1] - AXLE, p[..., 2] - z
    r = np.hypot(y, w)
    out = np.stack([np.zeros_like(r), y / r, w / r], -1)
    side = np.zeros_like(out)
    side[..., 0] = -1
    # On the tread it's thick outward, on the inner wall toward the car's middle, and in the corner between both.
    m = np.cumsum([0, *parts])
    turn = np.clip((np.arange(len(p)) - m[3]) / 3, 0, 1)[:, None, None]
    way = out * (1 - turn) + side * turn
    way /= np.linalg.norm(way, axis=-1, keepdims=True)
    deg = np.degrees(np.unwrap(np.arctan2(y, w), axis=1))
    h = relief(deg, p[..., 0], np.where(np.arange(len(p))[:, None] > m[4], np.maximum(wall, 1e-3), 0))
    # The line to the arch's edge stays as it is.
    h[: m[1] + 2] = 0
    face = p + way * h[..., None]
    back = face + way * thick
    n, k_ = p.shape[:2]
    index = lambda i, j, b: (b * n + i) * k_ + j
    faces = []
    for i in range(n - 1):
        for j in range(k_ - 1):
            if np.linalg.norm(p[i, j] - p[i + 1, j]) + np.linalg.norm(p[i, j + 1] - p[i + 1, j + 1]) < 0.02:
                continue
            faces += [(index(i, j, 0), index(i, j + 1, 0), index(i + 1, j + 1, 0), index(i + 1, j, 0)), (index(i, j, 1), index(i + 1, j, 1), index(i + 1, j + 1, 1), index(i, j + 1, 1))]
    edges = {}
    for f in faces:
        for a, b in zip(f, f[1:] + f[:1]):
            edges[(a, b)] = True
    half = n * k_
    rim = [(b, a, a + half, b + half) for a, b in edges if a < half and b < half and (b, a) not in edges]
    faces += rim
    all_ = np.vstack([face.reshape(-1, 3), back.reshape(-1, 3)]) * [flip, 1, 1]
    used = sorted({v for f in faces for v in f})
    to = {v: i for i, v in enumerate(used)}
    geo.add([car(all_[v]) for v in used], [tuple(to[v] for v in f)[:: -flip] for f in faces], mat, sharp=42)
    return face


def spots(face, z, places):
    """Where clips go: (angle, how far left) on the tread, as (place, way toward the wheel)."""
    out = []
    y, w = face[..., 1] - AXLE, face[..., 2] - z
    deg = np.degrees(np.unwrap(np.arctan2(y, w), axis=1))
    tread = slice(3, 47)
    for d, x in places:
        far = np.abs(deg[tread] - d) * 6.6 + np.abs(face[tread][..., 0] - x)
        i, j = np.unravel_index(int(np.argmin(far)), far.shape)
        q = face[tread][i, j]
        way = np.array([0, AXLE - q[1], z - q[2]])
        out.append((tuple(float(v) for v in q + way / np.linalg.norm(way) * 0.4), tuple(float(v) for v in way / np.linalg.norm(way))))
    return out


FRONT_CLIPS = ((62, 804), (88, 804), (112, 804), (138, 804), (28, 600), (20, 760), (4, 520), (-12, 600), (-12, 744), (176, 600))
FRONT_SCREWS = ((40, 804), (158, 804), (172, 780), (178, 716), (186, 560))
REAR_CLIPS = ((60, 690), (90, 690), (122, 690), (70, 826), (112, 826))


def foot(geo, mat, face, flip):
    """The front one's floor: from its lower front end a plate goes on forward below the bumper's corner, with an edge and ribs. The bumper's foot is clipped to it."""
    from kit import loft
    end = face[8:46, 0]
    y, z = float(end[:, 1].mean()), float(end[:, 2].mean())
    p = lambda x, h, w: car((x * flip, y + h, w))
    line = [(0, z - 2), (-6, z + 8), (-6, z + 78), (6, z + 82), (6, z + 84), (-8, z + 80), (-8, z + 7), (-2, z - 3)]
    loft(geo, mat, [[p(x, h, w) for h, w in line][:: flip] for x in np.linspace(556, 800, 14)])
    for x in (590, 640, 690, 740):
        box(rib := Geo(), mat, -1.2, 1.2, 0, 66, 0, 8, 0.4)
        from kit import frame
        geo.put(rib, frame(p(x, -6.4, z + 10), car((1, 0, 0)), car((0, 0, 1))))


def build(b, body):
    """`b` is build.py, `body` is body-shell's."""
    from kit import node
    for name, z, relief, mat in (('front-wheel-liner', 1390, front, 'plastic-black-grained'), ('rear-wheel-liner', -1390, rear, 'plastic-black-grained')):
        lines = []
        body.wheel_houses(None, (z,), take=lines)
        for flip, hand in ((1, 'left'), (-1, 'right')):
            geo = Geo()
            face = shell(geo, mat, lines[0], z, relief, flip=flip)
            if z > 0:
                foot(geo, mat, face, flip)
            b.MADE.add(name)
            node(f'{name}-{hand}', b.ROOT, car((flip * 780, 700, z)), D.has(geo, 'molding', 'ribs', 'clips'), out=[0.25 * flip, 0, 0])
        if z > 0:
            b.many('front-wheel-liner-screw', b.screw, b.both(spots(face, z, FRONT_SCREWS)))
            b.many('front-wheel-liner-clip', b.rivet, b.both(spots(face, z, FRONT_CLIPS)))
        else:
            b.many('rear-wheel-liner-clip', b.rivet, b.both(spots(face, z, REAR_CLIPS)))
