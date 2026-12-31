"""
Builds the lamps with their insides, with Blender. Covers are cut from the body's own skin (assemblies/body/shape.py), and what's
behind them was placed by the press photos' fitted cameras. How deep things sit is by eye. Run by blender/make.sh.

Places are [left, up, front] in mm from the ground midway between the axles. The left side is drawn; the right one is its mirror
picture below `lamps-right`, but for the two lowest tail lamp fields, which differ: fog lamp left, reversing lamp right. tail.py has the tail lamps, and headlamp.py the headlamps.
"""
import math
import os
import sys

import numpy as np

sys.dont_write_bytecode = True
FOLDER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(FOLDER, '../body'))
sys.path.insert(0, os.path.join(FOLDER, '../../blender'))
sys.path.insert(0, FOLDER)
from kit import *  # noqa: E402, F403
from shape import *  # noqa: E402, F403
from kit import frame as place_of  # noqa: E402
from skin import car, even, inside, moved, panel, rounded  # noqa: E402
import skin as sk  # noqa: E402
import details as D  # noqa: E402
import fog  # noqa: E402
import headlamp  # noqa: E402
import tail  # noqa: E402

# What's built into one lamp.
MEANT = [*tail.MEANT, *headlamp.MEANT, *fog.MEANT, ('high-stop-lamp', 'spoiler'), ('high-stop-lamp', 'high-stop-lamp'), ('license-plate-lamps', 'plate-lamp-'), ('license-plate-lamps', 'tailgate-garnish')]
BLACK, CHROME = 'plastic-black', 'chrome'
# Reflectors that aren't mirrors, and dark shiny fields.
SATIN, GLOSS = 'aluminum-machined', 'plastic-black-gloss'
FRONT = ((3350, 2150), 0.78947)
REAR = ((3650, 1950), 0.86842)


def pair(name, geo, at_, parent='lamps', both=True, **extras):
    mesh = mesh_of(name, geo, car(at_)) if geo else None
    for hand in ('left', 'right') if both else ('left',):
        above = parent if parent != 'lamps' else ('lamps' if hand == 'left' else 'lamps-right')
        node(f'{name}-{hand}', above if parent == 'lamps' else f'{parent}-{hand}', car(at_), mesh=mesh, **extras)


def seen_front(points, start=(620, 740, 2020)):
    return pixels('press-front', ring, points, ring.onto([start])[0], *FRONT)


def seen_rear(points, start=(760, 1000, -2000)):
    return pixels('press-r34', ring, points, ring.onto([start])[0], *REAR)


def seen_own(points, start=(700, 800, 1920)):
    """Off a photo of this very car: a cut-out of 1,000 pixels, drawn 900 wide."""
    return pixels('this-car-front', ring, points, ring.onto([start])[0], (1350, 1500), 1 / 0.9)


def cup(geo, mat, center, way, rings, n=32):
    """A bowl or a ring turned around `way`: (radius, how far out along it)."""
    way = np.asarray(way, float) / np.linalg.norm(way)
    a = np.cross([0, 1, 0], way)
    a /= np.linalg.norm(a)
    b = np.cross(way, a)
    rows = [[car(np.asarray(center) + way * h + a * r * math.cos(t) + b * r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)] for r, h in rings]
    return loft(geo, mat, rows, caps=(rings[0][0] < 3, rings[-1][0] < 3))


