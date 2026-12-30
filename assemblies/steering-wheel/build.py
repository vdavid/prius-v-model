"""
Builds what's on the steering wheel and its column with Blender: silver spokes with their keys, the airbag, the rear cover, nut and damper,
the column's cover, and the three stalks. Run by blender/make.sh. The leather rim on its frame is in assemblies/steering-and-suspension, and
these hang on it (joins.json there). Outlines were read off Toyota UK's photo, square on: 2.28 pixels are 1 mm.
"""
import math
import os
import sys

sys.dont_write_bytecode = True
FOLDER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(FOLDER, '../../blender'))
from kit import *  # noqa: E402, F403
from seats import C  # noqa: E402
from cabin import *  # noqa: E402, F403
from cabin import more  # noqa: E402
import airbags  # noqa: E402

ROOT = 'steering-wheel-dress'
BLACK, SOFT, SILVER, GRAIN = 'plastic-black', 'plastic-soft-black', 'plastic-silver', 'plastic-black-grained'
WHEEL = C(370, 1000, 455)  # as in assemblies/steering-and-suspension
AXIS = C(0, math.sin(math.radians(21)), -math.cos(math.radians(21)))  # up the column, to the driver
MEANT = [('wheel-airbag', 'wheel-airbag-'), ('wheel-airbag-bag', 'wheel-airbag-inflator'), ('look-steering-wheel', 'wheel-hole-cover'), ('wheel-airbag', 'wheel-spoke-switches'), ('wheel-spoke-switches', 'wheel-rear-cover'), ('wheel-spoke-switches', 'look-wheel-key'), ('wheel-spoke-switches', 'look-steering-wheel'), ('wheel-rear-cover', 'look-steering-wheel'), ('wheel-airbag', 'look-steering-wheel'), ('wheel-damper', 'look-steering-wheel'),
         ('steering-wheel-nut', 'look-steering-wheel'), ('steering-wheel-nut', 'steering-column-shaft'), ('column-cover', 'column-switches'), ('column-switches', 'look-stalk'), ('column-cover', 'look-stalk')]


def flat(z=0.0, x=0.0, y=0.0):
    """A place in the wheel's plane: x to the driver's right, y up, z toward the driver."""
    return more.facing(WHEEL, AXIS, C(-1, 0, 0)) @ Matrix.Translation((x, y, z))


def dome(outline, high, edge=0.12, crown=60):
    """A cover with a soft crown over an outline: rings from its foot to its middle."""
    p = np.array([list(q)[:2] for q in outline])
    c = p.mean(0)
    rows = []
    for t in np.linspace(0, 1, 13):
        k = 1 - t
        lift = high * (1 - (1 - min(1, t / edge)) ** 2.2) if t < edge else high + crown * 0.1 * (1 - (k / (1 - edge)) ** 2)
        rows.append([flat(lift) @ Vector((*(c + (q - c) * max(k, 0.002)), 0)) for q in p])
    return rows


AIRBAG = [(-53, -89), (0, -93), (50, -91), (68, -44), (81, 4), (83, 30), (77, 62), (42, 71), (-2, 73), (-44, 71), (-79, 63), (-83, 30), (-81, 2), (-70, -44)]
SPOKE = [(-87, 61), (-109, 55), (-120, 40), (-128, 32), (-135, 21), (-128, 6), (-118, -8), (-100, -72), (-94, -118), (-87, -156), (-68, -166), (-48, -168), (-54, -125), (-57, -92), (-75, -44), (-87, 0), (-89, 30)]


