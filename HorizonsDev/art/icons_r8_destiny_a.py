"""Horizons round 8 "Crescendo" - painter r8-art-destiny-a: two of the five DESTINIES.

DS  the Swarm   (the road to the existing Dyson Swarm victory): gossamer film, power beaming between the planets,
                swarm orchestration, stellar husbandry; the Foundry of the Swarm, two craft, the Epilogue "The Kept Sun".
DV  the Voyage  (leaving for other stars): the Institute of Stellar Cartography, the Precursor Probe Program, the two
                markers "The Fleet Is Away" and "Word of Landfall", the finale "Beacon of the Daughter Worlds", six
                seedships and their six Departure Halls, laser links, deceleration, embryo colonization.

Finishes (ROUND7_ART / ROUND8_ART):
    technology                      fin(cv, 'azure')            an emblem on a dark graded field or space
    ordinary building in orbit      fin(cv, 'steel')            (cislunar / any orbital city)
    Sunward Beam Station            fin(cv, 'copper')           (Mercury and the inner system: the hot inner bodies)
    Far-Orbit Beam Terminal         fin(cv, 'copper')           (Jupiter, the outer moons; the author's palette)
    National Wonder                 fin(cv, 'silver', 'silver') icon + splash from ONE scene function
    World Wonder, project           fin(cv, 'gold', 'gold')     icon + splash from ONE scene function
    marker of a destiny             fin(cv, 'silver')           an emblem of the achievement (no badge)
    Epilogue reward (Kept Sun, Long Conversation)
                                    fin(cv, 'gold')             an emblem, no badge: event-only like round 6's
                                                                spirits of the age (not a station, not a wonder)
    Departure Hall (event-only)     fin(cv, 'bronze')           as their six round-6 sisters (AX memorials)
    unit                            fin(cv, 'jade')
    event picture                   fin(cv)                     256 px, wooden frame

The six seedships share one hull (`seedship()`): a small engine at the stern, a slim spine, a ring of frosted embryo
vaults amidships and the folded hoop of a magnetic sail at the bow - unlike round 6's worldships (pusher plate,
white cylinder, habitat rings, solid dust shield).  Each has a livery (vault band, target circle, the frieze of its
hall) that none of the worldships uses, and its target star as an emblem (`dv_target()`), repeated in the window of
its Departure Hall.

Every picture is original: shapes, light and colour in code.  No text, letters or digits anywhere.

Render (from HZ\\art; at most two worker processes):
    python icons_r8_destiny_a.py [ids]                     -> out/png, out/big; sheets out/r8_destiny_a_icon_<n>.png
    PAINT_MODE=splash python icons_r8_destiny_a.py [ids]   -> out/splash; sheets out/r8_destiny_a_splash_<n>.png
    PAINT_MODE=event  python icons_r8_destiny_a.py [ids]   -> out/event; sheets out/r8_destiny_a_event_<n>.png
    ... --sheets                                           -> only rebuild the sheets from the existing pictures
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_ev import rects, lines, ells, polys, rmask, rim, bez, ribbon, sag, sparkles, person, head
from icons_r3_oe import habitat, hproj, wproj, axis_pt, crowd, SKINS, house_masks, tree_masks
from icons_r6_outbound import mw, rotf, starfield, milkyway, sunstar, orb, bowl, big_dish, human
from icons_r6_ships import starpt, glint, girder
from icons_r3_ow_a import drum

ICON = (MODE == 'icon')
ICONS = {}
SPLASH_IDS = []
EVENT_IDS = []


def reg(splash=False, event=False):
    def deco(f):
        ICONS[f.__name__] = f
        if splash:
            SPLASH_IDS.append(f.__name__)
        if event:
            EVENT_IDS.append(f.__name__)
        return f
    return deco


# ============================================================== geometry helpers
def ellpts(cx, cy, rx, ry, ang=0.0, n=72, a0=0.0, a1=360.0):
    """Points of an ellipse (or an arc of it, degrees clockwise on screen from +x) rotated by ang degrees CCW."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    out = []
    for i in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * i / n)
        u, v = rx * math.cos(t), ry * math.sin(t)
        out.append((cx + u * ca + v * sa, cy - u * sa + v * ca))
    return out


def oring(cx, cy, rx, ry, ang, w, soft=0.8):
    """Thin elliptical orbit line, rotated by ang degrees CCW."""
    return line(ellpts(cx, cy, rx, ry, ang, 120), w, soft=soft)


def oarc(cx, cy, rx, ry, ang, a0, a1, w, soft=0.8):
    return line(ellpts(cx, cy, rx, ry, ang, max(8, int(abs(a1 - a0) / 3)), a0, a1), w, soft=soft)


