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
from kit import *  # noqa: E402, F403
from seats import *  # noqa: E402, F403
import airbags  # noqa: E402
import details as more  # noqa: E402
import shape  # noqa: E402

F = ROWS['front']
X, (HY, HZ), LEAN = F['x'], F['hinge'], F['lean']
RAIL = 205  # how far each rail is from the seat's middle
# Upholstery touches what holds it, and posts stand in their guides.
MEANT = [('front-seat-left-bolt', 'front-seat-left-track-cover'), ('front-seat-right-bolt', 'front-seat-right-track-cover'), ('front-seat-power-switch', 'look-front-seat-left-cushion'), ('front-seat-lumbar-switch', 'look-front-seat-left-cushion'), ('front-belt-left-low', 'front-seat-lumbar-switch'), ('front-belt-left-end-cover', 'front-belt-left-low'), ('front-belt-right-end-cover', 'front-belt-right-low'), ('front-belt-left-end-cover', 'front-belt-left-end$'), ('front-belt-right-end-cover', 'front-belt-right-end$'),
         ('front-seat-left-rails', 'front-seat-left-track-cover'), ('front-seat-right-rails', 'front-seat-right-track-cover'), ('look-front-seat-recline-lever', 'look-front-seat-right-cushion'), ('front-buckle', 'look-front-buckle'), ('front-seat-left-inner-shield', 'look-front-seat-left'), ('front-seat-right-inner-shield', 'look-front-seat-right'), ('front-seat-left-hinge-cap', 'look-front-seat-left-cushion'), ('front-seat-right-hinge-cap', 'look-front-seat-right-cushion'),
         ('look-front-seat-left-back', 'front-seat-left-back-frame'), ('look-front-seat-right-back', 'front-seat-right-back-frame'), ('look-front-seat-left-back', 'front-seat-left-airbag'), ('look-front-seat-right-back', 'front-seat-right-airbag'),
         ('front-seat-left-airbag', 'front-seat-left-airbag-'), ('front-seat-right-airbag', 'front-seat-right-airbag-'), ('front-seat-left-airbag-', 'front-seat-left-back-frame'), ('front-seat-right-airbag-', 'front-seat-right-back-frame'), ('look-front-seat-left-back', 'front-seat-left-airbag-'), ('look-front-seat-right-back', 'front-seat-right-airbag-'), ('front-seat-left-airbag', 'front-seat-left-back-frame'), ('front-seat-right-airbag', 'front-seat-right-back-frame'), ('look-front-seat-left-back', 'look-front-seat-left-cushion'), ('look-front-seat-right-back', 'look-front-seat-right-cushion'),
         ('front-buckle', 'look-front-belt'), ('look-front-belt', 'look-front-buckle'), ('front-belt-left-low', 'look-front-seat-left-cushion'), ('front-belt-right-low', 'look-front-seat-right-cushion'), ('front-seat-left-headrest-support', 'look-front'), ('front-seat-right-headrest-support', 'look-front'),
         ('front-seat-left-headrest-support', 'front-seat-left-back-frame'), ('front-seat-right-headrest-support', 'front-seat-right-back-frame'), ('look-front-headrest', 'front-seat-left-back-frame'), ('look-front-headrest', 'front-seat-right-back-frame'),
         ('front-belt-left-low', 'front-belt-left-end'), ('front-belt-right-low', 'front-belt-right-end'), ('front-belt-left', 'front-belt-left-reel'), ('front-belt-right', 'front-belt-right-reel'),
         ('look-front-headrest', 'look-front-seat'), ('front-buckle', 'look-front-seat'), ('front-belt', 'front-belt'), ('look-front-seat', 'look-front-seat-left-arm'), ('look-front-seat', 'look-front-seat-right-arm')]


def wall(y, z, deep):
    """A place inside the car's side, `deep` below the paint."""
    return float(shape.ring(shape.at(z, y)[None], -deep)[0][0][0])


