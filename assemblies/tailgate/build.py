"""
Builds the insides of the tailgate with Blender: inner frame, hinges, gas struts, lock, seal, rubber stops, and lining. Run by
blender/make.sh.

As in assemblies/doors, everything hangs on the outer skin and its lines (assemblies/body/shape.py), and what only photos know comes from
assemblies/doors/fit/places.json. The struts' published lengths say how far the tailgate opens: motion.json has that and all curves.
Places are [left, up, front] in mm from the ground midway between the axles.
"""
import importlib.util
import json
import math
import os
import sys

import numpy as np

sys.dont_write_bytecode = True
FOLDER = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('doors_build', os.path.join(FOLDER, '../doors/build.py'))
doors = importlib.util.module_from_spec(spec)
spec.loader.exec_module(doors)
from kit import *  # noqa: E402, F403
from kit import aimed, frame as frame_  # noqa: E402
from shape import *  # noqa: E402, F403
from relief import Relief, Step, calm, clean, relief  # noqa: E402
from skin import Both, car, even, moved, rounded  # noqa: E402

SEEN, PAINT, ZINC, BLACK, GRAIN, STEEL, V = doors.SEEN, doors.PAINT, doors.ZINC, doors.BLACK, doors.GRAIN, doors.STEEL, doors.V
bar, shift, turn = doors.bar, doors.shift, doors.turn
# What presses on another part, or is bolted to it.
MEANT = [('tailgate-stop-lower', 'tailgate-seal'), ('tailgate-hinge', 'tailgate-hinge'), ('tailgate-hinge', 'tailgate-inner-frame'), ('tailgate-inner-frame', 'tailgate-stop'), ('tailgate-inner-frame', 'tailgate-weight'), ('tailgate-inner-frame', 'tailgate-strut-stud'), ('look-tailgate-strut', 'tailgate-strut-stud'), ('look-tailgate-strut-rod', 'tailgate-strut-bracket'), ('look-tailgate-strut-left', 'look-tailgate-strut-rod-left'), ('look-tailgate-strut-right', 'look-tailgate-strut-rod-right'), ('tailgate-lock', 'look-tailgate-lock'), ('tailgate-lock', 'tailgate-striker'), ('look-tailgate-opener', 'tailgate-garnish'), ('tailgate-seal', 'tailgate-inner-frame'), ('tailgate-seal', 'tailgate-lining'), ('tailgate-seal', 'tailgate-sill-plate'), ('tailgate-striker', 'tailgate-sill-plate'), ('tailgate-lining-lid', 'tailgate-lining'), ('tailgate-inner-frame', 'tailgate-sill-plate'), ('tailgate-garnish-side', 'tailgate-inner-frame'), ('tailgate-garnish-side', 'rear-window'), ('tailgate-seal', 'tailgate-garnish')]
MOTION = {}
H = np.array(doors.HINGE['tailgate'], float)

RIM, DEEP, LINING = size((42, 84, 101), 'guessed', 'depth behind the outer skin: the inner frame at its rim and in its field, and the lining')
STRUT = size({'open': 615.5, 'stroke': 165.5, 'tube': 18.5, 'rod': 8}, 'published', 'gas strut: Stabilus, Magneti Marelli, and others')
STUD = size([593, 1020, -2101], 'measured', 'the strut’s ball on the tailgate: its hole in a photo of this very part, ± 20, at the end where the strut’s lengths fit')
FOOT_WAY = size([-46, 345, 289], 'measured', 'which way the strut goes up to its ball on the body: a photo of an open car has it 27 mm further in than the lower ball, ± 30. With 46 the strut is clear of the body all the way. Its closed length is published')
HINGE_X = size(340, 'measured', 'hinges: half their distance, the same in two photos')
LATCH = size([0, 746, -2163], 'guessed', 'where the lock holds the striker: its middle and height off a photo, ± 25')


def G(u, v, deep=0.0):
    return gate(np.array([[abs(u), v]]), -deep)[0][0] * [1 if u >= 0 else -1, 1, 1]


