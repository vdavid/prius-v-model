"""
Everything that holds or moves coolant in a Prius Plus (ZVW40): the engine's radiator with its fans, tank, pump, thermostat, and
hoses, and the hybrid system's own loop with its small radiator, pump, and hoses. Its tank is in assemblies/inverter.

    blender/make.sh cooling

All in the bay's millimeters (blender/bay.py): x to the car's left, y up, z to the front from the front axle. `ENGINE` leads there from
the engine's own axes. ROUTES has every hose, and how sure its way is.
"""
import importlib.util
import json
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
from bay import ENGINE, bolts, clamps, drum, hose, knurled, neck, part, pillow, plug, rod, screwed, stack, tab, toward, vessel
import details as D
from kit import Geo, begin, box, carve, cast, circle, fillet, finish, lathe, loft, node, rect, revolve, shrink, size, slab, spline

_spec = importlib.util.spec_from_file_location('inverter_build', os.path.join(HERE, '../inverter/build.py'))
_inverter = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_inverter)
INV, PORT = _inverter.INV, _inverter.PORT
# The transaxle's coolant pipes, and its drain.
with open(os.path.join(HERE, '../transaxle/layout.json'), encoding='utf8') as _file:
    TRANSAXLE = json.load(_file)['coolant']

BLACK, RUB, ALU, FINS = 'plastic-black', 'rubber', 'aluminum-machined', 'aluminum-fins'
UP = toward((0, 0, 0), (0, 1, 0), (1, 0, 0))  # its x is the car's left, its y the car's rear, its z up


def I(x=0, y=0, z=0):
    return Matrix.Translation((x, y, z))


# ---------------------------------------------------------------- Sizes

CORE = size({'wide': 600, 'high': 370, 'deep': 16}, 'published', 'NRF 53926, for our number')
SMALL = size({'wide': 600, 'high': 102, 'deep': 22}, 'published', 'Denso, Koyorad')
MID = size((0, 425, 617), 'measured', 'x and z by its frame\'s two lower bolts in a photo from below. The height is a guess')
SHROUD = size({'x': (-365, 365), 'y': (212, 648), 'z': 551}, 'measured', 'from two photos of a used one, by the radiator\'s width')
FANS = size([(165, 489, 152), (-162, 415, 152)], 'measured', 'middle and radius of both openings, from the same photos')
WING = size(44, 'measured', 'how wide the wings beside the frame are, from the same photos')
# Where the radiator's four pipes go through the frame: side, height, and how much room a hose needs. The photos show the lower two as openings in the wings, 15 mm nearer the middle than the wing. The upper two go over the wings.
GAPS = [(1, MID[1] - 66, 32), (-1, MID[1] - 162, 32)]
WING_TOP = size(554, 'measured', 'the same photos, ± 15: the wings end below the top')
SMALL_AT = size((0, 566, 663), 'guessed', 'in front of the big one, at its top, as the drawing has it, with room for the hoses on its pipes')
TANK = size({'x': (-660, -541), 'z': (128, 331), 'top': 802}, 'measured', 'the scan, and the photo of a Prius v')
TANK_CAP = size((-583, 822, 156), 'measured', 'one photo and the scan')


TUBE = size(1.8, 'guessed', 'how high a flat tube is outside. Makers use 1.8 to 2 mm at this depth')
SHEET = size(0.25, 'guessed', 'a tube\'s wall. Makers use 0.2 to 0.3 mm')


def block(x0, x1, y0, y1, z0, z1):
    """A plain closed box, for `carve`."""
    return box(Geo(), ALU, x0, x1, y0, y1, z0, z1, 0)


def tubes(middle, high, pitch):
    """How high each flat tube lies."""
    n = round(high / pitch)
    return [middle[1] - high / 2 + high / n * k for k in range(n + 1)]


def core(g, middle, wide, high, deep, pitch=10, over=0.0):
    """Flat tubes with folded fins between them. The tubes are hollow, and stick `over` mm out of the fins at both ends, through their headers."""
    x, y, z = middle
    rows = tubes(middle, high, pitch)
    step = rows[1] - rows[0]
    half, a, b = wide / 2 + over, TUBE / 2, TUBE / 2 - SHEET
    for at in rows:
        ring = lambda side, high, deep: [Vector((x + side, at + v, z + u)) for u, v in ((-deep, -high * 0.5), (-deep + 0.45, -high), (deep - 0.45, -high), (deep, -high * 0.5), (deep, high * 0.5), (deep - 0.45, high), (-deep + 0.45, high), (-deep, high * 0.5))]
        out, bore = [ring(s * half, a, deep / 2) for s in (-1, 1)], [ring(s * half, b, deep / 2 - SHEET) for s in (1, -1)]
        loft(g, FINS, [*out, *bore, out[0]], (False, False))
    folds = int(wide / 5)
    for low, top in zip(rows, rows[1:]):
        low, top = low + a, top - a
        points = [(x - wide / 2 + wide * i / folds, top if i % 2 else low) for i in range(folds + 1)]
        verts = [Vector((a, b, c)) for a, b in points for c in (z - deep / 2 + 0.8, z + deep / 2 - 0.8)]
        g.add(verts, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(folds)], FINS, sharp=10)
    return g


def header(g, plate, middle, high, deep, pitch, mat=ALU):
    """The plate that the tubes are brazed into: a bit tighter than they are, so that nothing leaks beside them."""
    x0, x1 = min(p.x for p in plate.verts) - 1, max(p.x for p in plate.verts) + 1
    slot = lambda at: block(x0, x1, at - TUBE / 2 + 0.05, at + TUBE / 2 - 0.05, middle[2] - deep / 2 + 0.05, middle[2] + deep / 2 - 0.05)
    return carve(g, mat, [plate], [slot(at) for at in tubes(middle, high, pitch)])


def radiator():
    """The engine's: an aluminum core between two plastic tanks. The left tank has the inlet, the drain, and the bleed pipe."""
    g = Geo()
    x, y, z = MID
    w, h = CORE['wide'] / 2, CORE['high'] / 2
    core(g, MID, CORE['wide'] - 8, CORE['high'] - 10, CORE['deep'], over=16)
    for s in (h - 2, -h - 1):
        box(g, ALU, -w, w, y + s, y + s + 3, z - 11, z + 11, 0.5)
    necks = {
        1: [neck((w + 30, y - 66, z - 18), (0, 0, -1), 34, 29, 42), neck((w + 26, y + h - 26, z - 16), (0, 0, -1), 11, 7, 30, 0.9, inward=3), neck((w + 26, y - h + 8, z - 14), (0, 0, -1), 21, 14, 16, 0.4, inward=2)],
        -1: [neck((-w - 30, y - 162, z - 14), (0, 0, -1), 34, 29, 46, inward=3), neck((-w - 26, y + h - 26, z - 16), (0, 0, -1), 17, 13, 30, 0.9, inward=3)],
    }
    for side in (1, -1):
        header(g, stack(Geo(), ALU, UP, [(y - h - 4, *sorted((side * (w - 4), side * (w + 10))), -z - 17, -z + 19.5, 3), (y + h + 4, *sorted((side * (w - 4), side * (w + 10))), -z - 17, -z + 19.5, 3)]), MID, CORE['high'] - 10, CORE['deep'], 10)
        tabs = []
        for k in range(24):
            at = y - h + (k + 0.5) * 2 * h / 24
            tabs.append(box(Geo(), ALU, *sorted((side * (w + 9), side * (w + 13))), at - 5, at + 5, z - 17.6, z + 17.6, 0.6))
        shell = stack(Geo(), BLACK, UP, [(y - h - 6, *sorted((side * (w + 8), side * (w + 46))), -z - 15, -z + 15, 6), (y - h + 6, *sorted((side * (w + 8), side * (w + 54))), -z - 16, -z + 20, 9), (y + h - 6, *sorted((side * (w + 8), side * (w + 54))), -z - 16, -z + 20, 9), (y + h + 6, *sorted((side * (w + 8), side * (w + 46))), -z - 15, -z + 15, 6)], 4)
        room = stack(Geo(), BLACK, UP, [(y - h - 3, *sorted((side * (w + 5), side * (w + 43))), -z - 12.5, -z + 12.5, 4), (y - h + 7, *sorted((side * (w + 5), side * (w + 51))), -z - 13, -z + 17, 7), (y + h - 7, *sorted((side * (w + 5), side * (w + 51))), -z - 13, -z + 17, 7), (y + h + 3, *sorted((side * (w + 5), side * (w + 43))), -z - 12.5, -z + 12.5, 4)], 4)
        ribs = [box(Geo(), BLACK, *sorted((side * (w + 12), side * (w + 56))), at - 1.2, at + 1.2, z - 21, z + 17, 0.5) for at in (y - h + 25 + k * (2 * h - 50) / 6 for k in range(7))]
        vessel(g, BLACK, [shell, *ribs], [room], necks[side])
        carve(g, ALU, tabs, [room])
        drum(g, BLACK, (side * (w + 30), y - h - 22, z), (0, 1, 0), 9, 18)
        drum(g, BLACK, (side * (w + 30), y + h + 4, z), (0, 1, 0), 8, 18)
    return g


