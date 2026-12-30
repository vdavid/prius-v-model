"""
The computers, fuses, and relays of a Prius Plus (ZVW40, left-hand drive) in the cabin, and the big fuses at both ends of the 12 V cable.

    blender/make.sh computers

In the car's millimeters: x to its left, y up, z to the front. Which box sits where, and on what, is the catalog's drawing 84D231G. The exact place is
the nearest one with room (`uv run blender/room.py free`), so ± 60. Shapes follow photos of used ones by number.
"""
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
import bay  # noqa: E402
import details as D  # noqa: E402
import electrics as E  # noqa: E402
from bay import part  # noqa: E402
from electrics import facing, shifted  # noqa: E402
from kit import Geo, begin, box, circle, finish, lathe, node, rect, size, slab  # noqa: E402

V = Vector
BLACK, GRAY, WHITE = 'plastic-black', 'plastic-gray', 'plastic-white'

# Sizes by eye: a socket's row of contacts has a pitch of 2.2 mm, and a sticker's code is about 10 mm wide.
SIZES = size({'eps': (155, 150, 46), 'body': (150, 168, 22), 'junction': (140, 190, 40), 'hybrid': (150, 192, 31), 'driving': (150, 168, 27), 'gateway': (62, 96, 21), 'leveling': (68, 66, 19),
              'wiper': (70, 74, 25), 'smart': (104, 158, 24), 'transmission': (100, 112, 25), 'immobilizer': (56, 82, 19), 'receiver': (72, 106, 32), 'airbag': (128, 102, 36)}, 'guessed', 'computers by eye, by their sockets in photos')

JUNCTION = facing((598, 752, 886), 'rear')
BOX = (-563, 721, 960)  # the middle of the holder behind the glove box


def bolted(geo, place, *ears):
    for x, y, way, *more in ears:
        E.ear(geo, place, x, y, way, *more)
    return geo


def junction():
    """The junction block: a gray box full of fuses that faces the driver's feet, with sockets around it."""
    w, l, h = SIZES['junction']
    g = Geo()
    D.body(g, GRAY, JUNCTION, rect(-w / 2, w / 2, -l / 2, l / 2, 3, 3), 0, h, 2, 0.8, 1)
    # Inside: bars of copper alloy between the plugs, on two boards.
    D.insides(g, GRAY, JUNCTION, rect(-w / 2 + 1.5, w / 2 - 1.5, -l / 2 + 1.5, l / 2 - 1.5, 3, 3), 0, h, 2.2, 2)
    D.seam_line(g, GRAY, JUNCTION, rect(-w / 2, w / 2, -l / 2, l / 2, 3, 3), 17, 0.6, 1.4)
    frame_ = Geo()
    for x0, x1, y0, y1 in ((-34, 34, 84, 87), (-34, 34, -87, -84), (-34, -31, -87, 87), (31, 34, -87, 87), (-1, 1, -84, 84)):
        box(frame_, GRAY, x0, x1, y0, y1, h - 0.5, h + 7, 0.5)
    # Sockets for the harness: a column on each side, and a row below.
    for x in (-52, 52):
        for k, y in enumerate((62, 26, -10, -48)):
            box(frame_, WHITE if (k + (x > 0)) % 2 else BLACK, x - 12, x + 12, y - 14, y + 14, h - 0.5, h + 6, 0.8)
            for i in range(5):
                box(frame_, 'rubber', x - 9.5 + i * 4, x - 6.5 + i * 4, y - 10, y + 10, h + 5.4, h + 6.2, 0.1)
    for y in (-60, 0, 60):
        box(frame_, GRAY, -w / 2 - 3, -w / 2 + 1, y - 8, y + 8, 6, 26, 0.6)
        box(frame_, GRAY, w / 2 - 1, w / 2 + 3, y - 8, y + 8, 6, 26, 0.6)
    g.put(frame_, JUNCTION)
    D.label(g, shifted(JUNCTION, 50, -80, h + 0.05), 'unread-code', wide=34)
    bolted(g, JUNCTION, (-40, l / 2 - 2, 90, 12, 16, 6.6, 3, GRAY), (40, -l / 2 + 2, -90, 12, 16, 6.6, 3, GRAY))
    return D.has(g, 'molding', 'plug', 'bosses')


