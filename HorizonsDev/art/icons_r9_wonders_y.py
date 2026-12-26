"""Horizons round 9 "Firmament", batch BY "Wonders II": painter wonders_y.

18 World Wonders of the Transhuman era, each ONE scene function rendered as a 64 px icon and as a 720 x 480 splash,
finished with fin(cv, 'gold', 'gold'). Most are real proposals (Forward's Starwisp and Fresnel lens, Pearson's lunar
elevator, Dyson's Astrochicken, Solem's Medusa, Project Longshot, MacNeal's heliogyro, the Rochester rubble-pile
cylinder, Zubrin and McKay's polar mirror, Armstrong and Sandberg's Mercury): painted as proposed.

Scene list (one shape, two colours) - neighbours in ICONS order differ in both:
 1 rubble-pile cylinder  woven cylinder eating a lump      charcoal / silver (+ warm open end)
 2 transit of Earth      blazing disc with two black dots  yellow-white / black (+ rust limb)
 3 sleepers' trust       row of tall frosted cylinders     ice blue / amber
 4 heliogyro fleet       twelve-bladed rotor               silver / gold on black
 5 daisyworld habitat    round window, patchwork inside    black / white / green
 6 lunar elevator        hair-thin vertical cable          moon grey / deep blue
 7 astrochicken          cracked egg with leaf wings       pearl / leaf green
 8 project longshot      long probe on a diagonal          steel / violet
 9 callisto expedition   domes under a banded giant        dark grey / ochre
10 voyager rendezvous    dish-and-booms in a searchlight   white / gold on black
11 tribunal of minds     level balance, figure vs brain    bronze / cyan
12 starwisp              glinting hexagonal mesh           silver / violet
13 mercury quarry        grey planet, glowing trench       grey / orange
14 earth embassy         wheel station over blue Earth     blue / white (+ gold hub)
15 great fresnel lens    ring-zoned disc, gold beam        pale grey / gold
16 medusa                jellyfish sail on cables          deep blue / white
17 martian polar mirror  mirror beaming onto a red pole    rust / silver
18 lightcast terminal    ring firing a beam with a figure  white / gold on deep blue

Render (from HZ\\art): python icons_r9_wonders_y.py [ids]   /   PAINT_MODE=splash python icons_r9_wonders_y.py [ids]
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_fw_a import rects, lines, ells, polys, glowdot, fig, bez, blade
from icons_r3_ow_a import drum
import icons_r3_oh as OH
from icons_r6_outbound import mw, rotf, starfield, milkyway, sunstar, orb, rock_field, lump, human, voyager, _sun_disc

ICON = (MODE == 'icon')


# ============================================================== helpers
def taper(x0, y0, x1, y1, w0, w1, soft=1.0):
    """Quad from (x0, y0) of width w0 to (x1, y1) of width w1 (beams, shafts, blades)."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    return poly([(x0 + nx * w0 / 2, y0 + ny * w0 / 2), (x1 + nx * w1 / 2, y1 + ny * w1 / 2),
                 (x1 - nx * w1 / 2, y1 - ny * w1 / 2), (x0 - nx * w0 / 2, y0 - ny * w0 / 2)], soft)


def rim_of(m, dx=0.004, dy=0.004):
    return np.clip(m - shift(m, dx, dy), 0, 1)


def earth_field(cv, r):
    rng = cv.rng
    sc = 2.6 / max(r, 0.03)
    ef = full3('#2a62b8')
    lm = np.clip((noise(rng, sc, 4) - 0.55) * 7, 0, 1)
    ef = ef * (1 - lm[..., None]) + C('#6f8a48') * lm[..., None]
    cm = np.clip((noise(rng, sc * 1.7, 4) - 0.52) * 4, 0, 1) * 0.9
    ef = ef * (1 - cm[..., None]) + C('#ffffff') * cm[..., None]
    return ef


def earth(cv, cx, cy, r, light=(-0.6, -0.4, 0.6), amb=0.03):
    return orb(cv, cx, cy, r, earth_field(cv, r), light=light, amb=amb, gamma=0.8, atmo='#8fc8ff', atmo_s=0.8)


def lcoords(cx, cy, ang, k=1.0):
    """Per-pixel coordinates in a frame rotated by ang (CCW) with the v axis foreshortened by k (a tilted disc)."""
    u, v = OH.local(cx, cy, ang)
    return u, v / k


def couch(cv, x, base, s, d=1, col='#d8c8a8', body='#6a7a9a', up=0.0, skin='#c89a74', glow=None):
    """A reclining travel couch with a person on it (up = 0 lying, 1 sitting up)."""
    cm = union(rrect(x - s * 0.5, base - s * 0.14, x + s * 0.5, base, s * 0.05),
               poly([(x + d * s * 0.30, base - s * 0.12), (x + d * s * 0.52, base - s * 0.34), (x + d * s * 0.60, base - s * 0.30),
                     (x + d * s * 0.46, base - s * 0.08)]))
    cv.shape(cm, col, bevel=max(0.003, s * 0.04), gloss=0.4, shadow=0.25, outline=0.5, ow=mw(0.008, 0.004))
    hx = x + d * s * (0.40 - 0.10 * up)
    hy = base - s * (0.30 + 0.10 * up)
    tor = taper(x - d * s * 0.36, base - s * 0.18, hx - d * s * 0.06, hy + s * 0.10, s * 0.13, s * 0.15)
    cv.shape(tor, body, bevel=max(0.003, s * 0.04), gloss=0.2, shadow=0, outline=0.45, ow=mw(0.006, 0.003))
    cv.shape(ell(hx, hy, s * 0.075), skin, bevel=0.003, gloss=0.2, shadow=0, outline=0.45, ow=mw(0.006, 0.003))
    if glow:
        cv.glow(ell(hx, hy, s * 0.1), glow, s * 0.2, 0.5)


# ============================================================== 1. The Rubble-Pile Cylinder
def hz_rubble_pile_cylinder():
    cv = Canvas(90101)
    cv.fill(vgrad('#07060a', '#151010'))
    starfield(cv, mw(26, 110), 0.75, big=mw(0, 3))
    if ICON:
        sunstar(cv, 0.90, 0.10, 0.010, spikes=4, slen=0.09, halo=4)
        for (x, y, r, sd) in ((0.84, 0.84, 0.05, 3), (0.12, 0.40, 0.025, 4), (0.20, 0.88, 0.03, 6)):
            lump(cv, x, y, r, '#5a4c40', seed=sd, rim=0.5)
        cx, cy, ang, L, R, e = 0.62, 0.45, 24, 0.44, 0.150, 0.062
    else:
        sunstar(cv, 1.16, 0.10, 0.006, spikes=4, slen=0.08, halo=5)
        for (x, y, r, sd) in ((-0.16, 0.30, 0.075, 3), (-0.04, 0.17, 0.04, 4), (-0.21, 0.60, 0.05, 5), (-0.07, 0.82, 0.095, 6),
                              (0.08, 0.08, 0.025, 7), (0.13, 0.92, 0.03, 8), (1.19, 0.86, 0.04, 9), (0.92, 0.93, 0.025, 10),
                              (0.06, 0.58, 0.022, 11)):
            lump(cv, x, y, r, '#5a4c40', seed=sd, rim=0.5)
        cx, cy, ang, L, R, e = 0.47, 0.53, 15, 0.84, 0.19, 0.075
    f = OH.T(cx, cy, ang)
    if not ICON:
        # the asteroid at the back end, half wrapped by the sleeve
        ax, ay = f(-L / 2 - R * 0.55, R * 0.05)
        am = lump(cv, ax, ay, R * 1.45, '#5a524a', light=(-0.8, -0.4), seed=21, rim=0.7)
    d = drum(cv, cx, cy, R, L, e, ang, '#c9cdd3', amb=0.20, spec=0.45, cap=False)
    lx, ly = d['lx'], d['ly']
    cell = mw(0.034, 0.016)
    kk = 2 * math.pi / cell
    vv = ly - cy
    w1 = np.clip(1 - np.abs(np.sin((lx + vv) * kk / 2)) / 0.22, 0, 1)
    w2 = np.clip(1 - np.abs(np.sin((lx - vv) * kk / 2)) / 0.22, 0, 1)
    weave = np.maximum(w1, w2)
    cv.mul(weave * d['side'], 0.30)
    cv.add('#ffffff', w1 * w2 * d['side'] * 0.25)
    if ICON:
        # spin streaks round the turning cylinder
        for t in (0.45, 0.78):
            xt = d['x0'] + L * t
            sm = rot(arc(xt, cy, e * 1.6, R * 1.30, 100, 262, 0.011), ang, cx, cy)
            cv.glow(sm, '#9fc0ff', 0.012, 0.5)
            cv.add('#e8f0ff', sm * 0.75)
        # a large, light rubble pile seated in the open back end of the bag, the sleeve drawn over its near half
        ax, ay = f(-L / 2 + 0.005, 0.01)
        am = lump(cv, ax, ay, 0.205, '#9c8e7c', light=(-0.8, -0.5), seed=21, rim=0.8)
        rk = np.clip((noise(cv.rng, 30, 2) - 0.55) * 4, 0, 1) * am
        cv.mul(rk, 0.35)
        sleeve = am * OH.smooth(lx, d['x0'] - 0.035, d['x0'] + 0.02)
        cv.over('#d4d8de', sleeve * 0.45)
        cv.mul(weave * sleeve, 0.40)
        cv.add('#ffffff', w1 * w2 * sleeve * 0.35)
        hem = am * np.clip(1 - np.abs(lx - (d['x0'] - 0.035)) / 0.011, 0, 1)
        cv.over('#f2f4f8', hem * 0.9)
    else:
        sleeve = am * OH.smooth(lx, d['x0'] - R * 0.55, d['x0'] - R * 0.25)
        cv.over('#aeb2b8', sleeve * 0.78)
        cv.mul(weave * sleeve, 0.3)
        hem = am * np.clip(1 - np.abs(lx - (d['x0'] - R * 0.42)) / mw(0.012, 0.006), 0, 1)
        cv.over('#eef0f4', hem * 0.85)
    R_ = lambda m: rot(m, ang, cx, cy)
    if not ICON:
        t0, t1 = 0.36, 0.62
        bm = d['strip'](t0, t1)
        v = np.clip((ly - cy) / R, -1, 1)
        rub = bm * OH.smooth(np.abs(v), 0.78, 0.80)
        ins = bm * (1 - OH.smooth(np.abs(v), 0.78, 0.80))
        q = (v + 0.8) * 5.5
        stripe = (np.floor(q) % 2)[..., None]
        col = full3('#5f8f3c') * (1 - stripe) + C('#93ae4c') * stripe
        tn = noise(cv.rng, 40, 2)
        col = col * (0.8 + 0.4 * tn[..., None])
        terr = np.clip(1 - np.abs(q - np.round(q)) / 0.16, 0, 1)
        col = col * (1 - 0.45 * terr[..., None]) + C('#e8d0a0') * (0.35 * terr[..., None])
        curv = (0.55 + 0.45 * np.sqrt(np.clip(1 - (v / 0.8) ** 2, 0, 1)))[..., None]
        col = col * curv * vgrad('#fff0c8', '#c89a60', cy - R, cy + R)
        cv.over(np.clip(col, 0, 1), ins)
        pts = []
        rr = np.random.default_rng(77)
        for _ in range(60):
            u = -L / 2 + L * (t0 + 0.04 + (t1 - t0 - 0.08) * rr.random())
            vq = (np.round(rr.random() * 8) / 5.5 - 0.8 + 0.09) * R
            x, y = f(u, -vq)
            pts.append((x, y, 0.0028))
        lm = OH.dots(pts) * ins
        cv.glow(lm, '#ffb040', 0.008, 0.9)
        cv.add('#fff0c0', lm)
        rcol = full3('#6a5a48') * (0.65 + 0.7 * noise(cv.rng, 140, 2))[..., None]
        cv.over(np.clip(rcol, 0, 1), rub)
        for t in (t0, t1):
            h = d['hoop'](t, 0.010)
            cv.over('#5a4a3a', h * 0.95)
            cv.add('#ffffff', d['hoop'](t + 0.006, 0.003) * 0.4)
        cv.add('#ffffff', rim_of(rub, 0.0, 0.003) * 0.15)
    # the open end: silver rim, packed rubble, the lit inside
    x1 = d['x1']
    rimm = R_(ell(x1, cy, e, R))
    cv.shape(rimm, '#d6dade', bevel=mw(0.012, 0.007), gloss=0.5, shadow=0, outline=0.6, ow=mw(0.008, 0.004))
    rub2 = R_(ell(x1, cy, e * 0.86, R * 0.88))
    rcol = full3('#6a5a48') * (0.6 + 0.8 * noise(cv.rng, mw(60, 140), 2))[..., None]
    cv.over(np.clip(rcol, 0, 1), rub2)
    inn = R_(ell(x1 + e * 0.06, cy, e * 0.66, R * 0.70))
    ix, iy = f(L / 2 + e * 0.06, 0)
    cv.over(rgrad(ix, iy, R * 0.72, '#ffe6a8', '#6a3c18'), inn)
    grn = np.clip((noise(cv.rng, mw(40, 90), 2) - 0.48) * 4, 0, 1) * inn
    cv.over('#5a8a3a', grn * 0.55)
    cv.glow(inn, '#ffb050', mw(0.03, 0.025), 0.6)
    if not ICON:
        # tugs nudge a loose rubble pile toward the open end
        rx_, ry_ = f(L / 2 + 0.15, -0.04)
        lump(cv, rx_, ry_, 0.07, '#4e443a', seed=31, rim=0.5)
        for (du, dv) in ((0.245, -0.085), (0.235, 0.015)):
            tx, ty = f(L / 2 + du, dv)
            tb = rot(rrect(tx - 0.022, ty - 0.012, tx + 0.022, ty + 0.012, 0.005), ang, tx, ty)
            ex, ey = f(L / 2 + du + 0.022, dv)
            OH.flare(cv, ex, ey, -ang, 0.07, 0.010, '#8fd0ff')
            cv.shape(tb, '#d8a040', bevel=0.006, gloss=0.5, shadow=0, outline=0.6, ow=0.004)
            cv.add('#ffffff', ell(tx - 0.008, ty - 0.004, 0.003) * 0.9)
    return fin(cv, 'gold', 'gold')


# ============================================================== 2. The Transit of Earth Expedition
def sun_face(cv, sx, sy, sr, filt=False):
    """The Sun's disc: blazing (icon) or seen through an amber solar filter (splash window)."""
    d = np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2)
    mu = np.sqrt(np.clip(1 - (d / sr) ** 2, 0, 1))
    gran = noise(cv.rng, mw(40, 90), 2)
    if filt:
        cv.add('#ff8a20', np.clip(1 - (d - sr) / (sr * 0.5), 0, 1) ** 3 * 0.35)
        col = C('#b84a08') * (1 - mu[..., None] ** 0.5) + C('#ffc860') * mu[..., None] ** 0.5
    else:
        cv.add('#ff9a30', np.clip(1 - (d - sr) / (sr * 0.9), 0, 1) ** 2.4 * 0.85)
        cv.add('#ffe080', np.clip(1 - (d - sr) / (sr * 0.3), 0, 1) ** 2 * 0.8)
        col = C('#ff9a18') * (1 - mu[..., None] ** 0.35) + C('#fff6c0') * mu[..., None] ** 0.35
    col = col * (0.96 + 0.08 * gran[..., None])
    cv.over(np.clip(col, 0, 1), ell(sx, sy, sr, soft=1.5))


