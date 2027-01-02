"""
The air ducts of a Prius Plus (ZVW40, left-hand drive): from the heater box to the vents, the windshield, all feet, and the rear passengers'
registers under the front seats, with the sensors for the cabin's and the outside temperature.

    blender/make.sh climate-ducts

All in the car's millimeters: x to its left, y up, z to the front. DUCTS has every channel as cross sections: its middle, and half of its
width and height as arrows. The ends come from the heater box's plan (assemblies/climate-cabin/plan.py) and from the dashboard's vents.
"""
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../climate-cabin'))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
import bay  # noqa: E402
import details as D  # noqa: E402
from bay import part, toward, vessel  # noqa: E402
from kit import Geo, begin, box, fillet, finish, lathe, loft, node, rect, revolve, size, slab  # noqa: E402
from plan import DEFROST, FACE  # noqa: E402

V = Vector
BLACK, WHITE, FOAM = 'plastic-black', 'plastic-white', 'foam'
WALL = size(1.8, 'guessed', 'blown plastic')

# ---------------------------------------------------------------- Where they go. The dashboard's vents: photos with fitted cameras, ± 10 to 35.

VENTS = size({'left': (36, 1015, 738), 'right': (-111, 1015, 738), 'side': (650, 980, 744)}, 'measured', 'the dashboard\'s photo fit (assemblies/dashboard)')
_f = (FACE['z0'] + FACE['z1']) / 2
_d = (DEFROST['z0'] + DEFROST['z1']) / 2


def mirrored(rows):
    return [((-c[0], *c[1:]), (-u[0], *u[1:]), (-v[0], *v[1:])) for c, u, v in rows]


SIDE = [((250, 950, 1000), (4, 0, 22), (0, 24, 0)), ((345, 958, 1008), (0, 0, 23), (0, 24, 0)), ((455, 968, 992), (-6, 0, 23), (0, 24, 0)), ((555, 988, 938), (-14, 0, 20), (0, 23, 0)),
        ((618, 1010, 868), (-24, 0, 10), (0, 21, 0)), ((640, 1015, 806), (-30, 0, 0), (0, 20, 2)), ((645, 1003, 772), (-33, 0, 0), (0, 21, 5)), (VENTS['side'], (-38, 0, 0), (0, 33, 0))]
# On the right it goes around the passenger's airbag: farther to the front, and back only beside it.
SIDE_RIGHT = [((-250, 950, 1000), (4, 0, 22), (0, 24, 0)), ((-330, 954, 1014), (0, 0, 23), (0, 24, 0)), ((-450, 962, 1014), (-2, 0, 23), (0, 24, 0)), ((-545, 978, 1004), (6, 0, 22), (0, 24, 0)),
              ((-600, 996, 960), (18, 0, 14), (0, 23, 0)), ((-626, 1010, 880), (27, 0, 4), (0, 21, 0)), ((-638, 1015, 806), (28, 0, 0), (0, 20, 2)), ((-645, 1003, 772), (33, 0, 0), (0, 21, 5)), ((-650, 980, 744), (38, 0, 0), (0, 33, 0))]
