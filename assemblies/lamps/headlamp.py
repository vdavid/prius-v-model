"""
The headlamps, from the inside out: a deep black housing with its openings, a carrier in it that hangs on two pivots and that the leveling motor tilts, the lens with its
LED unit on that carrier, turn signal with its bulb in a socket, the dark frame, chrome sweeps, the light guide, and the clear cover.

Which pieces there are is the catalog's drawing 817181D, whose sketch from behind also has the openings and the places of the five legs. What a back like that looks like
is in photos of used ones from before the facelift (81185-47610, 81145-47610). The fields in front are off David's photo of this very car. How deep it all is: by what
stands behind it, such as the fuse box and the radiator's support.
"""
import math

import numpy as np

import details as D
import electrics as E
import skin as sk
from bay import toward
from kit import Geo, Matrix, Vector, box, carve, circle, fillet, frame, lathe, loft, node, rect, revolve, size, slab
from shape import on, pixels, ring
from skin import car, even, inside, moved, panel, rounded
from tail import SOCKET, W21W, wider

V = Vector
BLACK, GRAY, WHITE, CHROME, SATIN, GLOSS = 'plastic-black', 'plastic-gray', 'plastic-white', 'chrome', 'aluminum-machined', 'plastic-black-gloss'
WALL = size(2.5, 'guessed', 'walls of the housing')
POD = size(1762, 'guessed', 'how far in front the flat back behind the lens is: 75 mm before the fuse box')
CAP = size([709, 778, 36], 'measured', "the opening behind the lens: left, up, radius. Off the catalog's sketch of the lamp from behind, scaled by the cover's width, +- 25")
MOTOR = size([617, 703, 1838], 'measured', 'where the leveling motor sits on the housing: the same sketch, and photos of used ones. Its depth is by eye')
SOCKET_AT = size([572, 733, 1958], 'measured', "the turn signal's hole: the same sketch, and its field")
PIVOTS = size([(672, 1794), (722, 1788), 812], 'guessed', 'the two joints that the carrier hangs on: left and front of each, and their height')
BALL = size([617, 703, 1918], 'guessed', "the motor's ball, in the carrier's lower arm")
OUTLINE = sk.join(on('lamp-upper'), on('lamp-lower'), on('lamp-back'))

MEANT = [('headlamp-housing', 'headlamp-'), ('headlamp-housing', 'front-turn-signal'), ('headlamp-housing', 'turn-signal-bulb'), ('headlamp-frame', 'headlamp-'), ('headlamp-frame', 'front-turn-signal'), ('headlamp-reflector', 'headlamp-'),
         ('front-turn-signal', 'turn-signal-bulb'), ('front-turn-signal', 'headlamp-cord'), ('headlamp-cord', 'turn-signal-bulb'), ('headlamp-carrier', 'headlamp-'), ('headlamp-level-', 'headlamp-level-'),
         ('headlamp-mount-', 'headlamp-bolt'), ('headlamp-reflector', 'front-turn-signal')]


def across(y):
    """The cover's two ends at a height: (u, place, normal) of the inner and the outer one."""
    a, b = OUTLINE, np.roll(OUTLINE, -1, 0)
    c = (a[:, 1] > y) != (b[:, 1] > y)
    t = (y - a[c, 1]) / (b[c, 1] - a[c, 1])
    u = a[c, 0] + (b[c, 0] - a[c, 0]) * t
    out = [(v, *(q[0] for q in ring([[v, y]])[:2])) for v in (u.min(), u.max())]
    return sorted(out, key=lambda e: e[1][0])


def back(x, y, front):
    """How far in front the housing's back is, with the cover at `front` before it."""
    pod = float(np.interp(y, [712, 742], [1808, POD]))
    slope = float(np.interp(x, [430, 470, 520, 560, 600, 640, 668], [2070, 2048, 2002, 1968, 1908, 1830, pod]))
    deep = float(np.interp(y, [700, 730, 840, 880], [52, 75, 75, 46]))
    return max(min(slope, front - deep), 1612)


