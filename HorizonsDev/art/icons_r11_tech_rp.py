"""Round 11 "Grandeur" - technology icons of thread RP (the Powder). Painter r11-art-t1, 2026-11-28.

    python icons_r11_tech_rp.py [ids] [--procs 4]      -> art/out/r11_tech_rp/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'RP'


def chain(cv, p0, p1, r=0.016, col='#4a4e56'):
    """A hanging chain of oval links from p0 to p1."""
    n = max(3, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / (r * 1.6)))
    a = math.degrees(math.atan2(-(p1[1] - p0[1]), p1[0] - p0[0]))
    for i in range(n + 1):
        t = i / n
        x, y = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
        m = rot(ring(x, y, r * 1.2, r * 0.7, mw(0.008, 0.003)), a + (90 if i % 2 else 0), x, y)
        S(cv, m, col, bv=0.003, gl=0.7, sh=0.2, ol=0.5)


# ------------------------------------------------------------------------------------------------ the Powder (7)
@tech('medieval', thread=T)
def hz_tech_fire_lances(cv):
    # the Song fire lance: a powder tube lashed to a spear, spitting flame
    fire_lance(cv, 0.42, 0.56, 0.86, ang=-38)


@tech('renaissance', thread=T)
def hz_tech_cannon_founding(cv):
    # a bronze barrel, muzzle down, lowered on chains over the glowing casting pit
    S(cv, ell(0.46, 0.85, 0.34, 0.08), '#2a1a12', bv=0.01, sh=0.4)
    cv.over(rgrad(0.46, 0.85, 0.30, '#fff0a0', '#e0501a'), ell(0.46, 0.85, 0.28, 0.06))
    cv.glow(ell(0.46, 0.84, 0.26, 0.05), '#ff8a2a', 0.10, 1.0)
    for k in (-1, 1):
        chain(cv, (0.46 + k * 0.20, 0.03), (0.46 + k * 0.09, 0.30))
    bronze = '#c8963e'
    body = taper([(0.46, 0.20), (0.46, 0.72)], 0.22, 0.14)
    S(cv, union(body, ell(0.46, 0.16, 0.05)), hgrad(lighten(bronze, 0.35), darken(bronze, 0.4), 0.34, 0.58), bv=0.04, gl=0.8, sh=0.45)
    for y, w in ((0.24, 0.12), (0.40, 0.11), (0.70, 0.085)):
        D(cv, rect(0.46 - w, y, 0.46 + w, y + 0.022), lighten(bronze, 0.15), gl=0.6)
    for k in (-1, 1):
        D(cv, ring(0.46 + k * 0.09, 0.32, 0.03, 0.025, mw(0.014, 0.006)), darken(bronze, 0.1))
    S(cv, ell(0.46, 0.725, 0.075, 0.022), '#2a1a10', bv=0.004, gl=0.2, sh=0.1)
    cv.add('#ff9a3a', blur(rect(0.36, 0.56, 0.56, 0.74), 0.04) * 0.45)
    for x, y in ((0.30, 0.70), (0.62, 0.64), (0.24, 0.60), (0.68, 0.74), (0.56, 0.56)):
        glowdot(cv, x, y, 0.008, '#ffd060', 0.9)


@tech('renaissance', thread=T)
def hz_tech_gunnery(cv):
    # Tartaglia's gunner's quadrant set in the bore, and the curved flight of the shot
    traj = bez((0.10, 0.54), (0.46, -0.14), (0.88, 0.50), 30)
    for i, (x, y) in enumerate(traj[2:-2]):
        if i % 2 == 0:
            S(cv, ell(x, y, 0.013), '#4a4448', bv=0.004, gl=0.5, sh=0.2)
    S(cv, ell(0.88, 0.52, 0.045), rgrad(0.87, 0.50, 0.06, '#7a7a80', '#202024'), bv=0.02, gl=0.8, sh=0.35)
    cx, cy, R = 0.26, 0.46, 0.34
    plate = sub(pie(cx, cy, R, 0, 90), pie(cx, cy, R * 0.62, 0, 90))
    S(cv, plate, vgrad('#f0cc6a', '#a8782a', cy, cy + R), bv=0.014, gl=0.7, sh=0.45)
    ticks = lines([((cx + R * 0.66 * math.cos(math.radians(a)), cy + R * 0.66 * math.sin(math.radians(a))),
                    (cx + R * (0.80 if i % 3 else 0.92) * math.cos(math.radians(a)), cy + R * (0.80 if i % 3 else 0.92) * math.sin(math.radians(a))))
                   for i, a in enumerate(range(6, 90, 7))], mw(0.007, 0.003))
    cv.over('#5a3a12', ticks * 0.8)
    S(cv, union(rect(cx - 0.02, cy - 0.025, cx + 0.56, cy + 0.025), rect(cx - 0.025, cy - 0.02, cx + 0.025, cy + R)), '#d8aa4e', bv=0.01, gl=0.8, sh=0.4)
    a = math.radians(52)
    bob = (cx + R * 0.86 * math.cos(a), cy + R * 0.86 * math.sin(a))
    thin(cv, line([(cx, cy), bob], mw(0.008, 0.003)), '#3a2a1a', sh=0.1)
    S(cv, poly([(bob[0] - 0.03, bob[1]), (bob[0] + 0.03, bob[1]), (bob[0], bob[1] + 0.07)]), '#5a5e66', bv=0.008, gl=0.7, sh=0.3)
    S(cv, ell(cx, cy, 0.022), '#7a5a2a', bv=0.006, gl=0.6, sh=0.1)


@tech('renaissance', thread=T)
def hz_tech_war_rockets(cv):
    # an iron-cased Mysore war rocket on its long guide stick, climbing over a fortress wall
    S(cv, union(rect(-0.02, 0.80, 0.70, 1.02), *[rect(x, 0.74, x + 0.07, 0.81) for x in np.arange(0.0, 0.66, 0.12)]), '#3a3a4a', bv=0.008, gl=0.1, sh=0.3)
    cv.over('#2a2a36', lines([((0.0, y), (0.70, y)) for y in (0.86, 0.92)], mw(0.006, 0.0025)) * 0.6)
    puffs(cv, [(0.30 - 0.06 * i, 0.60 + 0.05 * i, 0.05 + 0.012 * i) for i in range(5)], col='#e4e0d8', a=0.75)
    thin(cv, line([(0.50, 0.44), (0.08, 0.86)], mw(0.016, 0.006)), '#9a7448', sh=0.3)
    p0, p1 = (0.50, 0.44), (0.72, 0.22)
    S(cv, taper([p0, p1], 0.08, 0.08), hgrad('#7a7e86', '#2a2c32', 0.45, 0.75), bv=0.016, gl=0.7, sh=0.4)
    S(cv, poly([(0.69, 0.19), (0.75, 0.25), (0.84, 0.10)]), '#5a5e66', bv=0.01, gl=0.8, sh=0.3)
    for t in (0.3, 0.7):
        D(cv, taper([(p0[0] + (p1[0] - p0[0]) * t - 0.02, p0[1] + (p1[1] - p0[1]) * t - 0.02), (p0[0] + (p1[0] - p0[0]) * t + 0.02, p0[1] + (p1[1] - p0[1]) * t + 0.02)], 0.012, 0.012), '#9aa0a8')
    fire_jet(cv, (0.48, 0.46), (0.36, 0.58), 0.02, 0.06)


@tech('renaissance', thread=T)
def hz_tech_percussion_ignition(cv):
    # Forsyth's idea in its final form: a copper cap on the nipple, the hammer cocked above it
    S(cv, poly([(0.02, 0.52), (0.98, 0.42), (0.98, 0.74), (0.02, 0.86)]), vgrad('#8a5a32', '#4a2a16', 0.42, 0.86), bv=0.02, gl=0.4, sh=0.4)   # walnut stock
    S(cv, poly([(0.02, 0.36), (0.98, 0.28), (0.98, 0.38), (0.02, 0.46)]), vgrad('#7a8088', '#2a2c32', 0.28, 0.46), bv=0.012, gl=0.8, sh=0.35)  # barrel
    S(cv, rrect(0.18, 0.48, 0.72, 0.68, 0.06), vgrad('#c8ccd4', '#6a7078', 0.48, 0.68), bv=0.016, gl=0.8, sh=0.4)   # lock plate
    cv.over('#8a9098', lines([((0.24, 0.62), (0.40, 0.56)), ((0.46, 0.60), (0.64, 0.54))], mw(0.006, 0.0025)) * 0.6)
    S(cv, rrect(0.62, 0.30, 0.72, 0.42, 0.02), '#5a5e66', bv=0.008, gl=0.7, sh=0.3)              # drum
    S(cv, rect(0.64, 0.21, 0.70, 0.31), '#7a7e86', bv=0.006, gl=0.8, sh=0.3)                    # nipple
    S(cv, union(rect(0.615, 0.13, 0.725, 0.22), ell(0.67, 0.13, 0.055, 0.016), rect(0.60, 0.20, 0.74, 0.23)), vgrad('#f4a878', '#9a4a1e', 0.11, 0.23), bv=0.01, gl=0.9, sh=0.3)
    S(cv, taper([(0.38, 0.62), (0.38, 0.40), (0.42, 0.22), (0.50, 0.12)], 0.08, 0.06), hgrad('#d8dce2', '#5a5e66', 0.32, 0.52), bv=0.02, gl=0.85, sh=0.45)
    S(cv, taper([(0.48, 0.10), (0.38, 0.06), (0.30, 0.08)], 0.045, 0.03), '#9aa0a8', bv=0.008, gl=0.7, sh=0.3)      # spur
    S(cv, rrect(0.46, 0.05, 0.60, 0.14, 0.03), '#b8bec6', bv=0.012, gl=0.85, sh=0.4)          # hammer nose
    S(cv, ell(0.38, 0.60, 0.035), '#4a4e56', bv=0.01, gl=0.8, sh=0.2)


@tech('atomic', thread=T)
def hz_tech_solid_propellants(cv):
    # a solid booster and a slice of its propellant grain: the star-shaped bore that sets the thrust
    S(cv, union(rect(0.18, 0.24, 0.34, 0.86), poly([(0.18, 0.24), (0.26, 0.08), (0.34, 0.24)])), hgrad('#ffffff', '#9aa0a8', 0.18, 0.34), bv=0.02, gl=0.7, sh=0.45)
    for y in (0.40, 0.58, 0.74):
        D(cv, rect(0.18, y, 0.34, y + 0.018), '#c8582a')
    S(cv, poly([(0.15, 0.86), (0.37, 0.86), (0.33, 0.92), (0.19, 0.92)]), '#3a3e46', bv=0.008, gl=0.6, sh=0.3)
    cx, cy, R = 0.62, 0.46, 0.25
    S(cv, ell(cx, cy, R), hgrad('#d8dce2', '#6a7078', cx - R, cx + R), bv=0.02, gl=0.8, sh=0.45)
    S(cv, ell(cx, cy, R * 0.88), rgrad(cx - 0.05, cy - 0.06, R * 1.2, '#e08a4a', '#8a3a1a'), bv=0.02, gl=0.3, sh=0, ol=0.5)
    S(cv, star(cx, cy, R * 0.50, 6, 0.42, rot=-math.pi / 2), '#1a1010', bv=0.01, gl=0.1, sh=0, ol=0.6, depth=-1)
    cv.add('#ffb070', blur(star(cx, cy, R * 0.50, 6, 0.42, rot=-math.pi / 2), 0.02) * 0.25)


@tech('nanotech', thread=T, field='space')
def hz_tech_explosive_excavation(cv):
    # a charge opens a crater in a small asteroid; the ejecta fan out and a probe watches
    fan = blur(poly([(0.56, 0.44), (0.80, -0.02), (1.02, 0.18)]), 0.03)
    cv.over('#b89a72', fan * 0.75)
    cv.add('#fff0d0', blur(ell(0.60, 0.40, 0.06), 0.03) * 0.6)
    rock = union(ell(0.44, 0.60, 0.30, 0.24), ell(0.30, 0.52, 0.14), ell(0.58, 0.70, 0.14, 0.12), ell(0.40, 0.76, 0.16, 0.08))
    S(cv, rock, rgrad(0.34, 0.46, 0.5, '#a8a29a', '#3a3632'), bv=0.05, gl=0.3, sh=0.3)
    for x, y, r in ((0.30, 0.66, 0.05), (0.46, 0.74, 0.035), (0.24, 0.54, 0.03)):
        D(cv, ell(x, y, r, r * 0.7), '#5a544c', depth=-1)
    D(cv, ell(0.58, 0.46, 0.08, 0.06), '#2a2420', depth=-1)
    for i, (x, y, r) in enumerate(((0.66, 0.30, 0.025), (0.74, 0.18, 0.02), (0.82, 0.26, 0.018), (0.70, 0.10, 0.015), (0.86, 0.12, 0.012), (0.62, 0.20, 0.014))):
        S(cv, regpoly(x, y, r, 5, i), '#7a6e60', bv=0.006, gl=0.3, sh=0.2)
    S(cv, rect(0.14, 0.17, 0.22, 0.23), '#e0b040', bv=0.006, gl=0.8, sh=0.2)
    S(cv, union(rect(0.04, 0.185, 0.14, 0.215), rect(0.22, 0.185, 0.32, 0.215)), '#2a4fb3', bv=0.004, gl=0.7, sh=0.1)


if __name__ == '__main__':
    run('icons_r11_tech_rp', ICONS, 'r11_tech_rp', procs=4)
