# -*- coding: utf-8 -*-
"""Earth Trojan (2010 TK7, 2020 XL5): a lumpy, grey stony potato with worn old craters and a few fresh pale ones. The Earth it
runs ahead of shines far behind it as a blue star with the Moon beside it."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import k_space as ks      # noqa: E402

NAME = 'hz_bn_earth_trojan'
TERRAINS = ['inner_solar_system']
AT = (4.0, 0.0, 45.0)
TURN = ks.spin(10, 24, 17)


def build(n=768):
    m = 1024 if n >= 700 else 512
    S = ks.Stone(ks.chipped((31.0, 22.0, 21.5), 15, 4, 11.0, 0.22), turn=TURN, n=m)
    x = S.q[..., 0] * S.r
    S.r = S.r * (1 + 0.13 * fbm3(S.q, 1.15, 3, 5) + 0.05 * fbm3(S.q, 2.6, 3, 6)) * (1 - 0.06 * np.exp(-((x + 3.0) / 9.0) ** 2) + 0.07 * np.tanh(x / 12.0))
    fresh, bowl = np.zeros((m, m)), np.zeros((m, m))
    # ---- old and worn: wide, soft, no lip
    for d, R, dep in [((-0.10, 0.52, 0.85), 10.0, 0.26), ((0.86, 0.05, 0.50), 8.0, 0.24), ((-0.80, -0.20, 0.55), 8.5, 0.24), ((0.35, -0.62, 0.70), 7.0, 0.22)]:
        S.dent(d, R, dep, 0.05, 0.15, 0.10, int(R * 10))
    S.r = S.blur(S.r, 0.8)
    rng = np.random.default_rng(8)
    for i in range(64):
        a, z = rng.random() * 2 * math.pi, 1 - 1.3 * rng.random()
        R = 0.8 + 2.6 * rng.random() ** 3.0
        S.dent((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z), R, 0.34, 0.07, 0.1, 0.10, 100 + i)
    # ---- young: sharp, with a pale apron
    for d, R in [((0.42, 0.16, 0.88), 4.6), ((-0.48, 0.02, 0.86), 3.0), ((0.02, -0.42, 0.90), 2.3), ((0.72, 0.52, 0.55), 2.4)]:
        S.dent(d, R, 0.42, 0.13, 0.12, 0.08, int(R * 77), fresh, bowl)
    S.r = S.r + 0.34 * (S.noise(5.5, 5, 7, 1) - 0.45) + 0.12 * S.noise(1.6, 4, 8)
    S.rocks(150, 0.45, 1.5, 9, 2.4, (0.45, 0.85))
    ks.light_stones([S], reach=9.0, soft=0.05)
    big = S.noise(22, 4, 21)
    col = lerp('#837e77', '#b3aca1', 0.5 + 0.75 * big + 0.35 * S.noise(5, 4, 22) + 0.20 * S.noise(1.4, 3, 23))
    col = lerp(col, '#6f6d6c', 0.45 * sstep(0.10, 0.55, S.noise(13, 4, 24)))
    col = lerp(col, '#ebe6dc', 0.68 * fresh)
    col = lerp(col, '#ffffff', 0.45 * bowl)
    col = tint(col, 1 - 0.26 * np.clip(S.cavity(0.9) / 0.5, -0.6, 1.0))
    img = S.shade(col, ambient=0.34, key=1.04, rim=0.40)
    # ---- the Earth and the Moon: one star of light, 160 degrees along the orbit
    k = 1024 if n >= 700 else 512
    tex = np.zeros((k, k, 4))
    ks.paste(tex, np.dstack([S.patch(img, 412 * k // 512), np.ones((412 * k // 512,) * 2)]), (0, 0, 412))
    u, v = np.meshgrid((np.arange(80 * k // 512) + 0.5) / (80 * k // 512) * 16 - 8, 8 - (np.arange(80 * k // 512) + 0.5) / (80 * k // 512) * 16)
    r = np.hypot(u, v)
    halo, core = np.exp(-(r / 3.0) ** 1.5), np.exp(-(r / 1.5) ** 2.6)
    moon = np.exp(-(np.hypot(u - 4.4, v - 1.9) / 0.80) ** 3)
    al = np.clip(0.62 * halo + core + moon, 0, 1) * sstep(7.9, 5.0, r)
    c = (halo[..., None] * 0.62 * C('#3f86ff') + core[..., None] * C('#cfe6ff') + moon[..., None] * C('#e8e4da')) / np.maximum(0.62 * halo + core + moon, 1e-5)[..., None]
    tex[:, 414 * k // 512:, :3] = C('#3f86ff')
    ks.paste(tex, np.dstack([c, al]), (422, 10, 80))
    import k_water as kw
    e = 0.75 / 512
    star = kw.card('earth', NAME + '.dds', ks.to_world((-37.0, 21.0, -14.0), AT), -8, 8, -8, 8, (422 / 512 + e, 10 / 512 + e, 502 / 512 - e, 90 / 512 - e), 1, 1, 'blend',
                   emissive=(0.6, 0.6, 0.6), double_sided=True)
    return [ks.stone_part('body', NAME + '.dds', S, AT, (0, 0, 412)), star], {NAME + '.dds': (resize(tex, 512), 'dxt5')}


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
