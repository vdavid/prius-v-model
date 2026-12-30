#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["trimesh==4.12.2", "numpy", "scipy", "pillow", "embreex", "networkx", "libigl", "scikit-image", "manifold3d", "fast-simplification"]
# ///
"""
Builds a hybrid part: hybrid/fuse.py hybrid/parts/front-caliper.json. What comes from where is in that file, and docs/hybrid.md explains it.

Each shape that the model made from a photo gets laid onto ours by landmarks, and counts only where its photo saw it. Elsewhere it's ours.
Where they meet, they blend. Then flat faces get flat, exact holes get cut, and our exact pieces are added as they are.
"""
import json
import os
import sys

import fast_simplification
import igl
import numpy as np
import trimesh
from scipy.ndimage import distance_transform_edt, gaussian_filter, label
from skimage.measure import marching_cubes

import shapes

recipe_file = sys.argv[1]
recipe = json.load(open(recipe_file, encoding='utf8'))
name = os.path.basename(recipe_file)[:-5]
out = os.path.join(shapes.root, 'private/imports/ai-triposg/parts')
os.makedirs(out, exist_ok=True)
h = recipe.get('voxel', 1.0)
unit = lambda v: np.array(v, float) / np.linalg.norm(v)

exact = recipe.get('exact', [])
pieces = shapes.ours(os.path.join(shapes.root, recipe['model']), recipe['nodes'], recipe.get('about'), recipe.get('leave_out', []))
base = trimesh.util.concatenate([mesh for material, mesh in pieces.items() if material not in exact])
kept = [mesh for material, mesh in pieces.items() if material in exact]
whole = trimesh.util.concatenate([base, *kept])


def lay(view):
    """The matrix from a made shape to ours. First turned, moved, and scaled as a whole, then stretched a little where many landmarks ask for it."""
    mesh = shapes.made(view['shape'])
    a, b, labels = [], [], []
    for label, (at, to) in view['fit'].items():
        a.append(shapes.pick(mesh, *at) if isinstance(at[0], str) else np.array(at, float))
        b.append(shapes.pick(whole, *to) if isinstance(to[0], str) else np.array(to, float))
        labels.append(label)
    a, b = np.array(a), np.array(b)
    ma, mb = a.mean(0), b.mean(0)
    u, s, vt = np.linalg.svd((a - ma).T @ (b - mb))
    d = np.diag([1, 1, np.sign(np.linalg.det(vt.T @ u.T))])
    turn = vt.T @ d @ u.T
    scale = (s * np.diag(d)).sum() / ((a - ma) ** 2).sum()
    p, q = (a - ma) @ turn.T * scale, b - mb
    stiff = view.get('stiff', 0.05) * (p ** 2).sum()
    stretch = np.linalg.solve(p.T @ p + stiff * np.eye(3), p.T @ q + stiff * np.eye(3)).T
    m = np.eye(4)
    m[:3, :3] = stretch @ turn * scale
    m[:3, 3] = mb - m[:3, :3] @ ma
    off = np.linalg.norm(trimesh.transform_points(a, m) - b, axis=1)
    alone = np.linalg.norm(p - q, axis=1)
    print(f"{view['shape']}: {scale:.1f} mm per unit, landmarks {off.mean():.1f} mm off, the worst {labels[off.argmax()]} {off.max():.1f} (without stretching {alone.mean():.1f})")
    print('  ' + ', '.join(f'{label} {one:.1f}' for label, one in zip(labels, off)))
    mesh.apply_transform(m)
    return mesh, unit(turn @ unit(view['seen']))


laid = []
for view in recipe['views']:
    if 'solid' in view:
        # From several photos, and in place. It counts everywhere.
        at = shapes.place(os.path.join(shapes.root, recipe['model']), recipe.get('about') or recipe['nodes'][0])
        mesh = shapes.placed(view['solid'], at)
        mesh.vertices += np.array(view.get('shift', [0, 0, 0]))
        laid.append((mesh, np.ones(len(mesh.faces)), {**view, 'camera': np.array([1.0, 0, 0])}))
        continue
    mesh, camera = lay(view)
    # A face counts by how squarely the photo saw it, and not at all behind something.
    facing = np.clip((mesh.face_normals @ camera - 0.1) / 0.45, 0, 1)
    ask = np.where(facing > 0)[0]
    behind = mesh.ray.intersects_any(mesh.triangles_center[ask] + camera * 0.8, np.tile(camera, (len(ask), 1)))
    facing[ask[behind]] = 0
    laid.append((mesh, facing, {**view, 'camera': camera}))

