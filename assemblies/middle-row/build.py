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
import kit  # noqa: E402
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
# Foam and covers press on each other and on what they lie on. Pins, hooks, and bolts are in the steel that they hold on to.
MEANT = [('middle-belt-left-shoulder', 'middle-seat-left-lever-frame'), ('middle-belt-right-shoulder', 'middle-seat-right-lever-frame'), ('middle-buckle', 'look-middle-buckle'), ('look-middle-belt', 'middle-buckle'), ('look-middle-belt', 'look-middle-buckle'),
         ('middle-belt-left-low', 'middle-seat-left-cushion'), ('middle-belt-right-low', 'middle-seat-right-cushion'), ('middle-belt', 'middle-belt'), ('middle-buckle', 'middle-seat-left-side-cover'), ('middle-buckle', 'middle-seat-right-side-cover'), ('middle-buckle', 'middle-seat-center-side-cover'),
         *[(a.replace('SIDE', side), b.replace('SIDE', side)) for side in ('left', 'right', 'center') for a, b in (
             ('middle-seat-SIDE-cushion$', 'middle-seat-SIDE-cushion-foam'), ('middle-seat-SIDE-cushion', 'middle-seat-SIDE-lower-back'), ('look-middle-seat-SIDE-back$', 'middle-seat-SIDE-lower-back'), ('middle-seat-SIDE-back-foam', 'middle-seat-SIDE-lower-back'), ('look-middle-seat-SIDE-back$', 'middle-seat-SIDE-back-foam'),
             ('middle-seat-SIDE-cushion', 'middle-seat-SIDE-side-cover'), ('look-middle-seat-SIDE-back$', 'middle-seat-SIDE-back-board'), ('middle-seat-SIDE-headrest-support', 'middle-seat-SIDE-back'), ('middle-seat-SIDE-headrest-support', 'look-middle-seat-SIDE-back$'), ('look-middle-headrest', 'middle-seat-SIDE-headrest-support'),
             ('look-middle-headrest', 'middle-seat-SIDE-back'), ('look-middle-headrest', 'look-middle-seat-SIDE-back$'), ('middle-seat-SIDE-track-cover', 'middle-seat-SIDE-rails'), ('middle-seat-SIDE-peg', 'middle-seat-SIDE-rails'), ('middle-seat-SIDE-bolt', 'middle-seat-SIDE-rails'), ('middle-seat-SIDE-hinge-base', 'middle-seat-SIDE-lower-back'),
             # The frame's shells come out of cover and foam through a slit on each side, above the hinge. It isn't drawn.
             ('look-middle-seat-SIDE-back$', 'middle-seat-SIDE-back-frame'), ('middle-seat-SIDE-back-foam', 'middle-seat-SIDE-back-frame'), ('middle-seat-SIDE-cable-end', 'middle-seat-SIDE-back-foam'), ('look-middle-seat-SIDE-lever', 'look-middle-seat-SIDE-back$'), ('look-middle-seat-SIDE-lever', 'middle-seat-SIDE-lever-frame'), ('look-middle-seat-SIDE-fold-button', 'middle-seat-SIDE-button-frame'), ('middle-seat-SIDE-slide-lock', 'middle-seat-SIDE-rails'), ('middle-seat-SIDE-slide-lock', 'middle-seat-SIDE-slide-lock'),
             ('middle-seat-SIDE-cable-end', 'middle-seat-SIDE-cable'), ('middle-seat-SIDE-lever-frame', 'middle-seat-SIDE-back'), ('middle-seat-SIDE-lever-frame', 'look-middle-seat-SIDE-back$'), ('look-middle-seat-SIDE-side-lever', 'middle-seat-SIDE-side-cover'), ('middle-seat-SIDE-button-frame', 'middle-seat-SIDE-side-cover'), ('look-middle-seat-SIDE-fold-button', 'middle-seat-SIDE-side-cover'))]]


RAIL_Y = (REAR_FLOOR + 19 - HY, REAR_FLOOR + 41 - HY)  # the upper rail, from the lower hinge
PAN = -77  # the pan's height from there
BOTTOM = -100  # where cover and foam end at the sides, behind the side covers
lines = lambda points: (lambda v, a=np.array([p[0] for p in points], float), b=np.array([p[1] for p in points], float): float(np.interp(v, a, b)))
# The tube around the pan's front rises, so that the thighs lie higher than the hips.
TUBE = lines([(40, -74), (300, -72), (400, -62), (450, -58)])