def drain():
    """The drain cock: a plastic screw with two wings, and its outlet."""
    g = Geo()
    place = toward((CORE['wide'] / 2 + 26, MID[1] - CORE['high'] / 2 + 8, MID[2] - 31), (0, 0, -1), (1, 0, 0))
    lathe(g, 'plastic-white', [(6.4, -14), (6.8, 0), (11, 0), (11.5, 1), (11.5, 6), (6, 8), (6, 20), (4.5, 21)], place, 20)
    # The rubber ring that seals it.
    revolve(g, RUB, [(6.2, -8), (7.1, -8), (7.1, -5), (6.2, -5)], place, 24)
    box(wing := Geo(), 'plastic-white', -15, 15, -2, 2, 6, 18, 1.5, 2)
    g.put(wing, place)
    return g


def small_radiator():
    """The hybrid system's: the same, lower. Its feet stand in rubber cushions on top."""
    g = Geo()
    x, y, z = SMALL_AT
    w, h = SMALL['wide'] / 2, SMALL['high'] / 2
    core(g, SMALL_AT, SMALL['wide'] - 8, SMALL['high'] - 8, SMALL['deep'] - 4, 9.4, over=16)
    necks = {1: [neck((w + 30, y + 14, z - 6), (0.94, 0.1, -0.32), 20, 15, 36, inward=7)], -1: [neck((-w - 30, y + 6, z - 6), (-0.94, 0, -0.32), 20, 15, 36, inward=7)]}
    for side in (1, -1):
        header(g, box(Geo(), FINS, *sorted((side * (w - 4), side * (w + 9))), y - h - 3, y + h + 3, z - 14, z + 14, 1), SMALL_AT, SMALL['high'] - 8, SMALL['deep'] - 4, 9.4, FINS)
        rows = lambda a, by, up: [(y - h - 8 + up, *sorted((side * a, side * (w + 32 - by))), -z - 12 + by, -z + 12 - by, 5 - by), (y - h, *sorted((side * a, side * (w + 36 - by))), -z - 14 + by, -z + 14 - by, 7 - by), (y + h, *sorted((side * a, side * (w + 36 - by))), -z - 14 + by, -z + 14 - by, 7 - by), (y + h + 8 - up, *sorted((side * a, side * (w + 32 - by))), -z - 12 + by, -z + 12 - by, 5 - by)]
        vessel(g, BLACK, [stack(Geo(), BLACK, UP, rows(w + 7, 0, 0), 4)], [stack(Geo(), BLACK, UP, rows(w + 4, 2.5, 6), 4)], necks[side])
        drum(g, BLACK, (side * (w + 21), y + h + 6, z), (0, 1, 0), 7, 18)
    for s in (h - 1, -h - 1.5):
        box(g, FINS, -w, w, y + s, y + s + 2.5, z - 12, z + 12, 0.5)
    # The foot on the left tank, with two bolt holes.
    slab(g, BLACK, rect(-34, 0, -26, 14, 4), 4, toward((w + 66, y - 26, z + 2), (0, 0, 1), (1, 0, 0)), [circle(-10, -14, 4), circle(-10, 4, 4)], bevel=0.6)
    return g


# ---------------------------------------------------------------- Fans


def shroud():
    """The black frame behind the radiator, with both fans' openings, their arms, and its side walls."""
    g = Geo()
    x0, x1 = SHROUD['x']
    y0, y1 = SHROUD['y']
    z = SHROUD['z']
    face = toward((0, 0, z), (0, 0, 1), (1, 0, 0))
    edge, notch = x1 - WING, x1 - WING - 15
    left, right = ((y - room, y + room) for _, y, room in GAPS)
    # The right one is so low that nothing is left below it.
    corners = [(-notch, y0 + 18), (edge, y0 + 18), (edge, left[0]), (notch, left[0]), (notch, left[1]), (edge, left[1]), (edge, WING_TOP), (notch + 6, WING_TOP), (notch + 6, y1 - 2)]
    corners += [(-notch - 6, y1 - 2), (-notch - 6, WING_TOP), (-edge, WING_TOP), (-edge, right[1]), (-notch, right[1])]
    outline = fillet(corners, 5)
    small = [circle(-118, 598, 14), circle(24, 330, 10), circle(140, 290, 9)]
    slab(g, BLACK, outline, 3, face, [circle(x, y, r + 1, 56) for x, y, r in FANS], bevel=0.8)
    for x, y, r in FANS:
        place = toward((x, y, z), (0, 0, 1), (1, 0, 0))
        revolve(g, BLACK, [(r, -14), (r + 3, -16), (r + 3, 22), (r, 22)], place, 56)
        revolve(g, BLACK, [(50, -34), (62, -34), (62, -28), (50, -28)], place, 36)
        for k in range(11):
            t = 2 * math.pi * (k + 0.3) / 11
            a, b = Vector((math.cos(t), math.sin(t), 0)), Vector((math.cos(t + 0.12), math.sin(t + 0.12), 0))
            way = (b * (r + 2) - a * 58).normalized()
            side = Vector((-way.y, way.x, 0))
            loft(g, BLACK, [[place @ (p + side * u + Vector((0, 0, v))) for u, v in ((-1.6, d0), (1.6, d0), (1.6, d1), (-1.6, d1))] for p, d0, d1 in ((a * 58, -35, -27), (b * (r + 1), -16, -11))])
        for k in range(3):
            t = 2 * math.pi * k / 3 + 0.5
            drum(g, BLACK, place @ Vector((56 * math.cos(t), 56 * math.sin(t), -38)), (0, 0, 1), 6, 9)
    for x, y, r in [(-118, 598, 14), (24, 330, 10), (140, 290, 9), (-300, 600, 9)]:
        revolve(g, BLACK, [(r - 5, -6), (r, -6), (r, 0.5), (r - 5, 0.5)], toward((x, y, z), (0, 0, 1)), 18)
    # Walls to the radiator, with the openings for its hoses, and the shelf that carries it.
    front = MID[2] + 20
    for side in (1, -1):
        inner, wide = (x1 - WING) * side, x1 * side
        wall = toward((inner, 0, 0), (side, 0, 0), (0, 0, 1))
        flip = 1 if (wall.to_3x3() @ Vector((0, 1, 0))).y > 0 else -1
        port, room = next((y, room) for one, y, room in GAPS if one == side)
        low, high = max(y0 + 30, port - 36), port + 36
        for a, b in ((y0 + 12 if side < 0 else y0 + 64, port - room), (port + room, WING_TOP)):
            if b - a > 12:
                slab(g, BLACK, [(z, flip * a), (z + 16, flip * a), (z + 16, flip * b), (z, flip * b)], 3, wall, bevel=0.6)
        # The drain cock comes out below the left one.
        for a, b in ((y0 + 2 if side < 0 else y0 + 64, low), (high, WING_TOP)):
            if b - a > 12:
                box(g, BLACK, *sorted((inner, wide)), a, b, z + 13, z + 16, 0.8)
                box(g, BLACK, *sorted((wide - side * 3, wide)), a, b, z + 13, front, 0.8)
        for y in (y0 + 90, WING_TOP - 10, WING_TOP - 80):
            box(g, BLACK, *sorted((wide - side * 1, wide + side * 6)), y - 2, y + 2, z + 20, front - 8, 0.6)
    box(g, BLACK, x0, x1, y0, y0 + 4, z - 4, front, 1)
    box(g, BLACK, x0 + WING, x1 - WING, y0, y0 + 20, z, z + 3, 0.6)
    for k in range(13):
        x = x0 + 40 + k * (x1 - x0 - 80) / 12
        box(g, BLACK, x - 1.2, x + 1.2, y0 + 3, y0 + 14, z, front - 2, 0.4)
    for x in (-250, 250):
        box(g, BLACK, x - 14, x + 14, y1 - 10, y1 + 6, z - 2, z + 8, 1.5)
    return g


