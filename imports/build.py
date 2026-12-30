"""
Cleans the borrowed shapes of one model and writes them as one raw .glb, for blender/swap.mjs. Run by imports/build.sh.

Vertices end up in the frame of the shape's `in` node, in meters, y up. Nothing is thinned out: only doubled points, faces without an
area, and crumbs (loose bits with fewer triangles than `crumbs`) go.
"""
import json
import os
import sys

import bmesh
import bpy
from mathutils import Matrix

model, out = sys.argv[sys.argv.index('--') + 1:]
here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, 'shapes.json'), encoding='utf8') as file:
    shapes = {name: one for name, one in json.load(file).items() if one['model'] == model}
bpy.ops.wm.read_factory_settings(use_empty=True)
for name, one in shapes.items():
    whole = bmesh.new()
    for path in one['files']:
        full = os.path.join(here, '../private/imports', one['import'], path)
        bpy.ops.wm.stl_import(filepath=full)
        loaded = bpy.context.object
        whole.from_mesh(loaded.data)
        bpy.data.objects.remove(loaded)
    bmesh.ops.remove_doubles(whole, verts=whole.verts, dist=0.005)
    bmesh.ops.dissolve_degenerate(whole, edges=whole.edges, dist=0.001)
    whole.faces.ensure_lookup_table()
    seen, crumbs = set(), []
    for face in whole.faces:
        if face.index in seen:
            continue
        island, todo = [], [face]
        seen.add(face.index)
        while todo:
            at = todo.pop()
            island.append(at)
            for edge in at.edges:
                for other in edge.link_faces:
                    if other.index not in seen:
                        seen.add(other.index)
                        todo.append(other)
        if len(island) < one.get('crumbs', 0):
            crumbs += island
    bmesh.ops.delete(whole, geom=crumbs, context='FACES')
    # One row of the matrix per axis of the frame: `turn` × the file's millimeters + `move`.
    place = Matrix([[*row, move] for row, move in zip(one['turn'], one['move'])] + [[0, 0, 0, 1]])
    whole.transform(Matrix.Scale(0.001, 4) @ place)
    mesh = bpy.data.meshes.new(name)
    whole.to_mesh(mesh)
    whole.free()
    mesh.materials.append(bpy.data.materials.new(one['material']) if one['material'] not in bpy.data.materials else bpy.data.materials[one['material']])
    mesh.shade_auto_smooth(angle=0.6) if hasattr(mesh, 'shade_auto_smooth') else mesh.shade_smooth()
    thing = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(thing)
    if not hasattr(mesh, 'shade_auto_smooth'):
        mesh.set_sharp_from_angle(angle=0.6)
    size = [max(v.co[k] for v in mesh.vertices) - min(v.co[k] for v in mesh.vertices) for k in range(3)]
    print(f'{name}: {len(mesh.polygons):,} triangles, {len(crumbs)} of crumbs gone, {" x ".join(f"{1000 * v:.1f}" for v in size)} mm')
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_yup=False, export_texcoords=False, export_materials='EXPORT')
