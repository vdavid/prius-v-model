"""
The tail lamps, from the inside out: a gray housing whose flat back lies on the body with a foam seal, two sockets with their bulbs in it, a chrome bowl in front of
each bulb, the red light bars with their LEDs, and the cover in its fields.

Which pieces there are is the catalog's drawing 817211B. The back is as in photos of a used one from before the facelift (81551-47200), whose holes in the body are the
same ones. The fields are off the photos of this very car. Places: tail_shape.py. build.py passes itself along for `pair` and `along`.
"""
import math

import numpy as np

import details as D
import electrics as E
import skin as sk
import tail_shape as T
from bay import toward
from kit import Geo, Matrix, Vector, box, carve, circle, frame, lathe, loft, node, rect, size, slab
from shape import L, on, pixels, ring
from skin import car, even, inside, moved, panel, rounded

V = Vector
BLACK, GRAY, WHITE, CHROME, SATIN, HOUSING = 'plastic-black', 'plastic-gray', 'plastic-white', 'chrome', 'aluminum-machined', 'plastic-gray'
WALL = size(2.4, 'guessed', 'walls of the housing')
W21W = size((19, 30, 15), 'guessed', 'glass, length, and foot of a 21 W wedge bulb, as they usually are')
SOCKET = size(16.5, 'guessed', 'radius of a socket where it goes through the housing')

MEANT = [('tail-lamp-housing', 'tail-'), ('tail-lamp-inside', 'tail-lamp-'), ('tail-lamp-leds', 'tail-lamp-'), ('tail-lamp-bowl', 'tail-lamp-'), ('tail-lamp-bowl', 'rear-fog-lamp'), ('tail-lamp-bowl', 'reversing-lamp'),
         ('tail-lamp-bowl', 'tail-bulb-'), ('tail-bulb-board', 'tail-bulb-'), ('tail-lamp-inside', 'rear-fog-lamp'), ('tail-lamp-inside', 'reversing-lamp'), ('tail-lamp-nut', 'tail-lamp-'), ('tail-lamp-nut', 'tail-bulb-seal'),
         ('tail-lamp-corner-cover', 'tail-lamp-'), ('tail-lamp-corner-cover', 'rear-fog-lamp'), ('tail-lamp-corner-cover', 'reversing-lamp')]


def flat_place(x, y, by=0.0, front=True):
    """On the housing's flat back: z to the car's front, or into the lamp."""
    p, n = T.on_flat(x, y, by)
    up = np.array([0, 1, T.SLOPE])
    return frame(car(p), car((1, 0, 0)), car(up)) if front else frame(car(p), car((-1, 0, 0)), car(up))


def back_line(y):
    """The housing's outside at a height, from the lamp's front edge around to its inner edge, as (left, front), and the skin's middle behind it."""
    u0, u1 = T.reach(y)
    (p, q), (n, m) = (a[:, [0, 2]] for a in ring(np.array([[u0, y], [u1, y]]))[:2])
    a, b = T.field(y)
    z = float(T.flat(y))
    # At both edges the housing's wall starts in the cover's rim.
    first, last = p - n * 2.5 + (0, -3.5), q - m * 5 + (4 + 6 * (y > 1100), 2 + 4 * (y > 1100))
    out = np.array([first[0] - 20, first[1] - 5])
    if out[1] < z + 4:
        out = np.array([(first[0] + b) / 2, (first[1] + z) / 2])
    foot = np.array([a - 1, min(z - 6, max(last[1] + 16, z - 46))])
    line = [first, out, (b, z), ((a + b) / 2, z), (a, z), foot, last]
    return np.array([(max(x, last[0]), w) for x, w in line])


