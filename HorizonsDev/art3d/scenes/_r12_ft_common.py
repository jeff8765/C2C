# -*- coding: ascii -*-
"""Stage-feature models of round 12, batch KS (the terraforming stages of Mars, the Moon and Venus).

A stage feature can lie on hundreds of plots at once, under improvements and beside cities, so every model is a
cheap, LOW scatter of 5-12 objects over about half the plot (no plot-sized sheet, no carpet):

    decal()   a flat soft-edged patch (a 10-gon fan, 8 triangles) floating 2.5 units up (README: flat decals on
              land and space ground z >= 2.5), its irregular outline painted in the texture's alpha
    lump()    a low cushion / slab / drift: a top vertex, one middle ring and a base ring sunk to z -1.5 (no
              vertical side; 2 x seg + seg triangles)
    cards()   (round 8) vertical cutout cards for reeds
    place()   wrap-around scatter (round 8's wrap_scatter): spacing is measured across the plot edges, so a field of
              identical neighbours does not crowd at the plot lines

The features of one body share ONE 256 x 256 DXT5 texture in one folder (hz_ft_mars/, hz_ft_moon/,
hz_ft_venus/; bare file name beside the nifs). body_atlas(body) paints every swatch of that body
deterministically, so each scene script writes byte-identical copies of the shared texture.
Budget: at most about 300 triangles per model.
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import numpy as np  # noqa: E402

import _r8_gfx_improvements_common as G  # noqa: E402
from _r8_gfx_improvements_common import C  # noqa: E402
import _r12_model_c_common as R  # noqa: E402
import meshkit as mk  # noqa: E402
import texkit as tk  # noqa: E402

ZD = 2.5
# Stage G1 (r12-bench3, 2026-12-02): how the flat decals ('ground', 'glow') are drawn, per body. '' = as passes 1-3
# (blended, NO depth write, z 2.5); 'zw' = blended WITH depth write and alpha test threshold DECAL_ZW_THRESHOLD;
# 'lift' = as '' but DECAL_LIFT units higher; 'cutout' = alpha test 128 with depth write (hard edge).
# HZ_FT_DECAL_MODES=<v0>,<v1>,<v2> (test variants, one mode per variety file) overrides it for every body.
# 'opaque' = no alpha property (diagnostic: square-ish 10-gons); 'cutnb' = alpha TEST only, no blending (threshold
# DECAL_CUTNB_THRESHOLD), 'lift<n>' = blended, n units higher.
# VENUS = 'cutnb' (Stage G1 verdict, runs r12_G1_pic1-3): on TERRAIN_VENUS (venusblend.dds, the bright ground) the exe
# draws the terrain OVER the blended decals (seen: blend as installed, blend_zw - depth write does not help -, and blend
# lifted 12 units only partly visible; 'cutout' 0x12ED and lift 3.5 were not pictured); parts without blending (opaque,
# cutnb) show on all three Venus terrains. Mars / Moon stay as they were.
DECAL_MODE = {'mars': '', 'moon': '', 'venus': 'cutnb'}
DECAL_ZW_THRESHOLD = 24
DECAL_LIFT = 3.5
DECAL_CUTNB_THRESHOLD = 128
_CUR = {'mode': ''}             # the mode of the model being built (set by run() per variety)


def decal_modes(body):
    env = os.environ.get('HZ_FT_DECAL_MODES')
    if env:
        m = [x.strip() for x in env.split(',')]
        assert len(m) == 3 and all(x in ('', 'zw', 'lift', 'cutout', 'opaque', 'cutnb') or re.match(r'lift\d+$', x)
                                   for x in m), env
        return m
    return [DECAL_MODE[body]] * 3


def decal_lift(mode):
    """How far mode `mode` lifts the decals ('lift' = DECAL_LIFT, 'lift12' = 12 units, else 0)."""
    if mode == 'lift':
        return DECAL_LIFT
    if mode.startswith('lift'):
        return float(mode[4:])
    return 0.0


def decal_spec(mode):
    """SPEC_DEFAULT with the decal parts ('ground', 'glow') drawn the way `mode` says. 'opaque' (no alpha property)
    and 'cutnb' (alpha TEST only, no blending: nifkit kind 'cutout_nb') stay out of the engine's sorted alpha pass."""
    if mode == 'zw':
        kind, kw = 'blend_zw', {'threshold': DECAL_ZW_THRESHOLD}
    elif mode == 'cutout':
        kind, kw = 'cutout', {}
    elif mode == 'opaque':
        kind, kw = 'opaque', {}
    elif mode == 'cutnb':
        kind, kw = 'cutout_nb', {'threshold': DECAL_CUTNB_THRESHOLD}
    else:
        return SPEC_DEFAULT
    return [(p, kind if p in ('ground', 'glow') else k, dict(kw_, **kw) if p in ('ground', 'glow') else kw_)
            for p, k, kw_ in SPEC_DEFAULT]


TERRAINS = {
    'mars': ['martian_plains', 'martian_barren', 'martian_rocky', 'martian_desert', 'martian_dunes',
             'martian_permafrost'],
    'moon': ['lunar_regolith', 'lunar_mare', 'lunar_highland', 'lunar_rille', 'lunar_dome'],
    'venus': ['venus_highlands', 'venus', 'venus_lowlands'],
}


