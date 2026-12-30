#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["trimesh==4.12.2", "numpy", "scipy", "pillow", "embreex", "networkx"]
# ///
"""
Draws a shape from its six straight sides, with rulers, to read landmarks off: `sides.py <raw shape's name> <out.png>`, or for ours
`sides.py <model.glb>:<node>,<node> <out.png>`. The numbers are what `fit` in a recipe takes.
"""
import sys

import trimesh

import shapes

what, out = sys.argv[1:3]
if ':' in what:
    model, nodes = what.split(':')
    mesh = trimesh.util.concatenate(list(shapes.ours(model, nodes.split(',')).values()))
else:
    mesh = shapes.made(what)
shapes.sheet(mesh, out)
