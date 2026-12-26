"""Round 11 "Grandeur" - batch PF: wonders of Europe (20 World Wonders + 4 National Wonders), each an icon AND a
splash from one scene body (r11kit `@wonder`).  Requests: staging/PF/art_PF.tsv; looks: staging/PF/notes_PF.md.

    python icons_r11_pf.py [ids] [--procs 4]                       -> art/out/r11_pf/icon, big, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_pf.py; Remove-Item Env:PAINT_MODE      -> the 24 splashes
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


# ===================================================================================== own motifs (kit candidates)
def ends():
    """x of the picture's left / right edge with a little overdraw (central square in icon mode, full width in splash)."""
    return (-0.05, 1.05) if ICON else (XMIN - 0.05, XMAX + 0.05)


def parch(x0, x1, ys, bottom, k=0.72):
    """Pointed (two-centred) arch opening: springing line ys, span x0..x1, down to bottom."""
    w = x1 - x0
    r = k * w
    return union(inter(ell(x0 + r, ys, r), ell(x1 - r, ys, r)) * band(-9, ys + 0.002), rect(x0, ys, x1, bottom))


def reflect(cv, wl, a=0.42, tint='#2a5a7a', y1=1.0, ripple=1.5):
    """Mirror everything above the water line wl into the water below it (blend a), with a slight ripple."""
    H = cv.img.shape[0]
    rw = int(round(wl * (H - 1)))
    n = min(rw, int(round(y1 * (H - 1))) - rw)
    if n <= 2:
        return
    src = cv.img[rw - n:rw][::-1].copy()
    for i in range(n):
        sft = int(round(ripple * math.sin(i * 0.55) * (1 + i / max(1, n))))
        if sft:
            src[i] = np.roll(src[i], sft, axis=0)
    t = np.array(C(tint), np.float32)
    fade = np.linspace(1.0, 0.45, n)[:, None, None]
    dst = cv.img[rw + 1:rw + 1 + n]
    cv.img[rw + 1:rw + 1 + n] = dst * (1 - a * fade) + (src * 0.75 + t * 0.25) * a * fade


def birch(cv, x, base, h, w=0.018, lean=0.0, leaf='#8ab84a'):
    m = taper([(x, base), (x + lean, base - h)], w, w * 0.45)
    if leaf:
        cv.over(leaf, blur(ells([(x + lean + dx * h * 0.12, base - h * (0.8 + dy * 0.12), h * 0.13, h * 0.11) for dx, dy in ((-1, 0), (1, 0.3), (0, -0.6), (-0.6, 0.9), (0.7, 1.1))]), 0.006) * 0.95)
    S(cv, m, '#eeeae2', bv=0.004, gl=0.3, sh=0.25, ol=0.5)
    n = max(3, int(h / 0.035))
    cv.over('#2a2420', lines([((x + lean * (i + 0.5) / n - w * 0.5, base - h * (i + 0.5) / n), (x + lean * (i + 0.5) / n + w * 0.05, base - h * (i + 0.5) / n - 0.004)) for i in range(n)],
                             mw(0.008, 0.003)) * m * 0.9)


def onion(cv, cx, base, w, h, c1, c2, pat='twist', tip=GOLD, drum=0.07, drumc='#b8483a'):
    """A Russian onion dome on a short drum, patterned: twist | zigzag | diamond | scales | bands | plain."""
    if drum:
        S(cv, rect(cx - w * 0.36, base, cx + w * 0.36, base + drum), drumc, bv=0.006, gl=0.2, sh=0.3)
        D(cv, union(*[parch(x - w * 0.05, x + w * 0.05, base + drum * 0.35, base + drum * 0.85) for x in (cx - w * 0.2, cx, cx + w * 0.2)]), '#f2ece0')
    prof = []
    for t in np.linspace(0, 1, 22):
        hw = w / 2 * (0.7 + 0.62 * math.sin(math.pi * min(t / 0.75, 1.0))) * (1 - t) ** 0.55
        prof.append((hw, base - h * t))
    m = poly([(cx - a, y) for a, y in prof] + [(cx + a, y) for a, y in prof[::-1]])
    S(cv, m, c1, bv=w * 0.12, gl=0.55, sh=0.35)
    sw = mw(max(0.012, w * 0.13), max(0.005, w * 0.06))
    if pat == 'twist':
        segs = [[(cx - w + k * w * 0.26 + h * 0.5 * t * 0.0, base), (cx - w + k * w * 0.26 + w * 0.9, base - h)] for k in range(9)]
        cv.over(c2, lines(segs, sw) * m)
    elif pat == 'zigzag':
        segs = [[(cx - w + i * w * 0.14, base - h * (0.12 + 0.17 * r) - (0.035 * h if i % 2 else 0)) for i in range(15)] for r in range(5)]
        cv.over(c2, lines(segs, sw * 0.8) * m)
    elif pat == 'diamond':
        segs = [[(cx - w + k * w * 0.3, base), (cx - w + k * w * 0.3 + w, base - h)] for k in range(8)] + \
               [[(cx + w - k * w * 0.3, base), (cx + w - k * w * 0.3 - w, base - h)] for k in range(8)]
        cv.over(c2, lines(segs, sw * 0.6) * m)
    elif pat == 'scales':
        sc = Z()
        for r in range(5):
            y = base - h * (0.08 + 0.16 * r)
            for i in range(-4, 5):
                sc = union(sc, ring(cx + i * w * 0.16 + (w * 0.08 if r % 2 else 0), y, w * 0.08, h * 0.06, sw * 0.5) * band(y, 9))
        cv.over(c2, sc * m)
    elif pat == 'bands':
        cv.over(c2, lines([((cx - w, base - h * f), (cx + w, base - h * f)) for f in (0.15, 0.32, 0.5)], sw) * m)
    S(cv, union(line([(cx, base - h * 0.98), (cx, base - h - 0.05)], mw(0.012, 0.005)), ell(cx, base - h - 0.005, w * 0.07)), tip, bv=0.004, gl=0.8, sh=0.15)


def pear_dome(cv, cx, base, w, h, col, tip=GOLD, drum=0.10, wall='#f4f2ec'):
    """A Ukrainian-baroque pear dome on a white drum, small gilded lantern and cross."""
    if drum:
        S(cv, rect(cx - w * 0.38, base, cx + w * 0.38, base + drum), wall, bv=0.006, gl=0.2, sh=0.3)
        D(cv, union(*[parch(x - w * 0.05, x + w * 0.05, base + drum * 0.35, base + drum * 0.8) for x in (cx - w * 0.2, cx, cx + w * 0.2)]), '#3a4a4a')
    prof = []
    for t in np.linspace(0, 1, 20):
        hw = w / 2 * (0.78 + 0.32 * math.sin(math.pi * min(t / 0.6, 1.0))) * (1 - t ** 1.6) ** 0.7
        prof.append((hw, base - h * 0.78 * t))
    m = poly([(cx - a, y) for a, y in prof] + [(cx + a, y) for a, y in prof[::-1]])
    S(cv, m, rgrad(cx - w * 0.2, base - h * 0.5, w * 0.8, lighten(col, 0.35), darken(col, 0.3)), bv=w * 0.12, gl=0.6, sh=0.35)
    S(cv, union(ell(cx, base - h * 0.80, w * 0.10, h * 0.07), rect(cx - w * 0.03, base - h * 0.86, cx + w * 0.03, base - h * 0.76)), tip, bv=0.004, gl=0.8, sh=0.15)
    S(cv, union(line([(cx, base - h * 0.84), (cx, base - h - 0.02)], mw(0.01, 0.004)), line([(cx - w * 0.09, base - h * 0.96), (cx + w * 0.09, base - h * 0.96)], mw(0.01, 0.004))),
      tip, bv=0.003, gl=0.8, sh=0.1)


def gaudi_spire(cv, cx, base, w, h, col='#c8a878', cap=('#d83a2a', '#f0c030', '#f4f2ec')):
    """A Sagrada-Familia bell tower: a parabolic spindle pierced by spiralling openings, a mosaic pinnacle."""
    prof = [(w / 2 * (1 - t) ** 0.55, base - h * t) for t in np.linspace(0, 1, 24)]
    m = poly([(cx - a, y) for a, y in prof] + [(cx + a, y) for a, y in prof[::-1]])
    S(cv, m, hgrad(lighten(col, 0.18), darken(col, 0.3), cx - w / 2, cx + w / 2), bv=w * 0.15, gl=0.25, sh=0.35)
    holes = Z()
    for j in range(9):
        t = 0.06 + 0.075 * j
        y = base - h * t
        hw = w / 2 * (1 - t) ** 0.55
        for k in (-1, 0, 1):
            x = cx + hw * (0.55 * k + 0.25 * math.sin(j * 1.3))
            if abs(x - cx) < hw * 0.85:
                holes = union(holes, ell(x, y, hw * 0.12, h * 0.022))
    D(cv, holes * m, '#4a3a2a', depth=-1)
    ty = base - h * 0.78
    S(cv, union(*[ell(cx + dx * w, ty - dy * h, w * 0.14, w * 0.14) for dx, dy in ((0, 0.0), (-0.12, 0.04), (0.12, 0.04), (0, 0.09))]), cap[0], bv=w * 0.06, gl=0.6, sh=0.2)
    S(cv, union(*[ell(cx + dx * w, ty - dy * h, w * 0.07, w * 0.07) for dx, dy in ((-0.12, 0.04), (0.12, 0.04), (0, 0.10))]), cap[1], bv=w * 0.03, gl=0.7, sh=0.1)
    S(cv, union(rect(cx - w * 0.03, ty - h * 0.20, cx + w * 0.03, ty - h * 0.10), rect(cx - w * 0.1, ty - h * 0.17, cx + w * 0.1, ty - h * 0.15)), cap[2], bv=0.003, gl=0.6, sh=0.1)


def press(cv, cx, base, s, wood='#5a3a22', sheet=True):
    """A wooden common press of the 16th century: two cheeks, head and screw, platen, bar, bed, raised tympan."""
    dk = darken(wood, 0.25)
    S(cv, poly([(cx + 0.60 * s, base - 0.47 * s), (cx + 0.66 * s, base - 0.50 * s), (cx + 0.98 * s, base - 1.02 * s), (cx + 0.86 * s, base - 1.02 * s)]), dk, bv=0.006, gl=0.3, sh=0.3)
    if sheet:
        S(cv, poly([(cx + 0.64 * s, base - 0.55 * s), (cx + 0.70 * s, base - 0.56 * s), (cx + 0.93 * s, base - 0.98 * s), (cx + 0.87 * s, base - 0.98 * s)]), '#f6eed8', bv=0.004, gl=0.2, sh=0.1)
    for k in (-1, 1):
        S(cv, rect(cx + k * 0.33 * s - 0.05 * s, base - 1.05 * s, cx + k * 0.33 * s + 0.05 * s, base), hgrad(lighten(wood, 0.2), dk, cx + k * 0.33 * s - 0.05 * s, cx + k * 0.33 * s + 0.05 * s), bv=0.01, gl=0.3, sh=0.4)
    S(cv, rect(cx - 0.45 * s, base - 0.96 * s, cx + 0.45 * s, base - 0.84 * s), wood, bv=0.01, gl=0.3, sh=0.35)
    S(cv, rect(cx - 0.42 * s, base - 0.38 * s, cx + 0.42 * s, base - 0.32 * s), wood, bv=0.008, gl=0.3, sh=0.3)
    sc = rect(cx - 0.035 * s, base - 0.84 * s, cx + 0.035 * s, base - 0.64 * s)
    S(cv, sc, BRASS, bv=0.006, gl=0.8, sh=0.2)
    cv.over('#6a4a1a', lines([((cx - 0.035 * s, base - (0.82 - 0.03 * i) * s), (cx + 0.035 * s, base - (0.80 - 0.03 * i) * s)) for i in range(6)], mw(0.006, 0.0025)) * sc)
    S(cv, rect(cx - 0.22 * s, base - 0.64 * s, cx + 0.22 * s, base - 0.58 * s), dk, bv=0.006, gl=0.3, sh=0.3)
    S(cv, union(line([(cx, base - 0.72 * s), (cx - 0.55 * s, base - 0.66 * s)], mw(0.018, 0.007)), ell(cx - 0.56 * s, base - 0.66 * s, 0.035 * s)), '#3a3a40', bv=0.004, gl=0.6, sh=0.3)
    S(cv, rect(cx - 0.70 * s, base - 0.52 * s, cx + 0.66 * s, base - 0.46 * s), wood, bv=0.008, gl=0.3, sh=0.35)
    S(cv, rect(cx - 0.20 * s, base - 0.57 * s, cx + 0.20 * s, base - 0.52 * s), '#2a2a2e', bv=0.004, gl=0.4, sh=0.1)


def compasses(cv, cx, cy, s, col=GOLD):
    """Plantin's device: a pair of compasses drawing a circle."""
    hx, hy = cx, cy - 0.42 * s
    cv.over(lighten(col, 0.3), arc(cx, cy + 0.30 * s, 0.34 * s, 0.14 * s, 20, 160, mw(0.012, 0.005)) * 0.8)
    for k in (-1, 1):
        S(cv, taper([(hx, hy), (cx + k * 0.30 * s, cy + 0.42 * s)], 0.07 * s, 0.015 * s), hgrad(lighten(col, 0.3), darken(col, 0.3), cx - 0.3 * s, cx + 0.3 * s), bv=0.008, gl=0.8, sh=0.35)
    S(cv, ell(hx, hy, 0.08 * s), col, bv=0.01, gl=0.8, sh=0.3)
    S(cv, rect(hx - 0.02 * s, hy - 0.2 * s, hx + 0.02 * s, hy - 0.06 * s), col, bv=0.004, gl=0.7, sh=0.2)


