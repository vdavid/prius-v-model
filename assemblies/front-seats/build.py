"""
Builds both front seats with rails, height arms, belts, and buckles, with Blender. Run by blender/make.sh. Shapes: the rescue sheet's side
and top view, Toyota UK's photos, and the catalog's drawings (docs/measurements/seats.md). Places are [left, up, front] in the car's mm.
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
import airbags  # noqa: E402
import gears  # noqa: E402
import details as more  # noqa: E402
import shape  # noqa: E402

F = ROWS['front']
X, (HY, HZ), LEAN = F['x'], F['hinge'], F['lean']
RAIL = 205  # how far each rail is from the seat's middle
# Upholstery touches what stands beside it, posts stand in their guides, and belts run through theirs.
MEANT = [('front-belt-left-end-cover', 'front-belt-left-low'), ('front-belt-right-end-cover', 'front-belt-right-low'), ('front-belt-left-end-cover', 'front-belt-left-end$'), ('front-belt-right-end-cover', 'front-belt-right-end$'),
         ('front-buckle', 'look-front-buckle'), ('front-buckle', 'front-seat-left-inner-shield'), ('front-buckle', 'front-seat-right-inner-shield'), ('front-buckle', 'look-front-belt'), ('look-front-belt', 'look-front-buckle'),
         ('front-belt-left-low', 'front-belt-left-end'), ('front-belt-right-low', 'front-belt-right-end'), ('front-belt-left', 'front-belt-left-reel'), ('front-belt-right', 'front-belt-right-reel'), ('front-belt', 'front-belt'),
         # Foam and covers press on each other, on what they lie on, and on what's sewn or put through them.
         *[(a.replace('SIDE', side), b.replace('SIDE', side)) for side in ('left', 'right') for a, b in (
             ('look-front-seat-SIDE-back$', 'look-front-seat-SIDE-cushion$'), ('look-front-seat-SIDE-back$', 'front-seat-SIDE-cushion-foam'), ('front-seat-SIDE-back-foam', 'front-seat-SIDE-cushion-foam'), ('front-seat-SIDE-back-foam', 'look-front-seat-SIDE-cushion$'),
             ('look-front-seat-SIDE-back$', 'front-seat-SIDE-back-foam'), ('look-front-seat-SIDE-cushion$', 'front-seat-SIDE-cushion-foam'), ('front-seat-SIDE-cushion-heater', 'front-seat-SIDE-cushion-foam'), ('front-seat-SIDE-cushion-heater', 'look-front-seat-SIDE-cushion$'),
             ('front-seat-SIDE-back-heater', 'front-seat-SIDE-back-foam'), ('front-seat-SIDE-back-heater', 'look-front-seat-SIDE-back$'), ('front-seat-SIDE-headrest-support', 'look-front-seat-SIDE-back$'), ('front-seat-SIDE-headrest-support', 'front-seat-SIDE-back-foam'),
             ('front-seat-SIDE-headrest-support', 'look-front-headrest'), ('front-seat-SIDE-headrest-support', 'front-seat-SIDE-back-frame'), ('look-front-headrest', 'front-seat-SIDE-back-frame'), ('look-front-headrest', 'front-seat-SIDE-back-foam'), ('look-front-headrest', 'look-front-seat-SIDE-back$'),
             *[(f'front-seat-SIDE-{hard}', soft) for hard in ('side-shield', 'inner-shield', 'frame') for soft in ('look-front-seat-SIDE-cushion$', 'front-seat-SIDE-cushion-foam')],
             # The frame's side shells and the rod between them come out of the cover through a slit on each side, at the hinge. It isn't drawn.
             ('front-seat-SIDE-back-frame', 'look-front-seat-SIDE-back$'),
             # Pins, hooks, and studs through the steel that they hold on to.
             ('front-seat-SIDE$', 'front-seat-SIDE-arm'), ('front-seat-SIDE-frame', 'front-seat-SIDE-arm'), ('front-seat-SIDE-frame', 'front-seat-SIDE-springs'), ('front-seat-SIDE-arm-rear', 'front-seat-SIDE-springs'), ('front-seat-SIDE-back-frame', 'front-seat-SIDE-back-springs'),
             ('front-seat-SIDE-airbag$', 'front-seat-SIDE-back-frame'), ('front-seat-SIDE-peg', 'front-seat-SIDE-rails'), ('front-seat-SIDE-track-cover', 'front-seat-SIDE-rails'), ('front-seat-SIDE-recliner', 'front-seat-SIDE-back-frame'))],
         ('front-seat-slide-lock-', 'front-seat-slide-lock-bearing'), ('front-seat-slide-lock-', 'front-seat-right-rails'), ('seat-wire-front', 'front-seat-left-frame'), ('seat-wire-front', 'front-seat-power-switch'), ('seat-wire-front', 'front-seat-lumbar-switch'), ('seat-wire-front-lead', 'seat-wire-front'), ('front-seat-lift-motor', 'front-seat-lift-pinion'), ('front-seat-recline-motor', 'front-seat-left-back-frame'), ('front-seat-recline-motor', 'front-seat-left-back-foam'), ('front-seat-recline-motor', 'look-front-seat-left-back$'), ('front-seat-lift-sector', 'front-seat-left-arm-rear'), ('front-seat-recline-lever', 'front-seat-right-side-shield'),
         ('front-seat-lumbar-switch', 'front-seat-left-side-shield'), ('front-seat-power-switch', 'front-seat-left-side-shield'), ('seat-knob', 'front-seat-left-side-shield'), ('seat-knob', 'front-seat-power-switch')]


def wall(y, z, deep):
    """A place inside the car's side, `deep` below the paint."""
    return float(shape.ring(shape.at(z, y)[None], -deep)[0][0][0])


PLATE = 216  # the cushion frame's side plates, from the seat's middle
AXLE = (-118, -15, 300)  # where the arms carry the cushion: height, and front of the rear and the front one


def at(x, y, z):
    """A place from the seat's middle and its hinge."""
    return C(X + x, HY + y, HZ + z)


def lines(points):
    a, b = np.array(points, float).T
    return lambda v: float(np.interp(v, a, b))


# The cushion from the inside out: the frame's upper edges, and the foam's hollow just above them.
SIDE_TOP = lines([(-76, -52), (50, -48), (90, -58), (200, -66), (330, -56), (420, -34), (470, -42)])
SPRING = lines([(-15, -101), (20, -99), (325, -64)])
PAN_TOP = lines([(318, -62), (335, -52), (430, -28), (474, -26), (500, -30)])


# How far foam and cover reach down outside of the frame: behind the side covers there's room for switches and buckle.
SKIRT = lines([(-34, -84), (60, -84), (92, -46), (120, -42), (300, -52), (430, -64)])


def pan_front(x):
    """How far the pan reaches ahead: its corners are round."""
    return 489 - 44 * min(1, abs(x) / PLATE) ** 3.2


def cushion(name):
    """Cover, heater mat, and foam. Returns their three shapes."""
    cover, foam, heater = Geo(), Geo(), Geo()
    seat = Flat((HY, HZ))
    size(520, 'measured', 'front seat width, off the rescue sheet')
    # The middle panel widens to the front and runs over its edge. The sides stand up beside the thighs, and end before that edge.
    # At the rear it's narrower, since the hinges stand beside it.
    top = Pad(cover, seat, [(-34, -34), (60, -18), (150, -6), (260, 8), (380, 36), (460, 58), (505, 52), (526, 26)], [(-34, -104), (180, -112), (330, -118), (440, -114), (526, -66)], [(-34, 176), (50, 184), (84, 226), (110, 246), (200, 254), (400, 258), (480, 250), (526, 226)],
              seams=[(-34, 0.6), (200, 0.6), (330, 0.66), (430, 0.8), (526, 0.86)], crosses=[(238, 26, 0.6)], bolster=[(-34, 8), (90, 30), (160, 42), (270, 52), (370, 40), (450, 14), (526, 2)], puff=6, x=X, power=4.2, round_=46,
              cover=4.0, gone=lambda up, x, out, face: up < 424 and (out < SKIRT(up) - 4 or face < 0 and abs(x) < 236))
    top.dress(20, 486, across=False)

    def floor(up, x):
        a = abs(x)
        if up > pan_front(x) + 5 or up > 432 and a > 226:
            return None
        low = SPRING(up) + 4 if up < 322 else PAN_TOP(up) + 1.5
        side = max(low, SIDE_TOP(up) + 2.5, SKIRT(up) if up < 428 else -99)
        return low + (side - low) * ease((a - 180) / 14)

    top.foam(foam, floor)
    top.mat(heater, (40, 470), 0.5)
    more.has(foam, 'molding')
    return cover, foam, heater