def top_bar():
    """The upper half of the frame (16712): a bar over the radiator with two posts for its rubber cushions."""
    g = Geo()
    y = SHROUD['y'][1]
    box(g, BLACK, -350, 350, y + 6.5, y + 10, 551, 667, 1)
    box(g, BLACK, -350, 350, y - 4, y + 9, 664, 667, 0.8)
    for k in range(9):
        x = -320 + k * 80
        box(g, BLACK, x - 1.2, x + 1.2, y + 9, y + 20, 561, 657, 0.4)
    for x in (-330, 330):
        drum(g, BLACK, (x, y + 8, 617), (0, 1, 0), 9, 30)
    return g


def fan(at, blades, hand):
    """One fan: a cup, its blades, and the ring around them. Each blade is twisted, and leans as it goes out."""
    g = Geo()
    m = 'plastic-white'
    x, y, r = at
    place = toward((x, y, SHROUD['z']), (0, 0, 1), (1, 0, 0))
    r -= 4
    revolve(g, m, [(8, 24), (44, 24), (50, 19), (52, 10), (52, -12), (49, -12), (49, 9), (46, 17), (42, 21), (8, 21)], place, 40)
    for k in range(12):
        t = 2 * math.pi * k / 12
        box(rib := Geo(), m, 10, 46, -0.8, 0.8, 24, 25.5, 0.3)
        g.put(rib, place @ Matrix.Rotation(t, 4, 'Z'))
    revolve(g, m, [(r - 2.5, -9), (r, -9), (r, 13), (r - 2.5, 13)], place, 60)
    for k in range(blades):
        turn = 2 * math.pi * k / blades + (0.1 if k % 2 else 0)  # not quite even, against the whine
        rows = []
        for i in range(8):
            s = i / 7
            out = 50 + (r - 51.5) * s
            lean = hand * (0.05 + 0.38 * s * s)
            chord = 46 + 14 * math.sin(math.pi * min(1, s * 0.9))
            pitch = math.radians(42 - 20 * s)
            ring = []
            for u, v in ((-0.5, 0), (-0.25, 0.05), (0, 0.075), (0.25, 0.06), (0.5, 0.012), (0.5, -0.012), (0.25, 0.018), (0, 0.032), (-0.25, 0.012)):
                along, up = chord * u, chord * v
                a = turn + lean + hand * (along * math.cos(pitch) - up * math.sin(pitch)) / out
                ring.append(place @ Vector((out * math.cos(a), out * math.sin(a), 2 + along * math.sin(pitch) + up * math.cos(pitch))))
            rows.append(ring)
        loft(g, m, rows)
    return g


def fan_motor(at, plug_side):
    """A flat motor with three feet and its plug."""
    g = Geo()
    x, y, r = at
    place = toward((x, y, SHROUD['z'] - 28), (0, 0, -1), (1, 0, 0))
    revolve(g, 'steel-galvanized', [(0, 28), (12, 28), (14, 24), (38, 24), (46, 18), (48, 10), (48, -4), (0, -4)], place, 36)
    for k in range(8):
        t = 2 * math.pi * k / 8
        slab(g, 'paint-black', circle(28 * math.cos(t), 28 * math.sin(t), 4, 10), 0.3, place @ I(0, 0, 24), bevel=0.05)
    for k in range(3):
        t = 2 * math.pi * k / 3 + 0.5
        spot = Vector((x + 56 * math.cos(t), y + 56 * math.sin(t), SHROUD['z'] - 40.5))
        tab(g, 'steel-galvanized', spot, (0, 0, 1), Vector((x, y, spot.z)) - spot, 14, 14, 2.4, 4.6)
    drum(g, 'steel-bare', (x, y, SHROUD['z'] - 24), (0, 0, 1), 4, 54, 0.6, 14)
    plug(g, (x + 44 * plug_side, y, SHROUD['z'] - 40), (plug_side, 0, 0), (0, 0, -1), 22, 15, 30, 2, 'plastic-gray')
    return g


def motor_screws(at):
    x, y, _ = at
    return [(x + 56 * math.cos(2 * math.pi * k / 3 + 0.5), y + 56 * math.sin(2 * math.pi * k / 3 + 0.5), SHROUD['z'] - 40.6) for k in range(3)]


# ---------------------------------------------------------------- The engine's tank

LOW = 640
WALL = size(2.4, 'guessed', 'how thick a blow-molded tank is')


def tank_outline(by=0):
    """The tank from above: longer than wide, narrower at the rear."""
    x0, x1 = TANK['x']
    z0, z1 = TANK['z']
    p = [(x0, -z1), (x1, -z1), (x1, -z0 - 34), (x1 - 22, -z0), (x0 + 16, -z0), (x0, -z0 - 24)]
    # Shrunk before its corners are rounded: small radii would fold over.
    line = fillet(shrink([Vector(one) for one in p], by) if by else p, [max(0.5, r - by) for r in (22, 18, 20, 18, 18, 18)], 4)
    # Points all along its long sides, since the bottom's arch lies between their corners. An equal number at every inset, so that rows match.
    out = []
    for a, b, n in zip(line, line[1:] + line[:1], _along(line)):
        out += [a.lerp(b, k / n) for k in range(n)]
    return out


def _along(line):
    return [12 if (b - a).length > 90 else 1 for a, b in zip(line, line[1:] + line[:1])]


def tank_rows(by, top=None):
    """Its bottom is deep in front and arched at the rear, so each point of the outline has its own foot."""
    line = tank_outline()
    middle = Vector((sum(p.x for p in line) / len(line), sum(p.y for p in line) / len(line)))
    foot = lambda z: LOW + 88 * (1 / (1 + math.exp((z - 235) / 14))) - 22 * (1 / (1 + math.exp((z - 165) / 9)))
    high = TANK['top']
    rows = []
    for inset, share, down in ((16, 0, 0), (7, 0, 4), (2, 0, 14), (3, 0.55, 0), (0, 0.8, 0), (0, 0.86, 0), (3, 0.93, 0), (9, 0.985, 0), (18, 1, 0)):
        ring = []
        for p in tank_outline(inset + by):
            f = foot(-p.y) + (by if share == 0 else 0)
            slope = high - by - 7 * (-p.y - TANK['z'][0]) / 203
            y = f + down if share == 0 else f + (slope - f) * share
            ring.append(Vector((p.x, min(y, top) if top else y, -p.y)))
        rows.append(ring)
    return rows


def tank():
    g = Geo()
    m = 'plastic-tank'
    x, y, z = TANK_CAP
    round_ = lambda r, low, high: revolve(Geo(), m, [(0, low), (r, low), (r, high), (0, high)], UP @ I(x, -z, y), 28)
    necks = [neck((-549, 766, 318), (0.35, 0.1, 0.9), 17, 13, 46, inward=4), neck((-575, 664, 322), (0.1, -0.1, 1), 21, 16, 34, inward=4)]
    vessel(g, m, [loft(Geo(), m, tank_rows(0)), round_(20, -24, 12)], [loft(Geo(), m, tank_rows(WALL)), round_(17, -40, 13)], necks)
    # The weld, a little below the top.
    ring = lambda by, y: [Vector((p.x, y - 6 * (-p.y - TANK['z'][0]) / 203, -p.y)) for p in (shrink(tank_outline(), by) if by else tank_outline())]
    loft(g, m, [ring(1, 771), ring(-5, 771.5), ring(-5, 775), ring(1, 775.5), ring(1, 771)], (False, False))
    drum(g, m, (x + 14, y + 6, z - 14), (0.6, 0.1, -0.8), 5, 18)
    # Two ears with steel bushings, and the pin below that stands in a grommet.
    tab(g, m, (-622, 776, 352), (0, 1, 0), (0, 0, -1), 26, 24, 6, 7, 15)
    tab(g, m, (-556, 800, 84), (0, 1, 0), (0, 0, 1), 50, 26, 7, 7, 15)
    drum(g, m, (-600, LOW - 18, 290), (0, 1, 0), 9, 26)
    for at in (755, 716):
        box(g, m, -634, -606, at - 0.8, at + 0.8, 329, 332.4, 0.3)
    return g


