"""Horizons icon batch IG: Uranus- and Neptune-system buildings (IG) and space units (UN).

Uranus / Uranian moons -> fin(cv, 'ice'); Neptune / Triton -> fin(cv, 'azure');
World Wonders gold, National Wonders silver; units fin(cv, 'jade').
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X

ICONS = {}
FROST = '#eef8ff'
DARKHULL = '#3a4250'


# ============================================================== local helpers
def rects(rs, soft=0.6):
    im, d = _P._new()
    for (x0, y0, x1, y1) in rs:
        d.rectangle([_P._px(x0), y0 * U, _P._px(x1), y1 * U], fill=255)
    return _P._arr(im, soft)


def lines(ls, w, soft=0.6):
    im, d = _P._new()
    ww = max(1, int(round(w * U)))
    for seg in ls:
        d.line(_P._p(list(seg)), fill=255, width=ww)
    return _P._arr(im, soft)


def thin(cv, m, col, sh=0.2, ol=0.45, ow=0.007):
    cv.shape(m, col, bevel=0.004, shadow=sh, outline=ol, ow=ow)


def deck(cv, top, bottom, horizon=0.6, sky=None, n=5, wob=0.07, hi=0.25, streak=0.0):
    """Gas-giant cloud deck with free colours; sky=(top, bottom) gradient above the horizon."""
    st, sb = sky or (top, bottom)
    cv.fill(vgrad(st, sb, 0.0, horizon + 0.04))
    for i in range(n):
        yb = horizon + i * (1 - horizon) / n
        prof = yb + (noise(cv.rng, 3 + i, 2)[0, :] - 0.5) * wob
        m = blur((YN >= prof[None, :]).astype(np.float32), 0.006)
        cv.over(mix(bottom, top, 0.1 + i * 0.18), m * 0.92)
    nz = noise(cv.rng, 4, 3)
    cv.add(lighten(bottom, 0.5), np.clip((nz - 0.6) * 3, 0, 1) * (YN > horizon) * hi)
    if streak:
        n2 = noise(cv.rng, 9, 2)
        st_ = ndi.gaussian_filter(np.clip((n2 - 0.55) * 3.0, 0, 1), (1.0 * U / 384.0, 18.0 * U / 384.0))
        cv.add('#ffffff', np.clip(st_ * 1.6, 0, 1) * streak * (YN > horizon - 0.02))


def lumpy(cx, cy, r, seed, k=0.16, n=24, sx=1.0):
    """Mask of an irregular small-moon outline."""
    rg = np.random.default_rng(seed)
    ph = rg.random(3) * 6.283
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = r * (1 + k * (0.6 * math.sin(2 * a + ph[0]) + 0.4 * math.sin(3 * a + ph[1]) + 0.3 * math.sin(5 * a + ph[2])))
        pts.append((cx + rr * sx * math.cos(a), cy + rr * math.sin(a)))
    return poly(pts, soft=1.0)


def glint(cv, x, y, r=0.02, col='#ffffff', a=0.9):
    m = union(line([(x - r, y), (x + r, y)], r * 0.14, soft=1.0), line([(x, y - r), (x, y + r)], r * 0.14, soft=1.0))
    cv.glow(ell(x, y, r * 0.3), col, r * 0.6, 0.8)
    cv.add(col, m * a)


def flare(cv, x, y, ang, L, w, col, core='#ffffff', strength=0.9):
    """Engine exhaust from (x, y) pointing along screen angle ang (deg, 0 = +x, 90 = down)."""
    a = math.radians(ang)
    dx, dy = math.cos(a), math.sin(a)
    px, py = -dy, dx
    m = poly([(x + px * w, y + py * w), (x + dx * L, y + dy * L), (x - px * w, y - py * w)], soft=2.0)
    cv.glow(m, col, w * 1.5, strength)
    cv.add(col, blur(m, w * 0.4) * strength)
    cm = poly([(x + px * w * 0.45, y + py * w * 0.45), (x + dx * L * 0.5, y + dy * L * 0.5), (x - px * w * 0.45, y - py * w * 0.45)], soft=2.0)
    cv.add(core, blur(cm, w * 0.3))


def field(cv, m, col='#b48cff', core='#f4ecff', a=0.85):
    """Glowing line work (field lines, beams, orbits)."""
    cv.glow(m, col, 0.014, 0.9)
    cv.add(core, m * a)


def orbit_pts(cx, cy, rx, ry, tilt, t):
    a, tl = math.radians(t), math.radians(tilt)
    x, y = rx * math.cos(a), ry * math.sin(a)
    return cx + x * math.cos(tl) + y * math.sin(tl), cy - x * math.sin(tl) + y * math.cos(tl)


def mini_dish(cv, x, y, s, ang=-30, col='#eef2f6'):
    """Small dish antenna on a short stalk: a tilted, slightly face-on dish with feed."""
    a = math.radians(ang)
    thin(cv, line([(x, y), (x + s * 0.6 * math.sin(a), y + s * 0.6 * math.cos(a))], max(0.008, s * 0.16)), K.STEEL)
    d = rot(ell(x, y, s, s * 0.5), ang, x, y)
    cv.shape(d, col, bevel=s * 0.2, depth=1.2, gloss=0.5, shadow=0.25)
    cv.mul(rot(ell(x, y - s * 0.06, s * 0.78, s * 0.3, soft=2.0), ang, x, y), 0.25)
    fx, fy = x - s * 0.7 * math.sin(a), y - s * 0.7 * math.cos(a)
    thin(cv, line([(x, y), (fx, fy)], max(0.005, s * 0.08)), '#9aa4b0', sh=0, ol=0.3)
    cv.shape(ell(fx, fy, max(0.008, s * 0.14)), '#ffcf5a', bevel=0.004, gloss=0.8, shadow=0, outline=0.4, ow=0.005)


# ============================================================== URANUS
def hz_uranian_methanotroph_vats():
    cv = Canvas(3101)
    deck(cv, '#6cc9d2', '#d8f8f4', horizon=0.72, sky=('#2c8ea3', '#bdeef0'))
    cab = lines([((0.20, 0.30), (0.22, 0.43)), ((0.80, 0.30), (0.78, 0.43)), ((0.40, 0.36), (0.40, 0.43)), ((0.60, 0.36), (0.60, 0.43))], 0.008)
    thin(cv, cab, K.STEEL)
    cv.shape(ell(0.5, 0.25, 0.40, 0.13), '#f6f7f2', bevel=0.07, depth=1.5, gloss=0.5)
    cv.flat(band(0.245, 0.262) * ell(0.5, 0.25, 0.40, 0.13), '#c8d4d8', 0.6)
    cv.shape(rect(0.13, 0.42, 0.87, 0.455), K.SLATE, bevel=0.01, gloss=0.4)
    for i, x in enumerate((0.215, 0.405, 0.595, 0.785)):
        m = rrect(x - 0.075, 0.47, x + 0.075, 0.78 - 0.02 * (i % 2), 0.05)
        cv.glow(m, '#7dff6a', 0.05, 0.5)
        cv.shape(m, hgrad('#c8ff9a', '#2a8a3a', x - 0.075, x + 0.075), bevel=0.05, depth=1.4, gloss=0.7)
        for yy in (0.53, 0.67):
            cv.shape(rect(x - 0.08, yy, x + 0.08, yy + 0.016), K.STEEL, bevel=0.005, shadow=0, outline=0.35, ow=0.005)
        for j in range(3):
            cv.add('#f0ffd0', ell(x - 0.025 + j * 0.022, 0.6 - j * 0.04 + 0.03 * (i % 2), 0.011, soft=1.0) * 0.8)
        cv.shape(rect(x - 0.012, 0.455, x + 0.012, 0.475), K.STEEL, bevel=0.004, shadow=0)
    return fin(cv, 'ice')


ICONS['hz_uranian_methanotroph_vats'] = hz_uranian_methanotroph_vats


def hz_reconnection_observatory():
    cv = Canvas(3102)
    K.space(cv, '#0a1430', neb='#3a2470')
    K.planet(cv, 0.27, 0.70, 0.22, 'uranus')
    fl = Z()
    for s in (0.2, 0.3, 0.42):
        fl = union(fl, rot(ring(0.27 + s * 0.95, 0.70 - s * 0.55, s, s * 0.42, 0.007), 30, 0.27 + s * 0.95, 0.70 - s * 0.55))
    for s in (0.38, 0.50, 0.62):
        fl = union(fl, arc(1.12, 0.02, s, s * 0.8, 95, 185, 0.007))
    field(cv, fl * (1 - ell(0.27, 0.70, 0.22)))
    cv.glow(ell(0.66, 0.38, 0.05), '#d8b8ff', 0.06, 0.8)
    sx, sy = 0.70, 0.36
    cv.shape(rect(sx - 0.17, sy - 0.012, sx + 0.17, sy + 0.012), K.SLATE, bevel=0.005, shadow=0.2)
    for d in (-1, 1):
        cv.shape(rect(sx + d * 0.17 - 0.035, sy - 0.05, sx + d * 0.17 + 0.035, sy + 0.05), '#2a4fb3', bevel=0.008, gloss=0.6)
    cv.shape(rrect(sx - 0.06, sy - 0.05, sx + 0.06, sy + 0.05, 0.02), K.HULL, bevel=0.02, gloss=0.6)
    mini_dish(cv, sx - 0.04, sy - 0.09, 0.05, ang=25)
    mini_dish(cv, sx + 0.06, sy + 0.1, 0.045, ang=-160)
    return fin(cv, 'ice')


ICONS['hz_reconnection_observatory'] = hz_reconnection_observatory


def hz_tropopause_superconductor_loop():
    cv = Canvas(3103)
    deck(cv, '#7ccbd8', '#eefcff', horizon=0.62, sky=('#1d6f8a', '#a8e4ec'), streak=0.25)
    cx, cy, rx, ry, tl = 0.5, 0.44, 0.34, 0.15, 6
    cab = rot(ring(cx, cy, rx, ry, 0.024), tl, cx, cy)
    cv.mul(blur(shift(cab, 0.01, 0.03), 0.015), 0.25)
    cv.glow(cab, '#1a7cff', 0.05, 1.0)
    cv.over('#3aa0ff', cab)
    cv.add('#e8f8ff', rot(ring(cx, cy, rx, ry, 0.008), tl, cx, cy) * 0.95)
    for t in (200, 330, 85):
        bx, by = orbit_pts(cx, cy, rx, ry, tl, t)
        thin(cv, line([(bx, by), (bx, by - 0.11)], 0.008), K.STEEL)
        cv.shape(ell(bx, by - 0.17, 0.08, 0.075), '#fbfbf6', bevel=0.05, depth=1.5, gloss=0.5)
        cv.shape(rect(bx - 0.025, by - 0.105, bx + 0.025, by - 0.08), K.SLATE, bevel=0.005, shadow=0)
    for t in range(0, 360, 26):
        gx, gy = orbit_pts(cx, cy, rx, ry, tl, t + 9)
        glint(cv, gx, gy, 0.016 + 0.01 * ((t // 26) % 2), '#f0fbff')
    return fin(cv, 'ice')


ICONS['hz_tropopause_superconductor_loop'] = hz_tropopause_superconductor_loop


def hz_ring_shepherd_station():
    cv = Canvas(3104)
    K.space(cv, '#061024', neb='#1a3a5a', nstars=60)
    K.planet(cv, 0.74, 0.30, 0.36, 'uranus', ring=False)
    cx, cy, rx, ry, tl = 0.62, 0.36, 1.1, 0.30, 14
    rb = rot(sub(ell(cx, cy, rx, ry), ell(cx, cy, rx - 0.05, ry - 0.035)), tl, cx, cy) * band(cy - 0.05, 2)
    cv.over('#1c1a22', rb * 0.95)
    edge = rot(union(ring(cx, cy, rx, ry, 0.004), ring(cx, cy, rx - 0.05, ry - 0.035, 0.004)), tl, cx, cy) * band(cy - 0.05, 2)
    cv.add('#9fb6c8', edge * 0.6)
    for t in range(40, 160, 7):
        bx, by = orbit_pts(cx, cy, rx - 0.025, ry - 0.017, tl, t + cv.rng.random() * 3)
        r = 0.006 + 0.012 * cv.rng.random()
        cv.shape(lumpy(bx, by, r, t), '#6a6670', bevel=r * 0.6, shadow=0, outline=0.4, ow=0.004)
    sx, sy = 0.36, 0.52
    flare(cv, sx + 0.10, sy - 0.02, -20, 0.36, 0.035, '#ffd28a')
    st = rot(union(rect(sx - 0.1, sy - 0.06, sx + 0.1, sy + 0.06), rect(sx - 0.15, sy - 0.03, sx - 0.1, sy + 0.03)), 8, sx, sy)
    cv.shape(st, '#8e959e', bevel=0.02, gloss=0.4)
    cv.shape(rot(rect(sx - 0.06, sy - 0.035, sx + 0.04, sy + 0.035), 8, sx, sy), '#b8c0c8', bevel=0.012, shadow=0, gloss=0.5)
    cv.shape(rot(rect(sx - 0.03, sy + 0.06, sx + 0.03, sy + 0.2), 8, sx, sy), '#2a4fb3', bevel=0.008, gloss=0.6)
    cv.glow(ell(sx + 0.1, sy - 0.02, 0.02), '#fff4d0', 0.03, 1.0)
    return fin(cv, 'ice')


ICONS['hz_ring_shepherd_station'] = hz_ring_shepherd_station


def hz_uranian_deuterium_tower():
    cv = Canvas(3105)
    deck(cv, '#1f8094', '#86dde4', horizon=0.66, sky=('#0f4f66', '#5fc0cc'))
    x0, x1 = 0.36, 0.50
    col = hgrad('#f4f8fb', '#6f7c88', x0, x1)
    cv.shape(rrect(x0, 0.22, x1, 0.88, 0.03), col, bevel=0.03, depth=1.3, gloss=0.6)
    pipes = Z()
    for k in range(6):
        y = 0.30 + k * 0.095
        pipes = union(pipes, line([(x0 - 0.01, y + 0.04), (x1 + 0.01, y - 0.02)], 0.012))
    pipes = union(pipes, rect(x0 - 0.035, 0.26, x0 - 0.018, 0.86))
    cv.shape(pipes, FROST, bevel=0.005, shadow=0.25, outline=0.4, ow=0.005, gloss=0.6)
    for y in (0.40, 0.62, 0.84):
        cv.shape(rect(x0 - 0.02, y, x1 + 0.02, y + 0.022), K.SLATE, bevel=0.006, shadow=0.2)
    thin(cv, line([(x1, 0.58), (0.66, 0.58)], 0.016), K.STEEL)
    tx, ty = 0.75, 0.6
    cv.shape(union(rrect(tx - 0.12, ty - 0.05, tx + 0.13, ty + 0.05, 0.05), ell(tx + 0.02, ty - 0.06, 0.05, 0.04)), '#e2a03a', bevel=0.03, gloss=0.5)
    cv.shape(ell(tx + 0.02, ty - 0.06, 0.045, 0.035) * band(0, ty - 0.05), '#f2f2ee', bevel=0.02, shadow=0, gloss=0.6)
    flare(cv, tx + 0.13, ty, 0, 0.08, 0.02, '#9fe8ff')
    cv.shape(ell(0.43, 0.15, 0.42, 0.12), '#f8f8f4', bevel=0.07, depth=1.5, gloss=0.5)
    cv.flat(band(0.15, 0.165) * ell(0.43, 0.15, 0.42, 0.12), '#c4d0d6', 0.6)
    cv.shape(rect(0.34, 0.235, 0.52, 0.27), K.SLATE, bevel=0.01, shadow=0.2)
    return fin(cv, 'ice')


ICONS['hz_uranian_deuterium_tower'] = hz_uranian_deuterium_tower


def moonscape(cv, sky_top, sky_bot, ground, horizon, nstars=60, rough=0.3):
    cv.fill(vgrad(sky_top, sky_bot, 0.0, horizon))
    K.stars(cv, nstars, region=lambda x, y: y < horizon)
    K.land(cv, ground, horizon, haze_col=None, rough=rough)


def hz_oberon_crater_depot():
    cv = Canvas(3106)
    moonscape(cv, '#010208', '#0a0e1c', '#9a9ca2', 0.40)
    K.planet(cv, 0.80, 0.17, 0.075, 'uranus')
    K.hills(cv, 0.40, '#a8aab0', 0.035, seed_scale=5)
    fl = band(0.47, 1.1, soft=3.0)
    cv.over(vgrad('#6c6e74', '#3e4046', 0.47, 1.0), fl)
    cv.add('#ffffff', band(0.465, 0.48, soft=3.0) * 0.15)
    rx, ry = 0.17, 0.47
    cv.shape(poly([(rx - 0.1, ry + 0.36), (rx - 0.075, ry + 0.12), (rx + 0.075, ry + 0.12), (rx + 0.1, ry + 0.36)]), K.SLATE, bevel=0.01)
    cv.shape(union(rrect(rx - 0.065, ry - 0.06, rx + 0.065, ry + 0.24, 0.03), ell(rx, ry - 0.06, 0.065, 0.11) * band(0, ry - 0.05)), K.HULL, bevel=0.03, gloss=0.6)
    cv.flat(band(ry + 0.04, ry + 0.07) * rect(rx - 0.07, 0, rx + 0.07, 1), '#e0a030', 0.9)
    cols = ['#d0503a', '#e0a030', '#3a7ac0', '#4aa860', '#e8e6de']
    k = 0
    for (y, h, x0, x1, n) in ((0.56, 0.07, 0.33, 0.88, 5), (0.69, 0.10, 0.30, 0.92, 4), (0.84, 0.13, 0.27, 0.96, 3)):
        w = (x1 - x0) / n
        for i in range(n):
            xa = x0 + i * w + 0.006
            cv.shape(rect(xa, y - h, xa + w - 0.012, y), cols[k % 5], bevel=0.012, gloss=0.3, shadow=0.4)
            cv.mul(rects([(xa + w * (0.2 + 0.2 * j), y - h + 0.01, xa + w * (0.2 + 0.2 * j) + 0.005, y - 0.01) for j in range(3)]), 0.3)
            k += 2
    return fin(cv, 'ice')


ICONS['hz_oberon_crater_depot'] = hz_oberon_crater_depot


def hz_umbriel_carbon_works():
    cv = Canvas(3107)
    moonscape(cv, '#010206', '#080a14', '#36332f', 0.46, rough=0.4)
    fr = ring(0.74, 0.47, 0.17, 0.035, 0.016)
    cv.glow(fr, '#ffffff', 0.02, 0.5)
    cv.over('#f4f8ff', fr)
    cv.mul(ell(0.74, 0.47, 0.15, 0.025), 0.35)
    for (x, h) in ((0.16, 0.42), (0.27, 0.50), (0.38, 0.36)):
        cv.shape(poly([(x - 0.035, 0.66), (x - 0.025, 0.66 - h), (x + 0.025, 0.66 - h), (x + 0.035, 0.66)]), '#45403c', bevel=0.012)
        cv.shape(rect(x - 0.032, 0.66 - h - 0.012, x + 0.032, 0.66 - h + 0.01), '#26221f', bevel=0.005, shadow=0)
        cv.glow(ell(x, 0.66 - h - 0.005, 0.022, 0.008), '#ff7a2a', 0.02, 0.7)
    cv.shape(rect(0.08, 0.55, 0.60, 0.74), '#3a3632', bevel=0.014)
    cv.shape(poly([(0.40, 0.55), (0.40, 0.47), (0.60, 0.55)]), '#2c2926', bevel=0.01, shadow=0.15)
    for x in (0.14, 0.27, 0.40, 0.53):
        mo = union(rect(x - 0.035, 0.63, x + 0.035, 0.72), ell(x, 0.63, 0.035))
        cv.glow(mo, '#ff8a2a', 0.04, 0.9)
        cv.shape(mo, vgrad('#ffe08a', '#e0501c', 0.6, 0.72), bevel=0.01, depth=-0.8, shadow=0, gloss=0.2)
    sx, sy = 0.64, 0.86
    cv.shape(rrect(sx - 0.02, sy - 0.02, sx + 0.24, sy + 0.05, 0.02), '#2a2622', bevel=0.012)
    cv.shape(rect(sx + 0.02, sy - 0.12, sx + 0.2, sy - 0.02), '#e0a030', bevel=0.016, gloss=0.4)
    cv.shape(rect(sx + 0.13, sy - 0.17, sx + 0.19, sy - 0.11), '#9fd8f0', bevel=0.01, gloss=0.7)
    cv.shape(poly([(sx - 0.1, sy - 0.08), (sx - 0.03, sy - 0.06), (sx - 0.03, sy + 0.06), (sx - 0.12, sy + 0.06)]), K.STEEL, bevel=0.014, gloss=0.6)
    thin(cv, line([(sx - 0.04, sy - 0.02), (sx + 0.03, sy - 0.06)], 0.014), '#7a7068')
    cv.over('#151310', ell(sx - 0.16, sy + 0.06, 0.07, 0.025, soft=3.0) * 0.7)
    return fin(cv, 'ice')


ICONS['hz_umbriel_carbon_works'] = hz_umbriel_carbon_works


def hz_messina_chasmata_redoubt():
    cv = Canvas(3108)
    cv.fill(vgrad('#010208', '#0c1430', 0.0, 0.42))
    K.stars(cv, 70, region=lambda x, y: y < 0.42)
    K.planet(cv, 0.52, 0.15, 0.085, 'uranus')
    vx, vy = 0.5, 0.40
    cv.over(vgrad('#3a4c64', '#7a92aa', vy, 1.0), poly([(vx - 0.02, vy), (vx + 0.02, vy), (1.3, 1.1), (-0.3, 1.1)]))
    rg = np.random.default_rng(8)
    for _ in range(14):
        t = rg.random() ** 0.7
        x, y = vx + (rg.random() - 0.5) * 0.5 * t, vy + 0.04 + 0.55 * t
        cv.shape(ell(x, y, 0.012 + 0.03 * t, 0.007 + 0.016 * t), '#4a5a6e', bevel=0.008, shadow=0.3, outline=0.3, ow=0.005)
    n = noise(cv.rng, 3, 2)
    streak = ndi.gaussian_filter(n, (18 * U / 384.0, 1.0 * U / 384.0))

    def jag(p0, p1, k=14, amp=0.035):
        pts = []
        for i in range(k + 1):
            t = i / k
            j = (rg.random() - 0.5) * amp * (1 - t) if 0 < i < k else 0
            pts.append((p0[0] + (p1[0] - p0[0]) * t + j, p0[1] + (p1[1] - p0[1]) * t + j * 0.5))
        return pts
    left = poly([(XMIN - 0.1, -0.05)] + jag((0.12, -0.05), (vx - 0.025, vy)) + [(vx - 0.025, vy + 0.03), (XMIN - 0.1, 1.15)])
    right = poly([(XMAX + 0.1, -0.05)] + jag((0.88, -0.05), (vx + 0.025, vy)) + [(vx + 0.025, vy + 0.03), (XMAX + 0.1, 1.15)])
    cv.shape(left, np.clip(C('#e4f2fa') * (0.78 + 0.36 * streak[..., None]), 0, 1), bevel=0.02, shadow=0, outline=0.3, grad=0.1)
    cv.shape(right, np.clip(C('#6a88a8') * (0.78 + 0.36 * streak[..., None]), 0, 1), bevel=0.02, shadow=0, outline=0.3, grad=0.1)
    for (x0, x1, t0, b0, t1, b1) in ((0.06, 0.20, 0.32, 0.86, 0.36, 0.74), (0.27, 0.34, 0.39, 0.62, 0.40, 0.56)):
        dm = poly([(x0, t0), (x1, t1), (x1, b1), (x0, b0)])
        cv.shape(dm, '#5a6470', bevel=0.012, depth=-1.0, shadow=0, outline=0.6)
        cv.over('#3a424c', shift(dm, 0.01, 0) * dm * 0.6)
        cv.add('#ffd88a', line([(x0 + 0.01, (t0 + b0) / 2 - 0.0), (x1 - 0.005, (t1 + b1) / 2)], 0.008, soft=1.0) * 0.8)
    for (x, y, s) in ((0.13, 0.20, 0.05), (0.31, 0.30, 0.03), (0.80, 0.24, 0.045)):
        cv.shape(rect(x - s, y - s * 0.3, x + s, y + s * 0.3), '#1a1e26', bevel=0.004, shadow=0, outline=0.5)
        thin(cv, line([(x, y), (x + (0.5 - x) * 0.5, y + 0.03)], s * 0.25), '#4a525e', sh=0)
    cv.glow(ell(0.13, 0.62, 0.06, 0.1), '#ffc870', 0.05, 0.25)
    return fin(cv, 'ice')


ICONS['hz_messina_chasmata_redoubt'] = hz_messina_chasmata_redoubt


def hz_ariel_chasma_canopy():
    cv = Canvas(3109)
    cv.fill(vgrad('#010208', '#101a34', 0.0, 0.44))
    K.stars(cv, 60, region=lambda x, y: y < 0.44)
    K.planet(cv, 0.72, 0.42, 0.16, 'uranus')
    K.land(cv, '#b4b6ba', 0.42, haze_col=None, rough=0.3)
    y0, y1, y2 = 0.56, 0.64, 0.84
    cv.over(vgrad('#6a7078', '#8a9098', y0, y1), band(y0, y1))
    cv.over('#2a5a2a', band(y1, y2))
    for i in range(8):
        cv.over(['#4aa848', '#8ac84a', '#3a8a40'][i % 3], poly([(XMIN + i * 0.21, y1 + 0.03), (XMIN + i * 0.21 + 0.17, y1 + 0.03), (XMIN + i * 0.21 + 0.2, y2 - 0.01), (XMIN + i * 0.21 + 0.02, y2 - 0.01)]) * 0.9)
    for x in (0.12, 0.30, 0.50, 0.70, 0.88):
        K.tree(cv, x, y1 + 0.06, 0.11, leaf='#5ac850')
    cv.add('#c8ffb0', band(y1, y2) * 0.12)
    cv.over(vgrad('#c4c6ca', '#7c7e84', y2, 1.0), band(y2, 1.1))
    roof = ell(0.5, y2, 2.0, 0.28) * band(y0 - 0.05, y2)
    roof = inter(roof, band(y2 - 0.30, y2))
    cv.add('#9fe8ff', roof * 0.18)
    ribs = Z()
    for k in range(-6, 8):
        ribs = union(ribs, line([(0.5 + k * 0.16, y2), (0.5 + k * 0.13, y0 - 0.04)], 0.007))
    ribs = union(ribs, arc(0.5, y2 + 0.005, 2.0, 0.29, 180, 360, 0.009))
    cv.over('#e8f6ff', ribs * band(y0 - 0.06, y2) * 0.8)
    cv.add('#ffffff', line([(XMIN, y0 - 0.02), (XMAX, y0 - 0.02)], 0.01, soft=2.0) * 0.5)
    cv.shape(band(y2 - 0.005, y2 + 0.02), '#c8ccd2', bevel=0.008, shadow=0.3)
    return fin(cv, 'ice')


ICONS['hz_ariel_chasma_canopy'] = hz_ariel_chasma_canopy


def hz_miranda_corona_institute():
    cv = Canvas(3110)
    hz = 0.52
    moonscape(cv, '#010208', '#0c1226', '#a6a9ae', hz)
    cliff = poly([(0.46, hz + 0.01), (0.50, 0.30), (0.54, 0.28), (0.58, 0.12), (0.63, 0.10), (0.66, 0.13), (0.72, 0.08), (0.80, 0.11),
                  (0.86, 0.07), (0.94, 0.10), (XMAX + 0.1, 0.09), (XMAX + 0.1, hz + 0.01)])
    st = ndi.gaussian_filter(noise(cv.rng, 12, 2), (14 * U / 384.0, 0.8 * U / 384.0))
    cv.shape(cliff, np.clip(hgrad('#f2f8fc', '#7890a8', 0.5, 1.05) * (0.7 + 0.55 * st[..., None]), 0, 1), bevel=0.02, shadow=0, outline=0.4)
    cv.mul(cliff * rects([(0.4, y, 1.4, y + 0.008) for y in (0.2, 0.31, 0.43)]), 0.25)
    cv.mul(cliff * np.clip((YN - 0.36) / 0.18, 0, 1), 0.3)
    ax, ay = 0.66, 1.02
    c = np.abs(XN - ax) * 0.55 + (ay - YN)
    per = 0.025 + (YN - hz) * 0.12
    s = np.sin(c / per * math.pi)
    reg = np.clip((YN - hz - 0.03) / 0.04, 0, 1) * (c < 0.42) * (c > 0.0)
    reg = blur(reg.astype(np.float32), 0.004)
    cv.mul(np.clip(s * 3, 0, 1) * reg, 0.5)
    cv.add('#ffffff', np.clip(-s * 3, 0, 1) * reg * 0.35)
    bx, by = 0.28, 0.70
    cv.shape(rect(bx - 0.2, by - 0.06, bx + 0.2, by + 0.04), '#c8d0d8', bevel=0.014)
    for i in range(6):
        xw = bx - 0.17 + i * 0.06
        cv.shape(rect(xw, by - 0.03, xw + 0.035, by + 0.0), '#ffe2a0', bevel=0.004, shadow=0, gloss=0.5, outline=0.4, ow=0.005)
    K.dome(cv, bx, by - 0.06, 0.15, 0.15, '#eef2f6', finial=None, ribs=5)
    cv.shape(rect(bx - 0.006, by - 0.30, bx + 0.006, by - 0.2), K.STEEL, bevel=0.004, shadow=0)
    cv.glow(ell(bx, by - 0.30, 0.012), '#ff5a4a', 0.02, 0.9)
    mini_dish(cv, bx + 0.16, by - 0.11, 0.04, ang=-30)
    return fin(cv, 'ice')


ICONS['hz_miranda_corona_institute'] = hz_miranda_corona_institute


def hz_winter_soletta():
    cv = Canvas(3111)
    K.space(cv, '#060a1c', neb='#20305a')
    if WIDE:
        K.planet(cv, -0.12, 0.2, 0.04, 'ice')
    cx, cy, r = 0.70, 0.56, 0.32
    K.planet(cv, cx, cy, r, 'uranus', light=(0.85, -0.2))
    cv.mul(ell(cx, cy, r) * np.clip((cx + 0.25 * r - XN) / (0.5 * r), 0, 1), 0.72)
    px, py = cx - 0.17, cy + 0.07
    mirrors = [(0.13, 0.44, 0.05, 20), (0.29, 0.34, 0.04, 35), (0.10, 0.63, 0.055, 10), (0.25, 0.54, 0.045, 28),
               (0.15, 0.82, 0.04, 15), (0.31, 0.74, 0.035, 40), (0.38, 0.44, 0.028, 22)]
    if WIDE:
        mirrors += [(-0.08, 0.5, 0.045, 12), (-0.02, 0.76, 0.035, 30), (0.0, 0.32, 0.03, 18)]
    for (x, y, s, a) in mirrors:
        cv.add('#ffe6a0', blur(poly([(x, y - s * 0.6), (px, py), (x, y + s * 0.6)]), 0.008) * 0.35)
    cv.glow(ell(px, py, 0.08, 0.06), '#ffb860', 0.06, 0.9)
    cv.add('#ffe0a0', ell(px, py, 0.06, 0.045, soft=8.0) * 0.8)
    for (x, y, s, a) in mirrors:
        sq = rot(rect(x - s, y - s, x + s, y + s), a, x, y)
        cv.shape(sq, agrad('#ffffff', '#c8d4e0', 55), bevel=0.006, gloss=1.0, shadow=0.2, outline=0.5, ow=0.006)
        cv.add('#ffe6a0', sq * 0.35)
        cv.over('#8a96a8', rot(union(rect(x - 0.002, y - s, x + 0.002, y + s), rect(x - s, y - 0.002, x + s, y + 0.002)), a, x, y) * 0.5)
        glint(cv, x - s * 0.5, y - s * 0.5, s * 0.7, '#fffbe8')
    return fin(cv, 'silver', 'silver')


ICONS['hz_winter_soletta'] = hz_winter_soletta


def hz_globe_of_miranda():
    cv = Canvas(3112)
    cv.fill(vgrad('#010208', '#0e1630', 0.0, 0.5))
    K.stars(cv, 70, region=lambda x, y: y < 0.5)
    K.planet(cv, 0.73, 0.19, 0.13, 'uranus')
    prof = 0.38 + (noise(cv.rng, 4, 2)[0, :] - 0.5) * 0.06
    cliff = blur((YN >= prof[None, :]).astype(np.float32), 0.003)
    st = ndi.gaussian_filter(noise(cv.rng, 14, 2), (16 * U / 384.0, 0.8 * U / 384.0))
    cv.over(np.clip(vgrad('#f2f8fc', '#8ea8be', 0.36, 1.0) * (0.86 + 0.28 * st[..., None]), 0, 1), cliff)
    cv.add('#ffffff', (cliff - blur(shift(cliff, 0, 0.012), 0.004)).clip(0, 1) * 0.5)
    bx, by = 0.5, 0.95
    cv.shape(ell(bx, by, 0.43, 0.50) * band(0, by), '#6f8aa2', bevel=0.02, depth=-1.0, shadow=0, outline=0.6)
    for i, rr in enumerate((0.40, 0.335, 0.27, 0.205)):
        t = sub(ell(bx, by, rr, rr * 1.15), ell(bx, by, rr - 0.05, (rr - 0.05) * 1.15)) * band(0, by)
        cv.shape(t, '#dce8f2' if i % 2 == 0 else '#b8cce0', bevel=0.012, shadow=0.35, outline=0.35, ow=0.005)
        for a in range(200, 345, 12):
            lx = bx + (rr - 0.025) * math.cos(math.radians(a + 6 * (i % 2)))
            ly = by + (rr - 0.025) * 1.15 * math.sin(math.radians(a + 6 * (i % 2)))
            cv.add('#ffd890', ell(lx, ly, 0.006, soft=1.0) * 0.9)
    cv.over('#2a1e2a', ell(bx, by, 0.155, 0.178) * band(0, by))
    cv.glow(ell(bx, by - 0.07, 0.14, 0.09), '#ffb850', 0.08, 1.0)
    cv.add('#ffd890', ell(bx, by - 0.06, 0.11, 0.08, soft=10.0) * 0.8)
    cv.shape(arc(bx, by - 0.04, 0.12, 0.13, 180, 360, 0.022), '#f4e8d0', bevel=0.01, gloss=0.6, shadow=0.3)
    cv.shape(rect(bx - 0.17, by - 0.06, bx + 0.17, by + 0.01), vgrad('#ffe6a8', '#b07a3c', by - 0.06, by), bevel=0.012, gloss=0.5)
    for k in (-0.07, 0.0, 0.07):
        cv.shape(K.figure(bx + k, by - 0.06, 0.07), '#3a2418', bevel=0, shadow=0, outline=0)
    cv.add('#fff4d0', blur(poly([(bx - 0.02, 0.3), (bx + 0.02, 0.3), (bx + 0.1, by - 0.05), (bx - 0.1, by - 0.05)]), 0.02) * 0.18)
    return fin(cv, 'gold', 'gold')


ICONS['hz_globe_of_miranda'] = hz_globe_of_miranda


# ============================================================== NEPTUNE
NEP_SKY = ('#040a3a', '#2446c0')


def glider(cx, cy, s, ang=0):
    m = union(line([(cx - s, cy - s * 0.18), (cx - s * 0.45, cy - s * 0.02), (cx, cy + s * 0.06), (cx + s * 0.45, cy - s * 0.02), (cx + s, cy - s * 0.18)], s * 0.1, soft=1.0),
              poly([(cx - s * 0.5, cy - s * 0.06), (cx, cy - s * 0.02), (cx + s * 0.5, cy - s * 0.06), (cx, cy + s * 0.16)]))
    m = union(m, ell(cx, cy + s * 0.08, s * 0.07, s * 0.2), poly([(cx - s * 0.12, cy + s * 0.3), (cx, cy + s * 0.22), (cx + s * 0.12, cy + s * 0.3)]))
    return rot(m, ang, cx, cy)


def hz_shearwater_glider_roost():
    cv = Canvas(3113)
    deck(cv, '#1a36a0', '#5a82ee', horizon=0.64, sky=NEP_SKY, streak=0.4)
    mx = 0.5
    thin(cv, rect(mx - 0.012, 0.12, mx + 0.012, 0.86), '#d8dee6')
    cv.shape(ell(mx, 0.70, 0.11, 0.07), '#e8ecf2', bevel=0.04, depth=1.5, gloss=0.5)
    cv.shape(rect(mx - 0.09, 0.60, mx + 0.09, 0.64), K.SLATE, bevel=0.008)
    for (y, w) in ((0.24, 0.12), (0.40, 0.18)):
        thin(cv, line([(mx - w, y + 0.02), (mx, y), (mx + w, y + 0.02)], 0.012), '#c8d0da')
        for sx in (-1, 1):
            cv.glow(ell(mx + sx * w, y + 0.02, 0.012), '#9fe8ff', 0.02, 0.9)
    cv.glow(ell(mx, 0.12, 0.014), '#ff5a4a', 0.025, 0.9)
    for (x, y, s, a) in ((0.23, 0.30, 0.16, 18), (0.77, 0.21, 0.13, -14), (0.76, 0.52, 0.18, -22), (0.21, 0.60, 0.12, 10)):
        cv.shape(glider(x, y, s, a), '#fbfcff', bevel=0.006, gloss=0.6, shadow=0.35, outline=0.45, ow=0.006)
    return fin(cv, 'azure')


ICONS['hz_shearwater_glider_roost'] = hz_shearwater_glider_roost


def hz_neptunian_diamond_works():
    cv = Canvas(3114)
    deck(cv, '#122a88', '#3e64d8', horizon=0.70, sky=('#03062a', '#1c34a0'), streak=0.2)
    for x in (0.28, 0.72):
        cv.shape(ell(x, 0.80, 0.12, 0.08), '#c8d0dc', bevel=0.04, depth=1.4, gloss=0.5)
    cv.shape(poly([(0.06, 0.58), (0.94, 0.58), (0.86, 0.74), (0.14, 0.74)]), '#5a6474', bevel=0.016)
    for i in range(8):
        cv.shape(rect(0.17 + i * 0.085, 0.64, 0.2 + i * 0.085 + 0.02, 0.68), '#ffe2a0', bevel=0.004, shadow=0, outline=0.4, ow=0.005)
    ch = ell(0.32, 0.40, 0.20, 0.20) * band(0, 0.585)
    cv.shape(ch, '#7a8496', bevel=0.04, depth=1.4, gloss=0.5)
    pm = ell(0.32, 0.42, 0.12, 0.12)
    cv.shape(pm, '#1a0a30', bevel=0.01, depth=-1.0, shadow=0, outline=0.6)
    cv.glow(pm, '#c04aff', 0.06, 1.0)
    cv.add('#e8b0ff', ell(0.32, 0.42, 0.08, soft=10.0))
    cv.add('#ffffff', ell(0.32, 0.42, 0.03, soft=4.0))
    cv.shape(ring(0.32, 0.42, 0.125, 0.125, 0.02), K.STEEL, bevel=0.008, gloss=0.6, shadow=0)
    for i in range(5):
        y = 0.56 - i * 0.05
        o = ((i * 37) % 3 - 1) * 0.015
        m = poly([(0.59 + o, y), (0.64 + o, y - 0.042), (0.87 + o, y - 0.042), (0.92 + o, y)])
        cv.shape(m, agrad('#f4ffff', '#7fb8e8', 40), bevel=0.012, gloss=1.0, shadow=0.3, outline=0.45, ow=0.006)
    for (x, y) in ((0.70, 0.30), (0.86, 0.40), (0.62, 0.48), (0.80, 0.52)):
        glint(cv, x, y, 0.03)
    return fin(cv, 'azure')


ICONS['hz_neptunian_diamond_works'] = hz_neptunian_diamond_works


def truss(x0, y0, x1, y1, n=6, w=0.006):
    """Mask of a flat lattice girder between two corners (axis-aligned box with X bracing)."""
    segs = [((x0, y0), (x1, y0)), ((x0, y1), (x1, y1))]
    horiz = (x1 - x0) >= (y1 - y0)
    for i in range(n + 1):
        t0 = i / n
        if horiz:
            x = x0 + (x1 - x0) * t0
            segs.append(((x, y0), (x, y1)))
            if i < n:
                segs.append(((x, y0), (x + (x1 - x0) / n, y1)))
        else:
            y = y0 + (y1 - y0) * t0
            segs.append(((x0, y), (x1, y)))
            if i < n:
                segs.append(((x0, y), (x1, y + (y1 - y0) / n)))
    if not horiz:
        segs[:2] = [((x0, y0), (x0, y1)), ((x1, y0), (x1, y1))]
    return lines(segs, w)


def hz_kuiper_chandlery():
    cv = Canvas(3115)
    K.space(cv, '#04082a', neb='#1a2a6a')
    K.planet(cv, 0.06, 0.70, 0.30, 'neptune')
    for i in range(int(14 * (XMAX - XMIN))):
        x, y = 0.55 + (XMAX - 0.5) * cv.rng.random(), 0.05 + 0.9 * cv.rng.random()
        r = 0.004 + 0.01 * cv.rng.random() ** 2
        cv.shape(lumpy(x, y, r, i), '#c8dcea', bevel=r * 0.5, shadow=0, outline=0.3, ow=0.004)
    thin(cv, truss(0.24, 0.30, 0.92, 0.36, 9), '#c8ced6')
    thin(cv, truss(0.52, 0.36, 0.58, 0.60, 4), '#c8ced6')
    for x in (0.34, 0.46, 0.70, 0.82):
        cv.shape(ell(x, 0.24, 0.05), hgrad('#ffffff', '#9aa8b8', x - 0.05, x + 0.05), bevel=0.03, depth=1.5, gloss=0.6)
        cv.flat(band(0.235, 0.25) * ell(x, 0.24, 0.05), '#e0a030', 0.85)
    for (x, c) in ((0.66, '#d0503a'), (0.74, '#3a7ac0'), (0.82, '#e0a030'), (0.70, '#4aa860')):
        y = 0.40 if x != 0.70 else 0.46
        cv.shape(rect(x - 0.035, y - 0.03, x + 0.035, y + 0.03), c, bevel=0.01, gloss=0.3)
    sy = 0.70
    flare(cv, 0.26, sy, 180, 0.12, 0.02, '#7fe0ff', strength=0.5)
    cv.shape(rrect(0.27, sy - 0.035, 0.84, sy + 0.035, 0.03), K.HULL, bevel=0.025, gloss=0.6)
    cv.shape(poly([(0.84, sy - 0.035), (0.95, sy), (0.84, sy + 0.035)]), lighten(K.HULL, 0.2), bevel=0.012)
    for x in (0.40, 0.50, 0.60):
        cv.shape(ell(x, sy, 0.04, 0.05), '#f2f2ee', bevel=0.02, gloss=0.6)
    cv.shape(rect(0.26, sy - 0.06, 0.30, sy + 0.06), K.SLATE, bevel=0.01)
    thin(cv, line([(0.55, 0.60), (0.55, sy - 0.035)], 0.01), K.STEEL)
    return fin(cv, 'azure')


ICONS['hz_kuiper_chandlery'] = hz_kuiper_chandlery


def nep_bands(cv, base='#2f58d8', seed_scale=3, amp=0.18):
    """Top-down Neptune cloud field filling the picture."""
    n = noise(cv.rng, seed_scale, 3)
    yy = YN + (n - 0.5) * 0.12
    b = 0.5 + 0.5 * np.sin(yy * 22)
    cv.fill(np.clip(C(base) * (1 - amp + 2 * amp * b[..., None]), 0, 1))
    n2 = noise(cv.rng, 8, 2)
    st = ndi.gaussian_filter(np.clip((n2 - 0.58) * 3.0, 0, 1), (1.0 * U / 384.0, 16.0 * U / 384.0))
    cv.add('#ffffff', np.clip(st * 1.8, 0, 1) * 0.55)


def hz_dark_vortex_sonde_fleet():
    cv = Canvas(3116)
    nep_bands(cv, base='#3a66e6', amp=0.12)
    sx, sy = 0.40, 0.56
    cv.over('#0f2470', blur(ell(sx, sy, 0.30, 0.18), 0.02) * 0.9)
    cv.over('#040a30', blur(ell(sx, sy, 0.25, 0.14), 0.012))
    cv.add('#ffffff', blur(arc(sx, sy, 0.30, 0.185, 160, 300, 0.03), 0.012) * 0.9)
    sw = Z()
    for k in (0.75, 0.5, 0.28):
        sw = union(sw, arc(sx, sy, 0.27 * k, 0.16 * k, 200 + 60 * k, 380 + 60 * k, 0.008))
    cv.add('#3a5ac8', blur(sw, 0.006) * 0.8)
    for (x, y, r) in ((sx - 0.24, sy - 0.08, 0.06), (sx - 0.12, sy - 0.17, 0.07), (sx + 0.08, sy - 0.17, 0.05), (sx + 0.26, sy + 0.04, 0.05), (sx + 0.1, sy + 0.17, 0.06)):
        cv.over('#ffffff', ell(x, y, r * 1.3, r * 0.55, soft=7.0) * 0.95)
    pts = [(0.92, 0.18), (0.85, 0.22), (0.78, 0.28), (0.72, 0.35), (0.67, 0.42), (0.63, 0.48)]
    for i, (x, y) in enumerate(pts):
        for j in range(4):
            gx, gy = x + (cv.rng.random() - 0.5) * 0.06, y + (cv.rng.random() - 0.5) * 0.05
            cv.add('#fff6c0', ell(gx, gy, 0.004 + 0.003 * cv.rng.random(), soft=1.0))
        if i % 2 == 0:
            glint(cv, x, y, 0.02, '#fff6c0')
    for (x, y, s) in ((0.80, 0.14, 0.035), (0.68, 0.26, 0.03), (0.88, 0.36, 0.028)):
        cv.shape(ell(x, y, s), '#f4f4ee', bevel=0.02, gloss=0.6, shadow=0.4)
        thin(cv, line([(x, y + s), (x, y + s * 2)], 0.005), K.STEEL)
        cv.shape(ell(x, y + s * 2.1, s * 0.35), '#e0a030', bevel=0.006, shadow=0.3)
    return fin(cv, 'azure')


ICONS['hz_dark_vortex_sonde_fleet'] = hz_dark_vortex_sonde_fleet


def hz_adams_arc_conservancy():
    cv = Canvas(3117)
    K.space(cv, '#050a2c', neb='#2a2a7a')
    cx, cy, rx, ry, tl = 0.40, 0.56, 0.62, 0.20, 14
    cv.over('#9aa6c8', rot(ring(cx, cy, rx, ry, 0.006), tl, cx, cy) * band(0, cy) * 0.6)
    K.planet(cv, cx, cy, 0.25, 'neptune')
    cv.over('#9aa6c8', rot(ring(cx, cy, rx, ry, 0.006), tl, cx, cy) * band(cy, 2) * 0.6)
    for (a0, a1) in ((-50, -38), (-70, -58), (-93, -79)):
        m = Z()
        for t in np.linspace(a0, a1, 12):
            x, y = orbit_pts(cx, cy, rx, ry, tl, -t)
            m = union(m, ell(x, y, 0.02 + 0.016 * cv.rng.random(), 0.013 + 0.008 * cv.rng.random(), soft=2.0))
        cv.glow(m, '#c8d8ff', 0.035, 1.0)
        cv.over('#ffffff', m)
    tx, ty = orbit_pts(cx, cy, rx, ry, tl, 54)
    tx, ty = tx - 0.05, ty + 0.15
    cv.glow(ell(tx - 0.02, ty - 0.07, 0.06, 0.04), '#9fe8ff', 0.05, 0.7)
    cv.add('#bff4ff', blur(poly([(tx - 0.03, ty - 0.03), (tx - 0.01, ty - 0.12), (tx + 0.02, ty - 0.03)]), 0.012) * 0.6)
    cv.shape(rot(rrect(tx - 0.06, ty - 0.03, tx + 0.06, ty + 0.03, 0.02), 20, tx, ty), K.HULL, bevel=0.02, gloss=0.6)
    cv.shape(rot(rect(tx + 0.06, ty - 0.012, tx + 0.13, ty + 0.012), 20, tx, ty), '#2a4fb3', bevel=0.006, gloss=0.6)
    cv.shape(rot(rect(tx - 0.13, ty - 0.012, tx - 0.06, ty + 0.012), 20, tx, ty), '#2a4fb3', bevel=0.006, gloss=0.6)
    return fin(cv, 'azure')


ICONS['hz_adams_arc_conservancy'] = hz_adams_arc_conservancy


# ============================================================== TRITON / NEREID
def hz_triton_cryostasis_vaults():
    cv = Canvas(3118)
    cv.fill(vgrad('#8a6a78', '#3a2834', 0.0, 1.0))
    st = noise(cv.rng, 7, 3)
    cv.img = np.clip(cv.img * (0.85 + 0.3 * st[..., None]), 0, 1)
    cv.over(vgrad('#d8c0c8', '#9a7a88', 0.55, 1.0), poly([(XMIN - 0.1, 1.1), (0.2, 0.58), (0.84, 0.58), (XMAX + 0.1, 1.1)]))
    dx, dy, dr = 0.52, 0.36, 0.17
    cv.shape(ring(dx, dy, dr + 0.02, dr + 0.02, 0.04), '#c8aab4', bevel=0.02, gloss=0.4)
    hole = ell(dx, dy, dr)
    cv.over('#02030c', hole)
    for _ in range(30):
        x, y = dx + (cv.rng.random() - 0.5) * 0.32, dy + (cv.rng.random() - 0.5) * 0.32
        cv.add('#ffffff', ell(x, y, 0.004, soft=1.0) * hole * (0.5 + 0.5 * cv.rng.random()))
    K.planet(cv, dx + 0.06, dy - 0.07, 0.05, 'neptune')
    cv.shape(ell(dx + 0.26, dy + 0.03, 0.05, 0.2), hgrad('#d8dee6', '#5a6270', dx + 0.21, dx + 0.31), bevel=0.03, gloss=0.6)
    for k in (-0.1, 0.0, 0.1):
        cv.shape(ell(dx + 0.26, dy + 0.03 + k, 0.012), K.SLATE, bevel=0.006, shadow=0)
    for side in (-1, 1):
        for i, t in enumerate((0.0, 0.33, 0.62)):
            s = 1 - t * 0.6
            x = 0.5 + side * (0.30 - t * 0.12)
            y = 0.90 - t * 0.27
            m = rrect(x - 0.11 * s, y - 0.05 * s, x + 0.11 * s, y + 0.05 * s, 0.045 * s)
            cv.glow(m, '#7fd8ff', 0.06 * s, 1.0)
            cv.shape(m, '#e8f0f6', bevel=0.03 * s, gloss=0.6)
            cv.shape(rrect(x - 0.08 * s, y - 0.03 * s, x + 0.08 * s, y + 0.015 * s, 0.02 * s), '#9fe8ff', bevel=0.012 * s, gloss=0.9, shadow=0, outline=0.4, ow=0.005)
    return fin(cv, 'azure')


ICONS['hz_triton_cryostasis_vaults'] = hz_triton_cryostasis_vaults


def hz_pharos_crater_beacon():
    cv = Canvas(3119)
    cv.fill(vgrad('#010208', '#0a0e24', 0.0, 0.7))
    K.stars(cv, 60, region=lambda x, y: y < 0.7)
    K.planet(cv, 0.66, 0.44, 0.30, 'neptune')
    K.hills(cv, 0.66, '#4a4246', 0.05, seed_scale=4)
    K.land(cv, '#3a3236', 0.74, haze_col=None, rough=0.4)
    cv.add('#ffffff', band(0.735, 0.75, soft=3.0) * 0.08)
    bx, base = 0.36, 0.88
    cv.add('#7dff8a', blur(rect(bx - 0.008, -0.1, bx + 0.008, 0.2), 0.01))
    cv.glow(rect(bx - 0.006, -0.1, bx + 0.006, 0.2), '#3aff5a', 0.025, 0.9)
    cv.add('#f0fff0', rect(bx - 0.003, -0.1, bx + 0.003, 0.2))
    cv.shape(poly([(bx - 0.07, base), (bx - 0.02, 0.26), (bx + 0.02, 0.26), (bx + 0.07, base)]), hgrad('#e8ecf0', '#6a7280', bx - 0.07, bx + 0.07), bevel=0.02, gloss=0.5)
    for y in (0.40, 0.58, 0.76):
        cv.shape(rect(bx - 0.045 - (y - 0.4) * 0.07, y, bx + 0.045 + (y - 0.4) * 0.07, y + 0.018), K.SLATE, bevel=0.005, shadow=0.15)
    cv.shape(rect(bx - 0.04, 0.21, bx + 0.04, 0.265), K.SLATE, bevel=0.01)
    cv.glow(ell(bx, 0.21, 0.03), '#5aff7a', 0.04, 1.0)
    cv.shape(ell(bx, 0.21, 0.022, 0.016), '#d0ffd8', bevel=0.008, gloss=0.9, shadow=0)
    cv.shape(rect(bx - 0.12, base - 0.02, bx + 0.12, base + 0.02), '#5a5258', bevel=0.01)
    return fin(cv, 'azure')


ICONS['hz_pharos_crater_beacon'] = hz_pharos_crater_beacon


def hz_nereid_picket_station():
    cv = Canvas(3120)
    K.space(cv, '#03061c', neb='#1a1a4a', nstars=90)
    ox, oy = 0.20, 0.22
    orb = rot(ring(ox + 0.40, oy + 0.22, 0.52, 0.17, 0.004), -24, ox + 0.40, oy + 0.22)
    cv.add('#c8d8ff', orb * 0.45)
    for t in range(0, 360, 30):
        x, y = orbit_pts(ox + 0.40, oy + 0.22, 0.52, 0.17, -24, t)
        cv.add('#ffffff', ell(x, y, 0.005, soft=1.0) * 0.6)
    K.planet(cv, ox, oy, 0.06, 'neptune')
    mx, my = 0.60, 0.62
    m = lumpy(mx, my, 0.19, 7, k=0.22)
    cv.shape(m, '#4a4440', bevel=0.12, depth=1.5, gloss=0.15)
    for (x, y, r) in ((mx - 0.07, my + 0.05, 0.04), (mx + 0.06, my + 0.08, 0.03), (mx + 0.02, my - 0.04, 0.025)):
        cv.mul(ell(x, y, r, r * 0.8, soft=1.5) * m, 0.35)
        cv.add('#ffffff', sub(shift(ell(x, y, r, r * 0.8), 0.006, 0.008), ell(x, y, r, r * 0.8)) * m * 0.15)
    K.mast(cv, mx + 0.02, my - 0.15, 0.24)
    mini_dish(cv, mx - 0.12, my - 0.12, 0.06, ang=30)
    mini_dish(cv, mx + 0.14, my - 0.08, 0.05, ang=-35)
    cv.glow(ell(mx - 0.12, my - 0.12, 0.03), '#9fe8ff', 0.04, 0.4)
    return fin(cv, 'azure')


ICONS['hz_nereid_picket_station'] = hz_nereid_picket_station


def hz_cantaloupe_terrain_farms():
    cv = Canvas(3121)
    hz = 0.44
    cv.fill(vgrad('#010208', '#0c1230', 0.0, hz))
    K.stars(cv, 60, region=lambda x, y: y < hz)
    K.planet(cv, 0.72, hz + 0.02, 0.2, 'neptune')
    K.land(cv, '#e2c4c8', hz, haze_col=None, rough=0.25)
    rows = ((0.50, 7, 0.035), (0.58, 6, 0.05), (0.69, 5, 0.07), (0.85, 4, 0.10))
    k = 0
    for (y, n, rx) in rows:
        span = (XMAX - XMIN) + 0.2
        cnt = int(round(n * span))
        for i in range(cnt):
            x = XMIN - 0.1 + (i + 0.5 + 0.35 * ((rows.index((y, n, rx))) % 2)) * span / cnt
            ry = rx * 0.38
            pit = ell(x, y, rx, ry)
            cv.mul(pit, 0.38)
            cv.add('#fff0f4', sub(shift(pit, 0, ry * 0.25), pit) * 0.0 + sub(pit, shift(pit, 0, ry * 0.35)) * 0.35)
            k += 1
            if (i + int(y * 10)) % 2 == 0 and 0.0 <= x <= 1.0 or (WIDE and k % 3 == 0):
                dm = ell(x, y, rx * 1.05, rx * 0.85) * band(0, y)
                cv.over('#2f8a3a', ell(x, y, rx * 0.95, ry))
                cv.glow(dm, '#8aff7a', rx * 0.5, 0.6)
                cv.over('#5ac850', dm * 0.45)
                for j in (-0.4, 0.0, 0.4):
                    cv.over('#3a9a3a', ell(x + rx * j, y - rx * 0.1, rx * 0.22, rx * 0.25) * dm * 0.9)
                cv.add('#e8fff4', dm * 0.15)
                cv.add('#ffffff', arc(x, y, rx * 1.05, rx * 0.85, 180, 360, max(0.004, rx * 0.06)) * 0.75)
                cv.add('#ffffff', ell(x - rx * 0.4, y - rx * 0.5, rx * 0.25, rx * 0.14, soft=2.0) * 0.7)
    return fin(cv, 'azure')


ICONS['hz_cantaloupe_terrain_farms'] = hz_cantaloupe_terrain_farms


def hz_triton_plume_terraces():
    cv = Canvas(3122)
    cv.fill(vgrad('#010208', '#0c1028', 0.0, 0.8))
    K.stars(cv, 70, region=lambda x, y: y < 0.8)
    K.planet(cv, 0.76, 0.22, 0.13, 'neptune')
    pl = Z()
    pts = [(0.24, 0.70), (0.24, 0.55), (0.25, 0.40), (0.27, 0.27), (0.33, 0.17), (0.45, 0.12), (0.60, 0.10), (0.78, 0.09), (0.98, 0.10), (XMAX + 0.1, 0.11)]
    for i, (x, y) in enumerate(pts):
        w = 0.02 + i * 0.008
        pl = union(pl, ell(x, y, w * 1.4, w, soft=4.0))
    pl = union(pl, line(pts, 0.03, soft=3.0))
    cv.add('#c8b8c0', blur(pl, 0.015) * 0.35)
    cv.over('#3a2e34', pl * 0.92)
    cv.over('#8a7a82', sub(pl, shift(pl, 0.01, 0.01)) * 0.6)
    cv.over(vgrad('#f4e4ea', '#a88894', 0.5, 1.0), poly([(XMIN - 0.1, 0.80), (0.2, 0.72), (0.55, 0.62), (0.8, 0.50), (XMAX + 0.1, 0.44), (XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)]))
    K.land(cv, '#d8bcc4', 0.86, haze_col=None, rough=0.3)
    cv.glow(ell(0.24, 0.72, 0.04, 0.02), '#e0d0d8', 0.03, 0.5)
    for i, (x0, x1, y) in enumerate(((0.44, 0.96, 0.86), (0.54, 0.96, 0.73), (0.64, 0.96, 0.60))):
        h = 0.10
        cv.shape(rect(x0, y - h, x1 + 0.1, y), '#dcd4dc', bevel=0.012, gloss=0.4)
        cv.shape(rect(x0 + 0.015, y - h + 0.02, x1 + 0.1, y - 0.03), '#ffd890', bevel=0.006, shadow=0, gloss=0.6, outline=0.4, ow=0.005)
        cv.mul(rects([(x0 + 0.06 + j * 0.07, y - h + 0.02, x0 + 0.066 + j * 0.07, y - 0.03) for j in range(8)]), 0.6)
        cv.shape(rect(x0 - 0.01, y - h - 0.012, x1 + 0.1, y - h + 0.008), '#8a8a96', bevel=0.004, shadow=0.15)
    return fin(cv, 'azure')


ICONS['hz_triton_plume_terraces'] = hz_triton_plume_terraces


def armillary(cv, cx, cy, r, col='#f1cc5a'):
    m = union(ring(cx, cy, r, r, r * 0.12), rot(ring(cx, cy, r, r * 0.35, r * 0.1), 25, cx, cy),
              rot(ring(cx, cy, r * 0.35, r, r * 0.1), 25, cx, cy), rot(line([(cx, cy - r * 1.3), (cx, cy + r * 1.3)], r * 0.08), -25, cx, cy))
    cv.shape(m, col, bevel=r * 0.08, gloss=0.8, shadow=0.35, outline=0.45, ow=0.006)
    cv.shape(ell(cx, cy, r * 0.2), '#ffe9a0', bevel=r * 0.1, gloss=0.9, shadow=0)


def hz_le_verrier_institute():
    cv = Canvas(3123)
    K.space(cv, '#04082a', neb='#1a246a')
    nx, ny = 0.74, 0.76
    for (rx, ry) in ((0.42, 0.13), (0.60, 0.19), (0.80, 0.26)):
        cv.add('#e8eeff', rot(ring(nx, ny, rx, ry, 0.004), 10, nx, ny) * 0.55)
    K.planet(cv, nx, ny, 0.27, 'neptune')
    sx, sy = 0.44, 0.56
    tube = rot(rrect(sx - 0.03, sy - 0.05, sx + 0.38, sy + 0.05, 0.02), 38, sx, sy - 0.05)
    cv.shape(tube, agrad('#ffe6a0', '#9a6a24', 120), bevel=0.03, depth=1.4, gloss=0.7)
    ex, ey = sx + 0.36 * math.cos(math.radians(38)), sy - 0.05 - 0.36 * math.sin(math.radians(38))
    cv.shape(rot(rect(ex - 0.02, ey - 0.065, ex + 0.02, ey + 0.065), 38, ex, ey), '#c8964a', bevel=0.012, gloss=0.6)
    cv.shape(rect(sx - 0.22, sy, sx + 0.22, sy + 0.14), K.HULL, bevel=0.02, gloss=0.5)
    for i in range(6):
        cv.shape(rect(sx - 0.19 + i * 0.066, sy + 0.05, sx - 0.16 + i * 0.066, sy + 0.08), '#ffe2a0', bevel=0.004, shadow=0, outline=0.4, ow=0.005)
    cv.shape(rect(sx - 0.25, sy + 0.14, sx + 0.25, sy + 0.17), K.SLATE, bevel=0.008)
    K.dome(cv, sx, sy, 0.19, 0.17, '#e8ecf2', finial=None, ribs=0)
    cv.shape(rot(rect(sx - 0.035, sy - 0.17, sx + 0.035, sy), -38, sx, sy) * ell(sx, sy, 0.19, 0.17) * band(0, sy), '#1a2030', bevel=0.004, shadow=0, outline=0.3)
    thin(cv, line([(sx - 0.22, sy + 0.08), (0.16, sy + 0.2)], 0.012), K.STEEL)
    armillary(cv, 0.16, 0.80, 0.09)
    return fin(cv, 'silver', 'silver')


ICONS['hz_le_verrier_institute'] = hz_le_verrier_institute


def hz_kuiper_gate():
    cv = Canvas(3124)
    K.space(cv, '#03061e', neb='#2a2060', nstars=80)
    for _ in range(int(40 * (XMAX - XMIN))):
        x, y = 0.45 + (XMAX - 0.4) * cv.rng.random(), 0.02 + 0.3 * cv.rng.random()
        cv.add('#d8e8ff', ell(x, y, 0.003 + 0.004 * cv.rng.random(), soft=1.0) * 0.8)
    K.limb(cv, 'neptune', y=0.66, r=1.3)
    hx, hy = 0.42, 0.79
    tr = poly([(hx, hy - 0.035), (XMIN - 0.2, hy - 0.16), (XMIN - 0.2, hy - 0.02), (hx, hy + 0.035)], soft=3.0)
    cv.mul(blur(tr, 0.02), 0.35)
    cv.glow(tr, '#ff6a1a', 0.05, 1.0)
    cv.over('#ffb050', blur(tr, 0.012) * 0.9)
    cv.over('#fff4d0', blur(poly([(hx, hy - 0.015), (XMIN - 0.2, hy - 0.10), (XMIN - 0.2, hy - 0.08), (hx, hy + 0.015)]), 0.008))
    cv.glow(ell(hx, hy, 0.06), '#ffb050', 0.07, 1.0)
    cv.shape(ell(hx + 0.01, hy, 0.045, 0.055), '#ffffff', bevel=0.02, gloss=0.6, shadow=0)
    cv.shape(ell(hx + 0.05, hy, 0.02, 0.065), '#c8642a', bevel=0.01, shadow=0)
    xs = np.arange(XMIN - 0.05, XMAX + 0.1, 0.17)
    for i, x in enumerate(xs):
        y = 0.52 + 0.05 * math.cos((x - 0.5) * 1.6)
        if i % 2 == 0:
            cv.shape(rrect(x - 0.035, y - 0.02, x + 0.035, y + 0.02, 0.01), K.HULL, bevel=0.012, gloss=0.6, shadow=0.3)
            cv.shape(rect(x - 0.08, y - 0.006, x + 0.08, y + 0.006), '#2a4fb3', bevel=0.004, shadow=0)
        else:
            cv.shape(rrect(x - 0.025, y - 0.012, x + 0.025, y + 0.012, 0.01), '#e0a030', bevel=0.008, shadow=0.3)
        cv.glow(ell(x, y, 0.01), '#ffe9a0', 0.015, 0.8)
    shx, shy = 0.66, 0.30
    flare(cv, shx - 0.04, shy + 0.03, 150, 0.30, 0.03, '#9fd8ff')
    sh = rot(union(rrect(shx - 0.07, shy - 0.025, shx + 0.08, shy + 0.025, 0.02), poly([(shx + 0.08, shy - 0.02), (shx + 0.14, shy), (shx + 0.08, shy + 0.02)])), 30, shx, shy)
    cv.shape(sh, K.HULL, bevel=0.016, gloss=0.6)
    cv.shape(rot(ell(shx - 0.02, shy, 0.025, 0.045), 30, shx, shy), '#e0a030', bevel=0.012, shadow=0)
    return fin(cv, 'gold', 'gold')


ICONS['hz_kuiper_gate'] = hz_kuiper_gate


# ============================================================== UNITS
def hz_cargo_tug():
    cv = Canvas(3201)
    K.space(cv, '#060a20', neb='#2a2a5a')
    K.planet(cv, 0.02, 1.02, 0.36, 'moon')
    cx, cy, a = 0.5, 0.48, 14
    flare(cv, 0.86, 0.36, -a, 0.30, 0.04, '#4aa8ff')
    for i in range(3):
        x0 = 0.08 + i * 0.165
        m = rot(rect(x0, cy - 0.075, x0 + 0.15, cy + 0.075), a, cx, cy)
        cv.shape(m, '#e8842a', bevel=0.016, gloss=0.4)
        cv.mul(rot(rects([(x0 + 0.03 + j * 0.04, cy - 0.06, x0 + 0.036 + j * 0.04, cy + 0.06) for j in range(3)]), a, cx, cy), 0.3)
    thin(cv, rot(rect(0.06, cy - 0.006, 0.6, cy + 0.006), a, cx, cy), K.STEEL, sh=0)
    tug = rot(union(rrect(0.60, cy - 0.10, 0.80, cy + 0.10, 0.04), rect(0.79, cy - 0.06, 0.86, cy + 0.06)), a, cx, cy)
    cv.shape(tug, '#dfe4ea', bevel=0.03, gloss=0.6)
    cv.shape(rot(rect(0.60, cy - 0.10, 0.63, cy + 0.10), a, cx, cy), K.SLATE, bevel=0.008, shadow=0)
    cv.shape(rot(rrect(0.66, cy - 0.07, 0.74, cy - 0.02, 0.015), a, cx, cy), K.GLASS, bevel=0.01, gloss=0.9, shadow=0)
    cv.flat(rot(rect(0.63, cy + 0.03, 0.80, cy + 0.05), a, cx, cy), '#e0a030', 0.9)
    return fin(cv, 'jade')


ICONS['hz_cargo_tug'] = hz_cargo_tug


def hz_bulk_freighter():
    cv = Canvas(3202)
    K.space(cv, '#0c0614', neb='#3a1a1a')
    K.planet(cv, 0.60, 0.46, 0.36, 'mars')
    a, cx, cy = 12, 0.5, 0.56
    flare(cv, 0.08, cy, 180 - a, 0.2, 0.03, '#7fc8ff', strength=0.5)
    thin(cv, rot(truss(0.08, cy - 0.025, 0.84, cy + 0.025, 12, 0.006), a, cx, cy), '#b8c0c8')
    cols = ['#d0503a', '#3a7ac0', '#e0a030', '#4aa860', '#e8e6de', '#8a5ac0']
    k = 0
    for row, (y0, y1) in enumerate(((cy - 0.10, cy - 0.028), (cy - 0.17, cy - 0.10))):
        for i in range(7 - row * 2):
            x0 = 0.14 + row * 0.1 + i * 0.095
            cv.shape(rot(rect(x0, y0, x0 + 0.088, y1), a, cx, cy), cols[(k * 4 + row) % 6], bevel=0.01, gloss=0.3, shadow=0.3)
            k += 1
    cv.shape(rot(union(rrect(0.84, cy - 0.06, 0.94, cy + 0.04, 0.03), poly([(0.93, cy - 0.04), (0.97, cy - 0.01), (0.93, cy + 0.03)])), a, cx, cy), K.HULL, bevel=0.02, gloss=0.6)
    cv.shape(rot(rect(0.88, cy - 0.04, 0.92, cy - 0.015), a, cx, cy), K.GLASS, bevel=0.006, gloss=0.8, shadow=0)
    cv.shape(rot(rect(0.04, cy - 0.05, 0.09, cy + 0.05), a, cx, cy), K.SLATE, bevel=0.01)
    return fin(cv, 'jade')


ICONS['hz_bulk_freighter'] = hz_bulk_freighter


def hz_torch_freighter():
    cv = Canvas(3203)
    K.space(cv, '#05051a', neb='#2a1a4a')
    K.planet(cv, 0.78, 0.22, 0.10, 'saturn')
    a, cx, cy = 24, 0.56, 0.58
    P = lambda m: rot(m, a, cx, cy)
    ex = cx - 0.30
    tail = P(poly([(ex, cy - 0.04), (XMIN - 0.6, cy - 0.16), (XMIN - 0.6, cy + 0.16), (ex, cy + 0.04)], soft=3.0))
    cv.glow(tail, '#9a5aff', 0.06, 1.0)
    cv.add('#c8a0ff', blur(tail, 0.015))
    cv.add('#ffffff', blur(P(poly([(ex, cy - 0.022), (XMIN - 0.6, cy - 0.03), (XMIN - 0.6, cy + 0.03), (ex, cy + 0.022)])), 0.008))
    cv.glow(P(ell(ex, cy, 0.03)), '#ffffff', 0.03, 1.0)
    for sgn in (-1, 1):
        fin_ = P(poly([(cx - 0.20, cy + sgn * 0.035), (cx - 0.25, cy + sgn * 0.20), (cx - 0.03, cy + sgn * 0.20), (cx + 0.06, cy + sgn * 0.035)]))
        cv.glow(fin_, '#ff6a2a', 0.03, 0.5)
        cv.shape(fin_, vgrad('#ffcf6a', '#d0401c', cy - 0.17, cy + 0.17), bevel=0.01, gloss=0.4)
        cv.mul(P(rects([(cx - 0.14 + j * 0.04, cy - 0.17, cx - 0.135 + j * 0.04, cy + 0.17) for j in range(5)])) * fin_, 0.3)
    cv.shape(P(rrect(cx - 0.30, cy - 0.022, cx + 0.30, cy + 0.022, 0.015)), '#c8ced6', bevel=0.015, gloss=0.6)
    cv.shape(P(poly([(cx + 0.29, cy - 0.04), (cx + 0.40, cy), (cx + 0.29, cy + 0.04)])), K.HULL, bevel=0.015, gloss=0.6)
    cv.shape(P(rect(cx + 0.14, cy - 0.04, cx + 0.26, cy + 0.04)), '#e0a030', bevel=0.012, gloss=0.4)
    cv.shape(P(poly([(cx - 0.32, cy - 0.05), (cx - 0.26, cy - 0.025), (cx - 0.26, cy + 0.025), (cx - 0.32, cy + 0.05)])), K.SLATE, bevel=0.01)
    return fin(cv, 'jade')


ICONS['hz_torch_freighter'] = hz_torch_freighter


def hz_volatiles_tanker():
    cv = Canvas(3204)
    K.space(cv, '#04081c', neb='#1a2a4a')
    hx, hy = 0.24, 0.24
    tail = poly([(hx, hy - 0.02), (XMAX + 0.3, -0.25), (XMAX + 0.3, 0.12), (hx, hy + 0.02)], soft=3.0)
    cv.add('#9fd8ff', blur(tail, 0.04) * 0.45)
    cv.add('#e0f4ff', blur(poly([(hx, hy - 0.01), (XMAX + 0.3, -0.12), (hx, hy + 0.01)]), 0.01) * 0.5)
    cv.glow(ell(hx, hy, 0.03), '#bfeaff', 0.05, 1.0)
    cv.add('#ffffff', ell(hx, hy, 0.016, soft=3.0))
    cy = 0.64
    flare(cv, 0.10, cy, 180, 0.12, 0.03, '#7fe0ff', strength=0.7)
    cv.shape(rect(0.10, cy - 0.016, 0.88, cy + 0.016), K.SLATE, bevel=0.008)
    for row, dy in enumerate((-0.10, 0.10)):
        for i in range(3):
            x = 0.27 + i * 0.19 + row * 0.03
            cv.shape(rect(x - 0.008, cy + min(0, dy * 0.6), x + 0.008, cy + max(0, dy * 0.6)), K.STEEL, bevel=0.004, shadow=0.15)
            m = ell(x, cy + dy, 0.095)
            cv.shape(m, rgrad(x - 0.03, cy + dy - 0.035, 0.12, '#ffffff', '#9ab4c8'), bevel=0.05, depth=1.5, gloss=0.6)
            fr = noise(cv.rng, 30, 2)
            cv.add('#ffffff', np.clip((fr - 0.55) * 4, 0, 1) * m * 0.5)
    cv.shape(rrect(0.82, cy - 0.06, 0.94, cy + 0.06, 0.03), K.HULL, bevel=0.02, gloss=0.6)
    cv.shape(rect(0.86, cy - 0.04, 0.91, cy - 0.01), K.GLASS, bevel=0.006, gloss=0.8, shadow=0)
    cv.shape(rect(0.08, cy - 0.06, 0.13, cy + 0.06), K.SLATE, bevel=0.01)
    return fin(cv, 'jade')


ICONS['hz_volatiles_tanker'] = hz_volatiles_tanker


def robot(cv, cx, base, s, col, visor='#7fe0ff', bulk=1.0, gloss=0.5):
    """Armoured humanoid robot standing at (cx, base), height s. Returns (hand_x, hand_y)."""
    b = bulk

    def rr(xa, y0, xb, y1, rad):
        return rrect(min(xa, xb), y0, max(xa, xb), y1, rad)
    for sx in (-1, 1):
        cv.shape(rr(cx + sx * s * 0.04, base - s * 0.46, cx + sx * s * (0.04 + 0.12 * b), base - s * 0.04, s * 0.03), darken(col, 0.12), bevel=s * 0.04, gloss=gloss)
        cv.shape(rr(cx + sx * s * 0.02, base - s * 0.06, cx + sx * s * (0.07 + 0.13 * b), base, s * 0.02), darken(col, 0.3), bevel=s * 0.02)
    cv.shape(rrect(cx - s * 0.18 * b, base - s * 0.84, cx + s * 0.18 * b, base - s * 0.44, s * 0.06), col, bevel=s * 0.07, gloss=gloss)
    cv.shape(rrect(cx - s * 0.12, base - s * 0.72, cx + s * 0.12, base - s * 0.58, s * 0.03), darken(col, 0.25), bevel=s * 0.03, gloss=gloss, shadow=0)
    cv.shape(rrect(cx - s * 0.09, base - s * 1.0, cx + s * 0.09, base - s * 0.84, s * 0.05), col, bevel=s * 0.05, gloss=gloss)
    cv.glow(rect(cx - s * 0.07, base - s * 0.95, cx + s * 0.07, base - s * 0.9), visor, s * 0.04, 0.8)
    cv.shape(rect(cx - s * 0.07, base - s * 0.95, cx + s * 0.07, base - s * 0.9), lighten(visor, 0.3), bevel=0.004, shadow=0, gloss=0.9, outline=0.4, ow=0.005)
    for sx in (-1, 1):
        cv.shape(ell(cx + sx * s * 0.2 * b, base - s * 0.8, s * 0.1 * b, s * 0.08), lighten(col, 0.08), bevel=s * 0.06, gloss=gloss)
    return cx + s * 0.05, base - s * 0.6


def hz_titan_infantry():
    cv = Canvas(3205)
    K.sky(cv, 'titan', horizon=0.78, clouds=0.5)
    K.planet(cv, 0.74, 0.24, 0.12, 'saturn')
    cv.over('#d88a2c', band(-0.5, 1.5) * 0.55)
    K.land(cv, '#3e2810', 0.80, haze_col='#e89a2c', haze=0.6)
    cx, base = 0.48, 0.92
    hx, hy = robot(cv, cx, base, 0.74, '#8a8070', visor='#ffcf5a', bulk=1.25, gloss=0.3)
    for sx in (-1, 1):
        cv.shape(line([(cx + sx * 0.17, base - 0.58), (cx + sx * 0.2, base - 0.42), (cx + 0.02, base - 0.40)], 0.07), '#7a7060', bevel=0.03, gloss=0.3)
    cv.shape(rot(rect(cx - 0.18, base - 0.47, cx + 0.34, base - 0.40), 18, cx, base - 0.43), '#3a3a3e', bevel=0.012, gloss=0.4)
    cv.over('#e0902c', np.full_like(YN, 0.12))
    return fin(cv, 'jade')


ICONS['hz_titan_infantry'] = hz_titan_infantry


def hz_swarm_guardian():
    cv = Canvas(3206)
    K.space(cv, '#100818', neb='#4a2a1a')
    K.planet(cv, 0.5, 0.36, 0.26, 'sun')
    for i, y in enumerate((0.16, 0.26, 0.36, 0.46, 0.56)):
        for j in range(-6, 8):
            x = 0.5 + j * 0.085 + (i % 2) * 0.04
            cv.shape(rect(x - 0.03, y - 0.03, x + 0.03, y + 0.03), '#2a2430', bevel=0.006, gloss=0.4, shadow=0.15, outline=0.3, ow=0.004)
    cx, base = 0.48, 0.98
    col = '#d8e0e8'
    robot(cv, cx, base, 0.64, col, visor='#ff5a4a', bulk=0.95, gloss=0.9)
    rx0, ry0 = cx - 0.18, base - 0.38
    beamm = line([(rx0, ry0), (0.92, ry0 - 0.12)], 0.035)
    cv.shape(beamm, '#5a6474', bevel=0.012, gloss=0.6)
    cv.shape(line([(cx - 0.15, base - 0.50), (rx0 + 0.02, ry0)], 0.05), col, bevel=0.02, gloss=0.9)
    cv.glow(ell(0.92, ry0 - 0.12, 0.02), '#7fe0ff', 0.04, 1.0)
    for t in range(0, 360, 45):
        x, y = orbit_pts(cx, base - 0.42, 0.34, 0.12, -8, t)
        if 230 < t < 300:
            continue
        cv.glow(ell(x, y, 0.015), '#9fe8ff', 0.03, 0.8)
        cv.shape(ell(x, y, 0.018), '#e8faff', bevel=0.01, gloss=0.8, shadow=0.2)
    return fin(cv, 'jade')


ICONS['hz_swarm_guardian'] = hz_swarm_guardian


def hz_assault_lander():
    cv = Canvas(3207)
    K.surface(cv, 'mars', 0.72)
    K.mountains(cv, 0.72, '#9c4a2a', n=3, height=0.14, snow=False)
    cx, cy = 0.46, 0.42
    for (x, y) in ((cx - 0.24, 0.86), (cx + 0.24, 0.86), (cx, 0.9)):
        K.puff(cv, x, y, 0.07, n=4, col='#e0a070', drift=((x - cx) * 0.25, -0.01))
    for x in (cx - 0.12, cx + 0.12):
        flare(cv, x, cy + 0.14, 90, 0.26, 0.035, '#ffb050')
    for sx in (-1, 1):
        thin(cv, line([(cx + sx * 0.14, cy + 0.06), (cx + sx * 0.30, cy + 0.26)], 0.018), '#6a6a70')
        cv.shape(rect(cx + sx * 0.30 - 0.04, cy + 0.255, cx + sx * 0.30 + 0.04, cy + 0.28), '#4a4a50', bevel=0.006)
    body = poly([(cx - 0.26, cy + 0.10), (cx - 0.20, cy - 0.10), (cx + 0.20, cy - 0.10), (cx + 0.26, cy + 0.10), (cx + 0.16, cy + 0.15), (cx - 0.16, cy + 0.15)])
    cv.shape(body, '#7a8070', bevel=0.03, gloss=0.4)
    cv.shape(rect(cx - 0.16, cy - 0.17, cx + 0.12, cy - 0.09), '#6a7062', bevel=0.016)
    cv.shape(rect(cx - 0.10, cy - 0.15, cx + 0.04, cy - 0.11), '#ffcf5a', bevel=0.006, shadow=0, gloss=0.8)
    cv.flat(rect(cx - 0.25, cy + 0.02, cx + 0.25, cy + 0.05) * body, '#e0a030', 0.8)
    gx, gy = cx + 0.18, cy + 0.15
    thin(cv, line([(gx, gy), (gx + 0.06, gy + 0.04)], 0.016), '#3a3a40')
    for k in range(4):
        t0 = 0.12 + k * 0.17
        x0, y0 = gx + 0.06 + t0 * 0.5, gy + 0.04 + t0 * 0.5
        tr = line([(x0, y0), (x0 + 0.07, y0 + 0.07)], 0.014)
        cv.glow(tr, '#ff6a2a', 0.025, 1.0)
        cv.add('#fff0a0', tr)
    return fin(cv, 'jade')


ICONS['hz_assault_lander'] = hz_assault_lander


def hz_patrol_corvette():
    cv = Canvas(3208)
    K.space(cv, '#03040e', nstars=80)
    K.planet(cv, 0.20, 0.22, 0.06, 'earth')
    K.planet(cv, 0.30, 0.17, 0.018, 'moon')
    for y in (0.62, 0.70):
        flare(cv, 0.24, y, 160, 0.16, 0.03, '#4aa8ff')
    top = poly([(0.24, 0.56), (0.92, 0.34), (0.60, 0.60), (0.26, 0.64)])
    side = poly([(0.26, 0.64), (0.60, 0.60), (0.92, 0.34), (0.62, 0.70), (0.28, 0.74)])
    cv.shape(union(top, side), '#5a6270', bevel=0.012, gloss=0.4)
    cv.shape(side, vgrad('#3a404c', '#22262e', 0.4, 0.74), bevel=0.01, shadow=0, outline=0.3)
    cv.shape(poly([(0.40, 0.57), (0.58, 0.52), (0.52, 0.58), (0.40, 0.60)]), '#7a8494', bevel=0.012, gloss=0.6, shadow=0.3)
    cv.shape(poly([(0.50, 0.545), (0.56, 0.528), (0.535, 0.55)]), K.GLASS, bevel=0.004, gloss=0.9, shadow=0)
    cv.flat(line([(0.30, 0.68), (0.62, 0.65), (0.88, 0.38)], 0.008), '#c0392b', 0.8)
    for y in (0.62, 0.70):
        cv.shape(ell(0.25, y, 0.025, 0.035), '#3a404c', bevel=0.01)
        cv.glow(ell(0.24, y, 0.02, 0.028), '#7fd0ff', 0.03, 1.0)
        cv.add('#e0f6ff', ell(0.24, y, 0.012, 0.02, soft=2.0))
    return fin(cv, 'jade')


ICONS['hz_patrol_corvette'] = hz_patrol_corvette


if __name__ == '__main__':
    from sheet import run
    run('icons_ig', 'ig', procs=6)