def frame_side(geo, hand):
    """One pressed side plate, with its edges turned in and holes that save weight."""
    place = lambda a, b, h: at(hand * (PLATE + h), b, a)
    # The hinge's bracket is bolted to its rear end, so there it stays flat.
    outline = fillet([(-74, -132), (-76, -60), (-62, -50), (50, -48), (90, -58), (200, -66), (330, -56), (420, -34), (442, -42), (448, -72), (400, -100), (330, -136), (40, -140)], [14, 14, 10, 24, 40, 60, 60, 20, 14, 20, 30, 40, 40], 4)
    more.pressed(geo, STEEL, outline, place, beads=[((120, -96), (290, -92), 26, -4), ((345, -84), (425, -70), 20, -4)], holes=[circle(-15, AXLE[0], 7.5, 20), circle(300, AXLE[0], 5.5, 16), circle(62, -88, 13, 22), circle(320, -88, 6, 14), rect(96, 110, -76, -66, 2), circle(-46, -74, 5.4, 14), circle(24, -72, 5.4, 14)], thick=1.8)
    lip = lambda table: [[at(hand * (PLATE - d), y - r, z) for d, r in ((0, 0), (0, 1.8), (11, 1.8), (11, 0))] for z, y in table]
    loft(geo, STEEL, lip([(z, SIDE_TOP(z) + 0.2) for z in np.linspace(96, 440, 18)]))
    loft(geo, STEEL, lip([(z, -138.3 + max(0, z - 40) * 0.0138 + max(0, z - 330) * 0.51) for z in np.linspace(60, 396, 14)]))


def pan(geo):
    """The pressed sheet across the front: two long grooves, four windows for the springs' hooks, and a deep, round lip under the knees."""
    xs = np.linspace(-PLATE + 1, PLATE - 1, 85)
    grid, windows = [], []
    for k, x in enumerate(xs):
        z1 = pan_front(x)
        line = [(318, -76), (318.5, -66), (321, -63), (327, -58), *[(z, PAN_TOP(z)) for z in np.linspace(335, z1 - 18, 26)], (z1 - 9, -28), (z1 - 3, -33), (z1, -41), (z1 + 1, -58), (z1 - 1, -78), (z1 - 5, -90), (z1 - 11, -95)]
        row, out = [], []
        for z, y in line:
            if y > -60 and z < z1 - 8:
                # A long oval, pressed in, with a rib left standing in it.
                far = math.hypot(max(0, abs(x) - 138), (z - 425) * 1.15)
                y -= 7 * ease((30 - far) / 9) - 7 * ease((10 - far) / 6)
            row.append(tuple(at(x, y, z)))
            out.append(any(abs(x - w) < 8.5 for w in (-122, -42, 42, 122)) and 338 < z < 358)
        grid.append(row)
        windows.append(out)
    shell(geo, STEEL, np.array(grid), 1.4, np.array(windows), around=False, sharp=50)
    for hand in (-1, 1):
        for z in (350, 400, 446):
            lathe(geo, STEEL, [(7, 0), (6.5, 1.6), (0.1, 2)], more.facing(at(hand * (PLATE + 1), -78 + (z - 350) * 0.2, z), C(hand, 0, 0)), 14)


def seat_frame():
    geo = Geo()
    for hand in (-1, 1):
        frame_side(geo, hand)
        # A sleeve for each axle, and the stud for buckle and belt.
        for z, r in ((AXLE[1], 16), (AXLE[2], 9)):
            lathe(geo, 'steel-zinc-plated', [(r, -2), (r, 1), (r - 3, 1.6), (0.1, 1.6)], more.facing(at(hand * (PLATE + 5.6), AXLE[0], z), C(hand, 0, 0)), 20)
    pan(geo)
    more.has(geo, 'pressing', 'beads', 'holes', 'flange', 'spot-welds')
    return geo


def springs():
    """Four bent wires that hang between the pan's windows and the tube at the rear, two more that tie them, and the mat clipped onto them."""
    geo = Geo()
    for x in (-122, -42, 42, 122):
        corners = [(x, 350), (x, 322)]
        for n in range(6):
            z, side = 300 - 44 * n, 20 if n % 2 else -20
            corners += [(x + side, z), (x + side, z - 26)]
        corners += [(x, 34), (x, -6)]
        bent = fillet([Vector(p) for p in corners] + [Vector((x + 300, 0))], 7, 4)[:-1]
        tube(geo, 'steel-bare', [at(a, SPRING(min(z, 322)) + (0 if z < 326 else 4), z) for a, z in [tuple(p) for p in bent if p.x < x + 40]], 1.7, step=7, n=8)
        # Around the tube: the hook.
        tube(geo, 'steel-bare', [at(x, AXLE[0] + 15 * math.cos(t), AXLE[1] + 15 * math.sin(t)) for t in np.linspace(0.75, -2.6, 9)], 1.7, step=5, n=8)
        more.body(geo, 'plastic-white', more.facing(at(x, AXLE[0] + 12.8, AXLE[1]), C(0, 1, 0), C(1, 0, 0)), rect(-10, 10, -7, 7, 2, 2), 0, 6, 1.5)
    for z in (242, 110):
        tube(geo, 'steel-bare', [at(a, SPRING(z) - 3.6, z + (6 if k % 2 else -6)) for k, a in enumerate(np.linspace(-190, 190, 15))], 1.4, step=9, n=6)
        for x in (-122, -42, 42, 122):
            more.body(geo, 'plastic-white', more.facing(at(x + (20 if z > 200 else -20) * (1 if z > 200 else 1), SPRING(z) - 6, z), C(0, 1, 0), C(1, 0, 0)), rect(-6, 6, -9, 9, 2, 2), -1, 7.4, 1.5)
    more.has(geo, 'shape')
    return geo


def shield(geo):
    """The plastic cover on the seat's outer side: around the hinge, and along the cushion with a hollow for the switches. A thin wall, with ribs and clips behind it."""
    outline = fillet([(-105, -40), (-100, 40), (-60, 88), (-5, 85), (30, 20), (120, -20), (300, -32), (430, -46), (496, -66), (478, -108), (330, -128), (190, -120), (-40, -122), (-90, -104)], [18, 30, 30, 26, 40, 60, 60, 18, 18, 30, 40, 40, 30, 20], 6)
    side = more.facing(C(X + 254.5, HY, HZ), C(1, 0, 0), C(0, 0, 1))
    flip = 1 if (side.to_3x3() @ Vector((0, 1, 0))).z > 0 else -1
    turned_ = lambda points: [Vector((p[0], flip * p[1])) for p in (points if flip > 0 else points[::-1])]
    more.body(geo, PLASTIC, side, turned_(outline), 0, 15, 7, draft=3, wall=2.6, steps=5)
    hollow = fillet([(60, -38), (300, -48), (400, -60), (408, -90), (320, -110), (60, -110)], [16, 40, 14, 14, 30, 16], 5)
    more.body(geo, PLASTIC, side, turned_(hollow), 14, 17.5, 2.5, steps=3)
    # Behind it, as on the one of the second Prius: a web of ribs with bosses where they cross.
    for a, b in (((-60, -104), (-60, 60)), ((-6, -108), (-6, 64)), ((60, -104), (60, -18)), ((130, -106), (130, -34)), ((210, -108), (210, -40)), ((290, -112), (290, -46)), ((370, -110), (370, -52)), ((-84, -62), (440, -74)), ((-60, 0), (22, 0)), ((-60, 0), (60, -104))):
        more.rib(geo, PLASTIC, side, (a[0], a[1] * flip), (b[0], b[1] * flip), 9, 1.4, 3.6)
    for z in (60, 210, 370):
        more.boss(geo, PLASTIC, side, z, -68 * flip, 10, 4, 9, z=2.6)
    for z, y in ((-60, 40), (130, -48), (290, -58), (440, -80)):
        more.clip(geo, 'plastic-white', side @ Matrix.Translation((z, y * flip, 2.4)) @ Matrix.Rotation(math.pi, 4, 'X'))
    more.has(geo, 'molding', 'clips', 'ribs', 'bosses')


AIRBAG = (264, -7)  # the side airbag's middle on the back: (up, out)
BACK_SIDE = lines([(-36, 26), (60, 26), (84, 20), (110, 12), (240, 9.5), (470, 7), (605, 6)])
BACK_MIDDLE = lines([(-36, 9), (20, 9), (40, 4), (90, -2), (430, -2), (510, 6), (605, 6)])


