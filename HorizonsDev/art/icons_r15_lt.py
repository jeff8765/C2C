"""Round 15 "The Long Voyages" - batch LT: the 9 technology icons, of content/r15/staging/LT/_work/art_LT.tsv.
Painter r14-art-t5, 2026-12-06. Transhuman-era technologies: the kit's space field; one clear object or diagram each.

    python icons_r15_lt.py [ids] --procs 4                                                        -> out/r15_lt/icon
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import bez3                                                # noqa: F401
from icons_r15_lk import R, star_disc, star_point, body_disc, hull, WARM        # noqa: F401
from icons_r15_ls import seedship                                                # noqa: F401
from icons_r15_lh import arrow, small_scope                                      # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
GOLDFOIL = '#e8b840'


def probe_body(cv, cx, cy, s, ang=0.0, foil=GOLDFOIL):
    """A small spacecraft: a foil box, one dish, two panels; rotated ang (deg, CCW). Returns the body mask."""
    body = rot(rrect(cx - s * 0.22, cy - s * 0.18, cx + s * 0.22, cy + s * 0.18, s * 0.04), ang, cx, cy)
    for k in (-1, 1):
        S(cv, rot(R(cx + k * s * 0.24, cy - s * 0.07, cx + k * s * 0.62, cy + s * 0.07), ang, cx, cy), '#2a4fb3', bv=0.006, gl=0.6, sh=0.25)
    S(cv, body, rgrad(cx - s * 0.1, cy - s * 0.1, s * 0.4, lighten(foil, 0.3), darken(foil, 0.35)), bv=s * 0.08, gl=0.8, sh=0.35, ol=0.5)
    a = math.radians(ang)
    dx, dy = cx - s * 0.30 * math.sin(a), cy - s * 0.30 * math.cos(a)
    S(cv, rot(ell(dx, dy, s * 0.20, s * 0.08), ang, dx, dy), '#eef2f6', bv=0.008, gl=0.6, sh=0.2)
    return body


@tech('transhuman')
def hz_tech_mission_autonomy(cv):
    # a small craft with a glowing circuit pattern inside its body, steering itself past a grey rock
    rock = union(ell(0.20, 0.74, 0.15, 0.12), ell(0.30, 0.66, 0.08, 0.07), ell(0.12, 0.82, 0.07, 0.06))
    rock = sub(rock, ell(0.36, 0.80, 0.05, 0.04))
    S(cv, rock, vgrad('#8a847c', '#3a3632', 0.56, 0.88), bv=0.03, gl=0.2, sh=0.3, ol=0.5)
    pts = bez3((0.08, 0.36), (0.34, 0.28), (0.46, 0.52), (0.60, 0.48), 16)
    cv.over('#8ad8ff', ells([(x, y, mw(0.008, 0.003), mw(0.008, 0.003)) for x, y in pts[::2]]) * 0.7)
    body = probe_body(cv, 0.68, 0.44, 0.56, ang=-10)
    # the "brain": a small square chip with parallel traces running out to nodes on both sides
    chip = R(0.65, 0.41, 0.71, 0.47)
    tr = [((0.59, y), (0.65, y)) for y in (0.415, 0.44, 0.465)] + [((0.71, y), (0.77, y)) for y in (0.415, 0.44, 0.465)]
    nodes = [(0.59, y, 0.008, 0.008) for y in (0.415, 0.44, 0.465)] + [(0.77, y, 0.008, 0.008) for y in (0.415, 0.44, 0.465)]
    circ = rot(union(chip, lines(tr, mw(0.008, 0.003)), ells(nodes)), -10, 0.68, 0.44)
    cv.glow(circ * body, '#5ac8ff', 0.02, 0.8)
    cv.over('#c8f4ff', circ * body)


@tech('transhuman')
def hz_tech_delay_tolerant_networking(cv):
    # three relay stations in a curved chain, a sealed envelope of light passing from one to the next
    sts = ((0.16, 0.74), (0.50, 0.42), (0.84, 0.70))
    cv.over('#ffc860', line(bez3(sts[0], (0.26, 0.50), (0.38, 0.40), sts[1], 14) + bez3(sts[1], (0.62, 0.40), (0.76, 0.50), sts[2], 14), mw(0.008, 0.003)) * 0.45)
    for (x, y) in sts:
        S(cv, R(x - 0.06, y - 0.05, x + 0.06, y + 0.05), hgrad('#eef2f6', '#7a828e', x - 0.06, x + 0.06), bv=0.012, gl=0.6, sh=0.3)
        S(cv, ell(x, y - 0.09, 0.07, 0.03), '#eef2f6', bv=0.008, gl=0.6, sh=0.2)
        for k in (-1, 1):
            S(cv, R(x + k * 0.07, y - 0.02, x + k * 0.16, y + 0.02), '#2a4fb3', bv=0.004, gl=0.6, sh=0.2)
    ex, ey = 0.33, 0.50
    env = R(ex - 0.09, ey - 0.06, ex + 0.09, ey + 0.06)
    cv.glow(env, '#ffb040', 0.05, 0.9)
    S(cv, env, '#fff0c0', bv=0.008, gl=0.6, sh=0.1)
    cv.over('#c88a20', line([(ex - 0.09, ey - 0.06), (ex, ey + 0.01), (ex + 0.09, ey - 0.06)], mw(0.010, 0.004)))
    S(cv, ell(ex, ey + 0.01, 0.022), '#c83a2a', bv=0.006, gl=0.6, sh=0.1)


@tech('transhuman')
def hz_tech_interstellar_dust_shielding(cv):
    # a thick curved metal disc at a ship's bow, pitted with tiny glowing craters from streaks of dust
    rng = cv.rng
    for _ in range(14):
        y = 0.10 + 0.80 * rng.random()
        x0 = 0.55 + 0.4 * rng.random()
        cv.add('#ffd8a0', line([(x0, y), (x0 + 0.20, y - 0.02)], mw(0.006, 0.0025)) * (0.3 + 0.4 * rng.random()))
    S(cv, R(0.02, 0.40, 0.40, 0.60), vgrad('#9aa2ae', '#3a4048', 0.40, 0.60), bv=0.02, gl=0.5, sh=0.3)
    # the shield in three-quarter view: its thick rim, then the domed face towards the dust
    S(cv, ell(0.46, 0.50, 0.12, 0.40), '#4a525e', bv=0.02, gl=0.3, sh=0.35, ol=0.5)
    face = ell(0.52, 0.50, 0.13, 0.40)
    S(cv, face, rgrad(0.56, 0.40, 0.40, '#eef2f6', '#7a828e'), bv=0.05, gl=0.7, sh=0.2, ol=0.5)
    for _ in range(18):
        u, v = rng.uniform(-0.8, 0.8), rng.uniform(-0.85, 0.85)
        x, y = 0.52 + 0.11 * u * math.sqrt(max(0.0, 1 - v * v)) + 0.02, 0.50 + 0.38 * v
        D(cv, ell(x, y, 0.010 + 0.006 * rng.random()), '#4a525e', bv=0.004, depth=-1, ol=0.2)
        glowdot(cv, x, y, 0.005, '#ff9a40', 0.9)


@tech('transhuman')
def hz_tech_local_interstellar_medium(cv):
    # a glowing bubble round a small yellow sun, a tiny probe just outside its rim, faint violet gas beyond
    cv.add('#7a4ac8', np.clip((noise(cv.rng, 4, 4) - 0.4) * 2.0, 0, 1) * 0.45)
    bub = ell(0.42, 0.52, 0.30, 0.28)
    cv.over('#0a0e24', bub * 0.7)
    cv.add('#ffd870', blur(sub(bub, ell(0.43, 0.52, 0.27, 0.25)), 0.015) * 0.8)
    star_disc(cv, 0.42, 0.52, 0.05, '#ffd24a', glow=3.0)
    probe_body(cv, 0.80, 0.30, 0.20, ang=20, foil='#c8ccd4')


@tech('transhuman')
def hz_tech_atmospheric_biosignatures(cv):
    # (brief of 10:02) the small blue and white Earth seen through a spectrum band with dark absorption lines; a green
    # leaf glowing in one line
    K.planet(cv, 0.50, 0.30, 0.18, 'earth', light=(-0.7, -0.6))
    cols = ('#6a3ad8', '#3a6ae8', '#3ac8e8', '#4ad86a', '#e8e040', '#f0a030', '#e83a2a')
    y0, y1 = 0.56, 0.78
    for i, c in enumerate(cols):
        cv.over(c, R(0.06 + i * 0.125, y0, 0.06 + (i + 1) * 0.125 + (0.012 if i < 6 else 0), y1))
    lines_ = (0.12, 0.37, 0.46, 0.72, 0.86)
    cv.over('#0a0a10', lines([((x, y0), (x, y1)) for x in lines_], mw(0.022, 0.009)))
    lx = 0.46
    leaf = rot(union(ell(lx, 0.88, 0.05, 0.028), poly([(lx + 0.04, 0.88), (lx + 0.08, 0.86), (lx + 0.05, 0.895)])), 30, lx, 0.88)
    cv.glow(leaf, '#6aff7a', 0.03, 0.9)
    S(cv, leaf, '#5ad048', bv=0.008, gl=0.6, sh=0.2, ol=0.45)
    cv.glow(R(lx - 0.008, y0, lx + 0.008, y1), '#6aff7a', 0.02, 0.7)
    cv.over('#a8ffb0', line([(lx, y1), (lx, 0.85)], mw(0.006, 0.0025)) * 0.7)


@tech('transhuman')
def hz_tech_exocartography(cv):
    # a single bright dot unfolding into a small round map - coarse cells, as a light-curve map is (no invented coast)
    star_point(cv, 0.16, 0.20, mw(0.016, 0.007), '#f0f4ff', 0.95)
    for k, (x, y, r_) in enumerate(((0.24, 0.30, 0.03), (0.32, 0.38, 0.05), (0.42, 0.46, 0.08))):
        cv.over('#8ac8ff', ring(x, y, r_, r_, mw(0.006, 0.0025)) * (0.4 + 0.15 * k))
    cx, cy, r = 0.62, 0.62, 0.28
    disc = ell(cx, cy, r)
    S(cv, disc, '#2a6ab8', bv=0.03, gl=0.5, sh=0.35, ol=0.5)
    n = 9
    rng = cv.rng
    cells = Z()
    for i in range(n):
        for j in range(n):
            if rng.random() < 0.36:
                x0, y0 = cx - r + 2 * r * i / n, cy - r + 2 * r * j / n
                cells = union(cells, R(x0, y0, x0 + 2 * r / n, y0 + 2 * r / n))
    cv.over('#e8dcb4', cells * disc * 0.95)
    cv.over('#1a3a6a', lines([((cx - r + 2 * r * i / n, cy - r), (cx - r + 2 * r * i / n, cy + r)) for i in range(1, n)] +
                             [((cx - r, cy - r + 2 * r * j / n), (cx + r, cy - r + 2 * r * j / n)) for j in range(1, n)], mw(0.004, 0.0015)) * disc * 0.5)
    cv.add('#ffffff', blur(ell(cx - 0.10, cy - 0.10, 0.08), 0.04) * disc * 0.3)


@tech('transhuman')
def hz_tech_wait_calculation(cv):
    # two ships on parallel paths, the later and faster one overtaking the first; an hourglass behind
    # fix pass: a large brass hourglass that carries - bright frame, posts, glass outline, a glowing sand heap
    cx = 0.50
    for y in (0.06, 0.88):
        S(cv, rrect(cx - 0.20, y, cx + 0.20, y + 0.06, 0.015), vgrad('#f0c860', '#8a5a18', y, y + 0.06), bv=0.012, gl=0.7, sh=0.35, ol=0.5)
    for k in (-1, 1):
        S(cv, R(cx + k * 0.17 - 0.012, 0.12, cx + k * 0.17 + 0.012, 0.88), hgrad('#e8c060', '#7a5214', cx + k * 0.17 - 0.012, cx + k * 0.17 + 0.012),
          bv=0.005, gl=0.6, sh=0.3, ol=0.45)
    glass = union(ell(cx, 0.30, 0.14, 0.19) * band(-1, 0.47), ell(cx, 0.70, 0.14, 0.19) * band(0.53, 2), R(cx - 0.02, 0.44, cx + 0.02, 0.56))
    cv.over('#a8d0f0', glass * 0.22)
    cv.over('#e8f4ff', sub(union(ell(cx, 0.30, 0.14, 0.19), ell(cx, 0.70, 0.14, 0.19)), union(ell(cx, 0.30, 0.125, 0.175), ell(cx, 0.70, 0.125, 0.175))) * band(0.11, 0.89) * 0.8)
    sand = union(ell(cx, 0.30, 0.14, 0.19) * band(0.38, 0.47), ell(cx, 0.70, 0.14, 0.19) * poly([(cx - 0.2, 0.89), (cx + 0.2, 0.89), (cx, 0.70)]))
    cv.glow(sand, '#ffd070', 0.02, 0.4)
    S(cv, sand, '#f0c060', bv=0.006, gl=0.4, sh=0.2)
    cv.over('#f0c060', line([(cx, 0.47), (cx, 0.72)], mw(0.008, 0.003)))
    for (y, x0, x1) in ((0.36, 0.10, 0.92), (0.64, 0.10, 0.92)):
        cv.over('#ffffff', lines([((x, y), (x + 0.03, y)) for x in np.arange(x0, x1, 0.06)], mw(0.006, 0.0025)) * 0.5)
    hull(cv, 0.40, 0.36, 0.28, 0.07, windows=0, light=False)
    hull(cv, 0.70, 0.64, 0.34, 0.07, col='#d8dce4', windows=0, light=True)
    cv.add('#8ad8ff', blur(poly([(0.53, 0.62), (0.53, 0.66), (0.20, 0.645)]), 0.01) * 0.7)


@tech('transhuman')
def hz_tech_deep_space_parallax(cv):
    # two eyes of light far apart - one at a small blue planet, one at a distant probe - their sight lines meet at a
    # red star
    # fix pass: bold glowing sight lines; each runs on past the star to a faint red ghost of it on the far sky - the
    # two ghosts apart are the shift the baseline measures
    K.planet(cv, 0.14, 0.82, 0.11, 'earth', light=(0.6, -0.6))
    sx, sy = 0.52, 0.34
    e1, e2 = (0.22, 0.74), (0.86, 0.72)
    for e in (e1, e2):
        dx, dy = sx - e[0], sy - e[1]
        t = (0.11 - sy) / dy
        g = (sx + dx * t, 0.11)
        cv.glow(line([e, (sx, sy)], 0.012), '#8ad8ff', 0.025, 0.7)
        cv.over('#e8f8ff', line([e, (sx, sy)], mw(0.016, 0.007)))
        cv.over('#e8f8ff', lines([((sx + dx * u, sy + dy * u), (sx + dx * (u + 0.25 * t / 2.0), sy + dy * (u + 0.25 * t / 2.0)))
                                  for u in np.arange(0.12 * t, t, 0.5 * t / 2.0)], mw(0.010, 0.004)) * 0.7)
        cv.glow(ell(g[0], g[1], 0.03), '#ff6a3a', 0.03, 0.6)
        S(cv, ell(g[0], g[1], 0.028), '#c84a2a', bv=0.006, gl=0.4, sh=0.1, ol=0.3)
        glowdot(cv, e[0], e[1], mw(0.030, 0.012), '#e8f4ff', 1.0)
    star_disc(cv, sx, sy, 0.06, '#ff6a3a', glow=2.5, core='#ffd0a0')
    probe_body(cv, 0.86, 0.82, 0.18, ang=0, foil='#c8ccd4')
    cv.add('#3a5aa0', blur(band(-1, 0.12), 0.06) * 0.25)


@tech('transhuman')
def hz_tech_red_dwarf_habitability(cv):
    # a dim red star with a planet half in light and half in darkness, a bright band along the line between
    star_disc(cv, 0.14, 0.30, 0.12, '#ff5a2a', glow=2.2)
    cx, cy, r = 0.60, 0.58, 0.30
    body_disc(cv, cx, cy, r, -1.0, -0.3, col='#9a6a58', lightc='#ffb080', night='#0a0a16')
    term = rot(sub(ell(cx, cy, 0.05, r * 0.98), ell(cx + 0.02, cy, 0.035, r * 0.94)), -16, cx, cy) * ell(cx, cy, r)
    cv.glow(term, '#ffd890', 0.02, 0.6)
    cv.add('#ffe8b0', term * 0.8)


if __name__ == '__main__':
    run(__name__, ICONS, 'r15_lt', procs=4)