def engraving(cv, x0, y0, x1, y1):
    """A sepia engraving of a Pacific beach observatory of 1769: tents, a round observatory tent, a palm."""
    W_, H_ = x1 - x0, y1 - y0
    cv.shape(rrect(x0 - 0.014, y0 - 0.014, x1 + 0.014, y1 + 0.014, 0.012), '#2c3038', bevel=0.006, gloss=0.4, shadow=0.35, outline=0.6)
    panel = rrect(x0, y0, x1, y1, 0.006)
    cv.over(rgrad((x0 + x1) / 2, (y0 + y1) / 2, W_ * 0.85, '#ead8ac', '#b4945c'), panel)
    ink = '#3a2614'
    hy = y0 + H_ * 0.48
    cv.over(ink, lines([((x0, y0 + H_ * (0.07 + 0.065 * i)), (x1, y0 + H_ * (0.07 + 0.065 * i))) for i in range(5)], 0.0012) * panel * 0.28)
    cv.over(ink, line([(x0, hy), (x1, hy)], 0.003) * panel * 0.85)
    waves = []
    for i in range(4):
        yy = hy + H_ * (0.05 + 0.05 * i)
        for j in range(5):
            xx = x0 + W_ * (0.08 + 0.2 * j + 0.07 * (i % 2))
            waves.append(((xx, yy), (xx + W_ * 0.05, yy - H_ * 0.012), (xx + W_ * 0.1, yy)))
    cv.over(ink, lines(waves, 0.0018) * panel * 0.6)
    beach = poly([(x0, y0 + H_ * 0.74), (x1, y0 + H_ * 0.62), (x1, y1 + 0.02), (x0, y1 + 0.02)]) * panel
    cv.over('#dcc490', beach)
    cv.over(ink, line([(x0, y0 + H_ * 0.74), (x1, y0 + H_ * 0.62)], 0.0025) * panel)
    cv.over(ink, lines([((x0 + W_ * (0.05 + 0.09 * i), y1), (x0 + W_ * (0.12 + 0.09 * i), y0 + H_ * 0.82)) for i in range(10)], 0.0012) * beach * 0.35)
    for (tx, s) in ((0.20, 1.0), (0.38, 0.8)):
        bx = x0 + W_ * tx
        by = y0 + H_ * (0.74 - 0.12 * tx)
        tent = poly([(bx - W_ * 0.08 * s, by), (bx, by - H_ * 0.20 * s), (bx + W_ * 0.08 * s, by)])
        cv.over('#efe0b8', tent * panel)
        cv.over(ink, rim_of(tent, 0.0015, 0.0015) * 2 * panel)
        cv.over(ink, line([(bx, by - H_ * 0.20 * s), (bx + W_ * 0.02 * s, by)], 0.0015) * panel * 0.8)
    ox, oy = x0 + W_ * 0.60, y0 + H_ * 0.66
    obs = union(rect(ox - W_ * 0.06, oy - H_ * 0.12, ox + W_ * 0.06, oy), poly([(ox - W_ * 0.075, oy - H_ * 0.12), (ox, oy - H_ * 0.26), (ox + W_ * 0.075, oy - H_ * 0.12)]))
    cv.over('#e6d4a6', obs * panel)
    cv.over(ink, rim_of(obs, 0.0015, 0.0015) * 2 * panel)
    cv.over(ink, lines([((ox - W_ * 0.06 + W_ * 0.02 * i, oy - H_ * 0.12), (ox - W_ * 0.06 + W_ * 0.02 * i, oy)) for i in range(7)], 0.001) * panel * 0.5)
    px, py = x0 + W_ * 0.84, y0 + H_ * 0.64
    trunk = bez((px, py), (px + W_ * 0.02, py - H_ * 0.2), (px - W_ * 0.04, py - H_ * 0.38))
    cv.over(ink, line(trunk, 0.004) * panel)
    tx_, ty_ = trunk[-1]
    fr = [bez((tx_, ty_), (tx_ + W_ * dx * 0.5, ty_ + H_ * dy * 0.2 - H_ * 0.05), (tx_ + W_ * dx, ty_ + H_ * dy)) for (dx, dy) in
          ((-0.12, 0.08), (0.12, 0.07), (-0.08, 0.13), (0.09, 0.13), (0.0, -0.05), (-0.13, -0.01), (0.13, -0.01))]
    cv.over(ink, lines(fr, 0.0025) * panel)
    cv.mul(rim_of(panel, -0.004, -0.004) + rim_of(panel, 0.004, 0.004), 0.3)


def hz_transit_of_earth_expedition():
    cv = Canvas(90102)
    if ICON:
        cv.fill(vgrad('#040203', '#140806'))
        starfield(cv, 18, 0.6, big=0)
        sun_face(cv, 0.56, 0.43, 0.30)
        cv.over('#000000', line([(0.24, 0.53), (0.86, 0.36)], 0.006, soft=1.0) * ell(0.56, 0.43, 0.30) * 0.12)
        cv.over('#060404', ell(0.47, 0.475, 0.050, soft=1.0))
        cv.over('#060404', ell(0.575, 0.448, 0.019, soft=1.0))
        K.limb(cv, 'mars', y=0.82, r=0.95, bands=[(-0.2, 0.3, '#9c4526', 0.45)])
        return fin(cv, 'gold', 'gold')
    # inside an observation gallery of a station orbiting Mars
    rng = cv.rng
    cv.fill(vgrad('#010102', '#040306'))
    starfield(cv, 90, 0.7, big=2)
    sx, sy, sr = 0.70, 0.27, 0.16
    sun_face(cv, sx, sy, sr, filt=True)
    cv.over('#0a0402', ell(sx - 0.055, sy + 0.022, 0.017, soft=1.0))
    cv.over('#0a0402', ell(sx - 0.026, sy + 0.012, 0.0065, soft=1.0))
    mars = rock_field(cv, 0.55, 1.62, 1.12, '#b8582e', mare=0.35, ncr=10, crater=0.4, dark='#7a3418')
    orb(cv, 0.55, 1.62, 1.12, mars, light=(0.3, -0.85, 0.35), amb=0.04, gamma=0.8, atmo='#ff9a6a', atmo_s=0.5)
    win = rrect(0.05, 0.05, 1.40, 0.62, 0.03)
    outside = cv.img.copy()
    # the gallery: walls, mullions, floor
    cv.fill(vgrad('#1a1c22', '#0c0d10'))
    fl = band(0.62, 1.1)
    cv.over(vgrad('#2a2420', '#14100e', 0.62, 1.0), fl)
    cv.img = cv.img * (1 - win[..., None]) + outside * win[..., None]
    cv.add('#ffb050', poly([(0.30, 0.62), (1.30, 0.62), (1.40, 1.0), (0.05, 1.0)], soft=12) * 0.10)
    mull = rects([(x - 0.008, 0.05, x + 0.008, 0.62) for x in (0.42, 0.80, 1.18)])
    cv.shape(union(mull, rim_of(win, 0.0, 0.0) * 0), '#30343c', bevel=0.006, gloss=0.3, shadow=0, outline=0.5, ow=0.004)
    cv.shape(np.clip(rrect(0.035, 0.035, 1.42, 0.64, 0.035) - win, 0, 1), '#3a3e46', bevel=0.012, gloss=0.4, shadow=0, outline=0.5, ow=0.004)
    cv.shape(band(0.62, 0.66), '#4a4e56', bevel=0.008, gloss=0.4, shadow=0.3, outline=0.5, ow=0.004)
    # the screen with Cook's observatory on the left wall
    engraving(cv, -0.21, 0.20, -0.03, 0.44)
    # telescopes and observers
    for (x, s) in ((0.24, 0.30), (0.56, 0.32), (0.92, 0.30), (1.16, 0.28)):
        X.telescope(cv, x, 0.86, s, col='#e6e6e2', ang=38)
    for (x, b, s, col) in ((0.36, 0.95, 0.28, '#4a5a7a'), (0.70, 0.96, 0.30, '#7a4a3a'), (1.04, 0.95, 0.27, '#3a6a5a'), (0.06, 0.97, 0.27, '#6a5a3a')):
        human(cv, x, b, s, d=1, body=col, back=True, hair='#2a1e16', arm=(150, 160) if x > 0.5 else 0, rim='#ffb860', rimdir=(0.004, 0.003), rimk=0.6)
    cv.add('#ffb050', rgrad(0.70, 0.30, 0.9, '#ffffff', '#000000')[..., 0] * band(0.62, 1.1) * 0.08)
    return fin(cv, 'gold', 'gold')


# ============================================================== 3. The Sleepers' Trust
def dewar(cv, cx, top, base, r, frost, col='#c4d6e6', k=0.26, ol=0.55, sh=0.3, plate=True, warm=0.0):
    body = union(rect(cx - r, top, cx + r, base), ell(cx, base, r, r * k))
    u = np.clip((XN - cx) / r, -1, 1)
    nz = np.sqrt(np.clip(1 - u * u, 0, 1))
    lam = np.clip(-0.45 * u + 0.78 * nz, 0, 1)
    hl = np.clip(1 - np.abs(u + 0.45) / 0.15, 0, 1) ** 2 * 0.45
    colr = np.clip(C(col) * (0.20 + 0.85 * lam)[..., None] + hl[..., None], 0, 1)
    if warm:
        colr = np.clip(colr + C('#ffb050') * (warm * np.clip(u * 0.5 + 0.6, 0, 1))[..., None] * 0.35, 0, 1)
    cv.shape(body, colr, bevel=0, shadow=sh, outline=ol, grad=0, ow=mw(0.008, 0.0035))
    fr = np.clip((frost - 0.42) * 2.6, 0, 1) * body * (0.35 + 0.65 * np.clip((YN - top) / max(1e-3, base - top), 0, 1))
    cv.over('#f2f8ff', fr * 0.75)
    for t in (0.18, 0.82):
        y = top + (base - top) * t
        cv.mul(rect(cx - r, y - r * 0.03, cx + r, y + r * 0.03) * body, 0.35)
    lid = ell(cx, top, r, r * k)
    cv.shape(lid, '#dce8f2', bevel=r * 0.18, gloss=0.5, shadow=0, outline=ol, ow=mw(0.008, 0.0035))
    neck = rrect(cx - r * 0.24, top - r * 0.40, cx + r * 0.24, top + r * 0.02, r * 0.06)
    cv.shape(neck, '#8a98a8', bevel=r * 0.08, gloss=0.5, shadow=0, outline=ol, ow=mw(0.007, 0.003))
    cv.shape(ell(cx, top - r * 0.40, r * 0.24, r * 0.07), '#b8c4d0', bevel=0, shadow=0, outline=0.4, ow=mw(0.006, 0.003))
    if plate:
        py = top + (base - top) * 0.45
        pm = rect(cx - r * 0.38, py - r * 0.12, cx + r * 0.10, py + r * 0.12)
        cv.glow(pm, '#ffb040', r * 0.35, 0.6)
        cv.over('#ffcf70', pm)
    return body


def hz_sleepers_trust():
    cv = Canvas(90103)
    rng = cv.rng
    if ICON:
        K.interior(cv, '#04080f', '#16304c', 0.55, 0.32)
        cv.over(vgrad('#0a1420', '#03060a', 0.86, 1.0), band(0.86, 1.1))
        frost = noise(rng, 26, 3)
        lx, ly = 0.53, 0.165
        cv.add('#ffb040', rgrad(lx, 0.55, 0.55, '#ffffff', '#000000')[..., 0] * 0.22)
        for (x, t, b, r) in ((0.26, 0.36, 0.86, 0.105), (0.53, 0.33, 0.88, 0.115), (0.80, 0.36, 0.86, 0.105)):
            dewar(cv, x, t, b, r, frost, warm=1.0 - abs(x - 0.53) * 2.0)
            cv.add('#9fd0ff', ell(x, b + 0.035, r * 1.1, 0.02, soft=4) * 0.35)
        cv.shape(line([(lx, 0.06), (lx, ly - 0.03)], 0.012), '#3a3e46', bevel=0, shadow=0, outline=0.4)
        shade_ = poly([(lx - 0.035, ly - 0.035), (lx + 0.035, ly - 0.035), (lx + 0.075, ly + 0.03), (lx - 0.075, ly + 0.03)])
        cv.glow(ell(lx, ly + 0.04, 0.06, 0.03), '#ffb040', 0.06, 1.0)
        cv.shape(shade_, '#c8902c', bevel=0.012, gloss=0.6, shadow=0, outline=0.6)
        cv.add('#fff0c0', ell(lx, ly + 0.035, 0.045, 0.012))
        return fin(cv, 'gold', 'gold')
    # a long shaded vault: two rows of frosted dewars, a keeper with letters under one lamp
    vx, vy = 0.50, 0.40
    cv.fill(vgrad('#05080e', '#0a1220'))
    Yf, Hc, Xr, rr = 0.50, 0.62, 0.52, 0.085
    zs = np.arange(0.95, 9.0, 0.55)
    # floor and ceiling in perspective
    floor = poly([(XMIN - 0.1, 1.05), (XMAX + 0.1, 1.05), (vx, vy)], soft=1.0) * band(vy, 1.1)
    cv.over(vgrad('#0a1018', '#1a2432', vy, 1.0), floor)
    ceil = poly([(XMIN - 0.1, -0.05), (XMAX + 0.1, -0.05), (vx, vy)], soft=1.0) * band(-0.1, vy)
    cv.over(vgrad('#04060a', '#0a121c', 0.0, vy), ceil)
    # the narrow window strip of stars along the ceiling - the only sign of space
    strip = poly([(vx - 0.003, vy - 0.002), (vx + 0.003, vy - 0.002), (vx + 0.10, -0.02), (vx - 0.10, -0.02)], soft=1.0)
    cv.over('#010205', strip)
    starfield(cv, 260, 0.9, mask=strip, big=0)
    cv.add('#3a5a8a', rim_of(strip, 0.003, 0.0) * 0.5 + rim_of(strip, -0.003, 0.0) * 0.5)
    ribs = []
    for z in zs:
        s = 1.0 / z
        ribs.append(((vx - Xr * 1.6 * s, vy - (Hc - Yf + 0.05) * s * 1.3), (vx + Xr * 1.6 * s, vy - (Hc - Yf + 0.05) * s * 1.3)))
    frost = noise(rng, 40, 3)
    for z in sorted(zs, reverse=True):
        s = 1.0 / z
        fade = min(1.0, s * 1.2) ** 1.1
        for sd in (-1, 1):
            cx = vx + sd * Xr * s
            base = vy + Yf * s
            top = base - Hc * s
            dewar(cv, cx, top, base, rr * s, frost, col=mix('#0c1420', '#c4d6e6', 0.25 + 0.75 * fade), ol=0.55 * fade,
                  sh=0.2 * fade, plate=True, warm=max(0.0, 0.8 - abs(z - 1.6) * 0.6))
            cv.add('#4f8fdf', ell(cx, base + 0.01 * s, rr * s * 1.2, 0.015 * s, soft=3) * 0.35 * fade)
    # the lamp and its pool of light
    lpx, lpy = 0.53, 0.17
    cv.add('#ffb040', rgrad(lpx, 0.80, 0.42, '#ffffff', '#000000')[..., 0] * band(0.55, 1.1) * 0.35)
    cv.add('#ffb040', rgrad(lpx, lpy, 0.35, '#ffffff', '#000000')[..., 0] * 0.15)
    cv.shape(line([(lpx, -0.02), (lpx, lpy - 0.02)], 0.004), '#3a3e46', bevel=0, shadow=0, outline=0.3, ow=0.003)
    sh_ = poly([(lpx - 0.022, lpy - 0.022), (lpx + 0.022, lpy - 0.022), (lpx + 0.05, lpy + 0.02), (lpx - 0.05, lpy + 0.02)])
    cv.glow(ell(lpx, lpy + 0.03, 0.05, 0.02), '#ffb040', 0.05, 1.0)
    cv.shape(sh_, '#c8902c', bevel=0.008, gloss=0.6, shadow=0, outline=0.6, ow=0.004)
    cv.add('#fff0c0', ell(lpx, lpy + 0.022, 0.032, 0.008))
    # the keeper in a grey coat, walking the aisle with a bundle of letters
    kx, kb, ks = 0.50, 0.86, 0.30
    cv.mul(blur(ell(kx + 0.02, kb, 0.07, 0.012), 0.006), 0.6)
    m, hand, (hx, hy), hr = human(cv, kx, kb, ks, d=-1, body='#7a7e86', legs='#3a3c42', hair='#c8c8cc', arm=(70, 95), arm2=-15,
                                  stride=0.18, rim='#ffc070', rimdir=(0.004, 0.004), rimk=0.6)
    coat = poly([(kx - ks * 0.14, kb - ks * 0.72), (kx + ks * 0.14, kb - ks * 0.72), (kx + ks * 0.18, kb - ks * 0.24), (kx - ks * 0.18, kb - ks * 0.24)])
    cv.shape(coat, '#80848c', bevel=0.01, gloss=0.2, shadow=0, outline=0.5, ow=0.004)
    if hand is not None:
        hx_, hy_ = hand
        for i in range(4):
            lm_ = rot(rect(hx_ - 0.026, hy_ - 0.010 + i * 0.006, hx_ + 0.010, hy_ + 0.002 + i * 0.006), 8 - i * 5, hx_, hy_)
            cv.shape(lm_, ['#f4ecd8', '#e8dcc0', '#f8f2e4', '#ead8b8'][i], bevel=0.002, gloss=0.2, shadow=0, outline=0.45, ow=0.003)
        cv.shape(rect(hx_ - 0.012, hy_ - 0.012, hx_ - 0.006, hy_ + 0.022), '#b03a2a', bevel=0, shadow=0, outline=0.2, ow=0.002)
    return fin(cv, 'gold', 'gold')


