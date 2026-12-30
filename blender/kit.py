"""
What the assemblies' Blender scripts share: drawing, materials, named nodes, and the export. See CLAUDE.md beside this.

Sizes are millimeters in the assembly's own frame: X to the car's rear, Y to its right, Z up. `begin` says which place in
it becomes the file's origin. The file itself is in meters, y up, front +z, and the car's left +x.
"""
import difflib
import json
import math
import os
import subprocess
import sys
import tempfile

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- Sizes

GRADES = {}


def size(value, grade, note=''):
    """A size with how sure it is: `published` (Toyota), `measured` (off photos, about 10 mm), or `guessed`."""
    assert grade in ('published', 'measured', 'guessed')
    GRADES.setdefault(grade, []).append(note)
    return value


# ---------------------------------------------------------------- Materials: by name, from materials/materials.json

with open(os.path.join(HERE, '../materials/materials.json'), encoding='utf8') as file:
    MATERIALS = json.load(file)['materials']


def grained(mat):
    """Whether its full version has grooves that run a certain way, so that the mesh needs texture coordinates. dress.mjs lays the other textures."""
    return mat.startswith('label:') or 'anisotropy' in MATERIALS[mat] or MATERIALS[mat].get('ownUv', False)


# ---------------------------------------------------------------- Drawing

origin = Vector()


def begin(zero):
    """Empties Blender. `zero` is the place in the assembly's frame that becomes the file's origin."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    origin.xyz = zero


def to_blender(p):
    """The assembly's frame to Blender's, which the glTF exporter turns into y up, front +z, and the car's left +x."""
    return Vector((origin.y - p[1], p[0] - origin.x, p[2] - origin.z)) / 1000


class Geo:
    """Triangles with a normal per corner, by material. `uvs`: texture coordinates in mm per face, or None: `mesh_of` finds some."""

    def __init__(self):
        self.verts, self.faces, self.normals, self.mats, self.uvs = [], [], [], [], []
        self.details = set()  # what details.py added, for the look check

    def add(self, verts, faces, mat, normals=None, sharp=40, uvs=None):
        """`normals` is one per vertex. Without it, big faces win over the bevels beside them, up to `sharp` degrees."""
        if mat not in MATERIALS and not mat.startswith('label:'):
            raise KeyError(f'{mat} is not in materials/materials.json. Close: ' + ', '.join(difflib.get_close_matches(mat, MATERIALS, 5, 0.3)))
        base = len(self.verts)
        verts = [Vector(v) for v in verts]
        self.verts += verts
        flat, spread = [], []
        for face in faces:
            n = Vector()
            for i in range(1, len(face) - 1):
                n += (verts[face[i]] - verts[face[0]]).cross(verts[face[i + 1]] - verts[face[0]])
            spread.append(n)
            flat.append(n.normalized())
        around = {}
        if normals is None:
            for k, face in enumerate(faces):
                for v in face:
                    around.setdefault(v, []).append(k)
        limit = math.cos(math.radians(sharp))
        for k, face in enumerate(faces):
            if flat[k].length < 0.5:
                continue
            self.faces.append([base + v for v in face])
            self.mats.append(mat)
            self.uvs.append(uvs[k] if uvs else None)
            if normals:
                self.normals.append([Vector(normals[v]) for v in face])
            else:
                self.normals.append([sum((spread[j] for j in around[v] if flat[j].dot(flat[k]) > limit), Vector()).normalized() for v in face])
        return self

    def put(self, other, place):
        """Another shape, moved by a matrix."""
        base = len(self.verts)
        turn = place.to_3x3().inverted().transposed()
        flip = place.determinant() < 0
        self.verts += [place @ v for v in other.verts]
        for face, normals, mat, uvs in zip(other.faces, other.normals, other.mats, other.uvs):
            step = -1 if flip else 1
            self.faces.append([base + v for v in face][::step])
            self.normals.append([(turn @ n).normalized() for n in normals][::step])
            self.mats.append(mat)
            self.uvs.append(uvs and uvs[::step])
        self.details |= other.details
        return self


def turned(geo, center, axis, mats=('iron-machined', 'aluminum-machined')):
    """
    Lets the grooves of turned metal run around an axis, on everything of `mats` that's in `geo` so far. `lathe` does it by
    itself; this is for a disc made with `slab`, or a bore. Call it before `mesh_of`.
    """
    center, axis = Vector(center), Vector(axis).normalized()
    side = axis.orthogonal().normalized()
    up = axis.cross(side)
    # One length around for all, so that the grooves are circles and meet at the seam.
    far = max(((v - center) - axis * (v - center).dot(axis)).length for v in geo.verts)
    for k, face in enumerate(geo.faces):
        if geo.mats[k] not in mats:
            continue
        spots = [geo.verts[i] - center for i in face]
        turns = [math.atan2(p.dot(up), p.dot(side)) / (2 * math.pi) for p in spots]
        turns = [t + 1 if max(turns) - t > 0.5 else t for t in turns]
        geo.uvs[k] = [(t * around(far), (p - axis * p.dot(axis)).length + p.dot(axis)) for t, p in zip(turns, spots)]
    return geo


