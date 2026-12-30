"""
What one sees first with the hood open: the cover over the radiators with its two labels, the hood's rubber stops, and the mat under the hood.

All of it is read off three photos of this very car, whose cameras we know (blender/our-bay.mjs): places are good to 5 mm in the middle, and to about
12 at the cover's front edge and outer ends, where only one photo sees them. Heights are the cover's top. Called by build.py, which passes itself along.
"""
import math

import numpy as np

import details as D
import field
from kit import Geo, lathe, tube
from mathutils import Matrix, Vector as V

# The cover's edges from the middle outward, the same on both sides: (x, z). The front one ends at the rubber that the hood presses on.
FRONT = np.array([(0, 2108), (80, 2103), (160, 2092), (240, 2073), (300, 2057), (357, 2040), (450, 2005), (507, 1983), (556, 1960), (572, 1950)], float)
REAR = np.array([(572, 1930), (556, 1926), (500, 1932), (460, 1930), (424, 1927), (375, 1924), (300, 1925), (234, 1931), (164, 1943), (111, 1955)], float)
#: Three show in the photos; the outer two only as dim rings, and the last sits below the hand's gap, on the beam.
RIVETS = ((-112, 1970), (-370, 1971), (370, 1971), (-500, 1952), (500, 1952))
LOW_RIVET = (72, 784, 2052)
STOP = (252, 1965)
TOP, SEAT, POCKET, FOOT = 811.0, 801.0, 803.0, 800.0
WALL = 2.5
#: The lock's lever comes up in the first gap, and a hand finds the hood's catch through the second, which is open to the front.
LOCK = [(-14, 1984), (-2, 1990), (0, 2004), (6, 2011), (49, 2011), (55, 2004), (55, 1972), (62, 1962)]
HAND = [(6, 2036), (58, 2032), (76, 2046), (95, 2080), (96, 2102)]


def fore(x):
    return np.interp(np.abs(x), FRONT[:, 0], FRONT[:, 1])


def outline():
    m = np.array([-1, 1])
    line = np.vstack([REAR * m, [(-60, 1967)], LOCK, REAR[::-1], FRONT[::-1][:-2], [(96, fore(96))], np.array(HAND[::-1])[1:], [(6, fore(6))], FRONT[1:] * m])
    soft = []
    for a, b in zip(line, np.roll(line, -1, 0)):
        n = max(1, round(np.linalg.norm(b - a) / 9))
        soft += [a + (b - a) * k / n for k in range(n)]
    return np.array(soft)


def height():
    """The cover's lower face."""
    edge = np.vstack([REAR[:, :] * [-1, 1], [(-60, 1967)], LOCK, REAR[::-1]])

    def base(p):
        ahead = fore(p[:, 0]) - p[:, 1]
        y = FOOT + (TOP - FOOT) * field.ramp(ahead, 12, 40)
        return y - 7 * (1 - field.ramp(field.off(p, edge, False), 0.5, 9)) - WALL

    top = field.Relief(base)
    # The middle lies lower, around the lock.
    top.field([(-62, 1950), (52, 1950), (52, 2140), (-74, 2140)], POCKET - TOP, 13, 0)
    for x, z in RIVETS:
        top.cup(x, z, 11, SEAT - TOP if abs(x) < 450 else -3, 17 if abs(x) < 450 else 6)
    for s in (-1, 1):
        top.cup(s * STOP[0], STOP[1], 17, -6, 11)
    bends = top.lines
    # The step along the front needs points of its own, or it comes out ragged.
    row = np.linspace(-555, 555, 180)
    top.lines = lambda: bends() + [np.stack([row, fore(row) - d], 1) for d in (12, 19, 26, 33, 40)]
    return top


def cover(b):
    """`b`: build.py."""
    line, low = outline(), height()
    holes = [field.disc(s * STOP[0], STOP[1], 15.5, 28) for s in (-1, 1)]
    g = field.plate(Geo(), b.GRAIN, line, low, WALL, holes, 9, (2.0, 5.0))
    lay = lambda x, z: V((x, float(low(np.array([[x, z]], float))[0]) + WALL, z))

    def stick(name, x, z):
        here, a, c = lay(x, z), lay(x + 30, z) - lay(x - 30, z), lay(x, z - 16) - lay(x, z + 16)
        right, up = a.normalized(), c.normalized()
        out = right.cross(up)
        m = Matrix((right, up, out)).transposed().to_4x4()
        m.translation = here
        D.label(g, m, name, lift=0.35)

    stick('cooling-fan', -181, 1977)
    stick('ready-off', 111, 2000)
    # Ribs below hold it up between the rivets.
    for x in (-420, -310, -190, 190, 310, 420):
        z0, z1 = 1945 if abs(x) < 400 else 1938, fore(x) - 14
        for z in np.arange(z0, z1, 12):
            a, c = lay(x, z), lay(x, min(z + 12, z1))
            b.ribbon(b.GRAIN, [[(x - 1, p.y - 2.4, p.z), (x + 1, p.y - 2.4, p.z), (x + 0.8, p.y - 11, p.z), (x - 0.8, p.y - 11, p.z)] for p in (a, c)], g)
    b.put('front-top-cover', D.has(g, 'molding', 'ribs', 'clips'), (0, 806, 2010), out=(0, 0.2, 0.05))
    b.many('front-top-cover-rivet', rivet, [((x, lay(x, z).y + 0.2, z), (0, 1, 0)) for x, z in RIVETS] + [(LOW_RIVET, (0, 1, 0))])