# ============================================================== 4. The Heliogyro Fleet
def heliogyro(cv, cx, cy, R, k=0.5, tilt=15.0, n=12, w=0.02, spin=0.0, hub=0.03, col='#dfe3ea', sun=(0.8, -0.6),
              ol=0.4, glint=True, dim=1.0):
    t = math.radians(tilt)
    ct, st = math.cos(t), math.sin(t)

    def P(rr, ph):
        x, y = rr * math.cos(ph), rr * math.sin(ph) * k
        return (cx + x * ct + y * st, cy - x * st + y * ct)
    r0 = hub * 0.9
    phs = [2 * math.pi * i / n + math.radians(spin) for i in range(n)]
    order = sorted(phs, key=lambda p: math.sin(p))
    sang = math.atan2(-sun[1], sun[0])
    drawn_hub = False
    for ph in order:
        if not drawn_hub and math.sin(ph) > 0:
            _gyro_hub(cv, cx, cy, hub, dim)
            drawn_hub = True
        d0 = w * 0.5 / max(r0, 1e-3)
        d1 = w * 0.42 / R
        bm = poly([P(r0, ph - d0), P(R, ph - d1), P(R, ph + d1), P(r0, ph + d0)], soft=0.8)
        b = 0.40 + 0.60 * (0.5 + 0.5 * math.cos(2 * ph + 0.9))
        b *= 0.7 + 0.3 * (0.5 + 0.5 * math.cos(ph - sang))
        b *= (0.75 if math.sin(ph) < 0 else 1.0) * dim
        g = mix(darken(col, 0.55), col, min(1.0, b))
        cv.shape(bm, g, bevel=0, gloss=0, shadow=0, outline=ol, ow=mw(0.006, 0.003), grad=0)
        if glint and math.cos(ph - sang) > 0.6:
            mx, my = P(R * 0.62, ph)
            cv.add('#ffd870', bm * rgrad(mx, my, R * 0.55, '#ffffff', '#000000')[..., 0] * 0.95)
    if not drawn_hub:
        _gyro_hub(cv, cx, cy, hub, dim)


def ribbon(cv, p0, p1, w, twists=3.0, sag=0.03, n=90):
    """A long narrow film blade drawn out in a gentle sag, twisting so it shows face and edge in turn."""
    pts = [(p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t + sag * math.sin(math.pi * t)) for t in np.linspace(0, 1, n + 1)]
    lit, dark = [], []
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        (xa, ya), (xb, yb) = pts[i], pts[i + 1]
        c0, c1 = math.cos(2 * math.pi * twists * t0), math.cos(2 * math.pi * twists * t1)
        h0, h1 = w / 2 * (0.12 + 0.88 * abs(c0)), w / 2 * (0.12 + 0.88 * abs(c1))
        L = math.hypot(xb - xa, yb - ya) or 1.0
        nx, ny = -(yb - ya) / L, (xb - xa) / L
        q = [(xa + nx * h0, ya + ny * h0), (xb + nx * h1, yb + ny * h1), (xb - nx * h1, yb - ny * h1), (xa - nx * h0, ya - ny * h0)]
        (lit if c0 + c1 > 0 else dark).append(q)
    dm = polys(dark, soft=0.8)
    lm = polys(lit, soft=0.8)
    cv.shape(dm, '#6a707c', bevel=0, gloss=0, shadow=0, outline=0.4, ow=0.003, grad=0)
    cv.shape(lm, hgrad('#fffaf0', '#c8ccd4', p0[0], p1[0]), bevel=0, gloss=0, shadow=0, outline=0.4, ow=0.003, grad=0)
    cv.add('#ffd870', lm * rgrad(p0[0] + (p1[0] - p0[0]) * 0.55, p0[1] + (p1[1] - p0[1]) * 0.55, 0.18, '#ffffff', '#000000')[..., 0] * 0.7)


def _gyro_hub(cv, cx, cy, hub, dim=1.0):
    cv.shape(rrect(cx - hub * 0.55, cy - hub * 0.2, cx + hub * 0.55, cy + hub * 1.4, hub * 0.2), mix('#2a2420', '#c8a050', dim),
             bevel=hub * 0.3, gloss=0.5, shadow=0, outline=0.6, ow=mw(0.007, 0.003))
    OH.ball(cv, cx, cy, hub, mix('#202020', '#e8ecf0', dim), (-0.6, -0.6), ol=0.6)


def hz_heliogyro_fleet():
    cv = Canvas(90104)
    cv.fill(vgrad('#020204', '#06050a'))
    starfield(cv, mw(26, 110), 0.7, big=mw(0, 3))
    if ICON:
        _sun_disc(cv, 1.04, -0.04, 0.22, corona=0.9, reach=1.0)
        heliogyro(cv, 0.50, 0.57, 0.42, k=0.50, tilt=16, n=12, w=0.034, spin=8, hub=0.045)
        return fin(cv, 'gold', 'gold')
    _sun_disc(cv, 1.24, 0.02, 0.28, corona=1.0, reach=1.6)
    # the habitat with its film lofts, lower left
    OH.cyl_hab(cv, -0.17, 0.79, 0.32, 0.12, 12, col='#d4d8de', win='#ffd890', petals=False, nwin=2, sh=0.2)
    # the film loft: a long ribbed hall whose open mouth spools out a new heliogyro blade
    lx0, lx1, ly0, ly1 = -0.12, 0.30, 0.83, 0.95
    hall = poly([(lx0, ly0 + 0.02), (lx1, ly0), (lx1, ly1), (lx0, ly1 + 0.012)])
    cv.shape(hall, vgrad('#c4cad2', '#5a606a', ly0, ly1), bevel=0.012, gloss=0.4, shadow=0.3, outline=0.6, ow=0.004)
    cv.mul(lines([((lx0 + (lx1 - lx0) * i / 12, ly0 + 0.02 * (1 - i / 12)), (lx0 + (lx1 - lx0) * i / 12, ly1 + 0.012 * (1 - i / 12))) for i in range(1, 12)], 0.003) * hall, 0.35)
    cv.add('#ffd890', rects([(lx0 + 0.025 + 0.035 * i, ly0 + 0.04, lx0 + 0.04 + 0.035 * i, ly0 + 0.055) for i in range(11)]) * hall * 0.9)
    mouth = ell(lx1, (ly0 + ly1) / 2, 0.020, (ly1 - ly0) / 2 - 0.006)
    cv.glow(mouth, '#ffb040', 0.03, 0.8)
    cv.shape(mouth, '#4a3418', bevel=0.004, gloss=0.2, shadow=0, outline=0.6, ow=0.004)
    cv.add('#ffc860', ell(lx1 - 0.004, (ly0 + ly1) / 2, 0.012, (ly1 - ly0) / 2 - 0.02, soft=4) * 0.6)
    spx, spy = lx1 + 0.035, 0.89
    cv.shape(rrect(spx - 0.02, spy - 0.055, spx + 0.02, spy + 0.055, 0.008), hgrad('#fff2b8', '#a07020', spx - 0.02, spx + 0.02),
             bevel=0.008, gloss=0.8, shadow=0.2, outline=0.6, ow=0.004)
    cv.shape(ell(spx, spy - 0.055, 0.02, 0.007), '#f0d070', bevel=0, shadow=0, outline=0.5, ow=0.003)
    ribbon(cv, (spx + 0.012, spy - 0.005), (1.00, 0.775), 0.040, twists=3.5, sag=0.035)
    tx, ty = 1.02, 0.772
    OH.flare(cv, tx + 0.02, ty - 0.004, -10, 0.07, 0.010, '#8fd0ff')
    cv.shape(rrect(tx - 0.022, ty - 0.012, tx + 0.022, ty + 0.012, 0.005), '#d8a040', bevel=0.006, gloss=0.5, shadow=0, outline=0.6, ow=0.004)
    for (x, y, R, sp, dm) in ((1.03, 0.20, 0.07, 30, 0.85), (0.86, 0.28, 0.12, 20, 0.9), (0.62, 0.42, 0.20, 12, 1.0), (0.32, 0.58, 0.31, 5, 1.0)):
        heliogyro(cv, x, y, R, k=0.48, tilt=18, n=12, w=max(0.004, R * 0.055), spin=sp, hub=max(0.008, R * 0.09), dim=dm)
    return fin(cv, 'gold', 'gold')


# ============================================================== 5. The Daisyworld Habitat
def daisy_land(cv, g, seed, scale=1.0):
    """Colour of the inside landscape: dark and pale flower drifts on green, three window strips of sky."""
    rr = np.random.default_rng(seed)
    phi, z = g['phi'], g['z']
    t1 = OH.ptex(rr, g, 40, 24, 2.6 * scale, 0.7)
    t2 = OH.ptex(rr, g, 140, 120, 14.0 * scale, 0.6)
    dark = OH.smooth(t1, 0.535, 0.552)
    pale = 1 - OH.smooth(t1, 0.448, 0.465)
    grass = full3('#4f8f34') * (0.8 + 0.35 * t2[..., None])
    darkc = C('#2e2438') * (0.7 + 0.7 * t2[..., None])
    palec = C('#f6f2e6') * (0.82 + 0.2 * t2[..., None])
    col = grass * (1 - dark[..., None] - pale[..., None]) + darkc * dark[..., None] + palec * pale[..., None]
    yel = np.clip((t2 - 0.72) * 6, 0, 1) * pale
    col = col * (1 - 0.5 * yel[..., None]) + C('#f0c030') * 0.5 * yel[..., None]
    # paths between the drifts
    path = Z()
    for (p0, amp) in (((-96.0, 5.0), (-72.0, 4.0), (24.0, 4.0), (142.0, 4.0)) if not ICON else ()):
        pc = p0 + amp * np.sin(z * 2.4 + p0)
        path = np.maximum(path, OH.smooth(1.0 - np.abs(((phi - pc + 180) % 360) - 180), 0.0, 0.5))
    col = col * (1 - path[..., None]) + C('#d8c49a') * path[..., None]
    # three window strips (land / window / land ...): sky blue with mirror light
    win = OH.phiband(phi, -40, -20, 1.5) + OH.phiband(phi, 80, 100, 1.5) + OH.phiband(phi, 200, 220, 1.5)
    win = np.clip(win, 0, 1)
    sky = vgrad('#d8ecff', '#7ab0e8', 0.0, 0.6)
    ribs = OH.smooth(np.abs(((z * 1.6) % 1.0) - 0.5), 0.46, 0.49)
    sky = sky * (1 - 0.45 * ribs[..., None])
    col = col * (1 - win[..., None]) + sky * win[..., None]
    sunlit = np.clip(1 - np.abs(((phi + 30 + 180) % 360) - 180 - 60) / 70.0, 0, 1)
    col = col * (0.85 + 0.3 * sunlit[..., None]) + C('#ffd060') * (0.10 * sunlit * (1 - win))[..., None]
    col = OH.haze(col, g, '#cfe2f4', 3.6, 0.62)
    col = col * (1 - g['cap'][..., None]) + C('#e2eef8') * g['cap'][..., None]
    return col, win, path, t1


def daisy_patchwork(cv, cx, cy, r):
    """Icon view through the window: land curving up on both sides, tiled in big drifts of dark and pale daisies
    (a jittered checkerboard of Voronoi cells) with green between, the far side of the hull overhead."""
    xp = (XN - cx) / r
    yp = (YN - cy) / r
    hy = -0.32 - 0.55 * xp ** 2
    z = np.clip(1.0 / np.maximum(yp - hy, 1e-3), 0, 7.0)
    gx, gz = xp * z * 1.1, z
    rr = np.random.default_rng(5150)
    cs = 0.36
    d1 = np.full(XN.shape, 9.0, np.float32)
    d2 = np.full(XN.shape, 9.0, np.float32)
    par = np.zeros(XN.shape, np.float32)
    for j in range(0, 22):
        for i in range(-24, 25):
            px, pz = i * cs + rr.uniform(-0.3, 0.3) * cs, j * cs + rr.uniform(-0.3, 0.3) * cs
            dd = np.sqrt((gx - px) ** 2 + (gz - pz) ** 2)
            closer = dd < d1
            d2 = np.where(closer, d1, np.minimum(d2, dd))
            par = np.where(closer, float((i + j) % 2), par)
            d1 = np.where(closer, dd, d1)
    border = OH.smooth(d2 - d1, 0.035, 0.06)
    tex = noise(rr, 70, 1)
    darkc = C('#231d2c') * (0.8 + 0.5 * tex[..., None])
    palec = C('#f6f3e8') * (0.9 + 0.12 * tex[..., None])
    yd = (tex > 0.72).astype(np.float32)[..., None]
    palec = palec * (1 - 0.35 * yd) + C('#f0c030') * 0.35 * yd
    col = darkc * par[..., None] + palec * (1 - par[..., None])
    col = col * border[..., None] + C('#4f9a34') * (1 - border[..., None])
    h = (0.55 * (1 - np.exp(-z / 4.0)))[..., None]
    col = col * (1 - h) + C('#9ab4c4') * h
    above = OH.smooth(hy - yp, -0.01, 0.01)
    far = vgrad('#5a7a62', '#86a08a', cy - r, cy)
    strip = np.clip(1 - np.abs(yp - (hy - 0.22)) / 0.05, 0, 1) * above
    far = far * (1 - strip[..., None]) + C('#cfe6ff') * strip[..., None]
    col = col * (1 - above[..., None]) + far * above[..., None]
    return np.clip(col, 0, 1)


