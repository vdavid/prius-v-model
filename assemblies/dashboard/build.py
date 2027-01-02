"""
Builds the dashboard with Blender: pad, lower frame, the beam behind it, both glove boxes, vents, instruments, radio, climate panel, switches,
shift lever, airbags, and covers. Run by blender/make.sh. Places are [left, up, front] in the car's mm. Those on the center stack, the vents,
and the glove boxes were read off Toyota UK's cabin photos by fitted cameras (fit/). What's behind the skin is by the catalog's drawings and
photos of used parts.
"""
import math
import os
import sys

sys.dont_write_bytecode = True
FOLDER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(FOLDER, '../../blender'))
sys.path.append(os.path.join(FOLDER, '../body'))
from kit import *  # noqa: E402, F403
from kit import inside, shrink  # noqa: E402
from seats import C, bar, bolts, moving  # noqa: E402
import shape  # noqa: E402
from cabin import *  # noqa: E402, F403
from cabin import more  # noqa: E402
import airbags  # noqa: E402

ROOT = 'dashboard'
SOFT, BLACK, GLOSS, SILVER, GRAIN = 'plastic-soft-black', 'plastic-black', 'plastic-black-gloss', 'plastic-silver', 'plastic-black-grained'
STEEL, INK = 'steel-galvanized', 'label-white'
VIEW = (0, 0.55, -1)

# ---------------------------------------------------------------- The surfaces that everything lies in

size(1, 'measured', 'the center stack’s profile, seams, vents, handles: fit/fit.json, ± 10 across, ± 16 up, ± 35 along')
STACK = [(1084, 748), (1076, 738), (1048, 704), (1016, 667), (968, 627), (906, 576), (868, 543), (838, 518), (820, 505)]
TOP = [(1058, 1262), (1086, 1130), (1081, 930), (1065, 790), (1054, 722)]
# From the seam down: the glove boxes bulge, the sides with their vents are flatter, and the driver's panel stands further in front.
BOXES = [*TOP, (1015, 652), (947, 615), (894, 590), (866, 590), (844, 606), (806, 645), (740, 668), (660, 705), (610, 760)]
SIDE = [*TOP, (1017, 684), (946, 660), (894, 646), (868, 642), (846, 644), (806, 655), (740, 675), (660, 712), (610, 760)]
DRIVER = [*TOP, (1017, 700), (950, 690), (900, 684), (868, 682), (846, 684), (806, 690), (740, 705), (660, 731), (610, 750)]
END = [(1050, 1262), (1078, 1130), (1072, 940), (1056, 806), (1046, 745), (1012, 714), (946, 692), (894, 680), (868, 676), (846, 678), (806, 688), (740, 706), (660, 740), (610, 790)]
at_x = lambda x, line: (x, [(x, *p) for p in line])
FACE = Surf([at_x(x, l) for x, l in ((-740, END), (-690, SIDE), (-600, SIDE), (-480, BOXES), (-340, BOXES), (-205, BOXES), (205, DRIVER), (370, DRIVER), (520, DRIVER), (600, SIDE), (690, SIDE), (740, END))], VIEW, 260)
ST = Surf([at_x(x, [(y, z + 7 * (x / 200) ** 2) for y, z in STACK]) for x in (-240, -120, 0, 120, 240)], VIEW, 200)
SEAM = (0.25, 1)  # the part of the face's profile from its seam on

pick = lambda *a: a
on_plane = lambda m: lambda a, b, h: m @ Vector((a, b, h))


def pressed(geo, mat, outline, place, **how):
    """`details.pressed` on a flat place."""
    return more.pressed(geo, mat, outline, on_plane(place), **how)


# What clips, screws, or slides into its neighbor.
MEANT = [('passenger-airbag', 'passenger-airbag-'), ('passenger-airbag-bag', 'passenger-airbag-inflator'), ('knee-airbag', 'knee-airbag-'), ('look-shift-lever', 'shift-'), ('dash-climate-dial-ring', 'dash-climate-panel'), ('dash-climate-dial-ring', 'look-dash-climate-dial'), ('dash-pad', 'dash-sun-sensor'), ('dash-pad', 'dash-speaker-lid'), ('dash-beam', 'dash-beam-bolt'),
         ('dash-meter', 'dash-meter-hood'), ('dash-meter-shelf', 'dash-'), ('dash-lower-frame', 'dash-'), ('dash-switch-panel', 'look-'), ('dash-radio', 'dash-radio-bracket'), ('dash-low-center', 'dash-'), ('dash-low-center', 'seat-heater-switch')]


# Trims that snap into each other, or sit on each other's edge. By eye, none is off by more than 5.4 mm.
MEANT += [
    ('dash-cushion-', 'dash-pad'),
    ('dash-felt-', 'dash-pad'),
    ('dash-leg-foot-', 'dash-leg-'),
    ('dash-lower-frame', 'shift-unit'),
    ('dash-end-cover-right', 'dash-side-vent-right'),
    ('dash-end-cover-left', 'dash-side-vent-left'),
    ('dash-demister-right', 'dash-side-vent-right'),
    ('dash-demister-left', 'dash-side-vent-left'),
    ('glove-box-upper', 'look-glove-lid-upper'),
    ('dash-speaker-left', 'dash-stay-left'),
    ('look-dash-cup-holder', 'dash-end-cover-right'),
    ('dash-lower-frame', 'glove-damper'),
    ('dash-end-bezel-right', 'look-dash-vent-blades-side-right'),
    ('dash-end-bezel-left', 'look-dash-vent-blades-side-left'),
    ('dash-meter-hood', 'dash-pad'),
    ('dash-pad', 'look-glove-lid-upper'),
    ('dash-meter', 'dash-pad-retainer'),
    ('dash-speaker-right', 'dash-stay-right'),
    ('dash-meter', 'dash-pad'),
    ('dash-demister-right', 'dash-end-bezel-right'),
    ('dash-demister-left', 'dash-end-bezel-left'),
    ('dash-leg-passenger', 'dash-under-cover-passenger'),
    ('glove-cushion-upper-2', 'look-glove-lid-upper'),
    ('dash-end-bezel-left', 'dash-side-vent-left'),
    ('dash-cup-holder-case', 'dash-end-bezel-right'),
    ('dash-end-bezel-right', 'dash-side-vent-right'),
    ('dash-driver-low-panel', 'dash-driver-switch-1'),
    ('dash-driver-blank-2', 'dash-driver-low-panel'),
    ('dash-leg-driver', 'dash-under-cover-driver'),
    ('dash-driver-low-panel', 'dash-driver-switch-2'),
    ('dash-switch-panel', 'dash-radio'),
    ('dash-cup-holder-case', 'dash-end-cover-right'),
    ('glove-damper', 'look-glove-door-lower'),
    ('dash-driver-blank-1', 'dash-driver-low-panel'),
    ('dash-beam', 'dash-leg-driver'),
    ('look-dash-cup-holder', 'dash-cup-holder-case'),
    ('look-dash-vent-blades-left', 'dash-vent-center'),
]


def box_at(geo, mat, x, y, z, edge=2.0):
    """A box given by its three ranges in the car's places."""
    a, b = C(x[1], y[0], z[1]), C(x[0], y[1], z[0])
    return box(geo, mat, *sorted((a.x, b.x)), *sorted((a.y, b.y)), *sorted((a.z, b.z)), min(edge, abs(a.x - b.x) / 2.3, abs(a.y - b.y) / 2.3, abs(a.z - b.z) / 2.3))


def tray(geo, mat, sections, wall=2.5):
    """An open molded bucket: its rings from the rim to the floor, each a loop in the car's places. It gets a wall, and an inner face."""
    outer = [[C(*p) for p in ring] for ring in sections]
    middle = sum((p for p in outer[-1]), Vector()) / len(outer[-1])
    inner = []
    for k, ring in enumerate(outer):
        c = sum(ring, Vector()) / len(ring)
        inner.append([p + (c - p).normalized() * wall * 1.3 + ((outer[0][0] - middle).normalized() * wall * 0.8 if k == len(outer) - 1 else Vector()) for p in ring])
    return loft(geo, mat, inner[::-1] + outer, (True, True))


def loop_rect(x0, x1, y0, y1, r=10):
    """A rounded rectangle as (x, height)."""
    return [(p.x, p.y) for p in rect(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), r, 4)]


