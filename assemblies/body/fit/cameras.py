# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy"]
# ///
"""
Finds where each photo of the car was taken from, and where the points seen in them are, all at once:

    uv run assemblies/body/fit/cameras.py

Reads points.json (what was read off the photos), writes cameras.json and prints the misses. Everything is in millimeters in
the car's axes: [left, up, front]. A point at the car's right side is the left one's mirror picture, so both sides help.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).parent


def rotation(v):
    """From yaw, pitch, roll in radians: rows are the picture's right, down, and ahead."""
    yaw, pitch, roll = v
    ahead = np.array([np.sin(yaw) * np.cos(pitch), np.sin(pitch), np.cos(yaw) * np.cos(pitch)])
    right = np.cross(ahead, [0, 1, 0])
    right /= np.linalg.norm(right)
    down = np.cross(ahead, right)
    c, s = np.cos(roll), np.sin(roll)
    return np.array([c * right + s * down, -s * right + c * down, ahead])


def project(camera, size, points):
    """Camera: [x, y, z in m, yaw, pitch, roll, focal length in picture widths, bend]. Returns pixels."""
    d = np.asarray(points, float) - np.asarray(camera[:3]) * 1000
    p = d @ rotation(camera[3:6]).T
    u = p[:, :2] / p[:, 2:3]
    u = u * (1 + camera[7] * (u**2).sum(1, keepdims=True))
    return u * camera[6] * size[0] + np.array(size) / 2


def every():
    """All photos with their cameras and sides (-1: the car's right), also the ones that more.py placed."""
    here = Path(__file__).parent
    read = lambda name: json.loads((here / name).read_text())
    told = read('points.json')['photos']
    photos = {k: v | {'side': told[k].get('side', 1)} for k, v in read('cameras.json')['photos'].items()}
    return photos | (read('cameras-more.json') if (here / 'cameras-more.json').exists() else {})


def look(eye, at):
    d = np.array(at, float) - np.array(eye, float)
    return [np.arctan2(d[0], d[2]), np.arctan2(d[1], np.hypot(d[0], d[2]))]


def main():
    told = json.loads((HERE / 'points.json').read_text())
    points, photos = told['points'], told['photos']
    names = list(points)
    at = {name: k for k, name in enumerate(names)}
    middle = np.array([points[n][0] == 0 for n in names])
    cams, seen = [], []
    for k, (photo, one) in enumerate(photos.items()):
        x0, y0, scale = one.get('crop', [0, 0, 1])
        cams.append([*(np.array(one['eye']) / 1000), *look(one['eye'], one['at']), 0, one['lens'], 0])
        for name, (px, py, *more) in one['points'].items():
            side = -1 if name.endswith("'") else 1
            side *= one.get('side', 1)
            seen.append((k, at[name.rstrip("'")], side, x0 + px * scale, y0 + py * scale, one.get('sure', 1) * (more[0] if more else 1)))
    seen = np.array(seen)
    cams = np.array(cams, float)
    start = np.array([points[n][:3] for n in names], float)
    pulls = np.array([points[n][3:6] if len(points[n]) > 3 else [300, 300, 300] for n in names], float)
    sizes = [one['size'] for one in photos.values()]
    lens_pull = np.array([one.get('lens_pull', 0.15) for one in photos.values()])
    n = len(cams) * 8

    def unpack(v):
        c, p = v[:n].reshape(-1, 8), v[n:].reshape(-1, 3) * 1000
        p[middle, 0] = 0
        return c, p

    def misses(v, plain=False):
        c, p = unpack(v)
        out = []
        for k in range(len(c)):
            rows = seen[seen[:, 0] == k]
            q = p[rows[:, 1].astype(int)] * np.stack([rows[:, 2], np.ones(len(rows)), np.ones(len(rows))], 1)
            miss = (project(c[k], sizes[k], q) - rows[:, 3:5]) * 1600 / sizes[k][0]
            out.append((miss if plain else miss * rows[:, 5:6] / 3).ravel())
        if plain:
            return np.concatenate(out).reshape(-1, 2)
        out.append(((p - start) / pulls).ravel())
        out.append(np.log(c[:, 6] / cams[:, 6]) / lens_pull)
        out.append(c[:, 7] / 0.03)
        out.append(c[:, 5] / 0.05)
        return np.concatenate(out)

    v = np.concatenate([cams.ravel(), start.ravel() / 1000])
    # Each miss depends on one camera and one point only, which makes this a hundred times faster.
    from scipy.sparse import lil_matrix
    web = lil_matrix((len(seen) * 2 + len(start) * 3 + len(cams) * 3, len(v)), dtype=int)
    row = 0
    for k in range(len(cams)):
        for one in seen[seen[:, 0] == k]:
            web[row:row + 2, k * 8:k * 8 + 8] = 1
            web[row:row + 2, n + int(one[1]) * 3:n + int(one[1]) * 3 + 3] = 1
            row += 2
    for j in range(len(start) * 3):
        web[row + j, n + j] = 1
    row += len(start) * 3
    for part in (6, 7, 5):
        for k in range(len(cams)):
            web[row, k * 8 + part] = 1
            row += 1
    for loss in ('linear', 'soft_l1'):
        done = least_squares(misses, v, loss=loss, x_scale='jac', max_nfev=300, jac_sparsity=web, tr_solver='lsmr')
        v = done.x
    c, p = unpack(v)
    miss = np.hypot(*misses(v, True).T)
    order = np.argsort(np.concatenate([np.flatnonzero(seen[:, 0] == k) for k in range(len(c))]))
    miss = miss[order]
    cov = np.linalg.pinv((done.jac.T @ done.jac).toarray())
    err = np.sqrt(np.diag(cov))[n:].reshape(-1, 3) * 1000
    for k, photo in enumerate(photos):
        rows = seen[:, 0] == k
        print(f'{photo:14} {np.sqrt((miss[rows]**2).mean()):5.1f} px of 1,600, {rows.sum()} points, from {np.round(c[k][:3], 2)} m, lens {c[k][6]:.2f}, bend {c[k][7]:.3f}')
    print('The worst:')
    for i in np.argsort(-miss)[:18]:
        print(f'  {miss[i]:5.1f} px  {list(photos)[int(seen[i, 0])]}: {names[int(seen[i, 1])]}{"" if seen[i, 2] > 0 else " (right)"}')
    if '-v' in sys.argv:
        for name, where, e in zip(names, p, err):
            print(f'{name:22} {np.round(where).astype(int)} +- {np.round(e).astype(int)}')
    out = {photo: {'size': sizes[k], 'camera': [round(float(x), 6) for x in c[k]]} for k, photo in enumerate(photos)}
    (HERE / 'cameras.json').write_text(json.dumps({'photos': out, 'points': {m: [round(float(x), 1) for x in w] for m, w in zip(names, p)}}, indent=1) + '\n')


if __name__ == '__main__':
    main()
