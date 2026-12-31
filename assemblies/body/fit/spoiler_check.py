"""
How far the drawn spoiler is from what photos of the car show, in mm at its distance, by line and photo. Of the four cars none is moved to fit it:

    /opt/homebrew/bin/blender -b --factory-startup -P assemblies/body/fit/spoiler_check.py
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '../../../blender')]
import body_spoiler as SP  # noqa: E402
from shape import CAMERAS  # noqa: E402


def project(c, size, p):
    yaw, pitch, roll = c[3:6]
    ahead = np.array([np.sin(yaw) * np.cos(pitch), np.sin(pitch), np.cos(yaw) * np.cos(pitch)])
    right = np.cross(ahead, [0, 1, 0])
    right /= np.linalg.norm(right)
    down = np.cross(ahead, right)
    q = (p - np.array(c[:3]) * 1000) @ np.array([np.cos(roll) * right + np.sin(roll) * down, -np.sin(roll) * right + np.cos(roll) * down, ahead]).T
    u = q[:, :2] / q[:, 2:]
    return u * (1 + c[7] * (u**2).sum(1, keepdims=True)) * c[6] * size[0] + np.array(size) / 2, np.linalg.norm(q, axis=1)


shape = SP.Shape()
t = np.linspace(0, 11, 400)
lines = {'lip': shape.rear(t[t <= 5]), 'edge': shape.low(t), 'under': shape.edge(t), 'blade': shape.rear(t[t >= 6]), 'front': shape.front(t[t <= 7.9]), 'crease': shape.top(np.full(60, 8.0), np.linspace(0, 1, 60)),
         'peak': shape.rear(np.array([6.0])), 'step': shape.rear(np.array([5.0]))}
lamp = SP.station(shape, SP.LAMP[0])
lines |= {'lamp-top': shape.below(np.array([lamp]), SP.LAMP[1:2]), 'lamp-low': shape.below(np.array([lamp]), SP.LAMP[2:])}
every = []
with open(os.path.join(HERE, 'spoiler-seen.json'), encoding='utf8') as file:
    seen = json.load(file)['photos']
for name, one in seen.items():
    if name not in CAMERAS:
        continue
    said = []
    for what, points in one['lines'].items():
        hand = one.get('near', 1) * (-1 if what.endswith("'") else 1)
        p = lines[what.rstrip("'")] * [hand, 1, 1]
        if what.rstrip("'") in ('lip', 'edge', 'under', 'front'):
            p = np.vstack([p[:0:-1] * [-1, 1, 1], p])
        q, far = project(CAMERAS[name]['camera'], CAMERAS[name]['size'], p)
        points = np.array(points, float)
        if len(q) > 1:
            d = q[1:] - q[:-1]
            s = np.clip(((points[:, None] - q[:-1]) * d).sum(-1) / np.maximum((d * d).sum(-1), 1e-9), 0, 1)
            gap = q[:-1] + s[..., None] * d - points[:, None]
            k = np.argmin((gap**2).sum(-1), 1)
            gap = gap[np.arange(len(points)), k]
        else:
            k, gap = np.zeros(len(points), int), q - points
        mm = gap * (far[k] / CAMERAS[name]['camera'][6] / CAMERAS[name]['size'][0])[:, None]
        every.append(np.linalg.norm(mm, axis=1))
        said.append(f'{what} {every[-1].mean():.0f}({mm[:, 0].mean():+.0f},{mm[:, 1].mean():+.0f})')
    print(f'{name:20}', ' '.join(said))
every = np.concatenate(every)
print(f'{len(every)} places in the photos of cars: {np.median(every):.1f} mm off in half of them, under {np.percentile(every, 90):.0f} in nine of ten')
