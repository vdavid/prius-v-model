"""
Draws the shapes in shapes.json, for any assembly's build.py:

    from shapes import make
    make(geo, 'bolt-9155180620', frame(at, a, b))

Every shape stands the same way, whatever draws it, so a better one can take its place:
z = 0 is where it presses on what it holds, +z points out of it, and what goes into the hole points to -z. The axis is x = y = 0.
Clamps, pins, and rings have their axis along z too. A pin starts at 0 and goes down, a ring and a clamp start at 0 and go up.
"""
import json
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../blender'))

from kit import box, circle, frame, lathe, rect, revolve, slab, tube  # noqa: E402

with open(os.path.join(HERE, 'shapes.json'), encoding='utf8') as file:
    SHAPES = {one['id']: one for one in json.load(file)}

STEEL, NYLON = 'steel-zinc-plated', 'plastic-black'
DOWN = Matrix.Rotation(math.pi, 4, 'X')


def up(z):
    return Matrix.Translation((0, 0, z))


def sizes(one):
    return {name: fact['value'] for name, fact in one['sizes'].items()}


def hexagon(geo, mat, wrench, z0, z1, place, chamfer=True):
    r = wrench / math.sqrt(3)
    lathe(geo, mat, [(r, z0), (r, z1 - r * 0.12), (r * 0.87, z1)] if chamfer else [(r, z0), (r, z1)], place, 6)


def washers(geo, traits, s, place):
    """What sits under the head, and how high it lifts it."""
    z, d = 0, s['diameter']
    if 'washer' in traits:
        thick = max(0.8, d * 0.16)
        revolve(geo, STEEL, [(d * 0.52, 0), (s['washer'] / 2, 0), (s['washer'] / 2, thick), (d * 0.52, thick)], place, 20)
        z = thick
    if 'spring-washer' in traits:
        thick = d * 0.22
        revolve(geo, STEEL, [(d * 0.52, z), (d * 0.78, z), (d * 0.78, z + thick), (d * 0.52, z + thick)], place, 14, start=12, end=352)
        z += thick
    return z


def shank(geo, d, length, place, top=0, tip=None, mat=STEEL):
    """Drawn at the thread's middle, so it's off by less than half a millimeter up to M10."""
    tip = d * 0.12 if tip is None else tip
    lathe(geo, mat, [(d / 2, -top), (d / 2, length - tip), (d / 2 - tip, length)], place @ DOWN, 10)


def bolt(geo, one, place):
    s, traits = sizes(one), one.get('traits', [])
    z = washers(geo, traits, s, place)
    # A length counts from under the head, so what the washers lift is missing at the tip.
    shank(geo, s['diameter'], s['length'] - z, place, z)
    if 'plain-head' not in traits:
        f, w = s['flange'] / 2, s['wrench'] * 0.56
        lathe(geo, STEEL, [(f, z), (f, z + 0.12 * s['diameter']), (w, z + 0.28 * s['diameter'])], place, 16)
        underside(geo, f, z, place)
    else:
        underside(geo, s['wrench'] / 2, z, place)
    hexagon(geo, STEEL, s['wrench'], z, z + s['head_height'], place)


def underside(geo, outer, z, place):
    """The flat below a head. The shank goes through it."""
    lathe(geo, STEEL, [(outer, -z)], place @ DOWN, 16)


def stud(geo, one, place):
    s = sizes(one)
    shank(geo, s['diameter'], s['length'], place)
    lathe(geo, STEEL, [(s['diameter'] / 2, 0), (s['diameter'] / 2, 0.01)], place, 10)


def nut(geo, one, place):
    s, traits = sizes(one), one.get('traits', [])
    d = s['diameter']
    z = washers(geo, traits, s, place)
    height, r = s['height'], s['wrench'] / math.sqrt(3)
    if 'plain-head' not in traits:
        f = s['flange'] / 2
        revolve(geo, STEEL, [(d / 2, z), (f, z), (f, z + 0.12 * d), (s['wrench'] * 0.52, z + 0.28 * d), (d / 2, z + 0.28 * d)], place, 20)
    six = [(r * math.cos(k * math.pi / 3), r * math.sin(k * math.pi / 3)) for k in range(6)]
    if 'cap' in traits:
        hexagon(geo, STEEL, s['wrench'], z, z + height * 0.75, place, False)
        dome = s['wrench'] * 0.46
        lathe(geo, STEEL, [(dome * math.cos(t), z + height * 0.75 + dome * math.sin(t)) for t in (0, 0.5, 1.0, 1.4)], place, 12)
    else:
        slab(geo, STEEL, six, height, place @ up(z), holes=[circle(0, 0, d / 2, 12)], bevel=r * 0.08)


