"""
Builds all glass with Blender: windshield, rear window, and the left side's panes, whose mirror picture hangs below `right`. Skins,
outlines, and places come from assemblies/body/shape.py. Run by blender/make.sh.

Places are [left, up, front] in mm from the ground midway between the axles. What moves with a door or the tailgate hangs on an empty
node here, which joins.json puts on the body's.
"""
import json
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


with open(os.path.join(FOLDER, 'rear-print.json')) as file:
    PRINT = json.load(file)
CAMERA = size({'field': [[-121, 548], [-121, 660], [-115, 682], [-101, 688], [-76, 696], [-60, 716], [-24, 728], [33, 726], [40, 712], [31, 660], [31, 548]], 'window': [[-28, 668], [-4, 668], [16, 714], [-46, 714]]}, 'measured', 'the windshield’s black field around the camera, and the clear window in it: ± 15, where the rays of two photos of this car meet. How far up it goes isn’t seen')


# The windshield's clear part, left half, from the camera's field at the top around both corners to the middle below.
CLEAR = size([[50, 612], [90, 592], [142, 573], [189, 558], [224, 548], [305, 529], [374, 515], [428, 506], [470, 504], [510, 506], [550, 513], [574, 525], [588, 543], [598, 573], [611, 640], [626, 723], [640, 813], [649, 907], [656, 1012], [657, 1070], [656, 1106], [649, 1137], [634, 1154], [605, 1160], [560, 1168], [400, 1204], [200, 1229], [0, 1238]], 'measured', 'the inner edge of the windshield’s black print: body/press-front.jpg through its fitted camera, ± 6 at the sides and corners, ± 25 below, where hood and wipers are in the way. A photo from inside agrees within 5')
# Beside the camera's field, below the band: fine dots against glare, seen from inside in two cars, this one among them.
DOTS = size([[46, 606], [90, 586], [142, 567], [189, 552], [222, 545], [216, 558], [204, 570], [186, 578], [150, 596], [95, 618], [46, 634]], 'measured', 'the field of dots beside the inner mirror: one fitted photo, ± 15')
# The small window before the door: its black print leaves a triangle with round corners.
TIP_CLEAR = size([[1957, 1161], [1965, 1151], [1963, 1129], [1961, 1103], [1957, 1077], [1948, 1054], [1930, 1040], [1900, 1036], [1850, 1032], [1800, 1027], [1787, 1030], [1786, 1040], [1795, 1057], [1812, 1078], [1849, 1104], [1907, 1138], [1942, 1159]], 'measured', 'the clear part of the small front window: body/wm-2016 through its fitted camera, ± 6')


def heater(geo, clear, both):
    """
    The rear window's twelve printed wires, a bar at each end of them under the black print, and the thin line across them on the car's right.
    The lowest wire goes over the hump that the wiper's shaft needs, and the one above ends in it, as a photo of a bare tailgate shows.
    """
    skin = Both(gate)

    def ribbon(line, wide, mat='wire-brown', lift=-3.75, closed=0.12):
        line = even(np.array(line, float), 12)
        way = np.gradient(line, axis=0)
        way /= np.linalg.norm(way, axis=1, keepdims=True)
        aside = np.stack([-way[:, 1], way[:, 0]], 1) * wide / 2
        rows = [skin(line + aside * k, h)[0] for k, h in ((-1, lift), (1, lift), (1, lift - closed), (-1, lift - closed))]
        loft(geo, mat, [[car(row[i]) for row in rows] for i in range(len(line))])

    # The clear field's side: its widest part, from its upper corner to its lower one.
    side = clear[(clear[:, 0] > 300)]
    side = side[np.argsort(side[:, 1])]
    top, low = PRINT['wires'][0], PRINT['wires'][-1]
    ends = lambda v: np.interp(v, side[:, 1], side[:, 0]) + 14
    arch = np.array(PRINT['arch'])
    hump = (arch[:, 0] - arch[::-1, 0]) / 2, (arch[:, 1] + arch[::-1, 1]) / 2
    hump = np.stack(hump, 1)[::-1]
    for k, v in enumerate(PRINT['wires']):
        if k == 11:
            right = hump[hump[:, 0] > 0][np.argsort(hump[hump[:, 0] > 0][:, 0])]
            half = np.vstack([[[0, hump[:, 1].max()]], right, [[right[-1, 0] + 25, low], [ends(low), low]]])
            ribbon(np.vstack([half[::-1] * [-1, 1], half[1:]]), 0.9)
        elif k == 10:
            for sign in (-1, 1):
                ribbon(np.array([[ends(v), v], [np.interp(v, hump[hump[:, 0] > 0][:, 1][np.argsort(hump[hump[:, 0] > 0][:, 1])], hump[hump[:, 0] > 0][:, 0][np.argsort(hump[hump[:, 0] > 0][:, 1])]), v]]) * [sign, 1], 0.9)
        else:
            ribbon([[-ends(v), v], [ends(v), v]], 0.9)
    for sign in (-1, 1):
        # Under the print from outside, and over it from inside.
        ribbon([[sign * (ends(v) + 2), v] for v in np.linspace(low, top, 20)], 9, lift=-4.3)
    ribbon(PRINT['across'], 0.5)