def pad():
    geo = Geo()
    # From the glass to the seam, with a tongue missing where the meter's hood stands. Given in (x, v).
    v = lambda x, y, part=SEAM: FACE.find(x, y, 1, part)
    fore = lambda x: FACE.find(x, 1218 - 60 * (abs(x) / 700) ** 2, 2)
    seam = lambda x: v(x, 1056 if abs(x) < 640 else 1052, (0.12, 0.6))
    xs = np.linspace(-722, 722, 60)
    rear = [(x, seam(x)) for x in np.linspace(674, 212, 20)] + [(s * x, FACE.find(s * x, z, 2)) for s, x, z in ((1, 212, 800), (1, 246, 835), (1, 246, 985), (1, 190, 1090), (-1, 190, 1090), (-1, 246, 985), (-1, 246, 835), (-1, 214, 800))] + [(x, seam(x)) for x in np.linspace(-216, -674, 20)]
    outline = [(x, max(2, fore(x))) for x in xs * 0.905] + rear
    slots = []
    for a, b in ((-272, -98), (-90, 82), (90, 264)):
        slots.append([(a, FACE.find(a, 1188, 2)), (b, FACE.find(b, 1188, 2)), (b, FACE.find(b, 1168, 2)), (a, FACE.find(a, 1168, 2))])
    lids = [[(s * x, FACE.find(s * 640, z, 2)) for x, z in ((575, 1120), (668, 1080), (700, 985), (606, 985))] for s in (1, -1)]
    panel(geo, FACE, SOFT, outline, [(l, 2.2, 1.5, 6) for l in lids], slots, 4, 5, uv=True, corner=10, clips=10)
    more.raised(geo, BLACK, FACE.spot(480, FACE.find(480, 1000, 2), -4.2) @ Matrix.Rotation(math.pi, 4, 'Y'), '>TPO<', 6, 0.4)
    # The slats of the windshield's nozzle.
    for a, b in ((-272, -98), (-90, 82), (90, 264)):
        for x in np.arange(a + 14, b - 6, 14.5):
            y = 1082
            prism(geo, BLACK, FACE.spot(x, FACE.find(x, 1178, 2), -7), -0.8, 0.8, -10, 10, -6, 6, 0.4)
    node('dash-pad', ROOT, C(0, 1070, 950), more.has(geo), out=[0, 0.3, 0.05])
    # Two strips of foam close the gap to the glass, and one at each end the gap to the pillar.
    geo = Geo()
    for fore_, thick, low in ((1224, 7.5, 0), (1214, 3.2, 17)):
        line = []
        for x in np.linspace(-640, 640, 24):
            z = fore_ - 60 * (abs(x) / 700) ** 2
            line.append(C(x, float(shape.glass(np.array([[abs(x), z]]))[0][0][1]) - 7 - thick * 1.12 - low, z))
        tube(geo, 'foam', line, thick, 30, 8)
    node('dash-cushion-front', ROOT, C(0, 1066, 1225), geo, out=[0, 0.36, 0.08])
    for s, side in ((1, 'left'), (-1, 'right')):
        geo = Geo()
        tube(geo, 'foam', [FACE.spot(s * 716, FACE.find(s * 700, z, 2), 0).translation for z in (1000, 1040, 1085)], 4, 20, 8)
        node(f'dash-cushion-end-{side}', ROOT, C(s * 712, 1040, 1040), geo, out=[s * 0.08, 0.3, 0])
    # Felt between the pad and what's below it, against squeaks.
    for k, (x0, x1, z0, z1) in enumerate(((-560, -300, 980, 1120), (300, 520, 1000, 1110), (-250, 250, 1110, 1140)), 1):
        geo = panel(Geo(), FACE, 'foam', [(x0, FACE.find(x0, z1, 2)), (x1, FACE.find(x1, z1, 2)), (x1, FACE.find(x1, z0, 2)), (x0, FACE.find(x0, z0, 2))], (), (), 3, 0.5, uv=True, corner=8, sunk=9.5, grid=30)
        node(f'dash-felt-{k}', ROOT, C((x0 + x1) / 2, 1050, (z0 + z1) / 2), geo, out=[0, 0.24, 0.02])
    # The sunlight sensor beside the nozzle.
    geo = lathe(Geo(), GLOSS, [(9, 0), (8.6, 2.5), (6, 5), (0.1, 6)], FACE.spot(-300, FACE.find(-300, 1172, 2), -0.5), 24)
    node('dash-sun-sensor', ROOT, C(-300, 1085, 1172), geo, out=[0, 0.33, 0])
    for s, side in ((1, 'left'), (-1, 'right')):
        lid = [(s * x, FACE.find(s * 640, z, 2)) for x, z in ((577, 1118), (666, 1079), (697, 987), (608, 987))]
        geo = panel(Geo(), FACE, GRAIN, lid, (), (), 2, 1.5, uv=True, corner=5, clips=3, letters='>PP<')
        dot = lathe(Geo(), BLACK, [(1.5, 0), (1.5, 0.15), (0.1, 0.15)], Matrix.Identity(4), 6)
        c = np.array([s * 637, FACE.find(s * 640, 1045, 2)])
        for i in range(-7, 8):
            for j in range(-7, 8):
                q = np.array([i * 5.2 + (j % 2) * 2.6, j * 4.5])
                if np.hypot(*q) < 34:
                    geo.put(dot, FACE.spot(*(c + q), 0.02))
        node(f'dash-speaker-lid-{side}', ROOT, C(s * 640, 1080, 1050), geo, out=[0, 0.34, 0])
        geo = Geo()
        spot = frame(C(s * 640, 1040, 1045), C(1, 0, 0), C(0, 0, -1))
        spot = more.facing(C(s * 640, 1036, 1045), C(0, 1, 0.1))
        lathe(geo, BLACK, [(16, -34), (30, -30), (34, -6), (43, -4), (43, 0), (39, 1), (36, 0)], spot, 36)
        lathe(geo, 'rubber', [(38, 0.5), (35, 3), (31, 1), (12, -9), (11, -6), (6, -3), (0.1, -2)], spot, 36)
        lathe(geo, 'steel-zinc-plated', [(21, -48), (21, -30), (21, -29)], spot, 24)
        more.plug(geo, C(s * 640, 1008, 1080), C(0, -0.2, 1), C(0, 1, 0), 18, 11, 20, 'plastic-white', 2)
        more.raised(geo, BLACK, spot @ Matrix.Translation((0, -26, -5)), '86160', 4, 0.4)
        node(f'dash-speaker-{side}', ROOT, C(s * 640, 1020, 1045), more.has(geo, 'molding'), out=[0, 0.24, 0])


def rim_of(s, grow=0.0):
    """The meter hood's rear edge, from its left foot over the top to its right one, as (left, up, front)."""
    line = [(236, 1050), (238, 1080), (228, 1108), (207, 1130), (160, 1146), (80, 1155), (0, 1157), (-80, 1155), (-160, 1146), (-207, 1130), (-228, 1108), (-238, 1080), (-236, 1050)]
    p, _ = smooth_line(line, 65)
    x, y = p[min(64, int(s * 64))]
    return x, y, 836 + 78 * min(1, abs(x) / 238) ** 2.4


def meter():
    n = 64
    lines, inner = [], []
    for k in range(n + 1):
        x, y, z = rim_of(k / n)
        row, low = [], []
        for t in np.linspace(0, 1, 15):
            depth = z + (1165 - z) * t
            foot = 1088.0
            h = foot + (y - foot) * (1 - t ** 2.1) if y > foot else y + (1084 - y) * min(1, t * 2.4)
            row.append((x * (1 + 0.03 * math.sin(math.pi * t)), h, depth))
        for t in np.linspace(0, 1, 9):
            depth = z + (1012 - z) * t
            top = 1140 - 32 * t
            low.append((x * (0.965 - 0.03 * t), min(y - 7, top) if y > 1058 else y, depth))
        lines.append([low[-1 - i] for i in range(9)] + [(x * 0.985, y - 3 if y > 1055 else y, z - 4)] + row)
    m = len(lines[0])
    verts = [C(*p) for line in lines for p in line]
    geo = Geo().add(verts, [(k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i) for k in range(n) for i in range(m - 1)], SOFT, sharp=60)
    for x in (-150, 0, 150):
        more.clip(geo, BLACK, more.facing(C(x, 1068, 1080), C(0, -1, 0)))
    node('dash-meter-hood', ROOT, C(0, 1100, 950), more.has(more.raised(geo, BLACK, more.facing(C(0, 1112, 990), C(0, -1, 0)), '>PPE<', 6), 'molding'), out=[0, 0.24, -0.04])
    # The shelf between the vents and the display.
    geo = Geo()
    rows = []
    for x in np.linspace(222, -222, 30):
        lift = 0.00012 * x * x
        rows.append([C(x, y + lift * 0, z) for y, z in ((1080, 752), (1084, 757), (1080, 800), (1064, 900), (1050, 1000), (1047, 1000), (1060, 900), (1076, 800), (1077, 756))])
    loft(geo, GRAIN, rows)
    for x in (-180, -60, 60, 180):
        more.clip(geo, BLACK, more.facing(C(x, 1066, 850), C(0, -1, 0)))
    node('dash-meter-shelf', ROOT, C(0, 1065, 870), more.has(more.raised(geo, BLACK, more.facing(C(0, 1058, 880), C(0, -1, 0)), '>PC+ABS<', 6), 'molding'), out=[0, 0.16, -0.1])
    # The instruments: a dark window over a housing, its numbers from behind.
    geo = Geo()
    here = more.facing(C(-4, 1082, 1004), C(0, 0.16, -1), C(-1, 0, 0))
    outline = [(-222, -36), (222, -36), (220, 6), (206, 26), (170, 36), (-170, 36), (-206, 26), (-220, 6)]
    slab(geo, GLOSS, fillet(outline, 8), 2.5, here @ Matrix.Translation((0, 0, -2.5)))
    more.body(geo, BLACK, here @ Matrix.Rotation(math.pi, 4, 'Y'), [(-a, b) for a, b in fillet([(-196, -40), (196, -40), (190, 2), (165, 22), (-165, 22), (-190, 2)], 8)], 2.4, 52, 4)
    more.insides(geo, BLACK, here @ Matrix.Rotation(math.pi, 4, 'Y'), more.grown([Vector((-a, b)) for a, b in fillet([(-196, -40), (196, -40), (190, 2), (165, 22), (-165, 22), (-190, 2)], 8)][::-1], -4), 2.4, 52, 2.5)
    # What they show, as in this car: speed, shift position, and fuel on the left, the color display, and the clock (labels/screen-*).
    for name, x, y in (('screen-speed', -91, -2), ('screen-display', 32, -1), ('screen-clock', 137, -1)):
        more.label(geo, here @ Matrix.Translation((x, y, 0.1)), name)
    more.body(geo, BLACK, here, rect(-15.5, 79.5, -30, 28, 2, 3), -0.4, 0.15, 0.1)
    for x, z in ((-120, 1075), (120, 1075)):
        more.boss(geo, BLACK, more.facing(C(x, 1046, 1040), C(0, -1, 0)), 0, 0, 12)
    more.plug(geo, C(40, 1085, 1055), C(0, 0, 1), C(0, 1, 0), 38, 14, 24, 'plastic-white', 20)
    more.label(geo, more.facing(C(-90, 1080, 1056.4), C(0, 0, 1)), 'unread-code')
    node('dash-meter', ROOT, C(0, 1082, 1004), geo, out=[0, 0.2, -0.24])
    # What holds the hood's front, below the pad.
    geo = Geo()
    pressed(geo, BLACK, fillet([(-215, -60), (215, -60), (240, 30), (120, 52), (-120, 52), (-240, 30)], 14), frame(C(0, 1026, 1075), C(-1, 0, 0), C(0, 0, 1)), beads=[pick((-150, -20), (150, -20)), pick((-120, 25), (120, 25))], holes=[], thick=2.5)
    for x in (-205, -80, 80, 205):
        more.boss(geo, BLACK, more.facing(C(x, 1028, 1050), C(0, 1, 0)), 0, 0, 10)
    node('dash-pad-retainer', ROOT, C(0, 1040, 1075), more.has(more.raised(geo, BLACK, more.facing(C(0, 1030, 1096), C(0, 1, 0)), '>PP-T20<', 6), 'molding'), out=[0, 0.12, 0.05])