def hz_daisyworld_habitat():
    cv = Canvas(90105)
    if ICON:
        cx, cy, r = 0.55, 0.555, 0.335
        inside = daisy_patchwork(cv, cx, cy, r)
        # the hull plating around the window
        cv.fill(agrad('#8a929c', '#3a4048', 50))
        seams = lines([((XMIN, y), (XMAX, y)) for y in (0.12, 0.47, 0.88)] + [((x, -0.1), (x, 1.1)) for x in (0.32, 0.86)], 0.006)
        cv.mul(seams, 0.45)
        cv.add('#ffffff', shift(seams, 0.004, 0.004) * 0.12)
        wm = ell(cx, cy, r)
        cv.img = cv.img * (1 - wm[..., None]) + inside * wm[..., None]
        cv.add('#ffffff', ell(cx - r * 0.40, cy - r * 0.52, r * 0.36, r * 0.12, soft=8) * wm * 0.22)
        rimm = np.clip(ell(cx, cy, r + 0.05) - ell(cx, cy, r - 0.004), 0, 1)
        cv.shape(rimm, '#c4ccd4', bevel=0.03, depth=1.4, gloss=0.6, shadow=0.35, outline=0.6)
        bolts = OH.dots([(cx + (r + 0.025) * math.cos(a), cy + (r + 0.025) * math.sin(a), 0.007) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)])
        cv.shape(bolts, '#5a626c', bevel=0.004, gloss=0.5, shadow=0, outline=0.4, ow=0.004)
        return fin(cv, 'gold', 'gold')
    g = OH.cyl_cast(cam=(0.0, -0.74), f=0.50, vx=0.50, vy=0.38, L=10.0)
    col, win, path, t1 = daisy_land(cv, g, 516, 1.4)
    cv.fill(np.clip(col, 0, 1))
    # the near drifts as individual flowers
    rr = np.random.default_rng(55)
    nearm = OH.smooth(YN, 0.74, 0.86)
    ds_w, ds_d = [], []
    for _ in range(1400):
        x, y = XMIN + (XMAX - XMIN) * rr.random(), 0.76 + 0.25 * rr.random()
        iy, ix = min(H - 1, int(y * (U - 1))), min(W - 1, max(0, int(X0 + x * (U - 1))))
        tv = t1[iy, ix]
        if path[iy, ix] > 0.3:
            continue
        rad = 0.004 + 0.008 * (y - 0.76) / 0.25
        if tv < 0.455:
            ds_w.append((x, y, rad))
        elif tv > 0.545:
            ds_d.append((x, y, rad))
    wm_ = OH.dots(ds_w) * nearm
    dm_ = OH.dots(ds_d) * nearm
    cv.over('#ffffff', wm_ * 0.9)
    cv.over('#f0c030', OH.dots([(x, y, r * 0.35) for (x, y, r) in ds_w]) * nearm)
    cv.over('#1a1420', dm_ * 0.9)
    cv.over('#5a4a20', OH.dots([(x, y, r * 0.35) for (x, y, r) in ds_d]) * nearm * 0.8)
    # sunlight from the mirror windows falling across the land
    cv.add('#fff0c0', OH.smooth(np.abs(((g['phi'] + 30 + 180) % 360) - 180), 70, 30) * (1 - win) * 0.10)
    # walkers on the paths
    for (x, b, s, colr) in ((0.36, 0.95, 0.20, '#3a5a8a'), (0.43, 0.93, 0.17, '#c86a3a'), (0.60, 0.86, 0.11, '#6a3a6a'),
                            (0.20, 0.82, 0.08, '#e0c040'), (0.86, 0.80, 0.07, '#3a7a5a')):
        human(cv, x, b, s, d=1 if x < 0.5 else -1, body=colr, hair='#2a1e16', stride=0.15, sh=0.2)
    return fin(cv, 'gold', 'gold')


# ============================================================== 6. Pearson's Lunar Elevator
def climber(cv, x, y, s, ang=90):
    m = rot(rrect(x - s * 0.5, y - s * 0.32, x + s * 0.5, y + s * 0.32, s * 0.1), ang - 90, x, y)
    cv.shape(m, '#e0b850', bevel=s * 0.2, gloss=0.6, shadow=0, outline=0.6, ow=mw(0.008, 0.003))
    cv.glow(ell(x, y, s * 0.3), '#fff0c0', s * 1.2, 0.8)
    OH.glint(cv, x - s * 0.2, y - s * 0.2, s * 0.9, '#ffffff', 0.8)


def hz_pearsons_lunar_elevator():
    cv = Canvas(90106)
    cv.fill(vgrad('#01030c', '#0a1840'))
    starfield(cv, mw(26, 110), 0.8, big=mw(0, 3))
    if ICON:
        earth(cv, 0.60, 0.14, 0.085, light=(-0.75, -0.2, 0.45))
        mf = rock_field(cv, 0.50, 1.32, 0.62, '#aaa9a3', mare=0.4, ncr=12, crater=0.6)
        orb(cv, 0.50, 1.32, 0.62, mf, light=(-0.55, -0.75, 0.35), amb=0.05, gamma=0.8)
        bx, by = 0.565, 0.725
        cab = taper(bx, by, 0.598, 0.225, 0.016, 0.010, soft=1.0)
        cv.glow(cab, '#bfe0ff', 0.03, 0.7)
        cv.shape(cab, '#f4f8ff', bevel=0, shadow=0, outline=0.35, ow=0.005, grad=0)
        cv.shape(rrect(bx - 0.06, by - 0.02, bx + 0.06, by + 0.03, 0.01), '#c8ccd2', bevel=0.012, gloss=0.5, shadow=0.3, outline=0.6)
        cv.add('#ffd890', rects([(bx - 0.045 + 0.022 * i, by - 0.002, bx - 0.035 + 0.022 * i, by + 0.01) for i in range(5)]))
        cv.shape(OH.cyl_mask(OH.T(0.598, 0.215, 0), 0.07, 0.024), '#d8dce2', bevel=0.008, gloss=0.5, shadow=0, outline=0.6)
        climber(cv, 0.58, 0.47, 0.05)
        return fin(cv, 'gold', 'gold')
    # Moon below, the Earth at the far end of the thread
    mf = rock_field(cv, 0.22, 1.62, 1.02, '#aaa9a3', mare=0.4, ncr=26, crater=0.35)
    orb(cv, 0.22, 1.62, 1.02, mf, light=(-0.4, -0.85, 0.3), amb=0.05, gamma=0.8)
    ex, ey, er = 1.02, 0.11, 0.075
    earth(cv, ex, ey, er, light=(-0.85, 0.1, 0.4))
    bx, by = 0.40, 0.632
    dx, dy = ex - bx, ey - by
    P = lambda t: (bx + dx * t, by + dy * t)
    cab = line([P(0.0), P(0.86)], 0.0032, soft=1.0)
    cv.glow(cab, '#9fd0ff', 0.012, 0.8)
    cv.add('#f4f8ff', cab)
    cv.add('#cfe6ff', line([P(0.86), P(0.97)], 0.002, soft=1.0) * 0.5)
    # the anchor on the crater plain
    cv.shape(rrect(bx - 0.08, by - 0.02, bx + 0.08, by + 0.022, 0.008), '#c4c8ce', bevel=0.01, gloss=0.5, shadow=0.35, outline=0.6)
    cv.shape(poly([(bx - 0.03, by - 0.02), (bx + 0.03, by - 0.02), (bx + 0.008, by - 0.07), (bx - 0.008, by - 0.07)]), '#dfe3e8', bevel=0.006, gloss=0.5, shadow=0.2, outline=0.6)
    cv.add('#ffd890', rects([(bx - 0.065 + 0.022 * i, by - 0.002, bx - 0.055 + 0.022 * i, by + 0.008) for i in range(7)]))
    for (x, y, w) in ((bx - 0.17, by + 0.03, 0.07), (bx + 0.17, by + 0.01, 0.05)):
        cv.shape(rrect(x - w, y - 0.012, x + w, y + 0.012, 0.006), '#9aa0a8', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.6)
    # climbers on the thread, the freight dock at the balance point
    climber(cv, *P(0.30), 0.022, ang=math.degrees(math.atan2(-dy, dx)))
    climber(cv, *P(0.58), 0.012, ang=math.degrees(math.atan2(-dy, dx)))
    lx_, ly_ = P(0.86)
    dock = union(rot(rrect(lx_ - 0.05, ly_ - 0.012, lx_ + 0.05, ly_ + 0.012, 0.006), -40, lx_, ly_),
                 rot(rrect(lx_ - 0.012, ly_ - 0.035, lx_ + 0.012, ly_ + 0.035, 0.006), -40, lx_, ly_))
    cv.shape(dock, '#d8dce2', bevel=0.008, gloss=0.5, shadow=0, outline=0.6, ow=0.004)
    cv.add('#ffd890', ell(lx_, ly_, 0.006))
    # a cislunar habitat waits in the foreground
    OH.wheel(cv, 0.00, 0.26, 0.17, k=0.42, tilt=18, tube=0.03, col='#eceef0', spokes=6, hub=0.03, win='#ffd890', nwin=11)
    return fin(cv, 'gold', 'gold')


# ============================================================== 7. The Astrochicken Hatchery
def wingleaf(cv, bx, by, L, ang, wd=0.42, col='#7ac84a', vein='#e8d070', ol=0.55, bright=1.0):
    """A leaf-like solar wing from base (bx, by), length L, pointing at screen angle ang (deg CCW)."""
    P = rotf(bx, by, ang)
    left = [P(L * t, L * wd * 0.5 * math.sin(math.pi * t) ** 0.8 * (1 - 0.3 * t)) for t in np.linspace(0, 1, 20)]
    right = [P(L * t, -L * wd * 0.5 * math.sin(math.pi * t) ** 0.8 * (1 - 0.3 * t)) for t in np.linspace(0, 1, 20)]
    m = poly(left + right[::-1])
    g = agrad(lighten(col, 0.25 * bright), darken(col, 0.35), 40)
    cv.shape(m, g, bevel=mw(0.012, 0.006), gloss=0.5, shadow=0.15, outline=ol, ow=mw(0.008, 0.003))
    vs = [[P(0, 0), P(L * 0.95, 0)]]
    for t in np.linspace(0.18, 0.8, 5):
        for sg in (-1, 1):
            vs.append([P(L * t, 0), P(L * (t + 0.14), sg * L * wd * 0.36 * math.sin(math.pi * (t + 0.1)))])
    cv.over(vein, lines(vs, mw(0.006, 0.0018)) * m * 0.8)
    return m


def egg_col(cx, cy, rx, ry, base='#f4efe6', amb=0.35):
    col = OH.sph(base, cx, cy, max(rx, ry), (-0.6, -0.65), amb, 0.5, 18)
    irid = (np.sin((XN - cx) * 40 + (YN - cy) * 25) * 0.5 + 0.5)[..., None]
    return np.clip(col * (1 - 0.08 * irid) + C('#c8e8d8') * 0.08 * irid, 0, 1)


def hz_astrochicken_hatchery():
    cv = Canvas(90107)
    if ICON:
        cv.fill(vgrad('#02040a', '#0a1012'))
        starfield(cv, 26, 0.7, big=0)
        K.planet(cv, 0.86, 0.86, 0.045, 'saturn', light=(-0.6, -0.5))
        cx, cy, rx, ry = 0.43, 0.63, 0.15, 0.20
        egg = ell(cx, cy, rx, ry)
        crack = [(cx - rx - 0.01, cy - 0.02), (cx - 0.08, cy - 0.05), (cx - 0.04, cy - 0.01), (cx + 0.01, cy - 0.06),
                 (cx + 0.06, cy - 0.02), (cx + 0.11, cy - 0.06), (cx + rx + 0.01, cy - 0.03)]
        lower = egg * poly(crack + [(cx + rx + 0.05, cy + ry + 0.05), (cx - rx - 0.05, cy + ry + 0.05)], soft=0.6)
        cv.glow(ell(cx + 0.02, cy - 0.06, 0.12, 0.05), '#ffd860', 0.08, 0.9)
        wingleaf(cv, cx + 0.02, cy - 0.06, 0.42, 52, wd=0.46, col='#6ac040')
        wingleaf(cv, cx + 0.0, cy - 0.05, 0.30, 112, wd=0.44, col='#58a838')
        cv.shape(lower, egg_col(cx, cy, rx, ry), bevel=0.02, gloss=0.5, shadow=0.3, outline=0.6)
        cv.over('#3a3020', line(crack, 0.008) * egg * 0.9)
        cv.add('#ffe080', line(crack, 0.004) * egg * 0.8)
        top = ell(0.0, 0.0, 1, 1) * 0
        cap = poly([(cx - 0.11, cy - ry * 0.55), (cx - 0.05, cy - 0.04), (cx + 0.02, cy - 0.08), (cx + 0.05, cy - ry * 0.95)], soft=0.6)
        capm = rot(inter(ell(cx, cy, rx, ry), poly([(cx - rx, cy - ry - 0.02), (cx + rx, cy - ry - 0.02), (cx + rx, cy - 0.07), (cx - rx, cy - 0.04)])), 38, cx - rx, cy - 0.04)
        capm = shift(capm, -0.06, 0.03)
        cv.shape(capm, egg_col(cx - 0.2, cy - 0.1, rx, ry), bevel=0.018, gloss=0.5, shadow=0.3, outline=0.6)
        return fin(cv, 'gold', 'gold')
    # inside a warm incubator hall; through the great window the scouts leave for a ringed planet
    rng = cv.rng
    cv.fill(vgrad('#2a1c10', '#120c08'))
    win = rrect(0.26, 0.05, 1.32, 0.50, 0.02)
    sp = cv.img.copy()
    cv.fill(vgrad('#020308', '#060a10'))
    starfield(cv, 120, 0.8, big=2)
    K.planet(cv, 1.06, 0.22, 0.055, 'saturn', light=(-0.6, -0.4))
    rr = np.random.default_rng(9)
    for i in range(34):
        t = rr.random()
        x = 0.36 + (1.0 - 0.36) * t + (rr.random() - 0.5) * 0.12 * (1 - t)
        y = 0.44 - 0.21 * t + (rr.random() - 0.5) * 0.14 * (1 - t)
        s = 0.045 * (1 - 0.8 * t) + 0.004
        a = rr.random() * 360
        if s > 0.02:
            wingleaf(cv, x, y, s, a, wd=0.5, col='#7ac84a', ol=0.4)
            wingleaf(cv, x, y, s * 0.8, a + 160, wd=0.5, col='#6ab040', ol=0.4)
            cv.shape(ell(x, y, s * 0.18, s * 0.24), '#f4efe6', bevel=0.003, gloss=0.5, shadow=0, outline=0.5, ow=0.003)
        else:
            glowdot(cv, x, y, max(0.0025, s * 0.25), '#b8f080', g=3, strength=0.8)
    outside = cv.img.copy()
    cv.img = sp
    cv.img = cv.img * (1 - win[..., None]) + outside * win[..., None]
    mull = rects([(x - 0.007, 0.05, x + 0.007, 0.50) for x in (0.62, 0.98)] + [(0.26, 0.27, 1.32, 0.284)])
    cv.shape(union(mull * win, np.clip(rrect(0.24, 0.035, 1.34, 0.52, 0.025) - win, 0, 1)), '#6a5038', bevel=0.008, gloss=0.4, shadow=0.2, outline=0.5, ow=0.004)
    # warm lamps along the hall
    for x in (-0.10, 0.18):
        cv.add('#ffb050', rgrad(x, 0.12, 0.30, '#ffffff', '#000000')[..., 0] * 0.5)
        cv.shape(ell(x, 0.10, 0.04, 0.016), '#d8a040', bevel=0.008, gloss=0.6, shadow=0, outline=0.5)
    cv.add('#ffa040', rgrad(0.4, 0.75, 0.9, '#ffffff', '#000000')[..., 0] * band(0.5, 1.1) * 0.15)
    # three trays of eggs
    for (y, s, x0, x1, n) in ((0.60, 0.55, -0.24, 1.26, 15), (0.75, 0.80, -0.28, 1.30, 11), (0.94, 1.15, -0.30, 1.32, 8)):
        tray = rrect(x0, y - 0.02 * s, x1, y + 0.05 * s, 0.01)
        cv.shape(tray, '#8a6038', bevel=0.012, gloss=0.4, shadow=0.4, outline=0.55, ow=0.004)
        cv.over('#4a3420', rect(x0, y + 0.02 * s, x1, y + 0.05 * s) * tray * 0.6)
        rx_, ry_ = 0.034 * s, 0.045 * s
        es = np.linspace(x0 + 0.04, x1 - 0.04, n)
        gl = OH.dots([(x, y - ry_ * 0.6, rx_ * 1.4) for x in es], soft=1.0)
        cv.glow(gl, '#fff0c8', 0.03 * s, 0.9)
        for x in es:
            e = ell(x, y - ry_ * 0.75, rx_, ry_)
            cv.shape(e, egg_col(x, y - ry_ * 0.75, rx_, ry_, '#fff6e6', 0.75), bevel=rx_ * 0.6, gloss=0.6, shadow=0.25, outline=0.4, ow=0.003)
            cv.add('#fff0d0', ell(x - rx_ * 0.15, y - ry_ * 0.95, rx_ * 0.7, ry_ * 0.75, soft=4) * 0.45)
        cv.add('#a8ffb0', OH.dots([(x + rx_ * 0.2, y - ry_ * 1.2, rx_ * 0.18) for x in es[::3]]) * 0.5)
    # a keeper tending the trays
    human(cv, 1.08, 0.86, 0.30, d=-1, body='#e8e4dc', legs='#5a5a60', hair='#3a2a1c', arm=(95, 120), sh=0.25, rim='#ffc070', rimk=0.4)
    return fin(cv, 'gold', 'gold')


