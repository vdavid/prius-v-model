"""
What real parts of a kind have, one line each: ribbed sleeves, tape, clamps, plugs, boots, cast and molded housings, pressed sheets,
welds, stickers, marked bolts. On top of kit.py, in its frame and millimeters. `blender/make.sh details` draws the board of all.

Every function takes a `Geo` first, gives it back, and notes on it what it added (`geo.details`). kit.node writes that into the file as
`extras.details`, and `go run ./cmd/parts looks` compares it with what a part of its kind has to have (factory/kinds.json).
Sizes come from standards or makers where there are any (SIZES below), else from photos of this car's parts.
"""
import json
import math
import os
import random
import re

import bpy
from mathutils import Matrix, Vector

from kit import Geo, Press, area, box, circle, fillet, folds, frame, lathe, loft, rect, revolve, sheet, shrink, slab, spline

# ---------------------------------------------------------------- Sizes: what's published, and what we read off photos

# Corrugated sleeves by their makers: outer to inner diameter (Altech Polyflex NW10, Woer BW, HellermannTyton CTN).
SLEEVES = [(7.2, 5.2), (9, 6), (10, 7), (13, 9.9), (14, 11), (15.8, 12), (17.8, 13.1), (20, 16), (23.7, 19.4), (33.1, 27.2)]
SLEEVE_PITCH = 0.25  # of the outer diameter: 16 ribs counted on the battery's sleeves, in two photos
TAPE = 19  # wide, laid with half of it over the last turn
# DIN 3021 spring clamps: up to this hose, the band's thickness. The band is 12 wide, its ears stand up by 10 and are 7 and 5.8 wide.
SPRING_CLAMPS = [(18, 0.8), (25, 1.3), (40, 1.7), (55, 2.1), (999, 2.6)]
WORM_CLAMPS = [(50, 9), (999, 12)]  # DIN 3017: up to this hose, the band's width
EAR_CLAMP = (7, 0.6)  # width and thickness
SPOT = 5  # a spot weld is this times the root of the sheet's thickness wide (ISO 14373), and the next is 25 to 50 mm away
# Die casting guides: 1.5 degrees of draft outside, ribs 0.6 of the wall, outer edges are the wall plus half of it round, pins 6 to 12 mm.
DRAFT, WALL, RIB, PIN = 1.5, 3.0, 0.6, 8
# Toyota's marks on hexagon heads: raised lines by strength class. A flange bolt without any is 4T, with two 6T.
HEAD_LINES = {'4T': 0, '5T': 2, '6T': 2, '7T': 3, '8T': 4, '9T': 5, '10T': 6}


def upto(table, value):
    """The first row whose limit isn't below `value`."""
    return next(row for row in table if row[0] >= value)


def has(geo, *names):
    """Notes what a shape has. Call it yourself for a detail that you drew by hand."""
    geo.details.update(names)
    return geo


def facing(at, out, x=None):
    """A matrix at `at` whose z looks along `out`, and whose x is as close to `x` as it can be."""
    out = Vector(out).normalized()
    x = Vector(x) if x is not None else Vector((1, 0, 0)) if abs(out.x) < 0.9 else Vector((0, 1, 0))
    x = (x - out * x.dot(out)).normalized()
    return frame(at, x, out.cross(x))


def along(points, step):
    """Places along a smooth curve: (point, side, up, way, length so far). The sides don't twist."""
    line = spline(points, step)
    side, far, out = None, 0, []
    for i, p in enumerate(line):
        way = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        side = way.orthogonal() if side is None else side
        side = (side - way * side.dot(way)).normalized()
        far += (p - line[i - 1]).length if i else 0
        out.append((p, side.copy(), way.cross(side), way, far))
    return out


def skin(geo, mat, line, radius, n=12, turn=0.0, caps=True, sharp=50):
    """A tube through `along`'s places. `radius` is a number or a function of (length so far, angle). `turn`: how far along a texture climbs per round, in mm."""
    grow = radius if callable(radius) else lambda s, t: radius
    verts, faces, uvs = [], [], []
    middle = max(grow(line[0][4], 0), 0.5)
    wide = max(1, round(2 * math.pi * middle / 12)) * 12
    for p, a, b, _, s in line:
        verts += [p + (a * math.cos(t) + b * math.sin(t)) * grow(s, t) for t in (2 * math.pi * k / n for k in range(n))]
    for i in range(len(line) - 1):
        for k in range(n):
            j = (k + 1) % n
            faces.append((i * n + k, i * n + j, (i + 1) * n + j, (i + 1) * n + k))
            s, e = line[i][4], line[i + 1][4]
            u, w = wide * k / n, wide * (k + 1) / n
            c, d = turn * k / n, turn * (k + 1) / n
            uvs.append([(u, s + c), (w, s + d), (w, e + d), (u, e + c)])
    if caps:
        faces += [tuple(range(n))[::-1], tuple(range(len(verts) - n, len(verts)))]
        uvs += [None, None]
    return geo.add(verts, faces, mat, sharp=sharp, uvs=[uv or [(0, 0)] * n for uv in uvs])


# ---------------------------------------------------------------- Wires


def loom(geo, points, outer, mat='cable-orange', near=True, n=14):
    """
    The ribbed sleeve around cables. `near=False` for what nobody sees up close, or for meters of it: smooth, with the ribs as a
    texture, for a tenth of the triangles.
    """
    if not near:
        return has(skin(geo, {'cable-orange': 'loom-orange'}.get(mat, 'loom-black'), along(points, 6), outer / 2, n), 'loom')
    inner = upto([*SLEEVES, (999, outer * 0.8)], outer)[1]
    pitch = max(2.0, outer * SLEEVE_PITCH)
    deep = max(0.5, (outer - inner) / 2 - 0.35)
    length = along(points, 2)[-1][4]
    ribs = max(2, round(length / pitch))
    path = along(points, length / ribs / 8)
    # A flat top, half of the pitch wide, steep flanks, and a round valley.
    shape = [(0, 0), (4, 0), (5.2, 1), (6.8, 1)]
    line, deeps = [], []
    for r in range(ribs):
        for at, down in shape:
            i = r * 8 + at
            k = min(int(i), len(path) - 2)
            f = min(1, i - k)
            a, b = path[k], path[k + 1]
            line.append((a[0].lerp(b[0], f), a[1], a[2], a[3], a[4] + (b[4] - a[4]) * f))
            deeps.append(down * deep)
    line.append(path[-1])
    deeps.append(0)
    depth = {s[4]: d for s, d in zip(line, deeps)}
    return has(skin(geo, mat, line, lambda s, t: outer / 2 - depth[s], n, sharp=35), 'loom')