def maltese(cv, cx, cy, r, col='#ffffff'):
    arms = [rot(poly([(cx, cy - r * 0.08), (cx - r * 0.5, cy - r), (cx, cy - r * 0.72), (cx + r * 0.5, cy - r)]), a, cx, cy) for a in (0, 90, 180, 270)]
    S(cv, union(*arms), col, bv=r * 0.06, gl=0.5, sh=0.3)


def wheelchair_archer(cv, cx, base, s, d=1, coat='#f2f2ee', legs='#3a3a4a', chair='#8a8e96'):
    """A 1940s wheelchair (big spoked wheel, caster, upright back) with a seated archer at full draw; s = figure height."""
    sb = base - 0.38 * s
    thin(cv, lines([[(cx - d * 0.24 * s, sb - 0.42 * s), (cx - d * 0.20 * s, sb + 0.02 * s), (cx + d * 0.22 * s, sb + 0.02 * s), (cx + d * 0.30 * s, base - 0.06 * s)]], mw(0.016, 0.006)), chair, sh=0.3)
    S(cv, rect(min(cx - d * 0.22 * s, cx + d * 0.18 * s), sb - 0.02 * s, max(cx - d * 0.22 * s, cx + d * 0.18 * s), sb + 0.03 * s), '#4a3a2a', bv=0.004, sh=0.2)
    pose = dict(h=(0.0, 0.95), n=(0.0, 0.83), p=(-0.02, 0.42), l1=[(0.20, 0.44), (0.24, 0.08)], l2=[(0.18, 0.42), (0.20, 0.08)],
                a1=[(0.18, 0.80), (0.38, 0.82)], a2=[(0.08, 0.78), (-0.08, 0.84)])
    P = person(cv, cx, base, s, d=d, pose=pose, wang=82, coat=coat, legs=legs, head='hair')   # wang: a dict pose needs it (kit)
    hx, hy = P['a1'][1]
    dx_, dy_ = P['a2'][1]
    top, bot = (hx - d * 0.02 * s, hy - 0.42 * s), (hx - d * 0.02 * s, hy + 0.42 * s)
    S(cv, line(bez(top, (hx + d * 0.16 * s, hy), bot, 16), mw(0.016, 0.007)), '#6a3a1a', bv=0.004, gl=0.4, sh=0.3)
    cv.over('#f4f0e4', lines([[top, (dx_, dy_), bot]], mw(0.005, 0.002)) * 0.9)
    S(cv, line([(dx_, dy_), (hx + d * 0.16 * s, hy)], mw(0.008, 0.0035)), '#c8a060', bv=0.002, gl=0.4, sh=0.2)
    S(cv, poly([(hx + d * 0.16 * s, hy - 0.015 * s), (hx + d * 0.22 * s, hy), (hx + d * 0.16 * s, hy + 0.015 * s)]), '#8a8e96', bv=0.002, sh=0.1)
    wheel(cv, cx - d * 0.04 * s, base - 0.26 * s, 0.26 * s, col=chair, spokes=14, tyre='#2a2a2a')
    wheel(cv, cx + d * 0.30 * s, base - 0.06 * s, 0.06 * s, col='#3a3a3a', spokes=4)


def target(cv, cx, cy, r):
    for k in (-1, 1):
        thin(cv, line([(cx, cy), (cx + k * r * 0.9, cy + r * 1.9)], mw(0.014, 0.006)), '#7a5a34', sh=0.3)
    for i, c in enumerate(('#f4f2ec', '#1e1e22', '#3a7ac8', '#d83a2a', '#f0c030')):
        S(cv, ell(cx, cy, r * (1 - 0.2 * i)), c, bv=0.006 if i else r * 0.1, gl=0.3, sh=0.4 if i == 0 else 0, ol=0.4)


def turbine(cv, x, wl, h, ang=20, col='#f4f6f8'):
    S(cv, rect(x - h * 0.05, wl - h * 0.07, x + h * 0.05, wl + 0.004), '#e0c040', bv=0.004, gl=0.3, sh=0.2)
    S(cv, taper([(x, wl - h * 0.06), (x, wl - h)], h * 0.06, h * 0.03), hgrad('#ffffff', '#a8b0b8', x - h * 0.03, x + h * 0.03), bv=0.004, gl=0.5, sh=0.25)
    S(cv, rrect(x - h * 0.10, wl - h - h * 0.035, x + h * 0.05, wl - h + h * 0.035, h * 0.02), col, bv=0.006, gl=0.5, sh=0.25)
    hx, hy = x + h * 0.06, wl - h
    for k in range(3):
        a = math.radians(ang + 120 * k)
        S(cv, taper([(hx, hy), (hx + 0.5 * h * math.cos(a), hy - 0.5 * h * math.sin(a))], h * 0.05, h * 0.012), col, bv=0.004, gl=0.5, sh=0.25)
    S(cv, ell(hx, hy, h * 0.03), '#e8ecf0', bv=0.004, gl=0.6, sh=0.1)


def deaconess(cv, x, base, s, d=1, pose='walk'):
    P = person(cv, x, base, s, d=d, pose=pose, coat='#2a4a8a', legs='#2a4a8a', head='hood', headc='#f6f6f2', skin=SKINS[0])
    n_, p_ = P['n'], P['p']
    D(cv, torso_m((n_[0], n_[1] + s * 0.08), (p_[0], p_[1] + s * 0.2), s * 0.14, s * 0.16), '#f4f4f0')
    return P


# ===================================================================================== Classical
@wonder('classical', 'coast', tod='dusk', people='none', horizon=0.64)
def hz_tower_of_hercules(cv):
    xa, xb = ends()
    granite = '#a6a49c'
    # the green headland above the Atlantic, its rocky foot in the surf
    hd = poly([(xa, 0.94), (0.0, 0.84), (0.18, 0.74), (0.30, 0.71), (0.70, 0.71), (0.84, 0.76), (0.92, 0.86), (0.96, 1.02), (xa, 1.02)])
    S(cv, hd, vgrad('#6a9a4a', '#3a5a2a', 0.70, 1.0), bv=0.012, gl=0.1, sh=0.3)
    S(cv, poly([(0.84, 0.76), (0.92, 0.86), (0.96, 1.02), (0.86, 1.02), (0.80, 0.86)]), '#6a645a', bv=0.012, gl=0.1, sh=0.2)
    cv.add('#ffffff', blur(lines([((0.90, 0.95), (1.06, 0.93)), ((0.94, 0.99), (1.10, 0.98))], 0.01), 0.006) * 0.4)
    # the lantern's beam over the sea
    for k in ((1,) if ICON else (-1, 1)):
        cv.add('#fff2c0', blur(poly([(0.5, 0.16), (0.5 + k * 1.2, 0.04), (0.5 + k * 1.2, 0.30)]), 0.02) * 0.30)
    # the square Roman tower in its 18th-century casing: plinth, tall shaft with the diagonal ramp band, octagon, lantern
    S(cv, rect(0.31, 0.66, 0.69, 0.73), darken(granite, 0.1), bv=0.01, gl=0.1, sh=0.35)
    sh_ = rect(0.35, 0.28, 0.65, 0.67)
    S(cv, sh_, hgrad(lighten(granite, 0.15), darken(granite, 0.25), 0.35, 0.65), bv=0.012, gl=0.15, sh=0.4)
    cv.over(darken(granite, 0.3), lines([((0.35, y + 0.16), (0.65, y)) for y in np.arange(0.24, 0.70, 0.11)], mw(0.016, 0.007)) * sh_ * 0.55)
    D(cv, union(*[rect(x - 0.012, y, x + 0.012, y + 0.04) for x in (0.42, 0.58) for y in (0.34, 0.48)]), '#2a2a2e', depth=-1)
    S(cv, rect(0.33, 0.265, 0.67, 0.285), lighten(granite, 0.05), bv=0.004, gl=0.2, sh=0.3)
    S(cv, rect(0.40, 0.19, 0.60, 0.27), hgrad(lighten(granite, 0.12), darken(granite, 0.25), 0.40, 0.60), bv=0.01, gl=0.15, sh=0.35)
    D(cv, union(*[rect(x - 0.01, 0.21, x + 0.01, 0.25) for x in (0.45, 0.55)]), '#2a2a2e', depth=-1)
    S(cv, rect(0.38, 0.18, 0.62, 0.195), lighten(granite, 0.05), bv=0.004, gl=0.2, sh=0.3)
    S(cv, rect(0.445, 0.125, 0.555, 0.18), '#fff2b0', bv=0.004, gl=0.8, sh=0.2)
    cv.glow(rect(0.445, 0.125, 0.555, 0.18), '#ffd860', 0.05, 1.0)
    S(cv, ell(0.5, 0.125, 0.065, 0.04) * band(-9, 0.127), '#5a5a5e', bv=0.008, gl=0.4, sh=0.2)
    if not ICON:       # a Roman merchant ship with a square sail making for the harbour
        ship(cv, 1.10, 0.80, 0.22, kind='cog', d=-1, hull='#6a4a2a', sail='#e8d8b0')
        ship(cv, -0.16, 0.74, 0.12, kind='cog', d=1, hull='#6a4a2a', sail='#e8d8b0')


@wonder('classical', 'country', tod='day', people='none', horizon=0.50)
def hz_trajans_bridge(cv):
    xa, xb = ends()
    WL = 0.72
    # the gorge walls
    for k in (-1, 1):
        x0 = xa if k < 0 else xb
        S(cv, poly([(x0, 0.30), (0.5 + k * 0.40, 0.42 + 0.0), (0.5 + k * 0.32, WL + 0.01), (x0, WL + 0.01)]) if ICON else
          poly([(x0, 0.30), (0.5 + k * 0.62, 0.40), (0.5 + k * 0.56, WL + 0.01), (x0, WL + 0.01)]), vgrad('#8a7a62', '#4a4234', 0.3, WL), bv=0.02, gl=0.1, sh=0.3)
    cv.over(vgrad('#7ab0d0', '#2a5a7a', WL, 1.0), band(WL, 1.02))
    stone, timber = '#cdb894', '#7a5432'
    deck = 0.40
    step = 0.21
    piers = np.arange(0.5 - step * 5, 0.5 + step * 5.1, step)
    for i in range(len(piers) - 1):
        a, b = piers[i] + 0.03, piers[i + 1] - 0.03
        for off in (0.0, 0.03, 0.06):
            S(cv, line(bez((a, 0.56 - off * 0.3), ((a + b) / 2, 0.40 + off * 0.4), (b, 0.56 - off * 0.3), 16), mw(0.022, 0.009)), timber, bv=0.004, gl=0.3, sh=0.25)
        cv.over(darken(timber, 0.2), lines([((x, deck + 0.02), (x, 0.47 + 0.16 * ((x - (a + b) / 2) / (b - a)) ** 2 * 2)) for x in np.linspace(a + 0.02, b - 0.02, 6)], mw(0.008, 0.003)) * 0.9)
    for x in piers:
        p = rect(x - 0.035, deck + 0.02, x + 0.035, WL + 0.02)
        S(cv, p, hgrad(lighten(stone, 0.15), darken(stone, 0.25), x - 0.035, x + 0.035), bv=0.01, gl=0.15, sh=0.35)
        cv.over(darken(stone, 0.35), lines([((x - 0.035, y), (x + 0.035, y)) for y in np.arange(deck + 0.06, WL, 0.04)], mw(0.005, 0.002)) * p * 0.4)
        S(cv, rect(x - 0.045, deck + 0.01, x + 0.045, deck + 0.035), lighten(stone, 0.05), bv=0.004, sh=0.2)
    S(cv, rect(xa, deck - 0.01, xb, deck + 0.02), timber, bv=0.006, gl=0.3, sh=0.35)
    S(cv, union(line([(xa, deck - 0.05), (xb, deck - 0.05)], mw(0.012, 0.005)), lines([((x, deck - 0.05), (x, deck - 0.01)) for x in np.arange(xa, xb, 0.04)], mw(0.008, 0.003))),
      darken(timber, 0.1), bv=0.003, gl=0.2, sh=0.2)
    reflect(cv, WL, a=0.45, tint='#2a5a7a')
    if not ICON:       # legionaries crossing; the stone gateway on the near bank
        S(cv, rect(-0.25, 0.30, -0.12, 0.74), stone, bv=0.012, gl=0.1, sh=0.35)
        D(cv, union(rect(-0.21, 0.38, -0.16, 0.42), ell(-0.185, 0.38, 0.025)), '#3a2a1a', depth=-1)
        for i, x in enumerate(np.arange(-0.08, 0.60, 0.07)):
            P = person(cv, x, deck - 0.01, 0.12, d=1, pose='walk', coat='#a83a2a', legs='#6a4a3a', head='helmet', headc='#b8b0a0', weapon_='spear' if i % 2 else None, armour='#c8ccd2')
            if i % 3 == 0:
                thin(cv, line([(x + 0.02, deck - 0.02), (x + 0.02, deck - 0.20)], mw(0.008, 0.003)), '#6a4a2a', sh=0.1)
                S(cv, union(ell(x + 0.02, deck - 0.20, 0.014), rect(x + 0.006, deck - 0.17, x + 0.034, deck - 0.15)), GOLD, bv=0.004, gl=0.7, sh=0.1)


