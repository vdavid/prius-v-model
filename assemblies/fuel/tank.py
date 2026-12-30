"""
The tank's shape: a line around it, read off a photo of a used Prius Plus tank from above (77100-47131), laid onto NHTSA's views from below, and heights over it.
All in the car's millimeters: [to the left, to the front], heights from the ground. `python` in Blender only (mathutils).
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../blender'))
import field  # noqa: E402


def px(x, z):
    """From the photo's pixels, as blender/grid.sh numbers them, to the car. The scale is the tank's width in NHTSA's three photos (1,037 ± 15)."""
    return np.array([530 - (x - 75) * 0.709, -430 - (z - 65) * 0.708])


LINE = field.smooth([px(*p) for p in (
    (75, 500), (85, 380), (110, 270), (160, 180), (210, 120), (290, 78), (370, 65), (480, 68), (600, 78), (740, 100), (900, 120), (1060, 135), (1180, 150), (1250, 172), (1300, 205),
    (1335, 255), (1370, 320), (1420, 375), (1470, 420), (1515, 480), (1537, 560), (1530, 650), (1495, 730), (1440, 790), (1370, 822), (1290, 815), (1200, 800), (1100, 775), (1000, 765),
    (900, 770), (800, 795), (720, 815), (620, 828), (500, 820), (400, 800), (300, 770), (200, 715), (130, 650), (90, 580))], 8)
BOTTOM, WALL, ROUND = 195.0, 5.0, 125
PUMP = px(875, 385)
CONES = [px(565, 540), px(1110, 560)]
PADS = [px(300, 520), px(615, 340), px(1122, 310), px(1370, 615)]
VENT = px(840, 640)
# Where the exhaust runs under it, and the two bands.
WAY = np.array([[-60, -300], [-95, -400], [-122, -520], [-152, -660], [-150, -760], [-130, -870], [-115, -1050]], float)
BANDS = [np.array([[234, -396], [246, -700], [259, -1140]], float), np.array([[-302, -390], [-299, -700], [-292, -985]], float)]
RIBS = [px(*p) for p in ()]
_a = lambda x, y: np.array([530 - (y - 155) / 2.206 / 346.8 * 1037, -430 - (x - 112) / 2.206 / 179 * 538])
RIBS = [np.array([_a(*p) for p in line]) for line in (((300, 185), (318, 325), (270, 330)), ((348, 185), (372, 275), (392, 300), (470, 210)), ((150, 270), (265, 325)), ((478, 245), (462, 300)))]
BOSS = np.array([72, -690])


def rounded(p):
    """0 at the edge, 1 where the tank is as thick as it gets."""
    d = np.minimum(field.off(p, LINE), ROUND) / ROUND
    return np.sqrt(np.maximum(0, 1 - (1 - d) ** 2))


def tunnel(p):
    return 1 - field.ramp(field.off(p, WAY, False), 64, 100)


def low(top):
    seam = BOTTOM + 0.45 * (top - BOTTOM)

    def height(p):
        e = rounded(p)
        # Photos from below show it thinner toward both ends. How much is by eye.
        y = BOTTOM + 60 * field.ramp(p[:, 0], 180, 560) + 40 * field.ramp(-p[:, 0], 260, 540)
        y = np.maximum(y, BOTTOM + 44 * tunnel(p))
        for c in CONES:
            y = np.maximum(y, BOTTOM + 58 * (1 - field.ramp(np.linalg.norm(p - c, axis=1), 24, 52)))
        for line in RIBS:
            y = y + 11 * (1 - field.ramp(field.off(p, line, False), 5, 15))
        for line in BANDS:
            y = y + 5 * (1 - field.ramp(field.off(p, line, False), 18, 26))
        y = y + 2.5 * (1 - field.ramp(np.abs(np.linalg.norm(p - BOSS, axis=1) - 42), 1, 4))
        return seam - (seam - y) * e
    return height


def high(top):
    seam = BOTTOM + 0.45 * (top - BOTTOM)

    def height(p):
        e = rounded(p)
        y = np.full(len(p), top)
        r = np.linalg.norm(p - PUMP, axis=1)
        y = y - 14 * (1 - field.ramp(r, 118, 142)) + 9 * (1 - field.ramp(r, 82, 90))
        for c in CONES:
            y = np.minimum(y, top - (top - BOTTOM - 58 - 14) * (1 - field.ramp(np.linalg.norm(p - c, axis=1), 26, 76)))
        # Two channels for lines run from the front left to the pump, and a small well.
        for line in ([(120, 175), (420, 205), (700, 290)], [(130, 225), (330, 290), (560, 325)]):
            y = y - 9 * (1 - field.ramp(field.off(p, np.array([px(*q) for q in line]), False), 7, 17))
        for spot, wide, deep in (((615, 690), 12, 22), ((1265, 360), 16, 20)):
            y = y - deep * (1 - field.ramp(np.linalg.norm(p - px(*spot), axis=1), wide * 0.6, wide * 1.6))
        y = y - 8 * (1 - field.ramp(np.linalg.norm(p - VENT, axis=1), 34, 48))
        return seam + (y - seam) * e
    return height


POINTS, FACES = field.mesh(LINE, (), 8, (1, 3, 6, 11, 18, 27, 38, 52, 66))


def holds(top):
    return field.volume(POINTS, FACES, low(top), high(top), WALL)
