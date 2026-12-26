# -*- coding: utf-8 -*-
"""Private helpers of modeller M2 (round 6 "Atlas"): polar heightfields, multi-terrain game-zoom strips, notes, the
contact sheet. Nothing here belongs to the kit (owner: r6-3d); the kit files are only imported, never changed.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import landmark  # noqa: E402
import meshkit as mk  # noqa: E402
import preview  # noqa: E402
import texkit as tk  # noqa: E402

PLOT = 180.0
OUT = os.path.join(os.path.dirname(HERE), 'out')

def terrain_key(name):
    """Game terrain name (TUNDRA, SALT_FLATS ...) -> the previewer's name (it draws the game's real terrain textures)."""
    k = name.lower()
    preview.Ground(k)                       # raises if the kit does not know it
    return k


# ================================================================================================ geometry
def polar_mesh(zfun, R, n_theta=72, n_r=28, r_pow=1.0, theta0=0.0, cx=0.0, cy=0.0):
    """Disc mesh: centre vertex + n_r rings of n_theta vertices (ring k at R * (k / n_r) ** r_pow), heights from
    zfun(X, Y) (arrays). Faces wind CCW seen from above. Ring vertices start at angle theta0 (radians)."""
    rs = R * (np.arange(1, n_r + 1) / n_r) ** r_pow
    th = theta0 + 2 * np.pi * np.arange(n_theta) / n_theta
    Rr, T = np.meshgrid(rs, th, indexing='ij')
    X = np.r_[cx, (cx + Rr * np.cos(T)).ravel()]
    Y = np.r_[cy, (cy + Rr * np.sin(T)).ravel()]
    Z = np.asarray(zfun(X, Y), np.float64)
    v = np.stack([X, Y, Z], 1)
    f = []
    for j in range(n_theta):
        f.append((0, 1 + j, 1 + (j + 1) % n_theta))
    for k in range(n_r - 1):
        b0, b1 = 1 + k * n_theta, 1 + (k + 1) * n_theta
        for j in range(n_theta):
            jn = (j + 1) % n_theta
            f += [(b0 + j, b1 + j, b1 + jn), (b0 + j, b1 + jn, b0 + jn)]
    return mk.Mesh(v, np.array(f, np.int64)).smooth_normals()


def contour_mesh(zfun, levels, n_theta=64, shape=None, theta0=0.0, cx=0.0, cy=0.0):
    """Like polar_mesh, but ring k lies on the contour d = levels[k] of a shaped distance: its vertices sit at radius
    levels[k] * shape(theta) (shape=None: circles). With the heights a function of d, rings follow the contour lines
    exactly: crisp ledges, terraces and rims. levels must start above 0 (the centre vertex is d = 0)."""
    th = theta0 + 2 * np.pi * np.arange(n_theta) / n_theta
    sr = np.ones(n_theta) if shape is None else np.asarray(shape(th), np.float64)
    lv = np.asarray(levels, np.float64)
    Rr = lv[:, None] * sr[None, :]
    T = np.broadcast_to(th[None, :], Rr.shape)
    X = np.r_[cx, (cx + Rr * np.cos(T)).ravel()]
    Y = np.r_[cy, (cy + Rr * np.sin(T)).ravel()]
    Z = np.asarray(zfun(X, Y), np.float64)
    v = np.stack([X, Y, Z], 1)
    n_r = len(lv)
    j = np.arange(n_theta)
    jn = (j + 1) % n_theta
    f = [np.stack([np.zeros(n_theta, np.int64), 1 + j, 1 + jn], 1)]
    for k in range(n_r - 1):
        b0, b1 = 1 + k * n_theta, 1 + (k + 1) * n_theta
        f += [np.stack([b0 + j, b1 + j, b1 + jn], 1), np.stack([b0 + j, b1 + jn, b0 + jn], 1)]
    return mk.Mesh(v, np.vstack(f)).smooth_normals()


def grid_mesh(xs, ys, zfun, skirt=4.5, warp=None):
    """Heightfield on a NON-uniform grid (xs, ys increasing; dense rows where the shape needs a crisp edge, e.g. the
    top and foot of a cliff). warp(X, Y) -> (X, Y) may move vertices sideways before the heights are taken (flutes).
    A skirt hangs from the rim to min(z, 0) - skirt, like meshkit.heightfield."""
    X, Y = np.meshgrid(np.asarray(xs, np.float64), np.asarray(ys, np.float64))
    if warp is not None:
        X, Y = warp(X, Y)
    Z = np.asarray(zfun(X, Y), np.float64)
    ny, nx = Z.shape
    v = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    f = mk._grid_faces(nx, ny)
    m = mk.Mesh(v, f)
    if skirt:
        ring = np.r_[np.arange(nx), np.arange(1, ny) * nx + nx - 1, (ny - 1) * nx + np.arange(nx - 2, -1, -1),
                     np.arange(ny - 2, 0, -1) * nx]
        low = v[ring].copy()
        low[:, 2] = np.minimum(low[:, 2], 0.0) - skirt
        base = len(v)
        m.v = np.vstack([v, low])
        k = len(ring)
        a, b = ring, np.roll(ring, -1)
        c, d = base + (np.arange(k) + 1) % k, base + np.arange(k)
        m.f = np.vstack([f, np.stack([a, d, c], 1), np.stack([a, c, b], 1)])
    return m.smooth_normals()


def toe(X, Y, H, thr=0.5, slope=1.5, floor=-34.0, rim=84.5, rim_last=0):
    """In-game fix 2026-11-13 (real pictures: the game's ground under a wonder lies LOWER than the previewer's z = 0,
    so a ground plate sunk to -4.5 shows as a square slab with vertical sides). Every point below `thr` (off the
    landmark) is set to slope down from the landmark's edge: z = -slope * (distance to the nearest point >= thr),
    never below `floor`; points beyond `rim` (max(|x|, |y|)) go to `floor` (the hills fix: the rim stays at -34).
    So the solid geometry runs on down below the ground on every side with the landmark's own (irregular) outline.
    Use it on the arrays a mesh is built from (wrap the height function), not in shaders: it needs all points."""
    X, Y, H = np.asarray(X, np.float64), np.asarray(Y, np.float64), np.array(H, np.float64)
    x, y, h = X.ravel(), Y.ravel(), H.ravel()
    hi = h >= thr
    lo = ~hi
    if hi.any() and lo.any() and hi.sum() + lo.sum() > 8:
        ph = np.stack([x[hi], y[hi]], 1)
        pl = np.stack([x[lo], y[lo]], 1)
        d = np.empty(len(pl))
        for s in range(0, len(pl), 400):
            q = pl[s:s + 400]
            d[s:s + 400] = np.sqrt(((q[:, None, :] - ph[None, :, :]) ** 2).sum(2).min(1))
        h[lo] = np.maximum(floor, -slope * d)
    h[np.maximum(np.abs(x), np.abs(y)) > rim] = floor
    if rim_last:                     # polar / contour meshes: their outermost ring is the last rim_last points
        h[-rim_last:] = floor
    return h.reshape(H.shape)


def snap(X, Y, dfun, targets, reach, iters=3, eps=0.05):
    """Move grid vertices that lie within `reach` of a contour dfun = t (t in targets) onto that contour (Newton steps
    along the gradient). On a regular grid this turns the staircase of a curved cliff edge into a clean curve."""
    X, Y = np.array(X, np.float64), np.array(Y, np.float64)
    d0 = dfun(X, Y)
    tgt = np.full(X.shape, np.nan)
    best = np.full(X.shape, np.inf)
    for t in targets:
        e = np.abs(d0 - t)
        sel = (e < reach) & (e < best)
        tgt[sel], best[sel] = t, e[sel]
    m = np.isfinite(tgt)
    x, y, t = X[m], Y[m], tgt[m]
    for _ in range(iters):
        d = dfun(x, y)
        gx = (dfun(x + eps, y) - dfun(x - eps, y)) / (2 * eps)
        gy = (dfun(x, y + eps) - dfun(x, y - eps)) / (2 * eps)
        g2 = np.maximum(gx * gx + gy * gy, 1e-9)
        x = x + (t - d) * gx / g2
        y = y + (t - d) * gy / g2
    X[m], Y[m] = x, y
    return X, Y


def split(m, face_mask):
    """Two meshes from one (after box_unwrap, so both keep their places in the same atlas): faces where face_mask is
    True, and the rest. Unused vertices are dropped."""
    out = []
    for sel in (np.asarray(face_mask, bool), ~np.asarray(face_mask, bool)):
        f = m.f[sel]
        used, inv = np.unique(f.reshape(-1), return_inverse=True)
        out.append(mk.Mesh(m.v[used], inv.reshape(-1, 3), None if m.uv is None else m.uv[used],
                           None if m.n is None else m.n[used], None if m.c is None else m.c[used]))
    return out


def ribbon(path, widths, direction, v0=0.0, v1=1.0, normal=(0.0, 0.0, 1.0)):
    """A flat strip along a 3D path (K,3), widths (K,), spread along the horizontal `direction` (2D or 3D). Single
    sided: it faces the side its winding shows - the strip is wound to face south (-y) unless direction is along y.
    uv: u across (0..1), v along (v0..v1). Normals all = `normal` (even lighting, for steam / spray)."""
    P = np.asarray(path, np.float64)
    w = np.asarray(widths, np.float64)
    e = np.r_[np.asarray(direction, np.float64)[:2], 0.0]
    e /= np.linalg.norm(e)
    K = len(P)
    L = P - e * (w / 2)[:, None]
    R = P + e * (w / 2)[:, None]
    v = np.vstack([L, R])
    k = np.arange(K - 1)
    f = np.vstack([np.stack([k, K + k, K + k + 1], 1), np.stack([k, K + k + 1, k + 1], 1)])
    m = mk.Mesh(v, f)
    fn = m.face_normals()
    if fn[:, 1].mean() > 0:                      # make it face south (towards the game camera)
        m.f = m.f[:, ::-1].copy()
    vv = v0 + (v1 - v0) * np.arange(K) / max(K - 1, 1)
    m.uv = np.stack([np.r_[np.zeros(K), np.ones(K)], np.r_[vv, vv]], 1)
    m.n = np.tile(np.asarray(normal, np.float64), (len(v), 1))
    return m


def superellipse(p, ax=1.0, ay=1.0):
    """shape(theta) for contour_mesh: radius of the unit superellipse |x/ax|^p + |y/ay|^p = 1 at angle theta."""
    def s(th):
        c, sn = np.abs(np.cos(th)) / ax, np.abs(np.sin(th)) / ay
        return 1.0 / np.maximum(c ** p + sn ** p, 1e-12) ** (1.0 / p)
    return s


def sdist(x, y, p, ax=1.0, ay=1.0):
    """The matching superellipse distance (equals d on the ring of radius d * shape(theta))."""
    return (np.abs(x / ax) ** p + np.abs(y / ay) ** p) ** (1.0 / p)


def fbm2(X, Y, scale, octaves=3, seed=0, z=0.0):
    return tk.fbm(tk.p3(X, Y, z), scale, octaves, seed).reshape(np.shape(X))


def ridged2(X, Y, scale, octaves=3, seed=0):
    return tk.ridged(tk.p3(X, Y), scale, octaves, seed).reshape(np.shape(X))


def ragged_radius(X, Y, r0, amp, seed=1, lobes=2.5):
    """A noisy outline radius around the origin (no disc pedestal): r0 + amp * (noise - 0.5)."""
    a = np.arctan2(Y, X)
    n = tk.fbm(tk.p3(np.cos(a) * lobes, np.sin(a) * lobes), 1.0, 3, seed).reshape(np.shape(X))
    return r0 + amp * (n - 0.5) * 2


def sheet_part(points_xy_z, faces, n=(0, 0, 1)):
    v = np.asarray(points_xy_z, np.float64)
    m = mk.Mesh(v, faces)
    m.n = np.tile(np.asarray(n, np.float64), (len(v), 1))
    return m


# ================================================================================================ previews
def game_cam(ss=2, W=640, H=420, pitch=50):
    dist = 1700.0
    for _ in range(3):
        cam = preview.oblique(target=(0, 0, 0), dist=dist, pitch=pitch, W=W * ss, H=H * ss, fov=40)
        pr = cam.project(np.array([[-PLOT / 2, 0, 0], [PLOT / 2, 0, 0]]))
        width = abs(pr[0][1] - pr[0][0]) / ss
        dist *= width / 120.0
    return cam


def render_img(models, cam, terrain, ss=2, grid=True):
    t = terrain_key(terrain)
    return preview._to_im(preview._downsample(preview.render(models, cam, t, grid=grid), ss))


def game_tile(models, terrain, ss=2, box=(130, 150, 130, 80)):
    """Game-zoom render cropped around the plot: box = (left, up, right, down) pixels from the plot centre."""
    cam = game_cam(ss)
    img = render_img(models, cam, terrain, ss)
    pr = cam.project(np.array([[0.0, 0.0, 0.0]]))
    cx, cy = int(pr[0][0] / ss), int(pr[1][0] / ss)
    return img.crop((cx - box[0], cy - box[1], cx + box[2], cy + box[3]))


def terrain_strip(nif, terrains, out_png, refs=(), close=True, ss=2):
    """Row 1: game-zoom crops on every terrain (with the reference models beside it on the first).
    Row 2: a close oblique (45 degrees) on the first terrain and a close view from the south-east."""
    m = preview.Model(nif, 1.0)
    tiles = []
    for i, t in enumerate(terrains):
        mods = [m] + (preview.load_refs(list(refs)) if (refs and i == 0) else [])
        box = (310, 150, 310, 80) if (refs and i == 0) else (130, 150, 130, 80)
        tiles.append((t, game_tile(mods, t, ss, box)))
    closeups = []
    if close:
        cam = preview.oblique(target=(0, 0, 25.0), dist=480, pitch=40, W=460 * ss, H=340 * ss)
        closeups.append(('close, from the south', render_img([m], cam, terrains[0], ss)))
        cam = preview.oblique(target=(0, 0, 25.0), dist=480, pitch=30, yaw=-50, W=460 * ss, H=340 * ss)
        closeups.append(('close, from the south-west, low', render_img([m], cam, terrains[-1], ss)))
    pad = 6
    W1 = pad + sum(im.width + pad for _, im in tiles)
    W2 = pad + sum(im.width + pad for _, im in closeups)
    W = max(W1, W2)
    H = pad + 16 + max(im.height for _, im in tiles) + pad + (16 + max([im.height for _, im in closeups] or [0]) + pad if closeups else 0)
    sh = Image.new('RGB', (W, H), (30, 32, 36))
    dr = ImageDraw.Draw(sh)
    x, y = pad, pad
    for t, im in tiles:
        dr.text((x, y), 'game zoom on %s' % t, fill=(220, 220, 220))
        sh.paste(im, (x, y + 16))
        x += im.width + pad
    y += 16 + max(im.height for _, im in tiles) + pad
    x = pad
    for lab, im in closeups:
        dr.text((x, y), lab, fill=(220, 220, 220))
        sh.paste(im, (x, y + 16))
        x += im.width + pad
    sh.save(out_png)
    return out_png


def button(nif, out_base, terrain, pitch=32.0, yaw=0.0, zoom=1.0, target_z=0.45, ground=True, ss=4):
    """A 64 x 64 emblem: the model framed tighter than the kit's default, seen lower so the silhouette stands
    against the sky (pitch / zoom per landmark). Overwrites <name>_button.dds / .png written by landmark.finish."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), 'art'))
    import ddsio
    m = preview.Model(nif, 1.0)
    allv = np.vstack([s['v'] for s in m.shapes])
    vis = allv[allv[:, 2] > 0.5] if (allv[:, 2] > 0.5).any() else allv
    lo, hi = vis.min(0), vis.max(0)
    c = (lo + hi) / 2
    span = max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2])
    cam = preview.oblique(target=(c[0], c[1], hi[2] * target_z), dist=span * 1.45 / zoom, pitch=pitch, yaw=yaw,
                          W=64 * ss, H=64 * ss, fov=36)
    img = preview.render([m], cam, terrain_key(terrain), grid=False, ground=ground)
    im = Image.fromarray(np.clip(np.round(img * 255), 0, 255).astype(np.uint8), 'RGB').resize((64, 64), Image.LANCZOS).convert('RGBA')
    ddsio.save_a8r8g8b8(im, out_base + '.dds')
    im.save(out_base + '.png')
    return out_base + '.dds'


