"""Round 11 "Grandeur" - batch IA: the civic category FAMILY (11 civics), painter r11-art-e1.

The three new civic categories of round 11 are three FAMILIES of icons. Each family has its own ground colour and its
own inner frame, and within a family the frame's material climbs with the rung, from wood (the first civic) through
bronze, iron and steel to a glowing light-blue alloy (the last):
    Family    (IA)  hearth-coral ground, a ring of beads  (a kin ring)
    Urbanism  (IB)  slate ground,       a square wall with corner towers
    Doctrine  (IC)  crimson ground,     an octagonal bastion with studs
The helpers of this module (fam, fam_border, porthole, sil, clasp, bust, pointed_arch) are also imported by
icons_r11_ib / _ic / _id / _ie / _jb (same painter).

    python icons_r11_ia.py [ids] [--procs 4]      -> art/out/r11_ia/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
import kit_people as KP

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)

# ===================================================================================== shared helpers (this painter)
FAMILY_FIELD = ('#4a1c0e', '#d0744a')                     # hearth coral: kin, hearth, nursery
MATS = ((0.0, '#7a4e2c'), (0.22, '#a8743a'), (0.42, '#c89a4a'), (0.60, '#8c9098'), (0.80, '#c8d0da'), (1.0, '#8ad8ff'))


def mat(t):
    """Frame material along the ladder: wood -> bronze -> gold-bronze -> iron -> steel -> glowing alloy."""
    t = max(0.0, min(1.0, t))
    for (t0, c0), (t1, c1) in zip(MATS, MATS[1:]):
        if t <= t1:
            return mix(c0, c1, (t - t0) / (t1 - t0))
    return MATS[-1][1]


def fam_border(cv, fam, rung, n=11):
    """The family's inner frame, in the material of the rung (0 .. n-1)."""
    t = rung / float(max(1, n - 1))
    col = mat(t)
    if fam == 'family':
        m = ring(0.5, 0.5, 0.405, 0.405, mw(0.008, 0.003))
        S(cv, m, darken(col, 0.15), bv=0.003, gl=0.4, sh=0.2, ol=0.3)
        bm = ells([(0.5 + 0.405 * math.cos(math.radians(a)), 0.5 + 0.405 * math.sin(math.radians(a)), 0.018, 0.018) for a in range(0, 360, 15)])
        S(cv, bm, col, bv=0.01, gl=0.7, sh=0.3, ol=0.5)
        m = union(m, bm)
    elif fam == 'cities':
        m = sub(rrect(0.085, 0.085, 0.915, 0.915, 0.02), rrect(0.11, 0.11, 0.89, 0.89, 0.012))
        S(cv, m, col, bv=0.006, gl=0.5, sh=0.25, ol=0.45)
        tw = union(*[rect(x - 0.032, y - 0.032, x + 0.032, y + 0.032) for x in (0.0975, 0.5, 0.9025) for y in (0.0975, 0.5, 0.9025) if (x, y) != (0.5, 0.5)])
        S(cv, tw, lighten(col, 0.08), bv=0.01, gl=0.6, sh=0.3, ol=0.5)
        m = union(m, tw)
    else:   # doctrine
        o = regpoly(0.5, 0.5, 0.445, 8, math.pi / 8)
        m = sub(o, regpoly(0.5, 0.5, 0.418, 8, math.pi / 8))
        S(cv, m, col, bv=0.006, gl=0.5, sh=0.25, ol=0.45)
        st = ells([(0.5 + 0.432 * math.cos(math.pi / 8 + i * math.pi / 4), 0.5 + 0.432 * math.sin(math.pi / 8 + i * math.pi / 4), 0.024, 0.024) for i in range(8)])
        S(cv, st, lighten(col, 0.1), bv=0.012, gl=0.8, sh=0.3, ol=0.5)
        m = union(m, st)
    if t > 0.8:
        cv.glow(m, '#9ae8ff', 0.02, 0.6 * (t - 0.8) / 0.2)


