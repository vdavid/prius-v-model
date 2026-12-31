# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "jax"]
# ///
"""
The mirror's outside from eight photos: four of loose mirrors of this number, four of David's car, whose cameras the body's lines gave.

    uv run assemblies/door-mirrors/fit/fit.py      # head.json: skin, lines on it, and cameras. Half a minute

The head is a skin around one middle: a distance for every direction, a smooth sum of 260 soft bumps on top of a scan's (body/fit/pieces.npz),
which has the head of the American mirror. Unknown at the same time: the loose photos' cameras, and up to some mm of place in each photo of the
car, since its camera is only good to about 10 mm. An outline read off a photo has to touch the skin (its farthest point across the outline).
"""
import json
import math
from pathlib import Path

import jax
import jax.numpy as jnp
import numpy as np
from scipy.spatial import ConvexHull

jax.config.update('jax_enable_x64', True)
HERE = Path(__file__).parent
BODY = HERE / '../../body/fit'
READ = json.loads((HERE / 'read.json').read_text())['views']
CAR = json.loads((BODY / 'cameras-more.json').read_text())
MIDDLE = np.array([925, 1076, 842.0])
# The rim around the glass is flat, and stands where the lines of sight from behind and the cover's rear edge leave it: ± 10 mm along the car.
RIM = [(885, 1138, 798), (855, 1112, 799), (846, 1056, 800), (842, 1024, 800), (878, 1014, 798), (925, 1013, 796), (967, 1013, 794), (1000, 1023, 792), (1008, 1050, 792), (1012, 1070, 792), (1009, 1090, 792), (1000, 1102, 792), (983, 1112, 793), (957, 1123, 795), (925, 1135, 797)]
# ADAC has the car at 2,050 and 2,055 mm across both mirrors.
TIP = 1026.0
# The lamp's edges, where a first round's three photos put them within 3 mm: no outline says how deep the head's lower front is.
LAMP = [(911, 1004, 879), (940, 1006, 866), (965, 1009, 851), (990, 1013, 835), (1010, 1019, 820), (1021, 1028, 813), (1027, 1042, 806), (926, 1023, 883), (938, 1035, 873), (967, 1039, 855), (992, 1043, 840), (1013, 1048, 819)]
KNOTS, POINTS, WIDTH = 260, 4000, 0.32


def fib(n):
    i = np.arange(n) + 0.5
    y = 1 - 2 * i / n
    a = np.pi * (1 + 5**0.5) * i
    return np.stack([np.sqrt(1 - y**2) * np.cos(a), y, np.sqrt(1 - y**2) * np.sin(a)], 1)


def rotation(v):
    yaw, pitch, roll = v
    ahead = jnp.array([jnp.sin(yaw) * jnp.cos(pitch), jnp.sin(pitch), jnp.cos(yaw) * jnp.cos(pitch)])
    right = jnp.cross(ahead, jnp.array([0, 1.0, 0]))
    right = right / jnp.linalg.norm(right)
    down = jnp.cross(ahead, right)
    c, s = jnp.cos(roll), jnp.sin(roll)
    return jnp.stack([c * right + s * down, -s * right + c * down, ahead])


def project(cam, size, p):
    """`cam`: place in mm, yaw, pitch, roll, lens in picture widths, bend."""
    q = (p - cam[:3]) @ rotation(cam[3:6]).T
    u = q[..., :2] / q[..., 2:3]
    u = u * (1 + cam[7] * (u**2).sum(-1, keepdims=True))
    return u * cam[6] * size[0] + jnp.array(size) / 2


def scan(d):
    """How far the scan's head reaches in each direction."""
    with np.load(BODY / 'pieces.npz') as all_:
        p = np.vstack([all_['mirror_p'], all_['mirror-rim_p']])
    low, high = p.min(0), p.max(0)
    p = p + np.array([1076 - high[0], 1072.5 - (low[1] + high[1]) / 2, 934 - high[2]])
    hull = ConvexHull(p)
    n, off = hull.equations[:, :3], hull.equations[:, 3]
    reach = -(n @ MIDDLE + off)
    along = d @ n.T
    return np.where(along > 1e-6, reach / np.maximum(along, 1e-6), 1e9).min(1)