def back(name):
    """Cover, foam, and heater mat of the backrest."""
    geo, foam, heater = Geo(), Geo(), Geo()
    place = Back((HY, HZ), LEAN)

    def rear(up, share):
        """What the cover's rear shows: a yoke's seam, a panel with seams on both sides, and the pocket's mouth."""
        s = abs(share)
        z = -2.2 * math.exp(-(((up - 470) / 3.5) ** 2)) - 2.2 * math.exp(-(((s - 0.62 + 0.1 * (up / 600)) * 250 / 3.5) ** 2)) * min(1, max(0, (470 - up) / 12))
        mouth = 300 + 34 * (s / 0.5) ** 2 * (1 if s < 0.56 else 0)
        if s < 0.54:
            inside = ease((0.54 - s) / 0.05)
            z += inside * 12 * ease((up - 70) / 60) * (1 if up < mouth else 0) * max(0, min(1, (mouth - up + 3) / 3))
            z -= 1.6 * math.exp(-(((up - 180) / 3) ** 2)) * inside
        return z

    on = Pad(geo, place, [(-36, 4), (60, 36), (170, 44), (330, 32), (480, 34), (560, 24), (605, 4)], [(-36, -50), (100, -64), (300, -78), (480, -62), (605, -30)], [(-36, 170), (46, 178), (84, 226), (110, 242), (300, 258), (430, 250), (520, 224), (575, 196), (605, 172)],
             seams=[(-36, 0.62), (60, 0.6), (200, 0.53), (320, 0.56), (400, 0.68), (450, 0.82), (605, 0.9)], fade=[(-36, 1), (430, 1), (470, 0), (605, 0)], crosses=[(392, 74, 0.86)],
             bolster=[(-36, 10), (60, 30), (180, 46), (300, 42), (400, 20), (470, 4), (605, 0)], puff=5, x=X, rear_relief=rear, power=4.6,
             # Its lower end stays open between the hinges, where frame and zip are.
             cover=4.0, gone=lambda up, x, out, face: face < 0 and up < 20)
    on.dress(-26, 598)
    for u in (464, 476):
        on.stitch([(u, s) for s in np.linspace(-0.9, 0.9, 24)], face=-1)

    def floor(up, x):
        if up > 598.5:
            return None
        a = abs(x)
        low = BACK_MIDDLE(up) + (BACK_SIDE(up) - BACK_MIDDLE(up)) * ease((a - 166) / 12)
        if x > 0 and 94 < up < 438:
            # The side airbag's room.
            low += (AIRBAG[1] + 29 - low) * ease((x - 170) / 14) * ease((up - 94) / 24) * ease((438 - up) / 24)
        # Outside of the frame its edge reaches back around it.
        edge = 246 if x > 0 and 106 < up < 426 else 208 if up > 70 else 230
        return low - max(0, a - edge) * 7

    on.foam(foam, floor, least=7, lo=14)
    on.mat(heater, (20, 440), 0.46)
    more.has(foam, 'molding')
    # The pocket's mouth stands open a little, and one sees its dark lining. Below it the guide to folding the seats is printed on the cover.
    rows = []
    for s in np.linspace(-0.5, 0.5, 25):
        low = 303 + 34 * (s / 0.5) ** 2
        lens = 26 * (1 - (abs(s) / 0.5) ** 2.4) + 0.5
        rows.append([on.at(up, s, 0.9, -1)[0] for up in np.linspace(low, low + lens, 5)])
    loft(geo, 'fabric-black', rows, caps=(False, False))
    p, n = on.at(120, 0, 1.2, -1)
    n = (n - place.way * n.dot(place.way)).normalized()
    more.label(geo, frame(p + n * 1.5, place.way.cross(n), place.way), 'seat-fold-guide')
    # The airbag's tag, sewn into the outer edge.
    at_, n = on.at(330, 0.985)
    slab(geo, 'thread-gray', rect(-9, 9, -4, 4, 1), 0.8, frame(at_ + n * 4, n, place.way))
    return geo, foam, heater


def inner_shield(geo):
    """The plate on the seat's inner side: a round cover over the hinge, and a strip along the cushion that ends at the buckle."""
    side = more.facing(C(X - 252, HY, HZ), C(-1, 0, 0), C(0, 0, 1))
    flip = 1 if (side.to_3x3() @ Vector((0, 1, 0))).z > 0 else -1
    outline = fillet([(-52, -62), (-56, 20), (-34, 56), (20, 52), (46, 12), (120, -34), (330, -40), (424, -14), (436, -62), (330, -104), (60, -110), (-20, -96)], [24, 30, 26, 26, 30, 60, 50, 16, 16, 30, 40, 24], 6)
    more.body(geo, PLASTIC, side, [Vector((p.x, flip * p.y)) for p in (outline if flip > 0 else outline[::-1])], 0, 9, 4, draft=3, wall=2.4, steps=4)
    for z, y0, y1 in ((60, -98, -8), (140, -98, -42), (240, -98, -44), (340, -94, -46)):
        more.rib(geo, PLASTIC, side, (z, y0 * flip), (z, y1 * flip), 4, 1.3, 2.8)
    for x, y in ((390, -44), (200, -78), (20, -70)):
        more.clip(geo, 'plastic-black', side @ Matrix.Translation((x, flip * y, 2)) @ Matrix.Rotation(math.pi, 4, 'X'))
    more.has(geo, 'molding', 'clips', 'ribs')


def recliner(hand):
    """
    One hinge: a disc with an eccentric gear inside, welded to the back's side plate, and the bracket that it turns in, which two bolts tie to the
    cushion's frame. The gear can't be pushed back from outside: that's what holds the back in a crash.
    """
    geo = Geo()
    m = more.facing(at(hand * 197.6, 0, 0), C(hand, 0, 0), C(0, 0, 1))
    lathe(geo, 'steel-bare', [(9, 0), (37, 0), (38, 1), (38, 7), (36, 8.2), (30, 8.2), (28, 10.6), (15, 10.6), (13, 12.4), (0.1, 12.4)], m, 40)
    bracket = fillet([(-34, 26), (0, 42), (34, 26), (40, -20), (44, -78), (4, -92), (-64, -90), (-62, -50), (-40, -20)], [20, 34, 20, 30, 12, 20, 12, 16, 30], 5)
    place = lambda a, b, h: at(hand * (212.6 + h), b, a)
    more.pressed(geo, STEEL, bracket, place, holes=[circle(0, 0, 14, 24), circle(-46, -74, 5.4, 14), circle(24, -72, 5.4, 14)], thick=2.8)
    more.weld(geo, [at(hand * 213.2, 24 * math.sin(t), 24 * math.cos(t)) for t in np.linspace(0.4, 5.6, 14)], C(hand, 0, 0), 3)
    more.has(geo, 'pressing', 'weld', 'holes')
    return geo


