"""
How the engine's moving parts depend on each other, worked out from layout.json: crank train, valve train with the shape of its cams, and both
chains. No Blender in here. `build.py` draws from it, and

    python3 assemblies/engine-core/train.py --write

puts the curves and the chains' lines into the parts list, so that the list and the drawn cams never drift apart.

Two frames, in mm. The engine's: x along the cylinders from number 1, y up from the head cover's rim, z to the front. In the valve train:
v up from the block's upper face, and w away from the bores' middle, so intake and exhaust side are mirror images. Angles around the
shafts count from up toward the front, as they turn.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, 'layout.json'), encoding='utf8') as _file:
    L = json.load(_file)
SIDES = {'intake': 1, 'exhaust': -1}

# ---------------------------------------------------------------- Crank train


def pin_height(crank):
    """The piston pin above the crank's axis, for a crank pin `crank` degrees past the top, and the rod's lean."""
    a = math.radians(crank)
    aside = L['radius'] * math.sin(a) - (L['bores'] - L['crank'][1])
    return L['radius'] * math.cos(a) + math.sqrt(L['rod'] ** 2 - aside ** 2), -math.asin(aside / L['rod'])


# ---------------------------------------------------------------- Valve train

_a = math.radians(L['valveAngle'])
ALONG = (math.sin(_a), math.cos(_a))  # up a valve's stem, as (w, v)


def dot(p, q):
    return p[0] * q[0] + p[1] * q[1]


def plus(p, q, by=1):
    return p[0] + q[0] * by, p[1] + q[1] * by


def roof(w):
    """The chamber's roof above the block's face."""
    return L['roof'] - math.tan(_a) * abs(w)


def face():
    """The middle of a closed valve's lower face. It lies in the roof."""
    return L['valveFace'], roof(L['valveFace'])


def side(name):
    """Everything that stays put on one side: where the valve's tip, the rocker's pad, the roller, and the camshaft are when the valve is closed."""
    tip = plus(face(), ALONG, L[name]['length'] + L['cap'])
    roller = tuple(L['roller'][:2])
    base = L['base'] if name == 'intake' else L['baseExhaust']
    # The exhaust cam is a bit bigger, so its roller sits lower, as far as the drawing can tell.
    return {'tip': tip, 'pad': plus(tip, ALONG, L['pad']), 'roller': roller, 'cam': plus(roller, ALONG, base + L['roller'][2]), 'base': base}


def swung(point, by):
    """A point on the rocker after it has turned by `by` radians, pressing the valve open."""
    x, y = plus(point, L['pivot'], -1)
    c, s = math.cos(by), math.sin(by)
    return L['pivot'][0] + x * c - y * s, L['pivot'][1] + x * s + y * c


def lift(name, by):
    s = side(name)
    return dot(plus(s['pad'], swung(s['pad'], by), -1), ALONG)


def widest(name):
    """How far the rocker turns on the cam's nose."""
    s, low, high = side(name), 0, 0.5
    for _ in range(60):
        mid = (low + high) / 2
        if math.dist(swung(s['roller'], mid), s['cam']) < L['nose'][name] + L['roller'][2]:
            low = mid
        else:
            high = mid
    return low


def half(name):
    """Half of how long a valve is open, in degrees of the cam."""
    return (L['closes'][name] - L['opens'][name]) / 4


def peak(name, cylinder=1):
    """The cam's turn where this cylinder's valve is widest open."""
    return (L['opens'][name] + L['closes'][name]) / 4 + L['fires'][cylinder - 1] / 2


def rocks(name, cam, cylinder=1):
    """The rocker's turn in radians for a turn of the camshaft in degrees."""
    off = (cam - peak(name, cylinder) + 180) % 360 - 180
    u = off / half(name)
    return widest(name) * ((1 + math.cos(math.pi * u)) / 2) ** 0.85 if abs(u) < 1 else 0.0


def toward_roller(name):
    """The direction from the camshaft to its roller, as an angle from up toward the front."""
    s = side(name)
    w, v = plus(s['roller'], s['cam'], -1)
    return math.degrees(math.atan2(w * SIDES[name], v))


