# -*- coding: utf-8 -*-
"""landmark - the last step of every scene script: write textures, model, button, previews, and check them all.

    import landmark
    landmark.finish('hz_grand_canyon',
                    parts=[nifkit.Part('canyon', mesh, 'hz_grand_canyon.dds')],
                    textures={'hz_grand_canyon.dds': (img, 'dxt1')},
                    terrain='desert', refs=['everest', 'uluru'])

Output in art3d/out/<name>/: <name>.nif, the textures (.dds + .png masters), <name>_button.dds/.png (64 x 64,
A8R8G8B8 like the pack's other buttons), <name>_preview.png (three views + reference models), <name>_alone.png
(the three views without references) and report.txt (budget + what was verified).
Everything is read back from disk before it is reported: nifkit.verify (counts, index ranges, bounds, textures exist),
texkit.verify_dds (sizes, mip chain, decode, PSNR vs master), and the previews load the files, not the meshes.
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import meshkit  # noqa: E402
import nifkit  # noqa: E402
import preview  # noqa: E402
import texkit  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'art'))
import ddsio  # noqa: E402

OUT = os.path.join(HERE, 'out')


def button(nif, out_base, terrain='grassland', scale=1.0):
    """64 x 64 button: the model alone, oblique close-up, cropped to its silhouette."""
    m = preview.Model(nif, scale)
    allv = np.vstack([s['v'] for s in m.shapes])
    lo, hi = allv.min(0), allv.max(0)
    c = (lo + hi) / 2
    span = max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2])
    cam = preview.oblique(target=(c[0], c[1], c[2] * 0.6), dist=span * 1.55, pitch=38, W=512, H=512, fov=36)
    img = preview.render([m], cam, terrain, grid=False)
    im = Image.fromarray(np.clip(np.round(img * 255), 0, 255).astype(np.uint8), 'RGB').resize((64, 64), Image.LANCZOS).convert('RGBA')
    ddsio.save_a8r8g8b8(im, out_base + '.dds')
    im.save(out_base + '.png')
    return out_base + '.dds'


def finish(name, parts, textures, terrain='grassland', refs=('everest', 'uluru'), out_root=OUT, notes='', meta=None):
    """terrain: one terrain or a list (all terrains the landmark may stand on -> extra contact sheet).
    meta: optional dict written to out/<name>/meta.json for pack_models.py (e.g. {'fScale': 1.0})."""
    d = os.path.join(out_root, name)
    os.makedirs(d, exist_ok=True)
    if meta is not None:
        import json
        json.dump(meta, open(os.path.join(d, 'meta.json'), 'w'), indent=1)
    lines = ['%s - written by the art3d kit' % name, '']
    # textures first (the model's verify() checks they exist)
    for fn, (img, fmt) in textures.items():
        r = texkit.save(img, os.path.join(d, fn), fmt)
        v = texkit.verify_dds(os.path.join(d, fn))
        lines.append('texture %s: %dx%d %s, %d mip levels, %d bytes; verified: decodes, full mip chain, colour PSNR %.1f dB / alpha %.1f dB vs master' % (
            fn, r['w'], r['h'], r['fmt'].upper(), v['mips'], v['bytes'], v['psnr_rgb'], v['psnr_alpha']))
    nif = os.path.join(d, name + '.nif')
    rep = nifkit.write(nif, parts)
    lines.append('model %s: %d blocks, %d triangles, %d vertices; %s' % (os.path.basename(nif), rep['blocks'], rep['tris'], rep['verts'], rep['roundtrip']))
    lo, hi = rep['bounds']
    lines.append('bounds: x %.1f..%.1f  y %.1f..%.1f  z %.1f..%.1f  (plot 180 x 180, centred on the origin)' % (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
    for s in rep['shapes']:
        lines.append('  part %s: %d verts, %d tris (%d degenerate), textures %s, properties %s' % (s['name'], s['verts'], s['tris'], s['degenerate'], s['textures'], s['props']))
    lines.append('budget: ' + meshkit.budget([_M(p) for p in parts], ['%s %dx%d %s' % (k, v['w'], v['h'], v['fmt']) for k, v in rep['textures'].items()]))
    b = button(nif, os.path.join(d, name + '_button'), terrain if isinstance(terrain, str) else list(terrain)[0])
    lines.append('button: %s (64x64 A8R8G8B8)' % os.path.basename(b))
    tl = [terrain] if isinstance(terrain, str) else list(terrain)
    p1 = preview.sheet([(nif, 1.0)], os.path.join(d, name + '_preview.png'), tl, refs, title='%s (from %s.nif + textures)' % (name, name))
    p2 = preview.sheet([(nif, 1.0)], os.path.join(d, name + '_alone.png'), tl[0], (), title='%s alone' % name)
    lines.append('previews: %s, %s%s' % (os.path.basename(p1), os.path.basename(p2),
                                        (', %s_preview_terrains.png (%s)' % (name, ', '.join(tl))) if len(tl) > 1 else ''))
    if notes:
        lines += ['', notes]
    open(os.path.join(d, 'report.txt'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    return d


class _M(object):
    def __init__(self, p):
        self.ntri, self.nvert = len(p.f), len(p.v)