def back_frame(geo):
    """
    What's inside the backrest: two pressed side shells, a bent tube over the top and down into them, a sheet with the headrest's two sockets, and
    the rod that turns both hinges together.
    """
    place = Back((HY, HZ), LEAN)
    way = lambda x, up, out: place(X + x, up, out)
    for hand in (-1, 1):
        outline = fillet([(-34, -20), (-22, 24), (18, 23), (58, 5), (240, 6), (330, 5), (452, 3), (470, -8), (462, -27), (330, -40), (190, -46), (70, -38), (10, -34)], [14, 16, 18, 40, 40, 40, 8, 8, 10, 40, 50, 30, 20], 4)
        plate = lambda a, b, h, hand=hand: way(hand * (195 + h), a, b)
        more.pressed(geo, STEEL, outline, plate, beads=[((70, -14), (170, -20), 20, 3.5), ((262, -18), (420, -12), 16, 3)], holes=[circle(0, 0, 7, 18), circle(205, -20, 9, 20), circle(235, -20, 5, 14), circle(48, -8, 5, 14), circle(440, -12, 4, 12), circle(188, 0, 3.4, 12), circle(338, -1, 3.4, 12)], thick=1.5)
        lip = lambda out, turn: loft(geo, STEEL, [[way(hand * (195 - d), up, out(up) + turn * r) for d, r in ((0, 0), (0, 1.5), (12, 1.5), (12, 0))] for up in np.linspace(86, 440, 14)])
        lip(lines([(86, 9), (110, 5), (240, 6), (330, 5), (452, 3)]), -1)
        lip(lines([(70, -38), (190, -45.5), (330, -39.6), (462, -27)]), 1)
        # The seam where shell and tube are welded.
        more.weld(geo, [way(hand * 193.4, up, 0.5) for up in np.linspace(380, 446, 8)], place(0, 0, 1) - place(0, 0, 0), 3)
    pipe(geo, STEEL, [way(a, up, -12) for a, up in ((-183, 370), (-183, 450), (-180, 515), (-150, 565), (-95, 577), (0, 578), (95, 577), (150, 565), (180, 515), (183, 450), (183, 370))], 10)
    # The sheet between the tube's shoulders, and the headrest's two square sockets on it.
    sheet_ = lambda a, b, h: way(a, b, -23 - h)
    more.pressed(geo, STEEL, fillet([(-181, 496), (181, 496), (176, 520), (120, 530), (100, 574), (-100, 574), (-120, 530), (-176, 520)], [6, 6, 8, 20, 8, 8, 20, 8], 4), sheet_, beads=[((-160, 508), (160, 508), 12, 4)], holes=[circle(0, 548, 11, 20), circle(-34, 552, 6, 14), circle(34, 552, 6, 14), rect(-94, -82, 536, 560, 2), rect(82, 94, 536, 560, 2)], thick=1.4)
    for hand in (-1, 1):
        m = more.facing(way(hand * 65, 598, -8), place.way, C(1, 0, 0))
        outer, inner_ = rect(-12, 12, -9, 9, 3, 3), rect(-10, 10, -7, 7, 2, 3)
        loft(geo, STEEL, [[m @ Vector((p.x, p.y, z)) for p in ring] for ring, z in ((outer, -78), (outer, -15), (inner_, -15), (inner_, -78), (outer, -78))], (False, False))
    # The rod through both hinges, on the axis that the back turns around.
    lathe(geo, 'steel-zinc-plated', [(0.1, -197), (4.6, -197), (4.6, 197), (0.1, 197)], more.facing(way(0, 0, 0), C(1, 0, 0)), 16)
    # A wire around the lower end, which the cover's hem is hooked to.
    tube(geo, 'steel-bare', [way(a, up, -37) for a, up in ((-193, 78), (-160, 56), (-138, 28), (138, 28), (160, 56), (193, 78))], 2.4, step=9, n=8)
    more.has(geo, 'pressing', 'holes', 'weld', 'beads', 'flange')


def back_springs():
    """What the back leans on: a molded mat, hung from the headrest's sheet by three wires and to both sides by hooks. It can be bowed forward."""
    geo = Geo()
    place = Back((HY, HZ), LEAN)
    way = lambda x, up, out: place(X + x, up, out)
    # The mat, with slots between its fingers so that it bends.
    comb = [(-70, 96), (70, 96)]
    for k in range(4):
        up = 112 + 56 * k
        comb += [(84, up), (112, up + 4), (112, up + 24), (84, up + 28)]
    comb += [(76, 330), (-76, 330)]
    for k in range(4)[::-1]:
        up = 112 + 56 * k
        comb += [(-84, up + 28), (-112, up + 24), (-112, up + 4), (-84, up)]
    slab(geo, 'plastic-black', fillet([Vector(p) for p in comb], 5, 3), 2.6, frame(way(0, 0, -10.6), C(1, 0, 0), place.way), holes=[rect(-46, 46, 126 + 40 * k, 138 + 40 * k, 5, 3) for k in range(5)])
    for x in (-58, 58):
        more.rib(geo, 'plastic-black', frame(way(0, 0, -10.6), C(1, 0, 0), place.way) @ Matrix.Rotation(math.pi, 4, 'Y'), (x, 100), (x, 322), 5, 2)
    for k in range(4):
        up = 126 + 56 * k
        for hand in (-1, 1):
            tube(geo, 'steel-bare', [way(hand * a, up + b, -9.4) for a, b in ((100, 0), (124, 0), (134, 10), (150, 10), (160, 0), (183, 0), (190, -4))], 1.7, step=6, n=8)
    for a, b in ((-62, -96), (62, 96)):
        tube(geo, 'steel-bare', [way(a, 316, -9), way(a, 350, -9), way(a * 0.8 + b * 0.2, 400, -12), way(b, 470, -18), way(b, 504, -20)], 2.2, step=9, n=8)
    tube(geo, 'steel-bare', [way(x, up, -9) for x, up in ((-30, 322), (-32, 362), (-22, 386), (0, 394), (22, 386), (32, 362), (30, 322))], 2.2, step=7, n=8)
    more.has(geo, 'molding', 'shape')
    return geo


def track_cover(geo, x, z, way, tall):
    """A plastic hood over a rail's foot and its bolt: two cheeks beside the rail, and a slope that no shoe catches on."""
    # Along the rail from its open end: (away from the rail's end, height of the cheeks, half width).
    rows = [(-30, tall, 31), (-6, tall, 33), (10, tall * 0.8, 35), (24, tall * 0.42, 36), (36, 9, 35), (41, 1, 33)]
    grid = []
    for far, high, half in rows:
        # The second row's hood begins right behind the rear one.
        far *= 0.84 if way < 0 and far > 0 else 1
        # The rail's own way through stays free.
        deep = min(high, 13.5) if far < 12 else high
        ring = [(-half - 1, 0), (-half, 1), (-half + 1, high * 0.7), (-half + 3.5, high), (-26.5, high), (-26, deep), (0, deep), (26, deep), (26.5, high), (half - 3.5, high), (half - 1, high * 0.7), (half, 1), (half + 1, 0)]
        grid.append([tuple(C(x + a, 352 + b, z + way * far)) for a, b in ring])
    shell(geo, PLASTIC, np.array(grid), 2.0, around=False, sharp=50)
    more.has(geo, 'molding', 'bosses', 'ribs')


def rails(name):
    """What's bolted to the floor: two channels whose lips hold the upper rail, with a ring in front and a foot at the rear for one bolt each."""
    geo = Geo()
    for hand in (-1, 1):
        x = X + hand * RAIL
        # Bent sheet of 2 mm, as seat rails are.
        rail = [(-24, 352), (24, 352), (24, 378), (22, 378), (22, 354), (-22, 354), (-22, 378), (-24, 378)]
        loft(geo, 'steel-galvanized', [[C(x + a, b, z) for a, b in rail] for z in (410, -235)])
        # Its lips curl inward around the upper rail, so that the two can't be pulled apart.
        for side_ in (-1, 1):
            loft(geo, 'steel-galvanized', [[C(x + side_ * a, b, z) for a, b in ((24, 376), (24, 379), (13.5, 379), (13.5, 371), (15.5, 371), (15.5, 376))][::side_] for z in (410, -235)])
        # Slots that the lock's teeth drop into, a step apart, and rivets that hold the feet.
        for n in range(26):
            slab(geo, 'rubber', rect(-3, 3, -4, 4, 1), 0.4, frame(C(x + hand * 24.2, 366, 330 - 20 * n), C(0, 0, 1), C(0, 1, 0)))
        for z in (396, 380, -205, -221):
            lathe(geo, 'steel-zinc-plated', [(7, 0), (6.5, 2), (3, 3.2), (0.1, 3.4)], more.facing(C(x, 356, z), C(0, 1, 0)), 14)
        # The front foot is a ring with a raised rim. The rear one is a plate with its sides turned up.
        for z, way in ((439, 1), (-264, -1)):
            m = frame(C(x, 348, z), C(1, 0, 0), C(0, 0, way))
            long_ = 22 if way > 0 else 13
            slab(geo, STEEL, fillet([(-22, -66), (22, -66), (25, 0), (18, long_), (-18, long_), (-25, 0)], [3, 3, 20, 12, 12, 20], 5), 4, m, holes=[circle(0, 0, 5.8, 18)])
            # A raised rim around its end keeps it from bending.
            rim = [Vector((23.6 * math.cos(t), (long_ - 0.4) * math.sin(t))) for t in np.linspace(0.15, math.pi - 0.15, 13)]
            up = 1 if (m.to_3x3() @ Vector((0, 0, 1))).z > 0 else -1
            loft(geo, STEEL, [[m @ Vector((p.x * s, p.y * s, h * up + (4 if up > 0 else 0))) for s, h in ((1, -1), (1, 3), (0.9, 3), (0.9, -1))] for p in rim])
    more.has(geo, 'pressing', 'holes', 'spot-welds')
    return geo


