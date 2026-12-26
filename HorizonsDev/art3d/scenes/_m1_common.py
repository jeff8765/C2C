# -*- coding: utf-8 -*-
"""Private helpers of modeller M1 (round 6 "Atlas", Earth rock forms): lofted rock bodies, polygon distance fields,
ground decals, multi-terrain preview sheets and the contact sheet.

Nothing here belongs to the kit; anything generally useful is proposed to the kit owner (r6-3d).
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import meshkit as mk  # noqa: E402
import preview  # noqa: E402
import texkit as tk  # noqa: E402

PLOT = 180.0
OUT = os.path.join(os.path.dirname(HERE), 'out')


# ================================================================================================ outlines
def blob(w, h, n=32, power=2.6, noise=0.08, seed=0, freq=3.0, rot=0.0):
    """Closed CCW outline (n,2): a superellipse w x h (full widths), radius jittered by smooth angular noise."""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    c, s = np.cos(a), np.sin(a)
    r = (np.abs(c) ** power + np.abs(s) ** power) ** (-1.0 / power)
    P = np.stack([np.cos(a) * freq, np.sin(a) * freq, np.full(n, seed * 7.31)], 1)
    r = r * (1 + noise * (2 * tk.fbm(P, 1.0, 3, seed) - 1))
    pts = np.stack([0.5 * w * r * c, 0.5 * h * r * s], 1)
    if rot:
        ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        pts = pts @ np.array([[ca, sa], [-sa, ca]])
    return pts


def outline_normals(p):
    """Outward unit normals of a CCW closed outline (n,2)."""
    t = np.roll(p, -1, 0) - np.roll(p, 1, 0)
    nrm = np.stack([t[:, 1], -t[:, 0]], 1)
    return nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)


def poly_sdf(X, Y, poly):
    """Signed distance from points (X, Y arrays) to a closed polygon (n,2): negative inside."""
    X = np.asarray(X, np.float64)
    P = np.stack([X.ravel(), np.asarray(Y, np.float64).ravel()], 1)
    a = np.asarray(poly, np.float64)
    b = np.roll(a, -1, 0)
    d = np.full(len(P), np.inf)
    inside = np.zeros(len(P), bool)
    for (ax, ay), (bx, by) in zip(a, b):
        ex, ey = bx - ax, by - ay
        L2 = ex * ex + ey * ey + 1e-12
        t = np.clip(((P[:, 0] - ax) * ex + (P[:, 1] - ay) * ey) / L2, 0, 1)
        dx, dy = P[:, 0] - (ax + t * ex), P[:, 1] - (ay + t * ey)
        d = np.minimum(d, np.hypot(dx, dy))
        cond = ((ay > P[:, 1]) != (by > P[:, 1]))
        xin = ax + (P[:, 1] - ay) * ex / (ey + 1e-12)
        inside ^= cond & (P[:, 0] < xin)
    return np.where(inside, -d, d).reshape(X.shape)


# ================================================================================================ lofted bodies
def loft(outline, profile, cx=0.0, cy=0.0, seed=0, rnoise=0.0, rfreq=1 / 9.0, top='dome', top_h=1.5, top_r=0.55,
         znoise=0.0):
    """A rock body from one CCW outline (n,2) swept up through `profile` = [(z, offset), ...] bottom to top: at each
    level the outline is pushed out along its normals by `offset` model units (talus skirts: large offsets low down;
    cliffs: ~0). rnoise adds 3D noise (units) to the offsets (gullies, buttresses). top: 'dome' closes the top with an
    inner ring (top_r of the top outline, top_h higher) and a centre point; 'flat' the same with top_h = 0; None open.
    Returns a Mesh (no uvs, smooth normals; call crease_normals as wanted)."""
    p = np.asarray(outline, np.float64)
    n = len(p)
    nrm = outline_normals(p)
    rows = []
    for k, lev in enumerate(profile):
        z, off = lev[0], lev[1]
        amp = lev[2] if len(lev) > 2 else rnoise
        q = p + nrm * off
        if amp:
            P3 = np.c_[p + [cx, cy], np.full(n, z)]
            q = q + nrm * (amp * (2 * tk.fbm(P3 * [1, 1, 0.35], rfreq, 3, seed) - 1))[:, None]
        zz = np.full(n, float(z))
        if znoise and k == len(profile) - 1:
            zz = zz + znoise * (2 * tk.fbm(np.c_[q, zz], 1 / 10.0, 2, seed + 5) - 1)
        rows.append(np.c_[q, zz])
    v = list(rows)
    f = []
    for k in range(len(profile) - 1):
        for j in range(n):
            a, b = k * n + j, k * n + (j + 1) % n
            f += [(a, b, b + n), (a, b + n, a + n)]
    if top:
        last = rows[-1]
        ctr = last.mean(0)
        th = top_h if top == 'dome' else 0.0
        inner = ctr + (last - ctr) * top_r
        inner[:, 2] = last[:, 2] + th * 0.75
        apex = ctr.copy()
        apex[2] = last[:, 2].mean() + th
        base = len(profile) * n
        v += [inner, apex[None, :]]
        A = base + n
        T = (len(profile) - 1) * n
        for j in range(n):
            jn = (j + 1) % n
            f += [(T + j, T + jn, base + jn), (T + j, base + jn, base + j), (base + j, base + jn, A)]
    m = mk.Mesh(np.vstack(v), f)
    m.translate(cx, cy, 0)
    return m.smooth_normals()


def stack(outline, levels, cx=0.0, cy=0.0, top='dome', top_h=1.5, top_r=0.5, top_dz=None, shift=None):
    """Rings of one CCW outline (n,2) scaled about the origin: levels = [(z, scale), ...] bottom to top (towers,
    fluted columns, domes). top_dz (n,) lifts / drops the top ring per vertex (broken column tops); shift(z) -> (dx, dy)
    leans the body. top: 'dome' / 'flat' / None as in loft. Returns a Mesh with smooth normals."""
    p = np.asarray(outline, np.float64)
    n = len(p)
    rows = []
    for k, (z, s) in enumerate(levels):
        q = p * s
        if shift is not None:
            q = q + np.asarray(shift(z))
        zz = np.full(n, float(z))
        if top_dz is not None and k == len(levels) - 1:
            zz = zz + top_dz
        rows.append(np.c_[q, zz])
    v = list(rows)
    f = []
    for k in range(len(levels) - 1):
        for j in range(n):
            a, b = k * n + j, k * n + (j + 1) % n
            f += [(a, b, b + n), (a, b + n, a + n)]
    if top:
        last = rows[-1]
        ctr = last.mean(0)
        th = top_h if top == 'dome' else 0.0
        inner = ctr + (last - ctr) * top_r
        inner[:, 2] = last[:, 2].max() + th * 0.6
        apex = ctr.copy()
        apex[2] = last[:, 2].max() + th
        base = len(levels) * n
        v += [inner, apex[None, :]]
        A = base + n
        T = (len(levels) - 1) * n
        for j in range(n):
            jn = (j + 1) % n
            f += [(T + j, T + jn, base + jn), (T + j, base + jn, base + j), (base + j, base + jn, A)]
    m = mk.Mesh(np.vstack(v), f)
    m.translate(cx, cy, 0)
    return m.smooth_normals()


def polar_mesh(radii, nang, height, sx=1.0, sy=1.0):
    """A face-up polar grid: rings at `radii` (increasing, > 0) with `nang` vertices each, plus a centre vertex; the
    ellipse is scaled sx, sy; z = height(X, Y). For round landmarks (rings, craters, domes) the circles stay smooth,
    and the radii can be packed where the relief is steep."""
    r = np.asarray(radii, np.float64)
    th = 2 * np.pi * np.arange(nang) / nang
    R, T = np.meshgrid(r, th, indexing='ij')                       # rows = radii
    X = np.r_[0.0, (R * np.cos(T)).ravel() * sx]
    Y = np.r_[0.0, (R * np.sin(T)).ravel() * sy]
    Z = height(X, Y)
    v = np.stack([X, Y, Z], 1)
    f = []
    for j in range(nang):
        f.append((0, 1 + j, 1 + (j + 1) % nang))
    for i in range(len(r) - 1):
        a0, b0 = 1 + i * nang, 1 + (i + 1) * nang
        for j in range(nang):
            jn = (j + 1) % nang
            f += [(a0 + j, b0 + j, b0 + jn), (a0 + j, b0 + jn, a0 + jn)]
    m = mk.Mesh(v, f)
    if (m.face_normals()[:, 2] < 0).mean() > 0.5:
        m.f = m.f[:, ::-1].copy()
    return m.smooth_normals()


def toe(X, Y, H, thr=0.5, slope=1.5, floor=-34.0, rim=84.5):
    """In-game fix 2026-11-13 (same rule as M2's toe(); real pictures: the ground under a wonder can lie up to ~10
    units LOWER than z = 0, so an edge stopping at -4 hangs in the air): every point below `thr` slopes down from the
    landmark's own outline, z = -slope * distance, never below `floor`; points beyond `rim` go to `floor`."""
    X, Y, H = np.asarray(X, np.float64), np.asarray(Y, np.float64), np.array(H, np.float64)
    x, y, h = X.ravel(), Y.ravel(), H.ravel()
    hi = h >= thr
    lo = ~hi
    if hi.any() and lo.any():
        ph = np.stack([x[hi], y[hi]], 1)
        pl = np.stack([x[lo], y[lo]], 1)
        d = np.empty(len(pl))
        for s in range(0, len(pl), 400):
            q = pl[s:s + 400]
            d[s:s + 400] = np.sqrt(((q[:, None, :] - ph[None, :, :]) ** 2).sum(2).min(1))
        h[lo] = np.maximum(floor, np.minimum(h[lo], -slope * d))
    h[np.maximum(np.abs(x), np.abs(y)) > rim] = floor
    return h.reshape(H.shape)


