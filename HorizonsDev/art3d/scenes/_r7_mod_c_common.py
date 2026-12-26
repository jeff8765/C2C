# -*- coding: utf-8 -*-
"""Private helpers of round-7 modeller C (map resources lapis lazuli, opals, malachite, mica).

Geometry: rock bodies lofted from z = -34 (every resource of this set may stand on HILLS), faceted chunks, tubes.
Material tags: vertex colour (tag, a, b, 1) - tag picks the paint in the shader, a / b carry per-piece data (e.g. the
index of a malachite bubble). Tags are stripped before export.
Checks: rough-ground sheets (drop 0 / 6 / 12), the hill hang / bury numbers of review.py, verify of nif and dds.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
sys.path.insert(0, ART)
sys.path.insert(0, HERE)
import meshkit as mk  # noqa: E402
import texkit as tk  # noqa: E402
import _m1_common as m1  # noqa: E402  (blob, loft)
import _m3_common as m3  # noqa: E402  (tube)

SINK = -34.0          # hill plots: the ground can fall about 30 units across the plot


# ================================================================================================ tags
def tag(m, t, a=0.0, b=0.0):
    m.c = np.tile(np.array([t, a, b, 1.0]), (m.nvert, 1))
    return m


def is_tag(C, t, tol=0.02):
    return np.abs(C[:, 0] - t) < tol


# ================================================================================================ geometry
def body(w, h, profile, cx=0.0, cy=0.0, n=14, power=2.2, noise=0.10, seed=0, freq=3.0, rot=0.0, top='dome',
         top_h=2.0, top_r=0.5, rnoise=0.0, rfreq=1 / 9.0):
    """A rock body: blob outline w x h, lofted through profile [(z, offset[, noise]), ...] - the first level should be
    at SINK with a positive offset (the flank slopes out under the ground on every side)."""
    ol = m1.blob(w, h, n=n, power=power, noise=noise, seed=seed, freq=freq, rot=rot)
    return m1.loft(ol, profile, cx, cy, seed=seed, rnoise=rnoise, rfreq=rfreq, top=top, top_h=top_h, top_r=top_r)


def cut_face(m, y0, lean, cx=0.0, depth_noise=0.0, seed=0):
    """Plane the south side of a body: every vertex south of y = y0 + lean * z is pushed onto that plane (a broken,
    backward-leaning face looking at the camera)."""
    v = m.v.copy()
    yc = y0 + lean * v[:, 2]
    if depth_noise:
        yc = yc + depth_noise * (2 * tk.fbm(v, 1 / 9.0, 2, seed) - 1)
    sel = v[:, 1] < yc
    v[sel, 1] = yc[sel]
    m.v = v
    return m, sel


def chunk(r, seed, squash=0.75, seg=7, rings=4, jitter=0.22):
    """A faceted stone (low-poly ellipsoid with every vertex jittered), flat-shaded."""
    rng = np.random.default_rng(seed)
    m = mk.ellipsoid(r, r * rng.uniform(0.7, 1.0), r * squash, seg=seg, rings=rings)
    m.v = m.v * (1 + jitter * rng.uniform(-1, 1, (m.nvert, 1)))
    m.rotate_z(rng.uniform(0, 360))
    return m.flat_normals()


def pebble(r, seed, squash=0.7, seg=8, rings=5, jitter=0.12):
    """A rounded stone: smooth normals."""
    rng = np.random.default_rng(seed)
    m = mk.ellipsoid(r, r * rng.uniform(0.75, 1.0), r * squash, seg=seg, rings=rings)
    m.v = m.v * (1 + jitter * rng.uniform(-1, 1, (m.nvert, 1)))
    m.rotate_z(rng.uniform(0, 360))
    return m.smooth_normals()


def tube(points, radii, seg=5, cap=True):
    return m3.tube(points, radii, seg=seg, cap=cap)


def limb(p0, p1, r0, r1, seg=5):
    return m3.limb(p0, p1, r0, r1, seg=seg, cap_top=True, cap_bottom=True)


def orient(m, axis):
    """Turn m's +z axis onto `axis` (in place)."""
    a = np.asarray(axis, np.float64)
    a = a / np.linalg.norm(a)
    z = np.array([0, 0, 1.0])
    v = np.cross(z, a)
    s, co = np.linalg.norm(v), float(z @ a)
    if s > 1e-9:
        vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
        m._rot(np.eye(3) + vx + vx @ vx * ((1 - co) / s ** 2))
    elif co < 0:
        m._rot(np.diag([1.0, -1.0, -1.0]))
    return m


def surface_normal(probe, x, y, d=2.0):
    hx = on(probe, x + d, y) - on(probe, x - d, y)
    hy = on(probe, x, y + d) - on(probe, x, y - d)
    n = np.array([-hx / (2 * d), -hy / (2 * d), 1.0])
    return n / np.linalg.norm(n)


