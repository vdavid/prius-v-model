"""
The brakes and wheels of a Prius Plus (ZVW40, 16-inch wheels), the left front and the left rear corner:

    blender/make.sh brakes-and-wheels

Three frames, all in mm:
- the build's own, as kit.py has it: X to the rear, Y to the right, Z up. X = 0 is the middle between the axles.
- a wheel's: x to the rear, y up, z outward, and 0 is where the wheel presses on the disc's hat. `HUB[corner]` leads out of it.
- a caliper's: x (`t`) up along the pad, y (`r`) away from the axle, z (`a`) outward from the disc's middle. `BRAKE[corner]`.

The right corners aren't in the file: right.mjs makes them. See CLAUDE.md beside this.
"""
import json
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '../../blender')]
import numpy as np

import field
import wheels_tread as tread
from bay import hose as hollow
from bay import knurled
from details import has, raised, rib
from kit import Geo, begin, box, carve, cast, circle, drilled, fastener, fillet, finish, flex, frame, lathe, loft, mesh_of, node, rect, revolve, size, slab, spline, standard, tube

# ---------------------------------------------------------------- Sizes

with open(os.path.join(HERE, 'layout.json'), encoding='utf8') as file:
    LAYOUT = json.load(file)

RIM_R, RIM_W = size(203.2, 'published', '16 inches between the bead seats, as a radius'), size(165.1, 'published', '6.5 inches')
OFFSET = size(39, 'published', 'the mounting face is this far outward of the rim\'s middle')
FLANGE = size(17.5, 'published', 'height of a J flange, from the rim standard')
BOLTS_R, WHEEL_BORE = size(57.15, 'published', 'bolt circle'), size(60.1, 'published')
TIRE_R, TIRE_W, TREAD = size(326.5, 'published', 'Turanza T005: 653 mm across'), size(208, 'published', 'on a 6-inch rim'), size(7.1, 'published')

# From Brembo's drawings 09.A417.10 and 08.C931.11: see `front_disc`.
F_DISC = size({'r': 148, 'thick': 28, 'height': 49.3, 'hat': 6.3, 'bore': 31.03, 'hole': 7.275, 'gap': 13, 'fins': 58}, 'published')
R_DISC = size({'r': 145, 'thick': 12, 'height': 53.3, 'hat': 5.3, 'bore': 31.03, 'hole': 7.275, 'drum': 90.05, 'drum_wide': 31.7}, 'published')
F_PAD, R_PAD = size((146.7, 57, 17.5), 'published'), size((115.2, 45.7, 15.2), 'published', 'the Bosch pads on this car')
F_PISTON, R_PISTON = size((31.65, 49), 'published'), size((21.5, 44), 'published', 'its length is guessed')
F_HUB = size({'flange': 69.5, 'body': 45, 'spline': 14}, 'published')
R_HUB = size({'flange': 76, 'body': 37, 'depth': 64}, 'published')
SHOE_W = size(37, 'published')

# From blender/photos.mjs, moved along the pins to where new pads put the caliper. Errors: 3 to 8 mm, see CLAUDE.md.
F = size({'hole': (75, 65), 'pin': (85, 138), 'plate': (-49, -36), 'head': -94, 'back': -108, 'bridge': 164, 'edge': 46, 'half': 64, 'slot': (-36, 8), 'bleed': (38, 168)}, 'measured')
R = size({'hole': (56, 84), 'pin': (75, 151), 'plate': (-38, -25), 'head': -98, 'back': -96, 'bridge': 170, 'edge': 48, 'half': 58, 'window': (-42, -2, 18), 'port': (40, 126)}, 'measured')

I = Matrix.Identity(4)


def basis(x, y, z, at):
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = Vector(at)
    return m


HUB, BRAKE = {}, {}
for corner, l in LAYOUT.items():
    HUB[corner] = basis((1, 0, 0), (0, 0, 1), (0, -1, 0), (l['x'], l['mount'], l['z']))
    c, s = math.cos(math.radians(l['lift'])), math.sin(math.radians(l['lift']))
    BRAKE[corner] = basis((-l['way'] * s, 0, c), (l['way'] * c, 0, s), (0, -1, 0), (l['x'], l['mount'] - l['discMiddle'], l['z']))


def moved(geo, matrix):
    return Geo().put(geo, matrix)


def at(x, y, z):
    return Matrix.Translation((x, y, z))


def polar(r, degrees):
    return Vector((r * math.cos(math.radians(degrees)), r * math.sin(math.radians(degrees))))


def ring(r0, r1, a0, a1, steps=10):
    """An outline between two radii and two angles, for a slab."""
    outer = [polar(r1, a0 + (a1 - a0) * k / steps) for k in range(steps + 1)]
    return outer + [polar(r0, a1 + (a0 - a1) * k / steps) for k in range(steps + 1)]


def plate(outline, z0, z1, holes=(), mat='iron-cast', bevel=0.0):
    return slab(Geo(), mat, outline, z1 - z0, at(0, 0, z0), holes, bevel or 0.01)


def rod(x, y, r, z0, z1, n=20):
    return plate(circle(x, y, r, n), z0, z1)


def both(points):
    """The right half of an outline (from the top down), and its mirror image."""
    return [Vector(p) for p in points] + [Vector((-x, y)) for x, y in reversed(points) if x > 0.01]


# ---------------------------------------------------------------- Wheels

SPOKES = [(90 + 72 * k + side, 90 + 72 * k + lean) for k in range(5) for side, lean in ((-15.8, -7.5), (15.8, 15))]
VALVE = -90


def rim(geo, mat):
    """The barrel: read clockwise from the outer lip."""
    out, back = RIM_W / 2 - OFFSET, -RIM_W / 2 - OFFSET
    top = RIM_R + FLANGE
    outer = [(top - 3, out + 8), (top, out + 5), (top, out + 2), (RIM_R + 8, out), (RIM_R, out - 1), (RIM_R - 0.6, out - 20), (RIM_R - 17, out - 30), (RIM_R - 17, out - 62), (RIM_R - 4, out - 88), (RIM_R - 0.6, back + 22), (RIM_R, back + 1), (RIM_R + 8, back), (top, back - 2), (top, back - 5), (top - 3, back - 8)]
    inner = [(RIM_R + 4, back - 7), (RIM_R - 6, back + 6), (RIM_R - 10, back + 40), (RIM_R - 21.5, out - 66), (RIM_R - 21.5, out - 28), (RIM_R - 12, out - 14), (RIM_R - 7, out - 3), (RIM_R + 8, out + 5.5)]
    return revolve(geo, mat, outer + inner, I, 60, sharp=30)


def pockets(geo, mat='wheel-gray'):
    """The dark holes that the nuts sit in, and their flat seats."""
    for k in range(5):
        p = polar(BOLTS_R, -90 + 72 * k)
        revolve(geo, mat, [(8.2, 0.4), (15.8, 0.4), (17.4, 40), (16, 40), (15.6, 12), (8.2, 12)], at(p.x, p.y, 0), 14)
        # The nut's cone sits on bare metal.
        revolve(geo, 'aluminum-machined', [(8.2, 11.9), (13, 11.9), (13, 12.5), (8.2, 12.5)], at(p.x, p.y, 0), 20)
    revolve(geo, 'aluminum-machined', [(WHEEL_BORE / 2 + 1.5, 0), (WHEEL_BORE / 2 + 9, 0), (WHEEL_BORE / 2 + 9, 0.3), (WHEEL_BORE / 2 + 1.5, 0.3)], I, 48)
    return has(geo, 'machined')


def summer_wheel():
    """Ten deep blades in five V-shaped pairs. The hub's front is about level with the rim's lip, so the nuts sit in tunnels."""
    shapes = [revolve(Geo(), 'wheel-gray', [(WHEEL_BORE / 2 + 1, 0), (76, 0), (84, 10), (82, 36), (68, 44), (42, 46), (WHEEL_BORE / 2 + 5, 43), (WHEEL_BORE / 2 + 1, 40)], I, 48)]
    for a_rim, a_hub in SPOKES:
        # Slices across the blade: distance along it, half its width in front and behind, and its front and back.
        start, end = polar(62, a_hub), polar(188, a_rim)
        way = (end - start).normalized()
        side = Vector((-way.y, way.x))
        rows = []
        for t, front, rear, z1, z0 in ((0, 12, 16, 44, 3), (0.22, 10.5, 14, 43, 14.5), (0.5, 9, 11, 42, 15), (0.75, 9.5, 11.5, 41, 16), (0.92, 12, 14, 41, 18), (1.03, 15, 17, 41, 19)):
            p = start.lerp(end, t)
            rows.append([(*(p + side * w), z) for w, z in ((-front, z1), (front, z1), (rear, z0), (-rear, z0))])
        verts = [v for row in rows for v in row]
        faces = [(3, 2, 1, 0), tuple(len(verts) - 4 + k for k in range(4))]
        for i in range(len(rows) - 1):
            for k in range(4):
                j = (k + 1) % 4
                faces.append((i * 4 + k, i * 4 + j, i * 4 + 4 + j, i * 4 + 4 + k))
        shapes.append(Geo().add(verts, faces, 'wheel-gray'))
    cuts = [rod(*polar(BOLTS_R, -90 + 72 * k), 16.8, 6, 60) for k in range(5)]
    cuts += [rod(0, 0, WHEEL_BORE / 2 + 0.5, -10, 60, 32)]
    geo = cast(Geo(), 'wheel-gray', shapes, 5200, cuts, voxel=2.2, soften=4)
    return pockets(rim(geo, 'wheel-gray'))


# Off this car's own photo, by fit/winter.py: distance along the spoke, and what's there. `ccw` and `cw` are the sides as seen from outside.
SPOKE = size({
    'way': 2.3, 'ccw': [(40, 36), (62, 32), (80, 27.5), (105, 23), (150, 20), (216, 17.5)], 'cw': [(40, 38), (62, 34), (85, 31), (105, 30), (150, 28.5), (216, 27.8)],
    'high': [(40, 41), (62, 44.5), (85, 50), (110, 54.5), (145, 56), (185, 54), (216, 50.5)], 'step': ((105.6, 16.4), (143.6, -18))}, 'measured', 'the winter wheel\'s spokes: +- 2 mm across, +- 7 in height')


