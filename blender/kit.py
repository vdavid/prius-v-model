"""
What the assemblies' Blender scripts share: drawing, materials, named nodes, and the export. See CLAUDE.md beside this.

Sizes are millimeters in the assembly's own frame: X to the car's rear, Y to its right, Z up. `begin` says which place in
it becomes the file's origin. The file itself is in meters, y up, front +z, and the car's left +x.
"""
import math
import os
import subprocess
import sys
import tempfile

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- Sizes

GRADES = {}


def size(value, grade, note=''):
    """A size with how sure it is: `published` (Toyota), `measured` (off photos, about 10 mm), or `guessed`."""
    assert grade in ('published', 'measured', 'guessed')
    GRADES.setdefault(grade, []).append(note)
    return value


# ---------------------------------------------------------------- Materials: color (sRGB), metalness, roughness

LOOKS = {
    'steel': ('#a3adb4', 0.85, 0.42), 'steel-inner': ('#b9c0c4', 0.9, 0.34), 'zinc': ('#d6dadc', 0.95, 0.24),
    'copper': ('#c9a183', 0.95, 0.3), 'aluminum': ('#c4c8ca', 0.85, 0.36),
    'black': ('#1d1f22', 0.0, 0.55), 'black-gloss': ('#151618', 0.0, 0.3), 'rubber': ('#101113', 0.0, 0.8),
    'orange': ('#ee4d14', 0.0, 0.42), 'plug': ('#f4431a', 0.0, 0.36), 'connector': ('#e9e6da', 0.0, 0.5),
    'label': ('#eceeee', 0.0, 0.6), 'label-red': ('#cf2f27', 0.0, 0.6), 'label-ink': ('#6d757b', 0.0, 0.7),
    'label-yellow': ('#f0b31e', 0.0, 0.6), 'label-blue': ('#2d5fae', 0.0, 0.6), 'wire-blue': ('#3f6fb5', 0.0, 0.5),
    'wire-brown': ('#7a5136', 0.0, 0.5),
}  # fmt: skip
# Thin sheets are seen from behind once the case is open.
TWO_SIDED = {'steel', 'steel-inner', 'black', 'black-gloss'}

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
    """Triangles with a normal per corner, by material."""

    def __init__(self):
        self.verts, self.faces, self.normals, self.mats = [], [], [], []

    def add(self, verts, faces, mat, normals=None, sharp=40):
        """`normals` is one per vertex. Without it, big faces win over the bevels beside them, up to `sharp` degrees."""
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
        for face, normals, mat in zip(other.faces, other.normals, other.mats):
            step = -1 if flip else 1
            self.faces.append([base + v for v in face][::step])
            self.normals.append([(turn @ n).normalized() for n in normals][::step])
            self.mats.append(mat)
        return self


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
            a, b, c = (ids[origin[i][0]] for i in t)
            up = (verts[b] - verts[a]).cross(verts[c] - verts[a]).z > 0
            faces.append((a, b, c) if up != flip else (a, c, b))
    shape = Geo().add(verts, faces, mat, sharp=60)
    return geo.put(shape, place)


def lathe(geo, mat, rings, place, n=12, turn=0.0):
    """Rings of (radius, height) around z; a radius may be a function of the corner's index. Closed at the top."""
    verts, faces = [], []
    for r, z in rings:
        for k in range(n):
            t = 2 * math.pi * k / n + turn
            verts.append(Vector((r * math.cos(t), r * math.sin(t), z)))
    for row in range(len(rings) - 1):
        for k in range(n):
            j = (k + 1) % n
            faces.append((row * n + k, row * n + j, (row + 1) * n + j, (row + 1) * n + k))
    faces.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    return geo.put(Geo().add(verts, faces, mat), place)


def bolt(geo, at, way, stud=0):
    """A hex bolt with its washer, or a nut on a stud. `way` points out of the metal."""
    way = Vector(way).normalized()
    side = Vector((0, 0, 1)).cross(way)
    side = side.normalized() if side.length > 0.1 else Vector((1, 0, 0))
    place = frame(at, side, way.cross(side))
    lathe(geo, 'zinc', [(8.2, 0), (6.8, 2)], place, 10)
    lathe(geo, 'zinc', [(5.9, 1.8), (5.9, 6.4), (4.9, 7.4)], place, 6)
    if stud:
        lathe(geo, 'steel-inner', [(3, 7), (3, stud - 1), (2.3, stud)], place, 8)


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
    if (b - a).cross(c - a).dot(a - middle) < 0:
        faces = [f[::-1] for f in faces]
        ends = tuple(range(n)), tuple(range(len(verts) - n, len(verts)))[::-1]
    else:
        ends = tuple(range(n))[::-1], tuple(range(len(verts) - n, len(verts)))
    faces += [end for end, wanted in zip(ends, caps) if wanted]
    return geo.add(verts, faces, mat, sharp=50)


# ---------------------------------------------------------------- Nodes

materials = {}


def material(name):
    if name not in materials:
        color, metal, rough = LOOKS[name]
        m = materials[name] = bpy.data.materials.new(name)
        m.use_nodes = True
        shader = m.node_tree.nodes['Principled BSDF']
        rgb = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
        shader.inputs['Base Color'].default_value = [*((c / 12.92 if c < 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in rgb), 1]
        shader.inputs['Metallic'].default_value = metal
        shader.inputs['Roughness'].default_value = rough
        m.use_backface_culling = name not in TWO_SIDED
    return materials[name]


def mesh_of(name, geo, origin):
    """A Blender mesh whose own middle is `origin`."""
    mesh = bpy.data.meshes.new(name)
    zero = to_blender(origin)
    mesh.from_pydata([to_blender(v) - zero for v in geo.verts], [], geo.faces)
    used = list(dict.fromkeys(geo.mats))
    for m in used:
        mesh.materials.append(material(m))
    mesh.polygons.foreach_set('material_index', [used.index(m) for m in geo.mats])
    mesh.polygons.foreach_set('use_smooth', [True] * len(geo.faces))
    mesh.normals_split_custom_set([(-n.y, n.x, n.z) for face in geo.normals for n in face])
    mesh.update()
    return mesh


world = {}


def node(name, parent=None, at=None, geo=None, mesh=None, **extras):
    """A named node at `at` (the pack's frame). Without a place it shares its parent's."""
    at = Vector(at) if at is not None else (world[parent] if parent else origin.copy())
    data = mesh or (mesh_of(name, geo, at) if geo else None)
    thing = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(thing)
    world[name] = at
    thing.location = to_blender(at) - (to_blender(world[parent]) if parent else Vector())
    if parent:
        thing.parent = bpy.data.objects[parent]
    for key, value in extras.items():
        thing[key] = value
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
        bpy.ops.export_scene.gltf(filepath=raw, export_format='GLB', export_extras=True, export_yup=True, export_apply=False, export_texcoords=False, export_animations=False)
        result = subprocess.run(['node', os.path.join(HERE, 'pack.mjs'), raw, output])
    sys.stdout.flush()
    # Blender ends with 0 even after an error, so say it ourselves.
    os._exit(result.returncode)
