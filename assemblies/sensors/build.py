"""
What a Prius Plus (ZVW40, left-hand drive) feels, sees, and hears with: radar, cameras, crash sensors, oxygen sensors, antennas, microphones, and the
small switches that other assemblies left out. Also the instruments' frame and glass.

    blender/make.sh sensors

In the car's millimeters: x to its left, y up, z to the front. Where each sits comes from the catalog's drawings: through the fitted camera of
`blender/drawing.py` for those drawn in the whole car, else beside the part it's drawn on. Then the nearest place with room.
"""
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
import bay  # noqa: E402
import details as D  # noqa: E402
import electrics as E  # noqa: E402
from bay import part, toward  # noqa: E402
from electrics import facing, shifted  # noqa: E402
from hangs import hang  # noqa: E402
from kit import Geo, begin, box, circle, finish, lathe, loft, node, rect, size, slab  # noqa: E402

V = Vector
BLACK, GRAY, WHITE = 'plastic-black', 'plastic-gray', 'plastic-white'
FLIP = Matrix.Scale(-1, 4, (1, 0, 0))
RADAR = size((96, 76, 34), 'guessed', 'radar, by its plug and bolts in photos')
THREAD = size(18, 'published', 'oxygen sensors: M18x1.5, with a 22 mm hexagon')


def twice(name, root, spot, geo, sides=('left', 'right'), **extras):
    """The same shape on both sides of the car, mirrored."""
    part(f'{name}-{sides[0]}', root, spot, geo, **extras)
    out = extras.pop('out', None)
    part(f'{name}-{sides[1]}', root, (-spot[0], *spot[1:]), Geo().put(geo, FLIP), **({'out': [-out[0], *out[1:]]} if out else {}), **extras)


def spun(geo, place, *more):
    rot = place.to_3x3()
    return place @ V(more[0]), rot @ V(more[1])


# ---------------------------------------------------------------- Radar and cameras


def radar():
    """The radar behind the emblem: a dark dome toward the front, a cast back with its plug, and arms with rubber ears for its bolts."""
    w, l, h = RADAR
    g = Geo()
    here = facing((0, 702, 2132), 'front')
    D.body(g, 'aluminum-cast', here, rect(-w / 2 + 2, w / 2 - 2, -l / 2 + 2, l / 2 - 2, 8, 4), 0, 14, 1, 2, 2)
    D.fins(g, 'aluminum-cast', here @ Matrix.Rotation(math.pi, 4, 'X'), -34, 34, -24, 24, 5, 9, 2.2)
    D.body(g, 'plastic-black-grained', here, rect(-w / 2, w / 2, -l / 2, l / 2, 12, 5), 12, h, 7, 0.6, 5)
    for s in (-1, 1):
        for y in (-22, 24):
            E.ear(g, here, s * (w / 2 - 3), y, 0 if s > 0 else 180, 10, 14, 6.4, 3, BLACK)
    rot = here.to_3x3()
    D.plug(g, here @ V((0, -l / 2 + 4, 7)), rot @ V((0, -1, 0)), rot @ V((0, 0, 1)), 34, 13, 26, GRAY, ways=8, tail=22, mate=3)
    D.label(g, here @ Matrix.Translation((0, 26, -0.05)) @ Matrix.Rotation(math.pi, 4, 'Y'), 'radar', wide=40)
    return D.has(g, 'casting', 'machined')


def radar_bracket():
    """Two bent arms and the bar between them, from the front bar to the radar's ears."""
    g = Geo()
    for s in (-1, 1):
        x = s * (RADAR[0] / 2 + 9)
        E.bracket(g, 'paint-black', [(x, 744, 2128), (x, 664, 2128), (x, 650, 2116), (x, 650, 2090)] if s > 0 else [(x, 650, 2090), (x, 650, 2116), (x, 664, 2128), (x, 744, 2128)], 16, (1, 0, 0), 2, [(2 if s > 0 else 0, 0.6)])
    E.bracket(g, 'paint-black', [(-70, 650, 2098), (70, 650, 2098)], 14, (0, 0, 1), 2)
    return D.has(g, 'pressing', 'ribs')


