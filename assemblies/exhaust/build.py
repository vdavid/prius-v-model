"""
The exhaust of a Prius Plus (ZVW40) with the 2ZR-FXE and cold area equipment: manifold, front pipe with both catalysts and the heat recovery, tail pipe with
the silencer, their sprung joints, rubber hangers, and heat shields.

    blender/make.sh exhaust

In the car's millimeters: x to its left, y up from the ground, z to the front from between the axles.
"""
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
import bay  # noqa: E402
from bay import bolts, drum, hose, mount, part, screwed, toward  # noqa: E402
from engine import SPACING, in_car as engine_at  # noqa: E402
from kit import Geo, begin, box, cast, circle, fastener, fillet, finish, frame, lathe, loft, node, rect, revolve, size, slab, spline, tube  # noqa: E402

V = Vector
UP, DOWN = V((0, 1, 0)), V((0, -1, 0))
STEEL, IRON, SHEET, ZINC, RUBBER = 'steel-bare', 'steel-bare', 'steel-galvanized', 'steel-zinc-plated', 'rubber'
TUBE = size(45, 'measured', 'the pipe, in two photos from below: ± 3')

# The engine's axes at the exhaust side of its head: x along the cylinders, `UPWARD` along the plugs, `AWAY` out of the ports.
P = lambda x, y, z: V(engine_at(x, y, z))
ALONG = V((1, 0, 0))
UPWARD, AWAY = (P(0, 1, 0) - P(0, 0, 0)).normalized(), (P(0, 0, -1) - P(0, 0, 0)).normalized()
FACE = size(-101.5, 'guessed', 'where the gasket lies on the head')
PORTS = [P(SPACING * k, -138, FACE) for k in range(4)]
size({'wide': 381, 'high': 333, 'deep': 183}, 'published', 'the manifold\'s box, from a dealer: an upper limit')
JOINT = size(V((18, 462, 1258)), 'guessed', 'where manifold and front pipe meet: over the steering rack, ± 40')
LEAN = V((-0.06, -0.62, -0.78)).normalized()
RECIRC = V((124, 701, 1232))  # the exhaust gas cooler's end, from assemblies/intake

# The front pipe's line. Across and along the car it's from two photos (± 12), its heights are a guess (± 35).
FIRST = [JOINT + LEAN * 14, JOINT + LEAN * 158]
ELBOW = [FIRST[1], V((0, 316, 1068)), V((-24, 268, 1010)), V((-48, 247, 958))]
SECOND = (V((-48, 247, 960)), V((-49, 245, 812)))
UNIT = size({'front': 752, 'rear': 498, 'left': 62, 'right': -97, 'low': 180, 'high': 306}, 'measured', 'the heat recovery\'s length and width, ± 10. Its height is a guess')
MUFF = size({'front': 490, 'rear': 272, 'x': -22, 'y': 246, 'r': 73}, 'measured', 'the big can: ± 8')
MIDDLE = size([(-21, 245, 178), (-18, 240, -60), (-20, 235, -132), (-30, 222, -205), (-66, 202, -330), (-96, 192, -430), (-146, 186, -620), (-154, 185, -690), (-146, 187, -840), (-124, 192, -958)], 'measured', 'three photos: ± 12. In height ± 30')
MEET = V((-121, 194, -974))
BACK = V((0.10, 0.02, -1)).normalized()
TAIL = size([(-119, 194.5, -992), (-114, 208, -1022), (-126, 255, -1056), (-168, 326, -1088), (-226, 376, -1122), (-290, 391, -1180), (-326, 391, -1236), (-347, 378, -1302), (-374, 361, -1372), (-396, 350, -1432), (-412, 347, -1486)], 'measured', 'before and behind the axle ± 15. Over the beam its height follows from the beam\'s travel')
SILENCER = size({'x': -445, 'y': 345, 'front': -1484, 'rear': -1937, 'half': 88, 'tall': 68}, 'measured', 'length 445 ± 8 and width 176 ± 8 in three photos. Its height is by a photo from behind, ± 15')
END = [V((-460, 343, -1932)), V((-460, 343, -2060)), V((-459, 341, -2132))]


