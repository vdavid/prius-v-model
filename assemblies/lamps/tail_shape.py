"""
Where a tail lamp ends inside of the car, for all who share that place: the lamp's housing, the body's panel behind it, and the boot's trim in front of that.
Left side only, in the car's millimeters.

The flat field that the seal lies on, with the opening for both sockets, is off a photo of a used lamp from before the facelift (81551-47200): body, panel, and seal
kept their numbers. Its seal is 53% of the lamp's height there, and its sockets sit at 46 and 26% of it. How deep it lies is by what stands around it: the frame of the
tailgate's opening, its seal, and the gas strut.
"""
import numpy as np

from shape import *  # noqa: F403

FRONT, BOTTOM, INNER = (ring(on(k) if k != 'taillamp-inner' else ring.onto(L[k]))[0] for k in ('taillamp-front', 'taillamp-bottom', 'taillamp-inner'))
OUTLINE = np.vstack([on('taillamp-front'), on('taillamp-bottom'), ring.onto(L['taillamp-inner'])])
LOW, HIGH = 836.0, 1226.0
# The bulbs, from behind: (left, up) of their middles, in the middle of the fields that they light.
TURN, LAST = (674.0, 994.0), (686.0, 895.0)
SLOPE = 0.25
FOAM = 6.0
# The stud through the seal's corner, and the two with a foam ring of their own.
STUDS = ((645.0, 950.0), (661.0, 1136.0), (711.0, 1046.0))


def flat(y):
    """How far in front the housing's flat back is at a height."""
    return np.interp(y, [800, 1060, 1110, 1150, 1200, 1232], [-2072.5, -2007.5, -1998, -2003, -2030, -2044])


def reach(y):
    """The skin from the lamp's front edge to its inner one at a height, as u."""
    a, b = OUTLINE, np.roll(OUTLINE, -1, 0)
    cross = (a[:, 1] > y) != (b[:, 1] > y)
    t = (y - a[cross, 1]) / (b[cross, 1] - a[cross, 1])
    u = a[cross, 0] + (b[cross, 0] - a[cross, 0]) * t
    ends = sorted([u.min(), u.max()], key=lambda v: -ring(np.array([[v, y]]))[0][0][2])
    return ends


def skin_x(y, z):
    return float(ring(at(z, y)[None])[0][0][0])


def field(y):
    """The two ends of the flat back at a height: how far left its inner and its outer one are."""
    inner = float(np.interp(y, [830, 850, 880, 905, 930, 960, 1010, 1060, 1150, 1232], [694, 676, 651, 636, 630, 627, 624, 629, 641, 632]))
    return inner, max(inner + 6, skin_x(y, float(flat(y))) - 34)


def edge(y):
    """Where the lamp's front edge is, or below it the rear end of the side panel."""
    if y < 851:
        return float(np.interp(y, [815, 851], [-1938, -2005]))
    k = np.argsort(FRONT[:, 1])
    return float(np.interp(y, FRONT[k, 1], FRONT[k, 2]))


def panel_line(y):
    """The body's panel at a height, from inside out: the flat field and its two ends, and where it meets the skin."""
    a, b = field(y)
    z = float(flat(y)) + FOAM
    front = max(edge(y) + 14, z + 6)
    x = skin_x(y, front)
    return [(a, z), (b, z), (max(b + 1, x - 32), max(z + 1, front - 4)), (x - (5 if y > 830 else 24), front)]


def room(y, z):
    """How far left the boot's trim may go, so that it stays before that panel, with room for sockets, and for the harness that comes in outside of it."""
    (_, near), (b, _), (c, inside_), (d, front) = panel_line(min(max(y, 760), 1225))
    if z > -1850:
        return 1e9
    # The harness to the lamp comes in between the trim and the skin.
    duct = 60 * float(np.exp(-(((y - 905) / 45) ** 2)) * np.clip((-1850 - z) / 50, 0, 1))
    if z > front + 8:
        return skin_x(y, z) - 3 - duct
    out = float(np.interp(z, [near, inside_, front], [b, c, d])) - 12 - duct
    # Higher up, the channel of the tailgate's gas strut is in the way, too.
    stop, side = near + float(np.interp(y, [832, 858], [6, 40])), 573
    if y > 1000:
        stop, side = max(stop, float(np.interp(y, [1000, 1030, 1060, 1090], [-1990, -1950, -1894, -1856]))), 530
    t = np.clip((z - stop) / 22, 0, 1)
    return side + (out - side) * t * t * (3 - 2 * t)


def on_flat(x, y, by=0.0):
    """A place on the flat back, `by` mm in front of it, and the way that it looks."""
    n = np.array([0, -SLOPE, 1]) / np.hypot(1, SLOPE)
    return np.array([x, y, -2272.5 + SLOPE * y]) + n * by, n


# The opening in the body and in the seal: around both sockets, narrower between them.
def opening(by=0.0):
    points = [(np.array(c), r) for c, r in ((TURN, 31), ((678.0, 946.0), 23), (LAST, 26))]
    out = []
    for t in np.linspace(0, 2 * np.pi, 64, endpoint=False):
        way = np.array([np.cos(t), np.sin(t)])
        mid = np.array([674, 945.0])
        s = np.linspace(0, 140, 561)[:, None] * way + mid
        far = min_far(s, points)
        out.append(s[int(np.flatnonzero(far < 0)[-1])] + way * by)
    return np.array(out)


def min_far(s, points):
    """How far places are outside of circles strung on a line."""
    best = np.full(len(s), 1e9)
    for (a, r), (b, q) in zip(points[:-1], points[1:]):
        t = np.clip(((s - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
        best = np.minimum(best, np.linalg.norm(s - (a + t[:, None] * (b - a)), axis=1) - (r + (q - r) * t))
    return best


if __name__ == '__main__':
    for y in (770, 815, 850, 880, 960, 1060, 1150, 1210):
        print(y, np.round(field(y)), np.round(panel_line(y)), [np.round(ring([[u, y]])[0][0]).tolist() for u in (reach(y) if y > LOW else [])], round(room(y, -1960)), round(room(y, -2010)))
