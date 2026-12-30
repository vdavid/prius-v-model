# /// script
# dependencies = ["numpy", "scipy"]
# ///
"""
Where something in the cabin photos is, by the fitted cameras (fit.json):

    uv run assemblies/dashboard/fit/place.py 'name 1:1240,452 2:1453,338 4:912,758'     # two or more photos: where they meet, and by how much they miss
    uv run assemblies/dashboard/fit/place.py 'name 1:1240,452 z=640'                     # one photo and a plane (x=, y=, or z=)
    uv run assemblies/dashboard/fit/place.py 'name 4:250,730 stack'                      # one photo and the center stack's profile (or `face`, the dashboard's)
    uv run assemblies/dashboard/fit/place.py --at 120,900,600                            # the other way around: its pixel in each photo
"""
import json
import math
import os
import sys

import numpy as np

FIT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fit.json')))['cameras']


def ray(photo, px):
    c = FIT[photo]
    yaw, pitch, roll = np.radians(c['camera'][3:6])
    ahead = np.array([math.sin(yaw) * math.cos(pitch), math.sin(pitch), math.cos(yaw) * math.cos(pitch)])
    right = np.array([-math.cos(yaw), 0, math.sin(yaw)])
    up = np.cross(right, ahead)
    up = up if up[1] > 0 else -up
    a, b = px[0] - c['size'][0] / 2, c['size'][1] / 2 - px[1]
    x, y = math.cos(roll) * a + math.sin(roll) * b, -math.sin(roll) * a + math.cos(roll) * b
    d = ahead * c['lens'] + right * x + up * y
    return np.array(c['camera'][:3]), d / np.linalg.norm(d)


def pixel(photo, p):
    c = FIT[photo]
    yaw, pitch, roll = np.radians(c['camera'][3:6])
    ahead = np.array([math.sin(yaw) * math.cos(pitch), math.sin(pitch), math.cos(yaw) * math.cos(pitch)])
    right = np.array([-math.cos(yaw), 0, math.sin(yaw)])
    up = np.cross(right, ahead)
    up = up if up[1] > 0 else -up
    d = np.array(p, float) - c['camera'][:3]
    x, y = d @ right / (d @ ahead) * c['lens'], d @ up / (d @ ahead) * c['lens']
    return [round(c['size'][0] / 2 + math.cos(roll) * x - math.sin(roll) * y), round(c['size'][1] / 2 - math.sin(roll) * x - math.cos(roll) * y)]


# (height, front) down the center stack, and down the dashboard's face beside it, off points seen in two or three photos.
PROFILES = {'stack': [(1200, 850), (1082, 745), (1016, 667), (905, 575), (832, 512), (700, 420)], 'face': [(1090, 1230), (1078, 900), (1055, 715), (1015, 650), (947, 612), (894, 588), (862, 590), (820, 640), (740, 668), (660, 705), (560, 760)]}


def onto(o, d, line):
    """Where a ray first meets a profile that runs across the car."""
    hits = []
    for (y0, z0), (y1, z1) in zip(line, line[1:]):
        m = np.array([[d[1], y0 - y1], [d[2], z0 - z1]])
        t, s = np.linalg.solve(m, [y0 - o[1], z0 - o[2]])
        if -0.001 <= s <= 1.001 and t > 0:
            hits.append(t)
    return o + d * min(hits) if hits else np.full(3, np.nan)


def meet(rays):
    a, b = np.zeros((3, 3)), np.zeros(3)
    for o, d in rays:
        m = np.eye(3) - np.outer(d, d)
        a, b = a + m, b + m @ o
    p = np.linalg.solve(a, b)
    return p, max(np.linalg.norm((np.eye(3) - np.outer(d, d)) @ (p - o)) for o, d in rays)


if __name__ == '__main__':
    args = sys.argv[1:]
    if args[0] == '--at':
        for one in args[1:]:
            p = [float(v) for v in one.split(',')]
            print(one, {n: pixel(n, p) for n in FIT})
        sys.exit()
    for one in args:
        name, *rest = one.split()
        rays, plane = [], None
        line = next((PROFILES[r] for r in rest if r in PROFILES), None)
        if line:
            for r in rest:
                if ':' in r:
                    photo, px = r.split(':')
                    print(f'{name:18}', photo, np.round(onto(*ray('lhd-' + photo, [float(v) for v in px.split(',')]), line)).tolist())
            continue
        for r in rest:
            if '=' in r:
                plane = ('xyz'.index(r[0]), float(r[2:]))
            else:
                photo, px = r.split(':')
                rays.append(ray('lhd-' + photo, [float(v) for v in px.split(',')]))
        if plane:
            for o, d in rays:
                print(f'{name:18}', np.round(o + d * (plane[1] - o[plane[0]]) / d[plane[0]]).astype(int).tolist())
        else:
            p, miss = meet(rays)
            print(f'{name:18}', np.round(p).astype(int).tolist(), f'miss {miss:.0f}')
