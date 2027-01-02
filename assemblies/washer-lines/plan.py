"""
The ways of the washers' hoses, for `uv run blender/room.py routes assemblies/washer-lines/plan.py`. In the car's millimeters.

The catalog's drawings 852869F and 852870 say what connects to what, how long each piece is (`L=` in its notes), and roughly where it goes: the front one up the right
side of the bay, over the hood's right hinge, and along the hood's rear edge to both nozzles, as a photo of this car shows. The rear one through the cowl's right end,
down the front pillar, along the right sill, up the rear pillar, and over the tailgate's right hinge. Places between are guesses, chosen so that the lengths come out.
"""
from dataclasses import dataclass


@dataclass
class Run:
    name: str
    radius: float
    via: list
    skip: tuple = ()


FRONT, REAR = (-588, 350, 1870), (-632, 345, 1875)  # below the pumps' pipes, which look down
HOOD_LOW, HOOD_HIGH = (-668, 900, 1345), (-640, 992, 1372)  # below and above the right hinge
NOZZLE = 366  # both, from the car's middle: +- 6, off a photo of this car's open hood, by nozzle.py
GATE_LOW, GATE_HIGH = (-430, 1492, -1788), (-430, 1468, -1850)  # over the tailgate's right hinge

WIRES = {
    'front': [
        Run('washer-hose-front-1', 4.8, [FRONT, (-600, 344, 1838), (-616, 430, 1812), (-655, 640, 1788)]),
        Run('washer-hose-front-2', 3.5, [(-655, 690, 1784), (-668, 800, 1600), HOOD_LOW]),
        # Under the hood's felt and back, by the photo and by how long the piece is.
        Run('washer-hose-front-3', 3.5, [HOOD_HIGH, (-590, 996, 1425), (-600, 962, 1560), (-590, 929, 1636), (-500, 932, 1640), (-501, 960, 1556), (-512, 980, 1490), (-530, 982, 1455), (-566, 980, 1400), (-568, 990, 1394), (-556, 1006, 1398), (-530, 1020, 1418), (-508, 1033, 1435), (-500, 1027, 1452)]),
        # From here on in the hollow between the hood's two sheets, whose lower one leaves 24 mm, and 12 over the nozzles.
        Run('washer-hose-front-4', 3.5, [(-478, 1030, 1452), (-440, 1032, 1485), (-391, 1033, 1500), (-340, 1034, 1503), (-222, 1033, 1505)]),
    ],
    'front 5': [  # one key each, so that they keep clear of each other
        Run('washer-hose-front-5', 3.5, [(-196, 1027, 1500), (-160, 1027, 1499), (-140, 1028, 1487), (-160, 1030, 1474), (-290, 1034, 1466), (-328, 1037, 1460), (-NOZZLE + 21, 1037, 1460)]),
    ],
    'front 6': [  # one key each, so that they keep clear of each other
        Run('washer-hose-front-6', 3.5, [(-196, 1036, 1512), (0, 1035, 1510), (250, 1032, 1500), (340, 1033, 1502), (395, 1032, 1500), (430, 1030, 1490), (590, 1018, 1440)]),
    ],
    'front 7': [  # one key each, so that they keep clear of each other
        Run('washer-hose-front-7', 3.5, [(600, 1016, 1430), (520, 1028, 1452), (430, 1038, 1456), (NOZZLE + 21, 1037, 1460)]),
    ],
    'rear': [
        Run('washer-hose-rear-1', 4.8, [REAR, (-648, 340, 1838), (-668, 430, 1800), (-690, 600, 1780)]),
        Run('washer-hose-rear-2', 4.8, [(-690, 650, 1776), (-672, 704, 1696), (-690, 780, 1560), (-690, 850, 1300), (-690, 850, 1190)]),
        # Down between the wheel's house and the footwell, as narrow.
        Run('washer-hose-rear-3', 3.5, [(-690, 850, 1140), (-691, 769, 1099), (-691, 661, 1049), (-691, 619, 1032), (-691, 577, 1022), (-691, 487, 1013), (-691, 451, 1004), (-691, 399, 965), (-693, 361, 920), (-694, 340, 873), (-696, 331, 840), (-702, 322, 747), (-703, 319, 453), (-703, 320, 93), (-690, 330, -700), (-690, 420, -1090), (-650, 640, -1400)], ('body-shell',)),
        # Up between the quarter panel and the shell, 20 mm apart there. The finder's cubes of 6 mm see no way through, so it's told each step of it, and may pass both.
        Run('washer-hose-rear-5', 3.5, [(-650, 720, -1440), (-709, 689, -1482), (-745, 680, -1505), (-790, 680, -1523), (-836, 686, -1538), (-858, 706, -1562), (-866, 738, -1602), (-866, 772, -1630), (-862, 805, -1645), (-838, 931, -1650), (-788, 1000, -1648), (-764, 1050, -1645), (-736, 1100, -1645), (-716, 1150, -1645), (-700, 1200, -1645), (-683, 1250, -1650), (-665, 1300, -1665), (-650, 1340, -1685), (-638, 1370, -1700), (-622, 1395, -1712), (-560, 1446, -1716), (-514, 1477, -1729), (-474, 1498, -1727), (-446, 1506, -1733), (-431, 1507, -1750), GATE_LOW], ('body-shell', 'side-panel-right', 'rear-wheel-liner-right')),
        Run('washer-hose-rear-6', 3.5, [GATE_HIGH, (-426, 1463, -1884), (-300, 1440, -1900), (-30, 1446, -1935)]),
        Run('washer-hose-rear-7', 3.5, [(-6, 1449, -1938), (30, 1452, -1944), (70, 1455, -1960), (83.5, 1455, -1978)]),
    ],
}