def around(radius):
    """A circle's length in mm, rounded to whole textures of 8 mm."""
    return max(1, round(2 * math.pi * radius / 8)) * 8


def frame(origin, a, b):
    """A matrix whose x and y lie along `a` and `b`, and z along their normal."""
    a, b = Vector(a).normalized(), Vector(b).normalized()
    c = a.cross(b)
    m = Matrix((a, b, c)).transposed().to_4x4()
    m.translation = Vector(origin)
    return m


def fillet(points, radius, steps=4):
    """A polygon with round corners. `radius` is one for all, or one per corner."""
    out = []
    n = len(points)
    radii = radius if isinstance(radius, (list, tuple)) else [radius] * n
    for i in range(n):
        p, before, after = Vector(points[i]), Vector(points[i - 1]), Vector(points[(i + 1) % n])
        a, b = (before - p).normalized(), (after - p).normalized()
        half = math.acos(max(-1, min(1, a.dot(b)))) / 2
        if radii[i] <= 0 or half > math.pi / 2 - 0.02:
            out.append(p)
            continue
        reach = min(radii[i] / math.tan(half), (before - p).length * 0.49, (after - p).length * 0.49)
        r = reach * math.tan(half)
        middle = p + (a + b).normalized() * (r / math.sin(half))
        start, end = p + a * reach - middle, p + b * reach - middle
        turn = start.angle_signed(end)
        for k in range(steps + 1):
            t = -turn * k / steps
            out.append(middle + Vector((start.x * math.cos(t) - start.y * math.sin(t), start.x * math.sin(t) + start.y * math.cos(t))))
    return out


def rect(x0, x1, y0, y1, radius=0, steps=4):
    return fillet([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], radius, steps) if radius else [Vector(p) for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]


def circle(x, y, r, n=14):
    return [Vector((x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n))) for k in range(n)]


def area(points):
    return sum(points[i - 1].x * points[i].y - points[i].x * points[i - 1].y for i in range(len(points))) / 2


def shrink(points, by):
    """The outline moved inward."""
    sign = 1 if area(points) > 0 else -1
    out = []
    n = len(points)
    for i in range(n):
        a, b = (points[i] - points[i - 1]).normalized(), (points[(i + 1) % n] - points[i]).normalized()
        na, nb = Vector((-a.y, a.x)) * sign, Vector((-b.y, b.x)) * sign
        m = (na + nb).normalized()
        out.append(points[i] + m * (by / max(0.4, m.dot(na))))
    return out


def inside(points, x, y):
    hit = False
    for i in range(len(points)):
        a, b = points[i - 1], points[i]
        if (a.y > y) != (b.y > y) and x < (b.x - a.x) * (y - a.y) / (b.y - a.y) + a.x:
            hit = not hit
    return hit


def depth_in(points, x, y):
    """How far a place lies inside an outline; negative outside."""
    best = 1e9
    for i in range(len(points)):
        a, b = points[i - 1], points[i]
        dx, dy = b.x - a.x, b.y - a.y
        t = max(0, min(1, ((x - a.x) * dx + (y - a.y) * dy) / ((dx * dx + dy * dy) or 1)))
        best = min(best, (x - a.x - t * dx) ** 2 + (y - a.y - t * dy) ** 2)
    return math.sqrt(best) * (1 if inside(points, x, y) else -1)


class Press:
    """A field pressed into (or out of) a sheet: `height` within `outline`, over a slope `slope` wide."""

    def __init__(self, outline, height, slope=6):
        self.outline, self.height, self.slope = [Vector(p) for p in outline], height, slope
        xs, ys = [p.x for p in self.outline], [p.y for p in self.outline]
        self.box = min(xs), max(xs), min(ys), max(ys)

    def lines(self):
        return [self.outline if t == 0 else shrink(self.outline, self.slope * t) for t in (0, 0.3, 0.7, 1)]

    def at(self, x, y):
        if not (self.box[0] <= x <= self.box[1] and self.box[2] <= y <= self.box[3]):
            return 0
        t = max(0, min(1, depth_in(self.outline, x, y) / self.slope))
        return self.height * t * t * (3 - 2 * t)


