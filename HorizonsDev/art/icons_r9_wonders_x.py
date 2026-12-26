"""Horizons round 9 "Firmament", batch BX: painter "wonders_x" - 16 World Wonders of the Nanotech era.

Every id is ONE scene function rendered as the 64 px button (icon) and the 720 x 480 splash, fin(cv, 'gold', 'gold').
Subjects follow the pedia texts of staging\\BX (after REVIEW_BX: the Jubilee was replaced by the Fallen Astronaut
Memorial; Aragoscope disc up to 800 m; Oberth's mirror warms fields, it does not light cities).

Scene list - one shape and two main colours each (neighbours on the sheet differ in both):
  von_brauns_wheel        fat white spoked wheel + hub          white / Earth blue
  mass_driver_tug         coil-ring track on a lumpy rock       rock brown / copper (pale blue pellets)
  aragoscope              black disc with a bright thin rim     black-white / cool blue nebula
  habitat_prize           gold medal on a striped ribbon        gold / red, warm wood
  kondratyuk_station      long station over the grey Moon       moon grey / steel, flame
  rescue_accord           stubby tug + searchlight + pod        white-red / night blue
  glasers_powersat        flat blue panel slab + round antenna  deep blue / gold sunlight, amber night
  fallen_astronaut_memorial  small silver figure lying in dust  silver-grey / deep blue, one warm light
  fusion_proving_ground   long open truss + violet jet          steel / violet-white
  habitat_compact         cream sheet with a row of seals       cream / dark wood, coloured sashes
  oberths_mirror          round hex mirror + pale beam          silver / pale gold on night Earth
  pirquet_station         ivory riveted cylinder + tanks        ivory-rust / blueprint navy
  l1_sunshade             huge Sun, glitter band, small Earth   white-gold / silver haze
  great_orbital_exposition  glass vaulted hall with flags       crystal white-brass / violet space
  conjunction_relays      Sun + dotted gold arc + two dishes    gold / black-cool blue
  deep_time_beacon        gold sphere studded with reflectors   gold / Earth blue

Notes: the Rescue Accord tug carries plain red bands, not a red cross (the protected emblem is not used).
Von Braun's wheel is drawn with two tubular spokes; the spoke count of the 1952 Collier's station could not be
verified from the sources fetched (UNVERIFIED) - the brief only asks for "spokes and a central hub".
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_fw_a import rects, lines, ells, polys, glowdot, fig, globe, bez, blade
from icons_r3_ow_a import drum, sunglow
from icons_r6_outbound import starfield, sunstar, orb, rock_field, lump, rotf, mw, milkyway
import kit_people as KP

HERE = os.path.dirname(os.path.abspath(__file__))
ICON = (MODE == 'icon')


# ============================================================== helpers
def dots(cv, xs, ys, b, col, s_px=None):
    """Many soft points at once (glitter, city lights, pellets): brightness b per point."""
    s = s_px if s_px is not None else {'icon': 2.2, 'event': 1.2, 'splash': 1.1}.get(MODE, 1.1)
    img = np.zeros((H, W), np.float32)
    xs = np.asarray(xs, np.float64)
    ys = np.asarray(ys, np.float64)
    ok = (xs > XMIN - 0.05) & (xs < XMAX + 0.05) & (ys > -0.05) & (ys < 1.05)
    px = np.clip((X0 + xs[ok] * (U - 1)).astype(int), 0, W - 1)
    py = np.clip((ys[ok] * (U - 1)).astype(int), 0, H - 1)
    np.add.at(img, (py, px), np.asarray(b, np.float32)[ok] if np.ndim(b) else np.full(ok.sum(), b, np.float32))
    img = ndi.gaussian_filter(img, s) * (2 * math.pi * s * s)
    cv.add(col, np.clip(img, 0, 1))


def sample(arr, x, y):
    """Value of a canvas-sized array at normalised (x, y) points."""
    px = np.clip((X0 + np.asarray(x) * (U - 1)).astype(int), 0, W - 1)
    py = np.clip((np.asarray(y) * (U - 1)).astype(int), 0, H - 1)
    return arr[py, px]


def grain(rng, sx, sy):
    """Anisotropic 0..1 texture: sx cells across one unit, sy cells down one unit (wood grain, dust rows)."""
    g = rng.random((max(2, int(sy * H / U) + 2), max(2, int(sx * W / U) + 2))).astype(np.float32)
    im = Image.fromarray((g * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    return np.asarray(im, np.float32) / 255.0


def spark(cv, x, y, r, col='#ffffff', k=1.0):
    """Four-point glint."""
    m = lines([((x - r, y), (x + r, y)), ((x, y - r), (x, y + r))], max(1.2 / U, r * 0.09), soft=1.0)
    d = np.sqrt((XN - x) ** 2 + (YN - y) ** 2)
    cv.add(col, m * np.clip(1 - d / r, 0, 1) * k)
    cv.add(col, ell(x, y, r * 0.18, soft=1.0) * k)


def earth(cv, cx, cy, r, light=(-0.4, -0.75), night=0.06, scale=None, cities=0, seed_light=None):
    """Day-side Earth (globe of round 2) with optional city lights on its dark side."""
    sc = scale or max(1.0, 1.7 / max(r, 0.05))
    disc = globe(cv, cx, cy, r, '#1d5fb0', land='#5e8a48', light=light, night=night, scale=sc, thr=0.55)
    if cities:
        rng = cv.rng
        dx, dy = (XN - cx) / r, (YN - cy) / r
        dz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
        lam = dx * light[0] + dy * light[1] + dz * 0.6
        dark = disc * np.clip((0.12 - lam) * 5, 0, 1)
        a = rng.random(cities) * 6.283
        rr = np.sqrt(rng.random(cities)) * r
        xs, ys = cx + rr * np.cos(a), cy + rr * np.sin(a)
        landn = np.clip((noise(rng, sc * 2.2, 3) - 0.48) * 5, 0, 1)
        b = sample(dark * landn, xs, ys) * (0.4 + 0.6 * rng.random(cities))
        dots(cv, xs, ys, b, '#ffc46a')
    return disc


def night_earth(cv, cx, cy, r, sun=(1.0, -0.2), cities=900, scale=None, lit=0.16):
    """The night side of the Earth: dark oceans, darker land, amber city lights, a thin lit crescent and the
    atmosphere's line on the sunward edge. sun = screen direction towards the Sun."""
    rng = cv.rng
    disc = ell(cx, cy, r, soft=1.5)
    dx, dy = (XN - cx) / r, (YN - cy) / r
    rr = np.sqrt(dx * dx + dy * dy)
    sl = math.hypot(*sun)
    sx, sy = sun[0] / sl, sun[1] / sl
    sc = scale or max(1.0, 1.8 / max(r, 0.05))
    landn = noise(rng, sc, 4)
    landm = np.clip((landn - 0.53) * 8, 0, 1)
    col = full3('#061430') * (1 - landm[..., None]) + C('#0b1716') * landm[..., None]
    t = np.clip(((dx * sx + dy * sy) - (1 - lit)) / lit, 0, 1)
    day = full3('#2f7fd0') * (1 - landm[..., None]) + C('#6a8f4a') * landm[..., None]
    col = col * (1 - t[..., None] ** 1.5) + day * t[..., None] ** 1.5
    cv.over(np.clip(col, 0, 1), disc)
    side = np.clip((dx * sx + dy * sy) * 0.8 + 0.35, 0, 1)
    cv.add('#5fa8ff', np.clip(1 - np.abs(rr - 1.0) * r / 0.012, 0, 1) * side * 0.9)
    cv.add('#3a7fd8', np.clip(1 - np.abs(rr - 1.0) * r / 0.04, 0, 1) * side * 0.35)
    if cities:
        a = rng.random(cities) * 6.283
        rad_ = np.sqrt(rng.random(cities)) * r * 0.98
        xs, ys = cx + rad_ * np.cos(a), cy + rad_ * np.sin(a)
        dark = disc * (1 - t)
        b = sample(dark * (0.25 + landm), xs, ys) * (0.6 + 1.2 * rng.random(cities) ** 2)
        dots(cv, xs, ys, b, '#ffc060')
    return disc, landm


def truss(p0, p1, w, step, lw, lw2=None, third=False):
    """Mask of an open girder between p0 and p1: two chords, cross members and diagonals."""
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    h = w / 2
    a0, a1 = (x0 + nx * h, y0 + ny * h), (x1 + nx * h, y1 + ny * h)
    b0, b1 = (x0 - nx * h, y0 - ny * h), (x1 - nx * h, y1 - ny * h)
    n = max(1, int(L / step))
    web = []
    for i in range(n + 1):
        t = i / n
        pa = (a0[0] + dx * t, a0[1] + dy * t)
        pb = (b0[0] + dx * t, b0[1] + dy * t)
        web.append((pa, pb))
        if i < n:
            t2 = (i + 1) / n
            web.append((pa if i % 2 == 0 else pb, (b0[0] + dx * t2, b0[1] + dy * t2) if i % 2 == 0 else (a0[0] + dx * t2, a0[1] + dy * t2)))
    m = union(lines([(a0, a1), (b0, b1)], lw), lines(web, lw2 or lw * 0.6))
    return m


def clip_draw(cv, mask, fn):
    """Run fn(cv) and keep its result only inside mask (a window onto another view)."""
    old = cv.img.copy()
    fn(cv)
    m = np.clip(mask, 0, 1)[..., None]
    cv.img = old * (1 - m) + cv.img * m


def drifter(cv, cx, cy, s, ang, body, skin='#c89a74', hair='#2a1e16', d=1, arm=120, arm2=40, legs=None, sash=None,
            stride=0.2, sh=0.15, patch=None, build=False):
    """A person in free fall (clothes, skin, hair, optional sash across the chest), rotated by ang about the centre.
    build=True: a sturdier figure - fuller limbs, a jacket with a hem and belt, shoes."""
    base = cy + s * 0.5
    k = 1.4 if build else 1.0
    m, hand, (hx, hy), hr = fig(cx, base, s, d, arm, arm2, stride, slim=k)
    top = KP.upper(m, base - s * 0.43)
    R_ = (lambda q: rot(q, ang, cx, cy)) if ang else (lambda q: q)
    bv = max(0.003, s * 0.03)
    ow = mw(0.006, 0.004)
    if build:
        lw = s * 0.075 * k
        hx_ = s * 0.05 * k
        sx = stride * s
        shoes = ells([(cx - hx_ - sx + d * s * 0.03, base - lw * 0.2, s * 0.065, s * 0.032),
                      (cx + hx_ + sx + d * s * 0.03, base - lw * 0.2, s * 0.065, s * 0.032)])
        cv.shape(R_(shoes), '#2a2018', bevel=bv * 0.6, gloss=0.3, shadow=sh, outline=0.55, ow=ow)
        tw = s * 0.13 * k
        coat = poly([(cx - tw, base - s * 0.76), (cx + tw, base - s * 0.76), (cx + tw * 1.02, base - s * 0.34), (cx - tw * 1.02, base - s * 0.34)])
        m = union(m, coat)
        top = union(top, coat)
    cv.shape(R_(m), legs or darken(body, 0.3), bevel=bv, gloss=0.15, shadow=sh, outline=0.55, ow=ow)
    cv.shape(R_(top), body, bevel=bv, gloss=0.2, shadow=0, outline=0)
    if build:
        cv.mul(R_(rect(cx - tw, base - s * 0.50, cx + tw, base - s * 0.47) * top), 0.35)
        cv.add('#ffffff', R_(np.clip(top - shift(top, s * 0.02, 0), 0, 1)) * 0.12)
        cv.over(darken(body, 0.25), R_(poly([(cx - s * 0.05, base - s * 0.77), (cx + s * 0.05, base - s * 0.77), (cx, base - s * 0.68)])) * 0.8)
    if sash:
        sm = line([(cx - d * s * 0.13, base - s * 0.77), (cx + d * s * 0.11, base - s * 0.44)], s * 0.065) * top
        cv.over(sash, R_(sm) * 0.95)
    if patch:
        pm = rect(cx - s * 0.06, base - s * 0.66, cx + s * 0.02, base - s * 0.58) * top
        cv.over(patch, R_(pm) * 0.85)
    cv.shape(R_(ell(hx, hy, hr)), skin, bevel=0.004, shadow=0, outline=0.45, ow=ow)
    if hair:
        cv.shape(R_(KP.peg_hair(hx, hy, hr, d)), hair,
                 bevel=0.003, shadow=0, outline=0.3, ow=ow)
    if hand is not None:
        a = math.radians(ang)
        hx2 = cx + (hand[0] - cx) * math.cos(a) + (hand[1] - cy) * math.sin(a)
        hy2 = cy - (hand[0] - cx) * math.sin(a) + (hand[1] - cy) * math.cos(a)
        cv.shape(ell(hx2, hy2, s * 0.035), skin, bevel=0.003, shadow=0, outline=0.3, ow=ow)
        return (hx2, hy2)
    return None


def mini_wheel(cv, x, y, R, tilt=-10, col='#e4e8ee', win='#ffd890'):
    k = 0.42
    rim = rot(ring(x, y, R, R * k, R * 0.22), tilt, x, y)
    sp = rot(lines([((x - R, y), (x + R, y)), ((x, y - R * k), (x, y + R * k))], max(R * 0.08, mw(0.008, 0.003))), tilt, x, y)
    cv.shape(sp, darken(col, 0.25), bevel=0, shadow=0, outline=0.4, ow=mw(0.006, 0.003))
    cv.shape(rim, col, bevel=R * 0.1, gloss=0.5, shadow=0, outline=0.55, ow=mw(0.008, 0.004))
    cv.shape(ell(x, y, R * 0.16, R * 0.12), lighten(col, 0.2), bevel=R * 0.05, shadow=0, outline=0.5, ow=mw(0.006, 0.003))
    return rim


def mini_cyl(cv, x, y, L, D, ang, col='#d8dde6', strip='#7fc8e8'):
    dd = drum(cv, x, y, D / 2, L, D * 0.2, ang, col, capcol=darken(col, 0.15))
    for t0 in (0.15, 0.55):
        cv.over(strip, dd['strip'](t0, t0 + 0.28) * rot(band(y - D * 0.12, y + D * 0.02), ang, x, y) * 0.85)
    return dd


def sphere_shade(cv, cx, cy, r, col, light=(-0.6, -0.65, 0.55), amb=0.12, spec=0.5, ol=0.5):
    disc, lam = orb(cv, cx, cy, r, col, light=light, amb=amb, gamma=0.9)
    hl = np.clip(lam - 0.9, 0, 1) * 8 * spec
    cv.add('#ffffff', disc * np.clip(hl, 0, 1))
    if ol:
        cv.over((0.02, 0.02, 0.04), np.clip(blur(disc, 0.003) * 2.4 - disc * 2.4, 0, 1) * ol)
    return disc


def lander(cv, x, y, s, flame=False, foil='#c9a043', cab='#d6d8da'):
    """Small lunar lander: gold-foil descent box, faceted cabin, splayed legs; optional bright engine flame."""
    ow = mw(0.007, 0.004)
    if flame:
        fm = poly([(x - 0.14 * s, y + 0.22 * s), (x + 0.14 * s, y + 0.22 * s), (x + 0.03 * s, y + 1.1 * s), (x - 0.03 * s, y + 1.1 * s)], soft=2.0)
        cv.glow(fm, '#ffb050', 0.6 * s, 0.9)
        cv.add('#ffe8b0', fm)
        cv.add('#ffffff', poly([(x - 0.07 * s, y + 0.22 * s), (x + 0.07 * s, y + 0.22 * s), (x, y + 0.75 * s)], soft=1.5))
    legs = lines([((x - 0.3 * s, y + 0.12 * s), (x - 0.62 * s, y + 0.5 * s)), ((x + 0.3 * s, y + 0.12 * s), (x + 0.62 * s, y + 0.5 * s)),
                  ((x - 0.1 * s, y + 0.18 * s), (x - 0.22 * s, y + 0.52 * s)), ((x + 0.1 * s, y + 0.18 * s), (x + 0.22 * s, y + 0.52 * s))],
                 max(0.05 * s, mw(0.012, 0.003)))
    cv.shape(legs, '#8a8e94', bevel=0, shadow=0, outline=0.4, ow=ow)
    cv.shape(ells([(x - 0.64 * s, y + 0.52 * s, 0.09 * s, 0.035 * s), (x + 0.64 * s, y + 0.52 * s, 0.09 * s, 0.035 * s)]), '#a8acb2',
             bevel=0, shadow=0, outline=0.4, ow=ow)
    body = poly([(x - 0.38 * s, y - 0.06 * s), (x + 0.38 * s, y - 0.06 * s), (x + 0.42 * s, y + 0.06 * s), (x + 0.32 * s, y + 0.22 * s),
                 (x - 0.32 * s, y + 0.22 * s), (x - 0.42 * s, y + 0.06 * s)])
    cv.shape(body, foil, bevel=0.12 * s, gloss=0.6, shadow=0, outline=0.6, ow=ow)
    cabin = poly([(x - 0.30 * s, y - 0.05 * s), (x - 0.22 * s, y - 0.42 * s), (x + 0.06 * s, y - 0.50 * s), (x + 0.28 * s, y - 0.36 * s),
                  (x + 0.32 * s, y - 0.05 * s)])
    cv.shape(cabin, cab, bevel=0.1 * s, gloss=0.5, shadow=0, outline=0.6, ow=ow)
    cv.over('#1c2430', poly([(x - 0.16 * s, y - 0.30 * s), (x - 0.02 * s, y - 0.36 * s), (x - 0.04 * s, y - 0.22 * s)]) * 0.9)


