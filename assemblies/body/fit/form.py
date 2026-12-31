# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "trimesh", "embreex", "pillow"]
# ///
"""
The car's skins: "2012 Toyota Prius V" by Nieve5677 (CC BY 4.0, CREDITS.md), slid and lifted smoothly until its gaps lie on the lines that
photos of our car show. Writes skins.npz, laid.json, and pieces.npz.

    uv run assemblies/body/fit/form.py      # 90 seconds, needs that car in private/imports/

`Form(name)` sees it as heights over a skin's base, and which piece is where, every 2 mm.
"""
import numpy as np

import surface as sf

STEP = 2.0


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


class Shift:
    """How far a place on our skin has to move to find the same place in the source: smooth, from lines that both have."""

    def __init__(self, pairs, both=False, smooth=3.0, rounds=8, most=70.0):
        from scipy.interpolate import RBFInterpolator
        from scipy.spatial import cKDTree

        if both:
            # The right side pulls as well, so that all is level where the halves meet.
            pairs = [*pairs, *((f'{k} right', a * [-1, 1], b * [-1, 1]) for k, a, b in pairs)]
        ours = [(k, a, cKDTree(b)) for k, a, b in pairs]
        at = np.vstack([a for _, a, _ in ours]) / 100
        move = np.zeros_like(at)
        for turn in range(rounds):
            goal, good = [], []
            k = 0
            for _, a, tree in ours:
                far, j = tree.query(a + move[k : k + len(a)] * 100)
                goal.append((tree.data[j] - a) / 100)
                good.append(far < most / (1 + turn))
                k += len(a)
            goal, good = np.vstack(goal), np.concatenate(good)
            # Between the grid's far ends nothing pulls, so a few weak zeros keep it from running away.
            self.fit = RBFInterpolator(at[good], goal[good], kernel='thin_plate_spline', smoothing=smooth / 100 * (0.3 if turn > 4 else 1), degree=1)
            move = self.fit(at)
        self.left = {}
        for name, a, tree in ours:
            self.left[name] = tree.query(a + self(a))[0]

    def __call__(self, uv):
        return self.fit(np.asarray(uv, float) / 100) * 100


RING = {
    'door-front': (('fender', 'side', 'sill'), ('front-door',)), 'door-mid': (('front-door',), ('rear-door',)), 'door-sill': (('front-door', 'rear-door'), ('sill',)), 'door-rear': (('rear-door',), ('side', 'sill')),
    'fender-bumper': (('front-bumper',), ('fender',)), 'arch-front-b': (('fender', 'sill'), (1450, 500)), 'arch-front-a': (('front-bumper',), (1450, 500)), 'arch-rear-b': (('side', 'sill'), (4180, 500)),
    'arch-rear-a': (('rear-bumper',), (4180, 500)), 'quarter-bumper': (('side',), ('rear-bumper',)), 'taillamp-front': (('side',), (4830, 1000)), 'lamp-back': (('fender',), (720, 830)),
    'dlo-lower': (('fender', 'front-door', 'rear-door', 'side'), ('window-frame',)), 'dlo-upper': (('fender', 'side'), ('window-frame',)), 'pillar-a': (('fender', 'side'), (1000, 1300)), 'hood-side': (('fender',), (1000, 1300)),
    'rear-glass-side': (('side',), ('rear-glass',)),
}

FLAT = {
    'glass': ({'pillar-a': (('windshield',), ('side', 'fender')), 'windshield-upper': (('windshield',), ('roof-edge',))}, ('windshield', 'side', 'fender'), ('windshield',), (0, 2, 1)),
    'roof': ({'windshield-upper': (('side', 'roof-panel'), ('windshield',))}, ('side', 'roof-panel', 'windshield', 'spoiler', 'rear-glass'), ('side', 'roof-panel'), (0, 2, 1)),
    'gate': ({'tailgate-side': (('tailgate',), ('rear-bumper',)), 'tailgate-bottom': (('tailgate',), ('rear-bumper',)), 'rear-glass-low': (('tailgate', 'garnish'), ('rear-glass',)), 'rear-glass-side': (('rear-glass',), ('side',))},
             ('tailgate', 'rear-glass', 'side', 'rear-bumper', 'spoiler'), ('tailgate', 'rear-glass'), (0, 1, 2)),
}