def slider(name):
    """The upper rails, and on each the plate that carries both arms."""
    geo = Geo()
    a0, long_ = math.radians(F['arm_from']), F['arm']
    for hand in (-1, 1):
        x = X + hand * RAIL
        # A channel, open below, where the balls run and the lock sits.
        shape_ = [(-11, 368), (-11, 397), (-9, 399), (9, 399), (11, 397), (11, 368), (8.8, 368), (8.8, 396.8), (-8.8, 396.8), (-8.8, 368)]
        loft(geo, STEEL, [[C(x + a, b, z) for a, b in shape_] for z in (384, -210)])
        foot = HY + AXLE[0] - long_ * math.sin(a0)
        rear, front = (HZ + end + long_ * math.cos(a0) for end in AXLE[1:])
        place = lambda a, b, h: C(X + hand * (RAIL + 20 + h), b, a)
        outline = fillet([(-206, 401), (-206, 412), (rear - 60, 414), (rear - 22, foot + 17), (rear + 22, foot + 17), (rear + 50, 413), (front - 50, 413), (front - 18, foot + 17), (front + 14, foot + 17), (384, 401)], [2, 6, 30, 14, 14, 30, 30, 14, 14, 3], 4)
        more.pressed(geo, STEEL, outline, place, holes=[circle(rear, foot, 5.5, 16), circle(front, foot, 5.5, 16), circle(150, 407, 3, 12), circle(250, 407, 3, 12)], thick=2.2)
        # It's turned in below, and welded onto the rail.
        loft(geo, STEEL, [[C(X + hand * (RAIL + a), b, z) for a, b in ((4, 399), (20, 399), (20, 401), (4, 401))] for z in (-206, 384)])
        more.spot_welds(geo, [C(X + hand * (RAIL + 8), 401, z) for z in range(-180, 380, 80)], C(0, 1, 0), 1)
    more.has(geo, 'pressing', 'holes', 'spot-welds', 'flange')
    return geo


def arm(which):
    """One pair of arms. The rear ones are welded to the tube that ties both sides together, so that the seat can't twist when it's lifted."""
    a0, long_ = math.radians(F['arm_from']), F['arm']
    end = AXLE[1] if which == 'rear' else AXLE[2]
    foot = (AXLE[0] - long_ * math.sin(a0), end + long_ * math.cos(a0))
    geo = Geo()
    for hand in (-1, 1):
        x = hand * (PLATE + 2.4)
        p, q = at(x, *foot), at(x, AXLE[0], end)
        along, up = (q - p).normalized(), C(1, 0, 0)
        side_ = up.cross(along)
        thick = 4
        m = frame(p if hand > 0 else p, along, side_)
        z0 = 0 if (m.to_3x3() @ Vector((0, 0, 1))).dot(C(hand, 0, 0)) > 0 else -thick
        slab(geo, STEEL, [*[Vector((14 * math.cos(t), 14 * math.sin(t))) for t in np.linspace(math.pi / 2, 3 * math.pi / 2, 9)], *[Vector((long_ + 14 * math.cos(t), 14 * math.sin(t))) for t in np.linspace(-math.pi / 2, math.pi / 2, 9)]], thick, m @ Matrix.Translation((0, 0, z0)), holes=[circle(long_ / 2, 0, 5, 16)])
        lathe(geo, 'steel-zinc-plated', [(8, 0), (8, 3), (6, 5), (0.1, 5)], more.facing(p + C(hand * 6.6, 0, 0), C(hand, 0, 0)), 16)
        lathe(geo, 'steel-zinc-plated', [(5, -1), (5, 6)], more.facing(p, C(hand, 0, 0)), 14)
        if which == 'front':
            lathe(geo, 'steel-zinc-plated', [(8, -3), (8, -1), (5, -1), (5, 4)], more.facing(q, C(hand, 0, 0)), 16)
    if which == 'rear':
        lathe(geo, 'steel-bare', [(10, -PLATE - 3), (13, -PLATE - 3), (13, PLATE + 3), (10, PLATE + 3)], more.facing(at(0, AXLE[0], end), C(1, 0, 0)), 28)
    more.has(geo, 'pressing', 'bosses', 'weld')
    return foot, geo


def crescent(hand):
    """A soft plastic half ring that closes the gap beside the hinge, between the two covers."""
    geo = Geo()
    m = more.facing(at(hand * 187, 0, 0), C(hand, 0, 0), C(0, 0, 1))
    up = 1 if (m.to_3x3() @ Vector((0, 1, 0))).z > 0 else -1
    grid = []
    for t in np.linspace(math.radians(-62), math.radians(46), 18):
        c, s = math.cos(t), math.sin(t) * up
        grid.append([tuple(m @ Vector((r * c, r * s, h))) for r, h in ((41, 0), (45, 1), (47, 5), (47, 17), (45, 20))])
    shell(geo, PLASTIC, np.array(grid), 1.8, around=False, sharp=50)
    more.has(geo, 'molding', 'clips')
    return geo


def edge_protector(hand):
    """A plastic saddle around the frame's sharp rear end, so that it can't cut into foam and wires, with a horn that holds the foam's corner."""
    geo = Geo()
    grid = []
    for y in np.linspace(-126, -56, 8):
        grid.append([tuple(at(hand * a, y, z)) for a, z in ((PLATE + 4.4, -60), (PLATE + 4.4, -79), (PLATE + 2.4, -81.5), (PLATE - 7, -81.5), (PLATE - 9.4, -79), (PLATE - 9.4, -67))])
    shell(geo, 'plastic-black', np.array(grid), 1.8, around=False, sharp=50)
    horn = fillet([(-86, -64), (-78, -62), (-74, -40), (-62, -22), (-68, -18), (-82, -34)], [3, 4, 14, 3, 3, 12], 4)
    slab(geo, 'plastic-black', horn, 2, frame(at(hand * (PLATE - 4), 0, 0), C(0, 0, 1), C(0, 1, 0)))
    more.has(geo, 'molding', 'clips', 'ribs')
    return geo


def lower_shield(hand):
    """The strip that closes the view between cushion and rail, with a hook at its rear that holds the wires."""
    geo = Geo()
    grid = []
    for z in np.linspace(108, 288, 14):
        grid.append([tuple(at(hand * a, b, z)) for a, b in ((PLATE - 12, -141.5), (PLATE - 11, -146), (PLATE - 8, -147.5), (PLATE + 3, -147.5))])
    shell(geo, 'plastic-black', np.array(grid), 1.8, around=False, sharp=50)
    tube(geo, 'plastic-black', [at(hand * (PLATE - 15), y, z) for y, z in ((-144, 114), (-144, 100), (-137, 91), (-127, 92), (-125, 102))], 2.6, step=5, n=10)
    more.has(geo, 'molding', 'clips')
    return geo