def cushion(geo):
    seat = Flat((HY, HZ))
    size(520, 'measured', 'front seat width, off the rescue sheet')
    # The middle panel widens to the front and runs over its edge. The sides stand up beside the thighs, and end before that edge.
    top = Pad(geo, seat, [(-34, -34), (60, -18), (150, -6), (260, 8), (380, 36), (460, 58), (505, 52), (526, 26)], [(-34, -92), (180, -108), (330, -112), (440, -100), (526, -62)], [(-34, 226), (60, 240), (200, 254), (400, 258), (480, 250), (526, 226)],
              seams=[(-34, 0.6), (200, 0.6), (330, 0.66), (430, 0.8), (526, 0.86)], crosses=[(238, 26, 0.6)], bolster=[(-34, 8), (90, 30), (160, 42), (270, 52), (370, 40), (450, 14), (526, 2)], puff=6, x=X, power=4.2, round_=46)
    top.dress(20, 486, across=False)
    # The pan that carries it, on both sides down to the arms.
    for hand in (-1, 1):
        x = X + hand * (RAIL + 24)
        slab(geo, STEEL, [(-90, -95), (-70, -20), (40, -88), (330, -88), (400, -60), (420, -100), (330, -134), (-60, -134)], 3, frame(C(x, HY, HZ), C(0, 0, 1), C(0, 1, 0)))
    for z in (-15, 300):
        bar(geo, STEEL, [C(X - RAIL - 14, HY - 118, HZ + z), C(X, HY - 118, HZ + z), C(X + RAIL + 14, HY - 118, HZ + z)])
    # The springs under the foam, hung between the two sides.
    for k in range(5):
        z = 70 + 52 * k
        tube(geo, 'steel-bare', [C(X - RAIL - 20 + 25 * n, HY - 100 - 3 * math.sin(math.pi * n / 17), HZ + z + (9 if n % 2 else -9)) for n in range(18)], 1.6, step=9, n=6)


def shield(geo, low=False):
    """The plastic cover on the seat's outer side: around the hinge, and along the cushion with a hollow for the switches."""
    outline = fillet([(-105, -40), (-100, 40), (-60, 88), (-5, 85), (30, 20), (120, -20), (300, -32), (430, -46), (496, -66), (478, -108), (330, -128), (190, -120), (-40, -122), (-90, -104)], [18, 30, 30, 26, 40, 60, 60, 18, 18, 30, 40, 40, 30, 20], 6)
    place = frame(C(X + 254.5, HY, HZ), C(0, 0, 1), C(0, 1, 0))
    side = more.facing(C(X + 254.5, HY, HZ), C(1, 0, 0), C(0, 0, 1))
    flip = 1 if (side.to_3x3() @ Vector((0, 1, 0))).z > 0 else -1
    if flip < 0:
        outline = [Vector((p.x, -p.y)) for p in outline[::-1]]
    more.body(geo, PLASTIC, side, outline, 0, 15, 7, draft=3, steps=5)
    # A soft edge line, the hollow around the hinge, and the cap over its nut.
    hollow = fillet([(60, -38), (300, -48), (400, -60), (408, -90), (320, -110), (60, -110)], [16, 40, 14, 14, 30, 16], 5)
    more.body(geo, PLASTIC, side, [Vector((p.x, flip * p.y)) for p in (hollow if flip > 0 else hollow[::-1])], 14, 17.5, 2.5, steps=3)
    more.has(geo, 'molding', 'clips')


