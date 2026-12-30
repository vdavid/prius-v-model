"""
What holds, seals, and finishes the outside of a Prius Plus (ZVW40): bumper beams with their foam, the front end's covers and stays, hinge, lock, and cable
of the hood, wheel liners, trims on doors and sill, and all their clips.

    blender/make.sh outside-fittings

In the car's millimeters: x to its left, y up, z to the front. What lies on or under a panel follows the body's skins (assemblies/body/shape.py), so it
moves with them. What it is, how many, and what for: plan.py. The shapes are the catalog's drawings, by eye; how deep things sit is where there's room.
"""
import importlib.util
import math
import os
import sys

import numpy as np
from mathutils import Matrix, Vector

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '../body'), os.path.join(HERE, '../../blender')]
import bay  # noqa: E402
import details as D  # noqa: E402
import electrics as E  # noqa: E402
import plan  # noqa: E402
from electrics import facing, shifted  # noqa: E402
from hangs import hang  # noqa: E402
from kit import Geo, begin, box, circle, finish, lathe, loft, node, rect, slab, tube  # noqa: E402
from shape import *  # noqa: E402, F403
from skin import car  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))  # shape.py has one, too

V = Vector
BLACK, GRAIN, STEEL, PAINT, FOAM, RUBBER = 'plastic-black', 'plastic-black-grained', 'steel-galvanized', 'paint-car', 'foam', 'rubber'
FLIP = Matrix.Scale(-1, 4, (1, 0, 0))
WHAT = {one[0]: one for one in plan.PARTS}
MADE = set()
# Clips sit in what they hold, foam and rubber are pressed, and trims lie on what they cover.
MEANT = [('front-bumper-beam', 'front-'), ('hood-lock-beam', 'hood-lock'), ('hood-lock-beam', 'hood-stop'), ('hood-lock-beam', 'radiator-support-'), ('hood-lock-beam', 'front-'), ('hood-lock', 'hood-lock-cable'),
         ('hood-insulator', 'hood-insulator-clip'), ('hood-hinge', 'hood-hinge-pad'), ('front-top-cover', 'front-top-cover-rivet'), ('front-wheel-liner', 'front-'), ('rear-bumper-beam', 'rear-beam-arm'), ('front-door-', 'front-door-'), ('rear-door-', 'rear-door-'),
         ('rocker-molding', 'rocker-molding-'), ('front-bumper-tray', 'front-'), ('front-air-', 'front-'), ('radiator-side-deflector', 'radiator-support-stay'), ('rear-bumper-corner', 'rear-'), ('rear-wheel-deflector', 'rear-wheel-')]


def other(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_') + '_build', os.path.join(HERE, '..', name, 'build.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# ---------------------------------------------------------------- Putting parts into the car


def put(name, geo, spot, on=None, right=None, out=None):
    """A part that `plan.py` has: one, or the left one and its mirror picture. `on`, `right`: the nodes that carry them."""
    MADE.add(name)
    extras = {'out': list(out)} if out else {}
    if WHAT[name][7] == 1:
        return bay.part(name, on or ROOT, tuple(spot), geo, **extras)
    x, y, z = spot
    bay.part(f'{name}-left', on or ROOT, (x, y, z), geo, **extras)
    bay.part(f'{name}-right', right or on or ROOT, (-x, y, z), Geo().put(geo, FLIP), **({'out': [-out[0], *out[1:]]} if out else {}))


def many(name, make, places, on=None):
    """Equal ones, each made at its place: (at, way out). `on`: one node, or one per place."""
    MADE.add(name)
    assert len(places) == int(WHAT[name][7]), (name, len(places))
    for k, (at, way) in enumerate(places, 1):
        bay.part(f'{name}-{k}', on[k - 1] if isinstance(on, list) else on or ROOT, tuple(at), make(at, way), out=[0.03 * v for v in way])


def both(places):
    """Left places, and the same on the right."""
    return [*places, *(((-at[0], *at[1:]), (-way[0], *way[1:])) for at, way in places)]


# ---------------------------------------------------------------- Shapes


def rivet(at, way, r=9.0):
    """A push rivet: a flat head with its pin, and split legs behind."""
    here = bay.toward(at, way)
    g = lathe(Geo(), BLACK, [(r, 0), (r, 1.2), (r - 1.5, 2.2), (r * 0.52, 2.2), (r * 0.5, 1.5), (0.05, 1.7)], here, 20)
    lathe(g, BLACK, [(3.0, -11), (3.9, -8), (3.2, -1), (3.2, 0)], here, 10)
    return D.has(g, 'clips')


def snap(at, way, mat='plastic-white'):
    """A small molded clip with two spring legs on a foot."""
    here = bay.toward(at, way)
    g = D.body(Geo(), mat, here, rect(-7, 7, -5, 5, 1.5, 3), -1.2, 1.2, 0.4)
    for s in (-1, 1):
        loft(g, mat, [[here @ V((s * (x + a), b, -z)) for a, b in ((0, -3), (1.4, -3), (1.4, 3), (0, 3))] for x, z in ((1.6, 1), (3.4, 5), (1.2, 9))])
    return D.has(g, 'clips')


def nut(at, way):
    """A square plastic nut that snaps into a hole."""
    here = bay.toward(at, way)
    g = D.body(Geo(), 'plastic-white', here, rect(-8, 8, -8, 8, 1.5, 3), -1, 1.4, 0.4)
    D.body(g, 'plastic-white', here, rect(-4, 4, -4, 4, 0.8, 2), -10, -1, 0.5)
    return D.has(g, 'clips')


def screw(at, way):
    here = bay.toward(at, way)
    g = lathe(Geo(), 'steel-zinc-plated', [(8, 0), (8, 1.4), (5.6, 1.6)], here, 20)
    lathe(g, 'steel-zinc-plated', [(5.7, 1.4), (5.7, 5), (4.8, 5.6), (0.05, 5.6)], here, 6)
    return lathe(g, 'steel-zinc-plated', [(1, -15), (2.9, -12), (2.9, 0)], here, 10)


def ribbon(mat, rows, geo=None, flat=True):
    """A bar through cross sections."""
    return loft(geo or Geo(), mat, [[V(p) for p in row] for row in rows])


def on_skin(mat, line, shape, skin_=ring, step=14, geo=None):
    """A strip along a (u, v) line on a skin. `shape`: its cross section as (across, out), or a function of the share along it."""
    uv = sk.even(line, step)
    p, n, a, b = skin_(uv)
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    side_ = np.cross(n, d)
    pick = shape if callable(shape) else lambda t: shape
    rows = [[V(p[i] + side_[i] * s + n[i] * h) for s, h in pick(i / (len(p) - 1))] for i in range(len(p))]
    return loft(geo or Geo(), mat, rows), p, n


def flat(wide, low, high):
    """The cross section of a strip with broken edges."""
    w = wide / 2
    e = min(0.8, (high - low) / 3)
    return [(-w, low), (-w, high - e), (-w + e, high), (w - e, high), (w, high - e), (w, low)]


def patch(mat, us, vs, lift, thick=2.0, skin_=ring, rib_every=0, geo=None):
    """A sheet that follows a skin at a depth: `us` and `vs` are its grid. With ribs behind it."""
    geo = geo or Geo()
    uv = np.array([[u, v] for v in vs for u in us], float)
    p, n, *_ = skin_(uv)
    deep = lift(uv) if callable(lift) else np.full(len(uv), float(lift))
    outer, inner = p + n * deep[:, None], p + n * (deep - thick)[:, None]
    w, h = len(us), len(vs)
    q = lambda i, j: j * w + i
    k = w * h
    faces = [(q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)) for j in range(h - 1) for i in range(w - 1)]
    rim = [q(i, 0) for i in range(w)] + [q(w - 1, j) for j in range(1, h)] + [q(i, h - 1) for i in range(w - 2, -1, -1)] + [q(0, j) for j in range(h - 2, 0, -1)]
    faces = faces + [tuple(a + k for a in f[::-1]) for f in faces] + [(b, a, a + k, b + k) for a, b in zip(rim, rim[1:] + rim[:1])]
    verts = [V(v) for v in (*outer, *inner)]
    a, b, c = (verts[i] for i in faces[0][:3])
    if (b - a).cross(c - a).dot(V(n[0])) < 0:
        faces = [f[::-1] for f in faces]
    geo.add(verts, faces, mat, sharp=40)
    if rib_every:
        for i in range(rib_every, w - 1, rib_every):
            column = [q(i, j) for j in range(h)]
            loft(geo, mat, [[V(inner[c]) + V((0, 0, s)) - V(n[c]) * o for s, o in ((-0.8, -0.2), (0.8, -0.2), (0.6, 7), (-0.6, 7))] for c in column])
    return geo