def oval(a, b, n=48, power=2.3):
    out = []
    for k in range(n):
        c, s = math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)
        out.append((a * math.copysign(abs(c) ** (2 / power), c), b * math.copysign(abs(s) ** (2 / power), s)))
    return out


def can(geo, mat, a, b, rows, n=48):
    """Rings of (radius, share of the way from a to b)."""
    way = V(b) - V(a)
    return lathe(geo, mat, [(max(r, 0.01), way.length * t) for r, t in rows], toward(a, way, ALONG if abs(way.normalized().x) < 0.9 else UP), n)


def ears(geo, mat, at, out, across, r, reach, thick, hole=5.5):
    """A flange with two ears and a round opening."""
    f = toward(at, out, across)
    outline = []
    for side in (1, -1):
        outline += [V((side * reach + 13 * math.cos(t), 13 * math.sin(t))) for t in (math.radians((0 if side > 0 else 180) + q) for q in range(-80, 81, 20))]
        outline += [V((r * 1.22 * math.cos(t), r * 1.22 * math.sin(t))) for t in (math.radians((90 if side > 0 else 270) + q) for q in range(-35, 36, 14))]
    slab(geo, mat, outline, thick, f, [circle(0, 0, r, 28), circle(reach, 0, hole, 14), circle(-reach, 0, hole, 14)], 1)
    return [f @ V((side * reach, 0, 0)) for side in (1, -1)]


def helix(place, r, wire, length, turns):
    n = int(turns * 14)
    return tube(Geo(), ZINC, [place @ V((r * math.cos(2 * math.pi * turns * k / n), r * math.sin(2 * math.pi * turns * k / n), wire + (length - 2 * wire) * k / n)) for k in range(n + 1)], wire, 3, 8)


# ---------------------------------------------------------------- Manifold


HEADS = [(0, 1), (SPACING, 1), (2 * SPACING, 1), (3 * SPACING, 1)]
STUDS = [(-0.5 * SPACING + 12, 12), (0.5 * SPACING, -26), (1.5 * SPACING, 26), (2.5 * SPACING, -26), (3.5 * SPACING - 12, 12)]
FLAT = frame(P(0, -138, FACE), ALONG, UPWARD)  # its z points out of the head or into it
if (FLAT.to_3x3() @ V((0, 0, 1))).dot(AWAY) < 0:
    FLAT = frame(P(0, -138, FACE), ALONG, -UPWARD)
_s = 1 if (FLAT.to_3x3() @ V((0, 1, 0))).dot(UPWARD) > 0 else -1


def around_ports(grow=0):
    """The flange's outline: a wave around ports and studs."""
    x0, x1 = -46 - grow, 3 * SPACING + 46 + grow
    n = 72
    top = [V((x0 + (x1 - x0) * k / n, 27 + grow + 9 * math.cos(2 * math.pi * (x0 + (x1 - x0) * k / n - 1.5 * SPACING) / (2 * SPACING)))) for k in range(n + 1)]
    low = [V((p.x, -27 - grow - 9 * math.cos(2 * math.pi * (p.x - 0.5 * SPACING) / (2 * SPACING)))) for p in reversed(top)]
    return fillet([V((p.x, p.y * _s)) for p in top + low], 4, 2)


def port_holes(r=16.5):
    return [[V((p.x * 1.18 + SPACING * k, p.y)) for p in map(V, circle(0, 0, r, 28))] for k in range(4)] + [circle(x, y * _s, 4.6, 14) for x, y in STUDS]


CUP = JOINT - LEAN * 74  # where the four pipes have become one


