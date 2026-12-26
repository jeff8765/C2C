"""Round 12 "Worldwright" - painter r12-art-c: batch KS (staging/KS/art_KS.tsv), the slow change of worlds.

Seven stage FEATURES (map features of Mars, the Moon and Venus; each picture is also the button of the feature's hand
build) and eight PROJECTS (icon + 720 x 480 splash from one scene, the @wonder decorator as round 11's projects).
Sober and real (rules 9 / 10): what the proposals describe - mirrors, sunshades, dark dust, test capsules, glass
roofs on masts - and no cities under glass, no fantasy. A project's icon shows its object; the splash shows the WORLD
CHANGING (in splash mode the body paints its own full-width scene; `if ICON:` branches choose the icon object).

    python icons_r12_ks.py [ids] [--procs 4]                                     -> art/out/r12_ks/ icons
    $env:PAINT_MODE='splash'; python icons_r12_ks.py; Remove-Item Env:PAINT_MODE  -> the eight splashes
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_world_b import tufts, blob
from icons_r11_wm import lens          # art fix r12
import kit_scenery as KS

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
W0, W1 = (XMIN, XMAX) if not ICON else (0.0, 1.0)


def feature(body_frame):
    """A map feature's button (also its hand build's): the body paints the whole close view; frame by body."""
    def deco(body):
        name = body.__name__

        def scene():
            cv = Canvas(seed_of(name))
            body(cv)
            return fin(cv, BODY_FRAME.get(body_frame, 'steel'))
        scene.__name__ = name
        ICONS[name] = scene
        return scene
    return deco


# ===================================================================================== helpers
def ground(cv, y, top, bottom, rough=0.3, scale=16, m=None):
    g = vgrad(top, bottom, y, 1.0)
    n = noise(cv.rng, scale, 3)
    cv.over(np.clip(g * (1 - rough / 2 + rough * n[..., None]), 0, 1), band(y, 1.05) if m is None else m)


def ground(cv, y, top, bottom, rough=0.3, scale=16, m=None):  # noqa: F811  (December 2026: the older one above stays as reference)
    return KS.free_ground(cv, y, top, bottom, rough, scale, m)


def pebbles(cv, x0, x1, y0, y1, n, r, col, persp=True):
    rng = cv.rng
    for _ in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        k = (0.4 + 0.6 * (y - y0) / max(y1 - y0, 1e-3)) if persp else 1.0
        rr = r * k * (0.5 + rng.random())
        S(cv, ell(x, y, rr, rr * 0.6), col, bv=rr * 0.5, gl=0.15, sh=0.3, ol=0.4)


def rock(cv, cx, base, w, h, col='#8a4a2e', seed_ang=0.0):
    pts = []
    for i, t in enumerate(np.linspace(math.pi, 2 * math.pi, 9)):
        k = 1.0 + 0.12 * math.sin(3 * t + seed_ang) + 0.08 * math.cos(5 * t)
        pts.append((cx + w / 2 * math.cos(t) * k, base + h * math.sin(t) * k))
    m = poly(pts + [(cx + w / 2, base + 0.01), (cx - w / 2, base + 0.01)])
    S(cv, m, rgrad(cx - w * 0.2, base - h * 0.7, w, lighten(col, 0.25), darken(col, 0.45)), bv=min(w, h) * 0.3, gl=0.15, sh=0.4, ol=0.5)
    return m


def frost(cv, m, n=160, r=0.006, a=0.9):
    rng = cv.rng
    ys, xs = np.nonzero(m > 0.5)
    if len(xs) == 0:
        return
    idx = rng.integers(0, len(xs), n)
    pts = [(XN[ys[i], xs[i]], YN[ys[i], xs[i]], r * (0.5 + rng.random()), r * (0.5 + rng.random())) for i in idx]
    cv.over('#f4f8fc', ells(pts) * a)


def rosette(cv, x, y, r, col, rim=None, lobes=9, ry=0.62):
    """A lichen rosette seen at a slant: a lobed disc, darker centre, pale growing rim."""
    pts = []
    rng = cv.rng
    amp = rng.uniform(0.6, 1.4, lobes + 1)
    for j, t in enumerate(np.linspace(0, 2 * math.pi, lobes * 6, endpoint=False)):
        lobe = amp[j // 6]
        k = 0.82 + 0.20 * lobe * abs(math.sin(lobes * t / 2)) ** 0.5
        pts.append((x + r * k * math.cos(t), y + r * ry * k * math.sin(t)))
    m = poly(pts)
    S(cv, m, rgrad(x, y, r, darken(col, 0.25), lighten(col, 0.15)), bv=r * 0.25, gl=0.25, sh=0.25, ol=0.45)
    D(cv, ring(x, y, r * 0.95, r * ry * 0.95, mw(0.008, 0.003)) * m, rim or lighten(col, 0.4))
    cv.mul(ell(x, y, r * 0.35, r * ry * 0.35) * m, 0.25)
    return m


def glass(cv, m, tint='#cfe8f8', a=0.30, glint=0.5, lattice=None):
    """A transparent pane over whatever is behind: tint, a soft highlight, optional lattice lines."""
    cv.over(tint, m * a)
    cv.add('#ffffff', m * np.clip(1.0 - np.abs((XN - YN * 0.6) - 0.1) * 3.0, 0, 1) * glint * 0.5)
    if lattice is not None:
        cv.over('#e8eef4', lattice * m * 0.75)


def vault(cv, x0, x1, base, h, inner='#5aa84a', light='#ffd890', ribs=10, tint='#cfe8f8'):
    """A long glass roof seen side-on: a low arch from x0 to x1 standing on base, green and lit underneath, ribs."""
    cx, w = (x0 + x1) / 2, (x1 - x0) / 2
    m = ell(cx, base, w, h) * band(-9, base)
    cv.over(inner, m * band(base - h * 0.25, base))
    cv.add(light, m * blur(band(base - h * 0.6, base), 0.02) * 0.35)
    lat = union(*[line([(x0 + (x1 - x0) * (i + 0.5) / ribs, base), (x0 + (x1 - x0) * (i + 0.5) / ribs, base - h * 1.1)], mw(0.006, 0.002))
                  for i in range(ribs)], ring(cx, base, w, h, mw(0.006, 0.002)), ring(cx, base, w * 0.98, h * 0.6, mw(0.004, 0.0016)))
    glass(cv, m, tint, 0.25, 0.6, lat)
    D(cv, ring(cx, base, w, h, mw(0.012, 0.004)) * band(-9, base), '#dfe6ec')
    return m


def mast(cv, x, base, h, w=0.012, col='#d8dde4'):
    S(cv, poly([(x - w, base), (x + w, base), (x + w * 0.4, base - h), (x - w * 0.4, base - h)]), col, bv=0.004, gl=0.4, sh=0.25, ol=0.5)


def fan(cv, top, pts, col='#c8ced6', w=None):
    thin(cv, lines([(top, p) for p in pts], w or mw(0.005, 0.0018)), col, sh=0.05, ol=0.25)


def glowline(cv, pts, w, col, core='#ffffff', strength=0.9, size=None, core_a=0.85):
    m = line(pts, w)
    cv.glow(m, col, size or w * 3.0, strength)
    cv.add(col, m * 0.8)
    cv.add(core, line(pts, w * 0.45) * core_a)
    return m


def beam(cv, p0, p1, w0, w1, col='#ffd870', a=0.55):
    """A broad soft beam of reflected sunlight from p0 (width w0) to p1 (width w1)."""
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    m = poly([(x0 + nx * w0, y0 + ny * w0), (x1 + nx * w1, y1 + ny * w1), (x1 - nx * w1, y1 - ny * w1), (x0 - nx * w0, y0 - ny * w0)])
    cv.add(col, blur(m, 0.01) * a)
    return m


def mirror(cv, cx, cy, rx, ry, ang=0.0, col='#f0c860'):
    """A vast thin orbital mirror: a gold-silver disc seen at a slant, faint spokes, a bright rim."""
    # art fix r12 (the mirrors read as flat cream discs): a mirror surface - dark sky reflected across most of it, a hard
    # bright band where it catches the Sun, a dark truss rim, spokes, and a glint
    m = rot(ell(cx, cy, rx, ry), ang, cx, cy)
    S(cv, m, rgrad(cx + rx * 0.3, cy + ry * 0.3, rx * 1.4, '#5a6478', '#1a1e2a'), bv=min(rx, ry) * 0.15, gl=0.9, sh=0.0, ol=0.6)
    band_ = rot(rect(cx - rx * 0.55, cy - ry * 1.2, cx + rx * 0.05, cy + ry * 1.2), 28, cx, cy)
    cv.add('#fff0c0', blur(band_ * m, min(rx, ry) * 0.18) * 0.95)
    cv.add(col, m * 0.25)
    sp = rot(union(*[line([(cx, cy), (cx + rx * math.cos(t), cy + ry * math.sin(t))], mw(0.004, 0.0015)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]]), ang, cx, cy)
    cv.over('#2a2e38', sp * m * 0.5)
    D(cv, rot(ring(cx, cy, rx, ry, mw(0.010, 0.0035)), ang, cx, cy), '#8a8e98')
    gx, gy = cx - rx * 0.25 * math.cos(math.radians(ang)), cy - rx * 0.25 * math.sin(math.radians(ang))
    glowdot(cv, gx, gy, min(rx, ry) * 0.18, '#fffbe8')
    cv.glow(m * 0.5, '#fff0b0', 0.02, 0.35)
    return m


def south_cap(cv, cx, cy, r, w=0.55, h=0.22, col='#f4f2ee'):
    """A white polar cap on the lower limb of a planet disc at (cx, cy, r)."""
    disc = ell(cx, cy, r)
    m = ell(cx + r * 0.05, cy + r * 0.86, r * w, r * h, soft=2.0) * disc
    cv.over(col, m)
    return m


def shade_screen(cv, cx, cy, r, n=9, ang=-20, col='#2a2a30', edge='#9aa0a8'):
    """A slatted sunshade seen nearly face-on: a round frame of parallel dark slats with thin gaps of light."""
    disc = ell(cx, cy, r)
    S(cv, disc, '#1a1a1e', bv=0.004, gl=0.1, sh=0.0, ol=0.5)
    gaps = rot(union(*[rect(cx - r, cy - r + (i + 0.5) * 2 * r / n - r * 0.015, cx + r, cy - r + (i + 0.5) * 2 * r / n + r * 0.015) for i in range(n)]), ang, cx, cy)
    cv.add('#ffd890', gaps * disc * 0.65)
    slats = sub(disc, gaps)
    cv.over(col, slats * 0.6)
    D(cv, ring(cx, cy, r, r, mw(0.014, 0.005)), edge)


def rover(cv, cx, base, s, body='#e8e4dc', d=1):
    """A six-wheeled pressurised rover in side view."""
    S(cv, rrect(cx - s * 0.5, base - s * 0.42, cx + s * 0.5, base - s * 0.14, s * 0.08), vgrad(lighten(body, 0.1), darken(body, 0.15), base - s * 0.42, base - s * 0.14),
      bv=0.008, gl=0.5, sh=0.3, ol=0.55)
    D(cv, rrect(cx + d * s * 0.18 - s * 0.14, base - s * 0.38, cx + d * s * 0.18 + s * 0.14, base - s * 0.27, s * 0.03), '#2a3a4a')
    D(cv, rect(cx - s * 0.5, base - s * 0.22, cx + s * 0.5, base - s * 0.19), '#c8642a')
    for k in (-0.34, 0.0, 0.34):
        S(cv, ell(cx + k * s, base - s * 0.09, s * 0.09), '#3a3a40', bv=0.006, gl=0.3, sh=0.25, ol=0.55)
        D(cv, ell(cx + k * s, base - s * 0.09, s * 0.035), '#9aa0a8')
    thin(cv, line([(cx - d * s * 0.35, base - s * 0.42), (cx - d * s * 0.35, base - s * 0.62)], mw(0.006, 0.002)), '#b8bec6')


def suited(cv, cx, base, s, d=1, pose='stand', coat='#eef0f2', **kw):
    return person(cv, cx, base, s, d=d, pose=pose, coat=coat, legs=kw.pop('legs', darken(coat, 0.08)), head='spacehelm', **kw)


def sundisc(cv, x, y, r, halo=2.6, col='#fff4d8'):
    cv.add('#ffcf70', np.clip(1 - np.hypot(XN - x, YN - y) / (r * halo * 2.2), 0, 1) ** 2 * 0.9)
    cv.add(col, ell(x, y, r * 1.25, soft=3.0) * 0.8)
    cv.over('#fffbee', ell(x, y, r, soft=1.5))


def capsule(cv, cx, cy, w, h, ang=0.0, inner='#5ab84a', soil='#a84a2a', buried=0.45):
    """A small transparent test capsule lying half buried in soil, a green film inside."""
    m = rot(rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, h / 2), ang, cx, cy)
    cv.over(darken(soil, 0.3), shift(m, 0.0, h * 0.08) * 0.5)
    S(cv, m, '#9ab8c8', bv=h * 0.3, gl=0.8, sh=0.2, ol=0.5)
    cv.over(vgrad('#c8e8f4', '#8ab0c4', cy - h / 2, cy + h / 2), m * 0.8)
    film = rot(rrect(cx - w * 0.42, cy - h * 0.1, cx + w * 0.42, cy + h * 0.36, h * 0.25), ang, cx, cy) * m
    cv.over(inner, film)
    cv.add('#d8ff9a', film * np.clip(noise(cv.rng, 60, 2) - 0.5, 0, 1) * 1.2)
    cv.add('#ffffff', rot(rrect(cx - w * 0.38, cy - h * 0.36, cx + w * 0.30, cy - h * 0.22, h * 0.07), ang, cx, cy) * 0.7)
    D(cv, rot(union(rect(cx - w * 0.5, cy - h * 0.5, cx - w * 0.42, cy + h * 0.5), rect(cx + w * 0.42, cy - h * 0.5, cx + w * 0.5, cy + h * 0.5)), ang, cx, cy) * m, '#b8bec6')
    # soil heaped over the lower part
    sm = blob([(cx - w * 0.75, cy + h * 0.55), (cx - w * 0.3, cy + h * 0.05), (cx + w * 0.2, cy + h * 0.15), (cx + w * 0.75, cy + h * 0.35), (cx + w * 0.8, cy + h), (cx - w * 0.8, cy + h)])
    S(cv, sm, vgrad(lighten(soil, 0.15), darken(soil, 0.2), cy, cy + h), bv=0.01, gl=0.1, sh=0.2, ol=0.4)
    return m


def small_dome(cv, cx, base, r, inner='#5ab84a', lit=True):
    m = ell(cx, base, r, r * 0.8) * band(-9, base)
    cv.over(inner, m * band(base - r * 0.35, base) * 0.9)
    if lit:
        cv.add('#b8ff90', m * band(base - r * 0.5, base) * 0.2)
    glass(cv, m, '#e0f0f8', 0.3, 0.7, ring(cx, base, r * 0.5, r * 0.8, mw(0.004, 0.0015)))
    D(cv, ring(cx, base, r, r * 0.8, mw(0.008, 0.003)) * band(-9, base), '#e8ecf0')
    D(cv, rect(cx - r * 1.02, base - r * 0.06, cx + r * 1.02, base + r * 0.04), '#a8aeb6')


def screen(cv, x0, y0, x1, y1, frame='#2a2a2e'):
    S(cv, rect(x0 - 0.01, y0 - 0.01, x1 + 0.01, y1 + 0.01), frame, bv=0.006, gl=0.2, sh=0.3, ol=0.55)
    cv.over('#06080c', rect(x0, y0, x1, y1))
    return rect(x0, y0, x1, y1)


def screen_glow(cv, m, col):
    cv.glow(m, col, 0.03, 0.35)


def chart(cv, x0, y0, x1, y1, paper='#f2ecd8', ink='#3a5a8a', curve=None):
    """A sheet of graph paper with a drawn curve (no figures)."""
    S(cv, rect(x0, y0, x1, y1), paper, bv=0.006, gl=0.2, sh=0.3, ol=0.5)
    gw = (x1 - x0) / 6
    g = lines([((x0 + gw * i, y0), (x0 + gw * i, y1)) for i in range(1, 6)] + [((x0, y0 + gw * i), (x1, y0 + gw * i)) for i in range(1, int((y1 - y0) / gw) + 1)], mw(0.003, 0.0012))
    cv.over('#a8c8b8', g * rect(x0, y0, x1, y1) * 0.6)
    pts = curve or [(x0 + (x1 - x0) * t, y1 - (y1 - y0) * (0.12 + 0.72 * (1 - math.exp(-3.2 * t)))) for t in np.linspace(0.05, 0.95, 14)]
    thin(cv, line(pts, mw(0.012, 0.004)), ink, sh=0.0, ol=0.2)
    D(cv, union(line([(x0 + gw * 0.5, y0 + 0.01), (x0 + gw * 0.5, y1 - gw * 0.5)], mw(0.006, 0.002)), line([(x0 + gw * 0.5, y1 - gw * 0.5), (x1 - 0.01, y1 - gw * 0.5)], mw(0.006, 0.002))), '#2a2a2a')


def mars_disc(cv, cx, cy, r, light=(-0.55, -0.6), cap=True, craters=3):
    d = K.planet(cv, cx, cy, r, 'mars', light=light, craters=craters)
    if not craters:     # dark albedo markings instead of craters
        cv.mul(np.clip(noise(cv.rng, 5, 3) - 0.52, 0, 1) * d * band(-9, cy + r * 0.55), 1.1)
    if cap:
        south_cap(cv, cx, cy, r)
    return d


def venus_sky(cv, hz, top='#3a3230', bottom='#a8784a'):
    cv.fill(vgrad(top, bottom, 0.0, hz))


# ===================================================================================== seven stage features
@feature('mars')
def hz_feat_thaw_fields(cv):
    """Close view of red ground cracked by a dark wet seep and a small brine pool with a white salt rim; thin frost in
    the shadow of a rock."""
    cv.fill(vgrad('#c88a5a', '#e8b888', 0.0, 0.22))
    ground(cv, 0.2, '#c06a3e', '#8a3e22', 0.3, 18)
    # dark wet seep: branching cracks running down to the pool
    seep = union(taper([(0.24, 0.24), (0.30, 0.36), (0.36, 0.48), (0.44, 0.64)], 0.02, 0.10),
                 taper([(0.60, 0.28), (0.58, 0.42), (0.54, 0.60)], 0.02, 0.09),
                 taper([(0.06, 0.44), (0.20, 0.54), (0.36, 0.66)], 0.02, 0.08))
    seep = seep * np.clip(0.55 + noise(cv.rng, 40, 2), 0, 1)
    cv.over('#4a2014', blur(seep, 0.02) * 0.8)
    cv.over('#2a100a', blur(seep, 0.006) * 0.45)
    cv.add('#ffc8a0', blur(seep, 0.01) * np.clip(noise(cv.rng, 70, 1) - 0.62, 0, 1) * 1.2)     # wet glints
    # the brine pool with its salt rim
    pool = blob([(0.30, 0.70), (0.46, 0.62), (0.66, 0.64), (0.76, 0.74), (0.66, 0.84), (0.42, 0.86), (0.28, 0.80)])
    S(cv, pool, '#f2eee4', bv=0.01, gl=0.3, sh=0.25, ol=0.45)
    inner = blob([(0.34, 0.71), (0.47, 0.655), (0.64, 0.67), (0.72, 0.74), (0.64, 0.81), (0.44, 0.83), (0.32, 0.78)])
    cv.over(vgrad('#5a3a34', '#2a1a1e', 0.65, 0.84), inner)
    cv.add('#ffd8b8', blur(ell(0.52, 0.70, 0.12, 0.02), 0.01) * 0.45)
    # a rock with frost in its shadow
    rock(cv, 0.80, 0.46, 0.26, 0.16, '#8a3e24', 1.0)
    sh = blob([(0.68, 0.46), (0.92, 0.46), (0.98, 0.52), (0.74, 0.53)])
    cv.mul(sh, 0.35)
    frost(cv, sh, 70, 0.007, 0.85)
    pebbles(cv, 0.0, 1.0, 0.25, 0.98, 18, 0.014, '#9a4a2a')


@feature('mars')
def hz_feat_lichen_fields(cv):
    """A palm-sized patch of red Martian soil carrying orange and yellow lichen rosettes and a black-green crust,
    frost grains around it."""
    cv.fill('#a8502c')
    ground(cv, 0.0, '#b85a32', '#8a3e22', 0.35, 20)
    pebbles(cv, 0.0, 1.0, 0.04, 0.98, 30, 0.014, '#9a4a2a', persp=False)
    # black-green crust in patches
    crust = union(blob([(0.06, 0.62), (0.22, 0.52), (0.42, 0.58), (0.50, 0.74), (0.32, 0.86), (0.10, 0.80)]),
                  blob([(0.58, 0.14), (0.78, 0.10), (0.94, 0.22), (0.86, 0.36), (0.64, 0.30)]))
    S(cv, crust, '#2a3424', bv=0.01, gl=0.1, sh=0.15, ol=0.35)
    cv.add('#5a7a3a', crust * np.clip(noise(cv.rng, 50, 2) - 0.45, 0, 1) * 0.9)
    # the rosettes
    for (x, y, r, c) in ((0.38, 0.34, 0.17, '#e8862a'), (0.70, 0.62, 0.15, '#e8c83a'), (0.22, 0.70, 0.10, '#d8a030'),
                         (0.78, 0.30, 0.08, '#e8862a'), (0.56, 0.84, 0.09, '#c8c040'), (0.14, 0.28, 0.07, '#e8c83a')):
        rosette(cv, x, y, r, c)
    # frost grains around the edges
    frost(cv, sub(band(0.0, 1.0), blur(union(crust, ell(0.5, 0.5, 0.42, 0.42)), 0.03)), 120, 0.006, 0.8)


@feature('moon')
def hz_feat_roofed_vales(cv):
    """A shallow lunar valley seen at a low angle under a black sky, closed by a long glass roof on slender masts,
    warm light and a strip of green inside."""
    hz = 0.40
    cv.fill(vgrad('#02030a', '#0c1020', 0.0, hz))
    K.stars(cv, 25, region=lambda x, y: y < hz - 0.05)
    S(cv, poly([(XL, 0.30), (0.10, 0.33), (0.36, hz + 0.02), (XL, hz + 0.10)]), vgrad('#a8a8a2', '#5a5a56', 0.3, 0.5), bv=0.02, gl=0.1, sh=0.0, ol=0.4)
    S(cv, poly([(XR, 0.28), (0.90, 0.31), (0.64, hz + 0.02), (XR, hz + 0.10)]), vgrad('#9a9a94', '#55554f', 0.28, 0.5), bv=0.02, gl=0.1, sh=0.0, ol=0.4)
    ground(cv, hz, '#8a8a84', '#5a5a56', 0.25, 18)
    # the vault: arched ribs shrinking toward the valley's far end (vanishing point vx, vy)
    vx, vy = 0.62, hz + 0.02
    ts = [1.0, 0.72, 0.52, 0.37, 0.26, 0.18, 0.12]
    def arch_at(t):
        return vx + (0.30 - vx) * t, vy + (0.92 - vy) * t, 0.06 + 0.40 * t, 0.04 + 0.42 * t     # cx, base, half-width, height
    cx0, b0, w0, h0 = arch_at(1.0)
    cxf, bf, wf, hf = arch_at(ts[-1])
    hull = union(poly([(cx0 - w0, b0), (cxf - wf, bf), (cxf - wf * 0.3, bf - hf), (cx0 - w0 * 0.3, b0 - h0), (cx0 + w0 * 0.3, b0 - h0), (cxf + wf * 0.3, bf - hf), (cxf + wf, bf), (cx0 + w0, b0)]),
                 ell(cx0, b0, w0, h0) * band(-9, b0), ell(cxf, bf, wf, hf) * band(-9, bf))
    # inside: green floor strip and warm light
    floor = poly([(cx0 - w0 * 0.85, b0), (cxf - wf * 0.8, bf), (cxf + wf * 0.8, bf), (cx0 + w0 * 0.85, b0)])
    cv.over(vgrad('#3a8a2a', '#6ac040', bf, b0), floor)
    cv.over('#3a7ab8', poly([(cx0 - w0 * 0.1, b0), (cxf, bf), (cxf + wf * 0.15, bf), (cx0 + w0 * 0.3, b0)]) * 0.8)
    cv.add('#ffc070', blur(hull, 0.03) * 0.6)
    for t in (0.8, 0.55, 0.35, 0.22):
        x, b, w, h = arch_at(t)
        glowdot(cv, x - w * 0.5, b - 0.01, 0.006 + 0.006 * t, '#ffe0a0')
        glowdot(cv, x + w * 0.45, b - 0.015, 0.005 + 0.006 * t, '#ffe0a0')
    ribs = Z()
    for t in ts:
        x, b, w, h = arch_at(t)
        ribs = union(ribs, ring(x, b, w, h, mw(0.006 + 0.008 * t, 0.003)) * band(-9, b))
    ribs = union(ribs, line([(cx0, b0 - h0), (cxf, bf - hf)], mw(0.008, 0.003)), line([(cx0 - w0 * 0.7, b0 - h0 * 0.7), (cxf - wf * 0.7, bf - hf * 0.7)], mw(0.006, 0.002)),
                 line([(cx0 + w0 * 0.7, b0 - h0 * 0.7), (cxf + wf * 0.7, bf - hf * 0.7)], mw(0.006, 0.002)))
    glass(cv, hull, '#d8ecf8', 0.22, 0.6)
    S(cv, ribs, '#e4e8ee', bv=0.003, gl=0.4, sh=0.2, ol=0.4)
    # two slender masts with fan cables over the roof
    for t in (0.75, 0.32):
        x, b, w, h = arch_at(t)
        top = (x + w * 0.9, b - h - 0.10 * t - 0.06)
        mast(cv, x + w * 0.9, b, b - top[1], w=0.004 + 0.008 * t)
        fan(cv, top, [(x - w * 0.6, b - h * 0.8), (x - w * 0.1, b - h), (x + w * 0.4, b - h * 0.9)])


@feature('moon')
def hz_feat_lunar_heath(cv):
    """Dwarf heather and moss cushions on grey lunar soil under a pale blue-black sky, the Earth low on the horizon."""
    hz = 0.36
    cv.fill(vgrad('#0a1028', '#3a5070', 0.0, hz))
    K.planet(cv, 0.74, hz - 0.03, 0.10, 'earth')
    ground(cv, hz - 0.01, '#9a9a94', '#6a6a64', 0.3, 18)
    S(cv, blob([(XL, hz + 0.02), (0.2, hz - 0.02), (0.5, hz + 0.01), (0.62, hz + 0.04), (XL, hz + 0.06)]), '#8a8a84', bv=0.01, gl=0.05, sh=0.0, ol=0.3)
    pebbles(cv, 0.0, 1.0, hz + 0.05, 0.98, 10, 0.012, '#7a7a74')
    rng = cv.rng

    def cushion(x, y, r):
        m = ell(x, y, r, r * 0.6) * band(-9, y + r * 0.1)
        S(cv, m, vgrad('#7ab040', '#2a5a22', y - r * 0.6, y), bv=r * 0.4, gl=0.25, sh=0.35, ol=0.45)
        cv.add('#b8e880', m * np.clip(noise(rng, 90, 1) - 0.5, 0, 1) * 1.4)

    # art fix r12: the heather was drawn as fans of stems (read as combs): now low rounded bushes - a dark woody clump,
    # its top crowded with small purple bells; the sedge a soft golden tussock
    def heather(x, y, h, col='#4a5a2a', flower='#d86ac0'):
        m = union(ell(x, y - h * 0.32, h * 0.62, h * 0.36), ell(x - h * 0.32, y - h * 0.20, h * 0.36, h * 0.24),
                  ell(x + h * 0.34, y - h * 0.18, h * 0.34, h * 0.22)) * band(-9, y)
        S(cv, m, vgrad('#6a7a3a', '#2a3018', y - h * 0.7, y), bv=h * 0.18, gl=0.2, sh=0.4, ol=0.5)
        top = m * np.clip((y - h * 0.10 - YN) / (h * 0.5), 0, 1)
        cv.over(flower, top * np.clip(noise(rng, 110, 1) - 0.32, 0, 1) * 3.2)
        cv.add('#ffd8f0', top * np.clip(noise(rng, 140, 1) - 0.62, 0, 1) * 1.6)

    def sedge(x, y, h, col='#b89a4a'):
        m = ell(x, y - h * 0.22, h * 0.40, h * 0.26) * band(-9, y)
        S(cv, m, vgrad('#d8c07a', '#7a6a30', y - h * 0.5, y), bv=h * 0.15, gl=0.3, sh=0.35, ol=0.45)
        cv.add('#fff0b0', m * np.clip(noise(rng, 120, 1) - 0.55, 0, 1) * 1.2)
    cushion(0.14, 0.52, 0.07)
    sedge(0.42, 0.50, 0.08)
    heather(0.66, 0.52, 0.08, '#7a5a3a', '#e8c0e0')
    cushion(0.88, 0.58, 0.08)
    heather(0.28, 0.70, 0.14)
    cushion(0.56, 0.72, 0.12)
    sedge(0.84, 0.76, 0.14)
    cushion(0.14, 0.92, 0.16)
    heather(0.48, 0.94, 0.22)
    cushion(0.82, 0.96, 0.15)


def cracked(cv, hz, n=34, w=0.010):
    """A crack network on a plain in perspective: Voronoi cell edges in a ground plane, squeezed toward the horizon.
    Returns the crack mask."""
    rng = cv.rng
    gx = rng.uniform(-0.6, 1.6, n)            # ground plane: x across, z = depth 0 (near) .. 1 (far)
    gz = rng.uniform(0.0, 1.0, n)
    # screen -> ground: y = hz + (1 - hz) * (1 - z) ** 2 ; x_screen = 0.5 + (x - 0.5) * (1 - 0.7 z)
    yy = np.clip((YN - hz) / (1 - hz), 1e-3, 1.0)
    z = 1 - np.sqrt(yy)
    xg = 0.5 + (XN - 0.5) / (1 - 0.7 * z)
    d = np.stack([np.hypot((xg - gx[i]) * 1.0, (z - gz[i]) * 2.2) for i in range(n)])
    d.sort(axis=0)
    edge = d[1] - d[0]
    m = np.clip(1.0 - edge / (w * (0.4 + 1.6 * yy)), 0, 1) * (YN > hz + 0.01)
    return m.astype(np.float32)


@feature('venus')
def hz_feat_cooling_crust(cv):
    """Cracked black basalt plain with faint dull-red seams under a dim orange sky darkened by a distant shade."""
    hz = 0.34
    venus_sky(cv, hz, '#2a2420', '#9a6a3a')
    cv.add('#ffb060', blur(ell(0.5, hz, 0.7, 0.08), 0.05) * 0.4)
    ground(cv, hz, '#3a3634', '#16141a', 0.25, 14)
    cr = cracked(cv, hz)
    cv.add('#5a524a', shift(cr, 0.0, -0.006) * 0.5)               # a lit upper lip on each plate
    cv.glow(cr, '#ff4a1a', 0.02, 0.55)
    cv.over('#a8301a', cr * 0.9)
    cv.add('#ff9050', cr * cr * 0.4)
    for (x, y) in ((0.30, 0.74), (0.72, 0.56)):
        cv.over('#d8c8b8', union(*[ell(x + 0.02 * i, y - 0.05 * i, 0.02 + 0.012 * i, soft=4.0) for i in range(4)]) * 0.35)


@feature('venus')
def hz_feat_carbon_snowfields(cv):
    """White-blue drifts of carbon dioxide snow on a dark plain, one block cut out of a drift, a grey sky."""
    hz = 0.36
    cv.fill(vgrad('#4a4c52', '#9a9ca2', 0.0, hz))
    ground(cv, hz, '#3a3a3e', '#1e1e24', 0.2, 14)
    for (x, y, w, h) in ((0.12, 0.52, 0.42, 0.10), (0.78, 0.48, 0.46, 0.09), (0.46, 0.86, 0.80, 0.22)):
        m = blob([(x - w / 2, y), (x - w * 0.2, y - h), (x + w * 0.15, y - h * 0.85), (x + w / 2, y), (x + w / 2, y + 0.02), (x - w / 2, y + 0.02)])
        S(cv, m, vgrad('#ffffff', '#b8d0e4', y - h, y), bv=0.03, gl=0.3, sh=0.3, ol=0.4)
        cv.over('#9ab4cc', m * band(y - h * 0.35, y + 0.02) * 0.35)
    # the cut: a rectangular notch in the big drift with sharp faces, a block lying beside it
    cut = poly([(0.40, 0.68), (0.58, 0.68), (0.58, 0.86), (0.40, 0.86)])
    cv.over('#7a9ab8', cut)
    cv.over('#a8c4dc', poly([(0.40, 0.68), (0.44, 0.71), (0.44, 0.86), (0.40, 0.86)]))
    cv.over('#5a7896', poly([(0.44, 0.71), (0.58, 0.71), (0.58, 0.86), (0.44, 0.86)]) * 0.6)
    blk = poly([(0.66, 0.88), (0.84, 0.86), (0.86, 0.94), (0.68, 0.97)])
    S(cv, blk, vgrad('#ffffff', '#b8d0e8', 0.86, 0.97), bv=0.012, gl=0.5, sh=0.4, ol=0.5)
    S(cv, poly([(0.66, 0.88), (0.84, 0.86), (0.82, 0.82), (0.65, 0.84)]), '#f4fbff', bv=0.008, gl=0.6, sh=0.0, ol=0.45)
    rock(cv, 0.86, 0.50, 0.12, 0.06, '#4a4a50', 2.0)
    frost(cv, band(0.40, 0.98), 60, 0.004, 0.6)


@feature('venus')
def hz_feat_temperate_basins(cv):
    """A small blue lake in a terraced ochre basin, green fields on its banks, under a pale yellow sky."""
    hz = 0.30
    cv.fill(vgrad('#e8d08a', '#f8ecc4', 0.0, hz))
    ground(cv, hz, '#d8a85a', '#a8783a', 0.2, 12)
    # terraces: concentric ellipse steps around the lake
    cx, cy = 0.50, 0.64
    for i, (rx, ry, c) in enumerate(((0.62, 0.30, '#c89a52'), (0.52, 0.25, '#b88a48'), (0.43, 0.205, '#a87a40'))):
        m = ell(cx, cy, rx, ry)
        S(cv, m, c, bv=0.01, gl=0.1, sh=0.15, ol=0.35)
        if i < 2:
            cv.over('#6aa83a', m * sub(ell(cx, cy, rx, ry), ell(cx, cy + 0.012, rx - 0.07, ry - 0.04)) * band(cy - ry, cy + 0.1) * 0.85)
    # green field strips on the near bank
    for k in range(4):
        cv.over(('#7ab83a', '#5a9a2a', '#8ac848', '#4a8a28')[k], poly([(0.08 + 0.21 * k, 0.86), (0.27 + 0.21 * k, 0.86), (0.30 + 0.21 * k, 0.98), (0.05 + 0.21 * k, 0.98)]) * 0.9)
    lake = ell(cx, cy, 0.30, 0.13)
    cv.over(vgrad('#6ac0e8', '#2a6aa8', cy - 0.13, cy + 0.13), lake)
    cv.add('#ffffff', lake * np.clip(noise(cv.rng, 26, 2) - 0.6, 0, 1) * 1.0)
    D(cv, ring(cx, cy, 0.30, 0.13, mw(0.008, 0.003)), '#e8d8a8')
    tufts(cv, cv.rng, 0.22, 0.78, cy - 0.15, cy - 0.11, 20, 0.03, '#4a7a2a', w=mw(0.006, 0.003))


# ===================================================================================== eight projects
@wonder('information', 'mars', people='none', horizon=0.52)
def hz_proj_life_detection_survey(cv):
    """Icon: a lander's robot arm lifting a scoop of red soil into an open sample port, a sealed test chamber beside it.
    Splash: the clean-room laboratory of a Martian base - suited scientists behind glass watch sealed sample chambers
    fed by a robot arm, screens show magnified red grains; through a window the pink plain and a parked rover."""
    if ICON:
        ground(cv, 0.52, '#b85a32', '#7a3a20', 0.3, 16)
        pebbles(cv, 0.0, 1.0, 0.56, 0.98, 14, 0.016, '#8a4426')
        # the lander deck with an open sample port (left) and a sealed chamber (right)
        S(cv, rect(0.04, 0.50, 0.70, 0.66), vgrad('#e8e4d8', '#a8a49a', 0.5, 0.66), bv=0.01, gl=0.5, sh=0.35, ol=0.55)
        S(cv, poly([(0.06, 0.66), (0.68, 0.66), (0.64, 0.72), (0.10, 0.72)]), '#d8a84a', bv=0.006, gl=0.8, sh=0.3, ol=0.5)
        S(cv, rect(0.12, 0.44, 0.34, 0.52), '#c8ccd2', bv=0.006, gl=0.5, sh=0.25, ol=0.55)
        D(cv, rect(0.15, 0.445, 0.31, 0.49), '#1a1a20', depth=-1)                           # the open port
        S(cv, rrect(0.44, 0.30, 0.64, 0.52, 0.03), vgrad('#f2f2f0', '#b8bcc4', 0.3, 0.52), bv=0.012, gl=0.6, sh=0.3, ol=0.55)   # sealed chamber
        D(cv, union(rect(0.44, 0.36, 0.64, 0.38), rect(0.44, 0.44, 0.64, 0.46)), '#8a9098')
        glowdot(cv, 0.60, 0.33, 0.012, '#5aff8a')
        # the arm: shoulder on the deck at the right, elbow high, the scoop over the port
        sx, sy = 0.66, 0.50
        ex, ey = 0.80, 0.18
        wx, wy = 0.36, 0.22
        S(cv, line([(sx, sy), (ex, ey)], mw(0.04, 0.016)), '#e8e8ea', bv=0.01, gl=0.6, sh=0.3, ol=0.55)
        S(cv, line([(ex, ey), (wx, wy)], mw(0.032, 0.012)), '#e8e8ea', bv=0.01, gl=0.6, sh=0.3, ol=0.55)
        for (x, y, r) in ((sx, sy, 0.035), (ex, ey, 0.03)):
            S(cv, ell(x, y, r), '#5a6068', bv=0.006, gl=0.4, sh=0.2, ol=0.55)
        scoop = poly([(wx - 0.10, wy + 0.02), (wx + 0.02, wy - 0.01), (wx + 0.02, wy + 0.07), (wx - 0.08, wy + 0.08)])
        S(cv, scoop, '#9aa0a8', bv=0.008, gl=0.6, sh=0.3, ol=0.6)
        S(cv, ell(wx - 0.04, wy + 0.01, 0.07, 0.03) * band(-9, wy + 0.02), '#b85a32', bv=0.01, gl=0.1, sh=0.0, ol=0.45)
        cv.over('#a8502c', ells([(wx - 0.08 + 0.015 * i, wy + 0.10 + 0.05 * (i % 3), 0.008, 0.008) for i in range(5)]))   # grains falling
        return
    # ---- splash: the clean room
    cv.fill(vgrad('#c4d4e0', '#9aacbc', 0.0, 0.70))
    cv.over(vgrad('#6a747e', '#3a4048', 0.70, 1.0), band(0.70, 1.05))
    # the window at the right: the pink plain and a parked rover
    win = rect(0.92, 0.12, 1.22, 0.52)
    cv.over(vgrad('#c89a80', '#e8c0a0', 0.12, 0.40), win)
    cv.over(vgrad('#c87a52', '#a8583a', 0.40, 0.52), rect(0.92, 0.40, 1.22, 0.52))
    rover(cv, 1.08, 0.48, 0.12)
    S(cv, sub(rect(0.90, 0.10, 1.24, 0.54), win), '#dfe4e8', bv=0.01, gl=0.3, sh=0.3, ol=0.5)
    # the glass wall across the room; behind it the bench of sealed chambers and the robot arm
    S(cv, rect(XL, 0.50, 0.88, 0.62), '#d8dce2', bv=0.008, gl=0.3, sh=0.3, ol=0.5)                         # bench
    for i, x in enumerate(np.arange(-0.10, 0.80, 0.11)):
        S(cv, rrect(x - 0.035, 0.36, x + 0.035, 0.50, 0.02), vgrad('#f8f8f6', '#b8bec6', 0.36, 0.5), bv=0.01, gl=0.6, sh=0.25, ol=0.5)
        glowdot(cv, x, 0.39, 0.006, '#5aff8a' if i % 3 else '#ffb040')
        D(cv, rect(x - 0.035, 0.44, x + 0.035, 0.455), '#8a9098')
    S(cv, line([(0.62, 0.50), (0.70, 0.22)], 0.025), '#f0f0f0', bv=0.008, gl=0.5, sh=0.3, ol=0.5)
    S(cv, line([(0.70, 0.22), (0.50, 0.28)], 0.02), '#f0f0f0', bv=0.008, gl=0.5, sh=0.3, ol=0.5)
    S(cv, ell(0.70, 0.22, 0.022), '#5a6068', bv=0.006, sh=0.2)
    S(cv, poly([(0.46, 0.28), (0.52, 0.26), (0.52, 0.31), (0.47, 0.32)]), '#9aa0a8', bv=0.006, gl=0.5, sh=0.2, ol=0.5)
    cv.over('#b85a32', ell(0.49, 0.285, 0.02, 0.01))
    # screens on the wall above: magnified red grains
    for i, x0 in enumerate((-0.18, 0.12)):
        m = screen(cv, x0, 0.08, x0 + 0.22, 0.26)
        for j in range(7):
            gx, gy = x0 + 0.03 + 0.16 * cv.rng.random(), 0.11 + 0.12 * cv.rng.random()
            cv.over(('#c8643a', '#a84a2a', '#e08a5a')[j % 3], ell(gx, gy, 0.015 + 0.012 * cv.rng.random(), 0.012) * m)
        screen_glow(cv, m, '#ff8a5a')
    glass(cv, rect(XL, 0.04, XR, 0.70), '#e0f0f8', 0.18, 0.5)
    S(cv, union(*[rect(x - 0.012, 0.0, x + 0.012, 0.72) for x in np.arange(XL + 0.33, XR, 0.42)], rect(XL, 0.68, XR, 0.73), rect(XL, 0.0, XR, 0.03)),
      '#5a646e', bv=0.006, gl=0.4, sh=0.35, ol=0.55)                                        # the glass wall's frame and sill
    # the scientists in white suits, seen from behind / three-quarter, watching
    for (x, s, d, c) in ((0.02, 0.44, 1, '#f4f6f8'), (0.30, 0.48, 1, '#eef2f4'), (0.58, 0.42, -1, '#f2f4f6'), (-0.18, 0.40, 1, '#e8eef2'), (1.06, 0.46, -1, '#eef2f6')):
        P = person(cv, x, 0.98, s, d=d, pose='stand' if d > 0 else 'hold', coat=c, legs='#d4dae0', head='hood', headc='#f4f6f8', weapon_='tablet' if d < 0 else None)
        hx, hy = P['h']
        S(cv, ell(hx + d * s * 0.025, hy + s * 0.005, s * 0.05, s * 0.04), '#3a5a7a', bv=0.006, gl=0.9, sh=0.0, ol=0.5)    # the visor
    cv.add('#fff8e8', blur(ell(0.4, 0.0, 0.9, 0.12), 0.05) * 0.3)


@wonder('atomic', 'space', people='none')
def hz_proj_grand_survey_inner_planets(cv):
    """Icon: three planet discs side by side - rust Mars, grey Moon, yellow-white Venus - and a thin probe trajectory
    looping past them on dark blue. Splash: a late-twentieth-century mission control hall comparing the three."""
    if ICON:
        cv.fill(rgrad(0.5, 0.45, 0.8, '#1a2a5a', '#06081a'))
        K.stars(cv, 30)
        traj = [(0.04, 0.80), (0.20, 0.70), (0.30, 0.48), (0.42, 0.36), (0.55, 0.42), (0.66, 0.58), (0.80, 0.56), (0.90, 0.36), (0.96, 0.20)]
        glowline(cv, bez_pts(traj), mw(0.008, 0.003), '#7ad8ff', strength=0.5)
        K.planet(cv, 0.22, 0.56, 0.15, 'venus')
        K.planet(cv, 0.52, 0.66, 0.13, 'moon')
        mars_disc(cv, 0.78, 0.44, 0.15)
        S(cv, rect(0.91, 0.17, 0.95, 0.21), '#d8a84a', bv=0.004, gl=0.6, sh=0.1, ol=0.5)
        return
    # ---- splash: the control hall
    cv.fill(vgrad('#1a1c22', '#2a2a2e', 0.0, 0.62))
    cv.over(vgrad('#3a342c', '#1e1a16', 0.62, 1.0), band(0.62, 1.05))
    # the three wall screens
    for (x0, body) in ((-0.20, 'venus'), (0.30, 'mars'), (0.80, 'moon')):
        m = screen(cv, x0, 0.06, x0 + 0.40, 0.42)
        cx, cy, r = x0 + 0.20, 0.24, 0.15
        if body == 'venus':      # Venus in ultraviolet: pale disc with dark Y-shaped cloud bands
            K.planet(cv, cx, cy, r, 'venus', base='#d8dce8', bands=[(-0.3, 0.0, '#7a84a8', 0.6), (0.2, 0.45, '#8a92b0', 0.5)], atmo='#c8d4ff')
            cv.over('#6a7498', rot(poly([(cx - r, cy - 0.01), (cx + r * 0.2, cy - 0.03), (cx + r * 0.2, cy + 0.02), (cx - r, cy + 0.05)]), 15, cx, cy) * ell(cx, cy, r) * 0.45)
        elif body == 'mars':     # a global mosaic: the disc with seams of the photo tiles
            mars_disc(cv, cx, cy, r, cap=True)
            cv.over('#2a2a2a', lines([((cx - r + 0.05 * i, cy - r), (cx - r + 0.05 * i, cy + r)) for i in range(1, 6)], mw(0.004, 0.0012)) * ell(cx, cy, r) * 0.35)
        else:
            K.planet(cv, cx, cy, r, 'moon')
        screen_glow(cv, m, '#9ab8ff' if body == 'venus' else '#ffb07a' if body == 'mars' else '#d8d8d8')
    # warm lamp pools
    for x in (0.0, 0.5, 1.0):
        cv.add('#ffc070', blur(ell(x, 0.80, 0.22, 0.08), 0.04) * 0.45)
    # rows of consoles with period monitors and the engineers' backs
    for row, (y, s) in enumerate(((0.66, 0.85), (0.86, 1.0))):
        S(cv, rect(XL, y, XR, y + 0.10 * s), vgrad('#8a8a84', '#4a4a46', y, y + 0.1 * s), bv=0.008, gl=0.3, sh=0.35, ol=0.55)
        for x in np.arange(XL + 0.08, XR, 0.22):
            S(cv, rect(x - 0.05 * s, y - 0.09 * s, x + 0.05 * s, y + 0.005), '#c8c0a8', bv=0.006, gl=0.3, sh=0.25, ol=0.5)
            mm = rect(x - 0.04 * s, y - 0.08 * s, x + 0.04 * s, y - 0.015 * s)
            cv.over('#0a1a10', mm)
            cv.over('#4aff7a', lines([((x - 0.035 * s, y - 0.07 * s + 0.012 * k * s), (x + (0.01 * (k % 3)) * s, y - 0.07 * s + 0.012 * k * s)) for k in range(5)], mw(0.003, 0.0012)) * mm * 0.8)
            cv.glow(mm, '#4aff7a', 0.01, 0.25)
        if row == 1:
            busts(cv, list(np.arange(XL + 0.19, XR, 0.22)), y - 0.02, 0.16, ['#e8e4d8', '#5a6a8a', '#e8e0c8', '#7a5a3a', '#d8dce0', '#4a5a4a', '#e0d8c8'])
    # two engineers standing at the front comparing a chart
    person(cv, 0.36, 0.99, 0.36, d=1, pose='hold', coat='#f0ece0', legs='#3a3a40', head='hair')
    person(cv, 0.62, 0.99, 0.36, d=-1, pose='hold', coat='#5a6a7a', legs='#2a2a30', head='hair')
    chart(cv, 0.44, 0.70, 0.54, 0.80)


def bez_pts(pts, n=60):
    """Catmull-Rom points through pts."""
    out = []
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, max(2, n // (len(pts) - 1)), endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2 + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3) for k in (0, 1)))
    out.append(pts[-1])
    return out


@wonder('atomic', 'space', people='none')
def hz_proj_dark_polar_caps(cv):
    """Icon: a white polar cap seen from above with a dark smudge of dust spreading over part of it, a chart line
    beside it. Splash: a planetary science office of the 1970s - Mars globe, blackboard of energy-balance sums,
    fan-fold printouts and a slide projector showing a Mariner 9 photograph of the south polar cap."""
    if ICON:
        cv.fill(vgrad('#04050c', '#0c1024', 0.0, 1.0))
        K.stars(cv, 25)
        cx, cy, r = 0.48, 0.52, 0.40
        d = K.planet(cv, cx, cy, r, 'mars', bands=[], craters=4, light=(-0.4, -0.5))     # seen over the pole
        cap = blob([(cx - 0.22, cy), (cx - 0.12, cy - 0.20), (cx + 0.08, cy - 0.22), (cx + 0.22, cy - 0.06), (cx + 0.18, cy + 0.16), (cx - 0.02, cy + 0.22), (cx - 0.20, cy + 0.14)])
        S(cv, cap, rgrad(cx - 0.06, cy - 0.06, 0.3, '#ffffff', '#d4d8de'), bv=0.03, gl=0.3, sh=0.25, ol=0.4)
        sp = union(*[arc(cx, cy, 0.05 + 0.04 * i, 0.05 + 0.04 * i, 40 * i, 40 * i + 150, mw(0.012, 0.004)) for i in range(5)])
        cv.over('#9a8a84', sp * cap * 0.7)                                           # the spiral troughs
        dust = blob([(cx - 0.20, cy + 0.02), (cx - 0.08, cy - 0.04), (cx + 0.04, cy + 0.04), (cx + 0.02, cy + 0.18), (cx - 0.14, cy + 0.16)])
        cv.over('#2e2622', blur(dust, 0.02) * cap * 0.9)
        cv.over('#5a3a2a', blur(dust, 0.04) * cap * 0.4)
        chart(cv, 0.72, 0.62, 0.93, 0.91, curve=None)
        return
    # ---- splash: the office
    cv.fill(vgrad('#8a6a48', '#5a4230', 0.0, 0.72))                        # wood panelling
    cv.over('#4a3424', lines([((x, 0.0), (x, 0.72)) for x in np.arange(XL, XR, 0.16)], mw(0.004, 0.002)) * 0.5)
    cv.over(vgrad('#6a5a48', '#3a3028', 0.72, 1.0), band(0.72, 1.05))
    # the blackboard with chalk curves and strokes (no figures)
    bb = rect(0.06, 0.08, 0.66, 0.50)
    S(cv, rect(0.04, 0.06, 0.68, 0.52), '#7a5a3a', bv=0.008, gl=0.3, sh=0.35, ol=0.55)
    cv.over(vgrad('#2a3a30', '#1e2a24', 0.08, 0.5), bb)
    chalk = union(line([(0.10, 0.44), (0.10, 0.14)], 0.004), line([(0.10, 0.44), (0.40, 0.44)], 0.004),
                  line(bez_pts([(0.11, 0.40), (0.18, 0.30), (0.26, 0.24), (0.38, 0.21)]), 0.004),
                  line(bez_pts([(0.11, 0.42), (0.20, 0.38), (0.30, 0.33), (0.38, 0.32)]), 0.003),
                  *[line([(0.44, 0.14 + 0.05 * i), (0.44 + 0.06 + 0.12 * ((i * 7) % 3) / 2.0, 0.14 + 0.05 * i)], 0.004) for i in range(6)],
                  *[line([(0.50 + 0.02 * k, 0.40), (0.51 + 0.02 * k, 0.42)], 0.003) for k in range(4)])
    cv.over('#e8ece4', chalk * 0.75)
    # the scientist at the board, chalk raised
    person(cv, 0.58, 0.96, 0.52, d=-1, pose='raise', coat='#8a7a5a', legs='#3a3430', head='hair')
    # a large Mars globe on a stand at the left
    S(cv, poly([(-0.14, 0.96), (-0.02, 0.96), (-0.06, 0.64), (-0.10, 0.64)]), '#4a3a2a', bv=0.006, gl=0.3, sh=0.3, ol=0.5)
    d = mars_disc(cv, -0.08, 0.46, 0.17, cap=False)
    cv.over('#f4f2ee', ell(-0.08, 0.30, 0.09, 0.03) * d)
    D(cv, arc(-0.08, 0.46, 0.19, 0.19, 200, 340, 0.008), '#c8a04a')
    # the desk with fan-fold printouts and the slide projector
    S(cv, rect(0.62, 0.70, 1.26, 0.76), '#6a4a2e', bv=0.008, gl=0.3, sh=0.4, ol=0.55)
    S(cv, rect(0.66, 0.76, 0.70, 1.0), '#4a3420', bv=0.004, sh=0.2)
    S(cv, rect(1.18, 0.76, 1.22, 1.0), '#4a3420', bv=0.004, sh=0.2)
    for k in range(5):
        S(cv, rect(0.68 + 0.004 * k, 0.66 - 0.012 * k, 0.86 + 0.004 * k, 0.672 - 0.012 * k), '#f4f2ea', bv=0.003, gl=0.2, sh=0.2, ol=0.4)
    cv.over('#b8dcb8', lines([((0.69, 0.62 + 0.01 * i), (0.87, 0.62 + 0.01 * i)) for i in range(0, 6, 2)], mw(0.004, 0.003)) * 0.6)
    S(cv, poly([(0.70, 0.70), (0.86, 0.70), (0.92, 0.98), (0.64, 0.98)]), '#f4f2ea', bv=0.003, gl=0.2, sh=0.2, ol=0.4)    # paper falling over the edge
    cv.over('#b8dcb8', lines([((0.68 + 0.004 * i * 0.0, 0.74 + 0.04 * i), (0.89, 0.74 + 0.04 * i)) for i in range(6)], mw(0.006, 0.0025)) * poly([(0.70, 0.70), (0.86, 0.70), (0.92, 0.98), (0.64, 0.98)]) * 0.5)
    px, py = 0.98, 0.64
    S(cv, rect(px - 0.07, py - 0.03, px + 0.07, py + 0.06), '#5a5a5e', bv=0.008, gl=0.4, sh=0.35, ol=0.55)
    S(cv, ell(px + 0.06, py - 0.05, 0.035, 0.012), '#3a3a3e', bv=0.004, sh=0.2)                       # slide tray
    S(cv, rect(px - 0.09, py, px - 0.06, py + 0.03), '#2a2a2e', bv=0.004, sh=0.2)                      # lens
    # the projected picture on a screen at the far right: the layered south polar cap (grey photograph)
    scr = rect(0.86, 0.08, 1.22, 0.44)
    cv.over('#f2f2ee', scr)
    cv.over('#2a2a2e', rect(0.86, 0.06, 1.22, 0.08))
    cv.add('#fff4d8', blur(poly([(px - 0.09, py + 0.015), (0.86, 0.08), (0.86, 0.44)]), 0.02) * 0.10)
    ph = rect(0.89, 0.11, 1.19, 0.41)
    cv.over('#4a4a4a', ph)
    capm = blob([(0.94, 0.26), (0.98, 0.16), (1.06, 0.14), (1.14, 0.20), (1.15, 0.30), (1.08, 0.37), (0.98, 0.36)])
    cv.over('#e8e8e4', capm * ph)
    cv.over('#6a6a6a', capm * lines([((0.95, 0.20 + 0.03 * i), (1.14, 0.24 + 0.03 * i)) for i in range(6)], mw(0.004, 0.003)) * 0.6)
    cv.add('#ffd890', blur(ell(0.30, 0.0, 0.5, 0.15), 0.06) * 0.25)                                 # the ceiling lamp
    cv.add('#ffc070', blur(ell(0.92, 0.72, 0.30, 0.08), 0.04) * 0.3)


@wonder('nanotech', 'space', people='none')
def hz_proj_coming_martian_spring(cv):
    """Icon: a huge thin orbital mirror turning a beam of sunlight onto the white polar cap of a red planet. Splash:
    Mars from orbit at dawn, a ring of gossamer mirrors focusing light on the south polar cap, which steams into a
    thin haze; in the foreground a factory on Phobos sends canisters down."""
    if ICON:
        cx, cy, r = 0.42, 0.62, 0.32
        mars_disc(cv, cx, cy, r, light=(0.5, -0.6))
        capm = south_cap(cv, cx, cy, r)
        beam(cv, (0.78, 0.24), (cx + 0.02, cy + r * 0.84), 0.07, 0.08, '#ffd870', 0.5)
        mm = mirror(cv, 0.76, 0.22, 0.16, 0.07, ang=30)
        cv.add('#fff8e0', blur(ell(cx + r * 0.05, cy + r * 0.84, r * 0.35, r * 0.12), 0.02) * 0.6)
        return
    # ---- splash
    cv.fill(vgrad('#020308', '#0a0c1c', 0.0, 1.0))
    K.stars(cv, 120)
    cx, cy, r = 0.42, 0.42, 0.36
    d = mars_disc(cv, cx, cy, r, light=(0.75, -0.3), craters=0)          # dawn: the Sun off to the right
    capm = south_cap(cv, cx, cy, r, w=0.62, h=0.25)
    tx, ty = cx + r * 0.05, cy + r * 0.84                                  # the target on the cap
    # the thawing cap steams into a thin haze
    cv.add('#ffe8d0', blur(ell(tx, ty, r * 0.55, r * 0.16), 0.04) * 0.6 * d)
    cv.over('#f4ece4', blur(ell(tx - 0.02, ty - 0.05, r * 0.45, r * 0.08), 0.03) * 0.35 * d)
    cv.add('#ffb890', ring(cx, cy, r * 1.01, r * 1.01, 0.010) * 0.5)
    # the ring of mirrors off to the lower right, in sunlight, beams converging on the cap
    for i, t in enumerate(np.linspace(0.0, 1.0, 6)):
        mx, my = 0.86 + 0.34 * t, 0.50 + 0.38 * math.sin(t * 2.4)
        beam(cv, (mx, my), (tx, ty), 0.010, 0.016, '#ffd870', 0.16)
        mirror(cv, mx, my, 0.055 + 0.02 * t, 0.024, ang=20 + 25 * t)
    cv.add('#fff4d0', blur(ell(tx, ty, r * 0.22, r * 0.06), 0.02) * 0.8)
    # Phobos in the foreground, lower left, with a small factory sending canisters down
    px, py = -0.08, 0.98
    pm = ell(px, py, 0.30, 0.20)
    S(cv, pm, rgrad(px + 0.10, py - 0.14, 0.4, '#8a8278', '#2a2622'), bv=0.06, gl=0.1, sh=0.0, ol=0.5)
    for (x, y, rr) in ((-0.16, 0.92, 0.03), (0.0, 0.88, 0.035), (0.10, 0.96, 0.022)):
        D(cv, ell(x, y, rr, rr * 0.6) * pm, '#3a3630', depth=-1)
    for (x, w, h) in ((-0.12, 0.05, 0.06), (-0.05, 0.04, 0.09), (0.01, 0.06, 0.05)):
        S(cv, rect(x - w / 2, 0.80 - h, x + w / 2, 0.81), '#c8ccd2', bv=0.006, gl=0.4, sh=0.3, ol=0.5)
    S(cv, line([(-0.02, 0.76), (0.10, 0.68)], 0.012), '#9aa2ac', bv=0.004, gl=0.4, sh=0.2, ol=0.5)
    for k, (x, y) in enumerate(((0.15, 0.64), (0.22, 0.60), (0.28, 0.57))):
        S(cv, rrect(x - 0.015, y - 0.008, x + 0.015, y + 0.008, 0.008), '#e8e4dc', bv=0.004, gl=0.6, sh=0.1, ol=0.5)
        cv.add('#ffb060', blur(line([(x - 0.015, y + 0.006), (x - 0.05, y + 0.024)], 0.006), 0.006) * (0.8 - 0.2 * k))
    glowdot(cv, -0.05, 0.70, 0.006, '#ff6a4a')


@wonder('nanotech', 'mars', people='none', horizon=0.48)
def hz_proj_ecopoiesis_trials(cv):
    """Icon: a small transparent capsule half buried in red soil with a green film of algae inside. Splash: a thawed
    Martian valley under a pink sky, rows of small transparent test domes, the nearest green inside, technicians in
    light suits reading sensors on a rover, frost in the shadows."""
    if ICON:
        # art fix r12: the lying capsule read as a test tube - now a glass test cloche sealed on the red ground, a green
        # mat and first shoots inside, two more cloches behind, a sensor mast beside it
        ground(cv, 0.48, '#c06a3e', '#8a3e22', 0.3, 16)
        pebbles(cv, 0.0, 1.0, 0.52, 0.98, 14, 0.015, '#9a4a2a')
        for (x, b, r) in ((0.10, 0.57, 0.06), (0.91, 0.60, 0.07)):
            small_dome(cv, x, b, r)
        cx, base, r = 0.46, 0.80, 0.30
        m = ell(cx, base, r, r * 1.0) * band(-9, base)
        cv.over('#6a2e1a', m * 0.55)                                                     # the sealed soil inside
        mat = union(ell(cx - 0.12, base - 0.02, 0.10, 0.05), ell(cx + 0.02, base - 0.03, 0.13, 0.06), ell(cx + 0.16, base - 0.02, 0.09, 0.045)) * m * band(-9, base)
        S(cv, mat, vgrad('#8ae05a', '#2a7a22', base - 0.09, base), bv=0.012, gl=0.35, sh=0.3, ol=0.4)
        cv.add('#d8ff9a', mat * np.clip(noise(cv.rng, 70, 2) - 0.5, 0, 1) * 1.2)
        for (x, h) in ((cx - 0.10, 0.10), (cx + 0.03, 0.14), (cx + 0.15, 0.09)):
            S(cv, taper([(x, base - 0.04), (x - 0.01, base - 0.04 - h * 0.6), (x + 0.01, base - 0.04 - h)], 0.014, 0.006), '#4aa02a', bv=0.003, gl=0.4, sh=0.2)
            S(cv, lens(x + 0.03, base - 0.04 - h, 0.06, 0.025, -25), '#7ad04a', bv=0.006, gl=0.5, sh=0.2)
        glass(cv, m, '#e4f2fa', 0.28, 0.8, union(ring(cx, base, r * 0.55, r * 1.0, mw(0.005, 0.002)), ring(cx, base, r, r * 0.45, mw(0.004, 0.0015))) * band(-9, base))
        D(cv, ring(cx, base, r, r * 1.0, mw(0.012, 0.004)) * band(-9, base), '#eef2f6')
        S(cv, rect(cx - r * 1.04, base - 0.012, cx + r * 1.04, base + 0.022), vgrad('#d8dde4', '#7a828c', base - 0.012, base + 0.022), bv=0.004, gl=0.5, sh=0.3)
        thin(cv, line([(0.80, 0.66), (0.80, 0.34)], mw(0.012, 0.005)), '#c8ccd2')      # the sensor mast
        glowdot(cv, 0.80, 0.33, 0.016, '#5aff8a')
        return
    # ---- splash: the valley
    hz = 0.48
    cv.fill(vgrad('#c89088', '#f0c8b0', 0.0, hz))
    # valley walls
    S(cv, poly([(XL, 0.12), (-0.05, 0.16), (0.20, 0.36), (0.30, 0.50), (XL, 0.62)]), vgrad('#b0603a', '#6a3020', 0.12, 0.6), bv=0.03, gl=0.1, sh=0.0, ol=0.45)
    S(cv, poly([(XR, 0.10), (1.05, 0.14), (0.80, 0.36), (0.70, 0.50), (XR, 0.62)]), vgrad('#a85a36', '#5a2a1a', 0.10, 0.6), bv=0.03, gl=0.1, sh=0.0, ol=0.45)
    ground(cv, hz, '#b8683c', '#7a3a20', 0.3, 18)
    # meltwater: a shallow stream winding down the valley floor
    st = taper(bez_pts([(0.50, hz + 0.01), (0.47, 0.56), (0.55, 0.66), (0.44, 0.80), (0.52, 1.05)]), 0.006, 0.09)
    cv.over(vgrad('#c8d0dc', '#5a7a98', hz, 1.0), st * 0.9)
    cv.add('#ffffff', st * np.clip(noise(cv.rng, 40, 2) - 0.6, 0, 1) * 1.2)
    # frost: a thin white crust in the shadows at the foot of the walls
    fm = union(taper([(XL, 0.63), (0.05, 0.585), (0.22, 0.52), (0.29, 0.495)], 0.05, 0.008), taper([(XR, 0.62), (0.95, 0.58), (0.80, 0.52), (0.71, 0.495)], 0.05, 0.008))
    cv.over('#e4e8f4', fm * np.clip(0.4 + noise(cv.rng, 50, 2), 0, 1) * 0.9)
    # dark crusts of the first growth on the ground
    for (x, y, rx) in ((0.12, 0.74, 0.08), (0.80, 0.70, 0.07), (0.30, 0.60, 0.05), (0.68, 0.58, 0.04), (1.08, 0.86, 0.1)):
        cv.over('#4a3a24', blur(ell(x, y, rx, rx * 0.3), 0.01) * 0.5)
    # rows of test domes receding to the valley's end (vanishing point at 0.5, hz)
    for row in range(3):
        for side in (-1, 1):
            for k in range(8):
                t = (k + 1) / 9.0                   # 0 = far, 1 = near
                x = 0.5 + side * (0.08 + 1.05 * t * (0.30 + 0.30 * row))
                y = hz + 0.01 + (0.97 - hz) * t * t
                r = 0.006 + 0.07 * t * t
                if XMIN - 0.05 < x < XMAX + 0.05 and not (0.30 < x < 0.70 and t > 0.6):
                    small_dome(cv, x, y, r, inner='#5ab84a' if t > 0.45 else '#8a6a4a', lit=t > 0.45)
    # the rover and two technicians reading sensors
    rover(cv, 0.70, 0.97, 0.30, d=-1)
    suited(cv, 0.45, 0.98, 0.30, d=1, pose='hold', coat='#f0ece4', weapon_='tablet')
    suited(cv, 0.30, 0.96, 0.27, d=1, pose='stand', coat='#e8e4dc')
    cv.add('#ffe0c8', blur(ell(0.5, hz, 0.4, 0.05), 0.04) * 0.3)


@wonder('nanotech', 'moon', people='none', horizon=0.42, sky_body=None)
def hz_proj_lunar_worldhouse(cv):
    """Icon: a long glass roof on slender towers spanning a grey crater, green inside, the Earth above. Splash: a lunar
    valley from a ridge - a glass roof kilometres long on tall masts with fan cables closes over the valley floor,
    where lights, fields and lakes shine; outside it grey regolith, black sky and the Earth."""
    if ICON:
        cv.fill(vgrad('#020308', '#0c1020', 0.0, 0.42))
        K.stars(cv, 20, region=lambda x, y: y < 0.38)
        K.planet(cv, 0.76, 0.18, 0.10, 'earth')
        ground(cv, 0.40, '#9a9a94', '#5a5a56', 0.3, 16)
        # the crater bowl
        S(cv, ell(0.5, 0.66, 0.50, 0.22), vgrad('#7a7a74', '#a8a8a2', 0.44, 0.88), bv=0.03, gl=0.1, sh=0.2, ol=0.45, depth=-1)
        cv.over('#4a9a3a', ell(0.5, 0.70, 0.40, 0.14))
        cv.over('#3a7ab8', ell(0.40, 0.72, 0.10, 0.04))
        for (x, y) in ((0.58, 0.66), (0.66, 0.72), (0.30, 0.68)):
            glowdot(cv, x, y, 0.010, '#ffd890')
        # the roof spanning the crater: a low glass vault and masts with fan cables
        vault(cv, 0.06, 0.94, 0.72, 0.26, inner='#4a9a3a', ribs=9)
        for x in (0.22, 0.50, 0.78):
            mast(cv, x, 0.50, 0.30, w=0.012)
            fan(cv, (x, 0.20), [(x - 0.12, 0.50), (x - 0.05, 0.47), (x + 0.05, 0.47), (x + 0.12, 0.50)])
        return
    # ---- splash: from the ridge
    hz = 0.42
    cv.fill(vgrad('#010206', '#080a16', 0.0, hz))
    K.stars(cv, 90, region=lambda x, y: y < hz - 0.04)
    K.planet(cv, 1.06, 0.14, 0.09, 'earth')
    S(cv, poly([(XL, hz + 0.02), (0.10, hz - 0.04), (0.40, hz - 0.01), (0.70, hz - 0.05), (1.0, hz), (XR, hz - 0.03), (XR, 0.6), (XL, 0.6)]),
      vgrad('#8a8a84', '#6a6a64', hz - 0.05, 0.6), bv=0.01, gl=0.05, sh=0.0, ol=0.4)
    ground(cv, 0.50, '#7a7a74', '#5a5a56', 0.3, 20)
    # the valley floor under the roof: a long band curving from the far left to the near right
    near_l, near_r = 0.30, 1.20
    floor = poly([(XL, 0.50), (0.40, 0.52), (near_r, 0.78), (near_r, 0.92), (near_l, 0.80), (XL, 0.54)])
    cv.over(vgrad('#3a7a2a', '#5aa83a', 0.50, 0.92), floor)
    for (x, y, rx) in ((0.10, 0.56, 0.06), (0.62, 0.70, 0.10), (0.95, 0.82, 0.08)):
        cv.over('#3a7ab8', ell(x, y, rx, rx * 0.25) * floor)
    rng = cv.rng
    for _ in range(40):
        x = rng.uniform(XL, near_r)
        t = (x - XL) / (near_r - XL)
        y = 0.52 + 0.30 * t + rng.uniform(-0.01, 0.06) * (0.3 + t)
        cv.add('#ffd890', ell(x, y, 0.004 + 0.003 * t) * floor * 0.9)
    cv.add('#ffc070', blur(floor, 0.03) * 0.35)
    # the roof: a glass barrel vault over the floor - ribs arching from the far edge over the ridge to the near edge
    def edge(pts, t):
        L = [0.0]
        for i in range(1, len(pts)):
            L.append(L[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
        u = t * L[-1]
        for i in range(1, len(pts)):
            if u <= L[i] or i == len(pts) - 1:
                k = (u - L[i - 1]) / max(L[i] - L[i - 1], 1e-6)
                return (pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * k, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * k)
    far_e, near_e = [(XL, 0.50), (0.40, 0.52), (near_r, 0.78)], [(XL, 0.54), (near_l, 0.80), (near_r, 0.92)]

    def rib(t):
        pf, pn = edge(far_e, t), edge(near_e, t)
        h = 0.03 + 0.09 * t
        apex = ((pf[0] + pn[0]) / 2 - 0.01, min(pf[1], pn[1]) - h)
        return bez_pts([pf, (pf[0] - 0.005, pf[1] - h * 0.7), apex, (pn[0] + 0.01, pn[1] - h * 0.6), pn], n=24), apex
    ribs, apexes, nears = Z(), [], []
    for t in np.linspace(0.0, 1.0, 16):
        pts, apex = rib(t)
        ribs = union(ribs, line(pts, 0.0015 + 0.0035 * t))
        apexes.append(apex)
        nears.append(pts[-1])
    roof = poly([(XL - 0.02, 0.50)] + apexes + [(near_r + 0.02, 0.92)] + nears[::-1])
    ridge = line(apexes, 0.005)
    cv.add('#ffc070', blur(roof, 0.03) * 0.25)
    # art fix r12 (the ribs alone read as hoops): a continuous glass skin - stronger tint, long purlins running the
    # length of the vault between the ribs, so the ribs read as the frame of ONE roof
    glass(cv, roof, '#dcecf8', 0.42, 1.0)
    purl = Z()
    for f in (0.18, 0.36, 0.55, 0.75, 0.90):
        pts_ = []
        for t in np.linspace(0.0, 1.0, 16):
            pp, _ = rib(t)
            pts_.append(pp[int(round(f * (len(pp) - 1)))])
        purl = union(purl, line(pts_, 0.0022))
    S(cv, purl * roof, '#eef4fa', bv=0.001, gl=0.4, sh=0.05, ol=0.25)
    cv.add('#ffffff', roof * np.clip(1 - np.abs(YN - (0.47 + 0.25 * (XN - XL) / (near_r - XL))) / 0.05, 0, 1) * 0.25)   # sheen along the crown
    S(cv, union(ribs, ridge), '#e4e8ee', bv=0.002, gl=0.4, sh=0.15, ol=0.35)
    for t in (0.10, 0.36, 0.64, 0.92):
        pts, apex = rib(t)
        h = 0.10 + 0.14 * t
        w = 0.004 + 0.006 * t
        top = (apex[0], apex[1] - h)
        S(cv, rect(apex[0] - w, top[1], apex[0] + w, apex[1] + 0.004), '#dfe4ea', bv=0.003, gl=0.5, sh=0.25, ol=0.5)
        S(cv, ell(top[0], top[1], w * 1.6), '#b8bec6', bv=0.003, sh=0.1, ol=0.5)
        pa, _ = rib(max(0.0, t - 0.08))
        pb, _ = rib(min(1.0, t + 0.08))
        fan(cv, top, [pa[3], pa[-6], pb[3], pb[-6], pts[-4]], col='#eef2f6', w=0.0018 + 0.0025 * t)
    # the ridge in the foreground with two suited figures looking down
    S(cv, poly([(XL, 0.84), (0.10, 0.88), (0.34, 0.95), (0.40, 1.05), (XL, 1.05)]), vgrad('#6a6a64', '#3a3a36', 0.84, 1.0), bv=0.02, gl=0.1, sh=0.3, ol=0.5)
    suited(cv, -0.10, 0.88, 0.16, d=1, pose='stand')
    suited(cv, 0.00, 0.90, 0.17, d=1, pose='raise')


@wonder('transhuman', 'moon', people='none', horizon=0.62, sky_body=None)
def hz_proj_sky_for_the_moon(cv):
    """Icon: the Moon's grey limb seen from orbit with a thin pale blue band of air hugging the horizon. Splash: a
    lunar plain at sunrise under a faint blue sky for the first time; gas plants on the horizon vent white plumes;
    settlers without helmets inside a roofed vale look up through its open panels; the Earth in a sky not black."""
    if ICON:
        cv.fill(vgrad('#010206', '#06081a', 0.0, 1.0))
        K.stars(cv, 40, region=lambda x, y: y < 0.5)
        cx, cy, r = 0.42, 1.55, 1.05
        cv.add('#5aa8ff', blur(ring(cx, cy, r + 0.04, r + 0.04, 0.07), 0.03) * 0.9)
        d = K.planet(cv, cx, cy, r, 'moon', craters=0, base='#a8a8a2', light=(0.3, -0.95))
        cv.mul(np.clip(noise(cv.rng, 6, 3) - 0.45, 0, 1) * d, 0.6)                     # the dark maria
        for (x, y, rr) in ((0.30, 0.66, 0.03), (0.62, 0.62, 0.02), (0.48, 0.80, 0.04)):
            D(cv, ell(x, y, rr, rr * 0.35) * d, '#8a8a84', depth=-1)
        cv.add('#bfe4ff', ring(cx, cy, r + 0.014, r + 0.014, 0.018) * 0.95)
        cv.add('#e8f6ff', ring(cx, cy, r + 0.004, r + 0.004, 0.006) * 0.8)
        sundisc(cv, 0.90, 0.50, 0.035)
        return
    # ---- splash
    hz = 0.62
    cv.fill(vgrad('#1a2250', '#9ab8dc', 0.0, hz))                    # a faint blue sky, still deep violet overhead
    K.stars(cv, 25, region=lambda x, y: y < 0.12)
    cv.add('#ffd8a0', blur(ell(-0.05, hz, 0.55, 0.20), 0.06) * 0.7)  # sunrise glow at the left
    sundisc(cv, -0.10, hz - 0.03, 0.035)
    K.planet(cv, 0.98, 0.30, 0.08, 'earth')
    cv.over('#8ab0d8', ell(0.98, 0.30, 0.085) * 0.35)                # seen through the new air: paler
    S(cv, poly([(XL, hz), (0.2, hz - 0.02), (0.5, hz + 0.005), (0.8, hz - 0.015), (XR, hz), (XR, 0.7), (XL, 0.7)]), '#9a9690', bv=0.005, gl=0.05, sh=0.0, ol=0.3)
    ground(cv, hz, '#a8a49c', '#6a6862', 0.3, 18)
    # gas plants on the horizon venting white plumes
    for (x, h) in ((0.36, 0.16), (0.70, 0.13), (1.10, 0.15)):
        S(cv, rect(x - 0.06, hz - 0.05, x + 0.06, hz + 0.005), '#b8b4ac', bv=0.006, gl=0.2, sh=0.2, ol=0.5)
        for k in (-0.03, 0.03):
            S(cv, rect(x + k - 0.012, hz - h, x + k + 0.012, hz - 0.04), '#d0ccc4', bv=0.004, gl=0.3, sh=0.2, ol=0.5)
            cv.over('#ffffff', union(*[ell(x + k + 0.035 * i, hz - h - 0.03 - 0.05 * i, 0.018 + 0.018 * i, soft=4.0) for i in range(5)]) * 0.7)
    # inside the roofed vale: a green terrace, three slim masts, the roof lattice overhead with panels swung open
    base = 0.98
    cv.over(vgrad('#5aa83a', '#3a7a2a', 0.80, 1.0), poly([(XL, 0.83), (XR, 0.81), (XR, 1.05), (XL, 1.05)]))
    cv.over('#8a8478', poly([(XL, 0.81), (XR, 0.79), (XR, 0.83), (XL, 0.85)]))
    for x in (-0.05, 0.50, 1.05):
        S(cv, rect(x - 0.008, 0.10, x + 0.008, 0.84), '#d8dde4', bv=0.004, gl=0.4, sh=0.25, ol=0.5)
    beams = union(*[line([(x, 0.0), (x + 0.12, 0.16)], 0.007) for x in np.arange(XL, XR, 0.16)], line([(XL, 0.16), (XR, 0.13)], 0.009),
                  line([(XL, 0.02), (XR, 0.0)], 0.009))
    glass(cv, band(0.0, 0.16), '#e0f0fa', 0.10, 0.2)
    S(cv, beams, '#d8dde4', bv=0.004, gl=0.4, sh=0.25, ol=0.5)
    for x in (-0.10, 0.30, 0.74, 1.08):                                # open panels: hinged at the beam, swung up
        S(cv, poly([(x, 0.15), (x + 0.14, 0.145), (x + 0.12, 0.05), (x - 0.02, 0.055)]), '#eef6fa', bv=0.004, gl=0.7, sh=0.25, ol=0.45)
        D(cv, line([(x, 0.15), (x + 0.14, 0.145)], 0.004), '#a8aeb6')
        cv.add('#cfe6ff', blur(poly([(x, 0.15), (x + 0.14, 0.145), (x + 0.20, 0.80), (x - 0.06, 0.82)]), 0.03) * 0.10)   # fresh air and light
    # settlers without helmets, looking up
    for (x, s, d, c, pose) in ((0.18, 0.30, 1, '#c8642a', 'raise'), (0.32, 0.27, 1, '#3a6a9a', 'stand'), (0.62, 0.32, -1, '#e8d8a0', 'raise'),
                               (0.80, 0.24, -1, '#6a8a4a', 'stand'), (1.02, 0.28, -1, '#9a4a6a', 'stand'), (-0.12, 0.26, 1, '#4a4a6a', 'stand')):
        person(cv, x, base, s, d=d, pose=pose, coat=c, legs='#3a3a40', head='hair')


@wonder('transhuman', 'venus', people='none', horizon=0.52)
def hz_proj_great_freeze_out(cv):
    """Icon: a dark planet under a slatted shade with white frost spreading across its surface. Splash: Venus under a
    dim shaded sky - white drifts of carbon dioxide snow on the basalt plain, machines cutting blocks of dry ice onto
    a long freight train to a burial pit, heat-pipe towers on the horizon."""
    if ICON:
        cv.fill(vgrad('#020308', '#0a0c18', 0.0, 1.0))
        K.stars(cv, 25)
        sundisc(cv, 0.24, 0.24, 0.045)
        cx, cy, r = 0.64, 0.66, 0.31
        d = K.planet(cv, cx, cy, r, 'venus', base='#5a4a3a', bands=[(-0.5, -0.1, '#6a5a44', 0.5)], atmo='#8a6a4a')
        fr = blob([(cx - r * 0.7, cy + r * 0.1), (cx - r * 0.2, cy - r * 0.3), (cx + r * 0.5, cy - r * 0.1), (cx + r * 0.7, cy + r * 0.4), (cx, cy + r * 0.9), (cx - r * 0.6, cy + r * 0.6)])
        cv.over('#eef4fa', blur(fr, 0.02) * d * 0.85)
        frost(cv, d * blur(fr, 0.04), 80, 0.006, 0.8)
        shade_screen(cv, 0.40, 0.34, 0.16, n=7, ang=-30)
        return
    # ---- splash
    hz = 0.48
    cv.fill(vgrad('#3e342c', '#8a7058', 0.0, hz))
    cv.add('#c8904a', blur(ell(0.5, hz, 0.9, 0.12), 0.06) * 0.3)
    ground(cv, hz, '#2a2a2e', '#141418', 0.25, 16)
    # heat-pipe towers on the horizon: tall thin masts with radiator fins
    for x in (-0.15, 0.12, 0.70, 1.02):
        S(cv, rect(x - 0.008, hz - 0.20, x + 0.008, hz + 0.005), '#5a5652', bv=0.003, gl=0.2, sh=0.1, ol=0.45)
        for k in range(5):
            S(cv, rect(x - 0.03, hz - 0.19 + 0.03 * k, x + 0.03, hz - 0.18 + 0.03 * k), '#6a6660', bv=0.002, gl=0.2, sh=0.0, ol=0.35)
        glowdot(cv, x, hz - 0.205, 0.004, '#ff6a4a')
    # snow drifts over the plain
    for (x, y, w, h) in ((-0.10, 0.60, 0.50, 0.06), (0.40, 0.56, 0.55, 0.05), (1.00, 0.62, 0.50, 0.07), (0.20, 0.84, 0.70, 0.10), (1.05, 0.92, 0.50, 0.08)):
        m = blob([(x - w / 2, y), (x - w * 0.2, y - h), (x + w * 0.2, y - h * 0.8), (x + w / 2, y), (x + w / 2, y + 0.02), (x - w / 2, y + 0.02)])
        S(cv, m, vgrad('#f4f8fc', '#b0c4d8', y - h, y), bv=0.02, gl=0.25, sh=0.25, ol=0.4)
    # snow still falling: fine flakes
    rng = cv.rng
    fl = [(x, y) for x, y in zip(rng.uniform(XMIN, XMAX, 90), rng.uniform(0.05, 0.95, 90))]
    cv.over('#e8eef4', blur(lines([((x, y), (x - 0.006, y + 0.014)) for x, y in fl], 0.004), 0.003) * 0.55)
    # the freight train running right to the burial pit
    ty = 0.72
    cv.over('#3a3a3e', band(ty + 0.005, ty + 0.015))
    for k in range(9):
        x = -0.20 + 0.13 * k
        S(cv, rect(x, ty - 0.03, x + 0.11, ty), '#4a4a50', bv=0.004, gl=0.3, sh=0.3, ol=0.5)
        S(cv, rect(x + 0.01, ty - 0.07, x + 0.10, ty - 0.03), vgrad('#ffffff', '#c8d8e8', ty - 0.07, ty - 0.03), bv=0.006, gl=0.5, sh=0.2, ol=0.5)
        D(cv, line([(x + 0.055, ty - 0.07), (x + 0.055, ty - 0.03)], 0.002), '#a8b8c8')
    S(cv, rect(0.97, ty - 0.08, 1.07, ty), '#c88a2a', bv=0.006, gl=0.4, sh=0.3, ol=0.55)        # the engine
    glowdot(cv, 1.07, ty - 0.05, 0.006, '#fff0b0')
    pit = ell(1.20, 0.76, 0.10, 0.03)
    cv.over('#050508', pit)
    # the cutting machine in the foreground: a tracked body with a big saw wheel biting into a drift
    mx, my = 0.30, 0.96
    S(cv, rrect(mx - 0.18, my - 0.06, mx + 0.18, my, 0.03), '#2a2a2e', bv=0.008, gl=0.3, sh=0.4, ol=0.55)
    for k in range(6):
        D(cv, ell(mx - 0.15 + 0.06 * k, my - 0.03, 0.022), '#5a5a60')
    S(cv, rect(mx - 0.14, my - 0.20, mx + 0.08, my - 0.06), '#c88a2a', bv=0.01, gl=0.4, sh=0.35, ol=0.55)
    D(cv, rect(mx - 0.12, my - 0.18, mx - 0.04, my - 0.13), '#2a3a4a')
    S(cv, line([(mx + 0.06, my - 0.16), (mx + 0.22, my - 0.10)], 0.025), '#8a8a90', bv=0.006, gl=0.4, sh=0.3, ol=0.55)
    S(cv, ell(mx + 0.24, my - 0.10, 0.08), '#a8acb4', bv=0.01, gl=0.6, sh=0.3, ol=0.55)
    D(cv, union(*[line([(mx + 0.24, my - 0.10), (mx + 0.24 + 0.075 * math.cos(a), my - 0.10 + 0.075 * math.sin(a))], 0.003) for a in np.linspace(0, 6.28, 13)[:-1]]), '#6a6e76')
    blk = poly([(mx + 0.32, my - 0.12), (mx + 0.46, my - 0.13), (mx + 0.47, my - 0.03), (mx + 0.33, my - 0.02)])
    S(cv, blk, vgrad('#ffffff', '#b8cce0', my - 0.13, my), bv=0.008, gl=0.5, sh=0.35, ol=0.5)
    cv.over('#e8f0f8', union(*[ell(mx + 0.28 + 0.02 * i, my - 0.18 - 0.03 * i, 0.02 + 0.01 * i, soft=4.0) for i in range(4)]) * 0.5)   # crystal dust


if __name__ == '__main__':
    run('icons_r12_ks', ICONS, 'r12_ks', procs=4)
