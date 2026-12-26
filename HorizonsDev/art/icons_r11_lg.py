"""Round 11 "Grandeur" - batch LG: the one story picture of the Python batch (painted in the art fix pass, r11-art-fix).

hz_lg_surveyors (EVENTTRIGGER_HZ_LG_SURVEYORS, "The surveyors' question"): a surveyors' camp at the edge of a cedar
grove at dawn - a plane table on its tripod, a rolled map weighted with stones, a dark tar seep in the foreground and
a shoal of fish glinting in the bay beyond; two surveyors setting out (staging\\LG\\art_LG.tsv).

    $env:PAINT_MODE='event'; python icons_r11_lg.py; Remove-Item Env:PAINT_MODE      -> art/out/r11_lg/event/
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r11_wm import figure, cedar_tree

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


def plane_table(cv, cx, base, s):
    """A surveyor's plane table: three splayed legs, a square drawing board with a sheet, an alidade (sighting rule)."""
    top = base - s * 0.62
    for dx in (-0.30, 0.05, 0.30):
        thin(cv, line([(cx + dx * s * 0.25, top + s * 0.02), (cx + dx * s, base)], mw(0.012, 0.005)), '#7a5432', sh=0.3)
    S(cv, rect(cx - s * 0.05, top, cx + s * 0.05, top + s * 0.06), '#5a3a20', bv=0.004, sh=0.2)
    board = poly([(cx - s * 0.36, top - s * 0.02), (cx + s * 0.30, top - s * 0.06), (cx + s * 0.40, top + s * 0.02), (cx - s * 0.26, top + s * 0.06)])
    S(cv, board, vgrad('#b08a5a', '#6a4a2a', top - s * 0.06, top + s * 0.06), bv=0.006, gl=0.3, sh=0.35)
    sheet = poly([(cx - s * 0.30, top - s * 0.015), (cx + s * 0.26, top - s * 0.05), (cx + s * 0.34, top + s * 0.015), (cx - s * 0.22, top + s * 0.045)])
    S(cv, sheet, '#f4ecd4', bv=0.003, gl=0.2, sh=0)
    cv.over('#8a6a4a', lines([((cx - s * 0.12, top + s * 0.01), (cx + s * 0.18, top - s * 0.03)), ((cx - s * 0.05, top + s * 0.03), (cx + s * 0.10, top - s * 0.02))], mw(0.004, 0.0015)) * 0.7)
    S(cv, rect(cx - s * 0.20, top - s * 0.035, cx + s * 0.16, top - s * 0.015), '#c8a040', bv=0.003, gl=0.7, sh=0.2)     # the alidade
    for x in (cx - s * 0.19, cx + s * 0.15):
        S(cv, rect(x - s * 0.008, top - s * 0.10, x + s * 0.008, top - s * 0.02), '#c8a040', bv=0.002, gl=0.7, sh=0.1)


@event('coast', 'classical', tod='dawn', horizon=0.56, clouds=0.25, water='#3a78a8')
def hz_lg_surveyors(cv):
    # the bay beyond, a headland to the right, the shoal of fish glinting near the surface
    S(cv, poly([(0.70, 0.565), (0.84, 0.53), (0.96, 0.52), (1.02, 0.54), (1.02, 0.60), (0.70, 0.58)]), '#5a7a4a', bv=0.006, sh=0.15, ol=0.25)
    rng = cv.rng
    for i in range(22):
        x, y = 0.48 + 0.26 * rng.random(), 0.64 + 0.07 * rng.random()
        cv.over('#e8f4fa', rot(ell(x, y, 0.012, 0.004), -15 + 30 * rng.random(), x, y) * 0.85)
    glowdot(cv, 0.58, 0.665, 0.006, '#ffffff', 0.8)
    glowdot(cv, 0.66, 0.68, 0.005, '#ffffff', 0.7)
    cv.add('#ffd8a0', lines([((0.06, 0.60), (0.30, 0.60)), ((0.10, 0.625), (0.26, 0.625))], mw(0.005, 0.002)) * 0.35)   # dawn on the water
    # the foreground ground of the camp
    S(cv, poly([(-0.02, 0.76), (0.30, 0.74), (0.62, 0.77), (1.02, 0.75), (1.02, 1.02), (-0.02, 1.02)]), vgrad('#9aa05a', '#5a6a32', 0.74, 1.0), bv=0.01, sh=0.2, ol=0.25)
    # the cedar grove at the left edge
    cedar_tree(cv, 0.02, 0.84, 0.66, leaf='#2a5030')
    cedar_tree(cv, 0.20, 0.80, 0.50, leaf='#335c38')
    cedar_tree(cv, -0.10, 0.90, 0.80, leaf='#28482c')
    # the tar seep in the foreground: a black glossy pool with a bubble
    seep = blur(union(ell(0.20, 0.895, 0.15, 0.04), ell(0.30, 0.885, 0.07, 0.028)), 0.004)
    S(cv, seep, vgrad('#2a2420', '#050404', 0.850, 0.930), bv=0.008, gl=0.9, sh=0, ol=0.3)
    S(cv, ell(0.24, 0.880, 0.02, 0.015), '#1a1614', bv=0.004, gl=1.0, sh=0)
    cv.add('#ffe0b0', ell(0.15, 0.890, 0.05, 0.006) * 0.35)
    # the rolled map, half open on the grass, weighted with stones
    S(cv, poly([(0.46, 0.865), (0.64, 0.850), (0.66, 0.890), (0.48, 0.905)]), '#efe2c0', bv=0.004, gl=0.2, sh=0.3)
    cv.over('#a08058', lines([((0.50, 0.880), (0.58, 0.865)), ((0.53, 0.893), (0.62, 0.877)), ((0.56, 0.870), (0.57, 0.890))], mw(0.004, 0.0015)) * 0.7)
    S(cv, union(ell(0.66, 0.870, 0.016, 0.026), rect(0.644, 0.845, 0.676, 0.895)), vgrad('#f4ead0', '#c8b48a', 0.845, 0.895), bv=0.005, gl=0.3, sh=0.3)  # the roll
    for x, y, r in ((0.465, 0.870, 0.016), (0.485, 0.905, 0.014), (0.635, 0.855, 0.013)):
        S(cv, ell(x, y, r, r * 0.75), vgrad('#a8a49a', '#5a5852', y - r, y + r), bv=0.004, gl=0.4, sh=0.3)
    # the plane table and the two surveyors setting out
    plane_table(cv, 0.70, 0.88, 0.40)
    figure(cv, 0.85, 0.90, 0.33, d=-1, pose='work', coat='#7a4a2a', legs='#5a4030', skin=SKINS[2], hat='hair')
    P = figure(cv, 0.44, 0.86, 0.30, d=1, pose='point', coat='#c8b07a', legs='#6a5a3a', skin=SKINS[3], hat='hair')
    thin(cv, line([(0.405, 0.86), (0.42, 0.52)], mw(0.010, 0.004)), '#d8c8a0', sh=0.2)        # the ranging rod he carries
    for y in (0.56, 0.64, 0.72, 0.80):
        xr = 0.405 + (0.86 - y) * (0.015 / 0.34)
        D(cv, rect(xr - 0.005, y, xr + 0.005, y + 0.04), '#b8281e')


if __name__ == '__main__':
    run(__name__, ICONS, 'r11_lg')
