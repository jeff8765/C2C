"""Horizons round 8 "Crescendo" - painter destiny_b: two of the five destinies.

Batch DG "the Garden": living worlds - the magnetic shield of Mars, ice and nitrogen brought from the outer system
and from Venus, the greening of Mars, the healing of the Earth (rivers, steppe, brownfields), the Garden of Worlds.
Batch DC "the Concord": the peace of the Solar System - the General Assembly of Sol, the envoys, the First Speaker,
the Charter, Open Skies, the treaties, the Concord of Sol.

One scene function per id. Ids with a splash row are rendered in two modes and may compose each mode on its own
(`if ICON:`). Finishes: technologies are emblems `fin(cv, 'azure')`; ordinary buildings by body ('steel' for the
Earth, Luna and habitats, 'copper' for Mars, Venus and the Jovian / Titan cities); World Wonders, finales and
projects `fin(cv, 'gold', 'gold')`; built stations (National Wonders) `fin(cv, 'silver', 'silver')`; granted
markers `fin(cv, 'silver')` without a badge; the event-only reward buildings 'steel'; event pictures `fin(cv)`.
No text, letters or digits anywhere; no present-day flags or emblems; no likeness of a real person.

Render from HZ/art (at most two processes):
    PAINT_MODE=icon   python icons_r8_destiny_b.py [ids] [--tag=x]
    PAINT_MODE=splash python icons_r8_destiny_b.py [ids] [--tag=x]
    PAINT_MODE=event  python icons_r8_destiny_b.py [ids] [--tag=x]
    ... --sheets      rebuild the contact sheets only
Sheets: out/r8_destiny_b_<mode>_<n>.png (15 icons, 9 splashes or 8 event pictures per sheet).
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw
from paint import *
import paint as _P
import kit as K
import kit_extra as X
import kit_scenery as KS
import kit_people as KP
import kit_animals as KA

HERE = os.path.dirname(os.path.abspath(__file__))
ICON = (MODE == 'icon')
EVT = (MODE == 'event')
ICONS = {}
SPLASH = []
EVENTS = []
BATCH = {}


def reg(kind='icon', batch='DG'):
    def deco(f):
        ICONS[f.__name__] = f
        BATCH[f.__name__] = batch
        if kind == 'splash':
            SPLASH.append(f.__name__)
        elif kind == 'event':
            EVENTS.append(f.__name__)
        return f
    return deco


def mw(icon, other, event=None):
    """Mode-dependent value: icons need thicker lines and fewer, bigger things."""
    if ICON:
        return icon
    if EVT and event is not None:
        return event
    return other


# ============================================================== batch masks and small helpers
def rects(rs, soft=0.6):
    im, d = _P._new()
    for (x0, y0, x1, y1) in rs:
        d.rectangle([_P._px(x0), y0 * U, _P._px(x1), y1 * U], fill=255)
    return _P._arr(im, soft)


def lines(ls, w, soft=0.6):
    im, d = _P._new()
    ww = max(1, int(round(w * U)))
    for seg in ls:
        d.line(_P._p(list(seg)), fill=255, width=ww, joint='curve')
    return _P._arr(im, soft)


def ells(es, soft=0.6):
    im, d = _P._new()
    for (cx, cy, rx, ry) in es:
        d.ellipse([_P._px(cx - rx), (cy - ry) * U, _P._px(cx + rx), (cy + ry) * U], fill=255)
    return _P._arr(im, soft)


def polys(ps, soft=0.6):
    im, d = _P._new()
    for pts in ps:
        d.polygon(_P._p(pts), fill=255)
    return _P._arr(im, soft)


def glowdot(cv, x, y, r, col, g=3.0, strength=0.9):
    cv.glow(ell(x, y, r), col, r * g, strength)
    cv.add(lighten(col, 0.6), ell(x, y, r, soft=1.0))


def bez(p0, p1, p2, n=24):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in np.linspace(0, 1, n + 1)]


def blade(path, w0, w1=0.0, soft=0.6):
    """Tapering ribbon polygon along a polyline (leaves, stems, plumes). Width goes w0 -> w1."""
    n = len(path)
    left, right = [], []
    for i, (x, y) in enumerate(path):
        a = path[max(0, i - 1)]
        b = path[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        w = (w0 + (w1 - w0) * i / (n - 1)) / 2
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    return poly(left + right[::-1], soft)


def rotf(cx, cy, ang):
    """Local (u, v) -> screen point, the local frame rotated by ang degrees counter-clockwise about (cx, cy)."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return lambda u, v: (cx + u * ca + v * sa, cy - u * sa + v * ca)


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def rim_light(cv, m, col='#ffffff', dx=0.004, dy=0.005, k=0.4):
    cv.add(col, np.clip(m - shift(m, dx, dy), 0, 1) * k)


# ============================================================== colour layers (fast many-shape drawing)
def layer():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def P2(x, y):
    return (_P.X0 + x * U, y * U)


def c255(c, a=255):
    c = C(c)
    return (int(c[0] * 255 + 0.5), int(c[1] * 255 + 0.5), int(c[2] * 255 + 0.5), a)


def layer_over(cv, im, soft=0.6, ol=0.0, rim=0.0, sh=0.0, sh_off=(0.006, 0.01), haze=None):
    """Composite a colour layer drawn with PIL: premultiplied soft edges, optional outline, shadow, rim light,
    haze = (colour, amount) to push distant layers into the air."""
    arr = np.asarray(im, np.float32) / 255.0
    a0 = arr[..., 3]
    s = soft * U / 384.0
    a = ndi.gaussian_filter(a0, s) if soft else a0
    rgb = arr[..., :3] * a0[..., None]
    if soft:
        rgb = np.stack([ndi.gaussian_filter(rgb[..., i], s) for i in range(3)], -1)
    rgb = rgb / np.maximum(a, 1e-4)[..., None]
    if haze is not None:
        rgb = rgb * (1 - haze[1]) + C(haze[0]) * haze[1]
    if sh:
        cv.mul(blur(shift(a, sh_off[0], sh_off[1]), 0.008), sh)
    if ol:
        cv.over((0.03, 0.03, 0.05), np.clip(blur(a, 0.0025) * 2.4, 0, 1) * ol)
    cv.over(np.clip(rgb, 0, 1), a)
    if rim:
        cv.add('#ffffff', np.clip(a - shift(a, 0.003, 0.004), 0, 1) * rim)
    return a


# ============================================================== space
def starfield(cv, n=200, bright=1.0, mask=None, big=3, size=None):
    rng = cv.rng
    N = int(n * (XMAX - XMIN))
    s = size or {'icon': 1.7, 'event': 1.1, 'splash': 1.0}.get(MODE, 1.0)
    acc = np.zeros((H, W, 3), np.float32)
    for tint, frac in (('#fff4e6', 0.55), ('#d6e2ff', 0.30), ('#ffd2a8', 0.15)):
        k = max(1, int(N * frac))
        xs = XMIN + (XMAX - XMIN) * rng.random(k)
        ys = rng.random(k)
        b = (0.10 + 0.90 * rng.random(k) ** 3) * bright
        img = np.zeros((H, W), np.float32)
        pxs = np.clip((X0 + xs * (U - 1)).astype(int), 0, W - 1)
        pys = np.clip((ys * (U - 1)).astype(int), 0, H - 1)
        np.add.at(img, (pys, pxs), b.astype(np.float32))
        img = ndi.gaussian_filter(img, s) * (2 * math.pi * s * s)
        acc += img[..., None] * C(tint)
    if mask is not None:
        acc *= mask[..., None]
    cv.img = 1 - (1 - cv.img) * (1 - np.clip(acc, 0, 1))
    r = {'icon': 0.007, 'event': 0.0035, 'splash': 0.0026}.get(MODE, 0.003)
    for _ in range(big):
        x, y = randx(rng), rng.random()
        if mask is not None and mask[min(H - 1, int(y * (U - 1))), min(W - 1, max(0, int(X0 + x * (U - 1))))] < 0.5:
            continue
        cv.glow(ell(x, y, r), '#cfdcff', r * 2.5, 0.5)
        cv.add('#ffffff', ell(x, y, r, soft=1.0) * 0.85)


def sunstar(cv, x, y, r, col='#fff6e0', glow='#ffd890', spikes=4, slen=None, sw=None, halo=6.0, strength=1.0, rot0=0.0):
    d = np.sqrt((XN - x) ** 2 + (YN - y) ** 2)
    cv.add(glow, np.clip(1 - d / (r * halo * 2.5), 0, 1) ** 3 * 0.6 * strength)
    cv.add(col, np.clip(1 - d / (r * halo), 0, 1) ** 2.2 * strength)
    if spikes:
        L = slen or r * 14
        w = sw or max(r * 0.35, 1.3 / U)
        sp = Z()
        for i in range(spikes):
            a = math.radians(rot0 + 180.0 * i / spikes)
            ca, sa = math.cos(a), math.sin(a)
            sp = union(sp, line([(x - ca * L, y - sa * L), (x + ca * L, y + sa * L)], w, soft=1.0))
        cv.add(col, sp * np.clip(1 - d / L, 0, 1) ** 2 * 0.85 * strength)
    cv.add('#ffffff', ell(x, y, r, soft=1.0))


def sun_disc(cv, sx, sy, sr, corona=0.9, reach=1.8, warm='#ff9a30'):
    d = np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2)
    cv.add(warm, np.clip(1 - (d - sr) / (sr * reach), 0, 1) ** 2.4 * 0.85 * corona)
    cv.add('#ffe080', np.clip(1 - (d - sr) / (sr * 0.6), 0, 1) ** 2 * 0.8 * corona)
    mu = np.sqrt(np.clip(1 - (d / sr) ** 2, 0, 1))
    col = C('#ff9410') * (1 - mu[..., None] ** 0.35) + C('#fff2a8') * mu[..., None] ** 0.35
    cv.over(np.clip(col, 0, 1), ell(sx, sy, sr, soft=1.5))
    cv.add('#fffbe8', ell(sx, sy, sr, soft=1.5) * mu ** 0.6 * 0.4)


def orb(cv, cx, cy, r, col, light=(-0.7, -0.45, 0.55), amb=0.02, gamma=0.9, atmo=None, atmo_s=1.0, soft=1.2):
    """Lit sphere from a colour or an H x W x 3 colour field. Returns (disc, lambert)."""
    disc = ell(cx, cy, r, soft=soft)
    dx, dy = (XN - cx) / r, (YN - cy) / r
    rr = np.sqrt(dx * dx + dy * dy)
    dz = np.sqrt(np.clip(1 - rr * rr, 0, 1))
    lx, ly, lz = light
    n_ = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / n_, ly / n_, lz / n_
    lam = dx * lx + dy * ly + dz * lz
    shade = amb + (1 - amb) * np.clip(lam, 0, 1) ** gamma
    base = col if isinstance(col, np.ndarray) and col.ndim == 3 else full3(col)
    lit = base * shade[..., None]
    if atmo is not None:
        ext = np.clip((dx * lx + dy * ly) / np.maximum(rr, 1e-3) * 0.8 + lz * 0.6 + 0.25, 0, 1)
        halo = np.clip(1 - np.abs(rr - 1.0) / (0.05 * atmo_s), 0, 1) ** 1.5
        cv.add(atmo, halo * ext * (1 - disc) * 0.9)
    cv.over(np.clip(lit, 0, 1), disc)
    if atmo is not None:
        limbm = np.clip(1 - dz, 0, 1) ** 3 * disc
        cv.add(atmo, limbm * ext * 0.8)
    return disc, lam


def tex_noise(rng, w=512, h=256, scale=6, octaves=4, pers=0.55):
    """Seamless-in-longitude-ish value noise on a lon / lat grid (for globes)."""
    out = np.zeros((h, w), np.float32)
    amp, tot, s = 1.0, 0.0, scale
    for _ in range(octaves):
        gw, gh = int(s) + 3, max(3, int(s / 2) + 3)
        g = rng.random((gh, gw)).astype(np.float32)
        g[:, -3:] = g[:, :3]
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        out += amp * np.asarray(im, np.float32) / 255.0
        tot += amp
        amp *= pers
        s *= 2
    return out / tot


def sph(tex, cx, cy, r, lon0=0.0, tilt=0.0):
    """Sample a lon / lat texture onto the disc (cx, cy, r) seen from the equator (tilt > 0 shows the north pole)."""
    dx, dy = (XN - cx) / r, (YN - cy) / r
    rr = np.clip(dx * dx + dy * dy, 0, 0.9999)
    dz = np.sqrt(1 - rr)
    t = math.radians(tilt)
    yy_ = -dy * math.cos(t) + dz * math.sin(t)
    zz_ = dz * math.cos(t) + dy * math.sin(t)
    lat = np.arcsin(np.clip(yy_, -1, 1))
    lon = np.arctan2(dx, zz_) + lon0
    h, w = tex.shape
    py = (0.5 - lat / math.pi) * (h - 1)
    px = ((lon / (2 * math.pi)) % 1.0) * (w - 1)
    return ndi.map_coordinates(tex, [py, px], order=1, mode='wrap').astype(np.float32), lat


def mars_field(rng, cx, cy, r, green=0.3, lakes=0.08, lon0=0.4, tilt=12, cap=0.10, focus=None, fk=0.0, sea=0.0):
    """Colour field of Mars: rust uplands, green lowlands (fraction `green` of the disc), blue lakes, a polar cap.
    focus = (x, y) on the picture: greening spreads from there (strength fk)."""
    el, lat = sph(tex_noise(rng, scale=5, octaves=5), cx, cy, r, lon0, tilt)
    dt, _ = sph(tex_noise(rng, scale=22, octaves=3), cx, cy, r, lon0, tilt)
    if focus is not None:
        el = el + fk * np.sqrt((XN - focus[0]) ** 2 + (YN - focus[1]) ** 2) / r
    disc = (XN - cx) ** 2 + (YN - cy) ** 2 < r * r
    vals = el[disc] if disc.any() else el.ravel()
    col = C('#7e3820') * (1 - smooth(0.3, 0.7, el)[..., None]) + C('#d27a48') * smooth(0.3, 0.7, el)[..., None]
    col = col * (0.85 + 0.3 * dt[..., None])
    if green > 0:
        tg = np.quantile(vals, green)
        g = smooth(tg + 0.025, tg - 0.025, el)
        gc = C('#4f7a2e') * (1 - dt[..., None]) + C('#8aa84a') * dt[..., None]
        gc = gc * (0.8 + 0.4 * smooth(tg - 0.15, tg, el)[..., None])
        col = col * (1 - g[..., None]) + gc * g[..., None]
    wl = max(lakes, sea)
    if wl > 0:
        tl = np.quantile(vals, wl)
        lk = smooth(tl + 0.012, tl - 0.006, el)
        col = col * (1 - lk[..., None]) + C('#2f5f96') * lk[..., None]
    if cap:
        pc = smooth(math.pi / 2 * (1 - cap) - 0.04, math.pi / 2 * (1 - cap) + 0.04, lat + (dt - 0.5) * 0.12)
        col = col * (1 - pc[..., None]) + C('#f2f0ea') * pc[..., None]
    return np.clip(col, 0, 1)


def earth_field(rng, cx, cy, r, lon0=0.0, tilt=15, land=0.33, cloud=0.5, green=True):
    el, lat = sph(tex_noise(rng, scale=4, octaves=5), cx, cy, r, lon0, tilt)
    dt, _ = sph(tex_noise(rng, scale=24, octaves=3), cx, cy, r, lon0, tilt)
    cl, _ = sph(tex_noise(rng, scale=9, octaves=4), cx, cy, r, lon0 + 1.0, tilt)
    disc = (XN - cx) ** 2 + (YN - cy) ** 2 < r * r
    vals = el[disc] if disc.any() else el.ravel()
    tl = np.quantile(vals, 1 - land)
    lm = smooth(tl - 0.01, tl + 0.02, el)
    ocean = C('#1f5fae') * (1 - smooth(tl - 0.1, tl, el)[..., None]) + C('#3a8ad0') * smooth(tl - 0.1, tl, el)[..., None]
    lc = (C('#3f8a3a') if green else C('#8a8a4a')) * (1 - dt[..., None]) + C('#9a9a4a') * dt[..., None] * 0.6 + C('#6aa04a') * dt[..., None] * 0.4
    col = ocean * (1 - lm[..., None]) + lc * lm[..., None]
    ice = smooth(1.15, 1.3, np.abs(lat) + (dt - 0.5) * 0.2)
    col = col * (1 - ice[..., None]) + C('#f4f8fc') * ice[..., None]
    if cloud:
        cm = np.clip((cl - (0.62 - cloud * 0.1)) * 4, 0, 1) * cloud
        col = col * (1 - cm[..., None]) + C('#ffffff') * cm[..., None]
    return np.clip(col, 0, 1)


def moon_field(rng, cx, cy, r, green=0.0, lon0=0.0):
    el, lat = sph(tex_noise(rng, scale=4, octaves=5), cx, cy, r, lon0, 5)
    dt, _ = sph(tex_noise(rng, scale=26, octaves=3), cx, cy, r, lon0, 5)
    col = C('#6f6e6a') * (1 - smooth(0.38, 0.55, el)[..., None]) + C('#bcbab2') * smooth(0.38, 0.55, el)[..., None]
    col = col * (0.85 + 0.3 * dt[..., None])
    if green:
        disc = (XN - cx) ** 2 + (YN - cy) ** 2 < r * r
        tg = np.quantile(el[disc], green)
        g = smooth(tg + 0.03, tg - 0.03, el)
        col = col * (1 - g[..., None]) + (C('#6a8a5a') * (0.8 + 0.4 * dt[..., None])) * g[..., None]
    return np.clip(col, 0, 1)


def banded_field(rng, cx, cy, r, cols, tilt=0, lon0=0.0, wob=0.08, green=0.0):
    """Banded / cloudy globe (Venus, gas giants); cols = list of band colours from north to south."""
    el, lat = sph(tex_noise(rng, scale=6, octaves=4), cx, cy, r, lon0, tilt)
    q = (lat / math.pi + 0.5 + (el - 0.5) * wob) * (len(cols) - 1)
    q = np.clip(q, 0, len(cols) - 1.001)
    i0 = np.floor(q).astype(int)
    f = (q - i0)[..., None]
    pal = np.stack([C(c) for c in cols])
    col = pal[i0] * (1 - f) + pal[np.minimum(i0 + 1, len(cols) - 1)] * f
    if green:
        dt, _ = sph(tex_noise(rng, scale=8, octaves=4), cx, cy, r, lon0 + 2, tilt)
        g = smooth(0.58 - green * 0.2, 0.52 - green * 0.2, dt)
        col = col * (1 - g[..., None] * 0.85) + C('#6a8a3a') * g[..., None] * 0.85
    return np.clip(col, 0, 1)


def globe(cv, kind, cx, cy, r, seed=1, light=(-0.7, -0.45, 0.55), amb=0.05, atmo=None, **kw):
    """Draw a lit globe of a preset kind: mars, mars_green, earth, moon, moon_green, venus, venus_green, saturn."""
    rng = np.random.default_rng(seed)
    if kind.startswith('mars'):
        kw.setdefault('green', 0.35 if kind == 'mars_green' else 0.0)
        kw.setdefault('lakes', 0.07 if kind == 'mars_green' else 0.0)
        col = mars_field(rng, cx, cy, r, **kw)
        atmo = atmo if atmo is not None else ('#8fc0ff' if kind == 'mars_green' else '#ffb08a')
    elif kind == 'earth':
        col = earth_field(rng, cx, cy, r, **kw)
        atmo = atmo or '#7fbfff'
    elif kind.startswith('moon'):
        col = moon_field(rng, cx, cy, r, green=0.35 if kind == 'moon_green' else 0.0, **kw)
    elif kind.startswith('venus'):
        col = banded_field(rng, cx, cy, r, ['#f2e6b8', '#e2c88a', '#f0dca0', '#d6b070', '#efdba6', '#e2c88a'],
                           tilt=10, green=0.45 if kind == 'venus_green' else 0.0)
        atmo = atmo or '#fff0b0'
    else:
        col = banded_field(rng, cx, cy, r, ['#d8c088', '#e8d8a8', '#c8a868', '#ecdcb0', '#c0a060', '#e2cc98'], tilt=8)
    return orb(cv, cx, cy, r, col, light=light, amb=amb, atmo=atmo)


# ============================================================== emblems and objects
def gold_sun(cv, x, y, r, rays=12, col='#ffcf48', ray_col='#f0a826', inner=0.62, glow=0.8, rl=1.65, face_ring=True):
    if glow:
        cv.glow(ell(x, y, r * 1.2), '#ffcc55', r * 1.4, glow)
    cv.shape(star(x, y, r * rl, rays, inner=0.92 / rl),
             ray_col, bevel=r * 0.25, gloss=0.5, shadow=0.2, outline=0.45, ow=mw(0.008, 0.004))
    cv.shape(ell(x, y, r), rgrad(x - r * 0.3, y - r * 0.3, r * 1.6, '#fff4b0', col), bevel=r * 0.35, depth=1.3, gloss=0.6,
             shadow=0.15, outline=0.5, ow=mw(0.008, 0.004))
    if face_ring:
        cv.over(darken(col, 0.25), ring(x, y, r * 0.72, r * 0.72, max(r * 0.07, mw(0.006, 0.002))) * 0.6)


def hand_front(cx, cy, s, ang=0.0, spread=6.0, curl=0.0, thumb=1, sleeve=True, fingers=(0.36, 0.42, 0.40, 0.32)):
    """Mask of an open hand seen palm-on, fingers pointing along ang (degrees CCW from up); thumb = +1 / -1 side.
    Returns (hand mask, sleeve mask)."""
    P = rotf(cx, cy, ang)
    palm = polys([[P(-0.2 * s, 0.0), P(0.2 * s, 0.0), P(0.22 * s, -0.36 * s), P(-0.22 * s, -0.36 * s)]])
    palm = union(palm, ells([(*P(0.0, -0.05 * s), 0.21 * s, 0.1 * s)]))
    fl = []
    for i, (u, L) in enumerate(zip((-0.165, -0.055, 0.055, 0.165), fingers)):
        a = math.radians((i - 1.5) * spread)
        L = L * (1 - curl * 0.5)
        x0, y0 = u * s, -0.34 * s
        fl.append((P(x0, y0), P(x0 + math.sin(a) * L * s, y0 - math.cos(a) * L * s)))
    fm = lines(fl, 0.105 * s)
    tips = ells([(p[1][0], p[1][1], 0.052 * s, 0.052 * s) for p in fl])
    th = lines([(P(thumb * 0.17 * s, -0.06 * s), P(thumb * 0.34 * s, -0.26 * s), P(thumb * 0.40 * s, -0.36 * s))], 0.11 * s)
    tt = ells([(*P(thumb * 0.40 * s, -0.36 * s), 0.055 * s, 0.055 * s)])
    hm = union(palm, fm, tips, th, tt)
    sm = polys([[P(-0.21 * s, 0.02 * s), P(0.21 * s, 0.02 * s), P(0.25 * s, 0.6 * s), P(-0.25 * s, 0.6 * s)]]) if sleeve else Z()
    return hm, sm


def hand_side(cx, cy, s, d=1, cup=0.12):
    """Mask of an open hand palm-up seen from the side (fingers towards d), wrist at the left of the palm."""
    T = lambda u, v: (cx + d * u * s, cy + v * s)
    palm = poly([T(-0.42, -0.10), T(-0.10, -0.06), T(0.30, -0.08), T(0.52, -0.10 - cup), T(0.64, -0.16 - cup),
                 T(0.68, -0.10 - cup), T(0.58, 0.0), T(0.30, 0.10), T(-0.05, 0.14), T(-0.42, 0.11)])
    th = line([T(-0.10, -0.04), T(0.05, -0.22), T(0.16, -0.30)], 0.11 * s)
    sl = poly([T(-1.0, -0.13), T(-0.38, -0.13), T(-0.38, 0.14), T(-1.0, 0.16)])
    return union(palm, th), sl


def magnifier(cv, x, y, r, ang=-45, rimc='#c9a24a', handle='#3a2a20', glass='#cfe8f4', tint=0.25, ow=None):
    """Magnifying glass: lens centre (x, y), lens radius r, handle pointing along ang (deg CCW from +x)."""
    a = math.radians(ang)
    hx0, hy0 = x + math.cos(a) * r * 1.05, y - math.sin(a) * r * 1.05
    hx1, hy1 = x + math.cos(a) * r * 2.4, y - math.sin(a) * r * 2.4
    cv.shape(line([(hx0, hy0), (hx1, hy1)], r * 0.32), handle, bevel=r * 0.12, gloss=0.4, shadow=0.3, outline=0.55,
             ow=ow or mw(0.01, 0.005))
    cv.shape(line([(hx0, hy0), (x + math.cos(a) * r * 1.3, y - math.sin(a) * r * 1.3)], r * 0.36), rimc, bevel=r * 0.1,
             gloss=0.6, shadow=0, outline=0.5, ow=ow or mw(0.01, 0.005))
    lens = ell(x, y, r)
    cv.add(glass, lens * tint)
    cv.add('#ffffff', ell(x - r * 0.35, y - r * 0.4, r * 0.32, r * 0.18, soft=2.0) * lens * 0.55)
    cv.shape(ring(x, y, r, r, r * 0.2), rimc, bevel=r * 0.1, gloss=0.7, shadow=0.25, outline=0.55, ow=ow or mw(0.01, 0.005))
    return lens


def dashes(pts, every=3, keep=2):
    """Split a dense polyline into dash segments."""
    out = []
    for i in range(0, len(pts) - keep, every):
        out.append(pts[i:i + keep])
    return out


def wind_paths(x0, x1, ys, ob, R, n=60, tail=True):
    """Streamlines of a flow from the left deflected round an obstacle at ob = (x, y) with radius R."""
    out = []
    for y0 in ys:
        dy0 = y0 - ob[1]
        sg = 1 if dy0 >= 0 else -1
        D = math.sqrt(dy0 * dy0 + R * R * 1.1) - abs(dy0)
        pts = []
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            t = 1 / (1 + math.exp(-(x - (ob[0] - R * 0.9)) / (R * 0.35)))
            if not tail:
                t = t * (1 - 1 / (1 + math.exp(-(x - (ob[0] + R * 2.5)) / (R * 0.8)))) * 1.0
            pts.append((x, y0 + sg * D * t))
        out.append(pts)
    return out


# ============================================================== people
def fig(cx, base, s, d=1, arm=0, arm2=0, stride=0.0, lean=0.0, slim=1.0):
    """Mask of a person facing d (+1 right / -1 left). arm / arm2 = front / back arm angle in degrees,
    0 = down, 90 = forward, 160 = raised; a tuple (upper, fore) bends the elbow; None omits it.
    Returns (mask, front hand, head centre, head radius)."""
    k = slim
    hr = s * 0.085
    hy = base - s * 0.9
    tw = s * 0.13 * k
    lw = s * 0.075 * k
    aw = s * 0.065 * k
    ox = d * lean * s * 0.12
    hx_ = cx + d * lean * s * 0.2
    m = union(ell(hx_, hy, hr),
              poly([(cx - tw + ox, base - s * 0.76), (cx + tw + ox, base - s * 0.76),
                    (cx + tw * 0.75, base - s * 0.42), (cx - tw * 0.75, base - s * 0.42)]),
              ells([(cx - tw * 0.72 + ox, base - s * 0.745, tw * 0.3, s * 0.03), (cx + tw * 0.72 + ox, base - s * 0.745, tw * 0.3, s * 0.03)]),
              rect(cx - s * 0.03 + ox, base - s * 0.84, cx + s * 0.03 + ox, base - s * 0.74))
    sx = stride * s
    hx = s * 0.05 * k
    m = union(m, lines([((cx - hx, base - s * 0.45), (cx - hx - sx, base - lw * 0.4)),
                        ((cx + hx, base - s * 0.45), (cx + hx + sx, base - lw * 0.4))], lw))
    hand = None
    for a, sg in ((arm2, -1), (arm, 1)):
        if a is None:
            continue
        p = (cx + sg * d * tw * 0.78 + ox, base - s * 0.72)
        pts = [p]
        segs = [(a, 0.36)] if not isinstance(a, tuple) else [(a[0], 0.19), (a[1], 0.17)]
        for (aa, L) in segs:
            r = math.radians(aa)
            p = (p[0] + d * math.sin(r) * s * L, p[1] + math.cos(r) * s * L)
            pts.append(p)
        m = union(m, line(pts, aw))
        if sg == 1:
            hand = p
    return m, hand, (hx_, hy), hr


def fig(cx, base, s, d=1, arm=0, arm2=0, stride=0.0, lean=0.0, slim=1.0):  # noqa: F811  (December 2026: the older one above stays as reference)
    m, h1, h2, h, hr = KP.mask_fig(cx, base, s, d, arm, arm2, stride, lean, slim)
    return m, h1, h, hr


def person(cv, cx, base, s, d=1, body='#3a4a6a', skin='#c89a74', hair='#2a1e16', arm=0, arm2=0, stride=0.0,
           lean=0.0, legs=None, sh=0.25, back=False, coat=0.0, maskc=None, rim=None, ow=0.006):
    """A clothed person (bevel-lit). coat > 0 lengthens the top garment towards the knees; maskc draws a small
    breathing mask over the mouth. Returns (mask, hand, head centre, head radius)."""
    if back:
        r = KP.from_behind(cv, cx, base, s, d, arm, arm2, body, legs, skin, hair, sh=sh)
        if rim:
            rim_light(cv, r[0], rim, 0.003, 0.004, 0.45)
        return r
    m, hand, (hx, hy), hr = fig(cx, base, s, d, arm, arm2, stride, lean)
    bv = max(0.003, s * 0.03)
    cv.shape(m, legs if legs is not None else darken(body, 0.35), bevel=bv, gloss=0.15, shadow=sh, outline=0.55, ow=ow)
    top = KP.upper(m, base - s * (0.43 - coat))
    cv.shape(top, body, bevel=bv, gloss=0.2, shadow=0, outline=0)
    KP.arm_over(cv, m, body, bv)
    head = KP.peg_m(hx, hy, hr, d)
    cv.shape(head, hair if back else skin, bevel=bv * 0.8, shadow=0, outline=0.45, ow=ow * 0.8)
    if not back:
        KP.peg_face(cv, hx, hy, hr, d, skin, hair)
    if not back and hair:
        cv.shape(KP.peg_hair(hx, hy, hr, d), hair, bevel=0.003,
                 shadow=0, outline=0.3, ow=ow * 0.7)
    if hand is not None:
        cv.shape(KP.hand_at(hand[0], hand[1], s * 0.035), skin, bevel=0.002, shadow=0, outline=0.3, ow=ow * 0.6)
        KP.far_hand(cv, m, skin)
    if maskc and not back:
        cv.shape(ell(hx + d * hr * 0.55, hy + hr * 0.4, hr * 0.5, hr * 0.38), maskc, bevel=0.002, shadow=0, outline=0.4, ow=ow * 0.6)
    if rim:
        rim_light(cv, union(m, head), rim, 0.003, 0.004, 0.45)
    return m, hand, (hx, hy), hr


SKINS = ['#f0c8a0', '#e0b088', '#c08a5e', '#9a6a44', '#6e4a30', '#4e3424']
HAIRS = ['#2a1e16', '#5a3a20', '#141414', '#d8d0c4', '#8a5a2a', '#3a2a20', '#b8a890']


def crowd_layer(cv, figs, cols, seed=0, arms=None, soft=0.6, ol=0.5, rim=0.25, haze=None, skins=SKINS, hairs=HAIRS,
                heads_only=False):
    """Many small people drawn into ONE colour layer (fast).  figs = [(x, base, s), ...] back to front; arms:
    None (down), 'raise' (one arm up), 'both' (both raised), 'clap' (hands together in front), or a fraction
    of figures that raise one arm.  Returns the alpha mask."""
    rng = np.random.default_rng(seed)
    im, d = layer()
    trous = ['#2a2a34', '#3a3a4a', '#4a3a2a', '#2a3a4a', '#5a4a3a']
    for (x, b, s) in figs:
        bc = c255(cols[int(rng.integers(len(cols)))])
        sc = c255(skins[int(rng.integers(len(skins)))])
        hc = c255(hairs[int(rng.integers(len(hairs)))])
        lc = c255(trous[int(rng.integers(len(trous)))])
        hr = s * 0.09
        hy = b - s * 0.88
        tw = s * (0.13 + 0.03 * rng.random())
        mode = arms
        if isinstance(arms, float):
            mode = 'raise' if rng.random() < arms else None
        aw = max(1, int(s * 0.07 * U))
        lw_ = max(1, int(s * 0.085 * U))
        sh = b - s * 0.74
        hip = b - s * 0.42
        side = 1 if rng.random() < 0.5 else -1
        up = () if mode not in ('raise', 'both') else ((side,) if mode == 'raise' else (-1, 1))
        if not heads_only:
            if rng.random() < 0.3:
                d.polygon([P2(x - tw * 0.85, hip - s * 0.02), P2(x + tw * 0.85, hip - s * 0.02), P2(x + tw * 1.15, b - s * 0.08), P2(x - tw * 1.15, b - s * 0.08)], fill=bc)
                d.line([P2(x - tw * 0.4, b - s * 0.1), P2(x - tw * 0.45, b)], fill=lc, width=lw_)
                d.line([P2(x + tw * 0.4, b - s * 0.1), P2(x + tw * 0.45, b)], fill=lc, width=lw_)
            else:
                st = (rng.random() - 0.5) * 0.25
                d.line([P2(x - tw * 0.42, hip), P2(x - tw * 0.5 - st * s, b)], fill=lc, width=lw_)
                d.line([P2(x + tw * 0.42, hip), P2(x + tw * 0.5 + st * s, b)], fill=lc, width=lw_)
            d.polygon([P2(x - tw, sh), P2(x + tw, sh), P2(x + tw * 0.82, hip + s * 0.03), P2(x - tw * 0.82, hip + s * 0.03)], fill=bc)
            d.ellipse([P2(x - tw, sh - s * 0.05), P2(x + tw, sh + s * 0.06)], fill=bc)
            if mode != 'clap':
                for sg in (-1, 1):
                    if sg in up:
                        continue
                    hx_, hy_ = x + sg * tw * 1.12, hip + s * 0.02
                    d.line([P2(x + sg * tw * 0.92, sh + s * 0.03), P2(hx_, hy_)], fill=bc, width=aw)
                    d.ellipse([P2(hx_ - s * 0.04, hy_ - s * 0.04), P2(hx_ + s * 0.04, hy_ + s * 0.05)], fill=sc)
        for sg in up:
            hx_, hy_ = x + sg * tw * 1.15, sh - s * 0.42
            d.line([P2(x + sg * tw * 0.8, sh + s * 0.03), P2(x + sg * tw * 1.05, sh - s * 0.2), P2(hx_, hy_)], fill=bc, width=aw, joint='curve')
            d.ellipse([P2(hx_ - s * 0.045, hy_ - s * 0.05), P2(hx_ + s * 0.045, hy_ + s * 0.05)], fill=sc)
        if mode == 'clap':
            hx_, hy_ = x + (rng.random() - 0.5) * tw * 0.4, sh - s * 0.12
            d.line([P2(x - tw * 0.8, sh + s * 0.05), P2(hx_, hy_)], fill=bc, width=aw)
            d.line([P2(x + tw * 0.8, sh + s * 0.05), P2(hx_, hy_)], fill=bc, width=aw)
            d.ellipse([P2(hx_ - s * 0.05, hy_ - s * 0.06), P2(hx_ + s * 0.05, hy_ + s * 0.05)], fill=sc)
        d.rectangle([P2(x - s * 0.03, hy + hr * 0.6), P2(x + s * 0.03, sh + s * 0.02)], fill=sc)
        d.ellipse([P2(x - hr, hy - hr * 1.1), P2(x + hr, hy + hr * 1.1)], fill=sc)
        d.chord([P2(x - hr * 1.05, hy - hr * 1.2), P2(x + hr * 1.05, hy + hr * 0.6)], 180, 360, fill=hc)
    return layer_over(cv, im, soft=soft, ol=ol, rim=rim, haze=haze)


def crowd_rows(cv, x0, x1, ys, s0, s1, cols, seed=0, dens=1.0, arms=None, jitter=0.5, haze=None, rim=0.25, ol=0.5):
    """Rows of a crowd from the back (ys[0], size s0) to the front (ys[-1], size s1), one layer per row."""
    rng = np.random.default_rng(seed + 7)
    n = len(ys)
    for i, y in enumerate(ys):
        t = i / max(1, n - 1)
        s = s0 + (s1 - s0) * t
        step = s * 0.32 / dens
        xs = np.arange(x0 + step * rng.random(), x1, step)
        figs = [(x + (rng.random() - 0.5) * step * jitter, y + (rng.random() - 0.5) * s * 0.06, s * (0.92 + 0.16 * rng.random())) for x in xs]
        hz = None
        if haze is not None:
            hz = (haze[0], haze[1] * (1 - t))
        crowd_layer(cv, figs, cols, seed=seed + i * 13, arms=arms, haze=hz, rim=rim, ol=ol)


# ============================================================== animals
def beast(cv, x, base, s, kind='horse', d=1, col=None, graze=False, ol=0.55, flat=False, haze=None):
    """Side-profile animal standing on `base`; s = body length unit; d = facing (+1 right).
    kind: horse (shaggy Yakutian), bison, muskox, reindeer."""
    T = lambda u, v: (x + d * u * s, base - v * s)
    E = lambda u, v, rx, ry: (x + d * u * s, base - v * s, rx * s, ry * s)
    if not flat:                    # kit_animals.py (December 2026); the flat animals of the rock pictures stay as they are
        if kind in ('horse', 'muskox', 'bison'):
            noise(cv.rng, 120 if not ICON else 60, 2)
        sd = int(abs(x) * 997 + s * 313)
        if kind == 'horse':
            return KA.horse(cv, x, base, 0.76 * s, d, col or '#d6cbb4', darken(col or '#d6cbb4', 0.66), graze=graze, shaggy=True, step=0.0 if graze else 0.4, seed=sd)
        if kind == 'bison':
            return KA.bison(cv, x, base, 0.80 * s, d, seed=sd)
        if kind == 'muskox':
            return KA.muskox(cv, x, base, 0.72 * s, d, graze=graze, seed=sd)
        return KA.deer(cv, x, base, 0.72 * s, d, col or '#8f8272', head='low' if graze else 'high', reindeer=True, seed=sd)
    parts = []                      # (mask, colour) back to front
    if kind == 'horse':
        c = col or '#c8b898'
        dk = darken(c, 0.55)
        legs = lines([(T(-0.30, 0.5), T(-0.33, 0.24), T(-0.30, 0.0)), (T(0.26, 0.5), T(0.27, 0.0))], 0.075 * s)
        parts.append((legs, darken(c, 0.25)))
        body = union(ells([E(0.0, 0.62, 0.42, 0.21), E(-0.27, 0.64, 0.17, 0.18), E(0.24, 0.63, 0.17, 0.19)]),
                     lines([(T(-0.22, 0.5), T(-0.24, 0.26), T(-0.22, 0.0)), (T(0.18, 0.5), T(0.2, 0.0))], 0.085 * s))
        if graze:
            neck = poly([T(0.20, 0.78), T(0.36, 0.78), T(0.62, 0.30), T(0.52, 0.22)])
            head = blade([T(0.56, 0.30), T(0.64, 0.16), T(0.68, 0.06)], 0.17 * s, 0.10 * s)
        else:
            neck = poly([T(0.20, 0.72), T(0.30, 0.82), T(0.50, 1.06), T(0.62, 0.98), T(0.42, 0.66)])
            head = blade([T(0.50, 1.06), T(0.64, 0.98), T(0.76, 0.86)], 0.17 * s, 0.10 * s)
        parts.append((union(body, neck, head), c))
        mane = lines([(T(0.22, 0.80), T(0.38, 0.96), T(0.50, 1.08))] if not graze else [(T(0.22, 0.80), T(0.44, 0.62), T(0.56, 0.36))], 0.06 * s)
        tail = blade([T(-0.40, 0.74), T(-0.50, 0.55), T(-0.50, 0.30)], 0.11 * s, 0.05 * s)
        hooves = ells([E(-0.30, 0.02, 0.05, 0.03), E(0.27, 0.02, 0.05, 0.03), E(-0.22, 0.02, 0.05, 0.03), E(0.2, 0.02, 0.05, 0.03)])
        parts.append((union(mane, tail, hooves), dk))
    elif kind == 'bison':
        c = col or '#5a3a24'
        legs = lines([(T(-0.30, 0.4), T(-0.32, 0.0)), (T(0.20, 0.4), T(0.22, 0.0))], 0.08 * s)
        parts.append((legs, darken(c, 0.3)))
        hind = union(ells([E(-0.22, 0.56, 0.28, 0.2)]), lines([(T(-0.24, 0.45), T(-0.22, 0.0)), (T(0.12, 0.45), T(0.13, 0.0))], 0.09 * s))
        parts.append((hind, c))
        hy = 0.30 if graze else 0.42
        front = union(ells([E(0.14, 0.70, 0.30, 0.29), E(0.36, 0.55, 0.18, 0.22)]),
                      poly([T(0.30, 0.36), T(0.62, hy - 0.08), T(0.58, hy - 0.26), T(0.40, 0.18)]))
        parts.append((front, lighten(c, 0.18)))
        head = union(ells([E(0.56, hy, 0.13, 0.15)]), poly([T(0.48, hy - 0.08), T(0.62, hy - 0.10), T(0.56, hy - 0.30)]))
        parts.append((head, darken(c, 0.35)))
        horn = lines([(T(0.53, hy + 0.12), T(0.50, hy + 0.20), T(0.55, hy + 0.24))], 0.035 * s)
        tail = lines([(T(-0.48, 0.66), T(-0.52, 0.40))], 0.03 * s)
        parts.append((union(horn, tail), '#2a2018'))
    elif kind == 'muskox':
        c = col or '#3a2a1e'
        legs = lines([(T(-0.26, 0.2), T(-0.27, 0.0)), (T(0.22, 0.2), T(0.23, 0.0)), (T(-0.16, 0.2), T(-0.17, 0.0)), (T(0.12, 0.2), T(0.13, 0.0))], 0.07 * s)
        parts.append((legs, '#d8ccb4'))
        skirt = poly([T(-0.46, 0.55), T(-0.44, 0.22), T(-0.30, 0.13), T(-0.15, 0.17), T(0.0, 0.12), T(0.15, 0.17), T(0.30, 0.12),
                      T(0.44, 0.20), T(0.46, 0.55)])
        body = union(ells([E(0.0, 0.48, 0.44, 0.24), E(0.14, 0.60, 0.26, 0.17)]), skirt)
        parts.append((body, c))
        parts.append((ells([E(0.04, 0.64, 0.2, 0.08)]), '#8a7458'))
        hy = 0.30 if graze else 0.40
        head = union(ells([E(0.48, hy, 0.12, 0.13)]), poly([T(0.42, hy - 0.06), T(0.60, hy - 0.04), T(0.56, hy - 0.18)]))
        parts.append((head, darken(c, 0.2)))
        horn = union(lines([(T(0.40, hy + 0.10), T(0.52, hy + 0.13), T(0.58, hy + 0.04), T(0.55, hy - 0.08))], 0.05 * s),
                     ells([E(0.47, hy + 0.11, 0.09, 0.05)]))
        parts.append((horn, '#d8c8a8'))
    elif kind == 'reindeer':
        c = col or '#8a7a66'
        legs = lines([(T(-0.28, 0.5), T(-0.30, 0.0)), (T(0.24, 0.5), T(0.25, 0.0))], 0.05 * s)
        parts.append((legs, darken(c, 0.3)))
        body = union(ells([E(0.0, 0.66, 0.38, 0.17)]), lines([(T(-0.2, 0.55), T(-0.21, 0.0)), (T(0.17, 0.55), T(0.18, 0.0))], 0.06 * s))
        hy = 0.35 if graze else 0.98
        neck = poly([T(0.22, 0.76), T(0.34, 0.80), T(0.56, hy), T(0.48, hy - 0.08), T(0.30, 0.62)])
        head = blade([T(0.52, hy), T(0.66, hy - 0.08)], 0.12 * s, 0.07 * s)
        parts.append((union(body, neck, head), c))
        parts.append((poly([T(0.24, 0.74), T(0.34, 0.78), T(0.44, 0.62 if not graze else 0.5), T(0.30, 0.56)]), '#e8e0d0'))
        ax, ay = 0.52, hy + 0.04
        ant = lines([(T(ax, ay), T(ax - 0.12, ay + 0.22), T(ax - 0.26, ay + 0.30)), (T(ax - 0.10, ay + 0.18), T(ax - 0.02, ay + 0.34)),
                     (T(ax - 0.20, ay + 0.27), T(ax - 0.18, ay + 0.40)), (T(ax, ay), T(ax + 0.06, ay + 0.2), T(ax + 0.02, ay + 0.32))], 0.03 * s)
        parts.append((ant, '#d8c8a8'))
    allm = Z()
    for m, cc in parts:
        allm = union(allm, m)
    if flat:
        cv.over((0.03, 0.03, 0.05), np.clip(blur(allm, 0.003) * 2.4, 0, 1) * ol)
        for m, cc in parts:
            col_ = C(cc) if haze is None else mix(cc, haze[0], haze[1])
            cv.over(col_, m)
        return allm
    cv.mul(blur(ells([(x, base, s * 0.45, s * 0.05)]), s * 0.04), 0.35)
    for i, (m, cc) in enumerate(parts):
        cv.shape(m, cc, bevel=max(0.003, s * 0.05), gloss=0.15, shadow=0 if i else 0.2, outline=ol, ow=mw(0.008, 0.004, 0.005))
    if kind in ('horse', 'muskox', 'bison'):
        fur = np.clip((noise(cv.rng, 120 if not ICON else 60, 2) - 0.5) * 2.5, 0, 1)
        cv.mul(allm * fur, 0.18)
    return allm


def crane(cv, x, y, s, d=1, col='#e8e6e0', flat=False):
    """A flying crane: long neck forward, legs trailing, broad wings (one up, one down)."""
    T = lambda u, v: (x + d * u * s, y - v * s)
    bodym = union(blade([T(-0.25, 0.0), T(0.0, 0.02), T(0.25, 0.04)], 0.12 * s, 0.06 * s),
                  lines([(T(0.2, 0.04), T(0.55, 0.08))], 0.035 * s), ells([(T(0.57, 0.08)[0], T(0.57, 0.08)[1], 0.035 * s, 0.03 * s)]))
    legs = lines([(T(-0.22, 0.0), T(-0.62, -0.04))], 0.02 * s)
    w1 = poly([T(-0.1, 0.02), T(0.1, 0.03), T(0.02, 0.45), T(-0.2, 0.42)])
    w2 = poly([T(-0.08, 0.0), T(0.1, 0.0), T(0.0, -0.32), T(-0.18, -0.28)])
    m = union(bodym, legs, w1, w2)
    if flat:
        cv.over(col, m)
        cv.over('#2a2a2a', union(poly([T(0.02, 0.45), T(-0.2, 0.42), T(-0.12, 0.34), T(0.04, 0.37)]), ells([(*T(0.57, 0.08), 0.02 * s, 0.02 * s)])) * 0.9)
        return m
    cv.shape(m, col, bevel=0.003, shadow=0, outline=0.5, ow=0.004)
    cv.over('#2a2a2a', poly([T(0.02, 0.45), T(-0.2, 0.42), T(-0.12, 0.34), T(0.04, 0.37)]) * 0.9)
    cv.over('#c0282a', ell(*T(0.56, 0.1), 0.015 * s) * 0.9)
    return m


def tree_round(cv, x, base, s, leaf='#4f8a3c', trunk='#6a4a30', flat=False, haze=None):
    tm = rect(x - s * 0.05, base - s * 0.5, x + s * 0.05, base)
    cm = ells([(x, base - s * 0.72, s * 0.32, s * 0.28), (x - s * 0.2, base - s * 0.56, s * 0.22, s * 0.18), (x + s * 0.2, base - s * 0.58, s * 0.22, s * 0.18)])
    if haze is not None:
        leaf, trunk = mix(leaf, haze[0], haze[1]), mix(trunk, haze[0], haze[1])
    if flat:
        cv.over(trunk, tm)
        cv.over(leaf, cm)
        cv.add('#ffffff', np.clip(cm - shift(cm, 0.004, 0.006), 0, 1) * 0.15)
        return
    cv.shape(tm, trunk, bevel=0.004, shadow=0.15, outline=0.4, ow=mw(0.007, 0.004))
    cv.shape(cm, leaf, bevel=s * 0.12, depth=1.2, gloss=0.2, shadow=0.2, outline=0.45, ow=mw(0.007, 0.004))


def trees_layer(cv, specs, seed=0, haze=None, ol=0.35, rim=0.12):
    """Many small trees in ONE colour layer. specs = [(x, base, s, kind, leaf), ...] with kind in round / pine / larch."""
    rng = np.random.default_rng(seed)
    im, d = layer()
    for (x, b, s, kind, leaf) in specs:
        lc = c255(mix(leaf, '#000000', 0.12 * rng.random()))
        tc = c255('#4a3424')
        if kind == 'pine' or kind == 'larch':
            d.rectangle([P2(x - s * 0.03, b - s * 0.3), P2(x + s * 0.03, b)], fill=tc)
            w_ = 0.28 if kind == 'pine' else 0.2
            d.polygon([P2(x - s * w_, b - s * 0.12), P2(x, b - s * 1.0), P2(x + s * w_, b - s * 0.12)], fill=lc)
        else:
            d.rectangle([P2(x - s * 0.04, b - s * 0.45), P2(x + s * 0.04, b)], fill=tc)
            for (u, v, r) in ((0, 0.7, 0.3), (-0.18, 0.52, 0.2), (0.18, 0.55, 0.21)):
                d.ellipse([P2(x + u * s - r * s, b - v * s - r * s * 0.9), P2(x + u * s + r * s, b - v * s + r * s * 0.9)], fill=lc)
    return layer_over(cv, im, ol=ol, rim=rim, haze=haze)


# ============================================================== scenes
# (the scenes of batch DG and DC follow; see the sections below)

def leafm(path, wmax, soft=0.6, power=0.7):
    """Leaf-shaped ribbon along a path: pointed at both ends, wmax wide in the middle."""
    n = len(path)
    left, right = [], []
    for i, (x, y) in enumerate(path):
        a = path[max(0, i - 1)]
        b = path[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        w = wmax * math.sin(math.pi * i / (n - 1)) ** power / 2
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    return poly(left + right[::-1], soft)


def mars_sky(cv, horizon=0.6, top='#a9c4dc', mid='#e8c79a', low='#e0a070', clouds=0.0):
    """Sky of a half-terraformed Mars: pale blue overhead turning butterscotch towards the horizon."""
    t = np.clip(YN / max(horizon, 1e-3), 0, 1)[..., None]
    col = C(top) * (1 - t) ** 1.6 + C(mid) * (1 - (1 - t) ** 1.6) * (1 - t ** 4) + C(low) * t ** 4
    cv.fill(np.clip(col, 0, 1))
    if clouds:
        n = noise(cv.rng, 4, 3)
        cv.over('#fff6ea', np.clip((n - 0.56) * 2.6, 0, 1) * clouds * np.clip(1.1 - YN / horizon, 0, 1))


def ground(cv, y0, top, bottom, rough=0.3, scale=14):
    m = band(y0, 1.05, 1.0)
    g = vgrad(top, bottom, y0, 1.0)
    n = noise(cv.rng, scale, 3)
    cv.over(np.clip(g * (1 - rough / 2 + rough * n[..., None]), 0, 1), m)
    return m


# ============================================================== DG - technologies
def ground(cv, y0, top, bottom, rough=0.3, scale=14):  # noqa: F811  (December 2026: the older one above stays as reference)
    return KS.free_ground(cv, y0, top, bottom, rough, scale)


@reg('icon', 'DG')
def hz_tech_artificial_magnetospheres():
    cv = Canvas(81001)
    cv.fill(rgrad(0.40, 0.50, 0.95, '#1d3566', '#050a1a'))
    starfield(cv, 14, 0.5, big=0)
    ccx, ccy = 0.33, 0.52
    mx, my, mr = 0.715, 0.52, 0.095

    def loop(L, side, sx, n=70):
        pts = []
        for i in range(n + 1):
            th = math.radians(6 + 168 * i / n)
            r = L * math.sin(th) ** 2
            pts.append((ccx + side * r * math.sin(th) * sx, ccy - r * math.cos(th)))
        return pts
    fls = [loop(L, 1, 1.28) for L in (0.12, 0.21, 0.43)] + [loop(L, -1, 0.72) for L in (0.12, 0.21, 0.31)]
    fm = lines(fls, 0.014)
    cv.glow(fm, '#3a9bff', 0.03, 0.85)
    cv.over('#9fd8ff', fm * 0.95)
    ys = [0.17, 0.30, 0.38, 0.45, 0.59, 0.66, 0.74, 0.87]
    paths = wind_paths(0.06, 0.97, ys, (ccx - 0.02, ccy), 0.22, n=48)
    paths = [[(x, y) for (x, y) in p if 0.07 < y < 0.93] for p in paths]
    wl = lines(paths, 0.008)
    cv.add('#ffcf50', wl * 0.45)
    dots = ells([(x, y, 0.014, 0.014) for p in paths for (x, y) in p[1::5]])
    cv.glow(dots, '#ffb020', 0.016, 0.7)
    cv.over('#ffe680', dots)
    globe(cv, 'mars', mx, my, mr, seed=11, light=(-0.8, -0.3, 0.5), amb=0.12, cap=0.14)
    body = rrect(ccx - 0.048, ccy - 0.115, ccx + 0.048, ccy + 0.115, 0.022)
    cv.glow(body, '#4ab0ff', 0.05, 0.9)
    cv.shape(body, vgrad('#3070d8', '#102a68', ccy - 0.115, ccy + 0.115), bevel=0.03, gloss=0.5, shadow=0.3, outline=0.65)
    wm = lines([((ccx - 0.06, ccy - 0.088 + i * 0.035), (ccx + 0.06, ccy - 0.078 + i * 0.035)) for i in range(6)], 0.013)
    cv.over('#d8f2ff', wm * body * 0.9)
    cv.shape(ells([(ccx, ccy - 0.115, 0.048, 0.016)]), '#a8deff', bevel=0.008, gloss=0.6, shadow=0, outline=0.55)
    return fin(cv, 'azure')


@reg('icon', 'DG')
def hz_tech_volatile_import():
    cv = Canvas(81002)
    cv.fill(rgrad(0.45, 0.40, 0.95, '#1a2c58', '#04081a'))
    starfield(cv, 16, 0.6, big=0)
    pts = bez((0.50, 0.50), (0.90, 0.46), (0.74, 0.78), 26)
    cv.over('#d8e6ff', ells([(x, y, 0.013, 0.013) for (x, y) in pts[3:-2:3]]) * 0.9)
    globe(cv, 'mars', 0.76, 0.81, 0.095, seed=12, light=(-0.6, -0.6, 0.5), amb=0.1)
    # exhaust of the engine, curving away up-left
    ex = bez((0.235, 0.295), (0.15, 0.20), (0.05, 0.15), 20)
    pm = blade(ex, 0.075, 0.01, soft=3.0)
    cv.glow(pm, '#7fc8ff', 0.04, 0.9)
    cv.over('#e8f6ff', pm * 0.85)
    cx, cy = 0.45, 0.47
    cv.glow(ell(cx, cy, 0.17), '#bfe6ff', 0.06, 0.45)
    nm = ells([(cx, cy, 0.17, 0.13), (cx - 0.08, cy - 0.05, 0.10, 0.09), (cx + 0.08, cy + 0.06, 0.11, 0.09), (cx + 0.02, cy - 0.08, 0.09, 0.07)])
    cv.shape(nm, rgrad(cx - 0.08, cy - 0.08, 0.28, '#ffffff', '#9ab8d0'), bevel=0.06, depth=1.3, gloss=0.35, shadow=0.3, outline=0.6)
    fr = np.clip((noise(cv.rng, 30, 3) - 0.5) * 3, 0, 1)
    cv.mul(nm * fr, 0.18)
    # the engine strapped to the comet's flank, nozzle up-left
    P = rotf(0.31, 0.36, -41)
    eng = polys([[P(-0.05, -0.035), P(0.07, -0.035), P(0.07, 0.035), P(-0.05, 0.035)]])
    cv.shape(eng, '#aeb8c4', bevel=0.02, gloss=0.6, shadow=0.3, outline=0.6)
    noz = polys([[P(-0.05, -0.025), P(-0.10, -0.045), P(-0.10, 0.045), P(-0.05, 0.025)]])
    cv.shape(noz, '#5a6470', bevel=0.012, gloss=0.4, shadow=0, outline=0.6)
    cv.shape(lines([(P(0.0, -0.035), P(0.05, -0.07)), (P(0.04, 0.035), P(0.09, 0.0))], 0.012), '#7a8490', bevel=0.004, shadow=0, outline=0.5)
    glowdot(cv, *P(-0.10, 0.0), 0.02, '#bfe8ff', g=2.0, strength=1.0)
    return fin(cv, 'azure')


@reg('icon', 'DG')
def hz_tech_earth_restoration():
    cv = Canvas(81003)
    cv.fill(rgrad(0.5, 0.42, 0.9, '#2a5470', '#0a1626'))
    # the broken chimney below, crumbling away
    cx, base = 0.5, 0.955
    ch = poly([(cx - 0.065, base), (cx - 0.05, 0.80), (cx - 0.02, 0.77), (cx + 0.0, 0.80), (cx + 0.025, 0.76), (cx + 0.05, 0.81), (cx + 0.065, base)])
    cv.shape(ch, '#8c8680', bevel=0.02, gloss=0.2, shadow=0.3, outline=0.6)
    cv.over('#5a5450', lines([((cx - 0.07, 0.835 + i * 0.04), (cx + 0.07, 0.835 + i * 0.04)) for i in range(3)], 0.007) * ch * 0.7)
    bricks = [(0.36, 0.84, 0.022), (0.30, 0.91, 0.018), (0.64, 0.86, 0.02), (0.70, 0.92, 0.016)]
    cv.shape(rects([(x - r, y - r * 0.7, x + r, y + r * 0.7) for (x, y, r) in bricks]), '#9a8a7a', bevel=0.006, shadow=0.2, outline=0.5)
    cv.over('#c8c0b4', ells([(0.42, 0.80, 0.06, 0.025), (0.58, 0.79, 0.05, 0.022)], soft=6.0) * 0.35)
    # the cupped leaves
    L = leafm(bez((0.47, 0.74), (0.12, 0.72), (0.16, 0.28), 30), 0.21)
    R = leafm(bez((0.53, 0.74), (0.88, 0.72), (0.84, 0.28), 30), 0.21)
    cv.shape(L, hgrad('#2f8a3a', '#6ac850', 0.1, 0.5), bevel=0.04, gloss=0.4, shadow=0.35, outline=0.6)
    cv.shape(R, hgrad('#6ac850', '#2f8a3a', 0.5, 0.9), bevel=0.04, gloss=0.4, shadow=0.35, outline=0.6)
    cv.mul(lines([bez((0.47, 0.735), (0.17, 0.70), (0.17, 0.31), 20), bez((0.53, 0.735), (0.83, 0.70), (0.83, 0.31), 20)], 0.01), 0.35)
    globe(cv, 'earth', 0.5, 0.46, 0.185, seed=31, light=(-0.6, -0.6, 0.55), amb=0.12, land=0.36, cloud=0.35)
    return fin(cv, 'azure')


@reg('icon', 'DG')
def hz_tech_guided_succession():
    cv = Canvas(81004)
    cv.fill(vgrad('#cfe0ee', '#f2dcc2', 0.0, 0.7))
    ground(cv, 0.70, '#c0663e', '#7a3418', rough=0.35)
    cv.mul(ells([(0.24, 0.79, 0.12, 0.025), (0.50, 0.79, 0.13, 0.025), (0.78, 0.80, 0.12, 0.025)], soft=4.0), 0.3)
    # 1 - a stone crusted with lichen
    st = ells([(0.23, 0.74, 0.11, 0.065), (0.20, 0.71, 0.06, 0.05)])
    cv.shape(st, '#8a7064', bevel=0.03, gloss=0.2, shadow=0.3, outline=0.6)
    rng = np.random.default_rng(4)
    li = ells([(0.23 + (rng.random() - 0.5) * 0.15, 0.715 + (rng.random() - 0.5) * 0.07, 0.022 + 0.015 * rng.random(), 0.016) for _ in range(9)])
    cv.over('#e8b030', li * st * 0.95)
    li2 = ells([(0.23 + (rng.random() - 0.5) * 0.14, 0.73 + (rng.random() - 0.5) * 0.06, 0.016, 0.012) for _ in range(6)])
    cv.over('#a8c070', li2 * st * 0.95)
    # 2 - a tuft of moss and grass
    cv.shape(ells([(0.50, 0.76, 0.11, 0.05), (0.46, 0.74, 0.06, 0.04), (0.55, 0.745, 0.06, 0.04)]), '#5a8a32', bevel=0.025, gloss=0.25, shadow=0.3, outline=0.6)
    gb = Z()
    for (x, h, lean) in ((0.42, 0.14, -0.05), (0.46, 0.20, -0.02), (0.50, 0.24, 0.0), (0.54, 0.19, 0.03), (0.58, 0.13, 0.06)):
        gb = union(gb, blade(bez((x, 0.75), (x, 0.75 - h * 0.6), (x + lean, 0.75 - h), 10), 0.03, 0.002))
    cv.shape(gb, '#7ab848', bevel=0.008, gloss=0.3, shadow=0.15, outline=0.55)
    # 3 - a young tree
    cv.shape(blade([(0.78, 0.77), (0.78, 0.55), (0.775, 0.40)], 0.045, 0.025), '#6a4a30', bevel=0.01, shadow=0.25, outline=0.6)
    cv.shape(lines([((0.78, 0.52), (0.84, 0.44))], 0.018), '#6a4a30', bevel=0.004, shadow=0, outline=0.5)
    crown = ells([(0.78, 0.29, 0.13, 0.12), (0.69, 0.36, 0.08, 0.07), (0.87, 0.35, 0.08, 0.075), (0.78, 0.39, 0.09, 0.06)])
    cv.shape(crown, '#3f8a34', bevel=0.04, depth=1.2, gloss=0.3, shadow=0.3, outline=0.6)
    return fin(cv, 'azure')


# ============================================================== DG - granted markers and the Covenant
@reg('icon', 'DG')
def hz_garden_green_mars():
    cv = Canvas(81005)
    cv.fill(vgrad('#020308', '#0b0e20'))
    starfield(cv, 30, 0.8, big=1)
    cx, cy, r = 0.5, 0.52, 0.37
    globe(cv, 'mars_green', cx, cy, r, seed=21, green=0.27, lakes=0.035, focus=(0.42, 0.47), fk=1.4,
          light=(-0.6, -0.5, 0.6), amb=0.07, tilt=10, cap=0.08)
    lk = ells([(0.42, 0.47, 0.048, 0.034), (0.45, 0.49, 0.03, 0.026), (0.40, 0.49, 0.025, 0.02)])
    cv.over('#2f6ab0', lk * 0.95)
    cv.add('#9ad0ff', np.clip(lk - shift(lk, 0.004, 0.005), 0, 1) * 0.5)
    return fin(cv, 'silver')


@reg('icon', 'DG')
def hz_garden_living_worlds():
    cv = Canvas(81006)
    cv.fill(rgrad(0.5, 0.45, 0.9, '#121a38', '#03050c'))
    starfield(cv, 26, 0.7, big=1)
    cv.add('#e8c870', arc(0.5, 1.05, 0.55, 0.62, 200, 340, 0.008) * 0.45)
    sun = dict(light=(-0.8, -0.35, 0.5), amb=0.1)
    globe(cv, 'mars_green', 0.21, 0.58, 0.13, seed=61, green=0.38, lakes=0.07, atmo='#7fc8ff', cap=0.14, **sun)
    rng = np.random.default_rng(62)
    vc = banded_field(rng, 0.5, 0.44, 0.135, ['#fff2c0', '#f2d890', '#fff0b8', '#e8c878', '#fbe8b0'], tilt=10, green=0.22)
    orb(cv, 0.5, 0.44, 0.135, vc, atmo='#7fc8ff', **sun)
    mc = moon_field(np.random.default_rng(63), 0.79, 0.58, 0.13, green=0.3)
    orb(cv, 0.79, 0.58, 0.13, np.clip(mc * 1.25, 0, 1), atmo='#7fc8ff', **sun)
    return fin(cv, 'silver')


@reg('icon', 'DG')
def hz_gardeners_covenant():
    cv = Canvas(81007)
    K.interior(cv, '#1e1a14', '#5a4630', 0.5, 0.42)
    # ribbon in the colours of the Earth, Mars and the Moon hanging below the book
    for i, (dx, c) in enumerate(((-0.035, '#2f6fc0'), (0.0, '#b5532c'), (0.035, '#c8ccd4'))):
        x = 0.5 + dx
        rb = poly([(x - 0.016, 0.66), (x + 0.016, 0.66), (x + 0.02 + dx * 0.6, 0.90), (x + dx * 0.6, 0.86), (x - 0.02 + dx * 0.6, 0.90)])
        cv.shape(rb, c, bevel=0.008, gloss=0.4, shadow=0.3, outline=0.55)
    X.book(cv, 0.5, 0.48, 0.80, cover='#2f5a2a', pages='#f3e8cc')
    lf = leafm(bez((0.30, 0.62), (0.46, 0.36), (0.74, 0.30), 30), 0.17)
    cv.shape(lf, hgrad('#3f9a3a', '#7ac850', 0.3, 0.75), bevel=0.03, gloss=0.35, shadow=0.35, outline=0.6)
    vein = lines([bez((0.31, 0.61), (0.47, 0.37), (0.73, 0.305), 16)] + [((0.40 + 0.07 * k, 0.49 - 0.05 * k), (0.42 + 0.07 * k, 0.43 - 0.05 * k)) for k in range(4)], 0.008)
    cv.over('#2a6a24', vein * lf * 0.7)
    return fin(cv, 'steel')


# ============================================================== DG - ordinary buildings
def _aurora(cv, rng, y0, amp, h, cols=('#5aff9a', '#b070ff'), k=0.8, freq=7.0):
    ph = rng.random() * 6.28
    yb = y0 + amp * np.sin(XN * freq + ph) + amp * 0.5 * np.sin(XN * freq * 2.3 + ph * 1.7)
    above = np.clip((yb - YN) / h, 0, 1)
    edge = np.clip((yb - YN) / 0.012 + 1, 0, 1)
    streak = np.repeat(ndi.gaussian_filter(rng.random((1, W)).astype(np.float32), (0, 3 * U / 384.0)), H, 0)
    streak = np.clip((streak - 0.35) * 3.5, 0.15, 1)
    lo = (1 - above) ** 2.2 * edge * streak
    hi = np.clip(1 - np.abs(above - 0.55) / 0.45, 0, 1) * edge * streak * (above > 0)
    cv.add(cols[0], lo * k)
    cv.add(cols[1], hi * k * 0.7)


@reg('icon', 'DG')
def hz_aurora_watch_station():
    cv = Canvas(81008)
    cv.fill(vgrad('#04050e', '#1c1430', 0.0, 0.76))
    starfield(cv, 40, 0.7, big=1)
    rng = np.random.default_rng(8)
    _aurora(cv, rng, 0.50, 0.05, 0.36, k=0.85, freq=6.0)
    _aurora(cv, rng, 0.33, 0.04, 0.24, cols=('#4af0a0', '#d080ff'), k=0.55, freq=9.0)
    ground(cv, 0.76, '#6a3220', '#2a120a', rough=0.35)
    cv.add('#40ff90', band(0.76, 0.86) * np.clip(1 - (YN - 0.76) / 0.1, 0, 1) * 0.10)
    K.mast(cv, 0.80, 0.82, 0.42, col='#c8ccd2', beacon='#ff5a4a')
    cv.shape(rect(0.74, 0.79, 0.86, 0.83), '#7a8088', bevel=0.008, shadow=0.3, outline=0.55)
    bx, by = 0.40, 0.84
    cv.shape(rect(bx - 0.17, by - 0.13, bx + 0.17, by), '#d8d4cc', bevel=0.02, gloss=0.3, shadow=0.35, outline=0.6)
    dm = ell(bx, by - 0.13, 0.15, 0.15) * band(-1, by - 0.128)
    cv.shape(dm, '#eeeae4', bevel=0.05, depth=1.4, gloss=0.6, shadow=0.2, outline=0.6)
    cv.shape(rect(bx - 0.025, by - 0.27, bx + 0.025, by - 0.14) * dm, '#1a1824', bevel=0.004, shadow=0, outline=0.3)
    cv.add('#7affb0', np.clip(dm - shift(dm, -0.006, 0.008), 0, 1) * 0.35)
    cv.shape(rect(bx + 0.06, by - 0.08, bx + 0.12, by), '#ffd88a', bevel=0.004, gloss=0.5, shadow=0, outline=0.5)
    cv.glow(rect(bx + 0.06, by - 0.08, bx + 0.12, by), '#ffd070', 0.03, 0.6)
    return fin(cv, 'copper')


@reg('icon', 'DG')
def hz_mini_magnetosphere_canopy():
    cv = Canvas(81009)
    K.surface(cv, 'moon', 0.70)
    bub = ell(0.5, 0.83, 0.42, 0.44) * band(-1, 0.83)
    # solar wind falling from above, split by the bubble
    paths = []
    for (k, a0) in ((0.035, 200), (0.085, 218), (0.135, 236), (0.185, 254)):
        rx, ry = 0.42 + k, 0.44 + k
        arcp = [(0.5 + rx * math.cos(math.radians(a)), 0.83 + ry * math.sin(math.radians(a))) for a in np.linspace(a0, 350, 34)]
        sx, sy = arcp[0]
        lead = [(sx - 0.5 * t * 0.82, sy - 0.5 * t * 0.57) for t in np.linspace(1, 0, 10)][:-1]
        paths.append([(x, y) for (x, y) in lead + arcp if 0.06 < x < 0.94 and 0.06 < y < 0.94])
    dots = ells([(x, y, 0.012, 0.012) for p in paths for (x, y) in p[1::4]])
    cv.add('#ffcf50', lines([p for p in paths if len(p) > 1], 0.006) * 0.35)
    cv.glow(dots, '#ffb020', 0.014, 0.6)
    cv.over('#ffe680', dots * (1 - bub))
    cv.add('#4aa8ff', bub * 0.12)
    cv.glow(ring(0.5, 0.83, 0.42, 0.44, 0.01) * band(-1, 0.83), '#5ab8ff', 0.02, 0.8)
    cv.add('#bfe6ff', ring(0.5, 0.83, 0.42, 0.44, 0.008) * band(-1, 0.83) * 0.6)
    for (x, r) in ((0.33, 0.085), (0.67, 0.09), (0.5, 0.14)):
        d = ell(x, 0.84, r, r * 0.9) * band(-1, 0.84)
        cv.shape(d, '#a4a8ae', bevel=r * 0.4, depth=1.4, gloss=0.5, shadow=0.35, outline=0.6)
        cv.add('#ffe9a0', rects([(x - r * 0.4 + i * r * 0.32, 0.84 - r * 0.32, x - r * 0.3 + i * r * 0.32, 0.84 - r * 0.18) for i in range(3)]) * 0.9)
    cv.shape(rect(0.16, 0.835, 0.84, 0.86), '#6a6e74', bevel=0.008, shadow=0.2, outline=0.5)
    for x in (0.12, 0.88):
        cv.shape(poly([(x - 0.025, 0.88), (x - 0.01, 0.50), (x + 0.01, 0.50), (x + 0.025, 0.88)]), '#8a9098', bevel=0.01, shadow=0.3, outline=0.6)
        co = ring(x, 0.48, 0.07, 0.03, 0.022)
        cv.glow(co, '#4ab0ff', 0.03, 0.9)
        cv.shape(co, '#3a7ad0', bevel=0.012, gloss=0.6, shadow=0, outline=0.6)
    return fin(cv, 'steel')


@reg('icon', 'DG')
def hz_comet_steering_station():
    cv = Canvas(81010)
    cv.fill(vgrad('#020410', '#0e1630', 0.0, 0.74))
    starfield(cv, 36, 0.8, big=1)
    globe(cv, 'saturn', 0.13, 0.17, 0.075, seed=5, light=(0.8, 0.2, 0.4), amb=0.03)
    # the comet and its planned path
    cx, cy = 0.80, 0.17
    tail = blade(bez((cx, cy), (cx + 0.06, cy - 0.06), (cx + 0.16, cy - 0.10), 12), 0.07, 0.02, soft=4.0)
    cv.add('#cfe8ff', tail * 0.6)
    glowdot(cv, cx, cy, 0.022, '#e8f6ff', g=2.5, strength=1.0)
    pts = bez((cx - 0.03, cy + 0.02), (0.50, 0.12), (0.26, 0.46), 30)
    cv.add('#ffd27a', ells([(x, y, 0.011, 0.011) for (x, y) in pts[3::3]]) * 0.9)
    ground(cv, 0.74, '#d6e0e6', '#7a8a96', rough=0.3, scale=18)
    cv.over('#8aa0b0', lines([((0.0, 0.83), (0.3, 0.80), (0.5, 0.86)), ((0.6, 0.92), (0.9, 0.88), (1.0, 0.90))], 0.006) * 0.5)
    # control tower
    tx = 0.30
    cv.shape(poly([(tx - 0.05, 0.90), (tx - 0.025, 0.46), (tx + 0.025, 0.46), (tx + 0.05, 0.90)]), '#b8c0c8', bevel=0.02, gloss=0.4, shadow=0.35, outline=0.6)
    cab = poly([(tx - 0.09, 0.40), (tx + 0.09, 0.40), (tx + 0.065, 0.48), (tx - 0.065, 0.48)])
    cv.shape(cab, '#9aa4ae', bevel=0.015, gloss=0.4, shadow=0.2, outline=0.6)
    cv.shape(poly([(tx - 0.08, 0.415), (tx + 0.08, 0.415), (tx + 0.064, 0.455), (tx - 0.064, 0.455)]), '#ffd98a', bevel=0.004, gloss=0.6, shadow=0, outline=0.4)
    cv.shape(rect(tx - 0.07, 0.37, tx + 0.07, 0.40), '#6a747e', bevel=0.006, shadow=0, outline=0.5)
    cv.shape(rect(tx - 0.004, 0.27, tx + 0.004, 0.37), '#c8ccd2', bevel=0, shadow=0, outline=0.4)
    glowdot(cv, tx, 0.27, 0.012, '#ff5a4a', g=2.5)
    # long-range dish aimed at the comet
    X.dish(cv, 0.68, 0.90, 0.44, col='#eef2f6', ang=30)
    return fin(cv, 'copper')


@reg('icon', 'DG')
def hz_ice_receiving_basin():
    cv = Canvas(81011)
    mars_sky(cv, 0.50, top='#c8a07a', mid='#e8c08a', low='#e0a070')
    ground(cv, 0.50, '#c06a40', '#6a2a14', rough=0.35)
    # a block of ice coming down
    tr = blade(bez((0.06, 0.06), (0.14, 0.12), (0.22, 0.22), 10), 0.01, 0.05, soft=3.0)
    cv.add('#ffd0a0', tr * 0.6)
    glowdot(cv, 0.22, 0.22, 0.02, '#fff0d8', g=2.2)
    # the domed city at the end of the pipeline
    K.dome_hab(cv, 0.84, 0.56, 0.22, inner='#4f8a4a')
    pl = lines([((0.70, 0.66), (0.77, 0.60), (0.80, 0.57))], 0.024)
    cv.shape(pl, '#9aa4ae', bevel=0.008, gloss=0.5, shadow=0.3, outline=0.55)
    cv.shape(rects([(0.725, 0.63, 0.735, 0.67), (0.765, 0.60, 0.775, 0.64)]), '#5a6068', bevel=0, shadow=0.2, outline=0.4)
    # the crater: rim, inner wall, meltwater
    cx, cy = 0.42, 0.72
    rimm = ell(cx, cy, 0.38, 0.17)
    cv.shape(rimm, '#c47448', bevel=0.04, gloss=0.2, shadow=0.35, outline=0.55)
    inner = ell(cx, cy + 0.01, 0.31, 0.13)
    cv.shape(inner, vgrad('#4a1c0c', '#8a3a1c', cy - 0.12, cy + 0.12), bevel=0.03, depth=-1.0, gloss=0.0, shadow=0, outline=0.4)
    wat = ell(cx, cy + 0.025, 0.27, 0.10)
    cv.over(vgrad('#6ab0e0', '#1f5a96', cy - 0.08, cy + 0.12), wat)
    cv.add('#ffffff', wat * np.clip((noise(cv.rng, 30, 2) - 0.6) * 3, 0, 1) * 0.35)
    ice = [(0.22, 0.77, 0.05), (0.30, 0.81, 0.04), (0.58, 0.80, 0.045), (0.47, 0.83, 0.035)]
    for (x, y, s) in ice:
        cv.over('#ffffff', ell(x + 0.02, y - 0.10, s * 1.1, s * 1.6, soft=8.0) * 0.4)
    im = polys([[(x - s, y), (x - s * 0.7, y - s * 0.8), (x + s * 0.3, y - s), (x + s, y - s * 0.4), (x + s * 0.8, y + s * 0.2)] for (x, y, s) in ice])
    cv.shape(im, rgrad(0.3, 0.7, 0.4, '#ffffff', '#a8d8f0'), bevel=0.015, gloss=0.6, shadow=0.25, outline=0.55)
    return fin(cv, 'copper')


@reg('icon', 'DG')
def hz_nitrogen_export_works():
    cv = Canvas(81012)
    cv.fill(vgrad('#c08a2c', '#f6e2a0', 0.0, 0.7))
    n = noise(cv.rng, 4, 3)
    cv.over('#fff2c0', np.clip((n - 0.55) * 2.5, 0, 1) * 0.4 * (YN < 0.6))
    # the tanker rocket rising from the deck
    rx = 0.66
    pl = blade([(rx, 0.47), (rx, 0.58), (rx + 0.01, 0.66)], 0.03, 0.12, soft=3.0)
    cv.glow(pl, '#ffb040', 0.04, 0.8)
    cv.over('#fff4d0', pl * 0.9)
    K.rocket(cv, rx, 0.47, 0.36, col='#f4f4f0', trim='#3f7ad0')
    # the floating works: a lens hull with a deck of tanks
    hull = ell(0.48, 0.68, 0.40, 0.11)
    cv.shape(hull, '#ece2cc', bevel=0.05, depth=1.4, gloss=0.5, shadow=0.3, outline=0.6)
    cv.shape(rect(0.14, 0.565, 0.82, 0.61), '#8a949e', bevel=0.012, gloss=0.4, shadow=0.3, outline=0.6)
    for (x, r) in ((0.22, 0.06), (0.34, 0.07), (0.46, 0.06)):
        cv.shape(ell(x, 0.53, r, r * 0.9), '#dfe6ee', bevel=r * 0.5, depth=1.5, gloss=0.6, shadow=0.25, outline=0.6)
        cv.over('#3f7ad0', band(0.52, 0.535) * ell(x, 0.53, r, r * 0.9) * 0.8)
    cv.shape(rect(0.53, 0.34, 0.57, 0.57), '#aab4be', bevel=0.012, gloss=0.4, shadow=0.25, outline=0.6)
    cv.shape(rect(0.60, 0.54, 0.74, 0.57), '#5a646e', bevel=0.006, shadow=0, outline=0.5)
    # cloud deck covering the lower hull
    for i in range(3):
        yb = 0.72 + i * 0.09
        prof = yb + (noise(cv.rng, 3 + i, 2)[0, :] - 0.5) * 0.08
        m = ndi.gaussian_filter((YN >= prof[None, :]).astype(np.float32), 3.0)
        cv.over(mix('#f6e2a0', '#c89a3a', 0.2 + i * 0.22), m * 0.92)
    return fin(cv, 'copper')


@reg('icon', 'DG')
def hz_brownfield_reclamation_office():
    cv = Canvas(81013)
    K.sky(cv, 'day', ground='#5a8a3a', horizon=0.86, clouds=0.3)
    rust = '#8e4a2a'
    # hot-blast stoves at the right
    for x in (0.64, 0.78):
        st = union(rect(x - 0.055, 0.42, x + 0.055, 0.88), ell(x, 0.42, 0.055, 0.05))
        cv.shape(st, hgrad('#a85a34', '#5a2a16', x - 0.06, x + 0.06), bevel=0.03, gloss=0.2, shadow=0.3, outline=0.6)
    # the furnace shell and its downcomer
    sh = poly([(0.24, 0.88), (0.29, 0.50), (0.32, 0.30), (0.44, 0.30), (0.47, 0.50), (0.52, 0.88)])
    cv.shape(sh, hgrad('#b06038', '#5a2814', 0.24, 0.52), bevel=0.03, gloss=0.2, shadow=0.35, outline=0.6)
    cv.shape(rect(0.25, 0.56, 0.51, 0.60), '#6a3018', bevel=0.008, shadow=0.15, outline=0.5)
    dc = lines([((0.42, 0.30), (0.56, 0.22), (0.64, 0.30), (0.64, 0.38))], 0.035)
    cv.shape(dc, '#7a3a1c', bevel=0.01, gloss=0.3, shadow=0.25, outline=0.6)
    cv.shape(rect(0.33, 0.20, 0.43, 0.31), '#7a3a1c', bevel=0.01, shadow=0.2, outline=0.6)
    cv.mul(sh * np.clip((noise(cv.rng, 25, 3) - 0.45) * 2.5, 0, 1), 0.3)
    # vines climbing everything
    vn = np.clip((noise(cv.rng, 22, 4) - 0.42) * 4, 0, 1) * np.clip((YN - 0.30) / 0.5, 0, 1) ** 0.7
    allm = union(sh, rect(0.585, 0.42, 0.835, 0.88))
    vm = vn * allm
    cv.over('#3f8a2c', vm * 0.95)
    cv.over('#6ab844', vm * np.clip((noise(cv.rng, 60, 2) - 0.55) * 4, 0, 1) * 0.8)
    # the tree on top
    tree_round(cv, 0.38, 0.21, 0.22, leaf='#4a9a38')
    # a climber on the stove with a rope
    cv.over('#f0f0f0', line([(0.78, 0.37), (0.75, 0.56)], 0.005) * 0.9)
    person(cv, 0.745, 0.66, 0.11, d=-1, body='#e8402a', legs='#2a3a5a', skin='#c89a74', hair='#3a2a1a', arm=160, arm2=120, sh=0.2)
    return fin(cv, 'steel')


def salmon(cv, cx, cy, s, ang=25, d=1):
    """A leaping salmon: silver body, rosy flank, dark back, forked tail; ang = tilt (deg CCW)."""
    P = rotf(cx, cy, ang * d)
    T = lambda u, v: P(d * u * s, v * s)
    bodyp = [T(0.5, 0.0), T(0.38, -0.09), T(0.1, -0.13), T(-0.2, -0.10), T(-0.42, -0.04), T(-0.42, 0.04), T(-0.2, 0.09), T(0.1, 0.12), T(0.38, 0.08)]
    body = poly(bodyp)
    tail = poly([T(-0.40, 0.0), T(-0.62, -0.13), T(-0.56, 0.0), T(-0.62, 0.13)])
    fins = poly([T(0.0, -0.12), T(-0.06, -0.22), T(-0.14, -0.11)])
    cv.shape(union(tail, fins), '#7a8a96', bevel=0.006, gloss=0.3, shadow=0.25, outline=0.6)
    cv.shape(body, '#d8e0e8', bevel=s * 0.08, gloss=0.6, shadow=0.3, outline=0.6)
    cv.over('#4a5a6a', poly([T(0.38, -0.07), T(0.1, -0.13), T(-0.2, -0.10), T(-0.42, -0.04), T(-0.1, -0.05), T(0.3, -0.03)]) * 0.7)
    cv.over('#e07a7a', poly([T(0.3, 0.02), T(0.0, 0.0), T(-0.3, 0.02), T(-0.1, 0.06), T(0.2, 0.06)]) * 0.55)
    cv.over('#101418', ell(*T(0.36, -0.03), s * 0.022) * 0.95)


@reg('icon', 'DG')
def hz_river_restoration_authority():
    cv = Canvas(81014)
    K.sky(cv, 'day', horizon=0.46, clouds=0.3)
    K.hills(cv, 0.40, '#5a7a5a', 0.04)
    specs = []
    rng = np.random.default_rng(14)
    for i in range(30):
        x = XMIN + (XMAX - XMIN) * rng.random()
        y = 0.43 + 0.10 * rng.random()
        specs.append((x, y, 0.09 + 0.5 * (y - 0.43), 'pine', '#2f5a32'))
    specs.sort(key=lambda t: t[1])
    cv.over('#4f7a3a', band(0.44, 1.05))
    trees_layer(cv, specs, seed=3)
    riv = poly([(0.36, 0.60), (0.64, 0.60), (0.98, 1.02), (0.02, 1.02)])
    cv.over(vgrad('#7ab8e0', '#1f5a8a', 0.58, 1.0), riv)
    cv.add('#ffffff', riv * np.clip((noise(cv.rng, 26, 2) - 0.58) * 3, 0, 1) * 0.5)
    # the broken dam across the valley
    dl = poly([(0.06, 0.42), (0.40, 0.42), (0.42, 0.47), (0.38, 0.52), (0.41, 0.60), (0.06, 0.62)])
    dr = poly([(0.60, 0.44), (0.64, 0.42), (0.94, 0.42), (0.94, 0.62), (0.60, 0.60), (0.63, 0.53)])
    for m in (dl, dr):
        cv.shape(m, vgrad('#c8c4bc', '#8a8680', 0.42, 0.62), bevel=0.02, gloss=0.2, shadow=0.35, outline=0.6)
        cv.mul(m * np.clip((noise(cv.rng, 30, 2) - 0.5) * 2, 0, 1), 0.2)
    cv.shape(rects([(0.43, 0.56, 0.47, 0.60), (0.55, 0.57, 0.59, 0.61)]), '#a8a49c', bevel=0.006, shadow=0.2, outline=0.5)
    cv.over('#ffffff', poly([(0.42, 0.52), (0.60, 0.52), (0.64, 0.66), (0.38, 0.66)], soft=3.0) * 0.55)
    trees_layer(cv, [(0.06, 0.84, 0.36, 'pine', '#2a5230'), (0.16, 0.74, 0.24, 'pine', '#2f5a32'), (0.86, 0.76, 0.26, 'pine', '#2f5a32'),
                     (0.95, 0.88, 0.38, 'pine', '#2a5230')], seed=4)
    salmon(cv, 0.52, 0.72, 0.36, ang=28, d=1)
    cv.add('#ffffff', ells([(0.33, 0.84, 0.012, 0.012), (0.38, 0.80, 0.01, 0.01), (0.36, 0.87, 0.008, 0.008), (0.72, 0.70, 0.01, 0.01)]) * 0.9)
    cv.over('#ffffff', ell(0.36, 0.90, 0.09, 0.02, soft=3.0) * 0.6)
    return fin(cv, 'steel')


@reg('icon', 'DG')
def hz_succession_survey_station():
    cv = Canvas(81015)
    mars_sky(cv, 0.42)
    hz = 0.42
    ground(cv, hz, '#b8704a', '#7a3a1e', rough=0.25)
    gn = np.clip((noise(cv.rng, 7, 3) - 0.45) * 3, 0, 1) * band(hz, 1.05)
    cv.over('#6a9a40', gn * 0.8)
    # perspective grid of plots with white posts
    vp = (0.5, 0.20)
    ys = [0.56, 0.66, 0.80, 1.0]
    xs = [-0.6, -0.2, 0.2, 0.6]
    def gp(u, y):
        t = (y - vp[1]) / (1.0 - vp[1])
        return (vp[0] + u * t, y)
    plots = []
    for j in range(3):
        for i in range(3):
            q = [gp(xs[i], ys[j]), gp(xs[i + 1], ys[j]), gp(xs[i + 1], ys[j + 1]), gp(xs[i], ys[j + 1])]
            plots.append(((i + j) % 2, q))
    cv.over('#5aa03a', polys([q for k, q in plots if k == 0]) * 0.55)
    cv.over('#b0502a', polys([q for k, q in plots if k == 1]) * 0.45)
    gl = [(gp(u, ys[0]), gp(u, ys[-1])) for u in xs] + [(gp(xs[0], y), gp(xs[-1], y)) for y in ys]
    cv.over('#f4f0e8', lines(gl, 0.006) * 0.85)
    posts = []
    for y in ys[:-1]:
        for u in xs:
            p = gp(u, y)
            hh = 0.05 * (y - vp[1]) / 0.8
            posts.append((p[0] - 0.006, p[1] - hh, p[0] + 0.006, p[1] + 0.004))
    cv.shape(rects(posts), '#ffffff', bevel=0.003, shadow=0.25, outline=0.5)
    # the field hut
    hx, hb = 0.18, 0.52
    cv.shape(union(rect(hx - 0.10, hb - 0.09, hx + 0.10, hb), ell(hx, hb - 0.09, 0.10, 0.04)), '#eeeae2', bevel=0.02, gloss=0.4, shadow=0.35, outline=0.6)
    cv.shape(ell(hx - 0.04, hb - 0.055, 0.02), '#4a7ab0', bevel=0.006, gloss=0.6, shadow=0, outline=0.5)
    cv.shape(rect(hx + 0.03, hb - 0.07, hx + 0.07, hb), '#5a6470', bevel=0.004, shadow=0, outline=0.4)
    # the scientist kneeling with a soil corer
    kx, kb, s = 0.70, 0.90, 0.36
    leg = lines([((kx - 0.02, kb - s * 0.32), (kx + 0.06, kb - s * 0.32), (kx + 0.07, kb - 0.005)), ((kx - 0.02, kb - s * 0.30), (kx - 0.11, kb - 0.01), (kx - 0.20, kb - 0.005))], s * 0.09)
    cv.shape(leg, '#3a4a5a', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.6)
    tor = poly([(kx - 0.05, kb - s * 0.30), (kx + 0.03, kb - s * 0.30), (kx + 0.07, kb - s * 0.68), (kx - 0.03, kb - s * 0.72)])
    cv.shape(tor, '#e8e4dc', bevel=0.012, gloss=0.3, shadow=0.25, outline=0.6)
    cv.shape(rect(kx + 0.115, kb - s * 0.62, kx + 0.13, kb + 0.01), '#9aa4ae', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.55)
    cv.shape(rect(kx + 0.09, kb - s * 0.64, kx + 0.155, kb - s * 0.60), '#e0502a', bevel=0.004, shadow=0, outline=0.5)
    cv.shape(lines([((kx + 0.04, kb - s * 0.66), (kx + 0.10, kb - s * 0.62))], s * 0.07), '#e8e4dc', bevel=0.004, shadow=0, outline=0.55)
    cv.shape(ell(kx + 0.11, kb - s * 0.62, s * 0.04), '#c89a74', bevel=0.003, shadow=0, outline=0.4)
    cv.shape(ell(kx + 0.03, kb - s * 0.82, s * 0.095), '#c89a74', bevel=0.006, shadow=0, outline=0.55)
    cv.shape(ell(kx + 0.02, kb - s * 0.86, s * 0.095, s * 0.06) * band(-1, kb - s * 0.84), '#e0502a', bevel=0.004, shadow=0, outline=0.4)
    cv.shape(ell(kx + 0.065, kb - s * 0.79, s * 0.045, s * 0.035), '#5a6470', bevel=0.003, shadow=0, outline=0.4)
    return fin(cv, 'copper')


# ============================================================== DG - stations, wonders, projects (icon + splash)
def crp(pts, n=8):
    """Catmull-Rom spline through the points (open)."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / float(n)
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(P[-2])
    return out


def wblade(path, widths, soft=0.6):
    """Ribbon along a path with a width per point (rivers, plumes)."""
    n = len(path)
    left, right = [], []
    for i, (x, y) in enumerate(path):
        a = path[max(0, i - 1)]
        b = path[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        w = widths[i] / 2
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    return poly(left + right[::-1], soft)


def half_mars(cv, cx, cy, r, seed, light=(-0.7, -0.5, 0.5), lon0=0.6):
    """Model globe of Mars: the western half green with blue lakes, the eastern half red."""
    rng = np.random.default_rng(seed)
    col = mars_field(rng, cx, cy, r, green=0.0, lakes=0.0, cap=0.10, lon0=lon0, tilt=14)
    dt, lat = sph(tex_noise(rng, scale=9, octaves=4), cx, cy, r, lon0, 14)
    g = smooth(0.05, -0.05, (XN - cx) / r + (dt - 0.5) * 0.6)
    gc = C('#4a8a30') * (1 - dt[..., None]) + C('#8cc050') * dt[..., None]
    col = col * (1 - g[..., None]) + gc * g[..., None]
    lk = smooth(0.64, 0.69, dt) * g
    col = col * (1 - lk[..., None]) + C('#3a78c0') * lk[..., None]
    return orb(cv, cx, cy, r, col, light=light, amb=0.1, atmo='#b8dcff', atmo_s=0.5)


def glass_hall(cv, x0, x1, base, h, rh, stone='#ece4d4', bays=8, glow=0.0):
    """Low research building: pale stone facade with tall windows under a ribbed glass roof."""
    top = base - h
    cv.shape(rect(x0, top, x1, base), hgrad(lighten(stone, 0.1), darken(stone, 0.15), x0, x1), bevel=0.012, gloss=0.2, shadow=0.3, outline=0.55, ow=mw(0.008, 0.003))
    bw = (x1 - x0) / bays
    win = rects([(x0 + bw * (i + 0.22), top + h * 0.22, x0 + bw * (i + 0.78), base - h * 0.12) for i in range(bays)])
    cv.over('#3a5a7a', win * 0.9)
    cv.add('#ffe0a0', win * np.clip((YN - top) / h, 0, 1) * (0.25 + glow))
    roof = poly([(x0 + 0.01, top), (x0 + 0.04, top - rh), (x1 - 0.04, top - rh), (x1 - 0.01, top)])
    cv.shape(roof, vgrad('#d8ecf6', '#7aa8c8', top - rh, top), bevel=0.01, gloss=0.6, shadow=0.15, outline=0.5, ow=mw(0.008, 0.003))
    nrib = max(4, int((x1 - x0) / mw(0.08, 0.035)))
    ribs = lines([((x0 + 0.02 + (x1 - x0 - 0.04) * i / nrib, top), (x0 + 0.04 + (x1 - x0 - 0.08) * i / nrib, top - rh)) for i in range(nrib + 1)], mw(0.008, 0.0025))
    cv.over('#4a5a6a', ribs * roof * 0.7)
    cv.add('#ffffff', roof * np.clip((XN - x0) / (x1 - x0) * 3 % 1 - 0.7, 0, 1) * 0.5)


def scientist(cv, x, base, s, d=1, carry='core', body='#f2f0ea', skin=None, hair=None, stride=0.18, seed=0):
    rng = np.random.default_rng(seed)
    skin = skin or SKINS[int(rng.integers(len(SKINS)))]
    hair = hair or HAIRS[int(rng.integers(len(HAIRS)))]
    m, hand, (hx, hy), hr = person(cv, x, base, s, d=d, body=body, legs='#4a5060', skin=skin, hair=hair, arm=(70, 95), arm2=-15,
                                   stride=stride, ow=mw(0.006, 0.003))
    if hand is None:
        return
    if carry == 'core':
        cv.shape(line([(hand[0] - d * s * 0.16, hand[1] + s * 0.02), (hand[0] + d * s * 0.2, hand[1] - s * 0.01)], s * 0.05), '#d8e8f0',
                 bevel=0.002, gloss=0.6, shadow=0.2, outline=0.5, ow=mw(0.006, 0.0025))
        cv.over('#7a4a2a', line([(hand[0] - d * s * 0.12, hand[1] + s * 0.018), (hand[0] + d * s * 0.16, hand[1] - s * 0.006)], s * 0.028) * 0.9)
    else:
        tr = rect(hand[0] - s * 0.14, hand[1] - s * 0.02, hand[0] + s * 0.14, hand[1] + s * 0.04)
        cv.shape(tr, '#3a6a3a', bevel=0.002, shadow=0.2, outline=0.5, ow=mw(0.006, 0.0025))
        cv.over('#7ad04a', ells([(hand[0] - s * 0.1 + i * s * 0.05, hand[1] - s * 0.035, s * 0.022, s * 0.03) for i in range(5)]) * 0.95)


@reg('splash', 'DG')
def hz_garden_institute():
    cv = Canvas(81101)
    hz = 0.66 if ICON else 0.60
    t = np.clip(YN / hz, 0, 1)[..., None]
    cv.fill(np.clip(C('#6a8cc4') * (1 - t) ** 1.3 + C('#f6d6a0') * (1 - (1 - t) ** 1.3), 0, 1))
    if WIDE:
        sun_disc(cv, -0.12, hz - 0.03, 0.045, corona=0.7, reach=4.0, warm='#ffb060')
    n = noise(cv.rng, 4, 3)
    cv.over('#fff0d8', np.clip((n - 0.58) * 2.4, 0, 1) * 0.35 * (YN < hz - 0.1))
    if ICON:
        ground(cv, 0.72, '#7aaa4a', '#3f6a2a', rough=0.2)
        glass_hall(cv, 0.06, 0.94, 0.74, 0.17, 0.08, bays=7, glow=0.2)
        gx, gy, gr = 0.53, 0.46, 0.215
        cv.shape(poly([(gx - 0.07, 0.88), (gx - 0.04, gy + gr * 0.9), (gx + 0.04, gy + gr * 0.9), (gx + 0.07, 0.88)]), '#d8d0c0', bevel=0.02, gloss=0.3, shadow=0.35, outline=0.6)
        cv.shape(rect(gx - 0.10, 0.86, gx + 0.10, 0.91), '#bcb4a4', bevel=0.01, shadow=0.3, outline=0.55)
        rg = ring(gx, gy, gr * 1.12, gr * 0.3, 0.014)
        rg = rot(rg, -14, gx, gy)
        cv.shape(rg * (YN < gy), '#b08a3a', bevel=0.005, gloss=0.5, shadow=0, outline=0.5)
        half_mars(cv, gx, gy, gr, 7)
        cv.shape(rg * (YN >= gy), '#d8b050', bevel=0.005, gloss=0.6, shadow=0.2, outline=0.55)
        return fin(cv, 'silver', 'silver')
    # splash: the campus at dawn
    ground(cv, hz, '#86b456', '#3a6a28', rough=0.15)
    glass_hall(cv, XMIN - 0.05, XMAX + 0.05, hz + 0.02, 0.12, 0.06, bays=22, glow=0.25)
    for sg in (-1, 1):
        xa = 0.5 + sg * 0.62
        xb = 0.5 + sg * 0.80
        wing = poly([(xa, hz + 0.02), (xa, hz - 0.12), (xb, hz - 0.20), (xb, 0.98)]) if False else None
        x0, x1 = (XMIN - 0.05, 0.02) if sg < 0 else (0.98, XMAX + 0.05)
        near, far = (x0, x1) if sg < 0 else (x1, x0)
        face = poly([(near, 0.98), (near, 0.50), (far, hz - 0.11), (far, hz + 0.02)])
        cv.shape(face, hgrad('#efe6d4', '#c8bca4', min(x0, x1), max(x0, x1)), bevel=0.01, gloss=0.2, shadow=0.3, outline=0.5, ow=0.003)
        roofw = poly([(near, 0.50), (near + (far - near) * 0.02, 0.42), (far, hz - 0.15), (far, hz - 0.11)])
        cv.shape(roofw, vgrad('#d8ecf6', '#7aa8c8', 0.42, 0.6), bevel=0.006, gloss=0.6, shadow=0.1, outline=0.5, ow=0.003)
        for i in range(5):
            u0, u1 = 0.08 + i * 0.18, 0.16 + i * 0.18
            xa_, xb_ = near + (far - near) * u0, near + (far - near) * u1
            ya0 = 0.56 + (hz - 0.06 - 0.56) * u0
            yb0 = 0.56 + (hz - 0.06 - 0.56) * u1
            ya1 = 0.92 + (hz - 0.01 - 0.92) * u0
            yb1 = 0.92 + (hz - 0.01 - 0.92) * u1
            if sg < 0 and i in (1, 2):
                continue
            cv.over('#3a5a7a', poly([(xa_, ya0), (xb_, yb0), (xb_, yb1), (xa_, ya1)]) * 0.85)
        if sg < 0:
            # the wall screen with the map of Mars, plots coloured by the life already sown
            u0, u1 = 0.24, 0.58
            xa_, xb_ = near + (far - near) * u0, near + (far - near) * u1
            q = [(xa_, 0.57 + (hz - 0.06 - 0.57) * u0), (xb_, 0.57 + (hz - 0.06 - 0.57) * u1),
                 (xb_, 0.84 + (hz - 0.02 - 0.84) * u1), (xa_, 0.84 + (hz - 0.02 - 0.84) * u0)]
            scr = poly(q)
            cv.shape(scr, '#1a1e26', bevel=0.004, shadow=0.3, outline=0.6, ow=0.003)
            inner = poly([(q[0][0] + 0.01, q[0][1] + 0.015), (q[1][0] - 0.008, q[1][1] + 0.01), (q[2][0] - 0.008, q[2][1] - 0.01), (q[3][0] + 0.01, q[3][1] - 0.015)])
            mp = np.clip(noise(cv.rng, 22, 3), 0, 1)
            mcol = full3('#b8582e') * (0.8 + 0.4 * mp[..., None])
            gg = np.clip((noise(cv.rng, 30, 2) - 0.52) * 6, 0, 1)
            mcol = mcol * (1 - gg[..., None]) + C('#5ac040') * gg[..., None]
            cv.over(mcol, inner)
            cv.over('#f2f0e8', rects([(xa_ + 0.03 + k * 0.045, 0.40, xa_ + 0.031 + k * 0.045, 1.0) for k in range(5)], soft=0.5) * inner * 0.25)
            cv.glow(inner, '#8ad0ff', 0.02, 0.35)
    # paths across the lawn and the globe on its pedestal
    cv.over('#e8dcc4', polys([[(0.47, hz + 0.02), (0.53, hz + 0.02), (0.62, 1.02), (0.38, 1.02)], [(XMIN, 0.84), (XMAX, 0.84), (XMAX, 0.87), (XMIN, 0.87)]]) * 0.9)
    gx, gy, gr = 0.5, 0.42, 0.16
    cv.shape(poly([(gx - 0.05, 0.80), (gx - 0.03, gy + gr * 0.9), (gx + 0.03, gy + gr * 0.9), (gx + 0.05, 0.80)]), '#d8d0c0', bevel=0.012, gloss=0.3, shadow=0.35, outline=0.6, ow=0.003)
    cv.shape(ell(gx, 0.80, 0.09, 0.022), '#bcb4a4', bevel=0.008, shadow=0.3, outline=0.55, ow=0.003)
    rg = rot(ring(gx, gy, gr * 1.12, gr * 0.3, 0.008), -14, gx, gy)
    cv.shape(rg * (YN < gy), '#b08a3a', bevel=0.004, gloss=0.5, shadow=0, outline=0.5, ow=0.003)
    half_mars(cv, gx, gy, gr, 7)
    cv.shape(rg * (YN >= gy), '#d8b050', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.55, ow=0.003)
    cv.add('#ffd8a0', rgrad(-0.1, hz, 0.9, '#ffffff', '#000000')[..., 0:1].repeat(3, -1)[..., 0] * band(0, 1.0) * 0.12)
    for (x, b, s, d, c, sd) in ((0.20, 0.92, 0.20, 1, 'core', 1), (0.30, 0.80, 0.14, 1, 'tray', 2), (0.74, 0.95, 0.21, -1, 'tray', 3),
                                (0.86, 0.80, 0.14, -1, 'core', 4), (1.06, 0.90, 0.18, -1, 'core', 5), (-0.08, 0.86, 0.16, 1, 'tray', 6)):
        scientist(cv, x, b, s, d=d, carry=c, seed=sd)
    return fin(cv, 'silver', 'silver')


def ring_of_hands(cv, cx, cy, r, s, angs, seed=0):
    rng = np.random.default_rng(seed)
    sleeves = ['#3a5a8a', '#b0402a', '#e0a030', '#3a7a4a', '#7a4a8a', '#c8c0b0', '#2a8a9a']
    for i, phi in enumerate(angs):
        d = r + 0.62 * s
        hx, hy = cx + d * math.cos(math.radians(phi)), cy + d * math.sin(math.radians(phi))
        hm, sm = hand_front(hx, hy, s, ang=90 - phi, spread=7, thumb=1 if i % 2 else -1)
        cv.shape(sm, sleeves[i % len(sleeves)], bevel=s * 0.12, gloss=0.25, shadow=0.3, outline=0.6, ow=mw(0.008, 0.003))
        cv.shape(hm, SKINS[(i * 2 + 1) % len(SKINS)], bevel=s * 0.1, gloss=0.3, shadow=0.3, outline=0.6, ow=mw(0.008, 0.003))


@reg('splash', 'DG')
def hz_garden_restoration():
    cv = Canvas(81102)
    if ICON:
        cv.fill(rgrad(0.52, 0.5, 0.85, '#d8eef6', '#5a9ac8'))
        cv.add('#ffffff', ell(0.53, 0.58, 0.32, soft=20.0) * 0.25)
        gx, gy, gr = 0.53, 0.60, 0.21
        globe(cv, 'earth', gx, gy, gr, seed=41, light=(-0.6, -0.6, 0.55), amb=0.15, land=0.42, cloud=0.25)
        tr = blade([(gx, gy - gr + 0.03), (gx - 0.005, gy - gr - 0.06), (gx, gy - gr - 0.12)], 0.045, 0.025)
        cv.shape(tr, '#6a4a2c', bevel=0.012, shadow=0.25, outline=0.6)
        cv.shape(lines([((gx, gy - gr - 0.07), (gx + 0.06, gy - gr - 0.12)), ((gx, gy - gr - 0.09), (gx - 0.05, gy - gr - 0.14))], 0.016), '#6a4a2c', bevel=0.004, shadow=0, outline=0.5)
        crown = ells([(gx, 0.19, 0.14, 0.10), (gx - 0.10, 0.24, 0.08, 0.06), (gx + 0.10, 0.235, 0.08, 0.065), (gx, 0.25, 0.10, 0.05)])
        cv.shape(crown, '#3f9a34', bevel=0.04, depth=1.2, gloss=0.3, shadow=0.3, outline=0.6)
        ring_of_hands(cv, gx, gy, gr, 0.13, [5, 42, 78, 112, 148, 182], seed=2)
        return fin(cv, 'silver', 'silver')
    # splash: the valley after the Restoration, late summer
    hz = 0.42
    cv.fill(vgrad('#5a94cc', '#f0e2b4', 0.0, hz))
    n = noise(cv.rng, 4, 3)
    cv.over('#ffffff', np.clip((n - 0.56) * 2.4, 0, 1) * 0.4 * (YN < hz - 0.08))
    K.hills(cv, hz - 0.02, '#8aa4a0', 0.03)
    K.hills(cv, hz + 0.02, '#6a9a64', 0.035)
    rng = np.random.default_rng(9)
    herd = [(0.55 + 0.55 * rng.random(), hz + 0.015 + 0.03 * rng.random(), 0.006, 0.0035) for _ in range(60)]
    cv.over('#3a2a1e', ells(herd, soft=0.8) * 0.8)
    ground(cv, hz + 0.05, '#86aa4e', '#3a6a28', rough=0.25)
    # young forest on the far bank
    specs = [(0.62 + 0.6 * rng.random(), hz + 0.07 + 0.10 * rng.random(), 0.0, 'round', '#4a8a3a') for _ in range(40)]
    specs = [(x, y, 0.03 + 0.25 * (y - hz), k, c) for (x, y, s, k, c) in specs]
    trees_layer(cv, sorted(specs, key=lambda t: t[1]), seed=1)
    # the river winding freely through the wetlands
    path = crp([(0.66, hz + 0.05), (0.52, hz + 0.09), (0.30, 0.56), (0.42, 0.68), (0.66, 0.78), (0.52, 0.92), (0.30, 1.05)], 10)
    wid = [0.012 + 0.20 * ((p[1] - hz) / (1.05 - hz)) ** 1.3 for p in path]
    rv = wblade(path, wid, soft=1.0)
    cv.over(vgrad('#9ad0f0', '#2a6aa0', hz, 1.0), rv)
    cv.add('#ffffff', rv * np.clip((noise(cv.rng, 28, 2) - 0.6) * 3, 0, 1) * 0.45)
    # wetland pools and reeds
    pools = ells([(0.18, 0.66, 0.08, 0.018), (0.80, 0.70, 0.07, 0.016), (0.10, 0.80, 0.06, 0.02), (0.74, 0.90, 0.09, 0.022)])
    cv.over('#7ab8d8', pools * 0.9)
    reeds = []
    for _ in range(170):
        x = XMIN + (XMAX - XMIN) * rng.random()
        y = 0.56 + 0.40 * rng.random()
        h = 0.01 + 0.05 * (y - 0.5)
        reeds.append(((x, y), (x + (rng.random() - 0.5) * h * 0.4, y - h)))
    cv.over('#7a8a3a', lines(reeds, 0.0025) * 0.9)
    cv.over('#c8b060', lines([((a[0], a[1] - (a[1] - b[1]) * 0.8), b) for a, b in reeds[::3]], 0.004) * 0.8)
    # the last ruins of the motorway and the factory town, overgrown, at the right edge
    for (x, h, tilt) in ((1.02, 0.30, 0), (1.12, 0.36, 6), (1.21, 0.26, -4)):
        pm = rot(rect(x - 0.022, 0.72 - h, x + 0.022, 0.72), tilt, x, 0.72)
        cv.shape(pm, '#a8a49a', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.5, ow=0.003)
    deck = poly([(0.96, 0.43), (1.17, 0.37), (1.18, 0.40), (0.97, 0.465)])
    cv.shape(deck, '#b4b0a6', bevel=0.006, shadow=0.3, outline=0.5, ow=0.003)
    vin = np.clip((noise(cv.rng, 40, 3) - 0.45) * 3, 0, 1) * rect(0.95, 0.30, XMAX, 0.75)
    cv.over('#4a8a34', vin * union(deck, rects([(1.0, 0.40, 1.04, 0.72), (1.10, 0.36, 1.14, 0.72), (1.19, 0.46, 1.23, 0.72)])) * 0.9)
    cv.shape(rect(1.08, 0.22, 1.12, 0.48), '#8a5a44', bevel=0.008, shadow=0.3, outline=0.5, ow=0.003)
    cv.over('#4a8a34', np.clip((noise(cv.rng, 50, 2) - 0.5) * 3, 0, 1) * rect(1.08, 0.30, 1.12, 0.48) * 0.8)
    # cranes over the reeds
    for (x, y, s, d) in ((0.20, 0.30, 0.07, 1), (0.30, 0.27, 0.06, 1), (0.38, 0.32, 0.055, 1), (0.47, 0.29, 0.05, 1)):
        crane(cv, x, y, s, d)
    # the terrace of the old town hall, where the charter is signed
    hall = rect(XMIN - 0.02, 0.30, 0.04, 0.84)
    cv.shape(hall, hgrad('#efe4cc', '#bfae90', XMIN, 0.04), bevel=0.01, gloss=0.2, shadow=0.35, outline=0.55, ow=0.003)
    cv.shape(rect(XMIN - 0.02, 0.27, 0.07, 0.31), '#d8ccb0', bevel=0.006, shadow=0.3, outline=0.5, ow=0.003)
    arches = Z()
    for i in range(3):
        x = -0.20 + i * 0.09
        arches = union(arches, union(rect(x - 0.025, 0.42, x + 0.025, 0.56), ell(x, 0.42, 0.025)), union(rect(x - 0.025, 0.64, x + 0.025, 0.80), ell(x, 0.64, 0.025)))
    cv.over('#3a4a5a', arches * 0.85)
    cv.shape(rect(XMIN - 0.02, 0.84, 0.30, 0.88), '#d0c4a8', bevel=0.006, shadow=0.3, outline=0.5, ow=0.003)
    cv.over('#cfc2a4', rect(XMIN - 0.02, 0.88, 0.30, 1.02))
    bal = rects([(XMIN + i * 0.02, 0.905, XMIN + i * 0.02 + 0.008, 0.97) for i in range(int((0.30 - XMIN) / 0.02))])
    figs = [(-0.20 + i * 0.045 + 0.01 * math.sin(i * 2.1), 0.86 + 0.012 * (i % 2), 0.11 + 0.01 * (i % 3)) for i in range(11)]
    crowd_layer(cv, figs, ['#3a4a6a', '#8a3a2a', '#2a5a3a', '#c8a050', '#5a4a6a', '#e8e0d0'], seed=3, rim=0.3)
    cv.shape(rect(0.05, 0.80, 0.21, 0.815), '#6a4a30', bevel=0.004, shadow=0.3, outline=0.5, ow=0.003)
    cv.shape(rects([(0.07, 0.815, 0.08, 0.86), (0.18, 0.815, 0.19, 0.86)]), '#5a3a24', bevel=0, shadow=0, outline=0.4, ow=0.003)
    cv.shape(rect(0.09, 0.795, 0.15, 0.802), '#f6f0e0', bevel=0.002, shadow=0, outline=0.3, ow=0.002)
    person(cv, 0.16, 0.86, 0.12, d=-1, body='#2a3a5a', skin='#9a6a44', hair='#d8d0c4', arm=(80, 120), lean=0.25, ow=0.003)
    cv.shape(bal, '#e2d6bc', bevel=0.002, shadow=0.2, outline=0.4, ow=0.002)
    cv.shape(rect(XMIN - 0.02, 0.895, 0.30, 0.91), '#e8dcc0', bevel=0.004, shadow=0.2, outline=0.45, ow=0.003)
    return fin(cv, 'silver', 'silver')


# ------------------------------------------------------------ the Garden of Worlds
QWORLD = {  # quarter index (0 right, 1 front, 2 left, 3 back) -> (base colour, accent colour)
    0: ('#b8823a', '#8a9a40'),     # Mars: lichen fields and dwarf larches
    1: ('#5aa03c', '#86c050'),     # Earth: meadows and oaks
    2: ('#9aaea4', '#c8d6cc'),     # the Moon: silver-leaved orchards under lamps
    3: ('#c8b058', '#6a9a48'),     # Earth: steppe and bog
}


def garden_terraces(cv, cx=0.5, cy=0.66, kr=0.27, rhos=(1.05, 0.80, 0.57, 0.37, 0.19), dh=0.032, seed=5, warm=0.0,
                    people=12, tree_k=1.0):
    """The Garden of Worlds seen from above-front: a stepped round mound of terraces cut into four quarters (one
    world each) by stone paths that meet at the round archive on top. Returns the archive's base (x, y)."""
    rng = np.random.default_rng(seed)
    n = len(rhos)
    tex = noise(cv.rng, 30, 3)
    tex2 = noise(cv.rng, 9, 3)
    near = []
    for k in range(n):
        rho = rhos[k]
        yk = cy - k * dh
        top = ell(cx, yk, rho, rho * kr, soft=1.0)
        lower = ell(cx, yk + dh, rho, rho * kr, soft=1.0)
        wall = np.clip(lower - top, 0, 1) * (YN > yk - 0.01)
        cv.over(hgrad('#f2e6c8', '#9a8a6c', cx - rho, cx + rho) * (0.9 + 0.15 * tex[..., None]), wall)
        cv.mul(np.clip(lower - shift(lower, 0, -0.004), 0, 1) * (YN > yk), 0.35)
        gx = XN - cx
        gy = (YN - yk) / kr
        ang = (np.degrees(np.arctan2(gy, gx)) + 360.0) % 360.0
        q = (((ang + 45.0) // 90.0).astype(int)) % 4
        col = np.zeros((H, W, 3), np.float32)
        for qi in range(4):
            b, a = QWORLD[qi]
            cq = C(b) * (1 - tex2[..., None]) + C(a) * tex2[..., None]
            if qi == 0:
                lich = np.clip((tex - 0.55) * 4, 0, 1)
                cq = cq * (1 - lich[..., None] * 0.6) + C('#e09a40') * lich[..., None] * 0.6
            cq = cq * (0.88 + 0.24 * tex[..., None])
            col = np.where((q == qi)[..., None], cq, col)
        cv.over(np.clip(col, 0, 1), top)
        rg = np.sqrt(gx * gx + gy * gy)
        pm = Z()
        for th in (45, 135, 225, 315):
            t_ = math.radians(th)
            dist = np.abs(gx * math.sin(t_) - gy * math.cos(t_))
            front = (gx * math.cos(t_) + gy * math.sin(t_)) > 0
            pm = np.maximum(pm, np.clip((0.022 + 0.01 * (k == 0) - dist) / 0.004, 0, 1) * front)
        pm = np.maximum(pm, np.clip(1 - np.abs(rg - (rho - 0.028)) / 0.012, 0, 1))
        cv.over(vgrad('#f4ead2', '#d8c8a4', yk - rho * kr, yk + rho * kr), pm * top)
        # what grows on this terrace
        inner = rhos[k + 1] + 0.035 if k + 1 < n else 0.12
        specs, lamps = [], []
        for _ in range(int((10 + 26 * (rho - inner) / 0.25) * tree_k)):
            th = rng.random() * 360.0
            if min(abs(((th - a_ + 180) % 360) - 180) for a_ in (45, 135, 225, 315)) < 10:
                continue
            rr = inner + (rho - 0.06 - inner) * rng.random()
            if rr <= inner:
                continue
            x = cx + rr * math.cos(math.radians(th))
            y = yk + rr * math.sin(math.radians(th)) * kr
            if not (XMIN - 0.05 < x < XMAX + 0.05):
                continue
            qi = int(((th + 45) // 90) % 4)
            s = (0.035 + 0.08 * max(0.0, (y - 0.3) / 0.65)) * mw(1.6, 1.0, 1.25)
            if qi == 1:
                specs.append((x, y, s * 1.15, 'round', '#3a7a2c'))
            elif qi == 0:
                specs.append((x, y, s * 0.9, 'larch', '#b4b840'))
            elif qi == 2:
                specs.append((x, y, s * 0.85, 'round', '#c8d4cc'))
                if rng.random() < 0.35:
                    lamps.append((x + s * 0.3, y, s))
            else:
                if rng.random() < 0.5:
                    specs.append((x, y, s * 0.6, 'round', '#6a8a3a'))
        if k == 1:
            lx, ly = cx + 0.69 * math.cos(math.radians(18)), yk + 0.69 * math.sin(math.radians(18)) * kr
            cv.over(vgrad('#8ac8f0', '#2a6aa8', ly - 0.03, ly + 0.03), ell(lx, ly, 0.11, 0.028, soft=1.0) * 0.95)
            cv.add('#ffffff', ell(lx - 0.03, ly - 0.006, 0.05, 0.006, soft=2.0) * 0.4)
        if lamps:
            post = lines([((x, y), (x, y - s * 0.9)) for (x, y, s) in lamps], mw(0.006, 0.0018))
            cv.over('#3a3a40', post * 0.9)
            lm = ells([(x, y - s * 0.92, s * 0.08, s * 0.08) for (x, y, s) in lamps])
            cv.glow(lm, '#ffe8a0', 0.01, 0.9)
            cv.add('#fff8e0', lm)
        back_ = [t for t in specs if t[1] < yk]
        near += [t for t in specs if t[1] >= yk]
        if back_:
            trees_layer(cv, sorted(back_, key=lambda t: t[1]), seed=seed + k, rim=0.18 + warm * 0.2)
    # the round archive on the top terrace
    yt = cy - (n - 1) * dh
    ar = rhos[-1] * 0.55
    drum_h = ar * 1.15
    base_e = ell(cx, yt, ar, ar * kr * 1.1)
    cv.shape(union(rect(cx - ar, yt - drum_h, cx + ar, yt), base_e), hgrad('#fbf3e2', '#b8a888', cx - ar, cx + ar), bevel=ar * 0.15, gloss=0.3,
             shadow=0.35, outline=0.55, ow=mw(0.008, 0.003))
    cols_ = rects([(cx - ar + ar * 2 * (i + 0.3) / 9, yt - drum_h * 0.82, cx - ar + ar * 2 * (i + 0.7) / 9, yt - drum_h * 0.08) for i in range(9)])
    cv.over('#5a4a3a', cols_ * 0.35)
    cv.add('#ffffff', cols_ * hgrad('#ffffff', '#000000', cx - ar, cx + ar)[..., 0] * 0.35)
    cv.shape(ell(cx, yt - drum_h, ar * 1.06, ar * kr * 1.2), '#efe2c4', bevel=ar * 0.06, gloss=0.4, shadow=0.15, outline=0.5, ow=mw(0.008, 0.003))
    dm = ell(cx, yt - drum_h, ar * 0.92, ar * 0.62) * (YN < yt - drum_h + 0.002)
    cv.shape(dm, rgrad(cx - ar * 0.4, yt - drum_h - ar * 0.5, ar * 1.6, '#fff0b0', '#b8842c'), bevel=ar * 0.3, depth=1.4, gloss=0.7,
             shadow=0.15, outline=0.55, ow=mw(0.008, 0.003))
    cv.shape(rect(cx - ar * 0.06, yt - drum_h - ar * 0.86, cx + ar * 0.06, yt - drum_h - ar * 0.58), '#e8c060', bevel=0.003, gloss=0.6,
             shadow=0, outline=0.5, ow=mw(0.006, 0.002))
    cv.over('#2a2420', union(rect(cx - ar * 0.14, yt - drum_h * 0.55, cx + ar * 0.14, yt), ell(cx, yt - drum_h * 0.55, ar * 0.14)) * 0.85)
    if near:
        trees_layer(cv, sorted(near, key=lambda t: t[1]), seed=seed + 99, rim=0.18 + warm * 0.2)
    if people:
        figs = []
        for i in range(people):
            th = (45, 135)[i % 2] + (rng.random() - 0.5) * 6
            k = int(rng.integers(0, max(1, n - 1)))
            rr = rhos[k] - 0.03 - (rhos[k] - rhos[k + 1]) * rng.random() * 0.8
            yk = cy - k * dh
            x = cx + rr * math.cos(math.radians(th))
            y = yk + rr * math.sin(math.radians(th)) * kr
            figs.append((x, y, (0.035 + 0.075 * max(0.0, (y - 0.3) / 0.65)) * mw(1.4, 1.0, 1.2)))
        crowd_layer(cv, sorted(figs, key=lambda t: t[1]), ['#e8e0d0', '#3a5a8a', '#b0402a', '#e0a030', '#2a6a4a', '#7a4a8a'], seed=seed + 50, rim=0.3)
    return cx, yt


def martian_sky_bodies(cv, sun=(-0.06, 0.20), earth=(0.09, 0.14), phobos=(0.93, 0.10), deimos=(1.12, 0.17), k=1.0):
    """The small Sun, the Earth as a blue evening star near it, and the two tiny moons of Mars."""
    if sun is not None:
        sx, sy = sun
        d = np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2)
        cv.add('#ffe8b0', np.clip(1 - d / 0.35, 0, 1) ** 2.5 * 0.55 * k)
        cv.add('#ffffff', ell(sx, sy, mw(0.035, 0.022), soft=2.0))
    if earth is not None:
        glowdot(cv, earth[0], earth[1], mw(0.012, 0.005, 0.007), '#7ab8ff', g=4.0, strength=1.0)
    if phobos is not None:
        pm = ells([(phobos[0], phobos[1], mw(0.02, 0.012), mw(0.016, 0.009)), (phobos[0] + 0.004, phobos[1] - 0.003, mw(0.012, 0.007), mw(0.012, 0.007))])
        cv.over('#c8c0b4', pm * 0.85)
        cv.mul(pm * (XN > phobos[0]), 0.35)
    if deimos is not None:
        cv.add('#e8e0d4', ell(deimos[0], deimos[1], mw(0.008, 0.004), soft=1.0) * 0.9)


@reg('splash', 'DG')
def hz_garden_finale():
    cv = Canvas(81103)
    if ICON:
        cv.fill(rgrad(0.5, 0.5, 0.75, '#8a4a2c', '#3a1a0e'))
        cv.mul(np.clip((noise(cv.rng, 20, 3) - 0.4) * 1.5, 0, 1), 0.3)
        cx, cy, R = 0.535, 0.545, 0.39
        cv.mul(blur(ell(cx + 0.015, cy + 0.02, R + 0.03), 0.02), 0.5)
        cv.shape(ell(cx, cy, R + 0.035), '#2f5a26', bevel=0.02, gloss=0.2, shadow=0, outline=0.6)
        gx, gy = XN - cx, YN - cy
        ang = (np.degrees(np.arctan2(gy, gx)) + 360.0) % 360.0
        q = (((ang + 45.0) // 90.0).astype(int)) % 4
        tex = noise(cv.rng, 22, 3)
        cols = {0: ('#c8803a', '#9aa040'), 1: ('#4aa83a', '#7ad050'), 2: ('#9ab4aa', '#d0dcd4'), 3: ('#3f8a3a', '#b8b050')}
        col = np.zeros((H, W, 3), np.float32)
        for qi, (a, b) in cols.items():
            col = np.where((q == qi)[..., None], C(a) * (1 - tex[..., None]) + C(b) * tex[..., None], col)
        disc = ell(cx, cy, R)
        cv.shape(disc, np.clip(col, 0, 1), bevel=0.02, gloss=0.1, shadow=0, outline=0.4, grad=0)
        rng = np.random.default_rng(3)
        dots = {0: [], 1: [], 2: [], 3: []}
        for _ in range(70):
            th = rng.random() * 360
            if min(abs(((th - a_ + 180) % 360) - 180) for a_ in (45, 135, 225, 315)) < 12:
                continue
            rr = 0.17 + 0.18 * rng.random()
            dots[int(((th + 45) // 90) % 4)].append((cx + rr * math.cos(math.radians(th)), cy + rr * math.sin(math.radians(th))))
        for qi, c in ((1, '#2a6a22'), (0, '#d8d050'), (2, '#eef4f0'), (3, '#2f7a3a')):
            if dots[qi]:
                cv.shape(ells([(x, y, 0.022, 0.022) for (x, y) in dots[qi]]), c, bevel=0.01, gloss=0.3, shadow=0.35, outline=0.5)
        cv.over('#3a78c0', ell(cx + 0.17 * math.cos(math.radians(330)), cy + 0.17 * math.sin(math.radians(330)), 0.05, 0.035) * 0.9)
        pth = Z()
        for th in (0, 90, 180, 270):
            t_ = math.radians(th)
            pth = union(pth, line([(cx, cy), (cx + R * math.cos(t_), cy + R * math.sin(t_))], 0.035))
        pth = union(pth, ring(cx, cy, 0.25, 0.25, 0.028))
        cv.shape(pth * disc, '#efe4c8', bevel=0.006, gloss=0.2, shadow=0.2, outline=0.4)
        cv.shape(ell(cx, cy, 0.135), '#d8ccb0', bevel=0.012, shadow=0.3, outline=0.55)
        cv.shape(ell(cx, cy, 0.112), vgrad('#7ac0f0', '#2a6aa8', cy - 0.11, cy + 0.11), bevel=0.02, depth=-1.0, gloss=0.3, shadow=0, outline=0.4)
        for (dx, dy, kind, sd) in ((-0.045, -0.035, 'earth', 1), (0.05, -0.02, 'mars_green', 2), (0.0, 0.05, 'moon', 3)):
            x, y = cx + dx, cy + dy
            cv.add('#ffffff', ring(x, y, 0.05, 0.05, 0.008) * 0.6)
            globe(cv, kind, x, y, 0.036, seed=sd, light=(-0.6, -0.6, 0.6), amb=0.15, atmo=None if kind == 'moon' else '#bfe0ff')
        return fin(cv, 'gold', 'gold')
    # splash: the Garden on a greened Mars, late afternoon
    hz = 0.30
    mars_sky(cv, hz, top='#8fb8e4', mid='#e6d0a4', low='#e8b884', clouds=0.25)
    martian_sky_bodies(cv)
    # the far land: green plains, mesas and the far crater wall
    K.hills(cv, hz + 0.005, '#b07a5a', 0.02, seed_scale=5)
    far = band(hz + 0.015, 0.46)
    fn = noise(cv.rng, 10, 4)
    cv.over(np.clip(C('#9a8a50') * (0.75 + 0.5 * fn[..., None]), 0, 1), far)
    cv.over('#6a9a48', np.clip((fn - 0.5) * 4, 0, 1) * far * 0.7)
    cv.over('#7ab8e0', ells([(0.98, hz + 0.035, 0.12, 0.008), (-0.12, hz + 0.04, 0.08, 0.007)]) * 0.8)
    mesas = Z()
    for (x, w, h) in ((-0.17, 0.09, 0.028), (0.20, 0.06, 0.016), (1.13, 0.10, 0.032), (0.80, 0.05, 0.012)):
        mesas = union(mesas, poly([(x - w, hz + 0.03), (x - w * 0.62, hz - h * 0.7), (x - w * 0.45, hz - h), (x + w * 0.4, hz - h * 0.95), (x + w * 0.6, hz - h * 0.6), (x + w, hz + 0.03)], soft=2.0))
    cv.over(vgrad('#b88a6a', '#9a6a4a', hz - 0.04, hz + 0.03), mesas * 0.9)
    cv.over('#7a8a5a', mesas * np.clip((noise(cv.rng, 30, 2) - 0.5) * 3, 0, 1) * 0.5)
    cv.over('#e8c8a0', mesas * 0.25)
    garden_terraces(cv, cx=0.5, cy=0.68, kr=0.27, rhos=(1.10, 0.84, 0.60, 0.39, 0.20), dh=0.034, seed=5, people=16)
    # a grandmother and a child on the nearest path
    person(cv, 0.30, 0.985, 0.17, d=1, body='#6a3a5a', skin='#c08a5e', hair='#d8d0c4', arm=10, stride=0.12, ow=0.003)
    person(cv, 0.375, 0.985, 0.10, d=1, body='#e0a030', skin='#c08a5e', hair='#2a1e16', arm=150, stride=0.2, ow=0.003)
    cv.add('#ffd8a0', np.clip(1 - np.abs(XN + 0.1) / 1.2, 0, 1) * 0.05)
    return fin(cv, 'gold', 'gold')


# ------------------------------------------------------------ the Borealis Sea
def boat(cv, x, y, s, d=-1, hull='#f2f0ea', trim='#2f6a9a', kind='ferry'):
    """A small ship on the water seen from the side, bow towards d."""
    T = lambda u, v: (x + d * u * s, y - v * s)
    if kind == 'ferry':
        hm = poly([T(-0.5, 0.12), T(0.42, 0.12), T(0.56, 0.20), T(0.40, -0.04), T(-0.46, -0.04)])
        sup = poly([T(-0.36, 0.12), T(0.22, 0.12), T(0.14, 0.27), T(-0.30, 0.27)])
        cv.shape(hm, hull, bevel=s * 0.05, gloss=0.4, shadow=0.2, outline=0.6, ow=mw(0.008, 0.003))
        cv.over(trim, poly([T(-0.48, 0.03), T(0.47, 0.03), T(0.45, 0.0), T(-0.47, 0.0)]) * 0.9)
        cv.shape(sup, lighten(hull, 0.2), bevel=s * 0.04, gloss=0.4, shadow=0.2, outline=0.55, ow=mw(0.008, 0.003))
        cv.over('#2a3a4a', rects([(min(T(-0.30 + i * 0.1, 0.17)[0], T(-0.25 + i * 0.1, 0.17)[0]), T(0, 0.22)[1], max(T(-0.30 + i * 0.1, 0.17)[0], T(-0.25 + i * 0.1, 0.17)[0]), T(0, 0.17)[1]) for i in range(5)]) * 0.85)
        cv.shape(rect(min(T(-0.21, 0)[0], T(-0.13, 0)[0]), T(0, 0.40)[1], max(T(-0.21, 0)[0], T(-0.13, 0)[0]), T(0, 0.27)[1]), '#c8402a', bevel=0.004, shadow=0, outline=0.5, ow=mw(0.006, 0.003))
    else:
        hm = poly([T(-0.4, 0.10), T(0.4, 0.10), T(0.5, 0.18), T(0.34, -0.03), T(-0.36, -0.03)])
        cv.shape(hm, hull, bevel=s * 0.05, gloss=0.3, shadow=0.2, outline=0.6, ow=mw(0.008, 0.003))
        cv.shape(rect(min(T(-0.25, 0)[0], T(0.0, 0)[0]), T(0, 0.26)[1], max(T(-0.25, 0)[0], T(0.0, 0)[0]), T(0, 0.10)[1]), '#e8e4dc', bevel=0.003, shadow=0, outline=0.5, ow=mw(0.006, 0.003))
        cv.shape(line([T(0.15, 0.10), T(0.15, 0.62)], max(0.002, s * 0.03)), '#5a4a3a', bevel=0, shadow=0, outline=0.4, ow=mw(0.006, 0.002))
        cv.shape(line([T(0.15, 0.58), T(0.42, 0.18)], max(0.0015, s * 0.015)), '#5a4a3a', bevel=0, shadow=0, outline=0.3, ow=mw(0.006, 0.002))


def harbour_town(cv, x0, x1, base, s, seed=0):
    """Domes and steep-roofed houses of a Martian harbour town along a stone quay at y = base."""
    rng = np.random.default_rng(seed)
    items = []
    x = x0
    while x < x1:
        w = s * (0.10 + 0.06 * rng.random())
        items.append((x + w / 2, w, 'dome' if rng.random() < 0.3 else 'house'))
        x += w * (0.85 + 0.25 * rng.random())
    for (cx, w, kind) in items:
        if kind == 'dome':
            r = w * 0.6
            dm = ell(cx, base, r, r * 0.9) * band(-1, base)
            cv.shape(dm, '#d8eaf2', bevel=r * 0.4, depth=1.4, gloss=0.6, shadow=0.3, outline=0.55, ow=mw(0.008, 0.003))
            cv.add('#ffe8b0', ell(cx, base - r * 0.3, r * 0.5, r * 0.25, soft=2.0) * dm * 0.3)
        else:
            h = w * (0.8 + 0.6 * rng.random())
            wall = ['#efe6d6', '#e2c8a0', '#d8b090', '#f2eadc'][int(rng.integers(4))]
            roof = ['#8a3a2a', '#5a3a30', '#a8522e', '#3f4a5a'][int(rng.integers(4))]
            cv.shape(rect(cx - w / 2, base - h, cx + w / 2, base), wall, bevel=w * 0.08, gloss=0.2, shadow=0.3, outline=0.55, ow=mw(0.008, 0.003))
            cv.shape(poly([(cx - w * 0.56, base - h + 0.002), (cx, base - h - w * 0.95), (cx + w * 0.56, base - h + 0.002)]), roof, bevel=w * 0.1, gloss=0.3,
                     shadow=0.2, outline=0.55, ow=mw(0.008, 0.003))
            cv.over('#3a4a5a', rects([(cx - w * 0.22, base - h * 0.7, cx - w * 0.06, base - h * 0.45), (cx + w * 0.06, base - h * 0.7, cx + w * 0.22, base - h * 0.45)]) * 0.8)
    cv.shape(rect(x0 - s * 0.05, base, x1 + s * 0.05, base + s * 0.06), '#b8a890', bevel=s * 0.015, gloss=0.2, shadow=0.3, outline=0.55, ow=mw(0.008, 0.003))


@reg('splash', 'DG')
def hz_borealis_sea():
    cv = Canvas(81104)
    hz = 0.46 if ICON else 0.44
    mars_sky(cv, hz, top='#8fb2d4', mid='#e8c690', low='#eab884', clouds=0.2)
    if WIDE:
        martian_sky_bodies(cv, sun=(-0.05, 0.16), earth=None, phobos=(1.02, 0.12), deimos=None, k=0.7)
    K.sea(cv, '#56748c', hz, glint='#fff0d8', waves=0.55)
    # red cliffs patched with lichen behind the harbour
    cl = poly([(0.54, hz + 0.12), (0.58, 0.30), (0.66, 0.22), (0.78, 0.20), (0.90, 0.16), (XMAX + 0.05, 0.14), (XMAX + 0.05, hz + 0.14)])
    cv.shape(cl, hgrad('#c0623a', '#7a3418', 0.55, 1.2), bevel=0.04, gloss=0.15, shadow=0.3, outline=0.55, ow=mw(0.008, 0.003))
    cv.over('#6a8a3a', cl * np.clip((noise(cv.rng, 14, 3) - 0.5) * 3, 0, 1) * 0.75)
    cv.mul(cl * lines([((0.6 + 0.08 * i, 0.25), (0.62 + 0.08 * i, hz + 0.1)) for i in range(9)], mw(0.008, 0.003)), 0.25)
    harbour_town(cv, 0.60, XMAX if WIDE else 0.98, hz + 0.12, mw(0.95, 0.75), seed=4)
    if WIDE:
        boat(cv, 0.86, hz + 0.17, 0.10, d=-1, kind='fish', hull='#2f5a7a')
        boat(cv, 1.02, hz + 0.175, 0.09, d=1, kind='fish', hull='#8a3a2a')
        boat(cv, 0.20, hz + 0.05, 0.10, d=-1, kind='ferry')
    # the ferry leaving the harbour, its wake opening behind it
    fx, fy, fs = (0.34, 0.68, 0.36) if ICON else (0.40, 0.64, 0.24)
    wk = polys([[(fx + fs * 0.45, fy - 0.01), (fx + fs * 1.5, fy - 0.035), (fx + fs * 1.5, fy + 0.03)]], soft=2.0)
    cv.add('#ffffff', wk * 0.35)
    cv.add('#ffffff', lines([((fx + fs * 0.45, fy), (fx + fs * 1.4, fy - 0.03)), ((fx + fs * 0.45, fy + 0.01), (fx + fs * 1.4, fy + 0.035))], mw(0.01, 0.003)) * 0.7)
    boat(cv, fx, fy, fs, d=-1, kind='ferry')
    cv.add('#ffffff', ell(fx - fs * 0.5, fy + 0.005, fs * 0.08, 0.01, soft=2.0) * 0.6)
    if WIDE:
        # dark sand and low breaking waves in the foreground, a jetty with people in light coats and masks
        sh = poly([(XMIN - 0.05, 0.78), (0.10, 0.86), (0.42, 0.95), (0.62, 1.05), (XMIN - 0.05, 1.05)])
        cv.over(vgrad('#5a4a42', '#2a201c', 0.78, 1.0), sh)
        for k in range(3):
            fm = line([(XMIN - 0.05, 0.75 - k * 0.035), (0.12, 0.83 - k * 0.035), (0.44, 0.92 - k * 0.035), (0.66, 1.03 - k * 0.035)], 0.006 + 0.003 * k, soft=2.0)
            cv.add('#ffffff', fm * (0.7 - k * 0.18))
        jt = poly([(0.70, hz + 0.18), (0.74, hz + 0.18), (0.98, 1.02), (0.80, 1.02)])
        cv.shape(jt, vgrad('#a89880', '#6a5a48', hz + 0.18, 1.0), bevel=0.006, gloss=0.2, shadow=0.35, outline=0.55, ow=0.003)
        cv.over('#4a3a2c', lines([((0.70 + t * 0.10, hz + 0.18 + t * (1.02 - hz - 0.18)), (0.74 + t * 0.24, hz + 0.18 + t * (1.02 - hz - 0.18))) for t in np.linspace(0.05, 0.95, 14)], 0.002) * jt * 0.6)
        for (x, b, s, d, c, mk) in ((0.80, 0.80, 0.12, -1, '#d8c8a8', '#8a9aa8'), (0.85, 0.83, 0.13, -1, '#a8c0d0', '#e8e8e8'), (0.92, 0.95, 0.17, 1, '#e8d8b8', '#8a9aa8'), (0.76, 0.71, 0.09, -1, '#c89878', '#e8e8e8')):
            person(cv, x, b, s, d=d, body=c, skin=SKINS[int(x * 10) % 6], hair=HAIRS[int(x * 13) % 6], arm=10, stride=0.15, coat=0.2, maskc=mk, ow=0.003)
    return fin(cv, 'gold', 'gold')


# ------------------------------------------------------------ the Mammoth Steppe
@reg('splash', 'DG')
def hz_mammoth_steppe_reserve():
    cv = Canvas(81105)
    hz = 0.55 if ICON else 0.50
    cv.fill(vgrad('#94b4d2', '#e8eef0', 0.0, hz))
    st = np.clip(1 - np.abs(((YN * 7 + noise(cv.rng, 3, 2) * 1.4) % 1) - 0.5) * 6, 0, 1) * np.clip((noise(cv.rng, 2, 2) - 0.4) * 3, 0, 1)
    cv.over('#ffffff', st * (YN < hz - 0.08) * 0.5)
    rng = np.random.default_rng(15)
    wood = [(XMIN + (XMAX - XMIN) * rng.random(), hz + 0.004 * rng.random(), 0.05 + 0.03 * rng.random(), 'larch', ['#c8a040', '#5a6a34', '#a8902e'][int(rng.integers(3))]) for _ in range(int(140 * (XMAX - XMIN)))]
    trees_layer(cv, sorted(wood, key=lambda t: t[1]), seed=2, ol=0.2, rim=0.05, haze=('#c8d4dc', 0.35))
    ground(cv, hz, '#e6c060', '#9a6a26', rough=0.25, scale=20)
    if WIDE:
        rv = wblade(crp([(0.78, hz + 0.01), (0.98, hz + 0.02), (1.12, hz + 0.012), (XMAX + 0.05, hz + 0.02)], 8), [0.006] * 25, soft=1.0)
        cv.over('#e8f2f8', rv * 0.9)
        cv.over('#9ac8e0', ells([(0.2, 0.66, 0.07, 0.012), (-0.12, 0.74, 0.08, 0.015), (1.12, 0.70, 0.07, 0.013)]) * 0.85)
        sc = [(XMIN + (XMAX - XMIN) * rng.random(), hz + 0.05 + 0.25 * rng.random()) for _ in range(9)]
        trees_layer(cv, sorted([(x, y, 0.06 + 0.35 * (y - hz), 'larch', '#c8a838') for (x, y) in sc], key=lambda t: t[1]), seed=7)
        # the research station on a rise, with its weather mast
        cv.shape(ell(-0.10, hz + 0.08, 0.22, 0.06) * band(-1, hz + 0.08), '#c8a050', bevel=0.02, gloss=0.1, shadow=0, outline=0.3, ow=0.003)
        cv.shape(rect(-0.16, hz - 0.005, -0.04, hz + 0.045), '#8a5a34', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.55, ow=0.003)
        cv.shape(poly([(-0.17, hz), (-0.10, hz - 0.035), (-0.03, hz)]), '#5a3a28', bevel=0.004, shadow=0.2, outline=0.5, ow=0.003)
        cv.add('#ffe0a0', rects([(-0.14, hz + 0.01, -0.12, hz + 0.025), (-0.09, hz + 0.01, -0.07, hz + 0.025)]) * 0.9)
        K.mast(cv, -0.01, hz + 0.045, 0.16, col='#d8dce0', beacon='#ff5a4a')
    gs = np.clip((noise(cv.rng, 70, 2) - 0.5) * 3, 0, 1) * band(hz, 1.05)
    cv.mul(gs, 0.2)
    if ICON:
        beast(cv, 0.22, 0.665, 0.13, 'muskox', d=1)
        beast(cv, 0.66, 0.645, 0.15, 'horse', d=-1, graze=True, col='#a8865a')
        beast(cv, 0.36, 0.88, 0.40, 'horse', d=1, col='#d2c2a0')
        beast(cv, 0.76, 0.905, 0.30, 'muskox', d=-1)
    else:
        for (x, b, s, k, d, g) in ((0.98, 0.585, 0.08, 'reindeer', -1, False), (1.06, 0.59, 0.075, 'reindeer', -1, True), (0.14, 0.60, 0.08, 'muskox', 1, False),
                                   (0.24, 0.605, 0.07, 'muskox', 1, True), (0.835, 0.625, 0.105, 'horse', -1, True)):
            beast(cv, x, b, s, k, d=d, graze=g, col='#a8865a' if k == 'horse' else None)
        beast(cv, 1.15, 0.700, 0.185, 'reindeer', d=-1, graze=True)
        beast(cv, 0.97, 0.715, 0.20, 'reindeer', d=-1)
        beast(cv, 0.22, 0.705, 0.175, 'horse', d=1, graze=True, col='#a88f66')
        beast(cv, 0.47, 0.915, 0.35, 'horse', d=1, col='#dcd2bc')
        beast(cv, -0.01, 0.950, 0.36, 'bison', d=1, graze=True)
        beast(cv, 1.03, 0.965, 0.37, 'muskox', d=-1)
    tufts = []
    for _ in range(int(120 * (XMAX - XMIN))):
        x = XMIN + (XMAX - XMIN) * rng.random()
        y = hz + 0.05 + (1 - hz) * rng.random()
        h = 0.01 + 0.05 * (y - hz)
        tufts.append(((x, y), (x + (rng.random() - 0.5) * h, y - h)))
    cv.over('#f2d880', lines(tufts, mw(0.006, 0.0025)) * 0.7)
    return fin(cv, 'gold', 'gold')


# ------------------------------------------------------------ Jezero
@reg('splash', 'DG')
def hz_jezero_succession_reserve():
    cv = Canvas(81106)
    if ICON:
        cv.fill(full3('#a85a34'))
        cv.img = np.clip(cv.img * (0.8 + 0.4 * noise(cv.rng, 14, 4)[..., None]), 0, 1)
        cv.over('#6a8a3a', np.clip((noise(cv.rng, 8, 3) - 0.62) * 4, 0, 1) * 0.6)
        cx, cy, R = 0.55, 0.55, 0.355
        cv.over('#c8784a', ell(cx, cy, R * 1.3, soft=12.0) * 0.45)
        # the old river valley entering from the west
        vl = line(crp([(0.02, 0.38), (0.10, 0.44), (0.16, 0.50), (cx - R * 0.9, 0.53)], 6), 0.045)
        cv.over('#7a3a1e', vl * 0.9)
        cv.shape(ring(cx, cy, R * 1.04, R * 1.04, R * 0.16), '#c87a4c', bevel=0.035, gloss=0.2, shadow=0.35, outline=0.55)
        fl = ell(cx, cy, R * 0.97)
        side = smooth(-0.03, 0.03, (XN - cx) / R + (noise(cv.rng, 6, 2) - 0.5) * 0.35)
        fc = C('#a8502e') * (1 - side[..., None]) + C('#5a9a38') * side[..., None]
        fc = fc * (0.85 + 0.3 * noise(cv.rng, 20, 3)[..., None])
        cv.over(np.clip(fc, 0, 1), fl)
        grid = rects([(cx - R + i * 0.07, cy - R, cx - R + i * 0.07 + 0.008, cy + R) for i in range(11)] + [(cx - R, cy - R + i * 0.07, cx + R, cy - R + i * 0.07 + 0.008) for i in range(11)])
        cv.over('#e8f0d0', grid * fl * side * 0.55)
        cv.over('#e8c070', ells([(cx - R * 0.5 + 0.2 * R * np.cos(a), cy + 0.2 * R * np.sin(a), 0.012, 0.012) for a in np.linspace(0, 6, 9)]) * fl * (1 - side) * 0.8)
        # the delta fan, pale fingers spreading across the western floor
        dx0, dy0 = cx - R * 0.92, 0.53
        fan = Z()
        chans = []
        for (a, L, w) in ((-44, 0.17, 0.032), (-30, 0.23, 0.036), (-15, 0.28, 0.04), (0, 0.30, 0.04), (15, 0.27, 0.04), (30, 0.22, 0.036), (44, 0.16, 0.03)):
            t = math.radians(a)
            pts = [(dx0 + L * f * math.cos(t) + 0.012 * math.sin(f * 7) * math.sin(t), dy0 + L * f * math.sin(t)) for f in np.linspace(0, 1, 10)]
            fan = union(fan, leafm(pts, w, power=0.5))
            chans.append(pts[1:-1])
        fan = union(fan, ell(dx0 + 0.03, dy0, 0.08, 0.075))
        cv.shape(fan * fl, '#dcbf8a', bevel=0.01, gloss=0.15, shadow=0.25, outline=0.3)
        cv.mul(lines(chans, 0.007) * fan * fl, 0.25)
        cv.mul(np.clip(fl - shift(fl, 0.03, 0.035), 0, 1), 0.45)
        return fin(cv, 'gold', 'gold')
    # splash: the crater floor seen from its rim
    hz = 0.30
    mars_sky(cv, hz, top='#8eb6dc', mid='#e8c890', low='#e6a874', clouds=0.15)
    K.hills(cv, hz - 0.01, '#9a5a3a', 0.025, seed_scale=4)
    wall = band(hz + 0.01, 0.40)
    cv.over(vgrad('#8a4a2c', '#b06a40', hz, 0.40), wall)
    cv.over('#6a8a3a', np.clip((noise(cv.rng, 12, 3) - 0.55) * 3, 0, 1) * wall * 0.5)
    fy0, fy1 = 0.39, 0.86
    flr = band(fy0, 1.05)
    t_ = np.clip((YN - fy0) / (fy1 - fy0), 0, 1)
    side = smooth(-0.04, 0.04, (XN - 0.50) + (noise(cv.rng, 5, 2) - 0.5) * 0.12)
    fc = C('#b4603a') * (1 - side[..., None]) + C('#6aa040') * side[..., None]
    fc = fc * (0.82 + 0.3 * noise(cv.rng, 30, 3)[..., None]) * (0.85 + 0.25 * t_[..., None])
    cv.over(np.clip(fc, 0, 1), flr)
    # survey plots in the green half (perspective grid), first lichens on the bare half
    vp = (0.7, 0.18)
    gl = []
    for u in np.linspace(-0.9, 1.3, 16):
        gl.append(((vp[0] + u * (fy0 - vp[1]) / (1 - vp[1]), fy0), (vp[0] + u, 1.02)))
    for y in (0.42, 0.46, 0.51, 0.57, 0.65, 0.75, 0.88):
        gl.append(((XMIN, y), (XMAX, y)))
    cv.over('#eef4dc', lines(gl, 0.002) * flr * side * 0.6)
    li = [(XMIN + 0.75 * rng_ - 0.0, fy0 + 0.45 * rr) for rng_, rr in zip(np.random.default_rng(3).random(140), np.random.default_rng(4).random(140))]
    cv.over('#e8c060', ells([(x, y, 0.003 + 0.01 * (y - fy0), 0.002 + 0.006 * (y - fy0)) for (x, y) in li]) * (1 - side) * flr * 0.85)
    # the old delta: pale fingers reaching from the western wall
    fan = Z()
    chans = []
    for (y0, a, L, w) in ((0.400, 3, 0.46, 0.022), (0.404, 10, 0.55, 0.026), (0.408, 18, 0.60, 0.03), (0.412, 27, 0.60, 0.032), (0.416, 37, 0.54, 0.032),
                          (0.42, 48, 0.46, 0.03), (0.424, 60, 0.36, 0.028), (0.428, 72, 0.26, 0.024)):
        t = math.radians(a)
        p0 = (XMIN - 0.02, y0)
        pts = [(p0[0] + L * f * math.cos(t), p0[1] + L * f * math.sin(t) * 0.42 + 0.006 * math.sin(f * 9)) for f in np.linspace(0, 1, 14)]
        fan = union(fan, leafm(pts, w, power=0.5))
        chans.append(pts[1:-1])
    fm_ = fan * flr
    cv.mul(blur(shift(fm_, 0.004, 0.006), 0.004), 0.15)
    cv.over(np.clip(C('#c89468') * (0.85 + 0.3 * noise(cv.rng, 40, 2)[..., None]), 0, 1), fm_ * 0.9)
    cv.add('#fff0d0', np.clip(fm_ - shift(fm_, 0.003, 0.004), 0, 1) * 0.25)
    cv.mul(lines(chans, 0.003) * fan, 0.3)
    # the line of white field huts and the path between the plots
    cv.over('#e8dcc0', poly([(0.50, fy0), (0.53, fy0), (0.70, 1.02), (0.58, 1.02)]) * 0.85)
    for (x, y, s) in ((0.58, 0.44, 0.03), (0.66, 0.46, 0.035), (0.76, 0.485, 0.04), (0.88, 0.52, 0.05)):
        cv.shape(union(rect(x - s, y - s * 0.8, x + s, y), ell(x, y - s * 0.8, s, s * 0.35)), '#f2f0ea', bevel=s * 0.2, gloss=0.4, shadow=0.35, outline=0.55, ow=0.003)
        cv.over('#4a7ab0', ell(x - s * 0.4, y - s * 0.45, s * 0.18) * 0.9)
    person(cv, 0.62, 0.74, 0.12, d=1, body='#e0502a', legs='#3a4a5a', skin='#c08a5e', hair='#2a1e16', arm=(60, 100), stride=0.2, maskc='#8a9aa8', ow=0.003)
    # the rim we stand on
    rim_ = poly([(XMIN - 0.05, 0.86), (0.10, 0.83), (0.35, 0.88), (0.55, 0.86), (0.80, 0.90), (XMAX + 0.05, 0.85), (XMAX + 0.05, 1.05), (XMIN - 0.05, 1.05)])
    cv.shape(rim_, vgrad('#8a3e22', '#3a160a', 0.84, 1.0), bevel=0.02, gloss=0.1, shadow=0.4, outline=0.55, ow=0.003)
    rocks = ells([(x, 0.90 + 0.06 * math.sin(x * 9), 0.03, 0.018) for x in np.linspace(XMIN + 0.05, XMAX - 0.05, 11)])
    cv.shape(rocks, '#6a2e18', bevel=0.01, gloss=0.2, shadow=0.3, outline=0.5, ow=0.003)
    return fin(cv, 'gold', 'gold')


# ------------------------------------------------------------ the three undertakings of the Garden
def coil_ring(cv, cx, cy, rx, ry, w, nseg=12, fins=True, glow=0.9):
    """A ring station of superconducting coils seen at an angle: hull ring, glowing coil blocks, radiator fins."""
    if fins:
        fm = Z()
        for a in (60, 120, 240, 300):
            t = math.radians(a)
            x, y = cx + rx * math.cos(t), cy + ry * math.sin(t)
            fm = union(fm, poly([(x - w * 0.3, y), (x + w * 0.3, y), (x + w * 0.3 + rx * 0.5 * math.cos(t), y + ry * 0.25 * math.sin(t) * 2),
                                 (x - w * 0.3 + rx * 0.5 * math.cos(t), y + ry * 0.25 * math.sin(t) * 2)]))
        cv.shape(fm, '#6a5a50', bevel=0.004, gloss=0.3, shadow=0, outline=0.5, ow=mw(0.008, 0.003))
        cv.add('#ff8050', fm * 0.12)
    rg = ring(cx, cy, rx, ry, w)
    cv.glow(rg, '#3a90ff', w * 2.0, 0.5 * glow)
    cv.shape(rg, '#aab4c0', bevel=w * 0.4, depth=1.3, gloss=0.6, shadow=0, outline=0.6, ow=mw(0.008, 0.003))
    blocks = Z()
    for i in range(nseg):
        t = 2 * math.pi * i / nseg
        x, y = cx + rx * math.cos(t), cy + ry * math.sin(t)
        blocks = union(blocks, ell(x, y, w * 0.55, w * 0.55))
    cv.glow(blocks, '#4ab0ff', w * 1.2, glow)
    cv.shape(blocks, '#2a70d0', bevel=w * 0.25, gloss=0.7, shadow=0, outline=0.5, ow=mw(0.006, 0.003))
    cv.add('#c8ecff', blocks * 0.35)


@reg('splash', 'DG')
def hz_proj_dg_l1_shield():
    cv = Canvas(81107)
    cv.fill(vgrad('#010208', '#060a18'))
    starfield(cv, mw(22, 110), 0.8, big=mw(0, 3))
    if ICON:
        sx, sy, sr = 0.04, 0.66, 0.09
        rx_, ry_, rcx, rcy, w = 0.06, 0.20, 0.38, 0.52, 0.035
        mx, my, mr = 0.79, 0.52, 0.085
        loops, R0 = (0.42, 0.55, 0.70), 0.24
    else:
        sx, sy, sr = -0.16, 0.42, 0.12
        rx_, ry_, rcx, rcy, w = 0.17, 0.36, 0.36, 0.52, 0.05
        mx, my, mr = 1.02, 0.50, 0.04
        loops, R0 = (0.60, 0.75, 0.90), 0.40
    sun_disc(cv, sx, sy, sr, corona=1.0, reach=2.5)
    pts_l = []
    for L in loops:
        pts = []
        for i in range(71):
            th = math.radians(5 + 170 * i / 70)
            r = L * math.sin(th) ** 2
            pts.append((rcx + r * math.sin(th) * 1.25, rcy - r * math.cos(th) * (0.75 if ICON else 0.62)))
        pts_l.append(pts)
    fm = lines(pts_l, mw(0.011, 0.0035))
    cv.glow(fm, '#2a80ff', mw(0.02, 0.012), 0.6)
    cv.add('#8ac8ff', fm * 0.55)
    ys = np.linspace(0.12, 0.92, 11 if ICON else 17)
    paths = wind_paths(sx + sr * 1.1, XMAX - 0.02, [y for y in ys if abs(y - rcy) > 0.02], (rcx - 0.02, rcy), R0, n=60)
    paths = [[(x, y) for (x, y) in p if 0.06 < y < 0.94] for p in paths]
    cv.add('#ffd070', lines([p for p in paths if len(p) > 1], mw(0.006, 0.0018)) * 0.35)
    dots = ells([(x, y, mw(0.011, 0.0035), mw(0.011, 0.0035)) for p in paths for (x, y) in p[2::mw(5, 3)]])
    cv.glow(dots, '#ffb030', mw(0.012, 0.006), 0.6)
    cv.add('#fff0b0', dots * 0.9)
    globe(cv, 'mars', mx, my, mr, seed=8, light=(-0.9, -0.2, 0.4), amb=0.08)
    coil_ring(cv, rcx, rcy, rx_, ry_, w, nseg=10 if ICON else 16)
    return fin(cv, 'gold', 'gold')


def ice_body(cv, x, y, r, seed=0, plume=(-1.0, 0.6), plen=3.0, tug=True):
    """An icy body pushed by an engine: white-blue lump, a small tug clamped to its flank, a plume behind."""
    rng = np.random.default_rng(seed)
    px, py = plume
    L = math.hypot(px, py)
    px, py = px / L, py / L
    pm = blade([(x + px * r * 0.8, y + py * r * 0.8), (x + px * r * plen, y + py * r * plen)], r * 0.55, r * 0.08, soft=3.0)
    cv.glow(pm, '#6ab8ff', r * 0.8, 0.9)
    cv.add('#e8f6ff', pm * 0.8)
    es = [(x, y, r, r * 0.8)] + [(x + (rng.random() - 0.5) * r, y + (rng.random() - 0.5) * r * 0.8, r * (0.5 + 0.3 * rng.random()), r * (0.4 + 0.3 * rng.random())) for _ in range(4)]
    m = ells(es)
    cv.shape(m, rgrad(x - r * 0.5, y - r * 0.5, r * 2.2, '#ffffff', '#7a98b0'), bevel=r * 0.45, depth=1.3, gloss=0.3, shadow=0, outline=0.6, ow=mw(0.008, 0.003))
    cv.mul(m * np.clip((noise(cv.rng, 40, 2) - 0.5) * 2.5, 0, 1), 0.25)
    if tug:
        tx, ty = x + px * r * 0.75 + py * r * 0.55, y + py * r * 0.75 - px * r * 0.55
        cv.shape(rrect(tx - r * 0.28, ty - r * 0.18, tx + r * 0.28, ty + r * 0.18, r * 0.06), '#b8c0c8', bevel=r * 0.08, gloss=0.6, shadow=0, outline=0.6, ow=mw(0.008, 0.003))
        glowdot(cv, tx + px * r * 0.3, ty + py * r * 0.3, max(r * 0.08, mw(0.01, 0.002)), '#bfe8ff', g=2.5)
    return m


@reg('splash', 'DG')
def hz_proj_dg_ice_convoys():
    cv = Canvas(81108)
    cv.fill(vgrad('#010206', '#05070f'))
    starfield(cv, mw(26, 120), 0.8, big=mw(0, 3))
    if ICON:
        scx, scy, sr, tilt = 0.16, 0.84, 0.19, -18
        bodies = [(0.38, 0.70, 0.075), (0.53, 0.53, 0.058), (0.65, 0.40, 0.043), (0.74, 0.30, 0.032)]
        mars = (0.86, 0.17, 0.045)
    else:
        scx, scy, sr, tilt = 0.02, 0.66, 0.30, -16
        bodies = [(0.30, 0.80, 0.085), (0.52, 0.62, 0.062), (0.70, 0.48, 0.046), (0.84, 0.38, 0.034), (0.95, 0.31, 0.025), (1.04, 0.26, 0.018), (1.11, 0.225, 0.012)]
        mars = (1.19, 0.17, 0.018)
    rg = sub(ell(scx, scy, sr * 2.1, sr * 0.55), ell(scx, scy, sr * 1.35, sr * 0.33))
    rg = rot(rg, tilt, scx, scy)
    back = rg * rot(rect(-1, -1, 3, scy), tilt, scx, scy)
    cv.over('#a89870', back * 0.8)
    globe(cv, 'saturn', scx, scy, sr, seed=3, light=(-0.4, -0.7, 0.6), amb=0.05)
    front = rg * rot(rect(-1, scy, 3, 3), tilt, scx, scy)
    cv.over(hgrad('#f0e2b8', '#a89870', scx - sr * 2, scx + sr * 2), front * 0.92)
    cv.mul(rot(sub(ell(scx, scy, sr * 1.75, sr * 0.45), ell(scx, scy, sr * 1.66, sr * 0.42)), tilt, scx, scy) * front, 0.5)
    cv.add('#ffe8b0', rgrad(scx, scy, sr * 3, '#ffffff', '#000000')[..., 0] * 0.08)
    trail = [(b[0], b[1]) for b in bodies]
    cv.add('#6ab8ff', line(crp(trail, 6), mw(0.004, 0.0015), soft=2.0) * 0.4)
    globe(cv, 'mars', mars[0], mars[1], mars[2], seed=9, light=(-0.8, 0.3, 0.5), amb=0.1)
    for i, (x, y, r) in enumerate(reversed(bodies)):
        j = len(bodies) - 1 - i
        if j + 1 < len(bodies):
            dx, dy = bodies[j][0] - bodies[j + 1][0], bodies[j][1] - bodies[j + 1][1]
        else:
            dx, dy = bodies[j - 1][0] - bodies[j][0], bodies[j - 1][1] - bodies[j][1]
        ice_body(cv, x, y, r, seed=20 + j, plume=(dx, dy), plen=2.6, tug=r > mw(0.04, 0.02))
    return fin(cv, 'gold', 'gold')


def sower(cv, x, y, s, d=-1, cloud=True, rng=None, ground_y=0.9, haze=0.0):
    """A long-winged sowing aircraft seen three-quarter from above, flying towards d, with its green trail."""
    du = (d * 1.0, -0.10)
    dv = (0.20, 0.42)
    T = lambda u, v: (x + (u * du[0] + v * dv[0]) * s, y + (u * du[1] + v * dv[1]) * s)
    if cloud:
        rng = rng or np.random.default_rng(0)
        es = []
        for i in range(26):
            t = i / 25.0
            bx, by = T(-0.05 - t * 1.3, (rng.random() - 0.5) * 0.8)
            by = by + t * t * (ground_y - y) * 0.9
            rr = s * (0.06 + 0.22 * t)
            es.append((bx, by, rr, rr * 0.7))
        cm = ells(es, soft=6.0)
        cv.over('#b8e0a0', np.clip(cm * 1.2, 0, 1) * 0.55)
        cv.add('#e0ffd0', np.clip(cm - shift(cm, 0.004, 0.006), 0, 1) * 0.25)
    f = mw(1.9, 1.0)
    wing = poly([T(0.075 - 0.025 * f, -0.62), T(0.075 + 0.025 * f, -0.62), T(0.105 + 0.035 * f, 0.62), T(0.105 - 0.035 * f, 0.62)])
    body = poly([T(0.42, -0.012 * f), T(0.30, -0.035 * f), T(-0.34, -0.022 * f), T(-0.34, 0.022 * f), T(0.30, 0.035 * f)])
    tail = union(poly([T(-0.24 - 0.02 * f, -0.16), T(-0.24 + 0.02 * f, -0.16), T(-0.225 + 0.025 * f, 0.16), T(-0.225 - 0.025 * f, 0.16)]),
                 poly([T(-0.34, 0.0), T(-0.24, 0.0), T(-0.29, 0.0)]))
    fin_ = poly([T(-0.33, 0.0), (T(-0.30, 0.0)[0], T(-0.30, 0.0)[1] - s * 0.14), (T(-0.24, 0.0)[0], T(-0.24, 0.0)[1] - s * 0.13), T(-0.22, 0.0)])
    col = mix('#f4f4f0', '#e8c890', haze)
    cv.shape(union(wing, tail), col, bevel=s * 0.02, gloss=0.5, shadow=0.0, outline=0.6, ow=mw(0.008, 0.003))
    cv.shape(union(body, fin_), col, bevel=s * 0.03, gloss=0.5, shadow=0.0, outline=0.6, ow=mw(0.008, 0.003))
    cv.over('#3a9a4a', poly([T(0.06, -0.62), T(0.075, -0.62), T(0.115, 0.62), T(0.10, 0.62)]) * 0.8)
    cv.over('#2a3a4a', poly([T(0.38, -0.012), T(0.30, -0.03), T(0.24, -0.02), T(0.24, 0.02), T(0.30, 0.03)]) * 0.8)


@reg('splash', 'DG')
def hz_proj_dg_first_sowing():
    cv = Canvas(81109)
    hz = 0.48 if ICON else 0.42
    mars_sky(cv, hz, top='#b4b8c0', mid='#e8c08a', low='#e09a64', clouds=0.0)
    ground(cv, hz, '#c0683e', '#6a2a14', rough=0.3)
    # earlier sowings: broad faint green bands on the land
    for (y0, y1, a) in ((hz + 0.02, hz + 0.05, 0.35), (hz + 0.09, hz + 0.15, 0.3), (hz + 0.24, hz + 0.34, 0.22)):
        bm = band(y0, y1, 4.0) * np.clip(0.5 + (noise(cv.rng, 6, 2) - 0.5) * 2, 0, 1)
        cv.over('#7aa848', bm * a)
    cv.over('#7ab8e0', ell(0.84 if ICON else 1.05, hz + 0.018, mw(0.08, 0.06), 0.008) * 0.9)
    cv.add('#ffffff', ell(0.82 if ICON else 1.03, hz + 0.016, mw(0.03, 0.02), 0.003) * 0.6)
    rng = np.random.default_rng(5)
    if ICON:
        sower(cv, 0.40, 0.34, 0.62, d=-1, rng=rng, ground_y=0.80)
    else:
        sower(cv, 0.98, 0.22, 0.20, d=-1, rng=rng, ground_y=0.50, haze=0.2)
        sower(cv, -0.02, 0.28, 0.28, d=-1, rng=rng, ground_y=0.62, haze=0.1)
        sower(cv, 0.42, 0.42, 0.50, d=-1, rng=rng, ground_y=0.92)
    return fin(cv, 'gold', 'gold')


# ============================================================== DG - chronicle events (256 px)
def vault_roof(cv, y1=0.34, vp=(0.5, 0.40), sky=('#cfe4f2', '#f4eedc'), rib='#4a4440', n=6):
    """A glass barrel vault seen from inside, looking along its axis."""
    roof = band(-1, y1)
    cv.over(vgrad(sky[0], sky[1], 0.0, y1), roof)
    rm = Z()
    for i in range(n):
        t = 1.0 / (1 + i * 0.45)
        rm = union(rm, arc(vp[0], vp[1], 0.75 * t, (vp[1] + 0.05) * t * 1.1, 180, 360, 0.010 * t + 0.003))
    for a in np.linspace(195, 345, 9):
        ra = math.radians(a)
        rm = union(rm, line([(vp[0] + 0.12 * math.cos(ra), vp[1] + 0.12 * math.sin(ra) * 0.9), (vp[0] + 0.9 * math.cos(ra), vp[1] + 0.9 * math.sin(ra) * 0.9)], 0.006))
    cv.over(rib, rm * roof * 0.85)


@reg('event', 'DG')
def hz_dg_institute():
    cv = Canvas(81201)
    cv.fill(vgrad('#f2e6cc', '#c8b090', 0.25, 0.72))
    vault_roof(cv, 0.30, vp=(0.5, 0.36))
    cv.over('#d8c8a8', band(0.30, 0.34))
    win = rects([(0.08 + i * 0.12, 0.38, 0.13 + i * 0.12, 0.58) for i in range(8)])
    cv.over('#fff4d8', win * 0.85)
    cv.over(vgrad('#e8dcc4', '#bca888', 0.68, 1.0), band(0.68, 1.05))
    cv.add('#fff0d0', poly([(0.30, 0.0), (0.46, 0.0), (0.62, 0.9), (0.30, 0.9)], soft=12.0) * 0.12)
    # the crowd of the opening day
    crowd_rows(cv, -0.05, 1.05, [0.66, 0.70, 0.745], 0.13, 0.17, ['#3a4a6a', '#8a3a2a', '#2a5a3a', '#c8a050', '#5a4a6a', '#e8e0d0', '#2a2a2a'], seed=11, dens=0.9)
    # the globe of Mars as it is, and the empty pedestal for the Mars to come
    for (x, top) in ((0.30, 0.58), (0.70, 0.60)):
        cv.shape(poly([(x - 0.05, 0.86), (x - 0.035, top), (x + 0.035, top), (x + 0.05, 0.86)]), '#e8e0d0', bevel=0.012, gloss=0.3, shadow=0.35, outline=0.55, ow=0.005)
        cv.shape(rect(x - 0.075, 0.84, x + 0.075, 0.88), '#c8bca8', bevel=0.008, shadow=0.3, outline=0.5, ow=0.005)
        cv.shape(rect(x - 0.055, top - 0.02, x + 0.055, top + 0.005), '#d8ccb4', bevel=0.006, shadow=0.2, outline=0.5, ow=0.005)
    globe(cv, 'mars', 0.30, 0.44, 0.135, seed=14, light=(-0.5, -0.7, 0.55), amb=0.12, cap=0.12)
    cv.shape(arc(0.70, 0.49, 0.10, 0.10, 20, 160, 0.012), '#b08a3a', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.5, ow=0.005)
    cv.add('#fff4c8', ell(0.70, 0.47, 0.09, soft=10.0) * 0.18)
    # the long plan unrolled on the table
    cv.shape(poly([(0.04, 0.84), (0.96, 0.84), (1.0, 0.97), (0.0, 0.97)]), '#6a4426', bevel=0.012, gloss=0.3, shadow=0.35, outline=0.6, ow=0.005)
    pl = poly([(0.10, 0.835), (0.74, 0.835), (0.76, 0.93), (0.08, 0.93)])
    cv.shape(pl, '#f4ecd6', bevel=0.004, gloss=0.1, shadow=0.3, outline=0.5, ow=0.004)
    cv.over('#c0623a', ells([(0.18, 0.88, 0.05, 0.025), (0.42, 0.875, 0.06, 0.022)]) * 0.75)
    cv.over('#6aa040', ells([(0.30, 0.89, 0.05, 0.022), (0.58, 0.885, 0.05, 0.025), (0.21, 0.885, 0.02, 0.012)]) * 0.75)
    cv.over('#3a3a4a', lines([((0.12, 0.85), (0.70, 0.85)), ((0.12, 0.915), (0.72, 0.915)), ((0.36, 0.84), (0.36, 0.92)), ((0.50, 0.84), (0.50, 0.92))], 0.003) * 0.5)
    cv.shape(rrect(0.73, 0.82, 0.79, 0.94, 0.02), '#ece2c8', bevel=0.02, gloss=0.3, shadow=0.3, outline=0.55, ow=0.005)
    person(cv, 0.84, 1.08, 0.40, d=-1, body='#f2f0ea', legs='#4a5060', skin='#9a6a44', hair='#2a1e16', arm=(70, 100), arm2=(60, 95), lean=0.25, ow=0.005)
    return fin(cv)


@reg('event', 'DG')
def hz_dg_restoration():
    cv = Canvas(81202)
    K.sky(cv, 'noon', horizon=0.46, clouds=0.3)
    K.hills(cv, 0.40, '#7aa868', 0.035)
    K.hills(cv, 0.45, '#5f9050', 0.03)
    # the closed factory with its cold chimneys
    for (x, h) in ((0.66, 0.30), (0.78, 0.34), (0.90, 0.28)):
        cv.shape(poly([(x - 0.025, 0.52), (x - 0.018, 0.52 - h), (x + 0.018, 0.52 - h), (x + 0.025, 0.52)]), '#8a5a44', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.55, ow=0.005)
    cv.shape(rect(0.55, 0.40, 1.02, 0.56), '#9a6a50', bevel=0.01, gloss=0.2, shadow=0.3, outline=0.55, ow=0.005)
    cv.shape(polys([[(0.55 + i * 0.08, 0.40), (0.55 + i * 0.08, 0.34), (0.63 + i * 0.08, 0.40)] for i in range(6)]), '#5a5a62', bevel=0.006, shadow=0.15, outline=0.5, ow=0.005)
    cv.over('#2a2a30', rects([(0.58 + i * 0.07, 0.44, 0.61 + i * 0.07, 0.50) for i in range(6)]) * 0.8)
    cv.over('#5a9a40', np.clip((noise(cv.rng, 30, 3) - 0.5) * 3, 0, 1) * rect(0.55, 0.46, 1.02, 0.56) * 0.6)
    cv.over('#cfc4ac', band(0.56, 1.05))
    # the old town hall and its steps
    th = rect(-0.02, 0.20, 0.50, 0.62)
    cv.shape(th, hgrad('#f4ead6', '#c8b898', 0.0, 0.5), bevel=0.012, gloss=0.2, shadow=0.35, outline=0.55, ow=0.005)
    cv.shape(poly([(-0.04, 0.21), (0.24, 0.08), (0.52, 0.21)]), '#e8dcc0', bevel=0.012, gloss=0.2, shadow=0.3, outline=0.55, ow=0.005)
    K.columns(cv, 0.0, 0.48, 0.25, 0.60, n=6, col='#faf4e6')
    cv.over('#3a3a44', union(rect(0.20, 0.44, 0.28, 0.60), ell(0.24, 0.44, 0.04)) * 0.8)
    for i in range(5):
        y = 0.62 + i * 0.04
        cv.shape(rect(-0.04, y, 0.56 + i * 0.05, y + 0.042), '#ddd2ba' if i % 2 else '#e8dec8', bevel=0.004, gloss=0.1, shadow=0.25, outline=0.4, ow=0.004)
    crowd_rows(cv, -0.04, 0.62, [0.70, 0.76, 0.83, 0.91, 0.99], 0.14, 0.26, ['#3a4a6a', '#8a3a2a', '#2a5a3a', '#c8a050', '#5a4a6a', '#e8e0d0', '#2a2a2a', '#6a8aa0'], seed=21, dens=0.75)
    # the signing at the top of the steps
    cv.shape(rect(0.30, 0.585, 0.46, 0.60), '#6a4426', bevel=0.004, shadow=0.3, outline=0.55, ow=0.004)
    cv.shape(rect(0.33, 0.578, 0.40, 0.586), '#f6f0e0', bevel=0.002, shadow=0, outline=0.3, ow=0.003)
    person(cv, 0.42, 0.66, 0.15, d=-1, body='#2a3a5a', skin='#c08a5e', hair='#d8d0c4', arm=(80, 120), lean=0.3, ow=0.004)
    person(cv, 0.29, 0.66, 0.15, d=1, body='#8a3a2a', skin='#6e4a30', hair='#2a1e16', arm=40, ow=0.004)
    crowd_layer(cv, [(0.72, 0.70, 0.13), (0.80, 0.72, 0.14), (0.88, 0.71, 0.13), (0.96, 0.73, 0.15), (0.68, 0.80, 0.18), (0.86, 0.84, 0.2)],
                ['#5a6a8a', '#a8603a', '#3a6a4a', '#d8b060'], seed=8)
    return fin(cv)


@reg('event', 'DG')
def hz_dg_green_mars():
    cv = Canvas(81203)
    cv.fill(vgrad('#010206', '#060814'))
    starfield(cv, 80, 0.8, big=2)
    cx, cy, r = 0.64, 0.74, 0.66
    rng = np.random.default_rng(23)
    col = mars_field(rng, cx, cy, r, green=0.42, lakes=0.08, lon0=1.1, tilt=28, cap=0.06)
    cl, _ = sph(tex_noise(rng, scale=12, octaves=4), cx, cy, r, 1.3, 28)
    cm = np.clip((cl - 0.6) * 4, 0, 1) * 0.55
    col = col * (1 - cm[..., None]) + C('#f6f4f0') * cm[..., None]
    orb(cv, cx, cy, r, col, light=(-0.75, -0.6, 0.45), amb=0.04, atmo='#7fbaff', atmo_s=1.8)
    dd = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2) / r
    cv.add('#9ac8ff', np.clip(1 - np.abs(dd - 1.0) / 0.035, 0, 1) * 0.5)
    lump_ = ells([(0.16, 0.16, 0.035, 0.025), (0.175, 0.15, 0.02, 0.02)])
    cv.shape(lump_, '#9a8c80', bevel=0.012, gloss=0.2, shadow=0, outline=0.5, ow=0.004)
    return fin(cv)


@reg('event', 'DG')
def hz_dg_living_worlds():
    cv = Canvas(81204)
    cv.fill(vgrad('#3a2c24', '#c8a880', 0.0, 0.75))
    cv.over(vgrad('#8a7a64', '#5a4a3c', 0.72, 1.0), band(0.72, 1.05))
    for x in (0.03, 0.97):
        cv.shape(rect(x - 0.05, 0.0, x + 0.05, 0.80), hgrad('#e8dcc4', '#a89878', x - 0.05, x + 0.05), bevel=0.02, gloss=0.2, shadow=0.35, outline=0.55, ow=0.005)
    cv.add('#fff0c8', polys([[(0.30, 0.0), (0.42, 0.0), (0.55, 0.85), (0.38, 0.85)], [(0.62, 0.0), (0.70, 0.0), (0.80, 0.85), (0.66, 0.85)]], soft=10.0) * 0.12)
    for (x, kind, sd) in ((0.22, 'mars_green', 1), (0.50, 'venus', 2), (0.78, 'moon_green', 3)):
        cv.shape(line([(x, 0.0), (x, 0.20)], 0.004), '#3a3a3a', bevel=0, shadow=0, outline=0.3, ow=0.003)
        if kind == 'venus':
            rng = np.random.default_rng(sd)
            vc = banded_field(rng, x, 0.30, 0.11, ['#fff6d8', '#f0e0b0', '#fffaf0', '#e8d4a0', '#fff2d0'], tilt=8, green=0.0, wob=0.25)
            orb(cv, x, 0.30, 0.11, vc, light=(-0.5, -0.6, 0.6), amb=0.15, atmo='#fff0c8')
        else:
            globe(cv, kind, x, 0.30, 0.11, seed=sd, light=(-0.5, -0.6, 0.6), amb=0.15, atmo='#a8d4ff')
    for (x, coat, skin, hair) in ((0.25, '#a8462a', '#c08a5e', '#2a1e16'), (0.50, '#c8a040', '#6e4a30', '#141414'), (0.75, '#8a929c', '#f0c8a0', '#d8d0c4')):
        person(cv, x, 0.95, 0.42, d=1 if x < 0.5 else -1, body=coat, legs=darken(coat, 0.45), skin=skin, hair=hair, arm=10, coat=0.25, back=True, ow=0.005)
    return fin(cv)


@reg('event', 'DG')
def hz_dg_borealis():
    cv = Canvas(81205)
    hz = 0.46
    mars_sky(cv, hz, top='#8fb2d4', mid='#e8c690', low='#eab884', clouds=0.2)
    K.sea(cv, '#56748c', hz, glint='#fff0d8', waves=0.6)
    cl = poly([(0.52, hz + 0.06), (0.58, 0.28), (0.70, 0.22), (0.86, 0.18), (1.05, 0.16), (1.05, hz + 0.08)])
    cv.shape(cl, hgrad('#c0623a', '#7a3418', 0.55, 1.05), bevel=0.03, gloss=0.15, shadow=0.3, outline=0.55, ow=0.005)
    cv.over('#6a8a3a', cl * np.clip((noise(cv.rng, 14, 3) - 0.5) * 3, 0, 1) * 0.7)
    harbour_town(cv, 0.60, 1.02, hz + 0.07, 0.55, seed=5)
    boat(cv, 0.42, hz + 0.05, 0.10, d=-1, kind='fish', hull='#2f5a7a')
    boat(cv, 0.28, hz + 0.03, 0.08, d=1, kind='fish', hull='#8a3a2a')
    sand = poly([(-0.05, 0.80), (0.3, 0.76), (0.7, 0.78), (1.05, 0.74), (1.05, 1.05), (-0.05, 1.05)])
    cv.over(vgrad('#5a4a42', '#2a201c', 0.74, 1.0), sand)
    for k in range(3):
        cv.add('#ffffff', line([(-0.05, 0.77 - k * 0.04), (0.3, 0.73 - k * 0.04), (0.7, 0.75 - k * 0.04), (1.05, 0.71 - k * 0.04)], 0.008 + 0.003 * k, soft=3.0) * (0.75 - 0.2 * k))
    for (x, s, coat, skin, arm) in ((0.30, 0.30, '#d83a2a', '#e0b088', 10), (0.48, 0.26, '#e8b030', '#6e4a30', 140), (0.66, 0.33, '#3a6ab0', '#c08a5e', 15)):
        person(cv, x, 0.95, s, d=1, body=coat, legs='#3a3a4a', skin=skin, hair=HAIRS[int(x * 10) % 6], arm=arm, coat=0.15, maskc='#e8e8e8', ow=0.005)
    return fin(cv)


def rider(cv, x, base, s, d=1, coat='#4a5a3a', hat='#5a4a30'):
    """A ranger on a shaggy horse seen from the side."""
    beast(cv, x, base, s, 'horse', d=d, col='#8a6a48')
    sx, sy = x + d * 0.02 * s, base - 0.86 * s
    cv.shape(line([(sx, sy), (sx + d * 0.10 * s, sy + 0.22 * s), (sx + d * 0.06 * s, sy + 0.38 * s)], 0.07 * s), '#3a3a3a', bevel=0.004, shadow=0, outline=0.5, ow=0.004)
    cv.shape(poly([(sx - 0.08 * s, sy + 0.02 * s), (sx + 0.09 * s, sy + 0.02 * s), (sx + 0.07 * s, sy - 0.32 * s), (sx - 0.06 * s, sy - 0.32 * s)]), coat, bevel=0.01, gloss=0.2, shadow=0.2, outline=0.55, ow=0.004)
    cv.shape(line([(sx + d * 0.04 * s, sy - 0.28 * s), (sx + d * 0.16 * s, sy - 0.14 * s), (sx + d * 0.26 * s, sy - 0.16 * s)], 0.055 * s), coat, bevel=0.004, shadow=0, outline=0.5, ow=0.004)
    cv.shape(ell(sx, sy - 0.40 * s, 0.07 * s), '#c89a74', bevel=0.004, shadow=0, outline=0.5, ow=0.004)
    cv.shape(union(ell(sx, sy - 0.45 * s, 0.075 * s, 0.04 * s) * band(-1, sy - 0.44 * s), ell(sx, sy - 0.44 * s, 0.13 * s, 0.025 * s)), hat, bevel=0.004, shadow=0, outline=0.5, ow=0.004)


@reg('event', 'DG')
def hz_dg_mammoth():
    cv = Canvas(81206)
    hz = 0.30
    cv.fill(vgrad('#9ab8d4', '#eaeef0', 0.0, hz))
    cv.over('#ffffff', np.clip((noise(cv.rng, 3, 3) - 0.55) * 2.5, 0, 1) * (YN < hz - 0.04) * 0.5)
    rng = np.random.default_rng(16)
    trees_layer(cv, [(rng.random() * 1.1 - 0.05, hz + 0.004 * rng.random(), 0.04 + 0.02 * rng.random(), 'larch', '#b89a3a') for _ in range(60)], seed=1, ol=0.2, rim=0.05, haze=('#c8d4dc', 0.4))
    ground(cv, hz, '#e2bc5c', '#b08a3a', rough=0.2)
    rv = poly([(-0.05, 0.42), (0.40, 0.40), (1.05, 0.44), (1.05, 0.60), (0.5, 0.58), (-0.05, 0.62)])
    cv.over(vgrad('#a8d0e8', '#4a88b0', 0.40, 0.62), rv)
    cv.add('#ffffff', rv * np.clip((noise(cv.rng, 30, 2) - 0.6) * 3, 0, 1) * 0.4)
    cv.over(vgrad('#e2b84e', '#9a6a26', 0.58, 1.0), poly([(-0.05, 0.62), (0.5, 0.58), (1.05, 0.60), (1.05, 1.05), (-0.05, 1.05)]))
    herd = []
    for _ in range(40):
        y = 0.36 + 0.40 * rng.random()
        x = 0.30 + 0.75 * rng.random()
        herd.append((x, y))
    herd.sort(key=lambda t: t[1])
    for (x, y) in herd:
        s = 0.04 + 0.14 * (y - 0.34)
        inr = 0.42 < y < 0.60
        kind = 'bison' if rng.random() < 0.55 else 'horse'
        beast(cv, x, y, s, kind, d=1 if rng.random() < 0.3 else -1, flat=True, col='#c8b490' if kind == 'horse' else None)
        if inr:
            cv.add('#ffffff', ell(x, y, s * 0.5, s * 0.08, soft=3.0) * 0.6)
    hill = poly([(-0.05, 0.62), (0.10, 0.56), (0.26, 0.60), (0.40, 0.72), (0.46, 1.05), (-0.05, 1.05)])
    cv.shape(hill, vgrad('#c8a048', '#7a5420', 0.56, 1.0), bevel=0.02, gloss=0.1, shadow=0.3, outline=0.5, ow=0.004)
    rider(cv, 0.15, 0.64, 0.26, d=1)
    tufts = [((x, y), (x + (rng.random() - 0.5) * 0.02, y - 0.03)) for x, y in zip(rng.random(80), 0.62 + 0.38 * rng.random(80))]
    cv.over('#f2d880', lines(tufts, 0.004) * 0.6)
    return fin(cv)


@reg('event', 'DG')
def hz_dg_epilogue():
    cv = Canvas(81207)
    hz = 0.30
    t = np.clip(YN / hz, 0, 1)[..., None]
    cv.fill(np.clip(C('#8ab4e0') * (1 - t) ** 1.4 + C('#f2c890') * (1 - (1 - t) ** 1.4) * (1 - t ** 6) + C('#f0a070') * t ** 6, 0, 1))
    martian_sky_bodies(cv, sun=(0.12, hz - 0.01), earth=(0.24, 0.17), phobos=(0.80, 0.10), deimos=(0.92, 0.16), k=1.2)
    cv.over('#a8643c', band(hz, 0.40))
    cv.over('#6a8a3a', np.clip((noise(cv.rng, 12, 3) - 0.5) * 3, 0, 1) * band(hz + 0.01, 0.40) * 0.6)
    garden_terraces(cv, cx=0.52, cy=0.66, kr=0.28, rhos=(0.98, 0.74, 0.53, 0.35, 0.18), dh=0.032, seed=9, people=8, tree_k=0.8, warm=0.6)
    cv.add('#ff9a50', np.clip(1 - np.sqrt((XN - 0.12) ** 2 + (YN - hz) ** 2) / 0.9, 0, 1) ** 2 * 0.22)
    crowd_rows(cv, -0.05, 1.05, [0.80, 0.86, 0.92, 0.99], 0.17, 0.28, ['#e8e0d0', '#3a5a8a', '#b0402a', '#e0a030', '#2a6a4a', '#7a4a8a', '#2a2a2a'],
               seed=31, dens=0.8, arms=0.75, rim=0.4)
    return fin(cv)


# ============================================================== DC - helpers
def hab_ring(cv, x, y, rx, ry, col='#dfe6ee', w=None, hub=True, tilt=0.0):
    w = w or rx * 0.32
    m = ring(x, y, rx, ry, w)
    if tilt:
        m = rot(m, tilt, x, y)
    cv.shape(m, col, bevel=w * 0.45, depth=1.3, gloss=0.6, shadow=0.25, outline=0.55, ow=mw(0.008, 0.003))
    if hub:
        cv.shape(ell(x, y, rx * 0.22, ry * 0.3), lighten(col, 0.2), bevel=rx * 0.1, gloss=0.6, shadow=0, outline=0.45, ow=mw(0.006, 0.003))
    return m


def dove(cv, cx, cy, s, d=1, col='#f8f8f4', sprig=True):
    """A white dove in flight, wings raised, an olive sprig in its beak; d = flight direction."""
    T = lambda u, v: (cx + d * u * s, cy + v * s)
    far = poly([T(-0.02, -0.06), T(0.10, -0.10), T(0.18, -0.36), T(0.12, -0.52), T(0.02, -0.40), T(-0.06, -0.22)])
    cv.shape(far, '#c8ccd4', bevel=s * 0.04, gloss=0.3, shadow=0.2, outline=0.55, ow=mw(0.008, 0.003))
    tail = poly([T(-0.20, 0.0), T(-0.50, -0.10), T(-0.58, 0.02), T(-0.56, 0.14), T(-0.46, 0.20), T(-0.18, 0.10)])
    body = rot(ell(cx, cy, 0.28 * s, 0.12 * s), d * 14, cx, cy)
    head = ell(*T(0.30, -0.13), 0.10 * s)
    cv.shape(union(tail, body, head), col, bevel=s * 0.06, gloss=0.4, shadow=0.3, outline=0.6, ow=mw(0.008, 0.003))
    wing = poly([T(-0.16, -0.04), T(0.14, -0.06), T(0.10, -0.24), T(0.02, -0.44), T(-0.10, -0.62), T(-0.18, -0.56), T(-0.22, -0.66),
                 T(-0.30, -0.56), T(-0.36, -0.60), T(-0.40, -0.48), T(-0.46, -0.46), T(-0.42, -0.34), T(-0.30, -0.18)])
    cv.shape(wing, col, bevel=s * 0.05, gloss=0.4, shadow=0.25, outline=0.6, ow=mw(0.008, 0.003))
    cv.mul(lines([(T(-0.06, -0.20), T(-0.20, -0.52)), (T(-0.16, -0.18), T(-0.32, -0.48)), (T(0.02, -0.20), T(-0.06, -0.48))], mw(0.008, 0.003)) * wing, 0.18)
    cv.shape(poly([T(0.38, -0.16), T(0.50, -0.12), T(0.38, -0.09)]), '#d8a050', bevel=0.003, shadow=0, outline=0.5, ow=mw(0.006, 0.003))
    cv.over('#1a1a24', ell(*T(0.33, -0.15), 0.018 * s + mw(0.006, 0.0)) * 0.95)
    if sprig:
        st = [T(0.46, -0.11), T(0.54, -0.02), T(0.58, 0.10)]
        cv.shape(line(st, mw(0.012, 0.004)), '#6a5030', bevel=0, shadow=0, outline=0.4, ow=mw(0.006, 0.002))
        lv = Z()
        for (u, v, a) in ((0.50, -0.06, -30), (0.55, 0.01, 40), (0.56, 0.06, -40), (0.60, 0.11, 30)):
            p = T(u, v)
            t = math.radians(a)
            lv = union(lv, leafm([p, (p[0] + d * math.cos(t) * 0.07 * s, p[1] + math.sin(t) * 0.07 * s), (p[0] + d * math.cos(t) * 0.14 * s, p[1] + math.sin(t) * 0.14 * s)], 0.06 * s))
        cv.shape(lv, '#6a9a3a', bevel=0.004, gloss=0.3, shadow=0.15, outline=0.5, ow=mw(0.006, 0.002))
        cv.shape(ells([(*T(0.53, 0.03), 0.025 * s, 0.02 * s), (*T(0.585, 0.08), 0.025 * s, 0.02 * s)]), '#3a4a2a', bevel=0.003, gloss=0.5, shadow=0, outline=0.4, ow=mw(0.006, 0.002))


def olive_branch(cv, p0, p1, s, n=7, seed=0):
    rng = np.random.default_rng(seed)
    pts = bez(p0, ((p0[0] + p1[0]) / 2, min(p0[1], p1[1]) - 0.05), p1, 16)
    cv.shape(line(pts, mw(0.016, 0.005)), '#6a5030', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.55, ow=mw(0.008, 0.003))
    lv = Z()
    for i in range(n):
        t = 0.12 + 0.82 * i / max(1, n - 1)
        p = pts[int(t * (len(pts) - 1))]
        sg = 1 if i % 2 else -1
        a = math.atan2(p1[1] - p0[1], p1[0] - p0[0]) + sg * 0.9 + (rng.random() - 0.5) * 0.3
        L = s * (0.16 + 0.04 * rng.random())
        lv = union(lv, leafm([p, (p[0] + math.cos(a) * L * 0.5, p[1] + math.sin(a) * L * 0.5), (p[0] + math.cos(a) * L, p[1] + math.sin(a) * L)], s * 0.065))
    cv.shape(lv, hgrad('#5a8a34', '#8ab85a', p0[0], p1[0]), bevel=s * 0.02, gloss=0.35, shadow=0.25, outline=0.55, ow=mw(0.008, 0.003))
    ol = [pts[int(len(pts) * f)] for f in (0.35, 0.62, 0.85)]
    cv.shape(ells([(x + s * 0.03, y + s * 0.04, s * 0.035, s * 0.028) for (x, y) in ol]), '#3a4a24', bevel=s * 0.015, gloss=0.6, shadow=0.2, outline=0.5, ow=mw(0.006, 0.003))


def planet_emblem(cv, x, y, r, col='#e8c060', ring_col=None, ow=None):
    """A ringed-planet sign: disc with a tilted ring."""
    ring_col = ring_col or col
    rg = rot(ring(x, y, r * 1.75, r * 0.5, r * 0.22), 18, x, y)
    cv.shape(rg * rot(rect(-1, -1, 3, y), 18, x, y), darken(ring_col, 0.2), bevel=r * 0.08, gloss=0.5, shadow=0, outline=0.5, ow=ow or mw(0.006, 0.003))
    cv.shape(ell(x, y, r), col, bevel=r * 0.4, depth=1.3, gloss=0.6, shadow=0.2, outline=0.55, ow=ow or mw(0.006, 0.003))
    cv.shape(rg * rot(rect(-1, y, 3, 3), 18, x, y), ring_col, bevel=r * 0.08, gloss=0.6, shadow=0.1, outline=0.5, ow=ow or mw(0.006, 0.003))


def gavel(cv, x0, y0, x1, y1, hl, hw, sun=True, wood='#5a3418'):
    """Gavel: handle from (x0, y0) to (x1, y1); head of length hl and thickness hw across the handle's end."""
    a = math.degrees(math.atan2(-(y1 - y0), x1 - x0))
    cv.shape(line([(x0, y0), (x1, y1)], hw * 0.32), wood, bevel=hw * 0.12, gloss=0.5, shadow=0.35, outline=0.6, ow=mw(0.008, 0.003))
    cv.shape(ell(x0, y0, hw * 0.24), lighten(wood, 0.1), bevel=hw * 0.1, gloss=0.5, shadow=0, outline=0.55, ow=mw(0.008, 0.003))
    P = rotf(x1, y1, a + 90)
    head = polys([[P(-hl / 2, -hw / 2), P(hl / 2, -hw / 2), P(hl / 2, hw / 2), P(-hl / 2, hw / 2)]])
    cv.shape(head, hgrad(lighten(wood, 0.15), darken(wood, 0.2), x1 - hl, x1 + hl), bevel=hw * 0.3, depth=1.3, gloss=0.5, shadow=0.3, outline=0.6, ow=mw(0.008, 0.003))
    for f in (-0.32, 0.32):
        cv.shape(polys([[P(hl * f - hl * 0.05, -hw * 0.52), P(hl * f + hl * 0.05, -hw * 0.52), P(hl * f + hl * 0.05, hw * 0.52), P(hl * f - hl * 0.05, hw * 0.52)]]),
                 '#d8b050', bevel=hw * 0.08, gloss=0.7, shadow=0, outline=0.5, ow=mw(0.006, 0.003))
    if sun:
        ex, ey = P(hl / 2, 0)
        cv.shape(ell(ex, ey, hw * 0.16, hw * 0.5), '#e8c050', bevel=hw * 0.08, gloss=0.7, shadow=0, outline=0.5, ow=mw(0.006, 0.003))
        cv.add('#fff0a0', ell(ex, ey, hw * 0.07, hw * 0.22) * 0.8)


def hab_corridor(cv, wall='#aeb8c4', floor='#6a7480', light='#e8f4ff', up=0.22):
    """Interior of a habitat corridor whose floor curves upward into the distance."""
    cv.fill(vgrad('#3a4450', '#1a2028', 0.0, 1.0))
    cv.over(vgrad(lighten(wall, 0.1), darken(wall, 0.25), 0.0, 0.8), band(-1, 2))
    fl = Z()
    prof = 0.80 - up * np.clip((XN - 0.0) / 1.0, 0, 1) ** 2
    fl = (YN > prof).astype(np.float32)
    fl = ndi.gaussian_filter(fl, 1.0)
    cv.over(vgrad(darken(floor, 0.2), floor, 0.5, 1.0), fl)
    cv.add(light, np.clip(1 - np.abs(YN - (prof - 0.72)) / 0.02, 0, 1) * 0.6)
    cv.mul(np.clip(1 - np.abs(YN - prof) / 0.006, 0, 1), 0.4)
    for x in np.linspace(0.05, 0.95, 7):
        y = 0.80 - up * x ** 2
        cv.mul(rect(x - 0.004, y - 0.72, x + 0.004, y), 0.2)
    return prof


# ============================================================== DC - technologies
@reg('icon', 'DC')
def hz_tech_weighted_representation():
    cv = Canvas(82001)
    cv.fill(rgrad(0.5, 0.42, 0.9, '#24407a', '#070c22'))
    starfield(cv, 14, 0.5, big=0)
    gold = '#e8c050'
    cv.shape(rrect(0.36, 0.85, 0.64, 0.91, 0.02), gold, bevel=0.02, gloss=0.6, shadow=0.35, outline=0.6)
    cv.shape(rect(0.485, 0.25, 0.515, 0.86), gold, bevel=0.012, gloss=0.6, shadow=0.3, outline=0.6)
    for (px, sx) in ((0.19, -1), (0.81, 1)):
        cv.shape(lines([((px, 0.28), (px - 0.12, 0.64)), ((px, 0.28), (px + 0.12, 0.64))], 0.008), '#b89a50', bevel=0.003, shadow=0.15, outline=0.45)
    cv.shape(line([(0.17, 0.27), (0.83, 0.27)], 0.032), gold, bevel=0.012, gloss=0.7, shadow=0.35, outline=0.6)
    cv.shape(ell(0.5, 0.25, 0.038), gold, bevel=0.018, gloss=0.8, shadow=0.2, outline=0.6)
    globe(cv, 'earth', 0.19, 0.525, 0.115, seed=71, light=(-0.6, -0.6, 0.6), amb=0.15, land=0.35, cloud=0.3)
    for (x, y) in ((0.74, 0.605), (0.81, 0.605), (0.88, 0.605), (0.775, 0.545), (0.845, 0.545), (0.81, 0.485)):
        hab_ring(cv, x, y, 0.036, 0.024, col='#e4eaf0', w=0.016, hub=True)
    for px in (0.19, 0.81):
        pan = ell(px, 0.635, 0.135, 0.045) * band(0.62, 2)
        cv.shape(union(pan, ell(px, 0.635, 0.135, 0.016)), gold, bevel=0.012, gloss=0.6, shadow=0.3, outline=0.6)
    return fin(cv, 'azure')


@reg('icon', 'DC')
def hz_tech_verification_regimes():
    cv = Canvas(82002)
    K.interior(cv, '#151a22', '#3f4a58', 0.45, 0.45)
    orb_ = rot(ring(0.5, 0.52, 0.40, 0.17, 0.012), 12, 0.5, 0.52)
    pts = []
    for a in np.linspace(0, 360, 34, endpoint=False):
        t = math.radians(a)
        x, y = 0.40 * math.cos(t), 0.17 * math.sin(t)
        c, s_ = math.cos(math.radians(12)), math.sin(math.radians(12))
        pts.append((0.5 + x * c + y * s_, 0.52 - x * s_ + y * c))
    cv.over('#e8c070', ells([(x, y, 0.011, 0.011) for (x, y) in pts]) * 0.85)
    m = ells([(0.42, 0.47, 0.11, 0.085), (0.36, 0.44, 0.06, 0.05), (0.47, 0.51, 0.07, 0.05)])
    cv.shape(m, '#8a8278', bevel=0.04, depth=1.3, gloss=0.2, shadow=0.35, outline=0.6)
    cv.mul(ells([(0.40, 0.45, 0.022, 0.016), (0.46, 0.50, 0.016, 0.012), (0.37, 0.50, 0.012, 0.01)]), 0.35)
    sx, sy = pts[22]
    seal = ells([(sx, sy, 0.075, 0.07), (sx + 0.03, sy + 0.04, 0.04, 0.035), (sx - 0.04, sy + 0.03, 0.035, 0.03)])
    cv.shape(seal, '#b0281e', bevel=0.03, gloss=0.5, shadow=0.35, outline=0.6)
    cv.shape(ell(sx, sy, 0.045), '#c8382a', bevel=0.012, depth=-1.0, gloss=0.3, shadow=0, outline=0.4)
    cv.over('#7a1a12', ring(sx, sy, 0.03, 0.03, 0.008) * 0.8)
    lens = magnifier(cv, 0.43, 0.46, 0.19, ang=-48, rimc='#9aa4b0', handle='#2a2a30', glass='#ffd890', tint=0.18)
    cv.add('#ffe0a0', lens * 0.08)
    return fin(cv, 'azure')


@reg('icon', 'DC')
def hz_tech_perpetual_peace():
    cv = Canvas(82003)
    cv.fill(rgrad(0.5, 0.55, 0.85, '#1e3470', '#060a1e'))
    starfield(cv, 20, 0.6, big=0)
    cx, cy = 0.5, 0.64
    cv.over('#e8c870', ring(cx, cy, 0.38, 0.15, 0.008) * 0.55)
    gold_sun(cv, cx, cy, 0.075, rays=12, rl=1.6)
    cols = ['#c8643a', '#3f7fd0', '#e8c877', '#9fe6ea', '#d9b48a', '#b9b9b4']
    for i, a in enumerate(np.linspace(200, 520, 6, endpoint=False)):
        t = math.radians(a)
        x, y = cx + 0.38 * math.cos(t), cy + 0.15 * math.sin(t)
        orb(cv, x, y, 0.038, cols[i], light=(-(x - cx), -(y - cy) - 0.2, 0.4), amb=0.15)
    dove(cv, 0.52, 0.36, 0.48, d=1)
    return fin(cv, 'azure')


@reg('icon', 'DC')
def hz_tech_stellar_commons():
    cv = Canvas(82004)
    cv.fill(rgrad(0.5, 0.5, 0.8, '#bfe2f6', '#3a7ab8'))
    cx, cy = 0.5, 0.5
    cv.glow(ell(cx, cy, 0.2), '#fff2b0', 0.12, 0.8)
    n = 6
    for i in range(n):
        phi = -90 + 360.0 * i / n
        t = math.radians(phi)
        hx, hy = cx + 0.13 * math.cos(t), cy + 0.13 * math.sin(t)
        hm, sm = hand_front(hx, hy, 0.24, ang=270 - phi, spread=8, thumb=1, sleeve=False, fingers=(0.34, 0.40, 0.38, 0.30))
        cv.shape(hm, hgrad('#ffe08a', '#e0a030', cx - 0.4, cx + 0.4), bevel=0.02, gloss=0.6, shadow=0.3, outline=0.55)
    for i in range(n):
        phi = -90 + 360.0 * (i + 0.5) / n
        t = math.radians(phi)
        x, y = cx + 0.355 * math.cos(t), cy + 0.355 * math.sin(t)
        cv.glow(ell(x, y, 0.035), '#ffffff', 0.03, 0.9)
        cv.shape(ell(x, y, 0.032), rgrad(x - 0.01, y - 0.01, 0.05, '#ffffff', '#cfe8ff'), bevel=0.012, gloss=0.6, shadow=0.15, outline=0.4)
    gold_sun(cv, cx, cy, 0.135, rays=0 or 12, rl=1.18, inner=0.9, glow=0.6)
    return fin(cv, 'azure')


# ============================================================== DC - granted markers and the Long Peace
@reg('icon', 'DC')
def hz_concord_speaker():
    cv = Canvas(82005)
    K.interior(cv, '#1e140c', '#5a3a22', 0.5, 0.45)
    X.book(cv, 0.5, 0.60, 0.84, cover='#2a3a6a', pages='#f2e6c8')
    gavel(cv, 0.24, 0.84, 0.62, 0.42, 0.34, 0.14)
    return fin(cv, 'silver')


@reg('icon', 'DC')
def hz_concord_charter():
    cv = Canvas(82006)
    K.interior(cv, '#0e1630', '#2f4a80', 0.5, 0.45)
    y, r = 0.50, 0.12
    body = rrect(0.12, y - r, 0.88, y + r, r * 0.9)
    cv.shape(body, vgrad('#f8eed4', '#c8b080', y - r, y + r), bevel=r * 0.7, depth=1.4, gloss=0.4, shadow=0.4, outline=0.6)
    for x in (0.12, 0.88):
        cv.shape(ell(x, y, r * 0.42, r), '#e8d8b0', bevel=r * 0.2, gloss=0.3, shadow=0, outline=0.55)
        cv.over('#a88a5a', ring(x, y, r * 0.25, r * 0.6, 0.01) * 0.8)
        cv.over('#a88a5a', ring(x, y, r * 0.12, r * 0.3, 0.008) * 0.8)
    rb = rect(0.42, y - r - 0.01, 0.50, y + r + 0.01)
    cv.shape(rb, '#2f5ab0', bevel=0.01, gloss=0.5, shadow=0.2, outline=0.55)
    tails = polys([[(0.44, y + 0.08), (0.48, y + 0.08), (0.42, 0.86), (0.38, 0.82)], [(0.46, y + 0.08), (0.50, y + 0.08), (0.56, 0.84), (0.51, 0.87)]])
    cv.shape(tails, '#2a50a0', bevel=0.008, gloss=0.5, shadow=0.3, outline=0.55)
    seal = ells([(0.46, y + 0.06, 0.10, 0.095), (0.52, y + 0.10, 0.05, 0.045), (0.40, y + 0.10, 0.045, 0.04)])
    cv.shape(seal, '#d8a830', bevel=0.035, gloss=0.6, shadow=0.35, outline=0.6)
    cv.shape(ell(0.46, y + 0.06, 0.065), '#e8c050', bevel=0.012, depth=-1.0, gloss=0.4, shadow=0, outline=0.4)
    cv.shape(star(0.46, y + 0.06, 0.055, 12, inner=0.62), '#b8861e', bevel=0.006, depth=-1.0, gloss=0.3, shadow=0, outline=0.3)
    cv.shape(ell(0.46, y + 0.06, 0.03), '#f2d270', bevel=0.012, gloss=0.6, shadow=0, outline=0.4)
    return fin(cv, 'silver')


@reg('icon', 'DC')
def hz_concord_open_skies():
    cv = Canvas(82007)
    cv.fill(vgrad('#c8bca8', '#8a7e6c', 0.0, 1.0))
    cv.img = np.clip(cv.img * (0.9 + 0.2 * noise(cv.rng, 18, 3)[..., None]), 0, 1)
    x0, y0, x1, y1 = 0.27, 0.17, 0.73, 0.83
    cv.shape(rect(x0 - 0.04, y0 - 0.04, x1 + 0.04, y1 + 0.04), '#e8eef4', bevel=0.02, gloss=0.4, shadow=0.4, outline=0.6)
    op = rect(x0, y0, x1, y1)
    cv.over(vgrad('#3a7ad0', '#bfe4f8', y0, y1), op)
    cv.over('#ffffff', np.clip((noise(cv.rng, 7, 3) - 0.55) * 3, 0, 1) * op * 0.7)
    for (xa, xb) in ((x0, 0.07), (x1, 0.93)):
        sh = poly([(xa, y0), (xb, y0 + 0.08), (xb, y1 - 0.08), (xa, y1)])
        cv.shape(sh, '#6ab4e8', bevel=0.02, gloss=0.5, shadow=0.35, outline=0.6)
        pane = poly([(xa + (xb - xa) * 0.2, y0 + 0.07), (xa + (xb - xa) * 0.8, y0 + 0.11), (xa + (xb - xa) * 0.8, y1 - 0.11), (xa + (xb - xa) * 0.2, y1 - 0.07)])
        cv.over('#d8f0ff', pane * 0.75)
        cv.over('#4a8ac8', lines([((xa + (xb - xa) * 0.2, (y0 + y1) / 2), (xa + (xb - xa) * 0.8, (y0 + y1) / 2))], 0.014) * 0.9)
    # a small spacecraft and a bird flying out side by side
    sc = rot(union(rrect(0.42, 0.40, 0.62, 0.45, 0.02), poly([(0.62, 0.40), (0.68, 0.425), (0.62, 0.45)]), poly([(0.44, 0.45), (0.50, 0.45), (0.46, 0.50), (0.42, 0.50)])), 25, 0.52, 0.43)
    cv.shape(sc, '#f4f4f0', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.6)
    cv.glow(ell(0.40, 0.48, 0.02), '#9fd8ff', 0.02, 0.9)
    bd = union(poly([(0.42, 0.66), (0.50, 0.60), (0.56, 0.62), (0.50, 0.66)]), poly([(0.46, 0.63), (0.52, 0.52), (0.55, 0.53), (0.52, 0.63)]),
               poly([(0.47, 0.65), (0.42, 0.72), (0.45, 0.72), (0.51, 0.65)]))
    cv.shape(bd, '#2a3440', bevel=0.008, gloss=0.4, shadow=0.3, outline=0.55)
    cv.over('#f4f0e8', poly([(0.50, 0.645), (0.56, 0.62), (0.53, 0.655)]) * 0.9)
    return fin(cv, 'silver')


@reg('icon', 'DC')
def hz_long_peace():
    cv = Canvas(82008)
    K.interior(cv, '#121a2c', '#34486c', 0.5, 0.42)
    top = poly([(0.16, 0.50), (0.56, 0.36), (0.88, 0.50), (0.48, 0.66)])
    side = poly([(0.16, 0.50), (0.48, 0.66), (0.48, 0.74), (0.16, 0.58)])
    pages = poly([(0.48, 0.66), (0.88, 0.50), (0.88, 0.58), (0.48, 0.74)])
    cv.shape(union(top, side, pages), '#1e3a7a', bevel=0.01, gloss=0.2, shadow=0.45, outline=0.6)
    cv.shape(pages, vgrad('#f4ead0', '#c8b890', 0.5, 0.74), bevel=0.004, gloss=0.1, shadow=0, outline=0.4)
    cv.mul(lines([((0.50, 0.665 + k * 0.015), (0.87, 0.505 + k * 0.015)) for k in range(4)], 0.004) * pages, 0.25)
    cv.shape(side, '#162c60', bevel=0.012, gloss=0.4, shadow=0, outline=0.5)
    cv.shape(top, hgrad('#2f56a8', '#1a3470', 0.16, 0.88), bevel=0.02, gloss=0.4, shadow=0, outline=0.55)
    cv.over('#d8b050', ring(0.52, 0.51, 0.20, 0.08, 0.008) * 0.7)
    gold_sun(cv, 0.52, 0.51, 0.05, rays=12, rl=1.6, glow=0.4)
    olive_branch(cv, (0.12, 0.74), (0.86, 0.30), 0.62, n=9, seed=4)
    return fin(cv, 'steel')


# ============================================================== DC - ordinary buildings
@reg('icon', 'DC')
def hz_habitat_legation():
    cv = Canvas(82101)
    hab_corridor(cv, up=0.20)
    door = rrect(0.56, 0.18, 0.90, 0.84, 0.08)
    cv.shape(door, hgrad('#c8d0d8', '#7a848e', 0.56, 0.9), bevel=0.04, gloss=0.5, shadow=0.4, outline=0.6)
    cv.shape(rrect(0.61, 0.24, 0.85, 0.78, 0.06), '#9aa4b0', bevel=0.02, depth=-1.0, gloss=0.3, shadow=0, outline=0.5)
    cv.shape(ell(0.73, 0.38, 0.06), '#2a3a50', bevel=0.012, gloss=0.6, shadow=0, outline=0.5)
    cv.add('#7ac8ff', ell(0.73, 0.38, 0.045) * 0.35)
    wh = ring(0.73, 0.60, 0.07, 0.07, 0.014)
    for a in (0, 60, 120):
        wh = union(wh, rot(rect(0.725, 0.53, 0.735, 0.67), a, 0.73, 0.60))
    cv.shape(wh, '#e0503a', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.55)
    cv.glow(rect(0.60, 0.17, 0.70, 0.19), '#5aff9a', 0.02, 0.8)
    pl = rrect(0.14, 0.30, 0.46, 0.56, 0.02)
    cv.shape(pl, rgrad(0.22, 0.34, 0.4, '#f6dc8a', '#a8782a'), bevel=0.02, gloss=0.7, shadow=0.4, outline=0.6)
    cv.over('#7a5418', ring(0.30, 0.43, 0.15, 0.115, 0.006) * 0.6)
    planet_emblem(cv, 0.30, 0.43, 0.055, col='#c89a3a', ring_col='#8a6420')
    for (x, y) in ((0.17, 0.33), (0.43, 0.33), (0.17, 0.53), (0.43, 0.53)):
        cv.shape(ell(x, y, 0.01), '#8a6a2a', bevel=0.004, shadow=0, outline=0.3)
    return fin(cv, 'steel')


@reg('icon', 'DC')
def hz_constituency_office():
    cv = Canvas(82102)
    cv.fill(hgrad('#8a96a4', '#4a5460', 0.0, 1.0))
    for i in range(6):
        x = 0.02 + i * 0.19
        cv.shape(rect(x, -0.05, x + 0.17, 1.05), hgrad('#a8b2be', '#6a7480', x, x + 0.17), bevel=0.02, gloss=0.3, shadow=0.2, outline=0.4)
    cv.mul(np.clip(1 - np.abs(XN - 0.5) / 0.6, 0, 1) * 0 + (1 - np.cos((XN - 0.5) * 2.4)) * 0.6, 0.5)
    cv.shape(rrect(0.22, 0.52, 0.78, 0.70, 0.03), '#5a6470', bevel=0.02, gloss=0.4, shadow=0.35, outline=0.6)
    slot = rrect(0.30, 0.585, 0.70, 0.625, 0.01)
    cv.shape(slot, '#0a0c10', bevel=0.01, depth=-1.0, gloss=0, shadow=0, outline=0.5)
    cv.glow(rect(0.30, 0.66, 0.70, 0.675), '#5aff8a', 0.02, 0.8)
    cv.shape(rect(0.30, 0.655, 0.70, 0.672), '#3ad870', bevel=0.004, gloss=0.6, shadow=0, outline=0.4)
    sl = rot(rect(0.40, 0.36, 0.60, 0.605), -8, 0.5, 0.6)
    cv.shape(sl * (YN < 0.60), '#fbfbf6', bevel=0.012, gloss=0.3, shadow=0.35, outline=0.6)
    cv.over('#3aa860', rot(rect(0.44, 0.40, 0.48, 0.44), -8, 0.5, 0.6) * 0.95)
    cv.over('#7a8490', rot(rects([(0.50, 0.405, 0.57, 0.415), (0.44, 0.47, 0.57, 0.48), (0.44, 0.52, 0.55, 0.53)]), -8, 0.5, 0.6) * 0.8)
    bb = union(rrect(0.56, 0.10, 0.88, 0.30, 0.08), poly([(0.62, 0.28), (0.66, 0.28), (0.58, 0.37)]))
    cv.shape(bb, '#ffffff', bevel=0.02, gloss=0.3, shadow=0.35, outline=0.6)
    cv.shape(ells([(0.65, 0.20, 0.022, 0.022), (0.72, 0.20, 0.022, 0.022), (0.79, 0.20, 0.022, 0.022)]), '#3aa860', bevel=0.008, gloss=0.5, shadow=0, outline=0.4)
    return fin(cv, 'steel')


@reg('icon', 'DC')
def hz_verification_inspectorate():
    cv = Canvas(82103)
    K.interior(cv, '#1c2026', '#4a5462', 0.4, 0.4)
    cv.shape(rect(-0.05, 0.18, 0.55, 0.26), '#7a8490', bevel=0.03, gloss=0.5, shadow=0.35, outline=0.6)
    cv.shape(rect(0.24, 0.26, 0.30, 0.34), '#6a7480', bevel=0.01, gloss=0.4, shadow=0.3, outline=0.6)
    vx, vy = 0.27, 0.40
    wh = ring(vx, vy, 0.15, 0.15, 0.035)
    for a in (0, 60, 120):
        wh = union(wh, rot(rect(vx - 0.012, vy - 0.15, vx + 0.012, vy + 0.15), a, vx, vy))
    cv.shape(wh, '#e0602a', bevel=0.014, gloss=0.5, shadow=0.35, outline=0.6)
    cv.shape(ell(vx, vy, 0.035), '#c04a1a', bevel=0.012, gloss=0.5, shadow=0, outline=0.55)
    cv.shape(line([(vx + 0.10, vy + 0.11), (vx + 0.06, vy + 0.26), (vx + 0.09, vy + 0.33)], 0.008), '#c8ccd2', bevel=0.003, shadow=0.2, outline=0.45)
    tg = rrect(vx - 0.02, vy + 0.32, vx + 0.20, vy + 0.47, 0.02)
    cv.shape(tg, rgrad(vx + 0.03, vy + 0.35, 0.2, '#f0f4f8', '#8a96a4'), bevel=0.015, gloss=0.7, shadow=0.35, outline=0.6)
    cv.shape(ell(vx + 0.02, vy + 0.36, 0.014), '#4a5462', bevel=0.004, depth=-1.0, shadow=0, outline=0.4)
    cv.mul(ells([(vx + 0.06 + i * 0.03, vy + 0.43, 0.008, 0.008) for i in range(4)]), 0.45)
    cb = rrect(0.56, 0.30, 0.92, 0.92, 0.02)
    cv.shape(cb, '#8a6a44', bevel=0.02, gloss=0.3, shadow=0.4, outline=0.6)
    pp = rect(0.60, 0.36, 0.88, 0.89)
    cv.shape(pp, '#fbfaf4', bevel=0.006, gloss=0.1, shadow=0.15, outline=0.4)
    for k in range(5):
        y = 0.44 + k * 0.09
        cv.shape(lines([((0.63, y), (0.65, y + 0.02), (0.69, y - 0.025))], 0.014), '#e0602a', bevel=0, shadow=0, outline=0.3)
        cv.over('#8a96a4', rect(0.72, y - 0.006, 0.85, y + 0.006) * 0.8)
    cv.shape(rrect(0.66, 0.27, 0.82, 0.35, 0.015), '#c8ccd2', bevel=0.012, gloss=0.7, shadow=0.3, outline=0.6)
    return fin(cv, 'steel')


@reg('icon', 'DC')
def hz_trajectory_monitoring_station():
    cv = Canvas(82104)
    cv.fill(vgrad('#020410', '#0a1028'))
    starfield(cv, 26, 0.7, big=1)
    K.limb(cv, 'earth', 0.88, 0.9)
    old = bez((0.08, 0.62), (0.40, 0.18), (0.70, 0.30), 30)
    cv.over('#7ad0a0', ells([(x, y, 0.01, 0.01) for (x, y) in old[::2]]) * 0.55)
    p = old[18]
    new = bez(p, (0.78, 0.36), (0.94, 0.14), 16)
    cv.over('#5aff9a', ells([(x, y, 0.014, 0.014) for (x, y) in new[::2]]) * 0.95)
    cv.glow(ells([(x, y, 0.014, 0.014) for (x, y) in new[::2]]), '#3aff7a', 0.02, 0.6)
    cv.shape(line([p, (p[0], p[1] - 0.16)], 0.012), '#e8e8e8', bevel=0.003, shadow=0.2, outline=0.5)
    cv.shape(poly([(p[0], p[1] - 0.16), (p[0] + 0.10, p[1] - 0.13), (p[0], p[1] - 0.09)]), '#e0302a', bevel=0.008, gloss=0.5, shadow=0.2, outline=0.55)
    X.dish(cv, 0.30, 0.90, 0.56, col='#f2f4f6', ang=-30)
    return fin(cv, 'steel')


@reg('icon', 'DC')
def hz_light_rights_registry():
    cv = Canvas(82105)
    cv.fill(full3('#7a3a2a'))
    br = Z()
    for r in range(16):
        y = r * 0.065
        off = 0.06 if r % 2 else 0.0
        br = union(br, rect(-0.05, y, 1.05, y + 0.006))
        for c in range(9):
            x = off + c * 0.12
            br = union(br, rect(x, y, x + 0.006, y + 0.065))
    cv.img = np.clip(cv.img * (0.8 + 0.4 * noise(cv.rng, 30, 2)[..., None]), 0, 1)
    cv.over('#4a2018', br * 0.6)
    x0, y0, x1, y1 = 0.26, 0.34, 0.74, 0.90
    cv.shape(rect(x0 - 0.03, y0 - 0.03, x1 + 0.03, y1 + 0.02), '#f2eee4', bevel=0.015, gloss=0.3, shadow=0.4, outline=0.6)
    gl = rect(x0, y0, x1, y1)
    cv.over(vgrad('#fff6d0', '#ffe8a0', y0, y1), gl)
    cv.shape(sub(rect(x0, y0, x1, y1), union(rect(x0 + 0.03, y0 + 0.03, x0 + 0.225, (y0 + y1) / 2 - 0.015), rect(x0 + 0.255, y0 + 0.03, x1 - 0.03, (y0 + y1) / 2 - 0.015),
                                             rect(x0 + 0.03, (y0 + y1) / 2 + 0.015, x0 + 0.225, y1 - 0.03), rect(x0 + 0.255, (y0 + y1) / 2 + 0.015, x1 - 0.03, y1 - 0.03))),
             '#f6f2ea', bevel=0.008, gloss=0.3, shadow=0.2, outline=0.5)
    cv.add('#fff4c0', poly([(x0, y0), (x1, y0), (1.1, 1.2), (0.3, 1.2)], soft=6.0) * 0.25)
    cv.shape(rrect(0.36, 0.10, 0.64, 0.26, 0.02), '#2a2a30', bevel=0.012, gloss=0.4, shadow=0.35, outline=0.6)
    gold_sun(cv, 0.5, 0.18, 0.045, rays=12, rl=1.6, glow=0.5)
    return fin(cv, 'steel')


@reg('icon', 'DC')
def hz_commons_dividend_office():
    cv = Canvas(82106)
    cv.fill(rgrad(0.5, 0.35, 0.9, '#9ac8ec', '#1f4a8a'))
    rng = np.random.default_rng(6)
    for i, x in enumerate(np.linspace(0.10, 0.90, 6)):
        hm, sm = hand_front(x, 0.98, 0.17, ang=(x - 0.5) * -30, spread=9, thumb=1 if i % 2 else -1)
        cv.shape(sm, ['#3a5a8a', '#b0402a', '#3a7a4a', '#e0a030', '#7a4a8a', '#5a6a7a'][i], bevel=0.02, gloss=0.2, shadow=0.3, outline=0.55)
        cv.shape(hm, SKINS[(i * 3 + 1) % 6], bevel=0.018, gloss=0.3, shadow=0.3, outline=0.55)
    hm, sm = hand_side(0.46, 0.60, 0.40, d=1, cup=0.10)
    cv.shape(sm, '#e8e2d6', bevel=0.03, gloss=0.3, shadow=0.35, outline=0.6)
    cv.shape(hm, '#c08a5e', bevel=0.03, gloss=0.35, shadow=0.35, outline=0.6)
    cv.add('#ffffff', lines([((0.52, 0.12), (0.52, 0.20)), ((0.62, 0.10), (0.62, 0.18)), ((0.42, 0.11), (0.42, 0.18))], 0.008) * 0.5)
    cv.shape(ell(0.55, 0.34, 0.12, 0.115), rgrad(0.51, 0.30, 0.16, '#fff0a0', '#c8901e'), bevel=0.035, gloss=0.7, shadow=0.35, outline=0.6)
    cv.over('#a8781a', ring(0.55, 0.34, 0.095, 0.09, 0.008) * 0.8)
    cv.shape(star(0.55, 0.34, 0.06, 10, inner=0.6), '#b07e1e', bevel=0.006, depth=-1.0, gloss=0.3, shadow=0, outline=0.3)
    cv.shape(ell(0.55, 0.34, 0.032), '#f6d870', bevel=0.012, gloss=0.6, shadow=0, outline=0.35)
    return fin(cv, 'steel')


@reg('icon', 'DC')
def hz_truce_observer_post():
    cv = Canvas(82107)
    cv.fill(full3('#3a4450'))
    win = rrect(0.08, 0.08, 0.92, 0.66, 0.06)
    cv.shape(rrect(0.05, 0.05, 0.95, 0.69, 0.07), '#8a96a4', bevel=0.02, gloss=0.4, shadow=0.3, outline=0.6)
    cv.over(vgrad('#020410', '#0c1430'), win)
    starfield(cv, 30, 0.7, mask=win, big=0)
    globe(cv, 'mars', 0.74, 0.30, 0.12, seed=4, light=(-0.7, -0.4, 0.5), amb=0.06)
    glowdot(cv, 0.90, 0.50, 0.01, '#ffe8b0', g=3.0)
    cv.add('#ffffff', poly([(0.12, 0.10), (0.30, 0.10), (0.16, 0.62), (0.10, 0.62)], soft=4.0) * win * 0.08)
    cv.shape(rect(-0.05, 0.64, 1.05, 0.74), vgrad('#c8d0d8', '#7a848e', 0.64, 0.74), bevel=0.02, gloss=0.5, shadow=0.3, outline=0.6)
    cv.over(vgrad('#4a5460', '#2a3038', 0.74, 1.0), band(0.74, 1.05))
    hx, hy = 0.34, 0.66
    hm = union(ell(hx, hy, 0.22, 0.20) * band(-1, hy), ell(hx, hy, 0.25, 0.04))
    cv.shape(hm, rgrad(hx - 0.08, hy - 0.14, 0.32, '#e8f4ff', '#6aa4d8'), bevel=0.06, depth=1.4, gloss=0.7, shadow=0.4, outline=0.6)
    gold_sun(cv, hx, hy - 0.10, 0.032, rays=12, rl=1.6, glow=0.0)
    bx, by = 0.74, 0.62
    for dx in (-0.065, 0.065):
        cv.shape(rrect(bx + dx - 0.055, by - 0.13, bx + dx + 0.055, by + 0.02, 0.02), '#22262c', bevel=0.02, gloss=0.5, shadow=0.35, outline=0.6)
        cv.shape(ell(bx + dx, by - 0.13, 0.05, 0.022), '#3a6a9a', bevel=0.006, gloss=0.8, shadow=0, outline=0.5)
    cv.shape(rect(bx - 0.02, by - 0.10, bx + 0.02, by - 0.04), '#3a3e44', bevel=0.006, shadow=0, outline=0.4)
    return fin(cv, 'steel')


ENVOY_FLAGS = [('#6a3aa8', 'ring', '#ffffff'), ('#1f8a8a', 'dot', '#f2c040'), ('#e07a2a', 'band', '#ffffff'), ('#2a6a3a', 'ring', '#d8dce0'),
               ('#a82a4a', 'planet', '#f2e6c8'), ('#2a4a9a', 'band', '#f2c040'), ('#c8a020', 'dot', '#2a2a5a'), ('#3a3a3a', 'ring', '#e07a2a')]


def envoy_flag(cv, x, y, w, h, spec, ow=None):
    """A banner of an invented world (never a present-day flag): field + ring / dot / diagonal band / planet."""
    field, kind, c2 = spec
    fm = rect(x, y, x + w, y + h)
    cv.shape(fm, field, bevel=min(w, h) * 0.08, gloss=0.3, shadow=0.25, outline=0.5, ow=ow or mw(0.006, 0.003))
    cx, cy = x + w / 2, y + h / 2
    if kind == 'ring':
        cv.over(c2, ring(cx, cy, h * 0.28, h * 0.28, h * 0.1) * fm)
    elif kind == 'dot':
        cv.over(c2, ell(x + w * 0.3, cy, h * 0.18) * fm)
        cv.over(c2, rect(x + w * 0.55, y, x + w * 0.62, y + h) * fm)
    elif kind == 'band':
        cv.over(c2, poly([(x, y + h * 0.75), (x + w * 0.75, y), (x + w, y), (x + w, y + h * 0.25), (x + w * 0.25, y + h), (x, y + h)]) * fm * 0.95)
    else:
        cv.over(c2, ell(cx, cy, h * 0.2) * fm)
        cv.over(c2, rot(ring(cx, cy, h * 0.36, h * 0.1, h * 0.05), 15, cx, cy) * fm)


@reg('icon', 'DC')
def hz_envoys_quarter():
    cv = Canvas(82108)
    cv.fill(vgrad('#e2eaf0', '#f6f2e8', 0.0, 0.6))
    # the far side of the habitat, curving overhead
    ya = 0.07 + 0.55 * ((XN - 0.5) / 0.7) ** 2
    land = np.clip((YN - ya) / 0.004, 0, 1) * np.clip((ya + 0.07 - YN) / 0.004, 0, 1)
    cv.over(vgrad('#6a9a5a', '#8ab070', 0.05, 0.3), land * 0.95)
    cv.over('#e8e4dc', land * np.clip((noise(cv.rng, 40, 2) - 0.6) * 5, 0, 1) * 0.8)
    win = np.clip((YN - ya - 0.07) / 0.004, 0, 1) * np.clip((ya + 0.10 - YN) / 0.004, 0, 1)
    cv.add('#fffbe8', win * 0.9)
    cv.over('#9ab4c8', np.clip((ya - YN) / 0.004, 0, 1) * 0.6)
    # the street, rising and bending up into the habitat
    lft = crp([(0.06, 1.05), (0.30, 0.74), (0.42, 0.58), (0.46, 0.46), (0.47, 0.36)], 6)
    rgt = crp([(0.94, 1.05), (0.70, 0.74), (0.58, 0.58), (0.54, 0.46), (0.53, 0.36)], 6)
    street = poly(lft + rgt[::-1])
    cv.over(vgrad('#8a949e', '#5a646e', 0.36, 1.0), street)
    cv.over('#f2eee4', line(crp([(0.5, 1.05), (0.5, 0.74), (0.5, 0.46), (0.5, 0.37)], 6), 0.02) * 0.6)

    def depth(t):
        return 0.40 * t ** 0.85, 0.16 + 0.26 * t, 1.0 - 0.42 * t
    segs = ((0.0, 0.46), (0.46, 0.74), (0.74, 0.92))
    for sg in (-1, 1):
        for i, (t0, t1) in enumerate(segs[::-1]):
            j = len(segs) - 1 - i
            (x0, top0, bot0), (x1, top1, bot1) = depth(t0), depth(t1)
            X0, X1 = (x0, x1) if sg < 0 else (1 - x0, 1 - x1)
            fac = poly([(X0, top0), (X1, top1), (X1, bot1), (X0, bot0)])
            cv.shape(fac, ['#f4efe4', '#e4ecf2', '#f2e4d6'][j], bevel=0.01, gloss=0.2, shadow=0.3, outline=0.55)
            u0, u1 = 0.32, 0.68
            xa, xb = X0 + (X1 - X0) * u0, X0 + (X1 - X0) * u1
            ta, tb = top0 + (top1 - top0) * u0, top0 + (top1 - top0) * u1
            ba, bb = bot0 + (bot1 - bot0) * u0, bot0 + (bot1 - bot0) * u1
            dr = poly([(xa, ba - (ba - ta) * 0.58), (xb, bb - (bb - tb) * 0.58), (xb, bb), (xa, ba)])
            cv.shape(dr, ['#2f4a7a', '#7a2a2a', '#2a5a3a', '#5a3a7a', '#7a5a1a', '#1f6a6a'][j * 2 + (sg > 0)], bevel=0.008, gloss=0.4, shadow=0.15, outline=0.55)
            spec = ENVOY_FLAGS[(j * 2 + (sg > 0) * 5) % len(ENVOY_FLAGS)]
            px, py = (xa + xb) / 2, (ta + tb) / 2 + (bb - tb) * 0.12
            reach = 0.10 * (1 - (t0 + t1) / 2 * 0.8)
            cv.shape(line([(px, py), (px - sg * reach, py - 0.01)], mw(0.012, 0.004)), '#5a5a60', bevel=0, shadow=0.2, outline=0.45)
            fw, fh = reach * 0.75, reach * 1.05
            fx = px - sg * reach * 0.95 - fw / 2
            envoy_flag(cv, fx, py - 0.005, fw, fh, spec)
    return fin(cv, 'steel')


# ============================================================== DC - wonders, stations and projects (icon + splash)
def clock_face(cv, x, y, r, seed=0):
    rng = np.random.default_rng(seed)
    cv.shape(ell(x, y, r), '#f4f0e4', bevel=r * 0.2, gloss=0.4, shadow=0.15, outline=0.55, ow=mw(0.006, 0.0025))
    a1, a2 = rng.random() * 6.28, rng.random() * 6.28
    cv.over('#1a1a20', lines([((x, y), (x + math.cos(a1) * r * 0.75, y + math.sin(a1) * r * 0.75)), ((x, y), (x + math.cos(a2) * r * 0.5, y + math.sin(a2) * r * 0.5))], max(r * 0.12, mw(0.006, 0.0018))) * 0.9)


def screen_face(cv, x0, y0, x1, y1, seed=0, clock=True, bg=None):
    """A display panel showing a distant delegate (head and shoulders, no likeness) and a small light-delay clock."""
    rng = np.random.default_rng(seed)
    w, h = x1 - x0, y1 - y0
    cv.shape(rrect(x0 - w * 0.05, y0 - h * 0.06, x1 + w * 0.05, y1 + h * 0.06, min(w, h) * 0.08), '#1a1c22', bevel=min(w, h) * 0.05, gloss=0.4, shadow=0.3, outline=0.55, ow=mw(0.006, 0.0025))
    bg = bg or ['#3a5a8a', '#6a3a4a', '#2a5a5a', '#5a4a2a', '#4a3a6a'][int(rng.integers(5))]
    scr = rect(x0, y0, x1, y1)
    cv.over(vgrad(lighten(bg, 0.25), darken(bg, 0.3), y0, y1), scr)
    cx = x0 + w * 0.5
    skin = SKINS[int(rng.integers(len(SKINS)))]
    coat = ['#2a2a34', '#e8e2d6', '#8a3a2a', '#c8a040', '#3a6a4a', '#5a6a8a'][int(rng.integers(6))]
    hair = HAIRS[int(rng.integers(len(HAIRS)))]
    cv.over(coat, (ell(cx, y1, w * 0.36, h * 0.34) * band(-1, y1)) * scr)
    cv.over(skin, ell(cx, y0 + h * 0.42, w * 0.15, h * 0.2) * scr)
    cv.over(hair, (ell(cx, y0 + h * 0.36, w * 0.16, h * 0.17) * band(-1, y0 + h * 0.34)) * scr)
    cv.add('#ffffff', scr * vgrad('#ffffff', '#000000', y0, y1)[..., 0] * 0.12)
    if clock:
        clock_face(cv, x1 - w * 0.16, y0 + h * 0.2, min(w, h) * 0.14, seed=seed + 1)


def tiers(cv, cx, cy, rxs, kr, dh, seed=0, ps=1.0, wood=('#7a4a2a', '#9a6436'), cols=None, arms=None, haze=None, depth=0.06):
    """Rows of desks rising in rings round a floor at (cx, cy) (rxs inner -> outer), seen from above-front, with
    the delegates seated at them: far rows face us, near rows show their backs."""
    cols = cols or ['#2a3a5a', '#8a3a2a', '#2a5a3a', '#c8a050', '#5a4a6a', '#e8e0d0', '#2a2a2a', '#6a8aa0']
    rng = np.random.default_rng(seed)
    n = len(rxs)

    def row_masks(k):
        yk = cy - k * dh
        rx = rxs[k]
        outer = ell(cx, yk, rx, rx * kr, soft=1.0)
        inner = ell(cx, yk, rx - depth, (rx - depth) * kr, soft=1.0)
        return yk, rx, np.clip(outer - inner, 0, 1), inner

    def people(k, far):
        yk, rx, bandm, inner = row_masks(k)
        r_ = rx - depth * 0.45
        s = (0.035 + 0.075 * ((yk + r_ * kr * (1 if not far else -1)) - 0.25) / 0.7) * ps
        figs = []
        nfig = int(2 * math.pi * r_ / max(s * 0.42, 0.01))
        for i in range(nfig):
            th = 2 * math.pi * (i + 0.5 * (k % 2)) / nfig
            if (math.sin(th) < 0) != far:
                continue
            if rng.random() < 0.12:
                continue
            x = cx + r_ * math.cos(th)
            y = yk + r_ * kr * math.sin(th)
            if XMIN - 0.05 < x < XMAX + 0.05:
                figs.append((x, y + s * 0.12, s))
        if figs:
            if far:
                crowd_layer(cv, sorted(figs, key=lambda t: t[1]), cols, seed=seed + k, arms=arms, haze=haze, rim=0.2, ol=0.35)
            else:
                crowd_layer(cv, sorted(figs, key=lambda t: t[1]), cols, seed=seed + k + 50, arms=arms, haze=haze, rim=0.2, ol=0.35, skins=HAIRS)

    for k in range(n - 1, -1, -1):             # far half: outer rows first
        yk, rx, bandm, inner = row_masks(k)
        far = bandm * (YN < yk)
        cv.over(vgrad(wood[k % 2], darken(wood[k % 2], 0.25), yk - rx * kr, yk), far)
        people(k, True)
        front = np.clip(inner - ell(cx, yk + 0.012, rx - depth, (rx - depth) * kr, soft=1.0), 0, 1) * (YN < yk)
        cv.over(darken(wood[(k + 1) % 2], 0.35), np.clip(blur(front, 0.004) * 3, 0, 1) * 0.0 + np.clip(inner - shift(inner, 0, 0.018), 0, 1) * (YN < yk) * 0.9)
    return row_masks


def tiers_near(cv, row_masks, n, cy, dh, seed=0, wood=('#7a4a2a', '#9a6436')):
    for k in range(n):
        yk, rx, bandm, inner = row_masks(k)
        near = bandm * (YN >= yk)
        cv.over(vgrad(wood[k % 2], darken(wood[k % 2], 0.3), yk, yk + rx * 0.5), near)
        cv.mul(np.clip(shift(inner, 0, 0.012) - inner, 0, 1) * (YN >= yk), 0.5)


@reg('splash', 'DC')
def hz_sol_assembly():
    cv = Canvas(82201)
    if ICON:
        cv.fill(vgrad('#0c1638', '#1e2c5a', 0.0, 0.5))
        cv.over('#d8b050', arc(0.56, 0.62, 0.62, 0.50, 180, 360, 0.012) * 0.5)
        ox, oy, orr = 0.56, 0.21, 0.135
        cv.shape(ell(ox, oy, orr + 0.03, (orr + 0.03) * 0.8), '#c8a050', bevel=0.02, gloss=0.6, shadow=0.3, outline=0.6)
        om = ell(ox, oy, orr, orr * 0.8)
        cv.over(vgrad('#2a5ab0', '#5a9ae0', oy - orr, oy + orr), om)
        cv.over('#f2d880', ring(ox, oy, orr * 0.62, orr * 0.5, 0.008) * om * 0.7)
        gold_sun(cv, ox, oy, 0.03, rays=10, rl=1.5, glow=0.4)
        for a, c in ((20, '#3f7fd0'), (150, '#c8643a'), (260, '#d9b48a')):
            t = math.radians(a)
            cv.shape(ell(ox + orr * 0.62 * math.cos(t), oy + orr * 0.5 * math.sin(t), 0.018), c, bevel=0.008, gloss=0.5, shadow=0, outline=0.5)
        cv.add('#fff0c0', poly([(ox - 0.06, oy + 0.08), (ox + 0.06, oy + 0.08), (0.70, 0.70), (0.42, 0.70)], soft=6.0) * 0.18)
        cx, cy = 0.56, 0.70
        for k, rx in enumerate((0.46, 0.38, 0.30, 0.22)):
            yk = cy - (3 - k) * 0.0
            bandm = np.clip(ell(cx, cy, rx, rx * 0.42) - ell(cx, cy, rx - 0.06, (rx - 0.06) * 0.42), 0, 1)
            cv.shape(bandm, ['#8a5430', '#a86a3a'][k % 2], bevel=0.012, gloss=0.3, shadow=0.3, outline=0.5)
            heads = [(cx + (rx - 0.03) * math.cos(t), cy + (rx - 0.03) * 0.42 * math.sin(t) - 0.012, 0.012, 0.012) for t in np.linspace(0, 2 * math.pi, int(rx * 40), endpoint=False)]
            cv.over('#2a2a30', ells(heads) * 0.85)
        cv.shape(ell(cx, cy, 0.16, 0.067), '#1e2c5a', bevel=0.01, depth=-1.0, gloss=0.2, shadow=0, outline=0.5)
        cv.over('#d8b050', ring(cx, cy, 0.10, 0.04, 0.008) * 0.8)
        cv.shape(rect(cx - 0.03, cy - 0.06, cx + 0.03, cy + 0.01), '#d8b050', bevel=0.01, gloss=0.6, shadow=0.3, outline=0.6)
        return fin(cv, 'gold', 'gold')
    # splash: the great round hall
    cv.fill(vgrad('#0a1230', '#24345e', 0.0, 0.42))
    cx = 0.5
    dome = ell(cx, 0.42, 0.95, 0.42) * band(-1, 0.42)
    cv.over(rgrad(cx, 0.05, 0.9, '#2a4a8a', '#0c1430'), dome)
    for i, (rx, ry) in enumerate(((0.18, 0.05), (0.32, 0.09), (0.48, 0.14), (0.66, 0.19), (0.86, 0.25))):
        cv.over('#d8b050', ring(cx, 0.08, rx, ry, 0.003) * dome * 0.6)
        t = 0.8 + i * 1.3
        cv.over(['#c8c0b0', '#e8c877', '#3f7fd0', '#c8643a', '#d9b48a'][i], ell(cx + rx * math.cos(t), 0.08 + ry * math.sin(t), 0.012) * dome)
    gold_sun(cv, cx, 0.08, 0.035, rays=12, rl=1.6, glow=0.6)
    cv.over('#c8b090', band(0.40, 0.48))
    for i, x in enumerate(np.linspace(XMIN + 0.08, XMAX - 0.08, 9)):
        y0 = 0.28 + 0.05 * abs(x - cx)
        screen_face(cv, x - 0.065, y0, x + 0.065, y0 + 0.095, seed=40 + i)
        if i < 8:
            fx = x + (XMAX - XMIN - 0.16) / 16
            envoy_flag(cv, fx - 0.015, y0 - 0.02, 0.03, 0.13, ENVOY_FLAGS[i % len(ENVOY_FLAGS)], ow=0.002)
    rm = tiers(cv, cx, 0.78, [0.24, 0.40, 0.56, 0.72, 0.88, 1.04], 0.32, 0.032, seed=3, ps=0.95)
    cv.over('#16204a', ell(cx, 0.78, 0.18, 0.18 * 0.32, soft=1.0))
    cv.over('#d8b050', ring(cx, 0.78, 0.12, 0.04, 0.004) * 0.8)
    cv.shape(rect(cx - 0.035, 0.70, cx + 0.035, 0.785), '#c8a050', bevel=0.008, gloss=0.6, shadow=0.35, outline=0.55, ow=0.003)
    person(cv, cx, 0.71, 0.10, d=1, body='#1e2c5a', skin='#9a6a44', hair='#d8d0c4', arm=(110, 150), ow=0.003)
    cv.add('#fff0c0', poly([(cx - 0.05, 0.10), (cx + 0.05, 0.10), (cx + 0.10, 0.78), (cx - 0.10, 0.78)], soft=10.0) * 0.12)
    tiers_near(cv, rm, 6, 0.78, 0.032)
    return fin(cv, 'gold', 'gold')


def dispatch_case(cv, cx, cy, s):
    """An old leather diplomatic dispatch case with a brass clasp and a gold-tooled ringed planet on its flap."""
    x0, x1 = cx - s * 0.5, cx + s * 0.5
    y0, y1 = cy - s * 0.18, cy + s * 0.30
    cv.shape(lines([((cx - s * 0.14, y0 + 0.01), (cx - s * 0.12, y0 - s * 0.12), (cx + s * 0.12, y0 - s * 0.12), (cx + s * 0.14, y0 + 0.01))], s * 0.045),
             '#5a3418', bevel=s * 0.015, gloss=0.4, shadow=0.3, outline=0.6, ow=mw(0.008, 0.003))
    body = rrect(x0, y0, x1, y1, s * 0.05)
    cv.shape(body, vgrad('#9a5a2c', '#5a2e14', y0, y1), bevel=s * 0.05, gloss=0.35, shadow=0.45, outline=0.65, ow=mw(0.008, 0.003))
    cv.img = np.clip(cv.img * (1 - body[..., None] * 0.18 * (noise(cv.rng, 40, 2)[..., None] - 0.5)), 0, 1)
    flap = union(rect(x0 + s * 0.01, y0, x1 - s * 0.01, y0 + s * 0.20), ell(cx, y0 + s * 0.20, s * 0.49, s * 0.06))
    cv.shape(flap, vgrad('#a8683a', '#6a3a1c', y0, y0 + s * 0.26), bevel=s * 0.04, gloss=0.4, shadow=0.35, outline=0.6, ow=mw(0.008, 0.003))
    st = Z()
    for (a, b) in (((x0 + s * 0.04, y0 + s * 0.03), (x1 - s * 0.04, y0 + s * 0.03)), ((x0 + s * 0.04, y1 - s * 0.04), (x1 - s * 0.04, y1 - s * 0.04))):
        st = union(st, lines(dashes([(a[0] + (b[0] - a[0]) * t, a[1]) for t in np.linspace(0, 1, 40)], 2, 1) if False else
                             [((a[0] + (b[0] - a[0]) * t, a[1]), (a[0] + (b[0] - a[0]) * (t + 0.012), a[1])) for t in np.linspace(0, 0.98, 26)], mw(0.008, 0.003)))
    cv.add('#f0c890', st * 0.5)
    planet_emblem(cv, cx, y0 + s * 0.11, s * 0.045, col='#e8c050', ring_col='#c89a30')
    cv.shape(rrect(cx - s * 0.07, y0 + s * 0.21, cx + s * 0.07, y0 + s * 0.33, s * 0.015), rgrad(cx - s * 0.03, y0 + s * 0.24, s * 0.12, '#fff0a0', '#a8781a'),
             bevel=s * 0.03, gloss=0.8, shadow=0.35, outline=0.6, ow=mw(0.008, 0.003))
    cv.shape(ell(cx, y0 + s * 0.27, s * 0.018), '#3a2a10', bevel=0.003, shadow=0, outline=0.3, ow=mw(0.005, 0.002))


@reg('splash', 'DC')
def hz_concord_envoys():
    cv = Canvas(82202)
    if ICON:
        K.interior(cv, '#0e1630', '#2f4a80', 0.5, 0.42)
        dispatch_case(cv, 0.52, 0.52, 0.84)
        return fin(cv, 'silver', 'silver')
    # splash: a sunlit lecture hall of the academy
    cv.fill(vgrad('#c8a074', '#8a5a34', 0.0, 0.7))
    wp = rects([(XMIN + 0.02 + i * 0.12, 0.05, XMIN + 0.12 + i * 0.12, 0.62) for i in range(13)])
    cv.mul(np.clip(wp - shift(wp, 0.004, 0.004), 0, 1), 0.25)
    # tall windows on the right with the launch tower far away
    for i, x in enumerate((0.92, 1.10)):
        wm = union(rect(x - 0.07, 0.10, x + 0.07, 0.60), ell(x, 0.10, 0.07, 0.05))
        cv.shape(wm, '#f2ece0', bevel=0.008, gloss=0.3, shadow=0.3, outline=0.5, ow=0.003)
        gl = union(rect(x - 0.06, 0.11, x + 0.06, 0.59), ell(x, 0.11, 0.06, 0.042))
        cv.over(vgrad('#6aa8e0', '#e8f0f4', 0.06, 0.6), gl)
        cv.over('#7a9a6a', gl * band(0.52, 0.6))
        if i == 0:
            cv.over('#5a6470', gl * union(rect(x + 0.01, 0.30, x + 0.024, 0.53), rect(x - 0.012, 0.36, x + 0.0, 0.53)))
            cv.over('#f2f2ee', gl * union(rect(x + 0.026, 0.34, x + 0.036, 0.53), poly([(x + 0.026, 0.34), (x + 0.031, 0.31), (x + 0.036, 0.34)])))
        cv.over('#d8d0c0', gl * union(rect(x - 0.003, 0.11, x + 0.003, 0.59), rect(x - 0.06, 0.33, x + 0.06, 0.336)))
        cv.add('#fff4d0', poly([(x - 0.07, 0.10), (x + 0.07, 0.10), (x - 0.25, 0.98), (x - 0.55, 0.98)], soft=10.0) * 0.18)
    # shelves of old treaty volumes on the left
    cv.shape(rect(XMIN - 0.02, 0.06, -0.02, 0.66), '#5a3418', bevel=0.008, gloss=0.2, shadow=0.35, outline=0.55, ow=0.003)
    rng = np.random.default_rng(5)
    for r in range(5):
        y1 = 0.16 + r * 0.12
        x = XMIN + 0.0
        while x < -0.05:
            w = 0.012 + 0.012 * rng.random()
            cv.over(['#7a2a1e', '#2a3a6a', '#3a5a2a', '#8a6a2a', '#5a2a4a'][int(rng.integers(5))], rect(x, y1 - 0.085 - 0.015 * rng.random(), x + w, y1))
            x += w + 0.002
        cv.shape(rect(XMIN - 0.02, y1, -0.02, y1 + 0.012), '#6a4426', bevel=0.003, shadow=0.3, outline=0.4, ow=0.002)
    # the wall map of the Solar System with light-delay circles
    mx0, my0, mx1, my1 = 0.14, 0.10, 0.66, 0.48
    cv.shape(rect(mx0 - 0.015, my0 - 0.015, mx1 + 0.015, my1 + 0.015), '#c8a050', bevel=0.008, gloss=0.5, shadow=0.35, outline=0.55, ow=0.003)
    mp = rect(mx0, my0, mx1, my1)
    cv.over(vgrad('#0e1a3a', '#1a2c58', my0, my1), mp)
    scx, scy = 0.36, 0.29
    for i, r in enumerate((0.04, 0.07, 0.10, 0.15, 0.22, 0.28)):
        cv.over('#9ab0d0', ring(scx, scy, r, r * 0.62, 0.0025) * mp * 0.6)
    ex, ey = scx + 0.10 * math.cos(0.6), scy + 0.062 * math.sin(0.6)
    for r in (0.06, 0.12, 0.18, 0.24):
        dm = Z()
        for a in np.linspace(0, 360, 36, endpoint=False):
            t = math.radians(a)
            dm = union(dm, line([(ex + r * math.cos(t), ey + r * 0.62 * math.sin(t)), (ex + r * math.cos(t + 0.08), ey + r * 0.62 * math.sin(t + 0.08))], 0.003))
        cv.over('#f2c860', dm * mp * 0.75)
    gold_sun(cv, scx, scy, 0.02, rays=10, rl=1.6, glow=0.3)
    cv.shape(ell(ex, ey, 0.012), '#4a90e0', bevel=0.004, gloss=0.5, shadow=0, outline=0.4, ow=0.002)
    cv.shape(ell(scx + 0.15 * math.cos(2.4), scy + 0.093 * math.sin(2.4), 0.01), '#d06a40', bevel=0.004, gloss=0.5, shadow=0, outline=0.4, ow=0.002)
    # the grey-haired envoy pointing
    m, hand, hc, hr = person(cv, 0.76, 0.66, 0.30, d=-1, body='#2a3044', legs='#22262e', skin='#c89a74', hair='#e0dcd4', arm=(140, 110), ow=0.003)
    if hand is not None:
        cv.shape(line([hand, (0.63, 0.34)], 0.006), '#5a3418', bevel=0, shadow=0.2, outline=0.4, ow=0.002)
    cv.over(vgrad('#7a5232', '#5a3a22', 0.62, 1.0), band(0.66, 1.05))
    # students at their desks, many origins, some in light suit liners
    for row, (y, s) in enumerate(((0.80, 0.24), (0.95, 0.30), (1.10, 0.36))):
        xs = np.arange(XMIN + 0.05 + 0.08 * (row % 2), XMAX, 0.22 + row * 0.04)
        for j, x in enumerate(xs):
            liner = (j + row) % 3 == 0
            body = '#e8ecf0' if liner else ['#3a5a8a', '#8a3a2a', '#c8a050', '#2a6a4a', '#6a4a7a'][(j + row) % 5]
            person(cv, x, y, s, d=1 if x < 0.5 else -1, body=body, legs='#3a3a44', skin=SKINS[(j * 3 + row) % len(SKINS)], hair=HAIRS[(j + row * 2) % len(HAIRS)], arm=(35, 80), arm2=20, back=True, ow=0.003)
            if liner:
                cv.over('#3a7ad0', rect(x - s * 0.13, y - s * 0.62, x + s * 0.13, y - s * 0.56) * 0.8)
        cv.shape(rect(XMIN - 0.05, y - s * 0.40, XMAX + 0.05, y - s * 0.30), '#8a5a34', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.5, ow=0.003)
        cv.over('#f6f2e6', rects([(x - 0.05, y - s * 0.42, x + 0.03, y - s * 0.39) for x in xs]) * 0.95)
    return fin(cv, 'silver', 'silver')


def ring_hall(cv, cx, cy, rx, ry, w, tilt=-8, lit=1.0, people=True, seed=0):
    """The ring-shaped hall of the Concord in orbit: a lit torus with open windows, spokes to a hub that holds a
    glowing globe of the Sun, the delegates standing round it."""
    a = math.radians(tilt)
    T = lambda u, v: (cx + u * math.cos(a) + v * math.sin(a), cy - u * math.sin(a) + v * math.cos(a))
    back = rot(ring(cx, cy, rx, ry, w) * (YN < cy), tilt, cx, cy)
    cv.shape(back, vgrad('#8a94a4', '#4a5464', cy - ry, cy), bevel=w * 0.35, depth=1.2, gloss=0.4, shadow=0, outline=0.6, ow=mw(0.008, 0.003))
    wl = Z()
    for t in np.linspace(0, 2 * math.pi, 48, endpoint=False):
        x, y = T(rx * math.cos(t), ry * math.sin(t))
        wl = union(wl, ell(x, y, w * 0.12, w * 0.12))
    cv.add('#ffe8a0', wl * back * lit)
    spokes = lines([(T(0, 0), T(rx * math.cos(t), ry * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 6, endpoint=False)], w * 0.16)
    cv.shape(spokes * (1 - ell(cx, cy, w * 0.9, w * 0.6)), '#7a8494', bevel=w * 0.05, gloss=0.3, shadow=0, outline=0.5, ow=mw(0.006, 0.003))
    cv.add('#ffd070', spokes * 0.15 * lit)
    hub = ell(cx, cy, w * 1.6, w * 0.9)
    cv.shape(hub, '#c8d0dc', bevel=w * 0.3, gloss=0.5, shadow=0, outline=0.55, ow=mw(0.008, 0.003))
    cv.glow(ell(cx, cy - w * 0.4, w * 0.75), '#ffc850', w * 1.6, 1.0)
    cv.shape(ell(cx, cy - w * 0.4, w * 0.62), rgrad(cx - w * 0.2, cy - w * 0.6, w * 0.9, '#fffbe0', '#ffb030'), bevel=w * 0.2, gloss=0.6, shadow=0, outline=0.4, ow=mw(0.006, 0.002))
    if people and not ICON:
        figs = [(cx + w * 1.25 * math.cos(t), cy + w * 0.35 + w * 0.45 * math.sin(t), w * 0.45) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
        crowd_layer(cv, sorted(figs, key=lambda t: t[1]), ['#e8e0d0', '#3a5a8a', '#b0402a', '#e0a030', '#2a6a4a'], seed=seed, rim=0.4, ol=0.3)
    front = rot(ring(cx, cy, rx, ry, w) * (YN >= cy), tilt, cx, cy)
    cv.shape(front, vgrad('#c8d0dc', '#6a7484', cy, cy + ry), bevel=w * 0.35, depth=1.3, gloss=0.5, shadow=0, outline=0.6, ow=mw(0.008, 0.003))
    cv.add('#ffe8a0', wl * front * lit)
    return T


@reg('splash', 'DC')
def hz_concord_finale():
    cv = Canvas(82203)
    if ICON:
        cv.fill(rgrad(0.53, 0.55, 0.8, '#1a2a60', '#03060f'))
        starfield(cv, 20, 0.6, big=0)
        cx, cy, R = 0.53, 0.55, 0.32
        pts = [(cx + R * math.cos(math.radians(22.5 + 45 * i)), cy + R * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
        lm = lines([(pts[i], pts[(i + 1) % 8]) for i in range(8)], 0.014)
        cv.glow(lm, '#ffc850', 0.02, 0.7)
        cv.over('#ffe08a', lm)
        sp = lines([((cx, cy), p) for p in pts], 0.006)
        cv.add('#ffd070', sp * 0.35)
        K.rays(cv, cx, cy, '#fff2c0', n=16, strength=0.25, length=0.4)
        cv.glow(ell(cx, cy, 0.10), '#fff0b0', 0.1, 1.0)
        cv.shape(ell(cx, cy, 0.095), rgrad(cx - 0.03, cy - 0.03, 0.14, '#ffffff', '#ffc030'), bevel=0.03, gloss=0.6, shadow=0, outline=0.5)
        cols = ['#9a8f86', '#e8c877', '#3f7fd0', '#c8643a', '#d9b48a', '#e3cb8f', '#9fe6ea', '#3f66e8']
        for (x, y), c in zip(pts, cols):
            cv.add('#ffe08a', ring(x, y, 0.058, 0.058, 0.008) * 0.8)
            orb(cv, x, y, 0.045, c, light=(-(x - cx), -(y - cy), 0.5), amb=0.2)
        return fin(cv, 'gold', 'gold')
    # splash: night over the Earth from high orbit; the ring hall turns; lines of light to every world
    cv.fill(vgrad('#01030a', '#081430', 0.0, 1.0))
    starfield(cv, 140, 0.8, big=4)
    ex, ey, er = 0.5, 2.02, 1.30
    disc = ell(ex, ey, er, soft=1.5)
    cv.over(full3('#0a1430'), disc)
    land_ = np.clip((noise(cv.rng, 5, 4) - 0.5) * 6, 0, 1) * disc
    cv.over('#14244a', land_ * 0.7)
    city = np.clip((noise(cv.rng, 150, 2) - 0.64) * 10, 0, 1) * land_ * np.clip((noise(cv.rng, 25, 2) - 0.4) * 3, 0, 1)
    cv.add('#ffc860', city * 0.9)
    dd = np.sqrt((XN - ex) ** 2 + (YN - ey) ** 2) / er
    cv.add('#5a9aff', np.clip(1 - np.abs(dd - 1.0) / 0.012, 0, 1) * 0.8)
    cv.add('#2a5ab0', np.clip(1 - (dd - 1.0) / 0.05, 0, 1) * (dd > 1) * 0.5)
    hx, hy = 0.46, 0.50
    targets = [(0.10, 0.18, 'moon', 0.05), (1.04, 0.16, 'mars', 0.035)]
    for (orx, ory, angs) in ((0.86, 0.80, (232, 250, 290, 308)), (1.10, 0.98, (236, 262, 284, 304))):
        cv.add('#8aa0d0', ells([(0.5 + orx * math.cos(math.radians(a)), 1.02 + ory * math.sin(math.radians(a)), 0.0015, 0.0015) for a in np.linspace(212, 328, 120)]) * 0.5)
        for a in angs:
            targets.append((0.5 + orx * math.cos(math.radians(a)), 1.02 + ory * math.sin(math.radians(a)), None, 0))
    lm = lines([((hx, hy - 0.02), (x, y)) for (x, y, k, r) in targets], 0.0025)
    cv.glow(lm, '#ffd890', 0.008, 0.7)
    cv.add('#fff0c0', lm * 0.6)
    for (x, y, k, r) in targets:
        if k == 'moon':
            mf = moon_field(np.random.default_rng(2), x, y, r)
            orb(cv, x, y, r, mf, light=(-0.6, -0.4, 0.6), amb=0.05)
        elif k == 'mars':
            globe(cv, 'mars', x, y, r, seed=3, light=(-0.6, -0.3, 0.6), amb=0.06)
        else:
            glowdot(cv, x, y, 0.004, '#ffe8b0', g=4.0, strength=1.0)
            cv.add('#c8d8ff', ring(x, y, 0.012, 0.005, 0.0015) * 0.6)
    for (x, y, k, r) in targets:
        if k:
            glowdot(cv, x + r * 0.7, y + r * 0.7, 0.004, '#ffe8b0', g=4.0, strength=1.0)
    ring_hall(cv, hx, hy, 0.44, 0.15, 0.07, tilt=-6, seed=5)
    return fin(cv, 'gold', 'gold')


def space_dish(cv, x, y, r, ang=30, col='#e8ecf0', k=0.55):
    face = rot(ell(x, y, r, r * k), ang, x, y)
    back = shift(face, r * 0.14, r * 0.12)
    cv.shape(union(back, face), darken(col, 0.45), bevel=r * 0.1, gloss=0.2, shadow=0, outline=0.55, ow=mw(0.008, 0.003))
    cv.over(rgrad(x - r * 0.35, y - r * 0.25, r * 1.6, lighten(col, 0.1), darken(col, 0.4)), face)
    fx, fy = x - r * 0.18, y - r * 0.32
    cv.shape(lines([((x - r * 0.7, y + r * 0.2), (fx, fy)), ((x + r * 0.6, y - r * 0.1), (fx, fy)), ((x, y + r * 0.4), (fx, fy))], max(r * 0.05, mw(0.008, 0.0015))),
             '#8a9098', bevel=0, shadow=0, outline=0.35, ow=mw(0.005, 0.002))
    cv.shape(ell(fx, fy, r * 0.1), '#d8dce0', bevel=r * 0.04, gloss=0.5, shadow=0, outline=0.5, ow=mw(0.006, 0.002))


@reg('splash', 'DC')
def hz_interplanetary_monitoring_system():
    cv = Canvas(82204)
    cv.fill(vgrad('#010206', '#040a14'))
    starfield(cv, mw(18, 120), 0.7, big=mw(0, 3))
    if ICON:
        cx, cy = 0.53, 0.56
        for r in (0.14, 0.25, 0.37):
            cv.add('#2a8aa0', ring(cx, cy, r, r * 0.66, 0.006) * 0.55)
        gold_sun(cv, cx, cy, 0.045, rays=10, rl=1.6, glow=0.6)
        nodes = []
        for (r, angs) in ((0.14, (30, 150, 270)), (0.25, (0, 80, 170, 250)), (0.37, (20, 95, 150, 215, 300, 340))):
            for a in angs:
                t = math.radians(a)
                nodes.append((cx + r * math.cos(t), cy + r * 0.66 * math.sin(t)))
        links = set()
        for i, p in enumerate(nodes):
            ds = sorted(range(len(nodes)), key=lambda j: (nodes[j][0] - p[0]) ** 2 + (nodes[j][1] - p[1]) ** 2)
            for j in ds[1:3]:
                links.add((min(i, j), max(i, j)))
        X.network(cv, nodes, sorted(links), col='#4ae8ff', node=0.022, w=0.008)
        return fin(cv, 'gold', 'gold')
    globe(cv, 'mars', -0.14, 0.86, 0.10, seed=6, light=(0.6, -0.6, 0.5), amb=0.04)
    # the chain of smaller stations dwindling towards the upper right, linked by faint light
    chain = [(0.62, 0.44, 0.07), (0.80, 0.34, 0.05), (0.94, 0.27, 0.037), (1.05, 0.22, 0.027), (1.13, 0.185, 0.02), (1.19, 0.16, 0.014)]
    lm = line([(0.40, 0.52)] + [(x, y) for (x, y, s) in chain], 0.0022)
    cv.glow(lm, '#4ae8ff', 0.006, 0.7)
    cv.add('#bff6ff', lm * 0.6)
    for (x, y, s) in chain[::-1]:
        cv.shape(rrect(x - s * 0.5, y - s * 0.18, x + s * 0.5, y + s * 0.18, s * 0.08), '#9aa4ae', bevel=s * 0.1, gloss=0.4, shadow=0, outline=0.55, ow=0.003)
        cv.shape(lines([((x - s * 0.9, y), (x + s * 0.9, y))], s * 0.06), '#5a6068', bevel=0, shadow=0, outline=0.4, ow=0.002)
        space_dish(cv, x + s * 0.1, y - s * 0.4, s * 0.32, ang=25)
        glowdot(cv, x - s * 0.4, y, max(0.002, s * 0.05), '#4ae8ff', g=3.0)
    # the great station in the foreground
    cx, cy = 0.26, 0.56
    cv.shape(rrect(cx - 0.36, cy - 0.06, cx + 0.30, cy + 0.06, 0.03), hgrad('#c8d0d8', '#5a646e', cx - 0.36, cx + 0.3), bevel=0.02, gloss=0.5, shadow=0, outline=0.6, ow=0.003)
    for (dx, w_) in ((-0.22, 0.09), (0.0, 0.12), (0.2, 0.08)):
        cv.shape(rrect(cx + dx - w_ / 2, cy - 0.11, cx + dx + w_ / 2, cy + 0.11, 0.02), '#aab4be', bevel=0.016, gloss=0.5, shadow=0, outline=0.6, ow=0.003)
    rad = polys([[(cx - 0.30, cy + 0.06), (cx - 0.12, cy + 0.06), (cx - 0.16, cy + 0.28), (cx - 0.36, cy + 0.28)], [(cx + 0.06, cy + 0.06), (cx + 0.24, cy + 0.06), (cx + 0.28, cy + 0.26), (cx + 0.08, cy + 0.26)]])
    cv.shape(rad, '#4a4440', bevel=0.004, gloss=0.3, shadow=0, outline=0.5, ow=0.003)
    cv.add('#ff7040', rad * 0.1)
    cv.over('#2a2420', lines([((cx - 0.30 + i * 0.03, cy + 0.06), (cx - 0.34 + i * 0.03, cy + 0.28)) for i in range(7)], 0.002) * rad * 0.6)
    for (x, y, r, a) in ((cx - 0.24, cy - 0.20, 0.08, 30), (cx + 0.02, cy - 0.24, 0.11, 20), (cx + 0.22, cy - 0.17, 0.06, 40)):
        cv.shape(line([(x + 0.02, y + 0.05), (x + 0.03, cy - 0.10)], 0.008), '#8a9098', bevel=0, shadow=0, outline=0.4, ow=0.002)
        space_dish(cv, x, y, r, ang=a)
    for (x, y, L) in ((cx - 0.10, cy - 0.11, 0.18), (cx + 0.12, cy - 0.11, 0.14), (cx - 0.33, cy - 0.06, 0.16)):
        cv.shape(line([(x, y), (x + L * 0.25, y - L)], 0.004), '#c8ccd2', bevel=0, shadow=0, outline=0.35, ow=0.002)
        glowdot(cv, x + L * 0.25, y - L, 0.004, '#ff5a4a', g=3)
    tel = rot(rrect(cx + 0.24, cy - 0.04, cx + 0.40, cy + 0.02, 0.01), 18, cx + 0.24, cy)
    cv.shape(tel, '#eef0f2', bevel=0.012, gloss=0.6, shadow=0, outline=0.55, ow=0.003)
    # the window with the holographic display: every ship and rock on its thin coloured orbit
    wx0, wy0, wx1, wy1 = cx - 0.10, cy - 0.045, cx + 0.10, cy + 0.045
    wm = rrect(wx0, wy0, wx1, wy1, 0.01)
    cv.over('#06121c', wm)
    for i, (r, c) in enumerate(((0.025, '#4ae8ff'), (0.045, '#ffb040'), (0.065, '#4ae8ff'), (0.08, '#ff70c0'), (0.09, '#a8ff70'))):
        cv.add(c, rot(ring(cx + 0.0, cy, r, r * 0.4, 0.0018), 10 * i - 20, cx, cy) * wm * 0.9)
    cv.add('#ffd070', ell(cx, cy, 0.006) * 0.9)
    cv.glow(wm, '#4ae8ff', 0.02, 0.4)
    return fin(cv, 'gold', 'gold')


@reg('splash', 'DC')
def hz_solar_commons_authority():
    cv = Canvas(82205)
    if ICON:
        cv.fill(rgrad(0.5, 0.5, 0.8, '#3a8ac0', '#0e3458'))
        cv.over('#ffffff', np.clip((noise(cv.rng, 12, 2) - 0.55) * 2, 0, 1) * 0.08)
        cx, cy = 0.53, 0.55
        for i in range(10):
            t = 2 * math.pi * (i + 0.5) / 10
            x, y = cx + 0.375 * math.cos(t), cy + 0.375 * math.sin(t)
            ch = rot(rrect(x - 0.05, y - 0.04, x + 0.05, y + 0.04, 0.015), -math.degrees(t) + 90, x, y)
            cv.shape(ch, '#5a2a16', bevel=0.015, gloss=0.4, shadow=0.35, outline=0.6)
        cv.shape(ell(cx, cy, 0.31), rgrad(cx - 0.1, cy - 0.12, 0.45, '#b06a3a', '#5a2410'), bevel=0.05, depth=1.2, gloss=0.5, shadow=0.45, outline=0.65)
        cv.mul(ring(cx, cy, 0.27, 0.27, 0.008), 0.35)
        cv.over('#e8c050', ring(cx, cy, 0.20, 0.20, 0.006) * 0.6)
        gold_sun(cv, cx, cy, 0.09, rays=16, rl=1.55, glow=0.5)
        return fin(cv, 'gold', 'gold')
    # splash: under the glass roof of the council building, a tropical harbour outside
    hz = 0.48
    cv.fill(vgrad('#3a8ad8', '#cfeaf6', 0.0, hz))
    cv.over('#ffffff', np.clip((noise(cv.rng, 4, 3) - 0.56) * 2.4, 0, 1) * (YN < hz - 0.05) * 0.5)
    K.sea(cv, '#1f8ab8', hz, waves=0.4)
    cv.over('#4a8a5a', ell(1.05, hz + 0.005, 0.18, 0.03) * band(-1, hz + 0.004))
    for (x, y, s) in ((0.86, hz + 0.06, 0.06), (0.98, hz + 0.05, 0.05)):
        boat(cv, x, y, s, d=-1, kind='fish', hull='#f2f0ea')
    for (x, s) in ((XMIN + 0.04, 0.42), (0.10, 0.34), (1.12, 0.40), (0.92, 0.30)):
        K.tree(cv, x, 0.62, s, 'palm', leaf='#3a8a3a', trunk='#8a6a44')
    cv.over('#e8e2d4', band(0.58, 1.05))
    # the glass curtain wall and roof
    mull = rects([(x - 0.004, 0.0, x + 0.004, 0.60) for x in np.arange(XMIN + 0.05, XMAX, 0.16)] + [(XMIN, 0.30, XMAX, 0.307)])
    cv.shape(mull * band(-1, 0.6), '#f2f2f0', bevel=0.002, gloss=0.4, shadow=0.2, outline=0.4, ow=0.002)
    cv.add('#ffffff', poly([(XMIN, 0.0), (XMIN + 0.3, 0.0), (0.2, 0.6), (XMIN, 0.6)], soft=20.0) * 0.12)
    cv.shape(rect(XMIN - 0.05, 0.57, XMAX + 0.05, 0.60), '#d8d4ca', bevel=0.004, shadow=0.3, outline=0.45, ow=0.003)
    # the ring table and its live map of the Sun's commons
    cx, cy, rx, ry = 0.5, 0.78, 0.50, 0.15
    figs_far = [(cx + (rx + 0.06) * math.cos(t), cy + (ry + 0.03) * math.sin(t) + 0.0, 0.16) for t in np.linspace(math.pi * 1.08, math.pi * 1.92, 9)]
    crowd_layer(cv, figs_far, ['#2a3a5a', '#e8e0d0', '#8a3a2a', '#c8a050', '#2a6a4a'], seed=4, rim=0.3)
    outer = ell(cx, cy, rx + 0.07, ry + 0.035)
    inner = ell(cx, cy, rx - 0.07, ry - 0.035)
    cv.shape(np.clip(outer - inner, 0, 1), vgrad('#a85a2e', '#5a2410', cy - ry, cy + ry), bevel=0.012, gloss=0.5, shadow=0.35, outline=0.6, ow=0.003)
    cv.over('#06121c', inner)
    gold_sun(cv, cx, cy, 0.03, rays=12, rl=1.6, glow=0.6)
    for i, r in enumerate((0.10, 0.16, 0.22)):
        cv.add('#4ae8ff', ring(cx, cy, r * 1.6, r * 0.45, 0.002) * inner * 0.5)
    for t in np.linspace(0, 2 * math.pi, 14, endpoint=False):
        cv.add('#ffe8a0', ell(cx + 0.16 * 1.6 * math.cos(t), cy + 0.16 * 0.45 * math.sin(t), 0.005) * inner)
    belt = [(cx + 0.33 * math.cos(t) * (1 + 0.04 * math.sin(7 * t)), cy + 0.33 * 0.28 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 120)]
    cv.add('#c8b8a0', ells([(x, y, 0.0025, 0.0025) for (x, y) in belt]) * inner * 0.8)
    for i, (a0, a1, c) in enumerate(((10, 60, '#ff5a8a'), (80, 140, '#5aff9a'), (170, 230, '#ffb040'), (250, 320, '#7a9aff'))):
        cv.add(c, arc(cx, cy, 0.30, 0.30 * 0.28, a0, a1, 0.004) * inner * 0.9)
        cv.add(c, arc(cx, cy, 0.36, 0.36 * 0.28, a0, a1, 0.004) * inner * 0.9)
    figs_near = [(cx + (rx + 0.10) * math.cos(t), cy + (ry + 0.06) * math.sin(t) + 0.10, 0.24) for t in np.linspace(math.pi * 0.15, math.pi * 0.85, 6)]
    crowd_layer(cv, figs_near, ['#2a3a5a', '#e8e0d0', '#8a3a2a', '#c8a050', '#2a6a4a'], seed=5, rim=0.3, skins=HAIRS)
    return fin(cv, 'gold', 'gold')


def anvil_m(x0, x1, top, h):
    w = x1 - x0
    return polys([[(x0, top), (x1, top), (x1 - w * 0.06, top + h * 0.22), (x0 + w * 0.70, top + h * 0.28), (x0 + w * 0.66, top + h * 0.75), (x0 + w * 0.78, top + h * 0.80),
                   (x0 + w * 0.78, top + h), (x0 + w * 0.22, top + h), (x0 + w * 0.22, top + h * 0.80), (x0 + w * 0.34, top + h * 0.75), (x0 + w * 0.30, top + h * 0.28),
                   (x0 + w * 0.12, top + h * 0.22), (x0 - w * 0.16, top + h * 0.08)]])


def sword_share(cv, x0, y, x1, s, col='#c8ccd4'):
    """A sword whose blade turns into a curved ploughshare: hilt at x0, share at x1."""
    L = x1 - x0
    cv.shape(rrect(x0, y - s * 0.035, x0 + L * 0.12, y + s * 0.035, s * 0.02), '#5a3a20', bevel=s * 0.02, gloss=0.4, shadow=0.3, outline=0.6, ow=mw(0.008, 0.003))
    cv.shape(ell(x0 - s * 0.03, y, s * 0.05), '#c8a040', bevel=s * 0.02, gloss=0.7, shadow=0.2, outline=0.55, ow=mw(0.008, 0.003))
    cv.shape(rrect(x0 + L * 0.11, y - s * 0.14, x0 + L * 0.15, y + s * 0.14, s * 0.02), '#c8a040', bevel=s * 0.02, gloss=0.7, shadow=0.25, outline=0.6, ow=mw(0.008, 0.003))
    blade_ = poly([(x0 + L * 0.15, y - s * 0.04), (x0 + L * 0.55, y - s * 0.05), (x0 + L * 0.72, y - s * 0.16), (x0 + L * 0.98, y - s * 0.06),
                   (x0 + L * 1.02, y + s * 0.06), (x0 + L * 0.76, y + s * 0.10), (x0 + L * 0.55, y + s * 0.05), (x0 + L * 0.15, y + s * 0.04)])
    cv.shape(blade_, hgrad(col, '#ff9a50', x0 + L * 0.5, x0 + L * 1.0), bevel=s * 0.04, gloss=0.6, shadow=0.35, outline=0.6, ow=mw(0.008, 0.003))
    cv.add('#ffd080', ell(x0 + L * 0.82, y, L * 0.14, s * 0.1, soft=4.0) * blade_ * 0.6)


def sparks(cv, x, y, n, L, rng, col='#ffb040', w=0.006):
    segs = []
    for _ in range(n):
        a = math.radians(200 + 140 * rng.random())
        l = L * (0.3 + 0.7 * rng.random())
        d0 = L * 0.1 * rng.random()
        segs.append(((x + math.cos(a) * d0, y + math.sin(a) * d0), (x + math.cos(a) * (d0 + l), y + math.sin(a) * (d0 + l))))
    sm = lines(segs, w)
    cv.glow(sm, col, w * 2.5, 0.9)
    cv.add('#fff4c0', sm)


@reg('splash', 'DC')
def hz_ploughshare_foundry():
    cv = Canvas(82206)
    rng = np.random.default_rng(7)
    if ICON:
        cv.fill(vgrad('#04060e', '#141a2c'))
        starfield(cv, 20, 0.6, big=0)
        hab_ring(cv, 0.42, 0.30, 0.28, 0.10, col='#b8c4d0', w=0.05, tilt=8)
        cv.add('#ffe8a0', rot(ring(0.42, 0.30, 0.28, 0.10, 0.012), 8, 0.42, 0.30) * 0.25)
        cv.shape(anvil_m(0.20, 0.84, 0.66, 0.26), vgrad('#5a6270', '#1e2228', 0.66, 0.92), bevel=0.03, gloss=0.5, shadow=0.45, outline=0.65)
        sword_share(cv, 0.12, 0.635, 0.80, 0.42)
        sparks(cv, 0.66, 0.62, 16, 0.22, rng, w=0.008)
        hd = rot(rrect(0.58, 0.30, 0.80, 0.42, 0.02), -24, 0.69, 0.36)
        cv.shape(line([(0.70, 0.36), (0.92, 0.14)], 0.04), '#7a4a26', bevel=0.012, gloss=0.4, shadow=0.35, outline=0.6)
        cv.shape(hd, hgrad('#aab2bc', '#4a525c', 0.58, 0.80), bevel=0.03, gloss=0.6, shadow=0.35, outline=0.65)
        return fin(cv, 'gold', 'gold')
    # splash: the great orbital foundry
    cv.fill(vgrad('#3a4048', '#1a1e24', 0.0, 1.0))
    wm = rrect(0.20, 0.04, 0.96, 0.44, 0.03)
    cv.shape(rrect(0.18, 0.02, 0.98, 0.46, 0.035), '#6a7480', bevel=0.012, gloss=0.4, shadow=0.35, outline=0.6, ow=0.003)
    cv.over('#020410', wm)
    starfield(cv, 80, 0.7, mask=wm, big=0)
    before = cv.img.copy()
    globe(cv, 'earth', 0.62, 0.26, 0.15, seed=14, light=(-0.7, -0.3, 0.5), amb=0.04, land=0.3, cloud=0.5)
    cv.img = before * (1 - wm[..., None]) + cv.img * wm[..., None]
    cv.over('#6a7480', rects([(0.44, 0.04, 0.452, 0.44), (0.70, 0.04, 0.712, 0.44), (0.20, 0.24, 0.96, 0.25)]) * wm)
    cv.over(vgrad('#4a525c', '#2a2e34', 0.5, 1.0), band(0.56, 1.05))
    # the dismantling line, receding to the right
    line_ = poly([(XMIN - 0.05, 0.86), (XMAX + 0.05, 0.58), (XMAX + 0.05, 0.62), (XMIN - 0.05, 0.96)])
    cv.shape(line_, '#2a2e34', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.55, ow=0.003)
    for i, t in enumerate(np.linspace(0.05, 0.62, 5)):
        x = XMIN + (XMAX - XMIN) * t
        y = 0.86 - 0.28 * t - 0.02
        s = 0.16 * (1 - 0.6 * t)
        P = rotf(x, y, 9)
        cas = polys([[P(-s, -s * 0.13), P(s * 0.6, -s * 0.13), P(s, 0.0), P(s * 0.6, s * 0.13), P(-s, s * 0.13)]])
        cv.shape(cas, '#8a929c', bevel=s * 0.08, gloss=0.5, shadow=0.3, outline=0.55, ow=0.003)
        if i % 2 == 0:
            cv.over('#3a3e44', polys([[P(-s * 0.2, -s * 0.13), P(s * 0.2, -s * 0.13), P(s * 0.2, s * 0.13), P(-s * 0.2, s * 0.13)]]) * 0.9)
        ax, ay = x + s * 0.2, y - s * 1.6
        arm = lines([((ax + s * 0.6, ay - s * 0.4), (ax + s * 0.2, ay), (ax, y - s * 0.3))], s * 0.12)
        cv.shape(arm, '#e0a030', bevel=s * 0.04, gloss=0.5, shadow=0.3, outline=0.55, ow=0.003)
        cv.shape(ell(ax + s * 0.2, ay, s * 0.08), '#5a5040', bevel=s * 0.03, shadow=0, outline=0.5, ow=0.003)
        sparks(cv, ax, y - s * 0.25, 10, s * 0.8, rng, w=0.0025)
    # glowing ingots and fuel canisters rolling out towards the cargo craft
    for i, t in enumerate(np.linspace(0.70, 0.86, 4)):
        x = XMIN + (XMAX - XMIN) * t
        y = 0.86 - 0.28 * t - 0.02
        cv.glow(rect(x - 0.025, y - 0.012, x + 0.025, y + 0.004), '#ff8030', 0.02, 0.8)
        cv.shape(rect(x - 0.025, y - 0.012, x + 0.025, y + 0.004), '#ffa040' if i % 2 == 0 else '#c8d0d8', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.5, ow=0.002)
    K.rocket(cv, 1.18, 0.50, 0.16, col='#e8ecf0', trim='#3f7ad0')
    # the bronze of a man beating a sword into a ploughshare, by the line
    px, pb = 0.0, 0.84
    cv.shape(rect(px - 0.09, pb, px + 0.09, pb + 0.12), '#8a8478', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.6, ow=0.003)
    m, hand, (hx, hy), hr = fig(px, pb, 0.34, d=1, arm=(170, 150), arm2=(60, 80), stride=0.2)
    hm = Z()
    if hand is not None:
        hm = union(line([hand, (hand[0] - 0.01, hand[1] - 0.08)], 0.014), rect(hand[0] - 0.035, hand[1] - 0.11, hand[0] + 0.02, hand[1] - 0.075))
    bm = union(m, hm, poly([(px + 0.05, pb - 0.13), (px + 0.16, pb - 0.10), (px + 0.15, pb - 0.08), (px + 0.05, pb - 0.10)]), rect(px + 0.08, pb - 0.08, px + 0.13, pb))
    cv.shape(bm, rgrad(px - 0.05, pb - 0.3, 0.4, '#d8a060', '#6a4220'), bevel=0.012, gloss=0.6, shadow=0.35, outline=0.6, ow=0.003)
    cv.add('#ffd8a0', np.clip(bm - shift(bm, 0.004, 0.003), 0, 1) * 0.4)
    return fin(cv, 'gold', 'gold')


@reg('splash', 'DC')
def hz_proj_dc_representation_convention():
    cv = Canvas(82207)
    if ICON:
        K.interior(cv, '#1e140c', '#5a3a22', 0.5, 0.5)
        doc = rot(rect(0.14, 0.24, 0.84, 0.94), 4, 0.5, 0.6)
        cv.shape(doc, vgrad('#fbf3dc', '#e2d0a4', 0.24, 0.94), bevel=0.012, gloss=0.15, shadow=0.45, outline=0.6)
        cv.mul(rot(rects([(0.22, 0.52 + k * 0.06, 0.76 - 0.1 * (k % 2), 0.53 + k * 0.06) for k in range(4)]), 4, 0.5, 0.6), 0.35)
        sizes = (0.045, 0.06, 0.075, 0.055, 0.04)
        xs = (0.22, 0.34, 0.50, 0.66, 0.78)
        cols = ('#c8643a', '#3f7fd0', '#d8a830', '#9fe6ea', '#b9b9b4')
        for x, r, c in zip(xs, sizes, cols):
            y = 0.37 - (x - 0.5) * 0.07
            cv.shape(ells([(x, y, r, r), (x + r * 0.5, y + r * 0.6, r * 0.45, r * 0.4)]), '#b0281e', bevel=r * 0.4, gloss=0.5, shadow=0.35, outline=0.6)
            orb(cv, x, y, r * 0.55, c, light=(-0.6, -0.6, 0.6), amb=0.2)
        cv.over('#1a1410', line(crp([(0.22, 0.84), (0.30, 0.80), (0.34, 0.86), (0.40, 0.79), (0.46, 0.84), (0.52, 0.80)], 6), 0.01))
        q = blade(bez((0.52, 0.80), (0.70, 0.58), (0.92, 0.36), 16), 0.012, 0.12)
        cv.shape(q, hgrad('#f4f4f0', '#c8ccd4', 0.5, 0.92), bevel=0.02, gloss=0.4, shadow=0.4, outline=0.6)
        cv.mul(lines([((0.60 + 0.06 * k, 0.70 - 0.07 * k), (0.66 + 0.06 * k, 0.70 - 0.07 * k - 0.04)) for k in range(4)], 0.006) * q, 0.3)
        cv.shape(line([(0.50, 0.82), (0.55, 0.77)], 0.016), '#2a2420', bevel=0.004, shadow=0, outline=0.5)
        return fin(cv, 'gold', 'gold')
    # splash: the long conference table
    cv.fill(vgrad('#efe4cc', '#c8b088', 0.0, 0.6))
    cv.over(vgrad('#a88a64', '#6a4a2c', 0.55, 1.0), band(0.55, 1.05))
    for x in (XMIN + 0.06, 0.12, 0.88, XMAX - 0.06):
        cv.add('#fff8e0', rect(x - 0.05, 0.06, x + 0.05, 0.48, soft=3.0) * 0.5)
    # the chart at the head of the table: unequal bars evened by a square-root curve
    cv.shape(rect(0.30, 0.08, 0.70, 0.36), '#1e2a44', bevel=0.008, gloss=0.3, shadow=0.35, outline=0.6, ow=0.003)
    vals = (0.92, 0.30, 0.55, 0.12, 0.70, 0.20)
    for i, v in enumerate(vals):
        x = 0.34 + i * 0.058
        cv.over(['#4a90e0', '#c8643a', '#e8c050', '#9fe6ea', '#6ac050', '#c080e0'][i], rect(x, 0.33 - 0.22 * v, x + 0.036, 0.33) * 0.9)
    cpts = [(0.34 + i * 0.058 + 0.018, 0.33 - 0.22 * math.sqrt(v) * 0.85) for i, v in enumerate(vals)]
    cv.add('#ffffff', line(crp(sorted(cpts), 6), 0.004) * 0.9)
    vp = (0.5, 0.40)
    tbl = poly([(0.40, 0.46), (0.60, 0.46), (1.10, 1.05), (-0.10, 1.05)])
    cv.shape(tbl, vgrad('#7a4a2a', '#4a2a14', 0.46, 1.0), bevel=0.01, gloss=0.4, shadow=0.35, outline=0.55, ow=0.003)
    for side in (-1, 1):
        for i, t in enumerate((0.15, 0.32, 0.52, 0.76)):
            y = 0.46 + 0.54 * t
            x = 0.5 + side * (0.10 + 0.52 * t + 0.04)
            s = 0.12 + 0.30 * t
            if (i + (side > 0)) % 2 == 0:
                screen_face(cv, x - s * 0.22, y - s * 0.95, x + s * 0.22, y - s * 0.25, seed=60 + i * 2 + (side > 0))
            else:
                person(cv, x, y + s * 0.15, s, d=-side, body=['#2a3a5a', '#8a3a2a', '#c8a050', '#2a6a4a'][i], skin=SKINS[(i * 2 + (side > 0)) % 6], hair=HAIRS[i % 6],
                       arm=(70, 100), lean=0.3, ow=0.003)
    doc = poly([(0.43, 0.70), (0.57, 0.70), (0.60, 0.80), (0.40, 0.80)])
    cv.shape(doc, '#fbf3dc', bevel=0.004, gloss=0.1, shadow=0.3, outline=0.5, ow=0.003)
    cv.mul(lines([((0.43, 0.72 + k * 0.015), (0.57, 0.72 + k * 0.015)) for k in range(5)], 0.002) * doc, 0.35)
    return fin(cv, 'gold', 'gold')


def toolbox(cv, x0, y0, x1, y1, col, seed=0):
    w = x1 - x0
    lid = poly([(x0, y0), (x1, y0), (x1 + w * 0.06, y0 - (y1 - y0) * 0.55), (x0 - w * 0.06, y0 - (y1 - y0) * 0.55)])
    cv.shape(lid, darken(col, 0.15), bevel=0.012, gloss=0.4, shadow=0.3, outline=0.6, ow=mw(0.008, 0.003))
    cv.over('#2a2a30', poly([(x0 + w * 0.06, y0), (x1 - w * 0.06, y0), (x1, y0 - (y1 - y0) * 0.42), (x0, y0 - (y1 - y0) * 0.42)]) * 0.85)
    cv.shape(line([(x0 + w * 0.2, y0 - 0.02), (x0 + w * 0.55, y0 - 0.09)], 0.022), '#c8ccd2', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.5, ow=mw(0.008, 0.003))
    cv.shape(ell(x0 + w * 0.58, y0 - 0.095, 0.03), '#c8ccd2', bevel=0.008, gloss=0.6, shadow=0, outline=0.5, ow=mw(0.008, 0.003))
    cv.shape(line([(x0 + w * 0.65, y0 - 0.01), (x0 + w * 0.85, y0 - 0.12)], 0.016), '#e0b030', bevel=0.004, gloss=0.5, shadow=0.2, outline=0.5, ow=mw(0.008, 0.003))
    cv.shape(rect(x0, y0, x1, y1), vgrad(col, darken(col, 0.3), y0, y1), bevel=0.02, gloss=0.4, shadow=0.4, outline=0.6, ow=mw(0.008, 0.003))
    cv.shape(rect(x0 + w * 0.4, y0 + 0.02, x0 + w * 0.6, y0 + 0.05), '#c8ccd2', bevel=0.006, gloss=0.6, shadow=0, outline=0.5, ow=mw(0.008, 0.003))


@reg('splash', 'DC')
def hz_proj_dc_mutual_inspection():
    cv = Canvas(82208)
    if ICON:
        K.interior(cv, '#1a1e24', '#4a5462', 0.5, 0.4)
        toolbox(cv, 0.08, 0.68, 0.46, 0.92, '#e07a2a')
        toolbox(cv, 0.54, 0.68, 0.92, 0.92, '#5a7aa0')
        for (lx, ly, hx, hy, sleeve, skin) in ((0.28, 0.52, 0.80, 0.18, '#5a7aa0', '#c08a5e'), (0.72, 0.52, 0.20, 0.18, '#e07a2a', '#f0c8a0')):
            ang = math.degrees(math.atan2(-(hy - ly), hx - lx))
            magnifier(cv, lx, ly, 0.11, ang=ang, rimc='#c8ccd2', handle='#2a2a30', glass='#ffe0a0', tint=0.2)
            cv.shape(line([(hx, hy), (hx + (hx - lx) * 0.4, hy - 0.2)], 0.09), sleeve, bevel=0.02, gloss=0.3, shadow=0.3, outline=0.6)
            cv.shape(ell(hx, hy, 0.055), skin, bevel=0.02, gloss=0.3, shadow=0.3, outline=0.6)
        return fin(cv, 'gold', 'gold')
    # splash: the orbital shipyard, inspectors of rival worlds on the gantry
    cv.fill(vgrad('#01030a', '#0a1028'))
    starfield(cv, 110, 0.8, big=3)
    K.limb(cv, 'earth', 0.86, 1.4)
    # the unfinished hull in its frame
    hy0, hy1 = 0.20, 0.54
    ym = (hy0 + hy1) / 2
    scaf = lines([((x, 0.10), (x, 0.64)) for x in (-0.18, 0.86)] + [((-0.18, y), (0.86, y)) for y in (0.12, 0.62)], 0.006)
    cv.shape(scaf, '#5a6068', bevel=0, shadow=0, outline=0.4, ow=0.002)
    ribs = Z()
    for x in np.linspace(0.40, 0.80, 8):
        ribs = union(ribs, arc(x, ym, 0.03, (hy1 - hy0) / 2, 90, 270, 0.007))
    ribs = union(ribs, lines([((0.40, y), (0.80, y)) for y in (hy0 + 0.004, ym, hy1 - 0.004)], 0.005))
    cv.shape(ribs, '#8a929c', bevel=0.004, gloss=0.4, shadow=0, outline=0.5, ow=0.003)
    hull = poly([(-0.16, ym), (-0.04, hy0 + 0.03), (0.06, hy0), (0.42, hy0), (0.42, hy1), (0.06, hy1), (-0.04, hy1 - 0.03)])
    cv.shape(hull, vgrad('#d8dee4', '#5a646e', hy0, hy1), bevel=0.03, gloss=0.5, shadow=0, outline=0.6, ow=0.003)
    cv.mul(lines([((x, hy0 + 0.01), (x, hy1 - 0.01)) for x in np.linspace(0.06, 0.40, 6)] + [((-0.04, ym), (0.42, ym))], 0.002) * hull, 0.3)
    cv.add('#ffe0a0', np.clip(hull - shift(hull, 0.0, 0.006), 0, 1) * 0.3)
    for (x, y) in ((-0.05, hy0 - 0.02), (0.40, hy0 - 0.03), (0.72, hy1 + 0.02), (0.20, hy1 + 0.03), (0.60, hy0 - 0.04)):
        glowdot(cv, x, y, 0.006, '#ffd890', g=5.0, strength=1.0)
        cv.add('#fff0c0', poly([(x, y), (x - 0.12, y + 0.25), (x + 0.12, y + 0.25)], soft=10.0) * 0.06)
    # the gantry in the foreground
    gy = 0.80
    cv.shape(rect(XMIN - 0.05, gy, XMAX + 0.05, gy + 0.03), '#5a6068', bevel=0.006, gloss=0.4, shadow=0.35, outline=0.6, ow=0.003)
    cv.shape(lines([((x, gy), (x, gy - 0.14)) for x in np.arange(XMIN, XMAX, 0.1)] + [((XMIN - 0.05, gy - 0.14), (XMAX + 0.05, gy - 0.14))], 0.005), '#e0a030', bevel=0, shadow=0.2, outline=0.45, ow=0.002)
    cv.shape(rect(0.80, 0.56, 0.92, 0.79), '#4a525c', bevel=0.008, gloss=0.4, shadow=0.35, outline=0.6, ow=0.003)
    cv.over('#2a6a4a', rect(0.82, 0.58, 0.90, 0.66) * 0.9)
    cv.shape(rect(0.835, 0.70, 0.885, 0.72), '#b0281e', bevel=0.003, gloss=0.5, shadow=0, outline=0.4, ow=0.002)
    for (x, s, suit, stripe, d) in ((0.10, 0.26, '#e8ecf0', '#c8643a', 1), (0.30, 0.27, '#e8ecf0', '#3f7fd0', 1), (0.70, 0.28, '#f0e4c8', '#e0a030', 1),
                                     (1.02, 0.27, '#d8dce0', '#6a4a8a', -1), (1.15, 0.25, '#e8ecf0', '#2a8a6a', -1)):
        m, hand, (hx, hy), hr = person(cv, x, gy, s, d=d, body=suit, legs=darken(suit, 0.15), skin='#c8d0d8', hair='#c8d0d8', arm=(60, 90), stride=0.15, ow=0.003)
        cv.over(stripe, m * band(gy - s * 0.66, gy - s * 0.58) * 0.95)
        cv.shape(ell(hx, hy, hr * 1.25), '#eef2f6', bevel=0.004, gloss=0.6, shadow=0, outline=0.5, ow=0.002)
        cv.shape(ell(hx + d * hr * 0.4, hy, hr * 0.8, hr * 0.7), '#d0a038', bevel=0.003, gloss=0.8, shadow=0, outline=0.4, ow=0.002)
        if hand is not None and x > 0.9:
            cv.shape(rrect(hand[0] - 0.03, hand[1] - 0.025, hand[0] + 0.01, hand[1] + 0.02, 0.004), '#1a1e24', bevel=0.003, gloss=0.5, shadow=0.2, outline=0.5, ow=0.002)
            cv.add('#7ad0ff', rect(hand[0] - 0.026, hand[1] - 0.02, hand[0] + 0.006, hand[1] + 0.015) * 0.8)
    return fin(cv, 'gold', 'gold')


def clasped_hands(cv, cx, cy, s, sl1='#2f5ab0', sl2='#c8a040', sk1='#c08a5e', sk2='#f0c8a0'):
    """A handshake: forearms rising from the lower left and lower right, the hands gripping at (cx, cy)."""
    ow = mw(0.008, 0.003)
    for (sg, sl) in ((-1, sl1), (1, sl2)):
        cv.shape(line([(cx + sg * s * 1.0, cy + s * 0.75), (cx + sg * s * 0.42, cy + s * 0.12)], s * 0.36), sl, bevel=s * 0.08, gloss=0.3, shadow=0.35, outline=0.6, ow=ow)
        cv.shape(rot(rrect(cx + sg * s * 0.42 - s * 0.2, cy + s * 0.06, cx + sg * s * 0.42 + s * 0.2, cy + s * 0.20, s * 0.05), sg * 42, cx + sg * s * 0.42, cy + s * 0.13),
                 lighten(sl, 0.35), bevel=s * 0.05, gloss=0.5, shadow=0.2, outline=0.6, ow=ow)
    back = poly([(cx + s * 0.40, cy + s * 0.02), (cx + s * 0.10, cy - s * 0.16), (cx - s * 0.30, cy - s * 0.10), (cx - s * 0.32, cy + s * 0.06), (cx + s * 0.05, cy + s * 0.12), (cx + s * 0.36, cy + s * 0.16)])
    cv.shape(back, sk2, bevel=s * 0.07, gloss=0.3, shadow=0.3, outline=0.6, ow=ow)
    front = poly([(cx - s * 0.40, cy + s * 0.02), (cx - s * 0.12, cy - s * 0.12), (cx + s * 0.18, cy - s * 0.10), (cx + s * 0.30, cy + s * 0.02), (cx + s * 0.20, cy + s * 0.16), (cx - s * 0.34, cy + s * 0.18)])
    cv.shape(front, sk1, bevel=s * 0.07, gloss=0.3, shadow=0.3, outline=0.6, ow=ow)
    cv.mul(lines([((cx + s * 0.02 + k * s * 0.08, cy - s * 0.10), (cx + s * 0.06 + k * s * 0.08, cy + s * 0.14)) for k in range(3)], max(s * 0.012, mw(0.006, 0.002))) * front, 0.35)
    cv.shape(line([(cx - s * 0.06, cy - s * 0.10), (cx - s * 0.20, cy - s * 0.22), (cx - s * 0.30, cy - s * 0.20)], s * 0.10), sk2, bevel=s * 0.03, gloss=0.3, shadow=0.25, outline=0.6, ow=ow)


@reg('splash', 'DC')
def hz_proj_dc_perpetual_peace():
    cv = Canvas(82209)
    if ICON:
        cv.fill(rgrad(0.5, 0.5, 0.85, '#22387a', '#060a1e'))
        starfield(cv, 16, 0.5, big=0)
        olive_branch(cv, (0.14, 0.86), (0.88, 0.16), 0.7, n=9, seed=2)
        cx, cy = 0.5, 0.60
        cv.over('#e8c870', ring(cx, cy, 0.40, 0.15, 0.01) * 0.7)
        cols = ['#c8643a', '#3f7fd0', '#e8c877', '#9fe6ea', '#d9b48a', '#b9b9b4']
        for i, a in enumerate(np.linspace(-30, 330, 6, endpoint=False)):
            t = math.radians(a)
            x, y = cx + 0.40 * math.cos(t), cy + 0.15 * math.sin(t)
            if math.sin(t) < 0:
                orb(cv, x, y, 0.045, cols[i], light=(-0.6, -0.6, 0.5), amb=0.15)
        clasped_hands(cv, 0.5, 0.44, 0.36)
        for i, a in enumerate(np.linspace(-30, 330, 6, endpoint=False)):
            t = math.radians(a)
            x, y = cx + 0.40 * math.cos(t), cy + 0.15 * math.sin(t)
            if math.sin(t) >= 0:
                orb(cv, x, y, 0.05, cols[i], light=(-0.6, -0.6, 0.5), amb=0.15)
        return fin(cv, 'gold', 'gold')
    # splash: the signing in a great hall open to the stars
    cv.fill(vgrad('#02040e', '#0c1636', 0.0, 0.5))
    starfield(cv, 140, 0.9, mask=band(-1, 0.42), big=4)
    cv.add('#3a4aa0', ell(0.5, 0.0, 0.8, 0.3, soft=30.0) * 0.2)
    for x in np.linspace(XMIN + 0.04, XMAX - 0.04, 8):
        cv.shape(rect(x - 0.03, 0.12, x + 0.03, 0.62), hgrad('#f2ecdc', '#a89c88', x - 0.03, x + 0.03), bevel=0.012, gloss=0.3, shadow=0.35, outline=0.55, ow=0.003)
    cv.over('#e8dcc4', band(0.40, 0.44))
    cv.over(vgrad('#c8b898', '#6a5a48', 0.6, 1.0), band(0.60, 1.05))
    for i, (x0, kind) in enumerate(((XMIN + 0.08, 'dome'), (1.02, 'ring'))):
        screen = rect(x0, 0.44, x0 + 0.20, 0.58)
        cv.shape(rect(x0 - 0.01, 0.435, x0 + 0.21, 0.588), '#1a1c22', bevel=0.006, shadow=0.3, outline=0.55, ow=0.003)
        cv.over(vgrad('#0a1430', '#2a3a6a', 0.44, 0.58), screen)
        if kind == 'dome':
            cv.over('#8ad0f0', ell(x0 + 0.10, 0.58, 0.09, 0.10) * band(-1, 0.58) * screen * 0.4)
        else:
            cv.over('#c8d0dc', ring(x0 + 0.10, 0.51, 0.08, 0.03, 0.008) * screen * 0.8)
        crowd_layer(cv, [(x0 + 0.02 + k * 0.022, 0.585, 0.05) for k in range(8)], ['#e8e0d0', '#3a5a8a', '#b0402a', '#e0a030'], seed=70 + i, arms=0.4, rim=0.2, ol=0.3)
    cv.add('#f8f8ff', poly([(0.44, 0.0), (0.56, 0.0), (0.66, 0.80), (0.34, 0.80)], soft=12.0) * 0.20)
    cv.shape(poly([(0.36, 0.70), (0.64, 0.70), (0.68, 0.76), (0.32, 0.76)]), '#5a3418', bevel=0.008, gloss=0.4, shadow=0.35, outline=0.6, ow=0.003)
    cv.shape(rect(0.35, 0.76, 0.65, 0.90), '#4a2a14', bevel=0.01, gloss=0.3, shadow=0.35, outline=0.6, ow=0.003)
    X.book(cv, 0.50, 0.70, 0.22, cover='#2a3a7a', pages='#fbf6e8')
    cv.add('#ffffff', ell(0.50, 0.70, 0.12, 0.04, soft=6.0) * 0.4)
    person(cv, 0.40, 0.86, 0.30, d=1, body='#a8462a', legs='#3a2a24', skin='#c08a5e', hair='#2a1e16', arm=(80, 110), lean=0.3, ow=0.003)
    for (x, s, c, sk) in ((0.66, 0.29, '#c8a040', '#6e4a30'), (0.80, 0.30, '#3a6ab0', '#f0c8a0'), (0.94, 0.29, '#8a929c', '#e0b088'), (1.08, 0.28, '#e8e2d6', '#9a6a44'), (0.20, 0.28, '#2a6a4a', '#4e3424')):
        person(cv, x, 0.92, s, d=-1 if x > 0.5 else 1, body=c, legs=darken(c, 0.4), skin=sk, hair=HAIRS[int(x * 10) % 6], arm=10, ow=0.003)
    return fin(cv, 'gold', 'gold')


# ============================================================== DC - chronicle events (256 px)
@reg('event', 'DC')
def hz_dc_assembly_convenes():
    cv = Canvas(82301)
    cv.fill(vgrad('#0c1434', '#2a3a66', 0.0, 0.5))
    cv.over('#d8b050', arc(0.5, 0.62, 0.75, 0.5, 180, 360, 0.006) * 0.6)
    for i, x in enumerate((0.08, 0.29, 0.50, 0.71, 0.92)):
        y0 = 0.08 + 0.05 * abs(x - 0.5) * 2
        screen_face(cv, x - 0.085, y0, x + 0.085, y0 + 0.12, seed=90 + i)
    for i, x in enumerate((0.185, 0.395, 0.605, 0.815)):
        envoy_flag(cv, x - 0.02, 0.10, 0.04, 0.16, ENVOY_FLAGS[(i * 3) % len(ENVOY_FLAGS)])
    cv.over('#c8b090', band(0.30, 0.34))
    rm = tiers(cv, 0.5, 0.86, [0.20, 0.36, 0.52, 0.68, 0.84], 0.36, 0.04, seed=11, ps=1.35, arms=0.25, depth=0.07)
    cv.over('#16204a', ell(0.5, 0.86, 0.15, 0.15 * 0.36, soft=1.0))
    # the clerk at the lectern, reading the roll of the worlds
    cv.shape(poly([(0.42, 0.76), (0.58, 0.76), (0.56, 0.92), (0.44, 0.92)]), '#7a4a26', bevel=0.01, gloss=0.4, shadow=0.35, outline=0.6, ow=0.005)
    roll = poly([(0.46, 0.72), (0.54, 0.72), (0.56, 0.99), (0.47, 1.02)])
    person(cv, 0.5, 0.80, 0.24, d=-1, body='#1e2c5a', skin='#c08a5e', hair='#3a2a20', arm=(140, 160), arm2=(150, 165), ow=0.005)
    cv.shape(roll, vgrad('#fbf3dc', '#e2d0a4', 0.72, 1.0), bevel=0.006, gloss=0.2, shadow=0.35, outline=0.55, ow=0.004)
    cv.mul(lines([((0.475, 0.75 + k * 0.03), (0.53, 0.75 + k * 0.03)) for k in range(8)], 0.003) * roll, 0.3)
    cv.shape(ell(0.5, 0.715, 0.05, 0.015), '#efe4c8', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.5, ow=0.004)
    tiers_near(cv, rm, 5, 0.86, 0.04)
    return fin(cv)


def spaceplane(cv, x, y, s, d=1, col='#f4f6f8', trim='#2f5ab0'):
    """A sleek winged shuttle seen from the side, nose towards d."""
    T = lambda u, v: (x + d * u * s, y - v * s)
    body = poly([T(0.55, 0.02), T(0.40, 0.09), T(-0.40, 0.10), T(-0.50, 0.06), T(-0.50, -0.06), T(0.30, -0.07), T(0.52, -0.03)])
    wing = poly([T(0.10, -0.04), T(-0.30, -0.18), T(-0.46, -0.18), T(-0.36, -0.03)])
    fin_ = poly([T(-0.30, 0.08), T(-0.46, 0.30), T(-0.52, 0.30), T(-0.48, 0.06)])
    cv.shape(union(wing, fin_), darken(col, 0.12), bevel=s * 0.03, gloss=0.5, shadow=0.3, outline=0.6, ow=mw(0.008, 0.004))
    cv.shape(body, col, bevel=s * 0.05, gloss=0.6, shadow=0.35, outline=0.6, ow=mw(0.008, 0.004))
    cv.over(trim, poly([T(0.40, 0.0), T(-0.48, 0.0), T(-0.48, -0.025), T(0.40, -0.025)]) * 0.9)
    cv.over('#1a2a44', poly([T(0.44, 0.03), T(0.34, 0.075), T(0.28, 0.06), T(0.36, 0.02)]) * 0.9)


@reg('event', 'DC')
def hz_dc_first_envoys():
    cv = Canvas(82302)
    K.sky(cv, 'dawn', horizon=0.70, clouds=0.25, sun=(0.82, 0.62, 0.05, '#fff0c0'))
    ground(cv, 0.70, '#b8b0a0', '#7a7266', rough=0.15)
    # the old stone academy with its balcony of waving teachers
    cv.shape(rect(-0.05, 0.14, 0.34, 0.76), hgrad('#e8dcc0', '#b0a080', -0.05, 0.34), bevel=0.012, gloss=0.2, shadow=0.35, outline=0.55, ow=0.005)
    cv.shape(poly([(-0.07, 0.15), (0.145, 0.04), (0.36, 0.15)]), '#7a5a44', bevel=0.012, gloss=0.2, shadow=0.3, outline=0.55, ow=0.005)
    win = Z()
    for x in (0.04, 0.14, 0.24):
        win = union(win, union(rect(x - 0.03, 0.20, x + 0.03, 0.32), ell(x, 0.20, 0.03)), rect(x - 0.03, 0.56, x + 0.03, 0.70))
    cv.over('#3a4a5a', win * 0.85)
    crowd_layer(cv, [(0.03, 0.47, 0.12), (0.11, 0.47, 0.12), (0.19, 0.47, 0.12), (0.27, 0.47, 0.12)], ['#2a3a5a', '#6a3a2a', '#3a5a3a', '#5a4a6a'], seed=3, arms='raise',
                hairs=['#d8d0c4', '#b8a890', '#8a7a6a', '#2a1e16'])
    cv.shape(rect(-0.05, 0.46, 0.36, 0.48), '#d8ccb0', bevel=0.004, shadow=0.3, outline=0.5, ow=0.004)
    cv.shape(rects([(-0.04 + i * 0.03, 0.48, -0.03 + i * 0.03, 0.53) for i in range(13)]), '#e2d6bc', bevel=0.002, shadow=0.2, outline=0.4, ow=0.003)
    cv.shape(rect(-0.05, 0.53, 0.36, 0.545), '#d8ccb0', bevel=0.004, shadow=0.3, outline=0.5, ow=0.004)
    # the shuttle and its boarding ramp
    spaceplane(cv, 0.74, 0.50, 0.62, d=1)
    rp = poly([(0.40, 0.88), (0.48, 0.88), (0.70, 0.55), (0.66, 0.55)])
    cv.shape(rp, '#9aa4ae', bevel=0.006, gloss=0.4, shadow=0.35, outline=0.55, ow=0.004)
    cv.shape(lines([((0.40, 0.84), (0.66, 0.51))], 0.006), '#c8ccd2', bevel=0, shadow=0.2, outline=0.4, ow=0.003)
    for i, (t, s, c) in enumerate(((0.12, 0.22, '#1e2c5a'), (0.32, 0.20, '#e8ecf0'), (0.52, 0.18, '#3a2a2a'), (0.72, 0.16, '#e8ecf0'))):
        x = 0.44 + (0.68 - 0.44) * t
        y = 0.88 - (0.88 - 0.55) * t
        m, hand, hc, hr = person(cv, x, y, s, d=1, body=c, legs='#22262e', skin=SKINS[(i * 2 + 1) % 6], hair=HAIRS[i % 5], arm=15, arm2=-25, stride=0.25, ow=0.004)
        if hand is not None:
            cv.shape(rrect(hand[0] - s * 0.02, hand[1] - s * 0.02, hand[0] + s * 0.14, hand[1] + s * 0.09, s * 0.01), '#6a3a1c', bevel=0.003, gloss=0.4, shadow=0.2, outline=0.5, ow=0.003)
    return fin(cv)


@reg('event', 'DC')
def hz_dc_speaker_elected():
    cv = Canvas(82303)
    cv.fill(vgrad('#14204a', '#2a3a6a', 0.0, 0.6))
    gold_sun(cv, 0.5, 0.14, 0.07, rays=16, rl=1.6, glow=0.7)
    rm = tiers(cv, 0.5, 1.02, [0.30, 0.46, 0.62, 0.78, 0.94], 0.34, 0.05, seed=21, ps=1.2, arms='clap', depth=0.07)
    # the steps and the high chair
    for i in range(5):
        y = 0.54 + i * 0.07
        w = 0.14 + i * 0.05
        cv.shape(rect(0.5 - w, y, 0.5 + w, y + 0.072), '#e8dcc4' if i % 2 else '#d8ccb0', bevel=0.006, gloss=0.2, shadow=0.3, outline=0.5, ow=0.004)
    cv.shape(union(rrect(0.42, 0.26, 0.58, 0.48, 0.02), rect(0.41, 0.44, 0.59, 0.55)), '#5a2a1a', bevel=0.02, gloss=0.4, shadow=0.4, outline=0.6, ow=0.005)
    cv.shape(rrect(0.445, 0.29, 0.555, 0.44, 0.015), '#2a3a7a', bevel=0.01, gloss=0.4, shadow=0, outline=0.5, ow=0.004)
    cv.over('#d8b050', ring(0.5, 0.26, 0.08, 0.02, 0.006) * 0.0 + rect(0.42, 0.255, 0.58, 0.265) * 0.9)
    # two delegates of rival worlds lead the new Speaker up, laughing
    person(cv, 0.36, 0.84, 0.30, d=1, body='#b03a2a', legs='#5a1a12', skin='#c08a5e', hair='#2a1e16', arm=(60, 70), stride=0.2, lean=0.15, coat=0.3, ow=0.005)
    person(cv, 0.64, 0.84, 0.30, d=-1, body='#2a8a6a', legs='#123a2a', skin='#f0c8a0', hair='#d8d0c4', arm=(60, 70), stride=0.2, lean=0.15, coat=0.3, ow=0.005)
    person(cv, 0.50, 0.80, 0.30, d=1, body='#1e2c5a', legs='#0e1630', skin='#6e4a30', hair='#141414', arm=(100, 140), arm2=(100, 140), stride=0.05, lean=-0.1, coat=0.3, ow=0.005)
    tiers_near(cv, rm, 5, 1.02, 0.05)
    return fin(cv)


@reg('event', 'DC')
def hz_dc_charter_ratified():
    cv = Canvas(82304)
    cv.fill(vgrad('#2a2c3a', '#4a4440', 0.0, 1.0))
    for x in (0.12, 0.88):
        cv.shape(rect(x - 0.07, 0.0, x + 0.07, 0.86), hgrad('#7a7268', '#3a3634', x - 0.07, x + 0.07), bevel=0.02, gloss=0.2, shadow=0.35, outline=0.55, ow=0.005)
    wm = union(rect(0.22, 0.04, 0.40, 0.24), ell(0.31, 0.04, 0.09, 0.06))
    cv.over(vgrad('#cfe4ff', '#9ac0f0', 0.0, 0.24), wm)
    cv.over('#4a4440', rects([(0.305, 0.0, 0.315, 0.24), (0.22, 0.13, 0.40, 0.14)]) * wm)
    cv.add('#d8e8ff', poly([(0.22, 0.08), (0.40, 0.04), (0.74, 0.60), (0.46, 0.70)], soft=10.0) * 0.30)
    cv.over(vgrad('#5a5048', '#3a3430', 0.8, 1.0), band(0.80, 1.05))
    cv.shape(poly([(0.44, 0.62), (0.56, 0.62), (0.60, 0.92), (0.40, 0.92)]), '#6a4426', bevel=0.012, gloss=0.4, shadow=0.4, outline=0.6, ow=0.005)
    cv.shape(poly([(0.28, 0.56), (0.72, 0.56), (0.66, 0.64), (0.34, 0.64)]), '#7a5030', bevel=0.01, gloss=0.4, shadow=0.35, outline=0.6, ow=0.005)
    X.book(cv, 0.5, 0.46, 0.52, cover='#6a2a1e', pages='#fbf3dc')
    rng = np.random.default_rng(4)
    for side in (-1, 1):
        for col_ in range(2):
            x0 = 0.5 + side * (0.04 + col_ * 0.11) - (0.09 if side < 0 else 0)
            style = int(rng.integers(3))
            for k in range(7):
                y = 0.40 + k * 0.022
                if style == 0:
                    cv.mul(rect(x0, y, x0 + 0.08 * (0.6 + 0.4 * rng.random()), y + 0.004), 0.45)
                elif style == 1:
                    cv.mul(ells([(x0 + 0.01 + i * 0.012, y + 0.002, 0.004, 0.004) for i in range(6)]), 0.45)
                else:
                    cv.mul(rects([(x0 + i * 0.014, y - 0.006, x0 + i * 0.014 + 0.003, y + 0.006) for i in range(6)]), 0.45)
    cv.add('#fff8e0', ell(0.52, 0.46, 0.16, 0.08, soft=8.0) * 0.25)
    person(cv, 0.74, 0.92, 0.30, d=-1, body='#e0a030', legs='#3a4a6a', skin='#c08a5e', hair='#2a1e16', arm=(155, 135), arm2=(120, 100), lean=0.1, ow=0.005)
    return fin(cv)


@reg('event', 'DC')
def hz_dc_open_skies():
    cv = Canvas(82305)
    cv.fill(vgrad('#eef4f8', '#d8e2ea', 0.0, 1.0))
    bay = rrect(0.08, 0.06, 0.92, 0.52, 0.04)
    cv.over(vgrad('#2a6ad0', '#bfe4f8', 0.06, 0.52), bay)
    cv.over('#ffffff', np.clip((noise(cv.rng, 6, 3) - 0.55) * 3, 0, 1) * bay * 0.6)
    crafts = [(0.24, 0.20, 0.10, 1, '#e8402a'), (0.50, 0.30, 0.16, -1, '#f4f6f8'), (0.74, 0.16, 0.09, -1, '#e0a030'), (0.36, 0.42, 0.07, 1, '#2a8a6a'), (0.84, 0.36, 0.06, 1, '#6a4aa8')]
    for (x, y, s, d, c) in crafts:
        if s > 0.12:
            spaceplane(cv, x, y, s * 2.2, d=d, col=c, trim='#2f5ab0')
        elif s > 0.08:
            T = lambda u, v: (x + d * u * s, y + v * s)
            cv.shape(polys([[T(-0.40, -0.14), T(-0.20, -0.14), T(-0.34, -0.50), T(-0.50, -0.50)], [T(-0.40, 0.14), T(-0.20, 0.14), T(-0.34, 0.50), T(-0.50, 0.50)]]),
                     '#3a4a7a', bevel=0.004, gloss=0.5, shadow=0.2, outline=0.55, ow=0.004)
            cv.shape(poly([T(-0.55, -0.16), T(0.30, -0.16), T(0.52, -0.06), T(0.52, 0.06), T(0.30, 0.16), T(-0.55, 0.16)]), c, bevel=s * 0.08, gloss=0.6, shadow=0.3, outline=0.6, ow=0.004)
            cv.over('#1a2a44', ells([(*T(0.30 - k * 0.14, -0.02), s * 0.03, s * 0.03) for k in range(4)]) * 0.9)
            cv.glow(ell(*T(-0.62, 0.0), s * 0.12), '#9fd8ff', s * 0.3, 0.9)
        else:
            cv.shape(rot(ring(x, y, s * 0.6, s * 0.22, s * 0.12), 8, x, y), c, bevel=s * 0.06, gloss=0.6, shadow=0.3, outline=0.6, ow=0.004)
            cv.shape(ell(x, y - s * 0.05, s * 0.2), '#e8ecf0', bevel=s * 0.08, gloss=0.6, shadow=0.2, outline=0.55, ow=0.004)
            cv.glow(ell(x, y + s * 0.2, s * 0.1), '#9fd8ff', s * 0.3, 0.9)
    cv.shape(sub(rect(0.0, 0.0, 1.0, 0.58), bay), '#f2f4f6', bevel=0.01, gloss=0.3, shadow=0.2, outline=0.5, ow=0.004)
    cv.over('#c8d0d8', rects([(0.0, 0.52, 1.0, 0.56)]))
    for i, x in enumerate(np.linspace(0.12, 0.88, 6)):
        envoy_flag(cv, x - 0.03, 0.56, 0.06, 0.10, ENVOY_FLAGS[i % len(ENVOY_FLAGS)])
    cv.over(vgrad('#e2e6ea', '#b8c0c8', 0.66, 1.0), band(0.66, 1.05))
    # the customs desk with no queue, and the travellers streaming past
    cv.shape(rect(0.70, 0.72, 0.98, 0.84), '#8a96a4', bevel=0.012, gloss=0.4, shadow=0.35, outline=0.6, ow=0.005)
    person(cv, 0.84, 0.74, 0.20, d=-1, body='#2a5a8a', skin='#9a6a44', hair='#2a1e16', arm=(120, 150), ow=0.004)
    cv.shape(rect(0.68, 0.70, 1.0, 0.725), '#c8d0d8', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.55, ow=0.004)
    for i, (x, b, s, c) in enumerate(((0.10, 0.92, 0.30, '#c84a2a'), (0.24, 0.86, 0.26, '#3a6ab0'), (0.38, 0.95, 0.32, '#e0a030'), (0.52, 0.88, 0.27, '#2a8a6a'), (0.64, 0.97, 0.30, '#6a4aa8'))):
        m, hand, hc, hr = person(cv, x, b, s, d=1, body=c, legs='#2a2a34', skin=SKINS[(i * 2) % 6], hair=HAIRS[(i + 1) % 6], arm=10, arm2=-15, stride=0.25, ow=0.004)
        if hand is not None:
            bx, by = hand[0] + s * 0.02, hand[1] + s * 0.02
            cv.shape(rrect(bx - s * 0.06, by, bx + s * 0.16, by + s * 0.18, s * 0.03), ['#5a3a24', '#2a3a5a', '#8a2a2a', '#3a5a3a', '#4a4a4a'][i], bevel=0.004, gloss=0.4, shadow=0.3, outline=0.55, ow=0.003)
    return fin(cv)


@reg('event', 'DC')
def hz_dc_last_warhead():
    cv = Canvas(82306)
    cv.fill(vgrad('#f2f4f6', '#c8d0d8', 0.0, 1.0))
    wm = rrect(0.58, 0.06, 0.96, 0.46, 0.04)
    cv.shape(rrect(0.56, 0.04, 0.98, 0.48, 0.05), '#9aa4b0', bevel=0.012, gloss=0.4, shadow=0.3, outline=0.55, ow=0.005)
    cv.over('#020410', wm)
    starfield(cv, 40, 0.7, mask=wm, big=0)
    before = cv.img.copy()
    globe(cv, 'earth', 0.80, 0.40, 0.22, seed=24, light=(-0.6, -0.5, 0.5), amb=0.05, land=0.3, cloud=0.45)
    cv.img = before * (1 - wm[..., None]) + cv.img * wm[..., None]
    cv.add('#cfe8ff', wm * 0.05)
    cv.over(vgrad('#d8dee4', '#a8b0b8', 0.62, 1.0), band(0.66, 1.05))
    cv.shape(rect(0.10, 0.64, 0.92, 0.70), '#e8ecf0', bevel=0.01, gloss=0.5, shadow=0.35, outline=0.6, ow=0.005)
    cv.shape(rects([(0.14, 0.70, 0.18, 0.92), (0.84, 0.70, 0.88, 0.92)]), '#8a96a4', bevel=0.006, shadow=0.3, outline=0.55, ow=0.004)
    # the empty casing, opened, lying on the bench
    ca = poly([(0.20, 0.64), (0.20, 0.54), (0.30, 0.52), (0.56, 0.585), (0.56, 0.64)])
    cv.shape(ca, hgrad('#a8b0b8', '#5a646e', 0.2, 0.56), bevel=0.02, gloss=0.5, shadow=0.35, outline=0.6, ow=0.005)
    cv.shape(poly([(0.26, 0.535), (0.44, 0.565), (0.42, 0.62), (0.26, 0.62)]), '#2a2e34', bevel=0.004, depth=-1.0, gloss=0, shadow=0, outline=0.4, ow=0.004)
    cv.shape(poly([(0.26, 0.535), (0.44, 0.565), (0.40, 0.44), (0.26, 0.42)]), '#8a929c', bevel=0.01, gloss=0.5, shadow=0.3, outline=0.55, ow=0.004)
    # the engineer lifting out the sealed canister; inspectors in their colours watch
    m, hand, hc, hr = person(cv, 0.44, 0.66, 0.30, d=-1, body='#f2f2ee', legs='#5a646e', skin='#c08a5e', hair='#2a1e16', arm=(150, 160), arm2=(140, 155), ow=0.005)
    if hand is not None:
        cn = rrect(hand[0] - 0.035, hand[1] - 0.09, hand[0] + 0.035, hand[1] + 0.0, 0.01)
        cv.shape(cn, '#e0b030', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.6, ow=0.004)
        cv.shape(rect(hand[0] - 0.035, hand[1] - 0.055, hand[0] + 0.035, hand[1] - 0.04), '#b0281e', bevel=0.003, shadow=0, outline=0.4, ow=0.003)
    for (x, s, suit, d) in ((0.08, 0.34, '#c8643a', 1), (0.20, 0.30, '#3f7fd0', 1), (0.70, 0.32, '#2a8a6a', -1), (0.84, 0.34, '#6a4aa8', -1)):
        person(cv, x, 0.98, s, d=d, body=suit, legs=darken(suit, 0.35), skin=SKINS[int(x * 20) % 6], hair=HAIRS[int(x * 30) % 6], arm=(40, 70) if x < 0.5 else 10, ow=0.005)
    return fin(cv)


@reg('event', 'DC')
def hz_dc_epilogue():
    cv = Canvas(82307)
    cv.fill(vgrad('#01030c', '#081232', 0.0, 1.0))
    starfield(cv, 110, 0.8, big=3)
    K.rays(cv, -0.2, 0.5, '#2a3a7a', n=10, strength=0.0)
    worlds = [(0.72, 0.42, 0.034, 'mars'), (0.88, 0.26, 0.065, 'jupiter'), (0.52, 0.17, 0.045, 'saturn'), (0.94, 0.10, 0.026, 'uranus'), (0.28, 0.10, 0.024, 'neptune')]
    habs = [(0.12, 0.30), (0.96, 0.56), (0.64, 0.07), (0.40, 0.30), (0.80, 0.62)]
    hx, hy = 0.36, 0.53
    lm = lines([((hx, hy - 0.02), (x, y)) for (x, y, r, k) in worlds] + [((hx, hy - 0.02), p) for p in habs] + [((hx, hy - 0.02), (0.64, 0.78))], 0.003)
    cv.glow(lm, '#ffd890', 0.01, 0.6)
    cv.add('#fff0c8', lm * 0.45)
    for (x, y, r, k) in worlds:
        if k == 'saturn':
            K.planet(cv, x, y, r, 'saturn', light=(-0.6, 0.4))
        else:
            K.planet(cv, x, y, r, k, light=(-0.6, 0.4), ring=False)
        glowdot(cv, x + r * 1.2, y - r * 0.6, 0.006, '#ffe8a0', g=4.0, strength=1.0)
    for (x, y) in habs:
        cv.add('#c8d8ff', ring(x, y, 0.016, 0.006, 0.002) * 0.7)
        glowdot(cv, x, y, 0.004, '#ffe8a0', g=4.0, strength=1.0)
    mf = moon_field(np.random.default_rng(5), 0.64, 0.78, 0.075)
    orb(cv, 0.64, 0.78, 0.075, mf, light=(-0.7, -0.3, 0.5), amb=0.05)
    glowdot(cv, 0.71, 0.73, 0.006, '#ffe8a0', g=4.0, strength=1.0)
    ex, ey, er = 0.18, 1.12, 0.52
    rng = np.random.default_rng(9)
    col = earth_field(rng, ex, ey, er, lon0=0.6, tilt=20, land=0.35, cloud=0.4)
    disc, lam = orb(cv, ex, ey, er, col, light=(-0.9, -0.6, 0.0), amb=0.03, atmo='#5a9aff', atmo_s=1.2)
    landm = np.clip((col[..., 1] - col[..., 2]) * 6 + 0.15, 0, 1)
    city = np.clip((noise(cv.rng, 70, 2) - 0.64) * 9, 0, 1) * disc * np.clip((0.02 - lam) / 0.15, 0, 1) * landm
    cv.add('#ffc860', city * 0.85)
    ring_hall(cv, hx, hy, 0.17, 0.05, 0.028, tilt=-6, seed=8)
    return fin(cv)


# ==== SCENES END ====


# ============================================================== render driver and contact sheets
def _ids_for(mode):
    if mode == 'splash':
        return list(SPLASH)
    if mode == 'event':
        return list(EVENTS)
    return [k for k in ICONS if k not in EVENTS]


def make_sheets(mode, keys, tag=''):
    from PIL import ImageDraw as _D
    out = os.path.join(HERE, 'out')
    outs = []
    bg = (40, 40, 44)
    if mode == 'splash':
        per, cw, ch = 9, 360, 240
        for si in range(0, len(keys), per):
            chunk = keys[si:si + per]
            sh = Image.new('RGB', (3 * (cw + 8) + 8, ((len(chunk) + 2) // 3) * (ch + 22) + 8), bg)
            d = _D.Draw(sh)
            for i, k in enumerate(chunk):
                p = os.path.join(out, 'splash', k + '.png')
                if not os.path.exists(p):
                    continue
                im = Image.open(p).convert('RGB').resize((cw, ch), Image.LANCZOS)
                x, y = 8 + (i % 3) * (cw + 8), 8 + (i // 3) * (ch + 22)
                sh.paste(im, (x, y))
                d.text((x, y + ch + 3), k[:56], fill=(220, 220, 220))
            pth = os.path.join(out, 'r8_destiny_b_splash%s_%d.png' % (tag, si // per + 1))
            sh.save(pth)
            outs.append(pth)
    elif mode == 'event':
        per = 8
        for si in range(0, len(keys), per):
            chunk = keys[si:si + per]
            sh = Image.new('RGB', (4 * 264 + 8, ((len(chunk) + 3) // 4) * 280 + 8), bg)
            d = _D.Draw(sh)
            for i, k in enumerate(chunk):
                p = os.path.join(out, 'event', k + '.png')
                if not os.path.exists(p):
                    continue
                im = Image.open(p).convert('RGB')
                x, y = 8 + (i % 4) * 264, 8 + (i // 4) * 280
                sh.paste(im, (x, y))
                d.text((x, y + 260), k[:42], fill=(220, 220, 220))
            pth = os.path.join(out, 'r8_destiny_b_event%s_%d.png' % (tag, si // per + 1))
            sh.save(pth)
            outs.append(pth)
    else:
        per, cols = 15, 5
        cw, ch = 200, 284
        for si in range(0, len(keys), per):
            chunk = keys[si:si + per]
            rows = (len(chunk) + cols - 1) // cols
            sh = Image.new('RGB', (cols * cw + 8, rows * ch + 8), bg)
            d = _D.Draw(sh)
            for i, k in enumerate(chunk):
                pb = os.path.join(out, 'big', k + '.png')
                ps = os.path.join(out, 'png', k + '.png')
                if not (os.path.exists(pb) and os.path.exists(ps)):
                    continue
                x, y = 8 + (i % cols) * cw, 8 + (i // cols) * ch
                sh.paste(Image.open(pb).convert('RGB'), (x, y))
                small = Image.open(ps).convert('RGBA')
                sh.paste(small, (x, y + 196), small)
                s46 = small.resize((46, 46), Image.LANCZOS)
                sh.paste(s46, (x + 72, y + 196 + 18), s46)
                s32 = small.resize((32, 32), Image.LANCZOS)
                sh.paste(s32, (x + 126, y + 196 + 32), s32)
                d.text((x, y + 266), k[:32], fill=(220, 220, 220))
            pth = os.path.join(out, 'r8_destiny_b_icon%s_%d.png' % (tag, si // per + 1))
            sh.save(pth)
            outs.append(pth)
    return outs


if __name__ == '__main__':
    import time
    from multiprocessing import Pool
    import sheet as _sheet
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    tag = ''
    for a in sys.argv[1:]:
        if a.startswith('--tag='):
            tag = '_' + a.split('=', 1)[1]
    pool_keys = _ids_for(MODE)
    keys = [k for k in args if k in pool_keys] if args else pool_keys
    t0 = time.time()
    errs = []
    if '--sheets' not in sys.argv and keys:
        with Pool(min(int(os.environ.get('R8_PROCS', '2')), len(keys))) as p:
            res = p.map(_sheet._work, [('icons_r8_destiny_b', k, os.path.join(HERE, 'out')) for k in keys], chunksize=1)
        errs = [(k, e) for k, e in res if e]
        for k, e in errs:
            print('ERROR in', k, '\n', e)
        keys = [k for k, e in res if not e]
    sheet_keys = keys if (args or tag) else pool_keys
    for pth in make_sheets(MODE, sheet_keys, tag):
        print(pth)
    print('mode %s: ok %d, errors %d, %.0f s' % (MODE, len(keys), len(errs), time.time() - t0))
    print('DESTB_DONE')
