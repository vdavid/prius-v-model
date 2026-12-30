"""
The treads of this car's own tires, as their makers' photos show them: each block is an outline on the unrolled tread, in mm across and along, laid
around the tire. Called by build.py.

- Bridgestone Turanza T005: brakes-and-wheels/tire-t005-2.jpg, three-quarter from the front, its outer side toward us.
- Continental WinterContact TS 870 P: tire-ts870p-2.png, straight from the front: 4.5 px per mm by its published width. (tire-ts870p-1.webp is another
  tire, the WinterContact 8 S: only its letters' style is of use.)
"""
import math

import numpy as np

import field
from mathutils import Vector


class Around:
    """The tread's surface: `u` mm across along its crown and over the shoulder, `v` mm along at the middle, and how deep below."""

    def __init__(self, radius, offset, side):
        # From the middle outward: (across, below the crown).
        p = np.array([(0, 0), (30, 0.1), (50, 0.55), (66, 1.5), (76, 2.9), (83, 5.6), (89, 10.5), (93, 17), (95.5, 25), (97.5, 33)], float)
        t = np.linspace(0, 1, 8, endpoint=False)[:, None]
        q = np.vstack([p[:1] * [-1, 1] + [-30, 0.1], p, p[-1:] + (p[-1:] - p[-2:-1])])
        fine = np.vstack([0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3) for a, b, c, d in zip(q, q[1:], q[2:], q[3:])] + [p[-1:]])
        self.at = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))])
        self.line, self.radius, self.offset, self.side = fine, radius, offset, side

    def place(self, u, deep):
        a = np.abs(u)
        x, y = (np.interp(a, self.at, self.line[:, k]) for k in (0, 1))
        e = 0.8
        dx, dy = ((np.interp(a + e, self.at, self.line[:, k]) - np.interp(np.maximum(0, a - e), self.at, self.line[:, k])) for k in (0, 1))
        long = np.maximum(1e-9, np.hypot(dx, dy))
        nx, nr = dy / long, dx / long
        s = np.sign(u) * self.side
        return s * (x - nx * deep), self.radius - y - nr * deep, s * nx, nr

    def end(self, across):
        return float(np.interp(across, self.line[:, 0], self.at))


#: Between the blocks hardly any light gets in, which neither studio nor phone works out: so walls and floor have the blackest coat there is.
DARK = 'paint-black'


def blocks(geo, mat, around, count, shapes, deep):
    """`shapes`: (outline, holes) of all blocks of one pitch, in (u, v). They're laid `count` times around."""
    pitch = 2 * math.pi * around.radius / count
    for outline, holes in shapes:
        line = dense(outline)
        holes = [np.asarray(h, float) for h in holes]
        points, faces = field.mesh(line, holes, 9.0, (0.7,))
        loops = [line, *holes]
        off = np.min([field.off(points, one) for one in loops], 0)
        x, r, nx, nr = around.place(points[:, 0], 0.45 * (1 - field.ramp(off, 0, 0.7)))
        turn = points[:, 1] / around.radius
        starts, walls = [], []
        base = len(points)
        for loop in loops:
            starts.append((base, len(loop)))
            base += len(loop)
        down = np.vstack(loops)
        # Shallow over the shoulder, as the grooves run out there.
        floor = deep * (1 - 0.55 * field.ramp(np.abs(down[:, 0]), 78, 98))
        dx_, dr, _, _ = around.place(down[:, 0], floor)
        lx, lr, _, _ = around.place(down[:, 0], 0.45 + 0 * floor)
        low = down[:, 1] / around.radius
        turned = {}
        for k in range(count):
            a = turn + 2 * math.pi * k / count
            c, s = np.cos(a), np.sin(a)
            verts = [Vector(p) for p in np.stack([r * c, r * s, x - around.offset], 1)]
            normals = [Vector(p) for p in np.stack([nr * c, nr * s, nx], 1)]
            told = [f if around.side > 0 else f[::-1] for f in (tuple(f) for f in faces)]
            told = [f if outward(verts, normals, f) else f[::-1] for f in told]
            geo.add(verts, told, mat, normals)
            b = low + 2 * math.pi * k / count
            c, s = np.cos(b), np.sin(b)
            top = np.stack([lr * c, lr * s, lx - around.offset], 1)
            foot = np.stack([dr * c, dr * s, dx_ - around.offset], 1)
            at = 0
            for n, loop in enumerate(loops):
                m = len(loop)
                quads = [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)]
                wall = [Vector(p) for p in np.vstack([top[at : at + m], foot[at : at + m]])]
                if k == 0:
                    # Which way is out? A step to one side of the first edge is in the block, or it isn't.
                    p, q = loop[0], loop[1]
                    left = (p + q) / 2 + np.array([-(q - p)[1], (q - p)[0]]) / np.linalg.norm(q - p) * 0.05
                    inside = field.within(left[None], line)[0] and not (n and field.within(left[None], loop)[0])
                    u, r_, *_ = around.place(left[:1], 0.0)
                    t = left[1] / around.radius
                    step = Vector((r_[0] * math.cos(t), r_[0] * math.sin(t), u[0] - around.offset)) - (wall[0] + wall[1]) / 2
                    way = (wall[quads[0][1]] - wall[0]).cross(wall[quads[0][2]] - wall[0])
                    ups = (wall[0] - wall[m]).normalized()
                    step -= ups * step.dot(ups)
                    turned[n] = (way.dot(step) > 0) == bool(inside)
                geo.add(wall, [q[::-1] if turned[n] else q for q in quads], DARK, sharp=40)
                at += m
    # The grooves' floor.
    us = np.linspace(-around.end(94), around.end(94), 33)
    x, r, *_ = around.place(us, deep * (1 - 0.55 * field.ramp(np.abs(us), 78, 98)) - 0.8)
    n = 160
    ring = [Vector((b * math.cos(2 * math.pi * k / n), b * math.sin(2 * math.pi * k / n), a - around.offset)) for k in range(n) for a, b in zip(x, r)]
    m = len(us)
    faces = [(k * m + i, k * m + i + 1, (k + 1) % n * m + i + 1, (k + 1) % n * m + i) for k in range(n) for i in range(m - 1)]
    a, b, c = (ring[i] for i in faces[0][:3])
    geo.add(ring, faces if (b - a).cross(c - a).dot(Vector((a.x, a.y, 0))) > 0 else [f[::-1] for f in faces], DARK, sharp=60)
    return pitch