def drop_underground(m, z=-2.5):
    """Delete the triangles whose three corners all lie below z, and the vertices only they used. In-game pictures
    (2026-11-13) showed a heightfield's flat -4 floor and its skirt as a square slab: the game's terrain does not
    hide them everywhere, so nothing but slopes running into the ground may stay below zero."""
    keep = (m.v[m.f, 2] >= z).any(1)
    f = m.f[keep]
    used = np.unique(f)
    remap = -np.ones(len(m.v), np.int64)
    remap[used] = np.arange(len(used))
    return mk.Mesh(m.v[used], remap[f], None if m.uv is None else m.uv[used], None if m.n is None else m.n[used],
                   None if m.c is None else m.c[used])


def place_on(probe, pts, z_off=0.0):
    """(K,3) points: (x, y) on the probe's surface height."""
    pts = np.asarray(pts, np.float64)
    return np.c_[pts[:, :2], probe.height(pts[:, 0], pts[:, 1]) + z_off]


def pine(h=7.0, r=2.2, seg=6, tiers=2):
    """A low-poly conifer: stacked open cones (no trunk), base at z = -0.5."""
    parts = []
    for t in range(tiers):
        z0 = -0.5 + h * 0.32 * t
        hh = h * (0.75 - 0.15 * t)
        rr = r * (1 - 0.25 * t)
        parts.append(mk.cone(rr, hh, seg=seg, z0=z0, cap=False))
    return mk.merge(parts)


