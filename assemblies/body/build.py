"""
Builds the outer panels of the car, and what sits on them, with Blender. No shape is drawn here that a photo could give: skins and
lines come from fit/, by way of shape.py. Run by blender/make.sh.

    /opt/homebrew/bin/blender -b --factory-startup -P assemblies/body/build.py

Places are [left, up, front] in mm from the ground midway between the axles, as in frame/points.json, and `car` turns them into the
kit's frame. The left side is drawn. The right one is the same meshes below `right`, a node that mirrors.
"""
import math
import os
import sys

import numpy as np

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '../../blender'))
HERE_ = HERE
from kit import *  # noqa: E402, F403
from details import raised  # noqa: E402
from kit import aimed  # noqa: E402
from shape import *  # noqa: E402, F403
from skin import car, even, inside, moved, panel, rounded  # noqa: E402
import skin as sk  # noqa: E402

HERE = HERE_

PAINT = 'paint-car'
BLACK = 'plastic-black-grained'
GLOSS = 'plastic-black'
# Between painted panels. Toyota's usual gaps; in the photo from straight ahead the hood's is 3 to 5 mm.
GAP = size(4.0, 'measured', 'gaps between panels')
# What lies in another part's bowl or edge on purpose.
MEANT = [('look-front-door', 'look-front-door-handle'), ('look-rear-door', 'look-rear-door-handle'), ('roof', 'antenna'), ('roof', 'antenna-fin'), ('roof', 'roof-molding'), ('side-panel', 'roof-molding'), ('rear-emblem', 'tailgate-garnish'), ('look-front-door', 'front-door-belt-molding'), ('look-rear-door', 'rear-door-belt-molding'), ('front-door-belt-molding', 'front-pane-frame'),
         ('look-fuel-lid', 'look-fuel-lid-pin'), ('side-panel', 'look-fuel-lid-pin'), ('side-panel', 'fuel-lid-retainer'), ('side-panel', 'fuel-lid-cable')]

# ---------------------------------------------------------------- Pivots, in [left, up, front]

HINGE = {
    'front-door': size([832, 640, 893], 'guessed', 'front door hinges: behind the shut line, so that its edge clears the fender'),
    'rear-door': size([832, 640, -178], 'guessed', 'rear door hinges'),
    'hood': size([0, 1008, 1276], 'guessed', 'hood hinges'),
    'tailgate': size([0, round(float(roof(np.array([[340, -1785]]))[0][0][1])) - 18, -1785], 'measured', 'tailgate hinges: 18 mm under the roof at its rear edge, where the struts fit at their published lengths'),
    'fuel-lid': size([828, 886, -1540], 'measured', 'fuel lid: its front edge'),
    'mirror': size([905, 960, 900], 'measured', 'mirror: its foot'),
}


def ready(geo, mat, *names, by=(0, 0, 0), into=None, shift=lambda p: p):
    """Small shapes that came with the skins' car, already moved along with them by fit/form.py. `by` moves them, `into` (low, high) stretches them, and `shift` may change each place."""
    with np.load(os.path.join(FIT, 'pieces.npz')) as all_:
        for name in names:
            p, n, f = (all_[f'{name}_{k}'] for k in 'pnf')
            if into is not None:
                low, size_ = p.min(0), p.max(0) - p.min(0)
                p = into[0] + (p - low) / size_ * (np.array(into[1]) - into[0])
            geo.add([car(q) for q in shift(p + np.array(by))], [tuple(int(i) for i in t) for t in f], mat, [car(q) for q in n])
    return geo


def boxed(name):
    """A ready piece's lowest and highest places."""
    with np.load(os.path.join(FIT, 'pieces.npz')) as all_:
        return all_[f'{name}_p'].min(0), all_[f'{name}_p'].max(0)


def side_pair(name, at, geo=None, parent=None, look=False, mesh=None, both=True, **extras):
    """A node on the left, and the same mesh on the mirrored side. With `look`, the mesh goes into a child, so that the node can move."""
    data = mesh or (mesh_of(name, geo, at) if geo else None)
    for hand in ('left', 'right') if both else ('left',):
        above = f'{parent}-{hand}' if parent else ('body' if hand == 'left' else 'right')
        if look:
            node(f'{name}-{hand}', above, at, **extras)
            node(f'look-{name}-{hand}', f'{name}-{hand}', at, mesh=data)
        else:
            node(f'{name}-{hand}', above, at, mesh=data, **extras)