def finish(name, parts, textures, terrains, refs=('everest',), notes=None, report_note='', btn=None):
    """landmark.finish on the first terrain + (optional) own button + the terrain strip + notes.txt."""
    t0 = terrain_key(terrains[0])
    for t in terrains:
        terrain_key(t)
    d = landmark.finish(name, parts, textures, terrain=t0, refs=list(refs), notes=report_note)
    nif = os.path.join(d, name + '.nif')
    if btn is not None:
        kw = dict(btn)
        button(nif, os.path.join(d, name + '_button'), kw.pop('terrain', t0), **kw)
        with open(os.path.join(d, 'report.txt'), 'a', encoding='utf-8') as fh:
            fh.write('button re-rendered by scenes/_m2_common.button (%s), 64x64 A8R8G8B8\n' % (', '.join('%s=%s' % kv for kv in sorted(btn.items())) or 'defaults'))
    terrain_strip(nif, terrains, os.path.join(d, name + '_terrains.png'), refs=refs)
    if notes:
        open(os.path.join(d, 'notes.txt'), 'w', encoding='utf-8').write('\n'.join(notes) + '\n')
    return d


def contact_sheet(names, out_png, terrains=None, ss=2):
    """All landmarks at game zoom, one tile each (on their first terrain), labelled; plus the buttons."""
    tiles = []
    for i, nm in enumerate(names):
        nif = os.path.join(OUT, nm, nm + '.nif')
        t = terrains[i] if terrains else 'tundra'
        im = game_tile([preview.Model(nif, 1.0)], t, ss, box=(110, 140, 110, 75))
        btn = os.path.join(OUT, nm, nm + '_button.png')
        b = Image.open(btn).convert('RGB') if os.path.exists(btn) else None
        tiles.append((nm, t, im, b))
    cols = 5
    tw, th = tiles[0][2].width, tiles[0][2].height
    pad = 6
    rows = int(math.ceil(len(tiles) / cols))
    sh = Image.new('RGB', (pad + cols * (tw + pad), pad + rows * (th + 16 + 64 + 2 * pad)), (30, 32, 36))
    dr = ImageDraw.Draw(sh)
    for k, (nm, t, im, b) in enumerate(tiles):
        x = pad + (k % cols) * (tw + pad)
        y = pad + (k // cols) * (th + 16 + 64 + 2 * pad)
        dr.text((x, y), '%s (%s)' % (nm.replace('hz_nw_', ''), t), fill=(225, 225, 225))
        sh.paste(im, (x, y + 16))
        if b is not None:
            sh.paste(b, (x, y + 16 + th + pad))
            dr.text((x + 70, y + 16 + th + pad + 24), 'button 64x64', fill=(160, 160, 160))
    sh.save(out_png)
    return out_png