class Profile:
    """A bent sheet seen from its edge: (a, b) corners with a bend radius each. `v` runs along it."""

    def __init__(self, points, radii, steps=4, outward=1):
        self.at_points = []
        n = len(points)
        for i in range(n):
            if 0 < i < n - 1 and radii[i]:
                self.at_points += fillet([points[i - 1], points[i], points[i + 1]], [0, radii[i], 0], steps)[1:-1]
            else:
                self.at_points.append(Vector(points[i]))
        self.v = [0]
        for i in range(1, len(self.at_points)):
            self.v.append(self.v[-1] + (self.at_points[i] - self.at_points[i - 1]).length)
        ways = [(self.at_points[i + 1] - self.at_points[i]).normalized() for i in range(len(self.at_points) - 1)]
        self.ways = []
        for i in range(len(self.at_points)):
            # At the ends of a bend the sheet is still straight.
            near = [w for w, span in ((ways[i - 1] if i else None, i - 1), (ways[i] if i < len(ways) else None, i)) if w]
            spans = [(self.at_points[k + 1] - self.at_points[k]).length for k in (i - 1, i) if 0 <= k < len(ways)]
            if len(near) == 2 and max(spans) > 3 * min(spans):
                self.ways.append(near[spans.index(max(spans))])
            else:
                self.ways.append(sum(near, Vector((0, 0))).normalized())
        self.outward = outward
        self.length = self.v[-1]

    def get(self, v):
        v = max(0, min(self.length, v))
        i = max(0, min(len(self.v) - 2, next((k for k in range(len(self.v) - 1) if self.v[k + 1] >= v), len(self.v) - 2)))
        t = (v - self.v[i]) / (self.v[i + 1] - self.v[i])
        way = self.ways[i].lerp(self.ways[i + 1], t).normalized()
        return self.at_points[i].lerp(self.at_points[i + 1], t), way, Vector((way.y, -way.x)) * self.outward

    def where(self, axis, value, after=0):
        """`v` of the first place whose a (0) or b (1) is `value`."""
        for i in range(len(self.v) - 1):
            p, q = self.at_points[i][axis], self.at_points[i + 1][axis]
            if self.v[i + 1] > after and min(p, q) <= value <= max(p, q) and p != q:
                return self.v[i] + (value - p) / (q - p) * (self.v[i + 1] - self.v[i])
        raise ValueError(value)


def sheet(geo, mat, outline, place, presses=(), holes=(), profile=None, rolls=None, rim=1.2, extra=()):
    """
    A pressed steel sheet. Its points lie only where the metal bends, so it stays light, and its normals come from
    the pressed heights themselves. `place(u, a, b)` puts it into the pack; `rolls` is (from, to, radius): round edges along u.
    """
    outline = [Vector(p) for p in outline]
    holes = [[Vector(p) for p in hole] for hole in holes]
    geo.details |= {'pressing', *(['beads'] if presses else []), *(['holes'] if holes else [])}
    loops = [outline, *holes, *extra]
    for press in presses:
        loops += press.lines()
    points, edges = [], []
    for loop in loops:
        base = len(points)
        points += [Vector((p.x, p.y)) for p in loop]
        edges += [(base + i, base + (i + 1) % len(loop)) for i in range(len(loop))]
    us, vs = [p.x for p in outline], [p.y for p in outline]
    u0, u1, v0, v1 = min(us) - 1, max(us) + 1, min(vs) - 1, max(vs) + 1

    def line(a, b):
        edges.append((len(points), len(points) + 1))
        points.extend([Vector(a), Vector(b)])

    if profile:
        for v in profile.v[1:-1]:
            line((u0, v), (u1, v))
    if rolls:
        lo, hi, r = rolls
        for k in (0.03, 0.15, 0.4, 0.7, 1):
            line((lo + r * k, v0), (lo + r * k, v1))
            line((hi - r * k, v0), (hi - r * k, v1))

    def height(u, v):
        h = sum(press.at(u, v) for press in presses)
        if rolls:
            for d in (u - rolls[0], rolls[1] - u):
                if d < rolls[2]:
                    x = rolls[2] - max(0, d)
                    h -= rolls[2] - math.sqrt(max(0, rolls[2] ** 2 - x * x))
        return h

    flat = profile or None

    def surface(u, v):
        (p, _, n) = flat.get(v) if flat else (Vector((v, 0)), None, None)
        h = height(u, v)
        return Vector(place(u, p.x + n.x * h, p.y + n.y * h)) if flat else Vector(place(u, v, h))

    found, _, tris, *_ = delaunay_2d_cdt(points, edges, [], 0, 1e-4)

    def within(x, y):
        return inside(outline, x, y) and not any(inside(hole, x, y) for hole in holes)

    kept = [t for t in tris if within(sum(found[i].x for i in t) / 3, sum(found[i].y for i in t) / 3)]
    used = sorted({i for t in kept for i in t})
    index = {old: new for new, old in enumerate(used)}
    verts, normals = [], []
    # The slope comes from the heights, never from the points: their rounding would show as facets on a flat, shiny sheet.
    e = 0.004
    zero = Vector(place(0, 0, 0))
    du = Vector(place(1, 0, 0)) - zero
    for i in used:
        u, v = found[i]
        verts.append(surface(u, v))
        way, n = flat.get(v)[1:] if flat else (Vector((1, 0)), Vector((0, 1)))
        hu = max(-6, min(6, (height(u + e, v) - height(u - e, v)) / (2 * e)))
        hv = (height(u, v + e) - height(u, v - e)) / (2 * e)
        dn, dt = Vector(place(0, n.x, n.y)) - zero, Vector(place(0, way.x, way.y)) - zero
        normals.append((dn - du * hu - dt * hv).normalized())
    faces = []
    for t in kept:
        a, b, c = (index[i] for i in t)
        n = (verts[b] - verts[a]).cross(verts[c] - verts[a])
        faces.append((a, b, c) if n.dot(normals[a] + normals[b] + normals[c]) > 0 else (a, c, b))
    geo.add(verts, faces, mat, normals)
    if rim:
        # The cut edge, so that the sheet doesn't look like paper.
        count = {}
        for f in faces:
            for i in range(3):
                pair = (f[i], f[(i + 1) % 3])
                count[pair] = True
        for (a, b) in [p for p in count if (p[1], p[0]) not in count]:
            out = (verts[b] - verts[a]).cross(normals[a]).normalized()
            geo.add([verts[a], verts[b], verts[b] - normals[b] * rim, verts[a] - normals[a] * rim], [(1, 0, 3, 2)], mat, [out] * 4)
    return geo