def spokes():
    for s, side in ((1, 'left'), (-1, 'right')):
        out = [(s * x, y) for x, y in SPOKE]
        # It bends back toward the rim at its lower end.
        lie = lambda x, y, z: flat(z - 10 * min(1, max(0, (-y - 60) / 110)) ** 1.5) @ Vector((x, y, 0))
        face = Surf([(y, [(x, y, 24 - 10 * min(1, max(0, (-y - 60) / 110)) ** 1.5 - 0.0009 * (abs(x) - 85) ** 2) for x in np.linspace(-150, 150, 13)]) for y in np.linspace(-180, 90, 14)], (0, 0, 1))
        base = face.place
        m = flat()
        face.place = lambda u, v: np.array([[-q.y, q.z, -q.x] for q in (m @ Vector(p) for p in base(u, v))])
        # From here on in the car's places, so what the driver sees is the way the column points.
        face.toward = np.array([-AXIS.y, AXIS.z, -AXIS.x])
        uv = lambda l: [(y, x + 150) for x, y in l]
        long = face.long / 300
        fix = lambda l: [(u, v * long) for u, v in uv(l)]
        round_ = [(s * -111 + 24 * math.cos(t), 21 + 24 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
        keys = [[(-107, -11), (-82, -11), (-79, -27), (-103, -28)], [(-101, -31), (-78, -30), (-72, -56), (-92, -58)]]
        geo = panel(Geo(), face, SILVER, fix(more_round(out)), [(fix([(s * x, y) for x, y in k]), 1.5, 1.5, 3) for k in keys] + [(fix(round_), 2, 2)], (), 3, 3, uv=True, corner=8, grid=8, step=6)
        plug_at = flat(-16, s * -100, 0)
        more.plug(geo, plug_at.translation, plug_at.to_3x3() @ Vector((0, 0, -1)), plug_at.to_3x3() @ Vector((0, 1, 0)), 20, 10, 16, 'plastic-white', 6)
        prism(geo, BLACK, flat(0, s * -98, -4), -16, 16, -46, 34, -16, 18, 2)
        for y in (30, -40):
            more.boss(geo, BLACK, flat(-16, s * -98, y) @ Matrix.Rotation(math.pi, 4, 'Y'), 0, 0, 6, 3)
        node(f'wheel-spoke-switches-{side}', ROOT, flat(18, s * -100, 0).translation, more.has(more.clip(geo, BLACK, flat(0, s * -70, -30)), 'molding'), out=[s * 0.12, 0.04, -0.12])

        def key(name, at, geo):
            z = at.to_3x3() @ Vector((0, 0, 1))
            node('mount-' + name, ROOT, at.translation, aim=z, out=[s * 0.12, 0.05, -0.17])
            node(name, 'mount-' + name, at.translation)
            node('look-' + name, name, at.translation, more.has(geo, 'molding'))
        at = flat(23, s * -111, 21)
        geo = Geo()
        lathe(geo, 'chrome', [(24, -2), (24, 1.6), (22.8, 2.4), (22, 1.4)], at, 40)
        lathe(geo, BLACK, [(21.6, -2), (21.6, 2), (20.6, 3), (12, 2.4), (9.2, 2.4), (8, 2.6), (0.1, 2.6)], at, 40)
        for t in (45, 135, 225, 315):
            prism(geo, 'rubber', at @ Matrix.Rotation(math.radians(t), 4, 'Z'), 9.4, 21.2, -0.25, 0.25, 2.2, 2.9, 0.05)
        more.label(geo, at @ Matrix.Translation((0, 0, 2.95)), 'wheel-key-sound' if side == 'left' else 'wheel-key-display')
        lathe(geo, 'rubber', [(9.3, 2.0), (9.3, 3.0), (9.0, 3.0), (9.0, 2.0)], at, 40)
        key(f'wheel-key-round-{side}', at, geo)
        for k, (loop, words) in enumerate(((keys[0], 'wheel-key-voice' if side == 'left' else 'wheel-key-back'), (keys[1], 'wheel-key-phone' if side == 'left' else 'wheel-key-trip'))):
            c = np.mean(loop, 0)
            at = flat(21.5, s * c[0], c[1])
            geo = Geo()
            more.body(geo, SILVER, at, fillet([(s * (x - c[0]) * 0.94, (y - c[1]) * 0.94) for x, y in loop], 2.5), -4, 3, 1.2)
            more.label(geo, at @ Matrix.Translation((0, 0, 3)), words)
            if k:
                prism(geo, 'rubber', at, -9.5, 9.5, -0.3, 0.3, 2.6, 3.1, 0.05)
            key(f'wheel-key-{"upper" if k == 0 else "lower"}-{side}', at, geo)


def more_round(line):
    p, _ = smooth_line([*line, line[0]], 90)
    return [tuple(q) for q in p[:-1]]


def airbag():
    line = more_round(AIRBAG)
    geo = Geo()
    # A shell of 3 mm, which tears open along lines on its inside.
    line = airbags.inward(line, 0)
    room = airbags.inward(line, 9)
    rows, inner = dome(line, 30, 0.1, 80), dome(airbags.inward(line, 3), 27, 0.1, 80)
    foot = lambda ring: [Vector(p) + (flat(4).translation - flat(0).translation) for p in ring]
    loft(geo, SOFT, [*inner[::-1], foot(inner[0]), foot(rows[0]), *rows], (True, True))
    # Toyota's emblem: a wide oval, a flat one in its upper half, and a narrow one that crosses both.
    lies = lambda x, y: flat(37.4 + 1.2 - 0.0011 * x * x - 0.0008 * (y - 14) ** 2, x, y).translation
    lathe(geo, BLACK, [(33, -1.4), (32, 0.2), (0.1, 1.2)], flat(36.6, 0, 14) @ Matrix.Diagonal((1, 0.66, 1, 1)), 48)
    for a, b, y, thick in ((33, 21.5, 14, 2.9), (24, 8.2, 24.6, 1.9), (8.4, 20, 14.6, 1.9)):
        path = more.along([lies(a * math.cos(t), y + b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 61)], 3)
        loft(geo, 'chrome', [[p + u * thick * math.cos(t) + v * thick * 0.62 * math.sin(t) for t in np.linspace(0, 2 * math.pi, 12, endpoint=False)] for p, u, v, *_ in path], (False, False))
    # Pressed into the skin below it: the airbag's letters and the horn's sign.
    text(geo, flat(36.6, 0, -40), 'SRS', 5.4, BLACK)
    text(geo, flat(36.3, 0, -48), 'AIRBAG', 5.4, BLACK)
    for line in ([(-5, -58), (-1, -58), (4, -55), (4, -63), (-1, -60), (-5, -60), (-5, -58)], [(-3.4, -60), (-3.4, -63.6), (0, -63.6), (0, -60.4)]):
        tube(geo, BLACK, [flat(36, x, y).translation for x, y in line], 0.4, 2, 6)
    # Behind it a steel can with the bag, which lies around its gas generator.
    airbags.can(room, 4, 14, flat(), 1.2, geo=geo)
    here = flat(4) @ Matrix.Rotation(math.pi, 4, 'Y')
    more.label(geo, here @ Matrix.Translation((-22, 46, 0.2)), 'unread-warning', 38)
    node('wheel-airbag', ROOT, flat(20).translation, more.has(geo, 'molding'), out=[0, 0.1, -0.3])
    node('wheel-airbag-bag', 'wheel-airbag', flat(12).translation, airbags.folded(airbags.inward(room, 2), 5.4, 26, flat(), 3.5, around=36))
    geo = airbags.generator(33, 5.4, 30, flat(), 2.0, 0)
    more.plug(geo, here @ Vector((23, 0, 0.2)), here.to_3x3() @ Vector((0, 0, 1)), here.to_3x3() @ Vector((0, 1, 0)), 16, 10, 9, 'plastic-yellow', 2, tail=8)
    node('wheel-airbag-inflator', 'wheel-airbag', flat(12).translation, geo)


def rear():
    geo = Geo()
    # A shell behind the hub, open in front, with a hole for the column.
    line = more_round([(-60, -78), (0, -84), (60, -78), (84, -30), (120, 0), (122, 34), (92, 58), (0, 70), (-92, 58), (-122, 34), (-120, 0), (-84, -30)])
    rows = []
    for z, k in ((2, 0.97), (3, 1.0), (-8, 0.99), (-26, 0.86), (-38, 0.62), (-42, 0.44)):
        rows.append([flat(z) @ Vector((x * k, y * k, 0)) for x, y in line])
    inner = [[flat(z) @ Vector((x * k, y * k, 0)) for x, y in line] for z, k in ((-39, 0.44), (-35, 0.6), (-23, 0.83), (-8, 0.955), (2, 0.955))]
    loft(geo, GRAIN, rows + inner, (False, False))
    for x in (-86, 86):
        more.clip(geo, BLACK, flat(-4, x, 20))
    more.raised(geo, BLACK, flat(-30, 0, -44) @ Matrix.Rotation(math.pi, 4, 'Y'), '>PP<', 6)
    node('wheel-rear-cover', ROOT, flat(-20).translation, more.has(geo, 'molding'), out=[0, -0.05, 0.12])
    for k, x in enumerate((-101, 101)):
        geo = Geo()
        more.body(geo, GRAIN, flat(-14, x * 0.8, 22) @ Matrix.Rotation(math.pi, 4, 'Y'), fillet([(-9, -13), (9, -13), (9, 13), (-9, 13)], 4), 8, 16.5, 2, wall=1.6)
        more.clip(geo, BLACK, flat(-20, x * 0.8, 22) @ Matrix.Translation((0, 12, 0)), wide=5)
        node(f'wheel-hole-cover-{k + 1}', ROOT, flat(-14, x * 0.8, 22).translation, more.has(geo, 'molding'), out=[(-1 if x > 0 else 1) * 0.1, 0, 0.1])
    geo = Geo()
    fastener(geo, flat(-20), 19, 11, 0, 0, 26)
    lathe(geo, 'steel-zinc-plated', [(6, 0), (6, 16), (5, 17), (0.1, 17)], flat(-20), 20)
    z = flat().to_3x3() @ Vector((0, 0, 1))
    node('mount-steering-wheel-nut', ROOT, flat(-20).translation, aim=z, out=[0, 0.08, -0.2])
    node('steering-wheel-nut', 'mount-steering-wheel-nut', flat(-20).translation)
    node('look-steering-wheel-nut', 'steering-wheel-nut', flat(-20).translation, more.has(geo, 'machined'))
    geo = Geo()
    here = flat(-6, 0, 50)
    more.body(geo, 'iron-cast', here, rect(-26, 26, -9, 9, 3), -9, 9, 2)
    for x in (-36, 36):
        slab(geo, 'steel-galvanized', fillet([(x - 8, -8), (x + 8, -8), (x + 8, 8), (x - 8, 8)], 3), 1.6, here @ Matrix.Translation((0, 0, -8)), [circle(x, 0, 2.7, 12)])
        prism(geo, 'rubber', here, min(x * 0.72, x * 0.86), max(x * 0.72, x * 0.86), -7, 7, -8, 5, 1)
    node('wheel-damper', ROOT, here.translation, more.has(geo, 'casting', 'machined'), out=[0, 0.16, -0.16])


def column():
    root = 'steering-column-dress'
    node(root)
    at = lambda down, x=0.0, y=0.0: flat(-down, x, y)
    # The cover's two halves around the column, narrower to the front.
    for half, s in (('upper', 1), ('lower', -1)):
        rows, inner = [], []
        for d, w, h in ((52, 54, 48), (54, 57, 51), (90, 62, 55), (150, 62, 55), (196, 58, 53), (206, 55, 50)):
            line = [(w * math.cos(t) * min(1, 1.12 - 0.12 * abs(math.cos(t))), h * abs(math.sin(t)) ** 0.8) for t in np.linspace(0, math.pi, 17)]
            rows.append([at(d) @ Vector((x, s * (y + 0.6) - 6, 0)) for x, y in line])
            inner.append([at(d) @ Vector((x * 0.95, s * (y * 0.94 + 0.6) - 6, 0)) for x, y in line])
        geo = Geo()
        loft(geo, GRAIN, [a + b[::-1] for a, b in zip(rows, inner)])
        for d in (76, 170):
            more.boss(geo, BLACK, at(d, 0, s * 18 - 6) @ Matrix.Rotation(-s * math.pi / 2, 4, 'X'), 0, 0, 8, 4)
        more.raised(geo, BLACK, at(120, 0, s * 47 * 0.94 - 6 - s * 1.5) @ Matrix.Rotation(s * math.pi / 2, 4, 'X'), '>PP<', 6)
        node(f'column-cover-{half}', root, at(120, 0, s * 30).translation, more.has(more.clip(geo, BLACK, at(100, 52, -6)), 'molding'), out=[0, s * 0.14, -0.04])
    geo = Geo()
    slab(geo, BLACK, rect(-47, 47, -42, 38, 14), 40, at(118, 0, 0), [circle(0, 0, 33, 32)], bevel=2)
    more.plug(geo, at(116, 0, 36).translation, at(0).to_3x3() @ Vector((0, 0, -1)), at(0).to_3x3() @ Vector((0, 1, 0)), 28, 8, 14, 'plastic-white', 12)
    more.label(geo, at(92, 0, 38.2) @ Matrix.Rotation(-math.pi / 2, 4, 'X'), 'unread-code', 38)
    node('column-switches', root, at(92).translation, more.has(geo, 'molding'), out=[0, 0.02, -0.16])
    # Lights on the left, wipers on the right, and the short one for the cruise control below that.
    for name, s, y, long, words in (('lights', -1, 16, 128, 'AUTO'), ('wipers', 1, 16, 128, 'AUTO'), ('cruise', 1, -44, 92, 'RES')):
        root_at = at(78, s * 40, y)
        way = at(0).to_3x3() @ Vector((s * 1.0, 0.12 if y > 0 else -0.2, 0.02 if y > 0 else 0.35)).normalized()
        node(f'stalk-{name}', 'column-switches', root_at.translation)
        geo = Geo()
        path = [root_at.translation + way * d for d in np.linspace(0, long, 16)]
        side = way.cross(AXIS).normalized()
        front = side.cross(way).normalized()
        rows = []
        for k, p in enumerate(path):
            t = k / 15
            r = 7 - 1.5 * t if t < 0.55 else 8.6 + 1.4 * math.sin(min(1, (t - 0.55) / 0.3) * math.pi / 2)
            if k == 15:
                r *= 0.8
            rows.append([p + side * r * 1.05 * math.cos(a) + front * r * 0.95 * math.sin(a) for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)])
        loft(geo, BLACK, rows)
        for d in (0.6, 0.82):
            ring = path[0] + way * long * d
            lathe(geo, GRAIN, [(10.2, -3), (10.6, -2), (10.6, 2), (10.2, 3), (9, 3)], more.facing(ring, way), 24)
        sees = more.facing(path[0] + way * long * 0.71 + front * 9.9, front, way if way.y < 0 else -way)
        if name == 'cruise':
            more.label(geo, sees, 'stalk-cruise', 27)
        else:
            text(geo, sees, words, 5)
        node(f'look-stalk-{name}', f'stalk-{name}', root_at.translation, more.has(geo, 'molding'))


def build():
    begin((0, 0, 0))
    node(ROOT, None, flat().translation)
    spokes()
    airbag()
    rear()
    column()


if __name__ == '__main__':
    build()
    finish(os.path.join(FOLDER, 'steering-wheel.glb'))