def tank_cap():
    g = Geo()
    x, y, z = TANK_CAP
    place = UP @ I(x, -z, y)
    carve(g, BLACK, [knurled(Geo(), BLACK, place, 23, 0, 20)], [revolve(Geo(), BLACK, [(0, -1), (20.4, -1), (20.4, 13), (0, 13)], place, 28)])
    # The rubber that sits on the neck's edge.
    revolve(g, RUB, [(0, 11.9), (20.2, 11.9), (20.2, 13.2), (0, 13.2)], place, 28)
    D.label(g, place @ I(0, 0, 20), 'coolant-cap', 37)
    return g


# ---------------------------------------------------------------- Pump and thermostat, on the engine's right front corner, in ENGINE's axes

PUMP = size((-92, -372, 188), 'guessed', 'where the timing cover\'s housing is in the drawing, and where the sibling engine has its inlet')
W = toward(PUMP, (-1, 0, 0), (0, 0, 1))  # z out to the car's right, x to the front
# Its wheel turns in the middle of the housing's round part, whose edge is 50 around it, and the outline below counts from 22 further down.
PUMP_BODY = (PUMP[0], PUMP[1] - size(22, 'measured', 'two straight photos of used pumps, one into the open one, ± 4'), PUMP[2])
WB = toward(PUMP_BODY, (-1, 0, 0), (0, 0, 1))
SHAPE = [(-14, 78), (12, 80), (44, 62), (64, 34), (66, 4), (52, -30), (40, -66), (-6, -70), (-22, -46), (-56, -40), (-62, -8), (-58, 26), (-44, 56)]
PUMP_BOLTS = size([(-58, 42), (7, 80), (62, 21), (42, -38), (-51, -28)], 'measured', 'two straight photos of used pumps, one from each side, by the hybrid\'s scale: ± 4')


def flat(points):
    """Outlines are given with y up. `W`'s own y may point down."""
    s = 1 if (W.to_3x3() @ Vector((0, 1, 0))).y > 0 else -1
    return [Vector((x, s * y)) for x, y in points]


def pump():
    """The electric pump: a finned aluminum cover, round toward the impeller and boxy below, where its electronics are."""
    g = Geo()
    a = 'aluminum-cast'
    outer = flat(SHAPE)
    shapes = [pillow(Geo(), a, WB, fillet(outer, 14), 0, 9, edge=2), pillow(Geo(), a, WB, fillet([p * 0.88 for p in outer], 16), 6, 62, edge=9, draft=3)]
    for p in flat(PUMP_BOLTS):
        shapes.append(pillow(Geo(), a, WB, circle(p.x, p.y, 9.5, 18), 0, 14, edge=1))
        shapes.append(pillow(Geo(), a, WB, [p * 0.55 + Vector((-p.y, p.x)).normalized() * 9, p + Vector((-p.y, p.x)).normalized() * 8, p - Vector((-p.y, p.x)).normalized() * 8, p * 0.55 - Vector((-p.y, p.x)).normalized() * 9], 0, 10, edge=0))
    cast(g, a, shapes, 9000, [], voxel=1.6, soften=3)
    # Pins that give off heat, in rows, and two pockets with ribs.
    from kit import inside
    field = [p * 0.72 for p in outer]
    for i in range(-7, 8):
        for j in range(-8, 9):
            p = Vector((i * 8.4 + (j % 2) * 4.2, j * 8))
            if inside(field, p.x, p.y) and not (-24 < p.x < 14 and -8 < p.y < 44):
                lathe(g, a, [(2.4, 60), (2, 66)], WB @ I(p.x, p.y, 0), 8)
    for y in (-6, 18, 42):
        q = flat([(-22, y), (12, y)])
        box(rib := Geo(), a, q[0].x, q[1].x, q[0].y - 1.5, q[0].y + 1.5, 58, 70, 0.6)
        g.put(rib, WB)
    # The gray lid of its electronics, with the plug that points to the rear.
    k = flat([(-60, -20)])[0]
    pillow(g, BLACK, WB, fillet(flat([(-78, -44), (-40, -60), (-24, -30), (-40, 6), (-72, 2)]), 8), 16, 46, edge=2)
    plug(g, WB @ Vector((k.x - 14, k.y, 31)), WB.to_3x3() @ flat([(-0.5, -0.85)])[0].to_3d(), (0, 1, 0), 26, 16, 30, 4)
    return g


def impeller():
    """The wheel inside the pump. Its shape is general, not read off anything."""
    g = Geo()
    lathe(g, 'plastic-gray', [(26, -8), (26, -6), (12, -5), (8, -20), (5, -22)], W, 28)
    for k in range(6):
        t = 2 * math.pi * k / 6
        line = [Vector((r * math.cos(t + (r - 8) * 0.03), r * math.sin(t + (r - 8) * 0.03))) for r in (8, 14, 20, 25)]
        loft(g, 'plastic-gray', [[W @ Vector((p.x + o * math.sin(t), p.y - o * math.cos(t), z)) for o, z in ((-0.8, -6), (0.8, -6), (0.8, -16 + 5 * i / 3), (-0.8, -16 + 5 * i / 3))] for i, p in enumerate(line)])
    return g


def pump_gasket():
    g = Geo()
    line = [p * 0.86 for p in fillet(flat(SHAPE), 14)]
    from kit import tube
    return tube(g, RUB, [WB @ Vector((p.x, p.y, -0.8)) for p in [*line, line[0]]], 1.6, 6, 6)


INLET = size((-22, -372, 188), 'measured', 'right behind the pump, on its short housing: photos of a used pump with both on it, ± 10. Its height and depth are guesses')
N = toward(INLET, (1, 0, 0), (0, 0, 1))  # z out to the car's left, x to the front
_up = 1 if (N.to_3x3() @ Vector((0, 1, 0))).y > 0 else -1
EARS = [(0, 43 * _up), (38, -24 * _up), (-38, -24 * _up)]


def inlet():
    """The black housing of the thermostat, with its two pipes. A cup that's open to the engine."""
    g = Geo()
    flange = fillet([(-13, 52), (13, 52), (52, -17), (42, -36), (-42, -36), (-52, -17)], 9)
    # The big pipe, to the radiator, leaves to the front, and the small one upward, to the engine's own round.
    big, way = N @ Vector((14, 0, 27)), (0.12, -0.12, 1)
    small, rise = N @ Vector((-14, -18 * _up, 26)), (0.95, -0.3, 0)
    solids = [
        slab(Geo(), BLACK, [(x, y * _up) for x, y in flange], 7, N, [circle(x, y, 3.5, 12) for x, y in EARS], bevel=0.8), revolve(Geo(), BLACK, [(0, 0.4), (33, 0.4), (33, 26), (31, 33), (25, 41), (14, 46), (0, 47)], N, 36),
        revolve(Geo(), BLACK, [(0, 0), (18.6, 0), (18.6, 32), (17, 34), (0, 34)], toward(big, way), 24), revolve(Geo(), BLACK, [(0, 0), (12.5, 0), (12.5, 22), (10.5, 24), (0, 24)], toward(small, rise), 20)
    ]
    cup = revolve(Geo(), BLACK, [(0, -1), (29.5, -1), (29.5, 6), (29, 7), (29, 25), (28, 31), (22, 38.5), (13, 43), (0, 43.5)], N, 36)
    vessel(g, BLACK, solids, [cup], [neck(big, way, 34, 28.5, 74, 1.4, deep=2), neck(small, rise, 21, 16, 62, deep=2)])
    for k in range(6):
        t = 2 * math.pi * k / 6 + 0.3
        box(rib := Geo(), BLACK, 31, 37, -1, 1, 6, 20, 0.4)
        g.put(rib, N @ Matrix.Rotation(t, 4, 'Z'))
    return g