def smooth_nan(h, sigma):
    from scipy.ndimage import gaussian_filter

    good = np.isfinite(h)
    w = gaussian_filter(good.astype(float), sigma)
    out = gaussian_filter(np.where(good, h, 0), sigma) / np.maximum(w, 1e-9)
    return np.where(good, out, np.nan)


def keep(form, names, rim):
    """The heights of some pieces, without the last `rim` mm at their edges, where a panel rolls in."""
    from scipy.ndimage import distance_transform_edt as far

    out = np.full(form.h.shape, np.nan)
    for name in names:
        mine = form.id == form.names.index(name)
        # What the car's middle or the grid's end cuts off is no edge.
        deep = far(np.pad(mine, 1, mode='edge'))[1:-1, 1:-1] * STEP > (rim.get(name, 5) if isinstance(rim, dict) else rim)
        out[deep] = form.h[deep]
    return out


def bridge(r, step, reach=90.0):
    """Fills what's missing in a grid: bends as little as possible near what's there, and is 0 beyond `reach`."""
    from scipy.ndimage import distance_transform_edt as far
    from scipy.sparse import coo_matrix
    from scipy.sparse.linalg import spsolve

    gap = ~np.isfinite(r)
    dist = far(gap) * step
    free = gap & (dist < reach)
    out = np.where(gap, 0.0, r)
    n, m = r.shape
    number = -np.ones(r.shape, int)
    number[free] = np.arange(free.sum())
    i, j = np.nonzero(free)
    # The square of the Laplacian, mirrored at the grid's ends.
    rows, cols, vals = [], [], []
    right = np.zeros(len(i))
    for di, dj, w in [(0, 0, 20), *[(a, b, -8) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))], *[(a, b, 2) for a in (1, -1) for b in (1, -1)], *[(a, b, 1) for a, b in ((2, 0), (-2, 0), (0, 2), (0, -2))]]:
        a, b = np.abs(i + di), np.abs(j + dj)
        a, b = np.where(a > n - 1, 2 * (n - 1) - a, a), np.where(b > m - 1, 2 * (m - 1) - b, b)
        k = number[a, b]
        inside = k >= 0
        rows.append(np.flatnonzero(inside)), cols.append(k[inside]), vals.append(np.full(inside.sum(), float(w)))
        right[~inside] -= w * out[a[~inside], b[~inside]]
    out[free] = spsolve(coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(len(i),) * 2).tocsc(), right)
    return out


def store(h, u, v):
    """Heights on an even grid as our kind of skin: a cubic B-spline through them."""
    from scipy.ndimage import spline_filter

    c = spline_filter(np.pad(h, 1, mode='reflect', reflect_type='odd'), 3, mode='mirror')
    return np.array([u[0], u[-1], len(u) - 1, v[0], v[-1], len(v) - 1]), c.astype(np.float32)


def smoothly(fit, u, v, every=8):
    """A slow, smooth function of (u, v) on the whole grid. Straight steps between its few places would show as facets in the paint."""
    from scipy.interpolate import RectBivariateSpline

    a, b = (np.append(x[::every], x[-1]) if (len(x) - 1) % every else x[::every] for x in (u, v))
    got = np.asarray(fit(np.stack(np.meshgrid(a, b, indexing='ij'), -1).reshape(-1, 2))).reshape(len(a), len(b), -1)
    return np.stack([RectBivariateSpline(a, b, got[..., k])(u, v) for k in range(got.shape[2])], -1)


def sampled(form, h, shift, u, v):
    """The source's heights where our (u, v) grid falls on it."""
    from scipy.ndimage import map_coordinates

    uv = np.stack(np.meshgrid(u, v, indexing='ij'), -1)
    at = ((uv + smoothly(shift, u, v) - [form.u[0], form.v[0]]) / STEP).reshape(-1, 2)
    good = np.isfinite(h)
    w = map_coordinates(good.astype(float), at.T, order=1, cval=0)
    out = map_coordinates(np.where(good, h, 0), at.T, order=1, cval=0)
    return np.where(w > 0.999, out, np.nan).reshape(len(u), len(v))