def taped(geo, points, outer, mat='tape-black', lumps=0.04, n=12):
    """Wires wrapped in tape, each turn half over the last. The turns are a texture. `lumps`: how uneven the bundle inside is."""
    noise = random.Random(len(points) * 100 + int(outer * 10))
    waves = [(noise.uniform(18, 60), noise.uniform(0, 6), noise.randint(1, 3), noise.uniform(0.3, 1)) for _ in range(4)]
    bump = lambda s, t: outer / 2 * (1 + lumps * sum(w * math.sin(s / far * 6.3 + turn * t + shift) for far, shift, turn, w in waves) / 2)
    return has(skin(geo, mat, along(points, 5), bump, n, turn=TAPE / 2, sharp=80), 'tape')


def wires(geo, points, count=6, thick=1.8, mats=('wire-brown', 'plastic-white', 'wire-blue', 'rubber', 'label-red', 'plastic-gray'), twist=90, n=6):
    """An open bundle: `count` wires side by side that turn around each other once every `twist` mm."""
    spots, ring = [(0, 0)], 1
    while len(spots) < count:
        spots += [(ring * thick * 1.02, 2 * math.pi * k / (6 * ring) + ring) for k in range(6 * ring)]
        ring += 1
    if count < 6:
        spots = [(thick * 0.55 / math.sin(math.pi / max(2, count)), 2 * math.pi * k / count) for k in range(count)]
    line = along(points, 7)
    for k, (r, t) in enumerate(spots[:count]):
        own = []
        for p, a, b, way, s in line:
            turn = t + 2 * math.pi * s / twist
            own.append((p + (a * math.cos(turn) + b * math.sin(turn)) * r, a, b, way, s))
        skin(geo, mats[k % len(mats)], own, thick / 2, n)
    return has(geo, 'wires')


def tie(geo, at, way, outer, mat='plastic-black', wide=4.6):
    """A cable tie around something `outer` thick, with its lock and cut tail."""
    place = facing(at, way)
    r = outer / 2
    revolve(geo, mat, [(r - 0.1, -wide / 2), (r + 1.2, -wide / 2), (r + 1.2, wide / 2), (r - 0.1, wide / 2)], place, 20)
    box(lock := Geo(), mat, r + 0.4, r + 5, -3.6, 3.6, -wide / 2 - 1, wide / 2 + 1, 0.6)
    box(lock, mat, r + 4.5, r + 8, -0.6, 0.6, -wide / 2, wide / 2, 0.2)
    return has(geo.put(lock, place), 'tie')


def flag(geo, at, way, outer, long=38, wide=14, mat='label-white', aside=0.0):
    """The paper tag that harness makers fold around a sleeve."""
    place = facing(at, way) @ Matrix.Rotation(aside, 4, 'Z')
    r = outer / 2 + 0.7
    outline = [(r * math.cos(t), r * math.sin(t)) for t in (math.radians(20 + 320 * k / 12) for k in range(13))]
    path = [(r + long, 0.35), (r + long * 0.5, 0.9), *outline, (r + long * 0.5, -0.9), (r + long, -0.35)]
    rows = [[place @ Vector((x, y, z)) for x, y in path] for z in (-wide / 2, wide / 2)]
    m = len(path)
    verts = rows[0] + rows[1]
    faces = [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)]
    geo.add(verts, faces, mat, sharp=60)
    return has(geo.add(verts, [f[::-1] for f in faces], mat, sharp=60), 'sticker')


def plug(geo, at, way, up, wide, high, long, mat='plastic-gray', ways=4, wire=1.8, tail=18, lock='top', seal=None, mats=None, mate=0.0):
    """
    A wiring plug, from its open end `at` along `way` to the wires: a stepped housing with guide ribs, a sprung lock on the `up` side, a
    collar, and its wires. `ways`: how many wires (0: none, and a sleeve can start there). `seal`: a material for the rubber or the
    secondary lock that shows as a colored edge. `mate`: how much of the other half's collar shows in front of it, in mm.
    """
    place = facing(at, way, Vector(way).cross(Vector(up)))
    if (place.to_3x3() @ Vector((0, 1, 0))).dot(Vector(up)) < 0:
        place = place @ Matrix.Rotation(math.pi, 4, 'Z')
    ring = lambda z, by, r=1.4: [place @ Vector((p.x, p.y, z)) for p in rect(-wide / 2 + by, wide / 2 - by, -high / 2 + by, high / 2 - by, max(0.3, r), 2)]
    step = min(1.4, min(wide, high) * 0.09)
    loft(geo, mat, [ring(2, step + 0.8), ring(0, step + 0.8), ring(0, 0.5), ring(0.5, 0), ring(long * 0.52, 0), ring(long * 0.52 + 0.5, step), ring(long - 1.4, step + long * 0.01), ring(long, step + 1)])
    if seal:
        loft(geo, seal, [ring(long * 0.52, 0.25), ring(long * 0.52 + 1.8, 0.25)])
    if mate:
        loft(geo, mat, [ring(-mate, 0.4), ring(-mate + 0.5, -0.9), ring(1.4, -0.9), ring(1.4, 0.2)])
    body = Geo()
    thin = max(0.7, min(1.4, wide * 0.05))
    # Guide ribs along both sides and the bottom.
    for x in (-wide * 0.3, 0, wide * 0.3) if wide > 14 else (0,):
        box(body, mat, x - thin / 2, x + thin / 2, -high / 2 - thin * 0.8, -high / 2 + 1, 1.5, long * 0.5, 0.25)
    for side in (-1, 1):
        for y in (-high * 0.22, high * 0.22) if high > 11 else (0,):
            box(body, mat, *sorted((side * (wide / 2 - 1), side * (wide / 2 + thin * 0.8))), y - thin / 2, y + thin / 2, 1.5, long * 0.5, 0.25)
    if lock == 'top':
        # A tongue held at one end, between two guards, with the bar that one presses.
        w = min(wide * 0.42, 12)
        h = high / 2
        for side in (-1, 1):
            box(body, mat, *sorted((side * (w / 2 + 0.7), side * (w / 2 + 2))), h - 0.8, h + 3.2, 1, long * 0.86, 0.4)
        box(body, mat, -w / 2, w / 2, h + 0.9, h + 2.2, 2, long * 0.8, 0.4)
        box(body, mat, -w / 2, w / 2, h - 0.6, h + 1.4, 1.2, 4, 0.4)
        box(body, mat, -w / 2 - 0.4, w / 2 + 0.4, h + 1.6, h + 3.4, long * 0.66, long * 0.82, 0.5)
    geo.put(body, place)
    if ways:
        rows = 1 if ways <= 3 or high < 9 else 2
        cols = math.ceil(ways / rows)
        colors = mats or ('rubber', 'plastic-white', 'wire-blue', 'wire-brown', 'label-red', 'plastic-gray')
        for k in range(ways):
            c, r = k % cols, k // cols
            x = (c - (cols - 1) / 2) * min((wide - 5) / max(1, cols), wire * 2.2)
            y = (r - (rows - 1) / 2) * min(high * 0.42, wire * 2.4)
            path = [place @ Vector((x * f, y * f, long + z)) for f, z in ((1, -1.5), (1, tail * 0.25), (0.75, tail * 0.65), (0.5, tail))]
            skin(geo, colors[k % len(colors)], along(path, 5), wire / 2, 6)
        has(geo, 'wires')
    return has(geo, 'plug')