def tray(geo, skin_, outline, deep, inset, mat=PAINT, holes=(), mirror=False):
    """The pressed inner sheet of a door or a lid: behind the outer one, closed to its hem all around."""
    panel(geo, skin_, mat, sk.moved(skin_, sk.even(outline, 24, True), inset) if not mirror else outline, holes=holes, gap=2 if not mirror else inset * 2, edge=10, flange=max(1, deep - 14), lift=-deep, grid=60, step=24, corner=30, mirror=mirror, thick=-1)


def ellipse(uv, a, b, n=40, tilt=0.0):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    p = np.stack([a * np.cos(t), b * np.sin(t)], 1)
    c, s = math.cos(tilt), math.sin(tilt)
    return np.asarray(uv) + p @ np.array([[c, s], [-s, c]])


def strip(geo, mat, skin_, line, wide, lift, thick=3.0, lean=0.0, step=12):
    """A molding along a line on a skin: a flat bar with round edges, `wide` across, standing `lift` proud."""
    uv = sk.even(line, step)
    p, n, a, b = skin_(uv)
    d = np.gradient(uv, axis=0)
    way = a * d[:, :1] + b * d[:, 1:]
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    across = np.cross(n, way)
    shape = [(-wide / 2, lift - thick), (-wide / 2, lift - 1), (-wide / 2 + 1, lift), (wide / 2 - 1, lift), (wide / 2, lift - 1), (wide / 2, lift - thick)]
    return loft(geo, mat, [[car(p[i] + across[i] * (s + lean) + n[i] * h) for s, h in shape] for i in range(len(p))])


# ---------------------------------------------------------------- Panels


def doors():
    for name, front in (('front-door', True), ('rear-door', False)):
        pivot = car(HINGE[name])
        geo = Geo()
        cup = HANDLES[name]
        # The bowl behind the handle: an oval with a clear rim, deepest in its middle.
        def bowl(uv, c=cup):
            r = ((np.abs(uv - c) / CUP[:2]) ** 2.3).sum(1) ** (1 / 2.3)
            return CUP[2] * smooth((1 - r) / 0.42) * (1 - 0.25 * np.clip(r, 0, 1) ** 2)

        pressed = sk.press(ring, bowl)
        # Folded back around the inner frame, with three slots at the bottom, where the rain that ran down the window gets out.
        panel(geo, ring, PAINT, door(front), gap=GAP, bump=pressed, grid=13, corner=16, flange=8.4, hem={'wide': 14, 'long': 26, 'slots': [level(on('door-sill') if front else on('door-rear'), z) for z in DRAINS[name]]})
        panel(geo, ring, GLOSS, frame(front), holes=[pane('front' if front else 'rear')], gap=GAP, lift=-1.0, edge=1.2, flange=8)
        side_pair(name, pivot, geo, look=True)
        geo = Geo()
        ends = (BELT_F, BELT_M) if front else (BELT_M, BELT_R)
        a, b = sorted((ends[0], ends[1]), key=lambda p: p[0])
        line = between(lower, a + [3, 0], b - [3, 0]) + [0, 5]
        strip(geo, GLOSS, ring, line, 15, 3.4, 8)
        side_pair(f'{name}-belt-molding', pivot, geo, parent=f'{name}')
        handle(name, pivot)


CUP = size((82, 62, 17), 'measured', 'bowl behind the door handles: half its width and height, and its depth')
HANDLES = {'front-door': at(28, 890), 'rear-door': at(-1100, 960)}
size(0, 'measured', 'places of the door handles')


# Along the car, by eye: one at each end and one between.
DRAINS = size({'front-door': (820, 380, -70), 'rear-door': (-215, -500, -790)}, 'guessed', 'slots in the doors’ lower fold')


def handle(name, pivot):
    center = HANDLES[name]
    piece = 'handle-front' if name == 'front-door' else 'handle-rear'
    low, high = boxed(piece)
    p, n, *_ = ring(center[None])
    geo = ready(Geo(), PAINT, piece, by=p[0] + n[0] * 4 - (low + high) / 2)
    side_pair(f'{name}-handle', car(ring(np.array([center - [100, 0]]))[0][0]), geo, parent=name, look=True)