def star_spoke():
    """One wide spoke, along +x: a ridge along each edge, and a shallow field that starts at a slanted, curved step."""
    ease = lambda t: (lambda c: c * c * (3 - 2 * c))(min(1.0, max(0.0, t)))
    near = lambda table, s: float(np.interp(s, *zip(*table)))
    (s0, w0), (s1, w1) = SPOKE['step']
    rows = []
    for s in [40, 50, 60, 70, 80, 88, *np.arange(94, 160, 2.0), *np.arange(162, 214, 5.0), 213.5]:
        a, b, high = near(SPOKE['ccw'], s), near(SPOKE['cw'], s), near(SPOKE['high'], s)
        # Deeper and wider behind: walls that lean out, as a mold needs.
        back = high - float(np.interp(s, [40, 90, 150, 214], [32, 27, 22, 15]))
        row = []
        for w in np.linspace(-b, a, 34):
            w = float(w)
            across = (w0 - w) / (w0 - w1)
            edge = s0 + (s1 - s0) * across + 9 * math.sin(math.pi * min(1, max(0, across)))
            sunk = ease((s - edge) / 5) * ease((a - 3.2 - w) / 3) * ease((w + b - 5) / 3) * (1 - 0.75 * ease((s - 165) / 45))
            row.append((s, w, high - 3 * sunk - 1.8 * ease(1 - min(a - w, w + b) / 2.2)))
        lean = float(np.interp(s, [40, 90, 214], [2, 7, 5]))
        rows.append([*row, (s, a + lean, back + 4), (s, a + lean - 5, back), (s, -b - lean + 5, back), (s, -b - lean, back + 4)])
    return loft(Geo(), 'wheel-silver', rows)


def winter_wheel():
    """Five wide spokes, one at each nut, as in the photo of this car's own. Who made it isn't known."""
    # A dish around the cap that rises into the spokes.
    shapes = [revolve(Geo(), 'wheel-silver', [(WHEEL_BORE / 2 + 1, 0), (78, 0), (84, 8), (80, 30), (72, 40), (58, 42), (45, 41.5), (WHEEL_BORE / 2 + 1, 41)], I, 60)]
    shapes += [moved(star_spoke(), Matrix.Rotation(math.radians(-90 + 72 * k - SPOKE['way']), 4, 'Z')) for k in range(5)]
    cuts = [rod(*polar(BOLTS_R, -90 + 72 * k), 16.8, 6, 80, 32) for k in range(5)] + [rod(0, 0, WHEEL_BORE / 2 + 0.5, -10, 60, 40)]
    geo = cast(Geo(), 'wheel-silver', shapes, 26000, cuts, voxel=1.3, soften=3)
    rim(geo, 'wheel-silver')
    pockets(geo, 'wheel-silver')
    # The cap: a shallow dome. The maker's name is on it, as in three photos of this car from 2023: worn off on some caps by now.
    raised(geo, 'plastic-black', at(0, 4.6, 46.0), 'PRIME', 9.5, 0.9)
    raised(geo, 'plastic-black', at(0, -5.6, 46.0), 'WHEELS', 6.5, 0.9)
    return revolve(geo, 'wheel-silver', [(0.1, 32), (33, 32), (33, 42), (31.5, 43.5), (22, 45.6), (10, 46.8), (0.1, 47)], I, 48, sharp=30)


def wheel_cover():
    """Silver plastic over the gray wheel. Its blades cover the wheel's, the five long ones run on past the middle."""
    mat = 'wheel-silver'
    shapes = [revolve(Geo(), mat, [(150, 44), (150, 47), (152, 49.5), (188, 54), (205, 55), (211.5, 54), (213, 52.4), (200, 51.8), (188, 50), (160, 45.5)], I, 72)]
    shapes.append(revolve(Geo(), mat, [(0.1, 48), (62, 47), (84, 46), (84, 49.5), (62, 51), (30, 53), (0.1, 53)], I, 40))
    for k in range(5):
        for rim_at, r_hub, hub_at, wide_rim, wide_hub in ((75, 30, 112, 14, 22), (105, 64, 116, 14, 16)):
            start, end = polar(r_hub, hub_at + 72 * k), polar(208, rim_at + 72 * k)
            way = (end - start).normalized()
            side = Vector((-way.y, way.x))
            verts = []
            for t, w, z in ((0, wide_hub, 53), (0.5, (wide_hub + wide_rim) / 2, 54), (0.85, wide_rim, 54.5), (1.0, wide_rim, 53.4)):
                p = start.lerp(end, t)
                verts += [(*(p + side * u), z + dz) for u, dz in ((-w, 0), (-w * 0.86, 3), (w * 0.9, 3), (w, 0), (w, -5), (-w, -5))]
            faces = [tuple(range(5, -1, -1)), tuple(range(18, 24))]
            faces += [(i * 6 + a, i * 6 + (a + 1) % 6, i * 6 + 6 + (a + 1) % 6, i * 6 + 6 + a) for i in range(3) for a in range(6)]
            shapes.append(Geo().add(verts, faces, mat))
    cuts = [rod(*polar(BOLTS_R, -90 + 72 * k), 14, 20, 80) for k in range(5)]
    cuts.append(plate([polar(140, -97), polar(199, -96), polar(199, -84), polar(140, -83)], 30, 70))
    geo = carve(Geo(), mat, shapes, cuts, 30)
    # Hooks behind its rim snap into the wheel, each with a rib that keeps it stiff.
    for k in range(10):
        if k == 7:
            continue  # The valve is there.
        turn = Matrix.Rotation(math.radians(18 + 36 * k), 4, 'Z')
        geo.put(box(Geo(), mat, 186, 188.5, -7, 7, 32, 46.5, 0.6), turn)
        geo.put(box(Geo(), mat, 188, 190.6, -7, 7, 32, 35, 0.8), turn)
        geo.put(box(Geo(), mat, 176, 187, -0.8, 0.8, 38, 46.5, 0.3), turn)
    has(geo, 'molding', 'clips', 'ribs')
    # The emblem, only as its three rings.
    lathe(geo, mat, [(22, 52), (21, 58)], I, 28)
    for x, y, rx, ry in ((0, 0, 17, 11.5), (0, 0, 5.5, 11), (0, 5.5, 11.5, 5)):
        tube(geo, 'chrome', [(x + rx * math.cos(math.radians(d)), y + ry * math.sin(math.radians(d)), 58.4) for d in range(0, 361, 30)], 1.2, 9, 4)
    return geo


def tire(winter):
    """The carcass, and on it the tread: rows of blocks, each a list of (from the middle, radius, how far it's skewed around)."""
    geo, mat = Geo(), 'rubber-tire'
    w, base = TIRE_W / 2, TIRE_R - TREAD
    half = [(0, base), (58, base - 1.2), (77, base - 5), (87, base - 13), (95, base - 26), (102, base - 46), (w, base - 62), (w - 2, base - 82), (w - 9, base - 98), (RIM_W / 2 + 1, RIM_R + 14), (RIM_W / 2, RIM_R)]
    inside = [(RIM_W / 2 - 14, RIM_R + 0.3), (RIM_W / 2 - 1, RIM_R + 26), (w - 11, base - 66), (w - 22, base - 24), (55, base - 11), (0, base - 9)]
    profile = [(r, x - OFFSET) for x, r in half] + [(r, x - OFFSET) for x, r in inside] + [(r, -x - OFFSET) for x, r in reversed(inside[:-1])] + [(r, -x - OFFSET) for x, r in reversed(half[1:])]
    revolve(geo, mat, profile, I, 64, sharp=50)
    around = tread.Around(TIRE_R, OFFSET, 1)
    count, shapes = (tread.winter if winter else tread.turanza)(around)
    tread.blocks(geo, mat, around, count, shapes, TREAD + 1.2)
    # A line that guards the rim, and one where the sidewall starts.
    for r, high in ((RIM_R + 17, 1.6), (TIRE_R - 47, 0.6)):
        x = side(r)
        revolve(geo, mat, [(r - 2.2, x - 1), (r - 1.2, x + high), (r + 1.2, x + high), (r + 2.2, x - 1)], I, 96, sharp=40)
    return geo


def side(r):
    """How far out the sidewall is at a radius, from the wheel's face."""
    base = TIRE_R - TREAD
    rows = [(RIM_R, RIM_W / 2), (RIM_R + 14, RIM_W / 2 + 1), (base - 98, TIRE_W / 2 - 9), (base - 82, TIRE_W / 2 - 2), (base - 62, TIRE_W / 2), (base - 46, 102), (base - 26, 95), (base - 13, 87)]
    return float(np.interp(r, *zip(*rows))) - OFFSET


def on_side(r, degrees, lift=0.0):
    """A place on the sidewall: x to its right as one reads, y outward."""
    lean = math.degrees(math.atan2(side(r + 6) - side(r - 6), 12))
    return Matrix.Rotation(math.radians(degrees - 90), 4, 'Z') @ at(0, r, side(r) + lift) @ Matrix.Rotation(math.radians(lean), 4, 'X')


def sidewall(geo, words):
    """Raised letters around the tire, their tops outward: (text, height, radius, angle of its middle, how wide one letter is)."""
    for text, tall, r, middle, wide in words:
        for k, letter in enumerate(text):
            if letter == ' ':
                continue
            t = middle - math.degrees((k - (len(text) - 1) / 2) * wide / r)
            raised(geo, 'rubber-tire', on_side(r, t, 0.1), letter, tall, 1.6)
    return geo