def box(geo, mat, x0, x1, y0, y1, z0, z1, bevel=1.5, steps=1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((x0 + (v.co.x + 0.5) * (x1 - x0), y0 + (v.co.y + 0.5) * (y1 - y0), z0 + (v.co.z + 0.5) * (z1 - z0)))
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=steps, profile=0.5, affect='EDGES')
    bm.verts.index_update()
    geo.add([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], mat, sharp=70)
    bm.free()
    return geo


def slab(geo, mat, outline, thick, place, holes=(), bevel=0.8, both=True):
    """A flat shape with a thickness and broken edges. `place` is a matrix: the outline in x and y, `thick` along z."""
    outline = [Vector(p) for p in outline]
    if area(outline) < 0:
        outline.reverse()
    holes = [list(map(Vector, h)) for h in holes]
    holes = [h if area(h) < 0 else h[::-1] for h in holes]
    loops = [outline, *holes]
    verts, faces, small = [], [], []
    for loop in loops:
        n = len(loop)
        # A hole grows where the outline shrinks.
        tight = shrink(loop, bevel) if loop is outline else shrink(loop, -bevel)
        base = len(verts)
        rows = [(tight if both else loop, 0), (loop, bevel if both else 0), (loop, thick - bevel), (tight, thick)]
        for points, z in rows:
            verts += [Vector((p.x, p.y, z)) for p in points]
        for row in range(3):
            if row == 0 and not both:
                continue
            for i in range(n):
                j = (i + 1) % n
                faces.append((base + row * n + i, base + row * n + j, base + (row + 1) * n + j, base + (row + 1) * n + i))
        small.append((base, n))
    for row, flip in ((0, True), (3, False)):
        if row == 0 and not both:
            continue
        ids, points, edges = [], [], []
        for base, n in small:
            start = len(points)
            ids += range(base + row * n, base + (row + 1) * n)
            points += [Vector((verts[base + row * n + i].x, verts[base + row * n + i].y)) for i in range(n)]
            edges += [(start + i, start + (i + 1) % n) for i in range(n)]
        found, _, tris, origin, *_ = delaunay_2d_cdt(points, edges, [], 0, 1e-5)
        cuts = [[points[k] for k in range(sum(n for _, n in small[:h]), sum(n for _, n in small[: h + 1]))] for h in range(len(small))]
        for t in tris:
            x, y = sum(found[i].x for i in t) / 3, sum(found[i].y for i in t) / 3
            if not inside(cuts[0], x, y) or any(inside(c, x, y) for c in cuts[1:]):
                continue
            if not all(origin[i] for i in t):
                raise ValueError(f'a hole, grown by the bevel of {bevel}, or the outline itself, crosses a line near {x:.0f}, {y:.0f}')
            a, b, c = (ids[origin[i][0]] for i in t)
            up = (verts[b] - verts[a]).cross(verts[c] - verts[a]).z > 0
            faces.append((a, b, c) if up != flip else (a, c, b))
    shape = Geo().add(verts, faces, mat, sharp=60)
    return geo.put(shape, place)


def drilled(geo, mat, outer, holes, n=48, place=None):
    """
    A round plate with holes that go through it, as a disc's hat or a hub's flange has them. `outer` is its rim and each hole's wall as
    (radius, height) from the top down: `(x, y, [(9, 0), (9, -2.8), (5, -2.8), (5, -6)])` is a hole with a step. Only the top and the
    bottom are closed: the rim is left open for `revolve`, with None for its edge there, and as many corners `n`.
    """
    place = place or Matrix.Identity(4)
    top, bottom = outer
    for (r, z), k, up in ((top, 0, True), (bottom, -1, False)):
        loops = [circle(0, 0, r, n)] + [circle(x, y, wall[k][0], 28 if wall[k][0] > 20 else 16) for x, y, wall in holes]
        points, edges = [], []
        for loop in loops:
            edges += [(len(points) + i, len(points) + (i + 1) % len(loop)) for i in range(len(loop))]
            points += loop
        found, _, tris, *_ = delaunay_2d_cdt(points, edges, [], 0, 1e-5)
        faces = []
        for a, b, c in tris:
            x, y = (found[a] + found[b] + found[c]) / 3
            if inside(loops[0], x, y) and not any(inside(loop, x, y) for loop in loops[1:]):
                faces.append((a, b, c) if ((found[b] - found[a]).cross(found[c] - found[a]) > 0) == up else (a, c, b))
        geo.put(Geo().add([(p.x, p.y, z) for p in found], faces, mat), place)
    for x, y, wall in holes:
        count = 28 if wall[0][0] > 20 else 16
        verts = [(p.x, p.y, z) for r, z in wall for p in circle(x, y, r, count)]
        faces = [(row * count + i, row * count + (i + 1) % count, (row + 1) * count + (i + 1) % count, (row + 1) * count + i) for row in range(len(wall) - 1) for i in range(count)]
        geo.put(Geo().add(verts, faces, mat), place)
    return geo


