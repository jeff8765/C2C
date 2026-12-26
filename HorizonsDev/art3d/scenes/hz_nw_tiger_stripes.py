# -*- coding: utf-8 -*-
"""Tiger Stripes of Enceladus (Enceladus, terrain ENCELADUS) - four parallel blue fractures with thin vapour jets.

Rework 4 (21:45, after in-game frames: jets invisible, ridges like pale capsules): the stripes are now 'blend_zw'
relief on the shared atlas whose alpha is 0 on the low flanks and at both ends (no sides, no capsule ends; one texture); ridges lower and broader (crest
3.4, flanks wide), ends die away over 32 percent of each stripe, the blue-green fracture line strengthened; jets
(r6-3d's recipe, 22:00): six jets, two crossed cards each (+-35 deg), 9 -> 42 units wide, 70-90 tall, alpha ~0.85 over
the lower two thirds, tinted blue (#bfe8ff core, #6fa8d8 edges) to separate from the cream ice, emissive 0.35.
Rework 3 (2026-11-13 evening, after the first IN-GAME pictures: the spray curtains and tall jets stacked into what
looked like a glass tower). Now everything solid hugs the ground and the jets are thin and faint:
* 'stripes' (opaque): four gently bowed fractures 36 units apart, of different lengths (132-166 units) like the real
  Alexandria, Cairo, Baghdad and Damascus sulci. Each is a low ribbon: a shallow groove (floor 2.8) between two
  flanking ridges only 3.8 units high, whose outer flanks slope down to -34 under the ground and are painted with
  tk.flat_look so they render like the flat ice round them; tapering into the ground at both ends. Baked 512 DXT1:
  blue-green groove and inner walls (the enhanced-colour look that makes them readable), white outer flanks.
* 'frost' (blend, z 2.5): brilliant white ice (the low icy rise) with fine grooves parallel to the stripes and a faint
  blue-green fallout halo, soft-edged, fading to 0 well inside the plot (hard 0 in the outer 8 units of the sheet).
* 'jets' (blend, double-sided): eight thin vapour jets, one camera-facing card each (3 units wide at the vent,
  12 at the top, 34-62 units tall), at most 60 percent opaque and fading to nothing - no curtains, no crossed cards.
  Written north to south (far to near).
'frost' and 'jets' share one 512 DXT5 atlas (frost left half, jet top-right); 2 textures.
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

NAME = 'hz_nw_tiger_stripes'
YS = [-54.0, -18.0, 18.0, 54.0]
XEND = 84.0
BOW = 9.0
PROFILE = [(-30.0, -34.0), (-16.0, 0.5), (-10.0, 2.6), (-5.5, 3.3), (-3.0, 3.4), (-1.4, 3.0), (0.0, 2.8),
           (1.4, 3.0), (3.0, 3.4), (5.5, 3.3), (10.0, 2.6), (16.0, 0.5), (30.0, -34.0)]   # low, broad (rework 4)   # outer flanks slope to -34 (rough-ground rule)
EXTENT = [(-70.0, 62.0), (-86.0, 80.0), (-80.0, 86.0), (-60.0, 76.0)]      # stripes of different lengths
JETS = [(0, -0.3, 46), (1, -0.15, 62), (1, 0.45, 44), (2, 0.05, 56), (3, -0.25, 50), (3, 0.4, 36)]          # (stripe, x / XEND, height)


def centre_y(k, x):
    return YS[k] + BOW * (1 - (x / XEND) ** 2) - BOW * 0.5 + 3.0 * np.sin(x / 37.0 + k)


def stripes_mesh():
    ms = []
    for k in range(4):
        x0, x1 = EXTENT[k]
        x = np.linspace(x0, x1, 44)
        x = x + 0.6 * k * np.sin(x)         # tiny irregularity
        path = np.stack([x, centre_y(k, x)], 1)
        t = (x - x0) / (x1 - x0)
        tp = tk.smoothstep(0.0, 0.28, t) * tk.smoothstep(1.0, 0.72, t)      # ends die away into the ice
        sm = c5.strip(path, PROFILE, None)
        # taper only the part above the ground: crest heights x tp, the buried flank points stay at -34, so the
        # ridge sinks under the frost decal (z 2.5) gradually instead of shrinking into a capsule
        ph = np.array([q[1] for q in PROFILE])
        zz = np.where(ph[None, :] > 0, ph[None, :] * tp[:, None], ph[None, :])
        sink = 40.0 * (tk.smoothstep(0.1, 0.0, t) + tk.smoothstep(0.9, 1.0, t))     # the very ends dive under: no end face
        zz = np.maximum(zz - sink[:, None], -34.0)
        sm.v[:, 2] = zz.ravel()
        # narrow to a point at both ends and break the long straight edges with noise (+-3 units)
        K = len(PROFILE)
        vv = sm.v.reshape(len(path), K, 3)
        wob = 1.0 + 0.25 * (c5.fbm2(np.repeat(x, K).reshape(-1, K) / 9.0, np.tile(np.arange(K), (len(x), 1)) * 1.7 + 10 * k, 1.0, 2, 41) - 0.5)
        wsc = (0.55 + 0.45 * tp)[:, None] * wob
        vv[:, :, 0] = path[:, None, 0] + (vv[:, :, 0] - path[:, None, 0]) * wsc
        vv[:, :, 1] = path[:, None, 1] + (vv[:, :, 1] - path[:, None, 1]) * wsc
        sm.v = vv.reshape(-1, 3)
        # strip uv for the blended version: u along the stripe, v across the profile (bottom-right atlas quadrant)
        offs = np.array([q[0] for q in PROFILE])
        v = (offs + 30.0) / 60.0
        sm.uv = np.stack([np.repeat(t, K), np.tile(v, len(path))], 1)
        c5.atlas(sm, 0.5, 1.0, 0.5, 1.0)
        ms.append(sm)
    m = mk.merge(ms)
    return m.smooth_normals()


def stripe_rgba(w, h):
    """Strip texture: columns = along the stripe (u), rows = across the profile (v; 0.5 = the fracture line).
    Alpha 0 wherever the profile is near or below the ground (|offset| >= 10 of 30) and at both ends, so the stripes
    have no sides or ends that could stand up when the plot lies low (rework 4, as Shangri-La's dunes)."""
    yy, xx = (np.mgrid[0:h, 0:w] + 0.5)
    u = xx / w
    off = (yy / h) * 60.0 - 30.0
    a_ = np.abs(off)
    n = c5.fbm2(u * 30.0, off / 2.0, 1.0, 3, 7)
    col = c5.ramp2(n, [(0.0, '#e4e6e0'), (1.0, '#f4f5f0')])
    col = c5.mix2(col, c5.ramp2(n, [(0.0, '#3f8e8e'), (0.5, '#5aa8a6'), (1.0, '#78bebb')]), tk.smoothstep(5.0, 2.6, a_))
    col = c5.mix2(col, c5.ramp2(n, [(0.0, '#2a6e70'), (1.0, '#3e8486')]), tk.smoothstep(1.4, 0.2, a_))
    a = tk.smoothstep(10.0, 5.5, a_ + 2.0 * (n - 0.5)) * tk.smoothstep(0.0, 0.22, u) * tk.smoothstep(1.0, 0.78, u)
    return c5.rgba(col, a * 0.97)


def dist_to_stripe(X, Y):
    d = np.full(np.shape(X), 1e9)
    for k in range(4):
        d = np.minimum(d, np.abs(Y - centre_y(k, X)))
    return d


def stripes_shader_factory(m):
    probe = tk.HeightProbe(m, res=256)

    def shader(S):
        P, N = S['P'], S['N']
        d = dist_to_stripe(P[:, 0], P[:, 1])
        n = tk.fbm(P, 1 / 5.0, 3, 7)
        fract = tk.ramp(n, [(0.0, '#3f8e8e'), (0.5, '#5aa8a6'), (1.0, '#78bebb')])     # blue-green fracture, strong
        flank = tk.flat_look(tk.ramp(n, [(0.0, '#e2e2d6'), (1.0, '#f0efe6')]), N, 1.0)    # renders like the flat ice
        col = tk.mix(fract, flank, tk.smoothstep(2.6, 5.0, d))
        col = tk.mix(col, tk.ramp(n, [(0.0, '#2a6e70'), (1.0, '#3e8486')]), tk.smoothstep(1.4, 0.2, d))   # dark floor line
        ao = probe.ao(P, N, radius=14.0, dirs=8, steps=6)
        return col * (0.68 + 0.32 * ao)[:, None]
    return shader


def frost_rgba(size_w, size_h):
    yy, xx = (np.mgrid[0:size_h, 0:size_w] + 0.5)
    X = (xx / size_w - 0.5) * 2 * 88.0
    Y = (0.5 - yy / size_h) * 2 * 88.0
    d = dist_to_stripe(X, Y)
    n = c5.fbm2(X / 30.0, Y / 30.0, 1.0, 3, 3)
    # fine grooves parallel to the stripes: phase = distance to the nearest stripe
    g = 0.5 + 0.5 * np.sin(d * 1.3 + 4 * c5.fbm2(X / 15.0, Y / 6.0, 1.0, 2, 4))
    col = c5.ramp2(n, [(0.0, '#eef2f4'), (1.0, '#fbfdff')]) * (0.95 + 0.05 * g)[..., None]
    halo = np.exp(-(d / 11.0) ** 2)
    col = c5.mix2(col, np.broadcast_to(tk.C('#c4e4e2'), col.shape), 0.55 * halo)
    rr = (np.abs(X / 88.0) ** 3 + np.abs(Y / 88.0) ** 3) ** (1 / 3.0) + 0.12 * (n - 0.5)
    a = tk.smoothstep(0.92, 0.55, rr) * 0.9
    a *= tk.smoothstep(88.0, 80.0, np.maximum(np.abs(X), np.abs(Y)))          # never at the sheet edge
    return c5.rgba(col, a)


def jet_rgba(size_w, size_h):
    yy, xx = (np.mgrid[0:size_h, 0:size_w] + 0.5)
    u = xx / size_w
    s = 1 - yy / size_h                      # 0 at the vent (bottom row), 1 at the top
    streak = c5.fbm2(u * 7.0, s * 1.6, 1.0, 4, 9)
    wid = 0.22 + 0.18 * s
    across = np.exp(-((u - 0.5) / wid) ** 2)
    a = across * (0.75 + 0.25 * streak) * tk.smoothstep(1.0, 0.62, s) * tk.smoothstep(0.0, 0.03, s) * 0.9   # dense to 2/3
    a *= tk.smoothstep(0.0, 0.04, u) * tk.smoothstep(1.0, 0.96, u)
    # bright core, cool blue-grey sides: the column keeps some form against white ground
    core = np.exp(-((u - 0.5) / (0.6 * wid)) ** 2)
    col = c5.mix2(np.broadcast_to(tk.C('#6fa8d8'), a.shape + (3,)), np.broadcast_to(tk.C('#bfe8ff'), a.shape + (3,)), np.clip(core * 0.9 + 0.2 * streak, 0, 1))
    return c5.rgba(col, np.clip(a, 0, 0.88))


def curtain_rgba(size_w, size_h, seed=5):
    yy, xx = (np.mgrid[0:size_h, 0:size_w] + 0.5)
    u = xx / size_w
    s = 1 - yy / size_h
    rng = np.random.RandomState(seed)
    a = np.zeros(u.shape)
    lum = np.zeros(u.shape)
    for _ in range(16):                       # individual jets in the curtain
        uc, top, w0 = rng.uniform(0.04, 0.96), rng.uniform(0.35, 1.0), rng.uniform(0.012, 0.028)
        w = w0 + 0.05 * s
        col_a = np.exp(-((u - uc) / w) ** 2) * np.clip(1 - s / top, 0, 1) ** 1.2
        a = np.maximum(a, col_a)
        lum = np.maximum(lum, np.exp(-((u - uc) / (0.5 * w)) ** 2) * np.clip(1 - s / top, 0, 1))
    streak = c5.fbm2(u * 30.0, s * 2.0, 1.0, 3, 12)
    sheet = tk.smoothstep(0.25, 0.0, s) * 0.55                 # continuous low spray along the fracture
    a = np.maximum(a * (0.55 + 0.45 * streak), sheet * (0.6 + 0.4 * streak))
    a *= tk.smoothstep(0.0, 0.06, u) * tk.smoothstep(1.0, 0.94, u) * tk.smoothstep(0.0, 0.03, s)
    col = c5.mix2(np.broadcast_to(tk.C('#8aa6c2'), a.shape + (3,)), np.broadcast_to(tk.C('#f4f9ff'), a.shape + (3,)), np.clip(lum * 0.8 + 0.3 * streak, 0, 1))
    return c5.rgba(col, np.clip(a * 1.0, 0, 0.92))


def curtain_mesh(k, x0, x1, h, n=8):
    x = np.linspace(x0, x1, n + 1)
    y = centre_y(k, x)
    v, uv, f = [], [], []
    for i in range(n + 1):
        uu = i / n
        v += [[x[i], y[i], 1.5], [x[i], y[i], 1.5 + h]]
        uv += [[uu, 1.0], [uu, 0.0]]
    for i in range(n):
        a = 2 * i
        f += [(a, a + 2, a + 3), (a, a + 3, a + 1)]
    return mk.Mesh(np.array(v), np.array(f), uv=np.array(uv)).smooth_normals()


def jets_mesh():
    """Thin vapour jets, one camera-facing card each (a second, crossed card would be seen edge-on as a hard line);
    written north to south (far to near)."""
    rng = np.random.RandomState(4)
    items = []
    for (k, xf, h) in JETS:
        x = xf * XEND
        y = centre_y(k, x)
        hh = 70.0 + 20.0 * (h - 34.0) / 28.0
        lean = (rng.uniform(-4, 4), rng.uniform(-2, 2))
        for ang in (-35.0, 35.0):                          # two crossed cards, neither edge-on to the camera
            cm = c5.card(9.0, 42.0, hh, rows=5, z0=2.6, lean=lean)
            cm.rotate_z(ang)
            cm.translate(x, y, 0.0)
            c5.atlas(cm, 0.5, 1.0, 0.0, 0.5)
            items.append((y, cm))
    items.sort(key=lambda it: -it[0])
    return mk.merge([m for _, m in items])


def build():
    m = stripes_mesh()
    # review 2026-11-13 (r6-3d): frost decal at z 2.5 (was 0.8) - flat plots rise up to 2 above their centre
    frost = c5.decal_sheet(88.0, 88.0, 17, 17, lambda X, Y: np.full(X.shape, 2.5))
    c5.atlas(frost, 0.0, 0.5, 0.0, 1.0)
    jets = jets_mesh()
    atl = np.concatenate([frost_rgba(256, 512), np.concatenate([jet_rgba(256, 256), stripe_rgba(256, 256)], 0)], 1)
    for old in (NAME + '.dds', NAME + '.png'):
        pth = os.path.join(os.path.dirname(HERE), 'out', NAME, old)
        if os.path.exists(pth):
            os.remove(pth)
    parts = [nifkit.Part('stripes', m, NAME + '_fx.dds', kind='blend_zw'),
             nifkit.Part('frost', frost, NAME + '_fx.dds', kind='blend', emissive=(0.06, 0.06, 0.06)),
             nifkit.Part('jets', jets, NAME + '_fx.dds', kind='blend', double_sided=True, emissive=(0.35, 0.37, 0.4))]
    print(mk.budget([m, frost, jets]))
    d = landmark.finish(NAME, parts, {NAME + '_fx.dds': (atl, 'dxt5')},
                        terrain='enceladus', refs=['uluru'])
    c5.button(NAME, 'enceladus', target=(0.0, 0.0, 12.0), dist=260.0, pitch=45.0)
    c5.write_notes(NAME,
                   'the fractures are tinted blue-green as in the enhanced-colour Cassini mosaics and the ground is brightened to snow-white over the cream terrain; the jets are visible at all (the real ones show only backlit), but kept thin (3-12 units) and at most 60 percent opaque',
                   'jets are single translucent cards (static), invisible from straight above; the solid part is low (ridges 3.8 units) with flanks painted to render like the flat ice, so the relief is subtle - the colour of the grooves carries the landmark',
                   'whether the blended jets sort well against units and the white frost decal in the engine, and how bright the emissive spray looks under the game\'s lighting and fog of war')
    return d


if __name__ == '__main__':
    build()
