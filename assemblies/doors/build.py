"""
Builds the insides of the four side doors with Blender: inner frame, window lifter, glass channels, lock, handles, check strap, hinges,
seals, and lining. Run by blender/make.sh.

Everything hangs on the outer skin and its lines (assemblies/body/shape.py), so it follows when they move. Places are [left, up, front] in
mm from the ground midway between the axles, mostly given as z, y, and a depth behind the skin. The front and the rear door share every
function, and the right side is the left one's mirror picture. What only the photos know is in fit/places.json. Curves for the parts list
go to motion.json.
"""
import importlib.util
import json
import math
import os
import sys

import numpy as np

sys.dont_write_bytecode = True
FOLDER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(FOLDER, '../body'))
sys.path.insert(0, os.path.join(FOLDER, '../../blender'))
from kit import *  # noqa: E402, F403
from kit import aimed, frame as frame_  # noqa: E402
from shape import *  # noqa: E402, F403
import details as more  # noqa: E402
import skin as sk  # noqa: E402
from gears import Gear  # noqa: E402
from relief import Along, Relief, Step, calm, clean, relief  # noqa: E402
from skin import car, even, inside, moved, rounded  # noqa: E402


def other(name):
    spec = importlib.util.spec_from_file_location(name + '_build', os.path.join(FOLDER, '..', name, 'build.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


panes, outside = other('glass'), other('body')
HINGE = outside.HINGE
with open(os.path.join(FOLDER, 'fit/places.json'), encoding='utf8') as file:
    SEEN = {k: np.array(v) for k, v in json.load(file).items()}

STEEL, PAINT, ZINC, BLACK, GRAIN, LEATHER = 'steel-bare', 'paint-car', 'steel-zinc-plated', 'plastic-black', 'plastic-black-grained', 'leather-black'
HANDS = ('left', 'right')
# What sits in another part's recess on purpose, and rubber that's pressed.
MEANT = [('front-door-lock', 'look-front-door-lock-'), ('rear-door-lock', 'look-rear-door-lock-')] + [(f'{one}-door-{a}', f'{one}-door-{b}') for one in ('front', 'rear') for a, b in (('lining-', 'window-switch'), ('armrest-plate', 'window-switch'), ('lining-', 'lining-clip'), ('inner-frame', 'lining-clip'), ('window-switch', 'window-key'), ('belt-seal', 'lining-'), ('lifter-base', 'window-motor'), ('hinge-', 'hinge-'), ('hinge-', 'inner-frame'), ('check-strap', 'inner-frame'), ('check-strap', 'check-strap'), ('sunshade', 'sunshade'), ('lock', 'lock-rod'), ('lining-', 'courtesy'))] + [(f'look-{one}-door-hinge', f'{one}-door-hinge') for one in ('front', 'rear')] + [(f'look-{one}-door-window-key', f'{one}-door-{b}') for one in ('front', 'rear') for b in ('window-switch', 'armrest-plate', 'lining-')] + [(f'look-{one}-door-check-strap', f'{one}-door-{b}') for one in ('front', 'rear') for b in ('inner-frame',)] + [(f'look-{one}-door-check-strap', f'look-{one}-door-check-strap') for one in ('front', 'rear')] + [(f'look-{one}-door-hinge', f'{one}-door-inner-frame') for one in ('front', 'rear')] + [(f'look-{one}-door-window', f'{one}-door-{b}') for one in ('front', 'rear') for b in ('glass-run', 'belt-seal')] + [(f'look-{one}-door-window', f'look-{one}-door-lifter-rail') for one in ('front', 'rear')]
MOTION = {}

# ---------------------------------------------------------------- Sizes

RIM = size(44, 'guessed', 'depth behind the outer skin: the inner frame at its rim')
# The field of the inner frame is as deep as glass and lifter need (`Door.room`), and the lining lies on it. By hand it once was too shallow in front: the lifter
# stood before the lining, in plain sight.
DEEP = size(96, 'guessed', 'depth of the inner frame’s field, at least')
BEHIND = size(16, 'guessed', 'from the inner frame’s field to the lining')
HALF_ARM = size(140, 'measured', 'half the length of the lifter’s arms: off the photo of the rear door from inside')
RAIL = size(430, 'measured', 'rail of the lifter: its length against the arms, in two photos of used ones')
RISE = {'front': size(200, 'guessed', 'front rail above the lifter’s pivot when closed'), 'rear': size(231, 'measured', 'rear rail above the lifter’s pivot when closed')}
PIVOT_Z = {'front': size(510, 'guessed', 'front lifter’s pivot: as far from the rail’s middle as in the rear'), 'rear': size(-489, 'measured', 'rear lifter’s pivot')}
RAIL_LOW = {'front': size(140, 'guessed', 'front rail under the belt when closed: low enough that its arms pass below the switches on the armrest'), 'rear': size(158, 'measured', 'rear rail under the belt when closed: from where it hangs in the photo, and how far the glass came down')}
TRAVEL = {'front': size(385, 'measured', 'front window: all of it goes into the door'), 'rear': size(340, 'measured', 'rear window: its top edge stays 100 mm above the belt')}
LATCH_Y = {'front': size(770, 'guessed', 'front lock: a rod’s length below the handle'), 'rear': size(909, 'measured', 'rear lock: its slot in the photo')}
HINGE_Y = {'front': size((790, 440), 'guessed', 'front hinges: by the drawing, ± 40'), 'rear': size((820, 500), 'measured', 'rear hinges: by the drawing, ± 40. The lower one 35 higher than there, by David’s photo of the pillar')}
CHECK_Y = size({'front': 670, 'rear': 680}, 'guessed', 'check straps, by the drawing, ± 40')
SPEAKER = {'front': size((735, 520, 88, 112), 'guessed', 'front speaker: an oval, by the drawing and the lining’s grille'), 'rear': size((-288, 531, 76, 76), 'measured', 'rear speaker: its hole')}
OPEN = {'front': 58, 'rear': 68}
BEAM = size({'front': ((840, 560), (-62, 468)), 'rear': ((-190, 560), (-985, 500))}, 'guessed', 'impact beams: from below the upper hinge to the lock’s side. Toyota only says that they are there, and of hot-pressed steel in front')
# Around the lifter's motor, whose room is pressed out toward the cabin.
MOTOR = {'rear': [(-446, 540), (-446, 752), (-272, 752), (-280, 650), (-340, 616), (-362, 546)], 'front': [(538, 520), (538, 726), (640, 742), (716, 716), (730, 640), (668, 622), (624, 520)]}
MOTOR_ROOM = {'front': 27, 'rear': 38}

# ---------------------------------------------------------------- Places


def U(z, y):
    return np.array([u_of(z), y], float)


def poly(points):
    return np.array([U(z, y) for z, y in points])


def S(z, y, deep=0.0):
    return ring(np.array([U(z, y)]), -deep)[0][0]


def upright(p):
    """A matrix at a place: x to the rear, y up, z out of the car, all straight."""
    return frame_(car(p), car([0, 0, -1]), car([0, 1, 0]))


def F(z, y, deep=0.0):
    """The same, lying on the skin."""
    p, n, a, _ = ring(np.array([U(z, y)]), -deep)
    return frame_(car(p[0]), car(a[0]), car(np.cross(n[0], a[0])))


def bar(geo, mat, place, x, y, z, bevel=1.0):
    return geo.put(box(Geo(), mat, *x, *y, *z, bevel), place)


def shift(place, x, y, z=0.0):
    return place @ Matrix.Translation((x, y, z))


def turn(place, deg, axis='Z'):
    return place @ Matrix.Rotation(math.radians(deg), 4, axis)


def polar(t, r):
    return r * math.cos(t), r * math.sin(t)


def V(points):
    return [Vector(p) for p in points]


def capsule(a, b, ra, rb, n=8):
    """The outline of an arm, round at both ends: `ra` at a, and `rb` at b."""
    a, b = Vector(a), Vector(b)
    t = math.atan2(b.y - a.y, b.x - a.x)
    return [b + Vector(polar(t + s, rb)) for s in np.linspace(-math.pi / 2, math.pi / 2, n)] + [a + Vector(polar(t + s, ra)) for s in np.linspace(math.pi / 2, 1.5 * math.pi, n)]


# What shapes have by the way they're drawn here, for `cmd/parts looks`.
HAS = {
    'lifter-rail': ['pressing'], 'lifter-fixed-rail': ['pressing'], 'lifter-pinion': ['machined', 'teeth'], 'glass-guide-rear': ['pressing', 'flange'], 'glass-guide-front': ['pressing', 'flange'],
    'check-strap': ['molding'], 'check-strap-box': ['pressing'], 'check-strap-bracket': ['pressing', 'flange'], 'striker': ['pressing', 'bolt'], 'lock-fork': ['pressing', 'holes'], 'lock-pawl': ['pressing', 'holes'],
    'lock-release-lever': ['pressing'], 'handle-frame': ['molding'], 'handle-lever': ['molding'], 'inner-handle': ['molding'], 'inner-lock-knob': ['molding'], 'inner-handle-bowl': ['molding'], 'armrest-plate': ['molding'],
    'speaker': ['molding', 'bolt'], 'speaker-grille': ['molding', 'ribs'], 'window-switch': ['molding'], 'window-key': ['molding'], 'courtesy-lamp': ['molding'],
    'hinge-upper-door-half': ['pressing'], 'hinge-upper-body-half': ['pressing'], 'hinge-lower-door-half': ['pressing'], 'hinge-lower-body-half': ['pressing'],
}


def pair(name, at_, geo=None, on_=None, look=False, aim=None, hands=HANDS, tail=''):
    """A node on both sides, with one mesh. `on_` is what carries it, without its side. With `look`, it can move."""
    data = None
    for hand in hands:
        above, full = f'{on_}-{hand}' if on_ else ('doors' if hand == 'left' else 'doors-right'), f'{name}-{hand}{tail}'
        if geo is not None and data is None:
            more.has(geo, *HAS.get(name.split('-door-', 1)[-1], []))
            data = mesh_of(f'{name}{tail}', geo, at_, aimed.get(above))
        if look or geo is None:
            node(full, above, at_, aim=aim)
        if geo is not None:
            node(f'look-{full}' if look else full, full if look else above, at_, mesh=data)


# ---------------------------------------------------------------- A door's outlines


class Door:
    def __init__(self, which):
        self.which, self.front, self.name = which, which == 'front', f'{which}-door'
        self.on = f'doors-on-{self.name}'
        self.hinge = np.array(HINGE[self.name], float)
        self.outline = door(self.front)
        self.edge, self.back = (on('door-front'), on('door-mid')) if self.front else (on('door-mid'), on('door-rear'))
        self.middle = sum(panes.DOOR_Z[which]) / 2
        see = pane(which)
        self.drum = panes.Drum(see, -16, 450 if self.front else 400)
        grown = see.mean(0) + (see - see.mean(0)) * (1 + 24 / (see.max(0) - see.min(0)))
        # Rear edge, top, and front edge of the glass, without what's under the belt.
        self.glass = np.vstack([grown[13:], grown[:1]])
        if self.front:
            self.seal = sk.join(on('door-front'), on('door-sill'), on('door-mid', back=True), between(upper, B_TOP, BAR_TOP))
            # Its front end leaves the door's sharp corner out.
            self.seal = self.seal[~((self.seal[:, 1] > 955) & (self.seal[:, 0] < BAR_TOP[0]))]
        else:
            self.seal = sk.join(on('door-mid'), on('door-rear'), between(upper, C_TOP, B_TOP))
        self.deep = max(DEEP, self.room())
        self.lining = self.deep + BEHIND
        print(f'{self.name}: the inner frame is {self.deep:.0f} mm behind the skin, the lining {self.lining:.0f}')

    def room(self):
        """How far behind the skin the lifter's base plate and fixed rail reach, and 4 mm."""
        k, out = Lifter(self), 0
        for r_, h, n in [(x, y, -29) for x, y in ((26, 32), (44, -8), (30, -44), (-88, -92), (-150, -72), (-162, -20), (-130, 26))] + [(2 * HALF_ARM + 10, 0, -40), (190, 0, -40)]:
            p = k.zero + k.a * r_ + k.b * h + k.n * n
            q = ring(ring.onto(p[None]))[0][0]
            out = max(out, float(q[0] - p[0]) + 4)
        return out

    def front_u(self, v):
        """Where the door's front edge is, at a height."""
        line = self.edge[self.edge[:, 1] > 330]
        line = line[np.argsort(line[:, 1])]
        return np.interp(v, line[:, 1], line[:, 0])

    def rear_z(self, y):
        line = self.back[self.back[:, 1] > 330]
        line = line[np.argsort(line[:, 1])]
        return float(ring(np.array([[np.interp(y, line[:, 1], line[:, 0]), y]]))[0][0][2])

    def belt_y(self, z):
        return float(level(lower, z)[1])

    def inset(self, by, front, over=0.0):
        """The door's outline, `by` mm inside, and `front` mm at the hinges. `over`: how far it goes over the belt."""
        loop = even(calm(moved(ring, even(self.outline, 12, True), by)), 12, True)
        loop[:, 0] = np.maximum(loop[:, 0], self.front_u(loop[:, 1]) + front)
        y = belt(loop)
        high = loop[:, 1] > y - by - 14
        loop[high, 1] = y[high] + over
        return calm(loop, 3)


def belt(uv):
    return np.interp(uv[:, 0], *lower[np.argsort(lower[:, 0])].T)


# ---------------------------------------------------------------- Inner frame

HOLES = [[(652, 730), (690, 775), (775, 770), (800, 720), (770, 668), (690, 655)], [(40, 735), (45, 860), (200, 868), (240, 840), (240, 735)], [(85, 430), (75, 590), (250, 612), (420, 600), (440, 520), (400, 440), (250, 395)]]


def holes_of(d):
    out = [poly(h) for h in HOLES] if d.front else [ring.onto(SEEN[f'rear-door {name}']) for name in ('hole-upper', 'hole-lower', 'hole-handle')]
    z, y, a, b = SPEAKER[d.which]
    t = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    out.append(U(z, y) + np.stack([a * np.cos(t), b * np.sin(t)], 1))
    # The lock's slot in the rear edge, and the check strap's in the front one.
    y = LATCH_Y[d.which]
    out.append(poly([(d.rear_z(y) + s, y + h) for s, h in ((18, -13), (18, 13), (58, 13), (58, -13))]))
    y = CHECK_Y[d.which]
    u = d.front_u(y)
    out.append(np.array([[u + 70, y - 13], [u + 90, y - 13], [u + 90, y + 13], [u + 70, y + 13]]))
    return out


class Within(Step):
    """A step that counts only as far as another one has gone down, so that a rim keeps its depth."""

    def __init__(self, step, main):
        self.__dict__.update(step.__dict__)
        self.main = main

    def __call__(self, uv):
        return Step.__call__(self, uv) * np.clip(self.main(uv) / self.main.by, 0, 1)


def slim(d):
    """In front, frame and lining are only that deep around the lifter: above it lie its arms alone, and beside the dashboard's end nothing, so that its vents stay free."""
    if not d.front:
        return []
    return [Step(poly([(1000, 808), (1000, 1100), (-250, 1100), (-250, 778)]), max(DEEP, 126) - d.deep, 26, 20), Step(poly([(1000, 812), (1000, 1100), (612, 1100), (612, 812)]), min(0, DEEP - 132), 30, 20),
            # At its foot the skin curves in, and a sheet that deep would fold over itself.
            Step(poly([(1000, 440), (620, 440), (540, 520), (420, 590), (-250, 590), (-250, 150), (1000, 150)]), DEEP - d.deep, 62, 20)]


def foot(loop, y):
    """An outline that ends at a height, above where the skin curves in."""
    return np.stack([loop[:, 0], np.maximum(loop[:, 1], y)], 1)


def under_skin(d, z, y, lining=False):
    """How deep the frame, or the lining, lies at a place."""
    return float(Relief(d.lining if lining else d.deep, *slim(d))(np.array([U(z, y)]))[0])


def inner_frame(d):
    z0, z1 = (690, 20) if d.front else (-330, -1010)
    y = 660 if d.front else 750
    main = Step(foot(d.inset(52 if d.front else 48, 118 if d.front else 112, -34), 392 if d.front else 0), d.deep - RIM, 22 if d.front else 20, 40)
    steps = [
        Step(d.inset(18, 74, 160), RIM - 8, 13, 24),
        main,
        *(Within(one, main) for one in slim(d)),
        # Beads that stiffen the field, and the bar behind the armrest.
        Step(poly([(z0 - 150, y + 14), (z0 - 150, y + 46), (z1 + 90, y + 46), (z1 + 90, y + 14)]), -12, 9, 14),
        Step(poly([(z0 - 60, 930), (z0 - 60, 965), (z1 + 60, 985), (z1 + 60, 950)]), 8, 8, 14),
        Step(poly(MOTOR[d.which]), MOTOR_ROOM[d.which], 22, 20),
        Step(poly([(z0 - 170, 420), (z0 - 170, 640), (z0 - 215, 640), (z0 - 215, 420)]), -10, 9, 12),
    ]
    field, holes = Relief(8, *steps), holes_of(d)
    d.frame_steps = steps
    rim = even(d.inset(6, 7, -3), 6, True)
    drains = np.array([level(on('door-sill') if d.front else on('door-rear'), z) for z in outside.DRAINS[d.name]])
    dry = lambda uv, far: np.min(np.linalg.norm(uv[:, None] - drains[None], axis=2), 1) > far
    # Cut back where the outer skin's fold has its slots.
    rim[~dry(rim, 17), 1] += 22
    geo = relief(Geo(), ring, PAINT, rim, field, 1.0, holes=holes, grid=18, corner=4, hem=5)
    # Glue and sealer in the fold, all around but at the slots.
    line = even(moved(ring, even(d.outline, 9, True), 9.5), 9, True)
    line = line[(line[:, 1] < belt(line) - 24)]
    start = int(np.argmax(np.linalg.norm(np.roll(line, -1, 0) - line, axis=1)))
    line = np.roll(line, -start - 1, 0)
    good = dry(line, 21)
    ends = np.flatnonzero(np.diff(np.r_[False, good, False].astype(int)))
    for a, b in zip(ends[::2], ends[1::2]):
        if b - a > 3:
            tube(geo, 'rubber', [car(q) for q in ring(line[a:b], -9.4)[0]], 1.9, step=9, n=8)
    # The big holes have a small wall, or the sheet would flutter and tear there.
    for hole in holes[: 3]:
        line = even(rounded(clean(hole), 6), 9, True)
        rows = [ring(moved(ring, line, by), -(field(line) + deep))[0] for by, deep in ((0.3, 0.5), (1.2, 2.5), (1.5, 6.0), (2.5, 6.0), (2.2, 2.0))]
        n = len(line)
        geo.add([car(q) for row in rows for q in row], [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(4) for i in range(n)], PAINT, sharp=50)
    # A second sheet where the hinges and the lock pull, on the side of the glass.
    plates = [(d.front_u(y) + 14, d.front_u(y) + 66, y - 52, y + 52) for y in HINGE_Y[d.which]]
    y = LATCH_Y[d.which]
    edge = u_of(d.rear_z(y))
    plates += [(edge - 66, edge - 16, y + 20, y + 66), (edge - 66, edge - 16, y - 66, y - 20)]
    for u0, u1, v0, v1 in plates:
        us, vs = np.linspace(u0, u1, 9), np.linspace(v0, v1, 13)
        uv = np.array([[u, v] for v in vs for u in us])
        p, m, *_ = ring(uv, -(field(uv) - 1.8))
        geo.add([car(q) for q in p], [(k * 9 + i, k * 9 + i + 1, (k + 1) * 9 + i + 1, (k + 1) * 9 + i) for k in range(12) for i in range(8)], PAINT, sharp=50)
    # The outer panel's hem is welded to it all around, and the hinges' plates sit on nuts.
    hem = d.inset(17, 17, -3)
    hem = even(hem[hem[:, 1] < belt(hem) - 40], 42)
    q, n, *_ = ring(hem, -9.2)
    for one, way in zip(q, n):
        more.spot_welds(geo, [car(one)], car(-way), 1.0, PAINT)
    more.has(geo, 'pressing', 'beads', 'holes')
    pair(f'{d.name}-inner-frame', car(d.hinge), geo, d.on)


def impact_beam(d):
    """A hat of hard steel behind the outer skin, from the hinges' side to the lock's. Its feet stand on the inner frame's rim."""
    (z0, y0), (z1, y1) = BEAM[d.which]
    zs = np.linspace(z0, z1, 40)
    rows = []
    for k, z in enumerate(zs):
        t = k / 39
        y = y0 + (y1 - y0) * t
        # Flat at its ends.
        high = 4 + 17 * min(1, min(t, 1 - t) / 0.09)
        deep = 37
        shape = [(-34, deep), (-20, deep), (-13, deep - high), (13, deep - high), (20, deep), (34, deep)]
        shape += [(s * 0.96, h + 1.6) for s, h in reversed(shape)]
        rows.append([car(ring(np.array([U(z, y + s)]), -h)[0][0]) for s, h in shape])
    geo = loft(Geo(), 'steel-bare', rows)
    more.has(geo, 'pressing', 'flange')
    pair(f'{d.name}-impact-beam', car(ring(np.array([U((z0 + z1) / 2, (y0 + y1) / 2)]), -20)[0][0]), geo, d.on)


# ---------------------------------------------------------------- Window lifter


class Lifter:
    """Where the crossed arms stand, in their own plane: r to the rear, h up, n out of the car. The pivot is at 0, 0."""

    def __init__(self, d):
        self.rail_z = PIVOT_Z[d.which] - 170
        y = d.belt_y(self.rail_z) - RAIL_LOW[d.which]
        self.top = d.drum(np.array([[u_of(self.rail_z), y]]), -15)[0][0]
        self.spot, self.way = d.drum.axis()
        self.travel = math.degrees(TRAVEL[d.which] / d.drum.r)
        self.a = np.array([0, 0, -1.0])
        b = self.top - self.at(self.travel)
        b -= self.a * (b @ self.a)
        self.b = b / np.linalg.norm(b)
        self.n = np.cross(self.a, self.b)
        zero = self.top - self.b * RISE[d.which]
        self.zero = np.array([*zero[:2], PIVOT_Z[d.which]])
        self.place = frame_(car(self.zero), car(self.a), car(self.b))
        self.up, self.down = self.angle(0), self.angle(self.travel)

    def at(self, deg):
        """The rail's middle after the window turned by `deg`."""
        t, p = math.radians(deg), self.top - self.spot
        return p * math.cos(t) + np.cross(self.way, p) * math.sin(t) + self.way * (self.way @ p) * (1 - math.cos(t)) + self.spot

    def angle(self, deg):
        return math.degrees(math.asin((self.at(deg) - self.zero) @ self.b / (2 * HALF_ARM)))


TEETH, PINION, MODULE = size((88, 13, 2.5), 'guessed', 'teeth of the lifter: they fit the shaft distance off a photo')
PINION_WAY = math.radians(size(195.6, 'measured', 'which way the motor’s pinion lies from the pivot'))


def channel(x, y, z, s):
    """A cross section of the lifter's rails: a C, open to where its roller comes from."""
    return [(x, y + v, z + w * s) for v, w in ((-11, -7), (-11, 7), (11, 7), (11, -7), (5, -7), (5, -5.6), (9.4, -5.6), (9.4, 5.4), (-9.4, 5.4), (-9.4, -5.6), (-5, -5.6), (-5, -7))]


def lifter(d):
    k = Lifter(d)
    m, up, down, long_ = k.place, math.radians(k.up), math.radians(k.down), 2 * HALF_ARM
    out = m.to_3x3() @ Vector((0, 0, 1))
    MOTION[d.which] = {'travel': round(k.travel, 2), 'arm': [[round(t, 3), round(k.angle(t) - k.up, 3)] for t in np.linspace(0, k.travel, 25)], 'arms': [round(k.up, 1), round(k.down, 1)], 'gear': round(TEETH / PINION, 4)}
    mount = f'mount-{d.name}-lifter'
    pair(mount, car(k.zero), None, d.on, aim=car(k.n))
    # The main arm with its toothed sector.
    end, mid = polar(up, long_), polar(up, HALF_ARM)
    geo = Geo()
    slab(geo, ZINC, capsule((0, 0), end, 24, 13), 2.4, shift(m, 0, 0, -16), holes=[capsule(polar(up, 62), polar(up, 104), 7, 6), capsule(polar(up, 185), polar(up, 238), 6, 4)], bevel=0.4)
    # Seen from the arm, the pinion wanders along the sector as the arm goes down.
    a0, a1 = PINION_WAY - math.radians(9), PINION_WAY + up - down + math.radians(9)
    rim = sorted(((t - a0) % (2 * math.pi) + a0, r) for r, t in Gear(TEETH, MODULE, math.radians(20), MODULE, at=PINION_WAY).outline())
    slab(geo, ZINC, V([polar(t, r) for t, r in rim if t <= a1] + [polar(t, 88) for t in np.linspace(a1, a0, 24)]), 2.4, shift(m, 0, 0, -16), bevel=0.2)
    for t in (a0 + 0.05, a1 - 0.05):
        slab(geo, ZINC, capsule(polar(t, 8), polar(t, 92), 15, 11), 2.0, shift(m, 0, 0, -15.8), bevel=0.3)
    lathe(geo, ZINC, [(15, -18), (15, -11), (9, -9)], m, 24)
    wheel = [(3.5, -14), (3.5, -8), (7.4, -8), (7.4, 0), (6.4, 1)]
    lathe(geo, 'plastic-white', wheel, shift(m, *end), 18)
    arm = f'{d.name}-lifter-arm'
    more.has(geo, 'pressing', 'holes')
    pair(arm, car(k.zero), geo, mount, look=True)
    # The crossing arm turns on the main one's middle. Its upper half lies outside of it, its lower one inside.
    c = shift(m, *mid)
    e1, e2 = polar(math.pi - up, HALF_ARM), polar(-up, HALF_ARM)
    geo = Geo()
    slab(geo, ZINC, capsule((0, 0), e1, 20, 12), 2.4, shift(c, 0, 0, -11.5), holes=[capsule(polar(math.pi - up, 40), polar(math.pi - up, 95), 5, 4)], bevel=0.4)
    slab(geo, ZINC, capsule((0, 0), e2, 20, 12), 2.4, shift(c, 0, 0, -20.5), bevel=0.4)
    lathe(geo, ZINC, [(12, -22), (12, -8), (8, -7)], c, 20)
    lathe(geo, 'plastic-white', wheel[1:], shift(c, *e1), 18)
    lathe(geo, 'plastic-white', [(7.4, -33), (7.4, -25), (3.5, -25), (3.5, -19)], shift(c, *e2), 18)
    more.has(geo, 'pressing', 'holes')
    pair(f'{d.name}-lifter-cross-arm', c.translation, geo, arm, look=True)
    # The base plate, bolted to the inner frame, and the fixed rail.
    px, py = polar(PINION_WAY, MODULE * (TEETH + PINION) / 2)
    geo = Geo()
    slab(geo, ZINC, fillet(V([(26, 32), (44, -8), (30, -44), (-30, -62), (-88, -92), (-150, -72), (-162, -20), (-130, 26), (-60, 38)]), 14), 2.2, shift(m, 0, 0, -26), holes=[circle(-62, -20, 17, 24), circle(px, py, 8, 20)], bevel=0.4)
    for x, y in ((28, 18), (30, -30), (-86, -80), (-146, 8)):
        lathe(geo, ZINC, [(9, -31), (9, -26), (5, -23)], shift(m, x, y), 16)
        bolt(geo, m @ Vector((x, y, -31)), -out)
    more.has(geo, 'pressing', 'holes', 'flange')
    pair(f'{d.name}-lifter-base', car(k.zero), geo, mount)
    r0, r1 = long_ * min(math.cos(up), math.cos(down)) - 24, long_ + 16
    geo = loft(Geo(), ZINC, [[m @ Vector(p) for p in channel(x, 0, -31, -1)] for x in np.linspace(r0, r1, 6)])
    for x in (r0 + 4, r1 - 4):
        bolt(geo, m @ Vector((x, 0, -38)), -out)
    pair(f'{d.name}-lifter-fixed-rail', m @ Vector(((r0 + r1) / 2, 0, -31)), geo, mount)
    # The rail that the glass stands on, with its two clamps. It hangs on the glass (joins.json).
    r0, r1 = 170 - RAIL / 2, 170 + RAIL / 2
    geo = loft(Geo(), ZINC, [[m @ Vector(p) for p in channel(x, RISE[d.which], 0, 1)] for x in np.linspace(r0, r1, 6)])
    for x in (r0 + 50, r1 - 50):
        us = [u_of(PIVOT_Z[d.which] - x + s) for s in (18, -18)]
        for low, high in ((2.0, 5.0), (-8.5, -4.2)):
            rows = []
            for y in np.linspace(k.top[1] - 8, k.top[1] + 52, 6):
                q, n, *_ = d.drum(np.array([[u, y] for u in us]))
                rows.append([car(q[0] + n[0] * low), car(q[1] + n[1] * low), car(q[1] + n[1] * high), car(q[0] + n[0] * high)])
            loft(geo, GRAIN, rows)
    pair(f'{d.name}-lifter-rail', car(k.top), geo, d.on, look=True)
    # The motor: its pinion, the worm's case, and the can.
    c = shift(m, px, py)
    geo = Geo()
    small = Gear(PINION, MODULE, math.radians(20), MODULE, at=PINION_WAY + math.pi + math.pi / PINION)
    slab(geo, STEEL, V([polar(t, r) for r, t in small.outline()]), 7, shift(c, 0, 0, -18.5), bevel=0.2)
    lathe(geo, STEEL, [(6, -30), (6, -10), (5, -9)], c, 16)
    pair(f'{d.name}-lifter-pinion', c @ Vector((0, 0, -14)), geo, mount, look=True)
    geo = Geo()
    back = turn(c, 180, 'X')
    lathe(geo, BLACK, [(9, 27), (35, 29), (35, 43), (31, 46), (4, 47)], back, 36)
    lathe(geo, ZINC, [(27, 46), (27, 47.5), (22, 48)], back, 36)
    tilt = turn(c, -104)
    bar(geo, BLACK, tilt, (18, 62), (6, 44), (-48, -29), 3)
    lathe(geo, ZINC, [(15, 0), (15.5, 2), (15.5, 56), (13, 60), (6, 60), (6, 65)], turn(shift(tilt, 58, 25, -34), 90, 'Y'), 28)
    bar(geo, BLACK, tilt, (-20, 40), (-62, -36), (-48, -30), 4)
    way = tilt.to_3x3()
    more.plug(geo, tilt @ Vector((40, -49, -39)), way @ Vector((1, 0, 0)), out, 22, 12, 24, ways=6)
    more.label(geo, turn(shift(c, 0, 0, -48.3), 180, 'X'), 'unread-code', 26)
    more.has(geo, 'molding', 'bolt')
    pair(f'{d.name}-window-motor', c @ Vector((0, 0, -30)), geo, mount)


# ---------------------------------------------------------------- Around the glass


def channels(d):
    """The rubber run around the window, and the steel guides that carry it down into the door."""
    line, down = d.glass, TRAVEL[d.which] * 0.86
    line = even(np.vstack([[line[0] - [0, s * down] for s in np.linspace(1, 0.12, 8)], line, [line[-1] - [0, s * down] for s in np.linspace(0.12, 1, 8)]]), 14)
    p, n, *_ = d.drum(line)
    way = np.gradient(p, axis=0)
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    away = np.cross(way, n)
    half = len(p) // 2
    if away[half] @ (d.drum(np.array([line.mean(0)]))[0][0] - p[half]) > 0:
        away = -away
    rows = lambda shape, some: [[car(p[i] + away[i] * s + n[i] * h) for s, h in shape] for i in some]
    run = [(-7, 4), (9, 4), (9, -9), (-7, -9), (-7, -6.2), (3, -6.2), (3, 1.6), (-7, 1.6)]
    guide = [(9.4, 6), (11, 6), (11, -11), (1, -11), (1, -9.6), (9.4, -9.6)]
    # Its outer lip reaches the frame, which follows the skin: the glass is up to 12 mm deeper in places, since it has to slide on one curve.
    lip = np.where(line[:, 1] > belt(line), np.clip(((ring(line)[0] - p) * n).sum(1) - 5, 4, 15), 4)
    outer = [[car(p[i] + away[i] * s + n[i] * (lip[i] if h == 4 else h)) for s, h in run] for i in range(len(p))]
    pair(f'{d.name}-glass-run', car(p.mean(0)), loft(Geo(), 'rubber', outer), d.on)
    low = np.flatnonzero(line[:, 1] < belt(line) - 45)
    for name, some in (('rear', low[low < half]), ('front', low[low >= half])):
        pair(f'{d.name}-glass-guide-{name}', car(p[some].mean(0)), loft(Geo(), ZINC, rows(guide, some)), d.on)
    # The lip along the belt, on the lining's upper edge.
    a, b = panes.DOOR_Z[d.which]
    out = []
    for z in np.linspace(a - 6, b + 6, 40):
        q, n, *_ = d.drum(np.array([[u_of(z), d.belt_y(z) + 8]]))
        out.append([car(q[0] + n[0] * h + np.array([0, v, 0])) for h, v in ((-4.6, 2), (-9, 6), (-26, 6), (-26, -4), (-9, -4), (-6, -8))])
    pair(f'{d.name}-belt-seal', car(S((a + b) / 2, d.belt_y((a + b) / 2), 20)), loft(Geo(), 'rubber', out), d.on)


def seals(d):
    """One around the door, and one on the edge of the body's opening."""

    def around(by, deep, radius, front, on_body=False):
        frame = calm(moved(ring, even(rounded(d.seal, 70, 9), 14, True), by))
        loop = even(rounded(frame, 40), 13, True)
        # At the hinges it runs behind them, and it comes back to the edge above and below.
        soft = np.clip((loop[:, 1] - 330) / 90, 0, 1) * np.clip((belt(loop) - 40 - loop[:, 1]) / 120, 0, 1)
        edge = d.front_u(loop[:, 1])
        loop[:, 0] = np.maximum(loop[:, 0], edge + by + (front - by) * soft * (soft > 0))
        above = loop[:, 1] > belt(loop) - 30
        loop[above] = even(rounded(frame, 40), 13, True)[above]
        loop = even(loop, 13, True)
        q, *_ = ring(loop, -(deep + (pillar_face(loop) if on_body and d.front else 0)))
        pts = [car(one) for one in q]
        return tube(Geo(), 'rubber', [*pts, pts[0]], radius, step=13, n=10)

    pair(f'{d.name}-seal', car(d.hinge), around(26, RIM + 7, 5.5, 112), d.on)
    pair(f'{d.name}-opening-seal', car(d.hinge), around(27, 83, 6, 52, True))


# ---------------------------------------------------------------- Hinges, check strap


def hinges(d):
    x, _, z = d.hinge
    for name, y in zip(('upper', 'lower'), HINGE_Y[d.which]):
        m = upright([x, y, z])
        stand = turn(m, -90, 'X')
        geo = Geo()
        lathe(geo, PAINT, [(7.5, -22), (8, -21.5), (8, 21.5), (7.5, 22)], stand, 24)
        bar(geo, PAINT, m, (4, 15), (-21, 21), (-12, 4), 1)
        bar(geo, PAINT, m, (11, 15), (-32, 32), (-26, 6), 1.2)
        pair(f'{d.name}-hinge-{name}-door-half', car([x, y, z]), geo, d.on)
        geo = Geo()
        for y0 in (-36, 23):
            lathe(geo, PAINT, [(7.5, y0), (8, y0 + 0.5), (8, y0 + 12.5), (7.5, y0 + 13)], stand, 24)
            bar(geo, PAINT, m, (-14, 2), (y0, y0 + 13), (-46, -3), 0.8)
        lathe(geo, STEEL, [(5, -40), (5, 38), (7, 38), (7, 41), (5, 42)], stand, 20)
        bar(geo, PAINT, m, (-66, 2), (-36, 36), (-48, -44), 1.2)
        pair(f'{d.name}-hinge-{name}-body-half', car([x, y, z]), geo)
        # Two bolts for each half.
        for kind, on_, spots, way in (('door', d.on, ((11, 20, -6), (11, -20, -16)), (-1, 0, 0)), ('body', None, ((-52, 20, -44), (-30, -20, -44)), (0, 0, 1))):
            for k, spot in enumerate(spots, 1):
                at_ = m @ Vector(spot)
                geo = Geo()
                w = m.to_3x3() @ Vector(way)
                side_ = m.to_3x3() @ Vector((0, 1, 0))
                fastener(geo, frame_(at_, side_, w.cross(side_)), 12, 6, 8, 20, 17)
                pair(f'{d.name}-hinge-{kind}-bolt', at_, geo, on_, look=True, tail=f'-{name}-{k}')


STRAP = size({'body': (-36, 8), 'box': (-14, -42), 'long': 86}, 'guessed', 'check strap: its pivot on the body and its box in the door, from the hinge, as (left, front), and its length')


def strap(d):
    y = CHECK_Y[d.which]
    x, _, z = d.hinge
    b, box_ = np.array(STRAP['body'], float), np.array(STRAP['box'], float)

    def way(deg):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        return np.array([box_[0] * c - box_[1] * s, box_[1] * c + box_[0] * s]) - b

    angle = lambda v: math.degrees(math.atan2(v[0], -v[1]))
    MOTION[d.which]['strap'] = [[t, round(angle(way(t)) - angle(way(0)), 3)] for t in np.linspace(0, OPEN[d.which], 9).round(2).tolist()]
    MOTION[d.which]['strap-reach'] = [round(float(np.linalg.norm(way(t))), 1) for t in (0, OPEN[d.which])]
    at_ = [x + b[0], y, z + b[1]]
    v = way(0) / np.linalg.norm(way(0))
    m = frame_(car(at_), car([v[0], 0, v[1]]), car([0, 1, 0]))
    # On edge, 16 mm high, and thicker where the door should stay.
    rows = []
    for s in np.linspace(9, STRAP['long'], 40):
        t = 3 + 1.6 * sum(math.exp(-(((s - c) / 4.5) ** 2)) for c in (59, 68))
        rows.append([m @ Vector((s, a, c)) for a, c in ((-8, -t), (8, -t), (8, t), (-8, t))])
    geo = loft(Geo(), BLACK, rows)
    lathe(geo, ZINC, [(8, -9), (8.5, -8), (8.5, 8), (8, 9)], turn(m, -90, 'X'), 20)
    bar(geo, ZINC, m, (STRAP['long'] - 2, STRAP['long'] + 5), (-9, 9), (-9, 9), 2)
    pair(f'{d.name}-check-strap', car(at_), geo, None, look=True)
    f = upright(at_)
    geo = Geo()
    for y0 in (11, -14):
        bar(geo, ZINC, f, (-20, 11), (y0, y0 + 3), (-9, 9), 0.6)
    bar(geo, ZINC, f, (-22, -19), (-26, 26), (-12, 12), 0.6)
    lathe(geo, ZINC, [(4, -17), (4, 17), (6, 17), (6, 19)], turn(f, -90, 'X'), 14)
    pair(f'{d.name}-check-strap-bracket', car(at_), geo)
    at_ = [x + box_[0], y, z + box_[1]]
    f = upright(at_)
    geo = Geo()
    for y0 in (-23, 10.5):
        bar(geo, ZINC, f, (-10, 16), (y0, y0 + 12.5), (-15, 15), 2)
    for z0 in (-17, 11):
        bar(geo, ZINC, f, (-10, 16), (-23, 23), (z0, z0 + 6), 2)
    for y0 in (-34, 14):
        bar(geo, ZINC, f, (-13, -10), (y0, y0 + 20), (-13, 13), 0.8)
    pair(f'{d.name}-check-strap-box', car(at_), geo, d.on, look=True)


# ---------------------------------------------------------------- Lock and latch

PAWL = size((14, -22), 'guessed', 'the pawl’s pin')
FORK = size({'arm': 17, 'open': 62}, 'guessed', 'latch fork: from its pin to the striker, and how far it turns')


def latch(face):
    """
    A lock's steel plates, its fork, and its pawl, drawn closed. `face` stands on the striker: x is where the striker leaves to, z the
    fork's axis. The slot points down and holds the striker, and turns toward x as the door leaves.
    """
    arm = FORK['arm']
    geo = Geo()
    plate = fillet(V([(-13, 40), (14, 40), (20, 32), (20, 8), (5, 8), (5, -8), (20, -8), (20, -32), (14, -38), (-13, -38)]), [6, 6, 6, 2, 2, 2, 2, 6, 6, 6])
    slab(geo, ZINC, plate, 2, shift(face, 0, 0, 14), bevel=0.4)
    slab(geo, ZINC, plate, 1.6, shift(face, 0, 0, -9), bevel=0.4)
    for x, v in ((-7, 34), (-7, -32), (14, 28)):
        lathe(geo, ZINC, [(4.5, -8), (4.5, 14.5), (3, 15)], shift(face, x, v), 14)
    for x, v in ((0, arm), PAWL):
        lathe(geo, STEEL, [(4, -9), (4, 16.5), (3, 17)], shift(face, x, v), 14)
    line = [(4.8, -arm + 1), (4.8, -26), (12, -24), (20, -16), (21, -4), (13, 6), (6, 13), (-6, 13), (-14, 6), (-17, -4), (-15, -19), (-10, -25), (-4.8, -26), (-4.8, -arm + 1), (-3.4, -arm + 4.4), (0, -arm + 5.4), (3.4, -arm + 4.4)]
    fork = slab(Geo(), STEEL, fillet(V(line), 1.6), 5, shift(face, 0, arm), holes=[circle(0, 0, 4.3, 16)], bevel=0.5)
    slab(fork, BLACK, fillet(V([(13, 6), (6, 13), (-6, 13), (-14, 6), (-12, -6), (12, -6)]), 2), 1.2, shift(face, 0, arm, 5), holes=[circle(0, 0, 4.6, 16)], bevel=0.3)
    pawl = slab(Geo(), STEEL, fillet(V([(-6, -6), (7, -7), (8, 5), (4, 12.4), (-0.6, 14.0), (-5, 6)]), 2), 5, shift(face, *PAWL), holes=[circle(0, 0, 4.3, 16)], bevel=0.5)
    return geo, fork, pawl


def lock(d):
    y = LATCH_Y[d.which]
    z = d.rear_z(y) + 40
    s0 = S(z, y, 24)
    m = upright(s0)
    # The body's striker: a loop of 8 mm wire on a plate.
    geo = Geo()
    if d.front:
        # It stands on the pillar's face, which looks forward, and its loop lies in the lock's slot.
        far = 36
        tube(geo, ZINC, [m @ Vector(p) for p in ((far, 0, 0), (3, 0, 0), (-4, 0, -1), (-8.5, 0, -6), (-8.5, 0, -15), (-4, 0, -20), (3, 0, -21), (far, 0, -21))], 4, step=3, n=10)
        bar(geo, ZINC, m, (far - 3, far + 1), (-17, 12), (-42, 9), 1)
        for v, w in ((4, -34), (-10, 1)):
            lathe(geo, ZINC, [(7, 0), (6, 2.5), (3, 3)], shift(m, far - 3, v, w) @ Matrix.Rotation(-math.pi / 2, 4, 'Y'), 16)
    else:
        tube(geo, ZINC, [m @ Vector(p) for p in ((-6, 0, -44), (-6, 0, -8), (-5, 0, -1), (0, 0, 0), (7, 0, 0), (12, 0, -1), (13, 0, -8), (13, 0, -44))], 4, step=3, n=10)
        bar(geo, ZINC, m, (-22, 28), (-20, 20), (-47, -43), 1)
        for x, v in ((-14, 10), (20, -10)):
            lathe(geo, ZINC, [(8, -43), (7, -40.5), (3, -40)], shift(m, x, v), 16)
    pair(f'{d.name}-striker', car(s0), geo)
    # The lock: a steel face with the slot, and the plastic case with motor and levers in front of it. `face`: x into the car, y up, z to the rear.
    face = turn(m, 90, 'Y')
    geo, fork, pawl = latch(face)
    high = 86 if d.front else 8
    bar(geo, GRAIN, m, (-120, -40), (-60, min(40, high)), (-44, -18), 4)
    bar(geo, GRAIN, m, (-23, -13), (-34, 36), (-15, 8), 3)
    bar(geo, GRAIN, m, (-46, -14), (-34, min(36, high)), (-32, -20), 3)
    if d.front:
        bar(geo, GRAIN, m, (-80, -40), (30, high), (-42, -20), 5)
    bar(geo, 'plastic-white', m, (-116, -44), (-54, min(34, high - 4)), (-47, -43), 2)
    lathe(geo, 'foam', [(15, 46), (15, 51), (9, 51)], turn(shift(m, -86, -30), 180, 'X'), 24)
    inner = lambda x, y, z=0: m.to_3x3() @ Vector((x, y, z))
    more.plug(geo, m @ Vector((-100, -58, -32)), inner(0, -1), inner(0, 0, 1), 30, 14, 26, ways=8)
    more.label(geo, turn(shift(m, -78, -16, -47.2), 180, 'Y'), 'unread-tag', 34)
    more.has(geo, 'molding', 'bolt')
    pair(f'{d.name}-lock', car(s0), geo, d.on)
    pair(f'{d.name}-lock-fork', car(s0 + [0, FORK['arm'], 0]), fork, d.on, look=True)
    pair(f'{d.name}-lock-pawl', face @ Vector((*PAWL, 0)), pawl, d.on, look=True)
    # The release lever, which the outer handle's rod and the inner handle's cable both pull.
    l = shift(m, -46, -72, -14)
    geo = Geo()
    for tip in ((-46, 6), (9, 8)):
        slab(geo, ZINC, capsule((0, 0), tip, 8, 6), 2, shift(l, 0, 0, -11), bevel=0.3)
    lathe(geo, ZINC, [(5, -13), (5, -7), (4, -6)], l, 14)
    pair(f'{d.name}-lock-release-lever', l @ Vector((0, 0, -10)), geo, d.on, look=True)
    d.release = m @ Vector((-92, -66, -22))
    d.cable_end = [m @ Vector((-124, high - 19, -32)), m @ Vector((-124, high - 10, -32))]
    turned_ = lambda t: round(min(FORK['open'], math.degrees(math.atan2((d.hinge[2] - z) * math.sin(math.radians(t)), FORK['arm']))), 2)
    points = [[t, turned_(t)] for t in (0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.3, 1.6, 2.0)]
    MOTION[d.which]['fork'] = [*points, [OPEN[d.which], points[-1][1]]]


# ---------------------------------------------------------------- Handles

INNER = {'front': size((436, 868), 'measured', 'front inner handle: off a photo of the lining'), 'rear': size((-485, 915), 'measured', 'rear inner handle: off a photo across the cabin, against the window’s corners, ± 20. The frame’s hole at z -322 in front of it is the upper speaker’s')}


def handles(d):
    """What's behind the outer handle, the rod to the lock, the inner handle, and its two cables."""
    _, y, z = ring(np.array([outside.HANDLES[d.name]]))[0][0]
    f = turn(F(z, y, 14), 3.3)
    geo = Geo()
    # Flat where the window passes behind it, and thicker beside the window, where the lever and the lock's cylinder are.
    bar(geo, GRAIN, f, (-118, 122), (-13, 13), (3, 10), 2)
    bar(geo, GRAIN, f, (113, 127), (-22, 22), (-18, 8), 2)
    bar(geo, GRAIN, f, (-122, -88), (-17, 17), (2, 10), 2)
    lathe(geo, STEEL, [(6, -24), (6, 6), (5, 7)], shift(f, 120, 9), 20)
    pair(f'{d.name}-handle-frame', f.translation, geo, d.on)
    # A lever in the frame turns the handle's pull into a push down on the rod.
    g = shift(f, 120, -26, -12)
    geo = Geo()
    bar(geo, GRAIN, g, (-3, 3), (-14, 0), (-3, 3), 1)
    bar(geo, GRAIN, g, (-3, 3), (-3, 3), (-12, 3), 1)
    lathe(geo, STEEL, [(4, -6), (4, 6), (3, 7)], turn(g, 90, 'Y'), 12)
    pair(f'{d.name}-handle-lever', g.translation, geo, d.on, look=True)
    if d.front:
        top, low = g @ Vector((0, -2, -12)), d.release
        drop, step = low - top, f.to_3x3() @ Vector((9, 0, 0))
        path = [top, top + drop * 0.3, top + drop * 0.36 + step, top + drop * 0.7 + step, top + drop * 0.76, low]
        pair(f'{d.name}-lock-rod', top, tube(Geo(), ZINC, path, 2, step=4, n=8), d.on, look=True)
    # The inner handle, in the lining.
    z, y = INNER[d.which]
    f = F(z, y, under_skin(d, z, y, True) + (5 if d.front else 0))
    corners = V([(-66, -30), (52, -38), (64, 34), (-50, 38)])
    geo = slab(Geo(), GRAIN, fillet(corners, 9), 3, shift(f, 0, 0, 8), bevel=0.6)
    for a, b in zip(corners, corners[1:] + corners[:1]):
        e = (b - a).normalized()
        loft(geo, GRAIN, [[f @ Vector((*(a + (b - a) * t + Vector((e.y, -e.x)) * s), h)) for s, h in ((0, 10), (0, -5), (3, -5), (3, 10))] for t in (0.0, 1.0)])
    pair(f'{d.name}-inner-handle-bowl', f.translation, geo, d.on)
    rows = []
    for t in np.linspace(0, 1, 12):
        w, h = 9 + 7 * t**2, 3 - 4 * math.sin(math.pi * min(1, t * 1.1))
        rows.append([f @ Vector((-52 + 96 * t, -8 + w * a, h + b)) for a, b in ((-1, -1), (-0.8, -4), (0.8, -4), (1, -1), (0.9, 2), (-0.9, 2))])
    pair(f'{d.name}-inner-handle', f @ Vector((-48, -8, 2)), loft(Geo(), 'chrome', rows), d.on, look=True)
    geo = bar(Geo(), BLACK, f, (-50, -22), (15, 32), (-7, 3), 2)
    bar(geo, 'label-red', f, (-32, -25), (18, 29), (-7.5, -6.9), 0.1)
    pair(f'{d.name}-inner-lock-knob', f @ Vector((-46, 24, -2)), geo, d.on, look=True)
    for k, name in enumerate(('cable', 'lock-cable')):
        start, end = f @ Vector((-40 + 6 * k, -12 + 30 * k, 12)), d.cable_end[k]
        a, b = car(S(z - 95, y + 28 - 20 * k, 79)), car(S(z - 215, y + 12 - 20 * k, 77))
        path = [start, f @ Vector((26, -4 + 18 * k, 28)), a, b, end + Vector((-55, 0, 0)), end]
        geo = tube(Geo(), 'rubber', path, 2.6, step=9, n=8)
        line = spline(path, 9)
        i = min(range(len(line)), key=lambda j: (line[j] - (a + b) / 2).length)
        tube(geo, 'foam', line[max(0, i - 4) : i + 5], 6, step=9, n=10)
        pair(f'{d.name}-{name}', start, geo, d.on)


# ---------------------------------------------------------------- Lining


def photo(x, y):
    """The front lining's own photo, in pixels, to z and y: it's straight on, and its edges are the door's."""
    return -88 + (x - 68) * 1.083, 337 + (715 - y) * 1.083


# The armrest's upper edge: rear, middle, front. The rear lining is only in a drawing: the same style, set by the frame's holes.
SHELF = {'front': [photo(115, 315), photo(365, 305), photo(735, 285)], 'rear': [(-1015, 812), (-720, 800), (-262, 836)]}
FIELDS = {
    'front': {
        'grille': [photo(*p) for p in ((716, 440), (745, 402), (800, 388), (850, 392), (880, 440), (897, 610), (716, 590))],
        'pocket': [photo(*p) for p in ((372, 372), (450, 498), (560, 560), (690, 588), (700, 470), (690, 400))],
        'insert': [photo(*p) for p in ((100, 150), (500, 123), (365, 303), (112, 312))],
    },
    'rear': {
        'grille': [(-228, 660), (-250, 695), (-330, 705), (-372, 680), (-385, 470), (-228, 440)],
        'pocket': [(-800, 730), (-690, 590), (-560, 510), (-400, 470), (-392, 640), (-430, 740)],
        'insert': [(-1055, 1040), (-560, 1010), (-700, 812), (-1040, 818)],
    },
}
LAMP = [photo(*p) for p in ((318, 644), (318, 676), (388, 676), (388, 644))]


CLIPS = {'front': [(842, 800), (835, 640), (842, 470), (790, 372), (560, 352), (380, 352), (110, 372), (-48, 560), (-52, 800)], 'rear': [(p[2], p[1]) for p in SEEN['rear-door clips']]}


def lining(d):
    name, top = d.name, SHELF[d.which]
    (za, ya), (zm, ym), (zb, yb) = top
    shelf = poly([*top, (zb - 12, yb - 40), (zb - 90, yb - 84), (zm, ym - 66), (za, ya - 58)])
    line = poly(top)
    line = line[np.argsort(line[:, 0])]
    z, y = INNER[d.which]
    grille, pocket, insert = (even(rounded(poly(FIELDS[d.which][k]), r), 9, True) for k, r in (('grille', 26), ('pocket', 40), ('insert', 14)))
    edge = 100 if d.front else 82
    rest = Step(shelf, 50, 5, 22)

    def under(uv):
        """The armrest falls back to the field: its lower side is slanted."""
        t = np.clip((np.interp(uv[:, 0], *line.T) - uv[:, 1]) / 62, 0, 1)
        return -44 * t * t * (3 - 2 * t) * np.clip(rest.far(uv) / 5, 0, 1)

    main = Step(d.inset(43, edge + 4, -6), d.lining - 58, 34 if d.front else 16, 40)
    field = Relief(
        58,
        # From under the belt's lip out to the field.
        main,
        *(Within(one, main) for one in slim(d)),
        rest,
        Along(under),
        Step(pocket, -9, 14, 0),
        Step(grille, 7, 7, 0),
        Step(insert, 2.5, 5, 0),
        # Over the lifter's motor it's thicker.
        Step(poly(MOTOR[d.which]), MOTOR_ROOM[d.which] - 2, 26, 20),
        Along(lambda uv: 8 * np.exp(-(((uv[:, 1] - 440) / 110) ** 2))),
    )

    us = np.linspace(u_of(max(zb, za) + 260), u_of(min(za, zb) - 200), 40)
    cap = np.vstack([np.stack([us, belt(np.stack([us, us], 1)) - 58 - 0.04 * np.abs(us - u_of(d.middle))], 1), [[us[-1], 1400], [us[0], 1400]]])
    field.steps = (*field.steps, Step(cap, 1.5, 4, 0))

    def cover(uv):
        soft = inside(insert, uv) | inside(cap, uv)
        return [LEATHER if s else GRAIN for s in soft]

    holes = [poly([(z + 69, y - 34), (z + 54, y + 42), (z - 67, y + 37), (z - 55, y - 42)]), moved(ring, grille, 9)] + ([poly(LAMP)] if d.front else [])
    geo = relief(Geo(), ring, cover, d.inset(39, edge, -5), field, 2.5, holes=holes, grid=15, corner=30, hem=3)
    # What isn't seen: posts for the clips, and ribs behind the armrest.
    for z_, y_ in CLIPS[d.which]:
        q = F(z_, y_, under_skin(d, z_, y_, True) - 2)
        lathe(geo, GRAIN, [(9, 0), (6, 1), (6, 7), (4, 8)], q, 16)
    for t in np.linspace(0.12, 0.88, 12):
        z_ = za + (zb - za) * t
        y_ = np.interp(z_, [za, zm, zb], [ya, ym, yb]) - 30
        bar(geo, GRAIN, F(z_, y_, d.lining), (-0.7, 0.7), (-6, 22), (-2, 5), 0.2)
    more.has(geo, 'molding', 'bosses', 'ribs')
    pair(f'{name}-lining', car(d.hinge), geo, d.on)
    # The speaker's grille: a net of thin bars.
    inner = moved(ring, grille, 7)
    low, high = inner.min(0), inner.max(0)
    geo = Geo()
    for tilt in (0.6, -0.6):
        for c in np.arange(low[0] - 300, high[0] + 300, 6.0):
            v = np.arange(low[1], high[1], 5.0)
            net = np.stack([c + tilt * (v - low[1]), v], 1)
            ends = np.flatnonzero(np.diff(np.r_[False, inside(inner, net), False].astype(int)))
            for i0, i1 in zip(ends[::2], ends[1::2]):
                if i1 - i0 > 3:
                    some = net[[*range(i0, i1 - 1, 5), i1 - 1]]
                    p, n, *_ = ring(some, -(d.lining + 11))
                    loft(geo, GRAIN, [[car(a + b * k + np.array([0, 0, s])) for s, k in ((-0.9, 0), (0.9, 0), (0.9, 1.4), (-0.9, 1.4))] for a, b in zip(p, n)])
    pair(f'{name}-speaker-grille', car(ring(np.array([inner.mean(0)]), -d.lining)[0][0]), geo, f'{name}-lining')
    armrest(d)
    if d.front:
        zc, yc = np.mean(LAMP, 0)
        f = F(zc, yc, float(field(np.array([U(zc, yc)]))[0]) + 2.5)
        geo = bar(Geo(), 'lamp-clear', f, (-37, 37), (-16.5, 16.5), (-1, 2), 0.6)
        bar(geo, BLACK, f, (-34, 34), (-14, 14), (2, 16), 2)
        more.plug(geo, f @ Vector((30, 0, 9)), f.to_3x3() @ Vector((1, 0, 0)), f.to_3x3() @ Vector((0, 0, 1)), 12, 8, 16, ways=2)
        pair(f'{name}-courtesy-lamp', f.translation, geo, f'{name}-lining')


def armrest(d):
    """The plate on the armrest with its switches, and the rear doors' sunshade."""
    name = d.name
    (za, ya), (zm, ym), (zb, yb) = SHELF[d.which]
    # In front the lifter's arms pass right behind.
    IN = 13 if d.front else 0
    zs = np.linspace(zb - 26, zm + (10 if d.front else 60), 26)
    p, n, *_ = ring(np.array([U(z, np.interp(z, [za, zm, zb], [ya, ym, yb])) for z in zs]), -(d.lining + 3))
    up_ = np.array([0, 1.0, 0])
    rows = []
    for i in range(len(p)):
        t = i / (len(p) - 1)
        reach = 45 * min(1, 0.45 + 2.2 * t) * min(1, 1 - 2 * (t - 0.9))
        rows.append([car(p[i] - n[i] * (s + IN) + up_ * h) for s, h in ((0, 1), (0, 7), (reach - 3, 7), (reach, 4), (reach, 1))])
    pair(f'{name}-armrest-plate', car(p.mean(0)), loft(Geo(), BLACK, rows), f'{name}-lining')

    def key(i, s):
        """x to the front, z up."""
        way = car(p[i - 1] - p[i + 1]).normalized()
        across = Vector((0, 0, 1)).cross(way)
        return frame_(car(p[i] - n[i] * (s + IN) + up_ * 9.5), way, across)

    # Four window switches for the driver, one for everybody else.
    sets = {'left': [(8, 12), (8, 32), (12, 12), (12, 32)] if d.front else [(9, 22)], 'right': [(9, 22)]}
    for hand in HANDS:
        spots = sets[hand]
        four = len(spots) > 1
        i0, i1 = min(i for i, _ in spots) - 1, max(i for i, _ in spots) + 1
        m = key((i0 + i1) // 2, 22)
        half, wide = float(np.linalg.norm(p[i1] - p[i0])) / 2 - 3, 21 if four else 13
        geo = bar(Geo(), GRAIN, m, (-half, half), (-wide, wide), (-28, -1.8), 1.5)
        if four:
            # The window lock and the door lock, behind the four.
            for s in (12, 32):
                bar(geo, BLACK, key(16, s), (-8, 8), (-7.5, 7.5), (-6, 1.5), 1)
        more.plug(geo, m @ Vector((half - 6, 0, -22)), m.to_3x3() @ Vector((1, 0, 0)), m.to_3x3() @ Vector((0, 0, -1)), 20, 10, 20, ways=8 if four else 4)
        pair(f'{name}-window-switch', m.translation, geo, f'{name}-lining', hands=(hand,))
        for k, (i, s) in enumerate(spots, 1):
            m = key(i, s)
            geo = loft(Geo(), BLACK, [[m @ Vector((x, a, c)) for a, c in ((-9, -3), (9, -3), (9, h), (7.6, h + 1), (-7.6, h + 1), (-9, h))] for x, h in ((-13, 3.4), (-8, 2.6), (2, 2.2), (9, 3), (13, 4.5))])
            pair(f'{name}-window-key', m.translation, geo, f'{name}-window-switch', look=True, hands=(hand,), tail=f'-{k}' if four else '')
    if d.front:
        return
    rows = []
    for z in np.linspace(-300, -1040, 24):
        q, n, *_ = ring(np.array([U(z, d.belt_y(z) + 1)]))
        rows.append([car(q[0] - n[0] * s + up_ * h) for s, h in ((52, -4), (52, 5), (56, 8), (70, 6), (72, 0), (70, -4))])
    pair(f'{name}-sunshade-case', car(S(-670, d.belt_y(-670), 60)), loft(Geo(), GRAIN, rows), f'{name}-lining')
    m = upright(S(-670, d.belt_y(-670) + 9, 62))
    pair(f'{name}-sunshade-pull', m.translation, bar(Geo(), GRAIN, m, (-22, 22), (-1, 11), (-3, 3), 1.5), f'{name}-lining')


def speaker(d):
    z, y, a, b = SPEAKER[d.which]
    f = F(z, y, under_skin(d, z, y) + (4 if d.front else 1))
    wide = f @ Matrix.Diagonal((a / 88, b / 88, 1, 1))
    back = turn(f, 180, 'X') @ Matrix.Diagonal((a / 88, b / 88, 1, 1))
    geo = Geo()
    # Its ring on the frame, the cone, and basket and magnet toward the outside of the car.
    revolve(geo, GRAIN, [(74, 1), (95, 1), (95, 4), (90, 6), (76, 6)], back, 56)
    lathe(geo, 'rubber', [(77, 5), (71, 9), (66, 6)], back, 48)
    lathe(geo, BLACK, [(66, 6), (24, -12), (22, -8), (8, -4)], back, 48)
    lathe(geo, GRAIN, [(82, 1), (76, 8), (40, 30), (33, 32)], wide, 48)
    lathe(geo, STEEL, [(33, 28), (33, 42), (30, 44)], f, 36)
    for t in np.linspace(math.pi / 4, 2.25 * math.pi, 4, endpoint=False):
        lathe(geo, ZINC, [(3, 4), (3, 6.4), (2, 7)], shift(back, *polar(t, 91)), 12)
    more.plug(geo, f @ Vector((26 * a / 88, 40 * b / 88, 26)), f.to_3x3() @ Vector((1, 0.4, 0)), f.to_3x3() @ Vector((0, 0, 1)), 14, 9, 18, ways=2)
    pair(f'{d.name}-speaker', f.translation, geo, d.on)


def film(d):
    """The sheet that keeps rain and drafts behind the lining."""
    front = [(790, 690), (810, 905), (640, 940), (330, 960), (30, 985), (-10, 850), (5, 560), (40, 400), (190, 350), (330, 360), (520, 470), (625, 640)]
    loop = poly(front) if d.front else ring.onto(SEEN['rear-door film'])
    # In front it lies on the frame everywhere, so that its butyl touches.
    field = Relief(8 + 1.6, *d.frame_steps) if d.front else Relief(d.deep + 3.5, Step(poly(MOTOR[d.which]), MOTOR_ROOM[d.which], 22, 20))
    geo = relief(Geo(), ring, 'plastic-tank', loop, field, 0.4, grid=18 if d.front else 50, corner=30, step=10 if d.front else 20)
    # The line of black butyl that holds it, without a break.
    line = even(rounded(moved(ring, loop, 5), 26), 12, True)
    rows = [[car(q) for q in ring(moved(ring, line, by), -(field(line) + deep))[0]] for by, deep in ((-3.5, -0.1), (3.5, -0.1), (2.5, -3.0), (-2.5, -3.0))]
    n = len(line)
    geo.add([q for row in rows for q in row], [(k * n + i, k * n + (i + 1) % n, ((k + 1) % 4) * n + (i + 1) % n, ((k + 1) % 4) * n + i) for k in range(4) for i in range(n)], 'rubber', sharp=40)
    pair(f'{d.name}-film', car(ring(np.array([loop.mean(0)]), -d.deep)[0][0]), geo, d.on)


def lining_fasteners(d):
    """What holds the lining: clips along its edge, a screw behind the handle, and one below the grip."""
    for k, (z, y) in enumerate(CLIPS[d.which], 1):
        p, n, *_ = ring(np.array([U(z, y)]), -(under_skin(d, z, y) + 1))
        for hand in HANDS:
            standard(f'{d.name}-lining-clip-{hand}-{k}', f'{d.on}-{hand}', car(p[0]), 'panel-clip-9046709206', car(-n[0]))
    z, y = INNER[d.which]
    _, (zm, ym), _ = SHELF[d.which]
    for k, (a, b, deep) in enumerate(((z - 30, y + 2, under_skin(d, z - 30, y + 2, True) - 8), (zm + 20, ym - 24, d.lining + 20)), 1):
        p, n, *_ = ring(np.array([U(a, b)]), -deep)
        for hand in HANDS:
            full = f'{d.name}-lining-screw-{hand}-{k}'
            node(full, f'{d.on}-{hand}', car(p[0]))
            standard(f'look-{full}', full, car(p[0]), 'screw-9356855016', car(-n[0]))


MAKERS = (inner_frame, impact_beam, lifter, channels, seals, hinges, strap, lock, handles, lining, speaker, film, lining_fasteners)


def build():
    begin((0, 0, 0))
    node('doors', **FROM)
    node('doors-right').scale = (-1, 1, 1)
    for which in ('front', 'rear'):
        d = Door(which)
        for hand in HANDS:
            node(f'{d.on}-{hand}', 'doors' if hand == 'left' else 'doors-right', car(d.hinge))
        for make in MAKERS:
            make(d)


if __name__ == '__main__':
    build()
    with open(os.path.join(FOLDER, 'motion.json'), 'w', encoding='utf8') as file:
        file.write(json.dumps(MOTION, separators=(',', ':')).replace('],"', '],\n"').replace('},', '},\n') + '\n')
    finish(os.path.join(FOLDER, 'doors.glb'))
