"""Round 11 "Grandeur" - technology icons of thread LB (the Beacon), painter r11-art-t2.

    python icons_r11_tech_lb.py [ids] [--procs 4]      -> art/out/r11_tech_lb/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'LB'


# ------------------------------------------------------------------------------------------------ renaissance
@tech('renaissance', thread=T)
def hz_tech_street_lighting(cv):
    # a glazed iron lantern with its candle, hung on a rope across a dark cobbled street
    thin(cv, line(bez((0.0, 0.10), (0.5, 0.24), (1.0, 0.10), 20), mw(0.012, 0.005)), '#5a4a32', sh=0.3)
    cx = 0.5
    cv.glow(ell(cx, 0.52, 0.16), '#ffc860', 0.16, 0.9)
    S(cv, ring(cx, 0.19, 0.03, 0.03, mw(0.014, 0.006)), IRON, bv=0.004, gl=0.6, sh=0.2)
    S(cv, poly([(cx - 0.06, 0.24), (cx + 0.06, 0.24), (cx + 0.16, 0.32), (cx - 0.16, 0.32)]), '#1e1e22', bv=0.012, gl=0.6, sh=0.4)   # the cap
    glass = poly([(cx - 0.14, 0.33), (cx + 0.14, 0.33), (cx + 0.11, 0.68), (cx - 0.11, 0.68)])
    cv.over(rgrad(cx, 0.52, 0.2, '#fff6c0', '#e8a030'), glass)
    S(cv, union(line([(cx - 0.14, 0.33), (cx - 0.11, 0.68)], mw(0.024, 0.01)), line([(cx + 0.14, 0.33), (cx + 0.11, 0.68)], mw(0.024, 0.01)),
                line([(cx, 0.33), (cx, 0.68)], mw(0.016, 0.006)), line([(cx - 0.13, 0.50), (cx + 0.13, 0.50)], mw(0.012, 0.005))), '#1e1e22', bv=0.005, gl=0.6, sh=0.3)
    S(cv, rect(cx - 0.025, 0.54, cx - 0.005, 0.66), '#f6f0e0', bv=0.004, gl=0.4, sh=0)        # the candle (behind the bar)
    K.flame(cv, cx - 0.015, 0.545, 0.06)
    S(cv, poly([(cx - 0.12, 0.68), (cx + 0.12, 0.68), (cx + 0.07, 0.75), (cx - 0.07, 0.75)]), '#1e1e22', bv=0.01, gl=0.6, sh=0.4)
    S(cv, ell(cx, 0.77, 0.025), '#1e1e22', bv=0.006, gl=0.6, sh=0.3)
    for i in range(7):                                                           # cobbles lit below
        x = 0.12 + i * 0.11
        S(cv, ell(x, 0.90 + 0.01 * (i % 2), 0.05, 0.022), '#8a8070', bv=0.008, gl=0.4, sh=0.3)
    cv.add('#ffc860', blur(ell(0.5, 0.90, 0.30, 0.05), 0.03) * 0.4)


@tech('renaissance', thread=T)
def hz_tech_lighthouse_optics(cv):
    # the beehive lens: stacked rings of glass prisms around one lamp
    cx = 0.5
    rings = [(0.16, 0.10), (0.24, 0.13), (0.30, 0.16), (0.33, 0.20), (0.34, 0.25), (0.33, 0.30), (0.30, 0.34), (0.24, 0.37)]
    tops = [0.14 + i * 0.075 for i in range(len(rings))]
    cv.glow(ell(cx, 0.48, 0.10), '#fff2b0', 0.20, 1.0)
    for i, ((w, _), y) in enumerate(zip(rings, tops)):
        w2 = rings[i + 1][0] if i + 1 < len(rings) else w * 0.9
        m = poly([(cx - w, y), (cx + w, y), (cx + w2, y + 0.075), (cx - w2, y + 0.075)])
        S(cv, m, hgrad('#e8f6fc', '#7ab0c8', cx - w, cx + w), bv=0.012, gl=0.9, sh=0.1 if i else 0.3, ol=0.45)
        cv.add('#ffffff', line([(cx - w * 0.8, y + 0.02), (cx + w * 0.3, y + 0.02)], mw(0.008, 0.003)) * 0.5)
    S(cv, rect(cx - 0.36, 0.73, cx + 0.36, 0.80), BRASS, bv=0.012, gl=0.7, sh=0.45)
    for k in (-1, 1):
        S(cv, line([(cx + k * 0.17, 0.14), (cx + k * 0.34, 0.45), (cx + k * 0.25, 0.74)], mw(0.016, 0.006)), BRASS, bv=0.005, gl=0.7, sh=0.2)
    S(cv, union(rect(cx - 0.17, 0.10, cx + 0.17, 0.14), ell(cx, 0.10, 0.06, 0.03)), BRASS, bv=0.01, gl=0.7, sh=0.35)
    cv.glow(ell(cx, 0.48, 0.06), '#ffffff', 0.08, 1.0)
    cv.add('#fff8d8', ell(cx, 0.48, 0.07, 0.10) * 0.9)
    S(cv, rect(cx - 0.20, 0.80, cx + 0.20, 0.88), '#5a5a62', bv=0.01, gl=0.4, sh=0.4)


# ------------------------------------------------------------------------------------------------ industrial
@tech('industrial', thread=T)
def hz_tech_arc_lighting(cv):
    # two carbon rods brought point to point, a blinding arc between them
    p = (0.50, 0.46)
    for k, (a, b) in enumerate((((0.12, 0.10), (0.46, 0.42)), ((0.88, 0.82), (0.54, 0.50)))):
        S(cv, taper([a, b], 0.07, 0.035), vgrad('#3a3a40', '#141418', 0.1, 0.9), bv=0.015, gl=0.5, sh=0.4)
        hx, hy = a[0] + (b[0] - a[0]) * 0.18, a[1] + (b[1] - a[1]) * 0.18
        S(cv, rot(rect(hx - 0.07, hy - 0.05, hx + 0.07, hy + 0.05), -45 if k == 0 else -45, hx, hy), '#c8743a', bv=0.012, gl=0.8, sh=0.4)
        cv.glow(ell(b[0], b[1], 0.03), '#ff9a40', 0.04, 0.9)
    cv.glow(ell(*p, 0.10), '#ffffff', 0.18, 1.0)
    cv.glow(ell(*p, 0.05), '#c8e0ff', 0.08, 1.0)
    cv.add('#ffffff', ell(*p, 0.055))
    arcm = line([(0.46, 0.42), (0.49, 0.44), (0.48, 0.47), (0.52, 0.48), (0.54, 0.50)], mw(0.014, 0.006))
    cv.add('#ffffff', arcm)


# ------------------------------------------------------------------------------------------------ atomic
@tech('atomic', thread=T)
def hz_tech_gas_discharge_lamps(cv):
    # glowing neon tubes bent into a loop and a coil, on a dark brick wall
    cv.over('#3a2420', rect(-1, -1, 2, 2) * 0.85)
    for j, y in enumerate(np.arange(0.0, 1.0, 0.07)):
        off = 0.06 if j % 2 else 0
        cv.over('#1a100e', line([(-0.1, y), (1.1, y)], mw(0.006, 0.0025)) * 0.8)
        cv.over('#1a100e', lines([((x + off, y), (x + off, y + 0.07)) for x in np.arange(-0.06, 1.0, 0.12)], mw(0.006, 0.0025)) * 0.8)
    coil = [(0.16 + 0.60 * t + 0.07 * math.cos(t * 6 * math.pi), 0.38 + 0.10 * math.sin(t * 6 * math.pi)) for t in np.linspace(0, 1, 140)]
    loop = [(0.50 + 0.30 * math.cos(a), 0.60 + 0.16 * math.sin(a)) for a in np.linspace(0.5, 2 * math.pi + 0.2, 80)]
    for pts, col in ((loop, '#4aa0ff'), (coil, '#ff3a3a')):
        m = line(pts, mw(0.026, 0.01))
        cv.glow(m, col, 0.05, 1.0)
        cv.over(col, m * 0.9)
        cv.add('#ffffff', line(pts, mw(0.009, 0.0035)) * 0.8)
    for (x, y) in ((0.16 + 0.07, 0.38), (0.76 + 0.07, 0.38)):
        S(cv, rect(x - 0.015, y - 0.02, x + 0.015, y + 0.02), '#5a5a62', bv=0.004, gl=0.6, sh=0.3)


@tech('atomic', thread=T)
def hz_tech_laser_machining(cv):
    # a laser head cutting a glowing line through a steel plate, a shower of sparks
    plate = poly([(0.04, 0.64), (0.70, 0.54), (0.96, 0.68), (0.30, 0.80)])
    S(cv, union(plate, poly([(0.30, 0.80), (0.96, 0.68), (0.96, 0.72), (0.30, 0.85)]), poly([(0.04, 0.64), (0.30, 0.80), (0.30, 0.85), (0.04, 0.68)])), '#7a828c', bv=0.012, gl=0.6, sh=0.45)
    S(cv, plate, vgrad('#c8d0d8', '#8a929c', 0.54, 0.80), bv=0.008, gl=0.7, sh=0)
    cut = [(0.18, 0.70), (0.30, 0.66), (0.42, 0.68), (0.50, 0.64)]
    cv.glow(line(cut, mw(0.02, 0.008)), '#ff8a30', 0.03, 0.9)
    cv.over('#ffd080', line(cut, mw(0.012, 0.005)))
    hx, hy = 0.50, 0.30
    S(cv, union(rect(hx - 0.10, 0.06, hx + 0.10, 0.24), poly([(hx - 0.06, 0.24), (hx + 0.06, 0.24), (hx + 0.02, 0.34), (hx - 0.02, 0.34)])), vgrad('#d8dce2', '#6a727c', 0.06, 0.34), bv=0.015, gl=0.7, sh=0.4)
    D(cv, rect(hx - 0.07, 0.10, hx + 0.07, 0.13), '#d8302a')
    beam = line([(hx, 0.34), (0.50, 0.64)], mw(0.016, 0.006))
    cv.glow(beam, '#ff3a10', 0.04, 1.0)
    cv.over('#ff6a3a', beam)
    cv.add('#ffffff', line([(hx, 0.34), (0.50, 0.64)], mw(0.005, 0.002)) * 0.9)
    cv.glow(ell(0.50, 0.64, 0.03), '#ffffff', 0.06, 1.0)
    rng = cv.rng
    sp = []
    for i in range(16):
        a = math.radians(rng.uniform(200, 340))
        L = rng.uniform(0.06, 0.20)
        sp.append(((0.50, 0.64), (0.50 + L * math.cos(a), 0.64 + L * math.sin(a) * 0.7 + 0.03)))
    cv.add('#ffc060', lines(sp, mw(0.007, 0.003)) * 0.95)


# ------------------------------------------------------------------------------------------------ information
@tech('information', thread=T)
def hz_tech_solid_state_lighting(cv):
    # a blue light-emitting diode on its two legs, throwing a cone of light
    cx = 0.46
    cv.add('#e8f4ff', blur(poly([(cx - 0.07, 0.30), (cx + 0.07, 0.30), (cx + 0.40, -0.05), (cx - 0.40, -0.05)]), 0.04) * 0.45)
    for k, L in ((-1, 0.86), (1, 0.80)):
        S(cv, line([(cx + k * 0.05, 0.62), (cx + k * 0.05, L)], mw(0.022, 0.009)), '#c8ccd4', bv=0.004, gl=0.8, sh=0.35)
    S(cv, ell(cx, 0.62, 0.15, 0.03), '#2a5ad8', bv=0.008, gl=0.6, sh=0.35)
    body = union(rect(cx - 0.12, 0.34, cx + 0.12, 0.62), ell(cx, 0.34, 0.12, 0.12) * band(-9, 0.34))
    cv.glow(body, '#3a7aff', 0.06, 0.8)
    S(cv, body, hgrad('#a8c8ff', '#1a3ab8', cx - 0.12, cx + 0.12), bv=0.04, gl=0.9, sh=0.3, ol=0.4)
    cv.over('#d8e0f0', union(rect(cx - 0.055, 0.46, cx - 0.035, 0.60), rect(cx + 0.03, 0.44, cx + 0.06, 0.60), poly([(cx + 0.03, 0.44), (cx - 0.02, 0.42), (cx - 0.02, 0.45), (cx + 0.03, 0.47)])) * 0.6)
    cv.glow(ell(cx, 0.43, 0.03), '#ffffff', 0.05, 1.0)
    cv.add('#ffffff', ell(cx, 0.43, 0.018))


# ------------------------------------------------------------------------------------------------ transhuman
@tech('transhuman', thread=T)
def hz_tech_orbital_reflectors(cv):
    # an unfolded mirror in orbit sends a soft beam of sunlight onto a city on the night side
    K.limb(cv, 'earth', y=0.70, r=0.9)
    cv.over('#02040c', ell(0.5, 1.6, 0.9, 0.9) * 0.82)
    rng = cv.rng
    for _ in range(40):
        x, y = rng.uniform(0.05, 0.95), rng.uniform(0.74, 0.98)
        cv.add('#ffc860', ell(x, y, 0.004) * 0.7)
    cv.add('#fff4c0', blur(poly([(-0.1, 0.02), (-0.1, 0.16), (0.56, 0.36), (0.60, 0.24)]), 0.03) * 0.30)       # sunlight arriving
    cv.add('#fff0c0', blur(poly([(0.50, 0.40), (0.70, 0.32), (0.34, 0.86), (0.22, 0.84)]), 0.03) * 0.40)       # reflected onto the city
    cv.glow(ell(0.28, 0.85, 0.07, 0.022), '#ffd890', 0.05, 0.9)
    cv.add('#fff4d0', ell(0.28, 0.85, 0.055, 0.018) * 0.8)
    c = (0.66, 0.24)                                                              # the faceted mirror, tilted toward the sun
    t_ = math.radians(25)
    P = [(c[0] + 0.24 * math.cos(math.radians(a_)) * math.cos(t_) - 0.13 * math.sin(math.radians(a_)) * math.sin(t_),
          c[1] - (0.24 * math.cos(math.radians(a_)) * math.sin(t_) + 0.13 * math.sin(math.radians(a_)) * math.cos(t_))) for a_ in range(0, 360, 60)]
    S(cv, poly(P), '#c8d0e0', bv=0.006, gl=0.9, sh=0.35, ol=0.55)
    for i in range(6):
        tri = poly([c, P[i], P[(i + 1) % 6]])
        cv.over(('#ffffff', '#b8c4dc', '#e8eef8', '#9aa8c4', '#f4f8ff', '#aab6d0')[i], tri * 0.9)
    cv.over('#5a6a88', lines([(c, p) for p in P] + [(P[i], P[(i + 1) % 6]) for i in range(6)], mw(0.007, 0.003)) * 0.8)
    S(cv, ell(c[0], c[1], 0.022), '#3a4458', bv=0.006, gl=0.6, sh=0.2)


if __name__ == '__main__':
    run('icons_r11_tech_lb', ICONS, 'r11_tech_lb', procs=4)