def manifold():
    g = Geo()
    slab(g, IRON, around_ports(), 11, FLAT @ Matrix.Translation((0, 0, 1.4)), port_holes(), 1.2)
    shapes = []
    n = 24
    for k, port in enumerate(PORTS):
        start = port + AWAY * 8
        end = CUP + V((-20 + 13 * k, 6 - 3 * abs(k - 1.5), 8 - 4 * k)) - LEAN * 18
        line = [start, start + AWAY * 34 + UPWARD * -2, start.lerp(end, 0.5) + AWAY * (46 - 6 * abs(k - 1.5)) - UPWARD * 6, end, end + LEAN * 36]
        shapes.append(tube(Geo(), IRON, line, 19, 7, n))
    shapes.append(can(Geo(), IRON, CUP - LEAN * 26, JOINT - LEAN * 6, [(8, 0), (34, 0.05), (39, 0.3), (36, 0.6), (30, 0.85), (30, 1)], 32))
    # The branch that leads exhaust gas back, and lugs for the shields and the stay.
    branch = [CUP - LEAN * 2 + V((14, 0, 0)), CUP + V((66, 40, -8)), CUP + V((92, 104, -4)), RECIRC + V((-1, -22, -2)), RECIRC + V((0, -4, 2))]
    shapes.append(tube(Geo(), IRON, branch, 12, 6, 20))
    for spot, way in LUGS:
        shapes.append(drum(Geo(), IRON, V(spot) - V(way) * 30, way, 8.5, 29.5, 1, 14))
    cast(g, IRON, shapes, 26000, (), 1.8, 4)
    slab(g, IRON, fillet([(-30, -9), (-13, -17), (13, -17), (30, -9), (30, 9), (13, 17), (-13, 17), (-30, 9)], 6), 8, toward(RECIRC, (0, 0.12, 1), ALONG) @ Matrix.Translation((0, 0, -10)), [circle(0, 0, 10, 20), circle(20, 0, 4.4, 12), circle(-20, 0, 4.4, 12)], 0.8)
    ears(g, IRON, JOINT - LEAN * 9, LEAN, ALONG, 27, 47, 9)
    # The seat that the ring presses on.
    revolve(g, 'iron-machined', [(27, -1), (32, -1), (30, 6), (27, 6)], toward(JOINT, LEAN, ALONG), 40)
    return g


TOPS = [P(40, -92, FACE - 58), P(168, -92, FACE - 60), P(262, -96, FACE - 46)]
BELOW = [CUP + V((-52, -10, -10)), CUP + V((44, -24, -18)), CUP + V((-6, -4, -58))]
STAY = [CUP + V((-60, 4, 24)), CUP + V((-60, -30, 30))]
LUGS = [(p, UPWARD) for p in TOPS] + [(p, DOWN) for p in BELOW]


def gasket():
    g = Geo()
    m = 'steel-bare'
    slab(g, m, around_ports(1.5), 1.2, FLAT, port_holes(17.5), 0.1)
    for k in range(4):
        revolve(g, m, [(20.5, 1.1), (22, 1.1), (21.6, 1.5), (20.9, 1.5)], FLAT @ Matrix.Translation((SPACING * k, 0, 0)), 36)
    return g


def shield(rows, thick=0.8, mat=SHEET):
    """A thin pressed cover through rows of points, with its inner face."""
    lines = [[V(p) for p in spline(row, 7)] for row in rows]
    n = min(len(line) for line in lines)
    lines = [[line[round(k * (len(line) - 1) / (n - 1))] for k in range(n)] for line in lines]
    fine = []
    for k in range(n):
        fine.append(spline([line[k] for line in lines], 7))
    m = min(len(line) for line in fine)
    fine = [[line[round(k * (len(line) - 1) / (m - 1))] for k in range(m)] for line in fine]
    verts = [p for line in fine for p in line]
    up = [V((0, 0, 0)) for _ in verts]
    faces = [(i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k) for i in range(n - 1) for k in range(m - 1)]
    for f in faces:
        way = (verts[f[1]] - verts[f[0]]).cross(verts[f[3]] - verts[f[0]])
        for v in f:
            up[v] += way
    up = [w.normalized() for w in up]
    edge = [k for k in range(m)] + [i * m + m - 1 for i in range(1, n)] + [(n - 1) * m + k for k in range(m - 2, -1, -1)] + [i * m for i in range(n - 2, 0, -1)]
    count = len(verts)
    both = verts + [v - w * thick for v, w in zip(verts, up)]
    g = Geo()
    g.add(verts, faces, mat, up)
    g.add([v - w * thick for v, w in zip(verts, up)], [f[::-1] for f in faces], mat, [-w for w in up])
    g.add(both, [(edge[i], edge[(i + 1) % len(edge)], count + edge[(i + 1) % len(edge)], count + edge[i])[::-1] for i in range(len(edge))], mat)
    return g


