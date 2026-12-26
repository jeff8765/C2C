# -*- coding: utf-8 -*-
"""Round 10 (r10-art-a), 2026-11-17: helpers for the one-model homes (NE / NW / CN / CW / CE) - the wind turbine,
the offshore turbine and the groundwater well that replace misleading stand-ins (decision 36). Built on
_r10_solar_common (same Atlas / Builder, same out folder art3d/out/r10/<name>/). Origin = the model's own centre on
the ground (or the water surface); parts that touch the ground run on down to BASE (-40)."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

import _r10_solar_common as sc  # noqa: E402
from _r10_solar_common import nifkit, preview, tk, quad_uv, rect_uv, OUT, PLOT, GRID, BASE  # noqa: E402,F401

HOMES = {'NE': (4.0, 4.0), 'NW': (-4.0, 4.0), 'CN': (0.0, 4.0), 'CW': (-5.0, 0.0), 'CE': (5.0, 0.0)}


def tube(B, A, part, x, y, z0, z1, r0, r1, seg, cell, cap=False, cap_cell=None):
    """A vertical tapered tube (smooth sides) from z0 (radius r0) to z1 (radius r1); optional flat top cap."""
    rect = A.uv(cell)
    for k in range(seg):
        a0, a1 = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg
        c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
        pts = np.array([[x + r0 * c0, y + r0 * s0, z0], [x + r0 * c1, y + r0 * s1, z0],
                        [x + r1 * c1, y + r1 * s1, z1], [x + r1 * c0, y + r1 * s0, z1]])
        nrm = np.array([[c0, s0, 0.1], [c1, s1, 0.1], [c1, s1, 0.1], [c0, s0, 0.1]])
        uv = rect_uv(rect, [k / seg, (k + 1) / seg, (k + 1) / seg, k / seg], [1, 1, 0, 0])
        B.poly(part, pts, uv, out=((c0 + c1) / 2, (s0 + s1) / 2, 0), normal=nrm)
    if cap:
        ring = [np.array([x + r1 * math.cos(2 * math.pi * k / seg), y + r1 * math.sin(2 * math.pi * k / seg), z1]) for k in range(seg)]
        r = A.uv(cap_cell or cell)
        uv = rect_uv(r, [0.5 + 0.5 * math.cos(2 * math.pi * k / seg) for k in range(seg)],
                     [0.5 - 0.5 * math.sin(2 * math.pi * k / seg) for k in range(seg)])
        B.poly(part, np.array(ring), uv, out=(0, 0, 1))


def cone_up(B, A, part, x, y, z0, z1, r, seg, cell):
    rect = A.uv(cell)
    for k in range(seg):
        a0, a1 = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg
        pts = np.array([[x + r * math.cos(a0), y + r * math.sin(a0), z0], [x + r * math.cos(a1), y + r * math.sin(a1), z0], [x, y, z1]])
        uv = rect_uv(rect, [k / seg, (k + 1) / seg, (k + 0.5) / seg], [1, 1, 0])
        B.poly(part, pts, uv, out=(math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0.5))


def box3(B, A, part, c, size, cell, top=None, faces='nsewtb'):
    """An axis-aligned closed box centred at c = (x, y, z), for parts that do not touch the ground."""
    cx, cy, cz = c
    sx, sy, sz = size
    x0, x1, y0, y1, z0, z1 = cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2, cz - sz / 2, cz + sz / 2
    q = quad_uv(A.uv(cell))
    F = {'s': ([[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]], (0, -1, 0)),
         'n': ([[x1, y1, z0], [x0, y1, z0], [x0, y1, z1], [x1, y1, z1]], (0, 1, 0)),
         'e': ([[x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [x1, y0, z1]], (1, 0, 0)),
         'w': ([[x0, y1, z0], [x0, y0, z0], [x0, y0, z1], [x0, y1, z1]], (-1, 0, 0)),
         't': ([[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], (0, 0, 1)),
         'b': ([[x0, y1, z0], [x1, y1, z0], [x1, y0, z0], [x0, y0, z0]], (0, 0, -1))}
    for k, (pts, o) in F.items():
        if k in faces:
            B.poly(part, np.array(pts, np.float64), quad_uv(A.uv(top)) if (k == 't' and top) else q, out=o)


def write_single(name, B, A, parts_spec, notes=''):
    """<name>.nif + <name>.dds (DXT5 if the atlas has alpha) in OUT/<name>/; nifkit.write re-reads and checks."""
    d = os.path.join(OUT, name)
    os.makedirs(d, exist_ok=True)
    tex = name + '.dds'
    alpha = (A.img[..., 3] < 0.999).any()
    r = tk.save(A.img if alpha else A.img[..., :3], os.path.join(d, tex), 'dxt5' if alpha else 'dxt1')
    v = tk.verify_dds(os.path.join(d, tex))
    parts = [nifkit.Part(p, B.mesh(p), tex, kind=k, **kw) for p, k, kw in parts_spec if p in B.P]
    nif = os.path.join(d, name + '.nif')
    rep = nifkit.write(nif, parts)
    lo, hi = rep['bounds']
    lines = ['%s - written by scenes/%s.py (art3d kit, round 10, r10-art-a)' % (name, name), '',
             'texture %s: %dx%d %s, %d mip levels, %d bytes; verified: decodes, full mip chain, colour PSNR %.1f dB' % (
                 tex, r['w'], r['h'], r['fmt'].upper(), v['mips'], v['bytes'], v['psnr_rgb']),
             'model %s: %d blocks, %d triangles, %d vertices, %s; bounds x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (
                 os.path.basename(nif), rep['blocks'], rep['tris'], rep['verts'], rep['roundtrip'], lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])]
    for s in rep['shapes']:
        lines.append('    part %s: %d verts, %d tris (%d degenerate), props %s' % (s['name'], s['verts'], s['tris'], s['degenerate'], s['props']))
    if notes:
        lines += ['', notes]
    open(os.path.join(d, 'report.txt'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    return nif


def _live(key, x, y, scale):
    """The live model at (x, y) at `scale`, its shadow decal left out."""
    m = sc.standin(key, (0.0, 0.0, 0.0))
    m.shapes = [s for s in m.shapes if 'shadow' not in s['name'].lower()]
    for s in m.shapes:
        s['v'] = s['v'] * scale + np.array([x, y, 0.0])
    return m


def review_single(name, home, terrains, centre=None, live=None, live_scale=1.0, live_offset=(0.0, 0.0), hill=True,
                  low_target_z=25.0):
    """<name>_preview.png: (1) close oblique of the plot (centre stand-in + the model at its home), (2) game zoom x2
    with the LIVE model it replaces at the same home on the west plot, (3) rough and hill ground with the model at the
    ground height under its home point (low view), (4) game zoom x2 per terrain."""
    d = os.path.join(OUT, name)
    nif = os.path.join(d, name + '.nif')
    hx, hy = HOMES[home][0] * GRID, HOMES[home][1] * GRID
    ss = 2
    t0 = terrains[0]
    tiles = []
    ms = sc.stand(centre) + [preview.Model(nif, 1.0, (hx, hy, 0.0), label=name)]
    cam = preview.oblique(target=(hx * 0.5, hy * 0.5, 20.0), dist=340, pitch=40, W=760 * ss, H=460 * ss, fov=40)
    tiles.append(('%s at %s (%g,%g grid = %g,%g units), %s at the centre, on %s' % (
        name, home, HOMES[home][0], HOMES[home][1], hx, hy, sc.lab(centre), t0), sc._render(ms, cam, t0, ss)))
    row = sc.stand(centre) + [preview.Model(nif, 1.0, (hx, hy, 0.0))]
    if live:
        row += sc.stand(centre, -PLOT) + [_live(live, -PLOT + hx + live_offset[0], hy + live_offset[1], live_scale)]
    cam = sc._game_cam(ss, W=760, H=420, target=(-PLOT / 2 if live else 0.0, 0.0, 0.0))
    b = sc._render(row, cam, t0, ss, grid=False)
    b = b.crop((b.width // 2 - 190, b.height // 2 - 120, b.width // 2 + 190, b.height // 2 + 70)).resize((760, 380), Image.LANCZOS)
    tiles.append(('game zoom x2: west plot = the live model it replaces (%s at %g), east plot = %s' % (live or '-', live_scale, name), b))
    if hill:
        for relief, drop, rl in ((16, 6, 'rough relief 16, drop 6'), (32, 0, 'hill relief 32, drop 0')):
            g = preview.RoughGround(t0, float(relief), 5, 30.0, float(drop))
            ms = [g, preview.Model(nif, 1.0, (hx, hy, sc.ground_z(g, hx, hy)))] + sc.stand(centre, 0.0, sc.ground_z(g, 0, 0))
            cam = preview.oblique(target=(hx, hy, sc.ground_z(g, hx, hy) + low_target_z), dist=230, pitch=16, yaw=25, W=760 * ss, H=380 * ss, fov=40)
            tiles.append(('%s: model at the ground under its home point; low view (pitch 16, yaw 25)' % rl, sc._render(ms, cam, t0, ss)))
    strip = []
    for t in terrains:
        ms = sc.stand(centre) + [preview.Model(nif, 1.0, (hx, hy, 0.0))]
        cam = sc._game_cam(ss, W=300, H=260)
        im = sc._render(ms, cam, t, ss, grid=False)
        im = im.crop((im.width // 2 - 75, im.height // 2 - 75, im.width // 2 + 75, im.height // 2 + 45)).resize((300, 240), Image.LANCZOS)
        ImageDraw.Draw(im).text((4, 4), t, fill=(255, 255, 255))
        strip.append(im)
    n = min(len(strip), 5)
    s = Image.new('RGB', (304 * n - 4, ((len(strip) + 4) // 5) * 244), (30, 32, 36))
    for k, im in enumerate(strip):
        s.paste(im, ((k % 5) * 304, (k // 5) * 244))
    tiles.append(('game zoom x2 per terrain', s))
    out = sc._sheet(os.path.join(d, name + '_preview.png'), tiles)
    print(out)
    return out
