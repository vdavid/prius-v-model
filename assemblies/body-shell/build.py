"""
Builds the body under its outer panels, as one piece, with Blender: frames of the door and tailgate openings, sills, floor, wheel houses,
and the sides of the engine bay. The openings follow the panels' own lines (assemblies/body/shape.py), inset. Everything else is plain, and
by eye. Run by blender/make.sh.

Places are [left, up, front] in mm from the ground midway between the axles.
"""
import math
import os
import sys

import numpy as np

sys.dont_write_bytecode = True
FOLDER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, FOLDER)
sys.path.insert(0, os.path.join(FOLDER, '../body'))
sys.path.insert(0, os.path.join(FOLDER, '../../blender'))
from kit import *  # noqa: E402, F403
from shape import *  # noqa: E402, F403
from skin import car, even, moved, panel, rounded  # noqa: E402
import skin as sk  # noqa: E402
import members  # noqa: E402
import pans  # noqa: E402

PAINT, LINER = 'paint-car', 'plastic-black-grained'
# What's bolted to it, goes through it in a rubber, or presses on it.
MEANT = [('body-shell', name) for name in ('front-belt-left-adjuster', 'front-belt-right-adjuster', 'look-cowl-reinforcement-bolt', 'cowl-side-brace', 'front-door-hinge', 'rear-door-hinge', 'front-door-striker', 'rear-door-striker', 'front-door-opening-seal', 'rear-door-opening-seal', 'front-door-seal', 'rear-door-seal', 'tailgate-seal', 'tailgate-strut-bracket',
                                           'front-door-check-strap-bracket', 'rear-door-check-strap-bracket', 'tailgate-hinge-body', 'tailgate-striker', 'front-strut-mount', 'front-strut-bearing', 'front-spring-seat', 'rear-spring-upper-pad',
                                           'front-seat-left-bolt', 'front-seat-right-bolt', 'middle-seat-left-bolt', 'middle-seat-right-bolt', 'middle-seat-center-bolt', 'third-seat-bolt', 'accelerator-bolt', 'front-belt-left-guide', 'front-belt-right-guide', 'middle-belt-left-guide', 'middle-belt-right-guide',
                                           'parking-brake-cable', 'parking-brake-equalizer', 'parking-brake-tunnel-bracket', 'brake-tube-clip', 'rear-speed-wire-bend', 'exhaust-hanger', 'brake-booster', 'brake-pedal-bracket', 'roof-pad', 'engine-side-cover', 'tailgate-sill-plate', 'brake-tube-floor', 'air-duct-end', 'middle-belt', 'kick-panel', 'headlining', 'tailgate-garnish', 'cabin-carpet', 'look-subframe-front-bolt')]


def band(geo, skin_, loop, rows, open_ends=False, flips=(1, -1), more=lambda uv: 0.0, wide=lambda uv: np.zeros(len(uv)), closes=False, face=None, push=None, layer=None, raw=False):
    """A frame around an opening: rows of (inset, depth) from the skin's edge inward. `more(uv)`: how much deeper it lies at a place, `wide(uv)`: how much further in it ends, and `push(uv)`: how much further out of the car its deep outer side stands."""
    loop = loop if raw else even(rounded(loop, 18), 14, not open_ends)
    lines = []
    if layer:
        # A second sheet right behind it, `(rows, thickness, where)`, in one strip for each stretch of the loop that `where(places)` names.
        behind, t, where = layer
        band_ = Geo()
        inner = band(band_, skin_, loop, behind, open_ends, (), more, wide, False, face, push, raw=True)
        here = where(inner[2])
        starts = [i for i in range(len(here)) if here[i] and not here[i - 1]]
        for i in starts:
            run = [i]
            while here[(run[-1] + 1) % len(here)] and len(run) < len(here):
                run.append((run[-1] + 1) % len(here))
            if len(run) > 3:
                members.sheet(geo, [[line[k] for line in inner] for k in run[::3]], t, step=(60, 40), flips=flips, r=3)
    if closes:
        # Up to the side panel's edge, where the frame lies too deep to meet it.
        k = np.clip((loop[:, 1] - 1225) / 20, 0, 1)[:, None]
        p, n, *_ = skin_(moved(skin_, loop, 3 - 10 * k))
        lines.append(p - n * (29 - 15 * k))
    for inset, deep in rows:
        # Beside that deep side the rear door's front edge swings in, so it stands back a bit.
        back_ = 9 * np.clip(face(loop) / 30, 0, 1) * (deep < 60) * (inset < 20) if face else 0.0
        at = moved(skin_, loop, inset + np.reshape(wide(loop) * (inset > 27) + back_, (-1, 1)))
        if closes:
            # Its two ends stay on the car's middle. They went out by the inset, which left the flange open for 80 mm there, and rain passed the tailgate's seal.
            for end, beside_ in ((0, 1), (-1, -2)):
                if loop[end, 0] < 0.5:
                    at[end] = 0, at[beside_, 1]
        p, n, *_ = skin_(at)
        down = np.reshape(more(loop) if deep < 60 else 0.0, (-1, 1))
        if face:
            # A deep, flat side: `face(uv)` mm more between the frame's outer edge and its step.
            down = down + np.reshape(face(loop), (-1, 1)) * min(1, max(0, (deep - 26) / 31))
        lines.append(p - n * (deep + down) + (np.outer(push(loop), [1, 0, 0]) if push and deep < 60 else 0))
    if raw:
        return lines
    if closes:
        members.FRAME[:] = lines[1:]
    n = len(loop)
    for flip in flips:
        verts = [car(q * [flip, 1, 1]) for line in lines for q in line]
        faces = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(lines) - 1) for i in range(n - (1 if open_ends else 0))]
        # Seen from the opening, in whichever way round the loop runs.
        turn = 1 if (sk.area(loop) > 0) == (flip > 0) else -1
        geo.add(verts, [f[::turn] for f in faces], PAINT, sharp=50)
    return lines[0]


