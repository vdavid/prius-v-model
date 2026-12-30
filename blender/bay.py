"""
What the engine bay's assemblies share: their frame, molded boxes, hoses, connectors, and bolts that turn. On top of kit.py.

Everything is drawn in the bay's millimeters, as docs/measurements/engine-bay.md counts them: x to the car's left, y up, z to the
front from the front axle. `BAY` leads into the build's frame, and moves it up (`lift`) and to the rear (`back`)
by what the frame says (frame/CLAUDE.md, "The bay's height").
"""
import json
import math
import os
from contextlib import contextmanager

from mathutils import Matrix, Vector

import kit
from kit import Geo, area, box, carve, circle, fillet, folds, frame, lathe, loft, node, rect, revolve, shrink, slab, spline

with open(os.path.join(kit.HERE, '../assemblies/spark-plug-area/layout.json'), encoding='utf8') as _file:
    LAYOUT = json.load(_file)
BAY = Matrix(((0, 0, -1, LAYOUT['axle'] + LAYOUT.get('back', 0)), (-1, 0, 0, 0), (0, 1, 0, LAYOUT['lift']), (0, 0, 0, 1)))
_engine = LAYOUT['engine']
_c, _s = math.cos(math.radians(_engine['lean'])), math.sin(math.radians(_engine['lean']))


def axes(x, y, z, at):
    """A matrix from its columns and its origin."""
    m = Matrix((Vector(x), Vector(y), Vector(z))).transposed().to_4x4()
    m.translation = Vector(at)
    return m


# The engine's: x along the cylinders from number 1, y up along the plugs, z to the front, 0 on the head cover's rim.
# The car's own millimeters: x to its left, y up from the ground, z to the front from between the axles. `with in_car():` lets everything here draw in them.
CAR = Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


@contextmanager
def in_car():
    """For assemblies outside the engine bay: `with bay.in_car(): …`, and `part`, `bolts`, `mount`, and the rest take the car's millimeters."""
    global BAY
    before, BAY = BAY, CAR
    try:
        yield
    finally:
        BAY = before


ENGINE = axes((1, 0, 0), (0, _c, -_s), (0, _s, _c), (_engine['x'], _engine['y'], _engine['z']))


def toward(at, out, x=None):
    """A frame whose z points along `out`, and whose x is as close to `x` as it can be. For lathes, slabs, and prisms."""
    out = Vector(out).normalized()
    x = Vector(x) if x is not None else (Vector((1, 0, 0)) if abs(out.x) < 0.9 else Vector((0, 0, 1)))
    x = (x - out * x.dot(out)).normalized()
    return axes(x, out.cross(x), out, at)


# ---------------------------------------------------------------- Nodes


def part(name, parent, spot, geo=None, moves=False, under=None, **extras):
    """A node at `spot`. With `moves`, its shape goes into look-<name>, so that its origin stays on the pivot. `under`: the frame that both are given in."""
    way = BAY @ under if under else BAY
    place = way @ Vector(spot)
    shape = Geo().put(geo, way) if geo else None
    if not moves:
        return node(name, parent, place, shape, **extras)
    node(name, parent, place, **extras)
    if shape:
        node(f'look-{name}', name, place, shape)


def mount(name, parent, spot, out, x=None, under=None):
    """A node that never moves, whose own y looks along `out`. What's below it is still given in the bay's frame, and turns or slides along [0, 1, 0]."""
    way = (BAY @ under if under else BAY).to_3x3()
    f = toward((0, 0, 0), out, x)
    x, y = (way @ f.col[0].to_3d()).normalized(), (way @ f.col[2].to_3d()).normalized()
    world = lambda v: Vector((-v.y, v.x, v.z))
    wanted = Matrix((world(x), world(y.cross(x)), world(y))).transposed()
    above = kit.aimed.get(parent, Matrix.Identity(3))
    thing = node(name, parent, (BAY @ under if under else BAY) @ Vector(spot))
    thing.rotation_euler = (above.transposed() @ wanted).to_euler()
    kit.aimed[name] = wanted
    return name


