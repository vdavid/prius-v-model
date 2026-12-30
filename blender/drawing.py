# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy"]
# ///
"""
Where something is that the catalog draws inside the outline of the whole car, seen from the rear left: harnesses, antennas, sensors, computers.

    uv run blender/drawing.py 827439D '[[300, 555, "x", 720], [960, 570, "x", -700]]'     # pixels of private/drawings/827439D.png, and a plane that it lies on
    uv run blender/drawing.py --fit                                                        # how well the camera fits its points

All these drawings share one camera, which we fitted to the car's handles, lids, wheels, and emblem: off by 5 to 15 pixels, only the mirror's by 48, so **good to 50 mm across the view**.
A drawing says nothing about depth: give a plane, in the car's mm (x left, y up, z front). Another height moves a place, so each line ends with
how far, per 100 mm. For a new drawing, read both left door handles off it (`blender/grid.sh`), and put them into `HANDLES`.
"""
import json
import sys

import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

# Middles of the front and the rear door's handle on the left, in each drawing's own pixels.
HANDLES = {'827439D': ((411, 509), (666, 631)), '827441C': ((425, 488), (669, 604)), '827438': ((403, 447), (656, 570)), '84F688D': ((601, 327), (817, 435)), '864996A': ((416, 486), (660, 607)), '84I211A': ((219, 232), (344, 293))}
# On 827439D: places in the car (left, up, front) from shape.py, the frame, and what's modeled, and their pixels.
POINTS = [((858, 326, 1390), (168, 545)), ((858, 326, -1390), (748, 918)), ((854, 893, 28), (411, 509)), ((808, 963, -1100), (666, 631)), ((822, 886, -1607), (798, 732)), ((966, 1072, 887), (252, 355)), ((0, 1022, -2262), (1287, 680)), ((855, 320, -150), (447, 748))]
CAMERA = [-0.8351, -0.5475, 2.8229, 5.5, 6.7, 5.8, -10.8]  # a start for the fit: rotation, lens, eye in m
CENTER = (796, 550)


def project(q, places):
    c = (np.atleast_2d(places) - np.array(q[4:7]) * 1000) @ Rotation.from_rotvec(q[:3]).as_matrix().T
    return np.c_[CENTER[0] + q[3] * 1000 * c[:, 0] / c[:, 2], CENTER[1] + q[3] * 1000 * c[:, 1] / c[:, 2]]


def fitted():
    places, pixels = (np.array(one, float) for one in zip(*POINTS))
    return least_squares(lambda q: (project(q, places) - pixels).ravel(), CAMERA, loss='soft_l1', f_scale=8, x_scale=[.1, .1, .1, 1, 3, 3, 3], max_nfev=4000).x


def at(q, pixel, axis, value):
    d = np.array([(pixel[0] - CENTER[0]) / (q[3] * 1000), (pixel[1] - CENTER[1]) / (q[3] * 1000), 1]) @ Rotation.from_rotvec(q[:3]).as_matrix()
    eye, k = np.array(q[4:7]) * 1000, 'xyz'.index(axis)
    return eye + d * (value - eye[k]) / d[k], d / d[k]


if __name__ == '__main__':
    q = fitted()
    if sys.argv[1] == '--fit':
        places, pixels = (np.array(one, float) for one in zip(*POINTS))
        for place, off in zip(places, project(q, places) - pixels):
            print(place.astype(int).tolist(), 'off by', off.round().astype(int).tolist())
        print('camera', q.round(4).tolist())
        sys.exit()
    (a, b), (a0, b0) = (np.array(HANDLES[one], float) for one in (sys.argv[1], '827439D'))
    scale = np.linalg.norm(b0 - a0) / np.linalg.norm(b - a)
    for x, y, axis, value in json.loads(sys.argv[2]):
        place, slope = at(q, (np.array([x, y]) - a) * scale + a0, axis, value)
        print([x, y], '→', place.round().astype(int).tolist(), f'and per 100 of {axis}:', (slope * 100).round().astype(int).tolist())