DUCTS = {
    # name: channels, each a list of (middle, half its width, half its height)
    'left-arm': [((62, 935, 902), (0, 0, 22), (0, 23, 0)), ((110, 938, 916), (6, 0, 22), (0, 23, 0)), ((160, 943, 952), (13, 0, 18), (0, 23, 0)), ((205, 948, 985), (11, 0, 20), (0, 24, 0)), ((250, 950, 1000), (4, 0, 22), (0, 24, 0))],
    'right-arm': [((-186, 935, 902), (0, 0, 22), (0, 23, 0)), ((-203, 937, 912), (-14, 0, 17), (0, 23, 0)), ((-216, 941, 940), (-22, 0, 4), (0, 23, 0)), ((-222, 946, 975), (-20, 0, 9), (0, 24, 0)), ((-250, 950, 1000), (-4, 0, 22), (0, 24, 0))],
    'riser': [((0, 896, _d), (148, 0, 0), (0, 0, 33)), ((-52, 922, _d + 3), (128, 0, 0), (0, 0, 31)), ((-85, 950, _d + 8), (117, 0, 0), (0, -5, 29)), ((-85, 982, _d + 30), (117, 0, 0), (0, -13, 21)), ((-82, 1000, _d + 66), (119, 0, 0), (0, -14, 11))],
    'windshield': [((-82, 998, _d + 61), (121, 0, 0), (0, -15.6, 12.6)), ((-81, 1002, _d + 72), (124, 0, 0), (0, -15, 11.6)), ((-52, 1012, 1132), (230, 0, 0), (0, -10, 10)), ((-14, 1036, 1155), (400, 0, 0), (0, -5, 9)), ((0, 1062, 1172), (470, 0, 0), (0, -3, 8))],
    'register-left': [((21, 1026, 832), (57, 0, 0), (0, 14, 2)), ((27, 1025, 795), (62, 0, 0), (0, 14, 0)), ((33, 1020, 765), (66, 0, 0), (0, 13.5, 6)), (VENTS['left'], (68, 0, 0), (0, 11.5, 13.5))],
    'register-right': [((-99, 1026, 832), (57, 0, 0), (0, 14, 2)), ((-104, 1025, 795), (62, 0, 0), (0, 14, 0)), ((-110, 1020, 765), (66, 0, 0), (0, 13.5, 6)), (VENTS['right'], (62, 0, 0), (0, 11.5, 13.5))],
    'foot': [((157, 794, 853), (0, 20, 0), (0, 0, 11)), ((170, 787, 851.5), (11, 17, 0), (0, 0, 9.5)), ((178, 764, 850.5), (15, 4, 0), (0, 0, 9)), ((181, 720, 852), (17, 0, 0), (0, 0, 9.5)), ((184, 660, 854), (20, 0, 0), (0, 0, 11))],
    'rear-branch': [((31, 514, 852.5), (27, 0, 0), (0, 0, 11)), ((31, 505, 852.5), (27, 0, 0), (0, 0, 11)), ((44, 482, 854), (24, 16, 0), (0, 0, 11.5)), ((90, 462, 856), (4, 20, 0), (0, 0, 12)), ((160, 460, 858), (0, 20, 0), (0, 0, 12)), ((222, 452, 859), (12, 18, 0), (0, 0, 13)), ((258, 412, 858), (24, 8, 0), (0, 0, 14)), ((264, 376, 856), (27, 0, 0), (0, 0, 15))],
    'floor': [((264, 374, 856), (27, 0, 0), (0, 0, 15)), ((265, 334, 852), (30, 0, 0), (0, -4, 15)), ((268, 302, 826), (36, 0, 0), (0, -13, 9)), ((270, 291, 780), (42, 0, 0), (0, -15, 0)), ((268, 290, 560), (44, 0, 0), (0, -15, 0)), ((264, 290, 300), (44, 0, 0), (0, -15, 0)), ((262, 290, 76), (44, 0, 0), (0, -15, 0))],
}
FACE_DUCT = [((0, 896, _f), (148, 0, 0), (0, 0, 28)), ((-48, 914, _f), (112, 0, 0), (0, 0, 28)), ((-62, 930, _f), (96, 0, 0), (0, 0, 27)), ((-62, 968, _f), (96, 0, 0), (0, 0, 26)), ((-61, 1000, _f - 6), (96, 0, 0), (0, 7, 22)), ((-52, 1023, _f - 30), (104, 0, 0), (0, 14, 12)), ((-39, 1027, 846), (117, 0, 0), (0, 14, 2)), ((-39, 1026, 836), (117, 0, 0), (0, 14, 2))]


# ---------------------------------------------------------------- Shapes


def smooth(rows, steps=5):
    """More cross sections between the given ones, on a curve through all of them."""
    rows = [[V(p) for p in row] for row in rows]
    out = []
    for i in range(len(rows) - 1):
        a, b, c, d = rows[max(i - 1, 0)], rows[i], rows[i + 1], rows[min(i + 2, len(rows) - 1)]
        for k in range(steps):
            t = k / steps
            out.append([(q * 2 + (r - p) * t + (p * 2 - q * 5 + r * 4 - s) * t * t + (q * 3 - p - r * 3 + s) * t ** 3) / 2 for p, q, r, s in zip(a, b, c, d)])
    return [*out, rows[-1]]


