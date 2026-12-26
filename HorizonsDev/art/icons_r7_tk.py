"""Horizons round 7 "Tapestry", batch TK - the thread "the Hour" (clocks and time).

Five technology emblems (fin(cv, 'azure')), five ordinary buildings, and five wonders drawn as icon + splash from
ONE scene function (World Wonders gold, the Worshipful Company of Clockmakers silver).
Every dial carries tick marks and hands only - never numerals or letters.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_fw_a import rects, lines, ells, polys, glowdot, bez, lattice
from icons_r4_qa import body, hd, glasses, sline, spoly, arcpts, ellp, motion
from icons_r2_ev import rim, vmask, hmask, rmask

ICON = (MODE == 'icon')


def mw(icon, other):
    """Mode-dependent size: thin things must survive the 6x reduction of an icon."""
    return icon if ICON else other


# ============================================================== clock helpers
def cpt(cx, cy, rx, a, ry=None):
    """Point on a dial: clock angle a in degrees (0 = twelve o'clock, clockwise)."""
    ry = rx if ry is None else ry
    t = math.radians(a)
    return (cx + rx * math.sin(t), cy - ry * math.cos(t))


def hand_m(cx, cy, r, a, L, w, ry=None, tail=0.16, tip=0.25):
    """Tapered clock hand: length L and width w as fractions of r, clock angle a."""
    k = 1.0 if ry is None else ry / r
    t = math.radians(a)
    s_, c_ = math.sin(t), math.cos(t)

    def P(u, v):
        return (cx + (u * s_ + v * c_) * r, cy + (-u * c_ + v * s_) * r * k)
    return poly([P(-tail * L, -w * 0.45), P(0, -w * 0.5), P(L, -w * tip * 0.5), P(L, w * tip * 0.5), P(0, w * 0.5),
                 P(-tail * L, w * 0.45)])


def dial(cv, cx, cy, r, face='#f6f2e6', bezel='#1c1c1e', bw=0.13, ticks=12, minor=60, tick='#16161a', tw=0.075,
         hands=((300, 0.55, 0.11), (0, 0.80, 0.08)), handc='#141416', sec=None, ry=None, sh=0.35, ol=0.6,
         glass=0.3, pin='#141416', bezel_bevel=None, face_dark=0.12, tl=(0.70, 0.92)):
    """A clock dial with tick marks and hands (never numerals). sec = (angle, colour) for a seconds hand with a
    disc near its tip. Returns the face mask."""
    ry = r if ry is None else ry
    k = ry / r
    outer = ell(cx, cy, r, ry)
    if bezel is not None:
        cv.shape(outer, bezel, bevel=bezel_bevel or r * 0.12, gloss=0.5, shadow=sh, outline=ol, ow=mw(0.012, 0.005))
    fr = 1 - bw
    fm = ell(cx, cy, r * fr, ry * fr)
    cv.shape(fm, rgrad(cx - r * 0.3, cy - ry * 0.35, r * 1.4, lighten(face, 0.1), darken(face, face_dark)),
             bevel=r * 0.05, depth=-0.8, gloss=0, shadow=0 if bezel is not None else sh, outline=0.4, ow=mw(0.008, 0.004))
    R0, R1 = r * fr * tl[1], r * fr * tl[0]
    if minor:
        segs = [(cpt(cx, cy, R0, 360.0 * i / minor, R0 * k), cpt(cx, cy, R0 - r * fr * 0.08, 360.0 * i / minor, (R0 - r * fr * 0.08) * k))
                for i in range(minor) if (i * ticks) % minor]
        cv.over(tick, lines(segs, max(r * 0.018, mw(0.008, 0.0016))) * 0.85)
    if ticks:
        segs = [(cpt(cx, cy, R0, 360.0 * i / ticks, R0 * k), cpt(cx, cy, R1, 360.0 * i / ticks, R1 * k)) for i in range(ticks)]
        cv.over(tick, lines(segs, max(r * tw, mw(0.014, 0.003))))
    hm_all = Z()
    for (a, L, w) in hands:
        hm = hand_m(cx, cy, r, a, L, w, ry)
        cv.shape(hm, handc, bevel=r * 0.03, gloss=0.45, shadow=0.25, outline=0.3, sh_off=(r * 0.03, r * 0.05),
                 sh_blur=r * 0.04, ow=mw(0.008, 0.003))
        hm_all = union(hm_all, hm)
    if sec is not None:
        a, sc = sec
        p0, p1 = cpt(cx, cy, r * 0.22, a + 180, ry * 0.22), cpt(cx, cy, r * 0.84, a, ry * 0.84)
        cv.shape(line([p0, p1], max(r * 0.03, mw(0.012, 0.003))), sc, bevel=0, shadow=0.2, outline=0, sh_off=(r * 0.03, r * 0.05))
        dx, dy = cpt(cx, cy, r * 0.62, a, ry * 0.62)
        cv.shape(ell(dx, dy, r * 0.085, ry * 0.085), sc, bevel=r * 0.03, gloss=0.4, shadow=0.15, outline=0.3, ow=mw(0.006, 0.003))
    if pin:
        cv.shape(ell(cx, cy, r * 0.07, ry * 0.07), pin, bevel=r * 0.03, gloss=0.6, shadow=0, outline=0.3, ow=mw(0.006, 0.003))
    if glass:
        cv.add('#ffffff', fm * np.clip(1 - ((XN - (cx - r * 0.35)) ** 2 / (r * 0.55) ** 2 + (YN - (cy - ry * 0.45)) ** 2 / (ry * 0.35) ** 2), 0, 1) * glass)
    return fm


def gear_m(cx, cy, r, n, depth=0.13, hub=0.2, spokes=4, rimw=0.18, rot0=0.0, ry=None, pointed=False):
    """Gear-wheel mask: n teeth, spoked (crossings) with an arbor hole. pointed=True gives an escape wheel."""
    k = 1.0 if ry is None else ry / r
    step = 2 * math.pi / n
    r0 = r * (1 - depth)
    pts = []
    for i in range(n):
        a = rot0 + i * step
        prof = ((0.0, r0), (0.62, r * 1.0), (0.70, r0)) if pointed else ((0.0, r0), (0.14, r), (0.42, r), (0.56, r0))
        for f, rr in prof:
            aa = a + f * step
            pts.append((cx + rr * math.cos(aa), cy + rr * math.sin(aa) * k))
    m = poly(pts)
    if spokes:
        ri = r0 * (1 - rimw)
        win = sub(ell(cx, cy, ri, ri * k), ell(cx, cy, r * hub, r * hub * k))
        sp = lines([((cx, cy), (cx + r * math.cos(rot0 + 0.4 + j * 2 * math.pi / spokes), cy + r * math.sin(rot0 + 0.4 + j * 2 * math.pi / spokes) * k))
                    for j in range(spokes)], r * 0.16)
        m = sub(m, sub(win, sp))
    return sub(m, ell(cx, cy, r * hub * 0.35, r * hub * 0.35 * k))


def woodgrain(rng, base, freq=60, ang=0.0, k=9.0, lo=0.72, hi=0.38):
    """Colour field of wood with grain running at angle ang (deg)."""
    a = math.radians(ang)
    n1 = noise(rng, 3, 3)
    n2 = noise(rng, 40, 2)
    t = (XN * math.sin(a) + YN * math.cos(a))
    g = 0.5 + 0.5 * np.sin(t * freq + n1 * k)
    return C(base) * (lo + hi * g * (0.8 + 0.4 * n2))[..., None]


def brickfield(rng, col='#9a4a32', mortar='#cbb8a0', bw=0.06, bh=0.028, var=0.18, t=0.12):
    """Colour field of running-bond brickwork."""
    row = np.floor(YN / bh)
    off = (row % 2) * bw * 0.5
    col_i = np.floor((XN + 2 + off) / bw)
    hsh = np.sin(row * 12.9898 + col_i * 78.233) * 43758.5453
    v = (hsh - np.floor(hsh))
    f = C(col) * (1 - var + 2 * var * v)[..., None]
    fy = (YN / bh) - row
    fx = ((XN + 2 + off) / bw) - col_i
    mm = np.clip(np.maximum((t - np.minimum(fy, 1 - fy) * 2) / t, (t - np.minimum(fx, 1 - fx) * 2 * bw / bh) / t), 0, 1)
    mm = ndi.gaussian_filter(mm.astype(np.float32), 0.6 * U / 384.0)
    return f * (1 - mm[..., None]) + C(mortar) * mm[..., None]


def stained(cv, m, rng, cell=0.03, pal=('#2a4ab8', '#c8282a', '#e8b030', '#2a8a4a', '#7a3aa8', '#3a7ad8'), glow=0.6):
    """Leaded stained glass inside mask m."""
    u_ = (XN + YN) / cell
    v_ = (XN - YN) / cell
    gu, gv = np.floor(u_), np.floor(v_)
    hsh = np.sin(gu * 12.9898 + gv * 78.233) * 43758.5453
    idx = (np.abs(hsh - np.floor(hsh)) * len(pal)).astype(int) % len(pal)
    cols = np.stack([C(p) for p in pal])
    field = cols[idx] * (0.7 + 0.5 * noise(rng, 18, 2))[..., None]
    cv.over(np.clip(field, 0, 1), m)
    fu, fv = u_ - gu, v_ - gv
    lead = np.clip(1 - np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv)) / 0.09, 0, 1)
    cv.over('#1a1418', m * lead * 0.85)
    cv.glow(m, '#ffd8b0', 0.02, glow)


# ============================================================== people helpers (splashes)
def standing(cv, x, base, s, d, coat, skin='#e2b48c', legc='#2e2a28', shoe='#1a1614', arms=None, legs=None, sleeve=0.92,
             robe=None, robec=None, sh=0.3, **hk):
    """Standing person facing d (+1 right, -1 left); hk = keywords of hd(). Returns (body dict, head centre, hr)."""
    neck = (x, base - s * 0.70)
    hip = (x, base - s * 0.37)
    hc = (x + d * s * 0.012, base - s * 0.815)
    if arms is None:
        arms = ([(x - d * s * 0.04, base - s * 0.53), (x - d * s * 0.03, base - s * 0.39)],
                [(x + d * s * 0.05, base - s * 0.53), (x + d * s * 0.06, base - s * 0.39)])
    if legs is None:
        legs = ([(x - d * s * 0.02, base - s * 0.19), (x - d * s * 0.03, base)],
                [(x + d * s * 0.03, base - s * 0.19), (x + d * s * 0.05, base)])
    b = body(cv, neck, hip, s, d, arms=arms, legs=legs, cloth=coat, skin=skin, legc=legc, shoe=shoe, sleeve=sleeve,
             robe=robe, robec=robec, head=hc, sh=sh)
    hr = s * 0.088
    kw = dict(expr='calm')
    kw.update(hk)
    hd(cv, hc[0], hc[1], hr, skin, d=d, **kw)
    return b, hc, hr


def from_behind(cv, x, base, s, coat, hairc, skin='#e2b48c', legc='#2e2a28', arms=None, hair='short', robe=None,
                robec=None, lean=0.0, sh=0.3):
    """A person seen from behind (face hidden), looking up at something. Returns (head centre, hr)."""
    neck = (x + lean * s * 0.05, base - s * 0.70)
    hip = (x, base - s * 0.37)
    hc = (x + lean * s * 0.07, base - s * 0.815)
    if arms is None:
        arms = ([(x - s * 0.12, base - s * 0.53), (x - s * 0.13, base - s * 0.39)],
                [(x + s * 0.12, base - s * 0.53), (x + s * 0.13, base - s * 0.39)])
    legs = ([(x - s * 0.05, base - s * 0.19), (x - s * 0.055, base)], [(x + s * 0.05, base - s * 0.19), (x + s * 0.055, base)])
    body(cv, neck, hip, s, 0, arms=arms, legs=legs, cloth=coat, skin=skin, legc=legc, shoe='#1a1614', sleeve=0.95,
         robe=robe, robec=robec, head=hc, sh=sh)
    hr = s * 0.088
    hx, hy = hc
    if hair == 'long':
        cv.shape(spoly([(hx - hr * 1.05, hy - hr * 0.2), (hx + hr * 1.05, hy - hr * 0.2), (hx + hr * 1.1, hy + hr * 1.9),
                        (hx - hr * 1.1, hy + hr * 1.9)], 4), hairc, bevel=hr * 0.3, gloss=0.3, shadow=0, outline=0.5, ow=0.004)
    cv.shape(union(ell(hx - hr * 1.0, hy + hr * 0.1, hr * 0.2, hr * 0.28), ell(hx + hr * 1.0, hy + hr * 0.1, hr * 0.2, hr * 0.28)),
             skin, bevel=hr * 0.1, gloss=0.2, shadow=0, outline=0.45, ow=0.004)
    cv.shape(ell(hx, hy, hr, hr * 1.06), hairc, bevel=hr * 0.5, gloss=0.35, shadow=0, outline=0.5, ow=0.005)
    if hair == 'bun':
        cv.shape(ell(hx, hy - hr * 0.7, hr * 0.45, hr * 0.4), hairc, bevel=hr * 0.2, gloss=0.35, shadow=0, outline=0.5, ow=0.004)
    return hc, hr


def tophat(cv, hx, hy, hr, col='#1a1a1e', band_c='#4a2a24'):
    m = union(rect(hx - hr * 0.72, hy - hr * 2.05, hx + hr * 0.72, hy - hr * 0.6), ell(hx, hy - hr * 0.62, hr * 1.3, hr * 0.24))
    cv.shape(m, col, bevel=hr * 0.2, gloss=0.4, shadow=0, outline=0.5, ow=0.004)
    cv.over(band_c, rect(hx - hr * 0.72, hy - hr * 0.95, hx + hr * 0.72, hy - hr * 0.72) * 0.85)


def tie(cv, hc, hr, s, col='#8a1e22', shirt='#f2f0ea', d=1):
    """Shirt collar and necktie on a standing() figure seen from the side (d) or front."""
    x, y = hc[0] - d * hr * 0.15, hc[1] + hr * 1.25
    cv.shape(poly([(x - s * 0.04, y - s * 0.012), (x + s * 0.04, y - s * 0.012), (x, y + s * 0.05)]), shirt, bevel=0.002, shadow=0, outline=0.4, ow=0.003)
    cv.shape(poly([(x - s * 0.012, y + s * 0.004), (x + s * 0.012, y + s * 0.004), (x + s * 0.02, y + s * 0.16), (x, y + s * 0.19),
                   (x - s * 0.02, y + s * 0.16)]), col, bevel=0.002, shadow=0, outline=0.4, ow=0.003)


# ============================================================== 1. TECH: Water Clocks
def hz_tech_water_clocks():
    cv = Canvas(71101)
    K.parchment(cv, '#e4d2a4')
    cx, top, bot, wt, wb = 0.41, 0.20, 0.80, 0.235, 0.15
    cv.mul(blur(ell(cx + 0.06, bot + 0.03, 0.26, 0.045), 0.02), 0.45)
    # a flared vessel with gently curved flanks and a low foot
    left = bez((cx - wt, top), (cx - wt * 0.92, 0.58), (cx - wb, bot))
    right = bez((cx + wb, bot), (cx + wt * 0.92, 0.58), (cx + wt, top))
    pot = union(poly(left + right), ell(cx, bot, wb, 0.032))
    cv.shape(pot, hgrad('#f0a06a', '#7a3018', cx - wt * 0.55, cx + wt), bevel=0.08, gloss=0.3, shadow=0.35, outline=0.7)
    cv.shape(union(rect(cx - wb * 1.05, bot - 0.01, cx + wb * 1.05, bot + 0.035), ell(cx, bot + 0.035, wb * 1.05, 0.02)), '#9a4424', bevel=0.012,
             gloss=0.3, shadow=0.2, outline=0.6)
    # a painted band under the lip
    bandm = pot * np.clip(1 - np.abs(YN - (top + 0.065 + 0.03 * ((XN - cx) / wt) ** 2)) / 0.022, 0, 1)
    cv.over('#4a1a0a', np.clip(bandm * 2, 0, 1) * 0.75)
    # thick lip and a glimpse of water inside
    lip = ell(cx, top, wt + 0.022, 0.05)
    cv.shape(lip, '#e08a58', bevel=0.02, gloss=0.35, shadow=0.15, outline=0.6)
    inner = ell(cx, top + 0.006, wt - 0.012, 0.03)
    cv.over('#4a1c0c', inner)
    cv.over('#3f86c8', inner * vmask(top + 0.0, top + 0.03) * 0.95)
    # the scale of hours scratched down the flank: a long rule with notches, alternately long and short
    sx = cx - 0.03
    segs = [[(sx, 0.33), (sx, 0.74)]]
    for i, y in enumerate(np.linspace(0.35, 0.72, 9)):
        segs.append([(sx, y), (sx + (0.11 if i % 2 == 0 else 0.06), y + 0.008)])
    lm = lines(segs, mw(0.017, 0.006))
    cv.mul(lm * pot, 0.6)
    cv.add('#ffe0c0', shift(lm, mw(0.008, 0.003), mw(0.009, 0.003)) * (1 - lm) * pot * 0.45)
    # the small hole near the base and the silver stream into a bowl
    hx, hy = cx + wb * 0.75, bot - 0.075
    cv.shape(ell(hx, hy, 0.022), '#2a0e06', bevel=0.004, depth=-1, shadow=0, outline=0.4)
    bx, by = 0.785, 0.865
    cv.shape(union(ell(bx, by, 0.115, 0.055) * vmask(by - 0.001, by + 0.001), ell(bx, by, 0.115, 0.024)), '#b85a32', bevel=0.02,
             gloss=0.3, shadow=0.35, outline=0.6)
    cv.over('#2a6aa8', ell(bx, by, 0.095, 0.017))
    cv.add('#bfe2ff', ring(bx - 0.005, by + 0.002, 0.04, 0.008, 0.008) * 0.6)
    pts = [(hx + (bx - 0.02 - hx) * t, hy + (by - 0.01 - hy) * t * t) for t in np.linspace(0, 1, 20)]
    st = line(pts, mw(0.03, 0.01))
    cv.glow(st, '#9fd4ff', 0.025, 0.7)
    cv.shape(st, hgrad('#ffffff', '#a8d8ff', hx, bx), bevel=0.01, gloss=0.7, shadow=0.2, outline=0.5, ow=mw(0.01, 0.004))
    cv.add('#ffffff', ells([(bx - 0.06, by - 0.03, 0.009, 0.009), (bx + 0.0, by - 0.045, 0.008, 0.008), (bx + 0.03, by - 0.03, 0.007, 0.007)]) * 0.9)
    return fin(cv, 'azure')