def line_at(y):
    """The back at a height, from the inner end around to the outer one, as (left, front)."""
    (u0, p, n), (u1, q, m) = across(max(y, 712))
    us = np.linspace(u0, u1, 60)
    s = ring(np.stack([us, np.full(60, max(y, 712))], 1))[0]
    s = s[np.argsort(s[:, 0])]
    low = 712 - y
    if low > 0:
        # Below the cover it's a tray, behind the bumper's edge.
        x0, x1 = p[0] + 34, q[0] - 30
        cover = lambda x: float(np.interp(x, s[:, 0], s[:, 2])) - 34
    else:
        x0, x1 = p[0], q[0]
        cover = lambda x: float(np.interp(x, s[:, 0], s[:, 2]))
    first = (p - n * 4 + (2, 0, -1))[[0, 2]] if low <= 0 else np.array([x0, cover(x0)])
    last = (q - m * 4 + (-1, 0, -2))[[0, 2]] if low <= 0 else np.array([x1, cover(x1)])
    xs = np.linspace(x0 + 7, x1 - 8, 22)
    line = [first, *((x, min(back(x, y, cover(x)), cover(x) - 12)) for x in xs), last]
    return np.array(line)


def seat(x, y):
    """The back wall's outside."""
    return float(np.interp(x, *line_at(y).T))


def post(x, y, z0, z1, r, n=28):
    return slab(Geo(), BLACK, circle(0, 0, r, n), z1 - z0, frame(car((x, y, z0)), car((1, 0, 0)), car((0, 1, 0))), bevel=0)


def housing():
    rows = []
    for y in (676, 690, 706, 712.5, 722, 732, 744, 758, 772, 786, 800, 814, 828, 842, 856, 870, 884, 898):
        line = line_at(y)
        t = np.gradient(line, axis=0)
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        # The back's far side is to the front.
        n = np.stack([-t[:, 1], t[:, 0]], 1)
        inner = line + n * WALL
        rows.append([car((x, y, z)) for x, z in [*line, *inner[::-1]]])
    shell = loft(Geo(), BLACK, rows)
    x, y, r = CAP
    mx, my, mz = MOTOR
    sx, sy, sz = SOCKET_AT
    solids = [shell, post(x, y, POD - 7, POD + 1, r + 3.5, 40), post(mx, my, mz, max(seat(mx, my), seat(mx, my - 14), seat(mx + 14, my), seat(mx - 14, my)) + 2, 19), post(sx, sy, sz - 10, sz + 3, SOCKET + 4)]
    cuts = [post(x, y, POD - 40, POD + 30, r, 40), post(mx, my, mz - 20, mz + 100, 14.6), post(sx, sy, sz - 60, sz + 20, SOCKET)]
    geo = carve(Geo(), BLACK, solids, cuts, sharp=30)
    # Floor and roof, from the back to just behind the cover, or below that to the tray's front edge.
    for y, up in ((676, 1), (898, -1)):
        line = line_at(y)[1:-1]
        u = np.linspace(across(max(y, 712))[0][0], across(max(y, 712))[1][0], 60)
        s = ring(np.stack([u, np.full(60, max(y, 712))], 1))[0]
        s = s[np.argsort(s[:, 0])]
        front = lambda x: float(np.interp(x, s[:, 0], s[:, 2])) - (38 if y < 712 else 8)
        loft(geo, BLACK, [[car((x, y, z)), car((x, y, max(front(x), z + 1))), car((x, y + up * WALL, max(front(x), z + 1))), car((x, y + up * WALL, z))] for x, z in line])
    # A closed round field, ribs, small towers, and the frames of the maker's marks, as on the used ones.
    lathe(geo, BLACK, [(25, -6), (25, 1.6), (22, 1.6), (21, 0.4), (0.05, 0.4)], frame(car((636, 772, seat(636, 772) - 2)), car((-1, 0, 0.9)), car((0, 1, 0))), 32)
    flat = frame(car((0, 0, POD)), car((-1, 0, 0)), car((0, 1, 0)))
    for x in (667, 751):
        D.rib(geo, BLACK, flat, (-x, 742), (-x, 798), 5, 2, z=-0.8)
    D.rib(geo, BLACK, flat, (-751, 742), (-667, 742), 5, 2, z=-0.8)
    for x, y in ((655, 862), (545, 742), (560, 742)):
        z = seat(x, y)
        lathe(geo, BLACK, [(5, 3), (4.4, -14), (1.7, -14), (1.7, -4), (0.05, -4)], frame(car((x, y, z - 2)), car((1, 0, 0)), car((0, 1, 0))), 16)
    # Feet for the carrier's two joints.
    (a, za), (b, zb), y = PIVOTS
    for x, z in ((a, za), (b, zb)):
        lathe(geo, BLACK, [(6, -34), (5, -7), (0.05, -7)], frame(car((x, y, z)), car((1, 0, 0)), car((0, 1, 0))), 16)
    return D.has(geo, 'molding', 'ribs', 'bosses')