def ring(row, grow=0.0):
    """A rounded cross section, `grow` mm bigger on each side."""
    c, u, v = row
    a, b = u.length + grow, v.length + grow
    r = min(a, b) - grow
    x, y = u.normalized(), v.normalized()
    return [c + x * p.x + y * p.y for p in rect(-a, a, -b, b, r * 0.45 + grow, 4)]


def turned_in(rings):
    """Whether a loft through these rings would show its faces to the inside."""
    a, b = rings[0], rings[1]
    middle = sum(a, V((0, 0, 0))) / len(a)
    k = max(range(len(a)), key=lambda i: (a[(i + 1) % len(a)] - a[i]).length)
    return (a[(k + 1) % len(a)] - a[k]).cross(b[k] - a[k]).dot(a[k] - middle) < 0


def shell(g, mat, inside, outside):
    if turned_in(outside):
        inside, outside = [r[::-1] for r in inside], [r[::-1] for r in outside]
    return loft(g, mat, [*outside, *reversed(inside), outside[0]], (False, False))


def duct(g, rows, mat=BLACK, steps=5):
    """A hollow channel, open at both ends, with a real wall and the line where the mold's halves met."""
    rows = smooth(rows, steps)
    shell(g, mat, [ring(r) for r in rows], [ring(r, WALL) for r in rows])
    for side in (1, -1):
        D.skin(g, mat, D.along([r[0] + r[1].normalized() * side * (r[1].length + WALL + 0.2) for r in rows], 14), 0.9, 6)
    return D.has(g, 'molding', 'parting-line')


def collar(g, row, mat=BLACK, deep=9, grow=3.4):
    """The wider rim at an end, that the next duct slips into."""
    c, u, v = (V(p) for p in row)
    way = u.cross(v).normalized()
    rows = [(c + way * s, u, v) for s in (-deep / 2, deep / 2)]
    return shell(g, mat, [ring(r, WALL + 0.1) for r in rows], [ring(r, grow) for r in rows])


def rim(g, mat, row, place, outline, thick=2.4, grow=0.2):
    """The flat rim with which a duct sits on one of the box's square openings: it covers the corners that the round duct leaves."""
    back = place.inverted()
    hole = [back @ p for p in ring([V(q) for q in row], grow)]
    return slab(g, mat, outline, thick, place, [[(p.x, p.y) for p in hole]], 0.2)


def plate(g, row, x, z0, z1, y, mat, grow=0.2):
    return rim(g, mat, row, toward((0, y, 0), (0, 1, 0), (1, 0, 0)), rect(-x, x, -z1, -z0, 2), grow=grow)


def ear(g, at, out, along, mat=BLACK, hole=4.6):
    """A flat ear with a screw."""
    bay.tab(g, mat, at, out, along, 16, 16, 3, hole)
    lathe(g, 'steel-zinc-plated', [(5.5, 0), (5.5, 1.4), (3.4, 3)], toward(at, out, along) @ Matrix.Translation((0, 0, 3)), 18)
    return D.has(g, 'bosses', 'holes', 'bolt')


def face_duct():
    """From the box to the center vents, with an opening on each side for the side vents' arms."""
    g = Geo()
    rows = smooth(FACE_DUCT)
    closed = lambda rs, grow: loft(Geo(), BLACK, [ring(r, grow) for r in rs])
    over = [[rows[0][0] - V((0, 4, 0)), *rows[0][1:]], *rows, [rows[-1][0] + V((0, 0, -4)), *rows[-1][1:]]]
    arms = {side: [(V((x, 935, 902)), V((0, 0, 22)), V((0, 23, 0))) for x in xs] for side, xs in ((1, (10, 56)), (-1, (-134, -180)))}
    longer = lambda rs, side: [rs[0], (rs[1][0] + V((side * 4, 0, 0)), *rs[1][1:])]
    vessel(g, WHITE, [closed(rows, WALL), *(closed(rs, WALL) for rs in arms.values())], [closed(over, 0), *(closed(longer(rs, side), 0) for side, rs in arms.items())])
    plate(g, FACE_DUCT[0], 154, FACE['z0'] - 0.3, FACE['z1'] + 5, 895.6, WHITE)
    for x in (-120, -4):
        D.rib(g, WHITE, toward((x, 945, 874.5), (0, 0, -1), (0, 1, 0)), (-14, 0), (24, 0), 3)
    for s, x in ((1, 52), (-1, -174)):
        ear(g, V((x, 966, 884)), (0, 0, -1), (-s, -0.4, 0), WHITE)
    return D.has(g, 'molding', 'ribs')