def family_kinds(civic):
    """-> (fam, civic_on) bound to a module's own `civic` decorator (so each module registers its own ids).
    fam(category, rung, field=None): a civic of a round-11 family - category field (or field=(dark, hot)) + family frame.
    civic_on(dark, hot): a civic on its own ground colours (the ID / IE civics of live categories)."""
    def fam(category, rung, field=None, n=11):
        def deco(body):
            def b2(cv):
                if field:
                    K.interior(cv, field[0], field[1], 0.5, 0.42)
                    cv.add(field[1], ring(0.5, 0.5, 0.37, 0.37, mw(0.012, 0.004)) * 0.25)
                fam_border(cv, category, rung, n)
                body(cv)
            b2.__name__ = body.__name__
            return civic(category)(b2)
        return deco

    def civic_on(dark, hot, cat='society'):
        def deco(body):
            def b2(cv):
                K.interior(cv, dark, hot, 0.5, 0.42)
                cv.add(hot, ring(0.5, 0.5, 0.37, 0.37, mw(0.012, 0.004)) * 0.25)
                body(cv)
            b2.__name__ = body.__name__
            return civic(cat)(b2)
        return deco
    return fam, civic_on


fam, civic_on = family_kinds(civic)


def porthole(cv, cx=0.5, cy=0.5, r=0.37, top='#141a3a', bottom='#04060e', n=26):
    """A round window onto black space (the space rungs of a family keep their family ground around it)."""
    m = ell(cx, cy, r)
    cv.over(vgrad(top, bottom, cy - r, cy + r), m)
    rng = cv.rng
    for _ in range(n):
        a, rr = rng.random() * 6.283, r * 0.95 * math.sqrt(rng.random())
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
        cv.add('#ffffff', ell(x, y, mw(0.006, 0.0025)) * (0.4 + 0.5 * rng.random()))
    cv.mul(ring(cx, cy, r, r, 0.03) * 0.5, 0.6)
    return m


def sil(cv, cx, base, s, col='#2a1a24', d=1, kind='stand', rim=None, rimx=None):
    """A plain silhouette figure (heads-and-bodies for groups): kind stand | sit | child."""
    if kind == 'sit':
        m = union(ell(cx, base - s * 0.24, s * 0.24, s * 0.32) * band(-9, base), ell(cx, base - s * 0.46, s * 0.17, s * 0.11))
        S(cv, m, col, bv=0.01, gl=0.25, sh=0.35, ol=0.5)
        hm = ell(cx + d * s * 0.02, base - s * 0.70, s * 0.11, s * 0.12)
        S(cv, hm, lighten(col, 0.06), bv=0.01, gl=0.25, sh=0.2, ol=0.6)
        m = union(m, hm)
    else:
        m = union(ell(cx, base - s * 0.88, s * 0.085, s * 0.095),
                  poly([(cx - s * 0.15, base - s * 0.74), (cx + s * 0.15, base - s * 0.74), (cx + s * 0.12, base - s * 0.36), (cx - s * 0.12, base - s * 0.36)]),
                  ell(cx, base - s * 0.74, s * 0.15, s * 0.05),
                  rect(cx - s * 0.11, base - s * 0.40, cx - s * 0.02, base), rect(cx + s * 0.02, base - s * 0.40, cx + s * 0.11, base))
    S(cv, m, col, bv=0.01, gl=0.25, sh=0.35, ol=0.5)
    if rim:
        rx_ = rimx if rimx is not None else cx + d * s * 0.2
        cv.add(rim, m * np.clip(1 - np.abs(XN - rx_) / (s * 0.25), 0, 1) * 0.55)
    return m


def bust(cv, cx, cy, s, coat='#3a3a48', hair='#2a1e16', skin=SKINS[1], d=1, long_hair=False):
    """Head and shoulders seen in three-quarter (cy = head centre, s = head-to-chest height)."""
    S(cv, ell(cx, cy + s * 0.78, s * 0.42, s * 0.40) * band(-9, cy + s * 1.0), coat, bv=0.02, gl=0.3, sh=0.35)
    S(cv, rect(cx - s * 0.07, cy + s * 0.14, cx + s * 0.07, cy + s * 0.40), darken(skin, 0.1), bv=0.006, sh=0.1)
    S(cv, ell(cx, cy, s * 0.17, s * 0.20), skin, bv=0.02, gl=0.3, sh=0.2)
    if long_hair:
        S(cv, union(ell(cx - d * s * 0.03, cy - s * 0.06, s * 0.20, s * 0.18) * band(-9, cy - s * 0.02),
                    rect(cx - d * s * 0.20, cy - s * 0.06, cx - d * s * 0.04, cy + s * 0.34) if d > 0 else rect(cx + s * 0.04, cy - s * 0.06, cx + s * 0.20, cy + s * 0.34)),
          hair, bv=0.012, gl=0.3, sh=0)
    else:
        S(cv, ell(cx - d * s * 0.03, cy - s * 0.08, s * 0.18, s * 0.15) * band(-9, cy - s * 0.04), hair, bv=0.01, gl=0.3, sh=0)