def back(geo):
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

    on = Pad(geo, place, [(-36, -4), (60, 34), (170, 44), (330, 32), (480, 34), (560, 24), (605, 4)], [(-36, -46), (100, -62), (300, -78), (480, -62), (605, -26)], [(-36, 212), (80, 240), (300, 258), (430, 250), (520, 224), (575, 196), (605, 172)],
             seams=[(-36, 0.62), (60, 0.6), (200, 0.53), (320, 0.56), (400, 0.68), (450, 0.82), (605, 0.9)], fade=[(-36, 1), (430, 1), (470, 0), (605, 0)], crosses=[(392, 74, 0.86)],
             bolster=[(-36, 10), (60, 30), (180, 46), (300, 42), (400, 20), (470, 4), (605, 0)], puff=5, x=X, rear_relief=rear, power=4.6)
    on.dress(-26, 598)
    for u in (464, 476):
        on.stitch([(u, s) for s in np.linspace(-0.9, 0.9, 24)], face=-1)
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
    # The hinges.
    for hand in (-1, 1):
        lathe(geo, STEEL, [(38, 0), (38, 9), (30, 12)], frame(C(X + hand * 247, HY, HZ), C(0, 1, 0), C(0, 0, hand * 1)) if hand > 0 else frame(C(X - 247, HY, HZ), C(0, 0, 1), C(0, 1, 0)), 24)
    # The airbag's tag, sewn into the outer edge.
    at, n = on.at(330, 0.985)
    slab(geo, 'thread-gray', rect(-9, 9, -4, 4, 1), 0.8, frame(at + n * 4, n, place.way))


def inner_shield(geo):
    """The plate on the seat's inner side: a round cover over the hinge, and a strip along the cushion that ends at the buckle."""
    side = more.facing(C(X - 252, HY, HZ), C(-1, 0, 0), C(0, 0, 1))
    flip = 1 if (side.to_3x3() @ Vector((0, 1, 0))).z > 0 else -1
    outline = fillet([(-52, -62), (-56, 20), (-34, 56), (20, 52), (46, 12), (120, -34), (330, -40), (424, -14), (436, -62), (330, -104), (60, -110), (-20, -96)], [24, 30, 26, 26, 30, 60, 50, 16, 16, 30, 40, 24], 6)
    more.body(geo, PLASTIC, side, [Vector((p.x, flip * p.y)) for p in (outline if flip > 0 else outline[::-1])], 0, 9, 4, draft=3, steps=4)
    for x, y in ((390, -44), (200, -78), (20, -70)):
        more.clip(geo, 'plastic-black', side @ Matrix.Translation((x, flip * y, 0)) @ Matrix.Rotation(math.pi, 4, 'X'))
    more.has(geo, 'molding', 'clips', 'ribs')


def back_frame(geo):
    """What's inside the backrest: two pressed side plates, a bent tube over the top with the headrest's sockets, wires that carry the foam."""
    place = Back((HY, HZ), LEAN)
    for hand in (-1, 1):
        x = X + hand * 196
        outline = fillet([(-40, -24), (30, -30), (300, -34), (470, -26), (470, 10), (300, 8), (40, 22), (-36, 24)], [16, 20, 40, 8, 8, 40, 30, 16], 5)
        m = frame(place(x, 0, -14), place.way, place(0, 0, 1) - place(0, 0, 0))
        slab(geo, STEEL, outline, 1.6, m, holes=[circle(120, -8, 11, 20), circle(210, -11, 11, 20), circle(290, -12, 9, 20), circle(0, 0, 9, 20)])
        for up in (30, 440):
            slab(geo, STEEL, rect(-14, 14, -10, 10, 3), 1.6, frame(place(x - hand * 9, up, -14), C(1, 0, 0), place.way))
    tube(geo, STEEL, [place(X + a, up, -12) for a, up in ((-196, 400), (-190, 500), (-150, 572), (-60, 584), (60, 584), (150, 572), (190, 500), (196, 400))], 11, step=14, n=12)
    bar(geo, STEEL, [place(X - 196, 0, 0), place(X, 0, 0), place(X + 196, 0, 0)], 10)
    for k in range(5):
        up = 110 + 62 * k
        tube(geo, 'steel-bare', [place(X + a, up + (12 if n % 2 else -12), -16 - 6 * math.sin(math.pi * n / 12)) for n, a in enumerate(np.linspace(-190, 190, 13))], 1.6, step=9, n=6)
    for hand in (-1, 1):
        lathe(geo, STEEL, [(11, -52), (11, 4), (8, 4), (8, -52)], more.facing(place(X + hand * 65, 596, -8), place.way), 16)
    more.has(geo, 'pressing', 'holes', 'weld')


