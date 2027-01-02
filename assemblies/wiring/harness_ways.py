"""
The ways of all harnesses, for `uv run blender/room.py routes assemblies/wiring/harness_ways.py`, in the car's millimeters.

Each run is (name, thickness, places, what's at its end). Where the places come from:

- **floor, roof, and doors**: the catalog's drawings 827439D and 827438 through the fitted camera (`blender/drawing.py`), ± 60 mm
- **behind the dashboard**: drawing 828254B says what goes where, and the computers and switches it leads to stand in the model
- **under the hood**: drawings 829175B and 828253D, seen from above, ± 100 mm, and the parts it leads to
"""
from dataclasses import dataclass, field


@dataclass
class Run:
    name: str
    thick: float
    via: list
    end: tuple = ()  # the plug: wide, high, long, material
    loom: bool = False
    clear: float = 0.0
    skip: tuple = ('cabin-carpet', 'roof-pad-front', 'roof-pad-rear')

    @property
    def radius(self):
        return max(self.thick / 2 + 0.8, self.clear)


W, G, B, Y = 'plastic-white', 'plastic-gray', 'plastic-black', 'plastic-yellow'
big = lambda mat=W: (34, 19, 26, mat)
mid = lambda mat=W: (22, 14, 22, mat)
small = lambda mat=W: (13, 10, 17, mat)
flip = lambda places: [(-x, y, z) if not isinstance(x, str) else (x, y) for x, y, *rest in places for z in rest[:1]]


def R(name, thick, via, end=(), loom=False, clear=0.0, through=()):
    """`through`: sheets that it passes by a hole that isn't drawn."""
    return Run(name, thick, list(via), end, loom, clear, (*Run.skip, *through))


