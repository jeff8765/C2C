# -*- coding: utf-8 -*-
"""Scattered-disc object, after Eris (and its moon Dysnomia) with the dusky red of its cousins: a whole round world. A bright
plain of nitrogen frost with its polygon cells, white uplands with craters, and old red-brown country round the waist."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import k_space as ks      # noqa: E402

NAME = 'hz_bn_scattered_disc_object'
TERRAINS = ['transneptunian_space']
AT = (-30.0, 38.0, 60.0)
TURN = ks.spin(16, -20, -18)
R0 = 27.0


def build(n=768):
    m = 1024 if n >= 700 else 512
    S = ks.Stone(lambda q: np.full(q.shape[:-1], R0), turn=TURN, n=m)
    q = S.q
    lat = np.degrees(np.arcsin(np.clip(q[..., 1], -1, 1)))
    rough = fbm3(q, 5.0, 5, 41)
    # ---- the plain: a heart-shaped basin of clean frost, a little left of the middle
    w, x, y, z = S.local((0.10, 0.30, 0.95), 40)
    pl = np.full((m, m), 9.0)
    ex, ey = x + 1.6 * fbm(x, y, 0.16, 4, 51), y + 1.6 * fbm(x, y, 0.16, 4, 52)
    pl[w] = np.where(z > -26, np.minimum(np.hypot((ex + 3.0) / 8.6, (ey - 1.0) / 11.0), np.hypot((ex - 6.0) / 7.4, (ey - 4.5) / 6.4)), 9.0)
    plain = sstep(1.04, 0.95, pl)
    # ---- old red country: a broken belt round the equator, two outliers
    belt = np.exp(-((lat + 13 + 13 * fbm3(q, 1.3, 3, 33)) / 15.0) ** 2)
    red = sstep(-0.07, 0.10, 0.62 * belt - 0.40 + 0.85 * fbm3(q, 1.9, 6, 31) + 0.16 * rough)
    red = np.maximum(red, sstep(0.36, 0.52, fbm3(q, 1.9, 6, 35) + 0.06 * rough)) * (1 - plain) * sstep(74, 58, np.abs(lat))
    # ---- relief
    S.r = S.r + 0.42 * (S.noise(6.0, 6, 7, 1) - 0.45) * (1 - plain) + 0.35 * S.noise(12, 3, 8) * (1 - plain) - 0.28 * sstep(1.12, 0.90, pl)
    rng = np.random.default_rng(21)
    rim, bowl = np.zeros((m, m)), np.zeros((m, m))
    for i in range(90):
        a, c = rng.random() * 2 * math.pi, 1 - 1.25 * rng.random()
        d = np.array([math.sqrt(1 - c * c) * math.cos(a), math.sqrt(1 - c * c) * math.sin(a), c])
        k, j = (int(np.clip(v, 0, m - 1)) for v in S.pix(d))
        if pl[k, j] < 1.25:
            continue
        S.dent(d, 0.45 + 2.6 * rng.random() ** 4.5, 0.24, 0.07, 0.35, 0.10, 200 + i, rim, bowl)
    e, _ = S.cracks(4.2, 5, 1.1)
    S.r = S.r - 0.025 * np.exp(-(e / 0.30) ** 2) * plain + 0.10 * S.noise(1.4, 4, 9) * (1 - plain)
    # ---- the moon
    M = ks.Stone(ks.ellipsoid(2.9, 2.6, 2.6), (32.5, 15.5, 9.0), ks.spin(20, 30, 10), 128)
    M.r = M.r + 0.12 * M.noise(2.0, 4, 3)
    for i, d in enumerate([(0.35, 0.25, 0.9), (-0.4, -0.3, 0.85), (0.1, -0.7, 0.7)]):
        M.dent(d, 0.9 - 0.15 * i, 0.3, 0.1, 0.2, 0.1, i)
    ks.light_stones([S, M], reach=5.0, soft=0.04, dust=0.30)
    # ---- colour
    fr = lerp('#c4beb9', '#f2ede7', 0.55 + 0.7 * S.noise(9, 5, 61) + 0.25 * rough)
    fr = lerp(fr, '#c79f88', 0.50 * sstep(0.0, 0.5, S.noise(14, 5, 62)))
    fr = lerp(fr, '#aab6c2', 0.45 * sstep(0.05, 0.5, S.noise(11, 5, 66)))
    dk = lerp('#542a23', '#b56f54', 0.5 + 0.75 * S.noise(8, 5, 63) + 0.3 * S.noise(2.2, 4, 64))
    high = sstep(0.02, 0.30, -S.cavity(0.9))
    col = lerp(fr, dk, 0.94 * red)
    col = lerp(col, '#f3ebe2', 0.70 * high * red)                              # frost on the crests of the red country
    col = lerp(col, '#8d5645', 0.42 * bowl * (1 - red) * (1 - plain))          # red dust in the pits of the white one
    ice = lerp('#efe6d8', '#fffdf7', 0.5 + 0.8 * S.noise(5, 4, 65))
    ice = lerp(ice, '#d3c6b8', (0.22 + 0.3 * sstep(-0.2, 0.4, S.noise(9, 3, 67))) * np.exp(-(e / 0.24) ** 2))
    col = lerp(col, ice, plain)
    col = tint(col, 1 - 0.20 * np.clip(S.cavity(0.7) / 0.3, -0.5, 1.0))
    img = S.shade(col, ambient=0.24, key=0.92, rim=0.24, floor=0.03)
    mc = lerp('#8d8178', '#b3a79b', 0.5 + 0.8 * M.noise(3, 3, 4))
    k = 1024 if n >= 700 else 512
    f = k // 512
    tex = np.zeros((k, k, 3)) + 0.3
    ks.paste(tex, S.patch(img, 448 * f), (0, 0, 448))
    ks.paste(tex, M.patch(M.shade(mc), 60 * f), (452, 0, 60))
    big = S.mesh(AT, tuple(v / 512 for v in (0.75, 0.75, 447.25, 447.25)), seg=48, detail=0.6)
    small = M.mesh(AT, tuple(v / 512 for v in (452.75, 0.75, 511.25, 59.25)), seg=10, inner=(30, 58), edge=(80, 96), outer=(118, 150))
    body = nifkit.Part('body', mk.merge([big, small]), NAME + '.dds', emissive=(0.05, 0.05, 0.05))
    return [body], {NAME + '.dds': (resize(tex, 512) if f > 1 else tex, 'dxt1')}


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