def revolve(geo, mat, profile, place, n=48, start=0, end=360, sharp=40):
    """
    A closed outline of (radius, height) turned around z, all the way or between two angles in degrees. Unlike `lathe` it can be
    hollow, such as a disc, a rim, or a drum. `mat` is one name, or one per edge: the first is for the edge from point 0 to 1, and
    None leaves an edge open.
    """
    whole = end - start >= 360
    if sum(profile[i - 1][0] * profile[i][1] - profile[i][0] * profile[i - 1][1] for i in range(len(profile))) < 0:
        profile = profile[::-1]
        mat = mat if isinstance(mat, str) else [*mat[-2::-1], mat[-1]]
    m = len(profile)
    rows = n if whole else n + 1
    verts = []
    for k in range(rows):
        t = math.radians(start + (end - start) * k / n)
        verts += [Vector((r * math.cos(t), r * math.sin(t), z)) for r, z in profile]
    for name in dict.fromkeys([mat] if isinstance(mat, str) else [one for one in mat if one]):
        faces, uvs = [], []
        for i in range(m):
            if not isinstance(mat, str) and mat[i] != name:
                continue
            j = (i + 1) % m
            if profile[i][0] < 1e-6 and profile[j][0] < 1e-6:
                continue
            length = around(max(profile[i][0], profile[j][0])) * (end - start) / 360
            wide = math.dist(profile[i], profile[j])
            for k in range(n):
                a, b = k * m, ((k + 1) % rows) * m
                faces.append((a + i, b + i, b + j, a + j))
                uvs.append([(length * k / n, 0), (length * (k + 1) / n, 0), (length * (k + 1) / n, wide), (length * k / n, wide)])
        if not whole and name == (mat if isinstance(mat, str) else mat[0]):
            _, _, tris, back, *_ = delaunay_2d_cdt([Vector(p) for p in profile], [(i, (i + 1) % m) for i in range(m)], [], 1, 1e-5)
            for t in tris:
                a, b, c = (back[i][0] for i in t)
                faces += [(a, b, c), (c + n * m, b + n * m, a + n * m)]
                uvs += [None, None]
        geo.put(Geo().add(verts, faces, name, sharp=sharp, uvs=uvs), place)
    return geo


def cast(geo, mat, shapes, triangles, cuts=(), voxel=1.5, soften=5):
    """
    A casting: `shapes` (closed `Geo`s that overlap) melt into one skin with soft inner and outer corners, as a mold leaves
    them, and `cuts` are taken away first. Its edges are off by about `voxel`. Draw machined faces and holes separately. For a
    small bore, cut it, or lay a dark `slab` in it: `soften` closes holes under 6 voxels.
    """
    def thing(name, parts):
        mesh = bpy.data.meshes.new(name)
        verts, faces = [], []
        for part in parts:
            base = len(verts)
            verts += part.verts
            faces += [[base + v for v in face] for face in part.faces]
        mesh.from_pydata(verts, [], faces)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
        bm.to_mesh(mesh)
        bm.free()
        new = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(new)
        return new

    def melt(one):
        step = one.modifiers.new('melt', 'REMESH')
        step.mode, step.voxel_size, step.adaptivity = 'VOXEL', voxel, 0

    def evaluated(one):
        return bpy.data.meshes.new_from_object(one.evaluated_get(bpy.context.evaluated_depsgraph_get()))

    made = [thing('cast', shapes)]
    melt(made[0])
    if cuts:
        made.append(thing('cut', cuts))
        melt(made[1])
        step = made[0].modifiers.new('cut', 'BOOLEAN')
        step.operation, step.object, step.solver = 'DIFFERENCE', made[1], 'EXACT'
        melt(made[0])
    if soften:
        step = made[0].modifiers.new('soften', 'SMOOTH')
        step.factor, step.iterations = 0.5, soften
    fine = evaluated(made[0])
    fine.calc_loop_triangles()
    skin = BVHTree.FromPolygons([v.co for v in fine.vertices], [t.vertices[:] for t in fine.loop_triangles])
    corners, smooth = [t.vertices[:] for t in fine.loop_triangles], [v.normal.copy() for v in fine.vertices]
    step = made[0].modifiers.new('thin', 'DECIMATE')
    step.ratio = min(1, triangles / max(1, len(corners)))
    light = evaluated(made[0])

    def normal(p):
        """From the fine skin, so that few triangles still look round."""
        spot, _, k, _ = skin.find_nearest(p)
        a, b, c = (fine.vertices[i].co for i in corners[k])
        whole = (b - a).cross(c - a).length or 1
        shares = (b - spot).cross(c - spot).length / whole, (c - spot).cross(a - spot).length / whole, (a - spot).cross(b - spot).length / whole
        return sum((smooth[i] * share for i, share in zip(corners[k], shares)), Vector()).normalized()

    verts = [v.co.copy() for v in light.vertices]
    geo.add(verts, [p.vertices[:] for p in light.polygons], mat, [normal(p) for p in verts])
    for one in made:
        bpy.data.objects.remove(one)
    geo.details.add('casting')
    return geo


