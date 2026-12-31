"""
The head of the door mirror as a skin and lines, without Blender: `place(a, f, out)` is a spot on it, `out` mm above it.

`a` runs around the head's own middle as one looks at it from the front (radians, 0 at the tip, pi/2 on top), and `f` from the rear (-pi/2) to the front
(pi/2). So the cover, the lamp, and the housing are bands between two lines: `edge` (the cover's rim, all around), `low` (the lamp's lower edge), and
`opening` (the hole for the glass). The lines are fit/fit.py's, the middle of what the photos say.
"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, 'fit/head.json'), encoding='utf8') as _file:
    HEAD = json.load(_file)
MIDDLE = np.array(HEAD['middle'])


def fib(n):
    i = np.arange(n) + 0.5
    y = 1 - 2 * i / n
    a = np.pi * (1 + 5**0.5) * i
    return np.stack([np.sqrt(1 - y**2) * np.cos(a), y, np.sqrt(1 - y**2) * np.sin(a)], 1)


_layers = [(width, fib(len(high)), np.array(high)) for width, high in HEAD['bumps']]


def way(a, f):
    a, f = np.broadcast_arrays(np.asarray(a, float), np.asarray(f, float))
    return np.stack([np.cos(f) * np.cos(a), np.cos(f) * np.sin(a), np.sin(f)], -1)


def reach(d):
    return HEAD['mean'] + sum(np.exp((d @ knots.T - 1) / width**2) @ high for width, knots, high in _layers)


def angles(points):
    p = np.asarray(points, float) - MIDDLE
    return np.arctan2(p[:, 1], p[:, 0]), np.arctan2(p[:, 2], np.hypot(p[:, 0], p[:, 1]))


def around(points, soft=0.0):
    """A closed line around the head as a function of `a`."""
    a, f = angles(points)
    order = np.argsort(a)
    a, f = a[order], f[order]
    grid = np.linspace(-np.pi, np.pi, 1441)
    v = np.interp(grid, np.r_[a[-1] - 2 * np.pi, a, a[0] + 2 * np.pi], np.r_[f[-1], f, f[0]])
    if soft:
        k = np.exp(-0.5 * (np.arange(-60, 61) * (grid[1] - grid[0]) / soft) ** 2)
        v = np.convolve(np.r_[v[-61:-1], v, v[1:61]], k / k.sum(), 'valid')
    return lambda x: np.interp((np.asarray(x) + np.pi) % (2 * np.pi) - np.pi, grid, v)


def front(points):
    """Lines seen from the front, (left, up): where they lie on the head's front half, or on its outline when they'd miss it."""
    out = []
    for x, y in points:
        a, h = np.arctan2(y - MIDDLE[1], x - MIDDLE[0]), np.hypot(x - MIDDLE[0], y - MIDDLE[1])
        f = np.linspace(1.5, -0.5, 801)
        far = reach(way(a, f)) * np.cos(f)
        hit = np.flatnonzero(far >= h)
        out.append(place(a, f[hit[0] if len(hit) else far.argmax()], fold=False))
    return np.array(out)


# From the inner rear corner along the foot, the tongue, the lamp's upper edge, the tip, and back over the top.
_LOWER = [(813, 1014), (832, 1009), (850, 1008), (868, 1007.5), (874, 1005), (879, 999.5), (890, 999.5), (904, 1001.5), (911, 1005), (919, 1014.5), (927, 1024.5), (933, 1031), (939, 1035), (948, 1036.7), (965, 1038.8), (980, 1040.6), (998, 1043.5), (1014, 1047.5)]
_REAR = [(1026, 1055, 806), (1024, 1072, 799), (1018, 1090, 795), (1006, 1106, 794), (988, 1117, 795), (966, 1127, 799), (935, 1137, 808), (905, 1142, 816), (872, 1143, 820), (848, 1141, 823), (829, 1136, 829), (813, 1129, 835),
         (801, 1118, 842), (793, 1103, 851), (789, 1085, 860), (789, 1066, 867), (791, 1048, 870), (796, 1032, 875), (803, 1020, 882)]
# The lamp's lower edge: one slow curve, straight to the eye from the front, then around the tip.
_LAMP = [(909, 1002.5, 882), (931, 1005, 865), (954, 1008.5, 850), (983, 1014.5, 834), (1006, 1021, 814), (1015, 1027, 806), (1021, 1035, 801), (1024, 1044, 799), (1027, 1052, 799)]


def flowing(points, n=12):
    """More points between those of a line, without corners (a cubic through each four)."""
    p = np.array(points, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        ab, bc, cd = (max(np.linalg.norm(v) ** 0.5, 1e-6) for v in (b - a, c - b, d - c))
        m1 = (c - b) / bc - (c - a) / (ab + bc) + (b - a) / ab
        m2 = (d - c) / cd - (d - b) / (bc + cd) + (c - b) / bc
        for s in np.arange(n) / n:
            out.append((2 * s**3 - 3 * s**2 + 1) * b + (s**3 - 2 * s**2 + s) * m1 * bc + (3 * s**2 - 2 * s**3) * c + (s**3 - s**2) * m2 * bc)
    return np.array([*out, p[-2]])


def smooth(points, soft=7):
    """A closed line read off a photo, evenly spaced, without the reader's trembling: straight sides stay straight, and corners get round."""
    p = np.array([*points, points[0]], float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    even = np.linspace(0, s[-1], 240, endpoint=False)
    p = np.stack([np.interp(even, s, p[:, k]) for k in range(3)], 1)
    k = np.exp(-0.5 * (np.arange(-40, 41) / soft) ** 2)
    return np.stack([np.convolve(np.r_[p[-40:, j], p[:, j], p[:40, j]], k / k.sum(), 'valid') for j in range(3)], 1)[::2]


GLASS = smooth(HEAD['rear']['glass'])
OPENING = smooth(HEAD['rear']['opening'])

# A fold in the cover, a hand's width long: it leaves the inner rear corner, and fades out over the lamp.
_FOLD = [(803, 1026), (817, 1026), (840, 1028), (859, 1029), (883, 1033), (907, 1036), (930, 1040), (941, 1041)]


def folded(a, f):
    """How far the cover steps in below its fold."""
    a, f = np.broadcast_arrays(np.asarray(a, float), np.asarray(f, float))
    under = np.clip((np.interp(a, _g, _h) - f) / 0.13 + 0.5, 0, 1)
    along = np.clip((_g[-1] + 0.12 - a) / 0.3, 0, 1) * np.clip((a - _g[0]) / 0.1, 0, 1)
    return 1.3 * under * under * (3 - 2 * under) * along


def place(a, f, out=0.0, fold=True):
    d = way(a, f)
    return MIDDLE + d * (reach(d) + out - (folded(a, f) if fold else 0))[..., None]


edge, opening = around(np.vstack([front(flowing(_LOWER)), flowing(_REAR)]), 0.012), around(OPENING, 0.03)
_a, _f = angles(flowing(_LAMP))
LAMP = (float(_a[0]), float(_a[-1]))  # from its inner tip to its outer end
low = lambda x: np.interp(x, _a, _f)
_g, _h = angles(np.vstack([[(797, 1034, 877)], front(_FOLD)]))


def lens(a, k, out=0.0, lo=None, hi=None):
    """
    A spot on the lamp's lens: `k` from its lower edge to its upper one. Its lower outer corner is squarer than the head, and stands out from it by
    some 6 mm, as the photos from the front have it.
    """
    lo, hi = low(a) if lo is None else lo, edge(a) if hi is None else hi
    e = np.clip((np.asarray(a) - LAMP[0]) / (LAMP[1] - LAMP[0]) * 2 - 1, 0, 1)
    return place(a, lo + (hi - lo) * k, 0.8 + CORNER * e * e * (3 - 2 * e) * (1 - 0.75 * np.asarray(k)) + out, fold=False)


CORNER = 5.5