def along(line, lift, wide, high, geo, mat):
    """A bar that follows a line on the skin, `lift` from it."""
    p, n, a, b = ring(line)
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    side_ = np.cross(n, d)
    return loft(geo, mat, [[car(p[i] + side_[i] * wide / 2 * math.cos(t) + n[i] * (lift + high / 2 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 12, endpoint=False)] for i in range(len(p))])


# ---------------------------------------------------------------- Front

def low_lamps():
    fog.build(sys.modules[__name__])
    # Running light in the slot's lower end: a frosted block behind a clear strip.
    outline = RUNNING
    geo = Geo()
    panel(geo, ring, 'lamp-clear', outline, gap=5, edge=1.4, flange=20, lift=-3, grid=14, step=7, corner=8)
    pair('daytime-lamp-cover', geo, [835, 380, 1985])
    geo = Geo()
    # This car's is one frosted block, where dearer ones have four bright dots.
    panel(geo, ring, 'lamp-frosted', outline, gap=9, edge=2, flange=12, lift=-9, grid=12, step=7, corner=8)
    pair('daytime-lamp', geo, [830, 380, 1975])


# ---------------------------------------------------------------- Rear


def reflector():
    geo = Geo()
    a, b = on('reflector-outer')[0], on('reflector-outer')[-1]
    panel(geo, ring, 'lamp-red', np.array([a, b, b + [22, 0], a + [22, 0]]), gap=0, edge=1.5, flange=5, lift=-4, grid=12, step=8, corner=3)
    pair('rear-reflector', geo, [790, 543, -2190])


def rest(hinge):
    p = car(hinge['tailgate'])
    node('lamps-on-tailgate', 'lamps', p)
    geo = Geo()
    # Under the spoiler's lip, 285 wide at its top and leaning in: clear, with a row of lights behind, as in this car's photos.
    y, z = 1451, -2086
    row = lambda half, h, d: [car([x, y + h, z + d + 7 * (x / 143) ** 2]) for x in np.linspace(-half, half, 24)]
    face = [row(143, 9.5, -12.5), row(137, -9, 5)]
    back = [row(143, 9.5, 2), row(137, -9, 14)]
    loft(geo, 'lamp-clear', [[face[0][i], face[1][i], back[1][i], back[0][i]] for i in range(24)])
    node('high-stop-lamp', 'lamps-on-tailgate', car([0, y, z]), geo)
    # The trough behind it with its LEDs, an ear at each end, and the lead to the tailgate's harness.
    geo = Geo()
    line = lambda x, h, d: car([x, y + h, z + d + 7 * (x / 143) ** 2])
    trough = [(-10.5, 15), (10.5, 3), (12.5, 3), (12.5, 22), (-11.5, 26), (-11.5, 15)]
    loft(geo, BLACK, [[line(x, h, d) for h, d in trough] for x in np.linspace(-146, 146, 24)])
    for x in np.linspace(-126, 126, 13):
        c = line(x, 0.5, 8.6)
        box(geo, 'plastic-white', c.x - 1, c.x + 1.4, c.y - 2.6, c.y + 2.6, c.z - 2, c.z + 2, 0.4)
        slab(geo, 'lamp-red', rect(-1.7, 1.7, -1.3, 1.3, 0.4, 2), 0.4, place_of(c + car((0, 0, -1.6)), car((-1, 0, 0)), car((0, 1, 0))), bevel=0)
    for s in (-1, 1):
        slab(geo, BLACK, [Vector(p) for p in ((-9, -8), (7, -8), (7, 8), (-9, 8))], 3, place_of(line(s * 153, -10, 16), car((1, 0, 0)), car((0, 0, 1))), [circle(0, 0, 2.4, 14)], 0.4)
    D.taped(geo, [line(-60, 4, 25), line(-60, 6, 36), line(-74, 8, 48), line(-92, 8, 58)], 5, n=8)
    D.plug(geo, line(-104, 8, 62), car((1, 0, -0.3)), car((0, 1, 0)), 14, 11, 14, 'plastic-white', ways=0)
    node('high-stop-lamp-housing', 'lamps-on-tailgate', car([0, y, z + 14]), D.has(geo, 'molding', 'wires', 'plug'))
    for k, s in enumerate((1, -1), 1):
        at_ = line(s * 153, -11.4, 16)
        node(f'high-stop-lamp-screw-{k}', 'lamps-on-tailgate', at_, D.hexhead(Geo(), D.facing(at_, car((0, -1, 0))), 7, 3, 9, '4T'), out=[0, -0.05, 0])
    # A wedge of clear plastic below the garnish's edge, and its small black housing above that, with the bulb lying in it: there are only 15 mm before the painted skin.
    geo = Geo()
    for x in (-162, 162):
        wide = lambda w, p: [car([x + w, *q]) for q in p]
        wedge = [(937, -2201), (937, -2184.5), (928, -2186), (924.5, -2195), (930, -2201)]
        slim = [(937, -2199), (937, -2186), (930, -2187), (927.5, -2194), (931, -2199)]
        loft(geo, 'lamp-clear', [wide(-27, slim), wide(-24, wedge), wide(24, wedge), wide(27, slim)])
        shell = [(937, -2201), (950, -2198.5), (950, -2185.5), (937, -2184)]
        inner = [(937, -2199.5), (948.6, -2197), (948.6, -2187), (937, -2185.5)]
        loft(geo, BLACK, [wide(w, [*shell, *inner[::-1]]) for w in (-25, 25)])
        for w in (-25, 24):
            loft(geo, BLACK, [wide(w, shell), wide(w + 1.2, shell)])
    node('license-plate-lamps', 'lamps-on-tailgate', car([0, 936, -2193]), D.has(geo, 'molding', 'glass'))


def build():
    begin((0, 0, 0))
    from importlib import util

    spec = util.spec_from_file_location('body_build', os.path.join(FOLDER, '../body/build.py'))
    body = util.module_from_spec(spec)
    spec.loader.exec_module(body)
    node('lamps', **FROM)
    node('lamps-right').scale = (-1, 1, 1)
    headlamp.build(sys.modules[__name__])
    low_lamps()
    tail.build(sys.modules[__name__])
    reflector()
    rest(body.HINGE)


if __name__ == '__main__':
    build()
    finish(os.path.join(FOLDER, 'lamps.glb'))
