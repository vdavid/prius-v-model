# /// script
# dependencies = ["numpy", "scipy"]
# ///
"""
Where Toyota UK's cabin photos were taken from, and where the dashboard's points are in the car: `uv run assemblies/dashboard/fit/cameras.py`.

The photos show a right-hand-drive car, so they're mirrored first (`lhd-*.jpg`, made with `magick uk-*-big.jpg -flop -resize 1800x1800`).
Their lenses are known: the files name a full-frame camera and its focal length. What sets the scale: the radio's 6.1 inch screen (155 mm
across its corners). What puts it into the car: the left mirror's glass (assemblies/body), the steering wheel's middle, and the horizon behind a car that stands level.
Places are [left, up, front] in the car's mm. Writes fit.json: cameras for blender/photos.mjs, and places with their errors.
"""
import json
import math
import os

import numpy as np
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
PHOTOS = {'lhd-1': ((1800, 1200), 1550), 'lhd-2': ((1800, 1200), 1500), 'lhd-4': ((1200, 1800), 2050)}
# name: first guess, then the pixel in each photo.
POINTS = json.load(open(os.path.join(HERE, 'points.json')))
names = [n for n in POINTS if n != 'about']
START = {'lhd-1': [0, 1280, -330, 0, -12, 0], 'lhd-2': [-330, 1350, -200, 25, -22, 0], 'lhd-4': [-30, 1270, -330, 0, -14, 0]}


def project(cam, size, f, p):
    """cam: eye, then yaw (to the left), pitch, and roll in degrees."""
    yaw, pitch, roll = np.radians(cam[3:6])
    ahead = np.array([math.sin(yaw) * math.cos(pitch), math.sin(pitch), math.cos(yaw) * math.cos(pitch)])
    right = np.array([-math.cos(yaw), 0, math.sin(yaw)])
    up = np.cross(ahead, right) * -1
    up = up if up[1] > 0 else -up
    d = np.asarray(p) - cam[:3]
    x, y = d @ right / (d @ ahead) * f, d @ up / (d @ ahead) * f
    c, s = math.cos(roll), math.sin(roll)
    return np.array([size[0] / 2 + c * x - s * y, size[1] / 2 - (s * x + c * y)])


def pack(v):
    cams = {n: v[k * 6:k * 6 + 6] for k, n in enumerate(PHOTOS)}
    k = 6 * len(PHOTOS)
    return cams, {n: v[k + 3 * i:k + 3 * i + 3] for i, n in enumerate(names)}


def residuals(v, detail=False):
    cams, at = pack(v)
    out, notes = [], []
    for n in names:
        for photo, px in POINTS[n]['px'].items():
            size, f = PHOTOS[photo]
            miss = project(cams[photo], size, f, at[n]) - px
            out += list(miss / 3)
            notes.append((float(np.hypot(*miss)), n, photo))
        for g, a, w in zip(POINTS[n]['at'], at[n], POINTS[n].get('within', [300, 300, 300])):
            out.append((a - g) / w)
    # The screen: 155 mm corner to corner, and square. Its shape is left open, since it looks closer to 2:1 than to the 5:3 of its pixels.
    s = [at['screen-' + k] for k in ('tl', 'tr', 'br', 'bl')]
    for a, b in ((0, 2), (1, 3)):
        out.append(np.linalg.norm(s[a] - s[b]) - 155)
    out += [(np.linalg.norm(s[0] - s[1]) - np.linalg.norm(s[3] - s[2])) / 1, (np.linalg.norm(s[0] - s[3]) - np.linalg.norm(s[1] - s[2])) / 1]
    # What's the same on both sides of the car.
    for a, b, by in (('vent-l-in-top', 'vent-r-in-top', 6), ('vent-l-in-low', 'vent-r-in-low', 6), ('vent-l-out-top', 'vent-r-out-top', 6), ('hood-l', 'hood-r', 8)):
        out += list((at[a] * [-1, 1, 1] - at[b]) / by)
    # The lid is in the middle of the car, as the tunnel is.
    out.append((at['lid-l'][0] + at['lid-r'][0]) / 20)
    # What's level from left to right.
    for a, b in (('screen-tl', 'screen-tr'), ('open-tl', 'open-tr'), ('open-bl', 'open-br'), ('knob-l', 'knob-r'), ('chrome-l', 'chrome-r'), ('lid-l', 'lid-r')):
        out += [(at[a][1] - at[b][1]) / 3, (at[a][2] - at[b][2]) / 5]
    # The horizon.
    for photo, x, y in (('lhd-1', 1600, 143), ('lhd-1', 900, 150), ('lhd-4', 600, 424)):
        size, f = PHOTOS[photo]
        cam = cams[photo]
        yaw = math.radians(cam[3]) - math.atan((x - size[0] / 2) / f)
        far = cam[:3] + np.array([math.sin(yaw), 0, math.cos(yaw)]) * 1e7
        out.append((project(cam, size, f, far)[1] - y) / 12)
    return (np.array(out), notes) if detail else np.array(out)


v0 = np.concatenate([np.array(START[p], float) for p in PHOTOS] + [np.array(POINTS[n]['at'], float) for n in names])
fit = least_squares(residuals, v0, loss='soft_l1', x_scale=np.concatenate([[50, 50, 50, 5, 5, 5]] * len(PHOTOS) + [np.full(3, 30.)] * len(names)))
cams, at = pack(fit.x)
error = np.sqrt(np.diag(np.linalg.pinv(fit.jac.T @ fit.jac))) * 1.65
_, notes = residuals(fit.x, True)
print('misses, px: middle', round(float(np.median([m for m, *_ in notes])), 1), ' worst', [(round(m), n, p) for m, n, p in sorted(notes, reverse=True)[:8]])
for p in PHOTOS:
    print(p, np.round(cams[p], 1))
k = 6 * len(PHOTOS)
out = {}
for i, n in enumerate(names):
    out[n] = {'at': [round(float(a)) for a in at[n]], 'error': [round(float(e)) for e in error[k + 3 * i:k + 3 * i + 3]]}
    print(f'{n:16}', out[n]['at'], out[n]['error'])
json.dump({'cameras': {p: {'camera': [round(float(c), 3) for c in cams[p]], 'size': PHOTOS[p][0], 'lens': PHOTOS[p][1]} for p in PHOTOS}, 'places': out}, open(os.path.join(HERE, 'fit.json'), 'w'), indent='\t')
