"""Round 11 "Grandeur" - technology icons of thread RH (the Saddle). Painter r11-art-t1, 2026-11-28.

    python icons_r11_tech_rh.py [ids] [--procs 4]      -> art/out/r11_tech_rh/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'RH'


def horse_head(cv, cx, cy, s, col='#f2f0ea', shade='#a8a49a', mane='#c8c4bc', bridle='#a8281e', metal=GOLD):
    """A dressage horse's head and neck in profile facing right, in a double bridle (box height s)."""
    P = lambda x, y: (cx + x * s, cy + y * s)
    m = poly([P(-0.36, 0.50), P(-0.30, 0.12), P(-0.18, -0.18), P(-0.04, -0.34), P(0.06, -0.32), P(0.30, -0.06), P(0.37, 0.04),
              P(0.36, 0.10), P(0.28, 0.12), P(0.12, 0.02), P(0.06, 0.04), P(0.02, 0.22), P(0.04, 0.50)])
    S(cv, m, rgrad(cx - s * 0.05, cy - s * 0.25, s * 0.9, col, shade), bv=0.04, gl=0.4, sh=0.45)
    S(cv, poly([P(-0.06, -0.33), P(-0.03, -0.48), P(0.02, -0.32)]), col, bv=0.01, gl=0.3, sh=0.2)        # ear
    for i in range(6):                                                                            # plaited mane
        t = i / 5
        x, y = -0.33 + 0.27 * t - 0.03, 0.30 - 0.58 * t
        S(cv, ell(*P(x, y), s * 0.032, s * 0.04), mane, bv=0.008, gl=0.4, sh=0.1)
    D(cv, ell(*P(0.04, -0.17), s * 0.03, s * 0.022), '#1a1410')
    D(cv, ell(*P(0.33, 0.04), s * 0.02, s * 0.014), '#4a4440')
    st = mw(0.018, 0.007)
    for a, b in ((P(-0.04, -0.29), P(0.10, -0.24)), (P(0.0, -0.30), P(0.20, 0.06)), (P(0.20, -0.06), P(0.26, 0.05)), (P(0.04, -0.06), P(0.22, 0.04))):
        S(cv, line([a, b], st), bridle, bv=0.004, gl=0.5, sh=0.1, ol=0.45)
    S(cv, ring(*P(0.22, 0.07), s * 0.035, s * 0.035, mw(0.014, 0.006)), metal, bv=0.004, gl=0.8, sh=0.1)
    S(cv, line([P(0.22, 0.07), P(-0.12, 0.24), P(-0.30, 0.30)], st), '#3a2010', bv=0.004, gl=0.4, sh=0.2)
    for p in (P(-0.04, -0.29), P(0.10, -0.24)):
        S(cv, ell(*p, s * 0.028), metal, bv=0.006, gl=0.9, sh=0.1)
    S(cv, union(ell(*P(-0.08, -0.40), s * 0.05, s * 0.09), ell(*P(-0.12, -0.46), s * 0.04, s * 0.07)), '#c8283a', bv=0.01, gl=0.4, sh=0.2)   # plume


def cow_head(cv, cx, cy, s, col='#f4f0e8', patch='#2a2420'):
    """A dairy cow's head, front view (box height s)."""
    P = lambda x, y: (cx + x * s, cy + y * s)
    for k in (-1, 1):
        S(cv, taper([P(k * 0.18, -0.30), P(k * 0.28, -0.36), P(k * 0.30, -0.48)], s * 0.06, s * 0.02), '#e8dcc0', bv=0.006, gl=0.6, sh=0.3)
        S(cv, rot(ell(*P(k * 0.36, -0.20), s * 0.14, s * 0.06), -k * 15, *P(k * 0.36, -0.20)), col if k < 0 else patch, bv=0.012, gl=0.3, sh=0.3)
    head = poly([P(-0.24, -0.36), P(0.24, -0.36), P(0.20, 0.10), P(0.15, 0.30), P(-0.15, 0.30), P(-0.20, 0.10)])
    S(cv, head, col, bv=0.04, gl=0.35, sh=0.45)
    cv.over(patch, head * union(ell(*P(0.16, -0.18), s * 0.14, s * 0.18), ell(*P(-0.10, -0.40), s * 0.10, s * 0.08)))
    S(cv, ell(*P(0, 0.30), s * 0.19, s * 0.12), '#e8a0a0', bv=0.02, gl=0.5, sh=0.2)
    for k in (-1, 1):
        D(cv, ell(*P(k * 0.08, 0.30), s * 0.03, s * 0.022), '#6a3a3a')
        D(cv, ell(*P(k * 0.15, -0.12), s * 0.03, s * 0.035), '#141010')