def fuel_lid():
    outline = ellipse(ring.onto([[840, 887, -1609]])[0], 84, 81)
    geo = Geo()
    panel(geo, ring, PAINT, outline, gap=3, edge=1.4, flange=5, step=6, grid=11, thick=1.2)
    p = car(HINGE['fuel-lid'])
    node('fuel-lid', 'body', p)
    node('look-fuel-lid', 'fuel-lid', p, geo)
    return outline


def fixed(lid):
    geo = Geo()
    panel(geo, ring, PAINT, fender(), gap=GAP, flange=7)
    side_pair('front-fender', car([850, 700, 1300]), geo)
    # The big side pressing differs: only the left one has the hole for the fuel lid.
    for hand, holes in (('left', [lid]), ('right', [])):
        geo = Geo()
        panel(geo, ring, PAINT, side(), holes=holes, gap=GAP, flange=14)
        node(f'side-panel-{hand}', 'body' if hand == 'left' else 'right', car([850, 700, -500]), geo)
    geo = Geo()
    panel(geo, roof, PAINT, roof_line(), gap=6, mirror=True, grid=24, flange=8)
    node('roof', 'body', car([0, 1550, -600]), geo)
    geo = Geo()
    strip(geo, GLOSS, ring, ring.onto(DITCH_LINE) + [0, 1], 9, 1.0, 9)
    side_pair('roof-molding', car([590, 1540, -600]), geo)
    # The windows' black edge, on the body: around the small front pane and the rear one.
    geo = Geo()
    tip = sk.join(between(lower, BAR_LOW, lower[0]), between(upper, upper[0], BAR_TOP))
    panel(geo, ring, GLOSS, tip, holes=[pane('tip')], gap=3, lift=-0.8, edge=1, flange=8)
    side_pair('front-pane-frame', car([770, 1050, 950]), geo)


def lids():
    geo = Geo()
    line = hood_line()
    panel(geo, hood, PAINT, line, gap=GAP, mirror=True, grid=15)
    tray(geo, hood, line, 28, 34, mirror=True)
    p = car(HINGE['hood'])
    node('hood', 'body', p)
    node('look-hood', 'hood', p, geo)
    prop()
    p = car(HINGE['tailgate'])
    node('tailgate', 'body', p)
    tail()


PROP = size({'foot': [-684, 746, 1772], 'rests': [0, 0.4646, -0.8855], 'long': 549, 'hood': 42}, 'measured', 'the hood’s rod: beside the coolant tank on the car’s right, in a photo by Toyota UK, ± 30. Its length follows from how far the hood opens')


def prop():
    """A thin rod that stands under the open hood, and lies on the right apron when it's shut."""
    foot, rests = np.array(PROP['foot'], float), np.array(PROP['rests'], float)
    hinge, t = np.array(HINGE['hood'], float), math.radians(PROP['hood'])
    # The place on the hood's inner sheet that is as far from the foot as the rod is long, once the hood is open.
    best = None
    for z in np.arange(1500, 2000, 2.0):
        p = hood(np.array([[628, z]]))[0][0] * [-1, 1, 1] - [0, 30, 0] - hinge
        up = np.array([p[0], p[1] * math.cos(t) + p[2] * math.sin(t), p[2] * math.cos(t) - p[1] * math.sin(t)]) + hinge
        miss = abs(np.linalg.norm(up - foot) - PROP['long'])
        if best is None or miss < best[0]:
            best = miss, up
    way = (best[1] - foot) / np.linalg.norm(best[1] - foot)
    axis = np.cross(rests, way)
    print(f'The rod turns by {math.degrees(math.atan2(np.linalg.norm(axis), rests @ way)):.1f} degrees, and misses the hood by {best[0]:.1f} mm')
    axis /= np.linalg.norm(axis)
    tip = foot + rests * PROP['long']
    side_ = np.cross(axis, rests)
    at_ = car(foot)
    geo = Geo()
    # Hooked at its foot, and bent at its tip, which goes into a hole of the hood.
    tube(geo, 'paint-black', [car(p) for p in (foot - axis * 14, foot - axis * 4, foot + rests * 10, tip - rests * 22, tip - rests * 5 + side_ * 3, tip + side_ * 12)], 3.6, n=12)
    tube(geo, 'foam', [car(foot + rests * a) for a in (330, 400)], 6.5, n=14)
    node('mount-hood-prop-rod', 'body', at_, aim=car(axis))
    node('hood-prop-rod', 'mount-hood-prop-rod', at_)
    node('look-hood-prop-rod', 'hood-prop-rod', at_, mesh=mesh_of('hood-prop-rod', geo, at_, aimed['hood-prop-rod']))


