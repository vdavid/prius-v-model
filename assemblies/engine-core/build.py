"""
The engine of a Prius Plus from the inside: 2ZR-FXE. Block, crankshaft, rods, pistons, head, camshafts, valves with springs and rockers,
both chains with their guides, timing cover, lower crankcase, oil pan, pulley, and flywheel. Whatever moves has a node.

    blender/make.sh engine-core

It's drawn in the engine's own axes (blender/engine.py): x along the cylinders from number 1 to the car's left, y up along the cylinders from
the head cover's rim, z to the front. `S(y, z)` stands on a shaft: its own z runs along x, and angles count from up toward the front.
`up(x, y, z)` stands on the engine: its z along the cylinders, x along the crank, and y to the rear.
How the moving parts depend on each other, and the shape of the cams, is in train.py. See CLAUDE.md beside this.
"""
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
sys.path.insert(0, HERE)
import kit
import engine_small as bits
import train
from bay import ENGINE as ENGINE_BAY
from bay import hose, toward
from engine import ENGINE, REAR, mounted
from kit import Geo, begin, box, carve, cast, circle, drilled, fastener, fillet, finish, lathe, loft, node, revolve, size, slab, tube

L = train.L
DECK, BORES, (CY, CZ), SPACING = L['deck'], L['bores'], L['crank'], L['spacing']
AL, ST, FE = 'aluminum-cast', 'steel-bare', 'iron-cast'

# ---------------------------------------------------------------- Frames


class HERE_:
    """This file, for engine_small.py: it asks for frames, places, and helpers by name."""
    def __getattr__(self, name):
        return globals()[name]


HERE_ = HERE_()


def S(y=0.0, z=0.0, x=0.0):
    m = Matrix(((0, 0, 1, x), (1, 0, 0, y), (0, 1, 0, z), (0, 0, 0, 1)))
    return m


def up(x=0.0, y=0.0, z=0.0):
    return Matrix(((1, 0, 0, x), (0, 0, 1, y), (0, -1, 0, z), (0, 0, 0, 1)))


def turn(degrees, axis='Z'):
    return Matrix.Rotation(math.radians(degrees), 4, axis)


def shift(x=0.0, y=0.0, z=0.0):
    return Matrix.Translation((x, y, z))


def outline(points):
    """(z, y) pairs, as one sees the engine from its chain end, for a slab along x."""
    return [Vector((y, z)) for z, y in points]


def placed(geo, matrix=None):
    return Geo().put(geo, ENGINE @ matrix if matrix else ENGINE)


def still(name, parent, spot, geo, **extras):
    """A part that doesn't move by itself."""
    return node(name, parent, ENGINE @ Vector(spot), placed(geo), **extras)


meshes = {}


def moves(name, parent, spot, geo=None, key=None, turned=0.0, **extras):
    """
    A node on its pivot, and its look below it. `geo` is drawn in the engine's axes. With `key`, equal ones share the first one's mesh, which is then
    drawn around 0 instead. `turned` turns the look around x, in radians, since the moving node itself is never turned at rest.
    """
    at = ENGINE @ Vector(spot)
    node(name, parent, at, **extras)
    if geo is None and key is None:
        return
    if key is None:
        node(f'look-{name}', name, at, placed(geo))
        return
    if key not in meshes:
        thing = node(f'look-{name}', name, at, placed(geo, shift(*spot)))
        meshes[key] = thing.data
    else:
        thing = node(f'look-{name}', name, at, mesh=meshes[key])
    if turned:
        thing.rotation_euler = (turned, 0, 0)


# ---------------------------------------------------------------- Sizes, in mm. Those of the moving parts are in layout.json.

BORE = size(L['bore'], 'published')
size(L['radius'], 'published', 'half the stroke')
size(L['rod'], 'published', 'a maker of replacement rods')
MAIN = size({'shaft': 48, 'house': 52, 'wide': 17}, 'published', 'makers of bearings')
PIN = size({'shaft': 44, 'house': 47, 'wide': 19.8}, 'published', 'a maker of rods; the shaft is the house less two shells')
WRIST = size({'d': 20, 'long': 50}, 'published', 'the diameter; the length is a guess')
PISTON = size({'tall': 49}, 'measured', 'a drawing of the family\'s piston')
size(L['intake']['head'], 'published'), size(L['exhaust']['head'], 'published')
MAINS = [SPACING * (k - 0.5) for k in range(5)]
CYL = [SPACING * k for k in range(4)]
THROWS = [0, 180, 180, 0]
JOURNAL = size({'first': 35, 'rest': 24}, 'measured', 'beside the lobes, in a photo')
FRONT = -67.5  # where the timing cover meets the block
PAN = size((-106.4, 178.4, -82.8, 125.3), 'measured', 'the lower oil pan')
SUMP = size(-552, 'measured', 'sibling engine')

# ---------------------------------------------------------------- Drawing helpers


def ring(geo, mat, r0, r1, x0, x1, place, n=48, edge=0.5):
    e = min(edge, (r1 - r0) / 3, (x1 - x0) / 3)
    if r0 <= 0:
        return revolve(geo, mat, [(0, x0), (r1 - e, x0), (r1, x0 + e), (r1, x1 - e), (r1 - e, x1), (0, x1)], place, n)
    return revolve(geo, mat, [(r0, x0 + e), (r0 + e, x0), (r1 - e, x0), (r1, x0 + e), (r1, x1 - e), (r1 - e, x1), (r0 + e, x1), (r0, x1 - e)], place, n)


def solid(r, z0, z1, place, r2=None, n=40):
    return revolve(Geo(), AL, [(0, z0), (r, z0), (r if r2 is None else r2, z1), (0, z1)], place, n)


def block_of(x0, x1, y0, y1, z0, z1, bevel=2.0):
    """A box in the engine's axes."""
    return box(Geo(), AL, x0, x1, y0, y1, z0, z1, bevel)


def drill(points, r, over=None):
    """A way through metal, or the metal around one: closed cylinders from point to point (x, y, z), each `over` mm longer at both ends, `r` by itself."""
    over = r if over is None else over
    out = []
    for a, b in zip(points, points[1:]):
        a, b = Vector(a), Vector(b)
        way = (b - a).normalized()
        out.append(solid(r, 0, (b - a).length + 2 * over, toward(a - way * over, way), None, 20))
    return out


def plate(points, x0, x1, bevel=1.5):
    """(z, y) outline, from x0 to x1."""
    return slab(Geo(), AL, outline(points), x1 - x0, S(0, 0, x0), (), bevel)


def bolt(geo, place, d, length, wrench, flange):
    return fastener(geo, place, wrench, d * 0.72, d, length, flange)


# ---------------------------------------------------------------- Crankshaft

CHEEK = size(7.0, 'guessed', 'how thick a crank web is: what journals and pins leave')


def crankshaft():
    """Five journals, four pins, eight webs with weights, the nose for sprockets and pulley, and the flange for the flywheel. Drawn with cylinder 1 at the top."""
    geo, o = Geo(), S(CY, CZ)
    half = MAIN['wide'] / 2 + 2.4
    for k, x in enumerate(MAINS):
        revolve(geo, 'iron-machined', [(0, x - half), (25.5, x - half), (24, x - half + 1.5), (24, x + half - 1.5), (25.5, x + half), (0, x + half)], o, 64)
    for x, a in zip(CYL, THROWS):
        c = S(*train.on(train.CRANK, L['radius'], math.radians(a)))
        w = 11.6
        revolve(geo, 'iron-machined', [(0, x - w), (23.6, x - w), (22, x - w + 1.5), (22, x + w - 1.5), (23.6, x + w), (0, x + w)], c, 56)
        for s in (1, -1):
            # A web from the pin to a round weight on the other side.
            r, wide = 77, math.radians(62)
            pts = [Vector((r * math.cos(math.pi + t), r * math.sin(math.pi + t))) for t in [wide * (i / 10 - 1) for i in range(21)]]
            pts += [Vector((2, -32)), Vector((30, -31)), *[Vector((44.15 + 28 * math.cos(t), 28 * math.sin(t))) for t in [math.radians(15 * i - 75) for i in range(11)]], Vector((30, 31)), Vector((2, 32))]
            low, high = sorted((x + s * w, x + s * (SPACING / 2 - half)))
            slab(geo, FE, pts, high - low, S(CY, CZ, low) @ turn(a), (), 1.8)
    # Nose: oil pump gear, sensor plate, and sprocket sit on it, then the pulley. The other end carries the flywheel.
    revolve(geo, ST, [(6, -132), (15.6, -132), (16, -131), (16, MAINS[0] - half - 0.5), (24, MAINS[0] - half), (6, MAINS[0] - half)], o, 48)
    revolve(geo, 'iron-machined', [(11, MAINS[4] + half), (40, MAINS[4] + half), (40, 327), (39, 328), (11, 328)], o, 72)
    return geo


def rod_half(cap):
    """The rod at its big end, split there. Drawn around the pin's middle, straight up."""
    geo, far, w = Geo(), L['rod'], PIN['wide'] / 2
    o = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # x up the rod, y to the front, z along the crank
    arc = lambda r, a, b, n=14: [Vector((r * math.cos(math.radians(a + (b - a) * k / n)), r * math.sin(math.radians(a + (b - a) * k / n)))) for k in range(n + 1)]
    r = PIN['house'] / 2
    if cap:
        pts = [*arc(r, 91, 269, 24)[::-1], Vector((-0.4, 35.5)), Vector((-14, 35.5)), Vector((-19, 31)), *arc(29.5, 128, 232), Vector((-19, -31)), Vector((-14, -35.5)), Vector((-0.4, -35.5))]
        slab(geo, ST, pts, 2 * w - 0.4, o @ shift(z=0.2 - w), (), 0.8)
        return geo
    # The big end, a thin web with a rib along each edge, and the small end.
    big = [Vector((0.4, 35.5)), Vector((13, 35.5)), Vector((21, 30)), Vector((31, 17)), Vector((31, -17)), Vector((21, -30)), Vector((13, -35.5)), Vector((0.4, -35.5)), *arc(r, -89, 89, 24)]
    slab(geo, ST, big, 2 * w - 0.4, o @ shift(z=0.2 - w), (), 0.8)
    web = [Vector((30, 16.5)), Vector((46, 11)), Vector((far - 22, 8.5)), Vector((far - 11, 11)), Vector((far - 11, -11)), Vector((far - 22, -8.5)), Vector((46, -11)), Vector((30, -16.5))]
    slab(geo, ST, web, 4, o @ shift(z=-2), (), 0.5)
    for s in (1, -1):
        rib = [Vector((29, s * 17.4)), Vector((46, s * 11.6)), Vector((far - 22, s * 9)), Vector((far - 11, s * 12)), Vector((far - 11, s * 8.4)), Vector((far - 22, s * 5.4)), Vector((46, s * 7.6)), Vector((29, s * 12))]
        slab(geo, ST, rib, 14, o @ shift(z=-7), (), 1.2)
    e = o @ shift(far, 0, 0)
    ring(geo, ST, 11.3, 14.5, -w + 0.6, w - 0.6, e, 48)
    return geo


def shells(r0, r1, wide, center_x, o, gap=0.0):
    """Two half shells of a plain bearing."""
    geo = Geo()
    for start in (0.4, 180.4):
        revolve(geo, 'aluminum-machined', [(r0, center_x - wide / 2), (r1, center_x - wide / 2), (r1, center_x + wide / 2), (r0, center_x + wide / 2)], o @ turn(90), 28, start, start + 179.2)
    return geo