def hexpts(x, y, r, rot0=0.0, k=1.0, ang=0.0):
    """Hexagon outline: radius r, own rotation rot0 (radians), squashed by k across, then turned ang degrees CCW."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    out = []
    for i in range(6):
        t = rot0 + math.pi / 3 * i
        u, v = r * math.cos(t), r * math.sin(t) * k
        out.append((x + u * ca + v * sa, y - u * sa + v * ca))
    return out


def tilt_pt(cx, cy, rx, ry, ang, th):
    """Point at parameter th (radians) on an ellipse turned ang degrees CCW."""
    a = math.radians(ang)
    u, v = rx * math.cos(th), ry * math.sin(th)
    return cx + u * math.cos(a) + v * math.sin(a), cy - u * math.sin(a) + v * math.cos(a)


def curve(p0, p1, p2, n=30):
    return bez(p0, p1, p2, n)


# ============================================================== light and space
def deep(cv, top='#03050c', bottom='#0a1024', n=None, bright=0.9, big=None):
    """Plain dark space: a soft vertical gradient and a fast star field."""
    cv.fill(vgrad(top, bottom))
    starfield(cv, n if n is not None else mw(28, 110), bright, big=big if big is not None else mw(1, 4))


def field(cv, inner='#24407a', outer='#060a1c', cx=0.5, cy=0.45, r=0.8, stars=0):
    """Graded emblem field for technologies and markers."""
    cv.fill(rgrad(cx, cy, r, inner, outer, 0.9))
    n = noise(cv.rng, 6, 3)
    cv.img = np.clip(cv.img * (0.92 + 0.16 * n[..., None]), 0, 1)
    if stars:
        starfield(cv, stars, 0.6, big=0)


def sun(cv, x, y, r, corona=1.0, reach=2.0, gran=0.07, edge='#e0580a', mid='#ffb03a', hot='#fff4cc',
        halo='#ff9030', gs=None, soft=1.2):
    """The Sun (or any star) seen close: limb-darkened disc with granulation and a corona glow. Returns the disc."""
    d = np.sqrt((XN - x) ** 2 + (YN - y) ** 2)
    if corona:
        cv.add(halo, np.clip(1 - (d - r) / (r * reach), 0, 1) ** 2.6 * 0.85 * corona)
        cv.add('#ffe6a6', np.clip(1 - (d - r) / (r * 0.42), 0, 1) ** 2 * 0.6 * corona)
    mu = np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1))
    t = (mu ** 0.45)[..., None]
    col = C(edge) * (1 - t) + C(mid) * t
    h = (mu ** 2.5)[..., None] * 0.6
    col = col * (1 - h) + C(hot) * h
    if gran:
        n = noise(cv.rng, gs or (34 if ICON else 80), 2)
        col = col * (1 - gran + 2 * gran * n[..., None])
    disc = ell(x, y, r, soft=soft)
    cv.over(np.clip(col, 0, 1), disc)
    return disc


def glow_pt(cv, x, y, r, col, g=3.0, s=0.9, core='#ffffff'):
    cv.glow(ell(x, y, r), col, r * g, s)
    cv.add(col, ell(x, y, r, soft=1.0))
    cv.add(core, ell(x, y, r * 0.5, soft=1.0) * 0.8)


def gbeam(cv, p0, p1, w, col='#ffc850', core='#fff6d8', g=2.5, s=1.0, soft=1.0):
    """A straight beam of light with a soft glow."""
    m = line([p0, p1], w, soft=soft)
    cv.glow(m, col, max(w * g, 0.003), 0.9 * s)
    cv.add(core, m * s)
    return m


def fade_beam(cv, p0, p1, w, col, core=None, s=1.0, g=2.5, f0=1.0, f1=0.25):
    """A beam whose strength fades from f0 at p0 to f1 at p1."""
    m = line([p0, p1], w, soft=1.0)
    L2 = (p1[0] - p0[0]) ** 2 + (p1[1] - p0[1]) ** 2 + 1e-9
    t = np.clip(((XN - p0[0]) * (p1[0] - p0[0]) + (YN - p0[1]) * (p1[1] - p0[1])) / L2, 0, 1)
    k = f0 + (f1 - f0) * t
    cv.add(col, np.clip(blur(m, max(w * g, 0.003)) * 2.2, 0, 1) * k * 0.8 * s)
    cv.add(core or lighten(col, 0.6), m * k * s)
    return m


def jet(cv, pts, w0, w1, col='#ffd8a0', core='#fff6e6', a=0.8, braids=2, waves=7.0, glow=0.03):
    """A pale braided column of plasma along pts (widths w0 -> w1)."""
    m = ribbon(pts, w0, w1, soft=1.6)
    cv.glow(m, col, glow, 0.55 * a)
    cv.add(col, m * a * 0.55)
    n = len(pts)
    for b in range(braids):
        ph = b * 2 * math.pi / max(1, braids)
        bp = []
        for i, (x, y) in enumerate(pts):
            pa, pb = pts[min(i + 1, n - 1)], pts[max(i - 1, 0)]
            dx, dy = pa[0] - pb[0], pa[1] - pb[1]
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln, dx / ln
            t = i / float(n - 1)
            off = (w0 + (w1 - w0) * t) * 0.28 * math.sin(t * waves + ph)
            bp.append((x + nx * off, y + ny * off))
        cv.add(core, ribbon(bp, w0 * 0.26, w1 * 0.26, soft=1.2) * a * 0.75)
    return m


def glitter(cv, pts, r, col='#ffe6a0', a=1.0, glow=0.5, rr=None):
    """Many tiny bright points (collectors far off): one draw call."""
    if not pts:
        return
    es = []
    for i, (x, y) in enumerate(pts):
        q = r if rr is None else rr[i]
        es.append((x, y, q, q))
    m = ells(es, soft=1.0)
    if glow:
        cv.glow(m, col, max(r * 2.5, 0.004), glow)
    cv.add(col, m * a)


def band_pts(rng, cx, cy, rx, ry, ang, n, jit=0.04, side=None, th0=0.0, th1=2 * math.pi):
    """Random points on an elliptical band; side 'front' = near half (below the centre line), 'back' = far half."""
    out = []
    for _ in range(n):
        th = th0 + (th1 - th0) * rng.random()
        s = math.sin(th)
        if side == 'front' and s < 0:
            continue
        if side == 'back' and s >= 0:
            continue
        k = 1 + (rng.random() - 0.5) * 2 * jit
        out.append(tilt_pt(cx, cy, rx * k, ry * k, ang, th))
    return out


def collector(cv, x, y, r, col='#f2d070', rot0=0.0, k=1.0, ang=0.0, spokes=True, ol=0.55, gloss=0.6, bevel=None,
              shine=0.0):
    """One hexagonal swarm collector: a shining hexagonal mirror with dark spokes and a rim."""
    pts = hexpts(x, y, r, rot0, k, ang)
    m = polys([pts])
    cv.shape(m, agrad(lighten(col, 0.35), darken(col, 0.35), 50), bevel=bevel if bevel is not None else max(0.003, r * 0.18),
             gloss=gloss, shadow=0.25, outline=ol, ow=mw(0.008, 0.004), grad=0)
    if spokes:
        cv.over(darken(col, 0.55), lines([((x, y), p) for p in pts[::2]], max(mw(0.004, 0.0015), r * 0.05)) * m * 0.55)
    if shine:
        cv.add('#ffffff', m * rgrad(x - r * 0.4, y - r * 0.4, r * 1.3, '#ffffff', '#000000')[..., 0] * shine)
    return m


def hexfield(cv, xs, ys, rs, col, rot0=0.0, k=1.0, ang=0.0, ol=0.45, bevel=0.003):
    """Many small collectors in one pass."""
    m = polys([hexpts(x, y, r, rot0, k, ang) for x, y, r in zip(xs, ys, rs)])
    cv.shape(m, agrad(lighten(col, 0.3), darken(col, 0.3), 50), bevel=bevel, gloss=0.6, shadow=0.15, outline=ol,
             ow=mw(0.007, 0.003), grad=0)
    return m


def panel_quad(p0, p1, p2, p3):
    return polys([[p0, p1, p2, p3]])


def grid_lines(p0, p1, p3, nu, nv, w):
    """Lines of a grid on the parallelogram p0 (origin), p1 (end of u), p3 (end of v)."""
    segs = []
    ux, uy = p1[0] - p0[0], p1[1] - p0[1]
    vx, vy = p3[0] - p0[0], p3[1] - p0[1]
    for i in range(1, nu):
        t = i / float(nu)
        segs.append(((p0[0] + ux * t, p0[1] + uy * t), (p0[0] + ux * t + vx, p0[1] + uy * t + vy)))
    for j in range(1, nv):
        t = j / float(nv)
        segs.append(((p0[0] + vx * t, p0[1] + vy * t), (p0[0] + vx * t + ux, p0[1] + vy * t + uy)))
    return lines(segs, w)


def craft(cv, x, y, s, col='#e8eef4', ang=0.0, panel='#2c4a9a', jetc=None):
    """A small generic spacecraft: a bus with two panel wings (a maintenance craft, a tender far off)."""
    F = rotf(x, y, ang)
    if jetc:
        cv.glow(ell(*F(-s * 0.8, 0), s * 0.3), jetc, s * 0.8, 0.8)
    wings = polys([[F(-s * 0.25, -s * 0.18), F(-s * 0.25, -s * 0.95), F(s * 0.2, -s * 0.95), F(s * 0.2, -s * 0.18)],
                   [F(-s * 0.25, s * 0.18), F(-s * 0.25, s * 0.95), F(s * 0.2, s * 0.95), F(s * 0.2, s * 0.18)]])
    cv.shape(wings, panel, bevel=0, gloss=0.4, shadow=0.15, outline=0.5, ow=mw(0.006, 0.003))
    bus = polys([[F(-s * 0.6, -s * 0.22), F(s * 0.6, -s * 0.22), F(s * 0.75, 0), F(s * 0.6, s * 0.22), F(-s * 0.6, s * 0.22)]])
    cv.shape(bus, col, bevel=max(0.003, s * 0.12), gloss=0.6, shadow=0.2, outline=0.55, ow=mw(0.006, 0.003))
    return bus


def window_frame(cv, x0, y0, x1, y1, col='#1a1e28', w=0.03, mull=(), rad=0.02):
    """A thick dark frame around an opening (x0, y0, x1, y1) and optional vertical mullions."""
    outer = rrect(x0 - w, y0 - w, x1 + w, y1 + w, rad + w)
    inner = rrect(x0, y0, x1, y1, rad)
    fm = np.clip(outer - inner, 0, 1)
    for mx in mull:
        fm = union(fm, rect(mx - w * 0.3, y0, mx + w * 0.3, y1))
    cv.shape(fm, col, bevel=w * 0.4, gloss=0.25, shadow=0.35, outline=0.6)
    return inner


def figure_sil(cv, x, base, s, col='#141820', d=1, arm=0, arm2=0, rimc=None, rimd=(-0.6, -0.6), lean=0.0):
    """A person seen against light: a dark silhouette with an optional lit rim."""
    from icons_r2_ev import fig
    m, hand = fig(x, base, s, d, arm, arm2, lean=lean)
    cv.shape(m, col, bevel=0.003, gloss=0.1, shadow=0, outline=0.4, ow=0.004)
    if rimc:
        rim(cv, m, rimc, rimd[0], rimd[1], 0.7, max(0.002, s * 0.03))
    return m, hand


# ============================================================== SCENES (written below)


def edge_of(m, w):
    """The rim of a mask (for glowing edges)."""
    return np.clip(m - np.clip((blur(m, w) - 0.55) * 4, 0, 1), 0, 1)


# ======================================================================================== DS: technologies
@reg()
def hz_tech_gossamer_structures():
    cv = Canvas(8101)
    deep(cv, '#020308', '#080c18', n=mw(22, 90))
    A, B, Cc, D = (0.11, 0.21), (0.86, 0.11), (0.91, 0.58), (0.15, 0.67)
    top = bez(A, (0.48, 0.25), B, 24)
    right = bez(B, (0.82, 0.36), Cc, 16)
    bottom = bez(Cc, (0.52, 0.51), D, 24)
    left = bez(D, (0.21, 0.43), A, 16)
    sheet = polys([top + right[1:] + bottom[1:] + left[1:]])
    f = 0.5 + 0.5 * np.sin((XN * 1.0 + YN * 0.6) * 14.0 + noise(cv.rng, 3, 2) * 3.0)
    col = agrad('#f6f8fc', '#5c6474', 40) * (0.55 + 0.6 * f[..., None])
    cv.shape(sheet, np.clip(col, 0, 1), bevel=0, gloss=0, shadow=0, outline=0.6, ow=mw(0.009, 0.004), grad=0)
    sx, sy = 0.78, 0.19
    cv.add('#ffe2a0', sheet * rmask(sx, sy, 0.45) ** 1.5 * 0.95)
    cv.add('#ffffff', edge_of(sheet, 0.006) * 0.35)
    sunstar(cv, sx, sy, mw(0.024, 0.01), col='#fffaf0', glow='#ffd060', spikes=4, slen=mw(0.22, 0.12),
            sw=mw(0.009, 0.003), halo=5, strength=1.0, rot0=20)
    cx, cy = 0.50, 0.85
    mid = (0.25 * Cc[0] + 0.5 * 0.52 + 0.25 * D[0], 0.25 * Cc[1] + 0.5 * 0.51 + 0.25 * D[1])
    cv.add('#c8d0dc', lines([(D, (cx, cy)), (Cc, (cx, cy)), (mid, (cx, cy))], mw(0.006, 0.002)) * 0.75)
    craft(cv, cx, cy, mw(0.055, 0.04), col='#f0c860', panel='#2a4a9a')
    return fin(cv, 'azure')


@reg()
def hz_tech_interplanetary_power_beaming():
    cv = Canvas(8102)
    deep(cv, '#020308', '#06101e', n=mw(20, 80))
    sun(cv, 0.0, 1.0, 0.27, corona=1.1, reach=1.5)
    orb(cv, 0.80, 0.21, 0.10, '#a8c4e4', light=(-0.75, 0.55, 0.35), atmo='#cfe6ff')
    rx, ry = 0.665, 0.355
    gbeam(cv, (0.36, 0.64), (rx, ry), mw(0.017, 0.006), col='#ffb830', core='#fff2c0', g=2.0)
    rm = rot(ell(rx, ry, 0.075, 0.042), -45, rx, ry)
    cv.shape(rm, '#9ab8d8', bevel=0.012, gloss=0.6, shadow=0.25, outline=0.6)
    cv.over('#3a5a84', rot(ell(rx, ry, 0.05, 0.026), -45, rx, ry) * 0.8)
    cv.glow(ell(rx, ry, 0.02), '#ffd060', 0.04, 0.9)
    bowl(cv, 0.30, 0.70, 0.15, k=0.55, ang=-45, col='#f0e8d8', back='#5a4a34', axis=(-0.6, 0.6), light=(-0.2, 0.7))
    cv.glow(ell(0.36, 0.64, 0.015), '#ffd060', 0.03, 0.9)
    return fin(cv, 'azure')


@reg()
def hz_tech_swarm_orchestration():
    cv = Canvas(8103)
    field(cv, '#1c3270', '#050a1e', 0.5, 0.5, 0.75)
    cx, cy = 0.5, 0.5
    orbits = [(0.165, 0.12, 25), (0.255, 0.185, -30), (0.37, 0.275, 62)]
    om = Z()
    for (rx, ry, a) in orbits:
        om = union(om, oring(cx, cy, rx, ry, a, mw(0.007, 0.0025)))
    cv.add('#9fc0ff', om * 0.8)
    sun(cv, cx, cy, 0.085, corona=1.3, reach=2.4, gran=0.05)
    rng = cv.rng
    pts = []
    for (rx, ry, a), n in zip(orbits, (6, 9, 12)):
        th0 = rng.random() * 6.28
        for i in range(n):
            th = th0 + 2 * math.pi * i / n + (rng.random() - 0.5) * 0.25
            pts.append(tilt_pt(cx, cy, rx, ry, a, th))
    glitter(cv, pts, mw(0.017, 0.007), '#ffffff', a=1.0, glow=0.6)
    return fin(cv, 'azure')


@reg()
def hz_tech_stellar_husbandry():
    cv = Canvas(8104)
    field(cv, '#2a1606', '#040202', 0.5, 0.5, 0.7)
    cx, cy, r = 0.5, 0.5, 0.15
    R = 0.335
    cv.add('#e0a040', ring(cx, cy, R, R, mw(0.008, 0.003)) * 0.55)
    sun(cv, cx, cy, r, corona=0.9, reach=1.3)
    j1 = bez((cx, cy - r * 0.92), (cx + 0.02, cy - 0.31), (cx + 0.20, cy - 0.27), 24)
    j2 = bez((cx, cy + r * 0.92), (cx - 0.02, cy + 0.31), (cx - 0.20, cy + 0.27), 24)
    for j in (j1, j2):
        jet(cv, j, mw(0.055, 0.03), mw(0.024, 0.012), col='#ffe2b4', core='#fffaf0', a=0.95, braids=2, waves=8)
    pts = [(cx + R * math.cos(t), cy + R * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False) + 0.3]
    sm = polys([hexpts(x, y, mw(0.024, 0.01)) for x, y in pts])
    cv.shape(sm, '#f0c050', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.6, ow=mw(0.007, 0.003))
    return fin(cv, 'azure')


# ======================================================================================== DS: ordinary buildings
@reg()
def hz_film_deposition_mill():
    cv = Canvas(8105)
    deep(cv, '#03050a', '#0b1220', n=mw(20, 80))
    cv.add('#ffd890', rmask(0.02, 0.02, 0.7) ** 2 * 0.25)
    xl, xr, yt, yb = 0.14, 0.82, 0.13, 0.55
    dx, dy = 0.07, -0.06
    w = mw(0.009, 0.004)
    bm = union(girder((xl + dx, yt + dy), (xr + dx, yt + dy), 0.02, w, 8), lines([((xr + dx, yt + dy), (xr + dx, yb + dy))], w))
    cv.shape(bm, '#4a5262', bevel=0, shadow=0.1, outline=0.45, ow=0.004)
    d = drum(cv, 0.47, 0.33, 0.10, 0.46, 0.035, 0, '#c4ccd8', capcol='#4a5260')
    cv.add('#ffffff', d['side'] * np.clip(1 - np.abs(YN - 0.285) / 0.022, 0, 1) * 0.7)
    cv.mul(d['side'] * np.clip((YN - 0.36) / 0.06, 0, 1), 0.35)
    cv.shape(ell(0.70, 0.33, 0.016, 0.03), '#8a92a0', bevel=0.004, gloss=0.5, shadow=0, outline=0.5)
    q = polys([[(0.25, 0.41), (0.70, 0.41), (0.95, 0.95), (0.0, 0.95)]])
    wave = 0.5 + 0.5 * np.sin((YN - 0.41) * 40 - (XN - 0.5) * 3)
    fcol = vgrad('#eef2f8', '#7a8698', 0.41, 0.95) * (0.72 + 0.38 * wave[..., None])
    cv.shape(q, np.clip(fcol, 0, 1), bevel=0, gloss=0, shadow=0.3, outline=0.55, grad=0, ow=mw(0.01, 0.004))
    cv.add('#fff4d0', q * np.clip(1 - np.abs(YN - 0.66 - (XN - 0.5) * 0.12) / 0.05, 0, 1) * 0.55)
    fm = union(girder((xl, yt), (xr, yt), 0.025, w * 1.3, 8), girder((xl, yb), (xr, yb), -0.025, w * 1.3, 8),
               lines([((xl, yt), (xl, yb)), ((xr, yt), (xr, yb)), ((xl, yt), (xl + dx, yt + dy)), ((xr, yt), (xr + dx, yt + dy))], w * 1.3))
    cv.shape(fm, '#9aa6b8', bevel=0, shadow=0.3, outline=0.6, ow=mw(0.008, 0.004))
    for (x, y) in ((xl, yt), (xr, yt), (xl, yb), (xr, yb)):
        cv.glow(ell(x, y, 0.012), '#ffcf70', 0.025, 0.9)
    return fin(cv, 'steel')


@reg()
def hz_gossamer_radiator_array():
    cv = Canvas(8106)
    deep(cv, '#030407', '#0a0c14', n=mw(18, 80))
    px, py = 0.34, 0.66
    fans = []
    for a in (98, 76, 54, 32, 10):
        a0, a1 = math.radians(a - 9.5), math.radians(a + 9.5)
        r0, r1 = 0.09, 0.56
        fm = polys([[(px + r0 * math.cos(a0), py - r0 * math.sin(a0)), (px + r1 * math.cos(a0), py - r1 * math.sin(a0)),
                     (px + r1 * 1.02 * math.cos((a0 + a1) / 2), py - r1 * 1.02 * math.sin((a0 + a1) / 2)),
                     (px + r1 * math.cos(a1), py - r1 * math.sin(a1)), (px + r0 * math.cos(a1), py - r0 * math.sin(a1))]])
        fans.append(fm)
    for i, fm in enumerate(fans):
        cv.shape(fm, agrad('#3a3c42', '#141518', 35), bevel=0, gloss=0, shadow=0.35, outline=0.6, grad=0, ow=mw(0.008, 0.004))
        ribs = Z()
        for t in (0.35, 0.6, 0.85):
            ribs = union(ribs, ring(px, py, 0.09 + 0.47 * t, 0.09 + 0.47 * t, mw(0.006, 0.002)))
        cv.mul(ribs * fm, 0.4)
        e = edge_of(fm, mw(0.014, 0.006))
        cv.add('#ff4a20', blur(e, mw(0.008, 0.004)) * 0.9)
        cv.add('#ff9a60', e * 0.4)
    K.ring_station(cv, px, py, 0.40, tilt=-12, col='#c8d0dc')
    return fin(cv, 'steel')


@reg()
def hz_sunward_beam_station():
    cv = Canvas(8107)
    deep(cv, '#050302', '#0c0604', n=mw(14, 60))
    sun(cv, 0.08, 0.10, 0.30, corona=1.3, reach=1.4)
    cx, cy, ang, k = 0.50, 0.56, -38, 0.42
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    cv.shape(line([(0.30, 0.36), (cx, cy)], mw(0.03, 0.012)), '#6a5a48', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.55)
    cv.shape(rrect(0.22, 0.29, 0.36, 0.40, 0.02), '#8a7a60', bevel=0.01, gloss=0.4, shadow=0.3, outline=0.6)
    pm = polys([hexpts(cx, cy, 0.31, 0.0, k, ang)])
    cv.shape(pm, agrad('#4a3a24', '#140e08', 40), bevel=0.006, gloss=0.3, shadow=0.4, outline=0.65)
    tl = []
    for i in range(-4, 5):
        for j in range(-4, 5):
            u, v = i * 0.062 + (j % 2) * 0.031, j * 0.054
            if math.hypot(u, v) > 0.25:
                continue
            x, y = cx + u * ca + v * k * sa, cy - u * sa + v * k * ca
            tl.append(hexpts(x, y, 0.024, 0.0, k, ang))
    tm = polys(tl) * pm
    cv.over('#c89a3a', tm * 0.9)
    cv.add('#ffd878', tm * rmask(cx, cy, 0.3) * 0.6)
    cv.add('#fff0c0', edge_of(pm, mw(0.01, 0.005)) * rmask(0.2, 0.2, 0.7) * 0.9)
    gbeam(cv, (cx + 0.02, cy + 0.02), (1.05, 1.05), mw(0.02, 0.008), col='#ffbe40', core='#fff6d0', g=2.2)
    cv.glow(ell(cx + 0.02, cy + 0.02, 0.03), '#ffe090', 0.05, 0.9)
    return fin(cv, 'copper')


@reg()
def hz_far_orbit_beam_terminal():
    cv = Canvas(8108)
    deep(cv, '#02040c', '#0a1430', n=mw(24, 90))
    K.planet(cv, 0.80, 0.80, 0.12, 'saturn', light=(-0.7, -0.5))
    cx, cy, ang = 0.42, 0.47, 28
    fade_beam(cv, (-0.05, -0.02), (cx, cy), mw(0.012, 0.005), '#ffc040', s=1.0, f0=0.35, f1=1.0)
    face = rot(ell(cx, cy, 0.31, 0.16), ang, cx, cy)
    cv.shape(shift(face, 0.02, 0.03), '#3a2414', bevel=0.01, gloss=0.2, shadow=0.3, outline=0.55)
    cv.over('#0a1428', face * 0.7)
    P = rotf(cx, cy, ang)
    mesh = Z()
    for f in (0.35, 0.62, 0.86):
        mesh = union(mesh, rot(ring(cx, cy, 0.31 * f, 0.16 * f, mw(0.006, 0.0025)), ang, cx, cy))
    for t in range(12):
        th = math.radians(t * 30)
        mesh = union(mesh, line([P(0.31 * 0.12 * math.cos(th), 0.16 * 0.12 * math.sin(th)),
                                 P(0.31 * math.cos(th), 0.16 * math.sin(th))], mw(0.006, 0.0025)))
    cv.add('#e08a50', mesh * face * 0.85)
    cv.shape(rot(ring(cx, cy, 0.31, 0.16, mw(0.022, 0.01)), ang, cx, cy), '#d07a40', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.6)
    cv.glow(ell(cx, cy, 0.03), '#ffd060', 0.06, 1.0)
    cv.shape(ell(cx, cy, 0.024), '#f8d070', bevel=0.008, gloss=0.8, shadow=0, outline=0.5)
    return fin(cv, 'copper')


@reg()
def hz_conjunction_assessment_center():
    cv = Canvas(8109)
    cv.fill(vgrad('#222a36', '#0a0d14'))
    cv.shape(rrect(0.09, 0.11, 0.91, 0.80, 0.05), '#5a6474', bevel=0.02, gloss=0.4, shadow=0.4, outline=0.6)
    scr = rrect(0.14, 0.16, 0.86, 0.75, 0.03)
    cv.shape(scr, rgrad(0.5, 0.45, 0.5, '#0e1c2a', '#02060a'), bevel=0.01, depth=-1, gloss=0.2, shadow=0, outline=0.6, grad=0)
    gr = lines([((x, 0.16), (x, 0.75)) for x in np.arange(0.20, 0.86, 0.08)] + [((0.14, y), (0.86, y)) for y in np.arange(0.22, 0.75, 0.08)],
               mw(0.004, 0.0015))
    cv.add('#2a5070', gr * scr * 0.5)
    o1 = (0.40, 0.62, 0.40, 0.25, 14)
    o2 = (0.60, 0.60, 0.36, 0.22, -24)
    m1 = oring(*o1, w=mw(0.011, 0.004))
    m2 = oring(*o2, w=mw(0.011, 0.004))
    cv.add('#e8f0ff', np.clip(m1 + m2, 0, 1) * scr * 0.95)
    p1 = ellpts(*o1, n=360)
    p2 = ellpts(*o2, n=360)
    best = None
    for (x, y) in p1:
        if not (0.2 < x < 0.8 and 0.2 < y < 0.55):
            continue
        for (u, v) in p2[::2]:
            d2 = (x - u) ** 2 + (y - v) ** 2
            if best is None or d2 < best[0]:
                best = (d2, (x + u) / 2, (y + v) / 2)
    ix, iy = best[1], best[2]
    cv.glow(ell(ix, iy, 0.05), '#ff2a20', 0.05, 0.9)
    cv.shape(ring(ix, iy, 0.065, 0.065, mw(0.016, 0.006)), '#ff3a2a', bevel=0.004, gloss=0.5, shadow=0, outline=0.4)
    cv.add('#ff6a50', ring(ix, iy, 0.10, 0.10, mw(0.007, 0.003)) * 0.6)
    for (pts, k) in ((p1, -1), (p2, 1)):
        j = min(range(len(pts)), key=lambda i: (pts[i][0] - ix) ** 2 + (pts[i][1] - iy) ** 2)
        x, y = pts[(j + k * 22) % len(pts)]
        glow_pt(cv, x, y, mw(0.016, 0.007), '#9fd8ff', g=2.5, s=0.9)
    cv.shape(rrect(0.30, 0.80, 0.70, 0.88, 0.02), '#3a4250', bevel=0.01, gloss=0.3, shadow=0.3, outline=0.6)
    for i in range(5):
        cv.add(['#40d070', '#ffcf40', '#40d070', '#40a0ff', '#40d070'][i], ell(0.36 + i * 0.07, 0.84, 0.010, soft=1.0) * 0.9)
    return fin(cv, 'steel')


@reg()
def hz_collector_tending_yard():
    cv = Canvas(8110)
    deep(cv, '#03050a', '#0c1220', n=mw(18, 80))
    w = mw(0.01, 0.004)
    fm = union(girder((0.13, 0.13), (0.87, 0.13), 0.03, w, 8), girder((0.13, 0.87), (0.87, 0.87), -0.03, w, 8),
               girder((0.13, 0.13), (0.13, 0.87), -0.03, w, 8), girder((0.87, 0.13), (0.87, 0.87), 0.03, w, 8))
    cv.shape(fm, '#5a6474', bevel=0, shadow=0.2, outline=0.5, ow=0.004)
    for (x, y) in ((0.13, 0.13), (0.87, 0.13), (0.87, 0.87)):
        cv.glow(ell(x, y, 0.014), '#ffa040', 0.03, 0.9)
    hx, hy, hr = 0.56, 0.44, 0.27
    pts = hexpts(hx, hy, hr, 0.0, 0.92, 8)
    hm = polys([pts])
    tear = polys([[(0.62, 0.10), (0.66, 0.24), (0.61, 0.29), (0.70, 0.36), (0.66, 0.41), (0.80, 0.44), (0.95, 0.30), (0.92, 0.10)]])
    hm = sub(hm, tear)
    cv.shape(hm, agrad('#fff2b8', '#9a7428', 45), bevel=0.01, gloss=0.6, shadow=0.35, outline=0.6)
    cv.over('#6a5020', lines([((hx, hy), p) for p in pts], mw(0.008, 0.003)) * hm * 0.5)
    te = np.clip(blur(tear, 0.004) * 3, 0, 1) * hm
    cv.add('#ffffff', te * 0.7)
    cv.add('#fff8e0', hm * rmask(hx - 0.1, hy - 0.1, 0.25) * 0.35)
    bx, by = 0.24, 0.72
    cv.shape(rrect(bx - 0.11, by - 0.08, bx + 0.11, by + 0.08, 0.035), '#f08a2a', bevel=0.02, gloss=0.6, shadow=0.35, outline=0.6)
    cv.shape(rect(bx - 0.11, by + 0.02, bx + 0.11, by + 0.04), '#2a2e36', bevel=0.004, shadow=0, outline=0.3)
    cv.glow(ell(bx + 0.05, by - 0.03, 0.016), '#7fe0ff', 0.03, 0.9)
    cv.add('#e8fbff', ell(bx + 0.05, by - 0.03, 0.012, soft=1.0))
    c1, c2 = pts[3], pts[2]
    arm = lines([((bx - 0.06, by - 0.07), (0.20, 0.44)), ((0.20, 0.44), (c1[0] + 0.01, c1[1])),
                 ((bx + 0.07, by - 0.07), (0.40, 0.68)), ((0.40, 0.68), (c2[0] - 0.01, c2[1] + 0.02))], mw(0.022, 0.009))
    cv.shape(arm, '#b8c0cc', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.6)
    for (x, y) in ((0.20, 0.44), (0.40, 0.68)):
        cv.shape(ell(x, y, 0.02), '#f08a2a', bevel=0.006, gloss=0.5, shadow=0, outline=0.5)
    for (x, y) in (c1, c2):
        cv.shape(ell(x, y, 0.024), '#3a404c', bevel=0.006, gloss=0.4, shadow=0, outline=0.55)
    return fin(cv, 'steel')


@reg()
def hz_lifted_hydrogen_depot():
    cv = Canvas(8111)
    deep(cv, '#06040a', '#0c0a14', n=mw(16, 70))
    cv.add('#ff8a30', rmask(0.66, 0.48, 0.75) ** 1.8 * 0.5)
    tm = girder((0.04, 0.82), (0.96, 0.28), 0.045, mw(0.013, 0.005), 12)
    cv.shape(tm, '#8a94a4', bevel=0, shadow=0.3, outline=0.6, ow=0.005)
    for i, (x, y, r) in enumerate(((0.23, 0.63, 0.15), (0.51, 0.47, 0.165), (0.78, 0.32, 0.14))):
        disc, lam = orb(cv, x, y, r, '#f4f6fa', light=(-0.6, -0.6, 0.55), amb=0.34, gamma=0.7)
        n = noise(cv.rng, 26 if ICON else 60, 3)
        frost = disc * np.clip((n - 0.48) * 4, 0, 1) * np.clip(1.0 - lam, 0, 1)
        cv.over('#f8fcff', frost * 0.7)
        cv.add('#cfe8ff', frost * 0.25)
        cv.add('#ff9a50', np.clip(disc - shift(disc, -0.012, 0.0), 0, 1) * 0.8)
        band_ = rect(x - r * 0.12, y - r, x + r * 0.12, y + r) * disc
        cv.shape(band_, '#5a6270', bevel=0.004, gloss=0.4, shadow=0, outline=0.5)
        cv.add('#ffd080', ell(x, y + r * 0.55, r * 0.05, soft=1.0) * 0.9)
    return fin(cv, 'steel')


@reg()
def hz_helioseismology_station():
    cv = Canvas(8112)
    deep(cv, '#030202', '#080404', n=mw(12, 60))
    cx, cy, r = 0.47, 0.46, 0.35
    disc = sun(cv, cx, cy, r, corona=0.8, reach=0.55, gran=0.03)
    d = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2) / r
    ripple = 0.5 + 0.5 * np.cos(d * 2 * math.pi * 5.0)
    cv.img = cv.img * (1 - (disc * 0.42 * (1 - ripple) * np.clip(1.15 - d, 0, 1))[..., None])
    cv.add('#fff4c0', disc * ripple ** 5 * 0.5 * np.clip(1.1 - d, 0, 1))
    cv.add('#ffffff', ell(cx, cy, r * 0.08, soft=2.0) * 0.8)
    x, y = 0.80, 0.83
    F = rotf(x, y, 40)
    tube = polys([[F(-0.05, -0.028), F(0.10, -0.028), F(0.10, 0.028), F(-0.05, 0.028)]])
    wings = polys([[F(-0.03, -0.03), F(-0.03, -0.12), F(0.03, -0.12), F(0.03, -0.03)], [F(-0.03, 0.03), F(-0.03, 0.12), F(0.03, 0.12), F(0.03, 0.03)]])
    cv.shape(wings, '#2a3a6a', bevel=0, gloss=0.4, shadow=0.2, outline=0.6)
    cv.shape(tube, '#e8e4dc', bevel=0.01, gloss=0.6, shadow=0.3, outline=0.6)
    cv.shape(ell(*F(0.10, 0), 0.022), '#3a3028', bevel=0.004, gloss=0.6, shadow=0, outline=0.5)
    return fin(cv, 'steel')


@reg()
def hz_kept_sun():
    cv = Canvas(8113)
    field(cv, '#1c2e6c', '#04081c', 0.5, 0.5, 0.72)
    cx, cy = 0.5, 0.5
    sun(cv, cx, cy, 0.205, corona=1.0, reach=0.9)
    cl = Z()
    for a in (45, 135, 225, 315):
        t = math.radians(a)
        ux, uy = math.cos(t), math.sin(t)
        nx, ny = -uy, ux
        p0 = (cx + ux * 0.33, cy + uy * 0.33)
        cl = union(cl, polys([[(p0[0] + nx * 0.045, p0[1] + ny * 0.045), (cx + ux * 0.18, cy + uy * 0.18),
                               (p0[0] - nx * 0.045, p0[1] - ny * 0.045)]]))
    cv.shape(cl, '#f2c64e', bevel=0.012, gloss=0.7, shadow=0.35, outline=0.6)
    rb = ring(cx, cy, 0.335, 0.335, 0.07)
    cv.shape(rb, agrad('#ffe48a', '#a06a14', 50), bevel=0.02, depth=1.3, gloss=0.7, shadow=0.4, outline=0.6, grad=0)
    gems = [(cx + 0.335 * math.cos(t), cy + 0.335 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 18, endpoint=False) + 0.17]
    gm = polys([hexpts(x, y, mw(0.022, 0.01), t) for (x, y), t in zip(gems, np.linspace(0, 2, 18))])
    cv.shape(gm, '#e8f4ff', bevel=0.004, gloss=0.9, shadow=0, outline=0.5, ow=mw(0.006, 0.003))
    cv.add('#bfe0ff', gm * 0.25)
    glint(cv, 0.265, 0.268, mw(0.07, 0.03), '#ffffff', 0.95)
    return fin(cv, 'gold')


# ======================================================================================== DS: units
@reg()
def hz_swarm_rigger():
    cv = Canvas(8114)
    deep(cv, '#02030a', '#0a0e1c', n=mw(18, 80))
    hx, hy, hr = 0.50, 0.50, 0.27
    pts = hexpts(hx, hy, hr, 0.0, 0.78, 12)
    m = polys([pts])
    cv.shape(m, agrad('#ffffff', '#6a7688', 40), bevel=0.006, gloss=0.8, shadow=0.3, outline=0.6)
    cv.add('#fff0c8', m * rmask(hx - 0.08, hy - 0.08, 0.22) ** 1.5 * 0.7)
    cv.over('#8a94a6', lines([((hx, hy), p) for p in pts], mw(0.006, 0.0025)) * m * 0.35)
    p0, p1 = pts[0], pts[1]
    roll = line([p0, p1], mw(0.05, 0.02))
    cv.shape(roll, '#c8d0dc', bevel=0.012, depth=1.5, gloss=0.7, shadow=0.3, outline=0.6)
    for i in (2, 4, 5):
        px, py = pts[i]
        dx, dy = px - hx, py - hy
        ln = math.hypot(dx, dy)
        ux, uy = dx / ln, dy / ln
        bx, by = px + ux * 0.10, py + uy * 0.10
        nx, ny = -uy, ux
        arms = lines([((bx, by), (px + nx * 0.035, py + ny * 0.035)), ((bx, by), (px - nx * 0.035, py - ny * 0.035))], mw(0.014, 0.006))
        cv.shape(arms, '#b8c2ce', bevel=0.004, gloss=0.5, shadow=0.2, outline=0.6)
        cv.glow(ell(bx + ux * 0.06, by + uy * 0.06, 0.02), '#7fd8ff', 0.035, 0.8)
        cv.shape(rrect(bx - 0.058, by - 0.044, bx + 0.058, by + 0.044, 0.018), '#f08a2a', bevel=0.014, gloss=0.6, shadow=0.3, outline=0.6)
        cv.add('#e8fbff', ell(bx + ux * 0.02, by + uy * 0.02, 0.012, soft=1.0))
    glint(cv, hx - 0.10, hy - 0.06, mw(0.05, 0.03), '#ffffff', 0.9)
    return fin(cv, 'jade')


@reg()
def hz_collector_kit_freighter():
    cv = Canvas(8115)
    deep(cv, '#02030a', '#0a0c18', n=mw(18, 80))
    sun(cv, 0.84, 0.15, 0.05, corona=1.4, reach=3.0, gran=0)
    ang = 8
    F = rotf(0.47, 0.64, ang)
    cv.glow(ell(*F(-0.40, 0.0), 0.03), '#9fd0ff', 0.05, 0.9)
    eng = polys([[F(-0.40, -0.05), F(-0.30, -0.06), F(-0.30, 0.07), F(-0.40, 0.06)]])
    cv.shape(eng, '#5a6270', bevel=0.008, gloss=0.4, shadow=0.3, outline=0.6)
    spine = polys([[F(-0.31, -0.035), F(0.27, -0.035), F(0.27, 0.06), F(-0.31, 0.06)]])
    cv.shape(spine, '#9aa4b2', bevel=0.012, gloss=0.5, shadow=0.35, outline=0.6)
    cab = polys([[F(0.25, -0.09), F(0.37, -0.07), F(0.42, 0.01), F(0.37, 0.065), F(0.25, 0.065)]])
    cv.shape(cab, '#c8d0da', bevel=0.014, gloss=0.6, shadow=0.3, outline=0.6)
    cv.add('#bfe8ff', polys([[F(0.33, -0.065), F(0.38, -0.05), F(0.40, 0.0), F(0.33, 0.0)]]) * 0.8)
    for i in range(6):
        c = F(-0.03, -0.075 - i * 0.034)
        pm = polys([hexpts(c[0], c[1], 0.235, 0.0, 0.2, ang)])
        cv.shape(pm, agrad('#ffe9a0', '#a87a20', 30), bevel=0.004, gloss=0.6, shadow=0.25, outline=0.6)
    st = lines([(F(-0.15, -0.27), F(-0.15, -0.03)), (F(0.09, -0.27), F(0.09, -0.03))], mw(0.016, 0.006))
    cv.shape(st, '#2a2e36', bevel=0.003, gloss=0.3, shadow=0, outline=0.4)
    cv.add('#fff0c0', polys([hexpts(*F(-0.03, -0.245), 0.235, 0.0, 0.2, ang)]) * 0.3)
    return fin(cv, 'jade')


# ======================================================================================== DS: wonders and projects
def foundry_emblem(cv, cx, cy, s, col='#f2c64e', steel='#aab4c2'):
    """The emblem of the Foundry: a Sun ringed by hexagonal collectors above an anvil."""
    sun(cv, cx, cy - s * 0.18, s * 0.22, corona=0.8, reach=0.8, gran=0.04)
    pts = [(cx + s * 0.40 * math.cos(t), cy - s * 0.18 + s * 0.40 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 10, endpoint=False) - math.pi / 2]
    cv.add(col, ring(cx, cy - s * 0.18, s * 0.40, s * 0.40, max(0.003, s * 0.02)) * 0.5)
    hm = polys([hexpts(x, y, s * 0.075, math.pi / 6) for x, y in pts])
    cv.shape(hm, agrad(lighten(col, 0.3), darken(col, 0.3), 50), bevel=max(0.003, s * 0.02), gloss=0.7, shadow=0.25, outline=0.6,
             ow=mw(0.007, 0.003), grad=0)
    ay = cy + s * 0.50
    anvil = polys([[(cx - s * 0.50, ay - s * 0.12), (cx + s * 0.36, ay - s * 0.12), (cx + s * 0.30, ay - s * 0.02),
                    (cx + s * 0.12, ay + 0.0), (cx + s * 0.14, ay + s * 0.10), (cx + s * 0.28, ay + s * 0.18),
                    (cx - s * 0.28, ay + s * 0.18), (cx - s * 0.14, ay + s * 0.10), (cx - s * 0.12, ay), (cx - s * 0.30, ay - s * 0.04)]])
    cv.shape(anvil, agrad(lighten(steel, 0.25), darken(steel, 0.45), 60), bevel=max(0.004, s * 0.035), gloss=0.7, shadow=0.35,
             outline=0.6, grad=0)


@reg(splash=True)
def hz_swarm_foundry():
    cv = Canvas(8201)
    if ICON:
        cv.fill(rgrad(0.52, 0.42, 0.75, '#30343e', '#07080b'))
        cv.add('#ffcf70', rmask(0.54, 0.36, 0.45) ** 2 * 0.25)
        foundry_emblem(cv, 0.55, 0.52, 0.56)
        return fin(cv, 'silver', 'silver')
    vx, vy, re = 0.66, 0.40, 0.15
    rho = np.sqrt((XN - vx) ** 2 + (YN - vy) ** 2)
    zf = np.clip(re / np.maximum(rho, 1e-3), 0, 1)
    an = np.arctan2(YN - vy, XN - vx)
    wall = full3('#0b0d12') * (1 - zf[..., None] ** 0.6) + C('#9a8a70') * zf[..., None] ** 0.6
    pan = 0.85 + 0.15 * (np.cos(an * 24) > 0.9)
    cv.fill(np.clip(wall * pan[..., None], 0, 1))
    ribs = Z()
    r = re * 1.25
    while r < 1.8:
        ribs = union(ribs, ring(vx, vy, r, r, 0.004 + r * 0.03))
        r *= 1.33
    cv.mul(ribs, 0.55)
    cv.add('#ffd8a0', np.clip(ribs - shift(ribs, 0.0, 0.004), 0, 1) * zf * 0.8)
    seams = Z()
    for k in range(24):
        a = 2 * math.pi * k / 24
        seams = union(seams, line([(vx + re * math.cos(a), vy + re * math.sin(a)), (vx + 1.9 * math.cos(a), vy + 1.9 * math.sin(a))], 0.003))
    cv.mul(seams * (rho > re), 0.35)
    # the open end: the blazing Sun, already dotted with collectors
    end = ell(vx, vy, re)
    cv.over('#020206', end)
    sun(cv, vx + 0.02, vy + 0.01, 0.075, corona=1.4, reach=2.2)
    pts = band_pts(cv.rng, vx + 0.02, vy + 0.01, 0.12, 0.05, -10, 260, jit=0.25)
    glitter(cv, pts, 0.0022, '#ffe8b0', a=0.9, glow=0.3)
    cv.add('#fff0c0', blur(ring(vx, vy, re, re, 0.01), 0.02) * 0.8)
    # rows of rolling mills on the floor and the ceiling, sheets of film streaming toward the end
    for side, a0 in (('floor', 90.0), ('ceil', 270.0)):
        for zi, z in enumerate((0.95, 0.62, 0.42, 0.30)):
            rr_ = re / z
            for da in (-22, 0, 22):
                a = math.radians(a0 + da * (1.0 if side == 'floor' else 0.8))
                x, y = vx + rr_ * math.cos(a), vy + rr_ * math.sin(a)
                s = rr_ * 0.16
                if side == 'floor':
                    box = rect(x - s, y - s * 0.9, x + s, y)
                else:
                    box = rect(x - s, y, x + s, y + s * 0.9)
                cv.shape(box, mix('#2a2e36', '#8a8478', min(1.0, z * 0.9)), bevel=s * 0.15, gloss=0.3, shadow=0.3, outline=0.6)
                cv.shape(ell(x, y - s * 0.45 if side == 'floor' else y + s * 0.45, s * 0.9, s * 0.18), '#c8ccd2', bevel=s * 0.08, gloss=0.6,
                         shadow=0, outline=0.5)
    sheets = []
    for (a, w, near) in ((100, 0.20, 1.6), (72, 0.14, 1.3), (250, 0.18, 1.5), (290, 0.12, 1.2), (160, 0.10, 1.1)):
        t = math.radians(a)
        ux, uy = math.cos(t), math.sin(t)
        nx, ny = -uy, ux
        p0 = (vx + ux * near, vy + uy * near)
        q = polys([[(p0[0] + nx * w, p0[1] + ny * w), (p0[0] - nx * w, p0[1] - ny * w),
                    (vx + ux * re * 1.05 - nx * w * 0.09, vy + uy * re * 1.05 - ny * w * 0.09),
                    (vx + ux * re * 1.05 + nx * w * 0.09, vy + uy * re * 1.05 + ny * w * 0.09)]])
        sheets.append(q)
    for q in sheets:
        wave = 0.5 + 0.5 * np.sin(rho * 60.0)
        col = np.clip(full3('#d8dee8') * (0.55 + 0.5 * wave[..., None]) * (0.5 + 0.7 * zf[..., None]), 0, 1)
        cv.over(col, q * 0.72)
        cv.add('#fff4d8', q * zf ** 1.5 * 0.5)
    # the gallery in the foreground with engineers in light suits, under the emblem
    cv.mul(np.clip((XN - 0.05) / -0.3, 0, 1) * np.clip((YN - 0.3) / 0.7, 0, 1), 0.5)
    cv.shape(rect(XMIN - 0.1, 0.84, 0.46, 1.1), vgrad('#2a2c32', '#121316', 0.84, 1.0), bevel=0.006, gloss=0.3, shadow=0.4, outline=0.6)
    rail = union(rect(XMIN - 0.1, 0.735, 0.46, 0.75), lines([((x, 0.74), (x, 0.85)) for x in np.arange(-0.22, 0.47, 0.085)], 0.007))
    cv.shape(rail, '#5a5e66', bevel=0.003, gloss=0.5, shadow=0.3, outline=0.55)
    lit = ('#ffd8a0', 0.8, -0.3, 0.5)
    for (x, s, d, arm) in ((-0.14, 0.24, 1, 20), (-0.02, 0.26, 1, (80, 120)), (0.13, 0.25, 1, 10), (0.30, 0.23, -1, 15)):
        person(cv, x, 0.86, s, '#e8ecf0', skin='#d8a078', d=d, arm=arm, arm2=10, hat='hair', hatc='#2a1e14', lit=lit, sh=0.3)
    cv.shape(ell(0.02, 0.24, 0.17), rgrad(0.0, 0.2, 0.2, '#3a3e48', '#14161a'), bevel=0.012, gloss=0.4, shadow=0.5, outline=0.6)
    cv.shape(ring(0.02, 0.24, 0.17, 0.17, 0.016), '#c8a050', bevel=0.006, gloss=0.6, shadow=0, outline=0.5)
    foundry_emblem(cv, 0.02, 0.255, 0.24)
    return fin(cv, 'silver', 'silver')


@reg(splash=True)
def hz_heliocentric_power_grid():
    cv = Canvas(8202)
    if ICON:
        deep(cv, '#020203', '#08070a', n=mw(18, 60))
        cx, cy = 0.54, 0.54
        cv.add('#f0c050', ring(cx, cy, 0.175, 0.175, 0.006) * 0.55)
        far = []
        for k, a in enumerate((0, 45, 90, 135, 180, 270, 315)):
            t = math.radians(a + 10)
            n_ = (cx + 0.175 * math.cos(t), cy + 0.175 * math.sin(t))
            rr_ = 0.38 + 0.05 * (k % 2)
            f_ = (cx + rr_ * math.cos(t + 0.12), cy + rr_ * math.sin(t + 0.12))
            fade_beam(cv, n_, f_, 0.010, '#ffbe40', s=1.0, f0=1.0, f1=0.6)
            far.append(f_)
        sun(cv, cx, cy, 0.07, corona=1.3, reach=2.0, gran=0.04)
        for k in range(8):
            t = math.radians(k * 45 + 10)
            glow_pt(cv, cx + 0.175 * math.cos(t), cy + 0.175 * math.sin(t), 0.022, '#ffd060', g=1.6, s=0.8)
        for (x, y) in far:
            glow_pt(cv, x, y, 0.017, '#fff4e0', g=2.0, s=0.7)
        return fin(cv, 'gold', 'gold')
    # the view through the tinted windows
    cv.fill(vgrad('#04050c', '#0a0e22'))
    starfield(cv, 90, 0.7, big=3)
    sun(cv, -0.42, 0.34, 0.42, corona=1.2, reach=1.0)
    dishes = [(0.02, 0.50, 0.11, -50), (0.18, 0.30, 0.08, -60), (0.10, 0.70, 0.07, -40)]
    relays = [(0.52, 0.18), (0.60, 0.40), (0.48, 0.58), (0.66, 0.66), (0.40, 0.30)]
    planets = [(1.16, 0.12, 0.03, '#7aa8e0'), (1.20, 0.44, 0.022, '#d0704a'), (1.10, 0.70, 0.04, '#e0c890'), (0.96, 0.22, 0.015, '#c8c4bc')]
    for i, (x, y) in enumerate(relays):
        d = dishes[i % 3]
        fade_beam(cv, (d[0] + 0.03, d[1] - 0.02), (x, y), 0.0035, '#ffb840', s=0.95, f0=1.0, f1=0.8)
        for j, p in enumerate(planets):
            if (i + j) % 2 == 0:
                fade_beam(cv, (x, y), (p[0], p[1]), 0.002, '#ffc860', s=0.8, f0=0.8, f1=0.25)
    for (x, y) in relays:
        dm = rot(ell(x, y, 0.022, 0.009), 35, x, y)
        cv.shape(dm, '#f4f0e0', bevel=0.003, gloss=0.8, shadow=0, outline=0.5)
        cv.glow(ell(x, y, 0.01), '#ffd880', 0.02, 0.8)
    for (x, y, r, a) in dishes:
        bowl(cv, x, y, r, k=0.5, ang=a, col='#e8dcc0', back='#4a3c28', axis=(-0.6, 0.6), light=(-0.8, 0.0))
    for (x, y, r, c) in planets:
        orb(cv, x, y, r, c, light=(-0.9, 0.0, 0.4), amb=0.05)
    cv.img = cv.img * C('#ffcf90') * 0.85
    # the gallery: window frame, consoles, operators
    frame = Z()
    for x in (-0.12, 0.30, 0.74, 1.16):
        frame = union(frame, rect(x - 0.022, 0.0, x + 0.022, 0.74))
    frame = union(frame, rect(XMIN - 0.1, 0.0, XMAX + 0.1, 0.045), rect(XMIN - 0.1, 0.70, XMAX + 0.1, 1.1))
    cv.shape(frame, vgrad('#1c2234', '#0a0c16', 0.0, 1.0), bevel=0.01, gloss=0.3, shadow=0.5, outline=0.6)
    cv.add('#ffb860', np.clip(frame - shift(frame, 0.006, 0.0), 0, 1) * 0.35)
    desk = polys([sag(XMIN - 0.1, 0.80, XMAX + 0.1, 0.80, 0.07, 40) + [(XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)]])
    cv.shape(desk, vgrad('#2a3046', '#0c0e18', 0.80, 1.0), bevel=0.01, gloss=0.4, shadow=0.4, outline=0.6)
    for (x, w) in ((-0.10, 0.16), (0.24, 0.18), (0.62, 0.18), (1.00, 0.16)):
        yb = 0.80 + 0.07 * (1 - (2 * (x + w / 2 - XMIN) / (XMAX - XMIN) - 1) ** 2)
        scr = rrect(x, yb - 0.10, x + w, yb - 0.015, 0.008)
        cv.shape(scr, '#1a1206', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.6)
        tr = lines([((x + 0.02, yb - 0.03 - 0.05 * k / 3.0), (x + w - 0.02, yb - 0.08 + 0.04 * ((k * 7) % 3) / 2.0)) for k in range(3)], 0.0025)
        cv.add('#ffb840', tr * scr * 0.9)
        cv.glow(scr, '#ff9a30', 0.02, 0.25)
    for (x, s, d, arm) in ((0.06, 0.30, 1, (70, 100)), (0.44, 0.28, -1, (60, 80)), (0.86, 0.30, 1, 20)):
        figure_sil(cv, x, 0.99, s, '#0e1220', d=d, arm=arm, arm2=15, rimc='#ffc070', rimd=(-0.8, -0.3))
    return fin(cv, 'gold', 'gold')


@reg(splash=True)
def hz_swarm_orbit_directorate():
    cv = Canvas(8203)
    if ICON:
        field(cv, '#24467e', '#060c22', 0.5, 0.55, 0.75)
        sx, sy = 0.52, 0.16
        P = [(0.20, 0.30), (0.80, 0.27), (0.84, 0.90), (0.24, 0.92)]
        page = polys([P])
        cv.shape(page, vgrad('#fbf4e2', '#d8ccae', 0.27, 0.92), bevel=0.012, gloss=0.2, shadow=0.45, outline=0.6)
        cv.mul(page * np.clip(1 - np.abs(XN - 0.215) / 0.03, 0, 1), 0.25)
        arcs = Z()
        ends = []
        for i in range(7):
            r = 0.20 + i * 0.095
            a0, a1 = 62 + i * 3, 118 - i * 4
            if i % 2:
                a0, a1 = 70 + i * 2, 124 - i * 2
            arcs = union(arcs, oarc(sx, sy, r, r * 0.95, 0, a0, a1, mw(0.010, 0.004)))
            t = math.radians(a1)
            ends.append((sx + r * math.cos(t), sy + r * 0.95 * math.sin(t)))
        cv.over('#2a4a9a', arcs * page * 0.9)
        hm = polys([hexpts(x, y, mw(0.024, 0.01), 0.3) for (x, y) in ends]) * page
        cv.shape(hm, '#e8b440', bevel=0.004, gloss=0.6, shadow=0, outline=0.55, ow=mw(0.006, 0.003))
        sun(cv, sx, sy, 0.065, corona=1.2, reach=1.6)
        return fin(cv, 'gold', 'gold')
    cv.fill(vgrad('#030614', '#0c1a3c', 0.0, 0.62))
    cx, cy = 0.50, 0.26
    rng = cv.rng
    om = Z()
    dots = []
    for i in range(46):
        rx = 0.10 + 0.82 * (i / 45.0) ** 1.1 + 0.02 * rng.random()
        ry = rx * (0.30 + 0.10 * rng.random())
        a = (rng.random() - 0.5) * 30
        om = union(om, oring(cx, cy, rx, ry, a, 0.0018, soft=0.8))
        for _ in range(1 + i // 15):
            dots.append(tilt_pt(cx, cy, rx, ry, a, rng.random() * 6.283))
    cv.add('#b8d0ff', om * np.clip(1.2 - YN / 0.62, 0, 1) * 0.45)
    glitter(cv, dots, 0.004, '#ffffff', a=1.0, glow=0.4)
    sun(cv, cx, cy, 0.035, corona=1.6, reach=3.0, gran=0)
    # the dome edge, walls and the floor
    cove = band(0.58, 0.66)
    cv.shape(cove, vgrad('#1a2236', '#0a0e18', 0.58, 0.66), bevel=0.006, gloss=0.3, shadow=0.5, outline=0.6)
    cv.add('#ffd890', band(0.645, 0.655) * 0.6)
    cv.glow(band(0.645, 0.655), '#ffc870', 0.02, 0.5)
    cv.over(vgrad('#121a2c', '#05070c', 0.66, 1.0), band(0.66, 1.1))
    for x in (-0.18, 0.12, 0.88, 1.18):
        cv.shape(rect(x - 0.03, 0.62, x + 0.03, 1.1), vgrad('#2a3248', '#0a0c14', 0.62, 1.0), bevel=0.01, gloss=0.4, shadow=0.4, outline=0.6)
        cv.add('#ffd890', rect(x - 0.03, 0.66, x - 0.02, 1.0) * 0.25)
    cv.add('#6a8ad0', blur(band(0.80, 0.82), 0.02) * 0.1)
    cv.add('#ffd890', ell(0.5, 0.92, 0.5, 0.05, soft=30) * 0.15)
    lit = ('#ffd890', 0.0, -1.0, 0.45)
    for (x, s, d, arm, hc) in ((0.30, 0.20, 1, (150, 160), '#2a1e14'), (0.40, 0.21, -1, 15, '#c8b8a0'), (0.56, 0.19, 1, 10, '#1a120c'),
                               (0.66, 0.20, -1, (40, 70), '#3a2a1a'), (0.76, 0.18, 1, 5, '#2a1e14')):
        person(cv, x, 0.93, s, '#2a3450', skin=SKINS[int(x * 10) % len(SKINS)], d=d, arm=arm, arm2=10, hat='hair', hatc=hc, lit=lit, sh=0.3)
    return fin(cv, 'gold', 'gold')


@reg(splash=True)
def hz_great_star_lift():
    cv = Canvas(8204)
    if ICON:
        cv.fill(vgrad('#0a0410', '#1a0808'))
        starfield(cv, 14, 0.6, big=0)
        sun(cv, 0.5, 1.30, 0.66, corona=1.0, reach=0.35, gran=0.08)
        rx, ry, cyr = 0.22, 0.065, 0.22
        cv.add('#ffb050', oarc(0.5, cyr, rx, ry, 0, 180, 360, 0.008) * 0.7)
        j1 = bez((0.37, 0.66), (0.36, 0.40), (0.46, cyr + 0.03), 24)
        j2 = bez((0.63, 0.66), (0.64, 0.40), (0.54, cyr + 0.03), 24)
        for j in (j1, j2):
            jet(cv, j, 0.07, 0.03, col='#ffd890', core='#fff8e8', a=1.0, braids=2, waves=9)
        cv.add('#ffb050', oarc(0.5, cyr, rx, ry, 0, 0, 180, 0.009) * 0.9)
        pts = [tilt_pt(0.5, cyr, rx, ry, 0, t) for t in np.linspace(0, 2 * math.pi, 10, endpoint=False) + 0.2]
        hm = polys([hexpts(x, y, 0.024, 0.0, 0.8) for x, y in pts])
        cv.shape(hm, '#f6d070', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.6)
        return fin(cv, 'gold', 'gold')
    cv.fill(vgrad('#05020c', '#1a0a1a', 0.0, 0.6))
    starfield(cv, 70, 0.6, big=2)
    sun(cv, 0.5, 1.95, 1.40, corona=0.9, reach=0.25, gran=0.10, gs=110)
    spic = np.clip(1 - np.abs(np.sqrt((XN - 0.5) ** 2 + (YN - 1.95) ** 2) - 1.40) / 0.012, 0, 1)
    cv.add('#ff9040', spic * np.clip((noise(cv.rng, 60, 2) - 0.3) * 2, 0, 1) * 0.6)
    for (x, h) in ((-0.05, 0.08), (0.92, 0.06), (1.12, 0.05)):
        pr = arc(x, 0.60 - (0.5 - x) ** 2 * 0.1, h * 0.9, h, 180, 360, 0.012)
        cv.glow(pr, '#ff6020', 0.02, 0.7)
        cv.add('#ffa060', pr * 0.6)
    col = [(0.5, 0.57)]
    for i in range(1, 25):
        t = i / 24.0
        col.append((0.5 + 0.03 * math.sin(t * 5) * t, 0.57 - 0.60 * t))
    jet(cv, col, 0.16, 0.05, col='#ffd8a8', core='#fffaf0', a=0.9, braids=3, waves=11, glow=0.05)
    for (y, rx) in ((0.44, 0.15), (0.29, 0.11), (0.15, 0.08)):
        back = oarc(0.5, y, rx, rx * 0.28, 0, 180, 360, 0.016)
        front = oarc(0.5, y, rx, rx * 0.28, 0, 0, 180, 0.018)
        cv.shape(back, '#7a4a2a', bevel=0.004, gloss=0.4, shadow=0, outline=0.5)
        cv.glow(front, '#ff9a40', 0.015, 0.6)
        cv.shape(front, '#d08a4a', bevel=0.006, gloss=0.7, shadow=0.2, outline=0.6)
    for (x, y, a) in ((0.38, 0.06, -20), (0.63, 0.04, 15), (0.70, 0.12, 25), (0.28, 0.14, -30)):
        craft(cv, x, y, 0.03, col='#c8ccd4', ang=a, panel='#4a3a2a')
        cv.add('#ffb070', ell(x, y, 0.03, soft=8) * 0.4)
    frame = union(rect(XMIN - 0.1, 0.0, -0.14, 1.1), rect(1.14, 0.0, XMAX + 0.1, 1.1), rect(XMIN - 0.1, 0.92, XMAX + 0.1, 1.1),
                  rect(XMIN - 0.1, 0.0, XMAX + 0.1, 0.03))
    cv.shape(frame, vgrad('#24161e', '#0c070c', 0.0, 1.0), bevel=0.012, gloss=0.3, shadow=0.5, outline=0.6)
    cv.add('#ffb070', np.clip(frame - shift(frame, 0.0, 0.006), 0, 1) * 0.5)
    for (x, s, d, arm) in ((-0.08, 0.13, 1, 15), (-0.02, 0.15, 1, (120, 150)), (0.05, 0.12, -1, 10)):
        figure_sil(cv, x, 0.925, s, '#0c0608', d=d, arm=arm, arm2=10, rimc='#ffb070', rimd=(0.6, -0.8))
    return fin(cv, 'gold', 'gold')


def bloom(cv, x, y, r, t, ang=0.0, col='#f2d070'):
    """A folded collector opening like a flower: t = 0 closed bud .. 1 full hexagon."""
    pts = []
    hw = math.radians(30) * (0.15 + 0.85 * t)
    rr_ = r * (0.55 + 0.45 * t)
    tris = []
    for i in range(6):
        a = math.radians(ang) + i * math.pi / 3
        tris.append([(x, y), (x + rr_ * math.cos(a - hw), y + rr_ * math.sin(a - hw)), (x + rr_ * math.cos(a + hw), y + rr_ * math.sin(a + hw))])
    m = polys(tris)
    cv.shape(m, agrad(lighten(col, 0.35), darken(col, 0.3), 50), bevel=max(0.002, r * 0.12), gloss=0.7, shadow=0.2, outline=0.55,
             ow=mw(0.006, 0.003), grad=0)
    cv.shape(ell(x, y, r * 0.16), '#5a5e66', bevel=0.002, gloss=0.4, shadow=0, outline=0.4)
    return m


@reg(splash=True)
def hz_proj_ds_pathfinder_flight():
    cv = Canvas(8205)
    if ICON:
        deep(cv, '#020308', '#0a0e1c', n=mw(18, 70))
        sun(cv, 0.82, 0.19, 0.09, corona=1.6, reach=2.2)
        x0, y0, x1, y1 = 0.33, 0.64, 0.68, 0.33
        F = rotf(0.20, 0.79, 40)
        cv.shape(polys([[F(-0.07, -0.06), F(-0.07, -0.20), F(0.03, -0.20), F(0.03, -0.06)], [F(-0.07, 0.06), F(-0.07, 0.20), F(0.03, 0.20), F(0.03, 0.06)]]),
                 '#2a4a9a', bevel=0, gloss=0.5, shadow=0.2, outline=0.6)
        drum(cv, 0.20, 0.79, 0.055, 0.22, 0.026, 40, '#c8ccd4', capcol='#20242c')
        for i in range(5):
            t = i / 4.0
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + 0.025 * math.sin(t * 6)
            collector(cv, x, y, 0.080 - 0.032 * t, '#f6d88a', rot0=i * 0.4, k=0.85, ang=10, shine=0.45)
        glint(cv, 0.46, 0.50, mw(0.06, 0.03), '#ffffff', 0.9)
        return fin(cv, 'gold', 'gold')
    cv.fill(vgrad('#02040e', '#0c1838'))
    starfield(cv, 110, 0.75, big=3)
    ex, ey, er = -0.05, 1.75, 1.0
    orb(cv, ex, ey, er, '#2a6ab8', light=(0.6, -0.7, 0.3), amb=0.03, atmo='#8ac8ff', atmo_s=1.5)
    sun(cv, 1.10, 0.18, 0.08, corona=1.6, reach=2.6)
    deck = polys([[(XMIN - 0.1, 0.56), (0.30, 0.50), (0.32, 0.58), (XMIN - 0.1, 0.66)]])
    cv.shape(deck, vgrad('#8a929e', '#3a404a', 0.5, 0.66), bevel=0.008, gloss=0.4, shadow=0.4, outline=0.6)
    tr = girder((XMIN - 0.1, 0.66), (0.30, 0.58), 0.05, 0.004, 14)
    cv.shape(tr, '#5a626e', bevel=0, shadow=0.2, outline=0.5)
    mod = rrect(-0.18, 0.36, 0.08, 0.52, 0.03)
    cv.shape(mod, vgrad('#c8ccd4', '#6a707a', 0.36, 0.52), bevel=0.015, gloss=0.5, shadow=0.4, outline=0.6)
    win = rrect(-0.15, 0.39, 0.05, 0.47, 0.015)
    cv.over('#ffcf80', win)
    for (x, s) in ((-0.11, 0.07), (-0.05, 0.075), (0.01, 0.068)):
        figure_sil(cv, x, 0.475, s, '#2a2010', d=1, arm=(60, 90), arm2=10)
    cv.glow(win, '#ffc060', 0.03, 0.5)
    cv.shape(rrect(0.20, 0.44, 0.34, 0.54, 0.02), '#a0a6b0', bevel=0.012, gloss=0.5, shadow=0.3, outline=0.6)
    cv.over('#0a0c12', ell(0.335, 0.49, 0.012, 0.04))
    path = bez((0.36, 0.48), (0.70, 0.40), (1.04, 0.22), 40)
    for i in range(11):
        t = i / 10.0
        x, y = path[int(t * 39)]
        r = 0.022 + 0.035 * math.sin(math.pi * min(1.0, t * 1.15)) * (1 - 0.35 * t)
        bloom(cv, x, y, r, min(1.0, t * 1.4), ang=i * 17, col='#ecdcb0')
    return fin(cv, 'gold', 'gold')


@reg(splash=True)
def hz_proj_ds_inner_swarm():
    cv = Canvas(8206)
    if ICON:
        deep(cv, '#020203', '#06050a', n=mw(16, 60))
        cx, cy, rx, ry, a = 0.5, 0.52, 0.36, 0.105, -12
        rng = cv.rng
        cv.add('#ffcf70', oring(cx, cy, rx, ry, a, 0.012) * 0.35)
        glitter(cv, band_pts(rng, cx, cy, rx, ry, a, 70, jit=0.05, side='back'), 0.008, '#ffe0a0', a=0.6, glow=0.3)
        sun(cv, cx, cy, 0.165, corona=1.5, reach=1.4, mid='#ffd060', edge='#f08a20')
        cv.add('#ffcf70', oarc(cx, cy, rx, ry, a, 0, 180, 0.014) * 0.5)
        glitter(cv, band_pts(rng, cx, cy, rx, ry, a, 90, jit=0.05, side='front'), 0.010, '#fff4d0', a=1.0, glow=0.6)
        return fin(cv, 'gold', 'gold')
    deep(cv, '#010102', '#05040a', n=120, big=3)
    cx, cy, rx, ry, a = 0.5, 0.48, 0.34, 0.075, -8
    cv.add('#ffc070', np.clip(1 - np.abs(YN - cy - (XN - cx) * 0.14) / 0.2, 0, 1) ** 3 * 0.12)
    rng = cv.rng
    glitter(cv, band_pts(rng, cx, cy, rx, ry, a, 1400, jit=0.07, side='back'), 0.0018, '#ffd890', a=0.55, glow=0.15)
    sun(cv, cx, cy, 0.10, corona=1.5, reach=2.4, mid='#ffd060', edge='#f08a20')
    glitter(cv, band_pts(rng, cx, cy, rx, ry, a, 1800, jit=0.07, side='front'), 0.0022, '#fff2c8', a=0.9, glow=0.25)
    cv.add('#ffcf70', oring(cx, cy, rx, ry, a, 0.03, soft=12) * 0.12)
    mx, my = tilt_pt(cx, cy, 0.58, 0.13, a, 0.35)
    cv.over('#0a0806', ell(mx, my, 0.012, soft=1.0))
    cv.add('#d0a880', np.clip(ell(mx, my, 0.012) - ell(mx + 0.004, my, 0.012), 0, 1) * 0.8)
    return fin(cv, 'gold', 'gold')


@reg(splash=True)
def hz_proj_ds_long_sun():
    cv = Canvas(8207)
    if ICON:
        field(cv, '#20367a', '#050a20', 0.5, 0.5, 0.75)
        cx = 0.5
        glass = union(ell(cx, 0.355, 0.20, 0.20) * band(-1, 0.52), ell(cx, 0.665, 0.20, 0.20) * band(0.50, 2),
                      rect(cx - 0.03, 0.47, cx + 0.03, 0.55))
        cv.over('#9ac8f0', glass * 0.22)
        cv.add('#ffe8a0', ell(cx, 0.355, 0.17, soft=20) * 0.25)
        sun(cv, cx, 0.35, 0.085, corona=1.4, reach=1.6)
        cv.shape(line([(cx, 0.45), (cx, 0.78)], 0.012), '#f2c64e', bevel=0, gloss=0.4, shadow=0, outline=0.3)
        mound = ell(cx, 0.83, 0.13, 0.045) * band(-1, 0.83)
        cv.shape(mound, '#e8b440', bevel=0.01, gloss=0.5, shadow=0, outline=0.4)
        cv.add('#ffffff', rot(ell(cx - 0.11, 0.30, 0.02, 0.07), 20, cx - 0.11, 0.30) * 0.35)
        cv.add('#ffffff', rot(ell(cx - 0.11, 0.70, 0.02, 0.06), -20, cx - 0.11, 0.70) * 0.3)
        rimm = np.clip(glass - np.clip((blur(glass, 0.008) - 0.6) * 4, 0, 1), 0, 1)
        cv.add('#d8f0ff', rimm * 0.6)
        frame = union(rrect(cx - 0.27, 0.10, cx + 0.27, 0.16, 0.02), rrect(cx - 0.27, 0.86, cx + 0.27, 0.92, 0.02),
                      rect(cx - 0.25, 0.14, cx - 0.22, 0.88), rect(cx + 0.22, 0.14, cx + 0.25, 0.88))
        cv.shape(frame, agrad('#ffe48a', '#9a6418', 50), bevel=0.014, gloss=0.7, shadow=0.4, outline=0.6, grad=0)
        return fin(cv, 'gold', 'gold')
    cv.fill(vgrad('#030614', '#0c1a40'))
    starfield(cv, 90, 0.7, big=2)
    sx, sy = 0.98, 0.22
    for (rx, ry, a) in ((0.11, 0.035, -20), (0.13, 0.05, 25), (0.10, 0.07, 70), (0.15, 0.04, 5)):
        cv.add('#ffd890', oring(sx, sy, rx, ry, a, 0.0018) * 0.35)
    glitter(cv, band_pts(cv.rng, sx, sy, 0.13, 0.045, -10, 160, jit=0.3), 0.0015, '#ffe8b0', a=0.7, glow=0.2)
    for d in (-1, 1):
        jet(cv, bez((sx, sy + d * 0.05), (sx + 0.005, sy + d * 0.12), (sx + 0.015 * d, sy + d * 0.20), 16), 0.02, 0.006,
            col='#ffe0b8', core='#fffaf0', a=0.8, braids=1, waves=6, glow=0.015)
    sun(cv, sx, sy, 0.05, corona=1.8, reach=3.0)
    ex, ey, er = 0.30, 1.62, 1.05
    n1 = noise(cv.rng, 3.5, 4)
    n2 = noise(cv.rng, 9, 3)
    col = full3('#1e64c0')
    landm = np.clip((n1 - 0.56) * 7, 0, 1)
    col = col * (1 - landm[..., None]) + C('#5a8a4a') * landm[..., None]
    cl = np.clip((n2 - 0.55) * 4, 0, 1)
    col = col * (1 - 0.8 * cl[..., None]) + 0.8 * cl[..., None]
    orb(cv, ex, ey, er, col, light=(0.85, -0.45, 0.30), amb=0.02, gamma=0.8, atmo='#9fd0ff', atmo_s=1.4)
    d = np.sqrt((XN - ex) ** 2 + (YN - ey) ** 2)
    cv.add('#ffd8a0', np.clip(1 - np.abs(d - er) / 0.03, 0, 1) * np.clip((XN - 0.6) / 0.6, 0, 1) * 0.6)
    cv.add('#ffe0b0', rmask(1.02, 0.66, 0.35) ** 2 * 0.35)
    return fin(cv, 'gold', 'gold')


# ======================================================================================== DV: the six target stars
DVSTARS = {
    'lalande_21185': dict(livery='#22c8b4', bg='#03141a', star='#ff8a5a', glyph='bino'),
    'gliese_1061': dict(livery='#ff6aa0', bg='#18060f', star='#ff3a2a', glyph='steady'),
    'luytens_star': dict(livery='#b0e03c', bg='#0c1406', star='#ff5a40', glyph='procyon'),
    'wolf_1061': dict(livery='#7a80ff', bg='#070a22', star='#ff5038', glyph='three'),
    'gliese_1002': dict(livery='#e8ecf2', bg='#0e1014', star='#d8463a', glyph='two'),
    'trappist_1': dict(livery='#ffb02e', bg='#160c04', star='#ff4030', glyph='seven'),
}


def dv_target(cv, key, x, y, s, circle=True, glow=1.0):
    """The target star of a seedship as its emblem, circled in the ship's livery (radius s)."""
    st = DVSTARS[key]
    c, lv, g = st['star'], st['livery'], st['glyph']
    if circle:
        rm = ring(x, y, s, s, s * 0.085)
        cv.glow(rm, lv, s * 0.22, 0.6)
        cv.add(lighten(lv, 0.25), rm * 0.95)
    if g == 'bino':
        starpt(cv, x, y, s * 0.24, c, glow * 1.1, core=0.6)
    elif g == 'steady':
        cv.add(c, ring(x, y, s * 0.40, s * 0.40, s * 0.05) * 0.45)
        starpt(cv, x, y, s * 0.15, c, glow * 0.9, core=0.5)
    elif g == 'procyon':
        starpt(cv, x + s * 0.05, y + s * 0.08, s * 0.13, c, glow * 0.7, core=0.35)
        px, py = x - s * 1.25, y - s * 0.55
        sunstar(cv, px, py, max(s * 0.09, mw(0.008, 0.003)), col='#ffffff', glow='#dfe8ff', spikes=4, slen=s * 0.9,
                sw=max(s * 0.04, mw(0.006, 0.002)), halo=5, strength=1.0, rot0=0)
    elif g == 'three':
        starpt(cv, x, y, s * 0.20, c, glow, core=0.55)
        cv.add('#ffd0c0', oarc(x, y, s * 0.62, s * 0.30, -18, 0, 360, max(s * 0.03, mw(0.004, 0.0015))) * 0.35)
        es = [tilt_pt(x, y, s * 0.62, s * 0.30, -18, t) for t in (0.4, 1.9, 3.6)]
        glitter(cv, es, max(s * 0.075, mw(0.009, 0.003)), '#ffe8e0', a=1.0, glow=0.3)
    elif g == 'two':
        starpt(cv, x, y, s * 0.15, c, glow * 0.6, core=0.3)
        es = [(x - s * 0.52, y + s * 0.22), (x + s * 0.50, y - s * 0.30)]
        glitter(cv, es, max(s * 0.075, mw(0.009, 0.003)), '#f0e4e0', a=1.0, glow=0.3)
    elif g == 'seven':
        starpt(cv, x - s * 0.02, y - s * 0.22, s * 0.16, c, glow * 0.8, core=0.4)
        es = [(x - s * 0.72 + i * s * 0.24, y + s * 0.38) for i in range(7)]
        glitter(cv, es, max(s * 0.07, mw(0.0085, 0.003)), '#ffe0d0', a=1.0, glow=0.25)