def seat(side='left'):
    name = f'front-seat-{side}'
    node('front-seats')
    node(f'{name}-group', 'front-seats', C(0, 0, 0))
    node(f'{name}-rails', f'{name}-group', C(X, 352, 0), rails(name))
    for k, (z, way) in enumerate(((425, 1), (-250, -1)), 1):
        for j, hand in enumerate((-1, 1)):
            bolts(f'{name}-bolt-{2 * k - 1 + j}', f'{name}-group', [(X + hand * RAIL, 353.5, z + way * 14)])
            if k == 1:
                # A peg behind the bolt that finds its hole in the floor, so that the seat stands right before one screws it down.
                geo = Geo()
                lathe(geo, 'plastic-black', [(0.1, -10), (3, -10), (4.2, -8), (4.2, -4), (8.5, -4), (8.5, -1.2), (7, 0), (0.1, 0)], more.facing(C(X + hand * RAIL, 348, z - 16), C(0, 1, 0)), 18)
                more.has(geo, 'molding')
                node(f'{name}-peg-{j + 1}', f'{name}-group', C(X + hand * RAIL, 348, z - 16), geo)
    # The slide.
    moving(name, f'{name}-group', (X, 360, 0), slider(name))
    for which in ('rear', 'front'):
        foot, geo = arm(which)
        moving(f'{name}-arm-{which}', name, (X, HY + foot[0], HZ + foot[1]), geo)
    cover, foam, heater = cushion(name)
    moving(f'{name}-cushion', f'{name}-arm-rear', (X, HY + AXLE[0], HZ + AXLE[1]), cover)
    on = f'{name}-cushion'
    node(f'{name}-cushion-foam', on, at(0, -40, 220), foam)
    node(f'{name}-cushion-heater', on, at(0, 0, 220), heater)
    node(f'{name}-frame', on, at(0, -90, 220), seat_frame())
    node(f'{name}-springs', on, at(0, -90, 160), springs())
    geo = Geo()
    shield(geo)
    node(f'{name}-side-shield', on, at(262, -40, 180), geo)
    for k, hand in enumerate((-1, 1), 1):
        node(f'{name}-recliner-{k}', on, at(hand * 205, 0, 0), recliner(hand))
        node(f'{name}-hinge-cover-{k}', on, at(hand * 198, 30, 20), crescent(hand))
        node(f'{name}-edge-protector-{k}', on, at(hand * PLATE, -50, -20), edge_protector(hand))
        bolts(f'{name}-hinge-bolt-{k}', on, [at_ for at_ in ((X + hand * (PLATE + 2.2), HY - 74, HZ - 46), (X + hand * (PLATE + 2.2), HY - 72, HZ + 24))], way=(hand, 0, 0), size=(14, 7, 10, 18, 20))
    cover, foam, heater = back(name)
    moving(f'{name}-back', on, (X, HY, HZ), cover)
    on = f'{name}-back'
    place = Back((HY, HZ), LEAN)
    node(f'{name}-back-foam', on, place(X, 300, 20), foam)
    node(f'{name}-back-heater', on, place(X, 240, 30), heater)
    geo = Geo()
    back_frame(geo)
    node(f'{name}-back-frame', on, C(X, HY + 200, HZ), geo)
    node(f'{name}-back-springs', on, place(X, 220, -10), back_springs())
    # A clip that keeps the frame's edge from the foam.
    geo = Geo()
    m = more.facing(place(X - 196, 262, -44), place(0, 0, -1) - place(0, 0, 0), place.way)
    more.body(geo, 'plastic-black', m, rect(-17, 17, -9, 9, 3, 3), 0, 4, 1.2)
    more.clip(geo, 'plastic-black', m @ Matrix.Translation((0, 0, 4)))
    more.has(geo, 'molding', 'clips')
    node(f'{name}-back-clip', on, place(X - 196, 262, -44), geo)
    geo = Geo()
    sleeves(geo, place, (607, -8), X)
    node(f'{name}-headrest-support', on, place(X, 607, -8), geo)
    # The side airbag: a flat box beside the frame's outer plate, which tears the cover's seam open.
    geo = Geo()
    m = frame(place(X + 214, *AIRBAG), place(0, 0, 1) - place(0, 0, 0), place.way)
    airbags.can(rect(-22, 22, -118, 118, 6, 4), -12, 13, m, 1.6, mat='plastic-black', geo=geo)
    more.body(geo, 'plastic-black', m, rect(-22, 22, -118, 118, 6, 4), 13, 14.2, 0.6)
    more.label(geo, m @ Matrix.Translation((0, 30, 14.3)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), 'unread-tag', 70)
    for up in (AIRBAG[0] - 78, AIRBAG[0] + 72):
        more.bolt(geo, place(X + 194, up, 0 if up < 300 else -1), C(-1, 0, 0), 6)
    node(f'{name}-airbag', on, place(X + 214, *AIRBAG), geo)
    # About 12 l: 0.4 m² of cloth, beside a gas generator as thick as a finger.
    node(f'{name}-airbag-bag', f'{name}-airbag', place(X + 214, *AIRBAG), airbags.folded(rect(-1, 19.5, -112, 112, 3), -9.5, 12.5, m, 3.6))
    geo = airbags.tube_generator(9, 150, m @ Matrix.Translation((-11, 50, 1)) @ Matrix.Rotation(math.pi / 2, 4, 'X'), 2.0)
    more.plug(geo, place(X + 214, AIRBAG[0] - 124, AIRBAG[1]), -place.way, C(1, 0, 0), 12, 9, 14, 'plastic-yellow', 2, tail=16)
    node(f'{name}-airbag-inflator', f'{name}-airbag', place(X + 214, AIRBAG[0] - 50, AIRBAG[1]), geo)
    geo = Geo()
    inner_shield(geo)
    node(f'{name}-inner-shield', f'{name}-cushion', C(X - 256, HY, HZ), geo)
    for k, (z, hand) in enumerate(((425, 1), (425, -1), (-250, 1), (-250, -1)), 1):
        geo = Geo()
        track_cover(geo, X + hand * RAIL, z, 1 if z > 0 else -1, 34 if z > 0 else 42)
        node(f'{name}-track-cover-{k}', f'{name}-group', C(X + hand * RAIL, 360, z), geo)
    headrest(f'front-headrest-{side}', f'{name}-back', Back((HY, HZ), LEAN), (592, -8), X,
             [(26, 34), (90, 50), (180, 54), (250, 44), (288, 18)], [(26, -44), (110, -58), (200, -54), (256, -38), (288, -8)], [(26, 116), (80, 132), (160, 136), (220, 128), (262, 108), (288, 78)], round_=78, power=3.4, seam=0.72)
    # The buckle rides on the seat's inner side.
    buckle(f'front-buckle-{side}', f'{name}-cushion', (X - 258, HY - 85, HZ + 25), (X - 265, HY + 92, HZ + 62), stiff=True)


# The driver's lifting gear: a toothed sector on the rear tube, and the motor's pinion.
LIFT = gears.Gear(60, 2.0, math.radians(20), 2.0, play=0.1)
LIFT_X = 168


def motor(geo, m, long_=92, r=19, box=23, aside=False):
    """A small motor on its gearbox: `m`'s z runs from the box along the motor, x is the way the box's shaft leaves."""
    more.body(geo, 'plastic-black', m, rect(-17, 17, -box, box, 7, 4), -34, 2, 3)
    more.body(geo, 'aluminum-cast', m, circle(0, 0, r + 2, 28), 0, 7, 1.5)
    lathe(geo, 'steel-zinc-plated', [(r, 6), (r, long_ - 3), (r - 3, long_), (7, long_), (7, long_ + 4), (0.1, long_ + 4)], m, 28)
    way, up = (Vector((-1, 0, 0)), Vector((0, 1, 0))) if aside else (Vector((0, 1, 0)), Vector((1, 0, 0)))
    more.plug(geo, m @ (way * ((17 if aside else box) + 2) + Vector((0, 0, -16))), m.to_3x3() @ way, m.to_3x3() @ up, 14, 9, 12, 'plastic-white', 2, tail=14)
    more.has(geo, 'plug', 'molding')