def screw(geo, one, place):
    s, traits = sizes(one), one.get('traits', [])
    d = s['diameter']
    z = 0
    if 'washer' in traits:
        thick = max(0.8, d * 0.16)
        revolve(geo, STEEL, [(d * 0.52, 0), (s['washer'] / 2, 0), (s['washer'] / 2, thick), (d * 0.52, thick)], place, 20)
        z = thick
    shank(geo, d, s['length'] - z, place, z, tip=d * 0.42 if 'tapping' in traits else None)
    if 'wrench' in s:
        hexagon(geo, STEEL, s['wrench'], z, z + d * 0.7, place)
        return
    r, high = s['head'] / 2, d * 0.62
    lathe(geo, STEEL, [(r * 0.96, z), (r, z + high * 0.35), (r * 0.86, z + high * 0.75), (r * 0.55, z + high)], place, 14)
    for turn in (0, math.pi / 2):  # the cross
        box_at(geo, 'plastic-black', r * 1.0, d * 0.16, 0.12, place @ Matrix.Rotation(turn, 4, 'Z') @ up(z + high))


def box_at(geo, mat, x, y, z, place):
    slab(geo, mat, rect(-x / 2, x / 2, -y / 2, y / 2), z, place, bevel=0)


def pin(geo, one, place):
    s = sizes(one)
    r, c = s['diameter'] / 2, min(0.4, s['diameter'] * 0.06)
    revolve(geo, 'steel-bare', [(0, 0), (r - c, 0), (r, -c), (r, c - s['length']), (r - c, -s['length']), (0, -s['length'])], place, 20)


def ring(geo, one, place):
    s = sizes(one)
    revolve(geo, one['material'], [(s['inner'] / 2, 0), (s['outer'] / 2, 0), (s['outer'] / 2, s['thickness']), (s['inner'] / 2, s['thickness'])], place, 32)


def o_ring(geo, one, place):
    s = sizes(one)
    cord = (s['outer'] - s['inner']) / 4
    middle = s['inner'] / 2 + cord
    revolve(geo, 'rubber', [(middle + cord * math.cos(t * math.pi / 5), cord + cord * math.sin(t * math.pi / 5)) for t in range(10)], place, 28, sharp=80)


def oil_seal(geo, one, place):
    s = sizes(one)
    i, o, h = s['inner'] / 2, s['outer'] / 2, s['height']
    # A case, a wall, and a lip that leans on the shaft.
    profile = [(o - 0.5, 0), (o, 0.5), (o, h), (o - 1.5, h), (o - 1.5, 1.5), (i + 2.6, 1.5), (i + 1.6, h * 0.8), (i, h * 0.62), (i + 0.9, 0)]
    revolve(geo, 'rubber', profile, place, 36)


def push_clip(geo, one, place):
    """A rivet of two pieces: a split sleeve with a head, and the pin that spreads it."""
    s = sizes(one)
    r, hole, long = s['head'] / 2, s['hole'] / 2, s['stem_length']
    thick = min(2, r * 0.16)
    lathe(geo, NYLON, [(r, 0), (r, thick * 0.6), (r * 0.8, thick)], place, 24)
    revolve(geo, NYLON, [(hole * 0.7, 0), (r, 0), (r, 0.1), (hole * 0.7, 0.1)], place, 24)
    lathe(geo, NYLON, [(r * 0.48, thick), (r * 0.48, thick + 0.7), (r * 0.4, thick + 1)], place, 16)
    leg, gap = [], hole * 0.22
    for k in range(6):
        t = -1.2 + 2.4 * k / 5
        leg.append((hole * 0.96 * math.cos(t), hole * 0.96 * math.sin(t)))
    leg = [(max(x, gap), y) for x, y in leg]
    for turn in range(4):
        side = [(x, max(-x + gap, min(x - gap, y))) for x, y in leg]
        slab(geo, NYLON, [(gap, 0), *side], long * 0.92, place @ Matrix.Rotation(turn * math.pi / 2, 4, 'Z') @ up(-long * 0.92), bevel=0)
    lathe(geo, NYLON, [(hole * 0.5, long * 0.85), (hole * 0.5, long * 0.95), (hole * 0.25, long)], place @ DOWN, 8)


