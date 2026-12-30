# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "numba"]
# ///
"""
The geometry behind room.mjs, on a grid of 6 mm over the whole car. Commands: see there.

A plan for `routes` is a Python file that needs no Blender, with

    WIRES = {'wire-floor': [Run(radius, [places], …), …]}        # any objects with .name, .radius, .via, and .skip (names of parts that aren't in its way)

It writes `routes.json` beside the plan: for each run its line, how long it is, how near it comes to something, and what that is. **A way between two
given places is a guess**: the shortest that keeps `WISH` away from all, where it can. Places that come from a photo or a drawing are the plan's `via`.
A place that lies in something moves to the nearest free one, up to 60 mm away, and that's printed. Runs whose input didn't change are kept.
"""
import heapq
import importlib.util
import json
import os
import sys

import numpy as np
from numba import njit
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '.out')
STEP, WISH = 6.0, 9.0
LOW, HIGH = np.array([-1000.0, 130.0, -2340.0]), np.array([1000.0, 1640.0, 2300.0])
SHAPE = np.ceil((HIGH - LOW) / STEP).astype(int)


def load():
    with open(os.path.join(OUT, 'room.json'), encoding='utf8') as said, open(os.path.join(OUT, 'room.bin'), 'rb') as data:
        for one in json.load(said):
            points = np.frombuffer(data.read(4 * one['points']), np.float32).reshape(-1, 3)
            yield one['name'], points, np.frombuffer(data.read(4 * one['faces']), np.uint32).reshape(-1, 3)


@njit(cache=True)
def paint(grid, points, faces, low, step, mark):
    """Marks each cell that a triangle goes through, by points on it at most half a cell apart."""
    for f in range(len(faces)):
        a, b, c = points[faces[f, 0]], points[faces[f, 1]], points[faces[f, 2]]
        long = max(np.sqrt(((b - a) ** 2).sum()), np.sqrt(((c - a) ** 2).sum()), np.sqrt(((c - b) ** 2).sum()))
        n = int(long / (step * 0.5)) + 1
        for i in range(n + 1):
            for j in range(n + 1 - i):
                p = a + (b - a) * (i / n) + (c - a) * (j / n)
                k = [int((p[m] - low[m]) / step) for m in range(3)]
                if 0 <= k[0] < grid.shape[0] and 0 <= k[1] < grid.shape[1] and 0 <= k[2] < grid.shape[2]:
                    grid[k[0], k[1], k[2]] = mark


def grids():
    """(whose skin is in a cell, how far it is to the nearest one in mm, whose that is, the names). Kept until room.mjs runs again."""
    kept, source = os.path.join(OUT, 'room.npz'), os.path.join(OUT, 'room.bin')
    if os.path.exists(kept) and os.path.getmtime(kept) > os.path.getmtime(source):
        with np.load(kept) as had:
            return had['grid'], had['far'], list(had['names'])
    grid, names = np.zeros(SHAPE, np.uint16), ['']
    for name, points, faces in load():
        names.append(name)
        paint(grid, points.astype(np.float64), faces.astype(np.int64), LOW, STEP, len(names) - 1)
    far = (ndimage.distance_transform_edt(grid == 0) * STEP).astype(np.float32)
    np.savez(kept, grid=grid, far=far, names=np.array(names))
    return grid, far, names


def cell(p):
    return tuple(np.clip(((np.asarray(p, float) - LOW) / STEP).astype(int), 0, SHAPE - 1))


def place(c):
    return LOW + (np.asarray(c) + 0.5) * STEP


def nearest(grid, names, p, reach=60):
    """What's nearest to a place, as text."""
    n = int(reach / STEP)
    c = np.array(cell(p))
    lo, hi = np.maximum(c - n, 0), np.minimum(c + n + 1, SHAPE)
    piece = grid[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]]
    spots = np.argwhere(piece > 0)
    if not len(spots):
        return f'nothing within {reach}'
    gaps = np.linalg.norm(spots + lo - c, axis=1) * STEP
    out = {}
    for k in np.argsort(gaps):
        out.setdefault(names[piece[tuple(spots[k])]], round(float(gaps[k])))
        if len(out) == 4:
            break
    return ', '.join(f'{name} {gap}' for name, gap in out.items())