def patch(geo, r0, r1, a0, a1, high=1.0, skew=0.0):
    """A small raised field on the sidewall, between two radii and two angles."""
    def ring(lift, inset):
        out = []
        for r, t in ((r0, a0), (r0, a1), (r1, a1 + skew), (r1, a0 + skew)):
            w = math.radians(t)
            out.append(Vector((r * math.cos(w), r * math.sin(w), side(r) + lift)))
        mid = sum(out, Vector()) / 4
        return [p + (mid - p).normalized() * inset for p in out]
    return geo.add(ring(-0.4, 0) + ring(high, 0.3), [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 'rubber-tire')


def flags(geo, middle, reach, r0, r1, rows, step):
    """The checkered fields beside a tire's name, on both sides of it: every second square is raised, and they thin out."""
    tall = (r1 - r0) / rows
    for s in (-1, 1):
        for i in range(8):
            for j in range(rows):
                if (i + j) % 2 or i > 7 - j:
                    continue
                a = middle + s * (reach + i * step)
                patch(geo, r0 + tall * j + 0.3, r0 + tall * (j + 1) - 0.3, *sorted((a, a + s * step * 0.92)))
    return geo


def summer_side():
    """What the Turanza has on its outer side: a band of slanted teeth below the tread, its names, and the checkered flags beside the upper one."""
    g = sidewall(Geo(), SUMMER_WORDS)
    for k in range(120):
        patch(g, TIRE_R - 45, TIRE_R - 34, 3 * k, 3 * k + 0.9, 0.7, 1.6)
        patch(g, TIRE_R - 45, TIRE_R - 41.5, 3 * k + 1.1, 3 * k + 2.8, 0.7, 0.4)
    return flags(g, 0, 21, 250, 270, 4, 1.15)


def winter_side():
    """The WinterContact's: names, checkered fields between them, and the sign for snow: a flake in a mountain with three peaks."""
    g = sidewall(Geo(), WINTER_WORDS)
    for middle in (0, 180):
        flags(g, middle, 24, 246, 276, 6, 1.1)
    here = on_side(238, 212, 0.1)
    tube(g, 'rubber-tire', [here @ Vector(p) for p in ((-7, -5, 0.3), (-7, 0, 0.3), (-4, 4, 0.3), (-2.5, 2, 0.3), (0, 6.5, 0.3), (2.5, 2, 0.3), (4, 4, 0.3), (7, 0, 0.3), (7, -5, 0.3), (-7, -5, 0.3))], 0.45, step=20, n=5)
    for k in range(3):
        c, s_ = 2.8 * math.cos(math.radians(60 * k + 30)), 2.8 * math.sin(math.radians(60 * k + 30))
        tube(g, 'rubber-tire', [here @ Vector((-c, -1 - s_, 0.3)), here @ Vector((c, -1 + s_, 0.3))], 0.35, step=20, n=5)
    return g


SIZE = '205/60 R 16 92H'
WINTER_WORDS = [('Continental', 22, 262, 90, 18), ('Continental', 22, 262, -90, 18), ('WinterContact', 14, 262, 0, 11), ('TS 870 P', 14, 262, 180, 13), (SIZE, 8, 240, 135, 6.6), (SIZE, 8, 240, -45, 6.6), ('M+S', 7, 238, 200, 7), ('DOT', 5, 234, 45, 4.6), ('2415', 5, 234, 36, 4.2)]
SUMMER_WORDS = [('BRIDGESTONE', 21, 262, 90, 23), ('BRIDGESTONE', 21, 262, -90, 23), ('TURANZA', 14, 264, 0, 16), ('T005', 9, 247, 0, 9), ('TURANZA', 14, 264, 180, 16), ('T005', 9, 247, 180, 9), (SIZE, 8, 238, 135, 6.6), (SIZE, 8, 238, -45, 6.6)]


def valve():
    """The metal stem of the pressure sensor, with its nut, and the sensor's box inside the rim."""
    geo = Geo()
    # Slanted: it comes through the rim's shoulder toward the front.
    place = Matrix.Rotation(math.radians(VALVE), 4, 'Z') @ at(RIM_R - 15, 0, 16) @ Matrix.Rotation(math.radians(-22), 4, 'Y')
    lathe(geo, 'aluminum-machined', [(4, -12), (4, 4), (6.5, 4), (6.5, 9), (4, 10), (4, 22)], place, 12)
    box_ = box(Geo(), 'plastic-black', -14, 0, -22, 22, -34, -14, 3)
    return geo.put(box_, place)


def valve_cap():
    place = Matrix.Rotation(math.radians(VALVE), 4, 'Z') @ at(RIM_R - 15, 0, 16) @ Matrix.Rotation(math.radians(-22), 4, 'Y')
    return lathe(Geo(), 'plastic-black', [(4.6, 14), (4.6, 25), (3.8, 26.5)], place, 12)


def wheel_nut():
    """Flat seat: a sleeve goes into the wheel's hole, and a loose washer presses on it. 37 mm long, 21 mm wrench."""
    geo = Geo()
    lathe(geo, 'chrome', [(6.2, -10), (7.6, -10), (7.6, 0), (15, 0), (15, 2.5), (12.2, 3.5)], I, 20)
    lathe(geo, 'chrome', [(12.1, 3), (12.1, 20), (10.4, 22.5)], I, 6)
    return lathe(geo, 'chrome', [(10.2, 21.5), (9.8, 26), (8, 27)], I, 16)


def hub_bolt():
    """The stud: pressed in from behind, 46 mm long."""
    geo = Geo()
    lathe(geo, 'steel-bare', [(6, 28), (6, 29)], I, 12)
    lathe(geo, 'steel-bare', [(7.2, -15), (7.2, -2), (6, -1), (6, 28), (4.9, 30)], I, 12)
    return lathe(geo, 'steel-bare', [(4, 0), (9.5, 0), (9.5, 2.5), (8, 3.5)], at(0, 0, -15) @ Matrix.Rotation(math.pi, 4, 'X'), 14)


# ---------------------------------------------------------------- Hubs and discs


def around_holes(r, holes=5, first=-90, hole=7.0, n=10):
    return [circle(*polar(r, first + 360 / holes * k), hole, n) for k in range(holes)]


F_HAT, R_HAT = F_DISC['hat'], R_DISC['hat']  # how thick the hats are, and so where the hubs' flanges are


def front_hub():
    geo = Geo()
    f, b = F_HUB['flange'], F_HUB['body']
    revolve(geo, 'iron-machined', [(F_HUB['spline'], KNUCKLE - 10), (F_HUB['spline'], -10), (24, -8), (25, 9), (29.5, 9), (WHEEL_BORE / 2 - 0.1, 7), (WHEEL_BORE / 2 - 0.1, 0.5), (F_DISC['bore'] - 0.1, 0.5), (F_DISC['bore'] - 0.1, -F_HAT), (f, -F_HAT), (f, -F_HAT - 9), (36, -F_HAT - 12), (34, KNUCKLE - 10)], I, 40)
    return geo


# By the fit of eight knuckles' photos (frame/knuckle.mjs): the bolts' angles, their circle, and where the knuckle's face is.
F_EARS, F_EARS_R, KNUCKLE = (59.7, 109.7, 227.7, 300.7), size(58.5, 'measured', 'the front hub bolts\' circle, +- 1'), size(-62, 'measured', 'the knuckle\'s face behind the wheel\'s seat, +- 5')


def front_hub_body():
    """The half that's bolted to the knuckle and stands still: its flange has four ears with threads."""
    geo = Geo()
    ears = [p for a in F_EARS for p in (polar(48, a - 24), polar(70, a - 12), polar(70, a + 12), polar(48, a + 24), *([polar(49, a + 59 - 20), polar(49, a + 59 + 20)] if a > 100 and a != F_EARS[2] else []))]
    slab(geo, 'iron-cast', fillet(ears, 9, 3), 12, at(0, 0, KNUCKLE + 1), [circle(0, 0, 38, 32), *(circle(*polar(F_EARS_R, a), 5.2, 10) for a in F_EARS)], 1.5)
    return revolve(geo, 'iron-machined', [(37, -23), (42, -23), (43, -34), (F_HUB['body'] - 0.3, KNUCKLE + 1), (F_HUB['body'] - 0.3, KNUCKLE - 11), (37, KNUCKLE - 11)], I, 40)


def rear_hub():
    geo = Geo()
    f = R_HUB['flange']
    # Five bites and five holes: through them one reaches the bolts behind.
    edge = []
    for k in range(5):
        c = -90 + 72 * k
        edge += [polar(f, c + d) for d in (-24, -12, 0, 12, 24)] + [polar(f - 9, c + 31), polar(f - 9, c + 41)]
    slab(geo, 'iron-cast', edge, 9, at(0, 0, -R_HAT - 9), [circle(0, 0, 30, 24), *around_holes(55, 5, -54, 9.5, 14)], 0.8)
    return revolve(geo, 'iron-machined', [(25, -20), (25, 9), (29.5, 9), (WHEEL_BORE / 2 - 0.1, 7), (WHEEL_BORE / 2 - 0.1, 0.5), (R_DISC['bore'] - 0.1, 0.5), (R_DISC['bore'] - 0.1, -R_HAT - 0.2), (35, -R_HAT - 0.2), (35, -20)], I, 40)


def rear_hub_body():
    geo = Geo()
    back = -R_HAT - R_HUB['depth']
    lathe(geo, 'iron-machined', [(R_HUB['body'], -46), (R_HUB['body'] - 1, -21), (30, -20.5)], I, 32)
    ears = [p for k in range(4) for p in (polar(40, 45 + 90 * k - 30), polar(67, 45 + 90 * k - 11), polar(67, 45 + 90 * k + 11), polar(40, 45 + 90 * k + 30))]
    slab(geo, 'iron-machined', fillet(ears, 9, 3), 11, at(0, 0, -55.6), around_holes(54, 4, 45, 6.4), 1.2)
    revolve(geo, 'plastic-black', [(0.1, back + 6), (30, back + 6), (34, back + 9), (35, -56), (0.1, -56)], I, 28)
    return box(geo, 'plastic-black', -8, 8, 4, 18, back - 14, back + 8, 2)


def hat_holes(disc, z, bevel, jack, extra=()):
    """The holes of a disc's hat, from the top down: the bore, five for the studs, and two M8 threads for pushing it off the hub."""
    bore, hole, wide = disc['bore'], disc['hole'], 6.8 / 2
    wall = lambda r, by: [(r, 0), (r, z + by), (r + by, z)]
    out = [(0, 0, wall(bore, bevel))]
    out += [(*polar(BOLTS_R, -90 + 72 * k), wall(hole, 0.8)) for k in range(5)]
    return out + [(*polar(45.1, a), [(wide, 0), (wide, z)]) for a in (jack, jack + 180)] + list(extra)


def front_disc():
    """
    By Brembo's drawing of 09.A417.10, their part for Toyota's 43512-42050. It prints the big sizes. The rest was measured in it, which is
    good to 0.4 mm: that's how far the printed sizes are off when measured the same way. the fins' ends are drawn without their small fillets.
    """
    geo, d = Geo(), F_DISC
    back, r = -d['height'], d['r']
    front = back + d['thick']
    web = (d['thick'] - d['gap']) / 2
    cast_, face = 'iron-cast', 'iron-machined'
    drilled(geo, cast_, [(77.05, 0), (71.9, -F_HAT)], hat_holes(d, -F_HAT, 3, 108), 72)
    # From the hat's rim down its side, through the groove behind the front face, around the outer plate, and back inside the hat.
    side = [(77.05, 0), (77.65, -0.6), (77.8, -16), (78.1, -16.5), (78.2, -26.8), (79.3, -28.3), (81.3, -28.6), (83.2, -27.6), (95.25, front), (r - 0.4, front), (r, front - 0.4), (r, front - web)]
    inside = [(98.7, front - web), (92.9, -30.8), (89, -32.5), (83.4, -35.5), (72.6, -35.5), (72.6, -10.1), (72.4, -9.8), (72.4, -6.8), (71.9, -F_HAT)]
    revolve(geo, [cast_] * 8 + [face, face] + [cast_] * 10 + [None], side + inside, I, 72)
    revolve(geo, [cast_] * 3 + [face, face], [(95.25, back), (95.25, back + web), (r, back + web), (r, back + 0.4), (r - 0.4, back)], I, 72)
    for k in range(d['fins']):
        turn = Matrix.Rotation(math.radians(90 + 360 / d['fins'] * (k + 0.5)), 4, 'Z')
        # Both ends are round, and the outer one flares into the plates.
        half = [(97.8, 0), (98.1, 1.2), (99.3, 2.2), (142.5, 3.2), (145, 2.6), (146.1, 1.3), (146.3, 0)]
        outline = [(x, -y) for x, y in half] + half[-2:0:-1]
        low, high, n = back + web, front - web, len(half) * 2 - 2
        rows = [(low, 1.6), (low + 0.6, 0.6), (low + 2, 0), (high - 2, 0), (high - 0.6, 0.6), (high, 1.6)]
        verts = [(x + flare * max(0, (x - 142.5) / 3.8), y, z) for z, flare in rows for x, y in outline]
        # Its inner end reaches into the plate in front, which slopes away from it.
        verts = [(x, y, z - 0.3 if z == high and x < 98.7 else z) for x, y, z in verts]
        geo.put(Geo().add(verts, [(q * n + i, q * n + (i + 1) % n, (q + 1) * n + (i + 1) % n, (q + 1) * n + i) for q in range(5) for i in range(n)], cast_), turn)
    return geo


def rear_disc():
    """By Brembo's drawing of 08.C931.11, the very disc on this car, measured the same way. Only the depth of the step in the adjuster's hole is less sure: 2.8 +- 0.6 mm."""
    geo, d = Geo(), R_DISC
    back, r, drum = -d['height'], d['r'], d['drum']
    front = back + d['thick']
    coat, face = 'disc-coated', 'iron-machined'
    drilled(geo, coat, [(93.5, 0), (86.6, -R_HAT)], hat_holes(d, -R_HAT, 3.7, 144, [(*polar(77.9, -126), [(9, 0), (9, -2.8), (5.25, -2.8), (5.25, -R_HAT)])]), 72)
    # Down the hat's side, over the ring before the braking face, around the edge, the groove behind, and up the drum.
    side = [(93.5, 0), (95, -1.5), (95, -35.6), (95.65, -36.4), (95.65, front + 0.35), (102, front + 0.35), (102, front), (r - 0.4, front), (r, front - 0.4), (r, back + 0.4), (r - 0.4, back)]
    inside = [(102, back), (102, back + 5.2), (101.4, back + 5.65), (96, back + 5.65), (95, back + 4.6), (95, back), (drum + 0.5, back), (drum, back + 0.5), (drum, back + d['drum_wide']), (89.63, -20.7), (89.63, -9.4), (89.1, -8.9), (87.1, -8.9), (87.1, -5.8), (86.6, -R_HAT)]
    revolve(geo, [coat] * 6 + [face] + [coat] * 3 + [face] + [coat] * 7 + [face] + [coat] * 6 + [None], side + inside, I, 72)
    return geo


def adjuster_plug():
    """Rubber, in the step of the rear disc's hole. Only the hole is published."""
    x, y = polar(77.9, -126)
    return has(lathe(Geo(), 'rubber', [(5, -5), (5, -2.7), (8.6, -2.7), (8.6, -0.8), (7.6, -0.2)], at(x, y, 0), 24), 'clips')


# ---------------------------------------------------------------- Pads

F_TOP, R_TOP = 147.5, 144.5
# Half of each, as (mm from the middle, mm below the top edge), measured off the makers' pictures.
F_BACK = [(0, 1.6), (5.7, 1.6), (7.1, 0), (25.7, 1.9), (27.3, 3.5), (47.2, 8.1), (64.6, 14.6), (65.3, 24.1), (65.3, 27.1), (72.2, 27.1), (73.35, 28.4), (71.6, 29.9), (71.1, 38.7), (72.7, 39.6), (72.2, 41.2), (65.6, 41.6), (64.8, 43.8), (65.3, 48.1), (64, 49.7), (46.8, 49.7), (37.7, 57), (32.3, 57), (31.2, 55.5), (5.7, 55.5), (4.6, 53.4), (0, 53.4)]
F_LINING = [(0, 3), (27.3, 5.5), (48.7, 10.6), (59, 15.3), (63.2, 21.9), (63.2, 28.4), (38.3, 54.2), (24.6, 54.2), (0, 51.2)]
R_BACK = [(0, 1.4), (4.3, 1.4), (5.4, 0), (7, 0.3), (7.6, 1.7), (24.5, 3.5), (39.1, 6.6), (40, 9.4), (48.9, 9.6), (49.1, 12.5), (57.6, 12.8), (57.6, 14.8), (56.4, 15), (56.4, 24.2), (57.6, 24.5), (57.6, 26.5), (49.1, 26.7), (49.3, 34.3), (41.3, 34.6), (41.3, 41.1), (39.6, 44.6), (36.2, 45.7), (32.2, 44.1), (31.3, 42.1), (20, 41.9), (0, 40.2)]
R_LINING = [(0, 3.7), (27.9, 6.5), (36.2, 7.9), (41.6, 13.8), (42.6, 18.7), (42, 26.5), (34.2, 37.3), (27.9, 39.9), (20, 39.9), (0, 38.2)]


def pad(back, lining, top, whole, plate_thick, disc_half, slit=0.0):
    """The plate, and the lining by itself, since it gets thinner. Drawn for the outer side, touching the disc's outer face with 0.2 mm to spare."""
    outline = both([(x, top - y) for x, y in back])
    face = both([(x, top - y) for x, y in lining])
    z = disc_half + 0.2
    geo = slab(Geo(), 'paint-black', outline, plate_thick, at(0, 0, z + whole - plate_thick), (), 0.6)
    soft = Geo()
    if slit:
        for side in (-1, 1):
            part = [p for p in [Vector((x * side, top - y)) for x, y in lining[1:]]]
            slab(soft, 'brake-pad', [Vector((slit * side, top - lining[0][1])), *part, Vector((slit * side, top - lining[-1][1]))], whole - plate_thick, at(0, 0, z), (), 1.2)
    else:
        slab(soft, 'brake-pad', face, whole - plate_thick, at(0, 0, z), (), 1.2)
    # Codes stamped into its back, and its ground face.
    raised(geo, 'paint-black', at(0, top - 32, z + whole - 0.1), 'FF 9108', 5, 0.4)
    return has(geo, 'casting', 'machined'), has(soft, 'machined', 'casting')


def shim(back, top, z, hooks):
    """A thin plate on the pad's back, held by small bent hooks."""
    geo = slab(Geo(), 'steel-bare', both([(x * 0.9, top - 2.5 - y * 0.9) for x, y in back if x < hooks[0] + 14]), 0.6, at(0, 0, z), (), 0.1)
    for x in (-hooks[0], hooks[0]):
        for y in hooks[1:]:
            box(geo, 'steel-bare', x - 3, x + 3, y - 0.4, y + 0.4, z - 5, z + 0.5, 0)
    return geo


def pad_clip(wide):
    """A springy strip bent into the bracket's slot, which the pad's ear slides in. The slot is at x = 0, open toward -x."""
    path = [(-9, 13), (-6.6, 11), (-6.6, 8), (2.3, 8), (2.3, -8), (-6.6, -8), (-6.6, -11), (-9, -13)]
    verts = [(x, y, z) for x, y in path for z in (0, wide)]
    faces = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(path) - 1)]
    return has(Geo().add(verts, faces, 'steel-zinc-plated', sharp=20), 'clips')


