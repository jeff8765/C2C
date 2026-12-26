"""Round 11 "Grandeur" - unit buttons of batch UR (ships and aircraft of all ages, 32 units).

    python icons_r11_ur.py [ids] [--procs 4]      -> art/out/r11_ur/icon, big, sheets, lint

Painter r11-art-u2.  This module also holds the craft motifs that icons_r11_ud / _ue / _jc import (hull in side
view, superstructure blocks, sail rigs, funnels, gun mounts, oblique deck views, planforms, missiles, trails).
Kit candidates: hull() + box() + rig() (any ship of any age in a few lines), oblique() (a ship / runway seen from
above at a slant), plan() (an aircraft planform from unit points).
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)

NAVY, HAZE, DKGREY = '#6e7884', '#9aa3ad', '#4a5058'


# ===================================================================================== motifs: ships in side view
def hull(cv, xs, xb, wl, fb, col, bow='raked', stern='transom', sheer=0.0, deck_w=0.0, deckc=None, boot=None, keel=0.012,
         grad=True, sh=0.25):
    """A hull in side view from stern x xs to bow x xb (either direction) on waterline wl, freeboard fb.
    bow: raked | clipper | plumb | tumble (wave-piercing, sides lean in) | ram | spoon;  stern: transom | round | high.
    sheer = rise of the deck at both ends; deck_w > 0 shows the deck as a strip seen from a little above.
    Returns H with X(t), Y(t) (deck line, t 0 stern .. 1 bow), d, L, wl, dw (deck strip width)."""
    d = 1 if xb > xs else -1
    L = abs(xb - xs)

    def X(t):
        return xs + (xb - xs) * t

    def Y(t):
        return wl - fb - sheer * ((2 * t - 1) ** 2) * (1.0 if t > 0.5 else 0.7)
    bd, bw = {'raked': (0.035, -0.02), 'clipper': (0.07, -0.03), 'plumb': (0.0, 0.0), 'tumble': (-0.05, 0.025),
              'ram': (-0.01, 0.06), 'spoon': (0.05, -0.05)}[bow]
    sd, sw = {'transom': (0.0, 0.02), 'round': (-0.02, 0.05), 'high': (-0.03, 0.06)}[stern]
    top = [(X(t), Y(t)) for t in np.linspace(0, 1, 14)]
    top[-1] = (X(1) + d * bd * L, Y(1))
    top[0] = (X(0) + d * sd * L, Y(0))
    if bow == 'clipper':
        stem = bez(top[-1], (X(1) + d * 0.0 * L, wl - fb * 0.2), (X(1) + d * bw * L, wl + keel), 6)
    else:
        stem = [top[-1], (X(1) + d * bw * L, wl + keel)]
    pts = top + stem[1:] + [(X(0) + d * sw * L, wl + keel)]
    m = poly(pts)
    S(cv, m, vgrad(lighten(col, 0.18), darken(col, 0.28), wl - fb - sheer, wl + keel) if grad else col, bv=0.01, gl=0.35, sh=sh)
    if boot:
        D(cv, m * band(wl - fb * 0.18, wl + 0.05), boot, ol=0.2)
    dw = deck_w
    if dw:
        def w_(t):
            return dw * min(1.0, ((1 - t) / 0.28)) ** 0.8 * min(1.0, 0.55 + t * 2)
        up = [(X(t) + (d * bd * L if t == 1 else 0), Y(t) - w_(t)) for t in np.linspace(0, 1, 14)]
        S(cv, poly(top + up[::-1]), deckc or lighten(col, 0.3), bv=0.004, gl=0.2, sh=0, ol=0.45)
    return dict(X=X, Y=Y, d=d, L=L, wl=wl, fb=fb, dw=dw, m=m, xs=xs, xb=xb)


def at(H, t, up=0.0, mid=0.5):
    """the point on the deck at t (mid = how far across the deck strip: 0 near edge .. 1 far edge), raised by up"""
    return H['X'](t), H['Y'](t) - H['dw'] * mid * min(1.0, ((1 - t) / 0.28)) ** 0.8 - up


def box(cv, H, t0, t1, h, col, base_up=0.0, rake_f=0.0, rake_b=0.0, win=None, wrows=1, mid=0.5, gl=0.3, ol=0.55):
    """A deck house on the deck from t0 to t1, h high; rake_f / rake_b slant its bow / stern faces. Returns top y."""
    x0, y0 = at(H, t0, base_up, mid)
    x1, y1 = at(H, t1, base_up, mid)
    yb = max(y0, y1) + 0.004
    d = H['d']
    yt = min(y0, y1) - h
    pts = [(x0, yb), (x1, yb), (x1 - d * rake_f * h, yt), (x0 + d * rake_b * h, yt)]
    S(cv, poly(pts), vgrad(lighten(col, 0.12), darken(col, 0.12), yt, yb), bv=0.006, gl=gl, sh=0.2, ol=ol)
    if win:
        for r in range(wrows):
            wy = yt + h * (0.22 + 0.32 * r)
            a, b = sorted((x0 + d * (rake_b * h + 0.01), x1 - d * (rake_f * h + 0.01)))
            D(cv, rect(a, wy, b, wy + max(0.012, h * 0.16)), win, ol=0.2)
    return yt


def funnel(cv, x, yb, h, w, col='#1e1e22', rake=0.0, cap='#1a1a1a', band_=None, smoke=None, d=1):
    """A funnel standing at (x, yb); rake leans it aft (toward -d); smoke = colour of a trailing plume."""
    tx = x - d * rake * h
    m = poly([(x - w / 2, yb), (x + w / 2, yb), (tx + w / 2, yb - h), (tx - w / 2, yb - h)])
    S(cv, m, col, bv=0.006, gl=0.45, sh=0.25)
    if band_:
        D(cv, m * band(yb - h * 0.75, yb - h * 0.55), band_, ol=0.2)
    if cap:
        D(cv, m * band(yb - h - 0.01, yb - h * 0.88), cap, ol=0.2)
    if smoke:
        sx, sy = tx, yb - h
        pts = [(sx, sy), (sx - d * 0.08, sy - 0.05), (sx - d * 0.2, sy - 0.07), (sx - d * 0.36, sy - 0.06)]
        cv.over(smoke, blur(taper(pts, 0.035, 0.09), 0.012) * 0.75)
        cv.over(lighten(smoke, 0.25), blur(taper(pts[:3], 0.02, 0.05), 0.01) * 0.4)
    return tx, yb - h


def mast(cv, x, yb, yt, lean=0.0, col='#5a3a1a', w=None):
    """a mast from (x, yb) up to yt, leaning lean x per unit height; returns f(y) -> x on the mast"""
    thin(cv, line([(x, yb), (x + lean * (yb - yt), yt)], w or mw(0.011, 0.004)), col)
    return lambda y: x + lean * (yb - y)


def sq_sail(cv, mx, yt, yb, wt, wb, col='#f2ead6', belly=0.025, ol=0.5):
    """a square sail hanging from a yard at yt to yb, mx(y) = mast x; the foot bellies out by belly"""
    xt, xb_ = mx(yt), mx(yb)
    pts = [(xt - wt, yt), (xt + wt, yt), (xb_ + wb, yb)] + [(xb_ + wb * (1 - 2 * k / 6.0), yb + belly * math.sin(math.pi * k / 6.0)) for k in range(1, 6)] + [(xb_ - wb, yb)]
    m = poly(pts)
    S(cv, m, vgrad(lighten(col, 0.06), darken(col, 0.16), yt, yb + belly), bv=0.012, gl=0.3, sh=0.18, ol=ol)
    thin(cv, line([(xt - wt * 1.08, yt), (xt + wt * 1.08, yt)], mw(0.008, 0.003)), '#4a3020', sh=0.1)
    return m


def furled(cv, mx, y, w, col='#e8e0cc'):
    """a yard with its sail furled on it"""
    x = mx(y)
    thin(cv, line([(x - w, y), (x + w, y)], mw(0.008, 0.003)), '#3a2a1a', sh=0.1)
    thin(cv, line([(x - w * 0.9, y - 0.006), (x + w * 0.9, y - 0.006)], mw(0.012, 0.005)), col, sh=0.1, ol=0.4)


def rig(cv, H, masts, kind='full', sail='#f2ead6', lean=0.0, bowsprit=True, jib=True, belly=0.03, mastc='#5a3a1a'):
    """Square rig on masts [(t, height, half-width of the course), ...]: kind full (three sails a mast) | furled | bare."""
    d = H['d']
    tops = []
    for t, h, w in masts:
        x, yb = at(H, t)
        yt = yb - h
        mx = mast(cv, x, yb, yt, lean, mastc)
        tops.append((mx(yt), yt))
        levels = [(0.97, 0.69, 0.42), (0.69, 0.43, 0.72), (0.43, 0.20, 1.0)]   # (top, bottom, width factor) from the top
        for k, (a, b, f) in enumerate(levels):
            y0, y1 = yb - h * a, yb - h * b
            if kind == 'full':
                sq_sail(cv, mx, y0, y1, w * f * 0.86, w * f, sail, belly * (0.6 + 0.4 * f))
            elif kind == 'furled':
                furled(cv, mx, y0, w * f * 0.95)
            else:
                thin(cv, line([(mx(y0) - w * f * 0.9, y0), (mx(y0) + w * f * 0.9, y0)], mw(0.007, 0.003)), '#3a2a1a', sh=0.1)
    bx, by = at(H, 1.0)
    bx += d * H['L'] * 0.035
    tip = (bx + d * H['L'] * 0.16, by - H['L'] * 0.07)
    if bowsprit:
        thin(cv, line([(bx, by), tip], mw(0.01, 0.004)), mastc)
    if jib and tops:
        fx, fy = tops[-1]
        m = poly([(fx + d * 0.006, fy + 0.03), tip, (fx + d * 0.01, by - 0.06)])
        S(cv, m, sail, bv=0.008, gl=0.3, sh=0.15, ol=0.5)
    # stays
    segs = []
    for (x0, y0), (x1, y1) in zip(tops[:-1], tops[1:]):
        segs.append(((x0, y0), (x1, y1)))
    if tops:
        segs.append(((tops[0][0], tops[0][1]), at(H, 0.02)))
    rigging(cv, segs, '#2a2018', mw(0.005, 0.002), 0.6)
    return tops


def ports(cv, H, off, t0, t1, n, size=0.018, col='#141414', strake=None, sw=0.03):
    """a row of gun ports off below the deck line (optionally on a painted strake of width sw)"""
    if strake:
        pts = [(H['X'](t), H['Y'](t) + off - sw / 2) for t in np.linspace(t0 - 0.03, t1 + 0.03, 10)]
        pts += [(H['X'](t), H['Y'](t) + off + sw / 2) for t in np.linspace(t1 + 0.03, t0 - 0.03, 10)]
        D(cv, poly(pts) * H['m'], strake, ol=0.25)
    rs = []
    for t in np.linspace(t0, t1, n):
        x, y = H['X'](t), H['Y'](t) + off
        rs.append((x - size / 2, y - size / 2, x + size / 2, y + size / 2))
    D(cv, rects(rs), col, ol=0.15)


def gun(cv, x, yb, w, h, blen, d=1, col=HAZE, ang=4, bw=None, n=1):
    """a gun house standing at (x, yb) with barrels pointing toward d, elevated ang degrees"""
    a = math.radians(ang)
    bw = bw or max(mw(0.012, 0.005), h * 0.22)
    for k in range(n):
        y0 = yb - h * (0.55 + 0.25 * (k - (n - 1) / 2.0))
        x0 = x + d * w * 0.3
        S(cv, line([(x0, y0), (x0 + d * blen * math.cos(a), y0 - blen * math.sin(a))], bw), darken(col, 0.15), bv=0.004, gl=0.5, sh=0.15)
    S(cv, union(rrect(x - w / 2, yb - h, x + w / 2, yb, h * 0.3), rect(x - w / 2, yb - h * 0.5, x + w / 2, yb)), col, bv=0.008, gl=0.5, sh=0.2)


def foam(cv, H, bow=0.6, wake=0.5):
    """white water along the waterline, a bow wave and a wake astern"""
    d, wl, L = H['d'], H['wl'], H['L']
    xs, xb = H['xs'], H['xb']
    a, b = sorted((xs, xb))
    cv.over('#ffffff', blur(rect(a, wl - 0.004, b, wl + 0.008), 0.006) * 0.55)
    if bow:
        bx = xb + d * 0.02
        cv.over('#ffffff', blur(poly([(bx, wl - 0.04 * bow), (bx + d * 0.03, wl + 0.01), (bx - d * L * 0.25, wl + 0.02), (bx - d * L * 0.2, wl - 0.005)]), 0.01) * 0.8)
    if wake:
        sx = xs
        cv.over('#ffffff', blur(poly([(sx, wl - 0.005), (sx - d * 0.25, wl + 0.012), (sx - d * 0.25, wl + 0.03), (sx, wl + 0.015)]), 0.012) * 0.6 * wake)


def trail(cv, pts, w0, w1, col='#f4f4f2', a=0.85, b=0.01):
    """a smoke / vapour trail along pts, w0 wide at the start"""
    cv.over(col, blur(taper(pts, w0, w1), b) * a)


def missile(cv, x, y, L, ang, col='#e8e8e4', nose=None, fins=True, flame=True, w=None):
    """a missile centred (x, y), length L, pointing ang degrees (CCW from +x)"""
    w = w or max(mw(0.026, 0.01), L * 0.11)
    a = math.radians(ang)
    ux, uy = math.cos(a), -math.sin(a)
    tail = (x - ux * L / 2, y - uy * L / 2)
    head = (x + ux * L / 2, y + uy * L / 2)
    if flame:
        fx, fy = tail[0] - ux * L * 0.18, tail[1] - uy * L * 0.18
        cv.glow(ell(tail[0], tail[1], w * 0.7), '#ffb040', w * 1.6, 1.0)
        cv.over('#fff0b0', line([tail, (fx, fy)], w * 0.6))
    S(cv, line([tail, head], w), col, bv=w * 0.3, gl=0.6, sh=0.2, ol=0.55)
    if nose:
        D(cv, line([(head[0] - ux * L * 0.12, head[1] - uy * L * 0.12), head], w), nose)
    if fins:
        px, py = -uy, ux
        for k in (-1, 1):
            S(cv, poly([(tail[0] + ux * L * 0.2, tail[1] + uy * L * 0.2), (tail[0] + px * k * w * 1.4, tail[1] + py * k * w * 1.4), tail]), darken(col, 0.2), bv=0.003, gl=0.3, sh=0, ol=0.5)


def heads(cv, pts, s, col='#2a2420', hat=None, spear=None):
    """small crew silhouettes (head and shoulders) standing on deck points"""
    for i, (x, y) in enumerate(pts):
        S(cv, union(ell(x, y - s * 0.55, s * 0.18, s * 0.2), rrect(x - s * 0.22, y - s * 0.38, x + s * 0.22, y + 0.005, s * 0.08)), col, bv=0.003, gl=0.2, sh=0.1, ol=0.5)
        if hat:
            S(cv, poly([(x - s * 0.32, y - s * 0.6), (x, y - s * 0.9), (x + s * 0.32, y - s * 0.6)]), hat, bv=0.003, gl=0.3, sh=0, ol=0.5)
        if spear and i % 2 == 0:
            thin(cv, line([(x + s * 0.2, y - s * 0.1), (x + s * 0.3, y - s * 1.6)], mw(0.007, 0.003)), spear, sh=0)


def lattice(cv, x0, y0, x1, y1, w, col='#8a9098', n=6):
    """a tapering lattice tower from base (x0, y0) .. (x1, y0) to the top y1 of half-width w at x centre"""
    cx = (x0 + x1) / 2
    lb, rb = (x0, y0), (x1, y0)
    lt, rt = (cx - w, y1), (cx + w, y1)
    segs = [(lb, lt), (rb, rt)]
    for k in range(n):
        ta, tb = k / float(n), (k + 1) / float(n)
        pa = (lb[0] + (lt[0] - lb[0]) * ta, lb[1] + (lt[1] - lb[1]) * ta)
        pb = (rb[0] + (rt[0] - rb[0]) * tb, rb[1] + (rt[1] - rb[1]) * tb)
        qa = (rb[0] + (rt[0] - rb[0]) * ta, rb[1] + (rt[1] - rb[1]) * ta)
        segs += [(pa, pb), (pa, qa)]
    thin(cv, lines(segs, mw(0.008, 0.003)), col, sh=0.15)


def kingpost(cv, x, yb, h, w, col='#d8d8d0', boom=None, d=1):
    """a cargo kingpost / gantry frame; boom = length of a raised derrick boom"""
    thin(cv, lines([((x - w, yb), (x - w, yb - h)), ((x + w, yb), (x + w, yb - h)), ((x - w * 1.3, yb - h), (x + w * 1.3, yb - h))], mw(0.012, 0.005)), col, sh=0.2)
    if boom:
        thin(cv, line([(x, yb - h * 0.2), (x + d * boom * 0.8, yb - h * 0.2 - boom * 0.6)], mw(0.01, 0.004)), col, sh=0.2)
        rigging(cv, [((x, yb - h), (x + d * boom * 0.8, yb - h * 0.2 - boom * 0.6))], '#2a2a2a', mw(0.005, 0.002), 0.6)


def farshore(cv, y, col, x0, x1, h=0.04):
    """a low far shore on the horizon y between x0 and x1"""
    xs = np.linspace(x0, x1, 30)
    pts = [(x, y - h * (0.55 + 0.3 * math.sin(x * 7.3) + 0.15 * math.sin(x * 19.0)) * min(1.0, (x - x0) / 0.08, (x1 - x) / 0.08 if x1 < XMAX else 1.0)) for x in xs]
    m = poly(pts + [(x1, y + 0.006), (x0, y + 0.006)])
    cv.over(vgrad(lighten(col, 0.08), darken(col, 0.2), y - h, y), m)


# ===================================================================================== motifs: oblique views from above
def oblique(heading, e=0.45, kz=0.85):
    """projection for a scene seen from above at a slant: P(c, u, v, z) with u along the heading (deg on the sea),
    v to its left, z up; the ground plane is squashed vertically by e"""
    h = math.radians(heading)
    ax, ay = math.cos(h), -e * math.sin(h)
    lx, ly = -math.sin(h), -e * math.cos(h)

    def P(c, u, v, z=0.0):
        return (c[0] + u * ax + v * lx, c[1] + u * ay + v * ly - z * kz)
    return P


def plan_hull(cv, P, c, L, W, fb, side, deckc, bowf=0.3, sternf=0.06, n=10, sh=0.35):
    """a hull seen from above at a slant: L long, W wide, freeboard fb; returns the deck outline function"""
    def outline(z):
        pts = []
        for k in range(n + 1):                                   # starboard side, stern to bow
            u = -L / 2 + L * k / n
            f = 1.0 if u < L / 2 - L * bowf else max(0.0, (L / 2 - u) / (L * bowf)) ** 0.6
            g = 1.0 if u > -L / 2 + L * sternf else 0.85
            pts.append(P(c, u, -W / 2 * f * g, z))
        for k in range(n, -1, -1):
            u = -L / 2 + L * k / n
            f = 1.0 if u < L / 2 - L * bowf else max(0.0, (L / 2 - u) / (L * bowf)) ** 0.6
            g = 1.0 if u > -L / 2 + L * sternf else 0.85
            pts.append(P(c, u, W / 2 * f * g, z))
        return pts
    lo, hi = outline(0.0), outline(fb)
    m = union(poly(lo), poly(hi), *[poly([lo[i], lo[i + 1], hi[i + 1], hi[i]]) for i in range(len(lo) - 1)])
    S(cv, m, side, bv=0.008, gl=0.3, sh=sh)
    dm = poly(hi)
    S(cv, dm, deckc, bv=0.006, gl=0.25, sh=0, ol=0.45)
    return dm


def plan_box(cv, P, c, u0, u1, v0, v1, z0, z1, col, top=None):
    """a block standing on the deck (u0..u1 along, v0..v1 across, z0..z1 up): near faces + top"""
    corners = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    lo = [P(c, u, v, z0) for u, v in corners]
    hi = [P(c, u, v, z1) for u, v in corners]
    m = union(poly(lo), poly(hi), *[poly([lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]]) for i in range(4)])
    S(cv, m, darken(col, 0.12), bv=0.004, gl=0.3, sh=0.25)
    D(cv, poly(hi), top or lighten(col, 0.12), ol=0.3)
    return hi


# ===================================================================================== motifs: aircraft
def plan(cv, pts, cx, cy, s, ang, col, sh=0.35, gl=0.5, bv=None, ol=0.55):
    """a planform from unit points (nose at +x), scaled s, turned ang deg CCW; returns its mask"""
    m = poly(tp(pts, cx, cy, s, ang))
    S(cv, m, col, bv=bv if bv is not None else max(0.006, s * 0.025), gl=gl, sh=sh, ol=ol)
    return m


def cloudbank(cv, y, col='#ffffff', amp=0.03, shade='#c8d4e4'):
    """a bank of cloud tops filling the picture below y"""
    rng = cv.rng
    m = Z()
    x = XMIN - 0.05
    while x < XMAX + 0.05:
        r = 0.05 + 0.06 * rng.random()
        m = union(m, ell(x, y + amp * rng.random(), r, r * 0.6))
        x += r * 1.2
    m = union(m, band(y + 0.03, 1.05))
    cv.over(vgrad(col, shade, y - 0.05, 1.0), m)
    cv.add('#ffffff', blur(m * band(y - 0.06, y + 0.02), 0.01) * 0.25)


# ===================================================================================== UR scenes
@unit('sea', 'ancient', tod='noon', water='#1e4f8a', clouds=0.2)
def hz_pentekonter(cv):
    oars = [((x, 0.735), (x - 0.05, 0.835)) for x in np.linspace(0.17, 0.80, 13)]
    thin(cv, lines(oars, mw(0.01, 0.004)), '#c8a060', sh=0.1)                     # far-side blades show below
    H = hull(cv, 0.12, 0.86, 0.765, 0.055, '#221c1a', bow='ram', stern='round', sheer=0.012)
    S(cv, poly([(0.84, 0.735), (0.975, 0.758), (0.84, 0.782)]), '#c8964a', bv=0.006, gl=0.8, sh=0.2)   # bronze ram
    thin(cv, line(bez((0.10, 0.70), (0.03, 0.60), (0.10, 0.52), 10), mw(0.024, 0.01)), '#221c1a', sh=0.2)   # curled stern post
    thin(cv, line([(0.855, 0.705), (0.885, 0.64)], mw(0.02, 0.008)), '#221c1a', sh=0.2)
    D(cv, union(*[poly([(H['X'](t), H['Y'](t) + 0.002), (H['X'](t + 0.08), H['Y'](t + 0.08) + 0.002), (H['X'](t + 0.08), H['Y'](t + 0.08) + 0.014), (H['X'](t), H['Y'](t) + 0.014)]) for t in np.arange(0.04, 0.96, 0.08)]), '#b0402a', ol=0.2)
    S(cv, ell(0.80, 0.733, 0.022, 0.014), '#f2eee4', bv=0.004, gl=0.4, sh=0, ol=0.6)            # the painted eye
    D(cv, ell(0.806, 0.733, 0.009), '#1a1a1a')
    mx = mast(cv, 0.48, 0.71, 0.20)
    sq_sail(cv, mx, 0.245, 0.56, 0.19, 0.17, '#ecdcb4', 0.03)
    cv.over('#b0402a', union(rect(0.30, 0.245, 0.66, 0.27), rect(0.30, 0.47, 0.66, 0.50)) * 0.85 * ell(0.48, 0.40, 0.19, 0.2))
    thin(cv, lines(oars, mw(0.011, 0.004)), '#d8b070', sh=0.15)


@unit('underwater', 'classical')
def hz_urinatores(cv):
    cv.over('#3a9a7a', band(-1, 2) * 0.35)                                           # clear green coastal water
    cv.over('#d8c08a', blur(union(ell(0.6, 1.0, 0.6, 0.12), band(0.92, 1.1)), 0.02) * 0.9)   # sand
    for r in range(7):                                                                 # the harbour mole, cut blocks
        for c in range(2):
            x0 = 0.02 + c * 0.11 + (0.055 if r % 2 else 0)
            y0 = 0.30 + r * 0.088
            S(cv, rrect(x0, y0, min(x0 + 0.105, 0.26), y0 + 0.082, 0.01), '#9aa088' if (r + c) % 2 else '#8a927a', bv=0.01, gl=0.2, sh=0.25, ol=0.45)
    cv.over('#cfeee4', band(-1, 0.07) * 0.5)                                            # the bright surface
    S(cv, poly([(0.42, 0.02), (0.96, 0.02), (0.90, 0.09), (0.50, 0.09)]), '#3a2a1e', bv=0.008, gl=0.2, sh=0.2)   # the boat's hull overhead
    thin(cv, lines([((0.56, 0.06), (0.50, 0.16)), ((0.82, 0.06), (0.90, 0.16))], mw(0.01, 0.004)), '#3a2a1e', sh=0)
    thin(cv, line(bez((0.70, 0.08), (0.76, 0.24), (0.66, 0.43), 12), mw(0.01, 0.004)), '#e8d8a0', sh=0.1)   # the rope
    S(cv, union(ell(0.40, 0.86, 0.09, 0.045), poly([(0.30, 0.85), (0.24, 0.84), (0.24, 0.875), (0.31, 0.875)])), vgrad('#d07a48', '#8a3a1e', 0.81, 0.91), bv=0.02, gl=0.4, sh=0.3)   # amphora
    S(cv, poly([(0.48, 0.85), (0.53, 0.86), (0.48, 0.87)]), '#a04a28', bv=0.004, sh=0.1)
    pose = dict(h=(0.36, 0.30), n=(0.26, 0.36), p=(0.0, 0.56), l1=[(-0.18, 0.66), (-0.36, 0.80)], l2=[(-0.16, 0.58), (-0.36, 0.66)],
                a1=[(0.40, 0.26), (0.50, 0.14)], a2=[(0.34, 0.34), (0.46, 0.24)])
    person(cv, 0.68, 0.86, 0.62, d=-1, pose=pose, coat=SKINS[2], legs=SKINS[2], skin=SKINS[2], head='hair', belt='#f0e8d0', wang=0)
    for x, y, r in ((0.52, 0.40, 0.012), (0.55, 0.33, 0.009), (0.53, 0.26, 0.007)):
        cv.add('#e0fff8', ring(x, y, r, r, mw(0.005, 0.002)) * 0.7)


@unit('sea', 'classical', tod='dusk', water='#2a4a7a', clouds=0.15)
def hz_waa_kaulua(cv):
    K.stars(cv, 25, region=lambda x, y: y < 0.30)
    wood, dk = '#8a5a34', '#3a2414'

    def canoe(x0, x1, wl, h):
        m = poly([(x0 - 0.04, wl - h * 2.4), (x0 + 0.01, wl - h * 2.3), (x0 + 0.08, wl - h), (x1 - 0.08, wl - h), (x1 - 0.01, wl - h * 2.5), (x1 + 0.04, wl - h * 2.6),
                  (x1 - 0.03, wl + 0.015), (x0 + 0.04, wl + 0.015)])
        S(cv, m, vgrad(lighten(wood, 0.3), dk, wl - h * 2.4, wl + 0.015), bv=0.014, gl=0.4, sh=0.3)
        D(cv, m * band(wl - h * 1.0, wl - h * 0.6), '#d8b070', ol=0.1)
    canoe(0.28, 0.94, 0.665, 0.04)                                                      # far hull
    S(cv, poly([(0.18, 0.75), (0.80, 0.75), (0.86, 0.66), (0.32, 0.655)]), '#a8844e', bv=0.006, gl=0.2, sh=0.2)   # the deck between
    cv.over('#5a4028', lines([((0.22 + 0.1 * k, 0.75), (0.36 + 0.085 * k, 0.655)) for k in range(6)], mw(0.008, 0.003)) * 0.7)
    S(cv, poly([(0.44, 0.71), (0.52, 0.63), (0.60, 0.71)]), '#d8b070', bv=0.008, gl=0.3, sh=0.25)     # the deck hut
    for mx_, yb, h, wl_, wr in ((0.36, 0.71, 0.50, 0.17, 0.08), (0.66, 0.70, 0.42, 0.14, 0.07)):
        tip_l, tip_r = (mx_ - wl_, yb - h), (mx_ + wr, yb - h * 0.92)
        sail_m = poly([(mx_, yb - 0.02), tip_l] + [(tip_l[0] + (tip_r[0] - tip_l[0]) * k / 6.0, tip_l[1] + (tip_r[1] - tip_l[1]) * k / 6.0 + 0.06 * math.sin(math.pi * k / 6.0)) for k in range(1, 6)] + [tip_r])
        S(cv, sail_m, vgrad('#d8483a', '#8a1e1a', yb - h, yb), bv=0.012, gl=0.3, sh=0.25)
        thin(cv, union(line([(mx_, yb - 0.02), tip_l], mw(0.01, 0.004)), line([(mx_, yb - 0.02), tip_r], mw(0.01, 0.004))), '#3a2216', sh=0.1)
    canoe(0.05, 0.85, 0.84, 0.05)                                                       # near hull
    cv.over('#ffffff', blur(rect(0.08, 0.85, 0.84, 0.865), 0.006) * 0.45)


@unit('sea', 'medieval', tod='day', water='#4a6a62', clouds=0.2)
def hz_wokou_raiders(cv):
    farshore(cv, 0.62, '#6a7a5a', 0.56, XMAX, 0.05)
    for x in (0.70, 0.80, 0.90):
        house(cv, x, 0.625, 0.07, 0.03, wall='#8a7a62', roof='gable', roofc='#4a3a2a', rh=0.02, windows='none', door=False)
    for x, h in ((0.76, 0.40), (0.90, 0.34)):                                           # the burning village behind
        cv.glow(ell(x, 0.60, 0.04, 0.02), '#ff8a30', 0.04, 1.0)
        trail(cv, [(x, 0.60), (x - 0.02, 0.60 - h * 0.5), (x - 0.10, 0.60 - h)], 0.05, 0.14, '#5a5650', 0.85, 0.02)
    H = hull(cv, 0.84, 0.12, 0.82, 0.07, '#5a3a22', bow='plumb', stern='high', sheer=0.03)
    S(cv, poly([(0.88, 0.60), (0.70, 0.62), (0.70, 0.76), (0.86, 0.77)]), '#6a4428', bv=0.008, gl=0.3, sh=0.25)   # high stern castle
    D(cv, rect(0.73, 0.65, 0.84, 0.68), '#a8402a')
    for x, yt, w in ((0.54, 0.18, 0.13), (0.33, 0.28, 0.10), (0.16, 0.42, 0.06)):
        thin(cv, line([(x, 0.76), (x, yt - 0.02)], mw(0.01, 0.004)), '#3a2a1a')
        sm = poly([(x - w * 0.9, yt), (x + w * 0.5, yt - 0.01), (x + w * 0.75, 0.68), (x - w * 1.1, 0.70)])
        S(cv, sm, vgrad('#a8784a', '#6a4426', yt, 0.70), bv=0.01, gl=0.25, sh=0.25)
        cv.over('#3a2414', lines([((x - w * 1.1, yt + k * (0.70 - yt) / 5.0), (x + w * 0.8, yt - 0.01 + k * (0.69 - yt) / 5.0)) for k in range(1, 5)], mw(0.008, 0.003)) * sm * 0.9)
    heads(cv, [(0.26, 0.75), (0.42, 0.75), (0.50, 0.75), (0.62, 0.75)], 0.07, '#2a2420', hat='#b8a070', spear='#c8ccd2')
    foam(cv, H, bow=0.5, wake=0.4)


@unit('sea', 'renaissance', tod='day', water='#2a5a8a', clouds=0.4)
def hz_heavy_frigate(cv):
    H = hull(cv, 0.10, 0.80, 0.80, 0.075, '#1a1a1e', bow='raked', stern='transom', sheer=0.02)
    ports(cv, H, 0.03, 0.10, 0.88, 11, 0.016, '#141414', strake='#efeae0', sw=0.026)
    rig(cv, H, [(0.20, 0.50, 0.075), (0.48, 0.62, 0.10), (0.76, 0.56, 0.09)], 'full', '#f6f2e6', lean=0.10, belly=0.035)
    foam(cv, H, bow=0.8, wake=0.6)


@unit('sea', 'industrial', tod='day', water='#4a6a8a', clouds=0.5)
def hz_screw_ship_of_the_line(cv):
    H = hull(cv, 0.08, 0.84, 0.82, 0.12, '#1c1c20', bow='raked', stern='round', sheer=0.015)
    for off in (0.035, 0.08):
        ports(cv, H, off, 0.10, 0.86, 10, 0.016, '#141414', strake='#ece6d8', sw=0.026)
    rig(cv, H, [(0.18, 0.48, 0.085), (0.48, 0.58, 0.10), (0.78, 0.52, 0.09)], 'furled', lean=0.0, jib=False)
    funnel(cv, 0.62, H['Y'](0.62) + 0.004, 0.17, 0.05, '#1a1a1c', smoke='#4a4a4e', d=1)
    foam(cv, H, bow=0.5, wake=0.4)


@unit('sea', 'industrial', tod='dusk', water='#4a4a72', clouds=0.25)
def hz_commerce_raider(cv):
    hull(cv, 0.06, 0.32, 0.62, 0.018, '#3a2a22', bow='raked', grad=False, sh=0)          # the burning merchantman far off
    for x, h in ((0.12, 0.13), (0.19, 0.16), (0.26, 0.12)):
        thin(cv, line([(x, 0.605), (x, 0.605 - h)], mw(0.008, 0.003)), '#2a1e1a', sh=0)
    cv.glow(ell(0.19, 0.58, 0.08, 0.05), '#ff6a10', 0.06, 1.0)
    for x, y in ((0.13, 0.57), (0.19, 0.55), (0.25, 0.58)):
        cv.over('#ffd060', star(x, y, 0.025, 6, 0.4))
    trail(cv, [(0.19, 0.55), (0.14, 0.40), (0.04, 0.28)], 0.05, 0.14, '#3a3036', 0.85, 0.02)
    cv.add('#ff8a40', blur(rect(0.0, 0.64, 0.5, 0.70), 0.03) * 0.25)
    H = hull(cv, 0.10, 0.92, 0.82, 0.06, '#3a3c44', bow='clipper', stern='round', sheer=0.01)
    D(cv, H['m'] * band(H['Y'](0.5) + 0.008, H['Y'](0.5) + 0.017), '#e0b850', ol=0.1)
    rig(cv, H, [(0.22, 0.46, 0.06), (0.48, 0.52, 0.07), (0.76, 0.48, 0.065)], 'furled', lean=-0.12, jib=False, mastc='#2a2420')
    funnel(cv, 0.62, H['Y'](0.6) + 0.004, 0.17, 0.045, '#1a1a1c', rake=0.25, band_='#e0b850', smoke='#3a3640', d=1)
    box(cv, H, 0.32, 0.42, 0.028, '#5a5a62')
    foam(cv, H, bow=0.9, wake=0.7)


@unit('sea', 'industrial', tod='day', clouds=0.3, water='#7a6a42', horizon=0.60)
def hz_bucket_dredger(cv):
    farshore(cv, 0.60, '#6a8a4a', XMIN, XMAX, 0.03)
    cv.add('#ffffff', lines([((x, 0.70 + 0.04 * (i % 3)), (x + 0.06, 0.70 + 0.04 * (i % 3))) for i, x in enumerate(np.arange(0.02, 0.98, 0.09))], mw(0.006, 0.002)) * 0.15)
    H = hull(cv, 0.08, 0.80, 0.78, 0.06, '#8a3a24', bow='plumb', sheer=0.0)
    gt = box(cv, H, 0.30, 0.55, 0.12, '#8a3a24', win='#2a2a2a')
    lattice(cv, 0.42, gt, 0.52, 0.22, 0.03, '#2a2a2e', 4)                                # gantry
    lad = [(0.50, 0.24), (0.98, 0.86)]
    S(cv, line(lad, mw(0.05, 0.02)), '#2e2e32', bv=0.006, gl=0.3, sh=0.3)              # the ladder
    for k in range(9):                                                                   # the bucket chain
        t = 0.05 + k * 0.105
        bx, by = lad[0][0] + (lad[1][0] - lad[0][0]) * t, lad[0][1] + (lad[1][1] - lad[0][1]) * t
        S(cv, rot(rrect(bx - 0.025, by - 0.04, bx + 0.025, by - 0.005, 0.008), -47, bx, by - 0.02), '#5a5a60', bv=0.006, gl=0.5, sh=0.15)
        D(cv, ell(bx - 0.005, by - 0.03, 0.012, 0.008), '#5a4022')
    funnel(cv, 0.20, H['Y'](0.16), 0.20, 0.045, '#1a1a1c', smoke='#4a4644', d=1)
    S(cv, poly([(0.02, 0.86), (0.60, 0.86), (0.58, 0.93), (0.04, 0.93)]), '#3a3a3e', bv=0.008, gl=0.3, sh=0.25)   # the mud barge
    S(cv, union(ell(0.30, 0.86, 0.26, 0.05) * band(-1, 0.865)), '#6a5030', bv=0.02, gl=0.15, sh=0.1)


@unit('sea', 'atomic', tod='day', water='#4a6a7a', clouds=0.3, horizon=0.56)
def hz_destroyer_tender(cv):
    H = hull(cv, 0.04, 0.94, 0.72, 0.09, NAVY, bow='raked', sheer=0.01)
    y1 = box(cv, H, 0.08, 0.62, 0.07, '#8a949e', win='#3a4048', wrows=1)
    y2 = box(cv, H, 0.14, 0.50, 0.12, '#959fa8', win='#3a4048', wrows=2)
    box(cv, H, 0.22, 0.40, 0.17, '#a0a9b2', win='#2a3038', wrows=1)
    funnel(cv, 0.24, y2, 0.06, 0.05, '#7a848e', cap='#2a2a2a', d=1)
    for x, h, b in ((0.66, 0.30, 0.16), (0.78, 0.24, 0.12)):
        kingpost(cv, x, H['Y'](0.7), h, 0.012, '#c8ccd0', boom=b, d=-1)
    for x0, x1, wl in ((0.30, 0.82, 0.80), (0.12, 0.62, 0.87)):                         # the two destroyers alongside
        h2 = hull(cv, x0, x1, wl, 0.04, '#7c8692', bow='raked', sheer=0.008)
        box(cv, h2, 0.52, 0.72, 0.05, '#9aa4ae', rake_f=0.4, win='#2a3038')
        funnel(cv, h2['X'](0.40), h2['Y'](0.4), 0.06, 0.03, '#8a949e', cap='#2a2a2a', d=1)
        gun(cv, h2['X'](0.85), h2['Y'](0.85), 0.04, 0.025, 0.05, d=1, col='#9aa4ae')
    for x, y in ((0.52, 0.52), (0.56, 0.50), (0.60, 0.54), (0.36, 0.60)):
        glowdot(cv, x, y, 0.008, '#fff4c0', 1.0)
        cv.add('#ffe8a0', lines([((x, y), (x + dx, y + dy)) for dx, dy in ((0.02, -0.02), (-0.015, -0.025), (0.025, 0.005))], mw(0.005, 0.002)) * 0.8)


@unit('sea', 'information', tod='day', water='#2a5a80', clouds=0.2)
def hz_fleet_replenishment_ship(cv):
    cv.over(vgrad('#2a6a96', '#1a3e66', 0.0, 1.0), band(0.18, 1.05))                   # high horizon: seen from above
    P = oblique(28)
    for c, L, W in (((0.60, 0.40), 0.62, 0.10), ((0.44, 0.74), 0.84, 0.15)):
        tail = [P(c, -L / 2, 0), P(c, -L / 2 - 0.35, 0.04), P(c, -L / 2 - 0.35, -0.04)]
        cv.over('#ffffff', blur(poly(tail), 0.02) * 0.45)
        bw = P(c, L / 2, 0)
        cv.over('#ffffff', blur(poly([bw, P(c, L * 0.2, W * 0.9), P(c, L * 0.2, -W * 0.9)]), 0.015) * 0.7)
    cw = (0.60, 0.40)                                                                     # the warship, far side
    plan_hull(cv, P, cw, 0.62, 0.10, 0.04, '#6a7480', '#8e98a2')
    plan_box(cv, P, cw, -0.08, 0.08, -0.035, 0.035, 0.04, 0.12, '#a0a8b0')
    plan_box(cv, P, cw, 0.14, 0.20, -0.02, 0.02, 0.04, 0.07, '#a0a8b0')
    cs = (0.44, 0.74)                                                                     # the replenishment ship, near
    plan_hull(cv, P, cs, 0.84, 0.15, 0.05, '#5e6874', '#8a949e')
    plan_box(cv, P, cs, -0.40, -0.26, -0.06, 0.06, 0.05, 0.17, '#e4e6e8', top='#f4f4f2')
    tops = []
    for u in (-0.14, 0.02, 0.18):                                                         # the rigs and their hoses
        b_ = P(cs, u, 0.03, 0.05)
        t_ = P(cs, u, 0.03, 0.22)
        thin(cv, union(line([b_, t_], mw(0.014, 0.006)), line([(t_[0] - 0.02, t_[1]), (t_[0] + 0.02, t_[1])], mw(0.012, 0.005))), '#e8e8e2', sh=0.3)
        tops.append(t_)
    for t_, u in zip(tops, (-0.14, 0.02, 0.18)):
        e_ = P(cw, u + 0.02, -0.03, 0.06)
        mid = ((t_[0] + e_[0]) / 2, max(t_[1], e_[1]) + 0.05)
        thin(cv, line(bez(t_, mid, e_, 12), mw(0.014, 0.006)), '#141414', sh=0.15)


@unit('sea', 'atomic', tod='day', water='#2a7a7a', clouds=0.3)
def hz_missile_boat(cv):
    trail(cv, [(0.50, 0.58), (0.58, 0.42), (0.74, 0.26), (0.86, 0.18)], 0.03, 0.07, '#f4f4f0', 0.85, 0.012)
    missile(cv, 0.89, 0.15, 0.10, 32, '#e8e8e4', nose='#4a4a4a')
    H = hull(cv, 0.06, 0.82, 0.76, 0.05, '#7e8892', bow='raked', sheer=0.012)
    box(cv, H, 0.50, 0.70, 0.08, '#9aa4ae', rake_f=0.5, win='#22303a')
    thin(cv, line([(0.60, H['Y'](0.6) - 0.08), (0.60, 0.48)], mw(0.01, 0.004)), '#5a6068')
    S(cv, rect(0.55, 0.47, 0.65, 0.49), '#5a6068', bv=0.004, sh=0.1)
    for k, x in enumerate((0.16, 0.34)):                                                 # the two big launch boxes
        S(cv, rot(rrect(x - 0.08, 0.64, x + 0.08, 0.70, 0.01), 14, x, 0.70), '#8a949e', bv=0.008, gl=0.4, sh=0.3)
        D(cv, rot(ell(x + 0.08, 0.66, 0.012, 0.024), 14, x, 0.70), '#2a2a2a' if k else '#ffcc60')
    foam(cv, H, bow=1.0, wake=1.0)
    cv.over('#ffffff', blur(poly([(0.84, 0.74), (0.96, 0.66), (0.98, 0.72), (0.88, 0.78)]), 0.01) * 0.7)


@unit('sea', 'atomic', tod='day', water='#143c78', clouds=0.3)
def hz_oceanographic_research_ship(cv):
    H = hull(cv, 0.90, 0.10, 0.80, 0.07, '#eceae4', bow='raked', sheer=0.015, boot='#3a3a40')
    box(cv, H, 0.60, 0.86, 0.10, '#f4f2ec', rake_f=0.3, win='#2a3a4a', wrows=1)
    box(cv, H, 0.66, 0.80, 0.06, '#f4f2ec', base_up=0.10, rake_f=0.3, win='#2a3a4a')
    lattice(cv, 0.38, H['Y'](0.5) + 0.004, 0.56, 0.08, 0.025, '#8a929a', 8)              # the derrick
    S(cv, rect(0.445, 0.06, 0.495, 0.09), '#d8a030', bv=0.004, sh=0.1)
    rigging(cv, [((0.47, 0.09), (0.30, 0.30))], '#2a2a2a', mw(0.006, 0.0025), 0.8)
    S(cv, line([(0.12, 0.42), (0.40, 0.25)], mw(0.024, 0.01)), '#9aa0a8', bv=0.005, gl=0.6, sh=0.3)   # the core being swung in
    D(cv, line([(0.13, 0.415), (0.20, 0.375)], mw(0.024, 0.01)), '#8a6a4a')
    foam(cv, H, bow=0.3, wake=0.2)


@unit('sea', 'information', tod='day', water='#1e5a8a', horizon=0.40, clouds=0.3)
def hz_uncrewed_survey_vessel(cv):
    cv.over(vgrad('#123a66', '#04122a', 0.43, 1.0), band(0.43, 1.05))                  # the water column, cut away
    floor = [(x, 0.86 + 0.05 * math.sin(x * 9.0) + 0.03 * math.sin(x * 23.0)) for x in np.linspace(XMIN - 0.05, XMAX + 0.05, 40)]
    fm = poly(floor + [(XMAX + 0.05, 1.05), (XMIN - 0.05, 1.05)])
    cv.over(vgrad('#1a3a4a', '#0a1a22', 0.8, 1.0), fm)
    for k in range(1, 4):                                                                 # contour lines of the survey
        cv.add('#4ae0f0', line([(x, y + 0.03 * k) for x, y in floor], mw(0.007, 0.003)) * fm * (0.6 - 0.12 * k))
    cv.add('#7af0ff', line(floor, mw(0.008, 0.003)) * 0.7)
    fan = poly([(0.50, 0.44), (0.12, 0.86), (0.88, 0.88)]) * (1 - fm)
    cv.add('#3ac8e8', fan * 0.22)
    for r in (0.12, 0.22, 0.32):
        cv.add('#8af4ff', arc(0.50, 0.44, r, r, 50, 130, mw(0.008, 0.003)) * 0.55)
    cv.over('#ffffff', line([(0.0, 0.43), (1.0, 0.43)], mw(0.008, 0.003)) * 0.5)
    H = hull(cv, 0.30, 0.72, 0.435, 0.04, '#e8702a', bow='raked', sheer=0.006)
    box(cv, H, 0.25, 0.65, 0.04, '#f08a3a', rake_f=0.5)
    thin(cv, line([(0.48, H['Y'](0.45) - 0.04), (0.48, 0.20)], mw(0.012, 0.005)), '#3a3a40')
    thin(cv, lines([((0.44, 0.24), (0.52, 0.24)), ((0.45, 0.30), (0.51, 0.30))], mw(0.01, 0.004)), '#3a3a40')
    S(cv, ell(0.48, 0.19, 0.016), '#f4f4f0', bv=0.006, gl=0.6, sh=0.1)


@unit('sea', 'atomic', tod='storm', water='#4a5a66', clouds=0.4)
def hz_platform_supply_vessel(cv):
    for x in (0.70, 0.90):                                                               # jack-up platform legs
        lattice(cv, x - 0.03, 0.70, x + 0.03, 0.10, 0.03, '#b8b8b0', 9)
    S(cv, rect(0.62, 0.20, 1.02, 0.30), '#d8b030', bv=0.008, gl=0.3, sh=0.3)
    box_m = rect(0.70, 0.12, 0.86, 0.20)
    S(cv, box_m, '#e8e8e2', bv=0.006, gl=0.3, sh=0.2)
    H = hull(cv, 0.68, 0.04, 0.80, 0.06, '#c0302a', bow='raked', sheer=0.01, boot='#2a2a2e')
    box(cv, H, 0.70, 0.96, 0.13, '#f2f0ea', rake_f=0.4, win='#22303a', wrows=2)
    yd = H['Y'](0.3)
    for k in range(3):                                                                    # pipes on the long open deck
        S(cv, rect(0.36, yd - 0.022 * (k + 1), 0.64 - 0.02 * k, yd - 0.022 * k), '#8a9098' if k % 2 else '#a0a6ae', bv=0.008, gl=0.7, sh=0.15, ol=0.45)
    foam(cv, H, bow=0.5, wake=0.3)


@unit('sea', 'atomic', tod='day', water='#3a6a8a', clouds=0.3)
def hz_landing_helicopter_dock(cv):
    cv.over('#ffffff', blur(poly([(0.92, 0.79), (1.1, 0.80), (1.1, 0.86), (0.92, 0.82)]), 0.012) * 0.7)
    H = hull(cv, 0.90, 0.04, 0.76, 0.13, HAZE, bow='raked', sheer=0.0)
    D(cv, rect(0.84, H['Y'](0) + 0.03, 0.90, 0.755), '#1e1e24', ol=0.3)                    # the open stern gate
    lc = hull(cv, 0.84, 0.98, 0.815, 0.03, '#6a7058', bow='plumb', grad=False)              # landing craft coming out
    S(cv, rect(0.90, 0.77, 0.94, 0.785), '#5a5e4a', bv=0.003, sh=0)
    S(cv, rect(0.02, H['Y'](0.5) - 0.012, 0.93, H['Y'](0.5) + 0.004), '#b0b8c0', bv=0.004, gl=0.3, sh=0.2)   # the flight deck
    yt = box(cv, H, 0.42, 0.60, 0.11, '#a8b0b8', base_up=0.012, win='#2a3038')
    thin(cv, line([(0.51, yt), (0.51, yt - 0.09)], mw(0.012, 0.005)), '#7a8088')
    S(cv, rect(0.48, yt - 0.065, 0.54, yt - 0.05), '#7a8088', bv=0.003, sh=0)
    dy = H['Y'](0.5) - 0.012
    for x in (0.14, 0.30, 0.74):                                                           # helicopters on deck
        body = union(ell(x, dy - 0.035, 0.05, 0.03), taper([(x - 0.03, dy - 0.04), (x - 0.12, dy - 0.05)], 0.022, 0.01))
        S(cv, body, '#5a6a3a', bv=0.008, gl=0.5, sh=0.25)
        D(cv, ell(x + 0.025, dy - 0.04, 0.018, 0.014), '#1e2a30')
        thin(cv, line([(x, dy - 0.065), (x, dy - 0.075)], mw(0.01, 0.004)), '#2a2a2a', sh=0)
        cv.over('#1e1e1e', ell(x, dy - 0.078, 0.10, 0.008) * 0.7)
    foam(cv, H, bow=0.4, wake=0.0)


@unit('sea', 'atomic', tod='day', water='#2a5a86', clouds=0.3)
def hz_missile_battlecruiser(cv):
    H = hull(cv, 0.02, 0.94, 0.82, 0.09, '#6a7480', bow='raked', sheer=0.015, deck_w=0.07, deckc='#8a949e')
    for i in range(6):                                                                     # the open hatches on the foredeck
        for j in range(2):
            t = 0.60 + i * 0.045
            x, y = at(H, t, 0, 0.25 + 0.5 * j)
            D(cv, rect(x - 0.013, y - 0.009, x + 0.013, y + 0.009), '#141618' if (i + j) % 2 == 0 else '#5a626a', ol=0.2)
    y1 = box(cv, H, 0.14, 0.52, 0.08, '#8a949e', win='#2a3038')
    yt = box(cv, H, 0.24, 0.46, 0.08, '#949ea8', base_up=0.08, win='#2a3038')
    S(cv, poly([(0.26, yt + 0.004), (0.44, yt + 0.004), (0.38, yt - 0.16), (0.34, yt - 0.16)]), '#9aa4ae', bv=0.008, gl=0.35, sh=0.3)   # pyramid mast
    S(cv, rect(0.31, yt - 0.10, 0.41, yt - 0.075), '#5a626a', bv=0.003, sh=0)
    thin(cv, line([(0.36, yt - 0.16), (0.36, yt - 0.22)], mw(0.008, 0.003)), '#5a626a')
    funnel(cv, 0.12, y1, 0.05, 0.06, '#7a848e', cap='#2a2a2a', d=1)
    gun(cv, at(H, 0.88)[0], at(H, 0.88)[1], 0.05, 0.03, 0.06, d=1, col='#8a949e')
    mx, my = at(H, 0.72, 0, 0.5)
    trail(cv, [(mx, my), (mx + 0.01, my - 0.25), (mx + 0.03, 0.14)], 0.06, 0.03, '#f4f4f0', 0.9, 0.012)
    missile(cv, mx + 0.035, 0.10, 0.09, 88, '#e8e8e4', nose='#3a3a3a')
    puffs(cv, [(mx - 0.04, my - 0.02, 0.04), (mx + 0.05, my - 0.01, 0.035)], '#f0f0ee', a=0.8)
    foam(cv, H, bow=0.6, wake=0.4)


@unit('sea', 'nanotech', tod='night', water='#1e2e4a')
def hz_railgun_battleship(cv):
    cv.add('#3a5a8a', blur(ell(0.5, 0.62, 0.8, 0.12), 0.05) * 0.4)                       # moonlit haze on the horizon
    col = '#6a727c'
    H = hull(cv, 0.04, 0.84, 0.84, 0.09, col, bow='tumble', sheer=0.0, grad=True)
    yb = H['Y'](0.5)
    S(cv, poly([(0.14, yb + 0.004), (0.52, yb + 0.004), (0.46, yb - 0.14), (0.24, yb - 0.16)]), '#7a828c', bv=0.008, gl=0.3, sh=0.3)   # angular deckhouse
    D(cv, poly([(0.27, yb - 0.14), (0.45, yb - 0.13), (0.46, yb - 0.11), (0.26, yb - 0.12)]), '#1a2a3a')
    tx = 0.58
    S(cv, poly([(tx - 0.06, yb + 0.004), (tx + 0.07, yb + 0.004), (tx + 0.05, yb - 0.06), (tx - 0.05, yb - 0.06)]), '#7a828c', bv=0.008, gl=0.3, sh=0.3)
    ang, Lb = 6, 0.24
    br = rot(rect(tx, yb - 0.05, tx + Lb, yb - 0.025), ang, tx, yb - 0.037)                  # the box-section rail barrel
    S(cv, br, '#4a5058', bv=0.006, gl=0.5, sh=0.2)
    D(cv, rot(rect(tx + 0.02, yb - 0.041, tx + Lb - 0.01, yb - 0.034), ang, tx, yb - 0.037), '#8ac8ff')
    mx, my = tx + Lb * math.cos(math.radians(ang)) + 0.01, yb - 0.037 - Lb * math.sin(math.radians(ang))
    cv.glow(ell(mx + 0.03, my, 0.06, 0.04), '#6ab8ff', 0.09, 1.0)
    cv.over('#f0f8ff', star(mx + 0.035, my, 0.075, 8, 0.32))
    cv.add('#cfe8ff', line([(mx + 0.06, my - 0.004), (1.1, my - 0.04)], mw(0.01, 0.004)) * 0.9)
    cv.add('#6ab8ff', blur(H['m'] * band(0, yb + 0.03), 0.01) * 0.25)
    foam(cv, H, bow=0.4, wake=0.2)


@unit('sea', 'information', tod='day', water='#1e4a3e', clouds=0.4)
def hz_cruise_missile_submarine(cv):
    wl = 0.74
    body = union(ell(0.50, wl + 0.01, 0.44, 0.05), rect(0.20, wl - 0.04, 0.80, wl + 0.02))
    S(cv, body * band(-1, wl + 0.012), vgrad('#3a3e44', '#0e1012', wl - 0.05, wl + 0.02), bv=0.016, gl=0.5, sh=0.25)
    S(cv, poly([(0.62, wl - 0.03), (0.66, wl - 0.13), (0.74, wl - 0.13), (0.76, wl - 0.03)]), '#16181c', bv=0.008, gl=0.5, sh=0.25)   # the sail
    thin(cv, line([(0.60, wl - 0.10), (0.80, wl - 0.10)], mw(0.012, 0.005)), '#16181c', sh=0.1)
    for k, x in enumerate(np.linspace(0.18, 0.54, 6)):                                      # the open hatches
        S(cv, rot(rect(x - 0.022, wl - 0.07, x + 0.0, wl - 0.04), -20, x, wl - 0.04), '#5a6068', bv=0.004, gl=0.4, sh=0.2, ol=0.5)
        D(cv, rect(x - 0.002, wl - 0.048, x + 0.03, wl - 0.04), '#0a0a0a')
    trail(cv, [(0.38, wl - 0.05), (0.39, 0.40), (0.42, 0.18)], 0.09, 0.04, '#f6f6f2', 0.95, 0.014)
    missile(cv, 0.425, 0.12, 0.11, 86, '#d8dad6', nose='#3a3a3a')
    puffs(cv, [(0.32, wl - 0.06, 0.05), (0.46, wl - 0.05, 0.045), (0.38, wl - 0.10, 0.05)], '#f2f2ee', a=0.85)
    cv.over('#ffffff', blur(rect(0.06, wl + 0.006, 0.94, wl + 0.016), 0.006) * 0.55)


@unit('sea', 'information', tod='day', water='#3a72a8', clouds=0.3, horizon=0.20)
def hz_em_launch_carrier(cv):
    P = oblique(16, e=0.55)
    c = (0.47, 0.62)
    cv.over('#ffffff', blur(poly([P(c, -0.55, 0), P(c, -1.0, 0.1), P(c, -1.0, -0.1)]), 0.02) * 0.5)
    plan_hull(cv, P, c, 1.10, 0.30, 0.08, '#6a7480', '#8e98a2', bowf=0.12, sternf=0.0)
    cv.over('#f4f4f0', lines([(P(c, -0.50, 0.02, 0.08), P(c, 0.44, 0.02, 0.08))], mw(0.006, 0.0025)) * 0.5)
    track = [P(c, 0.02, -0.07, 0.08), P(c, 0.54, -0.06, 0.08)]
    cv.glow(line(track, 0.012), '#3aa8ff', 0.04, 1.0)
    cv.add('#cfefff', line(track, mw(0.012, 0.005)))
    plan_box(cv, P, c, -0.48, -0.30, -0.15, -0.08, 0.08, 0.30, '#aab2ba', top='#c8ced4')     # the island far aft
    thin(cv, line([P(c, -0.39, -0.115, 0.30), P(c, -0.39, -0.115, 0.40)], mw(0.012, 0.005)), '#6a7078')
    jet = [(0.5, 0), (0.1, 0.06), (-0.1, 0.36), (-0.25, 0.36), (-0.2, 0.08), (-0.45, 0.18), (-0.5, 0.16), (-0.42, 0), (-0.5, -0.16), (-0.45, -0.18), (-0.2, -0.08), (-0.25, -0.36), (-0.1, -0.36), (0.1, -0.06)]
    jx, jy = P(c, 0.40, -0.065, 0.10)
    plan(cv, [(x, y * 0.6) for x, y in jet], jx, jy, 0.17, 8, '#e4e8ec')
    for u in (-0.20, -0.08, 0.04):
        x, y = P(c, u, 0.08, 0.09)
        plan(cv, [(x_, y_ * 0.6) for x_, y_ in jet], x, y, 0.11, 8, '#aab2ba', sh=0.2)


@unit('sea', 'nanotech', tod='day', water='#3a6a8e', clouds=0.2, horizon=0.30)
def hz_drone_carrier(cv):
    P = oblique(10, e=0.5)
    c = (0.46, 0.74)
    # art fix pass (the drones were dark blobs): a dark deck, and on it fewer, larger, LIGHT drones with clear
    # swept-wing silhouettes, one leaving the bow
    plan_hull(cv, P, c, 1.30, 0.62, 0.08, '#4a525c', '#3a4048', bowf=0.18, sternf=0.0)
    cv.over('#f0e8a0', line([P(c, -0.6, 0.0, 0.08), P(c, 0.56, 0.0, 0.08)], mw(0.006, 0.0025)) * 0.6)
    cv.over('#e8e8e0', line([P(c, -0.6, 0.18, 0.08), P(c, 0.56, 0.18, 0.08)], mw(0.005, 0.002)) * 0.4)
    wing = [(0.5, 0), (-0.3, 0.5), (-0.2, 0.25), (-0.38, 0.12), (-0.28, 0), (-0.38, -0.12), (-0.2, -0.25), (-0.3, -0.5)]
    for i in range(3):
        for j in range(2):
            x, y = P(c, -0.44 + i * 0.22, -0.14 + j * 0.24, 0.09)
            plan(cv, [(a, b * 0.62) for a, b in wing], x, y, 0.13, 6, '#d4d8dc', sh=0.45, gl=0.6)
    trail(cv, [P(c, 0.42, -0.05, 0.12), (0.80, 0.38), (0.86, 0.28)], 0.02, 0.006, '#ffffff', 0.35, 0.01)
    plan(cv, wing, 0.84, 0.24, 0.20, 18, '#e4e8ec', sh=0.5, gl=0.6)


@unit('sea', 'transhuman', tod='dusk', water='#2a3450', clouds=0.2)
def hz_directed_energy_destroyer(cv):
    H = hull(cv, 0.94, 0.04, 0.80, 0.07, '#6a7480', bow='raked', sheer=0.015)
    yt = box(cv, H, 0.40, 0.66, 0.15, '#7e8892', rake_f=0.25, rake_b=0.1, win='#1e2a36')
    box(cv, H, 0.70, 0.88, 0.07, '#7a848e', rake_b=0.3)
    gun(cv, at(H, 0.82)[0], at(H, 0.82)[1], 0.05, 0.03, 0.06, d=-1, col='#8a949e')
    tx, ty = 0.47, yt - 0.03
    S(cv, union(ell(tx, ty, 0.04, 0.035), rect(tx - 0.03, ty, tx + 0.03, yt + 0.004)), '#9aa4ae', bv=0.012, gl=0.6, sh=0.25)
    D(cv, ell(tx + 0.012, ty - 0.006, 0.016), '#2a1a1a')
    mx, my = 0.86, 0.14
    cv.glow(line([(tx + 0.012, ty - 0.006), (mx, my)], 0.004), '#ff3a2a', 0.02, 1.0)
    cv.over('#ffd0c0', line([(tx + 0.012, ty - 0.006), (mx, my)], mw(0.007, 0.003)))
    missile(cv, mx + 0.02, my - 0.015, 0.07, -150, '#5a5a5e', flame=False)
    cv.glow(ell(mx, my, 0.03), '#ffa040', 0.05, 1.0)
    cv.over('#fff4c0', star(mx, my, 0.04, 7, 0.4))
    foam(cv, H, bow=0.6, wake=0.4)


@unit('sea', 'transhuman', tod='day', water='#1e5a96', clouds=0.3, horizon=0.30)
def hz_mobile_offshore_base(cv):
    P = oblique(-14, e=0.5)
    c = (0.44, 0.72)
    for k in range(4):                                                                       # four square sections on columns
        u0 = -0.62 + k * 0.30
        for u in (u0 + 0.06, u0 + 0.22):
            for v in (-0.09, 0.09):
                b_ = P(c, u, v, 0.0)
                t_ = P(c, u, v, 0.06)
                S(cv, rect(b_[0] - 0.014, t_[1], b_[0] + 0.014, b_[1] + 0.01), '#8a8a86', bv=0.006, gl=0.3, sh=0.2)
                cv.over('#ffffff', blur(ell(b_[0], b_[1] + 0.008, 0.025, 0.006), 0.004) * 0.6)
        plan_box(cv, P, c, u0, u0 + 0.29, -0.13, 0.13, 0.06, 0.09, '#a8a8a2', top='#b8b6b0')
    cv.over('#f4f4ee', lines([(P(c, -0.60 + 0.08 * k, 0.0, 0.09), P(c, -0.56 + 0.08 * k, 0.0, 0.09)) for k in range(15)], mw(0.008, 0.003)) * 0.9)
    cv.over('#f4f4ee', lines([(P(c, -0.62, s_, 0.09), P(c, 0.58, s_, 0.09)) for s_ in (-0.11, 0.11)], mw(0.005, 0.002)) * 0.6)
    plane = [(0.5, 0), (0.42, 0.03), (0.06, 0.04), (-0.05, 0.5), (-0.14, 0.5), (-0.10, 0.04), (-0.40, 0.04), (-0.46, 0.18), (-0.52, 0.18), (-0.5, 0), (-0.52, -0.18), (-0.46, -0.18), (-0.40, -0.04), (-0.10, -0.04), (-0.14, -0.5), (-0.05, -0.5), (0.06, -0.04), (0.42, -0.03)]
    plan(cv, [(x, y * 0.7) for x, y in plane], 0.30, 0.30, 0.30, -10, '#d8dce2', sh=0.5)


@unit('underwater', 'transhuman')
def hz_abyssal_submarine(cv):
    cv.fill(vgrad('#1e4a86', '#061020', 0.0, 1.0))          # art fix pass: a lighter trench, a larger and lighter boat
    for side in (-1, 1):                                                                      # trench walls
        x0 = 0.5 + side * 0.62
        cv.over('#0e1826', poly([(x0, -0.1), (0.5 + side * 0.40, 0.30), (0.5 + side * 0.34, 0.92), (x0 + side * 0.6, 1.1), (x0 + side * 0.6, -0.1)]))
        cv.add('#2a4a7a', line([(x0, -0.1), (0.5 + side * 0.40, 0.30), (0.5 + side * 0.34, 0.92)], mw(0.01, 0.004)) * 0.5)
    cv.over('#1a2432', poly([(XMIN, 0.90), (0.3, 0.86), (0.6, 0.88), (XMAX, 0.85), (XMAX, 1.1), (XMIN, 1.1)]))
    cx, cy = 0.46, 0.46
    bx, by = cx + 0.42, cy + 0.03
    cv.add('#cfe6ff', blur(poly([(bx, by), (0.62, 0.88), (1.05, 0.86), (1.05, 0.55)]), 0.03) * 0.3)   # headlights ahead, down
    cv.add('#9ac8f0', blur(ell(0.80, 0.87, 0.22, 0.035), 0.03) * 0.5)
    body = union(ell(cx, cy, 0.46, 0.095), rrect(cx - 0.20, cy - 0.14, cx - 0.04, cy - 0.05, 0.025))
    S(cv, body, vgrad('#c8d2de', '#3a4450', cy - 0.14, cy + 0.10), bv=0.035, gl=0.7, sh=0.2)
    cv.add('#9ac8f0', line(bez((cx - 0.40, cy - 0.05), (cx, cy - 0.11), (cx + 0.40, cy - 0.05), 16), mw(0.008, 0.003)) * 0.5)   # light on the back
    for k in (-1, 1):                                                                          # the cross-shaped tail
        S(cv, poly([(cx - 0.34, cy), (cx - 0.50, cy + k * 0.10), (cx - 0.45, cy + k * 0.10), (cx - 0.27, cy)]), '#6a7482', bv=0.004, gl=0.5, sh=0)
    S(cv, ell(cx + 0.39, cy + 0.01, 0.05, 0.045), '#bfeaff', bv=0.012, gl=0.9, sh=0, ol=0.6)       # bow viewport
    for x, y in ((cx + 0.38, cy + 0.07), (cx + 0.28, cy + 0.075)):
        glowdot(cv, x, y, 0.014, '#f4faff', 1.0)
    glowdot(cv, cx - 0.10, cy - 0.11, 0.008, '#ff6a5a', 0.9)
    for x, y, s_ in ((0.70, 0.74, 0.07), (0.86, 0.66, 0.06), (0.30, 0.72, 0.06)):
        fish(cv, x, y, s_, col='#dce8f0', belly='#ffffff', d=-1, kind='herring')


@unit('sea', 'information', tod='day', horizon=0.98, clouds=0.0)
def hz_loyal_wingman(cv):
    cv.fill(vgrad('#2a62b0', '#9ac8ec', 0.0, 0.75))
    cloudbank(cv, 0.76)
    ftr = [(0.5, 0), (0.30, 0.045), (0.10, 0.07), (0.02, 0.36), (-0.12, 0.38), (-0.18, 0.12), (-0.30, 0.12), (-0.42, 0.26), (-0.50, 0.24), (-0.46, 0.06),
           (-0.46, -0.06), (-0.50, -0.24), (-0.42, -0.26), (-0.30, -0.12), (-0.18, -0.12), (-0.12, -0.38), (0.02, -0.36), (0.10, -0.07), (0.30, -0.045)]
    plan(cv, ftr, 0.50, 0.38, 0.50, 90, '#7a8490', gl=0.6)
    D(cv, poly(tp([(0.36, 0), (0.18, 0.04), (0.10, 0), (0.18, -0.04)], 0.50, 0.38, 0.50, 90)), '#c8a040')
    for k in (-1, 1):
        D(cv, poly(tp([(-0.30, 0.10 * k), (-0.44, 0.16 * k), (-0.44, 0.10 * k)], 0.50, 0.38, 0.50, 90)), '#5a626c')
    wing = [(0.5, 0), (-0.3, 0.5), (-0.2, 0.25), (-0.38, 0.12), (-0.28, 0), (-0.38, -0.12), (-0.2, -0.25), (-0.3, -0.5)]
    for x, y in ((0.20, 0.58), (0.80, 0.58)):
        plan(cv, wing, x, y, 0.27, 90, '#949ca6', gl=0.5)


@unit('sea', 'information', tod='day', horizon=0.98, clouds=0.0)
def hz_long_range_strike_bomber(cv):
    cv.fill(vgrad('#8ab4dc', '#e4eef6', 0.0, 1.0))
    cv.over('#ffffff', blur(ell(0.2, 0.85, 0.3, 0.05), 0.03) * 0.5)
    pts = [(0.46, 0.0), (-0.12, 0.50), (-0.24, 0.42), (-0.16, 0.30), (-0.28, 0.20), (-0.20, 0.08), (-0.30, 0.0), (-0.20, -0.08), (-0.28, -0.20), (-0.16, -0.30), (-0.24, -0.42), (-0.12, -0.50)]
    m = plan(cv, pts, 0.50, 0.52, 0.86, 90, '#3a3e44', gl=0.5, sh=0.3)
    D(cv, poly(tp([(0.36, 0), (0.18, 0.05), (0.10, 0), (0.18, -0.05)], 0.50, 0.52, 0.86, 90)), '#2a2e34')
    for k in (-1, 1):
        D(cv, poly(tp([(0.05, 0.10 * k), (-0.08, 0.14 * k), (-0.08, 0.07 * k)], 0.50, 0.52, 0.86, 90)), '#24282c')
    cv.add('#ffffff', blur(m * band(0, 0.28), 0.02) * 0.08)


@unit('desert', 'information', tod='day', clouds=0.15, horizon=0.66)
def hz_combat_drone(cv):
    K.hills(cv, 0.76, '#c89a58', 0.05)
    K.hills(cv, 0.86, '#b88446', 0.04)
    wing = [(0.5, 0), (0.12, 0.10), (-0.12, 0.48), (-0.24, 0.46), (-0.22, 0.20), (-0.34, 0.10), (-0.30, 0.0), (-0.34, -0.10), (-0.22, -0.20), (-0.24, -0.46), (-0.12, -0.48), (0.12, -0.10)]
    pts = [(x, y * 0.42) for x, y in wing]                                                     # seen from below at a slant
    cv.mul(blur(poly(tp(pts, 0.56, 0.92, 0.6, 12)), 0.03), 0.75)
    m = plan(cv, pts, 0.50, 0.40, 0.74, 12, '#8a929c', gl=0.6)
    D(cv, poly(tp([(0.10, 0.03), (-0.14, 0.04), (-0.14, -0.04), (0.10, -0.03)], 0.50, 0.40, 0.74, 12)), '#141618')   # the open bay
    S(cv, poly(tp([(0.06, 0.0), (-0.10, 0.02), (-0.12, 0.0), (-0.10, -0.02)], 0.50, 0.43, 0.74, 12)), '#5a5a50', bv=0.004, gl=0.5, sh=0.1)
    D(cv, poly(tp([(0.46, 0), (0.30, 0.03), (0.30, -0.03)], 0.50, 0.40, 0.74, 12)), '#4a5058')


@unit('sea', 'information', tod='day', horizon=0.98, clouds=0.0)
def hz_high_altitude_pseudo_satellite(cv):
    cv.fill(vgrad('#06102e', '#2a5aa8', 0.0, 0.80))
    K.limb(cv, 'earth', y=0.80, r=1.2)
    cv.add('#7ac8ff', blur(ell(0.5, 0.80 + 1.2, 1.24, 1.24) - ell(0.5, 0.80 + 1.2, 1.2, 1.2), 0.02) * 0.4)
    y = 0.40
    S(cv, rrect(0.03, y - 0.03, 0.97, y + 0.03, 0.02), '#f2f4f6', bv=0.01, gl=0.6, sh=0.4)
    D(cv, union(*[rect(0.06 + k * 0.074, y - 0.02, 0.125 + k * 0.074, y + 0.02) for k in range(12)]), '#1e2a5a')
    for k in range(6):
        x = 0.12 + k * 0.152
        S(cv, rrect(x - 0.012, y + 0.02, x + 0.012, y + 0.08, 0.008), '#d8dce2', bv=0.004, gl=0.4, sh=0.2)
        D(cv, rect(x - 0.03, y + 0.08, x + 0.03, y + 0.088), '#3a3a40')
    S(cv, rrect(0.48, y - 0.02, 0.52, y + 0.16, 0.01), '#e8eaee', bv=0.006, gl=0.5, sh=0.3)
    S(cv, rect(0.45, y + 0.15, 0.55, y + 0.17), '#e8eaee', bv=0.004, gl=0.4, sh=0.2)


@unit('sea', 'nanotech', tod='day', horizon=0.98, clouds=0.0)
def hz_scramjet_recon_drone(cv):
    cv.fill(vgrad('#081a4a', '#5a8ad0', 0.0, 1.0))
    K.stars(cv, 12, region=lambda x, y: y < 0.25)
    cv.add('#cfe8ff', blur(band(0.88, 1.1), 0.04) * 0.6)
    a, s, cx, cy = 8, 0.88, 0.48, 0.50
    pts = [(0.5, 0), (-0.40, 0.15), (-0.5, 0.12), (-0.46, 0.0), (-0.5, -0.12), (-0.40, -0.15)]
    plan(cv, pts, cx, cy, s, a, '#2a2d33', gl=0.8, sh=0.5)
    D(cv, poly(tp([(0.46, -0.005), (-0.40, -0.14), (-0.46, -0.10), (-0.42, -0.02)], cx, cy, s, a)), '#5a606a')
    S(cv, poly(tp([(-0.30, -0.02), (-0.46, -0.22), (-0.50, -0.22), (-0.46, -0.02)], cx, cy, s, a)), '#1e2024', bv=0.006, gl=0.6, sh=0.2)   # the tail fin
    D(cv, poly(tp([(0.1, 0.05), (-0.38, 0.10), (-0.38, 0.05)], cx, cy, s, a)), '#101214')
    edge = line(tp([(-0.40, 0.15), (0.5, 0.0), (-0.40, -0.15)], cx, cy, s, a), mw(0.016, 0.006))
    cv.glow(edge, '#ff7a20', 0.03, 0.9)
    cv.over('#ffb060', edge * 0.95)
    nx, ny = tp([(0.5, 0)], cx, cy, s, a)[0]
    cv.glow(ell(nx, ny, 0.02), '#ffd080', 0.04, 1.0)
    cv.over('#fff4d0', ell(nx - 0.012, ny + 0.002, 0.022, 0.012))
    tx, ty = tp([(-0.48, 0)], cx, cy, s, a)[0]
    trail(cv, [(tx, ty), (tx - 0.3, ty + 0.04)], 0.03, 0.01, '#ffffff', 0.5, 0.01)


@unit('sea', 'information', tod='day', water='#2a7a8a', horizon=0.56, clouds=0.3)
def hz_cruise_missile(cv):
    farshore(cv, 0.56, '#5a7a48', 0.52, XMAX, 0.06)
    trail(cv, [(0.0, 0.62), (0.22, 0.60)], 0.01, 0.025, '#ffffff', 0.5, 0.01)
    L, x, y = 0.74, 0.48, 0.56
    S(cv, poly([(x - 0.05, y + 0.005), (x + 0.04, y + 0.005), (x - 0.02, y + 0.07), (x - 0.06, y + 0.07)]), '#5a6068', bv=0.004, gl=0.4, sh=0.2)   # stub wing
    S(cv, union(rrect(x - L / 2, y - 0.03, x + L / 2 - 0.06, y + 0.03, 0.03), ell(x + L / 2 - 0.07, y, 0.07, 0.03)), vgrad('#c8ccd2', '#6a7078', y - 0.03, y + 0.03), bv=0.012, gl=0.7, sh=0.4)
    for k in (-1, 1):
        S(cv, poly([(x - L / 2 + 0.02, y + k * 0.02), (x - L / 2 - 0.01, y + k * 0.07), (x - L / 2 + 0.05, y + k * 0.02)]), '#7a8088', bv=0.004, gl=0.4, sh=0.2)
    D(cv, rect(x - 0.10, y + 0.022, x + 0.02, y + 0.03), '#3a3e44')
    cv.glow(ell(x - L / 2 - 0.01, y, 0.015), '#ffd080', 0.03, 0.9)
    cv.mul(blur(ell(0.50, 0.80, 0.34, 0.02), 0.02), 0.7)


@unit('sea', 'nanotech', tod='day', horizon=0.98, clouds=0.0)
def hz_hypersonic_glide_missile(cv):
    cv.fill(vgrad('#020616', '#2a5ab8', 0.0, 0.85))
    K.limb(cv, 'earth', y=0.84, r=1.3)
    cloudbank(cv, 0.90, '#f4f6fa', 0.015, '#c8d4e4')
    path = [(0.02, 0.04), (0.30, 0.22), (0.62, 0.48)]
    cv.glow(taper(path, 0.02, 0.07), '#ff6a20', 0.04, 0.9)
    cv.over('#ffb070', taper(path, 0.01, 0.05) * 0.9)
    cv.over('#fff0d0', taper(path[1:], 0.004, 0.025) * 0.8)
    pts = [(0.5, 0), (-0.40, 0.26), (-0.5, 0.0), (-0.40, -0.26)]
    plan(cv, [(a, b * 0.6) for a, b in pts], 0.70, 0.55, 0.24, -38, '#1a1c20', gl=0.6)
    cv.glow(ell(0.78, 0.62, 0.025), '#ffb060', 0.04, 1.0)


@unit('sea', 'stellar', tod='day', horizon=0.98, clouds=0.0)
def hz_transatmospheric_strike_craft(cv):
    cv.fill(vgrad('#02040e', '#5aa0e8', 0.05, 0.95))
    K.stars(cv, 25, region=lambda x, y: y < 0.35)
    cv.add('#cfe8ff', blur(band(0.86, 1.1), 0.05) * 0.4)
    a = 62
    plume_pts = tp([(-0.5, 0), (-1.0, 0)], 0.50, 0.50, 0.74, a)
    trail(cv, plume_pts, 0.05, 0.12, '#f4f4f0', 0.6, 0.02)
    cv.glow(ell(*plume_pts[0], 0.03), '#ffb040', 0.05, 1.0)
    craft = [(0.5, 0), (0.40, 0.05), (0.0, 0.07), (-0.25, 0.20), (-0.42, 0.22), (-0.42, 0.06), (-0.5, 0.05), (-0.5, -0.05), (-0.42, -0.06), (-0.42, -0.22), (-0.25, -0.20), (0.0, -0.07), (0.40, -0.05)]
    m = plan(cv, craft, 0.50, 0.50, 0.74, a, '#f2f2ee', gl=0.6)
    for k in (-1, 1):
        ex, ey = tp([(-0.34, 0.22 * k)], 0.50, 0.50, 0.74, a)[0]
        S(cv, rot(rrect(ex - 0.05, ey - 0.014, ex + 0.05, ey + 0.014, 0.012), a, ex, ey), '#3a3e44', bv=0.004, gl=0.5, sh=0.2)
        tx_, ty_ = tp([(-0.42, 0.22 * k)], 0.50, 0.50, 0.74, a)[0]
        cv.glow(ell(tx_, ty_, 0.012), '#ffc060', 0.03, 1.0)
    D(cv, poly(tp([(0.42, 0), (0.30, 0.03), (0.26, 0), (0.30, -0.03)], 0.50, 0.50, 0.74, a)), '#1a2a3a')
    D(cv, poly(tp([(0.0, -0.075), (0.0, -0.05), (-0.44, -0.05), (-0.44, -0.075)], 0.50, 0.50, 0.74, a)), '#2a2e34')


@unit('sea', 'information', tod='storm', water='#2e4a62', clouds=0.5)
def hz_offshore_patrol_vessel(cv):
    t = hull(cv, 0.06, 0.40, 0.66, 0.035, '#2a5a9a', bow='raked', grad=False)                 # the fishing trawler, hailed
    S(cv, rect(0.10, 0.585, 0.17, 0.625), '#e8e4dc', bv=0.003, sh=0)
    thin(cv, lines([((0.32, 0.625), (0.32, 0.53)), ((0.32, 0.54), (0.26, 0.625)), ((0.24, 0.625), (0.24, 0.56))], mw(0.009, 0.0035)), '#d8a030', sh=0)
    cv.over('#ffffff', blur(rect(0.06, 0.655, 0.40, 0.665), 0.005) * 0.5)
    H = hull(cv, 0.96, 0.22, 0.84, 0.08, '#eeeeea', bow='raked', sheer=0.02, boot='#3a3e44')
    D(cv, H['m'] * poly([(0.38, 0.72), (0.44, 0.72), (0.36, 0.86), (0.30, 0.86)]), '#d0302a', ol=0.2)
    D(cv, H['m'] * poly([(0.46, 0.72), (0.48, 0.72), (0.40, 0.86), (0.38, 0.86)]), '#2a4a8a', ol=0.2)
    yt = box(cv, H, 0.40, 0.66, 0.12, '#e4e4e0', rake_f=0.35, win='#1e2a36')
    box(cv, H, 0.16, 0.40, 0.06, '#d8d8d4')
    thin(cv, line([(0.58, yt), (0.58, yt - 0.14)], mw(0.01, 0.004)), '#6a7078')
    S(cv, ell(0.58, yt - 0.14, 0.024, 0.012), '#f0f0ec', bv=0.004, gl=0.5, sh=0.1)
    gun(cv, at(H, 0.82)[0], at(H, 0.82)[1], 0.04, 0.03, 0.05, d=-1, col='#9aa2aa')
    foam(cv, H, bow=0.9, wake=0.5)
    cv.add('#ffffff', lines([((x, 0.86 + 0.035 * (i % 3)), (x + 0.05, 0.855 + 0.035 * (i % 3))) for i, x in enumerate(np.arange(0.0, 1.0, 0.07))], mw(0.007, 0.003)) * 0.4)


if __name__ == '__main__':
    run('icons_r11_ur', ICONS, 'r11_ur')