class Drum:
    """
    A door's window as a piece of a wide drum, so that it slides down in its own curve without leaving its slot. Its axis runs nearly
    along the car. (u, v) are the side skin's, and the nearest drum to the skin within the pane is found here,
    of those that stay at least `CLEAR` and, where one exists, at most `DEEP` mm inside the door's skin on the way down, `deep` mm below the pane's lower edge.
    """

    CLEAR, DEEP = 9, 60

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
    # Its black print, on the inside: a band all around, and a field around the camera with a clear window for it, off two photos of this car.
    side_ = np.array(CLEAR, float)
    field = np.array(CAMERA['field'], float)
    field[0, 1], field[-1, 1] = 580, 622
    clear = np.vstack([side_, side_[::-1][1:-5] * [-1, 1], [[-142, 573]], field])
    line = even(rounded(windshield(), 30, axis=0.0), 14)
    line[[0, -1], 0] = 0
    panel(geo, Both(glass), 'plastic-black', np.vstack([line, line[::-1][1:-1] * [-1, 1]]), holes=[clear, CAMERA['window']], gap=8, edge=0.3, flange=0.2, lift=-6.2, grid=30, corner=6)
    for hand in (1, -1):
        dots = np.array(DOTS, float) * [hand, 1]
        if hand < 0:
            dots[dots[:, 0] == -46, 0] = -125
            dots = dots[~((dots[:, 0] > -100))]
        panel(geo, Both(glass), 'glass-dots', dots, gap=0, edge=0.1, flange=0.1, lift=-6.0, grid=30, corner=8)
    node('windshield', 'glass', car([0, 1240, 940]), geo)

    # The rubber around it, from under the glass to under roof and pillars. It hides the bead of glue that holds the glass, and keeps rain out.
    line = even(rounded(windshield(), 30, axis=0.0), 14)
    line[[0, -1], 0] = 0
    # The pillars stand 20 to 50 mm above the glass, more so toward their feet, and there the rubber climbs up to their edge.
    pillar, sheet = L['pillar-a'][np.argsort(L['pillar-a'][:, 2])], glass(line)[0]
    x, y = (np.interp(line[:, 1], pillar[:, 2], pillar[:, k]) for k in (0, 1))
    rise = np.maximum(0, y - sheet[:, 1] - 4) * np.clip((line[:, 0] - x + 40) / 25, 0, 1)
    rows = []
    for by, deep in ((13, 6.6), (4.2, 6.6), (3.4, 1.2), (-5, 2.2), (-9, 5), (-16, 9), (-16, 14), (13, 14)):
        half = glass(moved_open(line, by), -deep)[0]
        half[:, 1] += rise * np.interp(-by, [3.4, 5, 9], [0, 0.85, 1])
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
    clear = np.array(PRINT['clear'])
    panel(geo, Both(gate), 'plastic-black', both(line), holes=[both(clear), hole_of(WIPER[2] + 6)], gap=0.6, edge=0.3, flange=0.2, lift=-3.7, grid=30, corner=0, step=5)
    heater(geo, clear, both)
    node('rear-window', 'glass-on-tailgate', car([0, 1260, -2080]), geo)
    # The glue that holds it on the tailgate's frame, and keeps rain out.
    line = even(rounded(rear_glass(), 24, axis=0.0), 14)
    line[[0, -1], 0] = 0
    rows = []
    for by, deep in ((29, 4.6), (17, 4.6), (17, 40), (29, 40)):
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
        else:
            panel(geo, ring, 'plastic-black', line, holes=[np.array(TIP_CLEAR, float)], gap=1, edge=0.3, flange=0.2, lift=-8.2, grid=30, corner=4)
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
