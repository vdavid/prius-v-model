"""
Runs on the M1, in ~/ai3d: turns each queue/<name>.png (a part cut free, with alpha) into out/<name>.glb by TripoSG, one at a time, until the
queue is empty. It samples 512 steps along each side: with 256, the thin shells that this model makes come out in stripes. Crumbs under 1% of
the surface go, and what's left has at most 400,000 triangles, z up, 1 across its longest side.
"""
import glob
import os
import subprocess
import sys
import time

os.environ.update(PYTORCH_ENABLE_MPS_FALLBACK='1', HF_HUB_OFFLINE='1')
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, f'{here}/triposg')
import diffusers.models.normalization as old
import fast_simplification
import numpy as np
import torch
import trimesh
from PIL import Image

old.LayerNorm = torch.nn.LayerNorm  # newer diffusers dropped the name
import triposg.models.autoencoders.autoencoder_kl_triposg
import triposg.models.transformers.triposg_transformer
import triposg.schedulers.scheduling_rectified_flow
from triposg.pipelines.pipeline_triposg import TripoSGPipeline


def page(path):
    im = Image.open(path).convert('RGBA')
    im = im.crop(im.getchannel('A').point(lambda a: 255 * (a > 200)).getbbox())
    side = int(max(im.size) * 1.2)
    white = Image.new('RGBA', (side, side), 'white')
    white.alpha_composite(im, ((side - im.width) // 2, (side - im.height) // 2))
    return white.convert('RGB')


def clean(v, f):
    mesh = trimesh.Trimesh(v, f)
    of = trimesh.graph.connected_component_labels(mesh.face_adjacency, node_count=len(mesh.faces))
    area = np.bincount(of, mesh.area_faces)
    mesh.update_faces(np.isin(of, np.where(area > 0.01 * area.sum())[0]))
    mesh.remove_unreferenced_vertices()
    if len(mesh.faces) > 400000:
        mesh = trimesh.Trimesh(*fast_simplification.simplify(mesh.vertices.astype(np.float32), mesh.faces.astype(np.int32), target_count=400000))
    mesh.vertices = mesh.vertices @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])
    mesh.vertices -= mesh.bounds.mean(0)
    mesh.vertices /= mesh.extents.max()
    return mesh


pipe = None
while todo := sorted(glob.glob(f'{here}/queue/*.png'), key=os.path.getmtime):
    # One job at a time on that Mac, and none while others build there: together they once made it unreachable for ten minutes.
    while subprocess.run(['pgrep', '-f', 'trellis-cli --views'], capture_output=True).returncode == 0 or os.getloadavg()[0] > 25:
        time.sleep(15)
    pipe = pipe or TripoSGPipeline.from_pretrained(f'{here}/weights/triposg').to('mps', torch.float16)
    name, began = os.path.basename(todo[0])[:-4], time.time()
    try:
        v, f = pipe(image=page(todo[0]), generator=torch.Generator('cpu').manual_seed(int(name.split('--')[1]) if '--' in name else 1), num_inference_steps=50, guidance_scale=7.0).samples[0]
        clean(v.astype(np.float32), np.ascontiguousarray(f)).export(f'{here}/out/{name}.glb')
        print(f'DONE {name} in {time.time() - began:.0f} s', flush=True)
    except Exception as problem:
        print(f'FAILED {name}: {problem!r}', flush=True)
    if os.path.exists(todo[0]):
        os.remove(todo[0])
    torch.mps.empty_cache()
