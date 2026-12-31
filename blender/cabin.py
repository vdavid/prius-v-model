"""
Molded trim of the cabin: panels that lie flush in one smooth surface, with wells, holes, buttons, grilles, letters, and clips. On top of
kit.py, seats.py (`C`, the car's [left, up, front] in mm), relief.py, and details.py.

    face = Surf([(x, [(x, y, z), …]), …], toward=(0, 0.6, -1))   # through profiles, with the same number of points each
    panel(geo, face, 'plastic-black-grained', [(x, y), …], wells=[…], holes=[…])

A `Surf` is what `relief` calls a skin: (u, v) are mm along its first way (the stations' own number, such as x) and along the profile.
Panels that share one Surf are flush by construction, and their gaps are what their outlines leave.
"""
import math

import numpy as np
from mathutils import Matrix, Vector

import details as more
from kit import Geo, box, lathe, loft, rect, slab
from relief import Relief, Step, relief
from seats import C


def smooth_line(points, n=160):
    """A soft curve through points, in even steps of its length. Overshoots little: its tangents are the shorter neighbor's."""
    p = np.asarray(points, float)
    t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    return hermite(t, p, np.linspace(0, t[-1], n)), t[-1]


def tangents(t, p):
    d = np.diff(p, axis=0) / np.diff(t).reshape((-1,) + (1,) * (p.ndim - 1))
    m = np.empty_like(p)
    m[0], m[-1] = d[0], d[-1]
    h = np.diff(t).reshape((-1,) + (1,) * (p.ndim - 1))
    m[1:-1] = (d[:-1] * h[1:] + d[1:] * h[:-1]) / (h[1:] + h[:-1])
    return m


def hermite(t, p, at):
    at = np.clip(at, t[0], t[-1])
    m = tangents(t, p)
    k = np.clip(np.searchsorted(t, at, 'right') - 1, 0, len(t) - 2)
    shape = (-1,) + (1,) * (p.ndim - 1)
    h = (t[k + 1] - t[k]).reshape(shape)
    s = ((at - t[k]) / (t[k + 1] - t[k])).reshape(shape)
    return (2 * s**3 - 3 * s**2 + 1) * p[k] + (s**3 - 2 * s**2 + s) * h * m[k] + (3 * s**2 - 2 * s**3) * p[k + 1] + (s**3 - s**2) * h * m[k + 1]


class Surf:
    """
    A smooth surface through profiles. `toward` is roughly where one looks at it from. `wraps`: its walls may lean past upright, so which side is
    its face is decided once, in its middle, and not at each place.
    """

    def __init__(self, stations, toward, n=160, wraps=False):
        self.t = np.array([float(s) for s, _ in stations])
        lines = [smooth_line(p, n) for _, p in stations]
        self.long = float(np.mean([l for _, l in lines]))
        self.grid = np.array([l for l, _ in lines])
        self.n = n
        self.toward = np.array(toward, float)
        self.side = 0
        if wraps:
            uv = np.array([[self.t.mean(), self.long / 2]])
            _, n_, a, b = self(uv)
            self.side = float(np.sign((np.cross(a, b) * n_).sum()))

    def place(self, u, v):
        rows = hermite(self.t, self.grid, u)
        f = np.clip(v / self.long, 0, 1) * (self.n - 1)
        k = np.clip(f.astype(int), 1, self.n - 3)
        s = (f - k)[:, None]
        i = np.arange(len(u))
        a, b, c, d = (rows[i, k + o] for o in (-1, 0, 1, 2))
        return b + 0.5 * s * (c - a + s * (2 * a - 5 * b + 4 * c - d + s * (3 * (b - c) + d - a)))

    def __call__(self, uv):
        uv = np.asarray(uv, float).reshape(-1, 2)
        u, v, e = uv[:, 0], uv[:, 1], 0.5
        p = self.place(u, v)
        lo, hi = np.clip(u - e, self.t[0], self.t[-1]), np.clip(u + e, self.t[0], self.t[-1])
        a = (self.place(hi, v) - self.place(lo, v)) / (hi - lo)[:, None]
        lo, hi = np.clip(v - e, 0, self.long), np.clip(v + e, 0, self.long)
        b = (self.place(u, hi) - self.place(u, lo)) / (hi - lo)[:, None]
        n = np.cross(a, b)
        n /= np.linalg.norm(n, axis=1)[:, None]
        if self.side:
            n *= self.side
        else:
            n[n @ self.toward > 0] *= -1
        return p, n, a, b

    def find(self, u, value, axis=1, part=(0, 1)):
        """v where the profile at `u` first passes `value` on an axis, within `part` of its length."""
        v = np.linspace(part[0] * self.long, part[1] * self.long, 400)
        line = self.place(np.full(400, float(u)), v)[:, axis] - value
        k = np.nonzero(line[:-1] * line[1:] <= 0)[0]
        if len(k) == 0:
            return float(v[np.argmin(np.abs(line))])
        k = k[0]
        return float(v[k] + (v[k + 1] - v[k]) * (0 if line[k] == line[k + 1] else line[k] / (line[k] - line[k + 1])))

    def loop(self, outline, axis=1, part=(0, 1), step=25):
        """An outline given as (u, height) in (u, v)."""
        out, m = [], len(outline)
        for i in range(m):
            a, b = np.array(outline[i], float), np.array(outline[(i + 1) % m], float)
            for s in np.arange(0, 1, 1 / max(1, round(np.linalg.norm(b - a) / step))):
                q = a + (b - a) * s
                out.append((q[0], self.find(q[0], q[1], axis, part)))
        return np.array(out)

    def spot(self, u, v, lift=0.0, up=(0, 1, 0)):
        """A matrix on the surface: z toward the viewer, y up, x to the viewer's right."""
        p, n, *_ = self(np.array([[u, v]], float))
        z = (C(*-n[0])).normalized()
        y = C(*up)
        y = (y - z * y.dot(z)).normalized()
        m = Matrix((y.cross(z), y, z)).transposed().to_4x4()
        m.translation = C(*p[0]) + z * lift
        return m

    def on(self, x, y, lift=0.0, axis=1, part=(0, 1)):
        return self.spot(x, self.find(x, y, axis, part), lift)


