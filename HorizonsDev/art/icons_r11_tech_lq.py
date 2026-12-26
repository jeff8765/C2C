"""Round 11 "Grandeur" - technology icons of thread LQ (the Quantum), painter r11-art-t2.
hz_tech_air_pressure is the art lead's sample scene (icons_r11_sample.py), taken over unchanged.

    python icons_r11_tech_lq.py [ids] [--procs 4]      -> art/out/r11_tech_lq/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'LQ'


def glowline(cv, pts, w, col, strength=0.9):
    m = line(pts, w)
    cv.glow(m, col, w * 2.5, strength)
    cv.add(col, m * 0.9)
    cv.add('#ffffff', line(pts, w * 0.35) * 0.6)


def ball(cv, x, y, r, col):
    S(cv, ell(x, y, r), rgrad(x - r * 0.35, y - r * 0.35, r * 1.6, lighten(col, 0.5), darken(col, 0.35)), bv=r * 0.4, gl=0.9, sh=0.3)


# ------------------------------------------------------------------------------------------------ renaissance
@tech('renaissance', thread=T)
def hz_tech_air_pressure(cv):
    hemispheres(cv, 0.5, 0.50, 0.80)


# ------------------------------------------------------------------------------------------------ industrial
@tech('industrial', thread=T)
def hz_tech_field_theory(cv):
    # a bar magnet and the pattern its field draws in iron filings, a wave spreading outward
    cx, cy = 0.48, 0.50
    for r in (0.40, 0.46):
        cv.add('#a8c8ff', arc(cx, cy, r, r, 200, 340, mw(0.008, 0.003)) * 0.35)
    fil = []
    for k in (1, 2, 3, 4):                                                       # field loops from pole to pole, as short filings
        h = 0.06 * k
        for sgn in (-1, 1):
            pts = [(cx + 0.30 * math.cos(t), cy + sgn * (0.035 + h * math.sin(t))) for t in np.linspace(0.05, math.pi - 0.05, 9 + k)]
            fil += [((pts[i][0] * 0.6 + pts[i + 1][0] * 0.4, pts[i][1] * 0.6 + pts[i + 1][1] * 0.4), (pts[i + 1][0], pts[i + 1][1])) for i in range(len(pts) - 1)]
    for sgn in (-1, 1):                                                          # filings fanning out of each pole
        for a in (-30, -15, 0, 15, 30):
            x0 = cx + sgn * 0.31
            fil.append(((x0 + sgn * 0.04 * math.cos(math.radians(a)), cy + 0.04 * math.sin(math.radians(a))),
                        (x0 + sgn * 0.10 * math.cos(math.radians(a)), cy + 0.10 * math.sin(math.radians(a)))))
    cv.over('#d8dce4', lines(fil, mw(0.01, 0.004)) * 0.9)
    S(cv, rect(cx - 0.26, cy - 0.06, cx, cy + 0.06), vgrad('#ff6a5a', '#a8201a', cy - 0.06, cy + 0.06), bv=0.015, gl=0.7, sh=0.45)
    S(cv, rect(cx, cy - 0.06, cx + 0.26, cy + 0.06), vgrad('#6a9aff', '#1a3aa8', cy - 0.06, cy + 0.06), bv=0.015, gl=0.7, sh=0.45)


@tech('industrial', thread=T)
def hz_tech_statistical_mechanics(cv):
    # a gas in a glass cylinder under a piston: countless molecules bouncing - and above, the curve of their speeds
    cv.over('#ffd060', line([(0.10 + 0.80 * t, 0.26 - 0.16 * math.exp(-((t - 0.38) / 0.16) ** 2)) for t in np.linspace(0, 1, 40)], mw(0.014, 0.006)) * 0.9)
    cv.over('#a8a070', line([(0.10, 0.26), (0.90, 0.26)], mw(0.006, 0.0025)) * 0.6)
    cyl = rect(0.24, 0.40, 0.72, 0.84)
    cv.over('#bfe4f4', cyl * 0.16)
    rng = cv.rng
    for _ in range(18):
        x, y = rng.uniform(0.29, 0.67), rng.uniform(0.52, 0.80)
        a = rng.uniform(0, 2 * math.pi)
        cv.add('#bfe8ff', line([(x, y), (x - 0.06 * math.cos(a), y - 0.06 * math.sin(a))], mw(0.006, 0.0025)) * 0.5)
        ball(cv, x, y, 0.018, '#8ac8ff')
    S(cv, rect(0.25, 0.44, 0.71, 0.50), vgrad('#c8ccd4', '#6a727c', 0.44, 0.50), bv=0.01, gl=0.7, sh=0.35)      # the piston
    S(cv, rect(0.46, 0.30, 0.50, 0.44), '#8a929c', bv=0.004, gl=0.7, sh=0.3)
    S(cv, rect(0.40, 0.28, 0.56, 0.32), '#5a3a22', bv=0.008, gl=0.5, sh=0.3)
    w = mw(0.014, 0.006)
    S(cv, union(line([(0.24, 0.40), (0.24, 0.84), (0.72, 0.84), (0.72, 0.40)], w)), '#e8f6fc', bv=0.004, gl=0.9, sh=0.2, ol=0.4)
    S(cv, rect(0.20, 0.84, 0.76, 0.88), '#5a5a62', bv=0.008, gl=0.4, sh=0.4)


# ------------------------------------------------------------------------------------------------ atomic
@tech('atomic', thread=T)
def hz_tech_particle_physics(cv):
    # a bubble-chamber picture: from one collision, tracks curl and spiral in the magnetic field
    px, py = 0.40, 0.56
    cv.over('#06121c', ell(0.5, 0.5, 0.40) * 0.6)
    tracks = []
    for k, (a0, turn, r0) in enumerate(((-20, 1, 0.70), (170, -1, 0.55), (60, 1, 0.30), (230, 1, 0.40), (110, -1, 0.45), (-80, -1, 0.22))):
        pts, x, y, a, r = [], px, py, math.radians(a0), r0
        for i in range(120):
            pts.append((x, y))
            a += turn * 0.012 / r
            x += 0.008 * math.cos(a)
            y += 0.008 * math.sin(a)
            r *= 0.965
            if r < 0.012 or not (0.12 < x < 0.88 and 0.12 < y < 0.88):
                break
        tracks.append(pts)
    tracks.append([(0.06, py + 0.02), (px, py)])
    for pts in tracks:
        glowline(cv, pts, mw(0.01, 0.004), '#9af0ff', 0.8)
    cv.glow(ell(px, py, 0.03), '#ffffff', 0.05, 1.0)


@tech('atomic', thread=T)
def hz_tech_solid_state_physics(cv):
    # the crystal lattice of silicon as a cube of atoms - and the transistor that grew out of understanding it
    O, ex, ey, ez = (0.30, 0.66), (0.17, 0.0), (0.0, -0.17), (0.09, -0.07)
    P = {}
    for i in range(3):
        for j in range(3):
            for k in range(3):
                P[(i, j, k)] = (O[0] + i * ex[0] + j * ey[0] + k * ez[0], O[1] + i * ex[1] + j * ey[1] + k * ez[1])
    edges = []
    for (i, j, k), p in P.items():
        for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
            q = (i + d[0], j + d[1], k + d[2])
            if q in P:
                edges.append((p, P[q]))
    cv.over('#7aa8d8', lines(edges, mw(0.01, 0.004)) * 0.8)
    for key in sorted(P, key=lambda t: -t[2]):
        x, y = P[key]
        bright = key == (1, 1, 1)
        if bright:
            cv.glow(ell(x, y, 0.03), '#80d0ff', 0.06, 1.0)
        ball(cv, x, y, 0.032 if not bright else 0.038, '#6aa8e8' if not bright else '#d8f4ff')
    transistor(cv, 0.24, 0.80, 0.22, kind='can')


# ------------------------------------------------------------------------------------------------ information
@tech('information', thread=T)
def hz_tech_quantum_entanglement(cv):
    # two particles far apart, joined by one wave of light: measure one spin up, the other is found spin down
    a, b = (0.22, 0.56), (0.74, 0.38)
    wave = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + 0.05 * math.sin(t * 6 * math.pi)) for t in np.linspace(0, 1, 80)]
    glowline(cv, wave, mw(0.012, 0.005), '#e0d8ff', 0.8)
    for (x, y), col, up in ((a, '#ff4a3a', True), (b, '#3a7aff', False)):
        cv.glow(ell(x, y, 0.10), col, 0.08, 0.9)
        ball(cv, x, y, 0.09, col)
        d = -1 if up else 1
        S(cv, union(rect(x - 0.012, y - 0.03 * d - 0.0, x + 0.012, y + 0.16 * d) if not up else rect(x - 0.012, y - 0.16, x + 0.012, y + 0.03),
                    poly([(x - 0.05, y + 0.16 * d), (x + 0.05, y + 0.16 * d), (x, y + 0.24 * d)])), '#ffffff', bv=0.006, gl=0.6, sh=0.35)


# ------------------------------------------------------------------------------------------------ nanotech
@tech('nanotech', thread=T)
def hz_tech_dark_matter_searches(cv):
    # a spiral galaxy inside the faint halo of unseen matter that holds it together; a detector tank waits deep underground
    gx, gy = 0.56, 0.38
    cv.add('#8a5ad8', blur(ell(gx, gy, 0.36, 0.30), 0.06) * 0.45)
    for k in range(2):
        pts = [(gx + 0.022 * t * math.cos(t * 0.9 + k * math.pi), gy + 0.012 * t * math.sin(t * 0.9 + k * math.pi)) for t in np.linspace(0.3, 11, 60)]
        cv.add('#d8e0ff', blur(line(pts, mw(0.03, 0.012)), 0.01) * 0.75)
        cv.add('#ffffff', line(pts, mw(0.008, 0.003)) * 0.5)
    cv.glow(ell(gx, gy, 0.05, 0.03), '#fff0c0', 0.06, 1.0)
    cv.add('#fff6e0', ell(gx, gy, 0.04, 0.025))
    tx, base = 0.26, 0.86
    tank = union(rect(tx - 0.12, base - 0.24, tx + 0.12, base), ell(tx, base - 0.24, 0.12, 0.035), ell(tx, base, 0.12, 0.035))
    S(cv, tank, hgrad('#f0f4f8', '#6a7280', tx - 0.12, tx + 0.12), bv=0.025, gl=0.9, sh=0.45)
    D(cv, ell(tx, base - 0.24, 0.10, 0.025), '#c8d0d8')
    cv.over('#5a6270', lines([((tx - 0.12, base - 0.08 * i), (tx + 0.12, base - 0.08 * i)) for i in (1, 2)], mw(0.006, 0.0025)) * tank * 0.7)
    for x in np.arange(tx - 0.08, tx + 0.09, 0.04):
        glowdot(cv, x, base - 0.12, 0.008, '#c8a0ff', 0.6)


if __name__ == '__main__':
    run('icons_r11_tech_lq', ICONS, 'r11_tech_lq', procs=4)