def bolts(name, parent, spots, out, shape, under=None, way=None):
    """Equal bolts from the shared library that all point the same way: `<name>-1`, …, below `mount-<name>`. `way`: how far they move in an exploded view."""
    on = mount(f'mount-{name}', parent, spots[0], out, under=under)
    lead = (BAY @ under if under else BAY)
    extras = {'out': turned_out(on, way)} if way else {}
    for k, spot in enumerate(spots, 1):
        node(name if len(spots) == 1 else f'{name}-{k}', on, lead @ Vector(spot), shape=shape, **extras)


def turned_out(on, way):
    """`extras.out` counts in the parent's axes, so below a slanted mount the car's way has to be turned."""
    x, y, z = kit.aimed[on].transposed() @ Vector((way[0], -way[2], way[1]))
    return [x, z, -y]


def screwed(name, parent, at, way, geo, under=None, **extras):
    """One thing that turns around a slanted axis, such as a drain plug: below `mount-<name>`, its joint's axis is [0, 1, 0]."""
    on = mount(f'mount-{name}', parent, at, way, under=under)
    if 'out' in extras:
        extras['out'] = turned_out(on, extras['out'])
    part(name, on, at, geo, moves=True, under=under, **extras)


# ---------------------------------------------------------------- Shapes


def pillow(geo, mat, place, outline, low, high, edge=4, foot=0, draft=0.0, steps=3, caps=(True, True)):
    """
    A molded block: an outline in `place`'s x and y, from height `low` to `high`, with a round edge on top (`edge`) and below (`foot`).
    `draft`: how much narrower the top is, in mm on each side.
    """
    outline = [Vector(p) for p in outline]
    if area(outline) < 0:
        outline.reverse()
    rows = []
    for k in range(steps + 1) if foot else ():
        t = math.pi / 2 * k / steps
        rows.append((foot * (1 - math.sin(t)), low + foot * (1 - math.cos(t))))
    if not foot:
        rows.append((0, low))
    if edge:
        for k in range(steps + 1):
            t = math.pi / 2 * k / steps
            rows.append((draft + edge * (1 - math.cos(t)), high - edge * (1 - math.sin(t))))
    else:
        rows.append((draft, high))
    return loft(geo, mat, [[place @ Vector((p.x, p.y, z)) for p in (shrink(outline, by) if by else outline)] for by, z in rows], caps)


def stack(geo, mat, place, rows, steps=4, caps=(True, True)):
    """A molded shape through rounded rectangles: `rows` of (height, x0, x1, y0, y1, radius)."""
    return loft(geo, mat, [[place @ Vector((p.x, p.y, z)) for p in rect(x0, x1, y0, y1, r, steps)] for z, x0, x1, y0, y1, r in rows], caps)


def inside_out(geo):
    """The same faces, seen from within: the inner wall of a box that can be opened."""
    geo.faces = [face[::-1] for face in geo.faces]
    geo.normals = [[-n for n in normals][::-1] for normals in geo.normals]
    geo.uvs = [uvs and uvs[::-1] for uvs in geo.uvs]
    return geo


def ribbed(geo, mat, place, x0, x1, y0, y1, z, high, across, along, thick=1.6):
    """Stiffening ribs on a face: `across` of them along y, `along` along x."""
    geo.details.update(['ribs'])
    for k in range(across):
        x = x0 + (x1 - x0) * (k + 0.5) / across
        slab(geo, mat, rect(x - thick / 2, x + thick / 2, y0, y1), high, place @ Matrix.Translation((0, 0, z)), bevel=0.3, both=False)
    for k in range(along):
        y = y0 + (y1 - y0) * (k + 0.5) / along
        slab(geo, mat, rect(x0, x1, y - thick / 2, y + thick / 2), high, place @ Matrix.Translation((0, 0, z)), bevel=0.3, both=False)
    return geo


