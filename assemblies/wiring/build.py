"""
All harnesses of a Prius Plus (ZVW40, left-hand drive): under the hood, behind the dashboard, along both sills, in the roof, in four doors and the tailgate, and under the
seats. With their plugs, channels, connector holders, and grommets.

    uv run blender/room.py routes assemblies/wiring/harness_ways.py && blender/make.sh wiring

In the car's millimeters: x to its left, y up, z to the front. Where they go is in harness_ways.py, and between its places it's the shortest way with room. The thick cable
under the car is an assembly of its own, floor-cable.
"""
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '../../blender'))
import bay  # noqa: E402
import details as D  # noqa: E402
import electrics as E  # noqa: E402
from bay import part, toward  # noqa: E402
from electrics import facing, shifted  # noqa: E402
from hangs import hang  # noqa: E402
from kit import Geo, begin, box, finish, lathe, node, rect, size, slab  # noqa: E402
from harness_ways import WIRES, by_hand  # noqa: E402

V = Vector
BLACK, GRAY, WHITE = 'plastic-black', 'plastic-gray', 'plastic-white'
WAY = {name: [V(p) for p in by_hand(name, line)] for name, line in E.routes(os.path.join(HERE, 'routes.json')).items()}
size({name: [run.thick for run in runs] for name, runs in WIRES.items()}, 'guessed', 'how thick the bundles are: by eye from the drawings, beside their plugs')


def harness(name):
    """All runs of one harness: taped or sleeved bundles, and the plug at each end."""
    g = Geo()
    for run in WIRES[name]:
        line = WAY[run.name]
        long = E.length(line)
        if run.end:
            wide, high, deep, mat = run.end
            deep = min(deep, long * 0.6)
            end, back = V(line[-1]), V(E.part_of(line, max(0, long - deep - 6), long)[0])
            way = (back - end).normalized()
            D.plug(g, end, way, (0, 1, 0) if abs(way.y) < 0.8 else (0, 0, 1), wide, high, deep, mat, ways=0, mate=2, lock='top' if high > 11 else None)
            line = E.part_of(line, 0, long - deep + 2)
        E.run(g, line, run.thick, run.loom, ties=300 if long > 200 else 0)
    return D.has(g, 'plug')


# ---------------------------------------------------------------- What holds them

# Channels: name, the run it's on, from and to (share of its length), size, the way it opens, and whether both halves are parts of their own.
TROUGHS = [
    ('guard-cowl', 'room-cowl', 0.36, 0.56, 28, 26, (0, 0, 1)), ('guard-room-left', 'room-left', 0.52, 0.66, 26, 24, (0, 1, 0)), ('guard-room-tower', 'room-left', 0.2, 0.3, 26, 24, (0, 1, 0)),
    ('guard-room-front', 'room-front', 0.36, 0.44, 17, 16, (0, 1, 0)),
    ('guard-coils', 'engine-row', 0.42, 0.66, 26, 24, (0, 1, 0)), ('guard-engine-end', 'engine-row', 0.72, 0.94, 26, 24, (0, 1, 0)), ('guard-engine-middle', 'engine-row', 0.08, 0.28, 26, 24, (0, 1, 0)),
    ('guard-engine-down', 'engine-down', 0.45, 0.72, 20, 19, (0, 0, 1)), ('guard-engine-low', 'engine-down', 0.78, 0.92, 20, 19, (0, 0, 1)), ('guard-computer', 'engine-to-computer', 0.42, 0.6, 23, 22, (0, 1, 0)),
    ('guard-computer-end', 'engine-to-computer', 0.12, 0.2, 23, 22, (0, 1, 0)), ('guard-gears', 'gear-top', 0.4, 0.72, 19, 18, (0, 1, 0)),
]
SINGLE = [
    ('guard-cowl-left', 'room-cowl', 0.05, 0.13, 28, 26, (0, 0, 1)), ('guard-tower-right', 'room-right', 0.3, 0.42, 20, 18, (0, 1, 0)),
    ('guard-gears-front-1', 'gear-front', 0.35, 0.56, 15, 14, (0, 0, 1)), ('guard-gears-front-2', 'gear-front', 0.62, 0.8, 15, 14, (0, 0, 1)),
]
HOLDERS = {
    # name: (place, face, wide, long, high, cells)
    'holder-dash-left': ((587, 840, 954), 'up', 78, 58, 20, (4, 2)), 'holder-dash-middle': ((80, 970, 1086), 'front', 56, 44, 24, (3, 2)), 'holder-dash-right': ((-577, 884, 1008), 'up', 72, 54, 24, (3, 2)),
    'holder-kick-left-upper': ((706, 562, 888), 'right', 44, 66, 22, (2, 3)), 'holder-kick-right-upper': ((-708, 562, 888), 'left', 44, 66, 22, (2, 3)),
    'holder-kick-left-lower': ((706, 462, 804), 'right', 40, 56, 22, (2, 3)), 'holder-kick-right-lower': ((-708, 442, 822), 'left', 40, 56, 22, (2, 3)),
    'holder-roof-rear': ((242, 1466, -1743), 'up', 48, 28, 22, (3, 1)), 'holder-tailgate': ((-451, 1455, -1839), 'up', 34, 20, 16, (2, 1)), 'holder-cowl': ((-6, 591, 1152), 'front', 42, 36, 24, (2, 2)),
}