# ---------------------------------------------------------------- Front caliper


def arc(r, half, steps=8):
    """Along a circle around the axle, from t = half to -half."""
    return [Vector((half - 2 * half * k / steps, math.sqrt(r * r - (half - 2 * half * k / steps) ** 2))) for k in range(steps + 1)]


def bow(r0, r1, half, steps=8):
    return arc(r1, half, steps) + arc(r0, half, steps)[::-1]


def claw(half, bottom, r1):
    """Round on top, like the bridge, and straight below, where it clears the bracket's beam."""
    return arc(r1, half) + [Vector((-half, bottom)), Vector((half, bottom))]


def arm(pin, r, z0, z1, wide=9):
    """From the cylinder's side to a pin's eye."""
    side = 1 if pin[0] > 0 else -1
    return [plate([Vector((0, pin[1] - 24)), Vector((0, pin[1] + 6)), Vector((pin[0], pin[1] + wide)), Vector((pin[0], pin[1] - wide))][::side], z0, z1), rod(*pin, r, z0, z1)]


def bridge(rows, steps=12):
    """What reaches over the disc: a slice of a ring at each (z, half its width, inner and outer radius)."""
    return loft(Geo(), 'iron-cast', [[Vector((p.x, p.y, z)) for p in bow(r0, r1, half, steps)] for z, half, r0, r1 in rows])


def cast_letters(geo, mat, r, t, z, text, tall):
    """Raised letters on the bridge, read with the wheel's side down."""
    y = math.sqrt(r * r - t * t)
    out = Vector((t, y, 0)) / r
    return raised(geo, mat, frame(Vector((t, y, z)), out.cross(Vector((0, 0, 1))) * -1 if out.cross(Vector((0, 0, 1))).x < 0 else out.cross(Vector((0, 0, 1))), Vector((0, 0, -1))), text, tall, 1.6)


def piston_seal(geo, mid, r, z):
    """The square ring in the bore that keeps the fluid in, and pulls the piston back."""
    return revolve(geo, 'rubber', [(r - 0.15, z), (r + 2.6, z), (r + 2.6, z + 4), (r - 0.15, z + 4)], at(0, mid, 0), 48)


def front_caliper():
    mat, mid = 'steel-galvanized', LAYOUT['front']['pistonR']
    b, h, e = F['bridge'], F['half'], F['edge']
    shapes = [
        rod(0, mid, 42, -98, -51, 32), rod(0, mid, 37, F['back'], -90, 32),
        # The bridge gets wider toward the wheel, and its last centimeter slopes down.
        bridge([(-62, 40, b - 18, b - 6), (-34, 50, b - 13, b - 1), (-8, 57, b - 12, b), (24, h, b - 12, b), (34, h, b - 13, b - 1), (e, h - 5, b - 22, b - 11)]),
        plate(bow(b - 24, b - 7, 38), -92, -44),
        # Two ridges run from the cylinder past the window, and end in points.
        *(loft(Geo(), mat, [[Vector((s * x, y, z)) for x, y in ((t0, low), (t1, low), (t1 - 3, top), (t0 + 3, top))][::s] for z, t0, t1, low, top in ((-94, 17, 24, b - 26, b - 12), (-70, 15, 30, b - 20, b - 1), (-40, 15, 34, b - 14, b + 2.2), (-6, 17, 40, b - 14, b + 1), (14, 24, 40, b - 14, b - 3))]) for s in (-1, 1)),
        # Two fingers, with room for the piston's tool between them.
        plate(claw(56, 116, b - 2), 33.6, e),
        rod(-6, mid - 6, 13, F['back'] - 6, -100), plate(rect(F['bleed'][0] - 20, F['bleed'][0] + 8, mid + 4, b - 6), -114, -92), rod(F['bleed'][0] - 4, mid + 22, 14, -112, -88)
    ]
    for side in (-1, 1):
        shapes += arm((side * F['pin'][0], F['pin'][1]), 11.5, F['head'] + 6, F['head'] + 20)
    s0, s1 = F['slot']
    cuts = [
        *(rod(side * F['pin'][0], F['pin'][1], 4.8, -120, -60, 16) for side in (-1, 1)),
        rod(0, mid, 24.5, 20, 80, 24), plate(rect(-24.5, 24.5, 60, mid), 20, 80),
        plate(rect(-15, 5, b - 30, b + 20, 5), s0, s1), rod(0, mid, F_PISTON[0] + 7, -60, -30, 32), rod(0, mid, F_PISTON[0] + 0.4, -96, -30, 32),
        # The fluid's way in, from the hose's bolt.
        rod(-6, mid - 6, 4.6, -125, -90)
    ]
    geo = cast(Geo(), mat, shapes, 15000, cuts, voxel=1.2, soften=4)
    for t, z, text, tall in ((-36, 14, '58', 9), (34, 10, '63-28', 8), (40, -4, 'L', 7)):
        cast_letters(geo, mat, b - 0.3, t, z, text, tall)
    for side in (-1, 1):
        for z, d in ((F['head'] + 5.6, 0), (F['head'] + 20.4, 0)):
            revolve(geo, 'iron-machined', [(4.9, z - 0.4), (10.4, z - 0.4), (10.4, z + 0.4), (4.9, z + 0.4)], at(side * F['pin'][0], F['pin'][1], 0), 24)
    has(geo, 'machined')
    return piston_seal(geo, mid, F_PISTON[0], -68)


