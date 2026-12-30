"""
Where the engine sits, for every assembly that hangs on it. `ENGINE` leads from the engine's own axes into the frame of kit.py: x along the
cylinders from number 1 to the car's left, y up along the cylinders, z to the front, 0 on the head cover's rim in the middle of the plug wells.
The place, the lean, and the lift are in assemblies/spark-plug-area/layout.json.
"""
import json
import math
import os

from mathutils import Matrix

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assemblies/spark-plug-area/layout.json'), encoding='utf8') as file:
    PLACE = json.load(file)
_e = PLACE['engine']
_c, _s = math.cos(math.radians(_e['lean'])), math.sin(math.radians(_e['lean']))
_car = Matrix(((1, 0, 0, _e['x']), (0, _c, _s, _e['y'] + PLACE.get('lift', 0)), (0, -_s, _c, _e['z'] - PLACE['axle'] - PLACE.get('back', 0)), (0, 0, 0, 1)))
ENGINE = Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))) @ _car
SPACING = _e['bore']
BORES = 18  # the bores' axes, in front of the wells at the rim
CRANK = (-385, 10)  # y and z of the crankshaft's axis: 8 behind the bores
REAR = 328.7  # x of the face that meets the transaxle


def in_car(x, y, z):
    """A place on the engine in the car's axes: to the left, up, to the front, in mm."""
    return _car @ Matrix.Translation((x, y, z)).translation


def mounted(name, parent, frame, spot, out):
    """A node that never moves, at `spot` in `frame`, turned so that its own y looks along `out` and its x along the frame's x."""
    import kit
    from mathutils import Vector

    x = (frame.to_3x3() @ Vector((1, 0, 0))).normalized()
    y = (frame.to_3x3() @ Vector(out)).normalized()
    world = lambda v: Vector((-v.y, v.x, v.z))
    wanted = Matrix((world(x), world(y.cross(x)), world(y))).transposed()
    # Blender's y looks to the rear where the file's z looks to the front.
    above = kit.aimed.get(parent, Matrix.Identity(3))
    thing = kit.node(name, parent, frame @ Vector(spot))
    thing.rotation_euler = (above.transposed() @ wanted).to_euler()
    kit.aimed[name] = wanted
    return thing