def bumpers():
    # Where the black lower panel meets the paint, the paint turns in like a frame.
    geo = Geo()
    panel(geo, ring, PAINT, front_bumper(), holes=[slot()], gap=GAP, mirror=True, grid=14, flange=26)
    node('front-bumper', 'body', car([0, 600, 2200]), geo)
    geo = Geo()
    # The reflector sits in a shallow pocket that opens toward the car's middle.
    a, b = on('reflector-outer')[[0, -1]]
    pocket = sk.dent(ring, (a + b) / 2 + [26, 0], (44, abs(a[1] - b[1]) / 2 + 26), 9, soft=0.22)
    panel(geo, ring, PAINT, rear_bumper(), gap=GAP, mirror=END, grid=14, flange=30, bump=pocket)
    # Its shelf, in under the tailgate.
    edge, foot = ring(even(moved(ring, on('ledge'), -3), 20))[0], L['tailgate-bottom']
    xs = np.linspace(0, 1, 40)
    along_ = lambda line: np.stack([np.interp(xs, np.linspace(0, 1, len(line)), line[:, k]) for k in range(3)], 1)
    rows = [along_(edge) + [0, -2, 6], along_(foot) + [0, -14, 6], along_(foot) + [0, -10, 60]]
    for flip in (1, -1):
        n = len(xs)
        geo.add([car(q * [flip, 1, 1]) for row in rows for q in row], [(k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i)[::flip] for k in range(2) for i in range(n - 1)], PAINT, sharp=60)
    node('rear-bumper', 'body', car([0, 500, -2250]), geo)
    geo = Geo()
    panel(geo, ring, BLACK, valance(), gap=1, mirror=END, grid=20, flange=20, lift=-3, bump=sk.press(ring, lambda uv: 10 * np.exp(-(((uv[:, 1] - 395) / 9) ** 2))))
    node('rear-lower-panel', 'body', car([0, 400, -2250]), geo)
    # The black slot beside each fog lamp, with the running light in its lower end.
    geo = Geo()
    panel(geo, ring, BLACK, slot(), gap=2, lift=-30, flange=2)
    side_pair('front-slot', car([800, 500, 2010]), geo)
    grille_insert()
    lower_panel()


def grille_hole():
    line = sk.moved(ring, sk.even(sk.rounded(grille(), 6, axis=0.0), 8, True), 9)
    line = line[line[:, 0] > 9]
    k = int(np.argmax(np.linalg.norm(np.roll(line, -1, 0) - line, axis=1)))
    return np.roll(line, -k - 1, 0)


def grille_insert():
    """Three bars in a dark frame, 35 mm in."""
    geo = Geo()
    up, low = on('grille-upper'), on('grille-lower')
    # A frame around the opening. Behind it is the radiator, so air has to get through.
    panel(geo, ring, GLOSS, grille(), holes=[grille_hole()], gap=-6, mirror=True, lift=-46, flange=1)
    ends = lambda t: np.array([[u, (1 - t) * np.interp(u, up[::-1, 0] if up[0, 0] > up[-1, 0] else up[:, 0], up[::-1, 1] if up[0, 0] > up[-1, 0] else up[:, 1]) + t * np.interp(u, LOW[:, 0], LOW[:, 1])] for u in np.linspace(0, up[0][0] - 8, 40)])
    LOW = low[np.argsort(low[:, 0])]
    LOW = LOW[LOW[:, 1] <= up[0][1]]
    for t in (0.5,):
        for flip in (1, -1):
            line = ends(t)
            p, n, a, b = ring(line)
            rows = []
            for i in range(len(p)):
                rows.append([car((p[i] + n[i] * h + b[i] / np.linalg.norm(b[i]) * s) * [flip, 1, 1]) for h, s in ((-10, 0), (-13, 4), (-44, 6), (-44, -6), (-13, -4))])
            loft(geo, GLOSS, rows)
    for x in (125, 262):
        for flip in (1, -1):
            line = np.array([[x, 560], [x, 720]])
            p, n, a, b = ring(sk.even(line, 20))
            loft(geo, GLOSS, [[car((q + m * h + np.array([1, 0, 0]) * s) * [flip, 1, 1]) for h, s in ((-24, -1.5), (-24, 1.5), (-44, 1.5), (-44, -1.5))] for q, m in zip(p, n)][1:-1])
    node('grille', 'body', car([0, 680, 2210]), geo)