def sheep(cv, cx, cy, s, d=1, wool='#f2eee4'):
    for k in (-0.22, 0.18):
        thin(cv, line([(cx + k * s, cy + s * 0.12), (cx + k * s, cy + s * 0.36)], mw(0.02, 0.008)), '#2a2420')
    S(cv, union(*[ell(cx + dx * s, cy + dy * s, s * 0.16) for dx, dy in ((-0.24, 0), (-0.08, -0.06), (0.1, -0.04), (0.2, 0.04), (-0.1, 0.08), (0.06, 0.1))]), wool, bv=0.02, gl=0.3, sh=0.4)
    S(cv, ell(cx + d * s * 0.38, cy - s * 0.02, s * 0.11, s * 0.08), '#2a2420', bv=0.01, gl=0.3, sh=0.2)


# ------------------------------------------------------------------------------------------------ the Saddle (7)
@tech('ancient', thread=T)
def hz_tech_camel_saddles(cv):
    saddle_frame(cv, 0.5, 0.52, 0.82, kind='camel')


@tech('ancient', thread=T)
def hz_tech_pastoral_nomadism(cv):
    # the felt tent that moves with the herds, a saddled horse at its tethering post
    cv.over('#b8a868', ell(0.50, 0.86, 0.46, 0.07) * 0.5)
    yurt(cv, 0.56, 0.82, 0.58, 0.48)
    thin(cv, line([(0.12, 0.88), (0.12, 0.42)], mw(0.016, 0.006)), '#6a4a2a')
    horse(cv, 0.24, 0.88, 0.26, d=1, col='#8a5a30', legs='stand', head='high')
    S(cv, poly([(0.21, 0.66), (0.29, 0.66), (0.28, 0.72), (0.22, 0.72)]), '#a8281e', bv=0.006, gl=0.3, sh=0.1)
    sheep(cv, 0.66, 0.90, 0.14)


@tech('renaissance', thread=T)
def hz_tech_riding_academies(cv):
    # the haute ecole horse of the riding academies, plaited and in its double bridle
    horse(cv, 0.48, 0.84, 0.56, d=1, col='#f0eee8', shade='#a8a49a', mane='#d8d4cc', legs='trot', head='high', tail='flow', bridle='#a8281e')
    shadow_under(cv, 0.48, 0.86, 0.6, 0.3)
    S(cv, poly([(0.38, 0.40), (0.56, 0.40), (0.54, 0.54), (0.40, 0.54)]), '#a8281e', bv=0.01, gl=0.3, sh=0.2)
    D(cv, union(rect(0.38, 0.52, 0.54, 0.545), rect(0.38, 0.40, 0.56, 0.415)), GOLD, gl=0.7)
    S(cv, union(ell(0.47, 0.39, 0.09, 0.03), ell(0.39, 0.37, 0.025, 0.035), ell(0.55, 0.37, 0.025, 0.03)), '#3a2416', bv=0.01, gl=0.6, sh=0.2)


@tech('renaissance', thread=T)
def hz_tech_veterinary_schools(cv):
    # Bourgelat's school at Lyon: the horse studied as anatomy, in red chalk, with the lancet
    book(cv, 0.48, 0.56, 0.70, cover='#5a3a24', open_=True)
    horse(cv, 0.48, 0.70, 0.36, d=1, col='#c87a5a', shade='#a85a3a', mane='#9a4a2a', hoof='#8a4a2a', legs='walk', bridle='#9a4a2a', outline=0.3)
    S(cv, taper([(0.14, 0.86), (0.36, 0.78)], 0.035, 0.03), '#3a2a1a', bv=0.006, gl=0.4, sh=0.35)
    S(cv, poly([(0.36, 0.765), (0.50, 0.73), (0.38, 0.795)]), '#e4e8ee', bv=0.004, gl=0.9, sh=0.3)