class Fine:
    """A skin with a knot every 4 mm: a coarse one from surface.py, plus what the form has beyond it. Looks like surface.py's to its callers."""

    def __init__(self, coarse, u, v, h):
        self.front, self.creases = coarse.front, coarse.creases
        self.u, self.v = coarse.u, coarse.v
        self.at, self.c = store(h, u, v)
        self.grid = u, v

    def __call__(self, u, v):
        from scipy.ndimage import map_coordinates

        a, b = self.grid
        return map_coordinates(self.c, [(np.asarray(u) - a[0]) / (a[1] - a[0]) + 1, (np.asarray(v) - b[0]) / (b[1] - b[0]) + 1], order=3, prefilter=False, mode='nearest')

    place, seen = sf.Skin.place, sf.Skin.seen

    def store(self):
        return self.at, self.c


def with_nose(u, v, whole, ring):
    """The nose's own skin, faded into the ring's where both are the same: behind the bumper and above the lamps."""
    skin = sf.nose(ring)
    U, V = np.meshgrid(u, v, indexing='ij')
    part = (U < sf.NOSE[0][1]) & (V < sf.NOSE[1][1])
    soft = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    back = np.interp(V, [220, 370, 652, 736, 1100], [1110, 1110, 1235, 1030, 1220])
    w = soft((back + 60 - U) / 60) * soft((960 - V) / 80)
    out = whole.copy()
    vee = sf.ridge(np.stack([U[part], V[part]], 1), skin.seen('press-front', sf.VEE_LOW), (3.0, 13.0))
    # The fold from the lamp's inner corner to the top of the slot, off a photo of this car.
    vee += sf.ridge(np.stack([U[part], V[part]], 1), [[500, 697], [532, 696], [604, 695], [670, 687], [722, 673], [769, 653]], (2.0, 8.0), 55, 1.5)
    # Above the gap the hood has its own.
    out[part] += w[part] * (skin(U[part], V[part]) + vee - whole[part])
    return out


def with_tail(u, v, whole, ring):
    """The rear bumper's own skin, faded into the ring's above its gap and in front of the wheel."""
    skin = sf.tail(ring)
    U, V = np.meshgrid(u, v, indexing='ij')
    part = (U > sf.TAIL[0][0]) & (V < sf.TAIL[1][1])
    soft = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    w = soft((U - 4180) / 90) * soft((sf.tail_top(U.ravel()).reshape(U.shape) + 55 - V) / 50)
    out = whole.copy()
    out[part] += w[part] * (skin(np.minimum(U[part], sf.ALONG[-1] - 1e-6), V[part]) - whole[part])
    return out


