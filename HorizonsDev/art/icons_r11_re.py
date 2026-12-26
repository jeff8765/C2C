"""Round 11 "Grandeur" - thread RE "the Feast": buildings, World Wonders and capstone (staging/RE/art_RE.tsv,
technology icons excluded; the thread has no unit).  Painter r11-art-b4, 2026-11-28.

    python icons_r11_re.py [ids] [--procs 4]                              -> art/out/r11_re/icon, big, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_re.py; Remove-Item Env:PAINT_MODE   -> the wonder / capstone splashes
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_threads_a import hat_m, HATC
from icons_r8_units_a import fig as _fig
from icons_r8_world_b import blade
import kit_people as KP

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


# ===================================================================================== own helpers (thread RE)
def ends():
    return (-0.05, 1.05) if ICON else (XMIN - 0.05, XMAX + 0.05)


MORE_POSES = {
    'point': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.76), (0.32, 0.84)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'swagger': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.07, 0.24), (0.13, 0.0)], l2=[(-0.04, 0.24), (-0.08, 0.0)],
                    a1=[(0.10, 0.62), (0.14, 0.50)], a2=[(-0.10, 0.62), (-0.04, 0.48)]),
    'carry2': dict(h=(0.02, 0.92), n=(0.01, 0.80), p=(0.0, 0.46), l1=[(0.08, 0.25), (0.13, 0.0)], l2=[(-0.04, 0.23), (-0.10, 0.02)],
                   a1=[(0.10, 0.86), (0.10, 0.96)], a2=[(-0.04, 0.86), (-0.02, 0.96)]),
}
HATM_KINDS = ('top', 'boater', 'bowler', 'wig', 'toque', 'basin', 'bonnet', 'long', 'bun', 'coif', 'veil', 'skull')


def figure(cv, cx, base, s, d=1, pose='stand', coat='#7a3a2a', legs=None, robe=None, skin=None, hat='hair', hatc=None, legc2=None):
    """A person (copied from icons_r11_wm.figure): round-8 hats, extra poses, robe = long gown to the feet;
    legc2 = a different colour for the far leg (parti-coloured hose)."""
    J = dict(MORE_POSES.get(pose) or POSES.get(pose)) if isinstance(pose, str) else dict(pose)
    P, T = pz(cx, base, s, d, **J)
    P['_pose'] = pose if isinstance(pose, str) else 'custom'
    P['_wang'] = 82
    skin = SKINS[1] if skin is None else skin
    hx, hy = P['h']
    hr = s * 0.077
    back, top = (hat_m(hx, hy, hr, hat, d) if hat in HATM_KINDS else (None, None))
    hc = HATC.get(hat, '#2a1e16') if hatc is None else hatc
    if robe is not None:
        P.pop('l1', None)
        P.pop('l2', None)

    def before():
        if back is not None:
            S(cv, back, hc, bv=hr * 0.4, gl=0.25, sh=0.1, ol=0.45)
        if robe is not None:
            n_, p_ = P['n'], P['p']
            S(cv, poly([(n_[0] - s * 0.09, n_[1] + s * 0.02), (n_[0] + s * 0.09, n_[1] + s * 0.02), (p_[0] + s * 0.17, base), (p_[0] - s * 0.17, base)]),
              vgrad(lighten(robe, 0.08), darken(robe, 0.2), n_[1], base), bv=s * 0.04, gl=0.2, sh=0.2, ol=0.5)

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


def palm_tree(cv, x, base, h, lean=0.0, col='#4a8a3a', trunk='#7a6248'):
    """A date palm (copied from icons_r11_wm.palm_tree)."""
    top = (x + lean * h, base - h)
    S(cv, taper([(x, base), (x + lean * h * 0.5, base - h * 0.5), top], h * 0.06, h * 0.035), trunk, bv=0.006, sh=0.25)
    for a in (-160, -125, -90, -55, -20, 15, 195):
        ex, ey = top[0] + h * 0.36 * math.cos(math.radians(a)), top[1] + h * 0.36 * math.sin(math.radians(a)) + h * 0.12
        mx, my = top[0] + h * 0.22 * math.cos(math.radians(a)), top[1] + h * 0.22 * math.sin(math.radians(a)) - h * 0.04
        S(cv, blade(bez(top, (mx, my), (ex, ey), 12), h * 0.09, 0.0), col, bv=0.006, gl=0.2, sh=0.25, ol=0.45)


def sphinx(cv, x, base, s, d=1, col='#d8b070'):
    """A crouching sphinx in profile on its plinth: lion body, forepaws out, the head with its striped headcloth."""
    Q = lambda a, b: (x + d * a * s, base - b * s)
    S(cv, poly([Q(-0.55, 0.0), Q(0.55, 0.0), Q(0.55, 0.12), Q(-0.55, 0.12)]), darken(col, 0.1), bv=0.004, sh=0.3)
    body = union(poly([Q(-0.48, 0.12), Q(-0.50, 0.30), Q(-0.36, 0.40), Q(0.10, 0.40), Q(0.22, 0.34), Q(0.50, 0.16), Q(0.52, 0.12)]),
                 ell(*Q(0.20, 0.56), s * 0.11, s * 0.12), poly([Q(0.08, 0.40), Q(0.10, 0.62), Q(0.30, 0.62), Q(0.32, 0.40)]))
    S(cv, body, vgrad(lighten(col, 0.15), darken(col, 0.3), base - s * 0.7, base), bv=s * 0.05, gl=0.2, sh=0.35)
    S(cv, poly([Q(0.10, 0.64), Q(0.04, 0.42), Q(0.12, 0.38), Q(0.14, 0.62)]), darken(col, 0.12), bv=s * 0.02, gl=0.2, sh=0)   # headcloth lappet
    D(cv, ell(*Q(0.27, 0.57), s * 0.015), '#3a2a1a')


def string_lamps(cv, pts, r=0.008, col='#ffd070', sag=0.03):
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        c = bez((x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2 + sag), (x1, y1), 12)
        thin(cv, line(c, mw(0.004, 0.0016)), '#2a2a24', sh=0, ol=0.2)
        for (x, y) in c[1:-1:3]:
            cv.glow(ell(x, y, r), col, r * 3, 0.9)
            cv.over(lighten(col, 0.5), ell(x, y, r * 0.7))


def lantern(cv, x, y, s, col='#e84a2a', lit=True):
    """A round paper lantern."""
    thin(cv, line([(x, y - s * 0.9), (x, y - s * 0.5)], mw(0.006, 0.0025)), '#3a3a3a', sh=0)
    S(cv, ell(x, y, s * 0.4, s * 0.5), vgrad(lighten(col, 0.3), darken(col, 0.2), y - s * 0.5, y + s * 0.5), bv=s * 0.15, gl=0.4, sh=0.2, ol=0.4)
    cv.over(darken(col, 0.3), union(*[arc(x, y, s * 0.4 * t, s * 0.5, 270 - 80, 270 + 80, mw(0.005, 0.002)) for t in (0.4, 0.8)]) * 0.4)
    D(cv, union(rect(x - s * 0.18, y - s * 0.56, x + s * 0.18, y - s * 0.46), rect(x - s * 0.18, y + s * 0.46, x + s * 0.18, y + s * 0.56)), '#2a2a2a')
    if lit:
        cv.glow(ell(x, y, s * 0.3), lighten(col, 0.3), s * 0.8, 0.6)


def mask(cv, cx, cy, s, col='#f4f2ec', gilded=False, mould=False):
    """A Venetian full-face mask (volto) seen from the front."""
    if mould:
        S(cv, ell(cx, cy + s * 0.06, s * 0.36, s * 0.52), '#7a5a3a', bv=s * 0.08, gl=0.3, sh=0.35)
    face = union(ell(cx, cy, s * 0.30, s * 0.42), ell(cx, cy - s * 0.12, s * 0.32, s * 0.30))
    S(cv, face, rgrad(cx - s * 0.1, cy - s * 0.15, s * 0.5, lighten(col, 0.3), darken(col, 0.25)) if not gilded else rgrad(cx - s * 0.1, cy - s * 0.15, s * 0.5, '#fff0a0', '#a8741a'),
      bv=s * 0.1, gl=0.7 if gilded else 0.4, sh=0.35)
    D(cv, union(ell(cx - s * 0.12, cy - s * 0.08, s * 0.07, s * 0.04), ell(cx + s * 0.12, cy - s * 0.08, s * 0.07, s * 0.04)), '#1a1410', depth=-1)
    D(cv, poly([(cx - s * 0.03, cy - s * 0.04), (cx + s * 0.03, cy - s * 0.04), (cx + s * 0.04, cy + s * 0.12), (cx - s * 0.04, cy + s * 0.12)]), lighten(col, 0.1) if not gilded else '#f8d870')
    D(cv, ell(cx, cy + s * 0.22, s * 0.06, s * 0.02), '#7a2a24' if gilded else darken(col, 0.3))
    if gilded:
        cv.over('#c8283a', arc(cx, cy - s * 0.08, s * 0.24, s * 0.12, 200, 340, mw(0.008, 0.003)) * 0.8)
        for k in (-1, 1):
            S(cv, ell(cx + k * s * 0.30, cy - s * 0.30, s * 0.05), '#c8283a', bv=s * 0.02, gl=0.8, sh=0.2)


def hall_floor(cv, top, bottom, col, vp=0.5):
    S(cv, poly([(-0.1, bottom), (1.1, bottom), (vp + 0.3, top), (vp - 0.3, top)]), vgrad(lighten(col, 0.1), darken(col, 0.2), top, bottom), bv=0.004, sh=0)


# ===================================================================================== Ancient: New Year Festivals
@building('ancient', 'desert', tod='noon')
def hz_akitu_house(cv):
    S(cv, poly([(0.38, 1.02), (0.62, 1.02), (0.53, 0.66), (0.47, 0.66)]), vgrad('#c8a878', '#b89060', 0.66, 1.0), bv=0.004, sh=0)   # the processional road
    for x in (0.10, 0.22, 0.78, 0.90):
        palm_tree(cv, x, 0.74 + 0.04 * (x in (0.10, 0.90)), 0.42, lean=0.06 if x > 0.5 else -0.06)
    mud = '#b8875a'
    S(cv, rect(0.26, 0.44, 0.74, 0.68), vgrad(lighten(mud, 0.1), darken(mud, 0.2), 0.44, 0.68), bv=0.008, gl=0.1, sh=0.4)   # the low mud-brick house
    for x in np.arange(0.29, 0.73, 0.06):                                                       # recessed niches of the facade
        D(cv, rect(x, 0.47, x + 0.025, 0.66), darken(mud, 0.2), depth=-1)
    for x in np.arange(0.26, 0.75, 0.04):                                                       # stepped crenellations
        S(cv, rect(x, 0.42, x + 0.025, 0.445), lighten(mud, 0.05), bv=0.003, sh=0.2)
    S(cv, union(rect(0.42, 0.40, 0.58, 0.68)), lighten(mud, 0.08), bv=0.006, sh=0.3)          # the gate tower
    D(cv, union(rect(0.46, 0.52, 0.54, 0.68), ell(0.50, 0.52, 0.04)), '#2a1a10', depth=-1)
    D(cv, rect(0.42, 0.46, 0.58, 0.49), '#2a5aa8')                                              # the band of blue glazed brick
    cv.over('#e8c040', ells([(x, 0.475, 0.006, 0.006) for x in np.arange(0.44, 0.58, 0.025)]) * 0.9)


def _opet_splash(cv):
    # priests in white linen carry the gilded barque shrine on poles; musicians and people with palm fronds follow
    for x in (0.34, 0.42, 0.58, 0.66):
        figure(cv, x, 0.96, 0.15, d=1, pose='carry2', coat='#f4f0e4', robe='#f4f0e4', skin=SKINS[3], hat='skull', hatc=SKINS[3])
    thin(cv, lines([((0.30, 0.83), (0.70, 0.83))], mw(0.01, 0.005)), '#8a6a3a', sh=0.2)
    S(cv, poly([(0.36, 0.81), (0.64, 0.81), (0.68, 0.76), (0.62, 0.78), (0.38, 0.78), (0.32, 0.76)]), '#e8b830', bv=0.006, gl=0.8, sh=0.3)
    S(cv, rect(0.45, 0.71, 0.55, 0.78), '#d8a828', bv=0.004, gl=0.8, sh=0.2)
    for i, x in enumerate(np.arange(-0.22, 0.20, 0.08)):
        figure(cv, x, 0.97, 0.14, d=1, pose='point' if i % 2 else 'walk', coat='#f0e8d8', legs=SKINS[3], skin=SKINS[(i + 2) % 5], hat='hair')
    for x in np.arange(0.84, 1.22, 0.09):
        figure(cv, x, 0.97, 0.14, d=-1, pose='walk', coat='#e8dcc8', legs=SKINS[3], skin=SKINS[3])
        thin(cv, line([(x - 0.03, 0.88), (x - 0.04, 0.80)], 0.004), '#4a8a3a', sh=0)


@wonder('ancient', 'desert', flank='palms', tod='noon', people='none', splash=_opet_splash)
def hz_avenue_of_sphinxes(cv):
    vx, vy = 0.5, 0.50
    S(cv, poly([(0.18, 1.02), (0.82, 1.02), (vx + 0.035, vy + 0.02), (vx - 0.035, vy + 0.02)]), vgrad('#c8a874', '#e0c490', vy, 1.0), bv=0.004, sh=0)   # the avenue
    # the pylon of Luxor temple at the end: two sloping towers and the gate between, flagpole niches
    sand = '#dcb878'
    for k in (-1, 1):
        S(cv, poly([(vx + k * 0.035, vy + 0.03), (vx + k * 0.035, vy - 0.18), (vx + k * 0.18, vy - 0.16), (vx + k * 0.21, vy + 0.03)]), vgrad(lighten(sand, 0.1), darken(sand, 0.2), vy - 0.18, vy), bv=0.006, gl=0.15, sh=0.35)
        D(cv, rect(vx + k * 0.10 - 0.006, vy - 0.15, vx + k * 0.10 + 0.006, vy), darken(sand, 0.25))
    S(cv, rect(vx - 0.04, vy - 0.10, vx + 0.04, vy + 0.03), lighten(sand, 0.05), bv=0.004, sh=0.3)
    D(cv, rect(vx - 0.022, vy - 0.06, vx + 0.022, vy + 0.03), '#3a2a1a', depth=-1)
    S(cv, union(rect(vx + 0.24 - 0.012, vy - 0.20, vx + 0.24 + 0.012, vy + 0.02), poly([(vx + 0.228, vy - 0.20), (vx + 0.24, vy - 0.24), (vx + 0.252, vy - 0.20)])), '#c89a5a', bv=0.003, sh=0.3)   # the obelisk
    # the two rows of crouching sphinxes, near ones big
    for k in (-1, 1):
        for t in (0.10, 0.20, 0.33, 0.50, 0.74, 1.04):
            x = vx + k * (0.05 + 0.40 * t)
            base = vy + 0.03 + 0.44 * t
            sphinx(cv, x, base, 0.06 + 0.26 * t, d=-k, col=sand)


# ===================================================================================== Classical: Civic Festivals
@building('classical', 'country', tod='day', horizon=0.56)
def hz_theoric_fund(cv):
    stone = '#d8d0bc'
    for i, r in enumerate((0.62, 0.54, 0.46, 0.38)):                                              # the theatre's stone tiers behind
        S(cv, sub(ell(0.5, 0.60, r, r * 0.36), ell(0.5, 0.60, r - 0.07, (r - 0.07) * 0.36)) * band(-9, 0.60), vgrad(lighten(stone, 0.05), darken(stone, 0.15), 0.4, 0.6), bv=0.004, gl=0.1, sh=0.2)
    S(cv, rect(-0.05, 0.66, 1.05, 1.05), vgrad('#ece6d8', '#c8c0b0', 0.66, 1.0), bv=0.006, gl=0.2, sh=0.3)    # a marble table top
    # the small bronze box of silver coins, its lid thrown open
    S(cv, poly([(0.10, 0.44), (0.50, 0.44), (0.52, 0.58), (0.08, 0.58)]), vgrad('#d89a4a', '#8a5420', 0.44, 0.58), bv=0.01, gl=0.7, sh=0.35)
    S(cv, rect(0.08, 0.60, 0.52, 0.86), vgrad('#c88a3a', '#6a4018', 0.6, 0.86), bv=0.012, gl=0.7, sh=0.45)
    D(cv, union(rect(0.08, 0.64, 0.52, 0.66), rect(0.08, 0.80, 0.52, 0.82)), '#e8b060')
    S(cv, rect(0.10, 0.58, 0.50, 0.62), '#4a2a10', bv=0.004, sh=0)
    for (x, y) in ((0.16, 0.585), (0.23, 0.575), (0.30, 0.58), (0.37, 0.57), (0.44, 0.585), (0.20, 0.60), (0.27, 0.605), (0.34, 0.60), (0.41, 0.605)):
        S(cv, ell(x, y, 0.032, 0.014), rgrad(x - 0.01, y - 0.005, 0.04, '#ffffff', '#8a909a'), bv=0.005, gl=0.9, sh=0.2, ol=0.6)
    for i, (x, y) in enumerate(((0.58, 0.90), (0.65, 0.93), (0.60, 0.95))):
        S(cv, ell(x, y, 0.034, 0.015), rgrad(x - 0.01, y - 0.005, 0.04, '#ffffff', '#8a909a'), bv=0.005, gl=0.9, sh=0.3, ol=0.6)
    # the stone theatre token: a round lead-grey disc stamped with an owl-like mark (no letter)
    S(cv, ell(0.78, 0.74, 0.13, 0.11), rgrad(0.74, 0.70, 0.16, '#e8e2d4', '#9a9284'), bv=0.03, gl=0.3, sh=0.45)
    D(cv, ring(0.78, 0.74, 0.10, 0.085, mw(0.01, 0.004)), '#8a8274', depth=-1)
    D(cv, union(ell(0.78, 0.75, 0.035, 0.045), ell(0.765, 0.715, 0.012), ell(0.795, 0.715, 0.012)), '#7a7264', depth=-1)


# ===================================================================================== Medieval: Carnival Season
@building('medieval', 'workshop')
def hz_mask_makers_guild(cv):
    S(cv, rect(-0.05, 0.10, 1.05, 0.14), '#5a3a22', bv=0.004, sh=0.3)                          # the drying shelf
    for i, x in enumerate((0.14, 0.38, 0.62, 0.86)):
        mask(cv, x, 0.30, 0.24, col=('#f4f0e6', '#ece6d8', '#f4f0e6', '#e8e0d0')[i], mould=True)
    S(cv, rect(-0.05, 0.66, 1.05, 0.74), '#7a5432', bv=0.008, gl=0.3, sh=0.4)                  # the workbench
    S(cv, rect(-0.05, 0.74, 1.05, 1.05), '#4a3220', bv=0.004, sh=0)
    for (x, c) in ((0.16, '#c8283a'), (0.24, '#2a4a9a'), (0.84, '#e8b830')):                    # paint pots and a brush
        S(cv, union(rect(x - 0.035, 0.60, x + 0.035, 0.68), ell(x, 0.60, 0.035, 0.012)), '#8a8a8a', bv=0.006, gl=0.5, sh=0.3)
        D(cv, ell(x, 0.60, 0.03, 0.01), c)
    thin(cv, line([(0.74, 0.66), (0.80, 0.54)], mw(0.012, 0.005)), '#8a5a2a', sh=0.2)
    mask(cv, 0.50, 0.56, 0.42, gilded=True)                                                    # the finished gilded mask


@building('medieval', 'town', tod='night')
def hz_abbey_of_misrule(cv):
    for x in (0.12, 0.88):                                                                       # torches on the walls
        S(cv, rect(x - 0.012, 0.30, x + 0.012, 0.48), '#5a3a22', bv=0.004, sh=0.2)
        flame(cv, x, 0.25, 0.10)
    cv.add('#ff9a4a', blur(ell(0.5, 0.6, 0.6, 0.5), 0.1) * 0.25)
    # the Abbot of Unreason: a youth in a two-pointed motley hood, a gilt paper crown, a ladle for a sceptre
    P = figure(cv, 0.46, 0.96, 0.78, d=1, pose='hold', coat='#d83a2a', legs='#e8c030', hat='none')
    hx, hy = P['h']
    s = 0.78
    for k, c in ((-1, '#e8c030'), (1, '#d83a2a')):                                               # the hood's two floppy points with bells
        tip = (hx + k * s * 0.20, hy - s * 0.02)
        S(cv, poly([(hx - s * 0.07 * (k < 0) + s * 0.0, hy - s * 0.10), (hx + k * s * 0.02, hy - s * 0.12), tip]), c, bv=0.008, gl=0.3, sh=0.2)
        S(cv, ell(tip[0], tip[1] + 0.01, 0.018), GOLD, bv=0.004, gl=0.8, sh=0.2)
    S(cv, ell(hx, hy - s * 0.02, s * 0.085, s * 0.09) * band(-9, hy - s * 0.0), '#e8c030', bv=0.006, gl=0.3, sh=0)
    cv.over('#d83a2a', ell(hx + s * 0.03, hy - s * 0.03, s * 0.045, s * 0.08) * ell(hx, hy - s * 0.02, s * 0.085, s * 0.09) * band(-9, hy))
    S(cv, poly([(hx - s * 0.08, hy - s * 0.09), (hx - s * 0.08, hy - s * 0.19), (hx - s * 0.04, hy - s * 0.13), (hx, hy - s * 0.21), (hx + s * 0.04, hy - s * 0.13),
                (hx + s * 0.08, hy - s * 0.19), (hx + s * 0.08, hy - s * 0.09)]), '#f2e8c8', bv=0.006, gl=0.4, sh=0.3)       # the paper crown
    ax, ay = P['a1'][1]
    thin(cv, line([(ax, ay + 0.10), (ax + 0.02, ay - 0.30)], mw(0.016, 0.006)), '#9a7044', sh=0.2)   # the ladle sceptre
    S(cv, ell(ax + 0.02, ay - 0.33, 0.05, 0.035), '#8a6a3a', bv=0.01, gl=0.5, sh=0.3)
    D(cv, ell(ax + 0.02, ay - 0.34, 0.035, 0.02), '#4a3420', depth=-1)
    cv.over('#ffffff', union(*[rect(P['n'][0] - 0.06, P['n'][1] + 0.01, P['n'][0] + 0.06, P['n'][1] + 0.04)]) * 0.9)   # white ruff collar


def _calza_scene(cv):
    """Splash: Venice in carnival about 1520 - a decorated barge on the Grand Canal, gondolas, palaces hung with carpets."""
    K.sky(cv, 'day', horizon=0.56, clouds=0.25)
    for i, x in enumerate(np.arange(XMIN - 0.02, XMAX, 0.22)):                                  # the Gothic palaces along the canal
        h = 0.30 + 0.08 * ((i * 3) % 4) / 3
        col = ('#e8c8b0', '#f0dcc8', '#d8a890', '#ecd8b8')[i % 4]
        S(cv, rect(x, 0.58 - h, x + 0.21, 0.60), vgrad(lighten(col, 0.05), darken(col, 0.15), 0.58 - h, 0.6), bv=0.006, sh=0.3)
        for r in range(2):
            y = 0.58 - h + 0.06 + r * 0.12
            D(cv, union(*[union(rect(x + 0.03 + j * 0.05, y, x + 0.05 + j * 0.05, y + 0.07), ell(x + 0.04 + j * 0.05, y, 0.01, 0.014)) for j in range(4)]), '#3a2a2a', depth=-1)
        S(cv, rect(x + 0.04, 0.58 - h + 0.17, x + 0.17, 0.58 - h + 0.25), ('#a8283a', '#2a4a8a', '#c89a2a', '#3a6a3a')[i % 4], bv=0.004, gl=0.3, sh=0.25)   # carpets on balconies
        crowd(cv, x + 0.04, x + 0.17, 0.58 - h + 0.16, 0.03, ['#2a2a2a', '#a8283a', '#e8dcc0'], hats=('hair', 'veil'))
    cv.over(vgrad('#4a8a7a', '#1e4a48', 0.60, 1.0), band(0.60, 1.02))                           # the green canal water
    cv.add('#e8f4f0', lines([((x, y), (x + 0.06, y)) for x, y in zip(np.linspace(XMIN, XMAX, 30), 0.64 + 0.3 * ((np.arange(30) * 7) % 11) / 11)], 0.004) * 0.3)
    S(cv, poly([(0.62, 0.66), (1.20, 0.66), (1.24, 0.60), (1.18, 0.62), (0.66, 0.62)]), '#6a4a2a', bv=0.006, sh=0.3)    # the stage raft
    S(cv, rect(0.70, 0.46, 1.14, 0.62), '#c8a868', bv=0.006, sh=0.3)
    S(cv, poly([(0.68, 0.46), (0.92, 0.38), (1.16, 0.46)]), '#a8283a', bv=0.006, gl=0.3, sh=0.3)
    S(cv, poly([(-0.10, 0.86), (0.60, 0.86), (0.66, 0.78), (0.58, 0.80), (-0.04, 0.80), (-0.12, 0.76)]), vgrad('#c8a030', '#7a5a14', 0.76, 0.86), bv=0.008, gl=0.7, sh=0.35)   # the gilded barge
    S(cv, rect(0.0, 0.74, 0.50, 0.80), '#a8283a', bv=0.004, gl=0.3, sh=0.2)
    for i, x in enumerate(np.arange(0.04, 0.50, 0.075)):                                         # the young men of the company, striped hose
        figure(cv, x, 0.80, 0.20, d=1 if i % 2 else -1, pose='swagger', coat='#a8283a', legs=('#2a7a3a', '#e8b830')[i % 2], hat='bonnet', hatc='#1a1a1a')
    for x in (-0.20, 0.78, 1.12):
        S(cv, poly([(x - 0.10, 0.92), (x + 0.10, 0.92), (x + 0.12, 0.88), (x - 0.12, 0.89)]), '#1a1a1e', bv=0.004, gl=0.4, sh=0.2)
        crowd(cv, x - 0.04, x + 0.04, 0.90, 0.05, ['#e8dcc0', '#2a2a2a'], hats=('veil', 'bonnet'))


@wonder('medieval', 'town', national=True, people='none')
def hz_capstone_feast(cv):
    if not ICON:
        _calza_scene(cv)
        return
    cv.fill(vgrad('#3a6a7a', '#1a3a44', 0.0, 1.0))                                               # a Venetian canal at evening
    cv.over('#e8d0b8', rect(-0.05, 0.08, 1.05, 0.62) * 0.25)
    for x in (0.10, 0.90):
        S(cv, union(rect(x - 0.08, 0.10, x + 0.08, 0.66)), '#d8b8a0', bv=0.006, sh=0.2)
        D(cv, union(rect(x - 0.03, 0.22, x + 0.03, 0.34), ell(x, 0.22, 0.03, 0.03)), '#3a2a2a', depth=-1)
    S(cv, rect(-0.05, 0.86, 1.05, 1.05), '#c8b8a0', bv=0.006, sh=0.2)
    # the nobleman of the Calza: crimson doublet, short cloak, one hose leg striped green and gold with the company's badge
    P0, _ = pz(0.50, 0.94, 0.80, 1, **MORE_POSES['swagger'])
    n_ = P0['n']
    S(cv, poly([(n_[0] - 0.03, n_[1] - 0.005), (n_[0] + 0.03, n_[1] - 0.005), (n_[0] - 0.04, n_[1] + 0.30), (n_[0] - 0.20, n_[1] + 0.27)]), vgrad('#2e5a36', '#14301a', n_[1], n_[1] + 0.3), bv=0.012, gl=0.3, sh=0.3)   # the short cloak, behind
    P = figure(cv, 0.50, 0.94, 0.80, d=1, pose='swagger', coat='#b0202e', legs='#c8283a', hat='bonnet', hatc='#1a1a1a')
    hp, kn, ft = P['p'], P['l1'][0], P['l1'][1]
    leg = union(line([(hp[0] + 0.02, hp[1]), kn], 0.055), line([kn, ft], 0.045))
    S(cv, leg, '#2a8a3a', bv=0.01, gl=0.3, sh=0.2)
    cv.over('#f0c030', lines([((hp[0] - 0.06, y), (hp[0] + 0.14, y + 0.02)) for y in np.arange(hp[1] + 0.02, ft[1] - 0.01, 0.045)], 0.018) * leg)
    S(cv, ell(kn[0] - 0.005, kn[1] - 0.06, 0.03), '#f0c030', bv=0.006, gl=0.8, sh=0.2)        # the embroidered badge
    D(cv, star(kn[0] - 0.005, kn[1] - 0.06, 0.02, 6, 0.5), '#b0202e')
    n_ = P['n']
    D(cv, rect(n_[0] - 0.07, n_[1] + 0.005, n_[0] + 0.05, n_[1] + 0.03), GOLD)                # the gold collar chain


# ===================================================================================== Renaissance: Pleasure Gardens
@building('renaissance', 'meadow', tod='dusk')
def hz_pleasure_ground(cv):
    vx, vy = 0.5, 0.60
    S(cv, poly([(0.22, 1.02), (0.78, 1.02), (vx + 0.04, vy), (vx - 0.04, vy)]), vgrad('#c8b898', '#e0d4b8', vy, 1.0), bv=0.004, sh=0)   # the gravel walk
    S(cv, union(rect(vx - 0.06, vy - 0.10, vx + 0.06, vy + 0.01), ell(vx, vy - 0.10, 0.075, 0.06) * band(-9, vy - 0.098)), '#f4f0e6', bv=0.008, gl=0.4, sh=0.3)   # the little domed bandstand
    D(cv, union(*[rect(x - 0.008, vy - 0.08, x + 0.008, vy) for x in (vx - 0.035, vx, vx + 0.035)]), '#3a3a40', depth=-1)
    cv.glow(rect(vx - 0.05, vy - 0.08, vx + 0.05, vy), '#ffd080', 0.03, 0.5)
    for k in (-1, 1):                                                                             # the rows of trees
        for t in (0.15, 0.35, 0.62, 1.0):
            x = vx + k * (0.10 + 0.34 * t)
            base = vy + 0.40 * t
            h = 0.18 + 0.44 * t
            S(cv, rect(x - h * 0.03, base - h * 0.45, x + h * 0.03, base), '#4a3424', bv=0.003, sh=0.2)
            S(cv, union(ell(x, base - h * 0.72, h * 0.26, h * 0.26), ell(x - k * h * 0.15, base - h * 0.56, h * 0.18, h * 0.15)), vgrad('#3a6a3a', '#1a3a20', base - h, base - h * 0.4), bv=h * 0.05, gl=0.1, sh=0.3)
    for k in (-1, 1):                                                                             # the strings of small oil lamps
        pts = [(vx + k * (0.10 + 0.34 * t), vy + 0.40 * t - (0.18 + 0.44 * t) * 0.55) for t in (0.15, 0.35, 0.62, 1.0)]
        string_lamps(cv, pts, r=0.009, sag=0.04)


def _vaux_splash(cv):
    for x0 in (-0.24, 1.0):                                                                       # the painted supper boxes
        for i in range(3):
            x = x0 + i * 0.08
            S(cv, rect(x, 0.66, x + 0.075, 0.84), '#3a2a20', bv=0.004, sh=0.3)
            cv.over('#ffd890', rect(x + 0.008, 0.69, x + 0.067, 0.80) * 0.8)
            cv.glow(rect(x + 0.008, 0.69, x + 0.067, 0.80), '#ffc860', 0.02, 0.4)
            S(cv, poly([(x - 0.005, 0.66), (x + 0.0375, 0.62), (x + 0.08, 0.66)]), '#6a3a2a', bv=0.004, sh=0.2)
    for (x, y, c) in ((-0.10, 0.12, '#ffd060'), (1.12, 0.10, '#ff7a5a'), (0.92, 0.22, '#9ad8ff')):   # fireworks over the trees
        for a in range(0, 360, 24):
            cv.add(c, line([(x + 0.02 * math.cos(math.radians(a)), y + 0.02 * math.sin(math.radians(a))), (x + 0.07 * math.cos(math.radians(a)), y + 0.07 * math.sin(math.radians(a)))], 0.003) * 0.9)
        cv.glow(ell(x, y, 0.02), c, 0.05, 0.6)
    for i, x in enumerate(np.arange(-0.20, 1.24, 0.10)):
        if 0.12 < x < 0.88:
            continue
        figure(cv, x, 0.98, 0.15, d=1 if i % 2 else -1, pose='walk', coat=('#2a2a3a', '#c8b0d8', '#3a5a3a', '#e8c8b0')[i % 4], robe=('#c8b0d8' if i % 2 else None),
               legs='#e8e0d0', hat=('tricorn', 'bonnet')[i % 2], hatc=('#1e1c1c', '#f0e8d8')[i % 2])


@wonder('renaissance', 'night', flank='trees', people='none', splash=_vaux_splash, ground='#1e2a1e')
def hz_vauxhall_gardens(cv):
    for x in (0.06, 0.94) + ((-0.12, 1.12) if not ICON else ()):                                 # tall dark trees
        S(cv, union(ell(x, 0.30, 0.13, 0.20), ell(x, 0.50, 0.15, 0.18)), vgrad('#2a4a2a', '#0e1a10', 0.1, 0.7), bv=0.03, gl=0.1, sh=0.3)
        S(cv, rect(x - 0.015, 0.60, x + 0.015, 0.86), '#2a1e14', bv=0.003, sh=0.2)
    # the Gothic orchestra: a fanciful open pavilion with pointed arches, pinnacles and an ogee roof, blazing with lamps
    gold = '#f0d890'
    S(cv, rect(0.24, 0.40, 0.76, 0.80), vgrad('#e8dcc0', '#a89070', 0.40, 0.80), bv=0.008, gl=0.2, sh=0.4)
    for x in (0.31, 0.44, 0.56, 0.69):
        arch_m = union(rect(x - 0.045, 0.52, x + 0.045, 0.80), inter(ell(x - 0.02, 0.52, 0.065), ell(x + 0.02, 0.52, 0.065)) * band(-9, 0.522))
        D(cv, arch_m, '#ffc860', depth=-1)
        cv.glow(arch_m, '#ffb040', 0.03, 0.5)
        D(cv, rect(x - 0.04, 0.70, x + 0.04, 0.80), '#2a1a10', depth=-1)
    S(cv, poly(bez((0.22, 0.41), (0.40, 0.36), (0.50, 0.14), 10) + bez((0.50, 0.14), (0.60, 0.36), (0.78, 0.41), 10)), vgrad('#e8dcc0', '#9a8868', 0.14, 0.41), bv=0.01, gl=0.3, sh=0.35)   # the ogee roof
    for x in (0.24, 0.37, 0.50, 0.63, 0.76):
        S(cv, poly([(x - 0.014, 0.42), (x, 0.32 if x != 0.5 else 0.08), (x + 0.014, 0.42)]), '#e8dcc0', bv=0.004, sh=0.2)
    string_lamps(cv, [(0.22, 0.42), (0.36, 0.38), (0.50, 0.30), (0.64, 0.38), (0.78, 0.42)], r=0.009, sag=0.02)
    string_lamps(cv, [(0.06, 0.40), (0.24, 0.48)], r=0.009, sag=0.03)
    string_lamps(cv, [(0.76, 0.48), (0.94, 0.40)], r=0.009, sag=0.03)
    crowd(cv, 0.08, 0.92, 0.90, 0.10, ['#2a2a3a', '#c8b0d8', '#3a5a3a', '#e8c8b0', '#6a2a2a'], hats=('tricorn', 'bonnet', 'tricorn', 'wig'))


# ===================================================================================== Industrial: World Exhibitions
@building('industrial', 'city', tod='day')
def hz_exhibition_hall(cv):
    x0, x1, base, wall_top = 0.02, 0.98, 0.84, 0.62
    S(cv, rect(x0, wall_top, x1, base), vgrad('#d8d0c0', '#9a9488', wall_top, base), bv=0.006, gl=0.15, sh=0.4)
    D(cv, union(*[union(rect(x - 0.025, 0.68, x + 0.025, 0.82), ell(x, 0.68, 0.025)) for x in np.arange(0.08, 0.96, 0.09)]), '#3a4a5a', depth=-1)
    vault = ell(0.5, wall_top + 0.005, 0.50, 0.36) * band(-9, wall_top + 0.006)
    S(cv, vault, vgrad('#d8f0ff', '#6a9ac0', wall_top - 0.36, wall_top), bv=0.02, gl=0.8, sh=0.35)      # the arched glass roof
    cv.over('#3a4048', union(*[line([(0.5 + 0.50 * math.cos(math.radians(a)), wall_top - 0.36 * math.sin(math.radians(a)) * 0.0 + wall_top), (0.5 + 0.50 * math.cos(math.radians(a)), wall_top - 0.36 * math.sin(math.radians(a)))], mw(0.008, 0.003)) for a in range(12, 172, 12)]) * vault * 0.8)
    cv.over('#3a4048', union(*[ring(0.5, wall_top, 0.50 * t, 0.36 * t, mw(0.006, 0.0025)) for t in (0.45, 0.75)]) * vault * 0.8)
    for i, x in enumerate(np.linspace(0.14, 0.86, 7)):                                            # plain pennants along the ridge
        y = wall_top - 0.36 * math.sqrt(max(0.0, 1 - ((x - 0.5) / 0.5) ** 2))
        thin(cv, line([(x, y), (x, y - 0.10)], mw(0.008, 0.003)), '#3a3a40', sh=0.1)
        S(cv, poly([(x, y - 0.10), (x + 0.06, y - 0.08), (x, y - 0.06)]), ('#d8282a', '#f2f2ee', '#2a5ab0')[i % 3], bv=0.004, gl=0.3, sh=0.2)
    S(cv, union(rect(0.42, 0.66, 0.58, 0.84), ell(0.50, 0.66, 0.08, 0.06)), '#e8e0d0', bv=0.006, sh=0.3)    # the entrance portal
    D(cv, union(rect(0.46, 0.70, 0.54, 0.84), ell(0.50, 0.70, 0.04)), '#2a3a4a', depth=-1)


def _reb_splash(cv):
    for i, x in enumerate(np.arange(-0.22, 1.24, 0.08)):
        if 0.10 < x < 0.90:
            continue
        figure(cv, x, 0.98, 0.15, d=1 if x < 0.5 else -1, pose='walk', coat=('#1e1e24', '#6a2a4a', '#2a3a5a', '#d8c8b0')[i % 4], robe=('#6a2a4a' if i % 3 == 1 else None),
               legs='#2a2a30', hat=('top', 'bonnet', 'bowler')[i % 3])
    for x in (-0.10, 1.08):                                                                         # a carriage
        horse(cv, x + 0.06, 0.93, 0.08, d=1, col='#3a2a20', legs='walk')
        S(cv, rrect(x - 0.06, 0.86, x + 0.02, 0.91, 0.01), '#1e1e24', bv=0.004, gl=0.4, sh=0.3)
        wheel(cv, x - 0.03, 0.925, 0.018, col='#2a2a2a', spokes=8)


@wonder('industrial', 'country', flank='trees', tod='day', people='none', splash=_reb_splash, ground='#5a9a4a')
def hz_royal_exhibition_building(cv):
    brick, slate = '#b8603e', '#6a7280'
    a0, a1 = ends()
    S(cv, rect(0.02 if ICON else -0.20, 0.52, 0.98 if ICON else 1.20, 0.76), vgrad(lighten(brick, 0.08), darken(brick, 0.2), 0.52, 0.76), bv=0.006, gl=0.15, sh=0.4)   # the long brick halls
    D(cv, union(*[union(rect(x - 0.014, 0.60, x + 0.014, 0.72), ell(x, 0.60, 0.014)) for x in np.arange(0.06 if ICON else -0.16, 0.96 if ICON else 1.18, 0.05) if abs(x - 0.5) > 0.12]), '#3a2a2a', depth=-1)
    S(cv, poly([(0.02 if ICON else -0.20, 0.53), (0.12, 0.47), (0.88, 0.47), (0.98 if ICON else 1.20, 0.53)]), slate, bv=0.006, gl=0.3, sh=0.3)
    for x in (0.08, 0.92) if ICON else (-0.16, 0.08, 0.92, 1.16):                                  # corner towers
        S(cv, rect(x - 0.035, 0.40, x + 0.035, 0.76), lighten(brick, 0.05), bv=0.006, gl=0.2, sh=0.35)
        S(cv, poly([(x - 0.045, 0.40), (x, 0.31), (x + 0.045, 0.40)]), slate, bv=0.004, gl=0.3, sh=0.25)
        thin(cv, line([(x, 0.31), (x, 0.24)], mw(0.008, 0.003)), '#3a3a40', sh=0.1)
        S(cv, poly([(x, 0.24), (x + 0.05, 0.26), (x, 0.28)]), '#d8282a', bv=0.003, sh=0.1)
    # the central drum and the tall ribbed dome with its lantern
    S(cv, rect(0.36, 0.38, 0.64, 0.56), lighten(brick, 0.04), bv=0.008, gl=0.2, sh=0.35)
    D(cv, union(*[union(rect(x - 0.016, 0.42, x + 0.016, 0.52), ell(x, 0.42, 0.016)) for x in (0.42, 0.50, 0.58)]), '#3a2a2a', depth=-1)
    dome = poly([(0.36, 0.385)] + [(0.50 - 0.14 * math.cos(math.radians(a)), 0.385 - 0.24 * math.sin(math.radians(a)) ** 0.8) for a in range(0, 181, 10)] + [(0.64, 0.385)])
    S(cv, dome, rgrad(0.44, 0.24, 0.26, lighten(slate, 0.35), darken(slate, 0.3)), bv=0.02, gl=0.6, sh=0.35)
    cv.over(darken(slate, 0.4), union(*[line([(0.50 + 0.14 * t, 0.385), (0.50 + 0.02 * t, 0.155)], mw(0.008, 0.003)) for t in (-0.7, -0.35, 0.0, 0.35, 0.7)]) * dome * 0.8)
    S(cv, union(rect(0.48, 0.10, 0.52, 0.16), ell(0.50, 0.10, 0.025, 0.02)), '#e8e0d0', bv=0.004, gl=0.4, sh=0.3)
    thin(cv, line([(0.50, 0.08), (0.50, 0.04)], mw(0.008, 0.003)), GOLD, sh=0)
    S(cv, union(rect(0.42, 0.62, 0.58, 0.76), ell(0.50, 0.62, 0.08, 0.06)), '#e8dcc8', bv=0.006, sh=0.3)    # the portal
    D(cv, union(rect(0.46, 0.66, 0.54, 0.76), ell(0.50, 0.66, 0.04)), '#3a2a2a', depth=-1)
    # the fountain in the Carlton Gardens and the lawns
    S(cv, ell(0.50, 0.90, 0.16, 0.04), '#c8c0b0', bv=0.006, sh=0.3)
    cv.over('#7ac0e8', ell(0.50, 0.895, 0.13, 0.03))
    S(cv, union(rect(0.49, 0.80, 0.51, 0.89), ell(0.50, 0.80, 0.03, 0.012)), '#d8d0c0', bv=0.004, sh=0.2)
    cv.add('#e8f6ff', blur(union(*[line([(0.50, 0.79), (0.50 + k * 0.06, 0.88)], 0.006) for k in (-1, 1)]), 0.006) * 0.7)


# ===================================================================================== Atomic: Mega-Events
@building('atomic', 'interior')
def hz_organising_committee(cv):
    S(cv, poly([(0.0, 0.60), (1.0, 0.60), (1.06, 0.98), (-0.06, 0.98)]), '#e8e8e4', bv=0.008, gl=0.3, sh=0.35)   # the white table
    S(cv, poly([(0.08, 0.62), (0.80, 0.62), (0.88, 0.92), (0.02, 0.92)]), '#c8ccc4', bv=0.006, gl=0.2, sh=0.4)    # the model board
    sx, sy = 0.40, 0.76                                                                            # the stadium: a concrete bowl, an orange track
    S(cv, ell(sx, sy, 0.30, 0.13), vgrad('#f4f4f0', '#9a9a96', sy - 0.13, sy + 0.13), bv=0.025, gl=0.4, sh=0.45)
    cv.over('#8a8a86', union(*[ring(sx, sy, 0.30 * t, 0.13 * t, mw(0.005, 0.002)) for t in (0.86, 0.94)]) * 0.6)
    S(cv, ell(sx, sy + 0.01, 0.21, 0.085), '#e8762a', bv=0.006, gl=0.3, sh=0, depth=-1)
    S(cv, ell(sx, sy + 0.01, 0.15, 0.05), '#6aa04a', bv=0.004, gl=0.2, sh=0)
    for (x, y, w, h) in ((0.74, 0.74, 0.08, 0.05), (0.80, 0.86, 0.10, 0.10)):                       # pavilions and a tower
        S(cv, poly([(x, y - h), (x + w, y - h), (x + w + 0.03, y - h - 0.02), (x + 0.03, y - h - 0.02)]), '#ffffff', bv=0.003, gl=0.3, sh=0.25, ol=0.4)
        S(cv, rect(x, y - h, x + w, y), '#e0e0dc', bv=0.003, sh=0.25, ol=0.4)
    thin(cv, lines([((0.96, -0.02), (0.90, 0.20)), ((0.90, 0.20), (0.70, 0.24))], mw(0.02, 0.008)), '#2a2a2e', sh=0.3)   # the architect's lamp on its arm
    S(cv, ell(0.90, 0.20, 0.022), '#3a3a40', bv=0.006, gl=0.5, sh=0.2)
    shade = poly([(0.62, 0.22), (0.74, 0.22), (0.80, 0.34), (0.56, 0.34)])
    S(cv, shade, vgrad('#ff9a4a', '#c8541a', 0.22, 0.34), bv=0.01, gl=0.6, sh=0.35)
    cv.over('#fff8d8', ell(0.68, 0.34, 0.12, 0.02))
    cv.add('#fff6d8', blur(poly([(0.56, 0.34), (0.80, 0.34), (0.86, 0.92), (0.06, 0.92)]), 0.05) * 0.28)


def _expo_splash(cv):
    for i, x in enumerate(np.arange(-0.22, 1.24, 0.07)):
        if 0.14 < x < 0.86:
            continue
        figure(cv, x, 0.98, 0.14, d=1 if i % 2 else -1, pose='walk', coat=('#f2f2ee', '#e8762a', '#3a7ac8', '#e8c840', '#d84a6a')[i % 5], legs='#2a3a5a', hat='hair')
    S(cv, rect(XMIN - 0.05, 0.50, XMAX + 0.05, 0.52), '#9aa0a8', bv=0.004, gl=0.4, sh=0.3)          # the monorail
    S(cv, rrect(0.92, 0.45, 1.20, 0.50, 0.02), '#f2f2ee', bv=0.006, gl=0.5, sh=0.3)
    D(cv, rect(0.94, 0.46, 1.18, 0.48), '#2a5ab0')
    for x in (-0.18, 1.10):                                                                        # pavilions
        S(cv, ell(x, 0.80, 0.09, 0.12) * band(-9, 0.80), ('#e8e8e4', '#d8a040')[x > 0], bv=0.02, gl=0.4, sh=0.3)


@wonder('atomic', 'city', flank=None, tod='day', people='none', splash=_expo_splash, clouds=0.2)
def hz_tower_of_the_sun(cv):
    a0, a1 = ends()
    # the great space-frame roof of the Festival Plaza, through which the tower rises
    roof = rect(a0, 0.50, a1, 0.58)
    S(cv, roof, '#b8bcc4', bv=0.004, gl=0.3, sh=0.35)
    cv.over('#6a6e78', lines([((x, 0.50), (x + 0.04, 0.58)) for x in np.arange(a0, a1, 0.04)] + [((x + 0.04, 0.50), (x, 0.58)) for x in np.arange(a0, a1, 0.04)], mw(0.006, 0.0025)) * roof * 0.7)
    for x in (0.12, 0.88) + ((-0.15, 1.15) if not ICON else ()):
        S(cv, rect(x - 0.02, 0.58, x + 0.02, 0.92), '#9aa0a8', bv=0.004, sh=0.3)
    D(cv, rect(0.36, 0.50, 0.64, 0.58), '#5a8ac8', depth=-1)                                         # the hole in the roof
    # the white tower: a tall cone widening to its foot, two short upswept arms, the golden face on top, the face on its body
    body = poly([(0.40, 0.18), (0.60, 0.18), (0.66, 0.92), (0.34, 0.92)])
    S(cv, body, hgrad('#ffffff', '#c8c4bc', 0.34, 0.66), bv=0.02, gl=0.4, sh=0.4)
    for k in (-1, 1):
        arm = poly([(0.5 + k * 0.08, 0.40), (0.5 + k * 0.24, 0.34), (0.5 + k * 0.30, 0.24), (0.5 + k * 0.27, 0.22), (0.5 + k * 0.20, 0.30), (0.5 + k * 0.08, 0.32)])
        S(cv, arm, '#f4f2ee', bv=0.012, gl=0.4, sh=0.35)
        cv.over('#d83a2a', poly([(0.5 + k * 0.10, 0.35), (0.5 + k * 0.22, 0.32), (0.5 + k * 0.26, 0.26), (0.5 + k * 0.21, 0.30), (0.5 + k * 0.10, 0.33)]) * arm * 0.9)
    S(cv, ell(0.50, 0.16, 0.11, 0.09), rgrad(0.46, 0.12, 0.14, '#fff0a0', '#b8861a'), bv=0.02, gl=0.9, sh=0.35)      # the Face of the Future, gold
    D(cv, union(ell(0.465, 0.15, 0.018, 0.008), ell(0.535, 0.15, 0.018, 0.008)), '#2a2a2a')
    S(cv, ell(0.50, 0.66, 0.08, 0.07), '#8a8a90', bv=0.012, gl=0.4, sh=0.2)                      # the Face of the Present, grey with red rays
    for a in range(0, 360, 30):
        cv.over('#d83a2a', line([(0.50 + 0.08 * math.cos(math.radians(a)), 0.66 + 0.07 * math.sin(math.radians(a))), (0.50 + 0.12 * math.cos(math.radians(a)), 0.66 + 0.10 * math.sin(math.radians(a)))], mw(0.012, 0.005)) * body)
    D(cv, union(ell(0.475, 0.65, 0.014, 0.006), ell(0.525, 0.65, 0.014, 0.006), ell(0.50, 0.69, 0.02, 0.006)), '#2a2a2a')


# ===================================================================================== Transhuman: Station Festivals (habitat)
@building('transhuman', 'habitat')
def hz_habitat_festival_hall(cv):
    cv.fill(vgrad('#3a2a20', '#1a1410', 0.0, 1.0))
    win = poly(bez((-0.1, 0.30), (0.5, 0.12), (1.1, 0.30), 16) + bez((1.1, 0.42), (0.5, 0.26), (-0.1, 0.42), 16))     # the long curved window
    cv.over(vgrad('#0a1030', '#1a2a5a', 0.1, 0.42), win)
    rng = cv.rng
    for _ in range(40):
        x, y = rng.random() * 1.2 - 0.1, 0.12 + rng.random() * 0.3
        cv.add('#ffffff', ell(x, y, 0.003 + 0.003 * rng.random()) * win)
    S(cv, sub(poly(bez((-0.1, 0.27), (0.5, 0.09), (1.1, 0.27), 16) + bez((1.1, 0.45), (0.5, 0.29), (-0.1, 0.45), 16)), win), '#c8ccd2', bv=0.006, gl=0.5, sh=0.3)
    floor = poly(bez((-0.1, 0.70), (0.5, 0.60), (1.1, 0.70), 16) + [(1.1, 1.05), (-0.1, 1.05)])
    S(cv, floor, vgrad('#c8a878', '#7a5a3a', 0.6, 1.0), bv=0.004, sh=0)
    for i, x in enumerate(np.linspace(0.06, 0.94, 7)):                                            # hanging lanterns
        y = 0.50 - 0.06 * (1 - ((x - 0.5) / 0.5) ** 2)
        lantern(cv, x, y, 0.07, col=('#e84a2a', '#f0b030', '#e86a8a', '#f0b030')[i % 4])
    cv.add('#ffc860', blur(ell(0.5, 0.75, 0.6, 0.2), 0.1) * 0.3)
    crowd(cv, -0.02, 1.02, 0.82, 0.12, ['#e8dcc0', '#3a7ac8', '#c84a4a', '#5a8a5a', '#e8a040', '#8a5ab0'], hats=('hair', 'bun', 'hair', 'long'), n=9)


@building('transhuman', 'habitat')
def hz_midwinter_wardroom(cv):
    cv.fill(vgrad('#6a7078', '#2a2e34', 0.0, 1.0))
    S(cv, sub(ell(0.5, 0.96, 0.70, 0.92), ell(0.5, 0.96, 0.64, 0.86)) * band(-9, 0.96), vgrad('#b8bec6', '#6a7078', 0.04, 0.9), bv=0.01, gl=0.5, sh=0.3)
    for k in (-1, 1):                                                                               # paper garlands overhead
        pts = bez((0.5, 0.10), (0.5 + k * 0.25, 0.30), (0.5 + k * 0.60, 0.26), 12)
        for i, (x, y) in enumerate(pts[1:]):
            S(cv, poly([(x - 0.02, y - 0.015), (x + 0.02, y - 0.015), (x, y + 0.025)]), ('#d83a2a', '#3aa04a', '#e8c030')[i % 3], bv=0.003, gl=0.3, sh=0.2, ol=0.4)
    S(cv, poly([(0.30, 0.50), (0.70, 0.50), (0.98, 0.92), (0.02, 0.92)]), '#f4f2ec', bv=0.01, gl=0.3, sh=0.45)   # the long table in perspective, white cloth
    for t in (0.15, 0.45, 0.80):                                                                     # plates and candles
        y = 0.50 + 0.42 * t
        hw = 0.20 + 0.28 * t
        for k in (-1, 1):
            S(cv, ell(0.5 + k * hw * 0.65, y, 0.03 + 0.04 * t, 0.012 + 0.016 * t), '#ffffff', bv=0.006, gl=0.6, sh=0.2)
            cv.over('#c84a3a', ell(0.5 + k * hw * 0.65, y, 0.016 + 0.02 * t, 0.006 + 0.008 * t) * 0.7)
        h = 0.05 + 0.06 * t
        S(cv, rect(0.5 - 0.008 - 0.006 * t, y - h, 0.5 + 0.008 + 0.006 * t, y), '#f4ecd8', bv=0.003, gl=0.4, sh=0.2)
        cv.glow(ell(0.5, y - h - 0.012, 0.008 + 0.006 * t), '#ffc040', 0.04 + 0.03 * t, 0.9)
        cv.over('#fff0a0', ell(0.5, y - h - 0.012, 0.005 + 0.004 * t, 0.01 + 0.006 * t))
    cv.add('#ffb860', blur(ell(0.5, 0.7, 0.5, 0.3), 0.1) * 0.2)


if __name__ == '__main__':
    run(__name__, ICONS, 'r11_re')