def track_cover(geo, x, z, way, wide=52):
    """A plastic hood over a rail's foot and its bolt."""
    m = more.facing(C(x, 354, z), C(0, 1, 0), C(1, 0, 0))
    more.body(geo, PLASTIC, m, rect(-wide / 2, wide / 2, -34, 34, 9, 5), 12, 38, 8, draft=9, steps=4)
    more.body(geo, PLASTIC, m, rect(-wide / 2 - 1.5, wide / 2 + 1.5, -36, 36, 10, 5), 11, 14, 1)
    more.has(geo, 'molding', 'bosses', 'ribs')


def seat(side='left'):
    name = f'front-seat-{side}'
    node('front-seats')
    node(f'{name}-group', 'front-seats', C(0, 0, 0))
    # What's bolted to the floor.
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
        more.has(geo, 'pressing', 'holes', 'spot-welds')
        for z, way in ((425, 1), (-250, -1)):
            slab(geo, STEEL, rect(-22, 22, -26, 34, 12), 5, frame(C(x, 353, z), C(1, 0, 0), C(0, 0, way)), holes=[circle(0, 14, 6)])
            slab(geo, STEEL, rect(-20, 20, 0, 24), 4, frame(C(x, 353, z - way * 24), C(1, 0, 0), C(0, 1, 0)))
    node(f'{name}-rails', f'{name}-group', C(X, 352, 0), geo)
    for k, (z, way) in enumerate(((425, 1), (-250, -1)), 1):
        for j, hand in enumerate((-1, 1)):
            bolts(f'{name}-bolt-{2 * k - 1 + j}', f'{name}-group', [(X + hand * RAIL, 360.5, z + way * 14)])
    # The slide.
    geo = Geo()
    for hand in (-1, 1):
        x = X + hand * RAIL
        # A channel, open below, where the balls run and the lock sits.
        shape_ = [(-11, 368), (-11, 397), (-9, 399), (9, 399), (11, 397), (11, 368), (8.8, 368), (8.8, 396.8), (-8.8, 396.8), (-8.8, 368)]
        loft(geo, STEEL, [[C(x + a, b, z) for a, b in shape_] for z in (340, -210)])
    moving(name, f'{name}-group', (X, 360, 0), geo)
    # The arms lift the cushion and keep it level: four of the same length, two axles.
    a0, L_ = math.radians(F['arm_from']), F['arm']
    for which, end in (('rear', HZ - 15), ('front', HZ + 300)):
        foot = (HY - 118 - L_ * math.sin(a0), end + L_ * math.cos(a0))
        geo = Geo()
        for hand in (-1, 1):
            x = X + hand * (RAIL + 15)
            p, q = C(x, foot[0], foot[1]), C(x, HY - 118, end)
            along, up = (q - p).normalized(), C(1, 0, 0)
            side_ = up.cross(along)
            slab(geo, STEEL, [*[Vector((14 * math.cos(t), 14 * math.sin(t))) for t in np.linspace(math.pi / 2, 3 * math.pi / 2, 9)], *[Vector((L_ + 14 * math.cos(t), 14 * math.sin(t))) for t in np.linspace(-math.pi / 2, math.pi / 2, 9)]], 5, frame(p, along, side_), holes=[circle(L_ / 2, 0, 5, 16)])
            for spot in (p, q):
                lathe(geo, 'steel-zinc-plated', [(8, 0), (8, 3), (6, 5), (0.1, 5)], more.facing(spot + C(hand * 2.5, 0, 0), C(hand, 0, 0)), 16)
        more.has(geo, 'pressing', 'bosses')
        moving(f'{name}-arm-{which}', name, (X, *foot), geo)
    geo = Geo()
    cushion(geo)
    shield(geo)
    moving(f'{name}-cushion', f'{name}-arm-rear', (X, HY - 118, HZ - 15), geo)
    geo = Geo()
    back(geo)
    moving(f'{name}-back', f'{name}-cushion', (X, HY, HZ), geo)
    place = Back((HY, HZ), LEAN)
    geo = Geo()
    back_frame(geo)
    node(f'{name}-back-frame', f'{name}-back', C(X, HY + 200, HZ), geo)
    geo = Geo()
    sleeves(geo, place, (607, -8), X)
    node(f'{name}-headrest-support', f'{name}-back', place(X, 607, -8), geo)
    # The side airbag: a flat box in the outer bolster, which tears its seam open.
    geo = Geo()
    m = frame(place(X + 218, 300, 6), place(0, 0, 1) - place(0, 0, 0), place.way)
    airbags.can(rect(-22, 22, -118, 118, 6, 4), -12, 13, m, 1.6, mat='plastic-black', geo=geo)
    more.body(geo, 'plastic-black', m, rect(-22, 22, -118, 118, 6, 4), 13, 14.2, 0.6)
    more.label(geo, m @ Matrix.Translation((0, 30, 14.3)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), 'unread-tag', 70)
    for up in (222, 372):
        more.bolt(geo, place(X + 206, up, 6), C(-1, 0, 0), 6)
    node(f'{name}-airbag', f'{name}-back', place(X + 218, 300, 6), geo)
    # About 12 l: 0.4 m² of cloth, beside a gas generator as thick as a finger.
    node(f'{name}-airbag-bag', f'{name}-airbag', place(X + 218, 300, 6), airbags.folded(rect(-1, 19.5, -112, 112, 3), -9.5, 12.5, m, 3.6))
    geo = airbags.tube_generator(9, 150, m @ Matrix.Translation((-11, 50, 1)) @ Matrix.Rotation(math.pi / 2, 4, 'X'), 2.0)
    more.plug(geo, place(X + 218, 176, 6), -place.way, C(1, 0, 0), 12, 9, 14, 'plastic-yellow', 2, tail=16)
    node(f'{name}-airbag-inflator', f'{name}-airbag', place(X + 218, 250, 6), geo)
    geo = Geo()
    inner_shield(geo)
    node(f'{name}-inner-shield', f'{name}-cushion', C(X - 256, HY, HZ), geo)
    geo = Geo()
    lathe(geo, PLASTIC, [(25, 14), (25, 18), (21, 20.5), (0.1, 20.5)], more.facing(C(X + 254.5, HY, HZ), C(1, 0, 0), C(0, 0, 1)), 32)
    node(f'{name}-hinge-cap', f'{name}-cushion', C(X + 272, HY, HZ), geo)
    for k, (z, hand) in enumerate(((425, 1), (425, -1), (-250, 1), (-250, -1)), 1):
        geo = Geo()
        track_cover(geo, X + hand * RAIL, z, 1)
        node(f'{name}-track-cover-{k}', f'{name}-group', C(X + hand * RAIL, 360, z), geo)
    headrest(f'front-headrest-{side}', f'{name}-back', Back((HY, HZ), LEAN), (592, -8), X,
             [(26, 34), (90, 50), (180, 54), (250, 44), (288, 18)], [(26, -44), (110, -58), (200, -54), (256, -38), (288, -8)], [(26, 116), (80, 132), (160, 136), (220, 128), (262, 108), (288, 78)], round_=78, power=3.4, seam=0.72)
    # The buckle rides on the seat's inner side.
    buckle(f'front-buckle-{side}', f'{name}-cushion', (X - 258, HY - 85, HZ + 25), (X - 265, HY + 92, HZ + 62), stiff=True)