def driver_drives():
    """What moves the driver's seat: a motor each for slide, height, and the back's angle, and one that bows the back's mat."""
    on = 'front-seat-left-cushion'
    # Only the driver's seat has these strips, by the catalog: it's the one with wires that move along.
    for k, hand in enumerate((-1, 1), 1):
        node(f'front-seat-left-lower-shield-{k}', on, at(hand * PLATE, -147, 190), lower_shield(hand))
    geo = Geo()
    m = more.facing(at(120, PAN_TOP(400) - 5.6, 400), C(0, -1, 0), C(1, 0, 0))
    more.body(geo, 'plastic-black', m, rect(-16, 16, -13, 13, 3, 3), 0, 5, 1.5)
    more.body(geo, 'plastic-black', m, rect(-14, -8, -10, 10, 1.5, 2), 4, 30, 1.5)
    more.body(geo, 'plastic-black', m, rect(-14, 12, 4, 10, 1.5, 2), 4, 20, 1.5)
    more.has(geo, 'pressing', 'flange', 'holes')
    node('front-seat-left-bracket', on, at(120, -44, 400), geo)
    y, z = AXLE[0], AXLE[1]
    # A sector welded to the tube. It reaches from the rear to below, so that nothing of it stands in the springs.
    far = (60 + 12) * 2.0 / 2
    way = math.radians(-42)  # the pinion's direction, from the front down
    m = more.facing(at(LIFT_X, y, z), C(1, 0, 0), C(0, 0, 1))
    flip = 1 if (m.to_3x3() @ Vector((0, 1, 0))).z > 0 else -1
    geo = Geo()
    ring = [Vector((r * math.cos(a), r * math.sin(a))) for r, a in LIFT.outline(0)]
    # As drawn the seat is low, and the sector turns by 48 degrees with its arms while it rises.
    first, last = way - math.radians(14), way + math.radians(F['arm_turn'] + 14)
    turn = lambda p: (math.atan2(p.y, p.x) - first) % (2 * math.pi)
    teeth = sorted((p for p in ring if turn(p) < last - first), key=turn)
    outline = [*teeth, *[Vector((17 * math.cos(a), 17 * math.sin(a))) for a in np.linspace(last + 0.5, first + 2 * math.pi - 0.5, 14)]]
    outline = [Vector((p.x, p.y * flip)) for p in outline]
    slab(geo, 'steel-bare', outline, 5, m @ Matrix.Translation((0, 0, -2.5)), holes=[circle(0, 0, 13, 24), circle(34 * math.cos((first + last) / 2), 34 * math.sin((first + last) / 2) * flip, 8, 18)], bevel=0.3)
    more.weld(geo, [at(LIFT_X + 2.5, y + 14 * math.sin(t), z + 14 * math.cos(t)) for t in np.linspace(0, 6, 14)], C(1, 0, 0), 3)
    more.has(geo, 'teeth', 'weld')
    node('front-seat-lift-sector', 'front-seat-left-arm-rear', at(LIFT_X, y, z), geo)
    # The pinion, a tooth's gap turned toward the sector.
    py, pz = y + far * math.sin(way), z + far * math.cos(way)
    geo = Geo()
    m = more.facing(at(LIFT_X, py, pz), C(1, 0, 0), C(0, 0, 1))
    pinion = gears.Gear(12, 2.0, math.radians(20), 2.0, play=0.1, at=LIFT.mate(12, way))
    pts = [Vector((r * math.cos(a), r * math.sin(a) * flip)) for r, a in pinion.outline(0)]
    slab(geo, 'steel-bare', pts, 9, m @ Matrix.Translation((0, 0, -4.5)), bevel=0.2)
    lathe(geo, 'steel-bare', [(6, -26), (6, 8), (0.1, 8)], m, 16)
    more.has(geo, 'teeth')
    moving('front-seat-lift-pinion', on, (X + LIFT_X, HY + py, HZ + pz), geo)
    # Its motor lies along the seat, on a plate that hangs from the frame's side.
    geo = Geo()
    motor(geo, more.facing(at(LIFT_X - 34, py, pz + 22), C(0, 0, 1), C(1, 0, 0)))
    plate = lambda a, b, h: at(LIFT_X - 14 + h, b, a)
    more.pressed(geo, STEEL, fillet([(pz - 20, py - 22), (pz + 44, py - 22), (pz + 44, py + 20), (pz + 20, py + 26), (pz - 20, py + 20)], 5, 3), plate, holes=[circle(pz, py, 8, 18)], thick=2)
    loft(geo, STEEL, [[at(a, b, z_) for a, b in ((LIFT_X - 14, -146), (PLATE - 0.2, -146), (PLATE - 0.2, -144), (LIFT_X - 14, -144))] for z_ in (pz + 14, pz + 42)])
    loft(geo, STEEL, [[at(a, b, z_) for a, b in ((PLATE - 2, -146), (PLATE - 0.2, -146), (PLATE - 0.2, -128), (PLATE - 2, -128))] for z_ in (pz + 14, pz + 42)])
    node('front-seat-lift-motor', on, at(LIFT_X - 34, py, pz + 40), geo)
    # The slide's: across, between the upper rails, with a worm box on each that runs along a fixed screw.
    geo = Geo()
    yy, zz = 392 - HY, 300 - HZ
    motor(geo, more.facing(at(-4, yy + 14, zz), C(-1, 0, 0), C(0, 0, 1)), 84, 17)
    for hand in (-1, 1):
        x = hand * RAIL
        tube(geo, 'steel-bare', [at(hand * 16, yy + 14, zz), at(x - hand * 13, yy + 14, zz)], 3.6, step=30, n=10)
        more.body(geo, 'plastic-black', more.facing(at(x, yy + 9.4, zz), C(0, 1, 0), C(1, 0, 0)), rect(-14, 14, -17, 17, 4, 3), 0, 10, 2)
    more.has(geo, 'plug', 'pressing')
    node('front-seat-slide-motor', 'front-seat-left', at(-60, yy + 14, zz), geo)
    geo = Geo()
    for hand in (-1, 1):
        # Rolled thread: a screw as long as the way.
        tube(geo, 'steel-bare', [C(X + hand * RAIL, 364, z_) for z_ in (392, -216)], 4.6, step=3.2, n=10, ridge=0.7)
    node('front-seat-slide-screw', 'front-seat-left-group', C(X, 361.5, 90), geo)
    # The back's: beside the rod that turns both hinges.
    place = Back((HY, HZ), LEAN)
    geo = Geo()
    motor(geo, more.facing(place(X + 146, 48, -24), place.way, C(1, 0, 0)), 84, 14, 16, True)
    # Its last gear sits on the rod.
    more.body(geo, 'plastic-black', more.facing(place(X + 138, 0, 0), C(1, 0, 0), place.way), fillet([(-9, -8), (18, -8), (18, 34), (-9, 9)], [11, 4, 4, 11], 4) if (more.facing(place(X, 0, 0), C(1, 0, 0), place.way).to_3x3() @ Vector((0, 1, 0))).dot(place(X, 0, 1) - place(X, 0, 0)) < 0 else fillet([(-9, 8), (18, 8), (18, -34), (-9, -9)], [11, 4, 4, 11], 4), 0, 16, 2)
    slab(geo, STEEL, fillet([(-26, -17), (22, -17), (22, 17), (-26, 17)], 5, 3), 2, more.facing(place(X + 164, 48, -24), C(1, 0, 0), place.way))
    loft(geo, STEEL, [[place(X + a, up, out) for a, out in ((164, -34), (195, -34), (195, -32), (164, -32))] for up in (30, 66)])
    node('front-seat-recline-motor', 'front-seat-left-back', place(X + 146, 60, -24), geo)
    # The one for the hollow of the back pulls a cable that bows the mat. The drawing has it low on the mat's side.
    geo = Geo()
    m = more.facing(place(X - 142, 92, -20), place(0, 0, -1) - place(0, 0, 0), place.way)
    more.body(geo, 'plastic-black', m, rect(-34, 34, -22, 22, 6, 4), 0, 18, 3)
    lathe(geo, 'steel-zinc-plated', [(12, 0), (12, 40), (10, 42), (0.1, 42)], more.facing(place(X - 142, 126, -30), place.way), 22)
    tube(geo, 'plastic-black', [place(X + a, up, -22) for a, up in ((-120, 84), (-90, 82), (-60, 92), (-52, 120))], 2.4, step=6, n=10)
    slab(geo, STEEL, rect(-30, 30, -28, 28, 6, 3), 1.6, m @ Matrix.Translation((0, 0, -1.6)))
    loft(geo, STEEL, [[place(X + a, up, out) for a, out in ((-194, -22), (-166, -22), (-166, -20.4), (-194, -20.4))] for up in (70, 114)])
    more.plug(geo, place(X - 142, 58, -30), -place.way, C(1, 0, 0), 14, 9, 12, 'plastic-white', 2, tail=14)
    more.has(geo, 'plug', 'molding')
    node('front-seat-lumbar-motor', 'front-seat-left-back', place(X - 142, 100, -30), geo)


def wires():
    """The driver's harness: tied below the springs, with a plug at each motor, the switch, and the buckle, and a slack lead to the floor's plug."""
    geo = Geo()
    trunk = [at(20, -122, 232), at(60, -118, 200), at(70, -112, 150), at(100, -118, 118)]
    more.loom(geo, trunk, 9, 'plastic-black')
    for points in ([trunk[-1], at(150, -112, 104), at(200, -78, 103), at(232, -70, 104), at(246, -76, 122), at(247, -76, 132)],
                   [trunk[-1], at(140, -124, 90), at(LIFT_X - 34, -138, 84)],
                   [trunk[1], at(-40, -122, 186), at(-130, -118, 120), at(-190, -96, 66), at(-226, -88, 62), at(-244, -84, 52)],
                   [trunk[2], at(60, -128, 60), at(40, -142, -14), at(60, -116, -44), at(110, -60, -48)]):
        more.taped(geo, points, 5.5)
    for k in (0.3, 0.8):
        p = trunk[1].lerp(trunk[2], k)
        more.tie(geo, p, trunk[2] - trunk[1], 9)
    more.has(geo, 'plug', 'tape')
    node('seat-wire-front', 'front-seat-left-cushion', at(60, -118, 180), geo)
    geo = Geo()
    start, stop = at(20, -122, 232), at(8, 372 - HY, 262)
    more.loom(geo, [start, at(4, -132, 262), at(-14, -150, 276), at(-6, -170, 274), stop], 9, 'plastic-black')
    kit.flex('seat-wire-front-lead', 'front-seat-left-group', geo, ('front-seat-left-cushion', 'front-seat-left'), start, stop)
    geo = Geo()
    more.plug(geo, stop, C(0, -1, 0), C(1, 0, 0), 26, 14, 20, 'plastic-yellow', 6, tail=4)
    node('seat-wire-front-plug', 'front-seat-left', stop, geo)