def upper_shield():
    rows = []
    for x in (-52, 30, 110, 190, 262, 300):
        drop = 26 if x > 250 else 0
        rows.append([P(x, y - drop, FACE - d) for y, d in ((-88, 26), (-91, 58), (-104, 92), (-140, 112), (-190, 116))])
    return shield(rows)


def lower_shield():
    rows = []
    for t in (-1, -0.5, 0, 0.5, 1):
        rows.append([CUP + V((x, -26 - 16 * (1 - t * t) - 10 * (1 - (x / 80) ** 2) + (18 if t > 0 else 0) * t, 30 * -t - 26)) + LEAN * 6 for x in (-74, -30, 0, 34, 66)])
    return shield(rows)


def stay():
    a, b = STAY[0].lerp(STAY[1], 0.5), V((STAY[0].x, *P(232, -290, -152).yz))
    f = toward(a, (-1, 0, 0), b - a)
    length = (b - a).length
    g = slab(Geo(), 'paint-black', fillet([(-14, -26), (length * 0.5, -22), (length + 14, -14), (length + 14, 14), (length * 0.5, 22), (-14, 26)], 8), 3, f, [circle(0, -16, 4.6, 14), circle(0, 16, 4.6, 14), circle(length, 0, 4.6, 14), fillet([(24, -11), (length - 24, -8), (length - 24, 8), (24, 11)], 5)], 0.6)
    return g, [f @ V((0, -16, 3)), f @ V((0, 16, 3)), f @ V((length, 0, 3))]


# ---------------------------------------------------------------- Front pipe


def ring():
    """The ball joint's ring of pressed graphite and wire."""
    return revolve(Geo(), 'paint-black', [(23.5, 1), (27, 1), (31.5, 6), (31, 12), (27, 16), (23.5, 16)], toward(JOINT - LEAN * 2, LEAN, ALONG), 44)