# ================================================================================================ swatch strip
# Many small objects (trees, shrubs, boulders) waste atlas space when box_unwrap gives each facet its own chart.
# Instead: squeeze the baked atlas into v in [0, 1 - STRIP] and give the small objects uvs inside a swatch strip at the
# bottom of the same texture, painted with plain colours (one texture, no extra part needed).
STRIP = 0.0625          # 32 texel rows of a 512 texture


def reserve_strip(m, frac=STRIP):
    """Squeeze a box_unwrap'ed mesh's uvs into v in [0, 1 - frac] (call before baking)."""
    m.uv = m.uv * np.array([1.0, 1.0 - frac])
    return m


def strip_uv(m, u0, u1, frac=STRIP, along='z'):
    """uvs for a small-object mesh: u runs from u0 (bottom) to u1 (top) by height, v in the middle of the strip."""
    z = m.v[:, 2]
    if along == 'z':
        t = (z - z.min()) / max(np.ptp(z), 1e-6)
    elif along == 'normal':                      # undersides dark, tops light: works for many objects at once
        if m.n is None:
            m.smooth_normals()
        t = np.clip(0.5 + 0.5 * m.n[:, 2], 0, 1)
    else:
        t = np.zeros(len(z))
    m.uv = np.stack([u0 + (u1 - u0) * t, np.full(len(z), 1 - frac / 2)], 1)
    return m