MINI = [(x, 78 - 9.6 * k) for x in (-16.5, 16.5) for k in range(17)]
LINKS = [(-16.5, 78), (16.5, 28.2), (16.5, 8.6), (-16.5, -75.6)]  # the drawing's four places of 82210N
COLORS = {'7.5': 'wire-brown', '10': 'label-red', '15': 'label-blue', '20': 'label-yellow', '25': 'plastic-tank', '30': 'plastic-orange'}


def mini_fuses():
    """The small blade fuses. How many of which strength isn't read off the lid: the catalog lists 7.5, 10, 15, 20, 25, and 30 A for it."""
    g, h = Geo(), SIZES['junction'][2]
    order = ['10', '7.5', '10', '15', '10', '7.5', '20', '10', '30', '10', '7.5', '15', '25', '10']
    k = 0
    for x, y in MINI:
        if any(abs(x - a) < 5 and abs(y - b) < 11 for a, b in LINKS):
            continue
        box(one := Geo(), COLORS[order[k % len(order)]], x - 5.4, x + 5.4, y - 1.9, y + 1.9, h + 0.6, h + 9, 0.6)
        box(one, COLORS[order[k % len(order)]], x - 4, x + 4, y - 1.4, y + 1.4, h + 8.5, h + 9.6, 0.3)
        for s in (-3.6, 3.6):
            box(one, 'steel-bare', x + s - 1.2, x + s + 1.2, y - 0.4, y + 0.4, h + 0.02, h + 0.8, 0)
        g.put(one, JUNCTION)
        k += 1
    return g


def link_fuses():
    g, h = Geo(), SIZES['junction'][2]
    for x, y in LINKS:
        box(one := Geo(), 'label-red', x - 6, x + 6, y - 6.5, y + 6.5, h + 0.4, h + 12, 1)
        box(one, 'glass-clear', x - 4.4, x + 4.4, y - 4.6, y + 4.6, h + 11.8, h + 12.6, 0.3)
        g.put(one, JUNCTION)
    return g


def junction_cover():
    """The see-through lid over the fuses."""
    g, h = Geo(), SIZES['junction'][2]
    here = shifted(JUNCTION, 0, 0, h + 14.2)
    outline = rect(-37, 37, -90, 90, 4, 3)
    slab(g, 'plastic-tank', outline, 1.4, here, (), 0.4)
    for x0, x1, y0, y1 in ((-37, 37, 88.4, 90), (-37, 37, -90, -88.4), (-37, -35.4, -90, 90), (35.4, 37, -90, 90)):
        box(side := Geo(), 'plastic-tank', x0, x1, y0, y1, -8, 0.6, 0.3)
        g.put(side, here)
    for s in (-1, 1):
        D.clip(g, 'plastic-tank', here @ Matrix.Translation((0, s * 90, -5)) @ Matrix(((-s, 0, 0, 0), (0, 0, s, 0), (0, 1, 0, 0), (0, 0, 0, 1))), long=8)
    D.raised(g, 'plastic-tank', shifted(here, 0, -70, 1.4), '>PP<', 6, 0.4)
    D.label(g, shifted(here, 0, 20, 1.45), 'unread-code', wide=56)
    return D.has(g, 'molding', 'clips')


def body_computer():
    """It clips onto the junction block's back, where both are plugged together."""
    w, l, h = SIZES['body']
    g = Geo()
    here = facing((598, 754, 890.5), 'front')
    E.unit(g, here, w, l, h, plugs=(), tabs=3, label='computer-body', ends=1)
    for x in (-w / 2 + 9, w / 2 - 9):
        box(foot := Geo(), BLACK, x - 8, x + 8, -l / 2 - 13, -l / 2 + 2, 2, h - 4, 1.5)
        box(foot, 'rubber', x - 4, x + 4, -l / 2 - 13.4, -l / 2 - 8, 6, h - 8, 0.4)
        g.put(foot, here)
    E.socket(g, here, 0, -l / 2, h * 0.45, 92, 14, WHITE, 14, True, 7, 16)
    return D.has(g, 'bosses')