# ================================================================================================ painting helpers
def _grid(iw, ih):
    u = (np.arange(iw) + 0.5) / iw
    v = (np.arange(ih) + 0.5) / ih
    return np.meshgrid(u, v)


def _noise(U, V, scale, seed, octaves=3, sx=1.0, sy=1.0):
    P = np.stack([U.ravel() * 64 * sx, V.ravel() * 64 * sy, np.zeros(U.size)], 1)
    return tk.fbm(P, scale, octaves, seed).reshape(U.shape)


def blob(U, V, seed, rough=0.42, r_in=0.55, r_out=0.88):
    """Soft irregular blob alpha, exactly 0 beyond r = 0.9 of the swatch's inscribed circle (the decal 10-gon)."""
    r = np.hypot(U - 0.5, V - 0.5) / 0.5
    n = _noise(U, V, 1 / 9.0, seed)
    a = tk.smoothstep(r_out, r_in, r + rough * (n - 0.5))
    return a * (r < 0.9)


def dots(U, V, n, rmin, rmax, seed):
    """n random round dots (rosettes, cushions) -> mask 0..1 and a per-dot id map (-1 outside)."""
    rng = np.random.default_rng(seed)
    m = np.zeros(U.shape)
    ids = -np.ones(U.shape)
    for k in range(n):
        cx, cy = rng.uniform(0.12, 0.88, 2)
        r = rng.uniform(rmin, rmax)
        d = np.hypot(U - cx, V - cy) / r
        a = tk.smoothstep(1.0, 0.75, d)
        ids = np.where(a > m, k, ids)
        m = np.maximum(m, a)
    return m, ids


def rgba(col, a):
    return np.concatenate([np.clip(col, 0, 1), np.clip(a, 0, 1)[..., None]], -1)


# ================================================================================================ swatches
def p_seep(seed, puddle=True):
    def f(U, V, iw, ih):
        n1, n2 = _noise(U, V, 1 / 5.0, seed + 1), _noise(U, V, 1 / 1.6, seed + 2)
        a = blob(U, V, seed, rough=0.55, r_in=0.45, r_out=0.95)
        col = G.mix_rgb(C('#4a2a1c'), C('#35201a'), n1) * (0.85 + 0.3 * n2)[..., None]
        col = G.mix_rgb(col, C('#6e3c22'), tk.smoothstep(0.75, 0.2, a) * 0.8)        # damp fringe, rust-brown
        if puddle:
            r = np.hypot((U - 0.52) * 1.25, V - 0.47) / 0.5
            pr = r + 0.5 * (_noise(U, V, 1 / 7.0, seed + 3) - 0.5)
            brine = tk.smoothstep(0.30, 0.25, pr)
            rim = tk.smoothstep(0.20, 0.27, pr) * tk.smoothstep(0.38, 0.31, pr)
            col = G.mix_rgb(col, C('#c9bfae') * (0.9 + 0.15 * n2)[..., None], rim * 0.65)  # salt rim
            col = G.mix_rgb(col, C('#232a2f') + 0.08 * (1 - V)[..., None], brine)       # brine, sky sheen
        return rgba(col, a)
    return f


def p_frost(seed):
    def f(U, V, iw, ih):
        streak = _noise(U, V, 1 / 3.0, seed, sx=0.25, sy=2.2)
        a = tk.smoothstep(0.52, 0.68, streak) * blob(U, V, seed + 5, rough=0.5, r_in=0.35, r_out=0.85)
        col = G.fill(U, '#e8ecef') * (0.92 + 0.1 * _noise(U, V, 1 / 1.5, seed + 1))[..., None]
        return rgba(col, a * 0.9)
    return f


def p_streak(seed):
    """A wet seep streak (pass 3): a long dark band along U, wavy, tapering at both ends, a few side runnels."""
    def f(U, V, iw, ih):
        w = 0.24 + 0.10 * (_noise(U, V * 0, 1 / 6.0, seed) - 0.5) * 2
        w = w * np.clip(np.sin(np.pi * np.clip((U - 0.05) / 0.9, 0, 1)), 0, 1) ** 0.6
        c = 0.5 + 0.12 * (_noise(U, V * 0, 1 / 9.0, seed + 1) - 0.5) * 2
        d = np.abs(V - c)
        a = tk.smoothstep(w + 0.10, w - 0.06, d)
        side = tk.smoothstep(0.56, 0.62, _noise(U, V, 1 / 2.0, seed + 2, sx=0.4, sy=2.0)) * tk.smoothstep(0.42, 0.2, d)
        a = np.maximum(a, side * 0.7) * (np.hypot(U - 0.5, V - 0.5) < 0.45)
        n1 = _noise(U, V, 1 / 3.0, seed + 3)
        col = G.mix_rgb(C('#3d2418'), C('#2c1a13'), n1)
        col = G.mix_rgb(col, C('#6a3a22'), tk.smoothstep(0.3, 0.9, d / np.maximum(w, 1e-3)) * 0.7)
        return rgba(col, a)
    return f