# ============================================================== 8. Project Longshot
def longshot(cv, cx, cy, Lp, ang, s, glow=1.0):
    """Probe along screen angle ang: fusion chamber at the stern (-u), three tank stages, reactor at the nose (+u)."""
    f = rotf(cx, cy, ang)
    ol = mw(0.008, 0.004)
    a0 = -Lp / 2
    # radiator fins behind the reactor
    rad = polys([[f(Lp * 0.28, -s * 0.22), f(Lp * 0.42, -s * 0.22), f(Lp * 0.40, -s * 1.9), f(Lp * 0.30, -s * 1.5)],
                 [f(Lp * 0.28, s * 0.22), f(Lp * 0.42, s * 0.22), f(Lp * 0.40, s * 1.9), f(Lp * 0.30, s * 1.5)]])
    cv.shape(rad, agrad('#6a5a50', '#2a2220', 40), bevel=0, gloss=0, shadow=0, outline=0.55, ow=ol, grad=0)
    cv.add('#ff6a3a', rad * 0.10)
    # spine
    spine = polys([[f(a0 + Lp * 0.08, -s * 0.18), f(Lp * 0.44, -s * 0.18), f(Lp * 0.44, s * 0.18), f(a0 + Lp * 0.08, s * 0.18)]])
    cv.shape(spine, '#9aa2ac', bevel=0, gloss=0, shadow=0, outline=0.55, ow=ol)
    # three tank stages
    for (u0, u1) in ((-0.36, -0.20), (-0.18, -0.02), (0.00, 0.16)):
        tm = rot(rrect(cx + Lp * u0, cy - s * 0.85, cx + Lp * u1, cy + s * 0.85, s * 0.5), ang, cx, cy)
        cv.shape(tm, OH.cyl_col('#d4d8de', cx, cy, ang, s * 1.7, -1, 0.18, 0.5), bevel=0, gloss=0, shadow=0, outline=0.6, ow=ol, grad=0)
        cv.over('#c89a38', rot(rect(cx + Lp * (u0 + 0.02), cy - s * 0.85, cx + Lp * (u0 + 0.035), cy + s * 0.85), ang, cx, cy) * tm * 0.8)
    # the stern chamber, open aft, with field coils
    bell = polys([[f(a0 + Lp * 0.10, -s * 0.55), f(a0 + Lp * 0.10, s * 0.55), f(a0, s * 1.25), f(a0, -s * 1.25)]])
    cv.shape(bell, OH.cyl_col('#a8b0ba', cx, cy, ang, s * 2.5, -1, 0.2, 0.5), bevel=0, gloss=0, shadow=0, outline=0.6, ow=ol, grad=0)
    for t in (0.035, 0.07):
        w_ = 1.25 - (1.25 - 0.55) * t / 0.10
        cv.shape(lines([[f(a0 + Lp * t, -s * w_ * 1.08), f(a0 + Lp * t, s * w_ * 1.08)]], mw(0.016, 0.006)), '#c87a3a', bevel=0, shadow=0, outline=0.5, ow=ol)
    mouth = rot(ell(cx + a0, cy, s * 0.30, s * 1.22), ang, cx, cy)
    cv.over('#1a0a2a', mouth)
    cv.glow(mouth, '#b060ff', s * 2.2, 1.0 * glow)
    cv.add('#e8c8ff', rot(ell(cx + a0 + s * 0.05, cy, s * 0.16, s * 0.7), ang, cx, cy) * 0.9 * glow)
    # reactor at the nose
    nx, ny = f(Lp * 0.47, 0)
    OH.ball(cv, nx, ny, s * 0.75, '#c8ccd2', (-0.6, -0.6), ol=0.6)
    cv.shape(rot(ell(nx, ny, s * 0.25, s * 0.75), ang, nx, ny) * ell(nx, ny, s * 0.75), '#7a8088', bevel=0, shadow=0, outline=0.3, ow=ol)
    return f(a0, 0)


def hz_project_longshot():
    cv = Canvas(90108)
    if ICON:
        cv.fill(vgrad('#04020a', '#0a0616'))
        starfield(cv, 26, 0.7, big=0)
        sx, sy = longshot(cv, 0.53, 0.53, 0.84, 36, 0.048)
        OH.flare(cv, sx, sy, 180 - 36 + 0, 0.20, 0.05, '#a050ff', core='#f0d8ff', strength=0.9)
        cv.glow(ell(sx - 0.03, sy + 0.02, 0.035), '#c080ff', 0.06, 0.9)
        cv.add('#ffffff', ell(sx - 0.03, sy + 0.02, 0.014, soft=1.5))
        return fin(cv, 'gold', 'gold')
    cv.fill(vgrad('#020206', '#06040c'))
    starfield(cv, 110, 0.75, big=3)
    milkyway(cv, 0.6, 0.3, ang=-18, width=0.22, strength=0.16)
    # Alpha Centauri A and B, close together, far ahead
    sunstar(cv, 1.10, 0.25, 0.010, col='#fff4d8', glow='#ffe0a0', spikes=4, slen=0.12, halo=6, rot0=12)
    sunstar(cv, 1.15, 0.275, 0.006, col='#ffe4c0', glow='#ffc080', spikes=4, slen=0.07, halo=5, rot0=12)
    # the habitat's assembly frame, left behind
    OH.cyl_hab(cv, -0.16, 0.20, 0.42, 0.16, -8, col='#d0d4da', win='#ffd890', petals=False, nwin=2, sh=0.2)
    fr = Z()
    for (x0, x1, y0, y1) in ((-0.16, 0.26, 0.44, 0.78),):
        fr = union(fr, lines([((x0, y0), (x1, y0)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1))], 0.012))
        web = []
        for i in range(8):
            xa = x0 + (x1 - x0) * i / 8
            xb = x0 + (x1 - x0) * (i + 1) / 8
            web += [((xa, y0), (xb, y0 + 0.04)), ((xa, y1), (xb, y1 - 0.04))]
        fr = union(fr, lines(web, 0.005))
        fr = union(fr, lines([((x0, y0 - 0.20), (x0, y0)), ((x0 + 0.1, y0 - 0.14), (x0 + 0.1, y0))], 0.010))
    cv.shape(fr, '#8a8e96', bevel=0.004, gloss=0.4, shadow=0.2, outline=0.55, ow=0.004)
    cv.add('#ffd890', OH.dots([(-0.16 + 0.06 * i, 0.44, 0.004) for i in range(8)] + [(-0.16 + 0.06 * i, 0.78, 0.004) for i in range(8)]))
    sx, sy = longshot(cv, 0.62, 0.56, 0.90, 7, 0.034)
    OH.flare(cv, sx, sy, 173, 0.22, 0.045, '#a050ff', core='#f0d8ff', strength=0.9)
    cv.glow(ell(sx - 0.035, sy + 0.004, 0.03), '#c080ff', 0.05, 1.0)
    cv.add('#ffffff', ell(sx - 0.035, sy + 0.004, 0.010, soft=1.5))
    return fin(cv, 'gold', 'gold')


# ============================================================== 9. The Callisto Expedition
def callisto_ground(cv, horizon, curve=0.05, ncr=10):
    rng = cv.rng
    gm = (YN > horizon + curve * ((XN - 0.5) / 0.75) ** 2).astype(np.float32)
    gm = blur(gm, 0.0015)
    n = noise(rng, 12, 4)
    col = full3('#4a443c') * (0.65 + 0.6 * n[..., None]) * vgrad('#8a8478', '#d0c8b8', horizon, 1.0)
    cv.over(np.clip(col, 0, 1), gm)
    for _ in range(int(ncr * (XMAX - XMIN))):
        x = randx(rng)
        y = horizon + 0.04 + rng.random() * (1.0 - horizon - 0.04)
        rx = (0.02 + 0.06 * rng.random()) * (0.4 + 1.2 * (y - horizon) / (1 - horizon))
        cm = ell(x, y, rx, rx * 0.30, soft=1.2) * gm
        cv.mul(cm, 0.35)
        cv.add('#e8e4dc', np.clip(shift(cm, 0.0, rx * 0.12) - cm, 0, 1) * 0.35)
    cv.add('#cfd8e8', np.clip(1 - np.abs(YN - horizon - curve * ((XN - 0.5) / 0.75) ** 2) / 0.006, 0, 1) * 0.25)
    return gm


def base_dome(cv, cx, base, rx, ry, col='#d8dadc', nwin=4):
    m = ell(cx, base, rx, ry) * band(-1, base + 0.002)
    cv.shape(m, col, bevel=rx * 0.25, gloss=0.5, shadow=0.3, outline=0.6, ow=mw(0.008, 0.004))
    ws = [(cx - rx * 0.6 + rx * 1.2 * i / max(1, nwin - 1), base - ry * 0.25, max(0.004, rx * 0.06)) for i in range(nwin)]
    wm = OH.dots(ws)
    cv.glow(wm, '#ffb050', rx * 0.3, 0.7)
    cv.add('#ffe0a0', wm)
    return m


def hz_callisto_expedition():
    cv = Canvas(90109)
    cv.fill(vgrad('#020308', '#0a0c16'))
    starfield(cv, mw(22, 100), 0.75, big=mw(0, 2))
    if ICON:
        K.planet(cv, 0.68, 0.34, 0.36, 'jupiter', light=(-0.75, -0.35))
        callisto_ground(cv, 0.66, 0.04, 6)
        tx = 0.25
        cv.shape(rrect(tx - 0.032, 0.36, tx + 0.032, 0.80, 0.01), OH.cyl_col('#e8eaec', tx, 0.58, 90, 0.064, -1, 0.2, 0.5), bevel=0, gloss=0,
                 shadow=0.3, outline=0.6, grad=0)
        cv.shape(ell(tx, 0.355, 0.045, 0.03), '#c8ccd0', bevel=0.012, gloss=0.6, shadow=0, outline=0.6)
        cv.add('#ffd890', rects([(tx - 0.008, 0.42 + 0.08 * i, tx + 0.008, 0.44 + 0.08 * i) for i in range(4)]))
        glowdot(cv, tx, 0.33, 0.008, '#ff5a4a', g=3)
        base_dome(cv, 0.52, 0.80, 0.17, 0.13, nwin=4)
        base_dome(cv, 0.76, 0.82, 0.10, 0.08, nwin=3)
        cv.shape(rect(0.36, 0.785, 0.70, 0.82), '#9aa0a8', bevel=0.008, gloss=0.4, shadow=0.2, outline=0.55)
        return fin(cv, 'gold', 'gold')
    K.planet(cv, 0.80, 0.34, 0.44, 'jupiter', light=(-0.8, -0.3))
    orb(cv, 0.16, 0.14, 0.032, '#e6e2d8', light=(-1.0, 0.0, -0.15), amb=0.0, gamma=0.7)
    # the expedition ship in orbit
    sx, sy = 0.30, 0.20
    f = rotf(sx, sy, -8)
    cv.shape(polys([[f(-0.09, -0.004), f(0.07, -0.004), f(0.07, 0.004), f(-0.09, 0.004)]]), '#b8bec8', bevel=0, shadow=0, outline=0.5, ow=0.003)
    OH.ball(cv, *f(0.075, 0.0), 0.013, '#e8ecf0')
    cv.shape(polys([[f(-0.02, -0.03), f(0.0, -0.03), f(0.0, 0.03), f(-0.02, 0.03)]]), '#3a4a7a', bevel=0, shadow=0, outline=0.5, ow=0.003)
    cv.shape(polys([[f(-0.10, -0.012), f(-0.08, -0.012), f(-0.08, 0.012), f(-0.10, 0.012)]]), '#c8a050', bevel=0.003, shadow=0, outline=0.5, ow=0.003)
    callisto_ground(cv, 0.68, 0.05, 12)
    # the base: domes, a tall propellant plant, lights
    tx = 0.30
    cv.add('#ffb050', rgrad(0.52, 0.84, 0.38, '#ffffff', '#000000')[..., 0] * 0.18)
    cv.shape(rrect(tx - 0.022, 0.42, tx + 0.022, 0.84, 0.006), OH.cyl_col('#e8eaec', tx, 0.6, 90, 0.044, -1, 0.2, 0.5), bevel=0, gloss=0,
             shadow=0.35, outline=0.6, grad=0)
    cv.shape(ell(tx, 0.42, 0.032, 0.02), '#c8ccd0', bevel=0.008, gloss=0.6, shadow=0, outline=0.6)
    for (x, h) in ((tx + 0.06, 0.13), (tx + 0.10, 0.10)):
        cv.shape(rrect(x - 0.016, 0.84 - h, x + 0.016, 0.84, 0.012), '#c8ccd2', bevel=0.008, gloss=0.5, shadow=0.3, outline=0.6)
    cv.add('#ffd890', rects([(tx - 0.006, 0.47 + 0.07 * i, tx + 0.006, 0.485 + 0.07 * i) for i in range(5)]))
    glowdot(cv, tx, 0.40, 0.006, '#ff5a4a', g=3)
    base_dome(cv, 0.55, 0.85, 0.13, 0.10, nwin=5)
    base_dome(cv, 0.73, 0.86, 0.075, 0.06, nwin=3)
    base_dome(cv, 0.43, 0.86, 0.06, 0.045, nwin=2)
    cv.shape(rects([(0.40, 0.845, 0.80, 0.87)]), '#9aa0a8', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.55)
    # a lander pad with its lights
    cv.over('#2a2620', ell(0.98, 0.88, 0.12, 0.025))
    cv.add('#ffd890', OH.dots([(0.98 + 0.11 * math.cos(a), 0.88 + 0.022 * math.sin(a), 0.0035) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)]))
    return fin(cv, 'gold', 'gold')


# ============================================================== 10. The Voyager Rendezvous
def hz_voyager_rendezvous():
    cv = Canvas(90110)
    cv.fill(vgrad('#010103', '#040408'))
    starfield(cv, mw(24, 110), 0.7, big=mw(0, 2))
    if ICON:
        cone = taper(1.08, 0.02, 0.50, 0.46, 0.04, 0.62, soft=6)
        cv.add('#fff2d8', blur(cone, 0.02) * 0.16)
        voyager(cv, 0.46, 0.43, 0.36, ang=-12, old=True, light=(0.6, -0.6), dim=1.0)
        glowdot(cv, 0.93, 0.08, 0.012, '#fff6e0', g=3, strength=0.9)
        return fin(cv, 'gold', 'gold')
    sunstar(cv, -0.14, 0.16, 0.008, col='#fff6e0', glow='#ffe0a0', spikes=4, slen=0.10, halo=6)
    milkyway(cv, 0.5, 0.5, ang=12, width=0.25, strength=0.14)
    # the modern ship keeping pace, floodlights on the probe
    shx, shy = 1.02, 0.36
    for (ox, oy) in ((-0.13, 0.02), (-0.13, 0.055)):
        cone = taper(shx + ox, shy + oy, 0.34, 0.53, 0.01, 0.42, soft=8)
        cv.add('#fff2d8', blur(cone, 0.02) * 0.10)
    f = rotf(shx, shy, 4)
    hull = polys([[f(-0.15, 0.0), f(-0.11, -0.03), f(0.30, -0.035), f(0.30, 0.055), f(-0.11, 0.05)]])
    cv.shape(hull, agrad('#e8ecf0', '#5a6068', 70), bevel=0.012, gloss=0.6, shadow=0, outline=0.6, ow=0.004)
    ringm = rot(ring(shx + 0.06, shy + 0.01, 0.025, 0.09, 0.016), 4, shx, shy)
    cv.shape(ringm, '#d0d4da', bevel=0.006, gloss=0.6, shadow=0, outline=0.6, ow=0.004)
    rads = polys([[f(0.12, -0.03), f(0.24, -0.03), f(0.22, -0.12), f(0.14, -0.12)], [f(0.12, 0.05), f(0.24, 0.05), f(0.22, 0.14), f(0.14, 0.14)]])
    cv.shape(rads, '#3a3e48', bevel=0, gloss=0, shadow=0, outline=0.5, ow=0.003)
    cv.add('#ffd890', OH.dots([f(-0.05 + 0.03 * i, 0.012) + (0.003,) for i in range(6)]))
    for (ox, oy) in ((-0.13, 0.02), (-0.13, 0.055)):
        glowdot(cv, shx + ox, shy + oy, 0.006, '#fff6e0', g=4, strength=1.0)
    voyager(cv, 0.36, 0.52, 0.36, ang=-8, old=True, light=(0.7, -0.4), dim=1.0)
    return fin(cv, 'gold', 'gold')