def outline():
    """Half of the whole tailgate, also under the spoiler, from the bottom's middle around to the top's."""
    line = sk.join([[0, 654]], on('tailgate-bottom', gate, True), on('tailgate-side', gate, True), on('taillamp-inner', gate)[2:22], on('rear-glass-side', gate)[1:], [[545, 1438], [505, 1458], [0, 1476]])
    line[np.abs(line[:, 0]) < 3, 0] = 0
    return line


def drawn_in(half, by, start, more=lambda v, u: 0.0):
    """
    Half an outline moved `by` mm into itself, but for its side on the car's middle, where both halves meet. It starts at the end near the
    height `start`.
    """
    half = even(np.asarray(half, float), 12, True)
    line = calm(moved(gate, half, by + np.reshape(more(half[:, 1], half[:, 0]) * np.ones(len(half)), (-1, 1)))[half[:, 0] > 1])
    line = np.roll(line, -int(np.argmin(np.hypot(line[:, 0], line[:, 1] - start))), 0)
    if line[1, 0] < line[0, 0]:
        line = np.roll(line[::-1], 1, 0)
    return clean(np.vstack([[0, line[0, 1]], line, [0, line[-1, 1]]]))


def inset(by, more=lambda v, u: 0.0):
    return drawn_in(outline(), by, 654, more)


WINDOW = np.array([[0, 1140], [380, 1142], [455, 1152], [500, 1180], [520, 1290], [508, 1344], [447, 1368], [0, 1370]], float)


def grown(line, by):
    return drawn_in(line, -by, line[0][1] - by)


def whole(half):
    """Both halves of a line that starts and ends in the middle."""
    half = np.asarray(half, float)
    return clean(np.vstack([half, (half * [-1, 1])[::-1][1:-1]]))


WIPER = size([[-190, 1005], [65, 1005], [65, 1122], [-190, 1122]], 'measured', 'opening in the inner frame for the rear wiper’s motor')
WIPER = np.array(WIPER, float)


def inner_frame():
    middle = np.array([[0, 806], [60, 804], [98, 830], [112, 905], [90, 948], [0, 955]], float)
    steps = [
        Step(whole(inset(10)), RIM - 8, 14, 0),
        Step(whole(inset(72, lambda v, u: 36 * gutter(v) * np.clip((u - 440) / 60, 0, 1))), DEEP - RIM, 20, 0),
        Step(whole(np.array([[0, 1005], [250, 1000], [262, 1020], [250, 1062], [0, 1068]], float)), -28, 12, 16),
        Step(np.array([[120, 990], [430, 830], [455, 860], [180, 1010]], float), -14, 10, 10),
    ]
    # Around the window it comes up to the glass.
    before, around_ = Relief(8, *steps[:2]), Step(whole(grown(WINDOW, 14)), 0, 1, 0)
    steps.insert(2, doors.Along(lambda uv: np.minimum(0, 28 + 1.6 * np.clip(-around_.far(uv), 0, None) - before(uv))))
    slot = np.array([[0, 690], [66, 690], [66, 792], [0, 792]], float)
    side_hole = SEEN['tailgate hole-left'][:, :2]
    # The opening on the right of the middle is for the wiper's motor (assemblies/rear-wiper).
    # It joins the window's: in a photo of a bare tailgate one sees through the glass's hole for the shaft.
    window = whole(grown(WINDOW, 2))
    low, right = WIPER.min(0), WIPER.max(0)[0]
    near = (window[:, 0] > low[0] - 6) & (window[:, 0] < right + 6) & (window[:, 1] < 1200)
    window = np.vstack([window[~near], [[low[0], 1138], low, [right, low[1]], [right, 1138]]])
    holes = [window, side_hole, side_hole * [-1, 1], whole(middle), whole(slot)]
    # Cut back where the outer skin's fold has its slots, and glued to it everywhere else.
    low = on('tailgate-bottom', gate)
    low = low[np.argsort(low[:, 0])]
    drains = np.array([[x * s, np.interp(x, *low.T)] for x in doors.outside.DRAINS['tailgate'] for s in (1, -1)])
    dry = lambda uv, far: np.min(np.linalg.norm(uv[:, None] - drains[None], axis=2), 1) > far
    rim = np.array(whole(inset(5)))
    rim[~dry(rim, 17), 1] += 14
    geo = relief(Geo(), Both(gate), PAINT, rim, Relief(8, *steps), 1.0, holes=holes, grid=18, corner=10, hem=5)
    line = inset(8)
    line = even(line[(line[:, 0] > 0.5) & (line[:, 1] < 780)], 9)
    for flip in (1, -1):
        way = line * [flip, 1]
        good = dry(way, 21)
        ends = np.flatnonzero(np.diff(np.r_[False, good, False].astype(int)))
        for a, b in zip(ends[::2], ends[1::2]):
            if b - a > 3:
                doors.tube(geo, 'rubber', [car(q) for q in Both(gate)(way[a:b], -9.4)[0]], 1.9, step=9, n=8)
    hem = inset(15)
    hem = even(hem[hem[:, 0] > 1], 42)
    q, n, *_ = gate(hem, -9.2)
    for flip in (1, -1):
        for one, way in zip(q, n):
            doors.more.spot_welds(geo, [car(one * [flip, 1, 1])], car(-way * [flip, 1, 1]), 1.0, PAINT)
    doors.more.has(geo, 'pressing', 'beads', 'holes')
    node('tailgate-inner-frame', 'tailgate-insides', car(H), geo)


