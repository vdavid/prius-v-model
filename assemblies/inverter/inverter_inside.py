"""
What sits in the inverter's box: the power module with its driver board, the current sensors with their wires, the board that commands both motors,
and the fuse of the air conditioning's compressor. build.py calls `add`.

In the inverter's own frame (`INV` in build.py): x to the car's left, y to the rear, z up. The order and outlines are by the catalog's drawings
84F934A, 84F936, and 84G140A, whose scale is the box itself. **It shows how it's built, and nobody can check a single size**: `show` in the parts list.
"""
import math

from mathutils import Matrix, Vector

from bay import part, pillow, toward
from kit import Geo, box, circle, fillet, rect, revolve, slab, tube

BOARD, CHIP, WHITE, COPPER, ALU, GRAY = 'plastic-blue-dark', 'plastic-black', 'plastic-white', 'copper', 'aluminum-machined', 'plastic-gray'
I = lambda x=0, y=0, z=0: Matrix.Translation((x, y, z))
UP = I()


def board(geo, outline, z, chips, thick=1.6):
    """A circuit board with its parts: (x, y, wide, long, high, material)."""
    slab(geo, BOARD, [Vector(p) for p in outline], thick, I(0, 0, z), (), 0.1)
    for x, y, w, l, h, mat in chips:
        box(geo, mat, x - w / 2, x + w / 2, y - l / 2, y + l / 2, z + thick - 0.05, z + thick + h, 0.5)


def power_module():
    """Transistors under a white frame, right on the cooler, with copper ends for six wires to the motors, and their driver board on top."""
    g = Geo()
    pillow(g, WHITE, UP, rect(-118, 104, -88, 32, 5), -0.6, 17, edge=1.5)
    for k in range(6):
        x = -52 + 22 * k + (14 if k > 2 else 0)
        slab(g, COPPER, rect(-7, 7, 0, 21, 1.5), 1.6, I(x, 30, 12), [circle(0, 14, 3, 14)], 0.2)
        box(g, WHITE, x - 9, x + 9, 30, 50, -0.5, 11.8, 1)
    for k in range(4):
        slab(g, COPPER, rect(-6, 6, -13, 0, 1.5), 1.6, I(-100 + 20 * k, -88, 9), [circle(0, -7, 2.7, 14)], 0.2)
    chips = [(-92 + 34 * k, -8 + 20 * j, 11, 11, 8, WHITE if j else CHIP) for k in range(6) for j in range(2)] + [(-96 + 27 * k, -62, 14, 9, 2.4, CHIP) for k in range(7)] + [(-100 + 13 * k, -36, 5, 3, 1.4, GRAY) for k in range(15)] + [(-60, -76, 34, 8, 7, WHITE), (60, -76, 26, 8, 7, WHITE)]
    board(g, rect(-114, 100, -84, 28, 3), 19, chips)
    for x in (-108, 94):
        for y in (-78, 22):
            revolve(g, ALU, [(0, 16.5), (3.4, 16.5), (3.4, 19), (0, 19)], I(x, y, 0), 16)
            revolve(g, 'steel-zinc-plated', [(0, 20.6), (3.6, 20.6), (3.6, 23), (0, 23)], I(x, y, 0), 16)
    g.details.update(['plug'])
    return g


def current_sensor():
    """A black bar with a ring around each of the wires to the motors. A magnet field in the ring says how much flows."""
    g = Geo()
    outline = fillet([Vector(p) for p in ((-66, 38), (88, 38), (88, 58), (-66, 58))], 4, 3)
    slab(g, CHIP, outline, 13, I(0, 0, 30), [circle(-52 + 22 * k + (14 if k > 2 else 0), 48, 6.2, 20) for k in range(6)], 0.8)
    for k in range(6):
        x = -52 + 22 * k + (14 if k > 2 else 0)
        revolve(g, COPPER, [(0, 13.8), (4.6, 13.8), (4.6, 50), (0, 50)], I(x, 48, 0), 20)
        slab(g, COPPER, rect(-7, 7, -6, 14, 2), 1.8, I(x, 48, 50), [circle(0, 8, 2.8, 14)], 0.2)
    box(g, WHITE, 90, 104, 40, 54, 31, 42, 1)
    for x in (-73, 95):
        revolve(g, CHIP, [(2.8, 30), (6, 30), (6, 36), (2.8, 36)], I(x, 60 if x > 0 else 48, 0), 18)
    g.details.update(['plug'])
    return g