def p_bigpool(seed):
    """A larger brine pool (pass 3): dark glossy water filling most of the patch, a thin pale salt rim, wet margin."""
    def f(U, V, iw, ih):
        r = np.hypot((U - 0.5) * 1.15, V - 0.5) / 0.5
        rr = r + 0.45 * (_noise(U, V, 1 / 8.0, seed) - 0.5)
        brine = tk.smoothstep(0.62, 0.55, rr)
        rim = tk.smoothstep(0.52, 0.58, rr) * tk.smoothstep(0.70, 0.63, rr)
        col = G.mix_rgb(C('#4a2a1c'), C('#35201a'), _noise(U, V, 1 / 4.0, seed + 1))
        col = G.mix_rgb(col, C('#c9bfae'), rim * 0.6)
        col = G.mix_rgb(col, C('#1f272d') + 0.10 * (1 - V)[..., None], brine)
        a = tk.smoothstep(0.9, 0.75, rr) * (r < 0.9)
        return rgba(col, a)
    return f


def p_shadow(U, V, iw, ih):
    r = np.hypot(U - 0.5, V - 0.5) / 0.5
    return rgba(G.fill(U, '#101010'), 0.45 * tk.smoothstep(0.9, 0.3, r))


def p_lichen(seed, n=60):
    def f(U, V, iw, ih):
        a0 = blob(U, V, seed, rough=0.5, r_in=0.55, r_out=0.95)
        m, ids = dots(U, V, n, 0.03, 0.07, seed + 1)
        pal = [C('#2a3424'), C('#6f7c5c'), C('#a99a3c'), C('#a8602c'), C('#3d4a2e'), C('#58654a'), C('#2f3b27')]
        rng = np.random.default_rng(seed + 2)
        pick = rng.integers(0, len(pal), n)
        col = G.mix_rgb(C('#3b4429'), C('#4a3a26'), _noise(U, V, 1 / 5.0, seed + 5))   # dark crust between rosettes
        for k in range(n):
            col = np.where((ids == k)[..., None], pal[pick[k]], col)
        n2 = _noise(U, V, 1 / 1.3, seed + 3)
        col = col * (0.8 + 0.35 * n2)[..., None]
        ring = (m > 0.25) & (m < 0.6)
        col = G.lay(col, '#d8cfa0', ring * 0.15)                     # paler rosette rims
        a = a0 * np.maximum(m, 0.8 * tk.smoothstep(0.30, 0.55, _noise(U, V, 1 / 4.0, seed + 4)))
        return rgba(col, a)
    return f


def p_moss(base, seed):
    def f(U, V, iw, ih):
        n = _noise(U, V, 1 / 1.4, seed)
        col = G.fill(U, base) * (0.75 + 0.45 * n)[..., None]
        return rgba(col, np.ones(U.shape))
    return f


def p_rock(base, seed):
    def f(U, V, iw, ih):
        n, n2 = _noise(U, V, 1 / 2.0, seed), _noise(U, V, 1 / 6.0, seed + 1)
        col = G.fill(U, base) * (0.7 + 0.5 * n)[..., None]
        col = G.lay(col, '#2a201a', tk.smoothstep(0.62, 0.7, n2) * 0.5)
        return rgba(col, np.ones(U.shape))
    return f


def p_heath(seed):
    def f(U, V, iw, ih):
        a0 = blob(U, V, seed, rough=0.6, r_in=0.4, r_out=0.9)
        m, ids = dots(U, V, 34, 0.04, 0.09, seed + 1)
        pal = [C('#24401f'), C('#2f5326'), C('#8a6b33'), C('#3b5a2a'), C('#6d5a2f'), C('#1d3519')]
        rng = np.random.default_rng(seed + 2)
        pick = rng.integers(0, len(pal), 34)
        col = G.fill(U, '#38422e')
        for k in range(34):
            col = np.where((ids == k)[..., None], pal[pick[k]], col)
        n2 = _noise(U, V, 1 / 1.2, seed + 3)
        col = col * (0.75 + 0.45 * n2)[..., None]
        fl = (n2 > 0.80) & (m > 0.5)
        col = G.lay(col, '#e6e0f0', fl * 0.8)                         # tiny pale flowers
        a = a0 * np.maximum(m, 0.75 * tk.smoothstep(0.3, 0.6, _noise(U, V, 1 / 4.0, seed + 4)))
        return rgba(col, a)
    return f


def p_green_strip(seed):
    """A strip of fields and lawns under a vault (cutout): long field strips, a path along the middle."""
    def f(U, V, iw, ih):
        e = np.minimum(np.minimum(U, 1 - U) / 0.10, np.minimum(V, 1 - V) / 0.22)
        a = (e + 0.6 * (_noise(U, V, 1 / 3.0, seed) - 0.5) > 0.55).astype(np.float64)
        band = np.floor(U * 7)
        pal = [C('#4f8a35'), C('#6a9a3a'), C('#3f7a33'), C('#8aa84a'), C('#5c8f3c')]
        col = G.fill(U, '#4f8a35')
        for k in range(7):
            col = np.where((band == k)[..., None], pal[(k * 3 + seed) % len(pal)], col)
        col = col * (0.85 + 0.25 * _noise(U, V, 1 / 1.3, seed + 1))[..., None]
        col = G.lay(col, '#c9c2a8', (np.abs(V - 0.5) < 0.035) * 1.0)
        col = G.lay(col, '#f2e6b0', (_noise(U, V, 1 / 0.9, seed + 2) > 0.78) * 0.5)   # warm lamp-lit specks
        return rgba(col, a)
    return f