# ============================================================== 11. The Tribunal of Minds
def brain(cv, cx, cy, rx, ry, col='#4ae0ff'):
    m = union(ell(cx - rx * 0.35, cy - ry * 0.1, rx * 0.68, ry * 0.85), ell(cx + rx * 0.3, cy - ry * 0.05, rx * 0.72, ry * 0.9),
              ell(cx + rx * 0.55, cy + ry * 0.35, rx * 0.4, ry * 0.4))
    cv.glow(m, col, rx * 0.8, 0.9)
    cv.shape(m, mix('#0a3a4a', col, 0.55), bevel=rx * 0.3, gloss=0.6, shadow=0, outline=0.6, ow=mw(0.008, 0.004))
    tr = []
    rr = np.random.default_rng(4)
    for i in range(7):
        y = cy - ry * 0.7 + ry * 1.4 * i / 6
        x0 = cx - rx * 0.9
        tr.append([(x0, y), (cx - rx * 0.2 + rr.random() * rx * 0.3, y), (cx + rx * 0.1, y + ry * 0.15 * (rr.random() - 0.5)), (cx + rx * 1.0, y)])
    tr.append([(cx, cy - ry), (cx, cy + ry)])
    cv.add('#d8fbff', lines(tr, mw(0.006, 0.0025)) * m * 0.8)
    cv.add('#ffffff', OH.dots([(cx - rx * 0.5 + rx * 0.3 * i, cy - ry * 0.5 + ry * 0.25 * (i % 4), mw(0.008, 0.004)) for i in range(6)]) * m)
    return m


def hz_tribunal_of_minds():
    cv = Canvas(90111)
    if ICON:
        K.interior(cv, '#0a1012', '#2a3a3e', 0.5, 0.40)
        bz = '#c08a48'
        cx, by = 0.5, 0.38
        cv.shape(rect(cx - 0.016, by - 0.02, cx + 0.016, 0.84), bz, bevel=0.01, gloss=0.5)
        cv.shape(poly([(cx - 0.15, 0.90), (cx + 0.15, 0.90), (cx + 0.07, 0.83), (cx - 0.07, 0.83)]), bz, bevel=0.015, gloss=0.5)
        cv.shape(rrect(0.14, by - 0.014, 0.86, by + 0.014, 0.01), bz, bevel=0.01, gloss=0.6)
        cv.shape(ell(cx, by - 0.035, 0.03), lighten(bz, 0.15), bevel=0.014, gloss=0.8, shadow=0)
        py = 0.66
        for x in (0.20, 0.80):
            ch = lines([((x, by + 0.01), (x - 0.11, py)), ((x, by + 0.01), (x + 0.11, py))], 0.007)
            cv.shape(ch, darken(bz, 0.2), bevel=0.002, shadow=0, outline=0.3, ow=0.004)
        # the human on the left pan, the mind on the right
        m, hand, (hx, hy), hr = fig(0.20, py - 0.005, 0.24, 1, arm=10, arm2=10)
        cv.shape(union(m, ell(hx, hy, hr)), '#f4f2ee', bevel=0.01, gloss=0.4, shadow=0.25, outline=0.6)
        brain(cv, 0.80, py - 0.075, 0.085, 0.065)
        for x in (0.20, 0.80):
            cv.shape(ell(x, py, 0.13, 0.04) * band(py - 0.003, 2), bz, bevel=0.014, gloss=0.6, shadow=0.3)
            cv.shape(rect(x - 0.13, py - 0.008, x + 0.13, py + 0.004), lighten(bz, 0.2), bevel=0.004, gloss=0.6, shadow=0, outline=0.5)
        return fin(cv, 'gold', 'gold')
    # a round high courtroom inside a habitat
    cv.fill(vgrad('#0a1214', '#1a2022'))
    # high ring of windows onto the habitat's starry outside
    wb = band(0.05, 0.16) * (1 - np.clip((np.abs(XN - 0.5) - 0.9) * 10, 0, 1))
    cv.over('#020308', wb)
    starfield(cv, 200, 0.85, mask=wb, big=0)
    cv.over('#3a4044', rects([(x - 0.012, 0.04, x + 0.012, 0.17) for x in np.arange(-0.25, 1.3, 0.17)]))
    cv.shape(band(0.15, 0.18), '#8a6a40', bevel=0.008, gloss=0.5, shadow=0.3, outline=0.5, ow=0.004)
    cv.shape(band(0.025, 0.05), '#8a6a40', bevel=0.008, gloss=0.5, shadow=0.0, outline=0.5, ow=0.004)
    # the curved back wall with bronze pilasters
    for i, x in enumerate(np.linspace(-0.2, 1.2, 11)):
        dxx = (x - 0.5)
        w_ = 0.022 * (1 - abs(dxx) * 0.35)
        cv.shape(rect(x - w_, 0.18, x + w_, 0.52), '#7a5a34', bevel=0.008, gloss=0.4, shadow=0.25, outline=0.5, ow=0.004)
    cv.add('#40e0ff', rgrad(0.5, 0.40, 0.5, '#ffffff', '#000000')[..., 0] * 0.12)
    # the public gallery on both sides
    for sd in (-1, 1):
        for row in range(3):
            y = 0.56 + row * 0.09
            x0 = 0.5 + sd * (0.58 + row * 0.04)
            x1 = 0.5 + sd * (0.80 + row * 0.10)
            tier = poly([(x0, y), (x1, y - 0.03 * sd * 0 - 0.02), (x1, y + 0.06), (x0, y + 0.07)])
            cv.shape(tier, '#5a4430', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.5, ow=0.004)
            n = 6 + row
            for j in range(n):
                x = x0 + (x1 - x0) * (j + 0.5) / n
                yy = y - 0.004 + (0.0 if True else 0)
                colr = ['#5a6a8a', '#8a5a4a', '#4a7a6a', '#8a7a4a', '#6a4a7a'][(j + row) % 5]
                cv.shape(ell(x, yy - 0.005, 0.016, 0.022), colr, bevel=0.006, gloss=0.2, shadow=0.15, outline=0.5, ow=0.003)
                cv.shape(ell(x, yy - 0.036, 0.0095), '#c89a74', bevel=0.003, shadow=0, outline=0.4, ow=0.003)
    # the floor
    cv.over(vgrad('#2a2420', '#3a3028', 0.62, 1.0), band(0.62, 1.1) * ell(0.5, 0.86, 0.62, 0.28, soft=8))
    cv.over('#c08a48', ring(0.5, 0.84, 0.36, 0.11, 0.006) * 0.6)
    # the bench and its three judges
    jb = 0.565
    for (x, kind) in ((0.30, 'human'), (0.50, 'light'), (0.70, 'machine')):
        cv.shape(rrect(x - 0.06, jb - 0.20, x + 0.06, jb - 0.03, 0.02), '#4a3420', bevel=0.012, gloss=0.4, shadow=0.3, outline=0.55)
        if kind == 'human':
            human(cv, x, jb + 0.03, 0.24, d=1, body='#1e1e26', hair='#d8d8d8', arm=0, arm2=0, sh=0)
            cv.over('#f4f2ee', poly([(x - 0.012, jb - 0.17), (x + 0.012, jb - 0.17), (x, jb - 0.14)]))
        elif kind == 'light':
            m, hand, (hx, hy), hr = fig(x, jb + 0.03, 0.24, 1, arm=0, arm2=0)
            mm = union(m, ell(hx, hy, hr))
            cv.glow(mm, '#40e0ff', 0.05, 1.0)
            cv.add('#c8faff', mm * 0.75)
        else:
            cv.shape(rrect(x - 0.04, jb - 0.16, x + 0.04, jb - 0.02, 0.008), '#22282c', bevel=0.008, gloss=0.6, shadow=0.2, outline=0.6)
            glowdot(cv, x, jb - 0.12, 0.010, '#40e0ff', g=3, strength=1.0)
    desk = poly([(0.10, jb - 0.04), (0.90, jb - 0.04), (0.94, jb + 0.07), (0.06, jb + 0.07)])
    cv.shape(desk, agrad('#d0a060', '#7a5028', 60), bevel=0.015, gloss=0.6, shadow=0.4, outline=0.6)
    cv.over('#5a3a1c', band(jb + 0.02, jb + 0.07) * desk * 0.5)
    cv.shape(ell(0.5, jb + 0.01, 0.028, 0.022), '#f0d070', bevel=0.008, gloss=0.8, shadow=0, outline=0.5)
    # two identical people, original and copy, before the bench
    for x in (0.44, 0.56):
        human(cv, x, 0.94, 0.30, d=1, body='#c86a3a', legs='#3a3a44', hair='#3a2414', back=True, arm=0, arm2=0, sh=0.3,
              rim='#7fe8ff', rimdir=(-0.004, 0.004), rimk=0.4)
    return fin(cv, 'gold', 'gold')


# ============================================================== 12. Starwisp
def hexmesh(cv, cx, cy, R, k, ang, cell, rimw, glints=True, col='#dfe6f0', mesh_a=0.5, seed=3):
    u, v = lcoords(cx, cy, ang, k)
    inside = Z() + 1.0
    edgem = Z()
    for a in (30, 90, 150):
        r_ = math.radians(a)
        proj = np.abs(u * math.cos(r_) + v * math.sin(r_))
        lim = R * math.sqrt(3) / 2
        inside = inside * np.clip((lim - proj) * U * 0.9 + 0.5, 0, 1)
    # rim: distance to the hexagon edge
    dist = Z() + 9.0
    for a in (30, 90, 150):
        r_ = math.radians(a)
        proj = np.abs(u * math.cos(r_) + v * math.sin(r_))
        dist = np.minimum(dist, R * math.sqrt(3) / 2 - proj)
    edgem = np.clip(1 - np.abs(dist) / rimw, 0, 1) * np.clip(1 - np.maximum(-dist, 0) * 1e3, 0, 1)
    kk = 2 * math.pi / cell
    fh = Z()
    for a in (0, 60, 120):
        r_ = math.radians(a)
        fh = fh + np.cos(kk * (u * math.cos(r_) + v * math.sin(r_)))
    walls = np.clip((0.0 - fh) * 1.2, 0, 1) * inside
    cv.add(col, walls * mesh_a)
    cv.add(col, inside * 0.05)
    cv.add(col, edgem)
    cv.glow(edgem, '#b8a8ff', rimw * 2, 0.5)
    if glints:
        rr = np.random.default_rng(seed)
        nodes = np.clip((-1.25 - fh) * 4, 0, 1) * inside
        sp = (noise(rr, 40 if ICON else 70, 1) > 0.62).astype(np.float32)
        cv.glow(nodes * sp, '#ffffff', mw(0.006, 0.003), 0.9)
        cv.add('#ffffff', nodes * sp)
    return inside


def hz_starwisp():
    cv = Canvas(90112)
    cv.fill(vgrad('#020106', '#060410'))
    starfield(cv, mw(24, 110), 0.7, big=mw(0, 2))
    if ICON:
        bm = taper(0.50, 1.15, 0.53, 0.50, 0.56, 0.62, soft=10)
        cv.add('#8a50ff', blur(bm, 0.04) * 0.40)
        cv.add('#d0b8ff', blur(taper(0.50, 1.15, 0.53, 0.50, 0.10, 0.18, soft=6), 0.03) * 0.25)
        hexmesh(cv, 0.53, 0.47, 0.38, 0.55, 12, 0.058, 0.012, mesh_a=0.38)
        return fin(cv, 'gold', 'gold')
    milkyway(cv, 0.6, 0.2, ang=-10, width=0.2, strength=0.12)
    # the beam station of a habitat, the great ring lens, the mesh riding the beam
    stx, sty = -0.14, 0.86
    lx_, ly_ = 0.18, 0.70
    cv.add('#8a50ff', blur(taper(stx, sty, lx_, ly_, 0.03, 0.06), 0.01) * 0.6)
    beam = taper(lx_, ly_, 0.80, 0.37, 0.10, 0.44, soft=10)
    cv.add('#8a50ff', blur(beam, 0.03) * 0.35)
    shim = np.clip((noise(cv.rng, 30, 2) - 0.4) * 2, 0, 1)
    cv.add('#c8b0ff', blur(beam, 0.01) * shim * 0.18)
    lens = rot(ring(lx_, ly_, 0.045, 0.13, 0.010), -28, lx_, ly_)
    cv.shape(lens, '#c8c0e0', bevel=0.004, gloss=0.6, shadow=0, outline=0.5, ow=0.003)
    cv.glow(lens, '#a080ff', 0.02, 0.6)
    cv.add('#d8c8ff', rot(ell(lx_, ly_, 0.035, 0.115, soft=6), -28, lx_, ly_) * 0.25)
    OH.cyl_hab(cv, stx - 0.04, sty + 0.04, 0.24, 0.09, 25, col='#cdd2d8', win='#ffd890', petals=False, nwin=1, sh=0.2)
    em = ell(stx + 0.03, sty - 0.03, 0.035)
    cv.shape(em, '#3a2a6a', bevel=0.012, gloss=0.8, shadow=0, outline=0.6)
    cv.glow(em, '#b080ff', 0.05, 1.0)
    hexmesh(cv, 0.80, 0.35, 0.33, 0.50, 18, 0.03, 0.005)
    return fin(cv, 'gold', 'gold')


