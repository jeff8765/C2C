"""Round 14 "Cavalcade" - thread JP (the Pass: mountain roads and passes): 5 technology icons, 10 building icons,
2 World Wonders and the capstone (icon 64 + splash 720 x 480 from ONE scene each) of
content/r14/staging/JP/art_JP.tsv. Painter r14-art-t4, 2026-12-06.

    python icons_r14_jp.py [ids] --procs 4                                                         -> out/r14_jp/icon
    $env:PAINT_MODE='splash'; python icons_r14_jp.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_jp/splash

Real things: the Great St Bernard Hospice (a massive plain stone block of many storeys with rows of small windows
and its church, beside the summit lake at 2,469 m between rocky snow peaks); the Semmering railway (1848-54: two-tier
stone viaducts of arches - the Kalte Rinne - curving across wooded limestone gorges, tunnels in the crags).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import lightpool, bez3                                     # noqa: F401
from icons_r11_wm import figure, smoke                                           # noqa: F401
from icons_r11_pc import locomotive, carriage                                    # noqa: F401
from icons_r11_ph import glowline                                                # noqa: F401
import kit_scenery as KS

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
ROCK, ROCKD = '#8a8a8e', '#4a4a52'
CASSOCK = '#1a1a20'


# ===================================================================================== helpers
def disc_bg(cv, top, bottom, cx=0.5, cy=0.48, r=0.40):
    """A round picture on the parchment: returns the disc mask (clip other masks with it)."""
    C = ell(cx, cy, r)
    cv.mul(blur(shift(C, 0.012, 0.016), 0.012), 0.55)
    cv.over(vgrad(top, bottom, cy - r, cy + r), C)
    return C


def disc_rim(cv, C, cx=0.5, cy=0.48, r=0.40, col='#6a5a3a'):
    S(cv, ring(cx, cy, r, r, mw(0.022, 0.008)), col, bv=0.008, gl=0.5, sh=0.2, ol=0.5)


def crag(cv, pts, top='#a8a8ae', bot=ROCKD, cracks=0, bv=0.02, clip=None):
    m = poly(pts)
    if clip is not None:
        m = m * clip
    S(cv, m, vgrad(top, bot, min(p[1] for p in pts), max(p[1] for p in pts)), bv=bv, gl=0.2, sh=0.35)
    KS.rock_face(cv, m, len(pts) + int(100 * pts[1][0]) % 50)
    rng = cv.rng
    if cracks:
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        segs = []
        for _ in range(cracks):
            x = min(xs) + (max(xs) - min(xs)) * rng.random()
            y = min(ys) + (max(ys) - min(ys)) * rng.random()
            segs.append(((x, y), (x + 0.03 * (rng.random() - 0.5), y + 0.05 + 0.04 * rng.random())))
        cv.over(darken(bot, 0.3), lines(segs, mw(0.007, 0.003)) * m * 0.6)
    return m


def snowcap(cv, m, y, col=SNOW):
    """Snow on the part of mask m above y (soft edge)."""
    n = KS.samp(KS.tile(1.3, 64), XN * 1.3 + y, YN * 0.9)
    k = np.clip((y + 0.045 * n - YN) * 26 + 0.5, 0, 1)
    lum = np.clip(0.30 + 0.95 * (cv.img @ np.float32([0.3, 0.59, 0.11])), 0, 1)                    # the flanks stay lit and shaded under the snow
    cv.over(np.clip(KS.lerp3('#7f98be', col, lum), 0, 1), m * k * 0.95)


def pick(cv, x, y, s, ang=40, col='#5a3a22'):
    """A pickaxe: handle from (x, y) up-forward, iron head across its end."""
    a = math.radians(ang)
    hx, hy = x + math.cos(a) * s, y - math.sin(a) * s
    S(cv, line([(x, y), (hx, hy)], mw(0.016, 0.006)), col, bv=0.004, sh=0.2)
    S(cv, line([(hx - math.sin(a) * s * 0.35, hy - math.cos(a) * s * 0.35), (hx, hy), (hx + math.sin(a) * s * 0.35, hy + math.cos(a) * s * 0.35)], mw(0.018, 0.007)),
      '#5a5e66', bv=0.004, gl=0.5, sh=0.2)


def drystone(cv, x0, x1, y0, y1, col='#9a9488'):
    m = rect(x0, y0, x1, y1)
    S(cv, m, vgrad(lighten(col, 0.1), darken(col, 0.2), y0, y1), bv=0.008, gl=0.2, sh=0.35)
    segs = [((x0, y), (x1, y)) for y in np.arange(y0 + 0.03, y1, 0.03)]
    for i, y in enumerate(np.arange(y0, y1, 0.03)):
        segs += [((x, y), (x + 0.004, y + 0.03)) for x in np.arange(x0 + (0.02 if i % 2 else 0.0), x1, 0.045)]
    cv.over(darken(col, 0.45), lines(segs, mw(0.006, 0.0025)) * m * 0.6)


def mule_(cv, cx, base, u, d=1, col='#6a5040', pack='#a8804a'):
    horse(cv, cx, base, u, d=d, col=col, kind='mule', legs='walk', head='fwd', tail='hang')
    S(cv, rrect(cx - u * 0.28, base - u * 0.92, cx + u * 0.22, base - u * 0.62, u * 0.05), pack, bv=0.01, gl=0.3, sh=0.3)
    D(cv, rect(cx - u * 0.06, base - u * 0.92, cx + u * 0.0, base - u * 0.62), '#a8281e')


def marker_pole(cv, x, base, h, w=0.012):
    m = rect(x - w, base - h, x + w, base)
    S(cv, m, '#f2f0ea', bv=0.003, gl=0.4, sh=0.3)
    cv.over('#d02a20', m * union(*[band(base - h + i * h / 5, base - h + (i + 0.5) * h / 5) for i in range(5)]))


def coach(cv, cx, base, L, d=1, body='#e8b820', roof='#2a2a2a'):
    """A post coach in side view (towards d), body length L, wheels on base."""
    for u, r in ((-0.30, 0.16), (0.30, 0.13)):
        wheel(cv, cx + d * u * L, base - r * L, r * L, col='#a8281e', spokes=8, tyre='#2a2a2a')
    S(cv, rrect(cx - L * 0.40, base - L * 0.62, cx + L * 0.40, base - L * 0.22, L * 0.06), vgrad(lighten(body, 0.2), darken(body, 0.25), base - L * 0.62, base - L * 0.22), bv=0.012, gl=0.5, sh=0.35)
    S(cv, rect(cx - L * 0.44, base - L * 0.70, cx + L * 0.44, base - L * 0.62), roof, bv=0.006, gl=0.4, sh=0.3)
    D(cv, rect(cx - L * 0.12, base - L * 0.56, cx + L * 0.12, base - L * 0.38), '#3a4a5a')
    S(cv, rrect(cx - L * 0.30, base - L * 0.86, cx + L * 0.20, base - L * 0.70, L * 0.03), '#6a4a2a', bv=0.006, sh=0.3)   # luggage
    S(cv, line([(cx + d * L * 0.40, base - L * 0.40), (cx + d * L * 0.70, base - L * 0.36)], mw(0.010, 0.004)), '#3a2a1a', bv=0.002, sh=0.1)


def stonehouse(cv, cx, base, w, h, wall='#9a9890', roofc='#4a4e56', rh=None, windows='rows', lit=False, storeys=None, roof='hip'):
    b = house(cv, cx, base, w, h, wall=wall, roof=roof, roofc=roofc, rh=rh, courses='stone', windows=windows, lit=lit, storeys=storeys)
    return b


def bell(cv, cx, cy, s, col=BRASS):
    """The kit's bell without its small hanging ring (which crashes at small sizes)."""
    m = union(poly([(cx - s * 0.16, cy - s * 0.3)] + [(cx + s * 0.4 * t ** 1.6 + s * 0.16 * (1 - t), cy - s * 0.3 + s * 0.62 * t) for t in np.linspace(0, 1, 10)] +
                   [(cx - s * 0.4 * t ** 1.6 - s * 0.16 * (1 - t), cy - s * 0.3 + s * 0.62 * t) for t in np.linspace(1, 0, 10)]),
              ell(cx, cy - s * 0.3, s * 0.16, s * 0.1), rect(cx - s * 0.42, cy + s * 0.28, cx + s * 0.42, cy + s * 0.34))
    S(cv, m, hgrad(lighten(col, 0.3), darken(col, 0.35), cx - s * 0.4, cx + s * 0.4), bv=min(0.02, s * 0.1), gl=0.8, sh=0.4)
    S(cv, ell(cx, cy + s * 0.38, s * 0.07), darken(col, 0.4), bv=min(0.01, s * 0.03), sh=0.2)