def thermostat():
    """What moves in it: the plate, its brass capsule, and the pin. The frame and the spring that push it back are around it."""
    g = Geo()
    lathe(g, 'steel-bare', [(17, 14), (18, 15), (18, 16.2), (9, 19), (7, 19)], N, 28)
    revolve(g, 'copper', [(0, -6), (6.5, -6), (7, -5), (7, 13), (0, 13)], N, 20)
    return g


def thermostat_frame():
    g = Geo()
    revolve(g, 'steel-bare', [(18.2, 13.5), (28, 13.5), (28, 15), (18.2, 15)], N, 32)
    coil = [N @ Vector((13.5 * math.cos(t), 13.5 * math.sin(t), 11 - t * 0.62)) for t in (math.radians(20 * k) for k in range(72))]
    from kit import tube
    tube(g, 'steel-bare', coil, 0.9, 5, 6)
    for s in (1, -1):
        box(leg := Geo(), 'steel-bare', *sorted((s * 17, s * 18.4)), -5, 5, -8, 14, 0.4)
        g.put(leg, N)
    box(leg := Geo(), 'steel-bare', -18.4, 18.4, -5, 5, -9, -7.6, 0.4)
    g.put(leg, N)
    return g


# ---------------------------------------------------------------- The hybrid system's pump

ELECTRIC = size((390, 408, 482), 'measured', 'x and z by a photo from below, ± 15. The height is a guess')
E = toward(ELECTRIC, (0, 1, 0), (0, 0, 1))
PUMP_OUT = (-0.8, 0, -0.6)


def pump_wire():
    """A short piece of wiring from the pump's plug up to the engine room's: an adapter, so a new pump fits the old wires."""
    g = Geo()
    start = E @ Vector((-34, 0, -40)) + Vector((0, -0.2, -1)).normalized() * 25
    line = [start, start + Vector((0, -4, -14)), start + Vector((14, 4, -26)), start + Vector((26, 34, -30)), start + Vector((28, 62, -28))]
    D.loom(g, line, 9, 'loom-black')
    D.plug(g, line[-1], (0, 1, 0), (0, 0, 1), 24, 15, 30, ways=4, tail=0)
    D.tie(g, line[2], line[3] - line[2], 9.4)
    return g


def electric_pump():
    """Three ears in rubber, a round pump half with two pipes, and a square motor below."""
    g = Geo()
    m = 'plastic-black'
    stack(g, m, E, [(-58, -31, 31, -31, 31, 12), (-55, -34, 34, -34, 34, 14), (-18, -34, 34, -34, 34, 14), (-8, -30, 30, -30, 30, 22)], 4)
    for k in range(16):
        t = 2 * math.pi * k / 16
        r = 34 / max(abs(math.cos(t)), abs(math.sin(t))) if abs(math.cos(2 * t)) > 0.3 else 41
        box(rib := Geo(), m, r - 2, r + 1.5, -1.5, 1.5, -54, -26, 0.4)
        g.put(rib, E @ Matrix.Rotation(t, 4, 'Z'))
    for k in range(9):
        box(rib := Geo(), m, 22, 42, -1, 1, 5, 14, 0.4)
        g.put(rib, E @ Matrix.Rotation(2 * math.pi * k / 9, 4, 'Z'))
    side = Vector(PUMP_OUT).normalized()
    across = Vector((side.z, 0, -side.x))
    shell = revolve(Geo(), m, [(0, -10), (42, -10), (44, -8), (44, 0), (42, 2), (42, 6), (36, 14), (20, 22), (12, 30), (0, 30)], E, 40)
    # The room that its wheel turns in. Its inside is a guess, with room for the wheel as drawn.
    room = revolve(Geo(), m, [(0, -6), (37, -6), (38, -5), (38, 4), (33, 11), (18, 17), (8, 21), (0, 21)], E, 40)
    vessel(g, m, [shell], [room], [neck(E @ Vector((0, 0, 24)), (0, 1, 0), 20, 15, 48), neck(Vector(ELECTRIC) + across * 26 + side * 12, side, 20, 15, 68)])
    for k in range(3):
        t = math.radians(90 + 120 * k)
        spot = E @ Vector((57 * math.cos(t), 57 * math.sin(t), -24))
        inward = Vector((ELECTRIC[0] - spot.x, 0, ELECTRIC[2] - spot.z))
        tab(g, m, spot, (0, 1, 0), inward, 30, 26, 9, 14)
        for h in (-3, 9):
            revolve(g, RUB, [(5, 0), (11, 0), (11, 3), (5, 3)], toward(spot + Vector((0, h, 0)), (0, 1, 0)), 20)
        revolve(g, 'steel-zinc-plated', [(3.3, -3.5), (9, -3.5), (9, -2.6), (5, -2.6), (5, 11.8), (9, 11.8), (9, 12.7), (3.3, 12.7)], toward(spot, (0, 1, 0)), 18)
    plug(g, E @ Vector((-34, 0, -40)), (0, -0.2, -1), (0, -1, 0), 30, 14, 24, 4)
    return g


EAR = [E @ Vector((57 * math.cos(t), 57 * math.sin(t), -24)) for t in (math.radians(90 + 120 * k) for k in range(3))]


def electric_impeller():
    g = Geo()
    lathe(g, 'plastic-gray', [(22, 1), (22, 2.5), (8, 4), (5, 10), (3, 11)], E, 24)
    for k in range(6):
        box(blade := Geo(), 'plastic-gray', 6, 21, -0.7, 0.7, 2, 8, 0.2)
        g.put(blade, E @ Matrix.Rotation(2 * math.pi * k / 6, 4, 'Z'))
    return g


def pump_bracket():
    """The sheet that carries it: a ring with three feet, and an arm to the rear."""
    g = Geo()
    m = 'steel-galvanized'
    y = ELECTRIC[1] - 29.6
    # A ring around the motor, with an ear under each of the pump's.
    ears = [math.radians(90 + 120 * k) for k in range(3)]
    reach = lambda t: max(52, max(57 * math.cos(t - e) + math.sqrt(max(0, 12 ** 2 - (57 * math.sin(t - e)) ** 2)) if abs(57 * math.sin(t - e)) < 12 and math.cos(t - e) > 0 else 0 for e in ears))
    outline = [Vector((reach(t) * math.cos(t), reach(t) * math.sin(t))) for t in (2 * math.pi * k / 120 for k in range(120))]
    slab(g, m, outline, 2, toward((ELECTRIC[0], y, ELECTRIC[2]), (0, 1, 0), (0, 0, 1)), [circle(0, 0, 44, 32), *[circle(57 * math.cos(math.radians(90 + 120 * k)), 57 * math.sin(math.radians(90 + 120 * k)), 4, 12) for k in range(3)]], bevel=0.4)
    slab(g, m, rect(-22, 22, 38, 96, 4), 2, toward((ELECTRIC[0] + 46, y + 1, ELECTRIC[2]), (0, 0, -1), (1, 0, 0)), [circle(-12, 84, 4.5), circle(12, 84, 4.5)], bevel=0.4)
    return g


def pump_strap():
    """The small plate that joins two of its ears (G9142)."""
    a, b = EAR[1], EAR[2]
    way = b - a
    place = toward(a + Vector((0, 12.8, 0)), (0, 1, 0), way)
    n = way.length
    return slab(Geo(), 'steel-galvanized', fillet([(-9, -9), (n + 9, -9), (n + 9, 9), (n - 12, 9), (n - 20, 4), (20, 4), (12, 9), (-9, 9)], 4), 2, place, [circle(0, 0, 3.6, 12), circle(n, 0, 3.6, 12)], bevel=0.4)


_drain = TRANSAXLE['drain']
DRAIN = size((_drain[0], _drain[1] - 12, _drain[2]), 'measured', 'in the lower cover of the transaxle\'s coolant room, by the drawing 390521A. Its place by a photo from below, ± 15')
DRAIN_WAY = (0, -1, 0)