@tech('industrial', thread=T)
def hz_tech_ranching(cv):
    # the open range: a coiled lariat and a branding iron hot from the fire
    rope = '#c8a46a'
    for i in range(4):
        S(cv, ring(0.44 + i * 0.012, 0.58 - i * 0.01, 0.27 - i * 0.012, 0.20 - i * 0.008, mw(0.03, 0.012)), mix(rope, '#8a6a3a', 0.15 * (i % 2)), bv=0.01, gl=0.4, sh=0.35)
    S(cv, ring(0.22, 0.40, 0.05, 0.04, mw(0.026, 0.01)), rope, bv=0.01, gl=0.4, sh=0.3)
    S(cv, line(bez((0.30, 0.76), (0.40, 0.92), (0.56, 0.90), 14), mw(0.03, 0.012)), rope, bv=0.01, gl=0.4, sh=0.3)
    S(cv, taper([(0.10, 0.92), (0.30, 0.70)], 0.05, 0.045), '#6a4424', bv=0.01, gl=0.4, sh=0.4)
    S(cv, line([(0.30, 0.70), (0.66, 0.28)], mw(0.024, 0.01)), '#4a4e56', bv=0.008, gl=0.6, sh=0.4)
    brand = union(ring(0.72, 0.22, 0.07, 0.07, mw(0.024, 0.01)), line([(0.62, 0.12), (0.82, 0.12)], mw(0.024, 0.01)))
    cv.glow(brand, '#ff7a2a', 0.04, 1.0)
    S(cv, brand, rgrad(0.72, 0.20, 0.12, '#fff0a0', '#e0401a'), bv=0.006, gl=0.6, sh=0.2)


@tech('information', thread=T)
def hz_tech_livestock_genomics(cv):
    # the herd read gene by gene: a dairy cow and the double helix of its breeding values
    cow_head(cv, 0.38, 0.58, 0.60)
    helix(cv, 0.74, 0.42, 0.62, c1='#4ac8ff', c2='#7ad85a', ang=-8)


@tech('transhuman', thread=T, field='mars')
def hz_tech_legged_robots(cv):
    # a four-legged load robot walks where wheels cannot
    for x, r in ((0.16, 0.05), (0.80, 0.08), (0.52, 0.035)):
        S(cv, ell(x, 0.86 - r * 0.3, r, r * 0.7), '#8a4a2a', bv=0.01, gl=0.2, sh=0.3)
    legbot(cv)


def legbot(cv, col='#4a4e56', joint='#1e1e24', load='#e8742a'):
    """a quadruped legged robot in profile, one fore foot raised over a rock"""
    legs = (((0.30, 0.54), (0.36, 0.69), (0.28, 0.85)), ((0.36, 0.54), (0.42, 0.69), (0.36, 0.85)),
            ((0.62, 0.54), (0.70, 0.66), (0.66, 0.85)), ((0.68, 0.53), (0.80, 0.58), (0.80, 0.70)))
    for i, (h, k, f) in enumerate(legs):
        c = darken(col, 0.25) if i in (0, 2) else col
        S(cv, taper([h, k], 0.055, 0.04), c, bv=0.012, gl=0.6, sh=0.35)
        S(cv, taper([k, f], 0.035, 0.025), c, bv=0.01, gl=0.6, sh=0.35)
        S(cv, ell(k[0], k[1], 0.026), joint, bv=0.008, gl=0.7, sh=0.1)
        S(cv, ell(f[0], f[1], 0.024, 0.018), '#2a2a30', bv=0.006, gl=0.5, sh=0.2)
    S(cv, rrect(0.22, 0.42, 0.76, 0.57, 0.05), vgrad(lighten(col, 0.25), darken(col, 0.3), 0.42, 0.57), bv=0.03, gl=0.7, sh=0.45)
    S(cv, rrect(0.74, 0.44, 0.86, 0.54, 0.03), lighten(col, 0.1), bv=0.016, gl=0.7, sh=0.3)
    D(cv, rect(0.77, 0.47, 0.855, 0.50), '#4ad0ff')
    S(cv, rrect(0.30, 0.31, 0.66, 0.43, 0.02), vgrad(lighten(load, 0.2), darken(load, 0.25), 0.31, 0.43), bv=0.016, gl=0.4, sh=0.3)
    D(cv, union(rect(0.40, 0.31, 0.42, 0.43), rect(0.54, 0.31, 0.56, 0.43)), '#3a3a40')


if __name__ == '__main__':
    run('icons_r11_tech_rh', ICONS, 'r11_tech_rh', procs=4)