def coil_track(cv, p0, p1, R, spacing, copper='#c8783a', rail='#5c6168', k=0.36):
    """Mass driver: a straight run of ring-shaped coils (seen at a slant) with two rails through them."""
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    ow = mw(0.007, 0.004)
    rl = lines([((x0 + nx * R * 0.45, y0 + ny * R * 0.45), (x1 + nx * R * 0.45, y1 + ny * R * 0.45)),
                ((x0 - nx * R * 0.45, y0 - ny * R * 0.45), (x1 - nx * R * 0.45, y1 - ny * R * 0.45))], mw(0.013, max(0.004, R * 0.12)))
    cv.shape(rl, rail, bevel=0, shadow=0.25, outline=0.5, ow=ow)
    n = max(2, int(L / spacing))
    back, front = [], []
    for i in range(n):
        t = (i + 0.5) / n
        cx, cy = x0 + dx * t, y0 + dy * t
        pts = []
        for j in range(41):
            a = 2 * math.pi * j / 40
            u, v = R * k * math.cos(a), R * math.sin(a)
            pts.append((cx + u * ux + v * nx, cy + u * uy + v * ny))
        back.append(pts[:21])
        front.append(pts[20:])
    wr = mw(0.016, max(0.005, R * 0.16))
    cv.shape(lines(back, wr), darken(copper, 0.35), bevel=0, shadow=0, outline=0.5, ow=ow)
    cv.shape(lines(front, wr), copper, bevel=wr * 0.45, gloss=0.55, shadow=0, outline=0.55, ow=ow)
    return ux, uy


# ============================================================== 1. Von Braun's Wheel
def _vb_wheel(cv, cx, cy, rx):
    # the icon sees the wheel more face-on, with fat spokes and a big hub, so that both carry at 64 px
    ry = rx * (0.56 if WIDE else 0.80)
    tl = -7
    tw = rx * (0.26 if WIDE else 0.24)
    a_ = math.radians(tl)

    def P(ang, k=1.0, dk=0.0):
        x = (rx * k + dk) * math.cos(math.radians(ang))
        y = (ry * k + dk) * math.sin(math.radians(ang))
        return cx + x * math.cos(a_) + y * math.sin(a_), cy - x * math.sin(a_) + y * math.cos(a_)
    rimm = ring(cx, cy, rx, ry, tw)
    back = rot(rimm * rect(-1, -1, 2, cy), tl, cx, cy)
    front = rot(rimm * rect(-1, cy, 2, 2), tl, cx, cy)
    cv.glow(ell(cx, cy, rx, ry), '#9fd8ff', 0.05, 0.18)
    cv.shape(back, '#c4c9cf', bevel=tw * 0.45, depth=1.4, gloss=0.3, shadow=0, outline=0.55)
    # windows on the inner face of the far rim (three decks)
    ws = []
    for dk in ((-0.28, 0.0, 0.28) if WIDE else (0.0,)):
        for a in range(196, 345, 10):
            x, y = P(a, 1.0, dk * tw + tw * 0.15)
            ws.append((x, y, mw(0.006, 0.0035), mw(0.005, 0.003)))
    wm = ells(ws) * back
    cv.over('#2a3a54', wm * 0.8)
    cv.add('#ffe2a0', wm * 0.35)
    # two tubular spokes and the hub
    sw = tw * (0.36 if WIDE else 0.62)
    s_back = line([(cx, cy), P(218, 0.88)], sw)
    s_front = line([(cx, cy), P(38, 0.88)], sw)
    cv.shape(s_back, '#d6dade', bevel=sw * 0.45, gloss=0.4, shadow=0, outline=0.55)
    hr, hh = (rx * 0.14, rx * 0.34) if WIDE else (rx * 0.21, rx * 0.26)
    ck = 0.42 if WIDE else 0.72
    hub = union(rect(cx - hr, cy - hh, cx + hr, cy + hh * 0.25), ell(cx, cy + hh * 0.25, hr, hr * ck))
    cv.shape(rot(hub, tl, cx, cy), hgrad('#ffffff', '#8a929c', cx - hr, cx + hr), bevel=hr * 0.5, gloss=0.5, shadow=0, outline=0.7)
    cv.shape(rot(ell(cx, cy - hh, hr, hr * ck), tl, cx, cy), '#eef1f4', bevel=hr * 0.2, gloss=0.4, shadow=0, outline=0.65)
    # docking collar on the hub
    cv.shape(rot(ell(cx, cy - hh, hr * 0.45, hr * 0.45 * ck / 0.42 * 0.42), tl, cx, cy), '#6d7782', bevel=0.004, shadow=0, outline=0.5)
    cv.over('#5a6a80', rot(rect(cx - hr, cy - hh * 0.45, cx + hr, cy - hh * 0.35), tl, cx, cy) * 0.6)
    cv.shape(s_front, '#eceff2', bevel=sw * 0.45, gloss=0.45, shadow=0, outline=0.55)
    cv.shape(front, vgrad('#ffffff', '#b8c0c8', cy, cy + ry + tw * 0.5), bevel=tw * 0.48, depth=1.5, gloss=0.55, shadow=0, outline=0.65)
    ws = []
    for dk in ((-0.27, 0.0, 0.27) if WIDE else (-0.2, 0.2)):
        for a in range(6, 176, 8 if WIDE else 11):
            x, y = P(a, 1.0, dk * tw)
            ws.append((x, y, mw(0.0055, 0.004), mw(0.0045, 0.0032)))
    wm = ells(ws) * front
    cv.over('#24344c', wm * 0.85)
    cv.add('#ffd890', shift(wm, -0.001, -0.001) * wm * 0.5)
    # seams between the rim segments
    seams = lines([(P(a, 1.0, -tw * 0.5), P(a, 1.0, tw * 0.5)) for a in range(0, 360, 30)], mw(0.006, 0.003))
    cv.mul(seams * union(front, back), 0.25)


def _vb_ferry(cv, x, y, s, ang=205):
    P = rotf(x, y, ang)
    ow = 0.004
    cv.glow(ell(*P(-0.55 * s, 0), 0.03), '#9fd0ff', 0.04, 0.8)
    wings = polys([[P(0.10 * s, 0.05 * s), P(-0.40 * s, 0.34 * s), P(-0.50 * s, 0.34 * s), P(-0.44 * s, 0.05 * s)],
                   [P(0.10 * s, -0.05 * s), P(-0.40 * s, -0.34 * s), P(-0.50 * s, -0.34 * s), P(-0.44 * s, -0.05 * s)]])
    cv.shape(wings, '#d8dde2', bevel=0.006, gloss=0.4, shadow=0, outline=0.6, ow=ow)
    body = polys([[P(0.55 * s, 0), P(0.40 * s, 0.065 * s), P(-0.48 * s, 0.075 * s), P(-0.52 * s, 0), P(-0.48 * s, -0.075 * s), P(0.40 * s, -0.065 * s)]])
    cv.shape(body, '#f4f6f8', bevel=0.02, gloss=0.6, shadow=0, outline=0.6, ow=ow)
    fin_ = polys([[P(-0.30 * s, -0.02 * s), P(-0.50 * s, -0.16 * s), P(-0.52 * s, -0.02 * s)]])
    cv.shape(fin_, '#c0392b', bevel=0.004, shadow=0, outline=0.5, ow=ow)
    cv.over('#24344c', polys([[P(0.42 * s, -0.035 * s), P(0.30 * s, -0.045 * s), P(0.30 * s, 0.0), P(0.42 * s, 0.0)]]) * 0.9)


def _vb_moonship(cv, x, y, s):
    """Half-built Moon ship of the 1952 series: spherical tanks in an open girder framework."""
    ow = 0.004
    lw = 0.006
    xs = [x - 0.36 * s, x - 0.12 * s, x + 0.12 * s, x + 0.36 * s]
    yt, yb = y - 0.55 * s, y + 0.45 * s
    back = lines([((xx + 0.06 * s, yt - 0.04 * s), (xx + 0.06 * s, yb - 0.04 * s)) for xx in xs[1:3]], lw)
    cv.shape(back, '#7a8088', bevel=0, shadow=0, outline=0.3, ow=ow)
    for (tx, ty, tr) in ((x - 0.18 * s, y + 0.18 * s, 0.17 * s), (x + 0.18 * s, y + 0.18 * s, 0.17 * s), (x, y - 0.22 * s, 0.15 * s)):
        sphere_shade(cv, tx, ty, tr, '#e8eaec', amb=0.15)
    segs = [((xx, yt), (xx, yb)) for xx in (xs[0], xs[3])]
    for yy in (yt, y - 0.05 * s, yb):
        segs.append(((xs[0], yy), (xs[3], yy)))
    segs += [((xs[0], yt), (xs[3], y - 0.05 * s)), ((xs[0], y - 0.05 * s), (xs[3], yb))]
    segs += [((xs[0], yb), (xs[0] - 0.12 * s, yb + 0.25 * s)), ((xs[3], yb), (xs[3] + 0.12 * s, yb + 0.25 * s))]
    cv.shape(lines(segs, lw), '#a8aeb6', bevel=0, shadow=0, outline=0.45, ow=ow)
    # a tank still waiting, on its way in, and two workers
    sphere_shade(cv, x + 0.62 * s, y - 0.62 * s, 0.13 * s, '#d8dadc', amb=0.15)
    for (wx, wy) in ((x + 0.42 * s, y - 0.5 * s), (x - 0.44 * s, y + 0.1 * s)):
        cv.shape(ell(wx, wy, 0.022 * s / 0.3), '#f2f2f2', bevel=0.004, shadow=0, outline=0.5, ow=0.003)
        glowdot(cv, wx + 0.01, wy - 0.01, 0.003, '#ffe0a0', g=3)


def hz_von_brauns_wheel():
    cv = Canvas(90101)
    cv.fill(vgrad('#01030a', '#0b1838'))
    starfield(cv, 80, 0.9, big=3)
    if WIDE:
        earth(cv, 0.45, 2.12, 1.40, light=(-0.3, -0.92), scale=1.4)
        _vb_moonship(cv, -0.08, 0.40, 0.30)
        _vb_ferry(cv, 1.06, 0.22, 0.20)
        _vb_wheel(cv, 0.50, 0.42, 0.33)
    else:
        earth(cv, 0.5, 1.66, 0.90, light=(-0.3, -0.92), scale=2.0)
        _vb_wheel(cv, 0.53, 0.50, 0.33)
    return fin(cv, 'gold', 'gold')


# ============================================================== 2. The Mass-Driver Tug
def hz_mass_driver_tug():
    cv = Canvas(90102)
    cv.fill(vgrad('#040304', '#120d0b'))
    starfield(cv, 70, 0.85, big=2)
    LT = (-0.75, -0.55)
    if ICON:
        rk, p0, p1, R = (0.66, 0.37, 0.215), (0.58, 0.45), (0.17, 0.83), 0.075
        ex = (0.87, 0.13, 0.04)
    else:
        rk, p0, p1, R = (0.86, 0.36, 0.20), (0.76, 0.44), (0.06, 0.84), 0.055
        ex = (1.16, 0.15, 0.03)
    earth(cv, ex[0], ex[1], ex[2], light=(-0.6, -0.5), scale=40)
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    # the pellet stream, thrown backwards
    gap = mw(0.055, 0.03)
    ks = np.arange(1, 40)
    xs, ys = p1[0] + ux * gap * ks, p1[1] + uy * gap * ks
    trail = line([p1, (p1[0] + ux * 2, p1[1] + uy * 2)], mw(0.006, 0.002), soft=1.5)
    cv.add('#7fb8ff', trail * 0.18)
    dots(cv, xs, ys, np.full(len(ks), 1.0), '#5a9aff', mw(6.0, 3.0))
    dots(cv, xs, ys, np.full(len(ks), 1.6), '#eef6ff', mw(3.0, 1.6))
    cv.glow(trail, '#4a8aff', mw(0.02, 0.01), 0.25)
    # the rock
    rng = cv.rng
    if WIDE:
        # solar panels on a mast behind the rock
        mx, my = rk[0] + rk[2] * 0.6, rk[1] - rk[2] * 0.3
        hx_, hy_ = mx + 0.16, my - 0.05
        cv.shape(line([(mx, my), (hx_, hy_)], 0.006), '#8a8e94', bevel=0, shadow=0, outline=0.4, ow=0.004)
        for sgn in (-1, 1):
            pm = rot(rect(hx_ - 0.035, hy_ + (0.012 if sgn > 0 else -0.162), hx_ + 0.035, hy_ + (0.162 if sgn > 0 else -0.012)), -8, hx_, hy_)
            cv.shape(pm, agrad('#3a6ad0', '#14286a', 30), bevel=0.004, gloss=0.5, shadow=0, outline=0.6, ow=0.004)
            grid = rot(lines([((hx_ - 0.035, hy_ + sgn * (0.012 + k_ * 0.03)), (hx_ + 0.035, hy_ + sgn * (0.012 + k_ * 0.03))) for k_ in range(1, 6)], 0.002),
                       -8, hx_, hy_)
            cv.add('#9fc0ff', grid * pm * 0.4)
    lump(cv, rk[0], rk[1], rk[2], col='#6e5646', light=LT, seed=12, rim=0.6)
    # craters / dust on the rock
    rm = lump(cv, rk[0], rk[1], rk[2], seed=12, shape_only=True)
    tex = np.clip((noise(rng, 18, 3) - 0.5) * 3, -1, 1)
    cv.mul(rm * np.clip(tex, 0, 1), 0.25)
    for _ in range(5):
        a = rng.random() * 6.283
        d = rng.random() * rk[2] * 0.6
        x, y = rk[0] + d * math.cos(a), rk[1] + d * math.sin(a)
        r_ = rk[2] * (0.08 + 0.1 * rng.random())
        cm = ell(x, y, r_, r_ * 0.8) * rm
        cv.mul(cm, 0.3)
        cv.add('#d8b898', np.clip(shift(cm, r_ * 0.3, r_ * 0.3) - cm, 0, 1) * rm * 0.3)
    coil_track(cv, p0, p1, R, mw(0.05, 0.03))
    # bolted base plate on the rock
    bp = rot(rrect(p0[0] - R * 0.8, p0[1] - R * 1.2, p0[0] + R * 0.8, p0[1] + R * 1.2, R * 0.2), math.degrees(math.atan2(-dy, dx)), p0[0], p0[1])
    cv.shape(bp, '#7a7f86', bevel=0.008, gloss=0.4, shadow=0.3, outline=0.6, ow=mw(0.007, 0.004))
    # muzzle glow
    glowdot(cv, p1[0] + ux * 0.01, p1[1] + uy * 0.01, mw(0.012, 0.006), '#bfe0ff', g=3)
    if WIDE:
        # crew module riding on the rock
        dd = drum(cv, rk[0] + 0.10, rk[1] - 0.12, 0.028, 0.10, 0.012, 20, '#e8eaec', capcol='#c8ccd0')
        cv.over('#2a3a54', dd['strip'](0.3, 0.7) * band(rk[1] - 0.15, rk[1] - 0.135) * 0.9)
        glowdot(cv, rk[0] + 0.15, rk[1] - 0.15, 0.004, '#ffd890', g=3)
    return fin(cv, 'gold', 'gold')


# ============================================================== 3. The Aragoscope
def hz_aragoscope():
    cv = Canvas(90103)
    rng = cv.rng
    cv.fill(vgrad('#010209', '#040817'))
    if ICON:
        dc, rx, ry, tl, tel, ts = (0.57, 0.41), 0.30, 0.26, 14, (0.24, 0.80), 0.10
    else:
        dc, rx, ry, tl, tel, ts = (0.62, 0.38), 0.27, 0.235, 14, (0.04, 0.84), 0.16
    if WIDE:
        milkyway(cv, 0.4, 0.6, -18, 0.25, '#b8c8ff', 0.14)
    starfield(cv, 90, 0.8, big=2)
    # the target: a galaxy right behind the disc, its arms showing around the rim
    gx, gy = dc
    d = np.sqrt(((XN - gx) * math.cos(0.35) + (YN - gy) * math.sin(0.35)) ** 2 / 0.62 ** 2 +
                ((YN - gy) * math.cos(0.35) - (XN - gx) * math.sin(0.35)) ** 2 / 0.24 ** 2)
    n = noise(rng, 6, 4)
    gal = np.clip(1 - d, 0, 1) ** 1.6 * (0.55 + 0.6 * n)
    cv.add('#3a78d8', np.clip(gal * 1.2, 0, 1))
    cv.add('#cfe2ff', np.clip(np.clip(1 - d / 0.6, 0, 1) ** 1.5 * 1.0, 0, 1))
    cv.add('#7fb0ff', np.clip(1 - np.sqrt((XN - gx) ** 2 + (YN - gy) ** 2) / (rx * 2.2), 0, 1) ** 1.5 * 0.45)
    # the cone of light bent around the rim, converging on the telescope
    vx, vy = tel[0] - gx, tel[1] - gy
    vl = math.hypot(vx, vy)
    px_, py_ = -vy / vl, vx / vl
    A = (gx + px_ * rx * 0.95, gy + py_ * ry * 0.95)
    B = (gx - px_ * rx * 0.95, gy - py_ * ry * 0.95)
    cone = poly([A, B, tel], soft=2.0)
    fade = np.clip(1 - np.sqrt((XN - tel[0]) ** 2 + (YN - tel[1]) ** 2) / (vl * 1.05), 0, 1)
    cv.add('#7fb4ff', cone * (0.06 + 0.16 * fade))
    cv.add('#cfe4ff', lines([(A, tel), (B, tel)], mw(0.006, 0.0025), soft=1.0) * (0.25 + 0.4 * fade))
    # the disc: thin, opaque, black, with faint seams
    disc = rot(ell(gx, gy, rx, ry), tl, gx, gy)
    cv.over('#000000', np.clip(blur(disc, 0.01) * 1.5, 0, 1) * 0.6)
    cv.over(rgrad(gx - rx * 0.4, gy - ry * 0.4, rx * 1.6, '#151a26', '#05060a'), disc)
    seams = Z()
    for a in range(0, 180, 30):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        seams = union(seams, line([(gx - rx * ca, gy - ry * sa), (gx + rx * ca, gy + ry * sa)], mw(0.006, 0.002)))
    seams = union(seams, ring(gx, gy, rx * 0.5, ry * 0.5, mw(0.006, 0.002)))
    cv.add('#2a3448', rot(seams, tl, gx, gy) * disc * 0.22)
    # the bright diffraction ring at the edge
    rim = rot(ring(gx, gy, rx, ry, mw(0.012, 0.0045)), tl, gx, gy)
    cv.glow(rim, '#8fc4ff', mw(0.025, 0.012), 1.0)
    cv.add('#ffffff', rim)
    for k_ in range(4):
        a = rng.random() * 6.283
        spark(cv, gx + rx * math.cos(a) * 0.99, gy + ry * math.sin(a) * 0.99, mw(0.04, 0.025), '#e8f4ff', 0.7)
    # the small telescope far behind, catching the bright point
    ang = math.degrees(math.atan2(-(gy - tel[1]), gx - tel[0]))
    dd = drum(cv, tel[0], tel[1], ts * 0.26, ts, ts * 0.11, ang, '#d8dce2', capcol='#20242c', light=(-0.5, -0.7, 0.6))
    cv.over('#b08a3a', dd['strip'](0.0, 0.35) * 0.85)
    P = rotf(tel[0], tel[1], ang)
    pn = polys([[P(-0.15 * ts, 0.3 * ts), P(0.25 * ts, 0.3 * ts), P(0.25 * ts, 0.75 * ts), P(-0.15 * ts, 0.75 * ts)]])
    cv.shape(pn, '#2a4fb3', bevel=0.004, gloss=0.5, shadow=0, outline=0.6, ow=mw(0.006, 0.003))
    fx, fy = P(0.52 * ts, 0)
    sunstar(cv, fx, fy, mw(0.008, 0.004), col='#ffffff', glow='#9fd0ff', spikes=4, slen=mw(0.07, 0.05), halo=4.0, rot0=45)
    return fin(cv, 'gold', 'gold')