def drain_plug():
    """The hybrid coolant's drain plug, in the transaxle: M18, with a hexagon inside."""
    g = Geo()
    place = toward(DRAIN, DRAIN_WAY)
    lathe(g, 'steel-zinc-plated', [(8, -14), (9, -13), (9, 0), (14, 0), (14, 1.4), (12, 2.4)], place, 28)
    slab(g, 'steel-zinc-plated', circle(0, 0, 11.6, 28), 5.4, place @ I(0, 0, 2), [circle(0, 0, 5.6, 6)], bevel=0.6)
    slab(g, 'steel-bare', circle(0, 0, 6.2, 12), 0.6, place @ I(0, 0, 2), bevel=0.05)
    return g


# ---------------------------------------------------------------- Hoses

_w = CORE['wide'] / 2
_left = INV @ Vector((212, PORT['left'][0], PORT['left'][1]))
_right = INV @ Vector((-220, PORT['right'][0], PORT['right'][1]))
_l = (INV.to_3x3() @ Vector((0.6, 0.774, 0.117))).normalized()
_r = (INV.to_3x3() @ Vector((0, -0.3, -0.95))).normalized()
_big = ENGINE @ (N @ Vector((14, 0, 27)))
_bigWay = (ENGINE.to_3x3() @ Vector((0.12, -0.12, 1))).normalized()
_small = ENGINE @ (N @ Vector((-14, -18 * _up, 26)))
_smallWay = (ENGINE.to_3x3() @ Vector((0.95, -0.3, 0))).normalized()
_out = Vector(ELECTRIC) + Vector((Vector(PUMP_OUT).normalized().z, 0, -Vector(PUMP_OUT).normalized().x)) * 26 + Vector(PUMP_OUT).normalized() * 12
# The metal pipe on the hybrid system's tank, as assemblies/inverter draws it.
_tankWay, _tankLowWay = _inverter.TANK_UP_WAY, _inverter.TANK_WAY
_tank, _tankLow = _inverter.TANK_UP, _inverter.TANK_LOW


def _on(pipe, out=0):
    """Where a hose stops on one of the transaxle's pipes, 28 mm from its end, or `out` mm before that."""
    x, y, z = TRANSAXLE['pipes'][pipe]
    return Vector((x, y, z + TRANSAXLE['pipeLong'][pipe] - 28 + out))


def P(*points):
    return [Vector(p) for p in points]


# Each hose: its way, outer width, wall, clamp, and how the way is known. `photo`: ± 8 where it shows. `below`:
# seen in a photo from below, so x and z are good to 20, and its height is a guess. `ends`: only where it starts and stops
# is known, and the way between is the shortest that clears the rest: blender/route.mjs found it.
ROUTES = {
    'radiator-hose-1': (P((_w + 30, 359, 577), (_w + 28, 361, 548), (318, 372, 506), (268, 392, 474), (212, 420, 440), (182, 437.5, 422.3), (158, 453.7, 421)), 42, 5.4, 'spring-clamp-9613644301', 'below'),
    'radiator-hose-2': (P(_big + _bigWay * 46, _big + _bigWay * 62, (-255, 455, 474), (-257, 430, 493), (-263, 398, 501), (-273, 358, 501), (-291, 318, 503), (-314, 288, 512), (-329, 268, 540), (-330, 263, 577)), 42, 4.5, 'spring-clamp-9613644301', 'below'),
    'radiator-hose-3': (P((84, 699, 193), (140, 700, 194), (200, 700, 195)), 41, 4.5, 'spring-clamp-9613643901', 'photo'),
    'coolant-tank-hose-lower': (P((-572, 661, 340), (-570, 656, 354), (-552, 643, 384), (-518, 633, 412), (-482, 625, 440), (-446, 616, 467), (-410, 607, 494), (-373, 598, 519), (-336, 589, 545), (-326, 584, 579)), 24, 3.5, 'spring-clamp-9613642501', 'ends'),
    'coolant-tank-hose-upper': (P((-540.4, 768.5, 340.2), (-533.2, 770.5, 358.8), (-523, 764, 388), (-500, 746, 414), (-466, 738, 423), (-430, 742, 460), (-408, 750, 490), (-388, 754, 514), (-362, 754, 520), (-334, 754, 520)), 22, 3.2, 'spring-clamp-9613642101', 'photo'),
    'coolant-bleed-hose-long': (P((-290, 754, 520), (-272, 754, 520), (-240, 753, 516), (-202, 748, 506), (-159, 745, 504), (-120, 735, 526), (-81, 726, 548), (-39, 712, 559), (5, 700, 565), (40, 681, 555), (58, 652, 527), (75, 622, 499), (93, 593, 471), (115, 583, 436), (117, 565, 409), (115.3, 555, 394)), 19, 3, 'spring-clamp-9613641901', 'photo'),
    'coolant-bleed-hose-radiator': (P((-312, 751, 542), (-307, 753, 554), (-288, 744, 568), (-264, 704, 574), (-223, 695, 590), (-175, 695, 591), (-128, 694, 591), (-80, 694, 591), (-32, 693, 592), (16, 692, 592), (63, 691, 592), (110, 689, 590), (152, 684, 578), (194, 680, 566), (236, 675, 553), (269, 652, 539), (299, 618, 539), (325, 585, 548), (326, 584, 579)), 16, 2.8, 'spring-clamp-9613641901', 'ends'),
    'coolant-hose-egr': (P(_small + _smallWay * 34, _small + _smallWay * 50, _small + _smallWay * 64, (-166, 406, 349), (-136, 420, 341), (-112, 453, 328), (-93, 490, 309), (-72, 523, 293), (-43, 553, 282), (-22, 570, 279), (10, 592, 267), (45, 616, 262), (72, 626, 240), (84, 630, 190), (92, 638, 160), (94, 648.5, 146.7), (94, 658, 134), (94, 667, 122)), 27, 3.5, 'spring-clamp-9613642501', 'ends'),
    'inverter-hose-1': (P(_right + _r * 14, _right + _r * 28, _right + _r * 46, (127, 570, 463), (163, 577, 448), (199, 567, 471), (237, 559, 491), (280, 553, 505), (322, 546, 519), (359, 552, 540), (386, 562, 570), (397, 573, 602), (394, 583, 628), *(Vector((330, 580, SMALL_AT[2] - 6)) + Vector((0.94, 0.1, -0.32)) * d for d in (38, 26, 14))), 26, 3.5, 'spring-clamp-9613842501', 'ends'),
    'inverter-hose-2': (P(_tankLow + _tankLowWay * 20, _tankLow + _tankLowWay * 32, _tankLow + _tankLowWay * 42, (467, 690, 212), (482, 671, 222), (498, 635, 251), (512, 606, 283), (526, 577, 315), (533, 548, 348), (507, 536, 381), (482, 520, 416), (456, 500, 450), (424, 493, 474), (404, 490, 480), (392, 476, 482), (390, 450, 482)), 26, 3.5, 'spring-clamp-9613842501', 'ends'),
    'inverter-hose-3': (P(_out + Vector(PUMP_OUT).normalized() * 42, _out + Vector(PUMP_OUT).normalized() * 56, _out + Vector(PUMP_OUT).normalized() * 68, (298, 399, 448), (284, 385, 441), (253, 377, 440), (217, 378, 432), (186, 352, 422), _on('in', 28), _on('in', 12), _on('in')), 26, 3.5, 'spring-clamp-9613842501', 'ends'),
    'inverter-hose-4': (P(_on('to-motor'), _on('to-motor', 14), _on('to-motor', 28), (155, 280, 411), (181, 284, 427), (225, 290, 435), (263, 305, 442), (284, 342, 433), (300, 382, 419), (319, 412, 407), (343, 423, 398), _on('from-generator', 32), _on('from-generator', 14), _on('from-generator')), 26, 3.5, 'spring-clamp-9613642501', 'below'),
    'inverter-hose-5': (P(_on('out'), _on('out', 14), _on('out', 28), (303, 479, 408), (286, 469, 432), (262, 451, 462), (240, 424, 488), (224, 386, 505), (210, 342, 513), (194, 296, 520), (172, 252, 530), (146, 228, 545), (120, 219, 554), (50, 217, 554), (0, 219, 544), (-100, 222, 520), (-200, 222, 520), (-290, 221, 520), (-350, 221, 524), (-386, 232, 534), (-396, 262, 548), (-396, 306, 565), (-397, 350, 581), (-399, 393, 590), (-396, 437, 601), (-393, 481, 611), (-390, 525, 622), (-386, 562, 630), *(Vector((-330, 572, SMALL_AT[2] - 6)) + Vector((-0.94, 0, -0.32)) * d for d in (38, 26, 14))), 26, 3.5, 'spring-clamp-9613842501', 'ends'),
    'inverter-hose-6': (P(_tank + _tankWay * 26, _tank + _tankWay * 40, (446, 749, 230), (455, 730, 252), (470, 700, 266), (494, 681, 270), (530, 680, 280), (556, 683, 279), (577, 688, 279), (591, 694, 290), (591, 696, 306), _left + _l * 42, _left + _l * 16), 29, 5, 'spring-clamp-9613842501', 'photo'),
}
PIPE = P((186, 700, 195), (212, 700, 197), (234, 686, 211), (230, 659, 231), (200, 632, 250), (166, 612, 272), (134, 595, 304), (112, 560, 372), (116, 512, 403), (128, 478, 416), (150, 456, 421), (178, 440, 422))


