"""
The engine's small parts: seats, guides, retainers, shells, pins, rings, oil jets, the oil pump's relief valve, both position sensors' neighbors
in the block, plugs, and the covers at the transaxle's end. build.py calls `inside` for what repeats per valve or cylinder, and `around` for the rest.

`B` is build.py itself, with its frames and helpers. In the engine's axes: x along the cylinders, y up along them, z to the front.
Sizes from a number or a maker say so. All else is by the catalog's drawings and by what the neighbors leave.
"""
import math

from mathutils import Matrix, Vector

from bay import toward
from kit import Geo, box, circle, fillet, lathe, loft, revolve, size, slab, tube

ST, BARE, ZINC, RUB, ALU = 'steel-bare', 'iron-machined', 'steel-zinc-plated', 'rubber', 'aluminum-machined'

SHELL = size(1.5, 'guessed', 'how thick the shells around the camshafts\' first bearing are')
DOWEL = size({'10x22': (10, 22), '8x18': (8, 18), '6x14': (6, 14), '4x12': (4, 12), '8x12.5': (8, 12.5)}, 'published', 'the catalog\'s notes')


def peg(d, long, place, hole=0.0):
    """A dowel: its middle at `place`, along its z."""
    r, a, c = d / 2, long / 2, min(0.5, d * 0.08)
    if hole:
        return revolve(Geo(), ST, [(hole / 2, -a), (r - c, -a), (r, c - a), (r, a - c), (r - c, a), (hole / 2, a)], place, 24)
    return revolve(Geo(), ST, [(0, -a), (r - c, -a), (r, c - a), (r, a - c), (r - c, a), (0, a)], place, 24)


def o_ring(place, inner, thick, mat=RUB):
    """An O-ring on z = 0 of `place`."""
    r, t = inner / 2 + thick / 2, thick / 2
    return revolve(Geo(), mat, [(r + t * math.cos(a), t * math.sin(a)) for a in [2 * math.pi * k / 12 for k in range(12)]], place, 36)


def screw(d, long, wrench, flange, place, socket=False):
    """A bolt along `place`'s z, 0 where it presses."""
    if not socket:
        from kit import fastener
        return fastener(Geo(), place, wrench, d * 0.72, d, long, flange)
    geo = revolve(Geo(), ZINC, [(0, -long), (d / 2 - 0.6, -long), (d / 2, 0.6 - long), (d / 2, 0), (flange / 2, 0), (flange / 2, d * 0.9), (flange / 2 - 0.6, d), (wrench / 2, d), (wrench / 2, d * 0.4), (0, d * 0.4)], place, 24)
    return geo


# ---------------------------------------------------------------- What repeats


def guide(L):
    """Drawn on the valve's face, z up the stem: the bush that the stem slides in, pressed into the head."""
    s = L['stem'] / 2 - 0.04
    return revolve(Geo(), BARE, [(s, 34), (4.6, 34), (5.0, 35), (5.0, 73), (4.6, 74), (s, 74)], Matrix.Identity(4), 32)


def seat(head):
    r = head / 2
    return revolve(Geo(), ST, [(r - 0.02, -0.5), (r + 1.6, -0.5), (r + 1.6, 7), (r - 2.45, 7), (r - 2.45, 3.42), (r - 0.02, 1.0)], Matrix.Identity(4), 48)


def retainer(top, wide):
    return revolve(Geo(), ST, [(4.6, top - 5), (7, top - 5), (7.4, top - 0.2), (wide / 2, top), (wide / 2, top + 1.6), (8.6, top + 2.6), (5.6, top + 3.6)], Matrix.Identity(4), 40)


def rod_bush(far, w):
    """Around the crank pin's middle, as the rod is drawn: x up the rod."""
    o = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))) @ Matrix.Translation((far, 0, 0))
    return revolve(Geo(), 'copper', [(10.01, -w + 0.7), (11.3, -w + 0.7), (11.3, w - 0.7), (10.01, w - 0.7)], o, 48)


def rod_bolts(bolt, turn, shift):
    geo = Geo()
    o = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    for s in (1, -1):
        bolt(geo, o @ shift(-14, s * 29.6, 0) @ turn(-90, 'Y'), 7, 38, 9, 11)
    return geo