def piston():
    """Around the pin's middle. A flat crown with a shallow dish, three grooves, short skirts at the front and the rear, and the pin's two bosses."""
    geo, r, top, low = Geo(), BORE / 2 - 0.05, L['crown'], L['crown'] - PISTON['tall']
    o = up()
    inner = r - 6.5
    profile = [(0, top - 0.7), (17.5, top - 0.7), (18.3, top), (r - 1.2, top), (r - 0.4, top - 0.6), (r - 0.4, top - 7), *GROOVES(r, top), (r - 0.2, top - 21.5), (inner, top - 21.5), (inner - 4, top - 9), (0, top - 7.5)]
    revolve(geo, AL, profile, o, 96)
    for a in (90, 270):
        revolve(geo, AL, [(r - 0.02, top - 21.4), (r, top - 24), (r, low + 1), (r - 0.6, low), (r - 3.4, low), (r - 4.2, top - 21.4)], o, 26, a - 41, a + 41)
    for s in (1, -1):
        # A boss for the pin hangs under the crown, and a wall ties it to both skirts.
        e = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
        ring(geo, AL, WRIST['d'] / 2 + 0.01, 15.5, min(s * 11.5, s * 27), max(s * 11.5, s * 27), e, 40)
        slab(geo, AL, [(top - 9, -11), (top - 9, 11), (9, 13.5), (9, -13.5)], 13, e @ shift(z=min(s * 13, s * 26)), (), 0.6)
        for t in (1, -1):
            slab(geo, AL, [(top - 21, t * 12), (top - 21, t * 30.5), (low + 6, t * 31.5), (-8, t * 12)], 4, e @ shift(z=min(s * 19, s * 23)), (), 0.6)
    return geo


GROOVES = lambda r, top: [q for a, b, deep in ((7, 8.2, 3.6), (12, 13.2, 3.8), (16.5, 18.5, 3.4)) for q in ((r - 0.35, top - a), (r - deep, top - a), (r - deep, top - b), (r - 0.35, top - b))]


def piston_rings():
    geo, r, top = Geo(), BORE / 2 - 0.02, L['crown']
    for k, (a, b, deep) in enumerate(((7.08, 8.12, 3), (12.08, 13.12, 3.2), (16.6, 18.4, 2.6))):
        # Each has a gap, and the gaps look in different directions.
        start = 25 + 120 * k
        revolve(geo, ST, [(r - deep, top - b), (r, top - b), (r, top - a), (r - deep, top - a)], up(), 90, start, start + 359.3)
    return geo


def wrist_pin():
    geo, e = Geo(), Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    return ring(geo, ST, 5.6, WRIST['d'] / 2, -WRIST['long'] / 2, WRIST['long'] / 2, e, 40)


# ---------------------------------------------------------------- Block, crankcase, pan

# The outside of the block seen from its chain end, as Toyota's own section has it: (z, y).
CHEST = [(-97, DECK), (-97, -192), (-83, -196), (-83, -248), (-88, -262), (-84, -300), (-92, -330), (-94, -393), (108, -393), (104, -372), (92, -320), (88, -262), (124, -286), (128, -272), (104, -252), (84, -238), (98, -200), (108, -192), (108, DECK)]
BELL = size([(-66, DECK), (-82, -200), (-105, -240), (-138, -318), (-142, -393), (180, -393), (180, -280), (134, -276), (118, -255), (118, -200), (77, DECK)], 'measured', 'sibling engine')
HEAD_BOLTS = [(x, BORES + s * 50) for x in MAINS for s in (1, -1)]
JACKET = 53.2


# The oil's ways, x, y, and z. Nobody shows them in this engine, so they're plausible: from the pump through the timing cover to the filter and back, along
# the block's rear side to the five bearings, and up to the camshafts.
RING_LOW, RING_HIGH = (-104.8, -444.4, -130.3), (-104.8, -413.6, -87.8)  # where assemblies/oil has the filter bracket's two rings
OIL_POST = (-458.2, -1.2)
GALLERY = (-320, -102)
RISE = [(-43.7, -320, -102), (-43.7, -278, -62), (-33, -258, -43), (-33, DECK + 4, -43)]
# The water's way from the pump in front of the cover into the block.
INLET_AT = (-225, 106)
WATER_UP = size([(x, BORES + s * 28) for x in MAINS for s in (1, -1)], 'guessed', 'holes in the gasket, between the cylinders')
RETURNS = [(x, -52) for x in MAINS[1:4]]  # where oil falls from the head back into the pan


def bead(outer, inner, x0, x1):
    """Liquid gasket between two rough castings that meet at a face along the engine: (z, y) outlines."""
    return carve(Geo(), 'rubber', [plate(outer, x0, x1, 0.01)], [plate(inner, x0 - 1, x1 + 1, 0.01)])


def deck_plate():
    """The block's milled top, which the gasket lies on: open over the whole moat, as the real one is."""
    y = DECK
    flat = lambda points, a, b: slab(Geo(), AL, [Vector((x, -z)) for x, z in points], b - a, up(0, a, 0), (), 0.01)
    cuts = [solid(JACKET, -10, 5, up(x, y, BORES), None, 64) for x in CYL] + [solid(6, -10, 5, up(x, y, z), None, 16) for x, z in HEAD_BOLTS]
    cuts += [solid(6.5, -10, 5, up(x, y, z), None, 20) for x, z in RETURNS] + [solid(4, -10, 5, up(RISE[-1][0], y, RISE[-1][2]), None, 16)]
    return carve(Geo(), 'aluminum-machined', [flat([(FRONT + 8.2, -53.5), (316, -53.5), (316, 81), (FRONT + 8.2, 81)], y - 4, y - 0.02)], cuts)


def cylinder_block():
    bore = lambda x, r, y0, y1: solid(r, y0 - DECK, y1 - DECK, up(x, DECK, BORES), None, 48)
    body = [block_of(FRONT, 316, -300, DECK, BORES - 72, BORES + 64, 3)]
    # Between the cylinders at the rear, oil falls through three wide ports: the wall swells around them.
    body += [solid(26, -150, 0, up(x, DECK, BORES - 68), None, 32) for x in MAINS[1:4]]
    body += [plate([(-88, -262), (-94, -392.7), (112, -392.7), (100, -300), (84, -262)], FRONT, 318, 3)]
    body += [plate(BELL, 312, REAR, 1.5), plate(CHEST, FRONT, FRONT + 16, 1.5)]
    # Ribs from the wide rear flange into the skirt, bosses along the lower edge.
    body += [plate([(-90, -300), (-136, -330), (-136, -340), (-90, -345)], 200, 320, 2), plate([(100, -300), (172, -300), (172, -312), (104, -345)], 200, 320, 2)]
    body += [solid(9, -0.2, 30, up(x, -392.7, z), None, 20) for x in (-40, 20, 90, 160, 230, 295) for z in (-101, 119)]
    cuts = [bore(x, BORE / 2 + 3.4, -330, DECK + 5) for x in CYL]
    # The water's room: a moat around all four cylinders, open at the top.
    for x in CYL:
        cuts.append(revolve(Geo(), AL, [(46.6, -92), (JACKET, -92), (JACKET, 4), (46.6, 4)], up(x, DECK, BORES), 64))
    cuts += [solid(6, -110, 5, up(x, DECK, z), None, 16) for x, z in HEAD_BOLTS]
    cuts += [slab(Geo(), AL, [Vector(p) for p in ((x - 15, 58), (x + 15, 58), (x + 18, 68), (x + 13, 82), (x - 13, 82), (x - 18, 68))], 240, up(0, DECK - 235, BORES) , (), 0.5) for x in MAINS[1:4]]
    # A room for each crank throw, and the bearings' saddles between them.
    for a, b in zip(MAINS, MAINS[1:]):
        cuts.append(plate([(-84, -292), (-88, -396), (104, -396), (94, -292), (62, -285), (-26, -285)], a + 10.5, b - 10.5, 1))
        cuts.append(solid(82, a + 10.5, b - 10.5, S(CY, CZ)))
    cuts.append(solid(MAIN['house'] / 2, -60, 340, S(CY, CZ)))
    cuts.append(solid(43.5, MAINS[4] + 10.5, 340, S(CY, CZ)))
    # Caps fill the middle of the lower edge.
    cuts += [block_of(x - 11.5, x + 11.5, CY - 40, CY, CZ - 48.2, CZ + 48.2, 0) for x in MAINS]
    # The chest that the chains run in, and the cooling water's way in beside it.
    cuts.append(plate([(-76, DECK + 5), (-76, -262), (-74, -300), (-84, -330), (-84, -400), (96, -400), (82, -320), (76, -262), (74, -230), (90, -196), (96, DECK + 5)], FRONT - 5, FRONT + 8, 0.5))
    cuts.append(plate([(90, -262), (112, -268), (92, -283)], FRONT - 5, FRONT + 40, 0.5))
    # The main oil way along the rear side, its branches to the bearings, and the one up to the head.
    y, z = GALLERY
    body += drill([(FRONT + 0.5, y, z), (302, y, z)], 11, 0) + [plate([(z - 8, y - 9), (z - 8, y + 9), (-80, y + 38), (-80, y - 20)], FRONT, 318, 1)] + drill([*RISE[:3], (RISE[3][0], DECK - 0.5, RISE[3][2])], 10, 0)
    cuts += drill([(FRONT - 4, y, z), (296, y, z)], 5.5, 0) + drill(RISE, 4)
    for x in MAINS:
        # Over the end of the cap's bolt, and down into the shell.
        cuts += drill([(x, y, z), (x, -311, -20), (x, CY + 24, CZ - 2)], 5, 1)
    # The coolant's way in, from the timing cover to the moat.
    y, z = INLET_AT
    body += drill([(FRONT + 0.5, y, z), (-46, y, z)], 16.5, 0) + drill([(-50, y, z), (-4, y, 74)], 16.5, 11)
    cuts += drill([(FRONT - 4, y, z), (-50, y, z), (-4, y, 68)], 10, 2)
    local = cast(Geo(), AL, body, 70000, cuts, 2.0, 2)
    geo = Geo().put(local, Matrix.Identity(4))
    geo.put(deck_plate(), Matrix.Identity(4))
    # The branches to the bearings again, as pipes in the casting: they cross the ways that the oil falls back through, and their walls are thin.
    y, z = GALLERY
    for x in MAINS:
        way = [(x, y, z), (x, -311, -20), (x, CY + 28.5, CZ - 2)]
        start = Vector(way[0]).lerp(Vector(way[1]), 0.12)
        carve(geo, AL, [*drill([start, way[1]], 7.8, 0), *drill(way[1:], 7.8, 0), solid(7.8, -7, 7, toward(way[1], (1, 0, 0)))], [*drill(way, 4.4, 5), *(drill(RISE, 4) if x == MAINS[0] else ())])
    for x in CYL:
        # The liner: iron, cast in, and honed.
        revolve(geo, 'iron-machined', [(BORE / 2, DECK - 136), (BORE / 2 + 3.6, DECK - 136), (BORE / 2 + 3.6, DECK - 0.05), (BORE / 2, DECK - 0.05)], up(x, 0, BORES), 96)
        revolve(geo, 'aluminum-machined', [(BORE / 2 + 3.5, DECK - 0.05), (BORE / 2 + 3.5, DECK - 128), (46.5, DECK - 95), (46.5, DECK - 0.05)], up(x, 0, BORES), 96)
    return geo


def main_cap(x):
    geo = Geo()
    c = S(CY, CZ)
    r = MAIN['house'] / 2
    arc = [Vector((r * math.cos(t), r * math.sin(t))) for t in [math.pi * (0.5 + k / 24) for k in range(25)]]
    pts = [*arc, Vector((-0.2, -48)), Vector((-22, -48)), Vector((-36, -27)), Vector((-36, 27)), Vector((-22, 48)), Vector((-0.2, 48))]
    pts[0], pts[24] = Vector((-0.2, r)), Vector((-0.2, -r))
    slab(geo, FE, pts, 20, c @ shift(z=x - 10), (), 1)
    return geo


def main_cap_bolts(x):
    geo = Geo()
    for s in (1, -1):
        bolt(geo, S(CY - 22, CZ + s * 37, x) @ turn(-90, 'Y'), 10, 78, 12, 20)
    return geo