def steering_computer():
    """Power steering: a steel lid folded over a cast base, two sockets in front, and an ear on its side."""
    w, l, h = SIZES['eps']
    g = Geo()
    here = facing((344, 1004, 999), 'up')
    outline = rect(-w / 2, w / 2, -l / 2, l / 2, 6, 4)
    D.body(g, 'aluminum-cast', here, D.grown(outline, -1), 0, 10, 1, 1, 0)
    D.fins(g, 'aluminum-cast', here @ Matrix.Rotation(math.pi, 4, 'X'), -w / 2 + 14, w / 2 - 14, -l / 2 + 12, l / 2 - 12, 5, 11, 2.4)
    # The lid is sheet of 1.5 mm. It drives a motor of its own, so there are two boards: one that thinks, and one that switches.
    D.body(g, 'steel-galvanized', here, outline, 7, h, 4, 0.4, 0.5)
    D.insides(g, 'steel-galvanized', here, D.grown(outline, -2), 8.5, h, 1.5, 2)
    E.socket(g, here, -38, -l / 2, 24, 44, 22, WHITE, 8, True, 9, 14)
    E.socket(g, here, 26, -l / 2, 24, 62, 22, WHITE, 14, True, 9, 14)
    D.label(g, shifted(here, 0, 8, h + 0.05), 'computer-steering')
    bolted(g, here, (w / 2 - 2, 34, 0, 18, 26, 7, 2), (-w / 2 + 2, 0, 180, 14, 22, 7, 2), (-w / 2 + 2, -52, 180, 14, 18, 7, 2))
    return D.has(g, 'casting', 'pressing')


def computer_holder():
    """The open cage behind the glove box that four computers slide into."""
    g = Geo()
    x0, x1, y0, y1, z0, z1 = -626, -498, 585, 860, 876, 1046
    walls = Geo()
    floor = facing((0, 0, 0), 'up')
    for y in (y0, y1 - 3):
        holes = [[(x, z) for x, z in rect(a, a + 34, -z1 + 26, -z0 - 26, 6, 3)] for a in (x0 + 10, x0 + 48, x0 + 86)]
        slab(walls, BLACK, rect(x0, x1, -z1, -z0, 5, 3), 3, shifted(floor, 0, 0, y), [[V(p) for p in h] for h in holes], 0.5)
    for x in (x0, x1 - 3):
        for a, b in ((z0, z0 + 16), (z1 - 16, z1)):
            box(walls, BLACK, x, x + 3, y0, y1, a, b, 0.6)
    for y in (680, 770):
        box(walls, BLACK, x0, x1, y - 3, y + 3, z1 - 3, z1, 0.6)
        for x in (x0, x1 - 3):
            box(walls, BLACK, x, x + 3, y - 4, y + 4, z0, z1, 0.6)
    for x in (-604, -563, -532):
        for z in (z0 + 4, z1 - 8):
            box(walls, BLACK, x - 1.2, x + 1.2, y0, y0 + 40, z, z + 4, 0.3)
            box(walls, BLACK, x - 1.2, x + 1.2, y1 - 40, y1, z, z + 4, 0.3)
    g.put(walls, Matrix())
    here = facing((-562, y1, 1046), 'front')
    bolted(g, here, (-30, -8, 90, 16, 18, 6.6, 3, BLACK), (34, -8, 90, 16, 18, 6.6, 3, BLACK))
    for y in (650, 800):
        D.clip(g, BLACK, facing((x1, y, 884), 'left'))
    return D.has(g, 'molding', 'clips', 'ribs')


def boxed(name, face, at, plugs, **more):
    w, l, h = SIZES[name]
    return E.unit(Geo(), facing(at, face), w, l, h, plugs, **more)


def leveling():
    w, l, h = SIZES['leveling']
    here = facing((-596, 921, 950), 'rear')
    g = E.unit(Geo(), here, w, l, h, [(4, 46, 14, 8)], label=[('computer-headlights', 0, -4)])
    E.bracket(g, 'steel-galvanized', [here @ V((-22, 10, -0.2)), here @ V((-22, 40, -0.2)), here @ V((-22, 62, -0.2))], 20, here.to_3x3() @ V((1, 0, 0)), 1.6, [(1, 0.5)])
    return D.has(g, 'bosses')


