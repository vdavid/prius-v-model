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
        Run('washer-hose-front-3', 3.5, [HOOD_HIGH, (-590, 996, 1425), (-600, 962, 1560), (-590, 929, 1636), (-500, 932, 1640), (-505, 1000, 1500), (-500, 1027, 1452)]),
        # From here on in the hollow between the hood's two sheets, whose lower one leaves 24 mm, and 12 over the nozzles.
        Run('washer-hose-front-4', 3.5, [(-478, 1030, 1452), (-440, 1032, 1485), (-391, 1033, 1500), (-340, 1034, 1503), (-222, 1033, 1505)]),
    ],
    'front 5': [  # one key each, so that they keep clear of each other
        Run('washer-hose-front-5', 3.5, [(-196, 1027, 1500), (-168, 1027, 1498), (-150, 1028, 1486), (-168, 1030, 1474), (-290, 1034, 1466), (-328, 1043, 1460), (-NOZZLE + 21, 1041, 1460)]),
    ],
    'front 6': [  # one key each, so that they keep clear of each other
        Run('washer-hose-front-6', 3.5, [(-196, 1036, 1512), (0, 1035, 1510), (250, 1032, 1500), (340, 1033, 1502), (395, 1032, 1500), (430, 1030, 1490), (590, 1018, 1440)]),
    ],
    'front 7': [  # one key each, so that they keep clear of each other
        Run('washer-hose-front-7', 3.5, [(600, 1016, 1430), (520, 1028, 1452), (430, 1038, 1456), (NOZZLE + 21, 1041, 1460)]),
    ],
    'rear': [
        Run('washer-hose-rear-1', 4.8, [REAR, (-648, 340, 1838), (-668, 430, 1800), (-690, 600, 1780)]),
        Run('washer-hose-rear-2', 4.8, [(-690, 650, 1776), (-672, 704, 1696), (-690, 780, 1560), (-690, 850, 1300), (-690, 850, 1190)]),
        Run('washer-hose-rear-3', 3.5, [(-690, 850, 1140), (-690, 640, 1040), (-690, 345, 940), (-680, 334, 840), (-690, 330, 0), (-690, 330, -700), (-690, 420, -1090), (-650, 640, -1400)]),
        Run('washer-hose-rear-5', 3.5, [(-650, 720, -1440), (-855, 780, -1645), (-700, 1230, -1655), (-610, 1400, -1720), (-520, 1490, -1740), (-460, 1500, -1722), (-432, 1503, -1740), GATE_LOW]),
        Run('washer-hose-rear-6', 3.5, [GATE_HIGH, (-426, 1463, -1884), (-300, 1440, -1900), (-30, 1446, -1935)]),
        Run('washer-hose-rear-7', 3.5, [(-6, 1449, -1938), (30, 1452, -1944), (70, 1455, -1960), (83.5, 1455, -1978)]),
    ],
}