def cam_shape(name, step=1.5):
    """
    The cam of cylinder 1 when its shaft stands at 0, as (radius, angle in degrees from up toward the front). It's what the roller leaves when it goes
    around the cam: the path of its middle, moved in by its radius.
    """
    s, n = side(name), round(360 / step)
    path = []
    for k in range(n):
        turn = 360 * k / n
        w, v = plus(swung(s['roller'], rocks(name, turn)), s['cam'], -1)
        # Seen from the cam, the roller goes around backward.
        a = math.atan2(w * SIDES[name], v) - math.radians(turn)
        r = math.hypot(w, v)
        path.append((r * math.cos(a), r * math.sin(a)))
    out = []
    for k in range(n):
        p, q = path[k - 1], path[(k + 1) % n]
        x, y = q[0] - p[0], q[1] - p[1]
        size = math.hypot(x, y)
        nx, ny = -y / size, x / size
        if nx * path[k][0] + ny * path[k][1] > 0:
            nx, ny = -nx, -ny
        x, y = path[k][0] + nx * L['roller'][2], path[k][1] + ny * L['roller'][2]
        out.append((math.hypot(x, y), math.degrees(math.atan2(y, x))))
    return out


# ---------------------------------------------------------------- Chains


def in_engine(name, point):
    """(w, v) as the engine's (y, z)."""
    return L['deck'] + point[1], L['bores'] + SIDES[name] * point[0]


def on(center, radius, angle):
    """A place on a circle around (y, z). Angles in radians, from up toward the front."""
    return center[0] + radius * math.cos(angle), center[1] + radius * math.sin(angle)


def angle_of(center, point):
    return math.atan2(point[1] - center[1], point[0] - center[0])


def outside(one, two):
    """The straight stretch from circle `one` to `two`, ((y, z), radius) each, on the side that a chain turning up toward front runs on."""
    (c, r), (d, q) = one, two
    way, far = angle_of(c, d), math.dist(c, d)
    a = way - math.pi / 2 + math.asin((q - r) / far) * -1
    return on(c, r, a), on(d, q, a)


def arc(center, radius, start, end, step=2.0):
    """Points from one angle to another, the short way when `end` is below `start`."""
    n = max(2, round(abs(end - start) * radius / step))
    return [on(center, radius, start + (end - start) * k / n) for k in range(n + 1)]


def length(points):
    return sum(math.dist(points[k - 1], points[k]) for k in range(len(points)))


def after(angle, start):
    """The same angle, at or after `start`."""
    return start + (angle - start) % (2 * math.pi)


# A chain's pins lie a hair inside the pitch circle here, so that each tooth takes exactly one pitch.
def ring(teeth, pitch):
    return teeth * pitch / (2 * math.pi)


CRANK = tuple(L['crank'])
_i, _x = side('intake'), side('exhaust')
CAMS = {'intake': in_engine('intake', _i['cam']), 'exhaust': in_engine('exhaust', _x['cam'])}


def main_line(bow):
    """The timing chain's line around exhaust cam, intake cam, and crank, whose slack side is pressed in along a big circle of radius `bow`."""
    c, p = L['chain'], L['chain']['pitch']
    e, i, k = (CAMS['exhaust'], ring(c['cam'], p)), (CAMS['intake'], ring(c['cam'], p)), (CRANK, ring(c['crank'], p))
    top, front = outside(e, i), outside(i, k)
    # The big circle touches both sprockets' circles from the rear.
    r1, r2, far = bow + k[1], bow + e[1], math.dist(k[0], e[0])
    along = (r1 ** 2 - r2 ** 2 + far ** 2) / (2 * far)
    aside = math.sqrt(r1 ** 2 - along ** 2)
    way = ((e[0][0] - k[0][0]) / far, (e[0][1] - k[0][1]) / far)
    middle = (k[0][0] + way[0] * along + way[1] * aside, k[0][1] + way[1] * along - way[0] * aside)
    leave, meet = angle_of(k[0], middle), angle_of(e[0], middle)
    a = angle_of(k[0], front[1])
    points = arc(k[0], k[1], a, after(leave, a))
    b, d = angle_of(middle, on(k[0], k[1], leave)), angle_of(middle, on(e[0], e[1], meet))
    points += arc(middle, bow, b, b + ((d - b + math.pi) % (2 * math.pi) - math.pi))[1:]
    a = angle_of(e[0], top[0])
    points += arc(e[0], e[1], meet, after(a, meet))[1:]
    a, b = angle_of(i[0], top[1]), angle_of(i[0], front[0])
    points += arc(i[0], i[1], a, after(b, a))
    return points, (middle, bow, b)