def register_duct():
    """The two mouths behind the center vents."""
    g = Geo()
    for name in ('register-left', 'register-right'):
        duct(g, DUCTS[name])
        c, u, v = DUCTS[name][-1]
        collar(g, (V(c) + V((0, 1.5, 2)), u, v), grow=2.8, deep=6)
    box(g, BLACK, -44, -34, 1012, 1040, 790, 800, 0.8)
    for x in (108, -186):
        ear(g, V((x, 1022, 824)), (0, 1, 0), (-1 if x > 0 else 1, 0, 0))
    D.raised(g, BLACK, toward((27, 1041, 806), (0, 1, 0), (-1, 0, 0)), '>PE-HD<', 6)
    return D.has(g, 'ribs')


def lower_nozzle():
    """One molding with three channels: air for the windshield in its middle, and an arm to each side vent."""
    g = Geo()
    for name in ('riser', 'left-arm', 'right-arm'):
        duct(g, DUCTS[name])
    plate(g, DUCTS['riser'][0], 154, DEFROST['z0'] - 6, DEFROST['z1'] + 6, 895.6, BLACK)
    box(g, BLACK, 24, 56, 945, 948, 928, _d - 20, 0.6)
    box(g, BLACK, -206, -196, 930, 933, 950, _d - 20, 0.6)
    collar(g, DUCTS['left-arm'][0])
    collar(g, DUCTS['right-arm'][0])
    for x in (-150, -20):
        D.rib(g, BLACK, toward((x, 940, _d - 26), (0, 0, -1), (0, 1, 0)), (-18, 0), (18, 0), 3)
    return D.has(g, 'ribs', 'clips')


def windshield_nozzle():
    """The wide slot below the windshield, with ribs that spread the air."""
    g = Geo()
    rows = DUCTS['windshield']
    duct(g, rows, steps=6)
    fine = smooth(rows, 6)
    a, b = fine[-9], fine[-1]
    for k in range(-8, 9):
        p, q = [r[0] + r[1] * (k / 8.6) for r in (a, b)]
        w, z = a[2], b[2]
        for face in ((0, 1, 2, 3), (3, 2, 1, 0)):
            g.add([p - w, p + w, q + z, q - z], [face], BLACK)
    end = V(rows[-1][0])
    for x in range(-440, 441, 110):
        box(g, BLACK, x - 7, x + 7, end.y - 4, end.y + 1, end.z + 9, end.z + 16, 0.6)
    return D.has(g, 'ribs', 'clips')


def side_duct(flip):
    """From the arm to a side vent, with a small second mouth for the side window."""
    g = Geo()
    rows = SIDE if flip > 0 else SIDE_RIGHT
    fine = smooth(rows)
    closed = lambda rs, grow: loft(Geo(), BLACK, [ring(r, grow) for r in rs])
    ahead = lambda a, b, by: a + (a - b).normalized() * by
    longer = [[ahead(fine[0][0], fine[1][0], 4), *fine[0][1:]], *fine, [ahead(fine[-1][0], fine[-2][0], 4), *fine[-1][1:]]]
    small = [[V((flip * x, y, z)), V((flip * -19, 0, 0)), V((0, h, 5))] for x, y, z, h in ((636, 1008, 800, 5), (636, 1020, 764, 5), (638, 1023, 738, 5))]
    more = [small[0], small[1], [small[2][0] + V((0, 0.4, -4)), *small[2][1:]]]
    vessel(g, BLACK, [closed(fine, WALL), closed(small, WALL)], [closed(longer, 0), closed(more, 0)])
    D.skin(g, BLACK, D.along([r[0] + V((0, r[2].length + WALL, 0)) for r in fine[:-12]], 14), 0.9, 6)
    collar(g, rows[0])
    for at, out, along in (((400, 992, 1006 if flip > 0 else 1015), (0, 0, 1), (0, -1, 0)), ((606, 978, 752), (0, 0, -1), (1, 0, 0)), ((650, 940, 752), (0, 0, -1), (0, 1, 0))):
        ear(g, V((flip * at[0], *at[1:])), out, (flip * along[0], *along[1:]))
    return D.has(g, 'molding', 'parting-line')