def hinges():
    """Painted with the body, as hinges that are bolted on before the paint are."""
    for hand, s in (('left', 1), ('right', -1)):
        # x to the rear, y up, z to the left.
        f = doors.upright([s * HINGE_X, *H[1:]])
        at_ = f.translation.copy()
        geo = lathe(Geo(), PAINT, [(6, -24), (6.5, -23.5), (6.5, 23.5), (6, 24)], f, 20)
        bar(geo, PAINT, f, (2, 14), (-17, -5), (-24, 24), 1)
        # Its plate lies on the inner frame's upper edge.
        x, y = -(G(HINGE_X, 1466, 12) - H)[2], (G(HINGE_X, 1466, 12) - H)[1]
        loft(geo, PAINT, [[f @ Vector((a, b + t, z)) for t, z in ((0, -40), (0, 40), (4, 40), (4, -40))] for a, b in ((10, -20), (x - 26, y + 3), (x + 6, y - 1))])
        for z in (-30, 30):
            bolt(geo, f @ Vector((x, y - 1, z)), f.to_3x3() @ Vector((0, -1, 0)))
        node(f'tailgate-hinge-gate-half-{hand}', 'tailgate-insides', at_, geo)
        geo = Geo()
        for z in (-38, 26):
            lathe(geo, PAINT, [(6, z), (6.5, z + 0.5), (6.5, z + 11.5), (6, z + 12)], f, 20)
            bar(geo, PAINT, f, (-3, 7), (-46, 0), (z, z + 12), 1)
        lathe(geo, STEEL, [(4, -42), (4, 40), (6, 40), (6, 43)], f, 14)
        # It stands on the rear slope of the gutter under the roof's end, below and behind the way of the spoiler's front edge, which dips in there.
        slope, out = np.array([-0.69, -0.72]), np.array([-0.72, 0.69])
        mid = np.array([1.0, -49.0]) + out * 3
        loft(geo, PAINT, [[f @ Vector((*(mid + slope * a + out * t), z)) for t, z in ((0, -54), (0, 54), (4, 54), (4, -54))] for a in (-17, 17)])
        for z in (-14, 14):
            bolt(geo, f @ Vector((*(mid + slope * 3 + out * 4), z)), f.to_3x3() @ Vector((*out, 0)))
        node(f'tailgate-hinge-body-half-{hand}', 'tailgate-on-body', at_, geo)


