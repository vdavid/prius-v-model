"""
Reads the borrowed car (`imports/files.json`, `sketchfab-prius-v`) as separate pieces in [left, up, front] in mm, stretched so that its wheels
stand where the real ones do. Its file is in `private/`, and so must be all that's made from it: see docs/imports.md.
"""
import json
import struct
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

ROOT = Path(__file__).resolve().parents[3]
FILE = ROOT / 'private/imports/sketchfab-prius-v/2012_toyota_prius_v.glb'

# The source's millimeters to ours, along the car: nose, front axle, rear axle, tail. Then across, and up.
Z = np.array([[2292, 2310], [1450, 1390], [-1410, -1390], [-2298, -2310]], float)[::-1]
X, Y = 1.022, 0.986


def meshes():
    raw = FILE.read_bytes()
    size = struct.unpack_from('<I', raw, 12)[0]
    told, data = json.loads(raw[20 : 20 + size]), raw[28 + size :]

    def numbers(k):
        a = told['accessors'][k]
        v = told['bufferViews'][a['bufferView']]
        kind = {5126: 'f4', 5125: 'u4', 5123: 'u2'}[a['componentType']]
        wide = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        step = v.get('byteStride') or wide * int(kind[1])
        return np.ndarray((a['count'], wide), kind, data, v.get('byteOffset', 0) + a.get('byteOffset', 0), (step, int(kind[1])))

    def walk(k, above):
        one = told['nodes'][k]
        assert not {'rotation', 'scale', 'translation'} & one.keys()
        m = above @ np.array(one.get('matrix', np.eye(4).ravel())).reshape(4, 4).T
        if 'mesh' in one:
            for p in told['meshes'][one['mesh']]['primitives']:
                turn = m[:3, :3]
                yield told['materials'][p['material']]['name'], numbers(p['attributes']['POSITION']) @ turn.T + m[:3, 3], numbers(p['attributes']['NORMAL']) @ np.linalg.inv(turn), numbers(p['indices']).reshape(-1, 3).astype(int)
        for c in one.get('children', []):
            yield from walk(c, m)

    for k in told['scenes'][0]['nodes']:
        yield from walk(k, np.eye(4))


# One cubic through those four places. Straight pieces between them would fold the surface where they meet.
ALONG = np.polyfit(Z[:, 0] / 1000, Z[:, 1], 3)


def stretch(p, n=None):
    """The source's centimeters to our millimeters."""
    p = p * 10
    q = np.stack([p[:, 0] * X, p[:, 1] * Y, np.polyval(ALONG, p[:, 2] / 1000)], 1)
    if n is None:
        return q
    slope = np.polyval(np.polyder(ALONG), p[:, 2] / 1000) / 1000
    n = n / np.stack([np.full(len(n), X), np.full(len(n), Y), slope], 1)
    return q, n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


def pieces(*materials):
    """Each loose piece of these materials: `(material, places, normals, triangles)`, welded nowhere, in the file's order of size."""
    all_ = {}
    for mat, p, n, f in meshes():
        all_.setdefault(mat, []).append((p, n, f))
    out = []
    for mat in materials:
        base = np.cumsum([0] + [len(p) for p, _, _ in all_[mat]])
        p, n = (np.vstack([one[k] for one in all_[mat]]) for k in (0, 1))
        f = np.vstack([one[2] + b for one, b in zip(all_[mat], base)])
        _, same = np.unique(np.round(p * 1000).astype(int), axis=0, return_inverse=True)
        g = same.ravel()[f]
        count, label = connected_components(coo_matrix((np.ones(len(g) * 2), (g[:, :2].T.ravel(), g[:, 1:].T.ravel())), shape=(g.max() + 1,) * 2))
        part = label[g[:, 0]]
        p, n = stretch(p, n)
        for k in np.argsort(-np.bincount(part, minlength=count), kind='stable'):
            t = f[part == k]
            used, new = np.unique(t, return_inverse=True)
            out.append((mat, p[used], n[used], new.reshape(-1, 3)))
    return out


def named(list_, box, tol=25):
    """The piece whose box, in the source's cm, is this one: [left, up, front] low and high."""
    low, high = stretch(np.array([box[:3], box[3:]], float))
    best = min(list_, key=lambda one: np.abs(one[1].min(0) - low).max() + np.abs(one[1].max(0) - high).max())
    miss = max(np.abs(best[1].min(0) - low).max(), np.abs(best[1].max(0) - high).max())
    assert miss < tol, (box, miss)
    return best


PAINT = {
    'front-bumper': (-86.5, 19.6, 163, 86.5, 87.7, 229.2), 'side': (-85.6, 35.4, -206.5, 85.6, 161.3, 108.6), 'rear-bumper': (-85.6, 24.9, -229.8, 85.6, 84.5, -158.4),
    'spoiler': (-55.5, 141.6, -203, 55.5, 151.7, -183.2), 'tailgate': (-63.6, 63.2, -220.3, 63.6, 117.2, -210.3), 'hood': (-66.7, 85.2, 127.7, 66.7, 111.8, 213.1),
    'fender': (63.5, 34, 92.4, 86.5, 118, 182.9), 'front-door': (69.3, 26.4, -17.2, 85.2, 107.9, 96.3), 'rear-door': (68.6, 27, -135.3, 85.4, 114.7, -15), 'sill': (80, 18.4, -108, 85, 35.3, 101.4),
    'garnish': (-41.5, 95.2, -221.3, 41.5, 111.2, -216.5), 'mirror': (72.5, 101.4, 73, 97.9, 116.4, 89.2), 'handle-front': (77.5, 87.2, -13.1, 81.3, 91.6, 11.8), 'handle-rear': (76.7, 92.6, -128.3, 80.5, 96.9, -104.1),
}
GLASS = {
    'rear-glass': (-62.7, 110.6, -217.8, 62.7, 148.6, -185.8), 'windshield': (-67.3, 105, 39.9, 67.3, 147.5, 137.6), 'pane-back': (55.8, 115.6, -174.7, 69.3, 152.1, -106.5),
    'pane-rear': (55.5, 109.4, -111.9, 69.6, 151.5, -27.7), 'pane-front': (56.4, 102.7, -14.3, 71.1, 149.6, 75), 'pane-tip': (65.4, 99.6, 75.2, 72.2, 125.1, 120.5),
}
BLACK = {'window-frame': (53.8, 99.3, -174.9, 72.8, 155.8, 120.4), 'mirror-foot': (72.5, 93.6, 77.4, 83, 103.1, 90.8), 'mirror-rim': (72.5, 101.5, 72.9, 97.7, 116.4, 80.7), 'window-rubber': (54.7, 102.6, -129.2, 71.8, 154.8, 78.3)}


def car():
    paint, glass, black = pieces('carpaint'), pieces('greenglass'), pieces('black')
    return {name: named(from_, box)[1:] for from_, boxes in ((paint, PAINT), (glass, GLASS), (black, BLACK)) for name, box in boxes.items()}