def fir(cv, x, base, h, col='#2a4a2c'):
    K.tree(cv, x, base, h, kind='pine', leaf=col)


def snow_drift(cv, y, amp=0.02, col=SNOW, x0=None, x1=None):
    x0 = XL if x0 is None else x0
    x1 = XR if x1 is None else x1
    xs = np.linspace(x0, x1, 24)
    pts = [(x, y + amp * math.sin(x * 11.0) + amp * 0.5 * math.sin(x * 23.0 + 1.0)) for x in xs]
    m = poly(pts + [(x1, 1.1), (x0, 1.1)])
    S(cv, m, vgrad(col, '#c8d8e8', y - amp, 1.0), bv=0.02, gl=0.3, sh=0.25, ol=0.3)
    return m


# ===================================================================================== technologies (5)
@tech('classical')
def hz_tech_pass_roads(cv):
    C = disc_bg(cv, '#4a8ad0', '#cfe6f4')
    peaks = [(-0.1, 0.95), (0.06, 0.52), (0.22, 0.30), (0.34, 0.16), (0.50, 0.30), (0.64, 0.12), (0.80, 0.30), (1.1, 0.70), (1.1, 0.95)]
    m = crag(cv, peaks, top='#b8b8be', bot='#5a5a62', cracks=10, clip=C)
    snowcap(cv, m, 0.30)
    road = [(0.30, 0.92), (0.76, 0.74), (0.34, 0.56), (0.62, 0.40), (0.50, 0.31)]
    S(cv, line(road, 0.055) * C, '#3a3a40', bv=0.004, sh=0.3, ol=0.3)                              # the cut below the shelf
    S(cv, shift(line(road, 0.05), 0, -0.012) * C, vgrad('#e2dccc', '#b0a890', 0.3, 0.92), bv=0.01, gl=0.3, sh=0.2, ol=0.45)
    cv.over('#7a7466', shift(line(road, mw(0.008, 0.003)), 0, -0.012) * C * 0.5)
    disc_rim(cv, C)


@tech('medieval')
def hz_tech_alpine_hospices(cv):
    C = disc_bg(cv, '#0e1638', '#3a4a7a')
    K.stars(cv, 12, region=lambda x, y: (x - 0.5) ** 2 + (y - 0.48) ** 2 < 0.12 and y < 0.4)
    crag(cv, [(0.06, 0.80), (0.14, 0.62), (0.30, 0.58), (0.40, 0.80)], top='#6a6a78', bot='#2a2a36', clip=C)
    S(cv, union(rect(0.215, 0.36, 0.245, 0.62), rect(0.17, 0.42, 0.29, 0.45)), '#a8a8b0', bv=0.008, gl=0.3, sh=0.35)   # stone cross
    S(cv, ell(0.5, 0.98, 0.62, 0.24) * C, vgrad('#eef4fa', '#9ab0cc', 0.74, 0.98), bv=0.03, gl=0.3, sh=0.3, ol=0.3)
    S(cv, rect(0.585, 0.30, 0.615, 0.86), '#6a4a2a', bv=0.006, gl=0.3, sh=0.35)                           # the staff
    lx, ly = 0.60, 0.30
    S(cv, rect(lx - 0.012, ly - 0.16, lx + 0.012, ly - 0.10), IRON, bv=0.004, sh=0.2)
    cv.glow(rect(lx - 0.06, ly - 0.10, lx + 0.06, ly + 0.06), '#ffa040', 0.10, 1.0)
    S(cv, union(poly([(lx - 0.07, ly - 0.08), (lx, ly - 0.13), (lx + 0.07, ly - 0.08)]), rect(lx - 0.06, ly + 0.05, lx + 0.06, ly + 0.08)), '#222228', bv=0.006, gl=0.5, sh=0.3)
    D(cv, rect(lx - 0.05, ly - 0.08, lx + 0.05, ly + 0.05), vgrad('#fff2b0', '#ff9a30', ly - 0.08, ly + 0.05), gl=0.6)
    cv.over('#222228', lines([((lx - 0.05, ly - 0.08), (lx - 0.05, ly + 0.05)), ((lx + 0.05, ly - 0.08), (lx + 0.05, ly + 0.05)), ((lx, ly - 0.08), (lx, ly + 0.05))], mw(0.010, 0.004)))
    cv.add('#ffb060', ell(0.6, 0.82, 0.2, 0.06) * C * 0.35)
    disc_rim(cv, C)