def lift(name, shift, form, high, pairs, axes, sign=1, still=None):
    """How much higher or lower our lines lie than the source there: smooth, since single lines are vague in depth."""
    from scipy.interpolate import RBFInterpolator

    at, miss, sure = [], [], []
    for k, a in pairs:
        err = np.clip(sf.depth_error(k), 40 if k == 'dlo-upper' else 6, 40) if name == 'ring' else np.full(len(a), 8.0)
        height = sf.onto(sf.LINES[k])[2] if name == 'ring' else sf.LINES[k][:, axes[2]] * sign
        for (i, j), h, e, p in zip(((a + shift(a) - [form.u[0], form.v[0]]) / STEP).round().astype(int), height, err, a):
            w = high[max(0, i - 8) : i + 9, max(0, j - 8) : j + 9]
            if np.isfinite(w).sum() > 20:
                at.append(p), miss.append(h - np.nanmedian(w)), sure.append(e)
    if name == 'ring':
        # The roof's edge: single lines of the windows would lift it above the roof itself.
        z = np.linspace(400, -1450, 19)
        edge = np.stack([np.interp(-z, -sf.SEAM[:, 2], sf.SEAM[:, k]) for k in (0, 1)] + [z], 1)
        u, v, h = sf.onto(edge)
        for a, b, c in zip(u, v, h):
            i, j = (np.array([a, b]) + shift(np.array([[a, b]]))[0] - [form.u[0], form.v[0]]) / STEP
            w = high[int(i) - 3 : int(i) + 4, int(j) - 3 : int(j) + 4]
            if np.isfinite(w).sum() > 5 and abs(c - np.nanmedian(w)) < 60:
                at.append([a, b]), miss.append(c - np.nanmedian(w)), sure.append(6.0)
    if still is not None:
        # Where no line says anything, the source's own height stands: the roof's fits the published one within 3 mm.
        at, miss, sure = [*at, *still], [*miss, *np.zeros(len(still))], [*sure, *np.full(len(still), 6.0 if name == 'roof' else 15.0)]
    at, miss, sure = np.array(at), np.array(miss), np.array(sure)
    if name != 'ring':
        at, miss, sure = np.vstack([at, at * [-1, 1]]), np.tile(miss, 2), np.tile(sure, 2)
    fit = RBFInterpolator(at / 100, miss, kernel='thin_plate_spline', smoothing=(sure / 10) ** 2 * (4 if name == 'ring' else 0.6), degree=1)
    left = miss - fit(at / 100)
    print(f'{name}: our lines lie {np.median(miss):.0f} mm out from the source ({np.percentile(miss, 5):.0f} to {np.percentile(miss, 95):.0f}); after a smooth lift, {np.sqrt((left**2).mean()):.1f} mm are left')
    return lambda uv: fit(np.asarray(uv) / 100)


# Our own nose, lamps, and rear bumper: the source is the car before the facelift. Its panels there only serve to find gaps.
RING_KEEP = {'fender': 22, 'side': 12, 'front-door': 4, 'rear-door': 4, 'sill': 5, 'pane-back': 14, 'pane-rear': 14, 'pane-front': 14, 'pane-tip': 14}