def seedship(cv, cx, cy, L, h, livery, ang=0.0, flash=0.5, open_doors=False):
    """The slim seedship side-on: stern (-u) with a small engine, a thin spine, a ring of frosted embryo vaults
    amidships, the folded hoop of a magnetic sail at the bow (+u).  h = half-height of the spine."""
    R = (lambda m: rot(m, ang, cx, cy)) if ang else (lambda m: m)
    F = rotf(cx, cy, ang)
    x0, x1 = cx - L / 2, cx + L / 2
    if flash:
        ex, ey = F(-L / 2 - h * 0.9, 0)
        cv.glow(ell(ex, ey, h * 0.8), '#9fd0ff', h * 2.6, flash)
        cv.add('#ffffff', ell(ex, ey, h * 0.35, soft=1.5) * flash)
    fins = R(polys([[(x0 + h * 1.0, cy - h * 0.5), (x0 + h * 3.2, cy - h * 0.5), (x0 + h * 2.6, cy - h * 1.9), (x0 + h * 1.4, cy - h * 1.9)],
                    [(x0 + h * 1.0, cy + h * 0.5), (x0 + h * 3.2, cy + h * 0.5), (x0 + h * 2.6, cy + h * 1.9), (x0 + h * 1.4, cy + h * 1.9)]]))
    cv.shape(fins, '#3a3e46', bevel=0, gloss=0.3, shadow=0.2, outline=0.55, ow=mw(0.007, 0.003))
    cv.add('#c05030', R(lines([((x0 + h * 1.4, cy - h * 1.9), (x0 + h * 2.6, cy - h * 1.9)), ((x0 + h * 1.4, cy + h * 1.9), (x0 + h * 2.6, cy + h * 1.9))],
                              max(0.002, h * 0.12))) * 0.6)
    noz = R(polys([[(x0 - h * 0.5, cy - h * 0.85), (x0 + h * 0.6, cy - h * 0.38), (x0 + h * 0.6, cy + h * 0.38), (x0 - h * 0.5, cy + h * 0.85)]]))
    cv.shape(noz, '#6a7280', bevel=h * 0.25, gloss=0.4, shadow=0.2, outline=0.6)
    core = R(rrect(x0 + h * 0.5, cy - h * 0.62, x0 + h * 2.2, cy + h * 0.62, h * 0.25))
    cv.shape(core, '#8a929e', bevel=h * 0.3, depth=1.3, gloss=0.5, shadow=0.25, outline=0.6)
    spine = R(rrect(x0 + h * 2.0, cy - h * 0.34, x1 - h * 0.6, cy + h * 0.34, h * 0.2))
    cv.shape(spine, '#dfe5ec', bevel=h * 0.28, depth=1.4, gloss=0.55, shadow=0.3, outline=0.6)
    cv.mul(R(blur(rect(x0 - 1, cy + h * 0.1, x1 + 1, cy + h * 2), h * 0.12)) * spine, 0.3)
    vx = cx + L * 0.02
    vr = R(rrect(vx - h * 1.05, cy - h * 1.8, vx + h * 1.05, cy + h * 1.8, h * 0.75))
    cv.shape(vr, vgrad('#f4fbff', '#8aa8c4', cy - h * 1.8, cy + h * 1.8), bevel=h * 0.55, depth=1.3, gloss=0.65, shadow=0.35, outline=0.6)
    cv.over(livery, R(rect(vx - h * 0.16, cy - h * 1.8, vx + h * 0.16, cy + h * 1.8)) * vr * 0.9)
    doors = []
    for du in (-0.58, 0.58):
        for dv in (-1.15, -0.4, 0.35, 1.1):
            doors.append((vx + du * h - h * 0.24, cy + dv * h - h * 0.24, vx + du * h + h * 0.24, cy + dv * h + h * 0.24))
    dm = R(rects(doors, soft=0.8)) * vr
    if open_doors:
        cv.over('#0a1420', dm * 0.85)
        cv.add('#9fd8ff', np.clip(dm - shift(dm, h * 0.08, h * 0.08), 0, 1) * 0.7)
    else:
        cv.over('#d8f0ff', dm * 0.85)
        cv.glow(dm, '#7fc8ff', h * 0.4, 0.35)
    hub = R(rrect(x1 - h * 1.5, cy - h * 0.62, x1 - h * 0.5, cy + h * 0.62, h * 0.25))
    cv.shape(hub, '#7a828e', bevel=h * 0.25, gloss=0.5, shadow=0.2, outline=0.6)
    hx = x1 - h * 0.55
    back = R(arc(hx, cy, h * 0.42, h * 3.1, 270, 450, h * 0.24))
    front = R(arc(hx, cy, h * 0.42, h * 3.1, 90, 270, h * 0.24))
    cv.shape(back, '#8a5a34', bevel=h * 0.08, gloss=0.4, shadow=0, outline=0.5, ow=mw(0.006, 0.003))
    cv.shape(R(ell(x1, cy, h * 0.32, h * 0.32)), '#c8ccd4', bevel=h * 0.15, gloss=0.6, shadow=0, outline=0.55)
    cv.shape(front, '#e0965a', bevel=h * 0.1, gloss=0.7, shadow=0.25, outline=0.6, ow=mw(0.007, 0.003))
    return vr


