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
from kit import Geo, fastener, frame, loft, mesh_of, node, tube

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


def curve(points, soft=0.05):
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


def seam(geo, on, line):
    """A double seam over a pad: `line` is (up, share of the half width) places."""
    geo.details.update(['stitches'])
    for side in (-0.014, 0.014):
        tube(geo, THREAD, [on(up, share + side, 0.3) for up, share in line], 0.8, step=14, n=4)


def seams(geo, on, lo, hi, share=0.56, smile=None):
    """The two long seams of a back or a cushion, and the curved one across it."""
    for hand in (-1, 1):
        seam(geo, on, [(lo + (hi - lo) * k / 8, hand * (share + 0.12 * math.sin(math.pi * k / 8))) for k in range(9)])
    if smile:
        for off in (-3, 3):
            tube(geo, THREAD, [on(smile + off + 34 * (k / 6) ** 2, k / 6 * (share + 0.08), 0.3) for k in range(-6, 7)], 0.8, step=14, n=4)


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
    on = pad(geo, SKIN, back, lift(front), lift(rear), [(up + a, b) for a, b in half], x, wing, rows=26, around=48, **more)
    if flap:
        pad(geo, SKIN, back, lift(flap[0]), lift(flap[1]), [(up + a, b) for a, b in flap[2]], x, rows=20, around=48, round_=16)
    for hand in (-1, 1):
        tube(geo, 'chrome', [back(x + hand * posts, up + a, out) for a in (-long_, -long_ / 2, front[0][0] + 22)], 5, step=40, n=10)
        seam(geo, on, [(up + front[0][0] + (front[-1][0] - front[0][0]) * k / 8, hand * 0.72) for k in range(1, 8)])
    node(f'look-{name}', name, at, geo)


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


def buckle(name, parent, foot, top, side=(0, 0, 1), turn=False):
    """A buckle on its stalk, from `foot` to `top`, with the red button. With `turn` it can fold down around its foot."""
    geo = Geo()
    a, b = Vector(foot), Vector(top)
    way = (b - a).normalized()
    neck = b - way * 62
    strip(geo, BELT, [tuple(a), tuple((a + neck) / 2), tuple(neck)], 26, 5, side)
    block(geo, 'plastic-black', tuple(b - way * 31), tuple(way), side, (40, 18, 62), 5)
    block(geo, 'lamp-red', tuple(b - way * 3), tuple(way), side, (26, 12, 10), 2)
    (moving if turn else car_node)(name, parent, foot, geo)


def tongue(geo, at, way, side=(0, 0, 1)):
    """The metal plate on a stowed belt that goes into the buckle, with its black grip."""
    block(geo, 'plastic-black', at, way, side, (58, 11, 26), 4)
    low = tuple(Vector(at) - Vector(way).normalized() * 26)
    block(geo, 'steel-bare', low, way, side, (26, 2.4, 34), 0.8)


_bolt = {}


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
        for child in thing.children:
            copy(child, twin)

    copy(source, top)
    return top