def piston(r, length, front):
    """A cup, open toward the pad."""
    return has(revolve(Geo(), 'steel-bare', [(0.1, front - length), (r - 2, front - length), (r, front - length + 2), (r, front - 6), (r - 2, front - 5), (r - 2, front - 2.5), (r, front - 2), (r, front), (r - 5.5, front), (r - 5.5, front - length + 7), (0.1, front - length + 7)], I, 36), 'machined')


def piston_boot(r, z0, z1):
    """The folded rubber ring between cylinder and piston."""
    n = 4
    outer = [(r + (5.8 if k % 2 == 0 else 3.4), z0 + (z1 - z0) * k / n) for k in range(n + 1)]
    return has(revolve(Geo(), 'rubber', [*outer, (r + 0.2, z1), (r + 0.2, z0)], I, 32), 'ribs')


def slide_pin(length, thread_end):
    """z = 0 is its collar's face against the caliper's eye. It goes outward into the bracket."""
    geo = lathe(Geo(), 'steel-zinc-plated', [(6, 0), (8.6, 0), (8.6, 8)], I, 6)
    lathe(geo, 'steel-zinc-plated', [(6, 8), (10, 8), (10, 10), (6, 11), (6, 14), (4.7, 15), (4.7, length - 1), (3.7, length)], I, 14)
    return geo


def slide_boot(length):
    rings = []
    for k in range(4):
        z = length * k / 4
        rings += [(7, z), (9.8, z + length / 8)]
    return revolve(Geo(), 'rubber', [*rings, (7, length), (5, length), (5, 0)], I, 18)


def front_bracket():
    mat = 'steel-galvanized'
    (ht, hr), (pt, pr), (z0, z1) = F['hole'], F['pin'], F['plate']
    wide = 109
    spine = both([(0, 68), (26, 65), (44, 60), (58, 49), (88, 47), (99, 58), (wide, 90), (wide, 112), (68, 118), (68, 97), (60, 86), (42, 83), (28, 80), (0, 78)])  # around the knuckle's ring
    shapes = [plate(spine, z0, z1)]
    for s in (-1, 1):
        flip = lambda points: [Vector((s * x, y)) for x, y in points]
        # The leg beside the inner pad, the bridge over the disc's edge, the leg beside the outer pad.
        leg = flip([(68, 97), (wide, 97), (wide, 116), (100, 141), (72, 147), (68, 135)])
        over = flip([(70, 138), (107, 112), (107, 124), (98, 144), (76, 157), (70, 155)])
        shapes += [plate(leg, z0, -16.5), plate(over, -26, 26), plate(leg, 16.5, 46), rod(s * pt, pr, 12.5, -55, 20)]
    shapes.append(plate(both([(0, 101), (30, 99), (62, 92), (74, 88), (90, 92), (98, 100), (98, 118), (68, 118), (66, 107), (30, 111), (0, 113)]), 34.5, 47))
    cuts = [rod(s * pt, pr, 6.6, -80, 10, 16) for s in (-1, 1)] + [rod(s * ht, hr, 6.6, -80, 0, 16) for s in (-1, 1)]
    cuts += [plate(rect(*sorted((s * 60, s * 77.5)), F_TOP - 43.2, F_TOP - 25.4), a, b) for s in (-1, 1) for a, b in ((-60, -14), (14, 33.8))]
    geo = cast(Geo(), mat, shapes, 13000, cuts, voxel=1.2, soften=4)
    for s in (-1, 1):
        revolve(geo, 'iron-machined', [(6.7, z0 - 0.6), (13, z0 - 0.6), (13, z0 + 3), (6.7, z0 + 3)], at(s * ht, hr, 0), 20)
    return geo


def dust_shield(r1, lip, gap, z, mat, inner, bolts):
    """
    A pressed sheet behind the disc, open where the caliper sits. `gap` is that opening's (from, to), in degrees. By two photos of knuckles: its
    ends are cut straight, a step runs around the hub, the rim is rolled toward the disc, beads stiffen it, and two windows let air in.
    """
    a0, a1 = gap[1] - 360, gap[0]
    turn = lambda r, a: (r * math.cos(math.radians(a)), -r * math.sin(math.radians(a)))
    n = 90
    outer = [turn(r1 - 7 * max(0, 1 - (a - a0) / 9) - 9 * max(0, 1 - (a1 - a) / 14), a) for a in (a0 + (a1 - a0) * k / n for k in range(n + 1))]
    # Its ends are narrow bands at the top, and a broad one below; between them it closes around the hub.
    ends = [turn(r, a) for r, a in ((118, a1 + 1), (104, a1 - 12), (92, a1 - 20))], [turn(r, a) for r, a in ((96, a0 + 16), (108, a0 + 3), (130, a0 - 1))]
    hub = [turn(inner + 4, a) for a in range(int(a1) + 4, int(a0) + 360, 8)]
    edge = field.even(np.array([*outer, *ends[0], *hub, *ends[1]]), 5)
    r = lambda q: np.hypot(q[:, 0], q[:, 1])
    h = field.Relief(lambda q: z + 4 * field.ramp(r(q), r1 - 40, r1 - 26) + (lip - 5) * field.ramp(r(q), r1 - 6, r1 - 0.5))
    middle = (a0 + a1) / 2
    for a in (middle - 62, middle - 20, middle + 22, middle + 64):
        h.band([turn(r1 - 24, a), turn(r1 - 14, a)], 5, 7.5, 4)
    h.band([turn(inner + 14, a) for a in range(int(a0) + 24, int(a1) - 22, 8)], 2, 2.2, 4)
    window = lambda a, wide: field.even(np.array([turn(rr, aa) for rr, aa in [(inner + 21, a - wide + 2 * wide * k / 5) for k in range(6)] + [(inner + 34, a + wide - 2 * wide * k / 5) for k in range(6)]]), 4)
    holes = [field.disc(0, 0, F_HUB['body'] + 0.3, 48), *(np.array([[p.x, -p.y] for p in one]) for one in bolts), window(a0 + 42, 8), window(a0 + 66, 8)]
    lying = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    geo = Geo().put(field.plate(Geo(), mat, edge, h, 1.0, holes, 4, (1.5, 3.0, 4.5, 6.0)), lying)
    return has(geo, 'pressing', 'beads', 'flange', 'holes')


# ---------------------------------------------------------------- Rear caliper


def rear_caliper():
    mat, mid = 'iron-cast', LAYOUT['rear']['pistonR']
    b, h, e = R['bridge'], R['half'], R['edge']
    w0, w1, wt = R['window']
    pt, pr = R['port']
    shapes = [
        rod(0, mid, 31, -90, -40, 32), rod(0, mid, 26, R['back'], -80, 28), rod(0, mid, 35, -50, -40, 32),
        bridge([(-58, 38, b - 20, b - 6), (-46, 45, b - 14, b - 2), (-8, 47, b - 13, b - 2), (0, h - 6, b - 13, b - 2), (30, h - 5, b - 13, b - 1), (e, h - 9, b - 20, b - 9)]), plate(bow(b - 26, b - 7, 32), -84, -44), rod(0, mid, 23, R['back'] - 5, -90, 28),
        plate(claw(46, 117, b - 3), 21.3, e), bridge([(21.3, h, 146, b), (e - 8, h, 146, b - 0.5), (e, h - 5, 146, b - 8)]),
        # The hose's boss points along the car, the bleeder's inward and away.
        plate([Vector(p) for p in ((8, pr - 14), (pt, pr - 11), (pt, pr + 11), (8, pr + 22))], -98, -74), rod(12, pr + 16, 9, -103, -84)
    ]
    for side in (-1, 1):
        shapes += arm((side * R['pin'][0], R['pin'][1]), 11.5, R['head'] + 6, R['head'] + 20)
    cuts = [rod(side * R['pin'][0], R['pin'][1], 4.8, -120, -60, 16) for side in (-1, 1)]
    cuts += [rod(0, mid - 6, 25, 10, 34, 24), plate(rect(-25, 25, 60, mid - 6), 10, 80), rod(0, mid - 6, 25, 30, 80, 24), plate(rect(-wt, wt, b - 40, b + 20, 3), w0, w1), rod(0, mid, R_PISTON[0] + 7, -48, -10, 28), rod(0, mid, R_PISTON[0] + 0.4, -80, -10, 28)]
    # The fluid's way in, from the hose's bolt: along the car, and then into the cylinder.
    cuts += [moved(rod(0, 0, 4.6, 0, pt + 6), frame((-1, pr, -86), (0, 1, 0), (0, 0, 1))), rod(2, pr, 4.6, -88, -76)]
    geo = cast(Geo(), mat, shapes, 15000, cuts, voxel=1.2, soften=4)
    for t, z, text, tall in ((-27, 14, '12', 8), (24, 14, '20-19', 8)):
        cast_letters(geo, mat, b - 2.2, t, z, text, tall)
    # The turned face that the hose's washer presses on.
    revolve(geo, 'iron-machined', [(4.4, -8), (9.6, -8), (9.6, 0.2), (4.4, 0.2)], frame((pt, pr, -86), (0, 1, 0), (0, 0, 1)), 24)
    return piston_seal(geo, mid, R_PISTON[0], -58)


