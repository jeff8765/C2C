# -*- coding: utf-8 -*-
"""cover_view - ground covers of the terraformed worlds, straight from above, on a small region with a ragged outline.

    python cover_view.py OUT.png crust snow basin          (thaw lichen | vales heath | crust snow basin)

Quick check without the 3D viewer (about 20 s a cover): can you count the plots? Then the outline is too even or the edges do not meet
(the carbon snowfields of the first version looked like floor tiles in the game). Variety = (x + 2 y) mod 3; one plot lies alone. Only the
picture of the ground is shown, not stones, trees and houses.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, 'scenes_v2')]

import cv2                                   # noqa: E402
import numpy as np                           # noqa: E402
from PIL import Image                        # noqa: E402

SCENE = {'thaw': 'hz_ft_mars', 'lichen': 'hz_ft_mars', 'vales': 'hz_ft_moon', 'heath': 'hz_ft_moon',
         'crust': 'hz_ft_venus', 'snow': 'hz_ft_venus', 'basin': 'hz_ft_venus'}
GROUND = {'hz_ft_mars': (150, 84, 52), 'hz_ft_moon': (128, 126, 122), 'crust': (196, 190, 10), 'snow': (92, 76, 54), 'basin': (86, 44, 30)}
S = 1.1                                      # pixels per unit
MAP = ['.##..', '####.', '###..', '....#']


def region(key):
    scene = __import__(SCENE[key])
    base, _, build = scene.FEATURES[key]
    P, rim = int(round(180 * S)), 30
    M = []
    for v in range(3):
        name = base if v == 0 else '%s_v%d' % (base, v)
        img = np.asarray(build(name, v)[1][name + '.dds'][0], np.float32)
        M.append(cv2.resize(img, (int(216 * S), int(216 * S)), interpolation=cv2.INTER_AREA))
    h, w = P * len(MAP) + 2 * rim, P * len(MAP[0]) + 2 * rim
    pic = np.zeros((h, w, 3), np.float32) + np.array(GROUND.get(key) or GROUND[SCENE[key]], np.float32) / 255
    pic *= 0.92 + 0.16 * np.random.default_rng(1).random((h, w, 1))
    cells = [(i, j, (i + 2 * j) % 3) for j in range(len(MAP)) for i in range(len(MAP[0])) if MAP[j][i] == '#']
    for i, j, v in sorted(cells, key=lambda c: c[2]):                       # the lowest variety first
        m = M[v]
        y, x = rim + j * P + P // 2 - m.shape[0] // 2, rim + i * P + P // 2 - m.shape[1] // 2
        y0, x0, y1, x1 = max(y, 0), max(x, 0), min(y + m.shape[0], h), min(x + m.shape[1], w)
        q = m[y0 - y:y1 - y, x0 - x:x1 - x]
        a = q[..., 3:]
        if SCENE[key] == 'hz_ft_venus':
            a = (a > 0.5).astype(np.float32)                                # cut covers
        pic[y0:y1, x0:x1] = q[..., :3] * a + pic[y0:y1, x0:x1] * (1 - a)
    return pic


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    out = [np.pad(region(k), ((0, 0), (0, 8), (0, 0))) for k in sys.argv[2:]]
    img = (np.clip(np.concatenate(out, 1), 0, 1) * 255).astype(np.uint8)
    Image.fromarray(img).save(sys.argv[1])
    print(sys.argv[1], img.shape)