def rear_camera():
    """The reversing camera: a small eye in a hood, on a plate with two square holes for clips."""
    g = Geo()
    here = toward((98, 974, -2149), (0, -0.55, -0.84), (1, 0, 0))
    slab(g, BLACK, rect(-19, 19, -21, 21, 5, 4), 2.4, here, (), 0.6)
    for x, y in ((-25, 14), (25, -12)):
        slab(g, BLACK, rect(x - 11, x + 11, y - 10, y + 10, 3, 3), 2.4, here, [[V(p) for p in rect(x - 5, x + 5, y - 5, y + 5, 1, 2)]], 0.4)
        slab(g, 'plastic-tank', rect(x - 7, x + 7, y - 7, y + 7, 1.5, 2), 2, shifted(here, 0, 0, 2.2), (), 0.4)
    E.bay_stack(g, BLACK, here, [(0, -15, 15, -17, 17, 4), (10, -13, 13, -15, 13, 4), (19, -11.5, 11.5, -15, 9, 4)])
    E.bay_stack(g, 'plastic-black-gloss', here, [(18, -11, 11, -14, 9, 5), (25, -10, 10, -13, 8, 6), (27, -7, 7, -10, 5, 5)])
    lathe(g, 'plastic-black-gloss', [(6.4, 26), (6.4, 28.4), (5.2, 29)], shifted(here, 0, -2.5), 24)
    lathe(g, 'glass-clear', [(5.2, 28.4), (4, 29.6), (2, 30.2), (0.05, 30.4)], shifted(here, 0, -2.5), 24)
    rot = here.to_3x3()
    D.plug(g, here @ V((0, 2, 1)), rot @ V((0, 0, -1)), rot @ V((0, 1, 0)), 17, 13, 16, WHITE, ways=4, tail=12)
    D.raised(g, BLACK, shifted(here, 0, 16, 2.4), 'UPPER', 4, 0.3)
    return D.has(g, 'molding', 'holes')


SCREEN = V((0, 0.875, 0.484))  # the way out of the windshield where the camera looks through it


def screen_place(x, y, z):
    return toward((x, y, z), SCREEN, (1, 0, 0))


def front_camera():
    """The camera itself, under its cover: a flat black case with a funnel in front of its eye."""
    g = Geo()
    here = screen_place(0, 1360, 674)
    outline = [(-46, 40), (-30, -34), (30, -34), (46, 40)]
    D.body(g, BLACK, here, outline[::-1], -14, 2, 1.5, 1, 2)
    slab(g, BLACK, [(-32, 30), (-12, -6), (12, -6), (32, 30)][::-1], 0.8, shifted(here, 0, 0, 2), (), 0.2)
    lathe(g, 'plastic-black-gloss', [(6, 0), (6, 6), (4.6, 7), (4.4, 5.6)], shifted(here, 0, -16, 1), 24)
    lathe(g, 'glass-clear', [(4.4, 5.8), (2.5, 6.8), (0.05, 7)], shifted(here, 0, -16, 1), 20)
    for s in (-1, 1):
        for y in (-22, 24):
            box(tab := Geo(), 'aluminum-machined', *sorted((s * (33 + (y + 34) * 0.2), s * (40 + (y + 34) * 0.2))), y - 4, y + 4, -8, -4, 0.6)
            g.put(tab, here)
    rot = here.to_3x3()
    D.plug(g, here @ V((0, -32, -7)), rot @ V((0, -1, 0)), rot @ V((0, 0, 1)), 24, 10, 14, WHITE, ways=6, tail=10, lock=None)
    D.label(g, here @ Matrix.Translation((0, 6, -14.05)) @ Matrix.Rotation(math.pi, 4, 'Y'), 'computer-camera')
    return D.has(g, 'molding', 'bosses')


def camera_latch():
    """The wire-like frame that presses the camera against its holder on the glass."""
    g = Geo()
    here = screen_place(0, 1352, 668)
    for a, b in (((-40, 34), (-30, -32)), ((40, 34), (30, -32)), ((-30, -32), (30, -32)), ((-40, 34), (40, 34))):
        D.rib(g, 'steel-galvanized', here, a, b, 1.6, 5, -9, 0)
    for s in (-1, 1):
        box(hook := Geo(), 'steel-galvanized', *sorted((s * 38, s * 44)), 28, 36, -9, 2, 0.4)
        g.put(hook, here)
    return D.has(g, 'pressing', 'flange', 'holes')