def wiper_relay():
    w, l, h = SIZES['wiper']
    here = facing((-184, 858, 903), 'right')
    g = E.unit(Geo(), here, w, l, h, [(0, 50, 17, 10)], label=None)
    D.raised(g, BLACK, shifted(here, 0, 14, h + 0.7), 'W1', 14, 0.4)
    D.label(g, shifted(here, 0, -14, h + 0.75), 'unread-tag', wide=30)
    E.bracket(g, 'steel-galvanized', [here @ V((-26, -8, -0.3)), here @ V((20, -8, -0.3)), here @ V((46, -8, -0.3))], 26, here.to_3x3() @ V((0, 1, 0)), 1.6, [(1, 0.55)])
    return D.has(g, 'bosses')


def receiver():
    """The radio receiver for the key and the tires, behind the left rear trim."""
    w, l, h = SIZES['receiver']
    here = facing((568, 1206, -1546), 'left')
    g = E.unit(Geo(), here, w, l, h, [(-14, 26, 15, 5)], label='unread-code', edge=3, field=False)
    E.bracket(g, 'steel-galvanized', [here @ V((0, l / 2 - 18, -0.3)), here @ V((0, l / 2 + 8, -0.3)), here @ V((0, l / 2 + 16, 7)), here @ V((0, l / 2 + 34, 7))], 16, here.to_3x3() @ V((-1, 0, 0)), 1.6, [(2, 0.5)])
    return D.has(g, 'bosses')


def airbag_computer():
    """A die-cast box low on the tunnel, on three long feet: it feels the crash itself, so it has to sit hard on the floor."""
    w, l, h = SIZES['airbag']
    g = Geo()
    here = facing((66, 438, 778), 'up', 180)
    D.body(g, 'aluminum-cast', here, rect(-w / 2 + 22, w / 2 - 22, -l / 2, l / 2, 5, 3), 0, h, 3, 1, 3)
    D.body(g, 'aluminum-cast', here, rect(-w / 2 + 16, w / 2 - 16, -l / 2 + 8, l / 2 + 4, 5, 3), 0, 7, 1.5, 0, 1)
    for x, y, way in ((w / 2 - 20, 38, 20), (-w / 2 + 20, 38, 160), (w / 2 - 22, -40, 0)):
        E.ear(g, here, x, y, way, 17, 22, 8.4, 5, 'aluminum-cast', foot=3)
        D.rib(g, 'aluminum-cast', here, (x - 6 * (1 if x > 0 else -1), y), (x + 9 * (1 if x > 0 else -1), y), 12, 3, 4)
    E.socket(g, here, 0, -l / 2, 18, 66, 26, 'plastic-yellow', 14, True, 10, 26)
    D.label(g, shifted(here, 0, 6, h + 0.05), 'airbag-computer')
    D.pins(g, 'aluminum-cast', here, [(-30, 40), (30, 40)], h)
    return D.has(g, 'casting', 'bosses')


def cutoff_switch():
    """The key switch at the dashboard's right end that turns the passenger's airbag off."""
    g = Geo()
    here = facing((-640, 844, 699), 'right')
    D.body(g, BLACK, here, rect(-15, 15, -17, 17, 3, 3), -2, 14, 1, 1, 1)
    lathe(g, BLACK, [(17, 13), (17, 16), (15.5, 17.5), (11, 17.5), (11, 16)], here, 32)
    lathe(g, 'steel-zinc-plated', [(10.6, 14), (10.6, 16.6), (9.8, 17.2), (0.05, 17.2)], here, 28)
    box(slot := Geo(), 'rubber', -1.2, 1.2, -5, 5, 17, 17.5, 0.1)
    g.put(slot, here)
    rot = here.to_3x3()
    D.plug(g, here @ V((0, -4, -1)), rot @ V((0, 0, -1)), rot @ V((0, 1, 0)), 18, 13, 18, WHITE, ways=3, tail=14)
    return D.has(g, 'molding', 'bosses', 'letters')


def small_relay(at, face, seed, mat=BLACK):
    here = facing(at, face)
    return E.relay(Geo(), here, 14.6, 12.6, 25, mat)