def paint_strip(img, swatches, frac=STRIP):
    """swatches = [(u0, u1, colour_at_u0, colour_at_u1), ...]: horizontal ramps painted into the strip rows."""
    S = img.shape[0]
    r0 = int(round(S * (1 - frac))) + 1
    xs = (np.arange(S) + 0.5) / S
    for u0, u1, c0, c1 in swatches:
        m = (xs >= u0 - 2.0 / S) & (xs <= u1 + 2.0 / S)
        t = np.clip((xs[m] - u0) / max(u1 - u0, 1e-6), 0, 1)[:, None]
        row = tk.C(c0) * (1 - t) + tk.C(c1) * t
        img[r0:, m, :3] = row[None, :, :]
    return img


def tag(m, *vals):
    """Vertex colour tag for baking (up to 4 floats 0..1)."""
    c = list(vals) + [0.0] * (4 - len(vals))
    m.c = np.tile(np.asarray(c[:4], np.float64), (m.nvert, 1))
    return m


# ================================================================================================ decals
def ground_decal(size=176.0, n=14, z=2.5, cx=0.0, cy=0.0):
    """A flat face-up grid (n x n vertices) at height z with planar uvs over its own extent (u east, v south)."""
    m = mk.grid(n, n, size, z=0.0)
    m.v[:, 2] = z
    m.translate(cx, cy, 0)
    mk.planar_uv(m, extent=(cx - size / 2, cx + size / 2, cy - size / 2, cy + size / 2))
    m.n = np.tile([0.0, 0.0, 1.0], (m.nvert, 1))
    return m


def decal_points(res, size=176.0, cx=0.0, cy=0.0):
    """Model-space points (res*res, 3) of the texel centres of a decal made by ground_decal (row 0 = north)."""
    yy, xx = (np.mgrid[0:res, 0:res] + 0.5) / res
    X = cx - size / 2 + xx * size
    Y = cy + size / 2 - yy * size
    return np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)


def ragged_alpha(P, r0, r1, seed=0, wobble=0.25, sx=1.0, sy=1.0, fine_amp=10.0, fine_scale=1 / 6.0):
    """1 inside r0, 0 beyond r1, the edge warped by noise (no circle or square shows). P (K,3)."""
    r = np.hypot(P[:, 0] / sx, P[:, 1] / sy)
    a = np.arctan2(P[:, 1], P[:, 0])
    w = tk.fbm(np.stack([np.cos(a) * 2.5, np.sin(a) * 2.5, np.full(len(a), seed)], 1), 1.0, 3, seed)
    fine = tk.fbm(P, fine_scale, 3, seed + 3)
    rr = r * (1 + wobble * (w - 0.5) * 2) + (fine - 0.5) * fine_amp
    return tk.smoothstep(r1, r0, rr)


