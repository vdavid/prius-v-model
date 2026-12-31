"""
Builds the three seats of the second row, with rails, belts, and buckles, with Blender. They slide, recline, and fold flat. Run by
blender/make.sh. Sources: docs/measurements/seats.md. Places are [left, up, front] in the car's mm.
"""
import math
import os
import sys

sys.dont_write_bytecode = True
FOLDER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(FOLDER, '../body'))
sys.path.insert(0, os.path.join(FOLDER, '../../blender'))
from kit import *  # noqa: E402, F403
from seats import *  # noqa: E402, F403
import details as more  # noqa: E402
import shape  # noqa: E402

M, G = ROWS['middle'], ROWS['floor']
HY, HZ = M['hinge']
FRONT_FLOOR, REAR_FLOOR = G['carpet'], G['rear_carpet']
LOW = Back((HY, HZ), M['lean'])
FY, FZ = LOW.at(M['fold_at'], 0)
UP = Back((FY, FZ), M['lean'])
# How far the back's rear lies behind the fold's pin: so that it ends at `top` when it's flat.
BEHIND = M['top'] - FY
SHORT = 27  # the rails of the seat between end this much earlier, behind the hybrid battery
MEANT = [('middle-belt-left-shoulder', 'middle-seat-left-lever-frame'), ('middle-belt-right-shoulder', 'middle-seat-right-lever-frame'), ('middle-seat-left-rails', 'middle-seat-left-track-cover'), ('middle-seat-right-rails', 'middle-seat-right-track-cover'), ('middle-seat-center-rails', 'middle-seat-center-track-cover'), ('middle-seat-left-hinge-cover', 'look-middle-seat-left'), ('middle-seat-right-hinge-cover', 'look-middle-seat-right'), ('middle-seat-center-hinge-cover', 'look-middle-seat-center'), ('look-middle-headrest', 'middle-seat'), ('middle-buckle', 'look-middle-buckle'), ('look-middle-belt', 'middle-buckle'), ('look-middle-belt', 'look-middle-buckle'), ('middle-belt-left-low', 'look-middle-seat-left'), ('middle-belt-right-low', 'look-middle-seat-right'), ('middle-belt-left-shoulder', 'look-middle-seat-left-back'), ('middle-belt-right-shoulder', 'look-middle-seat-right-back'), ('look-middle-headrest', 'look-middle-seat'), ('middle-belt', 'middle-belt'), ('look-middle-seat', 'middle-buckle'), ('look-middle-seat', 'middle-seat'), ('look-middle-seat-left-back', 'look-middle-seat-left-lever'), ('look-middle-seat-right-back', 'look-middle-seat-right-lever'), ('look-middle-seat-center-back', 'look-middle-seat-center-lever')]


def cushion(geo, x, half):
    """Two seams that spread to the front, a crease across the thighs, and a strip of its own at the rear, where the back meets it."""
    seat = Flat((HY, HZ))
    on = Pad(geo, seat, [(-16, -34), (20, -18), (70, -4), (150, 4), (300, 14), (400, 26), (450, 14), (470, -10)], [(-16, -70), (40, -88), (250, -98), (400, -104), (470, -74)], [(-16, half - 24), (200, half), (380, half), (430, half - 6), (470, half - 24)],
             seams=[(-16, 0.5), (150, 0.5), (300, 0.56), (400, 0.66), (470, 0.74)], fade=[(-16, 0), (84, 0), (100, 1), (470, 1)], crosses=[(235, 30, 0.53), (92, 0, 0.93)], bolster=[(-16, 0), (120, 9), (300, 15), (400, 8), (470, 0)], puff=5, x=x, power=4.4, round_=42)
    on.dress(100, 440, across=False)
    for u in (446,):
        on.stitch([(u, s) for s in np.linspace(-0.85, 0.85, 24)])


def lower_back(geo, x, half):
    """The strip of upholstery between cushion and back, which hides the hinges. It tilts along, and stays when the back folds."""
    on = Pad(geo, LOW, [(-26, 14), (20, 30), (60, 34), (96, 22)], [(-26, -14), (40, -22), (96, -18)], [(-26, half - 30), (96, half - 26)], seams=[(-26, 0.5), (96, 0.5)], fade=[(-26, 0), (96, 0)], puff=4, x=x, round_=20, power=5)
    for u in (84,):
        on.stitch([(u, s) for s in np.linspace(-0.88, 0.88, 24)])