# ============================================================== 2. TECH: Pendulum Clock
def hz_tech_pendulum_clock():
    cv = Canvas(71102)
    cv.fill(rgrad(0.56, 0.48, 0.85, '#2e50a0', '#0a1636'))
    cv.img = np.clip(cv.img * (0.92 + 0.16 * noise(cv.rng, 6, 3))[..., None], 0, 1)
    px, py, L, th, br = 0.34, 0.15, 0.52, 30.0, 0.15

    def at(t, rr):
        return (px + rr * math.sin(math.radians(t)), py + rr * math.cos(math.radians(t)))
    bx, by = at(th, L)
    # ghost bobs and arcs of motion behind the swing
    for t, a in ((-6.0, 0.10), (10.0, 0.16)):
        gx, gy = at(t, L)
        cv.over('#e8c860', ell(gx, gy, br * 0.92) * a)
    arcs = Z()
    for rr in (L + br * 0.62, L + br * 0.3):
        arcs = union(arcs, arc(px, py, rr, rr, 90 - (-14), 90 - (th - 8), mw(0.016, 0.006)))
    fade = np.clip((XN - (px - 0.05)) / 0.3, 0, 1)
    cv.add('#f4dc90', arcs * fade * 0.75)
    # the suspension bracket
    cv.shape(rrect(0.16, 0.085, 0.56, 0.135, 0.015), '#c09040', bevel=0.02, gloss=0.5, shadow=0.35, outline=0.6)
    # the rod
    rod = line([(px, py), (bx, by)], 0.03)
    cv.shape(rod, '#d8b060', bevel=0.012, gloss=0.6, shadow=0.35, outline=0.6)
    cv.shape(ell(px, py, 0.034), '#f0d070', bevel=0.014, gloss=0.6, shadow=0.2, outline=0.6)
    cv.over('#5a3a10', ell(px, py, 0.01))
    # the great golden bob, lens-shaped, with its rating nut below
    nx, ny = at(th, L + br + 0.025)
    cv.shape(line([at(th, L + br * 0.8), (nx, ny)], 0.022), '#c8a048', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.55)
    cv.shape(ell(nx, ny, 0.026), '#e8c060', bevel=0.01, gloss=0.6, shadow=0.2, outline=0.55)
    bob = ell(bx, by, br)
    cv.shape(bob, rgrad(bx - 0.05, by - 0.06, 0.22, '#fff2a8', '#a87010'), bevel=0.07, gloss=0.75, shadow=0.45, outline=0.7)
    cv.add('#ffffff', ell(bx - 0.05, by - 0.055, 0.035, 0.022, soft=2.0) * 0.8)
    cv.over('#8a5a10', ring(bx, by, br * 0.62, br * 0.62, 0.008) * 0.35)
    return fin(cv, 'azure')


# ============================================================== 3. TECH: Marine Chronometer
def hz_tech_marine_chronometer():
    cv = Canvas(71103)
    K.parchment(cv, '#dcc898')
    mah = '#7a2e1a'
    brass = '#e2b24a'
    cv.mul(blur(rect(0.16, 0.36, 0.90, 0.91), 0.025), 0.45)
    # the open lid, leaning back
    lid = poly([(0.22, 0.10), (0.78, 0.10), (0.83, 0.31), (0.17, 0.31)])
    cv.shape(lid, woodgrain(cv.rng, '#8a3a22', 80, 90, lo=0.78, hi=0.3), bevel=0.02, gloss=0.25, shadow=0.3, outline=0.65)
    cv.shape(poly([(0.27, 0.13), (0.73, 0.13), (0.77, 0.285), (0.23, 0.285)]), woodgrain(cv.rng, '#a0482a', 80, 90, lo=0.8, hi=0.3),
             bevel=0.012, depth=-1, gloss=0.1, shadow=0, outline=0.4)
    # the box: top face and front face
    topf = poly([(0.17, 0.31), (0.83, 0.31), (0.89, 0.70), (0.11, 0.70)])
    front = rect(0.11, 0.70, 0.89, 0.87)
    cv.shape(front, woodgrain(cv.rng, darken(mah, 0.15), 70, 90), bevel=0.02, gloss=0.25, shadow=0.35, outline=0.7)
    cv.shape(topf, woodgrain(cv.rng, mah, 60, 0), bevel=0.02, gloss=0.35, shadow=0, outline=0.7)
    # brass corner plates and the escutcheon
    corners = Z()
    for (x, y, sx, sy) in ((0.17, 0.31, 1, 1), (0.83, 0.31, -1, 1), (0.11, 0.70, 1, -1), (0.89, 0.70, -1, -1)):
        corners = union(corners, poly([(x, y), (x + sx * 0.085, y), (x + sx * 0.03, y + sy * 0.03), (x, y + sy * 0.085)]))
    for (x, sx) in ((0.11, 1), (0.89, -1)):
        corners = union(corners, rect(min(x, x + sx * 0.06), 0.70, max(x, x + sx * 0.06), 0.87))
    cv.shape(corners, brass, bevel=0.012, gloss=0.6, shadow=0, outline=0.5, ow=mw(0.008, 0.004))
    cv.shape(rrect(0.46, 0.75, 0.54, 0.83, 0.01), brass, bevel=0.01, gloss=0.6, shadow=0, outline=0.5)
    cv.over('#2a1408', union(ell(0.5, 0.778, 0.011), rect(0.495, 0.778, 0.505, 0.805)))
    # gimbal ring and the bowl with the dial
    cx, cy, r, ry = 0.5, 0.505, 0.255, 0.17
    cv.shape(ring(cx, cy, r + 0.02, ry + 0.016, 0.022), brass, bevel=0.008, gloss=0.6, shadow=0.3, outline=0.5)
    for sx in (-1, 1):
        cv.shape(ell(cx + sx * (r + 0.024), cy, 0.02), brass, bevel=0.008, gloss=0.6, shadow=0.2, outline=0.55)
    dial(cv, cx, cy, r * 0.92, face='#fbfaf4', bezel='#d8a840', bw=0.15, ticks=12, minor=60, tick='#121214', tw=0.06,
         hands=((310, 0.52, 0.10), (60, 0.80, 0.075)), handc='#1e3e9a', ry=ry * 0.92, sh=0.3, glass=0.35, pin='#1e3e9a')
    # the small seconds dial at six o'clock
    sx_, sy_ = cx, cy + ry * 0.92 * 0.45
    cv.over('#222226', ring(sx_, sy_, 0.05, 0.034, mw(0.008, 0.003)) * 0.8)
    cv.over('#1e3e9a', line([(sx_, sy_), (sx_ + 0.03, sy_ - 0.016)], mw(0.008, 0.003)))
    return fin(cv, 'azure')


# ============================================================== 4. TECH: Standard Time
def hz_tech_standard_time():
    cv = Canvas(71104)
    cv.fill(rgrad(0.45, 0.45, 0.85, '#9cb0c4', '#34465a'))
    cv.img = np.clip(cv.img * (0.94 + 0.12 * noise(cv.rng, 6, 3))[..., None], 0, 1)
    cx, cy, r = 0.47, 0.585, 0.315
    # the short iron bracket it hangs from, reaching out from a wall at the right
    iron = '#2a2c30'
    br = union(rect(cx - 0.02, 0.105, 0.95, 0.145), rect(cx - 0.018, 0.12, cx + 0.018, cy - r + 0.02),
               line(bez((0.93, 0.30), (0.90, 0.15), (0.70, 0.145)), mw(0.024, 0.009)),
               arc(0.78, 0.205, 0.04, 0.04, 200, 520, mw(0.02, 0.008)))
    cv.shape(br, iron, bevel=0.012, gloss=0.4, shadow=0.35, outline=0.6)
    cv.shape(rect(0.9, 0.06, 0.97, 0.34), '#4a4e56', bevel=0.012, gloss=0.3, shadow=0.3, outline=0.6)
    cv.shape(ell(cx, cy - r + 0.005, 0.03, 0.02), iron, bevel=0.01, gloss=0.4, shadow=0, outline=0.5)
    dial(cv, cx, cy, r, face='#ffffff', bezel='#18181a', bw=0.13, ticks=12, minor=60, tick='#0e0e10', tw=0.085,
         hands=((0, 0.60, 0.13), (0, 0.88, 0.10)), handc='#0e0e10', sec=(150, '#e02a20'), sh=0.4, glass=0.3, pin='#0e0e10',
         face_dark=0.08, tl=(0.68, 0.93))
    return fin(cv, 'azure')


# ============================================================== 5. TECH: Atomic Timekeeping
def hz_tech_atomic_timekeeping():
    cv = Canvas(71105)
    cv.fill(rgrad(0.5, 0.5, 0.8, '#16305a', '#040a1a'))
    cx, cy, r = 0.5, 0.5, 0.385
    cyan = '#4ae8ff'
    # the clock: a glowing ring with tick marks
    rm = ring(cx, cy, r, r, mw(0.03, 0.012))
    cv.glow(rm, cyan, 0.03, 0.8)
    cv.shape(rm, '#a8f4ff', bevel=0.01, gloss=0.5, shadow=0, outline=0.4)
    segs = [(cpt(cx, cy, r * 0.90, 30 * i), cpt(cx, cy, r * (0.76 if i % 3 == 0 else 0.81), 30 * i)) for i in range(12)]
    tk = lines(segs, mw(0.022, 0.008))
    cv.glow(tk, cyan, 0.015, 0.6)
    cv.over('#c8faff', tk)
    # sweep of the single hand
    ha = 52.0
    ang = (np.degrees(np.arctan2(XN - cx, -(YN - cy))) + 360) % 360
    rel = (ha - ang) % 360
    dd = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2)
    sweep = np.clip(1 - rel / 70.0, 0, 1) ** 1.5 * (dd < r * 0.86)
    cv.add('#2ab8e8', sweep * 0.45)
    # the atom: three orbits round an orange nucleus
    orb = Z()
    for a in (0, 60, 120):
        o = np.clip(ellp(cx, cy, 0.27, 0.095, a, n=80) - ellp(cx, cy, 0.27 - mw(0.018, 0.007), 0.095 - mw(0.018, 0.007), a, n=80), 0, 1)
        orb = union(orb, o)
    cv.glow(orb, cyan, 0.02, 0.6)
    cv.over('#8ef0ff', orb)
    for (a, t) in ((0, 0.3), (60, 2.2), (120, 4.1)):
        ex, ey = 0.27 * math.cos(t), 0.095 * math.sin(t)
        aa = math.radians(a)
        px, py = cx + ex * math.cos(aa) - ey * math.sin(aa), cy + ex * math.sin(aa) + ey * math.cos(aa)
        glowdot(cv, px, py, mw(0.022, 0.01), '#bff8ff', g=2.0, strength=0.9)
    nuc = ells([(cx - 0.025, cy - 0.015, 0.04, 0.04), (cx + 0.028, cy - 0.01, 0.038, 0.038), (cx, cy + 0.027, 0.04, 0.04)])
    cv.glow(nuc, '#ff8a20', 0.06, 1.0)
    cv.shape(nuc, rgrad(cx - 0.02, cy - 0.03, 0.08, '#ffd890', '#e05a10'), bevel=0.02, gloss=0.6, shadow=0, outline=0.5)
    # the sweeping hand
    hm = hand_m(cx, cy, r, ha, 0.86, 0.07, tail=0.12, tip=0.3)
    cv.glow(hm, '#ffffff', 0.015, 0.5)
    cv.shape(hm, '#f2fcff', bevel=0.008, gloss=0.5, shadow=0.3, outline=0.5)
    cv.shape(ell(cx, cy, 0.018), '#ffffff', bevel=0.006, gloss=0.6, shadow=0, outline=0.5)
    return fin(cv, 'azure')


# ============================================================== 6. Water Master's Clock
def hz_water_masters_clock():
    cv = Canvas(71106)
    # a mud-brick room with an arched niche, light from the upper left
    cv.fill(vgrad('#d6aa78', '#9a6e46', 0.0, 0.74))
    cv.img = np.clip(cv.img * (0.9 + 0.2 * noise(cv.rng, 10, 4))[..., None], 0, 1)
    niche = union(rect(0.20, 0.28, 0.80, 0.74), ell(0.5, 0.28, 0.30, 0.2))
    cv.shape(niche, vgrad('#5a3a22', '#86603a', 0.08, 0.74), bevel=0.03, depth=-1, gloss=0, shadow=0, outline=0.45)
    cv.over(vgrad('#8a6a48', '#5a4028', 0.74, 1.0), band(0.74, 1.1))
    cv.add('#fff0c8', poly([(0.0, 0.0), (0.3, 0.0), (0.75, 0.95), (0.35, 0.95)], soft=12) * 0.12)
    # the big dark clay pot
    cx, my, rx = 0.44, 0.46, 0.27
    cv.mul(blur(ell(cx + 0.06, 0.88, 0.3, 0.05), 0.02), 0.5)
    potm = union(ell(cx, 0.65, 0.31, 0.235), ell(cx, my + 0.03, rx + 0.01, 0.08))
    cv.shape(potm, hgrad('#7e5436', '#36200f', cx - 0.25, cx + 0.31), bevel=0.08, gloss=0.25, shadow=0.4, outline=0.7)
    cv.over('#2a1608', ring(cx, 0.64, 0.29, 0.06, mw(0.012, 0.005)) * vmask(0.62, 0.66) * 0.5)
    lip = ell(cx, my, rx + 0.025, 0.078)
    cv.shape(lip, '#8e6040', bevel=0.022, gloss=0.35, shadow=0, outline=0.6)
    water = ell(cx, my + 0.006, rx - 0.012, 0.056)
    cv.shape(water, rgrad(cx - 0.1, my - 0.02, 0.32, '#6ab4ea', '#1a5294'), bevel=0.012, depth=-1, gloss=0, shadow=0, outline=0.45)
    # the small copper bowl floating in it, with ripples
    bx, by, rr = cx + 0.035, my + 0.004, 0.125
    cv.add('#d8f0ff', ring(bx, by + 0.008, rr * 1.3, 0.05, mw(0.009, 0.003)) * water * 0.6)
    cv.shape(ell(bx, by + 0.014, rr, 0.04), '#c0602a', bevel=0.014, gloss=0.6, shadow=0.25, outline=0.6)
    cv.shape(ell(bx, by, rr, 0.033), '#ffb070', bevel=0.01, gloss=0.7, shadow=0, outline=0.55)
    cv.over(vgrad('#5a2408', '#a85020', by - 0.02, by + 0.025), ell(bx, by + 0.003, rr * 0.82, 0.024))
    cv.add('#ffe0b0', ell(bx - rr * 0.5, by - 0.012, rr * 0.25, 0.006, soft=1.2) * 0.7)
    # the little jar of pebbles beside it
    jx, jb = 0.80, 0.90
    jar = union(ell(jx, jb - 0.075, 0.075, 0.075), rect(jx - 0.045, jb - 0.17, jx + 0.045, jb - 0.11))
    cv.shape(jar, hgrad('#d09a62', '#7a4a26', jx - 0.07, jx + 0.08), bevel=0.025, gloss=0.3, shadow=0.4, outline=0.65)
    cv.shape(ell(jx, jb - 0.17, 0.055, 0.018), '#b07a48', bevel=0.008, gloss=0.3, shadow=0, outline=0.5)
    peb = ells([(jx - 0.025, jb - 0.18, 0.02, 0.014), (jx + 0.012, jb - 0.186, 0.022, 0.015), (jx + 0.03, jb - 0.172, 0.016, 0.012),
                (jx - 0.004, jb - 0.2, 0.018, 0.013)])
    cv.shape(peb, '#d8d2c8', bevel=0.008, gloss=0.4, shadow=0.1, outline=0.55, ow=mw(0.008, 0.004))
    peb2 = ells([(0.69, 0.925, 0.018, 0.012), (0.735, 0.935, 0.015, 0.011)])
    cv.shape(peb2, '#c8c0b2', bevel=0.007, gloss=0.4, shadow=0.3, outline=0.55, ow=mw(0.008, 0.004))
    return fin(cv, 'bronze')


# ============================================================== 7. Clockmaker's Workshop
def hz_clockmakers_workshop():
    cv = Canvas(71107)
    cv.fill(woodgrain(cv.rng, '#6a3e22', 46, 70, lo=0.7, hi=0.4))
    cv.mul(lines([((x, -0.1), (x + 0.4, 1.1)) for x in (-0.25, 0.12, 0.49, 0.86)], mw(0.01, 0.004)), 0.45)
    cv.add('#ffd89a', rmask(0.12, 0.08, 1.0) * 0.32)
    # the open movement: round brass back plate with pillars, wheels on top
    px, py, pr = 0.46, 0.45, 0.33
    cv.shape(ell(px, py, pr), rgrad(0.36, 0.34, 0.5, '#e8c26a', '#8a5e1e'), bevel=0.03, gloss=0.4, shadow=0.5, outline=0.65)
    cv.over('#6a4614', ring(px, py, pr * 0.9, pr * 0.9, mw(0.008, 0.003)) * 0.5)
    for a in (40, 140, 220, 320):
        x, y = px + pr * 0.8 * math.cos(math.radians(a)), py + pr * 0.8 * math.sin(math.radians(a))
        cv.shape(ell(x, y, 0.028), '#c8a050', bevel=0.012, gloss=0.6, shadow=0.25, outline=0.55)
        cv.over('#4a3010', ell(x, y, 0.008))
    g1 = gear_m(0.42, 0.50, 0.205, 32, depth=0.11, spokes=4)
    cv.shape(g1, '#f6d070', bevel=0.016, gloss=0.65, shadow=0.4, outline=0.6)
    g2 = gear_m(0.665, 0.305, 0.112, 18, depth=0.16, spokes=4, rot0=0.1)
    cv.shape(g2, '#f0c860', bevel=0.012, gloss=0.65, shadow=0.4, outline=0.6)
    g3 = gear_m(0.29, 0.255, 0.085, 15, depth=0.3, spokes=3, pointed=True)
    cv.shape(g3, '#e8b850', bevel=0.01, gloss=0.6, shadow=0.35, outline=0.6)
    for (x, y, r) in ((0.42, 0.50, 0.04), (0.665, 0.305, 0.03), (0.29, 0.255, 0.025)):
        cv.shape(ell(x, y, r), '#d0a848', bevel=0.01, gloss=0.6, shadow=0.15, outline=0.5)
        cv.shape(ell(x, y, r * 0.42), '#c8202a', bevel=0.006, gloss=0.8, shadow=0, outline=0.4)
    # tweezers lying across the lower right
    tw = union(line([(0.94, 0.95), (0.60, 0.67)], mw(0.028, 0.012)), line([(0.94, 0.95), (0.585, 0.70)], mw(0.028, 0.012)))
    cv.shape(tw, hgrad('#e6eaee', '#7a828c', 0.58, 0.94), bevel=0.008, gloss=0.7, shadow=0.45, outline=0.65)
    # the jeweller's loupe at the lower left
    lx, ly, lr = 0.215, 0.755, 0.10
    cone = union(poly([(lx - lr, ly), (lx + lr, ly), (lx + lr * 0.68, ly + 0.11), (lx - lr * 0.68, ly + 0.11)]), ell(lx, ly + 0.11, lr * 0.68, 0.03))
    cv.shape(cone, hgrad('#4a4a52', '#08080a', lx - lr, lx + lr), bevel=0.03, gloss=0.5, shadow=0.5, outline=0.7)
    cv.shape(ell(lx, ly, lr, 0.05), '#1a1a1e', bevel=0.01, gloss=0.5, shadow=0, outline=0.65)
    lens = ell(lx, ly, lr * 0.8, 0.038)
    cv.shape(lens, rgrad(lx - 0.03, ly - 0.012, 0.11, '#f2faff', '#5a86a8'), bevel=0.012, gloss=0.9, shadow=0, outline=0.5)
    cv.add('#ffffff', ell(lx - 0.035, ly - 0.01, 0.022, 0.009, soft=1.5) * 0.9)
    return fin(cv, 'bronze')


