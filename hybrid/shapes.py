"""What fuse.py and sides.py share: loading, looking at a shape from straight sides with rulers on, and picking points there."""
import glob
import json
import os
import subprocess

import numpy as np
import trimesh

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(here)
raw = os.path.join(root, 'private/imports/ai-triposg/raw')

# side: (from where one looks, the axis to the right, the axis up)
SIDES = {'+x': ((1, 0, 0), (0, 0, -1), (0, 1, 0)), '-x': ((-1, 0, 0), (0, 0, 1), (0, 1, 0)), '+y': ((0, 1, 0), (1, 0, 0), (0, 0, -1)),
         '-y': ((0, -1, 0), (1, 0, 0), (0, 0, 1)), '+z': ((0, 0, 1), (1, 0, 0), (0, 1, 0)), '-z': ((0, 0, -1), (-1, 0, 0), (0, 1, 0))}


def made(name):
    """A shape as the model made it: 1 long, y up."""
    mesh = trimesh.load(os.path.join(raw, name + '.glb'), force='mesh')
    mesh.vertices = mesh.vertices @ np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]])
    return mesh


def placed(name, at):
    """A shape from several photos by Pixal3D, which is in the car's axes and millimeters already: solid.py made it. In mm from `at`, meters."""
    mesh = trimesh.load(os.path.join(root, 'private/imports/ai-pixal3d/solid', name + '.stl'), force='mesh')
    return local(mesh, at)


def local(mesh, at):
    """From the car's millimeters into those of a place that `place` gave."""
    mesh.vertices = (mesh.vertices - 1000 * at[:3, 3]) @ at[:3, :3]
    return mesh


def flat(at):
    return at.T.flatten().tolist()


def ours(model, nodes, about=None, skip=(), only=None):
    """Our own nodes in millimeters, in the car's axes, with the origin on the node `about`. Pieces by material."""
    text = subprocess.run(['node', os.path.join(here, 'ours.mjs'), model, json.dumps({'nodes': nodes, 'about': about or nodes[0], 'at': flat(place(model, about or nodes[0]))})], capture_output=True, text=True, check=True).stdout
    pieces = {}
    for one in json.loads(text):
        if one['material'] in skip or (only and one['material'] not in only):
            continue
        pieces.setdefault(one['material'], []).append(trimesh.Trimesh(np.array(one['points']).reshape(-1, 3), np.array(one['faces']).reshape(-1, 3)))
    return {name: trimesh.util.concatenate(many) for name, many in pieces.items()}


def pick(mesh, side, u, v, r=0):
    """The point that one sees at (u, v) from a side. With `r`, the middle of a ring there, so that the middle of a hole has the height of its rim."""
    way, right, up = (np.array(a, float) for a in SIDES[side])
    turn = np.linspace(0, 2 * np.pi, 24, endpoint=False) if r else [0]
    far = (mesh.vertices @ way).max() + np.linalg.norm(mesh.extents)
    at = np.array([(u + r * np.cos(t)) * right + (v + r * np.sin(t)) * up + far * way for t in turn])
    hit, ray, _ = mesh.ray.intersects_location(at, np.tile(-way, (len(at), 1)), multiple_hits=False)
    if not len(hit):
        raise SystemExit(f'nothing at {side} {u}, {v}')
    return u * right + v * up + np.median(hit @ way) * way


