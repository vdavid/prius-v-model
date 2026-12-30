"""
What a car's electrics are made of, by size: computers, relays, bulbs, small sensors and antennas, brackets, and harnesses with their troughs. On top of
details.py and bay.py. Everything stands in a `place` (bay.toward(at, out, x)): x across, y up along the part, z out of what it's screwed to.

    unit(geo, place, 160, 180, 28, plugs=[(0, 120, 24)], tabs=3)      # a computer with one long socket at its lower edge
    trough(geo, line, 26, 18, (0, 1, 0))                              # the channel that holds a harness, and its lid with lid=True
    run(geo, line, 14)                                                # a bundle in tape, with ties; loom=True for a ribbed sleeve

A harness's way comes from blender/room.py, which writes routes.json out of a plan.
"""
import json
import math

from mathutils import Matrix, Vector

import details as D
from bay import stack as bay_stack  # noqa: F401  (builds draw with it)
from kit import Geo, box, circle, fillet, frame, lathe, loft, rect, slab

V = Vector
WIRE = ('rubber', 'plastic-white', 'wire-blue', 'wire-brown', 'label-red', 'plastic-gray')


def routes(file):
    """The lines of a plan's routes.json: {name: [places]}."""
    with open(file, encoding='utf8') as read:
        return {name: [V(p) for p in one['line']] for name, one in json.load(read).items()}


def shifted(place, x=0.0, y=0.0, z=0.0):
    return place @ Matrix.Translation((x, y, z))


def ear(geo, place, x, y, way, long=16, wide=14, hole=6.5, thick=1.6, mat='steel-galvanized', bolt=True, foot=0.0):
    """A pressed ear with a round end that sticks out from (x, y) along `way` (degrees), with its bolt. `foot`: how far it steps down."""
    a = math.radians(way)
    here = shifted(place, x, y) @ Matrix.Rotation(a, 4, 'Z')
    r = wide / 2
    end = [(long + r * math.cos(t), r * math.sin(t)) for t in (math.radians(-90 + 180 * k / 8) for k in range(9))]
    outline = [(0, -r), *end, (0, r)]
    slab(geo, mat, outline, thick, shifted(here, z=-foot), [[V(p) for p in circle(long, 0, hole / 2, 12)]], 0.3)
    if foot:
        slab(geo, mat, [(-thick, -r), (0, -r), (0, r), (-thick, r)], foot + thick, shifted(here, z=-foot), (), 0.2)
    if bolt:
        D.bolt(geo, here @ V((long, 0, thick - foot)), here.to_3x3() @ V((0, 0, 1)), 6, '5T')
    return D.has(geo, 'bolts')


def socket(geo, place, x, y, z, wide, high, mat='plastic-white', ways=8, plugged=True, deep=9, tail=22, seal=None):
    """The mouth of a computer in its lower edge, at (x, y, z) facing -y, with the harness's plug in it and its first wires."""
    here = shifted(place, x, y, z)
    ring = lambda by, at: [here @ V((p.x, -at, p.y)) for p in rect(-wide / 2 + by, wide / 2 - by, -high / 2 + by, high / 2 - by, 1.0, 2)]
    loft(geo, mat, [ring(0, -2), ring(0, deep - 0.5), ring(0.4, deep), ring(1.6, deep), ring(1.7, 1.5)])
    if plugged:
        rot = here.to_3x3()
        D.plug(geo, here @ V((0, -2.5, 0)), rot @ V((0, -1, 0)), rot @ V((0, 0, 1)), wide - 3.6, high - 3.6, deep + 9, mat='plastic-gray' if mat == 'plastic-white' else mat, ways=ways, wire=1.6, tail=tail, seal=seal, lock='top' if high > 11 else None)
    else:
        for k in range(min(ways, 14)):
            box(pin := Geo(), 'steel-zinc-plated', -wide / 2 + 3 + k * (wide - 6) / max(1, min(ways, 14) - 1) - 0.4, -wide / 2 + 3 + k * (wide - 6) / max(1, min(ways, 14) - 1) + 0.4, -deep + 3, 0, -0.4, 0.4, 0.1)
            geo.put(pin, here)
    return D.has(geo, 'plug')