def wall(geo, mat, points, thick=1.5, flips=(1, -1)):
    """A flat or bent sheet through rows of places, on both sides of the car."""
    for flip in flips:
        rows = [[car(np.array(p, float) * [flip, 1, 1]) for p in row] for row in points]
        n = len(rows[0])
        geo.add([v for row in rows for v in row], [(k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i)[::flip] for k in range(len(rows) - 1) for i in range(n - 1)], mat, sharp=40)


def openings(geo):
    rows = size([(-2, 15), (2, 40), (11, 57), (30, 58), (31, 74)], 'guessed', 'frame of the door openings')
    front = sk.join(on('door-front'), on('door-sill'), on('door-mid', back=True), between(upper, B_TOP, BAR_TOP), between(lower, BAR_LOW, BELT_F))
    rear = sk.join(on('door-mid'), on('door-rear'), [level(upper, -1010)], between(upper, C_TOP, B_TOP))
    # A door's front edge swings in when it opens, up to 40 mm.
    ahead = lambda start: lambda uv: 34 * np.clip((start + 60 - uv[:, 0]) / 40, 0, 1) * (uv[:, 1] < 1010)
    second = ([(-2.4, 24), (-1, 41.5), (8.5, 60), (27.5, 60.8), (28.4, 75)], members.T['second'], lambda p: (p[:, 1] > 350) & (p[:, 1] < 1370) & ~((np.abs(p[:, 1] - 866) < 26) & (p[:, 2] < 200) & (p[:, 2] > -300)))
    band(geo, ring, front, rows, layer=second, more=ahead(on('door-front')[:, 0].max()), face=pillar_face)
    band(geo, ring, rear, rows, layer=second, more=ahead(on('door-mid')[:, 0].max()))
    # Behind the front hinges: the post that carries them, with an edge for the door's seal.
    line = even(on('door-front'), 24)
    line = line[(line[:, 1] > 330) & (line[:, 1] < 930)]
    rows_ = [ring(line + [d, 0])[0] - ring(line + [d, 0])[1] * deep for d, deep in ((31, 74), (100, 74), (104, 85))]
    wall(geo, PAINT, [row.tolist() for row in rows_])
    # Behind the gap between the rear door and the quarter window.
    a, b = level(lower, -1246), level(upper, -1014)
    strip_ = np.array([a - [40, 0], a + [40, 0], b + [40, 0], b - [40, 0]])
    p, *_ = ring(strip_, -42)
    for flip in (1, -1):
        geo.add([car(q * [flip, 1, 1]) for q in p], [(0, 1, 2, 3)[::flip]], LINER)
        # Its rear edge comes up to the window, so that what runs in at the gap goes down, and not around it.
        up_ = ring(strip_[1:3], -9)[0]
        geo.add([car(q * [flip, 1, 1]) for q in (p[1], up_[0], up_[1], p[2])], [(0, 1, 2, 3)[::flip]], LINER)
    # Around the tailgate: from the glass's upper edge down to the bumper, across the middle.
    whole = sk.join(on('tailgate-bottom', gate, True), on('tailgate-side', gate, True), on('taillamp-inner', gate)[2:22], on('rear-glass-side', gate)[1:], [[545, 1438], [505, 1458], [0, 1476]])
    edge = band(geo, gate, whole[::-1], [(4, 30), (8, 50), (13, 58), (28, 59), (39, 62), (42, 62), (43, 106)], open_ends=True, closes=True, more=lambda uv: (100 * gutter(uv[:, 1]) + 58 * np.clip((uv[:, 1] - 1180) / 70, 0, 1)) * np.clip((uv[:, 0] - 440) / 60, 0, 1), push=lambda uv: (32 + 34 * np.clip((uv[:, 1] - 1290) / 60, 0, 1)) * (1 - 0.6 * np.clip((uv[:, 1] - 1416) / 36, 0, 1)) * np.clip((uv[:, 1] - 1240) / 50, 0, 1) * np.clip((uv[:, 0] - 470) / 50, 0, 1), wide=lambda uv: 22 * np.clip((uv[:, 1] - 740) / 60, 0, 1) + 26 * gutter(uv[:, 1]) * np.clip((uv[:, 0] - 440) / 60, 0, 1))
    # Between it and the roof's end, under the hinges: the gutter that leads rain to both sides.
    top = edge[(edge[:, 1] > 1405) & (edge[:, 0] >= -1)]
    top = top[np.argsort(top[:, 0])]
    top[0, 0] = 0
    # Under the roof only: from its edge on the side panel comes down.
    across = np.minimum(top[:, 0], DITCH_LINE[-1][0] - 26)
    ends = np.stack([across, roof(np.stack([across, np.full(len(top), -1758.0)], 1))[0][:, 1] - 13, np.full(len(top), -1758.0)], 1)
    # Deep enough for the spoiler's front edge, which dips under the roof as the tailgate opens.
    low = (top + ends) / 2 - [0, 64, 0]
    members.GUTTER[:] = [top, low, ends - [0, 62, 0]]
    wall(geo, PAINT, [*(row.tolist() for row in members.GUTTER), ends.tolist()])