def seed_button(key, seed):
    st = DVSTARS[key]
    cv = Canvas(seed)
    cv.fill(vgrad(darken(st['bg'], 0.5), st['bg']))
    starfield(cv, mw(26, 90), 0.8, big=1)
    cv.add(st['livery'], rmask(0.76, 0.25, 0.55) ** 2 * 0.14)
    dv_target(cv, key, 0.755, 0.24, 0.125)
    seedship(cv, 0.45, 0.66, 0.70, 0.047, st['livery'], ang=12, flash=0.6)
    return fin(cv, 'jade')


@reg()
def hz_seedship_lalande_21185():
    return seed_button('lalande_21185', 8401)


@reg()
def hz_seedship_gliese_1061():
    return seed_button('gliese_1061', 8402)


@reg()
def hz_seedship_luytens_star():
    return seed_button('luytens_star', 8403)


@reg()
def hz_seedship_wolf_1061():
    return seed_button('wolf_1061', 8404)


@reg()
def hz_seedship_gliese_1002():
    return seed_button('gliese_1002', 8405)


@reg()
def hz_seedship_trappist_1():
    return seed_button('trappist_1', 8406)


# ======================================================================================== DV: the six Departure Halls
def dish_sil(cv, x, base, s, col='#1a2232', rimc='#8aa0c8'):
    """A receiving dish on the roof seen against the stars: bowl, feed and pedestal as a dark silhouette."""
    ped = polys([[(x - s * 0.14, base), (x - s * 0.04, base - s * 0.42), (x + s * 0.04, base - s * 0.42), (x + s * 0.14, base)]])
    bw = rot(ell(x, base - s * 0.55, s * 0.50, s * 0.20), -28, x, base - s * 0.55)
    fd = lines([((x - s * 0.40, base - s * 0.37), (x + s * 0.18, base - s * 0.98)), ((x + s * 0.40, base - s * 0.80), (x + s * 0.18, base - s * 0.98))],
               max(0.002, s * 0.035))
    m = union(ped, bw, fd, ell(x + s * 0.18, base - s * 0.98, s * 0.05))
    cv.shape(m, col, bevel=0.003, gloss=0.2, shadow=0, outline=0.5, ow=mw(0.005, 0.003))
    rim(cv, m, rimc, -0.6, -1.0, 0.6, max(0.002, s * 0.03))


def dv_window_view(cv, key, x0, y0, x1, y1):
    """What each hall shows in its tall window (night sky + the star as its brief says)."""
    st = DVSTARS[key]
    c, g = st['star'], st['glyph']
    cx, cw = (x0 + x1) / 2, (x1 - x0)
    if g == 'bino':
        starpt(cv, cx + cw * 0.12, y0 + (y1 - y0) * 0.30, cw * 0.07, c, 0.8, core=0.4)
        bx, by = x0 + cw * 0.18, y0 + (y1 - y0) * 0.66
        cv.shape(line([(x0 + cw * 0.05, y0 + (y1 - y0) * 0.42), (bx, by - cw * 0.06)], mw(0.008, 0.003)), '#3a2a1a', bevel=0, shadow=0,
                 outline=0.3)
        bm = union(rrect(bx - cw * 0.17, by - cw * 0.06, bx - cw * 0.02, by + cw * 0.16, cw * 0.04),
                   rrect(bx + cw * 0.02, by - cw * 0.06, bx + cw * 0.17, by + cw * 0.16, cw * 0.04), rect(bx - cw * 0.04, by, bx + cw * 0.04, by + cw * 0.06))
        cv.shape(bm, '#2a2c34', bevel=0.004, gloss=0.5, shadow=0.3, outline=0.6)
        cv.add('#8ab0e0', ells([(bx - cw * 0.095, by + cw * 0.15, cw * 0.05, cw * 0.025), (bx + cw * 0.095, by + cw * 0.15, cw * 0.05, cw * 0.025)]) * 0.7)
    elif g == 'steady':
        ex, ey, er = cx, y0 + (y1 - y0) * 0.36, cw * 0.36
        cv.over('#0c1428', ell(ex, ey, er))
        cv.add('#1c2c4c', ell(ex, ey, er) * rmask(ex, ey, er))
        cv.add('#7a90b8', union(rect(ex - er, ey - 0.0015, ex + er, ey + 0.0015), rect(ex - 0.0015, ey - er, ex + 0.0015, ey + er)) * ell(ex, ey, er) * 0.6)
        starpt(cv, ex, ey, er * 0.16, c, 0.9, core=0.5)
        cv.shape(ring(ex, ey, er + 0.006, er + 0.006, mw(0.022, 0.012)), '#8a92a4', bevel=0.004, gloss=0.5, shadow=0, outline=0.55)
    elif g == 'procyon':
        sunstar(cv, cx - cw * 0.12, y0 + (y1 - y0) * 0.26, mw(0.012, 0.005), col='#ffffff', glow='#dfe8ff', spikes=4, slen=cw * 0.45,
                sw=mw(0.006, 0.002), halo=6, strength=1.0)
        px, py = cx + cw * 0.16, y0 + (y1 - y0) * 0.44
        starpt(cv, px, py, cw * 0.035, c, 0.6, core=0.3)
        cv.add(lighten(st['livery'], 0.2), ring(px, py, cw * 0.13, cw * 0.13, mw(0.008, 0.003)) * 0.8)
    else:
        sx0, sy0, sx1, sy1 = x0 + cw * 0.08, y0 + (y1 - y0) * 0.18, x1 - cw * 0.08, y0 + (y1 - y0) * 0.56
        scr = rrect(sx0, sy0, sx1, sy1, 0.01)
        cv.shape(scr, '#06100e' if g != 'seven' else '#0a0606', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.6)
        scx, scy = (sx0 + sx1) / 2, (sy0 + sy1) / 2
        sw_ = sx1 - sx0
        if g == 'seven':
            starpt(cv, sx0 + sw_ * 0.20, scy, sw_ * 0.13, c, 0.9, core=0.5)
            es = [(sx0 + sw_ * (0.40 + i * 0.085), scy + (0.02 if i % 2 else -0.0) * 0) for i in range(7)]
            pm = ells([(x, y, sw_ * 0.03, sw_ * 0.03) for x, y in es])
            cv.shape(pm, '#c8b0a0', bevel=0.002, gloss=0.5, shadow=0, outline=0.45, ow=mw(0.004, 0.002))
        else:
            grid = lines([((sx0, scy), (sx1, scy)), ((scx, sy0), (scx, sy1))], mw(0.004, 0.0015))
            cv.add('#2a8a6a', grid * scr * 0.6)
            cv.add('#3ac88a', ring(scx, scy, sw_ * 0.22, sw_ * 0.22, mw(0.007, 0.0025)) * 0.8)
            dim = 1.0 if g == 'three' else 0.55
            starpt(cv, scx, scy, sw_ * (0.08 if g == 'three' else 0.05), c, dim, core=0.4 * dim)
            n = 3 if g == 'three' else 2
            es = [(scx + sw_ * 0.32 * math.cos(t), scy + sw_ * 0.16 * math.sin(t)) for t in np.linspace(0.6, 0.6 + 2 * math.pi, n, endpoint=False)]
            glitter(cv, es, sw_ * 0.025, '#ffe8e0', a=0.9, glow=0.2)
        cv.glow(scr, '#3ac88a' if g != 'seven' else '#ff6040', 0.02, 0.2)


def dv_hall(key, seed):
    st = DVSTARS[key]
    lv = st['livery']
    cv = Canvas(seed)
    cv.fill(vgrad('#26324a', '#0c1220'))
    # the domed ceiling and its round skylight with the receiver dish outside
    ceil = band(-0.1, 0.30)
    cv.over(vgrad('#121a2c', '#24304a', 0.0, 0.30), ceil)
    cv.mul(np.clip(np.abs(XN - 0.5) / 0.5, 0, 1) ** 2 * ceil, 0.5)
    ox, oy, orx, ory = 0.30, 0.155, 0.17, 0.105
    old = cv.img.copy()
    cv.fill(vgrad('#02040a', '#0a1228', oy - ory, oy + ory))
    starfield(cv, mw(60, 160), 0.9, big=1)
    dish_sil(cv, ox + 0.03, oy + ory * 0.95, 0.17)
    om = ell(ox, oy, orx, ory)
    cv.img = old * (1 - om[..., None]) + cv.img * om[..., None]
    cv.shape(ring(ox, oy, orx, ory, mw(0.022, 0.012)), '#9aa8bc', bevel=0.006, gloss=0.6, shadow=0.3, outline=0.6)
    # the frieze in the ship's livery, the wall of names
    cv.shape(rect(0.0, 0.30, 1.0, 0.335), vgrad(lighten(lv, 0.15), darken(lv, 0.35), 0.30, 0.335), bevel=0.006, gloss=0.5, shadow=0.35, outline=0.55)
    wall = rect(0.0, 0.335, 1.0, 0.80)
    cv.over(vgrad('#3e5072', '#26344e', 0.335, 0.80), wall)
    nm = []
    rng = cv.rng
    for yy in np.arange(0.36, 0.60, 0.032):
        x = 0.06
        while x < 0.55:
            w = 0.025 + 0.04 * rng.random()
            if x + w > 0.55:
                break
            nm.append((x, yy, x + w, yy + 0.010))
            x += w + 0.014
    names = rects(nm, soft=0.8)
    cv.add('#d0dcef', names * 0.45)
    cv.mul(shift(names, 0.0, 0.005) * (1 - names), 0.3)
    # the row of small frosted vault doors, now empty (two stand open)
    for i in range(4):
        x = 0.085 + i * 0.118
        dmk = rrect(x, 0.645, x + 0.095, 0.765, 0.012)
        cv.shape(dmk, '#5a6a84', bevel=0.006, gloss=0.4, shadow=0.35, outline=0.6)
        inner = rrect(x + 0.012, 0.657, x + 0.083, 0.753, 0.008)
        if i in (1, 2):
            cv.over('#0a1018', inner * 0.95)
            cv.add('#9fd0ff', np.clip(inner - shift(inner, 0.006, 0.006), 0, 1) * 0.5)
        else:
            n = noise(rng, 90, 2)
            cv.over('#d8ecfa', inner * (0.75 + 0.25 * n))
            cv.glow(inner, '#9fd8ff', 0.012, 0.3)
    # the tall window with its star
    wx0, wx1, wy0, wy1 = 0.60, 0.89, 0.15, 0.80
    win = union(rect(wx0, wy0 + 0.10, wx1, wy1), ell((wx0 + wx1) / 2, wy0 + 0.10, (wx1 - wx0) / 2, 0.10))
    cv.shape(win, '#b8c4d4', bevel=0.012, depth=-1, gloss=0.4, shadow=0.45, outline=0.6)
    ix0, ix1, iy0, iy1 = wx0 + 0.022, wx1 - 0.022, wy0 + 0.022, wy1 - 0.015
    inner = union(rect(ix0, iy0 + 0.08, ix1, iy1), ell((ix0 + ix1) / 2, iy0 + 0.08, (ix1 - ix0) / 2, 0.08))
    old = cv.img.copy()
    cv.fill(vgrad('#01030a', '#0a1430', wy0, wy1))
    starfield(cv, mw(50, 160), 0.8, big=0)
    dv_window_view(cv, key, ix0, iy0, ix1, iy1)
    m3 = np.clip(inner, 0, 1)[..., None]
    cv.img = old * (1 - m3) + cv.img * m3
    cv.shape(rect(ix0, 0.52, ix1, 0.535), '#b8c4d4', bevel=0.003, gloss=0.4, shadow=0.2, outline=0.5)
    # the floor, warm lamplight
    cv.shape(band(0.80, 1.1), vgrad('#4a3a2c', '#1e160e', 0.80, 1.0), bevel=0, shadow=0.45, outline=0.55)
    lx = 0.50
    cv.add('#ffc070', ell(lx, 0.90, 0.36, 0.08, soft=20) * 0.35)
    cv.shape(rect(lx - 0.008, 0.62, lx + 0.008, 0.90), '#7a5a30', bevel=0.003, gloss=0.4, shadow=0.3, outline=0.5)
    cv.shape(ell(lx, 0.90, 0.045, 0.012), '#7a5a30', bevel=0.003, gloss=0.4, shadow=0.2, outline=0.5)
    shade_ = polys([[(lx - 0.05, 0.64), (lx + 0.05, 0.64), (lx + 0.03, 0.58), (lx - 0.03, 0.58)]])
    cv.glow(ell(lx, 0.65, 0.05), '#ffb850', 0.07, 0.75)
    cv.shape(shade_, '#e8c080', bevel=0.006, gloss=0.5, shadow=0.2, outline=0.55)
    cv.add('#fff0c0', ell(lx, 0.645, 0.035, 0.008, soft=1.5) * 0.9)
    return fin(cv, 'bronze')


@reg()
def hz_departure_lalande_21185():
    return dv_hall('lalande_21185', 8411)


@reg()
def hz_departure_gliese_1061():
    return dv_hall('gliese_1061', 8412)


@reg()
def hz_departure_luytens_star():
    return dv_hall('luytens_star', 8413)


@reg()
def hz_departure_wolf_1061():
    return dv_hall('wolf_1061', 8414)


@reg()
def hz_departure_gliese_1002():
    return dv_hall('gliese_1002', 8415)


@reg()
def hz_departure_trappist_1():
    return dv_hall('trappist_1', 8416)


# ======================================================================================== DV: technologies
@reg()
def hz_tech_interstellar_precursors():
    cv = Canvas(8301)
    cv.fill(vgrad('#030614', '#0a1634'))
    starfield(cv, mw(26, 100), 0.8, big=1)
    d = np.sqrt((XN - (-0.05)) ** 2 + (YN - 1.08) ** 2)
    R0 = 0.98
    n = noise(cv.rng, 7, 3)
    bnd = np.clip(1 - np.abs(d - R0 - (n - 0.5) * 0.05) / 0.07, 0, 1) ** 1.5
    cv.add('#e090c0', bnd * 0.45)
    cv.add('#ffd0a0', np.clip(1 - np.abs(d - R0) / 0.015, 0, 1) * 0.35)
    sunstar(cv, 0.13, 0.87, mw(0.016, 0.006), col='#fffaf0', glow='#ffd890', spikes=4, slen=mw(0.12, 0.08), sw=mw(0.006, 0.002), halo=6)
    cx, cy = 0.53, 0.50
    cv.shape(line([(cx - 0.02, cy + 0.02), (cx - 0.40, cy - 0.20)], mw(0.010, 0.004)), '#a8a49a', bevel=0, shadow=0, outline=0.4)
    cv.shape(line([(cx + 0.05, cy + 0.06), (cx + 0.30, cy + 0.20)], mw(0.016, 0.006)), '#8a867c', bevel=0, shadow=0, outline=0.45)
    cv.shape(rect(cx + 0.24, cy + 0.15, cx + 0.32, cy + 0.24), '#4c463e', bevel=0.006, gloss=0.4, shadow=0, outline=0.5)
    bus = polys([hexpts(cx, cy + 0.03, 0.11, 0.0, 0.9)])
    cv.shape(bus, agrad('#ffe08a', '#a8742a', 40), bevel=0.012, gloss=0.6, shadow=0.3, outline=0.6)
    bowl(cv, cx, cy - 0.02, 0.21, k=0.82, ang=-12, col='#f2efe6', back='#8a8478', axis=(0.2, -0.3), light=(-0.4, -0.5))
    cv.add('#ffe8c0', edge_of(ell(cx, cy - 0.02, 0.21, 0.172), 0.008) * 0.3)
    return fin(cv, 'azure')


def front_fig(cx, base, s):
    """Mask of a person seen from the front with both arms out to the sides (holding hands)."""
    m = union(ell(cx, base - s * 0.88, s * 0.10),
              polys([[(cx - s * 0.14, base - s * 0.76), (cx + s * 0.14, base - s * 0.76), (cx + s * 0.10, base - s * 0.38), (cx - s * 0.10, base - s * 0.38)]]),
              lines([((cx - s * 0.06, base - s * 0.40), (cx - s * 0.10, base)), ((cx + s * 0.06, base - s * 0.40), (cx + s * 0.10, base))], s * 0.09),
              lines([((cx - s * 0.12, base - s * 0.72), (cx - s * 0.46, base - s * 0.58)), ((cx + s * 0.12, base - s * 0.72), (cx + s * 0.46, base - s * 0.58))], s * 0.075))
    return m


@reg()
def hz_tech_worldship_societies():
    cv = Canvas(8302)
    field(cv, '#1a3264', '#040a1c', 0.5, 0.5, 0.72)
    cx, cy = 0.5, 0.5
    hull = ring(cx, cy, 0.375, 0.375, 0.05)
    cv.shape(hull, agrad('#aab4c4', '#3a4252', 50), bevel=0.016, depth=1.3, gloss=0.5, shadow=0.4, outline=0.6, grad=0)
    cv.shape(ring(cx, cy, 0.335, 0.335, 0.025), '#4f9a3c', bevel=0.006, gloss=0.3, shadow=0, outline=0.5)
    cv.add('#ffd890', ell(cx, cy, 0.32) * rmask(cx, cy, 0.32) * 0.18)
    figs = Z()
    n = 10
    for i in range(n):
        a = 360.0 * i / n
        m = front_fig(cx, cy + 0.325, 0.165)
        figs = union(figs, rot(m, a, cx, cy))
    cv.shape(figs, '#f2c64e', bevel=0.006, gloss=0.5, shadow=0.25, outline=0.6, ow=mw(0.007, 0.003))
    cv.shape(rect(cx - 0.015, cy - 0.01, cx + 0.015, cy + 0.10), '#8a5a34', bevel=0.005, gloss=0.3, shadow=0.2, outline=0.55)
    crown = union(ell(cx, cy - 0.04, 0.075), ell(cx - 0.05, cy + 0.0, 0.05), ell(cx + 0.05, cy + 0.0, 0.05))
    cv.shape(crown, '#4fae4a', bevel=0.025, depth=1.2, gloss=0.4, shadow=0.3, outline=0.6)
    return fin(cv, 'azure')


@reg()
def hz_tech_interstellar_laser_links():
    cv = Canvas(8303)
    deep(cv, '#010203', '#04080a', n=mw(22, 80))
    mx, my = 0.27, 0.73
    sx, sy = 0.80, 0.20
    gbeam(cv, (mx, my), (sx, sy), mw(0.013, 0.005), col='#30ff70', core='#d8ffe0', g=2.4, s=0.95)
    sunstar(cv, sx, sy, mw(0.026, 0.01), col='#fffaf0', glow='#ffe8b0', spikes=4, slen=mw(0.16, 0.1), sw=mw(0.008, 0.003), halo=5, rot0=10)
    t = 0.56
    px, py = mx + (sx - mx) * t, my + (sy - my) * t
    cv.add('#a0ffb0', line([(px - (sx - mx) * 0.08, py - (sy - my) * 0.08), (px, py)], mw(0.02, 0.008)) * 0.5)
    glow_pt(cv, px, py, mw(0.022, 0.009), '#80ff9a', g=2.5, s=1.0)
    face = rot(ell(mx, my, 0.19, 0.12), 45, mx, my)
    cv.shape(shift(face, 0.025, 0.03), '#3a404a', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.6)
    cv.shape(face, rgrad(mx - 0.06, my - 0.05, 0.26, '#e8f0f8', '#4a5868'), bevel=0.014, depth=-1, gloss=0.5, shadow=0, outline=0.6, grad=0)
    cv.shape(rot(ring(mx, my, 0.19, 0.12, mw(0.02, 0.01)), 45, mx, my), '#c0c8d2', bevel=0.006, gloss=0.6, shadow=0, outline=0.55)
    cv.shape(ell(mx, my, 0.03), '#4a5260', bevel=0.008, gloss=0.5, shadow=0, outline=0.5)
    cv.glow(ell(mx, my, 0.015), '#40ff80', 0.03, 0.9)
    return fin(cv, 'azure')


@reg()
def hz_tech_embryo_colonization():
    cv = Canvas(8304)
    field(cv, '#183456', '#03070e', 0.5, 0.48, 0.75)
    cv.glow(rrect(0.40, 0.22, 0.60, 0.80, 0.08), '#7fd0ff', 0.08, 0.45)
    vial = rrect(0.395, 0.20, 0.605, 0.82, 0.09)
    cv.over('#0c2a40', vial * 0.6)
    cv.over('#9fdcff', vial * vgrad('#000000', '#ffffff', 0.25, 0.85)[..., 0] * 0.35)
    n = noise(cv.rng, 40, 3)
    frost = vial * np.clip((n - 0.45) * 3, 0, 1) * np.clip(np.abs(XN - 0.5) / 0.105, 0, 1) ** 1.5
    cv.add('#e8f6ff', frost * 0.85)
    emb = union(ell(0.505, 0.52, 0.042, 0.048), line([(0.47, 0.54), (0.475, 0.58), (0.50, 0.595), (0.525, 0.585)], 0.026),
                ell(0.53, 0.50, 0.022))
    cv.add('#ffb0a8', blur(emb, 0.006) * 0.55)
    cv.add('#ffd8d0', emb * 0.3)
    cv.add('#ffffff', edge_of(vial, 0.008) * 0.55)
    cv.add('#ffffff', rrect(0.415, 0.26, 0.435, 0.74, 0.01) * 0.35)
    cv.shape(rrect(0.385, 0.13, 0.615, 0.225, 0.02), agrad('#f0f4f8', '#7a8494', 50), bevel=0.014, gloss=0.7, shadow=0.35, outline=0.6, grad=0)
    for y in (0.40, 0.70):
        cv.shape(rrect(0.37, y - 0.022, 0.63, y + 0.022, 0.012), agrad('#e0e6ee', '#6a7484', 50), bevel=0.008, gloss=0.7, shadow=0.35, outline=0.6, grad=0)
    cv.shape(rect(0.20, 0.36, 0.25, 0.86), '#8a94a4', bevel=0.01, gloss=0.6, shadow=0.35, outline=0.6)
    cv.shape(union(rect(0.23, 0.38, 0.38, 0.42), rect(0.23, 0.68, 0.38, 0.72)), '#9aa4b4', bevel=0.008, gloss=0.6, shadow=0.3, outline=0.6)
    glint(cv, 0.455, 0.30, mw(0.05, 0.03), '#ffffff', 0.95)
    return fin(cv, 'azure')


@reg()
def hz_tech_interstellar_deceleration():
    cv = Canvas(8305)
    deep(cv, '#010205', '#030818', n=mw(14, 60))
    cx, cy = 0.58, 0.50
    rng = cv.rng
    streaks = []
    for _ in range(mw(26, 70)):
        x, y = 0.55 + rng.random() * 0.45, rng.random()
        L_ = 0.04 + 0.05 * rng.random()
        streaks.append(((x, y), (x + L_, y)))
    cv.add('#c8d8ff', lines(streaks, mw(0.004, 0.0015)) * 0.35)
    fl = Z()
    for a in (0.12, 0.19, 0.26, 0.33):
        pts = []
        for i in range(91):
            th = 2 * math.pi * i / 90
            r = a * (1 - 0.42 * math.cos(th))
            pts.append((cx - a * 0.30 + r * math.cos(th) * 1.05, cy + r * math.sin(th) * 0.92))
        fl = union(fl, line(pts, mw(0.010, 0.004), soft=1.0))
    cv.glow(fl, '#3a7aff', mw(0.02, 0.01), 0.9)
    cv.add('#a8d0ff', fl * 0.95)
    craft(cv, cx, cy, mw(0.05, 0.03), col='#e8eef4', ang=0, panel='#3a4a7a')
    return fin(cv, 'azure')


# ======================================================================================== DV: ordinary buildings
@reg()
def hz_interstellar_dust_lab():
    cv = Canvas(8311)
    cv.fill(rgrad(0.45, 0.45, 0.75, '#22303e', '#05070a'))
    fx0, fy0, fx1, fy1 = 0.18, 0.40, 0.62, 0.82
    dx, dy = 0.16, -0.12
    top = polys([[(fx0, fy0), (fx1, fy0), (fx1 + dx, fy0 + dy), (fx0 + dx, fy0 + dy)]])
    side = polys([[(fx1, fy0), (fx1 + dx, fy0 + dy), (fx1 + dx, fy1 + dy), (fx1, fy1)]])
    front = rect(fx0, fy0, fx1, fy1)
    block = union(top, side, front)
    cv.glow(block, '#8fd0ff', 0.05, 0.35)
    cv.over('#a8d8f8', front * 0.42)
    cv.over('#c8eaff', top * 0.55)
    cv.over('#7ab0d8', side * 0.45)
    n = noise(cv.rng, 18, 3)
    cv.add('#e0f4ff', block * np.clip(n - 0.4, 0, 1) * 0.35)
    for (x, y, l, a) in ((0.27, 0.48, 0.20, -30), (0.40, 0.58, 0.16, -25), (0.30, 0.66, 0.13, -35), (0.50, 0.50, 0.12, -20)):
        t = math.radians(a)
        p1 = (x + l * math.cos(t), y - l * math.sin(t) * -1)
        tr = polys([[(x, y - 0.012), (x, y + 0.012), (x + l * math.cos(t), y + l * math.sin(-t))]])
        cv.over('#2a4a6a', tr * 0.75)
        cv.add('#ffffff', ell(x + l * math.cos(t), y + l * math.sin(-t), 0.008, soft=1.0) * 0.9)
    cv.add('#ffffff', edge_of(block, 0.006) * 0.55)
    tw = polys([[(0.98, 0.10), (1.02, 0.14), (fx1 + dx * 0.55 + 0.01, 0.43), (fx1 + dx * 0.55 - 0.01, 0.42)],
                [(0.90, 0.04), (0.94, 0.06), (fx1 + dx * 0.55 - 0.03, 0.62), (fx1 + dx * 0.55 - 0.05, 0.61)]])
    cv.shape(tw, agrad('#f0f4f8', '#6a7484', 40), bevel=0.008, gloss=0.8, shadow=0.4, outline=0.6, grad=0)
    return fin(cv, 'steel')


@reg()
def hz_rehearsal_habitat():
    cv = Canvas(8312)
    deep(cv, '#04060e', '#0c1430', n=mw(20, 80))
    K.ring_station(cv, 0.86, 0.20, 0.42, tilt=-14, col='#8a96a8')
    cv.mul(rmask(0.86, 0.2, 0.4), 0.25)
    d = drum(cv, 0.44, 0.58, 0.17, 0.60, 0.07, 14, '#b4bcc8', capcol='#6a7280')
    for t in (0.18, 0.40, 0.62, 0.84):
        cv.mul(d['hoop'](t, mw(0.008, 0.003)), 0.4)
    F = rotf(0.44, 0.58, 14)
    es = [F(-0.27 + i * 0.075, -0.07) for i in range(7)] + [F(-0.27 + i * 0.075, 0.03) for i in range(7)]
    wm = ells([(x, y, 0.018, 0.018) for (x, y) in es]) * d['side']
    cv.glow(wm, '#ffc860', 0.02, 0.6)
    cv.add('#ffe8a8', wm)
    fx, fy = F(0.10, -0.02)
    fwin = ell(fx, fy, 0.085)
    cv.shape(ring(fx, fy, 0.085, 0.085, 0.018), '#7a828e', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.6)
    cv.over('#ffd070', fwin * 0.95)
    cv.add('#fff4d0', fwin * rmask(fx, fy, 0.08))
    fam = Z()
    from icons_r2_ev import fig as fig2
    for (x, s) in ((fx - 0.035, 0.12), (fx + 0.025, 0.115), (fx - 0.002, 0.07)):
        m, _ = fig2(x, fy + 0.085, s, 1, 10, 10)
        fam = union(fam, m)
    cv.over('#2a1e14', fam * fwin)
    cv.glow(fwin, '#ffc060', 0.03, 0.5)
    return fin(cv, 'steel')


