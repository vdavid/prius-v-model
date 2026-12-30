"""
Builds all glass with Blender: windshield, rear window, and the left side's panes, whose mirror picture hangs below `right`. Skins,
outlines, and places come from assemblies/body/shape.py. Run by blender/make.sh.

Places are [left, up, front] in mm from the ground midway between the axles. What moves with a door or the tailgate hangs on an empty
node here, which joins.json puts on the body's.
"""
import math
import os
import sys

import numpy as np

sys.dont_write_bytecode = True
FOLDER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(FOLDER, '../body'))
sys.path.insert(0, os.path.join(FOLDER, '../../blender'))
from kit import *  # noqa: E402, F403
from kit import aimed  # noqa: E402
from shape import *  # noqa: E402, F403
from skin import Both, car, even, inside, moved, panel, rounded  # noqa: E402

WIPER = size((-12, 1118, 13.0), 'measured', 'hole for the rear wiper’s shaft: its place on the glass, and its radius')
THICK = size(4.0, 'guessed', 'side panes: 3.5 to 4 mm is usual')
# Glue and rubber around the glass.
MEANT = [('rear-window', 'rear-wiper-grommet'), ('rear-window', 'rear-window-glue'), ('rear-window-glue', 'tailgate-'), ('windshield', 'windshield-molding'), ('windshield-molding', 'roof'), ('windshield-molding', 'side-panel'), ('windshield-molding', 'body-shell'), ('windshield-molding', 'front-fender'), ('windshield-molding', 'cowl-'), ('windshield-molding', 'dash-pad'), ('windshield-molding', 'pillar-front'), ('windshield-molding', 'headlining')]


class Drum:
    """
    A door's window as a piece of a wide drum, so that it slides down in its own curve without leaving its slot. Its axis runs nearly
    along the car. (u, v) are the side skin's, and the nearest drum to the skin within the pane is found here,
    of those that stay at least `CLEAR` and, where one exists, at most `DEEP` mm inside the door's skin on the way down, `deep` mm below the pane's lower edge.
    """

    CLEAR, DEEP = 14, 60

    def __init__(self, outline, lift, deep):
        low, high = outline.min(0), outline.max(0)
        uv = np.array([(u, v) for u in np.linspace(low[0], high[0], 14) for v in np.linspace(low[1], high[1], 14)])
        uv = uv[inside(outline, uv)]
        p = ring(uv, lift)[0]
        # x² + y² + a·x + b·y + c + (d·x + e·y + f)·z = 0 for a slightly slanted axis: solved for a drum at each end, then joined.
        self.z = p[:, 2].min(), p[:, 2].max()
        foot = outline[:, 1] < sum(p[:, 1][[p[:, 1].argmin(), p[:, 1].argmax()]]) / 2
        foot = outline[foot][np.argsort(outline[foot][:, 0])]
        below = np.array([(u, np.interp(u, *foot.T) - d) for u in np.linspace(low[0], high[0], 9) for d in np.arange(60, deep + 1, 30)])
        q, outside = ring(below, -self.CLEAR)[0], ring(below)[0]
        best = None
        # The body bulges out below its windows, so how far inside is allowed grows until some drum fits.
        for deep in range(self.DEEP, 300, 5):
            for r in np.arange(700, 4200, 25.0):
                # x = cx + kx·z + r·cos, with cos from the height over the axis: linear once r and cy are known.
                for cy in np.arange(100, 1101, 25.0):
                    for ky in (-0.12, -0.08, -0.04, 0.0, 0.04):
                        dy = (p[:, 1] - cy - ky * p[:, 2]) / r
                        if np.abs(dy).max() > 0.95:
                            continue
                        x = p[:, 0] - r * np.sqrt(1 - dy**2)
                        k = np.polyfit(p[:, 2], x, 1)
                        miss = np.abs(x - np.polyval(k, p[:, 2])).max()
                        if best is not None and miss >= best[0]:
                            continue
                        dq = (q[:, 1] - cy - ky * q[:, 2]) / r
                        if np.abs(dq).max() > 0.95:
                            continue
                        down = np.polyval(k, q[:, 2]) + r * np.sqrt(1 - dq**2)
                        if (down <= q[:, 0]).all() and (outside[:, 0] - down).max() <= deep:
                            best = miss, r, cy, ky, k
            if best:
                break
        self.deep = deep
        self.miss, self.r, self.cy, self.ky, (self.kx, self.cx) = best
        self.kind = 'plane'
        self.zero = ring.path[int(np.argmin(np.abs(ring.along - low[0])))][1] + low[0]

    def __call__(self, uv, lift=0):
        uv = np.asarray(uv, float).reshape(-1, 2)
        z = self.zero - uv[:, 0]
        dy = uv[:, 1] - self.cy - self.ky * z
        root = np.sqrt(self.r**2 - dy**2)
        x = self.cx + self.kx * z + root
        n = len(uv)
        a = np.stack([-(self.kx + self.ky * dy / root), np.zeros(n), -np.ones(n)], 1)
        b = np.stack([-dy / root, np.ones(n), np.zeros(n)], 1)
        normal = np.cross(a, b)
        normal /= np.linalg.norm(normal, axis=1, keepdims=True)
        normal *= np.sign(normal[:, :1])
        return np.stack([x, uv[:, 1], z], 1) + normal * np.reshape(lift, (-1, 1)), normal, a, b

    def axis(self):
        z = sum(self.z) / 2
        # To the rear, so that a positive turn lowers the pane.
        way = -np.array([self.kx, self.ky, 1])
        return np.array([self.cx + self.kx * z, self.cy + self.ky * z, z]), way / np.linalg.norm(way)