@tech('renaissance')
def hz_tech_carriage_passes(cv):
    C = disc_bg(cv, '#2a6ab8', '#bcdcf0')
    m = crag(cv, [(0.0, 0.60), (0.20, 0.24), (0.36, 0.38), (0.56, 0.14), (0.78, 0.36), (1.0, 0.28), (1.0, 0.9), (0.0, 0.9)], top='#a8b0c0', bot='#4a5468', clip=C)
    snowcap(cv, m, 0.30)
    cv.over('#5a8a48', ell(0.5, 1.0, 0.6, 0.34) * C)
    for (a, b) in (((0.86, 0.50), (0.20, 0.58)), ((0.20, 0.58), (0.84, 0.72))):                       # zigzag road with parapets
        S(cv, line([a, b], 0.05) * C, '#d8d0bc', bv=0.006, gl=0.3, sh=0.25, ol=0.4)
        cv.over('#8a8478', lines([((x, a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) + 0.024), (x, a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) + 0.036))
                                  for x in np.arange(min(a[0], b[0]) + 0.02, max(a[0], b[0]), 0.035)], mw(0.012, 0.005)) * C)
    horse(cv, 0.70, 0.83, 0.17, d=1, col='#6a4a32', legs='pull', head='fwd')
    horse(cv, 0.58, 0.82, 0.17, d=1, col='#8a5a34', legs='walk', head='fwd')
    coach(cv, 0.33, 0.86, 0.34)
    disc_rim(cv, C)


@tech('industrial')
def hz_tech_alpine_tunnels(cv):
    crag(cv, [(0.70, -0.05), (1.05, -0.05), (1.05, 1.05), (0.66, 1.05), (0.74, 0.80), (0.68, 0.60), (0.75, 0.40), (0.69, 0.20)], top='#9a948a', bot='#4a4640', cracks=12)
    S(cv, rect(0.04, 0.80, 0.70, 0.84), '#4a4640', bv=0.004, sh=0.3)                                     # rails
    for x in (0.18, 0.50):
        wheel(cv, x, 0.76, 0.06, col='#2a2a2e', spokes=6)
    S(cv, union(rect(0.10, 0.66, 0.58, 0.72), rect(0.12, 0.30, 0.16, 0.70), rect(0.46, 0.30, 0.50, 0.70), rect(0.10, 0.28, 0.52, 0.33)),
      '#2a2a30', bv=0.008, gl=0.4, sh=0.4)
    for i, y in enumerate((0.38, 0.50, 0.62)):                                                           # three rock drills
        S(cv, rect(0.18, y - 0.03, 0.46, y + 0.03), vgrad('#e0b860', '#8a6a2a', y - 0.03, y + 0.03), bv=0.01, gl=0.6, sh=0.3)
        S(cv, rect(0.46, y - 0.010, 0.72, y + 0.010), '#c8ccd4', bv=0.004, gl=0.8, sh=0.3)
        cv.add('#ffffff', ell(0.72, y, 0.02, 0.03) * 0.5)
    S(cv, line(bez3((0.16, 0.42), (0.02, 0.48), (0.10, 0.92), (-0.04, 0.96), 20), mw(0.03, 0.012)), '#1a1a1e', bv=0.006, gl=0.5, sh=0.3)   # air hose


@tech('stellar', field='space')
def hz_tech_low_energy_transfers(cv):
    K.planet(cv, 0.20, 0.78, 0.17, 'earth')
    K.planet(cv, 0.84, 0.20, 0.08, 'moon')
    lx, ly = 0.62, 0.40                                                                                 # the empty point the route loops round
    pts = bez3((0.30, 0.66), (0.48, 0.70), (0.80, 0.56), (0.74, 0.36), 18) + bez3((0.74, 0.36), (0.68, 0.20), (0.46, 0.26), (0.52, 0.42), 16) + \
        bez3((0.52, 0.42), (0.58, 0.56), (0.80, 0.46), (0.80, 0.26), 16)
    glowline(cv, pts, mw(0.022, 0.008), '#40ff80')
    cv.add('#a0ffc0', ring(lx, ly, 0.025, 0.025, mw(0.006, 0.0025)) * 0.6)
    cv.add('#a0ffc0', lines([((lx - 0.04, ly), (lx - 0.015, ly)), ((lx + 0.015, ly), (lx + 0.04, ly)), ((lx, ly - 0.04), (lx, ly - 0.015)), ((lx, ly + 0.015), (lx, ly + 0.04))], mw(0.006, 0.0025)) * 0.6)


# ===================================================================================== buildings (10)
@building('classical', 'mountain', tod='day')
def hz_road_cutting_gang(cv):
    crag(cv, [(0.18, 1.05), (0.30, 0.40), (0.46, 0.10), (0.70, -0.05), (1.05, -0.05), (1.05, 1.05)], top='#b0aca4', bot='#5a5650', cracks=14)
    S(cv, poly([(0.22, 0.62), (1.05, 0.56), (1.05, 0.64), (0.20, 0.70)]), '#d8d0bc', bv=0.006, gl=0.3, sh=0.3)     # the shelf
    cv.over('#4a4640', poly([(0.20, 0.70), (1.05, 0.64), (1.05, 0.66), (0.20, 0.72)]) * 0.6)
    drystone(cv, 0.10, 1.05, 0.72, 0.98)
    for x, d, c in ((0.46, 1, '#8a5a3a'), (0.74, 1, '#6a6a4a')):                                         # workers with picks
        P = person(cv, x, 0.64, 0.30, d=d, pose='brace', coat=c, legs='#4a3a2a', head='cap', headc='#5a4a3a')
        pick(cv, x + 0.04, 0.50, 0.16, ang=65)
    for (x, y) in ((0.62, 0.62), (0.66, 0.63), (0.90, 0.60)):
        S(cv, ell(x, y, 0.016, 0.01), '#8a867c', bv=0.004, sh=0.2)