def camera_heater():
    """The funnel on the glass that keeps glare away, with heating wires so it never fogs."""
    g = Geo()
    here = screen_place(0, 1366, 678)
    slab(g, BLACK, [(-30, 28), (-10, -14), (10, -14), (30, 28)][::-1], 1, here, (), 0.2)
    for k in range(5):
        y = -8 + 8 * k
        half = 8 + (y + 14) * 0.45
        D.skin(g, 'copper', D.along([here @ V((-half, y, 1.3)), here @ V((half, y, 1.3))], 10), 0.4, 6)
    D.wires(g, [here @ V((10, -12, 0)), here @ V((24, -22, -3)), here @ V((40, -30, -6))], 2, 1.4)
    rot = here.to_3x3()
    D.plug(g, here @ V((44, -32, -7)), rot @ V((-0.8, 0.5, 0)), rot @ V((0, 0, 1)), 10, 7, 10, WHITE, ways=0, lock=None)
    return D.has(g, 'molding', 'clips', 'ribs')


def camera_lid():
    """The small lid on the cover's underside."""
    g = Geo()
    here = toward((-21, 1346, 640), (0, -0.88, -0.47), (1, 0, 0))
    slab(g, 'plastic-black-grained', rect(-12, 12, -13, 13, 3, 3), 1.6, here, (), 0.5)
    for s in (-1, 1):
        D.clip(g, BLACK, here @ Matrix.Translation((0, s * 8, -1.4)) @ Matrix.Rotation(math.pi, 4, 'X'), wide=5, long=7)
    D.rib(g, BLACK, shifted(here, 0, 0, 1.6), (-8, 0), (8, 0), 1, 1)
    return D.has(g, 'molding', 'clips', 'ribs')


# ---------------------------------------------------------------- Crash


def crash_front():
    g = E.sensor(Geo(), facing((482, 559, 1984), 'front'), 34, 34, 20, (20, 15, 24), ears=((1, 0), (-1, 0)))
    D.label(g, facing((482, 562, 2004.1), 'front'), 'unread-tag', wide=18)
    return g


def crash_side(at, face, wires=2):
    here = facing(at, face)
    g = E.sensor(Geo(), here, 28, 30, 17, (18, 13, 20), ears=((0, 1),))
    D.label(g, shifted(here, 0, 2, 17.05), 'unread-tag', wide=17)
    return g


# ---------------------------------------------------------------- Engine and exhaust


def probe(at, out, wire, plug_way, mat='steel-bare'):
    """An oxygen sensor: its slotted nose in the pipe, the 22 mm hexagon, a stepped steel tube, a rubber end, and the cable to its plug."""
    g = Geo()
    here = toward(at, out)
    lathe(g, mat, [(0.05, -16), (5, -16), (5.6, -15), (5.6, -4), (9, -4), (9, 6)], here, 20)
    for k in range(4):
        lathe(g, 'steel-zinc-plated', [(9, 0.5 + 1.5 * k), (9.5, 1.2 + 1.5 * k), (9, 2 + 1.5 * k)], here, 20)
    lathe(g, 'steel-bare', [(12.6, 5.6), (12.6, 7.4), (11, 7.6)], here, 24)
    D.hexhead(g, shifted(here, 0, 0, 7.4), 22, 9, 0, '4T', mat)
    lathe(g, mat, [(9.4, 16), (9.4, 30), (8.6, 31), (8.6, 38), (7.6, 39), (7.6, 48), (6.6, 49)], here, 24)
    lathe(g, 'rubber', [(6.6, 47), (6.6, 50), (5, 53), (3.4, 53)], here, 20)
    end = here @ V((0, 0, 51))
    line = [end, end + V(out).normalized() * 16, *(V(p) for p in wire)]
    D.skin(g, 'rubber', D.along(line, 6), 3.4, 8)
    D.plug(g, V(wire[-1]), -V(plug_way).normalized(), (0, 1, 0), 19, 17, 30, GRAY, ways=0, mate=4)
    return D.has(g, 'machined', 'wires', 'bosses', 'letters', 'casting')


