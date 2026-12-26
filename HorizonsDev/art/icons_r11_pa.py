"""Round 11 "Grandeur" - batch PA: World and National Wonders of Africa and the Near East (24 ids, icon + splash).

    python icons_r11_pa.py [ids] [--procs 4]                              -> art/out/r11_pa/icon, big, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_pa.py; Remove-Item Env:PAINT_MODE   -> the 24 splashes

Painter r11-art-w1, 2026-11-28. Every main subject is hand-drawn as itself (decision 8); own motifs at the top.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
import kit_scenery as KS

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)

L0, L1 = XMIN - 0.06, XMAX + 0.06          # full-width ends (icon: -0.06 .. 1.06)


# ===================================================================================== own motifs
def parch(cx, spring, w, bottom, rise=None):
    """A pointed-arch opening mask: sides from `bottom` up to `spring`, pointed crown `rise` above it."""
    rise = w * 0.8 if rise is None else rise
    hw = w / 2
    left = bez((cx - hw, spring), (cx - hw, spring - rise * 0.7), (cx, spring - rise), 10)
    right = [(2 * cx - x, y) for x, y in left[::-1]]
    return poly([(cx - hw, bottom)] + left + right[1:] + [(cx + hw, bottom)])


def rarch(cx, spring, w, bottom):
    """A round-arch opening mask."""
    return union(rect(cx - w / 2, spring, cx + w / 2, bottom), ell(cx, spring, w / 2, w / 2) * band(-9, spring + 0.002))


def ott_minaret(cv, x, base, h, w=0.026, col='#ece4d4', cap='#7c848e', balconies=3, finial=GOLD):
    """An Ottoman pencil minaret: fluted shaft, balconies, a tall lead cone."""
    top = base - h
    S(cv, rect(x - w / 2, top, x + w / 2, base), hgrad(lighten(col, 0.12), darken(col, 0.25), x - w / 2, x + w / 2), bv=w * 0.3, gl=0.3, sh=0.25, ol=0.45)
    for i in range(balconies):
        y = top + h * (0.10 + 0.17 * i)
        S(cv, rect(x - w * 0.95, y - 0.006, x + w * 0.95, y + 0.006), lighten(col, 0.05), bv=0.002, gl=0.2, sh=0.1, ol=0.4)
    S(cv, poly([(x - w * 0.62, top + 0.002), (x, top - w * 4.2), (x + w * 0.62, top + 0.002)]), vgrad(lighten(cap, 0.25), darken(cap, 0.2), top - w * 4, top), bv=0.003, gl=0.6, sh=0.1, ol=0.45)
    if finial:
        thin(cv, line([(x, top - w * 4.0), (x, top - w * 5.0)], mw(0.008, 0.003)), finial, sh=0)


def lead_dome(cv, cx, base, rx, ry, col='#7c848e', drum=0.0, drumc='#e4d8c4', windows=True, finial=GOLD):
    """A lead-covered dome on an optional windowed drum; base = the drum's foot."""
    if drum:
        S(cv, rect(cx - rx * 0.92, base - drum, cx + rx * 0.92, base), drumc, bv=0.006, gl=0.2, sh=0.25)
        if windows:
            n = max(4, int(rx / 0.03))
            D(cv, union(*[rarch(cx - rx * 0.8 + rx * 1.6 * (i + 0.5) / n, base - drum * 0.62, rx * 0.06, base - drum * 0.2) for i in range(n)]), '#3a3a4a', depth=-1)
    y = base - drum
    S(cv, ell(cx, y, rx, ry) * band(-9, y + 0.002), rgrad(cx - rx * 0.35, y - ry * 0.7, rx * 1.5, lighten(col, 0.35), darken(col, 0.3)), bv=min(rx, ry) * 0.25, gl=0.55, sh=0.3)
    if finial:
        thin(cv, line([(cx, y - ry), (cx, y - ry - 0.05 * rx / 0.15)], mw(0.012, 0.005)), finial, sh=0)
        S(cv, ell(cx, y - ry - 0.03 * rx / 0.15, 0.010), finial, bv=0.004, gl=0.7, sh=0)


def arcade(cv, x0, x1, top, base, n, col, hole='#3a2a22', spring=0.55, pointed=False, open_w=0.62, trim=None):
    """A wall pierced by n arches (round or pointed)."""
    S(cv, rect(x0, top, x1, base), vgrad(lighten(col, 0.08), darken(col, 0.12), top, base), bv=0.006, gl=0.15, sh=0.3)
    g = (x1 - x0) / n
    sy = top + (base - top) * (1 - spring)
    holes = Z()
    for i in range(n):
        cx = x0 + g * (i + 0.5)
        holes = union(holes, parch(cx, sy, g * open_w, base) if pointed else rarch(cx, sy, g * open_w, base))
    D(cv, holes, hole, depth=-1)
    if trim:
        D(cv, rect(x0, top, x1, top + 0.012), trim)
    return holes


def dhow(cv, cx, wl, s, d=1, hull='#6a4428', sail='#f2ead6'):
    """A lateen-rigged dhow / felucca in side view; s = length."""
    L = s
    hm = poly([(cx - d * L * 0.50, wl - L * 0.11), (cx + d * L * 0.56, wl - L * 0.17), (cx + d * L * 0.36, wl + L * 0.04), (cx - d * L * 0.42, wl + L * 0.04)])
    S(cv, hm, vgrad(lighten(hull, 0.15), darken(hull, 0.3), wl - L * 0.15, wl + L * 0.04), bv=0.006, gl=0.3, sh=0.2)
    mx = cx + d * L * 0.06
    thin(cv, line([(mx, wl - L * 0.1), (mx + d * L * 0.04, wl - L * 0.62)], mw(0.008, 0.003)), '#4a3220', sh=0.1)
    tack, peak, clew = (cx + d * L * 0.46, wl - L * 0.22), (cx - d * L * 0.36, wl - L * 1.0), (cx - d * L * 0.30, wl - L * 0.20)
    belly = bez(peak, (cx - d * L * 0.48, wl - L * 0.5), clew, 10)
    S(cv, poly([tack, peak] + belly[1:]), sail, bv=0.008, gl=0.3, sh=0.2, ol=0.45)
    thin(cv, line([tack, peak], mw(0.008, 0.003)), '#5a3a1a', sh=0)
    cv.add('#ffffff', blur(rect(cx - L * 0.5, wl + L * 0.02, cx + L * 0.5, wl + L * 0.05), 0.006) * 0.3)


def locomotive(cv, cx, base, s, d=1, col='#1e1e22', trim='#a8281e', brass='#c8a24a', smoke=True):
    """A small early-20th-century steam locomotive with tender, side view; s = length; d = travel direction."""
    L = s
    f = lambda u: cx + d * u * L

    def R(u0, u1, y0, y1):
        a, b = sorted((f(u0), f(u1)))
        return rect(a, y0, b, y1)
    r = L * 0.075
    yb = base - r * 2.0                       # running board
    bc, br = yb - L * 0.075, L * 0.075        # boiler centre / radius
    for u in (-0.36, -0.24):                  # tender wheels
        wheel(cv, f(u), base - r * 0.7, r * 0.7, col='#2a2a2e', spokes=8)
    S(cv, R(-0.47, -0.15, yb - L * 0.16, yb + r * 0.4), col, bv=0.008, gl=0.3, sh=0.3)          # tender
    D(cv, R(-0.45, -0.17, yb - L * 0.15, yb - L * 0.13), '#3a3a40')
    S(cv, R(-0.15, 0.50, yb, yb + r * 0.5), darken(col, 0.1), bv=0.004, gl=0.3, sh=0.3)         # frame
    S(cv, R(-0.02, 0.46, bc - br, bc + br), col, bv=br * 0.6, gl=0.6, sh=0.3)   # boiler
    for u in (0.08, 0.22, 0.34):
        D(cv, R(u, u + 0.012, bc - br, bc + br), brass)
    S(cv, R(0.40, 0.49, bc - br * 1.08, bc + br * 1.05), '#2a2a2e', bv=0.006, gl=0.5, sh=0.2)   # smokebox
    S(cv, union(R(0.385, 0.445, bc - br - L * 0.13, bc - br + 0.004), R(0.37, 0.46, bc - br - L * 0.15, bc - br - L * 0.12)), col, bv=0.006, gl=0.5, sh=0.2)   # funnel
    S(cv, ell(f(0.22), bc - br, L * 0.035, L * 0.04) * band(-9, bc - br + 0.004), brass, bv=0.008, gl=0.8, sh=0.1)       # steam dome
    S(cv, R(-0.16, 0.01, bc - br - L * 0.11, yb + 0.002), col, bv=0.008, gl=0.3, sh=0.3)          # cab
    S(cv, R(-0.19, 0.04, bc - br - L * 0.13, bc - br - L * 0.105), darken(col, 0.2), bv=0.004, sh=0.1)
    D(cv, R(-0.05, 0.0, bc - br - L * 0.08, bc - br - L * 0.02), '#d8c888')
    S(cv, poly([(f(0.49), yb + 0.002), (f(0.56), base - 0.004), (f(0.47), base - 0.004)]), trim, bv=0.004, sh=0.1)   # pilot
    for u in (0.02, 0.17, 0.32):
        wheel(cv, f(u), base - r, r, col=trim, spokes=10)
    wheel(cv, f(0.44), base - r * 0.55, r * 0.55, col=trim, spokes=6)
    thin(cv, line([(f(0.02), base - r * 0.9), (f(0.32), base - r * 0.9)], mw(0.012, 0.005)), '#c8ccd2', sh=0)
    if smoke:
        K.puff(cv, f(0.42), bc - br - L * 0.2, L * 0.10, 5, drift=(-d * 0.05, -0.04))


def pylon(cv, x, base, h, col='#9aa2aa'):
    """A lattice high-voltage transmission tower."""
    top = base - h
    w0, w1 = h * 0.22, h * 0.07
    yk = top + h * 0.28
    segs = [[(x - w0 / 2, base), (x - w1 / 2, yk), (x, top)], [(x + w0 / 2, base), (x + w1 / 2, yk), (x, top)]]
    ys = np.linspace(base, yk, 5)
    for i in range(4):
        a, b = ys[i], ys[i + 1]
        wa, wb = w0 / 2 + (w1 / 2 - w0 / 2) * i / 4, w0 / 2 + (w1 / 2 - w0 / 2) * (i + 1) / 4
        segs += [[(x - wa, a), (x + wb, b)], [(x + wa, a), (x - wb, b)]]
    for yy, ww in ((top + h * 0.12, h * 0.36), (top + h * 0.26, h * 0.28)):
        segs.append([(x - ww / 2, yy), (x + ww / 2, yy)])
    thin(cv, lines(segs, mw(0.008, 0.0035)), col, sh=0.1, ol=0.3, ow=mw(0.004, 0.002))


def acacia(cv, x, base, s, leaf='#6a7a3a'):
    """An umbrella thorn tree (kit_scenery.acacia)."""
    KS.acacia(cv, x, base, s, leaf, '#4a3a2a', half=0.50, top=0.84, thick=0.12)


def broadleaf(cv, x, base, s, leaf='#2f6a2c'):
    """A round tropical canopy tree."""
    thin(cv, line([(x, base), (x, base - s * 0.55)], s * 0.08), '#4a3424', sh=0.1)
    m = union(ell(x, base - s * 0.72, s * 0.32, s * 0.24), ell(x - s * 0.22, base - s * 0.6, s * 0.22, s * 0.17), ell(x + s * 0.24, base - s * 0.62, s * 0.22, s * 0.17))
    S(cv, m, leaf, bv=0.02, gl=0.15, sh=0.2, ol=0.45)


def folk(cv, xs, base, s, coats, head='hair', headc=None, pose='stand', d=1, legs='#3a3430', step=0.0):
    """A row of small figures (splash scale)."""
    for i, x in enumerate(xs):
        person(cv, x, base + step * (i % 2), s * (0.94 + 0.06 * (i % 3)), d=d if i % 3 else -d, pose=pose if i % 2 else 'stand',
               coat=coats[i % len(coats)], legs=legs, head=head, headc=headc, skin=SKINS[(i * 3 + 2) % 5])


SIT = dict(h=(0.02, 0.62), n=(0.01, 0.50), p=(0.0, 0.16), l1=[(0.17, 0.10), (0.03, 0.02)], l2=[(-0.13, 0.10), (-0.01, 0.02)],
           a1=[(0.09, 0.34), (0.16, 0.26)], a2=[(-0.05, 0.34), (0.06, 0.24)])


def seated(cv, x, base, s, d=1, coat='#2a4a7a', head='turban', headc=None, book=True):
    person(cv, x, base, s, d=d, pose=SIT, coat=coat, legs=coat, head=head, headc=headc, wang=80)
    if book:
        S(cv, rect(x + d * s * 0.10 - s * 0.06, base - s * 0.30, x + d * s * 0.10 + s * 0.06, base - s * 0.22), '#f2e8cf', bv=0.003, gl=0.2, sh=0.1, ol=0.4)