@building('classical', 'snow', tod='day', clouds=0.6)
def hz_summit_shrine(cv):
    crag(cv, [(-0.05, 0.40), (0.12, 0.18), (0.30, 0.50), (-0.05, 0.62)], top='#d0d8e4', bot='#7a8494')
    crag(cv, [(1.05, 0.30), (0.86, 0.12), (0.70, 0.52), (1.05, 0.60)], top='#d0d8e4', bot='#7a8494')
    snow_drift(cv, 0.72, 0.015)
    b = house(cv, 0.46, 0.82, 0.34, 0.24, wall='#8a8a86', roof='gable', roofc='#5a5a62', rh=0.14, courses='stone', windows='none', doorc='#2a2420')
    D(cv, union(rect(0.43, 0.70, 0.49, 0.82), ell(0.46, 0.70, 0.03)), '#2a2420', depth=-1)
    S(cv, rect(0.75, 0.54, 0.78, 0.86), '#6a4a2a', bv=0.004, sh=0.3)                                     # the post and its tablet
    S(cv, rect(0.70, 0.50, 0.84, 0.62), vgrad('#d8a050', '#8a5a20', 0.5, 0.62), bv=0.01, gl=0.7, sh=0.35)
    cv.over('#6a4010', lines([((0.72, 0.53 + i * 0.022), (0.82, 0.53 + i * 0.022)) for i in range(4)], mw(0.006, 0.0025)) * 0.5)
    cv.add('#ffffff', lines([((x, y), (x + 0.16, y - 0.03)) for x, y in ((0.05, 0.62), (0.58, 0.40), (0.20, 0.46), (0.80, 0.70))], mw(0.006, 0.0025)) * 0.5)
    snow_drift(cv, 0.86, 0.012)


@building('classical', 'mountain', tod='day')
def hz_mansio_of_the_pass(cv):
    crag(cv, [(0.56, 0.72), (0.80, 0.30), (0.96, 0.18), (1.05, 0.20), (1.05, 0.72)], top='#9a9a90', bot='#6a6a5a')
    S(cv, line([(0.70, 0.74), (0.86, 0.62), (0.76, 0.52), (0.94, 0.40), (1.05, 0.34)], 0.03), '#d8ccac', bv=0.004, gl=0.2, sh=0.2, ol=0.35)   # the steep road down
    drystone(cv, 0.04, 0.96, 0.78, 0.86, col='#c8bca0')                                                   # yard wall
    house(cv, 0.36, 0.78, 0.56, 0.20, wall='#e4d8bc', roof='hip', roofc='#b0533a', rh=0.10, courses='stone', windows='slits')
    cv.over('#8a3a22', lines([((x, 0.48), (x - 0.02, 0.58)) for x in np.arange(0.10, 0.64, 0.035)], mw(0.006, 0.0025)) *
            poly([(0.06, 0.58), (0.18, 0.48), (0.54, 0.48), (0.66, 0.58)]) * 0.35)
    S(cv, rect(0.66, 0.66, 0.70, 0.78), '#e4d8bc', bv=0.006, sh=0.3)                                    # yard gate post
    horse(cv, 0.82, 0.84, 0.18, d=-1, col='#7a5a3a', legs='stand', head='low')
    cv.over('#5a8a3a', band(0.86, 1.05) * 0.6)


@building('medieval', 'snow', tod='dusk', clouds=0.2)
def hz_pass_hospice(cv):
    b = house(cv, 0.44, 0.84, 0.62, 0.40, wall='#ece8e0', roof='gable', roofc='#5a5e68', rh=0.12, courses=None, windows='rows', lit=True, storeys=3)
    S(cv, rect(0.68, 0.24, 0.80, 0.34), '#e4e0d8', bv=0.008, sh=0.3)                                    # small bell tower
    D(cv, union(rect(0.715, 0.26, 0.765, 0.32), ell(0.74, 0.26, 0.025)), '#2a2a32', depth=-1)
    bell(cv, 0.74, 0.295, 0.05)
    S(cv, poly([(0.66, 0.24), (0.74, 0.16), (0.82, 0.24)]), '#5a5e68', bv=0.008, sh=0.3)
    chimney(cv, 0.22, 0.40, 0.08, 0.04, col='#a8a4a0')
    snow_drift(cv, 0.84, 0.02)
    cv.add('#ffc060', blur(ell(0.44, 0.90, 0.12, 0.03), 0.02) * 0.4)


@building('medieval', 'mountain', tod='day')
def hz_muleteers_guild(cv):
    S(cv, poly([(-0.05, 1.05), (-0.05, 0.92), (1.05, 0.46), (1.05, 0.60), (0.4, 1.05)]), '#b8a888', bv=0.01, gl=0.2, sh=0.3)    # stony path
    for (x, y) in ((0.12, 0.98), (0.36, 0.88), (0.58, 0.80), (0.86, 0.66)):
        S(cv, ell(x, y, 0.02, 0.012), '#8a8070', bv=0.004, sh=0.2)
    for i, (x, y) in enumerate(((0.14, 0.94), (0.40, 0.83), (0.64, 0.72))):
        mule_(cv, x, y, 0.20, d=1, col=('#6a5040', '#7a6a5a', '#5a4434')[i], pack=('#a8804a', '#c89a5a', '#a8281e')[i])
    person(cv, 0.86, 0.64, 0.26, d=1, pose='walk', coat='#a8281e', legs='#4a3a2a', head='hood', headc='#5a4a3a', weapon_='staff', wang=70)


@building('medieval', 'snow', tod='arctic', clouds=0.3)
def hz_rescue_dog_kennel(cv):
    snow_drift(cv, 0.78, 0.02)
    stbernard(cv, 0.50, 0.88, 0.50, d=1, breath=True)
    snow_drift(cv, 0.88, 0.012)