def bust(cv, cx, cy, s, coat='#3a3a48', hair='#2a1e16', skin=SKINS[1], d=1, long_hair=False):  # noqa: F811  (December 2026: the older one above stays as reference)
    KP.bust(cv, cx, cy + s * 0.44, s, s * 0.42, cx, cy, s * 0.19, coat, skin, hair, 'long' if long_hair else 'hair', front=True, sh=0.35, ol=0.5, d=d)


def clasp(cv, cx, cy, s, sl1='#2a2a3a', sl2='#e8e0d0', sk1=SKINS[2], sk2=SKINS[0], cuff1=None, cuff2=None, rise=0.30):
    """A handshake: a forearm from the lower left, one from the lower right, hands joined at (cx, cy); box ~ s wide."""
    for k, sl, cf in ((-1, sl1, cuff1), (1, sl2, cuff2)):
        a0, a1 = (cx + k * s * 0.56, cy + s * rise), (cx + k * s * 0.17, cy + s * 0.03)
        S(cv, taper([a0, a1], s * 0.22, s * 0.18), sl, bv=0.02, gl=0.3, sh=0.4)
        if cf:
            S(cv, taper([(a1[0] + (a0[0] - a1[0]) * 0.12, a1[1] + (a0[1] - a1[1]) * 0.12), (a1[0] - k * s * 0.0, a1[1])], s * 0.205, s * 0.19), cf, bv=0.008, gl=0.4, sh=0.1)
    # far hand (left, palm in): a block reaching right, its fingers hidden under the near hand
    S(cv, rot(rrect(cx - s * 0.22, cy - s * 0.09, cx + s * 0.12, cy + s * 0.08, s * 0.07), -12, cx, cy), sk1, bv=0.02, gl=0.3, sh=0.3)
    # near hand (right) on top, its four fingers curling down over the back of the left hand
    S(cv, rot(rrect(cx - s * 0.06, cy - s * 0.13, cx + s * 0.22, cy + s * 0.05, s * 0.07), 14, cx, cy), sk2, bv=0.02, gl=0.3, sh=0.35)
    fingers = union(*[rrect(cx - s * (0.04 + 0.055 * i) - s * 0.026, cy - s * 0.10, cx - s * (0.04 + 0.055 * i) + s * 0.026, cy + s * (0.06 + 0.012 * i), s * 0.025) for i in range(4)])
    S(cv, fingers, sk2, bv=0.012, gl=0.3, sh=0.25, ol=0.5)
    # the left thumb lying over the top of the right hand
    S(cv, rot(rrect(cx - s * 0.02, cy - s * 0.17, cx + s * 0.14, cy - s * 0.10, s * 0.035), 8, cx, cy), sk1, bv=0.01, gl=0.3, sh=0.25, ol=0.5)


def pointed_arch(cx, spring, w, bottom):
    """Gothic (equilateral) arch opening: spring line, width w, down to bottom."""
    lens = inter(ell(cx + w / 2, spring, w), ell(cx - w / 2, spring, w)) * band(-9, spring + 0.002)
    return union(lens, rect(cx - w / 2, spring, cx + w / 2, bottom))


# ===================================================================================== FAMILY (11 rungs)
@fam('family', 0, FAMILY_FIELD)
def hz_civic_kin_band(cv):
    S(cv, ell(0.5, 0.76, 0.34, 0.09), '#5a3a22', bv=0.02, gl=0.15, sh=0.4)                      # the bare earth
    S(cv, poly([(0.62, 0.40), (0.74, 0.20), (0.86, 0.42)]), '#4a3420', bv=0.01, gl=0.1, sh=0.3)     # a shelter of branches
    cv.over('#2a1a10', lines([((0.62, 0.42), (0.75, 0.18)), ((0.86, 0.43), (0.73, 0.18)), ((0.68, 0.41), (0.75, 0.24))], mw(0.012, 0.005)) * 0.7)
    for x, s_, k in ((0.30, 0.26, 'sit'), (0.43, 0.20, 'sit'), (0.60, 0.22, 'sit')):         # the far side of the ring
        sil(cv, x, 0.68, s_, '#2a1424', kind=k, rim='#ff9a3a', rimx=0.5)
    cv.glow(ell(0.5, 0.66, 0.12, 0.08), '#ffa040', 0.10, 0.9)
    S(cv, union(rot(rect(0.38, 0.70, 0.62, 0.74), 14, 0.5, 0.72), rot(rect(0.38, 0.70, 0.62, 0.74), -14, 0.5, 0.72)), '#6a3a1a', bv=0.008, sh=0.3)
    flame(cv, 0.5, 0.56, 0.30)
    for x, s_, d_ in ((0.20, 0.30, 1), (0.80, 0.30, -1), (0.66, 0.20, -1)):                 # the near side, rim-lit by the fire
        sil(cv, x, 0.90, s_, '#1e0e1a', d=d_, kind='sit', rim='#ffb050', rimx=x + d_ * s_ * 0.25)