def rockfx(cv, m, col, amt=0.25, scale=18):
    """Grain on a stone / earth area."""
    n = noise(cv.rng, scale, 3)
    cv.over(darken(col, 0.35), m * np.clip((n - 0.5) * 2.5, 0, 1) * amt)
    cv.over(lighten(col, 0.25), m * np.clip((0.45 - n) * 2.5, 0, 1) * amt * 0.7)


# ===================================================================================== Classical
def _meroe_pyr(cv, cx, base, w, col='#9a5236', trunc=0.0, chapel=True):
    h = w * 1.6
    top = base - h * (1 - trunc)
    ht = w / 2 * trunc
    m = poly([(cx - w / 2, base), (cx - ht, top), (cx + ht, top), (cx + w / 2, base)])
    S(cv, m, vgrad(lighten(col, 0.12), darken(col, 0.1), top, base), bv=0.006, gl=0.1, sh=0.35)
    cv.over(darken(col, 0.38), poly([(cx + ht * 0.3, top), (cx + w / 2, base), (cx + w * 0.10, base)]) * m * 0.75)   # the shaded east face
    cv.over(darken(col, 0.45), lines([((cx - w / 2, y), (cx + w / 2, y)) for y in np.arange(top + 0.02, base, 0.022)], mw(0.005, 0.002)) * m * 0.35)
    if trunc:
        cv.over(darken(col, 0.3), lines([((cx - ht, top + 0.008), (cx - ht * 0.2, top + 0.002)), ((cx + ht * 0.4, top + 0.004), (cx + ht, top + 0.01))], mw(0.006, 0.0025)) * 0.6)
    if chapel:                              # the small pylon-fronted offering chapel
        pw, ph = w * 0.42, h * 0.20
        S(cv, poly([(cx - pw / 2, base + 0.01), (cx - pw * 0.42, base - ph), (cx + pw * 0.42, base - ph), (cx + pw / 2, base + 0.01)]), lighten(col, 0.08), bv=0.004, gl=0.1, sh=0.35)
        D(cv, rect(cx - pw * 0.09, base - ph * 0.6, cx + pw * 0.09, base + 0.01), '#3a2016', depth=-1)


@wonder('classical', 'desert', flank=None, tod='noon', people='none', ground='#d8b070')
def hz_pyramids_of_meroe(cv):
    if not ICON:
        cv.over('#5a8a3a', band(0.705, 0.725) * 0.7)          # the green line of the Nile far off
        for x in (-0.20, 1.18):
            acacia(cv, x, 0.80, 0.22)
        for i, x in enumerate(np.arange(XMIN + 0.04, XMAX, 0.11)):
            if 0.08 < x < 0.92:
                continue
            _meroe_pyr(cv, x, 0.76 + 0.02 * (i % 2), 0.075 + 0.02 * (i % 3), trunc=(0.0, 0.3, 0.0, 0.45)[i % 4], chapel=False)
        for x in (-0.12, 1.12):
            _meroe_pyr(cv, x, 0.90, 0.16, trunc=0.2 if x < 0 else 0.0)
    _meroe_pyr(cv, 0.30, 0.74, 0.16, trunc=0.35, chapel=False)
    _meroe_pyr(cv, 0.80, 0.77, 0.20, col='#8a4a32', chapel=False)
    _meroe_pyr(cv, 0.50, 0.90, 0.38)
    shadow_under(cv, 0.5, 0.90, 0.5, 0.25)


def _stele(cv, cx, base, h, w, col='#8e8c8a', storeys=8):
    """An Aksumite stele: a slab carved as a many-storeyed tower, rounded head, false door at its foot."""
    top = base - h
    m = union(poly([(cx - w / 2, base), (cx - w * 0.44, top + w * 0.42), (cx + w * 0.44, top + w * 0.42), (cx + w / 2, base)]),
              ell(cx, top + w * 0.44, w * 0.44, w * 0.44))
    S(cv, m, hgrad(lighten(col, 0.2), darken(col, 0.25), cx - w / 2, cx + w / 2), bv=w * 0.12, gl=0.3, sh=0.4)
    y0, y1 = base - h * 0.16, top + w * 1.1
    ys = np.linspace(y0, y1, storeys + 1)
    for i in range(storeys):
        ya, yb = ys[i + 1], ys[i]
        D(cv, rect(cx - w * 0.46, yb - 0.008, cx + w * 0.46, yb), darken(col, 0.15))            # the timber band
        D(cv, ells([(cx + w * k, yb - 0.004, w * 0.05, 0.005) for k in (-0.3, -0.1, 0.1, 0.3)]), lighten(col, 0.15))   # beam ends
        if i % 2 == 0 and (yb - ya) > 0.03:
            D(cv, union(rect(cx - w * 0.30, ya + 0.01, cx - w * 0.08, yb - 0.014), rect(cx + w * 0.08, ya + 0.01, cx + w * 0.30, yb - 0.014)), darken(col, 0.35), depth=-1)
    D(cv, rect(cx - w * 0.16, base - h * 0.13, cx + w * 0.16, base - 0.004), darken(col, 0.4), depth=-1)   # false door
    D(cv, ell(cx, base - h * 0.07, w * 0.03), lighten(col, 0.2))
    S(cv, rect(cx - w * 0.75, base - 0.008, cx + w * 0.75, base + 0.02), darken(col, 0.05), bv=0.004, sh=0.3)   # base plate


@wonder('classical', 'country', flank=None, tod='day', people='none', ground='#6a9a48')
def hz_stelae_of_aksum(cv):
    if not ICON:
        K.hills(cv, 0.62, '#7a9a6a', 0.05)
        cv.over(vgrad('#7aaa58', '#4a7a32', 0.66, 1.0), band(0.70, 1.02))
        for x, h, w in ((-0.18, 0.34, 0.07), (-0.06, 0.22, 0.05), (1.10, 0.28, 0.06), (0.12, 0.18, 0.045)):
            _stele(cv, x, 0.80, h, w, storeys=4)
        # the great stele lies broken where it fell
        for (x0, x1, a) in ((0.96, 1.08, 3), (1.09, 1.20, -2), (1.21, 1.27, 6)):
            S(cv, rot(rect(x0, 0.86, x1, 0.92), a, (x0 + x1) / 2, 0.89), '#8a8886', bv=0.01, gl=0.2, sh=0.4)
            cv.over('#5a5856', rot(lines([((x, 0.865), (x, 0.915)) for x in np.arange(x0 + 0.02, x1, 0.03)], mw(0.006, 0.003)), a, (x0 + x1) / 2, 0.89) * 0.6)
        folk(cv, [-0.10, -0.04, 0.88, 0.94], 0.95, 0.14, ['#f4f0e6'], head='hood', headc='#f4f0e6', pose='walk', legs='#e8e2d4')
    _stele(cv, 0.26, 0.86, 0.34, 0.09, col='#9a9690', storeys=4)
    _stele(cv, 0.76, 0.86, 0.46, 0.11, col='#8a8884', storeys=5)
    _stele(cv, 0.52, 0.90, 0.80, 0.17, storeys=8)


@wonder('classical', 'desert', flank=['palms'], tod='day', ground='#c8a878', people='none')
def hz_waterworks_of_shushtar(cv):
    sand = '#d8b88a'
    # the river above, held by the long weir-bridge
    cv.over(vgrad('#6a9ab0', '#4a7a8a', 0.30, 0.38), band(0.30, 0.39))
    arcade(cv, L0, L1, 0.27, 0.35, int(14 * (L1 - L0)), sand, hole='#3a5a6a', spring=0.55)
    S(cv, rect(L0, 0.255, L1, 0.275), lighten(sand, 0.05), bv=0.004, sh=0.2)
    # the cliff
    cliff = poly([(L0, 0.40), (0.30, 0.39), (0.70, 0.41), (L1, 0.40), (L1, 0.90), (L0, 0.90)])
    S(cv, cliff, vgrad(lighten(sand, 0.05), darken(sand, 0.25), 0.4, 0.9), bv=0.01, gl=0.1, sh=0.3)
    rockfx(cv, cliff, sand, 0.3, 14)
    cv.over(darken(sand, 0.35), lines([((x, 0.40), (x + 0.02, 0.88)) for x in np.arange(L0, L1, 0.09)], mw(0.005, 0.002)) * cliff * 0.35)
    # mill houses on the ledges
    for x, y in ((0.14, 0.58), (0.86, 0.60), (0.50, 0.50)) + (((-0.12, 0.56), (1.14, 0.58)) if not ICON else ()):
        house(cv, x, y, 0.13, 0.09, wall=lighten(sand, 0.1), roof='dome', roofc=lighten(sand, 0.05), rh=0.05, windows='none', door=True, doorc='#3a2a1a')
    # tunnel mouths and the white cascades down the cliff
    for x in (0.30, 0.50, 0.70) + ((-0.05, 1.05) if not ICON else ()):
        D(cv, rarch(x, 0.63, 0.07, 0.68), '#2a2018', depth=-1)
        fall = poly([(x - 0.03, 0.66), (x + 0.03, 0.66), (x + 0.045, 0.92), (x - 0.045, 0.92)])
        cv.over(vgrad('#f4fbff', '#c8e8f4', 0.66, 0.92), fall * 0.95)
        cv.over('#9ac8dc', lines([((x + k, 0.67), (x + k * 1.4, 0.91)) for k in (-0.02, 0.0, 0.02)], mw(0.006, 0.0025)) * fall * 0.6)
    # the pool and spray below
    cv.over(vgrad('#8ac0d0', '#3a7a8a', 0.88, 1.0), band(0.90, 1.02))
    cv.add('#ffffff', blur(union(*[ell(x, 0.91, 0.07, 0.025) for x in (-0.05, 0.30, 0.50, 0.70, 1.05)]), 0.012) * 0.8)


# ===================================================================================== Medieval
@wonder('medieval', 'town', flank=None, tod='dusk', people='pilgrims')
def hz_umayyad_mosque(cv):
    marble, gold, green = '#f0ece2', '#d8a83a', '#2a6a3a'
    # the marble court
    cv.over(vgrad('#f4f0e8', '#b8b0a0', 0.80, 1.0), band(0.80, 1.02))
    cv.over('#9a9282', lines([((x, 0.80), (x + (x - 0.5) * 0.6, 1.02)) for x in np.arange(L0, L1, 0.08)] + [((L0, y), (L1, y)) for y in (0.84, 0.89, 0.95)], mw(0.004, 0.002)) * band(0.80, 1.02) * 0.5)
    # the long arcades either side, gold mosaic above the arches
    for (a, b) in ((L0, 0.30), (0.70, L1)):
        n = max(2, int((b - a) / 0.075))
        S(cv, rect(a, 0.50, b, 0.58), gold, bv=0.006, gl=0.5, sh=0.25)
        cv.over(green, ells([(a + (b - a) * (i + 0.5) / n, 0.535, 0.022, 0.026) for i in range(n)]) * 0.9)
        arcade(cv, a, b, 0.58, 0.81, n, marble, hole='#3a2a22', spring=0.6)
    # the central transept facade: gable, three arches, gold-ground mosaic of trees
    S(cv, poly([(0.28, 0.30), (0.50, 0.18), (0.72, 0.30)]), '#8a8a8e', bv=0.008, gl=0.3, sh=0.3)
    fac = rect(0.30, 0.30, 0.70, 0.81)
    S(cv, fac, vgrad('#f0d070', '#b88a2a', 0.30, 0.81), bv=0.008, gl=0.6, sh=0.35)
    for x in (0.38, 0.50, 0.62):                         # mosaic trees on gold
        D(cv, rect(x - 0.005, 0.38, x + 0.005, 0.47), '#5a3a1a')
        D(cv, union(ell(x, 0.37, 0.04, 0.045), ell(x - 0.025, 0.40, 0.025, 0.025), ell(x + 0.025, 0.40, 0.025, 0.025)), green)
    cv.over('#2a7a8a', band(0.485, 0.495) * rect(0.30, 0, 0.70, 1) * 0.8)   # the river band
    D(cv, union(rarch(0.40, 0.60, 0.07, 0.81), rarch(0.60, 0.60, 0.07, 0.81), rarch(0.50, 0.57, 0.10, 0.81)), '#2a2018', depth=-1)
    # the square Minaret of the Bride
    mx = 0.86
    S(cv, rect(mx - 0.05, 0.24, mx + 0.05, 0.81), vgrad('#e8dcc4', '#a89878', 0.24, 0.81), bv=0.008, gl=0.2, sh=0.35)
    for y in (0.34, 0.50, 0.66):
        D(cv, union(rarch(mx - 0.02, y, 0.022, y + 0.07), rarch(mx + 0.02, y, 0.022, y + 0.07)), '#3a2a22', depth=-1)
        D(cv, rect(mx - 0.055, y - 0.035, mx + 0.055, y - 0.025), '#c8b898')
    S(cv, rect(mx - 0.035, 0.16, mx + 0.035, 0.24), '#e8dcc4', bv=0.006, sh=0.2)
    S(cv, poly([(mx - 0.045, 0.165), (mx, 0.11), (mx + 0.045, 0.165)]), '#5a6a5a', bv=0.004, gl=0.3, sh=0.1)
    # the Dome of the Treasury, raised on columns in the court
    tx = 0.14
    for k in (-0.04, -0.013, 0.013, 0.04):
        S(cv, rect(tx + k - 0.006, 0.76, tx + k + 0.006, 0.90), marble, bv=0.003, sh=0.2, ol=0.4)
    S(cv, rect(tx - 0.06, 0.66, tx + 0.06, 0.76), vgrad(gold, '#9a7a2a', 0.66, 0.76), bv=0.006, gl=0.5, sh=0.3)
    S(cv, ell(tx, 0.66, 0.055, 0.05) * band(-9, 0.662), '#8a8a8e', bv=0.012, gl=0.5, sh=0.2)
    if not ICON:
        x2 = -0.14                                       # the Minaret of Jesus, its spire
        S(cv, rect(x2 - 0.045, 0.30, x2 + 0.045, 0.81), vgrad('#e8dcc4', '#a89878', 0.3, 0.81), bv=0.008, sh=0.35)
        S(cv, rect(x2 - 0.03, 0.18, x2 + 0.03, 0.30), '#e8dcc4', bv=0.006, sh=0.3)
        S(cv, poly([(x2 - 0.03, 0.18), (x2, 0.04), (x2 + 0.03, 0.18)]), '#5a6a5a', bv=0.004, gl=0.4, sh=0.2)
        folk(cv, [0.08, 0.34, 0.62, 0.92], 0.96, 0.15, ['#f4f0e6', '#3a4a6a', '#e8dcc0', '#6a3a2a'], head='turban', pose='walk')