def carrier(lens, way):
    """What holds the lens and tilts: a frame around the LED unit, two joints on top, and a ball socket at its lower end."""
    geo = Geo()
    here = toward(car(lens - way * 58), car(way))
    revolve(geo, BLACK, [(39, 0), (52, 0), (52, 5), (39, 5)], here, 36)
    (a, za), (b, zb), y = PIVOTS
    c = np.array(lens) - np.array(way) * 58
    for x, z in ((a, za), (b, zb)):
        top = np.array([x, y, z])
        side = np.array([math.copysign(26, x - c[0]), 42, 0.0])
        D.skin(geo, BLACK, D.along([car(c + side), car((c + side) * 0.4 + (top - (0, 4, 0)) * 0.6), car(top)], 8), 5, 8)
        lathe(geo, BLACK, [(0.05, -7), (4, -6), (6.6, -1), (6.6, 3), (4, 7), (0.05, 8)], frame(car(top), car((1, 0, 0)), car((0, 1, 0))), 20)
    ball = np.array(BALL)
    D.skin(geo, BLACK, D.along([car(c + (-30, -36, 0)), car((c + (-30, -36, 0)) * 0.5 + (ball + (0, 6, 8)) * 0.5), car(ball + (0, 3, 9))], 8), 5.5, 8)
    lathe(geo, BLACK, [(0.05, 8), (7, 7), (7.6, 0), (6.4, -4), (4.6, -4), (5.2, 0), (4, 3.6), (0.05, 4.6)], frame(car(ball), car((1, 0, 0)), car((0, 1, 0))), 20)
    return D.has(geo, 'molding', 'ribs')


def light_unit(b, lens, way):
    """The lens in its rings, and behind it the LED on its cooler, with a fan-shaped shield that makes high beam."""
    geo = Geo()
    # A clear thing behind a clear cover isn't drawn (see materials/CLAUDE.md), so the lens is shiny black, as it looks when it's off.
    b.cup(geo, GLOSS, lens, way, [(30.5, -10), (30, -4), (27, 3), (20.5, 9), (11, 13), (1, 14.4)])
    b.cup(geo, BLACK, lens, way, [(1, -52), (24, -50), (33, -30), (33, -12), (30.5, -10)])
    b.cup(geo, BLACK, lens, way, [(31, -14), (32.4, 4), (34, 6), (35, 6)])
    b.cup(geo, CHROME, lens, way, [(35, 6), (37, 9), (41, 10), (44.5, 7), (46, 1), (47, -26)])
    # The LED's plate and its cooler: fins that stand upright, since warm air rises.
    here = toward(car(lens - way * 52), car(-way), car((1, 0, 0)))
    slab(geo, 'aluminum-machined', rect(-31, 31, -31, 31, 5, 3), 4, here, bevel=0.5)
    for k in range(9):
        box(fin := Geo(), 'aluminum-cast', -30 + 7.5 * k - 0.9, -30 + 7.5 * k + 0.9, -29, 29, 3.5, 36, 0.4)
        geo.put(fin, here)
    return D.has(geo, 'fins')


