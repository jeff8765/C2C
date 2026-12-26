# -*- coding: utf-8 -*-
"""Private helpers of modeller M4 (space relief landmarks, Horizons round 6). Not part of the kit.

* the mean colour of a body's terrain (from the kit's terrains.py)
* polar heightfields (craters and basins want circular rims; a square grid wastes triangles on them)
* flat decal sheets with planar uvs, and the texture-space coordinates that go with them
* extra previews on a body's other terrains, notes.txt, the contact sheet
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ART3D = os.path.dirname(HERE)
sys.path.insert(0, ART3D)
import meshkit as mk  # noqa: E402
import preview  # noqa: E402
import texkit as tk  # noqa: E402

OUT = os.path.join(ART3D, 'out')

import terrains as _terrains  # noqa: E402  (the kit's real terrain looks, r6-3d)


GAME_SUN = np.array([0.567, -0.434, 0.700]) / np.linalg.norm([0.567, -0.434, 0.700])


def game_light(N):
    """What the game's fixed-function light multiplies a texel by on a surface with normal N (material ambient =
    diffuse = 1, no emissive): ambient 0.3 + sun 0.95 x N.L (NIF_NOTES section 5)."""
    return 0.3 + 0.95 * np.clip(np.asarray(N) @ GAME_SUN, 0, 1)


def flat_look(rgb, N, strength=1.0):
    """Texture colour that renders as `rgb` under the game's light on a surface with normal N - so a slope painted
    with it looks like flat terrain of that colour (the sun never moves in this game). The terrain itself is not lit
    by the sun (it is shaded by a neutral lightmap), so a flat model surface reads lighter than terrain of the same
    texture colour; this divides that out. Limited by the texture's range (slopes turned away from the sun can only be
    lifted so far). strength < 1 keeps some of the real shading."""
    rgb = np.asarray(rgb, np.float64)
    L = game_light(N)
    k = (1.0 / L) ** strength
    k = np.minimum(k, 1.0 / np.maximum(rgb.max(1), 1e-3))       # keep the hue: never clip one channel alone
    return np.clip(rgb * k[:, None], 0, 1)


def terrain_rgb(key):
    """Mean colour (0..1) of a terrain as the previewer composes it - what the landmark's edge must melt into."""
    m = np.asarray(_terrains.get(key)['mean'], np.float64)
    return m / 255.0 if m.max() > 1.0 else m


# ================================================================================================ geometry
def polar_mesh(radii, nseg, hfun, skirt=4.0, rot=0.0):
    """Heightfield on a polar grid: a centre vertex + len(radii) rings of nseg vertices (radii increasing, > 0).
    hfun(X, Y) -> heights. The outer ring gets a skirt down to min(z, 0) - skirt. Faces wind CCW seen from above."""
    radii = np.asarray(radii, np.float64)
    a = np.linspace(0, 2 * np.pi, nseg, endpoint=False) + np.radians(rot)
    R, A = np.meshgrid(radii, a, indexing='ij')          # [ring, seg]
    X, Y = R * np.cos(A), R * np.sin(A)
    Z = hfun(X, Y)
    z0 = float(hfun(np.zeros((1, 1)), np.zeros((1, 1)))[0, 0])
    v = [np.array([[0.0, 0.0, z0]]), np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)]
    f = []
    nr = len(radii)
    j = np.arange(nseg)
    jn = (j + 1) % nseg
    f.append(np.stack([np.zeros(nseg, np.int64), 1 + j, 1 + jn], 1))
    for k in range(nr - 1):
        b0, b1 = 1 + k * nseg, 1 + (k + 1) * nseg
        alt = (j + k) % 2 == 0
        q1 = np.where(alt[:, None], np.stack([b0 + j, b1 + j, b1 + jn], 1), np.stack([b0 + j, b1 + j, b0 + jn], 1))
        q2 = np.where(alt[:, None], np.stack([b0 + j, b1 + jn, b0 + jn], 1), np.stack([b0 + jn, b1 + j, b1 + jn], 1))
        f += [q1, q2]
    v = np.vstack(v)
    f = np.vstack(f)
    if skirt:
        outer = 1 + (nr - 1) * nseg + j
        low = v[outer].copy()
        low[:, 2] = np.minimum(low[:, 2], 0.0) - skirt
        base = len(v)
        v = np.vstack([v, low])
        f = np.vstack([f, np.stack([outer, base + j, base + jn], 1), np.stack([outer, base + jn, outer[jn]], 1)])
    m = mk.Mesh(v, f)
    # make sure the winding is CCW from above for the top faces
    fn = m.face_normals()
    if np.mean(fn[:len(f) - (2 * nseg if skirt else 0), 2]) < 0:
        m.f = m.f[:, ::-1].copy()
    return m.smooth_normals()


def graded_radii(stops):
    """Concatenate linspaces: stops = [(r0, r1, n), ...] -> increasing radii without duplicates."""
    out = []
    for r0, r1, n in stops:
        seg = np.linspace(r0, r1, n + 1)
        out.extend(seg[1:] if out else seg)
    out = np.array(out)
    return out[out > 0]