def carve(geo, mat, solids, cuts=(), sharp=40):
    """
    One skin out of closed shapes: `solids` joined, and `cuts` taken away for real. For what has to be hollow or drilled, such as a tank with
    its pipe ends or a pump's room, with exact edges. `cast` does the same for rough castings, with soft corners. It says so when a shape
    isn't closed, since the result would have holes.
    """
    def thing(name, parts):
        mesh = bpy.data.meshes.new(name)
        verts, faces = [], []
        for part in parts:
            base = len(verts)
            verts += part.verts
            faces += [[base + v for v in face] for face in part.faces]
        mesh.from_pydata(verts, [], faces)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-4)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        loose = [e for e in bm.edges if len(e.link_faces) != 2]
        if loose:
            raise ValueError(f'carve: {name} is not closed, at {[tuple(round(c, 1) for c in e.verts[0].co) for e in loose[:4]]}')
        if bm.calc_volume(signed=True) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        bm.to_mesh(mesh)
        bm.free()
        new = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(new)
        return new

    made = [thing('its first solid', [solids[0]])]
    for operation, shapes in (('UNION', solids[1:]), ('DIFFERENCE', cuts)):
        for k, shape in enumerate(shapes, 1):
            made.append(thing(f'{"solid" if operation == "UNION" else "cut"} {k}', [shape]))
            step = made[0].modifiers.new(f'{operation}-{k}', 'BOOLEAN')
            step.operation, step.object, step.solver = operation, made[-1], 'MANIFOLD'
    mesh = bpy.data.meshes.new_from_object(made[0].evaluated_get(bpy.context.evaluated_depsgraph_get()))
    if not mesh.polygons:
        raise ValueError('carve: nothing is left')
    geo.add([v.co.copy() for v in mesh.vertices], [p.vertices[:] for p in mesh.polygons], mat, sharp=sharp)
    for one in made:
        bpy.data.objects.remove(one)
    return geo


def fastener(geo, place, wrench, head, shank, length, flange=0, tip=1.0, mat='steel-zinc-plated'):
    """A hex bolt by its real sizes, head up: z = 0 is where it presses on the metal, and the shank goes down from there."""
    if flange:
        lathe(geo, mat, [(shank / 2, 0), (flange / 2, 0), (flange / 2, 1), (wrench * 0.56, 2.2)], place, 16)
    r = wrench / math.sqrt(3)
    lathe(geo, mat, [(shank / 2, 0), (r, 0), (r, head - r * 0.12), (r * 0.86, head)], place, 6)
    down = place @ Matrix.Rotation(math.pi, 4, 'X')
    lathe(geo, mat, [(shank / 2, 0), (shank / 2, length - tip), (shank / 2 - tip, length)], down, 10)
    geo.details.add('bolt')
    return geo


def lathe(geo, mat, rings, place, n=12, turn=0.0):
    """Rings of (radius, height) around z. Closed at the top."""
    verts, faces, uvs = [], [], []
    along = [sum(math.dist(rings[i], rings[i + 1]) for i in range(row)) for row in range(len(rings))]
    whole = around(max(r for r, _ in rings))
    for r, z in rings:
        for k in range(n):
            t = 2 * math.pi * k / n + turn
            verts.append(Vector((r * math.cos(t), r * math.sin(t), z)))
    for row in range(len(rings) - 1):
        for k in range(n):
            j = (k + 1) % n
            faces.append((row * n + k, row * n + j, (row + 1) * n + j, (row + 1) * n + k))
            a, b = whole * k / n, whole * (k + 1) / n
            uvs.append([(a, along[row]), (b, along[row]), (b, along[row + 1]), (a, along[row + 1])])
    faces.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    uvs.append(None)
    return geo.put(Geo().add(verts, faces, mat, uvs=uvs), place)


def bolt(geo, at, way, stud=0):
    """A hex bolt with its washer, or a nut on a stud. `way` points out of the metal."""
    way = Vector(way).normalized()
    side = Vector((0, 0, 1)).cross(way)
    side = side.normalized() if side.length > 0.1 else Vector((1, 0, 0))
    place = frame(at, side, way.cross(side))
    lathe(geo, 'steel-zinc-plated', [(8.2, 0), (6.8, 2)], place, 10)
    lathe(geo, 'steel-zinc-plated', [(5.9, 1.8), (5.9, 6.4), (4.9, 7.4)], place, 6)
    geo.details.add('bolt')
    if stud:
        lathe(geo, 'steel-zinc-plated', [(3, 7), (3, stud - 1), (2.3, stud)], place, 8)