def vane(geo, at, wide, deep, thick=1.6, mat=BLACK):
    """One blade, with its leading edge round: `at`'s x along it, z toward the driver."""
    loft(geo, mat, [[at @ Vector((x, y, z)) for y, z in ((thick * 0.5, -deep * 0.3), (thick * 0.55, deep * 0.2), (0, deep * 0.5), (-thick * 0.55, deep * 0.2), (-thick * 0.5, -deep * 0.3), (0, -deep * 0.5))] for x in np.linspace(-wide / 2, wide / 2, 3)])


def center_vents():
    outline = [(218, 1077), (-211, 1077), (-189, 1017), (110, 1017), (134, 1077)][1:]
    left, right = [(110, 1065), (39, 1065), (39, 1032), (97, 1032)], [(31, 1065), (-187, 1065), (-177, 1032), (31, 1032)]
    middle = -37
    left, right = [(111, 1066), (middle + 5, 1066), (middle + 5, 1032), (98, 1032)], [(middle - 5, 1066), (-188, 1066), (-177, 1032), (middle - 5, 1032)]
    geo = panel(Geo(), ST, GRAIN, outline, [([(119, 1071), (-195, 1071), (-183, 1027), (103, 1027)], 5, 6)], [left, right], 3, 2.5, clips=6, letters='>ABS<', corner=6)
    # The bright line under it.
    loft(geo, 'chrome', [[ST.on(x, 1017, 0) @ Vector((0, y, z)) for y, z in ((-1.6, -1), (-1.6, 1), (0, 1.8), (1.4, 1), (1.4, -1))] for x in np.linspace(111, -188, 16)])
    # The housing behind each opening, its fixed fins, and foam where the duct presses on it.
    for a, b in ((36.5, -0), (-112, 0)):
        here = ST.on(a, 1049, -4)
        for k in range(9):
            prism(geo, BLACK, here, -60 + 15 * k - 0.7, -60 + 15 * k + 0.7, -15, 15, -34, -14, 0.4)
        for y in (-18, 17):
            prism(geo, BLACK, here, -69, 69, y - 1, y + 2, -42, -2, 0.6)
        for x in (-70, 69):
            prism(geo, BLACK, here, x - 1, x + 1.5, -18, 18, -42, -2, 0.6)
        prism(geo, 'foam', here, -71, 71, 17, 24, -42, -24, 2)
    node('dash-vent-center', ROOT, C(-37, 1048, 705), geo, out=[0, 0.06, -0.26])
    for side, x in (('left', 36.5), ('right', -112)):
        # Two blades that tilt together, with the knob on the lower one.
        geo = Geo()
        here = ST.on(x, 1049, -10)
        for y in (9.5, -1.5, -12):
            vane(geo, here @ Matrix.Translation((0, y, 0)) @ Matrix.Rotation(0.25, 4, 'X'), 134, 17)
        prism(geo, GRAIN, here, -17, 17, -5, 5, 6, 13, 2.5)
        prism(geo, 'chrome', here, -16, 16, -6, -4.4, 8, 13.6, 0.6)
        p = here.translation
        name = f'dash-vent-blades-{side}'
        node(name, 'dash-vent-center', p)
        node(f'look-{name}', name, p, more.has(geo, 'molding'))