def cover(name):
    """The lid of the left or right holder behind the dashboard."""
    (x, y, z), _, wide, long, high, _ = HOLDERS[name]
    g = Geo()
    here = facing((x, y - 5, z), 'down')
    D.molded(g, here, rect(-wide / 2 + 6, wide / 2 - 6, -long / 2 + 5, long / 2 - 5, 3, 3), 0, 11, BLACK, 2, 1.8, 2, 4, (2, 2), 1.4, '>PP<')
    return D.has(g, 'ribs')


def grommet(line, at, r):
    """The rubber plug around a harness where it goes through the wall between engine and cabin."""
    a, b = V(line[at]), V(line[at + (1 if at == 0 else -1)])
    g = Geo()
    here = toward((a.x, a.y, 1118), (0, 0, 1))
    lathe(g, 'rubber', [(r, 30), (r + 2.5, 30), (r + 5, 12), (r + 17, 9), (r + 19, 7), (r + 19, 3), (r + 15, 2), (r + 15, -9), (r + 18, -11), (r + 18, -13), (r + 4, -16), (r + 2, -30), (r, -30)], here, 32)
    for k in range(10):
        D.rib(g, 'rubber', here @ Matrix.Rotation(math.radians(36 * k), 4, 'Z'), (r + 6, 0), (r + 16, 0), 2, 2, 9.5)
    return g


def support(at, turn=0):
    """A clip that a harness is pressed into, on a small steel foot."""
    here = facing(at, 'front', turn)
    g = Geo()
    lathe(g, BLACK, [(11.4, -6), (13, -6), (13, 6), (11.4, 6)], here @ Matrix.Rotation(math.pi / 2, 4, 'Y'), 20)
    box(tongue := Geo(), BLACK, -5, 5, -16, -11, -3, 3, 0.8)
    g.put(tongue, here)
    E.ear(g, here, 0, -14, -90, 9, 13, 6.4, 1.6)
    return D.has(g, 'clips')