def folds(line, r):
    """
    Says where a tube of radius `r` along finished places turns tighter than itself: its rings cross there, its wall folds, and the leak test finds
    slits that come and go with every small change. Give the line more room, or points at even distances.
    """
    ways = [(b - a) for a, b in zip(line, line[1:])]
    worst, at = 1, None
    for a, b, p in zip(ways, ways[1:], line[1:]):
        if min(a.length, b.length) > 1e-6:
            bent = r * a.angle(b) / ((a.length + b.length) / 2)
            if bent > worst:
                worst, at = bent, p
    if at:
        print(f'! A tube of {2 * r:.1f} mm folds at ({", ".join(f"{v:.0f}" for v in at)}): it turns with a radius of {r / worst:.1f} mm')


def spline(points, step):
    """Even steps along a smooth curve through the points."""
    pts = [Vector(p) for p in points]
    pts = [pts[0] * 2 - pts[1], *pts, pts[-1] * 2 - pts[-2]]
    fine = []
    for i in range(1, len(pts) - 2):
        a, b, c, d = pts[i - 1 : i + 3]
        for k in range(24):
            t = k / 24
            fine.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    fine.append(pts[-2])
    out, rest = [fine[0]], 0
    total = sum((fine[i + 1] - fine[i]).length for i in range(len(fine) - 1))
    step = total / max(2, round(total / step))
    for i in range(len(fine) - 1):
        length = (fine[i + 1] - fine[i]).length
        while rest + length >= step:
            t = (step - rest) / length
            fine[i] = fine[i].lerp(fine[i + 1], t)
            out.append(fine[i].copy())
            length = (fine[i + 1] - fine[i]).length
            rest = 0
        rest += length
    if (out[-1] - fine[-1]).length > step / 2:
        out.append(fine[-1])
    return out


def tube(geo, mat, points, radius, step=8, n=8, ridge=0):
    """A cable along a curve. With a `ridge`, it's the corrugated tube around high-voltage cables."""
    line = spline(points, step / 2 if ridge else step)
    verts, faces, side = [], [], Vector((0.3, 0.5, 0.8))
    for i, p in enumerate(line):
        way = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        side = (side - way * side.dot(way)).normalized()
        up = way.cross(side)
        r = radius - (ridge if i % 2 else 0)
        verts += [p + (side * math.cos(2 * math.pi * k / n) + up * math.sin(2 * math.pi * k / n)) * r for k in range(n)]
    for i in range(len(line) - 1):
        for k in range(n):
            j = (k + 1) % n
            faces.append((i * n + k, i * n + j, (i + 1) * n + j, (i + 1) * n + k))
    faces += [tuple(range(n))[::-1], tuple(range(len(verts) - n, len(verts)))]
    return geo.add(verts, faces, mat, sharp=85)


def loft(geo, mat, sections, caps=(True, True)):
    """A hose through outlines that have the same number of points each, given in 3D."""
    n = len(sections[0])
    verts = [Vector(p) for s in sections for p in s]
    faces = []
    for i in range(len(sections) - 1):
        for k in range(n):
            j = (k + 1) % n
            faces.append((i * n + k, i * n + j, (i + 1) * n + j, (i + 1) * n + k))
    middle = sum((Vector(p) for p in sections[0]), Vector()) / n
    a, b, c = (verts[i] for i in faces[0][:3])
    if all(caps):
        # A closed shape says by its volume which way is out, also when its first outline lies in a hollow end.
        ends = tuple(range(n))[::-1], tuple(range(len(verts) - n, len(verts)))
        out = sum(((verts[f[0]] - middle).dot((verts[f[i]] - middle).cross(verts[f[i + 1]] - middle)) for f in [*faces, *ends] for i in range(1, len(f) - 1)), 0.0) > 0
    else:
        out = (b - a).cross(c - a).dot(a - middle) >= 0
    if not out:
        faces = [f[::-1] for f in faces]
        ends = tuple(range(n)), tuple(range(len(verts) - n, len(verts)))[::-1]
    else:
        ends = tuple(range(n))[::-1], tuple(range(len(verts) - n, len(verts)))
    faces += [end for end, wanted in zip(ends, caps) if wanted]
    return geo.add(verts, faces, mat, sharp=50)


# ---------------------------------------------------------------- Nodes

materials = {}


def material(name):
    """Only a name in Blender: pack.mjs fills in the looks."""
    if name not in materials:
        materials[name] = bpy.data.materials.new(name)
        materials[name].use_backface_culling = name.startswith('label:') or not MATERIALS[name].get('twoSided', False)
    return materials[name]


def lay(geo):
    """
    Texture coordinates in meters, per corner. A face without its own gets them from the side that it faces most. They start
    near 0 in each mesh: large ones would lose precision, and grain has no place where it must start. A label brings its own,
    from 0 to 1 across its picture, and they stay.
    """
    out, own = [], []
    for face, normals, mat, uvs in zip(geo.faces, geo.normals, geo.mats, geo.uvs):
        if not grained(mat):
            uvs = [(0, 0)] * len(face)
        elif not uvs:
            n = sum(normals, Vector())
            a, b = {0: (1, 2), 1: (0, 2), 2: (0, 1)}[max(range(3), key=lambda k: abs(n[k]))]
            uvs = [(geo.verts[i][a], geo.verts[i][b]) for i in face]
        out += uvs
        own += [mat.startswith('label:')] * len(face)
    low = [min((uv[k] for uv, mine in zip(out, own) if not mine), default=0) for k in (0, 1)]
    return [uv[k] if mine else (uv[k] - low[k]) / 1000 for uv, mine in zip(out, own) for k in (0, 1)]


