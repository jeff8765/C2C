# -*- coding: utf-8 -*-
"""Triton's geysers: pink nitrogen ice, dimpled like the skin of a melon; dark plumes climb straight up, then the wind takes them
all the same way, over the dark fans of soot they have already laid down."""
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

NAME = 'hz_nw_triton_geysers'
TERRAINS = ['triton']
WIND = 16.0                                     # degrees: the direction every streamer and every fan points to
# vents with a living plume: x, y, height of the column, length and end width of the streamer
VENTS = [(-54, -16, 54, 92, 36), (-18, -46, 45, 84, 32), (6, 4, 58, 76, 38)]
# fans on the ice: x, y, length, half width at the end, strength
FANS = [(-54, -16, 78, 12.0, 1.0), (-18, -46, 78, 12.0, 1.0), (6, 4, 68, 11.0, 1.0), (-60, 8, 46, 5.6, 0.80), (-46, -40, 42, 5.4, 0.80), (28, -22, 50, 7.4, 0.90),
        (10, -64, 38, 5.0, 0.75), (46, 0, 32, 4.4, 0.65), (-10, -14, 30, 3.8, 0.6), (40, -46, 34, 4.6, 0.7)]


def plume_picture(n=256, seed=9):
    """Column and streamer: v = 1 at the vent, 0 where the last soot has thinned out. The column boils, the streamer is combed out."""
    y, x = np.mgrid[0:n, 0:n] / float(n)
    t = 1 - y
    k = sstep(0.28, 0.50, t)                                                                         # 0 in the column, 1 in the streamer
    u = (x - 0.5) * 2 + (0.22 * (1 - k) + 0.10 * k) * fbm(x * 0.7, y * 1.6, 8.0, 4, seed)
    boil = billow(x * 0.42, y * 1.7, 10.0, 5, seed + 3) * 0.5 + 0.5
    column = np.exp(-(np.abs(u) / (0.30 + 0.24 * np.clip(t / 0.4, 0, 1))) ** 2.0) * (0.62 + 0.62 * boil)
    threads = 0.70 + 0.70 * fbm(u * 2.0, t * 0.55, 3.0, 4, seed + 5) + 0.34 * fbm(u * 0.7, t * 2.2, 3.6, 3, seed + 6)
    out = np.clip((t - 0.42) / 0.58, 0, 1)
    comb = np.exp(-(np.abs(u - 0.08) / 0.52) ** 2.0) * np.clip(threads, 0, 1.2) * np.clip(1 - out ** 1.5, 0, 1)
    a = (1.10 * column * (1 - k) + 1.05 * comb * k) * sstep(0.0, 0.015, t) * sstep(1.0, 0.72, np.abs((x - 0.5) * 2))
    h = ndi.gaussian_filter(column * (1 - k) + comb * k, 2.0)
    gy, gx = np.gradient(h * 26)
    lit = np.clip(0.215 - 0.12 * gx + 0.08 * gy + 0.17 * k * out + 0.08 * (boil - 0.5), 0.09, 0.52)
    rgb = lit[..., None] * np.array([1.12, 0.95, 1.00])
    return np.concatenate([np.clip(rgb, 0, 1), np.clip(a, 0, 0.95)[..., None]], -1)


