# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy"]
# ///
"""
The winter wheel's spokes, from one photo of this car (private/photos/this-car/outside-4.jpg, straight at the front left wheel):

    uv run assemblies/brakes-and-wheels/fit/winter.py

One photo is enough, since the five spokes are equal: each is the same thing seen from another side, so five spokes are five views.
Pixels are the photo's own, 1,100 wide. Prints each point as distance along the spoke, across it (counterclockwise is +, seen
from outside), and height above the wheel's seat, in mm. The scale is the bolt circle, 57.15.
"""
import numpy as np
from scipy.optimize import least_squares

# Spokes from the top one clockwise, as they point in the photo.
AT = np.radians([76, 4, -68, -140, 148])
SEEN = {
    'tip, ccw': [(607, 202), (836, 437), (674, 668), (393, 627), (308, 356)],
    'tip, cw': [(664, 216), (834, 490), (628, 685), (357, 592), (340, 307)],
    'root, ccw': [(545, 392), (640, 433), (632, 535), (510, 545), (455, 443)],
    'root, cw': [(622, 418), (640, 500), (568, 545), (478, 485), (518, 400)],
    'step, inner end': [(572, 350), (693, 450), (627, 577), (480, 564), (436, 430)],
    'step, outer end': [(632, 312), (745, 486), (606, 615), (420, 560), (413, 372)],
}
NUTS = [(579, 401), (629, 462), (587, 518), (512, 498), (504, 427)]
LIP = [(292, 440), (838, 455), (562, 192), (572, 692), (400, 241), (735, 625)]
CAP = [(521, 465), (603, 465), (562, 428), (562, 503)]
LENS_GUESS = 800


def project(c, p):
    """Camera: place (x to the right, y up, z out of the wheel), yaw, pitch, roll, lens in pixels. It looks along -z."""
    a, b, r = c[3:6]
    q = p - c[:3]
    x = np.cos(a) * q[..., 0] + np.sin(a) * q[..., 2]
    z = -np.sin(a) * q[..., 0] + np.cos(a) * q[..., 2]
    y, z = np.cos(b) * q[..., 1] + np.sin(b) * z, -np.sin(b) * q[..., 1] + np.cos(b) * z
    x, y = np.cos(r) * x - np.sin(r) * y, np.sin(r) * x + np.cos(r) * y
    return np.stack([550 + c[6] * x / -z, 414 - c[6] * y / -z], -1)


def spots(p, turn):
    t = turn + np.array(AT[1] + 2 * np.pi / 5 * np.array([1, 0, -1, -2, -3]))
    return np.stack([p[0] * np.cos(t) - p[1] * np.sin(t), p[0] * np.sin(t) + p[1] * np.cos(t), np.full(5, p[2])], 1)


def misses(v, parts=False):
    c, turn, bolts, nut, lip_r, lip_z = v[:7], v[7], v[8], v[9], v[10], v[11]
    out = {k: project(c, spots(v[12 + 3 * i:15 + 3 * i], turn)) - seen for i, (k, seen) in enumerate(SEEN.items())}
    out['nuts'] = project(c, spots((57.15, 0, nut), bolts)) - NUTS
    t = np.linspace(0, 2 * np.pi, 721)
    ring = project(c, np.stack([lip_r * np.cos(t), lip_r * np.sin(t), np.full_like(t, lip_z)], 1))
    d = ring[None] - np.array(LIP)[:, None]
    out['lip'] = d[range(len(LIP)), np.hypot(*d.transpose(2, 0, 1)).argmin(1)]
    if parts:
        return out
    hints = [(lip_r - 218) / 3, (lip_z - 47) / 6, (c[6] - LENS_GUESS) / 150, (nut - 30) / 15, c[5] / 0.05]
    return np.r_[np.vstack(list(out.values())).ravel() / 2.5, hints]


start = [0, 100, 700, 0, 0.1, 0, LENS_GUESS, 0, 0, 30, 218, 47]
for name in SEEN:
    start += [200 if 'tip' in name else 90, 25 if 'ccw' in name else -25, 40]
done = least_squares(misses, start, loss='soft_l1', x_scale=np.maximum(np.abs(start), 0.1), max_nfev=4000)
v = done.x
print('camera', np.round(v[:7], 2), 'spokes turned by', round(np.degrees(v[7]), 1), 'bolts', round(np.degrees(v[8]) + 4, 1), 'nuts at', round(v[9], 1), 'lip', np.round(v[10:12], 1))
J = done.jac
error = np.sqrt(np.abs(np.diag(np.linalg.pinv(J.T @ J))))
for i, name in enumerate(SEEN):
    print(f'{name:18}', np.round(v[12 + 3 * i:15 + 3 * i], 1), '+-', np.round(error[12 + 3 * i:15 + 3 * i], 1))
print({k: round(float(np.hypot(*m.T).mean()), 1) for k, m in misses(v, True).items()})