def metal_pipe():
    """The steel pipe from the head to the radiator's upper hose, with its two feet and the nozzle for the bleed hose."""
    g = Geo()
    at, way = Vector((114, 548, 384)), Vector((0.1, 0.55, 0.8))
    vessel(g, 'steel-galvanized', [rod(PIPE, 33, 5, 24)], [rod(PIPE, 33 - 3.2, 5, 24, 1)], [neck(at, way, 13.4, 10.5, 30, 0.8, deep=6)])
    line = spline(PIPE, 5)
    for at in (line[1], line[-2]):
        way = Vector((1, 0, 0)) if at is line[1] else (line[-1] - line[-4]).normalized()
        revolve(g, 'steel-galvanized', [(16, -1.5), (17.8, 0), (16, 1.5)], toward(at, way), 24)
    tab(g, 'steel-galvanized', (150, 640, 270), (0, 1, 0), (0.3, 0, -0.3), 26, 22, 3, 8.5)
    tab(g, 'steel-galvanized', (96, 520, 372), (1, 0, 0), (0.1, 0, 0.3), 26, 22, 3, 8.5)
    return g


def tee():
    """The plastic branch in the bleed hoses, in the clip that shows in front of the air inlet."""
    g = Geo()
    x, bar = (1, 0, 0), lambda at, way, r, long, edge=0.8: revolve(Geo(), BLACK, [(0, 0), (r - edge, 0), (r, edge), (r, long - edge), (r - edge, long), (0, long)], toward(at, way), 20)
    side = Vector((0, -0.12, 1)).normalized()
    solids = [bar((-354, 754, 520), x, 8, 36), bar((-320, 754, 520), x, 7, 42), bar((-312, 754, 520), side, 6, 34), bar((-319, 754, 520), x, 9.5, 14, 1)]
    carve(g, BLACK, solids, [bar((-355, 754, 520), x, 6.2, 43, 0.1), bar((-313, 754, 520), x, 5.3, 36, 0.1), bar((-312, 754, 520), side, 4.4, 35, 0.1)])
    return g


def clip_plate():
    """The black clip that the branch lies in, and its foot that runs to the front onto the radiator's frame. Its corners are by two photos of this car, ± 5."""
    g, m, x = Geo(), 'paint-black', -312
    slab(g, m, rect(-12, 12, -16, 16, 2), 1.8, toward((x, 767, 522), (0, 1, 0), (1, 0, 0)), bevel=0.3)
    slab(g, m, rect(-12, 12, -26, 1, 1), 1.8, toward((x, 767, 538), (0, 0, 1), (1, 0, 0)), [circle(0, -13, 7, 20)], bevel=0.3)
    slab(g, m, rect(-12, 12, -25, 1, 1), 1.8, toward((x, 767, 506), (0, 0, -1), (-1, 0, 0)), bevel=0.3)
    # The foot, a little narrower, with its bolt.
    slab(g, m, fillet([Vector(p) for p in ((-11, -1), (11, -1), (9, 10), (14, 20), (14, 34), (-14, 34), (-14, 20), (-9, 10))], 3, 2), 1.8, toward((x, 741, 538), (0, 1, 0), (-1, 0, 0)), [circle(0, 25, 3.4, 14)], bevel=0.3)
    return g


def hanger(side):
    """The spring steel strap that holds the radiator's upper cushion to the body (16533, 16534)."""
    g = Geo()
    m = 'steel-galvanized'
    x = 330 * side
    slab(g, m, circle(0, 0, 23, 28), 2.4, toward((x, 676, 617), (0, 1, 0), (1, 0, 0)), [circle(0, 0, 13, 24)], bevel=0.4)
    rows = [[Vector((x + u, y, z)) for u in (-11, 11)] for y, z in ((677, 639), (677, 647), (684, 655), (704, 661), (716, 667), (718, 691))]
    verts = [p for row in rows for p in row]
    g.add(verts, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(rows) - 1)], m, sharp=30)
    slab(g, m, rect(-16, 16, -46, 2, 3), 2.4, toward((x, 716, 691), (0, 1, 0), (1, 0, 0)), [circle(0, -26, 4.4, 14)], bevel=0.4)
    return g


def cushion(at, outer=20, bore=8.5, high=16):
    g = Geo()
    revolve(g, RUB, [(bore, 0), (outer, 0), (outer, 4), (outer - 5, 6), (outer - 5, 10), (outer, 12), (outer - 2, high), (bore, high)], toward(at, (0, 1, 0)), 24)
    return g


# ---------------------------------------------------------------- Together

BOLTED = ('radiator-fan-motor-screw', 'radiator-fan-nut', 'radiator-hanger-bolt', 'coolant-tank-bolt', 'coolant-tank-foot-bolt', 'water-pump-bolt', 'water-pump-long-bolt', 'water-inlet-bolt', 'inverter-pump-bolt', 'coolant-pipe-bolt', 'coolant-pipe-top-bolt', 'coolant-clip-bolt')
# What each hose is pushed onto. It may touch nothing else, in any assembly: blender/cross.mjs tells.
PORTS = {
    'radiator-hose-1': ('radiator', 'coolant-pipe'), 'radiator-hose-2': ('radiator', 'water-inlet-with-thermostat'), 'radiator-hose-3': ('coolant-pipe', 'cylinder-head'),
    'coolant-tank-hose-lower': ('coolant-tank', 'radiator'), 'coolant-tank-hose-upper': ('coolant-tank', 'coolant-tee'), 'coolant-bleed-hose-long': ('coolant-tee', 'coolant-pipe'), 'coolant-bleed-hose-radiator': ('coolant-tee', 'radiator'),
    'coolant-hose-egr': ('water-inlet-with-thermostat', 'egr-cooler'), 'inverter-hose-1': ('inverter-hose-connector-right', 'inverter-radiator'), 'inverter-hose-2': ('inverter-coolant-tank', 'inverter-pump'), 'inverter-hose-3': ('inverter-pump', 'transaxle-coolant-cover-generator'),
    'inverter-hose-4': ('transaxle-coolant-cover-generator', 'transaxle-coolant-cover-motor'), 'inverter-hose-5': ('transaxle-coolant-cover-motor', 'inverter-radiator'), 'inverter-hose-6': ('inverter-coolant-tank', 'inverter-hose-connector-left'),
}
# Meant: bolts sit in their threads, hoses over their pipes, clamps on their hoses, posts in rubber, and the drain and both impellers in their housings.
MEANT = [
    ('radiator-fan-motor-', 'radiator-fan-shroud'), ('water-pump-gasket', ''), ('water-inlet-gasket', ''), *((name, '') for name in (*BOLTED, 'radiator-cushion', 'inverter-radiator-cushion')),
    *((one, f'{port}$') for hose, ports in PORTS.items() for one in (hose, f'{hose}-clamp') for port in ports), *((f'{hose}-clamp', f'{hose}$') for hose in PORTS),
    ('look-radiator-drain-cock', 'radiator$'), ('look-water-pump-impeller', 'water-pump'), ('look-inverter-pump-impeller', 'inverter-pump$'), ('inverter-pump-strap', 'inverter-pump$'), ('inverter-pump-wire', 'inverter-pump$'), ('coolant-in-tank', 'coolant-tank$'), ('look-coolant-tank-cap', 'coolant-tank$'),
    ('thermostat', 'water-inlet'), ('look-thermostat', 'water-inlet'), ('look-thermostat', 'thermostat'), ('coolant-tee', 'coolant-clip'), ('coolant-clip-bolt', 'air-inlet$'), ('look-inverter-coolant-drain-plug', 'transaxle-coolant-cover-lower$'), ('look-inverter-coolant-drain-plug', 'transaxle-housing$'),
]

