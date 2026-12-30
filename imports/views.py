"""
Draws a borrowed scan or CAD file straight from six sides, 3 px per mm with lines every 50 mm, so that places and diameters can be read off:

    blender -b --factory-startup -P imports/views.py -- <file.stl> <placement.json> [degrees to turn around the car's left] [x,y,z of the middle]

`placement.json`: { "turn": 3 x 3, "move": [x, y, z] }, from the file's millimeters to the car's [left, up, front], as in imports/shapes.json. Turn it
until its box, which is printed, gets smallest: then it's in its own frame. In every picture the middle of 1,500 x 1,100 is 0, 0.
The pictures go to private/compare/views/. They show others' work, so they stay there.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

file, placement, *rest = sys.argv[sys.argv.index('--') + 1:]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../private/compare/views')
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.stl_import(filepath=os.path.abspath(file))
thing = bpy.context.object
with open(placement, encoding='utf8') as told:
    place = json.load(told)
to_car = Matrix(place['turn']).to_4x4()
to_car.translation = Vector(place['move'])
# Blender's axes here: x to the car's left, y to its rear, z up.
stand = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
thing.data.transform(stand @ to_car)
verts = [v.co for v in thing.data.vertices]
middle = stand @ Vector([float(v) for v in rest[1].split(',')]) if len(rest) > 1 else Vector([(min(v[k] for v in verts) + max(v[k] for v in verts)) / 2 for k in range(3)])
thing.data.transform(Matrix.Rotation(math.radians(float(rest[0]) if rest else 0), 4, 'X') @ Matrix.Translation(-middle))
thing.matrix_world = Matrix.Identity(4)
print('BOX', [[round(edge(v.co[k] for v in thing.data.vertices), 1) for edge in (min, max)] for k in range(3)])
scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
scene.render.resolution_x, scene.render.resolution_y = 1500, 1100
shading = scene.display.shading
shading.light, shading.show_cavity, shading.cavity_type = 'MATCAP', True, 'BOTH'
eye = bpy.data.objects.new('eye', bpy.data.cameras.new('eye'))
scene.collection.objects.link(eye)
scene.camera = eye
eye.data.type, eye.data.ortho_scale, eye.data.clip_end = 'ORTHO', 500, 5000
lines = bpy.data.objects.new('lines', bpy.data.meshes.new('lines'))
scene.collection.objects.link(lines)
for name, turn in {'top': (0, 0, 0), 'front': (90, 0, 0), 'rear': (90, 0, 180), 'left': (90, 0, 90), 'right': (90, 0, -90), 'bottom': (180, 0, 0)}.items():
    eye.rotation_euler = [math.radians(a) for a in turn]
    way = eye.rotation_euler.to_matrix()
    eye.location = way @ Vector((0, 0, 1500))
    flat, faces = [], []
    for k in range(-5, 6):
        for a, b in (((k * 50 - 0.15, -190), (k * 50 + 0.15, 190)), ((-260, k * 50 - 0.15), (260, k * 50 + 0.15))):
            faces.append(tuple(range(len(flat), len(flat) + 4)))
            flat += [way @ Vector((x, y, 1000)) for x, y in ((a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1]))]
    lines.data.clear_geometry()
    lines.data.from_pydata(flat, [], faces)
    scene.render.filepath = os.path.join(out, f'{name}.png')
    bpy.ops.render.render(write_still=True)