def frame_(geo, x, half):
    """What slides: both upper rails, the plates that carry the cushion, and the bars between them."""
    for hand in (-1, 1):
        at = x + hand * (half - 114)
        # The upper rail: a folded sheet, open below, that rolls in the lower one.
        loft(geo, STEEL, [[C(at + a, REAR_FLOOR + b, z) for a, b in ((-10, 19), (-10, 41), (10, 41), (10, 19), (7.6, 19), (7.6, 38.6), (-7.6, 38.6), (-7.6, 19))] for z in (HZ + 420, HZ - 40)])
        slab(geo, STEEL, [(-30, -110), (430, -110), (400, -88), (60, -90), (0, -72), (-32, -80)], 3, frame(C(at + hand * 12, HY, HZ), C(0, 0, 1), C(0, 1, 0)))
        plate = x + hand * (half - 6)
        slab(geo, STEEL, fillet([(-34, -100), (46, -100), (40, 10), (22, 30), (-22, 30), (-38, 0)], 12), 4, frame(C(plate, HY, HZ), C(0, 0, 1), C(0, 1, 0)))
        bar(geo, STEEL, [C(at, HY - 100, HZ + 5), C((at + plate) / 2, HY - 98, HZ + 5), C(plate, HY - 98, HZ + 5)], 7)
    for z in (20, 390):
        bar(geo, STEEL, [C(x - half + 60, HY - 74, HZ + z), C(x, HY - 74, HZ + z), C(x + half - 60, HY - 74, HZ + z)], 9)


def rails(geo, x, half, short=0):
    for hand in (-1, 1):
        at = x + hand * (half - 114)
        rail = [(-21, 0), (21, 0), (21, 30), (13, 30), (13, 4), (-13, 4), (-13, 30), (-21, 30)]
        loft(geo, STEEL, [[C(at + a, REAR_FLOOR + 12 + b, z) for a, b in rail] for z in (HZ + 625 - (12 if short else 0), HZ - 95)])
        # The front foot steps down to the lower floor, the rear one lies on the upper.
        z = HZ + 625 - (12 if short else 0)
        toe = 22 if short else 0
        rows = [(z - 34, REAR_FLOOR + 12), (z + 4, REAR_FLOOR + 6), (z + 26, FRONT_FLOOR + 50), (z + 34, FRONT_FLOOR + 14), (z + 48 - toe / 4, FRONT_FLOOR + 4), (z + 72 - toe, FRONT_FLOOR + 4)]
        strip(geo, STEEL, [(at, b, a) for a, b in rows], 40, 5, (1, 0, 0))
        slab(geo, STEEL, rect(-20, 20, -40, 20, 10), 4, frame(C(at, REAR_FLOOR + 4, HZ - 90), C(1, 0, 0), C(0, 0, 1)))


def covers(geo, x, half, outer):
    """Plastic along both sides. The outer one stands up around the hinges, with a hollow for its lever and one for the button."""
    # Its outline is read off Toyota UK's photo from the side, with the cushion's length as the scale.
    high = fillet([(-84, -100), (-104, 40), (-108, 120), (-78, 152), (-40, 150), (-16, 110), (2, 44), (60, 28), (163, 14), (226, -8), (268, -34), (367, -34), (428, -14), (466, 22), (464, -34), (420, -96), (372, -113), (-60, -113)], [14, 40, 30, 24, 22, 40, 30, 50, 60, 30, 30, 60, 30, 4, 60, 30, 20, 14], 6)
    low = fillet([(-66, -98), (-72, 20), (-62, 90), (-34, 112), (0, 108), (18, 70), (30, 10), (80, -56), (360, -66), (372, -106), (-50, -106)], [12, 40, 26, 18, 18, 30, 30, 40, 10, 10, 10], 6)
    for hand in (-1, 1):
        tall = outer and hand > 0
        side = more.facing(C(x + hand * (half + 0.5), HY, HZ), C(hand, 0, 0), C(0, 0, 1))
        up = 1 if (side.to_3x3() @ Vector((0, 1, 0))).z > 0 else -1
        turn = lambda pts: [Vector((p[0], p[1] * up)) for p in (pts if up > 0 else pts[::-1])]
        more.body(geo, PLASTIC, side, turn(high if tall else low), 0, 15 if tall else 7, 7 if tall else 3.5, draft=3, steps=5)
        if tall:
            # The lip around the lever's hollow, and the round cap over the hinge.
            hollow = fillet(turn([(38, -8), (47, 8), (166, -6), (232, -36), (258, -92), (244, -100), (92, -94), (62, -74)]), 12, 5)
            slab(geo, 'plastic-black', hollow, 1.2, side @ Matrix.Translation((0, 0, 17)), bevel=0.4)
            lathe(geo, PLASTIC, [(22, 16), (22, 18.5), (19, 20), (0.1, 20)], side @ Matrix.Translation((-22, 52 * up, 0)), 28)