@reg()
def hz_founder_registry():
    cv = Canvas(8313)
    field(cv, '#163060', '#030818', 0.5, 0.5, 0.72)
    cx, cy = 0.5, 0.5
    cv.add('#8affb0', ring(cx, cy, 0.385, 0.385, mw(0.012, 0.005)) * 0.8)
    cv.glow(ring(cx, cy, 0.385, 0.385, 0.01), '#40d080', 0.02, 0.5)
    segs, ends = [], []

    def branch(x, y, a, L, d):
        x2, y2 = x + L * math.cos(a), y - L * math.sin(a)
        segs.append(((x, y), (x2, y2)))
        if d == 0:
            ends.append((x2, y2))
            return
        for da in (-0.42, 0.42):
            branch(x2, y2, a + da, L * 0.70, d - 1)
    branch(cx, cy + 0.33, math.pi / 2, 0.16, 4)
    tm = lines(segs, mw(0.011, 0.004))
    cv.glow(tm, '#3ad070', mw(0.015, 0.008), 0.7)
    cv.add('#a8ffc0', tm)
    glitter(cv, ends, mw(0.018, 0.008), '#ffffff', a=1.0, glow=0.5)
    return fin(cv, 'steel')


@reg()
def hz_optical_deep_space_terminal():
    cv = Canvas(8314)
    deep(cv, '#020304', '#06080c', n=mw(20, 80))
    cx, cy = 0.50, 0.46
    gbeam(cv, (cx, cy), (0.02, 0.0), mw(0.014, 0.006), col='#30ff70', core='#d8ffe0', g=2.4)
    pts = [(cx + (0.98 - cx) * t, cy + (0.08 - cy) * t) for t in (0.25, 0.45, 0.62, 0.80, 0.93)]
    glitter(cv, pts, mw(0.010, 0.004), '#fff0c0', a=0.8, glow=0.4)
    cv.shape(polys([[(cx - 0.16, 0.92), (cx + 0.16, 0.92), (cx + 0.10, 0.80), (cx - 0.10, 0.80)]]), '#5a626e', bevel=0.012, gloss=0.4, shadow=0.4, outline=0.6)
    yoke = union(lines([((cx - 0.30, cy + 0.02), (cx - 0.30, 0.74)), ((cx + 0.30, cy + 0.02), (cx + 0.30, 0.74))], mw(0.04, 0.016)),
                 polys([[(cx - 0.32, 0.72), (cx + 0.32, 0.72), (cx + 0.10, 0.82), (cx - 0.10, 0.82)]]))
    cv.shape(yoke, agrad('#c8d0dc', '#4a5260', 50), bevel=0.012, gloss=0.6, shadow=0.4, outline=0.6, grad=0)
    face = ell(cx, cy, 0.27, 0.24)
    cv.shape(face, '#2a3038', bevel=0.02, gloss=0.4, shadow=0.4, outline=0.6)
    segs = []
    for i in range(-3, 4):
        for j in range(-3, 4):
            x = cx + i * 0.07 + (j % 2) * 0.035
            y = cy + j * 0.062
            if (x - cx) ** 2 / 0.23 ** 2 + (y - cy) ** 2 / 0.20 ** 2 > 1:
                continue
            segs.append(hexpts(x, y, 0.036, math.pi / 6))
    sm = polys(segs) * face
    cv.shape(sm, rgrad(cx - 0.1, cy - 0.1, 0.4, '#f8ecc0', '#8a7438'), bevel=0.004, gloss=0.8, shadow=0, outline=0.5, grad=0, ow=mw(0.006, 0.003))
    cv.shape(ell(cx, cy, 0.035), '#3a404a', bevel=0.008, gloss=0.5, shadow=0, outline=0.55)
    cv.glow(ell(cx, cy, 0.015), '#40ff80', 0.03, 0.9)
    return fin(cv, 'steel')


@reg()
def hz_magsail_proving_ground():
    cv = Canvas(8315)
    deep(cv, '#020208', '#060a1a', n=mw(18, 70))
    cx, cy, rx, ry, a = 0.50, 0.46, 0.40, 0.15, -16
    rng = cv.rng
    st = [((0.70 + rng.random() * 0.3, y), (0.76 + rng.random() * 0.3, y)) for y in rng.random(mw(16, 40))]
    cv.add('#c8d8ff', lines(st, mw(0.004, 0.0015)) * 0.3)
    fl = Z()
    for k, s in enumerate((1.0, -1.0)):
        for f in (0.55, 0.85):
            p0 = tilt_pt(cx, cy, rx * f, ry * f, a, -math.pi / 2 * s)
            fl = union(fl, line(bez(p0, (p0[0] - 0.25, p0[1] - s * 0.18 * f), (p0[0] - 0.42, p0[1] - s * 0.05), 20), mw(0.007, 0.003)))
    cv.glow(fl, '#3a6aff', 0.015, 0.6)
    cv.add('#8ab8ff', fl * 0.6)
    back = oarc(cx, cy, rx, ry, a, 180, 360, mw(0.014, 0.006))
    front = oarc(cx, cy, rx, ry, a, 0, 180, mw(0.016, 0.007))
    cv.glow(back, '#5a9aff', 0.02, 0.6)
    cv.add('#c8e0ff', back * 0.7)
    sp = lines([((cx, cy), tilt_pt(cx, cy, rx, ry, a, t)) for t in (0.3, 1.9, 3.4, 5.0)], mw(0.004, 0.0015))
    cv.add('#9aa8c0', sp * 0.6)
    craft(cv, cx, cy, mw(0.04, 0.025), col='#e8eef4', ang=-16, panel='#3a4a7a')
    cv.glow(front, '#5a9aff', 0.025, 0.8)
    cv.shape(front, '#d8e8ff', bevel=0.003, gloss=0.6, shadow=0, outline=0.4, ow=mw(0.006, 0.003))
    cv.shape(rrect(0.70, 0.76, 0.88, 0.86, 0.02), '#9aa4b2', bevel=0.012, gloss=0.5, shadow=0.35, outline=0.6)
    K.dish(cv, 0.80, 0.76, 0.12, ang=-40)
    cv.add('#ffd890', rects([(0.72 + i * 0.04, 0.80, 0.74 + i * 0.04, 0.82) for i in range(4)]) * 0.8)
    return fin(cv, 'steel')


@reg()
def hz_embryo_cryobank():
    cv = Canvas(8316)
    cv.fill(vgrad('#1c2a3a', '#0a1018'))
    cv.over(vgrad('#2a3a4c', '#0e141c', 0.78, 1.0), band(0.78, 1.1))
    cv.add('#7fc8ff', band(0.60, 0.80) * 0.04)
    for i, (x, s) in enumerate(((0.79, 0.60), (0.63, 0.72), (0.44, 0.86), (0.22, 1.0))):
        w, hgt = 0.085 * s, 0.40 * s
        base = 0.86 + 0.02 * (1 - s)
        top = base - hgt
        body = rect(x - w, top, x + w, base)
        cv.shape(body, hgrad('#e0e6ee', '#5a6474', x - w, x + w), bevel=w * 0.25, gloss=0.6, shadow=0.35, outline=0.6, grad=0)
        for t in (0.3, 0.7):
            cv.mul(rect(x - w, top + hgt * t, x + w, top + hgt * t + 0.008), 0.35)
        cv.shape(ell(x, base, w, w * 0.30) * band(base, 2), '#5a6474', bevel=0, shadow=0, outline=0.4)
        if i == 2:
            cv.shape(ell(x, top, w, w * 0.32), '#0a1420', bevel=0.004, gloss=0.2, shadow=0, outline=0.55)
            lid = rot(ell(x + w * 0.9, top - w * 0.55, w * 1.0, w * 0.30), 55, x + w * 0.9, top - w * 0.55)
            cv.shape(lid, '#c8d0dc', bevel=0.008, gloss=0.6, shadow=0.3, outline=0.6)
            vp = Z()
            for k in range(6):
                vp = union(vp, ell(x - 0.02 + 0.03 * math.sin(k * 1.3), top - 0.05 - k * 0.055, 0.035 + k * 0.012, 0.028 + k * 0.008))
            cv.over('#f4faff', blur(vp, 0.012) * 0.75)
        else:
            lid = ell(x, top, w * 1.02, w * 0.32)
            cv.shape(lid, '#dfe8f2', bevel=0.008, gloss=0.6, shadow=0.2, outline=0.6)
            n = noise(cv.rng, 60, 2)
            cv.add('#ffffff', lid * np.clip((n - 0.4) * 3, 0, 1) * 0.7)
    return fin(cv, 'steel')


@reg()
def hz_seedship_fitting_dock():
    cv = Canvas(8317)
    deep(cv, '#03050a', '#0c1220', n=mw(18, 70))
    w = mw(0.011, 0.004)
    bk = union(girder((0.08, 0.20), (0.92, 0.20), 0.025, w, 10), girder((0.08, 0.86), (0.92, 0.86), -0.025, w, 10))
    cv.shape(bk, '#5a6474', bevel=0, shadow=0.2, outline=0.5, ow=0.004)
    seedship(cv, 0.48, 0.55, 0.80, 0.066, '#9aa4b4', ang=0, flash=0.0, open_doors=True)
    vx = 0.48 + 0.80 * 0.02
    arm = lines([((0.70, 0.22), (0.66, 0.36)), ((0.66, 0.36), (vx + 0.08, 0.44))], mw(0.024, 0.01))
    cv.shape(arm, '#e8a828', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.6)
    cv.shape(ell(0.66, 0.36, 0.022), '#3a404c', bevel=0.006, gloss=0.4, shadow=0, outline=0.55)
    can = rrect(vx + 0.065, 0.42, vx + 0.115, 0.50, 0.012)
    cv.shape(can, '#e8f4ff', bevel=0.01, gloss=0.7, shadow=0.3, outline=0.6)
    cv.glow(can, '#9fd8ff', 0.02, 0.5)
    fm = union(lines([((0.08, 0.20), (0.08, 0.86)), ((0.92, 0.20), (0.92, 0.86))], w * 1.4),
               girder((0.04, 0.16), (0.96, 0.16), 0.03, w * 1.2, 10), girder((0.04, 0.90), (0.96, 0.90), -0.03, w * 1.2, 10))
    cv.shape(fm, '#a8b4c4', bevel=0, shadow=0.3, outline=0.6, ow=0.005)
    for x in (0.08, 0.36, 0.64, 0.92):
        cv.glow(ell(x, 0.16, 0.012), '#ffc860', 0.03, 0.9)
        cv.glow(ell(x, 0.90, 0.012), '#ffc860', 0.03, 0.9)
    return fin(cv, 'steel')


# ======================================================================================== DV: markers and the Epilogue reward
@reg()
def hz_voyage_fleet_away():
    cv = Canvas(8321)
    deep(cv, '#010103', '#04060c', n=mw(30, 100))
    sx, sy = 0.17, 0.82
    sun(cv, sx, sy, 0.07, corona=1.5, reach=2.4, mid='#ffd040', edge='#f0a020', hot='#fffbe0')
    for i, (t, off) in enumerate(((0.30, -0.035), (0.48, 0.02), (0.66, -0.02), (0.84, 0.03))):
        x = sx + (0.86 - sx) * t + off
        y = sy + (0.18 - sy) * t - off * 0.6
        dx, dy = sx - x, sy - y
        ln = math.hypot(dx, dy)
        tl = 0.07 + 0.03 * i
        tx, ty = x + dx / ln * tl, y + dy / ln * tl
        cv.add('#ffd890', ribbon([(tx, ty), (x, y)], 0.0, mw(0.024, 0.01)) * 0.5)
        glow_pt(cv, x, y, mw(0.02, 0.008), '#fff2c8', g=2.4, s=0.9)
    return fin(cv, 'silver')


@reg()
def hz_voyage_landfall():
    cv = Canvas(8322)
    cv.fill(vgrad('#1a0606', '#6a2818', 0.0, 0.70))
    starfield(cv, mw(12, 40), 0.5, big=0, mask=np.clip((0.4 - YN) / 0.2, 0, 1))
    sun(cv, 0.28, 0.33, 0.14, corona=0.9, reach=1.2, edge='#701008', mid='#c83818', hot='#ff7a48', halo='#a02010', gran=0.05)
    gbeam(cv, (0.72, 0.52), (0.72, -0.05), mw(0.012, 0.005), col='#e8f0ff', core='#ffffff', g=2.6, s=1.0)
    hz_ = K.hills(cv, 0.68, '#7a2c18', amp=0.025)
    K.land(cv, '#a84a28', 0.72, rough=0.5)
    rng = cv.rng
    for _ in range(9):
        x, y = rng.random(), 0.78 + rng.random() * 0.18
        r = 0.012 + 0.02 * rng.random()
        cv.shape(ell(x, y, r * 1.4, r), '#6a2a16', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.4)
    K.dome_hab(cv, 0.42, 0.80, 0.36, glass='#ffd0a0', inner='#5a7a4a')
    K.mast(cv, 0.72, 0.82, 0.30, beacon='#ffffff')
    return fin(cv, 'silver')


def bubble(cx, cy, w, h, tail_dx, tail_dy):
    body = rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, h * 0.45)
    tx = cx + (w * 0.18 if tail_dx > 0 else -w * 0.18)
    tail = polys([[(tx - w * 0.08, cy + h * 0.35), (tx + w * 0.08, cy + h * 0.35), (tx + tail_dx, cy + h / 2 + tail_dy)]])
    return union(body, tail)


@reg()
def hz_voyage_long_conversation():
    cv = Canvas(8323)
    field(cv, '#142a5a', '#030818', 0.5, 0.5, 0.75, stars=mw(16, 60))
    sun(cv, 0.20, 0.20, 0.07, corona=1.2, reach=1.8, mid='#ffd040', edge='#f0a020', hot='#fffbe0')
    sun(cv, 0.80, 0.20, 0.065, corona=1.0, reach=1.8, edge='#801408', mid='#e04020', hot='#ff8a60', halo='#c02010')
    rng = cv.rng
    for (cx, cy, dx, col, glow_c) in ((0.31, 0.53, 0.07, '#ffe08a', '#ffb830'), (0.69, 0.62, -0.07, '#ffa090', '#ff5a40')):
        b = bubble(cx, cy, 0.34, 0.22, dx, 0.07)
        cv.glow(b, glow_c, 0.03, 0.45)
        cv.over(col, b * 0.16)
        e = edge_of(b, mw(0.012, 0.006))
        cv.add(col, e * 0.8)
        pts = []
        while len(pts) < 26:
            x, y = cx + (rng.random() - 0.5) * 0.32, cy + (rng.random() - 0.5) * 0.20
            if b[int(y * (U - 1)), int(X0 + x * (U - 1))] > 0.5:
                pts.append((x, y))
        glitter(cv, pts, mw(0.009, 0.004), lighten(col, 0.4), a=1.0, glow=0.5)
    dots = [(0.47 + i * 0.03, 0.57 + 0.02 * math.sin(i)) for i in range(3)]
    glitter(cv, dots, mw(0.008, 0.003), '#e8e0ff', a=0.7, glow=0.3)
    return fin(cv, 'gold')


# ======================================================================================== DV: wonders and projects
STAR_TINTS = ('#ffd8a0', '#ffffff', '#ff9a7a', '#bcd4ff', '#ffe8c0', '#ff7a5a', '#f8f0e0')


@reg(splash=True)
def hz_voyage_cartography():
    cv = Canvas(8501)
    rng = cv.rng
    if ICON:
        cv.fill(rgrad(0.52, 0.52, 0.75, '#1c2a4c', '#04070f'))
        cx, cy, R = 0.54, 0.54, 0.38
        disc = ell(cx, cy, R)
        cv.shape(disc, rgrad(cx - 0.1, cy - 0.1, 0.5, '#24365c', '#0a1428'), bevel=0.02, gloss=0.35, shadow=0.45, outline=0.6, grad=0)
        cv.shape(ring(cx, cy, R, R, 0.026), agrad('#f0f4f8', '#6a7484', 50), bevel=0.01, gloss=0.7, shadow=0, outline=0.55, grad=0)
        eng = Z()
        for r in (0.11, 0.20, 0.29):
            eng = union(eng, ring(cx, cy, r, r, mw(0.005, 0.002)))
        cv.add('#9ab0d0', eng * 0.4)
        stars_ = []
        for i in range(12):
            a = i * 2 * math.pi / 12 + rng.random() * 0.4
            r = 0.09 + 0.24 * rng.random()
            stars_.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        gold = 4
        lm = lines([((cx, cy), p) for i, p in enumerate(stars_) if i != gold], mw(0.005, 0.002))
        cv.add('#d8e2f0', lm * 0.6)
        cv.add('#d8e2f0', union(*[ring(x, y, 0.022, 0.022, mw(0.006, 0.0025)) for i, (x, y) in enumerate(stars_) if i != gold]) * 0.9)
        glitter(cv, [p for i, p in enumerate(stars_) if i != gold], mw(0.007, 0.003), '#ffffff', a=1.0, glow=0.2)
        gx, gy = stars_[gold]
        cv.add('#ffd060', line([(cx, cy), (gx, gy)], mw(0.008, 0.003)) * 0.9)
        cv.shape(ring(gx, gy, 0.032, 0.032, mw(0.012, 0.005)), '#f2c64e', bevel=0.003, gloss=0.6, shadow=0, outline=0.4)
        glow_pt(cv, gx, gy, mw(0.012, 0.005), '#ffd060', g=2.0, s=0.8)
        glow_pt(cv, cx, cy, mw(0.022, 0.009), '#fff0b0', g=2.0, s=0.9)
        return fin(cv, 'silver', 'silver')
    cv.fill(vgrad('#050a18', '#101c38'))
    # the long window on space with the Earth
    wm = rect(XMIN - 0.1, 0.05, XMAX + 0.1, 0.27)
    old = cv.img.copy()
    cv.fill(vgrad('#01030a', '#06102a', 0.05, 0.27))
    starfield(cv, 120, 0.8, big=2)
    orb(cv, 1.02, 0.42, 0.30, '#2a6ad0', light=(-0.8, -0.4, 0.4), amb=0.03, atmo='#8ac8ff')
    cv.img = old * (1 - wm[..., None]) + cv.img * wm[..., None]
    fr = union(rect(XMIN - 0.1, 0.035, XMAX + 0.1, 0.055), rect(XMIN - 0.1, 0.265, XMAX + 0.1, 0.29))
    for x in np.arange(-0.20, 1.3, 0.24):
        fr = union(fr, rect(x - 0.008, 0.05, x + 0.008, 0.27))
    cv.shape(fr, '#3a4660', bevel=0.006, gloss=0.4, shadow=0.4, outline=0.6)
    cv.add('#7ab0ff', band(0.27, 0.33) * vgrad('#ffffff', '#000000', 0.27, 0.33)[..., 0] * 0.12)
    # the floating map: a globe of the near stars with lines of light from the Sun at its centre
    cx, cy, R = 0.50, 0.50, 0.31
    for (ry, a) in ((0.11, 0), (0.31, 90), (0.20, 0)):
        cv.add('#6a8ad0', oring(cx, cy, R, ry, a, 0.0028) * 0.45)
    cv.add('#8aa8e0', ring(cx, cy, R, R, 0.0035) * 0.45)
    cv.add('#2a4a9a', ell(cx, cy, R, soft=40) * 0.45)
    pts = []
    for i in range(34):
        u, v = rng.random() * 2 - 1, rng.random() * 2 * math.pi
        rr_ = R * (0.25 + 0.75 * rng.random() ** 0.5)
        x = cx + rr_ * math.sqrt(1 - u * u) * math.cos(v)
        y = cy + rr_ * u * 0.85
        pts.append((x, y, rr_))
    for i, (x, y, rr_) in enumerate(pts[:16]):
        fade_beam(cv, (cx, cy), (x, y), 0.002, '#ffd890', s=1.0, f0=1.0, f1=0.6)
    for i, (x, y, rr_) in enumerate(pts):
        c = STAR_TINTS[i % len(STAR_TINTS)]
        glow_pt(cv, x, y, 0.008 + 0.005 * rng.random(), c, g=3.0, s=0.9)
        if i % 3 == 0:
            for k in range(2):
                a = rng.random() * 6.28
                cv.add('#c8d8ff', oring(x, y, 0.016 + k * 0.01, 0.006 + k * 0.004, 0, 0.0012) * 0.4)
                cv.add('#ffffff', ell(x + (0.016 + k * 0.01) * math.cos(a), y + (0.006 + k * 0.004) * math.sin(a), 0.0022, soft=1.0) * 0.8)
    glow_pt(cv, cx, cy, 0.012, '#fff0b0', g=4.0, s=1.0)
    # curved galleries with the scientists
    for (y0, sag_, col) in ((0.76, 0.04, '#1e2840'), (0.90, 0.06, '#26324e')):
        top = sag(XMIN - 0.1, y0, XMAX + 0.1, y0, sag_, 40)
        gm = polys([top + [(XMAX + 0.1, y0 + 0.20), (XMIN - 0.1, y0 + 0.20)]])
        cv.shape(gm, vgrad(col, '#06080e', y0, y0 + 0.2), bevel=0.006, gloss=0.3, shadow=0.45, outline=0.6)
        cv.add('#c8d8ff', line(top, 0.004) * 0.45)
        cv.add('#ffd890', line([(x, y + 0.012) for (x, y) in top], 0.003) * 0.25)
    lit = ('#9ab8ff', 0.0, -1.0, 0.5)
    for (x, y, s, d, arm) in ((-0.15, 0.82, 0.12, 1, (110, 140)), (-0.06, 0.825, 0.11, 1, 10), (0.16, 0.835, 0.11, 1, 15),
                              (0.84, 0.835, 0.115, -1, (120, 150)), (0.97, 0.83, 0.11, -1, 10), (1.13, 0.82, 0.12, -1, 20),
                              (0.05, 1.01, 0.15, 1, (100, 130)), (0.30, 1.02, 0.16, 1, 10), (0.72, 1.02, 0.15, -1, 15), (1.00, 1.01, 0.15, -1, (110, 140))):
        person(cv, x, y, s, '#3a4a6a', skin=SKINS[int(abs(x) * 20) % len(SKINS)], d=d, arm=arm, arm2=10, hat='hair', hatc='#2a1e14', lit=lit, sh=0.25)
    return fin(cv, 'silver', 'silver')


def probe(cv, x, y, s, ang=0.0, foil='#d8a840', dish='#f2efe6', sail=False):
    """A small precursor probe: a round dish antenna on a gold-foil bus, a short boom (and a folded sail)."""
    F = rotf(x, y, ang)
    if sail:
        cv.shape(polys([[F(-s * 0.9, -s * 0.12), F(-s * 0.3, -s * 0.12), F(-s * 0.3, s * 0.12), F(-s * 0.9, s * 0.12)]]), '#c8ccd4',
                 bevel=0, gloss=0.6, shadow=0, outline=0.5, ow=mw(0.006, 0.003))
    cv.shape(line([F(-s * 0.3, 0), F(s * 0.9, s * 0.25)], max(0.002, s * 0.05)), '#a8a49a', bevel=0, shadow=0, outline=0.35)
    cv.shape(polys([hexpts(*F(-s * 0.15, 0), s * 0.22, 0.0, 0.9, ang)]), foil, bevel=max(0.003, s * 0.06), gloss=0.6, shadow=0.2, outline=0.6)
    d = rot(ell(*F(s * 0.12, 0), s * 0.12, s * 0.42), ang, *F(s * 0.12, 0))
    cv.shape(d, dish, bevel=max(0.003, s * 0.08), gloss=0.6, shadow=0.2, outline=0.6)
    return d


@reg(splash=True)
def hz_voyage_precursors():
    cv = Canvas(8502)
    rng = cv.rng
    if ICON:
        cv.fill(vgrad('#030818', '#0c1c44'))
        starfield(cv, mw(22, 80), 0.8, big=1)
        sx, sy = 0.24, 0.76
        tr = []
        ps = []
        for k, (a, d) in enumerate(((18, 0.62), (34, 0.52), (50, 0.60), (66, 0.48), (82, 0.56))):
            t = math.radians(a)
            px, py = sx + d * math.cos(t), sy - d * math.sin(t)
            tr.append(((sx + 0.12 * math.cos(t), sy - 0.12 * math.sin(t)), (px, py)))
            ps.append((px, py, a))
        cv.add('#c8d8ff', lines(tr, mw(0.006, 0.002)) * 0.55)
        K.ring_station(cv, sx, sy, 0.34, tilt=-22, col='#d6dde6')
        for (px, py, a) in ps:
            probe(cv, px, py, 0.075, ang=a, foil='#e0b040')
        return fin(cv, 'silver', 'silver')
    cv.fill(vgrad('#010208', '#060c20'))
    starfield(cv, 130, 0.8, big=3)
    d = np.sqrt((XN - (-0.6)) ** 2 + (YN - 1.6) ** 2)
    n = noise(rng, 5, 3)
    cv.add('#e090c0', np.clip(1 - np.abs(d - 2.05 - (n - 0.5) * 0.06) / 0.10, 0, 1) ** 1.6 * 0.30)
    cv.add('#ffd0a0', np.clip(1 - np.abs(d - 2.05) / 0.012, 0, 1) * 0.18)
    sunstar(cv, -0.18, 0.12, 0.006, col='#fffaf0', glow='#ffd890', spikes=4, slen=0.08, sw=0.002, halo=8)
    hull = ell(-0.55, 1.35, 1.05, 0.95)
    cv.shape(hull, rgrad(-0.3, 0.5, 1.2, '#c8ced8', '#2a3038'), bevel=0.03, gloss=0.3, shadow=0.5, outline=0.6, grad=0)
    rimr = np.clip(1 - np.abs(np.sqrt(((XN + 0.55) / 1.05) ** 2 + ((YN - 1.35) / 0.95) ** 2) - 1) / 0.01, 0, 1)
    cv.add('#ffe8c0', rimr * 0.3)
    win = rrect(-0.20, 0.52, 0.12, 0.66, 0.02)
    cv.shape(win, '#ffcf80', bevel=0.006, depth=-1, gloss=0.3, shadow=0, outline=0.6)
    for (x, s) in ((-0.15, 0.10), (-0.07, 0.105), (0.02, 0.10), (0.08, 0.09)):
        m, _ = figure_sil(cv, x, 0.665, s, '#e8ecf0', d=1, arm=(40, 70) if x > 0 else 10, arm2=10)
    cv.mul(win * vgrad('#000000', '#ffffff', 0.52, 0.66)[..., 0], 0.25)
    cv.glow(win, '#ffc060', 0.03, 0.5)
    A, B = (0.10, 0.92), (0.62, 0.70)
    rack = girder(A, B, 0.035, 0.004, 12)
    cv.shape(rack, '#8a929e', bevel=0, shadow=0.3, outline=0.55)
    for i in range(6):
        t = (i + 0.5) / 6.0
        x, y = A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t - 0.045
        probe(cv, x, y, 0.045, ang=60, sail=True)
    path = [(0.72, 0.62), (0.86, 0.50), (0.98, 0.40), (1.08, 0.32), (1.16, 0.26)]
    for i, (x, y) in enumerate(path):
        s = 0.045 * (1 - 0.14 * i)
        probe(cv, x, y, s, ang=40, sail=True)
    cv.add('#c8d8ff', line([(0.66, 0.66)] + path, 0.0015) * 0.35)
    return fin(cv, 'silver', 'silver')


def beacon_ring(cv, cx, cy, rx, ry, ang, n, mr, beams, rng, back_dim=0.55, laser_r=0.02, lw=0.004, house=True):
    """The Beacon: a ring of great mirrors and laser housings (back half, central laser, front half) and its beams."""
    thetas = [2 * math.pi * i / n for i in range(n)]
    samp = []
    for k in range(120):
        t = 2 * math.pi * k / 120
        q = tilt_pt(cx, cy, rx, ry, ang, t)
        samp.append((t, math.atan2(q[1] - cy, q[0] - cx)))
    for (p1, col) in beams:
        phi = math.atan2(p1[1] - cy, p1[0] - cx)
        th = min(samp, key=lambda s_: abs(((s_[1] - phi) + math.pi) % (2 * math.pi) - math.pi))[0]
        p0 = tilt_pt(cx, cy, rx, ry, ang, th)
        fade_beam(cv, p0, p1, lw, col, s=0.9, f0=1.0, f1=0.55)
        glow_pt(cv, p1[0], p1[1], lw * 1.6, col, g=3.0, s=0.7)
    cv.add('#e0b050', oarc(cx, cy, rx, ry, ang, 180, 360, max(0.002, mr * 0.12)) * 0.5)

    def mirror(th, dim):
        x, y = tilt_pt(cx, cy, rx, ry, ang, th)
        k = 0.55 + 0.45 * abs(math.sin(th))
        m = polys([hexpts(x, y, mr, th * 0.3, k, ang + math.degrees(th) * 0.0)])
        cv.shape(m, agrad(lighten('#f2d070', 0.3 * dim), darken('#a07020', 1 - dim * 0.8), 45), bevel=max(0.003, mr * 0.15), gloss=0.7 * dim,
                 shadow=0.25, outline=0.6, ow=mw(0.008, 0.004), grad=0)
        cv.mul(m, 1 - dim)
        if house:
            hx, hy = tilt_pt(cx, cy, rx * 1.0, ry * 1.0, ang, th + math.pi / n)
            cv.shape(ell(hx, hy, mr * 0.32), '#c8ccd4', bevel=max(0.002, mr * 0.1), gloss=0.6, shadow=0.2, outline=0.6)
            cv.add('#fff0d0', ell(hx, hy, mr * 0.14, soft=1.0) * dim)
    for th in thetas:
        if math.sin(th) < 0:
            mirror(th, back_dim)
    glow_pt(cv, cx, cy, laser_r, '#fff4d8', g=4.0, s=1.0)
    sunstar(cv, cx, cy, laser_r * 0.6, col='#ffffff', glow='#ffe0a0', spikes=4, slen=laser_r * 6, sw=max(laser_r * 0.18, mw(0.006, 0.0015)), halo=4,
            strength=0.8, rot0=45)
    cv.add('#e0b050', oarc(cx, cy, rx, ry, ang, 0, 180, max(0.002, mr * 0.14)) * 0.8)
    for th in thetas:
        if math.sin(th) >= 0:
            mirror(th, 1.0)