def link_block(at, face, wide, long, high, studs, mat=BLACK, cover=None, links=0):
    """Big fuses: a molded block with studs that thick cables are screwed to, and the fuses' windows."""
    here = facing(at, face)
    g = Geo()
    D.body(g, mat, here, rect(-wide / 2, wide / 2, -long / 2, long / 2, 3, 3), 0, high, 1.8, 0.8, 1.5)
    D.seam_line(g, mat, here, rect(-wide / 2, wide / 2, -long / 2, long / 2, 3, 3), high * 0.4)
    ribs = Geo()
    for k in range(int(wide / 14)):
        x = -wide / 2 + 9 + k * 14
        box(ribs, mat, x - 0.8, x + 0.8, -long / 2 - 1.6, -long / 2 + 1, 2, high * 0.8, 0.3)
    for k in range(links):
        x = (k - (links - 1) / 2) * (wide - 14) / max(1, links)
        box(ribs, 'plastic-gray', x - 6, x + 6, -7, 7, high - 1, high + 7, 1)
        box(ribs, 'glass-clear', x - 4.4, x + 4.4, -5, 5, high + 6.8, high + 7.6, 0.3)
    g.put(ribs, here)
    for x, y in studs:
        slab(g, 'copper', rect(x - 7, x + 7, y - 6, y + 6, 1.5, 2), 1.4, shifted(here, 0, 0, high), (), 0.3)
        D.bolt(g, here @ V((x, y, high + 1.4)), here.to_3x3() @ V((0, 0, 1)), 6, '5T', stud=12)
    for side in (-1, 1):
        D.clip(g, mat, here @ Matrix.Translation((side * wide / 2, 0, high * 0.45)) @ Matrix(((0, 0, side, 0), (side, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))), long=min(10, high * 0.6))
    return D.has(g, 'molding', 'clips', 'plug')


def fuse_puller():
    """The small white tweezers for pulling fuses."""
    g = Geo()
    here = facing((569, 810, 1659), 'up')
    for s in (-1, 1):
        box(arm := Geo(), WHITE, *sorted((s * 1.6, s * 3.4)), -4, 4, 0, 26, 0.5)
        box(arm, WHITE, *sorted((s * 1.0, s * 3.4)), -4, 4, 0, 3, 0.4)
        g.put(arm, here)
    box(top := Geo(), WHITE, -3.4, 3.4, -4, 4, 24, 28, 0.8)
    g.put(top, here)
    return g


# Meant: fuses sit in the junction block under their lid, the body computer is plugged onto its back, and boxes stand in their cage.
MEANT = [('fuse-box-main-link', 'fuse-box-link-block$'), ('junction-', 'junction-block$'), ('junction-fuse', 'junction-block-cover'), ('body-computer', 'junction-block$'), *((name, 'computer-holder') for name in ('hybrid-computer', 'driving-support-computer', 'gateway-computer', 'transmission-computer'))]