# ============================================================== 8. Strasbourg Astronomical Clock (World Wonder)
def cockerel(cv, x, y, s, wings=False, col='#f2c444', d=1):
    """A gilded cockerel standing at (x, y) (its feet), crowing, facing d."""
    f = lambda u: x + d * u * s
    gy = lambda v: y - v * s
    ow = mw(0.008, 0.004)
    if wings:
        for (a0, sc) in ((0.0, 1.0), (0.05, 0.85)):
            wm = spoly([(f(-0.15 + a0), gy(0.5)), (f(-0.35 + a0), gy(0.95 * sc + 0.1)), (f(-0.1 + a0), gy(1.25 * sc)), (f(0.08 + a0), gy(0.7)),
                        (f(0.05 + a0), gy(0.5))], 5)
            cv.shape(wm, darken(col, 0.1 + a0 * 2), bevel=s * 0.05, gloss=0.5, shadow=0.2, outline=0.55, ow=ow)
    tail = union(*[sline([(f(-0.18), gy(0.48)), (f(-0.38 - 0.04 * k), gy(0.68 + 0.1 * k)), (f(-0.46 - 0.02 * k), gy(0.42 + 0.12 * k)), (f(-0.36), gy(0.28 + 0.1 * k))],
                         s * 0.07) for k in range(3)])
    cv.shape(tail, darken(col, 0.12), bevel=s * 0.03, gloss=0.5, shadow=0.25, outline=0.55, ow=ow)
    legs = lines([((f(-0.04), gy(0.3)), (f(-0.06), gy(0.0))), ((f(0.06), gy(0.3)), (f(0.08), gy(0.0)))], max(s * 0.05, mw(0.012, 0.003)))
    cv.shape(legs, darken(col, 0.2), bevel=0, shadow=0.2, outline=0.5, ow=ow)
    bm = union(ellp(f(0.0), gy(0.42), s * 0.26, s * 0.17, -18 * d), poly([(f(0.0), gy(0.55)), (f(0.18), gy(0.88)), (f(0.27), gy(0.84)), (f(0.22), gy(0.42))]),
               ell(f(0.21), gy(0.9), s * 0.085))
    cv.shape(bm, col, bevel=s * 0.08, gloss=0.65, shadow=0.3, outline=0.6, ow=ow)
    # open beak raised to crow, red comb and wattle
    cv.shape(poly([(f(0.27), gy(0.94)), (f(0.42), gy(1.04)), (f(0.29), gy(0.9))]), '#e8a020', bevel=0, shadow=0, outline=0.5, ow=ow)
    cv.shape(poly([(f(0.28), gy(0.88)), (f(0.42), gy(0.86)), (f(0.27), gy(0.85))]), '#e8a020', bevel=0, shadow=0, outline=0.5, ow=ow)
    cv.shape(ells([(f(0.15), gy(1.0), s * 0.045, s * 0.05), (f(0.21), gy(1.03), s * 0.05, s * 0.055), (f(0.27), gy(1.0), s * 0.04, s * 0.045)]),
             '#d8282a', bevel=s * 0.02, gloss=0.5, shadow=0, outline=0.5, ow=ow)
    cv.shape(ell(f(0.27), gy(0.8), s * 0.03, s * 0.05), '#d8282a', bevel=s * 0.01, gloss=0.4, shadow=0, outline=0.45, ow=ow)
    if wings is False:
        cv.shape(ellp(f(-0.02), gy(0.44), s * 0.16, s * 0.08, -12 * d), darken(col, 0.12), bevel=s * 0.04, gloss=0.5, shadow=0, outline=0.45, ow=ow)


def _stras_clock(cv, cx, base, s, wings=False):
    """The astronomical clock of Strasbourg cathedral: central painted case with the calendar ring, the
    astronomical dial, the automata galleries and the apostles' niche under a crowned spire; the slender
    cockerel tower on the left and the stair tower on the right; the celestial globe in front."""
    def P(u, v):
        return (cx + u * s, base - v * s)

    def R(u0, v0, u1, v1):
        return rect(cx + u0 * s, base - v1 * s, cx + u1 * s, base - v0 * s)
    stone, red, gold, blue = '#bdb0a2', '#a82a2a', '#ecbc42', '#1e3a8a'
    ow = mw(0.01, 0.004)
    bw = mw(0.012, 0.0045)

    def panel(m, col, frame=gold, depth=1.0):
        cv.shape(m, col, bevel=s * 0.01, depth=depth, gloss=0.3, shadow=0, outline=0.5, ow=ow)
        cv.over(frame, np.clip(m - np.clip(ndi.grey_erosion(m, size=(5, 5)) if ICON else ndi.grey_erosion(m, size=(7, 7)), 0, 1), 0, 1) * 0.9)
    # ---- the left (cockerel) tower
    lt = R(-0.335, 0.0, -0.215, 0.80)
    cv.shape(lt, hgrad(lighten(stone, 0.15), darken(stone, 0.3), cx - 0.335 * s, cx - 0.215 * s), bevel=s * 0.02, gloss=0.3, shadow=0.35, outline=0.65, ow=ow)
    for (v0, v1) in ((0.12, 0.34), (0.42, 0.62)):
        panel(R(-0.315, v0, -0.235, v1), red)
    cv.shape(R(-0.355, 0.78, -0.195, 0.83), stone, bevel=s * 0.01, gloss=0.3, shadow=0.2, outline=0.6, ow=ow)
    cv.shape(union(R(-0.30, 0.83, -0.25, 0.86), ellp(P(-0.275, 0.86)[0], P(-0.275, 0.86)[1], s * 0.045, s * 0.018)), gold, bevel=s * 0.008, gloss=0.6, shadow=0, outline=0.55, ow=ow)
    # ---- the right stair tower with its spiral of windows
    rt = R(0.20, 0.0, 0.31, 0.76)
    cv.shape(rt, hgrad(lighten(stone, 0.12), darken(stone, 0.35), cx + 0.2 * s, cx + 0.31 * s), bevel=s * 0.02, gloss=0.3, shadow=0.35, outline=0.65, ow=ow)
    sl = []
    for i in range(6):
        v = 0.08 + i * 0.11
        sl.append(((cx + 0.225 * s, base - v * s), (cx + 0.285 * s, base - (v + 0.05) * s)))
    cv.mul(lines(sl, max(s * 0.016, mw(0.012, 0.003))) * rt, 0.6)
    cv.shape(poly([P(0.19, 0.76), P(0.32, 0.76), P(0.255, 0.92)]), red, bevel=s * 0.015, gloss=0.4, shadow=0.2, outline=0.6, ow=ow)
    cv.shape(ell(*P(0.255, 0.93), s * 0.016), gold, bevel=s * 0.006, gloss=0.6, shadow=0, outline=0.5, ow=ow)
    # ---- the central case
    cv.shape(R(-0.22, 0.0, 0.22, 0.06), stone, bevel=s * 0.012, gloss=0.3, shadow=0.35, outline=0.65, ow=ow)
    lower = R(-0.19, 0.06, 0.19, 0.385)
    cv.shape(lower, vgrad('#b8302c', '#6a1414', base - 0.385 * s, base - 0.06 * s), bevel=s * 0.015, gloss=0.3, shadow=0.35, outline=0.65, ow=ow)
    cv.over(gold, np.clip(lower - ndi.grey_erosion(lower, size=(7, 7)), 0, 1) * 0.9)
    # the great calendar ring
    rx, ry_ = P(0.0, 0.222)
    cr_ = 0.158 * s
    cv.shape(ell(rx, ry_, cr_ * 0.80), rgrad(rx - cr_ * 0.2, ry_ - cr_ * 0.3, cr_, '#3a5ab8', '#122a6a'), bevel=s * 0.01, depth=-1, gloss=0, shadow=0, outline=0.5, ow=ow)
    cring = ring(rx, ry_, cr_ * 0.9, cr_ * 0.9, cr_ * 0.2)
    cv.shape(cring, '#f2c850', bevel=s * 0.012, gloss=0.6, shadow=0.3, outline=0.6, ow=ow)
    nt = 24 if ICON else 60
    cv.over('#7a4a10', lines([(cpt(rx, ry_, cr_ * 0.98, 360.0 * i / nt), cpt(rx, ry_, cr_ * 0.84, 360.0 * i / nt)) for i in range(nt)], mw(0.006, 0.0018)) * cring * 0.7)
    cv.shape(ell(rx, ry_, cr_ * 0.2), gold, bevel=s * 0.008, gloss=0.6, shadow=0, outline=0.5, ow=ow)
    cv.shape(poly([(rx, ry_ - cr_ * 0.75), (rx + cr_ * 0.06, ry_ - cr_ * 0.15), (rx - cr_ * 0.06, ry_ - cr_ * 0.15)]), gold, bevel=0, shadow=0, outline=0.4, ow=ow)
    # middle storey: the astronomical dial between painted panels
    mid = R(-0.175, 0.385, 0.175, 0.60)
    cv.shape(mid, vgrad(lighten(stone, 0.1), darken(stone, 0.2), base - 0.6 * s, base - 0.385 * s), bevel=s * 0.012, gloss=0.3, shadow=0.3, outline=0.65, ow=ow)
    for u in (-0.16, 0.085):
        panel(R(u, 0.41, u + 0.075, 0.575), blue)
    dx, dy = P(0.0, 0.492)
    dial(cv, dx, dy, 0.083 * s, face='#2a4aa8', bezel=gold, bw=0.2, ticks=12, minor=0, tick='#f2d060', tw=0.08,
         hands=((40, 0.75, 0.12),), handc=gold, sh=0.25, glass=0.2, pin=gold, face_dark=0.3)
    cv.shape(ell(*cpt(dx, dy, 0.083 * s * 0.55, 40), 0.016 * s), '#ffd860', bevel=0.004, gloss=0.6, shadow=0, outline=0.4, ow=ow)
    # automata gallery and the apostles' niche
    gal = R(-0.155, 0.60, 0.155, 0.705)
    cv.shape(gal, red, bevel=s * 0.01, gloss=0.3, shadow=0.25, outline=0.65, ow=ow)
    cv.shape(R(-0.12, 0.615, 0.12, 0.69), '#1a1626', bevel=s * 0.006, depth=-1, gloss=0, shadow=0, outline=0.4, ow=ow)
    nich = union(R(-0.135, 0.705, 0.135, 0.79), ell(*P(0.0, 0.79), 0.135 * s, 0.06 * s))
    cv.shape(nich, stone, bevel=s * 0.012, gloss=0.3, shadow=0.25, outline=0.65, ow=ow)
    inner = union(R(-0.1, 0.715, 0.1, 0.79), ell(*P(0.0, 0.79), 0.1 * s, 0.045 * s))
    cv.shape(inner, '#22305a', bevel=s * 0.006, depth=-1, gloss=0, shadow=0, outline=0.4, ow=ow)
    if ICON:
        cv.over('#f6efe0', union(ell(*P(0.0, 0.78), 0.016 * s, 0.022 * s), rect(*P(-0.02, 0.765), *P(0.02, 0.72))))
        cv.over(gold, union(ell(*P(-0.065, 0.74), 0.01 * s, 0.013 * s), ell(*P(0.065, 0.74), 0.01 * s, 0.013 * s)) * 0.9)
        cv.over(gold, union(*[ell(*P(u, 0.65), 0.012 * s, 0.016 * s) for u in (-0.06, 0.0, 0.06)]) * 0.85)
    else:
        # Christ in the centre, apostles passing before him; the four ages of man below
        def mini(u, v, h, col, headc='#f0d0b0'):
            x, y = P(u, v)
            m = union(poly([(x - h * 0.16, y), (x + h * 0.16, y), (x + h * 0.1, y - h * 0.62), (x - h * 0.1, y - h * 0.62)]), ell(x, y - h * 0.74, h * 0.11))
            cv.shape(m, col, bevel=h * 0.06, gloss=0.4, shadow=0.15, outline=0.5, ow=0.003)
            cv.shape(ell(x, y - h * 0.74, h * 0.11), headc, bevel=h * 0.04, gloss=0.3, shadow=0, outline=0.4, ow=0.003)
        mini(0.0, 0.718, 0.075 * s, '#f6f0e6')
        cv.glow(ell(*P(0.0, 0.775), 0.012 * s), '#ffe080', 0.02, 0.6)
        for (u, c) in ((-0.075, '#c84a3a'), (-0.045, '#3a6ac8'), (0.05, '#4a9a5a'), (0.08, '#c8a03a')):
            mini(u, 0.718, 0.058 * s, c)
        for (u, c) in ((-0.09, '#e0d0b0'), (-0.03, '#c87a3a'), (0.03, '#6a7ab8'), (0.09, '#8a8a8a')):
            mini(u, 0.62, 0.06 * s, c)
    # crowned spire with gilded pinnacles
    sp = poly([P(-0.15, 0.835), P(0.15, 0.835), P(0.085, 0.93), P(0.03, 0.99), P(0.0, 1.03), P(-0.03, 0.99), P(-0.085, 0.93)])
    cv.shape(sp, vgrad('#c03a30', '#7a1a18', base - 1.03 * s, base - 0.835 * s), bevel=s * 0.02, gloss=0.4, shadow=0.25, outline=0.65, ow=ow)
    cv.shape(R(-0.165, 0.79, 0.165, 0.84), gold, bevel=s * 0.008, gloss=0.6, shadow=0.15, outline=0.6, ow=ow)
    pins = Z()
    for u in (-0.15, 0.15, -0.2, 0.2):
        v0 = 0.84 if abs(u) < 0.18 else 0.385
        pins = union(pins, poly([P(u - 0.014, v0), P(u + 0.014, v0), P(u, v0 + 0.07)]))
    cv.shape(pins, gold, bevel=0.003, gloss=0.6, shadow=0.15, outline=0.55, ow=ow)
    cv.shape(ell(*P(0.0, 1.04), 0.018 * s), gold, bevel=0.005, gloss=0.6, shadow=0, outline=0.5, ow=ow)
    # the celestial globe in front, on its stand
    gx, gy = P(-0.215, 0.13)
    gr = 0.075 * s
    cv.shape(union(poly([P(-0.25, 0.0), P(-0.18, 0.0), P(-0.205, 0.06), P(-0.225, 0.06)]), R(-0.222, 0.05, -0.208, 0.07)), '#5a3a20', bevel=s * 0.008, gloss=0.3, shadow=0.3, outline=0.6, ow=ow)
    cv.shape(ell(gx, gy, gr), rgrad(gx - gr * 0.35, gy - gr * 0.4, gr * 1.4, '#4a72d8', '#0e1e5a'), bevel=gr * 0.5, gloss=0.6, shadow=0.35, outline=0.6, ow=ow)
    cv.shape(ring(gx, gy, gr * 1.12, gr * 0.35, max(s * 0.012, mw(0.012, 0.003))), gold, bevel=0, gloss=0.5, shadow=0, outline=0.4, ow=ow)
    st = []
    for i in range(7 if ICON else 14):
        a, rr = cv.rng.random() * 6.283, gr * 0.75 * math.sqrt(cv.rng.random())
        st.append((gx + rr * math.cos(a), gy + rr * math.sin(a), max(gr * 0.07, mw(0.008, 0.0018)), max(gr * 0.07, mw(0.008, 0.0018))))
    cv.add('#ffe080', ells(st) * ell(gx, gy, gr) * 0.9)
    # the cockerel
    cockerel(cv, *P(-0.275, 0.875), 0.105 * s, wings=wings)


def _transept_bg(cv):
    """The Gothic south transept: pink sandstone, ribbed vault, stained glass, shafts of coloured light."""
    rng = cv.rng
    cv.fill(vgrad('#5a3a44', '#2a1c26', 0.0, 0.9))
    cv.img = np.clip(cv.img * (0.88 + 0.24 * noise(rng, 8, 4))[..., None], 0, 1)
    # vault ribs
    rib = Z()
    for x0 in np.arange(XMIN - 0.3, XMAX + 0.3, 0.42):
        rib = union(rib, arc(x0 + 0.21, 0.30, 0.21, 0.30, 180, 360, 0.012))
    cv.shape(rib * vmask(0.0, 0.02), '#b48a80', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.4, ow=0.004)
    # lancet windows high up on both sides
    for x in (XMIN + 0.12, 0.07, 0.93, XMAX - 0.12):
        if not WIDE and (x < 0.0 or x > 1.0):
            continue
        w, y0, y1 = 0.065, 0.10, 0.52
        m = union(rect(x - w, y0 + 0.06, x + w, y1), ell(x, y0 + 0.06, w, 0.06) * vmask(y0 + 0.06, y0 + 0.059))
        m = union(m, poly([(x - w, y0 + 0.07), (x, y0 - 0.02), (x + w, y0 + 0.07)]))
        cv.shape(np.clip(blur(m, 0.004) * 1.4, 0, 1) - m * 0.0, '#8a6a64', bevel=0.01, gloss=0.2, shadow=0.0, outline=0.3, ow=0.004)
        stained(cv, m, rng, cell=0.026, glow=0.5)
        cv.over('#2a1c20', rect(x - 0.004, y0, x + 0.004, y1) * m)
        # a shaft of coloured light falling into the room
        sh = poly([(x - w, y1 - 0.15), (x + w, y0 + 0.1), (x + w + (0.5 - x) * 0.6 + 0.12, 1.0), (x - w + (0.5 - x) * 0.6, 1.0)], soft=14)
        cv.add('#ffd8e0' if x < 0.5 else '#d8e4ff', sh * 0.07)
    # clustered pillars of pink sandstone
    for x in ((-0.14, 1.14) if WIDE else (0.0, 1.0)):
        for (dx, w) in ((-0.045, 0.022), (0.045, 0.022), (0.0, 0.035)):
            m = rect(x + dx - w, -0.05, x + dx + w, 0.9)
            cv.shape(m, hgrad('#d8a090', '#7a4a48', x + dx - w, x + dx + w), bevel=0.016, gloss=0.25, shadow=0.35, outline=0.5, ow=0.005)
    # stone floor
    cv.over(vgrad('#6a5450', '#3a2c2c', 0.84, 1.0), band(0.86, 1.1))
    cv.mul(lines([((XMIN - 0.1, y), (XMAX + 0.1, y)) for y in (0.9, 0.95)] + [((x, 0.86), (0.5 + (x - 0.5) * 1.6, 1.0)) for x in np.arange(-0.3, 1.3, 0.12)], 0.003) * band(0.86, 1.1), 0.25)