def unit(geo, place, wide, long, high, plugs=(), mat='plastic-black', tabs=2, label='unread-code', socket_mat='plastic-white', ends=2, field=True, plugged=True, edge=1.8, draft=1.0):
    """
    A computer's case: two halves with the seam between them, a raised field on the lid, snap tabs along its sides, sockets in its lower edge
    (`plugs`: x, width, height, and optionally the number of wires to draw), ridges that a holder grips (`ends`), and its `label`: one of labels/, or a list of (name, x, y, and optionally how wide).
    """
    outline = rect(-wide / 2, wide / 2, -long / 2, long / 2, 3, 3)
    D.body(geo, mat, place, outline, 0, high, edge, 0.8, draft)
    if high > 10 and min(wide, long) > 14:
        # Its walls are 2 mm, and lean with the draft.
        lean = high * math.tan(math.radians(draft)) + max(0, edge - 2)
        D.insides(geo, mat, place, D.grown(outline, -lean), 0, high, 2.0)
    D.seam_line(geo, mat, place, outline, high * 0.42, 0.5, 1.2)
    if field:
        inner = rect(-wide / 2 + 7, wide / 2 - 7, -long / 2 + 9, long / 2 - 7, 5, 3)
        slab(geo, mat, inner, 0.8, shifted(place, z=high - 0.1), (), 0.4, False)
    for side in (-1, 1):
        for k in range(tabs):
            y = long * ((k + 0.5) / tabs - 0.5)
            box(tab := Geo(), mat, *sorted((side * (wide / 2 - 1), side * (wide / 2 + 2.6))), y - 5.5, y + 5.5, high * 0.15, high * 0.72, 0.5)
            box(tab, mat, *sorted((side * (wide / 2 + 1), side * (wide / 2 + 3.4))), y - 3, y + 3, high * 0.42, high * 0.6, 0.3)
            geo.put(tab, place)
    for k in range(ends):
        x = wide * ((k + 0.5) / ends - 0.5)
        box(lug := Geo(), mat, x - 6, x + 6, long / 2 - 1, long / 2 + 3.5, high * 0.25, high * 0.75, 0.5)
        geo.put(lug, place)
    for x, w, h, *ways in plugs:
        socket(geo, place, x, -long / 2, high * 0.45, w, min(h, high - 3), socket_mat, ways[0] if ways else max(4, min(20, int(w / 6))), plugged)
    top = high + (0.75 if field else 0)
    for name, x, y, *w in [(label, 0, -long * 0.08)] if isinstance(label, str) else label or ():
        D.label(geo, shifted(place, x, y, top), name, wide=w[0] if w else None)
    return D.has(geo, 'molding', 'clips')


def relay(geo, place, wide=15, long=13, high=26, mat='plastic-black', name=True):
    """A plug-in relay: a cube with a narrower foot, and its blades."""
    D.body(geo, mat, place, rect(-wide / 2, wide / 2, -long / 2, long / 2, 1.2, 2), 3, high, 1.0, 0, 0.8)
    D.body(geo, mat, place, rect(-wide / 2 + 0.7, wide / 2 - 0.7, -long / 2 + 0.7, long / 2 - 0.7, 1, 2), 0, 3.2, 0.3, 0, 0)
    for x, y in ((-wide * 0.28, 0), (wide * 0.28, 0), (0, long * 0.28), (0, -long * 0.28)):
        box(pin := Geo(), 'copper', x - 0.4, x + 0.4, y - 2, y + 2, -7, 0.2, 0.1)
        geo.put(pin, place)
    if name:
        D.label(geo, shifted(place, 0, 0, high), 'unread-tag', wide=wide * 0.7)
    return D.has(geo, 'molding')


