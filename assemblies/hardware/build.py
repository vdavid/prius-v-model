"""The library of small parts: every shape in factory/shapes.json once, all at the origin. `extras.out` spreads them for a picture."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '../../blender'), os.path.join(HERE, '../../factory')]

from mathutils import Matrix  # noqa: E402

from kit import Geo, begin, finish, node  # noqa: E402
from shapes import SHAPES, make  # noqa: E402

COLUMNS, STEP = 16, 0.036


def build():
    begin((0, 0, 0))
    node('hardware', None, (0, 0, 0))
    order = sorted(SHAPES.values(), key=lambda one: (one['kind'], one['id']))
    clamps = [one for one in order if one['kind'].endswith('clamp')]
    small = [one for one in order if one not in clamps]
    rows = [small[k : k + COLUMNS] for k in range(0, len(small), COLUMNS)] + [clamps[k : k + 7] for k in range(0, len(clamps), 7)]
    z = -0.26
    for row in rows:
        step = STEP * COLUMNS / 7 if row[0] in clamps else STEP
        for column, one in enumerate(row):
            node(one['id'], 'hardware', (0, 0, 0), make(Geo(), one['id'], Matrix.Identity(4)), out=[(column + 0.5) * step - STEP * COLUMNS / 2, 0, z])
        z += STEP * 1.4 if row[0] not in clamps else 0.085


if __name__ == '__main__':
    build()
    finish(os.path.join(HERE, 'hardware.glb'))
