#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["trimesh==4.12.2", "numpy", "scipy", "scikit-image", "fast-simplification", "networkx"]
# ///
"""
Turns Pixal3D's raw result into a closed shape in the part's own mm: `hybrid/solid.py inverter`. It reads private/imports/ai-pixal3d/raw/<name>.glb and
views/<name>/to-part.json, and writes solid/<name>.stl there. The raw mesh has faces that point any way and layers inside. So this marks where its
surface runs on a grid, floods in from outside, and keeps the border of what's not reached.
"""
import json
import os
import sys

import fast_simplification
import numpy as np
import trimesh
from scipy.ndimage import binary_dilation, binary_erosion, gaussian_filter, label
from skimage.measure import marching_cubes

home = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../private/imports/ai-pixal3d')
steps = 560
for name in sys.argv[1:]:
    mesh = trimesh.load(f'{home}/raw/{name}.glb', force='mesh', process=False)
    # Its file has x turned around, up along y, and the main camera at -z.
    p = np.asarray(mesh.vertices) @ np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], float)
    p = np.concatenate([p, p[mesh.faces].mean(1)])
    lo, hi = p.min(0) - 0.02, p.max(0) + 0.02
    h = (hi - lo).max() / steps
    size = np.ceil((hi - lo) / h).astype(int) + 1
    skin = np.zeros(size, bool)
    skin[tuple(np.round((p - lo) / h).astype(int).T)] = True
    of, _ = label(~binary_dilation(skin))
    outside = binary_dilation(of == of[0, 0, 0]) & ~skin
    solid = ~outside
    of, n = label(solid)
    many = np.bincount(of.ravel())[1:]
    solid = np.isin(of, 1 + np.where(many > 0.01 * many.max())[0])
    v, f, _, _ = marching_cubes(gaussian_filter(solid.astype(np.float32), 0.8), 0.5)
    m = np.array(json.load(open(f'{home}/views/{name}/to-part.json'))['world_to_part_mm'])
    v = (v * h + lo) @ m[:3, :3].T + m[:3, 3]
    out = trimesh.Trimesh(*fast_simplification.simplify(v.astype(np.float32), f.astype(np.int32), target_count=400000))
    if out.volume < 0:
        out.invert()
    os.makedirs(f'{home}/solid', exist_ok=True)
    out.export(f'{home}/solid/{name}.stl')
    print(f'{name}: {len(out.faces)} triangles, {out.extents.round(0)} mm, {n - 1} crumbs gone, a step is {h * np.linalg.norm(m[:3, 0]):.2f} mm')