def _cross(cx, cy, a, b):
    return union(rect(cx - a, cy - b, cx + a, cy + b), rect(cx - b, cy - a, cx + b, cy + a))


@wonder('medieval', 'desert', flank=None, tod='day', people='none')
def hz_lalibela_churches(cv):
    rock = '#b86a52'
    cv.fill(rgrad(0.40, 0.30, 1.1, lighten(rock, 0.14), darken(rock, 0.18)))        # seen from above: the red tuff plateau
    rockfx(cv, band(-1, 2), rock, 0.35, 10)
    if not ICON:                                        # junipers on the plateau, the trench paths
        for x, y in ((-0.18, 0.18), (-0.08, 0.80), (1.10, 0.20), (1.20, 0.62), (1.04, 0.90)):
            S(cv, union(ell(x, y, 0.05, 0.04), ell(x + 0.03, y - 0.02, 0.035, 0.03)), '#4a6a3a', bv=0.015, gl=0.2, sh=0.5)
    trench = union(rect(0.86, 0.56, L1, 0.63), rect(L0, 0.30, 0.14, 0.37)) if not ICON else rect(0.86, 0.56, 1.05, 0.63)
    S(cv, trench, darken(rock, 0.42), bv=0.012, depth=-1.2, gl=0.0, sh=0, ol=0.6)
    # the pit: its far wall in shade, the floor, the church standing in it
    pit = rect(0.12, 0.10, 0.88, 0.90)
    S(cv, pit, darken(rock, 0.30), bv=0.02, depth=-1.4, gl=0.0, sh=0, ol=0.7)
    S(cv, rect(0.12, 0.10, 0.88, 0.22), vgrad(darken(rock, 0.5), darken(rock, 0.35), 0.10, 0.22), bv=0.004, gl=0.0, sh=0, ol=0.4)
    cv.over(darken(rock, 0.6), lines([((x, 0.10), (x, 0.22)) for x in np.arange(0.14, 0.88, 0.035)], mw(0.004, 0.002)) * 0.4)
    cx, cy, a, b = 0.50, 0.47, 0.29, 0.105
    walls = shift(_cross(cx, cy, a, b), 0, 0.06)
    cv.mul(blur(shift(_cross(cx, cy, a, b), 0.03, 0.09), 0.012) * pit, 0.5)
    S(cv, union(walls, _cross(cx, cy + 0.03, a, b)), darken(rock, 0.22), bv=0.006, gl=0.1, sh=0, ol=0.6)
    D(cv, union(*[rect(x - 0.008, cy + b + 0.015, x + 0.008, cy + b + 0.05) for x in (cx - 0.20, cx + 0.20)] +
                [rect(cx - 0.012, cy + a + 0.012, cx + 0.012, cy + a + 0.055)]), '#2a1410', depth=-1)
    roof = _cross(cx, cy, a, b)
    S(cv, roof, vgrad(lighten(rock, 0.22), lighten(rock, 0.05), cy - a, cy + a), bv=0.014, gl=0.2, sh=0, ol=0.7)
    for (aa, bb) in ((a - 0.045, b - 0.035), (a - 0.09, b - 0.065)):    # the nested crosses carved on the roof
        D(cv, sub(_cross(cx, cy, aa, bb), _cross(cx, cy, aa - mw(0.018, 0.012), bb - mw(0.018, 0.012))), lighten(rock, 0.32), bv=0.004)
    # pilgrims in white on the floor of the pit and in the trench
    cv.add('#ffd890', blur(ell(0.30, 0.25, 0.6, 0.5), 0.1) * 0.22)              # soft gold light
    pil = [(0.20, 0.86), (0.27, 0.875), (0.78, 0.86)] + ([(x, 0.62) for x in np.arange(1.0, XMAX, 0.05)] + [(x, 0.36) for x in np.arange(XMIN + 0.03, 0.12, 0.05)] if not ICON else [])
    for i, (x, y) in enumerate(pil):
        person(cv, x, y, mw(0.13, 0.09), d=1 if i % 2 else -1, pose='walk' if i % 2 else 'stand', coat='#f8f4ec', legs='#ece6da', head='hood', headc='#f8f4ec', skin=SKINS[4])
    if not ICON:                                         # priests' umbrellas, seen from above
        for x, y, c in ((0.18, 0.30, '#c8282a'), (0.82, 0.72, '#2a4aa8'), (1.08, 0.58, GOLD)):
            S(cv, regpoly(x, y, 0.035, 8), rgrad(x - 0.01, y - 0.01, 0.05, lighten(c, 0.3), c), bv=0.01, gl=0.5, sh=0.5)
            D(cv, ring(x, y, 0.035, 0.035, 0.004), GOLD)


@wonder('medieval', 'coast', flank=None, tod='day', water='#1aa8b0', ground='#c8b07a')
def hz_husuni_kubwa(cv):
    coral = '#b8b4a8'
    cliffm = poly([(L0, 0.56), (0.62, 0.57), (0.70, 0.66), (0.66, 0.80), (0.72, 0.96), (L0, 0.98)])
    S(cv, cliffm, vgrad('#9a8a70', '#5a5040', 0.56, 0.96), bv=0.016, gl=0.1, sh=0.3)
    rockfx(cv, cliffm, '#8a7a60', 0.35, 16)
    cv.add('#ffffff', blur(line(bez((0.70, 0.98), (0.66, 0.86), (0.72, 0.66), 10), 0.01), 0.01) * 0.6)     # surf at the cliff foot
    S(cv, poly([(L0, 0.54), (0.62, 0.54), (0.70, 0.64), (L0, 0.64)]), vgrad('#e0cc9a', '#c8b07a', 0.54, 0.64), bv=0.006, sh=0.2, ol=0.4)  # the terrace
    # the palace walls with arches, a domed pavilion
    arcade(cv, 0.06, 0.66, 0.36, 0.54, 6, coral, hole='#4a4438', spring=0.55)
    S(cv, rect(0.04, 0.34, 0.68, 0.37), lighten(coral, 0.1), bv=0.004, sh=0.2)
    house(cv, 0.52, 0.36, 0.16, 0.10, wall=coral, roof='dome', roofc=lighten(coral, 0.08), rh=0.07, windows='arched', door=False)
    house(cv, 0.20, 0.36, 0.10, 0.05, wall=coral, roof='flat', windows='arched', door=False)
    # the octagonal stepped pool in the court
    oc = np.clip(ndi_scale_y(regpoly(0.34, 0.59, 0.12, 8, math.pi / 8), 0.59, 0.36), 0, 1)
    S(cv, oc, '#c8c0aa', bv=0.006, gl=0.1, sh=0, ol=0.5)
    cv.over(vgrad('#6ad8d8', '#1a8a9a', 0.56, 0.62), np.clip(ndi_scale_y(regpoly(0.34, 0.59, 0.095, 8, math.pi / 8), 0.59, 0.36), 0, 1))
    dhow(cv, 0.80, 0.88, 0.20, d=-1, sail='#f6f0e0')
    if not ICON:
        for x in (1.06, 1.18):
            dhow(cv, x, 0.76 + 0.04 * (x > 1.1), 0.14 if x < 1.1 else 0.10, d=1, sail='#e8dcc4')
        house(cv, -0.12, 0.58, 0.14, 0.14, wall='#d8d0c0', roof='dome', roofc='#c8c0b0', rh=0.09, windows='arched')   # the town's domed mosque
        for i, x in enumerate((0.88, 0.92, 0.96)):
            person(cv, x - 0.03, 0.80 + 0.04 * i, 0.12, d=-1, pose='carry', coat=('#e8dcc0', '#8a3a2a', '#2a4a7a')[i], head='turban')


def ndi_scale_y(m, cy, k):
    """Squash a mask vertically about y = cy by factor k (a disc becomes a ground-plane ellipse)."""
    from scipy import ndimage as _nd
    py = cy * (m.shape[0] - 1)
    return _nd.affine_transform(m, [1.0 / k, 1.0], offset=[py - py / k, 0.0], order=1)


@wonder('medieval', 'country', flank=None, tod='day', clouds=0.9, ground='#3a6a2a', people='none')
def hz_walls_of_benin(cv):
    red, dark = '#c0603a', '#7a3220'
    # the far forest
    for i, x in enumerate(np.arange(L0, L1, 0.07)):
        broadleaf(cv, x, 0.62 + 0.02 * (i % 2), 0.20 + 0.04 * (i % 3), leaf=('#2f5a2a', '#3a6a2e', '#2a4a24')[i % 3])
    # standing in the moat: the bank on the left, the outer lip on the right, the ditch floor between
    fl = bez((0.14, 1.04), (0.42, 0.72), (0.60, 0.52), 14)
    fr = bez((0.86, 1.04), (0.68, 0.72), (0.645, 0.52), 14)
    tl = bez((L0, 0.08), (0.30, 0.30), (0.585, 0.48), 14)
    tr = bez((L1, 0.60), (0.82, 0.54), (0.66, 0.49), 14)
    lw = poly([(L0, 1.04)] + tl + fl[::-1])
    rw = poly(fr + tr[::-1] + [(L1, 1.04)])
    S(cv, poly(fl + fr[::-1]), vgrad('#8a4a2a', '#6a3a22', 0.5, 1.0), bv=0.0, gl=0.0, sh=0, ol=0.3)
    S(cv, lw, vgrad(darken(red, 0.25), dark, 0.1, 1.0), bv=0.01, gl=0.1, sh=0.2)
    S(cv, rw, vgrad(lighten(red, 0.08), red, 0.5, 1.0), bv=0.01, gl=0.15, sh=0.2)
    rockfx(cv, union(lw, rw), red, 0.3, 20)
    cv.over(darken(dark, 0.3), lines([(p, (p[0] + 0.02, p[1] + (1.0 - p[1]) * 0.55)) for p in tl[1:-2:2]], mw(0.006, 0.0025)) * lw * 0.5)
    cv.over(darken(red, 0.3), lines([(p, (p[0] - 0.01, p[1] + 0.12)) for p in tr[1:-2:2]], mw(0.005, 0.002)) * rw * 0.4)
    grass(cv, 0.94, 1.0, '#5a7a2a', n=14, h=0.05, x0=0.26, x1=0.74)
    # forest along both lips
    for i, (x, y) in enumerate(tl[:-3]):
        broadleaf(cv, x - 0.02, y + 0.01, 0.18 * (1.2 - 0.8 * i / len(tl)), leaf=('#2f6a2c', '#3a7a30')[i % 2])
    for i, (x, y) in enumerate(tr[:-3]):
        broadleaf(cv, x + 0.01, y + 0.02, 0.14 * (1.2 - 0.7 * i / len(tr)), leaf=('#2f6a2c', '#3a7a30')[i % 2])
    if not ICON:                                     # warriors on the bank, the gate and the city's roofs beyond
        for i, (x, y) in enumerate(((0.06, 0.32), (0.16, 0.355), (0.26, 0.385))):
            person(cv, x, y, 0.13, d=1, pose='hold', coat='#e8dcc0', legs='#6a4a3a', head='hair', weapon_='spear', skin=SKINS[4])
            S(cv, ell(x + 0.035, y - 0.06, 0.022, 0.035), '#7a5a2a', bv=0.008, gl=0.3, sh=0.2)
        house(cv, 1.02, 0.56, 0.12, 0.08, wall='#b0603a', roof='gable', roofc='#8a7a4a', rh=0.06, windows='none')
        for x in np.arange(1.10, XMAX, 0.07):
            house(cv, x, 0.53 - 0.01 * ((x * 10) % 2), 0.065, 0.05, wall='#b8683a', roof='hip', roofc='#7a6a3a', rh=0.04, windows='none', door=False)


