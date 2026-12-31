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
_LOWER = [(812, 1010), (830, 1005), (856, 1005), (867, 1004), (871, 1001), (876, 997), (888, 998), (908, 1002), (918, 1014), (926, 1024.5), (932, 1032), (938, 1036.5), (944, 1038.5), (951, 1037.5), (964, 1039.5), (995, 1045), (1015, 1049)]
_REAR = [(1027, 1056, 807), (1024, 1075, 799), (1016, 1092, 797), (1002, 1108, 797), (988, 1118, 798), (969, 1127, 801), (936, 1138, 810), (903, 1143, 818), (867, 1142, 822), (845, 1139, 826), (829, 1135, 831), (815, 1129, 838),
         (805, 1119, 847), (798, 1103, 857), (795, 1086, 865), (794, 1065, 870), (797, 1045, 872), (800, 1030, 875), (803, 1015, 882)]
_LAMP = [(906, 1001, 879), (930, 1005, 865), (955, 1009, 852), (984, 1015, 838), (1006, 1022, 815), (1014, 1027, 806), (1020, 1034, 800), (1024, 1044, 797), (1028, 1053, 797)]


def smooth(points, waves=9):
    """A closed line read off a photo, without the reader's trembling: its distance from its own middle in a few waves."""
    p = np.array([*points, points[0]], float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    even = np.linspace(0, s[-1], 240, endpoint=False)
    p = np.stack([np.interp(even, s, p[:, k]) for k in range(3)], 1)
    mid = (p.min(0) + p.max(0)) / 2
    a, r = np.arctan2(p[:, 1] - mid[1], p[:, 0] - mid[0]), np.hypot(p[:, 0] - mid[0], p[:, 1] - mid[1])
    of = lambda t: np.stack([np.ones_like(t), *(g(k * t) for k in range(1, waves + 1) for g in (np.cos, np.sin))], 1)
    soft = np.diag([0, *(0.004 * k**2 for k in range(1, waves + 1) for _ in range(2))])
    w = np.linalg.solve(of(a).T @ of(a) + soft, of(a).T @ r)
    t = np.linspace(-np.pi, np.pi, 120, endpoint=False)
    s = of(t) @ w
    plane = np.linalg.lstsq(np.c_[p[:, :2], np.ones(len(p))], p[:, 2], rcond=None)[0]
    x, y = mid[0] + s * np.cos(t), mid[1] + s * np.sin(t)
    return np.stack([x, y, plane[0] * x + plane[1] * y + plane[2]], 1)


GLASS = smooth(HEAD['rear']['glass'])
OPENING = smooth(HEAD['rear']['opening'])

# A fold in the cover, a hand's width long: it leaves the inner rear corner, and fades out over the lamp.
_FOLD = [(806, 1022), (818, 1025), (841, 1029), (860, 1030), (884, 1034), (907, 1038), (930, 1041), (942, 1043)]


def folded(a, f):
    """How far the cover steps in below its fold."""
    a, f = np.broadcast_arrays(np.asarray(a, float), np.asarray(f, float))
    under = np.clip((np.interp(a, _g, _h) - f) / 0.05 + 0.5, 0, 1)
    along = np.clip((_g[-1] + 0.12 - a) / 0.3, 0, 1) * np.clip((a - _g[0]) / 0.1, 0, 1)
    return 1.6 * under * under * (3 - 2 * under) * along


def place(a, f, out=0.0, fold=True):
    d = way(a, f)
    return MIDDLE + d * (reach(d) + out - (folded(a, f) if fold else 0))[..., None]


edge, opening = around(np.vstack([front(_LOWER), _REAR]), 0.018), around(OPENING, 0.03)
_a, _f = angles(_LAMP)
LAMP = (float(_a[0]), float(_a[-1]))  # from its inner tip to its outer end
_fine = np.linspace(*LAMP, 400)
_even = np.polynomial.Polynomial.fit(_a, _f, 3)(_fine)
low = lambda x: np.interp(x, _fine, _even)
_g, _h = angles(np.vstack([[(797, 1036, 874)], front(_FOLD)]))