def knock():
    """A ring that's screwed hard to the block, with a crystal inside: it hears the engine knock."""
    g = Geo()
    here = toward((-58, 527, 1412), (0, 0.24, -0.97))
    lathe(g, 'steel-zinc-plated', [(10, -2), (13, -2), (13, 1), (10, 1)], here, 28)
    lathe(g, BLACK, [(6, 1), (13.5, 1), (14, 2), (14, 13), (13, 14.5), (6, 14.5)], here, 28)
    lathe(g, 'steel-zinc-plated', [(6, 14.4), (9.4, 14.4), (9.4, 15.6), (6, 15.6)], here, 24)
    D.bolt(g, here @ V((0, 0, 15.6)), here.to_3x3() @ V((0, 0, 1)), 8, '8T', washer=False)
    rot = here.to_3x3()
    D.plug(g, here @ V((0, -12, 7.5)), rot @ V((0, -1, 0)), rot @ V((0, 0, 1)), 17, 12, 20, GRAY, ways=2, tail=14, mate=3)
    return D.has(g, 'molding', 'letters')


def oil_switch():
    """The oil pressure switch: a hexagon with a round plastic cap, and a single wire."""
    g = Geo()
    here = toward((-298, 592, 1436), (0, 0.24, -0.97))
    lathe(g, 'steel-zinc-plated', [(4.8, -10), (4.8, 0.5)], here, 16)
    D.hexhead(g, here, 24, 9, 0, '4T')
    lathe(g, 'steel-zinc-plated', [(11, 9), (11, 12), (9.6, 13.4)], here, 24)
    lathe(g, BLACK, [(9.6, 12), (9.6, 18), (6.5, 20), (6.5, 26), (0.05, 26)], here, 20)
    rot = here.to_3x3()
    D.plug(g, here @ V((0, 0, 22)), rot @ V((0, 0, 1)), rot @ V((0, 1, 0)), 15, 14, 22, GRAY, ways=1, tail=12)
    return D.has(g, 'machined', 'bosses', 'casting', 'letters')


def height_sensor():
    """It measures how deep the rear sinks, on the right rear arm: a small box with a lever, and a rod with a ball at both ends."""
    g = Geo()
    here = facing((-428, 372, -1262), 'right')
    E.bracket(g, 'steel-galvanized', [(-424, 436, -1262), (-424, 330, -1262)], 40, (0, 0, 1), 2.2, [(0, 0.12)])
    D.body(g, BLACK, here, rect(-18, 18, -16, 18, 4, 3), 0, 18, 1.5, 0.5, 2)
    lathe(g, 'steel-zinc-plated', [(5, 17), (5, 22), (0.05, 22)], here, 16)
    lever = [(0, 0), (-34, -8)]
    D.rib(g, 'steel-galvanized', here, *lever, 3, 9, 20, 0)
    D.skin(g, 'steel-zinc-plated', D.along([here @ V((-34, -8, 27)), here @ V((-34, -42, 27))], 6), 2.6, 10)
    for y in (-8, -42):
        lathe(g, BLACK, [(0.05, 20), (5, 20), (6.4, 24), (6.4, 29), (4, 32), (0.05, 32.5)], shifted(here, -34, y), 18)
    rot = here.to_3x3()
    D.plug(g, here @ V((14, 4, 9)), rot @ V((1, 0, 0)), rot @ V((0, 0, 1)), 20, 13, 22, GRAY, ways=3, tail=14, mate=3)
    return D.has(g, 'molding', 'bosses', 'letters', 'pressing')


# ---------------------------------------------------------------- Radio, key, and voice


def antenna_amplifier(at, wide, tails):
    """A small amplifier for the antenna in a window, screwed to steel, with its leads."""
    here = facing(at, 'rear')
    g = E.unit(Geo(), here, wide, 34, 15, [(-wide * 0.24, 20, 9, 3)], tabs=1, label=[('unread-tag', 0, 0, 24)], ends=1)
    E.ear(g, here, wide / 2 - 2, 6, 0, 13, 15, 6.6, 2)
    for tail in tails:
        line = [here @ V((wide * 0.2, -16, 7)), here @ V((wide * 0.24, -28, 7)), *(V(p) for p in tail)]
        D.skin(g, 'rubber', D.along(line, 6), 1.8, 8)
        D.plug(g, line[-1], line[-2] - line[-1], (0, 0, 1), 11, 11, 18, WHITE, ways=0)
    return D.has(g, 'wires')