def build(n=768):
    L = Land(n, 180, 301)
    X, Y = L.X, L.Y
    q = math.radians(WIND)
    cw, sw = math.cos(q), math.sin(q)
    # ---- melon skin in the north, the smooth polar cap in the south with a scalloped shore between them
    wx, wy = warp(X, Y, 4.0, 1 / 20.0, 5, 4)
    cap = sstep(8, -6, Y - 16 + 0.28 * X + 26 * L.noise(34, 4, 1))
    f1, f2, cid = cells(wx, wy, 1 / 13.5, 6, 0.95)
    g1, g2, cid2 = cells(wx, wy, 1 / 8.0, 7, 0.9)
    dim = -2.5 * np.clip(1 - (f1 / (0.44 + 0.16 * cid)) ** 2.2, 0, 1) + 1.5 * np.exp(-((f2 - f1) / 0.15) ** 2) + 0.6 * np.exp(-((f1 - 0.50) / 0.09) ** 2)
    dim2 = -1.5 * np.clip(1 - (g1 / 0.5) ** 2.0, 0, 1) + 0.7 * np.exp(-((g2 - g1) / 0.14) ** 2)
    skin = dim * 0.85 + 0.35 * dim2
    smooth = 0.7 * L.noise(22, 5, 2) + 0.8 * (L.ridges(18, 5, 3) - 0.45) + 0.32 * dim2 * sstep(-0.1, 0.4, L.noise(24, 3, 4))
    G = skin * (1 - cap) + (smooth + 0.6) * cap + 0.25 * L.noise(4, 4, 5)
    edge = np.clip(1 - np.abs(cap - 0.5) / 0.5, 0, 1)
    G = G + 0.8 * edge * cap
    # a double ridge (a sulcus) that wanders through the melon skin
    s1 = 100 - crest(wx, wy, smooth_line([(-30, 88), (-14, 62), (10, 50), (34, 26), (62, 20), (90, 4)], 50), np.full(50, 100.0), 1.0, 1.0, 0.0)
    G = G * (1 - 0.75 * np.exp(-(s1 / 3.6) ** 2)) + (1 - 0.6 * cap) * (1.7 * np.exp(-((s1 - 1.7) / 0.9) ** 2) * (0.7 + 0.5 * L.noise(9, 3, 8)) - 0.6 * np.exp(-(s1 / 0.8) ** 2))
    # ---- vents and the soot that blows off them
    soot, core = np.zeros(X.shape), np.zeros(X.shape)
    for i, (px, py, ln, wd, st) in enumerate(FANS):
        a0, b0 = (X - px) * cw + (Y - py) * sw, -(X - px) * sw + (Y - py) * cw
        t = a0 / ln
        b0 = b0 + 1.1 * fbm(a0, b0 * 0, 1 / 12.0, 3, 600 + i)
        w = 0.9 + (wd - 0.9) * np.clip(t, 0, 1.2) ** 0.8
        streak = 0.98 + 0.62 * fbm(a0 / 9.0, b0, 1 / 2.6, 4, 620 + i)
        fan = np.exp(-(np.abs(b0) / w) ** 2.6) * sstep(-0.03, 0.03, t) * np.clip(1 - t, 0, 1) ** 0.55 * np.clip(streak, 0, 1.2)
        soot = 1 - (1 - soot) * (1 - np.clip(0.95 * st * fan, 0, 1))
        r = np.hypot(X - px, Y - py) * (1 + 0.15 * L.noise(4, 3, 640))
        pr = 0.7 + 1.1 * st if i < len(VENTS) else 0.6 + 0.7 * st
        G = G + 0.9 * st * np.exp(-((r - pr * 1.4) / (0.8 * pr)) ** 2) - 1.8 * st * sstep(pr, pr * 0.3, r)
        core = np.maximum(core, sstep(pr * 2.2, pr * 0.6, r) * (0.55 + 0.45 * st))
    ins = L.outline(89, 0.14, 1 / 28.0)
    ks.seat(L, G, ins, 27, hi=7.6, top=3.0, low=-12, rise=0.20, curve=0.010, k=0.88)
    # ---- colours: salmon and cream frost, blue-grey in the hollows of the melon
    pink = lerp('#f8e9e3', '#e8c8c0', 0.5 + 0.9 * L.noise(24, 5, 9))
    pink = lerp(pink, '#fbf3ee', 0.65 * sstep(0.05, 0.5, L.noise(15, 5, 10)))
    melon = lerp('#d6c6c2', '#f0e2dc', sstep(-2.4, 1.6, skin + 0.8 * L.noise(6, 4, 11)))
    melon = lerp(melon, '#b4b8c2', 0.50 * sstep(-0.4, -2.2, skin))
    col = lerp(melon, pink, cap)
    col = lerp(col, '#f8efe9', 0.55 * edge * cap)
    col = tint(col, 1 + 0.08 * L.photo('ice', 42) + 0.06 * L.photo('frost', 30) + 0.05 * L.photo('crag', 34))
    drift = fbm((X * cw + Y * sw) / 3.0, -X * sw + Y * cw, 1 / 10.0, 5, 77)                             # the frost ends in tongues drawn out by the wind
    col = lerp(ks.ground(L, 'triton'), col, sstep(-0.30, 0.40, (ins - 27) / 24 + 1.15 * drift))
    col = lerp(col, '#3f3339', 0.94 * soot * sstep(3, 18, ins))
    col = lerp(col, '#2c2327', 0.85 * core)
    col = tint(col, 1 + 0.12 * np.clip(L.cavity(1.1) / 0.5, -1.4, 1))
    parts, tex = L.finish(NAME, col, nvert=2700, ambient=0.54, ao_strength=0.6, ao_radius=8, elevation=32,
                          sky=(0.96, 0.98, 1.08), sun=(1.05, 1.0, 0.95), sun_soft=0.07)
    # ---- the plumes
    ms = []
    for px, py, hh, ln, wd in VENTS:
        s = np.linspace(0, 1, 7)
        up = np.stack([px + 1.1 * np.sin(s * 5 + px), py + 0 * s, 1.0 + hh * s], 1)
        a = np.linspace(0, 1, 7)[1:]
        r = 13.0
        x1 = up[-1, 0]
        bend = np.stack([x1 + r * (1 - np.cos(a * math.pi / 2)) * cw, py + r * (1 - np.cos(a * math.pi / 2)) * sw, 1.0 + hh + r * np.sin(a * math.pi / 2)], 1)
        b = np.linspace(0, 1, 9)[1:]
        tail = np.stack([bend[-1, 0] + ln * b * cw, bend[-1, 1] + ln * b * sw, bend[-1, 2] + 1.6 * np.sin(b * 5) + 3.0 * b], 1)
        w = np.r_[7.5 + 8.5 * s, 16.0 + 5.0 * a, 21.0 + (wd - 21.0) * b ** 0.8]
        ms.append(ex.ribbon(np.vstack([up, bend, tail]), w))
    m = mk.merge(ms)
    m.n = np.tile([0.0, 0.0, 1.0], (len(m.v), 1))
    parts.append(nifkit.Part('plumes', m, 'hz_v2_triton.dds', kind='blend', double_sided=True))
    tex['hz_v2_triton.dds'] = (plume_picture(), 'dxt5')
    return parts, tex


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