def seal(b):
    """The rubber that the hood's front edge presses on: a hollow lip along the cover's front edge."""
    xs = np.linspace(-552, 552, 61)
    line = [V((x, FOOT + 1.2, fore(x) + 6)) for x in xs]
    g = tube(Geo(), b.RUBBER, line, 5.2, step=14, n=10)
    b.ribbon(b.RUBBER, [[p + V(d) for d in ((0, -4, -2), (0, -4, 3), (0, -9, 3), (0, -9, -2))] for p in line], g)
    b.put('hood-front-seal', D.has(g, 'lip'), (0, FOOT + 1.2, fore(0) + 6), out=(0, 0.1, 0))
    b.many('hood-front-seal-clip', b.snap, [((x, FOOT - 8.8, fore(x) + 6), (0, 1, 0)) for x in (-330, 0, 330)])


def rivet(at, way):
    """A push rivet with a wide head, a groove around its pin, and split legs."""
    import bay
    here = bay.toward(at, way)
    g = lathe(Geo(), 'plastic-black', [(10.5, 0), (10.5, 1.6), (9.6, 2.6), (6.4, 2.6), (6.2, 1.8), (5.8, 1.8), (5.6, 3.0), (4.8, 3.4), (0.05, 3.4)], here, 28)
    lathe(g, 'plastic-black', [(3.0, -15), (4.2, -11), (3.3, -3), (3.3, 0)], here, 12)
    return D.has(g, 'clips')


def stops(b):
    """A rubber screw: the hood lies on its head, and one turns it to set the gap. It stands on the lock's beam, and comes up through the cover."""
    x, z = STOP
    foot, high = 766.0, 829.0
    here = b.facing((x, foot, z), 'up')
    tall = high - foot
    prof = [(5, -8), (7, -6), (7, 0), (14, 0), (14, 4), (9.6, 6)]
    y = 26.0
    while y < tall - 14:
        prof += [(9.6, y), (11.6, y + 1.3), (11.6, y + 2.2), (9.6, y + 3.5)]
        y += 4.4
    prof += [(10.6, tall - 10), (12.6, tall - 9), (12.6, tall - 2.5), (11, tall), (5.4, tall), (5.2, tall - 4), (0.05, tall - 4)]
    g = lathe(Geo(), b.RUBBER, prof, here, 28)
    b.put('hood-stop', D.has(g, 'folds', 'holes'), (x, foot, z), out=(0, 0.06, 0))


# The mat's edge from the middle outward, (x, z): both halves of the photo, averaged.
MAT = np.array([(0, 1890), (75, 1889), (200, 1886), (290, 1885), (360, 1880), (437, 1858), (510, 1813), (556, 1768), (582, 1712), (589, 1655), (578, 1612), (546, 1580), (460, 1566), (370, 1583), (220, 1588), (118, 1592)], float)
MAT_CLIPS = ((-495, 1800), (495, 1800), (122, 1871), (-540, 1620), (540, 1620), (-230, 1602), (230, 1602))


def insulator(b, hood, lid):
    """
    A felt mat, thick within and pressed flat along its edge. The yellow line in front is its glass wool, where the black cloth ends. In the middle
    behind, it rises over the hood's hinge-side beam and has a slot.
    """
    m = np.array([-1, 1])
    line = field.smooth(np.vstack([MAT, MAT[::-1][:-1] * m]), 10)
    # The slot, cut in from behind: this car's left of the middle.
    slot = np.array([(48, 1606), (48, 1622), (106, 1622), (106, 1606)], float)

    def under(p):
        q, n, *_ = hood(np.abs(p) if p.ndim == 2 else p)
        return q[:, 1]

    def low(p):
        d = field.off(p, line)
        thick = 2.5 + 11 * field.ramp(d, 9, 34)
        # Two broad beams of the hood's frame press through, and the center lies deeper.
        thick += 3.0 * np.exp(-((p[:, 0] / 210) ** 2)) * field.ramp(d, 20, 60)
        thick += 5.0 * np.exp(-(((np.abs(p[:, 0]) - 395) / 60) ** 2) - ((p[:, 1] - 1600) / 24) ** 2)
        for x, z in MAT_CLIPS:
            thick -= 6 * (1 - field.ramp(np.hypot(p[:, 0] - x, p[:, 1] - z), 13, 34)) * field.ramp(d, 9, 34)
        return under(p) - 38 - thick

    g = field.shell(Geo(), 'carpet-black', line, low, lambda p: under(p) - 38, (slot,), 15, (3, 9, 16, 26, 36))
    front = [k for k in np.argsort(np.arctan2(line[:, 1] - 1600, line[:, 0])) if line[k, 1] > 1690]
    tube(g, 'plastic-yellow', [V((*(line[k][:1]), float(under(line[k : k + 1])[0]) - 39.6, line[k][1])) for k in front], 1.5, step=12, n=6)
    b.put('hood-insulator', D.has(g, 'grain', 'seams'), (0, 930, 1700), lid, out=(0, -0.2, 0))
    spot = lambda x, z: (V((x, float(low(np.array([[x, z]], float))[0]) - 0.1, z)), (0, -1, 0))
    b.many('hood-insulator-clip', lambda a, w: b.rivet(a, w, 14), [spot(x, z) for x, z in MAT_CLIPS], lid)


