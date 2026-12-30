# /// script
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""
Traces the letters off David's own plate: `uv run assemblies/license-plates/trace.py`. Needs the two photos that photos.json names.

Lays both photos flat, takes their mean, and follows each letter where it's half as dark as paint. Straight edges become lines, and the
rest cubic curves. Letters that are the same on both sides (O, A) or above and below (O, D) are the mean of both halves, which takes
out what's left of the camera's angle. Writes the letters into labels/license-plate.svg, and letters.json for the build: `top` (the raised,
black face), and `foot`, where the slope around it meets the sheet.
"""
import json
import os
import re

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PHOTOS = os.path.join(HERE, '../../private/photos/labels/license-plate')
LABEL = os.path.join(HERE, '../../labels/license-plate.svg')
Z = 16  # pixels per mm
# Where each letter stands, in mm from the plate's left edge, and which way it mirrors.
LETTERS = [('O', 80, 143, 'xy'), ('R', 146, 206, ''), ('A', 208, 270, 'x'), ('1', 305, 344, ''), ('2', 361, 415, ''), ('D', 423, 480, 'y')]
SLOPE = 1.1  # how wide the slope around a letter is: the light band around each in the photos


def flat():
    with open(os.path.join(HERE, 'photos.json')) as file:
        photos = json.load(file)['photos']
    views = []
    for name, matrix in photos.items():
        up = np.diag([1 / Z, 1 / Z, 1.0])
        image = cv2.warpPerspective(cv2.imread(os.path.join(PHOTOS, name)), np.array(matrix) @ up, (520 * Z, 110 * Z), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP).astype(float).mean(2)
        black, white = np.median(image[35 * Z : 75 * Z, 431 * Z : 437 * Z]), np.median(image[35 * Z : 75 * Z, 290 * Z : 305 * Z])
        views.append((image - black) / (white - black))
    return np.mean(views, axis=0)


def mirrored(field, axis):
    """The mean of a letter and its own mirror picture, where they lie on each other best."""
    dark = np.argwhere(field < 0.5)[:, axis]
    middle = (dark.min() + dark.max()) / 2
    size = field.shape[axis]
    move = np.float32([[1, 0, 0], [0, 1, 0]])
    move[0 if axis else 1, 2] = 2 * middle - size + 1
    other = cv2.warpAffine(np.flip(field, axis).astype(np.float32), move, field.shape[::-1], flags=cv2.INTER_LINEAR, borderValue=1)
    return (field + other) / 2


def loops(field, level, least=4):
    """Closed lines where a field crosses `level`, in pixels between pixels. Holes come with the others."""
    found = []
    contours, _ = cv2.findContours((field < level).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    gy, gx = np.gradient(cv2.GaussianBlur(field.astype(np.float32), (0, 0), 2))
    for line in contours:
        if cv2.contourArea(line) < least * Z * Z:
            continue
        p = line[:, 0, :].astype(float)
        for _ in range(4):
            here = cv2.remap(field.astype(np.float32), p[:, 0].astype(np.float32)[:, None], p[:, 1].astype(np.float32)[:, None], cv2.INTER_LINEAR)[:, 0]
            g = np.stack([gx[p[:, 1].round().astype(int), p[:, 0].round().astype(int)], gy[p[:, 1].round().astype(int), p[:, 0].round().astype(int)]], 1)
            p += np.clip(((level - here) / np.maximum((g**2).sum(1), 1e-6))[:, None] * g, -0.7, 0.7)
        found.append(p)
    return found


def even(p, step):
    p = np.vstack([p, p[:1]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    t = np.linspace(0, s[-1], max(12, int(s[-1] / step)), endpoint=False)
    return np.stack([np.interp(t, s, p[:, k]) for k in (0, 1)], 1)


def smooth(p, wide):
    """A closed line, blurred along itself by `wide` points."""
    k = np.exp(-((np.arange(-3 * wide, 3 * wide + 1) / wide) ** 2) / 2)
    k /= k.sum()
    n = len(k) // 2
    return np.stack([np.convolve(np.r_[p[-n:, i], p[:, i], p[:n, i]], k, 'valid') for i in (0, 1)], 1)


def straights(p, least, off=0.22):
    """The longest straight runs of a closed line, as (first, count)."""
    n, runs, taken = len(p), [], np.zeros(len(p), bool)
    best = []
    for i in range(0, n, 2):
        count = 8
        while count < n // 2:
            q = p[np.arange(i, i + count + 4) % n]
            d = q[-1] - q[0]
            across = (q - q[0]) @ (np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-9))
            if abs(across).max() > off:
                break
            count += 4
        best.append((np.linalg.norm(p[(i + count - 1) % n] - p[i]), i, count))
    for long, i, count in sorted(best, reverse=True):
        at = np.arange(i, i + count) % n
        free = at[~taken[at]]
        if long < least or len(free) < len(at):
            continue
        taken[at] = True
        runs.append((i, count))
    return sorted(runs)


def bezier(p, a, b, tolerance=0.09):
    """Cubic curves through points, leaving along `a` and arriving along `b` (Schneider's way)."""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    t = s / s[-1]
    for _ in range(6):
        w = np.stack([(1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t**3], 1)
        A = np.stack([w[:, 1, None] * a, w[:, 2, None] * b], 2).reshape(-1, 2)
        rest = p - (w[:, 0] + w[:, 1])[:, None] * p[0] - (w[:, 2] + w[:, 3])[:, None] * p[-1]
        (l, r), *_ = np.linalg.lstsq(A, rest.reshape(-1), rcond=None)
        if l < s[-1] * 0.05 or r < s[-1] * 0.05:
            l = r = s[-1] / 3
        c = np.stack([p[0], p[0] + a * l, p[-1] + b * r, p[-1]])
        q = w @ c
        d = 3 * ((1 - t) ** 2)[:, None] * (c[1] - c[0]) + 6 * (t * (1 - t))[:, None] * (c[2] - c[1]) + 3 * (t**2)[:, None] * (c[3] - c[2])
        off = np.linalg.norm(q - p, axis=1)
        if off.max() < tolerance:
            return [c]
        t = np.clip(t - ((q - p) * d).sum(1) / np.maximum((d * d).sum(1), 1e-9), 0, 1)
    if len(p) < 9:
        return [c]
    k = int(np.clip(np.argmax(off), 4, len(p) - 5))
    mid = p[k + 3] - p[k - 3]
    mid /= np.linalg.norm(mid)
    return bezier(p[: k + 1], a, -mid, tolerance) + bezier(p[k:], mid, b, tolerance)


def drawn(p, least):
    """One closed line as an SVG path, and as points."""
    p = smooth(even(p, 0.125), 3)
    n, runs = len(p), straights(p, least)
    unit = lambda v: v / np.linalg.norm(v)
    lines = []
    for i, count in runs:
        q = p[np.arange(i + 3, i + count - 3) % n]
        m = q.mean(0)
        d = np.linalg.svd(q - m)[2][0]
        d *= np.sign(d @ (q[-1] - q[0]))
        for axis in (0, 1):
            if abs(d[axis]) < 0.03:
                d = np.eye(2)[1 - axis] * np.sign(d[1 - axis])
        lines.append((m + d * ((q[0] - m) @ d), m + d * ((q[-1] - m) @ d), d, i + 3, i + count - 4))
    curves, start = [], None
    if not lines:
        t = lambda k: unit(p[(k + 3) % n] - p[(k - 3) % n])
        cuts = [0, n // 4, n // 2, 3 * n // 4, n]
        for a, b in zip(cuts, cuts[1:]):
            curves += bezier(p[np.arange(a, b + 1) % n], t(a), -t(b))
        start = p[0]
    else:
        start = lines[0][0]
        for k, (a, b, d, i, j) in enumerate(lines):
            curves.append(np.stack([a, b]))
            a2, _, d2, i2, _ = lines[(k + 1) % len(lines)]
            span = np.arange(j, i2 + (n if i2 <= j else 0) + 1) % n
            curves += bezier(np.vstack([b, p[span[1:-1]], a2]), d, -d2)
    text, points = f'M{start[0]:.2f} {start[1]:.2f}', []
    for c in curves:
        if len(c) == 2:
            text += f'L{c[1][0]:.2f} {c[1][1]:.2f}'
            points.append(c[0])
        else:
            text += 'C' + ' '.join(f'{v:.2f}' for v in c[1:].ravel())
            m = max(2, int(np.ceil(np.linalg.norm(np.diff(c, axis=0), axis=1).sum() / 2.2)))
            points += [(1 - t) ** 3 * c[0] + 3 * t * (1 - t) ** 2 * c[1] + 3 * t * t * (1 - t) * c[2] + t**3 * c[3] for t in np.arange(m) / m]
    return text + 'Z', np.array(points)


def main():
    plate, out = flat(), {}
    ends = []
    for name, x0, x1, way in LETTERS:
        field = plate[8 * Z : 102 * Z, x0 * Z : x1 * Z].copy()
        # Only the letter: what else is dark isn't its own.
        _, areas, stats, _ = cv2.connectedComponentsWithStats((field < 0.6).astype(np.uint8))
        own = cv2.dilate((areas == 1 + np.argmax(stats[1:, 4])).astype(np.uint8), np.ones((9, 9)))
        field[(own == 0) & (field < 0.8)] = 1
        for axis in way:
            field = mirrored(field, 1 if axis == 'x' else 0)
        found = [p / Z + [x0, 8] for p in loops(field, 0.5)]
        ends.append((name, found))
    # They all stand on one line and are equally high, the round ones too.
    high = {name: np.ptp(max(found, key=len)[:, 1]) for name, found in ends}
    mean = np.mean([high[k] for k in high])
    level = np.mean([[max(f, key=len)[:, 1].min(), max(f, key=len)[:, 1].max()] for _, f in ends], axis=0)
    print('heights', {k: round(float(v), 2) for k, v in high.items()}, 'mean', round(float(mean), 2), 'from', level.round(2))
    whole = ''
    for name, found in ends:
        outer = max(found, key=len)
        middle = (outer[:, 1].min() + outer[:, 1].max()) / 2
        paths, tops, feet = [], [], []
        for p in found:
            p = p.copy()
            p[:, 1] = (p[:, 1] - middle) * mean / high[name] + level.mean()
            text, points = drawn(p, 999 if name == 'O' else 7.5)
            paths.append(text)
            tops.append(points)
        x0, y0 = np.min([t.min(0) for t in tops], axis=0) - 4
        x1, y1 = np.max([t.max(0) for t in tops], axis=0) + 4
        mask = np.zeros((int((y1 - y0) * Z), int((x1 - x0) * Z)), np.uint8)
        cv2.fillPoly(mask, [((t - [x0, y0]) * Z).round().astype(np.int32) for t in tops], 1)
        away = cv2.distanceTransform(1 - mask, cv2.DIST_L2, 5) / Z
        for p in loops(away, SLOPE, least=1):
            q = smooth(even(p / Z + [x0, y0], 0.25), 1)
            near = cv2.approxPolyDP((q * 1000).astype(np.int32)[:, None], 60, True)[:, 0] / 1000
            feet.append(near)
        size = np.concatenate(tops)
        print(name, 'x', size[:, 0].min().round(1), size[:, 0].max().round(1), 'y', size[:, 1].min().round(1), size[:, 1].max().round(1), len(paths), 'lines,', sum(map(len, tops)), 'points')
        whole += ''.join(paths)
        out[name] = {'top': [t.round(2).tolist() for t in tops], 'foot': [t.round(2).tolist() for t in feet]}
    with open(os.path.join(HERE, 'letters.json'), 'w') as file:
        json.dump(out, file)
        file.write('\n')
    with open(LABEL) as file:
        svg = file.read()
    with open(LABEL, 'w') as file:
        file.write(re.sub(r'(<path id="letters" d=")[^"]*', lambda m: m[1] + whole, svg))


if __name__ == '__main__':
    main()