@reg(splash=True)
def hz_voyage_finale():
    cv = Canvas(8503)
    rng = cv.rng
    cols = ('#ffd060', '#ffffff', '#9fd8ff', '#ff9a8a', '#b8ffb0', '#ffe0a0', '#d0b8ff')
    if ICON:
        cv.fill(rgrad(0.53, 0.53, 0.75, '#0e1e46', '#02040c'))
        starfield(cv, 22, 0.7, big=0)
        cx, cy = 0.54, 0.54
        beams = []
        for i in range(12):
            a = math.radians(i * 30 + 8)
            r = 0.40 + 0.04 * (i % 2)
            p1 = (cx + r * math.cos(a), cy + r * math.sin(a))
            if p1[0] < 0.30 and p1[1] < 0.30:
                p1 = (cx + 0.30 * math.cos(a), cy + 0.30 * math.sin(a))
            beams.append((p1, cols[i % len(cols)]))
        for (p1, col) in beams:
            fade_beam(cv, (cx, cy), p1, 0.008, col, s=0.85, f0=1.0, f1=0.6)
            glow_pt(cv, p1[0], p1[1], 0.012, col, g=2.0, s=0.7)
        beacon_ring(cv, cx, cy, 0.26, 0.17, -12, 8, 0.068, [], rng, back_dim=0.82, laser_r=0.04, lw=0.008)
        return fin(cv, 'gold', 'gold')
    cv.fill(vgrad('#01020a', '#08102a'))
    milkyway(cv, 0.55, 0.40, ang=-22, width=0.24, strength=0.2)
    starfield(cv, 140, 0.8, big=4)
    sunstar(cv, -0.16, 0.30, 0.007, col='#fffaf0', glow='#ffe0a0', spikes=4, slen=0.10, sw=0.0025, halo=8, strength=1.0)
    cx, cy = 0.56, 0.50
    beams = []
    ends = [(-0.20, 0.70), (0.02, 0.06), (0.30, -0.02), (0.62, 0.02), (0.96, 0.05), (1.22, 0.16), (1.24, 0.48), (1.20, 0.86),
            (0.92, 1.02), (0.50, 1.02), (0.12, 0.98), (-0.22, 0.12)]
    for i, p in enumerate(ends):
        beams.append((p, cols[i % len(cols)]))
    cv.add('#ffe0a0', ell(cx, cy, 0.30, 0.20, soft=60) * 0.12)
    cv.add('#ffd890', blur(oring(cx, cy, 0.44, 0.16, -9, 0.02), 0.03) * 0.35)
    beacon_ring(cv, cx, cy, 0.44, 0.16, -9, 16, 0.046, beams, rng, back_dim=0.78, laser_r=0.026, lw=0.0024)
    hx, hy = 1.02, 0.80
    K.ring_station(cv, hx, hy, 0.17, tilt=-10, col='#c8d0dc')
    cv.add('#c8d0dc', line([(hx - 0.06, hy - 0.02), tilt_pt(cx, cy, 0.44, 0.16, -9, 0.55)], 0.002) * 0.5)
    craft(cv, 0.22, 0.70, 0.02, col='#e8eef4', ang=20, panel='#3a4a7a', jetc='#9fd0ff')
    return fin(cv, 'gold', 'gold')


def tau_probe(cv, cx, cy, L, ang, s=1.0):
    """The TAU probe: shielded reactor at the stern, broad radiator fins amidships, telescope tube at the bow."""
    F = rotf(cx, cy, ang)
    R = lambda m: rot(m, ang, cx, cy)
    x0, x1 = cx - L / 2, cx + L / 2
    ex, ey = F(-L / 2 - L * 0.06, 0)
    cv.glow(R(ell(ex - L * 0.05, cy, L * 0.12, L * 0.035)), '#3a8aff', L * 0.08, 0.9)
    cv.add('#bfe0ff', R(ell(ex, cy, L * 0.04, L * 0.02, soft=2.0)) * 0.9)
    boom = R(rect(x0 + L * 0.06, cy - L * 0.008, x1 - L * 0.22, cy + L * 0.008))
    cv.shape(boom, '#9aa4b0', bevel=0, gloss=0.4, shadow=0.2, outline=0.55, ow=mw(0.006, 0.003))
    fins = R(polys([[(x0 + L * 0.30, cy - L * 0.01), (x0 + L * 0.62, cy - L * 0.01), (x0 + L * 0.58, cy - L * 0.16), (x0 + L * 0.36, cy - L * 0.16)],
                    [(x0 + L * 0.30, cy + L * 0.01), (x0 + L * 0.62, cy + L * 0.01), (x0 + L * 0.58, cy + L * 0.16), (x0 + L * 0.36, cy + L * 0.16)]]))
    cv.shape(fins, agrad('#5a5e66', '#22252a', 40), bevel=0, gloss=0.3, shadow=0.25, outline=0.6, grad=0, ow=mw(0.007, 0.003))
    cv.add('#ff6a40', edge_of(fins, mw(0.01, 0.004)) * 0.35)
    cv.mul(R(lines([((x0 + L * (0.33 + 0.04 * k), cy - L * 0.16), (x0 + L * (0.33 + 0.04 * k), cy + L * 0.16)) for k in range(7)], mw(0.004, 0.0015))) * fins, 0.4)
    sh = R(polys([[(x0 + L * 0.10, cy - L * 0.03), (x0 + L * 0.16, cy - L * 0.075), (x0 + L * 0.16, cy + L * 0.075), (x0 + L * 0.10, cy + L * 0.03)]]))
    cv.shape(sh, '#c8a050', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.6)
    rc = R(rrect(x0 + L * 0.02, cy - L * 0.03, x0 + L * 0.11, cy + L * 0.03, L * 0.01))
    cv.shape(rc, '#8a8478', bevel=0.006, gloss=0.5, shadow=0.2, outline=0.6)
    tube = R(rrect(x1 - L * 0.26, cy - L * 0.045, x1, cy + L * 0.045, L * 0.012))
    cv.shape(tube, '#eef0f4', bevel=L * 0.02, depth=1.3, gloss=0.6, shadow=0.3, outline=0.6)
    cv.shape(R(ell(x1, cy, L * 0.012, L * 0.042)), '#1a1e26', bevel=0.003, gloss=0.5, shadow=0, outline=0.5)
    cv.shape(R(rect(x1 - L * 0.30, cy - L * 0.055, x1 - L * 0.25, cy + L * 0.055)), '#c8a050', bevel=0.004, gloss=0.6, shadow=0, outline=0.55)


@reg(splash=True)
def hz_tau_mission():
    cv = Canvas(8504)
    if ICON:
        deep(cv, '#010205', '#050a18', n=mw(26, 90))
        tau_probe(cv, 0.50, 0.55, 0.86, 28)
        return fin(cv, 'gold', 'gold')
    cv.fill(vgrad('#000104', '#03060e'))
    starfield(cv, 160, 1.0, big=6)
    sx, sy = 0.02, 0.84
    cv.add('#ffe8c0', rot(ell(sx, sy, 0.30, 0.02, soft=30), 12, sx, sy) * 0.18)
    cv.add('#ffe0b0', blur(oring(sx, sy, 0.15, 0.04, 12, 0.008), 0.01) * 0.45)
    sunstar(cv, sx, sy, 0.006, col='#fffaf0', glow='#ffe0a0', spikes=4, slen=0.06, sw=0.002, halo=8, strength=0.9)
    tau_probe(cv, 0.62, 0.44, 0.78, 22)
    return fin(cv, 'gold', 'gold')


@reg(splash=True)
def hz_long_rehearsal():
    cv = Canvas(8505)
    rng = cv.rng
    if ICON:
        deep(cv, '#04060e', '#0c1430', n=mw(20, 80))
        K.ring_station(cv, 0.84, 0.18, 0.26, tilt=-12, col='#8a96a8')
        ang = 16
        d = drum(cv, 0.47, 0.60, 0.16, 0.80, 0.06, ang, '#b8c0cc', capcol='#6a7280')
        F = rotf(0.47, 0.60, ang)
        wm = ells([(*F(-0.34 + i * 0.07, -0.10), 0.012, 0.012) for i in range(3)] + [(*F(0.20 + i * 0.07, -0.10), 0.012, 0.012) for i in range(3)]) * d['side']
        cv.add('#ffe8a8', wm)
        cut = rot(rrect(0.47 - 0.15, 0.60 - 0.12, 0.47 + 0.15, 0.60 + 0.10, 0.03), ang, 0.47, 0.60)
        cv.shape(cut, '#6a7280', bevel=0.008, depth=-1, gloss=0.3, shadow=0, outline=0.6)
        inner = rot(rrect(0.47 - 0.13, 0.60 - 0.10, 0.47 + 0.13, 0.60 + 0.08, 0.025), ang, 0.47, 0.60)
        cv.over(vgrad('#ffe8a8', '#4f9a3c', 0.50, 0.66), inner)
        fx, fy = F(0.0, 0.0)
        cv.over('#6ab84a', rot(ell(fx, fy + 0.02, 0.10, 0.04), ang, fx, fy) * inner)
        pts = [tilt_pt(fx, fy + 0.015, 0.085, 0.032, ang, t) for t in np.linspace(0, 2 * math.pi, 9, endpoint=False)]
        fm = ells([(x, y - 0.012, 0.007, 0.007) for x, y in pts]) * inner
        bm = rects([(x - 0.006, y - 0.006, x + 0.006, y + 0.012) for x, y in pts]) * inner
        cv.over('#7a3a2a', bm)
        cv.over('#e8b890', fm)
        tal = []
        for g in range(4):
            gx0 = -0.05 + g * 0.075
            for k in range(4):
                tal.append((F(gx0 + k * 0.011, 0.075), F(gx0 + k * 0.011, 0.11)))
            tal.append((F(gx0 - 0.005, 0.11), F(gx0 + 0.04, 0.072)))
        cv.over('#2a3040', lines(tal, mw(0.007, 0.003)) * d['side'] * 0.8)
        return fin(cv, 'gold', 'gold')
    H_ = habitat(cv, pal='gold', eye=0.10, vx=0.50, vy=0.40, f=0.50, L=6.0, windows=((180, 16), (60, 6), (300, 6)), city=0.10,
                 forest=0.22, water=0.08, seed=7, hmax=0.6, haze=3.6)
    gx, gy = 0.50, 0.86
    cv.over('#7ac850', ell(gx, gy, 0.62, 0.11, soft=6) * band(0.74, 1.2) * 0.95)
    cv.add('#fff4c0', ell(gx, gy, 0.5, 0.08, soft=30) * 0.2)
    xs = [gx + 0.58 * math.cos(t) for t in np.linspace(0.15, math.pi - 0.15, 26)]
    cols = ('#c84a3a', '#3a6ab8', '#e8c040', '#4a9a5a', '#a85ac0', '#f08a40', '#e8e4dc')
    crowd(cv, [x for x in xs], 0.86, 0.12, cols, rng, arms=(20, 150), sh=0.25, jit=0.03)
    crowd(cv, [gx - 0.70 + i * 0.07 for i in range(21)], 0.97, 0.16, cols[::-1], rng, arms=(30, 170), sh=0.3, jit=0.03)
    cv.shape(rect(gx - 0.004, 0.66, gx + 0.004, 0.86), '#8a5a34', bevel=0.002, shadow=0.2, outline=0.4)
    for k, c in enumerate(('#e84a3a', '#f0c040', '#3a8ae8', '#40c060')):
        a = math.radians(200 + k * 35)
        pts = sag(gx, 0.665, gx + 0.30 * math.cos(a) * (-1 if k > 1 else 1), 0.74, 0.03, 12)
        cv.add(c, line(pts, 0.0025) * 0.8)
    ax, ay, _ = axis_pt(H_, 5.6)
    cv.shape(rrect(ax - 0.05, ay + 0.020, ax + 0.05, ay + 0.055, 0.006), '#fff0c0', bevel=0.003, gloss=0.4, shadow=0, outline=0.5)
    for k in range(3):
        cv.over('#3a2a1a', ell(ax - 0.03 + k * 0.03, ay + 0.04, 0.006, 0.012))
    return fin(cv, 'gold', 'gold')


def emitter_r(cv, x, y, r, shield_dir=1):
    """A round laser turret with a dark sunshield behind it."""
    cv.shape(polys([[(x + shield_dir * r * 0.9, y - r * 1.5), (x + shield_dir * r * 1.4, y - r * 1.2), (x + shield_dir * r * 1.4, y + r * 1.2),
                     (x + shield_dir * r * 0.9, y + r * 1.5)]]), '#2a2420', bevel=0.003, gloss=0.3, shadow=0.2, outline=0.6)
    cv.shape(ell(x, y, r), agrad('#e8dcc0', '#6a5430', 45), bevel=max(0.003, r * 0.2), gloss=0.6, shadow=0.25, outline=0.6, grad=0)
    lens = ell(x, y, r * 0.64)
    cv.glow(lens, '#fff0a0', r * 1.3, 1.0)
    cv.shape(lens, rgrad(x - r * 0.2, y - r * 0.2, r * 0.8, '#ffffff', '#ffd040'), bevel=max(0.002, r * 0.12), gloss=0.8, shadow=0,
             outline=0.4, grad=0)


@reg(splash=True)
def hz_rendezvous_laser():
    cv = Canvas(8506)
    if ICON:
        cv.fill(vgrad('#020101', '#060302'))
        starfield(cv, 18, 0.6, big=0)
        sun(cv, 1.10, 0.74, 0.46, corona=1.3, reach=0.7)
        tm = girder((0.40, 0.92), (0.80, 0.50), 0.05, 0.014, 8)
        cv.shape(tm, '#9a8a6a', bevel=0, shadow=0.3, outline=0.6)
        for (x, y, r) in ((0.50, 0.79, 0.068), (0.66, 0.63, 0.068), (0.62, 0.80, 0.055)):
            emitter_r(cv, x, y, r, shield_dir=1)
        sx, sy = 0.34, 0.25
        ex, ey = 0.57, 0.70
        m = line([(ex, ey), (sx, sy)], 0.034, soft=1.0)
        cv.glow(m, '#ff9a20', 0.09, 0.8)
        cv.glow(m, '#ffe060', 0.03, 1.0)
        cv.add('#fffbe8', m)
        cv.glow(ell(ex, ey, 0.04), '#fff4c0', 0.06, 1.0)
        cv.glow(ell(sx, sy, 0.05), '#ffffff', 0.05, 0.9)
        cv.shape(rot(ell(sx, sy, 0.06, 0.042), 30, sx, sy), rgrad(sx - 0.015, sy - 0.015, 0.07, '#ffffff', '#c8c0b0'), bevel=0.004, gloss=0.6,
                 shadow=0, outline=0.55, grad=0)
        cv.shape(rot(ell(sx - 0.012, sy - 0.006, 0.024, 0.017), 30, sx, sy), '#fffaf0', bevel=0.003, gloss=0.8, shadow=0, outline=0.5)
        return fin(cv, 'gold', 'gold')
    cv.fill(vgrad('#010101', '#050303'))
    starfield(cv, 110, 0.8, big=3)
    sun(cv, 1.62, 0.62, 0.62, corona=1.2, reach=0.7, gs=90)
    A, B = (1.10, 0.86), (0.10, 0.62)
    ang = math.degrees(math.atan2(-(B[1] - A[1]), B[0] - A[0]))
    P = rotf(A[0], A[1], ang)
    Ln = math.hypot(B[0] - A[0], B[1] - A[1])
    rad = polys([[P(0.02, 0.03), P(Ln * 0.96, 0.03), P(Ln * 0.96 - 0.02, 0.10), P(0.04, 0.10)]])
    cv.shape(rad, '#3a2420', bevel=0, gloss=0.2, shadow=0.3, outline=0.6)
    cv.add('#c03a20', rad * 0.45)
    cv.over('#1a100c', lines([(P(Ln * t, 0.03), P(Ln * t - 0.01, 0.10)) for t in np.linspace(0.03, 0.95, 40)], 0.0018) * rad * 0.6)
    cv.add('#ff5a30', edge_of(rad, 0.004) * 0.5)
    tm = girder(P(0, -0.012), P(Ln, -0.012), 0.024, 0.004, 40)
    cv.shape(tm, '#b89a60', bevel=0, shadow=0.2, outline=0.5)
    cv.add('#ffe0a0', np.clip(tm - shift(tm, -0.003, 0.003), 0, 1) * 0.6)
    ems = [P(Ln * t, -0.06) for t in np.linspace(0.06, 0.94, 7)]
    for (x, y) in ems:
        emitter_r(cv, x, y, 0.042, shield_dir=1)
    sx, sy = -0.08, 0.18
    m = line([ems[-1], (sx, sy)], 0.022, soft=1.0)
    cv.glow(m, '#ff9a20', 0.10, 0.8)
    cv.glow(m, '#ffe060', 0.035, 1.0)
    cv.add('#fffbe8', m)
    cv.glow(ell(ems[-1][0], ems[-1][1], 0.05), '#fff4c0', 0.08, 1.0)
    for (x, y) in ems[:-1]:
        cv.add('#fff0b0', line([(x, y), ems[-1]], 0.003, soft=1.0) * 0.6)
    cv.glow(ell(sx, sy, 0.10), '#ffffff', 0.10, 0.8)
    outer = rot(ell(sx, sy, 0.12, 0.085), -20, sx, sy)
    cv.shape(outer, rgrad(sx - 0.04, sy - 0.03, 0.14, '#ffffff', '#d8d0c0'), bevel=0.004, gloss=0.6, shadow=0, outline=0.5, grad=0)
    cv.shape(rot(ring(sx, sy, 0.12, 0.085, 0.004), -20, sx, sy), '#8a8070', bevel=0, shadow=0, outline=0.3)
    inner = rot(ell(sx - 0.03, sy - 0.008, 0.042, 0.03), -20, sx, sy)
    cv.glow(inner, '#fff4c0', 0.03, 0.9)
    cv.shape(inner, '#fffaf0', bevel=0.003, gloss=0.8, shadow=0, outline=0.5)
    return fin(cv, 'gold', 'gold')


@reg(splash=True)
def hz_proj_dv_near_star_census():
    cv = Canvas(8507)
    rng = cv.rng
    if ICON:
        cv.fill(rgrad(0.5, 0.45, 0.8, '#5a3a24', '#160c06'))
        L_ = polys([[(0.08, 0.30), (0.49, 0.36), (0.49, 0.86), (0.10, 0.80)]])
        R_ = polys([[(0.51, 0.36), (0.92, 0.30), (0.90, 0.80), (0.51, 0.86)]])
        cv.shape(polys([[(0.06, 0.32), (0.50, 0.38), (0.94, 0.32), (0.93, 0.84), (0.50, 0.90), (0.07, 0.84)]]), '#5a2a1a', bevel=0.01, gloss=0.3, shadow=0.45, outline=0.6)
        for pg in (L_, R_):
            cv.shape(pg, vgrad('#fbf2dc', '#d8c8a2', 0.3, 0.86), bevel=0.01, gloss=0.2, shadow=0, outline=0.55)
        cv.mul(np.clip(1 - np.abs(XN - 0.5) / 0.05, 0, 1) * union(L_, R_), 0.3)
        st_, ink = [], []
        for (x0, x1, sk) in ((0.13, 0.45, -1), (0.55, 0.87, 1)):
            for r in range(6):
                y = 0.42 + r * 0.068
                yy = y + sk * 0.0 + (0.0 if sk > 0 else 0.0)
                st_.append((x0 + 0.02, yy - (0.01 if sk < 0 else 0.0) * 0))
                ink.append(((x0 + 0.05, yy), (x1 - 0.02 - 0.06 * ((r * 3) % 4) / 3.0, yy)))
        cv.over('#2a2018', lines(ink, mw(0.008, 0.003)) * 0.75)
        sm = polys([[(x + 0.016 * math.cos(-math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45),
                      y + 0.016 * math.sin(-math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45)) for k in range(10)] for (x, y) in st_])
        cv.shape(sm, '#e8b030', bevel=0.003, gloss=0.6, shadow=0, outline=0.5, ow=mw(0.005, 0.0025))
        gx, gy = st_[8]
        lx, ly, lr = gx + 0.03, gy - 0.02, 0.13
        lens = ell(lx, ly, lr)
        cv.shape(line([(lx + lr * 0.7, ly + lr * 0.7), (lx + lr * 1.55, ly + lr * 1.55)], 0.05), '#6a3a1e', bevel=0.012, gloss=0.5, shadow=0.4, outline=0.6)
        cv.over('#fff8e8', lens * 0.35)
        big = star(gx + (gx - lx) * 0.5, gy + (gy - ly) * 0.5, 0.05, 5, 0.45)
        cv.shape(big * lens, '#f2b830', bevel=0.006, gloss=0.6, shadow=0, outline=0.5)
        cv.add('#ffffff', ell(lx - lr * 0.4, ly - lr * 0.4, lr * 0.3, lr * 0.18, soft=4) * lens * 0.5)
        cv.shape(ring(lx, ly, lr, lr, 0.024), agrad('#ffe48a', '#9a6418', 50), bevel=0.01, gloss=0.7, shadow=0.4, outline=0.6, grad=0)
        return fin(cv, 'gold', 'gold')
    vx, vy = 0.50, 0.46
    cv.fill(vgrad('#060a18', '#120e10'))
    rows = 7
    pts, tags = [], []
    for side in (-1, 1):
        for zi, z in enumerate((1.0, 1.35, 1.8, 2.4, 3.2, 4.3, 5.8)):
            x = vx + side * 0.95 / z
            for r in range(rows):
                y = vy + (-0.42 + r * 0.115) / z
                pts.append((x, y, 0.016 / z))
                tags.append((x - 0.022 / z, y + 0.024 / z, x + 0.022 / z, y + 0.030 / z))
    wl = polys([[(XMIN - 0.1, -0.1), (vx - 0.95 / 6.5, vy - 0.48 / 6.5), (vx - 0.95 / 6.5, vy + 0.40 / 6.5), (XMIN - 0.1, 1.1)]])
    wr = polys([[(XMAX + 0.1, -0.1), (vx + 0.95 / 6.5, vy - 0.48 / 6.5), (vx + 0.95 / 6.5, vy + 0.40 / 6.5), (XMAX + 0.1, 1.1)]])
    cv.over(hgrad('#2a2018', '#100c0a', XMIN, 0.4), wl)
    cv.over(hgrad('#100c0a', '#2a2018', 0.6, XMAX), wr)
    floor = polys([[(XMIN - 0.1, 1.1), (vx - 0.95 / 6.5, vy + 0.40 / 6.5), (vx + 0.95 / 6.5, vy + 0.40 / 6.5), (XMAX + 0.1, 1.1)]])
    cv.over(vgrad('#3a2414', '#6a4424', vy, 1.0), floor)
    ceil = polys([[(XMIN - 0.1, -0.1), (vx - 0.95 / 6.5, vy - 0.48 / 6.5), (vx + 0.95 / 6.5, vy - 0.48 / 6.5), (XMAX + 0.1, -0.1)]])
    cv.over(vgrad('#04081a', '#0e1a3c', 0.0, vy), ceil)
    sl = polys([[(vx - 0.30, -0.1), (vx - 0.02, vy - 0.07), (vx + 0.02, vy - 0.07), (vx + 0.30, -0.1)]])
    old = cv.img.copy()
    starfield(cv, 160, 0.9, big=2)
    cv.img = old * (1 - sl[..., None]) + cv.img * sl[..., None]
    for i, (x, y, r) in enumerate(pts):
        c = STAR_TINTS[i % len(STAR_TINTS)]
        cv.glow(ell(x, y, r), c, r * 1.5, 0.6)
        cv.add(lighten(c, 0.3), ell(x, y, r, soft=1.0))
    cv.add('#ffd890', rects(tags, soft=1.0) * 0.6)
    cv.add('#ffc870', blur(floor * vgrad('#000000', '#ffffff', vy, 1.0)[..., 0], 0.03) * 0.15)
    mx, my = 0.50, 0.70
    cv.shape(polys([[(mx - 0.05, 0.92), (mx + 0.05, 0.92), (mx + 0.02, 0.76), (mx - 0.02, 0.76)]]), '#5a3a20', bevel=0.008, gloss=0.4, shadow=0.4, outline=0.6)
    cv.add('#9ab8ff', ell(mx, my, 0.10, soft=20) * 0.25)
    for k in range(18):
        a, r = rng.random() * 6.28, 0.09 * rng.random() ** 0.5
        glow_pt(cv, mx + r * math.cos(a), my + r * math.sin(a) * 0.8, 0.004, STAR_TINTS[k % 7], g=2.5, s=0.6)
    cv.add('#ffd890', oring(mx, my, 0.10, 0.03, -10, 0.0025) * 0.7)
    cv.add('#ffd890', oring(mx, my, 0.10, 0.10, 0, 0.0025) * 0.5)
    for (x0, y0, s, d) in ((-0.10, 0.98, 0.20, 1), (1.10, 0.98, 0.20, -1)):
        lad = lines([((x0 - 0.04 * d, y0), (x0 + 0.02 * d, 0.30)), ((x0 + 0.04 * d, y0), (x0 + 0.10 * d, 0.30))] +
                    [((x0 - 0.04 * d + 0.06 * d * t, y0 - (y0 - 0.30) * t), (x0 + 0.04 * d + 0.06 * d * t, y0 - (y0 - 0.30) * t)) for t in np.linspace(0.1, 0.9, 7)], 0.006)
        cv.shape(lad, '#8a6038', bevel=0.003, gloss=0.4, shadow=0.3, outline=0.55)
    person(cv, -0.08, 0.66, 0.17, '#4a3a5a', skin='#c8906a', d=-1, arm=(150, 170), arm2=(40, 60), hat='hair', hatc='#2a1e14', sh=0.3)
    person(cv, 1.08, 0.70, 0.17, '#2a4a6a', skin='#e8b890', d=1, arm=(140, 160), arm2=20, hat='bun', hatc='#5a3a1a', sh=0.3)
    for (x, d) in ((0.22, 1), (0.78, -1)):
        cv.shape(rect(x - 0.09, 0.84, x + 0.09, 0.87), '#6a4424', bevel=0.004, gloss=0.4, shadow=0.35, outline=0.6)
        cv.shape(rect(x - 0.08, 0.87, x - 0.07, 0.98), '#4a2e18', bevel=0.002, shadow=0.2, outline=0.4)
        cv.shape(rect(x + 0.07, 0.87, x + 0.08, 0.98), '#4a2e18', bevel=0.002, shadow=0.2, outline=0.4)
        cv.glow(ell(x + 0.05 * d, 0.80, 0.02), '#ffc060', 0.05, 0.6)
        cv.shape(polys([[(x + 0.04 * d, 0.84), (x + 0.06 * d, 0.84), (x + 0.075 * d, 0.79), (x + 0.025 * d, 0.79)]]), '#e8c070', bevel=0.003, gloss=0.5, shadow=0, outline=0.5)
        from icons_r2_ev import sitter
        sitter(cv, x - 0.04 * d, 0.90, 0.17, '#3a4a6a', skin='#a06a44', d=d, arm='fwd', hat='hair', hatc='#1a120c', sh=0.3)
    return fin(cv, 'gold', 'gold')


