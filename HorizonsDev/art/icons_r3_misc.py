"""Horizons round 3 "Orbitals", batches OP (power beaming + trade goods), OU (5 ships), OT (tile improvements).

Finishes: resources = K.interior + K.token + emblem, fin(cv, 'steel', vig=0.15); buildings in orbit / on Earth / Luna
'steel', on Mars / Titan 'copper'; tile improvements 'violet'; ships 'jade'.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from paint import *
import kit as K
import kit_extra as X

ICONS = {}
GB = '#ffd860'          # power beam gold
HW = '#e8edf2'          # white hull
WARM = '#ffd98a'


def reg(f):
    ICONS[f.__name__] = f
    return f


# ============================================================== generic helpers
def med(seed, bg, hot, disc, rim):
    cv = Canvas(seed)
    K.interior(cv, bg, hot)
    d = K.token(cv, disc, rim)
    return cv, d


def clipped(cv, mask, fn):
    """Run fn() (which draws on cv) but keep its effect only inside mask."""
    old = cv.img.copy()
    fn()
    m = np.clip(mask, 0, 1)[..., None]
    cv.img = old * (1 - m) + cv.img * m


def glint(cv, x, y, r=0.03, col='#ffffff', a=0.9):
    m = union(line([(x - r, y), (x + r, y)], r * 0.14, soft=1.0), line([(x, y - r), (x, y + r)], r * 0.14, soft=1.0))
    cv.glow(ell(x, y, r * 0.3), col, r * 0.6, 0.8)
    cv.add(col, m * a)


def P(cx, cy, ang, u, v):
    """Point (u along the axis, v across it) of a frame rotated ang degrees counter-clockwise about (cx, cy)."""
    a = math.radians(ang)
    return (cx + u * math.cos(a) + v * math.sin(a), cy - u * math.sin(a) + v * math.cos(a))


def gbeam(cv, x0, y0, x1, y1, w0, w1, col=GB, a=0.75, glow=0.04, core=0.8):
    """Tapered light beam from (x0, y0) (width w0) to (x1, y1) (width w1)."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    m = poly([(x0 + nx * w0 / 2, y0 + ny * w0 / 2), (x1 + nx * w1 / 2, y1 + ny * w1 / 2),
              (x1 - nx * w1 / 2, y1 - ny * w1 / 2), (x0 - nx * w0 / 2, y0 - ny * w0 / 2)], soft=1.5)
    cv.glow(m, col, glow, 0.8)
    cv.add(col, m * a)
    if core:
        cv.add(lighten(col, 0.7), line([(x0, y0), (x1, y1)], min(w0, w1) * 0.35 + 0.004, soft=1.5) * core)
    return m


def box(cv, x0, y0, w, h, d, col, gloss=0.5, shadow=0.3):
    """Box seen from the front-right: front, top and right side. Returns (all, front)."""
    front = rect(x0, y0, x0 + w, y0 + h)
    top = poly([(x0, y0), (x0 + d, y0 - d * 0.6), (x0 + w + d, y0 - d * 0.6), (x0 + w, y0)])
    side = poly([(x0 + w, y0), (x0 + w + d, y0 - d * 0.6), (x0 + w + d, y0 + h - d * 0.6), (x0 + w, y0 + h)])
    allm = union(front, top, side)
    cv.shape(allm, col, bevel=0.004, shadow=shadow, outline=0.5, gloss=0)
    cv.shape(front, col, bevel=0.012, shadow=0, outline=0.2, ow=0.005, gloss=gloss)
    cv.shape(top, lighten(col, 0.22), bevel=0.008, shadow=0, outline=0.2, ow=0.005, gloss=gloss)
    cv.shape(side, darken(col, 0.32), bevel=0.008, shadow=0, outline=0.2, ow=0.005, gloss=gloss * 0.4)
    return allm, front


def wheat_sign(cx, cy, s):
    """Mask of a simple wheat-ear pictogram (stem + three grain pairs + tip)."""
    m = line([(cx, cy + s * 0.5), (cx, cy - s * 0.2)], s * 0.12)
    for k in range(3):
        y = cy + s * (0.15 - k * 0.2)
        for sx in (-1, 1):
            m = union(m, rot(ell(cx + sx * s * 0.13, y, s * 0.09, s * 0.16), -sx * 30, cx + sx * s * 0.13, y))
    return union(m, ell(cx, cy - s * 0.45, s * 0.08, s * 0.15))


def lander(cv, cx, base, s, col=HW, foil='#d8a030', legs='#8a929e'):
    """Squat landing craft: legs, trapezoid body, rounded top."""
    for sx in (-1, 1):
        cv.shape(line([(cx + sx * s * 0.28, base - s * 0.30), (cx + sx * s * 0.52, base)], s * 0.05), legs, bevel=0.004, shadow=0.2)
        cv.shape(rect(cx + sx * s * 0.52 - s * 0.08, base - s * 0.02, cx + sx * s * 0.52 + s * 0.08, base + s * 0.02), legs, bevel=0.004, shadow=0)
    body = union(poly([(cx - s * 0.36, base - s * 0.16), (cx - s * 0.26, base - s * 0.78), (cx + s * 0.26, base - s * 0.78),
                       (cx + s * 0.36, base - s * 0.16)]), ell(cx, base - s * 0.78, s * 0.26, s * 0.12))
    cv.shape(body, hgrad(lighten(col, 0.2), darken(col, 0.3), cx - s * 0.36, cx + s * 0.36), bevel=s * 0.08, gloss=0.5, grad=0)
    cv.shape(rect(cx - s * 0.36, base - s * 0.24, cx + s * 0.36, base - s * 0.14), foil, bevel=0.008, gloss=0.6, shadow=0)
    return body


def mesh_field(cv, hz, y_near, xc=0.5, half=1.0, z1=6.0, nx=14, nz=12, col='#d8dee6', ph=0.035, post='#3a3e46',
               w=0.006, fill=0.2, shadow=0.25, under=None):
    """Rectenna field: a wire mesh on low posts over flat ground, in perspective (vanishing point (xc, hz))."""
    cam = y_near - hz

    def Pp(Xw, Zw, h=0.0):
        return (xc + Xw / Zw, hz + (cam - h) / Zw)
    Xs = np.linspace(-half, half, nx + 1)
    Zs = np.linspace(1.0, z1, nz + 1)
    foot = poly([Pp(-half, 1), Pp(half, 1), Pp(half, z1), Pp(-half, z1)])
    raised = poly([Pp(-half, 1, ph), Pp(half, 1, ph), Pp(half, z1, ph), Pp(-half, z1, ph)])
    cv.mul(foot, shadow)
    if under:
        under()
    posts = Z()
    for Xw in Xs[::2]:
        for Zw in Zs[::2]:
            posts = union(posts, line([Pp(Xw, Zw), Pp(Xw, Zw, ph)], max(0.003, 0.012 / Zw), soft=0.8))
    cv.shape(posts, post, bevel=0, shadow=0, outline=0.3, ow=0.004)
    cv.over(col, raised * fill)
    mesh = Z()
    for Xw in Xs:
        mesh = union(mesh, line([Pp(Xw, 1, ph), Pp(Xw, z1, ph)], w, soft=0.8))
    for Zw in Zs:
        mesh = union(mesh, line([Pp(-half, Zw, ph), Pp(half, Zw, ph)], max(0.003, w * 1.5 / Zw), soft=0.8))
    cv.shape(mesh, col, bevel=0, shadow=0.15, outline=0.25, ow=0.004, gloss=0)
    return raised


def cow(cv, cx, base, s, d=1):
    legs = Z()
    for dx in (-0.32, -0.18, 0.2, 0.32):
        legs = union(legs, rect(cx + dx * s - s * 0.04, base - s * 0.3, cx + dx * s + s * 0.04, base))
    cv.shape(legs, '#2a2622', bevel=0, shadow=0.15, outline=0.3, ow=0.004)
    body = union(ell(cx, base - s * 0.42, s * 0.42, s * 0.2), ell(cx + d * s * 0.48, base - s * 0.5, s * 0.13, s * 0.1))
    cv.shape(body, '#f2efe8', bevel=0.008, gloss=0.3, shadow=0.2)
    cv.over('#1e1c1c', union(ell(cx - s * 0.12, base - s * 0.46, s * 0.14, s * 0.1), ell(cx + s * 0.2, base - s * 0.36, s * 0.1, s * 0.07)) * body)


def dome_small(cv, cx, base, rx, ry, col='#8a8c90', win='#ffb050', glowa=0.8, nwin=3):
    m = ell(cx, base, rx, ry) * band(-1, base + 0.002)
    cv.shape(m, col, bevel=min(rx, ry) * 0.4, depth=1.4, gloss=0.4)
    for i in range(nwin):
        x = cx - rx * 0.5 + i * rx * 0.5
        wm = ell(x, base - ry * 0.35, rx * 0.11, ry * 0.12)
        cv.glow(wm, win, 0.03, glowa)
        cv.over(lighten(win, 0.4), wm)
    return m


# ---------------------------------------------------------------- small habitats (OT growth line, tether commons)
def cyl_hab(cv, cx, cy, L, W, ang=0, col=HW, win=WARM, farm=False, dome=False, collar=False, shade=0.5):
    body = rot(rrect(cx - L / 2, cy - W / 2, cx + L / 2, cy + W / 2, W * 0.3), ang, cx, cy)
    cv.shape(body, col, bevel=W * 0.35, depth=1.4, gloss=0.5)
    low = rot(rect(cx - L, cy + W * 0.06, cx + L, cy + W), ang, cx, cy)
    cv.mul(blur(low, 0.006) * body, shade)
    if farm:
        sm = Z()
        for k in (-0.30, 0.04):
            sm = union(sm, rect(cx - L * 0.42, cy + W * k, cx + L * 0.42, cy + W * (k + 0.17)))
        sm = rot(sm, ang, cx, cy) * body
        cv.glow(sm, '#5aff5a', W * 0.25, 0.7)
        cv.over('#9cf27a', sm * 0.95)
    else:
        bm = rot(rect(cx - L * 0.38, cy - W * 0.16, cx + L * 0.38, cy - W * 0.02), ang, cx, cy) * body
        cv.glow(bm, win, W * 0.2, 0.6)
        cv.over(lighten(win, 0.3), bm * 0.95)
    seams = Z()
    for k in (-0.22, 0.22):
        seams = union(seams, rect(cx + L * k - 0.003, cy - W / 2, cx + L * k + 0.003, cy + W / 2))
    cv.mul(rot(seams, ang, cx, cy) * body, 0.3)
    if dome:
        ex, ey = P(cx, cy, ang, -L / 2, 0)
        dm = rot(ell(ex, ey, W * 0.34, W * 0.42) * rect(ex - 1, ey - 1, ex, ey + 1), ang, ex, ey)
        cv.glow(dm, '#5aff6a', W * 0.4, 0.9)
        cv.shape(dm, rgrad(ex - W * 0.1, ey - W * 0.1, W * 0.5, '#d8ffc8', '#3faa3a'), bevel=W * 0.12, gloss=0.8, grad=0)
    if collar:
        ex, ey = P(cx, cy, ang, L / 2 + W * 0.06, 0)
        cm = rot(rrect(ex - W * 0.08, ey - W * 0.3, ex + W * 0.08, ey + W * 0.3, W * 0.05), ang, ex, ey)
        cv.shape(cm, '#e0a030', bevel=0.006, gloss=0.5)
    return body