def lower_crankcase():
    """The oil pan's upper half, of cast aluminum. It closes the block, carries the oil pump, and reaches back to the transaxle."""
    y0, y1 = SUMP, -393.2
    body = [plate([(-104, y1), (-104, y1 - 9), (118, y1 - 9), (118, y1)], FRONT - 0.2, REAR, 1)]
    wide = plate([(-90, y1 - 4), (-80, -478), (-78, y0), (122, y0), (108, -460), (112, y1 - 4)], FRONT - 0.2, 186, 4)
    body += [wide, block_of(-104, FRONT + 6, y0, -506.8, -76, 119, 4)]
    body.append(plate([(-90, y1 - 4), (-64, -484), (90, -484), (112, y1 - 4)], 150, REAR, 4))
    body.append(plate([(-142, y1), (-138, -440), (-90, -505), (-20, -535), (60, -532), (130, -490), (172, -430), (180, y1)], 314, REAR, 1.5))
    body.append(slab(Geo(), AL, [Vector(p) for p in RIM], 8, up(0, y0, 0), (), 1))
    body += [plate([(-88, -400), (-134, -404), (-134, -412), (-84, -450)], 190, 320, 2), plate([(110, -400), (168, -404), (168, -414), (104, -450)], 190, 320, 2)]
    for x in (0, 60, 120):
        body += [block_of(x - 2.5, x + 2.5, -540, -400, -96, -76, 1), block_of(x - 2.5, x + 2.5, -540, -400, 106, 126, 1)]
    cuts = [plate([(-82, y1 + 5), (-72, -478), (-62, y0 - 5), (104, y0 - 5), (98, -460), (102, y1 + 5)], FRONT + 14, 160, 3),
            plate([(-82, y1 + 5), (-60, -474), (84, -474), (102, y1 + 5)], 140, 306, 3), solid(44, 300, 340, S(CY, CZ)),
            carve(Geo(), AL, [slab(Geo(), AL, [Vector(p) for p in rim_inside(10)], 44, up(0, y0 - 5, 0), (), 0.01)], [block_of(FRONT + 20, 400, -700, -400, -200, 200, 0)]), solid(48, FRONT - 3, FRONT + 20, S(*PUMP_AT)), solid(17, FRONT - 3, FRONT + 20, S(PUMP_AT[0] + 6, PUMP_AT[1] - 44))]
    # Where the dipstick's tube is pushed in (assemblies/oil).
    at_, way = ENGINE_BAY.inverted() @ Vector((-163, 344, 322)), (ENGINE_BAY.inverted().to_3x3() @ Vector((-5, -44, -16))).normalized()
    body += drill([at_ - way * 9, at_ + way * 34], 11.5, 0)
    cuts += drill([at_ - way * 14, at_ + way * 46], 6, 0)
    # In front, the pump's chain runs in the cover's room.
    cuts.append(plate([(-78, y1 + 5), (-66, -452), (-36, -496), (66, -496), (84, -464), (94, y1 + 5)], -110, FRONT + 20, 0.5))
    geo = cast(Geo(), AL, body, 45000, cuts, 2.2, 2)
    # Liquid gasket below the timing cover, whose lower edge stands on it.
    return box(geo, 'rubber', -102, FRONT + 1.5, -508.6, -500.8, -48, 82, 0)


# The lower pan's rim from below: (x, -z). Three sides are straight, and the front corner at the transaxle's side is wide.
_x0, _x1, _z0, _z1 = PAN
_corners = [Vector(p) for p in ((_x0, -_z1), (_x1, -_z1), (_x1, -_z0), (20, -_z0), (0, 72), (_x0, 62))]


def rim_inside(by):
    """The pan's rim moved inward: its corners first, and then rounded, so that no corner folds over."""
    return fillet(kit.shrink(_corners, by), [max(8, r - by) for r in (48, 70, 38, 30, 30, 45)], 8)


RIM = rim_inside(0)


def inward(geo):
    """The same skin seen from inside: `loft` always looks outward."""
    geo.faces = [face[::-1] for face in geo.faces]
    geo.normals = [[-n for n in normals][::-1] for normals in geo.normals]
    return geo


def lower_pan():
    """Pressed steel. The lowest strip of its bottom, toward the rear, is level when the engine leans by 13.7 degrees. In front of it, it rises."""
    geo, y = Geo(), SUMP
    mat = 'paint-black'
    rim = [Vector(p) for p in RIM]
    slab(geo, mat, rim, 1.9, up(0, y - 1.9, 0), [rim_inside(19)], 0.4)
    # Liquid gasket on its rim.
    slab(geo, 'rubber', [Vector(p) for p in rim_inside(2)], 2.8, up(0, y - 1, 0), [rim_inside(15)], 0.01)
    # The rolled edge, and the bowl as a loft through outlines that get smaller while they go down.
    edge = lambda by, y_, tilt=0.0: [up(p.x, 0, 0) @ Vector((0, p.y, 0)) + Vector((0, y_ + tilt * abs(p.y + 7), 0)) for p in rim_inside(by)]
    loft(geo, mat, [edge(0, y - 1), edge(-0.4, y - 7.5)], (False, False))
    o = Matrix.Identity(4)
    geo.put(inward(loft(Geo(), mat, [edge(1.6, y - 7.5), edge(1.6, y - 1)], (False, False))), o)
    level = math.tan(math.radians(13.72))
    loft(geo, mat, [edge(18.5, y), edge(20, y - 2.5), edge(25, y - 9), edge(37, y - 22, level * 0.25), edge(46, y - 31, level * 0.55)], (False, True))
    return geo.put(inward(loft(Geo(), mat, [edge(47.6, y - 29.4, level * 0.55), edge(38.6, y - 20.4, level * 0.25), edge(26.6, y - 7.4), edge(21.5, y - 1), edge(20, y + 0)], (True, False))), o)


# ---------------------------------------------------------------- Head

V = lambda name, w: BORES + train.SIDES[name] * w  # from the valve train's w to the engine's z
VALVE_X = [(x + s * L['valveApart']) for x in CYL for s in (-1, 1)]


def leaning(name, x):
    """Stands on a valve's face: its z goes up the stem, its x along the engine."""
    w, v = train.face()
    s = train.SIDES[name]
    d = Vector((0, train.ALONG[1], s * train.ALONG[0]))
    a = Vector((1, 0, 0))
    m = Matrix((a, d.cross(a), d)).transposed().to_4x4()
    m.translation = Vector((x, DECK + v, V(name, w)))
    return m


def chamber(x, more=0.0, low=-3.0):
    """The room under the roof as a closed shape, for cutting."""
    r = BORE / 2 + more
    n, rows = 48, 10
    verts = [Vector((x, DECK + train.roof(0) + more, BORES))]
    for i in range(1, rows + 1):
        for k in range(n):
            t = 2 * math.pi * k / n
            q = r * i / rows
            verts.append(Vector((x + q * math.cos(t), DECK + max(0.2, train.roof(q * math.sin(t))) + more, BORES + q * math.sin(t))))
    base = len(verts)
    verts += [Vector((x + r * math.cos(2 * math.pi * k / n), DECK + low, BORES + r * math.sin(2 * math.pi * k / n))) for k in range(n)]
    faces = [(0, 1 + (k + 1) % n, 1 + k) for k in range(n)]
    for i in range(rows - 1):
        a, b = 1 + i * n, 1 + (i + 1) * n
        faces += [(a + k, a + (k + 1) % n, b + (k + 1) % n, b + k) for k in range(n)]
    a = 1 + (rows - 1) * n
    faces += [(a + k, a + (k + 1) % n, base + (k + 1) % n, base + k) for k in range(n)]
    faces.append(tuple(base + k for k in range(n)))
    return Geo().add(verts, faces, AL)


def tunnel(sections):
    """A port: rings of (center, radius along x, radius across, direction)."""
    rings_ = []
    for c, a, b, way in sections:
        way = Vector(way).normalized()
        side = Vector((1, 0, 0))
        across = way.cross(side).normalized()
        rings_.append([Vector(c) + side * a * math.cos(t) + across * b * math.sin(t) for t in [2 * math.pi * k / 24 for k in range(24)]])
    return loft(Geo(), AL, rings_)


def port(name, x, more=0.0):
    """From both seats of a cylinder into one oval at the head's side. Heights at the sides come from photos of a used head."""
    out = []
    s = train.SIDES[name]
    end = Vector((x, -116, 116)) if name == 'intake' else Vector((x, -138, -84))
    way = Vector((0, 0.2, s)) if name == 'intake' else Vector((0, 0.12, s))
    r, m0 = L[name]['head'] / 2 - 2.4 + more, more
    for q in (-1, 1):
        m = leaning(name, x + q * L['valveApart'])
        up_ = m.to_3x3() @ Vector((0, 0, 1))
        a, b = m @ Vector((0, 0, 3)), m @ Vector((0, 0, 13))
        mid = b.lerp(end, 0.4) + Vector((0, 7, 0))
        near = b.lerp(end, 0.72) + Vector((-q * 5, 3, 0))
        out.append(tunnel([(a, r, r, up_), (b, r * 0.92, r * 0.92, up_), (mid, 12.5 + m0, 11 + m0, up_ * 0.35 + way.normalized()), (near, 14 + m0, 11 + m0, way), (end + Vector((q * 8, 0, 0)), 15 + m0, 12 + m0, way), (end + Vector((q * 8, 0, 0)) + way.normalized() * 40, 15 + m0, 12 + m0, way)]))
    return out


SPLIT_Y = size(DECK + 105, 'measured', 'section: where the camshafts\' housing sits on the head')


OUTLET = size((-90, 75.6), 'measured', 'the short hose in a photo of the bay, ± 8')


def head_water():
    """The coolant's room in the head: all that's left between chambers, ports, guides, plugs, and bolts, 5 mm away from each. A core in a sand mold is made just so."""
    room = block_of(-51, 311, -151, -111, -58, 60, 0)
    keep = [chamber(x, 6, -20) for x in CYL] + [solid(11, -170, -60, up(x, 0, z)) for x, z in HEAD_BOLTS] + [solid(11.5, -170, -60, up(x, 0, z)) for x, z in RETURNS]
    keep.append(solid(9, -170, -60, up(RISE[-1][0], 0, RISE[-1][2])))
    for x in CYL:
        # Below the ports the wall would be too thin.
        keep += [block_of(x - 33, x + 33, -170, -139, -80, -8, 0), block_of(x - 35, x + 35, -170, -136, 44, 80, 0)]
        keep += port('intake', x, 7) + port('exhaust', x, 7)
        keep += [solid(L[name]['head'] / 2 + 6.5, -7, 11, leaning(name, x + q * L['valveApart'])) for name in train.SIDES for q in (-1, 1)]
        keep += [solid(10, -4, 66, leaning(name, x + q * L['valveApart'])) for name in train.SIDES for q in (-1, 1)]
        keep += [solid(24, -122, 5, up(x, 0, 0) @ turn(-WELLS, 'X')), solid(14.5, -170, -110, up(x, 0, 0) @ turn(-WELLS, 'X'))]
    y, z = OUTLET
    # Up from the moat, and out at the transaxle's end: behind the last bolts, up to the outlet, and to the heater's pipe.
    out = [carve(Geo(), AL, [room], keep)] + [solid(4.2, -170, -141, up(x, 0, z_), None, 16) for x, z_ in WATER_UP]
    pocket = carve(Geo(), AL, [block_of(309, 325.5, -137, -113, 30, 92, 0)], [solid(11, -170, -60, up(x, 0, z_)) for x, z_ in HEAD_BOLTS])
    return out + [pocket, carve(Geo(), AL, [block_of(309, 320, -137, -113, -60, 32, 0)], [solid(11, -170, -60, up(306.25, 0, -32))]), *drill([(319, -126, z + 8.4), (319, y, z + 8.4)], 6.5, 2), solid(13, 317.5, 345, S(y, z)), *drill([(318, -124, -52), (318, -91.6, -61.6)], 4.5, 1), solid(7.4, 315, 330, S(-91.6, -61.6))]