# ---------------------------------------------------------------- Hoses


def spring_clamp(geo, at, way, outer, aside=0.0, mat='steel-zinc-plated'):
    """A spring band clamp by DIN 3021 on a hose `outer` thick: its band, and the two ears that pliers squeeze."""
    thick = upto(SPRING_CLAMPS, outer)[1]
    place = facing(at, way) @ Matrix.Rotation(aside, 4, 'Z')
    r, w = outer / 2 - 0.25, 6
    band = [(r, -w), (r + thick, -w), (r + thick, w), (r, w)]
    # The band is split along the middle: one ear's tongue runs between the other one's two arms.
    revolve(geo, mat, band, place, 36, 22, 338)
    revolve(geo, mat, [(r, -2.4), (r + thick, -2.4), (r + thick, 2.4), (r, 2.4)], place, 4, -22, 12)
    for z in (-1, 1):
        a, b = sorted((z * 3, z * 6))
        revolve(geo, mat, [(r, a), (r + thick, a), (r + thick, b), (r, b)], place, 4, -12, 22)
    for turn, wide in ((12, 5.8), (-12, 12)):
        here = place @ Matrix.Rotation(math.radians(turn), 4, 'Z')
        box(ear := Geo(), mat, r, r + thick + 9, -thick / 2, thick / 2, -wide / 2, wide / 2, 0.35)
        box(ear, mat, r + thick + 8, r + thick + 9, *((-thick / 2, thick + 1.6) if turn > 0 else (-thick - 1.6, thick / 2)), -wide / 2, wide / 2, 0.35)
        geo.put(ear, here)
    return has(geo, 'clamp')