def front_pipe():
    g = Geo()
    a, b = FIRST
    pins = ears(g, STEEL, a + LEAN * 2, LEAN, ALONG, 24, 47, 9)
    revolve(g, STEEL, [(23, -2), (24.5, -2), (31, 6), (24.5, 12), (23, 12)], toward(a, LEAN, ALONG), 40)
    # The first can leans down from the engine. Bands of beads hold what's in it.
    can(g, STEEL, a, b, [(24, 0), (24, 0.08), (34, 0.13), (51, 0.24), (52.5, 0.27), (52.5, 0.44), (50.8, 0.46), (52.5, 0.48), (52.5, 0.62), (50.8, 0.64), (52.5, 0.66), (52.5, 0.83), (50, 0.86), (40, 0.97), (38, 1)])
    hose(g, [a.lerp(b, 0.96), *ELBOW[1:]], 74, 1.6, STEEL, 6, 36)
    c, d = SECOND
    can(g, STEEL, c + V((0, 0, 14)), d, [(37, 0), (38, 0.05), (50, 0.12), (51.5, 0.14), (51.5, 0.46), (50, 0.48), (51.5, 0.5), (51.5, 0.86), (50, 0.88), (37, 0.98), (36, 1)])
    can(g, STEEL, d + V((0, 0, 3)), V((-46, 244, UNIT['front'] - 4)), [(37, 0), (37, 0.55), (40, 0.6), (40, 0.75), (37, 0.8), (38, 1)])
    # Where the exhaust gas warms the coolant: a way straight through, and an exchanger beside it.
    f = toward((0, 0, UNIT['front']), (0, 0, -1), ALONG)
    side = 1 if (f.to_3x3() @ UP).y > 0 else -1
    long = UNIT['front'] - UNIT['rear']
    mid, half = (UNIT['left'] + UNIT['right']) / 2, (UNIT['left'] - UNIT['right']) / 2
    height, tall = (UNIT['low'] + UNIT['high']) / 2, (UNIT['high'] - UNIT['low']) / 2
    at = lambda z, w, h, cx=mid, cy=height: [f @ V((cx + x, side * cy + y, z)) for x, y in oval(w, h, 56, 2.8)]
    loft(g, STEEL, [at(-8, 34, 34, -46, 244), at(2, half - 6, tall - 6), at(6, half, tall), at(20, half, tall), at(24, half - 4, tall - 4), at(long - 34, half - 4, tall - 4), at(long - 30, half, tall), at(long - 8, half, tall), at(long, 66, 64, MUFF['x'], MUFF['y'])])
    box(g, STEEL, -4, 57, UNIT['low'] - 9, UNIT['low'] + 34, 554, 699, 5, 3)
    for z in (572, 681):
        box(g, STEEL, -6, 59, UNIT['low'] - 11, UNIT['low'] + 30, z - 4, z + 4, 2)
    for k in range(3):
        tube(g, STEEL, [(-30 - 20 * k, UNIT['low'] + 3 + 5 * k, 712), (-30 - 20 * k, UNIT['low'] + 1 + 5 * k, 640), (-24 - 20 * k, UNIT['low'] + 3 + 5 * k, 560)], 4, 8, 10)
    # Water in, along its left side. Water out leaves on top, by a pipe of its own.
    hose(g, [(50, 232, 640), (74, 238, 664), (88, 250, 720), (90, 258, 780), (90, 262, 842)], 15, 1.2, STEEL, 5, 18)
    seat = V((8, UNIT['high'] - 3, 566))
    drum(g, STEEL, seat, UP, 24, 10)
    drum(g, STEEL, (40, UNIT['high'] - 14, 640), UP, 11, 20)
    # The plate that carries the front hangers' rods.
    slab(g, STEEL, fillet([(-162, 18), (-128, 64), (-92, 78), (52, 78), (88, 60), (118, 14), (96, 8), (62, 44), (-106, 44), (-140, 10)], 5), 3, toward((0, 200, 496), (0, 0, 1), ALONG) if (toward((0, 0, 0), (0, 0, 1), ALONG).to_3x3() @ V((0, 1, 0))).y > 0 else toward((0, 200, 496), (0, 0, 1), ALONG), bevel=0.6)
    for x in (1, -1):
        w = 110 if x > 0 else -152
        tube(g, STEEL, [(w, 220, 498), (w + 14 * x, 224, 520), (w + 22 * x, 236, 552), (w + 22 * x, 237, 594)], 5, 5, 14)
    m = MUFF
    can(g, STEEL, (m['x'], m['y'], m['front'] + 10), (MIDDLE[0][0], MIDDLE[0][1], MIDDLE[0][2] - 4), [(66, 0), (71, 0.01), (74.5, 0.02), (74.5, 0.06), (72, 0.08), (m['r'], 0.1), (m['r'], 0.66), (70, 0.69), (30, 0.965), (25, 0.98), (25, 1)], 64)
    hose(g, MIDDLE, TUBE, 1.5, STEEL, 9, 32)
    for k, z in ((2, 0), (6, 0)):
        p, way = V(MIDDLE[k]), (V(MIDDLE[k + 1]) - V(MIDDLE[k - 1])).normalized()
        revolve(g, STEEL, [(TUBE / 2 - 0.2, -5), (TUBE / 2 + 1.6, -2.5), (TUBE / 2 + 1.6, 2.5), (TUBE / 2 - 0.2, 5)], toward(p, way), 32)
    # The middle hanger's rod.
    p = V(MIDDLE[4])
    slab(g, STEEL, fillet([(-26, -16), (26, -16), (30, 10), (-26, 14)], 5), 2.5, toward(p + V((4, 22, 6)), UP, ALONG), bevel=0.5)
    tube(g, STEEL, [p + V((10, 27, -10)), p + V((32, 30, -4)), p + V((44, 30, 4)), p + V((44, 30, 44))], 5, 5, 14)
    ends = ears(g, STEEL, MEET - BACK * 11, BACK, ALONG, TUBE / 2, 44, 9)
    revolve(g, STEEL, [(TUBE / 2 - 1, -4), (TUBE / 2 + 0.8, -4), (28, 6), (26, 9), (TUBE / 2 - 1, 5)], toward(MEET - BACK * 4, BACK, ALONG), 36)
    return g, pins, ends