FOG = size([533, 359, 2199], 'measured', 'fog lamp: middle')


def lower_panel():
    """The shiny black panel with the lower grille and the fog lamps' bowls."""
    opening = np.array([[0, 402], [250, 402], [455, 396], [487, 378], [480, 312], [440, 292], [250, 280], [0, 276]], float)
    top = np.array([[0, 568], [300, 566], [340, 562], [298, 545], [250, 541], [0, 541]], float)
    fog = ellipse(FOG[:2], 52, 50, 28)
    geo = Geo()
    outline = sk.join(on('mask-edge', mask, True), on('mask-foot', mask), opening[::-1], top[::-1])
    # The bowl around each fog lamp, and the cover of the towing eye's hole.
    cover = lambda uv: 1.2 * np.exp(-((((np.abs((uv - [398, 487]) / [58, 38]) ** 6).sum(1) ** (1 / 6) - 1) / 0.05) ** 2))
    panel(geo, mask, GLOSS, outline, holes=[fog], gap=5, mirror=True, flange=9, grid=11, step=7, corner=8, bump=sk.press(mask, cover))
    node('front-lower-panel', 'body', car([0, 400, 2280]), geo)
    geo = Geo()
    back = np.array([[0, 420], [470, 412], [510, 380], [500, 300], [450, 270], [0, 258]], float)
    # Open to the radiators, too.
    inner = np.array([[8, 408], [462, 400], [496, 374], [486, 306], [442, 280], [8, 270]], float)
    panel(geo, mask, GLOSS, back, holes=[inner], mirror=True, lift=-62, flange=1, grid=40, step=30)
    for y in (373, 341, 309):
        for flip in (1, -1):
            line = np.array([[x, y + (4 if y > 350 else 0) * (x / 470) ** 2] for x in np.linspace(0, 484 if y > 320 else 470, 30)])
            p, n, a, b = mask(line)
            loft(geo, BLACK, [[car((q + [0, s, -d]) * [flip, 1, 1]) for d, s in ((6, 0), (9, 5), (58, 7), (58, -7), (9, -5))] for q in p])
    node('front-lower-grille', 'body', car([0, 340, 2280]), geo)


# ---------------------------------------------------------------- What sits on the tailgate


def tail():
    p = car(HINGE['tailgate'])
    geo = Geo()
    line = tailgate()
    recess = lambda uv: 24 * smooth((335 - np.abs(uv[:, 0])) / 45) * smooth((uv[:, 1] - 768) / 50) * smooth((965 - uv[:, 1]) / 30)
    low = on('tailgate-bottom', gate)
    low = low[np.argsort(low[:, 0])]
    slots = [[x * s, np.interp(x, *low.T)] for x in (0, 210, 470) for s in (1,)]
    panel(geo, gate, PAINT, line, gap=GAP, mirror=True, grid=12, bump=sk.press(gate, recess), flange=8.4, hem={'wide': 14, 'long': 26, 'slots': slots})
    node('look-tailgate', 'tailgate', p, geo)
    geo = Geo()
    kink, low = gate.onto(L['rear-glass-low'])[14], [402, 953]
    top = on('rear-glass-low', gate)
    top = top[top[:, 0] < 418]
    bar = sk.join(top[::-1] + [0, -2], [low, [330, 941], [90, 938], [55, 934], [0, 932]])
    panel(geo, gate, PAINT, bar, gap=0, mirror=True, lift=11, edge=5, flange=9, grid=14, corner=10)
    node('tailgate-garnish', 'tailgate', car([0, 1000, -2250]), geo)
    spoiler()


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


SPOILER = size({'half': 600, 'end': -2122}, 'measured', 'roof spoiler: half its width, and how far back it reaches')


def spoiler():
    def above(p):
        """Its underside lies on the tailgate, whose hinges and frame are right below."""
        p = p.copy()
        low = p[:, 1] < 1490
        limit = gate(np.stack([np.minimum(np.abs(p[:, 0]), 560), p[:, 1]], 1))[0][:, 2] - 2
        p[low, 2] = np.minimum(p[low, 2], limit[low])
        return p

    geo = ready(Geo(), PAINT, 'spoiler', shift=above, into=(np.array([-SPOILER['half'] + 20, 1420, SPOILER['end']]), [SPOILER['half'] - 20, 1505, -1815]))
    node('spoiler', 'tailgate', car([0, 1490, -1900]), geo)