def p_glass(U, V, iw, ih):
    """Vault glazing: pale panes (alpha 0.28) on a lattice (alpha 0.85)."""
    gu = np.abs(((U * 12) % 1.0) - 0.5) > 0.42
    gv = np.abs(((V * 6) % 1.0) - 0.5) > 0.40
    lat = gu | gv
    col = np.where(lat[..., None], C('#e2e6e8'), C('#bcd8ea'))
    col = G.lay(col, '#ffffff', tk.smoothstep(0.35, 0.0, np.abs(V - 0.5)) * 0.35 * (~lat))   # sheen on the crown
    a = np.where(lat, 0.8, 0.22)
    return rgba(col, a)


def p_crust(seed):
    """Cooling basalt (pass 2): dark plates whose crack network glows - a bright orange core in a dull-red halo,
    fading to black toward the patch rim. Drawn in the emissive 'glow' part: dark texels stay dark, the seams shine."""
    def f(U, V, iw, ih):
        a0 = blob(U, V, seed, rough=0.55, r_in=0.5, r_out=0.9)
        n1 = _noise(U, V, 1 / 6.0, seed + 1)
        c1 = np.abs(_noise(U, V, 1 / 10.0, seed + 2) - 0.5)
        c2 = np.abs(_noise(U, V, 1 / 6.0, seed + 3) - 0.5)
        halo = np.maximum(tk.smoothstep(0.075, 0.02, c1), 0.8 * tk.smoothstep(0.055, 0.015, c2))
        core = np.maximum(tk.smoothstep(0.03, 0.008, c1), 0.8 * tk.smoothstep(0.022, 0.006, c2))
        fade = tk.smoothstep(0.95, 0.25, np.hypot(U - 0.5, V - 0.5) / 0.5)
        col = G.mix_rgb(C('#141312'), C('#26231f'), n1) * (0.85 + 0.25 * _noise(U, V, 1 / 1.2, seed + 4))[..., None]
        col = G.mix_rgb(col, C('#7a1c08'), halo * fade)
        col = G.mix_rgb(col, C('#ff8a2a'), core * fade)
        return rgba(col, a0)
    return f


def p_glow(seed):
    def f(U, V, iw, ih):
        a0 = blob(U, V, seed, rough=0.55, r_in=0.5, r_out=0.9)
        c1 = np.abs(_noise(U, V, 1 / 7.0, seed + 2) - 0.5)
        c2 = np.abs(_noise(U, V, 1 / 4.0, seed + 3) - 0.5)
        line = np.maximum(tk.smoothstep(0.03, 0.006, c1), 0.8 * tk.smoothstep(0.022, 0.005, c2))
        fade = tk.smoothstep(0.85, 0.2, np.hypot(U - 0.5, V - 0.5) / 0.5)   # seams fade to black outward
        col = G.mix_rgb(C('#a02408'), C('#ff7a2a'), line ** 2)
        return rgba(col, a0 * line * fade)
    return f


def p_snow(seed):
    def f(U, V, iw, ih):
        a = blob(U, V, seed, rough=0.55, r_in=0.6, r_out=0.95)
        n = _noise(U, V, 1 / 2.5, seed + 1, sx=0.5, sy=1.6)
        col = G.mix_rgb(C('#dfe9f2'), C('#f7fbff'), n) * (0.95 + 0.08 * _noise(U, V, 1 / 1.0, seed + 2))[..., None]
        col = G.lay(col, '#b9cad8', tk.smoothstep(0.64, 0.76, n) * 0.3)                  # wind ripples
        return rgba(col, a)
    return f


def p_pool(seed):
    """A shallow lake: dark blue-green water, a pale shore, a reed-green rim, soft outer edge."""
    def f(U, V, iw, ih):
        r = np.hypot((U - 0.5) * 1.1, V - 0.5) / 0.5
        n = _noise(U, V, 1 / 8.0, seed)
        rr = r + 0.38 * (n - 0.5)
        water = tk.smoothstep(0.58, 0.52, rr)
        shore = tk.smoothstep(0.50, 0.56, rr) * tk.smoothstep(0.66, 0.60, rr)
        col = G.mix_rgb(C('#3a6e45'), C('#4f7f3a'), _noise(U, V, 1 / 1.5, seed + 1))      # reeds and grass
        col = G.mix_rgb(col, C('#b9a77a'), shore * 0.7)
        deep = tk.smoothstep(0.55, 0.15, rr)
        wcol = G.mix_rgb(C('#2f6b6a'), C('#1d4656'), deep) + 0.06 * (1 - V)[..., None]
        col = G.mix_rgb(col, wcol, water)
        a = tk.smoothstep(0.9, 0.72, rr) * (r < 0.9)
        return rgba(col, a)
    return f


