"""
Builds the center console with Blender: both sides, the top with its cup holder and mode keys, the bin with its padded lid, the rear end with
the second cup holder, and the covers beside the tunnel. Run by blender/make.sh. Places are [left, up, front] in the car's mm. The top was
read off Toyota UK's photos (assemblies/dashboard/fit), the rest is by eye, the catalog's drawing, and what the seats leave.
"""
import math
import os
import sys

sys.dont_write_bytecode = True
FOLDER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(FOLDER, '../../blender'))
from kit import *  # noqa: E402, F403
from seats import C, pad  # noqa: E402
from cabin import *  # noqa: E402, F403
from cabin import more  # noqa: E402

ROOT = 'console'
BLACK, SOFT, SILVER, GRAIN, SKIN = 'plastic-black', 'plastic-soft-black', 'plastic-silver', 'plastic-black-grained', 'leather-black'
X = size(-1, 'measured', 'the console’s middle: off three photos −6 ± 15, and the hybrid battery inside leaves no more')
TOP, LID = size((812, 806), 'measured', 'its top around the cup holder, and its lid: ± 20')
FRONT, SPLIT, END, REAR = size((385, 192, -108), 'measured', 'front of its top, front edge of the lid, and rear edge: ± 40') + (size(-337, 'measured', 'its rear end: behind the battery’s ducts, which end at −310'),)
BEHIND = (END + REAR) / 2  # between the lid and the rear end
FLOOR = 426
MEANT = [('console-', 'console-'), ('look-console-', 'console-')]


def side(s, name):
    # Along the car, each from the top edge down to the tunnel. In front it drops below the dashboard, and rises to it again.
    def profile(z):
        t = float(np.interp(z, [REAR, END, SPLIT, 330, 392, 440, 480, 530, 600, 690], [786, 792, 794, 797, 788, 744, 700, 672, 662, 664]))
        w = float(np.interp(z, [REAR, BEHIND, 330, 400, 520, 690], [72, 81, 81, 84, 92, 112]))
        low = float(np.interp(z, [REAR, REAR + 30, 300, 690], [92, 99.5, 101, 118]))
        # It has to get around the hybrid battery, a hand's width below its edge.
        wide = max(w + 5, low - 1.5)
        drop = t - FLOOR
        # Down to the carpet: beside the battery that lies lower than on the tunnel in front of it.
        foot = float(np.interp(z, [-262, -225, 440, 492], [392, 355, 355, FLOOR - 1]))
        return [(X + s * a, y, z) for a, y in ((w - 8, t), (w, t - 7), (w + 5, t - 24), (wide, t - min(92, drop * 0.3)), (wide + 0.6, t - drop * 0.55), (max(low, wide), t - drop * 0.8), (max(low, wide) + 1, FLOOR), (max(low, wide) + 1.5, foot))]
    face = Surf([(z, profile(z)) for z in (REAR, REAR + 30, BEHIND, END, 60, SPLIT, 330, 392, 440, 480, 530, 600, 690)], (s, 0.1, 0), 200)
    L = face.long
    outline = [(REAR + 30, 2), (END, 2), (SPLIT, 2), (392, 2), (440, 2), (480, 2), (530, 2), (600, 2), (686, 2), (686, L - 2), (400, L - 2), (REAR + 33, L - 2), (REAR + 20, L * 0.6), (REAR + 14, L * 0.25)]
    dense = []
    for a, b in zip(outline, outline[1:] + outline[:1]):
        dense += [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in np.linspace(0, 1, max(2, round(abs(b[0] - a[0]) / 30) + 1))[:-1]]
    # The pressed line that sweeps from the front down to the rear.
    sweep = [(REAR + 50, L * 0.86), (20, L * 0.80), (200, L * 0.62), (380, L * 0.46), (560, L * 0.4), (660, L * 0.4), (660, L * 0.92), (300, L * 0.95), (REAR + 50, L * 0.95)]
    geo = panel(Geo(), face, GRAIN, dense, [(sweep, -2.0, 9, 25)], (), 2.2, 2.4, uv=True, corner=7, grid=18)
    # Clips only where the battery leaves room: in front of it, and behind.
    for z, v in ((640, 0.4), (640, 0.7), (REAR + 22, 0.3), (REAR + 22, 0.6)):
        more.clip(geo, BLACK, face.spot(z, L * v, -3) @ Matrix.Rotation(math.pi, 4, 'Y'))
    more.ribs(geo, BLACK, face.spot(630, L * 0.6, -2) @ Matrix.Rotation(math.pi, 4, 'Y'), -30, 30, -40, 40, 5, 4, 2)
    node(f'console-side-{name}', ROOT, C(X + s * 98, 600, 150), more.has(geo), out=[s * 0.22, 0, 0])
    # Round push clips through its side.
    for k, (z, v) in enumerate(((REAR + 24, 0.5), (612, 0.6))):
        at = face.spot(z, L * v, 0.2)
        geo = lathe(Geo(), BLACK, [(11, 0), (11, 1), (8, 2.4), (0.1, 2.8)], at, 28)
        lathe(geo, BLACK, [(3, -14), (4.2, -10), (3.2, -2), (3.2, 0)], at, 12)
        node(f'console-push-clip-{name}-{k + 1}', ROOT, at.translation, more.has(geo, 'clips'), out=[s * 0.3, 0, 0])