# ===================================================================================== Renaissance
@wonder('renaissance', 'town', flank=None, tod='dusk')
def hz_selimiye_mosque(cv):
    stone, lead = '#e8dcc6', '#7c848e'
    S(cv, ell(0.5, 1.02, 0.80 if ICON else 1.0, 0.16), vgrad('#8a8a5a', '#5a5a3a', 0.86, 1.0), bv=0.02, gl=0.1, sh=0.2)   # the hill
    if not ICON:                                     # the town below, lamps lit
        for i, x in enumerate(np.arange(XMIN + 0.03, XMAX, 0.085)):
            if 0.1 < x < 0.9:
                continue
            house(cv, x, 0.94 + 0.02 * (i % 2), 0.075, 0.07, wall=('#e8dcc0', '#d8c0a0', '#c8b090')[i % 3], roof='hip', roofc='#a8503a', rh=0.04, windows='rows', lit=True, door=False)
        for x in np.arange(-0.20, 0.0, 0.05):
            lead_dome(cv, x, 0.86, 0.022, 0.02, drum=0.04, drumc=stone, windows=False, finial=None)
        for x in np.arange(1.03, 1.22, 0.05):
            lead_dome(cv, x, 0.86, 0.022, 0.02, drum=0.04, drumc=stone, windows=False, finial=None)
    # the back pair of minarets
    for x in (0.29, 0.71):
        ott_minaret(cv, x, 0.84, 0.54, w=0.022)
    # the prayer hall, its buttress turrets and the one great dome
    S(cv, rect(0.25, 0.70, 0.75, 0.90), vgrad(lighten(stone, 0.05), darken(stone, 0.15), 0.70, 0.90), bv=0.008, gl=0.2, sh=0.35)
    D(cv, union(*[rarch(0.29 + 0.06 * i, 0.76, 0.025, 0.80) for i in range(8)] + [rarch(0.29 + 0.06 * i, 0.84, 0.03, 0.89) for i in range(8)]), '#3a3a4a', depth=-1)
    S(cv, rect(0.30, 0.64, 0.70, 0.705), stone, bv=0.006, gl=0.2, sh=0.3)
    for x in (0.31, 0.39, 0.61, 0.69):
        S(cv, rect(x - 0.016, 0.57, x + 0.016, 0.65), stone, bv=0.004, sh=0.2)
        lead_dome(cv, x, 0.575, 0.018, 0.022, finial=GOLD)
    lead_dome(cv, 0.50, 0.645, 0.17, 0.15, col=lead, drum=0.04, drumc=stone)
    # the front pair: the tallest minarets of the Ottoman world
    for x in (0.25, 0.75):
        ott_minaret(cv, x, 0.90, 0.60, w=0.026)


def _persp(x_near, x_far, t):
    return x_near + (x_far - x_near) * t


@wonder('renaissance', 'town', flank=None, tod='day', people='none')
def hz_naqsh_e_jahan(cv):
    sand, tq, cob = '#dcc08a', '#2aa8b8', '#2a4aa8'
    vx, vy = 0.5, 0.52
    cv.over(vgrad('#c8b080', '#e4d0a0', vy, 1.0), poly([(L0, 1.02), (L0, 0.60), (0.36, vy + 0.06), (0.64, vy + 0.06), (L1, 0.60), (L1, 1.02)]))
    # the long pool down the middle of the square
    pool = poly([(0.485, 0.60), (0.515, 0.60), (0.62, 1.02), (0.38, 1.02)])
    S(cv, pool, vgrad('#8ad8e0', '#2a8a9a', 0.6, 1.0), bv=0.004, gl=0.6, sh=0, ol=0.5)
    for (xn, xf) in ((L0 if not ICON else -0.02, 0.37), (L1 if not ICON else 1.02, 0.63)):
        tn, bn, tf, bf = 0.26, 0.92, 0.47, 0.585
        wall = poly([(xn, tn), (xf, tf), (xf, bf), (xn, bn)])
        S(cv, wall, hgrad(sand, darken(sand, 0.18), min(xn, xf), max(xn, xf)) if xn < xf else hgrad(darken(sand, 0.08), lighten(sand, 0.06), xf, xn), bv=0.006, gl=0.1, sh=0.2)
        # two storeys of arched shops, smaller with distance
        ts = [1 - 1 / (1 + 0.55 * i) for i in range(0, 30)]
        ts = [t / ts[-1] for t in ts]
        for i in range(len(ts) - 1):
            t0, t1 = ts[i], ts[i + 1]
            if t1 - t0 < 0.004:
                break
            for (fa, fb) in ((0.12, 0.46), (0.56, 0.96)):          # upper and lower storey, fractions of the wall height
                xa, xb = _persp(xn, xf, t0 + (t1 - t0) * 0.18), _persp(xn, xf, t1 - (t1 - t0) * 0.18)
                ya0 = _persp(tn, tf, t0) + (_persp(bn, bf, t0) - _persp(tn, tf, t0)) * fa
                ya1 = _persp(tn, tf, t0) + (_persp(bn, bf, t0) - _persp(tn, tf, t0)) * fb
                yb0 = _persp(tn, tf, t1) + (_persp(bn, bf, t1) - _persp(tn, tf, t1)) * fa
                yb1 = _persp(tn, tf, t1) + (_persp(bn, bf, t1) - _persp(tn, tf, t1)) * fb
                mx_, my_ = (xa + xb) / 2, (ya0 + yb0) / 2 - abs(xb - xa) * 0.4
                D(cv, poly([(xa, ya1), (xa, ya0 + (ya1 - ya0) * 0.25), (mx_, my_), (xb, yb0 + (yb1 - yb0) * 0.25), (xb, yb1)]), '#4a3020' if fb > 0.9 else cob, depth=-1)
        cv.over(tq, poly([(xn, tn), (xf, tf), (xf, tf + 0.006), (xn, tn + 0.02)]) * 0.9)
    # the Shah Mosque at the far end: turquoise dome, two minarets, the great portal
    lead_dome(cv, 0.53, 0.47, 0.13, 0.13, col=tq, drum=0.05, drumc=tq, windows=True, finial=GOLD)
    cv.over(cob, lines([[(0.53 + 0.13 * math.cos(math.radians(a)) * t, 0.42 - 0.13 * math.sin(math.radians(a)) * t) for t in (0.2, 1.0)] for a in range(20, 170, 25)], mw(0.006, 0.0025)) * ell(0.53, 0.42, 0.13, 0.13) * band(-9, 0.42) * 0.35)
    for x in (0.40, 0.60):
        ott_minaret(cv, x, 0.585, 0.33, w=0.026, col='#d8c088', cap=tq, balconies=1)
        D(cv, rect(x - 0.013, 0.30, x + 0.013, 0.34), tq)
    S(cv, rect(0.43, 0.40, 0.57, 0.59), tq, bv=0.008, gl=0.4, sh=0.3)
    D(cv, parch(0.50, 0.46, 0.09, 0.59, rise=0.05), cob, depth=-1)
    D(cv, rect(0.43, 0.40, 0.57, 0.415), '#f2e8c8')
    if not ICON:                                      # polo riders and merchants on the square
        mounted(cv, 0.18, 0.86, 0.22, mount='horse', d=1, coat='#a8281e', head='turban', weapon_='staff')
        mounted(cv, 0.80, 0.90, 0.24, mount='horse', d=-1, mcol='#e8dcc8', coat='#2a4a8a', head='turban', weapon_='staff')
        folk(cv, [-0.05, 0.02, 0.98, 1.06], 0.96, 0.16, ['#3a6a4a', '#8a3a2a', '#e8dcc0', '#3a4a8a'], head='turban', pose='walk')


@wonder('renaissance', 'country', flank=['trees'], tod='day', ground='#5a8a3a')
def hz_fasil_ghebbi(cv):
    stone, dark = '#8a6a4a', '#5a4430'
    if not ICON:
        K.mountains(cv, 0.66, '#7a8aa0', n=4, height=0.16, snow=False)
        cv.over('#6a9ac0', band(0.66, 0.70) * rect(1.02, 0, XMAX, 1) * 0.9)       # Lake Tana far away
    # the castle of Fasilides: a tall square keep, the main block, round domed corner towers
    S(cv, rect(0.52, 0.18, 0.68, 0.46), vgrad(lighten(stone, 0.1), dark, 0.18, 0.46), bv=0.008, gl=0.15, sh=0.3)
    for i in range(4):
        S(cv, rect(0.52 + i * 0.045, 0.15, 0.545 + i * 0.045, 0.19), stone, bv=0.004, sh=0.15)
    D(cv, union(rarch(0.57, 0.27, 0.025, 0.31), rarch(0.63, 0.27, 0.025, 0.31)), '#2a1e16', depth=-1)
    blk = rect(0.24, 0.40, 0.76, 0.80)
    S(cv, blk, vgrad(lighten(stone, 0.12), dark, 0.40, 0.80), bv=0.008, gl=0.15, sh=0.35)
    rockfx(cv, blk, stone, 0.3, 22)
    for i in range(6):
        S(cv, rect(0.25 + i * 0.088, 0.37, 0.29 + i * 0.088, 0.41), stone, bv=0.004, sh=0.15)
    D(cv, union(*[rarch(0.33 + 0.085 * i, 0.50, 0.035, 0.57) for i in range(5)] + [rarch(0.33 + 0.085 * i, 0.65, 0.04, 0.73) for i in range(5)]), '#2a1e16', depth=-1)
    S(cv, rect(0.42, 0.575, 0.58, 0.595), '#6a4a30', bv=0.004, sh=0.2)        # a timber balcony
    for x in (0.22, 0.78):
        S(cv, rect(x - 0.065, 0.36, x + 0.065, 0.82), hgrad(lighten(stone, 0.14), dark, x - 0.065, x + 0.065), bv=0.03, gl=0.2, sh=0.35)
        S(cv, ell(x, 0.36, 0.068, 0.07) * band(-9, 0.362), rgrad(x - 0.02, 0.31, 0.09, lighten(stone, 0.2), dark), bv=0.02, gl=0.3, sh=0.2)
        D(cv, union(rarch(x, 0.50, 0.025, 0.55), rarch(x, 0.66, 0.025, 0.71)), '#2a1e16', depth=-1)
    # the battlemented enclosure wall in front
    S(cv, rect(L0, 0.78, L1, 0.92), vgrad('#9a7a58', '#6a5038', 0.78, 0.92), bv=0.008, gl=0.1, sh=0.35)
    S(cv, union(*[rect(x, 0.755, x + 0.035, 0.785) for x in np.arange(L0, L1, 0.06)]), '#9a7a58', bv=0.004, sh=0.2)
    D(cv, rarch(0.5, 0.84, 0.07, 0.92), '#2a1e16', depth=-1)
    if not ICON:
        for x in (-0.14, 1.14):
            S(cv, rect(x - 0.05, 0.50, x + 0.05, 0.80), vgrad(stone, dark, 0.5, 0.8), bv=0.02, sh=0.3)
            S(cv, ell(x, 0.50, 0.052, 0.05) * band(-9, 0.502), stone, bv=0.015, gl=0.3, sh=0.2)
        for i, x in enumerate((0.04, 0.12, 0.88, 0.96)):
            person(cv, x, 0.99, 0.14, d=1 if x < 0.5 else -1, pose='walk', coat='#f4f0e6', legs='#e8e2d4', head='hair')
            S(cv, ell(x + 0.01, 0.84, 0.045, 0.02) * band(-9, 0.842), ('#c8282a', GOLD, '#2a4a8a', '#c8282a')[i], bv=0.006, gl=0.4, sh=0.2)