def on(probe, x, y, sink=0.0):
    return float(probe.height(np.array([x]), np.array([y]))[0]) - sink


# ================================================================================================ paint helpers
def speck(P, scale, thr, seed):
    """0/1-ish mask of small specks (high-frequency noise above thr)."""
    return tk.smoothstep(thr, thr + 0.04, tk.noise3(P, scale, seed))


def veins(P, scale, width, seed, squash=(1.0, 1.0, 1.0)):
    """Thin wandering lines: 1 on the line, 0 away (ridged value noise)."""
    n = tk.fbm(P * np.asarray(squash), scale, 3, seed)
    return tk.smoothstep(width, 0.0, np.abs(n - 0.5))


def shade(col, ao, lo=0.55):
    return np.clip(col * (lo + (1 - lo) * ao)[:, None], 0, 1)


# ================================================================================================ checks
def checks(name, terrain, rough_terrains=None):
    """Rough-ground sheets (drop 0 = inland, 6 = coast, 12 = low coast) into out/<name>/rough_*.png, the hill numbers,
    and nif / dds verification. Returns the report lines (also appended to out/<name>/report.txt)."""
    import preview
    import nifkit
    import review
    d = os.path.join(ART, 'out', name)
    nif = os.path.join(d, name + '.nif')
    lines = ['', 'checks (modeller C):']
    for drop in (0, 6, 12):
        p = preview.sheet([(nif, 1.0)], os.path.join(d, 'rough_d%d.png' % drop), terrain, (), rough=16.0, drop=float(drop))
        lines.append('rough ground relief 16, drop %d: %s' % (drop, p))
    if rough_terrains:
        p = preview.contact_sheet([(nif, 1.0)], os.path.join(d, 'rough_terrains.png'), rough_terrains, rough=16.0, drop=6.0)
        lines.append('rough contact sheet (drop 6): %s' % p)
    # hills (review.hills logic for one model)
    tiles = review._hill_tiles()
    n, half = 90, 90.0
    ztop, zbot = review._topdown(nif, n, half)
    foot = np.isfinite(ztop)
    out = np.zeros_like(foot)
    out[0, :], out[-1, :], out[:, 0], out[:, -1] = ~foot[0, :], ~foot[-1, :], ~foot[:, 0], ~foot[:, -1]
    while True:
        p_ = np.pad(out, 1)
        grow = (p_[:-2, 1:-1] | p_[2:, 1:-1] | p_[1:-1, :-2] | p_[1:-1, 2:]) & ~foot & ~out
        if not grow.any():
            break
        out |= grow
    po = np.pad(out, 1, constant_values=True)
    rim = foot & (po[:-2, 1:-1] | po[2:, 1:-1] | po[1:-1, :-2] | po[1:-1, 2:])
    vis = foot & (ztop > 0.5)
    hangA = hangB = 0.0
    bur = (0.0, 0.0)
    for t in tiles:
        for lab, g in review._layouts(t, n):
            hang = (zbot - g)[rim].max()
            if lab == 'A':
                hangA = max(hangA, hang)
            else:
                hangB = max(hangB, hang)
                over = (g - ztop)[vis]
                share = float((over > 0).mean()) if over.size else 0.0
                if share > bur[0]:
                    bur = (share, float(over.max()))
    lines.append('hills (15 hill tiles, review.py logic): rim bottom z %.0f..%.0f; worst hang above ground: layout A %.1f, '
                 'layout B %.1f (<= 0 = no gap); worst buried share of the visible top %.0f %% (by up to %.1f units)'
                 % (zbot[rim].min(), zbot[rim].max(), hangA, hangB, bur[0] * 100, bur[1]))
    lo = np.argwhere(foot)
    ys, xs = lo[:, 0], lo[:, 1]
    vz = foot & (ztop > -2)
    vv = np.argwhere(vz)
    lines.append('footprint above z = -2: x %.0f..%.0f, y %.0f..%.0f units' % (
        vv[:, 1].min() * 2 - half, vv[:, 1].max() * 2 - half + 2, vv[:, 0].min() * 2 - half, vv[:, 0].max() * 2 - half + 2))
    v = nifkit.verify(nif)
    lines.append('nifkit.verify: %s' % (v if isinstance(v, str) else repr(v)[:600]))
    for fn in sorted(os.listdir(d)):
        if fn.endswith('.dds') and not fn.endswith('_button.dds'):
            r = tk.verify_dds(os.path.join(d, fn))
            lines.append('texkit.verify_dds %s: %s' % (fn, {k: r[k] for k in r if k in ('w', 'h', 'fmt', 'mips', 'bytes', 'psnr_rgb', 'psnr_alpha', 'ok', 'problems')}))
    open(os.path.join(d, 'report.txt'), 'a', encoding='utf-8').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    return lines