def foot_duct(flip):
    """Down beside the box, to the feet in front."""
    g = Geo()
    rows = DUCTS['foot'] if flip > 0 else mirrored(DUCTS['foot'])
    duct(g, rows)
    rim(g, BLACK, rows[0], toward((flip * 154.8, 0, 0), (flip, 0, 0), (0, 0, 1)), [(z, y * -flip) for z, y in ((836, 764), (867.5, 764), (867.5, 823), (836, 823))])
    # Foam between the rim and the open ends of the box's walls, or the air leaves all around: such ducts have a strip of it there.
    rim(g, FOAM, rows[0], toward((flip * 151.9, 0, 0), (flip, 0, 0), (0, 0, 1)), [(z, y * -flip) for z, y in ((836, 764), (864.9, 764), (864.9, 823), (836, 823))], thick=3)
    D.clip(g, BLACK, toward((flip * 166, 794, 840.6), (0, 0, -1), (1, 0, 0)), wide=8, long=12)
    c = V(rows[-1][0])
    for k in (-1, 0, 1):
        box(g, BLACK, c.x + 12 * k - 0.8, c.x + 12 * k + 0.8, c.y + 1, c.y + 14, c.z - 12, c.z + 12, 0.2)
    return D.has(g, 'ribs', 'clips')


def rear_fork():
    """Below the box: one channel becomes two."""
    g = Geo()
    for rows in (DUCTS['rear-branch'], mirrored(DUCTS['rear-branch'])):
        duct(g, rows)
        collar(g, rows[-1], deep=8)
    plate(g, ((0, 0, 852.5), (58, 0, 0), (0, 0, 11)), 67, 836.5, 868.5, 505.4, BLACK, WALL + 0.05)
    box(g, BLACK, -4, 4, 488, 514, 840, 865, 0.6)
    for z in (839.8, 861.2):
        box(g, BLACK, -9, 9, 505, 514, z, z + 4.6, 0.3)
    for x in (-36, 36):
        D.clip(g, BLACK, toward((x, 496, 839.5), (0, 0, -1), (1, 0, 0)), wide=9, long=12)
    return D.has(g, 'clips', 'ribs')


def floor_duct(flip):
    g = Geo()
    rows = DUCTS['floor'] if flip > 0 else mirrored(DUCTS['floor'])
    duct(g, rows, steps=6)
    # Beads across its flat top keep feet from pressing it in.
    for z in range(160, 740, 58):
        c = V((flip * (268 - max(0, 560 - z) * 0.0135), 306.6, z))
        D.skin(g, BLACK, D.along([c + V((s * 36, 0, 0)) for s in (-1, 0, 1)], 12), 1.8, 8)
    collar(g, rows[-1])
    return D.has(g, 'ribs', 'clips')


END = {'x': 262, 'z0': 84, 'z1': -62, 'low': 270.5, 'half': 62}
TOP = 334


def end_duct(flip):
    """The last piece, under the front seat: a flat box whose top opens into the register."""
    g = Geo()
    e = END
    x = flip * e['x']
    up = toward((0, 0, 0), (0, 1, 0), (1, 0, 0))
    lift = lambda h: up @ Matrix.Translation((0, 0, h))
    outline = lambda by: fillet([(x - 49 - by, -e['z0'] - 6), (x + 49 + by, -e['z0'] - 6), (x + 49 + by, -40), (x + e['half'] + by, -8), (x + e['half'] + by, -e['z1'] + by), (x - e['half'] - by, -e['z1'] + by), (x - e['half'] - by, -8), (x - 49 - by, -40)], 10)
    solids = [slab(Geo(), BLACK, outline(0), 39, lift(e['low']), bevel=2), slab(Geo(), BLACK, rect(x - 56, x + 56, 6, 54, 12), 30, lift(e['low'] + 30), bevel=1)]
    mouth = [[V((x, 290, z)), V((46.2, 0, 0)), V((0, 17.2, 0))] for z in (96, 70)]
    room = [slab(Geo(), BLACK, outline(-2), 35, lift(e['low'] + 2), bevel=2), slab(Geo(), BLACK, rect(x - 54, x + 54, 8, 52, 10), 50, lift(e['low'] + 20), bevel=0.2), loft(Geo(), BLACK, [ring(r) for r in mouth])]
    vessel(g, BLACK, solids, room)
    for k in (-1, 1):
        D.rib(g, BLACK, up @ Matrix.Translation((x + 30 * k, 0, e['low'] + 36)), (0, -78), (0, -4), 2.5)
    return D.has(g, 'molding', 'ribs', 'clips')


