"""
The transaxle's small parts: the parking lock's linkage with its motor, strainer, magnet, oil separator, shims, rings, plugs, and what holds it to
the engine. build.py calls `add`. `B` is build.py itself.

In the transaxle's own frame: x up and y to the front from the input shaft, z to the car's left from the engine's face. Rings and shims have their
sizes from the catalog's notes or numbers. The rest is by the catalog's drawings 390521A and 390218H, and by the room that the case leaves.
"""
import math

from mathutils import Matrix, Vector

from kit import Geo, circle, fillet, frame, lathe, revolve, size, slab, tube

ST, ZINC, RUB, ALU, SHEET, BLACK = 'steel-bare', 'steel-zinc-plated', 'rubber', 'aluminum-machined', 'steel-galvanized', 'plastic-black'
T_ = Matrix.Translation

SHAFT = size((-79, 252), 'measured', 'the shift shaft runs to the front, into the middle of its motor: photos.mjs, ± 5')
CASE_AT = size(143, 'measured', 'the case\'s front face, where that shaft comes out: the same, ± 4')
FOOT = size(168, 'measured', 'how far in front of the input shaft the motor\'s feet stand: the same, ± 7')
MOTOR_BOLTS = size([(-48, 219), (-73, 297), (-128, 232)], 'measured', 'the same, ± 5: up from the input shaft, and to the left of the engine')


def motor_frame(x, z):
    """In the transaxle's own axes: on the case's face at a height and a place along the shafts, z to the front."""
    return T_((x, CASE_AT - 1, z)) @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))


ENGINE_BOLTS = size([(155, 43), (140, -113), (19, -158), (-108, -110), (-146, -56), (-156, 26), (-126, 93)], 'measured', 'the drawing 390218H, laid on the plate that somebody bolted there (docs/measurements/transaxle.md), ± 3')
TANK_TOP = size(180.8, 'measured', 'the case\'s flat top as it\'s drawn')
SHIM = size({'counter': 2.0, 'final': 2.05, 'sun': 3.88}, 'published', 'the catalog\'s notes: one of a row of thicknesses that\'s chosen when it\'s put together')


