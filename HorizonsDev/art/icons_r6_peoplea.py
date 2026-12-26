"""Horizons round 6 "Atlas", batch AP (Peoples I): nine leader portraits and eight civilization emblems.

Every leader is painted in the art of his or her own culture (as round 2 did): Dong Ho and Hang Trong woodblock
prints (Vietnam), East Javanese temple relief (Majapahit), Chola temple fresco, Meroitic sandstone relief, Arabic
manuscript painting in a Kilwa coral-stone niche, Kongo prestige sculpture on raffia cloth, Phoenician carved ivory,
Hellenistic-Armenian coinage.  Portraits render in PAINT_MODE=portrait (352 x 452, visible x 0.11 .. 0.89); the
civilizations render in PAINT_MODE=flag (white emblem on black) and PAINT_MODE=icon (the 64 px civilization button).
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paint import *            # Canvas, masks, gradients, fin, WIDE, XMIN, XMAX, MODE ...
from icons_r2_ld import (polys, dots, strokes, brush, cr, tf, mirror, sym, arcpts, sdist, edge, inner_edge, grow,
                         almond, profile_pts, threeq_pts, front_pts, plaster, relief, groove, pf, soft_model,
                         brush_pts, frame_rect, XL, XR, VX0, VX1)
import kit_people as KP


# ====================================================================== shared helpers
def P2U(px, py):
    """352 x 452 picture pixel -> normalised unit (for button crops)."""
    return VX0 + px / 452.0, py / 452.0


def kline(cv, m, w=0.0055, col='#1b1714', a=1.0):
    """Woodblock key-block outline of a mask."""
    cv.over(col, edge(m, w) * a)


def blockfill(cv, m, col, mot, reg=(0.0, 0.0)):
    """Flat woodblock colour: mottled ink coverage and a hair of misregistration."""
    mm = shift(m, reg[0], reg[1]) if (reg[0] or reg[1]) else m
    cv.over(col, mm * mot)


def spiral(cx, cy, r, turns=1.6, flip=False, ang=0.0, tail=0.0, n=60):
    """Spiral polyline from the centre outwards (cloud scroll); optional straight-ish tail."""
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        a = math.radians(ang) + t * turns * 2 * math.pi * (-1 if flip else 1)
        rr = r * (0.12 + 0.88 * t)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    if tail:
        x, y = pts[-1]
        a = math.radians(ang) + turns * 2 * math.pi * (-1 if flip else 1) + (-1 if flip else 1) * math.pi / 2
        pts.append((x + tail * math.cos(a), y + tail * math.sin(a)))
    return pts


def eye3(cv, ex, ey, w, h, ol='#1a120c', white='#f6efe0', iris='#2a1a10', tilt=0.0, lid=True, lw=0.0022, look=0.0):
    """Painted almond eye with iris and upper lid line."""
    ep = almond(ex, ey, w, h, tilt=tilt)
    cv.flat(poly(ep), white)
    cv.flat(ell(ex + look * w, ey + h * 0.05, h * 0.75) * poly(ep), iris)
    if lid:
        cv.over(ol, brush(ep[:len(ep) // 2 + 1], lw * 1.6, 0.4))
    cv.over(ol, strokes([ep], lw * 0.6, closed=True))


# ====================================================================== 1. TRUNG TRAC - Dong Ho woodblock print
def hz_trung_trac():
    cv = Canvas(6101)
    rng = cv.rng
    PAPER, BLACK = '#f1e6cf', '#1c1915'
    RED, YEL, GRN, IND = '#c8432a', '#e7b631', '#2f6b45', '#2e3f6c'
    GREY, GREYD, SKIN, PINK = '#8f8d88', '#6c6b68', '#f3dfc4', '#e79a86'
    mot = np.clip(0.80 + 0.32 * noise(rng, 45, 3), 0, 1)          # uneven ink take of the hand-pressed blocks
    # --- do paper coated with diep (crushed shell): warm white, fibres and a faint shimmer
    cv.fill(PAPER)
    fib = noise(rng, 120, 2)
    cv.img = np.clip(cv.img * (0.96 + 0.06 * fib[..., None]), 0, 1)
    sp = np.clip((noise(rng, 220, 1) - 0.72) * 6, 0, 1)
    cv.add('#fff8ec', sp * 0.35)
    fl = [[(x, y), (x + 0.02 * (rng.random() - 0.5), y + 0.012)] for x, y in
          zip(VX0 + rng.random(90) * (VX1 - VX0), rng.random(90))]
    cv.over('#c9b48c', strokes(fl, 0.0012) * 0.35)

    def part(m, col, w=0.0055, reg=(0.0012, -0.001)):
        blockfill(cv, m, col, mot, reg)
        kline(cv, m, w, BLACK)

    # --- ground: tufts of grass and two flowers printed in green
    tufts = []
    for x in np.linspace(VX0 + 0.06, VX1 - 0.06, 9):
        y = 0.935 + 0.006 * math.sin(x * 40)
        for a in (-35, -12, 12, 35):
            tufts.append(cr([(x, y), (x + 0.012 * math.sin(math.radians(a)), y - 0.016), (x + 0.025 * math.sin(math.radians(a)), y - 0.028)], 3, closed=False))
    cv.over(GRN, strokes(tufts, 0.004) * mot)
    # --- war banner on its pole behind her
    pole = rect(0.704, 0.05, 0.716, 0.63)
    ban = poly(cr([(0.716, 0.065), (0.78, 0.058), (0.845, 0.07), (0.84, 0.17), (0.848, 0.27), (0.842, 0.37),
                   (0.78, 0.36), (0.716, 0.37)], 4))
    teeth = []
    for k in range(13):
        y = 0.075 + k * 0.023
        teeth.append([(0.842, y), (0.866, y + 0.0115), (0.842, y + 0.023)])
    for k in range(5):
        x = 0.722 + k * 0.024
        teeth.append([(x, 0.368), (x + 0.012, 0.392), (x + 0.024, 0.368)])
    tm = polys(teeth)
    part(tm, YEL, 0.004)
    part(ban, RED)
    inner = poly(cr([(0.735, 0.09), (0.825, 0.09), (0.822, 0.35), (0.735, 0.35)], 2))
    kline(cv, inner, 0.003, BLACK)
    # flaming pearl roundel on the banner (a printed device, no characters)
    part(ell(0.78, 0.22, 0.026), YEL, 0.004)
    fl2 = []
    for k in range(8):
        a = k * math.pi / 4
        fl2.append([(0.78 + 0.03 * math.cos(a - 0.2), 0.22 + 0.03 * math.sin(a - 0.2)),
                    (0.78 + 0.05 * math.cos(a), 0.22 + 0.05 * math.sin(a)),
                    (0.78 + 0.03 * math.cos(a + 0.2), 0.22 + 0.03 * math.sin(a + 0.2))])
    part(polys(fl2), YEL, 0.0035)
    cv.over(RED, ell(0.78, 0.22, 0.011) * mot)
    part(pole, '#5a3a22', 0.004)
    part(poly([(0.71, 0.018), (0.722, 0.05), (0.698, 0.05)]), YEL, 0.0035)
    # --- the elephant, walking to the left
    lfar = union(rrect(0.445, 0.79, 0.50, 0.935, 0.012), rrect(0.615, 0.79, 0.67, 0.935, 0.012))
    part(lfar, GREYD)
    body = poly(cr([(0.40, 0.64), (0.52, 0.595), (0.66, 0.595), (0.765, 0.625), (0.825, 0.69), (0.835, 0.775),
                    (0.80, 0.84), (0.70, 0.865), (0.52, 0.865), (0.40, 0.84)], 5))
    tail = brush([(0.828, 0.71), (0.85, 0.77), (0.852, 0.83)], 0.012, 0.6)
    part(tail, GREY, 0.004)
    part(poly(cr([(0.84, 0.82), (0.862, 0.835), (0.856, 0.87), (0.842, 0.86)], 3)), BLACK, 0.002)
    trunk = poly(brush_pts([(0.215, 0.70), (0.19, 0.78), (0.185, 0.85), (0.20, 0.895), (0.228, 0.905), (0.245, 0.885)],
                           0.06, 0.35))
    head = poly(cr([(0.41, 0.60), (0.33, 0.555), (0.255, 0.555), (0.20, 0.60), (0.185, 0.68), (0.205, 0.755),
                    (0.26, 0.79), (0.34, 0.805), (0.42, 0.80)], 5))
    lnear = union(rrect(0.36, 0.78, 0.435, 0.945, 0.014), rrect(0.69, 0.78, 0.765, 0.945, 0.014))
    part(lnear, GREY)
    part(body, GREY)
    part(trunk, GREY)
    part(head, GREY)
    # trunk wrinkles, toenails, eye, ear, tusk
    wr = [[(0.175 + 0.004 * k, 0.75 + k * 0.025), (0.215 + 0.004 * k, 0.755 + k * 0.025)] for k in range(5)]
    cv.over(BLACK, strokes(wr, 0.0028) * trunk)
    nails = []
    for x0 in (0.36, 0.69, 0.445, 0.615):
        w_ = 0.075 if x0 in (0.36, 0.69) else 0.055
        yb = 0.945 if x0 in (0.36, 0.69) else 0.935
        for k in range(3):
            xc = x0 + w_ * (0.2 + 0.3 * k)
            nails.append((xc, yb - 0.006, 0.009, 0.006))
    part(dots(nails), '#f4ecd8', 0.0025)
    ear = poly(cr([(0.315, 0.595), (0.37, 0.575), (0.425, 0.61), (0.44, 0.69), (0.415, 0.77), (0.35, 0.785),
                   (0.315, 0.73), (0.30, 0.66)], 5))
    part(ear, '#a3a19b')
    cv.over(BLACK, strokes([cr([(0.33, 0.62), (0.40, 0.63), (0.415, 0.70), (0.38, 0.755)], 4, closed=False)], 0.0035))
    tusk = poly(brush_pts([(0.235, 0.765), (0.205, 0.80), (0.168, 0.81), (0.15, 0.795)], 0.022, 0.3))
    part(tusk, '#f6efe0', 0.004)
    eye3(cv, 0.255, 0.655, 0.024, 0.008, BLACK, '#f6efe0', BLACK, tilt=0.004)
    cv.over(BLACK, strokes([cr([(0.235, 0.64), (0.258, 0.632), (0.28, 0.642)], 3, closed=False)], 0.003))
    # caparison on the head and saddle cloth with fringe
    hp = poly(cr([(0.225, 0.575), (0.30, 0.548), (0.37, 0.56), (0.355, 0.60), (0.30, 0.625), (0.25, 0.635), (0.215, 0.61)], 4))
    part(hp, RED)
    cv.over(YEL, inner_edge(hp, 0.01) * mot)
    kline(cv, hp, 0.004, BLACK)
    tas = [(0.23 + k * 0.022, 0.64 - k * 0.004, 0.006) for k in range(5)]
    part(dots(tas), YEL, 0.003)
    sc = poly(cr([(0.455, 0.60), (0.72, 0.60), (0.745, 0.68), (0.74, 0.765), (0.60, 0.78), (0.46, 0.77), (0.445, 0.68)], 4))
    part(sc, RED)
    bord = sub(sc, grow(sc, -0.016))
    blockfill(cv, bord, YEL, mot)
    kline(cv, grow(sc, -0.016), 0.003, BLACK)
    kline(cv, sc, 0.0055, BLACK)
    rings = [(0.50 + k * 0.05, 0.69, 0.014) for k in range(5)]
    blockfill(cv, dots(rings) * grow(sc, -0.02), YEL, mot)
    kline(cv, dots(rings) * grow(sc, -0.02), 0.003, BLACK)
    fr = [[(x, 0.772 + 0.004 * math.sin(x * 90)), (x, 0.795)] for x in np.arange(0.465, 0.74, 0.012)]
    cv.over(BLACK, strokes(fr, 0.0028))
    # --- the queen: green skirt over the saddle, red tunic, yellow sash flying back
    sash = poly(cr([(0.62, 0.555), (0.70, 0.535), (0.76, 0.55), (0.82, 0.52), (0.85, 0.545), (0.80, 0.585),
                    (0.74, 0.585), (0.69, 0.60), (0.63, 0.59)], 4))
    sash2 = poly(cr([(0.62, 0.575), (0.69, 0.615), (0.75, 0.62), (0.79, 0.655), (0.76, 0.67), (0.70, 0.645),
                     (0.64, 0.63)], 4))
    part(sash2, YEL)
    part(sash, YEL)
    skirt = poly(cr([(0.49, 0.555), (0.635, 0.555), (0.64, 0.62), (0.615, 0.70), (0.56, 0.73), (0.50, 0.715),
                     (0.475, 0.64)], 4))
    part(skirt, GRN)
    cv.over(BLACK, strokes([cr([(0.53, 0.58), (0.52, 0.65), (0.53, 0.71)], 3, closed=False),
                            cr([(0.585, 0.58), (0.585, 0.65), (0.58, 0.715)], 3, closed=False)], 0.003) * skirt)
    shoe = poly(cr([(0.495, 0.705), (0.53, 0.70), (0.55, 0.725), (0.50, 0.735), (0.48, 0.725)], 3))
    part(shoe, BLACK, 0.002)
    # far arm gripping the banner pole
    armL = brush([(0.625, 0.39), (0.665, 0.46), (0.70, 0.43)], 0.042, 0.8)
    part(armL, RED)
    part(ell(0.708, 0.43, 0.017, 0.019), SKIN, 0.004)
    cv.over(BLACK, strokes([[(0.695, 0.423), (0.722, 0.423)], [(0.695, 0.437), (0.722, 0.437)]], 0.0025))
    torso = poly(cr([(0.505, 0.36), (0.615, 0.36), (0.645, 0.40), (0.64, 0.48), (0.63, 0.565), (0.49, 0.565),
                     (0.48, 0.48), (0.475, 0.40)], 4))
    part(torso, RED)
    cv.over(BLACK, strokes([cr([(0.56, 0.39), (0.555, 0.47), (0.56, 0.55)], 3, closed=False)], 0.0035) * torso)
    belt = poly([(0.485, 0.53), (0.635, 0.53), (0.636, 0.565), (0.484, 0.565)])
    part(belt, YEL, 0.004)
    cv.over(BLACK, strokes([[(0.55, 0.53), (0.55, 0.565)], [(0.57, 0.53), (0.57, 0.565)]], 0.003))
    # armoured collar: indigo plates with yellow scales
    col_ = poly(cr([(0.49, 0.345), (0.56, 0.36), (0.63, 0.345), (0.655, 0.375), (0.625, 0.41), (0.56, 0.42),
                    (0.495, 0.41), (0.465, 0.375)], 4))
    part(col_, IND)
    sc_ = []
    for r_, ys in ((0, 0.372), (1, 0.392)):
        for k in range(7 - r_):
            x = 0.488 + r_ * 0.011 + k * 0.022
            sc_.append(arcpts(x, ys, 0.011, 0.011, 0, 180, 8))
    cv.over(YEL, strokes(sc_, 0.0032) * col_ * mot)
    # sword arm raised (her right hand, picture left)
    armR = brush([(0.495, 0.385), (0.445, 0.34), (0.432, 0.265)], 0.044, 0.75)
    part(armR, RED)
    cuff = poly([(0.415, 0.282), (0.452, 0.282), (0.452, 0.297), (0.415, 0.297)])
    part(cuff, YEL, 0.003)
    blade = poly([(0.426, 0.232), (0.44, 0.232), (0.412, 0.07), (0.404, 0.055), (0.402, 0.072)])
    part(blade, '#e6e4dc', 0.004)
    cv.over(BLACK, strokes([[(0.433, 0.225), (0.407, 0.075)]], 0.002))
    part(poly([(0.405, 0.236), (0.462, 0.236), (0.462, 0.248), (0.405, 0.248)]), YEL, 0.0035)
    part(ell(0.433, 0.264, 0.018, 0.019), SKIN, 0.004)
    cv.over(BLACK, strokes([[(0.418, 0.258), (0.448, 0.258)], [(0.418, 0.27), (0.448, 0.27)]], 0.0025))
    # neck, face
    neck = rect(0.543, 0.31, 0.577, 0.36)
    part(neck, SKIN, 0.004)
    hx, hy, s = 0.56, 0.275, 0.13
    face = poly(tf(front_pts(wf=0.34, wc=0.37, wj=0.29, chin=0.13), hx, hy, s))
    part(face, SKIN)
    cv.over(PINK, dots([(hx - 0.032, hy + 0.022, 0.012, 0.008), (hx + 0.032, hy + 0.022, 0.012, 0.008)]) * mot * 0.8)
    hair = poly(cr([(0.505, 0.255), (0.51, 0.225), (0.56, 0.212), (0.61, 0.225), (0.615, 0.255), (0.60, 0.236),
                    (0.56, 0.228), (0.52, 0.236)], 4))
    part(hair, BLACK, 0.002)
    for sx in (-1, 1):
        ex = hx + sx * 0.024
        ep = almond(ex, hy - 0.003, 0.024, 0.0055, tilt=0.004 * sx)
        cv.over(BLACK, brush(ep[:15], 0.0042, 0.3))
        cv.over(BLACK, ell(ex, hy - 0.002, 0.0034, 0.0032))
        cv.over(BLACK, brush(arcpts(ex, hy - 0.008, 0.016, 0.012, 205 if sx < 0 else 220, 320 if sx < 0 else 335, 8),
                             0.003, 0.3))
    cv.over(BLACK, strokes([[(hx - 0.003, hy + 0.012), (hx - 0.005, hy + 0.027), (hx + 0.005, hy + 0.029)]], 0.0024))
    lips = union(ell(hx, hy + 0.046, 0.0085, 0.0042))
    part(lips, RED, 0.0022)
    cv.over(BLACK, strokes([[(hx - 0.01, hy + 0.045), (hx + 0.01, hy + 0.045)]], 0.0018))
    part(dots([(hx - 0.063, hy + 0.018, 0.006), (hx + 0.063, hy + 0.018, 0.006)]), YEL, 0.0025)
    # yellow headcloth wound high over the bun
    hc_top = poly(cr([(0.525, 0.20), (0.522, 0.165), (0.54, 0.138), (0.565, 0.13), (0.59, 0.138), (0.606, 0.165),
                      (0.603, 0.20)], 4))
    part(hc_top, YEL)
    cv.over(BLACK, strokes([cr([(0.53, 0.185), (0.565, 0.16), (0.60, 0.15)], 3, closed=False),
                            cr([(0.53, 0.16), (0.56, 0.145), (0.59, 0.143)], 3, closed=False)], 0.003) * hc_top)
    hc_low = poly(cr([(0.488, 0.252), (0.485, 0.215), (0.51, 0.188), (0.56, 0.178), (0.612, 0.188), (0.637, 0.215),
                      (0.634, 0.252), (0.61, 0.236), (0.56, 0.228), (0.51, 0.236)], 4))
    part(hc_low, YEL)
    wrap = [cr([(0.49 + k * 0.03, 0.245), (0.51 + k * 0.03, 0.212), (0.53 + k * 0.03, 0.186)], 3, closed=False) for k in range(5)]
    cv.over(BLACK, strokes(wrap, 0.003) * grow(hc_low, -0.004))
    knot = poly(cr([(0.612, 0.20), (0.648, 0.182), (0.664, 0.20), (0.64, 0.222)], 3))
    part(knot, YEL, 0.004)
    # --- border: plain red band and a narrow black rule
    x0, y0, x1, y1 = VX0 + 0.034, 0.034, VX1 - 0.034, 1 - 0.034
    outer = sub(rect(XL, -0.1, XR, 1.1), rect(x0, y0, x1, y1, 0))
    blockfill(cv, outer, RED, np.clip(mot + 0.08, 0, 1))
    cv.flat(frame_rect(x0, y0, x1, y1, 0.005), BLACK)
    cv.flat(frame_rect(VX0 + 0.008, 0.008, VX1 - 0.008, 0.992, 0.003), BLACK, 0.8)
    cv.add('#fff8ec', sp * 0.12)
    return fin(cv)


# ====================================================================== 2. LE LOI - Hang Trong print, the returned sword
def hz_le_loi():
    cv = Canvas(6102)
    rng = cv.rng
    PAPER, INK = '#f6f0e3', '#1d1712'
    YEL, YELD, VERM, ROSE, TURQ = '#f6d44a', '#d8941c', '#d6452a', '#ea93a0', '#2fa392'
    GOLD, GOLDD, SKIN = '#f3cf5a', '#b77c18', '#f0d2b0'

    def hp(m, top, bot, w=0.0028, model=0.22, y0=0.0, y1=1.0):
        """Hang Trong: printed black line, hand-painted smoothly graded colour."""
        cv.over(vgrad(top, bot, y0, y1), m)
        if model:
            soft_model(cv, m, darken(bot, 0.35), 0.022, model)
        cv.over(INK, edge(m, w))

    cv.fill(PAPER)
    cv.img = np.clip(cv.img * (0.97 + 0.05 * noise(rng, 90, 2)[..., None]), 0, 1)
    # mist, islet and the Turtle Tower in pale tones
    cv.over('#e4e6dc', band(0.30, 0.64) * 0.6)
    isl = ell(0.765, 0.598, 0.105, 0.022)
    cv.over('#a9c9b4', isl)
    cv.over('#8a9a90', edge(isl, 0.0018))
    TW = '#ddd3c0'
    for (a, b, c, d) in ((0.718, 0.505, 0.812, 0.595), (0.732, 0.455, 0.798, 0.505), (0.744, 0.42, 0.786, 0.455)):
        m = rect(a, b, c, d)
        cv.flat(m, TW)
        cv.over('#9a8f80', edge(m, 0.0018))
        roof = poly([(a - 0.012, b + 0.004), (c + 0.012, b + 0.004), (c + 0.004, b - 0.01), (a - 0.004, b - 0.01)])
        cv.flat(roof, '#b9a58c')
        cv.over('#8a7a68', edge(roof, 0.0016))
    cv.flat(dots([(0.744, 0.565, 0.009, 0.018), (0.765, 0.565, 0.009, 0.018), (0.786, 0.565, 0.009, 0.018),
                  (0.754, 0.48, 0.007, 0.012), (0.776, 0.48, 0.007, 0.012), (0.765, 0.438, 0.006, 0.009)]), '#a4988a')
    cv.flat(poly([(0.758, 0.41), (0.772, 0.41), (0.765, 0.39)]), '#b9a58c')
    tr = dots([(0.835, 0.565, 0.022, 0.03), (0.855, 0.58, 0.018, 0.022)])
    cv.over('#a3c2a8', tr)
    # willows hanging from the top corners
    for side in (-1, 1):
        bx = VX0 + 0.02 if side < 0 else VX1 - 0.02
        trunk = brush([(bx, 0.03), (bx - side * 0.05, 0.07), (bx - side * 0.11, 0.08)], 0.018, 0.5)
        cv.over('#6a5040', trunk)
        cv.over(INK, edge(trunk, 0.002))
        strands, leaves = [], []
        for k in range(9 if side < 0 else 7):
            sx0 = bx - side * (0.012 + k * 0.016)
            L = 0.17 + 0.12 * rng.random() + (0.06 if k % 3 == 0 else 0)
            pts = [(sx0 + side * 0.004 * math.sin(t * 4), 0.05 + t * L) for t in np.linspace(0, 1, 12)]
            strands.append(pts)
            for (x, y) in pts[2:]:
                for dx_ in (-1, 1):
                    leaves.append(tf(cr([(0, 0), (0.12, -0.5), (0, -1.0), (-0.12, -0.5)], 2), x + dx_ * 0.002, y + 0.014, 0.02,
                                     ang=dx_ * (25 + rng.random() * 25) + 180))
        cv.over('#5f7f52', strokes(strands, 0.0016))
        lm = polys(leaves)
        cv.over(vgrad('#7dc49a', TURQ, 0.05, 0.35), lm)
        cv.over(INK, edge(lm, 0.0012) * 0.8)
    # green lake with printed fish-scale waves
    water = band(0.635, 1.1)
    cv.over(vgrad('#9ad3b4', '#2f7d62', 0.635, 0.97), water)
    cv.over('#5a9a80', strokes([[(XL, 0.636), (XR, 0.636)]], 0.002))
    sc = []
    for j, y in enumerate(np.arange(0.66, 0.98, 0.026)):
        for x in np.arange(VX0 - 0.02 + (0.02 if j % 2 else 0), VX1 + 0.02, 0.04):
            sc.append(arcpts(x, y, 0.02, 0.013, 180, 360, 10))
    cv.over('#1f5a46', strokes(sc, 0.0018) * water * 0.6)
    # --- the golden turtle rising, reaching for the sword
    tx, ty = 0.205, 0.672
    shell = sub(ell(tx, ty, 0.125, 0.075), band(ty + 0.004, 1.2))
    neck = poly(brush_pts([(0.29, 0.67), (0.31, 0.625), (0.318, 0.595)], 0.058, 0.8))
    hd = poly(cr([(0.292, 0.60), (0.29, 0.567), (0.305, 0.542), (0.332, 0.535), (0.352, 0.548), (0.356, 0.566),
                  (0.342, 0.58), (0.33, 0.598), (0.31, 0.608)], 4))
    fl = poly(cr([(0.29, 0.662), (0.335, 0.668), (0.37, 0.69), (0.335, 0.695), (0.29, 0.68)], 3))
    hp(fl, GOLD, GOLDD, model=0.15, y0=0.65, y1=0.70)
    hp(neck, GOLD, GOLDD, y0=0.56, y1=0.67)
    cv.over(INK, strokes([arcpts(0.31, 0.60 + k * 0.016, 0.014, 0.004, 0, 180, 6) for k in range(3)], 0.0014) * neck)
    hp(hd, '#fbe48a', GOLDD, y0=0.53, y1=0.59)
    cv.over(INK, ell(0.33, 0.557, 0.005))
    cv.over('#ffffff', ell(0.329, 0.555, 0.0016))
    cv.over(INK, strokes([cr([(0.356, 0.566), (0.338, 0.572), (0.326, 0.58)], 3, closed=False)], 0.0018))
    hp(shell, '#fbe07a', GOLDD, y0=ty - 0.075, y1=ty)
    hexes = [[(tx - 0.035, ty - 0.045), (tx + 0.035, ty - 0.045), (tx + 0.05, ty - 0.02), (tx + 0.035, ty + 0.004),
              (tx - 0.035, ty + 0.004), (tx - 0.05, ty - 0.02)]]
    for dx in (-0.09, 0.09):
        hexes.append([(tx + dx - 0.035, ty - 0.026 + abs(dx) * 0.1), (tx + dx + 0.035, ty - 0.034), (tx + dx + 0.035, ty + 0.004),
                      (tx + dx - 0.035, ty + 0.004)])
    cv.over(GOLDD, strokes(hexes, 0.0026, closed=True) * shell)
    cv.over(INK, strokes([arcpts(tx, ty, 0.112, 0.064, 185, 355, 20)], 0.0018) * shell * 0.6)
    cv.over('#fff4c0', sub(shell, shift(shell, 0.006, 0.008)) * 0.5)
    # ripples round the turtle
    rp = [arcpts(tx + 0.02, ty + 0.012, 0.13, 0.016, 10, 170, 16), arcpts(tx + 0.02, ty + 0.03, 0.16, 0.02, 20, 160, 16)]
    cv.over('#f4fbf4', strokes(rp, 0.003) * 0.8)
    # --- dragon-prowed boat
    hull = poly(cr([(0.36, 0.72), (0.39, 0.80), (0.46, 0.83), (0.62, 0.835), (0.78, 0.825), (0.86, 0.79), (0.875, 0.765),
                    (0.86, 0.80), (0.80, 0.87), (0.60, 0.885), (0.45, 0.875), (0.385, 0.84), (0.35, 0.78)], 4))
    hp(hull, '#e8653c', '#a8281a', y0=0.75, y1=0.89)
    cv.over(TURQ, strokes([cr([(0.40, 0.845), (0.50, 0.858), (0.65, 0.86), (0.80, 0.84)], 4, closed=False)], 0.008) * hull)
    cv.over(GOLD, strokes([cr([(0.39, 0.825), (0.50, 0.842), (0.65, 0.846), (0.82, 0.822)], 4, closed=False)], 0.004) * hull)
    dh = poly(cr([(0.36, 0.735), (0.345, 0.70), (0.355, 0.675), (0.385, 0.67), (0.40, 0.69), (0.392, 0.715), (0.375, 0.73)], 4))
    jaw = poly([(0.348, 0.70), (0.322, 0.708), (0.35, 0.716)])
    hp(jaw, '#e8653c', '#a8281a', model=0)
    hp(dh, '#f07848', '#b02c1a', y0=0.67, y1=0.74)
    mane = [brush([(0.39, 0.675 + k * 0.012), (0.42, 0.665 + k * 0.016), (0.44, 0.672 + k * 0.02)], 0.009, 0.3) for k in range(3)]
    for m in mane:
        hp(m, GOLD, GOLDD, w=0.0018, model=0)
    cv.over(INK, ell(0.365, 0.69, 0.005))
    cv.over('#ffffff', ell(0.364, 0.688, 0.0016))
    horn = brush([(0.37, 0.675), (0.375, 0.655), (0.39, 0.645)], 0.006, 0.4)
    hp(horn, GOLD, GOLDD, w=0.0016, model=0)
    tail_ = brush([(0.86, 0.79), (0.875, 0.75), (0.86, 0.73), (0.845, 0.745)], 0.012, 0.3)
    hp(tail_, GOLD, GOLDD, w=0.0018, model=0)
    # --- Le Loi, three-quarter view, facing the turtle
    robe = poly(cr([(0.505, 0.30), (0.62, 0.30), (0.66, 0.36), (0.675, 0.50), (0.70, 0.66), (0.715, 0.80), (0.67, 0.83),
                    (0.57, 0.835), (0.47, 0.83), (0.455, 0.80), (0.47, 0.66), (0.48, 0.50), (0.48, 0.36)], 4))
    boot = poly(cr([(0.445, 0.818), (0.48, 0.81), (0.50, 0.828), (0.47, 0.836), (0.44, 0.832)], 3))
    hp(boot, '#3a3430', INK, model=0)
    hp(robe, '#fbe478', YELD, y0=0.30, y1=0.84)
    folds = [cr([(0.53 + k * 0.035, 0.56), (0.525 + k * 0.04, 0.70), (0.52 + k * 0.045, 0.83)], 3, closed=False) for k in range(5)]
    cv.over(darken(YELD, 0.2), strokes(folds, 0.0018) * robe * 0.7)
    hemb = strokes([cr([(0.458, 0.815), (0.57, 0.825), (0.712, 0.79)], 4, closed=False)], 0.012) * robe
    cv.over(TURQ, hemb)
    # dragon badge on the chest
    bx, by = 0.585, 0.385
    badge = ell(bx, by, 0.042)
    hp(badge, GOLD, GOLDD, model=0.15, y0=by - 0.04, y1=by + 0.04)
    cv.over(VERM, ring(bx, by, 0.034, 0.034, 0.004))
    # coiled dragon: a spiral body round a flaming pearl, with a head at the outer end
    drag = brush(spiral(bx, by, 0.026, 1.15, ang=60), 0.009, 0.35)
    cv.over(TURQ, drag)
    cv.over(INK, edge(drag, 0.0014))
    cv.over(VERM, ell(bx, by, 0.0055))
    hx_d, hy_d = spiral(bx, by, 0.026, 1.15, ang=60)[-1]
    dhd = ell(hx_d, hy_d, 0.008, 0.006)
    cv.over(TURQ, dhd)
    cv.over(INK, edge(dhd, 0.0014))
    # jade belt
    belt = poly(cr([(0.535, 0.535), (0.60, 0.545), (0.69, 0.53), (0.695, 0.55), (0.60, 0.567), (0.53, 0.556)], 3))
    hp(belt, '#7ad0a8', '#1f7f60', model=0.1, y0=0.53, y1=0.57)
    cv.over('#e8fff4', dots([(0.57 + k * 0.03, 0.552 - 0.001 * k, 0.006, 0.004) for k in range(5)]) * belt * 0.8)
    # far arm (picture left) under the blade, near arm to the hilt: wide hanging sleeves
    sl1 = poly(cr([(0.505, 0.34), (0.47, 0.40), (0.43, 0.455), (0.415, 0.485), (0.435, 0.56), (0.47, 0.58), (0.50, 0.52),
                   (0.525, 0.44)], 4))
    hp(sl1, '#fbe070', YELD, y0=0.34, y1=0.60)
    cv.over(VERM, strokes([cr([(0.418, 0.49), (0.43, 0.555), (0.47, 0.578)], 3, closed=False)], 0.006) * sl1)
    hand1 = poly(cr([(0.405, 0.478), (0.43, 0.468), (0.44, 0.482), (0.425, 0.494), (0.405, 0.49)], 3))
    # the sword: straight, hilt at the right, tip toward the turtle's mouth
    blade = poly([(0.505, 0.462), (0.505, 0.472), (0.345, 0.527), (0.338, 0.528), (0.342, 0.52)])
    cv.over(vgrad('#f4f6f6', '#9aa8b0', 0.46, 0.53), blade)
    cv.over(INK, edge(blade, 0.0022))
    cv.over('#ffffff', strokes([[(0.50, 0.466), (0.35, 0.522)]], 0.0012) * 0.8)
    guard = poly([(0.503, 0.448), (0.512, 0.446), (0.518, 0.488), (0.509, 0.49)])
    hp(guard, GOLD, GOLDD, w=0.002, model=0)
    grip = poly([(0.514, 0.459), (0.56, 0.443), (0.563, 0.455), (0.517, 0.471)])
    hp(grip, VERM, '#8a2010', w=0.002, model=0)
    hp(ell(0.567, 0.447, 0.007), GOLD, GOLDD, w=0.0018, model=0)
    hp(hand1, SKIN, '#d8a880', w=0.0022, model=0.1)
    sl2 = poly(cr([(0.62, 0.33), (0.655, 0.40), (0.64, 0.47), (0.60, 0.52), (0.55, 0.575), (0.51, 0.56), (0.515, 0.49),
                   (0.555, 0.46), (0.60, 0.42)], 4))
    hp(sl2, '#fbe478', YELD, y0=0.33, y1=0.58)
    cv.over(VERM, strokes([cr([(0.515, 0.50), (0.53, 0.56), (0.555, 0.57)], 3, closed=False)], 0.006) * sl2)
    hand2 = poly(cr([(0.515, 0.452), (0.545, 0.445), (0.56, 0.462), (0.54, 0.478), (0.515, 0.475)], 3))
    hp(hand2, SKIN, '#d8a880', w=0.0022, model=0.1)
    cv.over(INK, strokes([[(0.522, 0.458), (0.548, 0.455)], [(0.522, 0.467), (0.548, 0.465)]], 0.0012))
    # collar
    col_ = poly(cr([(0.535, 0.29), (0.59, 0.30), (0.625, 0.31), (0.60, 0.335), (0.565, 0.355), (0.53, 0.33)], 3))
    hp(col_, '#ffffff', '#d8d0c0', model=0)
    hp(poly([(0.545, 0.293), (0.585, 0.30), (0.565, 0.345)]), VERM, '#a02818', model=0)
    # head, three-quarter left
    hx, hy, s = 0.572, 0.225, 0.118
    face = poly(tf(threeq_pts(), hx, hy, s))
    hp(face, '#f6dcc0', '#e2b48e', model=0.18, y0=hy - 0.06, y1=hy + 0.06)
    ear = poly(cr([(hx + 0.038, hy - 0.004), (hx + 0.052, hy - 0.008), (hx + 0.054, hy + 0.016), (hx + 0.042, hy + 0.024)], 3))
    hp(ear, '#f2d0b0', '#d8a880', w=0.0018, model=0)
    for ex, w_ in ((hx + 0.006, 0.022), (hx - 0.03, 0.017)):
        ep = almond(ex, hy - 0.004, w_, 0.0045, tilt=0.002)
        cv.over(INK, brush(ep[:15], 0.0034, 0.3))
        cv.over(INK, ell(ex - 0.003, hy - 0.003, 0.0032))
    cv.over(INK, brush([(hx - 0.042, hy - 0.022), (hx - 0.025, hy - 0.026), (hx - 0.012, hy - 0.022)], 0.003, 0.3))
    cv.over(INK, brush([(hx - 0.005, hy - 0.022), (hx + 0.012, hy - 0.027), (hx + 0.03, hy - 0.022)], 0.0034, 0.3))
    cv.over(INK, strokes([[(hx - 0.02, hy - 0.012), (hx - 0.03, hy + 0.017), (hx - 0.02, hy + 0.021)]], 0.0016))
    beard = poly(cr([(hx - 0.036, hy + 0.045), (hx - 0.022, hy + 0.047), (hx - 0.008, hy + 0.044), (hx + 0.002, hy + 0.046),
                     (hx + 0.0, hy + 0.058), (hx - 0.014, hy + 0.072), (hx - 0.028, hy + 0.066), (hx - 0.036, hy + 0.055)], 3))
    cv.over(INK, beard)
    cv.over(INK, brush([(hx - 0.045, hy + 0.033), (hx - 0.025, hy + 0.026), (hx - 0.003, hy + 0.036), (hx + 0.008, hy + 0.044)], 0.004, 0.4))
    cv.over('#c0503a', strokes([[(hx - 0.034, hy + 0.04), (hx - 0.022, hy + 0.041)]], 0.0026))
    # black gauze court hat with two stiff side wings
    crown_ = poly(cr([(hx - 0.05, hy - 0.035), (hx - 0.052, hy - 0.07), (hx - 0.02, hy - 0.086), (hx + 0.02, hy - 0.083),
                      (hx + 0.052, hy - 0.06), (hx + 0.054, hy - 0.025), (hx, hy - 0.04)], 4))
    back = poly(cr([(hx - 0.005, hy - 0.08), (hx + 0.005, hy - 0.112), (hx + 0.035, hy - 0.118), (hx + 0.058, hy - 0.095),
                    (hx + 0.056, hy - 0.06)], 4))
    wings = []
    for (wx, wy, wl) in ((hx - 0.088, hy - 0.072, 0.034), (hx + 0.098, hy - 0.08, 0.036)):
        wings.append(ell(wx, wy, wl, 0.012))
    stalks = strokes([[(hx - 0.04, hy - 0.07), (hx - 0.06, hy - 0.072)], [(hx + 0.05, hy - 0.08), (hx + 0.065, hy - 0.08)]], 0.004)
    hatm = union(back, crown_, stalks, *wings)
    cv.over(vgrad('#3a3836', '#141210', hy - 0.12, hy - 0.03), hatm)
    mesh = (np.abs(np.sin(XN * 900)) < 0.25) | (np.abs(np.sin(YN * 900)) < 0.25)
    cv.over('#5a5650', mesh.astype(np.float32) * hatm * 0.35)
    cv.over(INK, edge(hatm, 0.0024))
    cv.over(GOLD, strokes([cr([(hx - 0.05, hy - 0.045), (hx, hy - 0.052), (hx + 0.053, hy - 0.036)], 3, closed=False)], 0.003))
    # --- red frame with a thin gold scroll
    x0, y0, x1, y1 = VX0 + 0.036, 0.036, VX1 - 0.036, 1 - 0.036
    fr = sub(rect(XL, -0.1, XR, 1.1), rect(x0, y0, x1, y1, 0))
    cv.over(vgrad('#d0402c', '#a42a1c', 0, 1), fr)
    sc3 = []
    for side in range(4):
        if side < 2:
            yy = 0.018 if side == 0 else 0.982
            sc3.append([(t, yy + 0.007 * math.sin((t - VX0) / 0.035 * 2 * math.pi)) for t in np.arange(VX0, VX1, 0.003)])
        else:
            xx = VX0 + 0.018 if side == 2 else VX1 - 0.018
            sc3.append([(xx + 0.007 * math.sin(t / 0.035 * 2 * math.pi), t) for t in np.arange(0, 1, 0.003)])
    cv.over(GOLD, strokes(sc3, 0.0026) * fr)
    curls = []
    for t in np.arange(VX0 + 0.03, VX1 - 0.02, 0.07):
        curls += [spiral(t, 0.018, 0.006, 1.2), spiral(t + 0.035, 0.982, 0.006, 1.2, flip=True)]
    for t in np.arange(0.05, 0.97, 0.07):
        curls += [spiral(VX0 + 0.018, t, 0.006, 1.2), spiral(VX1 - 0.018, t + 0.035, 0.006, 1.2, flip=True)]
    cv.over(GOLD, strokes(curls, 0.002) * fr)
    cv.flat(frame_rect(x0, y0, x1, y1, 0.004), INK)
    return fin(cv)


# ====================================================================== 3. GAJAH MADA - East Javanese temple relief
def surya_pts(cx, cy, r, n=8, wavy=True):
    """Surya Majapahit: disc, n broad straight rays, n short wavy rays between -> (disc, rays polygons, wavy polygons)."""
    rays, wav = [], []
    for k in range(n):
        a = -math.pi / 2 + k * 2 * math.pi / n
        b = 0.30
        rays.append([(cx + r * 0.42 * math.cos(a - b), cy + r * 0.42 * math.sin(a - b)), (cx + r * math.cos(a), cy + r * math.sin(a)),
                     (cx + r * 0.42 * math.cos(a + b), cy + r * 0.42 * math.sin(a + b))])
        if wavy:
            a2 = a + math.pi / n
            pts = []
            for t in np.linspace(0, 1, 9):
                rr = r * (0.42 + 0.30 * t)
                off = 0.10 * math.sin(t * 2.5 * math.pi) * (1 - t * 0.5)
                pts.append((cx + rr * math.cos(a2 + off), cy + rr * math.sin(a2 + off)))
            wav.append(brush_pts(pts, r * 0.13, 0.25))
    return ell(cx, cy, r * 0.45), rays, wav


def hz_gajah_mada():
    cv = Canvas(6103)
    rng = cv.rng
    STONE, BRICK, BRICKD = '#d3b083', '#a9472b', '#7a2e1a'
    TERRA, KAIN, GOLD, OL = '#bb6038', '#d8b47a', '#d9a63e', '#3a1e10'
    cv.fill(STONE)
    n = noise(rng, 6, 4)
    cv.img = np.clip(cv.img * (0.86 + 0.26 * n[..., None]), 0, 1)
    cv.mul(np.clip((noise(rng, 60, 2) - 0.6) * 3, 0, 1), 0.12)

    def carve(m, col, h=0.008, sh=0.55, ol=0.5):
        relief(cv, m, col, h=h, sh=sh, gloss=0.05, amb=0.6)
        cv.over(OL, edge(m, 0.0022) * ol)

    # --- candi bentar: the two halves of the split gate, red brick
    def half_gate(flip):
        L = [(0.125, 1.02), (0.125, 0.74), (0.112, 0.74), (0.112, 0.715), (0.15, 0.715), (0.15, 0.56), (0.138, 0.56),
             (0.138, 0.54), (0.178, 0.54), (0.178, 0.42), (0.168, 0.42), (0.168, 0.40), (0.205, 0.40), (0.205, 0.30),
             (0.196, 0.30), (0.196, 0.283), (0.232, 0.283), (0.232, 0.21), (0.226, 0.21), (0.226, 0.196), (0.26, 0.196),
             (0.26, 0.14), (0.285, 0.10), (0.315, 0.075), (0.322, 0.075), (0.322, 1.02)]
        if flip:
            L = mirror(L)
        return poly(L)
    for flip in (False, True):
        g = half_gate(flip)
        relief(cv, g, BRICK, h=0.012, sh=0.6, gloss=0.04, amb=0.55)
        courses = [[(XL, y), (XR, y)] for y in np.arange(0.0, 1.0, 0.0145)]
        cv.mul(strokes(courses, 0.0014) * grow(g, -0.003), 0.35)
        joints = []
        for j, y in enumerate(np.arange(0.0, 1.0, 0.0145)):
            for x in np.arange(0.10 + (0.012 if j % 2 else 0), 0.92, 0.024):
                joints.append([(x, y), (x, y + 0.0145)])
        cv.mul(strokes(joints, 0.0012) * grow(g, -0.003), 0.25)
        cv.over('#e08a60', inner_edge(g, 0.003) * 0.25)
        # inner face of the split: sheer and in shadow
        x_in = 0.322 if not flip else 0.678
        cv.mul(rect(x_in - 0.012, 0.07, x_in, 1.02) if not flip else rect(x_in, 0.07, x_in + 0.012, 1.02), 0.25)
    # --- Surya Majapahit carved above him
    disc, rays, wav = surya_pts(0.5, 0.078, 0.06)
    carve(polys(rays), STONE, h=0.006)
    carve(polys(wav), STONE, h=0.004)
    carve(disc, STONE, h=0.01)
    cv.over(GOLD, union(polys(rays), disc) * 0.35)
    groove(cv, ring(0.5, 0.078, 0.017, 0.017, 0.002), 0.5, 0.25)
    # --- cloud and leaf scrolls filling the ground
    clouds = [(0.405, 0.135, 0.022, False), (0.605, 0.16, 0.024, True), (0.645, 0.27, 0.02, True), (0.40, 0.62, 0.018, False),
              (0.655, 0.62, 0.02, True), (0.64, 0.80, 0.022, True), (0.43, 0.80, 0.017, False), (0.35, 0.30, 0.016, False)]
    cl = []
    for (x, y, r, f) in clouds:
        cl.append(spiral(x, y, r, 1.4, flip=f, tail=r * 1.2))
        cl.append(spiral(x + (0.03 if not f else -0.03), y + 0.012, r * 0.6, 1.2, flip=not f))
    cm = strokes(cl, 0.006)
    carve(cm, STONE, h=0.003, sh=0.5, ol=0.3)
    # --- the spear, upright in his front hand
    shaft = rect(0.366, 0.16, 0.374, 0.95)
    carve(shaft, '#8a5a34', h=0.003)
    tip = poly(cr([(0.37, 0.085), (0.382, 0.12), (0.378, 0.155), (0.37, 0.165), (0.362, 0.155), (0.358, 0.12)], 3))
    carve(tip, '#c8c0b0', h=0.004)
    cv.over(GOLD, rect(0.362, 0.163, 0.378, 0.175))
    tas = poly(cr([(0.37, 0.175), (0.39, 0.19), (0.395, 0.235), (0.378, 0.215), (0.37, 0.19)], 3))
    carve(tas, '#a8301e', h=0.003)
    # --- figure, wayang-like, in profile facing left
    hx, hy, s = 0.505, 0.275, 0.122

    def Lp(pts):
        return tf(pts, hx, hy, s)
    # back arm to the kris at his back
    kris_sh = poly([(0.585, 0.528), (0.665, 0.522), (0.672, 0.535), (0.64, 0.545), (0.60, 0.545)])
    kris_bl = poly([(0.615, 0.54), (0.632, 0.54), (0.665, 0.72), (0.655, 0.725)])
    carve(kris_bl, '#7a4a2a', h=0.003)
    carve(kris_sh, '#8a5530', h=0.004)
    hilt = poly(cr([(0.612, 0.528), (0.606, 0.50), (0.596, 0.488), (0.612, 0.484), (0.628, 0.49), (0.622, 0.505), (0.62, 0.528)], 3))
    carve(hilt, GOLD, h=0.004)
    armB = poly(brush_pts([(0.60, 0.385), (0.632, 0.45), (0.618, 0.515)], 0.032, 0.7))
    carve(armB, darken(TERRA, 0.08), h=0.007)
    carve(ell(0.612, 0.513, 0.014, 0.012), darken(TERRA, 0.08), h=0.004)
    # kain to the ankles with the pointed front fold
    kain = poly(cr([(0.47, 0.52), (0.585, 0.515), (0.60, 0.65), (0.61, 0.78), (0.618, 0.905), (0.50, 0.91), (0.435, 0.925),
                    (0.455, 0.86), (0.46, 0.74), (0.462, 0.62)], 4))
    fold = poly([(0.462, 0.60), (0.49, 0.60), (0.47, 0.88), (0.428, 0.93)])
    feet = polys([cr([(0.50, 0.905), (0.535, 0.905), (0.545, 0.935), (0.47, 0.94), (0.46, 0.93)], 3),
                  cr([(0.56, 0.905), (0.60, 0.905), (0.61, 0.93), (0.535, 0.937), (0.53, 0.925)], 3)])
    carve(feet, TERRA, h=0.004)
    carve(kain, KAIN, h=0.012, sh=0.6)
    lz = []
    for j, y in enumerate(np.arange(0.56, 0.92, 0.03)):
        for x in np.arange(0.45 + (0.015 if j % 2 else 0), 0.63, 0.03):
            lz.append([(x, y - 0.013), (x + 0.012, y), (x, y + 0.013), (x - 0.012, y)])
    km = strokes(lz, 0.0018, closed=True) * grow(kain, -0.004)
    cv.over(OL, km * 0.6)
    cv.over(BRICKD, dots([(p[0][0], p[1][1], 0.003) for p in lz]) * grow(kain, -0.004) * 0.7)
    carve(fold, lighten(KAIN, 0.06), h=0.005)
    cv.over(OL, strokes([[(0.47, 0.62), (0.455, 0.90)]], 0.0016) * fold * 0.6)
    # waist sash with hanging ends
    wsash = poly([(0.462, 0.505), (0.592, 0.50), (0.594, 0.535), (0.462, 0.54)])
    carve(wsash, '#b03a24', h=0.004)
    ends = polys([[(0.48, 0.535), (0.50, 0.535), (0.495, 0.66), (0.485, 0.672), (0.476, 0.66)],
                  [(0.505, 0.535), (0.522, 0.535), (0.52, 0.64), (0.512, 0.65), (0.504, 0.64)]])
    carve(ends, '#b03a24', h=0.003)
    cv.over(GOLD, strokes([[(0.462, 0.51), (0.592, 0.505)], [(0.462, 0.535), (0.592, 0.53)]], 0.003))
    # torso, bare chest
    torso = poly(cr([(0.47, 0.37), (0.52, 0.36), (0.59, 0.37), (0.615, 0.40), (0.595, 0.46), (0.585, 0.52),
                     (0.47, 0.525), (0.465, 0.46), (0.445, 0.40)], 4))
    carve(torso, TERRA, h=0.014, sh=0.6)
    sash = poly([(0.452, 0.39), (0.47, 0.378), (0.592, 0.49), (0.58, 0.508)])
    carve(sash * torso, '#e2c890', h=0.003, sh=0.3)
    cv.over(OL, strokes([[(0.455, 0.392), (0.584, 0.505)]], 0.0012) * torso * 0.5)
    # front arm, forearm raised to grip the spear
    armF = poly(brush_pts([(0.455, 0.385), (0.43, 0.46), (0.415, 0.495), (0.385, 0.455)], 0.032, 0.7))
    carve(armF, TERRA, h=0.008)
    fist = poly(cr([(0.358, 0.43), (0.385, 0.425), (0.392, 0.455), (0.378, 0.468), (0.36, 0.462)], 3))
    carve(fist, TERRA, h=0.004)
    cv.over(OL, strokes([[(0.36, 0.44), (0.388, 0.44)], [(0.36, 0.452), (0.388, 0.452)]], 0.0014) * 0.6)
    for (a, b) in (((0.432, 0.43), (0.462, 0.44)), ((0.596, 0.425), (0.628, 0.43))):
        ab = strokes([[a, b]], 0.012)
        carve(ab, GOLD, h=0.003, sh=0.3)
    carve(strokes([[(0.372, 0.468), (0.398, 0.475)]], 0.008), GOLD, h=0.002, sh=0.2)
    # neck, collar
    neck = poly([(0.495, 0.315), (0.535, 0.315), (0.545, 0.38), (0.49, 0.38)])
    carve(neck, TERRA, h=0.006)
    collar = poly(cr([(0.475, 0.368), (0.52, 0.385), (0.58, 0.37), (0.585, 0.385), (0.52, 0.405), (0.47, 0.385)], 3))
    carve(collar, GOLD, h=0.004)
    # head: elongated profile, long pointed nose
    head = poly(Lp(profile_pts(nose=1.55, slope=0.16, chin=-0.01, lip=0.7, brow=-0.01, jaw=0.02)))
    carve(head, TERRA, h=0.012)
    e = Lp([(-0.225, -0.035)])[0]
    ep = almond(e[0], e[1], 0.03, 0.0065, tilt=0.010)
    cv.over('#f0e0c0', poly(ep))
    cv.over(OL, ell(e[0] - 0.006, e[1] - 0.001, 0.0034) * poly(ep))
    cv.over(OL, strokes([ep], 0.0018, closed=True))
    cv.over(OL, brush(Lp(cr([(-0.36, -0.13), (-0.22, -0.155), (-0.08, -0.13)], 3, closed=False)), 0.004, 0.3))
    cv.over(OL, strokes([Lp([(-0.38, 0.235), (-0.31, 0.24)])], 0.0016))
    cv.over(OL, brush(Lp(cr([(-0.37, 0.205), (-0.28, 0.20), (-0.20, 0.23)], 3, closed=False)), 0.0035, 0.3))
    # ear ornaments: sumping leaf behind the ear and a disc earring
    sump = poly(Lp(cr([(0.10, -0.12), (0.30, -0.25), (0.45, -0.18), (0.36, -0.05), (0.40, 0.08), (0.20, 0.0)], 3)))
    carve(sump, GOLD, h=0.004)
    ear = poly(Lp(cr([(0.03, -0.07), (0.12, -0.08), (0.14, 0.04), (0.09, 0.12), (0.04, 0.09)], 4)))
    carve(ear, TERRA, h=0.004)
    eo = Lp([(0.08, 0.18)])[0]
    carve(ell(eo[0], eo[1], 0.011), GOLD, h=0.004)
    cv.over('#a8301e', ell(eo[0], eo[1], 0.004))
    # tall rounded minister's cap with a jewelled band
    cap = poly(Lp(cr([(-0.37, -0.22), (-0.40, -0.55), (-0.30, -0.90), (-0.05, -1.08), (0.22, -1.03), (0.40, -0.80),
                      (0.46, -0.45), (0.42, -0.18), (0.10, -0.24)], 5)))
    carve(cap, '#9a4e2c', h=0.012)
    cv.over(OL, strokes([Lp(cr([(-0.36, -0.55 - k * 0.12), (0.0, -0.60 - k * 0.12), (0.44, -0.52 - k * 0.1)], 3, closed=False))
                         for k in range(3)], 0.0014) * cap * 0.5)
    band_ = poly(Lp(cr([(-0.40, -0.22), (0.0, -0.27), (0.44, -0.20), (0.45, -0.36), (0.0, -0.42), (-0.40, -0.38)], 3)))
    carve(band_, GOLD, h=0.005)
    jw = [tuple(Lp([(u, -0.32 + 0.03 * u)])[0]) + (0.0055,) for u in (-0.30, -0.12, 0.06, 0.24, 0.40)]
    carve(dots(jw), '#a8301e', h=0.002, sh=0.2, ol=0.4)
    crest = poly(Lp(cr([(-0.10, -1.05), (-0.02, -1.22), (0.08, -1.05)], 2)))
    carve(crest, GOLD, h=0.003)
    # --- wear of old andesite
    plaster(cv, rng, 0.07, 9, '#3a2416')
    wear = np.clip((noise(rng, 16, 3) - 0.62) * 4, 0, 1)
    cv.over(lighten(STONE, 0.1), wear * 0.25)
    rim = sub(rect(XL, -0.1, XR, 1.1), rect(VX0 + 0.014, 0.014, VX1 - 0.014, 0.986, 1.5))
    cv.mul(blur(rim, 0.006), 0.6)
    return fin(cv)


# ====================================================================== 4. RAJARAJA I - Chola temple fresco
def hz_rajaraja():
    cv = Canvas(6104)
    rng = cv.rng
    RED, OCH, YOCH, GRN = '#8c2c1c', '#b0602e', '#d9a648', '#6f8a5a'
    LINE, WHITE, BLACK, GOLD = '#4a1c0e', '#f0e6cc', '#1e1610', '#d8a640'
    SKIN, GREY, GREYD = '#a5643a', '#cfc8b8', '#8e8778'

    def fr(m, col, w=0.0028, a=1.0):
        cv.over(col, m * a)
        cv.over(LINE, edge(m, w) * a)

    cv.fill(RED)
    cv.img = np.clip(cv.img * (0.88 + 0.2 * noise(rng, 7, 4)[..., None]), 0, 1)
    # --- Brihadisvara vimana, pale granite, at the right
    cx_t = 0.715
    GR, GRD, GRL = '#cbbfa6', '#7e7262', '#ddd3be'
    # two-storeyed base with pilasters and guardian niches
    for (y0_, y1_) in ((0.70, 0.80), (0.60, 0.70)):
        m = rect(0.555, y0_, 0.885, y1_)
        fr(m, GR, 0.0022)
        cv.over(GRD, rect(0.555, y0_, 0.885, y0_ + 0.008))
        for k, x in enumerate(np.arange(0.565, 0.88, 0.04)):
            cv.over(GRL, rect(x, y0_ + 0.012, x + 0.007, y1_ - 0.004))
            cv.over(GRD, rect(x + 0.007, y0_ + 0.012, x + 0.009, y1_ - 0.004) * 0.7)
        for x in np.arange(0.585, 0.87, 0.08):
            ni = union(rect(x, y0_ + 0.032, x + 0.024, y1_ - 0.012), ell(x + 0.012, y0_ + 0.032, 0.012, 0.012))
            cv.over('#5a4e40', ni)
            cv.over('#a89a84', union(ell(x + 0.012, y0_ + 0.034, 0.005), rect(x + 0.007, y0_ + 0.04, x + 0.017, y1_ - 0.014)))
    cv.over(LINE, strokes([[(0.555, 0.80), (0.885, 0.80)]], 0.0026))
    # thirteen diminishing storeys of the vimana, each lined with miniature shrines
    tiers = 13
    yb, yt = 0.60, 0.235
    for i in range(tiers):
        t0, t1 = i / float(tiers), (i + 1) / float(tiers)
        y0_ = yb - (yb - yt) * t0
        y1_ = yb - (yb - yt) * t1
        hw0 = 0.158 - (0.158 - 0.042) * t0
        hw1 = 0.158 - (0.158 - 0.042) * t1
        m = poly([(cx_t - hw0, y0_), (cx_t + hw0, y0_), (cx_t + hw1, y1_), (cx_t - hw1, y1_)])
        fr(m, GR if i % 2 == 0 else '#c2b59c', 0.0018)
        cv.over(GRD, rect(cx_t - hw0, y0_ - 0.005, cx_t + hw0, y0_) * 0.8)
        nk = max(3, int(hw0 * 2 / 0.03))
        sh_ = []
        for k in range(nk):
            x = cx_t - hw0 + (k + 0.5) * (2 * hw0 / nk)
            sh_.append([(x - 0.008, y0_ - 0.006), (x + 0.008, y0_ - 0.006), (x + 0.008, y1_ + 0.012), (x, y1_ + 0.006),
                        (x - 0.008, y1_ + 0.012)])
        shm = polys(sh_) * m
        cv.over(GRL, shm)
        cv.over(GRD, edge(shm, 0.0012) * 0.8)
    griva = rect(cx_t - 0.034, 0.215, cx_t + 0.034, 0.238)
    fr(griva, GR, 0.002)
    dome = poly(cr([(cx_t - 0.062, 0.215), (cx_t - 0.062, 0.185), (cx_t - 0.04, 0.155), (cx_t, 0.145), (cx_t + 0.04, 0.155),
                    (cx_t + 0.062, 0.185), (cx_t + 0.062, 0.215)], 4))
    fr(dome, GRL)
    cv.over(GRD, strokes([[(cx_t + d, 0.15), (cx_t + d * 2.2, 0.212)] for d in (-0.018, 0.0, 0.018)], 0.0016) * dome)
    kal = poly(cr([(cx_t - 0.009, 0.148), (cx_t - 0.013, 0.128), (cx_t, 0.098), (cx_t + 0.013, 0.128), (cx_t + 0.009, 0.148)], 3))
    fr(kal, GOLD, 0.002)
    # nandi pavilion hint and a coconut palm at the far left in green
    palm = brush([(0.16, 0.80), (0.17, 0.60), (0.185, 0.44)], 0.012, 0.7)
    fr(palm, '#6a4a2a', 0.0018)
    fronds = [brush(cr([(0.185, 0.44), (0.185 + 0.05 * math.cos(a), 0.44 + 0.03 * math.sin(a) - 0.01),
                        (0.185 + 0.09 * math.cos(a), 0.44 + 0.06 * math.sin(a) + 0.03)], 3, closed=False), 0.014, 0.2)
              for a in np.radians([200, 240, 290, 330, 20, 160])]
    for f in fronds:
        fr(f, GRN, 0.0016)
    # --- the king, three-quarter turned to the right, hands joined in worship
    hx, hy, s = 0.405, 0.255, 0.125
    # legs and feet
    legs = polys([cr([(0.34, 0.79), (0.39, 0.79), (0.392, 0.84), (0.383, 0.905), (0.392, 0.93), (0.345, 0.937), (0.352, 0.90),
                      (0.338, 0.84)], 3),
                  cr([(0.412, 0.79), (0.462, 0.79), (0.466, 0.84), (0.452, 0.905), (0.478, 0.934), (0.425, 0.938), (0.42, 0.90),
                      (0.41, 0.84)], 3)])
    fr(legs, SKIN)
    cv.over(GOLD, strokes([[(0.352, 0.905), (0.385, 0.905)], [(0.42, 0.905), (0.452, 0.905)]], 0.005))
    # striped short dhoti and the knotted sash
    dh = poly(cr([(0.325, 0.585), (0.485, 0.585), (0.50, 0.68), (0.485, 0.805), (0.415, 0.80), (0.40, 0.765),
                  (0.385, 0.80), (0.325, 0.805), (0.31, 0.70)], 3))
    fr(dh, WHITE)
    st = [[(x, 0.58), (x - 0.006, 0.81)] for x in np.arange(0.322, 0.50, 0.016)]
    cv.over(RED, strokes(st, 0.0045) * dh * 0.85)
    cv.over(YOCH, strokes([[(x + 0.008, 0.58), (x + 0.002, 0.81)] for x in np.arange(0.322, 0.50, 0.032)], 0.002) * dh)
    sash = poly(cr([(0.32, 0.585), (0.49, 0.58), (0.495, 0.615), (0.41, 0.63), (0.315, 0.62)], 3))
    fr(sash, GRN)
    ends = polys([cr([(0.47, 0.60), (0.50, 0.61), (0.53, 0.72), (0.515, 0.76), (0.50, 0.72), (0.485, 0.66)], 3),
                  cr([(0.30, 0.60), (0.325, 0.61), (0.315, 0.70), (0.295, 0.735), (0.285, 0.69)], 3)])
    fr(ends, GRN)
    cv.over(YOCH, strokes([[(0.48, 0.66), (0.515, 0.66)], [(0.488, 0.69), (0.52, 0.69)]], 0.003) * ends)
    # torso: broad shoulders, narrow waist
    torso = poly(cr([(0.37, 0.33), (0.30, 0.345), (0.285, 0.40), (0.31, 0.49), (0.33, 0.59), (0.48, 0.59), (0.49, 0.49),
                     (0.52, 0.40), (0.505, 0.345), (0.44, 0.33)], 4))
    fr(torso, SKIN)
    soft_model(cv, torso, '#5a2c14', 0.03, 0.25)
    cv.over(LINE, strokes([cr([(0.36, 0.44), (0.40, 0.455), (0.45, 0.44)], 3, closed=False),
                           cr([(0.40, 0.50), (0.403, 0.545)], 2, closed=False)], 0.0018) * 0.7)
    # necklaces
    for k, (rx, ry, w_) in enumerate(((0.045, 0.025, 0.006), (0.06, 0.05, 0.005), (0.07, 0.075, 0.004))):
        cv.over(GOLD, arc(0.405, 0.33, rx, ry, 10, 170, w_))
        cv.over(LINE, arc(0.405, 0.33, rx, ry, 10, 170, w_ + 0.002) - arc(0.405, 0.33, rx, ry, 10, 170, w_))
    cv.over('#c83a2a', ell(0.405, 0.408, 0.008, 0.01))
    # sacred thread across the chest
    thr = strokes([cr([(0.48, 0.345), (0.43, 0.43), (0.37, 0.52), (0.335, 0.585)], 3, closed=False)], 0.0035) * torso
    cv.over(WHITE, thr)
    # arms: elbows out, forearms meeting at the chest, palms joined
    for pts in ([(0.30, 0.36), (0.285, 0.46), (0.375, 0.445)], [(0.505, 0.36), (0.525, 0.46), (0.435, 0.445)]):
        a = brush(pts, 0.04, 0.75)
        fr(a, SKIN)
        soft_model(cv, a, '#5a2c14', 0.012, 0.2)
    for (x0, y0, x1, y1) in ((0.288, 0.395, 0.318, 0.40), (0.49, 0.40, 0.522, 0.395)):
        cv.over(GOLD, strokes([[(x0, y0), (x1, y1)]], 0.009))
    for (x0, x1) in ((0.355, 0.375), (0.433, 0.455)):
        cv.over(GOLD, strokes([[(x0, 0.432), (x0 + 0.004, 0.458)]], 0.006))
    palms = poly(cr([(0.385, 0.455), (0.392, 0.40), (0.405, 0.365), (0.418, 0.40), (0.425, 0.455), (0.405, 0.465)], 3))
    fr(palms, '#b47048')
    cv.over(LINE, strokes([[(0.405, 0.37), (0.405, 0.46)]], 0.0016))
    # neck and head
    neck = poly([(0.385, 0.29), (0.43, 0.29), (0.438, 0.345), (0.378, 0.345)])
    fr(neck, SKIN)
    face = poly(tf(threeq_pts(), hx, hy, s, flip=True))
    fr(face, '#ad6c40')
    soft_model(cv, face, '#5a2c14', 0.016, 0.22)
    # long-lidded eyes
    for ex, w_ in ((hx - 0.006, 0.03), (hx + 0.03, 0.022)):
        ep = almond(ex, hy - 0.006, w_, 0.006, tilt=-0.002)
        cv.over(WHITE, poly(ep))
        cv.over(BLACK, ell(ex + 0.004, hy - 0.006, 0.0042) * poly(ep))
        cv.over(LINE, brush(ep[:15], 0.004, 0.3))
        cv.over(LINE, strokes([ep[14:]], 0.0014))
        cv.over(LINE, brush(arcpts(ex, hy - 0.016, w_ * 0.6, 0.008, 200, 340, 8), 0.0032, 0.3))
    cv.over(LINE, strokes([[(hx + 0.016, hy - 0.005), (hx + 0.028, hy + 0.024), (hx + 0.016, hy + 0.028)]], 0.0018))
    mou = poly(cr([(hx + 0.0, hy + 0.04), (hx + 0.014, hy + 0.036), (hx + 0.03, hy + 0.04), (hx + 0.014, hy + 0.048)], 3))
    cv.over('#8a2a1a', mou)
    mst = brush([(hx - 0.012, hy + 0.04), (hx + 0.006, hy + 0.033), (hx + 0.02, hy + 0.034), (hx + 0.038, hy + 0.04)], 0.006, 0.25)
    cv.over(BLACK, mst)
    beard = poly(cr([(hx - 0.034, hy + 0.03), (hx - 0.02, hy + 0.055), (hx + 0.01, hy + 0.066), (hx + 0.034, hy + 0.052),
                     (hx + 0.036, hy + 0.06), (hx + 0.012, hy + 0.078), (hx - 0.022, hy + 0.068), (hx - 0.04, hy + 0.04)], 3))
    cv.over(BLACK, beard)
    # hair and the high jewelled knot
    hair = poly(cr([(hx - 0.052, hy - 0.01), (hx - 0.05, hy - 0.04), (hx - 0.02, hy - 0.06), (hx + 0.025, hy - 0.06),
                    (hx + 0.05, hy - 0.035), (hx + 0.04, hy - 0.03), (hx + 0.0, hy - 0.035), (hx - 0.03, hy - 0.02)], 4))
    cv.over(BLACK, hair)
    # tall conical jewelled crown (karanda makuta) over the gathered hair
    crown = poly(cr([(hx - 0.05, hy - 0.04), (hx - 0.047, hy - 0.075), (hx - 0.036, hy - 0.11), (hx - 0.022, hy - 0.14),
                     (hx - 0.008, hy - 0.158), (hx + 0.008, hy - 0.158), (hx + 0.022, hy - 0.14), (hx + 0.036, hy - 0.11),
                     (hx + 0.047, hy - 0.075), (hx + 0.05, hy - 0.04), (hx, hy - 0.05)], 4))
    fr(crown, GOLD)
    soft_model(cv, crown, '#7a4a10', 0.012, 0.3)
    for k in range(4):
        y = hy - 0.065 - k * 0.025
        w_ = 0.047 - k * 0.0095
        cv.over(LINE, strokes([cr([(hx - w_, y + 0.004), (hx, y - 0.002), (hx + w_, y + 0.004)], 3, closed=False)], 0.0016) * crown)
        cv.over('#c83a2a', dots([(hx + d * w_, y - 0.006, 0.0035) for d in (-0.55, 0.0, 0.55)]) * crown)
    fr(ell(hx, hy - 0.165, 0.009, 0.011), GOLD, 0.0018)
    cv.over('#c83a2a', ell(hx, hy - 0.165, 0.004))
    diad = strokes([cr([(hx - 0.052, hy - 0.038), (hx, hy - 0.052), (hx + 0.052, hy - 0.035)], 3, closed=False)], 0.008)
    cv.over(GOLD, diad)
    cv.over('#2a8a6a', dots([(hx + d, hy - 0.045 + abs(d) * 0.15, 0.0035) for d in (-0.035, -0.012, 0.012, 0.035)]))
    # heavy ear ornament: stretched lobe with a gold disc (far ear hidden)
    ear = poly(cr([(hx - 0.052, hy - 0.01), (hx - 0.062, hy - 0.004), (hx - 0.063, hy + 0.025), (hx - 0.054, hy + 0.04),
                   (hx - 0.046, hy + 0.02)], 3))
    fr(ear, SKIN, 0.0018)
    fr(ell(hx - 0.057, hy + 0.046, 0.014), GOLD, 0.0022)
    cv.over('#c83a2a', ell(hx - 0.057, hy + 0.046, 0.005))
    # --- border: band of lotus petals
    x0, y0, x1, y1 = VX0 + 0.042, 0.042, VX1 - 0.042, 1 - 0.042
    bd = sub(rect(XL, -0.1, XR, 1.1), rect(x0, y0, x1, y1, 0))
    cv.over(YOCH, bd)
    pet = []
    step = 0.034
    for t in np.arange(VX0 + 0.02, VX1, step):
        pet.append(tf(cr([(0, 0.4), (0.3, 0.0), (0, -0.55), (-0.3, 0.0)], 3), t, 0.022, 0.034))
        pet.append(tf(cr([(0, 0.4), (0.3, 0.0), (0, -0.55), (-0.3, 0.0)], 3), t, 0.978, 0.034, ang=180))
    for t in np.arange(0.03, 1.0, step):
        pet.append(tf(cr([(0, 0.4), (0.3, 0.0), (0, -0.55), (-0.3, 0.0)], 3), VX0 + 0.022, t, 0.034, ang=90))
        pet.append(tf(cr([(0, 0.4), (0.3, 0.0), (0, -0.55), (-0.3, 0.0)], 3), VX1 - 0.022, t, 0.034, ang=-90))
    pm = polys(pet) * bd
    cv.over('#e8cfb0', pm)
    cv.over('#c8705a', pm * np.clip(1 - sdist(pm) / (0.008 * U), 0, 1) * 0.5)
    cv.over(LINE, edge(pm, 0.0018) * bd)
    cv.flat(frame_rect(x0 - 0.005, y0 - 0.005, x1 + 0.005, y1 + 0.005, 0.005), LINE)
    cv.flat(frame_rect(x0, y0, x1, y1, 0.003), GRN)
    # --- lime plaster wear
    plaster(cv, rng, 0.08, 10, '#3a2010')
    flake = np.clip((noise(rng, 18, 3) - 0.70) * 5, 0, 1)
    cv.over('#e6d6b0', flake * 0.35)
    return fin(cv)


# ====================================================================== 5. AMANIRENAS - Meroitic sandstone relief
def hz_amanirenas():
    cv = Canvas(6105)
    rng = cv.rng
    SAND, FIG = '#cf9c80', '#d9ab8e'
    OCHRE, BLUE, GOLD = '#a8422a', '#3a6fa8', '#d6a43a'
    cv.fill(SAND)
    n = noise(rng, 5, 5)
    cv.img = np.clip(cv.img * (0.82 + 0.34 * n[..., None]), 0, 1)
    cv.mul((np.sin(YN * 52 + n * 5) * 0.5 + 0.5) * 0.06)
    paint_ok = np.clip(0.55 + 1.1 * (noise(rng, 12, 3) - 0.35), 0, 1)       # where the old paint survives

    def car(m, col=FIG, h=0.009, sh=0.55):
        relief(cv, m, col, h=h * 1.3, sh=min(0.85, sh * 1.35), gloss=0.08, amb=0.45, depth=1.5)
        cv.over('#4a2418', edge(m, 0.0016) * 0.35)

    def paint(m, col, a=0.75):
        cv.over(col, m * paint_ok * min(1.0, a * 1.15))

    # --- background: the pyramids of Meroe and a small Apedemak, in low relief
    gl = band(0.80, 0.806)
    groove(cv, gl * (XN < 0.40), 0.45, 0.2)
    for (px, pw, ph) in ((0.17, 0.05, 0.20), (0.255, 0.06, 0.24), (0.34, 0.045, 0.17)):
        pyr = poly([(px - pw, 0.80), (px, 0.80 - ph), (px + pw, 0.80)])
        car(pyr, SAND, h=0.005, sh=0.4)
        groove(cv, strokes([[(px - pw + k * 0.008, 0.80 - k * 0.032), (px + pw - k * 0.008, 0.80 - k * 0.032)]
                            for k in range(1, int(ph / 0.032))], 0.0012) * pyr, 0.3, 0.12)
        ch = rect(px + pw * 0.3, 0.765, px + pw * 0.3 + 0.03, 0.80)
        car(ch, SAND, h=0.003, sh=0.3)
    # Apedemak: lion-headed god, standing, staff in hand
    ax, ay = 0.215, 0.10
    god = []
    god.append(poly(cr([(ax - 0.03, ay + 0.05), (ax + 0.03, ay + 0.05), (ax + 0.035, ay + 0.12), (ax + 0.025, ay + 0.16),
                        (ax - 0.025, ay + 0.16), (ax - 0.032, ay + 0.12)], 3)))
    god.append(poly([(ax - 0.035, ay + 0.155), (ax + 0.04, ay + 0.155), (ax + 0.045, ay + 0.20), (ax - 0.038, ay + 0.20)]))
    god.append(polys([[(ax - 0.022, ay + 0.20), (ax - 0.008, ay + 0.20), (ax - 0.012, ay + 0.265), (ax - 0.03, ay + 0.27)],
                      [(ax + 0.01, ay + 0.20), (ax + 0.024, ay + 0.20), (ax + 0.035, ay + 0.265), (ax + 0.018, ay + 0.27)]]))
    mane = poly(cr([(ax - 0.035, ay + 0.065), (ax - 0.042, ay + 0.02), (ax - 0.025, ay - 0.018), (ax + 0.005, ay - 0.026),
                    (ax + 0.025, ay - 0.012), (ax + 0.03, ay + 0.03), (ax + 0.02, ay + 0.065)], 4))
    muz = poly(cr([(ax + 0.012, ay - 0.008), (ax + 0.04, ay - 0.004), (ax + 0.058, ay + 0.012), (ax + 0.056, ay + 0.03),
                   (ax + 0.04, ay + 0.038), (ax + 0.02, ay + 0.036)], 3))
    staff = rect(ax + 0.055, ay - 0.02, ax + 0.06, ay + 0.27)
    arm_ = brush([(ax + 0.02, ay + 0.07), (ax + 0.045, ay + 0.11), (ax + 0.058, ay + 0.09)], 0.012, 0.8)
    for m in god + [mane, muz, staff, arm_]:
        car(m, SAND, h=0.004, sh=0.4)
    groove(cv, strokes([[(ax + 0.012, ay + 0.02), (ax + 0.012 + 0.045 * math.cos(a), ay + 0.02 + 0.045 * math.sin(a))]
                        for a in np.radians(np.arange(100, 280, 22))], 0.0014) * grow(mane, -0.003), 0.4, 0.15)
    car(ell(ax, ay - 0.04, 0.016), SAND, h=0.004, sh=0.3)
    groove(cv, ell(ax + 0.036, ay + 0.012, 0.003), 0.5, 0.2)
    # --- the spear and the arrows held in the raised hand
    spear = rect(0.778, 0.06, 0.786, 1.02)
    car(spear, FIG, h=0.003, sh=0.45)
    sp_tip = poly(cr([(0.782, 0.022), (0.796, 0.06), (0.782, 0.085), (0.768, 0.06)], 3))
    car(sp_tip, FIG, h=0.004)
    paint(sp_tip, '#8a8a90', 0.5)
    arrows = []
    for k, (bx, tx) in enumerate(((0.70, 0.80), (0.712, 0.815), (0.724, 0.83), (0.738, 0.843))):
        arrows.append(strokes([[(bx, 0.48), (tx, 0.14)]], 0.005))
    am = union(*arrows)
    car(am, FIG, h=0.002, sh=0.4)
    heads = []
    fl = []
    for (bx, tx) in ((0.70, 0.80), (0.712, 0.815), (0.724, 0.83), (0.738, 0.843)):
        heads.append([(tx - 0.008, 0.15), (tx + 0.006, 0.112), (tx + 0.01, 0.152)])
        fl.append([(bx - 0.008, 0.47), (bx + 0.002, 0.43), (bx + 0.014, 0.442), (bx + 0.006, 0.48)])
    car(polys(heads), FIG, h=0.003)
    car(polys(fl), FIG, h=0.003)
    paint(polys(fl), OCHRE, 0.6)
    # --- ribbons of the diadem falling down her back
    rib = polys([cr([(0.45, 0.20), (0.47, 0.20), (0.455, 0.40), (0.44, 0.58), (0.42, 0.585), (0.43, 0.40)], 3),
                 cr([(0.43, 0.205), (0.448, 0.205), (0.425, 0.40), (0.405, 0.55), (0.388, 0.55), (0.405, 0.40)], 3)])
    car(rib, FIG, h=0.005)
    paint(rib, OCHRE, 0.55)
    # --- the queen: broad, full figure in a long robe (profile facing right)
    robe = poly(cr([(0.47, 0.33), (0.60, 0.33), (0.675, 0.37), (0.71, 0.44), (0.705, 0.53), (0.725, 0.64), (0.74, 0.78),
                    (0.75, 1.03), (0.39, 1.03), (0.385, 0.85), (0.375, 0.70), (0.39, 0.55), (0.405, 0.43), (0.43, 0.36)], 5))
    car(robe, FIG, h=0.016, sh=0.65)
    paint(robe, '#c26a4c', 0.35)
    folds = [cr([(0.45 + k * 0.05, 0.66), (0.44 + k * 0.055, 0.85), (0.43 + k * 0.06, 1.02)], 3, closed=False) for k in range(6)]
    groove(cv, strokes(folds, 0.002) * grow(robe, -0.005), 0.35, 0.2)
    # fringed sash falling diagonally across the robe
    sash = poly([(0.40, 0.56), (0.42, 0.53), (0.735, 0.74), (0.73, 0.79)])
    car(sash * robe, lighten(FIG, 0.04), h=0.005, sh=0.4)
    paint(sash * robe, OCHRE, 0.7)
    fri = [[(0.43 + k * 0.022, 0.585 + k * 0.0145), (0.425 + k * 0.022, 0.615 + k * 0.0145)] for k in range(14)]
    groove(cv, strokes(fri, 0.0016) * robe, 0.4, 0.2)
    # back arm hanging, hand holding the tasselled cord
    armB = poly(brush_pts([(0.45, 0.37), (0.42, 0.48), (0.425, 0.58)], 0.05, 0.8))
    car(armB, FIG, h=0.01)
    handB = poly(cr([(0.41, 0.575), (0.44, 0.575), (0.445, 0.61), (0.425, 0.62), (0.408, 0.605)], 3))
    car(handB, FIG, h=0.005)
    # tasselled cord over the front shoulder, down to the hand
    cord = strokes([cr([(0.635, 0.34), (0.60, 0.40), (0.52, 0.50), (0.45, 0.585)], 4, closed=False)], 0.008)
    car(cord, FIG, h=0.003, sh=0.35)
    paint(cord, OCHRE, 0.8)
    tas = polys([[(0.425 + k * 0.012, 0.615), (0.428 + k * 0.012, 0.66), (0.418 + k * 0.012, 0.66)] for k in range(3)])
    car(tas, FIG, h=0.003)
    paint(tas, OCHRE, 0.8)
    # broad collar
    coll = poly(cr([(0.50, 0.32), (0.56, 0.335), (0.64, 0.335), (0.675, 0.36), (0.66, 0.405), (0.60, 0.42), (0.53, 0.405),
                    (0.48, 0.37)], 4))
    car(coll, FIG, h=0.008)
    rings_ = [cr([(0.49, 0.335 + k * 0.018), (0.57, 0.355 + k * 0.02), (0.665, 0.355 + k * 0.016)], 3, closed=False) for k in range(4)]
    groove(cv, strokes(rings_, 0.0018) * coll, 0.4, 0.2)
    cv.over(BLUE, coll * paint_ok * 0.55 * (np.sin(YN * 330) > 0))
    cv.over(GOLD, coll * paint_ok * 0.55 * (np.sin(YN * 330) <= 0))
    # front arm raised, fist round spear and arrows
    armF = poly(brush_pts([(0.64, 0.37), (0.705, 0.43), (0.76, 0.33)], 0.052, 0.75))
    car(armF, FIG, h=0.01)
    fist = poly(cr([(0.745, 0.295), (0.79, 0.29), (0.80, 0.33), (0.78, 0.35), (0.748, 0.34)], 3))
    car(fist, FIG, h=0.006)
    groove(cv, strokes([[(0.75, 0.305 + k * 0.012), (0.79, 0.303 + k * 0.012)] for k in range(3)], 0.0015) * fist, 0.4, 0.2)
    bang = strokes([[(0.70, 0.395), (0.725, 0.41)], [(0.705, 0.385), (0.73, 0.40)]], 0.008)
    car(bang, FIG, h=0.003)
    paint(bang, GOLD, 0.8)
    # --- head: full face, profile facing right
    hx, hy, s = 0.572, 0.222, 0.19

    def Lp(pts):
        return tf(pts, hx, hy, s, flip=True)
    head = poly(Lp(profile_pts(nose=1.1, slope=0.04, chin=0.015, lip=1.2, jaw=-0.02, back=0.03)))
    car(head, FIG, h=0.013, sh=0.6)
    e = Lp([(-0.22, -0.03)])[0]
    ep = almond(e[0], e[1], 0.042, 0.012, inner_drop=0.0)
    ep = mirror(ep, e[0])
    groove(cv, strokes([ep], 0.003, closed=True), 0.55, 0.3)
    groove(cv, ell(e[0] + 0.007, e[1] + 0.001, 0.0065), 0.55, 0.25)
    groove(cv, strokes([mirror(arcpts(e[0], e[1] + 0.004, 0.032, 0.01, 0, 25, 4), e[0])], 0.003), 0.5, 0.2)
    groove(cv, brush(Lp(cr([(-0.36, -0.10), (-0.25, -0.13), (-0.10, -0.11)], 4, closed=False)), 0.006, 0.4), 0.5, 0.25)
    groove(cv, strokes([Lp([(-0.385, 0.238), (-0.34, 0.243)])], 0.0018), 0.45, 0.2)
    groove(cv, strokes([Lp([(-0.43, 0.13), (-0.37, 0.15), (-0.40, 0.17)])], 0.0018), 0.5, 0.2)
    groove(cv, strokes([Lp(cr([(-0.30, 0.20), (-0.26, 0.26), (-0.30, 0.31)], 3, closed=False))], 0.0016), 0.25, 0.15)
    # heavy gold earring
    eo = Lp([(0.07, 0.17)])[0]
    er = ring(eo[0], eo[1] + 0.012, 0.016, 0.02, 0.006)
    car(er, FIG, h=0.004)
    paint(er, GOLD, 0.9)
    # close skullcap crown with diadem, double uraeus at the brow
    cap = poly(Lp(cr([(-0.36, -0.16), (-0.38, -0.38), (-0.22, -0.56), (0.05, -0.62), (0.32, -0.55), (0.47, -0.32),
                      (0.48, -0.05), (0.44, 0.16), (0.28, 0.12), (0.18, -0.12), (-0.05, -0.17)], 5)))
    car(cap, FIG, h=0.012)
    curls = [tuple(Lp([(u, v)])[0]) + (0.007,) for v in np.arange(-0.50, 0.0, 0.085) for u in np.arange(-0.26, 0.44, 0.09)]
    cm = dots(curls) * grow(cap, -0.008)
    groove(cv, edge(cm, 0.0016), 0.4, 0.2)
    paint(cap, '#3a3030', 0.35)
    earA = poly(Lp(cr([(0.02, -0.08), (0.12, -0.10), (0.15, 0.03), (0.10, 0.13), (0.04, 0.10)], 4)))
    car(earA, FIG, h=0.005)
    groove(cv, strokes([Lp(cr([(0.10, -0.05), (0.07, 0.02), (0.09, 0.08)], 3, closed=False))], 0.0016), 0.4, 0.2)
    dia = poly(Lp(cr([(-0.38, -0.16), (0.0, -0.22), (0.46, -0.12), (0.47, -0.24), (0.0, -0.32), (-0.40, -0.27)], 3)))
    car(dia, FIG, h=0.006)
    paint(dia, GOLD, 0.85)
    # two rearing cobras at the brow: coiled tails on the band, bodies upright, hoods spread
    for k, du in enumerate((0.0, 0.10)):
        body_ = brush(Lp(cr([(-0.30 + du, -0.27), (-0.40 + du, -0.30), (-0.42 + du, -0.40), (-0.40 + du, -0.52)], 3,
                            closed=False)), 0.012, 0.6)
        hood_c = Lp([(-0.40 + du, -0.56)])[0]
        hood = ell(hood_c[0], hood_c[1], 0.009, 0.016)
        ur = union(body_, hood)
        car(ur, FIG, h=0.004, sh=0.6)
        paint(ur, GOLD, 0.9)
        paint(ell(hood_c[0], hood_c[1] + 0.003, 0.004, 0.008), BLUE, 0.8)
    # --- weathering of Nubian sandstone
    plaster(cv, rng, 0.09, 11, '#3a2014')
    wear = np.clip((noise(rng, 14, 3) - 0.62) * 4, 0, 1)
    cv.over(lighten(SAND, 0.12), wear * 0.3)
    rim = sub(rect(XL, -0.1, XR, 1.1), poly(cr([(VX0 + 0.025, 0.028), (0.5, 0.02), (VX1 - 0.028, 0.03), (VX1 - 0.022, 0.5),
                                               (VX1 - 0.03, 0.975), (0.5, 0.98), (VX0 + 0.024, 0.972), (VX0 + 0.03, 0.5)], 6), 2.0))
    cv.mul(blur(rim, 0.008), 0.55)
    return fin(cv)


# ====================================================================== 6. AL-HASAN IBN SULAIMAN - Maqamat painting in a Kilwa niche
def hz_al_hasan():
    cv = Canvas(6106)
    rng = cv.rng
    CREAM, OL, RED, LAPIS, GRN, GOLD = '#efe3c2', '#2a1a12', '#b8352a', '#2a4a92', '#3f7a4a', '#d4a12e'
    CORAL, CORALD, SKIN, WHITE = '#d6cbb0', '#a89c80', '#9a6440', '#f6f2e6'

    def pp(m, col, w=0.0026):
        pf(cv, m, col, w, OL)

    # --- coral-stone wall
    cv.fill(CORAL)
    n = noise(rng, 9, 4)
    cv.img = np.clip(cv.img * (0.86 + 0.24 * n[..., None]), 0, 1)
    pores = dots([(VX0 + rng.random() * 0.8, rng.random(), 0.0015 + rng.random() * 0.004) for _ in range(500)])
    cv.mul(pores, 0.3)
    cv.mul(strokes([[(XL, y), (XR, y)] for y in np.arange(0.05, 1.0, 0.07)], 0.0016), 0.12)
    # pointed niche: arch apex 0.075, springing 0.33
    L, R_, ys, ya = 0.235, 0.765, 0.36, 0.05

    def arch_pts(l, r, ys_, ya_, yb=1.05):
        """Two-centred pointed arch: jambs from yb up to the springing ys_, apex at ya_."""
        cx = (l + r) / 2
        w, h = cx - l, ys_ - ya_
        d = (h * h - w * w) / (2 * w)
        rad = w + d
        t1 = math.atan2(-h, -d)
        left = [(l, yb), (l, ys_)] + [(cx + d + rad * math.cos(t), ys_ + rad * math.sin(t)) for t in np.linspace(-math.pi, t1, 24)[1:]]
        right = [(2 * cx - x, y) for (x, y) in left[::-1]]
        return left + right[1:]
    opening = poly(arch_pts(L, R_, ys, ya))
    plaster_band = sub(poly(arch_pts(L - 0.03, R_ + 0.03, ys, ya - 0.035)), opening)
    cv.over('#ece4d0', plaster_band)
    cv.over(CORALD, edge(plaster_band, 0.003))
    cv.mul(sub(poly(arch_pts(L - 0.045, R_ + 0.045, ys, ya - 0.05)), poly(arch_pts(L - 0.03, R_ + 0.03, ys, ya - 0.035))), 0.15)
    # inset bowls: green celadon and blue-and-white
    def bowl(x, y, r, kind):
        rim = ell(x, y, r)
        cv.mul(blur(shift(rim, -0.003, -0.004), 0.004), 0.4)
        if kind == 'c':
            cv.over(rgrad(x - r * 0.3, y - r * 0.3, r * 1.4, '#a8d0b0', '#5f8e6e'), rim)
            cv.over('#4a7a5a', strokes([[(x + r * 0.35 * math.cos(a), y + r * 0.35 * math.sin(a)),
                                         (x + r * 0.9 * math.cos(a), y + r * 0.9 * math.sin(a))] for a in np.linspace(0, 6.28, 13)[:-1]],
                                       0.0014) * 0.6)
        else:
            cv.over('#f4f6f6', rim)
            cv.over('#2a4aa0', ring(x, y, r * 0.86, r * 0.86, r * 0.16))
            cv.over('#2a4aa0', ell(x, y, r * 0.36))
            cv.over('#f4f6f6', ell(x, y, r * 0.18))
            cv.over('#2a4aa0', dots([(x + r * 0.58 * math.cos(a), y + r * 0.58 * math.sin(a), r * 0.08) for a in np.linspace(0, 6.28, 9)[:-1]]))
        cv.over('#ffffff', arc(x, y, r * 0.8, r * 0.8, 200, 250, r * 0.12) * 0.6)
        cv.over('#6a6050', edge(rim, 0.0018))
    for (x, y, r, k) in ((0.165, 0.09, 0.028, 'b'), (0.835, 0.09, 0.028, 'b'),
                         (0.165, 0.27, 0.022, 'c'), (0.835, 0.27, 0.022, 'c'), (0.163, 0.47, 0.022, 'b'), (0.837, 0.47, 0.022, 'b'),
                         (0.163, 0.67, 0.022, 'c'), (0.837, 0.67, 0.022, 'c'), (0.163, 0.86, 0.022, 'b'), (0.837, 0.86, 0.022, 'b')):
        bowl(x, y, r, k)
    # --- beyond the niche: sky, the sea, a sewn mtepe with a mat sail
    cv.over(vgrad('#f4ead0', '#e6d6aa', 0.07, 0.60), opening * band(-0.1, 0.60))
    sea = opening * band(0.60, 0.80)
    cv.over(vgrad('#3a6aa8', LAPIS, 0.60, 0.80), sea)
    waves = []
    for j, y in enumerate(np.arange(0.625, 0.80, 0.03)):
        for x in np.arange(L + (0.025 if j % 2 else 0), R_, 0.05):
            waves.append(spiral(x, y, 0.009, 0.9, ang=180))
    cv.over('#e8f0f8', strokes(waves, 0.0018) * sea * 0.85)
    floor_ = opening * band(0.80, 1.1)
    cv.over('#d8c8a0', floor_)
    cv.over(OL, edge(floor_ + sea, 0.002) * band(0.795, 0.81))
    hull = poly(cr([(0.63, 0.605), (0.75, 0.605), (0.765, 0.585), (0.755, 0.625), (0.70, 0.64), (0.645, 0.635), (0.625, 0.59)], 3))
    mast = rect(0.692, 0.46, 0.697, 0.61)
    sail = poly([(0.655, 0.475), (0.735, 0.47), (0.74, 0.585), (0.66, 0.59)])
    pp(mast, '#5a3a22', 0.0014)
    pp(sail, '#d8b878', 0.0022)
    cv.over('#9a7a40', strokes([[(0.656, y), (0.74, y - 0.004)] for y in np.arange(0.49, 0.59, 0.016)], 0.0014) * sail)
    pp(hull, '#6a4024', 0.0022)
    cv.over('#e8d8b0', strokes([[(0.645, 0.615), (0.75, 0.612)]], 0.0012) * hull)
    # --- al-Hasan: gold disc of rank behind the head
    hx, hy, s = 0.50, 0.255, 0.118
    halo = ell(hx, hy - 0.02, 0.098)
    pp(halo, GOLD, 0.0026)
    cv.over('#f0c860', ring(hx, hy - 0.02, 0.085, 0.085, 0.003))
    # robe, long and white, with stylised folds
    robe = poly(cr([(0.445, 0.33), (0.555, 0.33), (0.60, 0.40), (0.615, 0.60), (0.635, 0.80), (0.645, 0.905), (0.50, 0.915),
                    (0.355, 0.905), (0.365, 0.80), (0.385, 0.60), (0.40, 0.40)], 4))
    shoes = polys([cr([(0.43, 0.90), (0.475, 0.90), (0.48, 0.925), (0.42, 0.93)], 2),
                   cr([(0.525, 0.90), (0.57, 0.90), (0.585, 0.93), (0.52, 0.925)], 2)])
    pp(shoes, RED, 0.002)
    pp(robe, WHITE)
    # stylised drapery: long falling folds and nested hooks, as al-Wasiti draws them
    fl = []
    for k in range(4):
        x = 0.445 + k * 0.035
        fl.append(cr([(x, 0.58), (x - 0.01, 0.70), (x + 0.004, 0.80), (x - 0.006, 0.90)], 3, closed=False))
    hooks = []
    for k in range(3):
        y = 0.62 + k * 0.07
        hooks.append(cr([(0.41, y), (0.44, y + 0.03), (0.47, y + 0.012)], 3, closed=False))
        hooks.append(cr([(0.59, y + 0.02), (0.56, y + 0.05), (0.53, y + 0.03)], 3, closed=False))
    cv.over('#7a86a8', strokes(fl, 0.0024) * robe)
    cv.over('#7a86a8', strokes(hooks, 0.0022) * robe * 0.85)
    cv.over('#c8cde0', inner_edge(robe, 0.008) * 0.5)
    # striped cloak over the shoulders, open in front
    cloak = poly(cr([(0.43, 0.32), (0.39, 0.37), (0.365, 0.50), (0.345, 0.70), (0.34, 0.82), (0.395, 0.83), (0.42, 0.62),
                     (0.445, 0.42), (0.50, 0.36), (0.555, 0.42), (0.58, 0.62), (0.605, 0.83), (0.66, 0.82), (0.655, 0.70),
                     (0.635, 0.50), (0.61, 0.37), (0.57, 0.32)], 4))
    pp(cloak, '#c84a32')
    stripes = [[(x, 0.30), (x - 0.02 * (0.5 - x) * 4, 0.86)] for x in np.arange(0.335, 0.67, 0.022)]
    cv.over(GOLD, strokes(stripes, 0.004) * cloak)
    cv.over(LAPIS, strokes([[(x + 0.011, 0.30), (x + 0.011 - 0.02 * (0.5 - x) * 4, 0.86)] for x in np.arange(0.335, 0.67, 0.044)],
                           0.003) * cloak)
    cv.over(OL, edge(cloak, 0.0026))
    tiraz = strokes([[(0.37, 0.43), (0.40, 0.425)], [(0.60, 0.425), (0.63, 0.43)]], 0.012)
    # arm out with the gold coin (picture left)
    sl = poly(cr([(0.43, 0.36), (0.395, 0.40), (0.35, 0.445), (0.33, 0.46), (0.345, 0.485), (0.375, 0.475), (0.42, 0.45),
                  (0.45, 0.42)], 4))
    pp(sl, WHITE)
    cv.over(GOLD, strokes([[(0.355, 0.44), (0.37, 0.475)]], 0.009) * sl)
    cv.over(OL, edge(sl, 0.0024))
    hand = poly(cr([(0.335, 0.455), (0.31, 0.45), (0.295, 0.455), (0.30, 0.47), (0.325, 0.48), (0.345, 0.475)], 3))
    pp(hand, SKIN, 0.002)
    coin = ell(0.292, 0.443, 0.016)
    pp(coin, '#f2c84a', 0.002)
    cv.over('#a87418', ring(0.292, 0.443, 0.011, 0.011, 0.0018))
    cv.over('#fff0b0', arc(0.292, 0.443, 0.013, 0.013, 200, 260, 0.003))
    cv.over(OL, strokes([[(0.30, 0.462), (0.325, 0.468)]], 0.0014))
    # the book held at the waist (picture right)
    sl2 = poly(cr([(0.57, 0.36), (0.60, 0.42), (0.61, 0.50), (0.585, 0.53), (0.56, 0.50), (0.555, 0.43)], 4))
    pp(sl2, WHITE)
    book = poly([(0.535, 0.475), (0.615, 0.47), (0.62, 0.565), (0.54, 0.57)])
    pp(book, '#8a2a20')
    cv.over(GOLD, ring(0.578, 0.52, 0.018, 0.022, 0.003))
    cv.over(GOLD, frame_rect(0.545, 0.482, 0.61, 0.56, 0.0025))
    cv.over('#f0e6c8', rect(0.615, 0.476, 0.62, 0.562))
    hand2 = poly(cr([(0.585, 0.50), (0.61, 0.495), (0.63, 0.51), (0.62, 0.53), (0.59, 0.53)], 3))
    pp(hand2, SKIN, 0.002)
    # head three-quarter left: beard, turban
    neck = rect(0.48, 0.30, 0.52, 0.345)
    pp(neck, SKIN, 0.002)
    face = poly(tf(threeq_pts(), hx, hy, s))
    pp(face, SKIN)
    beard = poly(cr([(hx - 0.048, hy + 0.0), (hx - 0.045, hy + 0.04), (hx - 0.03, hy + 0.075), (hx - 0.005, hy + 0.09),
                     (hx + 0.025, hy + 0.08), (hx + 0.045, hy + 0.04), (hx + 0.048, hy + 0.0), (hx + 0.03, hy + 0.02),
                     (hx + 0.0, hy + 0.045), (hx - 0.03, hy + 0.03)], 4))
    pp(beard, '#2a1c16', 0.0018)
    cv.over('#5a4030', strokes([cr([(hx - 0.03 + k * 0.015, hy + 0.04), (hx - 0.032 + k * 0.016, hy + 0.07)], 2, closed=False)
                                for k in range(5)], 0.0014) * beard)
    mou = strokes([[(hx - 0.022, hy + 0.04), (hx - 0.006, hy + 0.042)]], 0.003)
    cv.over('#8a3a2a', mou)
    cv.over('#2a1c16', brush([(hx - 0.04, hy + 0.033), (hx - 0.015, hy + 0.028), (hx + 0.01, hy + 0.034)], 0.005, 0.3))
    for ex, w_ in ((hx + 0.006, 0.022), (hx - 0.03, 0.016)):
        ep = almond(ex, hy - 0.006, w_, 0.006, tilt=0.002)
        cv.over(WHITE, poly(ep))
        cv.over(OL, ell(ex - 0.003, hy - 0.005, 0.0038) * poly(ep))
        cv.over(OL, brush(ep[:15], 0.0034, 0.3))
    cv.over(OL, brush([(hx - 0.044, hy - 0.022), (hx - 0.026, hy - 0.028), (hx - 0.012, hy - 0.022)], 0.0045, 0.3))
    cv.over(OL, brush([(hx - 0.004, hy - 0.024), (hx + 0.014, hy - 0.03), (hx + 0.032, hy - 0.024)], 0.0048, 0.3))
    cv.over(OL, strokes([[(hx - 0.017, hy - 0.014), (hx - 0.03, hy + 0.017), (hx - 0.018, hy + 0.022)]], 0.002))
    tur = poly(cr([(hx - 0.06, hy - 0.025), (hx - 0.075, hy - 0.07), (hx - 0.055, hy - 0.115), (hx - 0.01, hy - 0.135),
                   (hx + 0.04, hy - 0.13), (hx + 0.075, hy - 0.10), (hx + 0.08, hy - 0.055), (hx + 0.06, hy - 0.025),
                   (hx + 0.0, hy - 0.04)], 4))
    pp(tur, WHITE)
    wr = [cr([(hx - 0.07, hy - 0.04 - k * 0.022), (hx + 0.0, hy - 0.07 - k * 0.018), (hx + 0.075, hy - 0.05 - k * 0.022)], 3,
             closed=False) for k in range(4)]
    cv.over('#9aa4b8', strokes(wr, 0.0022) * tur)
    tail = poly(cr([(hx + 0.06, hy - 0.04), (hx + 0.085, hy - 0.02), (hx + 0.09, hy + 0.06), (hx + 0.072, hy + 0.08),
                    (hx + 0.064, hy + 0.0)], 3))
    pp(tail, WHITE, 0.0022)
    # the niche's carved plaster edge last (frames the figure from behind only at the top)
    cv.over(OL, edge(opening, 0.003) * band(0.0, 0.80) * (1 - grow(halo, 0.004)) * (1 - tur))
    return fin(cv)


# ====================================================================== 7. MVEMBA A NZINGA - Kongo prestige sculpture on raffia cloth
def kongo_cross_pts(cx, cy, s):
    """Kongo brass cross: broad arms ending in trefoil knobs, ring at the crossing -> (bars mask, knob dots list)."""
    bars = union(rect(cx - 0.11 * s, cy - 0.40 * s, cx + 0.11 * s, cy + 0.62 * s), rect(cx - 0.40 * s, cy - 0.11 * s, cx + 0.40 * s, cy + 0.11 * s))
    kn = []
    for (dx, dy, L) in ((0, -1, 0.40), (0, 1, 0.62), (-1, 0, 0.40), (1, 0, 0.40)):
        ex, ey = cx + dx * L * s, cy + dy * L * s
        px, py = -dy, dx
        kn.append((ex + dx * 0.08 * s, ey + dy * 0.08 * s, 0.10 * s))
        kn.append((ex + px * 0.12 * s, ey + py * 0.12 * s, 0.085 * s))
        kn.append((ex - px * 0.12 * s, ey - py * 0.12 * s, 0.085 * s))
    return bars, kn


def hz_mvemba_a_nzinga():
    cv = Canvas(6107)
    rng = cv.rng
    STRAW, BLK, RRED = '#cdb27a', '#2a2018', '#9a3a22'
    WOOD, BRASS, KAOLIN, CAM = '#4a2e1e', '#d6a840', '#ece6d6', '#8e3a22'
    # --- raffia cloth: plaited interlace of black and red bands on natural straw
    cv.fill(STRAW)
    wv = ((np.sin(XN * U * 0.9) > 0) ^ (np.sin(YN * U * 0.9) > 0)).astype(np.float32)
    cv.mul(wv * 0.07)
    cv.img = np.clip(cv.img * (0.92 + 0.12 * noise(rng, 30, 2)[..., None]), 0, 1)
    p = 0.11
    u = (XN + YN) / p
    v = (XN - YN) / p
    du = np.abs((u % 1.0) - 0.5)
    dv = np.abs((v % 1.0) - 0.5)
    bw = 0.13
    b1 = np.clip((bw - du) * p * U / 1.0, 0, 1).astype(np.float32)
    b2 = np.clip((bw - dv) * p * U / 1.0, 0, 1).astype(np.float32)
    par = ((np.floor(u) + np.floor(v)) % 2 == 0).astype(np.float32)
    colsel = (np.floor(u) % 2 == 0)
    c1 = np.where(colsel[..., None], C(BLK), C(RRED))
    c2 = np.where((np.floor(v) % 2 == 0)[..., None], C(RRED), C(BLK))
    top2 = par
    cv.over(c1, b1 * (1 - b2 * top2))
    cv.over(c2, b2 * (1 - b1 * (1 - top2)))
    ch = np.abs(((u + v) * 6) % 1.0 - 0.5) < 0.18
    cv.mul((b1 + b2).clip(0, 1) * ch * 0.25)
    kn = (np.abs((u % 1.0) - 0.5) > 0.36) & (np.abs((v % 1.0) - 0.5) > 0.36)
    cv.mul(kn.astype(np.float32) * 0.0)
    cen = dots([((i + j) * p / 2, (i - j) * p / 2, 0.012) for i in range(-6, 22) for j in range(-12, 12)
                if 0.0 < (i - j) * p / 2 < 1.0 and XL < (i + j) * p / 2 < XR])
    # centres of the diamonds: small knotted squares
    cens = []
    for i in range(-10, 30):
        for j in range(-20, 20):
            x = (i + j + 1) * p / 2
            y = (i - j) * p / 2
            if -0.05 < y < 1.05 and XL < x < XR:
                cens.append([(x, y - 0.014), (x + 0.014, y), (x, y + 0.014), (x - 0.014, y)])
    cm = polys(cens)
    cv.over(BLK, cm * 0.85)
    cv.over(STRAW, grow(cm, -0.005) * 0.9)
    cv.mul(blur(rect(XL, -0.1, XR, 1.1) - rect(VX0 + 0.02, 0.02, VX1 - 0.02, 0.98, 2.0), 0.01), 0.4)

    def wood(m, col=WOOD, h=0.02, gloss=0.55, sh=0.55, amb=0.35):
        cv.shape(m, col, bevel=h, depth=1.3, gloss=gloss, shadow=sh, sh_off=(0.008, 0.012), sh_blur=0.01, outline=0.5,
                 ow=0.004, ambient=amb, grad=0.14)

    def cut(m, d=0.55, l=0.22):
        groove(cv, m, d, l, lc='#c89a70', off=0.0016)
    # --- base and crossed legs in a raffia wrapper
    base = poly(cr([(0.25, 0.87), (0.75, 0.87), (0.77, 0.91), (0.75, 0.955), (0.25, 0.955), (0.23, 0.91)], 3))
    wood(base, '#3a2418', h=0.012)
    cut(strokes([[(0.24, 0.91), (0.76, 0.91)]], 0.003))
    legs = poly(cr([(0.27, 0.70), (0.40, 0.665), (0.60, 0.665), (0.73, 0.70), (0.775, 0.79), (0.74, 0.865), (0.60, 0.885),
                    (0.40, 0.885), (0.26, 0.865), (0.225, 0.79)], 5))
    wood(legs, '#5a3624', h=0.03)
    cv.over(CAM, legs * 0.35)
    dia = []
    for j, y in enumerate(np.arange(0.70, 0.88, 0.035)):
        for x in np.arange(0.25 + (0.025 if j % 2 else 0), 0.76, 0.05):
            dia.append([(x, y - 0.016), (x + 0.022, y), (x, y + 0.016), (x - 0.022, y)])
    cut(strokes(dia, 0.0022, closed=True) * grow(legs, -0.01))
    feet = polys([cr([(0.40, 0.80), (0.47, 0.79), (0.50, 0.81), (0.48, 0.835), (0.40, 0.835)], 3),
                  cr([(0.60, 0.80), (0.53, 0.79), (0.50, 0.81), (0.52, 0.835), (0.60, 0.835)], 3)])
    wood(feet, WOOD, h=0.01)
    # --- torso
    torso = poly(cr([(0.42, 0.405), (0.33, 0.42), (0.29, 0.47), (0.31, 0.56), (0.355, 0.68), (0.645, 0.68), (0.69, 0.56),
                     (0.71, 0.47), (0.67, 0.42), (0.58, 0.405)], 5))
    wood(torso, WOOD, h=0.05)
    cut(strokes([cr([(0.40, 0.53), (0.45, 0.545), (0.50, 0.535)], 3, closed=False),
                 cr([(0.50, 0.535), (0.55, 0.545), (0.60, 0.53)], 3, closed=False)], 0.0024) * torso, 0.4, 0.2)
    cv.over(KAOLIN, dots([(0.40 + k * 0.025, 0.60, 0.004) for k in range(9)]) * 0.0)
    wrap_top = poly(cr([(0.355, 0.652), (0.645, 0.652), (0.652, 0.678), (0.348, 0.678)], 2))
    wood(wrap_top, '#5a3422', h=0.006)
    cv.over(CAM, wrap_top * 0.25)
    cut(strokes([[(0.355, 0.665), (0.645, 0.665)]], 0.002) * wrap_top)
    # leopard-tooth necklace
    teeth = []
    for k, a in enumerate(np.linspace(20, 160, 13)):
        r_ = math.radians(a)
        bx_, by_ = 0.5 + 0.13 * math.cos(r_), 0.40 + 0.075 * math.sin(r_)
        tx_, ty_ = 0.5 + 0.17 * math.cos(r_), 0.40 + 0.115 * math.sin(r_)
        nx_, ny_ = -math.sin(r_) * 0.008, math.cos(r_) * 0.008
        teeth.append([(bx_ + nx_, by_ - ny_ * 0), (tx_, ty_), (bx_ - nx_, by_)])
    tm = polys(teeth)
    cv.shape(tm, KAOLIN, bevel=0.005, gloss=0.5, shadow=0.45, outline=0.6, ow=0.003, ambient=0.6)
    cord = arc(0.5, 0.40, 0.13, 0.075, 15, 165, 0.006)
    cv.shape(cord, BRASS, bevel=0.003, gloss=0.6, shadow=0.3, outline=0.4, ow=0.002)
    # arm to the crucifix (picture left) and arm to the letter (picture right)
    armR = poly(brush_pts([(0.32, 0.45), (0.30, 0.56), (0.36, 0.60), (0.43, 0.575)], 0.06, 0.8))
    wood(armR, WOOD, h=0.025)
    armL = poly(brush_pts([(0.68, 0.45), (0.71, 0.56), (0.70, 0.66), (0.66, 0.72)], 0.06, 0.8))
    for (x0, y0, x1, y1) in ((0.29, 0.50, 0.335, 0.50), (0.68, 0.50, 0.725, 0.50)):
        for k in range(3):
            cv.shape(strokes([[(x0, y0 + k * 0.012), (x1, y1 + k * 0.012)]], 0.008), BRASS, bevel=0.003, gloss=0.6,
                     shadow=0.35, outline=0.4, ow=0.002)
    # brass crucifix held against the chest
    bars, knobs = kongo_cross_pts(0.465, 0.505, 0.12)
    crx = union(bars, dots(knobs))
    cv.shape(crx, BRASS, bevel=0.006, gloss=0.65, shadow=0.55, outline=0.55, ow=0.003, ambient=0.45)
    chr_ = union(ell(0.465, 0.478, 0.006), strokes([[(0.465, 0.485), (0.465, 0.53)], [(0.44, 0.497), (0.465, 0.49), (0.49, 0.497)]], 0.006))
    cv.shape(chr_, '#b8862c', bevel=0.003, gloss=0.4, shadow=0.3, outline=0.4, ow=0.002)
    cv.shape(ring(0.465, 0.505, 0.022, 0.022, 0.004), BRASS, bevel=0.002, gloss=0.6, shadow=0.2, outline=0.4, ow=0.002)
    fist = poly(cr([(0.43, 0.55), (0.475, 0.545), (0.49, 0.575), (0.47, 0.60), (0.43, 0.595)], 3))
    wood(fist, WOOD, h=0.012)
    cut(strokes([[(0.44, 0.562 + k * 0.011), (0.482, 0.56 + k * 0.011)] for k in range(3)], 0.0018) * fist)
    # open letter resting on the knee
    letter = poly([(0.585, 0.665), (0.66, 0.655), (0.735, 0.668), (0.74, 0.755), (0.66, 0.745), (0.585, 0.755)])
    cv.shape(letter, '#efe6cc', bevel=0.004, gloss=0.1, shadow=0.5, outline=0.5, ow=0.002, ambient=0.75, grad=0.05)
    cv.over('#b8ab90', strokes([[(0.66, 0.656), (0.66, 0.746)]], 0.002))
    lines_ = []
    for k in range(6):
        y = 0.675 + k * 0.012
        for (a_, b_) in ((0.595, 0.652), (0.668, 0.73)):
            xs = np.linspace(a_, b_, 14)
            lines_.append([(x, y + 0.0015 * math.sin(x * 900 + k)) for x in xs])
    cv.over('#5a4a3a', strokes(lines_, 0.0012) * letter * 0.6)
    wood(armL, WOOD, h=0.025)
    handL = poly(cr([(0.63, 0.70), (0.67, 0.695), (0.69, 0.725), (0.66, 0.745), (0.63, 0.735)], 3))
    wood(handL, WOOD, h=0.01)
    # --- neck and head, chin slightly raised
    neck = poly([(0.455, 0.36), (0.545, 0.36), (0.555, 0.425), (0.445, 0.425)])
    wood(neck, WOOD, h=0.02)
    hx, hy, s = 0.5, 0.272, 0.215
    face = poly(tf(front_pts(wf=0.35, wc=0.38, wj=0.31, chin=0.15), hx, hy, s))
    wood(face, WOOD, h=0.045, gloss=0.6)
    for sx in (-1, 1):
        ear = ell(hx + sx * 0.084, hy + 0.005, 0.013, 0.025)
        wood(ear, WOOD, h=0.008)
        ex = hx + sx * 0.037
        ep = almond(ex, hy - 0.005, 0.038, 0.0105, tilt=0.003 * sx)
        cv.shape(poly(ep), KAOLIN, bevel=0.004, gloss=0.3, shadow=0.3, outline=0.7, ow=0.003, ambient=0.7)
        cv.over('#1a120c', ell(ex, hy - 0.004, 0.0055) * poly(ep))
        cut(brush(arcpts(ex, hy - 0.012, 0.022, 0.012, 200, 340, 8), 0.004, 0.3), 0.5, 0.25)
    nose = poly(cr([(hx - 0.006, hy - 0.01), (hx - 0.012, hy + 0.03), (hx - 0.02, hy + 0.045), (hx, hy + 0.05),
                    (hx + 0.02, hy + 0.045), (hx + 0.012, hy + 0.03), (hx + 0.006, hy - 0.01)], 3))
    wood(nose, WOOD, h=0.01, gloss=0.6, sh=0.4)
    cut(dots([(hx - 0.011, hy + 0.044, 0.004), (hx + 0.011, hy + 0.044, 0.004)]), 0.6, 0.1)
    lips = poly(cr([(hx - 0.028, hy + 0.068), (hx, hy + 0.06), (hx + 0.028, hy + 0.068), (hx, hy + 0.082)], 3))
    wood(lips, '#55301e', h=0.006, sh=0.3)
    cut(strokes([[(hx - 0.026, hy + 0.069), (hx + 0.026, hy + 0.069)]], 0.0022), 0.6, 0.2)
    # mpu cap of knitted raffia with raised spiral knots
    cap = poly(cr([(hx - 0.085, hy - 0.05), (hx - 0.09, hy - 0.10), (hx - 0.095, hy - 0.15), (hx - 0.075, hy - 0.175),
                   (hx, hy - 0.185), (hx + 0.075, hy - 0.175), (hx + 0.095, hy - 0.15), (hx + 0.09, hy - 0.10),
                   (hx + 0.085, hy - 0.05), (hx, hy - 0.065)], 4))
    wood(cap, '#5e3a22', h=0.025, gloss=0.4)
    cv.over(CAM, cap * 0.3)
    knots = []
    for j, y in enumerate(np.arange(hy - 0.165, hy - 0.06, 0.026)):
        for x in np.arange(hx - 0.08 + (0.013 if j % 2 else 0), hx + 0.085, 0.026):
            knots.append((x, y, 0.009))
    km = dots(knots) * grow(cap, -0.006)
    cv.shape(km, '#7a4a2a', bevel=0.006, gloss=0.5, shadow=0.4, outline=0.3, ow=0.002, ambient=0.45)
    cut(strokes([spiral(x, y, r * 0.7, 1.3) for (x, y, r) in knots], 0.0014) * km, 0.4, 0.2)
    rim = strokes([cr([(hx - 0.087, hy - 0.055), (hx, hy - 0.07), (hx + 0.087, hy - 0.055)], 3, closed=False)], 0.012)
    cv.shape(rim, BRASS, bevel=0.004, gloss=0.6, shadow=0.4, outline=0.4, ow=0.002)
    return fin(cv)


# ====================================================================== 8. HIRAM I - Phoenician carved ivory
def cedar_pts(cx, base, h, w):
    """Stylised cedar of Lebanon: trunk and layered drooping tiers -> list of polygons (trunk first)."""
    pp = [[(cx - w * 0.06, base), (cx - w * 0.04, base - h * 0.95), (cx + w * 0.04, base - h * 0.95), (cx + w * 0.06, base)]]
    tiers = 5
    for i in range(tiers):
        y = base - h * (0.22 + 0.16 * i)
        hw = w * (0.5 - 0.075 * i)
        pp.append(cr([(cx, y - h * 0.10), (cx + hw * 0.6, y - h * 0.04), (cx + hw, y + h * 0.03), (cx + hw * 0.5, y + h * 0.01),
                      (cx, y + h * 0.02), (cx - hw * 0.5, y + h * 0.01), (cx - hw, y + h * 0.03), (cx - hw * 0.6, y - h * 0.04)], 3))
    return pp


def hz_hiram():
    cv = Canvas(6108)
    rng = cv.rng
    IVORY, IVD, GOLD, LAPIS, PURP, GLASSR = '#ecdcb6', '#c9b48a', '#d8aa3c', '#244a9a', '#6a1e52', '#b0302a'

    def iv(m, col=IVORY, h=0.008, sh=0.5, gloss=0.18):
        cv.shape(m, col, bevel=h, depth=1.1, gloss=gloss, shadow=sh, sh_off=(0.004, 0.006), sh_blur=0.005, outline=0.35,
                 ow=0.003, ambient=0.6, grad=0.08)

    def inc(m, d=0.45):
        groove(cv, m, d, 0.22, lc='#fff6e0', off=0.0013)

    def gilt(m, h=0.004):
        cv.shape(m, GOLD, bevel=h, depth=1.0, gloss=0.6, shadow=0.3, sh_off=(0.002, 0.003), sh_blur=0.003, outline=0.4,
                 ow=0.002, ambient=0.45, grad=0.1)

    def glass(m, col):
        cv.shape(m, col, bevel=0.003, depth=-0.8, gloss=0.5, shadow=0, outline=0.5, ow=0.002, ambient=0.6, grad=0.05)
    # --- ivory plaque ground, slightly recessed and darker, with grain
    cv.fill(IVD)
    grain = np.sin(YN * 140 + noise(rng, 4, 3) * 9) * 0.5 + 0.5
    cv.img = np.clip(cv.img * (0.92 + 0.08 * grain[..., None]) * (0.95 + 0.1 * noise(rng, 8, 3)[..., None]), 0, 1)
    # sea of blue glass with incised waves, and a ground line
    sea = band(0.72, 0.845)
    glass(sea * 1.0, '#2f5aa8')
    wv = [[(x, y + 0.006 * math.sin((x - XL) / 0.05 * 2 * math.pi + j)) for x in np.arange(XL, XR, 0.004)]
          for j, y in enumerate(np.arange(0.735, 0.84, 0.022))]
    cv.over('#a8c4ec', strokes(wv, 0.0016) * sea * 0.7)
    gnd = band(0.845, 1.1)
    iv(gnd, IVORY, h=0.004, sh=0.3)
    # cedars of Lebanon
    for (cx, base, h, w) in ((0.175, 0.74, 0.50, 0.15), (0.265, 0.735, 0.40, 0.12), (0.815, 0.62, 0.30, 0.10)):
        pp = cedar_pts(cx, base, h, w)
        iv(poly(pp[0]), IVORY, h=0.003)
        for q in pp[1:]:
            m = poly(q)
            iv(m, IVORY, h=0.004, sh=0.4)
            inc(strokes([[(cx + d, q[0][1] + 0.01), (cx + d * 1.6, q[0][1] + 0.035)] for d in (-0.03, -0.012, 0.012, 0.03)],
                        0.0012) * m, 0.35)
            cv.over(GOLD, inner_edge(m, 0.003) * 0.6 * band(0.0, 1.0))
    # ship with a horse-head prow (right), round hull
    hull = poly(cr([(0.70, 0.765), (0.85, 0.765), (0.875, 0.74), (0.868, 0.79), (0.82, 0.81), (0.73, 0.81), (0.695, 0.785)], 3))
    mast = rect(0.776, 0.64, 0.782, 0.77)
    sail = poly([(0.735, 0.655), (0.825, 0.655), (0.82, 0.73), (0.74, 0.73)])
    iv(mast, IVORY, h=0.002)
    iv(sail, IVORY, h=0.004)
    inc(strokes([[(0.74 + k * 0.016, 0.66), (0.742 + k * 0.016, 0.728)] for k in range(6)], 0.0012) * sail, 0.3)
    iv(hull, IVORY, h=0.006)
    horse = poly(cr([(0.865, 0.745), (0.872, 0.715), (0.888, 0.705), (0.905, 0.715), (0.895, 0.725), (0.88, 0.728), (0.878, 0.75)], 3))
    gilt(horse, 0.003)
    gilt(strokes([[(0.705, 0.785), (0.865, 0.785)]], 0.004), 0.002)
    # --- winged sun disc, gilt with blue and red inlay
    for side in (-1, 1):
        wpts = [(0.5 + side * 0.035, 0.085), (0.5 + side * 0.13, 0.068), (0.5 + side * 0.25, 0.075), (0.5 + side * 0.23, 0.098),
                (0.5 + side * 0.13, 0.112), (0.5 + side * 0.035, 0.112)]
        wm = poly(wpts)
        gilt(wm, 0.004)
        feath = []
        for i in range(9):
            x = 0.5 + side * (0.05 + i * 0.022)
            feath.append([(x, 0.088 - 0.003 * i / 8), (x + side * 0.012, 0.104 - 0.002 * i / 8)])
        glass(strokes(feath, 0.006) * grow(wm, -0.003), LAPIS)
    sund = ell(0.5, 0.095, 0.028)
    glass(sund, GLASSR)
    gilt(ring(0.5, 0.095, 0.028, 0.028, 0.006), 0.003)
    for side in (-1, 1):
        ur = poly(cr([(0.5 + side * 0.026, 0.12), (0.5 + side * 0.034, 0.135), (0.5 + side * 0.03, 0.15),
                      (0.5 + side * 0.022, 0.14)], 3))
        gilt(ur, 0.002)
    # --- throne: backrest post with a palmette, side panel inlaid with a winged sphinx on blue glass
    post = rect(0.292, 0.40, 0.318, 0.62)
    iv(post, IVORY, h=0.005)
    palm_ = polys([[(0.305, 0.405), (0.305 + 0.03 * math.cos(a), 0.405 - 0.035 * math.sin(a)),
                    (0.305 + 0.012 * math.cos(a + 0.25), 0.405 - 0.014 * math.sin(a + 0.25))] for a in np.radians([30, 60, 90, 120, 150])])
    gilt(palm_, 0.003)
    panel = rect(0.29, 0.615, 0.575, 0.85)
    iv(panel, IVORY, h=0.006)
    win = rect(0.305, 0.632, 0.56, 0.835)
    glass(win, '#2a54a4')
    sx_, sy_, ss_ = 0.433, 0.76, 0.235
    sph_body = cr([(-0.45, 0.05), (-0.30, -0.02), (0.0, -0.02), (0.22, -0.05), (0.30, -0.18), (0.32, -0.30), (0.40, -0.38),
                   (0.48, -0.34), (0.49, -0.26), (0.43, -0.24), (0.40, -0.14), (0.36, 0.0), (0.34, 0.30), (0.40, 0.34),
                   (0.40, 0.37), (0.27, 0.37), (0.25, 0.10), (0.12, 0.12), (-0.20, 0.12), (-0.30, 0.30), (-0.25, 0.34),
                   (-0.25, 0.37), (-0.39, 0.37), (-0.40, 0.15), (-0.48, 0.10)], 3)
    sph_wing = cr([(0.18, -0.04), (0.04, -0.28), (-0.20, -0.46), (-0.47, -0.52), (-0.36, -0.40), (-0.14, -0.22), (-0.04, -0.04)], 3)
    sph_tail = brush_pts([(-0.45, 0.05), (-0.52, -0.06), (-0.50, -0.16)], 0.05, 0.5)
    sph_m = polys([tf(sph_body, sx_, sy_, ss_), tf(sph_tail, sx_, sy_, ss_)]) * win
    wing_m = poly(tf(sph_wing, sx_, sy_, ss_)) * win
    iv(sph_m, IVORY, h=0.005, sh=0.4)
    gilt(wing_m, 0.004)
    inc(strokes([tf(cr([(0.10 - k * 0.1, -0.08 - k * 0.07), (-0.10 - k * 0.1, -0.28 - k * 0.04)], 2, closed=False), sx_, sy_, ss_)
                 for k in range(4)], 0.0014) * wing_m, 0.4)
    nem = poly(tf(cr([(0.31, -0.33), (0.40, -0.42), (0.47, -0.37), (0.40, -0.33), (0.36, -0.20), (0.30, -0.20)], 2), sx_, sy_, ss_))
    gilt(nem, 0.003)
    glass(strokes([tf([(0.33, -0.30 + k * 0.035), (0.37, -0.30 + k * 0.035)], sx_, sy_, ss_) for k in range(3)], 0.003) * nem, LAPIS)
    inc(ell(*tf([(0.435, -0.32)], sx_, sy_, ss_)[0], 0.0028), 0.6)
    gilt(frame_rect(0.305, 0.632, 0.56, 0.835, 0.004), 0.002)
    # cushion
    cush = poly(cr([(0.37, 0.595), (0.56, 0.59), (0.565, 0.615), (0.37, 0.62)], 2))
    glass(cush, GLASSR)
    # footstool
    fs = union(rect(0.58, 0.865, 0.74, 0.885), rect(0.59, 0.885, 0.60, 0.925), rect(0.72, 0.885, 0.73, 0.925))
    iv(fs, IVORY, h=0.004)
    gilt(strokes([[(0.58, 0.87), (0.74, 0.87)]], 0.004), 0.002)
    # --- the king, profile facing right
    hx, hy, s = 0.505, 0.275, 0.155

    def Lp(pts):
        return tf(pts, hx, hy, s, flip=True)
    robe = poly(cr([(0.435, 0.355), (0.545, 0.35), (0.585, 0.40), (0.59, 0.50), (0.61, 0.535), (0.665, 0.545), (0.685, 0.60),
                    (0.675, 0.72), (0.685, 0.858), (0.605, 0.862), (0.60, 0.70), (0.59, 0.628), (0.50, 0.626), (0.40, 0.62),
                    (0.392, 0.50), (0.405, 0.40)], 4))
    cv.shape(robe, PURP, bevel=0.012, depth=1.0, gloss=0.25, shadow=0.5, outline=0.5, ow=0.003, ambient=0.55, grad=0.1)
    cv.over('#a04a80', strokes([cr([(0.60 + k * 0.016, 0.62), (0.61 + k * 0.016, 0.86)], 2, closed=False) for k in range(4)],
                                0.0016) * robe * 0.6)
    hem = strokes([[(0.598, 0.852), (0.68, 0.852)]], 0.01)
    gilt(hem, 0.002)
    inc(strokes([[(0.60 + k * 0.006, 0.858), (0.60 + k * 0.006, 0.875)] for k in range(14)], 0.0014), 0.3)
    gilt(strokes([cr([(0.43, 0.37), (0.48, 0.45), (0.56, 0.52)], 3, closed=False)], 0.006) * robe, 0.002)
    feet = poly(cr([(0.61, 0.855), (0.66, 0.855), (0.705, 0.862), (0.70, 0.868), (0.61, 0.868)], 2))
    iv(feet, IVORY, h=0.003)
    # back hand at the lap with a drooping lotus
    hb = poly(cr([(0.60, 0.522), (0.635, 0.517), (0.648, 0.54), (0.628, 0.556), (0.60, 0.55)], 3))
    stem = strokes([cr([(0.64, 0.535), (0.685, 0.545), (0.712, 0.575), (0.718, 0.61)], 3, closed=False)], 0.0045)
    lot = poly(cr([(0.703, 0.61), (0.733, 0.61), (0.743, 0.64), (0.728, 0.67), (0.718, 0.655), (0.708, 0.67), (0.693, 0.64)], 3))
    iv(stem, IVORY, h=0.002)
    gilt(lot, 0.003)
    glass(poly([(0.71, 0.618), (0.726, 0.618), (0.718, 0.648)]), LAPIS)
    sl_b = poly(brush_pts([(0.50, 0.40), (0.53, 0.50), (0.60, 0.535)], 0.034, 0.8))
    cv.shape(sl_b, PURP, bevel=0.008, depth=1.0, gloss=0.25, shadow=0.5, outline=0.5, ow=0.003, ambient=0.5, grad=0.1)
    iv(hb, IVORY, h=0.004)
    # front arm raising the cup
    arm = poly(brush_pts([(0.53, 0.40), (0.585, 0.47), (0.64, 0.41)], 0.036, 0.75))
    cv.shape(arm, PURP, bevel=0.008, depth=1.0, gloss=0.25, shadow=0.5, outline=0.5, ow=0.003, ambient=0.55, grad=0.1)
    hf = poly(cr([(0.625, 0.41), (0.655, 0.395), (0.668, 0.415), (0.65, 0.435), (0.63, 0.43)], 3))
    iv(hf, IVORY, h=0.004)
    gilt(strokes([[(0.618, 0.41), (0.632, 0.43)]], 0.006), 0.002)
    cup = poly(cr([(0.632, 0.375), (0.70, 0.375), (0.69, 0.395), (0.666, 0.402), (0.642, 0.395)], 3))
    gilt(cup, 0.004)
    gilt(rect(0.663, 0.40, 0.669, 0.41), 0.002)
    # head: tall rounded cap, full beard, hair to the shoulders
    neck = poly([(0.47, 0.32), (0.53, 0.32), (0.535, 0.37), (0.465, 0.37)])
    iv(neck, IVORY, h=0.005)
    hair = poly(Lp(cr([(0.15, -0.20), (0.45, -0.15), (0.50, 0.15), (0.48, 0.55), (0.30, 0.62), (0.18, 0.40), (0.15, 0.10)], 4)))
    iv(hair, IVORY, h=0.008)
    inc(strokes([Lp([(0.20 + k * 0.06, -0.10), (0.22 + k * 0.06, 0.55)]) for k in range(5)], 0.0016) * hair, 0.35)
    head = poly(Lp(profile_pts(nose=1.45, slope=0.04, chin=0.02, lip=1.0, jaw=0.0)))
    iv(head, IVORY, h=0.012, sh=0.55)
    beard = poly(Lp(cr([(-0.33, 0.26), (-0.37, 0.36), (-0.36, 0.52), (-0.30, 0.72), (-0.06, 0.74), (0.06, 0.60), (0.08, 0.30),
                        (0.02, 0.16), (-0.10, 0.26), (-0.22, 0.28)], 4)))
    iv(beard, IVORY, h=0.007)
    curls = [Lp(cr([(-0.34, v), (-0.14, v + 0.02), (0.06, v)], 3, closed=False)) for v in np.arange(0.38, 0.72, 0.065)]
    inc(strokes(curls, 0.0018) * beard, 0.45)
    inc(strokes([Lp(cr([(-0.39, 0.215), (-0.30, 0.20), (-0.18, 0.225)], 3, closed=False))], 0.0024), 0.5)
    glass(poly(Lp(cr([(-0.385, 0.232), (-0.33, 0.24), (-0.33, 0.258), (-0.38, 0.256)], 2))), '#b0503a')
    e = Lp([(-0.22, -0.03)])[0]
    ep = mirror(almond(e[0], e[1], 0.036, 0.0095), e[0])
    inc(strokes([ep], 0.0024, closed=True), 0.55)
    glass(ell(e[0] + 0.005, e[1] + 0.001, 0.0055), '#1a1a40')
    inc(brush(Lp(cr([(-0.36, -0.12), (-0.24, -0.15), (-0.10, -0.12)], 3, closed=False)), 0.005, 0.3), 0.5)
    cap = poly(Lp(cr([(-0.37, -0.16), (-0.42, -0.48), (-0.36, -0.78), (-0.18, -0.96), (0.06, -1.0), (0.26, -0.92),
                      (0.40, -0.72), (0.46, -0.45), (0.44, -0.14), (0.0, -0.22)], 5)))
    iv(cap, IVORY, h=0.014)
    knob = ell(*Lp([(0.02, -1.03)])[0], 0.016, 0.012)
    gilt(knob, 0.004)
    band_ = poly(Lp(cr([(-0.38, -0.14), (0.0, -0.20), (0.45, -0.12), (0.46, -0.27), (0.0, -0.34), (-0.40, -0.28)], 3)))
    gilt(band_, 0.004)
    gm = [tuple(Lp([(u, -0.24 + 0.03 * u)])[0]) + (0.0055,) for u in (-0.25, -0.05, 0.15, 0.35)]
    glass(dots(gm), LAPIS)
    inc(strokes([Lp(cr([(-0.40, -0.55 - k * 0.15), (0.0, -0.62 - k * 0.15), (0.43, -0.55 - k * 0.15)], 3, closed=False))
                 for k in range(3)], 0.0016) * cap, 0.35)
    # --- guilloche border, gilt with blue glass eyes
    x0, y0, x1, y1 = VX0 + 0.045, 0.045, VX1 - 0.045, 1 - 0.045
    bd = sub(rect(XL, -0.1, XR, 1.1), rect(x0, y0, x1, y1, 0))
    cv.over('#8a6a2a', bd)
    gl, eyes = [], []
    per = 0.045
    for side in range(4):
        if side < 2:
            yy = 0.0225 if side == 0 else 0.9775
            ts = np.arange(VX0 - 0.01, VX1 + 0.01, 0.003)
            for ph in (0, math.pi):
                gl.append([(t, yy + 0.011 * math.sin((t - VX0) / per * 2 * math.pi + ph)) for t in ts])
            eyes += [(t, yy, 0.005) for t in np.arange(VX0 + per / 4 + per / 2, VX1, per / 2)][::1]
        else:
            xx = VX0 + 0.0225 if side == 2 else VX1 - 0.0225
            ts = np.arange(-0.01, 1.01, 0.003)
            for ph in (0, math.pi):
                gl.append([(xx + 0.011 * math.sin(t / per * 2 * math.pi + ph), t) for t in ts])
            eyes += [(xx, t, 0.005) for t in np.arange(per / 4 + per / 2, 1.0, per / 2)]
    glass(dots(eyes) * bd, LAPIS)
    gm2 = strokes(gl, 0.0055) * bd
    gilt(gm2, 0.003)
    cv.flat(frame_rect(x0 - 0.003, y0 - 0.003, x1 + 0.003, y1 + 0.003, 0.004), '#5a4018')
    # age: fine cracks and a warm patina in the hollows
    plaster(cv, rng, 0.05, 8, '#5a4020')
    return fin(cv)


# ====================================================================== 9. TIGRANES THE GREAT - after his tetradrachms
def eagle_side_pts(cx, cy, s, flip=False):
    """Small standing eagle in profile facing LEFT (flip: right), wings closed, head turned back over the shoulder as on
    the tiara: local units ~1 tall -> polygon."""
    P = [(-0.36, -0.36), (-0.33, -0.30), (-0.30, -0.33), (-0.24, -0.30), (-0.17, -0.25), (-0.21, -0.10), (-0.21, 0.10),
         (-0.14, 0.28), (-0.06, 0.36), (-0.08, 0.44), (-0.16, 0.50), (-0.02, 0.50), (0.04, 0.44), (0.06, 0.40), (0.08, 0.44),
         (0.02, 0.50), (0.16, 0.50), (0.16, 0.40), (0.24, 0.40), (0.38, 0.54), (0.40, 0.42), (0.32, 0.34), (0.38, 0.30),
         (0.30, 0.25), (0.36, 0.18), (0.28, 0.14), (0.34, 0.04), (0.28, -0.12), (0.16, -0.26), (0.06, -0.36), (0.02, -0.46),
         (-0.08, -0.52), (-0.20, -0.50), (-0.30, -0.44)]
    P = [(x * 1.0, y) for (x, y) in P]
    return tf(cr(P, 2), cx, cy, s, flip=flip)


def hz_tigranes():
    cv = Canvas(6109)
    rng = cv.rng
    POM, POMD = '#7e1a2c', '#3e0a16'
    SIL, SILD, PURP, GOLD = '#d4d8de', '#7a808a', '#5a1f5e', '#d8a840'
    cv.fill(rgrad(0.52, 0.38, 0.75, POM, POMD))
    cv.img = np.clip(cv.img * (0.94 + 0.1 * noise(rng, 10, 3)[..., None]), 0, 1)

    def silver(m, h=0.012, gloss=0.55, sh=0.55, col=None):
        cv.shape(m, col if col is not None else vgrad('#eef1f4', '#9aa2ac', 0.05, 0.70), bevel=h, depth=1.4, gloss=gloss,
                 shadow=sh, sh_off=(0.006, 0.009), sh_blur=0.007, outline=0.45, ow=0.003, ambient=0.42, grad=0.1)

    def die(m, d=0.5, l=0.35):
        groove(cv, m, d, l, lc='#ffffff', off=0.0018)
    # --- the dotted border of the coin, arcing round the head
    cx, cy, R = 0.5, 0.40, 0.355
    beads = [(cx + R * math.cos(a), cy + R * math.sin(a), 0.0085) for a in np.linspace(0, 2 * math.pi, 73)[:-1]]
    silver(dots(beads), h=0.006, gloss=0.7, sh=0.5)
    cv.over('#000000', ring(cx, cy, R - 0.022, R - 0.022, 0.002) * 0.15)
    hx, hy, s = 0.525, 0.40, 0.25

    def Lp(pts):
        return tf(pts, hx, hy, s, flip=True)
    # diadem ribbons hanging behind the neck, and the neck itself (both disappear under the cloak)
    rib = polys([Lp(cr([(0.42, -0.22), (0.52, -0.10), (0.60, 0.20), (0.66, 0.62), (0.70, 1.0), (0.58, 1.02), (0.52, 0.62),
                        (0.48, 0.25), (0.42, -0.06)], 3)),
                 Lp(cr([(0.38, -0.18), (0.42, 0.10), (0.44, 0.50), (0.42, 0.98), (0.32, 0.98), (0.34, 0.50), (0.32, 0.0)], 3))])
    silver(rib, h=0.006)
    die(strokes([Lp([(0.50, -0.05), (0.63, 0.90)]), Lp([(0.37, 0.05), (0.38, 0.90)])], 0.0016) * rib, 0.4, 0.25)
    neck = poly(Lp(cr([(-0.15, 0.42), (-0.15, 0.70), (-0.21, 1.24), (0.32, 1.24), (0.24, 0.80), (0.20, 0.45), (0.0, 0.30)], 3)))
    silver(neck, h=0.03)
    die(strokes([Lp(cr([(-0.15, 0.62), (-0.08, 0.80), (-0.10, 1.0)], 3, closed=False))], 0.002), 0.25, 0.3)
    cv.mul(blur(poly(Lp(cr([(-0.20, 0.42), (0.20, 0.40), (0.10, 0.62), (-0.10, 0.60)], 3))), 0.015) * neck, 0.35)
    cv.mul(blur(poly(Lp([(0.12, 0.40), (0.30, 0.40), (0.34, 1.1), (0.16, 1.1)])), 0.02) * neck, 0.3)
    # --- purple cloak of the bust, painted in the Hellenistic manner
    cloak = poly(cr([(0.15, 1.05), (0.19, 0.83), (0.26, 0.72), (0.37, 0.655), (0.47, 0.63), (0.58, 0.63), (0.68, 0.655),
                     (0.77, 0.73), (0.83, 0.85), (0.86, 1.05)], 5))
    cv.shape(cloak, vgrad('#87379a', '#3c1049', 0.63, 1.0), bevel=0.055, depth=1.15, gloss=0.16, shadow=0.45, outline=0.45, ow=0.003)
    KP.folds(cv, cloak, [cr(q, 6, closed=False) for q in ([(0.652, 0.705), (0.500, 0.738), (0.360, 0.722), (0.262, 0.736)], [(0.652, 0.714), (0.510, 0.782), (0.370, 0.782), (0.232, 0.802)],
                                                          [(0.655, 0.722), (0.530, 0.832), (0.390, 0.856), (0.205, 0.880)], [(0.659, 0.727), (0.560, 0.878), (0.440, 0.930), (0.230, 0.965)],
                                                          [(0.663, 0.730), (0.592, 0.895), (0.520, 0.975), (0.440, 1.02)])], 0.040, 0.56)
    KP.folds(cv, cloak, [cr(q, 6, closed=False) for q in ([(0.694, 0.712), (0.742, 0.790), (0.780, 0.90), (0.800, 1.02)], [(0.688, 0.722), (0.716, 0.820), (0.732, 0.92), (0.738, 1.02)])], 0.034, 0.50)
    bd = KP.tube([(0.667, 0.712), (0.653, 0.790), (0.650, 0.900), (0.660, 1.04)], [0.020, 0.028, 0.031, 0.033])                              # the woven border of the front edge
    cv.shape(bd, vgrad('#f0c860', '#a87828', 0.70, 1.0), bevel=0.007, gloss=0.55, shadow=0.45, outline=0.5, ow=0.003)
    yy = np.arange(0.748, 1.0, 0.024)
    xx = np.interp(yy, [0.712, 0.790, 0.900, 1.04], [0.667, 0.653, 0.650, 0.660])
    cv.shape(dots([(float(x), float(y), 0.0062) for x, y in zip(xx, yy)]), '#8a1a2a', bevel=0.004, gloss=0.7, shadow=0.15, outline=0.4, ow=0.002)
    cv.shape(dots([(float(x) + s_ * 0.0115, float(y) + 0.012, 0.0032) for x, y in zip(xx, yy) for s_ in (-1, 1)]), '#f4f0e8', bevel=0.002, gloss=0.8, shadow=0.15, outline=0.35, ow=0.0015)
    nb = KP.tube([(0.415, 0.668), (0.500, 0.676), (0.585, 0.674), (0.655, 0.688)], [0.012, 0.016, 0.016, 0.012]) * cloak
    cv.shape(nb, '#e0b450', bevel=0.005, gloss=0.5, shadow=0.35, outline=0.45, ow=0.002)
    # white tunic edge at the neck
    tun = poly(cr([(0.43, 0.645), (0.50, 0.62), (0.585, 0.63), (0.57, 0.66), (0.50, 0.655), (0.45, 0.67)], 3))
    cv.over('#e6e0d4', tun)
    cv.mul(blur(edge(tun, 0.003), 0.003), 0.4)
    # gold brooch on the shoulder
    br = ell(0.665, 0.69, 0.034)
    cv.shape(br, GOLD, bevel=0.01, gloss=0.7, shadow=0.5, outline=0.5, ow=0.003, ambient=0.4)
    cv.shape(ell(0.665, 0.69, 0.014), '#8a1a20', bevel=0.006, gloss=0.8, shadow=0.2, outline=0.4, ow=0.002, ambient=0.5)
    cv.over('#f6e0a0', dots([(0.665 + 0.025 * math.cos(a), 0.69 + 0.025 * math.sin(a), 0.003) for a in np.linspace(0, 6.28, 13)[:-1]]))
    # --- head as on the coin: silver relief, profile facing right
    head = poly(Lp(profile_pts(nose=1.55, slope=0.06, chin=0.025, lip=1.0, brow=0.015, jaw=-0.01)))
    silver(head, h=0.035)
    cv.add('#ffffff', blur(poly(Lp(cr([(-0.30, 0.0), (-0.12, -0.05), (-0.02, 0.10), (-0.14, 0.24), (-0.28, 0.18)], 3))), 0.02)
           * head * 0.18)
    # earflap of the tiara covering the ear and the back of the jaw
    flap = poly(Lp(cr([(0.12, -0.22), (0.42, -0.24), (0.45, 0.06), (0.40, 0.34), (0.30, 0.42), (0.20, 0.34), (0.14, 0.12)], 4)))
    silver(flap, h=0.016)
    die(strokes([Lp(cr([(0.22, -0.15), (0.23, 0.10), (0.26, 0.32)], 3, closed=False)),
                 Lp(cr([(0.32, -0.18), (0.34, 0.10), (0.35, 0.32)], 3, closed=False))], 0.0016) * flap, 0.35, 0.25)
    die(strokes([Lp(cr([(0.02, 0.38), (-0.10, 0.44), (-0.22, 0.46)], 3, closed=False))], 0.0022), 0.3, 0.2)
    # face: firm set mouth, strong brow, deep-cut eye
    e = Lp([(-0.215, -0.04)])[0]
    ep = mirror(almond(e[0], e[1], 0.040, 0.0105, inner_drop=0.001), e[0])
    die(strokes([ep], 0.0028, closed=True), 0.6, 0.4)
    die(ell(e[0] + 0.008, e[1] + 0.001, 0.0045), 0.45, 0.2)
    die(brush(Lp(cr([(-0.38, -0.12), (-0.25, -0.16), (-0.08, -0.13)], 3, closed=False)), 0.006, 0.3), 0.45, 0.4)
    die(strokes([Lp([(-0.385, 0.235), (-0.31, 0.245), (-0.27, 0.235)])], 0.0024), 0.55, 0.3)
    die(strokes([Lp([(-0.45, 0.14), (-0.39, 0.16), (-0.42, 0.18)])], 0.002), 0.5, 0.3)
    die(strokes([Lp(cr([(-0.28, 0.06), (-0.20, 0.16), (-0.24, 0.26)], 3, closed=False))], 0.0018), 0.3, 0.3)
    die(strokes([Lp(cr([(-0.36, 0.33), (-0.28, 0.36), (-0.20, 0.34)], 3, closed=False))], 0.0018), 0.3, 0.2)
    # the tall Armenian tiara
    tia = poly(Lp(cr([(-0.40, -0.18), (-0.43, -0.50), (-0.42, -0.80), (-0.38, -1.00), (0.42, -1.00), (0.46, -0.80),
                      (0.48, -0.50), (0.44, -0.18), (0.0, -0.24)], 4)))
    silver(tia, h=0.022)
    pts5 = []
    for k in range(5):
        u0 = -0.38 + k * 0.16
        pts5.append(Lp([(u0, -0.98), (u0 + 0.08, -1.18), (u0 + 0.16, -0.98)]))
    crest = polys(pts5)
    silver(crest, h=0.008)
    die(strokes([Lp([(-0.40, -0.97), (0.43, -0.97)])], 0.002), 0.45, 0.3)
    # eight-pointed star between two eagles turned back to back
    sc_ = Lp([(0.02, -0.64)])[0]
    stm = star(sc_[0], sc_[1], 0.036, 8, 0.45)
    silver(stm, h=0.006, gloss=0.8)
    die(edge(stm, 0.0016), 0.4, 0.3)
    for (u_, fl_) in ((-0.24, False), (0.30, True)):
        ec = Lp([(u_, -0.58)])[0]
        eg = poly(eagle_side_pts(ec[0], ec[1], 0.075, flip=not fl_))
        silver(eg, h=0.006, gloss=0.7)
        die(edge(eg, 0.0014), 0.4, 0.25)
    # diadem band tied round the tiara
    dband = poly(Lp(cr([(-0.42, -0.18), (0.0, -0.24), (0.46, -0.17), (0.47, -0.32), (0.0, -0.38), (-0.43, -0.32)], 3)))
    silver(dband, h=0.008, gloss=0.7)
    knot = ell(*Lp([(0.47, -0.25)])[0], 0.016, 0.014)
    silver(knot, h=0.006)
    # a cool sheen over all the silver, and the die-cut crispness
    ag = np.clip(union(head, tia, flap, neck, rib, crest) - cloak, 0, 1)
    cv.add('#e8f0ff', blur(inner_edge(ag, 0.004), 0.002) * 0.15)
    return fin(cv)


# ====================================================================== civilizations: flag emblem (white on black) + button
def rgb(r, g, b):
    return '#%02x%02x%02x' % (int(r * 255 + 0.5), int(g * 255 + 0.5), int(b * 255 + 0.5))


def emblem(cv, solid, cuts, field, col, field_dark=None, ow=0.008):
    """solid: mask of the emblem; cuts: mask cut out of it (black in the flag, field colour on the button)."""
    m = np.clip(solid - cuts, 0, 1)
    if MODE == 'flag':
        cv.fill('#000000')
        cv.flat(m, '#ffffff')
        return fin(cv)
    fd = field_dark or darken(field, 0.35)
    cv.fill(rgrad(0.42, 0.38, 0.8, lighten(field, 0.12), fd))
    cv.shape(m, col, bevel=0.02, gloss=0.4, shadow=0.5, outline=0.6, ow=ow, ambient=0.5)
    return fin(cv, 'bronze')


def hz_vietnam():
    cv = Canvas(6201)
    cx, cy = 0.5, 0.5
    rays = []
    nr = 12
    for k in range(nr):
        a = -math.pi / 2 + k * 2 * math.pi / nr
        b = math.pi / nr * 0.62
        rays.append([(cx + 0.12 * math.cos(a - b), cy + 0.12 * math.sin(a - b)), (cx + 0.31 * math.cos(a), cy + 0.31 * math.sin(a)),
                     (cx + 0.12 * math.cos(a + b), cy + 0.12 * math.sin(a + b))])
    st = union(ell(cx, cy, 0.14), polys(rays, 0.6), ring(cx, cy, 0.365, 0.365, 0.03))
    return emblem(cv, st, Z(), rgb(0.08, 0.55, 0.43), '#f0c020')


def hz_majapahit():
    cv = Canvas(6202)
    disc, rays, wav = surya_pts(0.5, 0.5, 0.38)
    # broad rays: widen them
    broad = []
    for k in range(8):
        a = -math.pi / 2 + k * math.pi / 4
        b = 0.36
        broad.append([(0.5 + 0.13 * math.cos(a - b), 0.5 + 0.13 * math.sin(a - b)), (0.5 + 0.38 * math.cos(a), 0.5 + 0.38 * math.sin(a)),
                      (0.5 + 0.13 * math.cos(a + b), 0.5 + 0.13 * math.sin(a + b))])
    st = union(ell(0.5, 0.5, 0.17), polys(broad), polys(wav))
    cut = ring(0.5, 0.5, 0.115, 0.115, 0.025)
    return emblem(cv, st, cut, rgb(0.62, 0.27, 0.20), '#f8f4ee')


def tiger_pts():
    """Chola tiger seated in profile facing LEFT, tail curled up over its back; local units ~1 wide."""
    body = cr([(-0.36, -0.30), (-0.42, -0.36), (-0.46, -0.30), (-0.50, -0.22), (-0.47, -0.12), (-0.40, -0.08), (-0.34, -0.10),
               (-0.30, -0.02), (-0.28, 0.20), (-0.30, 0.34), (-0.36, 0.40), (-0.36, 0.44), (-0.18, 0.44), (-0.20, 0.36),
               (-0.17, 0.20), (-0.08, 0.30), (0.10, 0.36), (0.12, 0.40), (0.06, 0.44), (0.30, 0.44), (0.34, 0.30),
               (0.32, 0.10), (0.22, -0.06), (0.04, -0.12), (-0.18, -0.16), (-0.26, -0.26), (-0.30, -0.36), (-0.33, -0.40)], 3)
    tail = brush_pts([(0.30, 0.20), (0.40, 0.05), (0.40, -0.15), (0.30, -0.30), (0.16, -0.30), (0.12, -0.20), (0.20, -0.16)],
                     0.085, 0.5)
    ear = cr([(-0.34, -0.36), (-0.30, -0.46), (-0.24, -0.38)], 2)
    return body, tail, ear


def hz_chola():
    cv = Canvas(6203)
    # seated tiger in profile facing left, tail curled up over its back
    head = union(ell(0.27, 0.33, 0.105, 0.095), poly(cr([(0.20, 0.30), (0.12, 0.33), (0.11, 0.39), (0.17, 0.42), (0.24, 0.41)], 3)))
    ears = dots([(0.24, 0.245, 0.032), (0.33, 0.245, 0.032)])
    body = poly(cr([(0.30, 0.38), (0.40, 0.36), (0.55, 0.42), (0.68, 0.50), (0.76, 0.60), (0.78, 0.72), (0.76, 0.82),
                    (0.66, 0.84), (0.40, 0.84), (0.26, 0.84), (0.22, 0.80), (0.24, 0.62), (0.22, 0.46)], 4))
    paws = dots([(0.235, 0.825, 0.05, 0.026), (0.62, 0.83, 0.07, 0.026)])
    tail = poly(brush_pts([(0.76, 0.70), (0.86, 0.58), (0.87, 0.42), (0.80, 0.30), (0.70, 0.27), (0.63, 0.32), (0.66, 0.38)],
                          0.06, 0.55))
    st = union(head, ears, body, paws, tail)
    stripes = [[(0.44, 0.42), (0.47, 0.52)], [(0.53, 0.45), (0.56, 0.56)], [(0.61, 0.50), (0.65, 0.58)],
               [(0.30, 0.52), (0.37, 0.52)], [(0.30, 0.62), (0.37, 0.62)], [(0.69, 0.62), (0.76, 0.64)]]
    cut = strokes(stripes, 0.026) * grow(st, -0.02)
    leg = strokes([[(0.38, 0.62), (0.385, 0.84)]], 0.018)
    haunch = arc(0.60, 0.70, 0.13, 0.12, 190, 330, 0.018)
    cut = union(cut, leg, haunch * grow(body, -0.02), ell(0.235, 0.315, 0.016), strokes([[(0.13, 0.385), (0.19, 0.39)]], 0.012))
    return emblem(cv, st, cut, rgb(0.55, 0.65, 0.25), '#f28a1c')


def hz_nubia():
    cv = Canvas(6204)
    # ram's head in profile facing LEFT, with a tightly curled horn and a sun disc above
    head = poly(cr([(0.30, 0.62), (0.26, 0.70), (0.27, 0.78), (0.33, 0.82), (0.42, 0.80), (0.52, 0.76), (0.62, 0.74),
                    (0.68, 0.66), (0.66, 0.52), (0.58, 0.44), (0.46, 0.44), (0.38, 0.50)], 4))
    horn = ell(0.56, 0.56, 0.16, 0.15)
    sun = ell(0.47, 0.235, 0.115)
    ear = poly(cr([(0.68, 0.62), (0.78, 0.66), (0.80, 0.70), (0.72, 0.70)], 3))
    st = union(head, horn, sun, ear)
    sp = []
    for t_ in np.linspace(0.0, 1.0, 50):
        a = t_ * 2.0 * 2 * math.pi
        r_ = 0.03 + 0.10 * t_
        sp.append((0.56 + r_ * math.cos(a), 0.56 + r_ * math.sin(a)))
    cut = union(strokes([sp], 0.024) * grow(horn, -0.02), ell(0.40, 0.58, 0.018),
                sub(band(0.355, 0.385), sub(Z() + 1, union(sun, horn, head))) * 0)
    gap = sub(grow(horn, 0.025), horn) * sun
    cut = union(cut, gap, strokes([[(0.28, 0.73), (0.33, 0.735)]], 0.014))
    return emblem(cv, st, cut, rgb(0.47, 0.32, 0.22), '#e8b030')


def hz_swahili():
    cv = Canvas(6205)
    # siwa: long crescent horn, narrow end at the left, flared mouth to the right, side mouthpiece, two bands
    up = [(0.12, 0.40), (0.25, 0.52), (0.40, 0.58), (0.56, 0.57), (0.70, 0.50), (0.80, 0.38), (0.86, 0.26)]
    lo = [(0.94, 0.36), (0.88, 0.50), (0.76, 0.64), (0.58, 0.72), (0.40, 0.72), (0.22, 0.62), (0.10, 0.46)]
    horn = poly(cr(up + lo, 4))
    bell = ell(0.90, 0.31, 0.06, 0.06)
    mp = poly([(0.36, 0.58), (0.42, 0.58), (0.43, 0.49), (0.35, 0.49)])
    st = union(horn, bell, mp, rect(0.33, 0.47, 0.45, 0.50))
    cut = union(strokes([[(0.58, 0.565), (0.58, 0.74)], [(0.70, 0.49), (0.76, 0.66)]], 0.026) * grow(horn, -0.002),
                ell(0.905, 0.31, 0.032, 0.035), strokes([[(0.20, 0.53), (0.18, 0.60)]], 0.018))
    return emblem(cv, st, cut, rgb(0.00, 0.35, 0.40), '#f4f2ea')


def hz_kongo():
    cv = Canvas(6206)
    bars, kn = kongo_cross_pts(0.5, 0.45, 0.62)
    st = union(bars, dots(kn))
    cut = ring(0.5, 0.45, 0.07, 0.07, 0.024)
    return emblem(cv, st, cut, rgb(0.68, 0.30, 0.00), '#f6f2ea')


def hz_phoenicia():
    cv = Canvas(6207)
    # murex (Bolinus) seen from the side: stepped spire up, round body whorl, long siphon canal; spines as a toothed edge
    cx, cy = 0.50, 0.43
    whorl = poly(cr([(cx, cy - 0.16), (cx + 0.12, cy - 0.12), (cx + 0.17, cy), (cx + 0.13, cy + 0.11), (cx + 0.05, cy + 0.17),
                     (cx - 0.05, cy + 0.17), (cx - 0.13, cy + 0.11), (cx - 0.17, cy), (cx - 0.12, cy - 0.12)], 4))
    spire = poly([(cx - 0.10, cy - 0.11), (cx - 0.075, cy - 0.17), (cx - 0.055, cy - 0.17), (cx - 0.04, cy - 0.23),
                  (cx - 0.022, cy - 0.23), (cx - 0.01, cy - 0.30), (cx + 0.01, cy - 0.30), (cx + 0.022, cy - 0.23),
                  (cx + 0.04, cy - 0.23), (cx + 0.055, cy - 0.17), (cx + 0.075, cy - 0.17), (cx + 0.10, cy - 0.11)])
    canal = poly(cr([(cx - 0.07, cy + 0.14), (cx + 0.07, cy + 0.14), (cx + 0.035, cy + 0.26), (cx + 0.04, cy + 0.40),
                     (cx + 0.05, cy + 0.50), (cx + 0.015, cy + 0.50), (cx - 0.005, cy + 0.40), (cx - 0.03, cy + 0.26)], 3))
    teeth = []
    for row, (rx, ry, dy) in enumerate(((0.17, 0.155, -0.05), (0.17, 0.155, 0.04), (0.14, 0.14, 0.11))):
        for side in (-1, 1):
            for k in range(2):
                a = math.radians(-25 + k * 35 + row * 8)
                bx = cx + side * rx * math.cos(a) * 0.98
                by = cy + dy + ry * math.sin(a) * 0.35
                teeth.append([(bx - side * 0.01, by - 0.026), (bx + side * 0.085, by - 0.04), (bx - side * 0.01, by + 0.016)])
    for side in (-1, 1):
        teeth.append([(cx + side * 0.06, cy - 0.17), (cx + side * 0.10, cy - 0.20), (cx + side * 0.08, cy - 0.15)])
    st = union(whorl, spire, canal, polys(teeth))
    cut = strokes([cr([(cx - 0.15, cy - 0.06), (cx, cy - 0.02), (cx + 0.15, cy + 0.04)], 3, closed=False),
                   cr([(cx - 0.12, cy + 0.07), (cx, cy + 0.10), (cx + 0.11, cy + 0.13)], 3, closed=False),
                   [(cx - 0.06, cy - 0.165), (cx + 0.06, cy - 0.155)], [(cx - 0.03, cy - 0.225), (cx + 0.03, cy - 0.22)]], 0.016)
    return emblem(cv, st, cut, rgb(0.50, 0.12, 0.37), '#eab634')


def hz_armenia():
    cv = Canvas(6208)
    stm = star(0.5, 0.30, 0.17, 8, 0.48)
    e1 = poly(eagle_side_pts(0.29, 0.66, 0.36, flip=False))
    e2 = poly(eagle_side_pts(0.71, 0.66, 0.36, flip=True))
    st = union(stm, e1, e2)
    cut = union(ell(0.5, 0.30, 0.035), ell(*tf([(-0.17, -0.42)], 0.29, 0.66, 0.36)[0], 0.012),
                ell(*tf([(-0.17, -0.42)], 0.71, 0.66, 0.36, flip=True)[0], 0.012))
    return emblem(cv, st, cut, rgb(0.97, 0.85, 0.68), '#9a1420', field_dark=rgb(0.80, 0.62, 0.42))


ICONS = {
    'hz_trung_trac': hz_trung_trac, 'hz_le_loi': hz_le_loi, 'hz_gajah_mada': hz_gajah_mada, 'hz_rajaraja': hz_rajaraja,
    'hz_amanirenas': hz_amanirenas, 'hz_al_hasan': hz_al_hasan, 'hz_mvemba_a_nzinga': hz_mvemba_a_nzinga, 'hz_hiram': hz_hiram,
    'hz_tigranes': hz_tigranes,
    'hz_vietnam': hz_vietnam, 'hz_majapahit': hz_majapahit, 'hz_chola': hz_chola, 'hz_nubia': hz_nubia,
    'hz_swahili': hz_swahili, 'hz_kongo': hz_kongo, 'hz_phoenicia': hz_phoenicia, 'hz_armenia': hz_armenia,
}
# 64 px leader buttons: (left, top, size) in 352 x 452 picture pixels - head and headdress of each leader
PORTRAIT_BUTTON_CROP = {
    'hz_trung_trac': (115, 42, 175),
    'hz_le_loi': (130, 34, 155),
    'hz_gajah_mada': (96, 50, 170),
    'hz_rajaraja': (55, 30, 165),
    'hz_amanirenas': (142, 25, 170),
    'hz_al_hasan': (91, 45, 170),
    'hz_mvemba_a_nzinga': (76, 30, 200),
    'hz_hiram': (112, 40, 170),
    'hz_tigranes': (125, 45, 195),
}