def wheel_houses(geo, ends=(1390, -1390), flips=(1, -1), steel=False, take=None):
    """The liners, parts of their own that assemblies/outside-fittings draws: from the rolled edge of each arch into a tunnel around the wheel, so that nobody looks past it into the body.
    `take`: a list that gets the liners' lines, for assemblies/outside-fittings/liners.py, which gives them ribs and a thickness.
    `steel`: the rear wheel's house itself, 7 mm around the liner. The damper stands in a pocket of it, which the liner leaves open."""
    r = size(372, 'guessed', 'wheel houses: 46 mm around the tire')
    for z, arch in ((1390, sk.join(on('arch-front-a'), on('arch-front-b'))), (-1390, sk.join(on('arch-rear-a', back=True), on('arch-rear-b')))):
        if z not in ends:
            continue
        front = z > 0
        edge = ring(even(arch, 12), -13)[0]
        turn = np.unwrap(np.arctan2(edge[:, 1] - 326, edge[:, 2] - z))
        order = np.argsort(turn)
        edge, turn = edge[order], turn[order]
        t = np.linspace(turn[0], turn[-1], 90)
        lip = np.stack([np.interp(t, turn, edge[:, k]) for k in range(3)], 1)
        far = np.hypot(lip[:, 1] - 326, lip[:, 2] - z)
        cross = lambda x, r_: [[a, 326 + q * math.sin(b), z + q * math.cos(b)] for a, q, b in zip(np.broadcast_to(x, len(t)), np.broadcast_to(r_, len(t)), t)]
        tunnel = np.maximum(r, far + 4)
        climb = 0 * t
        if front:
            # What the tire needs at full lock with the wheel pushed all the way up, by angle, off the suspension's own motion (`solids` in blender/cross.mjs), and 8 mm.
            need = np.interp(np.degrees(t), [-15, 0, 15, 30, 45, 60, 75, 90, 105, 120, 135, 150, 165, 180], [373, 368, 387, 413, 427, 430, 429, 418, 417, 427, 427, 418, 374, 353])
            climb = np.maximum(0, need - tunnel)
            tunnel = np.maximum(tunnel, need)
        else:
            # The 12 V battery stands right behind it.
            tunnel = np.where(np.sin(t) > 0.3, np.minimum(tunnel, 329 / np.maximum(-np.cos(t), 0.88)), tunnel)
        along, up = tunnel * np.cos(t), np.sin(t) > 0
        if front:
            # At full lock the tire's edge comes in to 488 mm from the middle. Above the wheel the liner ends at the spring.
            above = (np.sin(t) > np.where(along > 0, 0.5, 0.3))
            inner = np.where(above, 676, 466)
            # Beside the channel that carries the fender it ends at that.
            inner = np.where(above & (np.degrees(t) > 46) & (np.degrees(t) < 92), 713, inner)
            # The inner walls get lower toward their upper ends: the tire's corner passes there at full lock.
            turned = np.degrees(t)
            hole = np.where(above, tunnel, np.interp(turned, [12, 27, 164, 178], [212, 360, 356, 212]))
        else:
            # The damper stands in a pocket. In front of the wheel the axle's arm comes through, and behind it the filler's pipe passes inside.
            pocket = up & (np.abs(along + (87 if steel else 72)) < (124 if steel else 104))
            arm = (np.cos(t) > 0.25) & (np.sin(t) < 0.45)
            ahead = (np.cos(t) > 0.25) & up
            # Above the arm it's closed again: else one looks from outside at the floor over the tank.
            open_ = arm | (ahead & (np.sin(t) < 0.66))
            inner, hole = np.where(pocket, 499 if steel else 652, np.where(open_, 690, np.where(ahead, 668, 652))), np.where(open_ | (pocket & (not steel)), tunnel, 240)
            if steel:
                tunnel, inner = tunnel + np.where(np.cos(t) < -0.8, 0.3, 2), np.where(pocket, inner, inner - 7)
                hole = np.where(open_ | (np.sin(t) < 0.12), tunnel - 8, 200 + 0 * t)
                wide = lip[:, 0] - 40
                rows = [cross(wide, tunnel), cross(np.minimum(wide, inner + 12), tunnel), cross(inner, np.maximum(tunnel - 14, hole)), cross(inner, hole)]
                keep = (np.sin(t) > -0.15) | (z + tunnel * np.cos(t) < z)
                members.sheet(geo, [[list(p) for p, k in zip(row, keep) if k] for row in rows], members.T['wheel house'], side=-1)
                continue
        start = lip[:, 0].min() - 30
        lines = [lip.tolist(), (lip - [5, 0, 0]).tolist(), cross(np.where(climb > 4, lip[:, 0] - 17, start), tunnel), cross(np.minimum(start, inner + 12), tunnel), cross(inner, np.maximum(tunnel - 14, hole)), cross(inner, hole)]
        if take is not None:
            take.append(lines)
        else:
            wall(geo, LINER, lines, flips=flips)