def stbernard(cv, x, base, s, d=1, breath=False):
    """A St Bernard in side view (towards d): rounded white body with a red-brown saddle, jointed legs (hind legs
    bent at stifle and hock), brown head with white blaze and muzzle, dark mask, drooping ears; s = body length."""
    BR, WH, DK = '#9a4e22', '#f6f2ea', '#3a2010'

    def f(u, v):
        return (x + d * u * s, base - v * s)
    lw = s * 0.11

    def leg(pts, col):
        S(cv, line([f(*p) for p in pts], lw), col, bv=min(0.012, lw * 0.3), gl=0.3, sh=0.3, ol=0.5)
        px, py = f(*pts[-1])
        S(cv, ell(px + d * s * 0.03, py - s * 0.02, s * 0.075, s * 0.04), col, bv=min(0.008, s * 0.02), gl=0.3, sh=0.2, ol=0.5)
    far = darken(WH, 0.18)
    leg([(0.30, 0.46), (0.33, 0.22), (0.36, 0.04)], far)                                  # far legs
    leg([(-0.26, 0.46), (-0.14, 0.26), (-0.28, 0.12), (-0.22, 0.04)], far)
    tail = line(bez(f(-0.46, 0.62), f(-0.66, 0.56), f(-0.58, 0.24), 14), s * 0.09)
    S(cv, tail, BR, bv=min(0.01, s * 0.03), gl=0.3, sh=0.3)
    cv.over(WH, tail * ell(*f(-0.60, 0.26), s * 0.08, s * 0.08))
    body = union(ell(*f(0.0, 0.56), s * 0.40, s * 0.21), ell(*f(0.28, 0.58), s * 0.20, s * 0.25), ell(*f(-0.30, 0.56), s * 0.20, s * 0.23))
    S(cv, body, WH, bv=min(0.03, s * 0.06), gl=0.3, sh=0.4)
    D(cv, body * union(ell(*f(-0.08, 0.72), s * 0.42, s * 0.16), ell(*f(-0.32, 0.66), s * 0.18, s * 0.16)), BR, ol=0.25)   # the saddle
    leg([(0.22, 0.46), (0.25, 0.22), (0.27, 0.04)], WH)                                   # near legs
    leg([(-0.34, 0.46), (-0.22, 0.26), (-0.36, 0.12), (-0.30, 0.04)], WH)
    D(cv, ell(*f(-0.30, 0.56), s * 0.14, s * 0.16) * band(0, f(0, 0.62)[1]), BR, ol=0.2)  # brown haunch
    hx, hy = f(0.48, 0.86)
    S(cv, union(ell(*f(0.36, 0.72), s * 0.12, s * 0.16), ell(hx, hy, s * 0.16, s * 0.145), ell(hx + d * s * 0.15, hy + s * 0.05, s * 0.11, s * 0.08)),
      BR, bv=min(0.025, s * 0.05), gl=0.3, sh=0.35)                                       # neck, skull, muzzle
    D(cv, union(rect(hx - s * 0.025, hy - s * 0.145, hx + s * 0.025, hy + s * 0.03), ell(hx + d * s * 0.17, hy + s * 0.075, s * 0.09, s * 0.06),
                ell(*f(0.40, 0.66), s * 0.09, s * 0.10)), WH, ol=0.0)                     # blaze, muzzle, white collar
    D(cv, ell(hx + d * s * 0.07, hy - s * 0.02, s * 0.05, s * 0.035), DK, ol=0.0)          # dark mask round the eye
    S(cv, ell(hx + d * s * 0.075, hy - s * 0.025, s * 0.018), '#0e0808', bv=0.003, gl=0.7, sh=0)
    S(cv, ell(hx + d * s * 0.255, hy + s * 0.04, s * 0.028, s * 0.024), '#0e0808', bv=0.003, gl=0.6, sh=0)   # nose
    S(cv, ell(hx - d * s * 0.07, hy + s * 0.05, s * 0.065, s * 0.12), DK, bv=min(0.012, s * 0.03), gl=0.2, sh=0.25)   # drooping ear
    if breath:
        smoke(cv, hx + d * s * 0.36, hy + s * 0.04, 0.05, n=3, col='#ffffff', a=0.6, drift=(0.03 * d, -0.02))


@building('renaissance', 'mountain', tod='day')
def hz_coaching_inn_of_the_pass(cv):
    b = house(cv, 0.46, 0.92, 0.66, 0.62, wall='#f2eee4', roof='hip', roofc='#5a5048', rh=0.10, windows='none', door=False)
    for r, y in enumerate((0.40, 0.56)):
        for x in (0.24, 0.40, 0.56, 0.72) if r else (0.24, 0.40, 0.56):
            D(cv, rect(x - 0.035, y - 0.05, x + 0.035, y + 0.05), '#2a3440', depth=-1)
            for k in (-1, 1):
                S(cv, rect(x + k * 0.035 - (0.03 if k < 0 else 0), y - 0.05, x + k * 0.035 + (0.03 if k > 0 else 0), y + 0.05), '#2a7a4a', bv=0.003, gl=0.3, sh=0.2, ol=0.4)
    for x in (0.24, 0.46, 0.68):                                                                         # arched stable doors
        D(cv, union(rect(x - 0.07, 0.76, x + 0.07, 0.92), ell(x, 0.76, 0.07)), '#5a3a22', depth=-1)
        cv.over('#3a2414', lines([((x, 0.71), (x, 0.92))], mw(0.008, 0.003)))
    # the hanging painted inn sign: a board with a coach horn
    thin(cv, line([(0.79, 0.34), (0.95, 0.34)], mw(0.014, 0.006)), IRON, sh=0.3)
    thin(cv, lines([((0.83, 0.34), (0.83, 0.38)), ((0.93, 0.34), (0.93, 0.38))], mw(0.008, 0.003)), IRON)
    S(cv, rect(0.80, 0.38, 0.96, 0.52), '#e8c040', bv=0.01, gl=0.5, sh=0.4)
    posthorn(cv, 0.88, 0.45, 0.11, col='#2a5a3a', cord='#a8281e')


@building('renaissance', 'snow', tod='arctic', clouds=0.3)
def hz_mountain_road_depot(cv):
    S(cv, poly([(0.30, 1.05), (0.80, 1.05), (0.60, 0.70), (0.52, 0.70)]), '#d8dde4', bv=0.006, sh=0.2)        # the cleared road
    stonehouse(cv, 0.26, 0.80, 0.40, 0.26, wall='#8a8880', roofc='#3a3e46', rh=0.10, storeys=1)
    for (x, b_, h) in ((0.94, 1.00, 0.34), (0.74, 0.86, 0.20), (0.64, 0.76, 0.12), (0.58, 0.71, 0.07)):
        marker_pole(cv, x, b_, h, w=0.012 * h / 0.2)
    for x in (0.46, 0.50):                                                                                # shovels against the wall
        S(cv, line([(x, 0.58), (x + 0.02, 0.76)], mw(0.012, 0.005)), '#7a5a3a', bv=0.003, sh=0.2)
        S(cv, poly([(x + 0.005, 0.74), (x + 0.04, 0.74), (x + 0.045, 0.82), (x + 0.0, 0.82)]), '#6a7078', bv=0.004, gl=0.6, sh=0.3)
    S(cv, union(rect(0.08, 0.80, 0.36, 0.83), line(bez((0.36, 0.83), (0.42, 0.83), (0.42, 0.76), 8), 0.02)), '#7a4a2a', bv=0.006, gl=0.3, sh=0.35)   # sledge
    S(cv, union(rect(0.12, 0.83, 0.14, 0.87), rect(0.30, 0.83, 0.32, 0.87), rect(0.08, 0.87, 0.38, 0.89)), '#4a3020', bv=0.004, sh=0.3)
    snow_drift(cv, 0.92, 0.01, x0=XL, x1=0.36)