def light_sensor():
    """The light sensor for the headlights: a small dark dome in the dashboard, and its plug below."""
    g = Geo()
    here = facing((-97, 1069, 1131), 'up')
    lathe(g, 'plastic-black-gloss', [(8.6, -1), (8.6, 0.4), (7.4, 1.6), (4.5, 3), (0.05, 3.6)], here, 28)
    D.body(g, BLACK, here @ Matrix.Rotation(math.pi, 4, 'X'), rect(-6.5, 6.5, -6, 6, 1.5, 2), 0, 12, 0.8, 0, 1)
    for s in (-1, 1):
        D.clip(g, BLACK, here @ Matrix.Translation((s * 6.5, 0, -6)) @ Matrix(((0, 0, s, 0), (s, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))), wide=5, long=8)
    rot = here.to_3x3()
    D.plug(g, here @ V((0, 0, -10)), rot @ V((0, 0, -1)), rot @ V((0, 1, 0)), 12, 9, 13, WHITE, ways=3, tail=10, lock=None)
    return D.has(g, 'molding', 'bosses', 'letters')


def microphone(x):
    """A microphone board above the lamp unit's grille."""
    g = Geo()
    here = facing((x, 1441, 330), 'up')
    D.body(g, BLACK, here, rect(-26, 26, -8, 8, 2, 2), 0, 8, 1, 0.3, 1)
    for dx in (-14, 14):
        lathe(g, 'aluminum-machined', [(4.6, 7.6), (4.6, 10.4), (4, 11), (0.05, 11)], shifted(here, dx), 18)
    rot = here.to_3x3()
    D.plug(g, here @ V((24, 0, 4)), rot @ V((1, 0, 0)), rot @ V((0, 0, 1)), 10, 6.4, 9, WHITE, ways=2, tail=8, lock=None)
    D.label(g, shifted(here, 0, 0, 8.05), 'unread-tag', wide=14)
    return D.has(g, 'molding', 'bosses')


def antenna_nut():
    g = Geo()
    here = toward((0, 1538, -1666), (0, -0.98, -0.17))
    D.hexhead(g, here, 24, 7, 15, '4T')
    return g


def condenser():
    """The radio's noise filter: a round can in a black case, on a tab that grounds it."""
    g = Geo()
    here = facing((599, 1128, -1656), 'left', 90)
    lathe(g, BLACK, [(9, -22), (10, -21), (10, 18), (9, 20), (0.05, 20)], here @ Matrix.Translation((0, 0, 10)) @ Matrix.Rotation(math.pi / 2, 4, 'X'), 24)
    E.ear(g, here, 8, 0, 0, 14, 14, 6.6, 1.6)
    rot = here.to_3x3()
    D.wires(g, [here @ V((0, -20, 10)), here @ V((0, -34, 10))], 1, 2)
    D.plug(g, here @ V((0, -48, 10)), rot @ V((0, 1, 0)), rot @ V((0, 0, 1)), 11, 9, 16, WHITE, ways=0)
    return D.has(g, 'molding', 'letters')


def buzzer():
    """The buzzer for the key, in the left front corner of the bay: a small sealed horn."""
    g = Geo()
    here = facing((701, 781, 1318), 'front')
    D.body(g, BLACK, here, rect(-17, 17, -14, 14, 3, 3), 0, 14, 1.5, 0.5, 1)
    lathe(g, BLACK, [(12, 13), (12, 19), (10, 20.5), (6, 20.5), (6, 18), (0.05, 18)], here, 24)
    rot = here.to_3x3()
    D.plug(g, here @ V((0, 0, 1)), rot @ V((0, 0, -1)), rot @ V((0, 1, 0)), 16, 12, 18, GRAY, ways=2, tail=10)
    return D.has(g, 'molding', 'bosses', 'letters')


# ---------------------------------------------------------------- Switches and knobs