def picture(mesh, side, size=520, frame=None, light=None):
    from PIL import Image, ImageDraw
    way, right, up = (np.array(a, float) for a in SIDES[side])
    P = mesh.vertices if frame is None else frame
    lo, hi = np.array([(P @ right).min(), (P @ up).min()]), np.array([(P @ right).max(), (P @ up).max()])
    span = (hi - lo).max() * 1.06
    lo = (lo + hi) / 2 - span / 2
    u, v = np.meshgrid(lo[0] + (np.arange(size) + .5) / size * span, lo[1] + (size - .5 - np.arange(size)) / size * span)
    far = (mesh.vertices @ way).max() + np.linalg.norm(mesh.extents)
    at = u.reshape(-1, 1) * right + v.reshape(-1, 1) * up + far * way
    hit, ray, face = mesh.ray.intersects_location(at, np.tile(-way, (len(at), 1)), multiple_hits=False)
    normal, depth = mesh.face_normals[face], hit @ way
    lamp = right * -.4 + up * .6 + way * .7
    shade = .25 + .6 * np.clip(normal @ lamp, 0, 1) + .2 * (depth - depth.min()) / (np.ptp(depth) + 1e-9)
    if light is not None:
        shade = shade * (.35 + .65 * light[face])
    pixels = np.full(size * size, 120, np.uint8)
    pixels[ray] = np.clip(shade * 215, 0, 255)
    im = Image.fromarray(pixels.reshape(size, size)).convert('RGB')
    draw = ImageDraw.Draw(im)
    step = 10 ** np.floor(np.log10(span / 3))
    step *= 2 if span / step > 12 else 1 if span / step > 5 else .5
    for k in range(int(np.ceil(lo[0] / step)), int((lo[0] + span) / step) + 1):
        x = (k * step - lo[0]) / span * size
        draw.line((x, 0, x, size), fill=(70, 100, 150) if k else (200, 60, 40))
        draw.text((x + 2, 0), f'{k * step:g}', fill=(255, 235, 120))
    for k in range(int(np.ceil(lo[1] / step)), int((lo[1] + span) / step) + 1):
        y = size - (k * step - lo[1]) / span * size
        draw.line((0, y, size, y), fill=(70, 100, 150) if k else (200, 60, 40))
        draw.text((2, y - 11), f'{k * step:g}', fill=(255, 235, 120))
    names = {(1, 0, 0): 'x', (0, 1, 0): 'y', (0, 0, 1): 'z'}
    word = lambda a: ('-' if a.sum() < 0 else '') + names[tuple(int(abs(b)) for b in a)]
    draw.text((8, size - 14), f'from {side}: right is {word(right)}, up is {word(up)}', fill=(255, 255, 255))
    return im


def sheet(mesh, out, sides=('+z', '+x', '+y', '-z', '-x', '-y'), size=520):
    from PIL import Image
    im = Image.new('RGB', (3 * (size + 4), -(-len(sides) // 3) * (size + 4)))
    for k, side in enumerate(sides):
        im.paste(picture(mesh, side, size), (k % 3 * (size + 4), k // 3 * (size + 4)))
    im.save(out)


def place(model, node):
    """
    Where our millimeters count from, as a matrix in the car's meters: a node's pivot and its axes, plus the recipe's `from`. For a hybrid part that's where the build put it, since
    packing moves the origin of a node that has a mesh of its own.
    """
    drawn = os.path.join(root, 'blender/.out/drawn', os.path.basename(model))
    recipes = [one for one in (json.load(open(file, encoding='utf8')) for file in glob.glob(os.path.join(here, 'parts/*.json'))) if node in one['nodes'] and os.path.basename(one['model']) == os.path.basename(model)]
    if recipes and not os.path.exists(drawn):
        raise SystemExit(f"{node}: what we drew isn't here. Run blender/make.sh {os.path.basename(model)[:-4]}")
    code = f"const {{ open }} = await import({json.dumps(os.path.join(root, 'blender/gltf.mjs'))}); console.log(JSON.stringify((await open(process.argv[1])).nodes.get(process.argv[2]).getWorldMatrix()))"
    at = json.loads(subprocess.run(['node', '--input-type=module', '-e', code, drawn if recipes else model, node], capture_output=True, text=True, check=True).stdout)
    at = np.array(at).reshape(4, 4).T
    at[:3, :3] /= np.linalg.norm(at[:3, :3], axis=0)
    if recipes and recipes[0].get('axes') == 'car':
        at[:3, :3] = np.eye(3)
    at[:3, 3] += at[:3, :3] @ np.array(recipes[0].get('from', [0, 0, 0]) if recipes else [0, 0, 0]) / 1000
    return at


def neighbor(name, model, at, hybrid=True):
    """`node` in the same model, or `assembly:node` in another, in mm from `at`. Its hybrid, where it has one."""
    if ':' in name:
        folder, name = name.split(':')
        model = os.path.join(root, 'assemblies', folder, folder + '.glb')
    made = [trimesh.load(file, force='mesh') for file in glob.glob(os.path.join(root, 'private/imports/ai-triposg/parts', name + '.*.stl'))]
    if made and hybrid:
        mesh = trimesh.util.concatenate(made)
        own = place(model, name)
        mesh.vertices = mesh.vertices @ own[:3, :3].T + 1000 * own[:3, 3]
        return local(mesh, at)
    text = subprocess.run(['node', os.path.join(here, 'ours.mjs'), model, json.dumps({'nodes': [name], 'about': name, 'at': flat(at), 'asIs': hybrid})], capture_output=True, text=True, check=True).stdout
    return trimesh.util.concatenate([trimesh.Trimesh(np.array(one['points']).reshape(-1, 3), np.array(one['faces']).reshape(-1, 3)) for one in json.loads(text)])
