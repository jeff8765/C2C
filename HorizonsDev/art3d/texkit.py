# -*- coding: utf-8 -*-
"""texkit - bake and save textures for landmark models.

Saving (DDS exactly like the mipmapped textures of the existing natural wonders: header flags 0xA1007, caps 0x401008,
full mip chain down to 1x1):
    texkit.save(img, 'out/x/hz_x.dds', fmt='auto')   # img: (H,W,3|4) float 0..1 or uint8; also writes hz_x.png
        fmt 'dxt1' opaque (8 bytes / 4x4 block), 'dxt3' sharp 4-bit alpha, 'dxt5' smooth interpolated alpha,
        'auto' = dxt1 when the alpha channel is all 255, else dxt5.
    texkit.load_dds(path, level=0) -> (H,W,4) uint8          vectorised decoder for DXT1/3/5 and 24/32-bit RGB
    texkit.verify_dds(path, master=None)                     header, every mip level's size, decode, PSNR vs master

Baking colour onto a mesh with non-overlapping UVs (see meshkit.box_unwrap / planar_uv):
    img = texkit.bake(mesh, 512, shader)     shader(S) -> (K,3) or (K,4) colours, S = dict(P=(K,3) positions,
                                             N=(K,3) unit normals, uv=(K,2), face=(K,) triangle index, and
                                             C=(K,4) interpolated vertex colours when the mesh has them - handy as
                                             material tags; set mesh.c = None before export unless wanted in game)
Shading helpers (all vectorised over K points): noise3, fbm, ridged, ramp, bands, smoothstep, mix,
HeightProbe (top-down height grid of a mesh: ao(), shadow(), height()), snow(), water_tint(), radial_alpha().

Colour conventions: textures are multiplied by the game's lighting (sun from the east-south-east, about 45 degrees
up, diffuse 0.95 + ambient 0.3 - see NIF_NOTES.md), so paint ALBEDO: do not bake strong sun shading into it.
Baked ambient occlusion (darkening in clefts and at the feet of walls) is fine and helps the shapes read.
"""
import os
import struct
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'art'))
import dxt as _dxt     # noqa: E402  the 2D painter's DXT1 colour-block encoder (HorizonsDev/art/dxt.py)
import ddsio as _ddsio  # noqa: E402  the painter's independent (slow, per-pixel) DDS decoder, used as a cross-check


# ================================================================================================ colour utils
def C(h):
    """'#rrggbb', (r,g,b) 0..255 or 0..1 -> float rgb array (same rules as the painter's paint.C)."""
    if isinstance(h, str):
        h = h.lstrip('#')
        return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], np.float64)
    a = np.array(h, np.float64)
    if a.max() > 1.0:
        a = a / 255.0
    return a


def mix(a, b, t):
    t = np.asarray(t, np.float64)
    if t.ndim == 1:
        t = t[:, None]
    return np.asarray(a, np.float64) * (1 - t) + np.asarray(b, np.float64) * t