def p_crops(seed):
    def f(U, V, iw, ih):
        a = blob(U, V, seed, rough=0.45, r_in=0.5, r_out=0.9)
        band = np.floor((U * 0.8 + V * 0.6) * 9)
        pal = [C('#5f8f2f'), C('#87a33a'), C('#a59a45'), C('#4d7f2c')]
        col = G.fill(U, '#5f8f2f')
        for k in range(12):
            col = np.where((band == k)[..., None], pal[k % 4], col)
        rows = np.abs((((U * 0.8 + V * 0.6) * 60) % 1.0) - 0.5) > 0.32
        col = G.lay(col, '#6a5a3a', rows * 0.35)
        return rgba(col, a)
    return f


def p_steam(U, V, iw, ih):
    r = np.abs(U - 0.5) / (0.18 + 0.32 * (1 - V))
    a = tk.smoothstep(1.0, 0.3, r) * tk.smoothstep(0.0, 0.25, V) * tk.smoothstep(1.0, 0.75, V)
    a = a * (0.6 + 0.4 * _noise(U, V, 1 / 2.0, 7))
    return rgba(G.fill(U, '#e8e2dc'), 0.55 * a)


def p_reed(U, V, iw, ih):
    return G.p_reeds(seed=5, stems=14, head='#6b5a2c', stem='#5e7a34')(U, V, iw, ih)


def body_atlas(body):
    A = G.Atlas(256)
    if body == 'mars':
        A.add('seep_a', 0, 0, 128, 128, pad=1)
        A.add('lichen_a', 128, 0, 128, 128, pad=1)
        A.grid(['seep_b', 'lichen_b', 'frost', 'lichen_c'], 0, 128, 4, 64, pad=1)
        A.grid(['rock', 'streak', 'bigpool'], 0, 192, 4, 64, pad=1)
        A.grid(['moss', 'crust_orange', 'moss_grey'], 192, 192, 2, 32, pad=1)
        A.paint('streak', p_streak(55))
        A.paint('bigpool', p_bigpool(57))
        A.paint('seep_a', p_seep(11, True))
        A.paint('seep_b', p_seep(23, False))
        A.paint('lichen_a', p_lichen(31))
        A.paint('lichen_b', p_lichen(37, 40))
        A.paint('lichen_c', p_lichen(41, 30))
        A.paint('frost', p_frost(51))
        A.paint('rock', p_rock('#6a3426', 61))
        A.paint('moss', p_moss('#3e5a2c', 62))
        A.paint('crust_orange', p_moss('#b5672c', 63))
        A.paint('moss_grey', p_moss('#7e8a6c', 64))
    elif body == 'moon':
        A.add('heath_a', 0, 0, 128, 128, pad=1)
        A.add('green_strip', 128, 0, 128, 64, pad=1)
        A.add('glass', 128, 64, 128, 64, pad=1)
        A.grid(['heath_b', 'heath_c', 'moss', 'sedge'], 0, 128, 4, 64, pad=1)
        A.grid(['rubble', 'shadow'], 0, 192, 4, 64, pad=1)
        A.grid(['mast', 'bronze', 'shrub', 'rib'], 128, 192, 2, 32, pad=1)
        A.paint('shadow', p_shadow)
        A.paint('rib', p_moss('#eef0f0', 87))
        A.paint('heath_a', p_heath(71))
        A.paint('heath_b', p_heath(73))
        A.paint('heath_c', p_heath(79))
        A.paint('green_strip', p_green_strip(2))
        A.paint('glass', p_glass)
        A.paint('moss', p_moss('#2c4a24', 81))
        A.paint('sedge', p_moss('#8b6c34', 82))
        A.paint('mast', p_moss('#d4d6d8', 83))
        A.paint('rubble', p_rock('#6f6d6a', 84))
        A.paint('bronze', p_moss('#6e5a30', 85))
        A.paint('shrub', p_moss('#2f4a2a', 86))
    elif body == 'venus':
        A.add('crust', 0, 0, 128, 128, pad=1)
        A.add('snow', 128, 0, 128, 128, pad=1)
        A.add('pool', 0, 128, 128, 128, pad=1)
        A.grid(['glow', 'slab', 'drift'], 128, 128, 2, 64, pad=1)
        A.grid(['crops', 'steam', 'reed', 'block'], 192, 192, 2, 32, pad=1)
        A.paint('steam', p_steam)
        A.paint('reed', p_reed)
        A.paint('block', p_moss('#eef4fa', 99))
        A.paint('crust', p_crust(91))
        A.paint('glow', p_glow(91))           # the same seed as the crust: the glow follows its cracks
        A.paint('slab', p_rock('#5d5852', 93))
        A.paint('snow', p_snow(95))
        A.paint('drift', p_moss('#eef4fa', 96))
        A.paint('pool', p_pool(97))
        A.paint('crops', p_crops(98))
    else:
        raise ValueError(body)
    return A


# ================================================================================================ geometry
def decal(B, A, part, x, y, rx, ry, rot, cell, z=ZD, seg=10):
    z += decal_lift(_CUR['mode'])
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    lx, ly = rx * np.cos(a), ry * np.sin(a)
    pts = np.stack([x + c * lx - s * ly, y + s * lx + c * ly, np.full(seg, z)], 1)
    u0, v0, u1, v1 = A.uv(cell)
    uv = np.stack([u0 + (u1 - u0) * (0.5 + 0.5 * np.cos(a)), v0 + (v1 - v0) * (0.5 - 0.5 * np.sin(a))], 1)
    B.poly(part, pts, uv, out=(0, 0, 1), local=False)