def free(size, near, reach=150.0):
    """The nearest middle for a box whose every cell is free."""
    grid, _, names = grids()
    size, near = np.array(size, float), np.array(near, float)
    lo, hi = np.array(cell(near - reach - size / 2)), np.array(cell(near + reach + size / 2)) + 1
    full = (grid[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]] > 0).astype(np.int32)
    sums = np.pad(full, ((1, 0),) * 3).cumsum(0).cumsum(1).cumsum(2)
    n = np.ceil(size / STEP).astype(int)
    if any(n >= full.shape):
        return []
    a, b, c = n
    count = sums[a:, b:, c:] - sums[:-a, b:, c:] - sums[a:, :-b, c:] - sums[a:, b:, :-c] + sums[:-a, :-b, c:] + sums[:-a, b:, :-c] + sums[a:, :-b, :-c] - sums[:-a, :-b, :-c]
    spots = np.argwhere(count == 0)
    if not len(spots):
        return []
    middles = LOW + (spots + lo + n / 2) * STEP
    gaps = np.linalg.norm(middles - near, axis=1)
    return [(middles[k].round().tolist(), round(float(gaps[k]))) for k in np.argsort(gaps)[:1]]


@njit(cache=True)
def walk(cost, start, goal):
    """The cheapest way through the cells of `cost`. A negative one is closed."""
    nx, ny, nz = cost.shape
    best = np.full(cost.shape, np.inf, np.float32)
    came = np.full(cost.shape, -1, np.int8)
    guess = lambda x, y, z: ((x - goal[0]) ** 2 + (y - goal[1]) ** 2 + (z - goal[2]) ** 2) ** 0.5
    heap = [(guess(start[0], start[1], start[2]), 0.0, start[0], start[1], start[2])]
    best[start] = 0
    while heap:
        _, so_far, x, y, z = heapq.heappop(heap)
        if (x, y, z) == goal:
            break
        if so_far > best[x, y, z] + 1e-3:
            continue
        for k in range(27):
            dx, dy, dz = k // 9 - 1, k // 3 % 3 - 1, k % 3 - 1
            a, b, c = x + dx, y + dy, z + dz
            if k == 13 or not (0 <= a < nx and 0 <= b < ny and 0 <= c < nz) or cost[a, b, c] < 0:
                continue
            then = so_far + (dx * dx + dy * dy + dz * dz) ** 0.5 * cost[a, b, c]
            if then < best[a, b, c] - 1e-4:
                best[a, b, c], came[a, b, c] = then, k
                heapq.heappush(heap, (then + guess(a, b, c), then, a, b, c))
    if not np.isfinite(best[goal]):
        return None
    line = [goal]
    while line[-1] != start:
        x, y, z = line[-1]
        k = came[x, y, z]
        line.append((x - (k // 9 - 1), y - (k // 3 % 3 - 1), z - (k % 3 - 1)))
    return line[::-1]


def smooth(line, far, radius):
    """Pulls a line straight where there's room for it."""
    line = np.array(line, float)
    ok = lambda p: far[cell(p)] >= radius
    for _ in range(60):
        for k in range(1, len(line) - 1):
            new = line[k] * 0.4 + (line[k - 1] + line[k + 1]) * 0.3
            if ok(new):
                line[k] = new
    return line


def thin(line, gap=1.5):
    """Leaves out points that lie on the line between their neighbors."""
    if len(line) < 3:
        return line
    a, b = line[0], line[-1]
    way = b - a
    t = np.clip(((line - a) @ way) / max(way @ way, 1e-9), 0, 1)
    off = np.linalg.norm(line - a - t[:, None] * way, axis=1)
    k = int(off.argmax())
    if off[k] < gap and np.linalg.norm(way) < 160:
        return np.array([a, b])
    k = k if 0 < k < len(line) - 1 else len(line) // 2
    return np.vstack([thin(line[:k + 1], gap)[:-1], thin(line[k:], gap)])


def route(grid, far, names, name, radius, via, skip=(), fixed=True):
    """One cable through `via`. Its two ends stay where they are, even inside a plug's socket."""
    if skip:
        shut = np.isin(grid, [k for k, one in enumerate(names) if one in skip])
        lo = np.maximum(np.min([cell(np.array(p) - 150) for p in via], 0), 0)
        hi = np.max([cell(np.array(p) + 150) for p in via], 0) + 1
        box = tuple(slice(a, b) for a, b in zip(lo, hi))
        far = far.copy()
        far[box] = ndimage.distance_transform_edt((grid[box] == 0) | shut[box]) * STEP
    need = radius + 2.0
    stops, said = [], []
    for i, p in enumerate(via):
        c = np.array(cell(p))
        if far[tuple(c)] < need:
            n = int(66 / STEP)
            lo, hi = np.maximum(c - n, 0), np.minimum(c + n + 1, SHAPE)
            spots = np.argwhere(far[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]] >= need) + lo
            if not len(spots):
                said.append(f'no room at {p}')
                return None, said
            gaps = np.linalg.norm(spots - c, axis=1)
            k = int(gaps.argmin())
            if gaps[k] * STEP > 14:
                said.append(f'{[round(v) for v in p]} moved by {gaps[k] * STEP:.0f} from {nearest(grid, names, p, 24)}')
            c = spots[k]
        stops.append(tuple(int(v) for v in c))
    whole = []
    for a, b in zip(stops, stops[1:]):
        if a == b:
            continue
        for margin in (90, 260, 700):
            m = int(margin / STEP)
            lo = np.maximum(np.minimum(a, b) - m, 0)
            hi = np.minimum(np.maximum(a, b) + m + 1, SHAPE)
            f = far[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]]
            cost = np.where(f < need, -1, 1 + 2.5 * np.clip((need + WISH - f) / WISH, 0, 1)).astype(np.float32)
            leg = walk(cost, tuple(int(v) for v in np.array(a) - lo), tuple(int(v) for v in np.array(b) - lo))
            if leg:
                break
        if not leg:
            said.append(f'no way from {place(a).round().tolist()} to {place(b).round().tolist()}')
            return None, said
        whole += [place(np.array(p) + lo) for p in leg][1 if whole else 0:]
    if len(whole) < 2:
        whole = [place(stops[0]), place(stops[-1])]
    line = smooth(whole, far, need)
    line = thin(line)
    if fixed:
        # The true ends, where they had to move to find room.
        head, tail = np.array(via[0], float), np.array(via[-1], float)
        line = np.vstack([[head] if np.linalg.norm(line[0] - head) > 1 else np.empty((0, 3)), line, [tail] if np.linalg.norm(line[-1] - tail) > 1 else np.empty((0, 3))])
    return line, said


def routes(file):
    spec = importlib.util.spec_from_file_location('plan', file)
    plan = importlib.util.module_from_spec(spec)
    sys.modules['plan'] = plan
    spec.loader.exec_module(plan)
    grid, far, names = grids()
    kept = os.path.join(os.path.dirname(file), 'routes.json')
    had = json.load(open(kept, encoding='utf8')) if os.path.exists(kept) and '--again' not in sys.argv else {}
    out, bad = {}, 0
    for wire, runs in plan.WIRES.items():
        for run in runs:
            key = json.dumps([run.radius, [[round(float(v), 1) for v in p] for p in run.via], sorted(run.skip)])
            if had.get(run.name, {}).get('key') == key:
                out[run.name] = had[run.name]
                continue
            line, said = route(grid, far, names, run.name, run.radius, run.via, run.skip)
            for one in said:
                print(f'{run.name}: {one}')
            if line is None:
                bad += 1
                continue
            out[run.name] = {'key': key, 'long': round(float(np.linalg.norm(np.diff(line, axis=0), axis=1).sum())), 'line': [[round(float(v), 1) for v in p] for p in line]}
    with open(kept, 'w', encoding='utf8') as to:
        to.write('{\n' + ',\n'.join(f'{json.dumps(k)}: {json.dumps(v)}' for k, v in out.items()) + '\n}\n')
    print(f'{len(out)} runs, {sum(one["long"] for one in out.values()) / 1000:.1f} m, {bad} without a way')
    return bad


if __name__ == '__main__':
    what, *args = sys.argv[1:]
    three = lambda text: [float(v) for v in text.split(',')]
    if what == 'free':
        found = free(three(args[0]), three(args[1]), *(float(v) for v in args[2:]))
        print('\n'.join(f'{at}, {gap} mm away' for at, gap in found) or 'no room')
    elif what == 'at':
        grid, far, names = grids()
        for text in args:
            print(text, f'{far[cell(three(text))]:.0f} mm:', nearest(grid, names, three(text)))
    elif what == 'routes':
        sys.exit(1 if routes(args[0]) else 0)