# ============================================================== 13. The Mercury Quarry
def hz_mercury_quarry():
    cv = Canvas(90113)
    if ICON:
        cv.fill(vgrad('#050302', '#140804'))
        starfield(cv, 16, 0.6, big=0)
        _sun_disc(cv, 1.03, -0.03, 0.27, corona=0.9, reach=0.8)
        cx, cy, r = 0.44, 0.60, 0.34
        mf = rock_field(cv, cx, cy, r, '#8e8680', mare=0.2, ncr=10, crater=0.8)
        disc, lam = orb(cv, cx, cy, r, mf, light=(0.75, -0.6, 0.35), amb=0.05, gamma=0.8)
        tr = rot(ell(cx, cy + 0.02, 0.28, 0.10), 22, cx, cy) * band(cy - 0.2, cy + 0.03)
        tr = arc(cx, cy + 0.04, 0.28, 0.10, 190, 340, 0.05)
        tr = rot(tr, 22, cx, cy) * disc
        cv.glow(tr, '#ff7a20', 0.04, 0.9)
        cv.shape(tr, vgrad('#ffe080', '#d04a10', cy - 0.25, cy), bevel=0.01, depth=-1, gloss=0.3, shadow=0, outline=0.5)
        pts = [(0.66 + 0.30 * t, 0.36 - 0.30 * t, 0.010 * (1 - 0.6 * t)) for t in np.linspace(0, 1, 8)]
        pm = OH.dots(pts)
        cv.glow(pm, '#ffb050', 0.02, 0.9)
        cv.add('#ffffff', pm)
        return fin(cv, 'gold', 'gold')
    cv.fill(vgrad('#040202', '#0e0604'))
    starfield(cv, 70, 0.6, big=1)
    _sun_disc(cv, 1.42, 0.30, 0.50, corona=1.0, reach=1.2)
    # the collector cloud near the Sun
    rr = np.random.default_rng(13)
    fl = Z()
    for i in range(70):
        x = 0.78 + 0.45 * rr.random()
        y = 0.08 + 0.80 * rr.random()
        s = 0.004 + 0.010 * rr.random()
        fl = union(fl, rot(rect(x - s, y - s * 0.5, x + s, y + s * 0.5, soft=0.8), rr.random() * 180, x, y))
    cv.add('#fff4d8', fl * 0.85)
    cv.glow(fl, '#ffd890', 0.006, 0.6)
    # Mercury and its glowing pit
    cx, cy, r = 0.16, 1.06, 0.64
    mf = rock_field(cv, cx, cy, r, '#8e8680', mare=0.2, ncr=30, crater=0.35)
    disc, lam = orb(cv, cx, cy, r, mf, light=(0.85, -0.45, 0.25), amb=0.05, gamma=0.8)
    pit = ells([(0.20, 0.60, 0.16, 0.05), (0.12, 0.62, 0.08, 0.04), (0.28, 0.61, 0.07, 0.035)], soft=1.0) * disc
    cv.glow(pit, '#ff6a10', 0.05, 0.9)
    cv.shape(pit, vgrad('#ffe890', '#b83a08', 0.56, 0.66), bevel=0.02, depth=-1.2, gloss=0.3, shadow=0, outline=0.5)
    terr = union(arc(0.20, 0.61, 0.12, 0.035, 0, 360, 0.003), arc(0.20, 0.61, 0.085, 0.024, 0, 360, 0.003)) * pit
    cv.mul(terr, 0.4)
    # mass-driver tracks to the limb and the stream of cargo
    trk = lines([((0.30, 0.62), (0.75, 0.50)), ((0.31, 0.635), (0.76, 0.515))], 0.005)
    cv.shape(trk * disc, '#c8ccd2', bevel=0, shadow=0, outline=0.4, ow=0.003)
    cv.add('#ffd890', OH.dots([(0.30 + 0.45 * t, 0.627 - 0.12 * t, 0.003) for t in np.linspace(0, 1, 16)]) * disc)
    pts = [(0.78 + 0.32 * t, 0.50 - 0.16 * t - 0.05 * t * t, 0.006 * (1 - 0.5 * t)) for t in np.linspace(0, 1, 22)]
    pm = OH.dots(pts)
    cv.glow(pm, '#ffb050', 0.012, 0.9)
    cv.add('#ffffff', pm)
    # a habitat in the foreground
    OH.cyl_hab(cv, -0.02, 0.24, 0.30, 0.11, -12, col='#d8dce2', win='#ffd890', lit=1, petals=True, pcol='#f4f0e2', popen=24, plen=0.6, hinge=1, nwin=2)
    return fin(cv, 'gold', 'gold')


# ============================================================== 14. The Earth Embassy
def handshake(cv, cx, cy, r):
    cv.shape(ell(cx, cy, r), agrad('#ffe890', '#b07a1c', 50), bevel=r * 0.3, gloss=0.7, shadow=0, outline=0.6, ow=mw(0.008, 0.004))
    s = r
    left = union(rrect(cx - s * 0.85, cy - s * 0.10, cx - s * 0.05, cy + s * 0.28, s * 0.1),
                 rrect(cx - s * 0.20, cy - s * 0.24, cx + s * 0.35, cy + s * 0.18, s * 0.16))
    right = union(rrect(cx + s * 0.05, cy - s * 0.30, cx + s * 0.85, cy + s * 0.06, s * 0.1),
                  rrect(cx - s * 0.30, cy - s * 0.04, cx + s * 0.22, cy + s * 0.30, s * 0.16))
    cv.shape(left, '#f4f6f8', bevel=s * 0.1, gloss=0.5, shadow=0.2, outline=0.6, ow=mw(0.006, 0.003))
    cv.shape(right, '#3a7ad0', bevel=s * 0.1, gloss=0.5, shadow=0.2, outline=0.6, ow=mw(0.006, 0.003))
    cv.over('#1a3a6a', lines([((cx - s * 0.22 + s * 0.12 * i, cy + s * 0.0), (cx - s * 0.22 + s * 0.12 * i, cy + s * 0.25)) for i in range(4)], mw(0.006, 0.002)) * right * 0.6)


def hz_earth_embassy():
    cv = Canvas(90114)
    if ICON:
        cv.fill(vgrad('#01030a', '#06102a'))
        starfield(cv, 24, 0.7, big=0)
        earth(cv, 0.50, 1.30, 0.66, light=(-0.3, -0.85, 0.45))
        cx, cy = 0.55, 0.42
        OH.wheel(cv, cx, cy, 0.33, k=0.38, tilt=-6, tube=0.048, col='#f2f4f6', spokes=6, hub=0.0, win='#ffe0a0', nwin=9)
        handshake(cv, cx, cy, 0.105)
        return fin(cv, 'gold', 'gold')
    # the council hall: a glass wall onto the full Earth, the station's ring arching away overhead
    cv.fill(vgrad('#010208', '#040a1c'))
    starfield(cv, 80, 0.7, big=1)
    earth(cv, 0.52, 0.68, 0.50, light=(-0.1, -0.2, 1.0), amb=0.15)
    arcm = arc(0.52, 1.05, 1.05, 0.95, 200, 340, 0.06)
    cv.shape(arcm, agrad('#f2f4f6', '#8a929c', 80), bevel=0.02, gloss=0.6, shadow=0, outline=0.6)
    cv.add('#ffe0a0', OH.dots([(0.52 + 1.05 * math.cos(math.radians(a)), 1.05 + 0.95 * math.sin(math.radians(a)), 0.004) for a in np.linspace(205, 335, 30)]))
    win = rrect(-0.30, 0.03, 1.30, 0.64, 0.0)
    outside = cv.img.copy()
    cv.fill(vgrad('#1a2234', '#0c1220'))
    cv.img = cv.img * (1 - win[..., None]) + outside * win[..., None]
    mull = lines([((x, 0.02), (0.5 + (x - 0.5) * 1.15, 0.65)) for x in np.linspace(-0.2, 1.2, 8)], 0.012)
    cv.shape(mull, '#2a3040', bevel=0.004, gloss=0.4, shadow=0, outline=0.5, ow=0.003)
    cv.shape(band(0.02, 0.035), '#c8a050', bevel=0.006, gloss=0.6, shadow=0, outline=0.5, ow=0.003)
    cv.shape(band(0.635, 0.66), '#c8a050', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.5, ow=0.003)
    cv.over(vgrad('#1c2638', '#0a101c', 0.66, 1.0), band(0.66, 1.1))
    cv.add('#6fa8ff', ell(0.52, 0.70, 0.7, 0.10, soft=20) * band(0.66, 1.1) * 0.25)
    # Earth delegates on the far side
    for (x, colr) in ((0.24, '#2a3448'), (0.37, '#3a3a40'), (0.50, '#24304a'), (0.63, '#3a3a40'), (0.76, '#2a3448')):
        human(cv, x, 0.83, 0.26, d=1, body=colr, hair='#2a1e16', arm=(60, 90), sh=0, rim='#9fd0ff', rimdir=(0.0, 0.004), rimk=0.6)
    table = ell(0.50, 0.80, 0.44, 0.075)
    cv.shape(table, agrad('#d8b070', '#7a5028', 70), bevel=0.02, gloss=0.6, shadow=0.4, outline=0.6)
    cv.over('#f0d070', ring(0.50, 0.80, 0.44, 0.075, 0.008) * 0.9)
    cv.shape(ell(0.50, 0.80, 0.06, 0.016), '#2a62b8', bevel=0.006, gloss=0.7, shadow=0, outline=0.4)
    # habitat delegates on the near side, in the clothes of many hulls
    for (x, colr) in ((0.12, '#c86a3a'), (0.33, '#3a8a5a'), (0.52, '#8a4a8a'), (0.71, '#d0a030'), (0.90, '#3a8aa0')):
        human(cv, x, 1.06, 0.34, d=1, body=colr, hair=['#2a1e16', '#c8a070', '#1a1a1a', '#8a4a2a', '#d8d8d8'][int(x * 10) % 5], back=True, sh=0.3,
              rim='#9fd0ff', rimdir=(0.0, 0.004), rimk=0.5)
    return fin(cv, 'gold', 'gold')


# ============================================================== 15. The Great Fresnel Lens
def fresnel(cv, cx, cy, R, k, ang, nz=6, film='#cfd4dc', sheen='#f0c860', a=0.75, rimw=None):
    u, v = lcoords(cx, cy, ang, k)
    rho = np.sqrt(u * u + v * v) / R
    disc = np.clip((1 - rho) * R * U * k * 1.2 + 0.5, 0, 1)
    q = (rho ** 2) * nz
    fz = OH.smooth(np.abs((q % 1.0) - 0.5), 0.22, 0.27)
    sh = np.clip(0.5 + 0.5 * np.cos(np.arctan2(v, u) - 2.3), 0, 1)
    col = full3(film) * (0.55 + 0.45 * sh[..., None])
    col = col * (1 - 0.35 * sh[..., None] ** 3) + C(sheen) * 0.35 * sh[..., None] ** 3
    cv.over(np.clip(col, 0, 1), disc * fz * a)
    rw = rimw or mw(0.012, 0.005)
    rim = np.clip(1 - np.abs(rho - 1) * R / rw, 0, 1) * np.clip(1 - np.abs(rho - 1) * 4, 0, 1)
    cv.add('#f8e0a0', rim * 0.9)
    return disc


def hz_great_fresnel_lens():
    cv = Canvas(90115)
    cv.fill(vgrad('#010102', '#04040a'))
    starfield(cv, mw(30, 120), 0.75, big=mw(0, 2))
    if ICON:
        cx, cy = 0.53, 0.52
        bm_in = line([(-0.05, 0.86), (cx, cy)], 0.020, soft=1.0)
        cv.glow(bm_in, '#ffb040', 0.025, 0.8)
        cv.add('#ffe090', bm_in)
        fresnel(cv, cx, cy, 0.40, 0.48, 28, nz=5, a=0.85)
        bm_out = taper(cx, cy, 1.05, 0.20, 0.020, 0.006)
        cv.glow(bm_out, '#ffb040', 0.025, 0.8)
        cv.add('#fff0b0', bm_out)
        cv.glow(ell(cx, cy, 0.02), '#ffd070', 0.04, 1.0)
        return fin(cv, 'gold', 'gold')
    milkyway(cv, 0.5, 0.35, ang=-25, width=0.22, strength=0.12)
    sunstar(cv, -0.18, 0.64, 0.007, col='#fff6e0', glow='#ffe0a0', spikes=4, slen=0.06, halo=5)
    K.planet(cv, 0.06, 0.16, 0.022, 'saturn', light=(-0.7, -0.3))
    cx, cy = 0.55, 0.47
    bm_in = line([(XMIN - 0.05, 0.62), (cx, cy)], 0.010, soft=1.0)
    cv.glow(bm_in, '#ffb040', 0.015, 0.8)
    cv.add('#ffe090', bm_in)
    fresnel(cv, cx, cy, 0.62, 0.30, 10, nz=9, a=0.65)
    bm_out = taper(cx, cy, XMAX + 0.05, 0.33, 0.010, 0.0035)
    cv.glow(bm_out, '#ffb040', 0.015, 0.8)
    cv.add('#fff0b0', bm_out)
    cv.glow(ell(cx, cy, 0.012), '#ffd070', 0.03, 1.0)
    # the tending habitat at the rim, with its little craft
    hx, hy = OH.T(cx, cy, 10)(0.62, 0.0)
    hx, hy = hx + 0.02, hy + 0.06
    OH.wheel(cv, hx, hy, 0.065, k=0.45, tilt=10, tube=0.013, col='#e8ecf0', spokes=4, hub=0.013, win='#ffd890', nwin=6)
    for (x, y) in ((hx - 0.10, hy - 0.10), (hx - 0.05, hy + 0.10), (hx + 0.06, hy - 0.08)):
        cv.shape(rrect(x - 0.008, y - 0.005, x + 0.008, y + 0.005, 0.002), '#d8a040', bevel=0.003, gloss=0.5, shadow=0, outline=0.5, ow=0.003)
        glowdot(cv, x + 0.01, y, 0.002, '#9fd8ff', g=3)
    return fin(cv, 'gold', 'gold')


# ============================================================== 16. Medusa
def medusa(cv, cx, cy, rx, ry, sx, sy, n=14, flash=0.5):
    """The great bell sail ahead (cx, cy), the ship (sx, sy) behind it on cables, a pulse between them."""
    top = [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 48)]
    rimpts = []
    N = n * 6
    for i in range(N + 1):
        t = i / N
        x = cx + rx - 2 * rx * t
        y = cy + ry * 0.16 * math.sin(math.pi * t) + abs(math.sin(math.pi * n * t)) * ry * 0.10
        rimpts.append((x, y))
    bm = poly(top + rimpts)
    fx, fy = cx + (sx - cx) * flash, cy + (sy - cy) * flash
    ol = mw(0.008, 0.0035)
    # cables from the scallop points to the ship
    anchors = [(cx + rx - 2 * rx * (j + 0.5) / n, cy + ry * 0.16 * math.sin(math.pi * (j + 0.5) / n) + ry * 0.10) for j in range(n)]
    cm = lines([(a, (sx, sy)) for a in anchors], mw(0.005, 0.0016))
    cv.add('#a8c0e0', cm * 0.75)
    # the bell: translucent, lit from below by the pulse
    g = vgrad('#5a78b8', '#eef4ff', cy - ry, cy + ry * 0.25)
    cv.over(g, bm * 0.88)
    cv.add('#ffffff', bm * rgrad(fx, fy, ry * 3.0, '#ffffff', '#000000')[..., 0] * 0.65)
    ribs = lines([((cx, cy - ry), a) for a in anchors[::1]], mw(0.006, 0.002))
    cv.mul(ribs * bm, 0.18)
    cv.add('#ffffff', rim_of(bm, 0.0, -0.004) * 0.6)
    cv.over('#1a2a50', np.clip(blur(bm, 0.002) * 2.5 - bm, 0, 1) * 0.6)
    # the pulse
    cv.add('#cfe0ff', rgrad(fx, fy, ry * 2.2, '#ffffff', '#000000')[..., 0] ** 2 * 0.7)
    cv.glow(ell(fx, fy, ry * 0.25), '#cfe0ff', ry * 1.6, 1.0)
    sunstar(cv, fx, fy, ry * 0.05, col='#ffffff', glow='#bcd0ff', spikes=4, slen=ry * 1.3, sw=mw(0.008, 0.003), halo=4, rot0=45)
    cv.glow(ell(fx, fy, ry * 0.10), '#ffffff', ry * 0.6, 1.0)
    cv.add('#ffffff', ell(fx, fy, ry * 0.08, soft=2))
    # the ship with its winch drums
    s = ry * 0.45
    hull = union(rrect(sx - s * 0.35, sy - s * 0.3, sx + s * 0.35, sy + s * 1.1, s * 0.15), ell(sx, sy - s * 0.3, s * 0.35, s * 0.15))
    cv.shape(hull, OH.cyl_col('#b8c0ca', sx, sy, 90, s * 0.7, -1, 0.2, 0.5), bevel=0, gloss=0, shadow=0, outline=0.6, ow=ol, grad=0)
    cv.shape(rrect(sx - s * 0.6, sy - s * 0.05, sx + s * 0.6, sy + s * 0.25, s * 0.1), '#d8a040', bevel=s * 0.1, gloss=0.6, shadow=0, outline=0.6, ow=ol)
    cv.add('#ffd890', OH.dots([(sx - s * 0.15 + s * 0.15 * i, sy + s * 0.6, max(0.002, s * 0.05)) for i in range(3)]))
    return bm