def main_chain():
    """The line that is just as long as the chain."""
    want = L['chain']['links'] * L['chain']['pitch']
    low, high = 200.0, 20000.0
    for _ in range(80):
        mid = math.sqrt(low * high)
        # The smaller the circle, the deeper it presses, and the longer the line.
        if length(main_line(mid)[0]) > want:
            low = mid
        else:
            high = mid
    return main_line(low)


def pump_chain():
    """The oil pump's sprocket sits where the chain is tight. Returns the line and the pump's place."""
    c = L['pump']
    r, q, want = ring(c['crank'], c['pitch']), ring(c['pump'], c['pitch']), c['links'] * c['pitch']
    way, low, high = math.radians(c['toward']), 40.0, 200.0

    def line(far):
        there = on(CRANK, far, way)
        one, two = (CRANK, r), (there, q)
        front, back = outside(one, two), outside(two, one)
        a, b = angle_of(CRANK, back[1]), angle_of(CRANK, front[0])
        points = arc(CRANK, r, a, after(b, a), 1.5)
        a, b = angle_of(there, front[1]), angle_of(there, back[0])
        return points + arc(there, q, a, after(b, a), 1.5), there

    for _ in range(60):
        mid = (low + high) / 2
        if length(line(mid)[0]) < want:
            low = mid
        else:
            high = mid
    return line(low)


def pins(points, pitch, count):
    """Every pin at rest: where, and the angle of its link."""
    out, k, gone = [], 0, 0.0
    closed = points + [points[0]]
    for n in range(count + 1):
        want = n * pitch
        while k < len(points) - 1 and gone + math.dist(closed[k], closed[k + 1]) < want:
            gone += math.dist(closed[k], closed[k + 1])
            k += 1
        far = math.dist(closed[k], closed[k + 1]) or 1
        t = min(1, (want - gone) / far)
        out.append((closed[k][0] + (closed[k + 1][0] - closed[k][0]) * t, closed[k][1] + (closed[k + 1][1] - closed[k][1]) * t))
    return [(out[n], math.atan2(out[n + 1][1] - out[n][1], out[n + 1][0] - out[n][0])) for n in range(count)]


def gap_at(center, radius, links):
    """The angle of a pin that lies on a sprocket: a gap between two teeth belongs there."""
    return min(((abs(math.dist(center, p) - radius), angle_of(center, p)) for p, _ in links))[1]


def compression():
    """How often the chamber's room above a flat piston fits into the cylinder: room under the roof, and the gasket."""
    r, n, room = L['bore'] / 2, 400, 0.0
    for k in range(n):
        w = -r + 2 * r * (k + 0.5) / n
        room += max(0.0, roof(w)) * 2 * math.sqrt(r * r - w * w) * 2 * r / n
    room += (L['gasket'] + top_gap()) * math.pi * (r + 0.5) ** 2
    return (math.pi * r * r * 2 * L['radius'] + room) / room


def top_gap():
    """From the piston's crown at the top to the block's face. Below 0, it stands above."""
    return L['deck'] - (CRANK[0] + max(pin_height(k / 10)[0] for k in range(-100, 100)) + L['crown'])