def cap():
    """81112B: the lid on the opening behind the lens, a quarter turn to open."""
    x, y, r = CAP
    geo = Geo()
    here = frame(car((x, y, POD - 7)), car((-1, 0, 0)), car((0, 1, 0)))
    lathe(geo, 'rubber', [(r - 1.6, -1), (r + 3, -1), (r + 3, 1), (r - 1.6, 1)], here, 40)
    lathe(geo, BLACK, [(r - 1.4, -9), (r - 1.4, 1), (r + 5, 1), (r + 5, 9), (r + 3, 11), (r - 9, 11.6), (r - 11, 9), (0.05, 9)], here, 40)
    for a in range(16):
        D.rib(geo, BLACK, here @ Matrix.Rotation(math.radians(22.5 * a), 4, 'Z'), (r + 4, 0), (r + 6.4, 0), 8, 2.4, 1)
    D.rib(geo, BLACK, here, (-r + 12, 0), (r - 12, 0), 8, 5, 8.6)
    return D.has(geo, 'molding', 'clips', 'ribs')


def motor():
    """85661: the motor that tilts the light, by its photo on used lamps: a black can that locks into the housing, with a white gear case and a round knob behind."""
    x, y, z = MOTOR
    geo = Geo()
    here = frame(car((x, y, z)), car((1, 0, 0)), car((0, 1, 0)))
    lathe(geo, BLACK, [(0.05, 7), (13.4, 7), (14, 5), (14, 0), (21, 0), (21, -3), (18, -4), (18, -16), (0.05, -16)], here, 32)
    for a in range(3):
        box(ear := Geo(), BLACK, 12.6, 17.6, -4, 4, 1.4, 3.6, 0.5)
        geo.put(ear, here @ Matrix.Rotation(2 * math.pi * a / 3 + 0.4, 4, 'Z'))
    D.body(geo, WHITE, here @ Matrix.Translation((0, -4, -16)) @ Matrix.Rotation(math.pi, 4, 'Y'), fillet([(-22, -22), (18, -26), (23, -6), (17, 24), (-12, 25), (-23, 8)], 6, 4), 0, 22, 2, 1, 2)
    lathe(geo, WHITE, [(9, 0), (9, 5), (7, 6), (0.05, 6)], here @ Matrix.Translation((0, 0, -38)) @ Matrix.Rotation(math.pi, 4, 'Y'), 24)
    lathe(geo, 'steel-zinc-plated', [(4, 0), (4, 2), (0.05, 2)], here @ Matrix.Translation((0, 0, -44)) @ Matrix.Rotation(math.pi, 4, 'Y'), 16)
    for a in range(6):
        D.rib(geo, WHITE, here @ Matrix.Translation((0, 0, -38)) @ Matrix.Rotation(math.pi, 4, 'Y') @ Matrix.Rotation(math.pi / 3 * a, 4, 'Z'), (8, 0), (17, 0), 4, 2, -0.4)
    D.plug(geo, here @ V((14, -26, -27)), (here.to_3x3() @ V((0, -1, 0))), here.to_3x3() @ V((0, 0, -1)), 18, 13, 16, GRAY, ways=3, tail=12, mate=3)
    return D.has(geo, 'molding', 'plug', 'ribs', 'bosses')


def motor_rod():
    """The threaded rod with its ball: it doesn't turn, and only moves in and out."""
    x, y, z = MOTOR
    geo = Geo()
    here = frame(car((x, y, z)), car((1, 0, 0)), car((0, 1, 0)))
    end = BALL[2] - z
    lathe(geo, 'steel-zinc-plated', [(0.05, 4), (3, 4), (3, end - 8), (2, end - 6), (2, end - 3.6), (3.4, end - 2.4), (4.2, end), (3.4, end + 2.6), (0.05, end + 4)], here, 18)
    for k in range(8):
        lathe(geo, 'steel-zinc-plated', [(3, 9 + 2 * k), (3.5, 10 + 2 * k), (3, 11 + 2 * k)], here, 14)
    return D.has(geo, 'machined')


