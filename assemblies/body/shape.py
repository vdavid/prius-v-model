"""
The outside of the car as skins and lines, for every assembly that touches it: panels, glass, lamps, and the shell under them.

`S` has the skins, `L` the lines, and the functions give the outlines of panels as (u, v) on a skin. Left side only: the right one is
its mirror picture. All of it comes from fit/, so nothing here is drawn by eye unless it says so.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../blender'))
import skin as sk  # noqa: E402

FIT = os.path.join(HERE, 'fit')
S = sk.load(os.path.join(FIT, 'skins.npz'))
with open(os.path.join(FIT, 'laid.json'), encoding='utf8') as file:
    L = {k: np.array(v) for k, v in json.load(file).items()}
with open(os.path.join(HERE, 'fit/cameras.json'), encoding='utf8') as file:
    CAMERAS = json.load(file)['photos']
if os.path.exists(os.path.join(HERE, 'fit/cameras-more.json')):
    with open(os.path.join(HERE, 'fit/cameras-more.json'), encoding='utf8') as file:
        CAMERAS |= json.load(file)
ring, hood, glass, roof, gate, mask = (S[k] for k in ('ring', 'hood', 'glass', 'roof', 'gate', 'mask'))


# On the root of each file whose shapes are cut from these skins, for `parts check`: CREDITS.md.
FROM = {'borrowed': 'surface', 'import': 'sketchfab-prius-v'}


def on(name, skin=ring, back=False):
    uv = skin.onto(L[name])
    return uv[::-1] if back else uv


def cut(line, axis, value, after=False):
    """The part of a (u, v) line before (or after) it reaches a value."""
    s = line[:, axis] - value
    k = int(np.flatnonzero(np.sign(s[:-1]) != np.sign(s[1:]))[0])
    p = line[k] + (line[k + 1] - line[k]) * s[k] / (s[k] - s[k + 1])
    return np.vstack([p, line[k + 1 :]]) if after else np.vstack([line[: k + 1], p])


def at(z, y, x=850):
    """A place on the side by how far to the front, and how high."""
    return ring.onto([[x, y, z]])[0]


def level(line, z):
    """Where a line on the side passes `z`, as (u, v)."""
    u = at(z, 0)[0]
    line = line if line[0, 0] < line[-1, 0] else line[::-1]
    return np.array([u, np.interp(u, line[:, 0], line[:, 1])])


def rides(skin, spot, was):
    """
    For what was drawn on an older skin, and hangs on this one: the matrix that takes it along, in the car's [left, up, front]. `spot`: where on the skin now, as
    (u, v). `was`: the place and the normal of the skin where it was drawn. So a group keeps its numbers, and follows when the body is fitted again.
    """
    from mathutils import Matrix, Vector

    (u, v), side = spot, -1 if skin is not ring and spot[0] < 0 else 1
    place, normal, *_ = skin(np.array([[abs(u) if skin is not ring else u, v]], float))
    place, normal = Vector(place[0] * [side, 1, 1]), Vector(normal[0] * [side, 1, 1])
    old, way = Vector(was[0]), Vector(was[1])
    return Matrix.Translation(place) @ way.rotation_difference(normal).to_matrix().to_4x4() @ Matrix.Translation(-old)


def beside(z, y, was):
    """How far the side has moved out at a place since its skin stood at `was` (x) there: for parts on the body's walls whose numbers are their own. Left side."""
    return float(ring(at(z, y)[None])[0][0][0] - was)


def behind(x, y, was):
    """How far the tailgate's skin has moved to the rear at a place since it stood at `was` (z) there: for the lamps and sockets over the plate."""
    return float(gate(np.array([[x, y]], float))[0][0][2] - was)


def ceiling(x, z):
    """How high the headlining's roof is: the outer skin, and toward the tail up to 31 mm below it, since there the lining goes down and the roof doesn't."""
    drop = np.interp(-z, [1100, 1300, 1500, 1800], [0, 5, 13, 31]) * (1 - min(1, abs(x) / 515) ** 6)
    return float(roof(np.array([[abs(x), z]], float))[0][0][1] - drop)