def bezel(flip):
    """The register's frame in the carpet, with its slats."""
    g = Geo()
    up = toward((flip * END['x'], TOP + 14, -30), (0, 1, 0), (1, 0, 0))
    slab(g, BLACK, rect(-68, 68, -31, 31, 16, 6), 4, up, [rect(-50, 50, -19, 19, 8)], 1.4)
    slab(g, BLACK, rect(-53, 53, -21, 21, 9), 20, up @ Matrix.Translation((0, 0, -19)), [rect(-51, 51, -19, 19, 8)], 0.3)
    slats = Geo()
    for k in range(-5, 6):
        box(slats, BLACK, 9 * k - 0.9, 9 * k + 0.9, -19, 19, -11, 1.5, 0.3)
    box(slats, BLACK, -50, 50, -1, 1, -9, 0.5, 0.3)
    return D.has(g.put(slats, up), 'molding', 'ribs', 'clips')


def knob(at):
    """A round-headed pin that holds the register, and turns to let it go."""
    g = Geo()
    at = V(at)
    lathe(g, BLACK, [(6.5, 0), (6.5, 1.6), (4.5, 3)], toward(at, (0, 1, 0)), 24)
    box(g, BLACK, at.x - 5, at.x + 5, at.y + 2, at.y + 4.6, at.z - 1.2, at.z + 1.2, 0.5)
    lathe(g, BLACK, [(2.4, 0), (2.4, 16), (1.2, 18)], toward(at, (0, -1, 0)), 14)
    return D.has(g, 'clips')


def knob_socket(at):
    g = Geo()
    revolve(g, WHITE, [(2.6, -13), (4, -11), (4.6, -2), (7, -1.6), (7, 0), (2.6, 0)], toward(V(at) - V((0, 4.2, 0)), (0, 1, 0)), 20)
    return D.has(g, 'clips')


ROOM = V((172, 815, 700))


def room_sensor():
    """The cabin's temperature sensor behind a small grille beside the steering wheel."""
    g = Geo()
    place = toward(ROOM, (0, 0, -1), (1, 0, 0))
    slab(g, WHITE, rect(-13, 13, -10, 10, 2), 16, place @ Matrix.Translation((0, 0, -16)), [rect(-11, 11, -8, 8, 1)], 0.4)
    slats = Geo()
    for k in range(-3, 4):
        box(slats, WHITE, 3.4 * k - 0.6, 3.4 * k + 0.6, -8.5, 8.5, -2, 0, 0.2)
    g.put(slats, place)
    lathe(g, 'copper', [(1.6, -12), (1.6, -6), (0.6, -5)], place, 10)
    revolve(g, WHITE, [(6, -30), (8, -30), (8, -15.5), (6, -15.5)], place, 20)
    D.plug(g, place @ V((13, 0, -8)), (1, 0, 0), (0, 1, 0), 12, 10, 16, WHITE, 2, 1.4, 20)
    D.clip(g, WHITE, place @ Matrix.Translation((0, 10, -9)) @ Matrix.Rotation(-1.5708, 4, 'X'), wide=8, long=8)
    return D.has(g, 'molding', 'ribs')


def aspirator():
    """A funnel at the box that pulls the cabin's air past the sensor, through a ribbed hose."""
    g = Geo()
    end = V((222, 700, 880))
    line = [ROOM + V((0, 0, 28)), ROOM + V((-2, 6, 50)), V((168, 824, 771)), V((192, 806, 796)), V((222, 776, 816)), V((224, 738, 862)), end + V((0, 16, 0))]
    bay.hose(g, line, 17, 1.2, BLACK, ridge=1.6, pitch=5)
    revolve(g, BLACK, [(6.8, -8), (8.2, -8), (8.6, 6), (13, 12), (13, 24), (9, 34), (9, 48), (7.6, 48), (7.6, 34), (11.6, 24), (11.6, 12), (7.2, 6)], toward(end + V((0, 14, 0)), (0, -1, 0), (1, 0, 0)), 24)
    box(g, BLACK, end.x - 42, end.x - 11, end.y - 10, end.y + 4, end.z - 4, end.z + 4, 1)
    return D.has(g, 'molding', 'pipe')