def door_switch(at, out):
    """The switch in a door's frame: a rubber-topped pin that the closed door pushes in, on a round foot with one screw."""
    g = Geo()
    here = toward(at, out, (0, 1, 0))
    lathe(g, BLACK, [(9, -18), (10, -17), (10, -2), (12, -1.6), (12, 1), (8, 2), (6, 7), (4.6, 7.6)], here, 24)
    lathe(g, 'rubber', [(5.6, 7), (5, 9), (4, 13), (3, 14.4), (0.05, 14.8)], here, 18)
    E.ear(g, here, 9, 0, 0, 7, 12, 5.4, 2, BLACK)
    rot = here.to_3x3()
    D.plug(g, here @ V((0, 0, -16)), rot @ V((0, 0, -1)), rot @ V((0, 1, 0)), 14, 11, 16, WHITE, ways=1, tail=10)
    return D.has(g, 'molding', 'letters')


def mirror_switch():
    """The switch for the mirrors, in front of the window switches."""
    g = Geo()
    here = facing((671, 774, 541), 'up')
    D.body(g, BLACK, here, rect(-14, 14, -16, 16, 2, 2), -8, 18, 1, 0.5, 1)
    lathe(g, 'plastic-soft-black', [(11, 17), (11, 20), (9.4, 21), (0.05, 20.4)], here, 28)
    for a in range(4):
        slab(g, 'label-white', [V((-1.6, 6.4)), V((1.6, 6.4)), V((0, 8.6))], 0.2, here @ Matrix.Rotation(math.pi / 2 * a, 4, 'Z') @ Matrix.Translation((0, 0, 20.7)), (), 0.03)
    rot = here.to_3x3()
    D.plug(g, here @ V((0, 0, -7)), rot @ V((0, 0, -1)), rot @ V((0, 1, 0)), 20, 11, 14, WHITE, ways=6, tail=10)
    return D.has(g, 'molding', 'clips', 'letters', 'bosses')


def seat_knob(at, long, wide, lean):
    """A knob of the driver's seat switch: a soft bar on two pins."""
    g = Geo()
    here = facing(at, 'left', lean)
    E.bay_stack(g, 'plastic-trim-gray', here, [(0, -long / 2, long / 2, -wide / 2, wide / 2, wide * 0.45), (4, -long / 2, long / 2, -wide / 2, wide / 2, wide * 0.45), (7, -long / 2 + 2, long / 2 - 2, -wide / 2 + 2, wide / 2 - 2, wide * 0.35)])
    for k in range(-2, 3):
        D.rib(g, 'plastic-trim-gray', shifted(here, k * 3), (0, -wide * 0.22), (0, wide * 0.22), 0.6, 1, 6.9, 0.2)
    return D.has(g, 'molding', 'bosses', 'ribs')


def tire_switch():
    """The button that tells the car its tires have the right pressure now."""
    g = Geo()
    here = facing((623, 805, 676), 'rear')
    D.body(g, BLACK, here @ Matrix.Rotation(math.pi, 4, 'Y'), rect(-10, 10, -12, 12, 2, 2), 0, 36, 1, 0, 1)
    slab(g, 'plastic-black-grained', rect(-11.5, 11.5, -13.5, 13.5, 2, 2), 1.6, here, (), 0.4)
    lathe(g, 'plastic-soft-black', [(6.4, 1.4), (6.4, 3), (5.6, 3.6), (0.05, 3.4)], here, 24)
    D.raised(g, 'label-white', shifted(here, 0, -9.4, 1.55), 'SET', 3, 0.15)
    rot = here.to_3x3()
    D.plug(g, here @ V((0, 0, -34)), rot @ V((0, 0, -1)), rot @ V((0, 1, 0)), 15, 11, 14, WHITE, ways=4, tail=10)
    return D.has(g, 'molding', 'clips', 'bosses')


def stop_adjuster():
    """The threaded sleeve that holds the brake lamp's switch, and sets when it closes."""
    g = Geo()
    here = toward((356, 820, 1030), (0, 0.4, -0.92))
    lathe(g, 'plastic-white', [(7.6, 0), (11, 0), (11, 3), (9, 3.4), (9, 14), (7.6, 14)], here, 24)
    lathe(g, 'plastic-white', [(7.6, 14), (7.4, 14), (7.4, 0), (7.6, 0)], here, 24)
    for s in (-1, 1):
        box(wing := Geo(), WHITE, *sorted((s * 9, s * 14)), -2.4, 2.4, 0, 3, 0.4)
        g.put(wing, here)
    return D.has(g, 'molding', 'clips', 'ribs')


# ---------------------------------------------------------------- The instruments

METER = toward((-4, 1082, 1002), (0, 0.147, -0.989), (-1, 0, 0))