def under_glass():
    """
    What hangs in the middle of the windshield goes along with the clear window in its print, in front of the camera: mirror, camera, and cover. They were drawn for a
    glass that stood 15 mm higher there and ended 119 mm further to the front.
    """
    return rides(glass, CAMERA_SPOT, ((-10, 1383.5, 691), (-0.0206, 0.8717, 0.4896)))


CAMERA_SPOT = (-10, 618)


def pixels(photo, skin, points, start, corner=(0, 0), scale=1.0, side=1):
    """Where things in a photo lie on a skin: the photo's pixels, through its fitted camera."""
    one = CAMERAS[photo]
    c, size = one['camera'], one['size']
    yaw, pitch, roll = c[3:6]
    ahead = np.array([np.sin(yaw) * np.cos(pitch), np.sin(pitch), np.cos(yaw) * np.cos(pitch)])
    right = np.cross(ahead, [0, 1, 0])
    right /= np.linalg.norm(right)
    down = np.cross(ahead, right)
    r = np.cos(roll) * right + np.sin(roll) * down, -np.sin(roll) * right + np.cos(roll) * down
    px = (np.asarray(points, float) * scale + corner - np.array(size) / 2) / c[6] / size[0]
    ways = ahead + px[:, :1] * r[0] + px[:, 1:] * r[1]
    ways /= np.linalg.norm(ways, axis=1, keepdims=True)
    return skin.seen(np.array(c[:3]) * 1000 * [side, 1, 1], ways * [side, 1, 1], start)


# ---------------------------------------------------------------- The side: where its pieces meet

upper, lower = on('dlo-upper'), on('dlo-lower')
SEAM = level(upper, 1135), level(on('pillar-a'), 1165)
BELT_F, BELT_M, BELT_R = on('door-front')[0], on('door-mid')[0], on('door-rear')[-1]
CORNER_F, CORNER_M = on('door-front')[-1], on('door-mid')[-1]
BAR_LOW, BAR_TOP = level(lower, 805), level(upper, 728)
B_TOP, C_TOP = level(upper, -185), level(upper, -1010)
u_of = lambda z: at(z, 0)[0]


def between(line, a, b):
    """The part of a line between two places on it, by u, from a to b."""
    lo, hi = sorted((a[0], b[0]))
    keep = line[(line[:, 0] > lo + 0.5) & (line[:, 0] < hi - 0.5)]
    keep = keep[np.argsort(keep[:, 0])]
    return np.vstack([a, keep if a[0] < b[0] else keep[::-1], b])


# How the sill's front end and the fender's lower end meet, just behind the wheel.
FOOT = 318
ARCH_FOOT = cut(on('arch-front-b'), 1, FOOT)[-1]
DOOR_FOOT = cut(on('door-front'), 1, FOOT)[-1]


def fender():
    return sk.join(on('hood-side'), on('lamp-back', back=True), on('fender-bumper'), cut(on('arch-front-b'), 1, FOOT), cut(on('door-front'), 1, FOOT)[::-1],
                   between(lower, BELT_F, lower[0]), between(upper, upper[0], SEAM[0]), [SEAM[1]], between(on('pillar-a'), SEAM[1], on('hood-side')[0]))


def door(front):
    """The painted part, below the windows."""
    if front:
        return sk.join(on('door-front'), on('door-sill'), on('door-mid', back=True), between(lower, BELT_M, BELT_F))
    return sk.join(on('door-mid'), on('door-rear'), between(lower, BELT_R, BELT_M))


def frame(front):
    """The black part around a door's window."""
    if front:
        return sk.join(between(lower, BELT_M, BAR_LOW), between(upper, BAR_TOP, B_TOP))
    return sk.join(between(lower, BELT_R, BELT_M), between(upper, B_TOP, C_TOP))