def cushion(x, half):
    """Cover and foam. Two seams that spread to the front, a crease across the thighs, and a strip of its own at the rear, where the back meets it."""
    cover, foam = Geo(), Geo()
    seat = Flat((HY, HZ))
    on = Pad(cover, seat, [(-16, -34), (20, -18), (70, -4), (150, 4), (300, 14), (400, 26), (450, 14), (470, -10)], [(-16, -74), (40, -96), (250, -104), (380, -100), (425, -85), (470, -70)], [(-16, half - 32), (60, half - 28), (130, half - 3), (200, half), (380, half), (430, half - 6), (470, half - 24)],
             seams=[(-16, 0.5), (150, 0.5), (300, 0.56), (400, 0.66), (470, 0.74)], fade=[(-16, 0), (84, 0), (100, 1), (470, 1)], crosses=[(235, 30, 0.53), (92, 0, 0.93)], bolster=[(-16, 0), (120, 9), (300, 15), (400, 8), (470, 0)], puff=5, x=x, power=4.4, round_=42,
             cover=3.4, gone=lambda up, x, out, face: up < 432 and (out < BOTTOM + 14 or face < 0 and abs(x) < half - 6))
    on.dress(100, 440, across=False)
    on.stitch([(446, s) for s in np.linspace(-0.85, 0.85, 24)])

    def floor(up, x):
        if up > 462:
            return None
        over = 12 + 13 * ease((abs(x) - half + 46) / 14) if up < 420 else 12
        rise = PAN + 5 + (TUBE(388) + 12 - PAN - 5) * ease((up - 320) / 50)
        return (TUBE(up) + over if up > 372 or abs(x) > half - 60 else rise) - 6 * ease((up - 452) / 10)

    on.foam(foam, floor)
    more.has(foam, 'molding')
    return cover, foam


def lower_back(geo, x, half):
    """The strip of upholstery between cushion and back, which hides the hinges. It tilts along, and stays when the back folds."""
    on = Pad(geo, LOW, [(-26, 14), (20, 30), (60, 34), (96, 22)], [(-26, -14), (40, -22), (96, -18)], [(-26, half - 36), (96, half - 34)], seams=[(-26, 0.5), (96, 0.5)], fade=[(-26, 0), (96, 0)], puff=4, x=x, round_=20, power=5)
    for u in (84,):
        on.stitch([(u, s) for s in np.linspace(-0.88, 0.88, 24)])


def slider(x, half):
    """What rolls in the lower rails: both upper ones, each with a plate along it that ends in an ear for the hinge's two bolts."""
    geo = Geo()
    for hand in (-1, 1):
        at = x + hand * (half - 114)
        # The upper rail: a folded sheet, open below.
        loft(geo, STEEL, [[C(at + a, REAR_FLOOR + b, z) for a, b in ((-10, 19), (-10, 41), (10, 41), (10, 19), (7.6, 19), (7.6, 38.6), (-7.6, 38.6), (-7.6, 19))] for z in (HZ + 412, HZ - 40)])
    more.has(geo, 'pressing', 'holes', 'spot-welds')
    return geo


def frame_(x, half):
    """The cushion's frame: a tube around three sides, a second one across, a waved pan between them, and ears for hinges and buckle at the rear."""
    geo = Geo()
    w = half - 34
    seat = lambda a, b, c: C(x + a, HY + b, HZ + c)
    way = [(-w, 40), (-w, 300), (-w, 400), (-w + 26, 438), (0, 443), (w - 26, 438), (w, 400), (w, 300), (w, 40)]
    pipe(geo, STEEL, [seat(a, TUBE(c), c) for a, c in way], 9.5)
    pipe(geo, STEEL, [seat(a, TUBE(388) - 4, 388) for a in (-w, 0, w)], 8, 1.4, 60)
    # The pan, pressed into two waves across, with slots between them, and its front lying on the second tube.
    grid, holes = [], []
    zs = [*np.linspace(24, 372, 59), 380, 386]
    xs = np.linspace(-w + 6, w - 6, 49)
    for c in zs:
        row, out = [], []
        for a in xs:
            wave = 3.6 * math.sin((c - 24) / 348 * 4 * math.pi) * ease((w - 30 - abs(a)) / 24)
            y = PAN - 5 + wave + (TUBE(388) + 4.6 - PAN + 5) * ease((c - 330) / 50)
            row.append(tuple(seat(a, y, c)))
            out.append(abs(abs(a) - 66) < 44 and any(abs(c - m) < 11 for m in (112, 198, 284)))
        grid.append(row)
        holes.append(out)
    shell(geo, STEEL, np.array(grid), 1.2, np.array(holes), around=False, sharp=60)
    for hand in (-1, 1):
        # A riser on each rail, and from it out to the tube.
        for c0, c1 in ((36, 96), (300, 372)):
            y1 = PAN - 6.4
            rows = [(half - 124, RAIL_Y[1]), (half - 104, RAIL_Y[1]), (half - 100, RAIL_Y[1] + 2), (half - 92, y1 - 2), (half - 84, y1), (w - 6, y1)]
            loft(geo, STEEL, [[*[seat(hand * a, b, c) for a, b in rows], *[seat(hand * a, b + 1.8, c) for a, b in rows[::-1]]] for c in (c0, c1)])
        # The ear at the rear: up from the riser to the hinge's bracket.
        plate = lambda a, b, h, hand=hand: seat(hand * (half - 12 + h), b, a)
        more.pressed(geo, STEEL, fillet([(-44, -98), (70, -98), (64, -76), (36, -52), (-44, -52)], [8, 8, 16, 10, 8], 4), plate, holes=[circle(-28, -74, 5.4, 14), circle(20, -74, 5.4, 14)], thick=2.4)
        loft(geo, STEEL, [[seat(hand * a, b, c) for a, b in ((half - 124, RAIL_Y[1]), (half - 104, RAIL_Y[1]), (half - 104, RAIL_Y[1] + 1.8), (half - 12, RAIL_Y[1] + 1.8), (half - 12, RAIL_Y[1] + 4), (half - 124, RAIL_Y[1] + 4))] for c in (-14, 30)])
        for c in (50, 330, 366):
            more.weld(geo, [seat(hand * (w - 8), PAN - 3.6, c + d) for d in np.linspace(-9, 9, 5)], C(0, 1, 0), 3)
    more.has(geo, 'pressing', 'holes', 'weld', 'spot-welds', 'beads')
    return geo