def joint(at, face, wide=22, long=26, high=16, mat=GRAY, ways=0):
    """A blind plug that joins wires of one harness: nothing is plugged into it but its own cap."""
    here = facing(at, face)
    rot = here.to_3x3()
    g = Geo()
    D.plug(g, here @ V((0, long / 2, 0)), rot @ V((0, -1, 0)), rot @ V((0, 0, 1)), wide, high, long * 0.7, mat, ways=4, tail=14, mate=5)
    slab(g, BLACK, rect(-wide / 2 + 1, wide / 2 - 1, -high / 2 + 1, high / 2 - 1, 2, 2), 3, here @ Matrix.Translation((0, long / 2 + 5, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'), (), 0.6)
    return D.has(g, 'clips')


def sleeve_cover():
    """The long lid over the engine computer's upper plug."""
    g = Geo()
    here = facing((503, 936, 1539), 'up')
    D.molded(g, here, rect(-19, 19, -39, 39, 5, 3), 0, 15, BLACK, 3, 1.8, 2, 4, (3, 1), 1.4)
    return D.has(g, 'ribs')


def side_cover():
    g = Geo()
    here = facing((733, 773, 1667), 'front')
    D.molded(g, here, rect(-13, 13, -19, 19, 3, 3), 0, 13, BLACK, 2, 1.8, 2, 2, (1, 2), 1.2)
    return D.has(g, 'ribs')


def kick_guard():
    """A plate that keeps feet off the plugs at the left sill."""
    g = Geo()
    here = facing((718, 430, 900), 'right')
    slab(g, BLACK, rect(-36, 36, -26, 26, 7, 4), 2, here, (), 0.6)
    D.ribs(g, BLACK, here, -30, 30, -20, 20, 3, 3, 2, 1.9, 1.3)
    D.clip(g, BLACK, shifted(here, 0, 0, 2), long=9)
    return D.has(g, 'molding')


def quarter_guard():
    g = Geo()
    here = facing((597, 1180, -1424), 'front')
    slab(g, BLACK, [(-26, -24), (26, -18), (22, 24), (-14, 26)], 2, here, (), 0.6)
    D.ribs(g, BLACK, here, -12, 16, -14, 18, 3, 3, 2, 1.9, 1.3)
    D.clip(g, BLACK, shifted(here, 0, 0, 2), long=9)
    return D.has(g, 'molding')


def bond():
    """A braided strap that grounds the inverter's side of the bay, with an eye and a bolt at both ends."""
    g = Geo()
    a, b = V((266, 652, 1497)), V((296, 652, 1497))
    pts = [a, a.lerp(b, 0.3) + V((0, 9, 0)), a.lerp(b, 0.7) + V((0, 9, 0)), b]
    D.skin(g, 'steel-bare', D.along(pts, 3), lambda s, t: 2.2 + 1.8 * abs(math.cos(t)), 12)
    for p, s in ((a, -1), (b, 1)):
        slab(g, 'copper', [V((s * -2 + 7 * math.cos(t), 7 * math.sin(t))) for t in (math.radians(24 * k) for k in range(15))], 1.4, facing(p + V((s * 3, 0, 0)), 'up'), (), 0.3)
        D.bolt(g, p + V((s * 3, 1.4, 0)), (0, 1, 0), 6, '5T')
    return D.has(g, 'plug', 'wires')


# Meant: a harness lies in its channels and holders, and its branches leave through them.
HARNESS = [*WIRES]
MEANT = [(f'{name}$', other) for name in HARNESS for other in ('guard-', 'holder-', 'harness-support', 'wire-joint', 'grommet-', 'computer-plug-cover')] + [
    *((f'{name}{end}', f'{name}{end}') for name, *_ in TROUGHS for end in ('',)), ('holder-dash', 'holder-dash'), ('grommet-', 'guard-')]


def build():
    begin((0, 0, 0))
    root = 'wiring'
    node(root)
    on = hang('wiring', root, ['tailgate', 'front-door', 'rear-door'])
    moves = {'tailgate-wire': on['tailgate'], **{name.replace('door-', 'door-wire-'): parent for name, parent in on.items() if 'door' in name}}
    with bay.in_car():
        for name in HARNESS:
            part(name, moves.get(name, root), WAY[WIRES[name][0].name][0], harness(name), out=[0, 0.12 if 'floor' not in name else 0.05, 0])
        for name, run, a, b, wide, high, up in TROUGHS:
            line = WAY[run]
            long = E.length(line)
            piece = E.part_of(line, a * long, b * long)
            part(name, root, piece[0], E.trough(Geo(), piece, wide, high, up, feet=((long * (b - a) * 0.5, 1),)), out=[0, -0.03, 0.03])
            part(f'{name}-lid', root, piece[-1], E.trough(Geo(), piece, wide, high, up, lid=True), out=[0, 0.05, 0.05])
        for name, run, a, b, wide, high, up in SINGLE:
            line = WAY[run]
            long = E.length(line)
            piece = E.part_of(line, a * long, b * long)
            part(name, root, piece[0], E.trough(Geo(), piece, wide, high, up), out=[0, 0.04, 0.04])
        for name, (at, face, wide, long, high, cells) in HOLDERS.items():
            part(name, root, at, E.holder(Geo(), facing(at, face), wide, long, high, cells), out=[0, 0.05, 0])
        part('holder-dash-left-lid', root, (587, 835, 954), cover('holder-dash-left'), out=[0, -0.06, 0])
        part('holder-dash-right-lid', root, (-577, 879, 1008), cover('holder-dash-right'), out=[0, -0.06, 0])
        part('grommet-left', root, (330, 640, 1118), grommet(WAY['room-cowl'], 0, 11.4), out=[0, 0, 0.05])
        part('grommet-right', root, (-560, 760, 1118), grommet(WAY['room-cowl'], -1, 11.4), out=[0, 0, 0.05])
        for k, at in enumerate((E.part_of(WAY['room-cowl'], 250, 300)[0], E.part_of(WAY['room-cowl'], 700, 750)[0]), 1):
            part(f'harness-support-{k}', root, at, support(at), out=[0, 0, 0.04])
        part('wire-joint-1', root, (641, 700, 1500), joint((641, 700, 1500), 'up'), out=[0, 0.04, 0])
        part('wire-joint-2', root, (107, 640, 1152), joint((107, 640, 1152), 'up'), out=[0, 0.04, 0])
        part('wire-joint-3', root, (-619, 700, 1200), joint((-619, 700, 1200), 'up'), out=[0, 0.04, 0])
        part('wire-joint-cold', root, (593, 880, 1440), joint((593, 880, 1440), 'up'), out=[0, 0.04, 0])
        part('computer-plug-cover', root, (503, 943, 1539), sleeve_cover(), out=[0, 0.06, 0])
        part('fuse-box-side-cover', root, (733, 773, 1675), side_cover(), out=[0, 0, 0.05])
        part('guard-kick-left', root, (713, 430, 900), kick_guard(), out=[-0.05, 0, 0])
        part('guard-quarter-left', root, (596, 1180, -1420), quarter_guard(), out=[0, 0, 0.05])
        part('ground-strap', root, (281, 661, 1497), bond(), out=[0, 0.05, 0])


if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'wiring.glb'))
