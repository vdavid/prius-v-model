"""
Where things sit in the doors and the tailgate, read off photos of used parts and of an open car, through a camera fitted per photo to
the body's own lines. Writes places.json: numbers only.

    /opt/homebrew/bin/blender -b --factory-startup -P assemblies/doors/fit/places.py

A photo of a whole door, straight on, needs five or six of its corners. The lens is pulled toward 1.3 times the picture's width, and a
corner's miss is printed. What's `seen` lies on the outer skin moved in by `deep` mm, since a photo doesn't say how deep it is.
"""
import json
import os
import sys

import numpy as np

sys.dont_write_bytecode = True
FIT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(FIT, '../../body'))
from shape import *  # noqa: E402, F403


def rays(c, px, size):
    """The way from the camera through each pixel."""
    yaw, pitch, roll = c[3:6]
    ahead = np.array([np.sin(yaw) * np.cos(pitch), np.sin(pitch), np.cos(yaw) * np.cos(pitch)])
    right = np.cross(ahead, [0, 1, 0])
    right /= np.linalg.norm(right)
    down = np.cross(ahead, right)
    r = np.cos(roll) * right + np.sin(roll) * down, -np.sin(roll) * right + np.cos(roll) * down
    return ahead, r


def project(c, p, size):
    ahead, (a, b) = rays(c, None, size)
    q = np.asarray(p) - np.array(c[:3]) * 1000
    far = q @ ahead
    return np.stack([q @ a / far, q @ b / far], 1) * c[6] * size[0] + np.array(size) / 2


def fit(size, pairs, start, lens=1.3, loose=0.15):
    """Newton on the seven numbers of a camera: place in m, three angles, and the lens in picture widths."""
    px, world = np.array([p for p, _ in pairs], float), np.array([w for _, w in pairs], float)

    def miss(c):
        return np.r_[(project(c, world, size) - px).ravel() / 4, (c[6] - lens) / loose]

    best = None
    for far in (0.7, 1.0, 1.4):
        c = np.array([*(np.array(start[:3]) * [far, 1, 1] if abs(start[0]) > 1 else np.array(start[:3]) * [1, 1, far]), *start[3:], lens], float)
        for _ in range(200):
            m = miss(c)
            j = np.stack([(miss(c + np.eye(7)[k] * 1e-5) - m) / 1e-5 for k in range(7)], 1)
            c = c - np.clip(np.linalg.solve(j.T @ j + np.eye(7) * 1e-6, j.T @ m), -0.2, 0.2)
        if best is None or (miss(c) ** 2).sum() < (miss(best) ** 2).sum():
            best = c
    off = np.linalg.norm(project(best, world, size) - px, axis=1)
    print('camera', np.round(best, 3), 'misses px', np.round(off, 1))
    return best


def seen(c, size, px, skin, deep, start, side=1):
    """Places where the pixels' rays meet a skin, `deep` mm behind it."""
    ahead, (a, b) = rays(c, None, size)
    q = (np.asarray(px, float).reshape(-1, 2) - np.array(size) / 2) / c[6] / size[0]
    ways = ahead + q[:, :1] * a + q[:, 1:] * b
    ways /= np.linalg.norm(ways, axis=1, keepdims=True)
    eye = np.array(c[:3]) * 1000
    uv = skin.onto(np.array([start]))[0]
    uv = np.repeat(uv[None], len(ways), 0)
    far = np.linalg.norm(skin(uv)[0] - eye, axis=1)
    for _ in range(80):
        place, _, u, v = skin(uv, -deep)
        step = np.linalg.solve(np.stack([u, v, -ways], 2), (eye + ways * far[:, None] - place)[..., None])[..., 0]
        step = np.clip(step, -100, 100)
        uv, far = uv + step[:, :2], far + step[:, 2]
    return skin(uv, -deep)[0]


P = lambda uv: ring(np.atleast_2d(uv))[0][0]
flip = lambda p: np.asarray(p) * [-1, 1, 1]
OUT = {}


