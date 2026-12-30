"""
Builds the lamps with their insides, with Blender. Covers are cut from the body's own skin (assemblies/body/shape.py), and what's
behind them was placed by the press photos' fitted cameras. How deep things sit is by eye. Run by blender/make.sh.

Places are [left, up, front] in mm from the ground midway between the axles. The left side is drawn; the right one is its mirror
picture below `lamps-right`, but for the two lowest tail lamp fields, which differ: fog lamp left, reversing lamp right.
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
from shape import *  # noqa: E402, F403
from skin import car, even, inside, moved, panel, rounded  # noqa: E402
import skin as sk  # noqa: E402

# What's built into one lamp.
MEANT = [('headlamp-housing', 'headlamp-'), ('headlamp-housing', 'front-turn-signal'), ('high-stop-lamp', 'spoiler'), ('license-plate-lamps', 'tailgate-garnish')]
BLACK, CHROME = 'plastic-black', 'chrome'
# Reflectors that aren't mirrors, and dark shiny fields.
SATIN, GLOSS = 'aluminum-machined', 'plastic-black-gloss'
FRONT = ((3350, 2150), 0.78947)
REAR = ((3650, 1950), 0.86842)


def pair(name, geo, at_, parent='lamps', both=True):
    mesh = mesh_of(name, geo, car(at_))
    for hand in ('left', 'right') if both else ('left',):
        above = parent if parent != 'lamps' else ('lamps' if hand == 'left' else 'lamps-right')
        node(f'{name}-{hand}', above if parent == 'lamps' else f'{parent}-{hand}', car(at_), mesh=mesh)


def seen_front(points, start=(620, 740, 2020)):
    return pixels('press-front', ring, points, ring.onto([start])[0], *FRONT)


def seen_rear(points, start=(760, 1000, -2000)):
    return pixels('press-r34', ring, points, ring.onto([start])[0], *REAR)


def seen_own(points, start=(700, 800, 1920)):
    """Off a photo of this very car: a cut-out of 1,000 pixels, drawn 900 wide."""
    return pixels('this-car-front', ring, points, ring.onto([start])[0], (1350, 1500), 1 / 0.9)


def cup(geo, mat, center, way, rings, n=32):
    """A bowl or a ring turned around `way`: (radius, how far out along it)."""
    way = np.asarray(way, float) / np.linalg.norm(way)
    a = np.cross([0, 1, 0], way)
    a /= np.linalg.norm(a)
    b = np.cross(way, a)
    rows = [[car(np.asarray(center) + way * h + a * r * math.cos(t) + b * r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)] for r, h in rings]
    return loft(geo, mat, rows, caps=(rings[0][0] < 3, rings[-1][0] < 3))


def along(line, lift, wide, high, geo, mat):
    """A bar that follows a line on the skin, `lift` from it."""
    p, n, a, b = ring(line)
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    side_ = np.cross(n, d)
    return loft(geo, mat, [[car(p[i] + side_[i] * wide / 2 * math.cos(t) + n[i] * (lift + high / 2 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 12, endpoint=False)] for i in range(len(p))])


# ---------------------------------------------------------------- Front

PROJECTOR = size([686, 800, 1935], 'measured', 'round lens of the headlamp')


def headlamp():
    outline = sk.join(on('lamp-upper'), on('lamp-lower'), on('lamp-back'))
    geo = Geo()
    panel(geo, ring, 'lamp-clear', outline, gap=5, edge=1.4, flange=10, grid=14, corner=2)
    pair('headlamp-cover', geo, [700, 800, 1900])
    # The dark housing, which follows the cover 60 mm behind it, and its rim.
    geo = Geo()
    panel(geo, ring, BLACK, outline, gap=9, edge=1, flange=3, lift=-62, grid=26, corner=2)
    rim = even(outline, 9, True)
    loops = [moved(ring, rim, by) for by in (4.6, 9, 9.6)]
    p = [ring(l, h)[0] for l, h in zip(loops, (-5, -8, -62))]
    n = len(rim)
    geo.add([car(q) for one in p for q in one], [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(2) for i in range(n)], BLACK)
    pair('headlamp-housing', geo, [700, 800, 1900])
    # The lens in its two rings. It looks straight ahead, and a bit out.
    geo = Geo()
    spot = seen_front([[1497, 647]])
    c = ring(spot, -24)[0][0]
    way = np.array([0.10, 0.02, 1.0])
    # A clear thing behind a clear cover isn't drawn (see materials/CLAUDE.md), so the lens is shiny black, as it looks when it's off.
    cup(geo, BLACK, c, way, [(33, -16), (32.5, -8), (29, 1), (22, 8), (12, 12.5), (1, 14)])
    cup(geo, BLACK, c, way, [(1, -30), (30, -28), (33.5, -16)])
    cup(geo, CHROME, c, way, [(33.8, -20), (34.5, 6), (38, 11), (45, 9), (48, 2), (48, -24)])
    cup(geo, BLACK, c, way, [(48, -24), (49, 2), (53, 4), (56, -4), (57, -26)])
    pair('headlamp-projector', geo, c)
    # The light guide along the upper edge: the daytime running light.
    up = on('lamp-upper')
    geo = Geo()
    line = even(moved(ring, up[2:-2], 0), 14)
    way_in = np.array([[0.35, -1.0]]) / np.hypot(0.35, 1)
    guide = np.vstack([line[3:-6] + way_in * 21])
    guide = guide[inside(np.asarray(outline), guide)]
    along(guide, -17, 15, 8, geo, 'label-white')
    tail_ = seen_front([[1075, 745], [1100, 765], [1130, 800], [1165, 822]])
    along(even(tail_, 8), -17, 9, 7, geo, 'label-white')
    pair('headlamp-light-guide', geo, [600, 790, 2000])
    # The bright shell under the lens, and the turn signal's ribbed reflector with its bulb.
    geo = Geo()
    off = np.array([850, 397])
    field = lambda points: seen_own(np.array(points, float) - off)
    # The bright bowl beside the lens, the band above it, the chrome sweep, and the ribbed field behind that.
    for mat, lift, points in (
        (SATIN, -40, [[1090, 665], [1180, 628], [1222, 606], [1216, 684], [1255, 706], [1300, 712], [1190, 708], [1130, 694]]),
        (SATIN, -34, [[1262, 578], [1440, 482], [1556, 456], [1536, 494], [1400, 534], [1340, 566]]),
        (CHROME, -24, [[1306, 712], [1352, 664], [1378, 600], [1412, 556], [1520, 506], [1508, 524], [1428, 578], [1404, 640], [1348, 706]]),
        (SATIN, -34, [[1356, 706], [1410, 642], [1434, 584], [1506, 530], [1476, 604], [1440, 678]]),
    ):
        panel(geo, ring, mat, field(points), gap=0, edge=1, flange=14, lift=lift, grid=12, step=6, corner=3)
    ribs = field([[1434, 590], [1476, 604]]), field([[1362, 700], [1436, 676]])
    for t in np.linspace(0.05, 0.95, 12):
        a, b = ((1 - t) * ribs[0][k] + t * ribs[1][k] for k in (0, 1))
        along(np.linspace(a, b, 5), -33, 2.4, 3, geo, SATIN)
    pair('headlamp-reflector', geo, [740, 790, 1900])
    geo = Geo()
    turn = seen_front([[1140, 765], [1300, 705], [1330, 712], [1430, 778], [1420, 802], [1215, 832], [1190, 828]])
    low, high = turn.min(0), turn.max(0)
    for k, u in enumerate(np.linspace(low[0], high[0], 12)[1:-1]):
        run = np.array([[u, v] for v in np.linspace(low[1], high[1], 24)])
        run = run[inside(turn, run)]
        if len(run) > 3:
            along(run, -34 - 6 * (k % 2), 11, 12, geo, SATIN)
    b = ring(turn.mean(0)[None], -26)[0][0]
    cup(geo, 'plastic-orange', b, [0.1, 0, 1], [(1, 8), (4, 6), (5, 0), (5, -12)])
    pair('front-turn-signal', geo, b)


def low_lamps():
    fog = np.array([533.0, 359.0])
    p, n, *_ = mask(fog[None])
    c, way = p[0], np.array([0.12, 0, 1.0])
    geo = Geo()
    cup(geo, BLACK, c, way, [(51, -6), (49, -20), (44, -26), (39, -26)])
    cup(geo, CHROME, c, way, [(38.5, -18), (36, -34), (24, -48), (8, -54), (1, -55)])
    cup(geo, CHROME, c, way, [(1, -20), (9, -22), (10, -30)])
    for k in range(9):
        x = -30 + 7.5 * k
        r = math.sqrt(max(0, 35**2 - x * x))
        loft(geo, CHROME, [[car(c + np.array([x + dx, y, z])) for dx, z in ((-1, -30), (1, -30), (1, -44), (-1, -44))] for y in (-r * 0.8, r * 0.8)])
    pair('front-fog-lamp-inside', geo, c)
    geo = Geo()
    cup(geo, 'lamp-clear', c, way, [(1, -10.5), (14, -11), (28, -13), (37, -16), (39, -19), (39, -26)])
    pair('front-fog-lamp', geo, c)
    # Running light in the slot's lower end: a frosted block behind a clear strip.
    out, inn = on('drl-outer'), on('drl-inner', back=True)
    foot = [out[-1] - [4, 7], inn[0] + [4, -7]]
    outline = sk.join(out, foot, inn)
    geo = Geo()
    panel(geo, ring, 'lamp-clear', outline, gap=5, edge=1.4, flange=20, lift=-3, grid=14, step=7, corner=8)
    pair('daytime-lamp-cover', geo, [835, 380, 1985])
    geo = Geo()
    # This car's is one frosted block, where dearer ones have four bright dots.
    panel(geo, ring, 'label-white', outline, gap=9, edge=2, flange=12, lift=-9, grid=12, step=7, corner=8)
    pair('daytime-lamp', geo, [830, 380, 1975])


# ---------------------------------------------------------------- Rear


def tail_lamp():
    inner = ring.onto(L['taillamp-inner'])
    outline = sk.join(on('taillamp-front'), on('taillamp-bottom'), inner)
    # Beside the rear window the tailgate's skin and this one touch: the cover stays off it.
    near = np.min(((outline[:, None] - inner[None]) ** 2).sum(2), 1) < 4
    outline[near, 0] -= 7 * np.clip((outline[near, 1] - 1040) / 60, 0, 1)
    outline = rounded(outline, 6)
    # The black seal around it, in the gap to the paint.
    geo = Geo()
    seal = even(outline, 9, True)
    loops = [ring(moved(ring, seal, by), h)[0] for by, h in ((-2.2, -7), (-2.0, -0.6), (2.6, -0.4), (3.0, -7))]
    n = len(seal)
    geo.add([car(q) for one in loops for q in one], [f for k in range(3) for i in range(n) for f in [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i)]], 'rubber')
    seal_geo = geo
    # Every field ends where the photo shows its edge. Together they cover the lamp.
    cut_y = lambda uv: uv[:, 1]
    split = seen_rear([[100, 770], [300, 772], [488, 778]])
    line = np.poly1d(np.polyfit(split[:, 0], split[:, 1], 1))
    dense = even(outline, 6, True)
    above = dense[:, 1] > line(dense[:, 0])

    def part(keep):
        """The piece of the lamp on one side of the split."""
        n = len(dense)
        first = next(i for i in range(n) if keep[i] and not keep[i - 1])
        run = []
        for i in range(n):
            j = (first + i) % n
            if not keep[j]:
                break
            run.append(dense[j])
        return np.array(run)

    red, clear = part(above), part(~above)
    geo = Geo()
    panel(geo, ring, 'lamp-red', red, gap=4.4, edge=1.6, flange=6, grid=13, step=7, corner=2)
    pair('tail-lamp-red-cover', geo, [770, 1100, -1990])
    patch = seen_rear([[165, 805], [225, 803], [262, 815], [275, 845], [282, 910], [215, 910]])
    last = seen_rear([[365, 918], [505, 912], [519, 1040], [508, 1060], [390, 1052], [368, 1035]])
    geo = Geo()
    # The red fields are red themselves, and not red things behind a clear cover.
    panel(geo, ring, 'lamp-clear', clear, holes=[patch, last], gap=0.6, edge=1.2, flange=6, grid=13, step=7, corner=2)
    panel(geo, ring, 'lamp-red', patch, gap=0.6, edge=1.2, flange=10, grid=12, step=6, corner=3)
    pair('tail-lamp-clear-cover', geo, [770, 940, -2030])
    geo = Geo()
    panel(geo, ring, CHROME, clear, gap=22, edge=1, flange=2, lift=-30, grid=24, corner=2)
    panel(geo, ring, BLACK, red, gap=26, edge=1, flange=2, lift=-40, grid=24, corner=2)
    # Three light bars: the tail light.
    for v, h in ((570, 26), (650, 22), (715, 26)):
        row = seen_rear([[130 + (740 - v) * 0.95, v + 8], [320, v], [470 - (740 - v) * 0.12, v + 4]])
        row = even(row, 12)
        row = row[inside(moved(ring, even(outline, 14, True), 12), row)]
        along(row, -16, h * 0.72, 9, geo, 'label-red')
    turn = seen_rear([[362, 790], [488, 788], [500, 905], [362, 908]])
    low, high = turn.min(0), turn.max(0)
    for v in np.linspace(low[1], high[1], 9)[1:-1]:
        run = np.array([[u, v] for u in np.linspace(low[0], high[0], 20)])
        run = run[inside(turn, run)]
        if len(run) > 3:
            along(run, -30, 9, 9, geo, CHROME)
    geo.put(seal_geo, Matrix.Identity(4))
    pair('tail-lamp-inside', geo, [770, 1000, -2000])
    geo = Geo()
    panel(geo, ring, 'lamp-red', last, gap=0.6, edge=1.2, flange=10, grid=12, step=7, corner=6)
    node('rear-fog-lamp', 'lamps', car([730, 880, -2100]), geo)
    geo = Geo()
    panel(geo, ring, 'lamp-clear', last, gap=0.6, edge=1.2, flange=10, grid=12, step=7, corner=6)
    for u in np.linspace(last.min(0)[0], last.max(0)[0], 8)[1:-1]:
        run = np.array([[u, v] for v in np.linspace(last.min(0)[1], last.max(0)[1], 16)])
        run = run[inside(last, run)]
        if len(run) > 3:
            along(run, -28, 9, 8, geo, CHROME)
    node('reversing-lamp', 'lamps-right', car([730, 880, -2100]), geo)
    geo = Geo()
    a, b = on('reflector-outer')[0], on('reflector-outer')[-1]
    panel(geo, ring, 'lamp-red', np.array([a, b, b + [22, 0], a + [22, 0]]), gap=0, edge=1.5, flange=5, lift=-4, grid=12, step=8, corner=3)
    pair('rear-reflector', geo, [790, 543, -2190])


def rest(hinge):
    p = car(hinge['tailgate'])
    node('lamps-on-tailgate', 'lamps', p)
    geo = Geo()
    # Under the spoiler's lip, 285 wide at its top and leaning in: clear, with a row of lights behind, as in this car's photos.
    y, z = 1451, -2086
    row = lambda half, h, d: [car([x, y + h, z + d + 7 * (x / 143) ** 2]) for x in np.linspace(-half, half, 24)]
    face = [row(143, 9.5, -12.5), row(137, -9, 5)]
    back = [row(143, 9.5, 2), row(137, -9, 14)]
    loft(geo, 'lamp-clear', [[face[0][i], face[1][i], back[1][i], back[0][i]] for i in range(24)])
    for x in np.linspace(-112, 112, 9):
        c = car([x, y + 1, z + 3 + 7 * (x / 143) ** 2])
        box(geo, CHROME, c.x - 5, c.x + 3, c.y - 10, c.y + 10, c.z - 5, c.z + 5, 1)
    node('high-stop-lamp', 'lamps-on-tailgate', car([0, y, z]), geo)
    geo = Geo()
    for x in (-150, 150):
        g, n, *_ = gate(np.array([[abs(x), 936]]))
        place = car([x, 930, g[0][2] - 4])
        box(geo, 'lamp-clear', place.x - 10, place.x + 8, place.y - 22, place.y + 22, place.z - 5, place.z + 5, 2)
    node('license-plate-lamps', 'lamps-on-tailgate', car([0, 930, -2240]), geo)
    p = car(hinge['mirror'])
    for hand in ('left', 'right'):
        node(f'lamps-on-mirror-{hand}', 'lamps' if hand == 'left' else 'lamps-right', p)
    geo = Geo()
    rows = []
    for t in np.linspace(0, 1, 16):
        c = np.array([952 + 122 * t, 1016 + 18 * t + 6 * t * t, 936 - 14 * t - 30 * t**3])
        h = 5 + 6 * math.sin(math.pi * min(1, 0.12 + t * 0.8))
        rows.append([car(c + [0, h * math.sin(a), 8 * math.cos(a)]) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)])
    loft(geo, 'lamp-clear', rows)
    loft(geo, 'plastic-orange', [[car(np.array([965 + 100 * t, 1018 + 18 * t, 931 - 14 * t - 28 * t**3]) + [0, 2.5 * math.sin(a), 2.5 * math.cos(a)]) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)] for t in np.linspace(0, 1, 12)])
    pair('mirror-turn-signal', geo, [1010, 1025, 925], parent='lamps-on-mirror')


def build():
    begin((0, 0, 0))
    from importlib import util

    spec = util.spec_from_file_location('body_build', os.path.join(FOLDER, '../body/build.py'))
    body = util.module_from_spec(spec)
    spec.loader.exec_module(body)
    node('lamps', **FROM)
    node('lamps-right').scale = (-1, 1, 1)
    headlamp()
    low_lamps()
    tail_lamp()
    rest(body.HINGE)


if __name__ == '__main__':
    build()
    finish(os.path.join(FOLDER, 'lamps.glb'))