@building('industrial', 'mountain', tod='day')
def hz_tunnel_portal_works(cv):
    crag(cv, [(XL, 0.10), (0.30, 0.0), (0.70, 0.04), (XR, 0.12), (XR, 0.80), (XL, 0.80)], top='#a8a49a', bot='#5a5650', cracks=10)
    pm = sub(rect(0.18, 0.24, 0.82, 0.86), union(rect(0.32, 0.50, 0.68, 0.87), ell(0.5, 0.50, 0.18, 0.16)))
    S(cv, pm, vgrad('#c8c0b0', '#8a8274', 0.24, 0.86), bv=0.012, gl=0.2, sh=0.4)
    courses_m = lines([((0.18, y), (0.82, y)) for y in np.arange(0.28, 0.86, 0.05)], mw(0.006, 0.0025))
    cv.over('#5a544a', courses_m * pm * 0.5)
    D(cv, union(rect(0.32, 0.50, 0.68, 0.87), ell(0.5, 0.50, 0.18, 0.16)), '#121014', depth=-1)
    S(cv, union(*[rot(rect(0.5 - 0.02, 0.32, 0.5 + 0.02, 0.36), a, 0.5, 0.50) for a in (-60, -30, 0, 30, 60)]), '#d8d0c0', bv=0.004, sh=0.2)   # voussoirs
    S(cv, rect(0.14, 0.40, 0.88, 0.43), '#6a5a4a', bv=0.006, gl=0.5, sh=0.3)                              # air pipe
    S(cv, rect(0.84, 0.43, 0.87, 0.90), '#6a5a4a', bv=0.006, gl=0.5, sh=0.3)
    cv.over('#6a645a', band(0.86, 1.05))
    S(cv, union(rect(0.30, 0.90, 0.70, 0.915), rect(0.22, 0.95, 0.78, 0.965)), '#3a3a40', bv=0.003, sh=0.2)   # rails
    S(cv, poly([(0.38, 0.72), (0.66, 0.72), (0.62, 0.86), (0.42, 0.86)]), '#8a4a2a', bv=0.01, gl=0.3, sh=0.4)   # the rock wagon
    S(cv, ell(0.52, 0.72, 0.12, 0.04) * band(0.0, 0.72), '#8a867c', bv=0.01, sh=0.2)
    for x in (0.45, 0.59):
        wheel(cv, x, 0.88, 0.028, col='#2a2a2e', spokes=0)


@building('stellar', 'orbit', limb_y=0.70)
def hz_transfer_planning_office(cv):
    K.planet(cv, 0.80, 0.22, 0.06, 'moon')
    pts = bez3((0.20, 0.62), (0.34, 0.30), (0.70, 0.52), (0.62, 0.30), 18) + bez3((0.62, 0.30), (0.56, 0.12), (0.86, 0.12), (0.80, 0.22), 14)
    glowline(cv, pts, mw(0.018, 0.007), '#40ff80')
    frame = sub(rect(-0.05, -0.05, 1.05, 1.05), union(poly([(0.10, 0.08), (0.90, 0.08), (0.96, 0.76), (0.04, 0.76)])))
    S(cv, frame, vgrad('#3a4048', '#16181c', 0.0, 1.0), bv=0.02, gl=0.4, sh=0.4)
    S(cv, union(line([(0.5, 0.08), (0.5, 0.76)], 0.03), line([(0.07, 0.42), (0.93, 0.42)], 0.025)), '#2a2e36', bv=0.008, gl=0.4, sh=0.3)
    S(cv, poly([(-0.05, 0.84), (1.05, 0.84), (1.05, 1.05), (-0.05, 1.05)]), '#22262e', bv=0.01, gl=0.3, sh=0.3)    # console
    for x, c in ((0.16, '#40ff80'), (0.30, '#ffb040'), (0.70, '#40c0ff'), (0.84, '#40ff80')):
        glowdot(cv, x, 0.90, 0.012, c, 0.8)


# ===================================================================================== World Wonders (2) + capstone
def _gsb_splash(cv):
    # the storm over the ridge; in the foreground a canon in his black cassock and a big dog, a traveller behind
    cv.add('#ffffff', lines([((x, y), (x + 0.22, y + 0.05)) for x, y in [(XL + 0.15 * i, 0.06 + 0.11 * ((i * 7) % 5)) for i in range(12)]], 0.0025) * 0.45)
    snow_drift(cv, 0.90, 0.015)
    figure(cv, -0.02, 0.97, 0.24, d=1, pose='walk', coat='#6a5a4a', legs='#3a3030', hat='hood', hatc='#8a7a6a')     # the traveller
    figure(cv, 0.12, 1.00, 0.40, d=1, pose='walk', coat=CASSOCK, robe=CASSOCK, hat='hair', hatc='#4a3a2a')        # the canon
    S(cv, line([(0.205, 0.80), (0.24, 1.0)], 0.008), '#5a3a22', bv=0.002, sh=0.2)                                   # his staff
    stbernard(cv, 0.40, 0.99, 0.24, d=1, breath=True)
    cv.add('#ffffff', lines([((x, y), (x + 0.12, y + 0.03)) for x, y in [(XL + 0.21 * i, 0.70 + 0.05 * ((i * 3) % 4)) for i in range(9)]], 0.002) * 0.5)