def controls():
    """What the seats don't share: the driver's is electric, the passenger's has a lever and a bar."""
    # The switch itself, behind the shield, and its two knobs outside of it, shaped like a cushion and a back.
    geo = Geo()
    m = more.facing(at(242, -76, 215), C(1, 0, 0), C(0, 0, 1))
    more.body(geo, 'plastic-black', m, rect(-62, 62, -17, 17, 4, 4), 0, 15, 2)
    for x in (-54, 54):
        more.boss(geo, 'plastic-black', m, x, 0, 16, 4, 9)
    more.plug(geo, at(247, -76, 150), C(0, 0, -1), C(1, 0, 0), 22, 11, 16, 'plastic-white', 6)
    more.label(geo, m @ Matrix.Translation((0, 0, -0.2)) @ Matrix.Rotation(math.pi, 4, 'X'), 'unread-tag', 40)
    for x in (15, -40):
        more.body(geo, 'plastic-black', m, rect(x - 5, x + 5, -4, 4, 1, 2), 14, 31, 0.6)
    node('front-seat-power-switch', 'front-seat-left-cushion', at(244, -76, 210), geo)
    for name, z, y, long, tall in (('seat-knob-slide', 230, -78, 56, 12), ('seat-knob-back', 175, -70, 12, 40)):
        geo = Geo()
        k = more.facing(at(271.6, y, z), C(1, 0, 0), C(0, 0, 1))
        more.body(geo, 'plastic-black', k, rect(-long / 2, long / 2, -tall / 2, tall / 2, 5.4, 5), 0, 9, 3.4, steps=4)
        for a in range(-2, 3):
            more.rib(geo, 'plastic-black', k, *(((a * 3, -3), (a * 3, 3)) if long > tall else ((-3, a * 3), (3, a * 3))), 0.6, 1, 8.8)
        more.has(geo, 'molding', 'bosses', 'ribs')
        node(name, 'front-seat-left-cushion', at(276, y, z), geo, out=[0.04, 0, 0])
    # A rocker for the hollow of the back.
    geo = Geo()
    m = more.facing(C(X + 271, HY - 74, HZ + 110), C(1, 0, 0), C(0, 0, 1))
    more.body(geo, 'plastic-black', m, rect(-21, 21, -13, 13, 9, 5), 0, 4, 1.5)
    more.body(geo, 'plastic-black', m, rect(-16, 16, -9, 9, 6, 5), 3, 9, 2.5)
    for x in (-9, 9):
        more.raised(geo, 'label-white', m @ Matrix.Translation((x, 0, 9)), '+' if x > 0 else '-', 7, 0.12)
    more.boss(geo, 'plastic-black', m, 0, 0, 2, 3, 8, z=-6)
    more.plug(geo, m @ Vector((0, 0, -14)), C(-1, 0, 0), C(0, 1, 0), 12, 9, 12, 'plastic-white', 3)
    node('front-seat-lumbar-switch', 'front-seat-left-cushion', C(X + 276, HY - 74, HZ + 110), geo)
    geo = Geo()
    m = more.facing(C(X + 271, HY - 20, HZ + 86), C(1, 0, 0), C(0, 0, 1))
    up = 1 if (m.to_3x3() @ Vector((0, 1, 0))).z > 0 else -1
    lever = [(-22, -15), (60, -12), (104, -3), (112, 9), (96, 17), (40, 19), (-10, 20), (-24, 6)]
    more.body(geo, PLASTIC, m, fillet([Vector((x, y * up)) for x, y in (lever if up > 0 else lever[::-1])], 8, 5), 0, 17, 5, steps=5)
    lathe(geo, 'steel-zinc-plated', [(7, -8), (7, 1)], m, 16)
    more.has(geo, 'bosses')
    moving('front-seat-recline-lever', 'front-seat-right-cushion', (X + 285, HY - 20, HZ + 86), geo)
    geo = Geo()
    y = HY - 150
    bar(geo, STEEL, [C(X - RAIL + 20, y, HZ + 260), C(X - RAIL + 22, y, HZ + 400), C(X - 120, y + 6, HZ + 505), C(X + 120, y + 6, HZ + 505), C(X + RAIL - 22, y, HZ + 400), C(X + RAIL - 20, y, HZ + 260)], 6)
    bar(geo, 'plastic-black', [C(X - 70, y + 6, HZ + 505), C(X + 70, y + 6, HZ + 505)], 9, 14)
    for hand in (-1, 1):
        slab(geo, STEEL, rect(-12, 12, -10, 10, 3), 2, frame(C(X + hand * (RAIL - 20), y, HZ + 262), C(0, 0, 1), C(0, 1, 0)), holes=[circle(-6, 0, 3, 12)])
    more.has(geo, 'pressing', 'flange', 'holes')
    moving('front-seat-slide-bar', 'front-seat-right', (X, y, HZ + 260), geo)


def belts():
    z, low, high = -178, 410, 1175
    inner = lambda y, more_=0: wall(y, z, 132 + more_)
    at = (inner(low), low, z)
    reel('front-belt-left-reel', 'front-seats', at, (0, 1, 0), (0, 0, 1))
    over = (inner(high, 8), high, z)
    geo = Geo()
    guide(geo, over, (-1, 0, 0))
    node('front-belt-left-guide', 'front-seats', C(*over), geo)
    geo = Geo()
    # The rail behind the trim that sets its height, with its row of holes.
    x = inner(high + 40, -17)
    slab(geo, 'steel-galvanized', rect(-15, 15, -95, 105, 5), 3, more.facing(C(x, high + 20, z), C(-1, 0, 0), C(0, 0, 1)), holes=[circle(0, -70 + 25 * k, 5, 14) for k in range(6)])
    for y in (high - 70, high + 118):
        more.bolt(geo, C(x - 2, y, z), C(-1, 0, 0), 8)
    more.has(geo, 'pressing', 'flange')
    node('front-belt-left-adjuster', 'front-seats', C(x, high + 20, z), geo)
    # The cover over the lap belt's bolt, on the seat's side.
    geo = Geo()
    more.body(geo, 'plastic-black', more.facing(C(X + 277, HY - 78, HZ + 74), C(1, 0, 0), C(0, 0, 1)), rect(-26, 26, -17, 17, 8, 5), 2, 29, 4, steps=4)
    more.has(geo, 'molding', 'clips', 'ribs')
    node('front-belt-left-end-cover', 'front-seat-left-cushion', C(X + 280, HY - 78, HZ + 74), geo)
    geo = Geo()
    strip(geo, BELT, [(at[0] - 21, low, z), (at[0] - 20, low + 46, z), (inner(650), 650, z), (inner(900, 6), 900, z), (inner(high, 5), high - 3, z), over])
    node('front-belt-left', 'front-seats', C(inner(900), 900, z), geo)
    foot, top = Vector((X - 258, HY - 85, HZ + 25)), Vector((X - 265, HY + 92, HZ + 62))
    # The buckle goes along when the seat slides, and up and forward on its four arms.
    turns, a0 = np.linspace(0, F['arm_turn'], 5), F['arm_from']
    cos, sin = (lambda f: lambda t: f(math.radians(a0 + t)) - f(math.radians(a0)))(math.cos), (lambda f: lambda t: f(math.radians(a0 + t)) - f(math.radians(a0)))(math.sin)
    rides = [('ride-slide', 'front-seat-left-slide', (0, 0, 1), [(v, v) for v in F['slide']]),
             ('ride-up', 'front-seat-left-height', (0, 1, 0), [(round(float(t), 2), F['arm'] * sin(t)) for t in turns]),
             ('ride-ahead', 'front-seat-left-height', (0, 0, 1), [(round(float(t), 2), -F['arm'] * cos(t)) for t in turns])]
    worn('front-belt-left', 'front-seats', over, (inner(840, 16), 840, z + 10), (top, top - foot), (X + 298, HY - 70, HZ + 74), bow=96, chest=26, twist=(55, 88), hump=(0, 40, 170), low='front-seat-left-cushion', rides=rides)


def build():
    begin((0, 0, 0))
    seat()
    belts()
    mirrored('front-seats-mirror', bpy.data.objects['front-seat-left-group'], ('left', 'right'), 'front-seats')
    controls()
    driver_drives()
    wires()
    for k, hand in enumerate((-1, 1), 1):
        slide_lock('front-seat-slide-lock', k, 'front-seat-right', X, hand, RAIL, 399, HZ + 190, 24)
    pulled = [f'front-belt-left-{one}' for one in ('shoulder', 'low')] + ['mount-front-belt-left-ride-slide', 'mount-front-belt-left-chest']
    for one in ('front-belt-left-reel', 'front-belt-left-guide', 'front-belt-left-adjuster', 'front-belt-left', *pulled):
        mirrored(f'mirror-{one}', bpy.data.objects[one], ('left', 'right'), 'front-seats')


if __name__ == '__main__':
    build()
    write_motion(FOLDER)
    finish(os.path.join(FOLDER, 'front-seats.glb'))