def cylinder_head():
    """From the block to the camshafts' housing: chambers, ports, wells for the plugs, guides, and pockets for the lash adjusters."""
    y0, y1 = DECK + L['gasket'] + 0.1, SPLIT_Y
    body = [block_of(FRONT + 0.3, 318, y0, y0 + 14, -76, 110, 1.5), plate([(-72, y0 + 8), (-72, -108), (-69, -100), (-82, -70), (-84, y1), (112, y1), (112, -80), (108, y0 + 8)], FRONT + 0.3, 318, 2)]
    body += [plate([(-60, -152), (-82, -152), (-82, -122), (-60, -122)], x - 36, x + 36, 2) for x in CYL]
    body += [plate([(100, -134), (122, -126), (110, -96), (96, -96)], x - 38, x + 38, 2) for x in CYL]
    # The intake's flange reaches as far out as the manifold's fit on used heads says.
    body.append(plate([(-74, -162.6), (-101.8, -161), (-101.8, -112), (-78, -106)], -50, 312, 1.5))
    body.append(plate([(100, -138), (139.2, -133), (139.2, -86), (122, -84), (100, -90)], -58, 320, 1.5))
    body.append(plate([(-78, y0), (-90, -120), (-84, y1), (112, y1), (118, -120), (112, y0)], 316, REAR - 2, 1.5))
    # A thicker rear corner, for the coolant's way around the last bolt to its outlet.
    body.append(block_of(312, 331.5, -143, -62, 34, 100, 3))
    # It closes the chest behind the timing cover's wide upper end.
    body += [plate([(96, y0 + 0.2), (108, y0 + 0.2), (122, -122), (133, -96), (146, y1), (96, y1)], FRONT + 0.3, FRONT + 10, 0.5), plate([(-60, y0 + 0.2), (-92, y0 + 0.2), (-94, -62), (-97, y1), (-60, y1)], FRONT + 0.3, FRONT + 10, 0.5)]
    cuts = [chamber(x) for x in CYL]
    for x in CYL:
        cuts += port('intake', x) + port('exhaust', x)
        for name in train.SIDES:
            for q in (-1, 1):
                stand = leaning(name, x + q * L['valveApart'])
                cuts += [solid(L[name]['head'] / 2 + 1.4, -4, 6, stand), solid(5, 0, 66, stand, None, 24)]
        well = up(x, 0, 0) @ turn(-WELLS, 'X')
        cuts.append(solid(16.8, -118, 5, well))
        cuts.append(solid(9.2, -126, -110, well))
        cuts.append(solid(5.4, -160, -120, well))
    # The room above: open, with a floor that rises between the guides.
    cuts.append(plate([(-74, y1 + 4), (-72, -78), (-56, -100), (-24, -104), (46, -104), (62, -97), (88, -94), (102, -82), (102, y1 + 4)], FRONT + 14, 306, 2))
    cuts.append(plate([(-74, y1 + 4), (-68, -96), (-50, -112), (-62, y0 - 4), (96, y0 - 4), (92, -112), (104, -92), (104, y1 + 4)], FRONT - 4, FRONT + 11, 0.5))
    for x in CYL:
        body.append(solid(20.5, -130, y1 + 2, up(x, 0, 0) @ turn(-WELLS, 'X')))
    cuts += [solid(6.2, y0 - 5, y1, up(x, 0, z), None, 16) for x, z in HEAD_BOLTS]
    # Oil falls back beside the cylinders, and comes up at the chain's end.
    cuts += [solid(6.5, y0 - 5, -92, up(x, 0, z)) for x, z in RETURNS] + [solid(4, y0 - 5, -92, up(RISE[-1][0], 0, RISE[-1][2]), None, 16)]
    cuts += head_water() + [solid(3.4, 318, 333, S(-133.6, 59.8), None, 16)]
    # Threads for the intake manifold's bolts: low at both ends, and up and down between the ports, as assemblies/intake has them.
    cuts += [one for x, y in ((-44, -122), (43.75, -100), (131.25, -122), (218.75, -100), (306.5, -122)) for one in drill([(x, y, 150), (x, y, 114)], 4.2, 0)]
    boss, holes = bits.bores(HERE_)
    body += boss
    cuts += holes
    local = cast(Geo(), AL, body, 80000, cuts, 1.8, 2)
    posts = Geo()
    # Its milled face, with the same holes as the gasket.
    slab(posts, 'aluminum-machined', [Vector((x, -z)) for x, z in GASKET], 3, up(0, y0 - 0.05, 0), gasket_holes(0.3), 0.05)
    # Liquid gasket beside the head gasket, where the timing cover meets both.
    for z0, z1 in ((-91, -55), (81, 107)):
        box(posts, 'rubber', FRONT + 0.6, FRONT + 8, DECK - 2.2, y0 + 2.2, z0, z1, 0)
    for name in train.SIDES:
        for x in VALVE_X:
            m = leaning(name, x)
            # What the guide is pressed into, and what the spring stands on. Seats and guides are parts of their own.
            revolve(posts, 'aluminum-machined', [(5.02, 34), (5.7, 34), (5.7, 60), (13.5, 60), (13.5, 62.6), (5.02, 62.6)], m, 32)
            revolve(posts, 'rubber', [(L['stem'] / 2 + 0.03, 74.1), (5.9, 72), (6.4, 72), (6.4, 78), (4, 81), (L['stem'] / 2 + 0.03, 81)], m, 24)
            p = lash(name, x)
            revolve(posts, AL, [(6.1, -34), (9.6, -40), (9.6, -9), (6.1, -9)], p, 28)
    for x in CYL:
        revolve(posts, ST, [(16.2, -112), (17.4, -112), (17.4, 4), (16.2, 4)], up(x, 0, 0) @ turn(-WELLS, 'X'), 40)
    # The heater's outlet beside it. Its place is where the heater's hose ends (assemblies/climate-bay), by the drawing 87B775D: a guess.
    revolve(posts, 'steel-galvanized', [(7.5, 322), (9.5, 322), (9.5, 346), (10.2, 348), (9.5, 351), (7.5, 352)], S(-91.6, -61.6), 24)
    # The coolant's outlet at the transaxle's end: a flange with an open pipe, for the short hose to the steel pipe. Its place is the hose's, from a photo of the bay.
    y, z = OUTLET
    slab(posts, AL, fillet([Vector((y + a, z + b)) for a, b in ((-24, -8), (-24, 8), (-8, 34), (8, 34), (24, 8), (24, -8), (8, -34), (-8, -34))], 8, 3), 18, S(0, 0, 325), [circle(y, z, 13, 28)], 1)
    revolve(posts, AL, [(13, 342.8), (17, 342.8), (17, 372), (18, 374), (17, 378), (16, 380), (13, 380)], S(y, z), 32)
    # A nozzle beside it for the throttle's water.
    revolve(posts, 'steel-galvanized', [(2.9, 325), (4.4, 325), (4.4, 345), (5.2, 347), (5.2, 349), (4.2, 354), (2.9, 354)], S(-133.6, 59.8), 20)
    return local.put(posts, Matrix.Identity(4))


from engine import PLACE  # noqa: E402

WELLS = PLACE['engine']['wells']
GASKET = [(p.x, p.y) for p in fillet([(FRONT + 8.4, -62), (0, -70), (316, -70), (316, 80), (FRONT + 8.4, 80)], 6, 3)]


def gasket_holes(more=0.0):
    """Cylinders, bolts, water going up, oil falling back, and oil going up."""
    return [circle(x, -BORES, BORE / 2 + 0.6 + more, 64) for x in CYL] + [circle(x, -z, 6.5, 16) for x, z in HEAD_BOLTS] + [circle(x, -z, 4.4, 16) for x, z in WATER_UP] + [circle(x, -z, 6.4, 20) for x, z in RETURNS] + [circle(RISE[-1][0], -RISE[-1][2], 4, 16)]


def head_gasket():
    geo, holes = Geo(), gasket_holes()
    return slab(geo, 'steel-bare', [Vector((x, -z)) for x, z in GASKET], L['gasket'], up(0, DECK, 0), holes, 0.05)


def head_bolts():
    geo = Geo()
    for x, z in HEAD_BOLTS:
        place = up(x, -96, z)
        lathe(geo, ST, [(8.5, 2), (8.5, 12), (7.6, 13)], place, 12)
        lathe(geo, ST, [(5, 0), (5, 148), (4.2, 149)], place @ turn(180, 'X'), 14)
    return geo


CAPS = MAINS[1:]


def camshaft_housing():
    """A frame that carries both camshafts, between the head and its cover."""
    y0, y1 = SPLIT_Y + 0.2, -0.2
    rim = fillet([(FRONT, -118), (318, -118), (330, -112), (330, 128), (318, 134), (FRONT, 134)], 6, 3)
    body = [slab(Geo(), AL, [Vector((x, -z)) for x, z in rim], 9, up(0, y1 - 9, 0), (), 1)]
    body.append(plate([(-84, y0), (-100, -30), (-110, y1 - 3), (127, y1 - 3), (124, -30), (112, y0)], FRONT, 318, 3))
    # At the chains' end the front wall steps out around the timing gear.
    body.append(plate([(100, y0), (146, y0), (148, -30), (149, y1 - 1), (100, y1 - 1)], FRONT, FRONT + 16, 1))
    body.append(plate([(-60, y0), (-97, y0), (-104, -30), (-116, y1 - 1), (-60, y1 - 1)], FRONT, FRONT + 9, 1))
    room = [plate([(-76, y0 - 4), (-92, -28), (-101, 5), (118, 5), (115, -28), (104, y0 - 4)], FRONT - 5, 309, 2), plate([(-76, y0 - 4), (-92, -28), (-101, 5), (134, 5), (132, -28), (104, -52), (104, y0 - 4)], FRONT - 5, FRONT + 9, 0.5)]
    room += [solid(23, 300, 326, S(y, z)) for y, z in train.CAMS.values()]
    local = cast(Geo(), AL, body, 30000, room, 2.0, 2)
    # Liquid gasket between it and the head, open to the chains.
    face = lambda x0, x1, z0, z1, a, b: slab(Geo(), AL, [Vector((x0, -z1)), Vector((x1, -z1)), Vector((x1, -z0)), Vector((x0, -z0))], b - a, up(0, a, 0), (), 0.01)
    carve(local, 'rubber', [face(FRONT + 0.6, 317, -83, 111, SPLIT_Y - 2.6, SPLIT_Y + 2.8)], [face(FRONT - 5, 309, -76.5, 104.5, SPLIT_Y - 5, SPLIT_Y + 5)])
    # The round covers behind both camshafts.
    for y, z in train.CAMS.values():
        revolve(local, 'aluminum-machined', [(0, 325), (21, 325), (21, 317.6), (26.5, 317.6), (26.5, 327), (25, 328.4), (0, 328.4)], S(y, z), 40)
    for x in CAPS:
        r = JOURNAL['rest'] / 2 + 0.03
        for y, z in (train.CAMS['intake'], train.CAMS['exhaust']):
            saddle(local, x, y, z, r, 9, -92 if z < 0 else z - 20, z + 20 if z < 0 else 115)
    for y, z in train.CAMS.values():
        saddle(local, FIRST, y, z, JOURNAL['first'] / 2 + 0.03 + bits.SHELL, 12, -92 if z < 0 else z - 28, z + 28 if z < 0 else 115)
    return local


FIRST = size(-48.0, 'measured', 'the first journal, from the lobes in a photo')


def saddle(geo, x, y, z, r, half, z0, z1):
    """A wall with half a bearing in its upper edge."""
    arc = [Vector((y + r * math.cos(t), z + r * math.sin(t))) for t in [math.pi * (0.5 + k / 16) for k in range(17)]]
    pts = [Vector((y, z0)), Vector((y - 30, z0 + 4)), Vector((y - 34, z0 + 14)), Vector((y - 34, z1 - 14)), Vector((y - 30, z1 - 4)), Vector((y, z1)), *arc]
    pts = [Vector((p.x - (0.1 if abs(p.x - y) < 0.01 else 0), p.y)) for p in pts]
    return slab(geo, AL, pts, 2 * half, S(0, 0, x - half), (), 0.6)


def cam_cap(x, first=False):
    """The upper half of the bearings: one bar across both camshafts, with its bolts."""
    geo = Geo()
    half = 12 if first else 8.5
    r = JOURNAL['first' if first else 'rest'] / 2 + 0.03 + (bits.SHELL if first else 0)
    (ye, ze), (yi, zi) = train.CAMS['exhaust'], train.CAMS['intake']
    y = (ye + yi) / 2
    arc = lambda yy, z: [Vector((yy + r * math.cos(t), z + r * math.sin(t))) for t in [math.pi * (0.5 - k / 16) for k in range(17)]]
    pts = [Vector((ye + 0.1, ze - r - 15)), Vector((ye + 12, ze - r - 15)), Vector((ye + r + 7, ze - 9)), Vector((ye + r + 7, ze + 9)), Vector((ye + 14, ze + r + 10)), Vector((yi + 14, zi - r - 10)), Vector((yi + r + 7, zi - 9)), Vector((yi + r + 7, zi + 9)), Vector((yi + 12, zi + r + 15)), Vector((yi + 0.1, zi + r + 15)), *arc(yi + 0.1, zi), *arc(ye + 0.1, ze)]
    slab(geo, 'aluminum-machined', pts, 2 * half, S(0, 0, x - half), (), 0.6)
    for yy, z in ((ye + 12, ze - r - 8.5), (yi + 12, zi + r + 8.5)):
        bolt(geo, up(x, yy, z), 8, 26, 10, 14)
    return geo