if '--fit' in sys.argv:
    # Each one beside ours, from the straight side nearest to its photo, on the same rulers. Dark is what the photo didn't see.
    from PIL import Image
    rows = []
    for mesh, facing, view in laid:
        camera = max(shapes.SIDES, key=lambda side: np.dot(shapes.SIDES[side][0], view['camera']))
        frame = np.concatenate([whole.vertices, mesh.vertices[mesh.faces[facing > 0.3]].reshape(-1, 3)])
        rows.append([shapes.picture(whole, camera, frame=frame), shapes.picture(mesh, camera, frame=frame, light=facing)])
    im = Image.new('RGB', (1048, 524 * len(rows)))
    for k, row in enumerate(rows):
        im.paste(row[0], (0, 524 * k))
        im.paste(row[1], (524, 524 * k))
    im.save(f'{out}/{name}-fit.png')
    sys.exit()

lo, hi = base.bounds
reach = recipe.get('reach', 12)
for mesh, facing, _ in laid:
    seen = mesh.triangles_center[facing > 0.3]
    lo, hi = np.minimum(lo, np.maximum(seen.min(0), lo - reach)), np.maximum(hi, np.minimum(seen.max(0), hi + reach))
lo, hi = lo - 4 * h, hi + 4 * h
size = np.ceil((hi - lo) / h).astype(int) + 1
grid = np.stack(np.meshgrid(*[lo[k] + h * np.arange(size[k]) for k in range(3)], indexing='ij'), -1).reshape(-1, 3)
far = 8.0


def field(mesh, face_weight=None):
    s, face = igl.signed_distance(grid, np.asarray(mesh.vertices, float), np.asarray(mesh.faces, np.int64), sign_type=igl.SIGNED_DISTANCE_TYPE_FAST_WINDING_NUMBER)[:2]
    return np.clip(s, -far, far), None if face_weight is None else face_weight[face]


def solid_field(mesh, face_weight, behind=None):
    """
    As `field`, but hollow shapes count as solid. The model makes covers as a skin that's thinner than a step of the grid, with cracks. So this
    floods in from outside, where cracks under 2 mm hold, and what it doesn't reach is inside.
    """
    s, face, on = igl.signed_distance(grid, np.asarray(mesh.vertices, float), np.asarray(mesh.faces, np.int64), sign_type=igl.SIGNED_DISTANCE_TYPE_FAST_WINDING_NUMBER)[:3]
    d = np.abs(s)
    free = ((s > 0) & (d > 1.0)).reshape(size)
    of, _ = label(np.pad(free, 1, constant_values=True))
    flooded = (of == of[0, 0, 0])[1:-1, 1:-1, 1:-1]
    # The flood stops 1 mm before the surface. What's left up to it is outside too, if nothing is in between.
    gap, nearest = distance_transform_edt(~flooded, return_indices=True)
    rim = np.where((s > 0) & ~flooded.ravel() & (gap.ravel() * h < 2.6))[0]
    to = lo + h * np.stack([one.ravel()[rim] for one in nearest], 1)
    way = to - grid[rim]
    long = np.linalg.norm(way, axis=1)
    hit, ray, _ = mesh.ray.intersects_location(grid[rim], way / long[:, None], multiple_hits=False)
    clear = np.ones(len(rim), bool)
    clear[ray[np.linalg.norm(hit - grid[rim][ray], axis=1) < long[ray]]] = False
    outside = flooded.ravel().copy()
    outside[rim[clear]] = True
    if behind is not None:
        # What the camera saw is a skin, and everything behind it is solid.
        ask = np.where(outside)[0]
        outside[ask[mesh.ray.intersects_any(grid[ask] + behind * 0.05, np.tile(behind, (len(ask), 1)))]] = False
    deep = distance_transform_edt(~outside.reshape(size)).ravel() * h - 0.8 * h
    return np.clip(np.where(outside, d, -np.maximum(d, deep)), -far, far), face_weight[face]


def inside(zone):
    """1 in a zone, 0 outside, soft over `seam` mm. A zone is a `box` [[low], [high]], or a `rod` [[from], [to], radius]."""
    if 'box' in zone:
        a, b = np.array(zone['box'], float)
        d = np.maximum(np.maximum(a - grid, grid - b), 0)
        d = np.linalg.norm(d, axis=1)
    else:
        a, b, r = zone['rod']
        a, way = np.array(a, float), np.array(b, float) - np.array(a, float)
        long = np.linalg.norm(way)
        t = (grid - a) @ (way / long)
        d = np.maximum(np.maximum(np.linalg.norm(grid - a - np.outer(t, way / long), axis=1) - r, 0), np.maximum(-t, t - long))
        d = np.maximum(d, 0)
    k = np.clip(1 - d / recipe.get('seam', 4), 0, 1)
    return k * k * (3 - 2 * k)