def sphere_hab(cv, cx, cy, r, col=HW, win=WARM, green=False):
    m = ell(cx, cy, r)
    cv.shape(m, rgrad(cx - r * 0.45, cy - r * 0.45, r * 1.9, lighten(col, 0.25), darken(col, 0.8)), bevel=r * 0.2, gloss=0.4, grad=0)
    bm = m * band(cy - r * 0.10, cy + r * 0.06) * (XN < cx + r * 0.5)
    c = '#8cf27a' if green else win
    cv.glow(bm, c, r * 0.3, 0.6)
    cv.over(lighten(c, 0.3), bm * 0.9)
    return m


def mirror(cv, cx, cy, L, W, ang, boom=None, col='#e8f2ff'):
    if boom:
        cv.shape(line([boom, (cx, cy)], 0.005), '#9aa4b0', bevel=0, shadow=0, outline=0.3, ow=0.004)
    m = rot(rect(cx - L / 2, cy - W / 2, cx + L / 2, cy + W / 2), ang, cx, cy)
    cv.shape(m, agrad('#ffffff', '#7a90b0', 40), bevel=0.006, gloss=0.9, shadow=0.2, outline=0.45, grad=0)
    return m


def dots(cv, pts, col=WARM, r=0.006, n=None, a=0.9):
    """Ferry lights: small dots along a polyline."""
    out = Z()
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        k = n or max(2, int(math.hypot(x1 - x0, y1 - y0) / 0.04))
        for i in range(k):
            t = (i + 0.5) / k
            out = union(out, ell(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, soft=1.0))
    cv.glow(out, col, r * 2, 0.6)
    cv.add(col, out * a)


# ============================================================== OP resources
@reg
def hz_beamed_power():
    cv, disc = med(7301, '#05070e', '#1c2848', '#0a1430', 'gold')
    inside = ell(0.5, 0.5, 0.385, soft=1.5)
    cv.over(vgrad('#010206', '#163c86', 0.14, 0.88), inside * 0.92)
    K.stars(cv, 30, region=lambda x, y: (x - 0.5) ** 2 + (y - 0.5) ** 2 < 0.35 ** 2 and y < 0.6)
    # receiver: shallow round dish of grid on a stub
    rx, ry, ux, uy = 0.15, 0.06, 0.63, 0.66
    cv.shape(rect(ux - 0.025, uy, ux + 0.025, 0.80), '#6a7280', bevel=0.008, shadow=0.2)
    cv.shape(rect(ux - 0.08, 0.78, ux + 0.08, 0.81), '#4a525e', bevel=0.006, shadow=0.1)
    bowl = ell(ux, uy, rx, ry * 1.9) * band(uy, 2)
    cv.shape(union(bowl, ell(ux, uy, rx, ry)), '#8a94a4', bevel=0.02, gloss=0.4)
    face = ell(ux, uy, rx * 0.94, ry * 0.86)
    cv.shape(face, '#c8d4e2', bevel=0.006, depth=-1, shadow=0, outline=0.3, gloss=0.3)
    g = Z()
    for k in range(-3, 4):
        g = union(g, line([(ux + k * 0.038, uy - 0.07), (ux + k * 0.038, uy + 0.07)], 0.005))
    for k in (0.45, 0.8):
        g = union(g, ring(ux, uy, rx * k, ry * k, 0.005))
    cv.mul(g * face, 0.45)
    # beam with three microwave squiggles
    x0, y0, x1, y1 = 0.37, 0.37, 0.62, 0.65
    gbeam(cv, x0, y0, x1, y1, 0.07, 0.11, a=0.85, glow=0.05, core=0)
    L = math.hypot(x1 - x0, y1 - y0)
    tx, ty = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -ty, tx
    for off in (-0.026, 0.0, 0.026):
        pts = []
        for i in range(25):
            t = 0.08 + 0.80 * i / 24
            wv = math.sin(t * 34) * 0.009
            pts.append((x0 + tx * L * t + nx * (off + wv), y0 + ty * L * t + ny * (off + wv)))
        cv.over('#fff6d8', line(pts, 0.007, soft=0.8) * 0.9)
    # satellite: square deep-blue panel
    sx, sy = 0.33, 0.33
    pm = rot(rect(sx - 0.10, sy - 0.10, sx + 0.10, sy + 0.10), -20, sx, sy)
    cv.shape(pm, '#1d3ea8', bevel=0.012, gloss=0.7, shadow=0.35)
    gl = Z()
    for k in (-0.05, 0.0, 0.05):
        gl = union(gl, rect(sx + k - 0.003, sy - 0.10, sx + k + 0.003, sy + 0.10), rect(sx - 0.10, sy + k - 0.003, sx + 0.10, sy + k + 0.003))
    cv.over('#7aa0ff', rot(gl, -20, sx, sy) * pm * 0.7)
    cv.shape(ell(0.38, 0.38, 0.03), '#f1cc5a', bevel=0.012, gloss=0.8, shadow=0.2)
    return fin(cv, 'steel', vig=0.15)


def ear(cx, cy, ang, length, s):
    """Mask of one wheat stalk with its ear; (cx, cy) = foot of the ear part, ang = lean from vertical (degrees, + = right)."""
    a = math.radians(ang)
    ux, uy = math.sin(a), -math.cos(a)
    nx, ny = -uy, ux
    m = Z()
    for k in range(6):
        t = k / 5.0 * length
        px, py = cx + ux * t, cy + uy * t
        for sd in (-1, 1):
            gx, gy = px + nx * sd * s * 0.55, py + ny * sd * s * 0.55
            m = union(m, rot(ell(gx, gy, s * 0.42, s * 0.85), -ang + sd * 22, gx, gy))
    tx, ty = cx + ux * (length + s * 0.9), cy + uy * (length + s * 0.9)
    return union(m, rot(ell(tx, ty, s * 0.38, s * 0.8), -ang, tx, ty))


@reg
def hz_orbital_harvest():
    cv, disc = med(7302, '#05080a', '#1e3a2a', '#04070c', 'jade')
    inside = ell(0.5, 0.5, 0.385, soft=1.5)
    cv.over(vgrad('#010204', '#06101c', 0.1, 0.9), inside * 0.95)
    K.stars(cv, 30, region=lambda x, y: (x - 0.5) ** 2 + (y - 0.5) ** 2 < 0.35 ** 2)
    clipped(cv, inside, lambda: K.planet(cv, 0.5, 1.42, 0.70, 'earth', light=(-0.2, -0.95)))
    # small edge-on ring habitat behind
    hm = rot(ring(0.56, 0.24, 0.26, 0.05, 0.024), 6, 0.56, 0.24)
    cv.shape(hm, '#dfe6ee', bevel=0.008, gloss=0.6, shadow=0)
    cv.mul(hm * (XN > 0.66), 0.4)
    for x in (0.36, 0.42, 0.70, 0.76):
        cv.add(WARM, ell(x, 0.24 - (x - 0.56) * 0.1 + 0.045, 0.008, soft=1.0) * 0.9)
    # wheat bundle
    tx, ty = 0.48, 0.66
    stalks = Z()
    ears = Z()
    for ang in (-32, -16, 0, 16, 32):
        a = math.radians(ang)
        ln = 0.17 if ang else 0.20
        fx, fy = tx + math.sin(a) * ln, ty - math.cos(a) * ln
        stalks = union(stalks, line([(tx - math.sin(a) * 0.13, ty + math.cos(a) * 0.13 * 0.9), (fx, fy)], 0.016))
        ears = union(ears, ear(fx, fy, ang, 0.15, 0.03))
    leaves = union(X.leaf(0.34, 0.60, 0.24, -60), X.leaf(0.63, 0.63, 0.20, 30))
    cv.shape(leaves, '#4fae3a', bevel=0.012, gloss=0.4, shadow=0.3)
    cv.shape(stalks, '#c8962c', bevel=0.004, shadow=0.3, outline=0.45, gloss=0.2)
    cv.shape(ears, '#f0c04a', bevel=0.01, gloss=0.5, shadow=0.3)
    tie = rrect(tx - 0.065, ty - 0.026, tx + 0.065, ty + 0.026, 0.012)
    cv.shape(tie, '#2a8a4a', bevel=0.01, gloss=0.6, shadow=0.2)
    return fin(cv, 'steel', vig=0.15)


@reg
def hz_habitat_modules():
    cv, disc = med(7303, '#06070c', '#2a3040', '#05070e', 'silver')
    inside = ell(0.5, 0.5, 0.385, soft=1.5)
    cv.over('#03040a', inside * 0.6)
    K.stars(cv, 35, region=lambda x, y: (x - 0.5) ** 2 + (y - 0.5) ** 2 < 0.35 ** 2)
    r = 0.12
    dx, dy = 0.075, -0.06
    nx, ny = 0.62, 0.78
    faces = [(0.50, 0.405), (0.38, 0.61), (0.62, 0.61)]
    for (fx, fy) in faces:
        bx, by = fx + dx, fy + dy
        body = union(ell(bx, by, r), poly([(fx + nx * r, fy + ny * r), (bx + nx * r, by + ny * r), (bx - nx * r, by - ny * r), (fx - nx * r, fy - ny * r)]))
        cv.shape(body, hgrad('#f4f6f8', '#8a929e', fx - r, bx + r), bevel=0.03, gloss=0.5, grad=0)
        st = sub(ring(fx + dx * 0.55, fy + dy * 0.55, r, r, 0.022), ell(fx, fy, r))
        cv.over('#e8862a', st * body * 0.9)
        for k in range(10):
            a = math.radians(-60 + k * 22)
            px, py = fx + dx * 0.25 + r * 0.98 * math.cos(a), fy + dy * 0.25 + r * 0.98 * math.sin(a)
            pm = ell(px, py, 0.009) * (1 - ell(fx, fy, r + 0.004))
            cv.over('#2a3a5a', pm * 0.9)
    for i, (fx, fy) in enumerate(faces):
        face = ell(fx, fy, r)
        cv.shape(face, rgrad(fx - 0.04, fy - 0.04, 0.16, '#ffffff', '#b8c0cc'), bevel=0.02, gloss=0.5, grad=0)
        if i == 0:
            cv.shape(ring(fx, fy, r * 0.72, r * 0.72, 0.03), '#f2c418', bevel=0.01, gloss=0.6, shadow=0)
        cv.shape(ell(fx, fy, r * 0.45), '#9aa4b2', bevel=0.012, depth=-1, shadow=0, gloss=0.3)
        cv.shape(rect(fx - r * 0.4, fy - 0.006, fx + r * 0.4, fy + 0.006), '#5a6270', bevel=0.003, shadow=0, outline=0.2)
    return fin(cv, 'steel', vig=0.15)