def hz_strasbourg_astronomical_clock():
    cv = Canvas(71108)
    if ICON:
        cv.fill(vgrad('#4a2e3c', '#20141e', 0.0, 1.0))
        cv.img = np.clip(cv.img * (0.9 + 0.2 * noise(cv.rng, 8, 3))[..., None], 0, 1)
        m = union(rect(0.81, 0.14, 0.93, 0.6), ell(0.87, 0.14, 0.06, 0.07))
        stained(cv, m, cv.rng, cell=0.05, glow=0.6)
        cv.add('#ffe0e8', poly([(0.81, 0.3), (0.93, 0.2), (0.7, 1.0), (0.5, 1.0)], soft=8) * 0.08)
        cv.over(vgrad('#6a5450', '#3a2c2c', 0.88, 1.0), band(0.9, 1.1))
        _stras_clock(cv, 0.565, 0.935, 0.845)
        return fin(cv, 'gold', 'gold')
    _transept_bg(cv)
    cv.add('#ffd8a8', rmask(0.5, 0.45, 0.6) * 0.18)
    _stras_clock(cv, 0.5, 0.875, 0.81, wings=True)
    # townspeople and children looking up
    rng = cv.rng
    sk = ['#e8b894', '#d8a07a', '#c08058', '#f0c8a8', '#a86a48']
    crowd = [(-0.18, 1.04, 0.36, '#5a6a3a', '#3a2a1a', 'short'), (-0.04, 1.06, 0.34, '#7a3a5a', '#6a4a2a', 'bun'),
             (0.17, 1.07, 0.36, '#3a4a6a', '#2a1a10', 'short'), (0.30, 1.03, 0.33, '#8a6a3a', '#c8a060', 'long'),
             (0.70, 1.05, 0.35, '#4a5a7a', '#5a3a1a', 'short'), (0.83, 1.07, 0.36, '#6a2a2a', '#1a1410', 'bun'),
             (1.02, 1.04, 0.34, '#3a5a4a', '#8a6030', 'short'), (1.16, 1.06, 0.35, '#5a4a6a', '#3a2a1a', 'long')]
    for i, (x, b, s, c, h, hair) in enumerate(crowd):
        robe = None
        if hair in ('bun', 'long'):
            robe = [(x - s * 0.11, b - s * 0.42), (x + s * 0.11, b - s * 0.42), (x + s * 0.18, b - s * 0.08), (x - s * 0.18, b - s * 0.08)]
        from_behind(cv, x, b, s, c, h, skin=sk[i % 5], hair=hair, robe=robe, lean=0.3 if x < 0.5 else -0.3)
    # children: one pointing up at the cockerel, one on a parent's shoulders
    standing(cv, 0.08, 1.0, 0.22, 1, '#d8a03a', skin='#f0c8a8', legc='#3a4a6a',
             arms=([(0.05, 0.86), (0.045, 0.82)], [(0.115, 0.83), (0.15, 0.76)]),
             expr='delight', hair='tousled', hairc='#c8902a', look=(0.5, -1), tilt=-18)
    standing(cv, 0.58, 1.02, 0.24, -1, '#3a8a9a', skin='#d8a07a', legc='#5a3a2a',
             expr='wonder', hair='bun', hairc='#2a1a10', look=(-0.4, -1), tilt=16)
    from_behind(cv, 0.45, 1.07, 0.31, '#4a4a52', '#2a2018', skin='#e0b090')
    cx_, cb_ = 0.70, 0.80
    standing(cv, cx_, cb_, 0.2, -1, '#c84a3a', skin='#f0c8a8', legc='#2a3a5a', legs=([(cx_ - 0.03, cb_ - 0.02), (cx_ - 0.035, cb_ + 0.04)], [(cx_ + 0.04, cb_ - 0.02), (cx_ + 0.045, cb_ + 0.04)]),
             arms=([(cx_ + 0.03, cb_ - 0.10), (cx_ + 0.04, cb_ - 0.16)], [(cx_ - 0.03, cb_ - 0.11), (cx_ - 0.06, cb_ - 0.18)]), expr='delight', hair='short', hairc='#5a3a1a',
             look=(-0.2, -1), tilt=14)
    return fin(cv, 'gold', 'gold')


# ============================================================== 9. Harbor Time Ball
def hz_harbor_time_ball():
    cv = Canvas(71109)
    cv.fill(vgrad('#5a9ad8', '#d6ecf6', 0.0, 0.68))
    n = noise(cv.rng, 5, 3)
    cv.over('#ffffff', np.clip((n - 0.55) * 2.4, 0, 1) * 0.35 * vmask(0.68, 0.1))
    K.sea(cv, '#2a78b0', horizon=0.68, waves=0.5)
    # a distant ship at anchor
    cv.shape(poly([(0.12, 0.665), (0.25, 0.665), (0.235, 0.685), (0.135, 0.685)]), '#3a2a20', bevel=0.004, shadow=0, outline=0.4)
    cv.over('#4a3a2a', lines([((0.16, 0.665), (0.16, 0.56)), ((0.21, 0.665), (0.21, 0.58))], mw(0.01, 0.003)) * 0.9)
    cv.over('#f2ece0', polys([[(0.165, 0.575), (0.2, 0.60), (0.165, 0.64)], [(0.215, 0.595), (0.245, 0.615), (0.215, 0.65)]]) * 0.9)
    # the pier and the signal tower
    cv.shape(rect(0.22, 0.80, 0.98, 0.95), vgrad('#b8ac98', '#6a6052', 0.8, 0.95), bevel=0.015, gloss=0.2, shadow=0.35, outline=0.6)
    cv.mul(lines([((x, 0.80), (x, 0.95)) for x in np.arange(0.28, 0.98, 0.08)], mw(0.006, 0.002)) * rect(0.22, 0.80, 0.98, 0.95), 0.3)
    tx, tb, tt = 0.53, 0.80, 0.58
    tow = poly([(tx - 0.13, tb), (tx + 0.13, tb), (tx + 0.105, tt), (tx - 0.105, tt)])
    cv.shape(tow, hgrad('#ffffff', '#b8bcc0', tx - 0.1, tx + 0.13), bevel=0.03, gloss=0.3, shadow=0.4, outline=0.65)
    cv.shape(rect(tx - 0.03, tb - 0.1, tx + 0.03, tb), '#2a3a4a', bevel=0.006, depth=-1, shadow=0, outline=0.4)
    cv.shape(rrect(tx - 0.045, tt + 0.06, tx + 0.045, tt + 0.12, 0.02), '#2a3a4a', bevel=0.006, depth=-1, shadow=0, outline=0.4)
    cv.shape(rect(tx - 0.135, tt - 0.03, tx + 0.135, tt + 0.005), '#3a3a40', bevel=0.008, gloss=0.3, shadow=0.3, outline=0.6)
    # tall white mast with crosstrees
    mx, m0, m1 = tx, tt - 0.03, 0.10
    cv.shape(line([(mx, m0), (mx, m1)], mw(0.035, 0.014)), hgrad('#ffffff', '#a8b0b8', mx - 0.02, mx + 0.02), bevel=0.01, gloss=0.5, shadow=0.35, outline=0.65)
    cv.shape(line([(mx - 0.07, 0.16), (mx + 0.07, 0.16)], mw(0.022, 0.008)), '#f2f2f2', bevel=0.005, gloss=0.4, shadow=0.25, outline=0.6)
    cv.over('#4a4a50', lines([((mx - 0.07, 0.16), (tx - 0.12, tt - 0.03)), ((mx + 0.07, 0.16), (tx + 0.12, tt - 0.03))], mw(0.007, 0.0025)) * 0.7)
    cv.shape(ell(mx, m1 - 0.005, 0.016), '#e8e8e8', bevel=0.006, gloss=0.5, shadow=0.2, outline=0.6)
    # the black ball halfway down, motion lines above it
    by, br = 0.37, 0.085
    motion(cv, [[(mx - 0.045, by - br - 0.03), (mx - 0.045, by - br - 0.11)], [(mx + 0.045, by - br - 0.03), (mx + 0.045, by - br - 0.11)],
                [(mx - 0.085, by - br + 0.0), (mx - 0.085, by - br - 0.06)], [(mx + 0.085, by - br + 0.0), (mx + 0.085, by - br - 0.06)]],
           '#ffffff', mw(0.016, 0.006), 0.9)
    cv.shape(ell(mx, by, br), rgrad(mx - 0.03, by - 0.035, 0.12, '#5a5a62', '#0a0a0c'), bevel=0.04, gloss=0.55, shadow=0.45, outline=0.7)
    cv.over('#2a2a30', ring(mx, by, br * 0.98, br * 0.3, mw(0.008, 0.003)) * 0.6)
    return fin(cv, 'bronze')


# ============================================================== 10. Worshipful Company of Clockmakers (National Wonder)
def royal_crown(cv, cx, cy, w, ow=None):
    """A royal crown: jewelled band, crimson cap under two arches, orb and cross. (cx, cy) = centre of the band."""
    ow = ow or mw(0.01, 0.004)
    gold = '#f2c84a'
    h = w * 0.85
    cap = ell(cx, cy - h * 0.38, w * 0.44, h * 0.36)
    cv.shape(cap, '#a8141e', bevel=w * 0.08, gloss=0.4, shadow=0.3, outline=0.6, ow=ow)
    arches = union(arc(cx, cy - h * 0.06, w * 0.46, h * 0.64, 180, 360, w * 0.07), arc(cx, cy - h * 0.06, w * 0.17, h * 0.64, 180, 360, w * 0.07))
    cv.shape(arches, gold, bevel=w * 0.02, gloss=0.6, shadow=0.2, outline=0.55, ow=ow)
    oy = cy - h * 0.78
    cv.shape(union(ell(cx, oy, w * 0.085), rect(cx - w * 0.022, oy - w * 0.22, cx + w * 0.022, oy - w * 0.04),
                   rect(cx - w * 0.075, oy - w * 0.17, cx + w * 0.075, oy - w * 0.125)), gold, bevel=w * 0.02, gloss=0.6, shadow=0.2, outline=0.55, ow=ow)
    bandm = rrect(cx - w * 0.5, cy - h * 0.09, cx + w * 0.5, cy + h * 0.09, w * 0.03)
    cv.shape(bandm, gold, bevel=w * 0.03, gloss=0.65, shadow=0.3, outline=0.6, ow=ow)
    for i, u in enumerate((-0.36, -0.12, 0.12, 0.36)):
        cv.shape(ell(cx + u * w, cy, w * 0.045, h * 0.05), '#2a7a3a' if i % 2 else '#c81e2a', bevel=w * 0.015, gloss=0.8, shadow=0, outline=0.45, ow=ow)
    rim_ = Z()
    for u in (-0.5, -0.25, 0.0, 0.25, 0.5):
        rim_ = union(rim_, poly([(cx + u * w - w * 0.07, cy - h * 0.08), (cx + u * w, cy - h * 0.26), (cx + u * w + w * 0.07, cy - h * 0.08)]))
    cv.shape(rim_ * (1 - bandm), gold, bevel=w * 0.015, gloss=0.6, shadow=0, outline=0.5, ow=ow)


def _cc_arms(cv, cx, cy, s, ribbon=True):
    """Arms in the manner of the Clockmakers' Company: a sable shield with a gilded clock face, a royal crown above,
    a crimson motto ribbon (left blank) below. (cx, cy) = shield centre, s = shield height."""
    ow = mw(0.012, 0.004)
    w = s * 0.92
    top, bot = cy - s * 0.5, cy + s * 0.5
    if ribbon:
        rb = '#b01e2a'
        for sx in (-1, 1):
            tail = poly([(cx + sx * w * 0.42, cy + s * 0.34), (cx + sx * w * 0.86, cy + s * 0.30), (cx + sx * w * 0.74, cy + s * 0.42),
                         (cx + sx * w * 0.88, cy + s * 0.52), (cx + sx * w * 0.42, cy + s * 0.52)])
            cv.shape(tail, darken(rb, 0.3), bevel=s * 0.02, gloss=0.3, shadow=0.35, outline=0.6, ow=ow)
    sh = polys([[(cx - w / 2, top), (cx + w / 2, top), (cx + w / 2, cy + s * 0.05)] + bez((cx + w / 2, cy + s * 0.05), (cx + w * 0.46, cy + s * 0.38), (cx, bot), 10)
                + bez((cx, bot), (cx - w * 0.46, cy + s * 0.38), (cx - w / 2, cy + s * 0.05), 10)])
    cv.shape(sh, rgrad(cx - w * 0.2, cy - s * 0.25, s, '#3a3a44', '#08080c'), bevel=s * 0.04, gloss=0.4, shadow=0.45, outline=0.75, ow=ow)
    cv.over('#d8b048', np.clip(sh - ndi.grey_erosion(sh, size=(9, 9) if not ICON else (7, 7)), 0, 1))
    dial(cv, cx, cy - s * 0.04, s * 0.29, face='#f2c84a', bezel='#f6d470', bw=0.14, ticks=12, minor=0, tick='#3a2408', tw=0.07,
         hands=((300, 0.5, 0.11), (60, 0.76, 0.08)), handc='#2a1a08', sh=0.35, glass=0.2, pin='#2a1a08', face_dark=0.2)
    if ribbon:
        rb = '#c8242e'
        scroll = polys([bez((cx - w * 0.62, cy + s * 0.36), (cx, cy + s * 0.56), (cx + w * 0.62, cy + s * 0.36), 16)
                        + bez((cx + w * 0.62, cy + s * 0.50), (cx, cy + s * 0.70), (cx - w * 0.62, cy + s * 0.50), 16)])
        cv.shape(scroll, vgrad(lighten(rb, 0.15), darken(rb, 0.15), cy + s * 0.36, cy + s * 0.66), bevel=s * 0.025, gloss=0.4, shadow=0.35, outline=0.65, ow=ow)
        cv.over('#f2c84a', np.clip(scroll - ndi.grey_erosion(scroll, size=(5, 5)), 0, 1) * 0.6)
    royal_crown(cv, cx, top - s * 0.06, w * 0.62, ow)


def hz_clockmakers_company():
    cv = Canvas(71110)
    if ICON:
        cv.fill(rgrad(0.55, 0.45, 0.8, '#7a2030', '#2a0810'))
        n = noise(cv.rng, 30, 2)
        dam = np.clip((np.sin((XN + YN) * 40) * np.sin((XN - YN) * 40) - 0.3) * 2, 0, 1)
        cv.add('#c8505a', dam * 0.08 + n * 0.0)
        _cc_arms(cv, 0.55, 0.555, 0.46)
        return fin(cv, 'silver', 'silver')
    _livery_hall(cv)
    return fin(cv, 'silver', 'silver')


def longcase(cv, x, base, h, w, wood='#5a2a14'):
    """A longcase (grandfather) clock: hood with a round-topped dial, trunk with a pendulum window, plinth."""
    ow = 0.004
    cv.shape(rect(x - w * 0.6, base - h * 0.16, x + w * 0.6, base), woodgrain(cv.rng, wood, 90, 90), bevel=0.008, gloss=0.3, shadow=0.4, outline=0.6, ow=ow)
    cv.shape(rect(x - w * 0.45, base - h * 0.7, x + w * 0.45, base - h * 0.16), woodgrain(cv.rng, wood, 90, 90), bevel=0.008, gloss=0.3, shadow=0.4, outline=0.6, ow=ow)
    win = rrect(x - w * 0.16, base - h * 0.6, x + w * 0.16, base - h * 0.3, w * 0.12)
    cv.shape(win, '#1a0e08', bevel=0.004, depth=-1, shadow=0, outline=0.4, ow=ow)
    cv.shape(ell(x, base - h * 0.36, w * 0.11), '#e8c060', bevel=0.004, gloss=0.6, shadow=0, outline=0.4, ow=ow)
    hood = union(rect(x - w * 0.55, base - h * 0.95, x + w * 0.55, base - h * 0.7), ell(x, base - h * 0.95, w * 0.55, h * 0.06))
    cv.shape(hood, woodgrain(cv.rng, lighten(wood, 0.08), 90, 90), bevel=0.01, gloss=0.3, shadow=0.35, outline=0.6, ow=ow)
    cv.shape(union(ell(x - w * 0.3, base - h * 1.01, w * 0.05), ell(x + w * 0.3, base - h * 1.01, w * 0.05), ell(x, base - h * 1.03, w * 0.06)), '#e8c060', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.4, ow=ow)
    cv.shape(union(rect(x - w * 0.38, base - h * 0.9, x + w * 0.38, base - h * 0.73), ell(x, base - h * 0.9, w * 0.38, h * 0.045)), '#d8b050', bevel=0.004, gloss=0.6, shadow=0, outline=0.4, ow=ow)
    dial(cv, x, base - h * 0.82, w * 0.3, face='#f4eedc', bezel=None, bw=0.0, ticks=12, minor=0, tick='#1a1a1a', tw=0.08,
         hands=((300, 0.5, 0.1), (45, 0.78, 0.07)), handc='#1a1a1a', sh=0.2, glass=0.15, pin='#1a1a1a')