def deck():
    """The front of the top: a grained panel with an open pocket and the round cup holder in it, and the silver strip with three keys."""
    level = lambda z, x: TOP - 6 + 24 * max(0, min(1, (z - 200) / 150)) ** 1.6 - max(0, (z - 345) / 45) ** 2 * 26 - 0.0012 * (x - X) ** 2
    face = Surf([(z, [(X + x, level(z, X + x) - (6 if abs(x) > 74 else 0), z) for x in (-81, -76, -60, -30, 0, 30, 60, 76, 81)]) for z in (186, 220, 260, 300, 330, 355, 375, 392)], (0, 1, -0.2), 160)
    x_ = lambda l: [(z, face.find(z, x, 0)) for x, z in l]
    dense = lambda l: [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(l, l[1:] + l[:1]) for t in np.linspace(0, 1, max(2, round(math.dist(a, b) / 14) + 1))[:-1]]
    out = [(X - 80, 192), (X + 80, 192), (X + 79, 330), (X + 66, 380), (X + 30, 390), (X - 40, 390), (X - 66, 380), (X - 79, 330)]
    ring = (-27, 252)
    # A keyhole: the cup's circle, open to the pocket in front.
    hole = [(ring[0] + 41 * math.cos(t), ring[1] + 41 * math.sin(t)) for t in np.linspace(math.radians(135), math.radians(405), 22)] + [(ring[0] + 36, 318), (ring[0] + 28, 345), (ring[0] - 28, 345), (ring[0] - 36, 318)]
    strip = [(X + 78, 200), (X + 30, 197), (X + 25, 206), (X + 28, 300), (X + 33, 352), (X + 48, 372), (X + 62, 372), (X + 77, 326)]
    geo = panel(Geo(), face, SOFT, x_(dense(out)), [(x_(dense(strip)), 1.5, 1.5, 4)], [x_(dense(hole))], 3, 4, uv=True, corner=9, clips=6, letters='>ABS<', grid=10, step=7)
    cup = [[C(x + (ring[0] - x) * k, y, z + (ring[1] - z) * k) for x, z in dense(hole)] for y, k in ((TOP - 2, 0), (TOP - 40, 0.02), (TOP - 78, 0.08), (TOP - 80, 0.1))]
    inner = [[p + (C(ring[0], p.z, ring[1]) - p).normalized() * 2 + Vector((0, 0, 2)) for p in row] for row in cup[::-1]]
    loft(geo, BLACK, inner + cup[::-1][:0] + cup[:0], (True, False))
    loft(geo, BLACK, cup, (False, True))
    node('console-top', ROOT, C(X, TOP, 290), more.has(geo), out=[0, 0.16, 0.05])
    circle_ = [C(ring[0] + 43 * math.cos(t), face(np.array([[ring[1] + 43 * math.sin(t), face.find(ring[1] + 43 * math.sin(t), ring[0] + 43 * math.cos(t), 0)]]))[0][0][1] + 1.6, ring[1] + 43 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 49)]
    path = more.along(circle_, 4)
    geo = loft(Geo(), 'chrome', [[p + a * 4 * math.cos(q) + b * 2.6 * math.sin(q) for q in np.linspace(0, 2 * math.pi, 10, endpoint=False)] for p, a, b, *_ in path])
    node('console-cup-ring-front', ROOT, C(ring[0], TOP, ring[1]), more.has(geo, 'molding'), out=[0, 0.24, 0.05])
    keys = [(48, 303), (48, 220)]
    slot = [(X + 45 - 0, 304), (X + 65, 304), (X + 65, 217), (X + 45, 217)]
    geo = panel(Geo(), face, SILVER, x_(dense(strip)), (), [x_(dense(slot))], 2.2, 2, uv=True, corner=4, clips=2, letters='>ABS<', grid=9, step=6)
    text(geo, face.spot(209, face.find(209, X + 55, 0), 0.1, up=(0, 0, 1)), 'MODE', 5, BLACK)
    node('console-mode-panel', ROOT, C(X + 54, TOP, 280), more.has(geo), out=[0.06, 0.24, 0.05])
    geo = Geo()
    prism(geo, BLACK, face.spot(261, face.find(261, X + 55, 0), -4, up=(0, 0, 1)), -9.6, 9.6, -43, 43, -26, -2, 1)
    at = face.spot(261, face.find(261, X + 55, 0), -30, up=(0, 0, 1))
    more.plug(geo, at.translation, C(0, -1, 0), C(1, 0, 0), 14, 10, 16, 'plastic-white', 6)
    more.clip(geo, BLACK, at @ Matrix.Translation((0, 43, 14)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'), wide=6)
    node('console-mode-switch', ROOT, C(X + 55, TOP - 10, 261), more.has(geo, 'molding'), out=[0.06, 0.2, 0.05])
    for word, z in (('EV', 289), ('ECO', 263), ('PWR', 237)):
        at = face.spot(z, face.find(z, X + 55, 0), -5, up=(0, 0, 1))
        name = f'console-key-{word.lower()}'
        node('mount-' + name, 'console-mode-switch', at.translation, aim=at.to_3x3() @ Vector((0, 0, 1)))
        node(name, 'mount-' + name, at.translation)
        node('look-' + name, name, at.translation, more.has(button(Geo(), at, 18.4, 24.4, 3.4, 'plastic-gray', 1, word, 5.4), 'molding'))


def lid():
    pivot = (X, 796, END + 3)
    half = 76
    # Leather over foam, a bit higher in its middle, on a molded frame with the latch in front.
    face = Surf([(z, [(X + x, LID - 0.0009 * x * x - (8 if abs(x) > 74 else 0) - (0 if z > END + 30 else (END + 30 - z) * 0.05), z) for x in (-80, -75, -50, 0, 50, 75, 80)]) for z in (END - 6, END + 30, 70, 150, SPLIT + 2)], (0, 1, 0), 120)
    L = face.long
    rim = [(END + 4, 6), (SPLIT - 6, 4), (SPLIT - 6, L - 4), (END + 4, L - 6)]
    dense = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(rim, rim[1:] + rim[:1]) for t in np.linspace(0, 1, 8)[:-1]]
    geo = panel(Geo(), face, SKIN, dense, (), (), 9, 7, uv=True, corner=16, grid=16)
    box(geo, GRAIN, -(SPLIT - 9), -(END + 6), -(X + half - 5), -(X - half + 5), LID - 27, LID - 15, 3)
    here = more.facing(C(X, LID - 27, 70), C(0, -1, 0), C(1, 0, 0))
    more.ribs(geo, BLACK, here, -55, 55, -100, 90, 3, 6, 3)
    more.raised(geo, BLACK, here @ Matrix.Translation((0, 0, 0.1)), '>PP<', 7)
    prism(geo, BLACK, more.facing(C(X, LID - 20, SPLIT - 9), C(0, 0, 1), C(-1, 0, 0)), -24, 24, -9, 5, -2, 4, 1.5)
    for x in (X - 45, X + 45):
        lathe(geo, BLACK, [(7, -9), (7, 9), (0.1, 9)], more.facing(C(x, 786, END + 3), C(1, 0, 0)), 18)
        box(geo, BLACK, -(END + 16), -(END - 2), -(x + 8), -(x - 8), 782, LID - 16, 1)
    at = C(X, 786, END + 3)
    node('console-lid', ROOT, at, out=[0, 0.24, -0.05])
    node('look-console-lid', 'console-lid', at, more.has(geo, 'molding'))


def bin_():
    geo = Geo()
    inner = [(X - 68, X + 68, END + 12, SPLIT - 10)]
    ring = lambda y, d, r=14: [C(p.x, y, p.y) for p in rect(X - 71 + d, X + 71 - d, END + 10 + d, SPLIT - 6 - d, r, 4)]
    rows = [ring(777, -4), ring(779, -4), ring(779, 3), ring(745, 5), ring(731, 8), ring(727, 14)]
    loft(geo, BLACK, rows, (False, True))
    loft(geo, BLACK, [ring(777, -4), ring(745, 2), ring(729, 5), ring(724.5, 10)], (False, True))
    # It's shallow, since it stands on the lid of the hybrid battery: a photo of a cut-open console shows that.
    more.raised(geo, BLACK, more.facing(C(X, 752, SPLIT - 11), C(0, 0, 1)), '>PP<', 8)
    node('console-bin', ROOT, C(X, 750, 60), more.has(geo, 'molding'), out=[0, 0.08, 0])
    geo = slab(Geo(), 'rubber', rect(X - 56, X + 56, END + 28, SPLIT - 24, 10), 2.2, frame(C(0, 728.6, 0), C(1, 0, 0), C(0, 0, 1)))
    node('console-bin-mat', ROOT, C(X, 729, 60), more.has(geo, 'molding'), out=[0, 0.16, 0])
    # The frame between bin and top, and the support below the front.
    geo = Geo()
    loft(geo, BLACK, [[C(X + x, y, z) for y, z in ((786, SPLIT - 6), (790, SPLIT + 2), (786, SPLIT + 40), (780, SPLIT + 40), (778, SPLIT))] for x in np.linspace(-74, 74, 6)])
    for s in (1, -1):
        loft(geo, BLACK, [[C(X + s * (74 + a), y, z) for a, y in ((-6, 783), (0, 783), (0, 778), (-6, 778))] for z in (END, 60, SPLIT)])
        more.clip(geo, BLACK, more.facing(C(X + s * 60, 778, SPLIT + 20), C(0, -1, 0)))
    node('console-frame', ROOT, C(X, 782, SPLIT), more.has(more.raised(geo, BLACK, more.facing(C(X, 779, SPLIT + 24), C(0, -1, 0)), '>ABS<', 6), 'molding'), out=[0, 0.12, 0.02])
    geo = Geo()
    loft(geo, BLACK, [[C(X + x, y, z) for y, z in ((720, 356), (724, 360), (700, 420), (650, 470), (604, 478), (604, 474), (647, 466), (696, 416))] for x in np.linspace(-72, 72, 4)])
    more.ribs(geo, BLACK, more.facing(C(X, 628, 476), C(0, 0, 1), C(-1, 0, 0)), -60, 60, -16, 16, 5, 5, 2)
    for s in (1, -1):
        more.clip(geo, BLACK, more.facing(C(X + s * 72, 640, 460), C(s, 0, 0)))
    # The open tray between the console and the stack, with a wall up to the stack's foot.
    loft(geo, GRAIN, [[C(X + x, y, z) for y, z in ((700, 452), (652, 474), (618, 506), (619, 640), (622, 712), (628, 742), (634, 748), (634, 751), (626, 745), (619, 712), (616, 640), (615, 504), (650, 471), (700, 449))] for x in np.linspace(-84, 84, 6)])
    node('console-support', ROOT, C(X, 640, 420), more.has(more.raised(geo, BLACK, more.facing(C(X, 612, 480), C(0, 0, 1)), '>PP<', 6), 'molding'), out=[0, -0.02, 0.25])


def rear():
    """The end toward the second row: one tall panel that bends over to the top, with a cup holder."""
    line = [(790, END - 2), (793, END - 12), (792, BEHIND), (786, REAR + 26), (768, REAR + 6), (740, REAR - 6), (640, REAR + 2), (520, REAR + 5), (FLOOR + 2, REAR + 6)]
    face = Surf([(x, [(X + x, y - 0.0012 * x * x if k < 5 else y, z + (0.0022 * min(abs(x), 78) ** 2 if k > 3 else 0)) for k, (y, z) in enumerate(line)]) for x in (-96, -78, -60, -30, 0, 30, 60, 78, 96)], (0, 0.6, -1), 200)
    L = face.long
    outline = [(-76, 1), (76, 1), (78, L * 0.36), (90, L * 0.55), (93, L - 2), (-93, L - 2), (-90, L * 0.55), (-78, L * 0.36)]
    dense = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(outline, outline[1:] + outline[:1]) for t in np.linspace(0, 1, 9)[:-1]]
    v0 = face.find(0, REAR + 74, 2)
    hole = [(39 * math.cos(t), v0 + 39 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
    geo = panel(Geo(), face, SOFT, dense, (), [hole], 3, 4, uv=True, corner=10, clips=8, letters='>ABS<', grid=14)
    at = face.spot(0, v0, 0, up=(0, 0, 1))
    revolve(geo, BLACK, [(0, -73), (36, -73), (38, -70), (39, -1), (37.4, -1), (36.4, -68), (34.5, -71), (0, -71)], at, 40)
    node('console-rear', ROOT, C(X, 650, REAR), more.has(geo), out=[0, 0.02, -0.26])
    geo = revolve(Geo(), 'chrome', [(37.4, -4), (37.4, 1.4), (39.5, 3.4), (43, 3.2), (45, 0.8), (45, 0.1), (39.4, 0.1), (39.4, -4)], at, 48)
    node('console-cup-ring-rear', ROOT, at.translation, more.has(geo, 'molding'), out=[0, 0.1, -0.28])


def around():
    """The covers beside the tunnel below the dashboard, brackets, and bolts."""
    for s, name in ((1, 'left'), (-1, 'right')):
        rows = []
        # In front it stands beside the heater box. Toward the console it swings in to the console's side, so that no gap is left at the feet, as in the photos.
        far = ((133, 632), (178, 587), (212, 540), (222, 470), (225, 450))
        near = ((121, 632), (121.5, 587), (122, 521), (124, 470), (126, 450))
        share = lambda z: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (z - 684) / 62)))
        face = Surf([(z, [(s * (n[0] + (f[0] + 9 * (z > 730) * (k == 0) - n[0]) * share(z)), f[1] + 10 * (z > 730) * (k == 0), z) for k, (n, f) in enumerate(zip(near, far))]) for z in (684, 694, 706, 720, 734, 748, 762, 796, 832, 842)], (s, 0.2, 0), 80)
        L = face.long
        geo = panel(Geo(), face, GRAIN, [(686, 2), (766, 2), (832, 2), (838, L * 0.2), (840, L - 2), (832, L - 2), (766, L - 2), (686, L - 2)], (), (), 2.6, 2.5, uv=True, corner=8, clips=3, letters='>PP<', grid=12)
        node(f'console-tunnel-cover-{name}', ROOT, C(s * 190, 530, 765), more.has(geo), out=[s * 0.16, 0, -0.06])
        geo = Geo()
        slab(geo, 'steel-galvanized', fillet([(-20, -14), (20, -14), (20, 14), (-20, 14)], 4), 2, frame(C(s * 100, 427, 660), C(1, 0, 0), C(0, 0, 1)), [circle(0, 0, 4, 14)])
        slab(geo, 'steel-galvanized', fillet([(-14, 0), (14, 0), (14, 42), (-14, 42)], 4), 2, frame(C(s * 119, 427, 660), C(0, 0, 1), C(0, 1, 0)), [circle(0, 28, 4, 14)])
        node(f'console-bracket-{name}', ROOT, C(s * 104, 425, 660), more.has(geo, 'pressing', 'flange', 'holes'), out=[s * 0.1, 0.06, 0.1])
    from seats import bolts
    bolts('console-bolt', ROOT, [(X + s * 62, 727.5, z) for s in (1, -1) for z in (END + 24, 172)], (0, 1, 0), (8, 4, 5, 6, 13))


def build():
    begin((0, 0, 0))
    node(ROOT)
    side(1, 'left')
    side(-1, 'right')
    for part in (deck, lid, bin_, rear, around):
        part()


if __name__ == '__main__':
    build()
    finish(os.path.join(FOLDER, 'console.glb'))