# ============================================================== OP power beaming buildings
@reg
def hz_phased_array_transmitter():
    cv = Canvas(7304)
    K.space(cv, '#060a1c', nstars=60)
    K.limb(cv, 'earth', y=0.84, r=0.9)
    cx, cy, ang = 0.5, 0.38, -10
    # solar wings
    for sd in (-1, 1):
        wm = rot(rect(cx + sd * 0.12 if sd > 0 else XMIN - 0.1, cy - 0.06, XMAX + 0.1 if sd > 0 else cx - 0.12, cy + 0.05), ang, cx, cy)
        cv.shape(wm, '#1a2e78', bevel=0.008, gloss=0.6, shadow=0.3)
        gl = Z()
        for k in range(-12, 13):
            gl = union(gl, rect(cx + k * 0.06 - 0.003, cy - 0.06, cx + k * 0.06 + 0.003, cy + 0.05))
        gl = union(gl, rect(XMIN, cy - 0.006, XMAX, cy))
        cv.over('#6a8ae0', rot(gl, ang, cx, cy) * wm * 0.6)
    cv.shape(rot(rect(cx - 0.40, cy - 0.012, cx + 0.40, cy + 0.012), ang, cx, cy), '#9aa4b0', bevel=0.005, shadow=0.2)
    # tiled disc
    dm = rot(ell(cx, cy, 0.25, 0.20), ang, cx, cy)
    cv.shape(dm, '#6a5424', bevel=0.02, gloss=0.4)
    inner = rot(ell(cx, cy, 0.225, 0.18), ang, cx, cy)
    chk = ((np.floor((XN - cx) / 0.045) + np.floor((YN - cy) / 0.045)) % 2).astype(np.float32)
    tiles = mix('#d8a83a', '#ffd870', 0.5)
    cv.over(tiles, inner)
    cv.add('#fff0a0', rot(chk, ang, cx, cy) * inner * 0.18)
    gl = Z()
    for k in range(-5, 6):
        gl = union(gl, rect(cx + k * 0.045 - 0.0025, cy - 0.3, cx + k * 0.045 + 0.0025, cy + 0.3),
                   rect(cx - 0.3, cy + k * 0.045 - 0.0025, cx + 0.3, cy + k * 0.045 + 0.0025))
    cv.mul(rot(gl, ang, cx, cy) * inner, 0.55)
    cv.glow(inner, '#ffcf5a', 0.03, 0.35)
    cv.add('#ffffff', rot(ell(cx - 0.08, cy - 0.07, 0.10, 0.05, soft=6), ang, cx, cy) * inner * 0.35)
    # beam down to Earth
    gbeam(cv, cx + 0.01, cy + 0.02, 0.60, 0.98, 0.035, 0.09, a=0.65, glow=0.04)
    cv.shape(ell(cx + 0.005, cy + 0.01, 0.03), '#fff4c8', bevel=0.01, gloss=0.8, shadow=0)
    cv.glow(ell(cx + 0.005, cy + 0.01, 0.03), GB, 0.04, 0.9)
    return fin(cv, 'steel')


@reg
def hz_rectenna_farm():
    cv = Canvas(7305)
    K.sky(cv, 'day', ground='#5f9e3c', horizon=0.44, clouds=0.3, haze=0.5)
    K.hills(cv, 0.44, '#5a8e4a', amp=0.025, seed_scale=4)
    cv.over('#5f9e3c', band(0.455, 1.01))
    cv.over(vgrad('#6aa84a', '#3a7a2a', 0.45, 1.0), band(0.46, 1.01) * 0.8)
    sx, sy = 0.72, 0.09
    cv.glow(ell(sx, sy, 0.02), '#fff6c0', 0.04, 1.0)
    glint(cv, sx, sy, 0.05, '#fffbe8')
    gbeam(cv, sx, sy, 0.52, 0.64, 0.012, 0.06, a=0.5, glow=0.035, core=0.6)

    def cows():
        cow(cv, 0.26, 0.93, 0.13, 1)
        cow(cv, 0.76, 0.86, 0.10, -1)
    mesh_field(cv, 0.44, 1.02, xc=0.5, half=1.3, z1=7.0, nx=18, nz=14, col='#e6ecf2', ph=0.06, post='#4a4e56',
               w=0.006, fill=0.18, shadow=0.15, under=cows)
    cv.add(GB, ell(0.52, 0.64, 0.14, 0.035, soft=6) * 0.5)
    return fin(cv, 'steel')


@reg
def hz_lunar_night_rectenna():
    cv = Canvas(7306)
    K.surface(cv, 'moon', horizon=0.54)
    K.planet(cv, 0.24, 0.20, 0.10, 'earth', light=(0.95, -0.15))
    cv.mul(band(0.54, 1.01), 0.62)
    # lunar base on the right horizon
    dome_small(cv, 0.86, 0.565, 0.11, 0.07, '#6a6c70', nwin=3)
    dome_small(cv, 0.70, 0.565, 0.07, 0.05, '#6a6c70', nwin=2)
    cv.shape(rect(0.74, 0.545, 0.80, 0.56), '#5a5c60', bevel=0.004, shadow=0)
    # floodlight masts
    for (x, b) in ((0.12, 0.66), (0.62, 0.60)):
        cv.shape(rect(x - 0.006, b - 0.17, x + 0.006, b), '#5a5e66', bevel=0.003, shadow=0.2)
        lamp = rect(x - 0.025, b - 0.185, x + 0.025, b - 0.165)
        cv.add('#ffcf8a', blur(poly([(x - 0.02, b - 0.17), (x - 0.2, 1.0), (x + 0.25, 1.0), (x + 0.02, b - 0.17)]), 0.03) * 0.18)
        cv.glow(lamp, '#ffd090', 0.03, 1.0)
        cv.over('#fff4d8', lamp)
    pt = (0.56, 0.07)
    glint(cv, pt[0], pt[1], 0.05, '#fff6d0')

    def pools():
        cv.add('#ffb060', ell(0.30, 0.86, 0.32, 0.10, soft=10) * 0.35)
    mesh_field(cv, 0.54, 1.02, xc=0.36, half=1.0, z1=6.0, nx=14, nz=12, col='#c8c4bc', ph=0.05, post='#2a2c30',
               w=0.006, fill=0.16, shadow=0.3, under=pools)
    cv.add('#ffb060', ell(0.32, 0.84, 0.30, 0.12, soft=10) * 0.25)
    gbeam(cv, pt[0], pt[1], 0.40, 0.72, 0.012, 0.05, a=0.75, glow=0.035)
    cv.add(GB, ell(0.40, 0.72, 0.12, 0.03, soft=6) * 0.6)
    return fin(cv, 'steel')


@reg
def hz_dust_storm_rectenna():
    cv = Canvas(7307)
    K.sky(cv, 'mars', ground='#9a4426', horizon=0.58, clouds=0, haze=0.4)
    cv.over(vgrad('#4a3a34', '#a86a44', 0, 0.58), band(-0.1, 0.58) * 0.8)
    # towering dust wall: two layers of big billows rolling in
    for (yb, rr, col0, col1, dy) in ((0.26, 0.15, '#b8683a', '#5a2a14', 0.0), (0.42, 0.12, '#d0844a', '#7a3a1c', 0.05)):
        wall = Z()
        for i in range(int((XMAX - XMIN) / (rr * 1.3)) + 2):
            x = XMIN + i * rr * 1.3 + cv.rng.random() * 0.04
            r = rr * (0.8 + 0.4 * cv.rng.random())
            wall = union(wall, ell(x, yb + 0.06 * cv.rng.random(), r * 1.1, r))
        wall = union(wall, band(yb, 0.62))
        cv.shape(wall, vgrad(col0, col1, yb - rr, 0.6), bevel=0.06, depth=1.2, gloss=0.15, shadow=0.3, outline=0.15)
        n = noise(cv.rng, 8, 3)
        cv.over(lighten(col0, 0.2), np.clip((n - 0.55) * 2, 0, 1) * wall * 0.3)
    cv.over('#9a4426', band(0.585, 1.01))
    cv.over(vgrad('#a84e2c', '#5a2414', 0.58, 1.0), band(0.585, 1.01) * 0.8)
    cv.over('#b07040', np.clip(1 - np.abs(YN - 0.585) / 0.05, 0, 1) * 0.6)
    # beam straight down
    gbeam(cv, 0.60, -0.05, 0.60, 0.76, 0.03, 0.05, a=0.8, glow=0.045)
    cv.add('#ffc070', blur(rect(0.50, 0.24, 0.70, 0.56), 0.04) * 0.25)
    mesh_field(cv, 0.585, 1.02, xc=0.62, half=1.0, z1=6.0, nx=14, nz=12, col='#e0ccb8', ph=0.05, post='#3a2018',
               w=0.006, fill=0.15, shadow=0.25)
    cv.add(GB, ell(0.60, 0.76, 0.12, 0.03, soft=6) * 0.6)
    # greenhouse dome
    K.dome_hab(cv, 0.20, 0.86, 0.30, inner='#3faa3a', glass='#a8e0b0', lights=False)
    cv.glow(ell(0.20, 0.80, 0.12, 0.08), '#6aff6a', 0.05, 0.5)
    # blowing dust
    for (y, a) in ((0.70, 0.25), (0.88, 0.2)):
        cv.over('#d89a60', blur(rect(XMIN, y, XMAX, y + 0.02), 0.02) * np.clip(noise(cv.rng, 6, 2) * 1.5 - 0.4, 0, 1) * a)
    return fin(cv, 'copper')


@reg
def hz_titan_relay_rectenna():
    cv = Canvas(7308)
    K.surface(cv, 'titan', horizon=0.60)
    K.planet(cv, 0.28, 0.22, 0.075, 'saturn', tilt=-14)
    cv.over(vgrad('#8a4a14', '#e0922c', 0.0, 0.6), band(-0.1, 0.6) * 0.62)
    cv.over(vgrad('#3a2e26', '#14100c', 0.6, 1.0), band(0.6, 1.01))
    n = noise(cv.rng, 10, 3)
    cv.over('#8a7e70', np.clip((n - 0.6) * 3, 0, 1) * band(0.6, 1.01) * 0.6)
    cv.over('#c8782a', np.clip(1 - np.abs(YN - 0.60) / 0.06, 0, 1) * 0.55)
    gbeam(cv, 0.42, -0.05, 0.36, 0.75, 0.012, 0.04, a=0.7, glow=0.04)
    mesh_field(cv, 0.60, 1.02, xc=0.34, half=0.9, z1=6.0, nx=12, nz=12, col='#c8b8a0', ph=0.05, post='#1a140e',
               w=0.006, fill=0.14, shadow=0.3)
    cv.add(GB, ell(0.36, 0.75, 0.11, 0.03, soft=6) * 0.6)
    # habitat domes with white grow light
    for (x, b, rx, ry) in ((0.86, 0.66, 0.10, 0.08), (0.70, 0.74, 0.12, 0.10), (0.86, 0.84, 0.13, 0.11)):
        cv.glow(ell(x, b - ry * 0.5, rx, ry * 0.6), '#fff8e8', 0.06, 0.4)
        dome_small(cv, x, b, rx, ry, '#7a6a58', win='#ffffff', glowa=1.0, nwin=3)
    return fin(cv, 'copper')