# ================================================================================================ previews
TERRAIN_FALLBACK = {
    # approximate in-game ground colours (dark, light) for terrains the kit's previewer may not know yet
    'scrub': ('#8f8352', '#a59866'), 'badland': ('#8a6a55', '#a2826a'), 'barren': ('#8c8273', '#a29888'),
    'rocky': ('#7d756b', '#958b7e'), 'lush': ('#3f6e2c', '#55853a'), 'muddy': ('#5d5a3c', '#726b48'),
    'dunes': ('#d2ae72', '#e6c690'), 'grassland': ('#5f7f3a', '#7a9447'),
}


def ensure_terrain(name):
    """The kit's previewer now draws the real terrain textures (terrains.py); the fallback table is only used with an
    old previewer that still has a TERRAINS colour table."""
    T = getattr(preview, 'TERRAINS', None)
    if T is not None and name not in T and name in TERRAIN_FALLBACK:
        T[name] = TERRAIN_FALLBACK[name]
    return name


def game_cam(ss, W=640, H=420):
    dist = 1700.0
    for _ in range(3):
        cam = preview.oblique(target=(0, 0, 0), dist=dist, pitch=50, W=W * ss, H=H * ss, fov=40)
        pr = cam.project(np.array([[-PLOT / 2, 0, 0], [PLOT / 2, 0, 0]]))
        width = abs(pr[0][1] - pr[0][0]) / ss
        dist *= width / 120.0
    return cam


def render(models, cam, terrain, ss, grid=True):
    ensure_terrain(terrain)
    return preview._to_im(preview._downsample(preview.render(models, cam, terrain, grid=grid), ss))


def terrain_sheet(nif, terrains, out_png, ss=2):
    """One row per terrain: a close oblique view and a game-zoom crop (plot about 120 px wide, enlarged x2 beside it)."""
    m = preview.Model(nif, 1.0)
    rows = []
    for t in terrains:
        cam = preview.oblique(target=(0, 0, 18.0), dist=400, pitch=45, W=400 * ss, H=300 * ss)
        a = render([m], cam, t, ss)
        g = render([m], game_cam(ss), t, ss)
        cx, cy = g.width // 2, g.height // 2
        g = g.crop((cx - 110, cy - 120, cx + 110, cy + 70))
        g2 = g.resize((g.width * 2, g.height * 2), Image.LANCZOS)
        rows.append((t, [a, g, g2]))
    pad = 6
    w = pad + sum(im.width + pad for im in rows[0][1])
    h = pad + sum(16 + max(im.height for im in r[1]) + pad for r in rows)
    sh = Image.new('RGB', (w, h), (30, 32, 36))
    dr = ImageDraw.Draw(sh)
    y = pad
    for t, imgs in rows:
        dr.text((pad, y), '%s on %s   (close oblique | game zoom 1:1 | game zoom enlarged)' % (os.path.basename(nif), t), fill=(220, 220, 220))
        y += 16
        x = pad
        for im in imgs:
            sh.paste(im, (x, y))
            x += im.width + pad
        y += max(im.height for im in imgs) + pad
    sh.save(out_png)
    return out_png


def game_tile(nif, terrain, ss=2, w=220, h=190):
    """Game-zoom view cropped around the plot."""
    m = preview.Model(nif, 1.0)
    g = render([m], game_cam(ss), terrain, ss)
    cx, cy = g.width // 2, g.height // 2
    return g.crop((cx - w // 2, cy - h + 70, cx + w // 2, cy + 70))


def write_notes(name, exaggerated, compromised, game_only):
    d = os.path.join(OUT, name)
    open(os.path.join(d, 'notes.txt'), 'w', encoding='utf-8').write(
        'Exaggerated: %s\nCompromised: %s\nOnly the game can tell: %s\n' % (exaggerated, compromised, game_only))
