# -*- coding: utf-8 -*-
"""cityview - look at city wonders (hz_wm_*) the way a city shows them. December 2026.

    python cityview.py OUT.png name|path.nif ... [--terrain=GRASSLAND] [--zoom=6] [--cell=460x380]

A city turns its lots: the camera sees a wonder across one of four corners (45, 135, 225, 315 degrees), with the sun
always from the same side of the picture. So the MODEL is turned here, never the camera. One row per model:
    four corners close | the same model among early huts at normal playing distance (x2) | on a hill (the ground falls away)
Scenes: `cityview.main(NAME, build)` = python scenes_v2/<name>.py [save] [nocmp] [t=TERRAIN,..] [zoom=12] [tz=height looked at] [pic=OUT.png]
"""
import copy
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import glview          # noqa: E402
import nifkit          # noqa: E402

LIVE = os.path.normpath(os.path.join(HERE, '..', '..', 'Assets', 'art', 'Terrain', 'Horizons'))
OUT2 = os.path.join(HERE, 'out_v2')
CORNERS = (45, 135, 225, 315)


def _turn(v, deg):
    a = math.radians(deg)
    R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]])
    return np.asarray(v) @ R.T


def turned_parts(parts, deg, at=(0, 0, 0)):
    out = []
    for p in parts:
        q = copy.copy(p)
        q.v, q.n = _turn(p.v, deg) + np.asarray(at, float), _turn(p.n, deg)
        out.append(q)
    return out


def load(path):
    """Parts and textures of a finished model, so that it can be turned like a new one."""
    import texkit
    parts, tex = [], {}
    for s in nifkit.load(path)['shapes']:
        if s.get('hidden') or not len(s['f']):
            continue
        fn = s['props']['textures'].get('base', (None,))[0]
        al, zf = s['props']['alpha_flags'], s['props']['zflags']
        kind = 'opaque'
        if al is not None:
            kind = 'cutout_nb' if not al & 1 else ('blend' if not (zf >> 1) & 1 else ('cutout' if s['props']['alpha_threshold'] else 'blend_zw'))
        m = type('M', (), dict(v=s['v'], f=s['f'], uv=s['uv'], n=s['n'], c=s['c']))()
        mat = s['props']['material'] or dict(ambient=(1, 1, 1), diffuse=(1, 1, 1), emissive=(0, 0, 0))
        p = nifkit.Part(s['name'], m, fn, kind=kind, double_sided=s['props']['draw_mode'] == 3, threshold=s['props']['alpha_threshold'] or None,
                        ambient=mat['ambient'], diffuse=mat['diffuse'], emissive=mat['emissive'])
        if p.c is not None and s['props']['vertex_mode'] != 2:
            p.c = None
        parts.append(p)
        if p.texture not in tex:
            im = np.asarray(texkit.load_dds(nifkit.find_texture(path, fn), all_levels=True)[0][0])
            tex[p.texture] = (im.astype(np.float32) / (255.0 if im.dtype == np.uint8 else 1.0), 'dxt5')
    return parts, tex


def huts(lot=36.0, seed=2):
    """A ring of round huts, 9.5 across and 6.5 high: the size of an early city house."""
    import meshkit as mk
    rng = np.random.default_rng(seed)
    ms, k = [], 0
    for r, n in ((lot * 0.5 + 9.0, 11), (lot * 0.5 + 24.0, 17)):
        for i in range(n):
            a = 2 * math.pi * (i + rng.normal(0, 0.12)) / n
            x, y = r * math.cos(a) * 1.05, r * math.sin(a) * 1.05
            w = mk.cylinder(4.0, 4.4, 10, z0=-8, caps=False)
            c = mk.cylinder(4.9, 3.6, 10, r_top=0.5, caps=False)
            w.v[:, 2] = np.where(w.v[:, 2] > -4, 3.2, -8)
            c.v[:, 2] = np.where(c.v[:, 2] > 1.8, 6.6, 2.9)
            for m, col in ((w, (0.72, 0.62, 0.48)), (c, (0.50, 0.33, 0.22) if k % 2 else (0.66, 0.60, 0.50))):
                m.translate(x, y, 0)
                m.uv = np.zeros((len(m.v), 2))
                m.n = nifkit.vertex_normals(m.v, m.f)
                m.c = np.tile(col + (1.0,), (len(m.v), 1))
                ms.append(m)
            k += 1
    return nifkit.Part('huts', mk.merge(ms), 'white.dds', kind='opaque', double_sided=True)


