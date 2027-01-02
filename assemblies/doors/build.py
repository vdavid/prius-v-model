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
sys.path.insert(0, FOLDER)
sys.path.insert(0, os.path.join(FOLDER, '../body'))
sys.path.insert(0, os.path.join(FOLDER, '../../blender'))
from kit import *  # noqa: E402, F403
from kit import aimed, frame as frame_  # noqa: E402
from shape import *  # noqa: E402, F403
import details as more  # noqa: E402
import linings  # noqa: E402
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
MEANT = [(f'{one}-door-{a}', f'{one}-door-{b}') for one in ('front', 'rear') for a, b in (('lining-', 'window-switch'), ('armrest-plate', 'window-switch'), ('lining-', 'lining-clip'), ('lining-', 'armrest-plate'), ('lining-', 'mirror-switch'), ('armrest-plate', 'mirror-switch'), ('inner-frame', 'lining-clip'), ('window-switch', 'window-key'), ('belt-seal', 'lining-'), ('lifter-base', 'window-motor'), ('hinge-', 'hinge-'), ('hinge-', 'inner-frame'), ('check-strap', 'inner-frame'), ('check-strap', 'check-strap'), ('sunshade', 'sunshade'), ('lock', 'lock-rod'), ('lock-wheel', 'lock-worm'), ('lock-lever', 'lock-wheel'), ('lock-seal', 'lock-lid'), ('lock-motor', 'lock-worm'), ('lock-link', 'lock-release-lever'), ('lock-cable', 'lining-'), ('lining-', 'courtesy'))] + [(f'look-{one}-door-hinge', f'{one}-door-hinge') for one in ('front', 'rear')] + [(f'look-{one}-door-window-key', f'{one}-door-{b}') for one in ('front', 'rear') for b in ('window-switch', 'armrest-plate', 'lining-')] + [(f'look-{one}-door-check-strap', f'{one}-door-{b}') for one in ('front', 'rear') for b in ('inner-frame',)] + [(f'look-{one}-door-check-strap', f'look-{one}-door-check-strap') for one in ('front', 'rear')] + [(f'look-{one}-door-hinge', f'{one}-door-inner-frame') for one in ('front', 'rear')] + [(f'look-{one}-door-window', f'{one}-door-{b}') for one in ('front', 'rear') for b in ('glass-run', 'belt-seal')] + [(f'look-{one}-door-window', f'look-{one}-door-lifter-rail') for one in ('front', 'rear')]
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
HINGE_Y = {'front': size((762, 440), 'guessed', 'front hinges: by the drawing, ± 40. The upper one as high as the door is thick enough for it'), 'rear': size((790, 500), 'measured', 'rear hinges: by the drawing, ± 40, and the upper one where the door is thick enough for it. The lower one 35 higher than there, by David’s photo of the pillar')}
CHECK_Y = size({'front': 670, 'rear': 680}, 'guessed', 'check straps, by the drawing, ± 40')
SPEAKER = {'front': size((735, 520, 88, 112), 'guessed', 'front speaker: an oval, by the drawing and the lining’s grille'), 'rear': size((-288, 531, 76, 76), 'measured', 'rear speaker: its hole')}
OPEN = {'front': 58, 'rear': 68}
BEAM = size({'front': ((840, 490), (-62, 398)), 'rear': ((-222, 560), (-985, 500))}, 'guessed', 'impact beams: from below the upper hinge to the lock’s side. Toyota only says that they are there, and of hot-pressed steel in front')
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
    if d.front:
        # For the mirror's bolts, wires, and plug (assemblies/door-mirrors). The real frame has one for each.
        out.append(ring.onto([[790, 938, 868]])[0] + np.stack([30 * np.cos(t), 33 * np.sin(t)], 1))
    return out