def _livery_hall(cv):
    rng = cv.rng
    # panelled oak walls, a cornice, a candle chandelier glow
    cv.fill(woodgrain(rng, '#5a3218', 80, 90, lo=0.75, hi=0.3))
    pan = Z()
    for x in np.arange(XMIN - 0.05, XMAX + 0.05, 0.16):
        for (y0, y1) in ((0.08, 0.40), (0.44, 0.60)):
            pan = union(pan, rect(x + 0.02, y0, x + 0.14, y1))
    cv.shape(pan, woodgrain(rng, '#6a3c1e', 80, 90, lo=0.78, hi=0.3), bevel=0.012, depth=-0.8, gloss=0.15, shadow=0, outline=0.4, ow=0.004)
    cv.shape(band(0.0, 0.05), '#4a2812', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.5, ow=0.004)
    cv.shape(band(0.60, 0.64), '#4a2812', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.5, ow=0.004)
    # fireplace with the Company's arms above it
    fx = 0.5
    cv.shape(rect(fx - 0.2, 0.40, fx + 0.2, 0.66), '#e6dccc', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.6, ow=0.004)
    cv.shape(rect(fx - 0.23, 0.38, fx + 0.23, 0.42), '#f0e8da', bevel=0.008, gloss=0.3, shadow=0.35, outline=0.6, ow=0.004)
    fire = rect(fx - 0.13, 0.47, fx + 0.13, 0.66)
    cv.shape(fire, '#140806', bevel=0.006, depth=-1, shadow=0, outline=0.5, ow=0.004)
    fl = union(*[poly([(fx + u - 0.03, 0.66), (fx + u + 0.004, 0.56 - 0.03 * (k % 2)), (fx + u + 0.03, 0.66)]) for k, u in enumerate((-0.07, -0.02, 0.03, 0.07))])
    cv.glow(fl, '#ff8a20', 0.04, 0.9)
    cv.over('#ffb040', fl)
    cv.add('#fff0a0', fl * vmask(0.62, 0.66) * 0.6)
    _cc_arms(cv, fx, 0.235, 0.215)
    # the longcase clock against the wall
    longcase(cv, 0.12, 0.78, 0.62, 0.11)
    if WIDE:
        longcase(cv, 1.17, 0.74, 0.5, 0.09, wood='#4a2010')
        for x in (-0.12, 0.88):
            cv.shape(rect(x - 0.045, 0.14, x + 0.045, 0.34), '#c8a050', bevel=0.006, gloss=0.4, shadow=0.35, outline=0.5, ow=0.004)
            cv.shape(rect(x - 0.035, 0.155, x + 0.035, 0.325), vgrad('#5a6a7a', '#2a2a30', 0.15, 0.33), bevel=0.004, depth=-1, shadow=0, outline=0.4, ow=0.004)
            cv.shape(ell(x, 0.215, 0.018, 0.022), '#d8b090', bevel=0.004, gloss=0.3, shadow=0, outline=0.4, ow=0.003)
            cv.over('#1a1410', ell(x, 0.205, 0.018, 0.014) * vmask(0.19, 0.21))
            cv.shape(poly([(x - 0.028, 0.325), (x - 0.02, 0.245), (x + 0.02, 0.245), (x + 0.028, 0.325)]), '#1e1e24', bevel=0.004, gloss=0.2, shadow=0, outline=0.4, ow=0.003)
    # masters behind the table (the table hides their legs)
    T0, T1, A1 = 0.70, 0.765, 0.875
    masters = [(0.25, 0.45, 1, '#2a2a34', '#ece8e0', 'calm', (1, 0.2)), (0.40, 0.46, 1, '#3a2418', '#d8d2c6', 'wonder', (1, -0.2)),
               (0.62, 0.45, -1, '#1e2a3a', '#f2eee6', 'happy', (-1, -0.2)), (0.77, 0.46, -1, '#2a3a26', '#e4dccc', 'calm', (-1, 0.2)),
               (-0.08, 0.44, 1, '#3a1a20', '#ece6dc', 'puzzled', (1, 0.2)), (1.12, 0.44, -1, '#2a2430', '#dcd6ca', 'calm', (-1, 0.2))]
    for (x, s, d, coat, hc_, ex, lk) in masters:
        base = T0 + s * 0.40
        arms = ([(x - d * s * 0.02, base - s * 0.5), (x + d * s * 0.08, base - s * 0.42)],
                [(x + d * s * 0.1, base - s * 0.52), (x + d * s * 0.2, base - s * 0.45)])
        b, hc, hr = standing(cv, x, base, s, d, coat, skin='#e8bc98', arms=arms, legs=(None, None), expr=ex, hair='wig', hairc=hc_,
                             look=lk, sleeve=0.95)
        cv.shape(poly([(hc[0] - d * hr * 0.1 - s * 0.03, hc[1] + hr * 1.2), (hc[0] - d * hr * 0.1 + s * 0.03, hc[1] + hr * 1.2), (hc[0] - d * hr * 0.1, hc[1] + hr * 2.4)]),
                 '#f6f2ea', bevel=0.002, shadow=0, outline=0.35, ow=0.003)
    # the long oak table: top, a deep panelled front, short legs
    cv.shape(rect(XMIN - 0.1, T0, XMAX + 0.1, T1), woodgrain(rng, '#8a5428', 30, 0, lo=0.8, hi=0.3), bevel=0.01, gloss=0.4, shadow=0.45, outline=0.6, ow=0.005)
    front = rect(XMIN - 0.1, T1, XMAX + 0.1, A1)
    cv.shape(front, woodgrain(rng, '#4a2a12', 30, 0), bevel=0.008, gloss=0.3, shadow=0.0, outline=0.6, ow=0.005)
    pf = Z()
    for x in np.arange(XMIN - 0.05, XMAX + 0.05, 0.19):
        pf = union(pf, rect(x + 0.02, T1 + 0.02, x + 0.17, A1 - 0.02))
    cv.shape(pf, woodgrain(rng, '#5a3418', 30, 0), bevel=0.008, depth=-0.8, gloss=0.15, shadow=0, outline=0.4, ow=0.003)
    for x in np.arange(XMIN + 0.02, XMAX + 0.05, 0.38):
        cv.shape(rect(x - 0.02, A1, x + 0.02, 0.98), '#3a2010', bevel=0.008, gloss=0.3, shadow=0.35, outline=0.55, ow=0.004)
    cv.over(vgrad('#3a2414', '#1e120a', 0.9, 1.0), band(0.975, 1.1))
    # open movements standing on the table, watches lying among them
    ty = (T0 + T1) / 2 + 0.006
    for (x, r, n) in ((0.06, 0.045, 20), (0.33, 0.038, 18), (0.53, 0.048, 22), (0.93, 0.04, 18), (-0.17, 0.04, 16), (1.2, 0.04, 18)):
        cy_ = ty - r
        cv.shape(ell(x, cy_, r), rgrad(x - r * 0.3, cy_ - r * 0.3, r * 1.4, '#e0b860', '#8a6020'), bevel=r * 0.15, gloss=0.4, shadow=0.4, outline=0.6, ow=0.004)
        cv.shape(gear_m(x - r * 0.25, cy_ + r * 0.1, r * 0.6, n, spokes=4), '#fbd870', bevel=0.004, gloss=0.65, shadow=0.25, outline=0.5, ow=0.003)
        cv.shape(gear_m(x + r * 0.42, cy_ - r * 0.38, r * 0.34, 12, spokes=0), '#f2cc66', bevel=0.003, gloss=0.65, shadow=0.2, outline=0.5, ow=0.003)
        cv.shape(gear_m(x + r * 0.45, cy_ + r * 0.42, r * 0.28, 11, spokes=0, pointed=True), '#e8c060', bevel=0.003, gloss=0.65, shadow=0.2, outline=0.5, ow=0.003)
        for a in (45, 135, 225, 315):
            cv.shape(ell(x + r * 0.85 * math.cos(math.radians(a)), cy_ + r * 0.85 * math.sin(math.radians(a)), r * 0.09), '#c89a40', bevel=0.002, gloss=0.6, shadow=0, outline=0.4, ow=0.002)
    for (x, c) in ((0.19, '#e8c060'), (0.44, '#d8d8de'), (0.72, '#e8c060'), (1.04, '#e8c060')):
        cv.shape(ell(x, ty, 0.024, 0.011), c, bevel=0.004, gloss=0.6, shadow=0.3, outline=0.5, ow=0.003)
        cv.over('#f6f2e6', ell(x, ty - 0.002, 0.017, 0.007))
        cv.shape(ell(x, ty - 0.012, 0.005, 0.003), c, bevel=0.002, gloss=0.6, shadow=0, outline=0.4, ow=0.002)

    def candle(x, y0, h):
        cv.shape(union(rect(x - 0.006, y0 - h, x + 0.006, y0), ell(x, y0, 0.022, 0.008), ell(x, y0 - h, 0.014, 0.005)), '#d8b050', bevel=0.004, gloss=0.6, shadow=0.3, outline=0.5, ow=0.003)
        cv.shape(rect(x - 0.005, y0 - h - 0.04, x + 0.005, y0 - h), '#f6f0e0', bevel=0.003, gloss=0.3, shadow=0, outline=0.4, ow=0.003)
        fy = y0 - h - 0.04
        fm = poly([(x - 0.007, fy - 0.002), (x, fy - 0.034), (x + 0.007, fy - 0.002)], soft=1.2)
        cv.glow(fm, '#ffb040', 0.06, 1.0)
        cv.add('#ffe8a0', rmask(x, fy - 0.01, 0.28) * 0.2)
        cv.over('#fff4c0', fm)
        return (x, fy - 0.015)
    candle(0.14, ty, 0.10)
    candle(-0.3, ty, 0.10)
    fl = candle(0.70, ty, 0.14)
    # the apprentice holding up a finished watch to the candlelight
    ax, ab, s = 0.86, 0.995, 0.44
    standing(cv, ax, ab, s, -1, '#7a5a32', skin='#f0c4a0', legc='#5a4a3a',
             arms=([(ax + 0.035, ab - s * 0.52), (ax + 0.0, ab - s * 0.44)], [(0.80, 0.625), (0.768, 0.553)]),
             expr='delight', hair='tousled', hairc='#7a4a1e', look=(-1, -0.6), tilt=8)
    wx, wy = 0.758, 0.522
    cv.glow(ell(wx, wy, 0.03), '#ffe080', 0.04, 0.9)
    cv.shape(ell(wx, wy, 0.026), '#f2c84a', bevel=0.008, gloss=0.8, shadow=0.2, outline=0.55, ow=0.004)
    cv.shape(ell(wx, wy, 0.019), '#fbf6e8', bevel=0.004, gloss=0.3, shadow=0, outline=0.4, ow=0.003)
    cv.over('#1a1a1a', lines([((wx, wy), (wx + 0.007, wy - 0.011)), ((wx, wy), (wx - 0.005, wy + 0.013))], 0.002))
    cv.over('#1a1a1a', lines([(cpt(wx, wy, 0.017, a), cpt(wx, wy, 0.013, a)) for a in range(0, 360, 30)], 0.0015))
    cv.shape(ell(wx, wy - 0.031, 0.006), '#f2c84a', bevel=0.003, gloss=0.6, shadow=0, outline=0.4, ow=0.003)
    cv.add('#fff0c0', line([fl, (wx, wy)], 0.01, soft=6) * 0.25)
    # warm candle atmosphere
    cv.add('#ff9a40', rmask(0.5, 0.6, 1.1) * 0.06)


# ============================================================== 11. Water Clock of Ctesibius (World Wonder)
def _cte_clock(cv, cx, base, s, full=False):
    """Ctesibius' water clock as Vitruvius describes it: water drips into a cistern, a float lifts a small bronze
    figure that points with a rod at the hour lines on a column; the outflow trickles into a basin at its foot.
    full=True adds the toothed wheels behind an open panel and the trumpets and turning figures on top."""
    def P(u, v):
        return (cx + u * s, base - v * s)

    def R(u0, v0, u1, v1):
        return rect(cx + u0 * s, base - v1 * s, cx + u1 * s, base - v0 * s)
    ow = mw(0.01, 0.004)
    marble, bronze, water = '#f2eee6', '#c08a3a', '#3a8ad0'
    # basin at the foot
    bas = union(R(-0.40, 0.0, 0.40, 0.065), ell(*P(0.0, 0.065), 0.40 * s, 0.03 * s))
    cv.shape(bas, hgrad('#fbf8f2', '#b8b0a2', cx - 0.4 * s, cx + 0.4 * s), bevel=s * 0.015, gloss=0.3, shadow=0.4, outline=0.65, ow=ow)
    cv.shape(ell(*P(0.0, 0.066), 0.37 * s, 0.02 * s), rgrad(cx - 0.1 * s, base - 0.07 * s, 0.4 * s, '#7ac0f0', '#2a6ab0'), bevel=s * 0.004, depth=-1, gloss=0, shadow=0, outline=0.4, ow=ow)
    # pedestal with a panel (open on the full view: bronze wheels inside)
    ped = R(-0.02, 0.065, 0.30, 0.25)
    cv.shape(ped, hgrad('#ffffff', '#c0b8aa', cx, cx + 0.3 * s), bevel=s * 0.015, gloss=0.3, shadow=0.35, outline=0.65, ow=ow)
    pan = R(0.03, 0.09, 0.25, 0.225)
    if full:
        cv.shape(pan, '#2a1e14', bevel=s * 0.006, depth=-1, gloss=0, shadow=0, outline=0.5, ow=ow)
        for (u, v, r, n) in ((0.095, 0.16, 0.05, 18), (0.18, 0.135, 0.035, 12), (0.20, 0.195, 0.025, 10)):
            gx, gy = P(u, v)
            cv.shape(gear_m(gx, gy, r * s, n, spokes=4) * pan, '#d8a048', bevel=0.004, gloss=0.6, shadow=0.3, outline=0.5, ow=ow)
        door = poly([P(0.25, 0.09), P(0.34, 0.07), P(0.34, 0.24), P(0.25, 0.225)])
        cv.shape(door, '#e8e2d6', bevel=s * 0.006, gloss=0.3, shadow=0.3, outline=0.6, ow=ow)
    else:
        cv.shape(pan, '#e2dcd0', bevel=s * 0.008, depth=-1, gloss=0, shadow=0, outline=0.4, ow=ow)
        gx, gy = P(0.14, 0.157)
        cv.shape(gear_m(gx, gy, 0.05 * s, 14, spokes=4), bronze, bevel=0.006, gloss=0.6, shadow=0.2, outline=0.5, ow=ow)
    # the column with the hour lines
    c0, c1, ctop = 0.03, 0.27, 0.86
    col = R(c0, 0.25, c1, ctop)
    cv.shape(col, hgrad('#ffffff', '#b0a898', cx + c0 * s, cx + c1 * s), bevel=s * 0.03, gloss=0.35, shadow=0.35, outline=0.65, ow=ow)
    nl = 6 if ICON else 12
    hl = []
    for i in range(nl):
        v = 0.33 + (ctop - 0.40) * i / (nl - 1)
        pts = [P(c0 + 0.015 + (c1 - c0 - 0.03) * t, v - 0.018 * math.sin(t * 3.14159)) for t in np.linspace(0, 1, 10)]
        hl.append(pts)
    hm = lines(hl, mw(0.011, 0.003))
    cv.over('#5a4a32', hm * col * 0.9)
    if not ICON:
        cv.mul(lines([[P(c0 + (c1 - c0) * f, 0.27), P(c0 + (c1 - c0) * f, ctop - 0.02)] for f in (0.3, 0.55, 0.8)], 0.002) * col, 0.12)
    cv.shape(R(c0 - 0.03, 0.25, c1 + 0.03, 0.285), marble, bevel=s * 0.008, gloss=0.3, shadow=0.25, outline=0.6, ow=ow)
    cap = union(R(c0 - 0.045, ctop, c1 + 0.045, ctop + 0.04), ell(*P(c0 - 0.03, ctop + 0.015), 0.03 * s), ell(*P(c1 + 0.03, ctop + 0.015), 0.03 * s))
    cv.shape(cap, marble, bevel=s * 0.012, gloss=0.35, shadow=0.3, outline=0.65, ow=ow)
    # on top: little trumpets and turning figures (full) or a bronze bird
    tx_, ty_ = P((c0 + c1) / 2, ctop + 0.04)
    if full:
        cv.shape(R(c0 - 0.01, ctop + 0.04, c1 + 0.01, ctop + 0.06), bronze, bevel=0.004, gloss=0.5, shadow=0.2, outline=0.55, ow=ow)
        for (u, d) in ((c0 + 0.01, -1), (c1 - 0.01, 1)):
            x, y = P(u, ctop + 0.075)
            cv.shape(poly([(x, y - 0.008 * s), (x + d * 0.09 * s, y - 0.05 * s), (x + d * 0.1 * s, y - 0.02 * s), (x, y + 0.006 * s)]), '#e8b850', bevel=0.003, gloss=0.6, shadow=0.2, outline=0.5, ow=ow)
            cv.shape(ellp(x + d * 0.095 * s, y - 0.035 * s, 0.012 * s, 0.022 * s, -30 * d), '#e8b850', bevel=0.003, gloss=0.6, shadow=0, outline=0.5, ow=ow)
        for u in (0.11, 0.19):
            x, y = P(u, ctop + 0.06)
            m = union(poly([(x - 0.012 * s, y), (x + 0.012 * s, y), (x + 0.007 * s, y - 0.05 * s), (x - 0.007 * s, y - 0.05 * s)]), ell(x, y - 0.06 * s, 0.01 * s))
            cv.shape(m, bronze, bevel=0.003, gloss=0.6, shadow=0.2, outline=0.5, ow=ow)
            cv.add('#ffffff', arc(x, y - 0.03 * s, 0.025 * s, 0.008 * s, 200, 340, 0.0018) * 0.6)
    else:
        cv.shape(union(ellp(tx_, ty_ - 0.04 * s, 0.05 * s, 0.03 * s, -10), ell(tx_ + 0.04 * s, ty_ - 0.065 * s, 0.02 * s)), bronze, bevel=0.006, gloss=0.6, shadow=0.2, outline=0.55, ow=ow)
    # the supply (full view): a raised reservoir, a bronze pipe with a stopcock, a spout dripping into the cistern
    t0, t1, tt = -0.33, -0.10, 0.44
    if full:
        cv.shape(R(-0.62, 0.0, -0.52, 0.70), hgrad('#ffffff', '#b0a898', cx - 0.62 * s, cx - 0.52 * s), bevel=s * 0.02, gloss=0.3, shadow=0.35, outline=0.6, ow=ow)
        res = union(R(-0.68, 0.70, -0.46, 0.84), ell(*P(-0.57, 0.84), 0.11 * s, 0.025 * s))
        cv.shape(res, hgrad('#ffffff', '#a8a092', cx - 0.68 * s, cx - 0.46 * s), bevel=s * 0.02, gloss=0.35, shadow=0.35, outline=0.65, ow=ow)
        cv.shape(R(-0.69, 0.76, -0.45, 0.785), '#c08a3a', bevel=s * 0.005, gloss=0.6, shadow=0, outline=0.5, ow=ow)
        cv.over(water, ell(*P(-0.57, 0.84), 0.095 * s, 0.017 * s))
        pipe = line([P(-0.50, 0.72), P(-0.44, 0.72), P(-0.44, 0.40), P(-0.40, 0.40), P(-0.40, 0.52), P(-0.315, 0.52)], 0.016 * s)
        cv.shape(pipe, '#b07a3a', bevel=0.004, gloss=0.55, shadow=0.3, outline=0.55, ow=ow)
        vx, vy = P(-0.44, 0.46)
        cv.shape(rrect(vx - 0.022 * s, vy - 0.03 * s, vx + 0.022 * s, vy + 0.03 * s, 0.006 * s), '#d8a048', bevel=0.004, gloss=0.6, shadow=0.25, outline=0.55, ow=ow)
        cv.shape(line([(vx - 0.06 * s, vy - 0.012 * s), (vx + 0.0, vy)], 0.012 * s), '#e8b850', bevel=0.003, gloss=0.6, shadow=0.2, outline=0.5, ow=ow)
        dx_, dy_ = P(-0.305, 0.515)
        cv.add('#d8eeff', line([(dx_, dy_), (dx_, base - (tt + 0.01) * s)], 0.0025) * 0.8)
        cv.add('#e8f6ff', ells([(dx_, dy_ + 0.02 * s, 0.004, 0.006), (dx_, dy_ + 0.045 * s, 0.004, 0.006)]) * 0.9)
    # the cistern with float and the bronze pointing figure
    tank = union(R(t0, 0.065, t1, tt), ell(*P((t0 + t1) / 2, tt), (t1 - t0) / 2 * s, 0.03 * s))
    cv.shape(tank, hgrad('#ffffff', '#a8a092', cx + t0 * s, cx + t1 * s), bevel=s * 0.025, gloss=0.35, shadow=0.35, outline=0.65, ow=ow)
    for v in (0.12, 0.38):
        cv.shape(R(t0 - 0.005, v, t1 + 0.005, v + 0.03), bronze, bevel=s * 0.006, gloss=0.6, shadow=0, outline=0.5, ow=ow)
    cv.over(water, ell(*P((t0 + t1) / 2, tt), (t1 - t0) / 2 * s * 0.85, 0.02 * s))
    fx = (t0 + t1) / 2
    cv.shape(R(fx - 0.012, tt, fx + 0.012, tt + 0.07), bronze, bevel=0.003, gloss=0.6, shadow=0.2, outline=0.55, ow=ow)
    cv.shape(R(fx - 0.06, tt + 0.065, fx + 0.06, tt + 0.085), bronze, bevel=0.003, gloss=0.6, shadow=0.2, outline=0.55, ow=ow)
    # the figure (a winged boy in Vitruvius' account): body, raised arm and a long rod to the column
    fb = tt + 0.085
    hx, hy = P(fx, fb + 0.205)
    rod_tip = P(c0 + 0.02, 0.62)
    hand = P(fx + 0.07, fb + 0.15)
    wingm = spoly([P(fx - 0.01, fb + 0.15), P(fx - 0.11, fb + 0.25), P(fx - 0.12, fb + 0.16), P(fx - 0.07, fb + 0.09)], 4)
    cv.shape(wingm, darken(bronze, 0.15), bevel=s * 0.01, gloss=0.5, shadow=0.2, outline=0.55, ow=ow)
    fm = union(poly([P(fx - 0.045, fb), P(fx + 0.045, fb), P(fx + 0.03, fb + 0.17), P(fx - 0.03, fb + 0.17)]), ell(hx, hy, 0.03 * s),
               line([P(fx + 0.02, fb + 0.155), hand], max(0.022 * s, mw(0.016, 0.004))))
    cv.shape(fm, '#d49a48', bevel=s * 0.015, gloss=0.65, shadow=0.3, outline=0.6, ow=ow)
    cv.shape(line([hand, rod_tip], max(0.012 * s, mw(0.013, 0.003))), '#a86a20', bevel=0, shadow=0.2, outline=0.5, ow=ow)
    cv.shape(ell(rod_tip[0], rod_tip[1], max(0.012 * s, mw(0.014, 0.003))), '#e8c060', bevel=0.003, gloss=0.6, shadow=0, outline=0.5, ow=ow)
    # the outflow trickling from a spout into the basin
    cv.shape(line([P(t0 + 0.02, 0.22), P(t0 - 0.05, 0.235)], max(0.022 * s, mw(0.02, 0.004))), bronze, bevel=0.004, gloss=0.6, shadow=0.2, outline=0.55, ow=ow)
    ex, ey = P(t0 - 0.05, 0.225)
    st = line([(ex, ey + 0.004 * s), (ex - 0.012 * s, ey + 0.04 * s), (ex - 0.016 * s, base - 0.066 * s)], max(0.014 * s, mw(0.02, 0.003)))
    cv.glow(st, '#bfe0ff', 0.015, 0.5)
    cv.shape(st, '#e6f4ff', bevel=0.003, gloss=0.6, shadow=0, outline=0.35, ow=ow)
    cv.add('#ffffff', ring(ex - 0.016 * s, base - 0.066 * s, 0.03 * s, 0.008 * s, max(0.004 * s, mw(0.008, 0.002))) * 0.7)
    return P


