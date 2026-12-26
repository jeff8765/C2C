# -*- coding: utf-8 -*-
"""Jupiter-family comet, after 67P/Churyumov-Gerasimenko: the "duck": a big lobe, a small one and a smooth dusty neck between
them, terraced cliffs, round pits; jets of vapour from the neck and the sunny side, a short warm tail of dust."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import k_space as ks      # noqa: E402
import k_water as kw      # noqa: E402

NAME = 'hz_bn_jupiter_family_comet'
TERRAINS = ['outer_solar_system']
AT = (-22.0, 36.0, 58.0)
MID = np.array([5.0, 3.0, 1.0])                                              # where the neck is, from the model's middle
TURN = ks.spin(8, 14, 34)
BIG, SMALL = ((-15.2, 0.0, 0.0), (19.0, 14.6, 14.0)), ((11.2, 1.5, 0.0), (12.8, 11.4, 10.8))
#        right, up (from the neck), angle, half width (degrees), length, strength, seed      jets: where they leave the comet
FANS = [(-2.0, 5.0, 112, 4.6, 36, 1.00, 1), (0.5, 6.0, 94, 3.0, 31, 0.80, 2), (-6.0, 5.0, 131, 3.6, 27, 0.62, 3),
        (17.0, 9.0, 22, 4.6, 23, 0.85, 4), (15.0, 1.0, -14, 3.4, 20, 0.70, 5), (10.0, 15.0, 63, 3.4, 22, 0.55, 6),
        (2.0, -5.0, -47, 4.0, 22, 0.70, 7), (-9.0, -19.0, -83, 4.4, 16, 0.45, 8)]
X0, X1, U0, U1 = -49.0, 39.0, -36.0, 40.0


def build(n=768):
    m = 1024 if n >= 700 else 512
    f = 2 if n >= 700 else 1
    S = ks.Stone(ks.lobes([BIG, SMALL], 5.0, 5, 13, 0.30, 16.0), MID, TURN, m)
    x = S.q[..., 0] * S.r
    neck = np.exp(-((x + 0.8) / 4.2) ** 2)
    raw = 1 - 0.9 * neck
    # ---- onion layers: the surface goes down in steps, each step a small cliff
    h = (S.r + 4.5 * S.noise(15, 4, 31)) / 3.6
    t = h - np.floor(h)
    S.r = S.r + 1.15 * (sstep(0.36, 0.64, t) - t) * raw * sstep(-0.05, 0.25, S.noise(13, 3, 32))
    S.r = S.r + 0.9 * S.noise(8, 4, 33) * raw
    # ---- round pits with steep walls: holes that fell in, no lips
    for d, R in [((-0.62, -0.12, 0.78), 3.3), ((-0.40, -0.55, 0.73), 2.6), ((-0.80, 0.12, 0.58), 2.4), ((-0.52, 0.18, 0.83), 1.6), ((-0.68, -0.44, 0.59), 1.5),
                 ((0.52, 0.42, 0.74), 2.7), ((0.68, 0.16, 0.71), 1.6), ((0.40, 0.62, 0.67), 1.4)]:
        S.dent(d, R, 0.62, 0.0, 0.62, 0.16, int(R * 10))
    S.r = S.r + raw * (0.85 * (S.noise(6.5, 6, 41, 1) - 0.45) + 0.20 * S.noise(1.5, 4, 42)) + 0.55 * raw * S.facets(5.0, 3, 0.8)
    S.rocks(260, 0.4, 1.7, 43, 2.2, where=0.12 + 0.88 * raw)
    ks.light_stones([S], reach=9.0, soft=0.05)
    col = lerp('#55504c', '#8e867d', 0.5 + 0.75 * S.noise(15, 4, 21) + 0.35 * S.noise(3.5, 4, 22))
    col = lerp(col, '#aca398', 0.55 * sstep(0.02, 0.4, -S.cavity(0.9)))
    col = lerp(col, '#b1aaa4', 0.75 * neck)
    ice = sstep(0.28, 0.50, S.noise(2.2, 4, 47)) * sstep(0.35, 0.8, neck)
    col = lerp(col, '#dfeaf2', 0.75 * ice)
    col = tint(col, 1 - 0.34 * np.clip(S.cavity(0.9) / 0.5, -0.6, 1.0))
    img = S.shade(col, ambient=0.36, key=1.12, rim=0.50)
    k = 512 * f
    tex = np.zeros((k, k, 4))
    ks.paste(tex, np.dstack([S.patch(img, 284 * f), np.ones((284 * f,) * 2)]), (0, 0, 284))
    # ---- one picture hangs in the plane of the comet's outline: tail, coma and jets come out from behind its edge
    W, H = 512 * f, 202 * f
    xx, uu = np.meshgrid(X0 + (np.arange(W) + 0.5) / W * (X1 - X0), U1 - (np.arange(H) + 0.5) / H * (U1 - U0))
    d = np.hypot((xx + 2) / 1.2, uu + 1)
    coma = 0.46 * np.exp(-np.maximum(d - 13, 0) / 7.0)
    a = math.radians(168)
    px, pu = xx - 2, uu + 1
    s, v = px * math.cos(a) + pu * math.sin(a), -px * math.sin(a) + pu * math.cos(a)
    v = v + 0.005 * np.maximum(s, 0) ** 2
    ww = 12.5 + 0.12 * np.maximum(s, 0)
    streak = 0.62 + 0.70 * fbm(v / ww * 3.2, s * 0.02, 1.0, 4, 71) + 0.22 * fbm(s, v, 0.10, 4, 72)
    tail = 0.80 * np.exp(-(np.abs(v) / ww) ** 2.2) * sstep(-4, 10, s) * sstep(49, 16, s) ** 1.2 * np.clip(streak, 0, 2)
    jet = np.zeros((H, W))
    for ax, au, an, hw, ln, st, sd in FANS:
        a = math.radians(an)
        jx, ju = xx - MID[0] - ax, uu - MID[1] - au
        s, v = jx * math.cos(a) + ju * math.sin(a), -jx * math.sin(a) + ju * math.cos(a)
        w0 = 0.8 + np.maximum(s, 0) * math.tan(math.radians(hw))
        t = s / ln
        fil = np.clip(0.78 + 0.8 * fbm(v / w0 * 1.7, s * 0.05, 1.0, 3, 80 + sd), 0.1, 2)
        jet = 1 - (1 - jet) * (1 - np.clip(st * np.exp(-(np.abs(v) / w0) ** 2) * sstep(-0.25, 0.0, t) * np.clip(1 - t, 0, 1) ** 1.15 * fil, 0, 1))
    al = 1 - (1 - np.clip(coma, 0, 1)) * (1 - np.clip(tail, 0, 1)) * (1 - jet)
    c = (coma[..., None] * C('#8fb4e4') + tail[..., None] * C('#f2d0a0') + (1.6 * jet)[..., None] * lerp('#a9ccff', '#ffffff', sstep(0.12, 0.7, jet))) / np.maximum(coma + tail + 1.6 * jet, 1e-5)[..., None]
    ex, ey = (xx - (X0 + X1) / 2) / ((X1 - X0) / 2), (uu - (U0 + U1) / 2) / ((U1 - U0) / 2)
    al = np.clip(al, 0, 0.95) * sstep(1.0, 0.78, (np.abs(ex) ** 3.0 + np.abs(ey) ** 3.0) ** (1 / 3.0))
    y0 = 297 * f                                                             # 13 clear rows above and below: small mip levels must not touch the body
    tex[y0 - 9 * f:, :, :3] = C('#8fb4e4')
    tex[y0:y0 + H] = np.dstack([c, al])
    e = 0.75 / 512
    glow = kw.card('jets', NAME + '.dds', ks.to_world((0, 0, 0), AT), X0, X1, U0, U1, (e, 297 / 512 + e, 1 - e, 499 / 512 - e), 1, 1, 'blend', double_sided=True, emissive=(0.55, 0.57, 0.60))
    body = ks.stone_part('body', NAME + '.dds', S, AT, (0, 0, 284), seg=44, detail=0.22)
    return [body, glow], {NAME + '.dds': (resize(tex, 512) if f > 1 else tex, 'dxt5')}


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