WHITE = {'white.dds': (np.ones((4, 4, 3), np.float32), 'dxt1')}


def row(V, parts, tex, terrain, cell=(460, 380), zoom=6.0, lot=36.0, tz=None):
    W, H = cell
    ims = []
    top = max(p.v[:, 2].max() for p in parts)
    tgt = (0, 0, top * 0.36 if tz is None else tz)
    for a in CORNERS:
        ims.append(V.draw(V.parts(turned_parts(parts, a), tex), terrain, W, H, 0.46 * W * zoom, target=tgt, drop=0.4, relief=2.0))
    t2 = dict(tex, **WHITE)
    s = V.parts(turned_parts(parts, 45) + [huts(lot)], t2)
    b = V.draw(s, terrain, W // 2, H // 2, 190, target=(0, 0, 4), drop=0.4, relief=2.0).resize((W, H // 2 * 2), Image.LANCZOS)
    ims.append(b)
    ims.append(V.draw(V.parts(turned_parts(parts, 45), tex), terrain, W, H, 0.46 * W * zoom, target=(0, 0, top * 0.36 - 4), drop=9.0, relief=2.0))
    return ims


def sheet(models, out, terrains_=('GRASSLAND',), cell=(460, 380), zoom=6.0, view=None, tz=None):
    """models: list of (label, parts, textures, lot)."""
    V = view or glview.View()
    W, H = cell
    n = len(models) * len(terrains_)
    im = Image.new('RGB', (6 * (W + 4), n * (H + 16)), (20, 22, 26))
    d = ImageDraw.Draw(im)
    r = 0
    for label, parts, tex, lot in models:
        for t in terrains_:
            for c, a in enumerate(row(V, parts, tex, t, cell, zoom, lot, tz)):
                im.paste(a, (c * (W + 4), r * (H + 16) + 14))
            v = np.concatenate([p.v for p in parts])
            v = v[v[:, 2] > -1]
            d.text((3, r * (H + 16) + 1), '%s on %s: %d tris, %.0f x %.0f, top %.1f' % (label, t, sum(len(p.f) for p in parts), np.ptp(v[:, 0]), np.ptp(v[:, 1]), v[:, 2].max()), fill=(235, 235, 235))
            r += 1
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    im.save(out)
    return out


def main(name, build, lot=36.0, zoom=6.0, terrains_=('GRASSLAND', 'DESERT')):
    import time
    a = sys.argv[1:]
    o = dict(x.split('=', 1) for x in a if '=' in x)
    t0 = time.time()
    parts, tex = build()
    if 'save' in a:
        import sculpt
        sculpt.save(name, parts, tex)
    ms = [('new ' + name, parts, tex, lot)]
    old = os.path.join(HERE, 'v1_art', name, name + '.nif')
    old = old if os.path.exists(old) else os.path.join(LIVE, name, name + '.nif')
    ts = o['t'].split(',') if 't' in o else list(terrains_)
    if 'nocmp' not in a and os.path.exists(old):
        ms.append(('now', ) + load(old) + (lot,))
        ts = ts[:1]
    pic = o.get('pic', os.path.join(OUT2, '_pics', name + '.png'))
    print(sheet(ms, pic, ts, zoom=float(o.get('zoom', zoom)), tz=float(o['tz']) if 'tz' in o else None), '%.0f s' % (time.time() - t0))


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    o = dict(x[2:].split('=', 1) for x in sys.argv[1:] if x.startswith('--') and '=' in x)
    if len(a) < 2:
        print(__doc__)
        sys.exit(1)
    ms = []
    for s in a[1:]:
        p = s if s.endswith('.nif') else os.path.join(LIVE, s, s + '.nif')
        ms.append((os.path.basename(p)[:-4],) + load(p) + (54.0 if 'newgrange' in p or 'garden' in p else 36.0,))
    print(sheet(ms, a[0], o.get('terrain', 'GRASSLAND').split(','), tuple(int(v) for v in o.get('cell', '460x380').split('x')), float(o.get('zoom', 6))))