@fam('family', 1, FAMILY_FIELD)
def hz_civic_matrilineal_clans(cv):
    S(cv, ell(0.5, 0.86, 0.36, 0.05), '#4a6a32', bv=0.01, sh=0.3)
    lh = union(rect(0.13, 0.46, 0.87, 0.84), ell(0.5, 0.47, 0.37, 0.22) * band(-9, 0.47))
    S(cv, lh, vgrad('#9a7048', '#5a3a20', 0.25, 0.84), bv=0.02, gl=0.2, sh=0.45)                  # bark longhouse
    cv.over('#3a2414', lines([((x, 0.30 + 0.16 * abs(x - 0.5) ** 1.6 * 5), (x, 0.84)) for x in np.arange(0.18, 0.84, 0.06)], mw(0.006, 0.0025)) * lh * 0.45)
    cv.over('#3a2414', lines([((0.14, y), (0.86, y)) for y in (0.58, 0.70)], mw(0.008, 0.003)) * lh * 0.4)
    D(cv, union(rect(0.56, 0.56, 0.72, 0.84), ell(0.64, 0.56, 0.08, 0.05)), '#1e120a', depth=-1)
    cv.glow(rect(0.58, 0.60, 0.70, 0.84), '#ff9a40', 0.03, 0.5)
    for x in (0.32, 0.68):                                                                        # smoke holes
        D(cv, ell(x, 0.28, 0.035, 0.015), '#1e120a')
        puffs(cv, [(x + 0.01, 0.22, 0.03), (x + 0.03, 0.15, 0.04)], col='#d8d0c8', a=0.6)
    person(cv, 0.34, 0.93, 0.46, d=1, pose='hold', coat='#c02a2a', legs='#5a2a1a', head='hair', headc='#1e140e', skin=SKINS[2])
    S(cv, poly([(0.30, 0.56), (0.40, 0.56), (0.36, 0.68)]), '#e85a3a', bv=0.01, gl=0.2, sh=0.2)   # the shawl's point
    person(cv, 0.47, 0.93, 0.26, d=-1, pose='hold', coat='#e8c070', legs='#6a4a2a', head='hair', skin=SKINS[2])


@fam('family', 2, FAMILY_FIELD)
def hz_civic_patrilineal_clans(cv):
    S(cv, rect(0.14, 0.62, 0.86, 0.70), '#2a1610', bv=0.01, gl=0.5, sh=0.4)                       # lacquered altar step
    for x, top, w in ((0.30, 0.30, 0.12), (0.70, 0.30, 0.12), (0.5, 0.16, 0.15)):                # ancestral name tablets
        S(cv, union(rect(x - w / 2, top + w / 2, x + w / 2, 0.62), ell(x, top + w / 2, w / 2, w / 2) * band(-9, top + w / 2)),
          vgrad('#d8483a', '#7a1410', top, 0.62), bv=0.016, gl=0.6, sh=0.4)
        S(cv, rect(x - w * 0.7, 0.56, x + w * 0.7, 0.62), '#2a1610', bv=0.008, gl=0.5, sh=0.3)
        D(cv, line([(x, top + w * 0.5), (x, 0.52)], mw(0.016, 0.006)), GOLD, gl=0.7)
        D(cv, ring(x, top + w / 2, w * 0.36, w * 0.36, mw(0.008, 0.003)), GOLD)
    # the unrolled scroll with a branching family tree
    S(cv, rect(0.14, 0.72, 0.86, 0.88), vgrad('#f6ecd2', '#d8c49a', 0.72, 0.88), bv=0.008, sh=0.4)
    for x in (0.13, 0.87):
        S(cv, rrect(x - 0.025, 0.70, x + 0.025, 0.90, 0.012), '#6a2a1a', bv=0.008, gl=0.5, sh=0.3)
    tr = [((0.24, 0.80), (0.36, 0.80)), ((0.36, 0.80), (0.46, 0.755)), ((0.36, 0.80), (0.46, 0.845)), ((0.46, 0.755), (0.58, 0.745)),
          ((0.46, 0.755), (0.58, 0.79)), ((0.46, 0.845), (0.58, 0.845)), ((0.58, 0.745), (0.72, 0.745)), ((0.58, 0.845), (0.72, 0.80)), ((0.58, 0.845), (0.72, 0.855))]
    cv.over('#2a1a10', lines(tr, mw(0.010, 0.004)) * 0.85)
    cv.over('#a8281e', ells([(x, y, 0.012, 0.012) for x, y in ((0.24, 0.80), (0.46, 0.755), (0.46, 0.845), (0.72, 0.745), (0.72, 0.80), (0.72, 0.855))]))


