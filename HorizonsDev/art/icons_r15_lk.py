"""Round 15 "The Long Voyages" - batch LK: the 8 stage-marker buttons of the daughter worlds (landfall, foothold,
settlement, daughter world; worldship and seedship kinds), of content/r15/staging/LK/_work/art_LK.tsv.
Painter r14-art-t5, 2026-12-06.

The ladder: each stage is more settled than the one before (more lights, more built, then green and people). The two
kinds differ in silhouette: WORLDSHIP stages stay in space (a long hull, then domes on it, a ring, the ring's inside);
SEEDSHIP stages stand on the ground under a large dim red sun (a cone lander, the first seedling, domes, people).
No planet surface is drawn with detail nobody has seen: the ground is a plain dark plain.

    python icons_r15_lk.py [ids] --procs 4                                                        -> out/r15_lk/icon
The helpers here (star discs, hulls, red skies) are reused by icons_r15_ls.py and icons_r15_lh.py.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import bez3                                                # noqa: F401
from icons_r11_wm import figure                                                  # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
BRONZE, BRONZE_D, HULLW, STEELC, WARM = '#c8904a', '#6a4422', '#d8dce2', '#8a94a2', '#ffd890'
RED_SUN, RED_SUN_D = '#ff7a3a', '#b8301a'


# ===================================================================================== helpers (shared with LS, LH)
def R(x0, y0, x1, y1):
    """rect that accepts its corners in any order (rect() fails when x0 > x1)."""
    return rect(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))


def star_disc(cv, cx, cy, r, col, glow=2.5, a=0.9, core=None):
    """A star seen as a disc with its glow (no surface detail)."""
    cv.glow(ell(cx, cy, r), col, r * glow, a)
    cv.over(rgrad(cx - r * 0.2, cy - r * 0.2, r * 1.2, core or lighten(col, 0.55), col), ell(cx, cy, r, soft=1.0))
    cv.add(lighten(col, 0.4), blur(ell(cx, cy, r * 0.7), r * 0.4) * 0.35)


def star_point(cv, cx, cy, r, col, a=0.9, spikes=True):
    """A star as a point of light (with short diffraction spikes when bright)."""
    cv.glow(ell(cx, cy, r), col, r * 4, a)
    cv.over(lighten(col, 0.7), ell(cx, cy, r, soft=1.0))
    if spikes:
        L = r * 5
        cv.add(lighten(col, 0.5), union(line([(cx - L, cy), (cx + L, cy)], r * 0.35), line([(cx, cy - L), (cx, cy + L)], r * 0.35)) * 0.55)


def body_disc(cv, cx, cy, r, lx, ly, col='#8a8580', lightc='#ffffff', night='#0a0a10', rim=True):
    """A planet nobody has seen: an even disc, lit on the side facing its star (lx, ly), dark on the other - no
    surface marks. Returns the disc mask."""
    disc = ell(cx, cy, r, soft=1.0)
    dx, dy = (XN - cx) / r, (YN - cy) / r
    dz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    n = math.hypot(lx, ly) or 1.0
    lam = np.clip((dx * lx + dy * ly) / n * 0.95 + 0.08, 0, 1)
    shade = np.clip(lam * 3.0, 0, 1) ** 0.7 * (0.75 + 0.25 * dz)
    base = full3(C(night))
    lit = full3(C(mix(col, lightc, 0.25)))
    img = base * (1 - shade[..., None]) + lit * shade[..., None]
    cv.over(img, disc)
    if rim:
        cv.add(lightc, sub(disc, shift(ell(cx, cy, r * 0.97, soft=2.0), -lx / n * r * 0.06, -ly / n * r * 0.06)) * 0.45)
    return disc


def hull(cv, cx, cy, L, W, ang=0.0, col=BRONZE, windows=1, shield=True, light=True):
    """A long cylindrical worldship hull (rounded stern, a broad bow shield disc), rotated ang (deg, CCW).
    windows: 0 none, 1 one row, 2 two rows of lit windows."""
    body = rrect(cx - L / 2, cy - W / 2, cx + L / 2, cy + W / 2, W * 0.35)
    bm = rot(body, ang, cx, cy)
    S(cv, bm, vgrad(lighten(col, 0.25), darken(col, 0.45), cy - W / 2, cy + W / 2) if abs(ang) < 1 else col,
      bv=W * 0.4, gl=0.55, sh=0.35, ol=0.5)
    ribs = Z()
    for k in np.linspace(-0.40, 0.30, 6):
        ribs = union(ribs, R(cx + L * k - 0.004, cy - W / 2, cx + L * k + 0.004, cy + W / 2))
    cv.over(darken(col, 0.45), rot(ribs, ang, cx, cy) * bm * 0.55)
    if windows:
        w = Z()
        for row in range(windows):
            y = cy - W * 0.12 + row * W * 0.22
            for x in np.arange(cx - L * 0.36, cx + L * 0.30, mw(0.03, 0.018)):
                w = union(w, R(x, y - W * 0.05, x + mw(0.014, 0.008), y + W * 0.05))
        w = rot(w, ang, cx, cy) * bm
        cv.glow(w, WARM, 0.01, 0.6)
        cv.over(WARM, w)
    if shield:
        a = math.radians(ang)
        bx, by = cx + (L / 2) * math.cos(a), cy - (L / 2) * math.sin(a)
        sm = rot(ell(bx, by, W * 0.22, W * 0.62), ang, bx, by)
        S(cv, sm, lighten(col, 0.1), bv=W * 0.15, gl=0.6, sh=0.25, ol=0.5)
        if light:
            glowdot(cv, bx + 0.01 * math.cos(a), by - 0.01 * math.sin(a), mw(0.018, 0.008), '#fff2c0', 0.9)
    return bm


def red_sky(cv, hz, sun=(0.70, None, 0.24), top='#140a1e', bot='#6a2a2a', sun_col=RED_SUN):
    """Sky of a planet of a red dwarf: violet-black above, a dull red glow at the horizon, the large dim sun."""
    cv.fill(vgrad(top, bot, 0.0, hz))
    K.stars(cv, 30, region=lambda x, y: y < hz - 0.25)
    sx, sy, sr = sun
    sy = hz - sr * 0.35 if sy is None else sy
    cv.glow(ell(sx, sy, sr), sun_col, sr * 1.2, 0.55)
    cv.over(rgrad(sx - sr * 0.2, sy - sr * 0.2, sr * 1.3, '#ffb070', sun_col), ell(sx, sy, sr, soft=1.0) * band(-1, hz))
    cv.add(sun_col, band(hz - 0.10, hz) * vgrad('#000000', '#ffffff', hz - 0.10, hz)[..., 0] * 0.25)


def plain_ground(cv, hz, col='#4a4448', lit='#8a5a4a'):
    """A bare plain: no features but its own grain, warm-lit from the low sun."""
    cv.over(vgrad(lit, darken(col, 0.4), hz, 1.0), band(hz, 1.02))
    cv.img = np.clip(cv.img * (1 - 0.10 * band(hz, 1.02)[..., None] * noise(cv.rng, 12, 3)[..., None]), 0, 1)


def lander(cv, cx, base, s, col='#c8ccd4', pod=True):
    """A squat cone seedship lander on three legs, robotic arms folded at its waist."""
    S(cv, poly([(cx - s * 0.42, base - s * 0.16), (cx + s * 0.42, base - s * 0.16), (cx + s * 0.14, base - s * 0.86), (cx - s * 0.14, base - s * 0.86)]),
      hgrad(lighten(col, 0.15), darken(col, 0.45), cx - s * 0.42, cx + s * 0.42), bv=s * 0.06, gl=0.5, sh=0.35, ol=0.5)
    S(cv, ell(cx, base - s * 0.86, s * 0.14, s * 0.05), lighten(col, 0.2), bv=0.006, gl=0.5, sh=0.1)
    S(cv, R(cx - s * 0.46, base - s * 0.22, cx + s * 0.46, base - s * 0.14), darken(col, 0.3), bv=0.006, sh=0.2)
    for k in (-1, 0, 1):
        x = cx + k * s * 0.36
        limb(cv, [(x * 0.6 + cx * 0.4, base - s * 0.16), (x + k * s * 0.10, base - s * 0.01)], mw(0.014, 0.006), '#5a6270')
        S(cv, R(x + k * s * 0.10 - s * 0.06, base - s * 0.02, x + k * s * 0.10 + s * 0.06, base + s * 0.01), '#5a6270', bv=0.003, sh=0.2)
    for k in (-1, 1):   # folded arms
        limb(cv, [(cx + k * s * 0.20, base - s * 0.52), (cx + k * s * 0.38, base - s * 0.40), (cx + k * s * 0.30, base - s * 0.28)],
             mw(0.012, 0.005), '#7a828e')
    D(cv, ell(cx, base - s * 0.56, s * 0.06), '#2a3442', bv=0.004, gl=0.6)
    if pod:
        pm = rrect(cx - s * 0.10, base - s * 0.12, cx + s * 0.18, base + 0.0, s * 0.05)
        cv.glow(pm, '#8ae0ff', s * 0.08, 0.8)
        S(cv, pm, vgrad('#e8fbff', '#6ac8e8', base - s * 0.12, base), bv=0.006, gl=0.8, sh=0.2, ol=0.4)


def dome(cv, cx, base, rx, ry, col='#eceef0', lit=2, glowc=WARM):
    """A low white dome habitat with a row of lit windows."""
    m = ell(cx, base, rx, ry) * band(-1, base)
    S(cv, m, vgrad(lighten(col, 0.05), darken(col, 0.35), base - ry, base), bv=ry * 0.4, gl=0.5, sh=0.3, ol=0.5)
    for i in range(lit):
        x = cx - rx * 0.5 + i * rx * (1.0 / max(1, lit - 1) if lit > 1 else 0)
        wm = R(x - rx * 0.08, base - ry * 0.40, x + rx * 0.08, base - ry * 0.18)
        cv.glow(wm, glowc, rx * 0.15, 0.6)
        cv.over(glowc, wm)


def radio_dish(cv, cx, base, s, ang=-35, col='#e8ecf0'):
    K.dish(cv, cx, base, s, col=col, ang=ang)


# ===================================================================================== worldship stages
SPACE_KW = dict(stars=50)


@building('transhuman', 'space', frame='steel', **SPACE_KW)
def hz_lv_world_s1(cv):
    # Landfall: the hull at rest beside a small dark rock, one light at its bow; its star far off
    star_point(cv, 0.84, 0.18, mw(0.012, 0.006), '#ffb07a', 0.7, spikes=False)
    rock = poly([(0.10, 0.78), (0.20, 0.64), (0.34, 0.62), (0.44, 0.70), (0.42, 0.86), (0.24, 0.90), (0.12, 0.88)])
    S(cv, rock, vgrad('#5a524c', '#1e1a1a', 0.62, 0.90), bv=0.03, gl=0.2, sh=0.3, ol=0.5)
    hull(cv, 0.56, 0.50, 0.78, 0.18, ang=18, windows=0)


@building('transhuman', 'space', frame='steel', **SPACE_KW)
def hz_lv_world_s2(cv):
    # Foothold: three small domed habitats clustered round the end of the old hull, tethers between them
    star_point(cv, 0.86, 0.14, mw(0.012, 0.006), '#ffb07a', 0.7, spikes=False)
    hull(cv, 0.40, 0.56, 0.70, 0.16, ang=18, windows=1, light=False)
    pods = ((0.70, 0.30), (0.84, 0.48), (0.66, 0.66))
    cv.over('#c8ccd4', lines([((0.70, 0.42), p) for p in pods] + [(pods[0], pods[1]), (pods[1], pods[2])], mw(0.008, 0.003)) * 0.8)
    for (x, y) in pods:
        S(cv, ell(x, y, 0.085), rgrad(x - 0.03, y - 0.03, 0.12, '#ffffff', '#b8bcc4'), bv=0.03, gl=0.6, sh=0.3, ol=0.5)
        for k in (-1, 1):
            wm = ell(x + k * 0.03, y + 0.02, 0.012)
            cv.glow(wm, WARM, 0.015, 0.7)
            cv.over(WARM, wm)


@building('transhuman', 'space', frame='steel', **SPACE_KW)
def hz_lv_world_s3(cv):
    # Settlement: a wide ring habitat with a band of lit windows, the old hull a small dark bar at its hub
    star_point(cv, 0.86, 0.14, mw(0.014, 0.007), '#ffb07a', 0.8)
    cv.add('#3a4a8a', blur(ell(0.5, 0.5, 0.5, 0.35), 0.1) * 0.4)
    cx, cy, rx, ry, th = 0.50, 0.54, 0.45, 0.27, 0.11
    back = sub(ell(cx, cy, rx, ry), ell(cx, cy + 0.015, rx - th, ry - th * 0.62)) * band(-1, cy)
    S(cv, back, vgrad('#9aa2ae', '#6a727e', cy - ry, cy), bv=0.02, gl=0.3, sh=0.1, ol=0.4)
    bwin = sub(ell(cx, cy - 0.005, rx - 0.03, ry - 0.02), ell(cx, cy - 0.002, rx - 0.06, ry - 0.045)) * band(-1, cy - 0.03)
    cv.over('#e8a040', bwin * 0.8)
    for a in (30, 90, 150, 210, 270, 330):
        t = math.radians(a)
        cv.over('#b8c0ca', line([(cx, cy), (cx + (rx - th * 0.7) * math.cos(t), cy + (ry - th * 0.45) * math.sin(t))], mw(0.016, 0.006)))
    S(cv, R(cx - 0.10, cy - 0.028, cx + 0.10, cy + 0.028), '#2a2c32', bv=0.01, gl=0.4, sh=0.2)
    front = sub(ell(cx, cy, rx, ry), ell(cx, cy + 0.015, rx - th, ry - th * 0.62)) * band(cy, 2)
    S(cv, front, vgrad('#f2f4f8', '#8a94a2', cy, cy + ry), bv=0.03, gl=0.6, sh=0.3, ol=0.5)
    win = sub(ell(cx, cy + 0.01, rx - 0.035, ry - 0.02), ell(cx, cy + 0.012, rx - 0.07, ry - 0.05)) * band(cy + 0.03, 2)
    cv.glow(win, '#ffb040', 0.025, 0.8)
    cv.over('#ffd070', win)


@building('transhuman', 'space', frame='steel', **SPACE_KW)
def hz_lv_world_s4(cv):
    # Daughter World: looking along the inside of the ring, land and water rising up both sides, a star in the gap
    cv.fill(vgrad('#04061a', '#1a2050', 0.0, 0.6))
    K.stars(cv, 30)
    star_point(cv, 0.50, 0.20, mw(0.024, 0.011), '#fff0c0', 0.95)
    # the habitat's floor as a U round the gap of open sky: water at its upper edge, then green land, then fields
    r = np.sqrt(((XN - 0.5) / 0.30) ** 2 + (YN / 0.60) ** 2)
    bands_ = ((1.00, 1.10, '#2a7ad0', '#5aa8e8'), (1.10, 1.45, '#3e8a3a', '#6ab848'), (1.45, 1.80, '#5a9a3a', '#8ac050'),
              (1.80, 9.00, '#a89a4a', '#d8c070'))
    for (r0, r1, c0, c1) in bands_:
        m = ndi.gaussian_filter(((r >= r0) & (r < r1)).astype(np.float32), 0.8)
        t = np.clip((r - r0) / (r1 - r0), 0, 1)
        img = full3(C(c1)) * (1 - t[..., None]) + full3(C(c0)) * t[..., None]
        cv.over(img, m)
    cv.add('#ffffff', ndi.gaussian_filter(((r >= 0.985) & (r < 1.01)).astype(np.float32), 1.0) * 0.6)
    # a river running down the floor towards us, trees along it
    cv.over('#3a8ad8', poly([(0.485, 0.62), (0.515, 0.62), (0.60, 1.02), (0.42, 1.02)]) * (r > 1.0))
    for x, y, s in ((0.30, 0.86, 0.12), (0.70, 0.86, 0.12), (0.22, 0.66, 0.09), (0.78, 0.66, 0.09), (0.16, 0.44, 0.07), (0.84, 0.44, 0.07)):
        K.tree(cv, x, y, s, kind='round', leaf='#2f6a2c')
    cv.add('#fff0c0', blur(poly([(0.48, 0.22), (0.52, 0.22), (0.72, 1.0), (0.28, 1.0)]), 0.05) * 0.15)


# ===================================================================================== seedship stages
SEED_KW = dict(stars=0)
HZ_SEED = 0.70


def airless_sky(cv, hz, sun=(0.70, None, 0.24), n=40):
    """Sky of an airless world of a red dwarf (fix pass, decision 14): black with stars down to the horizon, the large
    dim sun as a plain limb-darkened disc - no haze, no horizon glow (no invented air)."""
    cv.fill('#020205')
    K.stars(cv, n, region=lambda x, y: y < hz - 0.02)
    sx, sy, sr = sun
    sy = hz - sr * 0.35 if sy is None else sy
    cv.over(rgrad(sx, sy, sr * 1.02, '#e8603a', '#8a2414'), ell(sx, sy, sr) * band(-1, hz))


def grey_ground(cv, hz, col='#3a383c', lit='#6a5a56'):
    """Bare grey rock plain, its far edge dull-lit by the red sun."""
    plain_ground(cv, hz, col=col, lit=lit)


def suited(cv, x, base, s, d=1, pose='stand', col='#d8dce2', visor='#c86a3a', sil=None):
    """A person in a pressure suit: the kit figure, a round helmet with visor over the head and a life-support pack.
    sil: one colour for everything (a silhouette seen from behind)."""
    c = sil or col
    P = figure(cv, x, base, s, d=d, pose=pose, coat=c, legs=c if sil else darken(col, 0.12), skin=c, hat='hair', hatc=c)
    hx, hy = P['h']
    hr = s * 0.077 * 1.55
    nx, ny = P['n']
    pk = rrect(nx - s * 0.075, ny + s * 0.01, nx + s * 0.075, ny + s * 0.17, s * 0.02)
    if sil:
        cv.over(sil, union(ell(hx, hy, hr), pk))
        return P
    S(cv, shift(pk, -d * s * 0.05, 0), darken(col, 0.25), bv=s * 0.01, gl=0.4, sh=0.3, ol=0.45)
    S(cv, ell(hx, hy, hr), rgrad(hx - hr * 0.3, hy - hr * 0.3, hr * 1.4, '#ffffff', darken(col, 0.2)), bv=hr * 0.2, gl=0.7, sh=0.3, ol=0.5)
    S(cv, ell(hx + d * hr * 0.25, hy, hr * 0.6, hr * 0.5), vgrad(lighten(visor, 0.2), darken(visor, 0.4), hy - hr * 0.5, hy + hr * 0.5), bv=hr * 0.1, gl=0.9, sh=0.1)
    return P


@building('transhuman', 'space', frame='steel', **SEED_KW)
def hz_lv_seed_s1(cv):
    # Landfall: the cone lander alone on bare grey ground, arms folded, one glowing cradle pod at its foot; black starry
    # sky, the large dim red sun low on the horizon (fix pass: no air)
    airless_sky(cv, HZ_SEED, sun=(0.80, None, 0.28))
    grey_ground(cv, HZ_SEED)
    lander(cv, 0.42, 0.86, 0.56)


@building('transhuman', 'space', frame='steel', **SEED_KW)
def hz_lv_seed_s2(cv):
    # Foothold (fix pass): indoors - a young hand and a slender gripper hold one seedling in a small clear glass dome;
    # the lit habitat behind (wall panels, a lamp strip, one window on the black sky and the red sun)
    cv.fill(vgrad('#e8e0d0', '#9a9488', 0.0, 1.0))
    for x in (0.0, 0.32, 0.64, 0.96):
        cv.over('#b8b0a2', R(x - 0.006, -0.1, x + 0.006, 1.1))
    cv.add('#fff0c8', blur(band(0.04, 0.08), 0.02) * 0.6)
    win = rrect(0.06, 0.16, 0.40, 0.46, 0.06)
    cv.over('#020205', win)
    cv.over(rgrad(0.30, 0.42, 0.11, '#e8603a', '#8a2414'), ell(0.30, 0.42, 0.11) * win * band(-1, 0.40))
    cv.over('#3a383c', win * band(0.40, 2))
    for (x, y) in ((0.12, 0.22), (0.22, 0.27), (0.36, 0.20), (0.16, 0.34)):
        cv.over('#d8d8e0', ell(x, y, 0.004) * win)
    S(cv, sub(rrect(0.04, 0.14, 0.42, 0.48, 0.07), win), '#d8d4cc', bv=0.01, gl=0.5, sh=0.3, ol=0.45)
    # the gripper from the right, reaching to the dome's rim
    limb(cv, [(1.05, 0.40), (0.86, 0.52), (0.74, 0.70)], mw(0.034, 0.014), '#8a929e')
    S(cv, ell(0.86, 0.52, 0.03), '#5a626e', bv=0.008, gl=0.5, sh=0.2)
    for k in (-1, 1):
        S(cv, poly([(0.74, 0.70), (0.70 + k * 0.012, 0.74 + k * 0.03), (0.705 + k * 0.016, 0.76 + k * 0.02), (0.75, 0.71)]), '#c8ccd4', bv=0.004, gl=0.6, sh=0.2)
    # the hand from the lower left: sleeve, palm under the dome's base, curled fingers
    SKIN = '#c8906a'
    limb(cv, [(-0.06, 1.04), (0.14, 0.97), (0.32, 0.93)], mw(0.13, 0.05), '#3a5a8a')
    S(cv, union(ell(0.46, 0.92, 0.15, 0.05), ell(0.35, 0.94, 0.06, 0.05)), SKIN, bv=0.02, gl=0.3, sh=0.3, ol=0.5)
    cx, base = 0.52, 0.86
    S(cv, rrect(cx - 0.17, base - 0.01, cx + 0.17, base + 0.04, 0.015), '#8a929e', bv=0.008, gl=0.5, sh=0.3, ol=0.45)
    for i, (x, y) in enumerate(((0.66, 0.92), (0.68, 0.895))):
        S(cv, rot(ell(x, y, 0.035, 0.016), -20 - 10 * i, x, y), darken(SKIN, 0.04 * i), bv=0.008, gl=0.3, sh=0.2, ol=0.45)
    # soil, the seedling, then the glass over it
    S(cv, ell(cx, base - 0.005, 0.13, 0.03) * band(-1, base), '#5a3a24', bv=0.006, sh=0.2)
    limb(cv, [(cx, base - 0.01), (cx + 0.01, base - 0.13), (cx + 0.02, base - 0.24)], mw(0.016, 0.006), '#5a9a3a')
    for k in (-1, 1):
        S(cv, rot(ell(cx + 0.02 + k * 0.065, base - 0.25, 0.07, 0.03), -25 * k, cx + 0.02 + k * 0.065, base - 0.25), '#6ac048', bv=0.01, gl=0.6, sh=0.2, ol=0.45)
    glass = ell(cx, base, 0.16, 0.36) * band(-1, base)
    cv.over('#c8ecff', glass * 0.15)
    cv.over('#ffffff', sub(glass, ell(cx, base, 0.145, 0.345)) * 0.8)
    cv.add('#ffffff', rot(ell(cx - 0.08, base - 0.22, 0.025, 0.08), 18, cx - 0.08, base - 0.22) * 0.5)
    cv.add('#ffffff', ell(cx + 0.09, base - 0.12, 0.012, 0.04) * 0.35)


@building('transhuman', 'space', frame='steel', **SEED_KW)
def hz_lv_seed_s3(cv):
    # Settlement: a cluster of low white domes with lit windows and a mast, the large dim sun low on the horizon
    airless_sky(cv, 0.66, sun=(0.70, None, 0.30), n=50)
    grey_ground(cv, 0.66)
    limb(cv, [(0.26, 0.74), (0.26, 0.30)], mw(0.012, 0.005), '#8a94a2')
    glowdot(cv, 0.26, 0.29, mw(0.014, 0.006), '#ff6a5a', 0.9)
    for (x, b, rx, ry, n) in ((0.40, 0.80, 0.20, 0.14, 3), (0.72, 0.78, 0.16, 0.11, 2), (0.14, 0.82, 0.13, 0.09, 1), (0.58, 0.90, 0.17, 0.10, 2),
                              (0.90, 0.90, 0.12, 0.08, 1)):
        dome(cv, x, b, rx, ry, lit=n)
    cv.over('#c8ccd4', lines([((0.53, 0.86), (0.60, 0.80)), ((0.27, 0.82), (0.32, 0.86))], mw(0.014, 0.006)))


@building('transhuman', 'space', frame='steel', **SEED_KW)
def hz_lv_seed_s4(cv):
    # Daughter World: two people on a ridge seen from behind, a large dish beside them aimed at the sky, the big sun
    # fix pass: black sky (no air), the two in pressure suits - round helmets and life-support packs, rim-lit
    airless_sky(cv, 0.72, sun=(0.30, None, 0.30), n=60)
    ridge = poly([(XL, 0.80), (0.20, 0.74), (0.50, 0.70), (0.80, 0.73), (XR, 0.78), (XR, 1.02), (XL, 1.02)])
    cv.over(vgrad('#2a2226', '#0e0a0e', 0.70, 1.0), ridge)
    sil = '#141014'
    K.dish(cv, 0.76, 0.74, 0.46, col='#2a2228', ang=-38)
    before = cv.img.copy()
    suited(cv, 0.36, 0.76, 0.30, d=1, pose='stand', sil=sil)
    suited(cv, 0.50, 0.755, 0.27, d=-1, pose='point', sil=sil)
    figs = np.clip(np.abs(cv.img - before).sum(axis=2) * 20, 0, 1)
    cv.add('#ff7a4a', np.clip(figs - shift(figs, 0.006, 0.004), 0, 1) * 0.7)
    cv.add('#ff7a4a', blur(sub(ridge, shift(ridge, 0.0, 0.01)), 0.004) * 0.5)


if __name__ == '__main__':
    run(__name__, ICONS, 'r15_lk', procs=4)