def drum(geo, mat, at, way, radius, length, edge=1.0, n=24):
    """A cylinder closed at both ends, from `at` along `way`."""
    return lathe(geo, mat, [(0.01, 0), (radius - edge, 0), (radius, edge), (radius, length - edge), (radius - edge, length)], toward(at, way), n)


def spout(geo, mat, at, way, outer, bore, length, bead=1.2, n=24):
    """A pipe end that a hose slips over, open, with its bead."""
    geo.details.update(['pipe'])
    r, b = outer / 2, bore / 2
    return revolve(geo, mat, [(b, 0), (r, 0), (r, length - 9), (r + bead, length - 7), (r + bead, length - 5), (r, length - 2), (r - 0.7, length), (b, length)], toward(at, way), n)


def rod(points, outer, step=5, n=20, over=0.0):
    """A closed round bar along a curve, for `carve`: a pipe's outside, or its bore with `over` mm more at both ends."""
    line = spline(points, step)
    if over:
        line = [line[0] + (line[0] - line[1]).normalized() * over, *line, line[-1] + (line[-1] - line[-2]).normalized() * over]
    side, rings = None, []
    for i, p in enumerate(line):
        way = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        side = way.orthogonal() if side is None else side
        side = (side - way * side.dot(way)).normalized()
        up = way.cross(side)
        rings.append([p + (side * math.cos(2 * math.pi * k / n) + up * math.sin(2 * math.pi * k / n)) * outer / 2 for k in range(n)])
    return loft(Geo(), 'plastic-black', rings)


def neck(at, way, outer, bore, length, bead=1.2, n=24, inward=0.0, deep=None):
    """
    A `spout` for `carve`: its solid pipe end, and the bore that opens it into the room behind. `inward`: how far the pipe itself goes back
    from `at`, so that it's one with a slanted wall. `deep`: how far back the bore goes, 6 mm more than that by itself.
    """
    r = outer / 2
    place = toward(at, way)
    solid = revolve(Geo(), 'plastic-black', [(0, -inward), (r, -inward), (r, length - 9), (r + bead, length - 7), (r + bead, length - 5), (r, length - 2), (r - 0.7, length), (0, length)], place, n)
    deep = inward + 6 if deep is None else deep
    return solid, revolve(Geo(), 'plastic-black', [(0, -deep), (bore / 2, -deep), (bore / 2, length + 1), (0, length + 1)], place, n)


def vessel(geo, mat, solids, room, necks=(), cuts=(), sharp=40):
    """A tank or housing that holds something: `solids` joined with its pipe ends, and `room` (closed shapes) and their bores taken out. `necks`: from `neck`."""
    geo.details.update(['pipe'] if necks else [])
    return carve(geo, mat, [*solids, *(solid for solid, _ in necks)], [*room, *cuts, *(bore for _, bore in necks)], sharp)


def tab(geo, mat, at, normal, along, length, width, thick, hole=0, boss=0):
    """A flat ear with a round end and a hole: `at` is the hole's middle on its lower face, `along` points back to what it holds."""
    geo.details.update(['bosses'])
    place = toward(at, normal, along)
    outline = [Vector((width / 2 * math.cos(t), width / 2 * math.sin(t))) for t in (math.radians(90 + 180 * k / 10) for k in range(11))]
    outline += [Vector((length, -width / 2)), Vector((length, width / 2))]
    slab(geo, mat, outline, thick, place, [circle(0, 0, hole / 2, 14)] if hole else (), bevel=0.6)
    if boss:
        revolve(geo, 'steel-zinc-plated', [(hole / 2 - 0.05, -0.3), (boss / 2, -0.3), (boss / 2, thick + 0.3), (hole / 2 - 0.05, thick + 0.3)], place, 16)
    return geo