def hz_medusa():
    cv = Canvas(90116)
    cv.fill(vgrad('#020820', '#071640'))
    starfield(cv, mw(26, 110), 0.75, big=mw(0, 2))
    if ICON:
        medusa(cv, 0.57, 0.34, 0.33, 0.22, 0.57, 0.84, n=10, flash=0.55)
        return fin(cv, 'gold', 'gold')
    milkyway(cv, 0.5, 0.5, ang=30, width=0.25, strength=0.10, col='#a8c0ff')
    # the deep-space habitat and its spacecraft yard behind
    hx, hy = -0.04, 0.62
    OH.ball(cv, hx, hy, 0.12, '#cdd4dc', (-0.6, -0.6))
    cv.add('#ffd890', band(hy - 0.012, hy + 0.012) * ell(hx, hy, 0.115) * 0.85)
    yard = Z()
    for (x0, x1, y0, y1) in ((0.08, 0.30, 0.64, 0.80),):
        yard = union(yard, lines([((x0, y0), (x1, y0)), ((x0, y1), (x1, y1)), ((x1, y0), (x1, y1))], 0.007))
        yard = union(yard, lines([((x0 + (x1 - x0) * i / 6, y0), (x0 + (x1 - x0) * (i + 1) / 6, y1)) for i in range(6)], 0.0035))
    cv.shape(yard, '#8a929c', bevel=0.003, gloss=0.4, shadow=0, outline=0.5, ow=0.003)
    cv.shape(rrect(0.13, 0.69, 0.25, 0.75, 0.01), '#c8ccd2', bevel=0.008, gloss=0.5, shadow=0, outline=0.55)
    cv.shape(ell(0.21, 0.66, 0.05, 0.03) * band(0, 0.66), '#e0e8f4', bevel=0.006, gloss=0.4, shadow=0, outline=0.5)
    cv.add('#ffd890', OH.dots([(0.08 + 0.044 * i, 0.64, 0.003) for i in range(6)]))
    medusa(cv, 0.66, 0.30, 0.42, 0.24, 0.70, 0.92, n=12, flash=0.55)
    return fin(cv, 'gold', 'gold')


# ============================================================== 17. The Martian Polar Mirror
def mars_south(cv, cx, cy, r, light):
    rr = cv.rng
    col = rock_field(cv, cx, cy, r, '#c0603a', mare=0.35, ncr=6, crater=0.5, dark='#7a3418')
    dy = (YN - cy) / r
    capm = OH.smooth(dy + (noise(rr, 6.0 / r, 3) - 0.5) * 0.12, 0.68, 0.74)
    col = col * (1 - capm[..., None]) + C('#f4f2ee') * capm[..., None]
    disc, lam = orb(cv, cx, cy, r, col, light=light, amb=0.06, gamma=0.8, atmo='#ff9a6a', atmo_s=0.6)
    return disc, capm


def mirror_disc(cv, cx, cy, rx, ry, ang, ripple=0.0):
    m = rot(ell(cx, cy, rx, ry), ang, cx, cy)
    g = agrad('#ffffff', '#7a8494', 35 - ang)
    if ripple:
        u, v = OH.local(cx, cy, ang)
        g = g * (0.86 + 0.14 * np.sin(u / rx * 9 + v / ry * 2.0))[..., None]
    cv.shape(m, np.clip(g, 0, 1), bevel=mw(0.012, 0.006), gloss=0.9, shadow=0, outline=0.6, ow=mw(0.008, 0.004))
    cv.over('#5a6270', rot(ring(cx, cy, rx * 0.96, ry * 0.94, mw(0.008, 0.003)), ang, cx, cy) * 0.7)
    return m


def hz_martian_polar_mirror():
    cv = Canvas(90117)
    cv.fill(vgrad('#030204', '#0a0608'))
    starfield(cv, mw(22, 100), 0.7, big=mw(0, 2))
    if ICON:
        mx, my, mr = 0.48, 0.38, 0.28
        disc, capm = mars_south(cv, mx, my, mr, light=(0.75, -0.25, 0.6))
        cap_pt = (0.50, 0.62)
        # sunlight onto the mirror from the right, and the reflected shaft onto the pole
        cv.add('#fff4d8', blur(taper(1.10, 0.62, 0.74, 0.80, 0.10, 0.20), 0.02) * 0.15)
        shaft = taper(0.73, 0.82, cap_pt[0], cap_pt[1], 0.26, 0.12, soft=8)
        cv.add('#fff0c8', blur(shaft, 0.02) * 0.62)
        cv.add('#ffffff', blur(taper(0.73, 0.82, cap_pt[0], cap_pt[1], 0.08, 0.04), 0.01) * 0.35)
        for (x, y, s) in ((0.38, 0.64, 0.05), (0.46, 0.68, 0.06), (0.58, 0.66, 0.045)):
            cv.add('#ffffff', blur(ell(x, y, s, s * 0.6), 0.02) * 0.35)
        mirror_disc(cv, 0.73, 0.82, 0.21, 0.075, 18)
        cv.add('#ffffff', rot(ell(0.67, 0.80, 0.09, 0.022, soft=6), 18, 0.67, 0.80) * 0.6)
        return fin(cv, 'gold', 'gold')
    mx, my, mr = 0.36, 0.36, 0.36
    disc, capm = mars_south(cv, mx, my, mr, light=(0.8, -0.2, 0.55))
    cap_pt = (0.40, 0.67)
    cv.add('#fff4d8', blur(taper(XMAX + 0.1, 0.55, 0.96, 0.76, 0.16, 0.30), 0.03) * 0.12)
    shaft = taper(0.96, 0.76, cap_pt[0], cap_pt[1], 0.30, 0.16, soft=10)
    cv.add('#fff0c8', blur(shaft, 0.03) * 0.55)
    cv.add('#ffffff', blur(taper(0.96, 0.76, cap_pt[0], cap_pt[1], 0.09, 0.05), 0.012) * 0.3)
    rr = np.random.default_rng(17)
    for i in range(12):
        x = 0.20 + 0.40 * rr.random()
        y = 0.66 + 0.10 * rr.random()
        s = 0.03 + 0.04 * rr.random()
        cv.add('#ffffff', blur(ell(x, y, s, s * 0.5), 0.02) * 0.28)
    mirror_disc(cv, 0.96, 0.76, 0.30, 0.10, 14, ripple=1.0)
    cv.add('#ffffff', rot(ell(0.86, 0.74, 0.12, 0.025, soft=8), 14, 0.86, 0.74) * 0.55)
    # the habitat hull in the foreground, tending craft at the mirror
    hull = rot(rrect(-0.55, 0.82, 0.30, 1.30, 0.2), 10, -0.1, 1.0)
    cv.shape(hull, OH.cyl_col('#d0d4da', -0.1, 1.05, 10, 0.48, -1, 0.15, 0.4), bevel=0, gloss=0, shadow=0, outline=0.6, grad=0)
    cv.add('#ffd890', rot(rects([(-0.5 + 0.05 * i, 0.86, -0.48 + 0.05 * i, 0.875) for i in range(15)]), 10, -0.1, 1.0) * hull * 0.9)
    cv.over('#7a8088', rot(band(0.92, 0.93), 10, -0.1, 1.0) * hull * 0.6)
    for (x, y) in ((0.70, 0.66), (1.18, 0.86), (0.82, 0.90)):
        cv.shape(rrect(x - 0.012, y - 0.007, x + 0.012, y + 0.007, 0.003), '#e0b040', bevel=0.004, gloss=0.5, shadow=0, outline=0.5, ow=0.003)
        glowdot(cv, x - 0.014, y, 0.0025, '#9fd8ff', g=3)
    return fin(cv, 'gold', 'gold')


# ============================================================== 18. The Lightcast Terminal
def torus(cv, cx, cy, rx, ry, tube, tilt=0.0, col='#eef0f2', band_col='#d8a838', part='both', win='#ffe0a0', nwin=10):
    ringm = rot(sub(ell(cx, cy, rx + tube, ry + tube * 0.8), ell(cx, cy, rx - tube, max(0.004, ry - tube * 0.6))), tilt, cx, cy)
    frontsel = rot(rect(XMIN - 1, cy, XMAX + 1, 3, soft=1.0), tilt, cx, cy)
    if part in ('back', 'both'):
        cv.shape(ringm * (1 - frontsel), darken(col, 0.35), bevel=tube * 0.8, depth=1.4, gloss=0.3, shadow=0, outline=0.5, ow=mw(0.008, 0.004))
    if part in ('front', 'both'):
        fm = ringm * frontsel
        cv.shape(fm, col, bevel=tube * 0.8, depth=1.5, gloss=0.6, shadow=0, outline=0.55, ow=mw(0.008, 0.004))
        bm = rot(ring(cx, cy, rx, ry, tube * 0.35), tilt, cx, cy) * frontsel
        cv.shape(bm, band_col, bevel=tube * 0.15, gloss=0.7, shadow=0, outline=0.3, ow=mw(0.005, 0.002))
        t = math.radians(tilt)
        ds = []
        for a in np.linspace(20, 160, nwin):
            x, y = rx * math.cos(math.radians(a)), (ry + tube * 0.5) * math.sin(math.radians(a))
            ds.append((cx + x * math.cos(t) + y * math.sin(t), cy - x * math.sin(t) + y * math.cos(t), max(0.003, tube * 0.12)))
        wm = OH.dots(ds) * fm
        cv.add(win, wm)
    return ringm


def hz_lightcast_terminal():
    cv = Canvas(90118)
    cv.fill(vgrad('#020614', '#081a40'))
    starfield(cv, mw(24, 110), 0.75, big=mw(0, 2))
    if ICON:
        cx, cy = 0.53, 0.80
        torus(cv, cx, cy, 0.32, 0.10, 0.05, part='back')
        col_ = taper(cx, cy, cx, -0.05, 0.22, 0.10, soft=6)
        cv.add('#cfe0ff', blur(col_, 0.03) * 0.45)
        cv.add('#ffffff', blur(taper(cx, cy, cx, -0.05, 0.05, 0.02), 0.008) * 0.9)
        m, hand, (hx, hy), hr = fig(cx, 0.66, 0.38, 1, arm=12, arm2=12)
        mm = union(m, ell(hx, hy, hr))
        cv.add('#ffffff', np.clip(blur(mm, 0.004) * 2.2 - shift(mm, 0, 0) * 0.9, 0, 1) * 0.9)
        cv.add('#e8f0ff', mm * 0.30)
        cv.glow(mm, '#9fc8ff', 0.03, 0.4)
        torus(cv, cx, cy, 0.32, 0.10, 0.05, part='front')
        return fin(cv, 'gold', 'gold')
    milkyway(cv, 0.6, 0.3, ang=-12, width=0.22, strength=0.12)
    # the far habitat at the other end of the beam
    fx, fy = 1.13, 0.22
    OH.cyl_hab(cv, fx, fy, 0.14, 0.05, -15, col='#d8dce2', win='#ffd890', petals=False, nwin=1, sh=0.1)
    # the terminal ring and its beam
    cx, cy = 0.20, 0.44
    torus(cv, cx, cy, 0.30, 0.17, 0.045, tilt=-12, part='back')
    bm = line([(cx, cy), (fx - 0.06, fy + 0.01)], 0.005, soft=1.0)
    cv.glow(bm, '#cfe0ff', 0.015, 0.9)
    cv.add('#ffffff', bm)
    cv.glow(ell(cx, cy, 0.03), '#ffffff', 0.05, 0.9)
    cv.shape(ell(cx, cy, 0.035), '#d8a838', bevel=0.012, gloss=0.7, shadow=0, outline=0.5)
    torus(cv, cx, cy, 0.30, 0.17, 0.045, tilt=-12, part='front', nwin=14)
    # the glass concourse below the ring: travellers asleep on their couches
    gx0, gy0, gx1, gy1 = -0.24, 0.70, 0.62, 0.97
    cv.shape(rrect(gx0 - 0.015, gy0 - 0.015, gx1 + 0.015, gy1 + 0.02, 0.05), '#d8dce2', bevel=0.02, gloss=0.6, shadow=0.3, outline=0.6)
    gm = rrect(gx0, gy0, gx1, gy1, 0.04)
    cv.over(vgrad('#3a2a18', '#7a5a30', gy0, gy1), gm)
    cv.add('#ffc870', rgrad((gx0 + gx1) / 2, gy0, 0.5, '#ffffff', '#000000')[..., 0] * gm * 0.35)
    for i, x in enumerate(np.linspace(gx0 + 0.10, gx1 - 0.10, 5)):
        couch(cv, x, gy1 - 0.04, 0.15, d=1, col='#e8dcc0', body=['#4a6a9a', '#8a4a4a', '#4a7a5a', '#7a6a3a', '#5a4a7a'][i], up=0.0)
    cv.over('#1a2a40', rects([(x - 0.006, gy0, x + 0.006, gy1) for x in np.linspace(gx0 + 0.17, gx1 - 0.17, 4)]) * gm * 0.7)
    cv.add('#ffffff', poly([(gx0 + 0.05, gy0), (gx0 + 0.15, gy0), (gx0 + 0.02, gy1), (gx0 - 0.08, gy1)], soft=6) * gm * 0.10)
    # the inset: the mirror-image hall at the far end, travellers waking
    ix, iy, ir = 0.98, 0.66, 0.17
    im = ell(ix, iy, ir)
    keep = cv.img.copy()
    cv.fill(vgrad('#5a4020', '#a07840', iy - ir, iy + ir))
    cv.add('#ffd890', rgrad(ix, iy - ir, 0.3, '#ffffff', '#000000')[..., 0] * 0.4)
    for (x, up, colr) in ((ix - 0.10, 1.0, '#4a6a9a'), (ix + 0.02, 0.6, '#8a4a4a'), (ix + 0.13, 0.0, '#4a7a5a')):
        couch(cv, x, iy + 0.10, 0.13, d=-1, col='#e8dcc0', body=colr, up=up, glow='#ffe8b0' if up > 0.5 else None)
    inner = cv.img.copy()
    cv.img = keep * (1 - im[..., None]) + inner * im[..., None]
    cv.shape(ring(ix, iy, ir, ir, 0.016), '#d8a838', bevel=0.008, gloss=0.7, shadow=0.3, outline=0.6)
    cv.add('#cfe0ff', line([(fx - 0.05, fy + 0.03), (ix + 0.06, iy - ir)], 0.002, soft=1.0) * 0.25)
    return fin(cv, 'gold', 'gold')


ICONS = {
    'hz_rubble_pile_cylinder': hz_rubble_pile_cylinder,
    'hz_transit_of_earth_expedition': hz_transit_of_earth_expedition,
    'hz_sleepers_trust': hz_sleepers_trust,
    'hz_heliogyro_fleet': hz_heliogyro_fleet,
    'hz_daisyworld_habitat': hz_daisyworld_habitat,
    'hz_pearsons_lunar_elevator': hz_pearsons_lunar_elevator,
    'hz_astrochicken_hatchery': hz_astrochicken_hatchery,
    'hz_project_longshot': hz_project_longshot,
    'hz_callisto_expedition': hz_callisto_expedition,
    'hz_voyager_rendezvous': hz_voyager_rendezvous,
    'hz_tribunal_of_minds': hz_tribunal_of_minds,
    'hz_starwisp': hz_starwisp,
    'hz_mercury_quarry': hz_mercury_quarry,
    'hz_earth_embassy': hz_earth_embassy,
    'hz_great_fresnel_lens': hz_great_fresnel_lens,
    'hz_medusa': hz_medusa,
    'hz_martian_polar_mirror': hz_martian_polar_mirror,
    'hz_lightcast_terminal': hz_lightcast_terminal,
}

if __name__ == '__main__':
    from sheet import run
    run('icons_r9_wonders_y', 'r9_wonders_y_raw', procs=int(os.environ.get('BY_PROCS', '2')))
