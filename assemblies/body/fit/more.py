# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy"]
# ///
"""
Where more photos were taken from, by the finished lines: for looking at the model beside them, and for reading things off with `pixels` in shape.py.

    uv run assemblies/body/fit/more.py      # cameras-more.json, from more.json. Seconds
"""
import json
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

from cameras import project

HERE = Path(__file__).parent
read = lambda name: json.loads((HERE / name).read_text())
LINES = {k: np.array(v) for k, v in read('laid.json').items()}
POINTS = read('cameras.json')['points']
TOLD = read('curves.json')
ACROSS = ('windshield-upper', 'hood-front', 'rear-glass-low', 'tailgate-bottom', 'valance', 'strip-low', 'ledge', 'grille-lower', 'grille-upper', 'mask-edge')


def near(q, seen):
    a, d = q[:-1], np.diff(q, axis=0)
    out = []
    for p in np.asarray(seen, float):
        s = np.clip(((p - a) * d).sum(1) / np.maximum((d * d).sum(1), 1e-9), 0, 1)
        gap = p - a - s[:, None] * d
        out.append(gap[np.hypot(*gap.T).argmin()])
    return np.array(out)


def main():
    out = {}
    for name, one in read('more.json').items():
        if name == 'about':
            continue
        flip = np.array([one['side'], 1, 1])
        lines = {}
        read_off = dict(one['lines'])
        for k, curve in TOLD['curves'].items():
            for crop, seen in curve['views'].items():
                if TOLD['crops'][crop]['photo'] == name and k in LINES:
                    read_off[k] = seen
        for k in read_off:
            line = LINES[k]
            if k in ACROSS:
                line = line[::-1] if abs(line[0, 0]) > abs(line[-1, 0]) else line
                line = np.vstack([(line * [-1, 1, 1])[::-1], line[1:]])
            lines[k] = line * flip
        size = one['size']

        def each(c):
            yield from ((k, project(c, size, np.array(POINTS[k])[None] * flip) - p) for k, p in one['points'].items())
            yield from ((k, near(project(c, size, lines[k]), p)) for k, p in read_off.items())

        misses = lambda c: np.r_[np.vstack([m for _, m in each(c)]).ravel() * 1600 / size[0] / 3, c[7] / 0.03, c[5] / 0.1]
        done = least_squares(misses, one['start'], loss='soft_l1', x_scale=[1, 1, 1, 0.1, 0.1, 0.1, 0.3, 0.02], max_nfev=600)
        far = np.linalg.norm(done.x[:3] - [0.8, 0.7, np.sign(done.x[2])])
        mm = {k: round(float(np.hypot(*m.T).mean() / size[0] / done.x[6] * far * 1000), 1) for k, m in each(done.x)}
        print(f'{name}: from {np.round(done.x[:3], 2)} m, lens {done.x[6]:.2f}. Off by about, in mm: {mm}')
        out[name] = {'size': size, 'camera': [round(float(x), 6) for x in done.x], 'file': one['file'], 'side': one['side']}
    (HERE / 'cameras-more.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