def cap_top():
    """How high the first cap is between the camshafts."""
    return (train.CAMS['exhaust'][0] + train.CAMS['intake'][0]) / 2 + 14


def _inner():
    spots = []
    for x in [FIRST, *CAPS]:
        r = JOURNAL['first' if x == FIRST else 'rest'] / 2 + 0.03 + (bits.SHELL if x == FIRST else 0)
        (ye, ze), (yi, zi) = train.CAMS['exhaust'], train.CAMS['intake']
        spots += [(x, ye + 14, ze + r + 9, r), (x, yi + 14, zi - r - 9, r)]
    return spots


INNER_CAP_BOLTS = _inner()  # the two of each cap beside its middle. The drawing 119257D has a third size there, for M7


# ---------------------------------------------------------------- Valve train


def valve(name):
    """Stands on its face, with the keepers and the cap that ride along. The retainer is a part of its own."""
    geo, r, long, s = Geo(), L[name]['head'] / 2, L[name]['length'], L['stem'] / 2
    o = Matrix.Identity(4)
    revolve(geo, ST, [(0, 0), (r - 0.9, 0), (r, 0.9), (r, 1.0), (r - 2.2, 3.2), (r * 0.62, 5.2), (s + 3.5, 9), (s + 1, 14), (s, 21), (s, long - 7), (s - 0.5, long - 6.6), (s - 0.5, long - 5.4), (s, long - 5), (s, long - 0.5), (s - 0.5, long), (0, long)], o, 48)
    top = SPRING['top']
    revolve(geo, ST, [(s, top - 4.6), (4.5, top - 4.6), (5.5, top + 3.4), (s, top + 3.4)], o, 24)
    ring(geo, ST, 0, 4.6, long, long + L['cap'], o, 24)
    return geo


RETAINER = size(23, 'published', 'the catalog\'s drawing')
SPRING = size({'low': 62.7, 'top': 99.5, 'free': 51.88, 'wire': 1.45, 'turns': 7.5}, 'guessed', 'free length from the catalog, the rest from the section and by eye')


def spring():
    """Between its seat and the retainer, valve closed. Around z from 0."""
    long, r, w = SPRING['top'] - SPRING['low'], 9.4, SPRING['wire']
    n = SPRING['turns']
    pts = []
    steps = int(n * 14)
    for k in range(steps + 1):
        t = k / 14
        # The first and the last turn lie flat.
        flat = lambda q: max(0.0, min(1.0, q))
        z = w + (long - 2 * w) * flat((t - 0.9) / (n - 1.8))
        pts.append((r * math.cos(2 * math.pi * t), r * math.sin(2 * math.pi * t), z))
    return tube(Geo(), ST, pts, w, 3.6, 7)


def lash(name, x):
    """Stands under a rocker's ball, z up along the lash adjuster."""
    s = train.SIDES[name]
    d = Vector((0, train.ALONG[1], s * train.ALONG[0]))
    a = Vector((1, 0, 0))
    m = Matrix((a, d.cross(a), d)).transposed().to_4x4()
    y, z = train.in_engine(name, L['pivot'])
    m.translation = Vector((x, y, z))
    return m


def adjuster():
    geo, o = Geo(), Matrix.Identity(4)
    ball = [(4 * math.cos(t), 4 * math.sin(t)) for t in [math.radians(d) for d in range(-50, 91, 14)]]
    revolve(geo, ST, [(0, -34), (6, -34), (6, -20), (5.4, -19.5), (5.4, -17.5), (6, -17), (6, -8.5), (4.6, -7.8), (4.2, -5), (2.6, -3.1), *ball[:-1], (0, 4)], o, 28)
    return geo


def rocker(name):
    """Drawn around the ball it turns on: a pressed bridge with a roller on needles. Its pad presses the valve."""
    geo, st, s = Geo(), train.side(name), train.SIDES[name]
    rel = lambda p: Vector((p[1] - L['pivot'][1], s * (p[0] - L['pivot'][0])))  # (y, z)
    roller, pad = rel(st['roller']), rel(st['pad'])
    tip = rel(st['tip'])
    r = L['roller'][2]
    # Both cheeks beside the roller.
    pts = [Vector((-1.5, s * 7)), Vector((6, s * 7.5)), Vector((roller.x + 5.6, roller.y + s * 4)), Vector((roller.x + 5.6, roller.y - s * 4)), Vector((tip.x + 5, tip.y - s * 4.5)), Vector((tip.x + 0.6, tip.y - s * 5)), Vector((roller.x - 6.2, roller.y - s * 3)), Vector((roller.x - 6.2, roller.y + s * 3))]
    for z0 in (-9.8, 7.5):
        slab(geo, ST, pts, 2.3, S(0, 0, z0), (), 0.4)
    # The pad: part of a cylinder around `pad`, whose lowest line lies on the valve's cap.
    down = math.atan2(-train.ALONG[0] * s, -train.ALONG[1])
    R = L['pad']
    curve = [Vector((pad.x + R * math.cos(down + t), pad.y + R * math.sin(down + t))) for t in [math.radians(d) for d in range(-22, 23, 4)]]
    curve += [Vector((pad.x + (R - 3) * math.cos(down + t), pad.y + (R - 3) * math.sin(down + t))) for t in [math.radians(d) for d in range(22, -23, -4)]]
    slab(geo, ST, curve, 14, S(0, 0, -7), (), 0.2)
    # The cup on the ball.
    arc = lambda q, a, b: [(q * math.cos(math.radians(d)), q * math.sin(math.radians(d))) for d in range(a, b, 12 if b > a else -12)]
    revolve(geo, ST, [*arc(4.05, 4, 90), (0, 4.05), (0, 6.4), *arc(6.4, 88, 3)], up() @ turn(-s * L['valveAngle'], 'X'), 24)
    slab(geo, ST, [Vector((3.6, s * 3)), Vector((6.2, s * 6.5)), Vector((6.2, -s * 6)), Vector((4.4, -s * 5.8))], 14, S(0, 0, -7), (), 0.3)
    ring(geo, 'iron-machined', 4.4, r, -6.4, 6.4, S(roller.x, roller.y), 40, 0.6)
    ring(geo, ST, 0, 4.0, -10, 10, S(roller.x, roller.y), 20)
    return geo


LOBE = size(14, 'measured', 'photo')


def camshaft(name):
    """Drawn as it stands with cylinder 1 at the top of its working stroke."""
    y, z = train.CAMS[name]
    geo, o = Geo(), S(y, z)
    shape = train.cam_shape(name)
    for c, x in enumerate(CYL):
        # Each cylinder's cam is the first one's, turned back by when it fires.
        pts = [Vector((r * math.cos(math.radians(a - L['fires'][c] / 2)), r * math.sin(math.radians(a - L['fires'][c] / 2)))) for r, a in shape]
        for s in (-1, 1):
            slab(geo, 'iron-machined', pts, LOBE, o @ shift(z=x + s * L['valveApart'] - LOBE / 2), (), 0.4)
    core = 11.6
    j, q = JOURNAL['first'] / 2, JOURNAL['rest'] / 2
    revolve(geo, FE, [(5, -62), (j, -62), (j, FIRST + 12.4), (j + 5, FIRST + 12.5), (j + 5, FIRST + 16), (core, FIRST + 17), (core, CAPS[3] + 9), (5, CAPS[3] + 9)], o, 48)
    for x in CAPS:
        ring(geo, 'iron-machined', 0, q, x - 9.5, x + 9.5, o, 48)
    # The sensor's wheel at the far end: three humps of different length.
    wheel = []
    for k in range(120):
        t = 360 * k / 120
        high = any(a <= t < b for a, b in ((0, 70), (120, 160), (230, 330)))
        wheel.append(Vector(((20 if high else 15) * math.cos(math.radians(t)), (20 if high else 15) * math.sin(math.radians(t)))))
    slab(geo, FE, wheel, 9, o @ shift(z=CAPS[3] + 9), (), 0.4)
    return geo


def sprocket(teeth, pitch, wheel, x, thick, o, at, hole, windows=0, roller=2.5):
    """A chain wheel. `at` is the angle of a gap, where a pin lies. Pins sit on train.ring's circle."""
    geo, r = Geo(), train.ring(teeth, pitch)
    tip, step = pitch * (0.6 + 1 / math.tan(math.pi / teeth)) / 2 - 0.3, 2 * math.pi / teeth
    pts = []
    for k in range(teeth):
        a = at + k * step
        c = Vector((r * math.cos(a), r * math.sin(a)))
        deep = roller + 0.12
        for i in range(-4, 5):
            t = a + math.pi - i * math.radians(17)
            pts.append(Vector((c.x + deep * math.cos(t), c.y + deep * math.sin(t))))
        m = a + step / 2
        for q in (-0.1, 0.1):
            pts.append(Vector((tip * math.cos(m + q * step), tip * math.sin(m + q * step))))
    holes = [circle(0, 0, hole, 40)]
    if windows:
        for k in range(windows):
            a = 2 * math.pi * k / windows
            holes.append(circle((hole + wheel) / 2 * math.cos(a), (hole + wheel) / 2 * math.sin(a), (wheel - hole) * 0.24, 20))
    return slab(geo, ST, pts, thick, o @ shift(z=x - thick / 2), holes, 0.25)


# ---------------------------------------------------------------- Chains and what guides them

MAIN_LINE, (BOW, BOW_R, _) = train.main_chain()
PUMP_LINE, PUMP_AT = train.pump_chain()
CX, PX = L['chain']['x'], L['pump']['x']


def link(pitch, outer, scale):
    """From its first pin straight up to the next one."""
    geo, plates = Geo(), (3.0, 4.0) if outer else (1.7, 2.7)
    h, n = 3.5 * scale, 8
    shape = [Vector((pitch + h * math.cos(t), h * math.sin(t))) for t in [math.pi * (k / n - 0.5) for k in range(n + 1)]]
    shape += [Vector((pitch / 2, 2.5 * scale)), *[Vector((-h * math.cos(t), h * math.sin(t))) for t in [math.pi * (0.5 - k / n) for k in range(n + 1)]], Vector((pitch / 2, -2.5 * scale))]
    for a, b in (plates, (-plates[1], -plates[0])):
        slab(geo, ST, shape, (b - a) * scale, S(0, 0, a * scale), (), 0.15)
    for end in (0, pitch):
        if outer:
            lathe(geo, ST, [(1.1 * scale, -4.6 * scale), (1.25 * scale, -4.4 * scale), (1.25 * scale, 4.4 * scale), (1.1 * scale, 4.6 * scale)], S(end), 10)
        else:
            ring(geo, ST, 1.4 * scale, 2.5 * scale, -1.65 * scale, 1.65 * scale, S(end), 14, 0.2)
    return geo


def chain(name, line, pitch, count, x, scale):
    for k, ((y, z), a) in enumerate(train.pins(line, pitch, count)):
        kind = f'{name}-{k % 2}'
        moves(f'{name}-link-{k + 1}', 'mount-engine', (x, y, z), None if kind in meshes else link(pitch, k % 2, scale), kind, a)


def beside(line, a, b, off0, off1):
    """An outline along a stretch of a chain's line, between two distances to its right-hand side."""
    pts = [p for p in line[a:b]]
    out0, out1 = [], []
    for k in range(len(pts)):
        p, q = pts[max(0, k - 1)], pts[min(len(pts) - 1, k + 1)]
        way = Vector((q[0] - p[0], q[1] - p[1])).normalized()
        side = Vector((way.y, -way.x))
        here = Vector(pts[k])
        out0.append(here + side * off0(k / (len(pts) - 1)))
        out1.append(here + side * off1(k / (len(pts) - 1)))
    return out0 + out1[::-1]


