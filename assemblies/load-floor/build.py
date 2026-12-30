"""
Builds what the seats stand on and fold level with, with Blender: carpet, deck boards, the tray below them, the trim beside the load space,
hooks, sill plate, and the stowed cover. Run by blender/make.sh. Sources: docs/measurements/seats.md. Places are [left, up, front] in the car's mm.
"""
import math
import os
import sys

sys.dont_write_bytecode = True
FOLDER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(FOLDER, '../body'))
sys.path.insert(0, os.path.join(FOLDER, '../../blender'))
from kit import *  # noqa: E402, F403
from seats import *  # noqa: E402, F403
import shape  # noqa: E402

G = ROWS['floor']
TOP, TAIL, LOW, HIGH = G['top'], G['tail'], G['carpet'], G['rear_carpet']
ARCH, WIDEST = G['between_arches'] / 2, G['widest'] / 2
FRONT = -1764  # where the deck board begins
MEANT = []


def wall(y, z, deep):
    return float(shape.ring(shape.at(z, y)[None], -deep)[0][0][0])


def flat(geo, mat, outline, top, thick, bevel=1.5):
    """A board: its outline as (left, front), its upper face at `top`."""
    slab(geo, mat, outline, thick, frame(C(0, top - thick / 2, 0), C(1, 0, 0), C(0, 0, 1)), bevel=bevel)


def carpet():
    geo = Geo()
    # In front, up the step before the second row, and back to the third row's frame. In the middle it goes over the body's tunnel.
    rows = [(1000, LOW + 150, 482), (900, LOW + 40, 428), (800, LOW - 2, 425), (560, LOW - 2, 418), (474, LOW - 2, 413), (442, LOW - 2, LOW - 2), (-376, LOW - 2, LOW - 2), (-382, HIGH - 14, HIGH - 14), (-396, HIGH, HIGH), (-1000, HIGH, HIGH), (-1024, HIGH, HIGH), (-1160, HIGH, HIGH)]
    sheets = []
    for z, y, middle in rows:
        half = 690 if z > -1010 else 555
        middle = max(middle, y)
        line = [(half, y), (244, y), (228, middle), (-228, middle), (-244, y), (-half, y)]
        sheets.append([C(a, b, z) for a, b in line] + [C(a, b - 5, z) for a, b in line[::-1]])
    loft(geo, CARPET, sheets)
    node('cabin-carpet', 'load-floor', C(0, LOW, 0), geo)


def boards():
    geo = Geo()
    flat(geo, CARPET, rect(-478, 478, TAIL + 12, FRONT, 10), TOP, 16)
    moving('deck-board', 'load-floor', (0, TOP - 14, FRONT - 4), geo)
    geo = Geo()
    flat(geo, CARPET, fillet([(482, FRONT - 26), (482, TAIL + 12), (546, TAIL + 12), (552, -2076), (690, -2066), (774, -2044), (776, -1994), (584, -1945), (572, -1820)], [6, 6, 10, 10, 16, 16, 16, 16, 30]), TOP, 14)
    node('deck-side-board-left', 'load-floor', C(600, TOP, -1950), geo)
    mirrored('mirror-deck-side-board', bpy.data.objects['deck-side-board-left'], ('left', 'right'), 'load-floor')


def tub(geo, mat, x0, x1, z0, z1, low, high, lean=18, wall_=3, rim=14, hole=None):
    """An open box with walls that lean out, and a rim."""
    ring_ = lambda d, y, r: [C(p.x, y, p.y) for p in rect(x0 - d, x1 + d, z0 - d, z1 + d, r, 5)]
    rows = [ring_(rim, high - 2, 34), ring_(rim, high, 34), ring_(0, high, 26), ring_(-lean, low + wall_, 22), ring_(-lean, low, 22), ring_(-wall_, high - 4, 26)]
    # Its floor closes the inside, and its underside the outside.
    n = len(rows[0])
    verts = [v for row in rows for v in row]
    order = [0, 1, 2, 3]
    faces = [(a * n + k, a * n + (k + 1) % n, b * n + (k + 1) % n, b * n + k) for a, b in zip(order, order[1:]) for k in range(n)]
    if hole:
        inner_ = [C(p.x, low + wall_, p.y) for p in rect(*hole, 22, 5)]
        faces += [(3 * n + k, 3 * n + (k + 1) % n, len(verts) + (k + 1) % n, len(verts) + k) for k in range(n)]
        verts += inner_
    else:
        faces += [tuple(3 * n + k for k in range(n))]
    geo.add(verts, faces, mat, sharp=40)


def trays():
    geo = Geo()
    # 345 deep from the load floor's upper face, less the body's floor, which is a guess. Wide on top, narrow where it goes deep.
    size(345, 'published', 'tray under the load floor')
    tub(geo, PLASTIC, -400, 400, TAIL + 42, FRONT - 22, 454, TOP - 95, hole=(-262, 262, TAIL + 74, FRONT - 52))
    tub(geo, PLASTIC, -262, 262, TAIL + 74, FRONT - 52, TOP - G['tray'] + 9, 457, 8, rim=0)
    node('deck-tray', 'load-floor', C(0, TOP - 95, -1940), geo)
    geo = Geo()
    tub(geo, PLASTIC, -640, -470, -2042, -1978, 600, TOP - 24, 12)
    node('deck-side-box', 'load-floor', C(-555, 690, -2010), geo)


