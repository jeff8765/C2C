# -*- coding: utf-8 -*-
"""Tiger Stripes, Enceladus: four long cracks in white ice, blue along their lips, and curtains of ice jets standing over them."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import nifkit             # noqa: E402
import meshkit as mk      # noqa: E402
import extras as ex       # noqa: E402
import importlib          # noqa: E402
import k_space            # noqa: E402
ks = importlib.reload(k_space)        # the pool may still hold an older one in memory

NAME = 'hz_nw_tiger_stripes'
TERRAINS = ['enceladus']
# Alexandria, Cairo, Baghdad, Damascus: they run from the lower left to the upper right, across the sunlight
STRIPES = [[(-74, -12), (-62, 4), (-52, 24), (-41, 44), (-26, 58)],
           [(-54, -50), (-41, -29), (-26, -6), (-13, 20), (-2, 44), (14, 64)],
           [(-22, -66), (-9, -43), (5, -18), (18, 6), (30, 30), (46, 48)],
           [(22, -62), (33, -39), (45, -18), (56, 4), (71, 20)]]
JETS = [(6, 72), (9, 92), (9, 96), (6, 76)]         # how many stand on each crack, how high


def jet_sheet(n=256, seed=5):
    """Four jets side by side (u = 0 .. 1/4 .. 1): v = 1 at the crack, 0 high up; a white core in a blue veil, in streaks."""
    out = []
    for i, (spread, dens, core_w) in enumerate(((0.46, 1.00, 0.26), (0.78, 0.62, 0.20), (0.60, 0.85, 0.34), (0.36, 0.80, 0.40))):
        y, x = np.mgrid[0:n, 0:n // 4]
        t, u = 1 - y / float(n), (x + 0.5) / (n / 8.0) - 1
        u = u + 0.10 * fbm(t * 0 + 3.1 * i, t, 3.0, 3, seed + i) * t
        wd = 0.10 + spread * t ** 1.1
        core = np.exp(-(np.abs(u) / (core_w * wd)) ** 1.6)
        veil = np.exp(-(np.abs(u) / (0.80 * wd)) ** 2.2)
        fib = 0.62 + 0.9 * fbm(u / wd * 1.5 + 7 * i, t * 0.5, 2.8, 4, seed + 20 + i)
        a = dens * (0.95 * core * (1 - 0.5 * t) + 1.25 * veil * np.clip(fib, 0.15, 1.1)) * sstep(0.0, 0.025, t) * np.clip(1 - t, 0, 1) ** 0.60 * sstep(1.0, 0.80, np.abs(u))
        k = np.clip(core * (1.15 - 0.9 * t), 0, 1)[..., None]
        rgb = np.array([0.24, 0.55, 0.86]) * (1 - k) + np.array([0.95, 0.99, 1.0]) * k
        out.append(np.concatenate([rgb, np.clip(a, 0, 1)[..., None]], -1))
    return np.concatenate(out, 1)


def build(n=768):
    L = Land(n, 180, 291)
    X, Y = L.X, L.Y
    wx, wy = warp(X, Y, 1.8, 1 / 16.0, 5, 4)
    lines = [smooth_line(p, 60) for p in STRIPES]
    d, taper = np.full(X.shape, 1e3), np.zeros(X.shape)
    for ln in lines:
        e = 100 - crest(wx, wy, ln, np.full(len(ln), 100.0), 1.0, 1.0, 0.0)
        gx, gy = ln[-1][0] - ln[0][0], ln[-1][1] - ln[0][1]
        t = np.clip(((X - ln[0][0]) * gx + (Y - ln[0][1]) * gy) / (gx * gx + gy * gy), 0, 1)
        taper = np.where(e < d, sstep(0.0, 0.12, t) * sstep(1.0, 0.88, t), taper)
        d = np.minimum(d, e)
    # ---- white ground: worn folds along the stripes, a loose net of hair cracks
    q = math.radians(60)
    al, ac = wx * math.cos(q) + wy * math.sin(q), -wx * math.sin(q) + wy * math.cos(q)
    folds = ridge(al / 5.0, ac, 1 / 6.5, 4, 71) - 0.5
    G = 0.80 * folds * sstep(5, 11, d) + 0.9 * L.noise(24, 5, 1) + 0.25 * L.noise(4, 4, 2)
    f1, f2, cid = cells(X + 2.6 * L.noise(9, 4, 3), Y + 2.6 * L.noise(9, 4, 4), 1 / 15.0, 5, 1.0)
    g1, g2, _ = cells(X + 1.4 * L.noise(6, 3, 5), Y + 1.4 * L.noise(6, 3, 6), 1 / 5.6, 7, 1.0)
    hair = np.maximum(sstep(0.045, 0.010, f2 - f1) * sstep(-0.35, 0.10, L.noise(15, 3, 15)), 0.5 * sstep(0.06, 0.012, g2 - g1) * sstep(0.0, 0.35, L.noise(17, 3, 7))) * sstep(5.0, 7.5, d)
    G = G + 0.5 * (cid - 0.5) - 0.32 * hair
    # ---- the cracks: a slot between two ragged ridges, lower ridges outside them
    j = 1 + 0.45 * L.noise(7, 4, 8)
    lip = 2.7 * j * np.exp(-((d - 3.5) / 1.45) ** 2) + 1.1 * np.exp(-((d - 8.2 - 0.8 * L.noise(9, 3, 9)) / 1.1) ** 2) * sstep(-0.15, 0.25, L.noise(14, 3, 10))
    slot = -2.8 * sstep(2.3, 0.5, d + 0.35 * L.noise(4, 3, 11))
    G = G + (lip * (0.70 + 0.65 * L.ridges(5, 5, 12)) + slot) * taper
    ins = L.outline(89, 0.14, 1 / 28.0)
    ks.seat(L, G, ins, 27, hi=9.2, top=3.0, low=-12, rise=0.22, curve=0.010, k=1.30)
    # ---- colours: snow from the jets, coarse blue ice where the cracks keep it bare
    snow = lerp('#ffffff', '#eef3f5', 0.5 + 0.9 * L.noise(16, 5, 13))
    snow = tint(snow, 1 + 0.07 * L.photo('ice', 44) + 0.05 * L.photo('frost', 28))
    snow = lerp(ks.ground(L, 'enceladus'), snow, sstep(-0.30, 0.40, (ins - 26) / 22 + 1.0 * L.noise(17, 5, 17)))
    blue = np.exp(-(np.maximum(d - 1.8, 0) / 3.6) ** 1.4) * taper * (0.80 + 0.45 * L.noise(6, 4, 14))
    col = lerp(snow, '#8fcbe0', np.clip(0.92 * blue, 0, 0.94))
    col = lerp(col, '#3f97bd', 0.90 * sstep(2.7, 0.8, d + 0.4 * L.noise(5, 3, 16)) * taper)
    col = lerp(col, '#a9d2e2', 0.55 * hair)
    col = tint(col, 1 + 0.10 * np.clip(L.cavity(1.1) / 0.5, -1.4, 1))
    parts, tex = L.finish(NAME, col, nvert=2600, ambient=0.80, ao_strength=0.42, ao_radius=8, elevation=34,
                          sky=(0.88, 0.98, 1.14), sun=(1.04, 1.0, 0.93), sun_soft=0.06)
    # ---- the jets: a loose curtain of slender ones along every crack
    rng = np.random.default_rng(12)
    ms = []
    for ln, (count, tall) in zip(lines, JETS):
        for m_ in range(count):
            f = (m_ + 0.5 + 0.6 * (rng.random() - 0.5)) / count
            p0 = ln[int(round((0.10 + 0.78 * f) * (len(ln) - 1)))]
            h = tall * (0.62 + 0.38 * math.sin(math.pi * f) ** 0.7) * (0.78 + 0.34 * rng.random())
            lean = 5.0 * (rng.random() - 0.5)
            t = np.linspace(0, 1, 6)
            r = ex.ribbon(np.stack([p0[0] + lean * t ** 1.4, p0[1] + 1.5 * t, 1.5 + h * t], 1), 3.6 + (11.0 + 9.0 * rng.random()) * t ** 0.9)
            r.uv[:, 0] = (int(rng.integers(4)) + 0.04 + 0.92 * r.uv[:, 0]) / 4.0
            ms.append(r)
    m = mk.merge(ms)
    m.n = np.tile([0.0, 0.0, 1.0], (len(m.v), 1))
    parts.append(nifkit.Part('jets', m, 'hz_v2_icejet.dds', kind='blend', double_sided=True, alpha=1.0))
    tex['hz_v2_icejet.dds'] = (jet_sheet(), 'dxt5')
    return parts, tex


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