def make():
    import source

    car = source.car()
    car['roof-panel'] = source.named(source.pieces('black'), (-54.4, 143.6, -104.5, 54.4, 162.9, 40.1))[1:]
    # Its glass roof stands 17 mm above the painted one, whose published height is 1,575 mm, 1,588 with round tires.
    car['roof-panel'][0][:, 1] -= 17
    names = ('front-bumper', 'side', 'rear-bumper', 'fender', 'front-door', 'rear-door', 'sill', 'pane-back', 'pane-rear', 'pane-front', 'pane-tip', 'window-frame', 'spoiler', 'rear-glass')
    fields, samples = {}, {}
    for name in ('ring', *FLAT):
        pairs, pieces, used, axes = (RING, names, tuple(RING_KEEP), None) if name == 'ring' else FLAT[name]
        form = Form(name, {k: car[k] for k in pieces})
        found = []
        for k, (a, b) in pairs.items():
            if name == 'glass' and k == 'windshield-upper':
                # The roof's edge lies on the glass' own surface, which only the pillars place.
                continue
            e = form.edge([p for p in a if p in form.names], b, 9 if name == 'ring' else 14)
            if name == 'gate':
                e = e[(e[:, 0] > 560) & (e[:, 1] > 655)] if k == 'tailgate-side' else e[(e[:, 1] < 660) & (e[:, 0] < 600)] if k == 'tailgate-bottom' else e
            if k == 'windshield-upper':
                e = e[(e[:, 0] < 600) & (e[:, 1] < 620)]
            if k == 'pillar-a' and name == 'glass':
                e = e[(e[:, 0] > 450) & (e[:, 1] > 400)]
            ours = np.stack(sf.onto(sf.LINES[k])[:2], 1) if name == 'ring' else sf.LINES[k][:, axes[:2]]
            assert len(e), (name, k)
            found.append((k, ours, e))
        if name == 'ring':
            # At its rear end the roof's edge has to slide up along the side, by 30 mm, and not only out.
            z = np.linspace(-1300, -1800, 24)
            edge = np.stack([np.interp(-z, -sf.SEAM[:, 2], sf.SEAM[:, k]) for k in (0, 1)] + [z], 1)
            u_, v_, far = sf.onto(edge)
            ours, top = np.stack([u_, v_], 1), []
            for a, b, c in zip(u_, v_, far):
                # On the source's shoulder, the height at which it is as far in as our edge.
                column = np.where(form.id == names.index('side'), form.h, np.nan)[int(round((a - form.u[0]) / STEP))]
                k = np.flatnonzero((column >= c) & (form.v > b - 70) & (form.v < b + 70))
                top.append([a, form.v[k[-1]] if len(k) else b])
            top = np.array(top)
            from scipy.ndimage import median_filter
            top[:, 1] = median_filter(top[:, 1], 5)
            print('roof edge: the source has it', np.round(top[::4, 1] - ours[::4, 1]).astype(int).tolist(), 'mm higher')
            found.append(('seam', ours, top))
        still = {'roof': [[x, z] for x in range(0, 681, 60) for z in range(-1900, -700, 100)], 'glass': [[x, 1300 - x * x * 1.5e-4] for x in range(0, 641, 40)]}.get(name)
        shift = Shift([*found, *([('still', np.array(still, float), np.array(still, float))] if still else [])], both=name != 'ring')
        print(name, ', '.join(f'{k} {np.median(v):.1f}/{v.max():.0f}' for k, v in shift.left.items() if 'right' not in k))
        level = [(k, a) for k, a, _ in found if k != 'seam']
        if name == 'glass':
            level.append(('windshield-upper', sf.LINES['windshield-upper'][:, [0, 2]]))
        up = lift(name, shift, form, keep(form, [*used, 'rear-bumper'] if name == 'ring' else used, 0), level, axes, -1 if name == 'gate' else 1, still)
        h = smooth_nan(keep(form, used, RING_KEEP if name == 'ring' else 14 if name == 'roof' else 5), 1.0)
        (u0, u1), (v0, v1), _ = base_of(name)
        u, v = np.linspace(u0, u1, round((u1 - u0) / 4) + 1), np.linspace(v0, v1, round((v1 - v0) / 4) + 1)
        got = sampled(form, h, shift, u, v)
        got += smoothly(up, u, v)[..., 0]
        if name == 'ring':
            # The panes lie a little deeper than the paint around them.
            pane = sampled(form, np.where(np.isin(form.id, [form.names.index(k) for k in names if k.startswith('pane')]), 1.0, np.nan), shift, u, v)
            got[np.isfinite(pane)] += 5
            # Through the openings for lamps and grille one sees the pressings behind.
            got[(u < 850) | (u > 4960)] = np.nan
            got[(np.abs(got) > 330) | ((u[:, None] < 1250) & (v[None] < 700))] = np.nan
            # The bowls behind the handles are pressed in by build.py, so that windows and inner sheets have a plain skin to go by.
            for middle, height in ((2811, 885), (3930, 940)):
                got[((u[:, None] - middle) / 112) ** 2 + ((v[None] - height) / 82) ** 2 < 1] = np.nan
        fields[name] = u, v, got, shift, up
        i, j = np.nonzero(np.isfinite(got[::4, ::4]))
        samples[name] = u[::4][i], v[::4][j], got[::4, ::4][i, j]

    from scipy.ndimage import gaussian_filter

    def finer(name, skin):
        """Our coarse skin, with all the source has beyond it, and at the front our own nose."""
        u, v, got, *_ = fields[name]
        flat = np.stack(np.meshgrid(u, v, indexing='ij'), -1).reshape(-1, 2)
        plain = np.asarray(skin(*flat.T)).reshape(got.shape)
        more = bridge(got - plain, 4.0)
        # What was filled in starts at a staircase of the grid, which would show as ripples beside the gaps.
        gap = gaussian_filter((~np.isfinite(got)).astype(float), 3)
        w = np.clip(gap * 2.5, 0, 1)
        whole = plain + (1 - w) * more + w * gaussian_filter(more, 3.5)
        return Fine(skin, u, v, with_tail(u, v, with_nose(u, v, whole, Fine(skin, u, v, whole)), Fine(skin, u, v, whole)) if name == 'ring' else whole)

    # Near the seam the roof follows the side's skin, whose height the photos lifted.
    u, v, h = samples['roof']
    inner = u < np.interp(-v, -sf.SEAM[:, 2], sf.SEAM[:, 0]) - 70
    samples['roof'] = u[inner], v[inner], h[inner]
    skins = sf.make(samples, finer)
    for name in ('glass', 'gate'):
        # The roof stays smooth: the source has a glass one with a seam around it, and this car a plain one.
        skins[name] = finer(name, skins[name])
    # Small free shapes that sit on the skins go along with them.
    carried = {}
    face = next(one for one in source.pieces('mirror') if one[1][:, 0].min() > 0)
    car['mirror-face'] = face[1:]
    for name, on in (('mirror', 'ring'), ('mirror-face', 'ring'), ('mirror-rim', 'ring'), ('mirror-foot', 'ring'), ('handle-front', 'ring'), ('handle-rear', 'ring'), ('spoiler', 'roof')):
        p, n, f = car[name]
        *_, shift, up = fields[on]
        if on == 'ring':
            u, v, h = sf.onto(p)
        else:
            u, v, h = np.abs(p[:, 0]), p[:, 2], p[:, 1]
        at = np.stack([u, v], 1)
        # One move for the whole piece, so that nothing bends, and the mirror's pieces go together.
        if name[:7] != 'mirror-':
            middle = at.mean(0, keepdims=True)
            for _ in range(8):
                middle = at.mean(0) - shift(middle)
            rise = float(up(middle)[0])
            moved = middle[0] - at.mean(0)
        print(f'{name}: moved {np.round(moved).astype(int).tolist()} along the skin, {rise:.0f} out')
        way = {'ring': np.array([[0, 0, -moved[0]]]) + [[0, moved[1], 0]] + [[rise, 0, 0]], 'roof': np.array([[0, rise, moved[1]]])}[on]
        carried |= {f'{name}_p': (p + way).astype(np.float32), f'{name}_n': n.astype(np.float32), f'{name}_f': f.astype(np.int32)}
    return skins, carried


