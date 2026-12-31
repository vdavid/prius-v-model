# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy"]
# ///
"""
The roof spoiler's edges in space, from photos of the car (cameras fitted already) and of three loose ones by number (their cameras are found here):

    uv run assemblies/body/fit/spoiler.py          # writes spoiler.json, prints how far each photo misses

`spoiler-seen.json` has what was read off, in each photo's own pixels, by line. A line needs no point that's the same in two photos. A name with `'` is
the same line on the other side of the car. Photos of the loose part and of the open tailgate hold the shape, the car's own hold place and size.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from cameras import project  # noqa: E402

FIXED = json.load(open(HERE / 'cameras.json'))['photos'] | json.load(open(HERE / 'cameras-more.json'))
SEEN = json.load(open(HERE / 'spoiler-seen.json'))['photos']

# First guesses, [left, up, front] in mm: the left half from the middle out. `free` says what may move: x stays where a line only runs across.
GUESS = {
    'front': [[0, 1522, -1830], [120, 1520, -1830], [240, 1516, -1829], [330, 1510, -1827], [390, 1507, -1822], [430, 1506, -1812], [455, 1505, -1800], [470, 1505, -1785], [480, 1505, -1770]],
    'crease': [[498, 1498, -1820], [485, 1491, -1880], [470, 1489, -1950], [460, 1486, -2000]],
    'lip': [[0, 1472, -2080], [80, 1472, -2079], [160, 1472, -2076], [260, 1471, -2064], [362, 1471, -2042]],
    'blade': [[402, 1484, -2040], [440, 1482, -2028], [475, 1474, -2005], [505, 1460, -1975], [530, 1440, -1935], [550, 1420, -1895]],
    'edge': [[0, 1464, -2080], [80, 1464, -2079], [160, 1463, -2076], [240, 1462, -2066], [310, 1461, -2053], [380, 1459, -2040], [440, 1456, -2020], [480, 1448, -1992], [515, 1434, -1950], [545, 1412, -1897]],
    'under': [[0, 1425, -2015], [100, 1425, -2013], [200, 1424, -2008], [300, 1423, -1998], [400, 1420, -1975], [470, 1417, -1945], [530, 1413, -1905]],
}
POINTS = {'lamp-top': [121, 1464, -2071], 'lamp-low': [127, 1445, -2051], 'stud-out': [440, 1450, -1840], 'stud-in': [215, 1455, -1900], 'clip': [320, 1470, -1860], 'tip': [560, 1430, -1880]}
ALONE = {'grommet': [150, 1455, -1900], 'pin': [0, 1470, -1860]}
ACROSS = {'front', 'under', 'edge', 'lip'}
START = {'above': (0.75, 0), 'below': (-0.75, 0)}


def cam(v, size, p):
    """A free camera: turn, place in m, lens, distortion."""
    q = Rotation.from_rotvec(v[:3]).apply(p / 1000) + v[3:6]
    a = q[:, :2] / np.maximum(q[:, 2:], 0.05)
    a = a * (1 + v[7] * (a**2).sum(1, keepdims=True))
    return a * v[6] * max(size) + np.array(size) / 2


def lines(v):
    """Vector to named places."""
    out, k = {}, 0
    for name, g in GUESS.items():
        g = np.array(g, float)
        out[name] = g + v[k : k + g.size].reshape(g.shape) * 10
        k += g.size
    for name, g in (POINTS | ALONE).items():
        out[name] = np.array([g], float) + v[k : k + 3] * 10
        k += 3
    out |= {'peak': out['blade'][:1], 'step': out['lip'][-1:], 'corner': out['crease'][:1]}
    return out, k


def dense(p, n=4):
    """A smooth line through its places: Catmull and Rom's."""
    q = np.vstack([p[1] * [-1, 1, 1] if abs(p[0, 0]) < 1 else 2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    run = [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3) for a, b, c, d in zip(q, q[1:], q[2:], q[3:])]
    return np.vstack([*run, p[-1:]])


def roof_end(p):
    """How high the roof ends: the skin of body/fit has its crown from two photos of this car (`roof_rear.py`)."""
    return 1526 + 0.135 * (p[:, 2] + 1800) - 26 * (p[:, 0] / 495) ** 2


def off(line, seen):
    """From each place seen to the nearest one of a line in the picture, as x and y."""
    a, b = line[:-1], line[1:]
    d = b - a
    t = np.clip(((seen[:, None] - a) * d).sum(-1) / np.maximum((d * d).sum(-1), 1e-9), 0, 1)
    near = a + t[..., None] * d - seen[:, None]
    return near[np.arange(len(seen)), np.argmin((near**2).sum(-1), 1)]


def main():
    size0 = lines(np.zeros(500))[1]
    loose = [k for k in SEEN if k not in FIXED]

    def look_from(kind, tip=0):
        # y is down in the picture. Above and behind, or below; `turn` for a part that lies with its front toward the camera.
        eye, up, right = {
            'behind': ([0, 0.25, -1.6], None, 1), 'behind-left': ([1.2, 0.2, -1.6], None, 1), 'above': ([0, 1.2, -1.2], None, 1), 'front-above': ([0, 0.9, 1.4], None, 1),
            'below': ([0, -1.1, 0.6], [0, 0, -1], 1), 'below-front': ([0, -1.1, -0.5], [0, 0, 1], 1)}[kind]
        # Seen flat, a part this thin looks the same tipped either way, so several heights are tried.
        way, high = np.hypot(eye[0], eye[2]), np.arctan2(eye[1], np.hypot(eye[0], eye[2])) + np.radians(tip)
        long = np.hypot(way, eye[1])
        eye = np.array([eye[0] / way * long * np.cos(high), long * np.sin(high), eye[2] / way * long * np.cos(high)]) + [0, 1.46, -1.95]
        ahead = np.array([0, 1.46, -1.95]) - eye
        ahead /= np.linalg.norm(ahead)
        up = np.array(up or [0, 1, 0], float)
        r = np.cross(ahead, up)
        r /= np.linalg.norm(r)
        R = np.array([r, np.cross(ahead, r), ahead])
        return np.r_[Rotation.from_matrix(R).as_rotvec(), -R @ eye, 1.0, 0]

    def residuals(v, plain=False, only=None):
        L, k = lines(v)
        cams = v[k:].reshape(-1, 8)
        res, said = [], {}
        for name, one in SEEN.items():
            if only and name != only:
                continue
            if name in FIXED:
                f = FIXED[name]
                see = lambda p, f=f: project(f['camera'], f['size'], p)
                wide = f['size'][0]
            else:
                c = cams[loose.index(name)]
                see = lambda p, c=c, s=one['size']: cam(c, s, p)
                wide = max(one['size'])
            # One pixel read wrong in a small photo is as much as three in a big one, and a fitted camera is good to 2 of 1,600.
            sure = one.get('sure', 1.0 if wide < 1000 else wide / 1600 * 1.6)
            for what, seen in one['lines'].items():
                line, flip = (what[:-1], -1) if what.endswith("'") else (what, 1)
                p = L[line] * [flip * one.get('near', 1), 1, 1]
                if len(p) > 1:
                    # A line across the car goes on past its middle.
                    p = dense(L[line]) * [flip * one.get('near', 1), 1, 1]
                    p = np.vstack([p[:0:-1] * [-1, 1, 1], p]) if line in ACROSS else p
                d = off(see(p), np.array(seen, float)) if len(p) > 1 else see(p) - np.array(seen, float)
                said.setdefault(name, []).append((what, d / wide * 1600))
                res.append((d / sure).ravel())
            # In a photo from the side, how far to the rear a line gets.
            for what, x in one.get('reach', {}).items():
                d = see(dense(L[what]) * [one.get('near', 1), 1, 1])[:, 0].min() - x
                said[name].append((what + '-reach', np.array([[d, 0]]) / wide * 1600))
                res.append(np.array([d / sure]))
        if plain:
            return said
        r = np.concatenate(res)
        r = np.sign(r) * np.sqrt(2 * (np.sqrt(1 + r**2 / 9) - 1)) * 3
        soft = [v[:k] * 10 / 40, (L['crease'][0] - GUESS['crease'][0]) / 3, (L['front'][:, 1] - roof_end(L['front'])) / 8]
        for name in GUESS:
            p, g = L[name], np.array(GUESS[name])
            if name in ACROSS:
                soft.append((p[:, 0] - g[:, 0]) / np.r_[0.2, np.full(len(p) - 1, 2 if name != 'front' else 6)])
            q = np.vstack([p[1] * [-1, 1, 1], p]) if name in ACROSS else p
            t = np.linalg.norm(np.diff(q, axis=0), axis=1)
            way = np.diff(q, axis=0) / (t[:, None] + 1e-6)
            if name not in ACROSS:
                soft.append((t - t.mean()) / 12)
            soft.append((np.diff(way, axis=0) / 0.12).ravel())
        cams = cams[:, 6:] - [1.0, 0]
        return np.concatenate([r, *soft, (cams / [0.25, 0.03]).ravel()])

    v = np.r_[np.zeros(size0), *[look_from(SEEN[k]['from']) for k in loose]]
    # From the last result, if there's one: the search is slow, and may need a few runs. Then the cameras first, and all after that.
    n = size0
    old = json.loads((HERE / 'spoiler.json').read_text()) if (HERE / 'spoiler.json').exists() and '--fresh' not in sys.argv else {'lines': {}, 'cameras': {}}
    flat = lambda source: np.concatenate([np.array(source.get(name, g), float).ravel() for name, g in (GUESS | POINTS | ALONE).items()])
    v[:n] = (flat({k: p for k, p in old['lines'].items()}) - flat({})) / 10
    for i, name in enumerate(loose):
        at = slice(n + 8 * i, n + 8 * i + 8)

        def one(c, at=at, name=name):
            w = v.copy()
            w[at] = c
            return residuals(w, only=name)

        starts = [*(look_from(SEEN[name]['from'], tip) for tip in (-40, -20, 0, 20, 40)), *([old['cameras'][name]] if name in old['cameras'] else [])]
        v[at] = min((least_squares(one, c, x_scale='jac', max_nfev=60) for c in starts), key=lambda s: s.cost).x
        print(name, end=' ')  # noqa
        print(round(residuals(v, only=name) @ residuals(v, only=name) / 2))
    s = least_squares(residuals, v, x_scale='jac', max_nfev=45)
    said = residuals(s.x, True)
    for name, all_ in said.items():
        print(f'{name:26}', ' '.join(f'{what} {np.sqrt((d**2).sum(1)).mean():.1f}({d[:, 0].mean():+.0f},{d[:, 1].mean():+.0f})' for what, d in all_))
    J = s.jac
    cov = np.linalg.pinv(J.T @ J)
    err = np.sqrt(np.diag(cov))[:n] * 10
    L = {name: p for name, p in lines(s.x)[0].items() if name not in ('peak', 'step', 'corner')}
    k, out = 0, {}
    print(f'cost {s.cost:.0f}')
    for name, p in L.items():
        e = err[k : k + p.size].reshape(p.shape)
        k += p.size
        out[name] = np.round(p, 1).tolist()
        print(name, ' '.join(f'({a:.0f} {b:.0f} {c:.0f} ±{f:.0f},{g:.0f},{h:.0f})' for (a, b, c), (f, g, h) in zip(p, e)))
    cams = {name: np.round(c, 5).tolist() for name, c in zip(loose, s.x[n:].reshape(-1, 8))}
    lines_ = ',\n'.join(f'"{k}": {json.dumps(p)}' for k, p in out.items())
    looks = ',\n'.join(f'"{k}": {json.dumps(c)}' for k, c in cams.items())
    (HERE / 'spoiler.json').write_text('{\n"lines": {\n' + lines_ + '\n},\n"cameras": {\n' + looks + '\n}\n}\n')


if __name__ == '__main__':
    main()