def add(B, top):
    at, shaft, turning, node, ring, STEEL = B.at, B.shaft, B.turning, B.node, B.ring, B.STEEL
    out = lambda x=0.0, y=0.0, z=0.0: [x, y, z]
    # A frame that looks to the front at a place: its x up, its y to the car's right, its z to the front.
    ahead = lambda x, y, z: at(x, y, z) @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
    # Looks to the rear: its x up, its y to the car's right.
    behind = lambda x, y, z: at(x, y, z) @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    # Looks up and down.
    up = lambda x, y, z: at(x, y, z) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    down = lambda x, y, z: up(x, y, z) @ Matrix.Rotation(math.pi, 4, 'X')

    # ------------------------------------------------ To the engine
    for k, (x, y) in enumerate(ENGINE_BOLTS, 1):
        name, place = f'transaxle-engine-bolt-{k}', at(x, y, -16.9)
        turning_bolt(B, name, top, place, (0, 1, 0), 'bolt-9161261045', out(-0.14))

    # ------------------------------------------------ Plugs, gaskets, breather
    def plug(name, place, gasket, way, d=18, head=13.5):
        geo = revolve(Geo(), ZINC, [(0, -12), (d / 2 - 1, -12), (d / 2, -11), (d / 2, 2), (head, 2), (head, 6), (head - 1.2, 7.4), (6.2, 7.4), (6.2, 1), (0, 1)], place, 32)
        lathe(geo, ZINC, [(6.6, 7.2), (6.6, 7.4)], place, 6)
        turned(B, name, top, place, geo, way)
        node(gasket, top, place.translation, revolve(Geo(), ALU, [(9, -1.4), (12, -1.4), (12, 2), (9, 2)], place, 32), out=[v * 0.6 for v in way])

    fin = B.FINAL
    plug('transaxle-drain-plug', down(fin.x - 122.2, fin.y + 6, 160), 'transaxle-drain-gasket', out(0, -0.09))
    # Beside the drive shaft's seal, on the side that meets the engine: photos of two used ones show it there, and so does the drawing 390218H.
    plug('transaxle-filler-plug', at(fin.x - 2, fin.y - 57, 25) @ Matrix.Rotation(math.pi, 4, 'X'), 'transaxle-filler-gasket', out(-0.09))
    plug('transaxle-top-plug', up(181.6, 34, 208), 'transaxle-top-gasket', out(0, 0.09))
    spot = B.LOWER['plug'][0], B.LOWER['at'] - 12, B.LOWER['plug'][1]
    from bay import part, toward
    part('transaxle-coolant-drain-gasket', top, spot, revolve(Geo(), ALU, [(9.2, 0), (12, 0), (12, 2), (9.2, 2)], toward(spot, (0, -1, 0)), 32), out=out(0, -0.05))
    place = up(180.4, 10, 143)
    geo = revolve(Geo(), ZINC, [(1.6, -8), (4, -8), (4, 0), (6.4, 0), (6.4, 3), (4, 3.4), (4, 14), (1.6, 14)], place, 24)
    revolve(geo, BLACK, [(4.6, 9), (8, 9), (8, 19), (6.6, 20.4), (0, 20.4), (0, 18.6), (6, 18.6), (6, 12), (4.6, 12)], place, 24)
    node('transaxle-breather', top, place.translation, geo, out=out(0, 0.08))

    # ------------------------------------------------ Oil
    geo = Geo()
    slab(geo, 'iron-cast', fillet([Vector(p) for p in ((-24, -9), (24, -9), (24, 9), (-24, 9))], 3, 2), 5, up(fin.x - 129, -95, 172), (), 0.6)
    for k in range(4):
        slab(geo, 'iron-cast', [Vector((-20 + 11 * k, -8)), Vector((-15 + 11 * k, -8)), Vector((-15 + 11 * k, 8)), Vector((-20 + 11 * k, 8))], 1.2, up(fin.x - 124.2, -95, 172), (), 0.2)
    node('transaxle-magnet', top, at(fin.x - 126.6, -95, 172).translation, geo, out=out(0, -0.25))
    x0, y0 = fin.x - 107.6, 24
    geo = slab(Geo(), BLACK, fillet([Vector(p) for p in ((-26, -17), (26, -17), (26, 17), (-26, 17))], 6, 3), 15, up(x0, y0, 162), (), 2)
    slab(geo, SHEET, fillet([Vector(p) for p in ((-22, -13), (22, -13), (22, 13), (-22, 13))], 4, 2), 0.8, up(x0 - 0.9, y0, 162), [circle(-15 + 7.5 * k, -8 + 8 * j, 2.6, 12) for k in range(5) for j in range(3)], 0.1)
    revolve(geo, BLACK, [(5.4, 176), (8, 176), (8, 189), (7, 190), (7, 192.2), (8, 192.4), (8, 195), (5.4, 195)], at(x0 + 8, y0 - 8, 0), 28)
    slab(geo, BLACK, fillet([Vector(p) for p in ((22, -8), (42, -7), (42, 7), (22, 8))], 5, 3), 4, up(x0 + 3, y0, 162), [circle(34, 0, 4.4, 14)], 0.5)
    geo.details.update(['molding'])
    node('transaxle-strainer', top, at(x0, y0, 162).translation, geo, out=out(-0.05, -0.2))
    node('transaxle-strainer-ring', 'transaxle-strainer', at(x0 + 8, y0 - 8, 191).translation, o_ring(at(x0 + 8, y0 - 8, 191.1), 14, 2.4), out=out(0.03))
    a, b, r = 72, 132, 111.6
    arc = lambda q, s, e: [Vector((q * math.cos(math.radians(s + (e - s) * k / 14)), q * math.sin(math.radians(s + (e - s) * k / 14)))) for k in range(15)]
    geo = slab(Geo(), SHEET, arc(r, a, b) + arc(r + 1.8, b, a), 40, shaft(fin, 143), (), 0.2)
    for s in (a + 5, b - 5):
        c, d = math.cos(math.radians(s)), math.sin(math.radians(s))
        slab(geo, SHEET, [Vector((q * c - w * d, q * d + w * c)) for q, w in ((r - 14, -8), (r + 1.4, -8), (r + 1.4, 8), (r - 14, 8))], 1.6, shaft(fin, 182.4), [circle((r - 7) * c, (r - 7) * d, 4.4, 14)] , 0.2)
    geo.details.update(['pressing'])
    node('transaxle-oil-separator', top, shaft(fin, 163).translation, geo, out=out(0.1, -0.02))

    # The oil pump's cover: its seal, and the plug that closes the hole for a pressure gauge.
    r = B.pump_rotors()[2]
    node('oil-pump-cover-seal', top, at(0, 0, 379).translation, o_ring(at(0, 0, 379), 2 * r + 7, 2.2), out=out(0.5))
    place = at(-46, -8, 396)
    geo = revolve(Geo(), ZINC, [(0, -11), (3.2, -11), (4, -10), (4, 0), (7.6, 0), (7.6, 1.4), (0, 1.4)], place, 24)
    lathe(geo, ZINC, [(6.4, 1.2), (6.4, 6.4), (5.6, 7.2)], place, 6)
    turned(B, 'oil-pump-cover-plug', top, place, geo, out(0.64))
    node('oil-pump-cover-plug-ring', top, place.translation, o_ring(place @ T_((0, 0, -1)), 6.2, 1.9), out=out(0.6))

    # ------------------------------------------------ Rings and shims
    node('generator-shaft-ring', 'power-split-sun', at(0, 0, 149).translation, snap(at(), 16.3, 20.6, 147.2, 147.2 + SHIM['sun'], 40), out=out(-0.03))
    node('motor-shaft-ring', 'motor-sun', at(0, 0, 377).translation, snap(at(), 19.2, 22.4, 376.4, 378, 60), out=out(0.06))
    node('sun-thrust-race', 'power-split-sun', at(0, 0, 178.8).translation, ring(Geo(), STEEL, 13.4, 20, 178.15, 179.35, at(), 48, 0.2), out=out(0.02))
    z = B.BEARINGS['counter'][0] - 8.6
    node('counter-gear-shim', top, shaft(B.COUNTER, z).translation, ring(Geo(), STEEL, 28, 37, z - SHIM['counter'], z, shaft(B.COUNTER), 64, 0.2), out=out(-0.2, 0.1))
    z = B.BEARINGS['final'][0] - 8.1
    node('differential-shim', top, shaft(fin, z).translation, ring(Geo(), STEEL, 33.5, 42.6, z - SHIM['final'], z, shaft(fin), 64, 0.2), out=out(-0.36, -0.06))

    # ------------------------------------------------ The parking lock: motor, shaft, lever, rod with its cone, and what guides them
    x, z = SHAFT
    axis = ahead(x, 0, z)  # its z to the front, so heights along it are y
    geo = revolve(Geo(), ST, [(0, 121), (4.6, 121), (5, 121.4), (5, 176), (0, 176)], axis, 24)
    lathe(geo, ST, [(4.6, 176), (4.6, 186)], axis, 6)
    # The lever: long upward and downward, with two notches above for `P` and all else.
    side = [(-29, -6), (-8, -9), (8, -9), (13, -8), (14.6, -9), (13, -4.4), (15, 0), (13, 4.4), (14.6, 9), (13, 8), (8, 9), (-8, 9), (-29, 6)]
    slab(geo, SHEET, [Vector(p) for p in side], 3, axis @ T_((0, 0, 130)), [circle(-24, 0, 2.6, 14)], 0.3)
    turned(B, 'parking-lock-lever', top, axis @ T_((0, 0, 134)), geo, out(0, -0.1, 0.24))
    # The rod: hooked into the lever, and bent so that it runs to the car's right. Its cone slides under the pawl's edge and lifts it by 10 degrees, into the gear.
    cone = Vector((-89.5, 65.6))
    z0 = 175  # the cone's own place along the shafts
    way = [(x - 24, 135, z), (x - 24, 127, z), (x - 23.6, 119, z - 5), (x - 20, 106, z - 17), (-95, 80, z - 34), (cone.x, cone.y, z0 + 27), (cone.x, cone.y, z0 + 18), (cone.x, cone.y, z0 + 5)]
    spot = at(cone.x, cone.y, z0 + 9)
    node('parking-rod', top, spot.translation, out=out(0.06, -0.16, 0.1))
    node('look-parking-rod', 'parking-rod', spot.translation, tube(Geo(), ST, [at(*p) @ Vector((0, 0, 0)) for p in way], 1.9, 2, 10))
    lie = at(cone.x, cone.y, 0)
    node('parking-rod-sleeve', 'parking-rod', spot.translation, revolve(Geo(), ST, [(2.1, z0 + 6.4), (3.6, z0 + 6.4), (4.2, z0 + 7), (8.4, z0 + 11.4), (8.4, z0 + 13), (2.1, z0 + 13)], lie, 32), out=out(-0.03))
    # The plate that the cone runs on: so it lifts the pawl, and doesn't sink away.
    geo = slab(Geo(), SHEET, fillet([Vector(p) for p in ((-13, -11), (13, -11), (13, 16), (-13, 16))], 3, 2), 2, up(-101.2, 66, z0 + 6), (), 0.3)
    slab(geo, SHEET, [Vector(p) for p in ((-101, 56), (-94, 56), (-93, 76), (-84, 80), (-84, 93), (-98, 93), (-101, 80))], 2, at(0, 0, z0 + 20), [circle(-91, 86, 2.6, 14)], 0.3)
    node('parking-stopper', top, at(-96, 66, z0 + 10).translation, geo, out=out(-0.06, -0.16, 0.04))
    # A strip of spring steel whose roller falls into the lever's notches. Its screw is on the case's wall, toward the engine.
    strip = up(x + 20.2, 131.5, z - 8)
    geo = slab(Geo(), SHEET, [Vector(p) for p in ((-4, 3), (4, 3), (4, -18), (5, -22), (5, -33), (-5, -33), (-5, -22), (-4, -20))], 1, strip, [circle(0, -27, 2.6, 12)], 0.1)
    revolve(geo, ST, [(0, 127.6), (2.6, 127.6), (2.6, 135.4), (0, 135.4)], ahead(x + 17.4, 0, z - 8), 20)
    node('parking-detent-spring', top, at(x + 20, 131.5, z - 20).translation, geo, out=out(-0.06, 0.02, 0.2))
    # Around the pawl's pin: it holds the pawl out of the gear as long as nothing pushes.
    p = B.PAWL['spot']
    turns = [shaft(p) @ Vector((6.6 * math.cos(t), 6.6 * math.sin(t), 182 + 3.6 * t / (2 * math.pi * 3))) for t in [2 * math.pi * 3 * k / 48 for k in range(49)]]
    ends = shaft(p) @ Vector((21, -9, 182)), shaft(p) @ Vector((18, 14, 185.6))
    node('parking-pawl-spring', top, shaft(p, 184).translation, tube(Geo(), ST, [ends[0], *turns, ends[1]], 0.7, 2.5, 6), out=out(0.08, -0.1, 0.1))
    node('parking-shaft-spacer', top, (axis @ Vector((0, 0, 127))), revolve(Geo(), ST, [(5.2, 125.4), (8.6, 125.4), (8.6, 129.4), (5.2, 129.4)], axis, 28), out=out(0, -0.06, 0.28))
    hair = [axis @ Vector(q) for q in ((-13, 3.6, 124.2), (-4, 5.6, 124.2), (3, 6, 124.2), (9, 4.4, 124.2), (11, 0, 124.2), (9, -4.4, 124.2), (3, -6, 124.2), (-4, -5.6, 124.2), (-13, -3.6, 124.2))]
    node('parking-shaft-clip', top, (axis @ Vector((0, 0, 124.2))), tube(Geo(), ST, hair, 0.7, 2, 6), out=out(0, -0.04, 0.32))
    # The motor outside, with its seal, its bolts, and the caps on them.
    c = CASE_AT
    node('parking-motor-seal', top, (axis @ Vector((0, 0, c))), revolve(Geo(), RUB, [(5.05, c - 2), (8.4, c - 2), (8.4, c + 5), (5.05, c + 5)], axis, 32), out=out(0, 0, 0.12))
    low = FOOT
    # Seen from the front: up is x, the car's right is y. Three ears around a round can, and the socket on top, slanted to the left.
    eyes = [Vector((bx - x, z - bz)) for bx, bz in MOTOR_BOLTS]
    ear = lambda e: [revolve(Geo(), BLACK, [(0, 0), (12, 0), (12, 22), (10, 24), (0, 24)], T_((e.x, e.y, 0)), 24), slab(Geo(), BLACK, [Vector(p) for p in _bar(e, 9)], 20, T_((0, 0, 1)), (), 1)]
    shapes = [revolve(Geo(), BLACK, [(0, 0), (40, 0), (42, 2), (42, 24), (0, 24)], Matrix.Identity(4), 56)]
    for e in eyes:
        shapes += ear(e)
    from kit import cast
    can = cast(Geo(), BLACK, shapes, 5000, [revolve(Geo(), BLACK, [(0, -5), (9, -5), (9, 14), (0, 14)], Matrix.Identity(4), 24), *(revolve(Geo(), BLACK, [(0, -5), (3.6, -5), (3.6, 40), (0, 40)], T_((e.x, e.y, 0)), 14) for e in eyes)], 1.6, 3)
    geo = Geo().put(can, axis @ T_((0, 0, low)))
    revolve(geo, BLACK, [(0, low + 23), (40.6, low + 23), (40.6, low + 33), (39, low + 34.4), (37, low + 34.4), (37, low + 40), (33, low + 45), (12, low + 47), (11, low + 45), (0, low + 45)], axis, 64)
    for k in range(16):
        a = 2 * math.pi * k / 16
        slab(geo, BLACK, [Vector((q * math.cos(a) - w * math.sin(a), q * math.sin(a) + w * math.cos(a))) for q, w in ((37, -1), (40.2, -1), (40.2, 1), (37, 1))], 4, axis @ T_((0, 0, low + 34)), (), 0.3)
    way = Vector((math.cos(math.radians(31)), -math.sin(math.radians(31)), 0))
    from bay import toward
    socket = axis @ toward(way * 30 + Vector((0, 0, low + 29)), way, (0, 0, 1))
    slab(geo, BLACK, fillet([Vector(p) for p in ((-11, -17), (11, -17), (11, 17), (-11, 17))], 3, 2), 27, socket, [fillet([Vector(p) for p in ((-8.6, -14.6), (8.6, -14.6), (8.6, 14.6), (-8.6, 14.6))], 2, 2)], 0.6)
    for k in range(6):
        slab(geo, 'copper', [Vector(p) for p in ((-0.6, -11 + 4.4 * k), (0.6, -11 + 4.4 * k), (0.6, -9.4 + 4.4 * k), (-0.6, -9.4 + 4.4 * k))], 12, socket @ T_((0, 0, 10)), (), 0.1)
    # The steel plate under it, and the neck that its shaft comes through.
    revolve(geo, 'aluminum-cast', [(5.4, low - 4), (12, low - 4), (12, low + 4), (5.4, low + 4)], axis, 28)
    geo.details.update(['plug', 'casting', 'bosses', 'molding', 'ribs', 'seam'])
    node('parking-motor', top, (axis @ Vector((0, 0, low))), geo, out=out(0, 0, 0.18))
    for k, e in enumerate(eyes, 1):
        place = axis @ T_((e.x, e.y, low + 24.2))
        geo = revolve(Geo(), ZINC, [(0, -42), (2.6, -42), (3, -41), (3, 0), (6.8, 0), (6.8, 1), (5, 2), (5, 6), (4.4, 6.6), (0, 6.6)], place, 20)
        turned(B, f'parking-motor-bolt-{k}', top, place, geo, out(0, 0, 0.25))
        node(f'parking-motor-bolt-cap-{k}', top, place.translation, revolve(Geo(), RUB, [(5.05, 2.2), (7, 2.2), (7, 8), (6, 9), (0, 9), (0, 7), (5.05, 7)], place, 20), out=out(0, 0, 0.3))

    # ------------------------------------------------ On top: what the motors' orange cables come through
    for name, (cx, cz) in B.CABLES.items():
        place = up(TANK_TOP, cz, cx)
        node(f'{name}-cable-cap', top, place.translation, slab(Geo(), RUB, fillet([Vector(p) for p in ((-9, -20), (9, -20), (9, 20), (-9, 20))], 7, 3), 4, place @ T_((0, 0, -0.4)), (), 0.8), out=out(0, 0.05))
    # The drive motor's comes in at the rear: a flat seal around its room.
    c = B.L['motorCable']
    place = behind(c['up'], -c['rear'], c['left'])
    node('motor-cable-cap', top, place.translation, slab(Geo(), RUB, fillet([Vector(p) for p in ((-41, -27), (41, -27), (41, 27), (-41, 27))], 9, 3), 2.4, place @ T_((0, 0, -1.2)), [fillet([Vector(p) for p in ((-36, -22), (36, -22), (36, 22), (-36, 22))], 5, 3)], 0.5), out=out(0, 0, -0.05))
    m = SHEET
    place = up(181.4, -30, 176)
    geo = slab(Geo(), m, fillet([Vector(p) for p in ((-8, -30), (8, -30), (8, 24), (-8, 24))], 4, 2), 1.8, place, [circle(0, -20, 3.4, 14), circle(0, 14, 3.4, 14)], 0.3)
    slab(geo, m, fillet([Vector(p) for p in ((0, -8), (34, -6), (34, 6), (0, 8))], 3, 2), 1.8, place @ frame((0, 24, 0), (0, 0, 1), (1, 0, 0)), [circle(26, 0, 3.2, 12)], 0.3)
    geo.details.update(['pressing'])
    node('transaxle-cable-bracket-1', top, place.translation, geo, out=out(0, 0.12))
    place = up(147, 86, 214)
    geo = slab(Geo(), m, fillet([Vector(p) for p in ((-9, -14), (9, -14), (9, 30), (-9, 30))], 4, 2), 1.8, place, [circle(0, -4, 4.4, 14)], 0.3)
    slab(geo, m, fillet([Vector(p) for p in ((0, -8), (40, -6), (40, 6), (0, 8))], 3, 2), 1.8, place @ frame((0, 30, 0), (0, 0, 1), (1, 0, 0)), [circle(31, 0, 3.2, 12)], 0.3)
    geo.details.update(['pressing'])
    node('transaxle-cable-bracket-2', top, place.translation, geo, out=out(0, 0.12, 0.04))


