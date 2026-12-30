"""
What's inside an airbag: the bag, folded in zigzags, the gas generator (a steel can or tube with its filter and its tablets), and the can that holds both. All hollow, so
that each weighs what it should, and each its own node, so that a bag can come out of its can one day. `here` is a matrix: z points where the bag comes out.

Walls and sizes are guessed, from what such units usually are: nobody publishes this car's. A bag's cloth weighs about 0.24 kg/m² with its coat, and folded tight it's
a block of about 0.6 g/cm³ (blender/weights.json).
"""
import math

from mathutils import Vector

import details as D
from kit import Geo, lathe, loft

STEEL = 'steel-galvanized'


def _cross(a, b, t):
    """How far from the middle a ray at angle `t` meets the line from `a` to `b`. 0: it doesn't."""
    ray, side = Vector((math.cos(t), math.sin(t))), b - a
    det = ray.x * side.y - ray.y * side.x
    if abs(det) < 1e-9:
        return 0
    far, along = (a.x * side.y - a.y * side.x) / det, (a.x * ray.y - a.y * ray.x) / det
    return far if far > 0 and -1e-6 <= along <= 1 + 1e-6 else 0


def inward(outline, by):
    """An outline moved in by `by` mm, whichever way it runs."""
    points = [Vector(tuple(p)[:2]) for p in outline]
    return D.grown(points if D.area(points) > 0 else points[::-1], -by)


def folded(outline, low, high, here, fold=4.0, mat='plastic-white', geo=None, around=0.0):
    """
    A bag folded in zigzags into a block: `outline` in x and y, layers of `fold` mm, whose edges stand out one by one. `around`: the radius of the hole in its middle,
    where it lies around its generator.
    """
    geo = geo or Geo()
    outline = inward(outline, 0)
    n = max(2, round((high - low) / fold))
    rows = []
    for k in range(n):
        z0, z1 = low + (high - low) * k / n, low + (high - low) * (k + 1) / n
        rows += [(1.4, z0), (0.0, z0 + (z1 - z0) * 0.3), (0.0, z0 + (z1 - z0) * 0.7)]
    rows.append((1.4, high))
    if around:
        # Seen from the middle, so that the hole has a point for each of the outline's.
        rays = [math.tau * k / 48 for k in range(48)]
        far = lambda ring, t: max((_cross(ring[k - 1], ring[k], t) for k in range(len(ring))), default=0)
        out = [[here @ Vector((math.cos(t) * far(ring, t), math.sin(t) * far(ring, t), z)) for t in rays] for ring, z in ((D.grown(outline, -by), z) for by, z in rows)]
        hole = [[here @ Vector((math.cos(t) * around, math.sin(t) * around, z)) for t in rays] for z in (high, low)]
        return loft(geo, mat, [*out, *hole, out[0]], (False, False))
    return loft(geo, mat, [[here @ Vector((p.x, p.y, z)) for p in D.grown(outline, -by)] for by, z in rows])


def can(outline, low, high, here, wall=1.2, flange=0.0, holes=(), mat=STEEL, geo=None):
    """A pressed can, open at `high`, with a flat rim of `flange` mm around it. `holes`: middles of the bolts in the rim."""
    geo = geo or Geo()
    outline = inward(outline, 0)
    ring = lambda by, z: [here @ Vector((p.x, p.y, z)) for p in D.grown(outline, by)]
    # Down along the inside, up along the outside, and over the rim.
    rows = [ring(-wall, low + wall), ring(-wall, high)]
    rows += [ring(flange, high), ring(flange, high - wall)] if flange else []
    rows += [ring(0, high - wall), ring(0, low + 3), ring(-2, low)]
    loft(geo, mat, rows)
    for x, y in holes:
        D.bolt(geo, here @ Vector((x, y, high)), here.to_3x3() @ Vector((0, 0, 1)), 6)
    return geo


def generator(radius, low, high, here, wall=2.0, flange=6.0, geo=None):
    """The gas generator of a front airbag: a round steel can of two halves on a rim, with a ring of steel mesh inside that cools the gas, and tablets in its middle."""
    geo = geo or Geo()
    middle, i = (low + high) / 2, radius - wall
    lathe(geo, 'steel-bare', [(0.1, low), (radius - 3, low), (radius, low + 3), (radius, middle - 1), (radius + flange, middle - 1), (radius + flange, middle + 1), (radius, middle + 1), (radius, high - 3), (radius - 3, high), (0.1, high)], here, 40)
    # Its room, seen from within.
    lathe(geo, 'steel-bare', [(0.1, high - wall), (i, high - wall), (i, low + wall), (0.1, low + wall)], here, 40)
    mesh = [(i - 2.5, low + wall + 1), (i - 2.5, high - wall - 1), (i - 4, high - wall - 1), (i - 4, low + wall + 1), (i - 2.5, low + wall + 1)]
    loft(geo, 'iron-machined', [[here @ Vector((r * math.cos(math.tau * k / 32), r * math.sin(math.tau * k / 32), z)) for k in range(32)] for r, z in mesh], (False, False))
    lathe(geo, 'plastic-white', [(0.1, low + wall + 1), (i - 6, low + wall + 1), (i - 6, high - wall - 3), (0.1, high - wall - 3)], here, 24)
    return geo


def tube_generator(radius, long, here, wall=2.5, geo=None, fill=0.6):
    """A gas generator in a long steel tube, for a bag at the roof, the knees, or in a seat: `here`'s z runs along it, from 0 to `long`. `fill`: how much of its length the tablets take."""
    geo = geo or Geo()
    i, neck = radius - wall, 14
    lathe(geo, 'steel-zinc-plated', [(0.1, 0), (radius - 2, 0), (radius, 2), (radius, long - neck), (radius * 0.72, long - 9), (radius * 0.72, long), (0.1, long)], here, 28)
    lathe(geo, 'steel-zinc-plated', [(0.1, long - neck - wall), (i, long - neck - wall), (i, wall), (0.1, wall)], here, 28)
    lathe(geo, 'plastic-white', [(0.1, wall + 1), (i - 1, wall + 1), (i - 1, wall + 1 + (long - 22) * fill), (0.1, wall + 1 + (long - 22) * fill)], here, 20)
    return geo