def struts():
    long_ = STRUT['open'] - STRUT['stroke']
    top, way = np.array(STUD, float), np.array(FOOT_WAY, float)
    foot = top + way / np.linalg.norm(way) * long_
    b, g = (foot - H)[1:], (top - H)[1:]

    def seen(deg):
        """The way from the ball on the tailgate to the one on the body, as the tailgate sees it, in (up, front)."""
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        return np.array([b[0] * c + b[1] * s, b[1] * c - b[0] * s]) - g

    # The ball on the body stands further in than the other one, so the strut leans, and less so the longer it gets.
    lean = abs(foot[0] - top[0])
    flat = lambda t: float(np.linalg.norm(seen(t)))
    far = lambda t: math.hypot(flat(t), lean)
    tip = lambda t: math.degrees(math.atan2(lean, flat(t)))
    low, high = 10.0, 100.0
    for _ in range(50):
        mid = (low + high) / 2
        low, high = (mid, high) if far(mid) < STRUT['open'] else (low, mid)
    if far(4) < long_ - 1:
        print('The strut would have to get shorter than it can: the hinge or its ends are wrong')
    angle = lambda t: math.degrees(math.atan2(*seen(t)[::-1]))
    steps = np.linspace(0, round(low, 1), 13)
    MOTION.update({
        'opens': round(low, 1),
        'tube': [[round(float(t), 2), round((angle(t) - angle(0) + 180) % 360 - 180, 3)] for t in steps],
        'lean': [[round(float(t), 2), round(tip(t) - tip(0), 3)] for t in steps],
        'rod': [[round(float(t), 2), round(max(0, min(far(t) - long_, STRUT['stroke'])), 2)] for t in steps],
    })
    for hand, s in (('left', 1), ('right', -1)):
        a, c, out = car(top * [s, 1, 1]), car(foot * [s, 1, 1]), car([s, 0, 0])
        run = (c - a).normalized()
        # z along the strut, from the tailgate's ball to the body's.
        across = (out - run * out.dot(run)).normalized()
        along = frame_(a, across, run.cross(across))
        r = STRUT['tube'] / 2
        geo = lathe(Geo(), 'paint-black', [(6, 14), (r - 1, 24), (r, 26), (r, long_ - 62), (r - 1.5, long_ - 58), (4.6, long_ - 57)], along, 28)
        lathe(geo, BLACK, [(4, -10), (9, -7), (9.5, 0), (9, 8), (7, 22), (6, 26)], along, 20)
        node(f'tailgate-strut-{hand}', 'tailgate-insides', a)
        upright = (run - out * run.dot(out)).normalized()
        node(f'mount-tailgate-strut-lean-{hand}', f'tailgate-strut-{hand}', a, aim=out.cross(upright))
        node(f'tailgate-strut-lean-{hand}', f'mount-tailgate-strut-lean-{hand}', a)
        node(f'look-tailgate-strut-{hand}', f'tailgate-strut-lean-{hand}', a, mesh=mesh_of(f'tailgate-strut-{hand}', geo, a, aimed[f'tailgate-strut-lean-{hand}']))
        geo = lathe(Geo(), 'chrome', [(3.6, 40), (STRUT['rod'] / 2, 41), (STRUT['rod'] / 2, long_ - 14)], along, 20)
        lathe(geo, BLACK, [(5, long_ - 26), (7, long_ - 22), (9, long_ - 8), (9.5, long_), (9, long_ + 7), (4, long_ + 10)], along, 20)
        rod = f'tailgate-strut-rod-{hand}'
        node(f'mount-{rod}', f'tailgate-strut-lean-{hand}', c, aim=run)
        node(rod, f'mount-{rod}', c)
        node(f'look-{rod}', rod, c, mesh=mesh_of(rod, geo, c, aimed[rod]))
        # Ball studs: one in the tailgate, one on a bracket of the body, both along the car's width.
        side_ = frame_(a, run, out.cross(run))
        ball = [(2, -5), (4.4, -3), (5, 0), (4.4, 3), (3.2, 5)]
        geo = lathe(Geo(), ZINC, [*ball, (3.2, 10), (8, 10), (8, 15), (4, 16), (4, 24)], turn(side_, 180, 'X'), 18)
        node(f'tailgate-strut-stud-{hand}', 'tailgate-insides', a, geo)
        side_.translation = c
        geo = lathe(Geo(), ZINC, [*ball, (3.2, 12)], turn(side_, 180, 'X'), 18)
        bar(geo, 'paint-black', side_, (-34, 34), (-12, 12), (-16, -12), 1.2)
        for x in (-24, 24):
            bolt(geo, side_ @ Vector((x, 0, -12)), out)
        node(f'tailgate-strut-bracket-{hand}', 'tailgate-on-body', c, geo)


