# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "trimesh", "embreex", "pillow"]
# ///
"""
The car's skins, from "2012 Toyota Prius V" by Nieve5677 (CC BY 4.0, CREDITS.md). Writes skins.npz, laid.json, and pieces.npz.

    nice -n 15 uv run assemblies/body/fit/form.py      # half a minute, needs that car in private/imports/

**Smoothness beats edges.** The whole car is moved by one cubic in space (`Warp`), which brings its gaps to the lines off our photos as well as
something that stiff can. No line pulls at the surface. Then each skin is one spline through the borrowed mesh's corners and their
normals (`through`), and the gaps are drawn on it where the photos have them (`laid` in surface.py).
"""
import sys

import numpy as np
from scipy.spatial import cKDTree

import surface as sf

STEP = 2.0
WHERE = '--where' in sys.argv


def base_of(name):
    """(u range, v range, places at height 0, the way out) of each skin's base. The ring's is the wall around the car."""
    if name == 'ring':
        end = sf.ALONG[-1]

        def base(u, v):
            k = np.clip(u, 0, end)
            path = np.stack([np.interp(k, sf.ALONG, sf.PATH[:, i]) for i in (0, 1)], 1)
            out = np.stack([np.interp(k, sf.ALONG, sf.OUT[:, i]) for i in (0, 1)], 1)
            return np.stack([path[:, 0], v, path[:, 1]], 1), np.stack([out[:, 0], np.zeros(len(u)), out[:, 1]], 1)

        return (0, end), (150, 1620), base
    ranges, place, way = {
        'hood': (((0, 800), (1180, 2300)), lambda u, v, o: (u, o, v), (0, 1, 0)),
        'glass': (((0, 800), (380, 1460)), lambda u, v, o: (u, o, v), (0, 1, 0)),
        'roof': (((0, 680), (-1900, 640)), lambda u, v, o: (u, o, v), (0, 1, 0)),
        'gate': (((0, 780), (600, 1500)), lambda u, v, o: (u, v, o), (0, 0, -1)),
    }[name]
    return *ranges, lambda u, v: (np.stack(place(u, v, np.zeros(len(u))), 1), np.repeat(np.array([way], float), len(u), 0))


class Form:
    def __init__(self, name, pieces, step=STEP):
        """`pieces`: {name: (places, normals, triangles)}. The outermost one counts."""
        import trimesh

        (u0, u1), (v0, v1), base = base_of(name)
        self.u, self.v = np.arange(u0, u1, step), np.arange(v0, v1, step)
        self.names = list(pieces)
        start = np.cumsum([0] + [len(p[0]) for p in pieces.values()])
        p, n = (np.vstack([one[k] for one in pieces.values()]) for k in (0, 1))
        f = np.vstack([one[2] + b for one, b in zip(pieces.values(), start)])
        owner = np.repeat(np.arange(len(pieces)), [len(one[2]) for one in pieces.values()])
        U, V = (a.ravel() for a in np.meshgrid(self.u, self.v, indexing='ij'))
        zero, out = base(U, V)
        far = 700.0 if name == 'ring' else 4000.0
        mesh = trimesh.Trimesh(p, f, process=False)
        places, ray, tri = mesh.ray.intersects_location(zero + out * far, -out, multiple_hits=False)
        bary = trimesh.triangles.points_to_barycentric(p[f[tri]], places)
        # Phong tessellation: the round surface that the corners' normals speak of, and not the flat triangle.
        corner, normal = p[f[tri]], n[f[tri]]
        shift = np.einsum('nij,nij->ni', places[:, None] - corner, normal)
        places = places - 0.6 * np.einsum('ni,ni,nij->nj', bary, shift, normal)
        self.h = np.full(len(U), np.nan)
        self.id = np.full(len(U), -1)
        self.h[ray] = ((places - zero[ray]) * out[ray]).sum(1)
        self.id[ray] = owner[tri]
        self.h, self.id = self.h.reshape(len(self.u), -1), self.id.reshape(len(self.u), -1)

    def edge(self, a, b, reach=9.0):
        """Places midway in the gap between the pieces `a` and the pieces `b`, as (u, v). `b` may also be a (u, v) in an open hole."""
        from scipy.ndimage import distance_transform_edt as far, label

        of = lambda names: np.isin(self.id, [self.names.index(k) for k in names])
        one = of(a)
        if isinstance(b[0], str):
            two = of(b)
        else:
            holes, _ = label(self.id < 0)
            i, j = int((b[0] - self.u[0]) / STEP), int((b[1] - self.v[0]) / STEP)
            two = holes == holes[i, j]
        da, db = far(~one) * STEP, far(~two) * STEP
        near = (np.abs(da - db) < STEP * 1.1) & (da + db < reach + STEP)
        i, j = np.nonzero(near)
        return np.stack([self.u[i], self.v[j]], 1)