def housing(both):
    """The gray tray. `both` are the holes for the sockets. Studs, pins' towers, ribs, and the black strip beside the tailgate are part of it."""
    rows, ys = [], [T.LOW + 2.5, 850, 862, 880, 905, 930, 960, 985, 1010, 1035, 1060, 1085, 1110, 1130, 1150, 1170, 1190, 1206]
    for y in ys:
        line = back_line(y)
        middle = np.array([line[:, 0].mean() + 14, line[:, 1].mean() - 22])
        t = np.gradient(line, axis=0)
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        n = np.stack([-t[:, 1], t[:, 0]], 1)
        n *= np.sign(((middle - line) * n).sum(1, keepdims=True))
        inner = line + n * WALL
        rows.append([car((x, y, z)) for x, z in [*line, *inner[::-1]]])
    # Its floor and its roof are the first and the last row, closed by plates.
    shell = loft(Geo(), HOUSING, rows)
    lids = []
    for y in (ys[0] + 1, ys[-1] - 1):
        line = back_line(y)
        u0, u1 = T.reach(y)
        arc = np.array([ring([[u, y]], -4.5)[0][0][[0, 2]] for u in np.linspace(u1, u0, 11)])[2:-2]
        ring_ = [V((x, z)) for x, z in [*line, *arc]]
        lids.append(slab(Geo(), HOUSING, ring_, WALL, frame(car((0, y, 0)), car((1, 0, 0)), car((0, 0, 1))), bevel=0))
    cuts = [slab(Geo(), HOUSING, circle(0, 0, r, 32), 30, flat_place(x, y, -15), bevel=0) for (x, y), r in both]
    geo = carve(Geo(), HOUSING, [shell], cuts, sharp=32)
    for lid in lids:
        geo.put(lid, Matrix.Identity(4))
    # A collar around each hole, which the socket's ears lock behind.
    for (x, y), r in both:
        lathe(geo, HOUSING, [(r + 0.1, -2), (r + 0.1, 3), (r + 2.4, 3), (r + 2.4, -2), (r + 0.1, -2)], flat_place(x, y), 32)
    # The black strip that closes the gap to the tailgate, and the ribs along the lower edge.
    for y in np.arange(1040, 1190, 22.0):
        a, b = T.field(y)
        D.rib(geo, HOUSING, frame(car((0, y, float(T.flat(y)))), car((1, 0, 0)), car((0, 1, 0))), (a + 6, 0), (b - 4, 0), 3.2, 1.6, z=-0.6)
    for x in np.arange(706, 744, 9.0):
        D.rib(geo, HOUSING, flat_place(x, 868), (0, -8), (0, 8), 3, 1.6, z=-0.6)
    # Studs, pressed into towers.
    for k, (x, y) in enumerate(T.STUDS):
        here = flat_place(x, y) if y < 1060 else frame(car((x, y, float(T.flat(y)))), car((1, 0, 0)), car((0, 1, 0)))
        lathe(geo, HOUSING, [(7, -1), (6.6, 2.4), (0.05, 2.4)], here, 20)
        lathe(geo, 'steel-zinc-plated', [(2.4, 2), (2.4, 23), (1.8, 25), (0.05, 25)], here, 14)
    D.raised(geo, HOUSING, flat_place(698, 1030, 0.1), '>ABS<', 5, 0.4)
    return D.has(geo, 'molding', 'ribs', 'bosses')


def strip():
    """The black trim along the lamp's inner edge: it closes the gap to the tailgate, and rain runs down in front of it."""
    rows = []
    for y in np.linspace(872, 1206, 15):
        u = T.reach(y)[1]
        p, n = (a[0] for a in ring([[u, y]])[:2])
        a, b = p + (0.6, 0, 7), p + (1.0, 0, 24)
        rows.append([car(a), car(a + (1.6, 0, 0)), car(b + (1.6, 0, 0)), car(b)])
    return D.has(loft(Geo(), BLACK, rows), 'molding')


def bowl(geo, outline, spot, r, mat=CHROME, waves=0):
    """A mirror from a field's edge down to the hole for its bulb. `waves`: how many fine steps throw the light sideways."""
    rim = even(rounded(outline, 7), 4, True)
    top = ring(rim, -7)[0]
    x, y = spot
    low, way = T.on_flat(x, y, -17)
    mid = top.mean(0) - low
    turn = np.arctan2(*(top - low - way * ((top - low) @ way)[:, None])[:, [1, 0]].T)
    up = np.array([0, 1, T.SLOPE]) / math.hypot(1, T.SLOPE)
    foot = low + np.cos(turn)[:, None] * np.array([1.0, 0, 0]) * r + np.sin(turn)[:, None] * up * r
    rows = []
    for t in np.linspace(0, 1, 15):
        # Flat around the bulb, and steep at the rim.
        wide = 1 - (1 - t) ** 0.5 if t < 1 else 1
        p = foot + (top - foot) * np.array([t ** 0.55 if t else 0])
        p = p + way * ((1 - t) * t * -10)
        if waves and 0 < t < 1:
            p = p + (mid / np.linalg.norm(mid)) * (1.3 * np.sign(np.sin(p[:, 1] * 2 * math.pi / waves)))[:, None]
        rows.append([car(q) for q in p])
    # A second face behind it, since one sees its back with the housing off.
    inner = [[q - car(way) * -1.2 for q in row] for row in rows]
    n = len(rim)
    for one, flip in ((rows, 1), (inner, -1)):
        geo.add([q for row in one for q in row], [((k * n + i), (k * n + (i + 1) % n), ((k + 1) * n + (i + 1) % n), ((k + 1) * n + i))[::flip] for k in range(14) for i in range(n)], mat if flip > 0 else HOUSING, sharp=9)
    return geo