def hinge_base(x, half):
    """What the back's frame stands on: two brackets, bolted to the cushion's ears, with a thick tube between them. The lower hinge turns around it."""
    geo = Geo()
    for hand in (-1, 1):
        plate = lambda a, b, h, hand=hand: C(x + hand * (half - 8.6 + h), HY + b, HZ + a)
        outline = fillet([(-40, -92), (34, -92), (38, -50), (24, -14), (22, 12), (0, 25), (-22, 12), (-26, -14), (-42, -50)], [8, 8, 16, 14, 14, 20, 14, 14, 16], 5)
        more.pressed(geo, STEEL, outline, plate, holes=[circle(-28, -74, 5.4, 14), circle(20, -74, 5.4, 14), circle(-4, -46, 7, 16)], thick=2.8)
    lathe(geo, STEEL, [(7, -half + 10), (11, -half + 10), (11, half - 10), (7, half - 10)], more.facing(C(x, HY, HZ), C(1, 0, 0)), 22)
    more.has(geo, 'pressing', 'holes', 'weld')
    return geo


def links(x, half):
    """The two plates between both hinges, each with the disc that the upper one turns in."""
    geo = Geo()
    for hand in (-1, 1):
        at = x + hand * (half - 18)
        outline = [Vector((22 * math.cos(t), 22 * math.sin(t))) for t in np.linspace(math.pi, 2 * math.pi, 12)] + [Vector((26, M['fold_at'])), *[Vector((27 * math.cos(t), M['fold_at'] + 27 * math.sin(t))) for t in np.linspace(0.2, math.pi - 0.2, 10)], Vector((-26, M['fold_at']))]
        slab(geo, STEEL, outline, 3.6, frame(LOW(at + (0 if hand > 0 else 3.6) - 1.8, 0, 0), C(0, LOW.s, LOW.c), LOW.way), holes=[circle(0, 0, 11.6, 22), circle(0, 40, 7, 16)])
        m = more.facing(LOW(at - hand * 1.8, M['fold_at'], 0), C(-hand, 0, 0), C(0, 0, 1))
        lathe(geo, 'steel-bare', [(26, -0.4), (26, 4), (24.5, 5.4), (17, 5.4), (15, 7.4), (0.1, 7.4)], m, 32)
        lathe(geo, 'steel-zinc-plated', [(13, -4.6), (13, -1), (9, 0.4)], more.facing(LOW(at + hand * 1.8, M['fold_at'], 0), C(-hand, 0, 0), C(0, 0, 1)), 20)
    more.has(geo, 'pressing', 'holes', 'weld')
    return geo


def rails(geo, x, half, short=0):
    for hand in (-1, 1):
        at = x + hand * (half - 114)
        # Bent sheet, whose lips curl in around the upper one.
        rail = [(-21, 0), (21, 0), (21, 30), (13, 30), (13, 23), (15.2, 23), (15.2, 27.8), (18.8, 27.8), (18.8, 2.4), (-18.8, 2.4), (-18.8, 27.8), (-15.2, 27.8), (-15.2, 23), (-13, 23), (-13, 30), (-21, 30)]
        loft(geo, STEEL, [[C(at + a, REAR_FLOOR + 12 + b, z) for a, b in rail] for z in (HZ + 625 - (12 if short else 0), HZ - 95)])
        # The front foot steps down to the lower floor, the rear one lies on the upper.
        z = HZ + 625 - (12 if short else 0)
        toe = 22 if short else 0
        rows = [(z - 34, REAR_FLOOR + 12), (z + 4, REAR_FLOOR + 6), (z + 26, FRONT_FLOOR + 50), (z + 34, FRONT_FLOOR + 14), (z + 48 - toe / 4, FRONT_FLOOR + 4), (z + 72 - toe, FRONT_FLOOR + 4)]
        strip(geo, STEEL, [(at, b, a) for a, b in rows], 40, 5, (1, 0, 0))
        slab(geo, STEEL, rect(-20, 20, -40, 20, 10), 4, frame(C(at, REAR_FLOOR + 4, HZ - 90), C(1, 0, 0), C(0, 0, 1)))