@reg(splash=True)
def hz_proj_dv_founders_charter():
    cv = Canvas(8508)
    rng = cv.rng
    if ICON:
        cv.fill(rgrad(0.5, 0.45, 0.8, '#1e3460', '#050a18'))
        ang = 6
        pg = rot(rect(0.18, 0.16, 0.80, 0.86), ang, 0.5, 0.5)
        cv.shape(pg, vgrad('#fbf2da', '#d8c49a', 0.16, 0.86), bevel=0.012, gloss=0.2, shadow=0.45, outline=0.6)
        for y in (0.16, 0.86):
            cv.shape(rot(rrect(0.15, y - 0.03, 0.83, y + 0.03, 0.03), ang, 0.5, 0.5), '#e8d8b0', bevel=0.014, gloss=0.4, shadow=0.3, outline=0.6)
        F = rotf(0.5, 0.5, ang)
        txt = []
        for r in range(5):
            y = -0.24 + r * 0.06
            w = 0.24 if r else 0.18
            txt.append((F(-0.10 - 0.0, y), F(0.24 - (0.06 if r == 4 else 0), y)))
        cv.over('#6a4024', lines(txt, mw(0.009, 0.0035)) * 0.7)
        sig = []
        for k in range(8):
            x0 = -0.22 + (k % 4) * 0.12
            y0 = 0.13 + (k // 4) * 0.09
            pts = [F(x0 + 0.012 * i, y0 + 0.012 * math.sin(i * 1.7 + k)) for i in range(8)]
            sig.append(pts)
        cv.over('#3a2a5a', union(*[line(p, mw(0.007, 0.0028)) for p in sig]) * 0.85)
        sx, sy = F(-0.21, -0.17)
        ship = lines([((sx - 0.05, sy + 0.02), (sx + 0.05, sy - 0.02)), ((sx - 0.02, sy - 0.02), (sx - 0.02, sy + 0.035)), ((sx + 0.025, sy - 0.035), (sx + 0.03, sy + 0.015))],
                     mw(0.008, 0.003))
        cv.over('#2a5aa8', ship * 0.9)
        q = [(0.60, 0.80), (0.95, 0.25)]
        vane = polys([[(0.60, 0.80), (0.70, 0.56), (0.86, 0.30), (0.97, 0.20), (0.90, 0.34), (0.76, 0.60)]])
        cv.shape(vane, vgrad('#ffffff', '#c8ccd8', 0.2, 0.8), bevel=0.012, gloss=0.4, shadow=0.4, outline=0.6)
        cv.over('#9aa0b0', line([(0.62, 0.77), (0.93, 0.24)], mw(0.008, 0.003)) * 0.8)
        cv.shape(line([(0.585, 0.83), (0.61, 0.78)], 0.012), '#3a2a1a', bevel=0.003, shadow=0, outline=0.4)
        return fin(cv, 'gold', 'gold')
    cv.fill(vgrad('#0c1428', '#2a1e18'))
    fl = polys([sag(XMIN - 0.1, 0.70, XMAX + 0.1, 0.70, 0.06, 40)[::-1] + [(XMIN - 0.1, 0.55), (XMAX + 0.1, 0.55)]])
    cv.over(vgrad('#2a2030', '#1a1420', 0.0, 0.7), band(-0.1, 0.70))
    floor = polys([[(XMIN - 0.1, 0.62), (0.2, 0.70), (0.8, 0.70), (XMAX + 0.1, 0.62), (XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)]])
    cv.over(vgrad('#5a3e28', '#2a1a10', 0.62, 1.0), floor)
    wx, wy, wr = 0.50, 0.24, 0.17
    wm = ell(wx, wy, wr)
    old = cv.img.copy()
    cv.fill(vgrad('#01030c', '#081434', wy - wr, wy + wr))
    starfield(cv, 220, 1.0, big=3)
    milkyway(cv, wx, wy, ang=-30, width=0.08, strength=0.2, lane=False)
    cv.img = old * (1 - wm[..., None]) + cv.img * wm[..., None]
    cv.shape(ring(wx, wy, wr, wr, 0.025), '#8a7a5a', bevel=0.008, gloss=0.6, shadow=0.4, outline=0.6)
    cv.add('#ffd890', ell(0.5, 0.62, 0.9, 0.3, soft=40) * 0.18)
    for x in (-0.12, 0.18, 0.82, 1.12):
        cv.glow(ell(x, 0.40, 0.03), '#ffb850', 0.06, 0.7)
        cv.shape(ell(x, 0.40, 0.022, 0.03), '#ffe8b0', bevel=0.006, gloss=0.6, shadow=0, outline=0.4)
    from icons_r6_ships import worldship
    cv.add('#c8ccd4', lines([((0.40, 0.0), (0.42, 0.08)), ((0.60, 0.0), (0.58, 0.08))], 0.002) * 0.6)
    worldship(cv, 0.50, 0.10, 0.22, 0.012, '#e0a030', ang=0)
    tb = polys([[(0.10, 0.70), (0.90, 0.70), (0.96, 0.78), (0.04, 0.78)]])
    cv.shape(tb, vgrad('#7a4a28', '#4a2a14', 0.70, 0.78), bevel=0.008, gloss=0.4, shadow=0.45, outline=0.6)
    ch = polys([[(0.16, 0.705), (0.84, 0.705), (0.88, 0.755), (0.12, 0.755)]])
    cv.shape(ch, '#f6ead0', bevel=0.004, gloss=0.3, shadow=0.2, outline=0.5)
    cv.over('#c8a040', rects([(0.18, 0.712, 0.82, 0.716), (0.15, 0.745, 0.85, 0.749)]) * 0.8)
    cv.over('#6a4a2a', lines([((0.22 + i * 0.05, 0.725), (0.25 + i * 0.05, 0.725)) for i in range(12)] +
                             [((0.20 + i * 0.05, 0.735), (0.24 + i * 0.05, 0.735)) for i in range(13)], 0.0018) * 0.7)
    cols = ('#c84a3a', '#3a6ab8', '#e8c040', '#4a9a5a', '#a85ac0', '#f08a40', '#5a6a8a')
    crowd(cv, [XMIN + 0.03 + i * 0.065 for i in range(6)], 0.80, 0.20, cols, rng, arms=(10, 60), sh=0.3, d=1)
    crowd(cv, [XMAX - 0.03 - i * 0.065 for i in range(6)], 0.80, 0.20, cols[::-1], rng, arms=(10, 60), sh=0.3, d=-1)
    crowd(cv, [-0.18 + i * 0.075 for i in range(5)], 0.99, 0.26, cols, rng, arms=(10, 50), sh=0.3, d=1)
    crowd(cv, [1.18 - i * 0.075 for i in range(5)], 0.99, 0.26, cols[2:], rng, arms=(10, 50), sh=0.3, d=-1)
    for (x, d) in ((0.20, 1), (0.80, -1), (0.42, 1)):
        person(cv, x, 0.99, 0.28, '#3a5a8a', skin='#d8a07a', d=d, arm=(40, 60), arm2=10, hat='hair', hatc='#3a2a1a', sh=0.3)
        person(cv, x + 0.06 * d, 0.99, 0.15, '#e8c040', skin='#c88a60', d=-d, arm=(160, 170), arm2=10, hat='hair', hatc='#1a120c', sh=0.3)
    return fin(cv, 'gold', 'gold')


@reg(splash=True)
def hz_proj_dv_laser_network():
    cv = Canvas(8509)
    rng = cv.rng
    if ICON:
        deep(cv, '#000101', '#020404', n=mw(20, 60))
        cx, cy = 0.50, 0.53
        nodes = [(0.24, 0.40), (0.36, 0.76), (0.72, 0.78), (0.82, 0.46), (0.62, 0.24), (0.40, 0.18), (0.18, 0.62)]
        links = [(0, 5), (5, 4), (4, 3), (3, 2), (2, 1), (1, 6), (6, 0), (0, 3), (5, 2), (4, 1)]
        lm = lines([(nodes[a], nodes[b]) for a, b in links], mw(0.006, 0.0025))
        cv.glow(lm, '#30ff70', 0.012, 0.5)
        cv.add('#a0ffb0', lm * 0.8)
        outs = [((0.82, 0.46), (1.02, 0.36)), ((0.72, 0.78), (0.90, 1.02)), ((0.62, 0.24), (0.74, -0.02)), ((0.36, 0.76), (0.20, 1.02))]
        for (p0, p1) in outs:
            fade_beam(cv, p0, p1, mw(0.006, 0.0025), '#40ff80', s=0.9, f0=1.0, f1=0.4)
        sun(cv, cx, cy, 0.075, corona=1.4, reach=2.0, mid='#ffd040', edge='#f0a020', hot='#fffbe0')
        for (x, y) in nodes:
            cv.shape(ell(x, y, 0.028), '#e8eef4', bevel=0.008, gloss=0.6, shadow=0.2, outline=0.6)
            cv.shape(ring(x, y, 0.028, 0.028, 0.008), '#e8b440', bevel=0.003, gloss=0.6, shadow=0, outline=0.4)
            cv.glow(ell(x, y, 0.01), '#40ff80', 0.02, 0.8)
        return fin(cv, 'gold', 'gold')
    cv.fill(vgrad('#000102', '#03060a'))
    starfield(cv, 130, 0.8, big=4)
    sx, sy = 0.26, 0.40
    for k, (rx, ry) in enumerate(((0.10, 0.04), (0.20, 0.08), (0.34, 0.13), (0.52, 0.20), (0.72, 0.28), (0.95, 0.36))):
        cv.add('#6a8aac', oring(sx, sy, rx, ry, -6, 0.002) * 0.55)
    sun(cv, sx, sy, 0.018, corona=1.6, reach=3.0, gran=0, mid='#ffd040', edge='#f0a020', hot='#fffbe0')
    for (rx, ry, t, c, r) in ((0.20, 0.08, 1.0, '#7aa8e0', 0.006), (0.34, 0.13, 4.0, '#d0704a', 0.005), (0.52, 0.20, 2.2, '#e0c090', 0.011),
                              (0.72, 0.28, 5.4, '#e8d4a0', 0.009)):
        x, y = tilt_pt(sx, sy, rx, ry, -6, t)
        orb(cv, x, y, r, c, light=(-1.0, 0.0, 0.3), amb=0.1)
    st_ = []
    for k in range(13):
        t = k * 2 * math.pi / 13 + 0.3
        rr_ = 1.08 + 0.12 * math.sin(k * 2.1)
        st_.append(tilt_pt(sx, sy, 0.95 * rr_ * 0.9, 0.36 * rr_ * 0.9, -6, t))
    st_ = [p for p in st_ if XMIN < p[0] < XMAX and 0 < p[1] < 1]
    lk = [(st_[i], st_[(i + 1) % len(st_)]) for i in range(len(st_))] + [(st_[i], st_[(i + 2) % len(st_)]) for i in range(0, len(st_), 2)]
    lm = lines(lk, 0.0024)
    cv.glow(lm, '#30ff70', 0.008, 0.55)
    cv.add('#80ffa0', lm * 0.6)
    fars = [(1.22, 0.06), (1.24, 0.70), (0.80, 1.02), (-0.20, 0.96), (-0.22, 0.10), (0.70, -0.02)]
    for i, p in enumerate(st_):
        f = fars[i % len(fars)]
        fade_beam(cv, p, (p[0] + (f[0] - p[0]) * 0.6, p[1] + (f[1] - p[1]) * 0.6), 0.0016, '#40ff80', s=0.8, f0=0.9, f1=0.15)
    for (x, y) in st_:
        cv.glow(ell(x, y, 0.012), '#ffd070', 0.03, 1.0)
        cv.add('#fff4c8', ell(x, y, 0.007, soft=1.0))
    for f in fars:
        glow_pt(cv, f[0], f[1], 0.005, '#fff0e0', g=3.0, s=0.7)
    fx, fy = 0.98, 0.70
    fade_beam(cv, (fx, fy), (1.30, 1.0), 0.005, '#40ff80', s=1.0, f0=1.0, f1=0.4)
    d = drum(cv, fx + 0.17, fy + 0.13, 0.05, 0.22, 0.017, 20, '#c8ccd4', capcol='#6a707a')
    F = rotf(fx + 0.17, fy + 0.13, 20)
    cv.add('#ffe8a8', ells([(*F(-0.07 + k * 0.04, -0.015), 0.007, 0.007) for k in range(4)]) * d['side'])
    face = ell(fx, fy, 0.15, 0.10)
    cv.shape(shift(face, 0.012, 0.02), '#3a3e46', bevel=0.01, gloss=0.3, shadow=0.4, outline=0.6)
    cv.shape(face, rgrad(fx - 0.04, fy - 0.04, 0.2, '#f0f4f8', '#5a6a7a'), bevel=0.012, depth=-1, gloss=0.6, shadow=0, outline=0.6, grad=0)
    cv.shape(ring(fx, fy, 0.15, 0.10, 0.014), '#e8b440', bevel=0.004, gloss=0.6, shadow=0, outline=0.5)
    cv.glow(ell(fx, fy, 0.01), '#40ff80', 0.02, 0.9)
    return fin(cv, 'gold', 'gold')


# ======================================================================================== events (256 px)
@reg(event=True)
def hz_ds_foundry():
    cv = Canvas(8601)
    rng = cv.rng
    cv.fill(vgrad('#3a2a1e', '#160e0a'))
    wx0, wy0, wx1, wy1 = 0.46, 0.08, 0.94, 0.52
    wm = rect(wx0, wy0, wx1, wy1)
    old = cv.img.copy()
    cv.fill(vgrad('#02040c', '#0a1430', wy0, wy1))
    starfield(cv, 120, 0.8, big=2)
    sun(cv, 1.0, 0.06, 0.10, corona=1.2, reach=2.0)
    for (y0, amp, ph, w) in ((0.20, 0.03, 0.0, 0.035), (0.33, 0.025, 1.4, 0.03), (0.44, 0.02, 2.6, 0.025)):
        pts = [(wx0 - 0.02 + t * 0.52, y0 + amp * math.sin(t * 7 + ph)) for t in np.linspace(0, 1, 40)]
        rb = ribbon(pts, w, w * 1.6)
        cv.over(np.clip(hgrad('#8a94a6', '#ffffff', wx0, wx1) * 1.0, 0, 1), rb * 0.9)
        cv.add('#fff4d8', rb * np.clip(np.sin(XN * 30 + ph) * 0.5 + 0.5, 0, 1) * 0.4)
        cv.shape(ell(pts[-1][0], pts[-1][1], w * 0.55, w * 1.3), '#c8ccd4', bevel=0.006, gloss=0.6, shadow=0, outline=0.5)
    cv.img = old * (1 - wm[..., None]) + cv.img * wm[..., None]
    fr = union(sub(rect(wx0 - 0.02, wy0 - 0.02, wx1 + 0.02, wy1 + 0.02), wm), rect(0.695, wy0, 0.71, wy1))
    cv.shape(fr, '#4a3a2a', bevel=0.008, gloss=0.4, shadow=0.4, outline=0.6)
    cv.shape(ell(0.22, 0.27, 0.15), rgrad(0.2, 0.24, 0.16, '#4a3a2c', '#1e1610'), bevel=0.012, gloss=0.4, shadow=0.45, outline=0.6)
    cv.shape(ring(0.22, 0.27, 0.15, 0.15, 0.014), '#c8a050', bevel=0.005, gloss=0.6, shadow=0, outline=0.5)
    foundry_emblem(cv, 0.22, 0.29, 0.22)
    cv.add('#ffc070', ell(0.5, 0.62, 0.55, 0.25, soft=40) * 0.25)
    lit = ('#ffd090', -0.4, -0.9, 0.5)
    for (x, s, body, d, arm, hat, hc) in ((0.16, 0.36, '#e8e4dc', 1, (60, 80), 'hair', '#2a1e14'), (0.33, 0.37, '#4a5a7a', 1, (70, 95), 'cap', '#2a3040'),
                                          (0.50, 0.38, '#e8e4dc', -1, (60, 90), 'bun', '#5a3a1a'), (0.67, 0.37, '#6a5a3a', -1, (40, 70), 'hair', '#1a120c'),
                                          (0.84, 0.36, '#4a5a7a', -1, 15, 'hair', '#c8b8a0')):
        person(cv, x, 0.86, s, body, skin=SKINS[int(x * 10) % len(SKINS)], d=d, arm=arm, arm2=20, hat=hat, hatc=hc, lit=lit, sh=0.3)
    tb = polys([[(0.04, 0.68), (0.96, 0.68), (1.02, 0.86), (-0.02, 0.86)]])
    cv.shape(tb, vgrad('#8a5a32', '#4a2c16', 0.68, 0.86), bevel=0.01, gloss=0.4, shadow=0.45, outline=0.6)
    cv.shape(band(0.86, 1.1), '#2a1a10', bevel=0, shadow=0, outline=0.5)
    doc = polys([[(0.40, 0.715), (0.60, 0.715), (0.63, 0.80), (0.37, 0.80)]])
    cv.shape(doc, '#f6ecd4', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.55)
    cv.over('#6a4a2a', lines([((0.41 + i * 0.0, 0.73 + i * 0.012), (0.59 - i * 0.0, 0.73 + i * 0.012)) for i in range(4)], 0.003) * 0.6)
    cv.shape(ell(0.50, 0.785, 0.018), '#b83a2a', bevel=0.005, gloss=0.6, shadow=0, outline=0.5)
    cv.shape(line([(0.62, 0.79), (0.70, 0.74)], 0.008), '#2a2a30', bevel=0.002, gloss=0.6, shadow=0.3, outline=0.5)
    for x in (0.12, 0.88):
        cv.glow(ell(x, 0.70, 0.02), '#ffb850', 0.05, 0.8)
        cv.shape(rect(x - 0.008, 0.66, x + 0.008, 0.71), '#e8d0a0', bevel=0.003, gloss=0.5, shadow=0, outline=0.4)
        cv.add('#fff4c0', ell(x, 0.655, 0.006, 0.012, soft=1.0))
    return fin(cv)


@reg(event=True)
def hz_ds_first_film():
    cv = Canvas(8602)
    cv.fill(vgrad('#02040a', '#0a1020'))
    starfield(cv, 110, 0.8, big=2)
    cv.add('#ffe0a0', rmask(1.05, -0.05, 0.9) ** 2 * 0.35)
    w = 0.006
    fm = union(girder((0.02, 0.10), (0.70, 0.04), 0.03, w, 10), girder((0.02, 0.60), (0.70, 0.54), -0.03, w, 10),
               lines([((0.02, 0.10), (0.02, 0.60)), ((0.70, 0.04), (0.70, 0.54))], w))
    cv.shape(fm, '#5a6270', bevel=0, shadow=0.2, outline=0.5)
    d = drum(cv, 0.36, 0.32, 0.17, 0.58, 0.06, 5, '#c4ccd8', capcol='#4a5260')
    cv.add('#ffffff', d['side'] * np.clip(1 - np.abs(YN - 0.21) / 0.025, 0, 1) * 0.8)
    cv.mul(d['side'] * np.clip((YN - 0.36) / 0.10, 0, 1), 0.45)
    cpath = bez((0.90, 0.93), (0.66, 0.74), (0.40, 0.49), 60)
    n_ = len(cpath)

    def half(ts):
        L_, R_ = [], []
        for t in ts:
            i = min(int(round(t * (n_ - 1))), n_ - 1)
            x, y = cpath[i]
            pa, pb = cpath[min(i + 1, n_ - 1)], cpath[max(i - 1, 0)]
            dx, dy = pa[0] - pb[0], pa[1] - pb[1]
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln, dx / ln
            w = (0.20 - 0.10 * t) * (0.22 + 0.78 * abs(math.cos(math.pi * t * 0.92)))
            L_.append((x + nx * w, y + ny * w))
            R_.append((x - nx * w, y - ny * w))
        return polys([L_ + R_[::-1]])
    darkm = half(np.linspace(0.54, 1.0, 40))
    cv.shape(darkm, vgrad('#2a2c34', '#16181e', 0.45, 0.8), bevel=0, gloss=0, shadow=0.3, outline=0.6)
    cv.add('#9aa4b8', edge_of(darkm, 0.004) * 0.7)
    lit = half(np.linspace(0.0, 0.56, 40))
    cv.glow(lit, '#fff0c0', 0.07, 0.8)
    cv.shape(lit, np.clip(hgrad('#ffe8b0', '#ffffff', 0.4, 0.95), 0, 1), bevel=0, gloss=0, shadow=0.3, outline=0.5)
    cv.add('#fffbe8', lit * 0.45)
    glint(cv, 0.70, 0.78, 0.07, '#ffffff', 0.9)
    for (x, y) in ((0.07, 0.585), (0.15, 0.578), (0.66, 0.50)):
        figure_sil(cv, x, y, 0.05, '#e8ecf0', d=1, arm=(80, 110), arm2=10)
    for (x, y) in ((0.28, 0.13), (0.50, 0.12), (0.60, 0.22)):
        m, _ = figure_sil(cv, x, y, 0.045, '#f0f2f4', d=-1, arm=(120, 150), arm2=20)
    cv.add('#c8ccd4', lines([((0.28, 0.09), (0.26, 0.05)), ((0.50, 0.08), (0.49, 0.045))], 0.002) * 0.6)
    return fin(cv)


@reg(event=True)
def hz_ds_power_grid():
    cv = Canvas(8603)
    K.surface(cv, 'europa', horizon=0.70)
    disc = K.planet(cv, 0.70, 0.30, 0.30, 'jupiter', light=(0.9, -0.2))
    cv.mul(disc * np.clip((0.76 - XN) / 0.22, 0, 1), 0.85)
    cv.mul(band(0.70, 1.1), 0.5)
    cv.over('#0c1c3a', band(0.70, 1.1) * 0.45)
    cv.over('#6a3424', lines([((-0.05, 0.80), (0.40, 0.74)), ((0.30, 0.95), (1.05, 0.78)), ((0.55, 0.72), (1.05, 0.73))], 0.004) * 0.55)
    sunstar(cv, 0.06, 0.08, 0.005, col='#fffaf0', glow='#ffe0a0', spikes=4, slen=0.06, sw=0.002, halo=8)
    gx, gy = 0.36, 0.73
    fade_beam(cv, (0.06, 0.08), (gx, gy - 0.06), 0.006, '#ffc040', s=1.0, f0=0.6, f1=1.0)
    cv.glow(ell(gx, gy - 0.06, 0.03), '#ffd060', 0.06, 0.9)
    cv.add('#ffc860', ell(0.50, 0.86, 0.50, 0.12, soft=30) * 0.45)
    cv.shape(polys([[(gx - 0.08, gy + 0.02), (gx + 0.08, gy + 0.02), (gx + 0.02, gy - 0.05), (gx - 0.02, gy - 0.05)]]), '#8a92a0', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.6)
    rect_ = rot(ell(gx, gy - 0.07, 0.07, 0.025), 8, gx, gy - 0.07)
    cv.shape(rect_, '#d8a050', bevel=0.004, gloss=0.6, shadow=0.2, outline=0.6)
    for (x, s) in ((0.58, 0.30), (0.80, 0.22), (0.18, 0.16)):
        K.dome_hab(cv, x, 0.86 + s * 0.05, s, glass='#ffd890', inner='#c89040', lights=True)
        cv.glow(ell(x, 0.85, s * 0.4, s * 0.2), '#ffb840', 0.04, 0.5)
    return fin(cv)


@reg(event=True)
def hz_ds_orbit_directorate():
    cv = Canvas(8604)
    rng = cv.rng
    cv.fill(vgrad('#02040e', '#0a1430', 0.0, 0.8))
    cx, cy = 0.46, 0.24
    om = Z()
    dots = []
    for i in range(40):
        rx = 0.05 + 0.75 * (i / 39.0) ** 1.1
        ry = rx * (0.42 + 0.08 * rng.random())
        a = (rng.random() - 0.5) * 24
        om = union(om, oring(cx, cy, rx, ry, a, 0.0022))
        for _ in range(1 + i // 12):
            dots.append(tilt_pt(cx, cy, rx, ry, a, rng.random() * 6.283))
    cv.add('#b8d0ff', om * 0.5)
    glitter(cv, dots, 0.004, '#ffffff', a=1.0, glow=0.4)
    sun(cv, cx, cy, 0.03, corona=1.6, reach=3.0, gran=0)
    cv.shape(rrect(0.70, 0.62, 0.95, 0.70, 0.01), '#0a0e18', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.6)
    cells = [(0.715 + i * 0.022, 0.645, 0.73 + i * 0.022, 0.675) for i in range(10)]
    cm = rects(cells, soft=0.8)
    cv.add('#ffd070', cm * 0.9)
    cv.add('#ffffff', rects(cells[:1], soft=0.8) * 0.6)
    cv.glow(cm, '#ffb840', 0.01, 0.5)
    cv.over('#04060c', band(0.72, 1.1))
    lit = ('#9ab8ff', 0.0, -1.0, 0.7)
    for (x, s, d, hc, body) in ((0.14, 0.50, 1, '#2a1e14', '#2a3450'), (0.36, 0.56, 1, '#c8b8a0', '#3a3048'), (0.60, 0.52, -1, '#1a120c', '#24304a'),
                                (0.84, 0.48, -1, '#5a3a1a', '#30344a')):
        hand, m, (hx, hy, hr) = person(cv, x, 1.12, s, body, skin=SKINS[int(x * 10) % len(SKINS)], d=d, arm=(150, 170) if x == 0.36 else 10,
                                       arm2=10, hat='hair', hatc=hc, lit=lit, sh=0.3, lean=-0.2)
    return fin(cv)


@reg(event=True)
def hz_ds_star_lift():
    cv = Canvas(8605)
    cv.fill(vgrad('#04020c', '#1a0a1a', 0.0, 0.7))
    starfield(cv, 80, 0.6, big=2)
    sun(cv, 0.5, 1.62, 0.96, corona=1.0, reach=0.25, gran=0.10, gs=90)
    col = bez((0.40, 0.68), (0.36, 0.40), (0.44, 0.12), 30)
    jet(cv, col, 0.13, 0.05, col='#ffd8a8', core='#fffaf0', a=0.9, braids=3, waves=10, glow=0.04)
    rx, ry, ry0 = 0.16, 0.045, 0.14
    cv.add('#ffb050', oarc(0.445, ry0, rx, ry, -6, 180, 360, 0.006) * 0.8)
    cv.add('#ffb050', oarc(0.445, ry0, rx, ry, -6, 0, 180, 0.007) * 0.9)
    pts = [tilt_pt(0.445, ry0, rx, ry, -6, t) for t in np.linspace(0, 2 * math.pi, 9, endpoint=False) + 0.3]
    cv.shape(polys([hexpts(x, y, 0.016, 0, 0.8) for x, y in pts]), '#f6d070', bevel=0.003, gloss=0.6, shadow=0.2, outline=0.6)
    F = rotf(0.60, 0.50, 14)
    cv.glow(ell(*F(-0.30, 0.0), 0.03), '#9fd0ff', 0.06, 0.8)
    spine = polys([[F(-0.28, -0.03), F(0.20, -0.03), F(0.20, 0.03), F(-0.28, 0.03)]])
    cv.shape(spine, '#6a5a50', bevel=0.008, gloss=0.4, shadow=0.3, outline=0.6)
    for k, u in enumerate((-0.18, -0.06, 0.06)):
        x, y = F(u, -0.02)
        disc_, lam = orb(cv, x, y, 0.065, '#e8d8c8', light=(0.2, 0.9, 0.5), amb=0.15, gamma=0.8)
        cv.add('#ff8a30', np.clip(disc_ - shift(disc_, 0.0, -0.012), 0, 1) * 0.9)
    cab = polys([[F(0.18, -0.06), F(0.30, -0.04), F(0.32, 0.03), F(0.18, 0.04)]])
    cv.shape(cab, '#c8b8a8', bevel=0.01, gloss=0.5, shadow=0.3, outline=0.6)
    cv.add('#ffcf80', ells([(*F(0.24 + k * 0.025, -0.01), 0.006, 0.006) for k in range(3)]) * 0.9)
    hull = union(spine, cab)
    cv.add('#ff7a20', np.clip(hull - shift(hull, 0.0, -0.01), 0, 1) * 0.8)
    cv.add('#ff9a40', rmask(0.60, 0.62, 0.35) ** 2 * 0.25)
    return fin(cv)


@reg(event=True)
def hz_ds_epilogue():
    cv = Canvas(8606)
    rng = cv.rng
    cv.fill(rgrad(0.5, 0.52, 0.85, '#0c1430', '#010208'))
    n = noise(rng, 3, 4)
    cv.add('#2a3a7a', np.clip((n - 0.5) * 2, 0, 1) * 0.25)
    starfield(cv, 140, 0.55, big=3)
    cx, cy = 0.5, 0.52
    orbits = [(0.10, 0.055), (0.14, 0.078), (0.19, 0.105), (0.25, 0.14), (0.33, 0.185), (0.40, 0.225), (0.46, 0.26), (0.52, 0.29)]
    om = Z()
    for (rx, ry) in orbits:
        om = union(om, oring(cx, cy, rx, ry, -8, 0.0022))
    milkyway(cv, 0.5, 0.5, ang=28, width=0.20, strength=0.14, lane=False)
    cv.add('#7a9ad0', om * 0.5)
    worlds = [(1, 1.9, '#9ab0c0', 0.008), (2, 3.6, '#4a8ae0', 0.012), (3, 0.6, '#d0704a', 0.009), (4, 4.6, '#e0b890', 0.024),
              (5, 2.4, '#e8d4a0', 0.018), (6, 5.6, '#9fe0e8', 0.014), (7, 1.2, '#5a7ae8', 0.014)]
    wp = []
    for (i, t, c, r) in worlds:
        x, y = tilt_pt(cx, cy, orbits[i][0], orbits[i][1], -8, t)
        wp.append((x, y, c, r))
    for (x, y, c, r) in wp:
        fade_beam(cv, (cx + (x - cx) * 0.18, cy + (y - cy) * 0.18), (x, y), 0.0025, '#ffcf70', s=0.8, f0=0.9, f1=0.45)
    for k in range(5):
        a = rng.random() * 6.283
        p = tilt_pt(cx, cy, 0.62, 0.34, -8, a)
        if 0.05 < p[0] < 0.95 and 0.05 < p[1] < 0.95:
            fade_beam(cv, (cx + (p[0] - cx) * 0.2, cy + (p[1] - cy) * 0.2), p, 0.0018, '#ffcf70', s=0.6, f0=0.8, f1=0.2)
            glow_pt(cv, p[0], p[1], 0.003, '#ffe8c0', g=3, s=0.6)
    cv.add('#ffcf70', ell(cx, cy, 0.14, 0.13, soft=40) * 0.5)
    for (rx, ry, a) in ((0.090, 0.032, -10), (0.095, 0.052, 30), (0.085, 0.072, 70), (0.10, 0.042, 110), (0.08, 0.062, 150), (0.105, 0.09, 0)):
        cv.add('#ffe0a0', oring(cx, cy, rx, ry, a, 0.002) * 0.7)
    pts = []
    for _ in range(1600):
        a, u = rng.random() * 6.283, rng.random()
        r = 0.055 + 0.065 * u ** 1.5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a) * 0.9))
    glitter(cv, pts, 0.0019, '#fff0c8', a=0.9, glow=0.25)
    for d in (-1, 1):
        jet(cv, bez((cx, cy + d * 0.045), (cx + 0.004, cy + d * 0.10), (cx + d * 0.012, cy + d * 0.16), 16), 0.016, 0.005,
            col='#ffe8c8', core='#fffaf0', a=0.8, braids=1, waves=6, glow=0.012)
    sun(cv, cx, cy, 0.042, corona=1.5, reach=2.2, gran=0.04, mid='#ffd050', edge='#f0a028', hot='#fffbe8')
    for (x, y, c, r) in wp:
        orb(cv, x, y, r, c, light=(cx - x, cy - y, 0.4), amb=0.15)
        cv.glow(ell(x, y, r), c, r * 2, 0.5)
    sx, sy = wp[4][0], wp[4][1]
    cv.add('#e8d4b0', oring(sx, sy, 0.032, 0.009, -8, 0.002) * 0.8)
    return fin(cv)


