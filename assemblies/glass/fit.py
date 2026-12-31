"""
The rear window's print and its wires, read off a photo of a bare tailgate that is lit from behind (private/photos/doors/gate-2.jpg),
through a camera fitted to the glass's own corners. Writes rear-print.json: numbers only, [left, up] on the tailgate's skin in mm.

    /opt/homebrew/bin/blender -b --factory-startup -P assemblies/glass/fit.py

Both halves are read. What's drawn is their mean, and how far they differ is the error that it prints.
"""
import json
import os
import sys

import numpy as np

sys.dont_write_bytecode = True
OWN_FOLDER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(OWN_FOLDER, '../body'))
sys.path.insert(0, os.path.join(OWN_FOLDER, '../doors/fit'))
from places import fit, project, seen  # noqa: E402
from shape import *  # noqa: E402, F403
from skin import even  # noqa: E402

SIZE = (2048, 1365)
# On the picture's left, which is the car's left: from the middle of the upper edge around to the hump over the wiper's shaft.
LEFT = [(1076, 311), (940, 310.5), (800, 311), (740, 312), (700, 315), (660, 320), (625, 327), (600, 334), (585, 341), (580, 345), (572, 360), (565, 369), (555, 397), (538, 440), (525, 480), (517, 500), (514, 530), (516, 556), (520, 575), (530, 597), (545, 618), (570, 637), (600, 655), (630, 671), (690, 681), (740, 684), (800, 686), (900, 688.5), (935, 689), (950, 686), (965, 678), (985, 662), (1012, 648), (1040, 644), (1072, 643)]
RIGHT = [(1076, 311), (1200, 312.5), (1320, 316), (1400, 318), (1470, 324), (1520, 331), (1550, 340), (1565, 346), (1573, 352), (1580, 370), (1592, 398), (1604, 432), (1618, 470), (1630, 505), (1634, 520), (1635, 548), (1632, 570), (1625, 592), (1615, 612), (1600, 630), (1580, 645), (1560, 657), (1530, 672), (1490, 685), (1465, 688), (1400, 690), (1300, 691), (1210, 691), (1195, 689), (1180, 680), (1160, 661), (1134, 648), (1106, 644), (1072, 643)]
# Heights of the twelve wires at two columns, and the thin line across them.
WIRES = [(331, 336), (360, 366), (389, 395), (419, 424), (450, 455), (482, 486), (514, 518), (546, 550), (579, 584), (612, 617), (648, 651), (680, 685)]
COLUMNS = 800, 1330
ARCH = [(935, 681), (950, 678), (968, 666), (985, 650), (1005, 640), (1030, 636), (1072, 635), (1110, 636), (1135, 640), (1150, 646), (1172, 664), (1190, 681), (1205, 685)]
ACROSS = [(1453, 323), (1441, 689)]
# The glass's own edges in this photo, from above.
EDGE_LEFT = [(490, 268), (471, 310), (440, 368), (409, 435), (394, 467), (369, 540), (344, 627)]
EDGE_RIGHT = [(1662, 277), (1687, 325), (1712, 375), (1739, 437), (1755, 470), (1780, 540), (1807, 640)]
# The windshield's camera field and the clear window in it, in this car's own photo from its front right (assemblies/body/fit placed the camera).
FIELD = [(1982, 780), (1995, 795), (2015, 808), (2030, 808), (2055, 807), (2075, 817), (2110, 819), (2150, 810), (2140, 800), (2095, 765)]
WINDOW = [(2062, 783), (2075, 784), (2125, 806), (2082, 811)]
# The same field's end in the photo from the front left, as a check.
OTHER = [(2158, 858), (2183, 875), (2195, 870), (2245, 877), (2250, 858)]


