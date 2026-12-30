#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["trimesh==4.12.2", "numpy", "scipy", "scikit-image", "fast-simplification", "networkx"]
# ///
"""
Turns Pixal3D's raw result into a closed shape in the part's own mm: `hybrid/solid.py inverter`. It reads private/imports/ai-pixal3d/raw/<name>.glb and
views/<name>/, and writes solid/<name>.stl there. The raw mesh is a skin whose faces point any way, with layers inside and holes where no photo looked.
So this goes by the cameras: what one of them sees in front of the skin is outside, and all else is solid.
"""
import json
import os
import sys

import fast_simplification
import numpy as np
import trimesh
from scipy.ndimage import binary_closing, binary_opening, gaussian_filter, grey_closing, label
from skimage.measure import marching_cubes

home = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../private/imports/ai-pixal3d')
steps = 560
for name in sys.argv[1:]:
    mesh = trimesh.load(f'{home}/raw/{name}.glb', force='mesh', process=False)
    # Its file has x turned around, up along y, and the main camera at -z.
    p = np.asarray(mesh.vertices) @ np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], float)
    f = mesh.faces
    p = np.concatenate([p, p[f].mean(1), *((p[f[:, a]] + p[f[:, b]]) / 2 for a, b in ((0, 1), (1, 2), (2, 0)))])
    lo, hi = p.min(0) - 0.02, p.max(0) + 0.02
    h = (hi - lo).max() / steps
    size = np.ceil((hi - lo) / h).astype(int) + 1
    outside = np.zeros(int(np.prod(size)), bool)
    wide = 1400
    for frame in json.load(open(f'{home}/views/{name}/transforms.json'))['frames']:
        m = np.array(frame['transform_matrix'])
        g = wide / 2 / np.tan(frame['camera_angle_x'] / 2)

        def seen(q):
            q = (q - m[:3, 3]) @ m[:3, :3]
            far = -q[:, 2]
            x, y = (np.clip(np.round(wide / 2 + sign * g * q[:, k] / far), 0, wide - 1).astype(np.int32) for k, sign in ((0, 1), (1, -1)))
            return x, y, far

        x, y, far = seen(p)
        depth = np.full(wide * wide, np.inf, np.float32)
        np.minimum.at(depth, y * wide + x, far)
        # A skin of dots has gaps between them.
        depth = grey_closing(np.where(np.isinf(depth), 99, depth).reshape(wide, wide), 5).ravel()
        for start in range(0, len(outside), 4_000_000):
            ids = np.arange(start, min(start + 4_000_000, len(outside)))
            x, y, far = seen(lo + h * np.stack(np.unravel_index(ids, size), 1))
            outside[ids] |= far < depth[y * wide + x] - 0.7 * h
    solid = binary_opening(binary_closing(~outside.reshape(size), iterations=2), iterations=1)
    of, n = label(solid)
    many = np.bincount(of.ravel())[1:]
    solid = np.isin(of, 1 + np.where(many > 0.01 * many.max())[0])
    v, f, _, _ = marching_cubes(gaussian_filter(solid.astype(np.float32), 1.3), 0.5)
    m = np.array(json.load(open(f'{home}/views/{name}/to-part.json'))['world_to_part_mm'])
    v = (v * h + lo) @ m[:3, :3].T + m[:3, 3]
    out = trimesh.Trimesh(v, f)
    if len(f) > 400000:
        out = trimesh.Trimesh(*fast_simplification.simplify(v.astype(np.float32), f.astype(np.int32), target_count=400000))
    if out.volume < 0:
        out.invert()
    os.makedirs(f'{home}/solid', exist_ok=True)
    out.export(f'{home}/solid/{name}.stl')
    print(f'{name}: {len(out.faces)} triangles, {out.extents.round(0)} mm, {n - 1} crumbs gone, a step is {h * np.linalg.norm(m[:3, 0]):.2f} mm')
