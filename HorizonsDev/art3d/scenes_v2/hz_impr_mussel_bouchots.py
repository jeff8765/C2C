# -*- coding: utf-8 -*-
"""Mussel Bouchots (coast): at low tide a sand flat with long double rows of oak poles, clad in blue-black mussels; flat boats
lie between the rows. The rows are cards that face the camera, the poles' shadows are baked into the sand."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from patch import *       # noqa: E402,F401,F403
import k_sea as ks        # noqa: E402

NAME = 'hz_impr_mussel_bouchots'
TERRAINS = ['coast', 'coast_tropical']
STEP = 5.0                 # distance of the poles in a row


def pole_strip(m=8, w=256, h=96, seed=3):
    """m poles side by side with alpha: grey wood on top, mussels from the sand up."""
    rng = np.random.default_rng(seed)
    q = 2
    W, H = w * q, h * q
    img, al = np.zeros((H, W, 3)), np.zeros((H, W))
    y, x = np.mgrid[0:H, 0:W].astype(np.float64)
    f1, _, idd = sc.cells(x / (5.0 * q), y / (4.2 * q), 1.0, seed, 1.0)
    for k in range(m):
        c = (k + 0.5) * W / m + rng.normal(0, 1.2 * q)
        top = (0.05 + 0.08 * rng.random()) * H
        lean = rng.normal(0, 0.03)
        xc = c + lean * (H - y)
        wood = (np.abs(x - xc) < 3.3 * q) & (y > top)
        clad = (0.32 + 0.10 * rng.random()) * H
        rad = (6.6 + 1.5 * np.sin(y / (7.0 * q) + k) + 2.0 * (idd - 0.5)) * q * sstep(clad - 6 * q, clad + 7 * q, y) * (1 - 0.22 * sstep(0.88 * H, H, y))
        mus = np.abs(x - xc) < rad
        shade = 1.12 - 0.55 * np.clip((x - xc) / (7.0 * q), -1, 1) ** 2 - 0.16 * np.clip((xc - x) / (7.0 * q), -1, 1)
        img = np.where(wood[..., None], C('#9b8c78') * shade[..., None], img)
        mc = lerp('#15192a', '#4b5878', sstep(0.55, 0.1, f1) * (0.35 + 0.65 * idd)) * shade[..., None]
        mc = lerp(mc, '#c98a3a', 0.55 * (idd > 0.90))                                           # here and there an orange shell
        img = np.where(mus[..., None], mc, img)
        al = np.maximum(al, (wood | mus).astype(float))
    import cv2
    a = cv2.resize(al, (w, h), interpolation=cv2.INTER_AREA)
    c = cv2.resize(img * al[..., None], (w, h), interpolation=cv2.INTER_AREA) / np.maximum(a, 1e-3)[..., None]
    c = np.where((a > 0.05)[..., None], c, C('#3a3f50'))
    a[0] = 0
    return np.concatenate([np.clip(c, 0, 1), np.clip(a * 1.5, 0, 1)[..., None]], -1)


def build(n=768):
    T = Tile(NAME, 130)
    sd = ks.blob(T, 77, 3.2, 0.12, 1, 1.02, 0.96)
    col, H, pools = ks.flats(T, 0.50)
    T.H = H
    P, B = Paint(6), Build(T, z=ks.Z, base=-14.0)
    B.cell('row', pole_strip(8, 256, 80, 3), 236, 72)
    B.cell('row2', pole_strip(8, 256, 80, 9), 236, 72)
    B.cell('hull', P.metal('#e6e9e6', 32, 96, 7), 60, 20)
    B.cell('hull2', P.planks('#cf5236', 32, 96, 4), 60, 20)
    B.cell('deck', P.planks('#a99b84', 48, 96, 7), 60, 28)
    B.cell('cabin', P.openings(P.plaster('#e8e6dc', 48, 48, foot=None), windows=[(0.5, 0.22, 0.64, 0.36)]), 30, 30)
    B.cell('mesh', P.stone('#2f3444', 48, 48, 9, 0.6, 0.35), 30, 30)
    rng = np.random.default_rng(4)
    seg = 8 * STEP
    for j, y in enumerate((56, 51, 27, 22, -2, -7, -31, -36, -58, -63)):                             # five double rows
        x0 = -62 + 3 * math.sin(j // 2 * 1.7) + (2.5 if j % 2 else 0)
        for i in range(3):
            if j >= 8 and i == 0:
                continue
            a, b = x0 + i * seg, x0 + (i + 1) * seg
            B.poly([(a, y, B.z - 0.8), (b, y, B.z - 0.8), (b, y + 1.2, B.z + 8.0), (a, y + 1.2, B.z + 8.0)], [(0, 1), (1, 1), (1, 0), (0, 0)],
                   'row' if (i + j) % 2 else 'row2', 1.10, light=(0.35, -0.3, 0.75), cut=True)
            ks.poles(T, [a + (k + 0.5) * STEP for k in range(8)], y, 7.0, 0.95)
        wetline = np.exp(-((T.Y - y + 1.2) / 2.0) ** 2) * sstep(x0 - 3, x0, T.X) * sstep(x0 + 3 * seg + 3, x0 + 3 * seg, T.X)
        col = lerp(col, '#6f8f96', 0.45 * wetline)                                                       # water stands round the poles' feet
        T.H = T.H - 0.4 * wetline
    ks.boat(B, 6, 39, 4, 17, 6.4, 2.4, 'hull', 'deck', 'cabin')
    ks.boat(B, -46, -46, -12, 14, 5.2, 2.2, 'hull2', 'deck')
    for x, y, r in ((2, 40.5, 10), (6, 38.0, -5), (-45, -46.5, 0)):
        B.box3(x, y, r, 2.8, 2.6, 1.6, 'mesh', 'mesh', z=B.z + 2.0, base=False, stamp=False)
    d, _ = T.line(T.X, T.Y, [(80, 44), (40, 40), (8, 39)])                                                 # channel the boat came through
    ch = sstep(5.0, 2.0, d + 1.0 * T.noise(9, 3, 7))
    col = lerp(col, '#6f9aa4', 0.8 * ch)
    T.H = T.H - 0.6 * ch
    col, a = ks.shore(T, col, sd)
    parts, tex = T.finish(col, a, None, B, z=ks.Z, tex=512, ao_radius=6, ao_strength=0.5)
    return ks.lift(parts, tex, n, TERRAINS[0])


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