DIRS, KNOT = fib(POINTS), fib(KNOTS)
B = np.exp((DIRS @ KNOT.T - 1) / WIDTH**2)
# The scan's hull has flat faces, which black paint would show. So the start is a smooth skin through it, and all that follows stays smooth.
FINE, FINE_WIDTH = fib(520), 0.24
fine = lambda d: jnp.exp((d @ FINE.T - 1) / FINE_WIDTH**2)
_s = scan(DIRS)
_g = np.asarray(fine(DIRS))
MEAN = float(_s.mean())
SMOOTH = np.linalg.solve(_g.T @ _g + 0.02 * np.eye(len(FINE)), _g.T @ (_s - MEAN))
R0 = MEAN + _g @ SMOOTH
NAMES = list(READ)
LOOSE = [k for k in NAMES if 'camera' not in READ[k]]
MARKS = sorted({m for v in READ.values() for m in v['points'] if not m.startswith(('foot', 'glass'))})
# Where the foot stands on the door, from two photos of the car sent onto the body's skin (shape.py's `pixels`): they agree within 5 mm.
# And the glass's corners, which three photos see from behind: a first guess, good to 5 mm for the foot and to 10 for the glass.
FOOT = {'foot-low': [813, 913, 909], 'foot-front': [779, 960, 890], 'glass-top': [868, 1135, 800], 'glass-in': [845, 1031, 797], 'glass-out': [1001, 1089, 797], 'glass-low': [980, 1023, 795]}
SURE = np.array([4.0, 4, 10, 10, 10, 10])[:, None]
ALL = MARKS + list(FOOT)
LIFT = {'light-tip': 2.0, 'light-in': 1.0, 'light-corner': 1.0}
WEIGHT = lambda m: 0.35 if m in ('light-corner', 'rim-low', 'cover-in') or m.startswith('glass') else 0.7


def looking(at, frm):
    d = np.array(at, float) - frm
    return [*frm, np.arctan2(d[0], d[2]), np.arcsin(d[1] / np.linalg.norm(d)), 0.0]


start_cams = np.array([looking(MIDDLE, READ[k]['from']) for k in LOOSE])
START_AT = {'tongue': [900, 1010, 900], 'light-in': [925, 1005, 915], 'light-corner': [945, 1032, 925], 'light-tip': [1070, 1035, 860], 'cover-in': [860, 1025, 850], 'rim-low': [1040, 1006, 790]}
marks0 = np.array([(np.array(START_AT[m]) - MIDDLE) / np.linalg.norm(np.array(START_AT[m]) - MIDDLE) for m in MARKS])
UNIT = np.array([100, 100, 100, 0.1, 0.1, 0.1])
n1, n2, n3 = KNOTS, len(LOOSE) * 6, (len(NAMES) - len(LOOSE)) * 3


def parts(v):
    a, b, c = n1, n1 + n2, n1 + n2 + n3
    return v[:a], v[a:b].reshape(-1, 6) * UNIT + start_cams, v[b:c].reshape(-1, 3) * jnp.array([5.0, 5, 20]), v[c:c + 3 * len(MARKS)].reshape(-1, 3)


def cameras(v):
    _, loose, slid, _ = parts(v)
    out, k, j = {}, 0, 0
    for name in NAMES:
        one = READ[name]
        if name in LOOSE:
            out[name] = (jnp.concatenate([loose[k], jnp.array([one['lens'], 0.0])]), one['size'], 1)
            k += 1
        else:
            c = CAR[one['camera']]
            cam = jnp.array([x * 1000 if i < 3 else x for i, x in enumerate(c['camera'])])
            out[name] = (cam.at[:3].add(-slid[j] @ rotation(cam[3:6])), c['size'], c['side'])
            j += 1
    return out


def reach(v, dirs):
    d = dirs / jnp.linalg.norm(dirs, axis=1, keepdims=True)
    return MEAN + fine(d) @ SMOOTH + jnp.exp((d @ KNOT.T - 1) / WIDTH**2) @ v[:n1], d


def bender(n=1400, near=14):
    """
    For `n` directions: how much the skin bends there, as a matrix on 1/distance. A plane bends by 0, and what bulges by more, so a dent is negative.
    Without this, the outlines leave the middle of the cover free, and it came out like a crumpled ball.
    """
    d = fib(n)
    far = d @ d.T
    m = np.zeros((n, n))
    for i in range(n):
        k = np.argsort(-far[i])[:near]
        x = np.cross(d[i], [0, 1, 0] if abs(d[i][1]) < 0.8 else [1, 0, 0])
        x /= np.linalg.norm(x)
        y = np.cross(d[i], x)
        s, t = d[k] @ x, d[k] @ y
        c = np.linalg.pinv(np.stack([np.ones(near), s, t, s * s / 2, s * t, t * t / 2], 1))
        m[i, k] = c[3] + c[5]
    pairs = np.array([(i, j) for i in range(n) for j in np.argsort(-far[i])[1:5] if i < j])
    return d, m, pairs