def sensor_wire():
    """The flat bundle from the current sensors and the power module up to the big board."""
    g = Geo()
    for k in range(5):
        d = 2.1 * k - 4.2
        tube(g, 'wire-blue' if k % 2 else 'plastic-white', [(103, 47 + d * 0.8, 36), (112, 46 + d, 38), (122, 38 + d * 0.5, 44), (124 + d * 0.3, 10 + d, 50), (122 + d * 0.3, -30 + d, 53), (112, -52 + d, 56)], 0.9, 4, 6)
    box(g, WHITE, 104, 109, 41, 53, 31, 42, 0.8)
    box(g, WHITE, 104, 114, -59, -45, 52, 60, 0.8)
    for y in (20, -20):
        box(g, CHIP, 118, 129, y - 2, y + 2, 47.5, 55, 0.5)
    g.details.update(['tie', 'plug'])
    return g


def motor_computer():
    """The board that turns the driver's wish into three waves for each motor, on a tin frame with four legs."""
    g = Geo()
    slab(g, 'steel-galvanized', [Vector(p) for p in ((-116, -90), (112, -90), (112, -44), (150, -44), (150, 8), (-116, 8))], 1.4, I(0, 0, 60), [[Vector(p) for p in ((-96, -78), (96, -78), (96, -4), (-96, -4))]], 0.2)
    for x, y in ((-112, -86), (108, -86), (-112, 4), (146, 4)):
        box(g, 'steel-galvanized', x - 4, x + 4, y - 0.8, y + 0.8, 0, 60.2, 0.3)
        slab(g, 'steel-galvanized', rect(-6, 6, -7, 7, 2), 1.4, I(x, y + (6 if y < 0 else -6), -0.8), (), 0.2)
    chips = [(-70, -30, 22, 22, 2.4, CHIP), (-20, -40, 20, 20, 2.4, CHIP), (34, -30, 26, 26, 2.6, CHIP), (72, -60, 12, 12, 9, GRAY), (72, -40, 12, 12, 9, GRAY), (72, -20, 12, 12, 9, GRAY)] + [(-96 + 16 * k, -74, 8, 5, 1.8, CHIP) for k in range(11)] + [(-84 + 14 * k, -10, 5, 3, 1.4, GRAY) for k in range(10)]
    board(g, rect(-112, 104, -86, 4, 3), 63.5, chips)
    # Its socket reaches to the big plug in the box's right wall.
    box(g, CHIP, -138, -104, -84, -20, 60, 80, 1.5)
    for k in range(8):
        for j in range(3):
            box(g, 'steel-bare', -146, -137.8, -78 + 7.2 * k - 0.5, -78 + 7.2 * k + 0.5, 64 + 5.4 * j, 65 + 5.4 * j, 0)
    for x in (-106, 98):
        for y in (-80, -2):
            revolve(g, 'steel-zinc-plated', [(0, 65), (3.4, 65), (3.4, 67.4), (0, 67.4)], I(x, y, 0), 16)
            revolve(g, ALU, [(0, 61.2), (3, 61.2), (3, 63.6), (0, 63.6)], I(x, y, 0), 16)
    g.details.update(['plug'])
    return g


def fuse():
    """A ceramic tube between two flat ends with holes."""
    g, place = Geo(), toward((-118, 35, 66), (0, 1, 0), (0, 0, 1))
    revolve(g, WHITE, [(0, -12), (6.6, -12), (6.6, 12), (0, 12)], place, 28)
    for s in (1, -1):
        revolve(g, COPPER, [(0, 11.8), (7, 11.8), (7, 16), (0, 16)] if s > 0 else [(0, -16), (7, -16), (7, -11.8), (0, -11.8)], place, 28)
        slab(g, COPPER, fillet([Vector(p) for p in ((-6, 0), (6, 0), (6, 15), (-6, 15))], 4, 3), 1.6, I(-118, 35 + s * 15.5, 65.2) @ Matrix.Rotation(0 if s > 0 else math.pi, 4, 'Z'), [circle(0, 9, 2.8, 14)], 0.2)
    return g


def add(root, frame):
    part('inverter-power-module', root, (-6, -28, 10), power_module(), under=frame, out=[0, 0.05, 0])
    part('inverter-current-sensor', root, (10, 48, 36), current_sensor(), under=frame, out=[0, 0.08, -0.03])
    part('inverter-sensor-wire', root, (120, 0, 50), sensor_wire(), under=frame, out=[0.05, 0.09, 0])
    part('inverter-motor-computer', root, (0, -40, 64), motor_computer(), under=frame, out=[0, 0.12, 0])
    part('inverter-compressor-fuse', root, (-118, 35, 66), fuse(), under=frame, out=[-0.03, 0.26, -0.03])


MEANT = [
    ('inverter-motor-computer', 'inverter-power-module'), ('inverter-power-module', 'inverter-housing$'), ('inverter-motor-computer', 'inverter-housing$'), ('inverter-motor-computer', 'inverter-control-plug$'), ('inverter-sensor-wire', 'inverter-current-sensor'), ('inverter-sensor-wire', 'inverter-motor-computer'),
    ('inverter-current-sensor', 'inverter-power-module'), ('inverter-current-sensor', 'generator-cable$'), ('inverter-current-sensor', 'motor-cable$'),
]