# ===================================================================================== Industrial
@wonder('industrial', 'town', flank=None, tod='noon', people='crowd')
def hz_muhammad_ali_mosque(cv):
    alab, silver, fort = '#f0ece4', '#9aa4ae', '#c8a878'
    cv.add('#f8d890', band(0.0, 0.8) * 0.18)                 # the warm haze
    # the Citadel's walls and towers on the hill
    S(cv, rect(L0, 0.76, L1, 0.94), vgrad(lighten(fort, 0.08), darken(fort, 0.25), 0.76, 0.94), bv=0.008, gl=0.1, sh=0.35)
    rockfx(cv, rect(L0, 0.76, L1, 0.94), fort, 0.25, 26)
    S(cv, union(*[rect(x, 0.735, x + 0.03, 0.765) for x in np.arange(L0, L1, 0.055)]), fort, bv=0.004, sh=0.2)
    for x in ((0.06, 0.94) if ICON else (-0.12, 0.06, 0.94, 1.14)):
        S(cv, union(rect(x - 0.05, 0.70, x + 0.05, 0.94), ell(x, 0.70, 0.05, 0.015)), hgrad(lighten(fort, 0.1), darken(fort, 0.25), x - 0.05, x + 0.05), bv=0.02, sh=0.3)
    # the mosque: alabaster hall, half-domes cascading down from the great dome; two needle minarets at the west end
    S(cv, rect(0.12, 0.58, 0.62, 0.76), vgrad(lighten(alab, 0.02), darken(alab, 0.14), 0.58, 0.76), bv=0.008, gl=0.2, sh=0.35)
    D(cv, union(*[rarch(0.17 + 0.075 * i, 0.64, 0.03, 0.72) for i in range(7)]), '#5a5a68', depth=-1)
    S(cv, rect(0.62, 0.64, 0.92, 0.76), darken(alab, 0.04), bv=0.006, gl=0.2, sh=0.3)          # the courtyard arcade
    D(cv, union(*[rarch(0.65 + 0.05 * i, 0.69, 0.025, 0.755) for i in range(6)]), '#5a5a68', depth=-1)
    for x in (0.65, 0.72, 0.79, 0.86):
        lead_dome(cv, x, 0.64, 0.024, 0.022, col=silver, finial=None)
    for x in (0.16, 0.58):
        lead_dome(cv, x, 0.58, 0.035, 0.035, col=silver, finial=GOLD)
    for x in (0.24, 0.50):
        lead_dome(cv, x, 0.55, 0.07, 0.065, col=silver, drum=0.03, drumc=alab, finial=None)
    lead_dome(cv, 0.37, 0.48, 0.115, 0.13, col=silver, drum=0.05, drumc=alab)
    for x, b in ((0.70, 0.64), (0.86, 0.66)):
        ott_minaret(cv, x, b, 0.52, w=0.022, col=alab, cap=silver, balconies=2)
    if not ICON:                                     # the city's minarets in the haze below
        for x in np.arange(XMIN + 0.04, XMAX, 0.06):
            if -0.02 < x < 1.02:
                continue
            h = 0.06 + 0.06 * ((x * 37) % 1)
            cv.over('#c8b088', rect(x - 0.025, 0.72 - h, x + 0.025, 0.74))
            if (x * 17) % 1 < 0.4:
                cv.over('#b8a07a', union(rect(x - 0.006, 0.52, x + 0.006, 0.72 - h), poly([(x - 0.008, 0.52), (x, 0.47), (x + 0.008, 0.52)])))
        cv.add('#f8d890', band(0.4, 0.76) * rect(XMIN, 0, -0.02, 1) * 0.25)
        cv.add('#f8d890', band(0.4, 0.76) * rect(1.02, 0, XMAX, 1) * 0.25)
        S(cv, rect(0.775, 0.58, 0.805, 0.64), '#e8dcc0', bv=0.004, sh=0.2)            # the clock tower in the court
        S(cv, poly([(0.77, 0.58), (0.79, 0.54), (0.81, 0.58)]), '#5a7a8a', bv=0.003, sh=0.1)


@wonder('industrial', 'desert', flank=None, tod='day', people='none', ground='#d8b070')
def hz_hejaz_railway(cv):
    if not ICON:
        K.mountains(cv, 0.68, '#6a5a50', n=4, height=0.14, snow=False)
    else:
        K.hills(cv, 0.66, '#8a7058', 0.03)
    for i, x in enumerate(np.arange(L0, L1, 0.13)):        # the black basalt boulders of the Hejaz
        r = 0.02 + 0.02 * ((i * 7) % 3)
        S(cv, poly([(x - r * 1.5, 0.95), (x - r * 0.6, 0.95 - r * 1.3), (x + r * 0.7, 0.95 - r), (x + r * 1.4, 0.95)]), '#2a2628', bv=0.01, gl=0.3, sh=0.3)
    # the basalt station with its arched windows
    sx = 0.16
    S(cv, rect(sx - 0.12, 0.56, sx + 0.12, 0.72), vgrad('#4a4448', '#2a2628', 0.56, 0.72), bv=0.008, gl=0.2, sh=0.35)
    D(cv, union(*[rarch(sx - 0.08 + 0.055 * i, 0.61, 0.026, 0.68) for i in range(4)]), '#e8d8b0', depth=-1)
    S(cv, rect(sx - 0.13, 0.545, sx + 0.13, 0.565), '#d8c8a8', bv=0.004, sh=0.2)
    # the single track
    S(cv, rect(L0, 0.865, L1, 0.88), '#6a5a4a', bv=0.003, sh=0.2, ol=0.3)
    cv.over('#4a3a2a', lines([((x, 0.86), (x - 0.01, 0.885)) for x in np.arange(L0, L1, 0.03)], mw(0.008, 0.003)) * 0.8)
    thin(cv, line([(L0, 0.862), (L1, 0.862)], mw(0.008, 0.003)), '#9aa0a8', sh=0)
    if not ICON:                                          # the carriages crowded with pilgrims in white; camels resting
        for k in range(2):
            x0 = 1.0 + k * 0.24
            S(cv, rect(x0, 0.68, x0 + 0.22, 0.83), '#3a4a3a', bv=0.008, gl=0.3, sh=0.3)
            D(cv, union(*[rect(x0 + 0.02 + 0.05 * j, 0.71, x0 + 0.05 + 0.05 * j, 0.76) for j in range(4)]), '#f0e8d8')
            for j in range(5):
                person(cv, x0 + 0.02 + 0.045 * j, 0.68, 0.08, d=-1, coat='#f6f2ea', legs='#f6f2ea', head='keffiyeh')
            for xw in (x0 + 0.04, x0 + 0.18):
                wheel(cv, xw, 0.845, 0.018, col='#2a2a2e', spokes=6)
        for x, d in ((-0.17, 1), (-0.05, -1)):              # camels resting
            camel(cv, x, 0.93, 0.14, d=d, col='#c89658', legs='stand')
    locomotive(cv, 0.62, 0.86, 0.74, d=-1)


@wonder('industrial', 'desert', flank=None, tod='day', people='none', ground='#c8a070')
def hz_aswan_low_dam(cv):
    pink, water = '#c8907a', '#8a6a44'
    cv.over(vgrad('#6a8aa0', '#7a8a8a', 0.44, 0.54), band(0.44, 0.55))          # the reservoir behind
    K.hills(cv, 0.44, '#b8987a', 0.02)
    cv.over(vgrad('#6a8aa0', '#7a8a8a', 0.47, 0.55), band(0.47, 0.55))
    if not ICON:                                          # Philae's temple half in the water upstream
        S(cv, rect(-0.16, 0.42, -0.04, 0.50), '#d8c09a', bv=0.006, sh=0.2)
        S(cv, poly([(-0.19, 0.50), (-0.18, 0.38), (-0.13, 0.38), (-0.12, 0.50)]), '#d8c09a', bv=0.006, sh=0.2)
        cv.over('#6a8aa0', band(0.48, 0.52) * rect(-0.22, 0, 0.0, 1) * 0.8)
    # the long low granite dam, a row of arched sluices, receding a little to the right
    top = lambda x: 0.47 + 0.03 * (x - L0) / (L1 - L0)
    bot = lambda x: 0.74 - 0.08 * (x - L0) / (L1 - L0)
    dam = poly([(L0, top(L0)), (L1, top(L1)), (L1, bot(L1)), (L0, bot(L0))])
    S(cv, dam, vgrad(lighten(pink, 0.1), darken(pink, 0.15), 0.47, 0.74), bv=0.008, gl=0.15, sh=0.3)
    rockfx(cv, dam, pink, 0.25, 30)
    cv.over(darken(pink, 0.3), lines([((L0, top(L0) + (bot(L0) - top(L0)) * f), (L1, top(L1) + (bot(L1) - top(L1)) * f)) for f in (0.12, 0.28)], mw(0.005, 0.002)) * 0.5)
    S(cv, poly([(L0, top(L0) - 0.02), (L1, top(L1) - 0.012), (L1, top(L1) + 0.004), (L0, top(L0) + 0.004)]), lighten(pink, 0.08), bv=0.004, sh=0.2)
    xs = np.arange(L0 + 0.03, L1, 0.06)
    for x in xs:
        t, b = top(x), bot(x)
        w = 0.03 * (b - t) / 0.27
        D(cv, rarch(x, t + (b - t) * 0.55, w, b), '#2a2018', depth=-1)
        jet = poly([(x - w / 2, b - 0.01), (x + w / 2, b - 0.01), (x + w * 0.9, b + 0.08), (x - w * 0.9, b + 0.08)])
        cv.over(vgrad('#e8dcc8', '#a8885a', b, b + 0.08), jet * 0.9)
    # the brown flood below, rocky islands, a felucca
    cv.over(vgrad('#a8885a', '#5a4024', 0.66, 1.0), poly([(L0, bot(L0) + 0.06), (L1, bot(L1) + 0.06), (L1, 1.02), (L0, 1.02)]))
    cv.add('#fff4e0', blur(poly([(L0, bot(L0) + 0.05), (L1, bot(L1) + 0.05), (L1, bot(L1) + 0.10), (L0, bot(L0) + 0.10)]), 0.015) * 0.55)
    for x, s in ((0.12, 0.08), (0.86, 0.06)) + (((-0.12, 0.07), (1.16, 0.08)) if not ICON else ()):
        S(cv, ell(x, 0.92, s * 1.5, s * 0.5) * band(-9, 0.93), '#5a4a44', bv=0.01, gl=0.2, sh=0.3)
        K.tree(cv, x + 0.01, 0.89, 0.16, kind='palm', leaf='#4a8a3a')
    dhow(cv, 0.50, 0.93, 0.22, d=1, hull='#4a3a2a', sail='#f6f2ea')


# ===================================================================================== Atomic
@wonder('atomic', 'desert', flank=None, tod='noon', people='pilgrims', ground='#e0c088')
def hz_great_mosque_of_touba(cv):
    cream, green = '#f0e4cc', '#2a8a4a'
    if not ICON:
        for i, x in enumerate(np.arange(XMIN + 0.02, XMAX, 0.09)):     # the flat sandy town
            if -0.02 < x < 1.02:
                continue
            house(cv, x, 0.82, 0.08, 0.07, wall=('#e8d8b8', '#d8c098', '#f0e0c8')[i % 3], roof='flat', windows='rows', door=i % 2 == 0)
    # the hall with its green domes, two lesser minarets
    S(cv, rect(0.08, 0.60, 0.92, 0.84), vgrad(lighten(cream, 0.02), darken(cream, 0.15), 0.60, 0.84), bv=0.008, gl=0.2, sh=0.35)
    D(cv, union(*[parch(0.13 + 0.074 * i, 0.70, 0.03, 0.80, rise=0.025) for i in range(12)]), '#6a4a3a', depth=-1)
    D(cv, rect(0.08, 0.60, 0.92, 0.62), green)
    for x, r in ((0.26, 0.09), (0.74, 0.09), (0.12, 0.05), (0.88, 0.05)):
        lead_dome(cv, x, 0.60, r, r * 0.95, col=green, drum=0.03, drumc=cream, windows=False, finial=GOLD)
    for x in (0.38, 0.62):
        _touba_minaret(cv, x, 0.60, 0.30, 0.04)
    # Lamp Fall: the great central minaret
    _touba_minaret(cv, 0.50, 0.84, 0.76, 0.075)
    if True:                                                # pilgrims in bright robes
        cols = ['#e8302a', '#f0c020', '#2a6ac8', '#30a050', '#f4f0e6', '#c83a8a']
        for i, x in enumerate(np.arange(0.12 if ICON else XMIN + 0.04, 0.90 if ICON else XMAX, 0.07 if ICON else 0.045)):
            if ICON and 0.44 < x < 0.56:
                continue
            person(cv, x, 0.94 + 0.02 * (i % 2), 0.12 if ICON else 0.10, d=1 if i % 2 else -1, coat=cols[i % len(cols)], legs=cols[(i + 2) % len(cols)],
                   head='hair' if i % 3 else 'turban', skin=SKINS[4 - (i % 2)])


def _touba_minaret(cv, x, base, h, w, cream='#f0e4cc', green='#2a8a4a'):
    """Touba's tiered minaret: square shaft, balconies, a lantern under a small green dome."""
    top = base - h
    S(cv, rect(x - w / 2, top + h * 0.18, x + w / 2, base), hgrad(lighten(cream, 0.08), darken(cream, 0.22), x - w / 2, x + w / 2), bv=w * 0.2, gl=0.2, sh=0.3)
    for f in (0.38, 0.62):
        y = top + h * f
        S(cv, rect(x - w * 0.72, y - 0.012, x + w * 0.72, y + 0.006), cream, bv=0.004, sh=0.15)
        D(cv, rect(x - w * 0.72, y - 0.006, x + w * 0.72, y), green)
        D(cv, rarch(x, y + h * 0.06, w * 0.28, y + h * 0.13), '#6a4a3a', depth=-1)
    S(cv, rect(x - w * 0.36, top + h * 0.07, x + w * 0.36, top + h * 0.19), cream, bv=0.004, sh=0.15)
    D(cv, rect(x - w * 0.15, top + h * 0.09, x + w * 0.15, top + h * 0.17), '#6a4a3a', depth=-1)
    S(cv, ell(x, top + h * 0.075, w * 0.42, h * 0.06) * band(-9, top + h * 0.077), green, bv=0.006, gl=0.6, sh=0.1)
    thin(cv, line([(x, top + h * 0.02), (x, top - h * 0.03)], mw(0.008, 0.003)), GOLD, sh=0)


