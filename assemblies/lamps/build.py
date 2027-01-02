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
import body_spoiler as SP  # noqa: E402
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


def high_stop():
    """
    The stop lamp in the spoiler's lower panel (assemblies/body/body_spoiler.py says where): a clear cover that lies flush with the panel, two smooth ends with a screw
    in each, and between them ribs in front of eight LEDs. Places and count are off this car's photos of 2025, what's behind the cover is by eye.
    """
    shape = SP.Shape()
    wide, up, low = SP.LAMP
    end = SP.station(shape, wide)
    places = lambda x, s: shape.below(np.array([SP.station(shape, abs(x), s=s)]), np.array([s]))[0] * [math.copysign(1, x), 1, 1]
    # The panel's own axes at a place: down along it, and in.
    def at_(x, s, deep=0.0, table={}):
        key = (round(x, 2), round(s, 4))
        if key not in table:
            p = places(x, s)
            down = places(x, s + 0.01) - places(x, s - 0.01)
            n = np.cross(down, [1, 0, 0])
            table[key] = p, n / np.linalg.norm(n) * (1 if n[1] > 0 else -1)
        p, n = table[key]
        return car(p + n * deep)

    long_ = float(np.linalg.norm(places(0, low) - places(0, up)))
    half = wide - 1.2
    r = 9.0
    # Its corners are round: a column near an end is shorter.
    def span(x):
        q = max(0.0, abs(x) - (half - r))
        cut = (r - math.sqrt(max(0.0, r * r - q * q))) / long_ * (low - up)
        return up + 0.008 + cut, low - 0.008 - cut

    xs = [*np.linspace(-half, -half + r, 8)[:-1], *np.linspace(-half + r, half - r, 30), *np.linspace(half - r, half, 8)[1:]]
    geo, back = Geo(), Geo()
    k = np.linspace(0, 1, 9)
    out = lambda x, d, grow=0.0: [at_(x, a + (b - a) * q, d) for a, b in [span(x)] for q in k]
    loft(geo, 'lamp-clear', [[*out(x, -0.7), *out(x, 1.5)[::-1]] for x in xs])
    c = at_(0, (up + low) / 2)
    node('high-stop-lamp', 'lamps-on-tailgate', c, geo)
    # The box behind it: black, with a gray floor where the cover has no ribs.
    loft(back, BLACK, [[*out(x, 2.2), *out(x, 15 if abs(x) < 104 else 6)[::-1]] for x in xs])
    split = 0.52
    band_ = lambda x, a, b, d: [at_(x, up + (low - up) * q, d) for q in (a, b)]
    field = lambda mat, x0, x1, a, b, d, n=2, thick=0.35: loft(back, mat, [[*band_(x, a, b, d), *band_(x, a, b, d + thick)[::-1]] for x in np.linspace(x0, x1, n)])
    field('plastic-gray', -half + 6, half - 6, split + 0.04, 0.95, 1.75, 24)
    for s in (-1, 1):
        x0, x1 = sorted((s * 93, s * (half - 5)))
        field('plastic-gray', x0, x1, 0.12, split, 1.75, 4)
        field(BLACK, s * 91.6 - 0.6, s * 91.6 + 0.6, 0.05, split + 0.02, 1.6)
    for x in (-81, -53, -38, -9, 7, 35, 50, 79):
        field('lamp-frosted', x - 11, x + 11, 0.10, split - 0.03, 1.8, 3)
        for q in (0.17, 0.26, 0.35):
            field('chrome', x - 5, x + 5, q, q + 0.05, 1.5)
        field('lamp-red', x - 1.6, x + 1.6, 0.255, 0.31, 1.35)
    for s in (-1, 1):
        lathe(back, BLACK, [(5.2, 0), (5.2, 4), (6.6, 4), (6.6, 0), (5.2, 0)], D.facing(at_(s * 108, up + (low - up) * 0.72, 1.62), at_(s * 108, up + (low - up) * 0.72, 5) - at_(s * 108, up + (low - up) * 0.72, 1)), 24)
        lathe(back, BLACK, [(5.2, 0.05), (0, 0.05)], D.facing(at_(s * 108, up + (low - up) * 0.72, 1.62), at_(s * 108, up + (low - up) * 0.72, -5) - at_(s * 108, up + (low - up) * 0.72, 1)), 24)
    a, b = at_(-60, 0.2, 15), at_(-74, 0.24, 22)
    D.taped(back, [a, b, b + car((-16, -5, 12)), b + car((-36, -9, 26))], 5, n=8)
    D.plug(back, b + car((-48, -10, 34)), car((1, 0, -0.3)), car((0, 1, 0)), 14, 11, 14, 'plastic-white', ways=0)
    node('high-stop-lamp-housing', 'lamps-on-tailgate', at_(0, (up + low) / 2, 8), D.has(back, 'molding', 'wires', 'plug'))
    for k_, s in enumerate((1, -1), 1):
        p = at_(s * 108, up + (low - up) * 0.72, 5.5)
        way = (at_(s * 108, up + (low - up) * 0.72, -5) - p).normalized()
        # The screws sit in wells behind the cover.
        node(f'high-stop-lamp-screw-{k_}', 'lamps-on-tailgate', p, D.hexhead(Geo(), D.facing(p, way), 7, 2.2, 9, '4T'), out=[0, -0.05, 0])


def rest(hinge):
    p = car(hinge['tailgate'])
    node('lamps-on-tailgate', 'lamps', p)
    geo = Geo()
    high_stop()
    # A wedge of clear plastic below the garnish's edge, and its small black housing above that, with the bulb lying in it: there are only 15 mm before the painted skin.
    geo = Geo()
    back = behind(145, 939, -2190.6)
    for x in (-162, 162):
        wide = lambda w, p: [car([x + w, q[0], q[1] + back]) for q in p]
        wedge = [(937, -2201), (937, -2184.5), (930, -2186), (927, -2195), (931, -2201)]
        slim = [(937, -2199), (937, -2186), (931.5, -2187), (929, -2194), (932, -2199)]
        loft(geo, 'lamp-clear', [wide(-27, slim), wide(-24, wedge), wide(24, wedge), wide(27, slim)])
        shell = [(937, -2201), (950, -2198.5), (950, -2185.5), (937, -2184)]
        inner = [(937, -2199.5), (948.6, -2197), (948.6, -2187), (937, -2185.5)]
        loft(geo, BLACK, [wide(w, [*shell, *inner[::-1]]) for w in (-25, 25)])
        for w in (-25, 24):
            loft(geo, BLACK, [wide(w, shell), wide(w + 1.2, shell)])
    node('license-plate-lamps', 'lamps-on-tailgate', car([0, 936, -2193 + back]), D.has(geo, 'molding', 'glass'))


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
