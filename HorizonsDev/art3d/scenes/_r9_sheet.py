# -*- coding: utf-8 -*-
"""Round 9 (batch BR) review sheets of the 14 open-space resource models, rendered from the finished .nif + .dds
files on disk over a starfield ground (the game's open space; the kit's previewer draws plain black).

    python scenes\_r9_sheet.py one <key>        out\hz_bn_<key>\<name>_r9review.png (5 panels)
    python scenes\_r9_sheet.py all              out\hz_r9_sheet_close.png, hz_r9_sheet_game.png, hz_r9_lineup.png

Panels per model: (1) close oblique alone, (2) close with its live improvement model at BR's fScale,
(3) close on a plot holding the live ASTEROIDS feature (full 4-way piece) + the improvement, (4) close with the
OORT_CLOUD piece (asteroids_01_01), (5) game zoom (plot about 120 px) on a 3 x 3 block where the model also stands
on the north-east neighbour with its improvement. Camera pitch 50 looking north, like the previewer's game zoom.
The Starbase is drawn with its own DIFF texture (detail slot) - it is a unit model; most of it lies BELOW the plot
origin (z -96..17 at fScale 0.3), the previewer's ground hides that part.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _r9_space_common as c  # noqa: E402
import preview  # noqa: E402

ORDER = list(c.RES)
_STARS = None


def stars():
    global _STARS
    if _STARS is None:
        _STARS = c.StarGround()
    return _STARS


def close_cam(W=420, H=300, ss=2, dist=330.0, target=(0.0, 10.0, 30.0)):
    return preview.oblique(target=target, dist=dist, pitch=c.PITCH, W=W * ss, H=H * ss, fov=38)


def panels(key, ss=2):
    terrain, imp, sc, imp_name = c.RES[key]
    res = c.res_model(key)
    out = []
    cam = close_cam(ss=ss)
    out.append(('alone', c.render_im([res, stars()], cam, ss, terrain)))
    out.append(('+ %s (%s x%g)' % (imp_name, imp, sc), c.render_im([res, c.live_model(imp, sc), stars()], cam, ss, terrain)))
    out.append(('+ asteroids feature + improvement', c.render_im([res, c.live_model(imp, sc), c.ref_model('asteroids'), stars()], cam, ss, terrain)))
    out.append(('+ Oort cloud piece', c.render_im([res, c.live_model('oort', 1.0), stars()], cam, ss, terrain)))
    gcam = c.game_cam(W=420, H=300, ss=ss)
    out.append(('game zoom; NE plot: + improvement', c.render_im([res, c.res_model(key, (180.0, 180.0, 0.0)), c.live_model(imp, sc, (180.0, 180.0, 0.0)), stars()], gcam, ss, terrain)))
    return out


def grid_image(rows, title, cols=5, pw=420, ph=300):
    pad, lab = 6, 14
    W = pad + cols * (pw + pad) + 150
    H = 22 + len(rows) * (ph + lab + pad)
    im = Image.new('RGB', (W, H), (28, 30, 34))
    dr = ImageDraw.Draw(im)
    dr.text((pad, 4), title, fill=(235, 235, 235))
    y = 22
    for name, ps in rows:
        dr.text((pad, y + ph // 2), '', fill=(255, 255, 255))
        x = pad
        for lbl, p in ps:
            dr.text((x, y), (name + ': ' if x == pad else '') + lbl, fill=(210, 210, 210))
            im.paste(p, (x, y + lab))
            x += pw + pad
        y += ph + lab + pad
    return im


def one(key):
    ps = panels(key)
    im = grid_image([(key, ps[:3]), ('', ps[3:])], 'hz_bn_%s - review over a starfield (from the .nif + .dds on disk)' % key, cols=3)
    p = os.path.join(c.OUT, 'hz_bn_' + key, 'hz_bn_%s_r9review.png' % key)
    im.save(p)
    print(p)


def lineup(ss=2):
    """All 14 side by side, two rows of seven plots, at game zoom, plus the live space features for comparison."""
    models = []
    for i, k in enumerate(ORDER):
        r, col = divmod(i, 7)
        models.append(c.res_model(k, ((col - 3) * 180.0, (1 - r) * 180.0, 0.0)))
    models.append(c.ref_model('asteroids', (-3 * 180.0, -180.0, 0.0)))
    models.append(c.live_model('oort', 1.0, (-2 * 180.0, -180.0, 0.0)))
    models.append(c.ref_model('small_moon', (-1 * 180.0, -180.0, 0.0)))
    models.append(c.ref_model('sednoid', (0.0, -180.0, 0.0)))
    hal = os.path.join(c.OUT, 'hz_nw_halley', 'hz_nw_halley.nif')
    arr = os.path.join(c.OUT, 'hz_nw_arrokoth', 'hz_nw_arrokoth.nif')
    models.append(preview.Model(hal, 1.0, (180.0, -180.0, 0.0), label='halley'))
    models.append(preview.Model(arr, 1.0, (2 * 180.0, -180.0, 0.0), label='arrokoth'))
    st = c.StarGround(size=180 * 11)
    cam = c.game_cam(target=(0.0, 20.0, 0.0), W=1100, H=560, plot_px=140.0, ss=ss)
    im = c.render_im(models + [st], cam, ss)
    dr = ImageDraw.Draw(im)
    for i, k in enumerate(ORDER + ['live: asteroids', 'live: oort cloud', 'live: small moon', 'live: sednoid', 'r6: halley', 'r6: arrokoth']):
        r, col = divmod(i, 7)
        px, py, _ = cam.project(np.array([[(col - 3) * 180.0 - 80, (1 - r) * 180.0 - 88, 0.0]]))
        dr.text((px[0] / ss, py[0] / ss), k, fill=(255, 230, 120))
    p = os.path.join(c.OUT, 'hz_r9_lineup.png')
    im.save(p)
    print(p)


def all_sheets():
    rows = []
    for k in ORDER:
        ps = panels(k)
        rows.append((k, ps))
        print('rendered', k, flush=True)
    half = (len(rows) + 1) // 2
    for i, chunk in enumerate((rows[:half], rows[half:])):
        im = grid_image(chunk, 'Round 9 batch BR - 14 open-space resource models (sheet %d of 2): close alone | with improvement | on an asteroids plot | with an Oort piece | game zoom' % (i + 1))
        p = os.path.join(c.OUT, 'hz_r9_sheet_%d.png' % (i + 1))
        im.save(p)
        print(p)
    lineup()


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'one':
        for k in a[1:]:
            one(k)
    elif a and a[0] == 'lineup':
        lineup()
    else:
        all_sheets()