def pharos(cv, cx, base, h, haze=0.0):
    """The lighthouse of Alexandria: square tier, octagonal tier, round tier with the fire on top."""
    w = h * 0.3
    m1 = poly([(cx - w * 0.5, base), (cx + w * 0.5, base), (cx + w * 0.42, base - h * 0.55), (cx - w * 0.42, base - h * 0.55)])
    m2 = poly([(cx - w * 0.3, base - h * 0.55), (cx + w * 0.3, base - h * 0.55), (cx + w * 0.26, base - h * 0.82), (cx - w * 0.26, base - h * 0.82)])
    m3 = rect(cx - w * 0.15, base - h * 0.95, cx + w * 0.15, base - h * 0.82)
    col = mix('#f2ece0', '#a8c4d8', haze)
    for m, c in ((m1, col), (m2, darken(col, 0.04)), (m3, darken(col, 0.08))):
        cv.shape(m, c, bevel=0.006, gloss=0.2, shadow=0, outline=0.3, ow=0.003)
    cv.glow(ell(cx, base - h * 0.98, w * 0.15), '#ffc060', 0.03, 0.9)
    cv.over('#ffe8a0', ell(cx, base - h * 0.98, w * 0.1))


def hz_ctesibius_water_clock():
    cv = Canvas(71111)
    if ICON:
        cv.fill(vgrad('#3a7ad0', '#bfe0f4', 0.0, 0.66))
        K.sea(cv, '#2a80b8', horizon=0.66, waves=0.3)
        pharos(cv, 0.84, 0.665, 0.30, haze=0.3)
        cv.over(vgrad('#e8dcc4', '#b8a888', 0.78, 1.0), band(0.78, 1.1))
        _cte_clock(cv, 0.535, 0.91, 0.80)
        return fin(cv, 'gold', 'gold')
    rng = cv.rng
    cv.fill(vgrad('#2a6ac8', '#c8e6f6', 0.0, 0.5))
    # the harbour and the lighthouse beyond
    K.sea(cv, '#2a80b8', horizon=0.48, waves=0.4)
    cv.over('#d8c8a0', band(0.47, 0.49) * hmask(0.8, 1.1))
    pharos(cv, 1.04, 0.49, 0.36, haze=0.25)
    cv.shape(poly([(-0.3, 0.49), (-0.1, 0.46), (0.1, 0.475), (0.15, 0.49)]), '#c8bc9c', bevel=0.004, shadow=0, outline=0.2)
    for (x, s) in ((-0.15, 0.06), (0.88, 0.05)):
        cv.shape(poly([(x - s, 0.49), (x + s, 0.49), (x + s * 0.8, 0.5), (x - s * 0.8, 0.5)]), '#5a3a22', bevel=0.002, shadow=0, outline=0.3, ow=0.002)
        cv.over('#f6f0e0', poly([(x, 0.488), (x, 0.43), (x + s * 0.7, 0.47)]) * 0.9)
    # the stoa: a colonnade across the back of the courtyard
    cv.shape(band(0.03, 0.075), '#f2eee6', bevel=0.008, gloss=0.3, shadow=0.4, outline=0.5, ow=0.004)
    cv.shape(band(0.0, 0.035), '#c45a3a', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.5, ow=0.004)
    cv.mul(lines([((x, 0.0), (x, 0.035)) for x in np.arange(XMIN, XMAX, 0.03)], 0.004) * band(0.0, 0.035), 0.3)
    for x in np.arange(XMIN + 0.02, XMAX + 0.05, 0.19):
        if abs(x - 0.47) < 0.12:
            continue
        cv.shape(rect(x - 0.026, 0.075, x + 0.026, 0.60), hgrad('#ffffff', '#b8b0a2', x - 0.026, x + 0.026), bevel=0.014, gloss=0.3, shadow=0.35, outline=0.5, ow=0.004)
        cv.mul(rects([(x - 0.014 + k * 0.01, 0.09, x - 0.011 + k * 0.01, 0.58) for k in range(3)]), 0.08)
        cv.shape(union(rect(x - 0.04, 0.075, x + 0.04, 0.095), ell(x - 0.04, 0.09, 0.012), ell(x + 0.04, 0.09, 0.012)), '#f6f2ea', bevel=0.005, gloss=0.3, shadow=0.25, outline=0.5, ow=0.004)
        cv.shape(rect(x - 0.034, 0.595, x + 0.034, 0.615), '#ece6da', bevel=0.004, gloss=0.3, shadow=0.25, outline=0.5, ow=0.004)
    cv.over(vgrad('#efe4cc', '#c8b48e', 0.6, 1.0), band(0.61, 1.1))
    cv.mul(lines([((XMIN - 0.1, y), (XMAX + 0.1, y)) for y in (0.66, 0.73, 0.82, 0.93)] + [((0.47 + (k - 9) * 0.05, 0.61), (0.47 + (k - 9) * 0.2, 1.0)) for k in range(19)], 0.003) * band(0.61, 1.1), 0.12)
    # palms and potted plants in the wide view
    for (x, s) in ((-0.17, 0.5), (1.18, 0.46)):
        cv.shape(sline([(x, 0.62), (x + 0.01, 0.4), (x - 0.01, 0.18)], 0.025), '#8a6a42', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.5, ow=0.004)
        fr = union(*[sline([(x - 0.01, 0.18), (x + math.cos(a) * 0.08, 0.18 + math.sin(a) * 0.05 - 0.02), (x + math.cos(a) * 0.16, 0.18 + abs(math.cos(a)) * 0.07)], 0.018)
                     for a in np.linspace(0.2, 2.9, 7)])
        cv.shape(fr, '#3a8a3a', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.5, ow=0.004)
    cv.mul(blur(ell(0.5, 0.86, 0.38, 0.05), 0.02), 0.4)
    _cte_clock(cv, 0.47, 0.86, 0.78, full=True)
    # the young engineer adjusting the flow at the stopcock (left), the scholars watching (right)
    sk = '#c8946a'
    ex, eb, es = -0.005, 0.965, 0.42
    standing(cv, ex, eb, es, 1, '#f2ead8', skin=sk, legc=sk, shoe='#8a5a30',
             arms=([(ex - 0.03, eb - es * 0.52), (ex + 0.0, eb - es * 0.44)], [(ex + 0.06, eb - es * 0.86), (ex + 0.085, eb - es * 1.04)]),
             robe=[(ex - es * 0.12, eb - es * 0.45), (ex + es * 0.12, eb - es * 0.45), (ex + es * 0.15, eb - es * 0.2), (ex - es * 0.15, eb - es * 0.2)],
             sleeve=0.3, expr='calm', hair='tousled', hairc='#2a1a10', look=(1, -0.6), tilt=-8)
    for (x, b, s, c, hc_, beard, ex_, lk, d) in ((1.12, 0.95, 0.38, '#8a4a5a', '#a8a49c', 'full', 'calm', (-1, 0), -1),
                                                 (0.97, 0.97, 0.40, '#5a7ab0', '#d8d4cc', 'long', 'wonder', (-1, -0.2), -1),
                                                 (0.82, 0.99, 0.41, '#c89a4a', '#3a2a1a', 'full', 'puzzled', (-1, 0), -1)):
        arms = ([(x + 0.02, b - s * 0.52), (x - 0.02, b - s * 0.44)], [(x - 0.05, b - s * 0.55), (x - 0.07, b - s * 0.6)])
        b_, hc, hr = standing(cv, x, b, s, d, c, skin='#d8a47a', legc='#d8a47a', shoe='#7a4a2a', arms=arms, sleeve=0.9,
                               robe=[(x - s * 0.13, b - s * 0.45), (x + s * 0.13, b - s * 0.45), (x + s * 0.17, b - s * 0.06), (x - s * 0.17, b - s * 0.06)],
                               expr=ex_, hair='bald' if beard == 'long' else 'short', hairc=hc_, beard=beard, beardc=hc_, look=lk)
        cv.shape(poly([(x + s * 0.14, b - s * 0.68), (x - s * 0.14, b - s * 0.45), (x - s * 0.17, b - s * 0.06), (x - s * 0.02, b - s * 0.06), (x + s * 0.12, b - s * 0.4)]),
                 darken(c, 0.15), bevel=0.01, gloss=0.2, shadow=0.15, outline=0.5, ow=0.004)
    sx_, sy_ = 0.82 - 0.07, 0.99 - 0.41 * 0.6
    cv.shape(union(rect(sx_ - 0.006, sy_ - 0.05, sx_ + 0.006, sy_ + 0.02), ell(sx_, sy_ - 0.05, 0.01, 0.005), ell(sx_, sy_ + 0.02, 0.01, 0.005)), '#ecdcae', bevel=0.003, gloss=0.3, shadow=0.2, outline=0.5, ow=0.003)
    return fin(cv, 'gold', 'gold')


# ============================================================== 12. Factory Time Clock
def hz_factory_time_clock():
    cv = Canvas(71112)
    cv.fill(brickfield(cv.rng, '#9a4a32', '#c8b49c', bw=mw(0.13, 0.06), bh=mw(0.065, 0.028), t=mw(0.2, 0.12)))
    cv.add('#ffe8c0', rmask(0.3, 0.2, 0.9) * 0.2)
    cv.mul(vmask(0.6, 1.0), 0.3)
    oak = '#a06a34'
    # the time recorder: round dial on a hood, cabinet with card slot and lever
    x0, x1 = 0.17, 0.57
    cv.shape(rect(x0 + 0.03, 0.42, x1 - 0.03, 0.86), woodgrain(cv.rng, oak, 70, 90), bevel=0.025, gloss=0.35, shadow=0.45, outline=0.7)
    cv.shape(rect(x0 + 0.01, 0.84, x1 - 0.01, 0.89), woodgrain(cv.rng, darken(oak, 0.2), 70, 0), bevel=0.012, gloss=0.3, shadow=0.3, outline=0.65)
    hood = ell(0.37, 0.27, 0.205)
    cv.shape(union(hood, rect(x0 + 0.03, 0.27, x1 - 0.03, 0.44)), woodgrain(cv.rng, oak, 70, 90), bevel=0.03, gloss=0.4, shadow=0.45, outline=0.7)
    dial(cv, 0.37, 0.27, 0.16, face='#f6eed8', bezel='#d8b050', bw=0.12, ticks=12, minor=60, tick='#1a1610', tw=0.08,
         hands=((240, 0.55, 0.12), (0, 0.82, 0.085)), handc='#1a1610', sh=0.3, glass=0.3, pin='#1a1610')
    cv.shape(rrect(0.25, 0.50, 0.49, 0.60, 0.012), '#e0b858', bevel=0.012, gloss=0.6, shadow=0.15, outline=0.6)
    cv.over('#1a1208', rect(0.28, 0.54, 0.46, 0.565))
    cv.shape(rrect(0.27, 0.66, 0.47, 0.80, 0.01), woodgrain(cv.rng, lighten(oak, 0.08), 70, 90), bevel=0.01, depth=-1, gloss=0.1, shadow=0, outline=0.45)
    cv.shape(union(line([(0.57, 0.62), (0.66, 0.56)], mw(0.028, 0.01)), ell(0.57, 0.62, 0.025)), '#d8b050', bevel=0.008, gloss=0.6, shadow=0.35, outline=0.6)
    cv.shape(ell(0.67, 0.555, 0.03), '#1e1a16', bevel=0.012, gloss=0.6, shadow=0.2, outline=0.6)
    # the rack of time cards beside it
    rx0, rx1 = 0.66, 0.89
    cv.shape(rect(rx0, 0.30, rx1, 0.88), woodgrain(cv.rng, darken(oak, 0.1), 70, 90), bevel=0.018, gloss=0.3, shadow=0.45, outline=0.7)
    for i in range(5):
        y = 0.40 + i * 0.105
        for (a, b_) in ((rx0 + 0.022, rx0 + 0.105), (rx0 + 0.125, rx1 - 0.022)):
            cv.shape(rect(a, y - 0.09, b_, y), vgrad('#fffaea', '#e0d4b4', y - 0.09, y), bevel=0.005, gloss=0.2, shadow=0.25, outline=0.5, ow=mw(0.008, 0.003))
            cv.over('#b0a080', rect(a + 0.01, y - 0.07, b_ - 0.01, y - 0.06) * 0.7)
            cv.shape(rect(a - 0.008, y - 0.03, b_ + 0.008, y + 0.008), woodgrain(cv.rng, darken(oak, 0.25), 70, 0), bevel=0.006, gloss=0.3, shadow=0.2, outline=0.55, ow=mw(0.008, 0.003))
    return fin(cv, 'steel')


# ============================================================== 13. Time Service Office
def hz_time_service_office():
    cv = Canvas(71113)
    cv.fill(vgrad('#dcd8bc', '#b8b496', 0.0, 0.62))
    cv.over(woodgrain(cv.rng, '#5a3a22', 70, 90), band(0.58, 1.1))
    cv.shape(band(0.56, 0.6), '#4a2e18', bevel=0.01, gloss=0.3, shadow=0.35, outline=0.5)
    cv.over(woodgrain(cv.rng, '#7a4c28', 40, 0, lo=0.8, hi=0.3), band(0.80, 1.1))
    cv.shape(band(0.79, 0.81), '#8a5a30', bevel=0.006, gloss=0.4, shadow=0.35, outline=0.5)
    # the coiled wire between the key and the clock
    pts = []
    for t in np.linspace(0, 1, 160):
        bx, by = 0.44 + (0.62 - 0.44) * t, 0.76 + (0.53 - 0.76) * t ** 0.9
        a = t * 2 * math.pi * 6
        pts.append((bx + 0.035 * math.cos(a), by + 0.022 * math.sin(a)))
    wire = line(pts, mw(0.016, 0.005))
    cv.shape(wire, '#e07a34', bevel=0.004, gloss=0.6, shadow=0.35, outline=0.6, ow=mw(0.008, 0.003))
    # the round office regulator on the wall: dark oak bezel, cream face
    dial(cv, 0.63, 0.31, 0.25, face='#f6ecd2', bezel='#5a3218', bw=0.16, ticks=12, minor=60, tick='#121214', tw=0.08,
         hands=((90, 0.55, 0.12), (0, 0.84, 0.085)), handc='#121214', sh=0.45, glass=0.3, pin='#121214', bezel_bevel=0.04)
    cv.over('#e0b050', ring(0.63, 0.31, 0.25 * 0.86, 0.25 * 0.86, mw(0.012, 0.004)) * 0.9)
    # the brass telegraph key on its dark wooden base
    cv.shape(rrect(0.10, 0.76, 0.52, 0.86, 0.02), '#2a1a12', bevel=0.02, gloss=0.4, shadow=0.45, outline=0.7)
    cv.shape(rect(0.12, 0.745, 0.50, 0.77), '#3a2618', bevel=0.008, gloss=0.3, shadow=0, outline=0.6)
    for x in (0.16, 0.46):
        cv.shape(ell(x, 0.75, 0.026, 0.017), '#e8c060', bevel=0.008, gloss=0.6, shadow=0.2, outline=0.55)
    cv.shape(rect(0.30, 0.70, 0.36, 0.76), '#d8b050', bevel=0.008, gloss=0.6, shadow=0.25, outline=0.6)
    lever = poly([(0.16, 0.665), (0.44, 0.69), (0.44, 0.715), (0.16, 0.70)])
    cv.shape(lever, '#f0c858', bevel=0.012, gloss=0.7, shadow=0.35, outline=0.65)
    cv.shape(rect(0.17, 0.70, 0.19, 0.745), '#d8b050', bevel=0.004, gloss=0.6, shadow=0, outline=0.5)
    cv.shape(union(ell(0.17, 0.655, 0.06, 0.03), rect(0.11, 0.625, 0.23, 0.655), ell(0.17, 0.625, 0.06, 0.03)), '#141414', bevel=0.015, gloss=0.6, shadow=0.35, outline=0.65)
    # the spark at the contact
    sx, sy = 0.40, 0.735
    sp = star(sx, sy, 0.06, 6, 0.3, rot=0.3)
    cv.glow(sp, '#bfe0ff', 0.03, 1.0)
    cv.add('#ffffff', sp)
    return fin(cv, 'steel')