# ---------------------------------------------------------------- Mirrors, antenna, emblems


MIRROR = size({'in': 856, 'tip': 1076, 'top': 1139, 'low': 1006}, 'measured', 'door mirror')


def mirrors():
    # To where the photos have it.
    low, high = boxed('mirror')
    by = np.array([MIRROR['tip'] - high[0], (MIRROR['top'] + MIRROR['low'] - high[1] - low[1]) / 2, 934 - high[2]])
    at_ = car(HINGE['mirror'])
    side_pair('mirror', at_, parent='front-door', look=False)
    housing = ready(ready(Geo(), PAINT, 'mirror', by=by), BLACK, 'mirror-rim', by=by)
    side_pair('mirror-housing', at_, housing, parent='mirror')
    side_pair('mirror-foot', at_, ready(Geo(), BLACK, 'mirror-foot', by=by), parent='front-door')
    # The mirror itself tilts in the housing.
    side_pair('mirror-glass', car([962, 1070, 833]), ready(Geo(), 'chrome', 'mirror-face', by=by), parent='mirror', look=True)


def small():
    geo = Geo()
    base = np.array([0, roof(np.array([[0, -1640]]))[0][0][1], -1640])
    rows = []
    for t in np.linspace(0, 1, 14):
        w, l = 26 * (1 - t) ** 0.7 + 5, 62 * (1 - t) ** 0.8 + 7
        rows.append([car(base + [w * math.cos(a), 34 * t - 1, -l * math.sin(a) - 12 * t]) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)])
    loft(geo, BLACK, rows)
    node('antenna', 'body', car(base), geo)
    # This car's has no rod, and a small fin in front of it that isn't Toyota's: it was a taxi.
    geo = Geo()
    foot = np.array([0, roof(np.array([[0, -1533]]))[0][0][1], -1533])
    rows = []
    for t in np.linspace(0, 1, 16):
        # Wide and long at its foot, a thin blade that leans back above.
        w, l = 24 * (1 - t) ** 2.4 + 2.2 * (1 - 0.6 * t), 48 * (1 - t) ** 1.5 + 11
        rows.append([car(foot + [w * math.cos(a), 62 * t - 1.5, -l * math.sin(a) - 26 * t**1.5]) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)])
    loft(geo, GLOSS, rows)
    node('antenna-fin', 'body', car(foot), geo)
    emblem('front-emblem', 'body', ring, [0, 723], 80, 55, 12)
    emblem('rear-emblem', 'tailgate', gate, [0, 1020], 66, 45, 11)
    rear_wiper()
    letters('hybrid-badge', ring, at(1010, 842), 105, 15, 'HYBRID', pair=True)
    for name, x, wide, y, h, text in (('name-badge-left', 540, 125, 978, 17, 'PRIUS+'), ('name-badge-right', -535, 112, 972, 15, 'HYBRID')):
        letters(name, gate, [x, y], wide, h, text)


def rear_wiper():
    spot = np.array([-12.0, 1118.0])
    p, n, *_ = gate(np.array([[abs(spot[0]), spot[1]]]))
    c, out = p[0] * [-1, 1, 1], n[0]
    at_ = car(c + out * 14)
    geo = Geo()
    lathe(geo, GLOSS, [(19, 0), (19, 14), (15, 22), (6, 24)], frame_of(c, out), 24)
    line = [[4, 0, 22], [90, 6, 24], [200, 5, 22], [262, 2, 18]]
    on_glass = lambda x, y, h: (lambda q, m: q[0] * [1 if spot[0] + x > 0 else -1, 1, 1] + m[0] * h)(*gate(np.array([[abs(spot[0] + x), spot[1] + y]]))[:2])
    rows = []
    for (x, y, h), w in zip(line, (15, 13, 10, 7)):
        q = on_glass(x, y, h)
        rows.append([car(q + np.array([0, w * math.cos(t), 5 * math.sin(t)])) for t in np.linspace(0, 2 * math.pi, 12, endpoint=False)])
    loft(geo, BLACK, rows)
    rows = []
    for x in np.linspace(85, 390, 18):
        q = on_glass(x, 0, 1)
        rows.append([car(q + out * h + np.array([0, w, 0])) for h, w in ((0, -1), (6, -4), (13, -5), (15, 0), (13, 5), (6, 4), (0, 1))])
    loft(geo, 'rubber', rows)
    # Its axis stands square to the glass, so the mount turns, and the arm's own x is the axis.
    node('mount-rear-wiper-arm', 'tailgate', at_, aim=car(-out))
    node('rear-wiper-arm', 'mount-rear-wiper-arm', at_)
    node('look-rear-wiper-arm', 'rear-wiper-arm', at_, mesh=mesh_of('rear-wiper-arm', geo, at_, aimed['rear-wiper-arm']))


