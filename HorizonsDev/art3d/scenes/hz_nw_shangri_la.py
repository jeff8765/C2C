# -*- coding: utf-8 -*-
"""Shangri-La Dune Sea (Titan, terrain TITAN) - long parallel dark dunes streaming round bright ice knolls.

Rework 3 (2026-11-13 evening, after the first IN-GAME pictures: the old model was a plot-sized opaque heightfield, and
in the game its straight edges and sunk troughs showed as a brown board lying on Titan's ground). Now NOTHING has a
straight edge and there is no opaque ground plate:
* 'sand' (blend, z 2.5): the dark interdune sand as an alpha-blended decal over an irregular, E-W elongated blob
  with streaky ends; it fades out well inside the plot (alpha 0 beyond about 84 x 74 units (with noise) from the centre, and a
  hard guarantee of 0 in the outer 8 units of the sheet).
* 'dunes' (opaque): thirteen separate dune ridges, each a low ribbon (crest 5.2 units) whose flanks slope down to
  -34 (rough-ground rule: no wall even if the ground lies below the origin; neighbouring flanks meet underground) and
  whose ends dive to -34 over five rows traced along a streamline of flow round two ice knolls, so they part in front of each knoll and close again
  behind it with a teardrop gap; every ridge tapers into the ground at both ends, ends staggered, broken in places.
* 'knolls' (opaque): the two bright ice knolls (radius 18 and 9, 9 and 5 high), round domes whose rims slope down to -34.
The orange haze sheet of the earlier versions is gone (in the game it drew as an orange ring). Textures: 'dunes' and
'knolls' share one 512 DXT1 (planar over the plot), 'sand' 256 DXT5.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import _m5_common as c5  # noqa: E402  M5's private helpers
import landmark  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402
import texkit as tk  # noqa: E402

NAME = 'hz_nw_shangri_la'
ISLANDS = [(-34.0, 24.0, 18.0, 64.0, 9.0), (34.0, -30.0, 9.0, 34.0, 5.0)]     # x, y, radius, tail length, height
SPACING = 13.0
PROFILE = [(-7.0, -4.0), (-4.5, 0.6), (-2.0, 3.8), (0.0, 5.2), (2.0, 3.8), (4.5, 0.6), (7.0, -4.0)]
PROF_V = [0.0, 0.22, 0.38, 0.5, 0.62, 0.78, 1.0]   # texture v across a ridge (alpha 0 at both feet)
SAND_RGB = ['#3e3024', '#4c3b2b', '#5c4833']


def flow(X, Y):
    """psi (streamline 'latitude') and the bare mask (inside a knoll or its teardrop wake)."""
    X = np.asarray(X, np.float64)
    Y = np.asarray(Y, np.float64)
    psi = Y.copy()
    bare = np.zeros_like(X)
    for (xi, yi, a, L, hk) in ISLANDS:
        xp, yp = X - xi, Y - yi
        r2 = np.maximum(xp * xp + yp * yp, 1e-6)
        aeff = np.where(xp <= 0, a, a * np.clip(1 - np.clip(xp, 0, None) / L, 0, 1) ** 0.8)
        psi = psi - yp * np.minimum(aeff * aeff / r2, 1.0)
        bare = np.maximum(bare, tk.smoothstep(1.0, 0.8, np.sqrt(r2) / np.maximum(aeff * 1.35, 1e-3)))
    return psi, bare


def field(X, Y):
    """Irregular E-W blob, streaky at its ends: 1 inside, 0 outside; d ~ 1 at its edge."""
    n = c5.fbm2(np.asarray(X) / 60.0, np.asarray(Y) / 10.0, 1.0, 3, 5)
    n2 = c5.fbm2(np.asarray(X) / 28.0, np.asarray(Y) / 28.0, 1.0, 2, 6)
    d = np.hypot(np.asarray(X) / 84.0, np.asarray(Y) / 74.0) + 0.24 * (n - 0.5) + 0.08 * (n2 - 0.5)
    return d


def trace(y0, step=4.6):
    """Streamline from the west edge at latitude y0, integrated through the flow (velocity = grad psi rotated)."""
    p = np.array([-86.0, y0])
    pts = [p.copy()]
    e = 0.5
    for _ in range(80):
        gx = (flow(p[0] + e, p[1])[0] - flow(p[0] - e, p[1])[0]) / (2 * e)
        gy = (flow(p[0], p[1] + e)[0] - flow(p[0], p[1] - e)[0]) / (2 * e)
        v = np.array([gy, -gx])
        v = v / max(np.linalg.norm(v), 1e-6)
        p = p + v * step
        pts.append(p.copy())
        if p[0] > 86:
            break
    return np.array(pts)


def dunes_mesh():
    """Ridges as BLENDED relief ('blend_zw'): uv u runs along each ridge run (0..1), v across its profile, and the
    strip texture's alpha is 0 at both feet and at both ends - so whatever the ground height, no side or end shows
    as a wall (rough-ground rule)."""
    ms = []
    k = 0
    for y0 in np.arange(-71.5, 72.0, SPACING):
        path = trace(y0 + 2.0)
        X, Y = path[:, 0], path[:, 1]
        psi, bare = flow(X, Y)
        d = field(X, Y)
        brk = tk.smoothstep(0.24, 0.40, c5.fbm2(X / 45.0, np.full_like(X, k * 3.7), 1.0, 2, 17))
        tp = tk.smoothstep(0.96, 0.70, d) * (1 - bare) * brk
        tp = tp * (0.85 + 0.3 * c5.fbm2(X / 20.0, np.full_like(X, k * 1.3), 1.0, 2, 18))
        idx = np.where(tp > 0.03)[0]
        if len(idx):
            for r in np.split(idx, np.where(np.diff(idx) > 1)[0] + 1):
                lo, hi = max(r[0] - 1, 0), min(r[-1] + 1, len(path) - 1)
                if hi - lo < 3:
                    continue
                rows = np.arange(lo, hi + 1)
                m = c5.strip(path[rows], PROFILE, np.clip(tp[rows], 0, 1))
                K = len(PROFILE)
                L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path[rows], axis=0), axis=1))])
                u = np.repeat(L / L[-1], K)
                v = np.tile(PROF_V, len(rows))
                m.uv = np.stack([u, 0.5 + 0.5 * v], 1)          # bottom half of the atlas
                ms.append(m)
        k += 1
    return mk.merge(ms).smooth_normals()


def knolls_mesh():
    ms = []
    for (xi, yi, a, L, hk) in ISLANDS:
        def h(X, Y, R, TH, a=a, hk=hk):
            rr = R / a
            n = c5.fbm2(X / 6.0, Y / 6.0, 1.0, 3, 7)
            return (hk + 1.0) * np.clip(1 - rr * rr, 0, 1) ** 0.6 + 0.6 * (n - 0.5) * (rr < 1) - 4.0 * tk.smoothstep(0.9, 1.3, rr)
        m = c5.polar_field(list(a * np.array([0.2, 0.4, 0.6, 0.75, 0.88, 1.0, 1.15, 1.3])), 22, h, cx=xi, cy=yi)
        c5.atlas(m, 0.5, 1.0, 0.0, 0.5)                    # top-right: radial knoll texture (alpha 0 at the rim)
        ms.append(m)
    return mk.merge(ms).smooth_normals()


def ridge_rgba(w, h):
    yy, xx = (np.mgrid[0:h, 0:w] + 0.5)
    u = xx / w                       # along the ridge
    v = yy / h                       # across: 0 = one foot, 0.5 = crest, 1 = other foot
    n = c5.fbm2(u * 40.0, v * 3.0, 1.0, 3, 21)
    c = 1 - np.abs(v - 0.5) * 2      # 1 at the crest
    col = c5.ramp2(c * 0.8 + 0.2 * n, [(0.0, SAND_RGB[2]), (0.5, SAND_RGB[1]), (1.0, '#2c2219')])
    a = tk.smoothstep(0.05, 0.3, c) * tk.smoothstep(0.0, 0.22 - 0.12 * c, u) * tk.smoothstep(1.0, 0.78 + 0.12 * c, u) * 0.97   # pointed, faded ends
    return c5.rgba(col, a)


def knoll_rgba(w, h):
    yy, xx = (np.mgrid[0:h, 0:w] + 0.5)
    U, V = xx / w * 2 - 1, yy / h * 2 - 1
    r = np.hypot(U, V) * 1.3        # polar_field uv spans 1.3 radii
    n = c5.fbm2(U * 6, V * 6, 1.0, 3, 7)
    col = c5.ramp2(n, [(0.0, '#b29a70'), (0.5, '#c8b088'), (1.0, '#dccaa4')])
    col = c5.mix2(col, np.broadcast_to(tk.C(SAND_RGB[1]), col.shape), tk.smoothstep(0.85, 1.1, r))
    a = tk.smoothstep(1.25, 0.95, r)
    return c5.rgba(col, a)


def sand_texture(size=256, E=88.0):
    X, Y = c5.texel_world(size, E, E)
    psi, bare = flow(X, Y)
    d = field(X, Y)
    n = c5.fbm2(X / 25.0, psi / 3.0, 1.0, 3, 23)
    col = c5.ramp2(n, [(0.0, SAND_RGB[0]), (0.5, SAND_RGB[1]), (1.0, SAND_RGB[2])])
    col = c5.mix2(col, c5.ramp2(n, [(0.0, '#6a5640'), (1.0, '#7e6a50')]), 0.7 * bare)      # paler debris in the wakes
    a = tk.smoothstep(1.0, 0.5, d) ** 0.7 * 0.94
    a *= tk.smoothstep(E, E - 8.0, np.maximum(np.abs(X), np.abs(Y)))                        # never at the sheet edge
    return c5.rgba(col, a)


def build():
    dm = dunes_mesh()
    km = knolls_mesh()
    # review 2026-11-13 (r6-3d): sand decal at z 2.5 (was 0.8) - flat plots rise up to 2 above their centre
    sand = c5.decal_sheet(88.0, 88.0, 13, 13, lambda X, Y: np.full(X.shape, 2.5))
    c5.atlas(sand, 0.0, 0.5, 0.0, 0.5)
    atl = np.zeros((512, 512, 4))
    atl[:256, :256] = sand_texture(256)
    atl[:256, 256:] = knoll_rgba(256, 256)
    atl[256:, :] = ridge_rgba(512, 256)
    parts = [nifkit.Part('sand', sand, NAME + '_fx.dds', kind='blend'),
             nifkit.Part('dunes', dm, NAME + '_fx.dds', kind='blend_zw'),
             nifkit.Part('knolls', km, NAME + '_fx.dds', kind='blend_zw')]
    print(mk.budget([dm, km, sand]))
    for old in (NAME + '.dds', NAME + '.png'):
        pth = os.path.join(os.path.dirname(HERE), 'out', NAME, old)
        if os.path.exists(pth):
            os.remove(pth)
    d = landmark.finish(NAME, parts, {NAME + '_fx.dds': (atl, 'dxt5')}, terrain='titan', refs=['uluru'])
    c5.button(NAME, 'titan', target=(-5.0, 5.0, 0.0), dist=230.0, pitch=50.0)
    c5.write_notes(NAME,
                   'dune height (crests 5.2 units; real ones are ~100 m on 2 km spacing) and darkness: near-black brown ridges on a dark sand patch, thirteen evenly spaced ridges streaming round two bright ice knolls with teardrop gaps, so wind direction and pattern read',
                   'no opaque ground at all: the interdune sand is a soft-edged blended decal and each dune a separate ribbon that dives into it, so nothing can show a straight edge; the orange haze was dropped (it drew as an orange ring in the game)',
                   'how the soft dark patch sits on the mod\'s teal / orange / blue titan.dds tiles, and whether the ridges\' ends, diving to -6, stay hidden on uneven ground')
    return d


if __name__ == '__main__':
    build()
