"""Round 15 "The Long Voyages" - batch LS: 12 story pictures, one per star, of
content/r15/staging/LS/_work/art_LS.tsv. Painter r14-art-t5, 2026-12-06.

Event convention of round 11 (r11 art brief, the @event kind): 256 x 256 story picture with the wooden frame,
rendered with PAINT_MODE=event into out/r15_ls/event/ (as icons_r13_ya.py, icons_r12_ke.py).

Truth rule of round 15: each star in its real colour and kind (from the LS notes, fetched by the author: Alpha
Centauri A G2 + B K1 + far Proxima; Barnard's, Ross 128, Teegarden's, Lalande 21185, Gliese 1061, Luyten's, Wolf 1061,
Gliese 1002, TRAPPIST-1 red dwarfs; Epsilon Eridani a young K2 star with its dust rings; Tau Ceti a G8 star with ten
times the Sun's dust). A planet is drawn only where one is known, and only as an even disc / crescent / transit
shadow - no invented surface. Candidates are not drawn.

    $env:PAINT_MODE='event'; python icons_r15_ls.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r15_ls/event
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import bez3, lightpool                                     # noqa: F401
from icons_r11_wm import figure                                                  # noqa: F401
from icons_r15_lk import R, star_disc, star_point, body_disc, hull, WARM        # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
M_DWARF, M_DWARF_DEEP, K_STAR, G_STAR, G8_STAR = '#ff6a3a', '#d83a1e', '#ffa860', '#fff4d8', '#ffeab0'
SPACE = dict(stars=70)


def seedship(cv, cx, cy, L, ang=0.0, loops=True):
    """A slim seedship: a needle hull, a small dish at the nose, the folded magnetic loops at the tail."""
    a = math.radians(ang)

    def P(u, v):
        return (cx + u * math.cos(a) + v * math.sin(a), cy - u * math.sin(a) + v * math.cos(a))
    S(cv, poly([P(-L / 2, -0.012), P(L * 0.36, -0.010), P(L / 2, 0.0), P(L * 0.36, 0.010), P(-L / 2, 0.012)]), '#d8dce4', bv=0.006, gl=0.6, sh=0.3, ol=0.5)
    S(cv, poly([P(L * 0.30, -0.035), P(L * 0.34, -0.035), P(L * 0.34, 0.035), P(L * 0.30, 0.035)]), '#a8b0bc', bv=0.004, gl=0.5, sh=0.2)
    if loops:       # the folded magnetic-sail loops: two thin ellipses lying along the tail
        for k in (-1, 1):
            lx, ly = P(-L * 0.30, k * 0.03)
            cv.over('#5ae0ff', rot(ring(lx, ly, L * 0.20, 0.018, 0.0035), ang, lx, ly) * 0.85)
    glowdot(cv, *P(L / 2, 0.0), 0.006, '#ffffff', 0.8)


def dark_room(cv, top='#141c2a', bot='#06080e'):
    cv.fill(vgrad(top, bot, 0.0, 1.0))
    cv.img = np.clip(cv.img * (0.92 + 0.14 * noise(cv.rng, 7, 3)[..., None]), 0, 1)


# ===================================================================================== worldship stars
@event('space', 'transhuman', **SPACE)
def hz_ls_alpha_centauri(cv):
    # two suns close together ahead (A yellow-white, B orange, smaller), Proxima a faint red point far to one side
    star_point(cv, 0.12, 0.16, 0.006, '#ff5a3a', 0.55, spikes=False)
    star_disc(cv, 0.60, 0.30, 0.060, G_STAR, glow=3.5, core='#ffffff')
    star_disc(cv, 0.74, 0.25, 0.042, K_STAR, glow=3.0)
    K.rays(cv, 0.64, 0.29, '#fff2c0', n=10, strength=0.10, length=0.5)
    # the bow of the generation ship sweeping across the foreground
    bow = sub(ell(0.10, 1.30, 0.95, 0.62), ell(0.10, 1.38, 0.86, 0.58))
    hullm = ell(0.10, 1.30, 0.95, 0.62)
    S(cv, hullm, vgrad('#c8904a', '#3a2412', 0.68, 1.0), bv=0.04, gl=0.6, sh=0.3, ol=0.5)
    cv.add('#ffe0a0', bow * 0.35)
    for k, rr in enumerate((0.84, 0.76, 0.68)):
        w = Z()
        for t in np.linspace(200, 340, 30):
            x, y = 0.10 + rr * math.cos(math.radians(t)), 1.30 + rr * 0.65 * math.sin(math.radians(t))
            w = union(w, R(x - 0.006, y - 0.005, x + 0.006, y + 0.005))
        w = w * hullm
        cv.glow(w, WARM, 0.008, 0.6)
        cv.over(WARM, w)


@event('space', 'transhuman', **SPACE)
def hz_ls_barnards_star(cv):
    # the navigation deck: a round screen with a dotted curved track ending at a small deep-red star in a circle;
    # two navigators over a chart table with long rulers
    dark_room(cv)
    cx, cy, r = 0.50, 0.36, 0.28
    S(cv, ell(cx, cy, r + 0.03), '#2a3240', bv=0.02, gl=0.4, sh=0.3, ol=0.5)
    cv.over('#020410', ell(cx, cy, r))
    rng = cv.rng
    for _ in range(60):
        a, d = rng.random() * 6.283, r * math.sqrt(rng.random())
        cv.add('#c8d8ff', ell(cx + d * math.cos(a), cy + d * math.sin(a), 0.003 + 0.003 * rng.random(), soft=1.0) * 0.8)
    track = bez3((cx - 0.22, cy + 0.12), (cx - 0.10, cy - 0.12), (cx + 0.05, cy - 0.10), (cx + 0.14, cy - 0.02), 14)
    cv.over('#8ac8ff', ells([(x, y, 0.006, 0.006) for x, y in track]) * 0.9)
    star_point(cv, cx + 0.14, cy - 0.02, 0.008, M_DWARF_DEEP, 0.9, spikes=False)
    cv.over('#ff6a5a', ring(cx + 0.14, cy - 0.02, 0.035, 0.035, 0.005) * 0.9)
    cv.add('#3a6aaa', blur(ell(cx, cy, r), 0.05) * 0.2)
    # the chart table, lit from below, two rulers
    S(cv, poly([(0.06, 0.78), (0.94, 0.78), (1.02, 0.96), (-0.02, 0.96)]), '#2a3a52', bv=0.01, gl=0.4, sh=0.3)
    cv.add('#6ab0ff', poly([(0.10, 0.80), (0.90, 0.80), (0.96, 0.94), (0.04, 0.94)]) * 0.25)
    S(cv, rot(R(0.20, 0.84, 0.66, 0.86), -8, 0.43, 0.85), '#d8dce4', bv=0.003, gl=0.5, sh=0.2)
    S(cv, rot(R(0.40, 0.88, 0.86, 0.90), 12, 0.63, 0.89), '#e8c870', bv=0.003, gl=0.5, sh=0.2)
    figure(cv, 0.14, 0.98, 0.42, d=1, pose='work', coat='#3a4a5a', legs='#2a3440', skin=SKINS[1], hat='hair')
    figure(cv, 0.86, 0.98, 0.40, d=-1, pose='point', coat='#5a4a3a', legs='#2a3440', skin=SKINS[3], hat='bun')
    cv.add('#ff4a3a', blur(ell(0.5, 0.36, 0.3, 0.3), 0.1) * 0.06)


@event('space', 'transhuman', **SPACE)
def hz_ls_epsilon_eridani(cv):
    # an orange young star in its wide faint tilted dust ring; nearer, the ship's bow shield glowing where it meets the
    # curved wall of the star's wind
    cx, cy = 0.70, 0.30
    for rx, a in ((0.30, 0.25), (0.22, 0.18)):
        dm = sub(ell(cx, cy, rx, rx * 0.30), ell(cx, cy, rx - 0.04, rx * 0.30 - 0.014))
        cv.add('#d8a878', rot(blur(dm, 0.01), 18, cx, cy) * a)
    star_disc(cv, cx, cy, 0.045, K_STAR, glow=3.2)
    wall = sub(ell(0.92, 0.66, 0.70, 0.62), ell(0.98, 0.66, 0.70, 0.62))
    cv.add('#8ae0f0', blur(wall, 0.02) * 0.55)
    cv.add('#4ab0c8', blur(sub(ell(0.92, 0.66, 0.74, 0.66), ell(0.95, 0.66, 0.72, 0.64)), 0.03) * 0.3)
    hull(cv, 0.12, 0.70, 0.34, 0.07, ang=12, windows=1, light=False)
    a = math.radians(12)
    bx, by = 0.12 + 0.17 * math.cos(a), 0.70 - 0.17 * math.sin(a)
    cv.glow(rot(ell(bx + 0.012, by, 0.012, 0.05), 12, bx, by), '#9af0ff', 0.03, 0.8)


@event('space', 'transhuman', **SPACE)
def hz_ls_ross_128(cv):
    # a calm red dwarf low in black space; Ross 128 b (known, never seen) as an even disc lit on the star's side;
    # the generation ship small above its day side
    star_disc(cv, 0.84, 0.30, 0.07, M_DWARF, glow=3.0)
    body_disc(cv, 0.30, 0.74, 0.40, 1.0, -0.6, col='#6a5a56', lightc='#ffb090')
    hull(cv, 0.58, 0.34, 0.20, 0.04, ang=-8, windows=1, light=True)


@event('space', 'transhuman', **SPACE)
def hz_ls_tau_ceti(cv):
    # a pale yellow sun (G8) seen through a hazy band of glittering dust and small tumbling rocks; the ship nose-on in
    # front, a radar dish on its bow, sparks where grains strike its shield
    star_disc(cv, 0.66, 0.30, 0.06, G8_STAR, glow=3.5)
    haze = rot(ell(0.5, 0.36, 0.9, 0.14), 10, 0.5, 0.36)
    cv.add('#d8c8a0', blur(haze, 0.05) * 0.35)
    rng = cv.rng
    for _ in range(110):
        x, y = rng.random() * 1.1 - 0.05, 0.36 + (rng.random() - 0.5) * 0.30 - (rng.random() * 1.1 - 0.5) * 0.18
        cv.add('#fff4d0', ell(x, y, 0.002 + 0.003 * rng.random(), soft=1.0) * 0.7)
    for (x, y, r_) in ((0.14, 0.40, 0.018), (0.30, 0.32, 0.010), (0.86, 0.46, 0.014), (0.92, 0.26, 0.008), (0.06, 0.24, 0.010)):
        S(cv, rot(ell(x, y, r_ * 1.4, r_), rng.uniform(0, 180), x, y), '#6a625a', bv=r_ * 0.5, gl=0.3, sh=0.1, ol=0.4)
    # nose-on: the round shield, the hull ring behind, the dish standing on the bow
    cx, cy = 0.40, 0.70
    S(cv, ell(cx, cy, 0.20), rgrad(cx - 0.05, cy - 0.06, 0.26, '#e8e0cc', '#7a6a52'), bv=0.04, gl=0.5, sh=0.3, ol=0.5)
    cv.over('#5a4a3a', ring(cx, cy, 0.14, 0.14, 0.006) * 0.6)
    S(cv, R(cx + 0.06, cy - 0.20, cx + 0.072, cy - 0.10), '#a8b0bc', bv=0.003, sh=0.1)
    dx_, dy_ = cx + 0.066, cy - 0.23
    S(cv, rot(ell(dx_, dy_, 0.075, 0.040), -20, dx_, dy_), '#eef2f6', bv=0.010, gl=0.6, sh=0.25)       # the dish seen from in front
    cv.over(rgrad(dx_ + 0.01, dy_ + 0.005, 0.07, '#c8ccd4', '#8a929e'), rot(ell(dx_, dy_, 0.062, 0.031), -20, dx_, dy_))
    cv.over('#5a626e', line([(dx_ - 0.04, dy_ + 0.02), (dx_, dy_ - 0.005), (dx_ + 0.04, dy_ - 0.02)], 0.004))
    S(cv, ell(dx_, dy_ - 0.006, 0.008), '#ffd060', bv=0.003, gl=0.8, sh=0.1)
    for (x, y) in ((cx - 0.12, cy - 0.10), (cx + 0.15, cy - 0.04), (cx + 0.05, cy + 0.14), (cx - 0.16, cy + 0.06)):
        glowdot(cv, x, y, 0.006, '#fff0a0', 0.9)


@event('space', 'transhuman', stars=0)
def hz_ls_teegardens_star(cv):
    # the eyepiece view: a black circle of sky, scattered white stars, at its centre one very small dull red point;
    # at the circle's edge the dark outline of a crew member leaning to look
    cv.fill(vgrad('#1a1410', '#0a0806', 0.0, 1.0))
    cx, cy, r = 0.46, 0.46, 0.36
    cv.over('#000000', ell(cx, cy, r))
    rng = cv.rng
    for _ in range(50):
        a, d = rng.random() * 6.283, r * 0.95 * math.sqrt(rng.random())
        cv.add('#f0f4ff', ell(cx + d * math.cos(a), cy + d * math.sin(a), 0.002 + 0.003 * rng.random() ** 2, soft=1.0) * 0.9)
    star_point(cv, cx, cy, 0.011, '#d8482a', 0.95, spikes=False)
    cv.glow(ell(cx, cy, 0.01), '#ff5a3a', 0.03, 0.6)
    cv.add('#3a3a40', ring(cx, cy, r, r, 0.012))
    # the watcher: head and shoulders in silhouette at the lower right edge, one warm rim light
    sil = union(ell(0.86, 0.66, 0.10, 0.12), poly([(0.70, 1.02), (0.74, 0.80), (0.86, 0.74), (1.02, 0.78), (1.02, 1.02)]))
    cv.over('#06050a', sil)
    cv.add('#ffb060', sub(sil, shift(sil, 0.012, 0.006)) * 0.7)


# ===================================================================================== seedship stars
@event('space', 'transhuman', stars=0)
def hz_ls_lalande_21185(cv):
    # the cold vault: rows of frosted vaults with small blue lights, two wardens sitting up in opened sleep pods, breath
    # misting; a window behind with a small red star
    dark_room(cv, '#2a3a4a', '#0e141c')
    S(cv, R(0.36, 0.08, 0.64, 0.30), '#3a4a5a', bv=0.01, sh=0.3)
    cv.over('#020308', R(0.38, 0.10, 0.62, 0.28))
    K.stars(cv, 20, region=lambda x, y: 0.38 < x < 0.62 and 0.10 < y < 0.28)
    star_point(cv, 0.54, 0.17, 0.006, M_DWARF, 0.9, spikes=False)
    for side in (-1, 1):
        for row in range(3):
            x = 0.5 + side * (0.22 + row * 0.10)
            y0, y1 = 0.20 + row * 0.04, 0.62 + row * 0.08
            S(cv, rrect(x - 0.04, y0, x + 0.04, y1, 0.03), vgrad('#e8f2f8', '#8aa8c0', y0, y1), bv=0.012, gl=0.7, sh=0.3, ol=0.45)
            glowdot(cv, x, y0 + 0.05, 0.006, '#6ad0ff', 0.9)
    S(cv, R(-0.05, 0.80, 1.05, 1.02), vgrad('#5a6a7a', '#2a323c', 0.80, 1.0), bv=0.006, sh=0.2)
    for (x, d, coat) in ((0.34, 1, '#e8ecf0'), (0.66, -1, '#c8d4e0')):
        S(cv, rrect(x - 0.14, 0.70, x + 0.14, 0.84, 0.05), '#a8b8c8', bv=0.012, gl=0.5, sh=0.3, ol=0.45)    # pod back
        P = figure(cv, x - d * 0.02, 0.88, 0.30, d=d, pose='sit', coat=coat, legs=coat, skin=SKINS[0 if d > 0 else 2], hat='hair')
        S(cv, rrect(x - 0.15, 0.78, x + 0.15, 0.90, 0.04), vgrad('#e8f4fa', '#7a98b0', 0.78, 0.90), bv=0.012, gl=0.6, sh=0.3, ol=0.5)  # pod front
        hx, hy = P['n'] if 'n' in P else (x, 0.60)
        cv.add('#f0f8ff', blur(ell(hx + d * 0.06, hy + 0.01, 0.04, 0.02), 0.015) * 0.5)
    cv.add('#a8d8ff', blur(ell(0.5, 0.5, 0.5, 0.4), 0.1) * 0.12)


@event('space', 'transhuman', **SPACE)
def hz_ls_gliese_1061(cv):
    # the magnetic-sail loop, a huge thin glowing ring of current; the small red sun inside its span; three planets
    # beyond as tiny lit dots (all three known: Red Dots 2019); the slim seedship beside the ring
    star_disc(cv, 0.56, 0.42, 0.035, M_DWARF, glow=3.0)
    for (x, y, r_) in ((0.72, 0.30, 0.013), (0.80, 0.22, 0.014), (0.88, 0.14, 0.013)):
        body_disc(cv, x, y, r_, -1.0, 0.6, col='#b8a8a0', lightc='#ffc0a0', night='#2a2024', rim=False)
    ringm = rot(sub(ell(0.48, 0.46, 0.40, 0.30), ell(0.48, 0.46, 0.392, 0.293)), -12, 0.48, 0.46)
    cv.glow(ringm, '#4ae0ff', 0.03, 0.9)
    cv.over('#c8f8ff', ringm)
    seedship(cv, 0.24, 0.80, 0.30, ang=18)


@event('space', 'transhuman', stars=0)
def hz_ls_luytens_star(cv):
    # night over a small round habitat on a bare horizon: the dim red sun just set, and high above Procyon, the
    # brightest star in this sky, casting faint shadows
    # lead's last fix (departs from the brief, truth rule): no air on an unseen planet - black star sky down to the
    # horizon, the red dwarf a plain low disc without haze or horizon glow
    hz = 0.74
    cv.fill('#020205')
    K.stars(cv, 60, region=lambda x, y: y < hz - 0.01)
    cv.over(rgrad(0.20, hz - 0.02, 0.09, '#e8603a', '#8a2414'), ell(0.20, hz - 0.02, 0.09) * band(-1, hz))
    star_point(cv, 0.72, 0.16, 0.012, '#f4f8ff', 1.0)
    cv.over(vgrad('#24182a', '#0a080e', hz, 1.0), band(hz, 1.02))
    hab = union(ell(0.42, 0.80, 0.12, 0.07) * band(-1, 0.80), R(0.30, 0.80, 0.54, 0.86))
    S(cv, hab, vgrad('#c8ccd8', '#5a5a6a', 0.73, 0.86), bv=0.02, gl=0.5, sh=0.3, ol=0.5)
    for x in (0.36, 0.44, 0.50):
        cv.glow(R(x - 0.01, 0.80, x + 0.01, 0.83), WARM, 0.01, 0.7)
        cv.over(WARM, R(x - 0.01, 0.80, x + 0.01, 0.83))
    cv.over('#000000', poly([(0.30, 0.86), (0.54, 0.86), (0.40, 1.0), (0.16, 1.0)]) * 0.35)   # its faint shadow from the white star


@event('space', 'transhuman', stars=0)
def hz_ls_wolf_1061(cv):
    # the first tree flowers: a domed garden, the young tree in white blossom, trays of seedlings, frosted seed vaults
    # along the wall, a small red sun through the dome
    cv.fill(vgrad('#0e0a1e', '#2a1a2a', 0.0, 0.8))
    K.stars(cv, 25, region=lambda x, y: y < 0.5)
    star_disc(cv, 0.78, 0.18, 0.03, M_DWARF, glow=3.0)
    ribs = Z()
    for k in np.linspace(-0.9, 0.9, 7):
        ribs = union(ribs, arc(0.5, 0.82, 0.62 * abs(k) + 0.001, 0.80, 180, 360, 0.006))
    ribs = union(ribs, arc(0.5, 0.82, 0.62, 0.45, 180, 360, 0.006), arc(0.5, 0.82, 0.62, 0.70, 180, 360, 0.006))
    cv.over('#8a94a8', ribs * 0.7)
    cv.add('#ffcf90', blur(ell(0.5, 0.70, 0.5, 0.3), 0.08) * 0.35)
    for x in np.arange(0.02, 0.98, 0.08):           # seed vaults along the wall
        S(cv, rrect(x, 0.58, x + 0.06, 0.74, 0.01), '#dce8f0', bv=0.006, gl=0.6, sh=0.2, ol=0.4)
    S(cv, R(-0.05, 0.74, 1.05, 1.02), vgrad('#5a4a3a', '#2a2018', 0.74, 1.0), bv=0.004)
    for (x0, x1, y) in ((0.02, 0.32, 0.86), (0.68, 0.98, 0.86), (0.06, 0.30, 0.95), (0.70, 0.94, 0.95)):
        S(cv, R(x0, y, x1, y + 0.03), '#6a5a48', bv=0.004, sh=0.2)
        cv.over('#6ac048', ells([(x, y - 0.006, 0.008, 0.012) for x in np.arange(x0 + 0.02, x1, 0.03)]))
    limb(cv, [(0.50, 0.92), (0.50, 0.66), (0.48, 0.52)], 0.03, '#6a4a2a')
    for (x1, y1) in ((0.36, 0.50), (0.64, 0.48), (0.42, 0.40), (0.58, 0.38)):
        limb(cv, [(0.50, 0.62), (x1, y1)], 0.012, '#6a4a2a')
    crown = ells([(0.50 + 0.18 * math.cos(t), 0.44 + 0.12 * math.sin(t), 0.10, 0.08) for t in np.linspace(0, 6.283, 7)] + [(0.50, 0.42, 0.12, 0.09)])
    S(cv, crown, '#4a8a3a', bv=0.02, gl=0.3, sh=0.3, ol=0.45)
    rng = cv.rng
    for _ in range(45):
        a, d = rng.random() * 6.283, math.sqrt(rng.random())
        x, y = 0.50 + 0.26 * d * math.cos(a), 0.43 + 0.17 * d * math.sin(a)
        cv.over('#fff8f4', ell(x, y, 0.011, soft=1.0) * crown)
        cv.over('#f8c8d0', ell(x, y, 0.004) * crown)
    S(cv, R(0.44, 0.90, 0.56, 0.95), '#6a5a48', bv=0.004, sh=0.2)


@event('space', 'transhuman', **SPACE)
def hz_ls_gliese_1002(cv):
    # two worlds in one sky: the small dim red sun above, its two known planets (2022; Earth-mass, never seen) as even
    # crescents left and right, each with a small ring station; the seedship between them
    star_disc(cv, 0.50, 0.18, 0.035, M_DWARF, glow=3.0)
    for (x, y, lx) in ((0.20, 0.62, 0.6), (0.80, 0.62, -0.6)):
        body_disc(cv, x, y, 0.15, lx, -1.0, col='#7a6a66', lightc='#ffb090')
        sx = x + (0.20 if x < 0.5 else -0.20)
        S(cv, sub(ell(sx, y - 0.16, 0.04, 0.016), ell(sx, y - 0.16, 0.028, 0.009)), '#c8ccd4', bv=0.004, gl=0.6, sh=0.2)
        glowdot(cv, sx, y - 0.16, 0.004, WARM, 0.8)
    seedship(cv, 0.50, 0.50, 0.26, ang=24)


@event('space', 'transhuman', **SPACE)
def hz_ls_trappist_1(cv):
    # a dim deep-red sun with its seven planets close together in a near-straight line in front of it (sizes in the
    # ratio of their measured radii, b-h); some cross the disc as shadows, the rest are thin crescents; a brass clock
    # with seven hands, no numerals
    star_disc(cv, 0.50, 0.40, 0.17, M_DWARF_DEEP, glow=2.0, core='#ff8a5a')
    radii = (1.12, 1.10, 0.79, 0.92, 1.05, 1.13, 0.76)
    xs = np.linspace(0.10, 0.90, 7)
    for i, (x, rr) in enumerate(zip(xs, radii)):
        y = 0.40 + (x - 0.5) * 0.10
        r_ = 0.022 * rr
        on_disc = (x - 0.5) ** 2 + (y - 0.40) ** 2 < 0.16 ** 2
        if on_disc:
            cv.over('#120406', ell(x, y, r_, soft=1.0))
        else:
            body_disc(cv, x, y, r_, 0.5 - x, 0.0, col='#5a4a48', lightc='#ff9a7a', rim=False)
    cx, cy, r = 0.82, 0.82, 0.13
    S(cv, ell(cx, cy, r), rgrad(cx - 0.03, cy - 0.04, r * 1.3, '#f8e0a0', '#a8782a'), bv=0.02, gl=0.7, sh=0.4, ol=0.5)
    cv.over('#f6ecd0', ell(cx, cy, r * 0.82))
    cv.over('#5a3a14', lines([((cx + r * 0.72 * math.cos(t), cy + r * 0.72 * math.sin(t)), (cx + r * 0.80 * math.cos(t), cy + r * 0.80 * math.sin(t)))
                              for t in np.linspace(0, 6.283, 13)[:-1]], 0.004))
    for k, L in enumerate((0.72, 0.62, 0.52, 0.66, 0.44, 0.56, 0.36)):
        t = math.radians(-90 + k * 51 + 10)
        cv.over('#2a1a0a', line([(cx, cy), (cx + r * L * math.cos(t), cy + r * L * math.sin(t))], 0.005))
    S(cv, ell(cx, cy, 0.012), '#a8782a', bv=0.004, gl=0.7, sh=0.2)


if __name__ == '__main__':
    run(__name__, ICONS, 'r15_ls', procs=4)