FATHER = dict(h=(0.03, 0.93), n=(0.02, 0.80), p=(0.0, 0.46), l1=[(0.17, 0.42), (0.20, 0.20)], l2=[(0.13, 0.44), (0.12, 0.24)],
              a1=[(0.13, 0.70), (0.25, 0.66)], a2=[(0.10, 0.62), (0.20, 0.58)])
SON = dict(h=(0.05, 0.92), n=(0.03, 0.80), p=(0.0, 0.46), l1=[(0.11, 0.25), (0.18, 0.0)], l2=[(-0.05, 0.23), (-0.14, 0.02)],
           a1=[(0.04, 0.60), (-0.03, 0.53)], a2=[(0.02, 0.60), (-0.05, 0.55)])


@fam('family', 3, FAMILY_FIELD)
def hz_civic_filial_duty(cv):
    cv.glow(ell(0.5, 0.48, 0.28), '#ff6a3a', 0.06, 0.6)
    S(cv, ell(0.5, 0.48, 0.27), rgrad(0.5, 0.42, 0.3, '#ff9a5a', '#c8282a'), bv=0.02, gl=0.3, sh=0.1, ol=0.2)   # the setting sun
    S(cv, rect(0.12, 0.84, 0.88, 0.88), '#3a1a22', bv=0.004, sh=0.2, ol=0.3)
    fs, sx, sb, ss = 0.52, 0.47, 0.88, 0.66
    # the father on the son's back (drawn first; his near leg and arm again over the son)
    P, T = pz(sx - 0.09, sb - 0.14, fs, 1, **FATHER)
    thin(cv, line([(P['a2'][1][0], P['a2'][1][1]), (P['a2'][1][0] + 0.16, 0.86)], mw(0.016, 0.006)), '#7a5a34', sh=0.3)   # the staff
    fig(cv, P, fs, '#c8c4b8', legc='#9a968a', skin=SKINS[1], mid=lambda: headgear(cv, 'hair', P['h'][0], P['h'][1], fs, 1, '#f0f0f0'))
    D(cv, ell(P['h'][0] + 0.022, P['h'][1] + 0.035, 0.022, 0.03), '#f4f4f4')                    # white beard
    Q, _ = pz(sx, sb, ss, 1, **SON)
    fig(cv, Q, ss, '#2a4a8a', legc='#1e2a4a', skin=SKINS[2], mid=lambda: headgear(cv, 'hair', Q['h'][0], Q['h'][1], ss, 1, '#1e140e'))
    limb(cv, [P['p']] + P['l1'], fs * 0.09, '#9a968a')
    limb(cv, [(P['n'][0], P['n'][1] + fs * 0.04)] + P['a1'], fs * 0.068, '#c8c4b8')