# How far up and forward its motor is moved against the lock's own frame.
MOTOR = (0, -15, 34.5)


def lock():
    spot = np.array(LATCH, float)
    r = spot - H
    face = frame_(car(spot), car([0, r[2], -r[1]]), car([1, 0, 0]))
    geo, fork, pawl = doors.latch(face)
    bar(geo, GRAIN, face, (-34, -10), (-62, 44), (-26, 20), 3)
    # Its motor hangs below the recess for the plate, where the skin leaves room. Until 2027 it stuck out through the skin by 38 mm, and every check let it through.
    motor = Matrix.Translation(car(MOTOR)) @ face
    lathe(geo, GRAIN, [(24, -30), (26, -28), (26, 12), (22, 16)], shift(motor, -40, -46), 28)
    doors.more.plug(geo, motor @ Vector((-44, 26, -10)), motor.to_3x3() @ Vector((-1, 0, 0)), motor.to_3x3() @ Vector((0, 0, 1)), 24, 13, 26, ways=4)
    doors.more.label(geo, shift(motor, -40, -46, 16.3), 'unread-code', 26)
    doors.more.has(geo, 'molding', 'bolt')
    node('tailgate-lock', 'tailgate-insides', car(spot), geo)
    for name, piece, at_ in (('fork', fork, face @ Vector((0, doors.FORK['arm'], 0))), ('pawl', pawl, face @ Vector((*doors.PAWL, 0)))):
        full = f'tailgate-lock-{name}'
        node(f'mount-{full}', 'tailgate-insides', at_, aim=face.to_3x3() @ Vector((0, 0, 1)))
        node(full, f'mount-{full}', at_)
        node(f'look-{full}', full, at_, mesh=mesh_of(full, piece, at_, aimed[full]))
    # The body's striker: its bar along the fork's axis, its legs to where the tailgate comes down.
    geo = tube(Geo(), ZINC, [face @ Vector(p) for p in ((42, 0, 13), (8, 0, 13), (1, 0, 12), (0, 0, 7), (0, 0, 0), (0, 0, -6), (1, 0, -11), (8, 0, -12), (42, 0, -12))], 4, step=3, n=10)
    bar(geo, ZINC, face, (41, 45), (-18, 18), (-26, 28), 1)
    node('tailgate-striker', 'tailgate-on-body', car(spot), geo)
    turned_ = lambda t: round(min(doors.FORK['open'], math.degrees(math.atan2(np.hypot(r[1], r[2]) * math.sin(math.radians(t)), doors.FORK['arm']))), 2)
    points = [[t, turned_(t)] for t in (0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.3, 1.6, 2.0, 2.4)]
    MOTION['fork'] = [*points, [MOTION['opens'], points[-1][1]]]
    # The weight that calms the tailgate: a black plate on three bolts.
    p = [G(*q[:2], DEEP + 3) for q in SEEN['tailgate lock-plate']]
    f = frame_(car(sum(p) / 3), car((p[0] + p[1]) / 2 - p[2]), car(p[0] - p[1]))
    inward = 1 if (f.to_3x3() @ Vector((0, 0, 1))).x < 0 else -1
    shape = V([(-196, -24), (-180, -44), (-40, -8), (20, -52), (104, -56), (104, 56), (20, 56), (-60, 22), (-186, 2)])
    geo = slab(Geo(), 'paint-black', fillet(shape, 8), 3, shift(f, 0, 0, 0 if inward > 0 else -3), bevel=0.6)
    bar(geo, 'iron-cast', f, (-4, 84), (-36, 36), tuple(sorted((-1 * inward, -22 * inward))), 3)
    for q in p:
        bolt(geo, car(q) + f.to_3x3() @ Vector((0, 0, 3 * inward)), f.to_3x3() @ Vector((0, 0, inward)))
    node('tailgate-weight', 'tailgate-insides', f.translation, geo)
    # The button outside, under the garnish, on the right.
    q = car(G(-210, 936, -6))
    m = frame_(q, car([1, 0, 0]), car([0, 0.45, 0.9]))
    press = m.to_3x3() @ Vector((0, 0, 1))
    m, press = (turn(m, 180, 'X'), -press) if press.z > 0 else (m, press)
    geo = bar(Geo(), 'rubber', m, (-24, 24), (-9, 9), (-6, 3), 2.5)
    node('mount-tailgate-opener', 'tailgate-insides', q, aim=-press)
    node('tailgate-opener', 'mount-tailgate-opener', q)
    node('look-tailgate-opener', 'tailgate-opener', q, mesh=mesh_of('tailgate-opener', geo, q, aimed['tailgate-opener']))