# The side covers' outlines, from the lower hinge: (front, up). The outer one is read off Toyota UK's photo from the side, with the cushion's length as the scale.
HIGH = fillet([(-84, -100), (-104, 40), (-108, 120), (-78, 152), (-40, 150), (-16, 110), (2, 44), (60, 28), (163, 14), (226, -8), (268, -34), (367, -34), (428, -14), (466, 22), (464, -34), (420, -96), (372, -113), (-60, -113)], [14, 40, 30, 24, 22, 40, 30, 50, 60, 30, 30, 60, 30, 4, 60, 30, 20, 14], 6)
SLIM = fillet([(-72, -98), (-86, 30), (-96, 118), (-72, 142), (-44, 138), (-22, 98), (-2, 28), (22, -20), (80, -46), (330, -58), (420, -44), (436, -62), (410, -98), (-50, -108)], [14, 40, 26, 20, 18, 40, 40, 30, 60, 60, 16, 14, 24, 14], 6)


def side_cover(x, half, hand, tall):
    """One closed cover, a hollow shell with ribs and clips behind it. The tall one on the door's side has a hollow for its lever and one for the button."""
    geo = Geo()
    side = more.facing(C(x + hand * (half + 0.5), HY, HZ), C(hand, 0, 0), C(0, 0, 1))
    up = 1 if (side.to_3x3() @ Vector((0, 1, 0))).z > 0 else -1
    turn = lambda pts: [Vector((p[0], p[1] * up)) for p in (pts if up > 0 else pts[::-1])]
    deep = 15 if tall else 7
    more.body(geo, PLASTIC, side, turn(HIGH if tall else SLIM), 0, deep, 7 if tall else 3.5, draft=3, wall=2.4, steps=5)
    webs = (((-60, -104), (-66, 90)), ((-10, -104), (-10, 20)), ((60, -106), (60, 8)), ((140, -106), (140, 0)), ((240, -106), (240, -40)), ((330, -106), (330, -46)), ((-80, -60), (420, -66))) if tall else (((-50, -100), (-62, 100)), ((10, -100), (10, -20)), ((90, -100), (90, -58)), ((200, -100), (200, -62)), ((310, -98), (310, -66)))
    for a, b in webs:
        more.rib(geo, PLASTIC, side, (a[0], a[1] * up), (b[0], b[1] * up), deep - 5, 1.3, 2.2)
    for c, b in ((-66, 60), (100, -74), (300, -80)):
        more.boss(geo, PLASTIC, side, c, b * up, deep - 3.4, 4, 9, z=0.4)
    for c, b in ((-30, -86), (180, -84), (380, -76)):
        more.clip(geo, 'plastic-white', side @ Matrix.Translation((c, b * up, 2)) @ Matrix.Rotation(math.pi, 4, 'X'))
    if tall:
        # The lip around the lever's hollow, and the pocket around the button.
        hollow = fillet(turn([(38, -8), (47, 8), (166, -6), (232, -36), (258, -92), (244, -100), (92, -94), (62, -74)]), 12, 5)
        slab(geo, 'plastic-black', hollow, 1.2, side @ Matrix.Translation((0, 0, 15.2)), bevel=0.4)
    more.has(geo, 'molding', 'clips', 'ribs', 'bosses')
    return geo


def hinge_plate(x, half, hand):
    """The plate behind a side cover: a fork around the hinge, and a leg along the cushion. It closes the gap between cushion and cover."""
    geo = Geo()
    outline = fillet([(-50, -98), (46, -98), (50, -60), (92, -50), (92, -38), (26, -32), (12, 6), (6, 62), (-8, 104), (-20, 100), (-16, 60), (-34, 34), (-56, 56), (-66, 98), (-78, 94), (-70, 30), (-52, -30)], [6, 6, 12, 4, 4, 14, 20, 20, 5, 5, 16, 14, 16, 5, 5, 26, 20], 4)
    m = frame(C(x + hand * (half - 3.4), HY, HZ), C(0, 0, 1), C(0, 1, 0))
    slab(geo, 'plastic-black', outline, 1.6, m, holes=[rect(-42, 34, -86, -62, 4, 3), circle(70, -44, 2.6, 12)])
    for c, b0, b1 in ((-30, -96, -88), (20, -58, -40)):
        more.rib(geo, 'plastic-black', m, (c, b0), (c, b1), 2.6, 1.2, 0)
    more.has(geo, 'molding', 'clips', 'ribs')
    return geo


def collar(x, half, hand):
    """A horseshoe that closes the gap around the upper hinge, open to the top so that it can be pushed over it."""
    geo = Geo()
    rows = []
    for t in np.linspace(math.radians(-222), math.radians(42), 30):
        c, s = math.cos(t), math.sin(t)
        rows.append([tuple(LOW(x + hand * (half - a), M['fold_at'] + r * s, r * c)) for r, a in ((29, 26.4), (38, 26.4), (40, 25.6), (40, 23.6))])
    shell(geo, 'plastic-black', np.array(rows), 1.6, around=False, sharp=50)
    more.has(geo, 'molding', 'clips', 'ribs')
    return geo