def rear_bracket():
    (ht, hr), (pt, pr), (z0, z1) = R['hole'], R['pin'], R['plate']
    wide = 105
    spine = both([(0, 78), (24, 75), (42, 69), (68, 69), (wide, 104), (wide, 128), (53, 132), (53, 106), (44, 98), (24, 95), (0, 92)])
    shapes = [plate(spine, z0, z1)]
    for s in (-1, 1):
        flip = lambda points: [Vector((s * x, y)) for x, y in points]
        leg = flip([(53, 104), (wide, 104), (wide, 130), (94, 147), (63, 153), (62, 140), (53, 132)])
        over = flip([(63, 138), (101, 111), (103, 128), (94, 147), (76, 159), (63, 160)])
        outer = [Vector((s * max(62, abs(p.x)), p.y)) for p in leg]
        shapes += [plate(leg, z0, -9), plate(over, -20, 18), plate(leg, 9, 21.6), plate(outer, 20, 31), rod(s * pt, pr, 12, -46, 16)]
    # It bows around the hat, over the outer pad's back.
    shapes.append(plate(both([(0, 101), (30, 97), (50, 89), (70, 96), (wide - 8, 112), (wide - 5, 124), (63, 126), (62, 110), (30, 111), (0, 113.5)]), 22, 32))
    cuts = [rod(s * pt, pr, 6.2, -70, 8, 16) for s in (-1, 1)] + [rod(s * ht, hr, 5.6, -70, 0, 16) for s in (-1, 1)]
    cuts += [plate(rect(*sorted((s * 48, s * 61.5)), R_TOP - 28.9, R_TOP - 10.4), a, b) for s in (-1, 1) for a, b in ((-60, -7), (7, 21.6))]
    geo = cast(Geo(), 'iron-cast', shapes, 13000, cuts, voxel=1.2, soften=4)
    for s in (-1, 1):
        revolve(geo, 'iron-machined', [(5.7, z0 - 0.6), (11.5, z0 - 0.6), (11.5, z0 + 3), (5.7, z0 + 3)], at(s * ht, hr, 0), 20)
    return geo


def bleeder():
    """M7, 32 mm long, 10 mm wrench. It points along +z, and z = 0 is where its hexagon starts."""
    geo = lathe(Geo(), 'steel-zinc-plated', [(1.5, -15), (3.5, -11), (3.5, 0)], I, 10)
    lathe(geo, 'steel-zinc-plated', [(3.5, 0), (5.77, 0), (5.77, 5), (5, 5.7)], I, 6)
    return lathe(geo, 'steel-zinc-plated', [(3.2, 5.5), (3.2, 9), (4, 11), (4, 13.5), (2.8, 17)], I, 12)


def bleeder_cap():
    return lathe(Geo(), 'rubber', [(4.8, 7), (6, 7.5), (6, 10), (5, 11.5), (4.8, 17), (3.4, 19)], I, 14)


def hose_end():
    """The hose's ring, held by a hollow bolt, and the sleeve that grips the rubber. z points out of the caliper, and the hose leaves along +x."""
    steel = 'steel-zinc-plated'
    drum = lambda rings, m=I: revolve(Geo(), steel, [(0, rings[0][1]), *rings, (0, rings[-1][1])], m, 20)
    along = frame((0, 0, 6.5), (0, 1, 0), (0, 0, 1))
    solids = [drum([(9.5, 1.5), (9.5, 11.5)]), drum([(4.5, 2), (4.5, 28)], along), drum([(6.4, 27.5), (6.4, 44), (5.8, 45)], along)]
    # A groove around the bolt, and a bore from there to the hose.
    geo = carve(Geo(), steel, solids, [drum([(5.2, 0), (5.2, 13)]), drum([(7.2, 4.5), (7.2, 8.5)]), drum([(1.7, 5), (1.7, 32)], along), drum([(5.05, 30), (5.05, 46)], along)])
    for z in (0, 11.5):
        revolve(geo, 'copper', [(4.7, z), (8.5, z), (8.5, z + 1.5), (4.7, z + 1.5)], I, 20)
    return geo


def hose(corner, ring_):
    """The rubber from the caliper to its next hold: in front the ear on the strut, at the rear the tube on the axle's arm. In the build's own frame."""
    points = [ring_ @ Vector((38, 0, 6.5)), ring_ @ Vector((56, 0, 6.5))] + [Vector((-z, -x, y)) for x, y, z in LAYOUT[corner]['hose']]
    geo = hollow(Geo(), points, 10.4, 3.6, 'rubber', 8, 14)
    end, before = points[-1], points[-2]
    side_ = (end - before).normalized()
    # A stripe along it shows whether it's twisted.
    has(geo, 'pipe')
    revolve(geo, 'steel-zinc-plated', [(5, -24), (5.5, -24), (6.4, -23), (6.4, 0), (4.5, 1), (4.5, 8), (1.6, 8), (1.6, -1.5), (5, -1.5)], frame(end, side_.orthogonal(), side_.cross(side_.orthogonal())), 14)
    # Its middle in the car's axes, from the cylinder to there, for the test in blender/leak-systems.mjs.
    whole = [ring_ @ Vector(p) for p in ((0, 0, -13), (0, 0, 6.5))] + spline(points, 8) + [end + side_ * 7]
    WAYS[f'{corner}-brake-hose-rubber'] = [[round(-p.y, 1), round(p.z, 1), round(-p.x, 1)] for p in whole]
    return geo, points


WAYS = {}


def hose_bolt():
    """Hollow from its tip to the hose's ring, with a hole across."""
    bore = lambda r, long: revolve(Geo(), 'steel-zinc-plated', [(0, 0), (r, 0), (r, long), (0, long)], I, 16)
    shank = revolve(Geo(), 'steel-zinc-plated', [(0, -15), (3.5, -15), (5, -13.5), (5, 12.8), (0, 12.8)], I, 20)
    geo = fastener(Geo(), at(0, 0, 13), 14, 7, 10, 1.6, 18)
    return carve(geo, 'steel-zinc-plated', [shank], [moved(bore(2, 25), at(0, 0, -16.5)), moved(bore(1.7, 12), frame((-6, 0, 6.5), (0, 1, 0), (0, 0, 1)))], 40)


# ---------------------------------------------------------------- Parking brake: in the wheel's frame

SHOE_LOW = polar(74, -76)  # where a shoe rests on the adjuster: it swings around that
LEVER_PIN = Vector((24, 70))
SHOE_Z = -R_DISC['height'] + R_DISC['drum_wide'] / 2  # in the middle of the drum's turned part


def shoe():
    """The rear one: a web, a curved table on its edge, and the lining on that."""
    geo, r = Geo(), R_DISC['drum'] - 0.55
    revolve(geo, 'brake-pad', [(r - 3.5, SHOE_Z - SHOE_W / 2 + 1), (r, SHOE_Z - SHOE_W / 2 + 1), (r, SHOE_Z + SHOE_W / 2 - 1), (r - 3.5, SHOE_Z + SHOE_W / 2 - 1)], I, 20, -54, 58)
    revolve(geo, 'iron-cast', [(r - 5.5, SHOE_Z - SHOE_W / 2), (r - 3.5, SHOE_Z - SHOE_W / 2), (r - 3.5, SHOE_Z + SHOE_W / 2), (r - 5.5, SHOE_Z + SHOE_W / 2)], I, 24, -66, 68)
    web = [polar(r - 5, -76 + 152 * k / 24) for k in range(25)] + [polar(68, 78), polar(66, 62), polar(66, 40), polar(66, 0), polar(66, -40), polar(66, -62), polar(68, -78)]
    return has(slab(geo, 'iron-cast', web, 3.2, at(0, 0, SHOE_Z - 1.6), [circle(*polar(74, 0), 4, 12)], 0.4), 'pressing', 'flange', 'holes', 'weld')


def brake_lever():
    """It hangs beside the rear shoe's web. The cable pulls its lower end forward, and its pin pushes the shoes apart."""
    way = [(LEVER_PIN.x - 4, 80), (LEVER_PIN.x + 11, 76), (54, 61), (65, 42), (68, 4), (74, -36), (59, -60), (42, -65), (33, -61), (34, -53), (50, -53), (61, -45), (63, -30), (56, 6), (55, 30), (50, 49), (36, 59), (LEVER_PIN.x - 6, 58), (LEVER_PIN.x - 12, 68)]
    # Its lower end reaches around the hub's bolts, so that the cable's wire passes below the hub.
    geo = slab(Geo(), 'steel-bare', fillet(way, 5, 3), 4, at(0, 0, SHOE_Z - 6.4), [circle(*LEVER_PIN, 4, 12)], 0.7)
    has(geo, 'pressing', 'holes', 'shape')
    return lathe(geo, 'steel-bare', [(7, 0), (7, 2), (4.5, 2.4), (4.5, 12), (3.8, 13)], at(LEVER_PIN.x, LEVER_PIN.y, SHOE_Z - 8.8), 14)


def strut():
    y = 56
    return has(slab(Geo(), 'steel-bare', fillet([(-44, y - 6), (-10, y - 9), (38, y - 7), (38, y + 5), (8, y + 9), (-44, y + 6)], 3, 2), 3, at(0, 0, SHOE_Z + 2.6), (), 0.5), 'pressing', 'shape')


def adjuster():
    """x = 0 is the middle, along x. Turning its star wheel makes it longer."""
    place = frame((0, 0, 0), (0, 1, 0), (0, 0, 1))
    geo = lathe(Geo(), 'steel-bare', [(4, -16), (6.5, -15.5), (6.5, 2), (5, 2), (5, 15), (4, 16)], place, 14)
    star = [polar(11 if k % 2 else 8.8, 15 * k) for k in range(24)]
    slab(geo, 'steel-bare', star, 3, place @ at(0, 0, -5), (), 0.3)
    for k in range(9):
        revolve(geo, 'steel-bare', [(4.4, 2.6 + 1.3 * k), (5.5, 3.2 + 1.3 * k), (4.4, 3.8 + 1.3 * k)], place, 16)
    has(geo, 'teeth', 'machined')
    return geo


def spring(points, coil, radius=4.2, wire=1.1, turns=9):
    """Hooks at both ends, and a coil in the middle between the two places `coil` along the way (0 to 1)."""
    a, b = Vector(points[0]), Vector(points[1])
    way = (b - a).normalized()
    side = way.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(way)
    line = [a, a.lerp(b, coil[0] * 0.8)]
    for k in range(turns * 6 + 1):
        t = math.radians(60 * k)
        line.append(a.lerp(b, coil[0] + (coil[1] - coil[0]) * k / (turns * 6)) + (side * math.cos(t) + up * math.sin(t)) * radius)
    line += [a.lerp(b, 1 - (1 - coil[1]) * 0.8), b]
    return has(tube(Geo(), 'steel-bare', line, wire, 3.6, 4), 'shape')


