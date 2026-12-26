"""Round 11 "Grandeur" - technology icons of thread LE (the Ledger), painter r11-art-t2.

    python icons_r11_tech_le.py [ids] [--procs 4]      -> art/out/r11_tech_le/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'LE'


def coin_stack(cv, cx, base, r, n, col):
    for i in range(n):
        y = base - i * r * 0.32
        S(cv, union(ell(cx, y, r, r * 0.32), rect(cx - r, y - r * 0.16, cx + r, y)), vgrad(lighten(col, 0.3), darken(col, 0.3), y - r * 0.3, y + r * 0.3), bv=0.006, gl=0.8, sh=0.3 if i == 0 else 0.1)
    S(cv, ell(cx, base - (n - 1) * r * 0.32 - r * 0.16, r, r * 0.32), lighten(col, 0.2), bv=0.006, gl=0.9, sh=0)


def pawn(cv, cx, base, s, col):
    m = union(ell(cx, base - s * 0.86, s * 0.14), poly([(cx - s * 0.1, base - s * 0.74), (cx + s * 0.1, base - s * 0.74), (cx + s * 0.2, base - s * 0.12), (cx - s * 0.2, base - s * 0.12)]),
              ell(cx, base - s * 0.72, s * 0.17, s * 0.05), rrect(cx - s * 0.30, base - s * 0.14, cx + s * 0.30, base, s * 0.05))
    S(cv, m, rgrad(cx - s * 0.1, base - s * 0.7, s * 0.9, lighten(col, 0.45), darken(col, 0.3)), bv=0.025, gl=0.8, sh=0.45)


# ------------------------------------------------------------------------------------------------ medieval
@tech('medieval', thread=T)
def hz_tech_price_theory(cv):
    # the just price weighed: silver coin in one pan, a sheaf of wheat in the other
    cx = 0.5
    S(cv, union(rect(cx - 0.02, 0.22, cx + 0.02, 0.80), poly([(cx - 0.16, 0.86), (cx + 0.16, 0.86), (cx + 0.06, 0.78), (cx - 0.06, 0.78)])), vgrad('#f0d070', '#8a5a18', 0.2, 0.86), bv=0.01, gl=0.8, sh=0.45)
    S(cv, rot(rect(cx - 0.36, 0.22, cx + 0.36, 0.25), 6, cx, 0.235), '#d8a840', bv=0.008, gl=0.8, sh=0.4)
    S(cv, union(ell(cx, 0.21, 0.035), poly([(cx - 0.015, 0.18), (cx + 0.015, 0.18), (cx, 0.10)])), '#e8c050', bv=0.008, gl=0.8, sh=0.3)
    for k, y in ((-1, 0.27), (1, 0.19)):
        x = cx + k * 0.34
        cv.over('#6a5020', lines([((x, y), (x - 0.12, y + 0.30)), ((x, y), (x + 0.12, y + 0.30))], mw(0.007, 0.003)) * 0.9)
        S(cv, ell(x, y + 0.31, 0.14, 0.04) * band(y + 0.30, 9), '#c8963a', bv=0.01, gl=0.7, sh=0.4)
        S(cv, union(ell(x, y + 0.30, 0.14, 0.035), ell(x, y + 0.33, 0.12, 0.03)), '#d8a840', bv=0.01, gl=0.8, sh=0.4)
    coin_stack(cv, cx - 0.36, 0.55, 0.06, 4, '#c8ccd4')
    coin_stack(cv, cx - 0.28, 0.56, 0.05, 2, '#c8ccd4')
    sheaf(cv, cx + 0.34, 0.33, 0.30, col='#e6b84a')


# ------------------------------------------------------------------------------------------------ renaissance
@tech('renaissance', thread=T)
def hz_tech_political_arithmetic(cv):
    # counting a nation: an open ledger of figures, a small plan of fields, the surveyor's chain across it
    S(cv, poly([(0.06, 0.22), (0.50, 0.26), (0.94, 0.22), (0.94, 0.76), (0.50, 0.80), (0.06, 0.76)]), '#6a3a1a', bv=0.012, gl=0.3, sh=0.45)
    for k in (-1, 1):
        pg = poly([(0.5, 0.26), (0.5 + k * 0.42, 0.20), (0.5 + k * 0.42, 0.72), (0.5, 0.78)])
        S(cv, pg, vgrad('#f8f0dc', '#e0d0a8', 0.2, 0.78), bv=0.01, gl=0.2, sh=0)
    rows = []
    for i in range(8):                                                            # columns of figures (ruled marks, not letters)
        y = 0.30 + i * 0.055
        for x0, x1 in ((0.12, 0.24), (0.27, 0.36), (0.39, 0.46)):
            rows.append(((x0, y - (0.5 - x0) * 0.012), (x1 - (0.02 if (i + int(x0 * 10)) % 3 == 0 else 0), y - (0.5 - x1) * 0.012)))
    cv.over('#3a2a1a', lines(rows, mw(0.008, 0.003)) * 0.75)
    cv.over('#a83a2a', lines([((0.255, 0.26), (0.255, 0.74)), ((0.375, 0.26), (0.375, 0.76))], mw(0.005, 0.002)) * 0.6)
    fields = [poly([(0.56, 0.30), (0.70, 0.29), (0.72, 0.42), (0.57, 0.44)]), poly([(0.72, 0.29), (0.88, 0.27), (0.86, 0.40), (0.72, 0.42)]),
              poly([(0.57, 0.46), (0.72, 0.44), (0.74, 0.60), (0.58, 0.62)]), poly([(0.74, 0.44), (0.86, 0.42), (0.88, 0.58), (0.74, 0.60)])]
    for i, f in enumerate(fields):
        cv.over(('#c8d8a0', '#e8d8a0', '#b8c890', '#d8c890')[i], f * 0.8)
    cv.over('#5a3a1a', lines([((0.56, 0.30), (0.88, 0.27)), ((0.57, 0.44), (0.86, 0.42)), ((0.58, 0.62), (0.88, 0.58)), ((0.70, 0.29), (0.74, 0.60)),
                              ((0.56, 0.30), (0.58, 0.62)), ((0.88, 0.27), (0.88, 0.58))], mw(0.007, 0.003)) * 0.8)
    links = []
    for i in range(14):                                                           # the surveyor's chain
        t = i / 13
        x, y = 0.10 + 0.78 * t, 0.84 - 0.10 * math.sin(t * math.pi) + 0.02 * math.sin(t * 9)
        links.append(rot(ring(x, y, 0.024, 0.012, mw(0.01, 0.004)), 15 if i % 2 else -15, x, y))
    S(cv, union(*links), '#5a5e66', bv=0.004, gl=0.8, sh=0.35)
    for x, y in ((0.10, 0.84), (0.88, 0.84)):
        S(cv, ring(x, y, 0.03, 0.03, mw(0.014, 0.006)), BRASS, bv=0.004, gl=0.8, sh=0.3)


# ------------------------------------------------------------------------------------------------ industrial
@tech('industrial', thread=T)
def hz_tech_marginalism(cv):
    # the value of the last unit: a falling curve on squared paper, the steps beneath it growing ever smaller
    S(cv, rot(rect(0.12, 0.12, 0.88, 0.88), -3, 0.5, 0.5), '#f6f8f2', bv=0.008, gl=0.2, sh=0.45)
    sq = rot(rect(0.14, 0.14, 0.86, 0.86), -3, 0.5, 0.5)
    cv.over('#8ac8a0', lines([((x, 0.1), (x, 0.9)) for x in np.arange(0.16, 0.86, 0.05)] + [((0.1, y), (0.9, y)) for y in np.arange(0.16, 0.86, 0.05)], mw(0.004, 0.0015)) * sq * 0.6)
    cv.over('#2a2a2a', lines([((0.20, 0.18), (0.20, 0.80), (0.82, 0.80))], mw(0.012, 0.005)))
    f = lambda x: 0.22 + 0.50 * (1 - math.exp(-(x - 0.20) * 4.2))                      # noqa: E731
    xs = [0.20 + 0.075 * i for i in range(9)]
    steps = []
    for x0, x1 in zip(xs, xs[1:]):
        steps += [rect(x0 + 0.004, f(x1), x1 - 0.004, 0.80)]
    cv.over('#5ab070', union(*steps) * 0.55)
    cv.over('#2a7a4a', lines([((x0, f(x1)), (x1, f(x1))) for x0, x1 in zip(xs, xs[1:])] + [((x1, f(x1)), (x1, 0.80)) for x1 in xs[1:]], mw(0.006, 0.0025)) * 0.8)
    cv.over('#141414', line([(x, f(x)) for x in np.linspace(0.20, 0.82, 40)], mw(0.016, 0.006)))
    for x1 in xs[1:4]:
        S(cv, ell(x1, f(x1), 0.016), '#d83a2a', bv=0.004, gl=0.6, sh=0.2)


# ------------------------------------------------------------------------------------------------ atomic
@tech('atomic', thread=T)
def hz_tech_national_accounts(cv):
    # the national accounts: a government report with the pie of output and its rising columns on the cover
    S(cv, rect(0.18, 0.12, 0.84, 0.86), '#e8e4d8', bv=0.008, gl=0.2, sh=0.4)
    S(cv, rect(0.14, 0.10, 0.80, 0.84), vgrad('#2a3a6a', '#141e3a', 0.1, 0.84), bv=0.015, gl=0.4, sh=0.45)
    D(cv, rect(0.14, 0.10, 0.19, 0.84), '#0e1428')
    cx, cy, r = 0.36, 0.34, 0.13
    S(cv, ell(cx, cy, r), '#f2f0ea', bv=0.012, gl=0.5, sh=0.3)
    S(cv, pie(cx, cy, r, -90, 40), '#d8302a', bv=0.012, gl=0.5, sh=0)
    S(cv, pie(cx, cy, r, 40, 140), '#7a9ad8', bv=0.012, gl=0.5, sh=0)
    for i, h in enumerate((0.10, 0.16, 0.22, 0.30)):
        x = 0.54 + i * 0.055
        S(cv, rect(x, 0.48 - h, x + 0.04, 0.48), '#f2f0ea' if i < 3 else '#d8302a', bv=0.006, gl=0.5, sh=0.25)
    D(cv, rect(0.24, 0.48, 0.76, 0.49), '#f2f0ea')
    cv.over('#f2f0ea', lines([((0.24, y), (0.70 - 0.08 * (i % 2), y)) for i, y in enumerate((0.58, 0.63, 0.68))], mw(0.01, 0.004)) * 0.7)
    S(cv, ell(0.47, 0.76, 0.05), '#c8a040', bv=0.008, gl=0.7, sh=0.2)


@tech('atomic', thread=T)
def hz_tech_game_theory(cv):
    # strategy as a board: a two-by-two grid of outcomes, two players facing each other across it
    P = [(0.12, 0.62), (0.52, 0.46), (0.92, 0.62), (0.52, 0.84)]                   # the board in perspective (a diamond)
    def pt(u, v):
        return (P[0][0] + (P[1][0] - P[0][0]) * u + (P[3][0] - P[0][0]) * v, P[0][1] + (P[1][1] - P[0][1]) * u + (P[3][1] - P[0][1]) * v)
    cols = ('#e8ecf2', '#4a6a9a', '#4a6a9a', '#e8ecf2')
    S(cv, poly([pt(0, 0), pt(1, 0), pt(1, 1), pt(0, 1)]), '#2a3448', bv=0.012, gl=0.4, sh=0.45)
    for i in range(2):
        for j in range(2):
            q = poly([pt(i / 2 + 0.02, j / 2 + 0.02), pt((i + 1) / 2 - 0.02, j / 2 + 0.02), pt((i + 1) / 2 - 0.02, (j + 1) / 2 - 0.02), pt(i / 2 + 0.02, (j + 1) / 2 - 0.02)])
            S(cv, q, cols[i * 2 + j], bv=0.006, gl=0.6, sh=0, ol=0.4)
    pawn(cv, 0.24, 0.56, 0.42, '#f4f4f0')
    pawn(cv, 0.72, 0.48, 0.42, '#1e1e24')


@tech('atomic', thread=T)
def hz_tech_mechanism_design(cv):
    # designing the rules of the game: a matching of bidders to goods, the auctioneer's gavel resting on it
    S(cv, rect(0.12, 0.14, 0.88, 0.70), '#f4f6f4', bv=0.008, gl=0.2, sh=0.4)
    L = [(0.24, 0.24 + 0.10 * i) for i in range(4)]
    R = [(0.76, 0.24 + 0.10 * i) for i in range(4)]
    cv.over('#a8c8c8', lines([(a, b) for a in L for b in R], mw(0.005, 0.002)) * 0.6)
    cv.over('#1a8a8a', lines([(L[0], R[2]), (L[1], R[0]), (L[2], R[3]), (L[3], R[1])], mw(0.014, 0.006)))
    for (x, y) in L + R:
        S(cv, ell(x, y, 0.026), '#1a5a6a' if x < 0.5 else '#e8a030', bv=0.008, gl=0.6, sh=0.3)
    # the gavel, lying across
    S(cv, line([(0.20, 0.86), (0.60, 0.66)], mw(0.035, 0.014)), '#7a4a24', bv=0.01, gl=0.5, sh=0.4)
    hx, hy = 0.66, 0.62
    S(cv, rot(union(rrect(hx - 0.16, hy - 0.06, hx + 0.16, hy + 0.06, 0.03)), 63, hx, hy), vgrad('#a86a3a', '#5a2a10', hy - 0.16, hy + 0.16), bv=0.02, gl=0.6, sh=0.45)
    for k in (-1, 1):
        cx_, cy_ = hx + k * 0.07 * math.cos(math.radians(63)), hy - k * 0.07 * math.sin(math.radians(63))
        D(cv, rot(rect(cx_ - 0.065, cy_ - 0.012, cx_ + 0.065, cy_ + 0.012), 63, cx_, cy_), '#d8a840')


# ------------------------------------------------------------------------------------------------ transhuman
@tech('transhuman', thread=T)
def hz_tech_natural_capital_accounts(cv):
    # nature on the books: a sealed glass world of forest and water on a bronze stand, a stack of coin beside it
    cx, cy, r = 0.46, 0.44, 0.30
    cv.over('#2a5a3a', ell(cx, cy, r) * 0.25)
    cv.over(vgrad('#3a8ad0', '#1a4a8a', cy + 0.08, cy + r), ell(cx, cy, r - 0.01) * band(cy + 0.10, 1))
    S(cv, poly([(cx - 0.24, cy + 0.12), (cx - 0.10, cy + 0.02), (cx + 0.04, cy + 0.10), (cx - 0.02, cy + 0.16), (cx - 0.26, cy + 0.18)]) * ell(cx, cy, r - 0.01), '#7a6a4a', bv=0.006, gl=0.2, sh=0)
    for (x, y, h) in ((cx - 0.16, cy + 0.06, 0.20), (cx - 0.06, cy + 0.06, 0.26), (cx + 0.06, cy + 0.10, 0.18)):
        S(cv, rect(x - 0.012, y - h * 0.4, x + 0.012, y), '#5a3a22', bv=0.004, gl=0.3, sh=0.2)
        S(cv, ell(x, y - h * 0.6, h * 0.30, h * 0.36), vgrad('#7ad050', '#2a7a2a', y - h, y - h * 0.2), bv=0.012, gl=0.4, sh=0.3)
    S(cv, ring(cx, cy, r, r, mw(0.014, 0.006)), '#e8f6fc', bv=0.004, gl=0.9, sh=0.2, ol=0.4)
    cv.add('#ffffff', union(arc(cx - 0.02, cy - 0.02, r * 0.85, r * 0.85, 195, 255, mw(0.022, 0.009)), ell(cx + 0.16, cy - 0.18, 0.02)) * 0.7)
    S(cv, union(poly([(cx - 0.16, cy + r + 0.06), (cx + 0.16, cy + r + 0.06), (cx + 0.10, cy + r - 0.04), (cx - 0.10, cy + r - 0.04)])), vgrad('#e0a050', '#7a4a18', cy + r - 0.04, cy + r + 0.06), bv=0.012, gl=0.7, sh=0.45)
    coin_stack(cv, 0.82, 0.62, 0.06, 5, GOLD)


if __name__ == '__main__':
    run('icons_r11_tech_le', ICONS, 'r11_tech_le', procs=4)