def bulb(geo, place, glass=16, long=32, base=15, foot=16, mat='glass-clear', wedge=True):
    """A bulb, its tip along z: the glass drop with a wire in it, on a wedge or a metal cap."""
    r = glass / 2
    drop = [(r * 0.45, 0), (r * 0.5, long * 0.12), (r * 0.86, long * 0.42), (r, long * 0.62), (r * 0.86, long * 0.84), (r * 0.45, long * 0.97), (0.05, long)]
    lathe(geo, mat, drop, place, 20)
    D.skin(geo, 'steel-zinc-plated', D.along([place @ V(p) for p in ((-r * 0.35, 0, long * 0.05), (-r * 0.35, 0, long * 0.5), (0, 0, long * 0.56), (r * 0.35, 0, long * 0.5), (r * 0.35, 0, long * 0.05))], 2), 0.3, 5)
    if wedge:
        box(low := Geo(), 'plastic-gray', -base / 2, base / 2, -2.4, 2.4, -foot, 0.8, 0.8)
        geo.put(low, place)
    else:
        lathe(geo, 'steel-zinc-plated', [(base / 2, -foot), (base / 2, -1), (base / 2 - 0.8, 0.6), (r * 0.45, 1.2)], place, 24)
    return D.has(geo, 'glass')


def sensor(geo, place, wide, long, high, plug=(18, 14, 24), mat='plastic-black', ears=((1, 0),), size=6):
    """A small molded sensor on a foot with bolt ears, its plug along -y. `ears`: which way they stick out."""
    D.body(geo, mat, place, rect(-wide / 2, wide / 2, -long / 2, long / 2, 3, 3), 0, high, 2, 0, 2)
    D.body(geo, mat, place, rect(-wide / 2 - 1.5, wide / 2 + 1.5, -long / 2 - 1.5, long / 2 + 1.5, 4, 3), 0, 3, 0.8, 0, 0)
    for x, y in ears:
        far = (wide if x else long) / 2
        ear(geo, place, x * far, y * far, math.degrees(math.atan2(y, x)), 9, 15, size + 0.6, 3.4, mat)
    rot = place.to_3x3()
    w, h, l = plug
    D.plug(geo, place @ V((0, -long / 2 + 1, high * 0.5)), rot @ V((0, -1, 0)), rot @ V((0, 0, 1)), w, min(h, high), l, 'plastic-gray', ways=2, tail=16, mate=3)
    return D.has(geo, 'molding')


def bar_antenna(geo, place, long=92, wide=15, high=11, clips=2, mat='plastic-black', plug_way=1):
    """The coil in a bar that finds the key: a flat molded bar with snap feet, and its plug at one end."""
    D.body(geo, mat, place, rect(-long / 2, long / 2, -wide / 2, wide / 2, 2, 2), 0, high, 1.5, 0, 1)
    D.body(geo, mat, place, rect(-long / 2 + 8, long / 2 - 8, -wide / 2 - 1.2, wide / 2 + 1.2, 2, 2), 1.5, high - 3, 0.8, 0, 0)
    for k in range(clips):
        x = long * ((k + 0.5) / clips - 0.5) * 0.8
        for side in (-1, 1):
            box(foot := Geo(), mat, x - 5, x + 5, *sorted((side * (wide / 2), side * (wide / 2 + 4))), 0, 2, 0.5)
            geo.put(foot, place)
    rot = place.to_3x3()
    D.plug(geo, place @ V((plug_way * (long / 2 - 1), 0, high / 2)), rot @ V((plug_way, 0, 0)), rot @ V((0, 0, 1)), wide * 0.75, high * 0.8, 15, 'plastic-white', ways=2, tail=12, lock=None)
    return D.has(geo, 'molding', 'clips')


# ---------------------------------------------------------------- Harnesses


def part_of(line, start, stop):
    """The piece of a line from `start` to `stop`, in mm along it. A negative one counts from its end."""
    places = [V(p) for p in line]
    far = [0.0]
    for a, b in zip(places, places[1:]):
        far.append(far[-1] + (b - a).length)
    start, stop = (v + far[-1] if v < 0 else min(v, far[-1]) for v in (start, stop))

    def at(s):
        k = next((k for k in range(1, len(far)) if far[k] >= s - 1e-6), len(far) - 1)
        return places[k - 1].lerp(places[k], (s - far[k - 1]) / max(1e-9, far[k] - far[k - 1]))

    return [at(start), *(p for p, s in zip(places, far) if start + 2 < s < stop - 2), at(stop)]