def pin_rings(long):
    """Two wire rings, one beyond each end of the piston's pin, open at the bottom where a tool gets in."""
    geo = Geo()
    for s in (1, -1):
        x = s * (long / 2 + 1.0)
        pts = [(x, 9.7 * math.cos(math.radians(a)), 9.7 * math.sin(math.radians(a))) for a in range(-155, 156, 10)]
        tube(geo, ST, pts, 0.8, 2, 8)
    return geo


# ---------------------------------------------------------------- One by one

JET = size({'x': -17, 'z': -52}, 'measured', 'the block from below in the drawing 119268, ± 5: beside each cylinder, to the rear')
CRANK_SENSOR = size({'tip': (-77, -357, -28.5), 'way': (0, 0.581, -0.814), 'out': 86}, 'guessed', 'it looks at the toothed plate from behind and above, between the slipper and the oil way')
INJECTOR = size({'top': (-42.5, 160.5), 'way': (0.82, 0.57), 'long': 80}, 'measured', 'the rail in the photo of this car\'s bay gives the top, and the port the lower end')
COVERS = size({'starter': (-360, 148), 'under': (-505, 14)}, 'guessed', 'at the flange, where the drawing 119267D points')


def injector_at(s, x=0.0):
    """A place on an injector's axis, `s` mm below its upper end, in the engine's axes."""
    (y, z), (a, b) = INJECTOR['top'], INJECTOR['way']
    n = math.hypot(a, b)
    return Vector((x, y - a / n * s, z - b / n * s))


def bores(B):
    """For the cylinder head: a boss for each injector, and its stepped hole into the intake port."""
    way = Vector((0, *INJECTOR['way'])).normalized()
    boss, holes = [], []
    for x in B.CYL:
        place = toward(injector_at(0, x), -way)
        boss.append(B.solid(13, 55, 79, place, None, 28))
        holes += [B.solid(8.2, 40, 71.5, place, None, 32), B.solid(5.6, 60, 88, place, None, 24)]
    return boss, holes


def jet(x, B):
    """A small block on the crankcase's ceiling with a bent pipe that points up beside the rod, at the underside of the piston."""
    geo, y, z = Geo(), -292.5, JET['z']
    x0 = x + JET['x']
    down = toward((x0, y, z), (0, -1, 0), (1, 0, 0))
    slab(geo, BARE, fillet([Vector(p) for p in ((-15, -7), (9, -7), (9, 7), (-15, 7))], 5, 3), 7, down, [circle(-8, 0, 3.2, 14)], 0.5)
    revolve(geo, BARE, [(0, 6), (5, 6), (5, 12), (3.6, 13.4), (0, 13.4)], down @ Matrix.Translation((3, 0, 0)), 20)  # the ball's room
    tube(geo, ST, [(x0 + 3, y - 9, z + 4), (x0 + 8, y - 11, z + 12), (x0 + 13, y - 9, z + 20), (x0 + 15.5, y - 2, z + 24), (x0 + 16, y + 5, z + 25)], 1.6, 3, 10)
    return geo, toward((x0 - 8, y - 7, z), (0, -1, 0), (1, 0, 0))


def relief(B):
    """The oil pump's relief valve: a bore in the pump, straight down and a bit to the front, with piston, spring, and plug in a row."""
    y, z = B.PUMP_AT
    way = Vector((0, -0.9, 0.436)).normalized()
    return toward(Vector((-37, y, z)), way, (1, 0, 0))


