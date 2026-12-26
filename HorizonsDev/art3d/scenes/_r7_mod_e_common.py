# -*- coding: utf-8 -*-
"""Private helpers of round-7 modeller E (sea resources: hz_bn_oysters, hz_bn_red_coral, hz_bn_sturgeon).

Nothing here belongs to the kit. Material tags as vertex colours (tag id in C[:, 0], two free channels for the
shader), surf / ripple decal textures, decal meshes, a frame-following tube for bodies, and the review pictures
(game-zoom strip next to the live murex, terrain sheet on every sea terrain the resources use).
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ART3D = os.path.dirname(HERE)
sys.path.insert(0, ART3D)
sys.path.insert(0, HERE)
import meshkit as mk  # noqa: E402
import preview  # noqa: E402
import texkit as tk  # noqa: E402

PLOT = 180.0
PROBE_MODELS = os.path.join(os.path.dirname(ART3D), 'content', 'r7', 'bonus_probe', 'models')
MUREX = os.path.join(PROBE_MODELS, 'art__terrain__resources__murex', 'murex.nif')      # live static sea resource, fScale 1.2
SEA_TERRAINS = ['coast', 'coast_tropical', 'coast_polar', 'lake_shore']


# ================================================================================================ tags
def tag(m, k, a=0.0, b=0.0):
    """Material tag k (0..20) in the red channel, two shader channels a, b (0..1)."""
    m.colors((k / 20.0, a, b, 1.0))
    return m


def tid(C):
    return np.round(C[:, 0] * 20.0).astype(int)


# ================================================================================================ geometry
def sweep(P, U, rx, ry, seg=8, cap0=True, cap1=True, ridge=None):
    """A tube along the points P (K,3) with an elliptical section: half-axis ry along the 'up' vectors U (K,3)
    (made perpendicular to the path), rx sideways. ridge(theta) -> radius factor per section angle (scute keels).
    Vertex colour channels: G = t along the path (0..1), B = 0.5 + 0.5 * cos(theta) (1 = top / dorsal, 0 = belly).
    Ends closed with a point (cap) when the radius there is > 0. Returns a smooth-shaded mesh, outward winding."""
    P = np.asarray(P, np.float64)
    K = len(P)
    rx = np.broadcast_to(np.asarray(rx, np.float64), (K,))
    ry = np.broadcast_to(np.asarray(ry, np.float64), (K,))
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    U = np.asarray(U, np.float64)
    U = U - (U * T).sum(1, keepdims=True) * T
    U /= np.linalg.norm(U, axis=1, keepdims=True)
    L = np.cross(T, U)
    th = 2 * np.pi * np.arange(seg) / seg                    # theta 0 = up (dorsal)
    fac = np.ones(seg) if ridge is None else np.asarray([ridge(a) for a in th])
    rows, cols = [], []
    seglen = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    tt = seglen / max(seglen[-1], 1e-9)
    for k in range(K):
        off = (np.outer(np.cos(th) * ry[k] * fac, U[k]) + np.outer(np.sin(th) * rx[k] * fac, L[k]))
        rows.append(P[k] + off)
        cols.append(np.stack([np.zeros(seg), np.full(seg, tt[k]), 0.5 + 0.5 * np.cos(th), np.ones(seg)], 1))
    v = np.vstack(rows)
    c = np.vstack(cols)
    f = []
    for k in range(K - 1):
        for j in range(seg):
            a, b = k * seg + j, k * seg + (j + 1) % seg
            f += [(a, b, b + seg), (a, b + seg, a + seg)]
    extra_v, extra_c = [], []
    if cap0:
        i0 = len(v) + len(extra_v)
        extra_v.append(P[0] - T[0] * 0.01)
        extra_c.append([0, 0, 0.5, 1])
        for j in range(seg):
            f.append((j, i0, (j + 1) % seg))
    if cap1:
        i1 = len(v) + len(extra_v)
        extra_v.append(P[-1] + T[-1] * 0.01)
        extra_c.append([0, 1, 0.5, 1])
        base = (K - 1) * seg
        for j in range(seg):
            f.append((base + j, base + (j + 1) % seg, i1))
    if extra_v:
        v = np.vstack([v, extra_v])
        c = np.vstack([c, extra_c])
    m = mk.Mesh(v, f, c=c)
    fn = m.face_normals()
    cen = v[m.f].mean(1)
    near = np.argmin(((cen[:, None, :] - P[None, :, :]) ** 2).sum(2), axis=1)
    if (np.einsum('ij,ij->i', fn, cen - P[near]) < 0).mean() > 0.5:
        m.f = m.f[:, ::-1].copy()
    return m.smooth_normals()


def frame_to(m, origin, T, U):
    """Place a mesh modelled in a local frame (x = along T, z = along U, y = T x U ... left) at origin."""
    T = np.asarray(T, np.float64); T = T / np.linalg.norm(T)
    U = np.asarray(U, np.float64); U = U - (U @ T) * T; U = U / np.linalg.norm(U)
    L = np.cross(U, T)                                       # right-handed: x = T, y = L, z = U
    R = np.stack([T, L, U], 1)
    m._rot(R)
    m.translate(*origin)
    return m


def fin(points2d, thick=0.8):
    """A thin fin plate in the local x-z plane (points (x, z)), thickness along y, both faces closed."""
    p = np.asarray(points2d, np.float64)
    m = mk.extrude(p, -thick / 2, thick / 2)                  # extrude works in x-y with z the thickness
    m.v = m.v[:, [0, 2, 1]].copy()                           # (x, y, z) -> (x, z_thick, y): plate in x-z
    m.v[:, 1] *= -1
    if m.n is not None:
        m.n = m.n[:, [0, 2, 1]].copy()
        m.n[:, 1] *= -1
    mk.orient_outward(m)
    return m.crease_normals(40.0)


def decal(r0, r1, z, seg=24, sx=1.0, sy=1.0, rot=0.0, x=0.0, y=0.0, wob=0.0, seed=0):
    """A flat ring (r0 > 0) or disc (r0 = 0) decal whose planar uv spans -r1..r1 (texture centre = decal centre),
    then stretched (sx, sy), turned and moved; wob makes the outline irregular (uv kept)."""
    m = mk.ring(r0, r1, seg=seg, z=z) if r0 > 0 else mk.disc(r1, seg=seg, z=z)
    if wob:
        rng = np.random.default_rng(seed)
        ph = rng.uniform(0, 2 * np.pi, 3)
        a = np.arctan2(m.v[:, 1], m.v[:, 0])
        w = 1 + wob * (0.5 * np.sin(2 * a + ph[0]) + 0.3 * np.sin(3 * a + ph[1]) + 0.2 * np.sin(5 * a + ph[2]))
        m.v[:, 0] *= w
        m.v[:, 1] *= w
    m.v[:, 0] *= sx
    m.v[:, 1] *= sy
    m.rotate_z(rot)
    m.translate(x, y, 0)
    m.n = np.tile([0.0, 0.0, 1.0], (m.nvert, 1))
    return m


# ================================================================================================ textures
def surf_texture(size=256, seed=0, inner=0.0, colour='#f4f7f7', density=1.0):
    """Surf round something at the centre: dense white near radius `inner` (fraction of the texture's radius),
    broken streaks outward, alpha 0 at the rim."""
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5) / size
    r = np.hypot(xx - 0.5, yy - 0.5) * 2
    ang = np.arctan2(yy - 0.5, xx - 0.5)
    streak = tk.fbm(tk.p3(r * 8, np.cos(ang) * 3, np.sin(ang) * 3), 1.0, 3, 9 + seed).reshape(xx.shape)
    n = tk.fbm(tk.p3(xx * 14, yy * 14), 1.0, 4, 3 + seed).reshape(xx.shape)
    core = tk.smoothstep(inner - 0.12, inner + 0.05, r) if inner > 0 else np.ones_like(r)
    a = tk.smoothstep(1.0, 0.45, r) * (0.45 + 0.55 * tk.smoothstep(0.35, 0.7, streak + 0.35 * (1 - r))) * core
    img = np.zeros((size, size, 4))
    img[..., :3] = tk.C(colour) * (0.9 + 0.1 * n)[..., None]
    img[..., 3] = np.clip(a * 0.95 * density, 0, 1)
    return img


def ripple_texture(size=256, rings=(0.32, 0.5, 0.68, 0.86), width=0.035, core=0.22, seed=0):
    """Concentric ripple rings (white, fading outward) round a splash core of foam."""
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5) / size
    r = np.hypot(xx - 0.5, yy - 0.5) * 2
    ang = np.arctan2(yy - 0.5, xx - 0.5)
    n = tk.fbm(tk.p3(xx * 10, yy * 10), 1.0, 3, 21 + seed).reshape(xx.shape)
    br = tk.fbm(tk.p3(np.cos(ang) * 4, np.sin(ang) * 4, r * 2), 1.0, 3, 31 + seed).reshape(xx.shape)
    a = np.zeros_like(r)
    for k, rr in enumerate(rings):
        d = np.abs(r + 0.03 * (n - 0.5) - rr)
        a = np.maximum(a, tk.smoothstep(width, 0.0, d) * (0.85 - 0.5 * k / len(rings)) * (0.55 + 0.45 * tk.smoothstep(0.3, 0.6, br)))
    if core > 0:
        splash = tk.smoothstep(core, core * 0.4, r + 0.1 * (n - 0.5)) * (0.7 + 0.3 * n)
    else:
        splash = np.zeros_like(r)
    a = np.maximum(a, splash)
    a *= tk.smoothstep(1.0, 0.9, r)
    img = np.zeros((size, size, 4))
    img[..., :3] = tk.C('#f2f6f8') * (0.92 + 0.08 * n)[..., None]
    img[..., 3] = np.clip(a, 0, 1)
    return img


def atlas(textures, cells):
    """Pack square RGBA images side by side into one texture: cells = grid size (2 -> 2 x 2). Returns the image and
    the uv rectangles (u0, v0, u1, v1) per input, in order."""
    s = textures[0].shape[0]
    out = np.zeros((s * cells, s * cells, 4))
    rects = []
    for i, t in enumerate(textures):
        cx, cy = i % cells, i // cells
        out[cy * s:(cy + 1) * s, cx * s:(cx + 1) * s] = t
        rects.append((cx / cells, cy / cells, (cx + 1) / cells, (cy + 1) / cells))
    return out, rects


def to_rect(m, rect, inset=0.01):
    """Squeeze a decal's 0..1 uv into one atlas cell."""
    u0, v0, u1, v1 = rect
    du, dv = (u1 - u0) * inset, (v1 - v0) * inset
    m.uv = np.stack([u0 + du + m.uv[:, 0] * (u1 - u0 - 2 * du), v0 + dv + m.uv[:, 1] * (v1 - v0 - 2 * dv)], 1)
    return m


# ================================================================================================ review pictures
def zoom_strip(nifs, out_png, terrains=None, with_murex=True, crop=210):
    """One row per terrain: the game-zoom view (plot about 120 px) of each model, cropped round the plot, with the
    live murex (fScale 1.2) as the last column for scale and brightness."""
    terrains = terrains or SEA_TERRAINS
    items = [(n, 1.0, os.path.basename(n)) for n in nifs]
    if with_murex:
        items.append((MUREX, 1.2, 'live murex (x1.2)'))
    cam = _game_cam(2)
    W = crop * len(items) + 8 * (len(items) + 1)
    H = 20 + len(terrains) * (crop + 22)
    im = Image.new('RGB', (W, H), (30, 32, 36))
    dr = ImageDraw.Draw(im)
    dr.text((8, 4), 'game zoom (plot about 120 px), crop %d px' % crop, fill=(230, 230, 230))
    y = 20
    for t in terrains:
        dr.text((8, y), t, fill=(200, 200, 200))
        y += 14
        for i, (nif, sc, lab) in enumerate(items):
            m = preview.Model(nif, sc)
            img = preview._to_im(preview._downsample(preview.render([m], cam, t), 2))
            cx, cy = img.width // 2, img.height // 2
            tile = img.crop((cx - crop // 2, cy - crop // 2 - 10, cx + crop // 2, cy + crop // 2 - 10))
            im.paste(tile, (8 + i * (crop + 8), y))
            dr.text((12 + i * (crop + 8), y + crop - 14), lab[:30], fill=(255, 255, 255))
        y += crop + 8
    im.save(out_png)
    return out_png


def _game_cam(ss, W=640, H=420):
    dist = 1700.0
    for _ in range(3):
        cam = preview.oblique(target=(0, 0, 0), dist=dist, pitch=50, W=W * ss, H=H * ss, fov=40)
        pr = cam.project(np.array([[-PLOT / 2, 0, 0], [PLOT / 2, 0, 0]]))
        width = abs(pr[0][1] - pr[0][0]) / ss
        dist *= width / 120.0
    return cam


def close_up(nif, out_png, terrain='coast', yaw_list=(0, 120, 240), dist=190, pitch=35, size=420):
    """Oblique close-ups from several directions (the game camera only looks north, but the plot may be seen from
    any side when the map is scrolled; this is for checking the model itself)."""
    m = preview.Model(nif, 1.0)
    allv = np.vstack([s['v'] for s in m.shapes])
    c = (allv.min(0) + allv.max(0)) / 2
    tiles = []
    for yaw in yaw_list:
        mm = preview.Model(nif, 1.0)
        a = math.radians(yaw)
        Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        for s in mm.shapes:
            s['v'] = (s['v'] - [c[0], c[1], 0]) @ Rz.T
            if 'n' in s and s['n'] is not None:
                s['n'] = s['n'] @ Rz.T
        cam = preview.oblique(target=(0, 0, max(c[2], 2.0)), dist=dist, pitch=pitch, W=size * 2, H=size * 2, fov=36)
        tiles.append(preview._to_im(preview._downsample(preview.render([mm], cam, terrain), 2)))
    im = Image.new('RGB', (len(tiles) * (size + 6) + 6, size + 26), (30, 32, 36))
    dr = ImageDraw.Draw(im)
    for i, t in enumerate(tiles):
        im.paste(t, (6 + i * (size + 6), 20))
        dr.text((8 + i * (size + 6), 4), 'model turned %d deg, %s' % (yaw_list[i], terrain), fill=(220, 220, 220))
    im.save(out_png)
    return out_png