def lump(B, A, part, x, y, rx, ry, h, rot, cell, seg=7, z0=-1.5, mid=0.62, seed=0, amp=0.18):
    """A low cushion: a top vertex at h, a middle ring at (mid r, 0.72 h), a base ring at (r, z0)."""
    rng = np.random.default_rng(seed)
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False) + rng.uniform(0, 1)
    k0 = 1 + amp * rng.uniform(-1, 1, seg)
    k1 = 1 + amp * rng.uniform(-1, 1, seg)
    ring0 = np.stack([rx * k0 * np.cos(a), ry * k0 * np.sin(a), np.full(seg, z0)], 1)
    ring1 = np.stack([mid * rx * k1 * np.cos(a), mid * ry * k1 * np.sin(a), np.full(seg, 0.72 * h)], 1)
    top = np.array([[0.0, 0.0, h]])
    v = np.vstack([top, ring1, ring0])
    f = []
    for j in range(seg):
        jn = (j + 1) % seg
        f.append((0, 1 + j, 1 + jn))
        f += [(1 + j, 1 + seg + j, 1 + seg + jn), (1 + j, 1 + seg + jn, 1 + jn)]
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    w = v.copy()
    w[:, 0] = x + c * v[:, 0] - s * v[:, 1]
    w[:, 1] = y + s * v[:, 0] + c * v[:, 1]
    m = mk.Mesh(w, np.array(f, np.int64))
    if np.mean(m.face_normals()[:, 2]) < 0:
        m.f = m.f[:, ::-1].copy()
    m.smooth_normals()
    u0, v0, u1, v1 = A.uv(cell)
    R_ = max(rx, ry) * (1 + amp)
    m.uv = np.stack([u0 + (u1 - u0) * np.clip(0.5 + v[:, 0] / (2 * R_), 0, 1),
                     v0 + (v1 - v0) * np.clip(0.5 - v[:, 1] / (2 * R_), 0, 1)], 1)
    B.add_mesh(part, m, local=False)


def vault(B, A, part, x, y, rx, ry, h, rot, cell, seg=12, rings=3, z0=-1.5):
    """A glazed barrel-vault segment: half an ellipsoid (its ends slope down to the ground, no vertical edge),
    top-down uvs with u along the length."""
    m = mk.ellipsoid(rx, ry, h - z0, seg=seg, rings=rings, z0=z0, upper_only=True)
    p0, p1, p2 = m.v[m.f[:, 0]], m.v[m.f[:, 1]], m.v[m.f[:, 2]]
    keep = np.linalg.norm(np.cross(p1 - p0, p2 - p0), axis=1) > 1e-6
    m.f = m.f[keep]
    if np.mean(m.face_normals()[:, 2]) < 0:
        m.f = m.f[:, ::-1].copy()
    v = m.v.copy()
    u0, v0, u1, v1 = A.uv(cell)
    m.uv = np.stack([u0 + (u1 - u0) * (0.5 + v[:, 0] / (2 * rx)), v0 + (v1 - v0) * (0.5 - v[:, 1] / (2 * ry))], 1)
    c, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    m.v[:, 0] = x + c * v[:, 0] - s_ * v[:, 1]
    m.v[:, 1] = y + s_ * v[:, 0] + c * v[:, 1]
    n = m.n.copy()
    m.n[:, 0] = c * n[:, 0] - s_ * n[:, 1]
    m.n[:, 1] = s_ * n[:, 0] + c * n[:, 1]
    B.add_mesh(part, m, local=False)


def strip(B, A, part, x, y, L, W, rot, cell, z=ZD + 0.1):
    c, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    loc = np.array([(-L / 2, -W / 2), (L / 2, -W / 2), (L / 2, W / 2), (-L / 2, W / 2)])
    pts = np.stack([x + c * loc[:, 0] - s_ * loc[:, 1], y + s_ * loc[:, 0] + c * loc[:, 1], np.full(4, z)], 1)
    B.poly(part, pts, G.quad_uv(A.uv(cell))[[0, 1, 2, 3]], out=(0, 0, 1), local=False)


# ---------------------------------------------------------------- pass 3: the three varieties differ in LARGE structure
MASS_DESC = ['a broad band from south-west to north-east', 'an arc round a bare middle, open to the south-east',
             'two lobes, north-west and south-east']
BAND = math.radians(35.0)


def mass(v):
    """Where variety v puts its masses (about half the plot); the masses reach the plot edges so neighbours link."""
    def f(x, y):
        if v == 0:
            return abs(-math.sin(BAND) * x + math.cos(BAND) * y) < 46.0
        if v == 1:
            r, a = math.hypot(x, y), math.degrees(math.atan2(y, x))
            return 34.0 < r < 98.0 and not (-105.0 < a < -15.0)
        return math.hypot(x + 38.0, y - 38.0) < 56.0 or math.hypot(x - 42.0, y + 40.0) < 50.0
    return f


def mass_points(n, min_dist, seed, v, lim=84.0):
    m = mass(v)
    return G.wrap_scatter(n, min_dist, seed, inside=lambda x, y: abs(x) <= lim and abs(y) <= lim and m(x, y))