def crown(at, c):
    """
    How much to raise the roof's rear end, for the coefficients of its skin: the source's is nearly flat there, with a dent of 12 mm beside the seam. Its middle
    at the end is what the sky's edge in four photos and the gap in front of the spoiler agree on, within 10 mm (spoiler.py). The seam stays.
    """
    from scipy.interpolate import PchipInterpolator

    u0, u1, nu, v0, v1, nv = at
    u, v = u0 + (np.arange(c.shape[0]) - 1) * (u1 - u0) / nu, v0 + (np.arange(c.shape[1]) - 1) * (v1 - v0) / nv
    middle = PchipInterpolator([-1960, -1906, -1800, -1700, -1600, -1500, -1400, -1300], [1518, 1525, 1534, 1541, 1548, 1554.5, 1561, 1567])
    out = c.copy()
    for k in np.flatnonzero(v < -1000):
        z = max(v[k], -1960.0)
        edge = np.interp(max(z, -1800.0), v, c[int(np.argmin(np.abs(u - 495)))]) + 0.06 * min(0.0, z + 1800)
        top = middle(min(z, -1300.0)) + max(0.0, z + 1300) * 0.05
        t = np.clip(-(z + 1050) / 450, 0, 1)
        out[:, k] += t * t * (3 - 2 * t) * np.where(u < 495, edge + (top - edge) * (1 - np.clip(np.abs(u) / 495, 0, 1) ** 2.6) - c[:, k], np.clip((560 - u) / 65, 0, 1) * (edge - c[int(np.argmin(np.abs(u - 495))), k]))
    return out


if __name__ == '__main__':
    skins, carried = make()
    sf.write(skins, sf.HERE / 'laid.json', sf.HERE / 'skins.npz')
    np.savez_compressed(sf.HERE / 'pieces.npz', **carried)
    stored = dict(np.load(sf.HERE / 'skins.npz'))
    # The cabin's lining was fitted below the roof as it was, and hangs there still.
    stored['roof-low_at'], stored['roof-low_c'] = stored['roof_at'], stored['roof_c']
    stored['roof_c'] = crown(stored['roof_at'], stored['roof_c'].astype(float)).astype(stored['roof_c'].dtype)
    np.savez_compressed(sf.HERE / 'skins.npz', **stored)