def meter_outline(by=0.0):
    return [V(p) for p in D.grown([V((-198 + 0, -24)), V((198, -24)), V((198, 8)), V((168, 23)), V((-168, 23)), V((-198, 8))], by)]


def meter_frame():
    """The dark frame between glass and displays, with its three windows."""
    g = Geo()
    windows = [rect(-186, 60, -20, -4, 2, 2), rect(-160, 60, 2, 18, 2, 2), rect(72, 160, -18, 17, 3, 2)]
    slab(g, 'plastic-black-gloss', meter_outline(), 1, shifted(METER, 0, 0, 3), [[V(p) for p in w] for w in windows], 0.2)
    return D.has(g, 'molding', 'clips', 'ribs')


def meter_glass():
    g = Geo()
    slab(g, 'glass-clear', meter_outline(1), 1, shifted(METER, 0, 0, 5.2), (), 0.3)
    return D.has(g, 'glass')


def meter_lens():
    g = Geo()
    slab(g, 'lamp-clear', rect(-184, 58, -19, -5, 1, 2), 0.7, shifted(METER, 0, 0, 1.9), (), 0.2)
    return D.has(g, 'glass')


def meter_back():
    """The black lid on the instruments' back, with stiffening ribs and a notch for their plug."""
    g = Geo()
    here = METER @ Matrix.Translation((0, -11, -59.5)) @ Matrix.Rotation(math.pi, 4, 'Y')
    outline = [V((-176, -21)), V((176, -21)), V((184, 14)), V((160, 24)), V((76, 24)), V((74, 10)), V((14, 10)), V((12, 24)), V((-160, 24)), V((-184, 14))]
    slab(g, BLACK, outline, 2, here, (), 0.5)
    D.ribs(g, BLACK, here, -160, 160, -17, -4, 4, 12, 1, 2, 1.4)
    for x in (-168, 168):
        D.boss(g, BLACK, here, x, -14, 5, 3.4, 9, 2)
    return D.has(g, 'molding', 'ribs', 'bosses')


def meter_bracket(side):
    """A small foot that carries one end of the instruments."""
    x = 196 * side
    pts = [(x, 1024, 1046), (x, 1024, 1022), (x, 1002, 1016), (x, 982, 1016)]
    g = Geo()
    E.bracket(g, 'steel-galvanized', pts if side > 0 else pts, 26, (1, 0, 0), 1.8, [(0, 0.4), (2, 0.5)])
    return D.has(g, 'pressing', 'ribs')


# Meant: what's under the camera's cover touches it, and the instruments' layers lie on each other.
MEANT = [('front-camera', 'front-camera'), ('meter-', 'meter-'), ('radar$', 'radar-bracket'), ('stop-', 'stop-')]


