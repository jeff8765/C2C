# -*- coding: utf-8 -*-
"""The woolly rhinoceros of the ice age steppe: high shoulder hump, shaggy coat that hangs in locks from neck and belly to
the knees, a front horn as long and flat as a sabre.  (The first version was the white rhinoceros with a dark leopard
pattern.)  Vertices of all three detail levels moved in place (skin and animation stay), new 256 px skin.

    python scenes_v2/hz_an_woolly_rhinoceros.py [pic=OUT.png]      -> out_v2/hz_an_woolly_rhinoceros/
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import animal_v2 as an               # noqa: E402
import _r8_gfx_animals_common as C   # noqa: E402

KEY = 'woolly_rhinoceros'
SHAPE = 'Editable Mesh'


def warp(v, f):
    x, y, z = v[:, 0].copy(), v[:, 1].copy(), v[:, 2].copy()
    ax, s = np.abs(x), np.sign(x)
    q = v.copy()
    S = C.smooth
    trunk = S(-1.05, -0.75, y) * S(1.62, 1.40, y) * S(0.55, 0.75, z)                     # the barrel, not the legs
    # hump over the shoulders, sloping rump
    q[:, 2] += 0.17 * np.exp(-((y + 0.42) / 0.42) ** 2) * S(1.25, 1.85, z)
    q[:, 2] -= 0.07 * S(0.6, 1.5, y) * S(1.2, 1.7, z)
    # the coat: wider barrel, belly hair hanging to the knees, a ruff under the neck
    q[:, 0] += s * 0.075 * trunk * S(0.10, 0.35, ax)
    belly = trunk * S(1.05, 0.70, z) * S(-0.75, -0.45, y) * S(1.25, 1.0, y)
    q[:, 2] -= 0.20 * belly * np.where((y > 0.02) & (y < 0.80), 1.0, 0.35)
    ruff = S(-1.32, -1.12, y) * S(-0.45, -0.75, y) * S(1.05, 0.72, z) * S(0.45, 0.60, z)
    q[:, 2] -= 0.17 * ruff
    q[:, 0] *= 1 + 0.16 * S(-1.35, -1.05, y) * S(-0.55, -0.85, y)
    # shaggy legs: thicker above the hoof
    for ly, a, b in ((-0.28, -0.75, 0.05), (1.12, 0.62, 1.55)):
        m = (y > a) & (y < b) & (z < 0.72) & (ax > 0.02)
        k = 0.20 * S(0.10, 0.24, z) * S(0.75, 0.50, z)
        q[m, 1] += ((y - ly) * k)[m]
        q[m, 0] += ((x - s * 0.30) * k)[m]
    # horns: the front one long, flat from the sides and swept forward, the second taller
    h = (y < -1.62) & (z > 1.02 + 0.55 * (y + 1.95)) & (ax < 0.12) & (z > 0.98)
    t = np.clip((z - 1.02) / 0.70, 0, 1)
    q[h, 1] = (y - 0.10 * t - 0.10 * t ** 2)[h]
    q[h, 2] = (1.02 + (z - 1.02) * 1.17)[h]
    q[h, 0] = (x * 0.80)[h]
    h2 = (y > -1.72) & (y < -1.40) & (z > 1.20) & (ax < 0.07)
    q[h2, 2] = (1.20 + (z - 1.20) * 1.55)[h2]
    return q


def skin(P, N, A):
    ax, y, z = P[..., 0], P[..., 1], P[..., 2]
    rgb, S = C.rgb, C.smooth
    # locks: combed from the spine down over the flanks, a little to the back; several lengths laid over each other
    arc = ax * 0.85 + (1.95 - z)
    face_on = S(0.55, 0.85, np.abs(N[..., 1]))                                                              # breast and rump
    across = (y - 0.16 * arc) * (1 - face_on) + (ax * 1.0 + 0.3 * y) * face_on
    zero = np.zeros_like(y)

    sway = C.fbm3(P, 1 / 0.45, 2, 41) - 0.5
    lift = C.fbm3(P, 1 / 0.38, 2, 43) - 0.5
    long_, r1 = an.locks(across + 0.16 * sway, arc + 0.30 * lift, 0.135, 0.300, 5)
    short_, r2 = an.locks(across + 0.10 * sway, arc + 0.22 * lift, 0.075, 0.170, 8)
    strand = C.fbm3(np.stack([across / 0.022, arc / 0.30, zero], -1), 1.0, 2, 5)
    broad = C.fbm3(P, 1 / 0.60, 3, 9)
    col = np.zeros(P.shape)
    col[:] = rgb((112, 80, 52))
    col = C.lay(col, rgb((150, 112, 72)), S(0.44, 0.66, broad) * 0.65)
    col = C.lay(col, rgb((82, 56, 38)), S(0.95, 0.45, z) * 0.55)                                              # darker below
    col = C.lay(col, rgb((176, 138, 92)), S(1.45, 1.90, z) * S(0.35, 0.70, broad) * 0.55)                     # sun-bleached back
    hang = S(0.25, 0.70, arc) * S(1.55, 1.25, np.abs(y))                                                    # long locks on flanks, neck and belly
    k = long_ * hang + short_ * (1 - hang)
    # The map is a side view: where the skin does not face sideways a texel is a long strip across the body, and locks painted there
    # looked like planks in the game (run v2look2). So the back, breast and rump are calm and only the flanks have locks.
    flank = S(0.30, 0.66, np.abs(N[..., 0]))
    hair = 0.92 + ((0.58 + 0.62 * k) * (0.92 + 0.16 * strand) - 0.92) * (0.10 + 0.90 * flank)
    r = r1 * hang + r2 * (1 - hang)
    col = C.lay(col, rgb((168, 122, 74)), S(0.62, 0.95, r) * 0.40 * flank)
    col = C.lay(col, rgb((88, 60, 42)), S(0.35, 0.05, r) * 0.30 * flank)
    col = C.lay(col, rgb((94, 64, 42)), S(0.13, 0.03, ax) * S(1.30, 1.55, z) * 0.45)                         # darker mane along the spine
    legs = S(0.42, 0.22, z) * (y > -1.2)
    face = S(-1.18, -1.42, y) * S(1.75, 1.60, z)
    short = np.maximum(legs * 0.8, face * 0.75)
    col = col * ((1 - short) * hair + short * (0.88 + 0.24 * strand))[..., None]
    # face: short brown hair, pale muzzle; hooves
    col = C.lay(col, rgb((104, 78, 56)), face * 0.6)
    muzzle = S(-1.72, -1.84, y) * S(1.02, 0.92, z)
    col = C.lay(col, rgb((132, 108, 88)), muzzle * 0.8)
    col = C.lay(col, rgb((66, 40, 34)), S(0.028, 0.0, np.abs(z - (0.735 + 0.10 * (y + 1.85)))) * S(-1.62, -1.72, y) * 0.8)       # mouth line
    toes = S(0.085, 0.045, z)
    col = C.lay(col, rgb((74, 64, 56)), toes)
    col = C.lay(col, rgb((150, 138, 122)), toes * S(0.35, 0.65, np.abs((np.arctan2(ax - 0.30, -(y % 1.4)) * 3) % 1.0 - 0.5) * 2) * 0.6)
    # horns
    horn = (y < -1.62) & (z > 1.02 + 0.55 * (y + 1.95)) & (ax < 0.12) & (z > 0.98)
    horn = np.maximum(horn, (y > -1.72) & (y < -1.40) & (z > 1.24) & (ax < 0.07)).astype(float)
    hc = np.zeros(P.shape)
    hc[:] = rgb((112, 100, 84))
    hc = C.lay(hc, rgb((52, 46, 42)), S(1.35, 1.72, z) * 0.8)
    hc = hc * (0.86 + 0.28 * C.fbm3(P / np.array([0.02, 0.05, 0.40]), 1.0, 2, 12))[..., None]
    col = C.lay(col, hc, horn)
    # eye
    e = np.hypot((y + 1.415) / 0.040, (z - 1.075) / 0.032)
    col = C.lay(col, rgb((72, 52, 40)), S(1.9, 1.2, e) * (ax > 0.10))
    col = C.lay(col, rgb((16, 12, 10)), S(1.0, 0.7, e) * (ax > 0.10))
    return np.clip(col, 0, 1)


def texture(src, size=256):
    """Painted at the places of the first version. The eyes, nostrils and the mouth have small islands of their own: kept from
    the first texture, brightened a little."""
    from PIL import Image
    import texkit as tk
    sh = [s for s in C.donor_shapes(src) if s['name'] == SHAPE][:1]
    A = C.texel_atlas(sh, (size, size), ss=2)
    img = skin(A['P'], A['N'], A)
    old = np.asarray(Image.fromarray(np.asarray(tk.load_dds(an.first(KEY, 'hz_woolly_rhinoceros.dds')))[..., :3]).resize((size, size), Image.BICUBIC), float) / 255
    red = (old[..., 0] > 0.22) & (old[..., 1] < 0.12) & (old[..., 2] < 0.14)               # inside of the mouth
    img = np.where(red[..., None], old * 1.25, img)
    return np.clip(C.bleed(np.concatenate([img, np.ones(img.shape[:2] + (1,))], -1), A['cov'] > 0, 8), 0, 1)


if __name__ == '__main__':
    d = os.path.join(an.OUT, 'hz_an_' + KEY)
    src = an.first(KEY, 'hz_woolly_rhinoceros.nif')
    print(an.warp_nif(src, os.path.join(d, 'hz_woolly_rhinoceros.nif'), warp, [SHAPE]))
    print(an.save_textures(KEY, {'hz_woolly_rhinoceros.dds': (texture(src), 'dxt1')}))
    print(an.check(d))
    pic = [a[4:] for a in sys.argv[1:] if a.startswith('pic=')]
    if pic:
        an.pictures([(os.path.join(d, 'hz_woolly_rhinoceros.nif'), 'new'), (src, 'before')], pic[0], 'TUNDRA', 25.0,
                    views=((0, 45), (90, 10), (30, 40), (215, 40)))
