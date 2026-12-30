# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy"]
# ///
"""
Where the hood ends at the windshield, and how it bulges. Photos from the car's front see its rear edge nearly edge on, so a pixel there is
2 cm along the car. Five photos (two more get their cameras here), the hood's outline against a wall in the crash lab's side photo, and the rubber
seal below it settle it together. Reads hood.json, writes hood-lines.json: `hood-rear`, `hood-fold`, and heights in the hood's field.

    uv run assemblies/body/fit/hood.py      # 2 minutes, after curves.py
"""
import json
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

import surface as sf
from cameras import project

HERE = Path(__file__).parent
told = json.loads((HERE / 'hood.json').read_text())
known = json.loads((HERE / 'cameras.json').read_text())
sides = {k: v.get('side', 1) for k, v in json.loads((HERE / 'points.json').read_text())['photos'].items()}


def whole(line):
    """A line that ends at the car's middle, with its other half."""
    line = line[::-1] if abs(line[0, 0]) > abs(line[-1, 0]) else line
    return np.vstack([(line * [-1, 1, 1])[::-1], line[1:]])


def even(line, n=41):
    t = np.linspace(0, 1, len(line))
    return np.stack([np.interp(np.linspace(0, 1, n), t, line[:, k]) for k in range(3)], 1)


def near(q, seen):
    """From each place that was read off to the drawn line, as (across, up)."""
    a, d = q[:-1], np.diff(q, axis=0)
    out = []
    for p in np.asarray(seen, float):
        s = np.clip(((p - a) * d).sum(1) / np.maximum((d * d).sum(1), 1e-9), 0, 1)
        gap = p - a - s[:, None] * d
        out.append(gap[np.hypot(*gap.T).argmin()])
    return np.array(out)


# {photo: (camera, size, side, how many pixels of 1,600 its camera is off)}
CAMS = {k: (v['camera'], v['size'], sides[k], 1.5) for k, v in known['photos'].items()}
for name, one in told['more'].items():
    flip = np.array([one['side'], 1, 1])
    lines = {k: (whole(sf.LINES[k]) if k in ('windshield-upper', 'hood-front') else sf.LINES[k]) * flip for k in one['lines']}

    def misses(c):
        r = [project(c, one['size'], np.array(known['points'][k])[None] * flip)[0] - p for k, p in one['points'].items()]
        r += [near(project(c, one['size'], lines[k]), p) for k, p in one['lines'].items()]
        return np.r_[np.vstack(r).ravel() * 1600 / one['size'][0] / 3, c[7] / 0.03, c[5] / 0.1]

    done = least_squares(misses, one['start'], loss='soft_l1', x_scale=[1, 1, 1, 0.1, 0.1, 0.1, 0.3, 0.02], max_nfev=400)
    CAMS[name] = done.x, one['size'], one['side'], 4.0
    print(f'{name}: {np.median(np.abs(misses(done.x)[:-2])) * 3:.1f} px of 1,600 in half, from {np.round(done.x[:3], 2)} m')


def show(photo, places):
    c, size, side, _ = CAMS[photo]
    return project(c, size, places * [side, 1, 1]) * 1600 / size[0]


pixels = lambda photo, seen: np.asarray(seen, float) * 1600 / CAMS[photo][1][0]


def corner():
    def misses(p):
        return np.concatenate([(show(k, p[None] * 1000 * [side * CAMS[k][2], 1, 1])[0] - pixels(k, (x, y))) / CAMS[k][3] for k, (x, y, side) in told['corner'].items()])

    done = least_squares(misses, [0.69, 1.05, 1.35], loss='soft_l1')
    print('corner', np.round(done.x * 1000), '+-', np.round(np.sqrt(np.diag(np.linalg.inv(done.jac.T @ done.jac))) * 1000))
    return done.x * 1000


END = corner()
XS = np.linspace(-690, 690, 139)


def rear():
    s = (XS / 500) ** 2
    curve = lambda q: np.stack([XS, q[0] * 1000 + (q[1] * s + q[2] * s * s) * 100, q[3] * 1000 + (q[4] * s + q[5] * s * s) * 100], 1)
    seal = np.array(told['seal']['at'], float)

    def misses(q):
        line = curve(q)
        r = []
        for i, (k, seen) in enumerate(told['rear'].items()):
            off = q[6 + 2 * i : 8 + 2 * i] * 10
            r += [((near(show(k, line), pixels(k, seen)) - off) / 1.2).ravel(), off / CAMS[k][3]]
        far = [(show(k, line)[:, 0].max() - x) / 2.5 for k, x in told['rear-end'].items()]
        rests = [(np.interp(x, XS, line[:, 2]) - z + 25) / 15 for x, _, z in seal]
        return np.concatenate([*r, far, rests, (line[-1] - END) / 5, [q[2], q[5]]])

    done = least_squares(misses, np.r_[1.047, 0, 0, 1.47, -0.3, 0, np.zeros(2 * len(told['rear']))], loss='soft_l1')
    err = np.sqrt(np.diag(np.linalg.pinv(done.jac.T @ done.jac)))
    line = curve(done.x)[69:]
    print('rear edge', np.round(line[::15]).tolist(), f'+- {err[0] * 1000:.0f} up, {err[3] * 1000:.0f} along')
    # Its corner is where the gap to the fender ends.
    fade = np.clip((line[:, :1] - 560) / 130, 0, 1) ** 2
    return line + fade * (END - line[-1])