def frame_of(c, out):
    a = np.cross([0, 1, 0], out)
    a /= np.linalg.norm(a)
    a, b = car(a), car(np.cross(out, a))
    m = Matrix((a, b, car(out))).transposed().to_4x4()
    m.translation = car(c)
    return m


def emblem(name, parent, skin_, uv, a, b, lift=0):
    """Three ovals on a dark blue field."""
    geo = Geo()
    p, n, *_ = skin_(np.array([uv]))
    way = np.array([0, 0.30, 1.0]) if p[0][2] > 0 else np.array([0, 0.2, -1.0])
    way /= np.linalg.norm(way)
    up = np.cross(way, [1, 0, 0]) * (1 if p[0][2] > 0 else 1)
    up = up if up[1] > 0 else -up
    c = p[0] + way * (lift + 5)
    spot = lambda x, y, z=0: car(c + np.array([1, 0, 0]) * x + up * y + way * (z - 9 * ((x / a) ** 2 + (y / b) ** 2) * 0.35))
    ovals = [(a - 3, b - 3, 0, 5.2), (a * 0.62, b * 0.30, b * 0.42, 4.2), (a * 0.24, b * 0.80, 0, 4.2)]
    for ra, rb, y, r in ovals:
        pts = [spot(ra * math.cos(t), y + rb * math.sin(t), 2) for t in np.linspace(0, 2 * math.pi, 57)]
        tube(geo, 'chrome', pts, r, step=6, n=10)
    # Black with a blue rim, as hybrids have it.
    for mat, steps in (('label-blue', (1, 0.86)), ('plastic-black-gloss', (0.86, 0.6, 0.3, 0.02))):
        field = [[spot((a - 4) * k * math.cos(t), (b - 4) * k * math.sin(t), -1) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)] for k in steps]
        loft(geo, mat, field, caps=(False, False))
    loft(geo, GLOSS, [[spot(a * math.cos(t), b * math.sin(t), z) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)] for z in (-16, -1)], caps=(True, False))
    node(name, parent, car(c), geo)


def letters(name, skin_, uv, wide, high, text, pair=False):
    """Raised chrome letters, `wide` and `high` mm, that read right on both sides of the car. The font is Blender's own, a bit slanted."""
    hand = -1 if uv[0] < 0 else 1
    p, n, a, b = skin_(np.array([[abs(uv[0]), uv[1]]], float))
    p, n, up = p[0], n[0], b[0] / np.linalg.norm(b[0])
    side_ = np.cross(up, n)
    plain = raised(Geo(), 'chrome', Matrix.Identity(4), text, 20, 1)
    xs, ys = [v.x for v in plain.verts], [v.y for v in plain.verts]
    slant = Matrix(((wide / (max(xs) - min(xs)), 0.18 * high / (max(ys) - min(ys)), 0, 0), (0, high / (max(ys) - min(ys)), 0, 0), (0, 0, 2.6, 0), (0, 0, 0, 1)))
    flip = np.array([hand, 1, 1])

    def frame(read):
        """`read`: 1 when the letters run to one's right, seen from outside; -1 for those that a mirror turns round."""
        m = Matrix((car(side_ * flip) * hand * read, car(up * flip), car(n * flip))).transposed().to_4x4()
        m.translation = car((p + n * 0.3) * flip)
        return m

    at_ = car(p * flip)
    if not pair:
        return node(name, 'tailgate', at_, Geo().put(plain, frame(1) @ slant))
    node(f'{name}-left', 'body', at_, Geo().put(plain, frame(1) @ slant))
    node(f'{name}-right', 'right', at_, Geo().put(plain, frame(-1) @ slant))


def build():
    begin((0, 0, 0))
    node('body', **FROM)
    node('right').scale = (-1, 1, 1)
    doors()
    fixed(fuel_lid())
    lids()
    bumpers()
    mirrors()
    small()


if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'body.glb'))