@reg
def hz_beamed_power_mains():
    cv = Canvas(7309)
    K.sky(cv, 'dusk', horizon=0.62, clouds=0.25)
    cv.mul(band(-0.1, 0.3), 0.3)
    towers = [(0.12, 0.30, 0.34), (0.32, 0.46, 0.50), (0.52, 0.64, 0.38), (0.70, 0.86, 0.46)]
    for (a, b, h) in towers:
        top = 0.62 - h
        m = rect(a, top, b, 0.62)
        cv.shape(m, hgrad('#4a4a72', '#2a2a48', a, b), bevel=0.012, gloss=0.3, grad=0)
        wm = Z()
        for r_ in range(int(h / 0.05)):
            for c_ in range(3):
                wx = a + (b - a) * (0.14 + 0.29 * c_)
                wy = top + 0.03 + r_ * 0.05
                wm = union(wm, rect(wx, wy, wx + (b - a) * 0.16, wy + 0.022, soft=0.4))
        cv.over('#ffd870', wm * m * 0.95)
    # rooftop dish on the tallest tower
    dx, dy = 0.39, 0.62 - 0.50
    cv.shape(rect(dx - 0.006, dy - 0.04, dx + 0.006, dy), '#8a92a0', bevel=0.003, shadow=0)
    bowl = ell(dx, dy - 0.05, 0.05, 0.035) * band(dy - 0.05, 1)
    cv.shape(union(bowl, ell(dx, dy - 0.05, 0.05, 0.014)), '#e8eef4', bevel=0.01, gloss=0.6)
    cv.shape(ell(dx, dy - 0.05, 0.045, 0.011), '#9aa4b0', bevel=0.004, depth=-1, shadow=0)
    # street + underground
    cv.shape(rect(XMIN - 0.1, 0.62, XMAX + 0.1, 0.68), '#6a6a70', bevel=0.01, shadow=0, gloss=0.2)
    cv.over(vgrad('#3a2c24', '#140e0a', 0.68, 1.0), band(0.68, 1.01))
    n = noise(cv.rng, 12, 3)
    cv.mul(band(0.68, 1.01) * np.clip(n - 0.4, 0, 1), 0.6)
    tun = rrect(XMIN - 0.1, 0.78, XMAX + 0.1, 0.94, 0.06)
    cv.shape(tun, '#3a3e4a', bevel=0.02, depth=-1, shadow=0, gloss=0.1)
    cv.add('#3fa0ff', tun * 0.12)
    br = Z()
    for (a, b, h) in towers:
        x = (a + b) / 2
        br = union(br, line([(x, 0.86), (x, 0.62 - h * 0.85)], 0.013))
    cv.glow(br, '#3fb0ff', 0.03, 1.0)
    cv.add('#e8faff', br * 0.95)
    cab = rect(XMIN - 0.1, 0.84, XMAX + 0.1, 0.885)
    cv.glow(cab, '#3fa0ff', 0.04, 1.0)
    cv.shape(cab, vgrad('#bff0ff', '#2a8ae0', 0.84, 0.885), bevel=0.012, gloss=0.8, shadow=0, grad=0)
    return fin(cv, 'steel')


def tube_view(cv, cx=0.5, cy=0.42, R=0.80, lands=((90, 100), (210, 100), (330, 100)), strips=4,
              crop=('#e8c04a', '#3f8e2c', '#f2d878', '#6ab84a'), haze='#d8e4ee'):
    """Inside a spinning cylinder, looking along its axis: land strips and window strips radiating from the
    vanishing point, cross-ribs at perspective depths, haze growing with distance."""
    ang = (np.degrees(np.arctan2(YN - cy, XN - cx)) + 360) % 360
    d = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2)
    t = np.clip(d / R, 0, 1)
    # windows: deep sky blue panes with a bright sun line down their middle
    cv.fill(rgrad(cx, cy, R, '#cfeaff', '#4a8ad8'))
    for wc in (30, 150, 270):
        dw = np.abs(((ang - wc + 180) % 360) - 180) * np.radians(1) * d
        cv.add('#ffffff', np.clip(1 - dw / 0.025, 0, 1) * 0.8)
    rings = [R / zz for zz in (1.15, 1.6, 2.4, 3.8)]
    for (ac, aw) in lands:
        da = ((ang - ac + 180) % 360) - 180
        edge = (aw / 2 - np.abs(da)) * np.radians(1) * d * U
        m = np.clip(edge / 1.5, 0, 1)
        k = np.floor((da + aw / 2) / aw * strips).astype(int) % len(crop)
        col = np.zeros((H, W, 3), np.float32)
        for i, c in enumerate(crop):
            col += (k == i)[..., None] * C(c)
        rows = (np.cos(np.radians(da) * strips * 12) > 0.6).astype(np.float32)
        col = col * (1 - 0.15 * ndi.gaussian_filter(rows, 0.8)[..., None])
        cv.over(col, m)
        # light from the neighbouring windows on the strip edges
        cv.add('#fffbe8', m * np.clip(1 - edge / (0.04 * U), 0, 1) * 0.3)
    # structural ribs crossing land and windows at perspective depths
    for rr in rings:
        rm = np.clip((0.030 * rr / R + 0.006 - np.abs(d - rr)) * U / 1.5, 0, 1)
        cv.over('#4a505c', rm * 0.65)
        cv.add('#ffffff', np.clip((0.006 - np.abs(d - (rr - 0.026 * rr / R))) * U / 1.5, 0, 1) * 0.35)
    hz_ = np.clip(1 - t * 1.25, 0, 1) ** 1.3
    cv.over(haze, hz_ * 0.85)
    cv.shape(ell(cx, cy, R * 0.09), rgrad(cx, cy, R * 0.09, '#ffffff', '#c8d8e8'), bevel=0.01, gloss=0.3, shadow=0, outline=0.3)
    cv.glow(ell(cx, cy, R * 0.04), '#ffffff', 0.03, 0.8)


@reg
def hz_perpetual_harvest_decks():
    cv = Canvas(7310)
    tube_view(cv)
    # harvester on the near (bottom) strip
    hx, hy = 0.44, 0.86
    cv.over('#d8c890', blur(ell(hx + 0.13, hy + 0.01, 0.10, 0.03), 0.02) * 0.6)
    cv.shape(rect(hx - 0.13, hy - 0.035, hx + 0.13, hy - 0.005), '#c8b030', bevel=0.008, gloss=0.4, shadow=0.3)
    cv.shape(rrect(hx - 0.06, hy - 0.10, hx + 0.08, hy - 0.02, 0.012), '#c83a2a', bevel=0.014, gloss=0.6, shadow=0.3)
    cv.shape(rect(hx - 0.03, hy - 0.15, hx + 0.04, hy - 0.095), '#c83a2a', bevel=0.008, gloss=0.6, shadow=0.1)
    cv.over('#7fc8f0', rect(hx - 0.02, hy - 0.14, hx + 0.03, hy - 0.11) * 0.9)
    for x in (hx - 0.03, hx + 0.06):
        cv.shape(ell(x, hy - 0.01, 0.022), '#2a2a2e', bevel=0.006, shadow=0, outline=0.4)
    return fin(cv, 'steel')


@reg
def hz_harvest_downport():
    cv = Canvas(7311)
    K.sky(cv, 'day', horizon=0.56, clouds=0.3)
    K.hills(cv, 0.52, '#6a9a5a', amp=0.05, seed_scale=3)
    cv.over(vgrad('#b8b8b2', '#7a7a76', 0.60, 1.0), band(0.60, 1.01))
    jm = Z()
    for k in range(-5, 6):
        jm = union(jm, line([(0.5 + k * 0.08, 0.60), (0.5 + k * 0.4, 1.05)], 0.003))
    cv.mul(jm * band(0.60, 1.01), 0.15)
    # lander with its side open
    body = lander(cv, 0.30, 0.74, 0.46)
    door = rect(0.27, 0.48, 0.40, 0.66)
    cv.shape(door, '#2a2420', bevel=0.006, depth=-1, shadow=0)
    cv.add('#ffcf8a', door * 0.15)
    cv.shape(poly([(0.40, 0.66), (0.50, 0.74), (0.50, 0.75), (0.40, 0.67)]), '#9aa0a8', bevel=0.004, shadow=0.2)
    box(cv, 0.29, 0.56, 0.08, 0.08, 0.025, '#e8761c')
    # loader robot carrying a container
    rx, ry = 0.60, 0.80
    cv.shape(rrect(rx - 0.07, ry - 0.06, rx + 0.07, ry - 0.015, 0.01), '#e0c030', bevel=0.008, gloss=0.5, shadow=0.3)
    for x in (rx - 0.045, rx + 0.045):
        cv.shape(ell(x, ry - 0.012, 0.018), '#2a2a30', bevel=0.004, shadow=0, outline=0.4)
    allm, fr = box(cv, rx - 0.07, ry - 0.155, 0.13, 0.09, 0.035, '#e8761c')
    cv.over('#ffffff', wheat_sign(rx - 0.005, ry - 0.11, 0.07) * 0.9)
    # flat rail cars with containers
    cv.shape(rect(XMIN - 0.1, 0.955, XMAX + 0.1, 0.97), '#4a4a50', bevel=0.004, shadow=0)
    for i, x in enumerate(np.arange(XMIN + 0.02, XMAX, 0.36)):
        cv.shape(rect(x, 0.90, x + 0.33, 0.935), '#3a3e46', bevel=0.006, shadow=0.3)
        for wx in (x + 0.05, x + 0.28):
            cv.shape(ell(wx, 0.945, 0.018), '#1e1e22', bevel=0.004, shadow=0, outline=0.4)
        for j in range(2):
            bx = x + 0.015 + j * 0.155
            box(cv, bx, 0.835, 0.13, 0.065, 0.0, '#e8761c', shadow=0.2)
            cv.over('#ffffff', wheat_sign(bx + 0.065, 0.868, 0.05) * 0.9)
    return fin(cv, 'steel')