# ============================================================== 14. Royal Observatory, Greenwich (World Wonder)
def _flamsteed(cv, cx, base, s, ball_v=0.86, dropping=False):
    """Flamsteed House: red brick with white stone quoins, the tall-windowed Octagon Room in the middle, two
    small turrets with lead cupolas, the red time ball on its mast above the eastern turret."""
    def P(u, v):
        return (cx + u * s, base - v * s)

    def R(u0, v0, u1, v1):
        return rect(cx + u0 * s, base - v1 * s, cx + u1 * s, base - v0 * s)
    ow = mw(0.01, 0.004)
    brick, stone, lead = '#b0503a', '#f2ece0', '#7a8088'
    wing = R(-0.40, 0.0, 0.40, 0.36)
    cv.shape(wing, brickfield(cv.rng, brick, '#d8b8a0', bw=mw(0.05, 0.022), bh=mw(0.025, 0.009), var=0.12, t=mw(0.15, 0.1)), bevel=s * 0.012, gloss=0.2, shadow=0.4, outline=0.65, ow=ow)
    cent = R(-0.20, 0.0, 0.20, 0.52)
    cv.shape(cent, brickfield(cv.rng, lighten(brick, 0.05), '#d8b8a0', bw=mw(0.05, 0.022), bh=mw(0.025, 0.009), var=0.12, t=mw(0.15, 0.1)), bevel=s * 0.012, gloss=0.2, shadow=0.35, outline=0.65, ow=ow)
    q = Z()
    for u in (-0.40, -0.20, 0.20, 0.40):
        top = 0.52 if abs(u) < 0.3 else 0.36
        q = union(q, R(u - 0.022, 0.0, u + 0.022, top))
    cv.shape(q, stone, bevel=s * 0.006, gloss=0.3, shadow=0, outline=0.45, ow=ow)
    cv.shape(R(-0.42, 0.34, 0.42, 0.375), stone, bevel=s * 0.008, gloss=0.3, shadow=0.25, outline=0.6, ow=ow)
    cv.shape(R(-0.22, 0.50, 0.22, 0.54), stone, bevel=s * 0.008, gloss=0.3, shadow=0.25, outline=0.6, ow=ow)
    # balustrade on the octagon roof
    cv.shape(R(-0.20, 0.54, 0.20, 0.585), stone, bevel=s * 0.004, gloss=0.2, shadow=0.15, outline=0.55, ow=ow)
    if not ICON:
        cv.mul(rects([(cx + u * s - 0.003, base - 0.58 * s, cx + u * s + 0.003, base - 0.545 * s) for u in np.arange(-0.18, 0.19, 0.03)]), 0.35)
    # windows: tall ones in the octagon, smaller in the wings
    wins = []
    for u in (-0.12, 0.0, 0.12):
        wins.append((u, 0.25, 0.47, 0.035))
    for u in (-0.32, -0.26, 0.26, 0.32):
        wins.append((u, 0.06, 0.20, 0.022))
        wins.append((u, 0.23, 0.32, 0.022))
    for u in (-0.12, 0.0, 0.12):
        wins.append((u, 0.06, 0.19, 0.03))
    for (u, v0, v1, hw) in wins:
        m = union(R(u - hw, v0, u + hw, v1), ell(*P(u, v1), hw * s, hw * 0.8 * s))
        cv.shape(m, stone, bevel=0.003, gloss=0.2, shadow=0, outline=0.45, ow=ow)
        g = union(R(u - hw * 0.7, v0 + 0.015, u + hw * 0.7, v1), ell(*P(u, v1), hw * 0.7 * s, hw * 0.55 * s))
        cv.over(vgrad('#3a5068', '#1a2430', base - v1 * s, base - v0 * s), g)
        if not ICON:
            cv.over(stone, rect(cx + u * s - 0.0015, base - v1 * s, cx + u * s + 0.0015, base - v0 * s) * g * 0.8)
    # two turrets with lead cupolas
    for u in (-0.30, 0.30):
        cv.shape(R(u - 0.055, 0.36, u + 0.055, 0.50), brick, bevel=s * 0.008, gloss=0.2, shadow=0.3, outline=0.6, ow=ow)
        cv.shape(R(u - 0.065, 0.49, u + 0.065, 0.515), stone, bevel=s * 0.005, gloss=0.3, shadow=0.15, outline=0.6, ow=ow)
        cup = union(ell(*P(u, 0.515), 0.06 * s, 0.07 * s) * vmask(base - 0.515 * s + 0.001, base - 0.515 * s), poly([P(u - 0.025, 0.57), P(u + 0.025, 0.57), P(u, 0.63)]))
        cv.shape(cup, lead, bevel=s * 0.02, gloss=0.5, shadow=0.2, outline=0.6, ow=ow)
        cv.shape(ell(*P(u, 0.64), 0.012 * s), '#e8c060', bevel=0.003, gloss=0.6, shadow=0, outline=0.5, ow=ow)
    # the time ball mast on the eastern turret
    mu = 0.30
    mtop = ball_v + 0.11
    cv.shape(line([P(mu, 0.63), P(mu, mtop)], max(0.016 * s, mw(0.016, 0.004))), '#3a3a40', bevel=0, gloss=0.3, shadow=0.25, outline=0.5, ow=ow)
    cv.shape(line([P(mu - 0.06, mtop - 0.02), P(mu + 0.06, mtop - 0.02)], max(0.012 * s, mw(0.014, 0.003))), '#3a3a40', bevel=0, shadow=0.2, outline=0.5, ow=ow)
    bx, by = P(mu, ball_v)
    br = 0.06 * s
    if dropping:
        motion(cv, [[(bx - br * 0.5, by - br * 1.3), (bx - br * 0.5, by - br * 2.6)], [(bx + br * 0.5, by - br * 1.3), (bx + br * 0.5, by - br * 2.6)],
                    [(bx, by - br * 1.4), (bx, by - br * 3.0)]], '#ffffff', mw(0.012, 0.0035), 0.85)
    cv.shape(ell(bx, by, br), rgrad(bx - br * 0.35, by - br * 0.4, br * 1.5, '#ff6a4a', '#9a140e'), bevel=br * 0.5, gloss=0.6, shadow=0.35, outline=0.65, ow=ow)
    cv.over('#6a0a06', ring(bx, by, br * 0.98, br * 0.3, max(br * 0.08, mw(0.008, 0.002))) * 0.6)
    # door and steps
    cv.shape(union(R(-0.035, 0.0, 0.035, 0.13), ell(*P(0.0, 0.13), 0.035 * s, 0.03 * s)), '#2a3a2a', bevel=0.004, depth=-1, shadow=0, outline=0.5, ow=ow)
    return P


def autumn_tree(cv, x, base, s, cols=('#e8a030', '#c86a20', '#f0c040')):
    rng = cv.rng
    cv.shape(sline([(x, base), (x + s * 0.03, base - s * 0.45)], s * 0.08), '#5a3a22', bevel=s * 0.02, gloss=0.2, shadow=0.3, outline=0.5, ow=mw(0.008, 0.004))
    blobs = [(x + s * (rng.random() - 0.5) * 0.6, base - s * (0.55 + rng.random() * 0.35), s * (0.18 + rng.random() * 0.1)) for _ in range(6)]
    m = ells([(a, b, r, r * 0.9) for (a, b, r) in blobs])
    cv.shape(m, cols[0], bevel=s * 0.1, gloss=0.25, shadow=0.35, outline=0.5, ow=mw(0.008, 0.004))
    n = noise(rng, 30 if ICON else 60, 2)
    cv.over(cols[1], m * np.clip((n - 0.5) * 3, 0, 1) * 0.7)
    cv.over(cols[2], m * np.clip((0.45 - n) * 3, 0, 1) * 0.6)


def hz_royal_observatory_greenwich():
    cv = Canvas(71114)
    rng = cv.rng
    if ICON:
        cv.fill(vgrad('#4a8ad0', '#f2dcb0', 0.0, 0.68))
        hill = poly([(-0.1, 0.72), (0.2, 0.66), (0.8, 0.66), (1.1, 0.70), (1.1, 1.1), (-0.1, 1.1)])
        cv.over(vgrad('#7a9a3a', '#3a5a20', 0.66, 1.0), hill)
        autumn_tree(cv, 0.15, 0.80, 0.28)
        autumn_tree(cv, 0.87, 0.78, 0.26, cols=('#d8802a', '#a8501a', '#f0b040'))
        _flamsteed(cv, 0.47, 0.675, 0.66, ball_v=0.835)
        mer = line([(0.47, 0.685), (0.40, 0.94)], 0.022)
        cv.glow(mer, '#fff0a0', 0.03, 0.9)
        cv.shape(mer, '#fff4c0', bevel=0.004, gloss=0.6, shadow=0, outline=0.3)
        return fin(cv, 'gold', 'gold')
    # Greenwich Park on a clear autumn afternoon
    cv.fill(vgrad('#4a8ad0', '#f4e2c0', 0.0, 0.62))
    n = noise(rng, 4, 3)
    cl = np.clip((n - 0.52) * 2.6, 0, 1) * vmask(0.5, 0.05)
    cv.over('#fbf6ee', cl * 0.7)
    cv.mul(np.clip(shift(cl, 0, 0.02) - cl, 0, 1), 0.12)
    # far bank of the river and the Thames below to the left, with shipping
    cv.over('#b8b0a8', poly([(XMIN - 0.1, 0.56), (0.0, 0.55), (0.3, 0.57), (0.3, 0.62), (XMIN - 0.1, 0.62)], soft=2))
    for x in np.arange(XMIN, 0.25, 0.04):
        h = 0.01 + 0.02 * rng.random()
        cv.over('#9a948e', rect(x, 0.565 - h, x + 0.03, 0.57) * 0.8)
    cv.over(vgrad('#7aa0c0', '#4a7090', 0.6, 0.72), poly([(XMIN - 0.1, 0.60), (0.35, 0.60), (0.4, 0.74), (XMIN - 0.1, 0.74)], soft=2))
    cv.add('#ffffff', lines([((XMIN + 0.05 + k * 0.07, 0.62 + 0.012 * (k % 4)), (XMIN + 0.09 + k * 0.07, 0.62 + 0.012 * (k % 4))) for k in range(8)], 0.002) * 0.4)
    for (x, s) in ((-0.20, 0.10), (0.02, 0.085)):
        cv.shape(poly([(x - s, 0.64), (x + s, 0.64), (x + s * 0.8, 0.655), (x - s * 0.75, 0.655)]), '#2a2420', bevel=0.003, shadow=0, outline=0.4, ow=0.003)
        cv.over('#3a3028', lines([((x - s * 0.5, 0.64), (x - s * 0.5, 0.50)), ((x, 0.64), (x, 0.48)), ((x + s * 0.5, 0.64), (x + s * 0.5, 0.52))], 0.0025))
        cv.over('#3a3028', lines([((x - s * 0.62, 0.53 + k * 0.035), (x + s * 0.6, 0.53 + k * 0.035)) for k in range(3)], 0.0018) * 0.7)
    sx = -0.08
    cv.shape(poly([(sx - 0.08, 0.68), (sx + 0.09, 0.68), (sx + 0.075, 0.70), (sx - 0.07, 0.70)]), '#1e1e22', bevel=0.003, shadow=0, outline=0.4, ow=0.003)
    cv.shape(rect(sx - 0.07, 0.665, sx + 0.07, 0.68), '#f2ece0', bevel=0.003, shadow=0, outline=0.4, ow=0.003)
    cv.shape(rect(sx - 0.012, 0.62, sx + 0.006, 0.668), '#a83a2a', bevel=0.003, shadow=0, outline=0.4, ow=0.003)
    cv.over('#1a1a1a', rect(sx - 0.012, 0.62, sx + 0.006, 0.628))
    cv.add('#d8d4d0', blur(ells([(sx - 0.02, 0.60, 0.02, 0.012), (sx - 0.06, 0.585, 0.03, 0.016), (sx - 0.12, 0.575, 0.04, 0.018)]), 0.006) * 0.7)
    # the hill and the courtyard on top
    hill = poly([(XMIN - 0.1, 0.86), (0.02, 0.78), (0.14, 0.64), (0.24, 0.52), (0.28, 0.5), (XMAX + 0.1, 0.5), (XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)], soft=2)
    cv.over(vgrad('#8aa04a', '#3e5a24', 0.5, 1.0), hill)
    cv.img = np.clip(cv.img * (1 + (noise(rng, 30, 2)[..., None] - 0.5) * 0.15 * hill[..., None]), 0, 1)
    for (x, b, s, c) in ((0.13, 0.72, 0.17, 0), (0.22, 0.6, 0.14, 1), (-0.19, 1.0, 0.26, 1), (1.08, 0.56, 0.2, 0), (0.98, 0.52, 0.16, 1), (1.2, 0.6, 0.22, 1)):
        autumn_tree(cv, x, b, s, cols=(('#e8a030', '#c86a20', '#f0c040'), ('#d8802a', '#a8501a', '#f0b040'))[c])
    # domes of the observatory behind
    cv.shape(rect(0.76, 0.36, 0.92, 0.5), '#b0503a', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.5, ow=0.004)
    cv.shape(union(ell(0.84, 0.36, 0.07, 0.08) * vmask(0.36, 0.359), poly([(0.81, 0.30), (0.87, 0.30), (0.84, 0.25)])), '#8a5a3a', bevel=0.02, gloss=0.4, shadow=0.2, outline=0.55, ow=0.004)
    cv.shape(rect(0.13, 0.42, 0.24, 0.5), '#f2ece0', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.5, ow=0.004)
    cv.shape(ell(0.185, 0.42, 0.05, 0.045) * vmask(0.42, 0.419), '#e8e8ea', bevel=0.012, gloss=0.5, shadow=0.2, outline=0.5, ow=0.004)
    _flamsteed(cv, 0.50, 0.505, 0.54, ball_v=0.80, dropping=True)
    # the courtyard with the brass meridian line running across it
    cv.over(vgrad('#cfc4b0', '#a89a84', 0.5, 0.58), poly([(0.2, 0.50), (0.95, 0.50), (1.05, 0.58), (0.12, 0.58)], soft=1))
    mer = line([(0.53, 0.505), (0.58, 0.58), (0.63, 0.70), (0.70, 0.86), (0.77, 1.02)], 0.005)
    cv.glow(mer, '#ffe080', 0.012, 0.8)
    cv.shape(mer, '#f6d470', bevel=0.002, gloss=0.6, shadow=0, outline=0.3, ow=0.003)
    # the gate wall with its clock, and visitors in Victorian dress
    wall = rect(0.86, 0.56, XMAX + 0.1, 0.80)
    cv.shape(wall, brickfield(rng, '#a85a40', '#d8c0a8', bw=0.03, bh=0.012, var=0.12), bevel=0.008, gloss=0.2, shadow=0.4, outline=0.6, ow=0.004)
    cv.shape(rect(0.86, 0.55, XMAX + 0.1, 0.57), '#e8e0d0', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5, ow=0.004)
    cv.shape(rect(0.70, 0.60, 0.86, 0.80), '#1e1e22', bevel=0.0, shadow=0, outline=0.0)
    cv.over(vgrad('#cfc4b0', '#a89a84', 0.6, 0.8), rect(0.70, 0.60, 0.86, 0.80) * 0.0)
    gate = union(*[rect(x - 0.003, 0.60, x + 0.003, 0.80) for x in np.arange(0.705, 0.86, 0.018)], rect(0.70, 0.60, 0.86, 0.61), rect(0.70, 0.70, 0.86, 0.705))
    cv.over(vgrad('#9aa65a', '#5a7034', 0.6, 0.8), rect(0.70, 0.60, 0.86, 0.80))
    cv.shape(gate, '#1a1a1e', bevel=0.002, gloss=0.4, shadow=0.2, outline=0.3, ow=0.003)
    for x in (0.69, 0.87):
        cv.shape(rect(x - 0.015, 0.55, x + 0.015, 0.80), '#e8e0d0', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.55, ow=0.004)
    dial(cv, 1.0, 0.655, 0.065, face='#1a1a1e', bezel='#d8b050', bw=0.12, ticks=24, minor=0, tick='#f2ece0', tw=0.06,
         hands=((150, 0.62, 0.14),), handc='#f2ece0', sh=0.3, glass=0.15, pin='#d8b050', face_dark=0.0)
    cv.over(vgrad('#8a9a4a', '#4a6028', 0.8, 1.0), band(0.80, 1.1))
    vis = [(0.62, 0.98, 0.34, 1, '#1e2430', 'm'), (0.80, 1.0, 0.33, 1, '#5a2a3a', 'f'), (0.93, 0.99, 0.34, -1, '#2a2a2a', 'm'),
           (1.08, 0.98, 0.33, -1, '#2a4a5a', 'f'), (1.19, 1.0, 0.34, -1, '#3a2a1e', 'm')]
    for (x, b, s, d, c, g) in vis:
        if g == 'm':
            arms = ([(x - d * s * 0.04, b - s * 0.53), (x - d * s * 0.03, b - s * 0.39)], [(x + d * s * 0.08, b - s * 0.55), (x + d * s * 0.14, b - s * 0.62)])
            _, hc, hr = standing(cv, x, b, s, d, c, skin='#e8bc98', legc='#2a2a2e', arms=arms, expr='calm', hair='short', hairc='#4a3020',
                                 beard='full' if x > 1.1 else None, beardc='#4a3020', look=(d, -0.6), tilt=-8 * d)
            tophat(cv, hc[0], hc[1], hr)
        else:
            robe = [(x - s * 0.1, b - s * 0.44), (x + s * 0.1, b - s * 0.44), (x + s * 0.2 - d * s * 0.05, b), (x - s * 0.2 - d * s * 0.05, b)]
            _, hc, hr = standing(cv, x, b, s, d, c, skin='#f0c8a8', legc=c, robe=robe, expr='happy', hair='bun', hairc='#5a3018',
                                 hat='hood', hatc=lighten(c, 0.25), look=(d, -0.5), tilt=-6 * d)
    # a child pointing at the clock
    standing(cv, 0.72, 1.0, 0.2, 1, '#2a3a6a', skin='#f0c8a8', legc='#e8e0d0', arms=([(0.70, 0.89), (0.695, 0.85)], [(0.75, 0.86), (0.80, 0.82)]),
             expr='delight', hair='tousled', hairc='#8a5a2a', look=(1, -0.6), tilt=-10)
    return fin(cv, 'gold', 'gold')


# ============================================================== 15. Radio Time Signal Station
def hz_radio_time_station():
    cv = Canvas(71115)
    cv.fill(vgrad('#3a7ac8', '#cfe6f4', 0.0, 0.84))
    K.hills(cv, 0.82, '#6a8a4a', amp=0.02)
    cv.over(vgrad('#6a8a4a', '#3a5a2a', 0.83, 1.0), band(0.84, 1.1))
    # three tall lattice masts with red beacons
    for (x, h) in ((0.20, 0.50), (0.80, 0.50), (0.50, 0.58)):
        m = lattice(x, 0.86, h, wb=0.14, wt=0.03, n=6, lw=mw(0.014, 0.005))
        cv.shape(m, '#5a6470', bevel=0, shadow=0.3, outline=0.45, ow=mw(0.008, 0.003))
        cv.over('#d8282a', m * union(band(0.86 - h * 0.62, 0.86 - h * 0.52), band(0.86 - h * 0.92, 0.86 - h * 0.82)) * 0.9)
        glowdot(cv, x, 0.86 - h - 0.012, mw(0.018, 0.007), '#ff4a3a', g=2.0, strength=1.0)
    cv.over('#2a3038', lines([((0.20, 0.36), (0.50, 0.29)), ((0.80, 0.36), (0.50, 0.29))], mw(0.007, 0.002)) * 0.6)
    # the signal arcs rising, and the small clock face within them
    cx, cy = 0.50, 0.25
    arcs = Z()
    for r in (0.13, 0.20, 0.27):
        arcs = union(arcs, arc(cx, cy + 0.02, r, r * 0.85, 205, 335, mw(0.022, 0.009)))
    cv.glow(arcs, '#ff6a50', 0.02, 0.6)
    cv.shape(arcs, '#e8302a', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.5)
    dial(cv, cx, cy - 0.055, 0.085, face='#ffffff', bezel='#2a2e34', bw=0.16, ticks=12, minor=0, tick='#1a1a1e', tw=0.11,
         hands=((60, 0.55, 0.16), (0, 0.82, 0.12)), handc='#1a1a1e', sh=0.3, glass=0.2, pin='#d8282a')
    # the transmitter hut
    cv.shape(rect(0.33, 0.78, 0.66, 0.90), '#d8d8d4', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.6)
    cv.shape(rect(0.31, 0.765, 0.68, 0.79), '#5a6470', bevel=0.006, gloss=0.3, shadow=0.25, outline=0.6)
    for x in (0.39, 0.60):
        cv.shape(rect(x - 0.025, 0.81, x + 0.025, 0.85), '#ffe8a0', bevel=0.004, gloss=0.5, shadow=0, outline=0.45)
    return fin(cv, 'steel')