def rubber():
    """The seal around the body's opening, and the stops that the tailgate rests on."""
    p = gate(even(rounded(inset(33, lambda v, u: 25 * np.clip((v - 740) / 60, 0, 1) + 26 * gutter(v) * np.clip((u - 440) / 60, 0, 1)), 60, axis=0.0), 14), -49.5)[0]
    p = p[: len(p)]
    loop = [car(q) for q in p] + [car(q * [-1, 1, 1]) for q in p[::-1] if q[0] > 1]
    node('tailgate-seal', 'tailgate-on-body', car([0, 1000, -2150]), tube(Geo(), 'rubber', [*loop, loop[0]], 12.4, step=14, n=12))
    for name, one, r, long_ in (('upper', SEEN['tailgate buffers-high'][0], 13, 16), ('lower', SEEN['tailgate buffers-low'][0] + [-25, 14, 0], 11, 18)):
        q, n, *_ = gate(np.array([one[:2]]), -RIM - 2)
        for hand, s in (('left', 1), ('right', -1)):
            a, b = q[0] * [s, 1, 1], -n[0] * [s, 1, 1]
            m = frame_(car(a), car([s, 0, 0]), car(np.cross(b, [s, 0, 0])))
            geo = lathe(Geo(), 'rubber', [(r * 0.6, -6), (r, 0), (r, 3), (r * 0.72, 4), (r * 0.66, long_ - 3), (r * 0.5, long_)], m, 24)
            node(f'tailgate-stop-{name}-{hand}', 'tailgate-insides', car(a), geo)