def _hospice(cv, x0, x1, top, base):
    """The hospice: a massive plain stone block, rows of small windows, a slate roof under thick snow."""
    S(cv, rect(x0, top, x1, base), hgrad('#bcb8b0', '#7a7870', x0, x1), bv=0.012, gl=0.15, sh=0.45)
    cols = max(6, int(round((x1 - x0) / 0.08)))
    rows = 5
    for r in range(rows):
        for c in range(cols):
            x = x0 + (c + 0.5) * (x1 - x0) / cols
            y = top + 0.035 + r * (base - top - 0.06) / rows
            if abs(x - (x0 + x1) / 2) < 0.04 and r == rows - 1:
                continue
            D(cv, rect(x - 0.012, y, x + 0.012, y + 0.032), '#2a2e3a' if (r * 3 + c) % 7 else '#ffd890', depth=-1)
    rh = 0.09
    roof = poly([(x0 - 0.02, top + 0.005), (x0 + 0.06, top - rh), (x1 - 0.06, top - rh), (x1 + 0.02, top + 0.005)])
    S(cv, roof, vgrad('#6a7080', '#3a3e48', top - rh, top), bv=0.01, gl=0.25, sh=0.35)
    snow = union(poly([(x0 - 0.03, top + 0.012), (x0 + 0.055, top - rh - 0.025), (x1 - 0.055, top - rh - 0.025), (x1 + 0.03, top + 0.012), (x1 + 0.03, top - 0.012), (x0 - 0.03, top - 0.012)]),
                 *[ell(x, top + 0.006, 0.02, 0.014) for x in np.linspace(x0, x1, 9)])                       # thick snow, overhanging
    S(cv, snow, vgrad('#ffffff', '#c8d8e8', top - rh - 0.03, top + 0.02), bv=0.02, gl=0.4, sh=0.3, ol=0.35)
    cx = (x0 + x1) / 2
    D(cv, union(rect(cx - 0.03, base - 0.08, cx + 0.03, base), ell(cx, base - 0.08, 0.03)), '#ffc870', depth=-1)   # the lit door
    cv.glow(rect(cx - 0.03, base - 0.08, cx + 0.03, base), '#ffb050', 0.03, 0.6)
    # the church against the right end, with its little tower, snow on both roofs
    S(cv, rect(x1, top + 0.12, x1 + 0.14, base), '#aaa69e', bv=0.01, gl=0.15, sh=0.4)
    S(cv, poly([(x1 - 0.01, top + 0.12), (x1 + 0.07, top + 0.04), (x1 + 0.15, top + 0.12)]), SNOW, bv=0.01, gl=0.3, sh=0.3, ol=0.4)
    S(cv, rect(x1 + 0.04, top - 0.08, x1 + 0.10, top + 0.06), '#b8b4ac', bv=0.006, sh=0.3)
    S(cv, poly([(x1 + 0.03, top - 0.08), (x1 + 0.07, top - 0.16), (x1 + 0.11, top - 0.08)]), SNOW, bv=0.006, gl=0.3, sh=0.3, ol=0.4)
    D(cv, rect(x1 + 0.055, top - 0.05, x1 + 0.085, top), '#2a2e3a', depth=-1)


@wonder('medieval', 'snow', tod='arctic', horizon=0.62, people='none', clouds=0.5, splash=_gsb_splash)
def hz_great_st_bernard_hospice(cv):
    # snowy rock peaks on both sides of the col
    for pts in ([(XL if not ICON else -0.05, 0.62), (-0.02 if ICON else -0.20, 0.16), (0.14, 0.36), (0.26, 0.62)],
                [(0.62, 0.62), (0.86, 0.08), (1.10 if ICON else 1.08, 0.28), (XR if not ICON else 1.05, 0.62)]):
        m = crag(cv, pts, top='#a8b0c0', bot='#4a5468', cracks=6)
        snowcap(cv, m, 0.40)
    if ICON:
        _hospice(cv, 0.14, 0.76, 0.32, 0.66)
    else:
        _hospice(cv, -0.10, 0.92, 0.24, 0.72)
    snow_drift(cv, 0.68 if ICON else 0.74, 0.012, x0=XL if not ICON else -0.05, x1=XR if not ICON else 1.05)
    if ICON:                                                                                            # the dark summit lake
        lake = ell(0.5, 0.86, 0.62, 0.11)
        cv.over(vgrad('#2a3a52', '#0e1626', 0.76, 0.97), lake)
        cv.add('#8aa0c0', lake * lines([((x, 0.82 + 0.03 * ((i * 3) % 4)), (x + 0.10, 0.82 + 0.03 * ((i * 3) % 4))) for i, x in enumerate(np.arange(0.0, 1.0, 0.13))], mw(0.006, 0.002)) * 0.4)
    else:                                                                                               # frozen, to the right
        lake = ell(1.02, 0.84, 0.36, 0.06)
        cv.over(vgrad('#b8c8d8', '#7a90a8', 0.78, 0.90), lake)


def _semm_splash(cv):
    # the tunnel mouth in the crag beyond and hikers on the meadow
    D(cv, union(rect(1.13, 0.30, 1.21, 0.38), ell(1.17, 0.30, 0.04)), '#0e0e12', depth=-1)
    for i, x in enumerate((-0.16, -0.08, 0.0)):
        figure(cv, x, 0.995, 0.15, d=1, pose='point' if i == 1 else 'stand', coat=('#8a2a24', '#3a5a7a', '#6a6a3a')[i], legs='#3a3030', hat=('hair', 'top', 'bonnet')[i])