def bulb(spot, mat):
    """A wedge bulb in its socket's mouth: it looks to the rear, into its bowl."""
    return E.bulb(Geo(), flat_place(*spot, by=-10, front=False), *W21W, 14, mat)


def socket(geo, spot, turn):
    """A round socket: ears that lock by a quarter turn, a rubber ring, a grip, and wires."""
    here = flat_place(*spot) @ Matrix.Rotation(turn, 4, 'Z')
    r = SOCKET
    lathe(geo, GRAY, [(9, -13), (r - 1.5, -13), (r - 0.6, -11), (r - 0.6, 3), (r + 4, 3.2), (r + 4, 6), (r + 1, 7), (r - 2, 13), (r - 3, 14), (0.05, 14)], here, 32)
    lathe(geo, GRAY, [(9, -13), (9, -9.5), (0.05, -9.5)], here, 24)
    lathe(geo, 'rubber', [(r - 0.6, 2), (r + 2.6, 2), (r + 2.6, 3.4), (r - 0.6, 3.4)], here, 28)
    for a in range(3):
        box(ear := Geo(), GRAY, r - 2, r + 2.4, -4, 4, -4.4, -2.4, 0.5)
        geo.put(ear, here @ Matrix.Rotation(2 * math.pi * a / 3, 4, 'Z'))
    for s in (-1, 1):
        box(grip := Geo(), GRAY, -11, 11, s * 7 - 1.5, s * 7 + 1.5, 13, 21, 0.8)
        geo.put(grip, here)
    return here @ V((0, 0, 16))


def cord(last):
    """81555: two sockets on one lead, whose plug meets the car's harness in front of the panel, and the short lead to the LEDs."""
    geo = Geo()
    a, b = socket(geo, T.TURN, 0.6), socket(geo, T.LAST, -0.3)
    mid = car((650, 946, -2013))
    D.taped(geo, [a, a + car((-14, -8, 9)), mid + car((-2, 16, 4)), mid], 5.4, n=8)
    D.taped(geo, [b, b + car((-16, 10, 8)), mid + car((-2, -12, 3)), mid], 5.4, n=8)
    end = car((728, 906, -2001))
    D.taped(geo, [mid, mid + car((14, -4, 12)), end + car((-24, 6, -9)), end + car((-3, 0, -3)), end], 6.4, n=8)
    D.plug(geo, car((734, 905, -1975)), car((-0.2, 0, -1)), car((0, 1, 0)), 22, 13, 24, WHITE, ways=0)
    return D.has(geo, 'molding', 'plug', 'wires', 'clips')


def seal():
    """81552: foam around the opening, glued to the housing's back. A stud goes through its corner."""
    tall = math.hypot(1, T.SLOPE)
    outer = [(637, 1040), (690, 1040), (712, 1000), (732, 930), (734, 880), (716, 860), (676, 860), (657, 880), (646, 904), (636, 930), (634, 966), (632, 1010)]
    hole = [V((x, y * tall)) for x, y in T.opening(0)]
    x, y = T.STUDS[0]
    return slab(Geo(), 'foam', [V((x_, y_ * tall)) for x_, y_ in D_round(outer)], T.FOAM, frame(car(T.on_flat(0, 0)[0]), car((1, 0, 0)), car((0, 1, T.SLOPE))), [hole, circle(x, y * tall, 3.4, 14)], 0.5)


def D_round(points):
    from kit import fillet
    return [tuple(p) for p in fillet(points, 9, 4)]


def on_stud(k, by):
    x, y = T.STUDS[k]
    return flat_place(x, y, by) if y < 1060 else frame(car((x, y, float(T.flat(y)) + by)), car((1, 0, 0)), car((0, 1, 0)))


def stud_seals():
    geo = Geo()
    for k in (1, 2):
        slab(geo, 'foam', circle(0, 0, 8.5, 24), T.FOAM - 2.4, on_stud(k, 2.4), [circle(0, 0, 2.7, 14)], 0.5)
    return geo


def nut(k):
    """90179-05011: M5 with a wide washer, from inside the boot."""
    geo = Geo()
    here = on_stud(k, T.FOAM + 0.9)
    lathe(geo, 'steel-zinc-plated', [(2.5, 0), (8, 0), (8, 1.2), (2.5, 1.2)], here, 24)
    D.hexhead(geo, here @ Matrix.Translation((0, 0, 1.2)), 8, 4.5)
    return geo