def _bar(e, half):
    """A strip from the middle out to `e`."""
    side = Vector((-e.y, e.x)).normalized() * half
    return [-side, e - side, e + side, side]


def o_ring(place, inner, thick):
    r, t = inner / 2 + thick / 2, thick / 2
    return revolve(Geo(), RUB, [(r + t * math.cos(a), t * math.sin(a)) for a in [2 * math.pi * k / 12 for k in range(12)]], place, 48)


def snap(place, r0, r1, z0, z1, gap):
    """A ring with a gap, that springs into a groove."""
    return revolve(Geo(), ST, [(r0, z0), (r1, z0), (r1, z1), (r0, z1)], place, 48, start=gap / 2, end=360 - gap / 2)


def turned(B, name, parent, place, geo, out):
    """Something that turns around `place`'s z: below `mount-<name>`, its joint's axis is [0, 1, 0]."""
    stand = _mount(B, name, parent, place)
    B.node(name, stand, place.translation, out=_turn_out(stand, out))
    B.node(f'look-{name}', name, place.translation, geo)


def _mount(B, name, parent, place):
    import kit
    world = lambda v: Vector((-v.y, v.x, v.z))
    r = place.to_3x3()
    x, y = (r @ Vector((1, 0, 0))).normalized(), (r @ Vector((0, 0, 1))).normalized()
    wanted = Matrix((world(x), world(y.cross(x)), world(y))).transposed()
    above = kit.aimed.get(parent, Matrix.Identity(3))
    thing = B.node(f'mount-{name}', parent, place.translation)
    thing.rotation_euler = (above.transposed() @ wanted).to_euler()
    kit.aimed[f'mount-{name}'] = wanted
    return f'mount-{name}'