def length(line):
    return sum((V(b) - V(a)).length for a, b in zip(line, line[1:]))


def run(geo, line, outer, loom=False, mat=None, ties=260, near=False):
    """A bundle of wires along a line: in tape, or in a ribbed sleeve, tied every `ties` mm. Clean ends."""
    line = [V(p) for p in line]
    if loom:
        D.loom(geo, line, outer, mat or 'plastic-black', near)
    else:
        D.taped(geo, line, outer, mat or 'tape-black', n=10 if outer > 8 else 8)
    places = D.along(line, 8)
    if ties:
        for s in range(int(ties / 2), int(places[-1][4]) - 20, int(ties)):
            p, _, _, way, _ = min(places, key=lambda one: abs(one[4] - s))
            D.tie(geo, p, way, outer + 0.4)
    return geo


def fan(geo, line, plugs, outer=5.0, spread=14, back=False):
    """
    The end of a harness: from the last point of a line, one short branch to each of `plugs`, a list of (at, way, wide, high, long, wires, material).
    `at` is where the plug's open end is, and `way` leads from there to its wires.
    """
    end = V(line[0] if back else line[-1])
    for at, way, wide, high, long, ways, mat in plugs:
        at, way = V(at), V(way).normalized()
        up = V((0, 1, 0)) if abs(way.y) < 0.8 else V((0, 0, 1))
        D.plug(geo, at, way, up, wide, high, long, mat, ways=0)
        tail = at + way * (long - 1)
        D.taped(geo, [tail, tail + way * min(spread, (end - tail).length * 0.3), end.lerp(tail, 0.25), end], outer, n=8)
    return D.has(geo, 'plug')


def trough(geo, line, wide, high, up=(0, 1, 0), lid=False, wall=1.8, mat='plastic-black', feet=(), ribs=26.0, clips=2):
    """
    A molded channel along a line, open toward `up`, with ribs around it, snap hooks at its edge, and ears with bolts at `feet` (mm along it, side -1 or 1).
    With `lid` it's the cover that closes the same channel from above.
    """
    up = V(up).normalized()
    line = [V(p) for p in line]
    places = D.along(line, 9)
    w, h = wide / 2, high / 2
    if lid:
        shape = [(-w - 2.4, h - 5), (-w - 2.4, h + 1.2), (-w - 1.2, h + 2.4), (w + 1.2, h + 2.4), (w + 2.4, h + 1.2), (w + 2.4, h - 5), (w + 0.6, h - 5), (w + 0.6, h + 0.5), (-w - 0.6, h + 0.5), (-w - 0.6, h - 5)]
    else:
        shape = [(-w, h), (-w, -h + 1.5), (-w + 1.5, -h), (w - 1.5, -h), (w, -h + 1.5), (w, h), (w - wall, h), (w - wall, -h + wall), (-w + wall, -h + wall), (-w + wall, h)]
    frames = []
    for p, _, _, way, s in places:
        side = way.cross(up)
        side = side.normalized() if side.length > 0.2 else (frames[-1][1] if frames else way.orthogonal().normalized())
        frames.append((p, side, side.cross(way).normalized(), way, s))
    loft(geo, mat, [[p + a * x + b * y for x, y in shape] for p, a, b, _, _ in frames])
    total = frames[-1][4]
    near = lambda s: min(frames, key=lambda one: abs(one[4] - s))
    for k in range(1, int(total / ribs)):
        p, a, b, way, _ = near(k * ribs)
        here = Matrix((a, b, way)).transposed().to_4x4()
        here.translation = p
        rib = Geo()
        if lid:
            box(rib, mat, -w - 1, w + 1, h + 1.6, h + 3.6, -0.8, 0.8, 0.3)
        else:
            for x0, x1, y0, y1 in ((-w - 1.6, -w + 0.4, -h + 1, h - 2), (w - 0.4, w + 1.6, -h + 1, h - 2), (-w + 1, w - 1, -h - 1.6, -h + 0.4)):
                box(rib, mat, x0, x1, y0, y1, -0.8, 0.8, 0.3)
        geo.put(rib, here)
    for k in range(clips):
        p, a, b, way, _ = near(total * (k + 0.5) / clips)
        for side in (-1, 1):
            here = Matrix((way * side, b, a * side)).transposed().to_4x4()
            here.translation = p + a * side * (w + (2.2 if lid else -0.2)) + b * (h - 6)
            D.clip(geo, mat, here, long=8)
    for s, side in feet:
        p, a, b, way, _ = near(s)
        here = Matrix((a * side, (b.cross(a * side)).normalized(), b)).transposed().to_4x4()
        here.translation = p + a * side * (w - 1) - b * h
        ear(geo, here, 0, 0, 0, 13, 16, 6.6, 2.6, mat)
    return D.has(geo, 'molding', 'clips', 'ribs')