def around(B, m):
    """All single parts, below the node `m`."""
    still, moves, S, up, L = B.still, B.moves, B.S, B.up, B.L
    out = lambda x=0.0, y=0.0, z=0.0: [x, y, z]
    I, T = Matrix.Identity(4), Matrix.Translation
    MAINS, DECK, CY, CZ, REAR, FRONT = B.MAINS, B.DECK, B.CY, B.CZ, B.REAR, B.FRONT

    # Shells of the camshafts' first bearing, which carry the pull of the chain.
    j = B.JOURNAL['first'] / 2
    for tag, start in (('upper', -90), ('lower', 90)):
        for name, (y, z) in B.train.CAMS.items():
            geo = revolve(Geo(), ALU, [(j + 0.03, -11.5), (j + 0.03 + SHELL, -11.5), (j + 0.03 + SHELL, 11.5), (j + 0.03, 11.5)], S(y, z, B.FIRST), 28, start + 0.5, start + 179.5)
            still(f'camshaft-bearing-{tag}-{name}', m, (B.FIRST, y, z), geo, out=out(-0.05, 1.27 if tag == 'upper' else 1.1))
    # Half rings beside the middle main bearing: the crank can't wander along its axis.
    geo = Geo()
    for s in (1, -1):
        a, b = sorted((MAINS[2] + s * 8.6, MAINS[2] + s * 10.7))
        revolve(geo, ALU, [(26.4, a), (33, a), (33, b), (26.4, b)], S(CY, CZ), 28, -86, 86)
    still('crank-thrust-washers', m, (MAINS[2], CY + 28, CZ), geo, out=out(0, -0.06))
    geo = Geo()
    for a, b in ((-96, -81.6), (-77, -66)):
        revolve(geo, ST, [(0, -2), (7.2, -2), (7.2, 2), (0, 2)], toward(((a + b) / 2, CY + 14.6, CZ), (0, 0, 1), (1, 0, 0)) @ Matrix.Diagonal(((b - a) / 14.4, 0.47, 1, 1)), 32)
    still('crank-keys', 'crankshaft', (-81, CY + 14.6, CZ), geo, out=out(-0.05, 0.05))
    a = math.radians(45)
    still('flywheel-pin', 'crankshaft', (330, CY, CZ), peg(*DOWEL['8x18'], S(CY, CZ) @ T((29.5 * math.cos(a - 0.39 + 0.39), 29.5 * math.sin(a), 327))), out=out(0.05))

    # Dowels: each sits half in one casting and half in the other.
    still('head-dowels', m, (MAINS[2], DECK, -32), _all(revolve(Geo(), ST, [(5.35, -6), (6.4, -6), (6.4, 6), (5.35, 6)], up(x, DECK, B.BORES - 50), 32) for x in (MAINS[0], MAINS[4])), out=out(0, 0.36))
    still('transaxle-dowels', m, (REAR, -300, 20), _all(peg(*DOWEL['10x22'], S(y, z, REAR)) for y, z in ((-302, 140), (-273, -100))), out=out(0.1))
    still('timing-cover-dowels', m, (FRONT, -190, 0), _all(peg(*DOWEL['4x12'], S(y, z, FRONT)) for y, z in ((-148, -86.4), (-187, 101.5))), out=out(-0.2))
    still('timing-cover-dowel-low', m, (FRONT, -262, 118), peg(*DOWEL['4x12'], S(-261, 112, FRONT)), out=out(-0.2))
    still('crankcase-dowels', m, (130, -393, 10), _all(peg(*DOWEL['8x18'], up(x, -393, z)) for x, z in ((-53, 105), (309, -86))), out=out(0, -0.5))
    still('chain-slipper-pin', m, (-93, *B.slipper()[1]), peg(10, 26, S(*B.slipper()[1], -93)), out=out(-0.28))
    still('camshaft-housing-pins', m, (150, 0, 0), _all(peg(*DOWEL['6x14'], up(x, -0.2, z)) for x, z in ((322, 118), (322, -100))), out=out(0, 1.1))
    c = B.train.CAMS
    r = j + SHELL
    still('camshaft-cap-dowels', m, (B.FIRST, -24, 18), _all(peg(*DOWEL['8x12.5'], up(B.FIRST, y, z), 7.2) for y, z in ((c['exhaust'][0], c['exhaust'][1] - r - 8.5), (c['intake'][0], c['intake'][1] + r + 8.5))), out=out(0, 1.2))
    still('camshaft-housing-dowel', m, (FRONT + 5, B.SPLIT_Y, 122), revolve(Geo(), ST, [(4.4, -7), (6, -7), (6, 7), (6.8, 7.4), (6.8, 8.4), (4.4, 8.4)], up(FRONT + 5, B.SPLIT_Y, 122), 28), out=out(0, 0.75))

    # The caps' inner bolts, whose heads show between the camshafts.
    for k, (x, y, z, r) in enumerate(B.INNER_CAP_BOLTS, 1):
        moves(f'camshaft-cap-bolt-{k}', m, (x, y, z), screw(7, 34, 10, 14, up()), 'camshaft-cap-bolt', out=out(0, 1.5))
    # Between the first cap and the head cover, where oil goes to the valve for the camshaft's timing.
    y0 = B.cap_top()
    flat = [Vector((11 * math.cos(t) * (1 + 0.28 * math.cos(3 * t)), 11 * math.sin(t) * (1 + 0.28 * math.cos(3 * t)))) for t in [2 * math.pi * k / 60 for k in range(60)]]
    still('camshaft-cap-gasket', m, (B.FIRST, y0, 18), slab(Geo(), RUB, flat, 1.6, up(B.FIRST, y0, 18), [circle(6.4 * math.cos(t), 6.4 * math.sin(t), 2.4, 14) for t in (0, 2.094, 4.189)], 0.4), out=out(0, 1.4))
    x, z = B.FIRST, 18
    sieve = revolve(Geo(), 'plastic-black', [(0, -36), (4.4, -36), (5, -35), (5, -33), (4.2, -32.6), (4.2, -12), (5, -11.6), (5, -6), (4, -5), (0, -5)], up(x, y0 - 14, z), 24)
    for k in range(7):
        revolve(sieve, 'steel-bare', [(4.15, -31 + 2.8 * k), (4.6, -31 + 2.8 * k), (4.6, -29.6 + 2.8 * k), (4.15, -29.6 + 2.8 * k)], up(x, y0 - 14, z), 24)
    still('timing-valve-filter', m, (x, y0 - 30, z), sieve, out=out(0, 1.15))

    geo = Geo()
    for x, z in B.HEAD_BOLTS:
        B.ring(geo, ST, 5.6, 10, 0, 2, up(x, -96, z), 24)
    still('cylinder-head-bolt-washers', m, (MAINS[2], -95, B.BORES), geo, out=out(0, 0.78))
    # The plug over the head's water room, in the floor between two spark plugs.
    spot = (131.25, -104, 4)
    geo = revolve(Geo(), ZINC, [(0, -6.6), (9.4, -6.6), (10, -6), (10, 1.5), (14, 1.5), (14, 6), (13, 7), (6, 7), (6, 2), (0, 2)], up(*spot), 32)
    on = up(*spot)
    moves('head-water-plug', m, spot, geo, out=out(0, 0.7))
    still('head-water-plug-gasket', m, spot, revolve(Geo(), ALU, [(10.1, 0), (13.6, 0), (13.6, 1.5), (10.1, 1.5)], on, 32), out=out(0, 0.66))

    # The block's rear side: two plugs, by the drawing 119268.
    for k, (x, y, z, d) in enumerate(((-26, -291, -97, 13), (1, -248, -54.5, 13)), 1):
        place = toward((x, y, z), (0, 0, -1), (1, 0, 0))
        geo = revolve(Geo(), 'copper', [(0, -11), (d / 2 - 1, -11), (d / 2, 0), (d / 2 + 0.6, 0.5), (0, 0.5)], place, 28)
        lathe(geo, 'copper', [(8.1, 0.4), (8.1, 6.4), (7.2, 7.4)], place, 6)
        moves(f'block-plug-{k}', m, (x, y, z), geo, out=out(0, 0, -0.12))
    # Between block and timing cover: the oil's way to the bearings.
    still('oil-way-ring', m, (FRONT, *B.GALLERY), o_ring(S(*B.GALLERY, FRONT), 12.4, 3.6), out=out(-0.12))

    # The crank's sensor.
    tip, way = Vector(CRANK_SENSOR['tip']), Vector(CRANK_SENSOR['way']).normalized()
    far, place = CRANK_SENSOR['out'], toward(tip, way, (-1, 0, 0))
    geo = revolve(Geo(), ST, [(0, 0), (7.4, 0), (8, 0.6), (8, 19), (0, 19)], place, 28)
    revolve(geo, 'plastic-black', [(0, 19), (7.2, 19), (7.2, far - 14), (7.6, far - 13), (7.6, far - 10.5), (6.6, far - 10), (6.6, far - 7.4), (7.6, far - 7), (7.6, far - 5), (6.6, far - 4.6), (6.6, far - 2), (8.4, far - 1.6), (8.4, far + 8), (0, far + 8)], place, 28)
    geo.put(o_ring(place @ T((0, 0, far - 8.7)), 13.2, 1.9), I)
    slab(geo, 'plastic-black', fillet([Vector(p) for p in ((-10, -9), (27, -7), (27, 7), (-10, 9))], 6, 3), 6, place @ T((0, 0, far)), [circle(19, 0, 3.4, 16)], 0.6)
    slab(geo, 'plastic-black', fillet([Vector(p) for p in ((-8, -10), (8, -10), (8, 10), (-8, 10))], 3, 2), 24, place @ T((0, 0, far + 6)), [fillet([Vector(p) for p in ((-6, -8), (6, -8), (6, 8), (-6, 8))], 2, 2)], 0.6)
    geo.details.update(['plug', 'seal'])
    still('crank-position-sensor', m, tuple(tip), geo, out=out(0, 0.06, -0.1))
    # The camshaft's, over the toothed end of the intake one.
    (y, z), x = c['intake'], B.CAPS[3] + 13.5
    top, place = 23.5, up(x, y + 20.9, z)
    geo = revolve(Geo(), 'plastic-black', [(0, 0), (6.4, 0), (7, 0.6), (7, 8), (8.6, 9), (8.6, top - 10), (7.6, top - 9.6), (7.6, top - 7), (8.8, top - 6.6), (8.8, top + 8), (0, top + 8)], place, 28)
    geo.put(o_ring(place @ T((0, 0, top - 8.3)), 15.2, 1.9), I)
    slab(geo, 'plastic-black', fillet([Vector(p) for p in ((-26, -7), (10, -9), (10, 9), (-26, 7))], 6, 3), 6, place @ T((0, 0, top)), [circle(-19, 0, 3.4, 16)], 0.6)
    slab(geo, 'plastic-black', fillet([Vector(p) for p in ((-8, -10), (8, -10), (8, 10), (-8, 10))], 3, 2), 23, place @ T((0, 0, top + 6)), [fillet([Vector(p) for p in ((-6, -8), (6, -8), (6, 8), (-6, 8))], 2, 2)], 0.6)
    geo.details.update(['plug', 'seal'])
    still('cam-position-sensor', m, (x, y + 21, z), geo, out=out(0, 1.6))

    # Oil jets under the pistons, one per cylinder, each with a screw of its own.
    for k, x in enumerate(B.CYL, 1):
        geo, hole = jet(x, B)
        still(f'oil-jet-{k}', m, (x + JET['x'], -292, JET['z']), geo, out=out(0, -0.18, -0.03))
        moves(f'oil-jet-bolt-{k}', m, tuple(hole.translation), screw(6, 16, 5, 10, _bare(hole), True), 'oil-jet-bolt', out=out(0, -0.24, -0.03))

    # The relief valve in the oil pump.
    place = relief(B)
    still('oil-pump-relief-valve', m, tuple(place @ Vector((0, 0, 43))), revolve(Geo(), ST, [(0, 35), (4.8, 35), (6.05, 36), (6.05, 39), (5.4, 39.4), (5.4, 40.6), (6.05, 41), (6.05, 53), (4.6, 53), (4.6, 38), (0, 38)], place, 28), out=out(0, -0.56, 0.03))
    turns, a, b = 9, 39, 67
    coil = [place @ Vector((3.7 * math.cos(t), 3.7 * math.sin(t), a + (b - a) * t / (2 * math.pi * turns))) for t in [2 * math.pi * turns * k / (turns * 12) for k in range(turns * 12 + 1)]]
    still('oil-pump-relief-spring', m, tuple(place @ Vector((0, 0, 53))), tube(Geo(), ST, coil, 0.7, 2, 6), out=out(0, -0.6, 0.05))
    geo = revolve(Geo(), ST, [(0, 71), (4.6, 71), (4.6, 67), (3, 67), (3, 60), (5.9, 60), (6.9, 61), (6.9, 71.4), (10.5, 71.4), (10.5, 73), (0, 73)], place, 32)
    lathe(geo, ST, [(9.8, 72.8), (9.8, 77.5), (8.6, 78.6)], place, 6)
    still('oil-pump-relief-plug', m, tuple(place @ Vector((0, 0, 72))), geo, out=out(0, -0.64, 0.07))

    # The lower pan hangs on ten bolts and two studs.
    line = B.rim_inside(9.5)
    whole = [(p, q, (q - p).length) for p, q in zip(line, line[1:] + line[:1])]
    total, spots, gone, k = sum(d for *_, d in whole), [], 0.0, 0
    for p, q, d in whole:
        while k < 12 and total * (k + 0.5) / 12 <= gone + d:
            spots.append(p.lerp(q, (total * (k + 0.5) / 12 - gone) / d))
            k += 1
        gone += d
    y = B.SUMP - 1.9
    down = lambda p: up(p.x, y, -p.y) @ Matrix.Rotation(math.pi, 4, 'X')
    studs = [spots[2], spots[8]]
    for k, p in enumerate((p for p in spots if p not in studs), 1):
        moves(f'oil-pan-bolt-{k}', m, (p.x, y, -p.y), screw(6, 16, 10, 14, _bare(down(p))), 'oil-pan-bolt', out=out(0, -0.86))
    still('oil-pan-studs', m, (studs[0].x, y, -studs[0].y), _all(revolve(Geo(), ZINC, [(0, -12), (2.4, -12), (3, -11.4), (3, 11.4), (2.4, 12), (0, 12)], down(p), 16) for p in studs), out=out(0, -0.68))
    for k, p in enumerate(studs, 1):
        nut = revolve(Geo(), ZINC, [(3.05, 0), (7, 0), (7, 0.8), (5.4, 1.8), (3.05, 1.8)], _bare(down(p)), 24)
        slab(nut, ZINC, [Vector((5.77 * math.cos(math.radians(60 * i)), 5.77 * math.sin(math.radians(60 * i)))) for i in range(6)], 5, _bare(down(p)) @ T((0, 0, 1)), [circle(0, 0, 3.05, 16)], 0.4)
        moves(f'oil-pan-nut-{k}', m, (p.x, y, -p.y), nut, 'oil-pan-nut', out=out(0, -0.86))

    # At the flange to the transaxle: what closes the holes that the ordinary engine needs.
    y, z = COVERS['starter']
    place = S(y, z, 304.4)
    d, polar = 22, lambda q, a: Vector((q * math.cos(math.radians(a)), q * math.sin(math.radians(a))))
    outline = fillet([polar(40, 8), polar(40, 32), *[polar(d, a) for a in range(62, 159, 16)], polar(40, 188), polar(40, 212), *[polar(d, a) for a in range(242, 339, 16)]], 4, 2)
    eyes = [polar(30, 20), polar(30, 200)]
    geo = slab(Geo(), 'steel-galvanized', outline, 2, place @ T((0, 0, 3.4)), [circle(p.x, p.y, 5.2, 18) for p in eyes], 0.4)
    revolve(geo, 'steel-galvanized', [(0, 0.6), (12, 0.6), (14, 1.2), (16, 3.4), (16, 4.4), (0, 4.4)], place, 36)
    still('starter-hole-cover', m, (310, y, z), geo, out=out(-0.02, 0, 0.14))
    for k, p in enumerate(eyes, 1):
        spot = place @ Vector((p.x, p.y, 3.4))
        moves(f'starter-hole-cover-bolt-{k}', m, tuple(spot), screw(10, 14, 14, 21, S() @ Matrix.Rotation(math.pi, 4, 'X')), 'starter-hole-cover-bolt', out=out(-0.08, 0, 0.14))
    y, z = COVERS['under']
    o = S(y, z, 306)
    frame_ = [Vector(p) for p in ((-17, -34), (17, -34), (17, 34), (-17, 34))]
    geo = slab(Geo(), RUB, fillet(frame_, 7, 3), 7.6, o, [fillet(kit_shrink(frame_, 6), 4, 3)], 1.2)
    slab(geo, RUB, fillet(kit_shrink(frame_, 5), 5, 3), 2.4, o @ T((0, 0, 4.6)), (), 0.3)
    box(tab := Geo(), RUB, -4, 4, -11, 11, -4, 5, 1)
    geo.put(tab, o)
    still('flywheel-housing-under-cover', m, (310, y, z), geo, out=out(0, -0.7))
    arc = lambda r, a, b: [Vector((r * math.cos(math.radians(a + (b - a) * k / 12)), r * math.sin(math.radians(a + (b - a) * k / 12)))) for k in range(13)]
    o = S(CY, CZ, 306.8)
    geo = slab(Geo(), 'plastic-black', arc(141, 37, 51) + arc(155, 51, 37), 4.8, o, (), 0.6)
    slab(geo, 'plastic-black', arc(153, 37, 51) + arc(156, 51, 37), 10, o @ T((0, 0, -6)), (), 0.6)
    for a in (39.5, 48.5):
        p = arc(148, a, a)[0]
        box(tab := Geo(), 'plastic-black', p.x - 4, p.x + 4, p.y - 4, p.y + 4, -7, 1, 1)
        geo.put(tab, o)
    geo.details.update(['clips'])
    still('flywheel-housing-side-cover', m, (309, CY + 105, CZ + 103), geo, out=out(0.02, 0.05, 0.12))


