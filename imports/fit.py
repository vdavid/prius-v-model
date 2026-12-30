"""
Finds where a file's shape sits against another one, such as a clean scan of a part within a rough scan of a whole engine bay:

    blender -b --factory-startup -P imports/fit.py -- <part.stl> <target.obj|stl> <pose.json> <box> [--scale] [--up=x,y,z] [--start=matrix.json]

<pose.json> has the target's own `matrix` into our frame (or is `-`), and <box> cuts the target, in our frame: x0,x1,y0,y1,z0,z1 in mm.
It tries many starts, moves the part until its surface lies on the target's points, and leaves out the farthest third, since a target
has things in it that aren't the part. It prints the matrix (part to our frame), the misses, and with `--scale` the best scale of the
part against the target: far from 1 means that one of the two is off. `--up` is the direction in the part's file that points up in our frame:
give it when you can see it, since a flat side fits nearly as well upside down. When it still settles wrong, match a few bolts by hand and give that matrix as
`--start`: from there it only refines.
"""
import itertools
import json
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:]
part_file, target_file, pose_file, box = args[:4]
rng = np.random.default_rng(1)


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if path.lower().endswith('.obj'):
        bpy.ops.wm.obj_import(filepath=path, forward_axis='Y', up_axis='Z')
    else:
        bpy.ops.wm.stl_import(filepath=path)
    points, faces = [], []
    for one in bpy.data.objects:
        base = len(points)
        points += [tuple(v.co) for v in one.data.vertices]
        faces += [[base + i for i in p.vertices] for p in one.data.polygons]
    return np.array(points), faces


part, faces = load(part_file)
tree = BVHTree.FromPolygons([Vector(p) for p in part], faces)
target, _ = load(target_file)
if pose_file != '-':
    with open(pose_file, encoding='utf8') as file:
        pose = np.array(json.load(file)['matrix'])
    target = target @ pose[:3, :3].T + pose[:3, 3]
low, high = np.array([float(v) for v in box.split(',')]).reshape(3, 2).T
target = target[((target > low) & (target < high)).all(1)]
print(f'{len(part)} points in the part, {len(target)} of the target in the box')
few = target[rng.choice(len(target), min(len(target), 1200), replace=False)]
many = target[rng.choice(len(target), min(len(target), 12000), replace=False)]


def kabsch(a, b):
    ca, cb = a.mean(0), b.mean(0)
    u, s, vt = np.linalg.svd((a - ca).T @ (b - cb))
    d = np.diag([1, 1, np.sign(np.linalg.det(vt.T @ u.T))])
    r = vt.T @ d @ u.T
    scale = (s * np.diag(d)).sum() / ((a - ca) ** 2).sum()
    return r, cb - r @ ca, scale


def refine(r, t, cloud, rounds, keep):
    for _ in range(rounds):
        local = (cloud - t) @ r  # target points in the part's frame
        near = [tree.find_nearest(Vector(p)) for p in local]
        far = np.array([hit[3] for hit in near])
        on = np.array([hit[0] for hit in near])
        good = far <= np.quantile(far, keep)
        r, t, scale = kabsch(on[good], cloud[good])
    return r, t, far, good, scale


def flats(points, triangles):
    """Three axes at right angles along the biggest flat faces: how a machined part stands in its file."""
    corners = points[np.array([f[:3] for f in triangles])]
    normal = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    size = np.linalg.norm(normal, axis=1)
    normal, size = normal[size > 0] / size[size > 0, None], size[size > 0]
    axes = []
    for _ in range(2):
        free = np.ones(len(size), bool) if not axes else np.abs(normal @ axes[0]) < 0.1
        tries = normal[free][rng.choice(free.sum(), 400, p=size[free] / size[free].sum())]
        first = max(tries, key=lambda n: size[np.abs(normal @ n) > 0.998].sum())
        near = np.abs(normal @ first) > 0.99
        mean = (normal[near] * np.sign(normal[near] @ first)[:, None] * size[near, None]).sum(0)
        if axes:
            mean -= axes[0] * (mean @ axes[0])
        axes.append(mean / np.linalg.norm(mean))
    return np.stack([axes[1], np.cross(axes[0], axes[1]), axes[0]], 1)


middle = (part.min(0) + part.max(0)) / 2
axes = flats(part, faces)
print('The part stands in its file along', np.round(axes.T, 3).tolist())
_, goal = np.linalg.eigh(np.cov((target - target.mean(0)).T))
starts = []
for order in itertools.permutations(range(3)):
    for signs in itertools.product((1, -1), repeat=3):
        turn = np.zeros((3, 3))
        for k in range(3):
            turn[order[k], k] = signs[k]
        for stand in (goal, np.eye(3)):
            r = stand @ turn @ axes.T
            if np.linalg.det(r) > 0:
                starts.append(r)
for one in args:
    if one.startswith('--up='):
        up = np.array([float(v) for v in one[5:].split(',')])
        up /= np.linalg.norm(up)
        # Eight ways to look around, for those that stand right.
        to = np.array([0.0, 1.0, 0.0])
        cross = np.cross(up, to)
        c, k = up @ to, np.array([[0, -cross[2], cross[1]], [cross[2], 0, -cross[0]], [-cross[1], cross[0], 0]])
        stand = np.eye(3) + k + k @ k / (1 + c)
        side = stand @ axes[:, 0]
        first = np.arctan2(side[2], side[0])
        starts = []
        for n in range(8):
            a = first + n * np.pi / 4
            starts.append(np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]) @ stand)
best = None
for one in args:
    if one.startswith('--start='):
        with open(one[8:], encoding='utf8') as file:
            given = np.array(json.load(file))
        best, starts = (0, given[:3, :3], given[:3, 3]), []
for r in starts:
    # A target often shows one side only, so put that side of the part on it, for each of the three ways to look.
    turned = part @ r.T
    for way in np.vstack([np.eye(3), -np.eye(3), np.zeros((1, 3))]):
        t = (target.min(0) + target.max(0)) / 2 - (turned.min(0) + turned.max(0)) / 2 - way * (np.ptp(turned, 0) - np.ptp(target, 0)) / 2
        a, b, far, good, _ = refine(r, t, few[:500], 25, 0.6)
        score = np.sqrt((far[good] ** 2).mean())
        if best is None or score < best[0]:
            best = score, a, b
            print(f'{score:.2f} mm', flush=True)
_, r, t = best
r, t, far, good, scale = refine(r, t, many, 60, 0.67)
print(f'On two thirds of the points it misses by {np.sqrt((far[good] ** 2).mean()):.2f} mm (rms), half of all are within {np.median(far):.2f}, 90% within {np.quantile(far, 0.9):.1f}')
if '--scale' in args:
    print(f'Best scale of the part against the target: {scale:.4f}')
matrix = np.eye(4)
matrix[:3, :3], matrix[:3, 3] = r, t
print(json.dumps([[round(float(v), 5) for v in row] for row in matrix]))