# The source's gaps that our lines show too: {line: (pieces on one side, pieces on the other)}. What the facelift moved isn't here.
GAPS = {
    'ring': {
        'door-front': (('fender', 'side', 'sill'), ('front-door',)), 'door-mid': (('front-door',), ('rear-door',)), 'door-sill': (('front-door', 'rear-door'), ('sill',)), 'door-rear': (('rear-door',), ('side', 'sill')),
        'fender-bumper': (('front-bumper',), ('fender',)), 'arch-front-b': (('fender', 'sill'), (1450, 500)), 'arch-rear-b': (('side', 'sill'), (4180, 500)), 'quarter-bumper': (('side',), ('rear-bumper',)),
        'taillamp-front': (('side',), (4830, 1000)), 'dlo-lower': (('fender', 'front-door', 'rear-door', 'side'), ('window-frame',)), 'dlo-upper': (('fender', 'side'), ('window-frame',)), 'hood-side': (('fender',), (1000, 1300)),
        'rear-glass-side': (('side',), ('rear-glass',)),
    },
    'glass': {'pillar-a': (('windshield',), ('side', 'fender'))},
    'gate': {'tailgate-side': (('tailgate',), ('rear-bumper',)), 'tailgate-bottom': (('tailgate',), ('rear-bumper',)), 'rear-glass-low': (('tailgate', 'garnish'), ('rear-glass',)), 'rear-glass-side': (('rear-glass',), ('side',))},
}
NAMES = ('front-bumper', 'side', 'rear-bumper', 'fender', 'front-door', 'rear-door', 'sill', 'pane-back', 'pane-rear', 'pane-front', 'pane-tip', 'window-frame', 'spoiler', 'rear-glass')
PIECES = {'ring': NAMES, 'glass': ('windshield', 'side', 'fender'), 'gate': ('tailgate', 'rear-glass', 'side', 'rear-bumper', 'spoiler')}


class Warp:
    """One slow bend, stretch, and taper of the whole car: a cubic in space, and a few more terms along the car. Mirrored over its middle."""

    POWERS = [(a, b, c) for a in range(4) for b in range(4) for c in range(4) if a + b + c <= 3] + [(0, 0, 4), (0, 1, 3), (1, 0, 3), (1, 1, 2), (0, 0, 5), (0, 1, 4)]
    SIZE = (900, 800, 2300)

    def __init__(self):
        self.c = np.zeros((len(self.POWERS), 3))

    def rows(self, p, d=None):
        x = [p[:, 0] / self.SIZE[0], p[:, 1] / self.SIZE[1] - 1, p[:, 2] / self.SIZE[2]]
        part = lambda k, q: x[k] ** q if d != k else q * x[k] ** max(q - 1, 0) / self.SIZE[k]
        return np.stack([part(0, a) * part(1, b) * part(2, c) for a, b, c in self.POWERS], 1)

    def __call__(self, p, n=None):
        q = p + self.rows(p) @ self.c
        if n is None:
            return q
        turn = np.stack([self.rows(p, k) @ self.c for k in range(3)], 2) + np.eye(3)
        m = np.einsum('nji,nj->ni', np.linalg.inv(turn), n)
        return q, m / np.linalg.norm(m, axis=1, keepdims=True)

    def fit(self, edges, pins, rounds=14):
        """`edges`: {(skin, line): places of that gap in the source}. `pins`: (places, direction, how far to move, how sure)."""
        told = []
        for (skin, name), e in edges.items():
            line = sf.LINES[name]
            along = np.gradient(line, axis=0)
            along /= np.linalg.norm(along, axis=1, keepdims=True)
            if skin == 'ring':
                k = np.array([np.argmin(((sf.PATH - q) ** 2).sum(1)) for q in line[:, [0, 2]]])
                out, deep = np.stack([sf.OUT[k, 0], np.zeros(len(k)), sf.OUT[k, 1]], 1), np.clip(sf.depth_error(name), 8, 40)
            else:
                out, deep = np.repeat([[0, 1.0, 0] if skin != 'gate' else [0, 0, -1.0]], len(line), 0), np.full(len(line), 10.0)
            over = np.cross(along, out)
            over /= np.linalg.norm(over, axis=1, keepdims=True)
            told.append((line, e, over, np.cross(over, along), deep))
        n = len(self.POWERS)
        odd = np.array([a % 2 == 1 for a, _, _ in self.POWERS])
        keep = np.concatenate([odd, ~odd, ~odd])
        hold = np.diag([0.002 * (1 + sum(t)) ** 2 for t in self.POWERS] * 3)
        block = lambda way, m, w: np.hstack([w[:, None] * way[:, [i]] * m for i in range(3)])
        for turn in range(rounds):
            rows, right = [hold], [np.zeros(3 * n)]
            for line, e, over, out, deep in told:
                now = self(e)
                far, j = cKDTree(now).query(line)
                m, r = self.rows(e[j]), line - e[j]
                # A place that no smooth change can reach doesn't pull harder the further off it is.
                w = (far < (90 if turn < 2 else 60)) / (1 + np.abs(((line - now[j]) * over).sum(1)) / 10) ** 0.5 / np.sqrt(len(line) / 10)
                for way, sure in ((over, 4.0), (out, deep)):
                    rows.append(block(way, m, w / sure)), right.append(w / sure * (r * way).sum(1))
            for p, way, by, sure in pins:
                w = np.full(len(p), 1 / sure / np.sqrt(len(p) / 8))
                rows.append(block(np.repeat([way], len(p), 0).astype(float), self.rows(p), w)), right.append(w * by)
            x = np.zeros(3 * n)
            x[keep] = np.linalg.lstsq(np.vstack(rows)[:, keep], np.concatenate(right), rcond=None)[0]
            self.c = x.reshape(3, n).T
        return self