def back(geo, x, half, plate):
    """The seams start beside the headrest, come together below the shoulders, and run down almost level. Its rear is a hard board."""
    on = Pad(geo, UP, [(-60, -10), (-10, 26), (150, 32), (330, 27), (440, 18), (480, 6)], [(-60, -BEHIND + 14), (0, -BEHIND), (380, -BEHIND), (480, -BEHIND + 14)], [(-60, half - 24), (40, half - 14), (300, half - 10), (400, half - 18), (450, half - 34), (480, half - 54)],
             seams=[(-60, 0.54), (60, 0.5), (200, 0.45), (300, 0.47), (350, 0.53), (420, 0.63), (480, 0.7)], crosses=[(292, 34, 0.5)], bolster=[(-60, 4), (60, 10), (250, 15), (380, 9), (480, 0)], puff=4, x=x, power=5)
    on.dress(-50, 474)
    m = frame(UP(x, 0, -BEHIND + 2), C(-1, 0, 0), UP.way)
    more.body(geo, 'plastic-soft-black', m, rect(-half + 40, half - 40, 26, 408, 34, 6), 0, 5, 3.5, steps=5)
    more.body(geo, 'plastic-soft-black', m, rect(-half + 62, half - 62, 48, 386, 24, 6), 4, 7.2, 2.5, steps=4)
    # Tags where the hooks for child seats hide.
    for hand in (-1, 1):
        if abs(x) > 50:
            at = UP(x + hand * 118, -24, 20)
            slab(geo, 'label-white', rect(-5, 5, -10, 10, 1), 0.7, frame(at, C(hand * 0.5, 0, 0.86), UP.way))
            more.raised(geo, 'plastic-black', more.facing(at + C(-0.86 * hand, 0, 0.5) * 0.5, C(-0.86 * hand, 0, 0.5), C(0, 1, 0)), 'ISO FIX', 2.8, 0.1)


def lever(geo, plate):
    y, z = UP.at(488, -14)
    m = upright((plate, y, z), (0, UP.c, -UP.s), (1, 0, 0))
    more.body(geo, PLASTIC, m, rect(-26, 26, -18, 18, 6, 5), -4, 4, 2.5, steps=4)
    for k in range(4):
        more.rib(geo, PLASTIC, m, (-18, -10 + 5 * k), (18, -10 + 5 * k), 0.8, 1.4, z=4)
    more.has(geo, 'molding', 'bosses')


