"""
Empty nodes at the pivots of doors and tailgate, for assemblies that have a few pieces in there: `hang('wiring', 'wiring', ['tailgate', 'hood', 'front-door'])`
makes `wiring-on-tailgate`, `wiring-on-front-door-left`, and `…-right`. Give those as parents, and list them in assemblies/body/joins.json.
"""
import importlib.util
import os

import kit
from skin import car

HERE = os.path.dirname(os.path.abspath(__file__))


def hang(prefix, root, names, hands=('left', 'right')):
    spec = importlib.util.spec_from_file_location('body_build', os.path.join(HERE, '../assemblies/body/build.py'))
    body = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(body)
    right = f'{prefix}-right-side'
    out = {}
    for name in names:
        x, y, z = body.HINGE[name]
        if name in ('tailgate', 'hood'):
            out[name] = f'{prefix}-on-{name}'
            kit.node(out[name], root, car((x, y, z)))
            continue
        for hand in hands:
            full = f'{prefix}-on-{name}-{hand}'
            if hand == 'left':
                kit.node(full, root, car((x, y, z)))
                out[f'{name}-{hand}'] = full
                continue
            # The body's right side is its left one, mirrored. What hangs there is drawn as it is, so it's mirrored back.
            if right not in kit.world:
                kit.node(right, root).scale = (-1, 1, 1)
            kit.node(full, right, car((x, y, z)))
            kit.node(f'{full}-back', full).scale = (-1, 1, 1)
            kit.world[f'{full}-back'] = car((-x, y, z))
            out[f'{name}-{hand}'] = f'{full}-back'
    return out
