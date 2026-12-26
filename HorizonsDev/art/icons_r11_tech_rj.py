"""Round 11 "Grandeur" - technology icons of thread RJ (the Jewel). Painter r11-art-t1, 2026-11-28.

    python icons_r11_tech_rj.py [ids] [--procs 4]      -> art/out/r11_tech_rj/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'RJ'


def brilliant(cv, cx, cy, s, col='#eaf6ff'):
    """A brilliant-cut stone in side view: table, crown facets, pavilion to the culet (box height s)."""
    w = s * 0.5
    crown_ = poly([(cx - w * 0.55, cy - s * 0.22), (cx + w * 0.55, cy - s * 0.22), (cx + w, cy - s * 0.06), (cx - w, cy - s * 0.06)])
    pav = poly([(cx - w, cy - s * 0.06), (cx + w, cy - s * 0.06), (cx, cy + s * 0.40)])
    S(cv, union(crown_, pav), col, bv=0.008, gl=0.9, sh=0.45, ol=0.6)
    for i, t in enumerate(np.linspace(-1, 1, 7)):
        c = ('#ffffff', '#b8d8f0', '#e0f0ff', '#90b8e0')[i % 4]
        cv.over(c, poly([(cx + w * t * 0.98, cy - s * 0.06), (cx + w * (t + 0.33) * 0.98, cy - s * 0.06), (cx, cy + s * 0.40)]) * pav * 0.7)
    for i, t in enumerate(np.linspace(-1, 1, 5)):
        c = ('#ffffff', '#c8e4f8', '#a8cce8')[i % 3]
        cv.over(c, poly([(cx + w * 0.55 * t, cy - s * 0.22), (cx + w * 0.55 * min(1, t + 0.5), cy - s * 0.22), (cx + w * min(1, t + 0.5), cy - s * 0.06), (cx + w * t, cy - s * 0.06)]) * crown_ * 0.7)
    cv.over('#5a7a9a', lines([((cx - w, cy - s * 0.06), (cx + w, cy - s * 0.06))] + [((cx + w * t, cy - s * 0.06), (cx, cy + s * 0.40)) for t in (-0.6, 0, 0.6)], mw(0.006, 0.0025)) * 0.6)


# ------------------------------------------------------------------------------------------------ the Jewel (7)
@tech('ancient', thread=T)
def hz_tech_goldsmithing(cv):
    # a gold cup with a band of granulation, the goldsmith's hammer and the black touchstone that tested the metal
    S(cv, rrect(0.08, 0.74, 0.42, 0.86, 0.03), vgrad('#3a3a40', '#141418', 0.74, 0.86), bv=0.014, gl=0.6, sh=0.4)
    cv.over('#f0c850', lines([((0.14, 0.77 + 0.02 * i), (0.26 + 0.03 * i, 0.79 + 0.02 * i)) for i in range(3)], mw(0.01, 0.004)) * 0.9)
    gold = '#e8b840'
    cup = poly([(0.30, 0.16), (0.68, 0.16), (0.62, 0.50), (0.54, 0.60), (0.44, 0.60), (0.36, 0.50)])
    S(cv, thin_handle(), gold, bv=0.012, gl=0.8, sh=0.35)
    S(cv, union(cup, rect(0.46, 0.58, 0.52, 0.66), ell(0.49, 0.68, 0.11, 0.03)), hgrad('#fff0a0', '#9a6a10', 0.30, 0.68), bv=0.03, gl=0.9, sh=0.45)
    S(cv, ell(0.49, 0.16, 0.19, 0.04), vgrad('#7a5010', '#c8901e', 0.12, 0.20), bv=0.008, gl=0.6, sh=0, ol=0.5)
    cv.over('#fff4b0', ells([(0.33 + 0.034 * i, 0.30 + 0.004 * math.sin(i), 0.009, 0.009) for i in range(10)]) * cup)
    cv.over('#8a5a10', ells([(0.33 + 0.034 * i + 0.003, 0.305 + 0.004 * math.sin(i), 0.009, 0.009) for i in range(10)]) * cup * 0.4)
    S(cv, taper([(0.54, 0.84), (0.80, 0.70)], 0.03, 0.026), '#8a5a30', bv=0.006, gl=0.4, sh=0.4)
    S(cv, rot(rrect(0.74, 0.62, 0.84, 0.70, 0.015), 28, 0.79, 0.66), '#9aa0a8', bv=0.01, gl=0.8, sh=0.35)


def thin_handle():
    return arc(0.68, 0.30, 0.09, 0.11, 270, 450, mw(0.03, 0.012))


@tech('medieval', thread=T)
def hz_tech_enamelling(cv):
    # cloisonne enamel: glass powders fired into cells walled with gold wire
    cx, cy = 0.48, 0.48
    S(cv, ell(cx, cy, 0.30, 0.38), vgrad('#f8d870', '#a8781e', 0.10, 0.86), bv=0.02, gl=0.85, sh=0.45)
    field = ell(cx, cy, 0.25, 0.33)
    S(cv, field, rgrad(cx, cy - 0.05, 0.35, '#2a5ad0', '#0e1e6a'), bv=0.008, gl=0.6, sh=0, ol=0.5)
    cells = [(union(*[rot(ell(cx, cy - 0.12, 0.05, 0.11), a, cx, cy) for a in (0, 72, 144, 216, 288)]), '#d83a3a'),
             (ell(cx, cy, 0.06), '#f4f0e0'),
             (union(*[rot(ell(cx, cy - 0.24, 0.03, 0.05), a, cx, cy) for a in range(36, 360, 72)]), '#3ac8b8'),
             (union(ell(cx - 0.15, cy + 0.20, 0.04, 0.07), ell(cx + 0.15, cy + 0.20, 0.04, 0.07), ell(cx - 0.15, cy - 0.20, 0.04, 0.07), ell(cx + 0.15, cy - 0.20, 0.04, 0.07)), '#5ab84a')]
    for m, c in cells:
        cv.over(c, m * field)
        cv.over('#f8d878', sub(m, shrink(m, 0.012)) * field)
    cv.over('#f8d878', sub(field, shrink(field, 0.012)))
    cv.add('#ffffff', ell(cx - 0.10, cy - 0.16, 0.06, 0.04) * 0.25)


def shrink(m, n=0.008):
    from scipy import ndimage as _nd
    return _nd.grey_erosion(m, size=(max(1, int(n * U)),) * 2)


@tech('medieval', thread=T)
def hz_tech_gem_cutting(cv):
    # facets ground on the lapidary's turning wheel throw the light back as fire
    S(cv, rect(0.465, 0.66, 0.515, 0.90), '#5a5e66', bv=0.006, gl=0.7, sh=0.3)
    S(cv, union(ell(0.49, 0.74, 0.34, 0.08), rect(0.15, 0.70, 0.83, 0.74), ell(0.49, 0.70, 0.34, 0.08)), '#4a4e56', bv=0.01, gl=0.6, sh=0.4)
    S(cv, ell(0.49, 0.70, 0.33, 0.075), rgrad(0.42, 0.68, 0.36, '#c8ccd4', '#6a7078'), bv=0.008, gl=0.7, sh=0)
    cv.over('#e8ecf0', arc(0.49, 0.70, 0.22, 0.05, 200, 300, mw(0.008, 0.003)) * 0.7)
    brilliant(cv, 0.49, 0.36, 0.52)
    for i, (x, y, c) in enumerate(((0.20, 0.22, '#ff6a6a'), (0.78, 0.24, '#6ad8ff'), (0.16, 0.42, '#ffe060'), (0.82, 0.44, '#9aff7a'), (0.30, 0.12, '#c88aff'), (0.70, 0.10, '#ffffff'))):
        S(cv, star(x, y, 0.03, 4, 0.3), c, bv=0.004, gl=0.8, sh=0)
        cv.glow(ell(x, y, 0.012), c, 0.03, 0.8)


@tech('renaissance', thread=T)
def hz_tech_royal_manufactories(cv):
    # the king's manufactory: a woven tapestry of a garden, hung from its rod
    S(cv, line([(0.10, 0.12), (0.86, 0.12)], mw(0.024, 0.01)), '#8a5a30', bv=0.008, gl=0.5, sh=0.35)
    for x in (0.10, 0.86):
        S(cv, ell(x, 0.12, 0.03), GOLD, bv=0.008, gl=0.8, sh=0.2)
    tp_ = rect(0.15, 0.13, 0.81, 0.72)
    S(cv, tp_, '#1e3a8a', bv=0.01, gl=0.2, sh=0.45)
    inner = rect(0.19, 0.17, 0.77, 0.68)
    cv.over(vgrad('#3a6a3a', '#1e4a24', 0.17, 0.68), inner)
    cv.over('#d8b040', sub(rect(0.17, 0.15, 0.79, 0.70), rect(0.185, 0.165, 0.775, 0.685)))
    S(cv, rect(0.46, 0.40, 0.50, 0.62), '#6a4424', bv=0.006, gl=0.3, sh=0.2)
    S(cv, union(ell(0.48, 0.34, 0.16, 0.12), ell(0.38, 0.40, 0.08), ell(0.58, 0.40, 0.08)), '#4a8a3a', bv=0.02, gl=0.3, sh=0.3)
    cv.over('#e8a030', ells([(0.40, 0.30, 0.018, 0.018), (0.54, 0.28, 0.018, 0.018), (0.48, 0.40, 0.018, 0.018), (0.60, 0.38, 0.018, 0.018), (0.36, 0.40, 0.018, 0.018)]))
    for x, y, c in ((0.24, 0.62, '#e8e0f0'), (0.30, 0.56, '#d84a5a'), (0.66, 0.60, '#f0d060'), (0.72, 0.54, '#e8e0f0'), (0.26, 0.48, '#f0d060'), (0.70, 0.44, '#d84a5a'), (0.58, 0.64, '#e8e0f0'), (0.38, 0.64, '#f0d060')):
        S(cv, star(x, y, 0.022, 5, 0.5), c, bv=0.004, gl=0.4, sh=0)
    cv.over('#c8a040', lines([((x, 0.72), (x, 0.77)) for x in np.arange(0.16, 0.81, 0.025)], mw(0.008, 0.003)))


@tech('industrial', thread=T)
def hz_tech_synthetic_gems(cv):
    # Verneuil's flame fusion: powder falls through an oxyhydrogen flame and grows a ruby boule
    S(cv, union(rect(0.40, 0.04, 0.56, 0.20), poly([(0.40, 0.20), (0.56, 0.20), (0.51, 0.28), (0.45, 0.28)])), hgrad('#d8dce2', '#5a5e66', 0.40, 0.56), bv=0.012, gl=0.8, sh=0.4)
    for k in (-1, 1):
        S(cv, line([(0.48 + k * 0.08, 0.10), (0.48 + k * 0.22, 0.08)], mw(0.02, 0.008)), '#8a9098', bv=0.006, gl=0.7, sh=0.3)
    fl = poly([(0.45, 0.28), (0.51, 0.28), (0.58, 0.44), (0.48, 0.54), (0.38, 0.44)])
    cv.glow(fl, '#4aa8ff', 0.05, 0.9)
    cv.over(vgrad('#e8f4ff', '#3a7ad8', 0.28, 0.54), blur(fl, 0.01) * 0.85)
    boule = union(ell(0.48, 0.58, 0.075, 0.09), poly([(0.41, 0.60), (0.55, 0.60), (0.50, 0.74), (0.46, 0.74)]))
    S(cv, boule, rgrad(0.46, 0.55, 0.12, '#ff8a9a', '#8a0a1e'), bv=0.03, gl=0.9, sh=0.4)
    cv.glow(ell(0.48, 0.54, 0.05, 0.03), '#ffd0a0', 0.04, 0.8)
    S(cv, union(rect(0.455, 0.74, 0.505, 0.88), ell(0.48, 0.88, 0.10, 0.025)), vgrad('#f4f2ec', '#b8b0a0', 0.74, 0.9), bv=0.008, gl=0.5, sh=0.4)


@tech('atomic', thread=T)
def hz_tech_diamond_synthesis(cv):
    # carbon squeezed at tens of thousands of atmospheres in a hydraulic press becomes diamond grit
    for x in (0.16, 0.74):
        S(cv, rect(x, 0.10, x + 0.08, 0.86), hgrad('#c8ccd4', '#5a5e66', x, x + 0.08), bv=0.012, gl=0.8, sh=0.4)
    S(cv, rect(0.10, 0.08, 0.88, 0.22), vgrad('#a8aeb6', '#4a4e56', 0.08, 0.22), bv=0.016, gl=0.7, sh=0.45)
    S(cv, rect(0.10, 0.74, 0.88, 0.88), vgrad('#a8aeb6', '#3a3e46', 0.74, 0.88), bv=0.016, gl=0.7, sh=0.45)
    S(cv, rect(0.30, 0.22, 0.68, 0.40), hgrad('#e8ecf0', '#5a5e66', 0.30, 0.68), bv=0.02, gl=0.9, sh=0.4)            # the ram's cylinder
    S(cv, rect(0.40, 0.40, 0.58, 0.50), hgrad('#f0f2f6', '#6a7078', 0.40, 0.58), bv=0.012, gl=0.9, sh=0.35)          # the ram
    S(cv, poly([(0.43, 0.50), (0.55, 0.50), (0.52, 0.56), (0.46, 0.56)]), '#c8ccd4', bv=0.008, gl=0.9, sh=0.3)        # the punch
    S(cv, rect(0.28, 0.62, 0.70, 0.74), vgrad('#c8ccd4', '#5a5e66', 0.62, 0.74), bv=0.014, gl=0.8, sh=0.35)            # the anvil
    cv.over('#3a3e46', lines([((0.30, y), (0.68, y)) for y in (0.27, 0.32)], mw(0.006, 0.0025)) * 0.6)
    cv.glow(ell(0.49, 0.59, 0.06, 0.03), '#ffe070', 0.06, 1.0)
    S(cv, ell(0.49, 0.595, 0.06, 0.028), rgrad(0.48, 0.59, 0.06, '#fffbe0', '#d8a020'), bv=0.01, gl=0.9, sh=0.2)
    for x, y in ((0.46, 0.59), (0.51, 0.60), (0.49, 0.58), (0.53, 0.59)):
        S(cv, star(x, y, 0.012, 4, 0.35), '#ffffff', bv=0.002, gl=0.9, sh=0)
    S(cv, star(0.62, 0.56, 0.04, 4, 0.25), '#ffffff', bv=0.004, gl=0.9, sh=0)


@tech('nanotech', thread=T, field='space')
def hz_tech_microgravity_crystal_growth(cv):
    # without weight there is no convection: a flawless crystal grows floating in its furnace ampoule
    K.limb(cv, 'earth', y=0.86, r=0.9)
    amp = union(rect(0.18, 0.34, 0.80, 0.60), ell(0.18, 0.47, 0.06, 0.13), ell(0.80, 0.47, 0.06, 0.13))
    S(cv, amp, vgrad('#d8f0ff', '#6a8ab0', 0.34, 0.60), bv=0.03, gl=0.9, sh=0.4, ol=0.5)
    cv.mul(amp * ell(0.49, 0.47, 0.26, 0.10), 0.35)
    for x in (0.24, 0.30, 0.68, 0.74):
        S(cv, rect(x - 0.015, 0.33, x + 0.015, 0.61), '#d8884a', bv=0.006, gl=0.8, sh=0.2)
    cv.glow(ell(0.49, 0.47, 0.08), '#c88aff', 0.08, 0.9)
    hx = regpoly(0.49, 0.47, 0.09, 6, 0.0)
    S(cv, hx, rgrad(0.46, 0.43, 0.12, '#f4e8ff', '#7a3ac8'), bv=0.02, gl=0.9, sh=0.2)
    cv.over('#ffffff', lines([((0.49, 0.38), (0.49, 0.56)), ((0.41, 0.43), (0.57, 0.51)), ((0.57, 0.43), (0.41, 0.51))], mw(0.006, 0.0025)) * hx * 0.5)
    cv.add('#ffffff', amp * poly([(0.20, 0.37), (0.78, 0.37), (0.78, 0.40), (0.20, 0.40)]) * 0.35)


if __name__ == '__main__':
    run('icons_r11_tech_rj', ICONS, 'r11_tech_rj', procs=4)