@reg
def hz_colony_provision_depot():
    cv = Canvas(7312)
    K.sky(cv, 'mars', ground='#b5532c', horizon=0.56, clouds=0.15)
    # half-buried storage domes + stacked containers behind
    for (x, rx) in ((0.12, 0.12), (0.36, 0.14)):
        cv.shape(ell(x, 0.60, rx, rx * 0.75) * band(-1, 0.60), '#c8b8a0', bevel=0.03, gloss=0.4)
        cv.shape(ell(x, 0.615, rx * 1.25, 0.045), '#a84a28', bevel=0.012, gloss=0.1, shadow=0)
    box(cv, 0.70, 0.50, 0.12, 0.07, 0.03, '#d8d8d0', gloss=0.3)
    box(cv, 0.78, 0.57, 0.12, 0.07, 0.03, '#3a7ac0', gloss=0.3)
    box(cv, 0.66, 0.57, 0.12, 0.07, 0.03, '#d8d8d0', gloss=0.3)
    # the open container in front
    x0, y0, w, h, d = 0.14, 0.66, 0.52, 0.24, 0.07
    allm, fr = box(cv, x0, y0, w, h, d, '#c8c8c0', gloss=0.3)
    inner = rect(x0 + 0.02, y0 + 0.02, x0 + w - 0.02, y0 + h - 0.015)
    cv.shape(inner, '#2a2420', bevel=0.006, depth=-1, shadow=0, gloss=0)
    sacks = Z()
    for (sx, sy, r) in ((0.22, 0.85, 0.05), (0.31, 0.85, 0.05), (0.265, 0.77, 0.05), (0.36, 0.78, 0.04)):
        sacks = union(sacks, rrect(sx - r, sy - r * 0.9, sx + r, sy + r * 0.9, r * 0.6))
    cv.shape(sacks * inner, '#e0c890', bevel=0.016, gloss=0.3, shadow=0.3)
    for k, (cx_, cy_) in enumerate(((0.47, 0.84), (0.58, 0.84), (0.525, 0.76))):
        cv.shape(rect(cx_ - 0.05, cy_ - 0.025, cx_ + 0.05, cy_ + 0.035) * inner, '#9a6a3a', bevel=0.008, gloss=0.3, shadow=0.3)
        veg = Z()
        for j in range(4):
            veg = union(veg, ell(cx_ - 0.036 + j * 0.024, cy_ - 0.03, 0.017))
        cv.shape(veg * inner, '#4fbe3a' if k != 1 else '#e8a020', bevel=0.008, gloss=0.6, shadow=0.15)
    door = poly([(x0 + w, y0 + 0.005), (x0 + w + 0.16, y0 + 0.04), (x0 + w + 0.16, y0 + h + 0.03), (x0 + w, y0 + h)])
    cv.shape(door, '#a8a8a0', bevel=0.008, gloss=0.3, shadow=0.3)
    # descending cargo capsule under a parachute with retro glow
    px, py = 0.76, 0.12
    can = ell(px, py + 0.02, 0.13, 0.08) * band(-1, py + 0.02)
    cv.shape(can, '#f2ece0', bevel=0.02, gloss=0.3, shadow=0.2)
    cv.over('#e86a2a', can * ((np.floor((XN - px) / 0.043) % 2) == 0) * 0.85)
    ln = union(line([(px - 0.12, py + 0.02), (px, py + 0.19)], 0.004), line([(px + 0.12, py + 0.02), (px, py + 0.19)], 0.004),
               line([(px, py + 0.02), (px, py + 0.19)], 0.004))
    cv.shape(ln, '#d8d0c0', bevel=0, shadow=0, outline=0.3, ow=0.003)
    cv.glow(ell(px, py + 0.30, 0.04, 0.03), '#ffb040', 0.05, 1.0)
    cv.shape(poly([(px - 0.045, py + 0.27), (px - 0.025, py + 0.19), (px + 0.025, py + 0.19), (px + 0.045, py + 0.27)]), '#e8e4dc',
             bevel=0.012, gloss=0.5)
    cv.add('#fff0c0', ell(px, py + 0.30, 0.02, 0.025, soft=2) * 0.9)
    return fin(cv, 'copper')


@reg
def hz_orbital_produce_market():
    cv = Canvas(7313)
    cv.fill(vgrad('#2f6fc4', '#a8d4f0', 0.0, 0.5))
    hm = rot(ring(0.56, 0.22, 0.38, 0.09, 0.026), -12, 0.56, 0.22)
    cv.glow(hm, '#ffffff', 0.02, 0.5)
    cv.shape(hm, '#ffffff', bevel=0.008, gloss=0.6, shadow=0, outline=0.25)
    cv.mul(hm * (YN < 0.22 - (XN - 0.56) * 0.21), 0.3)
    # glass vault ribs
    rib = Z()
    for k in (-3, -1, 1, 3):
        rib = union(rib, line([(0.5 + k * 0.04, 0.48), (0.5 + k * 0.24, -0.05)], 0.010))
    for y in (0.38,):
        rib = union(rib, rect(XMIN, y - 0.005, XMAX, y + 0.005))
    cv.shape(rib, '#3a3430', bevel=0.003, shadow=0.15, outline=0.3, ow=0.004)
    cv.add('#ffffff', band(0, 0.48) * 0.08)
    # back of the hall
    cv.over(vgrad('#c89a5a', '#7a5434', 0.48, 0.62), band(0.48, 1.01))
    cv.over(vgrad('#8a6a48', '#4a3424', 0.62, 1.0), band(0.62, 1.01))
    # awnings + far stalls
    for i, x in enumerate(np.arange(XMIN + 0.02, XMAX, 0.26)):
        aw = poly([(x, 0.50), (x + 0.22, 0.50), (x + 0.24, 0.56), (x - 0.02, 0.56)])
        cv.shape(aw, '#d83a2a' if i % 2 else '#2a8a5a', bevel=0.006, gloss=0.4, shadow=0.2)
        cv.over('#f6f0e0', aw * ((np.floor((XN - x) / 0.04) % 2) == 0) * 0.85)
        cv.shape(rect(x, 0.58, x + 0.22, 0.64), '#8a5a34', bevel=0.006, shadow=0.2)
        for j in range(4):
            cv.shape(ell(x + 0.03 + j * 0.054, 0.58, 0.026, 0.02), ['#e8a020', '#d83020', '#7ac83a', '#f0d040'][(i + j) % 4], bevel=0.008, gloss=0.6, shadow=0)
    # shoppers
    for (x, s, c) in ((0.16, 0.24, '#3a5a9a'), (0.40, 0.22, '#a83a5a'), (0.66, 0.25, '#2a6a5a'), (0.86, 0.22, '#c8882a')):
        cv.shape(K.figure(x, 0.78, s), c, bevel=0.01, gloss=0.3, shadow=0.3)
    # front stall with produce piles
    cv.shape(rect(XMIN - 0.1, 0.84, XMAX + 0.1, 1.01), '#7a4a28', bevel=0.016, gloss=0.3)
    piles = (('#d83020', 0.18), ('#f08a20', 0.40), ('#6ac03a', 0.62), ('#f0d040', 0.84))
    for (c, px) in piles:
        pm = Z()
        for row, nb in enumerate((4, 3, 2)):
            for j in range(nb):
                bx = px + (j - (nb - 1) / 2) * 0.05
                pm = union(pm, ell(bx, 0.84 - row * 0.04, 0.027))
        cv.shape(pm, c, bevel=0.014, gloss=0.7, shadow=0.35)
    cv.shape(union(ell(0.29, 0.86, 0.05, 0.025), ell(0.51, 0.86, 0.05, 0.025)), '#c88a4a', bevel=0.012, gloss=0.4, shadow=0.3)
    return fin(cv, 'steel')


def module(cv, cx, cy, L, W, ang=0, col=HW, hatch='#e0a030'):
    """White pressurised habitat module: body, hatch ring at the front end, porthole band."""
    body = rot(rrect(cx - L / 2, cy - W / 2, cx + L / 2, cy + W / 2, W * 0.35), ang, cx, cy)
    cv.shape(body, col, bevel=W * 0.35, depth=1.4, gloss=0.6)
    cv.mul(blur(rot(rect(cx - L, cy + W * 0.08, cx + L, cy + W), ang, cx, cy), 0.006) * body, 0.4)
    pb = Z()
    for k in range(-3, 4):
        pb = union(pb, ell(cx + k * L * 0.1, cy - W * 0.08, W * 0.07))
    cv.over('#2a3a5a', rot(pb, ang, cx, cy) * body * 0.9)
    ex, ey = P(cx, cy, ang, L / 2 - W * 0.05, 0)
    cv.shape(rot(ell(ex, ey, W * 0.12, W * 0.42), ang, ex, ey), hatch, bevel=0.008, gloss=0.6, shadow=0)
    return body


@reg
def hz_habitat_module_works():
    cv = Canvas(7314)
    K.space(cv, '#05070f', nstars=60)
    K.planet(cv, 0.86, 0.14, 0.06, 'moon')
    # finished modules drifting out of the far end
    module(cv, 0.86, 0.30, 0.15, 0.07, ang=12)
    module(cv, 0.76, 0.44, 0.22, 0.10, ang=12)
    # truss frame: back rails, module, front rails
    fr = Z()
    for (y0, y1) in ((0.24, 0.30), (0.74, 0.80)):
        m = union(line([(0.06, y0), (0.66, y0)], 0.012), line([(0.06, y1), (0.66, y1)], 0.012))
        for i in range(6):
            a = 0.06 + i * 0.10
            m = union(m, line([(a, y0), (a + 0.10, y1)], 0.007), line([(a + 0.10, y0), (a + 0.10, y1)], 0.007))
        fr = union(fr, m)
    for x in (0.06, 0.36, 0.66):
        fr = union(fr, line([(x, 0.27), (x, 0.77)], 0.012))
    cv.shape(fr, '#8a929e', bevel=0.004, shadow=0.3, outline=0.5, ow=0.006)
    body = module(cv, 0.36, 0.52, 0.48, 0.22, ang=0)
    # robot arms + weld sparks
    for (bx, by, ex, ey) in ((0.20, 0.27, 0.24, 0.42), (0.52, 0.77, 0.47, 0.62)):
        mx, my = (bx + ex) / 2 + 0.06, (by + ey) / 2
        cv.shape(line([(bx, by), (mx, my), (ex, ey)], 0.018), '#e0a030', bevel=0.006, gloss=0.5, shadow=0.3)
        cv.shape(ell(mx, my, 0.016), '#4a5262', bevel=0.004, shadow=0)
        cv.glow(ell(ex, ey, 0.02), '#ff8a1c', 0.05, 1.0)
        cv.add('#fff4c0', ell(ex, ey, 0.012, soft=1.0))
        sp = Z()
        for k in range(6):
            a = cv.rng.random() * 6.283
            r = 0.03 + 0.03 * cv.rng.random()
            sp = union(sp, line([(ex, ey), (ex + r * math.cos(a), ey + r * math.sin(a))], 0.004, soft=0.8))
        cv.add('#ffc060', sp * 0.9)
    return fin(cv, 'steel')


