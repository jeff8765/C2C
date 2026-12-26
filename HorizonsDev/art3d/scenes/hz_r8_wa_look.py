# -*- coding: utf-8 -*-
"""Round 8 batch WA: study a donor animal's model and texture layout before painting.

    python scenes/hz_r8_wa_look.py <ART_DEF_UNIT_X> <out name> [nif file name]

Writes into out/<out name>/_look/:
    tex_x4_<texture>.png    each texture the model uses, 4x, with the UV triangle edges
    attr_x2_<texture>.png   four maps in texture space: front-back (y), height (z), side |x|, normal up/down (N.z)
    falsecol.nif (+ dds)    a copy of the donor model painted with the position maps (red = |x| side, green =
                            front..back, blue = height) and turntable_false.png renders of it beside the donor
Prints per texture: size, format, coverage, model bounds, and the UV islands with their mean position / normal.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r8_gfx_animals_common as C   # noqa: E402
import texkit as tk                  # noqa: E402


def tex_image(ddir, nif, tname):
    p = os.path.join(ddir, C.bare(tname))
    for e in C.embedded(nif):
        if C.bare(e['label']).lower() == C.bare(tname).lower():
            return C.decode_levels(e['bytes'], e['w'], e['h'], len(e['levels']), e['fmt'])[0], 'embedded ' + e['fmt']
    if os.path.isfile(p):
        h = C.dds_header(p)
        return tk.load_dds(p), '%s m%d' % (h['fmt'], h['mips'])
    return None, 'missing'


def main(art, name, nif_name=None):
    ddir = os.path.join(C.DONORS, art)
    nifs = [f for f in os.listdir(ddir) if f.lower().endswith('.nif')]
    nif = os.path.join(ddir, nif_name or sorted(nifs, key=lambda f: ('_fx' in f.lower(), f))[0])
    look = os.path.join(C.OUT, name, '_look')
    os.makedirs(look, exist_ok=True)
    shapes = C.donor_shapes(nif)
    allv = np.vstack([s['v'] for s in shapes])
    print(os.path.basename(nif), 'bounds', allv.min(0).round(2), allv.max(0).round(2))
    texs = []
    for s in shapes:
        t = s['props']['textures']['base'][0]
        if t not in texs:
            texs.append(t)
    names, pixels = {}, {}
    for tname in texs:
        img, kind = tex_image(ddir, nif, tname)
        sh = [s for s in shapes if s['props']['textures']['base'][0] == tname]
        print('  texture %s (%s): shapes %s' % (tname, kind, [(s['name'], len(s['f'])) for s in sh]))
        if img is None:
            continue
        h, w = img.shape[:2]
        A = C.texel_atlas(sh, (w, h), ss=max(1, 512 // max(w, h)), wrap=True)
        P, N, cov = A['P'], A['N'], A['cov']
        v = np.vstack([s['v'] for s in sh])
        lo, hi = v.min(0), v.max(0)
        uvs = np.vstack([s['uv'] for s in sh])
        print('    %dx%d, coverage %.0f percent, uv range %s .. %s' % (w, h, 100 * (cov > 0).mean(), uvs.min(0).round(2),
                                                                     uvs.max(0).round(2)))
        for i in sorted(np.unique(A['island'][A['island'] >= 0])):
            m = A['island'] == i
            ys, xs = np.nonzero(m)
            print('    island %4d: %5d texels, texel x %3d..%3d y %3d..%3d, P %s, N %s' % (
                i, m.sum(), xs.min(), xs.max(), ys.min(), ys.max(), P[m].mean(0).round(1), N[m].mean(0).round(2)))
        Z = max(1, 512 // max(w, h))
        base = Image.fromarray(np.ascontiguousarray(img[..., :3])).resize((w * Z, h * Z), Image.NEAREST)
        dr = ImageDraw.Draw(base)
        for s in sh:
            uv = s['uv'] - np.floor(s['uv'])
            for t in s['f']:
                pts = [(uv[i, 0] * w * Z, uv[i, 1] * h * Z) for i in t]
                dr.line(pts + [pts[0]], fill=(0, 255, 255), width=1)
        stem = os.path.splitext(C.bare(tname))[0]
        base.save(os.path.join(look, 'tex_x%d_%s.png' % (Z, stem)))

        def norm(a, a0, a1):
            return np.clip((a - a0) / max(a1 - a0, 1e-9), 0, 1)
        maps = []
        for k, (a0, a1, lab) in enumerate([(lo[1], hi[1], 'y low(dark)..high(bright)'), (lo[2], hi[2], 'z low..high'),
                                           (0, max(abs(lo[0]), hi[0]), '|x| centre..side')]):
            vv = norm(P[..., [1, 2, 0][k]], a0, a1)
            rgbm = np.stack([vv, vv, vv], -1)
            rgbm[cov == 0] = (0.5, 0, 0.5)
            maps.append((lab, rgbm))
        nz = N[..., 2]
        rgbm = np.stack([np.clip(-nz, 0, 1), np.clip(nz, 0, 1), np.zeros_like(nz)], -1)
        rgbm[cov == 0] = (0.5, 0, 0.5)
        maps.append(('N.z: green up, red down', rgbm))
        Wm, Hm = w * 256 // max(w, h), h * 256 // max(w, h)
        sheet = Image.new('RGB', (4 * Wm + 50, Hm + 20), (30, 30, 30))
        d2 = ImageDraw.Draw(sheet)
        for i, (lab, rgbm) in enumerate(maps):
            im = Image.fromarray((rgbm * 255).astype(np.uint8)).resize((Wm, Hm), Image.NEAREST)
            sheet.paste(im, (10 + i * (Wm + 10), 18))
            d2.text((10 + i * (Wm + 10), 2), lab, fill=(230, 230, 230))
        sheet.save(os.path.join(look, 'attr_%s.png' % stem))
        fc = np.stack([norm(P[..., 0], 0, max(abs(lo[0]), hi[0])), norm(P[..., 1], lo[1], hi[1]),
                       norm(P[..., 2], lo[2], hi[2])], -1)
        fc = C.bleed(np.concatenate([fc, np.ones(fc.shape[:2] + (1,))], -1), cov > 0, 6)
        fname = 'falsecol_%s.dds' % stem.lower()
        emb = [e for e in C.embedded(nif) if C.bare(e['label']).lower() == C.bare(tname).lower()]
        if emb:
            body, _ = C.embedded_bytes_like(nif, tname, fc, alpha='donor')
            pixels[tname] = body
            names[tname] = fname
        else:
            p = os.path.join(ddir, C.bare(tname))
            C.write_dds_like(os.path.join(look, fname), p, fc, alpha='donor')
            names[tname] = fname
    # copy the other files the model finds beside itself (so the previewer sees them)
    fnif = os.path.join(look, 'falsecol.nif')
    C.make_copy(nif, fnif, names, pixels)
    for f in os.listdir(ddir):
        if f.lower().endswith('.dds') and not os.path.exists(os.path.join(look, f)) and \
                C.bare(f).lower() not in [C.bare(t).lower() for t in names]:
            import shutil
            shutil.copyfile(os.path.join(ddir, f), os.path.join(look, f))
    C.turntable([(nif, 1.0, 'donor ' + os.path.basename(nif)), (fnif, 1.0, 'false colour: R side, G y, B z')],
                os.path.join(look, 'turntable_false.png'), title=art, game=False)
    print('wrote', look)


if __name__ == '__main__':
    main(*sys.argv[1:])