def flap(x, half, hand):
    """A small bent cover on the back's side, above the hinge."""
    geo = Geo()
    rows = []
    for t in np.linspace(math.radians(52), math.radians(118), 12):
        c, s = math.cos(t), math.sin(t)
        rows.append([tuple(UP(x + hand * (half - a), r * s, r * c)) for r, a in ((43, 26), (44, 24), (44, 13), (41, 11))])
    shell(geo, 'plastic-black', np.array(rows), 1.6, around=False, sharp=50)
    more.has(geo, 'molding', 'clips', 'ribs')
    return geo


BESIDE = lines([(-60, 24), (24, 24), (70, -2), (480, -6)])
HOLLOW = lines([(-60, -4), (0, -4), (40, -12), (330, -12), (390, -8), (480, -8)])


def back(x, half):
    """Cover and foam. The seams start beside the headrest, come together below the shoulders, and run down almost level. Its rear is closed by the board."""
    geo, foam = Geo(), Geo()
    on = Pad(geo, UP, [(-60, -10), (-10, 26), (150, 32), (330, 27), (440, 18), (480, 6)], [(-60, -BEHIND + 14), (0, -BEHIND), (380, -BEHIND), (480, -BEHIND + 14)], [(-60, half - 36), (48, half - 36), (104, half - 13), (300, half - 10), (400, half - 18), (450, half - 34), (480, half - 54)],
             seams=[(-60, 0.54), (60, 0.5), (200, 0.45), (300, 0.47), (350, 0.53), (420, 0.63), (480, 0.7)], crosses=[(292, 34, 0.5)], bolster=[(-60, 4), (60, 10), (250, 15), (380, 9), (480, 0)], puff=4, x=x, power=5,
             cover=3.4, gone=lambda up, x, out, face: face < 0 and 40 < up < 396 and abs(x) < half - 54 or up < -36 and out < 7)
    on.dress(-50, 474)

    def floor(up, x):
        if up > 474:
            return None
        low = HOLLOW(up) + (BESIDE(up) - HOLLOW(up)) * ease((abs(x) - half + 56) / 10)
        return low - max(0, abs(x) - (half - 22 if up > 90 else half)) * 7

    on.foam(foam, floor, least=8)
    more.has(foam, 'molding')
    # Tags where the hooks for child seats hide.
    for hand in (-1, 1):
        if abs(x) > 50:
            at = UP(x + hand * 118, -24, 20)
            slab(geo, 'label-white', rect(-5, 5, -10, 10, 1), 0.7, frame(at, C(hand * 0.5, 0, 0.86), UP.way))
            more.raised(geo, 'plastic-black', more.facing(at + C(-0.86 * hand, 0, 0.5) * 0.5, C(-0.86 * hand, 0, 0.5), C(0, 1, 0)), 'ISO FIX', 2.8, 0.1)
    return geo, foam


def board(x, half):
    """The hard board that is the load floor when the back lies flat: carpet on a molded sheet, held by four hooks."""
    geo = Geo()
    m = frame(UP(x, 0, -BEHIND + 2), C(-1, 0, 0), UP.way)
    more.body(geo, 'plastic-soft-black', m, rect(-half + 40, half - 40, 26, 408, 34, 6), 0, 5, 3.5, steps=5)
    more.body(geo, 'plastic-soft-black', m, rect(-half + 62, half - 62, 48, 386, 24, 6), 4, 7.2, 2.5, steps=4)
    for a in (-1, 1):
        for up in (92, 330):
            more.clip(geo, 'plastic-white', m @ Matrix.Translation((a * (half - 70), up, 0)) @ Matrix.Rotation(math.pi, 4, 'X'))
    more.has(geo, 'molding', 'clips', 'ribs')
    return geo