def mass_angle(v, x, y, rng, jitter=25.0):
    """Long axis of a patch at (x, y): along the band (v0), along the arc (v1), random (v2)."""
    if v == 0:
        base = math.degrees(BAND)
    elif v == 1:
        base = math.degrees(math.atan2(y, x)) + 90.0
    else:
        return rng.uniform(0, 180)
    return base + rng.uniform(-jitter, jitter)


def barrel(B, A, x, y, L, W, H, rot, glass='glass', rib='rib', ribs=2, seg=8, z0=-1.5):
    """A glazed barrel vault along its local x: half-elliptic arch (half-width W, crown H), glazed end walls, `ribs`
    white arch ribs standing just proud of the glass. Parts: 'glass' (blend), 'solid' (ribs)."""
    c, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def w(p):
        p = np.asarray(p, np.float64)
        return np.stack([x + c * p[:, 0] - s_ * p[:, 1], y + s_ * p[:, 0] + c * p[:, 1], p[:, 2]], 1)

    def wn(n):
        n = np.asarray(n, np.float64)
        return np.stack([c * n[:, 0] - s_ * n[:, 1], s_ * n[:, 0] + c * n[:, 1], n[:, 2]], 1)
    th = np.linspace(0, np.pi, seg + 1)
    ay, az = W * np.cos(th), z0 + (H - z0) * np.sin(th)
    ny, nz = np.cos(th) / W, np.sin(th) / (H - z0)
    nrm = np.stack([np.zeros_like(ny), ny, nz], 1)
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    u0, v0, u1, v1 = A.uv(glass)
    for k in range(seg):                              # the vault's skin
        pts = np.array([(-L / 2, ay[k], az[k]), (L / 2, ay[k], az[k]), (L / 2, ay[k + 1], az[k + 1]),
                        (-L / 2, ay[k + 1], az[k + 1])])
        uv = np.array([(u0, v0 + (v1 - v0) * k / seg), (u1, v0 + (v1 - v0) * k / seg),
                       (u1, v0 + (v1 - v0) * (k + 1) / seg), (u0, v0 + (v1 - v0) * (k + 1) / seg)])
        n4 = wn(nrm[[k, k, k + 1, k + 1]])
        B.poly('glass', w(pts), uv, out=n4.mean(0), normal=n4, local=False)
    for sx in (-1, 1):                                # glazed end walls (standing on the ground)
        pts = np.stack([np.full(seg + 1, sx * L / 2), ay, az], 1)
        uv = np.stack([u0 + (u1 - u0) * (0.5 + ay / (2 * W)), v1 - (v1 - v0) * (az - z0) / (H - z0)], 1)
        B.poly('glass', w(pts), uv, out=wn(np.array([[sx, 0.0, 0.0]]))[0], local=False)
    ts = list(np.linspace(-0.5, 0.5, ribs + 2)[1:-1]) if ribs else []
    for t in ts:                                      # ribs: arch bands 1.2 wide, 0.35 proud of the glass
        for k in range(seg):
            q = []
            for kk in (k, k + 1):
                off = nrm[kk] * 0.35
                q.append((t * L - 0.6, ay[kk] + off[1], az[kk] + off[2]))
                q.append((t * L + 0.6, ay[kk] + off[1], az[kk] + off[2]))
            pts = np.array([q[0], q[1], q[3], q[2]])
            n4 = wn(nrm[[k, k, k + 1, k + 1]])
            B.poly('solid', w(pts), G.quad_uv(A.uv(rib)), out=n4.mean(0), normal=n4, local=False)


def mound(B, A, part, x, y, rx, ry, h, rot, cell, seg=8, z0=-1.5, seed=0, amp=0.15):
    """A soft drift / mound: top vertex, two rings (0.5 r at 0.85 h, 0.82 r at 0.5 h), base ring at z0."""
    rng = np.random.default_rng(seed)
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False) + rng.uniform(0, 1)
    rings = [(0.5, 0.85 * h), (0.82, 0.5 * h), (1.0, z0)]
    v = [np.array([[0.0, 0.0, h]])]
    for fr, z in rings:
        k = 1 + amp * rng.uniform(-1, 1, seg)
        v.append(np.stack([fr * rx * k * np.cos(a), fr * ry * k * np.sin(a), np.full(seg, z)], 1))
    v = np.vstack(v)
    f = [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)]
    for r in range(2):
        b0, b1 = 1 + r * seg, 1 + (r + 1) * seg
        for j in range(seg):
            jn = (j + 1) % seg
            f += [(b0 + j, b1 + j, b1 + jn), (b0 + j, b1 + jn, b0 + jn)]
    cc, ss = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    wv = v.copy()
    wv[:, 0] = x + cc * v[:, 0] - ss * v[:, 1]
    wv[:, 1] = y + ss * v[:, 0] + cc * v[:, 1]
    m = mk.Mesh(wv, np.array(f, np.int64))
    if np.mean(m.face_normals()[:, 2]) < 0:
        m.f = m.f[:, ::-1].copy()
    m.smooth_normals()
    u0, v0, u1, v1 = A.uv(cell)
    R_ = max(rx, ry) * (1 + amp)
    m.uv = np.stack([u0 + (u1 - u0) * np.clip(0.5 + v[:, 0] / (2 * R_), 0, 1),
                     v0 + (v1 - v0) * np.clip(0.5 - v[:, 1] / (2 * R_), 0, 1)], 1)
    B.add_mesh(part, m, local=False)