@wonder('industrial', 'forest', tod='day', horizon=0.60, people='none', clouds=0.4, splash=_semm_splash)
def hz_semmering_railway(cv):
    L0, L1 = (-0.05, 1.05) if ICON else (XL, XR)
    crag(cv, [(L0, 0.10), (L0 + 0.08, 0.20), (L0 + 0.16, 0.90), (L0, 0.95)], top='#d8d4c8', bot='#8a8678', cracks=6)
    crag(cv, [(L1, 0.06), (L1 - 0.10, 0.14), (L1 - 0.16, 0.90), (L1, 0.95)], top='#d8d4c8', bot='#8a8678', cracks=6)
    rng = cv.rng
    for i in range(14 if ICON else 26):                                                                   # firs in the gorge
        fir(cv, L0 + (L1 - L0) * rng.random(), 0.80 + 0.06 * rng.random(), 0.10 + 0.06 * rng.random(), col=('#1e3a22', '#2a4a2c', '#24442a')[i % 3])
    # the two-tier viaduct on a CURVE: a circular arc bowing towards us, seen from the meadow below - the
    # middle is near (tall, low base, wide arches), the ends recede (short, foreshortened)
    cx, R = 0.5, (0.60 if ICON else 0.95)
    th = math.radians(62)

    def at(t):                     # t in -1..1 along the arc -> (x, base y, height, nearness)
        a = t * th
        x = cx + R * math.sin(a)
        n = 1.0 / (1.0 + 1.6 * (1 - math.cos(a)))
        return x, 0.66 + 0.34 * n, 0.58 * n, n
    n_up = 10 if ICON else 16
    ts = np.linspace(-1, 1, n_up + 1)
    P = [at(t) for t in ts]
    upper, lower, holes = Z(), Z(), Z()
    for i in range(n_up):
        (xa, ba, ha, na), (xb, bb, hb, nb) = P[i], P[i + 1]
        da, db = ba - ha, bb - hb                                           # deck line
        ma, mb = ba - ha * 0.45, bb - hb * 0.45                             # the line between the tiers
        upper = union(upper, poly([(xa, da), (xb, db), (xb, mb), (xa, ma)]))
        lower = union(lower, poly([(xa, ma), (xb, mb), (xb, bb), (xa, ba)]))
        w, xm = (xb - xa) * 0.30, (xa + xb) / 2
        dm, mm, bm, hm = (da + db) / 2, (ma + mb) / 2, (ba + bb) / 2, (ha + hb) / 2
        holes = union(holes, rect(xm - w, dm + hm * 0.14 + w, xm + w, mm - hm * 0.03), ell(xm, dm + hm * 0.14 + w, w, w))   # upper arch
        if i % 2 == 0 and i + 2 <= n_up:                                    # the lower tier: one wide arch for two spans
            (xc, bc, hc, nc) = P[i + 2]
            w2, xm2 = (xc - xa) * 0.30, (xa + xc) / 2
            mm2, bm2, hm2 = (ma + bc - hc * 0.45) / 2, (ba + bc) / 2, (ha + hc) / 2
            holes = union(holes, rect(xm2 - w2, mm2 + hm2 * 0.10 + w2, xm2 + w2, bm2 + 0.02), ell(xm2, mm2 + hm2 * 0.10 + w2, w2, w2))
    via = sub(union(upper, lower), holes)
    S(cv, via, vgrad('#d0cabc', '#8a8476', 0.38, 1.0), bv=0.01, gl=0.2, sh=0.4)
    cv.over('#6a6458', via * lines([((P[i][0], P[i][1] - P[i][2] * f_), (P[i + 1][0], P[i + 1][1] - P[i + 1][2] * f_)) for i in range(n_up) for f_ in (0.15, 0.3, 0.6, 0.75, 0.9)],
                                   mw(0.005, 0.002)) * 0.35)
    S(cv, union(*[line([(P[i][0], P[i][1] - P[i][2] * 0.45), (P[i + 1][0], P[i + 1][1] - P[i + 1][2] * 0.45)], 0.014 * (P[i][3] + 0.2)) for i in range(n_up)]),
      '#a8a294', bv=0.004, sh=0.25)                                                                       # cornice between the tiers
    # the train on the curve: locomotive at the near middle, green carriages receding to the left
    def deck_at(t):
        x, b, h, n = at(t)
        return x, b - h, n
    x, y, n = deck_at(0.18)
    locomotive(cv, x, y, 0.20 * n, d=1)
    for t in ((-0.06, -0.28, -0.48) if ICON else (-0.06, -0.28, -0.48, -0.66)):
        x, y, n = deck_at(t)
        carriage(cv, x, y, 0.17 * n, col='#2a5a3a')
    S(cv, union(*[line([(P[i][0], P[i][1] - P[i][2] + 0.004), (P[i + 1][0], P[i + 1][1] - P[i + 1][2] + 0.004)], 0.018 * (P[i][3] + 0.2)) for i in range(n_up)]),
      '#bab4a6', bv=0.004, sh=0.3)                                                                        # parapet, in front of the wheels
    for i in range(4 if ICON else 8):                                                                     # near firs at the foot
        x = L0 + (L1 - L0) * (i + 0.5) / (4 if ICON else 8)
        if abs(x - 0.5) > 0.12:
            fir(cv, x, 1.02, 0.14 + 0.05 * rng.random(), col='#1e3a22')


def _admin_splash(cv):
    person(cv, 0.70, 0.86, 0.20, d=-1, pose='hold', coat='#2a3a5a', legs='#3a3a40', head='bicorne', weapon_='tablet')   # the clerk
    for i, x in enumerate((-0.16, -0.04, 1.10, 1.20)):
        person(cv, x, 0.98, 0.18, d=1 if x < 0.5 else -1, pose='shoulder', coat=('#6a4a2a', '#4a5a3a', '#6a4a2a', '#5a3a2a')[i], legs='#3a3030', head='cap', weapon_='staff')
    coach(cv, 1.04, 0.84, 0.22, d=-1)
    horse(cv, 0.90, 0.83, 0.12, d=-1, col='#6a4a32', legs='stand', head='low')


@wonder('renaissance', 'snow', tod='day', horizon=0.56, people='none', clouds=0.3, national=True, splash=_admin_splash)
def hz_capstone_pass(cv):
    for pts in ([(XL if not ICON else -0.05, 0.56), (0.0 if ICON else -0.10, 0.20), (0.22, 0.56)],
                [(0.60, 0.56), (0.92, 0.14), (XR if not ICON else 1.05, 0.40), (XR if not ICON else 1.05, 0.56)]):
        m = crag(cv, pts, top='#b0b8c8', bot='#5a6478')
        snowcap(cv, m, 0.36)
    # the zigzag road below (splash shows more of it)
    for a, b in (((0.30, 0.86), (XR if not ICON else 1.05, 0.70)),) + ((((XL, 0.94), (0.30, 0.86)),) if not ICON else ()):
        S(cv, line([a, b], 0.04), '#d8d0bc', bv=0.004, sh=0.2, ol=0.3)
    stonehouse(cv, 0.36, 0.84, 0.44, 0.30, wall='#9a968c', roofc='#3a3e48', rh=0.12, storeys=2)
    # the barrier pole and the signal bell
    S(cv, rect(0.62, 0.66, 0.66, 0.86), '#5a4a3a', bv=0.006, sh=0.3)
    bar = rot(rect(0.64, 0.665, 1.06, 0.695), 0, 0.64, 0.68)
    S(cv, bar, '#f2f0ea', bv=0.006, gl=0.4, sh=0.35)
    cv.over('#d02a20', bar * union(*[rect(x, 0.6, x + 0.05, 0.7) for x in np.arange(0.66, 1.06, 0.10)]))
    S(cv, union(rect(0.12, 0.62, 0.14, 0.86), rect(0.04, 0.62, 0.06, 0.86), rect(0.03, 0.60, 0.15, 0.63)), '#5a4a3a', bv=0.004, sh=0.3)
    bell(cv, 0.09, 0.67, 0.08)
    snow_drift(cv, 0.88, 0.012, x0=XL if not ICON else -0.05, x1=XR if not ICON else 1.05)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_jp', procs=4)