def u_at(z, y=600):
    return at(z, y)[0]


def block(mat, middle, size_, edge=2.0, way='up', turn=0.0):
    """A soft or molded block with round edges."""
    w, l, h = size_
    return D.body(Geo(), mat, facing(middle, way, turn), rect(-w / 2, w / 2, -l / 2, l / 2, min(w, l) * 0.14, 4), -h / 2, h / 2, min(edge, h / 3))


def strap(mat, points, wide, across, thick=2.0, bolts=()):
    g = Geo()
    E.bracket(g, mat, points, wide, across, thick, bolts)
    return D.has(g, 'pressing', 'ribs', 'holes', 'bolt')


# ---------------------------------------------------------------- Bumpers


BEAM_Z = lambda x: 2150 - 0.00022 * x * x


def front_bumper():
    xs = np.linspace(-556, 556, 34)
    g = Geo()
    # A closed box with two hollow beads, 100 high.
    hat = [(498, -34), (498, 0), (474, 2), (466, -8), (444, -8), (436, 2), (412, 0), (412, -34)]
    ribbon(STEEL, [[(x, y, BEAM_Z(x) + d) for y, d in hat] for x in xs], g)
    for x in (-430, -250, 0, 250, 430):
        for s in (-1, 1):
            D.spot_welds(g, [V((x + s * 20, 455, BEAM_Z(x) - 7.6))], V((0, 0, 1)), 2.4, STEEL)
    put('front-bumper-beam', D.has(g, 'pressing', 'beads', 'spots', 'holes'), (0, 489, 2130), out=(0, 0, 0.35))
    g = Geo()
    for x in (452, 530):
        box(g, STEEL, x - 1.2, x + 1.2, 414, 496, 2006, BEAM_Z(x) - 35, 0.6)
    for y in (414, 495):
        box(g, STEEL, 452, 530, y - 1, y + 1, 2010, 2048, 0.6)
    box(g, STEEL, 436, 546, 406, 502, 2003, 2006.5, 0.8)
    for x, y in ((441, 413), (541, 413), (441, 496), (541, 496)):
        D.bolt(g, V((x, y, 2006.6)), V((0, 0, 1)), 8)
    put('front-beam-foot', D.has(g, 'pressing', 'beads', 'holes', 'bolt'), (491, 489, 2005), out=(0, 0, 0.2))
    # Foam: smooth in front, with pockets behind that let it fold.
    g = Geo()
    face = lambda x: 2222 - 0.00030 * x * x
    ribbon(FOAM, [[(x, y, z) for y, z in ((410, BEAM_Z(x) + 5), (420, face(x) - 14), (430, face(x) - 6), (490, face(x) - 4), (498, face(x) - 14), (494, BEAM_Z(x) + 5))] for x in np.linspace(-520, 520, 40)], g)
    for x in np.linspace(-430, 430, 9):
        D.body(g, FOAM, facing((x, 502, (BEAM_Z(x) + face(x)) / 2), 'up'), rect(-22, 22, -18, 18, 5, 3), -5, 6, 2)
    put('front-bumper-absorber', D.has(g, 'molding'), (0, 476, 2180), out=(0, 0, 0.5))
    put('front-beam-foam', block(FOAM, (330, 556, 2140), (42, 26, 40)), (330, 556, 2140), out=(0, 0.1, 0.2))
    # Under the bumper's edge along the fender.
    edge = on('fender-bumper')
    g, p, n = on_skin(BLACK, edge, [(-26, -13), (-26, -10), (4, -9), (4, -12), (-8, -14), (-10, -24), (-14, -24), (-15, -14)])
    for k in (2, len(p) // 2, len(p) - 3):
        D.clip(g, BLACK, bay.toward(p[k] - n[k] * 11, n[k]), 0, 0, 8, 10)
    put('front-bumper-side-support', D.has(g, 'molding', 'ribs', 'clips'), p[len(p) // 2], out=(0.1, 0, 0))
    g, p, n = on_skin(BLACK, SLOT_IN[1:-1], [(2, -6), (2, -3.4), (9, -4.4), (12, -14), (10, -14), (7, -6)], step=9)
    put('front-bumper-corner-trim', D.has(g, 'molding', 'clips'), p[len(p) // 2], out=(0.08, 0, 0.1))
    top = L['hood-front']
    line = lambda x: np.array([np.interp(x, *top[np.argsort(top[:, 0])].T[[0, k]]) for k in (0, 1, 2)])
    many('front-bumper-rivet', rivet, both([(line(x) + [0, -9, -13], (0, 1, 0.25)) for x in (120, 300, 480)]))
    low = lambda x, y: mask(np.array([[x, y]], float))[0][0]
    many('front-bumper-side-clip', snap, both([(low(x, 556) - [0, 0, 16], (0, 0, 1)) for x in (110, 235)]))
    foot = L['mask-foot'][np.argsort(L['mask-foot'][:, 0])]
    edge = lambda x: np.array([np.interp(x, foot[:, 0], foot[:, k]) for k in (0, 1, 2)])
    # The tray: beads run along the car, so that it pushes a leg up, and doesn't bend.
    g = Geo()
    xs = np.linspace(-600, 600, 49)
    rows = []
    for x in xs:
        q = edge(abs(x))
        bead = 5 * (0.5 - 0.5 * math.cos(2 * math.pi * (x + 600) / 100))
        rows.append([(x, 206 + bead, 2062), (x, 209 + bead, 2100), (x, q[1] + 4 + bead * 0.6, q[2] - 60), (x, q[1] + 5, q[2] - 13), (x, q[1] + 3, q[2] - 13), (x, q[1] + 2 + bead * 0.6, q[2] - 60), (x, 207 + bead, 2100), (x, 204 + bead, 2062)])
    ribbon(BLACK, rows, g)
    put('front-bumper-tray', D.has(g, 'molding', 'ribs', 'clips'), (0, 208, 2170), out=(0, -0.25, 0.1))
    many('front-bumper-tray-screw', screw, both([((250, 203, 2120), (0, -1, 0))]))
    many('front-bumper-grommet', nut, both([(edge(x) + [0, 9, -30], (0, -1, 0)) for x in (180, 420)]))
    q, m, *_ = ring(on('bumper-bottom')[[12]])
    put('front-bumper-foot-clip', snap(q[0] + [-10, 10, 0], (0, -1, 0)), q[0] + [-10, 10, 0], out=(0, -0.05, 0))
    # Four walls from the opening back to the condenser.
    g = Geo()
    ring_ = lambda grow, z: [V((s * (x + grow), y + d * grow, z - 0.00012 * x * x)) for s, x, y, d in ((1, 478, 414, 1), (1, 500, 392, 0.4), (1, 500, 290, -0.4), (1, 452, 268, -1), (-1, 452, 268, -1), (-1, 500, 290, -0.4), (-1, 500, 392, 0.4), (-1, 478, 414, 1))]
    loft(g, BLACK, [ring_(2.2, 2196), ring_(2.2, 2108), ring_(0, 2108), ring_(0, 2196), ring_(2.2, 2196)], (False, False))
    for x in (-420, -210, 210, 420):
        D.clip(g, BLACK, facing((x, 417, 2180), 'up'), 0, 0, 10, 12)
    put('front-air-frame', D.has(g, 'molding', 'ribs', 'clips'), (0, 340, 2140), out=(0, 0, 0.3))
    # Follows the bumper's corner inside.
    us, vs = np.linspace(u_at(2010, 450), u_at(1850, 450), 12), np.linspace(262, 600, 16)
    g = patch(BLACK, us, vs, lambda uv: -52 - 26 * np.sin((uv[:, 1] - 262) / 338 * math.pi), rib_every=3)
    spots = [ring(np.array([[us[i], vs[j]]]))[0][0] - ring(np.array([[us[i], vs[j]]]))[1][0] * 50 for i, j in ((9, 1), (9, 14))]
    put('front-air-duct', D.has(g, 'molding', 'ribs', 'clips'), spots[0], out=(0.15, 0, 0.1))
    many('front-air-duct-clip', rivet, both([(p, (0.8, 0, -0.6)) for p in spots]))
    g = tube(Geo(), RUBBER, [V((s * abs(x), line(abs(x))[1] - 1.5, line(abs(x))[2] - 26)) for x in np.linspace(-560, 560, 41) for s in [1 if x >= 0 else -1]], 5.2, step=14, n=10)
    put('hood-front-seal', D.has(g, 'lip'), (0, line(0)[1], line(0)[2] - 26), out=(0, 0.1, 0))
    many('hood-front-seal-clip', snap, [((x, line(abs(x))[1] - 7, line(abs(x))[2] - 26), (0, 1, 0)) for x in (-330, 0, 330)])


def rear_bumper_():
    g = Geo()
    back = lambda x: -2222 + 0.00022 * x * x
    hat = [(574, 32), (574, 2), (548, 0), (540, 9), (512, 9), (504, 0), (478, 2), (478, 32)]
    ribbon(STEEL, [[(x, y, back(x) + d) for y, d in hat] for x in np.linspace(-545, 545, 32)], g)
    for x in (-460, -230, 0, 230, 460):
        D.spot_welds(g, [V((x + s * 18, 526, back(x) + 8.6)) for s in (-1, 1)], V((0, 0, -1)), 2.4, STEEL)
    put('rear-bumper-beam', D.has(g, 'pressing', 'beads', 'spots', 'holes'), (0, 526, -2200), out=(0, 0, -0.3))
    g = Geo()
    z0 = back(478) + 33
    for x in (434, 522):
        box(g, STEEL, x - 1.3, x + 1.3, 484, 568, z0, -2062, 0.6)
    for y in (484, 567):
        box(g, STEEL, 434, 522, y - 1, y + 1, z0 + 8, -2066, 0.6)
    box(g, STEEL, 420, 536, 470, 580, -2063, -2059.5, 0.8)
    for x, y in ((427, 478), (529, 478), (427, 572)):
        D.bolt(g, V((x, y, -2059.4)), V((0, 0, 1)), 8)
    put('rear-beam-arm', D.has(g, 'pressing', 'beads', 'holes', 'bolt'), (478, 526, -2060), out=(0, 0, -0.15))
    line = on('quarter-bumper')
    g, p, n = on_skin(BLACK, line[3:-3], [(-4, -11), (-4, -8), (24, -9), (24, -12), (12, -13), (10, -23), (6, -23), (5, -13)])
    for k in range(2, len(p) - 1, 5):
        D.clip(g, BLACK, bay.toward(p[k] - n[k] * 11, n[k]), 0, 0, 8, 10)
    put('rear-bumper-side-support', D.has(g, 'molding', 'ribs', 'clips'), p[len(p) // 2], out=(0.1, 0, 0))
    q, m, *_ = ring(on('taillamp-bottom')[[14]] - [0, 22])
    c = q[0] - m[0] * 11
    put('rear-bumper-lamp-clip', D.has(block(BLACK, c, (40, 26, 8), 2, 'left'), 'molding', 'clips', 'ribs'), c, out=(0.08, 0, -0.05))
    us, vs = np.linspace(u_at(-1900, 480), u_at(-2070, 480), 12), np.linspace(330, 610, 15)
    g = patch(BLACK, us, vs, lambda uv: -40 - 16 * np.sin((uv[:, 1] - 330) / 280 * math.pi), rib_every=3)
    p = ring(np.array([[us[6], 470]]))[0][0]
    put('rear-bumper-corner', D.has(g, 'molding', 'ribs', 'clips'), p, out=(0.12, 0, -0.08))
    low = lambda x: ring(ring.onto([[x, 300, -2240 if x < 500 else -2150]]))[0][0]
    many('rear-bumper-rivet', rivet, both([(low(x) + [0, -4, 24], (0, -1, 0)) for x in (240, 560)]))
    top = on('valance')
    pts = top[np.linspace(4, len(top) - 4, 4).astype(int)]
    p, n, *_ = ring(pts - [0, 8])
    many('rear-panel-clip', snap, both([(a - b * 12, tuple(-b)) for a, b in zip(p, n)]))
    # Both halves in one, across the middle.
    p, n, *_ = ring(sk.even(top, 16))
    order = np.arange(len(p)) if p[0, 0] > p[-1, 0] else np.arange(len(p))[::-1]
    half = [(p[i] + n[i] * 0.2, n[i]) for i in order]
    whole = half + [(a * [-1, 1, 1], b * [-1, 1, 1]) for a, b in half[::-1][1:]]
    g = ribbon(RUBBER, [[a + np.array([0, h, 0]) + b * o for h, o in ((-1.8, -5), (-1.8, 0.9), (1.4, 0.9), (1.4, -5))] for a, b in whole])
    put('rear-panel-strip', D.has(g, 'lip'), (0, half[-1][0][1], half[-1][0][2]), out=(0, 0, -0.1))


def aprons(tailgate):
    """The lip in front, the deflectors at the rear wheels, and what's under the spoiler."""
    foot = L['mask-foot'][np.argsort(L['mask-foot'][:, 0])]
    pts = np.array([[np.interp(x, foot[:, 0], foot[:, k]) for k in (0, 1, 2)] for x in np.linspace(0, 640, 34)])
    whole = np.vstack([(pts * [-1, 1, 1])[::-1], pts[1:]])
    way = np.gradient(whole, axis=0)
    front = np.stack([-way[:, 2], np.zeros(len(way)), way[:, 0]], 1)
    front /= np.linalg.norm(front, axis=1, keepdims=True)
    high = 17 * np.clip((650 - np.abs(whole[:, 0])) / 60, 0.2, 1)
    g = ribbon(BLACK, [[p + f * a + np.array([0, b * h / 17, 0]) for a, b in ((-20, 1), (-20, -1.6), (-9, -2), (-3.4, -17), (-1, -17), (-5, 0.6))] for p, f, h in zip(whole, front, high)])
    put('front-lip', D.has(g, 'molding', 'ribs', 'clips'), (0, 200, 2310), out=(0, -0.1, 0.05))
    c = (770, 236, -1008)
    g = Geo()
    loft(g, BLACK, [[V((x, y, -1006 + d + 0.0009 * (x - 700) ** 2)) for y, d in ((272, 0), (272, -3), (198, -9), (196, -6))] for x in np.linspace(690, 822, 12)])
    loft(g, BLACK, [[V((x, 272 + h, z)) for h, z in ((0, -1007), (-3, -1007), (-3, -980), (0, -980))] for x in np.linspace(690, 822, 6)])
    D.boss(g, BLACK, facing((735, 268, -992), 'down'), 0, 0, 6, 4)
    put('rear-wheel-deflector', D.has(g, 'molding', 'ribs', 'clips'), c, out=(0, -0.1, 0.02))
    put('rear-wheel-deflector-clip', rivet((790, 268.6, -992), (0, -1, 0)), (790, 268, -992), out=(0, -0.05, 0))
    end = roof_end()
    y = lambda x, z: roof(np.array([[x, z]]))[0][0][1]
    pts = [V((x, y(x, z) - 14, z - 14)) for x, z in end[:-1]]
    pts[0].x = 6
    put('spoiler-strip', D.has(tube(Geo(), RUBBER, pts, 2.6, step=14, n=8), 'lip'), pts[2], tailgate, out=(0, 0.05, 0))
    c = V((430, 1444, -1880))
    put('spoiler-seal', lathe(Geo(), FOAM, [(6, -2.5), (12, -2.5), (12, 2.5), (6, 2.5), (6, -2.5)], facing(c, 'up'), 24), c, tailgate, out=(0, 0.05, 0))


# ---------------------------------------------------------------- Hood and fenders


def hood_things(lid):
    top = lambda x, z: hood(np.array([[abs(x), z]], float))
    # A thick quilted mat with a rolled edge, 6 mm below the hood's inner sheet.
    g = Geo()
    rows = []
    xs = np.linspace(-500, 500, 41)
    zs = np.linspace(1512, 1950, 22)
    half = lambda z: 520 - 0.0013 * max(0, z - 1640) ** 2 - 0.0006 * max(0, 1500 - z) ** 2
    verts, n = [], len(xs)
    for low in (0, 1):
        for z in zs:
            for t in np.linspace(-1, 1, n):
                x = t * half(z)
                p, m, *_ = top(x, z)
                rim = min(1, (1 - abs(t)) * half(z) / 14, (z - zs[0]) / 14 + 0.15, (zs[-1] - z) / 14 + 0.15)
                quilt = 2.6 * abs(math.sin(x / 42)) * abs(math.sin(z / 42))
                verts.append(V(p[0] * [1 if x >= 0 else -1, 1, 1]) - V((0, 1, 0)) * (38 + (low * (3 + (8 + quilt) * rim))))
    k = n * len(zs)
    q = lambda i, j: j * n + i
    faces = [(q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j)) for j in range(len(zs) - 1) for i in range(n - 1)]
    rim = [q(i, 0) for i in range(n)] + [q(n - 1, j) for j in range(1, len(zs))] + [q(i, len(zs) - 1) for i in range(n - 2, -1, -1)] + [q(0, j) for j in range(len(zs) - 2, 0, -1)]
    g.add(verts, faces + [tuple(a + k for a in f[::-1]) for f in faces] + [(a, b, b + k, a + k) for a, b in zip(rim, rim[1:] + rim[:1])], 'fabric-black', sharp=60)
    put('hood-insulator', D.has(g, 'grain', 'seams'), (0, 930, 1700), lid, out=(0, -0.2, 0))
    spot = lambda x, z: (V(top(x, z)[0][0] * [1 if x >= 0 else -1, 1, 1]) - V((0, 50.5, 0)), (0, -1, 0))
    many('hood-insulator-clip', lambda a, w: rivet(a, w, 12), [spot(x, z) for x, z in ((-420, 1570), (420, 1570), (0, 1540), (-400, 1760), (400, 1760), (-170, 1925), (170, 1925))], lid)
    # A bent arm on a foot, with the pin between: closed, the arm lies along the bay's edge.
    g = Geo()
    c = V((640, 0, 1300))
    c.y = float(top(640, 1300)[0][0][1]) - 44
    strap_ = [c + V((0, -26, -40)), c + V((0, -20, 0)), c + V((0, 4, 34)), c + V((0, 4, 96))]
    E.bracket(g, STEEL, [c + V((26, -52, -58)), c + V((8, -52, -58)), c + V((6, -14, -40))], 60, (0, 0, 1), 3, [(0, 0.4)])
    E.bracket(g, STEEL, strap_, 26, (1, 0, 0), 3.4, [(2, 0.3), (2, 0.8)])
    lathe(g, 'steel-zinc-plated', [(7, -9), (7, 9), (4, 11)], facing(c + V((0, -26, -40)), 'left'), 18)
    put('hood-hinge', D.has(g, 'pressing', 'bolt', 'rivets'), c + V((0, -26, -40)), out=(0, 0.1, 0))
    put('hood-hinge-pad', lathe(Geo(), RUBBER, [(5, 0), (12, 0), (12, 2), (5, 2), (5, 0)], facing(c + V((0, 6.4, 52)), 'up'), 20), c + V((0, 6, 52)), out=(0, 0.05, 0))
    # On the beam in the middle.
    g = Geo()
    here = facing((0, 742, 2071), 'front')
    slab(g, STEEL, rect(-44, 44, -26, 34, 8, 4), 2.5, here, [circle(-34, -16, 4, 12), circle(34, -16, 4, 12)], 0.5)
    slab(g, STEEL, [V(p) for p in ((-26, 30), (-10, 30), (-6, 4), (6, 4), (10, 30), (26, 30), (22, -20), (-22, -20))], 2.5, shifted(here, 0, 0, 9), (), 0.5)
    slab(g, 'steel-zinc-plated', [V(p) for p in ((-14, -8), (8, -10), (14, 6), (4, 20), (-4, 12), (-12, 8))], 4, shifted(here, 0, 0, 4), [circle(0, 0, 4, 12)], 0.6)
    lathe(g, 'steel-zinc-plated', [(5, 0), (5, 13), (3, 14)], here, 14)
    for x in (-34, 34):
        D.bolt(g, here @ V((x, -16, 2.6)), here.to_3x3() @ V((0, 0, 1)), 6)
    D.body(g, 'paint-black', here, rect(20, 62, 16, 24, 2, 3), 6, 10, 1)
    put('hood-lock', D.has(g, 'pressing', 'bolt', 'rivets', 'springs'), (0, 742, 2071), out=(0, 0, 0.12))
    way = [V(p) for p in ((24, 752, 2076), (110, 776, 2062), (330, 780, 2020), (470, 779, 1990), (566, 752, 1932), (662, 752, 1812), (686, 764, 1700), (690, 790, 1560), (688, 916, 1420), (686, 942, 1290), (664, 916, 1180), (628, 838, 1128), (620, 800, 1112), (622, 770, 1086), (606, 660, 1020), (590, 604, 950))]
    g = tube(Geo(), 'loom-black', way, 3.2, step=16, n=8)
    lathe(g, 'plastic-black', [(5, 0), (6, 4), (6, 22), (4, 26)], bay.toward(way[0], way[1] - way[0]), 14)
    put('hood-lock-cable', D.has(g, 'sleeve', 'ends'), way[5], out=(0.06, 0.05, 0))
    many('hood-lock-cable-clip', snap, [((330, 774, 2020), (0, -1, 0)), ((680, 764, 1702), (-1, 0, 0)), ((678, 944, 1292), (-1, 0, 0))])
    c = V((590, 588, 930))
    g = D.body(Geo(), BLACK, facing(c, 'rear'), rect(-26, 26, -20, 20, 4, 4), 0, 26, 2)
    loft(g, BLACK, [[c + V((x, y - 8, -26 - d)) for x, y in ((-20, -4), (20, -4), (20, 4), (-20, 4))] for d in (0, 14, 22)])
    put('hood-lock-lever', D.has(g, 'molding', 'bolt', 'edges'), c, out=(0, 0, -0.08))
    put('hood-lock-cable-grommet', D.has(lathe(Geo(), RUBBER, [(4, -9), (12, -6), (12, -2), (9, 0), (12, 2), (15, 5), (4, 13)], bay.toward((621, 803, 1113), (0, 0.2, 1)), 20), 'folds'), (621, 803, 1113), out=(0, 0, 0.05))
    put('hood-rod-holder', D.has(block(BLACK, (-250, 790, 1893), (22, 16, 18), 2, 'up'), 'molding', 'clips'), (-250, 790, 1893), out=(0, 0.05, 0))
    put('hood-rod-grommet', lathe(Geo(), RUBBER, [(4.2, -6), (9, -6), (9, 6), (4.2, 6), (4.2, -6)], facing((-684, 775, 1742), 'right'), 18), (-684, 775, 1742), out=(0, 0.05, 0))


def fenders(shell):
    for name, z in (('front-wheel-liner', 1390), ('rear-wheel-liner', -1390)):
        for flip, hand in ((1, 'left'), (-1, 'right')):
            g = Geo()
            shell.wheel_houses(g, (z,), (flip,))
            MADE.add(name)
            node(f'{name}-{hand}', ROOT, car((flip * 780, 700, z)), D.has(g, 'molding', 'ribs', 'clips'), out=[0.25 * flip, 0, 0])
    edge = on('arch-front-b')
    p, n, *_ = ring(edge[[8, 20, 34]])
    many('front-wheel-liner-screw', screw, both([(a - b * 11 + [-14, 0, 0], tuple(V((0, 326 - a[1], 1390 - a[2])).normalized())) for a, b in zip(p, n)]))
    us, vs = np.linspace(u_at(968, 600), u_at(912, 600), 5), np.linspace(345, 880, 24)
    g = patch(GRAIN, us, vs, -26, rib_every=2)
    p, n, *_ = ring(np.array([[us[2], 400], [us[2], 620], [us[2], 850]]))
    put('front-fender-shield', D.has(g, 'molding', 'ribs', 'clips'), p[1], out=(0.12, 0, 0))
    many('front-fender-shield-clip', rivet, both([(a - b * 26, tuple(b)) for a, b in zip(p, n)]))
    q, m, *_ = ring(edge[[14]])
    c = q[0] - m[0] * 9 + [-6, 5, 0]
    put('front-fender-pad', block(FOAM, c, (22, 34, 6), 1.5, 'left'), c, out=(0.05, 0, 0))
    side_ = L['hood-side'][np.argsort(L['hood-side'][:, 2])]
    a = side_[4]
    put('front-fender-cowl-seal', block(FOAM, a + [2, -30, 0], (16, 60, 22), 3, 'up'), a + [2, -30, 0], out=(0, 0.06, 0))
    b = side_[-6]
    put('front-fender-top-guard', D.has(block(BLACK, b + [-8, -74, -70], (26, 50, 30), 3, 'up'), 'molding', 'ribs', 'clips'), b + [-8, -74, -70], out=(0, 0.08, 0))
    q, m, *_ = ring(np.array([[u_at(935, 800), 905]]))
    c = q[0] - m[0] * 14
    put('front-fender-plug', rivet(c, tuple(m[0]), 11), c, out=(0.05, 0, 0))
    p, n, *_ = ring(np.array([[u_at(985, 700), 745], [u_at(975, 500), 470]]))
    many('front-fender-foam', lambda a, w: block(FOAM, a, (26, 26, 10), 2, 'left' if w[0] > 0 else 'right'), both([(a - b * 8, tuple(b)) for a, b in zip(p, n)]))


def front_end(shell):
    g = Geo()
    shell.lock_beam(g)
    MADE.update(('hood-lock-beam', 'radiator-support-side'))
    node('hood-lock-beam', ROOT, car((0, 742, 2046)), D.has(g, 'pressing', 'beads', 'spots', 'holes'), out=[0, 0.15, 0.15])
    for flip, hand in ((1, 'left'), (-1, 'right')):
        g = Geo()
        shell.lamp_support(g, flip)
        node(f'radiator-support-side-{hand}', ROOT, car((flip * 620, 712, 1860)), D.has(g, 'pressing', 'beads', 'spots', 'holes'), out=[0.1 * flip, 0.1, 0])
    put('radiator-support-stay', strap(STEEL, [V((398, 640, 2004)), V((398, 630, 1990)), V((398, 300, 1990)), V((398, 290, 2004))], 34, (1, 0, 0), 2, [(1, 0.1), (1, 0.9)]), (398, 465, 1990), out=(0.1, 0, 0))
    # Between the grille's upper edge and the beam. Its middle is cut out for the lock.
    g = Geo()
    top = L['hood-front'][np.argsort(L['hood-front'][:, 0])]
    fore = lambda x: np.interp(abs(x), top[:, 0], top[:, 2]) - 40
    high = lambda x: np.interp(abs(x), top[:, 0], top[:, 1])
    rear_ = lambda x: 2046 - 0.00042 * x * x + (46 if abs(x) < 66 else 24)
    rows = []
    xs = np.linspace(-440, 440, 45)
    for x in xs:
        z0, z1, y1 = rear_(x), fore(x), high(x) - 22
        rib = 2.2 * (abs((x / 44) % 2 - 1) < 0.35)
        rows.append([(x, 771 + rib, z0), (x, 775 + rib, z0 + (z1 - z0) * 0.35), (x, (775 + y1) / 2 + rib, z0 + (z1 - z0) * 0.7), (x, y1, z1), (x, y1 - 2.4, z1), (x, (775 + y1) / 2 - 2.4, z0 + (z1 - z0) * 0.7), (x, 772, z0 + (z1 - z0) * 0.35), (x, 768, z0)])
    ribbon(GRAIN, rows, g)
    put('front-top-cover', D.has(g, 'molding', 'ribs', 'clips'), (0, 775, 2110), out=(0, 0.2, 0.05))
    many('front-top-cover-rivet', rivet, both([((x, 773.5, rear_(x) + 12), (0, 1, 0)) for x in (110, 250, 390)]))
    under = lambda x, z: float(hood(np.array([[x, z]], float))[0][0][1]) - 30
    for name, x, z, foot in (('hood-stop', 470, 1962, 762), ('radiator-support-cushion', 600, 1856, 722)):
        h = max(14, min(under(x, z), foot + 70) - foot)
        g = lathe(Geo(), RUBBER, [(5, -8), (7, -6), (7, 0), (13, 0), (13, 5), (11, 7), (11, h - 4), (9, h - 1), (0.05, h - 1)], facing((x, foot, z), 'up'), 24)
        put(name, D.has(g, 'folds'), (x, foot, z), out=(0, 0.06, 0))
    g = Geo()
    slab(g, GRAIN, [V(p) for p in ((2026, 250), (2100, 262), (2104, 392), (2072, 404), (2070, 640), (2026, 650))], 2.4, Matrix(((0, 0, 1, 411), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1))), (), 0.5)
    D.ribs(g, GRAIN, Matrix(((0, 0, 1, 413.4), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1))), 2034, 2064, 280, 630, 6, 3)
    put('radiator-side-deflector', D.has(g, 'molding', 'ribs', 'clips'), (412, 450, 2070), out=(0.12, 0, 0.05))
    line = lambda x: np.array([np.interp(x, top[:, 0], top[:, k]) for k in (0, 1, 2)])
    a = line(230)
    put('front-bumper-stay', strap(STEEL, [V((230, 756, 2062)), V((230, 763, 2082)), V((230, a[1] - 30, a[2] - 46)), V((230, a[1] - 30, a[2] - 22))], 40, (1, 0, 0), 2, [(0, 0.5), (2, 0.5)]), (230, 763, 2082), out=(0, 0.1, 0.1))
    put('front-bumper-bracket', strap(STEEL, [V((88, 765, 2050)), V((88, 768, 2076)), V((88, 786, 2100)), V((88, 786, 2126))], 34, (1, 0, 0), 2, [(0, 0.5), (2, 0.5)]), (88, 768, 2076), out=(0, 0.1, 0.1))
    put('front-fender-bracket', strap(STEEL, [V((690, 733, 1700)), V((712, 733, 1700)), V((716, 792, 1700)), V((740, 806, 1700))], 46, (0, 0, 1), 1.8, [(0, 0.5), (2, 0.5)]), (712, 733, 1700), out=(0.06, 0.08, 0))
    put('dash-frame-brace', strap(STEEL, [V((520, 330, 1122)), V((520, 292, 1118)), V((520, 243, 1060)), V((520, 243, 1010))], 60, (1, 0, 0), 2.6, [(0, 0.5), (2, 0.5)]), (520, 292, 1118), out=(0, -0.12, 0.05))


def shell_things():
    put('pillar-foot-bracket', strap(STEEL, [V((772, 330, 962)), V((772, 296, 962)), V((772, 290, 990)), V((800, 290, 992))], 40, (1, 0, 0), 2, [(0, 0.5)]), (772, 300, 965), out=(0.05, 0, 0.05))
    g = strap(STEEL, [V((690, 902, 1200)), V((690, 900, 1150)), V((706, 860, 1108)), V((706, 800, 1100))], 44, (1, 0, 0), 2, [(0, 0.5), (2, 0.6)])
    put('cowl-side-brace', g, (698, 880, 1130), out=(0.05, 0.05, 0.05))
    put('noise-plate', lathe(Geo(), 'foam', [(20, 0), (20, 1.8), (18, 2.4), (0.05, 2.4)], facing((700, 640, 1040), 'left'), 28), (700, 640, 1040), out=(0.04, 0, 0))
    for name, at_, size_ in (('cowl-side-foam', (786, 560, 1000), (30, 50, 44)), ('pillar-foam', (744, 346, -150), (22, 30, 26))):
        put(name, block(FOAM, at_, size_, 4, 'up'), at_, out=(0.05, 0, 0))
    q, m, *_ = ring(np.array([[u_at(-1830, 900), 905]]))
    c = q[0] - m[0] * 9
    put('wheel-house-pad', block('foam', c, (74, 62, 5), 1.4, 'left'), c, out=(0.05, 0, 0))
    # A frame with three soft flaps that lean on it.
    c = V((742, 560, -1905))
    here = facing(c, 'left', 0)
    g = slab(Geo(), BLACK, rect(-62, 62, -44, 44, 6, 4), 14, here, [rect(-54, -2, -36, 36, 3, 3), rect(2, 54, -36, 36, 3, 3)], 1)
    for x in (-28, 28):
        for y in (-24, 0, 24):
            box(sub := Geo(), RUBBER, x - 26, x + 26, y - 12, y + 12, 6, 7.2, 0.3)
            g.put(sub, here)
    put('cabin-vent', D.has(g, 'molding', 'ribs', 'clips'), c, out=(0.12, 0, 0))
    edge = on('arch-rear-b')
    line = edge[(edge[:, 1] > 300) & (edge[:, 1] < 520)]
    line = line[line[:, 0] < on('arch-rear-b')[:, 0].mean()] if (line[:, 0] < on('arch-rear-b')[:, 0].mean()).sum() > 3 else line
    g, p, n = on_skin('plastic-black-gloss', line - [18, 0], flat(22, 0.1, 0.5))
    put('quarter-film', D.has(g, 'print'), p[len(p) // 2], out=(0.03, 0, 0))
    put('front-wall-plug', lathe(Geo(), RUBBER, [(0.05, 3), (17, 3), (20, 1), (20, -1), (15, -2), (17, -6), (13, -8), (0.05, -8)], facing((540, 560, 1119), 'front'), 28), (540, 560, 1119), out=(0, 0, 0.05))
    g = Geo()
    slab(g, STEEL, circle(100, -640, 92, 48), 1.6, Matrix(((1, 0, 0, 0), (0, 0, 1, 444.2), (0, 1, 0, 0), (0, 0, 0, 1))), (), 0.4)
    for t in range(4):
        a = math.radians(45 + 90 * t)
        D.bolt(g, V((100 + 82 * math.cos(a), 446, -640 + 82 * math.sin(a))), V((0, 1, 0)), 5)
    put('fuel-pump-cover', D.has(g, 'molding', 'clips', 'ribs'), (100, 445, -640), out=(0, 0.1, 0))


# ---------------------------------------------------------------- Mouldings, doors, tailgate, mirrors


def mouldings(doors_, tailgate):
    lo = np.array([[u_at(z, 260), 0] for z in np.linspace(930, -985, 60)])
    # Follows the sill, with a shelf on top and a fold at its foot. Its ends lie flush.
    rows = []
    for k, (u, _) in enumerate(lo):
        t = min(1, min(k, 59 - k) / 4)
        prof = [(272, 0.4), (270, 3.2 * t + 0.6), (262, 4.6 * t + 0.6), (240, 5.4 * t + 0.6), (222, 4.4 * t + 0.6), (214, 1.0), (214, -3)]
        p, n, *_ = ring(np.array([[u, v] for v, _ in prof]))
        rows.append([V(a + b * h) for a, b, (_, h) in zip(p, n, prof)])
    g = loft(Geo(), PAINT, rows)
    put('rocker-molding', D.has(g, 'molding', 'clips', 'ribs'), rows[30][3], out=(0.1, 0, 0))
    spot = lambda z, v, deep: ring(np.array([[u_at(z, v), v]]))
    many('rocker-molding-clip', snap, both([(spot(z, 252, 0)[0][0] - spot(z, 252, 0)[1][0] * 1.2, tuple(spot(z, 252, 0)[1][0])) for z in (840, 420, 0, -420, -860)]))
    many('rocker-molding-foot-clip', rivet, both([(spot(z, 214, 0)[0][0] + [-9, -1.5, 0], (0, -1, 0)) for z in (760, 260, -260, -760)]))
    # Strips on both doors' posts, from the belt to the roof.
    a, b = BELT_M, B_TOP
    post = np.linspace(a + (b - a) * 0.05, a + (b - a) * 0.95, 20)
    clips, carry = [], []
    for name, d, side_ in (('front-door-pillar-trim', -24, 'front-door'), ('rear-door-pillar-trim', 24, 'rear-door')):
        g, p, n = on_skin('plastic-black-gloss', post + [d, 0], flat(38, -0.9, 1.0))
        put(name, D.has(g, 'molding', 'clips'), p[10], doors_[f'{side_}-left'], doors_[f'{side_}-right'], out=(0.05, 0, 0))
        clips.append((p[15] - n[15] * 2.4, tuple(n[15])))
        carry.append(side_)
    many('door-pillar-trim-clip', snap, both(clips), [doors_[f'{one}-{hand}'] for hand in ('left', 'right') for one in carry])
    line = ring.onto(DITCH_LINE)
    p, n, *_ = ring(line[[4, 14, 26, 37]] + [0, 1])
    many('roof-molding-clip', snap, both([(a - b * 5, tuple(b)) for a, b in zip(p, n)]))
    q = gate(np.array([[150, 800]]))[0][0] + [0, 0, 20]
    put('rear-plate-cushion', block(RUBBER, q, (18, 18, 7), 2, 'rear'), q, tailgate, out=(0, 0, -0.05))
    p, n, *_ = gate(np.array([[130, 1000], [320, 1010]], float))
    many('tailgate-garnish-clip', snap, both([(a + b * 4, tuple(b)) for a, b in zip(p, n)]), tailgate)
    low = windshield()
    c, m, *_ = glass(np.array([[260, float(np.interp(260, low[:12, 0], low[:12, 1])) - 17]]))
    q = c[0] - m[0] * 9
    put('windshield-stop', block(RUBBER, q, (34, 12, 9), 2, 'up'), q, out=(0, 0.05, 0))


def doors_things(on_):
    for which, front in (('front-door', True), ('rear-door', False)):
        left, right = on_[f'{which}-left'], on_[f'{which}-right']
        hang_ = lambda name, geo, spot, out=(-0.06, 0, 0): put(f'{which}-{name}', geo, spot, left, right, out)
        z0, z1 = (640, -70) if front else (-280, -940)
        line = np.array([level(upper, z) + [0, -20] for z in np.linspace(z0, z1, 26)])
        g, p, n = on_skin(GRAIN, line, [(-11, -33), (-11, -30), (0, -28), (11, -30), (11, -33), (0, -31)])
        hang_('frame-trim', D.has(g, 'molding', 'clips'), p[13])
        edge = np.linspace(BELT_M, B_TOP, 14)[1:-1] + [-46.5 if front else 46.5, 0]
        g, p, n = on_skin('plastic-black-gloss', edge, flat(6, -0.9, -0.5))
        hang_('dark-tape', D.has(g, 'print'), p[6], (0.03, 0, 0))
        zs = np.linspace(820, -80, 34) if front else np.linspace(-210, -760, 22)
        low = [level(on('door-sill') if front else on('door-rear'), z) for z in zs]
        g, p, n = on_skin(RUBBER, np.array(low) + [0, 24], [(-3, -12.5), (-3, -10.5), (5, -10.5), (5, -12.5), (1, -13.5), (-1, -22), (-2.4, -22), (-1.6, -13.5)])
        hang_('dust-seal', D.has(g, 'lip'), p[len(p) // 2], (0, -0.05, 0))
        y = 610
        rear_edge = on('door-mid') if front else on('door-rear')
        u = float(np.interp(y, *rear_edge[np.argsort(rear_edge[:, 1])].T[::-1]))
        q, m, *_ = ring(np.array([[u - 13, y]]))
        c = q[0] - m[0] * 13
        hang_('edge-cushion', lathe(Geo(), RUBBER, [(4, -4), (9, -3), (9, 0), (7, 4), (0.05, 5)], bay.toward(c, tuple(-m[0])), 18), c, (0.03, 0, 0))
        z, y = (150, 744) if front else (-640, 760)
        q, m, *_ = ring(np.array([[u_at(z, y), y]]))
        deep = 100 if front else 74
        c = V(q[0] - m[0] * deep)
        hang_('trim-bracket', strap(STEEL, [c + V((2, 34, 0)), c + V((0, 12, 0)), c + V((-12, 4, 0)), c + V((-12, -26, 0))], 56, (0, 0, 1), 1.8, [(0, 0.5), (2, 0.5)]), c)
        y = 770 if front else 909
        u = float(np.interp(y, *rear_edge[np.argsort(rear_edge[:, 1])].T[::-1]))
        q, m, *_ = ring(np.array([[u - 92, y - 10]]))
        c = V(q[0] - m[0] * 76)
        hang_('lock-cover', D.has(D.body(Geo(), GRAIN, facing(c, 'right'), rect(-34, 34, -52, 52, 8, 4), 0, 5, 2, wall=1.6), 'molding', 'ribs', 'clips'), c)
        h = at(28, 890) if front else at(-1100, 960)
        q, m, *_ = ring(np.array([h + [132, 2]]))
        c = q[0] + m[0] * 1.2
        way = bay.toward(c, tuple(m[0]), (0, 0, 1))
        hang_('handle-cap', D.has(D.body(Geo(), PAINT, way, rect(-14, 14, -12.5, 12.5, 6, 5), -6, 9, 4), 'molding', 'clips'), c, (0.05, 0, 0))
        spots = [ring(np.array([h + [d, 0]])) for d in (-104, 112)]
        many(f'{which}-handle-pad', lambda a, w: D.has(slab(Geo(), RUBBER, rect(-15, 15, -12, 12, 6, 5), 1.4, bay.toward(a, w, (0, 0, 1)), (), 0.3), 'lip'), both([(q[0] - m[0] * 0.2, tuple(m[0])) for q, m, *_ in spots]), [left, left, right, right])
        # In the bend of the rubber, at the door's lower front corner.
        corner = on('door-front')[-1] if front else on('door-mid')[-1]
        q, m, *_ = ring(np.array([corner + [44, 42]]))
        c = q[0] - m[0] * 48
        hang_('weatherstrip-holder', D.has(block(BLACK, c, (40, 26, 5), 1.4, 'left'), 'molding', 'clips'), c, (0.03, 0, 0))
        if front:
            q, m, *_ = ring(np.array([[u_at(885, 940), 948]]))
            c = q[0] - m[0] * 22
            hang_('corner-foam', block(FOAM, c, (24, 40, 14), 3, 'left'), c, (0.03, 0, 0))
            g, p, n = on_skin('plastic-black-gloss', np.array(low)[2:12] + [0, 34], flat(30, 0.1, 0.45))
            hang_('edge-film', D.has(g, 'print'), p[5], (0.03, 0, 0))
            tri = np.array([level(lower, 850) + [0, 14], level(lower, 742) + [0, 12], level(upper, 742) + [0, -26]])
            p, n, *_ = ring(tri)
            g = Geo()
            loops = [[V(a - b * d + (p.mean(0) - a) * s) for a, b in zip(p, n)] for d, s in ((14, 0.0), (20, 0.0), (23, 0.06))]
            loft(g, GRAIN, loops)
            hang_('mirror-corner', D.has(g, 'molding', 'clips'), p.mean(0) - n.mean(0) * 34)
            uv = [on('door-mid')[k] + [-40, 0] for k in (6, 18, 30)]
            many('front-door-weatherstrip-clip', snap, both([(ring(np.array([a]))[0][0] - ring(np.array([a]))[1][0] * 47, tuple(-ring(np.array([a]))[1][0])) for a in uv]), [left] * 3 + [right] * 3)
        else:
            a, b = level(lower, -1180) + [0, 12], level(upper, -1008) + [0, -8]
            g, p, n = on_skin('plastic-black-gloss', np.linspace(a + (b - a) * 0.06, b - (b - a) * 0.06, 16), lambda t: flat(34 - 14 * t, -0.9, 1.0))
            hang_('corner-trim', D.has(g, 'molding', 'clips'), p[8], (0.05, 0, 0))


def tailgate_things(tailgate):
    line = on('rear-glass-side', gate)
    line = line[(line[:, 1] < 1396)]
    g, p, n = on_skin(RUBBER, line[1:] - [3.4, 0], flat(7, -4, 0.7), gate)
    put('rear-window-side-molding', D.has(g, 'molding', 'lip', 'clips'), p[len(p) // 2], tailgate, out=(0.05, 0, -0.05))
    line = on('rear-glass-low', gate)
    line = line[np.argsort(line[:, 0])]
    p, n, *_ = gate(sk.even(line, 14) + [0, 2.6])
    whole = np.vstack([(p * [-1, 1, 1])[::-1], p[1:]]), np.vstack([(n * [-1, 1, 1])[::-1], n[1:]])
    g = ribbon(RUBBER, [[a + np.array([0, h, 0]) + b * o for h, o in ((-2.4, -4), (-2.4, 0.4), (2.4, 0.4), (2.4, -4))] for a, b in zip(*whole)])
    put('rear-window-low-molding', D.has(g, 'molding', 'lip', 'clips'), whole[0][len(p) - 1], tailgate, out=(0, -0.05, -0.05))
    p, n, *_ = gate(np.array([[210, 1106], [480, 1300]], float))
    many('rear-window-spacer', lambda a, w: block(RUBBER, a, (16, 12, 6), 1.2, 'rear'), both([(a - b * 8, tuple(b)) for a, b in zip(p, n)]), tailgate)
    q, m, *_ = gate(np.array([[520, 860]], float))
    c = q[0] - m[0] * 88
    put('tailgate-hole-cover', D.has(D.body(Geo(), GRAIN, facing(c, 'front'), rect(-26, 26, -20, 20, 5, 4), 0, 4, 1.4, wall=1.4), 'molding', 'ribs', 'clips'), c, tailgate, out=(0, 0, 0.05))
    c = (340, 1462, -1800)
    put('tailgate-hinge-pad', block(RUBBER, c, (40, 34, 2.4), 0.8, 'up'), c, out=(0, 0.04, 0))
    q, m, *_ = gate(np.array([[400, 672]], float))
    c = q[0] - m[0] * 13 + [0, 0, 0]
    put('tailgate-guard', block(RUBBER, c, (26, 10, 8), 1.6, 'up'), c, tailgate, out=(0, -0.05, 0))


def mirrors(on_):
    c = V((884, 1004, 862))
    g = lathe(Geo(), BLACK, [(16, -12), (17, -11), (17, 11), (15, 13), (8, 13), (8, 18), (0.05, 18)], facing(c, 'up'), 28)
    D.body(g, BLACK, facing(c + V((0, -2, -18)), 'up'), rect(-9, 9, -10, 10, 2, 3), -10, 8, 1.5)
    D.plug(g, c + V((0, -13, -18)), V((0, -1, 0)), V((0, 0, 1)), 12, 8, 12, 'plastic-white', ways=2, tail=6)
    put('mirror-fold-motor', D.has(g, 'molding', 'plug', 'bolt', 'label'), c, on_['front-door-left'], on_['front-door-right'], out=(0.08, 0, 0))


ROOT = 'outside-fittings'


def build():
    begin((0, 0, 0))
    node(ROOT, **FROM)
    on_ = hang(ROOT, ROOT, ['tailgate', 'hood', 'front-door', 'rear-door'])
    shell = other('body-shell')
    with bay.in_car():
        front_bumper()
        rear_bumper_()
        aprons(on_['tailgate'])
        hood_things(on_['hood'])
        fenders(shell)
        front_end(shell)
        shell_things()
        mouldings(on_, on_['tailgate'])
        doors_things(on_)
        tailgate_things(on_['tailgate'])
        mirrors(on_)
    assert MADE == set(WHAT), (sorted(set(WHAT) - MADE), sorted(MADE - set(WHAT)))


if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'outside-fittings.glb'))
