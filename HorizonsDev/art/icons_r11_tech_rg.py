"""Round 11 "Grandeur" - technology icons of thread RG (the Guild). Painter r11-art-t1, 2026-11-28.

    python icons_r11_tech_rg.py [ids] [--procs 4]      -> art/out/r11_tech_rg/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'RG'


def glove(cv, cx, cy, s, ang, col='#a87440'):
    m = lambda mm: rot(mm, ang, cx, cy)
    fingers = union(*[rrect(cx - s * 0.30 + i * s * 0.15, cy - s * (0.62 - 0.06 * abs(i - 1.5)), cx - s * 0.18 + i * s * 0.15, cy - s * 0.1, s * 0.06) for i in range(4)])
    body = union(rrect(cx - s * 0.32, cy - s * 0.2, cx + s * 0.32, cy + s * 0.3, s * 0.12), fingers,
                 rot(rrect(cx + s * 0.22, cy - s * 0.12, cx + s * 0.52, cy + s * 0.02, s * 0.06), 35, cx + s * 0.25, cy), rect(cx - s * 0.34, cy + s * 0.25, cx + s * 0.34, cy + s * 0.5))
    S(cv, m(body), col, bv=0.016, gl=0.3, sh=0.4)
    D(cv, m(rect(cx - s * 0.34, cy + s * 0.28, cx + s * 0.34, cy + s * 0.34)), darken(col, 0.25))


# ------------------------------------------------------------------------------------------------ the Guild (7)
@tech('classical', thread=T)
def hz_tech_collegia(cv):
    # a guild's bronze tablet (tabula ansata) with the tools of the builders' college in relief
    S(cv, rect(0.04, 0.10, 0.96, 0.86), vgrad('#b0483a', '#7a2a20', 0.1, 0.86), bv=0.0, gl=0.0, sh=0.0, ol=0.0)
    cv.img = np.clip(cv.img * (0.92 + 0.12 * noise(cv.rng, 8, 3)[..., None]), 0, 1)
    S(cv, ell(0.48, 0.48, 0.34), rgrad(0.42, 0.40, 0.42, '#e0a858', '#7a5020'), bv=0.03, gl=0.6, sh=0.5)     # the college's bronze roundel
    D(cv, ring(0.48, 0.48, 0.29, 0.29, mw(0.014, 0.006)), '#a8762e')
    # its tools, crossed: a set square under a saw and a mallet
    S(cv, sub(poly([(0.26, 0.26), (0.26, 0.70), (0.70, 0.70)]), poly([(0.32, 0.42), (0.32, 0.64), (0.54, 0.64)])), vgrad('#c8ccd2', '#6a7078', 0.26, 0.70), bv=0.01, gl=0.8, sh=0.4)
    blade = poly([(0.30, 0.66), (0.66, 0.30), (0.72, 0.36), (0.38, 0.72)])
    S(cv, blade, hgrad('#e8ecf0', '#8a9098', 0.3, 0.7), bv=0.006, gl=0.9, sh=0.4)
    cv.over('#4a4e56', rot(lines([((0.34 + 0.035 * i, 0.70 - 0.035 * i), (0.355 + 0.035 * i, 0.715 - 0.035 * i)) for i in range(10)], mw(0.008, 0.003)), 0, 0.5, 0.5) * 0.7)
    S(cv, rot(rrect(0.62, 0.20, 0.80, 0.32, 0.04), 45, 0.71, 0.26), '#8a5a30', bv=0.012, gl=0.4, sh=0.35)
    S(cv, taper([(0.66, 0.70), (0.38, 0.36)], 0.035, 0.03), '#a8743e', bv=0.008, gl=0.4, sh=0.4)
    S(cv, rot(rrect(0.24, 0.24, 0.44, 0.38, 0.03), -40, 0.34, 0.31), vgrad('#b07a44', '#6a4424', 0.24, 0.38), bv=0.016, gl=0.5, sh=0.45)


@tech('medieval', thread=T)
def hz_tech_arsenal_production(cv):
    # the Venetian Arsenal's line: galley hulls framed from standard ribs, one after another
    S(cv, poly([(0.02, 0.82), (0.98, 0.70), (0.98, 0.98), (0.02, 0.98)]), vgrad('#6a9a8a', '#2a5a52', 0.70, 0.98), bv=0.0, sh=0, ol=0)
    for x in np.arange(0.10, 0.90, 0.12):
        S(cv, rect(x - 0.02, 0.78 - (x - 0.1) * 0.12, x + 0.02, 0.84 - (x - 0.1) * 0.12), '#5a3a20', bv=0.006, sh=0.2)
    keel = [(0.08, 0.74), (0.88, 0.62)]
    ribs = []
    for i, t in enumerate(np.linspace(0.06, 0.94, 11)):
        x, y = keel[0][0] + (keel[1][0] - keel[0][0]) * t, keel[0][1] + (keel[1][1] - keel[0][1]) * t
        h = 0.36 * math.sin(math.pi * (0.15 + 0.7 * t)) ** 0.7
        ribs.append(line(bez((x - h * 0.30, y - h), (x - h * 0.08, y + 0.02), (x + h * 0.30, y - h * 0.95), 12), mw(0.022, 0.009)))
    for i, r in enumerate(ribs):
        S(cv, r, '#b07a44' if i % 2 else '#9a6838', bv=0.006, gl=0.4, sh=0.3)
    S(cv, taper(keel, 0.045, 0.04), '#6a4424', bv=0.01, gl=0.4, sh=0.4)
    S(cv, taper([(0.86, 0.63), (0.94, 0.30)], 0.03, 0.02), '#6a4424', bv=0.008, gl=0.4, sh=0.3)
    for k in range(3):
        S(cv, line(bez((0.16, 0.71 - k * 0.035), (0.48, 0.68 - k * 0.035), (0.80, 0.60 - k * 0.04), 16), mw(0.026, 0.01)), '#c8925a', bv=0.006, gl=0.4, sh=0.2)
    S(cv, line(bez((0.14, 0.50), (0.48, 0.42), (0.84, 0.36), 16), mw(0.02, 0.008)), '#7a5030', bv=0.006, gl=0.4, sh=0.2)


@tech('medieval', thread=T)
def hz_tech_putting_out_system(cv):
    # art fix pass: the cottage spinning wheel, and the merchant's bale of raw wool put out to it (tied with cord)
    wx, wy, R = 0.58, 0.40, 0.26
    for dx in (-0.30, 0.02, 0.22):                                                   # the bench legs
        thin(cv, line([(wx - 0.08 + dx * 0.6, 0.70), (wx - 0.08 + dx, 0.92)], mw(0.024, 0.01)), '#7a4a24', sh=0.35)
    S(cv, poly([(0.10, 0.74), (0.86, 0.66), (0.88, 0.71), (0.12, 0.79)]), vgrad('#a8723a', '#6a4220', 0.66, 0.79), bv=0.01, gl=0.4, sh=0.4)   # the bench
    thin(cv, line([(wx, wy), (wx + 0.02, 0.70)], mw(0.022, 0.009)), '#7a4a24', sh=0.3)                       # the wheel post
    S(cv, ring(wx, wy, R, R, mw(0.030, 0.012)), vgrad('#c8904a', '#7a4a20', wy - R, wy + R), bv=0.008, gl=0.5, sh=0.4)
    cv.over('#7a4a24', lines([((wx, wy), (wx + R * math.cos(math.radians(a)), wy + R * math.sin(math.radians(a)))) for a in range(0, 360, 30)], mw(0.008, 0.003)))
    S(cv, ell(wx, wy, 0.03), '#5a3418', bv=0.006, gl=0.5, sh=0.2)
    sx, sy = 0.18, 0.58                                                             # the spindle head with its yarn
    S(cv, rect(sx - 0.02, sy, sx + 0.02, 0.76), '#7a4a24', bv=0.004, sh=0.3)
    S(cv, rrect(sx - 0.07, sy - 0.03, sx + 0.07, sy + 0.01, 0.01), '#8a5a2c', bv=0.004, gl=0.4, sh=0.3)
    S(cv, ell(sx + 0.02, sy - 0.012, 0.035, 0.025), rgrad(sx + 0.01, sy - 0.02, 0.04, '#fffaf0', '#d8ccb0'), bv=0.008, gl=0.3, sh=0.2)
    cv.over('#5a3418', lines([((sx + 0.05, sy - 0.03), (wx - 0.03, wy - R + 0.01)), ((sx + 0.05, sy + 0.0), (wx - 0.02, wy + R - 0.01))], mw(0.005, 0.002)) * 0.8)  # drive band
    cv.over('#f4ecd8', line([(sx - 0.07, sy - 0.012), (0.04, sy - 0.05)], mw(0.006, 0.0025)))                 # the thread drawn out
    bale = rrect(0.08, 0.78, 0.40, 0.94, 0.04)                                       # the merchant's wool bale
    S(cv, bale, vgrad('#f2ead6', '#c8b894', 0.78, 0.94), bv=0.02, gl=0.25, sh=0.45)
    cv.over('#d8ccb0', bale * union(*[ell(0.12 + 0.05 * i, 0.83 + 0.03 * (i % 2), 0.03, 0.02) for i in range(6)]) * 0.6)
    S(cv, union(rect(0.08, 0.84, 0.40, 0.86), rect(0.23, 0.78, 0.25, 0.94)), '#6a4a2a', bv=0.003, sh=0.1)


@tech('renaissance', thread=T)
def hz_tech_factory_system(cv):
    # the water wheel that drove the first mills: power brought to the machines, workers to the power
    cx, cy, R = 0.46, 0.50, 0.33
    S(cv, poly([(0.0, 0.10), (0.36, 0.12), (0.36, 0.18), (0.0, 0.17)]), '#7a5030', bv=0.008, gl=0.3, sh=0.3)
    cv.over(vgrad('#bfe4f8', '#3a8ac8', 0.12, 0.40), poly([(0.30, 0.15), (0.40, 0.15), (0.46, 0.34), (0.38, 0.38)]) * 0.9)
    wheel(cv, cx, cy, R * 0.80, col='#8a5a30', spokes=8, rimw=0.03)
    ann = sub(ell(cx, cy, R + 0.03), ell(cx, cy, R * 0.74))
    S(cv, ann, '#7a4e2a', bv=0.012, gl=0.3, sh=0.4)
    cv.over('#3a2210', ann * lines([((cx + R * 0.74 * math.cos(math.radians(a)), cy + R * 0.74 * math.sin(math.radians(a))),
                                    (cx + (R + 0.03) * math.cos(math.radians(a + 8)), cy + (R + 0.03) * math.sin(math.radians(a + 8)))) for a in range(0, 360, 20)], mw(0.012, 0.005)))
    D(cv, ring(cx, cy, R + 0.03, R + 0.03, mw(0.012, 0.005)), '#a8743e')
    cv.over(vgrad('#cfeefc', '#4a9ad8', 0.12, 0.80), poly([(0.36, 0.17), (0.46, 0.17), (0.80, 0.40), (0.86, 0.86), (0.78, 0.86), (0.74, 0.44)]) * sub(rect(0, 0, 1, 1), ell(cx, cy, R * 0.74)) * 0.55)
    S(cv, ell(cx, cy, 0.06), '#4a4e56', bv=0.012, gl=0.7, sh=0.3)
    cv.over(vgrad('#8ac8e8', '#1a5a8a', 0.80, 0.96), band(0.82, 1.0) * 0.95)
    cv.over('#e8f6ff', lines([[(x, 0.86 + 0.01 * math.sin(x * 30)) for x in np.linspace(0.0, 1.0, 20)], [(x, 0.92 + 0.01 * math.sin(x * 25 + 1)) for x in np.linspace(0.0, 1.0, 20)]], mw(0.008, 0.003)) * 0.5)
    puffs(cv, [(0.34, 0.84, 0.04), (0.44, 0.86, 0.035), (0.56, 0.84, 0.03)], col='#ffffff', a=0.6)


@tech('industrial', thread=T)
def hz_tech_scientific_management(cv):
    # Taylor's time study: the stopwatch over the observation sheet
    S(cv, rot(rect(0.14, 0.22, 0.86, 0.90), 6, 0.5, 0.56), '#f6f4ec', bv=0.008, gl=0.2, sh=0.4)
    g = rot(union(lines([((0.18, y), (0.82, y)) for y in np.arange(0.32, 0.88, 0.06)], mw(0.006, 0.0025)), lines([((x, 0.26), (x, 0.86)) for x in (0.36, 0.52, 0.68)], mw(0.006, 0.0025))), 6, 0.5, 0.56)
    cv.over('#4a6ab0', g * 0.6)
    cx, cy, R = 0.46, 0.46, 0.25
    S(cv, union(rect(cx - 0.03, cy - R - 0.08, cx + 0.03, cy - R + 0.02), ell(cx, cy - R - 0.09, 0.05, 0.03)), '#c8a040', bv=0.008, gl=0.8, sh=0.3)
    S(cv, ring(cx, cy - R - 0.13, 0.04, 0.04, mw(0.016, 0.006)), '#c8a040', bv=0.006, gl=0.8, sh=0.3)
    S(cv, ell(cx, cy, R), hgrad('#f8dc80', '#9a6a18', cx - R, cx + R), bv=0.03, gl=0.9, sh=0.45)
    S(cv, ell(cx, cy, R * 0.84), rgrad(cx - 0.04, cy - 0.05, R, '#ffffff', '#d8d4c8'), bv=0.012, gl=0.6, sh=0, ol=0.5, depth=-0.5)
    cv.over('#2a2a2a', lines([((cx + R * 0.70 * math.cos(math.radians(a)), cy + R * 0.70 * math.sin(math.radians(a))),
                               (cx + R * (0.80 if a % 30 else 0.62) * math.cos(math.radians(a)), cy + R * (0.80 if a % 30 else 0.62) * math.sin(math.radians(a)))) for a in range(0, 360, 6)], mw(0.006, 0.0025)) * 0.8)
    cv.over('#1a1a1a', lines([((cx, cy), (cx + R * 0.66 * math.cos(math.radians(-60)), cy + R * 0.66 * math.sin(math.radians(-60))))], mw(0.014, 0.006)))
    cv.over('#c82a1e', lines([((cx, cy), (cx + R * 0.74 * math.cos(math.radians(40)), cy + R * 0.74 * math.sin(math.radians(40))))], mw(0.01, 0.004)))
    S(cv, ell(cx, cy, 0.02), '#1a1a1a', bv=0.004, gl=0.6, sh=0)
    S(cv, taper([(0.58, 0.88), (0.86, 0.66)], 0.03, 0.03), '#3a6ab0', bv=0.008, gl=0.5, sh=0.4)


@tech('atomic', thread=T)
def hz_tech_occupational_safety(cv):
    # the hard hat and the work gloves: protection made a rule of the workplace
    glove(cv, 0.36, 0.74, 0.26, 70, col='#b07a44')
    glove(cv, 0.58, 0.76, 0.26, -75, col='#9a6a38')
    cx, base = 0.48, 0.56
    S(cv, union(ell(cx, base, 0.34, 0.06), ell(cx, base - 0.02, 0.24, 0.24) * band(-9, base - 0.02)), vgrad('#ffe060', '#d89a10', base - 0.26, base + 0.06), bv=0.04, gl=0.9, sh=0.45)
    D(cv, union(ell(cx, base - 0.10, 0.05, 0.16) * band(-9, base - 0.03)), '#f8d040')
    D(cv, ell(cx, base, 0.30, 0.035), '#e8b420')


@tech('nanotech', thread=T, field='moon')
def hz_tech_telerobotics(cv):
    # the operator stays home: a remotely driven arm working the lunar regolith
    S(cv, ell(0.66, 0.84, 0.08, 0.04), '#7a7a74', bv=0.016, gl=0.3, sh=0.35)
    S(cv, union(rect(0.06, 0.74, 0.26, 0.90), ell(0.16, 0.74, 0.10, 0.03)), vgrad('#e8eaee', '#8a9098', 0.70, 0.90), bv=0.016, gl=0.6, sh=0.4)
    sh_, el, wr = (0.16, 0.70), (0.34, 0.30), (0.58, 0.52)
    S(cv, taper([sh_, el], 0.08, 0.065), hgrad('#ffffff', '#9aa0a8', 0.1, 0.4), bv=0.02, gl=0.8, sh=0.45)
    S(cv, taper([el, wr], 0.06, 0.05), hgrad('#ffffff', '#9aa0a8', 0.3, 0.6), bv=0.02, gl=0.8, sh=0.45)
    for p, r in ((sh_, 0.05), (el, 0.045), (wr, 0.04)):
        S(cv, ell(p[0], p[1], r), '#3a3e46', bv=0.012, gl=0.7, sh=0.2)
        D(cv, ell(p[0], p[1], r * 0.45), '#e8742a')
    for k in (-1, 1):
        S(cv, line([wr, (0.62 + 0.03 * k, 0.62), (0.66 + 0.01 * k, 0.72)], mw(0.022, 0.009)), '#c8ccd2', bv=0.006, gl=0.8, sh=0.3)
    D(cv, rect(0.30, 0.40, 0.34, 0.44), '#2a2a30')


if __name__ == '__main__':
    run('icons_r11_tech_rg', ICONS, 'r11_tech_rg', procs=4)