def kit_shrink(points, by):
    from kit import shrink
    return shrink(points, by)


def _bare(place):
    """Only the way it looks: equal pieces share a mesh that's drawn around 0."""
    return place.to_3x3().to_4x4()


def _all(geos):
    whole = Geo()
    for one in geos:
        whole.put(one, Matrix.Identity(4))
    return whole


MEANT = [
    ('cylinder-head-bolt-washers', ''), ('cam-position-sensor', 'camshaft-housing'),
    ('head-dowels', 'cylinder-block'), ('head-dowels', 'cylinder-head$'), ('head-dowels', 'head-gasket'), ('transaxle-dowels', 'cylinder-block'), ('transaxle-dowels', 'transaxle-housing'),
    ('timing-cover-dowel', 'cylinder-block'), ('timing-cover-dowel', 'cylinder-head$'), ('timing-cover-dowel', 'timing-cover$'), ('crankcase-dowels', 'cylinder-block'), ('crankcase-dowels', 'crankcase-lower'),
    ('chain-slipper-pin', 'chain-slipper$'), ('chain-slipper-pin', 'timing-cover$'), ('camshaft-housing-pins', 'camshaft-housing$'), ('camshaft-housing-pins', 'head-cover$'), ('camshaft-housing-dowel', 'camshaft-housing$'), ('camshaft-housing-dowel', 'cylinder-head$'),
    ('camshaft-cap-dowels', 'camshaft-housing$'), ('camshaft-cap-dowels', 'camshaft-cap-1'), ('flywheel-pin', 'flywheel$'), ('flywheel-pin', 'look-crankshaft'),
    ('valve-intake-seat-', 'cylinder-head$'), ('valve-exhaust-seat-', 'cylinder-head$'), ('valve-intake-guide-', 'cylinder-head$'), ('valve-exhaust-guide-', 'cylinder-head$'),
    ('valve-intake-seat-', 'look-valve-intake-'), ('valve-exhaust-seat-', 'look-valve-exhaust-'),
    ('piston-pin-rings-', 'look-piston-'), ('connecting-rod-bolts-', 'connecting-rod-cap-'), ('connecting-rod-bolts-', 'look-connecting-rod-'), ('connecting-rod-bush-', 'look-connecting-rod-'),
    ('camshaft-bearing-', ''), ('crank-thrust-washers', 'cylinder-block'), ('crank-keys', 'look-crankshaft'), ('crank-keys', 'crank-sprocket'), ('crank-keys', 'oil-pump-drive-gear'), ('crank-keys', 'crank-pulley'), ('crank-keys', 'crank-sensor-plate'),
    ('look-camshaft-cap-bolt-', 'camshaft-cap-'), ('look-camshaft-cap-bolt-', 'camshaft-housing'), ('timing-valve-filter', 'camshaft-cap-1'), ('camshaft-cap-gasket', 'camshaft-cap-1'),
    ('look-head-water-plug', 'cylinder-head$'), ('look-head-water-plug', 'head-water-plug-gasket'), ('look-block-plug-', 'cylinder-block'), ('oil-way-ring', 'cylinder-block'), ('oil-way-ring', 'timing-cover$'),
    ('crank-position-sensor', 'timing-cover$'), ('oil-jet-', 'cylinder-block'), ('look-oil-jet-bolt-', 'oil-jet-'), ('look-oil-jet-bolt-', 'cylinder-block'),
    ('oil-pump-relief-', 'oil-pump-relief-'), ('oil-pump-relief-', 'oil-pump$'), ('look-oil-pan-bolt-', 'oil-pan$'), ('look-oil-pan-bolt-', 'crankcase-lower'), ('oil-pan-studs', 'oil-pan$'), ('oil-pan-studs', 'crankcase-lower'), ('look-oil-pan-nut-', 'oil-pan'),
    ('look-starter-hole-cover-bolt-', 'cylinder-block'), ('look-starter-hole-cover-bolt-', 'starter-hole-cover$'),
]