def inner(z):
    """How far from the middle the side trim is at the load floor's height."""
    line = [(TAIL, 554), (-2086, 562), (-2074, 700), (-2050, WIDEST), (-1990, WIDEST), (-1955, 600), (-1800, 588), (-1760, ARCH + 1), (-1310, ARCH + 1), (-1292, 560), (-1282, 700)]
    return min(float(np.interp(z, *zip(*line))), wall(TOP, z, 26))


def trims():
    geo = Geo()
    zs = [*np.linspace(TAIL, -1755, 40), *np.linspace(-1730, -1310, 14), -1301, -1292, -1287, -1282]
    rows = []
    for z in zs:
        x, out = inner(z), wall(1000, z, 62)
        low = HIGH if z > -1770 else TOP - 18
        shelf = 915 if z > -1880 else 915 + (-1880 - z) * 0.1
        edge = min(x + 30, out - 12)
        rows.append([(x, low), (x, TOP), (x + 4, shelf - 26), ((x + edge) / 2, shelf - 6), (edge, shelf), (max(edge + 4, out - 14), shelf + 8), (out, shelf + 30), (wall(1090, z, 60), 1090)])
    verts = [C(x, y, z) for z, row in zip(zs, rows) for x, y in row]
    n = len(rows[0])
    geo.add(verts, [(k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i) for k in range(len(zs) - 1) for i in range(n - 1)], PLASTIC, sharp=70)
    # A cup holder on the shelf over the wheel arch, for the third row.
    lathe(geo, 'plastic-black', [(44, 0), (40, 4), (36, 1)], frame(C(ARCH + 84, 920, -1330), C(1, 0, 0), C(0, 0, -1)), 28)
    node('deck-trim-left', 'load-floor', C(ARCH, TOP, -1400), geo)
    mirrored('mirror-deck-trim', bpy.data.objects['deck-trim-left'], ('left', 'right'), 'load-floor')


def small():
    geo = Geo()
    rows = [(TAIL + 8, TOP - 3), (TAIL - 6, TOP + 2), (TAIL - 48, TOP - 2), (TAIL - 62, TOP - 22), (TAIL - 64, TOP - 70)]
    loft(geo, PLASTIC, [[C(x, y, z) for z, y in rows] + [C(x, y - 4, z + 3) for z, y in rows[::-1]] for x in np.linspace(-552, 552, 12)])
    node('tailgate-sill-plate', 'load-floor', C(0, TOP, TAIL - 30), geo)
    for name, at, way in (('cargo-hook-left-rear', (524, TOP + 2, TAIL + 42), 'up'), ('cargo-hook-left-front', (ARCH - 1, 810, -1700), 'side')):
        geo = Geo()
        plate = frame(C(*at), C(0, 0, 1), C(1, 0, 0) if way == 'up' else C(0, 1, 0))
        # Its plate stays, the ring folds down.
        lathe(geo, 'plastic-black', [(21, 0), (21, 2), (18, 4)], frame(C(*at), C(0, 0, 1), C(1, 0, 0)) if way == 'up' else frame(C(*at), C(0, 1, 0), C(0, 0, 1)), 24)
        node(name, 'load-floor', C(*at), geo)
        geo = Geo()
        x, y, z = at
        spot = (lambda a, b: (x + b, y + 7, z + a)) if way == 'up' else (lambda a, b: (x - 7, y - b, z + a))
        bar(geo, 'steel-zinc-plated', [C(*spot(16 * math.cos(t), 16 + 16 * math.sin(t))) for t in np.linspace(-math.pi / 2, 1.5 * math.pi, 17)], 2.6)
        moving(name.replace('hook', 'ring'), name, spot(0, 0), geo)
        mirrored(f'mirror-{name}', bpy.data.objects[name], ('left', 'right'), 'load-floor')
    # The luggage cover, rolled up and put away below the boards, where the manual has it.
    geo = Geo()
    y, z = TOP - 56, TAIL + 74
    tube(geo, PLASTIC, [C(-470, y, z), C(0, y, z), C(470, y, z)], 26, step=200, n=20)
    for hand in (-1, 1):
        block(geo, 'plastic-black', (hand * 484, y, z), (0, 1, 0), (1, 0, 0), (34, 50, 58), 8)
    block(geo, SKIN, (0, y - 2, z + 31), (0, 1, 0), (1, 0, 0), (900, 10, 34), 2)
    node('luggage-cover', 'load-floor', C(0, y, z), geo)


def build():
    begin((0, 0, 0))
    node('load-floor')
    carpet()
    boards()
    trays()
    trims()
    small()


if __name__ == '__main__':
    build()
    finish(os.path.join(FOLDER, 'load-floor.glb'))