def panel(geo, face, mat, outline, wells=(), holes=(), thick=2.5, edge=2.5, sunk=0.0, axis=1, part=(0, 1), uv=False, grid=14.0, corner=8.0, clips=0, letters='', back=None, step=9.0, mirror=False):
    """
    A molded panel in `face`. `outline`, `wells`, and `holes` are (u, height) loops, or (u, v) ones with `uv`. A well is
    (loop, how deep, slope[, corner]); a negative depth stands out. `edge`: the round rim. `sunk`: all of it lies this much deeper.
    `clips`: snap hooks on its rear, along the rim.
    """
    lie = (lambda l: np.asarray(l, float)) if uv else (lambda l: face.loop(l, axis, part))
    rim = lie(outline)
    steps = [Step(rim, edge, edge * 1.6, corner, step)] if edge else []
    for loop, deep, soft, *more_ in wells:
        steps.append(Step(lie(loop), -deep, soft, more_[0] if more_ else 6.0, min(step, 6.0)))
    relief(geo, face, mat, rim, Relief(-thick - edge - sunk, *steps), thick, [lie(h) for h in holes], grid, corner, step, back=back, mirror=mirror)
    if clips:
        n = len(rim)
        middle = rim.mean(0)
        for k in range(clips):
            q = rim[int((k + 0.5) * n / clips) % n]
            q = q + (middle - q) / max(1, np.linalg.norm(middle - q)) * 14
            at = face.spot(*q, -thick - sunk - 1)
            more.clip(geo, 'plastic-black', at @ Matrix.Rotation(math.pi, 4, 'Y') @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Translation((0, 5, 0)), long=11)
    if letters:
        more.raised(geo, 'plastic-black', face.spot(*rim.mean(0), -thick - sunk) @ Matrix.Rotation(math.pi, 4, 'Y') @ Matrix.Translation((0, 0, 0.1)), letters, 6, 0.4)
    return more.has(geo, 'molding')


def button(geo, place, wide, high, out=2.5, mat='plastic-black', edge=1.2, label=None, tall=5.0, ink='label-white', radius=2.0, deep=3.0, aside=(0, 0)):
    """A key on `place` (z toward the finger), with its printed letters."""
    more.body(geo, mat, place, rect(-wide / 2, wide / 2, -high / 2, high / 2, radius, 3), -deep, out, edge, draft=1.0)
    if label:
        text(geo, place @ Matrix.Translation((*aside, out)), label, tall, ink)
    return geo


def text(geo, place, words, tall=5.0, ink='label-white'):
    """Printed letters: barely raised, so that they show without a texture."""
    noted = set(geo.details)
    more.raised(geo, ink, place, words, tall, 0.12)
    geo.details = noted
    return geo


def knob(geo, place, radius, high, mat='plastic-black', ring=None, dish=1.0, n=48, ribs=0):
    """A round knob or dial, with a bright ring around its foot."""
    lathe(geo, mat, [(radius, 0), (radius, high - 1.6), (radius - 0.5, high - 0.5), (radius - 1.6, high), (radius * 0.55, high - dish), (0.1, high - dish)], place, n)
    if ring:
        lathe(geo, ring, [(radius + 3.2, -0.5), (radius + 3.2, 1.2), (radius + 2, 2.4), (radius + 0.4, 2.0), (radius + 0.2, 0)], place, n)
    for k in range(ribs):
        put = place @ Matrix.Rotation(2 * math.pi * k / ribs, 4, 'Z') @ Matrix.Translation((radius, 0, high * 0.45))
        box(shape := Geo(), mat, -0.4, 0.6, -0.6, 0.6, -high * 0.35, high * 0.35, 0.2)
        geo.put(shape, put)
    return geo


def prism(geo, mat, place, x0, x1, y0, y1, z0, z1, edge=1.0):
    """A box with broken edges on a place."""
    box(shape := Geo(), mat, x0, x1, y0, y1, z0, z1, min(edge, (x1 - x0) / 2.2, (y1 - y0) / 2.2, (z1 - z0) / 2.2))
    return geo.put(shape, place)


def stitches(geo, points, out, mat='thread-gray', long=4.0, gap=2.2, thick=0.55, aside=0.0, side=None):
    """A line of single stitches along places in the build's frame. `out` points off the leather, for all of it or per point."""
    line = more.along(points, long + gap)
    for k, (p, *_, way, _s) in enumerate(line[:-1]):
        o = Vector(out if not isinstance(out, list) else out[min(len(out) - 1, round(k * (len(out) - 1) / max(1, len(line) - 2)))]).normalized()
        q = p + o * 0.3 + (way.cross(o) * aside)
        f = Matrix((way, o.cross(way), o)).transposed().to_4x4()
        f.translation = q
        box(shape := Geo(), mat, 0, long, -thick, thick, -0.2, thick, 0.25)
        geo.put(shape, f)
    return more.has(geo, 'stitches')