# ===================================================================================== Medieval
@wonder('medieval', 'town', tod='day', flank=['trees'], people='crowd')
def hz_saint_sophia_kyiv(cv):
    white, green = '#f4f2ec', '#4a9a7a'
    x0, x1 = (0.06, 0.94) if ICON else (-0.18, 1.18)
    body = rect(x0, 0.60, x1, 0.88)
    S(cv, body, vgrad('#ffffff', '#c8c4ba', 0.6, 0.88), bv=0.008, gl=0.2, sh=0.35)
    for x in np.arange(x0 + 0.08, x1 - 0.04, 0.14):
        S(cv, poly(bez((x - 0.06, 0.61), (x, 0.50), (x + 0.06, 0.61), 10)), white, bv=0.006, gl=0.2, sh=0.25)
    D(cv, union(*[parch(x - 0.016, x + 0.016, 0.68, 0.76) for x in np.arange(x0 + 0.05, x1, 0.07) if abs(x - 0.5) > 0.06]), '#3a4a4a', depth=-1)
    D(cv, union(rect(0.46, 0.74, 0.54, 0.88), ell(0.5, 0.74, 0.04)), '#5a3a22', depth=-1)
    cv.over('#c8c4ba', lines([((x, 0.60), (x, 0.88)) for x in np.arange(x0, x1, 0.07)], mw(0.006, 0.0025)) * body * 0.5)
    # thirteen domes rising to the central golden one
    dome_set = [(0.5, 0.30, 0.15, 0.20, GOLD, 0.14), (0.33, 0.42, 0.11, 0.14, green, 0.10), (0.67, 0.42, 0.11, 0.14, green, 0.10),
                (0.20, 0.50, 0.09, 0.12, green, 0.08), (0.80, 0.50, 0.09, 0.12, green, 0.08), (0.42, 0.52, 0.07, 0.09, green, 0.06),
                (0.58, 0.52, 0.07, 0.09, green, 0.06), (0.09, 0.58, 0.07, 0.09, green, 0.05), (0.91, 0.58, 0.07, 0.09, green, 0.05)]
    if not ICON:
        dome_set += [(-0.04, 0.56, 0.07, 0.09, green, 0.06), (1.04, 0.56, 0.07, 0.09, green, 0.06), (-0.14, 0.60, 0.06, 0.08, green, 0.04), (1.14, 0.60, 0.06, 0.08, green, 0.04)]
    for i, (x, b, w, h, c, dr) in enumerate(sorted(dome_set, key=lambda q: q[1])):
        pear_dome(cv, x, b, w, h, c, drum=dr)


@wonder('medieval', 'interior', people='none')
def hz_wieliczka_salt_mine(cv):
    xa, xb = ends()
    vx, vy = 0.5, 0.46

    def P(X, Y, z):
        return (vx + X * 0.52 / z, vy - Y / z)
    salt, dark = '#8a9a88', '#1e241e'
    cv.fill(vgrad('#2a3028', '#141814'))
    far = 7.0
    # the long chapel hewn in rock salt: carved walls with reliefs, a tiled salt floor, the lit altar at the far end
    for X in (-1, 1):
        w = poly([P(X, 0.50, 0.75), P(X, 0.50, far), P(X, -0.54, far), P(X, -0.54, 0.75)])
        S(cv, w, vgrad('#6a7660', '#2e3628', 0.0, 1.0), bv=0.01, gl=0.1, sh=0.2)
        cv.mul(w * np.clip((noise(cv.rng, 18, 2) - 0.45) * 1.6, 0, 1), 0.3)
        for z0 in (1.0, 1.6, 2.4, 3.6, 5.2):
            z1 = z0 * 1.28
            rel = poly([P(X, 0.30, z0), P(X, 0.30, z1), P(X, -0.15, z1), P(X, -0.15, z0)])
            S(cv, rel, '#a8b094', bv=0.006, gl=0.3, sh=0.15, ol=0.3)
            cv.over('#4a5440', lines([[P(X, 0.0, z0 + (z1 - z0) * 0.3), P(X, 0.2, z0 + (z1 - z0) * 0.5), P(X, 0.0, z0 + (z1 - z0) * 0.7)]], mw(0.008, 0.003)) * rel * 0.8)
    fl = poly([P(-1, -0.54, 0.75), P(1, -0.54, 0.75), P(1, -0.54, far), P(-1, -0.54, far)])
    cv.over(vgrad('#4a5244', '#8a9278', vy, 1.0), fl)
    cv.over('#4a5848', lines([[P(X, -0.54, 0.75), P(X, -0.54, far)] for X in np.linspace(-1, 1, 9)] + [[P(-1, -0.54, z), P(1, -0.54, z)] for z in (0.9, 1.15, 1.5, 2.0, 2.8, 4.0, 5.5)],
                             mw(0.006, 0.0025)) * fl * 0.6)
    end = poly([P(-1, 0.5, far), P(1, 0.5, far), P(1, -0.54, far), P(-1, -0.54, far)])
    S(cv, end, '#7a8468', bv=0.004, sh=0.1, ol=0.3)
    ax, ay = P(0, -0.25, far)
    cv.over('#ffd890', parch(ax - 0.035, ax + 0.035, ay - 0.04, P(0, -0.54, far)[1]))
    cv.glow(ell(ax, ay, 0.05, 0.06), '#ffc860', 0.06, 0.9)
    cv.over(darken(salt, 0.5), poly([P(-1, 0.5, 0.75), P(1, 0.5, 0.75), P(1, 0.5, far), P(-1, 0.5, far)]))
    cv.add('#ffc870', blur(ell(0.5, 0.40, 0.55, 0.45), 0.1) * 0.22)                  # warm lamplight on the salt
    # the salt-crystal chandeliers
    for z in (4.2, 2.3, 1.25):
        cx_, cy_ = P(0, 0.14, z)
        r = 0.19 / z
        thin(cv, line([(cx_, 0.0), (cx_, cy_ - r * 0.8)], mw(0.006, 0.0025)), '#c8c8b8', sh=0)
        cv.glow(ell(cx_, cy_, r * 1.2, r * 0.8), '#ffd890', r * 0.8, 0.7)
        for j, (rr, yy) in enumerate(((1.0, 0.0), (0.7, -0.45), (0.4, -0.8))):
            for t in np.linspace(0, 2 * math.pi, 12 - 3 * j, endpoint=False):
                glowdot(cv, cx_ + r * rr * math.cos(t), cy_ + r * yy + r * rr * 0.3 * math.sin(t), max(0.004, r * 0.08), '#fff4d0', 0.8)
        S(cv, ell(cx_, cy_ + r * 0.15, r * 0.18, r * 0.3), '#f4f0e0', bv=0.004, gl=0.8, sh=0)
    if not ICON:       # miners with lamps at the far end
        for x in (0.42, 0.58):
            person(cv, x, P(0, -0.54, far)[1], 0.08, d=1 if x < 0.5 else -1, pose='hold', coat='#3a3a34', legs='#2a2a24', head='hood', headc='#e8e8e0')
            glowdot(cv, x + (0.02 if x < 0.5 else -0.02), P(0, -0.54, far)[1] - 0.04, 0.006, '#ffd060', 0.9)