def sheet(n, size, z=2.5, keep=None, cx=0.0, cy=0.0, sy=None):
    """Flat n x n grid of size x size (or size x sy) at height z (z may be a function of (X, Y)) with top-down planar
    uvs over its own extent; keep(x, y) -> bool drops the triangles whose centroid is not kept."""
    sy = size if sy is None else sy
    X, Y = mk.field(n, n, size, sy, cx, cy)
    Z = z(X, Y) if callable(z) else np.full(X.shape, float(z))
    m = mk.heightfield(Z, size, sy, cx, cy, skirt=0, uv=True)
    if keep is not None:
        c = m.v[m.f].mean(1)
        ok = keep(c[:, 0], c[:, 1])
        m.f = m.f[ok]
        used = np.unique(m.f)
        remap = -np.ones(len(m.v), np.int64)
        remap[used] = np.arange(len(used))
        m = mk.Mesh(m.v[used], remap[m.f], m.uv[used], None)
    m = m.smooth_normals()
    m.n[:] = (0, 0, 1)
    return m


def drop_sunk(m, z=-3.9):
    """Remove the triangles lying entirely at or below z (ground sunk under the terrain: never seen, and it wastes
    atlas space); the triangles diving from the landmark into the terrain stay, so no gap opens."""
    keep = ~(m.v[m.f][:, :, 2] <= z).all(1)
    f = m.f[keep]
    used = np.unique(f)
    remap = -np.ones(len(m.v), np.int64)
    remap[used] = np.arange(len(used))
    out = mk.Mesh(m.v[used], remap[f], None if m.uv is None else m.uv[used], None if m.n is None else m.n[used],
                  None if m.c is None else m.c[used])
    for k in ('texel_density', 'charts'):
        if hasattr(m, k):
            setattr(out, k, getattr(m, k))
    return out


def slope_rim_ragged(m, r0, amp=6.0, depth=-34.0, power=1.6, seed=5):
    """The rough-ground rule (2026-11-13): like meshkit.slope_rim, but the radius where the slope starts wanders
    by +-amp around the circle (an irregular outline), and the outermost ring's vertical skirt is removed first (after
    the slope it would collapse into degenerate triangles; the slope itself now dives below the ground). Every vertex
    beyond the wandering radius is pulled down towards `depth`, reaching it at the mesh's outer radius; nothing is
    ever raised; normals of moved vertices are recomputed, uvs kept."""
    r = np.hypot(m.v[:, 0], m.v[:, 1])
    rmax = float(r.max())
    rim = r >= rmax - 1e-3
    m.f = m.f[~rim[m.f].all(1)]
    used = np.unique(m.f)
    remap = -np.ones(len(m.v), np.int64)
    remap[used] = np.arange(len(used))
    out = mk.Mesh(m.v[used], remap[m.f], None if m.uv is None else m.uv[used], None if m.n is None else m.n[used],
                  None if m.c is None else m.c[used])
    v = out.v.copy()
    r = np.hypot(v[:, 0], v[:, 1])
    a = np.arctan2(v[:, 1], v[:, 0])
    ra = (r0(a) if callable(r0) else r0) + amp * 2 * (tk.fbm(tk.p3(np.cos(a) * 2.5, np.sin(a) * 2.5), 1.0, 3, seed) - 0.5)
    t = np.clip((r - ra) / np.maximum(rmax - ra, 1e-6), 0, 1) ** power
    z = v[:, 2]
    v[:, 2] = np.minimum(z, z + (depth - z) * t)
    out.v = v
    if out.n is not None:
        old = out.n.copy()
        out.smooth_normals()
        out.n[t <= 0] = old[t <= 0]
    return out


def tex_xy(N, size, sy=None, cx=0.0, cy=0.0):
    """Model-space (X, Y) of every texel centre of an N x N texture laid over a sheet of size x sy (planar uv: row 0 =
    north edge, column 0 = west edge)."""
    sy = size if sy is None else sy
    j = (np.arange(N) + 0.5) / N
    X = cx - size / 2 + j[None, :] * size
    Y = cy + sy / 2 - j[:, None] * sy
    return np.broadcast_to(X, (N, N)).copy(), np.broadcast_to(Y, (N, N)).copy()


def planar(m, size=176.0):
    """Top-down planar uvs over a size x size square centred on the origin."""
    return mk.planar_uv(m, extent=(-size / 2, size / 2, -size / 2, size / 2))


def rgba(col, alpha):
    return np.concatenate([np.clip(col, 0, 1), np.clip(alpha, 0, 1)[..., None]], -1)


# ================================================================================================ texture helpers
def P3(X, Y, Z=0.0):
    return tk.p3(X, Y, Z)


def fbm2(X, Y, scale, octaves=3, seed=0):
    return tk.fbm(tk.p3(X, Y), scale, octaves, seed).reshape(np.shape(X))


