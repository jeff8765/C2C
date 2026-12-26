# -*- coding: utf-8 -*-
"""Private helpers of round-7 modeller "mod a" (map resources ginseng, sandalwood, cinchona, camphor).

Nothing here belongs to the kit. Geometry for small plants (leaf blades, palmate leaves, fern fronds, berry clusters,
crowns, logs), ground pieces that obey the RULE (mounds that slope under the ground on every side, soft litter
decals), splitting a baked mesh into parts by material tag, and the rough-ground check sheet:

    python scenes\\_r7_mod_a_common.py check hz_bn_ginseng [hill]
        -> out\\hz_bn_ginseng\\hz_bn_ginseng_rough.png (coast / inland / low coast / east dip, close + game zoom)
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
import texkit as tk  # noqa: E402
import _m3_common as m3  # noqa: E402

PLOT = 180.0


# ================================================================================================ tags
def tag(m, kind, idx=0.0):
    """Material tag as vertex colour (kind 0..1 in steps of 0.05, idx 0..1 a sub-index); stripped before export."""
    return m.colors((kind, idx, 0.0, 1.0))


def is_kind(C, kind, tol=0.02):
    return (np.abs(C[:, 0] - kind) < tol).astype(np.float64)


def split(m, kinds):
    """Sub-mesh of the faces whose first-vertex tag (C[:,0]) is within 0.02 of one of `kinds` (uvs, normals kept)."""
    k0 = m.c[m.f[:, 0], 0]
    keep = np.zeros(len(m.f), bool)
    for k in kinds:
        keep |= np.abs(k0 - k) < 0.02
    f = m.f[keep]
    used = np.unique(f)
    remap = -np.ones(len(m.v), np.int64)
    remap[used] = np.arange(len(used))
    return mk.Mesh(m.v[used], remap[f], m.uv[used], m.n[used], None if m.c is None else m.c[used])


def orient_up(m):
    """Flip faces of an open sheet so that every face normal points up (z >= 0) - before it is bent or turned."""
    fn = m.face_normals()
    bad = fn[:, 2] < 0
    m.f[bad] = m.f[bad][:, ::-1]
    return m


def turn(m, heading=0.0, pitch=0.0, roll=0.0, at=(0.0, 0.0, 0.0)):
    """Roll about +X, pitch the +X axis UP by `pitch` degrees, turn it to compass `heading` (degrees from +X,
    counter-clockwise), then move to `at`."""
    if roll:
        m.rotate_x(roll)
    if pitch:
        m.rotate_y(-pitch)
    if heading:
        m.rotate_z(heading)
    m.translate(*at)
    return m


# ================================================================================================ foliage
def blade(L, W, seg=3, droop=0.25, fold=0.12, shape='oval', base=0.06):
    """One leaf blade (single surface - use a double-sided part) along +X from the origin: length L, greatest width W,
    `seg` sections, the tip drooping by droop x L, the halves raised by fold x W (a shallow V along the midrib).
    shape: 'oval' (broadest near the middle), 'obovate' (broadest beyond the middle, ginseng leaflets), 'lance'."""
    t = np.linspace(0, 1, seg + 1)[1:-1]
    if shape == 'obovate':
        w = np.sin(np.pi * t ** 0.75) ** 0.8
    elif shape == 'lance':
        w = np.sin(np.pi * t ** 1.4) ** 0.9
    else:
        w = np.sin(np.pi * t) ** 0.7
    w = np.maximum(w, base) * W / 2
    zc = -droop * L * t ** 2
    v = [[0.0, 0.0, 0.0]]
    for k in range(len(t)):
        x = L * t[k]
        v += [[x, w[k], zc[k] + fold * W], [x, 0.0, zc[k]], [x, -w[k], zc[k] + fold * W]]
    v.append([L, 0.0, -droop * L])
    v = np.array(v)
    f = [(0, 2, 1), (0, 3, 2)]
    for k in range(len(t) - 1):
        a, b = 1 + 3 * k, 1 + 3 * (k + 1)
        f += [(a, a + 1, b + 1), (a, b + 1, b), (a + 1, a + 2, b + 2), (a + 1, b + 2, b + 1)]
    tip = len(v) - 1
    a = 1 + 3 * (len(t) - 1)
    f += [(a, a + 1, tip), (a + 1, a + 2, tip)]
    m = mk.Mesh(v, f)
    # leaf-local coordinates as tags: c = (kind - set by the caller, t along the blade, |lateral| 0 midrib .. 1 edge)
    tt = v[:, 0] / L
    lat = np.abs(v[:, 1]) / max(W / 2, 1e-6)
    m.c = np.stack([np.zeros(len(v)), tt, lat, np.ones(len(v))], 1)
    return orient_up(m).smooth_normals()


def set_kind(m, kind):
    if m.c is None:
        m.c = np.zeros((m.nvert, 4))
        m.c[:, 3] = 1
    m.c[:, 0] = kind
    return m


def palmate(n=5, L=10.0, W=4.0, spread=110.0, seg=3, droop=0.2, shape='obovate', ratios=None):
    """A palmately compound leaf: n leaflets fanned around +X over `spread` degrees, the middle one longest."""
    if ratios is None:
        c = (n - 1) / 2.0
        ratios = [1.0 - 0.45 * (abs(i - c) / max(c, 1)) ** 1.3 for i in range(n)]
    parts = []
    for i in range(n):
        a = -spread / 2 + spread * i / max(n - 1, 1)
        b = blade(L * ratios[i], W * (0.75 + 0.25 * ratios[i]), seg, droop, shape=shape)
        parts.append(turn(b, heading=a, pitch=4))
    return mk.merge(parts)


def frond(L=30.0, H=12.0, pairs=9, pinna=7.0, droop=0.6, seed=0, width=0.8):
    """A fern frond (single surface - double-sided part): a rachis arching up to H and down, pinna triangles on both
    sides shrinking toward the tip. Along +X from the origin."""
    rng = np.random.default_rng(seed)
    K = pairs + 1
    t = np.linspace(0, 1, K + 1)
    x = L * t
    z = H * np.sin(np.pi * np.minimum(t * 0.9, 1)) * (1 - droop * t ** 2) - 0.5
    P = np.stack([x, np.zeros_like(x), z], 1)
    v, f = [], []
    # rachis ribbon
    for k in range(K + 1):
        v += [P[k] + [0, width / 2 * (1 - t[k]), 0], P[k] - [0, width / 2 * (1 - t[k]), 0]]
    for k in range(K):
        a = 2 * k
        f += [(a, a + 1, a + 3), (a, a + 3, a + 2)]
    for k in range(1, K):
        ln = pinna * (1 - 0.8 * t[k] ** 1.3) * (0.6 + 0.4 * min(1, t[k] * 4))
        for s in (1, -1):
            base0 = P[k - 1] * 0.35 + P[k] * 0.65
            base1 = P[k] * 0.6 + P[min(k + 1, K)] * 0.4
            tipp = P[k] + np.array([ln * 0.35, s * ln, -ln * 0.25 + rng.uniform(-0.4, 0.4)])
            i = len(v)
            v += [base0, base1, tipp]
            f.append((i, i + 1, i + 2))
    v = np.array(v)
    m = mk.Mesh(v, f)
    lat = np.zeros(len(v))
    lat[2 * (K + 1):] = np.tile([0.1, 0.1, 1.0], (len(v) - 2 * (K + 1)) // 3)
    m.c = np.stack([np.zeros(len(v)), np.clip(v[:, 0] / L, 0, 1), lat, np.ones(len(v))], 1)
    return orient_up(m).smooth_normals()


def lumpy(rx, ry, rz, amount, seed, seg=8, rings=5, scale=None):
    """A displaced ellipsoid: a crown clump, a berry bunch, a chip heap."""
    e = mk.ellipsoid(rx, ry, rz, seg=seg, rings=rings)
    return mk.displace(e, amount, scale or 1.0 / max(rx * 0.7, 1e-3), 2, seed=seed)


def crown_of_leaves(centre, R, n, Lleaf, Wleaf, seed, up=0.55, droop=0.25, shape='oval', seg=2):
    """n leaf blades on the upper part of a sphere of radius R around `centre`, pointing outward (a rosette of large
    leaves at a branch tip)."""
    rng = np.random.default_rng(seed)
    parts = []
    for i in range(n):
        az = 360.0 * i / n + rng.uniform(-18, 18)
        el = rng.uniform(-10, 50) * up / 0.55
        b = blade(Lleaf * rng.uniform(0.85, 1.1), Wleaf * rng.uniform(0.85, 1.1), seg, droop, shape=shape)
        b.v[:, 0] += R * 0.3
        parts.append(turn(b, heading=az, pitch=el, at=centre))
    return mk.merge(parts)


# ================================================================================================ wood
def log(L, r, seg=7, axis_heading=0.0, at=(0, 0, 0), tilt=0.0, ends=True):
    """A lying log along compass `axis_heading`, centred on `at`; caps (the cut ends) tagged separately by the caller
    via returned (side, caps)."""
    side = mk.cylinder(r, L, seg=seg, caps=False, z0=-L / 2, smooth=True)
    caps = mk.merge([mk.disc(r, seg, L / 2), mk.disc(r, seg, -L / 2).flip()]) if ends else None
    for m in (side, caps):
        if m is None:
            continue
        m.rotate_y(90 - tilt)
        m.rotate_z(axis_heading)
        m.translate(*at)
    return side, caps


def trunk(points, radii, seg=7):
    """Bent trunk through points (K,3); the first point must lie at or below the required sink depth."""
    return m3.tube(points, radii, seg=seg)


# ================================================================================================ ground
def mound(rx, ry, top, depth=-22.0, r_flat=0.45, seed=0, nseg=20, rings=6, cx=0.0, cy=0.0, rot=0.0, wob=0.12):
    """A low earth mound / heap that slopes under the ground on every side (no rim, no vertical skirt): `top` at its
    middle, reaching z = depth at its ragged outline (rx, ry radii). Smooth (no flat top edge)."""
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 2 * np.pi, 3)
    radii = np.linspace(1.0 / rings, 1.0, rings)

    def h(X, Y):
        a = np.arctan2(Y, X)
        w = 1 + wob * (np.sin(2 * a + ph[0]) * 0.5 + np.sin(3 * a + ph[1]) * 0.35 + np.sin(5 * a + ph[2]) * 0.15)
        r = np.sqrt(X ** 2 + Y ** 2) / w
        s = np.clip((r - r_flat) / (1 - r_flat), 0, 1)
        return top - (top - depth) * s ** 1.6 - top * 0.25 * (r / 1.0) ** 2

    m = mk.polar_heightfield(radii, nseg, h, skirt=0.0)
    m.v[:, 0] *= rx
    m.v[:, 1] *= ry
    m.rotate_z(rot)
    m.translate(cx, cy, 0)
    return m.smooth_normals()


def decal_disc(r, z=3.0, seg=24):
    """A flat round sheet for a soft blended decal (alpha comes from the texture): planar uvs over its extent."""
    d = mk.disc(r, seg, z)
    mk.planar_uv(d, extent=(-r, r, -r, r))
    return d


def decal_alpha(P, r, seed, edge=0.35, wob=0.22):
    """Irregular soft alpha for a decal of radius r: 1 inside, fading to 0 before r along a ragged outline."""
    a = np.arctan2(P[:, 1], P[:, 0])
    rr = np.hypot(P[:, 0], P[:, 1])
    n = tk.fbm(np.stack([np.cos(a) * 2.0, np.sin(a) * 2.0, np.zeros(len(a))], 1), 1.0, 3, seed)
    lim = r * (1 - wob * n) * 0.95
    return tk.smoothstep(lim, lim * (1 - edge), rr)


def lowest(m):
    return float(m.v[:, 2].min())


def assert_sunk(parts, depth, what=''):
    """Every ground-touching solid must reach `depth` (the brief: -20 flat, -34 on hills)."""
    for nm, m in parts:
        lo = lowest(m)
        assert lo <= depth + 1e-6, '%s %s: lowest z %.1f does not reach %.1f' % (what, nm, lo, depth)


# ================================================================================================ check sheet
VIEWS = [('coast: ground 6 under the origin', 16.0, 6.0, 200.0),
         ('inland: ground 0 at the centre', 16.0, 0.0, 200.0),
         ('low coast: ground 12 under', 16.0, 12.0, 200.0),
         ('falls to the east, drop 6', 16.0, 6.0, 110.0)]
HILL_VIEWS = [('HILL relief 30, inland', 30.0, 0.0, 200.0),
              ('HILL relief 30, drop 6, falls east', 30.0, 6.0, 110.0)]


def check(name, terrain, hill=False):
    import preview
    d = os.path.join(ART3D, 'out', name)
    nif = os.path.join(d, name + '.nif')
    m = preview.Model(nif, 1.0)
    ss, cw, ch = 2, 360, 250
    views = VIEWS + (HILL_VIEWS if hill else [])
    rows = []
    for label, relief, drop, dip in views:
        g = preview.RoughGround(terrain, relief, 1, dip, drop)
        cam = preview.oblique(target=(0, 0, 18), dist=PLOT * 1.6, pitch=45, W=cw * ss, H=ch * ss, fov=38)
        a = preview._to_im(preview._downsample(preview.render([m, g], cam, terrain), ss))
        gz = m3._game_cam(ss)
        b = preview._to_im(preview._downsample(preview.render([m, g], gz, terrain), ss))
        cx, cy = b.width // 2, b.height // 2
        b = b.crop((cx - 90, cy - 70, cx + 90, cy + 55)).resize((360, 250), Image.NEAREST)
        rows.append((label, a, b))
        print('  ', label)
        sys.stdout.flush()
    W = 2 * cw + 3 * 8
    H = 24 + len(rows) * (ch + 22)
    im = Image.new('RGB', (W, H), (30, 32, 36))
    dr = ImageDraw.Draw(im)
    dr.text((8, 6), '%s on ROUGH %s   |   left: close oblique, right: game zoom x2 (nearest)' % (name, terrain), fill=(235, 235, 235))
    y = 24
    for label, a, b in rows:
        dr.text((8, y), label, fill=(200, 200, 200))
        im.paste(a, (8, y + 16))
        im.paste(b, (16 + cw, y + 16))
        y += ch + 22
    p = os.path.join(d, name + '_rough%s.png' % ('_' + terrain if terrain else ''))
    im.save(p)
    print(p)
    return p


def zoom_sheet(name, terrains_list):
    """Game-zoom crops (enlarged x3, nearest) on every terrain, flat ground: what the player sees."""
    import preview
    d = os.path.join(ART3D, 'out', name)
    nif = os.path.join(d, name + '.nif')
    tiles = []
    for t in terrains_list:
        img = m3.game_zoom_tile(nif, t, ss=2, crop=150)
        tiles.append((t, img.resize((450, 450), Image.NEAREST)))
    W = len(tiles) * 458 + 8
    im = Image.new('RGB', (W, 480), (30, 32, 36))
    dr = ImageDraw.Draw(im)
    for i, (t, img) in enumerate(tiles):
        dr.text((8 + i * 458, 6), t, fill=(220, 220, 220))
        im.paste(img, (8 + i * 458, 24))
    p = os.path.join(d, name + '_zoom.png')
    im.save(p)
    print(p)
    return p


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'check':
        nm = a[1]
        hill = 'hill' in a[2:]
        ts = [x for x in a[2:] if x != 'hill'] or ['grassland']
        for t in ts:
            check(nm, t, hill)
    elif a and a[0] == 'zoom':
        zoom_sheet(a[1], a[2:] or ['grassland'])
    print('END-OF-JOB')