def holder(geo, place, wide, long, high, cells=(3, 2), mat='plastic-black', feet=((-1, 0), (1, 0))):
    """What connectors plug into where harnesses meet: an open frame of cells with walls, snap hooks, and ears."""
    w, l = wide / 2, long / 2
    nx, ny = cells
    slab(geo, mat, rect(-w, w, -l, l, 2, 2), 2.2, place, (), 0.4)
    walls = Geo()
    for k in range(nx + 1):
        x = -w + 1 + k * (wide - 2) / nx
        box(walls, mat, x - 0.9, x + 0.9, -l, l, 1.5, high, 0.4)
    for k in range(ny + 1):
        y = -l + 1 + k * (long - 2) / ny
        box(walls, mat, -w, w, y - 0.9, y + 0.9, 1.5, high * (1 if k in (0, ny) else 0.8), 0.4)
    geo.put(walls, place)
    for side in (-1, 1):
        D.clip(geo, mat, place @ Matrix.Translation((0, side * l, high * 0.5)) @ Matrix(((-side, 0, 0, 0), (0, 0, side, 0), (0, 1, 0, 0), (0, 0, 0, 1))), long=min(10, high * 0.6))
    for x, y in feet:
        ear(geo, place, x * w, y * l, math.degrees(math.atan2(y, x)), 11, 15, 6.6, 2.4, mat)
    return D.has(geo, 'molding', 'clips', 'ribs')


def bracket(geo, mat, points, wide, across, thick=1.6, holes=()):
    """A bent strip of sheet: along `points`, `wide` in the direction `across`, with a bolt at each of `holes` (index of the leg, share along it, whether bolted)."""
    points, across = [V(p) for p in points], V(across).normalized()
    outs = []
    for k in range(len(points)):
        a = (points[k] - points[k - 1]).normalized() if k else None
        b = (points[k + 1] - points[k]).normalized() if k < len(points) - 1 else None
        n = sum((across.cross(one).normalized() for one in (a, b) if one), V())
        n.normalize()
        outs.append(n / max(0.5, n.dot(across.cross(b or a).normalized())))
    outline = [*points, *(p + n * thick for p, n in zip(reversed(points), reversed(outs)))]
    loft(geo, mat, [[p + across * s for p in outline] for s in (-wide / 2, wide / 2)])
    for k, share, *_ in holes:
        a, b = points[k], points[k + 1]
        n = across.cross((b - a).normalized()).normalized()
        D.bolt(geo, a.lerp(b, share) + n * thick, n, 6, '5T')
    return D.has(geo, 'pressing', 'flange', 'bolts', 'holes')


# ---------------------------------------------------------------- Where things stand in the car

FACES = {'rear': ((0, 0, -1), (-1, 0, 0)), 'front': ((0, 0, 1), (1, 0, 0)), 'left': ((1, 0, 0), (0, 0, -1)), 'right': ((-1, 0, 0), (0, 0, 1)), 'up': ((0, 1, 0), (1, 0, 0)), 'down': ((0, -1, 0), (1, 0, 0))}


def facing(at, face, turn=0.0):
    """A place in the car's axes whose z looks to its left, right, front, rear, up, or down, and whose y points up for the first four. `turn` it around z, in degrees."""
    out, x = FACES[face]
    out, x = V(out), V(x)
    y = out.cross(x)
    place = Matrix((x, y, out)).transposed().to_4x4()
    place.translation = V(at)
    return place @ Matrix.Rotation(math.radians(turn), 4, 'Z')