@reg
def hz_hull_outfitting_dock():
    cv = Canvas(7315)
    K.space(cv, '#050812', nstars=50)
    K.planet(cv, 0.80, 1.10, 0.42, 'earth', light=(-0.4, -0.9))
    cx, cy, rx, ry = 0.47, 0.44, 0.37, 0.17
    # back half of the ring (complete)
    cv.shape(arc(cx, cy, rx, ry, 180, 360, 0.075), HW, bevel=0.025, gloss=0.5)
    cv.mul(arc(cx, cy, rx, ry, 180, 360, 0.075) * band(cy - 0.03, 2), 0.3)
    sp = Z()
    for a in (200, 270, 340, 30, 150):
        sp = union(sp, line([(cx, cy), (cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)))], 0.010))
    cv.shape(sp, '#9aa4b0', bevel=0.003, shadow=0.15, outline=0.4, ow=0.005)
    cv.shape(ell(cx, cy, 0.06, 0.035), '#c8d0dc', bevel=0.014, gloss=0.6)
    # skeleton across the gap, then the front half with its opening
    cv.shape(union(arc(cx, cy, rx - 0.025, ry - 0.025, 15, 125, 0.012), arc(cx, cy, rx + 0.025, ry + 0.025, 15, 125, 0.012)),
             '#8a929e', bevel=0.003, shadow=0.2, outline=0.5, ow=0.005)
    front = union(arc(cx, cy, rx, ry, 125, 182, 0.08), arc(cx, cy, rx, ry, -2, 12, 0.08))
    cv.shape(front, HW, bevel=0.025, gloss=0.6)
    win = Z()
    for a in list(range(130, 360, 14)) + [0, 12]:
        win = union(win, ell(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)) - 0.004, 0.008, soft=1.0))
    cv.glow(win, WARM, 0.015, 0.6)
    cv.add('#fff4c8', win)
    # modules being pushed in by tugs
    for (a, sc, dd) in ((35, 1.0, 0.0), (103, 1.0, 0.07)):
        x, y = cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)) + dd
        tang = -math.degrees(math.atan2(ry * math.cos(math.radians(a)), -rx * math.sin(math.radians(a))))
        module(cv, x, y, 0.19 * sc, 0.09 * sc, ang=tang)
        tx, ty = x + 0.01, y + 0.10
        cv.shape(rrect(tx - 0.04, ty - 0.025, tx + 0.04, ty + 0.025, 0.01), '#e0a030', bevel=0.01, gloss=0.5, shadow=0.2)
        cv.glow(ell(tx + 0.01, ty + 0.045, 0.014), '#7fe0ff', 0.03, 1.0)
    return fin(cv, 'steel')


def prefab_dome(cv, cx, base, rx, ry):
    m = ell(cx, base, rx, ry) * band(-1, base + 0.002)
    cv.shape(m, '#e8ecf0', bevel=min(rx, ry) * 0.35, depth=1.4, gloss=0.5)
    # panel joints: meridians and parallels, panels of slightly varied tone
    jm = Z()
    for k in (-0.66, -0.33, 0.0, 0.33, 0.66):
        jm = union(jm, arc(cx, base, abs(k) * rx + 0.0001, ry, 180, 360, 0.006) if k else rect(cx - 0.003, base - ry, cx + 0.003, base))
    for f in (0.4, 0.75):
        jm = union(jm, rect(cx - rx, base - ry * f - 0.003, cx + rx, base - ry * f + 0.003))
    cv.mul(jm * m, 0.45)
    cv.add('#ffffff', shift(jm, -0.004, -0.004) * (1 - jm) * m * 0.25)
    # regolith berm on the lower half
    berm = ell(cx, base + 0.01, rx * 1.18, ry * 0.42) * band(-1, base + 0.03)
    cv.shape(berm, '#8a8a86', bevel=0.02, gloss=0.1, shadow=0.2)
    sky = ell(cx, base - ry * 0.95, rx * 0.2, ry * 0.08)
    cv.glow(sky, '#ffb050', 0.03, 0.9)
    cv.over('#ffe0a0', sky)
    return m


@reg
def hz_prefab_dome_quarter():
    cv = Canvas(7316)
    K.surface(cv, 'moon', horizon=0.44)
    K.planet(cv, 0.20, 0.17, 0.09, 'earth')
    # corridor tube
    t = rrect(0.40, 0.66, 0.76, 0.72, 0.03)
    cv.shape(t, '#d8dce0', bevel=0.02, gloss=0.5)
    cv.mul(union(*[rect(x - 0.004, 0.66, x + 0.004, 0.72) for x in np.arange(0.44, 0.76, 0.06)]) * t, 0.35)
    prefab_dome(cv, 0.80, 0.74, 0.15, 0.19)
    prefab_dome(cv, 0.44, 0.78, 0.27, 0.34)
    # lander unloading panels (front left)
    lander(cv, 0.15, 0.84, 0.24, col='#d8dce2', foil='#f0b830')
    stack = Z()
    for k in range(3):
        stack = union(stack, poly([(0.22, 0.94 - k * 0.025), (0.40, 0.92 - k * 0.025), (0.42, 0.935 - k * 0.025), (0.24, 0.955 - k * 0.025)]))
    cv.shape(stack, '#f2f4f6', bevel=0.004, gloss=0.4, shadow=0.35)
    return fin(cv, 'steel')


# ============================================================== OU ships
@reg
def hz_habitat_seedship():
    cv = Canvas(7317)
    K.space(cv, '#04060e', nstars=70)
    K.planet(cv, 0.84, 0.82, 0.07, 'earth')
    # blunt cargo ship (tail lower-left, nose upper-right)
    cx, cy, ang = 0.32, 0.62, 28
    cv.glow(ell(*P(cx, cy, ang, -0.25, 0), 0.04), '#7fd8ff', 0.05, 0.9)
    cv.shape(rot(poly([(cx - 0.26, cy - 0.06), (cx - 0.20, cy - 0.04), (cx - 0.20, cy + 0.04), (cx - 0.26, cy + 0.06)]), ang, cx, cy), '#4a5262', bevel=0.008)
    body = rot(rrect(cx - 0.21, cy - 0.075, cx + 0.16, cy + 0.075, 0.03), ang, cx, cy)
    cv.shape(body, HW, bevel=0.03, gloss=0.6)
    foil = rot(rect(cx - 0.12, cy - 0.075, cx + 0.0, cy + 0.075), ang, cx, cy) * body
    cv.over(hgrad('#ffe08a', '#b07a1c', cx - 0.1, cx + 0.1), foil * 0.9)
    cv.mul(rot(rect(cx - 0.3, cy + 0.01, cx + 0.3, cy + 0.1), ang, cx, cy) * body, 0.35)
    wx, wy = P(cx, cy, ang, 0.08, -0.025)
    cv.glow(ell(wx, wy, 0.015), '#ffb040', 0.03, 1.0)
    cv.add('#fff0c0', ell(wx, wy, 0.012, soft=1.0))
    # half-built sphere on the nose
    sx, sy, r = 0.64, 0.38, 0.22
    sm = ell(sx, sy, r)
    cv.shape(sm, '#1a1e26', bevel=0.02, gloss=0.1)
    cv.add('#ffcf7a', ell(sx + 0.02, sy + 0.02, r * 0.5, soft=8) * sm * 0.15)
    ribs = Z()
    for f in (0.35, 0.7):
        ribs = union(ribs, arc(sx, sy, r * f, r, -90, 90, 0.008))
    for lat in (-0.6, -0.3, 0.0, 0.3, 0.6):
        yy = sy + r * lat
        ribs = union(ribs, line([(sx, yy), (sx + r * math.sqrt(1 - lat * lat), yy)], 0.007))
    ribs = union(ribs, ring(sx, sy, r, r, 0.012))
    cv.shape(ribs * sm, '#9aa4b0', bevel=0.003, shadow=0.2, outline=0.4, ow=0.004, gloss=0.4)
    plates = sm * (XN < sx + 0.005)
    cv.shape(plates, rgrad(sx - r * 0.5, sy - r * 0.5, r * 1.6, '#ffffff', '#6a7280'), bevel=0.02, gloss=0.7, grad=0)
    pj = union(arc(sx, sy, r * 0.5, r, 90, 270, 0.005), rect(sx - r, sy - 0.003, sx, sy + 0.003),
               rect(sx - r, sy - r * 0.5 - 0.003, sx, sy - r * 0.5 + 0.003), rect(sx - r, sy + r * 0.5 - 0.003, sx, sy + r * 0.5 + 0.003))
    cv.mul(pj * plates, 0.3)
    # folded mirror panels hinged at the bottom
    for k in (0, 1):
        mm = rot(rect(sx + 0.04 + k * 0.05, sy + 0.05, sx + 0.08 + k * 0.05, sy + 0.30), 20, sx + 0.06, sy + 0.25)
        cv.shape(mm, agrad('#ffffff', '#7a90b0', 30), bevel=0.006, gloss=0.9, shadow=0.3, grad=0)
    return fin(cv, 'jade')


@reg
def hz_colony_ark():
    cv = Canvas(7318)
    K.space(cv, '#060410', nstars=60)
    K.planet(cv, 0.80, 0.20, 0.09, 'mars')
    cx, cy, ang, L, W = 0.47, 0.52, -33, 0.62, 0.26
    # engine plume (aft = upper-left)
    ex, ey = P(cx, cy, ang, -L / 2 - 0.05, 0)
    tx, ty = P(cx, cy, ang, -L / 2 - 0.40, 0)
    gbeam(cv, ex, ey, tx, ty, 0.10, 0.03, col='#7fc8ff', a=0.7, glow=0.05)
    # radiator fins
    for (v0, v1, sh) in ((-W / 2, -W / 2 - 0.15, 1.0), (W / 2, W / 2 + 0.15, 1.0), (-W * 0.2, -W * 0.2 - 0.09, 0.6)):
        fm = rot(poly([(cx - L / 2 + 0.01, cy + v0), (cx - L / 2 + 0.24, cy + v0), (cx - L / 2 + 0.16, cy + v1), (cx - L / 2 - 0.02, cy + v1)]), ang, cx, cy)
        cv.shape(fm, darken('#9a2a22', 1 - sh), bevel=0.008, gloss=0.3, shadow=0.3)
        cv.add('#ff4a2a', fm * 0.12)
    cv.shape(rot(poly([(cx - L / 2 - 0.06, cy - 0.08), (cx - L / 2 + 0.02, cy - 0.06), (cx - L / 2 + 0.02, cy + 0.06), (cx - L / 2 - 0.06, cy + 0.08)]), ang, cx, cy), '#4a5060', bevel=0.01)
    # drum
    body = rot(rrect(cx - L / 2, cy - W / 2, cx + L / 2, cy + W / 2, 0.04), ang, cx, cy)
    cv.shape(body, '#d8d8d0', bevel=W * 0.4, depth=1.5, gloss=0.5)
    cv.mul(rot(rect(cx - L, cy + W * 0.1, cx + L, cy + W), ang, cx, cy) * body, 0.45)
    seams = Z()
    for k in (-0.2, 0.0, 0.2):
        seams = union(seams, rect(cx + k - 0.004, cy - W / 2, cx + k + 0.004, cy + W / 2))
    cv.mul(rot(seams, ang, cx, cy) * body, 0.35)
    win = Z()
    for k in range(-11, 12):
        win = union(win, ell(cx + k * 0.022, cy - W * 0.18, 0.007, 0.011))
    win = rot(win, ang, cx, cy) * body
    cv.glow(win, WARM, 0.015, 0.6)
    cv.add('#fff4c8', win)
    # heavy shield cap at the bow (lower-right)
    bx, by = P(cx, cy, ang, L / 2 + 0.01, 0)
    cap = rot(ell(bx, by, 0.06, W * 0.62), ang, bx, by)
    cv.shape(cap, rgrad(bx - 0.06, by - 0.08, 0.2, '#b8b8b4', '#3a3a40'), bevel=0.03, depth=1.4, gloss=0.4, grad=0)
    return fin(cv, 'jade')


