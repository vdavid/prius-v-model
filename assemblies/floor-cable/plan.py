"""
The way of the thick cable under the car, for `uv run blender/room.py routes assemblies/floor-cable/plan.py`. In the car's millimeters.

Where it goes comes from the catalog's drawing 827441C, whose camera was fitted to the car (`uv run blender/drawing.py`), so each of its points
is a ray: good to 50 mm across the view, and the height comes from what the cable must lie on. Between the axles NHTSA's photo from below (101) shows the
American car's cable on the same line, x -315 from z 650 to -100.
"""
from dataclasses import dataclass


@dataclass
class Run:
    name: str
    radius: float
    via: list
    skip: tuple = ()


OWN = ('high-voltage-cable',)
PLATE = (-70, 409, 885)  # where it comes through the tunnel's roof: three nuts from below
BATTERY = (-22, 414, 640)  # in the hood on the battery's front, whose poles are at z 556
CABIN = (-392, 443, -640)  # the hole behind the front seats, under the second row
TRAY = [(262, 652, 1192), (150, 636, 1192), (20, 634, 1184), (-76, 636, 1178)]  # the long black channel on the wall behind the engine

WIRES = {
    'high-voltage': [
        Run('orange-down', 11.5, [(262, 743, 1420), (262, 712, 1330), TRAY[0]], OWN),
        Run('orange-tray', 19, TRAY),
        Run('orange-tunnel', 11.5, [TRAY[-1], (-120, 530, 1150), (-140, 440, 1010), (-120, 370, 930)]),
        Run('orange-cabin', 11.5, [(-60, 432, 850), (-98, 430, 770), (-60, 430, 706), BATTERY], ('cabin-carpet',)),
    ],
    'low-voltage': [
        Run('black-out', 11, [(-120, 372, 930), (-172, 318, 892), (-196, 236, 880), (-262, 230, 862), (-315, 238, 760)]),
        Run('black-floor', 8, [(-315, 238, 760), (-315, 238, 330), (-315, 238, -100), (-325, 238, -300), (-388, 408, -470), (-392, 425, -640)]),
        Run('black-cabin', 6.5, [(-392, 457, -640), (-400, 451, -800), (-510, 451, -1040), (-524, 560, -1290), (-518, 720, -1500), (-520, 730, -1640), (-545, 540, -1650), (-548, 500, -1790), (-538, 516, -1960)], ('cabin-carpet',)),
    ],
    'engine-room': [
        Run('black-fuse-box', 5.5, [(130, 690, 1200), (300, 640, 1260), (440, 570, 1300), (560, 610, 1440), (580, 725, 1475)], OWN),
    ],
}