def pane(which):
    """The outline of a side window that one sees through its frame."""
    up = lambda z, by: level(upper, z) + [0, -by]
    low = lambda z, by: level(lower, z) + [0, by]
    along = lambda line, a, b, by: np.array([level(line, z) + [0, by] for z in np.linspace(a, b, 14)])
    if which == 'front':
        return sk.join(along(lower, 775, -66, 16), along(upper, -112, 690, -30))
    if which == 'rear':
        return sk.join(along(lower, -232, -1092, 16), [[u_of(-1088), 1300]], along(upper, -968, -262, -30))
    if which == 'tip':
        return sk.join(along(lower, 1155, 835, 15), along(upper, 768, 1128, -14))
    return sk.join(between(lower, level(lower, -1250), lower[-1]), between(upper, upper[-1], level(upper, -1019)))


# Where the spoiler's side meets the body: from the rear window's upper corner around to the roof, read off a photo of this car.
def _bow():
    """One soft curve through what was read off: straight pieces between six places showed as corners in the gap."""
    seen = np.array([(2700, 835), (2681, 821), (2665, 797), (2656, 763), (2654, 728), (2659, 704)], float)
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(seen, axis=0), axis=1))]
    way = np.gradient(seen, far, axis=0)
    t = np.linspace(0, far[-1], 34)
    k = np.clip(np.searchsorted(far, t, 'right') - 1, 0, len(far) - 2)
    h = (far[k + 1] - far[k])[:, None]
    q = ((t - far[k]) / h[:, 0])[:, None]
    line = (2 * q**3 - 3 * q**2 + 1) * seen[k] + (q**3 - 2 * q**2 + q) * h * way[k] + (3 * q**2 - 2 * q**3) * seen[k + 1] + (q**3 - q**2) * h * way[k + 1]
    return pixels('this-car-rear', ring, line, ring.onto([[540, 1430, -1850]])[0])


BOW = _bow()


def side():
    """The one big pressing around the doors: sill, rear quarter, roof edge, and front pillar."""
    top_u = on('taillamp-front')[0]
    rear = np.array([ring.onto([p])[0] for p in L['rear-glass-side'] if L['taillamp-front'][0][1] + 4 < p[1] < BOW[0][1] - 6])
    ditch = ring.onto(DITCH_LINE)
    front, low, back = cut(on('arch-front-b'), 1, FOOT, True), on('sill-low'), on('arch-rear-b')[::-1]
    low = low[(low[:, 0] > front[-1][0] + 5) & (low[:, 0] < back[0][0] - 5)]
    return sk.join(front, low, back, on('quarter-bumper', back=True), on('taillamp-front', back=True),
                   rear, BOW, ditch[::-1], between(on('pillar-a'), on('pillar-a')[0], SEAM[1]), [SEAM[0]],
                   between(upper, SEAM[0], upper[-1]), between(lower, lower[-1], BELT_R), on('door-rear', back=True), on('door-sill', back=True), cut(on('door-front'), 1, FOOT, True)[::-1])


DITCH_LINE = L['seam']


def roof_end():
    """
    The roof's rear edge, in front of the spoiler, from the middle out: (x, z). Nearly straight, and at the sides it comes forward to the corner. Off four photos of
    cars and three of a loose spoiler (fit/spoiler.py), +- 15 mm along the car.
    """
    x, _, z = DITCH_LINE[-1]
    return np.array([[0, -1883], [60, -1882.7], [120, -1881.5], [180, -1879.5], [240, -1876.5], [300, -1871.5], [350, -1864], [392, -1854], [425, -1842], [455, -1828], [476, -1819], [x - 4, z]])


def front_bumper():
    lamp = on('lamp-upper')
    k = int(np.argmin(np.linalg.norm(lamp - on('hood-front')[0], axis=1)))
    return sk.join(on('hood-front', back=True), lamp[k + 1 :], on('lamp-lower'), on('fender-bumper'), on('arch-front-a', back=True), on('bumper-bottom', back=True), on('mask-edge'),
                   on('grille-lower', back=True), on('grille-upper'))


def grille():
    return sk.join(on('grille-upper', back=True), on('grille-lower'))