def motor_seal():
    x, y, z = MOTOR
    geo = Geo()
    here = frame(car((x, y, z - 0.8)), car((1, 0, 0)), car((0, 1, 0)))
    D.skin(geo, 'rubber', D.along([here @ V((16.4 * math.cos(t), 16.4 * math.sin(t), 0)) for t in (math.radians(10 * k) for k in range(37))], 3), 1.3, 8)
    return geo


def turn_bowl(field):
    """The turn signal's mirror: from its field down to the bulb's hole, in small facets."""
    rim = even(rounded(field, 6), 4, True)
    top = ring(rim, -20)[0]
    x, y, z = SOCKET_AT
    turn = np.arctan2(top[:, 1] - y, top[:, 0] - x)
    foot = np.stack([x + 12 * np.cos(turn), y + 12 * np.sin(turn), np.full(len(rim), z + 9.0)], 1)
    rows = []
    for t in np.linspace(0, 1, 13):
        p = foot + (top - foot) * (t ** 0.8)
        if 0 < t < 1:
            p = p + np.array([0, 0, 1.0]) * (1.6 * np.sign(np.sin(p[:, 0] * 2 * math.pi / 13)) * np.sign(np.sin(p[:, 1] * 2 * math.pi / 11)))[:, None]
        rows.append(p)
    geo, n = Geo(), len(rim)
    for mat, d, flip in ((CHROME, 0, 1), (GRAY, -1.4, -1)):
        geo.add([car(q + (0, 0, d)) for p in rows for q in p], [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i)[::flip] for k in range(12) for i in range(n)], mat, sharp=8)
    return geo


def bulb():
    x, y, z = SOCKET_AT
    return E.bulb(Geo(), frame(car((x, y, z + 4)), car((1, 0, 0)), car((0, 1, 0))), *W21W, 14, 'plastic-orange')


def cord():
    """81125: the turn signal's socket on its lead, with the plug for the car's harness."""
    x, y, z = SOCKET_AT
    geo = Geo()
    here = frame(car((x, y, z - 10)), car((-1, 0, 0)), car((0, 1, 0)))
    r = SOCKET
    lathe(geo, GRAY, [(9, -20), (r - 1.5, -20), (r - 0.6, -18), (r - 0.6, -0.4), (r + 4, 0), (r + 4, 3), (r + 1, 4), (r - 2, 10), (r - 3, 11), (0.05, 11)], here, 32)
    lathe(geo, GRAY, [(9, -20), (9, -16), (0.05, -16)], here, 24)
    for s in (-1, 1):
        box(grip := Geo(), GRAY, -11, 11, s * 7 - 1.5, s * 7 + 1.5, 10, 18, 0.8)
        geo.put(grip, here)
    a = here @ V((0, 0, 12))
    points = [a, a + car((-4, -14, -10)), car((556, 698, 1922)), car((540, 688, 1930)), car((526, 686, 1938))]
    D.taped(geo, points, 5.6, n=8)
    D.plug(geo, points[-1] + car((-22, 0, 6)), car((1, 0, -0.25)), car((0, 1, 0)), 18, 13, 22, BLACK, ways=0, mate=3)
    return D.has(geo, 'plug', 'wires', 'molding')


# ---------------------------------------------------------------- The five legs


def screws(geo, spots, way):
    for p in spots:
        D.hexhead(geo, toward(car(p), car(way)), 5.5, 2.6, 9, '4T')


REAR_LEG = (724, 862)


def rear_place():
    """The wall leans there, so this leg does, too: z looks out of it."""
    x, y = REAR_LEG
    lean = (seat(x, y + 16) - seat(x, y - 16)) / 32
    return frame(car((x, y, seat(x, y) - 6)), car((-1, 0, 0)), car((0, 1, lean)))