def backing_plate():
    z = -R_DISC['height'] - 4
    geo = Geo()
    revolve(geo, 'paint-black', [(38, z), (69, z), (73, z + 4), (86, z + 4), (89.5, z), (106, z - 4), (146, z - 4), (152, z + 1), (152, z + 12), (150.8, z + 12), (150.8, z + 2), (146, z - 2.8), (106, z - 2.8), (90, z + 1.2), (86, z + 5.2), (73, z + 5.2), (69, z + 1.2), (38, z + 1.2)], I, 44, 76, 334, sharp=50)
    revolve(geo, 'paint-black', [(38, z), (69, z), (73, z + 4), (86, z + 4), (89.5, z), (89.5, z + 1.2), (86, z + 5.2), (73, z + 5.2), (69, z + 1.2), (38, z + 1.2)], I, 14, -26, 76, sharp=50)
    # Dimples that the shoes slide on, holes for the holding pins, and the plug over the adjuster's window.
    for a in (150, 205, 335, 20, 110, 290):
        p = polar(80, a)
        revolve(geo, 'paint-black', [(0, z + 7.4), (4, z + 7), (8, z + 4.8), (0, z + 4.8)], at(p.x, p.y, 0), 16)
    for a in (100, 160, 225, 285, 318):
        geo.put(rib(Geo(), 'paint-black', at(0, 0, z - 2.9), polar(114, a), polar(140, a), 2.6, 7), I)
    has(geo, 'pressing', 'beads', 'flange', 'holes', 'shape')
    # The anchor that both shoes rest on at the top.
    lathe(geo, 'steel-bare', [(12, z + 4), (11, -46), (7, -45), (7, SHOE_Z + 5), (9, SHOE_Z + 5), (8.5, SHOE_Z + 8)], at(0, 78, 0), 16)
    return geo


def hold_pin():
    """z = 0 lies on the backing plate. Its flat head is turned by 90 degrees to let the spring go."""
    geo = lathe(Geo(), 'steel-bare', [(5, -1.5), (5, 0), (2, 0.4), (2, 34)], I, 10)
    return box(geo, 'steel-bare', -1.5, 1.5, -4.5, 4.5, 33, 36, 0.8)


def hold_spring():
    """A leaf bent into a U, pressed onto the shoe's web."""
    path = [(-9, 0), (5, 0), (9.5, 4.5), (5.5, 8.7), (-7, 8.7), (-7, 7.6), (5, 7.6), (8.2, 4.5), (4.5, 1.1), (-9, 1.1)]
    return slab(Geo(), 'steel-bare', path, 13, frame((0, 6.5, 0), (1, 0, 0), (0, 0, 1)), (), 0.2)


# ---------------------------------------------------------------- Put it together


def place(matrix, x, y, z):
    return matrix @ Vector((x, y, z))


def way(matrix, x, y, z):
    return matrix.to_3x3() @ Vector((x, y, z))


SHARED = {}


def shared(name, make, matrix):
    """One mesh for all copies that sit the same way."""
    if name not in SHARED:
        turn = matrix.to_3x3().to_4x4()
        SHARED[name] = mesh_of(name, moved(make(), turn), (0, 0, 0))
    return SHARED[name]


def screw(name, parent, spot, mesh, **extras):
    """A fastener: the node moves, and its look is below it."""
    node(name, parent, spot, **extras)
    node(f'look-{name}', name, spot, mesh=mesh)


def bolted(name, parent, spot, shape, out_way, **extras):
    """The same for one from the shared library. `out_way` points from the metal to its head."""
    node(name, parent, spot, **extras)
    standard(f'look-{name}', name, spot, shape, out_way)


def slanted(name, parent, spot, aim, geo, **extras):
    """The same for one whose axis lies askew: below a mount whose +x points out along it. `geo` has that way as its z."""
    aim = Vector(aim).normalized()
    side = aim.orthogonal()
    turned_ = moved(geo, frame(spot, side, aim.cross(side)))
    node(f'mount-{name}', parent, spot, aim=aim)
    node(name, f'mount-{name}', spot, **extras)
    node(f'look-{name}', name, spot, turned_)


def wheel_side(corner):
    """All that turns with the hub. On the right side these are the same parts, turned around and not mirrored: `same`."""
    m = HUB[corner]
    middle = place(m, 0, 0, 0)
    hub, same = f'{corner}-hub', f'mount-{corner}-hub'
    node(hub, f'{corner}-left', middle)
    node(same, hub, middle, same=True)
    node(f'look-{hub}', same, middle, moved(front_hub() if corner == 'front' else rear_hub(), m), out=[0.0, 0, 0])
    disc = f'{corner}-brake-disc'
    node(disc, same, middle, moved(front_disc() if corner == 'front' else rear_disc(), m), out=[0.12 if corner == 'front' else 0.2, 0, 0])
    if corner == 'rear':
        node('rear-disc-plug', disc, middle, moved(adjuster_plug(), m), out=[0.04, 0, 0])

    def stud(k, z):
        x, y = polar(BOLTS_R, -90 + 72 * k)
        return place(m, x, y, z)

    for k in range(5):
        node(f'hub-bolt-{corner}-{k + 1}', same, stud(k, 0), mesh=shared('hub-bolt', hub_bolt, m))
        screw(f'wheel-nut-{corner}-{k + 1}', same, stud(k, 12), shared('wheel-nut', wheel_nut, m), out=[0.62, 0, 0])
    for season, cover in (('summer', True), ('winter', False)):
        wheel = f'wheel-{season}-{corner}'
        node(wheel, same, middle, out=[0.38, 0, 0], season=season)
        node(f'rim-{season}-{corner}', wheel, middle, mesh=shared(f'rim-{season}', summer_wheel if cover else winter_wheel, m))
        # The winter tire rolls one way only, so on the right side it is mirrored again.
        if cover:
            node(f'tire-{season}-{corner}', wheel, middle, mesh=shared('tire-summer', lambda: tire(False).put(summer_side(), I), m))
        else:
            node(f'tire-{season}-{corner}', wheel, middle, same=True)
            node(f'look-tire-{season}-{corner}', f'tire-{season}-{corner}', middle, mesh=shared('tire-winter', lambda: tire(True), m))
            # Its letters are turned back once more, so that they read right on both sides.
            node(f'look-tire-letters-{season}-{corner}', f'tire-{season}-{corner}', middle, mesh=shared('tire-letters', winter_side, m), same=True)
        if cover:
            node(f'tire-valve-{corner}', wheel, middle, mesh=shared('valve', valve, m))
            spot = place(m, 0, 0, 0)
            node(f'tire-valve-cap-{corner}', wheel, spot, mesh=shared('valve-cap', valve_cap, m), out=[0.05, 0, 0])
            node(f'wheel-cover-{corner}', wheel, middle, mesh=shared('wheel-cover', wheel_cover, m), out=[0.42, 0, 0])
        else:
            # Its valve is across from the summer wheel's: between two spokes, as in the photo.
            across = Matrix.Rotation(math.pi, 4, 'Z')
            node(f'tire-valve-winter-{corner}', wheel, middle, mesh=shared('valve-winter', lambda: moved(valve(), across), m))
            node(f'tire-valve-cap-winter-{corner}', wheel, middle, mesh=shared('valve-cap-winter', lambda: moved(valve_cap(), across), m), out=[0.05, 0, 0])
    if corner == 'front':
        nut = Geo()
        revolve(nut, 'steel-zinc-plated', [(11.2, -8), (20.5, -8), (20.5, -5), (17, -3.5), (17, 9), (15, 10), (15, 13), (11.2, 13)], I, 24)
        lathe(nut, 'steel-bare', [(11, -30), (11, 15), (9.5, 17)], I, 20)
        node('drive-shaft-nut', same, middle, out=[0.2, 0, 0])
        node('look-drive-shaft-nut', 'drive-shaft-nut', middle, moved(nut, m))


