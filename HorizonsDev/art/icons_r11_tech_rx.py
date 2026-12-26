"""Round 11 "Grandeur" - technology icons of thread RX (the Helix), painter r11-art-t2.
hz_tech_genome_editing is the art lead's sample scene (icons_r11_sample.py), taken over unchanged.

    python icons_r11_tech_rx.py [ids] [--procs 4]      -> art/out/r11_tech_rx/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'RX'


def microscope(cv, cx, base, s, metal=BRASS):
    """a 19th-century brass compound microscope in side view, standing on base; s = its height"""
    u = s
    P = lambda x, y: (cx + x * u, base - y * u)        # noqa: E731  (x right, y up, in units of the height)
    S(cv, poly([P(-0.30, 0), P(0.26, 0), P(0.18, 0.07), P(-0.22, 0.07)]), '#2a2a30', bv=0.01, gl=0.5, sh=0.45)            # the foot
    S(cv, rect(*P(-0.20, 0.36), *P(-0.12, 0.06)), metal, bv=0.01, gl=0.7, sh=0.35)                                       # the pillar
    S(cv, line([P(-0.16, 0.34), P(-0.20, 0.62), P(-0.06, 0.84)], mw(0.05, 0.02)), metal, bv=0.012, gl=0.7, sh=0.35)     # the arm
    S(cv, rect(*P(-0.24, 0.40), *P(0.24, 0.34)), '#2a2a30', bv=0.008, gl=0.5, sh=0.3)                                   # the stage
    D(cv, rect(*P(-0.04, 0.415), *P(0.16, 0.40)), '#d8eef4')
    S(cv, ell(*P(0.04, 0.20), 0.06 * u, 0.035 * u), '#e8ecf0', bv=0.008, gl=0.9, sh=0.2)                                # the mirror
    S(cv, line([P(-0.13, 0.20), P(0.0, 0.20)], mw(0.02, 0.008)), metal, bv=0.004, gl=0.6, sh=0.2)
    tube = poly([P(0.00, 0.47), P(0.10, 0.47), P(0.16, 0.98), P(0.02, 0.98)])
    S(cv, tube, hgrad(lighten(metal, 0.35), darken(metal, 0.35), cx, cx + 0.16 * u), bv=0.015, gl=0.8, sh=0.4)
    S(cv, poly([P(0.02, 0.47), P(0.08, 0.47), P(0.07, 0.42), P(0.03, 0.42)]), '#3a3a40', bv=0.006, gl=0.6, sh=0.2)        # objective
    S(cv, rect(*P(0.00, 1.02), *P(0.18, 0.96)), darken(metal, 0.2), bv=0.008, gl=0.6, sh=0.3)                           # eyepiece
    S(cv, ell(*P(-0.07, 0.80), 0.04 * u), darken(metal, 0.15), bv=0.01, gl=0.7, sh=0.3)                                 # focus knob


# ------------------------------------------------------------------------------------------------ industrial
@tech('industrial', thread=T)
def hz_tech_cell_theory(cv):
    # the microscope and what it shows: a tissue of cells, each with its nucleus
    microscope(cv, 0.26, 0.88, 0.68)
    cx, cy, r = 0.68, 0.32, 0.20
    S(cv, ell(cx, cy, r + 0.025), BRASS, bv=0.012, gl=0.8, sh=0.45)
    S(cv, ell(cx, cy, r), '#f4e8ec', bv=0.01, gl=0.3, sh=0, ol=0.4)
    disc = ell(cx, cy, r - 0.005)
    cells = []
    for j in range(-3, 4):
        for i in range(-3, 4):
            x, y = cx + i * 0.075 + (0.0375 if j % 2 else 0), cy + j * 0.065
            cells.append((x, y))
            cv.over('#e890b0', regpoly(x, y, 0.040, 6, math.pi / 6) * disc * 0.9)
    cv.over('#a8406a', lines([[(x + 0.04 * math.cos(math.pi / 6 + k * math.pi / 3), y + 0.04 * math.sin(math.pi / 6 + k * math.pi / 3)) for k in range(7)] for x, y in cells], mw(0.008, 0.003)) * disc * 0.9)
    for x, y in cells:
        cv.over('#5a2a8a', ell(x + 0.005, y - 0.004, 0.012) * disc)
    cv.add('#ffffff', arc(cx - 0.02, cy - 0.02, r * 0.8, r * 0.8, 200, 250, mw(0.014, 0.006)) * 0.6)


@tech('industrial', thread=T)
def hz_tech_natural_selection(cv):
    # a notebook page with a branching tree of descent in brown ink, a finch on a twig, a fossil shell at the root
    S(cv, rot(rect(0.12, 0.12, 0.88, 0.88), 4, 0.5, 0.5), vgrad('#f6eed6', '#dccca0', 0.1, 0.9), bv=0.008, gl=0.2, sh=0.45)
    ink = '#5a3a1a'
    trunk = [(0.40, 0.82), (0.42, 0.62)]
    br = [[(0.42, 0.62), (0.30, 0.46), (0.22, 0.36)], [(0.42, 0.62), (0.52, 0.46), (0.48, 0.30)], [(0.52, 0.46), (0.66, 0.36), (0.72, 0.24)],
          [(0.30, 0.46), (0.34, 0.30)], [(0.66, 0.36), (0.80, 0.40)], [(0.48, 0.30), (0.42, 0.20)], [(0.48, 0.30), (0.56, 0.18)]]
    cv.over(ink, union(line(trunk, mw(0.022, 0.009)), lines(br, mw(0.014, 0.006))) * 0.9)
    for (x, y) in ((0.22, 0.36), (0.34, 0.30), (0.42, 0.20), (0.56, 0.18), (0.72, 0.24), (0.80, 0.40)):
        cv.over(ink, lines([((x - 0.025, y), (x + 0.025, y))], mw(0.01, 0.004)) * 0.9)
    # the finch on the right-hand branch
    bx, by = 0.68, 0.30
    S(cv, union(ell(bx, by, 0.06, 0.04), poly([(bx - 0.04, by), (bx - 0.12, by + 0.05), (bx - 0.10, by + 0.01)])), '#8a6a4a', bv=0.012, gl=0.3, sh=0.35)
    S(cv, ell(bx + 0.055, by - 0.03, 0.03), '#6a4a30', bv=0.01, gl=0.3, sh=0.2)
    S(cv, poly([(bx + 0.08, by - 0.04), (bx + 0.13, by - 0.025), (bx + 0.08, by - 0.012)]), '#3a3a3a', bv=0.004, sh=0.1)
    D(cv, ell(bx + 0.06, by - 0.035, 0.007), '#141414')
    cv.over('#e8c8a0', ell(bx + 0.01, by + 0.015, 0.04, 0.02) * 0.6)
    # the ammonite at the root
    ax, ay = 0.26, 0.76
    S(cv, ell(ax, ay, 0.09), '#b8a888', bv=0.02, gl=0.4, sh=0.35)
    cv.over('#6a5a40', line([(ax + 0.085 * (1 - t / 13) * math.cos(t), ay + 0.085 * (1 - t / 13) * math.sin(t)) for t in np.linspace(0, 12, 60)], mw(0.01, 0.004)) * 0.8)


@tech('industrial', thread=T)
def hz_tech_mendelian_inheritance(cv):
    # opened pea pods: three of round yellow peas, one of wrinkled green ones - the ratio in the garden bed
    cv.over(vgrad('#6a4a2a', '#3a2614', 0.78, 1.0), band(0.80, 1.02))
    for i in range(4):
        x = 0.20 + i * 0.18
        top, bot = 0.16 + (i % 2) * 0.04, 0.78
        pod = union(ell(x, (top + bot) / 2, 0.075, (bot - top) / 2), poly([(x - 0.01, top - 0.04), (x + 0.02, top - 0.04), (x + 0.03, top + 0.04)]))
        S(cv, pod, vgrad('#8ad050', '#3a7a28', top, bot), bv=0.02, gl=0.5, sh=0.45)
        D(cv, ell(x, (top + bot) / 2, 0.05, (bot - top) / 2 - 0.02), '#d8f0b0', depth=-1)
        wr = i == 3
        for k in range(5):
            y = top + 0.07 + k * (bot - top - 0.12) / 4
            col = '#7aa848' if wr else '#f0d040'
            S(cv, ell(x, y, 0.038), rgrad(x - 0.012, y - 0.012, 0.05, lighten(col, 0.4), darken(col, 0.25)), bv=0.015, gl=0.8 if not wr else 0.3, sh=0.25)
            if wr:
                cv.over('#3a5a20', lines([((x - 0.025, y - 0.01), (x + 0.01, y + 0.02)), ((x - 0.005, y - 0.03), (x + 0.025, y)), ((x - 0.02, y + 0.015), (x + 0.0, y + 0.03))], mw(0.007, 0.003)) * 0.8)


# ------------------------------------------------------------------------------------------------ atomic
@tech('atomic', thread=T)
def hz_tech_dna_sequencing(cv):
    # reading the sequence: a paper trace of four-coloured peaks rising over the double helix
    S(cv, rect(0.08, 0.14, 0.92, 0.56), '#f6f6f0', bv=0.008, gl=0.2, sh=0.45)
    cv.over('#c8d0d8', lines([((x, 0.16), (x, 0.54)) for x in np.arange(0.12, 0.90, 0.08)], mw(0.004, 0.0015)) * 0.7)
    cols = ('#2a9a3a', '#2a5ad8', '#1a1a1a', '#d8302a')
    rng = cv.rng
    for i in range(14):
        x0 = 0.13 + i * 0.055
        h = 0.14 + 0.20 * rng.random()
        col = cols[(i * 3 + 1) % 4 if i % 5 else i % 4]
        pts = [(x0 + dx, 0.53 - h * math.exp(-((dx - 0.0275) / 0.012) ** 2)) for dx in np.linspace(-0.01, 0.065, 16)]
        cv.over(col, line(pts, mw(0.012, 0.005)) * 0.95)
    cv.over('#3a3a3a', line([(0.10, 0.53), (0.90, 0.53)], mw(0.006, 0.0025)) * 0.8)
    helix(cv, 0.50, 0.72, 0.30, c1='#ff6a5a', c2='#5ac8ff', ang=-90)
    cv.glow(ell(0.5, 0.72, 0.30, 0.08), '#7ae0ff', 0.04, 0.35)


# ------------------------------------------------------------------------------------------------ information
@tech('information', thread=T)
def hz_tech_genome_editing(cv):
    helix(cv, 0.42, 0.50, 0.76)
    scissors(cv, 0.64, 0.50, 0.42, ang=-90)


# ------------------------------------------------------------------------------------------------ transhuman
@tech('transhuman', field='field', thread=T)
def hz_tech_gene_drives(cv):
    # a mosquito under a glass bell jar, a small double helix glowing on the glass
    S(cv, union(rect(0.14, 0.80, 0.86, 0.88), ell(0.5, 0.80, 0.36, 0.03)), '#5a4a3a', bv=0.012, gl=0.4, sh=0.45)
    jar = union(rect(0.20, 0.34, 0.80, 0.80), ell(0.5, 0.34, 0.30, 0.22) * band(-9, 0.34))
    cv.over('#a8d8f0', jar * 0.18)
    # the mosquito
    mx, my = 0.48, 0.56
    cv.over('#c8d8e8', union(rot(ell(mx - 0.02, my - 0.10, 0.04, 0.13), 30, mx, my - 0.02), rot(ell(mx + 0.06, my - 0.09, 0.04, 0.13), -25, mx, my - 0.02)) * 0.55)
    legs = []
    for k, (dx, a) in enumerate(((-0.02, 200), (0.0, 160), (0.02, 120), (-0.01, 330), (0.01, 20), (0.03, 60))):
        x0, y0 = mx + dx, my + 0.01
        x1, y1 = x0 + 0.16 * math.cos(math.radians(a)), y0 + 0.08 + 0.10 * abs(math.sin(math.radians(a)))
        legs.append([(x0, y0), ((x0 + x1) / 2, min(y0, y1) - 0.05), (x1, y1)])
    cv.over('#1a1a20', lines(legs, mw(0.007, 0.003)))
    S(cv, union(rot(ell(mx - 0.08, my + 0.03, 0.08, 0.022), -20, mx - 0.08, my + 0.03), ell(mx, my, 0.035, 0.03), ell(mx + 0.05, my - 0.01, 0.022)), '#2a2a30', bv=0.008, gl=0.5, sh=0.3)
    cv.over('#c87a3a', lines([((mx - 0.14 + 0.025 * i, my + 0.04 + 0.009 * i), (mx - 0.13 + 0.025 * i, my + 0.02 + 0.009 * i)) for i in range(5)], mw(0.006, 0.0025)) * 0.8)
    cv.over('#1a1a20', line([(mx + 0.06, my - 0.01), (mx + 0.16, my + 0.02)], mw(0.006, 0.0025)))
    # the glass with its highlight, knob, and the helix etched on it
    w = mw(0.016, 0.006)
    S(cv, union(line([(0.20, 0.80), (0.20, 0.34)], w), arc(0.5, 0.34, 0.30, 0.22, 180, 360, w), line([(0.80, 0.34), (0.80, 0.80)], w)), '#d8f0fc', bv=0.004, gl=0.9, sh=0, ol=0.35)
    cv.add('#ffffff', union(line(bez((0.27, 0.70), (0.25, 0.40), (0.38, 0.18), 16), mw(0.018, 0.007)), line([(0.74, 0.40), (0.74, 0.72)], mw(0.01, 0.004))) * 0.45)
    S(cv, union(ell(0.5, 0.12, 0.04, 0.03), rect(0.48, 0.12, 0.52, 0.15)), '#c8ccd2', bv=0.008, gl=0.8, sh=0.3)
    helix(cv, 0.66, 0.30, 0.16, c1='#ffb040', c2='#ffe080', ang=-60)
    cv.glow(ell(0.66, 0.30, 0.05), '#ffb040', 0.05, 0.6)


@tech('transhuman', thread=T)
def hz_tech_extremophile_engineering(cv):
    # a tardigrade, the water bear that survives vacuum, adrift before the red planet beside a green drop of algae
    K.planet(cv, 0.88, 0.16, 0.34, 'mars')
    S(cv, X.drop(0.18, 0.24, 0.16), rgrad(0.16, 0.22, 0.12, '#c0ff a0'.replace(' ', ''), '#2a8a2a'), bv=0.025, gl=0.9, sh=0.3)
    cx, cy = 0.48, 0.58
    segs = [(cx - 0.17, cy + 0.02, 0.13), (cx - 0.05, cy - 0.01, 0.15), (cx + 0.08, cy - 0.01, 0.15), (cx + 0.20, cy + 0.02, 0.13)]
    claws = []
    for i, (x, y, r) in enumerate(segs):                                      # four pairs of stubby legs with dark claws
        for k in (-0.35, 0.35):
            lx = x + k * r
            S(cv, rrect(lx - 0.032, y + r * 0.3, lx + 0.032, y + r * 1.25, 0.03), '#e0b0a4', bv=0.012, gl=0.3, sh=0.3)
            claws += [((lx - 0.02, y + r * 1.22), (lx - 0.04, y + r * 1.40)), ((lx, y + r * 1.24), (lx, y + r * 1.42)), ((lx + 0.02, y + r * 1.22), (lx + 0.04, y + r * 1.40))]
    cv.over('#2a1a1a', lines(claws, mw(0.008, 0.003)))
    body = union(*[ell(x, y, r * 0.95, r) for x, y, r in segs])
    S(cv, body, vgrad('#f8dccc', '#b87e74', cy - 0.16, cy + 0.14), bv=0.05, gl=0.5, sh=0.45)
    cv.over('#a87070', lines([((x - r * 0.5, y - r * 0.75), (x - r * 0.45, y + r * 0.7)) for x, y, r in segs[1:]], mw(0.009, 0.0035)) * body * 0.55)
    hx = cx - 0.30
    S(cv, ell(hx, cy + 0.03, 0.08, 0.085), '#ecc4b8', bv=0.025, gl=0.5, sh=0.3)
    S(cv, rrect(hx - 0.10, cy + 0.03, hx - 0.05, cy + 0.07, 0.02), '#d8a89c', bv=0.008, gl=0.3, sh=0.2)        # the snout
    D(cv, ell(hx - 0.03, cy - 0.005, 0.01), '#2a1818')


if __name__ == '__main__':
    run('icons_r11_tech_rx', ICONS, 'r11_tech_rx', procs=4)
