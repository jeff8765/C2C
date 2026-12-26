"""Round 11 "Grandeur" - technology icons of thread RM (the Trek). Painter r11-art-t1, 2026-11-28.

    python icons_r11_tech_rm.py [ids] [--procs 4]      -> art/out/r11_tech_rm/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'RM'


def waves(cv, y0, y1, col='#3a7ab0', crest='#e8f4ff', x0=0.0, x1=1.0, m=None):
    m = rect(x0, y0, x1, y1) if m is None else m
    cv.over(vgrad(lighten(col, 0.15), darken(col, 0.3), y0, y1), m)
    cv.over(crest, m * lines([[(x, y + 0.012 * math.sin((x - x0) * 40 + y * 30)) for x in np.linspace(x0, x1, 30)] for y in np.arange(y0 + 0.03, y1, 0.04)], mw(0.008, 0.003)) * 0.55)


# ------------------------------------------------------------------------------------------------ the Trek (5)
@tech('ancient', thread=T)
def hz_tech_daughter_colonies(cv):
    # a Greek ship with its square sail bringing settlers to a headland where the new temple stands
    sea = rrect(0.06, 0.62, 0.94, 0.90, 0.03)
    waves(cv, 0.62, 0.90, m=sea)
    S(cv, poly([(0.04, 0.66), (0.06, 0.46), (0.16, 0.38), (0.28, 0.42), (0.36, 0.56), (0.40, 0.68)]), vgrad('#c8a46a', '#7a5a3a', 0.38, 0.68), bv=0.02, gl=0.2, sh=0.35)
    S(cv, rect(0.10, 0.30, 0.30, 0.40), '#f4f0e6', bv=0.008, gl=0.3, sh=0.3)
    S(cv, poly([(0.08, 0.30), (0.20, 0.23), (0.32, 0.30)]), '#e8e2d2', bv=0.008, gl=0.3, sh=0.3)
    cv.over('#a8a090', lines([((x, 0.31), (x, 0.39)) for x in (0.13, 0.17, 0.21, 0.25, 0.28)], mw(0.008, 0.003)) * 0.9)
    ship(cv, 0.62, 0.70, 0.56, kind='galley', d=-1, hull='#3a2418', trim='#c8342a', sail='#e0b060')


@tech('medieval', thread=T)
def hz_tech_frontier_settlement(cv):
    # the locator's charter granted the new village its fields; the heavy plough broke them
    S(cv, rot(rect(0.40, 0.08, 0.84, 0.46), -4, 0.62, 0.27), vgrad('#f4e8c8', '#d0bc90', 0.08, 0.46), bv=0.01, gl=0.2, sh=0.4)
    cv.over('#6a4a2a', rot(lines([((0.45, 0.14 + i * 0.045), (0.79 - 0.05 * (i % 2), 0.14 + i * 0.045)) for i in range(6)], mw(0.007, 0.003)), -4, 0.62, 0.27) * 0.5)
    thin(cv, line([(0.66, 0.46), (0.68, 0.54)], mw(0.012, 0.005)), '#a8281e')
    S(cv, ell(0.68, 0.57, 0.045), '#b02a24', bv=0.012, gl=0.6, sh=0.3)
    wood = '#8a5a30'
    S(cv, taper([(0.16, 0.36), (0.30, 0.60)], 0.035, 0.04), wood, bv=0.01, gl=0.4, sh=0.35)                 # handles
    S(cv, taper([(0.24, 0.32), (0.36, 0.58)], 0.03, 0.035), darken(wood, 0.1), bv=0.01, gl=0.4, sh=0.35)
    S(cv, taper([(0.26, 0.62), (0.70, 0.66)], 0.05, 0.045), wood, bv=0.012, gl=0.4, sh=0.4)                # beam
    S(cv, line([(0.50, 0.62), (0.52, 0.84)], mw(0.022, 0.009)), '#7a7e86', bv=0.006, gl=0.7, sh=0.3)          # coulter
    S(cv, poly([(0.30, 0.66), (0.48, 0.70), (0.58, 0.86), (0.36, 0.84), (0.28, 0.76)]), vgrad('#9aa0a8', '#4a4e56', 0.66, 0.86), bv=0.014, gl=0.7, sh=0.4)   # share + mouldboard
    wheel(cv, 0.72, 0.76, 0.10, col='#7a4a24', spokes=8)


@tech('medieval', thread=T)
def hz_tech_diasporas(cv):
    # art fix pass (the dandelion read as a letter C): the emigrant's travelling chest - corded, its iron corners
    # worn, a bundle and a walking staff on it, ready for the road to a far place
    S(cv, ell(0.50, 0.86, 0.38, 0.04), '#6a5030', bv=0.004, sh=0, ol=0)                  # its shadow
    front = rect(0.16, 0.52, 0.78, 0.84)
    S(cv, front, vgrad('#9a5a2a', '#5a3014', 0.52, 0.84), bv=0.014, gl=0.35, sh=0.45)
    lid = poly([(0.16, 0.52), (0.78, 0.52), (0.88, 0.44), (0.26, 0.44)])
    S(cv, lid, vgrad('#b8723a', '#7a4420', 0.44, 0.52), bv=0.01, gl=0.4, sh=0.3)
    S(cv, poly([(0.78, 0.52), (0.88, 0.44), (0.88, 0.76), (0.78, 0.84)]), vgrad('#6a3a1a', '#3a1e0c', 0.44, 0.84), bv=0.01, gl=0.2, sh=0.3)
    cv.over('#4a2610', lines([((0.16, y), (0.78, y)) for y in (0.62, 0.72)], mw(0.006, 0.0025)) * 0.6)   # planks
    for x in (0.30, 0.62):                                                           # two rope bands round it
        S(cv, union(rect(x - 0.016, 0.52, x + 0.016, 0.84), poly([(x - 0.016, 0.52), (x + 0.016, 0.52), (x + 0.116, 0.44), (x + 0.084, 0.44)])), '#d8c08a', bv=0.004, gl=0.3, sh=0.2)
    for (x, y) in ((0.16, 0.52), (0.78, 0.52), (0.16, 0.84), (0.78, 0.84)):            # iron corners
        S(cv, rect(x - 0.035, y - 0.035, x + 0.035, y + 0.035) * front, '#3a3a40', bv=0.004, gl=0.6, sh=0.2)
    S(cv, rrect(0.42, 0.60, 0.52, 0.70, 0.01), '#c8a040', bv=0.004, gl=0.8, sh=0.3)          # the lock plate
    D(cv, ell(0.47, 0.645, 0.008, 0.014), '#2a1a0a')
    S(cv, union(ell(0.52, 0.38, 0.13, 0.08), poly([(0.46, 0.33), (0.52, 0.24), (0.58, 0.33)])), vgrad('#5a7aa8', '#2a4068', 0.24, 0.46), bv=0.02, gl=0.3, sh=0.4)   # the bundle
    thin(cv, line([(0.10, 0.88), (0.36, 0.10)], mw(0.022, 0.009)), '#8a6a3a', sh=0.4)        # the staff
    S(cv, ell(0.36, 0.11, 0.02), '#6a4a24', bv=0.004, sh=0.1)


@tech('atomic', thread=T)
def hz_tech_guest_work(cv):
    # the guest worker's cardboard suitcase, tied with string, the work pass under the cord
    cx, cy, w, h = 0.46, 0.60, 0.62, 0.40
    S(cv, union(rrect(cx - 0.08, cy - h / 2 - 0.10, cx + 0.08, cy - h / 2 + 0.02, 0.03)), '#4a3020', bv=0.01, gl=0.4, sh=0.3)
    D(cv, rrect(cx - 0.05, cy - h / 2 - 0.07, cx + 0.05, cy - h / 2 - 0.02, 0.02), '#173a3e', depth=-1)
    S(cv, rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 0.04), vgrad('#b88a5a', '#7a5432', cy - h / 2, cy + h / 2), bv=0.02, gl=0.3, sh=0.45)
    D(cv, rect(cx - w / 2, cy - h / 2 + 0.07, cx + w / 2, cy - h / 2 + 0.085), '#5a3a20')
    for k in (-1, 1):
        S(cv, rrect(cx + k * w * 0.42 - 0.03, cy - h / 2 - 0.01, cx + k * w * 0.42 + 0.03, cy - h / 2 + 0.05, 0.01), '#c8ccd2', bv=0.006, gl=0.8, sh=0.2)
    st = '#e8dcc0'
    D(cv, union(line([(cx - w / 2, cy + 0.02), (cx + w / 2, cy + 0.02)], mw(0.012, 0.005)), line([(cx + 0.10, cy - h / 2), (cx + 0.10, cy + h / 2)], mw(0.012, 0.005))), st)
    S(cv, rot(rect(cx - 0.20, cy - 0.04, cx - 0.02, cy + 0.10), 8, cx - 0.11, cy + 0.03), '#f2d040', bv=0.008, gl=0.4, sh=0.3)
    D(cv, rot(union(rect(cx - 0.18, cy - 0.01, cx - 0.12, cy + 0.06), rect(cx - 0.10, cy, cx - 0.04, cy + 0.01), rect(cx - 0.10, cy + 0.03, cx - 0.05, cy + 0.04)), 8, cx - 0.11, cy + 0.03), '#5a4a1a')
    D(cv, line([(cx - w / 2, cy + 0.02), (cx + w / 2, cy + 0.02)], mw(0.012, 0.005)) * rect(cx - 0.21, 0, cx, 1), st)


@tech('transhuman', thread=T)
def hz_tech_founder_populations(cv):
    # a few founders and the family tree they must grow from: diversity planned across generations
    levels = [[0.44, 0.56], [0.32, 0.46, 0.58, 0.68], [0.20, 0.30, 0.42, 0.52, 0.62, 0.72, 0.80], [0.14, 0.22, 0.30, 0.38, 0.46, 0.54, 0.62, 0.70, 0.78, 0.86]]
    ys = [0.80, 0.60, 0.40, 0.18]
    segs = []
    for l in range(1, 4):
        for j, x in enumerate(levels[l]):
            px = levels[l - 1][min(len(levels[l - 1]) - 1, int(j * len(levels[l - 1]) / len(levels[l])))]
            segs.append(((px, ys[l - 1]), (x, ys[l])))
            if j % 3 == 1 and l > 1:
                px2 = levels[l - 1][min(len(levels[l - 1]) - 1, int(j * len(levels[l - 1]) / len(levels[l])) + 1)]
                segs.append(((px2, ys[l - 1]), (x, ys[l])))
    L = lines(segs, mw(0.012, 0.005))
    cv.glow(L, '#3ae0c8', 0.03, 0.8)
    cv.over('#a8fff0', L)
    for l, xs in enumerate(levels):
        for x in xs:
            r = (0.045, 0.035, 0.028, 0.022)[l]
            S(cv, ell(x, ys[l], r), rgrad(x - r * 0.3, ys[l] - r * 0.3, r * 1.5, '#ffffff', '#2ab8a0'), bv=r * 0.4, gl=0.8, sh=0.2)
    cv.glow(union(*[ell(x, ys[0], 0.05) for x in levels[0]]), '#c8fff4', 0.06, 0.8)


if __name__ == '__main__':
    run('icons_r11_tech_rm', ICONS, 'r11_tech_rm', procs=4)