@fam('family', 4, FAMILY_FIELD)
def hz_civic_marriage_by_consent(cv):
    outer, inner = pointed_arch(0.5, 0.44, 0.60, 0.90), pointed_arch(0.5, 0.46, 0.44, 0.92)
    S(cv, sub(outer, inner), vgrad('#e8d4a8', '#a8885a', 0.1, 0.9), bv=0.02, gl=0.3, sh=0.45)
    cv.over(vgrad('#2a3a7a', '#141a40', 0.2, 0.9), inner * band(-9, 0.90))
    S(cv, ell(0.5, 0.30, 0.065), '#e8d4a8', bv=0.01, gl=0.3, sh=0.3)                              # rose window
    cv.over('#5a8ad8', star(0.5, 0.30, 0.05, 8, 0.5, rot=0) * 0.9)
    D(cv, ell(0.5, 0.30, 0.015), '#d8b040')
    clasp(cv, 0.5, 0.62, 0.62, sl1='#1e2236', sl2='#ece4d2', sk1=SKINS[2], sk2=SKINS[0], cuff1='#d8b040', cuff2='#d8b040', rise=0.36)


@fam('family', 5, FAMILY_FIELD)
def hz_civic_companionate_marriage(cv):
    win = union(rect(0.30, 0.26, 0.70, 0.70), ell(0.5, 0.26, 0.20, 0.10) * band(-9, 0.26))
    S(cv, union(rect(0.27, 0.22, 0.73, 0.72), ell(0.5, 0.22, 0.23, 0.12) * band(-9, 0.22)), '#5a3a22', bv=0.012, sh=0.4)
    cv.over(vgrad('#fffbea', '#f2dfa8', 0.14, 0.70), win)
    cv.glow(win, '#fff2c0', 0.06, 0.4)
    cv.over('#5a3a22', lines([((0.5, 0.16), (0.5, 0.70)), ((0.30, 0.44), (0.70, 0.44))], mw(0.014, 0.006)) * win)
    bust(cv, 0.37, 0.50, 0.30, coat='#5a3a2a', hair='#2a1e16', skin=SKINS[1], d=1)
    bust(cv, 0.63, 0.50, 0.30, coat='#6a8a5a', hair='#6a3a1a', skin=SKINS[0], d=-1, long_hair=True)
    S(cv, rect(0.10, 0.82, 0.90, 0.90), '#6a4428', bv=0.01, gl=0.4, sh=0.4)                       # the table
    book(cv, 0.5, 0.78, 0.30, cover='#6a2a2a', open_=True)
    S(cv, rect(0.80, 0.66, 0.84, 0.80), '#f4ecd8', bv=0.006, sh=0.3)                                # candle
    flame(cv, 0.82, 0.62, 0.07)


@fam('family', 6, FAMILY_FIELD)
def hz_civic_protected_childhood(cv):
    S(cv, rect(0.20, 0.42, 0.80, 0.70), '#2a3a34', bv=0.01, gl=0.2, sh=0.35)                       # blackboard
    S(cv, sub(rect(0.18, 0.40, 0.82, 0.72), rect(0.21, 0.43, 0.79, 0.69)), '#8a6a3a', bv=0.006, sh=0.2)
    cv.over('#e8ece8', lines([((0.26, 0.50), (0.40, 0.50)), ((0.26, 0.56), (0.36, 0.56)), ((0.58, 0.48), (0.72, 0.62))], mw(0.008, 0.003)) * 0.5)
    S(cv, rect(0.30, 0.80, 0.70, 0.84), '#9a7040', bv=0.006, sh=0.35)                               # bench
    person(cv, 0.50, 0.90, 0.36, d=1, pose='hold', coat='#d8a040', legs='#4a5a7a', head='hair', headc='#6a3a1a', skin=SKINS[1])
    S(cv, rot(rect(0.50, 0.62, 0.62, 0.72), -8, 0.56, 0.67), '#4a5258', bv=0.006, gl=0.4, sh=0.3)    # the slate
    D(cv, rot(sub(rect(0.50, 0.62, 0.62, 0.72), rect(0.51, 0.63, 0.61, 0.71)), -8, 0.56, 0.67), '#a8783a')
    # the large sheltering hand, palm down, like a roof
    sk = SKINS[0]
    palm = rot(rrect(0.16, 0.20, 0.66, 0.34, 0.06), -4, 0.4, 0.27)
    fingers = union(*[line(bez((0.60, 0.22 + i * 0.03), (0.80, 0.20 + i * 0.03), (0.86, 0.34 + i * 0.04), 10), 0.05) for i in range(4)])
    thumb = line(bez((0.30, 0.32), (0.26, 0.40), (0.30, 0.44), 8), 0.05)
    S(cv, union(palm, fingers, thumb, rect(0.10, 0.22, 0.20, 0.33)), sk, bv=0.025, gl=0.3, sh=0.5)
    S(cv, rect(0.08, 0.20, 0.16, 0.35), '#6a8ab0', bv=0.012, gl=0.3, sh=0.3)                        # sleeve