def main():
    np.set_printoptions(suppress=True, precision=1, linewidth=200)
    line = rear_glass()
    side, low = on('rear-glass-side', gate), on('rear-glass-low', gate, True)
    out = side[np.argmax(side[:, 0])]
    print('outline', even(line, 60).round().tolist(), 'outermost', out)
    top = line[-2] if line[-1][0] < 1 else line[-1]
    at = lambda uv: gate(np.atleast_2d(uv))[0][0]
    flip = lambda p: np.asarray(p) * [-1, 1, 1]
    # The lower edge bends where the painted sheet has its corner.
    k = len(low) // 3 + np.argmax([np.linalg.norm(np.cross([*(low[i] - low[i - 3]), 0], [*(low[i + 3] - low[i]), 0])) for i in range(len(low) // 3, len(low) - 4)])
    print('top', top, 'bend', low[k])
    pairs = [((490, 268), at(top)), ((1662, 277), flip(at(top))), ((344, 627), at(out)), ((1807, 640), flip(at(out))), ((590, 718), at(low[k])), ((1565, 723), flip(at(low[k])))]
    c = fit(SIZE, pairs, (0, 1.4, -4.6, 0, -0.1, 0))
    print('camera in full', c.round(4).tolist()); print('misses', (project(c, np.array([w for _, w in pairs]), SIZE) - np.array([p for p, _ in pairs])).round(1).tolist())
    uv = lambda px: np.array([gate.onto(np.array([[abs(p[0]), p[1], p[2]]]))[0] * [np.sign(p[0]) or 1, 1] for p in seen(c, SIZE, px, Wide(gate), 0, (0, 1300, -2050))])
    shaft = uv([(1072, 680)])[0]
    print('shaft', shaft)
    a, b = uv(LEFT), uv(RIGHT)
    t = np.linspace(0, 1, 90)
    way = lambda l: np.r_[0, np.cumsum(np.linalg.norm(np.diff(l, axis=0), axis=1))]
    even_ = lambda l: np.stack([np.interp(t, way(l) / way(l)[-1], l[:, k]) for k in (0, 1)], 1)
    a_, b_ = even_(a), even_(b * [-1, 1])
    far = np.linalg.norm(a_ - b_, axis=1)
    print('halves differ by', np.median(far), 'mm, at worst', far.max())
    # The body's outline of this glass is up to 14 mm off this photo at its corners. The print keeps its distance from the glass's edge.
    edge_l, edge_r = uv(EDGE_LEFT), uv(EDGE_RIGHT)
    own = lambda v: np.interp(v, side[np.argsort(side[:, 1])][:, 1], side[np.argsort(side[:, 1])][:, 0])
    seen_ = lambda v: (np.interp(v, edge_l[::-1, 1], edge_l[::-1, 0]) - np.interp(v, edge_r[::-1, 1], edge_r[::-1, 0])) / 2
    print('edge: ours - photo', [(int(v), round(float(own(v) - seen_(v)), 1)) for v in (1400, 1350, 1300, 1250, 1200, 1150)])
    wide = lambda l: np.stack([l[:, 0] * own(np.clip(l[:, 1], 1140, 1420)) / seen_(np.clip(l[:, 1], 1140, 1420)), l[:, 1]], 1)
    half = wide((a_ + b_) / 2)
    half[[0, -1], 0] = 0
    wires = [np.round(uv([(COLUMNS[0], p), (COLUMNS[1], q)])[:, 1].mean(), 1) for p, q in WIRES]
    arch = uv(ARCH)
    arch, across = wide(arch), wide(uv(ACROSS))
    print('wires', wires, np.diff(wires), 'arch', arch.round().tolist(), 'across', across)
    json.dump({'about': 'Read by fit.py off a photo of a bare tailgate, lit from behind. [left, up] on the skin `gate`, in mm.', 'clear': half.round(1).tolist(), 'wires': [float(w) for w in wires], 'arch': arch.round(1).tolist(), 'across': across.round(1).tolist()}, open(os.path.join(OWN_FOLDER, 'rear-print.json'), 'w'), indent=None)


def windshield_field():
    with open(os.path.join(OWN_FOLDER, '../body/fit/cameras-more.json')) as file:
        cameras = json.load(file)
    skin = Wide(glass)

    def place(name, px):
        camera, size = cameras[name]['camera'], cameras[name]['size']
        turn = rotation(camera[3:6])

        def shown(uv):
            p = (skin(uv)[0] - np.array(camera[:3]) * 1000) @ turn.T
            q = p[:, :2] / p[:, 2:]
            return q * (1 + camera[7] * (q**2).sum(1, keepdims=True)) * camera[6] * size[0] + np.array(size) / 2

        out = []
        for one in px:
            uv = np.array([[-20.0, 1000.0]])
            # `glass` counts v along the slope, so start in its middle and let Newton go.
            for _ in range(60):
                miss = shown(uv)[0] - one
                j = np.stack([(shown(uv + d) - shown(uv))[0] / 0.5 for d in np.eye(2) * 0.5], 1)
                uv = uv - np.clip(np.linalg.solve(j, miss), -60, 60)
            out.append(uv[0])
        return np.array(out)

    print('camera field', place('this-car-front-right', FIELD).round().tolist())
    print('its window', place('this-car-front-right', WINDOW).round().tolist())
    print('from the other side', place('this-car-front', OTHER).round().tolist())
    print('in space', skin(place('this-car-front-right', WINDOW))[0].round().tolist())


def rotation(v):
    """The same as in assemblies/body/fit/cameras.py, which needs scipy."""
    """From yaw, pitch, roll in radians: rows are the picture's right, down, and ahead."""
    yaw, pitch, roll = v
    ahead = np.array([np.sin(yaw) * np.cos(pitch), np.sin(pitch), np.cos(yaw) * np.cos(pitch)])
    right = np.cross(ahead, [0, 1, 0])
    right /= np.linalg.norm(right)
    down = np.cross(ahead, right)
    c, s = np.cos(roll), np.sin(roll)
    return np.array([c * right + s * down, -s * right + c * down, ahead])


class Wide:
    """A skin on both sides of the car's middle, with ways along it that `seen` can follow."""

    def __init__(self, skin):
        self.skin = skin

    def onto(self, p):
        return self.skin.onto(p)

    def __call__(self, uv, lift=0):
        sign = np.where(uv[:, :1] < 0, -1.0, 1.0)
        p, n, a, b = self.skin(uv * np.hstack([sign, np.ones_like(sign)]), lift)
        turn = np.hstack([sign, np.ones_like(sign), np.ones_like(sign)])
        return p * turn, n * turn, a * turn * sign, b * turn


if __name__ == '__main__':
    main()
    windshield_field()