def wider(holes, by):
    """Holes for `panel`, which makes them smaller by half its gap: so much bigger, and a seam more."""
    return [moved(ring, even(rounded(h, 3), 5, True), -by - 0.6) for h in holes]


def guide(y, long):
    """A pin at the lamp's front edge that snaps into the body, so that the thin edge stays down where no nut can hold it."""
    u = T.reach(y)[0]
    p, n = (a[0] for a in ring([[u, y]])[:2])
    at = p - n * 16 + np.array([0, 0, -14])
    geo = Geo()
    here = toward(car(at), car((0, 0, 1)))
    lathe(geo, WHITE, [(0.05, -4), (6, -4), (6, -2), (3.6, -1.4), (3.6, 4), (5, 6), (3.4, long), (0.05, long + 1)], here, 18)
    for a in range(4):
        D.rib(geo, WHITE, here @ Matrix.Rotation(math.pi / 2 * a, 4, 'Z'), (3, 0), (4.8, 0), 6, 1.2, 5)
    return D.has(geo, 'clips'), at


def build(b):
    inner = ring.onto(L['taillamp-inner'])
    # Its lower corner is round, as in all photos: the points there were read off the tailgate's edge.
    inner = inner[~((inner[:, 1] > 850) & (inner[:, 1] < 892))]
    outline = sk.join(on('taillamp-front'), on('taillamp-bottom'), inner)
    # Beside the rear window the tailgate's skin and this one touch: the cover stays off it.
    near = np.min(((outline[:, None] - inner[None]) ** 2).sum(2), 1) < 4
    outline[near, 0] -= 7 * np.clip((outline[near, 1] - 1040) / 60, 0, 1)
    outline = rounded(outline, 6)
    # The black seal around it, in the gap to the paint.
    seal_geo = Geo()
    edge = even(outline, 9, True)
    loops = [ring(moved(ring, edge, by), h)[0] for by, h in ((-2.2, -7), (-2.0, -0.6), (2.6, -0.4), (3.0, -7))]
    n = len(edge)
    seal_geo.add([car(q) for one in loops for q in one], [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(3) for i in range(n)], 'rubber')
    # Every field ends where David's photo from the rear left shows its edge. Together they cover the lamp.
    mine = lambda points: pixels('this-car-rear', ring, points, ring.onto([[760, 1000, -2000]])[0], (2420, 1130), 1.472)
    split = mine([(50, 247), (180, 262), (290, 283), (376, 268)])
    line = np.poly1d(np.polyfit(split[:, 0], split[:, 1], 2))
    dense = even(moved(ring, outline, 9), 6, True)
    dense = dense[inside(moved(ring, even(outline, 6, True), 7), dense) & (dense[:, 1] < 1214)]
    keep = dense[:, 1] > line(dense[:, 0])
    first = next(i for i in range(len(dense)) if keep[i] and not keep[i - 1])
    run = [dense[(first + i) % len(dense)] for i in range(int(keep.sum()))]
    low_edge = np.linspace(run[-1][0], run[0][0], 14)[1:-1]
    red = np.array([*run, *np.stack([low_edge, line(low_edge)], 1)])
    patch = mine([(80, 288), (160, 285), (188, 300), (204, 330), (215, 394), (144, 377)])
    satin = mine([(146, 384), (216, 400), (232, 471), (173, 458)])
    turn = mine([(304, 292), (380, 287), (392, 384), (306, 393)])
    last = mine([(302, 402), (396, 392), (407, 480), (395, 500), (314, 510), (303, 497)])

    # ---- From the body outward
    geo = seal()
    b.pair('tail-bulb-seal', geo, [680, 950, -2030], out=[0, 0, 0.05])
    b.pair('tail-lamp-stud-seal', stud_seals(), [T.STUDS[1][0], T.STUDS[1][1], -2000], out=[0, 0, 0.05])
    for k in range(3):
        b.pair(f'tail-lamp-nut-{k + 1}', nut(k), [T.STUDS[k][0], T.STUDS[k][1], float(T.flat(T.STUDS[k][1])) + 8], out=[0, 0, 0.12])
    for name, y, long in (('upper', 1112, 15), ('lower', 985, 13)):
        geo, at = guide(y, long)
        b.pair(f'tail-lamp-guide-{name}', geo, at, out=[0, 0, 0.05])
    geo = housing([(T.TURN, SOCKET), (T.LAST, SOCKET)])
    b.pair('tail-lamp-housing', geo.put(strip(), Matrix.Identity(4)), [690, 1000, -2040])
    b.pair('tail-bulb-board', cord(last), [676, 946, -2012], out=[0, 0, 0.1])
    b.pair('tail-bulb-turn', bulb(T.TURN, 'plastic-orange'), [*T.TURN, -2040], out=[0, 0, 0.06])
    node('tail-bulb-fog', 'lamps', car([*T.LAST, -2065]), bulb(T.LAST, 'glass-clear'), out=[0, 0, 0.06])
    node('tail-bulb-reverse', 'lamps-right', car([*T.LAST, -2065]), bulb(T.LAST, 'glass-clear'), out=[0, 0, 0.06])

    # ---- The bowls, and the bright frame around all fields
    geo = bowl(Geo(), turn, T.TURN, 11.5, waves=6.5)
    bowl(geo, last, T.LAST, 11.5, waves=9)
    b.pair('tail-lamp-bowl', geo, [680, 945, -2090])
    geo = Geo()
    panel(geo, ring, CHROME, outline, holes=wider([red, patch, satin, turn, last], 3.5), gap=7, edge=1.5, flange=3, lift=-6, grid=13, step=7, corner=3)
    panel(geo, ring, SATIN, satin, gap=1, edge=1, flange=3, lift=-8, grid=9, step=6, corner=3)
    panel(geo, ring, BLACK, red, gap=8, edge=1, flange=2, lift=-20, grid=24, corner=2)
    geo.put(seal_geo, Matrix.Identity(4))
    # Three light bars: tail and stop light. Each has a row of LEDs right behind it.
    leds, ends = Geo(), []
    for h, points in ((17, [(222, 116), (280, 113), (328, 98)]), (20, [(132, 164), (280, 180), (354, 161)]), (22, [(66, 212), (190, 233), (290, 243), (364, 222)])):
        row = even(mine(points), 12)
        row = row[inside(moved(ring, red, 5), row)]
        b.along(row, -8, h, 6, geo, 'label-red')
        b.along(row, -18.6, 13, 1.4, leds, 'plastic-white')
        for q in even(row, 13)[1:-1]:
            p, m, *_ = ring(q[None], -15.6)
            here = toward(car(p[0]), car(m[0]))
            box(one := Geo(), 'plastic-white', -2.6, 2.6, -1.8, 1.8, -2.4, 0.6, 0.3)
            slab(one, 'lamp-red', rect(-1.7, 1.7, -1.1, 1.1, 0.4, 2), 0.3, Matrix.Translation((0, 0, 0.7)), bevel=0)
            leds.put(one, here)
        ends.append(row[len(row) // 2])
    b.pair('tail-lamp-inside', geo, [770, 1000, -2000])
    # One wire ties the three boards together and leads down to the lead with the plug.
    way = [car(ring(q[None], -19.6)[0][0]) for q in ends]
    D.skin(leds, 'rubber', D.along([*way, car((694, 1052, -2030))], 8), 1.5, 8)
    b.pair('tail-lamp-leds', D.has(leds, 'wires'), [740, 1110, -1980])

    # ---- The cover
    geo = Geo()
    panel(geo, ring, 'lamp-red', red, gap=1.6, edge=1, flange=6, grid=13, step=7, corner=2)
    b.pair('tail-lamp-red-cover', geo, [770, 1100, -1990])
    # The red fields are red themselves, and not red things behind a clear cover.
    geo = Geo()
    panel(geo, ring, 'lamp-clear', outline, holes=wider([red, patch, last, turn], 2.2), gap=4.4, edge=1.6, flange=6, grid=13, step=7, corner=2)
    panel(geo, ring, 'lamp-red', patch, gap=1.6, edge=1, flange=10, grid=12, step=6, corner=3)
    b.pair('tail-lamp-corner-cover', geo, [770, 900, -2030])
    # The window of the turn signal, which is all that the site and the drive light up for it.
    geo = Geo()
    panel(geo, ring, 'lamp-clear', turn, gap=1.6, edge=1, flange=6, grid=12, step=7, corner=6)
    b.pair('tail-lamp-clear-cover', geo, [680, 994, -2105])
    geo = Geo()
    panel(geo, ring, 'lamp-red', last, gap=1.6, edge=1, flange=2, grid=12, step=7, corner=6)
    node('rear-fog-lamp', 'lamps', car([730, 880, -2100]), geo)
    geo = Geo()
    panel(geo, ring, 'lamp-clear', last, gap=1.6, edge=1, flange=2, grid=12, step=7, corner=6)
    node('reversing-lamp', 'lamps-right', car([730, 880, -2100]), geo)
