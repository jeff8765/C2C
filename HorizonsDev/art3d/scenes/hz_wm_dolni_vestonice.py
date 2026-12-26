# -*- coding: ascii -*-
"""Round 12 "Worldwright", Act II wave 1 (batch VL, r12-model-b) - Kilns of Dolni Vestonice
(BUILDING_HZ_DOLNI_VESTONICE), lot LSYSTEM_2x2 (36 x 36 world units). Version 2 (after the game pictures of
2026-12-01, BENCH_PROBES_R12.md section 7: v1 was tiny and read as a hut or a pot; the coordinator asked for a CAMP
WITH KILNS that fills the lot and has height).

The Gravettian camp on the Moravian loess (en.wikipedia.org "Dolni Vestonice (archaeological site)",
staging\\VL\\_work\\refs\\wp_Doln_Vstonice__archaeological_site_.txt): huts grouped inside a fence of mammoth bones
round a large fire; upstream "a lean-to shelter dug into an embankment" where about 2,300 fired clay figurines lay
"in and around the remains of a kiln" - "one of the first instances of a covered oven, hot enough to fire clay".
There is no standing monument, so the model is a sign of the camp, exaggerated so that it reads among the city's
huts (a generic hut is about 9-10 units):
* THREE domed clay kilns, the largest 11.6 across and 10 high, each with a short stoke-hole porch whose mouth GLOWS
  and a smoke-blackened crown; the mouths face south-west, south-east and north-east, so that each corner view of
  the city sees at least one fire;
* a mammoth-bone hut (the Moravian / Ukrainian type: a ring of stacked mammoth bones under a hide-covered dome,
  10 high) with a tusk arch over its door facing north-west;
* an open frame of mammoth tusks (a hut being built) and a drying rack with hides;
* contact sheets of trodden loess and ash round each piece only (none covers the lot). Every solid runs on down to
  z = -20 in its own material (clay, bone, hide) - the hill rule.

    python scenes\\hz_wm_dolni_vestonice.py [quick|full]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r12_skyline_common as S  # noqa: E402
import _r12_skyline_b as SB  # noqa: E402
from _r12_skyline_common import G, tk  # noqa: E402
from _r8_gfx_improvements_common import C, lay, fill, noise_img, box_mask  # noqa: E402

NAME = 'hz_wm_dolni_vestonice'
LSYS = 'LSYSTEM_2x2'
CLAY = '#b0703f'
HIDE = '#d8c39b'
IVORY = '#ece3cf'

# kilns: x, y, radius, dome crown, mouth direction (degrees, counter-clockwise from east)
KILNS = [(-6.0, -8.0, 5.8, 10.0, 225.0), (7.0, -7.5, 4.6, 8.4, 315.0), (10.0, 5.5, 4.0, 7.4, 45.0)]
HUT = (-8.0, 6.5, 6.0, 10.0, 135.0)

A = G.Atlas(256)
A.add('decal', 0, 0, 128, 128, pad=4)
for k in range(3):
    A.add('kwall%d' % k, 128, 64 * k, 128, 32, pad=2)
    A.add('kdome%d' % k, 128, 64 * k + 32, 128, 32, pad=2)
A.grid(['porch', 'mouth', 'hide', 'hide2', 'bones', 'ivory', 'pole', 'ash'], 0, 128, 4, 32)
A.grid(['hut_top', 'spare1', 'spare2', 'spare3', 'spare4', 'spare5', 'spare6', 'spare7',
        'spare8', 'spare9', 'spare10', 'spare11', 'spare12', 'spare13', 'spare14', 'spare15'], 0, 192, 8, 32)
for k in range(1, 16):
    A.paint('spare%d' % k, G.p_flat('#808080', 0.0, 40 + k))


def clay(U, V, iw, ih, base, seed, amp=0.12):
    return fill(U, base) * (1 - amp + 2 * amp * noise_img(U, V, iw, ih, 0.3, seed))[..., None]


def p_kwall(mouth_u, seed):
    """A kiln's low wall (v 0 = top, u once round from the east, counter-clockwise): fired clay with scorch, a soot
    smear above the mouth."""
    def f(U, V, iw, ih):
        col = clay(U, V, iw, ih, CLAY, seed)
        col *= (0.9 + 0.12 * np.modf(V * 3)[0])[..., None]
        du = np.abs(((U - mouth_u) + 0.5) % 1.0 - 0.5)
        col = lay(col, '#3a2516', np.clip(1 - du / 0.12, 0, 1) * 0.6)
        return lay(col, C(CLAY) * 0.72, (V > 0.9) * 1.0)
    return f


def p_kdome(mouth_u, seed):
    """The dome (v 0 at the crown, 1 at the foot): orange clay, the crown smoke-black, soot above the mouth."""
    def f(U, V, iw, ih):
        col = clay(U, V, iw, ih, '#bd7a47', seed)
        col = lay(col, '#2b211b', np.clip((0.55 - V) / 0.4, 0, 1) * 0.92)
        du = np.abs(((U - mouth_u) + 0.5) % 1.0 - 0.5)
        return lay(col, '#3a2516', np.clip(1 - du / 0.1, 0, 1) * (V > 0.45) * 0.75)
    return f


def p_mouth(U, V, iw, ih):
    """The porch front (v 0 = top): clay rim and the glowing arched fire mouth."""
    col = clay(U, V, iw, ih, '#a8683a', 31)
    x, y = (U - 0.5) / 0.38, (V - 0.42) / 0.38
    arch = ((np.abs(x) < 1) & (V > 0.42)) | (np.hypot(x, y) < 1)
    col = lay(col, '#2a160c', arch * 1.0)
    inner = ((np.abs(x) < 0.8) & (V > 0.42)) | (np.hypot(x, y) < 0.8)
    col = lay(col, '#ff8a1e', inner * 1.0)
    col = lay(col, '#ffc04a', (inner & (V > 0.55) & (np.abs(x) < 0.6)) * 1.0)
    return lay(col, '#fff0a0', (inner & (V > 0.72) & (np.abs(x) < 0.3)) * 1.0)


def p_hide(base, seed):
    def f(U, V, iw, ih):
        col = clay(U, V, iw, ih, base, seed, amp=0.08)
        col = lay(col, C(base) * 0.74, (np.abs(np.modf(U * 7 + 0.3 * noise_img(U, V, iw, ih, 0.5, seed))[0] - 0.5) > 0.45) * 1.0)
        col = lay(col, C(base) * 1.1, (np.abs(np.modf(U * 7)[0] - 0.25) < 0.07) * 1.0)
        return lay(col, C(base) * 0.7, (V > 0.92) * 1.0)
    return f


def p_bones(U, V, iw, ih):
    """Stacked mammoth jaws and long bones (v 0 = top): pale knobs in rows on dark gaps."""
    col = fill(U, '#5e4b38')
    for r in range(3):
        ph = np.modf(U * 9 + 0.5 * r)[0]
        vv = (V - (r + 0.5) / 3) * 3
        knob = np.hypot((ph - 0.5) * 2.0, vv * 1.4) < 0.75
        col = lay(col, '#e2d6bc', knob * 1.0)
        col = lay(col, '#b6a587', (knob & (vv > 0.25)) * 1.0)
    return col * (0.9 + 0.2 * noise_img(U, V, iw, ih, 0.2, 33))[..., None]


for k, (x, y, r, h, m) in enumerate(KILNS):
    A.paint('kwall%d' % k, p_kwall(m / 360.0, 10 + k))
    A.paint('kdome%d' % k, p_kdome(m / 360.0, 20 + k))
A.paint('porch', lambda U, V, iw, ih: clay(U, V, iw, ih, '#a8683a', 30))
A.paint('mouth', p_mouth)
A.paint('hide', p_hide(HIDE, 34))
A.paint('hide2', p_hide('#c9b086', 35))
A.paint('bones', p_bones)
A.paint('ivory', lambda U, V, iw, ih: lay(clay(U, V, iw, ih, IVORY, 36, amp=0.05), '#bfae8c', (V > 0.85) * 1.0))
A.paint('pole', lambda U, V, iw, ih: clay(U, V, iw, ih, '#5a3e24', 37))
A.paint('ash', lambda U, V, iw, ih: clay(U, V, iw, ih, '#3d3631', 38, amp=0.15))
A.paint('hut_top', lambda U, V, iw, ih: lay(p_hide('#cdb68c', 39)(U, V, iw, ih), '#2b211b',
                                             (np.hypot(U - 0.5, V - 0.5) < 0.16) * 1.0))

B = G.Builder()
P = 'solid'


# ---- the kilns
def kiln(k, x, y, r, crown, mouth):
    wall_top = crown * 0.3
    SB.tapered(B, A, P, x, y, r + 1.2, r, G.BASE, 0.0, 'kwall%d' % k, seg=16)
    S.ring_band(B, A, P, x, y, r, r * 0.94, 0.0, wall_top, 'kwall%d' % k, seg=16)
    S.cap_dome(B, A, P, x, y, r * 0.94, wall_top, crown, 0.55, 'kdome%d' % k, seg=16, rings=4)
    S.disc_poly(B, A, P, x, y, 0.6, crown - 0.08, 'ash', seg=8)
    # the stoke-hole porch, its front the glowing mouth
    a = math.radians(mouth)
    pw, pd, ph = r * 0.85, r * 0.55, r * 0.78
    B.set_frame(x + (r * 0.8 + pd / 2) * math.cos(a), y + (r * 0.8 + pd / 2) * math.sin(a), mouth)
    S.frustum(B, A, P, 0.0, 0.0, (pd, pw), (pd * 0.8, pw * 0.82), 0.0, ph, 'porch', 'porch', under='porch', base=G.BASE, faces='nswt')
    S.frustum(B, A, 'glow', 0.0, 0.0, (pd, pw), (pd * 0.8, pw * 0.82), 0.0, ph, 'mouth', None, under='porch', base=G.BASE, faces='e')
    B.set_frame()


for k, kl in enumerate(KILNS):
    kiln(k, *kl)


# ---- the mammoth-bone hut: a ring of stacked bones, a hide dome, a tusk arch over the door
def tusk(p0, ang, L, r=0.45, bend=0.6):
    """A curved tusk from p0 rising and bending toward `ang` (degrees), 4 segments."""
    a = math.radians(ang)
    pts = []
    for i in range(5):
        t = i / 4.0
        pts.append(np.array([p0[0] + math.cos(a) * L * bend * t ** 1.7, p0[1] + math.sin(a) * L * bend * t ** 1.7,
                             p0[2] + L * math.sin(math.pi / 2 * t)]))
    for i in range(4):
        SB.rail(B, A, P, pts[i], pts[i + 1], r * (1 - 0.15 * i), 'ivory')


hx, hy, hr, hh, hd = HUT
SB.tapered(B, A, P, hx, hy, hr + 1.0, hr, G.BASE, 0.0, 'bones', seg=14)
S.ring_band(B, A, P, hx, hy, hr, hr * 0.9, 0.0, 3.2, 'bones', seg=14, u_rep=2.0)
S.cap_dome(B, A, P, hx, hy, hr * 0.9, 3.2, hh, 0.7, 'hide', seg=14, rings=4)
S.disc_poly(B, A, P, hx, hy, 0.72, hh - 0.08, 'ash', seg=8)
a = math.radians(hd)
dx, dy = math.cos(a), math.sin(a)
tx, ty = -dy, dx
cx, cy = hx + dx * (hr + 0.4), hy + dy * (hr + 0.4)
for s in (-1, 1):
    tusk((cx + tx * 1.9 * s, cy + ty * 1.9 * s, -1.0), math.degrees(math.atan2(-ty * s, -tx * s)), 7.2, r=0.5, bend=0.32)
B.set_frame(cx - dx * 0.5, cy - dy * 0.5, hd)
S.frustum(B, A, P, 0.0, 0.0, (1.6, 3.0), (1.4, 2.6), 0.0, 3.6, {'e': 'ash', 'w': 'hide2', 'n': 'hide2', 's': 'hide2'}, 'hide2', faces='nsewt')
B.set_frame()

# ---- an open frame of tusks (a hut going up) between the kilns
FX, FY = 1.5, 1.0
for k in range(6):
    ang = 60 * k + 15
    a = math.radians(ang)
    tusk((FX + 3.6 * math.cos(a), FY + 3.6 * math.sin(a), -1.0), ang + 180, 7.4, r=0.42, bend=0.5)

# ---- a drying rack with two hides
RX, RY, RL = 2.0, 11.0, 8.0
for s in (-1, 1):
    for e in (-1, 1):
        SB.rail(B, A, P, (RX + e * RL / 2, RY + s * 1.8, -1.0), (RX + e * RL / 2, RY, 6.2), 0.22, 'pole')
SB.rail(B, A, P, (RX - RL / 2 - 0.4, RY, 6.0), (RX + RL / 2 + 0.4, RY, 6.0), 0.2, 'pole')
for s in (-1, 1):
    B.poly(P, np.array([[RX - RL / 2 + 0.5, RY + s * 1.5, 1.4], [RX + RL / 2 - 0.5, RY + s * 1.5, 1.4], [RX + RL / 2 - 0.5, RY + s * 0.15, 5.8],
                        [RX - RL / 2 + 0.5, RY + s * 0.15, 5.8]]), G.quad_uv(A.uv('hide' if s < 0 else 'hide2')), out=(0, s, 0.4), local=False)
    B.poly(P, np.array([[RX - RL / 2 + 0.5, RY + s * 1.45, 1.4], [RX + RL / 2 - 0.5, RY + s * 1.45, 1.4], [RX + RL / 2 - 0.5, RY + s * 0.1, 5.8],
                        [RX - RL / 2 + 0.5, RY + s * 0.1, 5.8]]), G.quad_uv(A.uv('hide2')), out=(0, -s, -0.4), local=False)


# ------------------------------------------------------------------------------------------------ contact sheets
PIECES = [(x, y, r + 2.5) for (x, y, r, h, m) in KILNS] + [(hx, hy, hr + 2.5), (FX, FY, 5.5), (RX, RY, 4.5)]


def near(X, Y):
    d = np.full(X.shape, 1e9)
    for (x, y, r) in PIECES:
        d = np.minimum(d, np.hypot(X - x, Y - y) - r)
    return d


def ground(X, Y):
    P3 = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    nz = tk.fbm(P3, 1 / 2.0, 3, 71).reshape(X.shape)
    big = tk.fbm(P3, 1 / 6.0, 2, 72).reshape(X.shape)
    rgb = G.mix_rgb(C('#6e5c44'), C('#8f7a5a'), np.clip(big * 1.4 - 0.2, 0, 1)) * (0.85 + 0.25 * nz)[..., None]
    ash = np.zeros(X.shape)
    for (x, y, r, h, m) in KILNS:
        a = math.radians(m)
        ash = np.maximum(ash, np.clip(1 - np.hypot(X - x - math.cos(a) * (r + 2.5), Y - y - math.sin(a) * (r + 2.5)) / 3.0, 0, 1))
    rgb = G.mix_rgb(rgb, C('#2e2924'), ash * 0.85)
    a = 0.7 * tk.smoothstep(2.0, -1.5, near(X, Y) + 1.5 * (big - 0.5))
    return rgb, a


S.decal(B, A, 'decal', 18.0, solids=(P,), ground=ground, mask=None, shade=0.45, ao_k=0.4, z=2.5, n=8)

SPEC = [(P, 'opaque', {}), ('glow', 'opaque', {'emissive': (0.75, 0.75, 0.75)}), ('decal', 'blend', {})]
META = {
    'type': 'BUILDING_HZ_DOLNI_VESTONICE',
    'art_define': 'ART_DEF_BUILDING_HZ_DOLNI_VESTONICE',
    'LSystem': LSYS,
    'nif': 'Art/Terrain/Horizons/%s/%s.nif' % (NAME, NAME),
    'fInterfaceScale': 1.2,
    'facing': ('a camp that reads from every corner: kiln mouths glow south-west, south-east and north-east, the bone '
               'hut door faces north-west.'),
}
NOTES = ('Kilns of Dolni Vestonice v2: three domed clay kilns (r 5.8 / 4.6 / 4.0, crowns 10 / 8.4 / 7.4) with glowing '
         'stoke-hole porches and smoke-black crowns; a mammoth-bone hut r 6 to 10 with a hide dome and a tusk arch; an '
         'open tusk frame; a hide drying rack; contact sheets round each piece at z 2.5.')

if __name__ == '__main__':
    S.main(NAME, B, A, SPEC, META, NOTES, neighbours=('stonehenge', 'kremlin', 'angkor_wat'))