# ============================================================== 16. Teddington Caesium Clock (World Wonder)
def _beam_tube(cv, x0, x1, cy, r, atoms=True, ghost=False):
    """The caesium beam tube: a long polished cylinder with flanges, magnets, the microwave cavity on top, and a
    window along it through which the blue beam of atoms is seen."""
    ow = mw(0.01, 0.004)
    steel = vgrad('#9aa2aa', '#3a4048', cy - r, cy + r)
    tube = rrect(x0, cy - r, x1, cy + r, r * 0.4)
    cv.shape(tube, steel, bevel=r * 0.6, gloss=0.6, shadow=0.4, outline=0.65, ow=ow)
    cv.add('#ffffff', tube * np.clip(1 - np.abs(YN - (cy - r * 0.45)) / (r * 0.18), 0, 1) * 0.45)
    L = x1 - x0
    # magnets (dark blocks) and the cavity's U-shaped waveguide
    for f in (0.24, 0.76):
        x = x0 + L * f
        cv.shape(rrect(x - L * 0.06, cy - r * 1.45, x + L * 0.06, cy + r * 1.45, r * 0.2), vgrad('#3a4a6a', '#141a26', cy - r * 1.45, cy + r * 1.45), bevel=r * 0.3, gloss=0.4, shadow=0.35, outline=0.65, ow=ow)
    xa, xb = x0 + L * 0.40, x0 + L * 0.60
    wg = union(rect(xa - L * 0.02, cy - r * 2.3, xa + L * 0.02, cy - r * 0.6), rect(xb - L * 0.02, cy - r * 2.3, xb + L * 0.02, cy - r * 0.6),
               rect(xa - L * 0.02, cy - r * 2.5, xb + L * 0.02, cy - r * 2.1))
    cv.shape(wg, '#c87a3a', bevel=r * 0.15, gloss=0.6, shadow=0.35, outline=0.65, ow=ow)
    fl = Z()
    for f in (0.0, 0.12, 0.36, 0.5, 0.64, 0.88, 1.0):
        x = x0 + L * f
        fl = union(fl, rrect(x - L * 0.012, cy - r * 1.15, x + L * 0.012, cy + r * 1.15, r * 0.1))
    cv.shape(fl, '#c8ced6', bevel=r * 0.1, gloss=0.6, shadow=0.25, outline=0.6, ow=ow)
    # the window and the beam of atoms
    win = rrect(x0 + L * 0.04, cy - r * 0.32, x1 - L * 0.04, cy + r * 0.32, r * 0.15)
    win = sub(win, fl)
    if not ghost:
        cv.shape(win, '#0a1220', bevel=r * 0.05, depth=-1, gloss=0, shadow=0, outline=0.45, ow=ow)
    if atoms:
        bm = rect(x0 + L * 0.02, cy - r * 0.08, x1 - L * 0.02, cy + r * 0.08, soft=2.0)
        cv.glow(bm, '#3ad8ff', r * 0.6, 0.9 if not ghost else 0.6)
        cv.add('#7af0ff', bm * (win if not ghost else 1.0) * 0.8)
        rng = cv.rng
        n = 24 if ICON else 120
        es = [(x0 + L * (0.03 + 0.94 * rng.random()), cy + r * 0.12 * (rng.random() - 0.5) * (1 if not ghost else 3), mw(0.012, 0.0035), mw(0.012, 0.0035)) for _ in range(n)]
        dots = ells(es, soft=1.0)
        cv.glow(dots, '#5ae8ff', mw(0.01, 0.006), 0.8)
        cv.add('#e8ffff', dots * (win if not ghost else 1.0))
    return tube


def hz_teddington_caesium_clock():
    cv = Canvas(71116)
    if ICON:
        cv.fill(vgrad('#e8e2cc', '#bcb49a', 0.0, 0.66))
        cv.over(vgrad('#5a6a5a', '#3a463a', 0.66, 1.0), band(0.66, 1.1))
        cv.shape(rect(0.03, 0.68, 0.97, 0.75), woodgrain(cv.rng, '#6a4a2a', 40, 0), bevel=0.012, gloss=0.35, shadow=0.45, outline=0.65)
        for x in (0.16, 0.84):
            cv.shape(rect(x - 0.025, 0.75, x + 0.025, 0.95), '#4a3a28', bevel=0.008, gloss=0.3, shadow=0.35, outline=0.6)
        for x in (0.30, 0.70):
            cv.shape(poly([(x - 0.06, 0.68), (x + 0.06, 0.68), (x + 0.03, 0.58), (x - 0.03, 0.58)]), '#5a5e66', bevel=0.01, gloss=0.3, shadow=0.35, outline=0.6)
        _beam_tube(cv, 0.08, 0.80, 0.50, 0.075)
        # the dial at one end
        cv.shape(rect(0.80, 0.42, 0.87, 0.58), '#6a7078', bevel=0.012, gloss=0.4, shadow=0.35, outline=0.6)
        cv.shape(rect(0.80, 0.37, 0.92, 0.42), '#5a6068', bevel=0.008, gloss=0.4, shadow=0.3, outline=0.6)
        dial(cv, 0.80, 0.27, 0.12, face='#f6f4ec', bezel='#2a2e34', bw=0.16, ticks=12, minor=0, tick='#1a1a1e', tw=0.1,
             hands=((40, 0.82, 0.1),), handc='#d8282a', sh=0.35, glass=0.25, pin='#1a1a1e')
        return fin(cv, 'gold', 'gold')
    _ted_lab(cv)
    return fin(cv, 'gold', 'gold')


def valve_rack(cv, x0, x1, y0, y1, rng):
    ow = 0.004
    cv.shape(rect(x0, y0, x1, y1), vgrad('#7a8078', '#4a504a', y0, y1), bevel=0.01, gloss=0.3, shadow=0.45, outline=0.65, ow=ow)
    rows = int((y1 - y0) / 0.11)
    for i in range(rows):
        ya = y0 + 0.02 + i * 0.11
        cv.shape(rect(x0 + 0.012, ya, x1 - 0.012, ya + 0.095), '#8a9088', bevel=0.006, gloss=0.3, shadow=0.15, outline=0.5, ow=ow)
        kind = (i + int(x0 * 10)) % 3
        if kind == 0:
            for k, x in enumerate(np.linspace(x0 + 0.035, x1 - 0.035, max(2, int((x1 - x0) / 0.04)))):
                tm = union(rect(x - 0.009, ya + 0.03, x + 0.009, ya + 0.08), ell(x, ya + 0.03, 0.009, 0.01))
                cv.shape(tm, '#c8c0b0', bevel=0.003, gloss=0.8, shadow=0, outline=0.4, ow=0.003)
                cv.glow(ell(x, ya + 0.06, 0.006, 0.012), '#ff8a20', 0.012, 0.9)
                cv.add('#ffb050', ell(x, ya + 0.06, 0.005, 0.01) * 0.9)
        else:
            for x in np.linspace(x0 + 0.05, x1 - 0.05, max(1, int((x1 - x0) / 0.08))):
                dial(cv, x, ya + 0.045, 0.034, face='#f2ead2', bezel='#1e1e22', bw=0.14, ticks=0, minor=0, tick='#1a1a1a',
                     hands=((-40 + 80 * rng.random(), 0.8, 0.06),), handc='#1a1a1a', sh=0.2, glass=0.2, pin=None, tl=(0.7, 0.9))
                cv.add('#ffd890', ell(x, ya + 0.045, 0.028) * 0.15)
                for k in range(2):
                    cv.shape(ell(x - 0.022 + k * 0.044, ya + 0.085, 0.006), '#1e1e22', bevel=0.002, gloss=0.5, shadow=0, outline=0.4, ow=0.003)


def _ted_lab(cv):
    rng = cv.rng
    # cream walls, a green dado, linoleum floor, a tall window at the left
    cv.fill(vgrad('#efe8d0', '#d8ceae', 0.0, 0.62))
    cv.over(vgrad('#6a8068', '#4a5e4a', 0.6, 0.8), band(0.60, 0.80))
    cv.shape(band(0.595, 0.61), '#3a4a3a', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.4, ow=0.003)
    cv.over(vgrad('#8a6a50', '#5a4434', 0.8, 1.0), band(0.80, 1.1))
    cv.mul(lines([((XMIN - 0.1, y), (XMAX + 0.1, y)) for y in (0.84, 0.9, 0.97)] + [((0.5 + k * 0.06, 0.8), (0.5 + k * 0.22, 1.0)) for k in range(-14, 15)], 0.002) * band(0.8, 1.1), 0.15)
    wx = XMIN + 0.13 if WIDE else 0.03
    cv.shape(rect(wx - 0.1, 0.06, wx + 0.1, 0.56), '#e8e4d8', bevel=0.008, gloss=0.3, shadow=0.3, outline=0.55, ow=0.004)
    cv.over(vgrad('#a8c8e8', '#e0ecf4', 0.07, 0.55), rect(wx - 0.085, 0.075, wx + 0.085, 0.545))
    cv.over('#e8e4d8', union(rect(wx - 0.004, 0.07, wx + 0.004, 0.55), *[rect(wx - 0.09, y - 0.004, wx + 0.09, y + 0.004) for y in (0.19, 0.31, 0.43)]))
    cv.add('#fff8e0', poly([(wx - 0.08, 0.07), (wx + 0.09, 0.07), (wx + 0.6, 0.98), (wx + 0.1, 0.98)], soft=14) * 0.12)
    # the wall of quartz clocks at the back
    for i, x in enumerate(np.arange(0.12, 0.84, 0.12)):
        cv.shape(rect(x - 0.05, 0.10, x + 0.05, 0.42), vgrad('#5a6268', '#3a4046', 0.1, 0.42), bevel=0.008, gloss=0.3, shadow=0.4, outline=0.6, ow=0.004)
        dial(cv, x, 0.18, 0.04, face='#f6f2e4', bezel='#1a1a1e', bw=0.12, ticks=12, minor=60, tick='#1a1a1e', tw=0.08,
             hands=((30 * i + 10, 0.55, 0.12), (75 * i + 5, 0.82, 0.08)), handc='#1a1a1e', sh=0.25, glass=0.25, pin='#1a1a1e')
        for k in range(3):
            glowdot(cv, x - 0.025 + k * 0.025, 0.26, 0.005, ('#7af07a', '#ffb040', '#7af07a')[k], g=2.5, strength=0.7)
        cv.shape(rect(x - 0.03, 0.30, x + 0.03, 0.38), '#4a5258', bevel=0.004, depth=-1, gloss=0, shadow=0, outline=0.4, ow=0.003)
    # racks of valve electronics to the right
    valve_rack(cv, 0.86, 1.06, 0.12, 0.80, rng)
    if WIDE:
        valve_rack(cv, 1.07, 1.24, 0.16, 0.80, rng)
    # the beam tube on its trestles
    for x in (0.12, 0.40, 0.68):
        tr = union(line([(x - 0.05, 0.86), (x, 0.58)], 0.012), line([(x + 0.05, 0.86), (x, 0.58)], 0.012), rect(x - 0.035, 0.7, x + 0.035, 0.71))
        cv.shape(tr, '#4a4e54', bevel=0.004, gloss=0.3, shadow=0.35, outline=0.55, ow=0.004)
    cv.shape(rect(0.30, 0.68, 0.38, 0.80), '#5a6068', bevel=0.008, gloss=0.4, shadow=0.35, outline=0.55, ow=0.004)
    cv.shape(ell(0.34, 0.68, 0.04, 0.012), '#7a8088', bevel=0.004, gloss=0.4, shadow=0, outline=0.5, ow=0.004)
    cv.shape(line([(0.34, 0.68), (0.34, 0.58)], 0.012), '#7a8088', bevel=0.004, gloss=0.5, shadow=0.2, outline=0.5, ow=0.004)
    _beam_tube(cv, -0.05, 0.80, 0.53, 0.045)
    # the ghostly stream of atoms flying through the tube and on
    _beam_tube_ghost(cv, -0.05, 0.80, 0.53, 0.045)
    # control panel at the left end, and the pen recorder on a trolley to the right
    cv.shape(rect(-0.2, 0.42, -0.06, 0.86), vgrad('#6a7068', '#4a5048', 0.42, 0.86), bevel=0.008, gloss=0.3, shadow=0.4, outline=0.6, ow=0.004)
    dial(cv, -0.13, 0.49, 0.04, face='#f2ead2', bezel='#1e1e22', bw=0.14, ticks=0, minor=0, tick='#1a1a1a', hands=((20, 0.8, 0.06),), handc='#1a1a1a', sh=0.2, glass=0.2, pin=None)
    dial(cv, -0.13, 0.60, 0.04, face='#f2ead2', bezel='#1e1e22', bw=0.14, ticks=0, minor=0, tick='#1a1a1a', hands=((-25, 0.8, 0.06),), handc='#1a1a1a', sh=0.2, glass=0.2, pin=None)
    for (x, y) in ((-0.17, 0.73), (-0.09, 0.73)):
        cv.shape(ell(x, y, 0.018), '#1e1e22', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.5, ow=0.004)
        cv.over('#d8d8d8', line([(x, y), (x, y - 0.012)], 0.003))
    tx = 0.84
    cv.shape(rect(tx - 0.12, 0.70, tx + 0.12, 0.74), '#5a5e66', bevel=0.006, gloss=0.4, shadow=0.4, outline=0.6, ow=0.004)
    for x in (tx - 0.1, tx + 0.1):
        cv.shape(rect(x - 0.008, 0.74, x + 0.008, 0.92), '#4a4e54', bevel=0.003, gloss=0.3, shadow=0.3, outline=0.5, ow=0.003)
    cv.shape(rect(tx - 0.1, 0.56, tx + 0.1, 0.70), vgrad('#7a7e86', '#4a4e56', 0.56, 0.7), bevel=0.01, gloss=0.4, shadow=0.35, outline=0.6, ow=0.004)
    paper = rect(tx - 0.085, 0.575, tx + 0.085, 0.665)
    cv.shape(paper, '#fbf8ee', bevel=0.003, gloss=0.2, shadow=0, outline=0.45, ow=0.003)
    cv.over('#c8d8c8', lines([((tx - 0.085, y), (tx + 0.085, y)) for y in np.arange(0.585, 0.665, 0.012)] + [((x, 0.575), (x, 0.665)) for x in np.arange(tx - 0.08, tx + 0.085, 0.02)], 0.0012) * paper)
    tr_ = []
    for t in np.linspace(0, 1, 120):
        x = tx - 0.08 + 0.16 * t
        y = 0.652 - 0.002 * math.sin(t * 40) * (rng.random() + 0.5) - 0.07 * math.exp(-((t - 0.55) / 0.035) ** 2)
        tr_.append((x, y))
    cv.over('#c81e2a', line(tr_, 0.0028) * paper)
    # the two scientists
    s = 0.40
    x, b = 0.08, 0.98
    _, hc, hr = standing(cv, x, b, s, -1, '#6a5a48', skin='#eac4a0', legc='#3a3a40',
                         arms=([(x + 0.02, b - s * 0.5), (x - 0.02, b - s * 0.42)], [(x - 0.07, b - s * 0.57), (x - 0.155, b - s * 0.615)]),
                         expr='calm', hair='short', hairc='#3a2a1a', look=(-1, -0.2))
    tie(cv, hc, hr, s, d=-1)
    glasses(cv, hc[0], hc[1], hr, d=-1, kind='horn')
    x, b = 0.58, 0.99
    _, hc, hr = standing(cv, x, b, s, -1, '#3a4250', skin='#e4b890', legc='#2a2e36',
                         arms=([(x + 0.03, b - s * 0.5), (x + 0.0, b - s * 0.42)], [(x - 0.05, b - s * 0.55), (x - 0.06, b - s * 0.63)]),
                         expr='calm', hair='short', hairc='#8a8680', look=(-0.6, -1), tilt=12)
    tie(cv, hc, hr, s, col='#2a3a6a', d=-1)
    cb = rect(x - 0.075, b - s * 0.70, x - 0.03, b - s * 0.58)
    cv.shape(cb, '#a87a48', bevel=0.003, gloss=0.3, shadow=0.25, outline=0.5, ow=0.003)
    cv.over('#fbf8ee', rect(x - 0.07, b - s * 0.69, x - 0.035, b - s * 0.59))
    cv.over('#8a8a90', lines([((x - 0.066, b - s * 0.68 + k * 0.01), (x - 0.04, b - s * 0.68 + k * 0.01)) for k in range(4)], 0.0012))


def _beam_tube_ghost(cv, x0, x1, cy, r):
    """The ghostly stream of tiny blue atoms drawn flying through the tube and out of its end."""
    rng = cv.rng
    es = []
    for _ in range(140):
        t = rng.random()
        es.append((x0 + (x1 - x0 + 0.12) * t, cy + (rng.random() - 0.5) * r * 0.5 * (1 + 2.5 * max(0.0, t - 0.85)), 0.0035, 0.0035))
    dots = ells(es, soft=1.0)
    cv.glow(dots, '#4ae0ff', 0.008, 0.9)
    cv.add('#d8ffff', dots * 0.9)
    cv.add('#3ad8ff', blur(rect(x0, cy - r * 0.1, x1 + 0.1, cy + r * 0.1), 0.01) * 0.45)
    sw = Z()
    for k in range(5):
        x = x1 + 0.02 + k * 0.025
        sw = union(sw, arc(x, cy, 0.01 + k * 0.004, 0.02 + k * 0.01, -50, 50, 0.002))
    cv.add('#8af0ff', sw * 0.5)


ICONS = {
    'hz_tech_water_clocks': hz_tech_water_clocks,
    'hz_tech_pendulum_clock': hz_tech_pendulum_clock,
    'hz_tech_marine_chronometer': hz_tech_marine_chronometer,
    'hz_tech_standard_time': hz_tech_standard_time,
    'hz_tech_atomic_timekeeping': hz_tech_atomic_timekeeping,
    'hz_water_masters_clock': hz_water_masters_clock,
    'hz_clockmakers_workshop': hz_clockmakers_workshop,
    'hz_strasbourg_astronomical_clock': hz_strasbourg_astronomical_clock,
    'hz_harbor_time_ball': hz_harbor_time_ball,
    'hz_clockmakers_company': hz_clockmakers_company,
    'hz_ctesibius_water_clock': hz_ctesibius_water_clock,
    'hz_factory_time_clock': hz_factory_time_clock,
    'hz_time_service_office': hz_time_service_office,
    'hz_royal_observatory_greenwich': hz_royal_observatory_greenwich,
    'hz_radio_time_station': hz_radio_time_station,
    'hz_teddington_caesium_clock': hz_teddington_caesium_clock,
}

SPLASH_IDS = ['hz_strasbourg_astronomical_clock', 'hz_clockmakers_company', 'hz_ctesibius_water_clock',
              'hz_royal_observatory_greenwich', 'hz_teddington_caesium_clock']

def _contact_sheets(keys):
    """Contact sheets out/r7_tk_<mode>[_n].png of ALL rendered scenes of this module (at most 15 icons / 9 splashes
    per sheet), built from the files in out/ (so a partial re-render still gives a complete sheet)."""
    from PIL import Image, ImageDraw
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, 'out')
    paths = []
    if MODE == 'splash':
        per, cols, cw, ch, sub_ = 9, 3, 488, 340, 'splash'
    else:
        per, cols, cw, ch, sub_ = 15, 5, 200, 214, 'big'
    keys = [k for k in keys if os.path.exists(os.path.join(out, sub_, k + '.png'))]
    for si in range(0, len(keys), per):
        chunk = keys[si:si + per]
        rows = (len(chunk) + cols - 1) // cols
        sh = Image.new('RGB', (cols * cw + 8, rows * ch + 8), (40, 40, 44))
        d = ImageDraw.Draw(sh)
        for i, k in enumerate(chunk):
            x, y = 8 + (i % cols) * cw, 8 + (i // cols) * ch
            im = Image.open(os.path.join(out, sub_, k + '.png')).convert('RGB')
            if MODE == 'splash':
                im = im.resize((480, 320), Image.LANCZOS)
            sh.paste(im, (x, y))
            if MODE != 'splash':                                      # the true 64 px icon in the corner
                small = Image.open(os.path.join(out, 'png', k + '.png')).convert('RGB')
                sh.paste(small, (x + 126, y + 126))
            d.text((x, y + ch - 18), k[:44], fill=(220, 220, 220))
        p = os.path.join(out, 'r7_tk_%s%s.png' % (MODE, '' if len(keys) <= per else '_%d' % (si // per + 1)))
        sh.save(p)
        paths.append(p)
    return paths


if __name__ == '__main__':
    from sheet import run
    keys = [k for k in sys.argv[1:] if k in ICONS] or (SPLASH_IDS if MODE == 'splash' else list(ICONS))
    procs = int(os.environ.get('TK_PROCS', '2' if MODE == 'splash' else '4'))
    todo = list(keys)
    for attempt in range(4):              # the machine is shared: retry scenes that died of a memory peak
        errs = run('icons_r7_tk', 'r7_tk_tmp_' + MODE, keys=todo, procs=procs)
        todo = [k for k, e in errs]
        if not todo:
            break
        procs = 1
    for p in _contact_sheets(SPLASH_IDS if MODE == 'splash' else list(ICONS)):
        print('SHEET', p)
    print('FAILED' if todo else 'ALL OK', todo)