def tail_ring():
    return revolve(Geo(), 'paint-black', [(21, 0), (24.5, 0), (28.5, 5), (28, 10), (25, 13), (21, 13)], toward(MEET - BACK * 1, BACK, ALONG), 40)


def tail_pipe():
    g = Geo()
    ears(g, STEEL, MEET + BACK * 11, BACK, ALONG, TUBE / 2, 44, 9)
    revolve(g, STEEL, [(TUBE / 2 - 1, 0), (28, 0), (29, 3), (TUBE / 2 + 0.8, 12), (TUBE / 2 - 1, 12)], toward(MEET + BACK * 9, BACK, ALONG), 36)
    hose(g, [MEET + BACK * 12, *TAIL], TUBE, 1.5, STEEL, 7, 32)
    s = SILENCER
    row = lambda z, by, dx=0: [V((s['x'] + dx + x, s['y'] + y, z)) for x, y in oval(s['half'] - by, s['tall'] - by, 72, 2.35)]
    a, b = s['front'], s['rear']
    loft(g, STEEL, [row(a + 6, 56), row(a + 5, 26), row(a - 1, 12), row(a + 3, 5), row(a + 3, 0), row(a - 10, -1.2), row(a - 13, 0), row(b + 13, 0), row(b + 10, -1.2), row(b - 3, 0), row(b - 3, 5), row(b + 1, 12), row(b - 5, 26), row(b - 6, 56)])
    # The seam along its top.
    box(g, STEEL, s['x'] + 20, s['x'] + 34, s['y'] + s['tall'] - 3.5, s['y'] + s['tall'] - 0.2, b + 16, a - 16, 0.6)
    line = spline(END, 6)
    hose(g, END, TUBE + 1, 1.5, STEEL, 6, 32)
    # Its end is cut at a slant and turns down.
    tip, n = line[-1], 36
    rows = []
    for r, k in ((TUBE / 2 + 0.6, 0), (TUBE / 2 + 0.6, 1), (TUBE / 2 - 1.4, 1), (TUBE / 2 - 1.4, 0)):
        rows.append([tip + V((r * math.cos(2 * math.pi * q / n), r * math.sin(2 * math.pi * q / n) - (3 if k else 0), 6 if not k else -(22 + 13 * math.sin(2 * math.pi * q / n)))) for q in range(n)])
    loft(g, STEEL, rows, (False, False))
    # Rods for the hangers.
    tube(g, STEEL, [(-366, 372, -1392), (-352, 382, -1398), (-338, 386, -1400), (-300, 386, -1400)], 5, 5, 14)
    tube(g, STEEL, [(-470, 380, -1938), (-488, 385, -1948), (-496, 386, -1962), (-496, 386, -2008)], 5, 5, 14)
    return g


# ---------------------------------------------------------------- What holds it


def hanger(at, way, wide=62, high_=78, thick=24):
    """A rubber block with two holes: the body's rod goes through the upper one, the pipe's through the lower one, `at`."""
    at = V(at)
    f = toward(at - V(way).normalized() * thick / 2, way, (0, 1, 0))
    outline = [V((high_ / 2 * math.cos(t) + 19, wide / 2 * math.sin(t))) for t in (2 * math.pi * k / 40 for k in range(40))]
    slot = [V((19 + x, y)) for x, y in ((-7, -20), (7, -20), (7, 20), (-7, 20))]
    return slab(Geo(), RUBBER, outline, thick, f, [circle(0, 0, 5.2, 16), circle(38, 0, 5.2, 16), fillet(slot, 5)], 2)


SHOES = {
    'exhaust-hanger-front': [((132, 237, 580), (0, 0, 1)), ((-174, 237, 580), (0, 0, 1))],
    'exhaust-hanger-middle': [(V(MIDDLE[4]) + V((44, 30, 30)), (0, 0, 1))],
    'exhaust-hanger-rear': [((-316, 386, -1400), (1, 0, 0)), ((-496, 386, -1994), (0, 0, 1))]
}