def lining():
    edge = np.array([[0, 1112], [455, 1114], [500, 1130], [540, 1150], [560, 1135], [562, 960], [556, 830], [536, 760], [488, 754], [90, 754], [80, 790], [0, 790]], float)
    grip = np.array([[0, 812], [58, 812], [66, 836], [58, 858], [0, 860]], float)
    steps = [
        Step(whole(edge), LINING - 58, 34, 40),
        Step(np.array([[150, 960], [330, 955], [340, 1050], [160, 1058]], float), -3, 3, 8),
        # Over the wiper's motor, and over the weight's iron block.
        Step(np.array([[-208, 1027], [83, 1027], [83, 1160], [-208, 1160]], float), 36, 15, 10),
        Step(np.array([[-150, 780], [200, 780], [200, 975], [-150, 975]], float), 40, 14, 12),
        Step(whole(np.array([[0, 830], [420, 850], [470, 910], [0, 900]], float)), -8, 24, 30),
    ]
    geo = relief(Geo(), Both(gate), GRAIN, whole(edge), Relief(58, *steps), 2.5, holes=[whole(grip)], grid=16, corner=30, hem=6)
    clips = [q for q in SEEN['tailgate clips'] if q[1] < 1118 and abs(q[0]) < 540]
    for u, v, _ in clips:
        n = gate(np.array([[abs(u), v]]))[1][0] * [1 if u >= 0 else -1, 1, 1]
        lathe(geo, GRAIN, [(9, 0), (6, 1), (6, 9), (4, 10)], doors.more.facing(car(G(u, v, LINING - 1)), car(n)), 16)
    for u in np.linspace(-420, 420, 13):
        if -120 < u < 190:
            # The weight is right behind.
            continue
        q = G(u, 880, LINING - 8)
        bar(geo, GRAIN, frame_(car(q), car([1, 0, 0]), car([0, 1, 0])), (-0.7, 0.7), (-60, 60), (-7, 1), 0.2)
    doors.more.has(geo, 'molding', 'bosses', 'ribs')
    node('tailgate-lining', 'tailgate-insides', car([0, 900, -2130]), geo)
    for hand, s in (('left', 1), ('right', -1)):
        # A lid over the tail lamp's bulbs on each side.
        n = gate(np.array([[245, 1005]]))[1][0] * [s, 1, 1]
        m = [G(s * u, v, LINING + 1.2) for u, v in ((160, 968), (322, 963), (330, 1042), (168, 1050))]
        geo = loft(Geo(), GRAIN, [[car(q) for q in m], [car(q - n * 2.5) for q in m]])
        node(f'tailgate-lining-lid-{hand}', 'tailgate-lining', car(m[0]), geo)
    # The grip to pull it shut: a bowl in the lower edge, seen from both sides.
    around_ = even(rounded(whole(grip), 12), 8, True)
    rows = [[car(G(u * k, 836 + (v - 836) * k, LINING - deep)) for u, v in around_] for k, deep in ((1, 0), (0.86, 32))]
    geo = loft(Geo(), GRAIN, rows, caps=(False, True))
    inside_ = Geo().put(geo, Matrix.Identity(4))
    inside_.faces = [f[::-1] for f in inside_.faces]
    inside_.normals = [[-v for v in f][::-1] for f in inside_.normals]
    geo.put(inside_, Matrix.Identity(4))
    node('tailgate-grip', 'tailgate-lining', rows[0][0], geo)
    # The light gray frame around the window: one piece above it, one at each side.
    out, hole = inset(78, lambda v, u: 22 * gutter(v) * np.clip((u - 440) / 60, 0, 1)), grown(WINDOW, 6)
    field = Relief(50, Step(whole(inset(80, lambda v, u: 22 * gutter(v) * np.clip((u - 440) / 60, 0, 1))), LINING - 58, 26, 0), Step(whole(grown(WINDOW, 34)), -(LINING - 34), 24, 0))
    high = lambda line: line[(line[:, 0] <= 372) & (line[:, 1] > 1300)]
    beside = lambda line: line[((line[:, 0] > 376) & (line[:, 1] > 1300)) | ((line[:, 1] <= 1300) & (line[:, 1] > 1172))]
    top, low = high(out), high(hole)
    top, low = top[np.argsort(top[:, 0])], low[np.argsort(-low[:, 0])]
    geo = relief(Geo(), gate, 'plastic-gray', np.vstack([top, low]), field, 2.2, grid=16, corner=3, mirror=True)
    node('tailgate-garnish-top', 'tailgate-insides', car([0, 1400, -1850]), geo)
    a, b = beside(out), beside(hole)
    a = a if a[0, 1] < a[-1, 1] else a[::-1]
    b = b if b[0, 1] > b[-1, 1] else b[::-1]
    at_ = car([560, 1300, -2000])
    mesh = mesh_of('tailgate-garnish-side', relief(Geo(), gate, 'plastic-gray', np.vstack([a, b]), field, 2.2, grid=16, corner=3), at_)
    node('tailgate-garnish-side-left', 'tailgate-insides', at_, mesh=mesh)
    node('tailgate-mirror', 'tailgate-insides', car([0, 0, 0])).scale = (-1, 1, 1)
    node('tailgate-garnish-side-right', 'tailgate-mirror', at_, mesh=mesh)
    for k, q in enumerate(clips, 1):
        n = gate(np.array([[abs(q[0]), q[1]]]))[1][0] * [1 if q[0] >= 0 else -1, 1, 1]
        standard(f'tailgate-lining-clip-{k}', 'tailgate-insides', car(G(q[0], q[1], DEEP + 1)), 'panel-clip-9046710161', car(-n))


MAKERS = (inner_frame, hinges, struts, lock, rubber, lining)


def build():
    begin((0, 0, 0))
    node('tailgate-on-body', **FROM)
    node('tailgate-insides', None, car(H))
    for make in MAKERS:
        make()


if __name__ == '__main__':
    build()
    with open(os.path.join(FOLDER, 'motion.json'), 'w', encoding='utf8') as file:
        file.write(json.dumps(MOTION, separators=(',', ':')).replace('],"', '],\n"') + '\n')
    finish(os.path.join(FOLDER, 'tailgate.glb'))