def rear_part():
    """Where the timing chain's slack side runs over the slipper: from, to, as places in its line."""
    near = [k for k, p in enumerate(MAIN_LINE) if abs(math.dist(p, BOW) - BOW_R) < 0.02]
    return near[0], near[-1]


def slipper():
    """The bent plastic rail that the tensioner presses against the chain."""
    a, b = rear_part()
    a, b = a + 10, b - 26
    geo = Geo()
    line = MAIN_LINE[a:b:5]
    # The chain runs up at the rear, and the rail lies outside its loop.
    slab(geo, 'plastic-black', beside(line, 0, len(line), lambda t: 3.7, lambda t: 7.5), 9.6, S(0, 0, CX - 4.8), (), 0.4)
    for x, wide in ((CX - 6.9, 2), (CX + 4.7, 0.6)):
        slab(geo, 'plastic-black', beside(line, 0, len(line), lambda t: 1.6, lambda t: 8.5), wide, S(0, 0, x), (), 0.2)
    deep = lambda t: 9 + 22 * math.sin(math.pi * min(1, 0.12 + t * 0.95)) ** 0.8
    slab(geo, 'plastic-black', beside(line, 0, len(line), lambda t: 7, deep), 3, S(0, 0, CX - 1.5), (), 0.4)
    slab(geo, 'plastic-black', beside(line, 0, len(line), lambda t: deep(t) - 4, deep), 9.6, S(0, 0, CX - 4.8), (), 0.4)
    low = Vector(beside(line, 0, len(line), lambda t: 14, deep)[0])
    ring(geo, 'plastic-black', 5.1, 9, CX - 7, CX + 5, S(low.x, low.y), 28)
    return geo, low


def front_guide():
    """The straight rail on the tight side."""
    geo = Geo()
    c, r = train.CRANK, train.ring(L['chain']['crank'], 8)
    i = train.CAMS['intake'], train.ring(L['chain']['cam'], 8)
    top, low = train.outside(i, (c, r))
    t, l = Vector(top), Vector(low)
    line = [tuple(t.lerp(l, k / 20)) for k in range(2, 20)]
    slab(geo, 'plastic-black', beside(line, 0, 18, lambda q: -3.7, lambda q: -7), 9.6, S(0, 0, CX - 4.8), (), 0.4)
    for x, wide in ((CX - 6.9, 2), (CX + 4.7, 0.6)):
        slab(geo, 'plastic-black', beside(line, 0, 18, lambda q: -1.6, lambda q: -9), wide, S(0, 0, x), (), 0.2)
    slab(geo, 'steel-galvanized', beside(line, 0, 18, lambda q: -7, lambda q: -13 - 9 * math.sin(math.pi * q)), 3, S(0, 0, CX + 1.8), (), 0.4)
    return geo


def top_guide():
    geo = Geo()
    e, i = train.CAMS['exhaust'], train.CAMS['intake']
    y = max(e[0], i[0]) + train.ring(L['chain']['cam'], 8)
    mid = (e[1] + i[1]) / 2
    slab(geo, 'plastic-black', outline([(mid - 20, y + 3.8), (mid + 20, y + 3.8), (mid + 20, y + 7), (mid - 20, y + 7)]), 14, S(0, 0, CX - 7), (), 0.5)
    slab(geo, 'steel-galvanized', outline([(mid - 17, y + 7.1), (mid + 17, y + 7.1), (mid + 17, y + 9), (mid - 17, y + 9)]), 30, S(0, 0, CX - 6), (), 0.4)
    slab(geo, 'steel-galvanized', outline([(mid - 17, y - 24), (mid + 17, y - 24), (mid + 17, y + 9), (mid - 17, y + 9)]), 2, S(0, 0, CX + 24), [[Vector((y - 14 + p.x, mid + s * 10 + p.y)) for p in circle(0, 0, 3.4, 14)] for s in (1, -1)], 0.3)
    return geo


def tensioner():
    """Bolted on from outside at the rear: housing, ratchet, and the plunger that presses the slipper."""
    geo = Geo()
    a, b = rear_part()
    k = (a + b) // 2 + 14
    p, q = MAIN_LINE[k - 1], MAIN_LINE[k + 1]
    way = Vector((q[0] - p[0], q[1] - p[1])).normalized()
    # Pushes from the rear, square to the chain.
    out = Vector((-way.y, way.x))
    out = out if out.y < 0 else -out
    spot = Vector(MAIN_LINE[k]) + out * 31.8
    m = S(spot.x, spot.y, CX) @ turn(math.degrees(math.atan2(out.y, out.x))) @ turn(90, 'Y')
    far = max(4.0, (spot.y + 72) / -out.y)
    lathe(geo, ST, [(6, 0), (6.5, 0.5), (6.5, far + 2)], m, 24)
    return geo, spot, out, m, far


def pump_guide():
    """The orange arm with its spring beside the oil pump's chain."""
    geo = Geo()
    c, r = train.CRANK, train.ring(L['pump']['crank'], L['pump']['pitch'])
    there, q = PUMP_AT, train.ring(L['pump']['pump'], L['pump']['pitch'])
    a, b = (Vector(p) for p in train.outside((c, r), (there, q)))
    line = [tuple(a.lerp(b, k / 10)) for k in range(0, 9)]
    pts = beside(line, 0, 9, lambda t: 3.4, lambda t: 10 + 16 * math.sin(math.pi * min(1, 0.9 - t * 0.75)))
    slab(geo, 'plastic-orange', pts, 7, S(0, 0, PX - 3.8), (), 0.6)
    pivot = Vector(pts[-1]) + Vector((8, 4))
    ring(geo, 'plastic-orange', 4.1, 9, PX - 4, PX + 5, S(pivot.x, pivot.y), 28)
    return geo, pivot


# ---------------------------------------------------------------- Front of the crank, cover, flywheel


def sensor_plate():
    pts = []
    for k in range(36):
        a = 2 * math.pi * k / 36
        gone = k in (0, 1)
        for r, t in ((42, -0.5), (42 if gone else 45, -0.22), (42 if gone else 45, 0.22), (42, 0.5)):
            pts.append(Vector((r * math.cos(a + t * math.pi / 18), r * math.sin(a + t * math.pi / 18))))
    holes = [circle(0, 0, 16.05, 40)] + [circle(27 * math.cos(k * math.pi / 4), 27 * math.sin(k * math.pi / 4), 4.5, 16) for k in range(8)]
    return slab(Geo(), ST, pts, 2, S(CY, CZ, -79.6), holes, 0.2)


PULLEY = size({'r': 73, 'x0': -136, 'x1': -109}, 'measured', 'a photo, beside the sensor plate')


def pulley():
    """No belt runs on it in the hybrid, but it's the usual one: a hub, five spokes, rubber, and a ring with grooves that damps the crank."""
    geo, o, (r, a, b) = Geo(), S(CY, CZ), PULLEY.values()
    grooves = []
    for k in range(6):
        x = b - 3 - k * 3.56
        grooves += [(r - 0.6, x), (r - 3.4, x - 1.78)]
    revolve(geo, 'paint-black', [(r - 14, b), (r, b), *grooves, (r, b - 25.5), (r, a), (r - 14, a)], o, 96)
    revolve(geo, 'rubber', [(r - 17, b - 1), (r - 14.1, b - 1), (r - 14.1, a + 1), (r - 17, a + 1)], o, 72)
    revolve(geo, 'paint-black', [(r - 24, b - 1), (r - 17.1, b - 1), (r - 17.1, a + 1), (r - 24, a + 1)], o, 72)
    windows = [[Vector((q * math.cos(k * 2 * math.pi / 5 + t), q * math.sin(k * 2 * math.pi / 5 + t))) for q, t in ((27, -0.38), (46, -0.48), (46, 0.48), (27, 0.38))] for k in range(5)]
    slab(geo, 'paint-black', circle(0, 0, r - 23.5, 72), 7, o @ shift(z=a + 9), [circle(0, 0, 16.1, 40), *windows], 0.8)
    revolve(geo, 'iron-machined', [(16.05, a + 4), (19, a + 4), (19, -89.4), (16.05, -89.4)], o, 48)
    return geo


def pulley_bolt():
    geo = Geo()
    place = S(CY, CZ, PULLEY['x0'] + 4) @ turn(180, 'X')
    ring(geo, ST, 7.2, 21, 0, 5, place, 40)
    return fastener(geo, place @ shift(z=5), 22, 12, 14, 48, 26)


COVER = [(-118, -0.4), (-104, -30), (-96, -62), (-92, DECK), (-90, -250), (-96, -330), (-96, -405), (-82, -456), (-44, -503), (72, -503), (98, -468), (104, -400), (98, -320), (100, -262), (126, -288), (132, -274), (112, -246), (106, -196), (119, -132), (132, -98), (146, -60), (150, -0.4)]

CHEST_ROOM = [(-104, 8), (-93, -34), (-85, -64), (-81, -164), (-79, -250), (-85, -330), (-85, -402), (-73, -448), (-37, -492), (66, -492), (87, -460), (93, -398), (87, -320), (84, -250), (94, -200), (108, -128), (120, -92), (134, -56), (137, 8)]


PUMP_HOUSE = size((-372, 188), 'guessed', 'y and z of the pump\'s shaft, ± 25: the drawing 165705C shows the housing at the cover\'s front, and the block\'s front wall leaves no room behind 188')


PUMP_LONG = size(-22, 'measured', 'where the thermostat\'s housing begins: photos of a used pump with that housing on it have only the pump\'s own depth between the two, ± 10')