def joint_bolts(name, root, spots, out, spring, total):
    """Two shouldered bolts with a spring each: they press the ball joint together, and let it tilt."""
    for k, spot in enumerate(spots, 1):
        on = mount(f'mount-{name}-{k}', root, spot, out)
        f = toward(spot, out)
        g = Geo()
        fastener(g, f @ Matrix.Translation((0, 0, spring)), 14, 8, 5, total, 9, mat=ZINC)
        part(f'{name}-{k}', on, spot, g, moves=True, out=bay.turned_out(on, [v * 0.09 for v in out]))
        part(f'{name}-spring-{k}', root, spot, helix(f, 8.6, 1.6, spring, 5), out=[v * 0.05 for v in out])


def actuator():
    """A wax capsule opens the flap: cold, the gas goes past the water."""
    y = UNIT['high'] + 7
    g = Geo()
    slab(g, 'aluminum-cast', fillet([(-32, -22), (32, -26), (30, 14), (8, 32), (-10, 30)], 8), 7, toward((8, y, 566), UP, ALONG), [circle(-20, -10, 3.4), circle(20, -13, 3.4), circle(4, 20, 3.4)], 1)
    drum(g, 'aluminum-cast', (8, y + 6, 566), UP, 16, 20, 3)
    drum(g, 'aluminum-cast', (-22, y + 17, 566), (1, 0, 0), 11, 62, 2)
    drum(g, STEEL, (-44, y + 17, 566), (1, 0, 0), 5, 24)
    return bay.spout(g, 'aluminum-cast', (34, y + 17, 566), (0.4, 0.1, 1), 16, 12, 30)


def bypass():
    y = UNIT['high'] + 9
    return hose(Geo(), [(40, y - 2, 640), (42, y + 12, 652), (48, y + 14, 690), (62, y + 6, 750), (74, y - 2, 810), (76, y - 4, 860)], 15, 1.2, STEEL, 5, 18)


def actuator_shield():
    y = UNIT['high'] + 40
    return shield([[(-50 + 28 * k, y - 34, 526), (-50 + 28 * k, y - 4, 532), (-50 + 28 * k, y, 566), (-50 + 28 * k, y - 4, 598), (-50 + 28 * k, y - 22, 606)] for k in range(4)])


def can_shield():
    """Half a shell under the second can, a finger's width away."""
    c, d = V((-48, 247, 962)), V((-49, 245, 806))
    rows = []
    for t in range(6):
        p = c.lerp(d, t / 5)
        r = 61 + (3 if t in (0, 5) else 0)
        rows.append([p + V((r * math.cos(a), r * math.sin(a), 0)) for a in (math.radians(q) for q in range(-176, 1, 22))])
    g = shield(rows)
    for x in (1, -1):
        for z in (930, 840):
            slab(g, SHEET, rect(-9, 9, -8, 8, 3), 0.8, toward((-48 + 60 * x, 247, z), UP, ALONG), bevel=0.1)
    return g


def build():
    begin((0, 0, 0))
    with bay.in_car():
        draw()