def mesh_of(name, geo, origin, aim=None):
    """A Blender mesh whose own middle is `origin`. `aim` is how its node is turned: `node` passes it."""
    mesh = bpy.data.meshes.new(name)
    zero = to_blender(origin)
    back = aim.transposed() if aim else Matrix.Identity(3)
    mesh.from_pydata([back @ (to_blender(v) - zero) for v in geo.verts], [], geo.faces)
    used = list(dict.fromkeys(geo.mats))
    for m in used:
        mesh.materials.append(material(m))
    mesh.polygons.foreach_set('material_index', [used.index(m) for m in geo.mats])
    mesh.polygons.foreach_set('use_smooth', [True] * len(geo.faces))
    if any(grained(m) for m in used):
        mesh.uv_layers.new(name='grain').data.foreach_set('uv', lay(geo))
    mesh.normals_split_custom_set([back @ Vector((-n.y, n.x, n.z)) for face in geo.normals for n in face])
    mesh.update()
    detailed[mesh.name] = geo.details | ({'machined'} if any(m.endswith('-machined') for m in used) else set()) | ({'weave'} if {'carpet-black', 'belt-webbing'} & set(used) else set())
    return mesh


detailed = {}
world = {}
aimed = {}


def node(name, parent=None, at=None, geo=None, mesh=None, aim=None, **extras):
    """A named node at `at` (the pack's frame). Without a place it shares its parent's. `aim`, for a
    `mount-` node only: the way that its own +x points. What's below is still given in the assembly's frame."""
    at = Vector(at) if at is not None else (world[parent] if parent else origin.copy())
    above = aimed.get(parent, Matrix.Identity(3))
    here = above
    if aim is not None:
        x = (to_blender(origin + Vector(aim)) - to_blender(origin)).normalized()
        here = Vector((1, 0, 0)).rotation_difference(x).to_matrix()
    data = mesh or (mesh_of(name, geo, at, here) if geo else None)
    thing = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(thing)
    world[name] = at
    thing.location = above.transposed() @ (to_blender(at) - (to_blender(world[parent]) if parent else Vector()))
    aimed[name] = here
    if here != above:
        thing.rotation_euler = (above.transposed() @ here).to_euler()
    if parent:
        thing.parent = bpy.data.objects[parent]
    if data and detailed.get(data.name):
        thing['details'] = ' '.join(sorted(detailed[data.name]))
    for key, value in extras.items():
        thing[key] = value
    return thing


def flex(name, parent, geo, ends, start, stop, straight=False, **extras):
    """
    What bends: a boot, a spring, a twisting beam. Its mesh hangs between the two nodes `ends`: at `start` it follows the first, at `stop`
    the second, and between them it goes over smoothly, or evenly when `straight`. pack.mjs makes a glTF skin of it, which three.js plays by itself.
    """
    a, b = ((to_blender(p)) for p in (start, stop))
    along = [round(v, 6) for p in (a, b) for v in (p.x, p.z, -p.y)]
    return node(name, parent, start, geo, flex=list(ends), along=along, straight=straight, **extras)


def standard(name, parent, at, shape, way, **extras):
    """
    A bolt, nut, or clip from the shared library: an empty node that asks for `shape`, an id in factory/shapes.json. `at` is where it
    presses, and `way` points out of the metal. factory/attach.mjs hangs the shape on it. One that moves needs a node of its own above.
    """
    thing = node(name, parent, at, shape=shape, **extras)
    out = (to_blender(origin + Vector(way)) - to_blender(origin)).normalized()
    thing.rotation_euler = (aimed.get(parent, Matrix.Identity(3)).transposed() @ Vector((0, 0, 1)).rotation_difference(out).to_matrix()).to_euler()
    return thing


# ---------------------------------------------------------------- Finish


def report():
    drawn = 0
    seen = set()
    for thing in bpy.data.objects:
        if thing.type != 'MESH':
            continue
        n = sum(len(p.vertices) - 2 for p in thing.data.polygons)
        drawn += n
        if thing.data.name not in seen:
            seen.add(thing.data.name)
            print(f'{thing.name:28}{n:7} triangles x {thing.data.users}')
    print(f'{drawn} triangles drawn. Sizes: ' + ', '.join(f'{len(v)} {k}' for k, v in GRADES.items()))


def finish(output):
    """Writes the packed .glb and ends Blender, with an honest exit code."""
    bpy.context.view_layer.update()
    report()
    with tempfile.TemporaryDirectory() as folder:
        raw = os.path.join(folder, 'raw.glb')
        bpy.ops.export_scene.gltf(filepath=raw, export_format='GLB', export_extras=True, export_yup=True, export_apply=False, export_texcoords=True, export_animations=False)
        result = subprocess.run(['node', os.path.join(HERE, 'pack.mjs'), raw, output])
    sys.stdout.flush()
    # Blender ends with 0 even after an error, so say it ourselves.
    os._exit(result.returncode)
