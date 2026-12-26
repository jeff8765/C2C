# -*- coding: utf-8 -*-
"""Centaur planetoid, after Chariklo: a small ruddy world between Saturn and Uranus that wears two thin, dense rings of ice.
The body throws its shadow over the far side of the rings, and the rings draw two fine dark lines across the body."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import k_space as ks      # noqa: E402

NAME = 'hz_bn_centaur_planetoid'
TERRAINS = ['outer_solar_system']
AT = (-30.0, 38.0, 60.0)
ROLL, OPEN = math.radians(-17), math.radians(19)                             # how the ring plane lies on the screen, how far it is open
NR = np.array([-math.sin(ROLL) * math.cos(OPEN), math.cos(ROLL) * math.cos(OPEN), math.sin(OPEN)])      # its normal
E1 = np.array([math.cos(ROLL), math.sin(ROLL), 0.0])
E2 = np.cross(NR, E1)
RA, RB = 30.4, 37.6                                                          # the band that holds both rings
RINGS = [(32.6, 1.25, 1.0), (36.0, 0.62, 0.85)]                              # radius, half width, density


def density(rad):
    return sum(d * np.exp(-(np.abs(rad - r) / w) ** 4) for r, w, d in RINGS)


def build(n=768):
    m = 1024 if n >= 700 else 512
    f = 2 if n >= 700 else 1
    S = ks.Stone(ks.ellipsoid(18.6, 16.2, 17.0, 2.1), turn=np.stack([E1, NR, np.cross(E1, NR)], 1), n=m)
    S.r = S.r * (1 + 0.075 * fbm3(S.q, 1.5, 3, 5) + 0.030 * fbm3(S.q, 3.6, 3, 6))
    pale, bowl = np.zeros((m, m)), np.zeros((m, m))
    for d, R, dep in [((-0.36, 0.40, 0.84), 6.6, 0.30), ((0.62, -0.34, 0.70), 4.6, 0.30), ((0.40, 0.62, 0.67), 3.6, 0.30), ((-0.62, -0.42, 0.66), 4.0, 0.28)]:
        S.dent(d, R, dep, 0.10, 0.25, 0.10, int(R * 10))
    rng = np.random.default_rng(14)
    for i in range(80):
        a, c = rng.random() * 2 * math.pi, 1 - 1.3 * rng.random()
        S.dent((math.sqrt(1 - c * c) * math.cos(a), math.sqrt(1 - c * c) * math.sin(a), c), 0.5 + 1.9 * rng.random() ** 3, 0.34, 0.10, 0.1, 0.10, 100 + i)
    for d, R in [((0.24, 0.10, 0.96), 2.5), ((-0.20, -0.52, 0.83), 1.8), ((0.80, 0.22, 0.55), 1.7)]:
        S.dent(d, R, 0.42, 0.14, 0.12, 0.08, int(R * 77), pale, bowl)
    S.r = S.r + 0.36 * (S.noise(5.0, 5, 7, 1) - 0.45) + 0.10 * S.noise(1.3, 4, 8)
    ks.light_stones([S], reach=7.0, soft=0.05, dust=0.45)
    # ---- the rings' shadow on the body
    sun = S.S
    t = -(S.P @ NR) / (sun @ NR)
    at = S.P + t[..., None] * sun
    S.lit = S.lit * (1 - 0.80 * np.where(t > 0, density(np.linalg.norm(at, axis=-1)), 0))
    big = S.noise(16, 4, 21)
    col = lerp('#6e4333', '#b08468', 0.48 + 0.75 * big + 0.35 * S.noise(4, 4, 22))
    col = lerp(col, '#452e29', 0.55 * sstep(0.08, 0.50, S.noise(10, 5, 24)))
    col = lerp(col, '#f0ddcd', 0.72 * pale)
    col = lerp(col, '#fff6ee', 0.40 * bowl)
    col = lerp(col, '#cfae98', 0.30 * sstep(0.05, 0.35, -S.cavity(0.8)))
    col = tint(col, 1 - 0.28 * np.clip(S.cavity(0.8) / 0.4, -0.6, 1.0))
    img = S.shade(col, ambient=0.31, key=1.16, rim=0.40)
    # ---- the rings: u runs round them, v across
    from k_space_nb import _body_light
    W, H = 512 * f, 40 * f
    a, rad = np.meshgrid((np.arange(W) + 0.5) / W * 2 * math.pi, RB - (np.arange(H) + 0.5) / H * (RB - RA))
    P = rad[..., None] * (np.cos(a)[..., None] * E1 + np.sin(a)[..., None] * E2)
    N = np.broadcast_to(NR, P.shape)
    A, V = _body_light(P.reshape(-1, 3), N.reshape(-1, 3).copy(), np.ones(P.shape[0] * P.shape[1], bool), S.C[None], S.r[None], ks.COVER, sun, ks.ball(24), 7.0, 0.03, 0.05)
    V = V.reshape(rad.shape)
    c, s = np.cos(a), np.sin(a)
    wide = 1 + 0.16 * fbm(c * 1.4, s * 1.4, 1.0, 3, 91)
    den = sum(d * np.exp(-(np.abs(rad - r) / (w * wide)) ** 4) for r, w, d in RINGS)
    fine = 0.5 + 0.5 * fbm(rad, a * 0.35, 2.2, 3, 92) + 0.25 * fbm(c * 9, s * 9, 1.0, 3, 93)
    rc = lerp('#cfc3bb', '#ffffff', np.clip(fine, 0, 1)) * (0.20 + 0.92 * V)[..., None] * lerp('#c6d4ee', '#ffffff', V)
    al = np.clip(den * (0.90 + 0.25 * (fine - 0.5)) + 0.05 * sstep(RA, RA + 1.6, rad) * sstep(RB, RB - 1.2, rad), 0, 1)
    k = 512 * f
    tex = np.zeros((k, k, 4))
    ks.paste(tex, np.dstack([S.patch(img, 448 * f), np.ones((448 * f,) * 2)]), (0, 0, 448))
    y0 = 460 * f
    tex[y0 - 8 * f:y0 + H + 8 * f, :, :3] = 0.9
    tex[y0:y0 + H] = np.dstack([np.clip(rc, 0, 1), al])
    # ---- meshes
    body = nifkit.Part('body', S.mesh(AT, tuple(v / 512 for v in (0.75, 0.75, 447.25, 447.25)), seg=40), NAME + '.dds', emissive=(0.05, 0.05, 0.05))
    q = np.linspace(0, 2 * math.pi, 89)
    d = np.cos(q)[:, None] * E1 + np.sin(q)[:, None] * E2
    g = len(q)
    v = ks.to_world(np.concatenate([d * RB, d * RA]), AT)
    uv = np.concatenate([np.stack([q / (2 * math.pi), np.full(g, 460 / 512)], -1), np.stack([q / (2 * math.pi), np.full(g, 500 / 512)], -1)])
    fc = [(i, i + 1, i + g) for i in range(g - 1)] + [(i + 1, i + g + 1, i + g) for i in range(g - 1)]
    ring = nifkit.Part('rings', mk.Mesh(v, np.array(fc), uv, np.tile([0.0, 0.0, 1.0], (2 * g, 1))), NAME + '.dds', kind='blend', double_sided=True, emissive=(0.12, 0.12, 0.12))
    return [body, ring], {NAME + '.dds': (resize(tex, 512) if f > 1 else tex, 'dxt5')}


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