@wonder('atomic', 'country', flank=None, tod='day', people='workers', ground='#3a7a30')
def hz_akosombo_dam(cv):
    rock = '#8a8c8e'
    # the lake behind, filling the valley to the horizon, far green hills
    K.hills(cv, 0.29, '#6a9a7a', 0.015)
    cv.over(vgrad('#8ac8e8', '#2a6a9a', 0.30, 0.50), band(0.305, 0.52))
    cv.add('#ffffff', lines([((x, y), (x + 0.08, y)) for y in (0.36, 0.41, 0.45) for x in np.arange(L0 + (y * 7) % 0.1, L1, 0.17)], mw(0.006, 0.0025)) * 0.35)
    for s in (1, -1):                                          # the forested gorge sides
        hm = poly([(0.5 - s * (0.5 - L0), 0.36), (0.5 - s * 0.44, 0.38), (0.5 - s * 0.30, 0.50), (0.5 - s * 0.22, 0.90), (0.5 - s * (0.5 - L0), 1.02)])
        S(cv, hm, vgrad('#4a8a3a', '#2a5a24', 0.36, 1.0), bv=0.02, gl=0.1, sh=0.2)
        rockfx(cv, hm, '#3a7a30', 0.4, 26)
    # the rock-fill dam closing the gorge, the road on its crest
    dam = poly([(0.19, 0.50), (0.81, 0.50), (0.90, 0.80), (0.10, 0.80)])
    S(cv, dam, vgrad(lighten(rock, 0.1), darken(rock, 0.2), 0.50, 0.80), bv=0.01, gl=0.1, sh=0.3)
    n = noise(cv.rng, 40, 2)
    cv.over('#5a5c5e', dam * np.clip((n - 0.5) * 3, 0, 1) * 0.6)
    cv.over('#c8cacc', dam * np.clip((0.42 - n) * 3, 0, 1) * 0.5)
    S(cv, rect(0.18, 0.49, 0.82, 0.515), '#b8bab8', bv=0.004, sh=0.2)
    # the power station at its foot, water rushing out of the turbines
    S(cv, rect(0.30, 0.70, 0.70, 0.86), vgrad('#e8e4dc', '#a8a49c', 0.70, 0.86), bv=0.008, gl=0.2, sh=0.35)
    D(cv, union(*[rect(0.33 + 0.065 * i, 0.73, 0.37 + 0.065 * i, 0.80) for i in range(6)]), '#4a5a6a')
    cv.over(vgrad('#6ab0d8', '#2a6a9a', 0.86, 1.0), poly([(0.26, 0.86), (0.74, 0.86), (0.80, 1.02), (0.20, 1.02)]))
    cv.add('#ffffff', blur(ells([(0.36 + 0.07 * i, 0.88, 0.05, 0.02) for i in range(5)]), 0.01) * 0.8)
    # pylons marching away over the hills
    for x, b, h in ((0.90, 0.46, 0.20), (0.97, 0.38, 0.14)) + (((1.10, 0.36, 0.16), (1.22, 0.33, 0.12), (-0.10, 0.40, 0.14)) if not ICON else ()):
        pylon(cv, x, b, h)
    thin(cv, lines([bez((0.66, 0.70), (0.80, 0.40), (0.90, 0.30), 10), bez((0.90, 0.30), (0.94, 0.30), (0.97, 0.26), 6)], mw(0.004, 0.0015)), '#3a3a3a', sh=0, ol=0)


@wonder('atomic', 'sea', flank=None, tod='dusk', water='#2a5a8a')
def hz_bosphorus_bridge(cv):
    white = '#eceef2'
    # the European shore: wooded hill, waterside houses, the little Ortakoy mosque at the bridge's foot
    S(cv, poly([(L0, 0.56), (0.20, 0.58), (0.36, 0.66), (0.40, 0.70), (L0, 0.70)]), vgrad('#5a6a44', '#3a4a2a', 0.56, 0.70), bv=0.01, gl=0.1, sh=0.2)
    S(cv, poly([(L1, 0.57), (0.86, 0.60), (0.74, 0.66), (0.70, 0.68), (L1, 0.68)]), vgrad('#5a6a44', '#3a4a2a', 0.56, 0.70), bv=0.01, gl=0.1, sh=0.2)
    for x in np.arange(L0, 0.30, 0.05):
        house(cv, x, 0.70, 0.04, 0.03, wall='#e8d0b0', roof='hip', roofc='#a85a3a', rh=0.015, windows='none', door=False)
    ox = 0.16
    S(cv, rect(ox - 0.06, 0.72, ox + 0.06, 0.80), '#f2ece0', bv=0.006, gl=0.3, sh=0.3)
    lead_dome(cv, ox, 0.72, 0.05, 0.05, col='#8a929c', drum=0.015, drumc='#f2ece0', windows=False)
    for x in (ox - 0.075, ox + 0.075):
        ott_minaret(cv, x, 0.80, 0.20, w=0.014, col='#f2ece0', cap='#8a929c', balconies=1)
    # the bridge: two portal towers, the main cables, the zig-zag of inclined hangers
    deck, t1, t2, tt = 0.58, 0.34, 0.84, 0.28
    S(cv, rect(L0, deck, L1, deck + 0.025), white, bv=0.006, gl=0.4, sh=0.3)
    D(cv, rect(L0, deck + 0.017, L1, deck + 0.025), '#9aa0a8')
    cab_m = bez((t1, tt + 0.01), ((t1 + t2) / 2, deck + 0.05), (t2, tt + 0.01), 30)
    side_l = bez((t1, tt + 0.01), (t1 - 0.25, deck - 0.12), (L0, deck - 0.02), 14)
    side_r = bez((t2, tt + 0.01), (t2 + 0.2, deck - 0.12), (L1, deck - 0.02), 14)
    hang = []
    pts = [p for p in cab_m if p[1] < deck - 0.01]
    for i in range(len(pts) - 1):
        a = pts[i]
        hang.append([a, (pts[i + 1][0] if i % 2 else pts[max(0, i - 1)][0], deck)])
    thin(cv, lines(hang, mw(0.004, 0.0015)), '#d8dce2', sh=0, ol=0.2, ow=0.002)
    thin(cv, lines([cab_m, side_l, side_r], mw(0.009, 0.004)), white, sh=0.1, ol=0.35)
    for t in (t1, t2):
        S(cv, union(rect(t - 0.022, tt, t - 0.010, deck + 0.10), rect(t + 0.010, tt, t + 0.022, deck + 0.10), rect(t - 0.022, tt + 0.01, t + 0.022, tt + 0.03),
                    rect(t - 0.022, deck - 0.09, t + 0.022, deck - 0.075)), white, bv=0.004, gl=0.4, sh=0.3)
    # ferries
    for x, d in ((0.56, 1), (0.92, -1)) + (((-0.12, 1), (1.12, -1)) if not ICON else ()):
        ship(cv, x, 0.84 + 0.04 * (x > 0.8), 0.16, kind='steamer', d=d, hull='#f2efe8', trim='#2a4a8a', funnel='#2a4a8a')
    if not ICON:                                          # the old city's domes and minarets on the far shore
        for x in np.arange(XMIN + 0.04, -0.05, 0.08):
            lead_dome(cv, x, 0.56, 0.03, 0.03, col='#6a6a78', drum=0.02, drumc='#c8b8a8', windows=False, finial=None)
            ott_minaret(cv, x + 0.04, 0.56, 0.14, w=0.010, col='#c8b8a8', cap='#5a5a68', balconies=1, finial=None)


# ===================================================================================== Information
@wonder('information', 'coast', flank=None, tod='dusk', water='#1a4a7a', ground='#c8b898', people='pilgrims')
def hz_hassan_ii_mosque(cv):
    ivory, emer = '#efe6d2', '#1a8a5a'
    # the platform on the Atlantic and its sea wall, waves breaking
    S(cv, rect(L0 if not ICON else 0.0, 0.76, 0.96 if ICON else L1, 0.86), vgrad('#d8ccb4', '#8a8070', 0.76, 0.86), bv=0.008, gl=0.1, sh=0.3)
    cv.over(vgrad('#3a6a9a', '#0a2a4a', 0.86, 1.0), band(0.86, 1.02))
    cv.add('#ffffff', blur(union(*[ell(x, 0.865, 0.06, 0.018) for x in np.arange(L0, L1, 0.11)]), 0.012) * 0.85)
    # the prayer hall with its green-tiled roofs
    S(cv, rect(0.06, 0.58, 0.60, 0.76), vgrad(lighten(ivory, 0.03), darken(ivory, 0.16), 0.58, 0.76), bv=0.008, gl=0.2, sh=0.35)
    D(cv, union(*[parch(0.10 + 0.06 * i, 0.67, 0.03, 0.75, rise=0.03) for i in range(9)]), '#3a4a5a', depth=-1)
    for x0, x1, h in ((0.06, 0.30, 0.07), (0.30, 0.60, 0.09)):
        S(cv, poly([(x0 - 0.01, 0.585), (x0 + 0.04, 0.585 - h), (x1 - 0.04, 0.585 - h), (x1 + 0.01, 0.585)]), vgrad('#3aaa7a', '#0a5a3a', 0.585 - h, 0.585), bv=0.006, gl=0.4, sh=0.3)
    if not ICON:
        S(cv, rect(-0.22, 0.62, 0.06, 0.76), darken(ivory, 0.05), bv=0.008, sh=0.3)
        D(cv, union(*[parch(-0.19 + 0.05 * i, 0.69, 0.024, 0.75, rise=0.02) for i in range(5)]), '#3a4a5a', depth=-1)
        S(cv, poly([(-0.23, 0.625), (-0.19, 0.57), (0.03, 0.57), (0.07, 0.625)]), vgrad('#3aaa7a', '#0a5a3a', 0.57, 0.625), bv=0.006, gl=0.4, sh=0.3)
    # the square minaret, 210 m, with green and gold tile panels
    x, w = 0.74, 0.12
    if not ICON:                                         # the green laser towards Mecca
        cv.add('#4aff8a', blur(line([(x, 0.035), (XMAX + 0.1, -0.10)], 0.004), 0.004) * 0.9)
        cv.glow(line([(x, 0.035), (XMAX + 0.1, -0.10)], 0.002), '#4aff8a', 0.01, 0.5)
    S(cv, rect(x - w / 2, 0.14, x + w / 2, 0.80), hgrad(lighten(ivory, 0.08), darken(ivory, 0.22), x - w / 2, x + w / 2), bv=0.01, gl=0.2, sh=0.4)
    for (ya, yb) in ((0.20, 0.34), (0.40, 0.56), (0.62, 0.74)):
        pan = rect(x - w * 0.36, ya, x + w * 0.36, yb)
        D(cv, pan, emer)
        cv.over('#e8c860', lines([((x - w * 0.36, y), (x + w * 0.36, y + w * 0.72)) for y in np.arange(ya - w, yb, 0.03)] +
                                 [((x + w * 0.36, y), (x - w * 0.36, y + w * 0.72)) for y in np.arange(ya - w, yb, 0.03)], mw(0.005, 0.002)) * pan * 0.7)
    D(cv, rect(x - w / 2, 0.14, x + w / 2, 0.155), GOLD)
    S(cv, rect(x - w * 0.28, 0.07, x + w * 0.28, 0.14), ivory, bv=0.006, sh=0.2)
    D(cv, rect(x - w * 0.18, 0.085, x + w * 0.18, 0.13), emer)
    S(cv, ell(x, 0.07, w * 0.22, 0.03) * band(-9, 0.072), emer, bv=0.006, gl=0.6, sh=0.1)
    thin(cv, line([(x, 0.04), (x, 0.015)], mw(0.008, 0.003)), GOLD, sh=0)


@wonder('information', 'coast', flank=None, tod='noon', water='#2a7ab0', ground='#d8c8a0', people='crowd')
def hz_bibliotheca_alexandrina(cv):
    granite, glass = '#8a8a8e', '#8aa8c0'
    cx, cy, rx, ry, ang = 0.50, 0.50, 0.44, 0.17, -11
    # the granite drum, carved with signs of many scripts
    drum = union(rot(ell(cx, cy, rx, ry), ang, cx, cy) * band(cy - 0.05, 9), rect(cx - rx * 0.985, cy - 0.02, cx + rx * 0.985, 0.82), ell(cx, 0.82, rx * 0.985, ry * 0.55))
    if not ICON:
        drum = union(drum, rect(cx - rx * 0.99, cy, cx + rx * 0.99, 0.82))
    S(cv, drum, hgrad(lighten(granite, 0.15), darken(granite, 0.25), cx - rx, cx + rx), bv=0.012, gl=0.2, sh=0.4)
    rockfx(cv, drum, granite, 0.25, 36)
    marks = []
    rng = cv.rng
    for j, y in enumerate(np.arange(0.62, 0.86, 0.045)):
        for x in np.arange(cx - rx + 0.04 + 0.015 * (j % 2), cx + rx - 0.03, 0.045):
            k = int(rng.integers(5))
            if k == 0:
                marks.append([(x, y), (x + 0.02, y)])
            elif k == 1:
                marks.append([(x + 0.01, y - 0.012), (x + 0.01, y + 0.012)])
            elif k == 2:
                marks.append([(x, y + 0.01), (x + 0.01, y - 0.012), (x + 0.02, y + 0.01)])
            elif k == 3:
                marks.append([(x, y - 0.01), (x + 0.02, y + 0.01)])
            else:
                marks.append([(x, y - 0.012), (x + 0.012, y - 0.012), (x + 0.012, y + 0.012)])
    cv.mul(lines(marks, mw(0.008, 0.003)) * drum * band(0.58, 0.92), 0.45)
    # the tilted disc of the roof: glass and aluminium panels
    roof = rot(ell(cx, cy, rx, ry), ang, cx, cy)
    S(cv, roof, rgrad(cx - 0.12, cy - 0.06, rx * 1.2, lighten(glass, 0.3), darken(glass, 0.25)), bv=0.014, gl=0.7, sh=0.3)
    grid = lines([((cx - rx + i * 0.045, cy - ry - 0.1), (cx - rx + i * 0.045 + 0.10, cy + ry + 0.1)) for i in range(22)] +
                 [((cx - rx - 0.05, cy - ry + j * 0.035), (cx + rx + 0.05, cy - ry + j * 0.035 - 0.17)) for j in range(16)], mw(0.006, 0.0025))
    cv.over('#3a4a5a', rot(grid, 0, cx, cy) * roof * 0.45)
    cv.add('#ffffff', blur(rot(ell(cx - 0.12, cy - 0.04, 0.16, 0.04), ang, cx, cy), 0.02) * roof * 0.35)
    cv.over(vgrad('#6ab0d8', '#2a6a9a', 0.84, 1.0), band(0.88, 1.02) * 0.85)   # the pool that the roof dips into