def build():
    begin((0, 0, 0))
    root = 'cooling'
    node(root)
    part('radiator', root, MID, radiator(), out=[0, 0, 0.16])
    part('radiator-drain-cock', 'radiator', (_w + 26, MID[1] - CORE['high'] / 2 + 8, MID[2] - 31), drain(), moves=True, out=[0, 0, -0.1])
    part('radiator-fan-shroud', root, (0, 430, 571), shroud(), out=[0, 0, -0.02])
    part('radiator-top-bar', root, (0, 656, 611), top_bar(), out=[0, 0.12, 0.06])
    for k, (at, blades, hand, side) in enumerate(((FANS[0], 9, 1, 1), (FANS[1], 11, 1, 1)), 1):
        spot = (at[0], at[1], SHROUD['z'])
        part(f'radiator-fan-{k}', root, spot, fan(at, blades, hand), moves=True, out=[0, 0, 0.07])
        part(f'radiator-fan-motor-{k}', root, spot, fan_motor(at, side), out=[0, 0, -0.14])
    z = (0, 0, -1)
    bolts('radiator-fan-motor-screw', root, [*motor_screws(FANS[0]), *motor_screws(FANS[1])], z, 'screw-9356014012', way=[0, 0, -0.19])
    bolts('radiator-fan-nut', root, [(x, y, SHROUD['z'] + 24.2) for x, y, _ in FANS], (0, 0, 1), 'nut-9415180600', way=[0, 0, 0.1])
    for name, side in (('right', -1), ('left', 1)):
        part(f'radiator-hanger-{name}', root, (330 * side, 680, 651), hanger(side), out=[0, 0.24, 0.08])
        part(f'radiator-cushion-upper-{name}', root, (330 * side, 670, 617), cushion((330 * side, 664, 617)), out=[0, 0.18, 0.07])
        part(f'radiator-cushion-lower-{name}', root, (330 * side, 200, 617), cushion((330 * side, 200, 617), 22, 9.5, 12), out=[0, -0.05, 0.1])
        part(f'inverter-radiator-cushion-{name}', root, (321 * side, 630, SMALL_AT[2]), cushion((321 * side, 624, SMALL_AT[2]), 13, 7.2, 16), out=[0, 0.12, 0.3])
    bolts('radiator-hanger-bolt', root, [(-330, 718.6, 717), (330, 718.6, 717)], (0, 1, 0), 'bolt-91673a0820', way=[0, 0.3, 0.08])
    part('inverter-radiator', root, SMALL_AT, small_radiator(), out=[0, 0.05, 0.3])

    part('coolant-tank', root, (-600, 720, 240), tank(), out=[-0.1, 0.12, 0])
    part('coolant-in-tank', 'coolant-tank', (-600, 640, 240), loft(Geo(), 'fluid-coolant', tank_rows(2.4, 748)[:6]))
    part('coolant-tank-cap', 'coolant-tank', TANK_CAP, tank_cap(), moves=True, out=[0, 0.08, 0])
    bolts('coolant-tank-bolt', root, [(-622, 782.3, 352), (-556, 807.3, 84)], (0, 1, 0), 'bolt-9167380616', way=[-0.1, 0.22, 0])

    r = [-0.2, 0, 0.05]
    part('water-pump', root, PUMP_BODY, pump(), under=ENGINE, out=[-0.26, 0, 0.06])
    # Its shaft lies along the car's x, whatever the engine's lean.
    part('water-pump-impeller', root, PUMP, impeller(), moves=True, under=ENGINE, out=[-0.17, 0, 0.04])
    part('water-pump-gasket', root, PUMP_BODY, pump_gasket(), under=ENGINE, out=[-0.14, 0, 0.04])
    spots = [WB @ Vector((p.x, p.y, 14)) for p in flat(PUMP_BOLTS)]
    bolts('water-pump-bolt', root, spots[:3], (-1, 0, 0), 'bolt-9155180830', ENGINE, [-0.34, 0, 0.06])
    bolts('water-pump-long-bolt', root, spots[3:], (-1, 0, 0), 'bolt-91551f0855', ENGINE, [-0.34, 0, 0.06])
    part('water-inlet-with-thermostat', root, INLET, inlet(), under=ENGINE, out=[0.1, -0.02, 0.06])
    part('thermostat-frame', 'water-inlet-with-thermostat', INLET, thermostat_frame(), under=ENGINE)
    part('thermostat-valve', 'water-inlet-with-thermostat', INLET, thermostat(), moves=True, under=ENGINE)
    revolve(ring := Geo(), RUB, [(29.5, -1), (32.5, -1), (32.5, 1.2), (29.5, 1.2)], N, 36)
    part('water-inlet-gasket', root, INLET, ring, under=ENGINE, out=[0.04, -0.01, 0.03])
    bolts('water-inlet-bolt', root, [N @ Vector((x, y, 7)) for x, y in EARS], (1, 0, 0), 'bolt-9155180620', ENGINE, [0.18, -0.02, 0.06])

    part('coolant-pipe', root, PIPE[4], metal_pipe(), out=[0.02, 0.12, -0.02])
    bolts('coolant-pipe-bolt', root, [(99, 520, 372)], (1, 0, 0), 'bolt-91671a0816', way=[0.08, 0.12, -0.02])
    bolts('coolant-pipe-top-bolt', root, [(150, 643, 270)], (0, 1, 0), 'bolt-91671a0816', way=[0.08, 0.2, -0.02])
    part('coolant-tee', root, (-312, 754, 520), tee(), out=[0, 0.16, 0.05])
    part('coolant-clip', root, (-312, 767, 522), clip_plate(), out=[0, 0.22, 0.05])
    bolts('coolant-clip-bolt', root, [(-312, 742.9, 563)], (0, 1, 0), 'bolt-9155180616', way=[0, 0.22, 0])

    part('inverter-pump', root, ELECTRIC, electric_pump(), out=[0.16, 0, 0.04])
    part('inverter-pump-wire', root, (386, 366, 424), pump_wire(), out=[0.16, -0.04, -0.06])
    part('inverter-pump-impeller', root, ELECTRIC, electric_impeller(), moves=True, out=[0.16, 0.1, 0.04])
    part('inverter-pump-bracket', root, (ELECTRIC[0], 402, ELECTRIC[2]), pump_bracket(), out=[0.16, -0.12, 0.02])
    part('inverter-pump-strap', root, EAR[1], pump_strap(), out=[0.16, 0.07, 0.04])
    bolts('inverter-pump-bolt', root, [EAR[0] + Vector((0, 12.8, 0)), *[p + Vector((0, 14.9, 0)) for p in EAR[1:]]], (0, 1, 0), 'bolt-9167180635', way=[0.16, 0.12, 0.04])

    screwed('inverter-coolant-drain-plug', root, DRAIN, DRAIN_WAY, drain_plug(), out=[0, -0.06, 0.1])

    ways = {'radiator': [0, 0.02, 0.04], 'coolant': [0, 0.14, 0.04], 'inverter': [0.06, 0.1, 0.1]}
    for name, (points, outer, wall, clamp, _) in ROUTES.items():
        part(name, root, points[len(points) // 2], hose(Geo(), points, outer, wall), out=ways[name.split('-')[0]])
        clamps(f'{name}-clamp', root, points, clamp, 12 if outer > 24 else 8)


if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'cooling.glb'))