# The slot in the front bumper and the running light in its foot, off a photo of this car: a cut-out from (1500, 1700), drawn 900 wide.
_seen = lambda points: pixels('this-car-front', ring, points, ring.onto([[800, 450, 2000]])[0], (1500, 1700), 1100 / 900)
SLOT_IN = _seen([(214, 243), (232, 268), (252, 302), (268, 342), (280, 385), (289, 430), (293, 464)])
SLOT_OUT = _seen([(214, 243), (246, 262), (277, 290), (300, 324), (318, 362), (330, 402), (338, 446)])
RUNNING = _seen([(293, 464), (338, 446), (347, 490), (356, 545), (357, 563), (345, 573), (322, 572), (307, 565), (301, 540), (296, 500)])


def slot():
    return sk.join(SLOT_OUT, RUNNING[2:], SLOT_IN[::-1])


END = ring.along[-1]


def _strip_foot():
    """The black strip's lower edge: (u, v) along the skin, and how far it stands out from it there. One slow curve, since photos leave its depth vague."""
    uv = on('strip-low')
    place, normal, *_ = ring(uv)
    out = ((L['strip-low'] - place) * normal).sum(1).clip(-10, 25)
    order = np.argsort(uv[:, 0])
    uv, out = uv[order], out[order]
    u = np.linspace(uv[0, 0], END, 60)
    wide = np.hanning(15) / np.hanning(15).sum()
    slow = lambda a: np.convolve(np.concatenate([2 * a[0] - a[7:0:-1], a, a[-2:-9:-1]]), wide, 'valid')
    out = slow(np.interp(u, uv[:, 0], out))
    # At the wheel no photo says how far out it stands. It bent outward by 25 mm there, past the bumper's own edge.
    out[:6] = out[6]
    return u, slow(np.interp(u, uv[:, 0], uv[:, 1])), out


STRIP_FOOT = _strip_foot()


def valance():
    """The black strip under the rear bumper, both edges off photos of this car: 20 mm high at the wheel, 105 in the middle."""
    foot = np.stack(STRIP_FOOT[:2], 1)
    # Its end at the wheel goes on where the bumper's edge ends, and leans back as that does.
    foot[0, 0] += 6
    return sk.join(on('valance')[:1] + [3, 0], on('valance')[1:], foot[::-1])


def valance_form(uv):
    """How deep the strip is pressed in: a round lip along the paint, a groove below it, in the middle a long slot, and further out toward its foot."""
    top = on('valance')
    top = np.interp(uv[:, 0], *top[np.argsort(top[:, 0])].T)
    low, out = (np.interp(uv[:, 0], STRIP_FOOT[0], one) for one in STRIP_FOOT[1:])
    down, high = top - uv[:, 1], np.clip((top - low - 50) / 30, 0, 1)
    soft = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    lip = -7 * np.exp(-(((down - 12) / 9) ** 4))
    groove = 5 * np.exp(-(((down - 29) / 4) ** 2))
    slot = 9 * soft((down - 58) / 3) * soft((76 - down) / 3) * soft((490 - np.abs(END - uv[:, 0])) / 8)
    return lip + high * (groove + slot) - out * soft(down / np.maximum(top - low, 10))


def spread(line, n):
    """The same line with `n` places at even steps."""
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    return np.stack([np.interp(np.linspace(0, s[-1], n), s, one) for one in line.T], 1)


def _shelf_edge(n=56, m=40):
    """
    Where the rear bumper's face turns in to the tailgate, on the skin: (u, v) from the tail lamp's foot down beside the tailgate, round the corner, and along the
    shelf to the car's middle. In press-r34 and this car's own photos that's one crease that runs out at the lamp. And the tailgate's edge beside each of its places.
    """
    side_, shelf_ = np.array([ring.onto([p])[0] for p in L['tailgate-side']]), on('ledge')
    side_, shelf_ = side_[side_[:, 1] > 683], shelf_[shelf_[:, 1] < 629]
    a, b = side_[-1], shelf_[0]
    # Both ends' ways meet in the corner. A parabola rounds it.
    way_a, way_b = a - side_[-5], shelf_[3] - b
    t = np.linalg.solve(np.stack([way_a, -way_b], 1), b - a)[0]
    corner, s = a + t * way_a, np.linspace(0, 1, 15)[1:-1, None]
    bend = (1 - s) ** 2 * a + 2 * s * (1 - s) * corner + s**2 * b
    upper, lower = sk.join(side_, bend[:7]), sk.join(bend[6:], shelf_)
    return np.vstack([spread(upper, n), spread(lower, m)[1:]]), np.vstack([spread(L['tailgate-side'], n), spread(L['tailgate-bottom'], m)[1:]])