# Around the spring: its axis at two heights, [left, up, front], and the tower's radius there.
TOWER = size([(567, 723, 1344, 104), (565, 757, 1341, 99.5), (563, 850, 1331, 94), (563, 862, 1329, 84), (563, 867, 1328, 80), (562, 880, 1325, 78), (562, 907.5, 1322, 73)], 'measured', 'strut towers: around the springs and their mounts of the suspension’s own model')


def bay(geo):
    """The strut towers. What stands around them is in members.py: aprons, plates, and rails."""
    for flip in (1, -1):
        # Its inner front side is flat where the brake fluid's tank stands. Below, it leaves 8 mm to the turning spring, and 3 to the engine's computer.
        flat = lambda t, y: 30.5 * smooth_((y - 861) / 5) * smooth_((0.43 - abs(t - 2.63 + 0.13 * smooth_((y - 868) / 6))) / 0.22)
        # Outward it's wider: at full lock the spring bows that way.
        bow = lambda t, y: 5 * smooth_((835 - y) / 40) * max(0.0, math.cos(t - 1.0)) ** 2
        turn = np.linspace(0, 2 * math.pi, 37)
        rows = [[(x + (q - flat(t, y) + bow(t, y)) * math.cos(t), y, z + (q - flat(t, y) + bow(t, y)) * math.sin(t)) for t in turn] for x, y, z, q in TOWER]
        x, y, z, _ = TOWER[-1]
        rows += [[(x + q * math.cos(t), y + d, z + q * math.sin(t)) for t in turn] for q, d in ((40, 1), (38, -3))]
        members.towers(geo, rows)
        break


def lamp_support(geo, flip):
    """From the apron to the lock's beam, below the lamp and its leveling motor. Bolted, so it's a part of its own: assemblies/outside-fittings."""
    loft(geo, PAINT, [[car([flip * (a + d), y + h, b]) for d, h in ((-8, -9), (8, -9), (8, 9), (-8, 9))][::flip] for a, y, b in ((668, 684, 1786), (650, 652, 1816), (560, 655, 1898), (534, 716, 1922))], caps=(False, False))


def lock_beam(geo):
    """The beam in front with the hood's lock, bolted too."""
    rows = [[car([x, 742 + dy - 0.00006 * x * x, 2046 - 0.00042 * x * x + dz]) for dy, dz in ((0, -26), (22, -22), (22, 22), (0, 26), (-22, 22), (-22, -22))] for x in np.linspace(-536, 536, 24)]
    loft(geo, PAINT, rows, caps=(False, False))


def smooth_(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def build():
    begin((0, 0, 0))
    geo = Geo()
    openings(geo)
    pans.pans(geo)
    bay(geo)
    wheel_houses(geo, ends=(-1390,), steel=True)
    members.members(geo, os.environ.get('ONLY', '').split(',') if os.environ.get('ONLY') else None)
    node('body-shell', None, None, geo, **FROM)


if __name__ == '__main__':
    build()
    finish(os.path.join(FOLDER, 'body-shell.glb'))