REAR = rear()
FOLD = np.linspace(0, 580, 13)
FIELD = np.array([(x, z) for z in (1780, 1930, 2070) for x in (0, 230, 440)], float)
side_ = sf.LINES['hood-side'][sf.LINES['hood-side'][:, 2] > END[2]]


def built(q):
    out = np.maximum(q[0] * 100 + q[1] * 50 * (FOLD / 500) ** 2, 30)
    fold = np.stack([FOLD, np.full(13, 1024 + q[2] * 10), np.interp(FOLD, REAR[:, 0], REAR[:, 2]) + out], 1)
    skin = sf.Skin((0, 800), (1180, 2300), mirror=(0,))
    for line, sure in ((sf.LINES['hood-front'], 1.5), (side_, 1.5), (sf.LINES['lamp-upper'][:14], 1.5), (even(REAR), 2), (even(fold), 1)):
        skin.add(line[:, 0], line[:, 2], line[:, 1], sure)
    skin.crease(even(fold)[:, [0, 2]], 16, 0.05)
    skin.add(*FIELD.T, PLAIN + q[3:12] * 10, 1.0)
    return skin.solve(0.1), fold


def bulge():
    global PLAIN
    PLAIN = np.interp(FIELD[:, 1], [1450, 1800, 2070], [1050, 965, 860]) - (FIELD[:, 0] / 440) ** 2 * 30
    u, w = (a.ravel() for a in np.meshgrid(np.arange(-690, 691, 15), np.arange(1370, 2170, 8)))
    here = w > np.interp(np.abs(u), REAR[:, 0], REAR[:, 2])
    u, w = u[here].astype(float), w[here].astype(float)

    def misses(q, plain=False):
        skin, fold = built(q)
        places = np.stack([u, skin(np.abs(u), w), w], 1)
        r = []
        for k, seen in told['outline'].items():
            c, size, *_ = CAMS[k]
            q_, seen = project(c, size, places) * 1600 / size[0], pixels(k, seen)
            way = np.gradient(seen, axis=0)
            way /= np.linalg.norm(way, axis=1, keepdims=True)
            out = np.stack([way[:, 1], -way[:, 0]], 1)
            out *= -np.sign(out[:, 1:])
            far = np.array([((q_ - p)[np.abs((q_ - p) @ a) < 4] @ b).max(initial=-9) for p, a, b in zip(seen, way, out)])
            # The crash lab's car stands a bit lower in front than ours.
            r.append(far - (q[12] * 10 if k == 'nhtsa-right' else 0))
        line = even(whole(fold), 80)
        r += [near(show(k, line), pixels(k, seen)).ravel() / CAMS[k][3] for k, seen in told['fold'].items()]
        if plain:
            return r
        # No photo sees between the V's two folds: about as high as they are, and falling evenly to the front.
        high = PLAIN + q[3:12] * 10
        middle = np.diff(np.r_[1024, high[::3], 831]) / np.diff(np.r_[1641, FIELD[::3, 1], 2172])
        return np.concatenate([*r, [(q[12] - 0.5) / 0.1, q[1], q[2] / 0.5], (high[::3] - high[1::3] + 2) / 3, np.diff(middle, 2) / 0.05])

    done = least_squares(misses, np.r_[1.6, -1, 0, np.zeros(9), 0.5], loss='soft_l1', diff_step=0.02, max_nfev=12)
    for k, r in zip([*told['outline'], *(f'fold {k}' for k in told['fold'])], misses(done.x, True)):
        print(f'  {k}: {np.sqrt((r**2).mean()):.1f} px')
    skin, fold = built(done.x)
    print('fold', np.round(fold[::4]).tolist())
    return fold, np.stack([FIELD[:, 0], skin(*FIELD.T), FIELD[:, 1]], 1)


if __name__ == '__main__':
    fold, field = bulge()
    out = {'hood-rear': even(REAR[::-1]), 'hood-fold': even(fold[::-1]), 'hood-field': field}
    (HERE / 'hood-lines.json').write_text('{\n' + ',\n'.join(f'"{k}": {json.dumps(np.round(v, 1).tolist())}' for k, v in out.items()) + '\n}\n')
