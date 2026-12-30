# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "pillow"]
# ///
"""
Finds the car's lines in space: where its gaps, edges, and creases run.

    uv run assemblies/body/fit/curves.py            # lines.json, and how well each fits
    uv run assemblies/body/fit/curves.py --draw     # also over the photos, in private/compare/body/

curves.json has each line as it was read off two or more photos, in the pixels of a cut-out (`crops`). No point has to be the
same in two photos: only the line is. A line is a cubic spline whose distance from what was read is the smallest, seen from
the cameras in cameras.json. `ends` are points of points.json, `middle` ends at the car's middle, level. `sure` has places [left, up, front] from elsewhere:
at this height (or at the line's end) it's this far out or back. `over`: it was read off beyond the car's middle, too. `places` go before the points of cameras.json.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import BSpline
from scipy.optimize import least_squares

from cameras import every, project, rotation

HERE = Path(__file__).parent


def basis(n, t):
    knots = np.concatenate([[0] * 3, np.linspace(0, 1, n - 2), [1] * 3])
    return BSpline(knots, np.eye(n), 3)(np.clip(t, 0, 1))


def main():
    told = json.loads((HERE / 'curves.json').read_text())
    cams = json.loads((HERE / 'cameras.json').read_text())
    where, photos = {k: np.array(v) for k, v in (cams['points'] | told.get('places', {})).items()}, every()
    side = {k: v['side'] for k, v in photos.items()}
    lines = {}
    for name, one in told['curves'].items():
        ends, middle, n = one['ends'], one.get('middle'), max(one['knots'], 4)
        views = []
        for crop, seen in one['views'].items():
            c = told['crops'][crop]
            photo = photos[c['photo']]
            views.append((photo['camera'], photo['size'], side[c['photo']], np.array(seen) * c['scale'] + c['at'], c['photo']))
        # First guess: a point as far along the line in one photo as in the other is taken for the same. The rays are straight, so it's linear.
        rows, right = [], []
        for camera, size, flip, seen, _ in views:
            step = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(seen, axis=0).T))])
            b = basis(n, step / step[-1])
            turn, eye = rotation(camera[3:6]), np.array(camera[:3]) * 1000
            for (u, v), w in zip((seen - np.array(size) / 2) / camera[6] / size[0], b):
                for a, value in ((0, u), (1, v)):
                    way = turn[a] - value * turn[2]
                    rows.append(np.outer(w, way * [flip, 1, 1]).ravel())
                    right.append(way @ eye)
        smooth = np.diff(np.eye(n), 2, axis=0)
        rows += list(np.kron(smooth, np.eye(3)) * 0.05)
        right += [0] * (len(smooth) * 3)
        for i, end in ((0, ends[0]), (n - 1, ends[1])):
            if end:
                for a in range(3):
                    pick = np.zeros((n, 3))
                    pick[i, a] = 1
                    rows.append(pick.ravel())
                    right.append(where[end][a])
        if middle:
            for i, a in ((n - 1, 0),):
                pick = np.zeros((n, 3))
                pick[i, a] = 1
                rows.append(pick.ravel())
                right.append(0)
        hint = None
        if 'guess' in one:
            # Where the photos can't tell, mostly how far along the car: a weak pull toward a place that neighbors allow.
            step = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(one['guess'], axis=0), axis=1))])
            at = np.linspace(0, 1, 9)
            hint = basis(n, at), np.stack([np.interp(at, step / step[-1], np.array(one['guess'])[:, a]) for a in range(3)], 1)
            rows, right = list(np.kron(hint[0], np.eye(3))) + list(np.kron(smooth, np.eye(3)) * 0.05), list(hint[1].ravel()) + [0] * (len(smooth) * 3)
        start = np.linalg.lstsq(np.array(rows), np.array(right), rcond=None)[0]
        fine = np.linspace(0, 1, 120)
        dense = basis(n, fine)

        def curve(v):
            p = v.reshape(n, 3) * 100
            if middle:
                p = p.copy()
                p[-1, 0] = 0
                p[-2, 1:] = p[-1, 1:]
            return p

        def misses(v, split=False):
            p = curve(v)
            out = []
            for camera, size, flip, seen, _ in views:
                line = dense @ p
                if one.get('over'):
                    # A photo from close behind sees beyond the car's middle.
                    line = np.vstack([line, (line * [-1, 1, 1])[-2::-1]])
                q = project(camera, size, line * [flip, 1, 1])
                a, d = q[:-1], np.diff(q, axis=0)
                rel = seen[:, None] - a[None]
                s = np.clip((rel * d).sum(2) / np.maximum((d * d).sum(1), 1e-9), 0, 1)
                gap = rel - s[..., None] * d
                far = np.hypot(gap[..., 0], gap[..., 1])
                k = far.argmin(1)
                near = gap[np.arange(len(seen)), k] * 1600 / size[0]
                out.append(np.hypot(*near.T) if split else near.ravel())
            if split:
                return out
            bend = np.diff(p, 3, axis=0) / 60 if n > 4 else np.diff(p, 2, axis=0) / 200
            out.append(bend.ravel())
            if hint:
                out.append((hint[0] @ p - hint[1]).ravel() / one.get('firm', 60))
            for i, end in ((0, ends[0]), (n - 1, ends[1])):
                if end:
                    out.append((p[i] - where[end]) / 2)
            if 'sure' in one:
                line = dense @ p
                for want in one['sure']:
                    at = np.argmin(np.abs(line[:, 1] - want[1])) if want[1] is not None else -1
                    out.append(np.array([(line[at, a] - want[a]) / 3 for a in (0, 2) if want[a] is not None]))
            out.append(np.array([0.0]) + (p[:, 0].clip(max=0)).sum() / 5)
            out.append((np.abs(p[:, 0]) - 890).clip(min=0) / 3)
            return np.concatenate([np.ravel(o) for o in out])

        done = least_squares(misses, start / 100, loss='soft_l1', f_scale=3, max_nfev=80)
        p = curve(done.x)
        split = misses(done.x, True)
        lines[name] = [[round(float(x), 1) for x in q] for q in basis(n, np.linspace(0, 1, 41)) @ p]
        first, last = lines[name][0], lines[name][-1]
        print(f'{name:18} ' + ' '.join(f'{v[4][:3] + v[4][-5:]}:{np.sqrt((m**2).mean()):.1f}' for v, m in zip(views, split)) + f'   {np.round(first).astype(int)} .. {np.round(lines[name][20]).astype(int)} .. {np.round(last).astype(int)}')
    (HERE / 'lines.json').write_text('{\n' + ',\n'.join(f'"{k}": {json.dumps(v)}' for k, v in lines.items()) + '\n}\n')
    if '--draw' in sys.argv:
        from PIL import Image, ImageDraw
        root = HERE / '../../..'
        out = root / 'private/compare/body'
        out.mkdir(parents=True, exist_ok=True)
        files = {k: v['file'] for k, v in json.loads((HERE / 'points.json').read_text())['photos'].items()}
        for photo, one in cams['photos'].items():
            picture = Image.open(root / 'private/photos/body' / files[photo]).convert('RGB')
            pen = ImageDraw.Draw(picture)
            for line in lines.values():
                for flip in (1, -1):
                    q = project(one['camera'], one['size'], np.array(line) * [flip, 1, 1])
                    pen.line([tuple(x) for x in q], fill=(255, 0, 90) if flip == side[photo] else (0, 200, 255), width=max(1, one['size'][0] // 1400))
            around = project(one['camera'], one['size'], [[x, y, z] for x in (900, -900) for y in (0, 1600) for z in (2350, -2350)])
            box = [*np.maximum(around.min(0), 0), *np.minimum(around.max(0), one['size'])]
            picture.crop([int(b) for b in box]).resize((1800, int(1800 * (box[3] - box[1]) / (box[2] - box[0])))).save(out / f'lines-{photo}.webp', quality=85)


if __name__ == '__main__':
    main()