def tree_clip(geo, one, place):
    """A head and a stem with fins that bend through the hole."""
    s = sizes(one)
    r, stem, hole, long = s['head'] / 2, s['stem'] / 2, s['hole'] / 2, s['stem_length']
    white = 'plastic-white'
    if 'head_width' in s:
        slab(geo, white, rect(-r, r, -s['head_width'] / 2, s['head_width'] / 2, 1), 1.6, place, bevel=0.3)
    else:
        lathe(geo, NYLON, [(r, 0), (r, 0.8), (r * 0.7, 2)], place, 24)
        revolve(geo, NYLON, [(hole * 0.5, 0), (r, 0), (r, 0.1), (hole * 0.5, 0.1)], place, 24)
        white = NYLON
    core = hole * 0.55
    fins = max(2, round(long / 3.2))
    rings = [(core, 0), (core, 1)]
    for k in range(fins):
        z = 1.2 + (long - 3) * k / fins
        rings += [(stem, z), (core, z + (long - 3) / fins * 0.8)]
    lathe(geo, white, [*rings, (core * 0.4, long)], place @ DOWN, 10)


def panel_clip(geo, one, place):
    """Three discs on a stem: the upper two hold the trim between them, the lowest seals on the metal."""
    s = sizes(one)
    white, stem = 'plastic-white', s['stem'] / 2
    lathe(geo, white, [(s['bottom'] / 2, 0), (s['bottom'] / 2 * 0.75, 1.2)], place, 20)
    revolve(geo, white, [(stem * 0.6, 0), (s['bottom'] / 2, 0), (s['bottom'] / 2, 0.1), (stem * 0.6, 0.1)], place, 20)
    lathe(geo, white, [(s['middle'] / 2, 1.8), (s['middle'] / 2, 2.8)], place, 20)
    lathe(geo, white, [(3.2, 2.8), (3.2, 4.8)], place, 10)
    top = s.get('overall', s['stem_length'] + 6) - s['stem_length']
    lathe(geo, white, [(s['head'] / 2, max(4.8, top - 1)), (s['head'] / 2, max(5.8, top))], place, 20)
    for turn in (0, math.pi / 2):
        cross = [(-stem * 0.6, 0), (stem * 0.6, 0), (stem, -s['stem_length'] * 0.35), (stem * 0.75, -s['stem_length'] * 0.55), (stem * 0.2, -s['stem_length']), (-stem * 0.2, -s['stem_length']), (-stem * 0.75, -s['stem_length'] * 0.55), (-stem, -s['stem_length'] * 0.35)]
        stand = place @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X') @ up(-0.9)
        slab(geo, white, cross, 1.8, stand, bevel=0)


def screw_grommet(geo, one, place):
    """A square plug with a head, which a screw spreads."""
    s = sizes(one)
    white, r, half = 'plastic-white', s['head'] / 2, s['hole'] / 2
    wide, hole = s.get('head_width', s['head']) / 2, circle(0, 0, s['screw'] / 2 * 0.8, 10)
    outline = circle(0, 0, r, 20) if 'head_width' not in s else rect(-r, r, -wide, wide, 1.5)
    slab(geo, white, outline, 1.8, place, holes=[hole], bevel=0.3)
    side = s.get('hole_length', s['hole']) / 2
    slab(geo, white, rect(-side * 0.96, side * 0.96, -half * 0.96, half * 0.96, 0.6), s['stem_length'], place @ up(-s['stem_length']), holes=[hole], bevel=0.25)


def cotter_pin(geo, one, place):
    s = sizes(one)
    r = s['diameter'] / 4
    for side in (1, -1):
        way = [(side * r, 0, -s['length'] + (2 if side < 0 else 0)), (side * r, 0, -s['length'] / 2), (side * r, 0, 0), (side * r * 4.5, 0, r * 5), (side * r * 3.5, 0, r * 10), (0, 0, r * 12)]
        tube(geo, 'steel-bare', [place @ Vector(p) for p in way], r, 2.5, 6)


