"""Round 11 "Grandeur" - technology icons of thread RV (the Screen), painter r11-art-t2.

    python icons_r11_tech_rv.py [ids] [--procs 4]      -> art/out/r11_tech_rv/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'RV'


def box3(cv, x0, y0, w, h, d, col, top=None, side=None, gl=0.3):
    """a box in three-quarter view: front face (x0, y0, w, h), depth d up and to the right; returns the masks"""
    front = rect(x0, y0, x0 + w, y0 + h)
    topm = poly([(x0, y0), (x0 + d, y0 - d * 0.7), (x0 + w + d, y0 - d * 0.7), (x0 + w, y0)])
    sidem = poly([(x0 + w, y0), (x0 + w + d, y0 - d * 0.7), (x0 + w + d, y0 + h - d * 0.7), (x0 + w, y0 + h)])
    S(cv, union(front, topm, sidem), col, bv=0.012, gl=gl, sh=0.45)
    S(cv, topm, top or lighten(col, 0.15), bv=0.008, gl=gl, sh=0)
    S(cv, sidem, side or darken(col, 0.2), bv=0.008, gl=gl, sh=0)
    return front, topm, sidem


# ------------------------------------------------------------------------------------------------ medieval
@tech('medieval', thread=T)
def hz_tech_camera_obscura(cv):
    # art fix pass (the inverted picture was tiny): the camera obscura as a diagram - a sunlit tree outside, a dark
    # chamber with a pinhole, two rays crossing at the hole, and the tree large and UPSIDE DOWN on the back wall
    cv.add('#fff4c0', blur(ell(0.06, 0.12, 0.16), 0.06) * 0.6)                          # the sun
    S(cv, rect(0.02, 0.70, 0.36, 0.74), '#7a9a4a', bv=0.004, sh=0.2)                    # the ground outside
    S(cv, rect(0.155, 0.52, 0.185, 0.71), '#6a4424', bv=0.004, sh=0.3)                  # the tree outside, upright
    S(cv, union(ell(0.17, 0.42, 0.09, 0.10), ell(0.12, 0.48, 0.06, 0.06), ell(0.22, 0.48, 0.06, 0.06)), vgrad('#6ab04a', '#2a6a2a', 0.32, 0.54), bv=0.02, gl=0.3, sh=0.3)
    room = rect(0.40, 0.16, 0.90, 0.76)                                                 # the dark chamber in section
    S(cv, sub(room, rect(0.44, 0.20, 0.86, 0.72)), vgrad('#6a4428', '#3a2414', 0.16, 0.76), bv=0.01, gl=0.3, sh=0.45)
    cv.over('#141018', rect(0.44, 0.20, 0.86, 0.72))
    cv.over('#d8c8a0', rect(0.40, 0.445, 0.44, 0.475))                                  # the pinhole
    S(cv, rect(0.78, 0.22, 0.85, 0.70), vgrad('#f4f0e4', '#d8d0bc', 0.22, 0.70), bv=0.004, gl=0.2, sh=0, ol=0.3)   # the screen
    sx = 0.815                                                                          # the projected tree, inverted
    S(cv, rect(sx - 0.012, 0.25, sx + 0.012, 0.38), '#7a5434', bv=0.003, sh=0, ol=0.3)
    S(cv, union(ell(sx, 0.51, 0.035, 0.13), ell(sx - 0.01, 0.45, 0.03, 0.07), ell(sx + 0.01, 0.45, 0.03, 0.07)) * rect(0.78, 0.22, 0.85, 0.70), vgrad('#3a7a32', '#7ac05a', 0.38, 0.66), bv=0.006, gl=0.2, sh=0, ol=0.3)
    ray = '#ffe890'
    for (ax, ay), (bx, by) in (((0.17, 0.32), (0.78, 0.62)), ((0.17, 0.71), (0.78, 0.27))):
        m = line([(ax, ay), (0.42, 0.46), (bx, by)], mw(0.010, 0.004))
        cv.glow(m, ray, 0.02, 0.6)
        cv.over(ray, m * 0.95)


# ------------------------------------------------------------------------------------------------ renaissance
@tech('renaissance', thread=T)
def hz_tech_magic_lantern(cv):
    # a brass magic lantern throwing a painted glass picture of a ship onto a dark wall
    S(cv, rect(0.56, 0.10, 0.94, 0.80), '#1e2440', bv=0.01, gl=0.2, sh=0.4)
    cv.add('#fff0b0', blur(poly([(0.36, 0.52), (0.62, 0.20), (0.92, 0.22), (0.92, 0.66), (0.62, 0.66), (0.36, 0.60)]), 0.02) * 0.35)
    cv.over('#fff2c0', ell(0.76, 0.44, 0.15, 0.20) * rect(0.56, 0, 1, 1))
    cv.glow(ell(0.76, 0.44, 0.15, 0.20), '#ffe080', 0.05, 0.6)
    cv.over('#2a3a6a', union(poly([(0.66, 0.52), (0.86, 0.52), (0.82, 0.58), (0.70, 0.58)]), rect(0.755, 0.30, 0.765, 0.52)))      # the painted ship
    cv.over('#c8402a', union(poly([(0.70, 0.33), (0.75, 0.33), (0.75, 0.48), (0.68, 0.48)]), poly([(0.77, 0.32), (0.84, 0.36), (0.84, 0.48), (0.77, 0.48)])))
    cv.over('#4a7ac8', band(0.58, 0.62) * ell(0.76, 0.44, 0.15, 0.20))
    body = union(rect(0.12, 0.46, 0.36, 0.78), ell(0.24, 0.46, 0.12, 0.04))
    S(cv, body, hgrad('#f0d070', '#8a5a18', 0.12, 0.36), bv=0.02, gl=0.8, sh=0.45)
    S(cv, union(rect(0.20, 0.24, 0.28, 0.46), poly([(0.17, 0.24), (0.31, 0.24), (0.24, 0.18)])), hgrad('#f0d070', '#8a5a18', 0.17, 0.31), bv=0.01, gl=0.7, sh=0.35)   # chimney
    S(cv, union(rect(0.36, 0.52, 0.46, 0.62), ell(0.46, 0.57, 0.02, 0.05)), '#c8963a', bv=0.01, gl=0.7, sh=0.35)                       # the lens tube
    S(cv, ell(0.46, 0.57, 0.016, 0.042), '#fff8d0', bv=0.004, gl=0.9, sh=0)
    S(cv, rect(0.28, 0.58, 0.42, 0.61), '#7a4a1a', bv=0.004, gl=0.4, sh=0.2)
    S(cv, rect(0.10, 0.78, 0.38, 0.84), '#6a4422', bv=0.01, gl=0.4, sh=0.4)
    cv.glow(ell(0.24, 0.62, 0.05), '#ffd060', 0.03, 0.5)
    D(cv, ell(0.24, 0.62, 0.04, 0.05), '#ffe8a0')


# ------------------------------------------------------------------------------------------------ industrial
@tech('industrial', thread=T)
def hz_tech_documentary_film(cv):
    # a hand-cranked wooden film camera on its tripod, the exposed film curling away
    for (bx, by) in ((0.22, 0.88), (0.46, 0.90), (0.62, 0.88)):
        S(cv, line([(0.42, 0.60), (bx, by)], mw(0.022, 0.009)), '#7a5030', bv=0.006, gl=0.4, sh=0.35)
    front, topm, side = box3(cv, 0.22, 0.38, 0.32, 0.22, 0.10, '#9a6a3a', top='#b07a46', side='#7a5030')
    for x in (0.30, 0.48):                                                    # the two magazines on top
        S(cv, ell(x + 0.03, 0.22, 0.09), '#5a3a20', bv=0.02, gl=0.5, sh=0.4)
        S(cv, ell(x + 0.03, 0.22, 0.03), '#c8a060', bv=0.008, gl=0.6, sh=0.2)
    S(cv, union(rect(0.12, 0.44, 0.22, 0.54), ell(0.12, 0.49, 0.02, 0.05)), '#2a2a2e', bv=0.01, gl=0.7, sh=0.35)     # lens
    S(cv, ell(0.12, 0.49, 0.016, 0.04), '#6a8aa8', bv=0.004, gl=0.9, sh=0)
    S(cv, line([(0.60, 0.46), (0.66, 0.46), (0.68, 0.54)], mw(0.016, 0.006)), '#3a3a40', bv=0.004, gl=0.6, sh=0.3)    # the crank
    S(cv, ell(0.69, 0.56, 0.022), '#c8a060', bv=0.006, gl=0.6, sh=0.2)
    strip = bez((0.56, 0.62), (0.96, 0.60), (0.80, 0.84), 24)
    S(cv, line(strip, mw(0.07, 0.028)), '#1a1a1e', bv=0.006, gl=0.6, sh=0.35)
    for i, (x, y) in enumerate(strip[2:-2:3]):
        cv.over('#c8c0a8', rect(x - 0.016, y - 0.016, x + 0.016, y + 0.016) * 0.8)


# ------------------------------------------------------------------------------------------------ atomic
@tech('atomic', thread=T)
def hz_tech_videotape(cv):
    # a video cassette: two white reels behind its window, a loop of brown tape spilling out
    S(cv, rrect(0.10, 0.22, 0.90, 0.70, 0.03), vgrad('#3a3a42', '#141418', 0.22, 0.70), bv=0.015, gl=0.5, sh=0.45)
    S(cv, rrect(0.24, 0.32, 0.76, 0.52, 0.02), '#5a6470', bv=0.006, gl=0.8, sh=0, ol=0.5, depth=-1)
    for x in (0.36, 0.64):
        S(cv, ell(x, 0.42, 0.085), '#5a3a22', bv=0.006, gl=0.3, sh=0)
        S(cv, ell(x, 0.42, 0.05), '#f4f4f0', bv=0.012, gl=0.7, sh=0.2)
        cv.over('#1a1a1e', union(*[rot(rect(x - 0.008, 0.38, x + 0.008, 0.46), a, x, 0.42) for a in (0, 60, 120)]))
    cv.add('#ffffff', poly([(0.26, 0.33), (0.40, 0.33), (0.32, 0.51), (0.26, 0.51)]) * 0.18)
    D(cv, rect(0.22, 0.58, 0.78, 0.66), '#e8e4d8')
    loop = bez((0.30, 0.70), (0.10, 1.00), (0.50, 0.84), 24) + bez((0.50, 0.84), (0.70, 0.74), (0.62, 0.70), 12)
    S(cv, line(loop, mw(0.022, 0.009)), '#6a3a1a', bv=0.004, gl=0.7, sh=0.3)


@tech('atomic', field='space', thread=T)
def hz_tech_overview_imagery(cv):
    # Earthrise: the blue and white world coming up over the grey curve of the Moon
    K.planet(cv, 0.50, 0.44, 0.22, 'earth')
    cv.over('#020308', ell(0.50, 0.44, 0.226) * (1 - blur(ell(0.36, 0.40, 0.25), 0.03)) * 0.92)          # the night side
    K.limb(cv, 'moon', y=0.74, r=0.9)


@tech('atomic', thread=T)
def hz_tech_digital_imaging(cv):
    # a picture made of pixels - an eye - beside the image-sensor chip that took it
    n, x0, y0, c = 10, 0.09, 0.12, 0.05
    for j in range(n):
        for i in range(n):
            u, v = (i + 0.5) / n - 0.5, (j + 0.5) / n - 0.5
            r = math.hypot(u, v * 1.0)
            if (u / 0.48) ** 2 + (v / 0.26) ** 2 > 1:
                col = ('#f0c8a0', '#e8b890')[(i + j) % 2]
            elif r < 0.09:
                col = '#101014'
            elif r < 0.22:
                col = ('#2a7ad8', '#3a9aff', '#1a5ab0')[(i * 3 + j) % 3]
            else:
                col = '#f8f8f4'
            S(cv, rect(x0 + i * c, y0 + j * c, x0 + (i + 1) * c - 0.004, y0 + (j + 1) * c - 0.004), col, bv=0.003, gl=0.4, sh=0, ol=0.3)
    S(cv, rect(0.56, 0.56, 0.84, 0.74), '#c8ccd4', bv=0.012, gl=0.8, sh=0.45)
    S(cv, rect(0.60, 0.59, 0.80, 0.71), '#3a2a6a', bv=0.006, gl=0.9, sh=0, ol=0.5)
    cv.over('#7a6ac8', lines([((x, 0.59), (x, 0.71)) for x in np.arange(0.62, 0.80, 0.02)], mw(0.004, 0.0015)) * 0.5)
    cv.over('#e8c050', union(*[rect(0.55, y, 0.57, y + 0.012) for y in np.arange(0.58, 0.73, 0.03)] + [rect(0.83, y, 0.85, y + 0.012) for y in np.arange(0.58, 0.73, 0.03)]))


# ------------------------------------------------------------------------------------------------ information
@tech('information', thread=T)
def hz_tech_volumetric_capture(cv):
    # a ring of cameras on a geodesic frame around a performer, rebuilt as a cloud of points of light
    cx, cy = 0.5, 0.52
    nodes = []
    for r, n, off in ((0.40, 10, 0), (0.30, 8, 0.2)):
        for i in range(n):
            a = 2 * math.pi * i / n + off
            nodes.append((cx + r * math.cos(a), cy + r * 0.92 * math.sin(a)))
    edges = [(nodes[i], nodes[(i + 1) % 10]) for i in range(10)] + [(nodes[10 + i], nodes[10 + (i + 1) % 8]) for i in range(8)]
    edges += [(nodes[10 + i], nodes[int(round(i * 10 / 8)) % 10]) for i in range(8)] + [(nodes[10 + i], nodes[int(round(i * 10 / 8 + 1)) % 10]) for i in range(8)]
    S(cv, lines(edges, mw(0.01, 0.004)), '#3a4250', bv=0.003, gl=0.5, sh=0.2, ol=0.4)
    for (x, y) in nodes:
        if x > 0.74 and y > 0.74:
            continue
        S(cv, rect(x - 0.02, y - 0.015, x + 0.02, y + 0.015), '#1a1c22', bv=0.004, gl=0.6, sh=0.2)
        glowdot(cv, x, y, 0.008, '#e8f8ff', 0.6)
    pts = []
    for t in np.linspace(0, 2 * math.pi, 14, endpoint=False):
        pts.append((0.5 + 0.045 * math.cos(t), 0.31 + 0.05 * math.sin(t)))
    for seg in (((0.5, 0.37), (0.5, 0.58)), ((0.5, 0.40), (0.40, 0.52)), ((0.5, 0.40), (0.61, 0.48)), ((0.61, 0.48), (0.66, 0.40)),
                ((0.40, 0.52), (0.38, 0.60)), ((0.5, 0.58), (0.44, 0.72)), ((0.44, 0.72), (0.43, 0.84)), ((0.5, 0.58), (0.56, 0.72)), ((0.56, 0.72), (0.58, 0.84))):
        (xa, ya), (xb, yb) = seg
        for t in np.linspace(0, 1, 6):
            pts.append((xa + (xb - xa) * t, ya + (yb - ya) * t))
    m = union(*[ell(x, y, 0.009) for x, y in pts])
    cv.glow(m, '#40e0ff', 0.03, 0.9)
    cv.add('#c8f8ff', m)


if __name__ == '__main__':
    run('icons_r11_tech_rv', ICONS, 'r11_tech_rv', procs=4)