def back_frame(x, half, plate):
    """A bent tube with a shell on each side, two bars across, two flat springs between them, the headrest's sockets, and a shelf for the lever."""
    geo = Geo()
    w = half - 44
    way = lambda a, up, out: UP(x + a, up, out)
    pipe(geo, STEEL, [way(a, up, out) for a, up, out in ((-w, 58, -27), (-w, 200, -28), (-w, 380, -29), (-w + 12, 430, -29), (-w + 44, 452, -29), (0, 455, -29), (w - 44, 452, -29), (w - 12, 430, -29), (w, 380, -29), (w, 200, -28), (w, 58, -27))], 9)
    for up, r in ((66, 7), (168, 7)):
        pipe(geo, STEEL, [way(a, up, -28) for a in (-w, 0, w)], r, 1.4, 80, 12)
    for hand in (-1, 1):
        outline = fillet([(-20, -18), (-12, 20), (16, 20), (60, -8), (300, -16), (300, -44), (70, -48), (10, -34)], [16, 14, 16, 30, 6, 6, 24, 20], 4)
        more.pressed(geo, STEEL, outline, lambda a, b, h, hand=hand: way(hand * (half - 29 + h), a, b), beads=[((90, -28), (250, -30), 14, -3)], holes=[circle(0, 0, 8, 18), circle(40, -14, 5, 14), circle(276, -30, 4, 12)], thick=1.6)
        # From the shell to the tube.
        loft(geo, STEEL, [[way(hand * a, up, b) for a, b in ((half - 29, -19), (w + 4, -19), (w + 4, -20.6), (half - 29, -20.6))] for up in (76, 292)])
    # Two sheets that hang from the upper bar, as wide as a hand, and give way.
    for hand in (-1, 1):
        grid = []
        for up in np.linspace(56, 446, 30):
            c = hand * (54 + 10 * math.sin(up / 446 * math.pi))
            wide = 26 - 6 * math.sin(up / 446 * math.pi)
            sag = -19 - 7 * math.sin(min(1, max(0, (up - 150) / 296)) * math.pi)
            grid.append([tuple(way(c + a, up, sag)) for a in np.linspace(-wide, wide, 5)])
        shell(geo, STEEL, np.array(grid), 1.0, around=False, sharp=60)
    for hand in (-1, 1):
        m = more.facing(way(hand * 58, 474, -18), UP.way, C(1, 0, 0))
        outer, inner_ = rect(-11, 11, -8, 8, 3, 3), rect(-9, 9, -6.4, 6.4, 2, 3)
        loft(geo, STEEL, [[m @ Vector((p.x, p.y, z)) for p in ring] for ring, z in ((outer, -62), (outer, -8), (inner_, -8), (inner_, -62), (outer, -62))], (False, False))
    # The shelf that the lever's box is screwed to.
    a = plate - x
    slab(geo, STEEL, rect(-17, 17, -18, 12, 5, 4), 1.8, more.facing(way(a, 452, -32), UP.way, C(1, 0, 0)), holes=[circle(-10, -8, 2.6, 12), circle(10, -8, 2.6, 12)])
    more.has(geo, 'pressing', 'holes', 'weld', 'beads', 'flange')
    return geo


def bezel(x):
    """The ring around the bar that a child seat's upper strap hooks into, at the back's lower rear."""
    geo = Geo()
    m = more.facing(UP(x, 2, -BEHIND + 17), UP(0, 0, -1) - UP(0, 0, 0), C(1, 0, 0))
    outer, inner_ = rect(-30, 30, -15, 15, 10, 5), rect(-19, 19, -7, 7, 5, 5)
    loft(geo, 'plastic-black', [[m @ Vector((p.x, p.y, z)) for p in ring] for ring, z in ((outer, 0), (outer, 8), (more.grown(outer, -2), 10), (more.grown(inner_, 2), 10), (inner_, 8), (inner_, 0), (outer, 0))], (False, False))
    tube(geo, 'steel-zinc-plated', [m @ Vector((a, 0, z)) for a, z in ((-24, 0.5), (-14, 4), (14, 4), (24, 0.5))], 3.2, step=5, n=10)
    more.has(geo, 'molding', 'clips', 'ribs')
    return geo


def lever(geo, plate):
    y, z = UP.at(488, -14)
    m = upright((plate, y, z), (0, UP.c, -UP.s), (1, 0, 0))
    more.body(geo, PLASTIC, m, rect(-26, 26, -18, 18, 6, 5), -4, 4, 2.5, steps=4)
    for k in range(4):
        more.rib(geo, PLASTIC, m, (-18, -10 + 5 * k), (18, -10 + 5 * k), 0.8, 1.4, z=4)
    more.has(geo, 'molding', 'bosses')


def cable(name, above, x, half, plate):
    """From the shoulder's lever down inside the back to the upper hinge, and on past it to the lower one."""
    geo = Geo()
    hand = 1 if plate > x else -1
    s = hand * (half - 60)
    way = [UP(plate - hand * 4, 426, -44), UP(plate - hand * 10, 404, -45), UP(x + s, 330, -46), UP(x + s, 180, -44), UP(x + s, 70, -42), UP(x + s, 26, -40)]
    more.skin(geo, 'plastic-black', more.along(way, 6), 2.6, 10)
    lathe(geo, 'steel-zinc-plated', [(4.4, 0), (4.4, 16), (2, 18), (2, 22)], more.facing(way[0], way[0] - way[1]), 12)
    for t in (150, 290):
        more.tie(geo, UP(x + s, t, -45), UP.way, 5.4)
    more.has(geo, 'shape')
    node(f'{name}-cable', f'{name}-back', UP(x + s, 200, -44), geo)
    geo = Geo()
    start, stop = way[-1], LOW(x + hand * (half - 40), 20, -30)
    more.skin(geo, 'plastic-black', more.along([start, start.lerp(stop, 0.5) + C(0, 0, -7), stop], 4), 2.6, 10)
    kit.flex(f'{name}-cable-end', f'{name}-group', geo, (f'{name}-back', above), start, stop)