def caliper_side(corner):
    m, front = BRAKE[corner], corner == 'front'
    o = F if front else R
    mid = LAYOUT[corner]['pistonR']
    (pt, pr), (ht, hr) = o['pin'], o['hole']
    outward = 1 if front else -1
    off = lambda t, r, a: [round(v, 4) for v in (-(way(m, t, r, a).y) / 1000, way(m, t, r, a).z / 1000, -(way(m, t, r, a).x) / 1000)]
    parent = f'{corner}-left'

    node(f'{corner}-caliper-bracket', parent, place(m, 0, mid, -30), moved(front_bracket() if front else rear_bracket(), m), out=off(0, 130, 0))
    for k, t in enumerate((ht, -ht), 1):
        # Its head is on the inner side, against the knuckle or the axle: they aren't here.
        spot = place(m, t, hr, o['plate'][0] - (13 if front else 12))
        if front:
            bolted(f'front-bracket-bolt-{k}', parent, spot, 'bolt-9010512208', way(m, 0, 0, -1), out=[-0.1, 0, 0])
        else:
            # The library can't have it: nobody publishes its length.
            screw(f'rear-bracket-bolt-{k}', parent, spot, shared('rear-bracket-bolt', lambda: fastener(Geo(), I, 14, 6.5, 10, 26, 19), m @ Matrix.Rotation(math.pi, 4, 'X')), out=[-0.1, 0, 0])

    slide = f'{corner}-caliper'
    c = place(m, 0, mid, 0)
    # What the pedal does is a node of its own around what wear does: caliper, piston, and pads each have one. press.mjs has the numbers.
    node(f'{slide}-press', parent, c)
    node(slide, f'{slide}-press', c, out=off(0, 260, 0))
    node(f'look-{slide}', slide, c, moved(front_caliper() if front else rear_caliper(), m))
    r, length = F_PISTON if front else R_PISTON
    face = -(14 + 0.2 + F_PAD[2] + 1.2) if front else -(6 + 0.2 + R_PAD[2] + 1.2)
    spot = place(m, 0, mid, face)
    node(f'{slide}-piston-press', slide, spot)
    node(f'{slide}-piston', f'{slide}-piston-press', spot, out=[0.1, 0, 0])
    node(f'look-{slide}-piston', f'{slide}-piston', spot, moved(piston(r, length, 0), m @ at(0, mid, face)))
    node(f'{corner}-piston-boot', slide, spot, moved(piston_boot(r, -53 if front else -43, face - 3), m @ at(0, mid, 0)), out=[0.06, 0, 0])

    head = o['head']
    eye = head + 6
    for k, t in enumerate((pt, -pt), 1):
        spot = place(m, t, pr, eye)
        bolted(f'{corner}-caliper-bolt-{k}', slide, spot, 'bolt-9010508164', way(m, 0, 0, -1), out=[-0.08, 0, 0])
        long = (77 if k == 1 else 70) if front else 66
        # Which of the front two is the longer one is on the drawing: the upper.
        node(f'{corner}-slide-pin-{k}', slide, place(m, t, pr, eye + 14), moved(slide_pin(long, 0), m @ at(t, pr, eye + 14)), out=[0.05, 0, 0])
        boot0, boot1 = eye + 25, (-54.5 if front else -45.5)
        node(f'{corner}-slide-boot-{k}', slide, place(m, t, pr, boot0), moved(slide_boot(boot1 - boot0), m @ at(t, pr, boot0)), out=[0.03, 0, 0])

    if front:
        bt, br = F['bleed']
        spot, aim = place(m, bt - 1, br - 9, -104), way(m, 0, 1, 0)
        port, out, turn = place(m, -6, mid - 6, F['back'] - 6.3), way(m, 0, 0, -1), way(m, 0.93, 0.36, 0)
    else:
        spot, aim = place(m, 12, R['port'][1] + 18, -103), way(m, 0, 0.55, -0.83)
        port, out, turn = place(m, R['port'][0], R['port'][1], -86), way(m, 1, 0, 0), way(m, 0, -0.75, -0.66)
    slanted(f'{corner}-bleeder', slide, spot, aim, bleeder(), out=[-0.0, 0, 0])
    aim = aim.normalized()
    side = aim.orthogonal()
    node(f'{corner}-bleeder-cap', f'{corner}-bleeder', spot, moved(bleeder_cap(), frame(spot, side, aim.cross(side))), out=[0.03, 0, 0])
    ring_ = frame(port, turn, out.cross(turn))
    node(f'{corner}-brake-hose', slide, port, moved(hose_end(), ring_), out=[round(-out.y * 0.05, 4), round(out.z * 0.05, 4), round(-out.x * 0.05, 4)])
    # It hangs between the caliper, which slides, and what turns along with the knuckle or the axle.
    rubber, points = hose(corner, ring_)
    flex(f'{corner}-brake-hose-rubber', parent, rubber, (slide, parent), points[0], points[-1], out=off(0, 90, -60))
    slanted(f'{corner}-hose-bolt', slide, port, out, hose_bolt(), out=[0.1, 0, 0])

    back, lining, top, whole, half = (F_BACK, F_LINING, F_TOP, F_PAD[2], 14) if front else (R_BACK, R_LINING, R_TOP, R_PAD[2], 6)
    for name, s in (('outer', 1), ('inner', -1)):
        look = m @ Matrix.Diagonal((1, 1, s, 1))
        spot = place(m, 0, mid, s * half)
        one = f'{corner}-brake-pad-{name}'
        node(f'{one}-press', parent, spot)
        node(one, f'{one}-press', spot, out=[a + b for a, b in zip([0.07 * s, 0, 0], off(0, 190, 0))])
        plate_thick = 5.5 if front else 5
        hard, soft = pad(back, lining, top, whole, plate_thick, half, 0.9 if front else 0.8)
        node(f'look-{one}', one, spot, moved(hard, look))
        # It wears toward its plate, so that's where its origin is.
        foot = place(m, 0, mid, s * (half + 0.2 + whole - plate_thick))
        node(f'{one}-lining', one, foot)
        node(f'look-{one}-lining', f'{one}-lining', foot, moved(soft, look))
        node(f'{corner}-pad-shim-{name}', one, spot, moved(shim(back, top, half + 0.3 + whole, (34, top - 5.5, top - 52) if front else (24, top - 3, top - 43)), look), out=[0.03 * s, 0, 0])
        if front:
            tab = Geo()
            slab(tab, 'steel-zinc-plated', [Vector(p) for p in ((0, 0), (7, 0), (7, 3), (2, 3), (2, 12), (0, 12))], 9, frame((-54, top - 50, half + whole - 3), (0, 0, -1), (-1, 0, 0)), (), 0.2)
            node(f'front-pad-wear-plate-{name}', one, spot, moved(has(tab, 'pressing', 'flange', 'shape'), look))
    for side, s in (('outer', 1), ('inner', -1)):
        for end, e in (('upper', 1), ('lower', -1)):
            ear = (F_TOP - 34.3, 74.6, 15.5, 16) if front else (R_TOP - 19.6, 58.8, 8, 11)
            spot = place(m, e * ear[1], ear[0], s * ear[2])
            clip = moved(pad_clip(ear[3]), m @ at(e * ear[1], ear[0], s * ear[2]) @ Matrix.Diagonal((e, 1, s, 1)))
            node(f'{corner}-pad-clip-{side}-{end}', parent, spot, clip, out=[a + b for a, b in zip([0, e * 0.03, 0], off(0, 130, 0))])


def front_rest():
    m = HUB['front']
    middle = place(m, 0, 0, 0)
    node('front-hub-body', 'front-left', middle, moved(front_hub_body(), m), out=[0, 0, 0])
    holes = [circle(*polar(F_EARS_R, a), 6, 10) for a in F_EARS]
    shield = dust_shield(155, 16, (113.7, 223.7), KNUCKLE, 'paint-black', 76, holes)
    node('front-dust-shield', 'front-left', middle, moved(shield, m), out=[-0.12, 0, 0])
    for k, a in enumerate(F_EARS):
        x, y = polar(F_EARS_R, a)
        # Its 50 mm end level with the ear that it's screwed into, so the knuckle is 37 mm thick here. Its photos say 24 to 37.
        bolted(f'front-hub-body-bolt-{k + 1}', 'front-left', place(m, x, y, KNUCKLE - 37), 'bolt-91552l1250', way(m, 0, 0, -1), out=[-0.2, 0, 0])


def rear_rest():
    m = HUB['rear']
    middle = place(m, 0, 0, 0)
    node('rear-hub-body', 'rear-left', middle, moved(rear_hub_body(), m), out=[-0.05, 0, 0])
    for k in range(4):
        x, y = polar(54, 45 + 90 * k)
        screw(f'rear-hub-bearing-bolt-{k + 1}', 'rear-left', place(m, x, y, -44.6), shared('rear-hub-bearing-bolt', lambda: fastener(Geo(), I, 17, 8, 12, 35, 24), m), out=[0.06, 0, 0])

    node('parking-brake', 'rear-left', middle)
    node('parking-brake-plate', 'parking-brake', middle, moved(backing_plate(), m), out=[-0.14, 0, 0])
    mirror = Matrix.Diagonal((-1, 1, 1, 1))
    for name, s in (('rear', 1), ('front', -1)):
        x, y = SHOE_LOW
        spot = place(m, s * x, y, SHOE_Z)
        node(f'parking-brake-shoe-{name}', 'parking-brake', spot, out=[0.05, 0, -0.1 * s])
        node(f'look-parking-brake-shoe-{name}', f'parking-brake-shoe-{name}', spot, moved(shoe(), m if s > 0 else m @ mirror))
        x, y = polar(74, 0)
        spot = place(m, s * x, y, -R_DISC['height'] - 4.5)
        node(f'parking-brake-hold-pin-{name}', 'parking-brake', spot, moved(hold_pin(), m @ at(s * x, y, -R_DISC['height'] - 4.5)), out=[-0.2, 0, 0])
        spot = place(m, s * x, y, SHOE_Z + 1.7)
        node(f'parking-brake-hold-spring-{name}', 'parking-brake', spot, moved(hold_spring(), m @ at(s * x, y, SHOE_Z + 1.7)), out=[0.1, 0, -0.1 * s])
    spot = place(m, LEVER_PIN.x, LEVER_PIN.y, SHOE_Z)
    node('parking-brake-lever', 'parking-brake-shoe-rear', spot, out=[-0.05, 0, 0])
    node('look-parking-brake-lever', 'parking-brake-lever', spot, moved(brake_lever(), m))
    node('parking-brake-strut', 'parking-brake', place(m, 0, 56, SHOE_Z), moved(strut(), m), out=[0.09, 0.03, 0])
    spot = place(m, 0, SHOE_LOW.y, SHOE_Z)
    node('parking-brake-adjuster', 'parking-brake', spot, out=[0.05, -0.05, 0])
    node('look-parking-brake-adjuster', 'parking-brake-adjuster', spot, moved(adjuster(), m @ at(0, SHOE_LOW.y, SHOE_Z)))
    z = SHOE_Z + 9.6
    for k, (a, b, coil, out) in enumerate((((9, 83, z), (70, 34, z), (0.3, 0.75), [0.1, 0.03, 0]), ((-28, -56, z - 4), (28, -56, z - 4), (0.2, 0.8), [0.09, -0.06, 0]), ((-9, 83, z), (-70, 34, z), (0.3, 0.75), [0.1, 0.03, 0])), 1):
        spot = place(m, *a)
        node(f'parking-brake-return-spring-{k}', 'parking-brake', spot, moved(spring((a, b), coil, 3.6), m), out=out)


# What touches or goes into each other on purpose, by the start of their names: for blender/clash.py.
MEANT = [
    ('parking-brake-plate', 'look-rear-hub-bearing-bolt'), ('parking-brake-plate', 'look-parking-brake-shoe'), ('look-parking-brake-shoe', 'look-parking-brake-lever'), ('front-caliper-bracket', 'front-pad-clip'),
    ('front-brake-hose', 'front-brake-hose-rubber'), ('rear-brake-hose', 'rear-brake-hose-rubber'),
    ('tire', 'rim'), ('look-tire', 'rim'), ('tire-valve', 'rim'), ('hub-bolt', 'look-'), ('hub-bolt', ''), ('look-wheel-nut', 'rim'), ('look-front-bleeder', 'look-front-caliper'),
    ('look-rear-bleeder', 'look-rear-caliper'), ('look-front-hose-bolt', ''), ('look-rear-hose-bolt', ''), ('front-pad-wear-plate', 'look-front-brake-pad'),
    ('parking-brake-return-spring', 'parking-brake-plate'), ('front-hub-body', 'look-front-hub-body-bolt'), ('front-piston-boot', 'look-front-caliper'), ('rear-piston-boot', 'look-rear-caliper'),
    ('parking-brake-hold-pin', 'parking-brake-plate'), ('front-slide-', 'front-slide-'), ('rear-slide-', 'rear-slide-'), ('look-front-caliper-bolt', 'front-slide-pin'), ('look-rear-caliper-bolt', 'rear-slide-pin'), ('front-pad-shim', 'look-front-brake-pad'),
    ('rear-pad-shim', 'look-rear-brake-pad'), ('look-parking-brake-adjuster', 'look-parking-brake-shoe'), ('front-brake-hose', 'look-front-caliper'), ('rear-brake-hose', 'look-rear-caliper'),
    # The nut is only undone with the wheel off. The plug is squeezed into its hole.
    ('look-drive-shaft-nut', 'rim-winter'), ('rear-disc-plug', 'rear-brake-disc')
]


def build():
    begin((0, 0, 0))
    node('brakes-and-wheels', None, (0, 0, 0))
    for corner in ('front', 'rear'):
        node(f'{corner}-left', 'brakes-and-wheels', place(HUB[corner], 0, 0, 0))
        wheel_side(corner)
        caliper_side(corner)
    front_rest()
    rear_rest()


if __name__ == '__main__':
    build()
    with open(os.path.join(HERE, 'ways.json'), 'w', encoding='utf8') as out_:
        json.dump(WAYS, out_, separators=(',', ':'))
        out_.write('\n')
    finish(os.path.join(HERE, 'brakes-and-wheels.glb'))