def seat(name, x, half, outer):
    """`outer`: the side that the levers are on. The seat between has its shoulder lever on the car's left."""
    node(f'{name}-group', 'middle-row', C(0, 0, 0))
    geo = Geo()
    rails(geo, x, half, SHORT * (not outer))
    node(f'{name}-rails', f'{name}-group', C(x, REAR_FLOOR, HZ), geo)
    spots = [(x + hand * (half - 114), y, HZ + z) for hand in (-1, 1) for y, z in ((FRONT_FLOOR + 6.6, 684 - SHORT * (not outer)), (REAR_FLOOR + 6.1, -112))]
    for k, spot in enumerate(spots, 1):
        bolts(f'{name}-bolt-{k}', f'{name}-group', [spot])
    geo = Geo()
    cushion(geo, x, half)
    frame_(geo, x, half)
    if not outer:
        lower_back(geo, x, half)
    moving(name, f'{name}-group', (x, REAR_FLOOR + 30, HZ), geo)
    geo = Geo()
    covers(geo, x, half, outer)
    more.has(geo, 'clips', 'ribs')
    node(f'{name}-hinge-cover', name, C(x, HY, HZ), geo)
    # Hoods over the rails' ends: in front each covers the foot down to the lower floor, as in the photo from the side.
    for k, (hand, y, z) in enumerate(((1, FRONT_FLOOR, HZ + 687 - SHORT * (not outer)), (-1, FRONT_FLOOR, HZ + 687 - SHORT * (not outer)), (1, REAR_FLOOR, HZ - 104), (-1, REAR_FLOOR, HZ - 104)), 1):
        geo = Geo()
        at = x + hand * (half - 114)
        if k < 3:
            # From above the rail's end over its edge and down to the carpet, open below.
            front = z - 62 + 8 * (not outer)
            deep = -14 if outer else -7
            way = [(front - (26 if outer else 6), REAR_FLOOR + 47), (front, REAR_FLOOR + 48), (front + 24, REAR_FLOOR + 44), (front + 40, REAR_FLOOR + 30), (front + 58, FRONT_FLOOR + 52), (front + 72, FRONT_FLOOR + 24), (front + (88 if outer else 82), FRONT_FLOOR + (6 if outer else 14))]
            rows = []
            for t, (a, b) in enumerate(way):
                p, q = way[max(0, t - 1)], way[min(len(way) - 1, t + 1)]
                nz, ny = -(q[1] - p[1]), q[0] - p[0]
                l = math.hypot(nz, ny)
                nz, ny = nz / l, ny / l
                # Its sides reach back to the step's face.
                inward = lambda d: (b + ny * d, a + nz * d) if t < 3 or d != deep else (min(b + ny * d, REAR_FLOOR + 14), -346 + 0.1 * t)
                rows.append([C(at + s, *inward(d)) for s, d in ((-28, deep), (-28, -2), (-24, 2.5), (24, 2.5), (28, -2), (28, deep), (25.5, deep), (25.5, -1), (-25.5, -1), (-25.5, deep))])
            loft(geo, PLASTIC, rows)
        else:
            m = more.facing(C(at, y, z), C(0, 1, 0), C(1, 0, 0))
            more.body(geo, PLASTIC, m, rect(-27, 27, -24, 24, 8, 5), 8, 27, 6, draft=8, steps=4)
        more.has(geo, 'clips', 'ribs')
        node(f'{name}-track-cover-{k}', f'{name}-group', C(x + hand * (half - 114), y + 12, z), geo)
    above = name
    if outer:
        geo = Geo()
        for hand in (-1, 1):
            at = x + hand * (half - 13)
            slab(geo, STEEL, [Vector((26 * math.cos(t), 26 * math.sin(t))) for t in np.linspace(math.pi, 2 * math.pi, 12)] + [Vector((20, 78)), Vector((14, 92)), Vector((-14, 92)), Vector((-20, 78))], 4, frame(LOW(at, 0, 0), C(0, LOW.s, LOW.c), LOW.way))
        lower_back(geo, x, half)
        bar(geo, STEEL, [LOW(x - half + 15, 0, 0), LOW(x, 0, 0), LOW(x + half - 15, 0, 0)], 7)
        moving(f'{name}-tilt', name, (x, HY, HZ), geo)
        above = f'{name}-tilt'
    plate = x + (half - 78 if outer else half - 62)
    geo = Geo()
    back(geo, x, half, plate)
    for hand in (-1, 1):
        at = x + hand * (half - 19)
        slab(geo, STEEL, rect(-14, 14, -14, 130, 13), 4, frame(UP(at, 0, 0), C(0, UP.s, UP.c), UP.way))
    moving(f'{name}-back', above, (x, FY, FZ), geo)
    # The frame around the lever, and the headrest's sockets.
    geo = Geo()
    m = upright((lambda y, z: (plate, y, z))(*UP.at(455, -22)), (0, UP.c, -UP.s), (1, 0, 0))
    more.body(geo, PLASTIC, m, rect(-37, 37, -31, 31, 9, 5), 0, 30, 6, steps=5)
    more.has(geo, 'clips', 'ribs')
    node(f'{name}-lever-frame', f'{name}-back', UP(plate, 470, -22), geo)
    geo = Geo()
    sleeves(geo, UP, (482, -18), x, 58)
    node(f'{name}-headrest-support', f'{name}-back', UP(x, 482, -18), geo)
    geo = Geo()
    lever(geo, plate)
    y, z = UP.at(484, -34)
    moving(f'{name}-lever', f'{name}-back', (plate, y, z), geo)
    headrest(name.replace('seat', 'headrest'), f'{name}-back', UP, (482, -18), x, [(6, 38), (40, 58), (90, 60), (125, 42), (142, 14)], [(6, -28), (60, -44), (110, -36), (142, -14)], [(6, 118), (70, 126), (142, 116)], posts=58, long_=130, round_=54, seam=0.84)
    if outer:
        geo = Geo()
        m = more.facing(C(x + half + 18, HY - 84, HZ + 90), C(1, 0, 0), C(0, 0, 1))
        up = 1 if (m.to_3x3() @ Vector((0, 1, 0))).z > 0 else -1
        paddle = [(-46, 78), (-46, 58), (6, 12), (18, 22), (64, 26), (76, 40), (74, 72), (-28, 90)]
        more.body(geo, PLASTIC, m, fillet([Vector((a, b * up)) for a, b in (paddle if up > 0 else paddle[::-1])], 8, 5), 0, 14, 4.5, steps=4)
        more.has(geo, 'bosses')
        moving(f'{name}-side-lever', name, (x + half + 24, HY - 80, HZ + 90), geo)
        geo = Geo()
        m = more.facing(C(x + half + 14, HY + 92, HZ - 28), C(1, 0, 0), C(*LOWWAY))
        more.body(geo, 'plastic-black', m, rect(-22, 22, -14, 14, 6, 5), 0, 7, 2.5, steps=4)
        more.raised(geo, 'label-white', m @ Matrix.Translation((8, 0, 7)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), '^', 9, 0.12)
        more.has(geo, 'bosses')
        moving(f'{name}-fold-button', name, (x + half + 14, HY + 92, HZ - 28), geo)
    geo = Geo()
    y = REAR_FLOOR + 36
    r = half - 149
    bar(geo, STEEL, [C(x - r, y, HZ + 270), C(x - r, y, HZ + 400), C(x - r + 30, y - 6, HZ + 484), C(x + r - 30, y - 6, HZ + 484), C(x + r, y, HZ + 400), C(x + r, y, HZ + 270)], 5.5)
    moving(f'{name}-slide-bar', name, (x, y, HZ + 270), geo)