BENT, BEND, PAIRS = bender()
BB = np.exp((BENT @ KNOT.T - 1) / WIDTH**2)
BR = MEAN + np.asarray(fine(BENT)) @ SMOOTH


def bends(w):
    # In the tangent plane the gauge 1/r of a plane is linear up to second order in s and t, times the length of the direction, which is 1 here.
    u = 90 / (BR + BB @ w)
    return BEND @ u + u * 2


def edge(one):
    """The outline's points as lines that the head has to touch: which way is out, and how far."""
    ways, offs = [], []
    for part, down in (('outline', -1), ('under', 1)):
        if part not in one:
            continue
        s = np.array(one[part], float)
        t = np.gradient(s, axis=0)
        n = np.stack([t[:, 1], -t[:, 0]], 1) / np.linalg.norm(t, axis=1)[:, None]
        # Outward: away from the head's middle, which is about below the outline's own.
        mid = np.array([(s[:, 0].min() + s[:, 0].max()) / 2, s[:, 1].max()])
        n *= np.where((((s - mid) * n).sum(1) if down < 0 else n[:, 1]) < 0, -1, 1)[:, None]
        ways.append(n)
        offs.append((s * n).sum(1))
    return np.vstack(ways), np.concatenate(offs)


def residuals(v):
    w, _, slid, marks = parts(v)
    skin = MIDDLE + DIRS * (R0 + B @ w)[:, None]
    far, d = reach(v, marks0 + marks)
    spots = MIDDLE + d * (far + jnp.array([LIFT.get(m, 0) for m in MARKS]))[:, None]
    feet = v[-3 * len(FOOT):].reshape(-1, 3) * 5
    spots = jnp.concatenate([spots, jnp.array(list(FOOT.values()), float) + feet])
    out = [w * 0.05, (feet / SURE).ravel(), (slid / jnp.array([6.0, 6, 25])).ravel(), jnp.array([(skin[:, 0].max() - TIP) / 0.3]), marks.ravel() * 0.01]
    b = bends(w)
    out.append(jnp.minimum(b - 0.3, 0) * 2)
    out.append((b[PAIRS[:, 0]] - b[PAIRS[:, 1]]) * 0.35)
    rim = jnp.array(RIM, float) - MIDDLE
    out.append((reach(v, rim)[0] - jnp.linalg.norm(rim, axis=1)) / 3)
    lamp = jnp.array(LAMP, float) - MIDDLE
    out.append((reach(v, lamp)[0] - jnp.linalg.norm(lamp, axis=1)) / 3)
    for name, (cam, size, side) in cameras(v).items():
        one = READ[name]
        flip = jnp.array([side, 1, 1.0])
        mm = jnp.linalg.norm(MIDDLE * flip - cam[:3]) / (cam[6] * size[0])
        q = project(cam, size, skin * flip)
        n, off = edge(one)
        out.append(((q @ n.T).max(0) - off) * mm)
        for m, at in one['points'].items():
            out.append((project(cam, size, spots[ALL.index(m)] * flip) - jnp.array(at, float)) * mm * WEIGHT(m))
    return jnp.concatenate(out)


def solve():
    v = jnp.zeros(n1 + n2 + n3 + 3 * len(ALL))
    f, J = jax.jit(residuals), jax.jit(jax.jacfwd(residuals))
    damp, e = 1.0, f(v)
    now = float(e @ e)
    for step in range(120):
        j = J(v)
        a, g = np.asarray(j.T @ j), np.asarray(j.T @ e)
        gain = 0
        for _ in range(10):
            try_ = v - np.linalg.solve(a + damp * np.eye(len(a)) * 0.05, g)
            e2 = f(try_)
            if float(e2 @ e2) < now:
                gain = now - float(e2 @ e2)
                v, e, now, damp = try_, e2, float(e2 @ e2), damp * 0.4
                break
            damp *= 4
        if gain < 1e-4 * now:
            break
    print('rounds', step, 'sum', round(now, 1))
    return v


def ray(cam, size, side, px, v, lift=0.0):
    """Where the line of sight through a pixel meets the skin, `lift` mm above it. None when it passes."""
    o, d = ray_of(cam, size, side, px)
    s = np.linspace(-130, 130, 261) + (MIDDLE - o) @ d
    p = o + s[:, None] * d - MIDDLE
    far = np.asarray(reach(v, jnp.array(p))[0]) + lift - np.linalg.norm(p, axis=1)
    hit = np.flatnonzero(far > 0)
    if not len(hit) or hit[0] == 0:
        best = far.argmax()
        return (MIDDLE + p[best]) if far[best] > -2.5 else None
    i = hit[0]
    t = far[i - 1] / (far[i - 1] - far[i])
    return MIDDLE + p[i - 1] + (p[i] - p[i - 1]) * t