def _turn_out(stand, way):
    import kit
    x, y, z = kit.aimed[stand].transposed() @ Vector((way[0], -way[2], way[1]))
    return [x, z, -y]


def turning_bolt(B, name, parent, place, _, shape, out):
    """A bolt of the shared library that presses on `place` from behind: its head looks to the car's right."""
    away = place @ Matrix.Rotation(math.pi, 4, 'X')
    stand = _mount(B, name, parent, away)
    B.node(name, stand, away.translation, shape=shape, out=_turn_out(stand, out))


MEANT = [
    ('transaxle-engine-bolt-', 'transaxle-housing'), ('transaxle-engine-bolt-', 'cylinder-block'), ('transaxle-engine-bolt-', 'crankcase-lower'),
    *((f'{look}transaxle-{one}', case) for look in ('look-', '') for one in ('drain-', 'filler-', 'top-', 'breather') for case in ('transaxle-housing', 'transaxle-case')),
    ('look-transaxle-drain-plug', 'transaxle-drain-gasket'), ('look-transaxle-filler-plug', 'transaxle-filler-gasket'), ('look-transaxle-top-plug', 'transaxle-top-gasket'),
    ('transaxle-coolant-drain-gasket', 'transaxle-coolant-cover-lower$'), ('transaxle-coolant-drain-gasket', 'look-inverter-coolant-drain-plug'),
    ('transaxle-strainer', 'transaxle-case'), ('transaxle-strainer-ring', 'transaxle-strainer'), ('transaxle-magnet', 'transaxle-'), ('transaxle-oil-separator', 'transaxle-'),
    ('oil-pump-cover-seal', 'oil-pump-cover$'), ('oil-pump-cover-seal', 'transaxle-rear-cover'), ('oil-pump-cover-plug', 'oil-pump-cover'), ('look-oil-pump-cover-plug', 'oil-pump-cover'),
    ('generator-shaft-ring', 'look-power-split-sun'), ('motor-shaft-ring', 'look-motor-sun'), ('counter-gear-shim', 'transaxle-housing'), ('differential-shim', 'transaxle-housing'), ('counter-gear-shim', 'bearing-counter-right'), ('differential-shim', 'bearing-differential-right'),
    ('look-parking-lock-lever', 'parking-'), ('parking-rod-sleeve', 'look-parking-rod'), ('look-parking-rod', 'look-parking-lock-lever'), ('parking-stopper', 'transaxle-housing'), ('parking-stopper', 'transaxle-case'), ('parking-pawl-spring', 'parking-pawl'), ('parking-pawl-spring', 'look-parking-pawl'), ('look-parking-lock-lever', 'transaxle-case'), ('parking-shaft-', 'transaxle-case'),
    ('parking-motor', 'parking-motor'), ('look-parking-motor-bolt-', 'parking-motor'), ('look-parking-motor-bolt-', 'transaxle-case'), ('parking-motor-seal', 'transaxle-'), ('parking-motor$', 'look-parking-lock-lever'), ('parking-motor$', 'transaxle-case'), ('parking-detent-spring', 'transaxle-housing'), ('parking-detent-spring', 'transaxle-case'),
    ('transaxle-cable-bracket-', 'transaxle-'), ('generator-cable-cap', 'transaxle-'), ('motor-cable-cap', 'transaxle-'), ('generator-cable-cap', 'generator-cable$'), ('motor-cable-cap', 'motor-cable$'),
]