def worm_clamp(geo, at, way, outer, aside=0.0, mat='steel-zinc-plated'):
    """A screw clamp by DIN 3017: the slotted band, its housing, and the hex screw."""
    w = upto(WORM_CLAMPS, outer)[1]
    place = facing(at, way) @ Matrix.Rotation(aside, 4, 'Z')
    r = outer / 2 - 0.25
    revolve(geo, mat, [(r, -w / 2), (r + 0.7, -w / 2), (r + 0.7, w / 2), (r, w / 2)], place, 40)
    # The band's free end, which sticks out behind the screw, with its slots.
    revolve(geo, mat, [(r + 0.7, -w / 2 + 0.3), (r + 1.4, -w / 2 + 0.3), (r + 1.4, w / 2 - 0.3), (r + 0.7, w / 2 - 0.3)], place, 8, 8, 62)
    for k in range(10):
        here = place @ Matrix.Rotation(math.radians(24 + k * 3.6), 4, 'Z') @ Matrix.Rotation(0.12, 4, 'X')
        box(cut := Geo(), 'paint-black', r + 1.36, r + 1.46, -0.35, 0.35, -w * 0.27, w * 0.27, 0)
        geo.put(cut, here)
    box(house := Geo(), mat, r + 0.4, r + 9, -7, 7, -w / 2 - 0.8, w / 2 + 0.8, 1.6, 2)
    geo.put(house, place)
    bar = place @ Matrix.Translation((r + 5, -6, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    hexhead(geo, bar, 7, 4, flange=9.5)
    lathe(geo, mat, [(2.8, -14), (2.8, -19), (2, -20)][::-1], bar, 10)
    return has(geo, 'clamp')


def ear_clamp(geo, at, way, outer, aside=0.0, mat='steel-zinc-plated', wide=None):
    """A crimped clamp with one ear, as on drive shaft boots and fuel hoses."""
    w, thick = wide or EAR_CLAMP[0], EAR_CLAMP[1]
    place = facing(at, way) @ Matrix.Rotation(aside, 4, 'Z')
    r = outer / 2 - 0.2
    revolve(geo, mat, [(r, -w / 2), (r + thick, -w / 2), (r + thick, w / 2), (r, w / 2)], place, 40)
    revolve(geo, mat, [(r + thick, -w / 2 + 0.2), (r + thick * 2, -w / 2 + 0.2), (r + thick * 2, w / 2 - 0.2), (r + thick, w / 2 - 0.2)], place, 12, 12, 100)
    ear = [(-3.4, 0), (-2.2, 2.6), (-3, 4.6), (-1.4, 5.6), (1.4, 5.6), (3, 4.6), (2.2, 2.6), (3.4, 0)]
    slab(shape := Geo(), mat, ear, w - 0.6, facing((r + 0.2, 0, -w / 2 + 0.3), (0, 0, 1), (0, 1, 0)) @ Matrix.Diagonal((1, -1, 1, 1)), (), 0.3)
    return has(geo.put(shape, place), 'clamp')


CLAMPS = {'spring': spring_clamp, 'worm': worm_clamp, 'ear': ear_clamp}


def hollow(geo, mat, line, radius, bore, n=16, sharp=50):
    """A pipe's or hose's whole wall along `along`'s places: its outside, its bore of radius `bore`, and the ring at each end. Fluids can run through it."""
    folds([place[0] for place in line], radius(line[len(line) // 2][4], 0))
    skin(geo, mat, line, radius, n, caps=False, sharp=sharp)
    ring = lambda place, r: [place[0] + (place[1] * math.cos(t) + place[2] * math.sin(t)) * r for t in (2 * math.pi * k / n for k in range(n))]
    rings = [ring(line[0], radius(line[0][4], 0)), *[ring(place, bore) for place in line], ring(line[-1], radius(line[-1][4], 0))]
    faces = [(i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n) for i in range(len(rings) - 1) for k in range(n)]
    return geo.add([v for one in rings for v in one], faces, mat, sharp=sharp)


def hose(geo, points, outer, wall=3.5, mat='rubber', clamps='spring', inset=12, bead=1.0, stripe=None, sides=(True, True), aside=0.0, n=20):
    """
    A rubber hose as it sits on its pipes, hollow all the way: ends with a round edge, a swelling where it goes over each pipe's bead, and its clamps
    there: 'spring', 'worm', 'ear', or None when they're parts of their own (their nodes need `CLAMPS` or the shared library).
    `stripe`: a material for the line that shows how to turn it. `sides`: which ends have a pipe.
    """
    line = along(points, 4)
    far = line[-1][4]

    def swell(s, t):
        r = outer / 2
        for d, wanted in zip((s, far - s), sides):
            if d < 1.3:
                r -= (1.3 - d) * 0.6
            if wanted:
                r += bead * math.exp(-(((d - inset - 11) / 4) ** 2)) - (0.45 if clamps and abs(d - inset) < 4 else 0)
        return r

    hollow(geo, mat, line, swell, outer / 2 - wall, n)
    if stripe:
        half = 1.1 / (outer / 2)
        verts = [p + (a * math.cos(t) + b * math.sin(t)) * (swell(s, 0) + 0.08) for p, a, b, _, s in line[4:-4] for t in (-half, half)]
        geo.add(verts, [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(len(verts) // 2 - 1)], stripe)
    if clamps:
        for (p, _, _, way, _), wanted in zip((line[min(len(line) - 1, round(inset / far * (len(line) - 1)))], line[max(0, round((1 - inset / far) * (len(line) - 1)))]), sides):
            if wanted:
                CLAMPS[clamps](geo, p, way, outer, aside)
    return has(geo, 'hose')


def pipe(geo, points, outer, mat='aluminum-machined', beads=(True, True), n=16, wall=1.5):
    """A bent metal pipe, hollow all the way, with the rolled bead near its ends that keeps a hose on."""
    line = along(points, 3)
    far = line[-1][4]
    grow = lambda s, t: outer / 2 + sum(max(0, 1.2 - ((min(s, far) if k == 0 else far - s) - 7) ** 2 * 0.28) for k in (0, 1) if beads[k])
    return has(hollow(geo, mat, line, grow, outer / 2 - wall, n, 60), 'pipe')


def boot(geo, start, stop, r0, r1, folds=5, deep=None, mat='rubber', cuffs=8, clamps=None, n=32):
    """
    A bellows between two places, from radius `r0` to `r1`, with a cuff at each end: drive shaft, steering rack, or damper. Hollow, so
    `kit.flex` can bend it. `clamps='ear'` puts one on each cuff.
    """
    start, stop = Vector(start), Vector(stop)
    long = (stop - start).length
    place = facing(start, stop - start)
    deep = deep or min(long / folds * 0.75, min(r0, r1) * 0.55)
    span = long - 2 * cuffs
    out = [(r0 - 0.4, 0), (r0, 0.6), (r0, cuffs - 1.2), (r0 + 0.8, cuffs - 0.6)]
    for k in range(folds):
        a, b = (k + 0.5) / folds, (k + 1) / folds
        for t, up in ((a - 0.13 / folds, 0.95), (a, 1), (a + 0.13 / folds, 0.95), *(((b - 0.09 / folds, 0.06), (b, 0), (b + 0.09 / folds, 0.06)) if k < folds - 1 else ())):
            out.append((r0 + (r1 - r0) * t + deep * up, cuffs + span * t))
    out += [(r1 + 0.8, long - cuffs + 0.6), (r1, long - cuffs + 1.2), (r1, long - 0.6), (r1 - 0.4, long)]
    revolve(geo, mat, out + [(r - 1.8, z) for r, z in reversed(out)], place, n, sharp=65)
    if clamps:
        for z, r in ((cuffs / 2, r0), (long - cuffs / 2, r1)):
            CLAMPS[clamps](geo, place @ Vector((0, 0, z)), stop - start, r * 2)
    return has(geo, 'boot')


# ---------------------------------------------------------------- Bolts


def hexhead(geo, place, wrench, high, flange=0, grade='8T', mat='steel-zinc-plated'):
    """A hexagon head standing on z = 0: corners cut round by the 30 degree chamfer, Toyota's raised lines on top, and a cone flange."""
    if flange:
        lathe(geo, mat, [(flange / 2, 0), (flange / 2, 0.9), (wrench * 0.55, 2.3)], place, 24)
    r, flat = wrench / math.sqrt(3), wrench / 2
    n = 36
    turn = lambda k: 2 * math.pi * k / n
    # How far the hexagon's side is at an angle, and where the cone cuts it: lower at the corners.
    side = lambda t: flat / math.cos((t + math.pi / 6) % (math.pi / 3) - math.pi / 6)
    top = flat * 0.95
    rows = [[(side(turn(k)), 0 if not flange else 1.4) for k in range(n)], [(side(turn(k)), high - (side(turn(k)) - top) * 0.58) for k in range(n)], [(top, high)] * n]
    verts = [(q * math.cos(turn(k)), q * math.sin(turn(k)), z) for row in rows for k, (q, z) in enumerate(row)]
    faces = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(2) for k in range(n)]
    geo.put(Geo().add(verts, [*faces, tuple(range(2 * n, 3 * n))], mat, sharp=25), place)
    lines = HEAD_LINES[grade] if wrench >= 8 else 0
    for k in range(lines):
        here = place @ Matrix.Rotation(2 * math.pi * k / lines, 4, 'Z')
        box(mark := Geo(), mat, flat * 0.4, flat * 0.82, -0.35, 0.35, high - 0.2, high + 0.25, 0.1)
        geo.put(mark, here)
    return has(geo, 'bolt')


def bolt(geo, at, way, size=6, grade='8T', washer=True, stud=0, dab=None, turn=0.0):
    """
    A bolt's head by its thread `size` (M5 to M14), or with `stud` a nut on a stud that stands up by that many mm. `dab`: the material of the paint
    stroke that a worker leaves after tightening: many have it. `washer` may be its diameter in mm. For bolts that a guide undoes, use the shared library (kit.standard).
    """
    wrench, high = {5: (8, 4), 6: (10, 5), 8: (12, 6.5), 10: (14, 8), 12: (17, 9.5), 14: (19, 11)}[size]
    place = facing(at, way) @ Matrix.Rotation(turn or (sum(Vector(at)) * 0.37) % 1.05, 4, 'Z')
    hexhead(geo, place, wrench, high, 0 if not washer else size * 2.4 if washer is True else washer, '4T' if stud else grade)
    if stud:
        rings = [(size / 2, high - 0.5)]
        while rings[-1][1] < stud - 1.5:
            rings += [(size / 2 - 0.45, rings[-1][1] + 0.5), (size / 2, rings[-1][1] + 1)]
        lathe(geo, 'steel-zinc-plated', [*rings, (size / 2 - 0.8, rings[-1][1] + 1)], place, 12)
        has(geo, 'thread')
    if dab:
        box(paint := Geo(), dab, wrench * 0.2, size * 1.35, -0.9, 0.9, high - 1.4, high + 0.3, 0.3)
        box(paint, dab, wrench * 0.5, size * 1.45, -1, 1, -0.1, 2, 0.3)
        geo.put(paint, place)
    return geo


# ---------------------------------------------------------------- Castings and moldings


def grown(outline, by):
    return shrink(outline, -by) if by else outline


def body(geo, mat, place, outline, low, high, edge=3.0, foot=0.0, draft=DRAFT, wall=0.0, steps=3):
    """A block that came out of a mold: `draft` in degrees narrows it toward the top, edges are round. `wall`: open below, this thick."""
    outline = [Vector(p) for p in outline]
    if area(outline) < 0:
        outline.reverse()
    lean = math.tan(math.radians(draft))
    ring = lambda by, z: [place @ Vector((p.x, p.y, z)) for p in grown(outline, -by)]
    rows = [(foot * (1 - math.sin(t)), low + foot * (1 - math.cos(t))) for t in (math.pi / 2 * k / steps for k in range(steps + 1))] if foot else [(0, low)]
    up = high - low - edge
    rows += [(lean * up + edge * (1 - math.cos(t)), high - edge * (1 - math.sin(t))) for t in (math.pi / 2 * k / steps for k in range(steps + 1))]
    if wall:
        inner = [(wall + lean * up, high - wall), (wall, low), ]
        return loft(geo, mat, [ring(*r) for r in inner + rows], (True, True))
    return loft(geo, mat, [ring(*r) for r in rows], (True, True))


def seam_line(geo, mat, place, outline, z, out=0.35, wide=0.8):
    """The line where a mold's halves met, all around an outline at height `z`."""
    ring = lambda by, at: [place @ Vector((p.x, p.y, at)) for p in grown([Vector(p) for p in outline], by)]
    loft(geo, mat, [ring(-0.4, z - wide / 2), ring(out, z - wide * 0.15), ring(out, z + wide * 0.15), ring(-0.4, z + wide / 2)], (False, False))
    return has(geo, 'parting-line')


def rib(geo, mat, place, a, b, high, thick=WALL * RIB, z=0.0, ends=0.6):
    """A stiffening rib from `a` to `b` in `place`'s x and y, `high` above `z`: narrower on top, sloping down at its ends."""
    a, b = Vector(a), Vector(b)
    long = (b - a).length
    way = (b - a) / long
    here = place @ frame((a.x, a.y, z), (way.x, way.y, 0), (-way.y, way.x, 0))
    t, top, back = thick / 2, max(0.3, thick / 2 - high * 0.03), min(long * 0.3, high * ends)
    rows = [((0, long), t + 0.8, -0.3), ((0.3, long - 0.3), t, 0.7), ((back, long - back), top, high - 0.3), ((back + 0.3, long - back - 0.3), top - 0.25, high)]
    return has(loft(geo, mat, [[here @ Vector(p) for p in ((x0, -w, h), (x1, -w, h), (x1, w, h), (x0, w, h))] for (x0, x1), w, h in rows]), 'ribs')


def ribs(geo, mat, place, x0, x1, y0, y1, high, across=4, along=0, z=0.0, thick=WALL * RIB):
    """A field of ribs: `across` of them side by side along x, `along` crossing them."""
    for k in range(across):
        x = x0 + (x1 - x0) * (k + 0.5) / across
        rib(geo, mat, place, (x, y0), (x, y1), high, thick, z)
    for k in range(along):
        y = y0 + (y1 - y0) * (k + 0.5) / along
        rib(geo, mat, place, (x0, y), (x1, y), high, thick, z)
    return geo


def boss(geo, mat, place, x, y, high, hole=6.0, outer=None, z=0.0, gussets=0, face=None, turn=0.0):
    """A screw's or bolt's post, twice as thick as its `hole`, with a round foot, a milled `face` (its material), and `gussets` that brace it."""
    outer = outer or max(hole * 2, hole + 5)
    r, h = outer / 2, hole / 2
    here = place @ Matrix.Translation((x, y, z))
    lean = high * math.tan(math.radians(DRAFT))
    deep = min(high * 0.8, hole * 2)
    outside = [(r + lean + 2, -0.3), (r + lean + 0.6, 0.5), (r + lean, 2), (r, high)]
    revolve(geo, [mat, mat, mat, face or mat, mat, 'paint-black', mat], [*outside, (h, high), (h, high - deep), (0, high - deep)], here, 20)
    for k in range(gussets):
        t = turn + 2 * math.pi * k / gussets
        rib(geo, mat, here, (r * 0.8 * math.cos(t), r * 0.8 * math.sin(t)), (r * 2.1 * math.cos(t), r * 2.1 * math.sin(t)), high * 0.7, 1.8, ends=1.6)
    return has(geo, 'bosses', *(['machined'] if face else []))


def raised(geo, mat, place, text, tall=5.0, high=0.7):
    """Raised letters, as molds leave them: a part number or `>PP-T20<`. `place`'s x is the way one reads. Never Toyota's logo."""
    curve = bpy.data.curves.new('text', 'FONT')
    curve.body, curve.size, curve.align_x, curve.align_y, curve.resolution_u = text, tall * 1.35, 'CENTER', 'CENTER', 2
    curve.extrude = high / 2
    thing = bpy.data.objects.new('text', curve)
    bpy.context.scene.collection.objects.link(thing)
    mesh = thing.to_mesh()
    geo.put(Geo().add([v.co + Vector((0, 0, high / 2 - 0.02)) for v in mesh.vertices], [p.vertices[:] for p in mesh.polygons], mat, sharp=30), place)
    bpy.data.objects.remove(thing)
    bpy.data.curves.remove(curve)
    return has(geo, 'letters')


def pins(geo, mat, place, spots, z, size=PIN):
    """The round marks where pins pushed a casting out of its mold."""
    for x, y in spots:
        revolve(geo, mat, [(size / 2 - 0.5, -0.1), (size / 2 + 0.5, -0.1), (size / 2 + 0.15, 0.3), (size / 2 - 0.15, 0.3)], place @ Matrix.Translation((x, y, z)), 16)
    return has(geo, 'pin-marks')


def within(room):
    """A closed shape seen from within: the inner wall of whatever it's put into. `loft` turns each shape outward by itself, so reversing its rows does nothing."""
    room.faces = [face[::-1] for face in room.faces]
    room.normals = [[-n for n in normals][::-1] for normals in room.normals]
    room.uvs = [uvs and uvs[::-1] for uvs in room.uvs]
    return room


def insides(geo, mat, place, outline, low, high, wall=2.0, boards=1):
    """
    The room in a block of `body`: without it, a computer weighs like a brick. `outline`, `low`, and `high` are the block's own. In it are `boards`: circuit boards
    with what's soldered on them, drawn as one plate of 4 mm each, which weighs as much (0.4 g/cm²).
    """
    geo.put(within(body(Geo(), mat, place, grown(outline, -wall), low + wall, high - wall, 0.5, 0, 0)), Matrix())
    for k in range(boards):
        z = low + (high - low) * (k + 1) / (boards + 1)
        body(geo, 'plastic-gray', place, grown(outline, -wall - 1.5), z - 2, z + 2, 0.3, 0, 0)
    return geo


def housing(geo, place, outline, low, high, mat='aluminum-cast', edge=4.0, flange=8.0, thick=5.0, bolts=(), size=6, rib_grid=(0, 0), rib_high=4.0, letters='', face='aluminum-machined'):
    """
    A cast housing on its flange: leaning walls, round edges, the mold's line, a milled seat with a post and a bolt at each of `bolts` (x, y in `place`), ribs over the
    top (`rib_grid`: across, along), pin marks, and raised `letters`. For a freer shape, use `kit.cast`, and put these details on it one by one.
    """
    outline = [Vector(p) for p in outline]
    foot = grown(outline, flange)
    body(geo, mat, place, foot, low, low + thick, 1.2, 0.0, 1)
    seam_line(geo, mat, place, foot, low + thick * 0.45)
    loft(geo, face, [[place @ Vector((p.x, p.y, z)) for p in grown(foot, by)] for by, z in ((-0.8, low - 0.6), (-0.8, low + 0.05))], (True, False))
    body(geo, mat, place, outline, low + thick - 0.5, high, edge)
    xs, ys = [p.x for p in outline], [p.y for p in outline]
    x0, x1, y0, y1 = min(xs) + edge * 2, max(xs) - edge * 2, min(ys) + edge * 2, max(ys) - edge * 2
    if any(rib_grid):
        ribs(geo, mat, place, x0, x1, y0, y1, rib_high, *rib_grid, z=high - 0.1)
    else:
        pins(geo, mat, place, [(x0 + 6, y0 + 6), (x1 - 6, y1 - 6)], high)
    for x, y in bolts:
        boss(geo, mat, place, x, y, thick * 0.6, size, size * 2.6, low + thick - 0.3, face=face)
        spot = place @ Vector((x, y, low + thick * 1.6 - 0.3))
        bolt(geo, spot, place.to_3x3() @ Vector((0, 0, 1)), size)
    if letters:
        raised(geo, mat, place @ Matrix.Translation(((x0 + x1) / 2, y0 + (y1 - y0) * 0.22, high)), letters, min(7, (y1 - y0) * 0.14))
    return has(geo, 'casting', 'machined')


def clip(geo, mat, place, x=0.0, y=0.0, wide=8.0, long=10.0, z=0.0):
    """A snap hook: a tongue in a frame, with the catch it snaps over. It stands along `place`'s y, facing z."""
    here = place @ Matrix.Translation((x, y, z))
    box(shape := Geo(), mat, -wide / 2, wide / 2, -long / 2, long / 2, -0.2, 1.6, 0.4)
    for side in (-1, 1):
        box(shape, mat, *sorted((side * (wide / 2 + 0.6), side * (wide / 2 + 2))), -long / 2, long / 2, -0.2, 2.4, 0.4)
    ramp = [(-long * 0.05, 1.4), (long * 0.12, 3.4), (long * 0.25, 3.4), (long * 0.25, 1.4)]
    slab(shape, mat, ramp, wide * 0.6, facing((-wide * 0.3, 0, 0), (1, 0, 0), (0, 1, 0)), (), 0.2)
    return has(geo.put(shape, here), 'clips')


def around(outline, count, start=0.5):
    """`count` even places on an outline: (x, y, angle of the way out)."""
    points = [Vector(p) for p in outline]
    if area(points) < 0:
        points.reverse()
    lengths = [(points[(i + 1) % len(points)] - p).length for i, p in enumerate(points)]
    out = []
    for k in range(count):
        rest = sum(lengths) * (k + start) / count
        for i, long in enumerate(lengths):
            if rest <= long:
                way = (points[(i + 1) % len(points)] - points[i]).normalized()
                p = points[i] + way * rest
                out.append((p.x, p.y, math.atan2(-way.x, way.y)))
                break
            rest -= long
    return out


def molded(geo, place, outline, low, high, mat='plastic-black', edge=3.0, wall=2.5, lip=3.0, clips=4, rib_grid=(0, 0), rib_high=1.6, letters='', draft=2.0, clip_start=0.5):
    """
    A molded cover or box, hollow and open below: leaning walls, round edges, a lip around its foot, snap `clips` around it, ribs on top, and
    raised `letters` (`>PP<`). For another shape, draw it with `loft` and put `clip`, `ribs`, `raised`, and `seam_line` on it.
    """
    outline = [Vector(p) for p in outline]
    body(geo, mat, place, outline, low, high, edge, 0, draft, wall)
    if lip:
        foot = grown(outline, lip)
        loft(geo, mat, [[place @ Vector((p.x, p.y, z)) for p in ring] for ring, z in ((outline, low), (grown(foot, -0.4), low), (foot, low + 0.4), (foot, low + wall - 0.5), (grown(foot, -0.5), low + wall), (grown(outline, -0.3), low + wall))], (False, False))
    for x, y, t in around(grown(outline, 0.2), clips, clip_start):
        side = place @ Matrix.Translation((x, y, low + min(9, (high - low) * 0.4))) @ Matrix.Rotation(t, 4, 'Z') @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
        clip(geo, mat, side, long=min(10, (high - low) * 0.5))
    xs, ys = [p.x for p in outline], [p.y for p in outline]
    x0, x1, y0, y1 = min(xs) + edge * 2, max(xs) - edge * 2, min(ys) + edge * 2, max(ys) - edge * 2
    if any(rib_grid):
        ribs(geo, mat, place, x0, x1, y0, y1, rib_high, *rib_grid, z=high - 0.1, thick=1.4)
    if letters:
        raised(geo, mat, place @ Matrix.Translation(((x0 + x1) / 2, y0 + (y1 - y0) * 0.2, high)), letters, min(6, (y1 - y0) * 0.12), 0.35)
    return has(geo, 'molding')


def fins(geo, mat, place, x0, x1, y0, y1, high, pitch=6.0, thick=1.8, z=0.0):
    """Cooling fins along y."""
    count = max(2, round((x1 - x0) / pitch))
    for k in range(count + 1):
        x = x0 + (x1 - x0) * k / count
        rib(geo, mat, place, (x, y0), (x, y1), high, thick, z, 0.25)
    return has(geo, 'fins')


# ---------------------------------------------------------------- Pressed sheet


def bead(a, b, wide=12.0, high=3.0, slope=None):
    """A `Press` for `kit.sheet`: a stiffening bead with round ends, from `a` to `b` on the sheet."""
    a, b = Vector(a), Vector(b)
    way = (b - a).normalized()
    turn = math.atan2(way.y, way.x)
    r = wide / 2
    outline = [b + Vector((math.cos(turn + t), math.sin(turn + t))) * r for t in (math.radians(-90 + 180 * k / 8) for k in range(9))]
    outline += [a - Vector((math.cos(turn + t), math.sin(turn + t))) * r for t in (math.radians(-90 + 180 * k / 8) for k in range(9))]
    return Press(outline, high, slope or r * 0.75)


def seat(x, y, size=6, high=1.5):
    """The raised round field that a bolt or a nut sits on, for `kit.sheet`: (its `Press`, the hole)."""
    return Press(circle(x, y, size * 2, 20), high, size * 0.5), circle(x, y, size / 2 + 0.5, 14)


def pressed(geo, mat, outline, place, beads=(), seats=(), holes=(), presses=(), flange=0.0, thick=1.2, spots=(), **more):
    """
    A pressed sheet with what stiffens one: `beads` as (a, b) or (a, b, wide, high), bolt `seats` as (x, y) or (x, y, size), `holes`,
    a turned-down edge (`flange`, its height), and spot welds at `spots`. `more` goes to `kit.sheet` (profile, rolls).
    """
    fields = list(presses) + [bead(*one) for one in beads]
    cuts = [list(h) for h in holes]
    for one in seats:
        press, hole = seat(*one)
        fields.append(press)
        cuts.append(hole)
    sheet(geo, mat, outline, place, fields, cuts, rim=thick, **more)
    has(geo, 'pressing', *(['beads'] if beads or presses else []), *(['holes'] if cuts else []))
    if flange:
        points = [Vector(p) for p in outline]
        if area(points) < 0:
            points.reverse()
        r = min(3.0, flange * 0.4)
        rows = [(0, 0), *[(r * math.sin(t), -r * (1 - math.cos(t))) for t in (math.pi / 8, math.pi / 4, math.pi * 3 / 8, math.pi / 2)], (r, -flange), (r - thick, -flange), (r - thick, -r), (-1, -thick)]
        # `place` may mirror, so the faces' way has to follow it.
        rings = [[Vector(place(p.x, p.y, h)) for p in grown(points, by)] for by, h in rows]
        loft(geo, mat, rings, (False, False))
        has(geo, 'flange')
    if spots:
        up = Vector(place(0, 0, 1)) - Vector(place(0, 0, 0))
        spot_welds(geo, [place(x, y, sum(f.at(x, y) for f in fields)) for x, y in spots], up, thick, mat)
    return geo


def spot_welds(geo, spots, out, thick=1.0, mat='steel-galvanized'):
    """Spot welds on a sheet, as places: a flat dent with a pushed-up ring, 5 times the root of the sheet's thickness wide."""
    r = SPOT * math.sqrt(thick) / 2 + 0.4
    for at in spots:
        lathe(geo, mat, [(r + 0.7, -0.02), (r + 0.2, 0.22), (r - 0.4, 0.1), (r - 1, 0.04)], facing(at, out), 14)
    return has(geo, 'spot-welds')


def spot_line(a, b, pitch=35.0):
    """Places for `spot_welds` from `a` to `b`, evenly, about `pitch` apart."""
    a, b = Vector(a), Vector(b)
    n = max(1, round((b - a).length / pitch))
    return [a.lerp(b, k / n) for k in range(n + 1)]


def weld(geo, points, out, leg=5.0, mat='steel-bare', ripple=2.2):
    """A weld seam along a line: round, with the ripples of a robot's torch, and round ends. `out` points out of the corner that it fills."""
    out = Vector(out).normalized()
    line = along(points, ripple / 2)
    verts, m = [], 6
    for i, (p, _, _, way, s) in enumerate(line):
        side = way.cross(out).normalized()
        end = min(1, (min(s, line[-1][4] - s) + 0.4) / leg)
        size = leg * math.sqrt(end) * (1 if i % 2 else 0.9)
        # The ripples trail behind the torch in the middle.
        verts += [p + side * math.cos(t) * size * 0.8 + out * (math.sin(t) * size * 0.6 - 0.3) + way * math.sin(t) * ripple * 0.7 for t in (math.pi * k / (m - 1) for k in range(m))]
    faces = [(i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k) for i in range(len(line) - 1) for k in range(m - 1)]
    a, b, c = (Vector(verts[i]) for i in faces[2][:3])
    if (b - a).cross(c - a).dot(out) < 0:
        faces = [f[::-1] for f in faces]
    return has(geo.add(verts, faces, mat, sharp=55), 'weld')


# ---------------------------------------------------------------- Stickers


LABELS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../labels')


def label(geo, place, name, wide=None, bend=0.0, across='x', lift=0.12):
    """
    The real label `name` (labels/<name>.svg), its middle at `place`, reading along x, facing z. It has its own size, or `wide` mm
    with its proportions. `bend`: the radius of the round thing it's on, and it curves along x, or along y with `across='y'`.
    """
    with open(os.path.join(LABELS, f'{name}.svg')) as file:
        text = file.read()
    w, h = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', text).groups())
    about = json.loads(re.search(r'<metadata>(.*?)</metadata>', text, re.S).group(1))
    scale = (wide or w) / w
    if about.get('round') == 'full':
        outline = [Vector((p.x, p.y * h / w)) for p in circle(0, 0, w / 2, 36)]
    else:
        outline = rect(-w / 2, w / 2, -h / 2, h / 2, about.get('round', 0), 4)
    flat = [Vector(p) for p in outline]
    if bend:
        long = w if across == 'x' else h
        cuts = max(4, min(24, int(math.degrees(long * scale / bend) / 6)))
        # Strips along the round side, each a flat field between two lines.
        edges = [-long / 2 + long * k / cuts for k in range(cuts + 1)]
        other = (h if across == 'x' else w) / 2
        pick = (lambda a, b: (a, b)) if across == 'x' else (lambda a, b: (b, a))
        flat = [Vector(pick(a, b)) for a in edges for b in (-other, other)]
        faces = [[2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1] if across == 'x' else [2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2] for k in range(cuts)]
    else:
        faces = [list(range(len(flat)))]

    def on(p):
        x, y = p.x * scale, p.y * scale
        if not bend:
            return Vector((x, y, lift))
        t = (x if across == 'x' else y) / bend
        a, z = (bend + lift) * math.sin(t), (bend + lift) * math.cos(t) - bend
        return Vector((a, y, z)) if across == 'x' else Vector((x, a, z))

    uvs = [[(flat[i].x / w + 0.5, flat[i].y / h + 0.5) for i in face] for face in faces]
    geo.add([place @ on(p) for p in flat], faces, f'label:{name}', sharp=60, uvs=uvs)
    return has(geo, 'sticker')


def sticker(geo, place, wide, high, kind='text', head=None, seed=1):
    """
    A label, its middle at `place`, reading along x. `kind`: 'text' (rows of words), 'warning' (a colored `head` with a triangle, and
    text), 'code' (a barcode and numbers), 'number' (one row). Words are only bars, as text looks from afar, and never a real label's.
    """
    noise = random.Random(seed)
    layer = lambda mat, x0, x1, y0, y1, z=0.13: slab(geo, mat, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z, place, (), 0.02, False)
    slab(geo, 'label-white', rect(-wide / 2, wide / 2, -high / 2, high / 2, min(2, high * 0.08), 3), 0.1, place, (), 0.03, False)
    edge = min(wide, high) * 0.06

    def words(x0, x1, y0, y1, tall):
        y = y1 - tall
        while y >= y0:
            x, stop = x0, x1 - (noise.random() < 0.3) * (x1 - x0) * noise.uniform(0.2, 0.6)
            while x < stop - tall:
                w = min(stop - x, tall * noise.uniform(0.8, 4.5))
                layer('label-gray', x, x + w, y + tall * 0.16, y + tall * 0.72)
                x += w + tall * 0.42
            y -= tall * 1.32

    x0, x1, y0, y1 = -wide / 2 + edge, wide / 2 - edge, -high / 2 + edge, high / 2 - edge
    small = max(1.3, high * 0.055)
    if kind == 'warning':
        color = head or 'label-red'
        cut = min(x0 + high * 0.75, x0 + (x1 - x0) * 0.4)
        layer(color, x0, cut, y1 - high * 0.24, y1)
        s = high * 0.09
        cx, cy = x0 + s * 1.7, y1 - high * 0.12
        slab(geo, 'label-white', [(cx - s, cy - s * 0.8), (cx + s, cy - s * 0.8), (cx, cy + s)], 0.17, place, (), 0.02, False)
        for k in range(2):
            layer('label-white', cx + s * 1.5 + k * s * 1.7, cx + s * 2.9 + k * s * 1.7, cy - s * 0.75, cy + s * 0.75, 0.17)
        # Small signs below it, round and three-cornered.
        r = high * 0.085
        cols = max(1, int((cut - x0) / (r * 2.4)))
        for k in range(cols * 2):
            sx, sy = x0 + r * 1.2 + (k % cols) * r * 2.4, y1 - high * 0.38 - (k // cols) * r * 2.5
            mat = ('label-yellow', 'label-red', 'label-blue')[k % 3]
            shape = circle(sx, sy, r, 12) if k % 3 else [Vector((sx - r, sy - r * 0.8)), Vector((sx + r, sy - r * 0.8)), Vector((sx, sy + r))]
            slab(geo, mat, shape, 0.13, place, (), 0.02, False)
            if k % 3 == 1:
                slab(geo, 'label-white', circle(sx, sy, r * 0.66, 12), 0.17, place, (), 0.02, False)
        words(cut + edge, x1, y0, y1, small)
        words(x0, cut, y0, y0 + high * 0.2, small * 1.3)
    elif kind == 'code':
        x = x0
        while x < x1 - 1:
            w = noise.choice((0.35, 0.35, 0.7, 1.05))
            layer('label-gray', x, min(x1, x + w), y0 + high * 0.34, y1)
            x += w + noise.choice((0.35, 0.7, 1.05))
        words(x0, x1, y0, y0 + high * 0.26, high * 0.17)
    elif kind == 'number':
        words(x0, x1, y0, y1, (y1 - y0) * 0.95)
    else:
        words(x0, x1, y0, y1, small * 1.2)
    return has(geo, 'sticker')