# ============================================================== 4. The Habitat Prize
def _wood_wall(cv, top='#6a3e22', bottom='#3a2010', planks=0.11, curve=0.0):
    rng = cv.rng
    cv.fill(vgrad(top, bottom))
    g = grain(rng, 30, 3)
    cv.img = np.clip(cv.img * (0.82 + 0.3 * g[..., None]), 0, 1)
    xs = np.arange(math.floor(XMIN / planks) * planks, XMAX + planks, planks)
    seams = lines([((x, -0.1), (x, 1.1)) for x in xs], mw(0.008, 0.003))
    cv.mul(seams, 0.45)
    cv.add('#ffcf9a', shift(seams, mw(0.008, 0.003), 0) * 0.08)


def _medal(cv, cx, cy, r, emb=True):
    ow = mw(0.01, 0.005)
    cv.mul(blur(shift(ell(cx, cy, r), 0.015, 0.025), 0.02), 0.55)
    cv.glow(ell(cx, cy, r), '#ffcf5a', r * 0.5, 0.35)
    cv.shape(ell(cx, cy, r), agrad('#fff0a8', '#a8701c', 50), bevel=r * 0.16, depth=1.4, gloss=0.6, shadow=0, outline=0.7, ow=ow)
    inner = ell(cx, cy, r * 0.80)
    cv.shape(inner, rgrad(cx - r * 0.3, cy - r * 0.3, r * 1.4, '#ffe58a', '#b07a22'), bevel=r * 0.06, depth=-0.8, gloss=0.2, shadow=0,
             outline=0.4, ow=ow)
    # bead ring
    bs = [(cx + r * 0.89 * math.cos(2 * math.pi * i / 36), cy + r * 0.89 * math.sin(2 * math.pi * i / 36), r * 0.035, r * 0.035) for i in range(36)]
    bm = ells(bs)
    cv.add('#fff6d0', bm * 0.45)
    cv.mul(shift(bm, r * 0.012, r * 0.012) * (1 - bm), 0.3)
    if emb:
        # the embossed small habitat: a cylinder with window strips and a docking spindle, a mirror wing
        hx, hy = cx, cy + r * 0.04
        hab = union(rrect(hx - r * 0.42, hy - r * 0.17, hx + r * 0.42, hy + r * 0.17, r * 0.15),
                    rect(hx - r * 0.58, hy - r * 0.035, hx + r * 0.58, hy + r * 0.035),
                    poly([(hx - r * 0.30, hy - r * 0.17), (hx - r * 0.5, hy - r * 0.48), (hx + r * 0.05, hy - r * 0.48), (hx + r * 0.10, hy - r * 0.17)]))
        cv.over('#f6d46a', hab * 0.55)
        cv.add('#fff8d8', np.clip(hab - shift(hab, r * 0.025, r * 0.03), 0, 1) * 0.8)
        cv.mul(np.clip(hab - shift(hab, -r * 0.025, -r * 0.03), 0, 1), 0.45)
        strips = rects([(hx - r * 0.32, hy - r * 0.06, hx + r * 0.32, hy - r * 0.02), (hx - r * 0.32, hy + r * 0.05, hx + r * 0.32, hy + r * 0.09)])
        cv.mul(strips * hab, 0.3)
        # three small stars of record over it
        for i in (-1, 0, 1):
            sm = star(cx + i * r * 0.2, cy + r * 0.48, r * 0.07)
            cv.add('#fff4c0', sm * 0.5)
            cv.mul(np.clip(shift(sm, r * 0.01, r * 0.012) - sm, 0, 1), 0.4)
    spark(cv, cx - r * 0.45, cy - r * 0.5, r * 0.45, '#ffffff', 0.9)


def _ribbon(cv, top_y, cx, cy, r, w):
    ow = mw(0.008, 0.004)
    for (xa, xb) in ((cx - r * 0.18, cx - r * 0.95), (cx + r * 0.18, cx + r * 0.95)):
        m = poly([(xa - w / 2, cy - r * 0.92), (xa + w / 2, cy - r * 0.92), (xb + w / 2, top_y), (xb - w / 2, top_y)])
        cv.shape(m, '#c8302c', bevel=w * 0.15, gloss=0.3, shadow=0.3, outline=0.6, ow=ow)
        st = poly([(xa - w * 0.12, cy - r * 0.92), (xa + w * 0.12, cy - r * 0.92), (xb + w * 0.12, top_y), (xb - w * 0.12, top_y)])
        cv.over('#f2d060', st * m * 0.9)
        for sg in (-1, 1):
            e = poly([(xa + sg * w * 0.38, cy - r * 0.92), (xa + sg * w * 0.30, cy - r * 0.92), (xb + sg * w * 0.30, top_y), (xb + sg * w * 0.38, top_y)])
            cv.over('#2a4a9a', e * m * 0.9)
    cv.shape(ring(cx, cy - r * 1.02, r * 0.11, r * 0.09, r * 0.05), '#e8c050', bevel=0.004, gloss=0.6, shadow=0, outline=0.5, ow=ow)


def _banner(cv, x0, x1, y0, y1, col, trim='#f2d060'):
    w = x1 - x0
    m = poly([(x0, y0), (x1, y0), (x1, y1), (x0 + w / 2, y1 - w * 0.4), (x0, y1)])
    cv.shape(m, vgrad(lighten(col, 0.1), darken(col, 0.25), y0, y1), bevel=mw(0.012, 0.006), gloss=0.2, shadow=0.35, outline=0.55,
             ow=mw(0.008, 0.004))
    cv.over(trim, rect(x0, y0 + (y1 - y0) * 0.12, x1, y0 + (y1 - y0) * 0.16) * m * 0.9)
    cv.over(trim, ell(x0 + w / 2, y0 + (y1 - y0) * 0.45, w * 0.22) * m * 0.85)


def _pennants(cv, x0, y0, x1, y1, n, cols, s):
    pts = bez((x0, y0), ((x0 + x1) / 2, max(y0, y1) + s * 1.2), (x1, y1), n=n)
    cv.shape(line(pts, mw(0.006, 0.0025)), '#e8dcc0', bevel=0, shadow=0.2, outline=0.3, ow=0.003)
    for i, (x, y) in enumerate(pts[1:-1]):
        c = cols[i % len(cols)]
        cv.shape(poly([(x - s * 0.45, y), (x + s * 0.45, y), (x, y + s * 1.1)]), c, bevel=0.003, gloss=0.3, shadow=0.2, outline=0.45, ow=mw(0.006, 0.003))