def turn(pts, v):
    """A fixed layout turned by v x 90 degrees (and mirrored for v = 2): the varieties of hand-placed layouts."""
    out = []
    for x, y in pts:
        for _ in range(v % 4):
            x, y = -y, x
        if v == 2:
            x = -x
        out.append((x, y))
    return out


def place(n, min_dist, seed, margin=12.0, inside=None):
    lim = 90.0 - margin

    def ok(x, y):
        return abs(x) <= lim and abs(y) <= lim and (inside is None or inside(x, y))
    return G.wrap_scatter(n, min_dist, seed, inside=ok)


# ================================================================================================ output
def field(nif, cells, width=164):
    """Copies at plot cells, each with the variety KP will give it: plot index (y * width + x) modulo 3 (a Sol map
    164 plots wide by default; any width gives a similar mix)."""
    base = nif[:-4]
    ms = []
    for i, j in cells:
        v = (j * width + i) % 3
        ms += R.at(base + ('_v%d' % v if v else '') + '.nif', [(i, j)])
    return ms


def views(body, name, nif):
    terrains = TERRAINS[body]
    t0 = terrains[0]
    d = os.path.dirname(nif)
    nine = [(i, j) for j in (-1, 0, 1) for i in (-1, 0, 1)]
    tiles = [('%s close-up on %s' % (name, t0), R.close_view(R.at(nif, [(0, 0)]), t0, dist=300)),
             ('game zoom alone (plot ~120 px) x2', R.game_view(R.at(nif, [(0, 0)]), t0, crop=(200, 120))),
             ('3 x 3 field, varieties by plot index mod 3, game zoom x2', R.game_view(field(nif, nine), t0, crop=(260, 170))),
             ('5 x 4 field, varieties mixed, game zoom x1',
              R.game_view(field(nif, [(i, j) for j in range(-2, 2) for i in range(-2, 3)]), t0, crop=(320, 200), enlarge=1)),
             ('the three varieties side by side (0, 1, 2) at game zoom x2',
              R.game_view(R.at(nif, [(-1, 0)]) + R.at(nif[:-4] + '_v1.nif', [(0, 0)]) + R.at(nif[:-4] + '_v2.nif', [(1, 0)]),
                          t0, crop=(300, 110)))]
    out = [R.sheet(os.path.join(d, name + '_preview.png'), tiles)]
    tiles = []
    for t in terrains:
        tiles.append(('%s: one plot amid bare plots, game zoom x2' % t, R.game_view(R.at(nif, [(0, 0), (1, 1)]), t, crop=(220, 120))))
    out.append(R.sheet(os.path.join(d, name + '_terrains.png'), tiles, cols=2))
    out.append(R.sheet(os.path.join(d, name + '_rough.png'), R.rough_tiles(nif, t0, reliefs=((8, 0), (16, 6))), cols=2))
    print('\n'.join(out))
    return out


SPEC_DEFAULT = [('solid', 'opaque', {}), ('snow3d', 'opaque', {'emissive': (0.22, 0.22, 0.24)}),
                ('cut', 'cutout', {}), ('ground', 'blend', {}),
                ('glow', 'blend', {'emissive': (0.5, 0.5, 0.5)}), ('glass', 'blend', {}), ('steam', 'blend', {})]


def run(body, name, build, mode):
    folder = 'hz_ft_%s' % body
    tex = folder + '.dds'
    if mode == 'stage':
        return None
    A = body_atlas(body)
    modes = decal_modes(body)
    for v in (1, 2, 0):                       # three layout varieties: <name>.nif (0), <name>_v1.nif, <name>_v2.nif
        B = G.Builder()
        _CUR['mode'] = modes[v]
        build(B, A, v)
        nif, rep = R.write_model(folder, name + ('_v%d' % v if v else ''), B, A, decal_spec(modes[v]), tex, fmt='dxt5')
        _CUR['mode'] = ''
        tris = sum(B.tris().values())
        assert tris <= 320, 'over budget: %d triangles' % tris
    if mode == 'full':
        views(body, name, nif)
    else:
        print(R.sheet(os.path.join(os.path.dirname(nif), name + '_quick.png'),
                      [('%s close-up' % name, R.close_view(R.at(nif, [(0, 0)]), TERRAINS[body][0], dist=300)),
                       ('3 x 3 field (varieties mixed) at game zoom x2', R.game_view(field(nif, [(i, j) for j in (-1, 0, 1) for i in (-1, 0, 1)]),
                                                             TERRAINS[body][0], crop=(260, 170))),
                       ('varieties 0, 1, 2 side by side, game zoom x2',
                        R.game_view(R.at(nif, [(-1, 0)]) + R.at(nif[:-4] + '_v1.nif', [(0, 0)]) +
                                    R.at(nif[:-4] + '_v2.nif', [(1, 0)]), TERRAINS[body][0], crop=(300, 110)))]))
    return nif