def smoothstep(e0, e1, x):
    t = np.clip((np.asarray(x, np.float64) - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def ramp(t, stops):
    """Gradient: stops = [(pos, colour), ...] sorted by pos; t (K,) -> (K,3)."""
    t = np.asarray(t, np.float64)
    pos = np.array([s[0] for s in stops], np.float64)
    cols = np.array([C(s[1]) for s in stops])
    out = np.empty(t.shape + (3,))
    for k in range(3):
        out[..., k] = np.interp(t, pos, cols[:, k])
    return out


def bands(z, edges, colours, soft=0.0):
    """Strata: colour i between edges[i] and edges[i+1] (len(colours) == len(edges) + 1, below the first edge is
    colours[0]). soft > 0 blends over that width."""
    z = np.asarray(z, np.float64)
    cols = np.array([C(c) for c in colours])
    out = np.tile(cols[0], z.shape + (1,))
    for i, e in enumerate(edges):
        t = (z >= e).astype(np.float64) if soft <= 0 else smoothstep(e - soft / 2, e + soft / 2, z)
        out = mix(out, np.broadcast_to(cols[i + 1], out.shape), t)
    return out


# ================================================================================================ noise
def p3(X, Y, Z=0.0):
    """(K,3) points from coordinate arrays of any shape (e.g. meshkit.field grids) - for the noise functions.
    Reshape the result of a noise call back with .reshape(X.shape)."""
    X = np.asarray(X, np.float64)
    return np.stack([X.ravel(), np.broadcast_to(np.asarray(Y, np.float64), X.shape).ravel(),
                     np.broadcast_to(np.asarray(Z, np.float64), X.shape).ravel()], 1)


def _hash3(ix, iy, iz, seed):
    h = (ix.astype(np.int64) * 73856093) ^ (iy.astype(np.int64) * 19349663) ^ (iz.astype(np.int64) * 83492791) ^ (seed * 2654435761)
    h = (h ^ (h >> 13)) * 1274126177
    h = h ^ (h >> 16)
    return (h & 0xFFFFFF).astype(np.float64) / float(0xFFFFFF)


def noise3(P, scale=1.0, seed=0):
    """Smooth 3D value noise in 0..1; P (K,3) in model units, scale = features per unit (e.g. 1/20)."""
    p = np.asarray(P, np.float64) * scale
    i = np.floor(p)
    f = p - i
    u = f * f * (3 - 2 * f)
    i = i.astype(np.int64)
    out = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (u[:, 0] if dx else 1 - u[:, 0]) * (u[:, 1] if dy else 1 - u[:, 1]) * (u[:, 2] if dz else 1 - u[:, 2])
                out = out + w * _hash3(i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz, seed)
    return out


def fbm(P, scale=1.0, octaves=4, seed=0, gain=0.5, lacunarity=2.0):
    tot, amp, out = 0.0, 1.0, 0.0
    for o in range(octaves):
        out = out + amp * noise3(P, scale * lacunarity ** o, seed + 101 * o)
        tot += amp
        amp *= gain
    return out / tot


def ridged(P, scale=1.0, octaves=4, seed=0):
    tot, amp, out = 0.0, 1.0, 0.0
    for o in range(octaves):
        n = 1.0 - np.abs(2 * noise3(P, scale * 2 ** o, seed + 131 * o) - 1)
        out = out + amp * n * n
        tot += amp
        amp *= 0.5
    return out / tot


def noise2(shape, scale, seed=0, octaves=4):
    """fbm over an image grid (H,W): scale = features per pixel."""
    h, w = shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    P = np.stack([xx.ravel(), yy.ravel(), np.zeros(h * w)], 1)
    return fbm(P, scale, octaves, seed).reshape(h, w)


# ================================================================================================ baking
def bake(mesh, size, shader, ss=2, pad=8, background=(0.5, 0.5, 0.5, 1.0)):
    """Rasterise every triangle of mesh in UV space (v down: texel row 0 is v = 0) at size*ss, evaluate shader on all
    covered texel centres at once, box-filter down to size and bleed the colours `pad` texels into uncovered space so
    mipmaps and filtering do not pull the background into the seams. Returns (size,size,4) float image; the alpha
    channel is 1 where the shader gave no alpha. Also returns nothing else: coverage is in img[..., 3] only if the
    shader returns alpha; use bake_coverage() to get the UV coverage mask."""
    S = int(size * ss)
    v = np.asarray(mesh.v, np.float64)
    n = np.asarray(mesh.n, np.float64)
    uv = np.asarray(mesh.uv, np.float64)
    f = np.asarray(mesh.f, np.int64)
    rows, cols, bary, face = _raster_uv(uv, f, S)
    P = (v[f[face]] * bary[:, :, None]).sum(1)
    N = (n[f[face]] * bary[:, :, None]).sum(1)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    UV = (uv[f[face]] * bary[:, :, None]).sum(1)
    samples = dict(P=P, N=N, uv=UV, face=face)
    if getattr(mesh, 'c', None) is not None:      # vertex colours as material tags (strip them before export)
        samples['C'] = (np.asarray(mesh.c, np.float64)[f[face]] * bary[:, :, None]).sum(1)
    col = np.asarray(shader(samples), np.float64)
    if col.shape[1] == 3:
        col = np.concatenate([col, np.ones((len(col), 1))], 1)
    big = np.zeros((S, S, 4))
    cov = np.zeros((S, S))
    big[rows, cols] = col
    cov[rows, cols] = 1.0
    # premultiplied box filter by coverage
    k = ss
    acc = (big * cov[..., None]).reshape(size, k, size, k, 4).sum((1, 3))
    w = cov.reshape(size, k, size, k).sum((1, 3))
    img = np.zeros((size, size, 4))
    m = w > 0
    img[m] = acc[m] / w[m][:, None]
    img[~m] = background
    img = _bleed(img, m, pad)
    bake.coverage = m
    return np.clip(img, 0, 1)


def _raster_uv(uv, f, S):
    """All texel centres (row, col) inside each UV triangle, with barycentric weights and the triangle index."""
    R, Cc, B, F = [], [], [], []
    px = uv * S - 0.5          # texel centre (x + 0.5)/S == u  ->  x = u*S - 0.5
    for t in range(len(f)):
        a, b, c = px[f[t, 0]], px[f[t, 1]], px[f[t, 2]]
        x0 = int(np.floor(min(a[0], b[0], c[0]))); x1 = int(np.ceil(max(a[0], b[0], c[0])))
        y0 = int(np.floor(min(a[1], b[1], c[1]))); y1 = int(np.ceil(max(a[1], b[1], c[1])))
        x0, y0 = max(x0, 0), max(y0, 0)
        x1, y1 = min(x1, S - 1), min(y1, S - 1)
        if x1 < x0 or y1 < y0:
            continue
        yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
        xx = xx.ravel().astype(np.float64); yy = yy.ravel().astype(np.float64)
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-12:
            continue
        l0 = ((b[1] - c[1]) * (xx - c[0]) + (c[0] - b[0]) * (yy - c[1])) / den
        l1 = ((c[1] - a[1]) * (xx - c[0]) + (a[0] - c[0]) * (yy - c[1])) / den
        l2 = 1 - l0 - l1
        e = -0.5 / max(abs(den), 1.0) ** 0.5      # include texels whose centre is a hair outside (edge coverage)
        ins = (l0 >= e) & (l1 >= e) & (l2 >= e)
        if not ins.any():
            continue
        R.append(yy[ins].astype(np.int64)); Cc.append(xx[ins].astype(np.int64))
        bb = np.clip(np.stack([l0[ins], l1[ins], l2[ins]], 1), 0, 1)
        B.append(bb / bb.sum(1, keepdims=True)); F.append(np.full(int(ins.sum()), t))
    return np.concatenate(R), np.concatenate(Cc), np.concatenate(B), np.concatenate(F)


def _bleed(img, mask, n):
    img = img.copy()
    m = mask.copy()
    for _ in range(n):
        acc = np.zeros_like(img)
        cnt = np.zeros(m.shape)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            sm = np.roll(np.roll(m, dy, 0), dx, 1)
            si = np.roll(np.roll(img, dy, 0), dx, 1)
            acc += si * sm[..., None]
            cnt += sm
        grow = (~m) & (cnt > 0)
        if not grow.any():
            break
        img[grow] = acc[grow] / cnt[grow][:, None]
        m = m | grow
    return img


# ================================================================================================ AO and shadows
class HeightProbe(object):
    """Top-down height grid (max z) of a mesh over [x0,x1] x [y0,y1], for cheap ambient occlusion and sun shadows on
    landscape-like models (no overhangs). Cells without geometry read `ground` (default 0 = the terrain)."""

    def __init__(self, mesh, res=256, extent=None, ground=0.0):
        v = np.asarray(mesh.v, np.float64)
        f = np.asarray(mesh.f, np.int64)
        if extent is None:
            lo, hi = v[:, :2].min(0), v[:, :2].max(0)
            pad = 0.15 * (hi - lo).max()
            extent = (lo[0] - pad, hi[0] + pad, lo[1] - pad, hi[1] + pad)
        self.x0, self.x1, self.y0, self.y1 = extent
        self.res = res
        self.dx = (self.x1 - self.x0) / res
        self.dy = (self.y1 - self.y0) / res
        H = np.full((res, res), -np.inf)
        uv = np.stack([(v[:, 0] - self.x0) / (self.x1 - self.x0), (v[:, 1] - self.y0) / (self.y1 - self.y0)], 1)
        rows, cols, bary, face = _raster_uv(uv, f, res)
        z = (v[f[face], 2] * bary).sum(1)
        np.maximum.at(H, (rows, cols), z)
        H[~np.isfinite(H)] = ground
        self.H = np.maximum(H, ground)

    def height(self, x, y):
        """Bilinear height at model coordinates."""
        gx = np.clip((np.asarray(x) - self.x0) / self.dx - 0.5, 0, self.res - 1.001)
        gy = np.clip((np.asarray(y) - self.y0) / self.dy - 0.5, 0, self.res - 1.001)
        ix, iy = np.floor(gx).astype(int), np.floor(gy).astype(int)
        fx, fy = gx - ix, gy - iy
        H = self.H
        return (H[iy, ix] * (1 - fx) * (1 - fy) + H[iy, ix + 1] * fx * (1 - fy) + H[iy + 1, ix] * (1 - fx) * fy + H[iy + 1, ix + 1] * fx * fy)

    def ao(self, P, N, radius=40.0, dirs=12, steps=10, strength=1.0):
        """Horizon-based occlusion in 0..1 (1 = open sky). Points are lifted off their surface along the normal."""
        P = np.asarray(P, np.float64) + 1.5 * np.asarray(N, np.float64)
        occ = np.zeros(len(P))
        for k in range(dirs):
            a = 2 * np.pi * (k + 0.5) / dirs
            d = np.array([np.cos(a), np.sin(a)])
            best = np.zeros(len(P))
            for s in range(1, steps + 1):
                r = radius * (s / steps) ** 1.5
                h = self.height(P[:, 0] + d[0] * r, P[:, 1] + d[1] * r) - P[:, 2]
                best = np.maximum(best, np.arctan2(h, r))
            occ += np.sin(np.clip(best, 0, np.pi / 2))
        occ /= dirs
        # surfaces that face sideways see half the sky anyway; scale by how much of it the normal sees
        return np.clip(1.0 - strength * occ, 0, 1)

    def shadow(self, P, N, sun=(0.567, -0.434, 0.700), length=300.0, steps=24, soft=6.0):
        """Sun visibility 0..1 along the direction to the sun (default: the game's sun, see NIF_NOTES.md)."""
        s = np.asarray(sun, np.float64)
        s = s / np.linalg.norm(s)
        P = np.asarray(P, np.float64) + 1.5 * np.asarray(N, np.float64)
        vis = np.ones(len(P))
        for k in range(1, steps + 1):
            t = length * (k / steps) ** 1.3
            q = P + s * t
            h = self.height(q[:, 0], q[:, 1])
            vis = np.minimum(vis, np.clip((q[:, 2] - h) / soft + 1.0, 0, 1))
        lam = np.clip((np.asarray(N) @ s), 0, 1)
        return vis * (lam > 0)


# ================================================================================================ game light
GAME_SUN = np.array([0.567, -0.434, 0.700]) / np.linalg.norm([0.567, -0.434, 0.700])


def game_light(N):
    """What the game's fixed-function light multiplies a texel by on a surface with normal N (material ambient =
    diffuse = 1, no emissive): ambient 0.3 + sun 0.95 x max(0, N.L) (NIF_NOTES section 5). From M4's _m4_common."""
    return 0.3 + 0.95 * np.clip(np.asarray(N, np.float64) @ GAME_SUN, 0, 1)


def flat_look(rgb, N, strength=1.0):
    """Texture colour that RENDERS as `rgb` under the game's light on a surface with normal N (from M4's _m4_common).
    The terrain is not sun-lit, so a model surface painted with the terrain's colour reads lighter or darker than the
    ground; this divides the light out (per texel, capped so that no channel clips - the hue is kept), so a slope or a
    raised plateau painted with flat_look(terrain colour) melts into the ground. strength < 1 keeps some shading."""
    rgb = np.asarray(rgb, np.float64)
    if rgb.ndim == 1:
        rgb = np.tile(rgb, (len(N), 1))
    k = (1.0 / game_light(N)) ** strength
    k = np.minimum(k, 1.0 / np.maximum(rgb.max(1), 1e-3))
    return np.clip(rgb * k[:, None], 0, 1)


def terrain_rgb(name):
    """Mean colour (0..1) of a terrain as the previewer composes it (terrains.py) - what an edge must melt into."""
    import terrains
    return np.asarray(terrains.get(name)['mean'], np.float64) / 255.0


# ================================================================================================ effects
def snow(col, P, N, line, soft=8.0, slope_max=0.55, colour='#f4f6fa', noise_amp=6.0, seed=3):
    """Snow above z = line on surfaces flatter than slope_max (1 - N.z)."""
    z = P[:, 2] + noise_amp * (fbm(P, 1 / 15.0, 3, seed) - 0.5) * 2
    t = smoothstep(line - soft, line + soft, z) * smoothstep(slope_max + 0.1, slope_max - 0.1, 1 - N[:, 2])
    return mix(col, np.broadcast_to(C(colour), col.shape), t)


def water_tint(col, depth, shallow='#5fb3c4', deep='#123e66', max_depth=20.0):
    t = np.clip(np.asarray(depth) / max_depth, 0, 1)
    w = ramp(t, [(0, shallow), (1, deep)])
    return mix(col, w, smoothstep(0, 0.15, t))


def radial_alpha(xy, r0, r1, centre=(0.0, 0.0)):
    """1 inside r0, fading to 0 at r1 (soft alpha edge for decals); xy (K,2)."""
    r = np.sqrt(((np.asarray(xy) - np.asarray(centre)) ** 2).sum(1))
    return smoothstep(r1, r0, r)


# ================================================================================================ DDS
DDSD = 0x1 | 0x2 | 0x4 | 0x1000      # caps, height, width, pixelformat
DDSD_MIPMAPCOUNT, DDSD_LINEARSIZE = 0x20000, 0x80000


def _u8(img):
    a = np.asarray(img)
    if a.dtype != np.uint8:
        a = np.clip(np.round(np.asarray(a, np.float64) * 255.0), 0, 255).astype(np.uint8)
    if a.ndim == 2:
        a = np.stack([a] * 3, -1)
    if a.shape[2] == 3:
        a = np.concatenate([a, np.full(a.shape[:2] + (1,), 255, np.uint8)], 2)
    return a


def mip_chain(rgba):
    """Levels down to 1x1; alpha-weighted (premultiplied) 2x2 box filter so transparent texels do not darken edges."""
    levels = [rgba]
    cur = rgba.astype(np.float64) / 255.0
    while cur.shape[0] > 1 or cur.shape[1] > 1:
        h, w = cur.shape[:2]
        h2, w2 = max(h // 2, 1), max(w // 2, 1)
        c = cur.reshape(h2, h // h2, w2, w // w2, 4)
        a = c[..., 3:4]
        rgb = (c[..., :3] * a).sum((1, 3)) / np.maximum(a.sum((1, 3)), 1e-6)
        rgb = np.where(a.sum((1, 3)) > 1e-6, rgb, c[..., :3].mean((1, 3)))
        cur = np.concatenate([rgb, a.mean((1, 3))], -1)
        levels.append(np.clip(np.round(cur * 255), 0, 255).astype(np.uint8))
    return levels


def _pad4(a):
    h, w = a.shape[:2]
    H, W = max(4, (h + 3) // 4 * 4), max(4, (w + 3) // 4 * 4)
    if (H, W) == (h, w):
        return a
    return np.pad(a, ((0, H - h), (0, W - w), (0, 0)), mode='edge')


def _blocks(a):
    h, w = a.shape[:2]
    return a.reshape(h // 4, 4, w // 4, 4, -1).transpose(0, 2, 1, 3, 4).reshape(-1, 16, a.shape[2])


def _alpha_dxt3(alpha16):
    q = np.clip(np.round(alpha16.astype(np.float64) / 17.0), 0, 15).astype(np.uint64)
    shifts = (4 * np.arange(16, dtype=np.uint64))[None, :]
    return (q << shifts).sum(1).astype('<u8').tobytes()


def _alpha_dxt5(alpha16):
    a = alpha16.astype(np.int64)
    a0 = a.max(1)
    a1 = a.min(1)
    n = len(a)
    pal = np.zeros((n, 8))
    pal[:, 0] = a0
    pal[:, 1] = a1
    for i in range(1, 7):
        pal[:, i + 1] = ((7 - i) * a0 + i * a1) // 7
    idx = np.abs(a[:, :, None] - pal[:, None, :]).argmin(2).astype(np.uint64)
    flat = a0 == a1
    idx[flat] = 0
    shifts = (3 * np.arange(16, dtype=np.uint64))[None, :]
    bits = (idx << shifts).sum(1)
    out = np.zeros((n, 8), np.uint8)
    out[:, 0] = a0
    out[:, 1] = a1
    for k in range(6):
        out[:, 2 + k] = ((bits >> np.uint64(8 * k)) & np.uint64(0xFF)).astype(np.uint8)
    return out


def _encode_level(rgba, fmt):
    p = _pad4(rgba)
    colour = np.frombuffer(_dxt.encode_dxt1(np.ascontiguousarray(p[..., :3])), np.uint8).reshape(-1, 8)
    if fmt == 'dxt1':
        return colour.tobytes()
    al = _blocks(p[..., 3:4])[:, :, 0]
    if fmt == 'dxt3':
        ab = np.frombuffer(_alpha_dxt3(al), np.uint8).reshape(-1, 8)
    else:
        ab = _alpha_dxt5(al)
    return np.concatenate([ab, colour], 1).tobytes()


def save(img, path, fmt='auto', mips=True, png=True):
    """Write a .dds (and a .png master beside it unless png=False). Returns dict(path, fmt, w, h, mips, bytes)."""
    a = _u8(img)
    h, w = a.shape[:2]
    assert w & (w - 1) == 0 and h & (h - 1) == 0, 'texture sides must be powers of two (%dx%d)' % (w, h)
    if fmt == 'auto':
        fmt = 'dxt1' if a[..., 3].min() == 255 else 'dxt5'
    assert fmt in ('dxt1', 'dxt3', 'dxt5'), fmt
    levels = mip_chain(a) if mips else [a]
    body = b''.join(_encode_level(l, fmt) for l in levels)
    top = len(_encode_level(levels[0], fmt))
    flags = DDSD | DDSD_LINEARSIZE | (DDSD_MIPMAPCOUNT if mips else 0)
    caps = 0x401008 if mips else 0x1000
    hdr = b'DDS ' + struct.pack('<7I', 124, flags, h, w, top, 0, len(levels) if mips else 0) + b'\0' * 44
    hdr += struct.pack('<2I4s5I', 32, 0x4, fmt.upper().encode('ascii'), 0, 0, 0, 0, 0)
    hdr += struct.pack('<4I', caps, 0, 0, 0) + struct.pack('<I', 0)
    assert len(hdr) == 128
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, 'wb') as fh:
        fh.write(hdr + body)
    if png:
        Image.fromarray(a, 'RGBA').save(os.path.splitext(path)[0] + '.png')
    return dict(path=path, fmt=fmt, w=w, h=h, mips=len(levels), bytes=len(hdr) + len(body))


def _c565(c):
    c = c.astype(np.int64)
    return np.stack([((c >> 11) & 31) * 255 // 31, ((c >> 5) & 63) * 255 // 63, (c & 31) * 255 // 31], -1)


def _decode_blocks(raw, w, h, fmt):
    bw, bh = max(1, (w + 3) // 4), max(1, (h + 3) // 4)
    bs = 8 if fmt == 'DXT1' else 16
    b = np.frombuffer(raw, np.uint8, count=bw * bh * bs).reshape(-1, bs)
    cb = b[:, -8:]
    c0 = cb[:, 0].astype(np.int64) | (cb[:, 1].astype(np.int64) << 8)
    c1 = cb[:, 2].astype(np.int64) | (cb[:, 3].astype(np.int64) << 8)
    idx = cb[:, 4:8].copy().view('<u4')[:, 0].astype(np.int64)
    p0, p1 = _c565(c0), _c565(c1)
    four = (c0 > c1) | (fmt != 'DXT1')
    pal = np.zeros((len(b), 4, 4), np.int64)
    pal[:, 0, :3], pal[:, 1, :3] = p0, p1
    pal[:, 2, :3] = np.where(four[:, None], (2 * p0 + p1) // 3, (p0 + p1) // 2)
    pal[:, 3, :3] = np.where(four[:, None], (p0 + 2 * p1) // 3, 0)
    pal[:, :, 3] = 255
    pal[:, 3, 3] = np.where(four, 255, 0)
    k = (idx[:, None] >> (2 * np.arange(16))[None, :]) & 3
    px = np.take_along_axis(pal, k[:, :, None].repeat(4, 2), 1)          # (n,16,4)
    if fmt == 'DXT3':
        a = b[:, :8].copy().view('<u8')[:, 0]
        px[:, :, 3] = ((a[:, None] >> (4 * np.arange(16, dtype=np.uint64))[None, :]) & np.uint64(15)).astype(np.int64) * 17
    elif fmt == 'DXT5':
        a0, a1 = b[:, 0].astype(np.int64), b[:, 1].astype(np.int64)
        bits = np.zeros(len(b), np.uint64)
        for k2 in range(6):
            bits |= b[:, 2 + k2].astype(np.uint64) << np.uint64(8 * k2)
        apal = np.zeros((len(b), 8), np.int64)
        apal[:, 0], apal[:, 1] = a0, a1
        big = a0 > a1
        for i in range(1, 7):
            apal[:, i + 1] = np.where(big, ((7 - i) * a0 + i * a1) // 7, 0)
        for i in range(1, 5):
            apal[:, i + 1] = np.where(big, apal[:, i + 1], ((5 - i) * a0 + i * a1) // 5)
        apal[:, 6] = np.where(big, apal[:, 6], 0)
        apal[:, 7] = np.where(big, apal[:, 7], 255)
        ai = ((bits[:, None] >> (3 * np.arange(16, dtype=np.uint64))[None, :]) & np.uint64(7)).astype(np.int64)
        px[:, :, 3] = np.take_along_axis(apal, ai, 1)
    img = px.reshape(bh, bw, 4, 4, 4).transpose(0, 2, 1, 3, 4).reshape(bh * 4, bw * 4, 4)
    return img[:h, :w].astype(np.uint8), bw * bh * bs


def dds_header(raw):
    (size, flags, h, w, pitch, depth, mips) = struct.unpack_from('<7I', raw, 4)
    pf_flags, fourcc, bitcount, rm, gm, bm, am = struct.unpack_from('<I4s5I', raw, 80)
    caps = struct.unpack_from('<I', raw, 108)[0]
    fmt = fourcc.decode('latin1') if pf_flags & 4 else 'RGB%d' % bitcount
    return dict(flags=flags, w=w, h=h, pitch=pitch, mips=mips, fmt=fmt, pf_flags=pf_flags, caps=caps,
                masks=(rm, gm, bm, am), bitcount=bitcount)


def load_dds(path, level=0, all_levels=False):
    raw = open(path, 'rb').read()
    assert raw[:4] == b'DDS ', path
    hd = dds_header(raw)
    w, h, fmt = hd['w'], hd['h'], hd['fmt']
    off = 128
    n = max(hd['mips'], 1)
    out = []
    for lv in range(n):
        lw, lh = max(w >> lv, 1), max(h >> lv, 1)
        if fmt in ('DXT1', 'DXT3', 'DXT5'):
            img, used = _decode_blocks(raw[off:], lw, lh, fmt)
        else:
            nb = hd['bitcount'] // 8
            used = lw * lh * nb
            px = np.frombuffer(raw, np.uint8, count=used, offset=off).reshape(lh, lw, nb)
            img = np.full((lh, lw, 4), 255, np.uint8)
            img[..., 0], img[..., 1], img[..., 2] = px[..., 2], px[..., 1], px[..., 0]
            if nb == 4 and hd['pf_flags'] & 1:
                img[..., 3] = px[..., 3]
        out.append(img)
        off += used
        if not all_levels and lv == level:
            return img
    if all_levels:
        return out, off, len(raw), hd
    return out[-1]


def verify_dds(path, master=None, min_rgb=30.0):
    """Check a .dds written by save(): header fields, mip count and total size, every level decodes; the top level
    agrees with the painter's own decoder (art/ddsio.py, written independently); PSNR against the .png master."""
    levels, used, total, hd = load_dds(path, all_levels=True)
    problems = []
    if used != total:
        problems.append('file is %d bytes, levels use %d' % (total, used))
    w, h = hd['w'], hd['h']
    if hd['mips'] > 1:
        want = int(np.log2(max(w, h))) + 1
        if hd['mips'] != want:
            problems.append('mip count %d, full chain is %d' % (hd['mips'], want))
        if hd['flags'] != 0xA1007 or hd['caps'] != 0x401008:
            problems.append('header flags %x caps %x (existing mipmapped textures use a1007 / 401008)' % (hd['flags'], hd['caps']))
    ref, _ = _ddsio.load(path)
    ref = np.asarray(ref.convert('RGBA'))
    if not np.array_equal(ref, levels[0]):
        diff = np.abs(ref.astype(int) - levels[0].astype(int)).max()
        if diff > 2:     # the two decoders round the 2/3 interpolation the same way; allow 1-2 levels of slack
            problems.append('top level decodes differently with art/ddsio.py (max diff %d)' % diff)
    rep = dict(path=path, fmt=hd['fmt'], w=w, h=h, mips=len(levels), bytes=total)
    mp = master if master is not None else os.path.splitext(path)[0] + '.png'
    if isinstance(mp, str) and os.path.exists(mp):
        m = np.asarray(Image.open(mp).convert('RGBA')).astype(np.float64)
        d = levels[0].astype(np.float64)
        mse = ((m[..., :3] - d[..., :3]) ** 2).mean()
        rep['psnr_rgb'] = 99.0 if mse == 0 else 10 * np.log10(255.0 ** 2 / mse)
        msea = ((m[..., 3] - d[..., 3]) ** 2).mean()
        rep['psnr_alpha'] = 99.0 if msea == 0 else 10 * np.log10(255.0 ** 2 / msea)
        if rep['psnr_rgb'] < min_rgb:
            problems.append('colour PSNR vs master only %.1f dB' % rep['psnr_rgb'])
    if problems:
        raise AssertionError('%s: %s' % (path, '; '.join(problems)))
    return rep


def selftest():
    import tempfile
    d = tempfile.mkdtemp()
    rng = np.random.default_rng(1)
    yy, xx = np.mgrid[0:256, 0:256] / 255.0
    img = np.stack([xx, yy, 0.5 + 0.3 * np.sin(xx * 9), 0.5 + 0.5 * np.cos(yy * 7) * np.sin(xx * 5)], -1)
    img[..., :3] += rng.normal(0, 0.03, img[..., :3].shape)
    ok = True
    for fmt in ('dxt1', 'dxt3', 'dxt5'):
        p = os.path.join(d, 't_%s.dds' % fmt)
        im = img.copy()
        if fmt == 'dxt1':
            im[..., 3] = 1
        r = save(im, p, fmt)
        v = verify_dds(p)
        print('%s: %d bytes, %d mip levels, colour PSNR %.1f dB, alpha PSNR %.1f dB' % (fmt.upper(), r['bytes'], v['mips'], v['psnr_rgb'], v['psnr_alpha']))
    print('TEXKIT SELFTEST %s' % ('PASSED' if ok else 'FAILED'))
    return ok


if __name__ == '__main__':
    if len(sys.argv) == 2 and sys.argv[1] == 'selftest':
        sys.exit(0 if selftest() else 1)
    elif len(sys.argv) == 3 and sys.argv[1] == 'verify':
        print(verify_dds(sys.argv[2]))
    else:
        print(__doc__)
