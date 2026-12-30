"""
Builds the two labels in the driver's door frame with Blender: the maker's plate, and the tire label below it. They lie on the pillar of
the body shell, whose shape is read from its file. Run by blender/make.sh.

Places are [left, up, front] in mm from the ground midway between the axles.
"""
import math
import os
import sys

import bpy
import numpy as np

sys.dont_write_bytecode = True
FOLDER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(FOLDER, '../body'))
sys.path.insert(0, os.path.join(FOLDER, '../../blender'))
from kit import *  # noqa: E402, F403
import details as more  # noqa: E402
from skin import car  # noqa: E402

# Width and height as in labels/*.svg, and the middle's height.
PLATE = size({'size': (55, 117), 'up': 683}, 'measured', 'maker’s plate: off David’s photo, ± 10%. Its height by where the pillar starts to bend into the sill, ± 50')
TIRE = size({'size': (61, 168), 'up': 524}, 'measured', 'tire label: as the plate, 17 mm below it')
EDGE = size(4, 'guessed', 'from the pillar’s outer edge to the labels. In the photo it’s 20 to 30, on a wider pillar')
LIFT = 0.3


def shell():
    """The body shell's edges as pairs of places, near the left pillar between the doors."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(FOLDER, '../body-shell/body-shell.glb'))
    new = set(bpy.data.objects) - before
    out = []
    for one in new:
        if one.type != 'MESH':
            continue
        at = np.array([one.matrix_world @ v.co for v in one.data.vertices]) * 1000
        places = np.stack([at[:, 0], at[:, 2], -at[:, 1]], 1)  # Blender's x, -z, y
        one.data.calc_loop_triangles()
        tris = places[np.array([t.vertices for t in one.data.loop_triangles])]
        lo, hi = tris.min(1), tris.max(1)
        out.append(tris[(hi[:, 0] > 700) & (lo[:, 0] < 860) & (hi[:, 2] > -140) & (lo[:, 2] < -60) & (hi[:, 1] > 300) & (lo[:, 1] < 720)])
    for one in new:
        bpy.data.objects.remove(one, do_unlink=True)
    return np.concatenate(out)


def lay(name, label, up, wide, high, tris):
    """
    A label as a stiff card against the pillar: its outer edge `EDGE` from the pillar's, and turned to where it lies closest, with nothing
    of the pillar in front of it. On a flat face it lies on it.
    """
    spots = []
    for y in np.linspace(up - high / 2, up + high / 2, 13):
        for t in tris:
            ends = [a + (b - a) * (y - a[1]) / (b[1] - a[1]) for a, b in zip(t, np.roll(t, -1, 0)) if (a[1] - y) * (b[1] - y) < 0]
            if len(ends) == 2 and all(-170 < p[2] < -50 for p in ends):
                spots += [ends[0] + (ends[1] - ends[0]) * s for s in np.linspace(0, 1, 9)]
    spots = np.array(spots)
    levels = [spots[np.abs(spots[:, 1] - y) < 1, 0].max() for y in np.unique(spots[:, 1].round(1))]
    outer = np.median(levels) - EDGE
    best = None
    for a in np.linspace(-1.1, 0, 45):
        inner = outer - wide / math.hypot(1, a)
        near = spots[(spots[:, 0] > inner) & (spots[:, 0] < outer)]
        # The foremost place of each strip is what one sees.
        cell = np.round((near[:, 0] - inner) / 5).astype(int) * 1000 + np.round((near[:, 1] - up) / 14).astype(int)
        top = np.array([near[cell == c][np.argmax(near[cell == c][:, 2])] for c in np.unique(cell)])
        for b in np.linspace(-0.4, 0.4, 41):
            rest = top[:, 2] - a * (top[:, 0] - outer) - b * (top[:, 1] - up)
            gap = rest.max() - rest.mean()
            if best is None or gap < best[0]:
                best = gap, a, b, rest.max(), rest.max() - rest.min()
    gap, a, b, z, most = best
    print(f'{name}: {gap:.1f} mm in front of the pillar on average, {most:.1f} at most')
    x_ = np.array([1, 0, a]) / math.hypot(1, a)
    y_ = np.array([0, 1, b]) - x_ * (np.array([0, 1, b]) @ x_)
    y_ /= np.linalg.norm(y_)
    middle = np.array([outer, up, z]) - x_ * wide / 2
    m = Matrix((car(x_), car(y_), car(x_).cross(car(y_)))).transposed().to_4x4()
    m.translation = car(middle)
    geo = Geo()
    more.label(geo, m, label, lift=LIFT)
    node(name, 'door-labels', car(middle), geo)


def build():
    tris = shell()
    begin((0, 0, 0))
    node('door-labels')
    lay('maker-plate', 'maker-plate', PLATE['up'], *PLATE['size'], tris)
    lay('tire-pressure-label', 'tire-pressure', TIRE['up'], *TIRE['size'], tris)


if __name__ == '__main__':
    build()
    finish(os.path.join(FOLDER, 'door-labels.glb'))