def sheet_of(geo, skin_, mat, outline, thick, lift, **more):
    panel(geo, skin_, mat, outline, gap=more.pop('gap', 0), edge=0.8, flange=max(0.4, thick - 0.8), thick=thick, lift=lift, grid=more.pop('grid', 30), corner=more.pop('corner', 6), **more)


def carriers():
    """The empty nodes that a door or the tailgate carries."""
    from importlib import util

    spec = util.spec_from_file_location('body_build', os.path.join(FOLDER, '../body/build.py'))
    body = util.module_from_spec(spec)
    spec.loader.exec_module(body)
    return body.HINGE


def build():
    begin((0, 0, 0))
    hinge = carriers()
    node('glass', **FROM)
    node('glass-right').scale = (-1, 1, 1)
    root = {'left': 'glass', 'right': 'glass-right'}
    geo = Geo()
    sheet_of(geo, glass, 'glass-clear', windshield(), 4.8, -1, gap=6, mirror=True, corner=30)
    # Its black print, on the inside: a band all around, deeper around the camera.
    line = windshield()
    hole = np.array([[0, 640], [170, 640], [215, 560], [500, 548], [556, 590], [580, 660], [628, 1090], [622, 1150], [584, 1186], [0, 1262]], float)
    panel(geo, glass, 'plastic-black', print_band(line, hole), gap=8, edge=0.3, flange=0.2, lift=-6.2, mirror=True, grid=30, corner=20)
    node('windshield', 'glass', car([0, 1240, 940]), geo)

    # The rubber around it, from under the glass to under roof and pillars. It hides the bead of glue that holds the glass, and keeps rain out.
    line = even(rounded(windshield(), 30, axis=0.0), 14)
    line[[0, -1], 0] = 0
    rows = []
    for by, deep in ((13, 6.6), (4.2, 6.6), (3.4, 1.2), (-5, 2.2), (-9, 5), (-16, 9), (-16, 14), (13, 14)):
        half = glass(moved_open(line, by), -deep)[0]
        rows.append(np.vstack([half, half[::-1][1:-1] * [-1, 1, 1]]))
    n = len(rows[0])
    geo = Geo()
    geo.add([car(q) for row in rows for q in row], [(k * n + i, k * n + (i + 1) % n, ((k + 1) % len(rows)) * n + (i + 1) % n, ((k + 1) % len(rows)) * n + i) for k in range(len(rows)) for i in range(n)], 'rubber', sharp=50)
    node('windshield-molding', 'glass', car([0, 1420, 480]), geo)

    p = car(hinge['tailgate'])
    node('glass-on-tailgate', 'glass', p)
    geo = Geo()
    line = rear_glass()
    both = lambda half: np.vstack([half, half[::-1][1:-1] * [-1, 1]])
    # In order from the middle to the middle, so that both halves join.
    line = even(rounded(line, 20, axis=0.0), 9)
    line[[0, -1], 0] = 0
    # A round hole for the wiper's shaft, square to the glass.
    t = np.linspace(0, 2 * np.pi, 28, endpoint=False)
    p, _, a, b = Both(gate)(np.array([WIPER[:2]]))
    hole_of = lambda r: np.array(WIPER[:2]) + np.stack([r / np.linalg.norm(a[0]) * np.cos(t), r / np.linalg.norm(b[0]) * np.sin(t)], 1)
    sheet_of(geo, Both(gate), 'glass-tinted', both(line), 3.5, 0, holes=[hole_of(WIPER[2] + 6.4)], gap=9, corner=0, step=3)
    hole = np.array([[0, 1398], [380, 1394], [470, 1330], [520, 1230], [470, 1150], [330, 1118], [114, 1113], [62, 1150], [0, 1157]], float)
    panel(geo, Both(gate), 'plastic-black', both(line), holes=[both(hole), hole_of(WIPER[2] + 6)], gap=8, edge=0.3, flange=0.2, lift=-4.6, grid=30, corner=0)
    node('rear-window', 'glass-on-tailgate', car([0, 1260, -2080]), geo)
    # The glue that holds it on the tailgate's frame, and keeps rain out.
    line = even(rounded(rear_glass(), 24, axis=0.0), 14)
    line[[0, -1], 0] = 0
    rows = []
    for by, deep in ((29, 4.6), (17, 4.6), (17, 34), (29, 34)):
        new = moved(gate, np.vstack([line, line[::-1][1:-1] * [-1, 1]]), by)[: len(line)]
        new[[0, -1], 0] = 0
        # Below the shaft it makes way.
        new[:, 1] -= 9 * np.exp(-((new[:, 0] / 34) ** 2)) * (new[:, 1] < 1200)
        half = gate(new, -deep)[0]
        rows.append(np.vstack([half, half[::-1][1:-1] * [-1, 1, 1]]))
    n = len(rows[0])
    geo = Geo()
    geo.add([car(q) for row in rows for q in row], [(k * n + i, k * n + (i + 1) % n, ((k + 1) % 4) * n + (i + 1) % n, ((k + 1) % 4) * n + i) for k in range(4) for i in range(n)], 'rubber', sharp=50)
    node('rear-window-glue', 'glass-on-tailgate', car([0, 1440, -1900]), geo)

    for hand in ('left', 'right'):
        for name in ('front-door', 'rear-door'):
            node(f'glass-on-{name}-{hand}', root[hand], car(hinge[name]))
    for name, which, mat in (('front-door', 'front', 'glass-clear'), ('rear-door', 'rear', 'glass-tinted')):
        see = pane(which)
        # The pane reaches 12 mm under its frame, and 110 to 120 mm down into the door, to the lifter's rail.
        center = see.mean(0)
        grown = center + (see - center) * (1 + 24 / (see.max(0) - see.min(0)))
        bottom = see[:, 1] < level(lower, (sum(DOOR_Z[which]) / 2))[1] + 60
        grown[bottom, 1] -= 110 if which == 'front' else 120
        drum = Drum(see, -16, 450 if which == 'front' else 400)
        print(f'{name} window: {drum.miss:.1f} mm from the skin at worst, drum of {drum.r:.0f} mm around {drum.cy:.0f}, lowered up to {drum.deep} mm inside the door\'s skin')
        spot, way = drum.axis()
        geo = Geo()
        sheet_of(geo, drum, mat, grown, THICK, 0)
        data = None
        for hand in ('left', 'right'):
            node(f'mount-{name}-window-{hand}', f'glass-on-{name}-{hand}', car(spot), aim=car(way))
            node(f'{name}-window-{hand}', f'mount-{name}-window-{hand}', car(spot))
            if data is None:
                data = mesh_of(f'{name}-window', geo, car(spot), aimed[f'{name}-window-{hand}'])
            node(f'look-{name}-window-{hand}', f'{name}-window-{hand}', car(spot), mesh=data)
    for name, line, mat in (('front-pane', grow(pane('tip'), 10), 'glass-clear'), ('quarter-window', pane('quarter'), 'glass-tinted')):
        geo = Geo()
        sheet_of(geo, ring, mat, line, THICK, -2 if name == 'quarter-window' else -4, gap=4 if name == 'quarter-window' else 0)
        if name == 'quarter-window':
            panel(geo, ring, 'plastic-black', line, holes=[grow(line, -58)], gap=8, edge=0.3, flange=0.2, lift=-7, grid=30, corner=10)
        mesh = mesh_of(name, geo, car([760, 1200, 0]))
        for hand in ('left', 'right'):
            node(f'{name}-{hand}', root[hand], car([760, 1200, 0]), mesh=mesh)