def timing_cover():
    """Closes the chains' chest from cover rim to pan. Its edge carries the bolts, and a round window holds the crank's seal."""
    body = [plate(COVER, -76, FRONT - 0.2, 1), plate([(p.x, p.y) for p in kit.shrink([Vector((z, y)) for z, y in COVER], 3)], -104, -72, 3)]
    # Its upper end bulges around the intake camshaft's timing gear.
    upper = lambda more: [(-108 + more, -0.3 + more * 4), (-98 + more, -40), (-90 + more, -70 + more), (126 - more, -78 + more), (140 - more, -56), (143 - more, -0.3 + more * 4)]
    body.append(plate(upper(0), -129, -90, 4))
    body += [solid(36, -107, -80, S(CY, CZ)), solid(7, -104, FRONT - 0.2, S(-120, -96), None, 20)]
    edge = bolt_line()
    body += [solid(8.5, -84, FRONT - 0.2, S(y, z), None, 20) for z, y in edge]
    # Ribs around the seal, and the round boss of the camshaft timing's oil valve.
    for k in range(6):
        body.append(Geo().put(box(Geo(), AL, 34, 78, -2, 2, -106.5, -98, 1), S(CY, CZ) @ turn(40 + 56 * k)))
    # The electric water pump sits at the front of it.
    body += [solid(34, -118, -86, S(-292, 74), 30), solid(15, -122, -100, S(-246, 92))]
    # The pad for the oil filter's bracket, behind the chest: its outline in the bay's millimeters, as assemblies/oil has it.
    back = (ENGINE_BAY.inverted() @ Vector((0, y, z)) for y, z in ((299, 46), (326, 48), (346, 64), (402, 97), (402, 118), (310, 146), (299, 134)))
    body.append(plate([(p.z, p.y) for p in back], -104, FRONT - 0.2, 3))
    # The water pump's housing, in front of the block: the pump closes its right end, and the thermostat's housing its left one (assemblies/cooling).
    y, z = PUMP_HOUSE
    body += [solid(47, -91.5, PUMP_LONG - 0.5, S(y, z)), solid(66, -91.5, -80, S(y, z)), block_of(-91, FRONT - 0.2, y - 44, y + 44, 96, z, 4)]
    cuts = [plate(CHEST_ROOM, -98.5, FRONT + 5, 2), plate(upper(5), -124, -90, 3), solid(25, -120, -60, S(CY, CZ)), solid(24, -112, -90, S(-292, 74))]
    cuts += [solid(3.4, -90, FRONT + 5, S(y, z), None, 14) for z, y in edge]
    cuts.append(solid(41, -98.5, -60, S(CY, CZ)))
    cuts.append(solid(29, -95, PUMP_LONG + 3, S(y, z)))
    # From the pump's room up to the block, outside the chest.
    v, w = INLET_AT
    up_, over = (-77.5, y + 30, z - 16), (-77.5, v, w)
    body += drill([up_, over], 13.5, 0) + drill([over, (FRONT - 0.2, v, w)], 15, 0) + [solid(14, -91, -76, S(v, w)), solid(14, 0, 8, toward(over, Vector(over) - Vector(up_)))]
    cuts += drill([(-77.5, y + 14, z - 8), over], 9, 3) + drill([over, (-60, v, w)], 9.5, 0)
    # The oil's two ways: from the pump's post to the filter bracket, and back from it to the block.
    p, q = OIL_POST
    a, b = (-96, p, q), (-96, *RING_LOW[1:])
    body += drill([a, b], 9.5, 3)
    cuts += drill([a, b], 5, 2) + [solid(5.2, -101, -80, S(p, q), None, 20), solid(5, -112, -92, S(*RING_LOW[1:]), None, 20)]
    c, d, e = (-93, *RING_HIGH[1:]), (-88, -396, GALLERY[1]), (-86, *GALLERY)
    body += drill([c, d, e], 10.5, 3) + [solid(12, -98, FRONT - 0.2, S(*GALLERY))]
    cuts += drill([c, d, e], 5, 2) + [solid(5, -112, -88, S(*RING_HIGH[1:]), None, 20), solid(5.5, -90, FRONT + 5, S(*GALLERY), None, 20)]
    geo = cast(Geo(), AL, body, 45000, cuts, 1.8, 2)
    # The first of the two runs through the chains' room, whose cut would open it: so it's set in.
    a, b = (-96, *OIL_POST), (-96, -448.7, -90)
    carve(geo, AL, [*drill([a, b], 9, 3), solid(12.5, -101, -87, S(*OIL_POST))], [*drill([a, (-96, *RING_LOW[1:])], 5, 2), solid(5.2, -101.5, -80, S(*OIL_POST), None, 20)])
    c, d = (-93, *RING_HIGH[1:]), (-88, -396, GALLERY[1])
    carve(geo, AL, [*drill([c, d], 8.6, 0), solid(9.5, -101, -83, S(*RING_HIGH[1:]))], [*drill([c, d], 5, 9), solid(5, -112, -88, S(*RING_HIGH[1:]), None, 20)])
    # Liquid gasket along its edge, and around the water's way into the block. The oil's way has an O-ring, `oil-way-ring`.
    rim, hole = [(p.x, p.y) for p in kit.shrink([Vector((z_, y_)) for z_, y_ in COVER], 0.4)], CHEST_ROOM
    open_ = block_of(-90, -50, -14, 10, -94, 130, 0)
    carve(geo, 'rubber', [plate(rim, FRONT - 3.4, FRONT + 3, 0.01)], [plate(hole, FRONT - 5, FRONT + 5, 0.01), open_])
    for (v, w), r0, r1 in ((INLET_AT, 9.8, 14),):
        revolve(geo, 'rubber', [(r0, FRONT - 3), (r1, FRONT - 3), (r1, FRONT + 2.6), (r0, FRONT + 2.6)], S(v, w), 32)
    return geo


def bolt_line():
    """Places for the cover's bolts along its edge, every 62 mm."""
    pts = [Vector(p) for p in COVER]
    mid = kit.shrink(pts, 6)
    out, gone = [], 0.0
    for p, q in zip(mid, mid[1:]):
        far = (q - p).length
        while gone < far:
            spot = p.lerp(q, gone / far)
            # At the very top, the head cover's flange needs the room.
            if spot.y < -14:
                out.append(tuple(spot))
            gone += 58
        gone -= far
    return out


def cover_bolts():
    geo = Geo()
    for z, y in bolt_line():
        bolt(geo, S(y, z, -84) @ turn(180, 'X'), 8, 32, 12, 17)
    return geo


def front_seal():
    geo = Geo()
    ring(geo, 'rubber', 19.02, 25, -106, -100, S(CY, CZ), 56, 0.6)
    return geo


FLY = size({'r': 134, 'x0': 329, 'x1': 356}, 'measured', 'section of the transaxle')


def flywheel():
    """A thin disc with eight spokes and a heavy rim, which the damper bolts onto."""
    geo, o = Geo(), S(CY, CZ)
    windows = [[Vector((q * math.cos(k * math.pi / 4 + t), q * math.sin(k * math.pi / 4 + t))) for q, t in ((50, -0.2), (103, -0.27), (103, 0.27), (50, 0.2))] for k in range(8)]
    bolts = [circle(29.5 * math.cos(k * math.pi / 4 + 0.39), 29.5 * math.sin(k * math.pi / 4 + 0.39), 5.4, 16) for k in range(8)]
    slab(geo, FE, circle(0, 0, 108, 96), 6, o @ shift(z=329.2), [circle(0, 0, 14, 40), *bolts, *windows], 0.6)
    taps = [Vector((118.5 * math.cos(2 * math.pi * k / 6 + 0.3), 118.5 * math.sin(2 * math.pi * k / 6 + 0.3))) for k in range(6)]
    slab(geo, FE, circle(0, 0, FLY['r'], 144), 24, o @ shift(z=329.2 + 3), [circle(0, 0, 105, 96), *[[t + p for p in circle(0, 0, 4.1, 14)] for t in taps]], 1)
    return geo


def flywheel_bolts():
    geo = Geo()
    for k in range(8):
        a = k * math.pi / 4 + 0.39
        bolt(geo, S(CY, CZ) @ shift(29.5 * math.cos(a), 29.5 * math.sin(a), 335.3), 10, 20, 14, 18)
    return geo


def rear_seal():
    geo = Geo()
    ring(geo, 'rubber', 40.02, 44.2, 319, 326, S(CY, CZ), 64, 0.6)
    return geo


# ---------------------------------------------------------------- Oil pump


def oil_pump():
    """In the lower crankcase, below the crank's nose: housing, the strainer with its pipe, and the post that leads into the timing cover. Its two rotors aren't drawn, only their room."""
    y, z = PUMP_AT
    body = [solid(36, -62, -38, S(y, z)), solid(13, -66, -37, S(y, z)), solid(15, -60, -38, S(y + 6, z - 44)), solid(9, -60, -40, S(y + 28, z + 26), None, 20), solid(9, -60, -40, S(y - 30, z - 22), None, 20), solid(8, -95, -50, S(*OIL_POST))]
    cuts = [solid(6.2, -70, -20, S(y, z), None, 20), solid(25, -57, -44, S(y, z)), solid(4.6, -100, -46, S(*OIL_POST), None, 20)]
    cuts += drill([(-50, y, z - 14), (-50, *OIL_POST)], 5.5, 2) + drill([(-50, y - 6, z - 14), (-40, y - 14, z - 24), (-26, y - 25, z - 28)], 7, 1)
    body += drill([(-44, y - 10, z - 20), (-28, y - 23, z - 27)], 12, 0)
    # The relief valve's bore: oil at too high a pressure pushes its piston down, and gets out at its side.
    down = bits.relief(HERE_)
    body.append(solid(11.5, 28, 71, down, None, 28))
    cuts += [*drill([down @ Vector((-13, 0, 20)), down @ Vector((0, 0, 34))], 3, 2), solid(6.1, 35, 80, down, None, 28), solid(3, 0, 14, toward(down @ Vector((0, 0, 47)), down.to_3x3() @ Vector((0, 1, 0))), None, 16)]
    geo = cast(Geo(), AL, body, 9000, cuts, 1.6, 3)
    # The bearings of its shaft, in front of the rotors and behind them.
    for a in (-61.5, -43.8):
        revolve(geo, 'copper', [(5.95, a), (9.5, a), (9.5, a + 4.2), (5.95, a + 4.2)], S(y, z), 32)
    # The rubber around the post, where it goes into the cover.
    revolve(geo, 'rubber', [(7.4, -90), (11.6, -90), (11.6, -86.6), (7.4, -86.6)], S(*OIL_POST), 24)
    hose(geo, [(-40, y - 14, z - 24), (-20, y - 30, z - 30), (6, y - 52, z - 26), (22, y - 74, z - 18), (24, y - 88, z - 16)], 17, 1.5, ST, 6, 18)
    revolve(geo, 'plastic-black', [(7.6, 0.5), (12, 0), (30, -12), (32, -22), (30, -24), (28.6, -22), (28, -13), (11, -2.5), (7.6, -2)], up(24, y - 84, z - 16), 28)
    return geo


def pump_shaft():
    y, z = PUMP_AT
    geo = ring(Geo(), ST, 0, 6, -72.4, -30, S(y, z), 24)
    return bolt(geo, S(y, z, PX - 3.2) @ turn(180, 'X'), 6, 6, 10, 14)


# ---------------------------------------------------------------- Putting it together