def draw():
    root = 'exhaust'
    node(root)
    back = [v * 0.12 for v in AWAY]
    part('exhaust-manifold', root, PORTS[1], manifold(), out=[0, 0.02, -0.22])
    part('exhaust-manifold-gasket', root, PORTS[1], gasket(), out=[0, 0, -0.06])
    bolts('exhaust-manifold-nut', root, [FLAT @ V((x, y * _s, 12.4)) for x, y in STUDS], AWAY, 'nut-9415180841', way=[0, 0, -0.34])
    studs = Geo()
    for x, y in STUDS:
        drum(studs, ZINC, FLAT @ V((x, y * _s, -14)), AWAY, 4, 40, 0.8, 14)
    part('exhaust-manifold-stud', root, PORTS[1], studs)
    part('exhaust-manifold-shield-upper', root, TOPS[1], upper_shield(), out=[0, 0.12, -0.3])
    bolts('exhaust-manifold-shield-upper-bolt', root, [p + UPWARD * 1.2 for p in TOPS], UPWARD, 'bolt-9167180814', way=[0, 0.2, -0.3])
    part('exhaust-manifold-shield-lower', root, BELOW[0], lower_shield(), out=[0, -0.1, -0.26])
    bolts('exhaust-manifold-shield-lower-bolt', root, [p + DOWN * 1.2 for p in BELOW], DOWN, 'bolt-9167180814', way=[0, -0.16, -0.26])
    geo, spots = stay()
    part('exhaust-manifold-stay', root, spots[0], geo, out=[-0.12, 0, -0.12])
    bolts('exhaust-manifold-stay-bolt', root, spots, (-1, 0, 0), 'bolt-9167281025', way=[-0.2, 0, -0.12])
    part('front-pipe-gasket', root, JOINT, ring(), out=[0, -0.05, -0.05])
    geo, pins, ends = front_pipe()
    part('front-pipe', root, MUFF['x'] and (MUFF['x'], MUFF['y'], 380), geo, out=[0, -0.3, 0])
    joint_bolts('front-pipe-bolt', root, [p + LEAN * 12 for p in pins], LEAN, 26, 62)
    part('front-pipe-shield', root, (-48, 190, 884), can_shield(), out=[0, -0.42, 0])
    bolts('front-pipe-shield-bolt', root, [(-48 + 60 * x, 246, z) for x in (1, -1) for z in (930, 840)], DOWN, 'bolt-9155180610', way=[0, -0.46, 0])
    y = UNIT['high'] + 7
    part('heat-recovery-actuator', root, (8, y, 566), actuator(), out=[0, 0.06, 0])
    part('heat-recovery-actuator-gasket', root, (8, y, 566), revolve(Geo(), 'steel-bare', [(17, y - 1.2), (22, y - 1.2), (22, y - 0.1), (17, y - 0.1)], toward((8, 0, 566), UP), 32), out=[0, 0.02, 0])
    seats = toward((8, y + 7, 566), UP, ALONG)
    bolts('heat-recovery-actuator-bolt', root, [seats @ V(p) for p in ((-20, -10, 0), (20, -13, 0), (4, 20, 0))], UP, 'bolt-9155180616', way=[0, 0.12, 0])
    part('heat-recovery-pipe', root, (42, y, 652), bypass(), out=[0.05, 0.08, 0.05])
    part('heat-recovery-pipe-gasket', root, (40, y, 640), revolve(Geo(), RUBBER, [(7.6, y - 2.5), (10, y - 2.5), (10, y), (7.6, y)], toward((40, 0, 640), UP), 24), out=[0.02, 0.03, 0])
    part('heat-recovery-shield', root, (-8, y + 30, 566), actuator_shield(), out=[0, 0.17, 0])
    part('tail-pipe-gasket', root, MEET, tail_ring(), out=[0, -0.32, -0.05])
    part('tail-pipe', root, (SILENCER['x'], SILENCER['y'], -1700), tail_pipe(), out=[0, -0.12, -0.35])
    joint_bolts('tail-pipe-bolt', root, [p - BACK * 13.5 for p in (MEET + BACK * 11 + V((44, 0, 4)), MEET + BACK * 11 - V((44, 0, 4)))], -BACK, 26, 62)
    for name, spots in SHOES.items():
        for k, (at, way) in enumerate(spots, 1):
            part(name if len(spots) == 1 else f'{name}-{k}', root, at, hanger(at, way), out=[0, 0.1, 0])


# Sprung joints press their rings, rods stretch their rubbers, and threads sit in threads.
MEANT = [('front-pipe', 'front-pipe-gasket'), ('front-pipe-gasket', 'exhaust-manifold'), ('tail-pipe', 'tail-pipe-gasket'), ('front-pipe', 'tail-pipe-gasket'), ('front-pipe', 'exhaust-hanger'), ('tail-pipe', 'exhaust-hanger'), ('look-front-pipe-bolt', ''), ('look-tail-pipe-bolt', ''),
         ('exhaust-manifold-stud', 'exhaust-manifold'), ('exhaust-manifold-stud', 'cylinder-head'), ('exhaust-manifold', 'exhaust-manifold-stay'), ('exhaust-manifold', 'exhaust-manifold-shield'), ('front-pipe', 'heat-recovery'), ('heat-recovery', 'heat-recovery')]


if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'exhaust.glb'))
