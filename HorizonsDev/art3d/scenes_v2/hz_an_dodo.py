# -*- coding: utf-8 -*-
"""The dodo with its own body: the great hooked bill on a bare pale face, a thick neck, a heavy low-slung body, stub wings
folded at the sides and a tuft of curled plumes on the rump instead of the turkey's spread wings, fan and beard.
Vertices of the turkey moved in place (skin and skeleton stay), new 256 px skin.

    python scenes_v2/hz_an_dodo.py [pic=OUT.png]      -> out_v2/hz_an_dodo/
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import animal_v2 as an               # noqa: E402
import _r8_gfx_animals_common as C   # noqa: E402

KEY = 'dodo'
SHAPE = 'TurkeyWild_Adult_M'
WING, TAIL, RUMP = 1, 2, 3


def smooth(a, b, x):
    return C.smooth(a, b, x)


def pieces(n, f):
    """The connected pieces of the mesh (cut where the texture map is cut)."""
    par = list(range(n))

    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for t in f:
        for k in (1, 2):
            a, b = find(t[0]), find(t[k])
            if a != b:
                par[b] = a
    return np.array([find(k) for k in range(n)])


def parts(v, f):
    """0 body, head, legs, eyes | the wings | the two fans of the tail | the white bands on the rump"""
    part = np.zeros(len(v), int)
    g = pieces(len(v), f)
    for k in np.unique(g):
        m = g == k
        lo, hi = v[m].min(0), v[m].max(0)
        if hi[1] > 0.42 and hi[2] > 0.80 and lo[1] > 0.2:
            part[m] = TAIL
        elif np.abs(v[m][:, 0]).max() > 0.45:
            part[m] = WING
        elif m.sum() < 15 and lo[1] > 0.1 and lo[2] > 0.55:
            part[m] = RUMP
    assert [(part == k).sum() for k in (WING, TAIL, RUMP)] == [122, 34, 30], [(part == k).sum() for k in (WING, TAIL, RUMP)]
    return part


def holes(v, f, part):
    """The openings of the body under the wings: vertices (all of a position) on edges that only one body triangle uses."""
    key = np.unique(np.round(v, 4), axis=0, return_inverse=True)[1].ravel()
    t = key[f[(part[f] != WING).all(1)]]
    e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1)
    u, c = np.unique(e, axis=0, return_counts=True)
    rim = np.unique(u[c == 1])
    ax, y, z = np.abs(v[:, 0]), v[:, 1], v[:, 2]
    return np.isin(key, rim) & (part == 0) & (ax > 0.07) & (z > 0.45) & (z < 0.82) & (y > -0.24) & (y < 0.36)


def warp(v, f):
    p = parts(v, f)
    x, y, z = v[:, 0].copy(), v[:, 1].copy(), v[:, 2].copy()
    s, ax = np.sign(x), np.abs(x)
    v = v.copy()
    body = p == 0
    # ---- the beard is laid flat on the breast, the openings under the wings are drawn shut
    front = np.interp(z, [0.24, 0.30, 0.33, 0.40, 0.50, 0.58, 0.62], [0.0, -0.15, -0.21, -0.275, -0.315, -0.325, -0.34])
    m = body & (ax < 0.034) & (z < 0.60) & (z > 0.24) & (y < -0.12)
    y[m] = np.maximum(y, front)[m]
    rim = holes(v, f, p)
    if rim.any():
        line = np.interp(y, [y[rim].min(), y[rim].max()], [z[rim & (y < y[rim].min() + 0.02)].mean(), z[rim & (y > y[rim].max() - 0.02)].mean()])
        ax = np.where(rim, np.maximum(ax, 0.155), ax)
        z = np.where(rim, line, z)
        x = np.where(rim, s * ax, x)
    v[:, 1], v[:, 2], v[:, 0] = y, z, x
    q = v.copy()
    # ---- heavy round body, short from breast to rump, hanging low
    b = body & (z > 0.24) & (y > -0.40)
    k = smooth(0.24, 0.40, z) * smooth(-0.40, -0.20, y)                         # not the neck
    q[b, 0] = x[b] * (1 + 0.30 * k[b])
    q[b, 1] = (y * (1 - 0.13 * smooth(0.0, 0.30, y)))[b]
    low = smooth(0.62, 0.30, z) * smooth(0.22, 0.30, z)
    q[b, 2] -= 0.070 * low[b]
    back = smooth(0.05, 0.40, y) * smooth(0.45, 0.65, z)
    q[b, 2] -= 0.050 * back[b]                                                  # the rump slopes down
    chest = np.exp(-((z - 0.42) / 0.12) ** 2) * smooth(-0.15, -0.30, y)
    q[b, 1] -= 0.035 * chest[b]
    # ---- stout legs
    leg = body & (z <= 0.32) & (ax > 0.02)
    cy = np.interp(z, [0.0, 0.03, 0.10, 0.20, 0.32], [0.03, 0.045, 0.06, 0.085, 0.06])
    fat = 1.55 * smooth(0.015, 0.06, z) + 1.0 * smooth(0.06, 0.015, z)
    lx = 0.085 * s
    m = leg & (z < 0.26)
    q[m, 0] = (lx + (x - lx) * np.maximum(fat, 1.15))[m] + 0.018 * s[m]
    q[m, 1] = (cy + (y - cy) * np.maximum(fat, 1.12))[m]
    # ---- neck and head
    neck = body & (y < -0.24) & (z > 0.60)
    ny = np.interp(z, [0.58, 0.66, 0.74, 0.82, 0.90], [-0.27, -0.345, -0.375, -0.40, -0.40])
    kn = smooth(0.60, 0.68, z) * smooth(0.90, 0.80, z) * smooth(-0.445, -0.41, y)
    q[neck, 0] = (x * (1 + 0.95 * kn))[neck]
    q[neck, 1] = (ny + (y - ny) * (1 + 0.65 * kn))[neck]
    head = body & (y < -0.30) & (z > 0.70)
    h = smooth(0.71, 0.79, z)
    c = np.array([0.0, -0.375, 0.815])
    q[head, 0] = (q[:, 0] * (1 - h) + x * 1.80 * h)[head]
    q[head, 1] = (q[:, 1] * (1 - h) + (c[1] + (y - c[1]) * 1.50 - 0.02) * h)[head]
    q[head, 2] = (q[:, 2] * (1 - h) + (c[2] + (z - c[2]) * 1.45 + 0.035) * h)[head]
    # ---- the bill: everything before y = -0.425; deep at the root, a swollen hook at the end
    t = np.clip((-0.425 - y) / 0.105, 0, 1)
    bill = head & (y < -0.425)
    mid = np.interp(y, [-0.53, -0.50, -0.46, -0.425], [0.775, 0.795, 0.805, 0.810])
    dz = z - mid
    dz = np.sign(dz) * np.maximum(np.abs(dz) - 0.006 * smooth(0.05, 0.3, t), 0.0)         # shut the bill
    tall = np.interp(t, [0, 0.25, 0.55, 0.8, 1.0], [1.75, 2.35, 2.45, 3.1, 2.4])
    yy = -0.470 - 0.225 * t ** 0.92
    zz = 0.846 + dz * tall - 0.010 * t - 0.075 * np.clip((t - 0.62) / 0.38, 0, 1) ** 1.5
    q[bill, 0] = (x * np.interp(t, [0, 0.4, 0.8, 1.0], [1.80, 2.1, 2.7, 1.8]))[bill]
    q[bill, 1] = yy[bill]
    q[bill, 2] = zz[bill]
    # ---- wings: folded stubs that lie on the flanks, leading edge below, quills up and back
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
    g = body & (ax > 0.045) & (z > 0.30) & (y > -0.33)
    pts, val = np.stack([q[g, 1], q[g, 2]], 1), np.abs(q[g, 0])
    lin, near = LinearNDInterpolator(pts, val), NearestNDInterpolator(pts, val)
    m = p == WING
    u = np.clip((ax - 0.19) / 0.77, 0, 1)
    le = np.interp(u, [0, 0.3, 0.7, 1.0], [-0.20, -0.20, -0.05, 0.08])
    te = np.interp(u, [0, 0.3, 0.7, 1.0], [0.34, 0.42, 0.28, 0.26])
    w = np.clip((y - le) / np.maximum(te - le, 0.05), 0, 1)
    B = np.stack([np.ones(len(u)), u, w, u * u, w * w, u * w], 1)
    thick = np.clip(z - B @ np.linalg.lstsq(B[m], z[m], rcond=None)[0], -0.03, 0.03)      # upper side outside
    wy = -0.175 + 0.40 * u + 0.05 * w
    wz = 0.490 + 0.030 * u + (0.215 - 0.150 * u) * w
    r = lin(wy, wz)
    r = np.where(np.isfinite(r), r, near(wy, wz))
    wx = r + 0.016 + 0.022 * np.sin(np.pi * w) * (1 - 0.5 * u) + 0.5 * thick
    q[m] = np.stack([s * wx, wy, wz], 1)[m]
    m = p == RUMP
    q[m] = np.stack([x * 0.3, 0.05 + 0.2 * y, 0.45 + 0.1 * z], 1)[m]                     # inside the body, unseen
    # ---- tail: a tuft of plumes high on the rump, curling back
    m = p == TAIL
    d = v - np.array([0.0, 0.31, 0.55])
    up = np.clip(d[:, 2], 0, 0.5)
    q[m] = (np.array([0.0, 0.325, 0.585]) + d * np.array([0.50, 0.40, 0.62]) + np.stack([0 * up, 0.70 * up ** 2, -0.25 * up ** 2], 1))[m]
    return q


def skin(P, N, A):
    """P = positions of the FIRST version (the warp is a function of it), so every part is easy to find"""
    ax, y, z = P[..., 0], P[..., 1], P[..., 2]
    rgb = C.rgb
    isl = A['part']
    col = np.zeros(P.shape)
    col[:] = rgb((152, 145, 140))
    n1 = C.fbm3(P, 1 / 0.16, 3, 3)
    col = C.lay(col, rgb((126, 119, 117)), C.smooth(0.45, 0.68, n1) * 0.7)
    col = C.lay(col, rgb((192, 183, 172)), C.smooth(0.48, 0.30, z) * 0.75)                                     # pale belly
    col = C.lay(col, rgb((112, 106, 107)), C.smooth(0.60, 0.72, z) * C.smooth(-0.22, -0.05, y) * 0.55)            # darker back
    # plumage: soft overlapping crescents
    q = P / np.array([0.040, 0.052, 0.034])
    row = np.floor(q[..., 2])
    ph = (q[..., 1] + 0.5 * (row % 2)) % 1.0
    fz = q[..., 2] - row
    edge = fz - 0.62 * np.abs(ph - 0.5) * 2 * 0.8
    col = col * (1 - 0.20 * np.exp(-((edge - 0.05) / 0.16) ** 2) + 0.08 * C.smooth(0.3, 0.8, edge))[..., None]
    col = col * (0.93 + 0.14 * C.fbm3(P, 1 / 0.022, 2, 8))[..., None]
    # bare face, hood edge
    face = (isl == 0) * C.smooth(-0.335, -0.365, y + 0.30 * (z - 0.80)) * C.smooth(0.725, 0.765, z)
    col = C.lay(col, rgb((206, 196, 172)), face)
    ring = (isl == 0) * np.exp(-((y + 0.30 * (z - 0.80) + 0.340) / 0.013) ** 2) * C.smooth(0.72, 0.75, z)
    col = C.lay(col, rgb((84, 78, 78)), ring * 0.7)
    # bill: greenish horn, yellow band, dark hooked tip, dark mouth line
    b = (isl == 0) * C.smooth(-0.420, -0.432, y) * C.smooth(0.70, 0.73, z)
    t = np.clip((-0.425 - y) / 0.105, 0, 1)
    bc = np.zeros(P.shape)
    bc[:] = rgb((196, 176, 118))
    bc = C.lay(bc, rgb((150, 142, 104)), C.smooth(0.18, 0.40, t))
    bc = C.lay(bc, rgb((206, 158, 66)), np.exp(-((t - 0.55) / 0.11) ** 2) * 0.85)
    bc = C.lay(bc, rgb((58, 50, 44)), C.smooth(0.66, 0.80, t))
    col = C.lay(col, bc, b)
    # eye
    e = np.hypot((y + 0.411) / 0.0115, (z - 0.8455) / 0.0100)
    col = C.lay(col, rgb((228, 206, 140)), (isl == 0) * C.smooth(1.35, 1.0, e) * (ax > 0.012))
    col = C.lay(col, rgb((22, 18, 16)), (isl == 0) * C.smooth(0.85, 0.6, e) * (ax > 0.012))
    # legs: yellow, scaled
    leg = (isl == 0) * C.smooth(0.292, 0.262, z)
    lc = np.zeros(P.shape)
    lc[:] = rgb((218, 176, 74))
    lc = lc * (0.80 + 0.28 * C.smooth(0.0, 0.5, np.abs((z / 0.020) % 1.0 - 0.5) * 2))[..., None]
    lc = C.lay(lc, rgb((70, 60, 50)), C.smooth(-0.075, -0.095, y) * C.smooth(0.03, 0.02, z))
    col = C.lay(col, lc, leg)
    # wings: grey coverts, pale yellowish quills; tail plumes nearly white
    w = isl == WING
    u = np.clip((ax - 0.19) / 0.77, 0, 1)
    wc = np.zeros(P.shape)
    wc[:] = rgb((122, 115, 113))
    qz = np.clip((y + 0.22) / 0.5, 0, 1)
    wc = C.lay(wc, rgb((214, 200, 160)), C.smooth(0.60, 0.74, 0.62 * u + 0.52 * qz))
    wc = wc * (0.84 + 0.20 * C.smooth(0.0, 0.6, np.abs((u * 9 + qz) % 1.0 - 0.5) * 2))[..., None]
    col = np.where(w[..., None], wc, col)
    tc = np.zeros(P.shape)
    tc[:] = rgb((226, 218, 198))
    ang = np.arctan2(ax, z - 0.45)
    tc = tc * (0.74 + 0.30 * C.smooth(0.0, 0.55, np.abs((ang * 5.2) % 1.0 - 0.5) * 2))[..., None]
    col = np.where((isl == TAIL)[..., None], tc, col)
    return np.clip(col, 0, 1)


def texture(src, size=256):
    """the skin is painted at the places of the first version"""
    sh = [s for s in C.donor_shapes(src) if s['name'] == SHAPE]
    A = C.texel_atlas(sh, (size, size), ss=2)
    part = parts(sh[0]['v'], sh[0]['f'])
    fp = part[sh[0]['f']][:, 0]
    face = A['face']
    A['part'] = np.where(face >= 0, fp[np.maximum(face, 0)], 0)
    img = skin(A['P'], A['N'], A)
    img = np.concatenate([img, np.ones(img.shape[:2] + (1,))], -1)
    img = np.clip(C.bleed(img, A['cov'] > 0, 8), 0, 1)
    # tail: ragged tips (the model is alpha tested)
    z, ax = A['P'][..., 2], A['P'][..., 0]
    ang = np.arctan2(ax, z - 0.45)
    r = np.hypot(ax, z - 0.45)
    plume = np.floor(ang * 5.2)
    k = an._hash2(plume, 0 * plume, 3)
    notch = r > (0.49 - 0.13 * k) - (0.10 + 0.10 * k) * C.smooth(0.30, 1.0, np.abs((ang * 5.2) % 1.0 - 0.5) * 2) ** 1.5
    img[..., 3] = np.where((A['part'] == TAIL) & (A['cov'] > 0) & notch & (r > 0.30), 0.0, 1.0)
    # a texel outside the map takes the alpha of the nearest one inside: opaque ones beside the tips showed as specks in the air
    from scipy import ndimage as ndi
    i, j = ndi.distance_transform_edt(face < 0, return_distances=False, return_indices=True)      # half covered texels have no face either
    img[..., 3] = img[i, j, 3]
    return img


if __name__ == '__main__':
    d = os.path.join(an.OUT, 'hz_an_' + KEY)
    src = an.first(KEY, 'hz_dodo.nif')
    print(an.warp_nif(src, os.path.join(d, 'hz_dodo.nif'), warp, [SHAPE]))
    print(an.save_textures(KEY, {'hz_dodo.dds': (texture(src), 'dxt3')}))
    print(an.check(d))
    pic = [a[4:] for a in sys.argv[1:] if a.startswith('pic=')]
    if pic:
        an.pictures([(os.path.join(d, 'hz_dodo.nif'), 'new'), (src, 'before')], pic[0], 'grassland', 22.0, names=(SHAPE,),
                    views=((0, 45), (90, 10), (30, 40), (215, 40)))