def legs():
    """81193 to 81196: legs that one screws on when the housing's own ones broke. Each has its shape in the drawing. Name, middle, way out, and shape."""
    out = {}
    # A tall block with a window in it, and an ear on top, at the upper outer corner.
    geo = Geo()
    here = rear_place()
    x, y, z = REAR_LEG[0], REAR_LEG[1], seat(*REAR_LEG)
    slab(geo, BLACK, fillet([(-15, -20), (15, -20), (15, 14), (9, 24), (-9, 24), (-15, 14)], 3, 3), 3, here, [[V(p) for p in rect(-8, 8, -4, 9, 2, 3)], [V(p) for p in circle(0, 19, 2.8, 14)]], 0.4)
    for s in (-1, 1):
        D.rib(geo, BLACK, here, (s * 13.4, -19), (s * 13.4, 12), 12, 2.2, 2)
        D.rib(geo, BLACK, here, (s * 4, -19), (s * 4, -6), 9, 1.8, 2)
    for s in (-1, 1):
        D.hexhead(geo, here @ Matrix.Translation((s * 8.6, -13, 3)), 5.5, 2.6, 9, '4T')
    out['rear'] = geo, (x, y, z), (0, 0.03, -0.06)
    # A slim bent arm with an eye at each end.
    geo = Geo()
    on_wall = lambda x, y, by: (x, y, seat(x, y) - by)
    a, b, c, d = on_wall(664, 846, 3), on_wall(652, 848, 12), on_wall(640, 822, 12), on_wall(630, 806, 3)
    D.skin(geo, BLACK, D.along([car(q) for q in (a, b, c, d)], 5), 3.4, 8)
    for q in (a, d):
        revolve(geo, BLACK, [(2.6, -3), (7, -3), (7, 3), (2.6, 3)], frame(car(q), car((1, 0, 0)), car((0, 1, 0))), 20)
    screws(geo, ((a[0], a[1], a[2] - 3), (d[0], d[1], d[2] - 3)), (0, 0, -1))
    out['middle'] = geo, b, (-0.03, 0.03, -0.06)
    # A tongue that hooks under the radiator's support: two screws from above.
    geo = Geo()
    x, y, z = 552, 784, 1995
    here = frame(car((x, y, z)), car((1, 0, 0)), car((0, 0, 1)))
    slab(geo, BLACK, fillet([(-16, -14), (10, -14), (14, 0), (10, 13), (-10, 13), (-16, 4)], 4, 3), 2.8, here, (), 0.4)
    box(tongue := Geo(), BLACK, -14, 6, -34, -12, -2.6, -0.2, 0.8)
    geo.put(tongue, here)
    D.rib(geo, BLACK, here @ Matrix.Rotation(math.pi, 4, 'X'), (-14, 12), (8, 12), 7, 2, -2.8)
    screws(geo, ((x - 9, y, z), (x + 3, y, z)), (0, 1, 0))
    out['inner'] = geo, (x, y, z), (0, 0.05, 0)
    # A comb of small boxes at the lower outer end.
    geo = Geo()
    x, y, z = 726, 708.5, 1850
    here = frame(car((x, y, z)), car((1, 0, 0)), car((0, 0, 1)))
    slab(geo, BLACK, fillet([(-26, -9), (24, -9), (28, 0), (24, 9), (-26, 9)], 3, 3), 2.6, here, [circle(23, 0, 2.6, 14)], 0.4)
    for k in range(5):
        D.rib(geo, BLACK, here @ Matrix.Rotation(math.pi, 4, 'X'), (-22 + 9 * k, -8), (-22 + 9 * k, 8), 9, 2, 0)
    D.rib(geo, BLACK, here @ Matrix.Rotation(math.pi, 4, 'X'), (-25, 0), (18, 0), 7, 2, 0)
    screws(geo, ((x - 20, y + 2.4, z + 4), (x + 12, y + 2.4, z - 4)), (0, 1, 0))
    out['outer'] = geo, (x, y, z), (0.02, -0.06, 0)
    # Two boxes and a flag at the lower inner end, with three screws.
    geo = Geo()
    x, y = 520, 704
    z = min(seat(x - 20, y), seat(x + 20, y)) - 0.5
    here = frame(car((x, y, z)), car((-1, 0, 0)), car((0, 1, 0)))
    slab(geo, BLACK, rect(-22, 20, -12, 12, 3, 3), 2.6, here, (), 0.4)
    D.body(geo, BLACK, here, rect(-20, -3, -3, 11, 2, 3), 2, 13, 1.2, wall=1.6)
    D.body(geo, BLACK, here, rect(1, 18, -10, 3, 2, 3), 2, 10, 1.2, wall=1.6)
    D.rib(geo, BLACK, here, (-1, -12), (-1, 12), 15, 2, 2)
    screws(geo, ((x + 15, y - 8, z - 2.6), (x - 14, y + 8, z - 2.6), (x + 2, y - 8, z - 2.6)), (0, 0, -1))
    out['lower'] = geo, (x, y, z), (0, -0.03, -0.06)
    return out