@wonder('medieval', 'country', tod='day', people='none', horizon=0.56)
def hz_malbork_castle(cv):
    xa, xb = ends()
    WL = 0.74
    brick, roofc = '#a8483a', '#5a4a48'
    S(cv, rect(xa, 0.66, xb, WL + 0.01), '#6a8a48', bv=0.006, gl=0.1, sh=0.1)
    x0, x1 = (0.04, 0.96) if ICON else (-0.20, 1.20)

    def block(a, b, top, rh, gable=True):
        m = rect(a, top, b, WL)
        S(cv, m, vgrad(lighten(brick, 0.08), darken(brick, 0.2), top, WL), bv=0.008, gl=0.15, sh=0.35)
        cv.over(darken(brick, 0.35), lines([((a, y), (b, y)) for y in np.arange(top + 0.02, WL, 0.018)], mw(0.004, 0.0018)) * m * 0.3)
        D(cv, union(*[parch(x - 0.01, x + 0.01, top + 0.05, top + 0.11) for x in np.arange(a + 0.03, b - 0.02, 0.045)]), '#2a1a16', depth=-1)
        S(cv, poly([(a - 0.01, top + 0.004), (a + 0.03, top - rh), (b - 0.03, top - rh), (b + 0.01, top + 0.004)]), vgrad(lighten(roofc, 0.1), darken(roofc, 0.25), top - rh, top), bv=0.01, gl=0.2, sh=0.3)
        if gable:
            g = poly([(a - 0.01, top + 0.004)] + [(a + (0.012 if i % 2 else 0.0) + 0.012 * (i // 2) * 2, top - rh * (i + 1) / 6) for i in range(6)] + [(a + 0.05, top - rh), (a + 0.05, top)])
            S(cv, g, brick, bv=0.006, gl=0.15, sh=0.2)
    block(x0, 0.30 if ICON else 0.30, 0.52, 0.10)
    block(0.56, x1, 0.50, 0.12)
    block(0.24, 0.58, 0.40, 0.18)
    # the tall square main tower of the High Castle and corner turrets
    tw = rect(0.36, 0.14, 0.47, 0.60)
    S(cv, tw, hgrad(lighten(brick, 0.12), darken(brick, 0.3), 0.36, 0.47), bv=0.01, gl=0.15, sh=0.4)
    D(cv, union(*[parch(0.405, 0.425, y, y + 0.05) for y in (0.20, 0.30, 0.42)]), '#2a1a16', depth=-1)
    S(cv, poly([(0.355, 0.145), (0.415, 0.05), (0.475, 0.145)]), roofc, bv=0.008, gl=0.2, sh=0.3)
    for x, t in ((x0 + 0.03, 0.44), (0.56, 0.40), (x1 - 0.03, 0.42)):
        S(cv, rect(x - 0.025, t, x + 0.025, WL), hgrad(lighten(brick, 0.1), darken(brick, 0.3), x - 0.025, x + 0.025), bv=0.008, sh=0.35)
        S(cv, poly([(x - 0.03, t + 0.004), (x, t - 0.08), (x + 0.03, t + 0.004)]), roofc, bv=0.006, gl=0.2, sh=0.25)
    S(cv, rect(xa, WL - 0.03, xb, WL + 0.005), '#8a3a2e', bv=0.004, sh=0.2)
    cv.over(vgrad('#8ab0c8', '#3a5a72', WL, 1.0), band(WL, 1.02))
    reflect(cv, WL, a=0.55, tint='#3a5a72')
    if not ICON:       # knights in white cloaks riding over the bridge
        S(cv, rect(-0.25, 0.80, 0.10, 0.83), '#6a4a2a', bv=0.004, sh=0.3)
        for i, x in enumerate((-0.18, -0.04)):
            mounted(cv, x, 0.80, 0.20, mount='horse', d=1, mcol=('#3a2a20', '#d8d0c0')[i], coat='#f4f2ec', head='helmet', headc='#a8acb0',
                    weapon_='lance', caparison='#f4f2ec', cape='#f4f2ec')


# ===================================================================================== Renaissance
@wonder('renaissance', 'town', tod='day', ground='#e8eef4', clouds=0.5, flank=['town'], people='crowd')
def hz_saint_basils_cathedral(cv):
    brick, white = '#b8483a', '#f4ece0'
    x0, x1 = (0.10, 0.90) if ICON else (-0.08, 1.08)
    body = rect(x0, 0.62, x1, 0.88)
    S(cv, body, vgrad(lighten(brick, 0.08), darken(brick, 0.2), 0.62, 0.88), bv=0.008, gl=0.15, sh=0.35)
    D(cv, union(*[parch(x - 0.025, x + 0.025, 0.70, 0.86) for x in np.arange(x0 + 0.05, x1 - 0.02, 0.08)]), '#5a1e18', depth=-1)
    cv.over(white, lines([((x0, 0.65), (x1, 0.65)), ((x0, 0.69), (x1, 0.69))], mw(0.008, 0.003)) * 0.8)
    # the central tent roof on its tall drum
    S(cv, rect(0.44, 0.30, 0.56, 0.64), brick, bv=0.008, gl=0.15, sh=0.3)
    D(cv, union(*[parch(x - 0.012, x + 0.012, 0.40, 0.48) for x in (0.47, 0.53)]), '#4a1a16', depth=-1)
    tent = poly([(0.425, 0.31), (0.5, 0.08), (0.575, 0.31)])
    S(cv, tent, hgrad('#f8f0d8', '#b8a880', 0.43, 0.57), bv=0.01, gl=0.3, sh=0.3)
    cv.over('#4a9a5a', lines([((0.43 + 0.03 * k, 0.31), (0.5, 0.08)) for k in range(5)], mw(0.006, 0.0025)) * tent * 0.8)
    cv.over('#c84a3a', lines([((0.42, y), (0.58, y)) for y in (0.16, 0.22, 0.28)], mw(0.006, 0.0025)) * tent * 0.8)
    onion(cv, 0.5, 0.08, 0.05, 0.06, GOLD, GOLD, pat='plain', drum=0.0)
    # the ring of patterned onion domes
    S_ = [(0.17, 0.56, 0.11, 0.16, '#3a7ac8', '#f4f2ec', 'bands'), (0.83, 0.56, 0.11, 0.16, '#d83a2a', '#f4f2ec', 'diamond'),
          (0.29, 0.42, 0.14, 0.20, '#d83a2a', '#3a9a5a', 'twist'), (0.71, 0.42, 0.14, 0.20, '#f0c030', '#3a9a5a', 'zigzag'),
          (0.39, 0.54, 0.10, 0.14, '#3a9a5a', '#f0c030', 'scales'), (0.61, 0.54, 0.10, 0.14, '#e07a30', '#3a9a5a', 'twist')]
    if not ICON:
        S_ += [(0.04, 0.60, 0.09, 0.12, '#3a9a5a', '#f4f2ec', 'diamond'), (0.96, 0.60, 0.09, 0.12, '#f0c030', '#d83a2a', 'twist')]
    for x, b, w, h, c1, c2, pat in sorted(S_, key=lambda q: q[1]):
        onion(cv, x, b, w, h, c1, c2, pat=pat, drum=0.66 - b if b < 0.6 else 0.05)
    cv.over('#f4f8fc', band(0.88, 1.02) * 0.5)


@wonder('renaissance', 'workshop', people='none')
def hz_officina_plantiniana(cv):
    xa, xb = ends()
    if not ICON:       # more presses, printers at the bar, sheets drying overhead, an ivy courtyard through the window
        win = rect(0.78, 0.08, 1.06, 0.44)
        cv.over(vgrad('#bfe0f5', '#e8f0e0', 0.08, 0.44), win)
        cv.over('#3a7a3a', win * np.clip((noise(cv.rng, 20, 2) - 0.45) * 3, 0, 1))
        S(cv, sub(rect(0.76, 0.06, 1.08, 0.46), win), '#4a3020', bv=0.008, sh=0.3)
        D(cv, union(rect(0.915, 0.08, 0.925, 0.44), rect(0.78, 0.255, 1.06, 0.265)), '#4a3020')
        thin(cv, line([(XMIN, 0.10), (0.74, 0.12)], mw(0.006, 0.0025)), '#c8b48a', sh=0)
        for x in np.arange(-0.20, 0.72, 0.09):
            S(cv, rect(x - 0.035, 0.11, x + 0.035, 0.22), '#f6eed8', bv=0.004, gl=0.2, sh=0.25)
        for x in (-0.14, 1.12):
            press(cv, x, 0.92, 0.30)
        person(cv, -0.02, 0.94, 0.38, d=-1, pose='brace', coat='#5a3a2a', legs='#3a2a20', head='cap', headc='#2a2a2a')
        person(cv, 1.0, 0.94, 0.38, d=1, pose='hold', coat='#3a4a5a', legs='#2a2a2a', head='hair')
    # the common press with a freshly printed sheet, under the house device: golden compasses
    compasses(cv, 0.60, 0.20, 0.30)
    press(cv, 0.40, 0.94, 0.56)
    S(cv, rot(rect(0.06, 0.80, 0.30, 0.95), 6, 0.18, 0.88), '#f8f2e0', bv=0.004, gl=0.2, sh=0.4)
    cv.over('#2a2420', rot(lines([((0.09, y), (0.27, y)) for y in np.arange(0.83, 0.93, 0.016)], mw(0.007, 0.0028)), 6, 0.18, 0.88) * 0.55)


@wonder('industrial', 'city', tod='day', clouds=0.2, people='crowd')
def hz_sagrada_familia(cv):
    xa, xb = ends()
    for x in (0.10, 0.90) if ICON else (-0.02, 1.02):
        crane(cv, x, 0.86, 0.66, col='#e8b830', d=(1 if x < 0.5 else -1) * (1 if ICON else -1))
    # the new central towers behind (paler stone), the four Nativity bell towers in front
    for x, h, w in ((0.5, 0.82, 0.13), (0.37, 0.66, 0.10), (0.63, 0.66, 0.10)):
        gaudi_spire(cv, x, 0.80, w, h, col='#dcd6c8', cap=('#e8e4dc', '#9ac0e0', '#f4f2ec'))
    for x, h, w in ((0.17, 0.60, 0.10), (0.30, 0.72, 0.11), (0.70, 0.72, 0.11), (0.83, 0.60, 0.10)):
        gaudi_spire(cv, x, 0.84, w, h, col='#c09a68')
    # the sculpted facade: three deep portals, the green cypress of the Tree of Life
    fac = rect(0.08 if ICON else -0.10, 0.66, 0.92 if ICON else 1.10, 0.90)
    S(cv, fac, vgrad('#c8a476', '#8a6a44', 0.66, 0.9), bv=0.01, gl=0.15, sh=0.35)
    cv.mul(fac * np.clip((noise(cv.rng, 30, 2) - 0.45) * 2, 0, 1), 0.3)
    for x, w in ((0.30, 0.07), (0.5, 0.09), (0.70, 0.07)):
        D(cv, poly([(x - w, 0.90)] + [(x + w * math.cos(t), 0.90 - 0.20 * math.sin(t) ** 0.7) for t in np.linspace(math.pi, 0, 14)] + [(x + w, 0.90)]), '#3a2a1e', depth=-1)
    S(cv, poly([(0.5, 0.52), (0.47, 0.62), (0.455, 0.68), (0.545, 0.68), (0.53, 0.62)]), '#3a8a3a', bv=0.01, gl=0.3, sh=0.3)


@wonder('industrial', 'meadow', tod='day', people='none', flank=['trees'])
def hz_kaiserswerth_deaconess_institute(cv):
    xa, xb = ends()
    if ICON:
        # a whitewashed wall with a window on the garden; on the peg rail the deaconess's blue apron and white bonnet, a small cross
        cv.fill(vgrad('#f2f0ea', '#c8c8c2', 0.0, 1.0))
        win = rect(0.60, 0.10, 0.92, 0.56)
        cv.over(vgrad('#9ac8e8', '#6aa84a', 0.10, 0.56), win)
        for x in (0.66, 0.78, 0.88):
            S(cv, ell(x, 0.44, 0.06, 0.07), '#4a8a3a', bv=0.01, gl=0.1, sh=0.1, ol=0.3)
        S(cv, sub(rect(0.58, 0.08, 0.94, 0.58), win), '#e8e4da', bv=0.006, sh=0.3)
        D(cv, union(rect(0.755, 0.10, 0.765, 0.56), rect(0.60, 0.325, 0.92, 0.335)), '#e8e4da')
        S(cv, rect(0.04, 0.20, 0.56, 0.24), '#8a6a44', bv=0.006, gl=0.3, sh=0.35)
        for x in (0.14, 0.40):
            S(cv, ell(x, 0.24, 0.016, 0.014), '#5a4a2e', bv=0.004, gl=0.4, sh=0.3)
        apron = poly([(0.30, 0.25), (0.50, 0.25), (0.49, 0.44), (0.56, 0.47), (0.60, 0.90), (0.20, 0.90), (0.24, 0.47), (0.31, 0.44)])
        S(cv, apron, vgrad('#4a7ad0', '#1e3e88', 0.25, 0.9), bv=0.016, gl=0.3, sh=0.45)
        cv.over('#183068', lines([((0.32, 0.50), (0.28, 0.88)), ((0.40, 0.50), (0.40, 0.88)), ((0.48, 0.50), (0.52, 0.88))], mw(0.008, 0.003)) * apron * 0.55)
        S(cv, rect(0.22, 0.44, 0.58, 0.48), '#2a4a90', bv=0.006, gl=0.3, sh=0.3)
        for k in (-1, 1):
            S(cv, line(bez((0.4 + k * 0.18, 0.46), (0.4 + k * 0.24, 0.56), (0.4 + k * 0.22, 0.66), 10), mw(0.016, 0.006)), '#2a4a90', bv=0.004, gl=0.3, sh=0.3)
        cy_ = 0.44                                                    # the bonnet hangs below the badge
        thin(cv, line([(0.14, 0.24), (0.14, cy_ - 0.10)], mw(0.008, 0.003)), '#f4f4f2', sh=0.2)
        cap = union(ell(0.14, cy_, 0.095, 0.08), ell(0.14, cy_ - 0.06, 0.075, 0.055))
        S(cv, cap, vgrad('#ffffff', '#d4d8e0', cy_ - 0.12, cy_ + 0.08), bv=0.02, gl=0.5, sh=0.4)
        S(cv, ring(0.14, cy_ + 0.01, 0.09, 0.065, mw(0.02, 0.008)) * band(cy_, 2), '#ffffff', bv=0.006, gl=0.4, sh=0.2)
        for k in (-1, 1):
            S(cv, line([(0.14 + k * 0.05, cy_ + 0.05), (0.14 + k * 0.06, cy_ + 0.20)], mw(0.014, 0.006)), '#f8f8f6', bv=0.004, gl=0.3, sh=0.3)
        S(cv, union(rect(0.765, 0.64, 0.795, 0.80), rect(0.74, 0.67, 0.82, 0.695)), '#7a5a34', bv=0.006, gl=0.4, sh=0.4)
        return
    # splash: the plain hospital house on the Rhine, deaconesses in the garden, a riverboat
    cv.over(vgrad('#8ab8d8', '#3a6a8a', 0.80, 1.0), poly([(XMIN - 0.05, 0.86), (XMAX + 0.05, 0.80), (XMAX + 0.05, 1.02), (XMIN - 0.05, 1.02)]))
    ship(cv, 1.08, 0.90, 0.26, kind='steamer', d=-1, hull='#2a2a30', funnel='#2a2a2a')
    house(cv, 0.5, 0.74, 0.66, 0.36, wall='#ece6d8', roof='hip', roofc='#6a5a5a', windows='rows', storeys=3, trim='#c8c0b0')
    S(cv, rect(0.18, 0.74, 0.82, 0.78), '#8a9a6a', bv=0.004, sh=0.1)
    for x in (0.08, 0.92):
        K.tree(cv, x, 0.78, 0.26, kind='round', leaf='#4a8a3a')
    deaconess(cv, 0.30, 0.86, 0.22, d=1, pose='carry')
    S(cv, rect(0.34, 0.74, 0.40, 0.77), '#f4f4f2', bv=0.004, sh=0.2)
    deaconess(cv, 0.64, 0.88, 0.22, d=-1, pose='walk')
    for i, x in enumerate((0.70, 0.76)):
        person(cv, x, 0.89, 0.11, d=-1, pose='walk', coat=('#a83a3a', '#e0b040')[i], legs='#3a3a4a', head='hair')


@wonder('industrial', 'country', tod='day', people='none', horizon=0.30, ground='#b89a5a', clouds=0.2)
def hz_corinth_canal(cv):
    xa, xb = ends()
    vx, vy = 0.5, 0.315
    cv.over('#3aa0c0', band(0.295, 0.325))                                   # the open sea at the far end
    cv.over('#a8884a', band(0.325, 1.02) * np.clip((noise(cv.rng, 24, 2) - 0.4) * 1.5, 0, 1) * 0.4)

    def edge(xn, y):
        return vx + (xn - vx) * (y - vy) / (1.02 - vy)
    wat = poly([(vx - 0.01, vy), (vx + 0.01, vy), (0.62, 1.02), (0.38, 1.02)])
    lf = poly([(vx - 0.02, vy), (vx - 0.01, vy), (0.38, 1.02), (0.06, 1.02)])
    rf = poly([(vx + 0.01, vy), (vx + 0.02, vy), (0.94, 1.02), (0.62, 1.02)])
    S(cv, lf, vgrad('#b8783a', '#7a4a22', vy, 1.0), bv=0.006, gl=0.1, sh=0)
    S(cv, rf, vgrad('#e8b070', '#b87a40', vy, 1.0), bv=0.006, gl=0.1, sh=0)
    for f in (0.15, 0.3, 0.45, 0.6, 0.75, 0.9):
        cv.over('#6a3a18', line([(vx - 0.02 + 0.01 * f, vy), (0.06 + 0.32 * f, 1.02)], mw(0.006, 0.0025)) * lf * 0.5)
        cv.over('#9a5a28', line([(vx + 0.02 - 0.01 * f, vy), (0.94 - 0.32 * f, 1.02)], mw(0.006, 0.0025)) * rf * 0.5)
    S(cv, wat, vgrad('#5ad0d0', '#1a8a9a', vy, 1.0), bv=0.004, gl=0.6, sh=0)
    # the high bridge across the cut
    y = 0.50
    a, b = edge(0.06, y) - 0.03, edge(0.94, y) + 0.03
    S(cv, rect(a, y - 0.012, b, y + 0.008), '#3a3a40', bv=0.004, gl=0.3, sh=0.35)
    cv.over('#3a3a40', lines([((x, y - 0.012), (x + 0.02, y - 0.04)) for x in np.arange(a, b, 0.04)] + [((a, y - 0.04), (b, y - 0.04))], mw(0.006, 0.0025)) * 0.9)
    # a steamer far below, its wake
    cv.add('#ffffff', poly([(0.49, 0.80), (0.51, 0.80), (0.53, 0.96), (0.47, 0.96)]) * 0.35)
    ship(cv, 0.5, 0.80, 0.07, kind='steamer', d=1, hull='#2a2a30')


@wonder('industrial', 'hall', people='none')
def hz_moscow_metro(cv):
    xa, xb = ends()
    vx, vy = 0.40, 0.48

    def P(X, Y, z):
        return (vx + X * 0.62 / z, vy - Y / z)
    marble, gold = '#efe6d4', '#d8b050'
    far = 11.0
    cv.fill(vgrad('#e8c878', '#a8884a', 0.0, 0.6))                                   # the yellow vault
    for X in (-1, 1):
        cv.over('#2a2420', poly([P(X, 0.30, 0.8), P(X, 0.30, far), P(X, -0.52, far), P(X, -0.52, 0.8)]))
    # the train drawing in behind the right-hand arcade, lit windows
    tr = poly([P(1.4, 0.06, 0.8), P(1.4, 0.06, far), P(1.4, -0.36, far), P(1.4, -0.36, 0.8)])
    S(cv, tr, '#3a5aa0', bv=0.006, gl=0.4, sh=0)
    D(cv, union(*[poly([P(1.4, -0.02, z), P(1.4, -0.02, z + 0.22), P(1.4, -0.16, z + 0.22), P(1.4, -0.16, z)]) for z in np.arange(0.9, far, 0.42)]), '#ffe8a8')
    D(cv, poly([P(1.4, -0.24, 0.8), P(1.4, -0.24, far), P(1.4, -0.28, far), P(1.4, -0.28, 0.8)]), '#c8ccd2')
    for X in (-1, 1):
        wall = poly([P(X, 0.30, 0.8), P(X, 0.30, far), P(X, -0.52, far), P(X, -0.52, 0.8)])
        ops = Z()
        for za in (0.9, 1.5, 2.3, 3.4, 5.0, 7.4):
            zb = za * 1.35
            ops = union(ops, poly([P(X, -0.52, za), P(X, 0.05, za)] + [P(X, 0.05 + 0.13 * math.sin(math.pi * t), za + (zb - za) * t) for t in np.linspace(0, 1, 10)] + [P(X, -0.52, zb)]))
        S(cv, sub(wall, ops), vgrad('#fbf6ea', '#c8bca4', 0.0, 1.0), bv=0.008, gl=0.4, sh=0.2)
        cv.over(gold, lines([[P(X, 0.30, 0.8), P(X, 0.30, far)], [P(X, 0.22, 0.8), P(X, 0.22, far)]], mw(0.01, 0.004)) * 0.9)
    fl = poly([P(-1, -0.52, 0.8), P(1, -0.52, 0.8), P(1, -0.52, far), P(-1, -0.52, far)])
    cv.over(vgrad('#c8a898', '#f0e0d0', vy, 1.0), fl)
    cv.over('#8a6a5a', lines([[P(X, -0.52, 0.8), P(X, -0.52, far)] for X in (-0.5, 0, 0.5)] + [[P(-1, -0.52, z), P(1, -0.52, z)] for z in (1.0, 1.4, 2.0, 3.0, 4.5, 7.0)],
                             mw(0.006, 0.0025)) * fl * 0.5)
    # ribs of the vault with mosaic panels between them
    for z in (0.95, 1.4, 2.0, 2.9, 4.2, 6.2, 9.0):
        rib = [P(X, 0.30 + 0.34 * math.sqrt(max(0.0, 1 - X * X)), z) for X in np.linspace(-1, 1, 24)]
        S(cv, line(rib, max(0.004, mw(0.05, 0.03) / z)), marble, bv=0.004, gl=0.5, sh=0.2)
        if z < 8:
            mx, my = P(0, 0.58, z * 1.2)
            S(cv, ell(mx, my, 0.09 / z, 0.05 / z), '#3a6ab0', bv=0.004, gl=0.6, sh=0.1)
            D(cv, ring(mx, my, 0.09 / z, 0.05 / z, max(0.003, 0.012 / z)), gold)
    # chandeliers along the hall
    for z in (5.5, 3.0, 1.7):
        cx_, cy_ = P(0, 0.14, z)
        r = 0.15 / z
        thin(cv, line([P(0, 0.62, z), (cx_, cy_ - r * 0.5)], max(0.003, 0.01 / z)), gold, sh=0)
        cv.glow(ell(cx_, cy_, r * 1.3, r * 0.8), '#ffe0a0', r * 0.8, 0.7)
        S(cv, union(ell(cx_, cy_, r * 0.9, r * 0.28), ell(cx_, cy_ - r * 0.35, r * 0.5, r * 0.2), ell(cx_, cy_ + r * 0.3, r * 0.25, r * 0.25)), gold, bv=0.006, gl=0.8, sh=0.2)
        for t in np.linspace(0, 2 * math.pi, 9, endpoint=False):
            glowdot(cv, cx_ + r * 0.95 * math.cos(t), cy_ - r * 0.12 + r * 0.25 * math.sin(t), max(0.004, r * 0.09), '#fff6d8', 0.9)
    if not ICON:       # passengers in 1930s coats
        for i, x in enumerate((-0.20, -0.12, 0.70, 0.82, 1.10, 1.18)):
            person(cv, x, 0.97 + 0.01 * (i % 2), 0.30, d=1 if i % 2 else -1, pose='walk' if i % 3 else 'stand', coat=('#3a3a40', '#5a4a3a', '#7a2a2a', '#2a3a4a')[i % 4],
                   legs='#2a2a2a', head=('cap', 'beret', 'hair')[i % 3])


# ===================================================================================== Atomic
@wonder('atomic', 'town', tod='day', clouds=0.6, people='none')
def hz_coventry_cathedral(cv):
    xa, xb = ends()
    red = '#a85848'
    vx, vy = 0.5, 0.52
    # the roofless shell: side walls with empty tracery windows, the great east window opening on the sky
    for k in (-1, 1):
        w = poly([(0.5 + k * 0.60, -0.02), (0.5 + k * 0.30, 0.20), (0.5 + k * 0.30, 0.80), (0.5 + k * 0.60, 1.02)])
        S(cv, w, vgrad(lighten(red, 0.08), darken(red, 0.25), 0.0, 1.0), bv=0.01, gl=0.1, sh=0.3)
        ops = Z()
        for t0 in (0.08, 0.40, 0.66):
            t1 = t0 + 0.16
            xa_, xb_ = 0.5 + k * (0.60 - 0.30 * t0 / 0.8), 0.5 + k * (0.60 - 0.30 * t1 / 0.8)
            ya, yb = 0.10 + 0.12 * t0, 0.10 + 0.12 * t1
            ops = union(ops, poly([(xa_, 0.62 - 0.1 * t0), (xa_, ya + 0.06), ((xa_ + xb_) / 2, ya - 0.02), (xb_, yb + 0.06), (xb_, 0.62 - 0.1 * t1)]))
        cv.over(vgrad('#c8d4e0', '#e8ecf0', 0.0, 0.7), ops * w)
        cv.over(darken(red, 0.3), (blur(ops, 0.004) - ops).clip(0, 1) * w)
    ew = rect(0.20, 0.20, 0.80, 0.80)
    top = poly([(0.20, 0.80), (0.20, 0.26), (0.26, 0.22), (0.30, 0.25), (0.38, 0.19), (0.46, 0.22), (0.54, 0.17), (0.62, 0.22), (0.70, 0.19), (0.76, 0.24), (0.80, 0.21), (0.80, 0.80)])
    win = parch(0.30, 0.70, 0.42, 0.74, k=0.7)
    S(cv, sub(top, win), vgrad(lighten(red, 0.12), darken(red, 0.2), 0.2, 0.8), bv=0.01, gl=0.1, sh=0.35)
    cv.over(vgrad('#5a4a44', '#8a7a70', 0.80, 1.0), poly([(0.20, 0.80), (0.80, 0.80), (1.10, 1.02), (-0.10, 1.02)]))
    for _ in range(26):
        x, y = 0.05 + 0.9 * cv.rng.random(), 0.82 + 0.17 * cv.rng.random()
        S(cv, ell(x, y, 0.012 + 0.01 * cv.rng.random(), 0.008), mix(red, '#4a3a34', cv.rng.random()), bv=0.004, gl=0.1, sh=0.2, ol=0.3)
    # the altar of rubble and the charred cross
    S(cv, poly([(0.38, 0.86), (0.40, 0.76), (0.60, 0.76), (0.62, 0.86)]), '#8a5a4a', bv=0.01, gl=0.1, sh=0.4)
    cv.over('#5a3a2e', lines([((0.40, 0.79), (0.60, 0.79)), ((0.39, 0.83), (0.61, 0.83)), ((0.48, 0.76), (0.47, 0.79)), ((0.55, 0.79), (0.56, 0.83))], mw(0.006, 0.0025)) * 0.7)
    beam = '#1e1814'
    S(cv, poly([(0.485, 0.76), (0.478, 0.42), (0.492, 0.405), (0.52, 0.41), (0.518, 0.76)]), beam, bv=0.006, gl=0.15, sh=0.4)
    S(cv, poly([(0.40, 0.505), (0.41, 0.48), (0.60, 0.47), (0.605, 0.50), (0.59, 0.515)]), beam, bv=0.006, gl=0.15, sh=0.4)
    cv.add('#c86a2a', lines([((0.49, 0.55), (0.50, 0.62)), ((0.44, 0.49), (0.47, 0.49))], mw(0.005, 0.002)) * 0.35)
    if not ICON:       # the new cathedral beside it: the tall engraved glass screen
        S(cv, rect(1.0, 0.10, 1.30, 0.86), '#b8907a', bv=0.01, gl=0.1, sh=0.3)
        gs = rect(1.04, 0.20, 1.22, 0.80)
        cv.over(vgrad('#c8d8e4', '#8aa0b0', 0.2, 0.8), gs)
        cv.over('#ffffff', lines([((x, 0.22), (x, 0.78)) for x in np.arange(1.06, 1.22, 0.03)] + [((1.04, y), (1.22, y)) for y in np.arange(0.24, 0.8, 0.07)], mw(0.004, 0.0016)) * gs * 0.5)
        for x in (1.08, 1.14, 1.19):
            cv.add('#ffffff', blur(union(ell(x, 0.36, 0.008), poly([(x - 0.012, 0.66), (x, 0.38), (x + 0.012, 0.66)])), 0.003) * 0.35)
        S(cv, rect(-0.25, 0.0, -0.10, 1.02), darken(red, 0.1), bv=0.01, gl=0.1, sh=0.3)


@wonder('atomic', 'country', tod='day', flank=['trees'], people='none')
def hz_obninsk_nuclear_power_plant(cv):
    xa, xb = ends()
    if not ICON:       # power lines running away across the fields
        for x in (-0.12, 1.14):
            thin(cv, lines([[(x - 0.04, 0.84), (x, 0.40), (x + 0.04, 0.84)], [(x - 0.06, 0.46), (x + 0.06, 0.46)], [(x - 0.05, 0.54), (x + 0.05, 0.54)]], mw(0.01, 0.004)), '#6a6e76', sh=0.2)
        cv.over('#3a3a3a', lines([bez((-0.18, 0.46), (0.3, 0.56), (0.66, 0.50), 12), bez((0.66, 0.50), (0.9, 0.52), (1.20, 0.46), 12)], mw(0.004, 0.0016)) * 0.6)
    # the plain brick station building of 1954 and its tall ventilation stack
    S(cv, taper([(0.80, 0.84), (0.80, 0.12)], 0.075, 0.045), hgrad('#c8c4bc', '#7a766e', 0.76, 0.84), bv=0.008, gl=0.2, sh=0.35)
    for y in (0.14, 0.20):
        D(cv, rect(0.77, y, 0.83, y + 0.025), '#c84a3a')
    b = rect(0.10, 0.46, 0.72, 0.86)
    S(cv, b, vgrad('#c06a50', '#8a4434', 0.46, 0.86), bv=0.008, gl=0.15, sh=0.35)
    cv.over('#6a2a20', lines([((0.10, y), (0.72, y)) for y in np.arange(0.48, 0.86, 0.016)], mw(0.004, 0.0018)) * b * 0.3)
    S(cv, rect(0.09, 0.44, 0.73, 0.47), '#e8e0d0', bv=0.004, sh=0.3)
    wins = union(*[rect(x - 0.025, y, x + 0.025, y + 0.07) for x in np.arange(0.16, 0.70, 0.075) for y in (0.51, 0.64) if not (0.37 < x < 0.45 and y > 0.6)])
    S(cv, wins, '#f2efe8', bv=0.003, gl=0.2, sh=0.1, ol=0.3)
    D(cv, wins * (1 - lines([((x, 0.5), (x, 0.73)) for x in np.arange(0.16, 0.70, 0.075)], mw(0.008, 0.003))), '#4a6a84')
    D(cv, rect(0.36, 0.70, 0.46, 0.86), '#3a2a20', depth=-1)
    S(cv, rect(0.33, 0.68, 0.49, 0.70), '#e8e0d0', bv=0.004, sh=0.3)
    # the atom: electric-blue orbits glowing over the roof
    ax, ay = 0.36, 0.25
    orb = union(*[rot(ring(ax, ay, 0.20, 0.07, mw(0.016, 0.006)), a, ax, ay) for a in (0, 60, 120)])
    cv.glow(orb, '#5ac8ff', 0.04, 0.8)
    S(cv, orb, '#8ae0ff', bv=0.004, gl=0.8, sh=0, ol=0.3)
    S(cv, ell(ax, ay, 0.035), rgrad(ax - 0.01, ay - 0.01, 0.05, '#ffffff', '#2a8ad8'), bv=0.01, gl=0.9, sh=0)
    for x, h in ((0.04, 0.42), (0.94, 0.36)) + (((-0.20, 0.5), (-0.04, 0.44), (1.04, 0.5), (1.22, 0.4)) if not ICON else ()):
        birch(cv, x, 0.90, h, w=0.02)
    if not ICON:       # engineers in white coats on the steps
        for i, x in enumerate((0.30, 0.52, 0.58)):
            person(cv, x, 0.90 + 0.01 * i, 0.20, d=1 if i == 0 else -1, pose='stand' if i else 'hold', coat='#f4f4f0', legs='#3a3a4a', head='hair')


@wonder('atomic', 'meadow', tod='day', people='none', horizon=0.56)
def hz_stoke_mandeville_games(cv):
    xa, xb = ends()
    if not ICON:       # the brick hospital, a pavilion hung with bunting
        house(cv, -0.06, 0.58, 0.40, 0.22, wall='#b0604a', roof='hip', roofc='#5a4a4a', windows='rows', courses='brick')
        house(cv, 1.08, 0.58, 0.28, 0.18, wall='#f2f0e8', roof='gable', roofc='#3a6a3a', windows='none')
        cv.over('#ffffff', line(bez((0.94, 0.42), (1.08, 0.48), (1.22, 0.42), 12), 0.003) * 0.8)
        for i, t in enumerate(np.linspace(0.05, 0.95, 9)):
            x = 0.94 + 0.28 * t
            y = 0.42 + 0.06 * 4 * t * (1 - t)
            S(cv, poly([(x - 0.01, y), (x + 0.01, y), (x, y + 0.025)]), ('#d83a2a', '#3a7ac8', '#f0c030')[i % 3], bv=0.002, sh=0, ol=0.3)
    cv.over('#5a9a3a', lines([((x, 0.56), (x + 0.3, 1.02)) for x in np.arange(xa - 0.3, xb, 0.08)], mw(0.03, 0.012)) * band(0.56, 1.02) * 0.25)
    target(cv, 0.86, 0.46, 0.09)
    wheelchair_archer(cv, 0.34, 0.92, 0.56, d=1, coat='#f2f2ee', legs='#2a3a5a')
    if not ICON:       # more archers, nurses and doctors looking on
        target(cv, 1.18, 0.52, 0.06)
        wheelchair_archer(cv, -0.12, 0.88, 0.40, d=1, coat='#e8e0c8', legs='#4a3a2a')
        for i, x in enumerate((0.66, 0.74)):
            person(cv, x, 0.86, 0.26, d=-1, pose='stand', coat=('#f4f4f2', '#2a4a8a')[i], legs=('#3a3a3a', '#2a4a8a')[i], head=('hair', 'hood')[i], headc='#f4f4f2')


@wonder('atomic', 'meadow', tod='dusk', people='none', horizon=0.62)
def hz_tallinn_song_festival_grounds(cv):
    xa, xb = ends()
    if not ICON:       # the festival fire tower
        S(cv, rect(1.10, 0.12, 1.14, 0.64), '#d8d4cc', bv=0.006, gl=0.3, sh=0.3)
        S(cv, rect(1.08, 0.10, 1.16, 0.14), '#c8c4bc', bv=0.004, sh=0.2)
    # the great curved concrete shell of 1960 with its choir of thousands on the tiers
    outer = poly([(0.04 + 0.92 * t, 0.66 - 0.54 * math.sin(math.pi * t) ** 0.8 - 0.06 * t) for t in np.linspace(0, 1, 30)] + [(0.96, 0.70), (0.04, 0.70)])
    inner = poly([(0.14 + 0.72 * t, 0.68 - 0.40 * math.sin(math.pi * t) ** 0.8 - 0.05 * t) for t in np.linspace(0, 1, 30)] + [(0.86, 0.72), (0.14, 0.72)])
    S(cv, sub(outer, inner), vgrad('#f4f2ee', '#a8a8a6', 0.1, 0.7), bv=0.02, gl=0.4, sh=0.4)
    cv.over(vgrad('#fff0d0', '#e0a868', 0.28, 0.72), inner)
    cv.over('#c8a070', lines([((0.14, y), (0.86, y)) for y in np.arange(0.46, 0.70, 0.04)], mw(0.006, 0.0025)) * inner * 0.6)
    cols = ('#f4f2ec', '#d83a2a', '#f0c030', '#2a5a9a', '#3a8a4a', '#f4f2ec')
    for r, y in enumerate(np.arange(0.47, 0.70, 0.038)):
        for i, x in enumerate(np.arange(0.17 + 0.01 * (r % 2), 0.84, 0.022)):
            t = (x - 0.14) / 0.72
            if y < 0.68 - 0.40 * math.sin(math.pi * t) ** 0.8 - 0.05 * t + 0.02:      # keep the singers inside the shell
                continue
            S(cv, ell(x, y, 0.009, 0.014), cols[(i * 7 + r * 3) % 6], bv=0.003, gl=0.3, sh=0, ol=0.25)
    # the grass slope packed with listeners
    cv.over(vgrad('#4a7a3a', '#2a4a22', 0.74, 1.0), poly([(xa, 0.80), (0.5, 0.74), (xb, 0.80), (xb, 1.02), (xa, 1.02)]))
    for _ in range(int(160 * (XMAX - XMIN))):
        x, y = xa + (xb - xa) * cv.rng.random(), 0.80 + 0.2 * cv.rng.random()
        cv.over(cols[int(cv.rng.integers(6))], ell(x, y, 0.006 + 0.006 * (y - 0.8) * 5, 0.008 + 0.008 * (y - 0.8) * 5) * 0.9)


@wonder('atomic', 'coast', tod='day', people='none', horizon=0.42)
def hz_channel_tunnel(cv):
    xa, xb = ends()
    if not ICON:
        # splash: a cut-away of the strait - chalk cliffs and the sea above, the twin running tunnels and the service
        # tunnel in the chalk marl below, a train racing through one of them
        S(cv, poly([(XMIN - 0.05, 0.26), (0.10, 0.28), (0.30, 0.34), (0.40, 0.40), (0.40, 0.52), (XMIN - 0.05, 0.52)]), vgrad('#f6f6f0', '#c8c8bc', 0.26, 0.52), bv=0.012, gl=0.15, sh=0.3)
        cv.over('#5a9a3a', poly([(XMIN - 0.05, 0.25), (0.10, 0.27), (0.30, 0.33), (0.40, 0.39), (0.40, 0.41), (0.30, 0.36), (0.10, 0.30), (XMIN - 0.05, 0.29)]))
        cv.over(vgrad('#4a8ac0', '#1a4a7a', 0.40, 0.52), rect(0.40, 0.40, XMAX + 0.05, 0.52))
        cv.add('#ffffff', lines([((x, 0.42 + 0.03 * ((i * 3) % 3)), (x + 0.05, 0.42 + 0.03 * ((i * 3) % 3))) for i, x in enumerate(np.arange(0.45, XMAX, 0.09))], 0.003) * 0.4)
        ship(cv, 0.95, 0.405, 0.22, kind='liner', d=-1, hull='#2a3a5a')
        geo = band(0.52, 1.02)
        cv.over(vgrad('#c0b89c', '#7a7058', 0.52, 1.0), geo)
        cv.over('#8a8064', lines([((XMIN, y), (XMAX, y + 0.02)) for y in (0.58, 0.88, 0.95)], mw(0.008, 0.003)) * geo * 0.6)
        for y, r in ((0.66, 0.06), (0.86, 0.06), (0.76, 0.035)):
            tube = rrect(XMIN - 0.1, y - r, XMAX + 0.1, y + r, r)
            S(cv, tube, '#d8d8d0', bv=0.01, gl=0.3, sh=0.3)
            D(cv, rrect(XMIN - 0.1, y - r * 0.75, XMAX + 0.1, y + r * 0.75, r * 0.7), '#26262a', depth=-1)
            cv.over('#5a5a5e', lines([((x, y - r * 0.75), (x, y + r * 0.75)) for x in np.arange(XMIN, XMAX, 0.05)], mw(0.006, 0.0025)) * 0.6)
            for x in np.arange(XMIN + 0.02, XMAX, 0.12):
                glowdot(cv, x, y - r * 0.55, 0.004, '#fff0c0', 0.6)
        tr = union(rect(0.10, 0.625, 0.86, 0.695), poly([(0.86, 0.625), (0.94, 0.645), (1.0, 0.68), (1.0, 0.695), (0.86, 0.695)]))
        S(cv, tr, vgrad('#ffffff', '#b8bcc4', 0.625, 0.695), bv=0.012, gl=0.7, sh=0.2)
        D(cv, tr * band(0.677, 0.686), '#2a4a9a')
        D(cv, union(*[rect(x, 0.638, x + 0.05, 0.655) for x in np.arange(0.14, 0.82, 0.07)]) * tr, '#2a3a4a')
        glowdot(cv, 0.99, 0.685, 0.008, '#fff8e0', 0.9)
        cv.add('#ffffff', blur(lines([((0.02, 0.64), (0.09, 0.64)), ((-0.04, 0.68), (0.08, 0.68))], 0.004), 0.004) * 0.6)
        return
    # chalk cliffs and downs above the portal
    S(cv, poly([(xa, 0.30), (0.20, 0.32), (0.58, 0.40), (0.72, 0.52), (0.72, 0.84), (xa, 0.84)]), vgrad('#f4f4ee', '#c8c8be', 0.3, 0.84), bv=0.012, gl=0.15, sh=0.3)
    cv.over('#5a9a3a', poly([(xa, 0.28), (0.20, 0.30), (0.58, 0.38), (0.72, 0.50), (0.72, 0.53), (0.58, 0.42), (0.20, 0.35), (xa, 0.34)]))
    cv.over('#a8a89c', lines([((xa, y), (0.72, y + 0.05)) for y in (0.46, 0.58, 0.70)], mw(0.006, 0.0025)) * 0.5)
    S(cv, rect(xa, 0.84, xb, 1.02), '#8a8a80', bv=0.006, gl=0.1, sh=0.2)
    # the round concrete portal and the train racing out of it
    pc = (0.30, 0.68)
    S(cv, ell(pc[0], pc[1], 0.20, 0.20) * band(-9, 0.85), '#b8b8b2', bv=0.02, gl=0.3, sh=0.35)
    D(cv, ell(pc[0], pc[1], 0.15, 0.15) * band(-9, 0.85), '#141416', depth=-1)
    thin(cv, lines([((0.10, 0.85), (xb, 0.85)), ((0.10, 0.88), (xb, 0.88))], mw(0.01, 0.004)), '#5a5a5a', sh=0.1)
    tr = union(rect(0.26, 0.66, 0.84, 0.84), poly([(0.84, 0.66), (0.92, 0.70), (0.99, 0.80), (0.99, 0.84), (0.84, 0.84)]))
    tr = inter(tr, union(rect(0.30, 0, 2, 1), ell(pc[0], pc[1], 0.15, 0.15)))
    S(cv, tr, vgrad('#ffffff', '#b8bcc4', 0.66, 0.84), bv=0.02, gl=0.7, sh=0.35)
    D(cv, tr * band(0.785, 0.80), '#2a4a9a')
    D(cv, union(*[rect(x, 0.70, x + 0.06, 0.74) for x in np.arange(0.34, 0.78, 0.08)]) * tr, '#2a3a4a')
    D(cv, poly([(0.86, 0.68), (0.91, 0.705), (0.95, 0.75), (0.88, 0.75)]), '#1a2a3a')
    glowdot(cv, 0.975, 0.81, 0.012, '#fff8e0', 0.9)


# ===================================================================================== Information
@wonder('information', 'city', tod='dusk', people='none', horizon=0.74)
def hz_dresden_frauenkirche(cv):
    xa, xb = ends()
    cv.over(vgrad('#4a5a8a', '#2a3a5a', 0.80, 1.0), band(0.80, 1.02))              # the Elbe
    stone = '#e6d6b2'
    rng = cv.rng
    pts = [(0.25, 0.52), (0.29, 0.48), (0.32, 0.43), (0.335, 0.37), (0.35, 0.31), (0.38, 0.265), (0.42, 0.235), (0.46, 0.222), (0.50, 0.219)]
    bell = poly(pts + [(1 - x, y) for x, y in pts[::-1]])
    # the corner stair towers with their little lanterns
    for x in (0.20, 0.80):
        S(cv, rect(x - 0.04, 0.38, x + 0.04, 0.80), hgrad(lighten(stone, 0.1), darken(stone, 0.25), x - 0.04, x + 0.04), bv=0.012, gl=0.2, sh=0.35)
        S(cv, union(ell(x, 0.38, 0.045, 0.04) * band(-9, 0.385), rect(x - 0.012, 0.29, x + 0.012, 0.35)), stone, bv=0.008, gl=0.2, sh=0.3)
        S(cv, poly([(x - 0.018, 0.30), (x, 0.25), (x + 0.018, 0.30)]), '#6a7a70', bv=0.004, sh=0.2)
    body = rect(0.24, 0.50, 0.76, 0.86)
    S(cv, body, vgrad(lighten(stone, 0.08), darken(stone, 0.15), 0.5, 0.86), bv=0.01, gl=0.2, sh=0.35)
    D(cv, union(*[parch(x - 0.022, x + 0.022, 0.58, 0.72) for x in (0.31, 0.40, 0.60, 0.69)]), '#4a4a5a', depth=-1)
    D(cv, union(rect(0.46, 0.70, 0.54, 0.86), ell(0.5, 0.70, 0.04)), '#3a2a20', depth=-1)
    S(cv, poly([(0.44, 0.69), (0.5, 0.63), (0.56, 0.69)]), stone, bv=0.006, gl=0.2, sh=0.25)
    S(cv, bell, hgrad(lighten(stone, 0.2), darken(stone, 0.28), 0.25, 0.75), bv=0.03, gl=0.35, sh=0.4)
    D(cv, union(*[rect(x - 0.01, 0.44, x + 0.01, 0.48) for x in (0.40, 0.5, 0.60)]), '#4a4a5a', depth=-1)
    # dark blackened old stones among the new ones
    old = Z()
    for _ in range(46):
        x, y = 0.22 + 0.56 * rng.random(), 0.24 + 0.62 * rng.random()
        old = union(old, rect(x, y, x + 0.025 + 0.02 * rng.random(), y + 0.014))
    cv.over('#3a342c', old * union(body, bell) * 0.75)
    # the lantern with its golden orb and cross
    S(cv, rect(0.465, 0.15, 0.535, 0.225), stone, bv=0.006, gl=0.3, sh=0.3)
    D(cv, union(*[rect(x - 0.006, 0.165, x + 0.006, 0.21) for x in (0.48, 0.5, 0.52)]), '#4a4a5a', depth=-1)
    S(cv, ell(0.5, 0.15, 0.045, 0.025) * band(-9, 0.152), '#6a7a70', bv=0.006, gl=0.4, sh=0.2)
    S(cv, ell(0.5, 0.115, 0.018), rgrad(0.495, 0.11, 0.025, '#fff4b0', '#b08020'), bv=0.006, gl=0.9, sh=0.2)
    S(cv, union(rect(0.496, 0.06, 0.504, 0.10), rect(0.484, 0.072, 0.516, 0.08)), GOLD, bv=0.003, gl=0.9, sh=0.1)


@wonder('information', 'lab', people='none')
def hz_joint_european_torus(cv):
    xa, xb = ends()
    if ICON:
        cv.fill(rgrad(0.5, 0.5, 0.8, '#3a3a5a', '#101020'))
        cx, cy = 0.5, 0.58
        # the iron transformer limbs around the vessel (back ones first), the torus, a cut-away showing the plasma
        lim = [(cx + 0.40 * math.cos(math.radians(a)), cy + 0.18 * math.sin(math.radians(a)), math.sin(math.radians(a))) for a in range(0, 360, 45)]
        for x, y, s_ in sorted(lim, key=lambda q: q[2]):
            if s_ < 0:
                S(cv, rect(x - 0.04, y - 0.26, x + 0.04, y + 0.14), hgrad('#6a7a8a', '#2a3440', x - 0.04, x + 0.04), bv=0.01, gl=0.4, sh=0.3)
        tor = sub(ell(cx, cy, 0.36, 0.20), ell(cx, cy - 0.02, 0.17, 0.07))
        S(cv, tor, rgrad(cx - 0.1, cy - 0.12, 0.45, '#d8dce4', '#4a5260'), bv=0.06, gl=0.7, sh=0.4)
        cut = pie(cx, cy, 0.5, 10, 150) * tor
        cv.over('#1a1226', cut)
        pl = ring(cx, cy - 0.01, 0.265, 0.135, mw(0.05, 0.02))
        cv.glow(cut * pl, '#ff5ad0', 0.06, 1.0)
        cv.over('#ffb8f0', cut * pl)
        cv.over('#ffffff', cut * ring(cx, cy - 0.01, 0.265, 0.135, mw(0.016, 0.006)) * 0.8)
        cv.add('#ff70d0', blur(ring(cx, cy - 0.01, 0.265, 0.135, 0.03), 0.03) * tor * 0.45)
        D(cv, union(ring(cx, cy, 0.36, 0.20, mw(0.014, 0.006)), ring(cx, cy - 0.02, 0.17, 0.07, mw(0.014, 0.006))) * pie(cx, cy, 0.5, 10, 150), '#e8ecf2')
        for x, y, s_ in sorted(lim, key=lambda q: q[2]):
            if s_ >= 0 and not (10 < math.degrees(math.atan2((y - cy) / 0.18, (x - cx) / 0.40)) % 360 < 150):
                S(cv, rect(x - 0.045, y - 0.30, x + 0.045, y + 0.16), hgrad('#7a8a9a', '#2a3440', x - 0.045, x + 0.045), bv=0.012, gl=0.4, sh=0.35)
        return
    # splash: inside the vacuum vessel - tiled walls curving away to the right, a faint pink-violet ring of plasma
    cv.fill(vgrad('#1a1626', '#2c2640'))
    cv.add('#ff60d0', blur(ell(0.80, 0.48, 0.6, 0.4), 0.12) * 0.22)

    def dsec(cx_, cy_, sc):
        """the D-shaped cross-section of the vessel: flat inboard side to the left, round outboard side to the right"""
        return union(rect(cx_ - 0.45 * sc, cy_ - 0.62 * sc, cx_, cy_ + 0.62 * sc), ell(cx_, cy_, 0.62 * sc, 0.62 * sc) * rect(cx_, -1, 9, 2))
    secs = []
    for z in np.linspace(1.0, 0.0, 15):                              # far to near; the torus bends away to the right
        sc = 0.10 + 1.05 * (1 - z) ** 1.5
        secs.append((0.52 + 0.55 * z ** 0.75 - 0.25 * (1 - z) ** 2, 0.50, sc, z))
    for cx_, cy_, sc, z in secs:
        rg = sub(dsec(cx_, cy_, sc), dsec(cx_ + 0.02 * sc, cy_, sc * 0.90))
        col = mix('#b8bcc8', '#4a4a60', z)
        S(cv, rg, vgrad(lighten(col, 0.15), darken(col, 0.25), cy_ - 0.62 * sc, cy_ + 0.62 * sc), bv=0.008, gl=0.5, sh=0.15, ol=0.4)
        cv.over(darken(col, 0.45), lines([((cx_ - 0.5 * sc, cy_ + f * 0.62 * sc), (cx_ + 0.7 * sc, cy_ + f * 0.62 * sc)) for f in np.linspace(-0.9, 0.9, 9)], mw(0.006, 0.0025)) * rg * 0.5)
    path = [(cx_ + 0.30 * sc, cy_ + 0.10 * sc) for cx_, cy_, sc, z in secs]
    cv.add('#ff50c8', blur(line(path, 0.09), 0.05) * 0.6)
    cv.add('#ffd8f8', blur(line(path, 0.025), 0.012) * 0.8)


@wonder('information', 'interior', people='none')
def hz_stasi_records_agency(cv):
    xa, xb = ends()
    vx, vy = 0.70, 0.44
    cv.fill(vgrad('#c8ccd0', '#6a6e74', 0.0, 1.0))
    for xn, col in ((-0.40 if ICON else -0.9, '#8a8e94'), (1.05 if ICON else 1.6, '#9aa0a6')):
        m = poly([(xn, -0.05), (vx + (xn - vx) * 0.04, vy - 0.03), (vx + (xn - vx) * 0.04, vy + 0.03), (xn, 1.1)])
        S(cv, m, col, bv=0.004, gl=0.2, sh=0)
        for f in np.linspace(-0.95, 0.95, 9):
            cv.over('#4a4e54', line([(xn, vy + (1.1 - vy) * f if f > 0 else vy + (vy + 0.05) * f), (vx + (xn - vx) * 0.04, vy + 0.03 * f)], mw(0.012, 0.005)) * m)
        for t in np.linspace(0.06, 1.0, 26):
            x = vx + (xn - vx) * t ** 1.6
            cv.over(('#a87a48', '#c89a60', '#8a6038')[int(t * 77) % 3], line([(x, vy - (vy + 0.05) * t ** 1.6 * 0.9), (x, vy + (1.1 - vy) * t ** 1.6 * 0.9)], max(0.002, mw(0.02, 0.008) * t ** 1.6)) * m * 0.75)
    for f in (0.3, 0.6, 1.0):
        cv.add('#f4faff', blur(line([(vx, vy - 0.03), (vx - 0.05 * f, vy - (vy + 0.05) * f)], mw(0.02, 0.008) * f), 0.008) * 0.8)
    cv.add('#e8f4ff', blur(ell(vx, vy - 0.2, 0.3, 0.3), 0.1) * 0.15)
    # the reading table and the opened file
    S(cv, poly([(xa, 0.74), (0.68, 0.74), (0.74, 1.05), (xa, 1.05)]), '#7a7e84', bv=0.008, gl=0.3, sh=0.4)
    S(cv, poly([(0.06, 0.80), (0.30, 0.76), (0.32, 0.98), (0.08, 1.02)]), '#c89a5a', bv=0.01, gl=0.2, sh=0.4)
    S(cv, poly([(0.30, 0.76), (0.56, 0.78), (0.58, 1.00), (0.32, 0.98)]), '#d8aa68', bv=0.01, gl=0.2, sh=0.3)
    S(cv, poly([(0.33, 0.79), (0.53, 0.80), (0.55, 0.96), (0.35, 0.95)]), '#f4f2ea', bv=0.004, gl=0.2, sh=0.2)
    cv.over('#4a4a50', lines([((0.36, y), (0.52, y + 0.006)) for y in np.arange(0.83, 0.94, 0.02)], mw(0.006, 0.0025)) * 0.6)
    S(cv, poly([(0.10, 0.82), (0.26, 0.80), (0.27, 0.90), (0.11, 0.92)]), '#e8e6de', bv=0.004, gl=0.2, sh=0.2)
    if not ICON:       # the reader with their own file
        person(cv, -0.12, 1.02, 0.56, d=1, pose='hold', coat='#5a6a7a', legs='#3a3a44', head='hair')


@wonder('information', 'sea', tod='day', people='none', horizon=0.60, clouds=0.25)
def hz_vindeby_offshore_wind_farm(cv):
    xa, xb = ends()
    cv.over('#8ab870', poly([(xa, 0.60), (xa, 0.585), (0.10, 0.575), (0.34, 0.585), (0.42, 0.60)]))
    if ICON:
        for x, wl, h, a in ((0.84, 0.635, 0.26, 40), (0.62, 0.665, 0.38, 75), (0.30, 0.73, 0.52, 15)):
            turbine(cv, x, wl, h, ang=a)
            cv.add('#ffffff', blur(rect(x - h * 0.08, wl, x + h * 0.08, wl + 0.008), 0.004) * 0.5)
        return
    rows = [(0.63, 0.20, np.linspace(0.40, 1.20, 6)), (0.70, 0.30, np.linspace(-0.20, 0.90, 5))]
    for wl, h, xs in rows:
        for i, x in enumerate(xs):
            turbine(cv, x, wl + 0.01 * i * (0.1 if wl < 0.66 else 0.0), h, ang=15 + 37 * i)
    ship(cv, 0.12, 0.80, 0.18, kind='supply', d=1, hull='#d84a2a', upper='#f2f2f0')


# ===================================================================================== National Wonders
@wonder('medieval', 'country', tod='day', national=True, people='none', horizon=0.58, ground='#4a7a34')
def hz_gelati_academy(cv):
    xa, xb = ends()
    for i, x in enumerate(np.arange(xa, xb, 0.07)):
        S(cv, ell(x, 0.60 + 0.02 * math.sin(i * 1.7), 0.06, 0.07), mix('#3a6a2a', '#2a4a22', (i % 3) / 2), bv=0.02, gl=0.1, sh=0.15, ol=0.3)
    gold = '#dcbc84'
    if not ICON:       # the long academy hall with its arcade and scholars reading
        S(cv, rect(-0.25, 0.60, 0.06, 0.84), gold, bv=0.008, gl=0.15, sh=0.3)
        S(cv, poly([(-0.26, 0.60), (-0.24, 0.52), (0.05, 0.52), (0.07, 0.60)]), '#7a5a4a', bv=0.006, sh=0.3)
        D(cv, union(*[parch(x - 0.02, x + 0.02, 0.70, 0.84) for x in np.arange(-0.20, 0.04, 0.06)]), '#3a2a1a', depth=-1)
        for x in (-0.17, -0.05):
            person(cv, x, 0.84, 0.12, d=1, pose='hold', coat='#3a2a2a', legs='#2a2a2a', head='hood')
    # the church of the Virgin: cross-in-square, a tall drum with blind arcades under a pointed cone, an apse
    S(cv, ell(0.74, 0.66, 0.08, 0.13) * band(0.53, 0.86), hgrad(lighten(gold, 0.1), darken(gold, 0.25), 0.66, 0.82), bv=0.012, gl=0.15, sh=0.35)
    S(cv, rect(0.16, 0.50, 0.74, 0.86), vgrad(lighten(gold, 0.08), darken(gold, 0.2), 0.5, 0.86), bv=0.01, gl=0.15, sh=0.35)
    S(cv, poly([(0.14, 0.505), (0.45, 0.38), (0.76, 0.505)]), '#7a5a4a', bv=0.01, gl=0.2, sh=0.3)
    S(cv, poly([(0.34, 0.50), (0.45, 0.36), (0.56, 0.50)]), gold, bv=0.008, gl=0.15, sh=0.2)
    D(cv, union(*[parch(x - 0.018, x + 0.018, 0.64, 0.76) for x in (0.24, 0.66)] + [parch(0.42, 0.48, 0.66, 0.86)]), '#3a2a1a', depth=-1)
    cv.over(darken(gold, 0.35), lines([[(x - 0.04, 0.80), (x - 0.04, 0.60)] + [(x + 0.04 * math.cos(t), 0.60 - 0.04 * math.sin(t)) for t in np.linspace(math.pi, 0, 8)] + [(x + 0.04, 0.80)]
                                       for x in (0.24, 0.66)], mw(0.008, 0.003)) * 0.6)
    drum = rect(0.385, 0.22, 0.515, 0.44)
    S(cv, drum, hgrad(lighten(gold, 0.15), darken(gold, 0.3), 0.385, 0.515), bv=0.012, gl=0.15, sh=0.35)
    D(cv, union(*[parch(x - 0.01, x + 0.01, 0.28, 0.36) for x in (0.42, 0.45, 0.48)]), '#3a2a1a', depth=-1)
    cv.over(darken(gold, 0.35), lines([[(x, 0.42), (x, 0.26)] for x in np.arange(0.395, 0.51, 0.015)], mw(0.005, 0.002)) * drum * 0.4)
    S(cv, poly([(0.375, 0.225), (0.45, 0.07), (0.525, 0.225)]), vgrad('#7a8a7a', '#4a5a4a', 0.07, 0.225), bv=0.01, gl=0.2, sh=0.35)
    if ICON:
        book(cv, 0.80, 0.86, 0.22, cover='#7a2a1a', pages='#f4ecd4', open_=True)


@wonder('renaissance', 'harbour', tod='day', national=True, people='none')
def hz_sacra_infermeria(cv):
    xa, xb = ends()
    honey = '#e4c48a'
    if ICON:
        # the long limestone ward on its bastion above the Grand Harbour, under the white eight-pointed cross
        S(cv, poly([(-0.05, 0.86), (-0.05, 0.62), (1.05, 0.62), (1.05, 0.86)]), vgrad('#d8b47a', '#a8844a', 0.62, 0.86), bv=0.01, gl=0.15, sh=0.3)
        hall = rect(0.04, 0.42, 0.96, 0.66)
        S(cv, hall, vgrad(lighten(honey, 0.08), darken(honey, 0.15), 0.42, 0.66), bv=0.01, gl=0.15, sh=0.35)
        S(cv, rect(0.03, 0.40, 0.97, 0.43), lighten(honey, 0.06), bv=0.004, sh=0.3)
        D(cv, union(*[rect(x - 0.018, 0.47, x + 0.018, 0.60) for x in np.arange(0.09, 0.95, 0.07)]), '#2a3a3a', depth=-1)
        cv.over(darken(honey, 0.3), lines([((0.04, y), (0.96, y)) for y in (0.46, 0.62)], mw(0.006, 0.0025)) * 0.5)
        S(cv, ell(0.5, 0.22, 0.17), '#16161a', bv=0.02, gl=0.4, sh=0.4)
        S(cv, ring(0.5, 0.22, 0.17, 0.17, mw(0.016, 0.006)), GOLD, bv=0.004, gl=0.7, sh=0)
        maltese(cv, 0.5, 0.22, 0.13)
        return
    # splash: inside the great ward - a long vaulted hall, curtained beds, knights of the Order tending the sick
    vx, vy = 0.5, 0.46

    def P(X, Y, z):
        return (vx + X * 0.70 / z, vy - Y / z)
    cv.fill(vgrad('#d8b47a', '#8a6a3a', 0.0, 1.0))
    far = 9.0
    for X in (-1, 1):
        S(cv, poly([P(X, 0.36, 0.7), P(X, 0.36, far), P(X, -0.54, far), P(X, -0.54, 0.7)]), vgrad('#f0d8a8', '#b89460', 0.0, 1.0), bv=0.006, gl=0.1, sh=0)
    S(cv, poly([P(-1, -0.54, 0.7), P(1, -0.54, 0.7), P(1, -0.54, far), P(-1, -0.54, far)]), vgrad('#a88a5a', '#d8c098', vy, 1.0), bv=0.004, sh=0)
    for z in (0.8, 1.1, 1.5, 2.1, 3.0, 4.3, 6.2):
        S(cv, line([P(X, 0.36 + 0.30 * math.sqrt(max(0, 1 - X * X)), z) for X in np.linspace(-1, 1, 24)], max(0.004, 0.03 / z)), '#f4e4c0', bv=0.004, gl=0.3, sh=0.2)
    ex, ey = P(0, -0.1, far)
    cv.over(vgrad('#8ac8f0', '#2a6aa0', ey - 0.05, ey + 0.03), parch(ex - 0.03, ex + 0.03, ey - 0.03, ey + 0.04))
    for X in (-0.78, 0.78):
        for z in (0.9, 1.3, 1.9, 2.8, 4.2):
            bx, by = P(X, -0.42, z)
            w = 0.18 / z
            S(cv, rect(bx - w, by - 0.1 / z, bx + w, by), '#f4f2ea', bv=0.004, gl=0.2, sh=0.25)
            S(cv, rect(bx - w * 1.05, by - 0.42 / z, bx - w * 0.8, by), '#a83a2a', bv=0.004, gl=0.2, sh=0.2)
            S(cv, rect(bx - w, by - 0.44 / z, bx + w, by - 0.40 / z), '#6a4a2a', bv=0.003, sh=0.1)
    for x, d in ((0.24, 1), (0.76, -1), (-0.12, 1), (1.12, -1)):
        Pp = person(cv, x, 0.96, 0.42, d=d, pose='hold', coat='#141418', legs='#141418', head='hair')
        n_ = Pp['n']
        maltese(cv, n_[0] + d * 0.012, n_[1] + 0.06, 0.03)


@wonder('renaissance', 'interior', national=True, people='none')
def hz_stockholms_banco(cv):
    xa, xb = ends()
    cv.over(vgrad('#5a3a24', '#2a1a10', 0.0, 0.56), band(-1, 0.56))
    S(cv, rect(xa, 0.56, xb, 1.02), vgrad('#6a4428', '#3a2414', 0.56, 1.0), bv=0.01, gl=0.4, sh=0.2)
    copper = '#c87a48'
    if not ICON:       # the counter scene: a clerk hands over a sealed note, porters carry the copper plates off
        S(cv, rect(-0.25, 0.08, 1.25, 0.12), '#3a2414', bv=0.004, sh=0.2)
        P = person(cv, 0.0, 0.62, 0.44, d=1, pose='hold', coat='#1e1e24', legs='#1e1e24', head='hair')
        hx, hy = P['a1'][1]
        S(cv, rect(hx, hy - 0.03, hx + 0.07, hy + 0.02), '#f2e8cc', bv=0.003, gl=0.2, sh=0.2)
        person(cv, 1.0, 0.62, 0.44, d=-1, pose='raise', coat='#6a2a2a', legs='#3a2a2a', head='hair')
        for i, x in enumerate((1.12, 1.22)):
            Pp = person(cv, x, 0.98, 0.36, d=1, pose='carry', coat='#5a4a3a', legs='#3a3a2a', head='cap')
            hx, hy = Pp['a1'][1]
            S(cv, rect(hx - 0.05, hy - 0.06, hx + 0.03, hy + 0.01), copper, bv=0.006, gl=0.6, sh=0.3)
    # a square copper plate coin, stamped at its corners and centre, and one of Europe's first printed banknotes
    pl = rot(rect(0.08, 0.50, 0.50, 0.92), 8, 0.29, 0.71)
    S(cv, pl, rgrad(0.22, 0.60, 0.5, '#f0a878', '#7a3e1a'), bv=0.03, gl=0.6, sh=0.5)
    for (x, y) in ((0.15, 0.58), (0.43, 0.56), (0.17, 0.86), (0.45, 0.84), (0.30, 0.71)):
        D(cv, ell(x, y, 0.048), '#a85a2a', depth=-1)
        crown(cv, x, y - 0.006, 0.05, col='#e8a070', gem='#a85a2a')
    note = rot(rect(0.46, 0.20, 0.90, 0.62), -6, 0.68, 0.41)
    S(cv, note, vgrad('#f8f0d8', '#d8c8a0', 0.2, 0.62), bv=0.008, gl=0.2, sh=0.45)
    cv.over('#5a4a3a', rot(sub(rect(0.49, 0.23, 0.87, 0.59), rect(0.50, 0.24, 0.86, 0.58)), -6, 0.68, 0.41) * 0.7)
    cv.over('#3a3028', rot(lines([((0.53, y), (0.83, y)) for y in np.arange(0.30, 0.46, 0.03)], mw(0.008, 0.003)), -6, 0.68, 0.41) * 0.55)
    cv.over('#3a3028', rot(line(bez((0.54, 0.52), (0.60, 0.48), (0.66, 0.53), 10), mw(0.006, 0.0025)), -6, 0.68, 0.41) * 0.8)
    for x, y in ((0.74, 0.53), (0.82, 0.52)):
        S(cv, ell(x, y, 0.032), rgrad(x - 0.01, y - 0.01, 0.04, '#e05a4a', '#7a1a12'), bv=0.008, gl=0.5, sh=0.3)


@wonder('atomic', 'interior', national=True, people='none')
def hz_copenhagen_institute_for_theoretical_physics(cv):
    xa, xb = ends()
    br = band(-1, 0.86)
    cv.over(vgrad('#a85a44', '#6a3428', 0.0, 0.86), br)
    cv.over('#4a2218', lines([((xa, y), (xb, y)) for y in np.arange(0.02, 0.86, 0.035)], mw(0.005, 0.002)) * br * 0.45)
    if not ICON:       # a tall window on the red-brick institute, physicists arguing round the table
        win = rect(0.92, 0.06, 1.18, 0.66)
        cv.over(vgrad('#c8dcec', '#eef2f4', 0.06, 0.66), win)
        house(cv, 1.05, 0.66, 0.22, 0.22, wall='#b05a44', roof='hip', roofc='#5a4a48', windows='rows', courses='brick')
        S(cv, sub(rect(0.90, 0.04, 1.20, 0.68), win), '#e8e4dc', bv=0.008, sh=0.3)
        D(cv, union(rect(1.045, 0.06, 1.055, 0.66), rect(0.92, 0.35, 1.18, 0.36)), '#e8e4dc')
    # the blackboard full of chalk working, a model atom of rings in front
    S(cv, rect(0.06, 0.08, 0.94, 0.64), '#7a5a3a', bv=0.012, gl=0.3, sh=0.45)
    bd = rect(0.09, 0.11, 0.91, 0.61)
    cv.over(vgrad('#2a4a3a', '#1a3026', 0.11, 0.61), bd)
    chalk = []
    rng = cv.rng
    for r, y in enumerate((0.17, 0.25, 0.33, 0.41, 0.49)):
        x = 0.13
        while x < (0.58 if r < 4 else 0.86):
            w = 0.03 + 0.05 * rng.random()
            kind = int(rng.integers(4))           # chalk working that reads as mathematics, never as letters
            if kind == 0:                         # a wavy term
                chalk.append([(x + w * t, y + 0.012 * math.sin(t * 11)) for t in np.linspace(0, 1, 10)])
            elif kind == 1:                       # an integral sign followed by a squiggle
                chalk.append([(x + 0.012, y - 0.028), (x + 0.006, y - 0.022), (x + 0.004, y + 0.022), (x - 0.002, y + 0.028)])
                chalk.append([(x + 0.014 + w * 0.8 * t, y + 0.01 * math.sin(t * 8)) for t in np.linspace(0, 1, 8)])
            elif kind == 2:                       # a fraction: two squiggles over a bar
                chalk.append([(x, y), (x + w, y)])
                for dy in (-0.016, 0.016):
                    chalk.append([(x + w * (0.15 + 0.7 * t), y + dy + 0.006 * math.sin(t * 12)) for t in np.linspace(0, 1, 7)])
            else:                                 # an arrow
                chalk.append([(x, y), (x + w, y)])
                chalk.append([(x + w - 0.012, y - 0.01), (x + w, y), (x + w - 0.012, y + 0.01)])
            x += w + 0.025
    chalk.append([(0.12, 0.555), (0.86, 0.555)])
    cv.over('#eef2ee', lines(chalk, mw(0.008, 0.003)) * bd * 0.8)
    ax, ay = 0.74, 0.30
    cv.over('#eef2ee', union(*[rot(ring(ax, ay, 0.12, 0.04, mw(0.008, 0.003)), a, ax, ay) for a in (0, 60, 120)]) * 0.75)
    cv.over('#eef2ee', ell(ax, ay, 0.015) * 0.8)
    S(cv, rect(0.06, 0.62, 0.94, 0.65), '#6a4a2a', bv=0.004, sh=0.3)
    S(cv, rect(xa, 0.86, xb, 1.02), '#5a3a22', bv=0.004, gl=0.3, sh=0.2)
    if not ICON:       # young physicists arguing round the table in front of the board
        for i, (x, d, pose) in enumerate(((-0.20, 1, 'raise'), (-0.06, -1, 'hold'), (0.84, -1, 'stand'))):
            person(cv, x, 0.98, 0.44, d=d, pose=pose, coat=('#3a3a44', '#5a4a3a', '#2a3a4a')[i], legs='#2a2a30', head='hair', headc=('#2a1e16', '#8a6a4a', '#3a2a1a')[i])
        S(cv, rect(-0.24, 0.84, 0.30, 0.88), '#6a4a2a', bv=0.006, gl=0.3, sh=0.4)
        for x in (-0.20, 0.26):
            S(cv, rect(x - 0.01, 0.88, x + 0.01, 0.98), '#5a3a22', bv=0.004, sh=0.3)
    if ICON:
        mx, my = 0.72, 0.78
        thin(cv, line([(mx, my), (mx, 0.95)], mw(0.016, 0.006)), '#6a4a2a', sh=0.3)
        S(cv, ell(mx, 0.95, 0.07, 0.02), '#5a3a22', bv=0.006, sh=0.3)
        for a in (0, 60, 120):
            S(cv, rot(ring(mx, my, 0.17, 0.065, mw(0.016, 0.006)), a, mx, my), BRASS, bv=0.004, gl=0.8, sh=0.3)
        S(cv, ell(mx, my, 0.035), rgrad(mx - 0.01, my - 0.01, 0.05, '#ff8a6a', '#a8281e'), bv=0.012, gl=0.8, sh=0.3)
        for a in (20, 140, 260):
            glowdot(cv, mx + 0.17 * math.cos(math.radians(a)) * 0.95, my + 0.065 * math.sin(math.radians(a)), 0.014, '#7ad8ff', 0.8)


if __name__ == '__main__':
    run('icons_r11_pf', ICONS, 'r11_pf', procs=4)
