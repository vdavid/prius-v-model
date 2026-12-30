#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["trimesh==4.12.2", "numpy", "scipy", "pillow", "embreex", "networkx", "libigl"]
# ///
"""
What a hybrid part runs into at rest, within its own model and in what its `near` names: `hybrid/clash.py front-caliper`. For each neighbor, how deep one goes into the
other, for the hybrid and for ours. What touches in ours too is meant to, such as bolts in their holes. Only a hybrid that goes deeper is news.
"""
import glob
import json
import os
import subprocess
import sys

import igl
import numpy as np
import trimesh

import shapes

for name in sys.argv[1:]:
    recipe = json.load(open(os.path.join(shapes.here, 'parts', name + '.json'), encoding='utf8'))
    model, nodes = os.path.join(shapes.root, recipe['model']), recipe['nodes']
    about = recipe.get('about') or nodes[0]
    text = subprocess.run(['node', os.path.join(shapes.here, 'ours.mjs'), model, json.dumps({'nodes': nodes, 'about': about, 'at': shapes.flat(shapes.place(model, about)), 'others': True})], capture_output=True, text=True, check=True).stdout
    others = {}
    for one in json.loads(text):
        others.setdefault(one['name'], []).append(trimesh.Trimesh(np.array(one['points']).reshape(-1, 3), np.array(one['faces']).reshape(-1, 3)))
    # `near` in the recipe: neighbors in other models, as `assembly:node`.
    for one in recipe.get('near', []):
        others[one] = [shapes.neighbor(one, model, shapes.place(model, about))]
    ours = trimesh.util.concatenate(list(shapes.ours(model, nodes, about).values()))
    parts = os.path.join(shapes.root, 'private/imports/ai-triposg/parts')
    made = trimesh.util.concatenate([trimesh.load(file, force='mesh') for file in glob.glob(f'{parts}/{name}.*.stl')])

    def deep(points, mesh):
        lo, hi = mesh.bounds
        points = points[((points > lo) & (points < hi)).all(1)]
        if not len(points):
            return 0
        s = igl.signed_distance(points.astype(float), np.asarray(mesh.vertices, float), np.asarray(mesh.faces, np.int64), sign_type=igl.SIGNED_DISTANCE_TYPE_FAST_WINDING_NUMBER)[0]
        return max(0, -s.min())

    print(name)
    for other, pieces in sorted(others.items()):
        mesh = trimesh.util.concatenate(pieces)
        points = np.concatenate([mesh.vertices, mesh.sample(4000)])
        new, old = (max(deep(points, one), deep(np.concatenate([one.vertices, one.sample(4000)]), mesh)) for one in (made, ours))
        if new > 0.5 and new > old + 0.5:
            print(f'  {other}: {new:.1f} mm deep, ours {old:.1f}')