def build():
    begin((0, 0, 0))
    root = 'sensors'
    node(root)
    on = hang('sensors', root, ['tailgate', 'front-door'], hands=('left',))
    with bay.in_car():
        part('radar', root, (0, 702, 2140), radar(), out=[0, 0, 0.12])
        part('radar-bracket', root, (0, 690, 2110), radar_bracket(), out=[0, 0, 0.06])
        part('rear-camera', on['tailgate'], (98, 978, -2157), rear_camera(), out=[0, -0.02, -0.1])
        part('front-camera', root, (0, 1378, 662), front_camera(), out=[0, -0.1, -0.05])
        part('front-camera-latch', root, (0, 1370, 656), camera_latch(), out=[0, -0.14, -0.07])
        part('front-camera-heater', root, (0, 1387, 667), camera_heater(), out=[0, -0.04, -0.02])
        part('front-camera-lid', root, (-21, 1346, 640), camera_lid(), out=[0, -0.06, -0.03])
        twice('crash-sensor-front', root, (482, 559, 1994), crash_front(), out=[0.03, 0, 0.08])
        twice('crash-sensor-pillar', root, (745, 545, -147), crash_side((736, 545, -147), 'left'), out=[-0.08, 0, 0])
        twice('crash-sensor-rear', root, (685, 718, -999), crash_side((676, 718, -999), 'left'), out=[-0.08, 0, 0])
        part('air-fuel-sensor', root, (60, 540, 1280), probe((60, 527, 1297), (0, 0.42, -0.9), [(70, 588, 1232), (110, 610, 1236), (150, 612, 1262)], (1, 0, 0.6)), out=[0, 0.06, -0.12])
        part('oxygen-sensor', root, (-60, 300, 768), probe((-56, 283, 770), (-0.35, 0.94, 0), [(-96, 352, 770), (-130, 352, 762), (-160, 332, 730), (-172, 318, 690)], (-0.3, -0.35, -1)), out=[-0.05, 0.12, 0])
        part('knock-sensor', root, (-58, 526, 1404), knock(), out=[0, 0.02, -0.1])
        part('oil-pressure-switch', root, (-298, 592, 1422), oil_switch(), out=[0, 0.03, -0.1])
        part('height-sensor', root, (-430, 370, -1260), height_sensor(), out=[-0.08, -0.04, 0])
        part('antenna-amplifier-right', on['tailgate'], (-322, 1406, -1954), antenna_amplifier((-322, 1409, -1950), 56, [[(-350, 1372, -1950)]]), out=[0, 0, -0.1])
        part('antenna-amplifier-middle', on['tailgate'], (-190, 1409, -1956), antenna_amplifier((-196, 1411, -1950), 50, []), out=[0, 0, -0.1])
        part('antenna-nut', root, (0, 1538, -1666), antenna_nut(), out=[0, -0.06, 0])
        part('radio-filter', root, (599, 1129, -1656), condenser(), out=[-0.08, 0, 0])
        part('key-buzzer', root, (701, 781, 1329), buzzer(), out=[0, 0.06, 0.06])
        part('key-antenna-front', root, (0, 598, 498), E.bar_antenna(Geo(), facing((-4, 593, 498), 'up'), 84), out=[0, 0.05, -0.05])
        part('key-antenna-middle', root, (0, 502, -402), E.bar_antenna(Geo(), facing((-4, 497, -402), 'up'), 84), out=[0, 0.06, 0])
        part('key-antenna-rear', root, (-151, 418, -1182), E.bar_antenna(Geo(), facing((-154, 412, -1182), 'up'), 84), out=[0, 0.06, 0])
        part('key-antenna-outside', root, (59, 649, -2253), E.bar_antenna(Geo(), facing((52, 643, -2253), 'up'), 132, 18, 12), out=[0, 0, -0.1])
        part('light-sensor', root, (-97, 1060, 1131), light_sensor(), out=[0, 0.05, 0])
        part('microphone', root, (62, 1447, 330), microphone(56), out=[0, -0.05, 0])
        part('microphone-amplifier', root, (-58, 1447, 330), microphone(-62), out=[0, -0.05, 0])
        twice('front-door-switch', root, (772, 868, -121), door_switch((772, 868, -121), (0.1, 0, 1)), out=[0, 0, 0.06])  # On the pillar's face, above what David's photo shows of it
        twice('rear-door-switch', root, (771, 543, -1044), door_switch((768, 543, -1044), (0.9, 0, 0.44)), out=[0.06, 0, 0.02])
        part('mirror-switch', on['front-door-left'], (674, 776, 541), mirror_switch(), out=[0, 0.05, 0])
        part('seat-knob-slide', root, (672, 538, 192), seat_knob((669, 530, 192), 56, 13, 0), out=[0.04, 0, 0])
        part('seat-knob-back', root, (672, 552, 140), seat_knob((669, 552, 143), 40, 12, 80), out=[0.04, 0, 0])
        part('tire-pressure-switch', root, (623, 805, 690), tire_switch(), out=[0, 0, -0.08])
        part('stop-switch-sleeve', root, (356, 820, 1030), stop_adjuster(), out=[0, 0.03, -0.06])
        part('meter-frame', root, METER.translation, meter_frame(), out=[0, 0, -0.06])
        part('meter-lens', root, METER.translation, meter_lens(), out=[0, 0, -0.03])
        part('meter-glass', root, METER.translation, meter_glass(), out=[0, 0, -0.09])
        part('meter-back', root, METER @ V((0, -11, -56)), meter_back(), out=[0, 0, 0.05])
        for name, side in (('left', 1), ('right', -1)):
            part(f'meter-bracket-{name}', root, (196 * side, 1004, 1024), meter_bracket(side), out=[0, -0.05, 0])


if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'sensors.glb'))
