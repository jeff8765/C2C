# -*- coding: ascii -*-
"""Hill check for the Lalibela wonder model (Lalibela pass 2, 2026-12-02): renders a finished .nif on flat and on
TILTED ground (a hill city: the model stands at one height while the ground falls away).

    python scenes\\_r12_lali_hillcheck.py [nif] [out.png] [label]

Rows: (1) from straight above and the four 45-degree corner views on flat neutral ground; (2-4) the four corner views
with the ground falling TOWARD the camera at 15 / 20 / 26.6 degrees (tilt 0.27 / 0.36 / 0.5 units per unit; 0.5 = the
ground drops a quarter of the footprint's width at the footprint's edge); (5) the ground falling to the LEFT and to the
RIGHT of the view at 20 and 26.6 degrees (the profile of the downhill side); (6) on the kit's rough textured ground and
from the game's camera height. All orthographic views share one scale (the 2x2 lot = 36 units framed)."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

import _r12_skyline_common as S  # noqa: E402
import preview  # noqa: E402

NAME = 'hz_wm_lalibela_churches'
D = os.path.join(S.OUT_R12, NAME)
nif = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, NAME + '.nif')
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(D, 'hill_check.png')
label = sys.argv[3] if len(sys.argv) > 3 else os.path.basename(nif)

PX, SS = 300, 3
PTS = [(x, y, z) for x in (-20, 20) for y in (-20, 20) for z in (-9.0, 10.0)]


def view(yaw, pitch=45.0, slope=(0.0, 0.0)):
    cam, W, H = S.ortho_cam(yaw, pitch, PTS, PX, SS, aspect=0.75)
    return S._img([preview.Model(nif, 1.0), S.Flat(slope=slope)], cam, SS, ground=False)


def fall_toward(yaw, t):
    a = math.radians(yaw)
    return (t * math.sin(a), t * math.cos(a))


def fall_side(yaw, t, sign):
    a = math.radians(yaw)
    return (sign * t * math.cos(a), -sign * t * math.sin(a))


rows = []
rows.append([('flat, from above', view(0, 89.0))] + [('flat, yaw %d' % y, view(y)) for y in (45, 135, 225, 315)])
for t, deg in ((0.27, 15), (0.36, 20), (0.5, 26.6)):
    rows.append([('falls toward camera %s deg, yaw %d' % (deg, y), view(y, slope=fall_toward(y, t))) for y in (45, 135, 225, 315)]
                + [('falls toward camera %s deg, yaw 0 (axis)' % deg, view(0, slope=fall_toward(0, t)))])
row = []
for t, deg in ((0.36, 20), (0.5, 26.6)):
    for sgn, side in ((1, 'right'), (-1, 'left')):
        row.append(('falls to the %s %s deg, yaw 45' % (side, deg), view(45, slope=fall_side(45, t, sgn))))
row.append(('falls toward camera 26.6 deg, yaw 45, pitch 30', S._img([preview.Model(nif, 1.0), S.Flat(slope=fall_toward(45, 0.5))], S.ortho_cam(45, 30.0, PTS, PX, SS, aspect=0.75)[0], SS, ground=False)))
rows.append(row)
# rough textured ground (kit) and the game's camera
ss = 2
tiles = []
for relief, drop in ((16, 6), (30, 0)):
    tm = preview.with_rough([preview.Model(nif, 1.0)], 'grassland', relief, drop=drop)
    cam = preview.oblique(target=(0, 0, 3.0), dist=95, pitch=35, yaw=30, W=PX * ss, H=int(PX * 0.75) * ss, fov=40)
    tiles.append(('rough relief %d drop %d, low view' % (relief, drop), preview._to_im(preview._downsample(preview.render(tm, cam, 'grassland', grid=False), ss))))
for yaw in (45, 225):
    cam = preview.oblique(target=(0, 0, 3.0), dist=110, pitch=50, yaw=yaw, W=PX * ss, H=int(PX * 0.75) * ss, fov=40)
    tiles.append(('game pitch 50, grassland, yaw %d' % yaw, preview._to_im(preview._downsample(preview.render([preview.Model(nif, 1.0)], cam, 'grassland', grid=False), ss))))
rows.append(tiles)

Wt = max(im.width for r in rows for _, im in r)
Ht = max(im.height for r in rows for _, im in r)
sheet = Image.new('RGB', (5 * (Wt + 8) + 8, len(rows) * (Ht + 22) + 30), (30, 32, 36))
dr = ImageDraw.Draw(sheet)
dr.text((8, 8), 'hill check: %s' % label, fill=(255, 255, 255))
for i, r in enumerate(rows):
    for j, (lab, im) in enumerate(r):
        x, y = 8 + j * (Wt + 8), 30 + i * (Ht + 22)
        dr.text((x, y), lab, fill=(225, 225, 225))
        sheet.paste(im, (x, y + 14))
sheet.save(out)
print(out)
