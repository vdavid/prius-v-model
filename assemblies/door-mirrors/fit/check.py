# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "jax"]
# ///
"""
How far our mirror's lines are from where each photo has them, in mm across the line of sight.

    uv run assemblies/door-mirrors/fit/check.py

`shape`: through the camera that fit.py found, so only the shape counts. `place`: through the car's own camera, as the body's lines gave it, so it
also counts where the mirror stands. That camera is only good to about 10 mm itself.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import fit as F  # noqa: E402
import mirror_head as H  # noqa: E402

a = np.linspace(*H.LAMP, 300)
LINES = {'light-top': H.lens(a, 1.0), 'light-low': H.lens(a, 0.0)}
LINES['light-low'] = np.vstack([LINES['light-low'], H.lens(np.full(20, a[-1]), np.linspace(0, 1, 20))])
b = np.linspace(-np.pi, H.LAMP[0], 300)
LINES['cover-low'] = H.place(b, H.edge(b))
SKIN = H.place(*np.meshgrid(np.linspace(-np.pi, np.pi, 361), np.linspace(-1.55, 1.55, 181)), fold=False).reshape(-1, 3)


def gaps(q, seen):
    """From each point read off a photo to the drawn line."""
    p, d = q[:-1], np.diff(q, axis=0)
    out = []
    for s in np.asarray(seen, float):
        t = np.clip(((s - p) * d).sum(1) / np.maximum((d * d).sum(1), 1e-9), 0, 1)
        out.append(np.linalg.norm(p + d * t[:, None] - s, axis=1).min())
    return np.array(out)


for name, one in F.READ.items():
    known = H.HEAD['cameras'][name]
    ways = {'shape': np.array(known['camera'])}
    if 'camera' in one:
        c = F.CAR[one['camera']]['camera']
        ways['place'] = np.array([*(1000 * np.array(c[:3])), *c[3:]])
    for kind, cam in ways.items():
        flip = np.array([known['side'], 1, 1])
        mm = np.linalg.norm(H.MIDDLE * flip - cam[:3]) / (cam[6] * known['size'][0])
        see = lambda p: np.asarray(F.project(cam, known['size'], p * flip))
        n, off = F.edge(one)
        found = {'outline': np.abs((see(SKIN) @ n.T).max(0) - off) * mm}
        found |= {k: gaps(see(LINES[k]), v) * mm for k, v in one['curves'].items() if k in LINES}
        print(f'{name:16} {kind}: ' + ', '.join(f'{k} {v.mean():.1f} (worst {v.max():.1f})' for k, v in found.items()))