def outside_sensor():
    """The outside temperature sensor behind the lower grille, in its clip."""
    g = Geo()
    at = V((150, 330, 2118))
    place = toward(at, (0, 0, 1), (1, 0, 0))
    D.body(g, BLACK, place, rect(-8, 8, -7, 7, 2), -12, 14, 2)
    lathe(g, BLACK, [(5, 14), (5, 24), (3, 27)], place, 18)
    slab(g, BLACK, rect(-16, 16, -9, 9, 3), 3, place @ Matrix.Translation((0, 0, -13)), bevel=0.6)
    D.plug(g, at + V((0, 0, -14)), (0, 0, -1), (0, 1, 0), 15, 12, 16, BLACK, 2, 1.6, 12)
    return D.has(g, 'clips', 'molding', 'ribs')


MEANT = [
    ('air-duct-center$', 'air-duct-lower-nozzle'), ('air-duct-center$', 'air-duct-center-vents'), ('air-duct-lower-nozzle', 'air-duct-side'), ('air-duct-lower-nozzle', 'air-duct-windshield'),
    ('air-duct-rear-fork', 'air-duct-floor'), ('air-duct-floor', 'air-duct-end'), ('air-duct-end', 'rear-register'), ('rear-register', 'look-rear-register-knob'), ('rear-register', 'rear-register-socket'),
    ('look-rear-register-knob', 'air-duct-end'), ('room-temperature-sensor', 'room-temperature-hose'),
]


def build():
    begin((0, 0, 0))
    root = 'climate-ducts'
    node(root)
    part('air-duct-center', root, (-60, 950, _f), face_duct(), out=[0, 0.06, 0])
    part('air-duct-center-vents', root, (-39, 1024, 790), register_duct(), out=[0, 0.1, -0.2])
    part('air-duct-lower-nozzle', root, (-85, 950, _d), lower_nozzle(), out=[0, 0.16, 0.06])
    part('air-duct-windshield', root, (0, 1040, 1150), windshield_nozzle(), out=[0, 0.28, 0.12])
    for name, flip in (('left', 1), ('right', -1)):
        part(f'air-duct-side-{name}', root, (flip * 555, 988, 938), side_duct(flip), out=[flip * 0.18, 0.08, 0])
        part(f'air-duct-foot-{name}', root, (flip * 182, 762, 854), foot_duct(flip), out=[flip * 0.14, 0, 0])
        part(f'air-duct-floor-{name}', root, (flip * 268, 290, 560), floor_duct(flip), out=[flip * 0.06, -0.1, -0.05])
        part(f'air-duct-end-{name}', root, (flip * END['x'], 290, 20), end_duct(flip), out=[flip * 0.06, -0.1, -0.16])
        part(f'rear-register-{name}', root, (flip * END['x'], TOP + 14, -30), bezel(flip), out=[flip * 0.06, 0.05, -0.16])
        for side, what in ((1, 'a'), (-1, 'b')):
            at = (flip * END['x'] + side * 57, TOP + 18, -30)
            part(f'rear-register-knob-{name}-{what}', root, at, knob(at), moves=True, out=[flip * 0.06, 0.12, -0.16])
            part(f'rear-register-socket-{name}-{what}', root, (at[0], at[1] - 5, at[2]), knob_socket(at), out=[flip * 0.06, 0.02, -0.16])
    part('air-duct-rear-fork', root, (0, 480, 854), rear_fork(), out=[0, -0.1, 0])
    part('room-temperature-sensor', root, ROOM, room_sensor(), out=[0.05, 0, -0.12])
    part('room-temperature-hose', root, (222, 776, 816), aspirator(), out=[0.12, 0, -0.06])
    part('outside-temperature-sensor', root, (150, 330, 2118), outside_sensor(), out=[0, 0, 0.1])


if __name__ == '__main__':
    with bay.in_car():
        build()
    finish(os.path.join(HERE, 'climate-ducts.glb'))
