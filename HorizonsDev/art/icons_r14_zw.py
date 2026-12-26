"""Round 14 "Cavalcade" - batch ZW: 21 civics of live categories (Religion, Welfare, Currency, Workforce, Education,
Immigration, Agriculture, Garbage, Foreign Affairs, Justice, Purpose) of content/r14/staging/ZW/_work/art_ZW.tsv.
Painter r14-art-c, 2026-12-05. Icons only.

Like the pack's civics of these categories (icons_r7_ti, icons_r11_id / ie): one bold object or small scene on a
plain ground of its own colour, copper frame. People are faceless kit figures (no likenesses). No text or digits:
the tax form, the bond and the treaty carry ruled lines and ornament only. The brief's Ottoman tughra is a
calligraphic monogram (writing), so the treaty carries the sultan's seal as a gilt rosette on red instead (a first
attempt at an abstract flourish read as Latin letters at 192 px). The Megachurch cross is white and gold on blue; the
Problem-Solving Courts cross is green on ivory - neither is the protected red-on-white emblem.

    python icons_r14_zw.py [ids] --procs 4          -> out/r14_zw/icon, big, sheets, lint
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r11_ia import family_kinds, sil, clasp                       # noqa: F401
from icons_r11_ie import gavel, seedling, waves, padlock                # noqa: F401
from icons_r11_ic import arrow, horse_head                              # noqa: F401
from icons_r11_id import forearm                                        # noqa: F401
from icons_r14_zv import coin                                           # noqa: F401  (this painter's batch ZV)

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
fam, civic_on = family_kinds(civic)


# ===================================================================================== helpers (this painter)
def handset(cv, cx, cy, s, ang, col):
    """A classic telephone handset (ear cup, handle, mouth cup) of length s, turned ang degrees."""
    R_ = (lambda m: rot(m, ang, cx, cy))
    m = union(R_(rrect(cx - s * 0.36, cy - s * 0.07, cx + s * 0.36, cy + s * 0.04, s * 0.05)),
              R_(rrect(cx - s * 0.50, cy - s * 0.02, cx - s * 0.26, cy + s * 0.16, s * 0.06)),
              R_(rrect(cx + s * 0.26, cy - s * 0.02, cx + s * 0.50, cy + s * 0.16, s * 0.06)))
    S(cv, m, vgrad(lighten(col, 0.35), darken(col, 0.25), cy - s * 0.2, cy + s * 0.2), bv=0.02, gl=0.8, sh=0.5)
    return m


def paper(cv, m, y0, y1, ang=0, top='#fbf6e8', bottom='#e4d8bc'):
    S(cv, m, vgrad(top, bottom, y0, y1), bv=0.01, gl=0.2, sh=0.5)


# ===================================================================================== RELIGION
@civic_on('#0a1240', '#3a4aa0')
def hz_civic_megachurches(cv):
    cv.add('#ff9a5a', blur(ell(0.5, 0.70, 0.46, 0.14), 0.06) * 0.45)                                           # dusk glow
    S(cv, union(ell(0.5, 0.64, 0.38, 0.16) * band(-9, 0.64), rect(0.12, 0.63, 0.88, 0.80)), vgrad('#f4f6fa', '#a8b0c0', 0.48, 0.80), bv=0.02, gl=0.6, sh=0.45)
    cv.over('#ffd870', rect(0.14, 0.66, 0.86, 0.70) * 0.9)                                                       # lit window band
    cv.glow(rect(0.14, 0.66, 0.86, 0.70), '#ffd060', 0.03, 0.5)
    S(cv, poly([(0.38, 0.80), (0.62, 0.80), (0.58, 0.70), (0.42, 0.70)]), '#ffe8a0', bv=0.006, gl=0.6, sh=0.2)   # the entrance
    S(cv, rect(0.36, 0.69, 0.64, 0.72), '#c8a040', bv=0.006, gl=0.7, sh=0.3)                                     # canopy
    cr = union(rect(0.48, 0.12, 0.52, 0.56), rect(0.42, 0.22, 0.58, 0.26))                                       # the tall plain cross
    cv.glow(cr, '#ffe8a0', 0.04, 0.6)
    S(cv, cr, vgrad('#ffffff', '#e0b848', 0.12, 0.56), bv=0.008, gl=0.8, sh=0.4)
    for i, x in enumerate(np.linspace(0.14, 0.86, 13)):                                                         # the crowd streaming in
        if abs(x - 0.5) < 0.05:
            continue
        y = 0.88 - 0.02 * (i % 2)
        S(cv, union(ell(x, y, 0.028, 0.035), ell(x, y - 0.045, 0.016, 0.018)), ('#2a2a4a', '#3a2a3a', '#1e2a3a')[i % 3], bv=0.004, gl=0.2, sh=0.2, ol=0.4)


# ===================================================================================== WELFARE
@civic_on('#3a2a1e', '#b08a62')
def hz_civic_mothers_pensions(cv):
    cv.glow(ell(0.5, 0.22, 0.12), '#e8f0ff', 0.06, 0.6)
    coin(cv, 0.5, 0.22, 0.11, col='#c8d0dc')
    D(cv, star(0.5, 0.22, 0.045, 6, 0.5), '#8a929e')
    S(cv, rect(0.10, 0.89, 0.90, 0.91), '#5a4030', bv=0.004, sh=0.2)
    dress = '#5a6e94'
    S(cv, union(poly([(0.44, 0.44), (0.56, 0.44), (0.66, 0.90), (0.34, 0.90)]), ell(0.5, 0.45, 0.07, 0.03)), vgrad(lighten(dress, 0.15), darken(dress, 0.2), 0.42, 0.9), bv=0.02, gl=0.3, sh=0.45)   # the mother
    S(cv, ell(0.5, 0.36, 0.055, 0.065), SKINS[1], bv=0.02, gl=0.3, sh=0.3)
    S(cv, union(ell(0.5, 0.33, 0.06, 0.045) * band(-9, 0.345), ell(0.5, 0.29, 0.03, 0.025)), '#3a2a1e', bv=0.01, gl=0.3, sh=0.1)   # hair in a bun
    D(cv, rect(0.44, 0.58, 0.56, 0.60), '#f0e8d8')
    for side, (x, h, coat) in ((-1, (0.25, 0.34, '#c89a6a')), (1, (0.75, 0.30, '#8ab0c8'))):
        S(cv, taper([(0.5 + side * 0.06, 0.47), (0.5 + side * 0.14, 0.62), (x - side * 0.05, 0.89 - h * 0.55)], 0.035, 0.028), dress, bv=0.008, gl=0.3, sh=0.3)
        S(cv, ell(x - side * 0.05, 0.89 - h * 0.55, 0.022), SKINS[1], bv=0.008, sh=0.2)
        person(cv, x, 0.89, h, d=-side, pose='stand', coat=coat, legs='#5a4636', head='hair', headc='#4a3020', skin=SKINS[0])


@civic_on('#262c34', '#6a7888')
def hz_civic_negative_income_tax(cv):
    fm = rot(rect(0.16, 0.12, 0.70, 0.84), -4, 0.43, 0.48)
    paper(cv, fm, 0.12, 0.84)
    cv.over('#7a8494', rot(lines([((0.22, y), (0.64, y)) for y in np.arange(0.18, 0.36, 0.04)] + [((0.22, y), (0.64, y)) for y in np.arange(0.60, 0.80, 0.04)], mw(0.008, 0.003)), -4, 0.43, 0.48) * 0.6)
    D(cv, rot(union(*[rect(0.52, y - 0.012, 0.62, y + 0.012) for y in (0.64, 0.72)]), -4, 0.43, 0.48), '#e8e2d0')
    # the bold minus, curling at its end into a falling coin
    mn = union(line([(0.24, 0.46), (0.56, 0.46)], 0.075), line(bez((0.55, 0.46), (0.70, 0.46), (0.72, 0.58), 10), 0.05))
    S(cv, mn, '#1a1a1e', bv=0.012, gl=0.4, sh=0.4)
    cv.over('#ffffff', lines([((0.80, 0.50), (0.80, 0.58)), ((0.86, 0.54), (0.86, 0.62))], mw(0.010, 0.004)) * 0.5)
    cv.glow(ell(0.74, 0.74, 0.09), '#ffd860', 0.06, 0.7)
    coin(cv, 0.74, 0.74, 0.10)


# ===================================================================================== CURRENCY
@civic_on('#081236', '#2a4a90')
def hz_civic_monetary_union(cv):
    outer = ((0.24, 0.34), (0.76, 0.34), (0.5, 0.80))
    lk = Z()
    for i in range(3):                                                                                             # thin chains between them
        (x0, y0), (x1, y1) = outer[i], outer[(i + 1) % 3]
        for t in np.linspace(0.15, 0.85, 7):
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            lk = union(lk, ring(x, y, 0.018, 0.012 if i == 0 else 0.018, mw(0.008, 0.003)))
    S(cv, lk, '#c8ccd4', bv=0.003, gl=0.7, sh=0.3, ol=0.4)
    for (x, y), col, mk in zip(outer, ('#d8a840', '#c8ccd4', '#c87a3a'), ('leaf', 'wheel', 'bars')):
        coin(cv, x, y, 0.13, col=col)
        if mk == 'leaf':
            D(cv, X.leaf(x, y, 0.08, 30), darken(col, 0.2))
        elif mk == 'wheel':
            D(cv, union(ring(x, y, 0.05, 0.05, mw(0.010, 0.004)), lines([((x - 0.05, y), (x + 0.05, y)), ((x, y - 0.05), (x, y + 0.05))], mw(0.010, 0.004))), darken(col, 0.25))
        else:
            D(cv, union(*[rect(x - 0.05, y - 0.04 + 0.03 * k, x + 0.05, y - 0.03 + 0.03 * k) for k in range(3)]), darken(col, 0.25))
    cv.glow(ell(0.5, 0.50, 0.17), '#fff0a0', 0.08, 0.9)
    coin(cv, 0.5, 0.50, 0.17, col='#f0c848')
    D(cv, star(0.5, 0.50, 0.09, 8, 0.45), '#fff2b0')


# ===================================================================================== WORKFORCE
@civic_on('#1a1e22', '#4a5258')
def hz_civic_flexitime(cv):
    cx, cy, r = 0.5, 0.42, 0.30
    S(cv, ell(cx, cy, r + 0.03), '#3a4048', bv=0.02, gl=0.6, sh=0.5)
    S(cv, ell(cx, cy, r), vgrad('#ffffff', '#d8e0e4', cy - r, cy + r), bv=0.02, gl=0.3, sh=0, ol=0.3)
    cv.over('#30d0c0', sub(pie(cx, cy, r * 0.92, 140, 230), ell(cx, cy, r * 0.62)) * 0.35)                     # the band, sliding
    S(cv, sub(pie(cx, cy, r * 0.92, 250, 340), ell(cx, cy, r * 0.62)), '#1ab0a0', bv=0.006, gl=0.5, sh=0.2, ol=0.3)
    for k, a in ((-1, 238), (1, 352)):
        x, y = cx + r * 0.77 * math.cos(math.radians(a)), cy + r * 0.77 * math.sin(math.radians(a))
        D(cv, regpoly(x, y, 0.03, 3, math.radians(a + (90 if k > 0 else -90))), '#0e7a70')
    D(cv, lines([((cx + r * 0.88 * math.cos(math.radians(a)), cy + r * 0.88 * math.sin(math.radians(a))), (cx + r * 0.98 * math.cos(math.radians(a)), cy + r * 0.98 * math.sin(math.radians(a)))) for a in range(0, 360, 30)], mw(0.012, 0.005)), '#2a2e34')
    S(cv, union(line([(cx, cy), (cx + 0.12, cy - 0.10)], mw(0.022, 0.009)), line([(cx, cy), (cx - 0.02, cy - 0.22)], mw(0.016, 0.006))), '#1a1e22', bv=0.004, gl=0.4, sh=0.3)
    S(cv, ell(cx, cy, 0.022), '#e8483a', bv=0.006, gl=0.6, sh=0.2)
    # the small commuter train below
    S(cv, rect(0.10, 0.865, 0.90, 0.875), '#8a9098', bv=0.002, sh=0.2)
    tr = union(rrect(0.20, 0.77, 0.50, 0.86, 0.02), rrect(0.51, 0.77, 0.82, 0.86, 0.02), ell(0.82, 0.815, 0.05, 0.045) * rect(0.82, 0.7, 0.9, 0.9))
    S(cv, tr, vgrad('#f4f6f8', '#b8c0c8', 0.77, 0.86), bv=0.01, gl=0.7, sh=0.4)
    D(cv, rect(0.20, 0.835, 0.87, 0.845) * tr, '#1ab0a0')
    D(cv, union(*[rect(x, 0.785, x + 0.04, 0.815) for x in np.arange(0.23, 0.80, 0.065)]), '#2a3440')


@civic_on('#24282e', '#6a7480')
def hz_civic_codetermination(cv):
    for x in np.linspace(0.24, 0.76, 4):                                                                          # equal chairs on both sides
        for y in (0.24, 0.76):
            S(cv, rrect(x - 0.06, y - 0.05, x + 0.06, y + 0.05, 0.02), '#5a6270', bv=0.012, gl=0.4, sh=0.4)
            D(cv, rect(x - 0.06, y + (-0.05 if y < 0.5 else 0.035), x + 0.06, y + (-0.035 if y < 0.5 else 0.05)), '#3a404a')
    S(cv, rrect(0.12, 0.32, 0.88, 0.68, 0.05), vgrad('#8a5a34', '#4a2e18', 0.32, 0.68), bv=0.02, gl=0.6, sh=0.5)  # the long table
    cv.add('#ffffff', rect(0.16, 0.35, 0.84, 0.37) * 0.15)
    # the worker's hard hat (left) and the manager's briefcase (right), facing each other
    S(cv, union(ell(0.32, 0.53, 0.13, 0.11) * band(-9, 0.53), ell(0.32, 0.535, 0.17, 0.035)), vgrad('#ffe060', '#d8a010', 0.40, 0.56), bv=0.02, gl=0.8, sh=0.45)
    D(cv, rect(0.31, 0.42, 0.33, 0.53), '#e8b820')
    S(cv, rrect(0.56, 0.44, 0.82, 0.60, 0.02), vgrad('#3a2a22', '#1a1210', 0.44, 0.60), bv=0.015, gl=0.6, sh=0.45)
    S(cv, arc(0.69, 0.44, 0.045, 0.035, 180, 360, mw(0.016, 0.006)), '#2a1e18', bv=0.004, gl=0.5, sh=0.3)
    D(cv, union(rect(0.60, 0.47, 0.63, 0.49), rect(0.75, 0.47, 0.78, 0.49)), BRASS)


# ===================================================================================== EDUCATION
@civic_on('#1e5a8a', '#8ac8ee')
def hz_civic_comprehensive_schools(cv):
    S(cv, rect(0.12, 0.26, 0.88, 0.82), vgrad('#c8583a', '#8a3020', 0.26, 0.82), bv=0.012, gl=0.2, sh=0.45)     # the brick school
    cv.over('#6a2414', lines([((0.12, y), (0.88, y)) for y in np.arange(0.30, 0.82, 0.035)], mw(0.005, 0.002)) * 0.45)
    S(cv, rect(0.10, 0.23, 0.90, 0.27), '#e8e0d0', bv=0.006, gl=0.3, sh=0.3)
    for x in (0.18, 0.26, 0.68, 0.76):
        D(cv, rect(x, 0.32, x + 0.06, 0.44), '#bfe0f4')
    D(cv, union(*[rect(x, 0.52, x + 0.06, 0.62) for x in (0.18, 0.26, 0.68, 0.76)]), '#bfe0f4')
    S(cv, ell(0.5, 0.36, 0.06), '#f8f6f0', bv=0.01, gl=0.5, sh=0.3)                                               # the plain clock
    D(cv, lines([((0.5, 0.36), (0.5, 0.32)), ((0.5, 0.36), (0.53, 0.37))], mw(0.010, 0.004)), '#2a2a2a')
    dr = rect(0.38, 0.48, 0.62, 0.82)                                                                               # the one wide open door
    cv.over(vgrad('#ffe8a8', '#d89a48', 0.48, 0.82), dr)
    cv.glow(dr, '#ffd890', 0.04, 0.5)
    S(cv, poly([(0.38, 0.48), (0.31, 0.46), (0.31, 0.84), (0.38, 0.82)]), '#3a6a9a', bv=0.006, gl=0.4, sh=0.3)  # the door leaf, open
    S(cv, rect(0.10, 0.82, 0.90, 0.90), '#c8c4b8', bv=0.004, sh=0.2)
    for x, h, c, d in ((0.18, 0.20, '#e8a030', 1), (0.28, 0.26, '#3a6ab0', 1), (0.44, 0.16, '#d84a3a', 1), (0.56, 0.24, '#5a9a4a', -1), (0.70, 0.18, '#8a4ab0', -1), (0.82, 0.28, '#2a8a8a', -1)):
        person(cv, x, 0.89, h, d=d, pose='walk', coat=c, legs='#3a3a4a', head='hair', headc='#3a2a1a', skin=SKINS[(int(x * 10)) % 5])


# ===================================================================================== IMMIGRATION
@civic_on('#0c1a3a', '#2a4a80')
def hz_civic_family_reunification(cv):
    S(cv, sub(rrect(0.12, 0.16, 0.88, 0.86, 0.03), rrect(0.18, 0.30, 0.82, 0.90, 0.02)), '#e8ecf0', bv=0.012, gl=0.5, sh=0.45)   # the gate
    S(cv, rect(0.18, 0.18, 0.82, 0.29), '#f08a2a', bv=0.008, gl=0.4, sh=0.2)                                    # the arrivals board
    pl = rot(union(ell(0.5, 0.235, 0.14, 0.02), poly([(0.47, 0.235), (0.42, 0.20), (0.45, 0.20), (0.53, 0.235)]), poly([(0.40, 0.235), (0.37, 0.21), (0.39, 0.21), (0.43, 0.235)])), -12, 0.5, 0.235)
    D(cv, pl, '#ffffff')
    cv.over(vgrad('#2a3a6a', '#1a2448', 0.3, 0.86), rect(0.18, 0.30, 0.82, 0.86) * 0.6)
    cv.add('#ffc070', blur(ell(0.48, 0.70, 0.26, 0.14), 0.04) * 0.35)
    fam_ = ((0.30, 0.34, '#c8c4c0', '#e8e8e8'), (0.44, 0.44, '#d86a2a', '#2a1e16'), (0.58, 0.42, '#f0e8d8', '#5a3a1e'), (0.50, 0.22, '#f0a030', '#3a2a1a'))
    for x, h, c, hair in fam_:                                                                                     # grandmother, parents, child embracing
        person(cv, x, 0.86, h, d=1 if x < 0.5 else -1, pose='stand', coat=c, legs=darken(c, 0.35), head='hair', headc=hair, skin=SKINS[2])
    S(cv, line([(0.30, 0.66), (0.44, 0.60), (0.58, 0.60)], mw(0.022, 0.009)), '#d86a2a', bv=0.004, gl=0.3, sh=0.2)   # arms across shoulders
    S(cv, rrect(0.66, 0.70, 0.80, 0.86, 0.015), '#b8582a', bv=0.012, gl=0.5, sh=0.45)                             # the suitcase
    S(cv, arc(0.73, 0.70, 0.03, 0.025, 180, 360, mw(0.014, 0.005)), '#4a2a14', bv=0.003, sh=0.2)
    D(cv, rect(0.66, 0.76, 0.80, 0.77), '#e8d0a0')


@civic_on('#0a2a4e', '#5a9ad0')
def hz_civic_diaspora_bonds(cv):
    sea = rect(0.06, 0.70, 0.94, 0.94)
    cv.over(vgrad('#3a8ac8', '#1a4a8a', 0.70, 0.94), sea)
    waves(cv, 0.76, '#7ac0e8', n=5, amp=0.012)
    waves(cv, 0.84, '#5aa8d8', x0=0.2, x1=0.8, n=4, amp=0.012)
    S(cv, union(ell(0.86, 0.72, 0.16, 0.10) * band(-9, 0.72), rect(0.72, 0.70, 0.94, 0.72)), '#5a9a48', bv=0.012, gl=0.3, sh=0.3)   # the homeland coast
    for x in (0.78, 0.84):
        S(cv, rect(x, 0.62, x + 0.04, 0.68), '#f4ead8', bv=0.004, sh=0.2)
        D(cv, poly([(x - 0.005, 0.62), (x + 0.02, 0.60), (x + 0.045, 0.62)]), '#c8583a')
    cv.over('#ffffff', line(bez((0.10, 0.62), (0.20, 0.50), (0.34, 0.52), 16), mw(0.010, 0.004)) * 0.35)      # its trail
    # the bond, folded into a paper plane
    nose = (0.72, 0.30)
    wing1 = poly([nose, (0.24, 0.24), (0.36, 0.42)])
    wing2 = poly([nose, (0.36, 0.42), (0.30, 0.56)])
    keel = poly([nose, (0.36, 0.42), (0.40, 0.50)])
    S(cv, wing1, vgrad('#fffaf0', '#e8dcc0', 0.24, 0.42), bv=0.01, gl=0.4, sh=0.5)
    S(cv, wing2, vgrad('#e8dcc0', '#c8b890', 0.30, 0.56), bv=0.01, gl=0.3, sh=0.3)
    S(cv, keel, '#d8cca8', bv=0.006, gl=0.3, sh=0.2)
    gu = Z()
    for k in range(4):
        gu = union(gu, line([(0.30 + 0.09 * t + 0.2 * t * t, 0.27 + 0.03 * k + 0.012 * math.sin(t * 40 + k)) for t in np.linspace(0.02, 0.98, 30)], mw(0.006, 0.0025)))
    cv.over('#2a8a5a', gu * wing1 * 0.8)
    D(cv, ell(0.40, 0.31, 0.03, 0.018), '#c89a2a')


# ===================================================================================== AGRICULTURE
@civic_on('#a8946c', '#f6ecd2')
def hz_civic_sharecropping(cv):
    sheaf(cv, 0.5, 0.48, 0.66, col='#e6b84a')
    gap = rect(0.485, 0.06, 0.515, 0.92)                                                                           # the clean cut
    cv.over('#f2e6c8', gap)
    D(cv, union(rect(0.480, 0.12, 0.486, 0.84), rect(0.514, 0.12, 0.520, 0.84)), '#a8782a')
    # the sickle (left)
    S(cv, sub(ell(0.20, 0.52, 0.12, 0.13), ell(0.23, 0.50, 0.10, 0.11)) * band(-9, 0.56), '#c8ccd2', bv=0.008, gl=0.8, sh=0.4)
    S(cv, line([(0.26, 0.60), (0.30, 0.76)], mw(0.032, 0.013)), '#7a4a22', bv=0.008, gl=0.4, sh=0.4)
    # the landlord's ledger (right)
    S(cv, rot(rect(0.68, 0.58, 0.90, 0.82), 8, 0.79, 0.70), '#5a2a1a', bv=0.015, gl=0.4, sh=0.5)
    D(cv, rot(rect(0.70, 0.60, 0.88, 0.80), 8, 0.79, 0.70), '#7a3a22')
    D(cv, rot(rect(0.70, 0.66, 0.88, 0.68), 8, 0.79, 0.70), '#c8a040')


# ===================================================================================== GARBAGE
@civic_on('#262628', '#626468')
def hz_civic_municipal_refuse_collection(cv):
    # art fix pass: one dustcart, one bin tipping into it at the back - nothing else
    S(cv, rect(0.08, 0.86, 0.92, 0.89), '#3a3a3c', bv=0.004, sh=0.2)
    body = poly([(0.10, 0.44), (0.62, 0.44), (0.58, 0.74), (0.14, 0.74)])                                         # the dustcart
    S(cv, body, vgrad('#2e7a52', '#123a26', 0.44, 0.74), bv=0.02, gl=0.4, sh=0.5)
    D(cv, union(rect(0.10, 0.44, 0.62, 0.48), rect(0.12, 0.60, 0.60, 0.63)), BRASS, gl=0.7)
    S(cv, ring(0.36, 0.76, 0.12, 0.12, 0.035), '#3a2a1a', bv=0.006, gl=0.4, sh=0.4)                               # the big wheel
    S(cv, lines([((0.36 + 0.10 * math.cos(math.radians(a)), 0.76 + 0.10 * math.sin(math.radians(a))), (0.36, 0.76)) for a in range(0, 360, 60)], mw(0.016, 0.006)), '#4a3420', bv=0.003, sh=0.1)
    S(cv, ell(0.36, 0.76, 0.035), BRASS, bv=0.008, gl=0.7, sh=0.2)
    # the round metal bin, tipped over the cart's back edge, its rubbish pouring in
    bn = rot(union(rect(0.62, 0.20, 0.86, 0.40), ell(0.74, 0.40, 0.12, 0.035), ell(0.74, 0.20, 0.12, 0.035)), 55, 0.70, 0.34)
    S(cv, bn, vgrad('#e0e4ea', '#6a7078', 0.12, 0.50), bv=0.02, gl=0.8, sh=0.5)
    D(cv, rot(union(rect(0.62, 0.26, 0.86, 0.275), rect(0.62, 0.33, 0.86, 0.345)), 55, 0.70, 0.34), '#8a9098')
    S(cv, ells([(0.52, 0.40, 0.035, 0.025), (0.46, 0.43, 0.04, 0.025), (0.56, 0.35, 0.025, 0.02)]), '#2a2420', bv=0.006, gl=0.2, sh=0.2, ol=0.4)


@civic_on('#8a9890', '#e6eee8')
def hz_civic_pay_as_you_throw(cv):
    bag = union(ell(0.40, 0.66, 0.24, 0.21), ell(0.40, 0.50, 0.17, 0.14), poly([(0.34, 0.40), (0.46, 0.40), (0.43, 0.30), (0.37, 0.30)]))
    S(cv, bag, vgrad('#4a4a50', '#0e0e12', 0.30, 0.86), bv=0.04, gl=0.9, sh=0.5)                                  # the tied black bag
    cv.add('#ffffff', arc(0.32, 0.60, 0.10, 0.14, 200, 250, mw(0.014, 0.006)) * 0.35)
    S(cv, union(ell(0.36, 0.27, 0.04, 0.03), ell(0.44, 0.26, 0.04, 0.03)), '#1a1a1e', bv=0.01, gl=0.7, sh=0.3)  # the knot ears
    thin(cv, line(bez((0.42, 0.32), (0.56, 0.30), (0.62, 0.38), 10), mw(0.008, 0.003)), '#8a6a3a', sh=0.2)        # the string
    tg = rot(poly([(0.60, 0.36), (0.66, 0.30), (0.86, 0.30), (0.86, 0.58), (0.66, 0.58), (0.60, 0.52)]), -10, 0.73, 0.44)
    S(cv, tg, vgrad('#ffffff', '#e4e0d4', 0.3, 0.58), bv=0.012, gl=0.3, sh=0.5)                                 # the paper price tag
    D(cv, rot(ring(0.645, 0.44, 0.014, 0.014, mw(0.008, 0.003)), -10, 0.73, 0.44), '#8a8478')
    coin(cv, 0.77, 0.45, 0.065)
    # the bin lid with its coin slot, a green accent
    S(cv, rrect(0.64, 0.74, 0.90, 0.92, 0.02), '#3a9a4a', bv=0.012, gl=0.5, sh=0.45)
    S(cv, rrect(0.62, 0.70, 0.92, 0.75, 0.015), '#4ab05a', bv=0.008, gl=0.6, sh=0.3)
    D(cv, rect(0.72, 0.715, 0.82, 0.73), '#0e2a14', depth=-1)


# ===================================================================================== FOREIGN AFFAIRS
@civic_on('#3a342e', '#a89a88')
def hz_civic_client_kingdoms(cv):
    # art fix pass: the great crown above, a smaller crown bowed beneath it on its purple cushion
    cv.glow(ell(0.58, 0.30, 0.22, 0.14), '#ffe8a0', 0.08, 0.5)
    crown(cv, 0.58, 0.30, 0.50, gem='#6a2a8a')
    S(cv, rrect(0.12, 0.76, 0.62, 0.90, 0.05), vgrad('#8a3a9a', '#4a1a5a', 0.76, 0.90), bv=0.025, gl=0.5, sh=0.45)
    D(cv, ells([(0.13, 0.90, 0.02, 0.03), (0.61, 0.90, 0.02, 0.03)]), GOLD)
    cx, cy, s = 0.38, 0.66, 0.36
    R_ = (lambda m: rot(m, -22, cx, cy + s * 0.3))
    cm = R_(poly([(cx - s * 0.45, cy + s * 0.3), (cx - s * 0.48, cy - s * 0.15), (cx - s * 0.24, cy + s * 0.04), (cx, cy - s * 0.32),
                  (cx + s * 0.24, cy + s * 0.04), (cx + s * 0.48, cy - s * 0.15), (cx + s * 0.45, cy + s * 0.3)]))
    S(cv, cm, vgrad('#ffe890', '#b8862a', cy - s * 0.3, cy + s * 0.3), bv=0.02, gl=0.8, sh=0.4)
    D(cv, R_(rect(cx - s * 0.46, cy + s * 0.20, cx + s * 0.46, cy + s * 0.32)), '#c8962a')
    D(cv, R_(ells([(cx + x * s, cy + s * 0.26, s * 0.045, s * 0.045) for x in (-0.24, 0, 0.24)])), '#c8283a')


@civic_on('#063a38', '#2a8a80')
def hz_civic_capitulations(cv):
    waves(cv, 0.58, '#5ac0b8', x0=0.30, x1=0.90, n=4, amp=0.01)
    # the European merchant ship under full sail (hull, three masts, billowing square sails)
    hl = poly([(0.40, 0.48), (0.86, 0.48), (0.80, 0.57), (0.46, 0.57)])
    S(cv, hl, vgrad('#7a4a28', '#3a2010', 0.48, 0.57), bv=0.01, gl=0.4, sh=0.3)
    D(cv, rect(0.42, 0.505, 0.84, 0.515) * hl, '#c8a040')
    for mx, top in ((0.52, 0.18), (0.64, 0.12), (0.76, 0.20)):
        thin(cv, line([(mx, 0.48), (mx, top)], mw(0.010, 0.004)), '#3a2010')
        for (y0, y1, w) in ((top + 0.03, top + 0.15, 0.05), (top + 0.16, 0.45, 0.06)):
            sl = union(poly([(mx - w, y0), (mx + w, y0), (mx + w * 0.9, y1), (mx - w * 0.9, y1)]), ell(mx, y1, w * 0.9, 0.025))
            S(cv, sl, hgrad('#ffffff', '#d8ccb0', mx - w, mx + w), bv=0.012, gl=0.4, sh=0.3)
    sc = rect(0.12, 0.58, 0.80, 0.88)                                                                                 # the treaty scroll
    paper(cv, sc, 0.58, 0.88)
    for x in (0.12, 0.80):
        S(cv, ell(x, 0.73, 0.03, 0.16), '#e0d0a8', bv=0.012, gl=0.4, sh=0.3)
    cv.over('#7a6a50', lines([((0.48, y), (0.74, y)) for y in np.arange(0.68, 0.84, 0.035)], mw(0.008, 0.003)) * 0.6)
    # the sultan's seal at the head of the treaty: a gilt rosette of interlaced petals in a ring (ornament only)
    rc = (0.29, 0.73)
    pet = union(*[rot(ell(rc[0] + 0.045, rc[1], 0.045, 0.018), a, rc[0], rc[1]) for a in range(0, 180, 30)])
    S(cv, ell(*rc, 0.105), rgrad(rc[0] - 0.03, rc[1] - 0.03, 0.13, '#e8483a', '#7a0e0e'), bv=0.02, gl=0.6, sh=0.45)
    D(cv, ring(rc[0], rc[1], 0.085, 0.085, mw(0.010, 0.004)), '#e8c060')
    S(cv, pet, '#e8c060', bv=0.006, gl=0.8, sh=0.2, ol=0.4)
    D(cv, ell(*rc, 0.018), '#7a0e0e')


@civic_on('#2a6aa8', '#a0d4f4')
def hz_civic_development_assistance(cv):
    gl_ = ell(0.5, 1.02, 0.44)
    S(cv, gl_, rgrad(0.4, 0.70, 0.5, '#7ac0f0', '#1a5aa0'), bv=0.03, gl=0.5, sh=0.3)                                # the globe
    cv.over('#5aa048', inter(gl_, union(ell(0.32, 0.80, 0.10, 0.06), ell(0.62, 0.74, 0.12, 0.05), ell(0.78, 0.86, 0.06, 0.05))))
    forearm(cv, 0.02, 0.58, 0.32, 0.46, '#f4f4f0', SKINS[1], w=0.11)                                                # the giving hand
    forearm(cv, 0.98, 0.58, 0.68, 0.46, '#3a5a8a', SKINS[3], w=0.11)                                                # the receiving hand
    seedling(cv, 0.42, 0.42, 0.30)
    S(cv, rot(rect(0.52, 0.34, 0.66, 0.42), -8, 0.59, 0.38), '#b8482a', bv=0.012, gl=0.3, sh=0.45)                 # the brick
    D(cv, rot(union(ell(0.56, 0.37, 0.012), ell(0.62, 0.37, 0.012)), -8, 0.59, 0.38), '#7a2a1a', depth=-1)


@civic_on('#b4a88e', '#f6eedc')
def hz_civic_detente(cv):
    pts = [(0.30 + 0.40 * t + 0.03 * math.cos(t * 50), 0.62 + 0.04 * math.sin(t * 3.1) + 0.03 * math.sin(t * 50)) for t in np.linspace(0, 1, 160)]
    S(cv, line(pts, mw(0.012, 0.005)), '#4a4a4a', bv=0.003, gl=0.5, sh=0.3, ol=0.4)                                # the one coiled cord
    handset(cv, 0.26, 0.40, 0.44, 35, '#c8282a')
    handset(cv, 0.74, 0.40, 0.44, -35, '#1e1e22')
    # the olive branch over the cord
    S(cv, line([(0.40, 0.72), (0.62, 0.56)], mw(0.012, 0.005)), '#6a5a2a', bv=0.003, sh=0.2)
    for i, t in enumerate(np.linspace(0.1, 0.9, 6)):
        x, y = 0.40 + 0.22 * t, 0.72 - 0.16 * t
        k = 1 if i % 2 else -1
        S(cv, X.leaf(x + k * 0.02, y - 0.03, 0.05, 40 * k), '#7a8a3a', bv=0.01, gl=0.4, sh=0.3)
    S(cv, ell(0.60, 0.60, 0.018, 0.024), '#3a4a2a', bv=0.006, gl=0.7, sh=0.2)


# ===================================================================================== JUSTICE
@civic_on('#141c30', '#4a5a7a')
def hz_civic_probation(cv):
    cv.glow(ell(0.82, 0.24, 0.05), '#ffc860', 0.12, 1.0)                                                          # the street lamp
    cv.add('#ffc060', blur(poly([(0.78, 0.26), (0.86, 0.26), (0.98, 0.92), (0.52, 0.92)]), 0.04) * 0.3)
    S(cv, rect(0.81, 0.26, 0.83, 0.90), '#1e1e24', bv=0.004, sh=0.3)
    S(cv, poly([(0.78, 0.20), (0.86, 0.20), (0.85, 0.28), (0.79, 0.28)]), '#fff0b0', bv=0.004, gl=0.8, sh=0.2)
    S(cv, rect(0.08, 0.14, 0.34, 0.90), '#3a3e48', bv=0.012, gl=0.3, sh=0.4)                                      # the cell door frame
    cv.over('#0a0c12', rect(0.12, 0.18, 0.30, 0.90))
    dr = poly([(0.30, 0.18), (0.44, 0.24), (0.44, 0.86), (0.30, 0.90)])                                          # the barred door, swung open
    cv.over('#6a7080', inter(dr, union(*[line([(0.30 + 0.035 * i, 0.18 + 0.015 * i), (0.30 + 0.035 * i, 0.90 - 0.01 * i)], mw(0.014, 0.006)) for i in range(5)],
                                       line([(0.30, 0.40), (0.44, 0.42)], mw(0.016, 0.006)), line([(0.30, 0.68), (0.44, 0.66)], mw(0.016, 0.006)))))
    S(cv, rect(0.06, 0.90, 0.94, 0.93), '#2a3040', bv=0.004, sh=0.2)
    person(cv, 0.40, 0.91, 0.48, d=1, pose='hold', coat='#4a5a6a', legs='#2a2e38', head='hair', headc='#2a2a2a', skin=SKINS[2])    # the officer
    person(cv, 0.58, 0.91, 0.50, d=1, pose='walk', coat='#8a7a6a', legs='#3a3a40', head='hair', headc='#4a3a2a', skin=SKINS[1])    # walking out
    thin(cv, line([(0.44, 0.65), (0.56, 0.62)], mw(0.016, 0.007)), '#4a5a6a', sh=0.1)                                # hand on his shoulder
    S(cv, rot(rect(0.33, 0.66, 0.41, 0.72), 15, 0.37, 0.69), '#f4ecd8', bv=0.006, gl=0.3, sh=0.3)                    # the folded court order


@civic_on('#a89a80', '#f8f2e4')
def hz_civic_problem_solving_courts(cv):
    S(cv, rect(0.08, 0.74, 0.92, 0.92), vgrad('#7a4a26', '#3a2210', 0.74, 0.92), bv=0.012, gl=0.5, sh=0.4)          # the court bench
    cr = union(rrect(0.40, 0.14, 0.60, 0.70, 0.03), rrect(0.22, 0.32, 0.78, 0.52, 0.03))                             # the green medical cross
    S(cv, cr, vgrad('#5ac06a', '#1e7a34', 0.14, 0.70), bv=0.025, gl=0.6, sh=0.45)
    gavel(cv, 0.52, 0.52, 0.56, ang=-30, wood='#6a3a1e')


@civic_on('#2e2218', '#8a6a48')
def hz_civic_right_to_counsel(cv):
    scales(cv, 0.5, 0.26, 0.44, col='#a88a48')                                                                     # the scales, faint behind
    cv.over('#2e2218', ell(0.5, 0.26, 0.30, 0.16) * 0.45)
    S(cv, rect(0.06, 0.78, 0.94, 0.92), vgrad('#6a4428', '#3a2414', 0.78, 0.92), bv=0.01, gl=0.5, sh=0.3)          # the courtroom table
    # the open briefcase with papers
    S(cv, poly([(0.14, 0.52), (0.56, 0.52), (0.60, 0.36), (0.18, 0.36)]), vgrad('#8a5a30', '#5a3418', 0.36, 0.52), bv=0.015, gl=0.4, sh=0.4)   # lid
    for i in range(3):
        S(cv, rot(rect(0.22 + 0.05 * i, 0.40 - 0.02 * i, 0.46 + 0.05 * i, 0.60), 4 - 4 * i, 0.34, 0.5), '#f8f2e0', bv=0.006, gl=0.2, sh=0.3)
    S(cv, rect(0.12, 0.52, 0.58, 0.80), vgrad('#a06a38', '#6a4020', 0.52, 0.80), bv=0.015, gl=0.5, sh=0.5)
    D(cv, rect(0.12, 0.54, 0.58, 0.56), '#c8a040')
    D(cv, union(rect(0.20, 0.53, 0.24, 0.58), rect(0.46, 0.53, 0.50, 0.58)), BRASS)
    # the worn cloth cap
    S(cv, union(ell(0.76, 0.70, 0.15, 0.08) * band(-9, 0.72), ell(0.82, 0.73, 0.12, 0.035)), vgrad('#8a8470', '#4a4638', 0.62, 0.76), bv=0.02, gl=0.2, sh=0.45)
    D(cv, rot(rect(0.68, 0.66, 0.73, 0.70), 10, 0.70, 0.68), '#6a6450')
    cv.over('#3a3628', lines([((0.64 + 0.03 * i, 0.64), (0.66 + 0.03 * i, 0.72)) for i in range(5)], mw(0.006, 0.0025)) * 0.4)


# ===================================================================================== PURPOSE
@civic_on('#081030', '#26367a')
def hz_civic_space_race(cv):
    rng = cv.rng
    for _ in range(20):
        cv.add('#ffffff', ell(0.12 + 0.76 * rng.random(), 0.12 + 0.76 * rng.random(), mw(0.006, 0.0025)) * (0.3 + 0.6 * rng.random()))
    cx, cy, r = 0.40, 0.56, 0.25                                                                                   # the large stopwatch
    S(cv, union(rect(cx - 0.035, cy - r - 0.08, cx + 0.035, cy - r), rrect(cx - 0.06, cy - r - 0.10, cx + 0.06, cy - r - 0.06, 0.02)), '#c8ccd4', bv=0.008, gl=0.8, sh=0.4)
    S(cv, ell(cx, cy, r + 0.03), vgrad('#e8ecf2', '#7a8290', cy - r, cy + r), bv=0.02, gl=0.8, sh=0.5)
    S(cv, ell(cx, cy, r), '#f8f8f4', bv=0.01, gl=0.2, sh=0, ol=0.3)
    D(cv, lines([((cx + r * 0.84 * math.cos(math.radians(a)), cy + r * 0.84 * math.sin(math.radians(a))), (cx + r * 0.96 * math.cos(math.radians(a)), cy + r * 0.96 * math.sin(math.radians(a)))) for a in range(0, 360, 30)], mw(0.012, 0.005)), '#2a2a30')
    cv.over('#e84a2a', sub(pie(cx, cy, r * 0.8, 270, 330), ell(cx, cy, r * 0.5)) * 0.5)
    S(cv, line([(cx, cy), (cx + r * 0.8 * math.cos(math.radians(330)), cy + r * 0.8 * math.sin(math.radians(330)))], mw(0.016, 0.006)), '#c82a2a', bv=0.003, sh=0.2)
    S(cv, ell(cx, cy, 0.02), '#2a2a30', bv=0.004, sh=0.1)
    # the white rocket climbing on its flame past the watch
    R_ = (lambda m: rot(m, -12, 0.74, 0.46))
    cv.glow(R_(ell(0.74, 0.80, 0.04, 0.10)), '#ffa040', 0.06, 0.9)
    S(cv, R_(poly([(0.71, 0.70), (0.77, 0.70), (0.80, 0.90), (0.74, 0.84), (0.68, 0.90)])), vgrad('#fff2a0', '#ff6a1a', 0.70, 0.90), bv=0.01, gl=0.5, sh=0, ol=0.2)
    S(cv, R_(union(rect(0.705, 0.30, 0.775, 0.70), ell(0.74, 0.30, 0.035, 0.12) * band(-9, 0.31))), vgrad('#ffffff', '#c8ccd4', 0.18, 0.70), bv=0.016, gl=0.8, sh=0.45)
    S(cv, R_(union(poly([(0.705, 0.58), (0.66, 0.72), (0.705, 0.70)]), poly([(0.775, 0.58), (0.82, 0.72), (0.775, 0.70)]))), '#2a2a30', bv=0.006, gl=0.4, sh=0.3)
    D(cv, R_(rect(0.705, 0.42, 0.775, 0.45)), '#2a2a30')
    # the small satellite with its four antennae
    S(cv, lines([((0.20, 0.20), (0.08 + 0.02 * i, 0.30 + 0.02 * i)) for i in range(4)], mw(0.006, 0.0025)), '#c8ccd4', bv=0.002, sh=0.1, ol=0.2)
    S(cv, ell(0.20, 0.20, 0.04), vgrad('#ffffff', '#8a929e', 0.16, 0.24), bv=0.015, gl=0.9, sh=0.3)


@civic_on('#30363e', '#8a949e')
def hz_civic_developmental_state(cv):
    S(cv, rect(0.12, 0.44, 0.40, 0.84), vgrad('#f4f2ec', '#b8b4aa', 0.44, 0.84), bv=0.012, gl=0.3, sh=0.45)        # the plain ministry
    S(cv, rect(0.10, 0.41, 0.42, 0.45), '#e8e4dc', bv=0.006, gl=0.3, sh=0.3)
    D(cv, union(*[rect(x, y, x + 0.035, y + 0.05) for x in (0.16, 0.24, 0.32) for y in (0.50, 0.60, 0.70)]), '#5a6470')
    for i, x in enumerate((0.48, 0.60, 0.72)):                                                                    # the sawtooth sheds
        S(cv, poly([(x, 0.84), (x, 0.62), (x + 0.12, 0.54), (x + 0.12, 0.84)]), vgrad('#a8acb4', '#5a6068', 0.54, 0.84), bv=0.008, gl=0.3, sh=0.4)
        D(cv, poly([(x + 0.01, 0.62), (x + 0.11, 0.565), (x + 0.11, 0.60), (x + 0.01, 0.65)]), '#cfe4f0')
    for x, h in ((0.54, 0.30), (0.66, 0.26), (0.80, 0.34)):                                                      # chimneys
        S(cv, rect(x - 0.02, h + 0.24, x + 0.02, 0.62), '#8a3a2a', bv=0.006, gl=0.3, sh=0.4)
        D(cv, rect(x - 0.02, h + 0.27, x + 0.02, h + 0.29), '#f4f2ec')
    S(cv, rect(0.08, 0.84, 0.92, 0.88), '#4a4e56', bv=0.004, sh=0.2)
    gear(cv, 0.86, 0.80, 0.14, col='#c8ccd2', teeth=9)
    # the great upward arrow sweeping from the ministry over the chimneys
    arrow(cv, bez((0.26, 0.40), (0.40, 0.16), (0.84, 0.18), 16), mw(0.05, 0.02), '#d8282a', head=2.0, glow='#ff8060')


if __name__ == '__main__':
    run('icons_r14_zw', ICONS, 'r14_zw', procs=4)