@wonder('information', 'desert', flank=None, tod='day', people='none', ground='#c89a60')
def hz_noor_ouarzazate(cv):
    if not ICON:
        K.mountains(cv, 0.62, '#8a6a4a', n=5, height=0.18, snow=False)
    else:
        K.mountains(cv, 0.60, '#8a6a4a', n=3, height=0.12, snow=False)
    cv.over(vgrad('#d8a868', '#b07a40', 0.60, 1.0), band(0.60, 1.02))
    tx, tb = 0.60, 0.80
    mir = []
    for k in range(9):                                  # the rings of heliostats round the tower
        r = 0.07 + 0.065 * k
        n = int(10 + 9 * k)
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n
            x, y = tx + r * 1.3 * math.cos(a), tb + r * 0.30 * math.sin(a)
            if XMIN - 0.05 < x < XMAX + 0.05 and y < 1.04:
                mir.append((y, x, 0.4 + 0.6 * (y - 0.6) / 0.45))
    for y, x, s in sorted(mir):
        w, h = mw(0.026, 0.020) * s, mw(0.014, 0.010) * s
        m = poly([(x - w, y), (x + w * 0.6, y - h), (x + w, y), (x - w * 0.6, y + h * 0.3)])
        cv.over(vgrad('#eef4fa', '#7a9ab8', y - h, y + h), m)
    # the tower and its white-hot receiver
    S(cv, poly([(tx - 0.03, tb), (tx - 0.018, 0.20), (tx + 0.018, 0.20), (tx + 0.03, tb)]), hgrad('#e8e4dc', '#9a968e', tx - 0.03, tx + 0.03), bv=0.008, gl=0.2, sh=0.3)
    S(cv, rect(tx - 0.036, 0.11, tx + 0.036, 0.21), '#fffcf0', bv=0.006, gl=0.6, sh=0.2)
    cv.glow(rect(tx - 0.03, 0.11, tx + 0.03, 0.21), '#fff4c0', 0.14, 1.0)
    cv.add('#fff8e0', blur(ell(tx, 0.16, 0.09, 0.11), 0.05) * 0.9)
    for a in range(0, 360, 30):                              # the glare
        cv.add('#fff8e0', blur(line([(tx, 0.16), (tx + 0.16 * math.cos(math.radians(a)), 0.16 + 0.16 * math.sin(math.radians(a)))], 0.006), 0.01) * 0.5)
    S(cv, rect(tx - 0.012, 0.07, tx + 0.012, 0.11), '#c8c4bc', bv=0.004, sh=0.1)
    if not ICON:                                         # parabolic troughs and a mud-brick kasbah in front
        for j, y in enumerate((0.70, 0.74, 0.78)):
            cv.over(vgrad('#f0f4f8', '#6a8aa8', y - 0.012, y + 0.008), band(y - 0.012, y + 0.008) * rect(XMIN, 0, 0.0, 1))
        for x in (1.06, 1.18):
            S(cv, rect(x - 0.05, 0.70, x + 0.05, 0.86), '#b07850', bv=0.008, sh=0.3)
            S(cv, union(*[rect(x - 0.05 + 0.025 * i, 0.68, x - 0.035 + 0.025 * i, 0.705) for i in range(4)]), '#b07850', bv=0.004, sh=0.2)
            D(cv, union(rect(x - 0.02, 0.74, x - 0.005, 0.77), rect(x + 0.01, 0.74, x + 0.025, 0.77)), '#3a2a1a')
        for x in (1.10, 1.20):
            S(cv, union(rect(x - 0.03, 0.62, x + 0.03, 0.86), ell(x, 0.62, 0.03, 0.01)), '#a06a44', bv=0.008, sh=0.3)


@wonder('information', 'desert', flank=None, tod='noon', people='none', ground='#dcb878')
def hz_great_man_made_river(cv):
    con = '#b8b4aa'
    # green circles of irrigated fields far off
    for x, rx in ((0.12, 0.08), (0.30, 0.06), (0.86, 0.07)) + (((-0.12, 0.08), (1.10, 0.07), (1.22, 0.05)) if not ICON else ()):
        S(cv, ell(x, 0.715, rx, rx * 0.12), '#4aa83a', bv=0.003, gl=0.2, sh=0, ol=0.3)
    # the trench and the pipe sections receding to the horizon
    tr = poly([(0.40, 0.72), (0.46, 0.72), (0.62, 1.02), (0.0, 1.02)])
    cv.over(vgrad('#b8925a', '#8a6a3a', 0.72, 1.0), tr)
    def at(t):                                   # the line of pipe sections receding to the horizon
        return 0.30 + (0.43 - 0.30) * t, 0.92 + (0.725 - 0.92) * t, 0.10 * (1 - t) + 0.006
    xa, ya, ra = at(0.0)
    xb, yb, rb = at(0.97)
    tube = poly([(xa - ra * 0.3, ya - ra), (xb, yb - rb), (xb, yb + rb), (xa - ra * 0.3, ya + ra)])
    S(cv, tube, vgrad(lighten(con, 0.2), darken(con, 0.35), 0.62, 1.0), bv=0.012, gl=0.35, sh=0.35)
    cv.add('#ffffff', blur(poly([(xa, ya - ra * 0.75), (xb, yb - rb * 0.6), (xb, yb - rb * 0.3), (xa, ya - ra * 0.45)]), 0.006) * 0.35)
    for t in (0.22, 0.42, 0.58, 0.70, 0.79, 0.86, 0.91):          # the joints between sections
        x, y, r = at(t)
        cv.over(darken(con, 0.45), arc(x, y, r * 0.35, r, 270, 450, mw(0.008, 0.003)) * tube * 0.8)
    S(cv, ell(xa - ra * 0.3, ya, ra * 0.42, ra), vgrad(lighten(con, 0.1), darken(con, 0.25), ya - ra, ya + ra), bv=0.01, gl=0.3, sh=0.2)
    D(cv, ell(xa - ra * 0.28, ya + 0.004, ra * 0.30, ra * 0.78), '#1e1e22', depth=-1)
    # the nearest section end-on: big enough to walk through
    px, py, pr = 0.72, 0.66, 0.20
    S(cv, union(ell(px, py, pr * 0.92, pr), rect(px, py - pr, L1, py + pr)), vgrad(lighten(con, 0.15), darken(con, 0.3), py - pr, py + pr), bv=0.03, gl=0.3, sh=0.5)
    S(cv, ell(px, py, pr * 0.92, pr), rgrad(px - 0.06, py - 0.08, pr * 1.6, lighten(con, 0.2), darken(con, 0.25)), bv=0.03, gl=0.3, sh=0.2)
    S(cv, ell(px + 0.01, py + 0.005, pr * 0.74, pr * 0.82), rgrad(px + 0.04, py + 0.04, pr, '#3a3a3e', '#121214'), bv=0.02, depth=-1.2, gl=0.0, sh=0, ol=0.6)
    D(cv, ring(px + 0.01, py + 0.005, pr * 0.74, pr * 0.82, mw(0.012, 0.006)), '#5a5a5e')
    person(cv, 0.56, 0.92, 0.20, d=1, pose='stand', coat='#e8dcc0', legs='#6a5a4a', head='hardhat')
    if not ICON:                                          # a heavy transporter with one section; the reservoir
        S(cv, rect(-0.22, 0.80, 0.02, 0.86), '#c8a030', bv=0.008, gl=0.3, sh=0.3)
        S(cv, rect(-0.24, 0.74, -0.16, 0.80), '#c8a030', bv=0.008, gl=0.3, sh=0.3)
        S(cv, ell(-0.06, 0.76, 0.06, 0.065), con, bv=0.01, gl=0.3, sh=0.3)
        S(cv, rect(-0.14, 0.695, 0.02, 0.825) * ell(-0.06, 0.76, 0.2, 0.065), con, bv=0.01, sh=0.3)
        for x in (-0.20, -0.10, -0.02):
            wheel(cv, x, 0.875, 0.022, col='#2a2a2a', spokes=0)
        S(cv, ell(1.12, 0.74, 0.14, 0.02), '#4a8ac0', bv=0.003, gl=0.5, sh=0, ol=0.4)


# ===================================================================================== National Wonders
@wonder('medieval', 'town', flank=None, tod='day', national=True, people='none', ground='#d8c8a0')
def hz_nizamiyya(cv):
    brick, tq = '#d8b484', '#2aa8b8'
    cv.over(vgrad('#e8dcc0', '#b8a888', 0.80, 1.0), band(0.78, 1.02))
    # the side riwaqs: two storeys of arched student rooms
    for (a, b) in ((L0, 0.24), (0.76, L1)):
        n = max(2, int((b - a) / 0.07))
        arcade(cv, a, b, 0.42, 0.60, n, brick, hole='#3a4a5a', pointed=True)
        arcade(cv, a, b, 0.60, 0.80, n, brick, hole='#3a4a5a', pointed=True)
        D(cv, rect(a, 0.59, b, 0.605), tq)
    # the great iwan: a tall pointed vault in a rectangular frame, tile bands round it
    S(cv, rect(0.24, 0.12, 0.76, 0.80), vgrad(lighten(brick, 0.06), darken(brick, 0.15), 0.12, 0.80), bv=0.01, gl=0.15, sh=0.4)
    cv.over(darken(brick, 0.3), lines([((0.24, y), (0.76, y)) for y in np.arange(0.14, 0.80, 0.025)], mw(0.004, 0.002)) * rect(0.24, 0.12, 0.76, 0.80) * 0.3)
    D(cv, sub(rect(0.27, 0.15, 0.73, 0.80), rect(0.30, 0.18, 0.70, 0.80)), tq)
    cv.over('#f2e8c8', lines([((x, 0.155), (x + 0.012, 0.175)) for x in np.arange(0.28, 0.72, 0.024)], mw(0.006, 0.0025)) * 0.8)
    vault = parch(0.50, 0.40, 0.32, 0.80, rise=0.20)
    D(cv, vault, '#1e3048', depth=-1)
    cv.over(vgrad('#3a5a7a', '#1e3048', 0.2, 0.8), vault * 0.6)
    D(cv, sub(parch(0.50, 0.40, 0.32, 0.80, rise=0.20), parch(0.50, 0.41, 0.28, 0.81, rise=0.17)), tq)
    # the pool and the circle of students round a teacher with books
    S(cv, rect(0.36, 0.84, 0.64, 0.90), '#6ac0c8', bv=0.004, gl=0.6, sh=0, ol=0.5)
    seated(cv, 0.50, 0.79, 0.18, d=1, coat='#f2ece0', head='turban', headc='#f2ece0')
    for i, (x, d) in enumerate(((0.32, 1), (0.40, 1), (0.62, -1), (0.70, -1))):
        seated(cv, x, 0.80, 0.14, d=d, coat=('#2a4a7a', '#6a3a2a', '#3a6a4a', '#8a6a3a')[i], head='turban', headc=('#f2ece0', '#e8d8a8')[i % 2])
    if not ICON:
        for x in (-0.12, 1.10):
            seated(cv, x, 0.96, 0.14, d=1 if x < 0 else -1, coat='#4a5a7a', head='turban', headc='#f2ece0')
            seated(cv, x + 0.07, 0.96, 0.14, d=-1 if x < 0 else 1, coat='#7a4a3a', head='turban', headc='#e8d8a8')