# How far the rim looks toward the car, in degrees: by eye.
LOOKS = 3
# Corners of the glass, in white-rear and car-rear.
GLASS = [('top', [728, 248], [516, 1012]), ('in-low', [948, 630], [561, 1097]), ('out', [350, 540], [411, 1068]), ('low', [480, 776], [440, 1122])]


def ray_of(cam, size, side, px):
    u = (np.asarray(px, float) - np.array(size) / 2) / (float(cam[6]) * size[0])
    k = 1.0
    for _ in range(5):
        k = 1 + float(cam[7]) * ((u / k) ** 2).sum()
    d = np.array([*(u / k), 1.0]) @ np.asarray(rotation(cam[3:6]))
    return np.asarray(cam[:3]) * [side, 1, 1], d / np.linalg.norm(d) * [side, 1, 1]


def meet(a, b):
    m = [np.eye(3) - np.outer(d, d) for _, d in (a, b)]
    p = np.linalg.solve(m[0] + m[1], m[0] @ a[0] + m[1] @ b[0])
    return p, 2 * np.linalg.norm(m[0] @ (p - a[0]))


def main():
    v = solve()
    cams = cameras(v)
    w, _, slid, _ = parts(v)
    skin = MIDDLE + DIRS * np.asarray(R0 + B @ w)[:, None]
    print('head from', skin.min(0).round(1), 'to', skin.max(0).round(1))
    print('foot on the door', (np.asarray(v[-3 * len(FOOT):]) * 5).round(1))
    print('car photos slid by', np.asarray(slid).round(1).tolist())
    e = np.asarray(residuals(v))[n1 + n3 + 1 + 3 * len(ALL) + len(BENT) + len(PAIRS) + len(RIM) + len(LAMP):]
    at = 0
    for name in NAMES:
        one = READ[name]
        n = len(one['outline']) + len(one.get('under', []))
        o = e[at:at + n]
        at += n
        p = {}
        for m in one['points']:
            p[m] = round(float(np.hypot(*e[at:at + 2])) / WEIGHT(m), 1)
            at += 2
        print(f'{name}: outline {np.sqrt((o**2).mean()):.2f} mm, worst {np.abs(o).max():.1f}; points {p}')
    curves = {}
    for name in NAMES:
        for c, line in READ[name]['curves'].items():
            if c not in ('opening', 'glass'):
                got = [ray(*cams[name], px, v, 1.5 if c.startswith('light') else 0) for px in line]
                curves.setdefault(c, {})[name] = [np.round(p, 1).tolist() for p in got if p is not None]
    for c, views in curves.items():
        print(c)
        for k, line in views.items():
            print('  ', k, [[round(x) for x in p] for p in line])
    for m, a, b in GLASS:
        p, gap = meet(ray_of(*cams['white-rear'], a), ray_of(*cams['car-rear'], b))
        print('glass', m, p.round(1), 'passing by', round(gap, 1))
    # The rim and the glass are flat, so one photo is enough once their plane is known: through the corners above.
    lines = {}
    p0 = np.mean([meet(ray_of(*cams['white-rear'], a), ray_of(*cams['car-rear'], b))[0] for _, a, b in GLASS], 0)
    n = np.array([math.sin(math.radians(LOOKS)), 0, math.cos(math.radians(LOOKS))])
    for k in ('opening', 'glass'):
        hits = []
        for px in READ['white-rear']['curves'][k]:
            o, d = ray_of(*cams['white-rear'], px)
            hits.append(o + d * (((p0 - [0, 0, 4 if k == 'opening' else 0]) - o) @ n) / (d @ n))
        lines[k] = np.round(hits, 1).tolist()
        print(k, np.min(hits, 0).round(), np.max(hits, 0).round(), [[round(x) for x in p] for p in hits])
    out = {'about': 'Written by fit.py. The skin: `mean` plus two layers of bumps, each `[width, heights]`, around the directions of fib(). Cameras in mm.', 'middle': MIDDLE.tolist(),
           'mean': round(MEAN, 3), 'bumps': [[FINE_WIDTH, np.round(SMOOTH, 4).tolist()], [WIDTH, np.round(np.asarray(w), 4).tolist()]],
           'cameras': {k: {'camera': np.round(np.asarray(c), 5).tolist(), 'size': list(s), 'side': f, 'file': READ[k]['file']} for k, (c, s, f) in cams.items()}, 'curves': curves, 'rear': lines}
    (HERE / 'head.json').write_text(json.dumps(out))


if __name__ == '__main__':
    main()