def seat(name, x, half, outer):
    """`outer`: the side that the levers are on. The seat between has its shoulder lever on the car's left."""
    node(f'{name}-group', 'middle-row', C(0, 0, 0))
    geo = Geo()
    rails(geo, x, half, SHORT * (not outer))
    more.has(geo, 'pressing', 'holes', 'spot-welds')
    node(f'{name}-rails', f'{name}-group', C(x, REAR_FLOOR, HZ), geo)
    spots = [(x + hand * (half - 114), y, HZ + z) for hand in (-1, 1) for y, z in ((FRONT_FLOOR + 6.6, 684 - SHORT * (not outer)), (REAR_FLOOR + 6.1, -112))]
    for k, spot in enumerate(spots, 1):
        bolts(f'{name}-bolt-{k}', f'{name}-group', [spot])
    for k, hand in enumerate((-1, 1), 1):
        # The peg that finds its hole in the floor, behind the front bolt.
        geo = Geo()
        spot = C(x + hand * (half - 114), REAR_FLOOR + 11.6, HZ + 584)
        lathe(geo, 'plastic-black', [(0.1, -12), (3, -12), (4.2, -9), (4.2, -4), (8.5, -4), (8.5, -1.2), (7, 0), (0.1, 0)], more.facing(spot, C(0, 1, 0)), 18)
        more.has(geo, 'molding')
        node(f'{name}-peg-{k}', f'{name}-group', spot, geo)
    moving(name, f'{name}-group', (x, REAR_FLOOR + 30, HZ), slider(x, half))
    cover, foam = cushion(x, half)
    node(f'{name}-cushion', name, C(x, HY, HZ + 220), cover)
    node(f'{name}-cushion-foam', name, C(x, HY - 40, HZ + 220), foam)
    node(f'{name}-frame', name, C(x, HY + PAN, HZ + 200), frame_(x, half))
    node(f'{name}-hinge-base', name, C(x, HY, HZ), hinge_base(x, half))
    for k, hand in enumerate((-1, 1), 1):
        bolts(f'{name}-hinge-bolt-{k}', name, [(x + hand * (half - 5.8), HY - 74, HZ + c) for c in (-28, 20)], way=(hand, 0, 0), size=(12, 5, 10, 14, 17))
        node(f'{name}-side-cover-{k}', name, C(x + hand * half, HY - 30, HZ + 160), side_cover(x, half, hand, outer and hand > 0))
        node(f'{name}-hinge-plate-{k}', name, C(x + hand * (half - 3), HY - 10, HZ - 10), hinge_plate(x, half, hand))
        # The clip on the rail's rear end, which keeps feet off its edge.
        geo = Geo()
        spot = C(x + hand * (half - 114), REAR_FLOOR + 43, HZ - 30)
        m = more.facing(spot, C(0, 1, 0), C(1, 0, 0))
        more.body(geo, 'plastic-black', m, rect(-13, 13, -9, 9, 3, 3), 0, 3, 1)
        for a in (-12, 12):
            more.body(geo, 'plastic-black', more.facing(spot + C(a, -9, 0), C(math.copysign(1, a), 0, 0), C(0, 0, 1)), rect(-9, 9, -11, 11, 2, 2), 0, 1.8, 0.4)
        more.has(geo, 'molding', 'clips')
        if hand > 0:
            node(f'{name}-rail-end', name, spot, geo)
    # Hoods over the rails' front ends: each covers the foot down to the lower floor, as in the photo from the side.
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
            # The rear one is flat: a frame around the slot in the carpet, open to the front, that lets the seat pass.
            m = frame(C(at, REAR_FLOOR + 25.8, z), C(1, 0, 0), C(0, 0, 1))
            ring = fillet([(-37, -24), (37, -24), (37, 90), (26, 90), (26, 12), (-26, 12), (-26, 90), (-37, 90)], [12, 12, 5, 5, 8, 8, 5, 5], 4)
            down = -1 if (m.to_3x3() @ Vector((0, 0, 1))).z > 0 else 1
            slab(geo, PLASTIC, ring, 2.4, m)
            rim = more.grown(ring, -1.2)
            loft(geo, PLASTIC, [[m @ Vector((p.x, p.y, h * down)) for p in one] for one, h in ((ring, 0.2), (ring, 1.4), (rim, 1.4), (rim, 0.2))], (False, False))
        more.has(geo, 'molding', 'clips', 'ribs')
        node(f'{name}-track-cover-{k}', f'{name}-group', C(x + hand * (half - 114), y + 12, z), geo)
    above = name
    if outer:
        above = f'{name}-tilt'
        moving(above, name, (x, HY, HZ), links(x, half))
    else:
        node(f'{name}-links', name, C(x, HY, HZ), links(x, half))
    geo = Geo()
    lower_back(geo, x, half)
    node(f'{name}-lower-back', above, LOW(x, 40, 0), geo)
    plate = x + (half - 78 if outer else half - 62)
    cover, foam = back(x, half)
    on = f'{name}-back'
    moving(on, above, (x, FY, FZ), cover)
    node(f'{on}-foam', on, UP(x, 200, 10), foam)
    node(f'{on}-frame', on, UP(x, 200, -28), back_frame(x, half, plate))
    node(f'{on}-board', on, UP(x, 220, -BEHIND), board(x, half))
    node(f'{on}-bezel', on, UP(x, 2, -BEHIND + 12), bezel(x))
    for k, hand in enumerate((-1, 1), 1):
        node(f'{name}-collar-{k}', above, LOW(x + hand * (half - 28), M['fold_at'], 0), collar(x, half, hand))
        node(f'{name}-flap-{k}', on, UP(x + hand * (half - 24), 40, 0), flap(x, half, hand))
    cable(name, above, x, half, plate)
    # The box around the lever, and the headrest's sockets.
    geo = Geo()
    m = upright((lambda y, z: (plate, y, z))(*UP.at(455, -22)), (0, UP.c, -UP.s), (1, 0, 0))
    ring, hole = rect(-37, 37, -31, 31, 9, 5), rect(-29, 29, -22, 22, 6, 5)
    loft(geo, PLASTIC, [[m @ Vector((p.x, p.y, h)) for p in one] for one, h in ((ring, 6), (ring, 24), (more.grown(ring, -4), 30), (more.grown(hole, 2), 30), (hole, 27), (hole, 6), (ring, 6))], (False, False))
    more.has(geo, 'molding', 'clips', 'ribs')
    node(f'{name}-lever-frame', f'{name}-back', UP(plate, 470, -22), geo)
    geo = Geo()
    sleeves(geo, UP, (482, -18), x, 58)
    node(f'{name}-headrest-support', f'{name}-back', UP(x, 482, -18), geo)
    geo = Geo()
    lever(geo, plate)
    y, z = UP.at(484, -34)
    moving(f'{name}-lever', f'{name}-back', (plate, y, z), geo)
    headrest(name.replace('seat', 'headrest'), f'{name}-back', UP, (482, -18), x, [(4, 40), (50, 62), (115, 64), (165, 46), (188, 12)], [(4, -34), (70, -52), (140, -44), (188, -16)], [(4, 112), (60, 117), (130, 117), (188, 104)], posts=58, long_=130, round_=62, power=3.8, seam=0.8)
    if outer:
        geo = Geo()
        m = more.facing(C(x + half + 18, HY - 84, HZ + 90), C(1, 0, 0), C(0, 0, 1))
        up = 1 if (m.to_3x3() @ Vector((0, 1, 0))).z > 0 else -1
        paddle = [(-46, 78), (-46, 58), (6, 12), (18, 22), (64, 26), (76, 40), (74, 72), (-28, 90)]
        more.body(geo, PLASTIC, m, fillet([Vector((a, b * up)) for a, b in (paddle if up > 0 else paddle[::-1])], 8, 5), 0, 14, 4.5, steps=4)
        more.has(geo, 'bosses')
        moving(f'{name}-side-lever', name, (x + half + 24, HY - 80, HZ + 90), geo)
        # The button in the cover's arm lets the back fold on, and stands in a frame of its own.
        m = more.facing(C(x + half + 14, HY + 92, HZ - 48), C(1, 0, 0), C(*LOWWAY))
        geo = Geo()
        more.body(geo, 'plastic-black', m, rect(-24, 24, -13, 13, 6, 5), 0, 8, 2.5, steps=4)
        more.raised(geo, 'label-white', m @ Matrix.Translation((8, 0, 8)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), '^', 9, 0.12)
        more.has(geo, 'bosses', 'molding', 'ribs')
        moving(f'{name}-fold-button', name, (x + half + 14, HY + 92, HZ - 48), geo)
        geo = Geo()
        ring, hole = rect(-34, 34, -21, 21, 10, 5), rect(-26, 26, -15, 15, 7, 5)
        loft(geo, 'plastic-black', [[m @ Vector((p.x, p.y, h)) for p in one] for one, h in ((ring, 0.8), (ring, 2.6), (more.grown(ring, -1.6), 4), (more.grown(hole, 1.6), 4), (hole, 2.6), (hole, 0.8), (ring, 0.8))], (False, False))
        more.has(geo, 'molding', 'clips', 'ribs')
        node(f'{name}-button-frame', name, C(x + half + 16, HY + 92, HZ - 48), geo)
    geo = Geo()
    y = REAR_FLOOR + 32.5
    r = half - 149
    bar(geo, STEEL, [C(x - r, y, HZ + 270), C(x - r, y, HZ + 380), C(x - r + 30, y - 4, HZ + 484), C(x + r - 30, y - 4, HZ + 484), C(x + r, y, HZ + 380), C(x + r, y, HZ + 270)], 5.5)
    moving(f'{name}-slide-bar', name, (x, y, HZ + 270), geo)
    for k, hand in enumerate((-1, 1), 1):
        slide_lock(f'{name}-slide-lock', k, name, x, hand, half - 114, REAR_FLOOR + 43.6, HZ + 176, 21, 3)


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
    under = lambda x: float(shape.S['roof-low'](np.array([[abs(x), z]]))[0][0][1]) - 52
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