def outward(verts, normals, face):
    a, b, c = (verts[i] for i in face[:3])
    return (b - a).cross(c - a).dot(normals[face[0]]) > 0


def dense(outline, step=9.0):
    """An outline with points close enough to follow the tire's round."""
    line = np.asarray(outline, float)
    out = []
    for a, b in zip(line, np.roll(line, -1, 0)):
        n = max(1, math.ceil(np.linalg.norm(b - a) / step))
        out += [a + (b - a) * k / n for k in range(n)]
    return np.array(out)


def sipe(a, b, zigs, high, wide=0.6):
    """A thin wavy cut from a to b, closed at both ends."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way = (b - a) / np.linalg.norm(b - a)
    side = np.array([-way[1], way[0]])
    middle = [a + (b - a) * t + side * high * w for t, w in ((k / zigs, (0 if k in (0, zigs) else (1 if k % 2 else -1))) for k in range(zigs + 1))]
    return np.array([p + side * wide / 2 for p in middle] + [p - side * wide / 2 for p in middle[::-1]])


def turanza(around):
    """
    Four grooves, 64 pitches. Outside is +u. The two inner ribs are cut right through by thin slanted slits, the next one only from its inner side, and
    the outer shoulder's grooves end before they reach the last long groove: that rib stays closed, and quiet.
    """
    count = 64
    p = 2 * math.pi * around.radius / count
    end = around.end(95.5)
    def cut(x0, x1, rise, gap):
        return [(x0, gap / 2), (x1, rise + gap / 2), (x1, rise + p - gap / 2), (x0, p - gap / 2)]
    shapes = [(cut(-49, -25, 11, 1.3), ()), (cut(-16, 14, 13, 1.3), ())]
    # Its slit comes in from the left, and stops after two thirds.
    shapes.append(([(22, 0.7), (32, -1.2), (39, -3.6), (39, -4.6), (47, -6.4), (47, p - 6.4), (39, p - 4.6), (32, p - 2.4), (22, p - 0.7)], ()))
    # The outer shoulder: a groove that gets wider outward, and between two of them the rib is whole.
    shapes.append(([(55.5, 0), (61.5, -0.6), (64, 0.7), (78, 1.4), (end, 1.7), (end, p - 2.0), (78, p - 1.6), (64, p - 1.6), (61.5, p - 0.6), (55.5, p)], ()))
    # The inner shoulder: grooves all through.
    shapes.append(([(-58, 0.9), (-58, p - 0.9), (-80, p - 1.4), (-end, p - 1.8), (-end, 1.4), (-80, 1.2)], ()))
    return count, shapes


def winter(around):
    """
    A narrow rib in the middle, slanted blocks beside it, and broad shoulders, all with wavy sipes; the grooves make a V whose point meets the road
    first. 84 pitches, counted in the photo: 24 mm each.
    """
    count = 84
    p = 2 * math.pi * around.radius / count
    end = around.end(95.5)
    # The middle: joined along, with a short notch from each side at every pitch.
    shapes = [([(-10.5, 0), (-10.5, 0.5), (-5, -0.9), (0, -1.6), (5, -0.9), (10.5, 0.5), (10.5, p - 0.5), (5, p - 1.9), (0, p - 2.6), (-5, p - 1.9), (-10.5, p - 0.5)],
               [sipe((-9.3, d), (9.3, d), 8, 0.7) for d in (5.0, 10.2, 15.4, 19.4)])]
    for s in (-1, 1):
        # Up along the slope: 22 mm along over 25 mm across.
        slope = lambda x: -(abs(x) - 17) * 0.88
        block = [(17, 1.4), (23, slope(23) + 1.7), (42, slope(42) + 1.9), (42, slope(42) + p - 1.6), (23, slope(23) + p - 1.6), (20, slope(20) + p - 2.0), (17, p - 3.6)]
        cuts = [sipe((19.2, slope(19.2) + d), (40, slope(40) + d), 8, 0.7) for d in (6.4, 11.2, 16.0)]
        mirror = lambda pts: np.array([(s * x, y) for x, y in pts])[:: s]
        shapes.append((mirror(block), [mirror(c) for c in cuts]))
        far = lambda x: slope(42) - 4.5 - (x - 47) * 0.17 + 0.0011 * (x - 47) ** 2
        block = [(47, far(47) + 2.2), (62, far(62) + 2.3), (78, far(78) + 2.2), (end, far(end) + 2.0), (end, far(end) + p - 2.0), (78, far(78) + p - 2.2), (62, far(62) + p - 2.3), (47, far(47) + p - 2.2)]
        cuts = [sipe((49.5, far(49.5) + d), (82, far(82) + d), 12, 0.7) for d in (5.6, 9.6, 13.8, 18.2)]
        shapes.append((mirror(block), [mirror(c) for c in cuts]))
    return count, shapes
