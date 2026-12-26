# -*- coding: ascii -*-
"""Round 12 "Worldwright", Act II probe - Stelae of Aksum (BUILDING_HZ_STELAE_OF_AKSUM), city lot LSYSTEM_2x2.

The stelae field of Aksum on one 36 x 36 lot (sources and arithmetic in staging\\VK\\_work\\notes_VK.md), at 1.5
units per metre:
* the great standing stela, carved as a nine-storey tower (UNESCO: "the largest standing obelisk rises to a height
  of over 23 meters and is exquisitely carved to represent a nine-storey building"): 24 m -> 36 units high from the
  ground, 4.4 x 2.2 at the foot, slightly tapering; a false door with its lock at the foot, nine storeys of windows
  (two on the broad faces, one on the narrow ones), each storey standing on a band of round beam ends ("monkey
  heads") carved as a slight ledge, the semicircular head;
* two smaller stelae: a decorated one of four storeys (19 units) and a plain rough-dressed one (13 units), both with
  rounded heads;
* a low two-step platform of dressed stone (bevelled sides that run on into the ground), 24 x 17 - two thirds of the
  lot - with the offering altar (a baseplate with cups) before the great stela; trodden earth and the contact shadow as
  one soft blended sheet. NO ground plate.

    python scenes\\hz_wm_stelae_of_aksum.py [quick|full]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r12_skyline_common as S  # noqa: E402
from _r12_skyline_common import G, tk  # noqa: E402
from _r8_gfx_improvements_common import C, lay, fill, noise_img, box_mask  # noqa: E402

NAME = 'hz_wm_stelae_of_aksum'
LSYS = 'LSYSTEM_2x2'
GRANITE = '#a6a197'
DARK = '#34312d'

A = G.Atlas(256)
A.add('decal', 0, 0, 128, 128, pad=4)
A.grid(['storey_f', 'storey_s', 'door_f', 'door_s', 'band', 'head', 'granite', 'rough',
        'plat_side', 'plat_top', 'plat_top2', 'altar', 'under', 'small_f', 'small_s', 'spare'], 128, 0, 4, 32)


def stone(U, V, iw, ih, base=GRANITE, seed=0, amp=0.10):
    return fill(U, base) * (1 - amp + 2 * amp * noise_img(U, V, iw, ih, 0.35, seed))[..., None]


def p_storey(nwin, seed):
    """One storey of a broad (nwin = 2) or narrow (nwin = 1) face (v 0 = top): a recessed frame band at the top (the
    lintel beam) and dark window openings with a lighter mullion cross."""
    def f(U, V, iw, ih):
        col = stone(U, V, iw, ih, seed=seed)
        col = lay(col, C(GRANITE) * 0.82, V < 0.10)
        if nwin == 2:
            spans = ((0.14, 0.44), (0.56, 0.86))
        else:
            spans = ((0.26, 0.74),)
        for u0, u1 in spans:
            col = lay(col, C(GRANITE) * 0.70, box_mask(U, V, u0 - 0.04, u1 + 0.04, 0.22, 0.86))
            col = lay(col, DARK, box_mask(U, V, u0, u1, 0.27, 0.82))
            col = lay(col, C(GRANITE) * 0.85, box_mask(U, V, (u0 + u1) / 2 - 0.035, (u0 + u1) / 2 + 0.035, 0.27, 0.82))
            col = lay(col, C(GRANITE) * 0.85, box_mask(U, V, u0, u1, 0.52, 0.57))
        return col
    return f


def p_door(lock, seed):
    """The ground storey: a false door (frame, two leaves, the lock / knocker) on a broad face; a plain narrow face."""
    def f(U, V, iw, ih):
        col = stone(U, V, iw, ih, seed=seed)
        if lock:
            col = lay(col, C(GRANITE) * 0.72, box_mask(U, V, 0.22, 0.78, 0.30, 1.0))
            col = lay(col, '#4a4641', box_mask(U, V, 0.29, 0.71, 0.36, 1.0))
            col = lay(col, C(GRANITE) * 0.80, box_mask(U, V, 0.49, 0.51, 0.36, 1.0))
            col = lay(col, '#a8a39b', (np.hypot((U - 0.56) * 3, V - 0.62) < 0.05).astype(float))
            col = lay(col, C(GRANITE) * 0.78, box_mask(U, V, 0.12, 0.88, 0.20, 0.26))
        else:
            col = lay(col, C(GRANITE) * 0.80, box_mask(U, V, 0.18, 0.82, 0.30, 0.92))
        return lay(col, C(GRANITE) * 0.7, V > 0.95)
    return f


def p_band(U, V, iw, ih):
    """A storey band seen from the side: a row of round beam ends (lit tops, dark undersides) on darker stone."""
    col = stone(U, V, iw, ih, base='#7d7871', seed=4)
    ph = np.modf(U * 6)[0]
    knob = np.hypot((ph - 0.5) * 2.2, (V - 0.5) * 1.6) < 0.62
    col = lay(col, '#aaa59c', knob * 1.0)
    col = lay(col, '#5c5852', (knob & (V > 0.62)) * 0.8)
    return col


def p_rough(U, V, iw, ih):
    col = stone(U, V, iw, ih, base='#8a857d', seed=6, amp=0.16)
    return col * (0.9 + 0.2 * noise_img(U, V, iw, ih, 0.12, 7))[..., None]


def p_plat_side(U, V, iw, ih):
    return G.p_stone('#8c867c', '#5f5a52', rows=2, cols=5, seed=8)(U, V, iw, ih)


def p_plat_top(base, seed):
    def f(U, V, iw, ih):
        return G.p_stone(base, '#77726a', rows=4, cols=5, seed=seed)(U, V, iw, ih) * (0.95 + 0.1 * noise_img(U, V, iw, ih, 0.2, seed))[..., None]
    return f


def p_altar(U, V, iw, ih):
    """The baseplate before the stela: dressed stone with four offering cups."""
    col = stone(U, V, iw, ih, base='#9a958d', seed=12)
    for cx in (0.2, 0.4, 0.6, 0.8):
        r = np.hypot((U - cx) * 2.0, V - 0.5)
        col = lay(col, '#4c4842', (r < 0.13).astype(float))
        col = lay(col, '#b6b1a8', ((r >= 0.13) & (r < 0.18)).astype(float))
    return col


A.paint('storey_f', p_storey(2, 1))
A.paint('storey_s', p_storey(1, 2))
A.paint('door_f', p_door(True, 3))
A.paint('door_s', p_door(False, 4))
A.paint('band', p_band)
A.paint('head', lambda U, V, iw, ih: stone(U, V, iw, ih, base='#97928a', seed=5))
A.paint('granite', lambda U, V, iw, ih: stone(U, V, iw, ih, seed=9))
A.paint('rough', p_rough)
A.paint('plat_side', p_plat_side)
A.paint('plat_top', p_plat_top('#a29c91', 10))
A.paint('plat_top2', p_plat_top('#aca69b', 11))
A.paint('altar', p_altar)
A.paint('under', G.p_flat('#6e6a63', 0.05, 13))
A.paint('small_f', p_storey(2, 14))
A.paint('small_s', p_storey(1, 15))
A.paint('spare', G.p_flat('#808080', 0.0, 16))

B = G.Builder()
P = 'solid'


def head(cx, cy, w, d, z0, cell, seg=8):
    """A semicircular head on a slab w (x) x d (y) whose top edge is at z0: half-disc faces front and back and a
    curved top strip with smooth normals."""
    r = w / 2.0
    a = np.linspace(0, math.pi, seg + 1)
    for sy in (-1, 1):
        y = cy + sy * d / 2
        pts = np.stack([cx + r * np.cos(a), np.full(seg + 1, y), z0 + r * np.sin(a)], 1)
        uv = G.rect_uv(A.uv(cell), 0.5 + 0.5 * np.cos(a), 1 - np.sin(a))
        B.poly(P, pts, uv, out=(0, sy, 0), local=False)
    u0, v0, u1, v1 = A.uv(cell)
    for i in range(seg):
        ca, sa, cb, sb = math.cos(a[i]), math.sin(a[i]), math.cos(a[i + 1]), math.sin(a[i + 1])
        pts = np.array([[cx + r * ca, cy - d / 2, z0 + r * sa], [cx + r * ca, cy + d / 2, z0 + r * sa],
                        [cx + r * cb, cy + d / 2, z0 + r * sb], [cx + r * cb, cy - d / 2, z0 + r * sb]])
        nrm = np.array([[ca, 0, sa], [ca, 0, sa], [cb, 0, sb], [cb, 0, sb]])
        uv = np.array([[u0 + (u1 - u0) * i / seg, v1], [u0 + (u1 - u0) * i / seg, v0],
                       [u0 + (u1 - u0) * (i + 1) / seg, v0], [u0 + (u1 - u0) * (i + 1) / seg, v1]])
        B.poly(P, pts, uv, out=nrm.mean(0), normal=nrm, local=False)


def stela(cx, cy, z0, w0, d0, taper, door_h, storeys, storey_h, faces=('storey_f', 'storey_s'), plain=False, band=True):
    """A stela standing on z0 (its foot runs on down to z = -20): a ground storey with the false door, `storeys`
    storeys, each on a slight band of beam ends, a semicircular head. Returns the height of its crown."""
    H = door_h + storeys * storey_h
    wt, dt = w0 * taper, d0 * taper

    def size(z):
        t = (z - z0) / H
        return w0 + (wt - w0) * t, d0 + (dt - d0) * t
    # the buried foot
    S.frustum(B, A, P, cx, cy, (w0 + 0.2, d0 + 0.2), (w0, d0), G.BASE, z0, 'under', None, faces='nsew')
    zs = [z0, z0 + door_h] + [z0 + door_h + (k + 1) * storey_h for k in range(storeys)]
    for k in range(len(zs) - 1):
        a, b = zs[k], zs[k + 1]
        if plain:
            cf = cs = 'rough'
        elif k == 0:
            cf, cs = 'door_f', 'door_s'
        else:
            cf, cs = faces
        S.frustum(B, A, P, cx, cy, size(a), size(b), a, b, {'s': cf, 'n': cf, 'e': cs, 'w': cs}, None, faces='nsew')
        if band and not plain and k > 0:
            bw, bd = size(a)
            S.frustum(B, A, P, cx, cy, (bw + 0.5, bd + 0.5), (bw + 0.5, bd + 0.5), a - 0.32, a + 0.32, 'band', 'granite', faces='nsewt')
    tw, td = size(zs[-1])
    # top face under the head is hidden by it; the head
    head(cx, cy, tw, td, zs[-1], 'rough' if plain else 'head')
    return zs[-1] + tw / 2


# ------------------------------------------------------------------------------------------------ platform
ZP1, ZP2 = 1.2, 2.2
S.frustum(B, A, P, 0.0, 0.5, (24.0, 17.0), (23.0, 16.0), 0.0, ZP1, 'plat_side', 'plat_top', under='under', base=G.BASE)
S.frustum(B, A, P, 1.5, 2.2, (11.0, 8.0), (10.4, 7.4), ZP1, ZP2, 'plat_side', 'plat_top2', faces='nsewt')
# the offering altar (baseplate) before the great stela
S.frustum(B, A, P, 1.5, -0.4, (5.0, 2.2), (4.8, 2.0), ZP2, ZP2 + 0.5, 'plat_side', 'altar', faces='nsewt')

# ------------------------------------------------------------------------------------------------ the stelae
top_great = stela(1.5, 2.6, ZP2, 4.4, 2.2, 0.86, 5.4, 9, 3.0)
top_mid = stela(-7.4, -2.6, ZP1, 2.9, 1.5, 0.88, 3.6, 4, 2.7, faces=('small_f', 'small_s'))
top_plain = stela(7.8, -3.4, ZP1, 2.3, 1.2, 0.9, 3.0, 2, 3.6, plain=True)


# ------------------------------------------------------------------------------------------------ ground sheet
def ground(X, Y):
    P3 = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    nz = tk.fbm(P3, 1 / 2.5, 3, 41).reshape(X.shape)
    big = tk.fbm(P3, 1 / 8.0, 2, 42).reshape(X.shape)
    rgb = G.mix_rgb(C('#7a6a52'), C('#8f8066'), np.clip(big * 1.4 - 0.2, 0, 1)) * (0.85 + 0.25 * nz)[..., None]
    d = S.rect_outside(X, Y - 0.5, 12.0, 8.5) + 3.0 * (big - 0.5)
    a = 0.55 * tk.smoothstep(4.5, 0.5, d)
    return rgb, a


def outline(X, Y):
    P3 = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    wob = (tk.fbm(P3, 1 / 5.0, 2, 43).reshape(X.shape) - 0.5) * 3.0
    blob = tk.smoothstep(16.5, 12.0, np.hypot(X, (Y - 0.5) * 1.15) + wob)
    # nothing over the platform (its top lies below the sheet's z 2.5): the sheet starts at the platform's foot
    off = tk.smoothstep(-0.2, 0.6, S.rect_outside(X, Y - 0.5, 12.0, 8.5))
    return blob * off


S.decal(B, A, 'decal', 18.0, solids=(P,), ground=ground, mask=outline, shade=0.5, ao_k=0.4, z=2.5, n=6)

SPEC = [(P, 'opaque', {}), ('decal', 'blend', {})]
META = {
    'type': 'BUILDING_HZ_STELAE_OF_AKSUM',
    'art_define': 'ART_DEF_BUILDING_HZ_STELAE_OF_AKSUM',
    'LSystem': LSYS,
    'nif': 'Art/Terrain/Horizons/%s/%s.nif' % (NAME, NAME),
    'fInterfaceScale': 1.2,
    'facing': ('front = south (-y): the false door, the broad faces with two windows per storey and the offering altar '
               'face -y (and +y); the narrow faces (one window) face east and west. The three stelae stand in a row '
               'across the lot, so the group reads from every side; the city layout may show any corner.'),
}
NOTES = ('Stelae of Aksum: great stela 4.4 x 2.2 at the foot, crown at %.1f (nine storeys + false door, semicircular '
         'head); four-storey stela to %.1f; plain stela to %.1f; two-step platform 24 x 17 (1.2 / 2.2 high, bevelled, '
         'running into the ground), offering altar; soft earth + shadow sheet r 16 at z 2.5.' % (top_great, top_mid, top_plain))

if __name__ == '__main__':
    S.main(NAME, B, A, SPEC, META, NOTES, neighbours=('eiffel_tower', 'kremlin', 'angkor_wat'))