SHELF_EDGE, SHELF_FOOT = _shelf_edge()


def rear_bumper():
    return sk.join(on('quarter-bumper'), on('arch-rear-a'), on('valance')[1:], SHELF_EDGE[::-1], on('taillamp-bottom', back=True))


def hood_line():
    lamp = hood.onto(L['lamp-upper'])
    k = int(np.argmin(np.linalg.norm(lamp - on('hood-front', hood)[0], axis=1)))
    # Its corner is where the wipers' cover begins. From there on the fender runs along that and the windshield.
    side_ = L['hood-side'][L['hood-side'][:, 2] > L['hood-rear'][0][2] + 5]
    return sk.join(on('hood-front', hood, True), lamp[:k][::-1], hood.onto(side_)[::-1], on('hood-rear', hood))


def pillar_face(uv):
    """
    How much deeper the pillar's face in the rear edge of the front door's opening is than the rest of the frame: 80 to 85 mm from its outer edge to the step,
    about 60 at the lower end of the labels, by David's photo (docs/this-car.md).
    """
    line = on('door-mid')
    line = line[np.argsort(line[:, 1])]
    rear = np.clip((uv[:, 0] - np.interp(uv[:, 1], *line[:, ::-1].T) + 60) / 40, 0, 1)
    return rear * np.interp(uv[:, 1], [330, 410, 520, 960, 1060], [0, 32, 53, 53, 0])


def tailgate():
    """The painted part below the glass, down to the bumper."""
    return sk.join(on('rear-glass-low', gate, True), on('taillamp-inner', gate, True)[int(np.argmin(np.linalg.norm(L['taillamp-inner'][::-1] - L['rear-glass-low'][0], axis=1))) + 1 :], on('tailgate-side', gate), on('tailgate-bottom', gate))


def gutter(v):
    """How much further in the tailgate's opening runs at a height, for the gas struts, which stand outside of its seal: 0 to 1."""
    t = np.clip((v - 950) / 45, 0, 1)
    return t * t * (3 - 2 * t)


def rear_glass():
    top = L['rear-glass-side'][-1]
    edge = on('rear-glass-side', gate)
    # Below the spoiler it keeps clear of the spoiler's sides.
    edge = edge - np.stack([np.interp(edge[:, 1], [1380, 1405], [3, 30]), np.zeros(len(edge))], 1)
    return sk.join(on('rear-glass-low', gate, True), edge, [[0, top[1] + 22]])


def roof_line():
    ditch = DITCH_LINE[:, [0, 2]] - [4, 0]
    front = on('windshield-upper', roof, True) - [0, 3]
    return sk.join(front, ditch[:-1], roof_end()[::-1])


# The windshield's lower edge, under the wipers' cover, by how far from the middle: a fit of twelve photos (docs/measurements/engine-bay.md) has the middle at 1290 and 600 out at 1209.
windshield_low = lambda x: 1290 - 81 * (x / 600) ** 2


def windshield_foot(x):
    """A place on the glass at its lower edge, for the cowl that reaches under it: (up, front)."""
    z = windshield_low(abs(x))
    return float(glass(np.array([[abs(x), z]], float))[0][0][1]), float(z)


def windshield():
    # The roof's folded edge reaches down behind it.
    upper = on('windshield-upper', glass, True) + [0, 4]
    side = on('pillar-a', glass) - [4, 0]
    low = windshield_low
    # All along the pillar, from its foot up. Until 2027 only its two ends counted, and the glass stood 40 mm off the pillar between them.
    side = side[(side[:, 1] < low(side[:, 0]) - 3) & (side[:, 1] > upper[:, 1].max() + 5)]
    side = side[np.argsort(-side[:, 1])]
    end = side[0]
    return sk.join([[0, low(0)]], np.array([[x, low(x)] for x in np.linspace(80, end[0] - 12, 12)]), side, upper[::-1])