DOOR_Z = {'front': (775, -66), 'rear': (-232, -1092)}


def grow(line, by):
    return moved(ring, even(rounded(line, 25 if by < 0 else 4), 14, True), -by)


def moved_open(half, by):
    """Half an outline that ends on the car's middle, moved into itself: there it only moves along it."""
    new = moved(glass, np.vstack([half, half[::-1][1:-1] * [-1, 1]]), by)[: len(half)]
    new[[0, -1], 0] = 0
    return new


def print_band(line, hole):
    """A band across the car's middle with a hole in it, as one outline of the left half: out along the edge, back along the hole."""
    axis = np.abs(line[:, 0]) < 1
    k = np.flatnonzero(axis)
    # The outline starts and ends on the middle. Go from its lower end to its upper one the long way.
    n = len(line)
    first = next(i for i in k if not axis[(i + 1) % n])
    order = [(first + i) % n for i in range(n)]
    out = line[order]
    last = max(i for i in range(n) if abs(out[i][0]) < 1)
    out = out[: last + 1]
    back = hole if abs(hole[0][1] - out[-1][1]) < abs(hole[-1][1] - out[-1][1]) else hole[::-1]
    return np.vstack([out, back])


if __name__ == '__main__':
    build()
    finish(os.path.join(FOLDER, 'glass.glb'))