def build():
    begin((0, 0, 0))
    root = 'computers'
    node(root)
    x, y, z = BOX
    with bay.in_car():
        part('junction-block', root, JUNCTION.translation, junction(), out=[0, 0, -0.1])
        part('junction-fuse', 'junction-block', JUNCTION.translation, mini_fuses(), out=[0, 0, -0.04])
        part('junction-link-fuse', 'junction-block', JUNCTION.translation, link_fuses(), out=[0, 0, -0.06])
        part('junction-block-cover', 'junction-block', JUNCTION.translation, junction_cover(), out=[0, 0, -0.1])
        part('body-computer', root, (598, 754, 900), body_computer(), out=[0, 0, 0.06])
        part('steering-computer', root, (344, 1004, 999), steering_computer(), out=[0, 0.1, 0])
        part('computer-holder', root, BOX, computer_holder(), out=[0, -0.05, 0])
        part('hybrid-computer', root, (x - 38, y, z), boxed('hybrid', 'right', (x - 27, y + 8, z), [(-32, 66, 20, 12), (34, 58, 20, 11)], label=[('computer-hybrid', 0, -32), ('computer-hybrid-notice', 0, 26)]), out=[-0.05, -0.05, -0.2])
        part('driving-support-computer', root, (x, y, z), boxed('driving', 'right', (x + 12, y, z), [(0, 108, 18, 16)], label='unread-code'), out=[0, -0.05, -0.24])
        part('transmission-computer', root, (x + 45, y - 60, z), boxed('transmission', 'right', (x + 53, y - 74, z), [(0, 78, 17, 12)], label='unread-code'), out=[0.05, -0.05, -0.2])
        part('gateway-computer', root, (x + 45, y + 60, z), boxed('gateway', 'right', (x + 52, y + 74, z + 14), [(0, 42, 15, 8)], label=[('computer-gateway', 0, -14)]), out=[0.05, 0.02, -0.2])
        part('headlamp-level-computer', root, (-596, 921, 950), leveling(), out=[0, 0, -0.1])
        part('wiper-relay', root, (-184, 858, 903), wiper_relay(), out=[0, 0, -0.1])
        part('smart-key-computer', root, (-658, 762, 861), boxed('smart', 'right', (-648, 766, 861), [(0, 82, 16, 14)], label=[('computer-key', 0, -4)]), out=[0.05, 0, -0.1])
        part('immobilizer-computer', root, (248, 880, 1002), boxed('immobilizer', 'rear', (248, 866, 1006), [(0, 36, 14, 6)], label=[('unread-code', 0, 0, 40)]), out=[0, 0, -0.1])
        part('key-receiver', root, (581, 1216, -1554), receiver(), out=[-0.1, 0, 0])
        part('airbag-computer', root, (66, 452, 778), airbag_computer(), out=[0, 0.1, 0])
        part('airbag-cutoff-switch', root, (-649, 844, 699), cutoff_switch(), out=[-0.06, 0, 0])
        part('lamp-cut-relay', root, (572, 884, 948), small_relay((572, 873, 948), 'up', 1), out=[0, 0.05, 0])
        part('rear-fog-relay', root, (590, 884, 948), small_relay((592, 873, 948), 'up', 2), out=[0, 0.05, 0])
        part('battery-fuse-block', root, (-628, 799, -1998), link_block((-628, 786, -1998), 'up', 44, 62, 20, [(-10, 18), (10, -18)], links=1), out=[0, 0.06, 0])
        part('fuse-box-link-block', root, (BIG_FUSES[0], BIG_FUSES[1] + 24, BIG_FUSES[2]), link_block(BIG_FUSES, 'up', 46, 52, 22, [(-11, 12), (11, 12)], links=2), out=[-0.06, -0.04, 0])
        part('fuse-box-main-link', 'fuse-box-link-block', (BIG_FUSES[0], BIG_FUSES[1] + 28, BIG_FUSES[2] - 5), main_link(), out=[-0.06, 0.03, 0])
        part('fuse-box-link-block-small', root, (635, 742, 1500), link_block((635, 726, 1500), 'up', 42, 44, 20, [(0, 10)], links=1), out=[0, -0.06, 0])
        part('fuse-box-relay-block', root, (659, 757, 1713), relay_block((659, 742, 1713)), out=[0.04, 0, 0.06])
        part('fuse-puller', root, (569, 824, 1659), fuse_puller(), out=[0.02, 0.06, 0])


BIG_FUSES = (550, 634, 1578)  # below the engine computer, whose place three photos give. A guess: where the bay has room


def main_link():
    """The 125 A link between the block's two studs."""
    g = Geo()
    here = facing((BIG_FUSES[0], BIG_FUSES[1] + 24.2, BIG_FUSES[2] - 12), 'up')
    slab(g, 'copper', rect(-18, 18, -5, 5, 2, 2), 1.2, here, (), 0.2)
    box(top := Geo(), 'label-red', -9, 9, -6.5, 6.5, 0.4, 9, 1.4)
    box(top, 'glass-clear', -6, 6, -4.4, 4.4, 8.8, 9.6, 0.3)
    g.put(top, here)
    return g


def relay_block(at):
    """A block with room for two relays, beside the fuse box."""
    here = facing(at, 'up')
    g = Geo()
    D.body(g, BLACK, here, rect(-20, 20, -14, 14, 2, 2), 0, 18, 1, 0.5, 1)
    for x in (-9.5, 9.5):
        E.relay(g, shifted(here, x, 0, 17), 14.6, 12.6, 20)
    for s in (-1, 1):
        D.clip(g, BLACK, here @ Matrix.Translation((0, s * 14, 9)) @ Matrix(((-s, 0, 0, 0), (0, 0, s, 0), (0, 1, 0, 0), (0, 0, 0, 1))), long=9)
    return D.has(g, 'molding', 'clips', 'bosses', 'plug')


if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'computers.glb'))