@fam('family', 7, FAMILY_FIELD)
def hz_civic_planned_families(cv):
    cv.over(vgrad('#cfe8f8', '#8ac0e8', 0.1, 0.7), ell(0.5, 0.5, 0.385) * band(-9, 0.74))
    S(cv, ell(0.5, 0.42, 0.17), rgrad(0.47, 0.38, 0.2, '#fff6b0', '#f0b828'), bv=0.03, gl=0.5, sh=0.2)   # the calendar sun
    cv.glow(ell(0.5, 0.42, 0.17), '#ffe080', 0.06, 0.6)
    for i in range(12):
        a = math.radians(i * 30)
        D(cv, line([(0.5 + 0.11 * math.cos(a), 0.42 + 0.11 * math.sin(a)), (0.5 + 0.15 * math.cos(a), 0.42 + 0.15 * math.sin(a))], mw(0.014, 0.006)), '#b8741a')
    cv.over('#b8741a', ring(0.5, 0.42, 0.075, 0.075, mw(0.01, 0.004)))
    S(cv, ell(0.5, 0.98, 0.52, 0.28) * band(0.70, 9), vgrad('#7ac04a', '#3a7a2a', 0.70, 0.95), bv=0.02, gl=0.2, sh=0.3)   # the hill
    xs = ((0.30, 0.34, '#2a4a7a'), (0.42, 0.22, '#c84a3a'), (0.56, 0.20, '#e0a030'), (0.69, 0.32, '#5a3a6a'))
    for x, h, c in xs:
        sil(cv, x, 0.86, h, c)
    cv.over('#2a2a2a', lines([((xs[i][0] + 0.03, 0.86 - xs[i][1] * 0.45), (xs[i + 1][0] - 0.03, 0.86 - xs[i + 1][1] * 0.45)) for i in range(3)], mw(0.012, 0.005)) * 0.0)
    for i in range(3):
        (x0, h0, _), (x1, h1, _) = xs[i], xs[i + 1]
        thin(cv, line([(x0 + h0 * 0.13, 0.86 - h0 * 0.42), (x1 - h1 * 0.13, 0.86 - h1 * 0.42)], mw(0.016, 0.007)), SKINS[1], sh=0.1)


@fam('family', 8, FAMILY_FIELD)
def hz_civic_beanpole_families(cv):
    S(cv, union(rect(0.475, 0.12, 0.525, 0.86), poly([(0.42, 0.88), (0.475, 0.78), (0.525, 0.78), (0.58, 0.88)])), vgrad('#8a5a32', '#4a2a14', 0.1, 0.9), bv=0.01, gl=0.3, sh=0.4)
    S(cv, union(*[ell(0.5 + dx, 0.12 + dy, 0.05, 0.035) for dx, dy in ((-0.04, 0.0), (0.04, -0.01), (0.0, -0.04))]), '#5aa040', bv=0.012, gl=0.4, sh=0.3)
    for i, y in enumerate((0.78, 0.64, 0.50, 0.36, 0.22)):
        k = -1 if i % 2 == 0 else 1
        x = 0.5 + k * 0.17
        thin(cv, line([(0.5, y + 0.03), (x, y)], mw(0.022, 0.009)), '#6a4022', sh=0.3)
        thin(cv, line([(0.5, y + 0.03), (0.5 - k * 0.07, y - 0.02)], mw(0.016, 0.006)), '#6a4022', sh=0.3)
        S(cv, ell(0.5 - k * 0.09, y - 0.03, 0.03, 0.02), '#5aa040', bv=0.008, gl=0.4, sh=0.2)
        S(cv, ell(x, y, 0.075, 0.068), rgrad(x - 0.02, y - 0.02, 0.1, '#ffe48a', '#a8781a'), bv=0.02, gl=0.8, sh=0.4)
        D(cv, ell(x, y, 0.052, 0.048), '#f2e6c8')
        D(cv, union(ell(x, y - 0.012, 0.016, 0.018), ell(x, y + 0.034, 0.034, 0.022) * band(-9, y + 0.046)), ('#5a3a2a', '#3a3a4a', '#6a4a3a', '#4a3a5a', '#3a2a22')[i])
    cv.over('#e8e8e8', ell(0.5 - 0.17, 0.78 - 0.024, 0.016, 0.008))                                # the eldest: white hair


