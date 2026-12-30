# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy"]
# ///
"""
Measures the outside where no photo can: how far out it is at a few heights and a few places along the car, and where its two long
folds run. Read off the borrowed car after form.py pulled it to ours, by hand's spacing (every 100 mm up, a dozen places along), as one would with a
caliper on a scan. Writes sections.json, which surface.py lays our own skins through.

    uv run assemblies/body/fit/sections.py
"""
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates

import surface as sf

FORM = np.load(Path(__file__).resolve().parents[3] / 'private/models/body-form/skins.npz')


def height(name, u, v):
    u0, u1, n, v0, v1, m = FORM[f'{name}_at']
    return map_coordinates(FORM[f'{name}_c'].astype(float), [(np.asarray(u, float) - u0) / (u1 - u0) * n + 1, (np.asarray(v, float) - v0) / (v1 - v0) * m + 1], order=3, prefilter=False, mode='nearest')


def fold(low, high, hollow=False):
    """The sharpest bend between two heights, at places along the side."""
    out = []
    for z in range(-1450 if low > 600 else -900, 1000, 175):
        u = sf.onto([[850, 600, z]])[0][0]
        base = np.interp(z, [-1450, 1000], [60, 0]) if low > 600 else 0
        v = np.arange(low, high, 2.0) + base
        h = height('ring', np.full(len(v), u), v)
        bend = np.gradient(np.gradient(h, 2.0), 2.0)
        k = np.argmin(np.convolve(bend if not hollow else -bend, np.ones(9) / 9, 'same')[6:-6]) + 6
        out.append([round(float(u)), round(float(v[k])), round(float(h[k]), 1)])
    return out


side = []
for z in (1290, 1080, 850, 550, 250, -50, -350, -650, -950, -1250, -1500, -1700, -1880):
    u = sf.onto([[850, 600, z]])[0][0]
    for v in range(240, 1500, 90):
        arch = min(np.hypot(z - 1390, v - 326), np.hypot(z + 1390, v - 326))
        top = np.interp(z, [-1880, -1500, -600, 300, 900, 1290], [1250, 1420, 1490, 1440, 1230, 1060])
        if arch > 400 and v < top and (z > -1650 or v > 760):
            side.append([round(float(u)), v, round(float(height('ring', [u], [v])[0]), 1)])
# The roof's edge: the seam, and halfway down to the windows.
laid = json.loads((Path(__file__).resolve().parents[3] / 'private/models/body-form/laid.json').read_text())
seam, window = (np.stack(sf.onto(laid[k])[:2], 1) for k in ('seam', 'dlo-upper'))
window = window[np.argsort(window[:, 0])]
edge = []
for u, v in seam[::3]:
    low = np.interp(u, window[:, 0], window[:, 1])
    for part in (0.0, 0.35, 0.7, 1.0, 1.12):
        edge.append([round(float(u)), round(float(low + (v - low) * part)), round(float(height('ring', [u], [low + (v - low) * part])[0]), 1)])
beside = [[u, v + d, round(float(height('ring', [u], [v + d])[0]), 1)] for name, low, high in (('shoulder', 900, 1000), ('foot', 330, 450)) for u, v, _ in fold(low, high) for d in (-70, -30, 30, 70)]
out = {'ring': side + edge + beside, 'shoulder': fold(900, 1000), 'foot': fold(330, 450)}
for name, us, vs in (('hood', (0, 200, 400, 560), range(1340, 2100, 120)), ('glass', (0, 220, 440, 600), range(560, 1300, 120)), ('roof', (0, 200, 380), range(-1780, 440, 200)), ('gate', (0, 200, 380, 520), range(690, 1420, 80))):
    out[name] = [[u, v, round(float(height(name, [u], [v])[0]), 1)] for u in us for v in vs]
(Path(__file__).parent / 'sections.json').write_text('{\n' + ',\n'.join(f'"{k}": {json.dumps(v)}' for k, v in out.items()) + '\n}\n')
print({k: len(v) for k, v in out.items()}, out['shoulder'], out['foot'])