def gaps(car):
    """Where the source has the gaps of `RING` and `FLAT`, as places in space."""
    out = {}
    for name, pairs in GAPS.items():
        form, base = Form(name, {k: car[k] for k in PIECES[name]}), base_of(name)[2]
        for k, (a, b) in pairs.items():
            e = form.edge([p for p in a if p in form.names], b, 9 if name == 'ring' else 14)
            if name == 'gate':
                e = e[(e[:, 0] > 560) & (e[:, 1] > 655)] if k == 'tailgate-side' else e[(e[:, 1] < 660) & (e[:, 0] < 600)] if k == 'tailgate-bottom' else e
            if k == 'pillar-a':
                e = e[(e[:, 0] > 450) & (e[:, 1] > 400)]
            i, j = ((e - [form.u[0], form.v[0]]) / STEP).astype(int).T
            near = [form.h[max(0, a - 5) : a + 6, max(0, b - 5) : b + 6] for a, b in zip(i, j)]
            good = np.array([np.isfinite(w).any() for w in near])
            zero, way = base(*e[good].T)
            out[name, k] = zero + way * np.array([np.nanmedian(w) for w, ok in zip(near, good) if ok])[:, None]
    return out


def pins(car):
    """What the lines don't say, or only vaguely: the published width and height, and the roof's seam, which three photos see."""
    sides = np.vstack([car[k][0] for k in ('front-door', 'rear-door', 'side', 'fender')])
    sides = sides[(sides[:, 0] > 820) & (sides[:, 1] > 600) & (sides[:, 1] < 800)]
    top = car['roof-panel'][0]
    top = top[(np.abs(top[:, 0]) < 80) & (top[:, 2] < 300)]
    crown = np.polynomial.Polynomial.fit(*np.array(ROOF_MIDDLE, float).T, 4)(top[:, 2])
    side = car['side'][0]
    side = side[(side[:, 0] > 0) & (side[:, 1] > 1300)]
    z = np.linspace(300, -1750, 30)
    x, y = (np.interp(-z, -sf.SEAM[:, 2], sf.SEAM[:, k]) for k in (0, 1))
    # Its own edge there, and further back, where the source's pressing runs on over the whole roof, the place as far out as the seam.
    near = side[[np.argmin(((side[:, 0] - a) ** 2 if b < -1150 else side[:, 0] ** 2 / 9) + (side[:, 2] - b) ** 2) for a, b in zip(x, z)]]
    hood = car['hood'][0]
    hood = hood[(np.abs(hood[:, 0]) < 90) & (hood[:, 2] > 1480) & (hood[:, 2] < 2050)]
    # The warp moves it 40 mm to the rear, too.
    lid = np.interp(hood[:, 2] - 40, *np.array(HOOD_MIDDLE, float).T) - hood[:, 1]
    return [(hood, (0, 1, 0), lid, 2.5), (sides[:: len(sides) // 800 + 1], (1, 0, 0), 3.0, 4.0), (top[::5], (0, 1, 0), (crown - top[:, 1])[::5], 3.0), (near, (0, 1, 0), y - near[:, 1], 2.0)]


PANES = tuple(k for k in NAMES if k.startswith('pane'))
# How much of a piece's edge doesn't count, in mm: it rolls in there.
RIM = {'tailgate': 14, 'rear-glass': 14, 'fender': 10, 'side': 10, 'front-door': 14, 'rear-door': 14, 'sill': 17, 'windshield': 14, 'pane-front': 20, 'pane-rear': 20, 'pane-back': 50, 'pane-tip': 32}


def between(p, n, f, step=9.0):
    """
    The corners of a mesh, and places about every `step` mm along its edges, on the round surface that the corners' normals speak of (PN
    triangles). Where triangles are long and a fold runs askew to the grid, the corners alone leave dents between them.
    """
    e = np.unique(np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0)
    a, b, na, nb = p[e[:, 0]], p[e[:, 1]], n[e[:, 0]], n[e[:, 1]]
    d = b - a
    long = np.linalg.norm(d, axis=1)
    good = (long > step * 1.5) & ((na * nb).sum(1) > 0.5)
    a, b, na, nb, d, long = (one[good] for one in (a, b, na, nb, d, long))
    dot = lambda x, y: (x * y).sum(1, keepdims=True)
    p1, p2 = (2 * a + b - dot(d, na) * na) / 3, (2 * b + a + dot(d, nb) * nb) / 3
    mid = na + nb - 2 * dot(d, na + nb) / dot(d, d) * d
    mid /= np.linalg.norm(mid, axis=1, keepdims=True)
    places, ways = [p], [n]
    many = np.round(long / step).astype(int)
    for k in range(1, many.max() if len(many) else 0):
        on = many > k
        t = (k / many[on])[:, None]
        s = 1 - t
        places.append(a[on] * s**3 + 3 * p1[on] * s * s * t + 3 * p2[on] * s * t * t + b[on] * t**3)
        way = na[on] * s * s + 2 * mid[on] * s * t + nb[on] * t * t
        ways.append(way / np.linalg.norm(way, axis=1, keepdims=True))
    return np.vstack(places), np.vstack(ways), np.repeat([1.0, 0.25], [len(p), sum(map(len, places)) - len(p)])


def corners(name, car, use, over=None, least=0.25):
    """The source's mesh on a skin, at its corners and between them: u, v, height, the slopes along both that their normals speak of, how squarely they face out, and how much each counts."""
    from scipy.ndimage import distance_transform_edt as far

    form, out = Form(name, {k: car[k] for k in over or use}), []
    for piece in use:
        mine = form.id == form.names.index(piece)
        # What the car's middle or the grid's end cuts off is no edge.
        deep = far(np.pad(mine, 1, mode='edge'))[1:-1, 1:-1] * STEP
        p, n, sure = between(*car[piece])
        u, v, h = sf.onto(p) if name == 'ring' else (p[:, 0], p[:, 1], -p[:, 2]) if name == 'gate' else (p[:, 0], p[:, 2], p[:, 1])
        i, j = ((u - form.u[0]) / STEP).round().astype(int), ((v - form.v[0]) / STEP).round().astype(int)
        good = (i >= 0) & (j >= 0) & (i < len(form.u)) & (j < len(form.v))
        i, j = i.clip(0, len(form.u) - 1), j.clip(0, len(form.v) - 1)
        if name == 'ring':
            k = np.interp(u, sf.ALONG, np.arange(len(sf.ALONG)))
            at = lambda a: np.stack([np.interp(k, np.arange(len(a)), a[:, q]) for q in (0, 1)], 1)
            o, w = at(sf.OUT), at(sf.WAY)
            bend = np.interp(u, sf.ALONG, np.gradient(np.unwrap(np.arctan2(sf.WAY[:, 0], sf.WAY[:, 1])), sf.ALONG))
            face, a, b = (n[:, [0, 2]] * o).sum(1), (n[:, [0, 2]] * w).sum(1) * (1 + h * bend), n[:, 1]
        else:
            face, a, b = (-n[:, 2], n[:, 0], n[:, 1]) if name == 'gate' else (n[:, 1], n[:, 0], n[:, 2])
        good &= (face > least) & (deep[i, j] > RIM.get(piece, 8)) & (np.abs(form.h[i, j] - h) < 2)
        out.append(np.stack([u, v, h, -a / np.maximum(face, 1e-3), -b / np.maximum(face, 1e-3), face, sure], 1)[good])
    return np.vstack(out)


def through(name, d, u, v, step, stiff, mirror=(), more=None, folds=(), front=0, rounds=2, least=0.05, firm=None, calm=None):
    """
    One spline through the source's corners and normals, as stiff as `stiff`. Where the metal folds sharper than that allows, a second round
    lets it bend there, and only across the fold, but never within 40 mm of the places `calm`. `more(skin)` adds places that aren't the source's, and `folds` are lines where it may bend for free.
    """
    from scipy.ndimage import gaussian_filter

    a, b, h, ha, hb, face, count = d.T
    soft = [None, None]
    for turn in range(rounds):
        skin = sf.Skin(u, v, step=step, mirror=mirror, front=front)
        skin.add(a, b, h, 0.3 / face / count), skin.add(a, b, ha, 0.004 / face**2 / count, du=1), skin.add(a, b, hb, 0.004 / face**2 / count, dv=1)
        if more:
            more(skin)
        for fold in folds:
            skin.crease(*fold)
        skin.solve(stiff, soft=soft, firm=firm)
        off = np.abs(skin(a, b) - h) * face
        turned = [np.degrees(np.abs(skin.pick(a, b, *k) @ skin.c.ravel() - one) * face**2) for k, one in (((1, 0), ha), ((0, 1), hb))]
        mu, mv = ((ax.knots[3:-4] + ax.knots[4:-3]) / 2 for ax in (skin.u, skin.v))
        i, j = np.searchsorted(mu, a).clip(0, len(mu) - 1), np.searchsorted(mv, b).clip(0, len(mv) - 1)
        for k, wide in ((0, (10, 50)), (1, (50, 5))):
            # A fold is a line: what turns more than it should has to do so all along it. One odd corner softens nothing.
            many, sum_ = np.zeros((len(mu), len(mv))), np.zeros((len(mu), len(mv)))
            np.add.at(many, (i, j), 1), np.add.at(sum_, (i, j), turned[k] / 0.25)
            size = (wide[0] / (mu[1] - mu[0]), wide[1] / (mv[1] - mv[0]))
            soft[k] = np.maximum(least, 1 / (1 + (gaussian_filter(sum_, size) / np.maximum(gaussian_filter(many, size), 1e-6)) ** 2))
            if calm is not None:
                near = cKDTree(calm).query(np.stack(np.meshgrid(mu, mv, indexing='ij'), -1).reshape(-1, 2))[0].reshape(many.shape)
                soft[k] = np.maximum(soft[k], np.clip((50 - near) / 15, 0, 1))
    print(f'{name}: {np.sqrt((off**2).mean()):.2f} mm from the source, {np.percentile(off, 99):.1f} at most in 99 of 100, and its normals within {np.sqrt((turned[0]**2 + turned[1]**2).mean()):.2f} degrees')
    if WHERE:
        worst = np.hypot(*turned) + off * 3
        places, k = np.unique(np.round(d[:, :2] / 60).astype(int), axis=0, return_inverse=True)
        most = np.bincount(k.ravel(), worst) / np.bincount(k.ravel())
        for one in np.argsort(-most)[:25]:
            print('   ', (places[one] * 60).tolist(), f'{most[one]:.1f}', (k.ravel() == one).sum())
    return skin


def ring(car):
    """The car's sides, and around its ends the bumpers, in one: so a reflection runs on across each gap."""
    d = corners('ring', car, ['fender', 'side', 'front-door', 'rear-door', 'sill'], NAMES)
    panes = corners('ring', car, list(PANES), NAMES)
    # The panes lie a little deeper than the paint around them.
    panes[:, 2] += 5
    d = np.vstack([d, panes])
    u, v = d[:, 0], d[:, 1]
    # Through the openings for lamps and grille one sees the pressings behind. Above the roof's seam the roof rules.
    good = (u > 850) & (u < 4960) & ((u > 1250) | (v > 700))
    good &= sf.Skin.place(Flat(d[:, 2]), d[:, :2])[:, 0] > np.interp(-sf.Skin.place(Flat(d[:, 2]), d[:, :2])[:, 2], -sf.SEAM[:, 2], sf.SEAM[:, 0]) - 4
    # Beside the spoiler the source's sheets lie over each other, and are creased.
    good &= ((u < 4560) | (v < 1420)) & ((u < 4200) | (v < 1470))
    # The bowls behind the handles are pressed in by build.py, so that windows and inner sheets have a plain skin to go by.
    for name in ('handle-front', 'handle-rear'):
        hu, hv, _ = sf.onto(car[name][0])
        good &= ((u - (hu.min() + hu.max()) / 2) / 165) ** 4 + ((v - (hv.min() + hv.max()) / 2 + 12) / 68) ** 4 > 1
    end = sf.ALONG[-1]
    skin = through('ring', d[good], (0, end), (150, 1620), (8, 3), 0.1, mirror=(0, end - 1e-6), more=sf.ends, folds=sf.folds(), firm=sf.firm, calm=sf.windows())
    rail = [np.stack(sf.onto(line)[:2], 1) for line in (sf.LINES['dlo-upper'], np.vstack([sf.SEAM, pillar(car)]))]
    return skin.finer().combed(*rail).plus(sf.proud)


class Flat:
    """For `place`: heights that are known already."""

    def __init__(self, h):
        self.h, self.u = h, sf.Axis(0, sf.ALONG[-1], 1000)

    def __call__(self, u, v):
        return self.h


def hood(car):
    """
    The source's hood up to where its nose bends down, and on from there as it runs, to the edge that our photos show: the facelift moved the gap by 12 cm, and the
    sheet between goes on straight. Behind the fold in front of the wipers it lies flat, which the source leaves out.
    """
    d = corners('hood', car, ['hood'])
    fold = sf.LINES['hood-fold']
    fold = fold[np.argsort(fold[:, 0])]
    d = d[d[:, 1] > np.interp(d[:, 0], fold[:, 0], fold[:, 2]) + 14]

    def more(skin):
        # How high its middle is at the rear is a guess, and so the source says it at the fold.
        for name, sure in (('hood-front', 3), ('hood-rear', np.linspace(2, 8, len(sf.LINES['hood-rear'])))):
            line = sf.LINES[name]
            skin.add(line[:, 0], line[:, 2], line[:, 1], sure)
        side = sf.LINES['hood-side']
        side = side[(side[:, 2] > sf.LINES['hood-rear'][0, 2]) & (side[:, 2] < np.interp(side[:, 0], fold[:, 0], fold[:, 2]))]
        skin.add(side[:, 0], side[:, 2], side[:, 1], 3)

    skin = through('hood', d, (0, 800), (1180, 2300), (4, 4), 0.1, mirror=(0,), more=more, folds=[(fold[:, [0, 2]], 14, 0.002)])
    # The V is a crisp fold on the real car and a round one in the source, so it gets a low ridge that fades out 150 mm away.
    vee = skin.seen('press-front', sf.VEE)
    vee = np.vstack([vee[0] + (vee[0] - vee[1]) * 1.2, vee])
    back = lambda uv: np.clip((uv[:, 1] - np.interp(uv[:, 0], fold[:, 0], fold[:, 2])) / 260, 0, 1)
    return skin.plus(lambda uv: sf.ridge(uv, vee, V_HIGH, 150) * back(uv) ** 2 * (3 - 2 * back(uv)))


# In mm. By eye, from how hard the light breaks there in photos of black and white cars.
V_HIGH = 2.0


TIP = 0.045
# Its middle comes up by so much, in mm, to where four photos have its upper edge.
MIDDLE = 11
# How far the glass lies below the pillar's edge, in mm: in two photos one sees that much of the far pillar over the glass. At the roof's corner they're level.
STEP_IN = 11


def glass(car):
    d = corners('glass', car, ['windshield'])
    # Tipped by 2.6 degrees as it is: the hood's rear end, and the cowl and wipers with it, are 30 to 40 mm lower on our car than in the source.
    d[:, 2] += MIDDLE - TIP * (d[:, 1] - 750)
    d[:, 4] -= TIP
    # Its foot in the middle is where photos of the engine bay have it (docs/measurements/engine-bay.md), and the cowl with it. So is the edge 600 out: 26 mm higher.
    far = (d[:, 1] - 750).clip(0) / 540
    d[:, 2] -= FOOT_DOWN * far**2
    d[:, 4] -= FOOT_DOWN * 2 * far / 540
    # The source has its sides 25 mm below the pillars, and the tip makes that 45 at the foot. So they come up, and the middle stays.
    edge = pillar(car)
    z = np.arange(460, 1125, 25.0)
    x, y = (np.polyval(np.polyfit((edge[:, 2] - 800) / 300, edge[:, k], 4), (z - 800) / 300) for k in (0, 1))
    side = d[np.argmin((d[:, None, 0] - x + 20) ** 2 + (d[:, None, 1] - z) ** 2, 0)]
    there = side[:, 2] + side[:, 3] * (x - side[:, 0]) + side[:, 4] * (z - side[:, 1])
    lift = np.polynomial.Polynomial.fit(z, y - STEP_IN * np.clip((z - 440) / 260, 0, 1) - 12 * np.clip((z - 950) / 175, 0, 1) ** 2 - there, 3)
    print('glass: its sides raised by', lift(np.arange(500, 1150, 100.0)).round().astype(int).tolist(), 'mm')
    a, v = d[:, 0] / 660, d[:, 1].clip(440, 1200)
    d[:, 2] += lift(v) * np.abs(a) ** POWER
    d[:, 3] += lift(v) * POWER * np.abs(a) ** (POWER - 1) * np.sign(a) / 660
    d[:, 4] += lift.deriv()(v) * (v == d[:, 1]) * np.abs(a) ** POWER
    return through('glass', d, (0, 800), (380, 1460), (16, 16), 0.3, mirror=(0,))


POWER = 2.5
FOOT_DOWN = 8


def gate(car):
    d = corners('gate', car, ['tailgate', 'rear-glass'], (*PIECES['gate'], 'garnish'), 0.15)
    # The walls around the plate turn within 5 mm, which is too tight for this skin. Without them and the corners beside them, it goes down in one soft slope.
    wall = (d[:, 1] > 700) & (d[:, 1] < 930) & (d[:, 0] < 460) & ((np.abs(d[:, 4]) > 0.25) | (np.abs(d[:, 3]) > 0.17))
    d = d[(cKDTree(d[wall][:, :2]).query(d[:, :2])[0] > 17) & (d[:, 5] > 0.4)]
    return through('gate', d, (0, 780), (600, 1500), (4, 4), 0.1, mirror=(0,), front=-1)


def roof(ring, glass):
    """
    David's car has a plain roof, and the source one of glass. So it's three curves: the seam at the sides, the windshield's edge, and its middle, which at the
    rear is what the sky's edge in four photos and the gap in front of the spoiler agree on, within 10 mm (spoiler.py).
    """
    skin = sf.Skin((0, 680), (-1900, 640), step=20, mirror=(0,))
    side, edge = sf.seam(ring), sf.header(glass)
    # Each bump of its edge would be one of the whole roof.
    side[:, 1] = np.polynomial.Polynomial.fit(side[:, 2], side[:, 1], 4)(side[:, 2])
    print('roof: its edge lies', np.round(side[::5, 1] - sf.seam(ring)[::5, 1]).astype(int).tolist(), 'mm above the side panels')
    middle = np.polynomial.Polynomial.fit(*np.array(ROOF_MIDDLE, float).T, 4)
    for z in np.arange(-1900, 300, 60.0):
        x, y = (np.interp(-z, -side[:, 2], side[:, k]) for k in (0, 1))
        t = np.array([0, 0.2, 0.4, 0.6, 0.8])
        skin.add(t * x, np.full(5, z), y + (middle(z) - y) * (1 - t**2.4), 4)
    skin.add(side[:, 0], side[:, 2], side[:, 1], 2)
    # Its rolled edge stays clear of the glass.
    skin.add(edge[:, 0], edge[:, 2], edge[:, 1] + 4, 2)
    return skin.solve(1.5)


# What the hood's own fit (hood.py) and the gaps around it agree on, or the warp would lift it along with the windshield.
HOOD_MIDDLE = [(1400, 1060), (1500, 1054), (1600, 1046), (1700, 1021), (1800, 990), (1900, 955), (2000, 915), (2100, 863)]
ROOF_MIDDLE = [(-1906, 1525), (-1800, 1534), (-1700, 1541), (-1600, 1548), (-1500, 1554.5), (-1400, 1561), (-1300, 1567), (-1050, 1577), (-800, 1582), (-400, 1583), (0, 1554), (300, 1492)]


def carried(car, skins):
    """Small free shapes that sit on the skins go along with the warp, each in one move, so that none of them bends."""
    out = {}
    for name in ('mirror', 'mirror-face', 'mirror-rim', 'mirror-foot', 'handle-front', 'handle-rear', 'spoiler'):
        p, n, f = car[name + ' raw']
        by = car[name][0].mean(0) - p.mean(0)
        if name[:7] == 'mirror-':
            by = car['mirror'][0].mean(0) - car['mirror raw'][0].mean(0)
        print(f'{name}: moved {np.round(by).astype(int).tolist()}')
        out |= {f'{name}_p': (p + by).astype(np.float32), f'{name}_n': n.astype(np.float32), f'{name}_f': f.astype(np.int32)}
    return out


def lowered(car):
    """
    The source's rail over the doors stands 10 to 20 mm higher above the windows than five photos have it, since its glass roof is thicker than sheet. The warp is too
    stiff for that, so the rail alone comes down: not at all at the windows' edge, and all the way at the seam.
    """
    z = np.arange(430, -1100, -30.0)
    side = np.vstack([car[k][0] for k in ('side', 'fender')])
    side = side[(side[:, 0] > 0) & (side[:, 1] > 1300)]
    edge = side[[np.argmin(side[:, 0] ** 2 / 9 + (side[:, 2] - a) ** 2) for a in z]]
    seam = np.interp(-edge[:, 2], -sf.SEAM[:, 2], sf.SEAM[:, 1])
    # The edge is a little further out than the seam, and so a little lower.
    by = np.polynomial.Polynomial.fit([*edge[:, 2], 470, 500, -1250, -1300, -1350], [*(edge[:, 1] - seam + 2).clip(0), 0, 0, 0, 0, 0], 6)
    print('rail: lowered by', by(np.arange(400, -1300, -200.0)).round().astype(int).tolist(), 'mm at its edge')
    top, end = sf.LINES['dlo-upper'], lambda a: np.interp(-a, -edge[:, 2], edge[:, 1])

    def down(p):
        low = np.interp(-p[:, 2], -top[::1 if top[0, 2] > top[-1, 2] else -1, 2], top[::1 if top[0, 2] > top[-1, 2] else -1, 1])
        t = np.clip((p[:, 1] - low) / (end(p[:, 2]) - low), 0, 1.3)
        on = (p[:, 2] < 470) & (p[:, 2] > -1350)
        return np.where(on, by(p[:, 2].clip(-1350, 470)).clip(0) * t**1.5, 0)

    def move(p, n, f):
        d, e = down(p), 1.0
        up, along = ((down(p + np.array(way) * e) - down(p - np.array(way) * e)) / 2 / e for way in ([0, 1, 0], [0, 0, 1]))
        # A normal turns by the inverse of how the places do.
        m = np.stack([n[:, 0], n[:, 1] / (1 - up), n[:, 2] + n[:, 1] / (1 - up) * along], 1)
        return p - np.outer(d, [0, 1, 0]), m / np.linalg.norm(m, axis=1, keepdims=True), f

    return car | {'side': move(*car['side'])}


def pillar(car):
    """The front pillar's edge at the windshield: the source's own, which lies on it in the photos from straight ahead and from the left, and 4 mm further out for two others."""
    out, all_ = [], np.vstack([between(*car[k], step=5.0)[0] for k in ('side', 'fender')])
    for z in np.arange(440, 1130, 15.0):
        p = all_[(np.abs(all_[:, 2] - z) < 6) & (all_[:, 0] > 0) & (all_[:, 1] > 1000)]
        # The pressing folds down there, so it's the highest of the innermost places.
        x = p[:, 0] + 0.2 * (p[:, 2] - z)
        k = np.flatnonzero(x < x.min() + 6)
        k = k[np.argmax(p[k, 1] + 0.44 * (p[k, 2] - z))]
        out.append([x[k] + 4, p[k, 1] + 0.44 * (p[k, 2] - z), z])
    return np.array(out)


def whole():
    """The source, brought to our car's size."""
    import source

    car = source.car()
    car['roof-panel'] = source.named(source.pieces('black'), (-54.4, 143.6, -104.5, 54.4, 162.9, 40.1))[1:]
    car['mirror-face'] = next(one for one in source.pieces('mirror') if one[1][:, 0].min() > 0)[1:]
    edges = gaps(car)
    del edges['glass', 'pillar-a']
    warp = Warp().fit(edges, pins(car))
    return lowered({k: (*warp(p, n), f) for k, (p, n, f) in car.items()}) | {f'{k} raw': one for k, one in car.items()}


if __name__ == '__main__':
    car = whole()
    skins = {'ring': ring(car), 'hood': hood(car), 'glass': glass(car), 'gate': gate(car), 'mask': sf.mask()}
    skins['roof'] = roof(skins['ring'], skins['glass'])
    # The cabin's lining was fitted below the roof as it was before 2027, and hangs there still.
    low = {k: v for k, v in np.load(sf.HERE / 'skins.npz').items() if k.startswith('roof-low')}
    sf.write(skins, sf.HERE / 'laid.json', sf.HERE / 'skins.npz', pillar(car))
    np.savez_compressed(sf.HERE / 'skins.npz', **np.load(sf.HERE / 'skins.npz'), **low)
    np.savez_compressed(sf.HERE / 'pieces.npz', **carried(car, skins))