own, _ = field(base)
total, weight = own * recipe.get('ours', 0.03), np.full(len(grid), recipe.get('ours', 0.03))
for mesh, facing, view in laid:
    s, w = solid_field(mesh, facing, view['camera'] if view.get('solid_behind') else None)
    if 'apart' in view:
        # Two parts in one photo: what's nearer to our version of the other one belongs to that.
        for other in view['apart']:
            s = np.maximum(s, (own - field(shapes.neighbor(other, os.path.join(shapes.root, recipe['model']), shapes.place(os.path.join(shapes.root, recipe['model']), recipe.get('about') or recipe['nodes'][0]), hybrid=False))[0]) / 2)
    w = gaussian_filter(w.reshape(size), 1.5 / h).ravel() ** 2 * view.get('weight', 1) + view.get('everywhere', 0)
    if 'only' in view:
        w *= np.max([inside(zone) for zone in view['only']], axis=0)
    for zone in view.get('not', []):
        w *= 1 - inside(zone)
    total, weight = total + s * w, weight + w
from_photos = np.clip(1 - recipe.get('ours', 0.03) / weight, 0, 1)
mixed = total / weight
for zone in recipe.get('ours_in', []):
    k = inside(zone)
    mixed = mixed * (1 - k) + own * k
    from_photos *= 1 - k
for zone in recipe.get('ours_too', []):
    # Ours joined onto what's there, as the root of an arm.
    k = inside(zone)
    mixed = np.minimum(mixed, own + (1 - k) * 2 * far)
near = np.abs(mixed) < h
print(f'{100 * from_photos[near].mean():.0f}% of the surface comes from the photos')
if recipe.get('room'):
    # Neighbors get their room: how many mm stay free around each.
    model = os.path.join(shapes.root, recipe['model'])
    at = shapes.place(model, recipe.get('about') or recipe['nodes'][0])
    for other, free in recipe['room'].items():
        mixed = np.maximum(mixed, free - field(shapes.neighbor(other, model, at))[0])
if recipe.get('close'):
    # Pits and cracks narrower than twice `close` get filled, such as the holes that thin covers come with.
    grown = distance_transform_edt(mixed.reshape(size) >= 0) * h < recipe['close']
    mixed = np.minimum(mixed, (recipe['close'] - distance_transform_edt(grown) * h).ravel())
if recipe.get('tidy'):
    # What's thinner than twice `tidy` goes, such as clips and whiskers.
    r = recipe['tidy']
    core = distance_transform_edt(mixed.reshape(size) < 0) * h > r
    mixed = np.maximum(mixed, (distance_transform_edt(~core) * h - r - h).ravel())
for low, high in recipe.get('gone', []):
    # Boxes that end what's there, before it gets hollow: an arm cut off in `then` would leave a hole.
    low, high = np.array(low, float), np.array(high, float)
    mixed = np.maximum(mixed, np.minimum(np.minimum(grid - low, high - grid).min(1), far))
if recipe.get('inset'):
    # What fills a tank: the same shape, this many mm further in.
    mixed = recipe['inset'] + 0.5 * h - distance_transform_edt(mixed.reshape(size) < 0).ravel() * h
if recipe.get('hollow'):
    # A tank: everything deeper than its wall is room. Bore its pipes in `then`, so that the room has its ways out.
    deep = distance_transform_edt(mixed.reshape(size) < 0).ravel() * h - 0.5 * h
    mixed = np.maximum(mixed, np.where(deep > 0, deep - recipe['hollow'], -far))
mixed = gaussian_filter(mixed.reshape(size), recipe.get('soften', 0.5))
v, f, _, _ = marching_cubes(np.pad(mixed, 1, constant_values=far), 0)
mesh = trimesh.Trimesh((v - 1) * h + lo, f[:, ::-1])
if mesh.volume < 0:
    mesh.invert()
many = mesh.split(only_watertight=False)
big = sorted((abs(one.volume) for one in many), reverse=True)
lost = 0 if recipe.get('loose') else sum(big[1:]) / sum(big)
rooms = [one for one in many if one.volume < -1000] if recipe.get('hollow') else []
lost -= 0 if recipe.get('loose') else sum(abs(one.volume) for one in rooms) / sum(big)
mesh = trimesh.util.concatenate([max(many, key=lambda one: one.volume), *rooms]) if not recipe.get('loose') else trimesh.util.concatenate([one for one in many if abs(one.volume) > 200])
trimesh.smoothing.filter_taubin(mesh, iterations=recipe.get('smooth', 6))