def build():
    meshes.clear()
    begin((0, 0, 0))
    top, m = 'engine-core', 'mount-engine'
    node(top, None, (0, 0, 0))
    mounted(m, top, ENGINE, (0, 0, 0), (0, 1, 0))
    out = lambda x=0.0, y=0.0, z=0.0: [x, y, z]
    mid = 131.25

    still('cylinder-block', m, (mid, -280, BORES), cylinder_block(), out=out())
    for k, x in enumerate(MAINS, 1):
        still(f'main-bearing-{k}', m, (x, CY, CZ), shells(24.01, 25.99, MAIN['wide'], x, S(CY, CZ)), out=out(0, -0.1))
        still(f'main-bearing-cap-{k}', m, (x, CY - 18, CZ), main_cap(x), out=out(0, -0.42))
        still(f'main-bearing-cap-bolts-{k}', f'main-bearing-cap-{k}', (x, CY - 24, CZ), main_cap_bolts(x), out=out(0, -0.06))
    still('crankcase-lower', m, (100, -470, 15), lower_crankcase(), out=out(0, -0.62))
    still('oil-pan', m, (36, -570, 21), lower_pan(), out=out(0, -0.76))

    moves('crankshaft', m, (mid, CY, CZ), crankshaft(), out=out(0, -0.24))
    c = L['chain']
    links = train.pins(MAIN_LINE, c['pitch'], c['links'])
    gap = train.gap_at(train.CRANK, train.ring(c['crank'], 8), links)
    still('crank-sprocket', 'crankshaft', (CX, CY, CZ), sprocket(c['crank'], 8, 20, CX, 2.9, S(CY, CZ), gap, 16.05).put(ring(Geo(), ST, 16.05, 19, CX + 1.5, -80, S(CY, CZ)), Matrix.Identity(4)), out=out(-0.12))
    small = train.pins(PUMP_LINE, L['pump']['pitch'], L['pump']['links'])
    gap = train.gap_at(train.CRANK, train.ring(L['pump']['crank'], 6.35), small)
    still('oil-pump-drive-gear', 'crankshaft', (PX, CY, CZ), sprocket(L['pump']['crank'], 6.35, 20, PX, 2.2, S(CY, CZ), gap, 16.05, 0, 2.0), out=out(-0.05))
    still('crank-sensor-plate', 'crankshaft', (-79, CY, CZ), sensor_plate(), out=out(-0.085))
    still('crank-pulley', 'crankshaft', (-122, CY, CZ), pulley(), out=out(-0.34))
    still('crank-pulley-bolt', 'crank-pulley', (-136, CY, CZ), pulley_bolt(), out=out(-0.08))
    still('flywheel', 'crankshaft', (340, CY, CZ), flywheel(), out=out(0.14))
    still('flywheel-bolts', 'flywheel', (334, CY, CZ), flywheel_bolts(), out=out(0.07))

    kit_piston, kit_rings, kit_pin = piston(), piston_rings(), wrist_pin()
    snap, bush, screws = bits.pin_rings(WRIST['long']), bits.rod_bush(L['rod'], PIN['wide'] / 2), bits.rod_bolts(bolt, turn, shift)
    body, cap = rod_half(False), rod_half(True)
    for k, (x, a) in enumerate(zip(CYL, THROWS), 1):
        high, lean = train.pin_height(a)
        spot = (x, CY + high, BORES)
        name = f'piston-{k}'
        moves(name, m, spot, kit_piston, 'piston', out=out(0, 0.3 if k in (1, 4) else 0.36))
        at = ENGINE @ Vector(spot)
        for part, geo in (('piston-rings', kit_rings), ('piston-pin', kit_pin), ('piston-pin-rings', snap)):
            if part not in meshes:
                meshes[part] = node(f'{part}-{k}', name, at, placed(geo, shift(*spot))).data
            else:
                node(f'{part}-{k}', name, at, mesh=meshes[part])
        # The rod's node sits on the piston's pin, and never turns at rest. So its look leans instead.
        moves(f'connecting-rod-{k}', name, spot)
        for part, geo in (('look-connecting-rod', body), ('connecting-rod-cap', cap), ('connecting-rod-bolts', screws), ('connecting-rod-bush', bush), ('rod-bearing', shells(22.01, 23.49, PIN['wide'] - 4.8, 0, Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))))):
            if part not in meshes:
                thing = node(f'{part}-{k}', f'connecting-rod-{k}', at, placed(geo, shift(*spot) @ shift(y=-L['rod'])))
                meshes[part] = thing.data
            else:
                thing = node(f'{part}-{k}', f'connecting-rod-{k}', at, mesh=meshes[part])
            thing.rotation_euler = (lean, 0, 0)

    still('head-gasket', m, (mid, DECK, BORES), head_gasket(), out=out(0, 0.44))
    still('cylinder-head', m, (mid, -110, BORES), cylinder_head(), out=out(0, 0.52))
    still('cylinder-head-bolts', m, (mid, -95, BORES), head_bolts(), out=out(0, 0.95))
    still('camshaft-housing', m, (mid, -30, BORES), camshaft_housing(), out=out(0, 1.02))
    for k, x in enumerate([FIRST, *CAPS], 1):
        still(f'camshaft-cap-{k}', m, (x, -10, BORES), cam_cap(x, k == 1), out=out(0, 1.32))
    (yi, zi), (ye, ze) = train.CAMS['intake'], train.CAMS['exhaust']
    gap_i, gap_e = (train.gap_at(p, train.ring(c['cam'], 8), links) for p in (train.CAMS['intake'], train.CAMS['exhaust']))
    moves('camshaft-exhaust', m, (mid, ye, ze), camshaft('exhaust'), out=out(0, 1.2))
    wheel = sprocket(c['cam'], 8, 40, CX, 2.9, S(ye, ze), gap_e, 6, 6)
    ring(wheel, ST, 6, 18, CX + 1.4, -62.1, S(ye, ze))
    bolt(wheel, S(ye, ze, CX - 1.6) @ turn(180, 'X'), 10, 40, 14, 26)
    still('camshaft-exhaust-sprocket', 'camshaft-exhaust', (CX, ye, ze), wheel, out=out(-0.14))
    # The timing gear turns with the chain, and the intake camshaft can run ahead of it.
    moves('camshaft-timing-gear', m, (-90, yi, zi), timing_gear(gap_i), out=out(-0.14, 1.2))
    moves('camshaft-intake', 'camshaft-timing-gear', (-90, yi, zi), camshaft('intake').put(gear_vanes(), Matrix.Identity(4)), out=out(0.14))

    for name in train.SIDES:
        w = leaning(name, 0)
        way = w.to_3x3() @ Vector((0, 0, 1))
        group = f'mount-valves-{name}'
        mounted(group, top, ENGINE, w.translation, way)
        one, coil, arm, foot = valve(name), spring(), rocker(name), adjuster()
        pressed = {'seat': (bits.seat(L[name]['head']), 0.44), 'guide': (bits.guide(L), 0.62)}
        plate_ = bits.retainer(SPRING['top'], RETAINER)
        py, pz = train.in_engine(name, L['pivot'])
        for k, x in enumerate(VALVE_X):
            tag = f'{name}-{k // 2 + 1}{"ab"[k % 2]}'
            stand = leaning(name, x)
            at = ENGINE @ stand
            node(f'valve-{tag}', group, at.translation, out=out(0, 0.68, 0.06 * train.SIDES[name]))
            key = f'valve-{name}'
            if key not in meshes:
                meshes[key] = node(f'look-valve-{tag}', f'valve-{tag}', at.translation, Geo().put(one, at)).data
            else:
                node(f'look-valve-{tag}', f'valve-{tag}', at.translation, mesh=meshes[key])
            key = f'retainer-{name}'
            if key not in meshes:
                meshes[key] = node(f'valve-retainer-{tag}', f'valve-{tag}', at.translation, Geo().put(plate_, at), out=out(0, 0.16)).data
            else:
                node(f'valve-retainer-{tag}', f'valve-{tag}', at.translation, mesh=meshes[key], out=out(0, 0.16))
            for kind, (shape, high) in pressed.items():
                part, key = f'valve-{name}-{kind}-{tag.split("-")[1]}', f'{kind}-{name}'
                if key not in meshes:
                    meshes[key] = node(part, group, at.translation, Geo().put(shape, at), out=out(0, high)).data
                else:
                    node(part, group, at.translation, mesh=meshes[key], out=out(0, high))
            foot_at = at @ shift(z=SPRING['low'])
            node(f'valve-spring-{tag}', group, foot_at.translation, out=out(0, 0.8, 0.06 * train.SIDES[name]))
            key = f'spring-{name}'
            if key not in meshes:
                meshes[key] = node(f'look-valve-spring-{tag}', f'valve-spring-{tag}', foot_at.translation, Geo().put(coil, foot_at)).data
            else:
                node(f'look-valve-spring-{tag}', f'valve-spring-{tag}', foot_at.translation, mesh=meshes[key])
            moves(f'rocker-{tag}', m, (x, py, pz), arm, f'rocker-{name}', out=out(0, 0.88, 0.08 * train.SIDES[name]))
            key, l = f'adjuster-{name}', ENGINE @ lash(name, x)
            if key not in meshes:
                meshes[key] = node(f'lash-adjuster-{tag}', group, l.translation, Geo().put(foot, l), out=out(0, 0.72, 0.1 * train.SIDES[name])).data
            else:
                node(f'lash-adjuster-{tag}', group, l.translation, mesh=meshes[key], out=out(0, 0.72, 0.1 * train.SIDES[name]))

    chain('timing-chain', MAIN_LINE, c['pitch'], c['links'], CX, 1)
    chain('oil-pump-chain', PUMP_LINE, L['pump']['pitch'], L['pump']['links'], PX, 0.79)
    rail, low = slipper()
    still('chain-slipper', m, (CX, low.x, low.y), rail, out=out(-0.2))
    still('chain-guide-front', m, (CX, -200, 60), front_guide(), out=out(-0.2))
    still('chain-guide-top', m, (CX, 22, BORES), top_guide(), out=out(-0.2))
    plunger, spot, way, stand, far = tensioner()
    still('chain-tensioner', m, (CX, spot.x, spot.y), plunger, out=out(-0.1, 0, -0.2))
    arm, pivot = pump_guide()
    still('oil-pump-chain-guide', m, (PX, pivot.x, pivot.y), arm, out=out(-0.16))
    py, pz = PUMP_AT
    still('oil-pump', m, (-50, py, pz), oil_pump(), out=out(0, -0.5))
    shaft_ = pump_shaft()
    gap = train.gap_at(PUMP_AT, train.ring(L['pump']['pump'], 6.35), small)
    shaft_.put(sprocket(L['pump']['pump'], 6.35, 20, PX, 2.2, S(py, pz), gap, 6.05, 0, 2.0), Matrix.Identity(4))
    moves('oil-pump-gear', m, (PX, py, pz), shaft_, out=out(-0.1, -0.5))

    still('timing-cover', m, (-90, -240, BORES), timing_cover(), out=out(-0.42))
    still('timing-cover-bolts', 'timing-cover', (-84, -240, BORES), cover_bolts(), out=out(-0.06))
    still('crank-front-seal', m, (-103, CY, CZ), front_seal(), out=out(-0.5))
    still('crank-rear-seal', m, (322, CY, CZ), rear_seal(), out=out(0.1))
    bits.around(HERE_, m)


VVT = size({'r': 42, 'x0': -115, 'x1': -87}, 'measured', 'a photo, beside the chain')


def timing_gear(gap):
    """The housing that the chain turns, with four chambers inside, closed by a plate with four bolts."""
    y, z = train.CAMS['intake']
    o = S(y, z)
    geo = sprocket(L['chain']['cam'], 8, 40, CX, 2.9, o, gap, 18)
    r = VVT['r']
    rooms = []
    for k in range(4):
        a = k * math.pi / 2
        rooms += [Vector((q * math.cos(a + t), q * math.sin(a + t))) for q, t in ((20.2, -0.62), (36, -0.56), (36, -0.3), (36, 0.0), (36, 0.3), (36, 0.56), (20.2, 0.62))]
    slab(geo, ST, circle(0, 0, r, 96), 20, o @ shift(z=-112), [rooms], 0.4)
    slab(geo, ST, circle(0, 0, r, 96), 5, o @ shift(z=-91.9), [circle(0, 0, 18, 48)], 0.4)
    slab(geo, ST, circle(0, 0, r, 96), 3, o @ shift(z=-115.1), [circle(0, 0, 11, 40)], 0.4)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        bolt(geo, o @ shift(31 * math.cos(a), 31 * math.sin(a), -115.3) @ turn(180, 'X'), 6, 20, 10, 13)
    return geo


def gear_vanes():
    """The four-winged rotor inside, bolted to the camshaft. Oil on one side or the other of its wings turns it against the housing."""
    y, z = train.CAMS['intake']
    o, geo = S(y, z), Geo()
    pts = []
    for k in range(4):
        a = k * math.pi / 2
        # At rest it stands against the late end of its room, and has the cam's 20.5 degrees ahead of it, and a bit more.
        pts += [Vector((q * math.cos(a + t), q * math.sin(a + t))) for q, t in ((19.9, -0.55), (19.9, -0.5), (35.8, -0.5), (35.8, -0.18), (19.9, -0.12), (19.9, 0.4))]
    slab(geo, ST, pts, 19.4, o @ shift(z=-111.6), [circle(0, 0, 5.2, 24)], 0.3)
    ring(geo, ST, 5.2, 17.6, -92.3, -62.1, o, 48)
    bolt(geo, o @ shift(z=-111.8) @ turn(180, 'X'), 10, 60, 14, 20)
    return geo


MEANT = [
    *bits.MEANT,
    *(('timing-cover$', one) for one in ('water-pump-bolt', 'water-pump-long-bolt', 'water-pump-gasket', 'water-inlet-bolt', 'water-inlet-gasket')),
    ('oil-pump$', 'timing-cover$'), ('flywheel$', 'input-damper-bolts'), ('flywheel$', 'look-input-damper'),
    # Bolts in their threads, and what's pressed, splined, or clamped onto each other.
    ('main-bearing-', ''), ('cylinder-head-bolts', ''), ('timing-cover-bolts', ''), ('flywheel-bolts', ''), ('camshaft-cap-', 'camshaft-housing'), ('camshaft-cap-', 'cylinder-head'), ('crank-pulley-bolt', ''),
    ('connecting-rod-cap-', 'look-connecting-rod-'), ('rod-bearing-', ''), ('piston-rings-', 'look-piston-'), ('piston-pin-', 'look-piston-'), ('crank-front-seal', ''), ('crank-rear-seal', ''),
    ('timing-chain-link-', 'timing-chain-link-'), ('look-timing-chain-link-', 'look-timing-chain-link-'), ('look-oil-pump-chain-link-', 'look-oil-pump-chain-link-'), ('look-valve-', 'look-valve-spring-'),
    ('lash-adjuster-', 'look-rocker-'), ('lash-adjuster-', 'cylinder-head'), ('look-crankshaft', 'crank-'), ('look-crankshaft', 'flywheel'), ('look-crankshaft', 'oil-pump-drive-gear'), ('look-camshaft-exhaust', 'camshaft-exhaust-sprocket'),
]

_turn = [{'crankshaft-turn': k * 10} for k in range(72)]
CYCLES = {
    'two turns of the crank, intake late': _turn,
    'two turns of the crank, intake early': [{**one, 'camshaft-intake-shift': L['shift']} for one in _turn],
}

if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'engine-core.glb'))
