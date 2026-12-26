"""Round 11 "Grandeur" - thread RL "the Tongue": buildings, World Wonders, capstone and units (staging/RL/art_RL.tsv,
technology icons excluded).  Painter r11-art-b4, 2026-11-28.  No readable text anywhere: books, scrolls, slips,
inscriptions and screens carry ruled lines, seal marks or abstract strokes only; no flags (the Esperanto items show
the green star as a badge and a medallion).

    python icons_r11_rl.py [ids] [--procs 4]                              -> art/out/r11_rl/icon, big, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_rl.py; Remove-Item Env:PAINT_MODE   -> the wonder / capstone splashes
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_threads_a import hat_m, HATC
from icons_r8_units_a import fig as _fig
import kit_people as KP
import kit_scenery as KS

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


# ===================================================================================== own helpers (thread RL)
def ends():
    return (-0.05, 1.05) if ICON else (XMIN - 0.05, XMAX + 0.05)


MORE_POSES = {
    'point': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.76), (0.32, 0.84)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'kneel': dict(h=(0.04, 0.72), n=(0.02, 0.60), p=(-0.02, 0.30), l1=[(0.16, 0.30), (0.17, 0.0)], l2=[(-0.04, 0.02), (-0.22, 0.02)],
                  a1=[(0.10, 0.44), (0.22, 0.40)], a2=[(0.06, 0.44), (0.16, 0.40)]),
    'work': dict(h=(0.10, 0.80), n=(0.07, 0.70), p=(-0.02, 0.44), l1=[(0.10, 0.24), (0.14, 0.0)], l2=[(-0.04, 0.23), (-0.08, 0.0)],
                 a1=[(0.16, 0.54), (0.28, 0.46)], a2=[(0.12, 0.54), (0.24, 0.42)]),
    'show': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                 a1=[(0.14, 0.88), (0.20, 1.00)], a2=[(-0.08, 0.88), (-0.10, 1.00)]),
    'gesture': dict(h=(0.02, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                    a1=[(0.14, 0.66), (0.26, 0.72)], a2=[(0.08, 0.60), (0.16, 0.52)]),
    'climb': dict(h=(0.08, 0.90), n=(0.05, 0.79), p=(0.0, 0.46), l1=[(0.14, 0.34), (0.10, 0.14)], l2=[(-0.02, 0.22), (0.02, 0.0)],
                  a1=[(0.16, 0.80), (0.24, 0.92)], a2=[(0.16, 0.64), (0.26, 0.66)]),
}
HATM_KINDS = ('top', 'boater', 'bowler', 'wig', 'toque', 'basin', 'bonnet', 'long', 'bun', 'coif', 'veil', 'skull', 'futou')


def figure(cv, cx, base, s, d=1, pose='stand', coat='#7a3a2a', legs=None, robe=None, skin=None, hat='hair', hatc=None):
    """A person (copied from icons_r11_wm.figure): round-8 hats, extra poses, robe = long gown to the feet."""
    J = dict(MORE_POSES.get(pose) or POSES.get(pose)) if isinstance(pose, str) else dict(pose)
    P, T = pz(cx, base, s, d, **J)
    P['_pose'] = pose if isinstance(pose, str) else 'custom'
    P['_wang'] = 82
    skin = SKINS[1] if skin is None else skin
    hx, hy = P['h']
    hr = s * 0.077
    back, top = (hat_m(hx, hy, hr, hat, d) if hat in HATM_KINDS else (None, None))
    hc = HATC.get(hat, '#2a1e16') if hatc is None else hatc
    seat = isinstance(pose, str) and pose == 'kneel'
    if robe is not None and not seat:
        P.pop('l1', None)
        P.pop('l2', None)

    def before():
        if back is not None:
            S(cv, back, hc, bv=hr * 0.4, gl=0.25, sh=0.1, ol=0.45)
        if robe is not None:
            n_, p_ = P['n'], P['p']
            hem = base if not seat else p_[1] + s * 0.06
            S(cv, poly([(n_[0] - s * 0.09, n_[1] + s * 0.02), (n_[0] + s * 0.09, n_[1] + s * 0.02), (p_[0] + s * 0.16, hem), (p_[0] - s * 0.16, hem)]),
              vgrad(lighten(robe, 0.08), darken(robe, 0.2), n_[1], hem), bv=s * 0.04, gl=0.2, sh=0.2, ol=0.5)

    def mid():
        if hat in HEADGEAR and hat not in ('none',):
            headgear(cv, hat, hx, hy, s, d, hatc)
        elif top is not None:
            KP.put_on(cv, hat, top, hc, hx, hy, hr, d, skin)
    _fig(cv, P, s, coat, legc=legs, skin=skin, feet='#2a2018', mid=mid, before=before)
    return P


def crowd(cv, x0, x1, y, s, coats, hats=('hair',), n=None):
    n = n or max(2, int((x1 - x0) / (s * 0.8)))
    return busts(cv, list(np.linspace(x0, x1, n)), y, s, coats, hats=hats)


def ruled(cv, m, x0, x1, y0, y1, n, col='#5a4a3a', a=0.5, vertical=False, broken=True):
    """Lines standing for writing: ruled strokes, broken into word-like dashes, never letters."""
    segs = []
    for i in range(n):
        t = (i + 0.5) / n
        if vertical:
            x = x0 + (x1 - x0) * t
            y = y0
            while y < y1:
                L = (y1 - y0) * (0.10 + 0.12 * ((i * 7 + int(y * 97)) % 5) / 4)
                segs.append(((x, y), (x, min(y1, y + L))))
                y += L + (y1 - y0) * (0.05 if broken else 0)
        else:
            y = y0 + (y1 - y0) * t
            x = x0
            while x < x1:
                L = (x1 - x0) * (0.10 + 0.14 * ((i * 5 + int(x * 89)) % 5) / 4)
                segs.append(((x, y), (min(x1, x + L), y)))
                x += L + (x1 - x0) * (0.04 if broken else 0)
    cv.over(col, lines(segs, mw(0.007, 0.0028)) * m * a)


def seal(cv, x, y, r, col='#c8282a'):
    """A square vermilion seal impression with abstract geometric marks (no characters)."""
    S(cv, rect(x - r, y - r, x + r, y + r), col, bv=r * 0.15, gl=0.2, sh=0, ol=0.3)
    # art fix pass: the old marks read as a letter (a T on two legs); now a border, a spiral stroke and a dot - no character
    cv.over('#f6e8d8', union(sub(rect(x - r * 0.78, y - r * 0.78, x + r * 0.78, y + r * 0.78), rect(x - r * 0.62, y - r * 0.62, x + r * 0.62, y + r * 0.62)),
                             arc(x, y, r * 0.38, r * 0.38, 200, 470, max(r * 0.14, 0.003)), ell(x + r * 0.05, y + r * 0.02, r * 0.12)) * 0.85)


def thread_book(cv, x0, y0, x1, y1, cover='#24346a', depth=0.03):
    """A thread-bound East Asian book lying flat: soft cover, page block edge, stitches along the right side."""
    S(cv, poly([(x0, y0 + depth), (x1, y0 + depth), (x1 + 0.01, y1 + depth), (x0 - 0.01, y1 + depth)]), '#f2e8d0', bv=0.004, sh=0.35)
    cv.over('#c8b898', lines([((x0, y1 + depth * k / 3), (x1, y1 + depth * k / 3)) for k in (1, 2)], mw(0.004, 0.0016)) * 0.6)
    S(cv, poly([(x0, y0), (x1, y0), (x1 + 0.01, y1), (x0 - 0.01, y1)]), vgrad(lighten(cover, 0.12), darken(cover, 0.2), y0, y1), bv=0.006, gl=0.3, sh=0.2)
    for t in (0.2, 0.4, 0.6, 0.8):
        x = x1 - (x1 - x0) * 0.06
        yy = y0 + (y1 - y0) * t
        D(cv, line([(x - 0.012, yy), (x1 + 0.006, yy)], mw(0.006, 0.0025)), '#f2ece0')


def sperm_whale(cv, cx, cy, L, d=1, col='#5a5e66', calf=False):
    """A sperm whale in profile: the huge blunt box of a head, slim underslung jaw, wrinkled body, low hump and knuckles, broad flukes."""
    Q = lambda a, b: (cx + d * a * L, cy + b * L)
    sm = KP.curve_m
    S(cv, sm([Q(-0.440, -0.022), Q(-0.500, -0.050), Q(-0.575, -0.118), Q(-0.612, -0.128), Q(-0.590, -0.060), Q(-0.556, -0.006), Q(-0.580, 0.040), Q(-0.605, 0.078), Q(-0.560, 0.068), Q(-0.490, 0.022), Q(-0.440, 0.006)], 5),
      darken(col, 0.18), bv=L * 0.012, gl=0.25, sh=0.15, ol=0.4)                                                                    # the flukes
    S(cv, KP.tube([Q(0.205, 0.066), Q(0.320, 0.078), Q(0.452, 0.064)], [L * 0.034, L * 0.024, L * 0.010]), darken(col, 0.10), bv=L * 0.006, gl=0.3, sh=0.1, ol=0.45)   # the lower jaw
    body = sm([Q(0.496, -0.066), Q(0.502, -0.010), Q(0.486, 0.034), Q(0.440, 0.050), Q(0.330, 0.056), Q(0.215, 0.080), Q(0.060, 0.094), Q(-0.110, 0.076), Q(-0.270, 0.038), Q(-0.400, 0.008), Q(-0.475, -0.004), Q(-0.480, -0.018),
               Q(-0.420, -0.028), Q(-0.352, -0.042), Q(-0.325, -0.040), Q(-0.288, -0.053), Q(-0.258, -0.052), Q(-0.222, -0.066), Q(-0.190, -0.066), Q(-0.140, -0.092), Q(-0.105, -0.102), Q(-0.055, -0.092), Q(0.060, -0.096),
               Q(0.220, -0.106), Q(0.380, -0.110), Q(0.462, -0.100)], 5)
    S(cv, body, vgrad(lighten(col, 0.20), darken(col, 0.42), cy - L * 0.11, cy + L * 0.10), bv=L * 0.034, gl=0.25, sh=0.22, ol=0.4)
    u, v = (XN - cx) * d / L, (YN - cy) / L
    wr = KS.samp(KS.tile(1.25, 66, sx=0.45, sy=2.6), u * 0.9 + 0.2, v * 1.3 + 0.12 * u)                                              # the skin: long wrinkles behind the head
    k = body * KS.step(0.20, 0.10, u) * KS.step(-0.46, -0.30, u)
    cv.over('#12161e', k * np.clip(-wr * 0.55 - 0.10, 0, 0.50))
    cv.over(lighten(col, 0.45), k * np.clip(wr * 0.45 - 0.15, 0, 0.34))
    cv.over(lighten(col, 0.35), body * KS.step(-0.035, -0.095, v) * 0.30)                                                            # light from the surface along the back
    if not ICON:
        cau = KS.samp(KS.tile(1.5, 67), XN * 1.5, YN * 2.6)
        cv.add('#bfe8ff', body * np.clip(0.30 - np.abs(cau) * 1.1, 0, 0.3) * KS.step(0.05, -0.08, v) * 0.55)
        if not calf:
            sc = [(Q(0.40, -0.075), Q(0.33, -0.030)), (Q(0.36, -0.060), Q(0.30, -0.050)), (Q(0.45, -0.010), Q(0.39, 0.015)), (Q(0.28, -0.085), Q(0.25, -0.045))]
            cv.over(lighten(col, 0.55), lines(sc, 0.0018) * body * 0.55)                                                             # old scars left by squid
    cv.over('#e8ecee', KP.tube([Q(0.452, 0.052), Q(0.330, 0.060), Q(0.222, 0.066)], [L * 0.004, L * 0.009, L * 0.004]) * 0.65)         # the white lips
    S(cv, sm([Q(0.196, 0.062), Q(0.180, 0.110), Q(0.140, 0.156), Q(0.106, 0.160), Q(0.110, 0.118), Q(0.130, 0.068)], 5), darken(col, 0.22), bv=L * 0.008, gl=0.25, sh=0.2, ol=0.4)      # flipper
    D(cv, ell(*Q(0.212, 0.034), L * 0.0085), '#0c0c10')
    cv.over(lighten(col, 0.4), ring(*Q(0.212, 0.032), L * 0.015, L * 0.011, max(0.0014, L * 0.004)) * 0.45)


def hand_sign(cv, x, y, s, ang, skin, shape='open'):
    """A hand making a sign, seen from above, at angle ang (deg, CCW): open palm, a pointing finger, or a hooked V."""
    m = rot(rrect(x - s * 0.18, y - s * 0.05, x + s * 0.18, y + s * 0.30, s * 0.12), ang, x, y)
    fingers = []
    if shape == 'open':
        fingers = [(i - 1.5) * 0.1 for i in range(4)]
    elif shape == 'point':
        fingers = [-0.08]
    elif shape == 'vee':
        fingers = [-0.10, 0.06]
    for f in fingers:
        fm = rrect(x + f * s - s * 0.045, y - s * 0.38, x + f * s + s * 0.045, y, s * 0.045)
        m = union(m, rot(fm, ang + (12 * f / 0.1 if shape == 'vee' else 0), x, y))
    m = union(m, rot(rot(rrect(x + s * 0.14, y - s * 0.02, x + s * 0.36, y + s * 0.07, s * 0.04), 35, x + s * 0.16, y + s * 0.05), ang, x, y))
    S(cv, m, skin, bv=s * 0.08, gl=0.3, sh=0.35)


# ===================================================================================== Classical: Lexicography
@building('classical', 'interior')
def hz_hall_of_glosses(cv):
    S(cv, poly([(0.30, 0.90), (0.36, 0.56), (0.64, 0.56), (0.70, 0.90)]), '#6a4426', bv=0.01, gl=0.3, sh=0.4)    # the low lectern
    S(cv, rect(0.24, 0.88, 0.76, 0.93), '#5a3820', bv=0.006, sh=0.35)
    sc = poly([(0.06, 0.30), (0.94, 0.30), (0.98, 0.62), (0.02, 0.62)])                         # the open scroll, rolled at both ends
    S(cv, sc, vgrad('#f0e2bc', '#d4c08e', 0.3, 0.62), bv=0.008, gl=0.2, sh=0.4)
    for x in (0.06, 0.94):
        S(cv, rrect(x - 0.05, 0.27, x + 0.05, 0.65, 0.04), vgrad('#e8d8a8', '#a8905a', 0.27, 0.65), bv=0.02, gl=0.4, sh=0.35)
    for col_i, (x0, x1) in enumerate(((0.14, 0.46), (0.54, 0.86))):                              # columns of writing, glosses squeezed between
        ruled(cv, sc, x0, x1, 0.34, 0.58, 6, col='#2a2018', a=0.75)
        ruled(cv, sc, x0 + 0.03, x1 - 0.05, 0.37, 0.61, 6, col='#c8282a', a=0.8)
    cv.add('#fff4d0', blur(ell(0.4, 0.3, 0.4, 0.2), 0.08) * 0.15)


def _shuowen_splash(cv):
    """Splash: a study in Eastern Han Luoyang - the old scholar kneels at a low table of slips and silk, a young man waits."""
    cv.fill(vgrad('#4a3020', '#22160e', 0.0, 1.0))
    for x0 in np.arange(XMIN, XMAX, 0.30):                                                   # shelves of tied slip bundles
        S(cv, rect(x0 + 0.02, 0.06, x0 + 0.28, 0.66), '#3a2414', bv=0.006, sh=0.2)
        for r in range(4):
            for i in range(5):
                y = 0.10 + r * 0.14
                S(cv, rrect(x0 + 0.04 + i * 0.048, y, x0 + 0.08 + i * 0.048, y + 0.10, 0.012), '#c8a860', bv=0.006, gl=0.2, sh=0.2, ol=0.4)
                D(cv, rect(x0 + 0.04 + i * 0.048, y + 0.04, x0 + 0.08 + i * 0.048, y + 0.05), '#7a2a1a')
    cv.over(vgrad('#6a4a2c', '#3a2414', 0.66, 1.0), band(0.66, 1.02))
    S(cv, rect(0.18, 0.76, 0.86, 0.80), '#2a1410', bv=0.006, gl=0.4, sh=0.35)                 # the low lacquered table
    D(cv, rect(0.18, 0.76, 0.86, 0.77), '#a8281e')
    for x in (0.22, 0.82):
        S(cv, rect(x - 0.012, 0.80, x + 0.012, 0.88), '#2a1410', bv=0.003, sh=0.2)
    slips(cv, 0.36, 0.735, 0.20)
    S(cv, rect(0.50, 0.72, 0.66, 0.765), '#f2ecd8', bv=0.003, sh=0.2)                          # a silk sheet: one large abstract seal mark being brushed
    seal(cv, 0.58, 0.742, 0.016, col='#1a1410')
    figure(cv, 0.76, 0.92, 0.36, d=-1, pose='kneel', coat='#1e1a20', robe='#1e1a20', hat='futou', hatc='#141414')
    S(cv, ell(0.24, 0.70, 0.016), '#ffd060', bv=0.003, gl=0.8, sh=0)                            # the lamp
    S(cv, rect(0.235, 0.71, 0.245, 0.76), '#8a6a3a', bv=0.002, sh=0.1)
    cv.glow(ell(0.24, 0.70, 0.014), '#ffc040', 0.12, 0.9)
    P = figure(cv, 1.04, 0.98, 0.40, d=-1, pose='carry', coat='#5a4a3a', robe='#5a4a3a', hat='futou', hatc='#141414')
    hx, hy = P['a1'][1]
    S(cv, rect(hx - 0.06, hy - 0.03, hx + 0.02, hy + 0.03), '#8a1a14', bv=0.006, gl=0.7, sh=0.3)    # the lacquered box


@wonder('classical', 'interior', people='none')
def hz_shuowen_jiezi(cv):
    if not ICON:
        _shuowen_splash(cv)
        return
    cv.fill(rgrad(0.5, 0.40, 0.75, '#6a4a2c', '#24160c'))
    S(cv, rect(-0.05, 0.84, 1.05, 1.05), '#4a2c18', bv=0.006, sh=0.3)
    for i, (y, dx) in enumerate(((0.80, 0.0), (0.72, 0.02), (0.64, -0.015), (0.56, 0.01))):     # the stack of thread-bound volumes
        thread_book(cv, 0.14 + dx, y - 0.05, 0.84 + dx, y, cover=('#24346a', '#2a3a74', '#1e2c5e', '#283870')[i])
    thread_book(cv, 0.12, 0.22, 0.86, 0.50, cover='#2a3c78', depth=0.035)
    S(cv, rect(0.20, 0.25, 0.34, 0.47), '#f2e8d0', bv=0.004, gl=0.2, sh=0.2)                    # the title slip: an abstract seal-style mark, no character
    seal(cv, 0.27, 0.36, 0.05, col='#1a1410')
    seal(cv, 0.66, 0.40, 0.04)


# ===================================================================================== Renaissance: Standard Languages, Sign Languages, Decipherment
@building('renaissance', 'interior')
def hz_language_academy(cv):
    sheet = poly([(0.08, 0.70), (0.92, 0.66), (0.98, 0.94), (0.02, 0.96)])                      # the sheet of written words below
    S(cv, sheet, vgrad('#f4e8c8', '#d8c8a0', 0.66, 0.96), bv=0.006, gl=0.2, sh=0.35)
    ruled(cv, sheet, 0.12, 0.90, 0.72, 0.92, 5, col='#3a2a1a', a=0.7)
    rng = cv.rng
    for _ in range(26):                                                                         # the bran falling away
        x, y = 0.30 + 0.40 * rng.random(), 0.50 + 0.22 * rng.random()
        S(cv, ell(x, y, 0.008, 0.005), '#8a6a3a', bv=0.002, gl=0.2, sh=0.1, ol=0.3)
    # the sieve (the Crusca's frullone emblem): a wooden hoop, the mesh, a heap of golden grain
    S(cv, ell(0.5, 0.40, 0.36, 0.12) * band(0.40, 9), '#8a5a2a', bv=0.01, gl=0.3, sh=0.4)
    S(cv, union(rect(0.14, 0.30, 0.86, 0.42), ell(0.5, 0.42, 0.36, 0.10)), vgrad('#c88a4a', '#7a4a20', 0.3, 0.5), bv=0.012, gl=0.4, sh=0.45)
    S(cv, ell(0.5, 0.30, 0.36, 0.10), '#6a4420', bv=0.008, gl=0.3, sh=0)
    S(cv, ell(0.5, 0.29, 0.31, 0.08) * band(-9, 0.32), '#e8b840', bv=0.01, gl=0.4, sh=0)
    S(cv, ell(0.5, 0.27, 0.22, 0.10) * band(-9, 0.29), vgrad('#ffe080', '#c8902a', 0.17, 0.3), bv=0.02, gl=0.4, sh=0)
    cv.over('#a8781a', ells([(0.30 + 0.40 * ((i * 37) % 23) / 23, 0.20 + 0.10 * ((i * 13) % 11) / 11, 0.008, 0.005) for i in range(30)]) * ell(0.5, 0.27, 0.22, 0.10) * 0.8)


def _hangul_splash(cv):
    """Splash: a Joseon palace courtyard in 1446 - the king on the stone steps, a scholar holds up a large sheet (ruled
    strokes only), townspeople in white gather to look."""
    K.sky(cv, 'day', horizon=0.56, clouds=0.2)
    S(cv, rect(XMIN - 0.05, 0.30, XMAX + 0.05, 0.56), '#c8b8a0', bv=0.006, sh=0.2)
    for x in np.arange(XMIN, XMAX, 0.12):
        S(cv, rect(x + 0.04, 0.34, x + 0.07, 0.56), '#a8281e', bv=0.004, gl=0.3, sh=0.2)
    m = poly(bez((XMIN - 0.1, 0.36), (0.5, 0.30), (XMAX + 0.1, 0.36), 12) + [(XMAX + 0.1, 0.22), (0.5, 0.14), (XMIN - 0.1, 0.22)])
    S(cv, m, vgrad('#4a5a5a', '#2a3434', 0.14, 0.36), bv=0.01, gl=0.3, sh=0.35)                  # the long tiled roof with upturned eaves
    cv.over('#2a7a5a', band(0.33, 0.36) * 0.6)
    for k in (-1, 1):
        S(cv, poly([(0.5 + k * 1.1, 0.36), (0.5 + k * 1.3, 0.22), (0.5 + k * 1.2, 0.36)]), '#3a4a4a', bv=0.006, sh=0.2)
    S(cv, rect(XMIN - 0.05, 0.56, XMAX + 0.05, 1.05), vgrad('#d8d0c0', '#b8b0a0', 0.56, 1.0), bv=0.004, sh=0)
    for i in range(3):                                                                            # the stone steps
        S(cv, rect(0.20 + 0.04 * i, 0.56 + 0.05 * i, 0.80 - 0.04 * i, 0.61 + 0.05 * i), '#c8c0b0', bv=0.004, sh=0.3)
    figure(cv, 0.50, 0.62, 0.30, d=1, pose='stand', coat='#c8202a', robe='#c8202a', hat='futou', hatc='#141414')      # the king in red
    D(cv, ell(0.50, 0.46, 0.022), GOLD)
    P = figure(cv, 0.74, 0.86, 0.30, d=-1, pose='show', coat='#2a4a8a', robe='#2a4a8a', hat='futou', hatc='#141414')     # the scholar with the sheet
    x0, y0 = P['a2'][1]
    x1, y1 = P['a1'][1]
    sh_m = rect(min(x0, x1) - 0.02, min(y0, y1) - 0.12, max(x0, x1) + 0.02, min(y0, y1) + 0.01)
    S(cv, sh_m, '#f6f0e0', bv=0.004, gl=0.2, sh=0.3)
    ruled(cv, sh_m, min(x0, x1), max(x0, x1), min(y0, y1) - 0.11, min(y0, y1), 5, col='#1a1410', a=0.85, vertical=True, broken=True)
    crowd(cv, XMIN + 0.05, 0.12, 0.92, 0.10, ['#f4f2ec', '#ece8de', '#e8e4d8'], hats=('hair', 'bun', 'hair'))
    crowd(cv, 0.92, XMAX - 0.05, 0.92, 0.10, ['#f4f2ec', '#ece8de', '#e8e4d8'], hats=('hair', 'bun', 'hair'))


@wonder('renaissance', 'interior', people='none')
def hz_hunminjeongeum(cv):
    if not ICON:
        _hangul_splash(cv)
        return
    cv.fill(rgrad(0.5, 0.40, 0.75, '#7a2a24', '#2a0e0a'))                                         # a vermilion lacquered table
    S(cv, poly([(0.04, 0.24), (0.50, 0.20), (0.96, 0.24), (0.96, 0.84), (0.50, 0.80), (0.04, 0.84)]), '#4a3a2a', bv=0.012, gl=0.3, sh=0.5)   # the open book
    for k in (-1, 1):
        pg = poly([(0.5, 0.21), (0.5 + k * 0.43, 0.25), (0.5 + k * 0.43, 0.81), (0.5, 0.78)])
        S(cv, pg, vgrad('#f6eedc', '#dccca8', 0.2, 0.8), bv=0.01, gl=0.2, sh=0.2)
        cv.over('#8a2a1a', lines([((0.5 + k * 0.43 * t, 0.25 - 0.04 * (1 - t)), (0.5 + k * 0.43 * t, 0.80 - 0.02 * (1 - t))) for t in np.linspace(0.12, 0.92, 7)], mw(0.006, 0.0025)) * pg * 0.6)   # red column rules
        ruled(cv, pg, 0.5 + min(0, k * 0.40), 0.5 + max(0, k * 0.40), 0.30, 0.74, 6, col='#141010', a=0.9, vertical=True, broken=True)
    seal(cv, 0.80, 0.68, 0.055)
    seal(cv, 0.22, 0.34, 0.04)


@building('renaissance', 'interior')
def hz_deaf_society(cv):
    cv.fill(rgrad(0.5, 0.5, 0.7, '#8a5a3a', '#3a2214'))                                           # the floor seen from above
    S(cv, ell(0.5, 0.52, 0.36), '#7a5030', bv=0.02, gl=0.3, sh=0.5)                               # the round banquet table, white cloth
    S(cv, ell(0.5, 0.52, 0.32), rgrad(0.45, 0.46, 0.4, '#ffffff', '#d8d4cc'), bv=0.03, gl=0.3, sh=0)
    for a in range(0, 360, 60):                                                                    # plates and wine glasses
        x, y = 0.5 + 0.22 * math.cos(math.radians(a + 30)), 0.52 + 0.22 * math.sin(math.radians(a + 30))
        S(cv, ell(x, y, 0.045), '#f8f8f4', bv=0.008, gl=0.6, sh=0.2)
        S(cv, ell(x + 0.05, y - 0.03, 0.014), '#8a1e2a', bv=0.004, gl=0.8, sh=0.2)
    S(cv, ell(0.5, 0.52, 0.06), '#8a1e2a', bv=0.01, gl=0.6, sh=0.3)                               # a wine jug in the middle
    for i, (a, shape) in enumerate(((210, 'open'), (330, 'vee'), (90, 'point'), (150, 'open'), (30, 'point'))):     # hands raised in signs round the table
        x, y = 0.5 + 0.40 * math.cos(math.radians(a)), 0.52 + 0.40 * math.sin(math.radians(a))
        hand_sign(cv, x, y, 0.20, -(a + 90), SKINS[(i * 2) % 5], shape)


@building('renaissance', 'interior')
def hz_epigraphy_institute(cv):
    stone = '#c8a870'
    S(cv, rect(-0.05, 0.10, 1.05, 1.05), vgrad(lighten(stone, 0.05), darken(stone, 0.25), 0.1, 1.0), bv=0.01, gl=0.15, sh=0)   # the carved stone face
    cv.over(darken(stone, 0.4), lines([((x, y), (x + 0.03, y + 0.02)) for y in np.arange(0.16, 0.95, 0.07) for x in np.arange(0.04, 0.96, 0.07)], mw(0.008, 0.003)) * 0.25)
    sheet = poly([(0.16, 0.16), (0.84, 0.18), (0.80, 0.56), (0.64, 0.74), (0.12, 0.70)])           # the paper squeeze being peeled off
    S(cv, sheet, vgrad('#d8d8d4', '#9a9a96', 0.16, 0.74), bv=0.02, gl=0.3, sh=0.5)
    peel = poly([(0.80, 0.56), (0.64, 0.74), (0.86, 0.80), (0.94, 0.62)])
    S(cv, peel, vgrad('#f0f0ec', '#b8b8b4', 0.56, 0.8), bv=0.02, gl=0.5, sh=0.45)
    for r in range(5):                                                                             # the inscription in raised relief: abstract wedge marks
        y = 0.24 + r * 0.09
        for i in range(6):
            x = 0.20 + i * 0.09 + 0.02 * (r % 2)
            k = (r * 5 + i * 3) % 3
            m = [poly([(x, y), (x + 0.045, y + 0.012), (x, y + 0.026)]), union(poly([(x, y), (x + 0.028, y), (x + 0.014, y + 0.014)]), poly([(x + 0.011, y + 0.01), (x + 0.017, y + 0.01), (x + 0.014, y + 0.05)])),
                 union(poly([(x, y), (x + 0.03, y), (x + 0.015, y + 0.03)]), poly([(x + 0.03, y + 0.01), (x + 0.055, y + 0.01), (x + 0.042, y + 0.035)]))][k]
            D(cv, m * sheet, '#eeeeea', bv=0.004, gl=0.4)
    S(cv, rot(union(rect(0.14, 0.82, 0.46, 0.88), rect(0.02, 0.80, 0.16, 0.90)), 10, 0.25, 0.85), '#8a5a2a', bv=0.008, gl=0.4, sh=0.4)   # the stiff brush
    S(cv, rot(rect(-0.02, 0.795, 0.03, 0.905), 10, 0.25, 0.85), '#3a2a1a', bv=0.006, gl=0.2, sh=0.3)


def _oed_scene(cv):
    """Splash: the Scriptorium, a corrugated-iron shed in Oxford about 1890 - walls of pigeonholes stuffed with slips,
    the editor at his high desk, two assistants at the long table under the skylight."""
    cv.fill(vgrad('#8a9098', '#5a6068', 0.0, 0.70))
    cv.over('#6a7078', lines([((x, 0.0), (x, 0.70)) for x in np.arange(XMIN, XMAX, 0.025)], 0.004) * 0.5)   # corrugated iron
    S(cv, rect(0.20, 0.0, 0.80, 0.08), '#e8f0f4', bv=0.004, gl=0.6, sh=0.2)                       # the skylight
    cv.add('#fff8e0', blur(poly([(0.20, 0.08), (0.80, 0.08), (0.95, 0.80), (0.05, 0.80)]), 0.06) * 0.25)
    for x0, x1 in ((XMIN + 0.02, 0.10), (0.90, XMAX - 0.02)):                                    # walls of pigeonholes
        S(cv, rect(x0, 0.12, x1, 0.70), '#6a4428', bv=0.006, sh=0.3)
        for r in range(9):
            for i in range(int((x1 - x0) / 0.045)):
                xx, yy = x0 + 0.01 + i * 0.045, 0.14 + r * 0.062
                D(cv, rect(xx, yy, xx + 0.038, yy + 0.054), '#2a1a0e', depth=-1)
                if (r * 3 + i * 7) % 5:
                    D(cv, rect(xx + 0.004, yy + 0.02, xx + 0.034, yy + 0.054), '#f2e8d0')
    cv.over(vgrad('#7a5a3a', '#4a3020', 0.70, 1.0), band(0.70, 1.02))
    S(cv, rect(0.18, 0.74, 0.72, 0.78), '#6a4428', bv=0.008, gl=0.3, sh=0.4)                     # the long table, slips in heaps
    for x in np.arange(0.22, 0.70, 0.06):
        S(cv, rect(x, 0.72, x + 0.04, 0.745), '#f2e8d0', bv=0.002, sh=0.15, ol=0.3)
    busts(cv, [0.30, 0.56], 0.86, 0.13, ['#2a2a30', '#3a3434'], hats=('hair',))
    S(cv, poly([(0.78, 0.54), (0.92, 0.50), (0.92, 0.56), (0.78, 0.60)]), '#5a3a22', bv=0.006, gl=0.3, sh=0.35)     # the high desk
    S(cv, rect(0.84, 0.58, 0.86, 0.96), '#4a2e18', bv=0.003, sh=0.3)
    P = figure(cv, 0.72, 0.98, 0.48, d=1, pose='work', coat='#141418', robe='#141418', hat='skull', hatc='#0a0a0a')
    hx, hy = P['h']
    S(cv, ell(hx + 0.012, hy + 0.04, 0.035, 0.045) * band(hy + 0.01, 9), '#d8d4cc', bv=0.006, gl=0.2, sh=0)      # the long white beard
    ax, ay = P['a1'][1]
    S(cv, rect(ax - 0.01, ay - 0.04, ax + 0.03, ay + 0.0), '#f2e8d0', bv=0.002, sh=0.2)


@wonder('renaissance', 'interior', national=True, people='none')
def hz_capstone_tongue(cv):
    if not ICON:
        _oed_scene(cv)
        return
    cv.fill(rgrad(0.5, 0.42, 0.75, '#8a1a24', '#2a0408'))
    wreath(cv, 0.5, 0.48, 0.36, leaf='#d8b040', n=8, gap=70, sh=0.35)
    S(cv, poly([(0.18, 0.40), (0.50, 0.34), (0.82, 0.40), (0.82, 0.70), (0.50, 0.64), (0.18, 0.70)]), '#5a1218', bv=0.012, gl=0.3, sh=0.45)   # the open book
    for k in (-1, 1):
        pg = poly([(0.5, 0.35), (0.5 + k * 0.30, 0.40), (0.5 + k * 0.30, 0.67), (0.5, 0.62)])
        S(cv, pg, vgrad('#fbf2dc', '#dccca4', 0.35, 0.67), bv=0.008, gl=0.2, sh=0.2)
        cv.over('#8a7a5a', lines([((0.5 + k * 0.04, 0.42 + 0.04 * i), (0.5 + k * 0.26, 0.45 + 0.04 * i)) for i in range(5)], mw(0.006, 0.0025)) * 0.5)
    quill(cv, 0.52, 0.42, 0.62, col='#fbf6ec', ang=-40, ink=False)


# ===================================================================================== Industrial: Constructed Languages
def green_star(cv, x, y, r, rim=True):
    if rim:
        S(cv, ell(x, y, r), rgrad(x - r * 0.3, y - r * 0.3, r * 1.5, '#ffffff', '#d8dcd4'), bv=r * 0.15, gl=0.6, sh=0.4)
    S(cv, star(x, y, r * 0.78, 5, 0.42), rgrad(x - r * 0.2, y - r * 0.3, r, '#5ad06a', '#147a2a'), bv=r * 0.12, gl=0.7, sh=0.15 if rim else 0.4)


@building('industrial', 'interior')
def hz_esperanto_society(cv):
    S(cv, rect(-0.05, 0.62, 1.05, 1.05), vgrad('#7a5432', '#4a3020', 0.62, 1.0), bv=0.006, sh=0.3)       # the desk
    for i, (x, y, a) in enumerate(((0.32, 0.80, -8), (0.40, 0.74, 6), (0.30, 0.68, -3), (0.44, 0.64, 10))):   # a pile of letters with foreign stamps
        m = rot(rect(x - 0.22, y - 0.10, x + 0.22, y + 0.10), a, x, y)
        S(cv, m, ('#f4ecd8', '#e8f0f4', '#f8f0e0', '#f0e4d0')[i], bv=0.006, gl=0.2, sh=0.35)
        S(cv, rot(rect(x + 0.12, y - 0.08, x + 0.19, y - 0.01), a, x, y), ('#c8282a', '#2a6ab0', '#3a8a3a', '#d8a030')[i], bv=0.003, gl=0.3, sh=0.1)
        cv.over('#6a6a7a', rot(lines([((x - 0.16, y - 0.02 + 0.03 * k), (x + 0.02, y - 0.02 + 0.03 * k)) for k in range(3)], mw(0.006, 0.0025)), a, x, y) * 0.6)
    S(cv, union(rect(0.68, 0.40, 0.84, 0.66), ell(0.76, 0.66, 0.08, 0.02)), '#8a8e96', bv=0.008, gl=0.5, sh=0.35)   # an inkstand
    thin(cv, line([(0.74, 0.40), (0.84, 0.18)], mw(0.012, 0.005)), '#f4f0e4', sh=0.2)
    green_star(cv, 0.68, 0.30, 0.20)                                                               # the green star badge of the movement


def _espmuseum_scene(cv):
    """Splash: a grand Viennese palace hall - glass cases of grammars, typewriters and star badges, a portrait in a gilt frame."""
    cv.fill(vgrad('#f0e6d0', '#c8b898', 0.0, 0.72))
    for x in np.arange(XMIN + 0.05, XMAX, 0.42):                                                   # tall windows
        S(cv, union(rect(x, 0.10, x + 0.16, 0.62), ell(x + 0.08, 0.10, 0.08, 0.06)), vgrad('#e8f4fc', '#a8c8e0', 0.04, 0.62), bv=0.006, gl=0.5, sh=0.2)
        cv.over('#c8b080', lines([((x + 0.08, 0.06), (x + 0.08, 0.62)), ((x, 0.36), (x + 0.16, 0.36))], 0.006) * 0.8)
    S(cv, rect(0.36, 0.10, 0.64, 0.46), GOLD, bv=0.01, gl=0.7, sh=0.35)                            # the portrait: a dark ground and a bust, no likeness
    S(cv, rect(0.39, 0.13, 0.61, 0.43), '#3a3028', bv=0.004, sh=0)
    inside(cv, rect(0.39, 0.13, 0.61, 0.43), lambda c: busts(c, [0.50], 0.36, 0.10, ['#1e1e24'], hats=('hair',)))
    cv.over(vgrad('#a8784a', '#6a4428', 0.72, 1.0), band(0.72, 1.02))                              # parquet
    cv.over('#5a3a20', lines([((x, 0.72), (x + (x - 0.5) * 0.5, 1.0)) for x in np.arange(XMIN, XMAX, 0.08)], 0.004) * band(0.72, 1.0) * 0.5)
    for i, x in enumerate((-0.10, 0.30, 0.70, 1.10)):                                              # glass cases
        S(cv, rect(x - 0.13, 0.70, x + 0.13, 0.86), '#6a4428', bv=0.006, sh=0.35)
        S(cv, rect(x - 0.13, 0.58, x + 0.13, 0.70), '#d8eef4', bv=0.004, gl=0.9, sh=0.2, ol=0.4)
        if i % 2:
            S(cv, rect(x - 0.08, 0.64, x + 0.0, 0.69), '#2a2a2e', bv=0.004, gl=0.5, sh=0.2)        # a typewriter
            for k in range(3):
                D(cv, rect(x - 0.075 + 0.025 * k, 0.665, x - 0.06 + 0.025 * k, 0.675), '#d8d8d8')
            green_star(cv, x + 0.06, 0.65, 0.03)
        else:
            for k in range(3):
                S(cv, rect(x - 0.10 + 0.07 * k, 0.62, x - 0.05 + 0.07 * k, 0.69), ('#2a6a3a', '#8a2a24', '#2a3a6a')[k], bv=0.004, gl=0.3, sh=0.2)
    for i, x in enumerate((0.08, 0.50, 0.92)):
        figure(cv, x, 0.98, 0.30, d=1 if i % 2 else -1, pose='work', coat=('#3a4a5a', '#8a3a3a', '#4a5a3a')[i], legs='#2a2a30', hat='hair')


@wonder('industrial', 'town', flank='town', tod='day', people='crowd')
def hz_esperanto_museum(cv):
    if not ICON:
        _espmuseum_scene(cv)
        return
    cream = '#efe4cc'
    S(cv, rect(-0.05, 0.08, 1.05, 0.90), vgrad(lighten(cream, 0.04), darken(cream, 0.15), 0.08, 0.9), bv=0.008, gl=0.15, sh=0.3)   # the palace front
    cv.over(darken(cream, 0.2), lines([((-0.05, y), (1.05, y)) for y in np.arange(0.56, 0.90, 0.04)], mw(0.006, 0.0025)) * 0.5)
    for x in (0.10, 0.90):
        D(cv, union(rect(x - 0.05, 0.16, x + 0.05, 0.40), poly([(x - 0.07, 0.16), (x, 0.11), (x + 0.07, 0.16)])), '#4a5a6a', depth=-1)
    for x in (0.26, 0.74):                                                                          # the columns of the portal
        S(cv, rect(x - 0.035, 0.40, x + 0.035, 0.90), hgrad(lighten(cream, 0.1), darken(cream, 0.25), x - 0.035, x + 0.035), bv=0.012, gl=0.3, sh=0.35)
        S(cv, rect(x - 0.05, 0.37, x + 0.05, 0.41), lighten(cream, 0.05), bv=0.006, sh=0.2)
    S(cv, rect(0.18, 0.32, 0.82, 0.38), lighten(cream, 0.06), bv=0.008, gl=0.3, sh=0.35)
    S(cv, poly([(0.18, 0.32), (0.50, 0.18), (0.82, 0.32)]), lighten(cream, 0.04), bv=0.008, gl=0.3, sh=0.35)
    D(cv, union(rect(0.36, 0.52, 0.64, 0.90), ell(0.50, 0.52, 0.14, 0.10)), '#3a2a1c', depth=-1)          # the great door
    S(cv, union(rect(0.38, 0.54, 0.49, 0.90), rect(0.51, 0.54, 0.62, 0.90)), '#6a4428', bv=0.006, gl=0.3, sh=0.2)
    S(cv, union(rect(0.10, 0.22, 0.16, 0.25)), GOLD, bv=0.003, sh=0)
    green_star(cv, 0.50, 0.28, 0.07, rim=True)                                                      # the green-star medallion above it


# ===================================================================================== Atomic: Machine Translation
@building('atomic', 'interior')
def hz_translation_bureau(cv):
    S(cv, rect(-0.05, 0.66, 1.05, 1.05), vgrad('#8a8a86', '#5a5a58', 0.66, 1.0), bv=0.006, sh=0.3)       # the grey desk
    S(cv, rrect(0.16, 0.12, 0.74, 0.60, 0.03), vgrad('#d8d4c8', '#a8a498', 0.12, 0.6), bv=0.02, gl=0.4, sh=0.45)   # the terminal
    scr = rrect(0.21, 0.17, 0.69, 0.52, 0.02)
    S(cv, scr, '#0a1a10', bv=0.01, gl=0.6, sh=0, depth=-1)
    ruled(cv, scr, 0.24, 0.43, 0.20, 0.49, 7, col='#5aff7a', a=0.85)                               # two columns side by side
    ruled(cv, scr, 0.47, 0.66, 0.20, 0.49, 7, col='#5aff7a', a=0.85)
    cv.glow(scr, '#3aff6a', 0.03, 0.3)
    S(cv, rect(0.30, 0.60, 0.60, 0.68), '#b8b4a8', bv=0.006, sh=0.3)
    S(cv, rect(0.14, 0.76, 0.66, 0.84), '#d8d4c8', bv=0.006, gl=0.3, sh=0.35)                      # the keyboard
    cv.over('#7a7a74', lines([((0.16, y), (0.64, y)) for y in (0.785, 0.80, 0.815)], mw(0.008, 0.003)) * 0.6)
    for i in range(4):                                                                              # a stack of papers
        S(cv, rect(0.74 - 0.004 * i, 0.60 - 0.02 * i, 0.96 - 0.004 * i, 0.70 - 0.02 * i), '#f6f4ee', bv=0.003, sh=0.2)
    S(cv, arc(0.86, 0.80, 0.08, 0.07, 180, 360, mw(0.02, 0.008)), '#2a2a2e', bv=0.004, gl=0.5, sh=0.3)   # the headphones
    for x in (0.78, 0.94):
        S(cv, ell(x, 0.82, 0.035, 0.045), '#1a1a1e', bv=0.01, gl=0.5, sh=0.3)


@building('atomic', 'sea', tod='day', horizon=0.40, water='#2a6aa8')
def hz_cetacean_listening_station(cv):
    a0, a1 = ends()
    cv.over(vgrad('#1e5a8a', '#06203a', 0.42, 1.0), band(0.44, 1.02))                             # under the surface
    cv.add('#ffffff', blur(band(0.43, 0.45), 0.004) * 0.4)
    for k in range(3):                                                                              # sound arcs spreading from the whale
        cv.add('#bfe8ff', arc(0.32, 0.84, 0.10 + 0.08 * k, 0.07 + 0.06 * k, 220, 330, mw(0.01, 0.004)) * (0.7 - 0.15 * k))
    sperm_whale(cv, 0.26, 0.86, 0.46, d=1, col='#3a4048')
    thin(cv, line([(0.66, 0.44), (0.70, 0.66), (0.66, 0.78)], mw(0.008, 0.003)), '#1a1a1a', sh=0)  # the cable down to the hydrophone
    S(cv, rrect(0.62, 0.77, 0.70, 0.83, 0.02), '#c8ccd2', bv=0.006, gl=0.7, sh=0.2)
    S(cv, union(ell(0.66, 0.38, 0.14, 0.07), poly([(0.58, 0.38), (0.74, 0.38), (0.70, 0.46), (0.62, 0.46)])), vgrad('#ffe040', '#c8a010', 0.31, 0.46), bv=0.02, gl=0.7, sh=0.4)   # the yellow buoy
    S(cv, union(rect(0.645, 0.16, 0.675, 0.32)), '#d8b020', bv=0.006, gl=0.6, sh=0.3)
    thin(cv, line([(0.66, 0.16), (0.66, 0.06)], mw(0.008, 0.003)), '#3a3a3a', sh=0.1)
    S(cv, rect(0.62, 0.20, 0.70, 0.24), '#e8e8e4', bv=0.004, sh=0.2)
    cv.add('#ffffff', arc(0.66, 0.42, 0.18, 0.04, 0, 180, mw(0.008, 0.003)) * 0.5)


def _dominica_splash(cv):
    for x, d in ((-0.16, 1), (0.06, 1), (0.92, -1), (1.14, -1)):                                   # the family resting at the surface, spouts slanting forward
        S(cv, KP.curve_m([(x + d * 0.085, 0.590), (x + d * 0.080, 0.572), (x + d * 0.050, 0.566), (x - d * 0.010, 0.569), (x - d * 0.034, 0.563), (x - d * 0.052, 0.574), (x - d * 0.090, 0.584), (x - d * 0.090, 0.592)], 5), '#3f4650', bv=0.004, gl=0.5, sh=0.1)
        cv.over('#ffffff', blur(ell(x, 0.592, 0.095, 0.003), 0.0015) * 0.8)
        cv.add('#ffffff', blur(line([(x + d * 0.07, 0.58), (x + d * 0.11, 0.50)], 0.012), 0.012) * 0.6)
    S(cv, poly([(0.70, 0.60), (0.86, 0.60), (0.84, 0.62), (0.72, 0.62)]), '#f2f2ee', bv=0.004, sh=0.2)   # the small research boat
    S(cv, rect(0.75, 0.57, 0.80, 0.60), '#e8e8e4', bv=0.003, sh=0.2)
    thin(cv, line([(0.86, 0.60), (0.90, 0.72)], 0.003), '#1a1a1a', sh=0)
    thin(cv, union(arc(1.02, 0.12, 0.04, 0.02, 200, 340, 0.006), arc(1.10, 0.12, 0.04, 0.02, 200, 340, 0.006)), '#1a1a1a', sh=0)   # a frigatebird


@wonder('atomic', 'sea', flank=None, tod='day', people='none', splash=_dominica_splash, horizon=0.58, water='#1aa0c0')
def hz_dominica_sperm_whale_reserve(cv):
    a0, a1 = ends()
    im = poly(KS.crest([(a0, 0.575), (0.02, 0.545), (0.16, 0.470), (0.27, 0.455), (0.39, 0.360), (0.50, 0.330), (0.60, 0.235), (0.685, 0.185), (0.745, 0.195), (0.825, 0.280), (0.915, 0.300), (1.03, 0.405), (1.12, 0.420), (a1, 0.505)][3 if ICON else 0:], 6, rough=0.13) + [(a1, 0.60), (0.27 if ICON else a0, 0.60)])
    KS.woods(cv, im, '#3f8a48', mw(0.032, 0.0145), 6, grow=2.6, y0=0.30, other='#5fa04e', share=0.35)              # the steep island, forest from the shore to the cloud
    KS.rock_face(cv, im, 6, ribs=1.35)
    cv.over('#cfe6ee', im * KS.step(0.40, 0.20, YN) * 0.22)
    for (x, y, r_) in ((0.60, 0.245, 0.055), (0.70, 0.225, 0.065), (0.80, 0.265, 0.050)):                          # the cloud that hangs on the summit
        K.puff(cv, x, y, r_, 4, col='#f8fbfd', drift=(0.030, -0.004), a=0.62)
    cv.over('#f4efdc', blur(band(0.578, 0.590), 0.002) * im * np.clip(0.2 + noise(cv.rng, 40, 1), 0, 1) * 0.8)     # surf on the black sand
    cv.over(vgrad('#1a7ab0', '#062a52', 0.60, 1.0), band(0.60, 1.02))                              # the deep blue below
    for k in range(6):
        x = 0.1 + 0.16 * k
        cv.add('#bff0ff', blur(poly([(x, 0.60), (x + 0.04, 0.60), (x + 0.16, 1.02), (x + 0.08, 1.02)]), 0.02) * 0.12)
    cv.add('#ffffff', blur(band(0.595, 0.61), 0.004) * 0.5)
    sperm_whale(cv, 0.44, 0.76, 0.80, d=1, col='#5a5e66')                                          # mother and calf side by side
    sperm_whale(cv, 0.58, 0.90, 0.40, d=1, col='#7a7e86', calf=True)


# ===================================================================================== Stellar: Colony Dialects (space)
@building('stellar', 'space', stars=60)
def hz_habitat_creole_society(cv):
    K.planet(cv, 0.78, 0.26, 0.07, 'earth')
    frame = sub(rect(-0.1, -0.1, 1.1, 1.1), ell(0.5, 0.52, 0.46, 0.44))                          # the curved window of the habitat
    S(cv, frame, vgrad('#c8ccd2', '#6a7078', 0.0, 1.0), bv=0.02, gl=0.5, sh=0.4)
    cv.add('#9ac8ff', ell(0.5, 0.52, 0.45, 0.43) * 0.06)
    for (x, y, r, c, tail) in ((0.30, 0.38, 0.13, '#f08a2a', 1), (0.60, 0.50, 0.14, '#8a4ad8', -1), (0.36, 0.68, 0.12, '#1ab0a0', 1), (0.70, 0.74, 0.08, '#f0c030', -1)):
        m = union(ell(x, y, r, r * 0.72), poly([(x + tail * r * 0.2, y + r * 0.5), (x + tail * r * 0.7, y + r * 1.0), (x + tail * r * 0.55, y + r * 0.4)]))
        S(cv, m, rgrad(x - r * 0.3, y - r * 0.3, r * 1.6, lighten(c, 0.35), darken(c, 0.2)), bv=r * 0.2, gl=0.6, sh=0.4)
        cv.over(darken(c, 0.4), ells([(x + k * r * 0.35, y, r * 0.08, r * 0.08) for k in (-1, 0, 1)]) * 0.7)   # dots, not words


@building('stellar', 'space', stars=70)
def hz_lingua_franca_school(cv):
    S(cv, rrect(0.12, 0.18, 0.88, 0.80, 0.04), '#2a2e36', bv=0.02, gl=0.5, sh=0.5)                # the classroom tablet
    scr = rrect(0.16, 0.22, 0.84, 0.76, 0.02)
    S(cv, scr, vgrad('#f4f8fc', '#d8e4f0', 0.22, 0.76), bv=0.006, gl=0.3, sh=0, depth=-1)
    # one word in three scripts, abstract: a row of blocks, a wavy brush line, a zigzag of strokes, linked by arrows
    for i in range(4):
        S(cv, rect(0.24 + i * 0.07, 0.29, 0.29 + i * 0.07, 0.35), '#1a3a8a', bv=0.003, gl=0.2, sh=0, ol=0.3)
    cv.over('#0a8a9a', line([(0.22 + 0.27 * t, 0.66 + 0.022 * math.sin(t * 6 * math.pi) * (1 if t < 0.5 else 0.6)) for t in np.linspace(0, 1, 40)], mw(0.016, 0.006)))
    cv.over('#c83a6a', line([(0.56 + 0.05 * i, 0.44 if i % 2 else 0.54) for i in range(6)], mw(0.016, 0.006)))
    for (p0, p1) in (((0.52, 0.34), (0.60, 0.40)), ((0.60, 0.60), (0.52, 0.64)), ((0.36, 0.40), (0.36, 0.58))):
        thin(cv, line([p0, p1], mw(0.012, 0.005)), '#3ac8e8', sh=0)
        ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        S(cv, poly([p1, (p1[0] - 0.03 * math.cos(ang - 0.5), p1[1] - 0.03 * math.sin(ang - 0.5)), (p1[0] - 0.03 * math.cos(ang + 0.5), p1[1] - 0.03 * math.sin(ang + 0.5))]), '#3ac8e8', bv=0.003, sh=0, ol=0.3)
    cv.glow(scr, '#9ae8ff', 0.04, 0.3)


# ===================================================================================== units
@unit('town', 'renaissance', tod='day', ground='#b8a88a')
def hz_dragomans(cv):
    # the European merchant in his tricorne, behind
    figure(cv, 0.76, 0.90, 0.56, d=-1, pose='stand', coat='#2a3a5a', legs='#e8e0d0', hat='tricorn', hatc='#1e1c1c')
    # the dragoman: long dark-red robe, tall fur-trimmed cap, a rolled document, the other hand gesturing as he speaks
    P = figure(cv, 0.40, 0.95, 0.76, d=1, pose='gesture', coat='#8a1e24', robe='#6a141a', hat='none')
    hx, hy = P['h']
    s = 0.76
    S(cv, rect(hx - s * 0.06, hy - s * 0.24, hx + s * 0.06, hy - s * 0.04), '#1a1a1e', bv=0.008, gl=0.3, sh=0)   # the tall kalpak
    S(cv, rrect(hx - s * 0.085, hy - s * 0.09, hx + s * 0.085, hy - s * 0.02, s * 0.03), '#8a6a4a', bv=0.01, gl=0.2, sh=0)   # its fur brim
    S(cv, rect(P['n'][0] - s * 0.10, P['n'][1] + s * 0.02, P['n'][0] + s * 0.10, P['n'][1] + s * 0.06), GOLD, bv=0.004, gl=0.7, sh=0)
    ax, ay = P['a2'][1]
    S(cv, rot(union(rect(ax - 0.06, ay - 0.025, ax + 0.06, ay + 0.025), ell(ax - 0.06, ay, 0.012, 0.025), ell(ax + 0.06, ay, 0.012, 0.025)), 70, ax, ay), '#f2e8cf', bv=0.008, gl=0.3, sh=0.3)   # the rolled document
    D(cv, rot(rect(ax - 0.006, ay - 0.025, ax + 0.006, ay + 0.025), 70, ax, ay), '#c8282a')


@unit('mountain', 'renaissance', tod='day')
def hz_epigraphic_expedition(cv):
    rock = '#c89a5a'
    cliff = rect(0.46, -0.05, 1.05, 1.05)
    S(cv, cliff, hgrad(lighten(rock, 0.1), darken(rock, 0.25), 0.46, 1.05), bv=0.01, gl=0.15, sh=0.45)   # the sheer cliff
    S(cv, rect(0.56, 0.16, 0.98, 0.64), darken(rock, 0.08), bv=0.006, gl=0.1, sh=0, depth=-1)         # the carved panel
    for r in range(6):                                                                                # rows of abstract wedge marks (no script)
        y = 0.20 + r * 0.07
        for i in range(7):
            x = 0.59 + i * 0.055
            k = (r * 3 + i * 5) % 3
            m = [poly([(x, y), (x + 0.035, y + 0.01), (x, y + 0.02)]), poly([(x + 0.01, y), (x + 0.02, y), (x + 0.015, y + 0.04)]), rect(x, y + 0.012, x + 0.03, y + 0.02)][k]
            D(cv, m, darken(rock, 0.4), depth=-1)
    for x in (0.40, 0.50):                                                                            # the rope ladder
        thin(cv, line([(x, -0.05), (x + 0.01, 1.05)], mw(0.01, 0.004)), '#c8b080', sh=0.2)
    thin(cv, lines([((0.40, y), (0.51, y)) for y in np.arange(0.06, 1.0, 0.08)], mw(0.01, 0.004)), '#c8b080', sh=0.2)
    P = figure(cv, 0.36, 0.86, 0.62, d=1, pose='climb', coat='#b8a070', legs='#8a7a5a', hat='topi', hatc='#ece0c4')
    ax, ay = P['a2'][1]
    S(cv, rect(ax, ay - 0.10, ax + 0.14, ay + 0.06), '#f6f4ee', bv=0.006, gl=0.3, sh=0.3)            # the paper pressed onto the stone


if __name__ == '__main__':
    run(__name__, ICONS, 'r11_rl')