LOWWAY = (0, LOW.c, -LOW.s)


def wall(y, z, deep):
    return float(shape.ring(shape.at(z, y)[None], -deep)[0][0][0])


def belts():
    z, high, low = -1112, 1270, 560
    inner = lambda y, more_=0: wall(y, z, 124 + more_)
    over = (inner(high, 6), high, z)
    geo = Geo()
    guide(geo, over, (-1, 0, 0))
    node('middle-belt-left-guide', 'middle-row', C(*over), geo)
    at = (668, 1000, -1354)
    reel('middle-belt-left-reel', 'middle-row', at, (0, 1, 0), (0, 0, 1), wide=53)
    geo = Geo()
    strip(geo, BELT, [(at[0] - 21, 1000, at[2]), (at[0] - 20, 1050, at[2] + 4), (inner(1170, -34), 1170, -1220), (inner(high, 3), high - 3, z - 3), over])
    node('middle-belt-left', 'middle-row', C(inner(1100), 1100, z), geo)
    # The reel stands behind the door opening, above the wheel arch, and the belt comes up from there behind the trim.
    # The clip on the trim that holds the belt while the seat is folded.
    geo = Geo()
    spot = (inner(905, 10), 960, z + 12)
    m = more.facing(C(*spot), C(-1, 0, 0), C(0, 0, 1))
    more.body(geo, 'plastic-black', m, rect(-30, 30, -9, 9, 4, 4), -8, 0, 2)
    more.body(geo, 'plastic-black', m, rect(-30, -26, -9, 9, 1, 2), -1, 12, 1)
    more.body(geo, 'plastic-black', m, rect(-30, 8, -9, 9, 3, 3), 10, 13, 1)
    more.has(geo, 'clips', 'ribs')
    node('middle-belt-left-hanger', 'middle-row', C(*spot), geo)
    foot, top = Vector((M['x'][0] - 223, HY - 70, HZ + 20)), Vector((M['x'][0] - 223, HY + 60, HZ + 64))
    worn('middle-belt-left', 'middle-row', over, (inner(900, 14), 900, z + 18), (top, top - foot), (inner(low, 18), low, -1010), bow=96, chest=26, twist=(55, 88), hump=(0, 40, 170), rides=[('ride-slide', 'middle-seat-left-slide', (0, 0, 1), [(v, v) for v in M['slide']])])
    pulled = [f'middle-belt-left-{one}' for one in ('shoulder', 'low', 'end')] + ['mount-middle-belt-left-ride-slide', 'mount-middle-belt-left-chest']
    for one in ('middle-belt-left-guide', 'middle-belt-left-reel', 'middle-belt-left', 'middle-belt-left-hanger', *pulled):
        mirrored(f'mirror-{one}', bpy.data.objects[one], ('left', 'right'), 'middle-row')

    # The middle belt comes out of the roof. Its lower tongue goes into the black buckle first, and stays there; the upper one works as usual.
    z = -1180
    under = lambda x: float(shape.roof(np.array([[abs(x), z]]))[0][0][1]) - 52
    reel('middle-belt-roof-reel', 'middle-row', (-430, under(430) - 2, z), (1, 0, 0), (0, 0, 1), tight=False)
    over = (-196, under(196) - 14, z)
    geo = Geo()
    strip(geo, BELT, [(-409, under(420) - 6, z), (-388, under(388) - 2, z), (-300, under(300), z), (-212, under(212) - 4, z), over])
    node('middle-belt-center', 'middle-row', C(-250, under(250), z), geo)
    # The cover in the headlining: a shallow pocket that both tongues are pushed into.
    geo = Geo()
    m = more.facing(C(-140, under(140) - 13, z), C(0, -1, 0), C(1, 0, 0))
    more.body(geo, 'plastic-trim-gray', m, rect(-78, 78, -44, 44, 16, 6), 0, 9, 4, steps=4)
    slab(geo, 'plastic-black', rect(-62, 62, -30, 30, 10, 5), 0.6, m @ Matrix.Translation((0, 0, 9)))
    for x in (-56, 56):
        more.clip(geo, 'plastic-white', m @ Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(math.pi, 4, 'X'))
    more.has(geo, 'ribs')
    node('middle-belt-center-cover', 'middle-row', C(-140, under(140), z), geo)
    y = under(140) - 30
    foot, top = Vector((-205, HY - 70, HZ + 126)), Vector((-205, HY + 55, HZ + 168))
    hook_foot, hook_top = Vector((205, HY - 70, HZ + 126)), Vector((205, HY + 55, HZ + 168))
    stow, end = Vector((-168, y, z)), Vector((-108, y, z))
    out = (hook_top - hook_foot).normalized()
    last = hook_top + out * 11
    along = [('ride-slide', 'middle-seat-center-slide', (0, 0, 1), [(v, v) for v in M['slide_middle']])]
    hook_along = [('hook-ride-slide', *along[0][1:])]
    node('mount-middle-belt-center-hook', riding('middle-belt-center', 'middle-row', end, hook_along), C(*end), aim=C(*(last - end)))
    node('middle-belt-center-hook', 'mount-middle-belt-center-hook', C(*end))
    worn('middle-belt-center', 'middle-row', over, stow, (top, top - foot), end, bow=1, twist=(0, 60), hump=(0, 0, 150), low='middle-belt-center-hook', rides=along)
    far, reach = MOTION['middle-belt-center']['far'], (last - end).length
    MOTION['middle-belt-center']['hook'] = [[0, 0], [round(far * 0.55, 2), round(reach, 2)], [far, round(reach, 2)]]
    MOTION['middle-belt-center']['rides'].update(ridden(hook_along, [(0, 0), (round(far * 0.55, 2), 1), (far, 1)]))