def rear_door():
    """The left rear door from inside, number 67004-47180: this very part."""
    size, corner = (2048, 1365), (500, 60)
    pairs = [((1057, 547), P(BELT_M)), ((1055, 1210), P(CORNER_M)), ((1050, 100), P(B_TOP)), ((218, 138), P(C_TOP)), ((38, 527), P(BELT_R)), ((395, 1235), P(level(on('door-rear'), -845)))]
    pairs = [((x + corner[0], y + corner[1]), w) for (x, y), w in pairs]
    c = fit(size, pairs, (-3.0, 0.9, -0.7, np.pi / 2, 0, 0))
    spots = {
        'hole-upper': [(262, 645), (412, 640), (436, 662), (436, 780), (420, 803), (320, 814), (258, 790), (243, 760), (240, 700)],
        'hole-lower': [(420, 912), (690, 895), (716, 925), (718, 985), (660, 1085), (610, 1105), (430, 1055), (390, 1000), (385, 950)],
        'hole-handle': [(870, 640), (930, 638), (953, 660), (940, 700), (905, 732), (862, 730), (846, 700), (850, 660)],
        'speaker': [(939, 965), (1008, 1036), (939, 1105), (870, 1036)],
        'film': [(230, 600), (300, 590), (905, 607), (960, 625), (968, 700), (850, 830), (830, 870), (840, 940), (770, 1060), (700, 1145), (440, 1100), (390, 1050), (300, 890), (230, 750), (213, 680)],
        'clips': [(148, 683), (186, 743), (258, 905), (333, 1027), (390, 1195), (597, 1191), (833, 1181), (1010, 871), (994, 696)],
        'rail': [(400, 960), (716, 940)],
        'cross': [(632, 902)],
        'latch': [(73, 728)],
        'glass-top-down': [(980, 452), (280, 500)],
        'belt': [(980, 545), (200, 525)],
        'armrest-screws': [(546, 865), (577, 864)],
    }
    for name, px in spots.items():
        OUT[f'rear-door {name}'] = seen(c, size, np.array(px) + corner, ring, 16 if name in ('glass-top-down', 'belt') else 85, (800, 700, -700))


def tailgate_inside():
    """The tailgate from inside, number 67005-47470: this very part."""
    size, corner = (2048, 1365), (350, 180)
    tip, bottom, waist = np.array([675, 835, -2167]), np.array([600, 666, -2188]), np.array([650, 1148, -2110])
    # From inside, the car's left is on the picture's left.
    pairs = [((18, 920), tip), ((1415, 915), flip(tip)), ((95, 1088), bottom), ((1345, 1085), flip(bottom)), ((18, 590), waist), ((1425, 590), flip(waist)), ((65, 232), L['rear-glass-side'][34]), ((1415, 245), flip(L['rear-glass-side'][34]))]
    pairs = [((x + corner[0], y + corner[1]), w) for (x, y), w in pairs]
    c = fit(size, pairs, (0, 1.0, 1.4, np.pi, 0, 0))
    spots = {
        'hinges': [(339, 115), (427, 115), (1081, 128), (1166, 128)],
        'top': [(730, 68)],
        'strut-stud': [(55, 690)],
        'buffers-high': [(150, 165)],
        'buffers-low': [(130, 1070)],
        'hole-left': [(340, 862), (385, 855), (495, 925), (503, 965), (470, 985), (430, 965), (380, 968), (345, 920)],
        'hole-middle': [(640, 860), (800, 850), (860, 900), (862, 970), (820, 997), (680, 995), (640, 970), (620, 900)],
        'glass-hole': [(205, 290), (260, 265), (1200, 272), (1275, 310), (1285, 520), (1250, 600), (1130, 618), (300, 615), (190, 575), (165, 540), (180, 380)],
        'lock-plate': [(573, 893), (574, 970), (873, 886)],
        'clips': [(172, 672), (380, 697), (368, 762), (172, 813), (227, 967), (406, 1002), (603, 1000), (885, 995), (1051, 997), (1223, 962), (1271, 810), (1274, 662), (690, 719), (870, 669)],
        'opener': [(988, 755)],
        'channel': [(100, 285)],
    }
    for name, px in spots.items():
        OUT[f'tailgate {name}'] = seen(c, size, np.array(px) + corner, gate, 40, (0, 1000, -2200))


def opening():
    """An open American Prius v from behind (CC BY-SA, Wikimedia Commons): its hinges, struts, and striker on the body."""
    size = (1200, 798)
    foot, top = L['taillamp-bottom'][-1], L['taillamp-inner'][40]
    print('lamp', foot, top)
    pairs = [((70, 634), foot), ((1133, 620), flip(foot)), ((62, 283), top), ((1141, 286), flip(top))]
    c = fit(size, pairs, (0, 1.4, -3.6, 0, -0.1, 0), lens=0.8, loose=0.2)
    for name, px in {'hinges': [(360, 25), (398, 25), (818, 32), (856, 32)], 'strut-foot': [(178, 142), (1025, 150)], 'striker': [(613, 722)], 'buffers': [(117, 655), (172, 725), (1088, 640), (1038, 708)], 'seal': [(255, 85), (165, 260), (110, 480), (130, 600), (180, 690), (290, 742), (610, 757)]}.items():
        OUT[f'opening {name}'] = seen(c, size, px, gate, 45, (0, 1000, -2200))


if __name__ == '__main__':
    np.set_printoptions(suppress=True, precision=0, linewidth=200)
    rear_door()
    tailgate_inside()
    opening()
    for name, places in OUT.items():
        print(name, np.round(places).tolist())
    with open(os.path.join(FIT, 'places.json'), 'w', encoding='utf8') as file:
        file.write('{\n' + ',\n'.join(f'  {json.dumps(k)}: {json.dumps(np.round(v, 1).tolist())}' for k, v in OUT.items()) + '\n}\n')
