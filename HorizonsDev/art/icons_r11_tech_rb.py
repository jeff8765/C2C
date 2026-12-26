"""Round 11 "Grandeur" - technology icons of thread RB (the Bazaar). Painter r11-art-t1, 2026-11-28.

    python icons_r11_tech_rb.py [ids] [--procs 4]      -> art/out/r11_tech_rb/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'RB'


def box3(cv, x0, y0, w, h, d, col, top=None, side=None):
    """A box in three-quarter view; (x0, y0) = top-left of the front face."""
    S(cv, rect(x0, y0, x0 + w, y0 + h), col, bv=0.01, gl=0.2, sh=0.4)
    S(cv, poly([(x0, y0), (x0 + d, y0 - d * 0.7), (x0 + w + d, y0 - d * 0.7), (x0 + w, y0)]), top or lighten(col, 0.18), bv=0.008, gl=0.2, sh=0)
    S(cv, poly([(x0 + w, y0), (x0 + w + d, y0 - d * 0.7), (x0 + w + d, y0 + h - d * 0.7), (x0 + w, y0 + h)]), side or darken(col, 0.22), bv=0.008, gl=0.1, sh=0)


def bolt(cv, x, y, r, L, col):
    """A bolt of cloth lying end-on to the viewer, a little of its length showing."""
    S(cv, union(rect(x, y - r, x + L, y + r), ell(x + L, y, r * 0.45, r)), darken(col, 0.15), bv=0.01, gl=0.3, sh=0.3)
    S(cv, ell(x, y, r * 0.45, r), col, bv=0.01, gl=0.4, sh=0.2)
    cv.over(darken(col, 0.4), ring(x, y, r * 0.25, r * 0.55, mw(0.006, 0.0025)) * 0.7)


# ------------------------------------------------------------------------------------------------ the Bazaar (7)
@tech('classical', thread=T)
def hz_tech_market_wardens(cv):
    # the agoranomoi kept the measures honest: a balance and official stamped weights on the market slab
    S(cv, rect(0.06, 0.76, 0.76, 0.86), vgrad('#f2eee4', '#b0a898', 0.76, 0.86), bv=0.01, gl=0.3, sh=0.4)
    bronze = '#c08a3a'
    S(cv, union(rect(0.43, 0.20, 0.47, 0.72), rect(0.34, 0.70, 0.56, 0.76)), vgrad(lighten(bronze, 0.2), darken(bronze, 0.3), 0.2, 0.76), bv=0.01, gl=0.7, sh=0.4)
    S(cv, line([(0.14, 0.24), (0.76, 0.24)], mw(0.026, 0.01)), bronze, bv=0.008, gl=0.8, sh=0.35)
    S(cv, ell(0.45, 0.24, 0.045), '#e0b050', bv=0.012, gl=0.9, sh=0.3)
    D(cv, star(0.45, 0.24, 0.025, 6, 0.5), '#7a5020')
    for x in (0.18, 0.72):
        thin(cv, union(line([(x, 0.25), (x - 0.08, 0.50)], mw(0.007, 0.003)), line([(x, 0.25), (x + 0.08, 0.50)], mw(0.007, 0.003))), '#6a4a24', sh=0)
        S(cv, ell(x, 0.50, 0.11, 0.06) * band(0.49, 9), vgrad(lighten(bronze, 0.25), darken(bronze, 0.3), 0.49, 0.56), bv=0.01, gl=0.8, sh=0.35)
        S(cv, rect(x - 0.11, 0.48, x + 0.11, 0.505), bronze, bv=0.006, gl=0.7, sh=0)
    S(cv, union(rect(0.66, 0.42, 0.78, 0.49), ell(0.72, 0.42, 0.06, 0.018)), '#8a8a90', bv=0.008, gl=0.6, sh=0.2)
    for x, w, h in ((0.14, 0.07, 0.10), (0.26, 0.055, 0.075), (0.60, 0.045, 0.06)):
        S(cv, union(rect(x - w, 0.76 - h, x + w, 0.76), ell(x, 0.76 - h, w, w * 0.3)), vgrad('#9a9aa2', '#4a4a52', 0.76 - h, 0.76), bv=0.01, gl=0.6, sh=0.4)
        D(cv, ell(x, 0.76 - h, w * 0.5, w * 0.15), '#c8a050')


@tech('medieval', thread=T)
def hz_tech_trade_fairs(cv):
    # a booth of the great fairs of Champagne: striped canvas and bolts of cloth for sale
    for x in (0.16, 0.76):
        S(cv, rect(x - 0.015, 0.36, x + 0.015, 0.88), '#6a4424', bv=0.006, gl=0.3, sh=0.3)
    roof = poly([(0.46, 0.10), (0.84, 0.38), (0.08, 0.38)])
    S(cv, roof, '#f0e6cc', bv=0.016, gl=0.3, sh=0.45)
    stripes = union(*[poly([(0.46, 0.10), (0.08 + i * 0.076, 0.38), (0.08 + (i + 0.5) * 0.076, 0.38)]) for i in range(10)])
    cv.over('#b8342a', stripes * roof * 0.95)
    val = union(rect(0.06, 0.37, 0.86, 0.42), *[ell(0.11 + i * 0.08, 0.42, 0.04, 0.025) for i in range(10)])
    S(cv, val, '#b8342a', bv=0.008, gl=0.3, sh=0.3)
    S(cv, ell(0.46, 0.08, 0.02), '#e8c050', bv=0.006, gl=0.8, sh=0.2)
    S(cv, rect(0.10, 0.66, 0.82, 0.74), '#8a5a30', bv=0.01, gl=0.3, sh=0.4)
    for i, c in enumerate(('#2a5ab0', '#3a8a4a', '#c8a030', '#8a2a6a')):
        bolt(cv, 0.18 + i * 0.13, 0.60, 0.05, 0.06, c)
    for i, c in enumerate(('#c8402a', '#e8dcc0', '#2a4a8a')):
        bolt(cv, 0.24 + i * 0.13, 0.51, 0.05, 0.06, c)


@tech('industrial', thread=T)
def hz_tech_department_stores(cv):
    # the department store's promise: ready-made goods, a fixed price on every tag
    cx = 0.40
    S(cv, union(rect(cx - 0.26, 0.50, cx + 0.26, 0.82), ell(cx, 0.82, 0.26, 0.07)), hgrad('#f8eef0', '#c8a8b0', cx - 0.26, cx + 0.26), bv=0.02, gl=0.4, sh=0.45)
    cv.over('#d87090', union(*[rect(cx - 0.26 + i * 0.07, 0.56, cx - 0.23 + i * 0.07, 0.86) for i in range(8)]) * union(rect(cx - 0.26, 0.56, cx + 0.26, 0.82), ell(cx, 0.82, 0.26, 0.07)) * 0.55)
    S(cv, union(rect(cx - 0.28, 0.46, cx + 0.28, 0.56), ell(cx, 0.56, 0.28, 0.06)), '#2a2a3a', bv=0.012, gl=0.5, sh=0.3)
    S(cv, ell(cx, 0.46, 0.28, 0.07), rgrad(cx - 0.05, 0.44, 0.3, '#4a4a5e', '#1e1e2a'), bv=0.012, gl=0.5, sh=0)
    D(cv, rect(cx - 0.28, 0.50, cx + 0.28, 0.52), '#d8b040')
    for k in (-1, 1):
        S(cv, rot(ell(cx + k * 0.08, 0.40, 0.08, 0.04), k * -25, cx + k * 0.08, 0.40), '#d8b040', bv=0.01, gl=0.8, sh=0.3)
    S(cv, ell(cx, 0.42, 0.03), '#e8c050', bv=0.008, gl=0.8, sh=0.2)
    thin(cv, line(bez((cx + 0.02, 0.42), (0.64, 0.40), (0.68, 0.28), 12), mw(0.008, 0.003)), '#c8a040', sh=0.1)
    tag = rot(union(rect(0.62, 0.12, 0.84, 0.28), poly([(0.62, 0.12), (0.58, 0.20), (0.62, 0.28)])), 18, 0.72, 0.20)
    S(cv, tag, vgrad('#fbf8ec', '#e0d8c0', 0.1, 0.3), bv=0.008, gl=0.3, sh=0.4)
    D(cv, ell(0.635, 0.215, 0.012), '#3a3a40')
    cv.over('#8a2a2a', rot(lines([((0.68, 0.17), (0.80, 0.17)), ((0.68, 0.21), (0.78, 0.21))], mw(0.008, 0.003)), 18, 0.72, 0.20) * 0.7)


@tech('industrial', thread=T)
def hz_tech_mail_order(cv):
    # the fat catalogue that brought the city's goods to the farm, and the parcel that followed
    S(cv, rot(rect(0.16, 0.10, 0.62, 0.72), 8, 0.39, 0.41), '#e8e0cc', bv=0.01, gl=0.2, sh=0.45)
    S(cv, rot(rect(0.14, 0.08, 0.58, 0.68), 8, 0.36, 0.38), vgrad('#c83a2a', '#7a1a14', 0.08, 0.68), bv=0.016, gl=0.4, sh=0.2)
    S(cv, rot(rect(0.20, 0.16, 0.52, 0.42), 8, 0.36, 0.29), vgrad('#f4e8c8', '#d8c8a0', 0.16, 0.42), bv=0.008, gl=0.2, sh=0)
    house(cv, 0.36, 0.38, 0.16, 0.12, wall='#e8dcc0', roof='gable', roofc='#5a7aa0', windows='none', door=True)
    S(cv, union(*[ell(x, 0.36, 0.035) for x in (0.24, 0.48)]), '#4a8a3a', bv=0.008, gl=0.3, sh=0.2)
    cv.over('#f0d8a0', rot(lines([((0.20, y), (0.50, y)) for y in (0.50, 0.56)], mw(0.014, 0.006)), 8, 0.36, 0.53) * 0.8)
    x0, y0, w, h, d = 0.46, 0.62, 0.30, 0.20, 0.10
    box3(cv, x0, y0, w, h, d, '#b88a54')
    st = '#5a3a1e'
    D(cv, union(line([(x0 + w * 0.5, y0), (x0 + w * 0.5, y0 + h)], mw(0.01, 0.004)), line([(x0, y0 + h * 0.5), (x0 + w, y0 + h * 0.5)], mw(0.01, 0.004)),
                line([(x0 + w * 0.5, y0), (x0 + w * 0.5 + d, y0 - d * 0.7)], mw(0.01, 0.004)), line([(x0 + w, y0 + h * 0.5), (x0 + w + d, y0 + h * 0.5 - d * 0.7)], mw(0.01, 0.004))), st)
    S(cv, union(ell(x0 + w * 0.5 + d * 0.5 - 0.03, y0 - d * 0.35, 0.03, 0.015), ell(x0 + w * 0.5 + d * 0.5 + 0.03, y0 - d * 0.35, 0.03, 0.015)), st, bv=0.004, gl=0.3, sh=0.1)


@tech('atomic', thread=T)
def hz_tech_consumer_protection(cv):
    # tested and safe: the shield of the standards body over the shopping basket
    S(cv, poly([(0.10, 0.52), (0.62, 0.52), (0.56, 0.86), (0.16, 0.86)]), vgrad('#c8ccd2', '#6a7078', 0.52, 0.86), bv=0.016, gl=0.6, sh=0.45)
    cv.over('#4a4e56', union(lines([((0.10 + 0.065 * i, 0.52), (0.16 + 0.05 * i, 0.86)) for i in range(9)], mw(0.008, 0.003)),
                             lines([((0.12, y), (0.60, y)) for y in (0.62, 0.72, 0.80)], mw(0.008, 0.003))) * poly([(0.10, 0.52), (0.62, 0.52), (0.56, 0.86), (0.16, 0.86)]) * 0.7)
    thin(cv, arc(0.36, 0.52, 0.22, 0.20, 180, 360, mw(0.02, 0.008)), '#4a4e56', sh=0.3)
    S(cv, union(rect(0.16, 0.30, 0.28, 0.52), ell(0.22, 0.30, 0.06, 0.02)), hgrad('#e8ecf0', '#8a9098', 0.16, 0.28), bv=0.01, gl=0.8, sh=0.3)
    D(cv, rect(0.16, 0.36, 0.28, 0.46), '#d84a3a')
    S(cv, union(rect(0.34, 0.30, 0.42, 0.52), rect(0.36, 0.20, 0.40, 0.30)), vgrad('#7ad0a0', '#2a7a4a', 0.2, 0.52), bv=0.01, gl=0.9, sh=0.3)
    S(cv, rrect(0.46, 0.36, 0.58, 0.52, 0.02), '#f4f2ec', bv=0.01, gl=0.5, sh=0.3)
    D(cv, ell(0.52, 0.42, 0.025), '#4a4e56')
    shield(cv, 0.68, 0.38, 0.46, col='#f8f8f4', rim='#2a9a5a')
    cv.over('#1e8a4a', line([(0.58, 0.38), (0.65, 0.46), (0.78, 0.28)], mw(0.034, 0.014)))


@tech('information', thread=T)
def hz_tech_electronic_commerce(cv):
    # the shop window became a screen: the glowing cart, a secure lock and the parcel at the door
    lc = '#5ad8ff'
    cart = union(line([(0.10, 0.18), (0.22, 0.18), (0.32, 0.58), (0.74, 0.58)], mw(0.022, 0.009)),
                 line([(0.24, 0.26), (0.82, 0.26), (0.76, 0.50), (0.30, 0.50)], mw(0.02, 0.008)),
                 lines([((0.26 + 0.11 * i, 0.26), (0.30 + 0.10 * i, 0.50)) for i in range(6)] + [((0.27, 0.38), (0.79, 0.38))], mw(0.012, 0.005)),
                 ring(0.38, 0.68, 0.045, 0.045, mw(0.018, 0.007)), ring(0.68, 0.68, 0.045, 0.045, mw(0.018, 0.007)))
    cv.glow(cart, lc, 0.04, 1.0)
    cv.over('#e0f8ff', cart)
    x, y = 0.20, 0.78
    S(cv, arc(x, y - 0.04, 0.05, 0.06, 180, 360, mw(0.022, 0.009)), '#c8ccd2', bv=0.006, gl=0.8, sh=0.3)
    S(cv, rrect(x - 0.07, y - 0.04, x + 0.07, y + 0.07, 0.015), vgrad('#ffb050', '#c8601a', y - 0.04, y + 0.07), bv=0.01, gl=0.7, sh=0.35)
    D(cv, ell(x, y + 0.01, 0.015), '#3a1a08')
    parcel(cv, 0.58, 0.82, 0.22)


@tech('nanotech', thread=T)
def hz_tech_personal_fabrication(cv):
    # a fabricator on the desk: the printer lays down a gear layer by layer
    S(cv, union(rect(0.22, 0.16, 0.76, 0.22), rect(0.22, 0.16, 0.27, 0.80), rect(0.71, 0.16, 0.76, 0.80), rect(0.20, 0.76, 0.78, 0.84)), vgrad('#4a4a52', '#141418', 0.16, 0.84), bv=0.012, gl=0.6, sh=0.45)
    S(cv, rect(0.30, 0.66, 0.68, 0.70), '#8a9098', bv=0.006, gl=0.7, sh=0.3)
    S(cv, K.gear(0.49, 0.62, 0.11, 10, 0.3) * band(0.56, 0.66), vgrad('#ffb060', '#d8601a', 0.5, 0.66), bv=0.008, gl=0.6, sh=0.3)
    cv.over('#ffd8a0', lines([((0.38, y), (0.60, y)) for y in np.arange(0.575, 0.66, 0.012)], mw(0.004, 0.0015)) * K.gear(0.49, 0.62, 0.11, 10, 0.3) * band(0.56, 0.66) * 0.4)
    S(cv, rect(0.27, 0.30, 0.71, 0.34), '#2a2a30', bv=0.006, gl=0.6, sh=0.3)
    S(cv, rrect(0.42, 0.27, 0.56, 0.44, 0.015), '#3a3e46', bv=0.01, gl=0.7, sh=0.35)
    S(cv, poly([(0.47, 0.44), (0.51, 0.44), (0.49, 0.50)]), '#c8ccd2', bv=0.004, gl=0.8, sh=0.2)
    glowdot(cv, 0.49, 0.52, 0.01, '#ffb060', 0.9)
    S(cv, ell(0.12, 0.40, 0.08, 0.10), '#2a2a30', bv=0.01, gl=0.5, sh=0.4)
    S(cv, ell(0.12, 0.40, 0.065, 0.085), '#e8742a', bv=0.012, gl=0.5, sh=0)
    D(cv, ell(0.12, 0.40, 0.025, 0.03), '#2a2a30')
    thin(cv, line(bez((0.16, 0.34), (0.30, 0.10), (0.48, 0.28), 12), mw(0.008, 0.003)), '#e8742a', sh=0.1)


if __name__ == '__main__':
    run('icons_r11_tech_rb', ICONS, 'r11_tech_rb', procs=4)