def build():
    begin((0, 0, 0))
    node('middle-row')
    outer, center = M['x']
    size([445, 410], 'measured', 'widths of the seats, off the rescue sheet')
    seat('middle-seat-left', outer, 214, True)
    buckle('middle-buckle-left', 'middle-seat-left', (outer - 223, HY - 70, HZ + 20), (outer - 223, HY + 60, HZ + 64))
    mirrored('middle-row-mirror', bpy.data.objects['middle-seat-left-group'], ('left', 'right'), 'middle-row')
    seat('middle-seat-center', center, 196, False)
    buckle('middle-buckle-center', 'middle-seat-center', (-205, HY - 70, HZ + 126), (-205, HY + 55, HZ + 168))
    buckle('middle-buckle-center-hook', 'middle-seat-center', (205, HY - 70, HZ + 126), (205, HY + 55, HZ + 168))
    belts()


_folds = {f'middle-seat-{s}-{j}': by for s in ('left', 'right') for j, by in (('tilt', M['tilt']), ('fold', M['fold']))}
CYCLES = {
    'outer seats: tip forward, then fold': [{f'middle-seat-{s}-tilt': M['tilt'] * min(1, k / 4), f'middle-seat-{s}-fold': M['fold'] * max(0, (k - 4) / 7)} for k in range(12) for s in ('left',)],
    'middle seat folds': [{'middle-seat-center-fold': 110 * k / 11} for k in range(12)],
}

if __name__ == '__main__':
    build()
    write_motion(FOLDER)
    finish(os.path.join(FOLDER, 'middle-row.glb'))