def hose(geo, points, outer, wall=3.5, mat='rubber', step=6, n=16, ridge=0, pitch=6):
    """A hose along a curve, hollow all the way, with a real wall. With a `ridge` it's a corrugated one."""
    geo.details.update(['hose'])
    line = spline(points, pitch / 4 if ridge else step)
    folds(line, outer / 2)
    side = None
    loops = []
    for i, p in enumerate(line):
        way = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        side = way.orthogonal() if side is None else side
        side = (side - way * side.dot(way)).normalized()
        up = way.cross(side)
        r = outer / 2 - (ridge * (0.5 - 0.5 * math.cos(math.pi * 2 * i / 4)) if ridge else 0)
        loops.append((p, side.copy(), up, r))
    ring = lambda p, a, b, r: [p + (a * math.cos(2 * math.pi * k / n) + b * math.sin(2 * math.pi * k / n)) * r for k in range(n)]
    whole = [ring(*one) for one in loops]
    inner = [ring(p, a, b, outer / 2 - wall) for p, a, b, _ in loops]
    # Out along its outside, back along its inside, and closed: a wall all the way, that fluids can run through.
    loft(geo, mat, [*whole, *inner[::-1], whole[0]], (False, False))
    return geo


def ends(points):
    """Where a hose starts and stops, and the ways it goes there: for its clamps."""
    line = spline(points, 4)
    return (line[0], (line[1] - line[0]).normalized()), (line[-1], (line[-2] - line[-1]).normalized())


def clamps(name, parent, points, shape, inset=10, both=(True, True)):
    """Spring clamps of the shared library on a hose's ends: `<name>-1` and `-2`."""
    k = 0
    for (at, way), wanted in zip(ends(points), both):
        if wanted:
            k += 1
            on = f'{name}-{k}' if all(both) else name
            here = mount(f'mount-{on}', parent, at + way * inset, way)
            node(on, here, BAY @ (at + way * inset), shape=shape)


def plug(geo, at, way, up, wide, high, long, wires=0, mat='plastic-black', wire=1.6, lock=True):
    """A connector: its housing from `at` along `way`, a lock on the `up` side, a skirt, and short wires out of its rear."""
    geo.details.update(['plug'])
    place = toward(at, way, Vector(way).cross(Vector(up)))
    stack(geo, mat, place, [(0, -wide / 2, wide / 2, -high / 2, high / 2, 1.5), (long * 0.55, -wide / 2, wide / 2, -high / 2, high / 2, 1.5), (long * 0.56, -wide / 2 + 1.2, wide / 2 - 1.2, -high / 2 + 1.2, high / 2 - 1.2, 1.5), (long, -wide / 2 + 1.6, wide / 2 - 1.6, -high / 2 + 1.6, high / 2 - 1.6, 1.5)], 2)
    side = 1 if (place.to_3x3() @ Vector((0, 1, 0))).dot(Vector(up)) > 0 else -1
    if lock:
        y0, y1 = sorted((side * high / 2 - side * 0.5, side * (high / 2 + 3)))
        box(shape := Geo(), mat, -wide * 0.2, wide * 0.2, y0, y1, 2, long * 0.8, 0.8)
        geo.put(shape, place)
    for k in range(wires):
        x = (k - (wires - 1) / 2) * min(wire * 1.6, (wide - 5) / max(1, wires))
        lathe(geo, 'rubber', [(wire / 2, long - 1), (wire / 2, long + 14)], place @ Matrix.Translation((x, 0, 0)), 6)
    return geo


def knurled(geo, mat, place, radius, low, high, teeth=36, deep=1.2, dome=1.5):
    """A cap's grip: a drum with grooves around it."""
    n = teeth * 2
    ring = lambda by, z, flat=False: [place @ Vector(((radius - by - (0 if flat or k % 2 else deep)) * math.cos(2 * math.pi * k / n), (radius - by - (0 if flat or k % 2 else deep)) * math.sin(2 * math.pi * k / n), z)) for k in range(n)]
    return loft(geo, mat, [ring(deep, low, True), ring(0, low), ring(0, high - dome), ring(deep + dome, high, True)])