def room_left(name, ahead=0.0):
    """The least room between a cylinder's open valves and its piston's flat crown in two turns, in mm, and the crank's turn where that is."""
    # The lowest place of a valve is its rim, on the outer side.
    low = face()[1] - L[name]['head'] / 2 * math.sin(_a)
    crown = lambda crank: CRANK[0] + pin_height(crank)[0] + L['crown'] - L['deck']
    return min((low - lift(name, rocks(name, crank / 2 + ahead)) * ALONG[1] - crown(crank), crank) for crank in range(720))


def points_of(line, x):
    return [[x, round(y, 3), round(z, 3)] for y, z in line]


def write():
    """Puts the curves and the chains' lines where the parts list has them. `parts fmt` lays the files out afterward."""
    parts = os.path.join(HERE, '../../parts')
    with open(os.path.join(parts, 'couplings.json'), encoding='utf8') as file:
        couplings = json.load(file)
    by_id = {one['id']: one for one in couplings}
    for name in SIDES:
        far, wide = widest(name), half(name)
        # Closed all around but for its hump, which gets a point every 3 degrees.
        mid = peak(name)
        humps = sorted(((mid + wide * k / 22) % 360, lift(name, rocks(name, mid + wide * k / 22))) for k in range(-22, 23))
        table = [[round(turn, 3), round(open_, 3)] for turn, open_ in humps]
        at_zero = round(lift(name, rocks(name, 0)), 3)
        by_id[f'valve-{name}-1-cam']['points']['value'] = [[0, at_zero], *[one for one in table if 0 < one[0] < 360], [360, at_zero]]
        # The rocker's turn for a valve that's open so far. Seen from the car's left, the intake side presses down backward.
        steps = [far * k / 6 for k in range(7)]
        by_id[f'rocker-{name}-1-press']['points']['value'] = [[round(lift(name, one), 3), round(-SIDES[name] * math.degrees(one), 3)] for one in steps]
    with open(os.path.join(parts, 'couplings.json'), 'w', encoding='utf8') as file:
        json.dump(couplings, file, ensure_ascii=False, indent=2)
    with open(os.path.join(parts, 'engine.json'), encoding='utf8') as file:
        engine = json.load(file)
    lines = {'timing-chain-run': points_of(main_chain()[0], L['chain']['x']), 'oil-pump-chain-run': points_of(pump_chain()[0], L['pump']['x'])}
    for assembly in engine['assemblies']:
        for part in assembly.get('parts', []):
            for joint in part.get('motion', []):
                if joint['id'] in lines:
                    joint['path']['value'] = lines[joint['id']]
                for name in SIDES:
                    if joint['id'].startswith(f'valve-{name}-') and joint['joint'] == 'slide':
                        joint['limits']['max'] = round(lift(name, widest(name)), 2)
    with open(os.path.join(parts, 'engine.json'), 'w', encoding='utf8') as file:
        json.dump(engine, file, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    if '--write' in sys.argv:
        write()
    for name in SIDES:
        print(name, 'lift', round(lift(name, widest(name)), 2), 'rocker', round(math.degrees(widest(name)), 2), 'cam at', [round(v, 1) for v in CAMS[name]], 'widest', round(max(r for r, _ in cam_shape(name)), 2), round(min(r for r, _ in cam_shape(name)), 2), 'open for', 4 * half(name))
    line, (middle, bow, _) = main_chain()
    straight = main_line(19000)[0]
    print('timing chain', round(length(line), 2), 'bow', round(bow), 'without a bow', round(length(straight), 1), 'cams apart', round(math.dist(*CAMS.values()), 1))
    line, there = pump_chain()
    print('pump chain', round(length(line), 2), 'pump at', [round(v, 1) for v in there], 'from the crank', round(math.dist(there, CRANK), 1))
    for name, ahead in (('intake', 0), ('intake', L['shift']), ('exhaust', 0)):
        print('least room between valve and piston:', name, 'ahead by', ahead, [round(v, 1) for v in room_left(name, ahead)])
    print('compression', round(compression(), 2), 'gap at the top', round(top_gap(), 2))