@fam('family', 9, FAMILY_FIELD)
def hz_civic_habitat_natalism(cv):
    porthole(cv)
    K.planet(cv, 0.72, 0.24, 0.07, 'earth')
    S(cv, ring(0.5, 0.52, 0.30, 0.13, 0.05), vgrad('#e8ecf0', '#7a8490', 0.39, 0.65), bv=0.02, gl=0.7, sh=0.4)   # the spinning ring
    D(cv, ells([(0.5 + 0.30 * math.cos(math.radians(a)), 0.52 + 0.13 * math.sin(math.radians(a)), 0.008, 0.006) for a in range(10, 180, 20)]), '#ffe9a0')
    cv.over('#c8ccd2', lines([((0.5, 0.52), (0.5 + 0.30 * math.cos(math.radians(a)), 0.52 + 0.13 * math.sin(math.radians(a)))) for a in (200, 270, 340)], mw(0.008, 0.003)) * 0.8)
    # the cradle: a hooded basket on a curved rocker, in front of the ring
    cv.glow(ell(0.5, 0.68, 0.24, 0.10), '#bfe4ff', 0.06, 0.5)
    S(cv, arc(0.5, 0.52, 0.24, 0.24, 52, 128, mw(0.034, 0.014)), '#9aa4b2', bv=0.008, gl=0.6, sh=0.35)     # the rocker
    S(cv, union(*[rect(x - 0.014, 0.66, x + 0.014, 0.74) for x in (0.40, 0.60)]), '#9aa4b2', bv=0.004, sh=0.2)
    S(cv, rrect(0.30, 0.54, 0.70, 0.68, 0.02), vgrad('#ffffff', '#c0c8d4', 0.54, 0.68), bv=0.02, gl=0.6, sh=0.45)
    S(cv, union(ell(0.36, 0.54, 0.08, 0.14) * band(-9, 0.56), rect(0.28, 0.40, 0.36, 0.56)), '#f4f6fa', bv=0.02, gl=0.6, sh=0.35)   # the hood
    D(cv, rect(0.30, 0.60, 0.70, 0.615), '#8ab8e8')
    D(cv, ell(0.42, 0.535, 0.035, 0.03), SKINS[0])
    D(cv, ell(0.56, 0.545, 0.12, 0.025), '#cfe4f8')


@fam('family', 10, FAMILY_FIELD)
def hz_civic_generational_kinship(cv):
    porthole(cv, top='#10163a', n=40)
    ang = 22
    m = rot(union(rect(0.16, 0.40, 0.84, 0.60), ell(0.16, 0.50, 0.04, 0.10), ell(0.84, 0.50, 0.04, 0.10)), ang, 0.5, 0.5)
    S(cv, m, vgrad('#e8ecf2', '#6a7480', 0.38, 0.62), bv=0.04, gl=0.7, sh=0.45)
    cut = rot(rect(0.22, 0.43, 0.78, 0.57), ang, 0.5, 0.5)                                         # the hull cut away
    cv.over(vgrad('#1a2050', '#0a0e24', 0.4, 0.6), cut)
    br = [((0.24, 0.50), (0.76, 0.50))]
    for t in np.linspace(0.30, 0.70, 6):
        br += [((t, 0.50), (t + 0.06, 0.445)), ((t, 0.50), (t + 0.06, 0.555))]
    tm = rot(lines(br, mw(0.014, 0.006)), ang, 0.5, 0.5) * cut
    cv.glow(tm, '#ffd060', 0.03, 0.9)
    cv.over('#ffe08a', tm)
    cv.over('#fff2c0', rot(ells([(t + 0.06, 0.445 + 0.11 * (i % 2), 0.012, 0.012) for i, t in enumerate(np.repeat(np.linspace(0.30, 0.70, 6), 2))]), ang, 0.5, 0.5) * cut)
    D(cv, rot(union(*[rect(x - 0.008, 0.40, x + 0.008, 0.60) for x in (0.20, 0.80)]), ang, 0.5, 0.5), '#c8a050')
    cv.glow(rot(ell(0.86, 0.50, 0.03, 0.05), ang, 0.5, 0.5), '#8ad8ff', 0.04, 0.7)


if __name__ == '__main__':
    run('icons_r11_ia', ICONS, 'r11_ia', procs=4)
