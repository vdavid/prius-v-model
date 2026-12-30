#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy", "opencv-python-headless", "scipy"]
# ///
"""
Prepares several photos of one part, with their cameras, for Pixal3D's multi-view model: `hybrid/views.py hybrid/views/inverter.json`.

The file has `middle` and `across` of the part in its own mm, and `views`: each with a cut `photo`, the `size` that its pixels are read at, and
`points`, { name: [[pixel x, y], [x, y, z in mm]] }, six or more that aren't all in one plane. It solves each camera, and turns every photo into a
square one that looks at the middle. The first view is the main one: the model's world stands the way that this photo does.
Out comes private/imports/ai-pixal3d/views/<name>/ with the pictures and transforms.json, and `to-part.json`: from the result to the part's mm.
"""
import json
import os
import sys

import cv2
import numpy as np
from scipy.optimize import least_squares

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
spec = json.load(open(sys.argv[1], encoding='utf8'))
name = os.path.basename(sys.argv[1])[:-5]
out = os.path.join(root, 'private/imports/ai-pixal3d/views', name)
os.makedirs(out, exist_ok=True)
middle, across = np.array(spec['middle'], float), float(spec['across'])


def camera(view):
    """Rotation (part to camera: x right, y down, z ahead), place, and focal length in the units of `size`."""
    w, h = view['size']
    if 'camera' in view:
        c = view['camera']
        r = np.array([c['right'], -np.array(c['up']), c['ahead']], float)
        return r, -r @ np.array(c['eye'], float), c['f'], 0
    px = np.array([one[0] for one in view['points'].values()], float) - [w / 2, h / 2]
    at = np.array([one[1] for one in view['points'].values()], float)
    best = None
    for f in np.geomspace(0.55 * w, 3 * w, 12):
        for how in (cv2.SOLVEPNP_EPNP, cv2.SOLVEPNP_SQPNP):
            ok, rv, tv = cv2.solvePnP(at, px, np.diag([f, f, 1.0]), None, flags=how)
            if not ok:
                continue
            def miss(v):
                p = cv2.Rodrigues(v[:3])[0] @ at.T + v[3:6, None]
                return ((np.exp(v[6]) * p[:2] / np.maximum(p[2], 1)).T - px).ravel()
            got = least_squares(miss, [*rv.ravel(), *tv.ravel(), np.log(f)], loss='soft_l1', f_scale=2, bounds=([-np.inf] * 6 + [np.log(0.5 * w)], [np.inf] * 6 + [np.log(4 * w)]))
            if best is None or got.cost < best.cost:
                best = got
    v = best.x
    off = np.linalg.norm(miss(v).reshape(-1, 2), axis=1)
    print(f"{view['photo']}: focal length {np.exp(v[6]):.0f}, {np.linalg.norm(v[3:6]):.0f} mm away, points {off.mean():.1f} px off, the worst {list(view['points'])[off.argmax()]} {off.max():.1f}")
    return cv2.Rodrigues(v[:3])[0], v[3:6], np.exp(v[6]), off.mean()


frames, base = [], None
side = 1024
for k, view in enumerate(spec['views']):
    r, t, f, _ = camera(view)
    w, h = view['size']
    picture = cv2.imread(os.path.join(root, view['photo']), cv2.IMREAD_UNCHANGED).astype(np.float32)
    assert picture.shape[2] == 4, 'cut it free first: hybrid/generate.sh'
    picture[:, :, :3] *= picture[:, :, 3:] / 255
    by = picture.shape[1] / w
    # Turn the camera on the spot, so that it looks at the middle.
    to = r @ middle + t
    far = np.linalg.norm(to)
    ahead = to / far
    down = np.array([0, 1.0, 0]) - ahead * ahead[1]
    down /= np.linalg.norm(down)
    aim = np.array([np.cross(down, ahead), down, ahead])
    fov = 2 * np.arctan(0.55 * across / far)
    g = side / 2 / np.tan(fov / 2)
    old, new = np.array([[f * by, 0, picture.shape[1] / 2], [0, f * by, picture.shape[0] / 2], [0, 0, 1]]), np.array([[g, 0, side / 2], [0, g, side / 2], [0, 0, 1]])
    square = cv2.warpPerspective(picture, new @ aim @ np.linalg.inv(old), (side, side), flags=cv2.INTER_AREA if g < f * by else cv2.INTER_CUBIC)
    alpha = np.clip(square[:, :, 3:], 0, 255)
    square = np.concatenate([np.clip(square[:, :, :3] / np.maximum(alpha / 255, 1e-3), 0, 255), alpha], 2).astype(np.uint8)
    file = f'view{k:02d}.png'
    cv2.imwrite(os.path.join(out, file), square)
    look = aim @ r  # part to the new camera
    if base is None:
        # World: the first camera's right is x, its ahead y, its up z.
        base = np.array([look[0], look[2], -look[1]])
    turn = base @ look.T  # new camera to world
    m = np.eye(4)
    m[:3, :3] = turn @ np.diag([1, -1, -1])  # its own +y is up, and it looks along -z
    m[:3, 3] = -turn @ np.array([0, 0, far]) / across
    frames.append({'file_path': file, 'name': file[:-4], 'camera_angle_x': float(fov), 'transform_matrix': m.tolist()})
json.dump({'camera_angle_x': frames[0]['camera_angle_x'], 'mesh_scale': 1.0, 'frames': frames}, open(os.path.join(out, 'transforms.json'), 'w'), indent=1)
m = np.eye(4)
m[:3, :3] = base.T * across
m[:3, 3] = middle
json.dump({'world_to_part_mm': m.tolist()}, open(os.path.join(out, 'to-part.json'), 'w'), indent=1)
print(out)
