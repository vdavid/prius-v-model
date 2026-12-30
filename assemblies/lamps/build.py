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
    panel(geo, ring, GLOSS, outline, gap=9, edge=1, flange=3, lift=-62, grid=26, corner=2)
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
    cup(geo, GLOSS, c, way, [(33, -16), (32.5, -8), (29, 1), (22, 8), (12, 12.5), (1, 14)])
    cup(geo, BLACK, c, way, [(1, -30), (30, -28), (33.5, -16)])
    cup(geo, BLACK, c, way, [(33.8, -20), (34.5, 6), (36, 9), (37, 9)])
    cup(geo, SATIN, c, way, [(37, 9), (39, 13), (43, 14), (47, 11), (49, 4), (51, -30)])
    pair('headlamp-projector', geo, c)
    # The rest is off a photo of this very car, in the pixels of a cut-out from (1350, 1300), drawn 900 wide.
    mine = lambda points: pixels('this-car-front', ring, points, ring.onto([[700, 800, 1920]])[0], (1350, 1300), 1000 / 900)
    # The light guide along the upper edge, and around the inner corner: the daytime running light. Off, it's gray.
    geo = Geo()
    along(even(mine([(88, 467), (150, 462), (205, 453), (250, 434), (330, 388), (430, 330), (520, 288), (606, 260)]), 8), -17, 9, 7, geo, 'lamp-frosted')
    along(even(mine([(86, 470), (102, 492), (124, 512), (152, 524)]), 8), -17, 8, 7, geo, 'lamp-frosted')
    pair('headlamp-light-guide', geo, [600, 790, 2000])
    geo = Geo()
    for mat, lift, points in (
        # The bright band above the lens, the chrome sweep beside it, and the mirror behind that.
        (CHROME, -30, [(378, 386), (440, 350), (500, 322), (560, 302), (622, 274), (690, 252), (738, 250), (728, 272), (700, 290), (640, 312), (560, 346), (490, 366), (430, 378)]),
        (CHROME, -22, [(492, 508), (520, 474), (536, 436), (545, 396), (560, 372), (610, 348), (706, 294), (700, 312), (628, 352), (584, 380), (566, 410), (556, 448), (534, 488), (512, 508)]),
        (CHROME, -40, [(520, 506), (545, 486), (566, 446), (578, 412), (600, 380), (690, 326), (668, 364), (618, 384), (598, 412), (586, 448), (560, 492)]),
        # The bowl in front of the lens, whose fine grooves run down.
        ('aluminum-cast', -38, [(260, 462), (320, 446), (386, 432), (392, 462), (408, 488), (440, 504), (400, 514), (340, 516), (300, 498)]),
        (CHROME, -20, [(256, 462), (268, 464), (302, 494), (344, 510), (400, 508), (452, 500), (470, 508), (400, 522), (336, 522), (290, 502)]),
        # The dotted field in the outer corner.
        ('wheel-gray', -36, [(556, 498), (584, 460), (600, 420), (618, 392), (664, 372), (650, 414), (628, 480)]),
    ):
        panel(geo, ring, mat, mine(points), gap=0, edge=1, flange=14, lift=lift, grid=12, step=6, corner=3)
    # Its dots, and the grooves.
    dots = mine([(556, 498), (584, 460), (600, 420), (618, 392), (664, 372), (650, 414), (628, 480)])
    low, high = dots.min(0), dots.max(0)
    for u in np.arange(low[0], high[0], 4.2):
        for k, v in enumerate(np.arange(low[1], high[1], 4.2)):
            q = np.array([[u + (k % 2) * 2.1, v]])
            if inside(dots, q)[0]:
                c = ring(q, -35.4)[0][0]
                sphere = [[car(c + ring(q)[1][0] * h + np.array([0, math.sin(a), -math.cos(a)]) * r) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)] for r, h in ((1.7, 0), (1.1, 0.9))]
                loft(geo, 'aluminum-cast', sphere)
    bowl = mine([(260, 462), (320, 446), (386, 432), (392, 462), (408, 488), (440, 504), (400, 514), (340, 516), (300, 498)])
    low, high = bowl.min(0), bowl.max(0)
    for u in np.arange(low[0] + 2, high[0], 4.5):
        run = np.array([[u, v] for v in np.linspace(low[1], high[1], 30)])
        run = run[inside(bowl, run)]
        if len(run) > 3:
            along(run, -37.6, 2.6, 2.2, geo, 'aluminum-cast')
    pair('headlamp-reflector', geo, [740, 790, 1900])
    # The turn signal: a mirror of small pyramids. Its bulb sits deep, and hardly shows.
    geo = Geo()
    turn = mine([(160, 487), (205, 474), (250, 464), (280, 486), (292, 506), (284, 520), (240, 520), (192, 516)])
    panel(geo, ring, CHROME, turn, gap=0, edge=1, flange=12, lift=-42, grid=12, step=6, corner=3)
    low, high = turn.min(0), turn.max(0)
    for u in np.arange(low[0], high[0], 8.0):
        for v in np.arange(low[1], high[1], 6.5):
            q = np.array([[u, v]])
            if inside(turn, q)[0] and sk.edge_far(turn, q)[0] > 3:
                p, n, a, b = ring(q)
                a, b, c = a[0] / np.linalg.norm(a[0]), b[0] / np.linalg.norm(b[0]), p[0] - n[0] * 41.5
                loft(geo, CHROME, [[car(c + a * x * 3.8 * k + b * y * 3.0 * k + n[0] * h) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k, h in ((1, 0), (0.12, 3.4))])
    b = ring(turn.mean(0)[None], -46)[0][0]
    cup(geo, 'plastic-orange', b, [0.1, 0, 1], [(1, 2), (4, 0), (5, -6), (5, -16)])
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
    outline = RUNNING
    geo = Geo()
    panel(geo, ring, 'lamp-clear', outline, gap=5, edge=1.4, flange=20, lift=-3, grid=14, step=7, corner=8)
    pair('daytime-lamp-cover', geo, [835, 380, 1985])
    geo = Geo()
    # This car's is one frosted block, where dearer ones have four bright dots.
    panel(geo, ring, 'lamp-frosted', outline, gap=9, edge=2, flange=12, lift=-9, grid=12, step=7, corner=8)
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


def mirror_face():
    """The mirror housing's skin as assemblies/body draws it: `(x)` gives its outline from below to the front, in a plane across the car."""
    from mathutils.bvhtree import BVHTree
    with np.load(os.path.join(FIT, 'pieces.npz')) as all_:
        p, f = all_['mirror_p'], all_['mirror_f']
        q, g = all_['mirror-rim_p'], all_['mirror-rim_f']
    by = np.array([1076 - p[:, 0].max(), (1139 + 1006 - p[:, 1].max() - p[:, 1].min()) / 2, 934 - p[:, 2].max()])
    tree = BVHTree.FromPolygons([Vector(v) for v in np.vstack([p, q]) + by], [tuple(int(i) for i in t) for t in np.vstack([f, g + len(p)])])

    def at(x):
        hits = []
        for a in np.radians(np.linspace(-80, 0, 60)):
            way = Vector((0, math.sin(a), math.cos(a)))
            hit = tree.ray_cast(Vector((x, 1072, 830)) + way * 200, -way)[0]
            if hit:
                hits.append(np.array(hit))
        low = min(range(len(hits)), key=lambda k: hits[k][1])
        return hits[low:]

    return at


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
    # In the housing's lower front edge, as this car's photo from the front has it: a point at its inner end, and an upper edge that rises to the tip.
    face = mirror_face()
    for mat, out_, in_, slim in (('lamp-clear', 2.6, -7, 0), ('lamp-frosted', 1.2, -5, 3)):
        rows = []
        for x in np.linspace(928 + 3 * slim, 1064 - slim, 26):
            line = face(x)
            high = min(line[0][1] + 1.5 * (x - 926), max(line[0][1] + 13, 1033 + 15 * (x - 945) / 129)) - slim
            ups = np.maximum.accumulate([p[1] for p in line]) + np.arange(len(line)) * 1e-6
            top = np.array([np.interp(max(high, ups[1]), ups, [p[k] for p in line]) for k in range(3)])
            line = np.array([p for p in line if p[1] < top[1] - 0.3][: len(line) - 1] + [top])
            along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
            line = np.stack([np.interp(np.linspace(slim / 2, max(along[-1], slim / 2 + 1), 9), along, line[:, k]) for k in range(3)], 1)
            away = line - [x, 1072, 830]
            away /= np.linalg.norm(away, axis=1)[:, None]
            rows.append([car(p) for p in [*(line + away * out_), *(line + away * in_)[::-1]]])
        loft(geo, mat, rows)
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