class Within(Step):
    """A step that counts only as far as another one has gone down, so that a rim keeps its depth."""

    def __init__(self, step, main):
        self.__dict__.update(step.__dict__)
        self.step, self.main = step, main

    def __call__(self, uv):
        return self.step(uv) * np.clip(self.main(uv) / self.main.by, 0, 1)


class Upright(Step):
    """
    Less depth above the door's shoulder. There the skin leans 60 to 80 mm into the car, and a sheet at a fixed depth behind it would stand out as far as the
    armrest. A real lining is nearly upright there, as photos of the cabin show, so the frame behind it has to be, too.
    """

    def __init__(self, low, share, most):
        super().__init__(poly([(1000, low), (1000, 1200), (-1400, 1200), (-1400, low)]), -most, 20, 4)
        self.low, self.share, self.most = low, share, most

    def __call__(self, uv):
        at = ring(uv)[0][:, 0]
        foot_ = ring(np.stack([uv[:, 0], np.full(len(uv), self.low)], 1))[0][:, 0]
        way = np.where(uv[:, 1] > self.low, np.maximum(foot_ - at, 0), 0) * self.share
        return -self.most * np.tanh(way / self.most)


def slim(d):
    """In front, frame and lining are only that deep around the lifter: above it lie its arms alone, and beside the dashboard's end nothing, so that its vents stay free."""
    if not d.front:
        return [Upright(850, 0.8, 44)]
    return [Upright(850, 0.8, 52), Step(poly([(1000, 808), (1000, 1100), (-250, 1100), (-250, 778)]), min(0, max(DEEP, 126) - d.deep), 26, 20), Step(poly([(1000, 812), (1000, 1100), (612, 1100), (612, 812)]), max(min(0, DEEP - 132), 80 - d.deep), 30, 20),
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
    window_frame(d, geo)
    # The outer panel's hem is welded to it all around, and the hinges' plates sit on nuts.
    hem = d.inset(17, 17, -3)
    hem = even(hem[hem[:, 1] < belt(hem) - 40], 42)
    q, n, *_ = ring(hem, -9.2)
    for one, way in zip(q, n):
        more.spot_welds(geo, [car(one)], car(-way), 1.0, PAINT)
    more.has(geo, 'pressing', 'beads', 'holes')
    pair(f'{d.name}-inner-frame', car(d.hinge), geo, d.on)


def window_frame(d, geo):
    """The bent sheet around the window, from the outer frame's edge in to where the door's seal sits. Without it, rain ran between the window's rubber and the seal into the cabin."""
    base = even(rounded(d.seal, 70, 9), 14, True)
    good = base[:, 1] > belt(base) + 6
    start = int(np.flatnonzero(good & ~np.roll(good, 1))[0])
    some = [(start + k) % len(base) for k in range(int(good.sum()))]
    section = ((5, 9), (5.6, RIM), (31, RIM - 1.2), (31, RIM), (4.4, RIM + 1.2), (3.8, 9))
    lines = [ring(moved(ring, base, by), -deep)[0] for by, deep in section]
    loft(geo, PAINT, [[car(line[i]) for line in lines] for i in some])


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
    # Beside the front door's lock the run and its guide have no outer leg to speak of: that's where the lock's steel face begins.
    slim_ = np.array([d.front and i < half and LATCH_Y['front'] - 75 < line[i][1] < LATCH_Y['front'] + 115 for i in range(len(p))])
    rows = lambda shape, some: [[car(p[i] + away[i] * s + n[i] * (min(h, 0.4) if slim_[i] else h)) for s, h in shape] for i in some]
    run = [(-7, 4), (9, 4), (9, -9), (-7, -9), (-7, -6.2), (3, -6.2), (3, 1.6), (-7, 1.6)]
    guide = [(9.4, 6), (11, 6), (11, -11), (1, -11), (1, -9.6), (9.4, -9.6)]
    # Its outer lip reaches the frame, which follows the skin: the glass is up to 12 mm deeper in places, since it has to slide on one curve.
    lip = np.where(line[:, 1] > belt(line), np.clip(((ring(line)[0] - p) * n).sum(1) - 5, 4, 15), 4)
    outer = [[car(p[i] + away[i] * s + n[i] * ((0.3 if slim_[i] else lip[i]) if h == 4 else min(h, -0.4) if slim_[i] else h)) for s, h in run] for i in range(len(p))]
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
        if not d.front and not on_body:
            # Between the hinges and the rubber of the window's front edge, all the way up.
            front = 71
        loop[:, 0] = np.maximum(loop[:, 0], edge + by + (front - by) * soft * (soft > 0))
        above = loop[:, 1] > belt(loop) - 30
        loop[above] = even(rounded(frame, 40), 13, True)[above]
        loop = even(loop, 13, True)
        edge = d.front_u(loop[:, 1])
        cross = 0
        if not d.front and not on_body:
            # Deeper behind the check strap's box, and behind the lock's pawl.
            cross = 3.4 * np.exp(-(((loop[:, 1] - CHECK_Y['rear']) / 42) ** 2)) * (loop[:, 0] < edge + 160) + 1.8 * np.exp(-(((loop[:, 1] - 876) / 36) ** 2)) * (loop[:, 0] > edge + 500)
        if on_body and d.front:
            # Along the roof's rail the flange lies nearly flat, and from a seat one would look over the seal at bare steel. There it sits lower and further out.
            high = np.clip((loop[:, 1] - belt(loop) - 30) / 60, 0, 1)
            cross = -4 * high
            loop[:, 1] -= 3.6 * high
        if d.front and not on_body:
            # Clear of the rear door's front corner, which it passes as this door begins to open.
            loop[:, 0] -= 5 * np.exp(-(((loop[:, 1] - 952) / 45) ** 2)) * (loop[:, 0] > edge + 500)
        q, *_ = ring(loop, -(deep + cross + (pillar_face(loop) if on_body and d.front else 0)))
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
        bar(geo, PAINT, m, (-66 if d.front else -58, 2), (-36, 36), (-48, -44), 1.2)
        pair(f'{d.name}-hinge-{name}-body-half', car([x, y, z]), geo)
        # Two bolts for each half.
        for kind, on_, spots, way in (('door', d.on, ((11, 20, -6), (11, -20, -16)), (-1, 0, 0)), ('body', None, ((-52 if d.front else -48, 20, -44), (-30 if d.front else -45, -20, -44)), (0, 0, 1))):
            for k, spot in enumerate(spots, 1):
                at_ = m @ Vector(spot)
                geo = Geo()
                w = m.to_3x3() @ Vector(way)
                side_ = m.to_3x3() @ Vector((0, 1, 0))
                fastener(geo, frame_(at_, side_, w.cross(side_)), 12, 6, 8, 20, 17)
                pair(f'{d.name}-hinge-{kind}-bolt', at_, geo, on_, look=True, tail=f'-{name}-{k}')


STRAP = size({'body': (-36, 8), 'box': {'front': (-14, -42), 'rear': (-17, -31)}, 'long': 86}, 'guessed', 'check strap: its pivot on the body and its box in the door, from the hinge, as (left, front), and its length')


def strap(d):
    y = CHECK_Y[d.which]
    x, _, z = d.hinge
    b, box_ = np.array(STRAP['body'], float), np.array(STRAP['box'][d.which], float)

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
        bar(geo, ZINC, f, (-10, 16), (y0, y0 + 12.5), (-15 if d.front else -7, 15), 2)
    for z0 in (-17 if d.front else -8, 11):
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
    # The upper one stands clear of the fork's tail, which passes it when the door opens.
    for x, v, r in ((-7.8, 36.2, 3.8), (-7, -32, 4.5), (14, 28, 4.5)):
        lathe(geo, ZINC, [(r, -8), (r, 14.5), (r - 1.5, 15)], shift(face, x, v), 14)
    for x, v in ((0, arm), PAWL):
        lathe(geo, STEEL, [(4, -9), (4, 16.5), (3, 17)], shift(face, x, v), 14)
    line = [(4.8, -arm + 1), (4.8, -26), (12, -24), (20, -16), (21, -4), (13, 6), (6, 13), (-6, 13), (-14, 6), (-17, -4), (-15, -19), (-10, -25), (-4.8, -26), (-4.8, -arm + 1), (-3.4, -arm + 4.4), (0, -arm + 5.4), (3.4, -arm + 4.4)]
    fork = slab(Geo(), STEEL, fillet(V(line), 1.6), 5, shift(face, 0, arm), holes=[circle(0, 0, 4.3, 16)], bevel=0.5)
    slab(fork, BLACK, fillet(V([(13, 6), (6, 13), (-6, 13), (-14, 6), (-12, -6), (12, -6)]), 2), 1.2, shift(face, 0, arm, 5), holes=[circle(0, 0, 4.6, 16)], bevel=0.3)
    pawl = slab(Geo(), STEEL, fillet(V([(-6, -6), (7, -7), (8, 5), (4, 12.4), (-0.6, 14.0), (-5, 6)]), 2), 5, shift(face, *PAWL), holes=[circle(0, 0, 4.3, 16)], bevel=0.5)
    return geo, fork, pawl


def works(d, m, o, high):
    """
    What's inside the lock's case, by the photos' outside and how such locks work: a motor whose worm turns a wheel, the lever that the wheel or the
    inside knob swings, a link that this lever moves out of the way, and the switch that tells the car. Between `o` - 44, its lid, and `o` - 18.
    """
    y0 = -46
    # The motor lies along the case's floor. Its worm turns the wheel above it.
    geo = Geo()
    can = turn(shift(m, -112.6, y0, o - 31), 90, 'Y')
    lathe(geo, ZINC, [(8.4, 0), (8.6, 0.6), (8.6, 24), (8, 25), (3, 25), (3, 26.6), (0.1, 26.6)], can, 24)
    lathe(geo, BLACK, [(7, -2), (7, 0.2)], can, 18)
    for v in (-4, 4):
        bar(geo, 'copper', m, (-116.4, -114.4), (y0 + v - 1, y0 + v + 1), (o - 32, o - 30), 0.2)
    more.has(geo, 'pressing', 'holes', 'letters', 'plug')
    pair(f'{d.name}-lock-motor', m @ Vector((-102, y0, o - 31)), geo, d.on)
    geo = Geo()
    lathe(geo, BLACK, [(1.6, 25), (1.6, 28), (3, 28.4), (3, 53), (1.6, 53.4), (1.6, 56)], can, 14)
    pitch = math.pi * 1.25
    more.skin(geo, BLACK, more.along([can @ Vector((3.4 * math.cos(t), 3.4 * math.sin(t), 30 + pitch * t / (2 * math.pi))) for t in np.linspace(0, 2 * math.pi * 21 / pitch, 60)], 1.6), 1.05, 6)
    more.has(geo, 'teeth')
    pair(f'{d.name}-lock-worm', m @ Vector((-76, y0, o - 31)), geo, d.on, look=True)
    wheel = shift(m, -76, y0 + 4.2 + 14.6, o - 31)
    geo = Geo()
    n = 24
    edge = [Vector((r * math.cos(2 * math.pi * (k + f) / n), r * math.sin(2 * math.pi * (k + f) / n))) for k in range(n) for f, r in ((-0.22, 13.6), (-0.1, 15.6), (0.1, 15.6), (0.22, 13.6))]
    slab(geo, 'plastic-white', edge, 5, shift(wheel, 0, 0, -2.5), holes=[circle(0, 0, 2.6, 14)], bevel=0.3)
    # Its pin swings the lever, from out of the middle.
    lathe(geo, 'plastic-white', [(2.6, 2), (2.6, 8), (2, 8.6), (0.1, 8.6)], shift(wheel, 0, 9), 14)
    more.has(geo, 'teeth', 'molding')
    pair(f'{d.name}-lock-wheel', wheel.translation, geo, d.on, look=True)
    # The lock's lever: a fork around the wheel's pin, a tail to the link, and the arm that the inside knob's cable pulls.
    pin = Vector((-52, y0 + 30))
    l = shift(m, pin.x, pin.y, o - 25)
    geo = Geo()
    fork = [(4, 5), (-8, 6), (-20, 4), (-33, 9), (-34, 5.6), (-22, 0), (-33, -5.6), (-32, -9), (-20, -5), (-6, -5), (-3, -16), (3, -16), (5, -4)]
    slab(geo, BLACK, fillet(V(fork), 1.2), 3, shift(l, 0, 0, 0), holes=[circle(0, 0, 2.4, 14)], bevel=0.3)
    lathe(geo, BLACK, [(4.6, 0), (4.6, 5)], l, 16)
    more.has(geo, 'molding', 'holes')
    pair(f'{d.name}-lock-lever', l.translation, geo, d.on, look=True)
    # The switch that says whether it's locked, and the two brass tracks that lead from motor and switch to the plug.
    geo = Geo()
    bar(geo, BLACK, m, (-57, -47), (y0 - 4, y0 + 4), (o - 36, o - 28), 0.8)
    bar(geo, 'label-red', m, (-54, -50), (y0 + 4, y0 + 5.4), (o - 34, o - 30), 0.4)
    for k in range(4):
        tube(geo, 'copper', [m @ Vector(p) for p in ((-114 + 5 * k, y0 - 13, o - 21), (-114 + 5 * k, y0 - 9.6, o - 21), (-96 + 10 * k, y0 - 9.6, o - 21), (-96 + 10 * k, y0 - 4, o - 21))], 0.7, step=4, n=5)
    more.has(geo, 'plug', 'molding', 'letters', 'bosses')
    pair(f'{d.name}-lock-switch', m @ Vector((-49, y0, o - 32)), geo, d.on)


def lock_case(d, m, o, high):
    """The black tray that carries it all, and the white lid that keeps the window's water out."""
    top = min(8, high)
    outline = [(-120, -60), (-40, -60), (-40, high), (-66, high), (-82, 34), (-120, 30)] if d.front else [(-120, -60), (-40, -60), (-40, top), (-120, top)]
    loop = fillet(V(outline), [10, 8, 13, 13, 12, 10] if d.front else 9, 5)
    tray = Geo()
    deep = turn(shift(m, 0, 0, o - 18), 180, 'Y')
    flip = lambda pts: [Vector((-p.x, p.y)) for p in pts][::-1]
    # Seen from the lid: a floor with a wall around it.
    slab(tray, GRAIN, loop, 1.8, shift(m, 0, 0, o - 19.8), bevel=0.4)
    ring_, inner_ = loop, more.grown(loop, -1.8)
    loft(tray, GRAIN, [[m @ Vector((p.x, p.y, z)) for p in one] for one, z in ((ring_, o - 19), (ring_, o - 40), (inner_, o - 40), (inner_, o - 19))], (False, False))
    for x, y in ((-115.6, -56), (-46, -54), (-46, top - 7), (-114, top - 7)):
        more.boss(tray, GRAIN, turn(shift(m, 0, 0, o - 19), 180, 'Y'), -x, y, 19, 2.2, 4.2)
    for a, b in (((-100, -58), (-100, -40)), ((-70, -58), (-70, -52)), ((-116, -30), (-96, -30))):
        more.rib(tray, GRAIN, deep, (-a[0], a[1]), (-b[0], b[1]), 9, 1.2, 1.6)
    lathe(tray, GRAIN, [(2.4, 1), (2.4, 15), (0.1, 15)], turn(shift(m, -76, -27.2, o - 19), 180, 'Y'), 14)
    lathe(tray, GRAIN, [(2.2, 1), (2.2, 8), (0.1, 8)], turn(shift(m, -52, -16, o - 19), 180, 'Y'), 14)
    lid = Geo()
    cap = turn(shift(m, 0, 0, o - 41), 180, 'Y')
    more.body(lid, 'plastic-tank', cap, flip(more.grown(loop, 0.8)), -3, 4.6, 3, draft=4, wall=1.3, steps=3)
    more.rib(lid, 'plastic-tank', cap, (112, -46), (50, -46), 1.2, 3, 4.4)
    for x, y in ((-114, -30), (-80, -60.6), (-46, -30)):
        more.clip(lid, 'plastic-tank', shift(m, x, y, o - 38), wide=5, long=6)
    more.has(lid, 'molding', 'clips', 'ribs')
    return tray, lid


def lock(d):
    y = LATCH_Y[d.which]
    # The front one right behind the window's rear guide.
    z = d.rear_z(y) + (35.5 if d.front else 40)
    # The front one stands outside of the window, so it's as deep as that leaves room for: 24 mm behind the skin where the glass is 46 or more.
    place = ring(U(z, y)[None])[0][0]
    behind = place[0] - d.drum(U(z, y)[None])[0][0][0]
    s0 = S(z, y, 24 - 1.12 * max(0, 46 - behind) if d.front else 21)
    m = upright(s0)
    # The body's striker: a loop of 8 mm wire on a plate.
    geo = Geo()
    if d.front:
        # It stands on the pillar's face, which looks forward, and its loop lies in the lock's slot.
        far = 31.5
        tube(geo, ZINC, [m @ Vector(p) for p in ((far, 0, 0), (3, 0, 0), (-4, 0, -1), (-8.5, 0, -6), (-8.5, 0, -15), (-4, 0, -20), (3, 0, -21), (far, 0, -21))], 4, step=3, n=10)
        bar(geo, ZINC, m, (far - 3, far + 1), (-17, 12), (-42, 5), 1)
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
    # The window goes down between the front lock's case and the lining.
    o = 26 if d.front else 6
    tray, lid = lock_case(d, m, o, high)
    geo.put(tray, Matrix.Identity(4))
    bar(geo, GRAIN, m, (-23, -13), (-34, 36), (-15, 8), 3)
    bar(geo, GRAIN, m, (-46, -14), (-34, min(36, high)), (o - 32, o - 20), 3)
    pair(f'{d.name}-lock-lid', m @ Vector((-80, -20, o - 45)), lid, d.on)
    # Foam that closes the hole in the frame around the plug's socket, and the strip that seals the steel face.
    seal = lathe(Geo(), 'foam', [(8, 45.4 - o), (15, 45.4 - o), (15, 51 - o), (8, 51 - o), (8, 45.4 - o)], turn(shift(m, -98, -4), 180, 'X'), 28)
    lathe(seal, 'plastic-tank', [(7.6, 45 - o), (7.6, 52 - o), (6.2, 52 - o), (6.2, 46 - o), (0.1, 46 - o)], turn(shift(m, -98, -4), 180, 'X'), 24)
    pair(f'{d.name}-lock-seal', m @ Vector((-98, -4, o - 48)), seal, d.on)
    rim = V([(-11, 42), (13, 42), (18, 37)])
    tube(geo, 'foam', [face @ Vector((p.x, p.y, 13)) for p in rim], 1.8, step=5, n=8)
    # Both springs: one throws the fork open, one keeps the pawl against it.
    coils = Geo()
    for (x, v), r, z0 in (((0, FORK['arm']), 6, 6.4), (PAWL, 4.9, -4.4)):
        tube(coils, ZINC, [face @ Vector((x + r * math.cos(t), v + r * math.sin(t), z0 + 3.4 * t / 19)) for t in np.linspace(0, 19, 50)] + [face @ Vector((x + (7 if v > 0 else 1), v + (4 if v > 0 else 7), z0 + 3.4))], 0.7, step=2, n=6)
    pair(f'{d.name}-lock-springs', face @ Vector((4, 0, 9)), coils, d.on)
    inner = lambda x, y, z=0: m.to_3x3() @ Vector((x, y, z))
    more.plug(geo, m @ Vector((-100, -58, o - 32)), inner(0, -1), inner(0, 0, 1), 30, 14, 26, ways=8)
    works(d, m, o, high)
    more.has(geo, 'molding', 'bolt')
    pair(f'{d.name}-lock', car(s0), geo, d.on)
    pair(f'{d.name}-lock-fork', car(s0 + [0, FORK['arm'], 0]), fork, d.on, look=True)
    pair(f'{d.name}-lock-pawl', face @ Vector((*PAWL, 0)), pawl, d.on, look=True)
    # The release lever, which the outer handle's rod and the inner handle's cable both pull.
    l = shift(m, -46, -72, o - 14)
    geo = Geo()
    for tip in ((-46, 6), (9, 8)):
        slab(geo, ZINC, capsule((0, 0), tip, 8, 6), 2, shift(l, 0, 0, -11), bevel=0.3)
    lathe(geo, ZINC, [(5, -13), (5, -7), (4, -6)], l, 14)
    pair(f'{d.name}-lock-release-lever', l @ Vector((0, 0, -10)), geo, d.on, look=True)
    # The link between it and the pawl's foot. Locked, it leans aside, and the lever pushes past.
    tip = shift(l, 9, 8, -13)
    geo = Geo()
    slab(geo, ZINC, capsule((0, 0), (3, 26), 5, 3.4), 1.8, tip, holes=[circle(0, 0, 2, 12)], bevel=0.3)
    lathe(geo, ZINC, [(3.4, -1.4), (3.4, 0), (1.9, 0), (1.9, 3)], tip, 12)
    more.has(geo, 'pressing', 'holes', 'bolt')
    pair(f'{d.name}-lock-link', tip.translation, geo, f'{d.name}-lock-release-lever', look=True)
    d.release = m @ Vector((-92, -66, o - 22))
    d.cable_end = [m @ Vector((-124, high - 19, min(o, 20) - 32)), m @ Vector((-124, high - 10, min(o, 20) - 32))]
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
    bar(geo, GRAIN, f, (113, 127), (-22, 22), (-8 if d.front else -18, 8), 2)
    bar(geo, GRAIN, f, (-122, -88), (-17, 17), (2, 10), 2)
    lathe(geo, STEEL, [(6, -18 if d.front else -24), (6, 6), (5, 7)], shift(f, 120, 9), 20)
    pair(f'{d.name}-handle-frame', f.translation, geo, d.on)
    # A lever in the frame turns the handle's pull into a push down on the rod.
    g = shift(f, 120, -26, -5 if d.front else -12)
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
    f = linings.lying(d, z, y, -1)
    # Its rim, off the same photo: x is to the rear here.
    corners = V([(-(a - z), b - y) for a, b in linings.FIELDS[d.which]['bowl']][::-1])
    geo = slab(Geo(), GRAIN, fillet(corners, 9), 3, shift(f, 0, 0, 8), bevel=0.6)
    for a, b in zip(corners, corners[1:] + corners[:1]):
        e = (b - a).normalized()
        loft(geo, GRAIN, [[f @ Vector((*(a + (b - a) * t + Vector((e.y, -e.x)) * s), h)) for s, h in ((0, 10), (0, -5), (3, -5), (3, 10))] for t in (0.0, 1.0)])
    pair(f'{d.name}-inner-handle-bowl', f.translation, geo, d.on)
    rows = []
    for t in np.linspace(0, 1, 12):
        w, h = 9 + 7 * t**2, 3 - 4 * math.sin(math.pi * min(1, t * 1.1))
        rows.append([f @ Vector((-52 + 96 * t, -3 + w * a, h + b)) for a, b in ((-1, -1), (-0.8, -4), (0.8, -4), (1, -1), (0.9, 2), (-0.9, 2))])
    pair(f'{d.name}-inner-handle', f @ Vector((-48, -3, 2)), loft(Geo(), 'chrome', rows), d.on, look=True)
    geo = bar(Geo(), BLACK, f, (-50, -22), (15, 32), (-7, 3), 2)
    bar(geo, 'label-red', f, (-32, -25), (18, 29), (-7.5, -6.9), 0.1)
    pair(f'{d.name}-inner-lock-knob', f @ Vector((-46, 24, -2)), geo, d.on, look=True)
    for k, name in enumerate(('cable', 'lock-cable')):
        start, end = f @ Vector((-40 + 6 * k, -12 + 30 * k, 12)), d.cable_end[k]
        if d.front:
            # Right outside of the frame, where the lifter's rail passes it, and out to the lock behind that rail's end.
            path = [start] + [car(S(z_, y_ - 16 * k, under_skin(d, z_, y_) - 5)) for z_, y_ in ((z - 30, y + 4), (z - 110, y + 4), (z - 215, y), (z - 310, y - 4))] + [end + Vector((-34, 0, 0)), end]
            a, b = path[2:4]
        else:
            a, b = car(S(z - 95, y + 28 - 20 * k, 85)), car(S(z - 215, y + 12 - 20 * k, 83))
            path = [start, f @ Vector((26, -4 + 18 * k, 27)), a, b, end + Vector((-55, 0, 0)), end]
        geo = tube(Geo(), 'rubber', path, 2.6, step=9, n=8)
        line = spline(path, 9)
        i = min(range(len(line)), key=lambda j: (line[j] - (a + b) / 2).length)
        tube(geo, 'foam', line[max(0, i - 4) : i + 5], 3.6 if d.front else 6, step=9, n=10)
        pair(f'{d.name}-{name}', start, geo, d.on)


# ---------------------------------------------------------------- Lining


def film(d):
    """The sheet that keeps rain and drafts behind the lining."""
    front = [(790, 690), (810, 905), (640, 940), (330, 960), (30, 985), (-10, 850), (5, 560), (40, 400), (190, 350), (330, 360), (520, 470), (625, 640)]
    loop = poly(front) if d.front else ring.onto(SEEN['rear-door film'])
    # In front it lies on the frame everywhere, so that its butyl touches.
    field = Relief(8 + 1.6, *d.frame_steps) if d.front else Relief(d.deep + 3.5, *slim(d), Step(poly(MOTOR[d.which]), MOTOR_ROOM[d.which], 22, 20))
    geo = relief(Geo(), ring, 'plastic-tank', loop, field, 0.4, grid=18 if d.front else 50, corner=30, step=10 if d.front else 20)
    # The line of black butyl that holds it, without a break.
    line = even(rounded(moved(ring, loop, 5), 26), 12, True)
    rows = [[car(q) for q in ring(moved(ring, line, by), -(field(line) + deep))[0]] for by, deep in ((-3.5, -0.1), (3.5, -0.1), (2.5, -3.0), (-2.5, -3.0))]
    n = len(line)
    geo.add([q for row in rows for q in row], [(k * n + i, k * n + (i + 1) % n, ((k + 1) % 4) * n + (i + 1) % n, ((k + 1) % 4) * n + i) for k in range(4) for i in range(n)], 'rubber', sharp=40)
    pair(f'{d.name}-film', car(ring(np.array([loop.mean(0)]), -d.deep)[0][0]), geo, d.on)


# The lining with its armrest, switches, and speaker is in linings.py.
linings.use(globals())
MAKERS = (inner_frame, impact_beam, lifter, channels, seals, hinges, strap, lock, handles, linings.lining, linings.speaker, film, linings.lining_fasteners)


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