@wonder('medieval', 'workshop', flank=None, national=True, people='none')
def hz_benin_bronze_casters(cv):
    bronze = '#b8823a'
    cv.add('#ff8a2a', blur(ell(0.5, 0.95, 0.6, 0.3), 0.1) * 0.45)
    cx, cy = 0.50, 0.50
    # the flanged base and the tall collar of coral beads
    S(cv, ell(cx, 0.86, 0.26, 0.05), darken(bronze, 0.2), bv=0.01, gl=0.4, sh=0.5)
    col_m = union(rect(cx - 0.20, 0.52, cx + 0.20, 0.86), ell(cx, 0.86, 0.20, 0.03))
    S(cv, col_m, hgrad(lighten(bronze, 0.25), darken(bronze, 0.35), cx - 0.2, cx + 0.2), bv=0.03, gl=0.7, sh=0.4)
    for i, y in enumerate(np.arange(0.545, 0.86, 0.034)):          # the stacked rings of coral beads
        D(cv, rrect(cx - 0.2, y - 0.014, cx + 0.2, y + 0.014, 0.012) * col_m, vgrad(lighten(bronze, 0.35), darken(bronze, 0.2), y - 0.014, y + 0.014), bv=0.008, gl=0.8)
        cv.over(darken(bronze, 0.35), lines([((x, y - 0.012), (x, y + 0.012)) for x in np.arange(cx - 0.19 + 0.012 * (i % 2), cx + 0.2, 0.024)], mw(0.004, 0.0018)) * col_m * 0.45)
    # the face
    face = union(ell(cx, 0.40, 0.14, 0.17), rect(cx - 0.11, 0.40, cx + 0.11, 0.54))
    S(cv, face, rgrad(cx - 0.05, 0.36, 0.22, lighten(bronze, 0.3), darken(bronze, 0.3)), bv=0.04, gl=0.7, sh=0.3)
    D(cv, union(ell(cx - 0.055, 0.40, 0.035, 0.014), ell(cx + 0.055, 0.40, 0.035, 0.014)), darken(bronze, 0.45), depth=-1)
    D(cv, poly([(cx - 0.012, 0.40), (cx - 0.03, 0.47), (cx + 0.03, 0.47), (cx + 0.012, 0.40)]), lighten(bronze, 0.1))
    D(cv, union(ell(cx, 0.50, 0.045, 0.014), ell(cx, 0.515, 0.04, 0.012)), darken(bronze, 0.15))
    # the beaded crown with its strands
    crown = ell(cx, 0.30, 0.16, 0.12) * band(-9, 0.33)
    S(cv, crown, darken(bronze, 0.1), bv=0.02, gl=0.6, sh=0.2)
    D(cv, ells([(cx + dx, y, 0.011, 0.010) for y in (0.21, 0.25, 0.29) for dx in np.arange(-0.14, 0.15, 0.028) if (dx / 0.15) ** 2 + ((y - 0.30) / 0.12) ** 2 < 0.95]), lighten(bronze, 0.15), bv=0.005, gl=0.8)
    for k in (-1, 1):
        D(cv, ells([(cx + k * 0.15, 0.34 + 0.03 * i, 0.012, 0.011) for i in range(5)]), lighten(bronze, 0.1), bv=0.005, gl=0.8)
    cv.glow(union(face, col_m), '#ffb050', 0.04, 0.35)
    # the crucible, glowing
    S(cv, union(ell(0.84, 0.84, 0.08, 0.03), rect(0.76, 0.84, 0.92, 0.92), ell(0.84, 0.92, 0.08, 0.03)), '#4a3a34', bv=0.01, gl=0.3, sh=0.4)
    S(cv, ell(0.84, 0.84, 0.065, 0.022), '#ffb040', bv=0.004, gl=0.9, sh=0, ol=0.3)
    cv.glow(ell(0.84, 0.84, 0.06, 0.02), '#ffa030', 0.06, 1.0)
    if not ICON:                                        # the furnace, casters pouring, shelves of heads and plaques
        S(cv, union(rect(-0.24, 0.50, -0.04, 0.88), ell(-0.14, 0.50, 0.10, 0.06)), '#8a4a2a', bv=0.012, gl=0.2, sh=0.4)
        D(cv, rarch(-0.14, 0.70, 0.08, 0.88), '#2a0a04', depth=-1)
        cv.glow(rect(-0.18, 0.72, -0.10, 0.88), '#ff8a20', 0.05, 1.0)
        # two casters carry the glowing crucible on a pole and pour into a clay mould
        person(cv, -0.03, 0.94, 0.30, d=1, pose='carry', coat='#e8dcc0', legs='#6a3a2a', head='hair', skin=SKINS[4])
        person(cv, 0.21, 0.94, 0.30, d=-1, pose='carry', coat='#c8a878', legs='#6a3a2a', head='hair', skin=SKINS[3])
        thin(cv, line([(0.02, 0.765), (0.16, 0.765)], 0.010), '#5a4a3a', sh=0.2)
        S(cv, union(ell(0.09, 0.79, 0.04, 0.03), rect(0.05, 0.765, 0.13, 0.79)), '#4a3a34', bv=0.008, gl=0.3, sh=0.3)
        S(cv, ell(0.09, 0.768, 0.034, 0.010), '#ffc050', bv=0.004, gl=0.9, sh=0, ol=0.3)
        cv.over('#ffb040', line(bez((0.12, 0.78), (0.15, 0.82), (0.14, 0.90), 8), 0.008))
        cv.glow(line(bez((0.12, 0.78), (0.15, 0.82), (0.14, 0.90), 8), 0.008), '#ffa030', 0.03, 1.0)
        S(cv, ell(0.14, 0.92, 0.06, 0.025), '#7a4a2a', bv=0.01, gl=0.2, sh=0.3)
        cv.glow(ell(0.14, 0.91, 0.02, 0.008), '#ffa030', 0.03, 1.0)
        for y in (0.42, 0.66):
            S(cv, rect(1.02, y, 1.26, y + 0.02), '#5a3a22', bv=0.004, sh=0.3)
            for j, x in enumerate((1.06, 1.14, 1.22)):
                if (j + int(y * 10)) % 2:
                    S(cv, rect(x - 0.03, y - 0.12, x + 0.03, y), bronze, bv=0.008, gl=0.5, sh=0.3)
                    D(cv, ell(x, y - 0.07, 0.01, 0.02), darken(bronze, 0.3))
                else:
                    S(cv, union(rect(x - 0.025, y - 0.06, x + 0.025, y), ell(x, y - 0.07, 0.022, 0.03)), bronze, bv=0.01, gl=0.6, sh=0.3)


@wonder('medieval', 'harbour', flank=None, tod='day', national=True, water='#2a6a9a', people='workers')
def hz_tersane_i_amire(cv):
    stone, timber = '#a8a49a', '#7a5434'
    if not ICON:                                       # the city's domes and minarets on the far shore
        for x in np.arange(XMIN + 0.03, XMAX, 0.12):
            lead_dome(cv, x, 0.62, 0.035, 0.03, col='#7a828c', drum=0.02, drumc='#d8ccb8', windows=False, finial=None)
            ott_minaret(cv, x + 0.05, 0.62, 0.12, w=0.010, col='#d8ccb8', balconies=1, finial=None)
    # the row of vaulted, covered slipways along the shore
    xs = np.arange(L0 + 0.12, L1, 0.24) if not ICON else (0.14, 0.38, 0.62, 0.86)
    for i, x in enumerate(xs):
        b = house(cv, x, 0.70, 0.22, 0.20, wall=stone, roof='gable', roofc='#8a5a3a', rh=0.11, windows='none', door=False, courses='stone')
        D(cv, rarch(x, 0.62, 0.15, 0.70), '#2a2018', depth=-1)
        if i % 2 == 0:                                  # a galley on the stocks inside, its bow showing
            S(cv, poly([(x - 0.06, 0.66), (x + 0.07, 0.65), (x + 0.04, 0.70), (x - 0.05, 0.70)]), timber, bv=0.006, sh=0.2)
    # the slipway into the water, a galley's ribbed frame on it
    S(cv, poly([(0.30, 0.70), (0.70, 0.70), (0.76, 0.86), (0.24, 0.86)]), '#8a7a62', bv=0.006, sh=0.3)
    keel = bez((0.28, 0.78), (0.50, 0.84), (0.74, 0.76), 16)
    S(cv, line(keel, mw(0.02, 0.008)), timber, bv=0.004, gl=0.3, sh=0.3)
    ribs = [[(x, y), (x - 0.015, y - 0.12 * (1 - abs(x - 0.5) * 1.6))] for (x, y) in keel[2:-2]] + \
           [[(x, y), (x + 0.015, y - 0.12 * (1 - abs(x - 0.5) * 1.6))] for (x, y) in keel[2:-2]]
    thin(cv, lines(ribs, mw(0.012, 0.005)), lighten(timber, 0.1), sh=0.2, ol=0.5)
    thin(cv, line(bez((0.30, 0.70), (0.50, 0.75), (0.72, 0.68), 12), mw(0.012, 0.005)), lighten(timber, 0.1), sh=0.1)
    # a finished galley moored
    ship(cv, 0.16, 0.92, 0.30, kind='galley', d=1, hull='#5a3a22', trim='#c8a030', sail='#e8dcc4')
    if not ICON:
        ship(cv, 1.06, 0.93, 0.30, kind='galley', d=-1, hull='#5a3a22', trim='#a8281e', sail='#e8dcc4')
        for x in (0.86, 0.94):
            person(cv, x, 0.86, 0.14, d=-1, pose='carry', coat='#8a3a2a', legs='#3a3430', head='turban')
        thin(cv, line([(0.80, 0.82), (0.98, 0.80)], mw(0.016, 0.007)), timber, sh=0.2)


@wonder('industrial', 'town', flank=['trees'], tod='day', national=True, ground='#c8b890')
def hz_dar_al_funun(cv):
    brick, tile = '#c89a72', '#2a6ab0'
    K.mountains(cv, 0.50, '#8a96a8', n=4, height=0.20, snow=True)
    cv.over(vgrad('#cab890', '#a89870', 0.50, 1.0), band(0.52, 1.02))
    # the long two-storey front around the court
    fr = rect(L0 if not ICON else 0.04, 0.42, L1 if not ICON else 0.96, 0.78)
    S(cv, fr, vgrad(lighten(brick, 0.06), darken(brick, 0.14), 0.42, 0.78), bv=0.008, gl=0.15, sh=0.35)
    cv.over(darken(brick, 0.3), lines([((L0, y), (L1, y)) for y in np.arange(0.44, 0.78, 0.022)], mw(0.004, 0.0018)) * fr * 0.3)
    xs = [x for x in np.arange(L0 + 0.06, L1, 0.075) if (ICON and 0.06 < x < 0.94) or not ICON]
    for x in xs:
        if abs(x - 0.5) < 0.06:
            continue
        for (sp, bt) in ((0.49, 0.57), (0.65, 0.74)):
            D(cv, rarch(x, sp, 0.035, bt), '#2a3a4a', depth=-1)
            D(cv, rect(x - 0.03, sp - 0.045, x + 0.03, sp - 0.03), tile)
    D(cv, rect(L0, 0.42, L1, 0.44) * fr, tile)
    # the tiled entrance portal
    S(cv, rect(0.42, 0.32, 0.58, 0.78), vgrad('#3a7ac0', '#1a4a8a', 0.32, 0.78), bv=0.008, gl=0.4, sh=0.35)
    D(cv, parch(0.50, 0.50, 0.09, 0.78, rise=0.07), '#2a1e16', depth=-1)
    cv.over('#e8d8a0', lines([((0.42, y), (0.58, y)) for y in (0.34, 0.36)], mw(0.006, 0.0025)) * 0.8)
    # the little observatory dome on the roof
    S(cv, rect(0.74, 0.34, 0.86, 0.42), '#e8e0d0', bv=0.006, sh=0.3)
    S(cv, ell(0.80, 0.34, 0.06, 0.06) * band(-9, 0.342), rgrad(0.78, 0.30, 0.08, '#ffffff', '#a8acb4'), bv=0.012, gl=0.7, sh=0.3)
    D(cv, rect(0.795, 0.28, 0.808, 0.34), '#3a3a4a')
    # the pool in the court
    S(cv, rect(0.20 if ICON else L0 + 0.1, 0.84, 0.80 if ICON else L1 - 0.1, 0.92), vgrad('#8ad0e0', '#3a8aa8', 0.84, 0.92), bv=0.004, gl=0.6, sh=0, ol=0.5)
    if not ICON:                                         # students with a telescope and a globe, teachers
        thin(cv, lines([[(1.06, 0.98), (1.09, 0.86)], [(1.12, 0.98), (1.09, 0.86)], [(1.09, 0.98), (1.09, 0.86)]], 0.004), '#5a3a22', sh=0.2)
        S(cv, rot(rect(1.04, 0.83, 1.16, 0.85), 25, 1.10, 0.84), '#c8a24a', bv=0.006, gl=0.7, sh=0.2)
        S(cv, ell(-0.12, 0.86, 0.04), rgrad(-0.13, 0.85, 0.05, '#6aa0d8', '#2a5a8a'), bv=0.01, gl=0.6, sh=0.3)
        thin(cv, line([(-0.12, 0.90), (-0.12, 0.98)], 0.006), '#5a3a22', sh=0.2)
        folk(cv, [-0.20, -0.04, 0.98, 1.20], 0.99, 0.16, ['#2a2a3a', '#4a3a2a', '#3a3a4a', '#6a4a3a'], head='hair')


if __name__ == '__main__':
    run('icons_r11_pa', ICONS, 'r11_pa', procs=4)
