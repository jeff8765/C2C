"""Round 11 "Grandeur" - technology icons of thread RL (the Tongue), painter r11-art-t2.

    python icons_r11_tech_rl.py [ids] [--procs 4]      -> art/out/r11_tech_rl/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'RL'


def bubble(cv, cx, cy, w, h, col, tail=(-1, 1), strokes='#2a2a3a', kind='latin'):
    """a speech bubble with script-like strokes (never letters): kind latin (round loops) | cyrillic (angular) | none"""
    tx, ty = cx + tail[0] * w * 0.30, cy + h * 0.5
    m = union(rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, h * 0.35),
              poly([(tx - w * 0.08, cy + h * 0.4), (tx + w * 0.10, cy + h * 0.4), (tx + tail[0] * w * 0.12, ty + h * 0.35)]))
    S(cv, m, col, bv=0.02, gl=0.6, sh=0.45)
    if kind == 'none':
        return m
    for r in range(2):
        y = cy - h * 0.14 + r * h * 0.30
        x0, x1 = cx - w * 0.36, cx + w * (0.34 if r == 0 else 0.10)
        if kind == 'latin':
            pts = [(x, y + h * 0.07 * math.sin((x - x0) / (w * 0.06))) for x in np.linspace(x0, x1, 40)]
        else:
            pts = [(x, y + (h * 0.07 if i % 2 else -h * 0.07)) for i, x in enumerate(np.linspace(x0, x1, 9))]
        cv.over(strokes, line(pts, mw(0.012, 0.005)) * 0.85)
    return m


# ------------------------------------------------------------------------------------------------ classical
@tech('classical', thread=T)
def hz_tech_lexicography(cv):
    # the first dictionaries: an opened roll of bamboo slips, a red seal, the writing brush
    slips(cv, 0.47, 0.44, 0.78, n=11, ang=6)
    S(cv, rot(rect(0.60, 0.50, 0.70, 0.60), 6, 0.65, 0.55), '#b8241e', bv=0.008, gl=0.3, sh=0.2, ol=0.5)
    cv.over('#f4e0c8', rot(ring(0.65, 0.55, 0.03, 0.03, mw(0.01, 0.004)), 6, 0.65, 0.55) * 0.8)
    S(cv, line([(0.12, 0.86), (0.58, 0.72)], mw(0.026, 0.01)), '#c8a050', bv=0.008, gl=0.5, sh=0.4)          # the brush
    D(cv, union(*[line([(0.12 + 0.46 * t, 0.86 - 0.14 * t), (0.125 + 0.46 * t, 0.858 - 0.14 * t)], mw(0.03, 0.012)) for t in (0.3, 0.6)]), '#7a5a2a')
    S(cv, taper([(0.58, 0.72), (0.68, 0.69), (0.74, 0.68)], 0.04, 0.008), '#1a1418', bv=0.01, gl=0.4, sh=0.3)


# ------------------------------------------------------------------------------------------------ renaissance
@tech('renaissance', thread=T)
def hz_tech_standard_languages(cv):
    # the academy's dictionary: a thick leather volume standing, a crown stamped in gold, a quill across
    S(cv, poly([(0.62, 0.20), (0.72, 0.14), (0.72, 0.78), (0.62, 0.86)]), vgrad('#f8f0dc', '#c8b48a', 0.14, 0.86), bv=0.008, gl=0.3, sh=0.4)
    cv.over('#a8946a', lines([((0.63, 0.20 + 0.04 * i), (0.71, 0.15 + 0.04 * i)) for i in range(16)], mw(0.004, 0.002)) * 0.6)
    S(cv, poly([(0.26, 0.20), (0.62, 0.20), (0.62, 0.86), (0.26, 0.86)]), vgrad('#9a5a30', '#4a2410', 0.2, 0.86), bv=0.02, gl=0.4, sh=0.45)
    S(cv, poly([(0.18, 0.24), (0.26, 0.20), (0.26, 0.86), (0.18, 0.88)]), vgrad('#7a4420', '#3a1a08', 0.2, 0.88), bv=0.012, gl=0.4, sh=0.3)
    S(cv, poly([(0.26, 0.20), (0.36, 0.14), (0.72, 0.14), (0.62, 0.20)]), '#6a3a1a', bv=0.008, gl=0.3, sh=0)
    for y in (0.30, 0.34, 0.74, 0.78):                                  # gilt bands on the spine
        D(cv, rect(0.18, y, 0.26, y + 0.015), GOLD)
    cv.over('#e8c050', union(rect(0.30, 0.25, 0.58, 0.265), rect(0.30, 0.80, 0.58, 0.815),
                             rect(0.30, 0.25, 0.315, 0.815), rect(0.565, 0.25, 0.58, 0.815)) * 0.85)
    crown(cv, 0.44, 0.52, 0.22, col='#e8c050', gem='#e8c050')
    quill(cv, 0.52, 0.16, 0.62, ang=-18, ink=False)


@tech('renaissance', thread=T)
def hz_tech_sign_languages(cv):
    # two hands shaping a sign, with the motion drawn round them
    S(cv, ell(0.5, 0.50, 0.38), rgrad(0.42, 0.40, 0.5, '#2a8a8a', '#0e3a40'), bv=0.03, gl=0.3, sh=0.45)
    hand(cv, 0.35, 0.50, 0.46, skin=SKINS[1])
    # the second hand: fist with the index finger pointing up and the thumb out
    sk = SKINS[3]
    fist = union(rrect(0.56, 0.48, 0.76, 0.66, 0.05), rrect(0.60, 0.22, 0.65, 0.50, 0.025),
                 rot(rrect(0.50, 0.47, 0.60, 0.53, 0.025), -30, 0.57, 0.50), rect(0.60, 0.64, 0.72, 0.80))
    S(cv, fist, sk, bv=0.02, gl=0.3, sh=0.4)
    cv.over(darken(sk, 0.4), lines([((0.66, 0.52), (0.76, 0.52)), ((0.66, 0.57), (0.76, 0.57)), ((0.66, 0.62), (0.76, 0.62))], mw(0.007, 0.003)) * 0.6)
    for (cx, cy, r, a0, a1) in ((0.35, 0.40, 0.26, 200, 250), (0.35, 0.40, 0.31, 205, 245), (0.63, 0.30, 0.16, 290, 350), (0.63, 0.30, 0.21, 295, 345)):
        cv.over('#f4fbff', arc(cx, cy, r, r, a0, a1, mw(0.012, 0.005)) * 0.85)


@tech('renaissance', thread=T)
def hz_tech_decipherment(cv):
    # a broken slab with one text in three scripts; one royal name ringed in gold
    slab = poly([(0.16, 0.24), (0.30, 0.16), (0.46, 0.20), (0.58, 0.12), (0.74, 0.18), (0.84, 0.30), (0.86, 0.72), (0.74, 0.88),
                 (0.20, 0.88), (0.14, 0.60)])
    S(cv, slab, vgrad('#7a7c86', '#3a3c46', 0.12, 0.88), bv=0.03, gl=0.25, sh=0.45)
    ink = '#1e1e26'
    glyphs = []
    for i, x in enumerate(np.arange(0.24, 0.80, 0.075)):                 # hieroglyphic band: small figures
        glyphs.append(ell(x, 0.31, 0.018, 0.024) if i % 3 == 0 else (rect(x - 0.02, 0.29, x + 0.02, 0.305) if i % 3 == 1 else ell(x, 0.32, 0.012)))
        glyphs.append(rect(x - 0.004, 0.33, x + 0.004, 0.37) if i % 2 else ell(x, 0.36, 0.02, 0.008))
    cv.over(ink, union(*glyphs) * 0.85)
    cv.over(lighten('#5a5c66', 0.25), union(band(0.405, 0.415), band(0.595, 0.605)) * slab * 0.7)
    for y in (0.46, 0.53):                                                # cursive band: running lines
        cv.over(ink, line([(x, y + 0.012 * math.sin(x * 70)) for x in np.linspace(0.20, 0.80, 50)], mw(0.01, 0.004)) * 0.8)
    ticks = []
    for r, y in enumerate((0.66, 0.74, 0.81)):                            # the formal band: short square strokes
        for i, x in enumerate(np.arange(0.22 + 0.02 * r, 0.80 - 0.04 * r, 0.04)):
            ticks.append(((x, y - 0.02), (x, y + 0.02)) if (i + r) % 3 else ((x - 0.012, y), (x + 0.012, y)))
    cv.over(ink, lines(ticks, mw(0.009, 0.0035)) * 0.8)
    S(cv, ring(0.58, 0.32, 0.08, 0.05, mw(0.018, 0.007)), '#f0c040', bv=0.006, gl=0.8, sh=0.3)
    cv.glow(ring(0.58, 0.32, 0.08, 0.05, mw(0.018, 0.007)), '#ffd860', 0.03, 0.6)


# ------------------------------------------------------------------------------------------------ industrial
@tech('industrial', thread=T)
def hz_tech_constructed_languages(cv):
    # an enamel lapel badge: the green star of a planned world language, lines running out to the world
    pts = [(0.5 + 0.40 * math.cos(math.radians(a)), 0.46 + 0.40 * math.sin(math.radians(a))) for a in range(-90, 270, 30)]
    cv.over('#c8e0c8', lines([((0.5, 0.46), p) for p in pts], mw(0.008, 0.003)) * 0.6)
    for x, y in pts:
        if not (x > 0.74 and y > 0.74):
            glowdot(cv, x, y, 0.014, '#b8f0b8', 0.7)
    S(cv, ell(0.5, 0.46, 0.27), '#d8b04a', bv=0.02, gl=0.8, sh=0.45)
    S(cv, ell(0.5, 0.46, 0.235), rgrad(0.44, 0.40, 0.3, '#ffffff', '#d8dce0'), bv=0.03, gl=0.9, sh=0, ol=0.4)
    S(cv, star(0.5, 0.47, 0.20, 5, 0.42), vgrad('#5ad070', '#14682a', 0.27, 0.67), bv=0.02, gl=0.7, sh=0.25)


# ------------------------------------------------------------------------------------------------ atomic
@tech('atomic', thread=T)
def hz_tech_machine_translation(cv):
    # two speech bubbles in two scripts, joined through a chip
    trace = lines([[(0.26, 0.36), (0.26, 0.70), (0.38, 0.70)], [(0.68, 0.48), (0.68, 0.70), (0.54, 0.70)]], mw(0.018, 0.007))
    cv.glow(trace, '#ffb040', 0.035, 0.9)
    S(cv, trace, '#ffc860', bv=0.004, gl=0.6, sh=0.2, ol=0.4)
    bubble(cv, 0.30, 0.24, 0.42, 0.24, '#e8eef4', tail=(1, 1), strokes='#2a3a6a', kind='cyrillic')
    bubble(cv, 0.66, 0.38, 0.40, 0.22, '#ffe2a8', tail=(-1, 1), strokes='#6a3a10', kind='latin')
    cv.over('#c8a040', lines([((x, 0.60), (x, 0.80)) for x in (0.41, 0.46, 0.51)], mw(0.012, 0.005)))
    S(cv, rect(0.37, 0.62, 0.55, 0.78), '#2a2e36', bv=0.012, gl=0.6, sh=0.45)
    D(cv, rect(0.41, 0.66, 0.51, 0.74), '#6a7484')
    cv.glow(rect(0.42, 0.67, 0.50, 0.73), '#ffb040', 0.02, 0.5)


# ------------------------------------------------------------------------------------------------ stellar
@tech('stellar', thread=T)
def hz_tech_colony_dialects(cv):
    # three worlds a light-hour apart, each speaking in its own colour
    K.planet(cv, 0.28, 0.70, 0.17, 'mars')
    K.planet(cv, 0.76, 0.22, 0.10, 'europa')
    K.planet(cv, 0.20, 0.20, 0.07, 'titan')
    for x0, y0, x1, y1 in ((0.36, 0.56, 0.66, 0.30), (0.24, 0.28, 0.28, 0.52), (0.28, 0.20, 0.66, 0.22)):
        for t in np.linspace(0.15, 0.85, 6):
            cv.add('#8090c0', ell(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 0.006))
    bubble(cv, 0.58, 0.56, 0.26, 0.15, '#f08a3a', tail=(-1, 1), kind='none')
    bubble(cv, 0.58, 0.20, 0.20, 0.12, '#9a6ae0', tail=(1, 1), kind='none')
    bubble(cv, 0.36, 0.13, 0.16, 0.10, '#e8e0c0', tail=(-1, 1), kind='none')
    for (x, y, n, c) in ((0.58, 0.56, 3, '#5a2a0a'), (0.58, 0.20, 2, '#2a1a4a'), (0.36, 0.13, 2, '#5a4a2a')):
        for i in range(n):
            D(cv, ell(x + (i - (n - 1) / 2) * 0.05, y, 0.012), c)


if __name__ == '__main__':
    run('icons_r11_tech_rl', ICONS, 'r11_tech_rl', procs=4)
