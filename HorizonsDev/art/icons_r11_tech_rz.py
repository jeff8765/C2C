"""Round 11 "Grandeur" - technology icons of thread RZ (the Dome), painter r11-art-t2.
hz_tech_star_catalogues is the art lead's sample scene (icons_r11_sample.py), taken over unchanged.

    python icons_r11_tech_rz.py [ids] [--procs 4]      -> art/out/r11_tech_rz/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'RZ'


def bez3(p0, p1, p2, p3, n=24):
    out = []
    for t in np.linspace(0, 1, n):
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def glowline(cv, pts, w, col, strength=0.9):
    m = line(pts, w)
    cv.glow(m, col, w * 2.5, strength)
    cv.add(col, m * 0.9)
    cv.add('#ffffff', line(pts, w * 0.35) * 0.6)


# ------------------------------------------------------------------------------------------------ classical
@tech('classical', thread=T)
def hz_tech_star_catalogues(cv):
    S(cv, ell(0.5, 0.5, 0.34), rgrad(0.45, 0.42, 0.5, '#2a3a7a', '#0a102a'), bv=0.03, gl=0.3, sh=0.45)
    S(cv, ring(0.5, 0.5, 0.34, 0.34, 0.03), BRASS, bv=0.01, gl=0.7, sh=0)
    pts = [(0.34, 0.40), (0.44, 0.33), (0.55, 0.38), (0.63, 0.30), (0.60, 0.52), (0.46, 0.60), (0.36, 0.62), (0.66, 0.64)]
    cv.over('#c8d8ff', lines([pts[0:4], [pts[3], pts[4], pts[5], pts[6]], [pts[4], pts[7]]], mw(0.008, 0.003)) * 0.6)
    for i, (x, y) in enumerate(pts):
        glowdot(cv, x, y, 0.016 if i % 3 else 0.022, '#fff6d0', 0.9)
    quill(cv, 0.74, 0.70, 0.34, ang=-50, ink=False)


# ------------------------------------------------------------------------------------------------ medieval
@tech('medieval', thread=T)
def hz_tech_naked_eye_observatories(cv):
    # the great meridian arc sunk in its trench (Samarkand, 1420s): a stone quadrant, an observer at its foot
    cx, cy = 0.16, 0.12
    band_ = sub(pie(cx, cy, 0.76, 0, 90), pie(cx, cy, 0.62, 0, 90))
    S(cv, sub(pie(cx, cy, 0.80, 0, 90), pie(cx, cy, 0.58, 0, 90)), vgrad('#c8905a', '#7a4a28', 0.1, 0.9), bv=0.02, gl=0.25, sh=0.45)
    S(cv, band_, vgrad('#f4ecd8', '#c8b898', 0.1, 0.9), bv=0.012, gl=0.5, sh=0, ol=0.4)
    for a in np.arange(3, 90, 4.5):                                         # the graduation
        r0, r1 = (0.64, 0.74) if int(a / 4.5) % 2 else (0.66, 0.72)
        cv.over('#5a3a1a', line([(cx + r0 * math.cos(math.radians(a)), cy + r0 * math.sin(math.radians(a))),
                                 (cx + r1 * math.cos(math.radians(a)), cy + r1 * math.sin(math.radians(a)))], mw(0.006, 0.0025)) * 0.8)
    cv.over('#8a6a3a', lines([((cx + 0.58 * math.cos(math.radians(a)), cy + 0.58 * math.sin(math.radians(a))),
                               (cx + 0.80 * math.cos(math.radians(a)), cy + 0.80 * math.sin(math.radians(a)))) for a in (30, 60)], mw(0.008, 0.003)) * 0.6)
    for (x, y, r) in ((0.30, 0.30, 0.035), (0.44, 0.20, 0.025), (0.22, 0.46, 0.022), (0.50, 0.40, 0.02)):
        S(cv, star(x, y, r, 5, 0.45), '#e8b030', bv=0.005, gl=0.7, sh=0.2)
    person(cv, 0.38, 0.86, 0.26, d=-1, pose='raise', coat='#2a5a8a', head='turban', headc='#f2ece0')


# ------------------------------------------------------------------------------------------------ renaissance
@tech('renaissance', thread=T)
def hz_tech_celestial_mechanics(cv):
    # a brass orrery: the sun at the centre, planets on their arms, one orbit drawn as a true ellipse
    cx, cy = 0.50, 0.44
    S(cv, union(rect(0.47, cy, 0.53, 0.80), poly([(0.30, 0.86), (0.70, 0.86), (0.60, 0.78), (0.40, 0.78)])), vgrad('#e8c060', '#8a6020', 0.44, 0.86), bv=0.012, gl=0.7, sh=0.4)
    S(cv, ell(0.5, 0.80, 0.20, 0.04), '#2a5a3a', bv=0.01, gl=0.4, sh=0.3)
    cv.over('#ffffff', ring(cx + 0.03, cy, 0.38, 0.13, mw(0.008, 0.003)) * 0.9)
    for (r, a, pr, col) in ((0.12, 200, 0.022, '#c8a888'), (0.20, 330, 0.03, '#e8c890'), (0.28, 120, 0.032, '#5a8ad0'), (0.36, 20, 0.028, '#d8603a')):
        px, py = cx + r * math.cos(math.radians(a)), cy + r * 0.34 * math.sin(math.radians(a))
        S(cv, line([(cx, cy), (px, py), (px, py - 0.10)], mw(0.012, 0.005)), BRASS, bv=0.004, gl=0.8, sh=0.25)
        S(cv, ell(px, py - 0.10, pr), rgrad(px - pr * 0.4, py - 0.10 - pr * 0.4, pr * 2, lighten(col, 0.4), darken(col, 0.3)), bv=pr * 0.5, gl=0.8, sh=0.35)
    S(cv, ell(cx, cy - 0.04, 0.075), rgrad(cx - 0.025, cy - 0.07, 0.12, '#fff8c0', '#d88a10'), bv=0.03, gl=0.9, sh=0.4)
    cv.glow(ell(cx, cy - 0.04, 0.07), '#ffd060', 0.05, 0.5)


# ------------------------------------------------------------------------------------------------ industrial
@tech('industrial', thread=T)
def hz_tech_astrophotography(cv):
    # a glass photographic plate held to the light: stars as black dots, the faint smudge of a spiral nebula
    P = [(0.18, 0.20), (0.76, 0.12), (0.84, 0.70), (0.26, 0.80)]
    S(cv, poly([(x + (0.5 - x) * -0.06, y + (0.46 - y) * -0.06) for x, y in P]), '#6a5038', bv=0.015, gl=0.4, sh=0.45)     # the plate holder
    plate = poly(P)
    S(cv, plate, vgrad('#e8ecee', '#a8b0b6', 0.12, 0.80), bv=0.01, gl=0.9, sh=0, ol=0.5)
    rng = cv.rng
    for _ in range(70):
        u, v = rng.random(), rng.random()
        x = P[0][0] + (P[1][0] - P[0][0]) * u + (P[3][0] - P[0][0]) * v
        y = P[0][1] + (P[1][1] - P[0][1]) * u + (P[3][1] - P[0][1]) * v
        r = 0.003 + 0.009 * rng.random() ** 3
        cv.over('#141418', ell(x, y, r) * 0.9)
    gx, gy = 0.50, 0.46
    for k in range(2):                                                       # the spiral nebula, a negative smudge
        pts = [(gx + 0.012 * t * math.cos(t + k * math.pi), gy + 0.008 * t * math.sin(t + k * math.pi)) for t in np.linspace(0.5, 9, 40)]
        cv.over('#30343a', blur(line(pts, mw(0.022, 0.009)), 0.012) * 0.7)
    cv.over('#202428', blur(ell(gx, gy, 0.035, 0.025), 0.01))
    cv.add('#ffffff', poly([(0.20, 0.22), (0.40, 0.19), (0.30, 0.50), (0.24, 0.52)]) * plate * 0.25)


# ------------------------------------------------------------------------------------------------ atomic
@tech('atomic', field='space', thread=T)
def hz_tech_heliophysics(cv):
    # the Sun's limb with a looping prominence and the streamers of the corona, as a coronagraph shows it
    cx, cy, r = 0.40, 0.60, 0.34
    for a in range(0, 360, 20):
        L = r * (1.45 + 0.35 * ((a // 20) % 3 == 0))
        cv.add('#ffc890', blur(poly([(cx + r * 0.9 * math.cos(math.radians(a - 7)), cy + r * 0.9 * math.sin(math.radians(a - 7))),
                                     (cx + L * math.cos(math.radians(a)), cy + L * math.sin(math.radians(a))),
                                     (cx + r * 0.9 * math.cos(math.radians(a + 7)), cy + r * 0.9 * math.sin(math.radians(a + 7)))]), 0.025) * 0.45)
    cv.glow(ell(cx, cy, r), '#ffa040', 0.16, 1.0)
    feet = [math.radians(-75), math.radians(-25)]
    p0 = (cx + r * 0.97 * math.cos(feet[0]), cy + r * 0.97 * math.sin(feet[0]))
    p1 = (cx + r * 0.97 * math.cos(feet[1]), cy + r * 0.97 * math.sin(feet[1]))
    loop = bez3(p0, (p0[0] + 0.02, p0[1] - 0.26), (p1[0] + 0.24, p1[1] - 0.12), p1, 30)
    cv.glow(line(loop, mw(0.07, 0.03)), '#ff4010', 0.06, 1.0)
    cv.over('#ff6a2a', line(loop, mw(0.05, 0.02)) * 0.95)
    cv.add('#ffd0a0', line(loop, mw(0.018, 0.007)) * 0.8)
    cv.over(rgrad(cx - 0.04, cy - 0.05, r * 1.15, '#fff2a0', '#e85a10', power=1.1), ell(cx, cy, r))
    gran = noise(cv.rng, 60, 1)
    cv.mul(ell(cx, cy, r * 0.98) * np.clip(gran - 0.6, 0, 1), 0.25)
    cv.mul(ring(cx, cy, r * 0.93, r * 0.93, r * 0.12), 0.15)


@tech('atomic', field='space', thread=T)
def hz_tech_space_telescopes(cv):
    # a telescope above the air: the silver tube, its aperture door open, two solar wings, the Earth below
    K.limb(cv, 'earth', y=0.88, r=0.9)
    ang = 22
    for k in (-1, 1):
        solar_wing(cv, 0.47 + k * 0.05, 0.50 + k * 0.17, 0.36, 0.10, ang - 90 + 90)
    module_cyl(cv, 0.47, 0.46, 0.66, 0.10, ang, col='#d8dce2', band_='#8a6a2a', windows=False)
    ex, ey = 0.47 + 0.33 * math.cos(math.radians(ang)), 0.46 - 0.33 * math.sin(math.radians(ang))
    D(cv, rot(ell(ex, ey, 0.025, 0.095), ang, ex, ey), '#141420')
    dx, dy = ex + 0.06, ey - 0.07
    S(cv, rot(ell(dx, dy, 0.025, 0.10), ang - 50, dx, dy), '#e8ecf0', bv=0.008, gl=0.7, sh=0.3)       # the door, swung open
    bx, by = 0.47 - 0.30 * math.cos(math.radians(ang)), 0.46 + 0.30 * math.sin(math.radians(ang))
    S(cv, rot(rect(bx - 0.06, by - 0.11, bx + 0.06, by + 0.11), ang, bx, by), rgrad(bx - 0.02, by - 0.04, 0.14, '#ffe08a', '#a8741a'), bv=0.012, gl=0.9, sh=0.3)


# ------------------------------------------------------------------------------------------------ information
@tech('information', thread=T)
def hz_tech_multi_messenger_astronomy(cv):
    # one event seen three ways: a gravitational wave, a stream of neutrinos and a ray of light meet at one point
    px, py = 0.40, 0.32
    wave = [(px + (0.88 - px) * t, py + (0.44 - py) * t + 0.035 * math.sin(t * 26) * (1 - t * 0.4)) for t in np.linspace(0.08, 1, 80)]
    glowline(cv, wave, mw(0.014, 0.006), '#b070ff')
    for t in np.linspace(0.12, 1.0, 10):
        x, y = px + (0.60 - px) * t, py + (0.92 - py) * t
        cv.glow(ell(x, y, 0.014), '#50f090', 0.02, 0.9)
        cv.add('#c8ffd8', ell(x, y, 0.012))
    cv.glow(line([(px, py), (0.08, 0.86)], mw(0.014, 0.006)), '#ffc020', 0.03, 0.9)
    cv.over('#ffd040', line([(px, py), (0.08, 0.86)], mw(0.012, 0.005)))
    cv.glow(ell(px, py, 0.08), '#ffffff', 0.12, 1.0)
    cv.add('#ffffff', star(px, py, 0.13, 4, 0.12, rot=0.0) * 0.9)
    cv.add('#ffffff', star(px, py, 0.07, 4, 0.2, rot=math.pi / 4) * 0.7)
    cv.add('#ffffff', ell(px, py, 0.03))


# ------------------------------------------------------------------------------------------------ stellar
@tech('stellar', thread=T, neb='#2a3a7a')
def hz_tech_hypertelescopes(cv):
    # a dish kilometres wide made of free-flying mirrors, every beam converging on the focal craft
    fx, fy = 0.50, 0.17
    mirrors = []
    for r, n in ((0.0, 1), (0.14, 8), (0.27, 14), (0.38, 18)):
        for i in range(n):
            a = 2 * math.pi * i / max(n, 1) + r
            mirrors.append((0.5 + r * math.cos(a), 0.70 + r * 0.32 * math.sin(a) - (r ** 2) * 0.55))
    mirrors.sort(key=lambda p: p[1])
    for (x, y) in mirrors:
        cv.add('#d8ecff', line([(x, y), (fx, fy + 0.03)], mw(0.006, 0.0025)) * 0.55)
    for (x, y) in mirrors:
        if x > 0.74 and y > 0.74:
            continue
        cv.glow(ell(x, y, 0.03, 0.013), '#a8d0ff', 0.02, 0.5)
        S(cv, ell(x, y, 0.034, 0.014), vgrad('#ffffff', '#a8b8d8', y - 0.014, y + 0.014), bv=0.006, gl=0.9, sh=0, ol=0.5)
    cv.glow(ell(fx, fy + 0.03, 0.03), '#ffffff', 0.05, 0.9)
    S(cv, union(rect(fx - 0.04, fy - 0.03, fx + 0.04, fy + 0.04), ell(fx, fy + 0.04, 0.04, 0.012)), '#d8dce4', bv=0.01, gl=0.7, sh=0.3)
    for k in (-1, 1):
        S(cv, rect(fx + min(k * 0.05, k * 0.15), fy - 0.01, fx + max(k * 0.05, k * 0.15), fy + 0.02), '#2a4fb3', bv=0.004, gl=0.6, sh=0.2)


if __name__ == '__main__':
    run('icons_r11_tech_rz', ICONS, 'r11_tech_rz', procs=4)