def hz_habitat_prize():
    cv = Canvas(90104)
    rng = cv.rng
    FLAGS = ['#d8342c', '#f2c230', '#2f7fd0', '#3fae5a', '#e87a20', '#9a4ad0']
    if ICON:
        _wood_wall(cv, '#7a4826', '#3a1e0e', 0.13)
        cv.add('#ffcf8a', rgrad(0.55, 0.55, 0.6, '#ffffff', '#000000')[..., 0] * 0.25)
        _banner(cv, 0.80, 0.93, -0.02, 0.62, '#2f5fc0')
        _pennants(cv, 0.30, 0.06, 1.0, 0.10, 9, FLAGS, 0.045)
        cx, cy, r = 0.53, 0.60, 0.28
        _ribbon(cv, -0.02, cx, cy, r, 0.12)
        _medal(cv, cx, cy, r)
        return fin(cv, 'gold', 'gold')
    # ---- splash: the prize ceremony
    _wood_wall(cv, '#6a3e22', '#2e180c', 0.10)
    # the wall curves round us: darker towards the sides
    cv.mul(np.clip(np.abs(XN - 0.5) / 0.9, 0, 1) ** 2, 0.55)
    # the great window with their own small, patched habitat docked outside
    wx, wy, wr = 0.50, 0.33, 0.215
    win = ell(wx, wy, wr)

    def outside(c):
        c.img = vgrad('#01030a', '#081430')
        starfield(c, 120, 0.9, big=2)
        earth(c, wx + 0.05, wy + wr + 0.62, 0.70, light=(-0.4, -0.9), scale=2.0)
        # docking arm from the frame and the patched habitat
        c.shape(rect(wx + 0.06, wy + 0.02, wx + 0.24, wy + 0.04), '#8a9098', bevel=0.006, shadow=0, outline=0.5, ow=0.004)
        dd = drum(c, wx - 0.02, wy + 0.03, 0.06, 0.24, 0.025, 4, '#cfd3d8', capcol='#b8bcc2')
        for (t0, t1, col_) in ((0.12, 0.26, '#b06a3a'), (0.44, 0.52, '#8aa0b8'), (0.70, 0.86, '#c8b070')):
            c.over(col_, dd['strip'](t0, t1) * band(wy - 0.03, wy + 0.06) * 0.85)
        c.over('#ffd890', dd['strip'](0.30, 0.42) * band(wy + 0.0, wy + 0.012) * 0.9)
        c.over('#ffd890', dd['strip'](0.56, 0.68) * band(wy + 0.0, wy + 0.012) * 0.9)
        pm = rot(rect(wx - 0.12, wy - 0.13, wx + 0.0, wy - 0.06), -8, wx - 0.06, wy - 0.1)
        c.shape(pm, agrad('#3a6ad0', '#14286a', 30), bevel=0.004, gloss=0.5, shadow=0, outline=0.6, ow=0.004)
        c.shape(rect(wx - 0.065, wy - 0.07, wx - 0.055, wy - 0.02), '#8a9098', bevel=0, shadow=0, outline=0.4, ow=0.003)
    clip_draw(cv, win, outside)
    cv.add('#cfe6ff', win * rgrad(wx - 0.08, wy - 0.1, wr, '#ffffff', '#000000')[..., 0] * 0.12)
    cv.shape(ring(wx, wy, wr + 0.012, wr + 0.012, 0.03), agrad('#f6d77a', '#8a5a1c', 50), bevel=0.012, gloss=0.6, shadow=0.4, outline=0.6, ow=0.004)
    for i in range(12):
        a = 2 * math.pi * i / 12
        cv.shape(ell(wx + (wr + 0.012) * math.cos(a), wy + (wr + 0.012) * math.sin(a), 0.006), '#fff0b0', bevel=0.003, shadow=0, outline=0.4, ow=0.003)
    # banners down the wall and garlands
    for (x0, c) in ((-0.20, '#c8302c'), (0.02, '#2f5fc0'), (0.86, '#3fae5a'), (1.08, '#e8a020')):
        _banner(cv, x0, x0 + 0.11, -0.02, 0.56, c)
    _pennants(cv, -0.26, 0.04, 0.26, 0.05, 11, FLAGS, 0.028)
    _pennants(cv, 0.74, 0.05, 1.26, 0.04, 11, FLAGS[::-1], 0.028)
    # the crowd, floating, cheering
    CROWD = ['#d8342c', '#f2c230', '#2f7fd0', '#3fae5a', '#e87a20', '#9a4ad0', '#e05a9a', '#2ab0b0']
    SK = ['#c89a74', '#8a5a3a', '#e8c0a0', '#5a3a26', '#d8a882']
    spots = [(-0.15, 0.68, 0.27, 18), (0.02, 0.86, 0.25, -12), (-0.05, 0.30, 0.24, 35),
             (0.99, 0.84, 0.26, 14), (1.13, 0.58, 0.27, -22), (1.05, 0.27, 0.24, -38)]
    for i, (x, y, sz, a) in enumerate(spots):
        drifter(cv, x, y, sz, a, CROWD[(2 * i) % len(CROWD)], SK[i % len(SK)], hair='#2a1e16',
                d=1 if x < 0.5 else -1, arm=150 + 20 * rng.random(), arm2=125 + 30 * rng.random(), stride=0.25, build=True)
    # confetti in free fall
    nc = 260
    xs = XMIN + (XMAX - XMIN) * rng.random(nc)
    ys = rng.random(nc) * 0.95
    for k_, c in enumerate(['#f2c230', '#d8342c', '#2f7fd0', '#3fae5a', '#ffffff']):
        sel = slice(k_ * nc // 5, (k_ + 1) * nc // 5)
        dots(cv, xs[sel], ys[sel], np.full(nc // 5, 0.9), c, 1.6)
    # the crew in worn work clothes (left) and two delegates (right) holding the great medal between them
    drifter(cv, 0.15, 0.67, 0.38, 4, '#6b6a4a', SK[0], '#3a2a1c', d=1, arm=(40, 20), arm2=150, legs='#4a4a36', patch='#8a7a5a', build=True)
    drifter(cv, 0.27, 0.71, 0.38, -3, '#5a5e60', SK[1], '#1a1410', d=1, arm=(70, 40), arm2=10, legs='#3e4244', patch='#a87050', build=True)
    hand = drifter(cv, 0.39, 0.67, 0.38, 6, '#8a5a3a', SK[2], '#7a4a26', d=1, arm=(85, 75), arm2=20, legs='#5a3a26', patch='#6a7a5a',
                   build=True)
    drifter(cv, 0.69, 0.69, 0.38, -5, '#1f2a5a', SK[3], '#120c08', d=-1, arm=(85, 75), arm2=15, legs='#141a3a', sash='#e8c050', build=True)
    drifter(cv, 0.83, 0.65, 0.37, 7, '#6a1f2a', SK[4], '#5a5a5a', d=-1, arm=(60, 30), arm2=150, legs='#3a1018', sash='#e8c050', build=True)
    mx, my, mr = 0.54, 0.56, 0.09
    cv.glow(ell(mx, my, mr), '#ffd870', 0.08, 0.6)
    cv.shape(line([(mx - 0.03, my - mr), (mx - 0.06, my - mr - 0.07)], 0.02), '#c8302c', bevel=0.004, shadow=0.2, outline=0.5, ow=0.004)
    cv.shape(line([(mx + 0.03, my - mr), (mx + 0.06, my - mr - 0.07)], 0.02), '#c8302c', bevel=0.004, shadow=0.2, outline=0.5, ow=0.004)
    _medal(cv, mx, my, mr)
    return fin(cv, 'gold', 'gold')


# ============================================================== 5. Kondratyuk Station
def _k_station(cv, x, y, L, R, ang, port_lander=True):
    LT = (-0.55, -0.75, 0.6)
    ow = mw(0.008, 0.004)
    dd = drum(cv, x, y, R, L, R * 0.4, ang, '#c9cdd3', capcol='#a8adb4', light=LT)
    for t in (0.18, 0.36, 0.54, 0.72, 0.88):
        cv.mul(dd['hoop'](t, mw(0.008, 0.0035)), 0.45)
    cv.over('#2a3a52', dd['strip'](0.40, 0.50) * rot(band(y - R * 0.15, y + R * 0.1), ang, x, y) * 0.85)
    cv.add('#ffd890', dd['strip'](0.42, 0.48) * rot(band(y - R * 0.05, y + R * 0.02), ang, x, y) * 0.6)
    # radiator fins along the top
    P = rotf(x, y, ang)
    rad_ = polys([[P(-L * 0.2, -R), P(L * 0.2, -R), P(L * 0.16, -R * 2.3), P(-L * 0.16, -R * 2.3)]])
    cv.shape(rad_, '#e8eaee', bevel=0.004, gloss=0.3, shadow=0, outline=0.5, ow=ow)
    cv.mul(lines([(P(-L * 0.16 + k_ * L * 0.064, -R * 1.05), P(-L * 0.16 + k_ * L * 0.064, -R * 2.25)) for k_ in range(6)], mw(0.005, 0.002)) * rad_, 0.25)
    # docking node under the middle with a lander attached
    nx_, ny_ = P(L * 0.05, R * 1.25)
    cv.shape(rot(rrect(nx_ - R * 0.4, ny_ - R * 0.4, nx_ + R * 0.4, ny_ + R * 0.25, R * 0.1), ang, nx_, ny_), '#b4b9c0', bevel=0.006, shadow=0,
             outline=0.5, ow=ow)
    if port_lander:
        lander(cv, nx_, ny_ + R * 1.25, R * 1.8)
    return P


def hz_kondratyuk_station():
    cv = Canvas(90105)
    cv.fill(vgrad('#010208', '#060a18'))
    starfield(cv, 70, 0.85, big=2)
    if ICON:
        earth(cv, 0.86, 0.14, 0.05, light=(-0.6, -0.5), scale=30)
        mf = rock_field(cv, 0.5, 1.28, 0.78, '#a6a6a0', mare=0.35, ncr=14, crater=0.5)
        orb(cv, 0.5, 1.28, 0.78, mf, light=(-0.55, -0.75, 0.35), amb=0.06, gamma=0.8)
        _k_station(cv, 0.60, 0.29, 0.56, 0.05, -5)
        lander(cv, 0.36, 0.56, 0.11, flame=True)
    else:
        earth(cv, 0.06, 0.37, 0.05, light=(-0.6, -0.5), scale=30)
        mf = rock_field(cv, 0.5, 2.95, 2.5, '#a6a6a0', mare=0.35, ncr=60, crater=0.09)
        orb(cv, 0.5, 2.95, 2.5, mf, light=(-0.45, -0.85, 0.3), amb=0.06, gamma=0.8)
        rng = cv.rng
        moonm = ell(0.5, 2.95, 2.5)
        cv.mul(moonm * np.clip((noise(rng, 2.5, 3) - 0.5) * 3, 0, 1), 0.35)
        for _ in range(70):
            x = randx(rng)
            y = 0.47 + rng.random() ** 1.2 * 0.55
            k_ = 0.3 + (y - 0.45) * 2.2
            rx_ = (0.006 + 0.03 * rng.random() ** 2) * k_
            cm = ell(x, y, rx_, rx_ * (0.25 + 0.3 * (y - 0.45)), soft=1.2) * moonm
            cv.mul(cm, 0.35)
            cv.add('#ffffff', np.clip(shift(cm, 0, rx_ * 0.15) - cm, 0, 1) * 0.25)
        # haze-free crisp limb, a few highlands catching low light near the horizon
        _k_station(cv, 0.55, 0.20, 0.82, 0.042, -4)
        # the climbing lander and the faint trail of its burn
        tr = line(bez((0.86, 0.80), (0.84, 0.66), (0.80, 0.50)), 0.004, soft=2.0)
        cv.add('#ffd8a0', tr * 0.25)
        lander(cv, 0.80, 0.46, 0.06, flame=True)
    return fin(cv, 'gold', 'gold')


# ============================================================== 6. The Rescue Accord
def _tug(cv, x, y, s, ang):
    """Stubby white rescue tug with red bands; returns (shoulder of the arm, searchlight) in screen points."""
    P = rotf(x, y, ang)
    ow = mw(0.009, 0.004)
    R_ = lambda m: rot(m, ang, x, y)
    # thruster quads and engine
    cv.shape(polys([[P(-0.50 * s, -0.16 * s), P(-0.66 * s, -0.24 * s), P(-0.66 * s, 0.24 * s), P(-0.50 * s, 0.16 * s)]]), '#5a6068', bevel=0.006,
             shadow=0, outline=0.55, ow=ow)
    body = R_(rrect(x - 0.52 * s, y - 0.30 * s, x + 0.52 * s, y + 0.30 * s, 0.16 * s))
    cv.shape(body, '#f2f4f6', bevel=0.12 * s, depth=1.3, gloss=0.55, shadow=0.35, outline=0.65, ow=ow)
    cv.over('#c8241c', R_(rects([(x - 0.30 * s, y - 0.31 * s, x - 0.16 * s, y + 0.31 * s), (x + 0.04 * s, y - 0.31 * s, x + 0.12 * s, y + 0.31 * s)])) * body * 0.95)
    cv.shape(R_(rrect(x + 0.24 * s, y - 0.20 * s, x + 0.46 * s, y + 0.02 * s, 0.05 * s)), '#1c2a40', bevel=0.02 * s, gloss=0.8, shadow=0,
             outline=0.5, ow=ow)
    cv.add('#7fc8ff', R_(rect(x + 0.27 * s, y - 0.18 * s, x + 0.33 * s, y - 0.06 * s)) * 0.5)
    for (u, v) in ((-0.42, -0.30), (-0.42, 0.30), (0.40, 0.30)):
        cv.shape(ell(*P(u * s, v * s), 0.05 * s), '#8a9098', bevel=0.004, shadow=0, outline=0.5, ow=ow)
    lamp = P(0.50 * s, -0.24 * s)
    cv.shape(ell(lamp[0], lamp[1], 0.08 * s), '#e8eaee', bevel=0.02 * s, gloss=0.6, shadow=0, outline=0.6, ow=ow)
    cv.add('#fffbe8', ell(lamp[0], lamp[1], 0.05 * s))
    glowdot(cv, *P(-0.05 * s, -0.31 * s), 0.025 * s, '#ff4030', g=4)
    return P(0.18 * s, -0.30 * s), lamp


def _pod(cv, x, y, s, ang, scorched=False):
    """Escape capsule: gumdrop body, dark heat shield, one window."""
    R_ = lambda m: rot(m, ang, x, y)
    ow = mw(0.009, 0.004)
    body = R_(poly([(x - 0.42 * s, y + 0.35 * s), (x - 0.20 * s, y - 0.40 * s), (x + 0.20 * s, y - 0.40 * s), (x + 0.42 * s, y + 0.35 * s)]))
    cv.shape(body, '#dcdad4' if not scorched else '#bcb4a8', bevel=0.1 * s, gloss=0.5, shadow=0.3, outline=0.65, ow=ow)
    cv.shape(R_(ell(x, y + 0.36 * s, 0.44 * s, 0.10 * s)), '#5a3a26', bevel=0.03 * s, shadow=0, outline=0.6, ow=ow)
    cv.shape(R_(ell(x, y - 0.05 * s, 0.10 * s, 0.10 * s)), '#1c2a40', bevel=0.02 * s, gloss=0.8, shadow=0, outline=0.5, ow=ow)
    cv.over('#e87a20', R_(rect(x - 0.4 * s, y + 0.12 * s, x + 0.4 * s, y + 0.18 * s)) * body * 0.9)
    return body


def hz_rescue_accord():
    cv = Canvas(90106)
    rng = cv.rng
    cv.fill(vgrad('#030714', '#0d1c40'))
    starfield(cv, 70, 0.85, big=2)
    if ICON:
        earth(cv, 0.5, 1.92, 1.0, light=(-0.2, -0.95), night=0.03, scale=2)
        cv.mul(band(0.9, 1.0), 0.3)
        pod, tg, s_t, s_p, a_t, a_p = (0.74, 0.34), (0.37, 0.64), 0.40, 0.17, 18, 38
    else:
        earth(cv, 0.5, 2.25, 1.45, light=(-0.25, -0.95), night=0.03, scale=1.5, cities=600)
        # two habitats of different shapes answering with signal lights
        mini_wheel(cv, 1.10, 0.22, 0.09, -12)
        mini_cyl(cv, -0.10, 0.24, 0.22, 0.06, 18)
        for (x, y) in ((1.10, 0.13), (1.19, 0.24), (-0.20, 0.27), (0.00, 0.20)):
            sunstar(cv, x, y, 0.004, col='#ffffff', glow='#ff5040', spikes=4, slen=0.04, halo=5)
        pod, tg, s_t, s_p, a_t, a_p = (0.84, 0.36), (0.36, 0.58), 0.36, 0.13, 14, 38
    # the searchlight beam (drawn before the craft)
    lampx = tg[0] + 0.5 * s_t * math.cos(math.radians(a_t)) - 0.24 * s_t * math.sin(math.radians(a_t))
    lampy = tg[1] - 0.5 * s_t * math.sin(math.radians(a_t)) - 0.24 * s_t * math.cos(math.radians(a_t))
    vx, vy = pod[0] - lampx, pod[1] - lampy
    vl = math.hypot(vx, vy)
    nx, ny = -vy / vl, vx / vl
    spread = s_p * 0.9
    beam = poly([(lampx, lampy), (pod[0] + nx * spread + vx * 0.15, pod[1] + ny * spread + vy * 0.15),
                 (pod[0] - nx * spread + vx * 0.15, pod[1] - ny * spread + vy * 0.15)], soft=3.0)
    fade = np.clip(1 - np.sqrt((XN - lampx) ** 2 + (YN - lampy) ** 2) / (vl * 1.3), 0, 1)
    cv.add('#fff6d8', beam * (0.10 + 0.40 * fade))
    if WIDE:
        # frost venting from the crippled capsule
        n_ = 500
        a = math.radians(-20) + (rng.random(n_) - 0.5) * 0.7
        d = rng.random(n_) ** 1.5 * 0.42
        xs, ys = pod[0] + 0.03 + d * np.cos(a), pod[1] - 0.04 - d * np.sin(a) * 1.0 - d * 0.3
        dots(cv, xs, ys, 0.6 * (1 - d / 0.45), '#eaf6ff', 1.8)
        plume = poly([(pod[0] + 0.03, pod[1] - 0.03), (pod[0] + 0.42, pod[1] - 0.30), (pod[0] + 0.40, pod[1] - 0.05)], soft=12.0)
        cv.add('#cfe6ff', blur(plume, 0.03) * 0.35)
    # the tumbling pod
    for k_ in (0, 1):
        r_ = s_p * (0.85 + 0.25 * k_)
        cv.add('#cfe4ff', arc(pod[0], pod[1], r_, r_, 200 + 40 * k_, 290 + 40 * k_, mw(0.007, 0.0025)) * (0.45 - 0.15 * k_))
    _pod(cv, pod[0], pod[1], s_p, a_p, scorched=WIDE)
    # the tug and its grappling arm
    sh, lamp = _tug(cv, tg[0], tg[1], s_t, a_t)
    elbow = (sh[0] + (pod[0] - sh[0]) * 0.45, min(sh[1], pod[1]) - (0.10 if ICON else 0.12))
    claw = (pod[0] - (pod[0] - sh[0]) * 0.18 * (s_p / 0.17), pod[1] + (sh[1] - pod[1]) * 0.12)
    armw = mw(0.026, 0.012)
    cv.shape(lines([(sh, elbow, claw)], armw), '#e6e8ec', bevel=armw * 0.4, gloss=0.5, shadow=0.25, outline=0.6, ow=mw(0.008, 0.004))
    cv.over('#c8241c', ell(elbow[0], elbow[1], armw * 0.75) * 0.95)
    cv.shape(ell(elbow[0], elbow[1], armw * 0.75), '#c8241c', bevel=0.004, gloss=0.5, shadow=0, outline=0.5, ow=mw(0.006, 0.003))
    ca = math.atan2(claw[1] - elbow[1], claw[0] - elbow[0])
    for sg in (-1, 1):
        a2 = ca + sg * 0.6
        tip = (claw[0] + math.cos(a2) * armw * 1.6, claw[1] + math.sin(a2) * armw * 1.6)
        cv.shape(line([claw, tip], armw * 0.55), '#9aa0a8', bevel=0, shadow=0, outline=0.5, ow=mw(0.006, 0.003))
    cv.glow(ell(lamp[0], lamp[1], s_t * 0.05), '#fff4c0', s_t * 0.12, 0.9)
    return fin(cv, 'gold', 'gold')


# ============================================================== 7. Glaser's Powersat
def hz_glasers_powersat():
    cv = Canvas(90107)
    rng = cv.rng
    cv.fill(vgrad('#02040b', '#080e1e'))
    starfield(cv, 60, 0.75, big=1)
    # the Sun beyond the top-right edge
    sx, sy = (1.05, -0.08) if ICON else (1.40, -0.10)
    d = np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2)
    cv.add('#ffd27a', np.clip(1 - d / 0.95, 0, 1) ** 2.2 * 0.55)
    cv.add('#fff4d8', np.clip(1 - d / 0.30, 0, 1) ** 2 * 0.8)
    if ICON:
        ec, er = (0.06, 1.24), 0.56
        TL, TR, BL = (0.33, 0.15), (0.93, 0.27), (0.23, 0.42)
        ant, ar = (0.21, 0.56), 0.12
        tgt = (0.16, 0.86)
        nu, nv = 10, 5
    else:
        ec, er = (-0.02, 1.30), 0.66
        TL, TR, BL = (0.18, 0.08), (1.16, 0.26), (0.06, 0.40)
        ant, ar = (0.04, 0.55), 0.085
        tgt = (-0.02, 0.87)
        nu, nv = 18, 7
    disc, landm = night_earth(cv, ec[0], ec[1], er, sun=(1.0, -0.6), cities=1400 if WIDE else 700)
    if WIDE:
        # the receiving field: a fine glowing grid of lights on the night side
        rx_, ry_ = 0.065, 0.022
        rec = ell(tgt[0], tgt[1], rx_, ry_)
        gridm = np.clip(np.cos((XN - tgt[0]) * 2 * math.pi / 0.008) * 2 - 1.2, 0, 1) + np.clip(np.cos((YN - tgt[1]) * 2 * math.pi / 0.006) * 2 - 1.2, 0, 1)
        cv.add('#ffb050', rec * np.clip(gridm, 0, 1) * 0.8)
        cv.glow(rec, '#ff9a3a', 0.02, 0.6)
    else:
        cv.glow(ell(tgt[0], tgt[1], 0.04, 0.015), '#ffb050', 0.02, 0.9)
    # the beam: an invisible beam shown as a faint shimmer
    vx, vy = tgt[0] - ant[0], tgt[1] - ant[1]
    vl = math.hypot(vx, vy)
    nx, ny = -vy / vl, vx / vl
    beam = poly([(ant[0] + nx * ar * 0.9, ant[1] + ny * ar * 0.3), (ant[0] - nx * ar * 0.9, ant[1] - ny * ar * 0.3),
                 (tgt[0] - nx * 0.03, tgt[1] - ny * 0.03), (tgt[0] + nx * 0.03, tgt[1] + ny * 0.03)], soft=3.0)
    t = ((XN - ant[0]) * vx + (YN - ant[1]) * vy) / (vl * vl)
    wav = 0.5 + 0.5 * np.sin(t * (60 if WIDE else 26) + (noise(rng, 8, 2) - 0.5) * 4)
    cv.add('#ffe6a8', beam * (0.10 + 0.14 * wav))
    # the panel slab: a vast flat lattice of dark blue cells
    BR = (TR[0] + BL[0] - TL[0], TR[1] + BL[1] - TL[1])
    slab = poly([TL, TR, BR, BL])
    edge = poly([BL, BR, (BR[0], BR[1] + mw(0.025, 0.014)), (BL[0], BL[1] + mw(0.025, 0.014))])
    cv.shape(edge, '#5a4a2a', bevel=0, shadow=0.4, outline=0.6, ow=mw(0.008, 0.004))
    ax, ay = TR[0] - TL[0], TR[1] - TL[1]
    bx, by = BL[0] - TL[0], BL[1] - TL[1]
    det = ax * by - ay * bx
    u = ((XN - TL[0]) * by - (YN - TL[1]) * bx) / det
    v = (-(XN - TL[0]) * ay + (YN - TL[1]) * ax) / det
    cells = np.clip((np.abs(((u * nu) % 1) - 0.5) - 0.44) * 30, 0, 1) + np.clip((np.abs(((v * nv) % 1) - 0.5) - 0.42) * 30, 0, 1)
    fine = np.clip((np.abs(((u * nu * 4) % 1) - 0.5) - 0.46) * 30, 0, 1)
    base = full3('#14306e') * (0.8 + 0.4 * (1 - v))[..., None] * (0.85 + 0.3 * noise(rng, 20, 2))[..., None]
    cv.shape(slab, np.clip(base, 0, 1), bevel=0, gloss=0, shadow=0.4, outline=0.6, ow=mw(0.008, 0.004), grad=0)
    cv.add('#ffd27a', slab * np.clip(u * 0.6 + (1 - v) * 0.3 - 0.25, 0, 1) * 0.35)
    cv.over('#c8a050', slab * np.clip(cells, 0, 1) * 0.85)
    cv.over('#2a4a8a', slab * fine * 0.5)
    cv.add('#fff0c0', lines([(TL, TR)], mw(0.008, 0.003)) * 0.8)
    # the round transmitting antenna on a yoke at the near end
    cv.shape(lines([(BL, (ant[0] - ar * 0.6, ant[1] - ar * 0.2)), ((BL[0] + 0.06, BL[1] + 0.02), (ant[0] + ar * 0.6, ant[1] - ar * 0.2))],
                   mw(0.012, 0.004)), '#9aa0a8', bevel=0, shadow=0, outline=0.5, ow=mw(0.006, 0.003))
    face = ell(ant[0], ant[1], ar, ar * 0.42)
    cv.shape(shift(face, 0, ar * 0.10), '#5a6068', bevel=0.004, shadow=0.3, outline=0.6, ow=mw(0.008, 0.004))
    cv.shape(face, rgrad(ant[0] - ar * 0.3, ant[1] - ar * 0.1, ar * 1.2, '#f2eee0', '#9a9488'), bevel=ar * 0.1, gloss=0.4, shadow=0,
             outline=0.6, ow=mw(0.008, 0.004))
    cv.mul(union(ring(ant[0], ant[1], ar * 0.66, ar * 0.42 * 0.66, mw(0.006, 0.002)), ring(ant[0], ant[1], ar * 0.33, ar * 0.42 * 0.33, mw(0.006, 0.002))) * face, 0.3)
    cv.glow(ell(ant[0], ant[1] + ar * 0.25, ar * 0.5, ar * 0.15), '#ffe0a0', ar * 0.6, 0.5)
    return fin(cv, 'gold', 'gold')


# ============================================================== 8. The Fallen Astronaut Memorial
def _fallen_figure(cv, cx, cy, s, warm=True, shadow=True):
    m, hand, (hx, hy), hr = fig(cx, cy + s * 0.5, s, 1, arm=8, arm2=-8, stride=0.08)
    m = union(m, ell(hx, hy, hr * 1.25))
    m = rot(m, 90, cx, cy)
    if shadow:
        cv.mul(blur(shift(m, s * 0.10, s * 0.035), s * 0.03), 0.65)
    cv.shape(m, vgrad('#f4f6f8', '#7a828c', cy - s * 0.15, cy + s * 0.15), bevel=s * 0.06, gloss=0.7, shadow=0, outline=0.6,
             ow=mw(0.008, 0.003))
    if warm:
        cv.add('#ffc890', np.clip(m - shift(m, s * 0.025, s * 0.03), 0, 1) * 0.6)
    return m


def _plaque(cv, pts, s, rows=7, lw=None):
    """The memorial plaque: a metal plate with rows of engraved strokes (a list of names suggested, no letters)."""
    pm = poly(pts)
    cv.mul(blur(shift(pm, s * 0.06, s * 0.03), s * 0.03), 0.55)
    cv.shape(pm, agrad('#c4cad2', '#4e545e', 60), bevel=s * 0.03, gloss=0.5, shadow=0, outline=0.75, ow=mw(0.010, 0.003))
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = pts
    segs = []
    lens = [0.30, 0.24, 0.32, 0.20, 0.27, 0.31, 0.22]
    for i in range(rows):
        t = 0.20 + i * (0.66 / max(1, rows - 1))
        for j, a in enumerate((0.10, 0.54)):
            b = a + lens[(i * 2 + j) % len(lens)]
            ya0 = y0 + (y3 - y0) * t
            ya1 = y1 + (y2 - y1) * t
            xa0 = x0 + (x3 - x0) * t
            xa1 = x1 + (x2 - x1) * t
            segs.append(((xa0 + (xa1 - xa0) * a, ya0 + (ya1 - ya0) * a), (xa0 + (xa1 - xa0) * b, ya0 + (ya1 - ya0) * b)))
    em = lines(segs, lw or mw(0.0065, max(0.0015, s * 0.012)))
    cv.add('#ffffff', np.clip(shift(em, 0, (lw or 0.004) * 0.6) - em, 0, 1) * pm * 0.35)
    cv.mul(em * pm, 0.6)
    cv.add('#ffd8a0', np.clip(pm - shift(pm, s * 0.012, s * 0.012), 0, 1) * 0.5)
    return pm


def _dust(cv, y0, y1, col0='#4c4c4a', col1='#a8a7a0'):
    rng = cv.rng
    gm = band(y0, 1.2)
    g = grain(rng, 14, 70)
    tex = vgrad(col0, col1, y0, y1) * (0.82 + 0.3 * g[..., None]) * (0.9 + 0.2 * noise(rng, 30, 2))[..., None]
    cv.over(np.clip(tex, 0, 1), gm)
    for _ in range(int(14 * (XMAX - XMIN))):
        x = randx(rng)
        y = y0 + 0.03 + rng.random() ** 0.7 * (y1 - y0)
        rx = (0.01 + 0.03 * rng.random()) * (0.4 + (y - y0) / max(0.01, y1 - y0))
        cm = ell(x, y, rx, rx * 0.3, soft=1.2)
        cv.mul(cm, 0.25)
        cv.add('#ffffff', np.clip(shift(cm, 0, rx * 0.12) - cm, 0, 1) * 0.15)


def hz_fallen_astronaut_memorial():
    cv = Canvas(90108)
    rng = cv.rng
    if ICON:
        cv.fill(vgrad('#01030c', '#0c1a3c', 0, 0.42))
        starfield(cv, 40, 0.8, big=1)
        earth(cv, 0.80, 0.18, 0.07, light=(-0.75, -0.2), night=0.02, scale=20)
        _dust(cv, 0.40, 1.0, '#2e2e2e', '#6e6d68')
        # the warm low sunlight from the left grazing the dust
        cv.add('#ffcf9a', hgrad('#ffffff', '#000000', -0.1, 0.8)[..., 0] * band(0.4, 1.2) * 0.10)
        # a boot print in the foreground for scale
        fp = rot(rrect(0.04, 0.83, 0.38, 0.96, 0.06), 6, 0.21, 0.895)
        cv.mul(fp, 0.5)
        ridges = rot(lines([((0.06, 0.845 + k_ * 0.018), (0.36, 0.845 + k_ * 0.018)) for k_ in range(7)], 0.006), 6, 0.21, 0.895)
        cv.add('#d8d6cc', ridges * fp * 0.55)
        _plaque(cv, [(0.58, 0.39), (0.86, 0.37), (0.88, 0.60), (0.60, 0.62)], 0.4, rows=4, lw=0.016)
        _fallen_figure(cv, 0.43, 0.725, 0.56)
        return fin(cv, 'gold', 'gold')
    # ---- splash: the hall of names
    cv.fill(vgrad('#081028', '#030612'))
    # the curved wall of names, floor to ceiling
    wx, wy, wr = 0.50, 0.38, 0.27
    segs = []
    yy = -0.02
    while yy < 1.0:
        x = XMIN - 0.02
        while x < XMAX:
            L = 0.02 + 0.05 * rng.random()
            yc = yy + 0.16 * (x - 0.5) ** 2 * (0.5 - yy)
            yc2 = yy + 0.16 * (x + L - 0.5) ** 2 * (0.5 - yy)
            segs.append(((x, yc), (x + L, yc2)))
            x += L + 0.012 + 0.02 * rng.random()
        yy += 0.032
    names = lines(segs, 0.0035, soft=0.8)
    wallshade = np.clip(1 - np.abs(XN - 0.5) / 1.0, 0.3, 1)
    cv.add('#c8d4f0', names * wallshade * 0.55)
    # columns dividing the wall into bays
    for x in (-0.12, 0.14, 0.86, 1.12):
        cv.shape(rect(x - 0.018, -0.1, x + 0.018, 1.1), hgrad('#3a4660', '#141a2a', x - 0.018, x + 0.018), bevel=0.008, gloss=0.2, shadow=0.4,
                 outline=0.5, ow=0.004)
    # the great round window and the Moon filling it
    win = ell(wx, wy, wr)
    cv.mul(blur(ell(wx, wy, wr + 0.03), 0.02), 0.5)

    def moon(c):
        c.img = vgrad('#000207', '#02040c')
        starfield(c, 60, 0.6, big=0)
        mf = rock_field(c, wx + 0.07, wy + 0.10, 0.36, '#aaa9a2', mare=0.45, ncr=16, crater=0.6)
        orb(c, wx + 0.07, wy + 0.10, 0.36, mf, light=(-0.6, -0.55, 0.45), amb=0.04, gamma=0.8)
    clip_draw(cv, win, moon)
    cv.shape(ring(wx, wy, wr + 0.012, wr + 0.012, 0.028), agrad('#e6ecf2', '#6c7684', 50), bevel=0.012, gloss=0.6, shadow=0.3, outline=0.6, ow=0.004)
    # the warm spotlight and the pedestal with the small figure in lunar dust
    px, py = 0.50, 0.80
    spot = poly([(px - 0.03, -0.05), (px + 0.03, -0.05), (px + 0.17, py), (px - 0.17, py)], soft=8.0)
    cv.add('#ffd7a0', spot * vgrad('#000000', '#ffffff', 0.0, py)[..., 0] * 0.16)
    dd = drum(cv, px, py + 0.11, 0.17, 0.22, 0.05, 90, '#2a3246', capcol='#3c4458', light=(-0.5, -0.8, 0.4))
    top = ell(px, py, 0.17, 0.05)
    cv.over(full3('#8c8b86') * (0.85 + 0.3 * noise(rng, 60, 2))[..., None], ell(px, py, 0.155, 0.043))
    cv.add('#ffd7a0', ell(px, py, 0.155, 0.043) * 0.12)
    _plaque(cv, [(px + 0.035, py - 0.045), (px + 0.095, py - 0.05), (px + 0.098, py - 0.012), (px + 0.037, py - 0.008)], 0.12)
    _fallen_figure(cv, px - 0.035, py + 0.005, 0.09)
    cv.add('#ffd7a0', ell(px, py - 0.01, 0.14, 0.06, soft=8) * 0.10)
    # a few visitors floating in silence
    VIS = [(0.06, 0.60, 0.20, 28, '#2c3a5c', 1), (0.97, 0.52, 0.21, -34, '#4a4e58', -1), (-0.14, 0.34, 0.17, 55, '#3a3048', 1),
           (1.14, 0.78, 0.18, -20, '#2a3a4a', -1), (0.22, 0.88, 0.16, 15, '#46505e', 1)]
    for (x, y, s, a, c, d) in VIS:
        drifter(cv, x, y, s, a, c, '#b89478', '#2a2018', d=d, arm=25, arm2=-10, stride=0.15, sh=0.1)
    cv.mul(rgrad(0.5, 0.45, 1.2, '#000000', '#ffffff')[..., 0], 0.35)
    return fin(cv, 'gold', 'gold')


# ============================================================== 9. Fusion Drive Proving Ground
def _fusion_engine(cv, x, y, s, ang):
    P = rotf(x, y, ang)
    ow = mw(0.009, 0.004)
    # heavy clamps reaching out to the truss chords
    cl = polys([[P(-0.55 * s, -0.55 * s), P(-0.40 * s, -0.55 * s), P(-0.40 * s, 0.55 * s), P(-0.55 * s, 0.55 * s)],
                [P(-0.05 * s, -0.55 * s), P(0.08 * s, -0.55 * s), P(0.08 * s, 0.55 * s), P(-0.05 * s, 0.55 * s)]])
    cv.shape(cl, '#3c3f46', bevel=0.012, gloss=0.3, shadow=0.3, outline=0.6, ow=ow)
    # reactor drum
    rb = polys([[P(-0.75 * s, -0.30 * s), P(0.20 * s, -0.30 * s), P(0.28 * s, -0.22 * s), P(0.28 * s, 0.22 * s), P(0.20 * s, 0.30 * s),
                 P(-0.75 * s, 0.30 * s), P(-0.82 * s, 0.2 * s), P(-0.82 * s, -0.2 * s)]])
    cv.shape(rb, agrad('#c8ccd4', '#4a4e58', 55), bevel=0.1 * s, depth=1.4, gloss=0.5, shadow=0.3, outline=0.65, ow=ow)
    coils = polys([[P(u - 0.035 * s, -0.33 * s), P(u + 0.035 * s, -0.33 * s), P(u + 0.035 * s, 0.33 * s), P(u - 0.035 * s, 0.33 * s)]
                   for u in (-0.62 * s, -0.25 * s, 0.14 * s)])
    cv.shape(coils, '#8a5ad0', bevel=0.012, gloss=0.6, shadow=0, outline=0.55, ow=ow)
    # clamp bands over the drum
    cv.shape(polys([[P(-0.55 * s, -0.34 * s), P(-0.40 * s, -0.34 * s), P(-0.40 * s, 0.34 * s), P(-0.55 * s, 0.34 * s)],
                    [P(-0.05 * s, -0.34 * s), P(0.08 * s, -0.34 * s), P(0.08 * s, 0.34 * s), P(-0.05 * s, 0.34 * s)]]),
             '#2c2f36', bevel=0.008, gloss=0.3, shadow=0, outline=0.6, ow=ow)
    # magnetic nozzle: a flaring cage of rings
    for k_, u in enumerate((0.34, 0.46, 0.58)):
        rr_ = (0.20 + 0.09 * k_) * s
        m = polys([[P(u * s - 0.02 * s, -rr_), P(u * s + 0.02 * s, -rr_), P(u * s + 0.02 * s, rr_), P(u * s - 0.02 * s, rr_)]])
        cv.shape(m, '#b48cff', bevel=0.004, gloss=0.6, shadow=0, outline=0.55, ow=ow)
    cv.shape(lines([(P(0.28 * s, -0.2 * s), P(0.58 * s, -0.38 * s)), (P(0.28 * s, 0.2 * s), P(0.58 * s, 0.38 * s))], mw(0.01, 0.004)), '#8a8e96',
             bevel=0, shadow=0, outline=0.4, ow=ow)
    return P(0.30 * s, 0)


def hz_fusion_proving_ground():
    cv = Canvas(90109)
    rng = cv.rng
    cv.fill(vgrad('#020206', '#07050e'))
    if WIDE:
        milkyway(cv, 0.5, 0.35, 12, 0.22, '#c8c0ff', 0.12)
    starfield(cv, 70, 0.8, big=2)
    if ICON:
        far, eng, s, ang = (0.94, 0.21), (0.40, 0.60), 0.18, 215
        tw = 0.11
    else:
        far, eng, s, ang = (1.40, 0.10), (0.36, 0.56), 0.15, 205
        tw = 0.08
        sunstar(cv, 1.12, 0.84, 0.006, spikes=4, slen=0.08, halo=6)
    ua = math.radians(ang)
    ux, uy = math.cos(ua), -math.sin(ua)
    # the jet first (it streams away beyond the frame)
    j0 = (eng[0] + ux * s * 0.6, eng[1] + uy * s * 0.6)
    j1 = (eng[0] + ux * 2.0, eng[1] + uy * 2.0)
    core = line([j0, j1], mw(0.016, 0.007), soft=1.0)
    d = np.sqrt((XN - j0[0]) ** 2 + (YN - j0[1]) ** 2)
    fall = np.clip(1 - d / 1.6, 0.25, 1)
    cv.add('#6a2ad0', blur(line([j0, j1], mw(0.05, 0.03)), mw(0.03, 0.02)) * 0.9 * fall)
    cv.glow(core, '#b080ff', mw(0.022, 0.012), 1.0)
    cv.add('#f4ecff', core * fall)
    cv.glow(ell(j0[0], j0[1], mw(0.03, 0.02)), '#e0c8ff', mw(0.05, 0.04), 1.0)
    # the long open girder frame
    tm = truss(far, (eng[0] - ux * s * 0.6, eng[1] - uy * s * 0.6), tw, mw(0.07, 0.045), mw(0.016, 0.006), mw(0.010, 0.0035))
    back = truss((far[0] + 0.02, far[1] - 0.025), (eng[0] - ux * s * 0.6 + 0.02, eng[1] - uy * s * 0.6 - 0.025), tw, mw(0.07, 0.045),
                 mw(0.012, 0.005), mw(0.008, 0.003))
    cv.shape(back, '#4a4e56', bevel=0, shadow=0, outline=0.4, ow=mw(0.006, 0.003))
    cv.shape(tm, agrad('#d8dce2', '#7a8088', 40), bevel=mw(0.004, 0.002), gloss=0.4, shadow=0.3, outline=0.55, ow=mw(0.007, 0.0035))
    # violet light from the jet on the truss underside
    cv.add('#b080ff', tm * np.clip(1 - d / 0.5, 0, 1) * 0.35)
    _fusion_engine(cv, eng[0], eng[1], s, ang)
    if WIDE:
        # observation pods at a safe distance, windows lit
        for (x, y, r) in ((-0.06, 0.20, 0.035), (0.98, 0.74, 0.04), (1.18, 0.56, 0.025)):
            sphere_shade(cv, x, y, r, '#c8ccd2', amb=0.1)
            cv.over('#1c2430', ell(x - r * 0.15, y - r * 0.05, r * 0.55, r * 0.22) * 0.9)
            cv.add('#ffd890', ells([(x - r * 0.45 + i * r * 0.3, y - r * 0.05, r * 0.08, r * 0.08) for i in range(4)]) * 0.9)
            cv.add('#b080ff', ell(x, y, r) * 0.12)
            cv.shape(rect(x - 0.002, y + r, x + 0.002, y + r * 2.2), '#8a8e96', bevel=0, shadow=0, outline=0.3, ow=0.003)
            sunstar(cv, x, y + r * 2.3, 0.003, col='#ff8070', glow='#ff4030', spikes=0, halo=4)
    return fin(cv, 'gold', 'gold')


# ============================================================== 10. The Habitat Compact
SASH = ['#c8302c', '#2f6fd0', '#3fae5a', '#e8b030', '#8a4ad0', '#2ab0b0', '#e86a20']


def _seal(cv, x, y, r, col, tail=True):
    ow = mw(0.007, 0.003)
    if tail:
        for sg in (-1, 1):
            cv.shape(poly([(x + sg * r * 0.15, y), (x + sg * r * 0.75, y), (x + sg * r * 0.95, y + r * 2.6), (x + sg * r * 0.55, y + r * 2.3),
                           (x + sg * r * 0.35, y + r * 2.6)]), col, bevel=0.004, gloss=0.3, shadow=0.25, outline=0.5, ow=ow)
    blob = union(ell(x, y, r), ell(x + r * 0.15, y + r * 0.1, r * 0.95), ell(x - r * 0.12, y - r * 0.08, r * 0.92))
    cv.shape(blob, col, bevel=r * 0.35, depth=1.3, gloss=0.5, shadow=0.35, outline=0.6, ow=ow)
    gm = ring(x, y, r * 0.48, r * 0.24, max(r * 0.12, mw(0.008, 0.002)))
    cv.add('#ffffff', gm * 0.3)
    cv.mul(np.clip(shift(gm, r * 0.06, r * 0.06) - gm, 0, 1), 0.3)


def _document(cv, cx, cy, w, h, ang, seals=6, stroke=None):
    R_ = lambda m: rot(m, ang, cx, cy)
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    sheet = R_(rect(x0, y0, x1, y1))
    cv.mul(blur(shift(sheet, w * 0.04, h * 0.03), w * 0.04), 0.6)
    cv.shape(sheet, vgrad('#f6ecd2', '#dccca6', y0, y1), bevel=w * 0.02, gloss=0.1, shadow=0, outline=0.5, ow=mw(0.008, 0.003))
    sw = stroke or mw(0.008, max(0.0018, w * 0.012))
    segs = [((cx - w * 0.22, y0 + h * 0.10), (cx + w * 0.22, y0 + h * 0.10))]
    rng = np.random.default_rng(7)
    for i in range(9):
        y = y0 + h * (0.19 + i * 0.058)
        x = x0 + w * (0.10 if i else 0.16)
        while x < x1 - w * 0.14:
            L = w * (0.05 + 0.14 * rng.random())
            segs.append(((x, y), (min(x + L, x1 - w * 0.1), y)))
            x += L + w * 0.035
    cv.over('#5a4a36', R_(lines(segs[:1], sw * 1.8)) * 0.8)
    cv.over('#6a5a44', R_(lines(segs[1:], sw)) * 0.7)
    # a row of signatures above the seals
    sig = []
    for i in range(seals):
        sx = x0 + w * (0.12 + 0.76 * i / max(1, seals - 1))
        sig.append(bez((sx - w * 0.05, y0 + h * 0.76), (sx, y0 + h * 0.70), (sx + w * 0.05, y0 + h * 0.75), n=8))
    cv.over('#2a3a6a', R_(lines(sig, sw * 0.9)) * 0.75)
    a = math.radians(ang)
    pts = []
    for i in range(seals):
        sx = x0 + w * (0.12 + 0.76 * i / max(1, seals - 1))
        sy = y0 + h * 0.86
        pts.append((cx + (sx - cx) * math.cos(a) + (sy - cy) * math.sin(a), cy - (sx - cx) * math.sin(a) + (sy - cy) * math.cos(a)))
    return sheet, pts


def hz_habitat_compact():
    cv = Canvas(90110)
    rng = cv.rng
    if ICON:
        cv.fill(vgrad('#4a2c18', '#24140a'))
        g = grain(rng, 4, 40)
        cv.img = np.clip(cv.img * (0.75 + 0.45 * g[..., None]), 0, 1)
        cv.add('#ffd8a0', rgrad(0.55, 0.45, 0.6, '#ffffff', '#000000')[..., 0] * 0.18)
        sheet, pts = _document(cv, 0.555, 0.50, 0.64, 0.80, -4, seals=5)
        for i, (x, y) in enumerate(pts):
            _seal(cv, x, y, 0.048, SASH[i])
        # the stylus
        cv.shape(line([(0.80, 0.94), (0.97, 0.62)], 0.024), agrad('#e6ecf2', '#6c7684', 30), bevel=0.008, gloss=0.6, shadow=0.4, outline=0.6)
        cv.shape(line([(0.80, 0.94), (0.83, 0.885)], 0.012), '#2a2a30', bevel=0, shadow=0, outline=0.4)
        return fin(cv, 'gold', 'gold')
    # ---- splash: the signing in a round chamber
    _wood_wall(cv, '#4a2c18', '#20120a', 0.09)
    cv.mul(np.clip(np.abs(XN - 0.5) / 0.85, 0, 1) ** 2, 0.6)
    # the wide window onto near-Earth space: habitats in a loose cluster
    win = rrect(0.02, 0.06, 0.98, 0.50, 0.05)
    win = union(win, ell(0.5, 0.06, 0.48, 0.06) * band(-1, 0.1))

    def view(c):
        c.img = vgrad('#01030a', '#0a1838')
        starfield(c, 100, 0.85, big=2)
        earth(c, 0.5, 1.95, 1.50, light=(-0.3, -0.9), scale=1.6)
        mini_wheel(c, 0.18, 0.22, 0.075, -10)
        mini_cyl(c, 0.40, 0.17, 0.16, 0.045, 12)
        sphere_shade(c, 0.64, 0.25, 0.04, '#dfe3ea', amb=0.15)
        c.over('#3fae5a', ell(0.64, 0.25, 0.04, 0.008) * 0.8)
        mini_wheel(c, 0.84, 0.15, 0.05, 15, col='#d8dce2')
        mini_cyl(c, 0.83, 0.33, 0.10, 0.03, -20, col='#e2dccc')
        sphere_shade(c, 0.30, 0.36, 0.025, '#e2e6ec', amb=0.15)
        c.over('#e8b030', ell(0.30, 0.36, 0.025, 0.006) * 0.8)
        for (x, y) in ((0.10, 0.40), (0.52, 0.34), (0.72, 0.12), (0.94, 0.30)):
            glowdot(c, x, y, 0.003, '#ffe0a0', g=3)
    clip_draw(cv, win, view)
    cv.shape(sub(rrect(0.0, 0.04, 1.0, 0.52, 0.06), win), '#3a2414', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.5)
    for x in (0.26, 0.5, 0.74):
        cv.shape(rect(x - 0.008, 0.05, x + 0.008, 0.51), '#3a2414', bevel=0.005, gloss=0.3, shadow=0.3, outline=0.5)
    # the round table (seen from above at a slant) with one short document
    tx, ty = 0.50, 0.80
    cv.mul(blur(ell(tx + 0.01, ty + 0.05, 0.36, 0.10), 0.02), 0.5)
    cv.shape(ell(tx, ty + 0.025, 0.34, 0.095), '#2a160a', bevel=0.01, shadow=0, outline=0.6)
    cv.shape(ell(tx, ty, 0.34, 0.09), rgrad(tx - 0.1, ty - 0.03, 0.4, '#8a5a34', '#4a2a14'), bevel=0.02, gloss=0.4, shadow=0, outline=0.6)
    sheet = poly([(tx - 0.07, ty - 0.035), (tx + 0.06, ty - 0.045), (tx + 0.085, ty + 0.035), (tx - 0.06, ty + 0.045)])
    cv.shape(sheet, '#f2e6c8', bevel=0.004, gloss=0.1, shadow=0.4, outline=0.5)
    cv.over('#6a5a44', lines([((tx - 0.045, ty - 0.02 + k_ * 0.012), (tx + 0.045, ty - 0.025 + k_ * 0.012)) for k_ in range(4)], 0.0025) * sheet * 0.6)
    for i in range(5):
        cv.shape(ell(tx - 0.04 + i * 0.022, ty + 0.03 - i * 0.002, 0.008, 0.005), SASH[i], bevel=0.003, shadow=0, outline=0.4, ow=0.003)
    # delegates floating round the table, each with a sash of a different colour
    DEL = [(-0.14, 0.58, 0.27, 8, '#2a3448', 1), (0.06, 0.70, 0.27, -6, '#4a3a2a', 1), (0.96, 0.66, 0.28, 6, '#2c3a2c', -1),
           (1.15, 0.56, 0.26, -10, '#3a2a3a', -1), (0.22, 0.88, 0.26, 4, '#3a3a40', 1), (0.80, 0.90, 0.27, -4, '#2a3a4a', -1)]
    SK = ['#c89a74', '#8a5a3a', '#e8c0a0', '#5a3a26', '#d8a882', '#b07a54']
    for i, (x, y, s, a, c, d) in enumerate(DEL):
        drifter(cv, x, y, s, a, c, SK[i], '#2a1e16' if i % 2 else '#7a7a7a', d=d, arm=(70, 50), arm2=20, sash=SASH[i], stride=0.2)
    # the one who signs, leaning over the document with a stylus
    hand = drifter(cv, 0.62, 0.66, 0.30, 14, '#5a2a2a', '#c89a74', '#1a1410', d=-1, arm=(120, 150), arm2=60, sash=SASH[6], stride=0.25)
    if hand:
        cv.shape(line([hand, (tx + 0.03, ty - 0.005)], 0.006), '#d8dce2', bevel=0, shadow=0.2, outline=0.5, ow=0.003)
    cv.add('#ffe8c0', ell(0.5, 0.75, 0.4, 0.2, soft=10) * 0.06)
    return fin(cv, 'gold', 'gold')


# ============================================================== 11. Oberth's Mirror
def _hex_disc(cv, cx, cy, rx, ry, ang, cell):
    """Round mirror of hexagonal panels, seen at a slant (ry < rx), rotated by ang."""
    disc = rot(ell(cx, cy, rx, ry), ang, cx, cy)
    a = math.radians(ang)
    lx = (XN - cx) * math.cos(a) - (YN - cy) * math.sin(a)
    ly = ((XN - cx) * math.sin(a) + (YN - cy) * math.cos(a)) * rx / ry
    k = 2 * math.pi / cell
    f = np.zeros_like(lx)
    for t in (0, 60, 120):
        r_ = math.radians(t)
        f = f + np.cos(k * (lx * math.cos(r_) + ly * math.sin(r_)))
    walls = np.clip((0.2 - f) * 1.2, 0, 1)
    return disc, walls, lx, ly


def hz_oberths_mirror():
    cv = Canvas(90111)
    rng = cv.rng
    cv.fill(vgrad('#010309', '#050b1c'))
    starfield(cv, 80, 0.85, big=2)
    if ICON:
        ec, er = (0.40, 1.46), 0.82
        mc, mrx, mry, mang = (0.58, 0.30), 0.28, 0.13, -14
        patch = (0.36, 0.80, 0.11, 0.035)
        stn = (0.88, 0.18)
        cell = 0.045
    else:
        ec, er = (0.45, 1.95), 1.32
        mc, mrx, mry, mang = (0.62, 0.25), 0.25, 0.11, -12
        patch = (0.40, 0.78, 0.13, 0.04)
        stn = (0.95, 0.30)
        cell = 0.032
    # the Earth's night side, the Sun just beyond the limb at the right
    disc, landm = night_earth(cv, ec[0], ec[1], er, sun=(1.0, -0.15), cities=1600 if WIDE else 700, lit=0.06)
    sx, sy = ec[0] + er * 0.97, ec[1] - er * 0.26
    d = np.sqrt((XN - (XMAX + 0.05)) ** 2 + (YN - sy) ** 2)
    cv.add('#ffd8a0', np.clip(1 - d / 0.6, 0, 1) ** 3 * 0.5 * (1 - disc))
    # the lit patch of snowy farmland
    pm = ell(*patch, soft=6.0) * disc
    fields = np.clip(np.cos((XN - patch[0]) * 2 * math.pi / mw(0.03, 0.012)) * 3 - 2.4, 0, 1) + np.clip(np.cos((YN - patch[1]) * 2 * math.pi / mw(0.02, 0.008)) * 3 - 2.4, 0, 1)
    cv.over('#dfe8f2', pm * 0.85)
    cv.mul(pm * np.clip(fields, 0, 1), 0.25)
    cv.glow(pm, '#f6ecd0', mw(0.04, 0.03), 0.5)
    # the broad pale beam from the mirror's face down to the patch
    a = math.radians(mang)
    left = (mc[0] - mrx * math.cos(a) * 0.85, mc[1] + mrx * math.sin(a) * 0.85 + mry * 0.4)
    right = (mc[0] + mrx * math.cos(a) * 0.85, mc[1] - mrx * math.sin(a) * 0.85 + mry * 0.4)
    beam = poly([left, right, (patch[0] + patch[2], patch[1]), (patch[0] - patch[2], patch[1])], soft=8.0)
    t = np.clip((YN - mc[1]) / (patch[1] - mc[1]), 0, 1)
    cv.add('#f6e2b0', beam * (0.20 - 0.08 * t))
    # the control station beside it
    dd = drum(cv, stn[0], stn[1], mw(0.028, 0.02), mw(0.10, 0.08), mw(0.012, 0.008), -14, '#d8dce2', capcol='#b8bcc2')
    cv.over('#2a3a54', dd['strip'](0.3, 0.7) * rot(band(stn[1] - 0.004, stn[1] + 0.006), -14, stn[0], stn[1]) * 0.9)
    cv.shape(line([(stn[0] - mw(0.05, 0.04), stn[1] + 0.01), (mc[0] + mrx * 0.8, mc[1] - 0.02)], mw(0.008, 0.003)), '#8a8e96', bevel=0, shadow=0,
             outline=0.35, ow=0.003)
    # the mirror: hexagonal panels, silver catching the Sun, warm at the sunward rim
    dm, walls, lx, ly = _hex_disc(cv, mc[0], mc[1], mrx, mry, mang, cell)
    cv.shape(shift(dm, 0, mw(0.012, 0.008)), '#4a505a', bevel=0, shadow=0.3, outline=0.6, ow=mw(0.008, 0.004))
    sil = rgrad(mc[0] + mrx * 0.5, mc[1] - mry * 0.4, mrx * 1.8, '#fffaf0', '#8a96a8')
    sil = sil * (0.85 + 0.3 * noise(rng, 1.0 / cell, 1))[..., None]
    cv.shape(dm, np.clip(sil, 0, 1), bevel=mw(0.012, 0.006), gloss=0.5, shadow=0, outline=0.65, ow=mw(0.009, 0.004))
    cv.mul(walls * dm, 0.45)
    cv.add('#ffe6a8', dm * np.clip(lx / mrx, 0, 1) ** 2 * 0.45)
    rim = rot(ring(mc[0], mc[1], mrx, mry, mw(0.012, 0.005)), mang, mc[0], mc[1])
    cv.shape(rim, '#c8ccd2', bevel=0.004, gloss=0.5, shadow=0, outline=0.5, ow=mw(0.006, 0.003))
    spark(cv, mc[0] + mrx * 0.62, mc[1] - mry * 0.35, mw(0.09, 0.06), '#fff6d8', 1.0)
    return fin(cv, 'gold', 'gold')


# ============================================================== 12. Pirquet Station
IVORY = '#ece2c8'
RUST = '#a8442a'


def _pq_station(cv, x, y, L, R, ang, tanks=3):
    LT = (-0.55, -0.75, 0.6)
    ow = mw(0.009, 0.004)
    P = rotf(x, y, ang)
    # tank cluster at the right end
    tk = []
    for i in range(tanks):
        u = L * 0.5 + R * (0.55 + 0.95 * (i // 2))
        v = R * (0.55 if i % 2 == 0 else -0.55)
        tk.append((P(u, v), R * 0.62))
    tk.sort(key=lambda q: q[0][1])
    for (tx, ty), tr in tk:
        sphere_shade(cv, tx, ty, tr, RUST if (tx * 7) % 1 > 0.5 else IVORY, light=LT)
    dd = drum(cv, x, y, R, L, R * 0.38, ang, IVORY, capcol='#d8ccb0', light=LT)
    for (t0, t1) in ((0.12, 0.18), (0.80, 0.86)):
        cv.over(RUST, dd['strip'](t0, t1) * 0.92)
    for t in (0.33, 0.50, 0.66):
        cv.mul(dd['hoop'](t, mw(0.007, 0.003)), 0.4)
    # rivets and round portholes
    rv = []
    for t in np.linspace(0.05, 0.95, 22 if ICON else 40):
        for vv in (-0.62, 0.62):
            rv.append((*P(-L / 2 + L * t, R * vv), mw(0.004, 0.0022), mw(0.004, 0.0022)))
    cv.mul(ells(rv) * dd['side'], 0.4)
    ph = [(*P(-L / 2 + L * t, -R * 0.1), mw(0.012, 0.009), mw(0.012, 0.009)) for t in (0.26, 0.42, 0.58, 0.74)]
    pm = ells(ph)
    cv.shape(pm, '#26364e', bevel=0.004, gloss=0.8, shadow=0, outline=0.6, ow=ow)
    cv.add('#ffd890', shift(pm, mw(0.004, 0.002), mw(0.004, 0.002)) * pm * 0.6)
    return P, dd


def _pq_ship(cv, x0, x1, y, r, ang=0.0, built=0.55):
    """Long interplanetary ship being assembled: the front skinned, the rest an open ring-and-stringer frame."""
    ow = mw(0.008, 0.004)
    xm = x1 - (x1 - x0) * built
    # open frame part
    frame = []
    n = max(3, int((xm - x0) / (r * 1.4)))
    for i in range(n + 1):
        xx = x0 + (xm - x0) * i / n
        frame.append(((xx, y - r), (xx, y + r)))
    frame += [((x0, y - r), (xm, y - r)), ((x0, y + r), (xm, y + r)), ((x0, y), (xm, y))]
    cv.shape(lines(frame, mw(0.010, 0.004)), '#9aa0a8', bevel=0, shadow=0.25, outline=0.5, ow=ow)
    # engine bell at the back
    cv.shape(poly([(x0, y - r * 0.6), (x0 - r * 1.1, y - r * 1.0), (x0 - r * 1.1, y + r * 1.0), (x0, y + r * 0.6)]), '#5a5e66', bevel=0.006,
             gloss=0.4, shadow=0.2, outline=0.6, ow=ow)
    # skinned forward part with nose
    body = union(rect(xm, y - r, x1 - r * 1.5, y + r), poly([(x1 - r * 1.5, y - r), (x1, y), (x1 - r * 1.5, y + r)]))
    cv.shape(body, vgrad(IVORY, '#a89c80', y - r, y + r), bevel=r * 0.5, gloss=0.5, shadow=0.3, outline=0.6, ow=ow)
    cv.over(RUST, rect(xm + (x1 - xm) * 0.25, y - r, xm + (x1 - xm) * 0.32, y + r) * body * 0.9)
    cv.over(RUST, rect(x1 - r * 2.2, y - r, x1 - r * 1.9, y + r) * body * 0.9)


def hz_pirquet_station():
    cv = Canvas(90112)
    rng = cv.rng
    if ICON:
        # an engineering drawing brought to life: blueprint field with its construction lines
        cv.fill(vgrad('#123058', '#0a1a34'))
        grid = np.clip(np.cos(XN * 2 * math.pi / 0.0625) * 4 - 3.7, 0, 1) + np.clip(np.cos(YN * 2 * math.pi / 0.0625) * 4 - 3.7, 0, 1)
        cv.add('#8fb8e8', np.clip(grid, 0, 1) * 0.10)
        cv.add('#d8e8ff', arc(0.5, 1.75, 0.95, 0.95, 220, 320, 0.008) * 0.55)
        cv.add('#d8e8ff', arc(0.5, 1.75, 1.20, 1.20, 225, 315, 0.005) * 0.3)
        cv.add('#d8e8ff', arc(0.5, 1.75, 1.32, 1.12, 230, 310, 0.005) * 0.25)
        P, dd = _pq_station(cv, 0.52, 0.40, 0.50, 0.105, 6)
        # crane arm down to the ship, holding a section
        cv.shape(lines([(P(0.08, 0.10), P(0.04, 0.26)), (P(0.04, 0.26), P(-0.06, 0.27))], 0.014), '#c8a050', bevel=0, shadow=0.2, outline=0.5)
        _pq_ship(cv, 0.14, 0.88, 0.76, 0.045)
        hx, hy = P(-0.06, 0.27)
        cv.shape(rrect(hx - 0.07, hy - 0.006, hx + 0.03, hy + 0.05, 0.01), IVORY, bevel=0.012, gloss=0.4, shadow=0.3, outline=0.6)
        cv.over(RUST, rect(hx - 0.07, hy + 0.015, hx + 0.03, hy + 0.025) * 0.9)
        return fin(cv, 'gold', 'gold')
    # ---- splash: the departure station far above the Earth
    cv.fill(vgrad('#020409', '#0a1222'))
    starfield(cv, 80, 0.85, big=2)
    earth(cv, 0.40, 2.30, 1.55, light=(-0.4, -0.9), scale=1.5)
    cv.over('#d8c8a0', band(0.7, 1.1) * 0.05)
    # the small ferry on its elliptical path, in the distance
    cv.add('#e8dcc0', arc(0.95, 0.24, 0.32, 0.09, 180, 340, 0.003) * 0.35)
    dotsm = Z()
    for a in range(180, 345, 9):
        dotsm = union(dotsm, ell(0.95 + 0.32 * math.cos(math.radians(a)), 0.24 + 0.09 * math.sin(math.radians(a)), 0.003))
    cv.add('#f2e6c8', dotsm * 0.6)
    fx, fy = 0.95 + 0.32 * math.cos(math.radians(330)), 0.24 + 0.09 * math.sin(math.radians(330))
    cv.shape(rot(rrect(fx - 0.03, fy - 0.008, fx + 0.03, fy + 0.008, 0.006), 10, fx, fy), IVORY, bevel=0.004, gloss=0.4, shadow=0, outline=0.6, ow=0.003)
    glowdot(cv, fx - 0.035, fy + 0.006, 0.004, '#ffd890', g=3)
    # the station and its tank farm
    P, dd = _pq_station(cv, 0.42, 0.34, 0.62, 0.10, 4, tanks=6)
    # two cranes (lattice booms) holding ship sections over the hull being assembled below
    _pq_ship(cv, -0.20, 1.12, 0.74, 0.042, built=0.45)
    for (bx, by, ex, ey) in ((0.20, 0.42, 0.06, 0.62), (0.62, 0.42, 0.80, 0.62)):
        boom = lines([((bx, by), (ex, ey)), ((bx + 0.015, by), (ex + 0.012, ey))], 0.005)
        web = lines([((bx + (ex - bx) * t, by + (ey - by) * t), (bx + 0.015 + (ex - bx) * (t + 0.08), by + (ey - by) * (t + 0.08))) for t in np.linspace(0, 0.9, 9)], 0.003)
        cv.shape(union(boom, web), '#c8a050', bevel=0, shadow=0.2, outline=0.5, ow=0.003)
        cv.shape(line([(ex + 0.006, ey), (ex + 0.006, ey + 0.035)], 0.003), '#6a6e76', bevel=0, shadow=0, outline=0.3, ow=0.002)
        cv.shape(rrect(ex - 0.05, ey + 0.035, ex + 0.06, ey + 0.08, 0.01), IVORY, bevel=0.01, gloss=0.4, shadow=0.3, outline=0.6, ow=0.003)
        cv.over(RUST, rect(ex - 0.05, ey + 0.05, ex + 0.06, ey + 0.058) * 0.9)
    # spacesuited fitters at work
    for (x, y) in ((0.16, 0.70), (0.33, 0.71), (0.52, 0.69)):
        cv.shape(ell(x, y, 0.007), '#f2f2f2', bevel=0.003, shadow=0, outline=0.5, ow=0.003)
        glowdot(cv, x + 0.006, y - 0.004, 0.002, '#ffe8b0', g=3)
    return fin(cv, 'gold', 'gold')


# ============================================================== 13. The L1 Sunshade
def hz_l1_sunshade():
    cv = Canvas(90113)
    rng = cv.rng
    cv.fill(vgrad('#020206', '#06060e'))
    starfield(cv, 60, 0.7, big=1)
    if ICON:
        sc, sr = (-0.16, 0.50), 0.44
        ec, er = (0.85, 0.50), 0.075
        c0, c1, ch = 0.31, 0.77, 0.075
        nfl = 700
    else:
        sc, sr = (-0.42, 0.48), 0.52
        ec, er = (1.12, 0.50), 0.055
        c0, c1, ch = 0.22, 0.92, 0.08
        nfl = 5000
    # the blazing Sun
    d = np.sqrt((XN - sc[0]) ** 2 + (YN - sc[1]) ** 2)
    cv.add('#ff9a30', np.clip(1 - (d - sr) / (sr * 1.4), 0, 1) ** 2.5 * 0.7)
    cv.add('#ffe8a0', np.clip(1 - (d - sr) / (sr * 0.5), 0, 1) ** 2 * 0.8)
    sdisc = ell(sc[0], sc[1], sr, soft=2.0)
    mu = np.sqrt(np.clip(1 - (d / sr) ** 2, 0, 1))
    gran = noise(rng, 40, 2)
    scol = C('#ffb030') * (1 - mu[..., None] ** 0.3) + C('#fffdf2') * mu[..., None] ** 0.3
    cv.over(np.clip(scol * (1.0 + 0.12 * gran[..., None]), 0, 1), sdisc)
    # the Earth, small and far
    earth(cv, ec[0], ec[1], er, light=(-0.95, -0.15), night=0.02, scale=25)
    # the long thin cloud of flyers along the Sun-Earth line
    t = rng.random(nfl)
    xs = c0 + (c1 - c0) * t
    prof = np.clip(np.sin(np.pi * t) * 1.4, 0, 1) ** 0.6
    ys = ec[1] + (rng.random(nfl) - 0.5) * 2 * ch * prof * (0.6 + 0.4 * rng.random(nfl))
    b = ((0.15 + 0.85 * rng.random(nfl) ** 4) if WIDE else (0.06 + 0.7 * rng.random(nfl) ** 5)) * prof
    haze = np.clip(1 - np.abs(YN - ec[1]) / ch, 0, 1) * np.clip(np.sin(np.pi * np.clip((XN - c0) / (c1 - c0), 0, 1)), 0, 1)
    cv.add('#c8d4e8', blur(haze, mw(0.02, 0.01)) * (0.16 if WIDE else 0.12))
    dots(cv, xs, ys, b, '#eef4ff', mw(1.6, 0.9))
    for _ in range(9 if ICON else 22):
        i = int(rng.integers(0, nfl))
        spark(cv, xs[i], ys[i], mw(0.03, 0.014), '#ffffff', 0.7)
    # a faint shimmer of light scattered towards the Earth
    cv.add('#fff4d0', np.clip(1 - np.abs(YN - ec[1]) / (ch * 0.7), 0, 1) * band(ec[1] - ch, ec[1] + ch) *
           np.clip((XN - c1) / (ec[0] - c1), 0, 1) * (XN < ec[0]) * 0.05)
    if WIDE:
        # the launch station near the Earth sends out a fine stream of new flyers
        lx, ly = 1.03, 0.66
        rail = line([(lx, ly), (lx - 0.12, ly - 0.05)], 0.008)
        cv.shape(rail, '#9aa0a8', bevel=0.003, gloss=0.4, shadow=0, outline=0.5, ow=0.003)
        sphere_shade(cv, lx + 0.015, ly + 0.01, 0.022, '#d8dce2', amb=0.15)
        cv.shape(rect(lx + 0.01, ly + 0.03, lx + 0.07, ly + 0.05), '#2a4fb3', bevel=0.003, gloss=0.5, shadow=0, outline=0.5, ow=0.003)
        k_ = np.arange(1, 60)
        sx_ = lx - 0.12 - k_ * 0.0035 * 1.0
        sy_ = ly - 0.05 - k_ * 0.0018 + np.sin(k_ * 0.7) * 0.001
        dots(cv, sx_, sy_, np.linspace(0.9, 0.2, len(k_)), '#eef4ff', 0.9)
        # a few flyers close to us: thin clear discs with a glint
        for (x, y, r, a) in ((0.42, 0.18, 0.035, 20), (0.70, 0.86, 0.045, -30), (0.98, 0.20, 0.025, 50)):
            fm = rot(ell(x, y, r, r * 0.35), a, x, y)
            cv.add('#cfe0ff', fm * 0.10)
            cv.add('#e8f2ff', rot(ring(x, y, r, r * 0.35, 0.0025), a, x, y) * 0.55)
            spark(cv, x - r * 0.3, y - r * 0.1, 0.02, '#ffffff', 0.8)
    return fin(cv, 'gold', 'gold')


# ============================================================== 14. The Great Orbital Exposition
FLAGC = ['#d8342c', '#f2c230', '#2f7fd0', '#3fae5a', '#e87a20', '#9a4ad0', '#e05a9a', '#2ab0b0']


def _expo_hall(cv, x0, x1, base, wall_top, vault_h, tx0, tx1, t_top):
    """Side view of the glass hall: a long nave with a barrel vault and a taller arched transept."""
    ow = mw(0.009, 0.004)
    nave = union(rect(x0, wall_top, x1, base), ell((x0 + x1) / 2, wall_top, (x1 - x0) / 2, vault_h) * band(-1, wall_top + 0.001))
    tc = (tx0 + tx1) / 2
    trans = union(rect(tx0, wall_top - 0.02, tx1, base), ell(tc, wall_top - 0.02, (tx1 - tx0) / 2, wall_top - 0.02 - t_top) * band(-1, wall_top - 0.019))
    hall = union(nave, trans)
    cv.glow(hall, '#ffe6b0', mw(0.05, 0.04), 0.35)
    glass = vgrad('#f2fbff', '#a8d4e8', t_top, base)
    cv.shape(hall, glass, bevel=mw(0.01, 0.005), gloss=0.3, shadow=0.35, outline=0.6, ow=ow)
    # warm interior glow through the glass
    cv.add('#ffcf7a', hall * vgrad('#000000', '#ffffff', t_top, base)[..., 0] * 0.35)
    # brass ribs and mullions
    mul = []
    step = mw(0.035, 0.02)
    xx = x0
    while xx <= x1 + 1e-6:
        mul.append(((xx, base), (xx, wall_top - 0.15)))
        xx += step
    for k_ in range(1, 4):
        yy = wall_top + (base - wall_top) * k_ / 4
        mul.append(((x0, yy), (x1, yy)))
    grid = lines(mul, mw(0.006, 0.0022)) * hall
    ribs = Z()
    for k_ in range(1, 4):
        ribs = union(ribs, arc((x0 + x1) / 2, wall_top, (x1 - x0) / 2, vault_h * k_ / 3.2, 180, 360, mw(0.006, 0.0022)))
        ribs = union(ribs, arc(tc, wall_top - 0.02, (tx1 - tx0) / 2 * k_ / 3, (wall_top - 0.02 - t_top) * k_ / 3, 180, 360, mw(0.007, 0.0026)))
    for a in range(200, 345, 20):
        ribs = union(ribs, line([(tc, wall_top - 0.02), (tc + (tx1 - tx0) / 2 * math.cos(math.radians(a)),
                                                           wall_top - 0.02 + (wall_top - 0.02 - t_top) * math.sin(math.radians(a)))], mw(0.006, 0.0022)))
    cv.over('#b08a3a', np.clip(grid + ribs * hall, 0, 1) * 0.85)
    # brass plinth
    cv.shape(rect(x0 - 0.01, base, x1 + 0.01, base + mw(0.04, 0.025)), agrad('#f2d07a', '#7a5418', 60), bevel=mw(0.01, 0.005), gloss=0.5,
             shadow=0.35, outline=0.6, ow=ow)
    # glitter
    rng = cv.rng
    for _ in range(6 if ICON else 18):
        x = x0 + (x1 - x0) * rng.random()
        y = t_top + (base - t_top) * rng.random()
        if hall[min(H - 1, int(y * (U - 1))), min(W - 1, max(0, int(X0 + x * (U - 1))))] > 0.5:
            spark(cv, x, y, mw(0.035, 0.018), '#ffffff', 0.8)
    # flags along the ridge and atop the transept
    fl = [(tc, t_top)] + [(x0 + (x1 - x0) * f, wall_top - vault_h * math.sqrt(max(0.0, 1 - ((x0 + (x1 - x0) * f - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2)))
                          for f in (0.10, 0.26, 0.74, 0.90)]
    for i, (fx, fy) in enumerate(fl):
        hgt = mw(0.10, 0.07) if i == 0 else mw(0.07, 0.05)
        cv.shape(line([(fx, fy), (fx, fy - hgt)], mw(0.008, 0.003)), '#c8a050', bevel=0, shadow=0, outline=0.4, ow=mw(0.005, 0.003))
        fw = mw(0.07, 0.045)
        cv.shape(poly([(fx, fy - hgt), (fx + fw, fy - hgt + fw * 0.2), (fx + fw * 0.85, fy - hgt + fw * 0.45), (fx, fy - hgt + fw * 0.6)]),
                 FLAGC[i % len(FLAGC)], bevel=0.003, gloss=0.3, shadow=0.2, outline=0.5, ow=mw(0.006, 0.003))
    return hall


def hz_great_orbital_exposition():
    cv = Canvas(90114)
    rng = cv.rng
    if ICON:
        cv.fill(vgrad('#0a0620', '#1a1240'))
        starfield(cv, 60, 0.8, big=2)
        mini_cyl(cv, 0.80, 0.16, 0.20, 0.06, 18, col='#d8d4e8')
        _expo_hall(cv, 0.09, 0.91, 0.72, 0.52, 0.10, 0.36, 0.64, 0.28)
        # visitors' ferries docking at the ends
        for (x, y) in ((0.05, 0.62), (0.95, 0.66)):
            glowdot(cv, x, y, 0.012, '#ffe0a0', g=3)
        return fin(cv, 'gold', 'gold')
    # ---- splash: inside the nave
    VX, VY, f = 0.5, 0.50, 0.42
    cv.fill(vgrad('#040418', '#0a0a26'))
    starfield(cv, 90, 0.85, big=2)
    # the Earth seen through the glass vault
    earth(cv, 1.02, -0.12, 0.42, light=(-0.5, 0.6), scale=4)
    # vault arches receding to the far end
    zs = [1.0, 1.35, 1.8, 2.4, 3.2, 4.3, 5.8, 7.8]

    def S(Xw, Yw, z):
        return VX + Xw * f / z, VY + Yw * f / z
    # glass tint over the whole vault area (between the nearest arch outline)
    hw, wall_t, floor_y, vr = 1.3, -0.1, 0.9, 1.3
    vault_near = union(ell(VX, VY + wall_t * f / zs[0], hw * f / zs[0], vr * f / zs[0]) * band(-1, VY + wall_t * f / zs[0]),
                       rect(VX - hw * f / zs[0], VY + wall_t * f / zs[0], VX + hw * f / zs[0], VY + floor_y * f / zs[0]))
    cv.add('#bfe6ff', np.clip(1 - vault_near * 0.0, 0, 1) * 0.06)
    # longitudinal mullions converging on the far end
    lng = []
    for k_ in range(-6, 7):
        a = math.pi * (k_ + 6) / 12
        Xw, Yw = -hw * math.cos(a), wall_t - vr * math.sin(a)
        lng.append((S(Xw, Yw, zs[0] * 0.55), S(Xw, Yw, zs[-1])))
    for Yw in (wall_t + 0.3, wall_t + 0.65):
        for Xw in (-hw, hw):
            lng.append((S(Xw, Yw, zs[0] * 0.55), S(Xw, Yw, zs[-1])))
    cv.over('#b08a3a', lines(lng, 0.003) * 0.6)
    # far end wall glowing
    fz = zs[-1]
    fe = union(ell(VX, VY + wall_t * f / fz, hw * f / fz, vr * f / fz) * band(-1, VY + wall_t * f / fz),
               rect(VX - hw * f / fz, VY + wall_t * f / fz, VX + hw * f / fz, VY + floor_y * f / fz))
    cv.over('#ffe6b0', fe * 0.55)
    cv.glow(fe, '#ffd890', 0.06, 0.5)
    # arches, far to near
    for z in zs[::-1]:
        w_ = max(0.002, 0.016 / z)
        archm = union(arc(VX, VY + wall_t * f / z, hw * f / z, vr * f / z, 180, 360, w_),
                      lines([(S(-hw, wall_t, z), S(-hw, floor_y, z)), (S(hw, wall_t, z), S(hw, floor_y, z))], w_))
        cv.shape(archm, agrad('#f6d77a', '#8a5a1c', 50), bevel=w_ * 0.4, gloss=0.5, shadow=0, outline=0.45, ow=0.003)
    # the walkway floor
    fl = poly([S(-0.9, floor_y, 0.6), S(0.9, floor_y, 0.6), S(0.9, floor_y, fz), S(-0.9, floor_y, fz)])
    cv.shape(fl, vgrad('#6a4a2a', '#c89a5a', VY, 1.0), bevel=0, gloss=0, shadow=0, outline=0.4, grad=0)
    planks = lines([(S(xw, floor_y, 0.6), S(xw, floor_y, fz)) for xw in np.linspace(-0.9, 0.9, 10)], 0.002)
    cv.mul(planks * fl, 0.3)
    # exhibits along both sides
    for (xw, z, kind) in ((-1.0, 1.5, 'crystal'), (1.0, 1.6, 'ship'), (-1.0, 2.6, 'tree'), (1.0, 2.8, 'gear'), (-1.0, 4.0, 'ship'),
                          (1.0, 4.2, 'crystal')):
        bx, by = S(xw, floor_y, z)
        sc_ = 0.5 / z
        cv.shape(rect(bx - sc_ * 0.22, by - sc_ * 0.10, bx + sc_ * 0.22, by), '#5a3a22', bevel=0.003, shadow=0.3, outline=0.5, ow=0.003)
        if kind == 'crystal':
            K.crystal(cv, bx, by - sc_ * 0.10, sc_ * 0.5, '#8ff0ff', n=4)
        elif kind == 'tree':
            K.tree(cv, bx, by - sc_ * 0.10, sc_ * 0.7, leaf='#4fae4a')
        elif kind == 'gear':
            cv.shape(K.gear(bx, by - sc_ * 0.38, sc_ * 0.27), '#c8a050', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.5, ow=0.003)
        else:
            X.freighter(cv, bx, by - sc_ * 0.32, sc_ * 0.6, ang=-12)
    # flags hanging from the arches
    for i, z in enumerate(zs[1:4]):
        for sg in (-1, 1):
            a = math.radians(225 if sg < 0 else 315)
            Xw, Yw = hw * 0.85 * math.cos(a), wall_t + vr * 0.85 * math.sin(a)
            fx, fy = S(Xw, Yw, z)
            fw, fh = 0.12 / z, 0.30 / z
            col = FLAGC[(2 * i + (sg > 0)) % len(FLAGC)]
            fm = poly([(fx - fw / 2, fy), (fx + fw / 2, fy), (fx + fw / 2, fy + fh), (fx, fy + fh * 0.8), (fx - fw / 2, fy + fh)])
            cv.shape(fm, col, bevel=max(0.002, fw * 0.1), gloss=0.2, shadow=0.2, outline=0.5, ow=0.003)
            cv.over('#ffffff', ell(fx, fy + fh * 0.4, fw * 0.18) * fm * 0.7)
    # the crowd drifting along the nave in bright clothes
    SK = ['#c89a74', '#8a5a3a', '#e8c0a0', '#5a3a26', '#d8a882']
    people = []
    for i in range(10):
        z = 1.6 + rng.random() * 1.6
        xw = (0.35 + 0.55 * rng.random()) * (1 if i % 2 else -1)
        yw = floor_y - 0.35 - rng.random() * 1.0
        people.append((z, xw, yw))
    people.sort(key=lambda q: -q[0])
    for i, (z, xw, yw) in enumerate(people):
        x, y = S(xw, yw, z)
        drifter(cv, x, y, 0.30 / z, (rng.random() - 0.5) * 60, FLAGC[i % len(FLAGC)], SK[i % 5], '#2a1e16', d=1 if rng.random() > 0.5 else -1,
                arm=100 + 60 * rng.random(), arm2=20 + 60 * rng.random(), stride=0.3, sh=0.05)
    # the nearest arch frames the picture, and sparkle on the glass
    for _ in range(14):
        spark(cv, randx(rng), rng.random() * 0.45, 0.02, '#ffffff', 0.6)
    return fin(cv, 'gold', 'gold')


# ============================================================== 15. The Conjunction Relays
def _relay(cv, x, y, s, ang):
    ow = mw(0.008, 0.004)
    P = rotf(x, y, ang)
    pn = polys([[P(-0.95 * s, -0.12 * s), P(-0.35 * s, -0.12 * s), P(-0.35 * s, 0.12 * s), P(-0.95 * s, 0.12 * s)],
                [P(0.35 * s, -0.12 * s), P(0.95 * s, -0.12 * s), P(0.95 * s, 0.12 * s), P(0.35 * s, 0.12 * s)]])
    cv.shape(pn, '#2a4fb3', bevel=0.003, gloss=0.5, shadow=0, outline=0.6, ow=ow)
    cv.shape(rot(rrect(x - 0.22 * s, y - 0.18 * s, x + 0.22 * s, y + 0.18 * s, 0.04 * s), ang, x, y), '#d8b050', bevel=0.08 * s, gloss=0.6,
             shadow=0, outline=0.6, ow=ow)
    dx_, dy_ = P(0, -0.45 * s)
    face = rot(ell(dx_, dy_, 0.42 * s, 0.22 * s), ang, dx_, dy_)
    cv.shape(face, rgrad(dx_ - 0.1 * s, dy_ - 0.05 * s, 0.5 * s, '#ffffff', '#9aa2ac'), bevel=0.06 * s, gloss=0.5, shadow=0, outline=0.6, ow=ow)
    cv.shape(ell(*P(0, -0.62 * s), 0.05 * s), '#e8eaee', bevel=0.02 * s, shadow=0, outline=0.5, ow=ow)


def hz_conjunction_relays():
    cv = Canvas(90115)
    rng = cv.rng
    cv.fill(vgrad('#010208', '#040814'))
    starfield(cv, 70, 0.7, big=1)
    if ICON:
        sc, sr = (0.52, 0.54), 0.085
        erx, ery, mrx, mry = 0.36, 0.16, None, None
        ea = 172
        rs = 0.075
    else:
        sc, sr = (0.50, 0.52), 0.055
        erx, ery, mrx, mry = 0.40, 0.16, 0.64, 0.25
        ea = 176
        rs = 0.05

    def O(rx, ry, a):
        return sc[0] + rx * math.cos(math.radians(a)), sc[1] + ry * math.sin(math.radians(a))
    # the orbits, drawn like a diagram
    cv.add('#5a8ad0', ring(sc[0], sc[1], erx, ery, mw(0.007, 0.0025)) * 0.45)
    if mrx:
        cv.add('#d07a5a', ring(sc[0], sc[1], mrx, mry, 0.0025) * 0.35)
    # the Sun and its glare / plasma that garbles the direct line
    d = np.sqrt((XN - sc[0]) ** 2 + (YN - sc[1]) ** 2)
    cv.add('#ff9a30', np.clip(1 - d / (sr * 4.5), 0, 1) ** 2 * 0.6)
    cv.add('#fff0c0', np.clip(1 - d / (sr * 2.0), 0, 1) ** 2 * 0.8)
    K.rays(cv, sc[0], sc[1], '#fff2c0', n=14, strength=0.18, length=sr * 4)
    cv.over('#fffbea', ell(sc[0], sc[1], sr, soft=2.0))
    ex, ey = O(erx, ery, ea)
    if mrx:
        mx, my = O(mrx, mry, ea + 180 + 6)
    else:
        mx, my = O(erx * 1.12, ery * 1.12, ea + 180 + 8)
    # the broken direct line (red, fading in the glare)
    dl = Z()
    for k_ in range(30):
        t = k_ / 30.0
        x, y = ex + (mx - ex) * t, ey + (my - ey) * t
        dl = union(dl, ell(x, y, mw(0.006, 0.003)))
    cv.add('#d05040', dl * np.clip((d - sr * 3.0) / (sr * 3), 0, 1) * 0.6)
    # relays at the points that lead and trail the Earth by 60 degrees
    r1 = O(erx, ery, ea + 60)
    r2 = O(erx, ery, ea - 60)
    # the golden signal path: Earth -> leading relay -> around the Sun -> Mars
    p1 = bez((ex, ey), ((ex + r1[0]) / 2 - 0.02, (ey + r1[1]) / 2 - 0.04), r1, n=10)
    top = sc[1] - (ery + (mry or ery * 1.4)) * 1.0 - 0.04
    p2 = bez(r1, (sc[0] + 0.05, top), (mx, my), n=26)
    pts = p1 + p2[1:]
    gold = ells([(x, y, mw(0.011, 0.005), mw(0.011, 0.005)) for (x, y) in pts[::1]])
    cv.glow(gold, '#ffc040', mw(0.02, 0.01), 0.7)
    cv.add('#ffe08a', gold)
    if WIDE:
        # the second path via the trailing relay, fainter
        p3 = bez((ex, ey), ((ex + r2[0]) / 2 - 0.02, (ey + r2[1]) / 2 + 0.04), r2, n=10)
        p4 = bez(r2, (sc[0] + 0.05, sc[1] + 0.40), (mx, my), n=26)
        g2 = ells([(x, y, 0.0035, 0.0035) for (x, y) in p3 + p4[1:]])
        cv.add('#ffd070', g2 * 0.5)
    # Earth and Mars
    earth(cv, ex, ey, mw(0.055, 0.035), light=(0.9, -0.3), night=0.03, scale=30)
    orb(cv, mx, my, mw(0.04, 0.026), '#c8643a', light=(-0.9, 0.0, 0.3), amb=0.05, gamma=0.8, atmo='#ff9a6a', atmo_s=0.5)
    _relay(cv, r1[0], r1[1], rs, -10)
    _relay(cv, r2[0], r2[1], rs, 10)
    return fin(cv, 'gold', 'gold')


# ============================================================== 16. The Deep-Time Beacon
def _beacon(cv, cx, cy, r, n_lat, tilt=22, plaque=True):
    rng = cv.rng
    t = math.radians(tilt)
    LT = (-0.6, -0.65, 0.55)
    col = rgrad(cx - r * 0.35, cy - r * 0.4, r * 1.7, '#ffe9a0', '#8a5a18')
    sphere_shade(cv, cx, cy, r, col, light=LT, amb=0.25, spec=0.6, ol=0.6)
    disc = ell(cx, cy, r)
    # per-pixel latitude / longitude for the plaque patch
    Xs = (XN - cx) / r
    Yv = -(YN - cy) / r
    Zs = np.sqrt(np.clip(1 - Xs * Xs - Yv * Yv, 0, 1))
    yy = Yv * math.cos(t) + Zs * math.sin(t)
    zz = -Yv * math.sin(t) + Zs * math.cos(t)
    lat = np.degrees(np.arcsin(np.clip(yy, -1, 1)))
    lon = np.degrees(np.arctan2(zz, Xs))
    PL = (lat > -20) & (lat < 14) & (lon > 104) & (lon < 160)
    pm = blur(PL.astype(np.float32), 0.002) * disc if plaque else Z()

    def fwd(la, lo):
        la, lo = math.radians(la), math.radians(lo)
        x, y, z = math.cos(la) * math.cos(lo), math.sin(la), math.cos(la) * math.sin(lo)
        yv = y * math.cos(t) - z * math.sin(t)
        zv = y * math.sin(t) + z * math.cos(t)
        return cx + r * x, cy - r * yv, zv
    # reflectors in latitude rows
    es, es2, gl = [], [], []
    for i in range(n_lat):
        la = -84 + 168 * (i + 0.5) / n_lat
        nlo = max(1, int(round(2 * n_lat * math.cos(math.radians(la)))))
        for j in range(nlo):
            lo = 360.0 * (j + 0.5 * (i % 2)) / nlo
            x, y, z = fwd(la, lo)
            if z < 0.08:
                continue
            if plaque and -20 < la < 14 and 104 < (lo % 360) < 160:
                continue
            rr = r * 0.62 / n_lat * (0.35 + 0.65 * z)
            es.append((x, y, rr, rr))
            es2.append((x - rr * 0.15, y - rr * 0.15, rr * 0.6, rr * 0.6))
            if rng.random() < 0.18:
                gl.append((x - rr * 0.3, y - rr * 0.3))
    if es:
        dm = ells(es) * disc
        cv.mul(dm, 0.45)
        cv.over('#dfe6ee', ells(es2) * disc * 0.85)
        cv.add('#ffffff', np.clip(ells(es2) - shift(ells(es2), r * 0.01, r * 0.01), 0, 1) * disc * 0.5)
    if plaque:
        cv.over('#d8dce2', pm * 0.95)
        cv.mul(np.clip(pm - shift(pm, -r * 0.02, -r * 0.02), 0, 1), 0.5)
        cv.add('#ffffff', np.clip(pm - shift(pm, r * 0.02, r * 0.02), 0, 1) * 0.4)
        # three arrangements of the continents joined by arrows
        cs = [fwd(-3, 150), fwd(-3, 132), fwd(-3, 114)]
        bl = []
        for k_, (x, y, z) in enumerate(cs):
            s_ = r * 0.075 * (0.5 + 0.5 * z)
            if k_ == 0:
                bl += [(x, y, s_ * 0.9, s_ * 0.8)]
            elif k_ == 1:
                bl += [(x - s_ * 0.5, y - s_ * 0.2, s_ * 0.5, s_ * 0.6), (x + s_ * 0.5, y + s_ * 0.2, s_ * 0.45, s_ * 0.5)]
            else:
                bl += [(x - s_ * 0.7, y - s_ * 0.3, s_ * 0.4, s_ * 0.45), (x + s_ * 0.2, y + s_ * 0.3, s_ * 0.35, s_ * 0.5),
                       (x + s_ * 0.8, y - s_ * 0.2, s_ * 0.3, s_ * 0.3)]
        cv.over('#3a6a9a', ells(bl) * pm * 0.9)
        arr = []
        for (a, b) in ((cs[0], cs[1]), (cs[1], cs[2])):
            x0_, y0_ = a[0] + (b[0] - a[0]) * 0.35, a[1] + (b[1] - a[1]) * 0.35 + r * 0.12
            x1_, y1_ = a[0] + (b[0] - a[0]) * 0.65, a[1] + (b[1] - a[1]) * 0.65 + r * 0.12
            arr.append(((x0_, y0_), (x1_, y1_)))
            arr.append(((x1_ - r * 0.02, y1_ - r * 0.015), (x1_, y1_), (x1_ - r * 0.02, y1_ + r * 0.015)))
        cv.over('#4a4e56', lines(arr, mw(0.006, max(0.0015, r * 0.008))) * pm * 0.9)
    for (x, y) in gl[:14 if ICON else 40]:
        spark(cv, x, y, r * (0.10 if ICON else 0.05), '#ffffff', 0.8)
    return disc


def hz_deep_time_beacon():
    cv = Canvas(90116)
    rng = cv.rng
    cv.fill(vgrad('#01030a', '#06102a'))
    starfield(cv, 70, 0.8, big=2)
    if ICON:
        earth(cv, 0.98, 1.10, 0.48, light=(-0.6, -0.7), scale=3)
        _beacon(cv, 0.53, 0.50, 0.33, 9)
    else:
        earth(cv, 0.98, 0.66, 0.30, light=(-0.65, -0.6), scale=4)
        # the tug backing away after the release, with its thrusters firing towards the beacon
        tx, ty = 0.86, 0.17
        for k_ in range(3):
            pf = ell(tx - 0.07 - k_ * 0.03, ty + 0.03 + k_ * 0.015, 0.012 + k_ * 0.008, soft=6)
            cv.add('#e8f0ff', pf * (0.5 - k_ * 0.12))
        _tug(cv, tx, ty, 0.12, 20)
        cv.shape(lines([((tx - 0.05, ty + 0.03), (tx - 0.10, ty + 0.06)), ((tx - 0.05, ty + 0.05), (tx - 0.09, ty + 0.09))], 0.006), '#9aa0a8',
                 bevel=0, shadow=0, outline=0.5, ow=0.003)
        _beacon(cv, 0.38, 0.47, 0.30, 16)
    return fin(cv, 'gold', 'gold')


# ============================================================== registry (sheet order: neighbours differ)
ICONS = {
    'hz_von_brauns_wheel': hz_von_brauns_wheel,
    'hz_mass_driver_tug': hz_mass_driver_tug,
    'hz_aragoscope': hz_aragoscope,
    'hz_habitat_prize': hz_habitat_prize,
    'hz_kondratyuk_station': hz_kondratyuk_station,
    'hz_rescue_accord': hz_rescue_accord,
    'hz_glasers_powersat': hz_glasers_powersat,
    'hz_fallen_astronaut_memorial': hz_fallen_astronaut_memorial,
    'hz_fusion_proving_ground': hz_fusion_proving_ground,
    'hz_habitat_compact': hz_habitat_compact,
    'hz_oberths_mirror': hz_oberths_mirror,
    'hz_pirquet_station': hz_pirquet_station,
    'hz_l1_sunshade': hz_l1_sunshade,
    'hz_great_orbital_exposition': hz_great_orbital_exposition,
    'hz_conjunction_relays': hz_conjunction_relays,
    'hz_deep_time_beacon': hz_deep_time_beacon,
}
SPLASH = dict(ICONS)


def make_sheets(mode, keys, tag=None):
    """Contact sheets: 8 icons (3x nearest + true 64 px + 32 px) or 8 splashes per sheet."""
    out = os.path.join(HERE, 'out')
    base = 'r9_wonders_x_%s' % mode + ('_' + tag if tag else '')
    paths = []
    from PIL import ImageDraw
    per, cols, cw, ch = (8, 3, 368, 262) if mode == 'splash' else (8, 4, 200, 280)
    for si in range(0, len(keys), per):
        chunk = keys[si:si + per]
        rows = (len(chunk) + cols - 1) // cols
        sh = Image.new('RGB', (cols * cw + 8, rows * ch + 8), (44, 44, 48))
        d = ImageDraw.Draw(sh)
        for i, k in enumerate(chunk):
            x, y = 8 + (i % cols) * cw, 8 + (i // cols) * ch
            if mode == 'splash':
                im = Image.open(os.path.join(out, 'splash', k + '.png')).convert('RGB')
                sh.paste(im.resize((360, 240), Image.LANCZOS), (x, y))
                d.text((x, y + 244), k[:52], fill=(215, 215, 215))
            else:
                im = Image.open(os.path.join(out, 'png', k + '.png')).convert('RGB')
                sh.paste(im.resize((192, 192), Image.NEAREST), (x, y))
                sh.paste(im, (x, y + 196))
                sh.paste(im.resize((32, 32), Image.LANCZOS), (x + 72, y + 196))
                d.text((x, y + 264), k[:30], fill=(215, 215, 215))
        p = os.path.join(out, '%s_%d.png' % (base, si // per + 1))
        sh.save(p)
        paths.append(p)
    return paths


if __name__ == '__main__':
    from multiprocessing import Pool
    import sheet as _sheet
    args = sys.argv[1:]
    only_sheet = '--sheet' in args
    args = [a for a in args if a != '--sheet']
    keys = [k for k in args if k in ICONS] or ([] if args else list(ICONS))
    errs = []
    if not only_sheet and keys:
        with Pool(min(2, len(keys))) as p:
            res = p.map(_sheet._work, [('icons_r9_wonders_x', k, os.path.join(HERE, 'out')) for k in keys], chunksize=1)
        errs = [(k, e) for k, e in res if e]
        for k, e in errs:
            print('ERROR in', k, '\n', e)
        keys = [k for k, e in res if not e]
    for pth in make_sheets(MODE, keys, os.environ.get('SHEET_TAG') or None):
        print(pth)
    print('mode %s: ok %d, errors %d' % (MODE, len(keys), len(errs)))
    print('R9_WONDERS_X_DONE')
