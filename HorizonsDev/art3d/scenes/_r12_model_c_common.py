# -*- coding: ascii -*-
"""Private helpers of round-12 modeller r12-model-c (Act I "Earthworks": the two canal tiles of batch KA and the
seven stage features of batch KS). Not part of the kit; builds on round 8's helpers (imported read-only).

    OUT_R12                 art3d/out/r12/<folder>/ (the brief's output folder)
    write_model()           texture (+ png master) and nif into OUT_R12/<folder>/ (nifkit.write re-reads and checks)
    sheet_views()           the brief's offline previews: close-up, game zoom (plot ~120 px), 3 x 3 copies,
                            canal chains (three in a row both ways, an L-turn, a T), rough ground
    stage_folder()          verify the files, copy them to staging/<B>/Assets/art/Terrain/Horizons/<folder>/, verify
                            the COPY, compare bytes

Feature models of one body (Mars, Moon, Venus) live in ONE folder and share ONE texture (bare file name beside
the nifs, the way nifkit and the game find it): hz_ft_mars/, hz_ft_moon/, hz_ft_venus/.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART3D = os.path.dirname(HERE)
for _p in (HERE, ART3D):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import _r8_gfx_improvements_common as G  # noqa: E402
import nifkit  # noqa: E402
import preview  # noqa: E402
import texkit as tk  # noqa: E402

HZ = os.path.dirname(ART3D)
OUT_R12 = os.environ.get('HZ_R12_OUT') or os.path.join(ART3D, 'out', 'r12')     # Stage G1: test variants elsewhere
STAGING = os.path.join(HZ, 'staging')
PLOT = 180.0


def write_model(folder, nifname, B, A, spec, texname, fmt=None):
    """Write OUT_R12/<folder>/<texname> (DXT5 if the atlas has alpha, else DXT1) and <nifname>.nif."""
    d = os.path.join(OUT_R12, folder)
    os.makedirs(d, exist_ok=True)
    if fmt is None:
        fmt = 'dxt5' if (A.img[..., 3] < 0.999).any() else 'dxt1'
    tk.save(A.img if fmt == 'dxt5' else A.img[..., :3], os.path.join(d, texname), fmt)
    parts = [nifkit.Part(p, B.mesh(p), texname, kind=k, **kw) for p, k, kw in spec if p in B.P]
    nif = os.path.join(d, nifname + '.nif')
    rep = nifkit.write(nif, parts)
    tris = B.tris()
    lo, hi = rep['bounds']
    print('%s: triangles %s total %d; bounds x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f; texture %s %s'
          % (nifname, tris, sum(tris.values()), lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], texname, fmt))
    return nif, rep


def _render(models, cam, terrain, ss, grid=True):
    return preview._to_im(preview._downsample(preview.render(models, cam, terrain, grid=grid), ss))


def game_view(models, terrain, target=(0.0, 0.0, 0.0), ss=2, crop=(240, 150), enlarge=2, grid=False):
    """Game zoom (a plot ~120 px wide, pitch 50 as the round-8 helper), cropped around the target and enlarged."""
    cam = G._game_cam(ss, target=target)
    b = _render(models, cam, terrain, ss, grid=grid)
    cx, cy = b.width // 2, b.height // 2
    b = b.crop((cx - crop[0], cy - crop[1], cx + crop[0], cy + crop[1]))
    return b.resize((b.width * enlarge, b.height * enlarge), Image.LANCZOS) if enlarge != 1 else b


def close_view(models, terrain, target=(0.0, 0.0, 4.0), dist=330.0, pitch=45.0, yaw=0.0, W=760, H=520, ss=2,
               grid=True):
    cam = preview.oblique(target=target, dist=dist, pitch=pitch, yaw=yaw, W=W * ss, H=H * ss, fov=40)
    return _render(models, cam, terrain, ss, grid=grid)


def sheet(path, tiles, cols=1):
    return G._sheet(path, tiles, cols)


def at(nif, cells):
    """preview.Model copies of one nif at plot cells [(i, j), ...] (i east, j north)."""
    return [preview.Model(nif, 1.0, (i * PLOT, j * PLOT, 0.0)) for i, j in cells]


def rough_tiles(nif, terrain, reliefs=((8, 0), (16, 0), (16, 6))):
    tiles = []
    for relief, drop in reliefs:
        tm = preview.with_rough([preview.Model(nif, 1.0)], terrain, relief, drop=drop)
        tiles.append(('rough relief %d, drop %d (oblique)' % (relief, drop),
                      close_view(tm, terrain, target=(0, 0, 6.0), dist=330, pitch=40, W=520, H=380)))
        tiles.append(('low side view (yaw 35, pitch 14), relief %d drop %d' % (relief, drop),
                      close_view(tm, terrain, target=(0, 0, 4.0), dist=250, pitch=14, yaw=35, W=520, H=300)))
    return tiles


# ================================================================================================ staging
def _check(p):
    try:
        if p.lower().endswith('.nif'):
            nifkit.verify(p)
        else:
            tk.verify_dds(p)
        return True
    except AssertionError as e:
        return str(e)


def stage_folder(folder, batch, files):
    """Verify OUT_R12/<folder>/<files>, copy them to staging/<batch>/Assets/art/Terrain/Horizons/<folder>/, verify
    the COPY and compare bytes. Returns the report lines; raises SystemExit on any problem."""
    src = os.path.join(OUT_R12, folder)
    rep, ok = [], True
    for f in files:
        r = _check(os.path.join(src, f))
        ok &= r is True
        rep.append('source %s/%s: %s' % (folder, f, 'verified' if r is True else 'PROBLEM %s' % r))
    if not ok:
        print('\n'.join(rep))
        raise SystemExit('not staged: the source does not verify')
    dst = os.path.join(STAGING, batch, 'Assets', 'art', 'Terrain', 'Horizons', folder)
    os.makedirs(dst, exist_ok=True)
    for f in files:
        shutil.copyfile(os.path.join(src, f), os.path.join(dst, f))
    for f in files:
        p = os.path.join(dst, f)
        r = _check(p)
        same = open(p, 'rb').read() == open(os.path.join(src, f), 'rb').read()
        ok &= (r is True) and same
        rep.append('staged %s: %s, identical bytes %s' % (os.path.relpath(p, HZ), 'verified' if r is True else 'PROBLEM %s' % r, same))
    extra = sorted(set(os.listdir(dst)) - set(files))
    if extra:
        rep.append('NOTE: other files in the staged folder: %s' % extra)
    print('\n'.join(rep))
    if not ok:
        raise SystemExit('staged copy does not verify')
    return rep