for one in recipe.get('flat', []):
    # What's nearly on the plane and faces its way goes onto it.
    at, way = np.array(one['at'], float), unit(one['way'])
    p = mesh.vertices - at
    up = p @ way
    on = (np.abs(up) < one.get('within', 2.5)) & (np.linalg.norm(p - np.outer(up, way), axis=1) < one['radius']) & (mesh.vertex_normals @ way > 0.6)
    mesh.vertices[on] -= np.outer(up[on], way)
mesh = trimesh.Trimesh(mesh.vertices, mesh.faces)


def solid(a, b, r=None, inner=None):
    """[[from], [to], radius] is a rod, with a second radius a ring, and [[low], [high]] is a box."""
    a, b = np.array(a, float), np.array(b, float)
    if r is None:
        return trimesh.creation.box(bounds=[a, b])
    whole = trimesh.creation.cylinder(r, segment=[a, b], sections=max(24, int(r * 3)))
    if inner is None:
        return whole
    way = (b - a) / np.linalg.norm(b - a)
    return trimesh.boolean.difference([whole, trimesh.creation.cylinder(inner, segment=[a - way, b + way], sections=max(24, int(r * 3)))], engine='manifold')


for step in recipe.get('then', []):
    if 'add' in step:
        mesh = trimesh.boolean.union([mesh, *(solid(*one) for one in step['add'])], engine='manifold')
    if 'cut' in step:
        mesh = trimesh.boolean.difference([mesh, *(solid(*one) for one in step['cut'])], engine='manifold')
pieces_before = mesh.split(only_watertight=False)
if not recipe.get('loose'):
    # The part itself, and rooms in it that nothing opened. Crumbs go, such as what stood in a hollow neighbor.
    mesh = trimesh.util.concatenate([max(pieces_before, key=lambda one: one.volume), *(one for one in pieces_before if rooms and one.volume < -1000)])
mesh.merge_vertices()


if lost > 0.01:
    print(f'WARNING: {100 * lost:.0f}% of it came loose and is gone. Look for a piece that a cut or a `room` separated')


def thin(one, target):
    for _ in range(4):  # one pass stops early when it can't go on without folding
        if len(one.faces) <= target * 1.02:
            break
        one = trimesh.Trimesh(*fast_simplification.simplify(one.vertices.astype(np.float64), one.faces.astype(np.int64), target_count=int(target), agg=7))
    return one


# One solid per material: where another one starts, the shape gets cut in two.
main = recipe.get('material') or max((one for one in pieces if one not in exact), key=lambda one: pieces[one].area)
files, rest = {}, mesh
for one in recipe.get('paint', []):
    zone = trimesh.boolean.union([solid(*z) for z in one['zones']], engine='manifold') if len(one['zones']) > 1 else solid(*one['zones'][0])
    files[one['material']] = trimesh.boolean.intersection([rest, zone], engine='manifold')
    rest = trimesh.boolean.difference([rest, zone], engine='manifold')
files[main] = rest
whole_area = sum(one.area for one in files.values())
files = {material: thin(one, recipe.get('triangles', 24000) * one.area / whole_area) for material, one in files.items()}
slim = trimesh.util.concatenate(list(files.values()))
apart = lambda one, other: np.sqrt(igl.point_mesh_squared_distance(np.asarray(one.sample(4000), float), np.asarray(other.vertices, float), np.asarray(other.faces, np.int64))[0])
off, own_off = apart(mesh, slim), apart(slim, base)
print(f'{name}: {len(slim.faces)} triangles, {mesh.extents.round(1)} mm, closed: {all(one.is_watertight for one in files.values())}. Thinning moved it {off.mean():.2f} mm, at most {off.max():.1f}. From ours it is {np.median(own_off):.1f} mm away, 95% under {np.quantile(own_off, .95):.0f}')
for material in exact:
    if material in pieces:
        files[material] = trimesh.util.concatenate([files[material], pieces[material]]) if material in files else pieces[material]
for old in os.listdir(out):
    if old.startswith(name + '.') and old.endswith('.stl'):
        os.remove(os.path.join(out, old))
for material, one in files.items():
    one.export(f'{out}/{name}.{material}.stl')
print('  ' + ', '.join(f'{material} {len(one.faces)}' for material, one in files.items()))
shapes.sheet(trimesh.util.concatenate([slim, *kept]), f'{out}/{name}.png')