# ---------------------------------------------------------------- All of it


def build(b):
    geo = Geo()
    panel(geo, ring, 'lamp-clear', OUTLINE, gap=5, edge=1.4, flange=10, grid=14, corner=2)
    b.pair('headlamp-cover', geo, [700, 800, 1900])
    # All in front is off David's photo from the front, in the pixels of a cut-out from (1350, 1340).
    mine = lambda points: pixels('this-car-front', ring, points, ring.onto([[700, 800, 1920]])[0], (1350, 1340), 1.0)
    spot = mine([(474, 446)])
    lens = ring(spot, -25)[0][0]
    way = np.array([0.10, 0.0, 1.0]) / math.hypot(0.10, 1)
    turn = mine([(168, 490), (225, 481), (282, 473), (308, 496), (345, 522), (365, 534), (262, 532), (208, 520), (178, 503)])

    b.pair('headlamp-housing', housing(), [700, 790, 1800])
    b.pair('headlamp-cap', cap(), [CAP[0], CAP[1], POD - 8], out=[0, 0, -0.1])
    b.pair('headlamp-level-motor', motor(), MOTOR, out=[0, -0.03, -0.12])
    b.pair('headlamp-level-seal', motor_seal(), [MOTOR[0], MOTOR[1], MOTOR[2] - 1], out=[0, -0.015, -0.06])
    # The carrier turns around the line through its two joints, and the rod pushes it.
    y = PIVOTS[2]
    turnpoint = [(PIVOTS[0][0] + PIVOTS[1][0]) / 2, y, PIVOTS[0][1]]
    b.pair('headlamp-tilt', None, turnpoint)
    b.pair('headlamp-carrier', carrier(lens, way), lens - way * 58, 'headlamp-tilt', out=[0, 0, 0.1])
    b.pair('headlamp-projector', light_unit(b, lens, way), lens, 'headlamp-tilt', out=[0, 0, 0.16])
    b.pair('headlamp-level-rod', None, [MOTOR[0], MOTOR[1], MOTOR[2]])
    b.pair('look-headlamp-level-rod', motor_rod(), [MOTOR[0], MOTOR[1], MOTOR[2] + 30], 'headlamp-level-rod', out=[0, -0.03, -0.09])
    b.pair('front-turn-signal', turn_bowl(turn), [590, 735, 2010])
    b.pair('turn-signal-bulb', bulb(), SOCKET_AT, out=[0, 0, -0.07])
    b.pair('headlamp-cord', cord(), [SOCKET_AT[0], SOCKET_AT[1], SOCKET_AT[2] - 14], out=[0, 0, -0.12])
    for name, (geo, at, out) in legs().items():
        b.pair(f'headlamp-mount-{name}', geo, at, out=list(out))

    here = rear_place()
    b.pair('headlamp-bolt-1', D.hexhead(Geo(), here @ Matrix.Translation((0, 19, 3)), 8, 4, 12), [REAR_LEG[0], REAR_LEG[1] + 16, seat(*REAR_LEG) - 14], out=[0, 0, -0.06])
    for k, (at, out) in enumerate((((548, 784, 1969), (0, 1, 0)), ((749, 706, 1850), (0, -1, 0))), 2):
        b.pair(f'headlamp-bolt-{k}', D.bolt(Geo(), car(at), car(out), 5 if k < 3 else 6), at, out=[0.06 * v for v in out])

    # The dark frame, 45 mm behind the cover, with openings for lens and turn signal, and its rim.
    geo = Geo()
    hole = mine([(486 + 64 * math.cos(t), 444 + 70 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 36, endpoint=False)])
    panel(geo, ring, GLOSS, OUTLINE, holes=wider([hole, turn], 4.5), gap=9, edge=1, flange=3, lift=-45, grid=22, corner=2)
    rim = even(OUTLINE, 9, True)
    loops = [moved(ring, rim, by) for by in (4.6, 9, 9.6)]
    p = [ring(l, h)[0] for l, h in zip(loops, (-5, -8, -45))]
    n = len(rim)
    geo.add([car(q) for one in p for q in one], [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(2) for i in range(n)], BLACK)
    b.pair('headlamp-frame', geo, [690, 800, 1900])

    # The light guide along the upper edge, and around the inner corner: the daytime running light. Off, it's gray.
    geo = Geo()
    b.along(even(mine([(97, 476), (150, 474), (205, 466), (250, 451), (300, 426), (360, 394), (430, 357), (500, 322), (580, 283), (664, 249)]), 8), -17, 9, 7, geo, 'lamp-frosted')
    b.along(even(mine([(95, 479), (113, 502), (138, 524), (168, 537)]), 8), -17, 8, 7, geo, 'lamp-frosted')
    b.pair('headlamp-light-guide', geo, [600, 790, 2000])

    geo = Geo()
    bowl = [(292, 468), (340, 456), (428, 438), (434, 470), (452, 497), (480, 507), (440, 522), (385, 526), (342, 512), (312, 490)]
    dots_ = [(598, 510), (640, 455), (664, 402), (700, 381), (738, 366), (716, 420), (692, 482), (645, 500)]
    for mat, lift, points in (
        # The bright band above the lens, the chrome sweep beside it, and the rim below the grooved bowl.
        (CHROME, -30, [(418, 389), (470, 366), (530, 340), (600, 301), (682, 264), (742, 262), (806, 252), (800, 270), (756, 290), (690, 311), (620, 337), (560, 361), (482, 381)]),
        (CHROME, -24, [(546, 502), (576, 472), (594, 428), (604, 386), (630, 360), (700, 330), (784, 291), (774, 316), (742, 350), (694, 371), (662, 390), (640, 430), (612, 478), (590, 508), (556, 514)]),
        ('aluminum-cast', -38, bowl),
        (CHROME, -20, [(284, 469), (296, 470), (314, 488), (346, 511), (388, 526), (446, 524), (500, 514), (536, 499), (545, 506), (512, 523), (450, 534), (386, 535), (340, 520), (304, 494)]),
        # The dotted field in the outer corner.
        ('wheel-gray', -36, dots_),
    ):
        panel(geo, ring, mat, mine(points), gap=0, edge=1, flange=8, lift=lift, grid=12, step=6, corner=3)
    # Its dots, and the grooves.
    dots = mine(dots_)
    low, high = dots.min(0), dots.max(0)
    for u in np.arange(low[0], high[0], 4.2):
        for k, v in enumerate(np.arange(low[1], high[1], 4.2)):
            q = np.array([[u + (k % 2) * 2.1, v]])
            if inside(dots, q)[0]:
                c = ring(q, -35.4)[0][0]
                sphere = [[car(c + ring(q)[1][0] * h + np.array([0, math.sin(a), -math.cos(a)]) * r) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)] for r, h in ((1.7, 0), (1.1, 0.9))]
                loft(geo, 'aluminum-cast', sphere)
    bowl = mine(bowl)
    low, high = bowl.min(0), bowl.max(0)
    for u in np.arange(low[0] + 2, high[0], 4.5):
        run = np.array([[u, v] for v in np.linspace(low[1], high[1], 30)])
        run = run[inside(bowl, run)]
        if len(run) > 3:
            b.along(run, -37.6, 2.6, 2.2, geo, 'aluminum-cast')
    b.pair('headlamp-reflector', geo, [740, 790, 1900])
    print('lens at', np.round(lens), 'cap', CAP)