WIRES = {
    # ------------------------------------------------ under the hood
    'engine-room-wire': [
        R('room-cowl', 22, [(330, 640, 1150), (180, 560, 1170), (60, 560, 1165), (-200, 640, 1160), (-420, 720, 1165), (-560, 760, 1160)], clear=17),
        R('room-left', 20, [('room-cowl', 0.0), (440, 560, 1200), (560, 690, 1420), (590, 700, 1590), (520, 640, 1760), (500, 600, 1900)], big(G), clear=15),
        R('room-right', 14, [('room-cowl', 1.0), (-590, 740, 1300), (-560, 700, 1600), (-540, 700, 1800), (-500, 620, 1960)], big(G), clear=11),
        R('room-front', 11, [('room-left', 1.0), (420, 700, 2030), (150, 690, 2050), (-150, 690, 2050), (-420, 690, 2030), (-500, 640, 1980)], mid(G)),
        R('room-fuse-box', 16, [('room-left', 0.62), (600, 728, 1600)], big(B)),
        R('room-computer', 14, [('room-left', 0.45), (500, 706, 1500), (516, 716, 1520)], big(G)),
        R('room-fan', 8, [('room-front', 0.45), (30, 560, 1960), (30, 420, 1960)], small(G)),
        R('room-horn', 6, [('room-front', 0.12), (330, 640, 2060)], small(G)),
        R('room-washer', 6, [('room-right', 0.7), (-560, 460, 1800), (-596, 340, 1830)], small(G)),
        R('room-pressure', 6, [('room-right', 0.4), (-520, 910, 1470)], small(G)),
        R('room-headlamp-left', 9, [('room-left', 0.92), (560, 670, 1900)], mid(G)),
        R('room-headlamp-right', 9, [('room-right', 0.9), (-560, 670, 1900)], mid(G)),
        R('room-crash-left', 5, [('room-left', 1.0), (490, 510, 1985)], ()),
        R('room-brakes', 9, [('room-cowl', 0.0), (440, 700, 1180), (470, 760, 1330)], mid(G)),
        R('room-wiper', 7, [('room-cowl', 0.55), (200, 860, 1170), (240, 880, 1190)], small(G)),
    ],
    'engine-wire': [
        R('engine-row', 20, [(130, 850, 1405), (20, 862, 1396), (-130, 862, 1396), (-300, 850, 1396)], clear=15),
        R('engine-down', 14, [('engine-row', 1.0), (-370, 790, 1480), (-436, 700, 1530), (-450, 662, 1600), (-448, 610, 1670), (-400, 585, 1740), (-330, 560, 1800)], mid(G), clear=12),
        # Off two photos of this car with known cameras (blender/our-bay.mjs): out from under the engine's cover, and below the orange cable's wrap.
        R('engine-to-computer', 25, [('engine-row', 0.0), (168, 842, 1484), (196, 836, 1514), (224, 821, 1535), (258, 802, 1522), (272, 803, 1482), (300, 800, 1450), (440, 800, 1450), (492, 822, 1430), (531, 874, 1427)], big(G), loom=True, clear=13),
        R('engine-coil-1', 6, [('engine-row', 0.85), (-223, 852, 1418)], ()),
        R('engine-coil-2', 6, [('engine-row', 0.62), (-136, 852, 1418)], ()),
        R('engine-coil-3', 6, [('engine-row', 0.4), (-48, 852, 1418)], ()),
        R('engine-coil-4', 6, [('engine-row', 0.22), (36, 870, 1500)], ()),
        # In front of the engine, below its cover's edge: the same photos.
        R('engine-air', 9, [('engine-row', 0.0), (184, 800, 1600), (120, 798, 1640), (-9, 795, 1630), (-49, 809, 1645), (-96, 850, 1662), (-73, 915, 1700)], small(G), loom=True),
        R('engine-throttle', 7, [('engine-down', 0.6), (-280, 660, 1830)], small(G)),
        R('engine-egr', 6, [('engine-row', 0.05), (190, 840, 1440)], small(G)),
        R('engine-back', 9, [('engine-row', 1.0), (-350, 760, 1380), (-350, 660, 1370), (-298, 580, 1390)], ()),
        R('engine-knock', 6, [('engine-back', 0.8), (-200, 540, 1370), (-80, 500, 1370)], ()),
        R('engine-crank', 6, [('engine-down', 0.9), (-385, 420, 1650)], small(G)),
        R('engine-pump', 8, [('engine-down', 0.8), (-420, 470, 1850)], mid(G)),
    ],
    'engine-wire-transaxle': [
        R('gear-top', 14, [(200, 640, 1690), (300, 610, 1700), (400, 600, 1690), (460, 560, 1640)], mid(G), clear=12),
        R('gear-front', 11, [('gear-top', 0.15), (180, 480, 1790), (230, 380, 1800)], mid(G)),
        R('gear-side', 8, [('gear-top', 0.9), (460, 480, 1560), (440, 420, 1430)], small(G)),
    ],
    'bumper-wire': [
        R('bumper-row', 13, [(560, 520, 2060), (300, 480, 2130), (60, 640, 2100), (-160, 610, 2110), (-330, 480, 2130), (-560, 500, 2060)], mid(G)),
        R('bumper-fog-left', 7, [('bumper-row', 0.0), (580, 420, 2090), (560, 372, 2112)], small(G)),
        R('bumper-fog-right', 7, [('bumper-row', 1.0), (-580, 420, 2090), (-560, 372, 2112)], small(G)),
        R('bumper-radar', 7, [('bumper-row', 0.42), (0, 618, 2135)], ()),
        R('bumper-day-left', 6, [('bumper-row', 0.0), (680, 420, 2020), (770, 380, 1960)], small(G)),
        R('bumper-day-right', 6, [('bumper-row', 1.0), (-680, 420, 2020), (-770, 380, 1960)], small(G)),
    ],
    'mount-wire': [R('mount-lead', 7, [(-560, 560, 1740), (-530, 600, 1690), (-500, 590, 1600)], small(G), True)],
    'cold-start-wire': [R('cold-lead', 7, [(560, 900, 1330), (590, 900, 1420), (585, 890, 1450)], mid(G), True)],
    # ------------------------------------------------ behind the dashboard
    'dash-wire': [
        R('dash-trunk', 26, [(560, 880, 1010), (450, 890, 1010), (250, 900, 1040), (60, 870, 1060), (-150, 890, 1060), (-400, 900, 1050), (-560, 900, 1000)], clear=15),
        R('dash-left', 22, [('dash-trunk', 0.0), (500, 760, 940), (560, 640, 930), (690, 520, 900)], big(), clear=13),
        R('dash-right', 18, [('dash-trunk', 1.0), (-660, 640, 960), (-690, 520, 900)], big(), clear=11),
        R('dash-floor', 20, [('dash-trunk', 0.4), (195, 640, 860), (190, 480, 800), (150, 480, 728), (100, 505, 690)], big(), clear=12),
        R('dash-junction', 14, [('dash-left', 0.25), (490, 700, 850), (500, 660, 800)], mid()),
        R('dash-body', 9, [('dash-left', 0.45), (600, 626, 915)], ()),
        R('dash-column', 10, [('dash-trunk', 0.18), (400, 880, 760), (380, 890, 640)], mid()),
        R('dash-meter-lead', 9, [('dash-trunk', 0.5), (30, 1010, 1110), (40, 1075, 1110)], mid()),
        R('dash-radio-lead', 10, [('dash-trunk', 0.55), (-205, 890, 860), (-215, 900, 820)], big(G)),
        R('dash-climate', 9, [('dash-floor', 0.3), (212, 520, 960), (200, 505, 985)], big()),
        R('dash-steering', 9, [('dash-trunk', 0.08), (430, 960, 1060), (344, 1010, 1100)], ()),
        R('dash-cage', 16, [('dash-right', 0.2), (-560, 570, 1000), (-563, 565, 960)], ()),
        R('dash-smart', 9, [('dash-right', 0.5), (-650, 640, 861)], ()),
        R('dash-blower', 7, [('dash-right', 0.35), (-440, 560, 1010)], small()),
        R('dash-level', 6, [('dash-trunk', 1.0), (-596, 858, 950)], ()),
        R('dash-wiper-relay', 7, [('dash-trunk', 0.72), (-190, 780, 905)], ()),
        R('dash-pedal', 6, [('dash-left', 0.2), (420, 700, 1000), (270, 640, 1080)], small()),
        R('dash-stop', 6, [('dash-trunk', 0.27), (260, 840, 1060), (325, 800, 1085)], small()),
        R('dash-console', 9, [('dash-floor', 0.9), (84, 620, 610), (76, 690, 440), (60, 730, 330)], mid()),
        R('dash-airbag-plug', 12, [('dash-floor', 0.7), (60, 470, 640), (10, 450, 636)], ()),
        R('dash-key-antenna', 5, [('dash-console', 0.35), (75, 598, 498)], ()),
        R('dash-switches', 7, [('dash-left', 0.1), (620, 840, 800), (623, 805, 740)], mid()),
    ],
    'dash-wire-top': [
        R('top-row', 10, [(610, 1045, 1000), (400, 1050, 1090), (150, 1045, 1150), (-97, 1035, 1135), (-400, 1055, 1090), (-610, 1045, 1000)], small()),
        R('top-left', 8, [('top-row', 0.0), (640, 960, 1010)], mid()),
    ],
    'dash-wire-airbag': [
        R('bag-lead', 7, [(-300, 880, 1075), (-400, 890, 1010), (-560, 940, 1000), (-590, 940, 1010)], mid(Y)),
        R('bag-glove', 6, [('bag-lead', 0.3), (-330, 905, 1010)], small(Y)),
    ],
    # ------------------------------------------------ floor
    'floor-wire': [
        R('floor-kick', 20, [(690, 470, 880), (664, 400, 820), (668, 330, 640)], big(), clear=12),
        # Below the rear step, beside the raised floor, and up beside the seat's hinge onto the wheel house: a reclined second row passes it.
        R('floor-sill', 20, [('floor-kick', 1.0), (672, 300, 300), (672, 300, -270), (706, 342, -420), (706, 342, -620), (700, 420, -830)], clear=12),
        R('floor-house', 18, [('floor-sill', 1.0), (712, 505, -985), (712, 580, -1080), (706, 672, -1180), (712, 735, -1310), (702, 930, -1450), (602, 1010, -1690)], clear=11),
        R('floor-up', 16, [('floor-house', 1.0), (600, 1215, -1770), (590, 1363, -1810), (520, 1490, -1770), (250, 1500, -1760)], big(), clear=10),
        R('floor-pillar', 9, [('floor-sill', 0.36), (700, 345, -100), (705, 470, -90), (712, 600, -80)], small()),
        R('floor-seat', 9, [('floor-sill', 0.22), (560, 290, 330), (400, 300, 250)], big(Y)),
        R('floor-tank', 7, [('floor-sill', 0.8), (600, 452, -660), (400, 452, -640), (60, 452, -640)], small()),
        R('floor-lamp', 10, [('floor-house', 0.95), (660, 960, -1800), (742, 905, -1900), (736, 905, -1964)], big()),
        R('floor-receiver', 6, [('floor-up', 0.2), (560, 1130, -1546)], ()),
        R('floor-tilt', 7, [('floor-house', 0.7), (600, 1180, -1450)], small()),
    ],
    'floor-wire-right': [
        R('right-kick', 18, [(-690, 470, 860), (-664, 400, 800), (-668, 330, 640)], big(), clear=11),
        R('right-sill', 18, [('right-kick', 1.0), (-672, 300, 300), (-672, 300, -270), (-706, 342, -420), (-706, 342, -620), (-700, 420, -830)], clear=11),
        R('right-house', 16, [('right-sill', 1.0), (-712, 505, -985), (-712, 580, -1080), (-706, 672, -1180), (-712, 735, -1310), (-702, 930, -1450), (-606, 990, -1620), (-600, 1000, -1760)], clear=10),
        R('right-up', 9, [('right-house', 1.0), (-590, 1215, -1840), (-560, 1420, -1810), (-520, 1490, -1700)], small()),
        R('right-lamp', 9, [('right-house', 1.0), (-742, 905, -1900), (-736, 905, -1964)], big()),
        R('right-battery', 8, [('right-house', 0.95), (-690, 880, -1840), (-735, 740, -1990), (-600, 640, -2060), (-500, 560, -2110), (-250, 500, -2110)], mid()),
        R('right-seat', 9, [('right-sill', 0.22), (-560, 290, 330), (-400, 300, 250)], big(Y)),
        R('right-pillar', 9, [('right-sill', 0.36), (-700, 345, -100), (-705, 470, -90), (-712, 600, -80)], small()),
        R('right-key', 5, [('right-house', 0.02), (-600, 452, -900), (-430, 452, -960), (-300, 452, -1040), (-240, 432, -1170)], ()),
    ],
    'seat-wire-middle': [R('middle-lead', 7, [(-430, 400, -480), (-300, 400, -520), (-200, 420, -600)], small(Y), True)],  # The one below the driver's seat moves with it: assemblies/front-seats
    # ------------------------------------------------ roof
    'roof-wire': [
        R('roof-pillar', 9, [(648, 1118, 985), (632, 1130, 880), (610, 1195, 835), (590, 1318, 610), (545, 1405, 420)], mid()),
        R('roof-main', 9, [('roof-pillar', 1.0), (440, 1480, 200), (250, 1500, 80), (70, 1484, 110)]),
        R('roof-map', 8, [('roof-main', 1.0), (20, 1478, 170)], big()),
        R('roof-vanity-left', 5, [('roof-main', 0.35), (336, 1475, 270)], small()),
        R('roof-vanity-right', 5, [('roof-main', 1.0), (-200, 1500, 200), (-336, 1475, 270)], small()),
        R('roof-lamp', 6, [('roof-main', 0.7), (200, 1545, -200), (90, 1565, -500)], small()),
        R('roof-camera', 6, [('roof-map', 0.5), (40, 1440, 440)], small()),
    ],
    # ------------------------------------------------ doors
    'front-door-wire-left': [
        R('fdl-trunk', 13, [(820, 740, 880), (775, 690, 815), (772, 640, 640), (775, 465, 540), (775, 455, 220)], big()),
        R('fdl-switch', 9, [('fdl-trunk', 0.42), (748, 745, 668)], big()),
        R('fdl-lock', 7, [('fdl-trunk', 1.0), (785, 520, 60), (806, 640, 25)], mid(G)),
        R('fdl-speaker', 6, [('fdl-trunk', 0.3), (790, 655, 745)], small()),
        R('fdl-mirror', 7, [('fdl-trunk', 0.5), (795, 850, 810), (800, 885, 824)], mid()),
        R('fdl-window', 7, [('fdl-trunk', 0.32), (792, 640, 725), (758, 592, 700)], small(G)),
        R('fdl-lamp', 5, [('fdl-lock', 0.5), (765, 480, 230), (760, 430, 240)], small()),
    ],
    'rear-door-wire-left': [
        R('rdl-trunk', 10, [(810, 640, -190), (768, 560, -262), (772, 470, -380), (772, 455, -520)], big()),
        R('rdl-lock', 7, [('rdl-trunk', 1.0), (772, 470, -860), (752, 640, -1060), (750, 780, -1090)], mid(G)),
        R('rdl-speaker', 6, [('rdl-trunk', 0.4), (760, 630, -270)], small()),
        R('rdl-window', 7, [('rdl-trunk', 0.5), (740, 545, -350)], small(G)),
    ],
    'tailgate-wire': [
        R('gate-hinge', 12, [(-462, 1436, -1856), (-500, 1414, -1870), (-540, 1350, -1900), (-572, 1300, -1930), (-582, 1130, -2018)], mid()),
        R('gate-down', 12, [('gate-hinge', 1.0), (-545, 960, -2100), (-200, 850, -2142)]),
        R('gate-lock', 8, [('gate-down', 1.0), (-90, 800, -2140)], mid(G)),
        R('gate-camera', 6, [('gate-down', 1.0), (0, 900, -2140), (98, 1000, -2130)], ()),
        R('gate-plate', 6, [('gate-down', 1.0), (-165, 940, -2150)], small()),
        R('gate-stop', 6, [('gate-hinge', 0.03), (-440, 1430, -1874), (-430, 1441, -1896), (-300, 1455, -1945), (-190, 1456, -1955), (-133, 1458, -1990)], small(), through=('tailgate-inner-frame',)),
    ],
    # ------------------------------------------------ small ones, and the antenna's
    'cruise-switch-wire': [R('cruise-lead', 5, [(300, 912, 470), (330, 900, 455), (380, 902, 460)], small())],
    'shift-lamp-wire': [R('shift-lead', 4, [(60, 780, 670), (62, 800, 700), (62, 822, 690)], small())],
    'antenna-cord': [
        R('cord-dash', 6, [(-110, 920, 800), (-200, 930, 1060), (-420, 915, 1080), (-600, 960, 1040), (-655, 1060, 1040)], small(G)),
        R('cord-dash-usb', 5, [('cord-dash', 0.2), (-215, 860, 840)], small(B)),
    ],
    'antenna-cord-roof': [R('cord-roof', 6, [(-658, 1110, 1030), (-650, 1200, 870), (-605, 1330, 610), (-560, 1412, 430), (-500, 1490, 100), (-470, 1520, -580), (-460, 1500, -1220), (-470, 1470, -1720), (-452, 1405, -1790), (-370, 1350, -1930)], small(G))],
}
for wire, short in (('front-door-wire', 'fd'), ('rear-door-wire', 'rd')):
    WIRES[f'{wire}-right'] = [Run(run.name.replace(f'{short}l', f'{short}r'), run.thick, [(run.via[0][0].replace(f'{short}l', f'{short}r'), run.via[0][1])] + flip(run.via[1:]) if isinstance(run.via[0][0], str) else flip(run.via), run.end) for run in WIRES[f'{wire}-left']]

# Up the windshield's pillars, between steel and cover, where the 6 mm grid of `room.py` finds no way and leads the wires through the cabin. So these
# pieces are drawn by hand: how many of the run's first places stay, the places by hand, and from which of its own ones on the rest stays.
_PILLAR = [(653, 1130, 985), (655, 1178, 892), (651, 1207, 852), (650, 1221, 800), (643, 1239, 738), (627, 1273, 670), (619, 1286, 620), (612, 1305, 580), (606, 1326, 540), (603, 1338, 500), (602, 1358, 470), (594, 1384, 438), (577, 1404, 408)]
BY_HAND = {
    'roof-pillar': (3, _PILLAR, None),
    'roof-main': (None, [(577, 1404, 408), (558, 1417, 376), (533, 1424, 356)], 3),
    'cord-roof': (1, [(-x, y, z) for x, y, z in _PILLAR] + [(-574, 1416, 370)], -1),
}


def by_hand(name, line):
    if name not in BY_HAND:
        return line
    front, places, rear = BY_HAND[name]
    if name == 'cord-roof':
        rear = next(k for k, p in enumerate(line) if p[2] < 330 and k > 8)
    return [*(line[:front] if front else []), *places, *(line[rear:] if rear else [])]