def lock(b):
    """
    The hood's lock, seen from above: a sheet that comes back from the beam, two rusty plates with the claw between them on its rear edge, a long
    spring across that pulls the claw open, and the fluted lever that comes up through the cover, for the hand that frees the second catch.
    """
    g = Geo()
    steel, rust = 'paint-black', 'iron-cast'
    # The sheet: from the beam's top up and back, with a slot that the hood's loop comes down through.
    here = Matrix(((1, 0, 0, 0), (0, 0, 1, 789), (0, 1, 0, 0), (0, 0, 0, 1)))
    slot = b.rect(10, 34, 1968, 1996, 5, 4)
    b.slab(g, steel, [V(p) for p in ((-66, 1948), (-48, 1944), (-30, 1950), (52, 1950), (56, 1962), (54, 2008), (6, 2012), (-8, 1996), (-40, 1978), (-66, 1966))], 2.2, here, [slot], 0.5)
    b.ribbon(steel, [[(x, 791, 2008), (x, 790, 2016), (x, 766, 2030), (x, 764, 2050), (x, 766.2, 2050), (x, 768.2, 2031), (x, 792, 2017.5), (x, 793, 2008)] for x in (8, 30, 52)], g)
    for x in (-58, 60):
        b.slab(g, steel, b.rect(-7, 7, -9, 9, 1.5, 2), 2, Matrix(((1, 0, 0, x), (0, 0, 1, 796), (0, 1, 0, 1955), (0, 0, 0, 1))), (), 0.4)
    # Two upright plates, the claw between, and their two pins.
    stand = lambda z: b.facing((0, 0, z), 'front')
    plate = [(-46, 762), (34, 762), (38, 778), (30, 797), (6, 803), (-6, 799), (-24, 800), (-40, 790)]
    for z in (1940, 1957):
        b.slab(g, rust, [V(p) for p in plate], 2.4, stand(z), (), 0.5)
    b.slab(g, rust, [V(p) for p in ((-22, 772), (4, 768), (26, 778), (22, 804), (12, 806), (12, 788), (2, 786), (-14, 800), (-24, 792))], 5, stand(1946), (), 0.8)
    for x, y in ((-30, 780), (24, 776)):
        lathe(g, rust, [(0.05, -5), (5.5, -5), (5.5, 22), (3.4, 24), (0.05, 24)], stand(1938) @ Matrix.Translation((x, y, 0)), 14)
    # The spring, 17 turns, on two hooks.
    turns, r = 17, 8.0
    coil = [V((-22 + 66 * t, 791 + r * math.cos(t * turns * 2 * math.pi), 1928 + r * math.sin(t * turns * 2 * math.pi))) for t in np.linspace(0, 1, turns * 14 + 1)]
    tube(g, 'steel-bare', coil, 0.9, step=2, n=6)
    tube(g, 'steel-bare', [V((-22, 799, 1928)), V((-27, 794, 1928)), V((-36, 791, 1930)), V((-41, 788, 1936))], 0.9, step=3, n=6)
    tube(g, 'steel-bare', [V((44, 799, 1928)), V((49, 794, 1928)), V((58, 791, 1930))], 0.9, step=3, n=6)
    b.slab(g, rust, [V(p) for p in ((50, 1922), (60, 1920), (72, 1934), (70, 1946), (50, 1948))], 2.2, Matrix(((1, 0, 0, 0), (0, 0, 1, 787), (0, 1, 0, 0), (0, 0, 0, 1))), (), 0.5)
    # The lever: two flutes along it, bent down at its end.
    way = [(800, 1958), (808, 1962), (811, 1972), (809, 1990), (804, 2006), (796, 2018), (780, 2026)]
    rows = []
    for x, up in ((15, 0), (17, 2), (23, 5), (30, 5), (33, 1.5), (36, 5), (43, 5), (49, 2), (51, 0)):
        rows.append((x, up))
    skin = [[(x, y + up, z) for x, up in rows] + [(x, y + up - 1.8, z) for x, up in rows[::-1]] for y, z in way]
    b.ribbon('paint-black', skin, g)
    D.body(g, 'plastic-white', b.facing((60, 797, 1953), 'up'), b.rect(-8, 8, -4, 4, 1.5, 2), 0, 5, 1)
    b.put('hood-lock', D.has(g, 'pressing', 'bolt', 'rivets', 'springs'), (0, 789, 1970), out=(0, 0.12, 0))