@reg
def hz_swarm_seeder():
    cv = Canvas(7319)
    K.space(cv, '#0a0604', nstars=30)
    sx, sy = 0.40, 0.40
    cv.add('#ff9a2c', np.clip(1 - np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2) / 0.6, 0, 1) ** 2 * 0.8)
    K.planet(cv, sx, sy, 0.17, 'sun')
    for (y, x0, x1) in ((0.30, 0.20, 0.50), (0.46, 0.30, 0.62), (0.36, 0.52, 0.66)):
        cv.over('#3a1c08', rect(x0, y - 0.012, x1, y + 0.012) * 0.55)
    hx, hy = 0.52, 0.54
    petals = Z()
    tips = []
    for i in range(6):
        a = math.radians(i * 60 - 15)
        ux, uy = math.cos(a), math.sin(a)
        nx, ny = -uy, ux
        tip = (hx + ux * 0.32, hy + uy * 0.32)
        tips.append((tip, a))
        p1 = (hx + ux * 0.16 + nx * 0.06, hy + uy * 0.16 + ny * 0.06)
        p2 = (hx + ux * 0.16 - nx * 0.06, hy + uy * 0.16 - ny * 0.06)
        petals = union(petals, line([(hx, hy), p1, tip, p2, (hx, hy)], 0.012), line([p1, p2], 0.007), line([(hx, hy), tip], 0.007))
    cv.shape(petals, '#4a4e58', bevel=0.004, shadow=0.3, outline=0.6, ow=0.006, gloss=0.4)
    cv.shape(ell(hx, hy, 0.075), rgrad(hx - 0.03, hy - 0.03, 0.1, '#c8ccd4', '#3a3e48'), bevel=0.02, gloss=0.6, grad=0)
    cv.glow(ell(hx, hy, 0.03), '#ffcf5a', 0.03, 0.8)
    for (tip, a) in tips:
        cyl_hab(cv, tip[0], tip[1], 0.07, 0.035, ang=-math.degrees(a), win=WARM, shade=0.3)
    # a dozen released habitats drifting away in an arc
    for k in range(9):
        t = k / 8.0
        x = 0.92 - t * 0.5 + 0.0
        y = 0.92 - 0.10 * math.sin(t * 3.0) - t * 0.04
        s = 0.06 - t * 0.03
        cv.shape(rot(rrect(x - s / 2, y - s * 0.22, x + s / 2, y + s * 0.22, s * 0.15), 25, x, y), '#fff4dc', bevel=0.006, gloss=0.6, shadow=0.15)
    return fin(cv, 'jade')


def liner(cv, cx, cy, s, ang, col=HW, win=WARM):
    """Winged passenger shuttle, nose along +x before rotation, long window row."""
    fus = union(rrect(cx - s * 0.5, cy - s * 0.08, cx + s * 0.32, cy + s * 0.08, s * 0.06),
                poly([(cx + s * 0.30, cy - s * 0.08), (cx + s * 0.52, cy + s * 0.01), (cx + s * 0.30, cy + s * 0.08)]))
    wing = poly([(cx - s * 0.40, cy + s * 0.02), (cx + s * 0.10, cy + s * 0.02), (cx - s * 0.26, cy + s * 0.24), (cx - s * 0.46, cy + s * 0.24)])
    fin_ = poly([(cx - s * 0.48, cy - s * 0.06), (cx - s * 0.32, cy - s * 0.06), (cx - s * 0.44, cy - s * 0.26), (cx - s * 0.52, cy - s * 0.26)])
    for m, c in ((fin_, col), (wing, darken(col, 0.15)), (fus, col)):
        cv.shape(rot(m, ang, cx, cy), c, bevel=s * 0.035, gloss=0.6)
    cv.flat(rot(fus * band(cy + s * 0.03, 2), ang, cx, cy), '#5a7aa8', 0.6)
    wm = Z()
    for k in range(10):
        wm = union(wm, rrect(cx - s * 0.38 + k * s * 0.065, cy - s * 0.035, cx - s * 0.34 + k * s * 0.065, cy + s * 0.005, s * 0.01))
    wm = rot(wm, ang, cx, cy)
    cv.glow(wm, win, 0.015, 0.5)
    cv.over('#fff0b0', wm)
    cv.over('#2a3a50', rot(poly([(cx + s * 0.32, cy - s * 0.07), (cx + s * 0.42, cy - s * 0.03), (cx + s * 0.32, cy - s * 0.02)]), ang, cx, cy) * 0.9)


@reg
def hz_emigrant_liner():
    cv = Canvas(7320)
    K.space(cv, '#060c1e', nstars=50)
    K.planet(cv, 0.0, 1.32, 0.62, 'earth', light=(0.3, -0.9))
    K.ring_station(cv, 0.80, 0.18, 0.22, tilt=-12)
    cx, cy, ang, s = 0.48, 0.52, 34, 0.56
    tx, ty = P(cx, cy, ang, -s * 0.52, 0)
    gbeam(cv, 0.02, 0.98, tx, ty, 0.006, 0.03, col='#bfe8ff', a=0.6, glow=0.03)
    cv.glow(ell(tx, ty, 0.03), '#9fe0ff', 0.04, 1.0)
    liner(cv, cx, cy, s, ang)
    return fin(cv, 'jade')


def transport(cv, cx, cy, s, ang, col=HW):
    """Wingless passenger transport, nose along +x before rotation, with a violet-white fusion exhaust behind."""
    ex, ey = P(cx, cy, ang, -s * 0.5, 0)
    tx, ty = P(cx, cy, ang, -s * 1.15, 0)
    gbeam(cv, ex, ey, tx, ty, s * 0.16, s * 0.02, col='#c8a0ff', a=0.8, glow=s * 0.12)
    cv.add('#ffffff', ell(ex, ey, s * 0.06, soft=2) * 0.9)
    hull = union(rrect(cx - s * 0.48, cy - s * 0.14, cx + s * 0.30, cy + s * 0.14, s * 0.06),
                 ell(cx + s * 0.30, cy, s * 0.20, s * 0.14))
    cv.shape(rot(rect(cx - s * 0.54, cy - s * 0.07, cx - s * 0.44, cy + s * 0.07), ang, cx, cy), '#4a5060', bevel=0.006)
    hm = rot(hull, ang, cx, cy)
    cv.shape(hm, col, bevel=s * 0.07, depth=1.4, gloss=0.6)
    dark = rect(cx - s, cy + s * 0.02, cx + s, cy + s) if math.cos(math.radians(ang)) >= 0 else rect(cx - s, cy - s, cx + s, cy - s * 0.02)
    cv.mul(rot(dark, ang, cx, cy) * hm, 0.4)
    wm = Z()
    for row in (-0.06, 0.02):
        for k in range(9):
            wm = union(wm, rect(cx - s * 0.36 + k * s * 0.07, cy + s * row - s * 0.017, cx - s * 0.325 + k * s * 0.07, cy + s * row + s * 0.017))
    wm = rot(wm, ang, cx, cy) * hm
    cv.glow(wm, WARM, 0.012, 0.5)
    cv.over('#fff0b0', wm)


@reg
def hz_exodus_fleet():
    cv = Canvas(7321)
    K.space(cv, '#0c1848', nstars=60)
    K.planet(cv, 0.84, 0.84, 0.08, 'earth')
    K.planet(cv, 0.70, 0.92, 0.025, 'moon')
    hl = Z()
    for (x, y) in ((0.14, 0.16), (0.19, 0.13), (0.17, 0.20), (0.23, 0.18), (0.12, 0.22)):
        hl = union(hl, ell(x, y, 0.008, soft=1.0))
    cv.glow(hl, '#ffe8a0', 0.03, 0.9)
    cv.add('#ffffff', hl)
    ang = 150
    transport(cv, 0.36, 0.28, 0.22, ang)
    transport(cv, 0.68, 0.40, 0.32, ang)
    transport(cv, 0.42, 0.66, 0.48, ang)
    return fin(cv, 'jade')


# ============================================================== OT habitat growth line + mirror / tether buildings
@reg
def hz_habitat_outpost():
    cv = Canvas(7322)
    K.space(cv, '#04050c', nstars=60)
    K.ring_station(cv, 0.80, 0.20, 0.17, tilt=-8)
    cv.mul(ell(0.80, 0.20, 0.12, 0.06, soft=4), 0.35)
    glint(cv, 0.17, 0.17, 0.07, '#fff4d0')
    cx, cy, ang = 0.50, 0.56, 12
    for (v, boom) in ((-1, -0.17), (1, 0.17)):
        bx, by = P(cx, cy, ang, 0.02, v * 0.08)
        mx, my = P(cx, cy, ang, -0.02, boom + v * 0.10)
        mirror(cv, mx, my, 0.24, 0.07, ang - v * 18, boom=(bx, by))
    cyl_hab(cv, cx, cy, 0.44, 0.19, ang=ang, dome=True, collar=True)
    tx, ty = P(cx, cy, ang, 0.30, 0)
    cv.shape(rot(rrect(tx - 0.03, ty - 0.025, tx + 0.03, ty + 0.025, 0.008), ang, tx, ty), '#c8ccd4', bevel=0.008, gloss=0.5, shadow=0.2)
    cv.glow(ell(*P(cx, cy, ang, 0.35, 0), 0.01), '#7fe0ff', 0.02, 0.9)
    return fin(cv, 'violet')


@reg
def hz_habitat_cluster():
    cv = Canvas(7323)
    K.space(cv, '#141448', nstars=60)
    glint(cv, 0.14, 0.14, 0.06, '#fff4d0')
    links = [[(0.24, 0.28), (0.50, 0.56)], [(0.76, 0.28), (0.50, 0.56)], [(0.24, 0.80), (0.50, 0.56)], [(0.80, 0.78), (0.50, 0.56)]]
    for pts in links:
        dots(cv, pts, '#ffe8a0', 0.005)
    # small members, each with its own mirror
    mirror(cv, 0.20, 0.16, 0.12, 0.04, -25, boom=(0.24, 0.26))
    cyl_hab(cv, 0.24, 0.30, 0.20, 0.09, ang=-20)
    mirror(cv, 0.88, 0.22, 0.04, 0.12, 15, boom=(0.80, 0.28))
    sphere_hab(cv, 0.74, 0.30, 0.085)
    mirror(cv, 0.14, 0.66, 0.10, 0.035, 30, boom=(0.22, 0.74))
    K.ring_station(cv, 0.24, 0.80, 0.20, tilt=12)
    mirror(cv, 0.90, 0.66, 0.035, 0.10, -20, boom=(0.82, 0.74))
    cyl_hab(cv, 0.78, 0.80, 0.18, 0.085, ang=25)
    # the long farm hull in the middle
    mirror(cv, 0.52, 0.40, 0.36, 0.06, 18, boom=(0.50, 0.52))
    cyl_hab(cv, 0.50, 0.58, 0.48, 0.15, ang=-8, farm=True)
    return fin(cv, 'violet')