@reg(event=True)
def hz_dv_cartography():
    cv = Canvas(8607)
    rng = cv.rng
    cv.fill(vgrad('#040816', '#0c1630'))
    wall = polys([sag(-0.05, 0.06, 1.05, 0.06, -0.04, 30) + sag(1.05, 0.70, -0.05, 0.70, 0.05, 30)])
    cv.over(vgrad('#0a1630', '#06102a', 0.06, 0.7), wall)
    stars_ = []
    for i in range(30):
        x, y = 0.06 + 0.88 * rng.random(), 0.10 + 0.52 * rng.random()
        stars_.append((x, y))
    cx, cy = 0.50, 0.36
    cv.add('#c8d8ff', lines([((cx, cy), p) for p in stars_[:12]], 0.0018) * 0.35)
    cv.add('#9ab0d0', union(*[ring(x, y, 0.016, 0.016, 0.002) for (x, y) in stars_[:16]]) * 0.6)
    for i, (x, y) in enumerate(stars_):
        glow_pt(cv, x, y, 0.005 + 0.003 * (i % 3), STAR_TINTS[i % 7], g=3, s=0.7)
        if i % 4 == 0:
            cv.add('#9ab0d0', oring(x, y, 0.03, 0.012, 0, 0.0015) * 0.6)
            a = rng.random() * 6.28
            cv.add('#ffffff', ell(x + 0.03 * math.cos(a), y + 0.012 * math.sin(a), 0.003, soft=1.0) * 0.9)
    glow_pt(cv, cx, cy, 0.012, '#fff0b0', g=3, s=1.0)
    for (i, k) in ((3, 0), (9, 1), (14, 2)):
        x, y = stars_[i]
        px, py = min(0.88, x + 0.06), max(0.14, y - 0.04)
        cv.shape(rect(px - 0.035, py - 0.03, px + 0.035, py + 0.03), '#e8e4dc', bevel=0.003, gloss=0.3, shadow=0.3, outline=0.5)
        cv.over('#0a1020', rect(px - 0.028, py - 0.024, px + 0.028, py + 0.024))
        orb(cv, px, py, 0.016, ['#3a9a8a', '#4a8ac0', '#5aa070'][k], light=(-0.7, -0.5, 0.5), amb=0.1, atmo='#9fe0e0')
        cv.shape(ell(px, py - 0.03, 0.005), '#c83a2a', bevel=0.002, gloss=0.6, shadow=0, outline=0.4)
    cv.shape(band(0.68, 0.74), vgrad('#2a3248', '#141a28', 0.68, 0.74), bevel=0.006, gloss=0.4, shadow=0.4, outline=0.6)
    cv.over('#060810', band(0.74, 1.1))
    cv.add('#3a5a9a', ell(0.5, 0.70, 0.7, 0.2, soft=40) * 0.15)
    lit = ('#9ab8ff', 0.0, -1.0, 0.6)
    cols = ('#4a3a5a', '#3a4a5a', '#5a4a3a', '#2a3a4a', '#4a4a3a', '#3a2a3a')
    for i, x in enumerate(np.linspace(0.04, 0.96, 9)):
        if abs(x - 0.50) < 0.04:
            continue
        s = 0.30 + 0.05 * ((i * 7) % 3)
        person(cv, x, 1.06, s, cols[i % len(cols)], skin=SKINS[i % len(SKINS)], d=1 if x < 0.5 else -1, arm=10, arm2=10,
               hat='hair', hatc='#2a1e14', lit=lit, sh=0.3)
    person(cv, 0.52, 1.0, 0.24, '#c84a3a', skin='#d8a07a', d=1, arm=(165, 160), arm2=10, hat='pony', hatc='#3a2a1a', lit=lit, sh=0.3)
    return fin(cv)


@reg(event=True)
def hz_dv_precursors():
    cv = Canvas(8608)
    rng = cv.rng
    cv.fill(vgrad('#02030c', '#0a0c24'))
    starfield(cv, 120, 0.8, big=2)
    sx, sy = 0.16, 0.66
    d = np.sqrt((XN - sx) ** 2 + ((YN - sy) * 1.2) ** 2)
    n = noise(rng, 6, 3)
    cv.add('#e080c0', np.clip(1 - np.abs(d - 0.22 - (n - 0.5) * 0.03) / 0.05, 0, 1) ** 1.5 * 0.35 * np.clip((XN - sx + 0.25) / 0.3, 0, 1))
    sunstar(cv, sx, sy, 0.006, col='#fffaf0', glow='#ffd890', spikes=4, slen=0.07, sw=0.0025, halo=8)
    streaks = []
    for _ in range(40):
        x, y = 0.55 + rng.random() * 0.5, rng.random() * 0.5
        streaks.append(((x, y), (x + 0.04, y - 0.025)))
    cv.add('#c8d0ff', lines(streaks, 0.0018) * 0.45)
    cx, cy = 0.56, 0.52
    probe(cv, cx - 0.04, cy + 0.04, 0.22, ang=-25, foil='#d8a840')
    plate = rot(rect(cx + 0.12, cy - 0.16, cx + 0.135, cy + 0.04), -32, cx + 0.13, cy - 0.06)
    cv.shape(plate, '#9aa4b2', bevel=0.003, gloss=0.6, shadow=0.2, outline=0.6)
    cv.shape(line([(cx + 0.02, cy + 0.0), (cx + 0.12, cy - 0.05)], 0.006), '#8a8478', bevel=0, shadow=0, outline=0.4)
    for k in range(7):
        t = rng.random()
        px, py = cx + 0.128 + 0.05 * (t - 0.5) * 0.9, cy - 0.06 - 0.18 * (t - 0.5)
        glint(cv, px + 0.01, py, 0.015 + 0.01 * rng.random(), '#ffffff', 0.9)
        cv.glow(ell(px + 0.01, py, 0.004), '#9ab8ff', 0.012, 0.8)
    sparkles(cv, 40, 0.66, 0.18, 0.98, 0.42, '#e8f0ff', 0.0015, 0.004, 0.8, 0.4)
    return fin(cv)


@reg(event=True)
def hz_dv_fleet_away():
    cv = Canvas(8609)
    rng = cv.rng
    cv.fill(vgrad('#02030c', '#0c1838', 0.0, 0.7))
    milkyway(cv, 0.55, 0.30, ang=-30, width=0.16, strength=0.18)
    starfield(cv, 120, 0.8, big=3)
    ox, oy = 0.40, 0.46
    for i, (a, d) in enumerate(((18, 0.40), (36, 0.34), (55, 0.30), (76, 0.33))):
        t = math.radians(a)
        x, y = ox + d * math.cos(t), oy - d * math.sin(t)
        tx, ty = ox + (d - 0.10) * math.cos(t), oy - (d - 0.10) * math.sin(t)
        cv.add('#ffe0a0', ribbon([(tx, ty), (x, y)], 0.0, 0.010) * 0.55)
        glow_pt(cv, x, y, 0.006, '#fff4d8', g=3.0, s=0.9)
    city = Z()
    xs = np.linspace(0.30, 1.05, 16)
    for i, x in enumerate(xs):
        h = 0.05 + 0.10 * rng.random()
        city = union(city, rect(x - 0.02, 0.70 - h, x + 0.02, 0.80))
    cv.shape(city, '#0c1220', bevel=0.003, gloss=0.2, shadow=0, outline=0.5)
    cv.add('#ffc870', city * np.clip((noise(rng, 90, 1) - 0.6) * 6, 0, 1) * 0.9)
    cv.add('#ffb860', band(0.76, 0.82) * 0.12)
    cv.shape(band(0.80, 1.1), vgrad('#1c2232', '#0a0c14', 0.8, 1.0), bevel=0.006, gloss=0.3, shadow=0.4, outline=0.6)
    rail = union(rect(0.28, 0.75, 1.1, 0.765), lines([((x, 0.76), (x, 0.81)) for x in np.arange(0.30, 1.1, 0.06)], 0.005))
    cv.shape(rail, '#3a4256', bevel=0.003, gloss=0.4, shadow=0.3, outline=0.55)
    lit = ('#9ab8ff', 0.3, -1.0, 0.4)
    for (x, s, d, arm) in ((0.46, 0.22, -1, (140, 150)), (0.60, 0.24, -1, 10), (0.74, 0.20, 1, 10), (0.88, 0.23, -1, (100, 130))):
        person(cv, x, 0.86, s, '#1a2030', skin='#8a6a50', d=d, arm=arm, arm2=10, hat='hair', hatc='#100c08', lit=lit, sh=0.2)
    tw = union(rect(0.02, 0.18, 0.06, 1.1), rect(0.26, 0.18, 0.30, 1.1), rect(0.0, 0.14, 0.32, 0.20), rect(0.0, 0.52, 0.32, 0.58),
               polys([[(-0.02, 0.15), (0.16, 0.04), (0.34, 0.15)]]))
    cv.shape(tw, vgrad('#4a3a30', '#1c140e', 0.0, 1.0), bevel=0.01, gloss=0.3, shadow=0.45, outline=0.6)
    for (bx, by, s) in ((0.10, 0.22, 0.07), (0.20, 0.25, 0.055)):
        bell = polys([[(bx - s * 0.3, by + 0.01), (bx + s * 0.3, by + 0.01), (bx + s * 0.45, by + s * 0.9), (bx + s * 0.75, by + s * 1.15),
                       (bx - s * 0.75, by + s * 1.15), (bx - s * 0.45, by + s * 0.9)]])
        cv.shape(line([(bx, 0.20), (bx, by + 0.01)], 0.006), '#2a2018', bevel=0, shadow=0, outline=0.3)
        cv.shape(bell, agrad('#f0c060', '#7a4a14', 50), bevel=0.012, gloss=0.7, shadow=0.35, outline=0.6, grad=0)
    return fin(cv)


@reg(event=True)
def hz_dv_landfall():
    cv = Canvas(8610)
    rng = cv.rng
    cv.fill(vgrad('#2a0a10', '#c8582a', 0.0, 0.66))
    sun(cv, 0.26, 0.30, 0.20, corona=0.8, reach=1.0, edge='#701008', mid='#c83818', hot='#ff7a48', halo='#a02010', gran=0.05)
    K.hills(cv, 0.62, '#8a3a1c', amp=0.03)
    K.land(cv, '#b8682e', 0.66, rough=0.5)
    for _ in range(14):
        x, y = rng.random(), 0.70 + rng.random() * 0.28
        r = 0.01 + 0.025 * rng.random() * (y - 0.6) * 3
        cv.shape(ell(x, y, r * 1.5, r), '#6a2a12', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.4)
    K.dome_hab(cv, 0.60, 0.68, 0.18, glass='#ffd0a0', inner='#5a7a4a')
    K.dome_hab(cv, 0.76, 0.69, 0.12, glass='#ffd0a0', inner='#5a7a4a')
    lx, ly = 0.88, 0.66
    lander = union(polys([[(lx - 0.05, ly - 0.06), (lx + 0.05, ly - 0.06), (lx + 0.07, ly - 0.01), (lx - 0.07, ly - 0.01)]]),
                   ell(lx, ly - 0.075, 0.035, 0.03), lines([((lx - 0.06, ly - 0.02), (lx - 0.09, ly + 0.01)), ((lx + 0.06, ly - 0.02), (lx + 0.09, ly + 0.01))], 0.006))
    cv.shape(lander, '#c8ccd4', bevel=0.006, gloss=0.5, shadow=0.3, outline=0.6)
    lit = ('#ff9a60', -0.8, -0.3, 0.6)
    for (x, s, arm, arm2) in ((0.30, 0.36, 10, 20), (0.58, 0.32, 15, 10)):
        hand, m, (hx, hy, hr) = person(cv, x, 0.96, s, '#e8e4dc', skin='#e8e4dc', d=1 if x < 0.5 else -1, arm=arm, arm2=arm2, hat='helmet',
                                       hatc='#d8dce4', lit=lit, sh=0.3)
        cv.over('#3a4a6a', ell(hx + 0.004, hy + 0.004, hr * 0.7, hr * 0.6) * 0.9)
    hand, m, (hx, hy, hr) = person(cv, 0.44, 0.97, 0.38, '#e8e4dc', skin='#e8e4dc', d=1, arm=(170, 175), arm2=(170, 175), hat='helmet',
                                   hatc='#d8dce4', lit=lit, sh=0.3)
    cv.over('#3a4a6a', ell(hx + 0.004, hy + 0.004, hr * 0.7, hr * 0.6) * 0.9)
    person(cv, 0.455, 0.60, 0.16, '#e8e4dc', skin='#e8e4dc', d=1, arm=(150, 160), arm2=(150, 160), hat='helmet', hatc='#d8dce4', lit=lit, sh=0.2)
    ix0, iy0, ix1, iy1 = 0.62, 0.07, 0.93, 0.31
    cv.shape(rrect(ix0 - 0.015, iy0 - 0.015, ix1 + 0.015, iy1 + 0.015, 0.01), '#2a2a30', bevel=0.006, gloss=0.4, shadow=0.45, outline=0.6)
    old = cv.img.copy()
    cv.fill(vgrad('#1a0a12', '#2a1418', iy0, iy1))
    sc = rect(ix0 + 0.03, iy0 + 0.02, ix1 - 0.03, iy0 + 0.15)
    cv.over(vgrad('#6a1a14', '#b8582a', iy0 + 0.02, iy0 + 0.15), sc)
    cv.add('#ff6a3a', ell(ix0 + 0.09, iy0 + 0.06, 0.03) * 0.9)
    cv.over('#e8e4dc', rects([(ix0 + 0.14 + k * 0.03, iy0 + 0.10, ix0 + 0.15 + k * 0.03, iy0 + 0.14) for k in range(3)]) * sc)
    cv.glow(sc, '#ff8a50', 0.02, 0.4)
    hd = ells([(ix0 + 0.03 + k * 0.032, iy1 - 0.02 + 0.01 * (k % 2), 0.014, 0.016) for k in range(9)])
    sh_ = ells([(ix0 + 0.03 + k * 0.032, iy1 + 0.02 + 0.01 * (k % 2), 0.022, 0.03) for k in range(9)])
    cv.over('#100808', union(hd, sh_))
    im_ = rect(ix0, iy0, ix1, iy1)
    cv.img = old * (1 - im_[..., None]) + cv.img * im_[..., None]
    return fin(cv)


@reg(event=True)
def hz_dv_first_seedship():
    cv = Canvas(8611)
    rng = cv.rng
    vx, vy = 0.50, 0.44
    cv.fill(vgrad('#0a1424', '#04080e'))
    cv.add('#2a5a8a', ell(vx, vy, 0.5, 0.4, soft=60) * 0.3)
    floor = polys([[(0.0, 1.0), (vx - 0.05, vy + 0.04), (vx + 0.05, vy + 0.04), (1.0, 1.0)]])
    cv.over(vgrad('#1a2a3a', '#3a4a5a', vy, 1.0), floor)
    cv.over('#5a6a7a', lines([((vx - 0.05 + 0.1 * t, vy + 0.04), (1.0 * t, 1.0)) for t in (0.3, 0.7)], 0.003) * 0.4)
    es_l, es_r = [], []
    for z in (1.0, 1.3, 1.7, 2.2, 2.9, 3.8, 5.0, 6.5):
        for side in (-1, 1):
            x = vx + side * 0.42 / z
            for r in range(4):
                y = vy + (-0.30 + r * 0.17) / z
                rr_ = 0.055 / z
                (es_l if side < 0 else es_r).append((x, y, rr_ * 0.75, rr_))
    for es in (es_l, es_r):
        cm = ells(es, soft=0.8)
        cv.shape(cm, vgrad('#d8f0ff', '#7aa0c0', 0.0, 1.0), bevel=0.006, gloss=0.6, shadow=0.25, outline=0.5)
        cv.glow(cm, '#7fc8ff', 0.012, 0.45)
        cv.add('#ffffff', cm * np.clip((noise(rng, 50, 2) - 0.45) * 3, 0, 1) * 0.35)
    ax, ay = vx, vy - 0.02
    arm = lines([((ax - 0.03, ay + 0.04), (ax - 0.01, ay - 0.03)), ((ax - 0.01, ay - 0.03), (ax + 0.03, ay - 0.01))], 0.008)
    cv.shape(arm, '#e0a030', bevel=0.003, gloss=0.5, shadow=0, outline=0.5)
    wx = 0.55
    cv.glow(ell(wx + 0.07, 0.66, 0.05), '#ffb850', 0.10, 0.9)
    cv.add('#ffc870', ell(wx + 0.02, 0.92, 0.25, 0.06, soft=20) * 0.35)
    hand, m, hd = person(cv, wx, 0.96, 0.36, '#4a6a7a', skin='#c88a60', d=1, arm=(60, 80), arm2=15, hat='hair', hatc='#2a1e14',
                         lit=('#ffc870', 1.0, -0.2, 0.5), sh=0.3, stride=0.15)
    lx, ly = hand
    cv.shape(line([(lx, ly), (lx, ly + 0.03)], 0.004), '#3a2a1a', bevel=0, shadow=0, outline=0.3)
    cv.shape(rrect(lx - 0.015, ly + 0.03, lx + 0.015, ly + 0.07, 0.006), '#ffe8a8', bevel=0.004, gloss=0.6, shadow=0, outline=0.5)
    cv.glow(ell(lx, ly + 0.05, 0.02), '#ffc060', 0.05, 0.9)
    cv.add('#ffc870', rmask(lx, ly + 0.05, 0.26) ** 2 * 0.5)
    return fin(cv)


@reg(event=True)
def hz_dv_stopped_by_light():
    cv = Canvas(8612)
    rng = cv.rng
    cv.fill(vgrad('#01030c', '#06102a'))
    starfield(cv, 120, 0.8, big=2)
    orb(cv, 0.84, 0.16, 0.035, '#4a70e8', light=(-0.9, 0.2, 0.4), amb=0.08, atmo='#7aa0ff')
    ox, oy = 0.38, 0.52
    oring_m = sub(rot(ell(ox, oy, 0.16, 0.34), 8, ox, oy), rot(ell(ox, oy, 0.07, 0.15), 8, ox, oy))
    fade_beam(cv, (-0.05, 0.40), (ox - 0.02, oy - 0.02), 0.09, '#fff4c8', s=0.5, f0=0.6, f1=0.9)
    cv.over('#d8dde6', oring_m * 0.75)
    cv.add('#ffffff', oring_m * rmask(ox - 0.06, oy - 0.12, 0.3) * 0.5)
    cv.shape(rot(ring(ox, oy, 0.16, 0.34, 0.006), 8, ox, oy), '#9aa4b4', bevel=0, shadow=0, outline=0.4)
    ix, iy = 0.62, 0.50
    for (a, b) in (((ox + 0.05, oy - 0.26), (ix, iy - 0.02)), ((ox + 0.10, oy - 0.10), (ix, iy)), ((ox + 0.09, oy + 0.16), (ix, iy + 0.02)),
                   ((ox + 0.04, oy + 0.28), (ix, iy + 0.03))):
        gbeam(cv, a, b, 0.004, col='#ffe0a0', core='#fffbe8', g=3.0, s=0.8)
        glint(cv, a[0], a[1], 0.02, '#ffffff', 0.8)
    cv.glow(rot(ell(ix, iy, 0.04, 0.10), 8, ix, iy), '#ffd080', 0.06, 0.9)
    cv.shape(rot(ell(ix, iy, 0.035, 0.09), 8, ix, iy), rgrad(ix - 0.01, iy - 0.03, 0.1, '#ffffff', '#ffd890'), bevel=0.006, gloss=0.6, shadow=0, outline=0.5, grad=0)
    cv.shape(ell(ix + 0.03, iy, 0.008), '#5a5040', bevel=0.002, gloss=0.4, shadow=0, outline=0.4)
    return fin(cv)


@reg(event=True)
def hz_dv_epilogue():
    cv = Canvas(8613)
    rng = cv.rng
    split = 0.50
    left = np.clip((split + 0.01 - XN) / 0.02, 0, 1)
    cv.fill(vgrad('#020410', '#0a1434'))
    starfield(cv, 100, 0.8, big=2)
    lefimg = cv.img.copy()
    cv.fill(vgrad('#0a0c2a', '#5a1a2a', 0.0, 0.75))
    starfield(cv, 70, 0.7, big=1, mask=np.clip((0.55 - YN) / 0.2, 0, 1))
    sun(cv, 0.86, 0.74, 0.12, corona=0.8, reach=1.2, edge='#701008', mid='#c83818', hot='#ff7a48', halo='#a02010', gran=0.04)
    K.hills(cv, 0.72, '#3a1418', amp=0.03)
    K.land(cv, '#4a2420', 0.76, rough=0.4)
    for (x, s) in ((0.64, 0.12), (0.78, 0.09), (0.93, 0.10)):
        K.dome_hab(cv, x, 0.80, s, glass='#ffd0a0', inner='#4a6a3a')
    for (x, w, h) in ((0.56, 0.035, 0.05), (0.70, 0.03, 0.04), (0.87, 0.035, 0.045)):
        cv.shape(rect(x - w, 0.82 - h, x + w, 0.82), '#3a2a28', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.6)
        cv.add('#ffc870', rect(x - w * 0.4, 0.82 - h * 0.7, x + w * 0.1, 0.82 - h * 0.35) * 0.9)
    lit = ('#ffb080', 0.6, -0.8, 0.5)
    for (x, s, arm) in ((0.59, 0.27, (165, 160)), (0.69, 0.22, 10), (0.77, 0.17, (150, 160)), (0.87, 0.25, 15)):
        person(cv, x, 0.99, s, '#2a2030', skin='#a06a44', d=-1, arm=arm, arm2=10, hat='hair', hatc='#1a120c', lit=lit, sh=0.3)
    m3 = left[..., None]
    cv.img = lefimg * m3 + cv.img * (1 - m3)
    # left half: the yellow Sun and the Beacon
    sm = left
    sx, sy = 0.10, 0.18
    old = cv.img.copy()
    sun(cv, sx, sy, 0.05, corona=1.5, reach=2.4, mid='#ffd040', edge='#f0a020', hot='#fffbe0')
    cols = ('#ffd060', '#9fd8ff', '#ff9a8a', '#b8ffb0', '#d0b8ff')
    beams = [((0.02, 0.92), cols[0]), ((0.20, 0.98), cols[1]), ((0.44, 0.96), cols[2]), ((0.02, 0.40), cols[3]), ((0.40, 0.08), cols[4])]
    beacon_ring(cv, 0.25, 0.50, 0.21, 0.08, -8, 12, 0.027, beams, rng, back_dim=0.5, laser_r=0.016, lw=0.0035)
    cv.img = old * (1 - sm[..., None]) + cv.img * sm[..., None]
    fade_beam(cv, (0.45, 0.47), (0.70, 0.40), 0.005, '#ffffff', s=1.0, f0=0.9, f1=1.0)
    cv.glow(ell(0.70, 0.40, 0.01), '#ffffff', 0.03, 0.9)
    seam = np.clip(1 - np.abs(XN - split) / 0.006, 0, 1)
    cv.add('#c8b8ff', seam * 0.5)
    cv.glow(seam, '#8a7aff', 0.01, 0.3)
    return fin(cv)


# ======================================================================================== contact sheets and the command line
def make_sheets(keys, outdir, mode, tag=''):
    from PIL import Image, ImageDraw
    outs = []
    if mode == 'splash':
        per, cols, tw, th = 9, 3, 480, 320
        for si in range(0, len(keys), per):
            chunk = keys[si:si + per]
            rows = int(math.ceil(len(chunk) / float(cols)))
            sh = Image.new('RGB', (cols * (tw + 8) + 8, rows * (th + 22) + 8), (40, 40, 44))
            d = ImageDraw.Draw(sh)
            for i, k in enumerate(chunk):
                x, y = 8 + (i % cols) * (tw + 8), 8 + (i // cols) * (th + 22)
                sh.paste(Image.open(os.path.join(outdir, 'splash', k + '.png')).convert('RGB').resize((tw, th), Image.LANCZOS), (x, y))
                d.text((x, y + th + 4), k, fill=(220, 220, 220))
            p = os.path.join(outdir, 'r8_destiny_a_splash%s_%d.png' % (tag, si // per + 1))
            sh.save(p)
            outs.append(p)
    elif mode == 'event':
        per, cols = 8, 4
        for si in range(0, len(keys), per):
            chunk = keys[si:si + per]
            rows = int(math.ceil(len(chunk) / float(cols)))
            sh = Image.new('RGB', (cols * 264 + 8, rows * 280 + 8), (40, 40, 44))
            d = ImageDraw.Draw(sh)
            for i, k in enumerate(chunk):
                x, y = 8 + (i % cols) * 264, 8 + (i // cols) * 280
                sh.paste(Image.open(os.path.join(outdir, 'event', k + '.png')).convert('RGB'), (x, y))
                d.text((x, y + 262), k, fill=(220, 220, 220))
            p = os.path.join(outdir, 'r8_destiny_a_event%s_%d.png' % (tag, si // per + 1))
            sh.save(p)
            outs.append(p)
    else:
        per, cols = 15, 5
        for si in range(0, len(keys), per):
            chunk = keys[si:si + per]
            rows = int(math.ceil(len(chunk) / float(cols)))
            sh = Image.new('RGB', (cols * 280 + 8, rows * 214 + 8), (40, 40, 44))
            d = ImageDraw.Draw(sh)
            for i, k in enumerate(chunk):
                x, y = 8 + (i % cols) * 280, 8 + (i // cols) * 214
                sh.paste(Image.open(os.path.join(outdir, 'big', k + '.png')).convert('RGB'), (x, y))
                small = Image.open(os.path.join(outdir, 'png', k + '.png')).convert('RGB')
                sh.paste(small, (x + 198, y))
                sh.paste(small.resize((48, 48), Image.LANCZOS), (x + 206, y + 70))
                sh.paste(small.resize((32, 32), Image.LANCZOS), (x + 214, y + 124))
                d.text((x, y + 194), k[3:40], fill=(220, 220, 220))
            p = os.path.join(outdir, 'r8_destiny_a_icon%s_%d.png' % (tag, si // per + 1))
            sh.save(p)
            outs.append(p)
    return outs


def mode_keys(mode):
    if mode == 'splash':
        return list(SPLASH_IDS)
    if mode == 'event':
        return list(EVENT_IDS)
    return [k for k in ICONS if k not in EVENT_IDS]


if __name__ == '__main__':
    from multiprocessing import Pool
    from sheet import _work
    HERE = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(HERE, 'out')
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    tag = ''
    for a in sys.argv[1:]:
        if a.startswith('--tag='):
            tag = '_' + a.split('=', 1)[1]
    allkeys = mode_keys(MODE)
    keys = [k for k in args if k in allkeys] or allkeys
    if '--sheets' not in sys.argv:
        procs = int(os.environ.get('PAINT_PROCS', '2'))
        with Pool(min(procs, len(keys))) as p:
            res = p.map(_work, [('icons_r8_destiny_a', k, out) for k in keys], chunksize=1)
        for k, e in res:
            if e:
                print('ERROR in', k, '\n', e)
        print('mode %s: rendered %d, errors %d' % (MODE, sum(1 for k, e in res if not e), sum(1 for k, e in res if e)))
    for p in make_sheets(keys if (args or tag) else allkeys, out, MODE, tag):
        print(p)
    print('DONE')