def controls():
    """What the seats don't share: the driver's is electric, the passenger's has a lever and a bar."""
    # The switch itself, behind the shield. Its two knobs, shaped like a cushion and a back, are in assemblies/sensors.
    geo = Geo()
    m = more.facing(C(X + 238, HY - 40, HZ + 215), C(1, 0, 0), C(0, 0, 1))
    more.body(geo, 'plastic-black', m, rect(-62, 62, -17, 17, 4, 4), 0, 15, 2)
    for x in (-54, 54):
        more.boss(geo, 'plastic-black', m, x, 0, 16, 4, 9)
    more.plug(geo, C(X + 240, HY - 40, HZ + 150), C(0, 0, -1), C(1, 0, 0), 22, 11, 16, 'plastic-white', 6)
    more.label(geo, m @ Matrix.Translation((0, 0, -0.2)) @ Matrix.Rotation(math.pi, 4, 'X'), 'unread-tag', 40)
    node('front-seat-power-switch', 'front-seat-left-cushion', C(X + 240, HY - 40, HZ + 210), geo)
    # A rocker for the hollow of the back.
    geo = Geo()
    m = more.facing(C(X + 270, HY - 45, HZ + 110), C(1, 0, 0), C(0, 0, 1))
    more.body(geo, 'plastic-black', m, rect(-21, 21, -13, 13, 9, 5), 0, 4, 1.5)
    more.body(geo, 'plastic-black', m, rect(-16, 16, -9, 9, 6, 5), 3, 9, 2.5)
    for x in (-9, 9):
        more.raised(geo, 'label-white', m @ Matrix.Translation((x, 0, 9)), '+' if x > 0 else '-', 7, 0.12)
    more.boss(geo, 'plastic-black', m, 0, 0, 2, 3, 8, z=-6)
    more.plug(geo, m @ Vector((0, 0, -14)), C(-1, 0, 0), C(0, 1, 0), 12, 9, 12, 'plastic-white', 3)
    node('front-seat-lumbar-switch', 'front-seat-left-cushion', C(X + 276, HY - 45, HZ + 110), geo)
    geo = Geo()
    m = more.facing(C(X + 271, HY - 20, HZ + 60), C(1, 0, 0), C(0, 0, 1))
    up = 1 if (m.to_3x3() @ Vector((0, 1, 0))).z > 0 else -1
    lever = [(-22, -15), (60, -12), (104, -3), (112, 9), (96, 17), (40, 19), (-10, 20), (-24, 6)]
    more.body(geo, PLASTIC, m, fillet([Vector((x, y * up)) for x, y in (lever if up > 0 else lever[::-1])], 8, 5), 0, 17, 5, steps=5)
    lathe(geo, 'steel-zinc-plated', [(7, -8), (7, 1)], m, 16)
    more.has(geo, 'bosses')
    moving('front-seat-recline-lever', 'front-seat-right-cushion', (X + 285, HY - 20, HZ + 60), geo)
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
    inner = lambda y, more_=0: wall(y, z, 130 + more_)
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
    strip(geo, BELT, [(at[0] - 21, low, z), (at[0] - 20, low + 46, z), (inner(650), 650, z), (inner(900), 900, z), (inner(high, 5), high - 3, z), over])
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
    pulled = [f'front-belt-left-{one}' for one in ('shoulder', 'low')] + ['mount-front-belt-left-ride-slide', 'mount-front-belt-left-chest']
    for one in ('front-belt-left-reel', 'front-belt-left-guide', 'front-belt-left-adjuster', 'front-belt-left', *pulled):
        mirrored(f'mirror-{one}', bpy.data.objects[one], ('left', 'right'), 'front-seats')


if __name__ == '__main__':
    build()
    write_motion(FOLDER)
    finish(os.path.join(FOLDER, 'front-seats.glb'))