def side_vent(s, side):
    """The strip at the dashboard's end: its vent, the small one for the side window, and below it the cup holder or a cover."""
    lie = lambda pts: [(s * x, y) for x, y in pts]
    outline = lie([(588, 1052), (706, 1047), (712, 874), (616, 868), (598, 960)])
    hole = lie([(606, 1019), (694, 1021), (701, 947), (613, 943)])
    slot = lie([(600, 1043), (672, 1040), (678, 1029), (601, 1031)])
    low = lie([(612, 926), (707, 926), (713, 894), (618, 890)])
    geo = panel(Geo(), FACE, GRAIN, outline, [([(a + s * (-5 if abs(a) < 650 else 5), b + (5 if b > 980 else -5)) for a, b in hole], 4, 5)], [hole, slot, low], 3, 2.5, part=SEAM, corner=7, clips=6, letters='>ABS<')
    node(f'dash-end-bezel-{side}', ROOT, C(s * 660, 960, 680), geo, out=[0, 0.03, -0.24])
    geo = Geo()
    here = FACE.on(s * 652, 982, -4, part=SEAM)
    for x0, x1, y0, y1 in ((-48, -45.5, -38, 38), (45.5, 48, -38, 38), (-48, 48, 35.5, 38), (-48, 48, -38, -35.5)):
        prism(geo, BLACK, here, x0, x1, y0, y1, -62, -2, 0.8)
    for k in range(5):
        prism(geo, BLACK, here, -46, 46, -28 + 14 * k - 0.7, -28 + 14 * k + 0.7, -44, -26, 0.4)
    prism(geo, 'foam', here, -50, 50, -40, 40, -62, -52, 3)
    more.clip(geo, BLACK, here @ Matrix.Translation((0, 42, -30)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'))
    more.raised(geo, BLACK, here @ Matrix.Translation((0, -42.2, -30)) @ Matrix.Rotation(math.pi / 2, 4, 'X'), '>PP<', 6)
    node(f'dash-side-vent-{side}', ROOT, C(s * 650, 980, 690), more.has(geo, 'molding'), out=[0, 0, -0.12])
    geo = Geo()
    for k in range(7):
        vane(geo, here @ Matrix.Translation((-36 + 12 * k, 0, -13)) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Rotation(0.25, 4, 'X'), 69, 16)
    prism(geo, 'chrome', here, -4 * s - 2.2, -4 * s + 2.2, -18, 18, -2, 5, 1.6)
    p = here @ Vector((0, 0, -12))
    node(f'dash-vent-blades-side-{side}', f'dash-side-vent-{side}', p)
    node(f'look-dash-vent-blades-side-{side}', f'dash-vent-blades-side-{side}', p, more.has(geo, 'molding'))
    geo = Geo()
    here = FACE.on(s * 637, 1036, -3, part=SEAM)
    prism(geo, BLACK, here, -40, 40, -6, 8, -26, -10, 1)
    for k in range(15):
        prism(geo, BLACK, here, -35 + 5 * k - 0.6, -35 + 5 * k + 0.6, -6, 6, -12, 0, 0.3)
    more.clip(geo, BLACK, here @ Matrix.Translation((0, 9, -18)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'))
    node(f'dash-demister-{side}', ROOT, C(s * 637, 1036, 690), more.has(geo, 'molding'), out=[0, 0.08, -0.14])


def cup_holder():
    """The passenger's, below the side vent: it slides out to the rear, and its ring swings up. We show it as one drawer."""
    s = -1
    here = FACE.on(s * 662, 908, 0, part=SEAM)
    geo = Geo()
    for x0, x1, y0, y1 in ((-49, -47, -17, 17), (47, 49, -17, 17), (-49, 49, 15, 17), (-49, 49, -17, -15)):
        prism(geo, BLACK, here, x0, x1, y0, y1, -112, -14, 0.6)
    prism(geo, BLACK, here, -49, 49, -17, 17, -114, -112, 0.6)
    more.clip(geo, BLACK, here @ Matrix.Translation((0, 17, -50)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'))
    more.raised(geo, BLACK, here @ Matrix.Translation((0, -17.1, -60)) @ Matrix.Rotation(math.pi / 2, 4, 'X'), '>POM<', 6)
    node('dash-cup-holder-case', ROOT, here.translation, more.has(geo, 'molding'), out=[0, 0, -0.1])
    p = here.translation
    geo = Geo()
    face = [(-617, 923), (-704, 923), (-709, 897), (-621, 893)]
    panel(geo, FACE, GRAIN, face, [(loop_rect(-655, -680, 903, 913, 3), 1.5, 2)], (), 2.5, 1.5, part=SEAM, corner=3)
    # A flat ring behind the front, with the arm that carries a cup's foot folded under it.
    ring = [Vector(q) for q in circle(0, -46, 36, 28)]
    slab(geo, BLACK, rect(-44, 44, -92, -6, 10), 5, more.facing(here @ Vector((0, 4, 0)), here.to_3x3() @ Vector((0, 1, 0)), here.to_3x3() @ Vector((1, 0, 0))) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Scale(-1, 4, (1, 0, 0)), [ring])
    node('dash-cup-holder', ROOT, p, out=[0, 0, -0.3])
    node('look-dash-cup-holder', 'dash-cup-holder', p, more.has(geo, 'molding'))


def switch_panel():
    outline = [(213, 1077), (137, 1077), (110, 1016), (87, 951), (67, 885), (59, 838), (131, 842), (142, 868), (152, 905), (168, 953), (182, 992), (199, 1034)]
    hazard, trip = [(170, 1061), (143, 1061), (138, 1037), (166, 1037)], [(197, 1061), (174, 1061), (170, 1037), (190, 1037)]
    gate = [(137, 909), (91, 908), (74, 860), (80, 853), (122, 855), (129, 864)]
    power = [(p.x, p.y) for p in circle(143, 986, 21, 28)]
    park = [(151, 962), (104, 958), (97, 935), (142, 938)]
    around = [(p.x, p.y) for p in circle(143, 986, 31, 28)]
    geo = panel(Geo(), ST, SILVER, outline, [(around, 3.5, 6), ([(145, 916), (85, 915), (67, 852), (120, 846), (136, 862)], 6, 10, 9), ([(156, 966), (100, 963), (92, 930), (146, 932)], 2.5, 3)], [hazard, trip, gate, power, park], 3, 3, clips=6, grid=9, corner=9)
    more.has(geo, 'letters')
    for x in (172, 161, 150):
        lathe(geo, GLOSS, [(2.7, -1), (2.7, 0.8), (2.2, 1.2), (0.1, 1.2)], ST.on(x, 1029, 0), 16)
    more.label(geo, ST.on(161, 1034, 0), 'key-clock-set')
    node('dash-switch-panel', ROOT, C(135, 960, 640), geo, out=[0.05, 0.05, -0.3])

    def key(name, geo, at, back, out=(0.05, 0.05, -0.36)):
        """A key that's pressed along its own normal."""
        z = at.to_3x3() @ Vector((0, 0, 1))
        node('mount-' + name, ROOT, at.translation, aim=z, out=list(out))
        node(name, 'mount-' + name, at.translation)
        node('look-' + name, name, at.translation, geo)
        node(name + '-case', ROOT, at.translation, back, out=[out[0], out[1], out[2] * 0.6])

    def case(at, wide, high, deep=30):
        geo = Geo()
        more.body(geo, 'plastic-gray', at @ Matrix.Rotation(math.pi, 4, 'Y'), rect(-wide / 2, wide / 2, -high / 2, high / 2, 2), 5, deep, 1.5)
        more.plug(geo, at @ Vector((0, 0, -deep)), at.to_3x3() @ Vector((0, 0, -1)), at.to_3x3() @ Vector((0, 1, 0)), 14, 9, 16, 'plastic-white', 4)
        more.clip(geo, 'plastic-gray', at @ Matrix.Translation((0, high / 2, -14)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'), wide=6)
        return more.has(more.raised(geo, 'plastic-gray', at @ Matrix.Translation((0, -high / 2 - 0.1, -16)) @ Matrix.Rotation(math.pi / 2, 4, 'X'), '>PBT<', 3), 'molding')

    at = ST.on(154, 1049, 0)
    geo = button(Geo(), at, 26, 30, 1.6)
    more.label(geo, at @ Matrix.Translation((0, 0, 1.65)), 'key-hazard')
    key('hazard-switch', more.has(geo, 'molding'), at, case(at, 24, 28))
    at = ST.on(183, 1049, 0)
    key('trip-switch', more.has(more.label(button(Geo(), at, 22, 30, 1.6), at @ Matrix.Translation((0, 0, 1.65)), 'key-dimmer'), 'molding'), at, case(at, 20, 28))
    at = ST.on(143, 986, 0)
    geo = lathe(Geo(), 'chrome', [(20.6, -4), (20.6, 2), (19.6, 3.4), (18.2, 3.2), (17.8, 0)], at, 40)
    lathe(geo, 'plastic-blue-dark', [(17.6, -4), (17.6, 1.8), (16.8, 2.8), (10, 1.9), (0.1, 1.7)], at, 40)
    text(geo, at @ Matrix.Translation((0, 5, 2.0)), 'POWER', 4.6)
    tube(geo, INK, [at @ Vector((3.6 * math.sin(t), 3.6 * math.cos(t) - 6, 2.0)) for t in np.linspace(0.6, 2 * math.pi - 0.6, 14)], 0.35, 2, 6)
    tube(geo, INK, [at @ Vector((0, y - 6, 2.0)) for y in (1, 3, 5)], 0.35, 2, 6)
    key('power-switch', more.has(geo, 'molding'), at, case(at, 32, 32, 38))
    at = ST.on(124, 948, 0)
    geo = Geo()
    slope = [(-22.5, 9.5), (23, 11), (26, -11), (-19.5, -9)]
    more.body(geo, 'aluminum-machined', at, fillet(slope, 4), -3, 1.6, 1.2)
    more.body(geo, 'plastic-gray', at, fillet([(-19, 7), (19.5, 8), (22, -8), (-16.5, -6.5)], 3), 1.0, 2.6, 1.0)
    prism(geo, BLACK, at, 7, 16, -5, 5, 2.4, 2.9, 0.3)
    text(geo, at @ Matrix.Translation((11.5, 0, 2.9)), 'P', 6)
    prism(geo, 'label-yellow', at, -8, -2, -1.2, 1.2, 2.5, 2.8, 0.1)
    key('park-switch', more.has(geo, 'molding'), at, case(at, 38, 18, 26))


def shifter():
    """The small lever that always springs back: to the left and up or down for R, N, and D, and down for B."""
    home = ST.on(103, 884, 0)
    out = home.to_3x3() @ Vector((0, 0, 1))
    pivot = home @ Vector((0, 0, -62))
    geo = Geo()
    # The unit behind the panel: a molded box on three feet, with its computer's plug.
    more.housing(geo, home @ Matrix.Translation((0, 0, -20)) @ Matrix.Rotation(math.pi, 4, 'Y'), fillet([(-38, -34), (38, -34), (38, 34), (-38, 34)], 8), 0, 84, BLACK, 4, 8, 4, [(-34, -39), (34, -39), (0, 39)], 6, (3, 2), 3, '>PA66-GF30<', BLACK)
    more.plug(geo, home @ Vector((20, 36, -80)), home.to_3x3() @ Vector((0, 1, 0)), home.to_3x3() @ Vector((0, 0, -1)), 26, 12, 22, 'plastic-white', 8)
    more.label(geo, home @ Matrix.Translation((-39, 0, -62)) @ Matrix.Rotation(-math.pi / 2, 4, 'Y'), 'unread-code', 32)
    # Its plate with the slot that shows in the gate.
    slab(geo, GLOSS, fillet([(-33, 25), (13, 24), (30, -22), (24, -30), (-20, -29), (-26, -20)], 5), 2, home @ Matrix.Translation((0, 0, -14)), [fillet([(-24, 8), (-8, 8), (-8, 20), (2, 20), (2, -24), (-8, -24), (-8, -6), (-24, -6)], 2)])
    node('shift-unit', ROOT, pivot, more.has(geo, 'molding'), out=[0.05, -0.02, -0.16])
    node('mount-shift-lever', ROOT, pivot, aim=home.to_3x3() @ Vector((0, 1, 0)), out=[0.05, -0.02, -0.4])
    node('shift-lever-side', 'mount-shift-lever', pivot)
    node('mount-shift-lever-tilt', 'shift-lever-side', pivot, aim=C(1, 0, 0))
    node('shift-lever', 'mount-shift-lever-tilt', pivot)
    geo = Geo()
    top = home @ Vector((4, 4, 2))
    tube(geo, 'steel-bare', [pivot, pivot.lerp(top, 0.5), top], 4, 20, 12)
    node('look-shift-lever', 'shift-lever', pivot, more.has(geo, 'machined', 'casting'))
    geo = Geo()
    # The knob: an egg, blue and glossy in front, silver around.
    rows = []
    axis = home @ Matrix.Translation((3, 2, -8)) @ Matrix.Scale(0.88, 4)
    for z, r in ((-4, 6), (0, 9), (6, 13), (13, 16), (20, 17.2), (27, 16.4)):
        rows.append([axis @ Vector((r * 0.92 * math.cos(t), r * 1.22 * math.sin(t), z)) for t in np.linspace(0, 2 * math.pi, 32, endpoint=False)])
    loft(geo, SILVER, rows, (True, False))
    rows = [[axis @ Vector((r * 0.92 * math.cos(t), r * 1.22 * math.sin(t), z)) for t in np.linspace(0, 2 * math.pi, 32, endpoint=False)] for z, r in ((27, 16.4), (30.5, 14.6), (33, 11.4), (34.6, 7), (35.1, 2))]
    loft(geo, 'plastic-blue-dark', rows, (False, True))
    over = lambda x, y: float(np.interp(math.hypot(x / 0.92, y / 1.22), [0, 2, 7, 11.4, 14.6, 16.4], [35.2, 35.1, 34.6, 33, 30.5, 27]))
    for word, x, y in (('R', 5, 11), ('N', 6, 1.5), ('D', 5, -8), ('B', -6, -8)):
        text(geo, axis @ Matrix.Translation((x, y, over(x, y) + 0.15)), word, 5)
    # The way it moves: from its middle to the side, then up, down, or on to B.
    dome = lambda x, y: axis @ Vector((x, y, over(x, y) + 0.1))
    lathe(geo, INK, [(1.5, 0), (1.5, 0.3), (0.1, 0.3)], axis @ Matrix.Translation((-6, 1.5, over(-6, 1.5))), 14)
    for line in ([(-6, 1.5), (-2, 1.5), (1.5, 1.5)], [(1, -6.5), (1, 1.5), (1, 9.5)], [(-6, 0), (-6, -3), (-6, -5)], [(-0.6, 8), (1, 9.8), (2.6, 8)], [(-0.6, -5), (1, -6.8), (2.6, -5)], [(-7.4, -3.4), (-6, -5), (-4.6, -3.4)]):
        tube(geo, INK, [dome(*q) for q in line], 0.36, 2, 6)
    node('shift-knob', 'shift-lever', top, more.has(geo, 'molding'))


def radio():
    outline = [(114, 1013), (-187, 1013), (-146, 908), (70, 908)]
    screen = loop_rect(35, -107, 881 + 38, 950 + 34, 3)
    screen = [(34, 984), (-108, 984), (-108, 917), (34, 917)]
    geo = panel(Geo(), ST, GLOSS, outline, [(screen, 1.2, 0.8, 2)], [[(36, 1001.5), (-112, 1001.5), (-112, 997.5), (36, 997.5)]], 3, 2, corner=4, grid=16)
    at = ST.on(-37, 950, -0.6)
    more.label(geo, at @ Matrix.Translation((0, 0.5, 0.05)), 'screen-radio', 140)
    # The slot for CDs, with its brushes.
    prism(geo, 'rubber', ST.on(-37, 999.5, -3), -73, 73, -2, 2, -4, 1.5, 0.3)
    for x in (38, -114):
        prism(geo, 'aluminum-machined', ST.on(x, 999.5, 0), -5, 5, -1, 1, -0.5, 0.8, 0.3)
    # Behind the screen a box of sheet steel, with the player and two boards.
    prism(geo, 'steel-galvanized', ST.on(-37, 960, -8), -92, 92, -48, 48, -150, -4, 3)
    more.insides(geo, 'steel-galvanized', ST.on(-37, 960, -8), rect(-92, 92, -48, 48, 3), -150, -4, 1.0, 2)
    more.plug(geo, ST.on(-10, 960, -150) @ Vector((0, 0, -8)), ST.on(-37, 960).to_3x3() @ Vector((0, 0, -1)), Vector((0, 0, 1)), 46, 20, 22, 'plastic-gray', 20)
    more.label(geo, ST.on(-70, 975, -158.2) @ Matrix.Rotation(math.pi, 4, 'Y'), 'unread-code')
    more.fins(geo, BLACK, ST.on(-90, 960, -158) @ Matrix.Rotation(math.pi, 4, 'Y'), -28, 28, -30, 0, 10)
    for side, words, x0, x1 in (('l', ('key-eject', 'MEDIA', 'key-up', 'key-down'), 78, 45), ('r', ('MAP/NAV', 'SETUP', 'CAR', 'key-phone'), -120, -151)):
        for k, word in enumerate(words):
            y = 973 - 15.6 * k
            shift = 3.8 * k * (-1 if side == 'l' else 1)
            a = ST.on((x0 + x1) / 2 + shift, y, 0)
            button(geo, a, 31, 12.5, 1.1, GLOSS, 0.7, None if word.startswith('key-') else word, 4.4, radius=1.2)
            if word.startswith('key-'):
                more.label(geo, a @ Matrix.Translation((0, 0, 1.1)), word)
            # The bright edge that runs along its outer side and below it.
            prism(geo, 'aluminum-machined', a, -15, 15, -6.9, -6.0, 0, 1.3, 0.2)
            out_ = -15.6 if side == 'l' else 14.8
            prism(geo, 'aluminum-machined', a, out_, out_ + 0.8, -6.9, 5.6, 0, 1.3, 0.2)
    more.has(geo, 'molding')
    node('dash-radio', ROOT, C(-37, 960, 620), geo, out=[0, 0.04, -0.36])
    for name, x in (('left', 82), ('right', -156)):
        at = ST.on(x, 1000, 0.2)
        out = at.to_3x3() @ Vector((0, 0, 1))
        node(f'mount-dash-radio-knob-{name}', 'dash-radio', at.translation, aim=out)
        node(f'dash-radio-knob-{name}', f'mount-dash-radio-knob-{name}', at.translation)
        geo = knob(Geo(), at, 10.6, 13, GLOSS, None, 0.6, 40, 24)
        prism(geo, INK, at, -0.5, 0.5, 5, 9, 12.9, 13.1, 0.05)
        node(f'look-dash-radio-knob-{name}', f'dash-radio-knob-{name}', at.translation, more.has(geo, 'molding'))
    for s in (1, -1):
        geo = Geo()
        x = -37 + s * 95
        here = frame(C(x, 960, 700), C(0, 0, 1), C(0, 1, 0))
        pressed(geo, STEEL, fillet([(-60, -42), (60, -30), (60, 30), (-60, 42)], 8), here, beads=[pick((-38, 0), (38, 0))], seats=[pick(-48, 28, 5), pick(-48, -28, 5), pick(48, 0, 6)], flange=0)
        node(f'dash-radio-bracket-{"left" if s > 0 else "right"}', ROOT, C(x, 960, 700), more.has(geo), out=[s * 0.06, 0.02, -0.2])


def climate_panel():
    outline = [(68, 900), (-141, 900), (-128, 836), (-90, 829), (20, 829), (58, 836)]
    geo = panel(Geo(), ST, GLOSS, outline, [([(42, 895), (-96, 895), (-94, 876), (41, 876)], 1, 0.8, 2)], (), 3, 2.5, corner=6, grid=12)
    loft(geo, 'chrome', [[ST.on(x, 904.5, 0) @ Vector((0, y * (1 - abs(x + 37) / 120), z)) for y, z in ((-3.4, 0), (-2, 1.6), (2, 1.6), (3.4, 0))] for x in np.linspace(68, -142, 15)])
    at = ST.on(-27, 885.5, 0)
    prism(geo, 'plastic-black', at, -67, 67, -8.5, 8.5, -1.6, -0.6, 0.2)
    more.label(geo, at @ Matrix.Translation((0, 0, -0.6)), 'screen-climate', 133)
    keys = [((61, 867, 34, 853), 'key-front'), ((31, 867, 3, 853), 'key-rear'), ((58, 850, 5, 838), 'key-recirculate'), ((-95, 867, -132, 853), 'key-ac'), ((-76, 867, -93, 853), 'key-mode'), ((-78, 850, -129, 839), 'key-off')]
    for (x0, y1, x1, y0), word in keys:
        a = ST.on((x0 + x1) / 2, (y0 + y1) / 2, 0)
        button(geo, a, x0 - x1, (y1 - y0) * 1.28, 1.4, BLACK, 0.8)
        more.label(geo, a @ Matrix.Translation((0 if x0 - x1 < 40 else (6 if x0 > 0 else -8), 0, 1.4)), word)
    prism(geo, BLACK, ST.on(-37, 868, -6), -88, 88, -36, 36, -34, 0, 2)
    more.plug(geo, ST.on(20, 868, -40).translation, ST.on(20, 868).to_3x3() @ Vector((0, 0, -1)), Vector((0, 0, 1)), 40, 12, 20, 'plastic-white', 16)
    more.label(geo, ST.on(-60, 868, -40.3) @ Matrix.Rotation(math.pi, 4, 'Y'), 'climate-panel')
    more.label(geo, ST.on(-116, 884, 0.05), 'passenger-airbag-lamp')
    node('dash-climate-panel', ROOT, C(-37, 865, 540), more.has(geo, 'molding'), out=[0, 0, -0.32])
    at = ST.on(-36, 855, 0)
    geo = Geo()
    lathe(geo, 'aluminum-machined', [(39, -6), (39, 6), (37.5, 10), (34, 12.5), (31.6, 12), (31, 8)], at, 64)
    node('dash-climate-dial-ring', 'dash-climate-panel', at.translation, more.has(geo, 'molding'))
    out = at.to_3x3() @ Vector((0, 0, 1))
    node('mount-dash-climate-dial', 'dash-climate-panel', at.translation, aim=out)
    node('dash-climate-dial', 'mount-dash-climate-dial', at.translation)
    geo = knob(Geo(), at, 30.6, 21, SILVER, None, 0.5, 64, 48)
    lathe(geo, GLOSS, [(24, 20), (24, 22), (22.8, 22.8), (0.1, 21.8)], at, 48)
    text(geo, at @ Matrix.Translation((0, 0, 22.7)), 'AUTO', 6.4)
    prism(geo, INK, at, -2.5, 2.5, 12, 13.2, 22.2, 22.6, 0.1)
    node('look-dash-climate-dial', 'dash-climate-dial', at.translation, more.has(geo, 'molding'))


def low_center():
    """Below the climate panel: the row with the seat heaters' switches, the socket, and USB, set back from the stack."""
    here = more.facing(C(-20, 668, 706), C(0, 0.25, -1), C(-1, 0, 0))
    geo = Geo()
    holes = [rect(-92, -50, -14, 14, 2), [Vector(p) for p in circle(-8, 0, 15, 24)], rect(48, 82, -13, 13, 3)]
    slab(geo, GRAIN, fillet([(-138, -28), (98, -28), (101, 42), (-141, 42)], 8), 3, here, holes)
    # Its cheeks reach up to the stack.
    for s in (1, -1):
        x = s * 122
        loft(geo, GRAIN, [[C(x + d, y, z) for y, z in ((640, 712), (700, 690), (790, 545), (793, 560), (793, 742), (700, 742))] for d in (-1.5, 1.5)])
    for x in (-120, 0, 85):
        more.clip(geo, BLACK, here @ Matrix.Translation((x, 42, 1)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'))
    more.ribs(geo, BLACK, here @ Matrix.Rotation(math.pi, 4, 'Y'), -90, 130, -24, -17, 6, 8)
    node('dash-low-center', ROOT, C(-20, 700, 706), more.has(geo, 'molding'), out=[0, -0.06, -0.2])
    geo = Geo()
    for k, word in enumerate(('L', 'R')):
        a = here @ Matrix.Translation((-81 + 20 * k, 0, 3))
        button(geo, a, 18.6, 26, 2.2, label=word, tall=5, aside=(0, -6))
        more.label(geo, a @ Matrix.Translation((0, 3, 2.2)), 'key-seat-heater')
    prism(geo, BLACK, here, -91, -51, -13, 13, -30, 1, 1)
    more.plug(geo, here @ Vector((-71, 0, -30)), here.to_3x3() @ Vector((0, 0, -1)), Vector((0, 0, 1)), 20, 11, 16, 'plastic-white', 8)
    node('seat-heater-switch', ROOT, here @ Vector((-71, 0, 0)), more.has(geo, 'molding'), out=[0.03, -0.06, -0.28])
    geo = Geo()
    lathe(geo, BLACK, [(10.5, -44), (14.6, -40), (14.6, 1), (17, 1.5), (17, 4), (15, 4.4), (12.6, 4.2), (12.4, -36), (0.1, -36)], here @ Matrix.Translation((-8, 0, 1)), 36)
    lathe(geo, 'steel-zinc-plated', [(12.2, -35), (12.2, -5), (11.4, -5), (11.4, -35)], here @ Matrix.Translation((-8, 0, 1)), 36)
    more.plug(geo, here @ Vector((-8, 0, -43)), here.to_3x3() @ Vector((0, 0, -1)), Vector((0, 0, 1)), 16, 10, 16, 'plastic-white', 2)
    node('dash-socket', ROOT, here @ Vector((-8, 0, 0)), more.has(geo, 'molding'), out=[0, -0.06, -0.3])
    a = here @ Matrix.Translation((-8, 0, 5.2))
    hinge = a @ Vector((0, 15.5, 0))
    geo = lathe(Geo(), BLACK, [(16.6, 0), (16.6, 1.6), (15.4, 2.8), (0.1, 3.2)], a, 36)
    text(geo, a @ Matrix.Translation((0, 0, 3.1)), '12V', 6)
    node('dash-socket-lid', ROOT, hinge, out=[0, -0.05, -0.34])
    node('look-dash-socket-lid', 'dash-socket-lid', hinge, more.has(geo, 'molding'))
    geo = Geo()
    slab(geo, BLACK, rect(48.4, 81.6, -12.6, 12.6, 3), 4, here, [rect(66, 78, -2.8, 2.8, 0.5), [Vector(p) for p in circle(56, 0, 2.6, 14)]])
    prism(geo, BLACK, here, 49, 81, -12, 12, -26, 0.5, 1)
    prism(geo, INK, here, 66.8, 77.2, -1.6, 0, 0.5, 3, 0.2)
    text(geo, here @ Matrix.Translation((72, 7, 4)), 'USB', 4)
    text(geo, here @ Matrix.Translation((56, 7, 4)), 'AUX', 4)
    more.plug(geo, here @ Vector((65, 0, -26)), here.to_3x3() @ Vector((0, 0, -1)), Vector((0, 0, 1)), 18, 10, 16, 'plastic-white', 5)
    node('dash-usb-socket', ROOT, here @ Vector((65, 0, 0)), more.has(geo, 'molding'), out=[-0.03, -0.06, -0.28])


def handle(geo, place, wide, high, mat=BLACK):
    """A glove box's pull: a dark recess, with a flap that one lifts."""
    more.body(geo, mat, place @ Matrix.Translation((0, high * 0.08, 0)), fillet([(-wide / 2 + 1, -high * 0.22), (wide / 2 - 1, -high * 0.22), (wide / 2 - 1, high * 0.42), (-wide / 2 + 1, high * 0.42)], 5), -9, 0.5, 2.5, draft=3)


UPPER = [(-218, 1053), (-586, 1053), (-592, 960), (-611, 868), (-148, 868), (-160, 912), (-178, 960), (-196, 1006)]


def upper_box():
    pivot = (0, 1000, 775)
    # The lid, with its inner shell, and two curved arms that lead back to the pivot.
    outline = UPPER
    geo = Geo()
    hole = [(-227, 948), (-299, 948), (-304, 892), (-229, 892)]
    panel(geo, FACE, SOFT, outline, [([(-222, 952), (-303, 952), (-308, 888), (-225, 888)], 2, 3), (hole, 16, 6, 7)], (), 3, 5, part=SEAM, corner=12, clips=4, letters='>PP<')
    at = FACE.on(-263, 926, 0, part=SEAM)
    handle(geo, at, 70, 44)
    panel(geo, FACE, BLACK, [(-240, 1040), (-570, 1040), (-578, 885), (-215, 885)], (), (), 2.5, 2, sunk=17, part=SEAM, corner=14)
    for x in (-255, -550):
        arm = [C(x, y, z) for y, z in ((1000, 775), (1022, 772), (1036, 745), (1030, 700), (1006, 672))]
        for a in (C(-5, 0, 0), C(5, 0, 0)):
            pass
        path = more.along(arm, 8)
        loft(geo, BLACK, [[p + s * u + w * t for u, t in ((-3, -8), (3, -8), (3, 8), (-3, 8))] for p, s, w, *_ in path])
        lathe(geo, BLACK, [(9, -5), (9, 5), (0.1, 5)], more.facing(C(x, *pivot[1:]), C(1, 0, 0)), 20)
    node('glove-lid-upper', ROOT, C(-400, *pivot[1:]), out=[-0.05, 0.12, -0.36])
    node('look-glove-lid-upper', 'glove-lid-upper', C(-400, *pivot[1:]), more.has(geo))
    # The bucket, with a floor that slopes to the front, and the frame that screws it into the dashboard.
    geo = Geo()
    ring = lambda z, y0, y1, x0, x1, tilt=0, r=16: [(p.x, p.y, z + tilt * (p.y - y0)) for p in rect(x0, x1, y0, y1, r, 4)]
    size(1, 'guessed', 'depth of the upper glove box: what the beam and the airbag leave')
    tray(geo, BLACK, [ring(657, 885, 1030, -574, -226, 0.24), ring(690, 884, 1034, -572, -228, 0.2), ring(775, 890, 1008, -566, -234)], 2.5)
    for x in (-250, -555):
        for y in (905, 1000):
            more.boss(geo, BLACK, more.facing(C(x - 22 * (1 if x < -400 else -1) * 0, y, 777), C(0, 0, 1)), 0, 0, 8, 4)
    more.ribs(geo, BLACK, more.facing(C(-400, 883, 730), C(0, -1, 0), C(1, 0, 0)), -150, 150, -30, 30, 5, 7, 2)
    more.raised(geo, BLACK, more.facing(C(-400, 950, 777), C(0, 0, 1)), '>ABS<  LHD', 9)
    for x in (-300, -500):
        more.clip(geo, BLACK, more.facing(C(x, 1036, 690), C(0, 1, 0)))
    node('glove-box-upper', ROOT, C(-400, 950, 710), more.has(geo, 'molding'), out=[-0.05, 0.1, -0.22])
    for k, x in enumerate((-236, -564)):
        drum = lathe(Geo(), 'rubber', [(7, 0), (7, 9), (5, 11), (0.1, 11)], more.facing(C(x, 894, 640), C(0, 0.2, -1)), 20)
        node(f'glove-cushion-upper-{k + 1}', ROOT, C(x, 894, 640), drum, out=[-0.05, 0.1, -0.27])


def lower_box():
    """The door carries its bucket and turns around two lugs at its lower edge. In the bucket's front wall is a lid: the way to the cabin filter."""
    pivot = (-385, 652, 716)
    outline = [(-186, 850), (-608, 850), (-606, 760), (-600, 655), (-172, 655), (-180, 760)]
    geo = Geo()
    recess = [(-255, 812), (-346, 812), (-349, 770), (-252, 770)]
    panel(geo, FACE, GRAIN, outline, [(recess, 15, 6, 7)], (), 3, 4, part=SEAM, corner=10, clips=0, letters='>PP<')
    handle(geo, FACE.on(-300, 796, 0, part=SEAM), 86, 40)
    box_at(geo, BLACK, (-590, -200), (668, 672), (712, 720))
    # The bucket: its front wall (toward the engine) has the opening for the lid.
    x0, x1, front = -560, -215, 838
    def wall(points, wide=2.6):
        slab(geo, BLACK, *points)
    cheek = [(672, 700), (840, 632), (846, 700), (842, front), (700, front)]
    for x in (x0, x1):
        slab(geo, BLACK, [(z, y) for y, z in cheek], 2.6, frame(C(x + 1.3, 0, 0), C(0, 0, 1), C(0, 1, 0)))
    slab(geo, BLACK, [(x0, 700), (x1, 700), (x1, front), (x0, front)], 2.6, frame(C(0, 700, 0), C(1, 0, 0), C(0, 0, 1)))
    loft(geo, BLACK, [[C(x, y, z) for y, z in ((672, 698), (702, 760), (699, 760), (669, 700))] for x in (x0, x1)])
    lid = rect(-456, -204, 744, 806, 6)
    lid = rect(-462, -232, 738, 812, 6)
    slab(geo, BLACK, rect(x0, x1, 700, 842, 6), 2.6, frame(C(0, 0, front), C(1, 0, 0), C(0, 1, 0)) @ Matrix.Translation((0, 0, -1.3)), [lid])
    more.ribs(geo, BLACK, more.facing(C(-385, 699, 770), C(0, -1, 0), C(1, 0, 0)), -160, 160, -50, 50, 5, 9, 3)
    for x in (-262, -508):
        for d in (-14, 14):
            loft(geo, BLACK, [[C(x + d + q, y, z) for y, z in ((672, 706), (672, 728), (646, 724), (646, 708))] for q in (-4, 4)])
            lathe(geo, BLACK, [(10, -4), (10, 4), (0.1, 4)], more.facing(C(x + d, *pivot[1:]), C(1, 0, 0)), 20)
    more.has(geo)
    node('glove-door-lower', ROOT, C(*pivot), out=[-0.05, -0.12, -0.3])
    node('look-glove-door-lower', 'glove-door-lower', C(*pivot), geo)
    geo = Geo()
    here = frame(C(0, 0, front - 4), C(-1, 0, 0), C(0, 1, 0))
    more.molded(geo, more.facing(C(-347, 775, front - 3), C(0, 0, -1)), rect(-113, 113, -35, 35, 5), 0, 7, BLACK, 2, 2, 2.5, 4, (0, 0), 1, '>PP<', 2)
    # The bowed grip along its lower edge.
    tube(geo, BLACK, [C(-347 + x, 742 - 9 * (1 - (x / 55) ** 2), front - 12) for x in np.linspace(-55, 55, 13)], 3.5, 6, 10)
    node('glove-filter-lid', 'glove-door-lower', C(-347, 740, front - 3), more.has(geo), out=[0, 0.02, -0.2])
    for k, x in enumerate((-212, -563)):
        geo = Geo()
        lathe(geo, 'rubber', [(8, 0), (8, 6), (6, 9), (3, 9), (3, 14), (4.4, 16), (0.1, 18)], more.facing(C(x, 826, 700), C(1 if k == 0 else -1, 0, 0)), 20)
        node(f'glove-stopper-{k + 1}', 'glove-door-lower', C(x, 826, 700), geo, out=[0.05 * (1 if k == 0 else -1), 0.02, 0])
    # The damper on its right: a small cylinder with a string.
    geo = Geo()
    here = more.facing(C(-572, 742, 745), C(0, 0.25, 1), C(1, 0, 0))
    lathe(geo, BLACK, [(8.5, 0), (9, 2), (9, 60), (8, 62), (0.1, 62)], here, 24)
    lathe(geo, 'steel-zinc-plated', [(2, -26), (2, 0), (0.1, 0)], here, 12)
    more.tab_ = None
    prism(geo, BLACK, here, -12, 12, -10, -8, 6, 56, 1)
    more.clip(geo, BLACK, here @ Matrix.Translation((0, -10, 30)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    node('glove-damper', ROOT, C(-572, 742, 745), more.has(geo, 'molding', 'machined'), out=[-0.12, 0, -0.05])


def driver_side():
    # Around the column: the upper panel with its arch, the insert beside the stack, then the switch panel, and the knee airbag below.
    column = lambda grow=0: [(448 + grow, 846), (448 + grow, 930), (430 + grow * 0.7, 960 + grow), (300 - grow * 0.7, 960 + grow), (282 - grow, 930), (282 - grow, 846)]
    outline = [(585, 1053), (218, 1053), (203, 1026), (187, 990), (157, 905), (140, 852), *column()[::-1], (596, 846), (594, 960)]
    geo = panel(Geo(), FACE, SOFT, outline, (), (), 3, 5, part=SEAM, corner=12, clips=8, letters='>PP<', grid=12)
    # Behind the arch a dark wall closes the hollow around the column, as one sees behind the wheel in Toyota UK's photo. Its shape is by eye.
    round_ = [(374 + 46 * math.cos(t), 890 + 60 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
    panel(geo, FACE, BLACK, column(9), (), [round_], 2.5, 1, sunk=30, part=SEAM, corner=10)
    node('dash-driver-panel', ROOT, C(400, 1000, 700), more.has(geo), out=[0.05, 0.05, -0.22])
    geo = Geo()
    arch = [(470, 1010), (440, 1032), (366, 1038), (290, 1032), (262, 1010), (268, 1002), (300, 1020), (366, 1026), (432, 1020), (464, 1002)]
    panel(geo, FACE, BLACK, arch, (), (), 3, 1, sunk=5.5, part=SEAM, corner=5, clips=3, letters='>PP<')
    node('dash-driver-spacer', ROOT, C(366, 1020, 705), more.has(geo), out=[0.05, 0.06, -0.14])
    # Down to the cover above the feet, so that one doesn't look in at the beam's legs.
    outline = [(618, 842), (452, 842), (456, 780), (468, 706), (470, 622), (640, 622), (640, 700), (622, 770)]
    holes = [loop_rect(476 + 28 * k, 500 + 28 * k, 796, 824, 3) for k in range(4)]
    geo = panel(Geo(), FACE, GRAIN, outline, [(loop_rect(470, 590, 790, 830, 5), 2.5, 3)], holes, 3, 3, part=SEAM, corner=9, clips=6, letters='>PP<')
    node('dash-driver-low-panel', ROOT, C(535, 770, 700), more.has(geo), out=[0.08, -0.05, -0.22])
    for k, label in enumerate(('AUTO', 'LKA', None, None)):
        at = FACE.on(488 + 28 * k, 810, -2.5, part=SEAM)
        geo = button(Geo(), at, 23, 27, 2, label=label, tall=5)
        prism(geo, 'plastic-gray', at, -10, 10, -12, 12, -26, -2, 1)
        if label:
            more.plug(geo, at @ Vector((0, 0, -26)), at.to_3x3() @ Vector((0, 0, -1)), at.to_3x3() @ Vector((0, 1, 0)), 12, 9, 14, 'plastic-white', 4)
        more.raised(geo, 'plastic-gray', at @ Matrix.Translation((0, 12.1, -14)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'), '>PBT<', 3)
        node(f'dash-driver-{"switch" if label else "blank"}-{k % 2 + 1}', ROOT, at.translation, more.has(geo, 'molding'), out=[0.08, -0.05, -0.28])
    outline = [(446, 840), (140, 840), (136, 780), (148, 700), (152, 622), (464, 622), (462, 700), (450, 780)]
    geo = panel(Geo(), FACE, GRAIN, outline, [([(420, 796), (172, 796), (164, 712), (440, 712)], -3, 10, 14)], [[(x, 824), (x - 2.4, 824), (x - 2.4, 806), (x, 806)] for x in range(162, 186, 5)], 3.5, 4, part=SEAM, corner=14, clips=4, letters='>TPO<')
    # A flat steel can behind it, open toward the knees: the gas generator lies along its upper edge, and the bag below that.
    here = more.facing(C(296, 752, 734), C(0, -0.1, -1), C(-1, 0, 0))
    airbags.can(rect(-120, 120, -40, 40, 6), -16, 14, here, 1.2, 10, [(-126, 0), (126, 0)], geo=geo)
    more.label(geo, here @ Matrix.Translation((40, 0, -16.2)) @ Matrix.Rotation(math.pi, 4, 'Y'), 'unread-warning')
    node('knee-airbag', ROOT, C(306, 766, 710), more.has(geo), out=[0, -0.05, -0.26])
    node('knee-airbag-bag', 'knee-airbag', C(296, 740, 734), airbags.folded(rect(-112, 112, -37, 8, 5), -14, 13, here, 4.5))
    geo = airbags.tube_generator(13, 190, here @ Matrix.Translation((-110, 24, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'), 2.5)
    more.plug(geo, here @ Vector((82, 24, 0)), here.to_3x3() @ Vector((1, 0, 0)), here.to_3x3() @ Vector((0, 0, 1)), 14, 10, 14, 'plastic-yellow', 2)
    node('knee-airbag-inflator', 'knee-airbag', C(296, 776, 734), geo)
    # What closes the driver's end strip below the vent, where cars with a head-up display have its switches.
    face = [(617, 923), (704, 923), (709, 897), (621, 893)]
    geo = panel(Geo(), FACE, GRAIN, face, (), (), 2.5, 1.5, part=SEAM, corner=3, clips=2, letters='>ABS<')
    prism(geo, BLACK, FACE.on(667, 908, -4, part=SEAM), -40, 40, -10, 10, -26, 0, 1)
    node('dash-hole-cover', ROOT, C(667, 908, 670), geo, out=[0.03, 0, -0.3])


def ends():
    for s, side in ((1, 'left'), (-1, 'right')):
        line = [(1034, 748), (1010, 752), (940, 784), (820, 866), (740, 846), (640, 830), (614, 800), (660, 752), (740, 716), (846, 688), (946, 700), (1012, 724)]
        geo = Geo()
        outline = fillet([(z, y) for y, z in line], 10)
        place = frame(C(s * 690.4, 0, 0), C(0, 0, 1), C(0, 1, 0)) if s < 0 else frame(C(s * 690.4, 0, 0), C(0, 0, 1), C(0, 1, 0))
        place = place @ Matrix.Translation((0, 0, -1.3))
        slab(geo, GRAIN, outline, 2.6, place, bevel=1)
        flip = frame(C(s * 690, 0, 0), C(0, 0, 1), C(0, 1, 0))
        inward = more.facing(C(s * 690, 900, 850), C(-s, 0, 0))
        for y, z in ((1010, 738), (900, 780), (700, 780), (930, 800)):
            more.clip(geo, BLACK, more.facing(C(s * 690, y, z), C(-s, 0, 0)))
        more.raised(geo, BLACK, more.facing(C(s * 690, 900, 860), C(-s, 0, 0)), '>PP<', 8)
        node(f'dash-end-cover-{side}', ROOT, C(s * 692, 900, 850), more.has(geo, 'molding'), out=[s * 0.2, 0, 0])
    # The covers above the feet: felt on a molded frame, with vents for the feet.
    for name, x0, x1, drop in (('driver', 178, 642, 0.0), ('passenger', -655, -176, 0.52)):  # the fan's motor hangs above the passenger's, so that slopes down to the front
        geo = Geo()
        y, holes = 621, [rect(p - 32, p + 32, 880, 930, 8) for p in ((x0 + x1) / 2 - 80, (x0 + x1) / 2 + 60)]
        mat = GRAIN
        low = lambda z: y - (z - 770) * drop
        k = math.hypot(1, drop)
        place = frame(C(0, low(0), 0), C(1, 0, 0), C(0, -drop, 1))
        holes = [[Vector((p.x, p.y * k)) for p in h] for h in holes]
        outline = fillet([(x0, 757), (x1, 757), (x1 - 10, 960), (x0 + 30, 985)], 16)
        outline = [Vector((p.x, p.y * k)) for p in outline]
        slab(geo, mat, outline, 3, place, holes)
        more.ribs(geo, BLACK, more.facing(C((x0 + x1) / 2, low(815) + 2, 815), C(0, 1, drop), C(1, 0, 0)), -(x1 - x0) / 2 + 30, (x1 - x0) / 2 - 30, -30, 30, 8, 9, 2)
        for x in (x0 + 40, x1 - 40):
            more.clip(geo, BLACK, more.facing(C(x, low(780) + 2, 780), C(0, 1, drop)))
        more.raised(geo, BLACK, more.facing(C((x0 + x1) / 2, low(952) + 3, 952), C(0, 1, drop)), '>PP<', 8)
        node(f'dash-under-cover-{name}', ROOT, C((x0 + x1) / 2, y, 860), more.has(geo, 'molding'), out=[0, -0.18, -0.1])


BEAM = (955, 812)


def beam():
    """The steel tube from pillar to pillar that carries it all, thicker on the driver's side, with its brackets welded on."""
    geo = Geo()
    y, z = BEAM
    pipe = lambda a, b, r: lathe(geo, STEEL, [(r, 0), (r, b - a), (r - 2.5, b - a), (r - 2.5, 0)], more.facing(C(a, y, z), C(1, 0, 0), C(0, 0, 1)), 36)
    pipe(-668, 150, 23)
    pipe(140, 668, 27)
    lathe(geo, STEEL, [(23, 0), (27, 12)], more.facing(C(136, y, z), C(1, 0, 0)), 36)
    for s in (1, -1):
        # The ends reach forward, past the door's opening, to the pillar in front of it.
        for q in (-34, 34):
            loft(geo, STEEL, [[C(s * x, y + q + a, zz + b) for a, b in ((-2, -16), (2, -16), (2, 16), (-2, 16))] for x, zz in ((640, z), (664, z + 30), (676, z + 90), (682, z + 118))])
        slab(geo, STEEL, rect(-40, 40, -30, 30, 8), 3, more.facing(C(s * 650, y, z), C(s, 0, 0), C(0, 0, 1)))
        here = more.facing(C(s * 686, y, 940), C(s, 0, 0), C(0, 0, 1))
        pressed(geo, STEEL, fillet([(-48, -52), (48, -52), (56, 0), (48, 52), (-48, 52)], 14), here, beads=[pick((-28, -36), (28, -36), 10)], seats=[pick(-30, 30, 8), pick(30, 30, 8), pick(20, -14, 8)], thick=2)
    # The column hangs from two ears, and the airbag, the heater, and the boxes from tabs.
    for x in (318, 422):
        slab(geo, STEEL, fillet([(-24, -4), (24, -4), (16, -58), (-16, -58)], 6), 3, frame(C(x, y - 20, z), C(0, 0, 1), C(0, 1, 0)))
    for x in (-520, -300, -110, 60, 200, 560):
        here = more.facing(C(x, y - 24, z), C(0, 0, -1), C(1, 0, 0))
        slab(geo, STEEL, fillet([(-20, -30), (20, -30), (20, 14), (-20, 14)], 5), 2, here @ Matrix.Translation((0, 0, 20)), [circle(0, -18, 4.5, 14)])
    for x in (-520, -300, 318, 422, 560):
        more.weld(geo, [C(x - 14, y - 24, z - 14), C(x, y - 25, z - 13), C(x + 14, y - 24, z - 14)], C(0, -0.7, -0.7), 4, STEEL)
    more.spot_welds(geo, more.spot_line(C(-90, y, z - 23.2), C(90, y, z - 23.2)), C(0, 0, -1))
    node('dash-beam', ROOT, C(0, y, z), more.has(geo, 'flange', 'casting'), out=[0, 0.1, 0.3])
    bolts('dash-beam-bolt', ROOT, [(688, y + dy, 940 + dz) for dy, dz in ((-20, 30), (30, 20), (-44, -20))], (1, 0, 0))
    bolts('dash-beam-bolt-right', ROOT, [(-688, y + dy, 940 + dz) for dy, dz in ((-20, 30), (30, 20), (-44, -20))], (-1, 0, 0))
    # Two legs beside the heater box, down to the tunnel, with a strut between them.
    for name, x in (('driver', 172), ('passenger', -172)):
        geo = Geo()
        s = 1 if x > 0 else -1
        line = [(y - 24, z), (820, z + 6), (640, z + 2), (520, z - 10), (446, z - 14)]
        loft(geo, STEEL, [[C(x + a, yy, zz + b) for a, b in ((-1, -20), (12 * s, -20), (12 * s, -17.8), (1.2, -17.8), (1.2, 17.8), (12 * s, 17.8), (12 * s, 20), (-1, 20))] for yy, zz in line])
        slab(geo, STEEL, rect(-26, 26, -26, 26, 6), 2.2, frame(C(x + 14 * s, 440, z - 14), C(1, 0, 0), C(0, 0, 1)), [circle(6 * s, 0, 5, 16)])
        more.spot_welds(geo, [C(x + 1.5, yy, z + 2) for yy in (600, 700, 800)], C(1, 0, 0))
        node(f'dash-leg-{name}', ROOT, C(x, 680, z), more.has(geo, 'pressing', 'flange'), out=[s * 0.15, -0.1, -0.05])
    geo = Geo()
    pressed(geo, STEEL, fillet([(-168, -18), (168, -18), (168, 18), (-168, 18)], 6), more.facing(C(0, 610, 794), C(0, 0, -1), C(1, 0, 0)), beads=[pick((-130, 0), (130, 0), 14, 4)], seats=[pick(-152, 0, 6), pick(152, 0, 6)], flange=5)
    node('dash-leg-strut', ROOT, C(0, 610, 794), more.has(geo), out=[0, -0.12, -0.16])
    for s, side in ((1, 'left'), (-1, 'right')):
        geo = pressed(Geo(), STEEL, fillet([(-22, -44), (22, -44), (30, 40), (-14, 46)], 7), more.facing(C(s * 676, 1022, 1000), C(-s, 0, 0), C(0, 0, 1)), beads=[pick((-2, -24), (4, 20), 9)], seats=[pick(0, -34, 6), pick(10, 34, 6)], flange=0)
        node(f'dash-stay-{side}', ROOT, C(s * 676, 1022, 1000), more.has(geo), out=[s * 0.1, 0.12, 0])
    geo = Geo()
    loft(geo, STEEL, [[C(60 + a, yy, zz + b) for a, b in ((-18, -1), (18, -1), (18, 9), (15.8, 9), (15.8, 1.2), (-15.8, 1.2), (-15.8, 9), (-18, 9))] for yy, zz in ((y + 20, z + 14), (980, 900), (1000, 1010), (1006, 1100))])
    more.spot_welds(geo, [C(60, 1001, 1010)], C(0, 1, 0))
    node('dash-brace-cowl', ROOT, C(60, 990, 950), more.has(geo, 'pressing'), out=[0, 0.16, 0.12])


def feet():
    """The brackets at the legs' lower ends, bolted to the tunnel's side."""
    for s, side in ((1, 'driver'), (-1, 'passenger')):
        geo = Geo()
        pressed(geo, STEEL, fillet([(-19, -8), (19, -8), (19, 84), (6, 96), (-6, 96), (-19, 84)], 6), more.facing(C(s * 186, 450, 768), C(0, 0, -1), C(-1, 0, 0)), beads=[pick((0, 22), (0, 66))], holes=[], thick=2)
        more.bolt(geo, C(s * 186, 450 + 78, 766), C(0, 0, -1), 8)
        node(f'dash-leg-foot-{side}', ROOT, C(s * 186, 480, 768), more.has(geo, 'pressing', 'beads', 'bolt'), out=[s * 0.05, -0.05, 0.1])


def passenger_airbag():
    """In front of the upper box, under the pad: a steel can on two feet, with the folded bag above its round gas generator."""
    here = more.facing(C(-400, 1000, 905), C(0, 1, 0), C(1, 0, 0))
    room = fillet([(-140, -62), (140, -62), (140, 62), (-140, 62)], 10)
    geo = airbags.can(room, -44, 28, here, 1.5, 10, [(-146, -40), (146, -40), (146, 40), (-146, 40)])
    more.label(geo, here @ Matrix.Translation((90, 0, -44.2)) @ Matrix.Rotation(math.pi, 4, 'Y'), 'unread-warning', 66)
    # The feet that carry it on the dashboard's beam.
    for s in (-1, 1):
        slab(geo, STEEL, fillet([(-20, -30), (20, -30), (20, 30), (-20, 30)], 5), 2, here @ Matrix.Translation((s * 100, -63.5, -20)) @ Matrix.Rotation(math.pi / 2, 4, 'X'), [circle(0, -18, 4, 12)])
    node('passenger-airbag', ROOT, C(-400, 1000, 905), more.has(geo), out=[-0.05, 0.2, 0.1])
    # 120 l or so take 2.3 m² of cloth.
    node('passenger-airbag-bag', 'passenger-airbag', C(-400, 1014, 905), airbags.folded(airbags.inward(room, 4), 0, 27, here, 4.5))
    geo = airbags.generator(46, -56, -4, here, 2.5, 7)
    more.plug(geo, here @ Vector((0, 0, -56)), here.to_3x3() @ Vector((0, 0, -1)), here.to_3x3() @ Vector((0, 1, 0)), 20, 14, 16, 'plastic-yellow', 2)
    node('passenger-airbag-inflator', 'passenger-airbag', C(-400, 970, 905), geo)


def lower_frame():
    """The molded frame that all panels clip and screw into: a rail under the pad, posts beside the stack, and a rail above the feet."""
    geo = Geo()
    def rail(points, wide, high):
        path = more.along([C(*p) for p in points], 30)
        loft(geo, BLACK, [[p + s * a + w * b for a, b in ((-wide, -high), (wide, -high), (wide, high), (-wide, high))] for p, s, w, *_ in path])
    # The ducts to the vents pass between its posts: center x -178 to 106, sides |x| 600 to 690.
    for a, b in ((-222, -590), (222, 590)):
        rail([(a, 1041, 796), ((a + b) / 2, 1041, 796), (b, 1041, 796)], 7, 8)
    for x, z in ((-196, 762), (-590, 760), (460, 768), (590, 760)):
        rail([(x, 1034, 790), (x, 900, z), (x, 760, z + 8), (x, 640, z + 30)], 7, 6)
    rail([(188, 1034, 790), (194, 900, 774), (194, 800, 770), (170, 700, 772), (166, 646, 776)], 6, 7)
    for a, b in ((-168, -640), (150, 640)):
        rail([(a, 642, 774), ((a + b) / 2, 638, 772), (b, 642, 784)], 9, 7)
    for x, y, z in ((-590, 880, 755), (-590, 720, 768), (590, 880, 760), (590, 720, 768), (170, 700, 770), (-196, 700, 768)):
        more.boss(geo, BLACK, more.facing(C(x, y, z - 6), C(0, 0, -1)), 0, 0, 10, 5, gussets=4)
    # The stack's cheeks.
    for x_high, x_low, s in ((214, 134, 1), (-212, -130, -1)):
        rows = []
        for y, z in STACK[1:-1]:
            t = (y - 829) / (1076 - 829)
            x = x_low + (x_high - x_low) * t
            rows.append([C(x + d, y - 1, zz) for d, zz in ((0, z + 5), (0, 756), (-2.5 * s, 756), (-2.5 * s, z + 5))])
        loft(geo, GRAIN, rows)
    # Under the stack.
    loft(geo, GRAIN, [[C(x, y, z) for y, z in ((826, 514), (800, 520), (794, 536), (794, 742), (797, 742), (797, 540), (803, 526), (828, 520))] for x in np.linspace(130, -127, 8)])
    panel(geo, FACE, GRAIN, [(-138, 862), (-182, 862), (-176, 760), (-168, 655), (-128, 655), (-131, 760)], (), (), 3, 3, part=SEAM, corner=5)
    more.raised(geo, BLACK, more.facing(C(-400, 646, 772), C(0, 1, 0)), '>PP-GF20<', 9)
    node('dash-lower-frame', ROOT, C(0, 800, 760), more.has(geo, 'molding'), out=[0, -0.02, 0.12])


def build():
    begin((0, 0, 0))
    node(ROOT)
    for part in (beam, lower_frame, feet, pad, meter, center_vents, cup_holder, switch_panel, shifter, radio, climate_panel, low_center, upper_box, lower_box, driver_side, ends, passenger_airbag):
        part()
    for s, side in ((1, 'left'), (-1, 'right')):
        side_vent(s, side)


if __name__ == '__main__':
    build()
    finish(os.path.join(FOLDER, 'dashboard.glb'))