def craterlets(P, n=60, rmin=1.5, rmax=6.0, extent=88.0, seed=0, avoid=None):
    """Small bowl craters painted on the ground: returns (shade, rim) per point - shade < 0 in the bowl (darker,
    more so on the sun side's far wall) and rim > 0 on the raised lip. avoid(x, y) -> bool skips centres."""
    rng = np.random.default_rng(seed)
    shade = np.zeros(len(P))
    rim = np.zeros(len(P))
    sun = np.array([0.567, -0.434])
    sun /= np.linalg.norm(sun)
    k = 0
    while k < n:
        x, y = rng.uniform(-extent, extent, 2)
        r = rmin * (rmax / rmin) ** (rng.random() ** 2.2)
        if avoid is not None and avoid(x, y):
            continue
        k += 1
        dx, dy = P[:, 0] - x, P[:, 1] - y
        d = np.hypot(dx, dy) / r
        inside = d < 1.0
        # the wall nearest the sun is in shadow, the far one lit
        side = (dx * sun[0] + dy * sun[1]) / (r + 1e-9)
        shade += np.where(inside, -(0.5 + 0.5 * side) * (1 - d ** 4) * 0.9 - 0.15, 0)
        rim += np.exp(-((d - 1.08) / 0.12) ** 2) * 0.6
    return np.clip(shade, -1, 0), np.clip(rim, 0, 1)


# ================================================================================================ outputs
def extra_previews(name, terrains, refs=('everest', 'uluru')):
    """All the body's terrains in one contact sheet: out/<name>/<name>_terrains.png."""
    d = os.path.join(OUT, name)
    nif = os.path.join(d, name + '.nif')
    p = preview.contact_sheet([(nif, 1.0)], os.path.join(d, '%s_terrains.png' % name), list(terrains), refs)
    print('preview', p)
    return p


def notes(name, exaggerated, compromised, game_only):
    p = os.path.join(OUT, name, 'notes.txt')
    open(p, 'w', encoding='utf-8').write('Exaggerated: %s\nCompromised: %s\nOnly the game can tell: %s\n' % (
        exaggerated, compromised, game_only))
    return p


def button(name, terrain, pitch=58.0, frame=1.0, target_z=None, contrast=1.15, yaw=0.0):
    """Replace the kit's button with a steeper, tighter view (a crater or a pattern reads from above, not from the
    side). Same format as landmark.button: 64 x 64 A8R8G8B8 .dds + .png. Appends a line to report.txt."""
    from PIL import Image
    sys.path.insert(0, os.path.join(os.path.dirname(ART3D), 'art'))
    import ddsio
    d = os.path.join(OUT, name)
    m = preview.Model(os.path.join(d, name + '.nif'), 1.0)
    allv = np.vstack([s['v'] for s in m.shapes])
    lo, hi = allv.min(0), allv.max(0)
    span = max(hi[0] - lo[0], hi[1] - lo[1]) * frame
    tz = hi[2] * 0.35 if target_z is None else target_z
    cam = preview.oblique(target=((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, tz), dist=span * 1.6, pitch=pitch, yaw=yaw,
                          W=512, H=512, fov=34)
    img = preview.render([m], cam, terrain, grid=False)
    img = np.clip((img - img.mean()) * contrast + img.mean(), 0, 1)
    im = Image.fromarray(np.round(img * 255).astype(np.uint8), 'RGB').resize((64, 64), Image.LANCZOS).convert('RGBA')
    ddsio.save_a8r8g8b8(im, os.path.join(d, name + '_button.dds'))
    im.save(os.path.join(d, name + '_button.png'))
    rp = os.path.join(d, 'report.txt')
    if os.path.exists(rp):
        open(rp, 'a', encoding='utf-8').write('button replaced by _m4_common.button (pitch %.0f, frame %.2f): %s_button.dds (64x64 A8R8G8B8)\n' % (pitch, frame, name))
    return os.path.join(d, name + '_button.png')


def game_zoom_tile(name, terrain, W=300, H=230, ss=2):
    """The game-zoom view (plot about 120 px wide) of a finished landmark, cropped around its plot."""
    nif = os.path.join(OUT, name, name + '.nif')
    m = preview.Model(nif, 1.0)
    dist = 1700.0
    for _ in range(3):
        cam = preview.oblique(target=(0, 0, 0), dist=dist, pitch=50, W=640 * ss, H=420 * ss, fov=40)
        pr = cam.project(np.array([[-preview.PLOT / 2, 0, 0], [preview.PLOT / 2, 0, 0]]))
        width = abs(pr[0][1] - pr[0][0]) / ss
        dist *= width / 120.0
    img = preview.render([m], cam, terrain)
    img = preview._downsample(img, ss)
    h, w = img.shape[:2]
    cy, cx = h // 2 - 10, w // 2
    crop = img[max(cy - H // 2, 0):cy + H // 2, max(cx - W // 2, 0):cx + W // 2]
    return preview._to_im(crop)