def spring_clamp(geo, one, place):
    """A band with two ears to squeeze."""
    s = sizes(one)
    r, w, thick = s['inner'] / 2, s['width'], 1.2 if s['inner'] > 20 else 0.9
    revolve(geo, 'steel-bare', [(r, 0), (r + thick, 0), (r + thick, w), (r, w)], place, 32, start=100, end=440)
    for turn, low in ((80, 0), (100, w / 2)):
        t = math.radians(turn)
        out = Vector((math.cos(t), math.sin(t), 0))
        stand = place @ frame(out * r + Vector((0, 0, low)), Vector((0, 0, 1)), out)
        slab(geo, 'steel-bare', rect(0, w / 2, 0, 7 + r * 0.1), thick, stand, bevel=0.2)


def screw_clamp(geo, one, place):
    """A band, pulled tight by a screw."""
    s = sizes(one)
    r, w = s['inner'] / 2, s['width']
    revolve(geo, STEEL, [(r, 0), (r + 0.8, 0), (r + 0.8, w), (r, w)], place, 40)
    slab(geo, STEEL, rect(-9, 9, -w / 2, w / 2, 2), 5, place @ frame((0, r + 6, w / 2), (1, 0, 0), (0, 0, 1)), bevel=0.8)
    along = place @ frame((9, r + 4.5, w / 2), (0, 1, 0), (0, 0, 1))
    lathe(geo, STEEL, [(2.5, -30), (2.5, 0)], along, 8)
    hexagon(geo, STEEL, 7, 0, 5, along)


def hose(geo, points, bore, wall, mat='rubber', step=8):
    """A hose along a curve. It takes a route: a hose without one has no shape, so none is in shapes.json."""
    return tube(geo, mat, points, bore / 2 + wall, step, 12)


def pipe(geo, points, outer, bend, mat='steel-galvanized', corner=6):
    """A bent metal pipe: straight between its corners, with a round bend of radius `bend` (to its middle line) at each."""
    points = [Vector(p) for p in points]
    line = [points[0]]
    for a, b, c in zip(points, points[1:], points[2:]):
        u, v = (a - b).normalized(), (c - b).normalized()
        half = u.angle(v) / 2
        cut = bend / math.tan(half)
        assert cut <= min((a - b).length, (c - b).length), 'the bend is wider than the straight piece'
        middle = b + (u + v).normalized() * (bend / math.sin(half))
        p, q = b + u * cut - middle, b + v * cut - middle
        whole = p.angle(q)
        line += [middle + (p * math.sin(whole * (1 - k / corner)) + q * math.sin(whole * k / corner)) / math.sin(whole) for k in range(corner + 1)]
    line.append(points[-1])
    return sweep(geo, mat, line, outer / 2)


def sweep(geo, mat, line, r, n=10):
    verts, faces, side = [], [], Vector((0.3, 0.5, 0.8))
    for i, p in enumerate(line):
        way = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        side = (side - way * side.dot(way)).normalized()
        other = way.cross(side)
        verts += [p + (side * math.cos(2 * math.pi * k / n) + other * math.sin(2 * math.pi * k / n)) * r for k in range(n)]
    for i in range(len(line) - 1):
        faces += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
    faces += [tuple(range(n))[::-1], tuple(range(len(verts) - n, len(verts)))]
    return geo.add(verts, faces, mat, sharp=60)


def from_file(geo, one, place):
    """A CAD file, saved as .obj in millimeters and standing as the note on top says. Its material is the generator's."""
    verts, faces = [], []
    with open(os.path.join(HERE, one['file']), encoding='utf8') as lines:
        for line in lines:
            cells = line.split()
            if cells[:1] == ['v']:
                verts.append(place @ Vector([float(c) for c in cells[1:4]]))
            elif cells[:1] == ['f']:
                faces.append(tuple(int(c.split('/')[0]) - 1 for c in cells[1:]))
    return geo.add(verts, faces, one.get('material', STEEL))


KINDS = {name.replace('_', '-'): call for name, call in dict(bolt=bolt, stud=stud, nut=nut, screw=screw, pin=pin, ring=ring, o_ring=o_ring, oil_seal=oil_seal, push_clip=push_clip, tree_clip=tree_clip, panel_clip=panel_clip, screw_grommet=screw_grommet, cotter_pin=cotter_pin, spring_clamp=spring_clamp, screw_clamp=screw_clamp).items()}


def make(geo, name, place):
    one = SHAPES[name]
    (from_file if one.get('file') else KINDS[one['kind']])(geo, one, place)
    return geo
