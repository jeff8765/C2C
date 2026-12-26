# -*- coding: utf-8 -*-
"""Private helpers of modeller M3 (round 6 "Atlas"): limbs and trees, multi-terrain preview sheets, the contact sheet.

Nothing here belongs to the kit; if something proves generally useful, it is proposed to the kit owner (r6-3d).
STABLE API (the README points other modellers here; may move into meshkit under the same names): limb, tube,
dead_tree, stack, shelf, junk - do not change their signatures or defaults.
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


# ================================================================================================ geometry
def limb(p0, p1, r0, r1, seg=5, cap_top=True, cap_bottom=False):
    """Frustum between two 3D points (a trunk segment, a branch): radius r0 at p0, r1 at p1."""
    p0, p1 = np.asarray(p0, np.float64), np.asarray(p1, np.float64)
    d = p1 - p0
    L = np.linalg.norm(d)
    m = mk.cylinder(r0, L, seg=seg, r_top=r1, caps=False, smooth=True)
    parts = [m]
    if cap_top and r1 > 0:
        parts.append(mk.disc(r1, seg, L))
    if cap_bottom and r0 > 0:
        parts.append(mk.disc(r0, seg, 0).flip())
    m = mk.merge(parts)
    z = d / L
    a = np.array([0.0, 0.0, 1.0])
    v = np.cross(a, z)
    s, c = np.linalg.norm(v), float(a @ z)
    if s < 1e-9:
        R = np.eye(3) if c > 0 else np.diag([1.0, -1.0, -1.0])
    else:
        vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
        R = np.eye(3) + vx + vx @ vx * ((1 - c) / s ** 2)
    m._rot(R)
    m.translate(*p0)
    return m


def tube(points, radii, seg=5, cap=True):
    """A bent trunk through 3D points (K,3) with radii (K,): one continuous smooth tube."""
    P = np.asarray(points, np.float64)
    R = np.asarray(radii, np.float64)
    K = len(P)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    up = np.array([1.0, 0.0, 0.0]) if abs(T[0, 2]) > 0.9 else np.array([0.0, 0.0, 1.0])
    rows = []
    a = 2 * np.pi * np.arange(seg) / seg
    for k in range(K):
        u = np.cross(T[k], up)
        if np.linalg.norm(u) < 1e-6:
            u = np.cross(T[k], [0.0, 1.0, 0.0])
        u /= np.linalg.norm(u)
        w = np.cross(T[k], u)
        rows.append(P[k] + R[k] * (np.outer(np.cos(a), u) + np.outer(np.sin(a), w)))
    v = np.vstack(rows)
    f = []
    for k in range(K - 1):
        for j in range(seg):
            i0, i1 = k * seg + j, k * seg + (j + 1) % seg
            f += [(i0, i1, i1 + seg), (i0, i1 + seg, i0 + seg)]
    if cap and R[-1] > 0:
        c = len(v)
        v = np.vstack([v, P[-1:]])
        base = (K - 1) * seg
        for j in range(seg):
            f.append((base + j, base + (j + 1) % seg, c))
    m = mk.Mesh(v, f)
    # make the winding agree with outward normals (away from the axis)
    fn = m.face_normals()
    cen = v[m.f].mean(1)
    out = cen - P[np.argmin(((cen[:, None, :] - P[None, :, :]) ** 2).sum(2), axis=1)]
    if (np.einsum('ij,ij->i', fn, out) < 0).mean() > 0.5:
        m.f = m.f[:, ::-1].copy()
    return m.smooth_normals()


def dead_tree(seed, h=12.0, r=0.9, branches=4, seg=5):
    """A dead, twisted, leafless camel-thorn: a leaning trunk and a few long crooked bare branches."""
    rng = np.random.default_rng(seed)
    lean = rng.uniform(0, 2 * np.pi)
    lv = np.array([math.cos(lean), math.sin(lean), 0.0])
    fork = h * rng.uniform(0.35, 0.5)
    pts = [np.array([0, 0, -1.0]), lv * 0.4 + [0, 0, fork * 0.5], lv * 1.0 + [0, 0, fork]]
    parts = [tube(pts, [r * 1.25, r, r * 0.8], seg)]
    top = pts[-1]
    for b in range(branches):
        ang = lean + 2 * np.pi * b / branches + rng.uniform(-0.5, 0.5)
        el = rng.uniform(0.6, 1.1)                                  # elevation of the branch (radians)
        Lb = h * rng.uniform(0.45, 0.7)
        d = np.array([math.cos(ang) * math.cos(el), math.sin(ang) * math.cos(el), math.sin(el)])
        mid = top + d * Lb * 0.5 + rng.uniform(-1, 1, 3) * [0.8, 0.8, 0.4]
        end = top + d * Lb + rng.uniform(-1, 1, 3) * [1.0, 1.0, 0.6]
        parts.append(tube([top, mid, end], [r * 0.6, r * 0.38, r * 0.12], seg=4))
    return mk.merge(parts)


def stack(r, h, profile, seg=10, z0=-6.0, cap='dome', cap_h=0.5, jitter=0.12, seed=0, sx=1.0, sy=1.0, rot=0.0,
          noise=0.0, noise_scale=1 / 8.0):
    """A rock tower / sea stack / karst islet: rings from z0 to h whose radius follows `profile` = [(t, scale), ...]
    (t = 0 at z0, 1 at h), elliptical (sx, sy), each ring jittered, then optionally displaced by noise; a dome (cap_h
    x r high) or flat top. Closed at the top, open at the bottom (it stands under water or in the ground)."""
    rng = np.random.default_rng(seed)
    pt = np.array([p[0] for p in profile])
    ps = np.array([p[1] for p in profile])
    th = 2 * np.pi * (np.arange(seg) + rng.uniform(-0.15, 0.15, seg)) / seg
    rows = []
    zs = z0 + (h - z0) * pt
    phase = rng.uniform(0, 2 * np.pi, 3)
    for z, s in zip(zs, ps):
        rr = r * s * (1 + jitter * (np.sin(3 * th + phase[0] + z * 0.05) * 0.5 + rng.uniform(-0.5, 0.5, seg)))
        rows.append(np.stack([rr * np.cos(th) * sx, rr * np.sin(th) * sy, np.full(seg, z)], 1))
    if cap == 'dome':
        top = rows[-1]
        ctr = top.mean(0)
        for k, (f, dz) in enumerate(((0.8, 0.45), (0.45, 0.85))):
            ring = ctr + (top - ctr) * f
            ring[:, 2] = h + cap_h * r * dz
            rows.append(ring)
        apex = ctr + [0, 0, cap_h * r]
    else:
        apex = rows[-1].mean(0)
    v = np.vstack(rows + [apex[None, :]])
    R = len(rows)
    f = []
    for k in range(R - 1):
        for j in range(seg):
            a, b = k * seg + j, k * seg + (j + 1) % seg
            f += [(a, b, b + seg), (a, b + seg, a + seg)]
    A = R * seg
    for j in range(seg):
        f.append(((R - 1) * seg + j, (R - 1) * seg + (j + 1) % seg, A))
    m = mk.Mesh(v, f)
    if noise:
        m.smooth_normals()
        m = mk.displace(m, noise, noise_scale, 3, seed=seed + 7, along='xy')
    m.rotate_z(rot)
    return m.crease_normals(55.0)


def shelf(radius, z_in=-5.0, z_out=-22.0, seg=36, rings=6, wob=0.12, seed=0, cx=0.0, cy=0.0, rx=1.0, ry=1.0):
    """Opaque sea-floor shelf under a water landmark: z_in in the middle sloping to z_out at the ragged rim (the
    terrain's sea floor is about -24). Seen through the 50 percent water plane. Planar uv over its own extent; give it
    a tag colour before merging."""
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 2 * np.pi, 3)
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    w = 1 + wob * (np.sin(2 * a + ph[0]) * 0.5 + np.sin(3 * a + ph[1]) * 0.35 + np.sin(5 * a + ph[2]) * 0.15)
    v = [np.array([cx, cy, z_in])]
    for k in range(1, rings + 1):
        t = k / rings
        z = z_in + (z_out - z_in) * t ** 2.2
        v.append(np.stack([cx + radius * rx * t * w * np.cos(a), cy + radius * ry * t * w * np.sin(a), np.full(seg, z)], 1))
    v = np.vstack(v)
    f = [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)]
    for k in range(1, rings):
        b0, b1 = 1 + (k - 1) * seg, 1 + k * seg
        for j in range(seg):
            jn = (j + 1) % seg
            f += [(b0 + j, b1 + j, b1 + jn), (b0 + j, b1 + jn, b0 + jn)]
    return mk.Mesh(v, f).smooth_normals()


def junk(scale=1.0, sail='#b9502f'):
    """A small Chinese junk: hull + three batten sails (thin boxes, so no double-sided part is needed).
    Vertex colours: hull (0.9, 0, 0), sails (0.95, 0, 0) - tags for baking."""
    hull = mk.extrude([(-5, -1.2), (3.5, -1.4), (5.5, 0), (3.5, 1.4), (-5, 1.2)], -0.8, 1.2)
    hull.colors((0.9, 0, 0, 1))
    sails = []
    for x, hh, w in ((-2.6, 7.0, 3.2), (0.6, 9.0, 4.0), (3.4, 6.0, 2.6)):
        s = mk.box(w, 0.35, hh, z0=1.8)
        s.translate(x, 0, 0)
        sails.append(s.colors((0.95, 0, 0, 1)))
    m = mk.merge([hull] + sails)
    m.scale(scale)
    return m


# ================================================================================================ previews
def _game_cam(ss, W=640, H=420):
    dist = 1700.0
    for _ in range(3):
        cam = preview.oblique(target=(0, 0, 0), dist=dist, pitch=50, W=W * ss, H=H * ss, fov=40)
        pr = cam.project(np.array([[-PLOT / 2, 0, 0], [PLOT / 2, 0, 0]]))
        width = abs(pr[0][1] - pr[0][0]) / ss
        dist *= width / 120.0
    return cam


def game_zoom_tile(nif, terrain, ss=2, crop=200):
    """The game-zoom view (plot about 120 px wide) cropped around the plot (crop x crop pixels)."""
    m = preview.Model(nif, 1.0)
    cam = _game_cam(ss)
    img = preview._to_im(preview._downsample(preview.render([m], cam, terrain), ss))
    cx, cy = img.width // 2, img.height // 2
    return img.crop((cx - crop // 2, cy - crop // 2 - 10, cx + crop // 2, cy + crop // 2 - 10))


def terrains(d, name, terrain_list, refs=()):
    """The kit's contact sheet: the landmark on each terrain of its row."""
    nif = os.path.join(d, name + '.nif')
    return preview.contact_sheet([(nif, 1.0)], os.path.join(d, name + '_terrains.png'), terrain_list, refs=refs)