@reg
def hz_habitat_archipelago():
    cv = Canvas(7324)
    K.space(cv, '#04060e', nstars=60)
    cv.add('#ffb050', np.clip(1 - np.sqrt((XN - 1.0) ** 2 + (YN - 0.90) ** 2) / 0.55, 0, 1) ** 2 * 0.9)
    cv.add('#fff4d0', ell(0.98, 0.90, 0.05, soft=3))
    pts = []
    s, x, y, h = 0.19, 0.20, 0.76, -8.0
    for i in range(14):
        pts.append((x, y, s))
        s2 = s * 0.83
        d = (s + s2) * 0.62
        x += math.cos(math.radians(h)) * d
        y += math.sin(math.radians(h)) * d
        h -= 15
        s = s2
    n = len(pts)
    dots(cv, [(p[0], p[1]) for p in pts], '#ffe8a0', 0.004, n=3)
    kinds = ['cyl', 'sphere', 'wheel']
    for i in range(n - 1, -1, -1):
        x, y, s = pts[i]
        k = kinds[i % 3]
        near = i < 3
        if k == 'cyl':
            if s > 0.06:
                mirror(cv, *P(x, y, -30, 0, -s * 0.62), s * 1.3, s * 0.22, -30 - 20)
            cyl_hab(cv, x, y, s * 1.6, s * 0.6, ang=-30, farm=near, win=WARM)
        elif k == 'sphere':
            sphere_hab(cv, x, y, s * 0.52, green=near)
        else:
            K.ring_station(cv, x, y, s * 1.35, tilt=-20)
            if near:
                cv.add('#7fd8ff', ell(x, y, s * 0.12, soft=2) * 0.7)
    return fin(cv, 'violet')


@reg
def hz_mirror_swarm():
    cv = Canvas(7325)
    K.space(cv, '#020308', nstars=40)
    cv.add('#ff8a2c', np.clip(1 - np.sqrt((XN + 0.05) ** 2 + (YN - 0.42) ** 2) / 0.75, 0, 1) ** 2 * 0.9)
    K.planet(cv, -0.05, 0.42, 0.30, 'sun')
    cv.add('#ffffff', ell(-0.05, 0.42, 0.22, soft=10) * 0.4)
    # pale converging beam towards the station
    bm = blur(poly([(0.56, 0.10), (0.72, 0.16), (0.86, 0.80), (0.80, 0.82), (0.42, 0.66)]), 0.03)
    w = np.clip((XN - 0.40) / 0.45, 0, 1)
    cv.add('#ffe8a0', bm * (0.2 + 0.5 * w))
    # ranks of sails, all tilted the same way, in a loose curtain
    sails = Z()
    for r_ in range(13):
        for c_ in range(6):
            if cv.rng.random() < 0.12:
                continue
            x = 0.36 + c_ * 0.05 + (r_ % 2) * 0.025 + (cv.rng.random() - 0.5) * 0.012 + r_ * 0.006
            y = 0.10 + r_ * 0.05 + (cv.rng.random() - 0.5) * 0.012
            s = 0.019
            sails = union(sails, poly([(x - s, y - s * 0.6), (x + s * 0.5, y - s), (x + s, y + s * 0.6), (x - s * 0.5, y + s)], soft=0.8))
    cv.shape(sails, agrad('#ffffff', '#8a9ab0', 30), bevel=0.003, gloss=0.8, shadow=0.15, outline=0.35, ow=0.004, grad=0)
    cv.add('#fff0c0', sails * 0.15)
    # station at the focus
    sx, sy = 0.84, 0.82
    cv.glow(ell(sx, sy, 0.04), '#ffe8a0', 0.05, 1.0)
    cv.shape(ell(sx, sy, 0.06, 0.035), '#c8ccd4', bevel=0.012, gloss=0.6)
    cv.shape(ell(sx - 0.01, sy - 0.006, 0.025, 0.015), '#fff4d0', bevel=0.006, gloss=0.8, shadow=0)
    return fin(cv, 'violet')


@reg
def hz_tether_commons():
    cv = Canvas(7326)
    K.space(cv, '#141448', nstars=60)
    hx, hy = 0.50, 0.50
    ends = []
    for i, a in enumerate((-60, 0, 60, 120, 180, 240)):
        r = math.radians(a)
        ends.append((hx + 0.35 * math.cos(r), hy + 0.33 * math.sin(r)))
    cab = Z()
    for (x, y) in ends:
        cab = union(cab, line([(hx, hy), (x, y)], 0.007))
    cv.shape(cab, '#d8e0ea', bevel=0, shadow=0.2, outline=0.45, ow=0.005, gloss=0)
    for k, i in enumerate((1, 4)):
        x, y = ends[i]
        t = 0.6 if k == 0 else 0.55
        px, py = hx + (x - hx) * t, hy + (y - hy) * t
        cv.shape(rrect(px - 0.025, py - 0.02, px + 0.025, py + 0.022, 0.006), '#e0a030', bevel=0.006, gloss=0.5, shadow=0.2)
        cv.add(WARM, rect(px - 0.015, py - 0.008, px + 0.015, py + 0.004) * 0.9)
    kinds = ['sphere', 'cyl', 'wheel', 'cyl', 'sphere', 'wheel']
    for (x, y), k in zip(ends, kinds):
        if k == 'sphere':
            sphere_hab(cv, x, y, 0.06)
        elif k == 'cyl':
            cyl_hab(cv, x, y, 0.15, 0.065, ang=-math.degrees(math.atan2(y - hy, x - hx)) + 90)
        else:
            K.ring_station(cv, x, y, 0.15, tilt=0)
    # drum hub with a glowing glass-roofed hall
    side = union(rect(hx - 0.16, hy - 0.02, hx + 0.16, hy + 0.08), ell(hx, hy + 0.08, 0.16, 0.06))
    cv.shape(side, hgrad('#d8dce4', '#5a606c', hx - 0.16, hx + 0.16), bevel=0.02, gloss=0.5, grad=0)
    lw = Z()
    for k in range(-5, 6):
        lw = union(lw, ell(hx + k * 0.027, hy + 0.05 + 0.03 * (1 - (k / 5.5) ** 2), 0.006, 0.01))
    cv.add(WARM, lw * side * 0.9)
    roof = ell(hx, hy - 0.02, 0.16, 0.06)
    cv.shape(roof, '#9aa0aa', bevel=0.01, gloss=0.4, shadow=0)
    gl = ell(hx, hy - 0.02, 0.135, 0.048)
    cv.glow(gl, '#ffb040', 0.05, 0.9)
    cv.over(rgrad(hx, hy - 0.02, 0.14, '#fff0b0', '#e88a20'), gl)
    mu = Z()
    for k in range(-3, 4):
        mu = union(mu, rect(hx + k * 0.035 - 0.003, hy - 0.08, hx + k * 0.035 + 0.003, hy + 0.04))
    cv.mul(union(mu, rect(hx - 0.2, hy - 0.023, hx + 0.2, hy - 0.017)) * gl, 0.45)
    return fin(cv, 'steel')


@reg
def hz_mirror_furnace_works():
    cv = Canvas(7327)
    K.space(cv, '#030308', nstars=40)
    for i in range(16):
        x, y = 0.12 + 0.30 * cv.rng.random(), 0.08 + 0.18 * cv.rng.random()
        cv.add('#e8eef8', rect(x - 0.006, y - 0.006, x + 0.006, y + 0.006, soft=1.0) * 0.8)
    fx, fy = 0.50, 0.58
    cone = blur(poly([(XMIN - 0.1, -0.05), (0.42, -0.05), (fx, fy)]), 0.02)
    cv.add(vgrad('#fff4c8', '#fffbe8', 0, fy), cone * (0.25 + 0.35 * np.clip(YN / fy, 0, 1)))
    # open lattice frame round the focus (back part)
    back = union(line([(0.34, 0.36), (0.80, 0.36)], 0.012), line([(0.34, 0.36), (0.34, 0.80)], 0.012),
                 line([(0.34, 0.80), (0.80, 0.80)], 0.012), line([(0.80, 0.36), (0.80, 0.80)], 0.012),
                 line([(0.34, 0.36), (0.57, 0.58)], 0.006), line([(0.80, 0.36), (0.57, 0.58)], 0.006))
    cv.shape(back, '#8a929e', bevel=0.003, shadow=0.2, outline=0.45, ow=0.005)
    # rock on a boom, melting where it meets the focus
    cv.shape(line([(1.1, 0.72), (0.70, 0.60)], 0.026), '#7a828e', bevel=0.008, shadow=0.3)
    rk = union(ell(0.64, 0.58, 0.14, 0.12), ell(0.71, 0.50, 0.08, 0.07), ell(0.59, 0.67, 0.07, 0.05))
    cv.shape(rk, rgrad(0.58, 0.50, 0.22, '#6a5e52', '#1e1a16'), bevel=0.035, gloss=0.2, grad=0)
    melt = rk * ell(fx + 0.02, fy, 0.10, 0.11, soft=6)
    cv.add('#ff7a1c', melt * 1.0)
    cv.add('#ffd070', melt * ell(fx + 0.02, fy, 0.04, soft=4) * 0.9)
    cv.glow(ell(fx, fy, 0.02), '#ffffff', 0.06, 1.0)
    cv.add('#ffffff', ell(fx, fy, 0.025, soft=2))
    glint(cv, fx, fy, 0.08, '#ffffff')
    # front part of the frame
    front = union(line([(0.24, 0.46), (0.70, 0.46)], 0.014), line([(0.24, 0.46), (0.24, 0.90)], 0.014),
                  line([(0.24, 0.90), (0.70, 0.90)], 0.014), line([(0.34, 0.36), (0.24, 0.46)], 0.010),
                  line([(0.34, 0.80), (0.24, 0.90)], 0.010), line([(0.80, 0.80), (0.70, 0.90)], 0.010))
    cv.shape(front, '#b8c0cc', bevel=0.004, shadow=0.3, outline=0.5, ow=0.006, gloss=0.4)
    # rack of ingots
    for k, (x, y) in enumerate(((0.10, 0.84), (0.18, 0.84), (0.14, 0.79))):
        ing = poly([(x - 0.035, y + 0.02), (x - 0.025, y - 0.02), (x + 0.025, y - 0.02), (x + 0.035, y + 0.02)])
        cv.shape(ing, hgrad('#ffffff', '#8a96a8', x - 0.035, x + 0.035), bevel=0.008, gloss=0.9, shadow=0.3, grad=0)
    return fin(cv, 'steel')
