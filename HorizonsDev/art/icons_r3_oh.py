"""Horizons round 3 "Orbitals", batch OH: habitat hulls, life support and districts of space cities.

29 ordinary buildings, every one finished with fin(cv, 'steel').
Three kinds of view: habitats seen from outside, the inside of a spinning habitat (ray-cast cylinder interior,
torus "smile" floor, torus "valley" floor), and people / object scenes indoors.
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


def reg(fn):
    ICONS[fn.__name__] = fn
    return fn


# ============================================================== generic helpers
def T(cx, cy, ang):
    """Local frame -> screen. u runs along screen angle ang (deg, counter-clockwise from +x), v is u turned 90 deg clockwise."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return lambda u, v: (cx + u * ca + v * sa, cy - u * sa + v * ca)


def local(cx, cy, ang):
    """Per-pixel local coordinates (u, v) of the frame T(cx, cy, ang)."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    du, dv = XN - cx, YN - cy
    return du * ca - dv * sa, du * sa + dv * ca


def lpoly(f, pts, soft=0.6):
    return poly([f(u, v) for (u, v) in pts], soft)


def lell(f, u, v, ru, rv, n=32, soft=0.6):
    return poly([f(u + ru * math.cos(2 * math.pi * i / n), v + rv * math.sin(2 * math.pi * i / n)) for i in range(n)], soft)


def polys(pl, soft=0.6):
    im, d = _P._new()
    for pts in pl:
        d.polygon(_P._p(pts), fill=255)
    return _P._arr(im, soft)


def dots(ds, soft=0.8):
    im, d = _P._new()
    for (x, y, r) in ds:
        d.ellipse([_P._px(x - r), (y - r) * U, _P._px(x + r), (y + r) * U], fill=255)
    return _P._arr(im, soft)


def lines(ls, w, soft=0.6):
    im, d = _P._new()
    ww = max(1, int(round(w * U)))
    for seg in ls:
        d.line(_P._p(list(seg)), fill=255, width=ww)
    return _P._arr(im, soft)


def bez(p0, p1, p2, p3, n=24):
    out = []
    for i in range(n + 1):
        t = i / float(n)
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def smooth(t, a, b):
    x = np.clip((t - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def thin(cv, m, col, sh=0.2, ol=0.45, ow=0.007):
    cv.shape(m, col, bevel=0.004, shadow=sh, outline=ol, ow=ow)


def glint(cv, x, y, r=0.02, col='#ffffff', a=0.9):
    m = union(line([(x - r, y), (x + r, y)], r * 0.14, soft=1.0), line([(x, y - r), (x, y + r)], r * 0.14, soft=1.0))
    cv.glow(ell(x, y, r * 0.3), col, r * 0.6, 0.8)
    cv.add(col, m * a)


def flare(cv, x, y, ang, L, w, col, core='#ffffff', strength=0.9):
    """Thruster plume from (x, y) towards screen angle ang (deg, 0 = +x, 90 = down)."""
    a = math.radians(ang)
    dx, dy = math.cos(a), math.sin(a)
    px, py = -dy, dx
    m = poly([(x + px * w, y + py * w), (x + dx * L, y + dy * L), (x - px * w, y - py * w)], soft=2.0)
    cv.glow(m, col, w * 1.5, strength)
    cv.add(col, blur(m, w * 0.4) * strength)
    cm = poly([(x + px * w * 0.45, y + py * w * 0.45), (x + dx * L * 0.5, y + dy * L * 0.5), (x - px * w * 0.45, y - py * w * 0.45)], soft=2.0)
    cv.add(core, blur(cm, w * 0.3))


def sun(cv, x, y, r, core='#fffbea', halo='#ffb040', size=0.12, k=1.0):
    cv.glow(ell(x, y, r), halo, size, 0.9 * k)
    cv.add(halo, blur(ell(x, y, r * 1.5), r * 0.7) * 0.6 * k)
    cv.over(rgrad(x, y, r, core, mix(core, halo, 0.45), 2.0), ell(x, y, r, soft=1.2))


def sph(col, cx, cy, r, light=(-0.6, -0.65), amb=0.10, spec=0.55, sp=24):
    """Hard-lit sphere colour (space light: black shadow side)."""
    dx = (XN - cx) / r
    dy = (YN - cy) / r
    dz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    lx, ly = light
    lz = 0.5
    n = math.sqrt(lx * lx + ly * ly + lz * lz)
    lam = np.clip((dx * lx + dy * ly + dz * lz) / n, 0, 1)
    out = C(col) * (amb + (1 - amb) * lam)[..., None] + spec * (lam ** sp)[..., None]
    return np.clip(out, 0, 1)


def ball(cv, x, y, r, col, light=(-0.6, -0.65), amb=0.12, ol=0.5, sh=0.0):
    cv.shape(ell(x, y, r), sph(col, x, y, r, light, amb), bevel=0, shadow=sh, outline=ol, grad=0, ow=0.006)


def person(cx, base, s, ang=0.0):
    m = K.figure(cx, base, s)
    return rot(m, ang, cx, base - s * 0.5) if ang else m


# ============================================================== habitat hulls (outside views)
def cyl_mask(f, L, D, cap=0.2, n=12):
    pts = []
    for i in range(n + 1):
        t = -math.pi / 2 + math.pi * i / n
        pts.append(f(L / 2 + D * cap * math.cos(t), D / 2 * math.sin(t)))
    for i in range(n + 1):
        t = math.pi / 2 + math.pi * i / n
        pts.append(f(-L / 2 + D * cap * math.cos(t), D / 2 * math.sin(t)))
    return poly(pts)


def cyl_col(col, cx, cy, ang, D, lit=-1, amb=0.14, spec=0.55):
    lu, lv = local(cx, cy, ang)
    v = np.clip(lv / (D / 2), -1, 1)
    nz = np.sqrt(np.clip(1 - v * v, 0, 1))
    lam = np.clip(-lit * v * 0.75 + nz * 0.55, 0, 1)
    hl = np.clip(1 - np.abs(v - lit * 0.42) / 0.2, 0, 1) ** 2 * spec
    return np.clip(C(col) * (amb + (1 - amb) * lam)[..., None] + hl[..., None], 0, 1)


def cyl_hab(cv, cx, cy, L, D, ang, col='#dfe4ea', win='#ffe2a0', lit=-1, petals=True, pcol='#f2efe2',
            popen=24, plen=0.8, hinge=-1, nwin=2, amb=0.14, sh=0.3, ol=0.5, wglow=0.0, capcol=None, cap_end=1):
    """Cylinder habitat with long window strips and (optionally) three mirror petals hinged at one end."""
    f = T(cx, cy, ang)
    s = -hinge
    u0 = hinge * L / 2
    pw = D * 0.55
    M = plen * L
    th = math.radians(popen)

    def petal(sg, k=1.0, w=1.0):
        a = th * k
        tu, tv = u0 + s * M * math.cos(a), sg * (D * 0.42 + M * math.sin(a))
        ou, ov = s * pw * w * 0.25, sg * pw * w
        return lpoly(f, [(u0, sg * D * 0.42), (tu, tv), (tu + ou, tv + ov), (u0 + ou, sg * D * 0.42 + ov)])
    g = agrad(lighten(pcol, 0.15), darken(pcol, 0.6), (ang + 300) % 360)
    if petals:
        cv.shape(petal(1, 1.0) * 0.85, darken(pcol, 0.6), bevel=0.003, gloss=0.3, shadow=0, outline=ol, ow=0.005)
    body = cyl_mask(f, L, D)
    cv.shape(body, cyl_col(col, cx, cy, ang, D, lit, amb), bevel=0.004, gloss=0.15, shadow=sh, outline=ol, grad=0, ow=0.006)
    if nwin:
        wm = Z()
        for k in range(nwin):
            v = (-0.2 + 0.4 * k / max(1, nwin - 1)) * D if nwin > 1 else 0.0
            wm = union(wm, lpoly(f, [(-L * 0.42, v - D * 0.065), (L * 0.42, v - D * 0.065), (L * 0.42, v + D * 0.065), (-L * 0.42, v + D * 0.065)]))
        wm = wm * body
        if wglow:
            cv.glow(wm, win, D * 0.4, wglow)
        cv.over(win, wm * 0.9)
    if capcol is not None:
        cm = lell(f, cap_end * L / 2, 0, D * 0.17, D * 0.47)
        cv.shape(cm, capcol, bevel=0.004, gloss=0.4, shadow=0, outline=0.3, ow=0.004)
    if petals:
        for (sg, k, w) in ((-1, 1.0, 1.0), (1, 0.45, 0.8)):
            pm = petal(sg, k, w)
            cv.shape(pm * 0.88, g, bevel=0.003, gloss=0.9, shadow=0.15, outline=ol, ow=0.005)
            cv.add('#ffffff', (pm - shrink(pm, 0.008)).clip(0, 1) * 0.3)
    return body


def wheel(cv, cx, cy, R, k=0.38, tilt=0.0, tube=0.04, col='#eef0f2', spokes=6, hub=0.045, win='#ffd890',
          backdark=0.35, light=(-0.6, -0.65), nwin=9, spoke_col=None):
    """Torus habitat (wheel) at a three-quarter angle: back half, spokes, hub, front half."""
    t = math.radians(tilt)

    def P(a, rr=R):
        x, y = rr * math.cos(math.radians(a)), rr * k * math.sin(math.radians(a))
        return (cx + x * math.cos(t) + y * math.sin(t), cy - x * math.sin(t) + y * math.cos(t))
    ringm = rot(sub(ell(cx, cy, R + tube, R * k + tube), ell(cx, cy, R - tube, max(0.004, R * k - tube * 0.75))), tilt, cx, cy)
    frontsel = rot(rect(XMIN - 1, cy, XMAX + 1, 3, soft=1.0), tilt, cx, cy)
    back = ringm * (1 - frontsel)
    front = ringm * frontsel
    cv.shape(back, darken(col, backdark), bevel=tube * 0.8, depth=1.4, gloss=0.3, shadow=0.2, outline=0.5)
    if spokes:
        sm = lines([(P(0, 0.0), P(a)) for a in np.linspace(0, 360, spokes, endpoint=False) + 90], max(0.006, tube * 0.28))
        thin(cv, sm, spoke_col or darken(col, 0.15))
    if hub:
        ball(cv, cx, cy, hub, lighten(col, 0.1), light)
    cv.shape(front, col, bevel=tube * 0.8, depth=1.5, gloss=0.6, shadow=0.3, outline=0.55)
    if nwin:
        ds = [P(a) + (max(0.005, tube * 0.18),) for a in np.linspace(15, 165, nwin)]
        wm = dots(ds, 0.8) * front
        cv.glow(wm, win, 0.012, 0.6)
        cv.add(win, wm)
    return ringm


def lumpy(cx, cy, r, seed, k=0.16, n=28, sx=1.0):
    rg = np.random.default_rng(seed)
    ph = rg.random(3) * 6.283
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = r * (1 + k * (0.6 * math.sin(2 * a + ph[0]) + 0.4 * math.sin(3 * a + ph[1]) + 0.3 * math.sin(5 * a + ph[2])))
        pts.append((cx + rr * sx * math.cos(a), cy + rr * math.sin(a)))
    return poly(pts, soft=1.0)


def mini_hab(cv, x, y, s, kind, col='#dfe4ea', ang=20, win='#ffe2a0'):
    """Small habitat of one of three shapes, for scenes with many of them."""
    if kind == 'sphere':
        ball(cv, x, y, s, col)
        cv.add(win, band(y - s * 0.12, y + s * 0.12) * ell(x, y, s * 0.95) * 0.8)
    elif kind == 'wheel':
        wheel(cv, x, y, s, k=0.42, tilt=ang * 0.5, tube=max(0.008, s * 0.2), col=col, spokes=4, hub=s * 0.22, nwin=0)
    else:
        cyl_hab(cv, x, y, s * 2.2, s * 0.7, ang, col=col, win=win, petals=False, nwin=1, sh=0.2)


# ============================================================== inside a spinning cylinder (ray cast)
def cyl_cast(cam=(0.0, -0.7), f=0.55, vx=0.5, vy=0.42, L=8.0):
    """Cast the inside of a cylinder (radius 1, axis along the view) from camera offset cam=(x, y) (y up).
    Returns per-pixel phi (deg, -90 = floor under the axis), depth z, distance and the far end-cap mask."""
    u = XN - vx
    v = vy - YN
    ox, oy = cam
    a2 = u * u + v * v + 1e-6
    b = 2 * (ox * u + oy * v)
    c = ox * ox + oy * oy - 1.0
    t = (-b + np.sqrt(np.maximum(b * b - 4 * a2 * c, 0))) / (2 * a2)
    z = t * f
    capm = (z > L).astype(np.float32)
    t = np.where(z > L, L / f, t)
    x = ox + t * u
    y = oy + t * v
    z = np.minimum(z, L)
    phi = np.degrees(np.arctan2(y, x))
    dist = t * np.sqrt(a2 + f * f)
    return dict(phi=phi, z=z, cap=blur(capm, 0.002), dist=dist, vx=vx, vy=vy, f=f, cam=cam)


def ptex(rng, g, nphi=40, nz=30, zs=2.0, sm=1.0):
    """Smooth texture painted ON the cylinder wall (follows phi and depth)."""
    G = ndi.gaussian_filter(rng.random((nz, nphi)).astype(np.float32), sm, mode='wrap')
    G = (G - G.min()) / (G.max() - G.min() + 1e-6)
    zc = np.clip(g['z'] * zs, 0, nz - 1.001)
    pc = (g['phi'] + 180.0) / 360.0 * nphi
    return ndi.map_coordinates(G, [zc, pc], order=1, mode='wrap').astype(np.float32)


def phiband(phi, a0, a1, soft=3.0):
    """Mask of the wall between angles a0..a1 (deg, may wrap)."""
    d = (phi - a0) % 360.0
    w = (a1 - a0) % 360.0
    m = np.clip(np.minimum(d, w - d) / soft + 0.5, 0, 1)
    return m.astype(np.float32)


def haze(col, g, hcol, hk=2.0, hmax=0.9):
    h = hmax * (1 - np.exp(-g['dist'] / hk))
    return col * (1 - h[..., None]) + C(hcol) * h[..., None]


def axis_pt(g, z, du=0.0, dv=0.0):
    """Screen position of a point at offset (du, dv) from the axis (dv up) at depth z."""
    ox, oy = g['cam']
    return (g['vx'] + (du - ox) * g['f'] / z, g['vy'] - (dv - oy) * g['f'] / z)


def sunline(cv, g, w=0.012, col='#fff6d0', glowc='#ffe9a0', top=-0.05, vp_glow=0.7):
    x0, y0 = g['vx'], g['vy']
    x1, y1 = axis_pt(g, 0.25)
    if y1 > y0:
        y1 = top
    m = poly([(x0 - w * 0.2, y0), (x0 + w * 0.2, y0), (x1 + w, y1), (x1 - w, y1)], soft=1.0)
    cv.glow(m, glowc, 0.03, 0.8)
    cv.add(col, m)
    if vp_glow:
        cv.glow(ell(x0, y0, 0.02), glowc, 0.03, vp_glow)


# ============================================================== HULL CHAIN
@reg
def hz_bernal_sphere():
    cv = Canvas(5301)
    K.space(cv, '#04071a', nstars=55)
    K.planet(cv, 0.02, 1.10, 0.36, 'earth', light=(-0.3, -0.9))
    cx, cy, r, ang = 0.56, 0.46, 0.20, 70
    f = T(cx, cy, ang)
    spine = lpoly(f, [(-r - 0.17, -0.009), (r + 0.17, -0.009), (r + 0.17, 0.009), (-r - 0.17, 0.009)])
    thin(cv, spine, '#8a94a0')
    for sg in (-1, 1):
        for i in range(3):
            u = sg * (r + 0.045 + i * 0.045)
            rv = 0.115 - 0.012 * i
            dm = lell(f, u, 0, 0.022, rv)
            cv.shape(dm, '#c6ced8', bevel=0.008, gloss=0.5, shadow=0.2, outline=0.55, ow=0.006)
            cv.over('#5aa848', lell(f, u, 0, 0.011, rv * 0.72, soft=1.0) * 0.95)
    sm = ell(cx, cy, r)
    cv.shape(sm, sph('#dfe3ea', cx, cy, r, (-0.75, -0.45), 0.08, 0.7), bevel=0, shadow=0.3, outline=0.6, grad=0)
    lu, lv = local(cx, cy, ang)
    ueq = -0.30 * r * np.sqrt(np.clip(1 - (lv / r) ** 2, 0, 1))
    wb = smooth(0.024 - np.abs(lu - ueq), -0.004, 0.004) * sm
    cv.glow(wb, '#ffb850', 0.02, 0.7)
    cv.over('#ffd890', wb)
    cv.add('#fff6d8', smooth(0.008 - np.abs(lu - ueq), -0.003, 0.003) * sm * 0.7)
    for (x, y, a) in ((0.20, 0.24, 30), (0.88, 0.70, 30)):
        rm = rot(ring(x, y, 0.045, 0.12, 0.022), a, x, y)
        cv.shape(rm, agrad('#ffffff', '#8a96a8', 50), bevel=0.006, gloss=0.9, shadow=0.2, outline=0.5, ow=0.005)
        glint(cv, x - 0.03, y - 0.08, 0.03)
    return fin(cv, 'steel')


@reg
def hz_stanford_torus():
    cv = Canvas(5302)
    K.space(cv, '#070a20', nstars=60)
    K.planet(cv, 0.85, 0.84, 0.045, 'earth')
    cx, cy = 0.47, 0.64
    mx, my = 0.58, 0.18
    cv.add('#fff0c0', blur(poly([(mx - 0.18, my + 0.02), (mx + 0.18, my + 0.05), (cx + 0.04, cy), (cx - 0.04, cy)]), 0.025) * 0.28)
    wheel(cv, cx, cy, 0.32, k=0.36, tilt=-6, tube=0.048, col='#f4f5f6', spokes=6, hub=0.055, win='#ffe0a0')
    cv.glow(ell(cx, cy, 0.05), '#fff0c0', 0.04, 0.5)
    mm = rot(ell(mx, my, 0.25, 0.075), -9, mx, my)
    cv.shape(mm, agrad('#fff6c8', '#a87a20', 35), bevel=0.02, gloss=0.9, shadow=0.2, outline=0.55)
    cv.add('#ffffff', rot(ell(mx - 0.08, my - 0.02, 0.09, 0.022, soft=5.0), -9, mx, my) * 0.65)
    glint(cv, mx - 0.12, my - 0.01, 0.06, '#fffbe0')
    return fin(cv, 'steel')


@reg
def hz_cylinder_archipelago():
    cv = Canvas(5303)
    K.space(cv, '#040a26', neb='#10224e', nstars=70)
    ang = 28
    habs = [(0.52, 0.13, 0.10, 0.03), (0.87, 0.24, 0.13, 0.038), (0.24, 0.26, 0.17, 0.05),
            (0.72, 0.46, 0.25, 0.075), (0.38, 0.72, 0.40, 0.125)]
    ferry = []
    for (a, b) in ((0, 2), (1, 3), (2, 4), (3, 4), (2, 3)):
        (x0, y0), (x1, y1) = habs[a][:2], habs[b][:2]
        for k in range(1, 6):
            tt = k / 6.0
            ferry.append((x0 + (x1 - x0) * tt, y0 + (y1 - y0) * tt, 0.0045))
    fm = dots(ferry, 0.8)
    cv.glow(fm, '#ffd890', 0.008, 0.6)
    cv.add('#fff0c0', fm * 0.9)
    for (x, y, L, D) in habs:
        cyl_hab(cv, x, y, L, D, ang, col='#e4e8ee', win='#a8d4ff', pcol='#d8c890', popen=20, plen=0.72, hinge=-1,
                sh=0.25 if D > 0.05 else 0, ol=0.5 if D > 0.04 else 0.35, capcol='#fbfbf6', cap_end=1, wglow=0.3)
    f = T(0.38, 0.72, ang)
    gx, gy = f(0.20, -0.0)
    glint(cv, gx, gy, 0.06, '#fffbe8')
    return fin(cv, 'steel')


@reg
def hz_habitat_constellation():
    cv = Canvas(5304)
    cv.fill(rgrad(0.5, 0.5, 0.75, '#2c2678', '#0c0a2c'))
    K.stars(cv, 35)
    cx, cy = 0.5, 0.5
    pts = []
    for arm in (0, 1):
        for i in range(11):
            th = arm * math.pi + i * 0.5 + 0.2
            rr = 0.10 + i * 0.03
            pts.append((cx + rr * math.cos(th), cy + rr * math.sin(th) * 0.86, i, arm))
    segs = []
    for arm in (0, 1):
        ap = [p for p in pts if p[3] == arm]
        for a, b in zip(ap[:-1], ap[1:]):
            segs.append(((a[0], a[1]), (b[0], b[1])))
        segs.append(((cx, cy), (ap[0][0], ap[0][1])))
    for i in range(0, 11, 3):
        a, b = pts[i], pts[11 + i]
        segs.append(((a[0], a[1]), (b[0], b[1])))
    lm = lines(segs, 0.005, soft=1.0)
    cv.glow(lm, '#8a7cff', 0.01, 0.45)
    cv.add('#c8c0ff', lm * 0.4)
    cv.glow(ell(cx, cy, 0.07), '#ffd890', 0.09, 1.0)
    cv.shape(ring(cx, cy, 0.075, 0.03, 0.014), '#f4e8c8', bevel=0.005, gloss=0.6, shadow=0, outline=0.4, ow=0.005)
    ball(cv, cx, cy, 0.045, '#fff4dc', amb=0.4)
    cv.add('#ffffff', ell(cx, cy, 0.03, soft=4.0) * 0.7)
    for (x, y, i, arm) in pts:
        s = 0.012 + 0.0018 * i
        warm = (i + arm) % 3 == 0
        c = '#ffc870' if warm else '#f4f6ff'
        cv.glow(ell(x, y, s), c, 0.02, 0.8)
        if i % 2 == 0:
            cv.shape(ell(x, y, s), c, bevel=s * 0.6, gloss=0.8, shadow=0, outline=0.3, ow=0.004)
        else:
            th = math.degrees(math.atan2(y - cy, x - cx))
            cv.shape(rot(rrect(x - s * 1.7, y - s * 0.7, x + s * 1.7, y + s * 0.7, s * 0.6), -th + 90, x, y), c,
                     bevel=s * 0.5, gloss=0.8, shadow=0, outline=0.3, ow=0.004)
    return fin(cv, 'steel')


@reg
def hz_habitat_belt():
    cv = Canvas(5305)
    K.space(cv, '#020308', nstars=45)
    cx, cy, rx, ry, tl = 0.50, 0.42, 0.68, 0.22, -10
    t = math.radians(tl)

    def O(a, dr=0.0):
        x, y = (rx + dr) * math.cos(math.radians(a)), (ry + dr * 0.35) * math.sin(math.radians(a))
        return cx + x * math.cos(t) + y * math.sin(t), cy - x * math.sin(t) + y * math.cos(t)
    far, near = [], []
    rg = cv.rng
    for i in range(520):
        a = rg.random() * 360
        x, y = O(a, (rg.random() - 0.5) * 0.06)
        if math.sin(math.radians(a)) < 0:
            far.append((x, y, 0.0025 + 0.002 * rg.random()))
        else:
            near.append((x, y, 0.003 + 0.004 * rg.random() * math.sin(math.radians(a))))
    fm = dots(far, 0.8)
    cv.glow(fm, '#ffd8a0', 0.01, 0.5)
    cv.add('#ffe8c8', fm * 0.6)
    sun(cv, cx, cy, 0.035, halo='#ffc060', size=0.08)
    nm = dots(near, 0.8)
    cv.glow(nm, '#ffd8a0', 0.014, 0.9)
    cv.add('#fff4e0', nm)
    for (a, L, D) in ((124, 0.16, 0.05), (60, 0.19, 0.058), (92, 0.27, 0.08)):
        x, y = O(a, 0.0)
        y += 0.05 + 0.05 * (L > 0.2)
        dx = -math.sin(math.radians(a)) * rx
        dy = math.cos(math.radians(a)) * ry
        tang = -math.degrees(math.atan2(dy, dx)) + tl
        cyl_hab(cv, x, y, L, D, tang, col='#ece6dc', win='#ffd890', pcol='#c8b890', popen=18, plen=0.7, hinge=-1, wglow=0.3,
                capcol='#fffaf0', cap_end=1)
    return fin(cv, 'steel')


@reg
def hz_sunward_habitat_shell():
    cv = Canvas(5306)
    K.space(cv, '#06040a', nstars=40)
    sx, sy, sr = 0.02, 0.40, 0.30
    sun(cv, sx, sy, sr, core='#fffdf0', halo='#ff9a30', size=0.16)
    K.rays(cv, sx, sy, '#ffe0a0', n=16, strength=0.25, length=1.1)
    pc = (sx - 0.34, sy + 0.02)
    pl = []
    rg = cv.rng
    for ri, rr in enumerate((0.47, 0.54, 0.61, 0.68)):
        da = 0.05 / rr
        a = -0.95 + (ri % 2) * da * 0.5
        while a < 0.95:
            if rg.random() > 0.18:
                px, py = pc[0] + rr * math.cos(a), pc[1] + rr * math.sin(a)
                w, h = 0.020, 0.028
                ca, sa = math.cos(a), math.sin(a)
                pl.append([(px + ca * w * sx_ - sa * h * sy_, py + sa * w * sx_ + ca * h * sy_) for (sx_, sy_) in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            a += da * (1.0 + 0.4 * rg.random())
    pm = polys(pl, 0.8)
    cv.mul(blur(shift(pm, 0.01, 0.0), 0.006), 0.5)
    cv.over('#1a120c', pm)
    cv.add('#ff9a40', (pm - shift(pm, 0.006, 0.0)).clip(0, 1) * 0.8)
    struts = Z()
    for rr in (0.47, 0.61):
        struts = union(struts, arc(pc[0], pc[1], rr + 0.035, rr + 0.035, -54, 54, 0.004))
    cv.over('#2a1a10', struts * 0.8)
    cyl_hab(cv, 0.72, 0.64, 0.36, 0.14, 8, col='#e4e0da', win='#ffcf80', lit=-1, pcol='#c8b8a0', popen=18, plen=0.72,
            hinge=1, amb=0.06, capcol='#fff6e0', cap_end=-1, wglow=0.3)
    return fin(cv, 'steel')


# ============================================================== LIFE-SUPPORT CHAIN
@reg
def hz_slag_shield_shell():
    cv = Canvas(5307)
    K.space(cv, '#05060c', nstars=55)
    cx, cy, R, Ri = 0.52, 0.53, 0.38, 0.29
    shell = lumpy(cx, cy, R, 77, k=0.05, n=40)
    a0, a1 = -40, 105
    streaks = []
    rg = cv.rng
    for i in range(9):
        y0 = -0.05 + i * 0.09
        x0 = -0.05
        dx, dy = cx - x0 - 0.05, cy - y0 - 0.02
        d = math.hypot(dx, dy)
        ex, ey = x0 + dx / d * (d - R * 1.02), y0 + dy / d * (d - R * 1.02)
        if ex > x0 + 0.02:
            streaks.append(((x0 + (ex - x0) * 0.25 * rg.random(), y0 + (ey - y0) * 0.25 * rg.random()), (ex, ey)))
    sm = lines(streaks, 0.006, soft=1.2)
    cv.glow(sm, '#9ab8ff', 0.012, 0.6)
    cv.add('#d8e4ff', sm * 0.55)
    n = noise(cv.rng, 14, 3)
    rub = np.clip(C('#7a6650') * (0.55 + 0.75 * n[..., None]), 0, 1)
    cv.shape(shell, rub, bevel=0.06, depth=1.6, gloss=0.15, shadow=0.4, outline=0.6)
    bumps = []
    for i in range(70):
        a = rg.random() * 6.283
        d = rg.random() ** 0.6 * R * 0.92
        bumps.append((cx + d * math.cos(a), cy + d * math.sin(a), 0.008 + 0.014 * rg.random()))
    bm = dots(bumps, 1.0) * shell
    cv.mul(shift(bm, 0.006, 0.008) * (1 - bm), 0.45)
    cv.add('#e0c8a8', bm * 0.18)
    wedge = pie(cx, cy, 0.8, a0, a1, soft=0.8)
    cut = wedge * ell(cx, cy, R + 0.04)
    cv.over(rgrad(cx - 0.1, cy - 0.1, R * 1.2, '#3a2c22', '#120c08'), cut)
    inner = wedge * ell(cx, cy, Ri)
    cv.over('#06060c', inner)
    face = Z()
    for a in (a0, a1):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        nx, ny = -sa, ca
        w = 0.024 * (1 if a == a0 else -1)
        face = union(face, poly([(cx + ca * Ri, cy + sa * Ri), (cx + ca * R, cy + sa * R),
                                 (cx + ca * R + nx * w, cy + sa * R + ny * w), (cx + ca * Ri + nx * w, cy + sa * Ri + ny * w)]))
    cv.shape(face, rub * 1.25, bevel=0.008, gloss=0.1, shadow=0.3, outline=0.5)
    sub_cv = Canvas(1)
    sub_cv.img = cv.img.copy()
    wheel(sub_cv, cx + 0.02, cy + 0.02, 0.23, k=0.5, tilt=-25, tube=0.042, col='#fbfbf8', spokes=6, hub=0.04, win='#ffd070',
          light=(0.4, -0.7), backdark=0.15)
    sub_cv.glow(ell(cx, cy, 0.2, 0.09), '#ffe8b0', 0.04, 0.25)
    cv.img = cv.img * (1 - inner[..., None]) + sub_cv.img * inner[..., None]
    cv.add('#ffd890', blur(inner, 0.03) * inner * 0.12)
    return fin(cv, 'steel')


@reg
def hz_radiator_vane_array():
    cv = Canvas(5308)
    K.space(cv, '#030204', nstars=45)
    sun(cv, 0.07, 0.24, 0.032, core='#ffffff', halo='#c8d8ff', size=0.06)
    hx, hy = 0.58, 0.74
    vanes = []
    for i in range(9):
        a = math.radians(196 + i * 18.5)
        L = 0.52 - abs(i - 4) * 0.035
        ca, sa = math.cos(a), math.sin(a)
        px, py = -sa, ca
        w0, w1 = 0.026, 0.044
        r0 = 0.07
        vanes.append([(hx + ca * r0 + px * w0, hy + sa * r0 + py * w0), (hx + ca * L + px * w1, hy + sa * L + py * w1),
                      (hx + ca * (L + 0.02), hy + sa * (L + 0.02)),
                      (hx + ca * L - px * w1, hy + sa * L - py * w1), (hx + ca * r0 - px * w0, hy + sa * r0 - py * w0)])
    vm = polys(vanes, 0.6)
    heat = rgrad(hx, hy, 0.55, '#ff7a28', '#0c0404', 0.9)
    cv.glow(vm * ell(hx, hy, 0.25), '#ff4a10', 0.05, 0.6)
    cv.shape(vm, heat, bevel=0.008, gloss=0.2, shadow=0, outline=0.6, grad=0)
    ribs = []
    for v in vanes:
        (x0, y0), (x1, y1) = ((v[0][0] + v[4][0]) / 2, (v[0][1] + v[4][1]) / 2), v[2]
        ribs.append(((x0, y0), (x0 + (x1 - x0) * 0.95, y0 + (y1 - y0) * 0.95)))
    rm = lines(ribs, 0.005, soft=1.0) * vm
    cv.mul(rm, 0.45)
    edge = lines([(v[0], v[1]) for v in vanes], 0.004, soft=1.0)
    cv.add('#f0f4ff', edge * 0.45)
    cv.shape(rect(hx - 0.2, hy - 0.012, hx + 0.24, hy + 0.012), '#5a626c', bevel=0.005, shadow=0.2)
    cyl_hab(cv, hx + 0.02, hy + 0.06, 0.26, 0.085, 0, col='#d4d8de', win='#ffc070', petals=False, nwin=1, lit=-1, amb=0.1)
    ball(cv, hx, hy, 0.06, '#c8ccd2', (-0.9, -0.3), amb=0.1)
    cv.glow(ell(hx, hy, 0.05), '#ff6a20', 0.03, 0.4)
    return fin(cv, 'steel')


@reg
def hz_comet_cistern():
    cv = Canvas(5309)
    K.space(cv, '#04081a', neb='#10224a', nstars=60)
    nx_, ny_ = 0.40, 0.40
    cv.glow(ell(nx_, ny_, 0.26, 0.22), '#9fd8ff', 0.10, 0.75)
    cv.add('#c8eaff', blur(ell(nx_ - 0.04, ny_, 0.30, 0.26), 0.05) * 0.25)
    pipes = [bez((0.50, 0.50), (0.62, 0.52), (0.66, 0.66), (0.72, 0.76), 20),
             bez((0.44, 0.56), (0.50, 0.70), (0.62, 0.80), (0.70, 0.84), 20),
             bez((0.56, 0.42), (0.74, 0.44), (0.82, 0.56), (0.82, 0.72), 20)]
    for p in pipes:
        cv.shape(line(p, 0.016), '#c0c8d2', bevel=0.006, gloss=0.6, shadow=0.35, outline=0.6, ow=0.006)
    wheel(cv, 0.80, 0.80, 0.11, k=0.42, tilt=12, tube=0.022, col='#eef0f2', spokes=4, hub=0.026, win='#ffe0a0', nwin=5)
    nuc = lumpy(nx_, ny_, 0.19, 11, k=0.22, n=30, sx=1.15)
    n = noise(cv.rng, 12, 3)
    cv.shape(nuc, np.clip(C('#4a4440') * (0.6 + 0.7 * n[..., None]), 0, 1), bevel=0.05, depth=1.5, gloss=0.1, shadow=0.3, outline=0.6)
    net = Z()
    for k in range(-3, 4):
        net = union(net, arc(nx_ + k * 0.012, ny_, 0.21 * math.cos(k * 0.38), 0.24, 0, 360, 0.006))
        net = union(net, arc(nx_, ny_ + k * 0.06, 0.25, 0.04 + 0.0 * k, 0, 360, 0.006))
    net = net * nuc
    cv.add('#dfe8f0', net * 0.85)
    cv.add('#ffffff', nuc * ell(nx_ - 0.07, ny_ - 0.08, 0.10, 0.07, soft=10.0) * 0.35)
    cv.add('#cfe0ff', nuc * blur(sub(nuc, shift(nuc, 0.015, 0.02)), 0.006) * 0.6)
    return fin(cv, 'steel')


@reg
def hz_wilderness_cylinder():
    cv = Canvas(5310)
    g = cyl_cast(cam=(0.0, -0.70), f=0.46, vx=0.5, vy=0.40, L=14.0)
    phi, z = g['phi'], g['z']
    t1 = ptex(cv.rng, g, 26, 30, 2.6, 0.9)
    t2 = ptex(cv.rng, g, 64, 48, 6.0, 0.7)
    forest, meadow, marsh = C('#0f3a16'), C('#6aae3a'), C('#a8a848')
    m1 = smooth(t1 + 0.12 * np.sin(z * 9.0), 0.44, 0.52)[..., None]
    col = meadow * (1 - m1) + forest * m1
    m2 = (smooth(t2, 0.62, 0.7) * (1 - m1[..., 0]))[..., None]
    col = col * (1 - m2) + marsh * m2
    col = col * (0.8 + 0.4 * t2[..., None])
    riv = Z()
    for (p0, amp) in ((-62.0, 7.0), (58.0, 6.0), (178.0, 6.0)):
        pc = p0 + amp * np.sin(z * 4.0 + p0)
        riv = np.maximum(riv, smooth(2.2 - np.abs(((phi - pc + 180) % 360) - 180), 0.0, 0.8))
    dp = (phi + 96.0) / 24.0
    lk = ((dp ** 2 + ((z - 0.95) / 0.36) ** 2) + (t2 - 0.5) * 0.4 < 1.0).astype(np.float32)
    lk = np.maximum(blur(lk, 0.003), riv)[..., None]
    water = vgrad('#8ac8f8', '#3a7ac0', 0.40, 0.70)
    col = col * (1 - lk) + water * lk
    col = haze(col, g, '#9ec4ea', 3.2, 0.85)
    col = col * (1 - g['cap'][..., None]) + C('#cfe2f4') * g['cap'][..., None]
    cv.fill(np.clip(col, 0, 1))
    sunline(cv, g, 0.010, vp_glow=0.4)
    birds = []
    for (x, y, s) in ((0.30, 0.30, 0.045), (0.38, 0.25, 0.038), (0.39, 0.34, 0.036), (0.46, 0.21, 0.03), (0.47, 0.37, 0.03), (0.53, 0.18, 0.024)):
        birds.append(((x - s, y - s * 0.55), (x - s * 0.45, y - s * 0.2), (x, y), (x + s * 0.45, y - s * 0.2), (x + s, y - s * 0.55)))
    bm = lines(birds, 0.012, soft=1.0)
    cv.add('#ffffff', blur(bm, 0.006) * 0.3)
    cv.over('#10181e', bm)
    return fin(cv, 'steel')


@reg
def hz_ecopoiesis_core():
    cv = Canvas(5311)
    K.interior(cv, '#031a1c', '#0c4a48', 0.5, 0.45)
    cx, cy, r = 0.5, 0.42, 0.19
    cv.glow(ell(cx, 0.88, 0.28, 0.05), '#3aff9a', 0.05, 0.35)
    rcx, rcy, rrx, rry = cx, 0.56, 0.32, 0.085
    rm = sub(ell(rcx, rcy, rrx, rry), ell(rcx, rcy, rrx - 0.045, rry - 0.03))
    back = rm * band(-1, rcy)
    front = rm * band(rcy, 2)
    pipes = [('#3a8aff', bez((0.21, 0.59), (0.00, 0.58), (0.06, 0.93), (0.31, 0.645))),
             ('#3ad86a', bez((0.79, 0.59), (1.00, 0.58), (0.94, 0.93), (0.69, 0.645))),
             ('#ffb030', bez((0.41, 0.645), (0.30, 0.97), (0.70, 0.97), (0.59, 0.645)))]
    cv.shape(back, '#4a5a5e', bevel=0.02, gloss=0.4, shadow=0.2)
    cv.shape(rect(cx - 0.05, 0.60, cx + 0.05, 0.80), '#2a3638', bevel=0.02, gloss=0.3)
    cv.glow(ell(cx, cy, r), '#4aff8a', 0.10, 1.0)
    n = noise(cv.rng, 7, 3)
    land = np.clip((n - 0.5) * 5, 0, 1)
    base = full3('#1a8a5a') * (1 - land[..., None]) + C('#8af05a') * land[..., None]
    cv.over(np.clip(base * sph('#ffffff', cx, cy, r, (-0.5, -0.6), 0.45, 0.4, 16), 0, 1), ell(cx, cy, r, soft=1.0))
    cv.add('#d8ffe8', ell(cx, cy, r) * np.clip((n - 0.62) * 4, 0, 1) * 0.6)
    cv.add('#9affc0', sub(ell(cx, cy, r + 0.012), ell(cx, cy, r - 0.01)) * 0.6)
    for (c, p) in pipes:
        pm = line(p, 0.032)
        cv.glow(pm, c, 0.02, 0.35)
        cv.shape(pm, c, bevel=0.014, gloss=0.6, shadow=0.35, outline=0.55)
    cv.shape(front, agrad('#c8d4d8', '#4a5a60', 60), bevel=0.02, gloss=0.6, shadow=0.3)
    for (x, y) in ((0.24, 0.585), (0.76, 0.585), (0.42, 0.64), (0.58, 0.64)):
        cv.shape(ell(x, y, 0.024, 0.016), '#8a9aa0', bevel=0.008, gloss=0.5, shadow=0, outline=0.5, ow=0.005)
    return fin(cv, 'steel')


# ============================================================== DISTRICTS: WORK
@reg
def hz_spindle_workshops():
    cv = Canvas(5312)
    g = cyl_cast(cam=(0.20, 0.24), f=0.42, vx=0.60, vy=0.40, L=5.0)
    phi, z = g['phi'], g['z']
    t1 = ptex(cv.rng, g, 48, 30, 3.0, 0.8)
    chk = ((np.floor((phi + 180) / 12.0) + np.floor(z * 2.5)) % 2)[..., None]
    land = (full3('#4a8a46') * (1 - chk) + C('#9aa850') * chk) * (0.8 + 0.4 * t1[..., None])
    wins = union(phiband(phi, -30, 30), phiband(phi, 90, 150), phiband(phi, 210, 270))
    col = land * (1 - wins[..., None]) + C('#16264e') * wins[..., None]
    col = haze(col, g, '#8aa4c4', 2.2, 0.8)
    col = col * (1 - g['cap'][..., None]) + C('#9ab0cc') * g['cap'][..., None]
    cv.fill(np.clip(col, 0, 1))
    P = lambda zz, du=0.0, dv=0.0: axis_pt(g, zz, du, dv)
    rr = 0.06
    zs = [0.30, 0.42, 0.58, 0.80, 1.1, 1.6, 2.4, 3.6, 5.0]
    top = [P(zz, 0, rr) for zz in zs]
    bot = [P(zz, 0, -rr) for zz in zs]
    lft = [P(zz, -rr, 0) for zz in zs]
    rgt = [P(zz, rr, 0) for zz in zs]
    segs = [tuple(top), tuple(bot), tuple(lft), tuple(rgt)]
    for i in range(len(zs) - 1):
        segs.append((top[i], rgt[i + 1]))
        segs.append((bot[i], lft[i + 1]))
        segs.append((top[i], lft[i]))
        segs.append((bot[i], rgt[i]))
    sm = lines(segs, 0.015)
    thin(cv, sm, '#c8d4e0', sh=0.35, ol=0.6, ow=0.008)
    boxes = [(2.6, 0.1, -0.06, '#8a9ab0'), (1.7, -0.11, 0.07, '#7a8ca4'), (1.15, 0.12, -0.08, '#9aaabe'),
             (0.80, -0.12, -0.02, '#6a7c94'), (0.55, 0.13, 0.03, '#8a9ab0')]
    for (zz, du, dv, c) in boxes:
        x, y = P(zz, du, dv)
        s = 0.11 * g['f'] / zz
        cv.shape(rect(x - s, y - s * 0.75, x + s, y + s * 0.75), c, bevel=s * 0.25, gloss=0.4, shadow=0.35, outline=0.6)
        cv.shape(poly([(x - s, y - s * 0.75), (x - s * 0.6, y - s * 1.05), (x + s * 1.3, y - s * 1.05), (x + s, y - s * 0.75)]),
                 lighten(c, 0.3), bevel=0.003, gloss=0.3, shadow=0, outline=0.5, ow=0.005)
        cv.add('#ffd890', rect(x - s * 0.6, y - s * 0.2, x + s * 0.6, y + s * 0.05) * 0.7)
    bx, by = P(0.55, 0.13, 0.03)
    sx, sy = bx - 0.10, by - 0.02
    for (pts, c) in (([P(0.40, 0.02, -0.06), (0.17, 0.66), (0.26, 0.56), (sx, sy)], '#e8b030'),
                     ([P(0.36, -0.05, 0.03), (0.12, 0.42), (0.24, 0.36), (bx - 0.02, by - 0.11)], '#d89a28')):
        arm = line(pts, 0.03)
        cv.shape(arm, c, bevel=0.009, gloss=0.6, shadow=0.35, outline=0.6)
        for p in pts[1:3]:
            cv.shape(ell(p[0], p[1], 0.022), '#5a6878', bevel=0.008, gloss=0.6, shadow=0, outline=0.5, ow=0.005)
    cv.glow(ell(sx, sy, 0.03), '#ffb060', 0.06, 1.0)
    cv.glow(ell(sx, sy, 0.015), '#ffffff', 0.025, 1.0)
    glint(cv, sx, sy, 0.05, '#ffffff')
    return fin(cv, 'steel')


@reg
def hz_zero_g_assembly_halls():
    cv = Canvas(5313)
    cv.fill(vgrad('#202a38', '#0c1018'))
    ribs = Z()
    for k in range(-3, 4):
        ribs = union(ribs, line([(0.5 + k * 0.22, -0.05), (0.5 + k * 0.32, 1.05)], 0.02))
    cv.add('#3a4a60', ribs * 0.5)
    dx, dy, dr = 0.62, 0.38, 0.27
    hole = ell(dx, dy, dr)
    cv.over('#010208', hole)
    for i in range(40):
        x, y = dx + (cv.rng.random() - 0.5) * 0.56, dy + (cv.rng.random() - 0.5) * 0.56
        cv.add('#ffffff', ell(x, y, 0.003 + 0.003 * cv.rng.random(), soft=1.0) * hole * (0.5 + 0.5 * cv.rng.random()))
    K.planet(cv, dx + 0.12, dy + 0.13, 0.07, 'moon')
    cv.shape(ring(dx, dy, dr + 0.02, dr + 0.02, 0.045), agrad('#c8d2dc', '#4a5664', 50), bevel=0.016, gloss=0.6, shadow=0.4)
    cv.shape(ell(dx + dr + 0.10, dy, 0.04, 0.26), hgrad('#a8b4c0', '#4a5664', dx + dr + 0.06, dx + dr + 0.14), bevel=0.02, gloss=0.5)
    for (lx, ly) in ((0.10, 0.08), (0.36, 0.06)):
        cv.add('#e8f4ff', blur(poly([(lx - 0.02, ly), (lx + 0.02, ly), (lx + 0.22, ly + 0.6), (lx - 0.06, ly + 0.6)]), 0.03) * 0.15)
        cv.glow(ell(lx, ly, 0.018), '#ffffff', 0.03, 1.0)
    a = (0.08, 0.86)
    b = (0.56, 0.52)
    ux, uy = b[0] - a[0], b[1] - a[1]
    Ln = math.hypot(ux, uy)
    ux, uy = ux / Ln, uy / Ln
    nx, ny = uy, -ux
    h = 0.11
    n = 6
    seg = []
    for i in range(n):
        t0, t1 = i / n * Ln, (i + 1) / n * Ln
        p0 = (a[0] + ux * t0, a[1] + uy * t0)
        p1 = (a[0] + ux * t1, a[1] + uy * t1)
        q0 = (p0[0] + nx * h, p0[1] + ny * h)
        q1 = (p1[0] + nx * h, p1[1] + ny * h)
        if i < n - 1:
            seg += [(p0, p1), (q0, q1), (p0, q0), (q0, p1)]
        else:
            seg += [(p0, q0), (p0, (p0[0] + ux * 0.03, p0[1] + uy * 0.03))]
    p_end = (a[0] + ux * Ln, a[1] + uy * Ln)
    seg.append(((p_end[0] + 0.03, p_end[1] - 0.06), (p_end[0] + 0.11, p_end[1] - 0.02)))
    seg.append(((p_end[0] + 0.02, p_end[1] - 0.15), (p_end[0] + 0.05, p_end[1] - 0.24)))
    tm = lines(seg, 0.017)
    cv.shape(tm, '#f0c030', bevel=0.006, gloss=0.6, shadow=0.4, outline=0.6, ow=0.007)
    for (x, y, s, an) in ((0.30, 0.42, 0.11, 35), (0.50, 0.24, 0.09, -25), (0.78, 0.74, 0.10, -60)):
        cv.shape(person(x, y + s / 2, s, an), '#f4f6f8', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.6, ow=0.006)
    for (x, y, an, fl) in ((0.20, 0.22, 10, 190), (0.84, 0.88, -20, 330)):
        flare(cv, x - 0.05 * math.cos(math.radians(an)), y + 0.05 * math.sin(math.radians(an)), fl, 0.07, 0.014, '#9fe8ff')
        cv.shape(rot(rrect(x - 0.055, y - 0.032, x + 0.055, y + 0.032, 0.012), an, x, y), '#e8e2d8', bevel=0.012, gloss=0.5, shadow=0.35)
        cv.shape(rot(rect(x + 0.0, y - 0.022, x + 0.04, y + 0.0), an, x, y), '#2a4060', bevel=0.004, gloss=0.6, shadow=0, outline=0.4, ow=0.004)
        glint(cv, x + 0.06, y - 0.03, 0.025, '#ffffff')
    return fin(cv, 'steel')


@reg
def hz_swarm_fabrication_commons():
    cv = Canvas(5314)
    K.interior(cv, '#050e12', '#10303a', 0.5, 0.45)
    ecx, ecy, erx, ery = 0.5, 0.80, 0.34, 0.07
    tanks = []
    for i in range(6):
        a = math.radians(30 + 60 * i)
        tanks.append((ecx + erx * math.cos(a), ecy + ery * math.sin(a), math.sin(a)))
    tanks.sort(key=lambda t: t[2])
    gx, gy, gr = 0.5, 0.38, 0.26
    gm = K.gear(gx, gy, gr, teeth=10, hole=0.3)
    n = noise(cv.rng, 10, 2)
    edge = gx + 0.01 + (n - 0.5) * 0.12
    solid = gm * smooth(edge - XN, -0.01, 0.01)
    ghost = gm * (1 - smooth(edge - XN, -0.01, 0.01))
    stream = []
    rg = cv.rng
    for (x, y, s) in tanks:
        for k in range(10):
            tt = rg.random()
            px = x + (gx + 0.12 - x) * tt + (rg.random() - 0.5) * 0.04
            py = y - 0.12 - (y - 0.12 - gy - 0.1) * tt
            stream.append((px, py, 0.004 + 0.003 * rg.random()))
    sm = dots(stream, 0.8)
    cv.glow(sm, '#3affe0', 0.012, 0.6)
    cv.add('#c8fff4', sm * 0.7)
    cv.add('#2ad8c8', ghost * 0.16)
    cv.glow(solid, '#ffb030', 0.03, 0.3)
    cv.shape(solid, agrad('#fff0a0', '#a87018', 50), bevel=0.035, depth=1.4, gloss=0.7, shadow=0.35, outline=0.6)
    mot = []
    ys, xs = np.where(ghost[::4, ::4] > 0.5)
    sel = rg.choice(len(xs), size=min(len(xs), 260), replace=False)
    for j in sel:
        x, y = XN[ys[j] * 4, xs[j] * 4], YN[ys[j] * 4, xs[j] * 4]
        x += (rg.random() - 0.3) * 0.05 * max(0, (x - gx)) * 6
        mot.append((x, y, 0.004 + 0.004 * rg.random()))
    mm = dots(mot, 0.8)
    cv.glow(mm, '#3affe0', 0.012, 0.8)
    cv.add('#e0fffa', mm)
    for (x, y, s) in tanks:
        sc = 0.9 + 0.15 * s
        w, h = 0.045 * sc, 0.13 * sc
        cv.shape(rrect(x - w, y - h, x + w, y, w * 0.9), cyl_col('#a8b8c0', x, y - h / 2, 90, w * 2, -1, 0.3), bevel=0.01, gloss=0.4, shadow=0.35, outline=0.6)
        cv.over('#2ac8b8', rect(x - w, y - h * 0.55, x + w, y - h * 0.42) * rrect(x - w, y - h, x + w, y, w * 0.9) * 0.9)
        cv.glow(ell(x, y - h, w * 0.6), '#3affe0', 0.02, 0.6)
    return fin(cv, 'steel')


# ============================================================== DISTRICTS: MINDS
def smile_floor(x, base, curve):
    return base - curve * (x - 0.5) ** 2


@reg
def hz_ring_colleges():
    cv = Canvas(5315)
    cv.fill(vgrad('#2a1c16', '#140c0a'))
    wx0, wx1, wy0, wy1 = 0.25, 0.75, 0.05, 0.66
    win = union(rect(wx0, wy0 + 0.16, wx1, wy1), ell(0.5, wy0 + 0.17, 0.25, 0.17) * band(-1, wy0 + 0.17))
    cv.over(vgrad('#050a2a', '#1a2c66', wy0, wy1), win)
    for i in range(36):
        x, y = wx0 + cv.rng.random() * (wx1 - wx0), wy0 + cv.rng.random() * (wy1 - wy0)
        cv.add('#ffffff', ell(x, y, 0.003 + 0.004 * cv.rng.random() ** 2, soft=1.0) * win * (0.5 + 0.5 * cv.rng.random()))
    mull = union(rect(0.495, wy0, 0.505, wy1), rect(wx0, 0.38, wx1, 0.39), arc(0.5, wy0 + 0.17, 0.25, 0.17, 180, 360, 0.012))
    cv.over('#3a2a20', mull * 0.9)
    base, curve = 0.80, 1.25
    fl = (YN > smile_floor(XN, base, curve)).astype(np.float32)
    fl = blur(fl, 0.002)
    n = noise(cv.rng, 9, 2)
    cv.shape(fl, np.clip(vgrad('#c8a070', '#6a4a2c', 0.5, 1.0) * (0.85 + 0.3 * n[..., None]), 0, 1), bevel=0.0, shadow=0, outline=0.5, grad=0)
    path = (np.abs(YN - smile_floor(XN, base + 0.06, curve)) < 0.018).astype(np.float32)
    cv.add('#f0d8a8', blur(path, 0.003) * fl * 0.25)

    def college(x, s, flip):
        yb = smile_floor(x, base, curve) + 0.01
        slope = -2 * curve * (x - 0.5)
        deg = -math.degrees(math.atan(slope))
        tiers = [(0.0, 0.16, 0.10), (0.10, 0.12, 0.08), (0.18, 0.08, 0.06)]
        for (y0, w, h) in tiers:
            hw = w * s
            m = rect(x - hw, yb - (y0 + h) * s, x + hw, yb - y0 * s)
            cv.shape(rot(m, deg, x, yb), '#e2c48c', bevel=0.008, gloss=0.3, shadow=0.35, outline=0.6)
            cols = []
            nc = max(3, int(w * 40))
            for k in range(nc):
                cx_ = x - hw * 0.85 + k * (hw * 1.7) / (nc - 1)
                cols.append((cx_ - 0.006 * s * 3, yb - (y0 + h * 0.8) * s, cx_ + 0.006 * s * 3, yb - (y0 + 0.01) * s))
            cm = Z()
            for c_ in cols:
                cm = union(cm, rect(*c_))
            cm = rot(cm, deg, x, yb)
            cv.add('#ffc860', cm * 0.9)
    college(0.10, 0.85, 1)
    college(0.24, 1.0, 1)
    college(0.90, 0.85, -1)
    college(0.76, 1.0, -1)
    lb = smile_floor(0.5, base, curve) + 0.01
    cv.shape(rect(0.37, lb - 0.15, 0.63, lb), '#ecd09a', bevel=0.012, gloss=0.3, shadow=0.4, outline=0.6)
    cm = Z()
    for k in range(6):
        x = 0.395 + k * 0.042
        cm = union(cm, rect(x, lb - 0.13, x + 0.02, lb - 0.015))
    cv.add('#ffc860', cm * 0.95)
    cv.shape(rect(0.35, lb - 0.17, 0.65, lb - 0.145), '#f4dcae', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.5)
    K.dome(cv, 0.5, lb - 0.17, 0.12, 0.12, col='#d8b070', finial='#f0d080', ribs=5)
    cv.glow(ell(0.5, lb - 0.07, 0.12, 0.06), '#ffb040', 0.04, 0.25)
    return fin(cv, 'steel')


@reg
def hz_freefall_institutes():
    cv = Canvas(5316)
    cv.fill(rgrad(0.5, 0.5, 0.72, '#4a3a9a', '#0e0a2c', 1.2))
    cx, cy = 0.5, 0.5
    sw = Z()
    for k in (0.25, 0.5, 0.75):
        sw = union(sw, ring(cx, cy, 0.44, 0.44 * k, 0.005), ring(cx, cy, 0.44 * k, 0.44, 0.005))
    cv.add('#8a7ae0', sw * 0.22)
    cv.add('#b8a8ff', ring(cx, cy, 0.44, 0.44, 0.012) * 0.35)
    ph = (1 + 5 ** 0.5) / 2
    V = [(-1, ph, 0), (1, ph, 0), (-1, -ph, 0), (1, -ph, 0), (0, -1, ph), (0, 1, ph), (0, -1, -ph), (0, 1, -ph),
         (ph, 0, -1), (ph, 0, 1), (-ph, 0, -1), (-ph, 0, 1)]
    a, b = 0.5, 0.35
    P3 = []
    for (x, y, z) in V:
        x1 = x * math.cos(a) + z * math.sin(a)
        z1 = -x * math.sin(a) + z * math.cos(a)
        y1 = y * math.cos(b) - z1 * math.sin(b)
        z2 = y * math.sin(b) + z1 * math.cos(b)
        P3.append((cx + x1 * 0.12, cy + y1 * 0.12, z2))
    E = []
    for i in range(12):
        for j in range(i + 1, 12):
            d = sum((V[i][k] - V[j][k]) ** 2 for k in range(3))
            if abs(d - 4.0) < 0.01:
                E.append((i, j))
    lm = lines([((P3[i][0], P3[i][1]), (P3[j][0], P3[j][1])) for (i, j) in E], 0.007, soft=1.0)
    cv.glow(ell(cx, cy, 0.17), '#ffd890', 0.08, 0.6)
    cv.glow(lm, '#ffd070', 0.012, 0.8)
    cv.add('#fff4d0', lm * 0.9)
    for (x, y, z) in P3:
        r = 0.016 + 0.006 * (z + 1.9) / 3.8
        cv.glow(ell(x, y, r), '#ffe0a0', 0.02, 0.9)
        cv.add('#ffffff', ell(x, y, r, soft=1.0))
    figs = [(0.21, 0.27, 0.19, -40, False), (0.80, 0.24, 0.17, 35, True), (0.84, 0.62, 0.19, 80, False),
            (0.64, 0.84, 0.17, 160, True), (0.30, 0.79, 0.19, -145, False), (0.15, 0.55, 0.16, -85, True)]
    for (x, y, s, an, ghost) in figs:
        m = rot(X.figure(x, y + s / 2, s, arm='out', robe=True), an, x, y)
        if ghost:
            cv.glow(m, '#a8c8ff', 0.025, 0.7)
            cv.add('#d8e8ff', m * 0.5)
        else:
            cv.shape(m, '#d8b878', bevel=0.012, gloss=0.4, shadow=0.35, outline=0.6, ow=0.006)
    return fin(cv, 'steel')


@reg
def hz_swarm_academy():
    cv = Canvas(5317)
    K.space(cv, '#02030a', neb='#0a1840', nstars=45)
    front = [(0.37, 0.22), (0.56, 0.19), (0.56, 0.81), (0.37, 0.84)]
    side = [(0.56, 0.19), (0.65, 0.25), (0.65, 0.75), (0.56, 0.81)]
    habs = [(0.14, 0.15, 0.04, 'sphere'), (0.85, 0.13, 0.045, 'wheel'), (0.88, 0.44, 0.036, 'cyl'), (0.15, 0.48, 0.038, 'cyl'),
            (0.84, 0.83, 0.042, 'sphere'), (0.17, 0.84, 0.042, 'wheel'), (0.30, 0.09, 0.026, 'cyl'), (0.68, 0.08, 0.026, 'sphere'),
            (0.80, 0.62, 0.028, 'wheel'), (0.24, 0.66, 0.026, 'sphere'), (0.50, 0.92, 0.028, 'cyl'), (0.25, 0.30, 0.022, 'sphere')]
    src = front + side[1:3] + [(0.37, 0.53), (0.65, 0.5)]
    segs = []
    for (x, y, s, k) in habs:
        best = min(src, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)
        segs.append((best, (x, y)))
    bm = lines(segs, 0.006, soft=1.0)
    cv.glow(bm, '#7ab8ff', 0.014, 0.8)
    cv.add('#e8f4ff', bm * 0.9)
    cv.glow(polys([front, side]), '#5a9aff', 0.06, 0.5)
    cv.shape(poly(side), vgrad('#10141c', '#06070a', 0.2, 0.8), bevel=0.004, gloss=0.2, shadow=0, outline=0.6)
    cv.shape(poly(front), hgrad('#3a4458', '#121620', 0.37, 0.56), bevel=0.006, gloss=0.3, shadow=0, outline=0.6)
    em = lines([((0.37, 0.84), (0.37, 0.22), (0.56, 0.19), (0.65, 0.25))], 0.007, soft=1.0)
    cv.glow(em, '#9fd0ff', 0.018, 0.9)
    cv.add('#f0f8ff', em)
    cv.add('#6a9ad8', lines([((0.40, y), (0.53, y - 0.004)) for y in (0.34, 0.46, 0.58, 0.70)], 0.005, soft=1.0) * 0.5)
    for (x, y, s, k) in habs:
        cv.glow(ell(x, y, s), '#9fd0ff', 0.02, 0.4)
        mini_hab(cv, x, y, s, k, col='#d8e4f0', ang=25, win='#bfe0ff')
    return fin(cv, 'steel')


# ============================================================== DISTRICTS: MARKETS
@reg
def hz_ring_bazaar():
    cv = Canvas(5318)
    cv.fill(vgrad('#0e0408', '#3a1410', 0.0, 0.9))
    kink = 0.62

    def W(t):
        if t <= 0.5:
            return 0.13 + 0.67 * (1 - t / 0.5) ** 1.6
        return 0.13 - 0.08 * ((t - 0.5) / 0.5)

    def edge(t, side):
        if t <= 0.5:
            y = kink + (1.05 - kink) * (1 - t / 0.5) ** 1.6
        else:
            q = (t - 0.5) / 0.5
            y = kink - (kink + 0.06) * q ** 1.1
            return (0.5 - 0.10 * q ** 2 + side * W(t), y)
        return (0.5 + side * W(t), y)
    ts = np.concatenate([np.linspace(0, 0.5, 24), np.linspace(0.52, 1.0, 16)])
    fl = poly([edge(t, -1) for t in ts] + [edge(t, 1) for t in ts[::-1]])
    cv.over(np.clip(vgrad('#ffd890', '#c87a3a', -0.05, kink) * (YN < kink)[..., None] +
                    vgrad('#b06030', '#5a2210', kink, 1.0) * (YN >= kink)[..., None], 0, 1), fl)
    tl = []
    for sd in (-0.6, -0.2, 0.2, 0.6):
        tl.append(tuple(edge(t, sd) for t in ts))
    for t in (0.06, 0.15, 0.25, 0.36, 0.5, 0.62, 0.74, 0.86):
        tl.append((edge(t, -1), edge(t, 1)))
    cv.mul(lines(tl, 0.006, soft=1.0) * fl, 0.3)
    cv.add('#fff0c0', blur(rect(0.42, -0.1, 0.58, 0.2), 0.04) * fl * 0.5)
    awn = [('#d8302a', '#f4e4c0'), ('#2a6ac8', '#f4e4c0'), ('#e0a020', '#8a2a1a'), ('#2a9a5a', '#f4e4c0')]
    for i, t in enumerate((0.92, 0.80, 0.68, 0.56, 0.42, 0.24, 0.04)):
        for side in (-1, 1):
            x, y = edge(t, side * 0.92)
            sw = W(t) * (0.42 if t < 0.5 else 0.7)
            xo = x - side * sw * 0.45
            ca, cb = awn[(i + (side > 0) * 2) % 4]
            if t > 0.5:
                am = rect(xo - sw * 0.45, y - sw * 0.35, xo + sw * 0.45, y + sw * 0.35)
                st = (np.sin((XN - xo) / (sw * 0.22) * math.pi) > 0).astype(np.float32)
                cv.shape(am, full3(ca) * st[..., None] + C(cb) * (1 - st[..., None]), bevel=0.003, gloss=0.3, shadow=0.3, outline=0.5, ow=0.005)
                continue
            cv.shape(rect(xo - sw * 0.5, y - sw * 0.85, xo + sw * 0.5, y), '#4a1c10', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.6)
            cv.add('#ffb040', rect(xo - sw * 0.38, y - sw * 0.7, xo + sw * 0.38, y - sw * 0.35) * 0.8)
            aw = poly([(xo - sw * 0.66, y - sw * 0.68), (xo + sw * 0.66, y - sw * 0.68), (xo + sw * 0.5, y - sw * 1.15), (xo - sw * 0.5, y - sw * 1.15)])
            st = (np.sin((XN - xo) / (sw * 0.22) * math.pi) > 0).astype(np.float32)
            col = full3(ca) * st[..., None] + C(cb) * (1 - st[..., None])
            cv.shape(aw, col, bevel=0.004, gloss=0.3, shadow=0.3, outline=0.6, ow=0.006)
            cv.shape(rect(xo + side * sw * 0.05 - sw * 0.28, y - sw * 0.32, xo + side * sw * 0.05 + sw * 0.28, y), '#b07a3a',
                     bevel=0.004, gloss=0.2, shadow=0.3, outline=0.6, ow=0.005)
    lamps, cords = [], []
    for t in (0.42, 0.30, 0.14):
        (xl, yl), (xr, yr) = edge(t, -0.95), edge(t, 0.95)
        hh = W(t) * 0.75
        pts = []
        for k in range(9):
            q = k / 8.0
            x = xl + (xr - xl) * q
            y = yl - hh + (yr - yl) * q + 4 * q * (1 - q) * hh * 0.35
            pts.append((x, y))
            if 0 < k < 8:
                lamps.append((x, y + 0.006, 0.006 + W(t) * 0.022))
        cords.append(tuple(pts))
    cv.over('#f0b878', np.clip((0.56 - YN) / 0.6, 0, 1) * 0.55)
    cv.over('#1a0806', lines(cords, 0.004, soft=1.0) * 0.8)
    lm = dots(lamps, 0.8)
    cv.glow(lm, '#ff9a30', 0.025, 1.0)
    cv.add('#fff0b0', lm)
    crowd = Z()
    rg = cv.rng
    for (t, n, s) in ((0.05, 4, 0.24), (0.18, 6, 0.14), (0.33, 6, 0.085)):
        xl, y = edge(t, -0.55)
        xr, _ = edge(t, 0.55)
        for k in range(n):
            x = xl + (xr - xl) * (k + 0.3 + 0.4 * rg.random()) / n
            crowd = union(crowd, K.figure(x, y + s * 0.2 + rg.random() * 0.02, s))
    cv.over('#160604', crowd)
    return fin(cv, 'steel')


@reg
def hz_inter_habitat_exchange():
    cv = Canvas(5319)
    cv.fill(rgrad(0.5, 0.5, 0.75, '#3a2410', '#120a04'))
    cx, cy, R = 0.5, 0.5, 0.42
    shell = ell(cx, cy, R)
    cv.over(rgrad(cx, cy, R, '#4a2c10', '#e0a050', 1.6), shell)
    lat = Z()
    for k in (0.35, 0.7):
        lat = union(lat, ring(cx, cy, R * k, R, 0.006), ring(cx, cy, R, R * k, 0.006))
    cv.mul(lat * shell, 0.25)
    cv.shape(ring(cx, cy, R + 0.01, R + 0.01, 0.03), '#6a4420', bevel=0.012, gloss=0.4, shadow=0.3)
    figs = Z()
    for (n, rr, s, off) in ((12, R - 0.008, 0.13, 0.12), (7, 0.25, 0.085, 0.4)):
        for i in range(n):
            a = 2 * math.pi * i / n + off
            fx, fy = cx + rr * math.cos(a), cy + rr * math.sin(a)
            m = K.figure(fx, fy, s)
            deg = -(math.degrees(a) + 90)
            figs = union(figs, rot(m, deg, fx, fy))
    cv.shape(figs, '#24120a', bevel=0.004, gloss=0.2, shadow=0.0, outline=0.4, ow=0.005)
    cv.glow(ell(cx, cy, 0.14), '#ffb030', 0.08, 0.9)
    panels = [(0.0, -0.05, 0.07, 0.05, 8), (-0.09, 0.02, 0.05, 0.04, -12), (0.09, 0.03, 0.055, 0.04, 14), (0.0, 0.08, 0.06, 0.035, -4),
              (-0.06, -0.10, 0.035, 0.025, -20), (0.07, -0.10, 0.035, 0.025, 18)]
    for (dx, dy, w, h, an) in panels:
        x, y = cx + dx, cy + dy
        m = rot(rrect(x - w, y - h, x + w, y + h, 0.008), an, x, y)
        cv.glow(m, '#ffc040', 0.02, 0.7)
        cv.shape(m, agrad('#fff4c0', '#e08a20', 60), bevel=0.006, gloss=0.6, shadow=0.2, outline=0.5, ow=0.005)
        cv.over('#a85a10', rot(rect(x - w * 0.7, y - h * 0.15, x + w * 0.7, y + h * 0.15), an, x, y) * 0.5)
    return fin(cv, 'steel')


@reg
def hz_swarm_bourse():
    cv = Canvas(5320)
    K.space(cv, '#020104', nstars=60)
    scx, scy, sr = 0.5, 0.5, 0.27
    cv.glow(ell(scx, scy, sr), '#ff5a08', 0.035, 0.9)
    dd = np.sqrt((XN - scx) ** 2 + (YN - scy) ** 2) / sr
    cv.over(np.clip(rgrad(scx, scy, sr, '#fff6c0', '#ff7a10', 1.8), 0, 1), ell(scx, scy, sr, soft=1.0))
    n = noise(cv.rng, 12, 3)
    cv.mul(ell(scx, scy, sr) * np.clip((n - 0.55) * 2, 0, 1), 0.15)
    x0, x1, y0, y1 = 0.15, 0.85, 0.19, 0.81
    frame = sub(rect(x0, y0, x1, y1), rect(x0 + 0.03, y0 + 0.035, x1 - 0.03, y1 - 0.035))
    frame = union(frame, rect(x0 + 0.02, 0.493, x1 - 0.02, 0.513))
    frame = union(frame, rect(x0 + 0.06, y1 - 0.01, x0 + 0.09, y1 + 0.07), rect(x1 - 0.09, y1 - 0.01, x1 - 0.06, y1 + 0.07))
    rows = (0.29, 0.40, 0.61, 0.72)
    wires = rects_([(x0 + 0.03, y - 0.004, x1 - 0.03, y + 0.004) for y in rows])
    cv.over('#0a0604', wires)
    cv.shape(frame, '#100c0c', bevel=0.01, gloss=0.3, shadow=0.4, outline=0.6)
    cv.add('#ff9a40', (frame - shift(frame, 0.005, 0.005)).clip(0, 1) * 0.6)
    rg = cv.rng
    beads = []
    habs = []
    for ri, y in enumerate(rows):
        nl = (2, 4, 1, 3)[ri]
        for k in range(7):
            x = (x0 + 0.08 + k * 0.05) if k < nl else (x1 - 0.08 - (6 - k) * 0.05)
            if (ri + k) % 4 == 1:
                habs.append((x, y))
            else:
                beads.append((x, y))
    for (x, y) in beads:
        cv.glow(ell(x, y, 0.022), '#ffc040', 0.02, 0.6)
        cv.shape(ell(x, y, 0.022, 0.026), sph('#f0b030', x, y, 0.025, (-0.5, -0.7), 0.35, 0.8), bevel=0, shadow=0.3, outline=0.6, grad=0)
    for (x, y) in habs:
        cyl_hab(cv, x, y, 0.06, 0.03, 90, col='#f4d080', win='#fff4c0', petals=False, nwin=1, amb=0.4, sh=0.3)
        cv.glow(ell(x, y, 0.03), '#ffe0a0', 0.02, 0.4)
    return fin(cv, 'steel')


def rects_(rs, soft=0.6):
    im, d = _P._new()
    for (x0, y0, x1, y1) in rs:
        d.rectangle([_P._px(x0), y0 * U, _P._px(x1), y1 * U], fill=255)
    return _P._arr(im, soft)


# ============================================================== DISTRICTS: CULTURE
@reg
def hz_sunward_promenade():
    cv = Canvas(5321)
    vx, vy = 0.70, 0.42
    cv.fill(vgrad('#3a2414', '#1a0e08'))
    wt = lambda x: vy + (0.0 - vy) * (vx - x) / vx
    wb = lambda x: vy + (0.78 - vy) * (vx - x) / vx
    winm = poly([(XMIN - 0.1, wt(XMIN - 0.1)), (vx, vy), (XMIN - 0.1, wb(XMIN - 0.1))])
    cv.over(vgrad('#05040c', '#6a3010', 0.0, 0.75), winm)
    K.stars(cv, 30, region=lambda x, y: y < 0.4)
    cv.glow(ell(0.20, 0.60, 0.07), '#ffa030', 0.10, 1.0)
    cv.over('#fff4c8', ell(0.20, 0.60, 0.055, soft=2.0) * winm)
    flm = poly([(XMIN - 0.1, wb(XMIN - 0.1)), (vx, vy), (XMAX + 0.1, 0.62), (XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)])
    cv.over(vgrad('#6a4424', '#2a1a10', vy, 1.0), flm)
    mulls = []
    shafts = []
    xs = [vx - (vx + 0.1) * (1 - 0.72 ** k) for k in range(0, 12)]
    for i, x in enumerate(xs[1:]):
        mulls.append(((x, wt(x)), (x, wb(x))))
    for i in range(len(xs) - 2):
        xa, xb = xs[i + 1], xs[i + 2]
        ga, gb = xa - (xa - xb) * 0.15, xb + (xa - xb) * 0.15
        dl = (vx - ga) * 1.6
        shafts.append([(gb, wb(gb)), (ga, wb(ga)), (ga + dl * 1.1, wb(ga) + dl * 0.30), (gb + dl * 1.25, wb(gb) + dl * 0.36)])
    shm = polys(shafts, 1.0) * flm
    cv.add('#ffc860', blur(shm, 0.004) * 0.75)
    for i in range(len(xs) - 2):
        xa = xs[i + 1]
    mw = []
    for i, x in enumerate(xs[1:]):
        w = 0.012 * (vx - x) / vx + 0.002
        mw.append([(x - w, wt(x)), (x + w, wt(x)), (x + w, wb(x)), (x - w, wb(x))])
    cv.over('#2a1a0e', polys(mw, 0.8))
    cv.over('#4a3018', lines([((XMIN - 0.1, wb(XMIN - 0.1)), (vx, vy))], 0.012))
    trees = [(0.96, 0.98, 0.42), (0.86, 0.74, 0.26), (0.80, 0.60, 0.16), (0.76, 0.52, 0.10)]
    lamps = [(0.90, 0.84, 0.30), (0.82, 0.66, 0.19), (0.78, 0.56, 0.12)]
    for (x, y, s) in lamps:
        thin(cv, rect(x - s * 0.03, y - s, x + s * 0.03, y), '#2a1a10', sh=0.1)
        cv.glow(ell(x, y - s, s * 0.08), '#ffc860', 0.03, 0.9)
        cv.add('#fff4d0', ell(x, y - s, s * 0.06, soft=1.0))
    for (x, y, s) in trees:
        K.tree(cv, x, y, s, leaf='#6a7a2a', trunk='#3a2410')
        cv.add('#ffc040', ell(x - s * 0.15, y - s * 0.75, s * 0.25, s * 0.2, soft=6.0) * 0.25)
    for (x, y, s) in ((0.40, 0.86, 0.20), (0.52, 0.70, 0.13), (0.30, 0.66, 0.11)):
        cv.over('#1a0c06', poly([(x - s * 0.08, y), (x + s * 0.08, y), (x + s * 1.6, y + s * 0.35), (x + s * 1.4, y + s * 0.4)]) * 0.5)
        cv.shape(K.figure(x, y, s), '#1e120a', bevel=0.004, gloss=0.2, shadow=0, outline=0.4, ow=0.005)
        cv.add('#ffc860', sub(K.figure(x, y, s), shift(K.figure(x, y, s), 0.006, 0.0)) * 0.8)
    return fin(cv, 'steel')


def flyer(cx, cy, s, ang):
    """Mask parts of a human with strapped-on wings seen from below: (wings, body)."""
    f = T(cx, cy, ang)
    wings = Z()
    for sg in (-1, 1):
        wings = union(wings, lpoly(f, [(0.16 * s, sg * 0.05 * s), (0.10 * s, sg * 0.5 * s), (0.02 * s, sg * 0.86 * s),
                                       (-0.12 * s, sg * 0.80 * s), (-0.10 * s, sg * 0.60 * s), (-0.20 * s, sg * 0.50 * s),
                                       (-0.16 * s, sg * 0.30 * s), (-0.24 * s, sg * 0.18 * s), (-0.06 * s, sg * 0.04 * s)]))
    body = union(lpoly(f, [(0.24 * s, -0.07 * s), (0.24 * s, 0.07 * s), (-0.20 * s, 0.055 * s), (-0.20 * s, -0.055 * s)]),
                 lell(f, 0.33 * s, 0, 0.07 * s, 0.065 * s),
                 lpoly(f, [(-0.18 * s, -0.055 * s), (-0.52 * s, -0.09 * s), (-0.52 * s, -0.04 * s), (-0.18 * s, 0.0)]),
                 lpoly(f, [(-0.18 * s, 0.055 * s), (-0.50 * s, 0.10 * s), (-0.50 * s, 0.05 * s), (-0.18 * s, 0.0)]))
    return wings, body


@reg
def hz_axial_park():
    cv = Canvas(5322)
    g = cyl_cast(cam=(0.0, -0.32), f=0.5, vx=0.5, vy=0.48, L=12.0)
    phi, z = g['phi'], g['z']
    t1 = ptex(cv.rng, g, 36, 24, 2.5, 0.9)
    chk = ((np.floor((phi + 180) / 15.0) + np.floor(z * 2.2)) % 3).astype(np.int32)
    pal = np.array([C('#5ab848'), C('#a8d050'), C('#3a9a48')])
    col = pal[chk] * (0.85 + 0.3 * t1[..., None])
    riv = phiband(phi, -100, -84, 2.0) + phiband(phi, 80, 92, 2.0)
    col = col * (1 - riv[..., None]) + C('#6ab8f0') * riv[..., None]
    col = haze(col, g, '#bfe6ff', 1.8, 0.88)
    col = col * (1 - g['cap'][..., None]) + C('#e8f6ff') * g['cap'][..., None]
    cv.fill(np.clip(col, 0, 1))
    sunline(cv, g, 0.014, '#ffffff', '#fff4c0')
    for (x, y, s, an) in ((0.27, 0.66, 0.30, 70), (0.74, 0.34, 0.24, 100), (0.68, 0.80, 0.18, 55)):
        w, b = flyer(x, y, s, an)
        cv.shape(w, agrad('#ffffff', '#c8d4e0', 40), bevel=0.01, gloss=0.6, shadow=0.35, outline=0.6, ow=0.006)
        fw = lines([(T(x, y, an)(0.1 * s, 0), T(x, y, an)(-0.10 * s, sg * 0.6 * s)) for sg in (-1, 1)], 0.004)
        cv.mul(fw * w, 0.25)
        cv.shape(b, '#c0503a', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.6, ow=0.006)
    return fin(cv, 'steel')


@reg
def hz_festival_of_a_thousand_hulls():
    cv = Canvas(5323)
    K.space(cv, '#1a0a34', neb='#4a1a5a', neb2='#2a1a6a', nstars=60)
    chain = [(0.30, 0.66, 0.12), (0.52, 0.50, 0.08), (0.66, 0.39, 0.056), (0.76, 0.31, 0.04), (0.83, 0.25, 0.03),
             (0.875, 0.205, 0.022), (0.905, 0.17, 0.016), (0.925, 0.145, 0.012)]
    an = -32
    for (x, y, s) in reversed(chain):
        cv.glow(ell(x, y, s * 1.1, s * 0.5), '#ff6a9a', s * 1.0 + 0.01, 0.9)
        m = rot(rrect(x - s, y - s * 0.34, x + s, y + s * 0.34, s * 0.3), an, x, y)
        cv.shape(m, cyl_col('#ffd0a8', x, y, an, s * 0.68, -1, 0.5, 0.6), bevel=s * 0.15, gloss=0.4, shadow=0, outline=0.5, grad=0, ow=0.005)
        bandm = rot(rect(x - s * 0.85, y - s * 0.07, x + s * 0.85, y + s * 0.07), an, x, y) * m
        cv.add('#ffffff', bandm * 0.9)
        st = star(x, y, s * 1.9 + 0.02, n=4, inner=0.12, rot=math.radians(-an))
        cv.glow(st, '#ff9ac0', 0.012, 0.5)
        cv.add('#fff4f8', st * 0.75)
    for (x, y, s, an, c) in ((0.76, 0.76, 0.11, -12, '#f8f0ff'), (0.20, 0.22, 0.08, 20, '#ffd8e8')):
        sail = rot(poly([(x - s, y + s * 0.6), (x + s, y + s * 0.5), (x - s * 0.1, y - s * 0.9)]), an, x, y)
        cv.shape(sail, agrad(c, '#9a7ab8', 45), bevel=0.006, gloss=0.8, shadow=0.2, outline=0.5, ow=0.005)
        thin(cv, lines([((x - s * 0.1, y - s * 0.9), (x + s * 0.4, y + s * 1.2)), ((x - s, y + s * 0.6), (x + s * 0.4, y + s * 1.2)),
                        ((x + s, y + s * 0.5), (x + s * 0.4, y + s * 1.2))], 0.004), '#d8c8e8', sh=0, ol=0.2)
        cv.shape(ell(x + s * 0.4, y + s * 1.2, 0.012), '#e8e0f0', bevel=0.005, shadow=0, outline=0.4, ow=0.004)
    return fin(cv, 'steel')


# ============================================================== CIVIC
@reg
def hz_habitat_assembly_hall():
    cv = Canvas(5324)
    cv.fill(vgrad('#3a4658', '#161c26'))
    dcx, dcy, drx, dry = 0.5, 0.42, 0.46, 0.36
    dome = ell(dcx, dcy, drx, dry) * band(-1, dcy)
    cv.over(vgrad('#5a6a80', '#2a3444', 0.06, dcy), dome)
    ocl = ell(dcx, 0.20, 0.17, 0.10)
    cv.over('#040818', ocl)
    for i in range(14):
        x, y = dcx + (cv.rng.random() - 0.5) * 0.32, 0.20 + (cv.rng.random() - 0.5) * 0.18
        cv.add('#ffffff', ell(x, y, 0.003 + 0.003 * cv.rng.random(), soft=1.0) * ocl)
    ribs = Z()
    for k in range(-3, 4):
        ribs = union(ribs, line([(dcx + k * 0.06, 0.20 + 0.0), (dcx + k * 0.15, dcy)], 0.008))
    cv.over('#c8d4e2', ribs * ocl * 0.7)
    cv.shape(ring(dcx, 0.20, 0.17, 0.10, 0.02), '#a8b4c4', bevel=0.008, gloss=0.5, shadow=0.2, outline=0.5)
    cv.over('#2a3240', lines([((dcx + k * 0.08, 0.30), (dcx + k * 0.21, dcy)) for k in range(-2, 3)], 0.01) * dome * 0.6)
    cv.add('#f0f6ff', blur(poly([(dcx - 0.12, 0.24), (dcx + 0.12, 0.24), (dcx + 0.2, 0.78), (dcx - 0.2, 0.78)]), 0.03) * 0.22)
    tcx, tcy = 0.5, 0.74
    for i, (rx, ry) in enumerate(((0.52, 0.24), (0.43, 0.19), (0.34, 0.145), (0.25, 0.10))):
        m = ell(tcx, tcy - 0.02 * i, rx, ry) * band(-1, 2)
        c = mix('#7a8aa0', '#4a5668', i / 3.0)
        cv.shape(m, c, bevel=0.01, gloss=0.3, shadow=0.35, outline=0.6)
        seats = []
        nseat = int(rx * 40)
        for k in range(nseat):
            a = math.pi + math.pi * (k + 0.5) / nseat
            x, y = tcx + (rx - 0.035) * math.cos(a), tcy - 0.02 * i + (ry - 0.025) * math.sin(a)
            seats.append((x, y, 0.009))
        cv.over('#24303e', dots(seats, 0.8) * 0.9)
    tm = ell(tcx, tcy - 0.02, 0.14, 0.05)
    cv.shape(ell(tcx, tcy + 0.01, 0.15, 0.06), '#2a3240', bevel=0.01, shadow=0.3)
    cv.shape(tm, '#dfe6ee', bevel=0.012, gloss=0.6, shadow=0.2, outline=0.6)
    cv.add('#ffffff', ell(tcx - 0.03, tcy - 0.035, 0.06, 0.015, soft=4.0) * 0.5)
    return fin(cv, 'steel')


@reg
def hz_hull_warden_network():
    cv = Canvas(5325)
    cv.fill(vgrad('#020608', '#06100f'))
    K.stars(cv, 40)
    acx, acy, ar = 0.5, 1.45, 1.02
    hull = sub(ell(acx, acy, ar + 0.05, ar + 0.05), ell(acx, acy, ar - 0.06, ar - 0.06))
    nodes = []
    for a in np.linspace(-118, -62, 7):
        nodes.append((acx + ar * math.cos(math.radians(a)), acy + ar * math.sin(math.radians(a)), a))
    beams = []
    for i, (x, y, a) in enumerate(nodes):
        if i % 2 == 0:
            aa = math.radians(a + (-16 if i < 3 else 16))
            L = 0.32
            beams.append([(x, y), (x + L * math.cos(aa - 0.12), y + L * math.sin(aa - 0.12)), (x + L * math.cos(aa + 0.12), y + L * math.sin(aa + 0.12))])
    bm = polys(beams, 1.2)
    cv.add('#2affd0', blur(bm, 0.008) * 0.22)
    cv.add('#7affe8', lines([(b[0], b[1]) for b in beams] + [(b[0], b[2]) for b in beams], 0.004, soft=1.0) * 0.7)
    n = noise(cv.rng, 12, 2)
    cv.shape(hull, np.clip(C('#1e2a2c') * (0.7 + 0.6 * n[..., None]), 0, 1), bevel=0.03, gloss=0.3, shadow=0.3, outline=0.6)
    seams = Z()
    for a in np.linspace(-130, -50, 13):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        seams = union(seams, line([(acx + (ar - 0.06) * ca, acy + (ar - 0.06) * sa), (acx + (ar + 0.05) * ca, acy + (ar + 0.05) * sa)], 0.004))
    cv.mul(seams * hull, 0.5)
    nm = dots([(x, y, 0.016) for (x, y, a) in nodes], 0.8)
    cv.glow(nm, '#2affd0', 0.03, 1.0)
    cv.add('#d8fff4', nm)
    cv.glow(ell(0.36, 0.78, 0.16, 0.2), '#1a8a7a', 0.08, 0.7)
    cv.glow(ell(0.64, 0.84, 0.17, 0.05), '#2affd0', 0.06, 0.8)
    cv.over('#0c1c1c', rect(0.58, 0.86, 0.70, 1.02))
    cv.shape(ell(0.64, 0.84, 0.17, 0.055), '#0e2a28', bevel=0.012, gloss=0.4, shadow=0.3, outline=0.6)
    cv.add('#5affe0', ring(0.64, 0.84, 0.125, 0.036, 0.01) * 0.9)
    cv.add('#d8fff4', ell(0.64, 0.83, 0.05, 0.014, soft=3.0) * 0.9)
    cv.add('#7affe8', blur(poly([(0.60, 0.83), (0.68, 0.83), (0.72, 0.62), (0.56, 0.62)]), 0.015) * 0.25)
    wm = X.figure(0.34, 1.0, 0.46, arm='out', robe=True)
    cv.shape(wm, '#030606', bevel=0.004, gloss=0.1, shadow=0, outline=0.3)
    cv.add('#5affe0', sub(wm, shift(wm, 0.012, 0.0)) * 0.9)
    return fin(cv, 'steel')


@reg
def hz_habitat_league_chamber():
    cv = Canvas(5326)
    K.space(cv, '#04061a', neb='#141a44', nstars=55)
    habs = [(0.20, 0.30, 0.035, 'wheel'), (0.36, 0.17, 0.028, 'sphere'), (0.55, 0.13, 0.03, 'cyl'), (0.74, 0.20, 0.035, 'wheel'),
            (0.85, 0.40, 0.028, 'sphere'), (0.14, 0.52, 0.026, 'cyl'), (0.30, 0.42, 0.022, 'sphere'), (0.66, 0.36, 0.024, 'cyl'),
            (0.48, 0.30, 0.02, 'sphere'), (0.86, 0.60, 0.022, 'cyl'), (0.42, 0.44, 0.018, 'wheel'), (0.60, 0.52, 0.018, 'sphere')]
    for (x, y, s, k) in habs:
        mini_hab(cv, x, y, s, k, col='#e2e6ec', ang=-20)
    dome = ell(0.5, 0.86, 0.47, 0.78) * band(-1, 0.86)
    cv.add('#7ad8ff', dome * vgrad('#000000', '#2a4a5a', 0.08, 0.86)[..., 0] * 0.6)
    ribs = Z()
    for k in (0.33, 0.66):
        ribs = union(ribs, arc(0.5, 0.86, 0.47 * k, 0.78, 180, 360, 0.006))
    ribs = union(ribs, arc(0.5, 0.86, 0.47, 0.78 * 0.5, 180, 360, 0.006))
    cv.add('#c8f0ff', ribs * 0.35)
    cv.shape(arc(0.5, 0.86, 0.47, 0.78, 180, 360, 0.016), '#c8d8e4', bevel=0.006, gloss=0.6, shadow=0.2, outline=0.5)
    cv.add('#ffffff', arc(0.5, 0.86, 0.43, 0.72, 200, 240, 0.02, soft=3.0) * 0.35)
    cv.shape(band(0.84, 1.1), vgrad('#4a5262', '#1a1e28', 0.84, 1.0), bevel=0.0, shadow=0, outline=0.5)
    tcx, tcy, trx, try_ = 0.5, 0.80, 0.27, 0.075
    pen = ['#d8302a', '#2a6ad8', '#2ab858', '#f0c020', '#9a3ad8', '#f07a20']
    pos = []
    for i in range(6):
        a = math.radians(200 + i * 28)
        pos.append((tcx + (trx + 0.06) * math.cos(a) * 1.05, tcy + (try_ + 0.03) * math.sin(a) + 0.0))
    seats = [(tcx + (trx + 0.02) * math.cos(a), tcy + (try_ + 0.012) * math.sin(a), 0.016) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    cv.shape(dots(seats, 0.8), '#3a3440', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5, ow=0.005)
    cv.shape(ell(tcx, tcy + 0.012, trx, try_), '#2a2a30', bevel=0.01, shadow=0.3)
    cv.shape(ell(tcx, tcy, trx, try_), agrad('#f0e8d8', '#a89878', 60), bevel=0.012, gloss=0.6, shadow=0.0, outline=0.6)
    cv.add('#ffffff', ell(tcx - 0.06, tcy - 0.02, 0.1, 0.02, soft=4.0) * 0.4)
    for (x, y), c in zip(pos, pen):
        y = min(y, 0.80)
        thin(cv, rect(x - 0.005, y - 0.20, x + 0.005, y), '#d8d4c8', sh=0.2)
        cv.shape(poly([(x + 0.004, y - 0.20), (x + 0.075, y - 0.17), (x + 0.004, y - 0.135)]), c, bevel=0.006, gloss=0.4, shadow=0.3, outline=0.5, ow=0.005)
    return fin(cv, 'steel')


# ============================================================== CITIZENS
@reg
def hz_open_workshops():
    cv = Canvas(5327)
    cv.fill(vgrad('#4a3020', '#24160c'))
    sx0, sy0, sx1, sy1 = 0.50, 0.10, 0.94, 0.56
    g = cyl_cast(cam=(0.0, -0.72), f=0.42, vx=0.72, vy=0.30, L=4.0)
    t1 = ptex(cv.rng, g, 40, 30, 3.0, 0.8)
    wins = union(phiband(g['phi'], -30, 20), phiband(g['phi'], 160, 210))
    col = full3('#7ab060') * (0.8 + 0.4 * t1[..., None])
    blocks = ((np.floor((g['phi'] + 180) / 9.0) + np.floor(g['z'] * 3)) % 2).astype(np.float32) * phiband(g['phi'], -120, -60, 3.0)
    col = col * (1 - blocks[..., None]) + C('#e8dcc8') * blocks[..., None]
    col = col * (1 - wins[..., None]) + C('#8ac8ff') * wins[..., None]
    col = haze(col, g, '#cfe4f4', 1.5, 0.85)
    op = rect(sx0, sy0, sx1, sy1)
    cv.over(np.clip(col, 0, 1), op)
    cv.shape(sub(rect(sx0 - 0.02, sy0 - 0.03, sx1 + 0.02, sy1 + 0.01), op), '#5a5048', bevel=0.01, gloss=0.3, shadow=0.3, outline=0.6)
    sh_ = rects_([(sx0 - 0.02, sy0 - 0.07 + k * 0.014, sx1 + 0.02, sy0 - 0.07 + k * 0.014 + 0.01) for k in range(3)])
    cv.shape(sh_, '#8a8278', bevel=0.004, gloss=0.4, shadow=0.2, outline=0.5, ow=0.005)
    pb = rect(0.08, 0.14, 0.44, 0.52)
    cv.shape(pb, '#9a6a3a', bevel=0.01, gloss=0.2, shadow=0.35, outline=0.6)
    holes = dots([(0.10 + i * 0.04, 0.16 + j * 0.04, 0.005) for i in range(9) for j in range(9)], 0.8)
    cv.mul(holes * pb, 0.4)
    tools = Z()
    tools = union(tools, line([(0.14, 0.20), (0.14, 0.42)], 0.02), ring(0.14, 0.20, 0.025, 0.025, 0.014))
    tools = union(tools, rect(0.22, 0.20, 0.30, 0.235), line([(0.26, 0.22), (0.26, 0.44)], 0.018))
    tools = union(tools, poly([(0.34, 0.20), (0.40, 0.20), (0.40, 0.40), (0.34, 0.46)]))
    cv.shape(tools, agrad('#f4f8ff', '#7a8698', 50), bevel=0.008, gloss=0.9, shadow=0.35, outline=0.6)
    cv.shape(rect(0.0, 0.66, 1.0, 0.72), '#b07a40', bevel=0.012, gloss=0.4, shadow=0.4, outline=0.6)
    cv.shape(rect(0.0, 0.72, 1.0, 1.0), '#5a3a20', bevel=0.01, gloss=0.2, shadow=0, outline=0.5)
    pm = X.figure(0.30, 0.82, 0.40, arm='out', robe=False)
    cv.shape(pm * band(-1, 0.67), '#3a6a9a', bevel=0.012, gloss=0.3, shadow=0.35, outline=0.6)
    cv.shape(ell(0.30, 0.82 - 0.40 * 0.90, 0.40 * 0.085, 0.40 * 0.095), '#e0b088', bevel=0.01, gloss=0.3, shadow=0, outline=0.6)
    for (x, y, s, c) in ((0.62, 0.66, 0.11, '#e0a030'), (0.84, 0.66, 0.09, '#c8d0d8')):
        cv.shape(rrect(x - s * 0.5, y - s * 0.9, x + s * 0.5, y - s * 0.1, s * 0.15), c, bevel=0.012, gloss=0.6, shadow=0.35, outline=0.6)
        cv.shape(rrect(x - s * 0.36, y - s * 1.35, x + s * 0.36, y - s * 0.92, s * 0.15), lighten(c, 0.2), bevel=0.01, gloss=0.6, shadow=0.3, outline=0.6)
        cv.glow(ell(x, y - s * 1.13, s * 0.12), '#7affe0', 0.012, 0.9)
        cv.add('#d8fff8', union(ell(x - s * 0.14, y - s * 1.13, s * 0.06), ell(x + s * 0.14, y - s * 1.13, s * 0.06)))
        thin(cv, line([(x - s * 0.5, y - s * 0.6), (x - s * 0.85, y - s * 0.35)], s * 0.12), '#7a8088', sh=0.2)
        cv.shape(rect(x - s * 0.4, y - s * 0.1, x + s * 0.4, y), '#3a3a40', bevel=0.004, shadow=0, outline=0.5)
    glint(cv, 0.45, 0.62, 0.04, '#ffe8a0')
    return fin(cv, 'steel')


def lyre(cx, cy, s):
    m = union(arc(cx - s * 0.3, cy, s * 0.25, s * 0.5, 160, 360, s * 0.14), arc(cx + s * 0.3, cy, s * 0.25, s * 0.5, 180, 380, s * 0.14))
    m = union(m, rect(cx - s * 0.55, cy + s * 0.32, cx + s * 0.55, cy + s * 0.46), rect(cx - s * 0.5, cy - s * 0.42, cx + s * 0.5, cy - s * 0.32))
    for k in (-0.2, 0.0, 0.2):
        m = union(m, rect(cx + k * s - s * 0.025, cy - s * 0.35, cx + k * s + s * 0.025, cy + s * 0.35))
    return m


@reg
def hz_vocation_exchange():
    cv = Canvas(5328)
    cv.fill(vgrad('#2a2630', '#141218'))
    cv.shape(band(0.86, 1.1), vgrad('#4a4450', '#24202a', 0.86, 1.0), bevel=0, shadow=0, outline=0.5)
    cols = [('#5ae0ff', 'flask'), ('#ff8a3a', 'gear'), ('#ffd040', 'coin'), ('#c87aff', 'lyre')]
    for i, (c, kind) in enumerate(cols):
        x = 0.185 + i * 0.21
        door = union(rect(x - 0.075, 0.40, x + 0.075, 0.86), ell(x, 0.40, 0.075, 0.075) * band(-1, 0.40))
        cv.shape(sub(union(rect(x - 0.095, 0.30, x + 0.095, 0.87), ell(x, 0.38, 0.095, 0.10)), door), '#5a5462', bevel=0.012, gloss=0.3, shadow=0.3, outline=0.6)
        cv.glow(door, c, 0.04, 0.6)
        cv.over(vgrad(lighten(c, 0.55), darken(c, 0.25), 0.32, 0.86), door)
        cv.add('#ffffff', ell(x, 0.75, 0.05, 0.10, soft=8.0) * door * 0.4)
        cv.add(c, poly([(x - 0.07, 0.86), (x + 0.07, 0.86), (x + 0.11, 1.0), (x - 0.11, 1.0)]) * 0.35)
        ey = 0.18
        if kind == 'flask':
            em = union(rect(x - 0.012, ey - 0.06, x + 0.012, ey - 0.02), poly([(x - 0.012, ey - 0.025), (x + 0.012, ey - 0.025), (x + 0.05, ey + 0.05), (x - 0.05, ey + 0.05)]))
        elif kind == 'gear':
            em = K.gear(x, ey, 0.055, teeth=8, hole=0.35)
        elif kind == 'coin':
            em = sub(ell(x, ey, 0.05), ring(x, ey, 0.032, 0.032, 0.008))
        else:
            em = lyre(x, ey, 0.10)
        cv.glow(em, c, 0.02, 0.6)
        cv.shape(em, lighten(c, 0.35), bevel=0.008, gloss=0.6, shadow=0.3, outline=0.6, ow=0.006)
    figs = Z()
    for (x, s) in ((0.30, 0.20), (0.52, 0.24), (0.78, 0.19)):
        figs = union(figs, K.figure(x, 0.99, s))
    cv.shape(figs, '#0e0c12', bevel=0.004, gloss=0.1, shadow=0, outline=0.3)
    return fin(cv, 'steel')


@reg
def hz_posthuman_guilds():
    cv = Canvas(5329)
    cv.fill(rgrad(0.5, 0.35, 0.8, '#3a2a24', '#0e0a0a'))
    thin(cv, rect(0.05, 0.075, 0.95, 0.095), '#b08a40', sh=0.3)
    bans = [(0.20, '#a8202a', 'gear'), (0.50, '#1e7a3a', 'leaf'), (0.80, '#3a2a9a', 'flame')]
    for (x, c, kind) in bans:
        bm = poly([(x - 0.12, 0.09), (x + 0.12, 0.09), (x + 0.12, 0.52), (x, 0.47), (x - 0.12, 0.52)])
        n = (np.sin((XN - x) * 60) * 0.5 + 0.5)
        cv.shape(bm, np.clip(C(c) * (0.85 + 0.25 * n[..., None]), 0, 1), bevel=0.02, gloss=0.3, shadow=0.45, outline=0.6)
        cv.add('#f0c860', sub(bm, shrink(bm)) * 0.7)
        ey = 0.27
        if kind == 'gear':
            em = K.gear(x, ey, 0.075, teeth=8, hole=0.35)
        elif kind == 'leaf':
            em = X.leaf(x, ey + 0.01, 0.20, ang=-35)
        else:
            em = poly([(x - 0.05, ey + 0.08), (x - 0.06, ey + 0.0), (x - 0.02, ey - 0.04), (x - 0.01, ey - 0.09), (x + 0.03, ey - 0.03),
                       (x + 0.035, ey - 0.06), (x + 0.065, ey + 0.01), (x + 0.05, ey + 0.08)], soft=1.5)
        cv.shape(em, '#f4d070', bevel=0.01, gloss=0.6, shadow=0.3, outline=0.5, ow=0.006)
    cv.shape(band(0.92, 1.1), '#2a1e1a', bevel=0, shadow=0, outline=0.5)
    hm = X.figure(0.24, 0.95, 0.38, robe=True)
    cv.shape(hm, '#8a5a3a', bevel=0.014, gloss=0.3, shadow=0.35, outline=0.6)
    cv.shape(ell(0.24, 0.95 - 0.38 * 0.9, 0.38 * 0.085, 0.38 * 0.095), '#e0b088', bevel=0.012, gloss=0.3, shadow=0, outline=0.6)
    rx, rb = 0.50, 0.95
    rob = union(rrect(rx - 0.065, rb - 0.29, rx + 0.065, rb - 0.13, 0.02), rect(rx - 0.05, rb - 0.14, rx - 0.018, rb), rect(rx + 0.018, rb - 0.14, rx + 0.05, rb),
                line([(rx - 0.07, rb - 0.27), (rx - 0.09, rb - 0.15)], 0.024), line([(rx + 0.07, rb - 0.27), (rx + 0.09, rb - 0.15)], 0.024))
    cv.shape(rob, agrad('#e8eef4', '#6a7684', 50), bevel=0.012, gloss=0.7, shadow=0.35, outline=0.6)
    hd = rrect(rx - 0.045, rb - 0.37, rx + 0.045, rb - 0.30, 0.015)
    cv.shape(hd, agrad('#f4f8fc', '#8a96a4', 50), bevel=0.01, gloss=0.7, shadow=0.3, outline=0.6)
    cv.add('#7ae8ff', rect(rx - 0.032, rb - 0.345, rx + 0.032, rb - 0.33) * 1.0)
    gm = X.figure(0.77, 0.95, 0.38, arm='up', robe=True)
    cv.glow(gm, '#7ac8ff', 0.04, 0.8)
    cv.add('#c8e8ff', gm * 0.55)
    cv.add('#ffffff', sub(gm, shrink(gm)) * 0.6)
    return fin(cv, 'steel')


def shrink(m, d=0.006):
    return np.clip(ndi.minimum_filter(m, size=max(2, int(d * U))), 0, 1)
