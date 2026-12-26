"""Round 11 "Grandeur" - batch UB: 21 unit buttons, Ancient to Medieval (painter r11-art-u1).

    python icons_r11_ub.py [ids] [--procs 4]     -> art/out/r11_ub/icon, big, sheets, lint

The first part of this file is a small library of unit gear that the kit lacks and that UC / UM import from here
(candidates for r11kit): `hat()` (27 more headgear kinds: wolf pelt, galea, crested, horned, nasal, pointed, great
helm, bearskin, lobster pot, fur cap, feathered cap, bonnet, slouch, campaign, forage cap, fez, brodie, adrian,
straw, bowler, broad hat, flying helmet, veil, wig, leather cap, shako, coif), shields (`round_shield`, `scutum`,
`kite`), arms drawn plainly (`javelin`, `axe`, `club`, `bow`, `gun`, `knife`, `standard`), poses for `person()`
(`POSE_*`; the kit's person() needs wang= with a dict pose - see KIT NOTE), `cattle`, `pigeon`, `falcon`.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import HLEGS

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)

# KIT NOTE: r11kit.person() raises TypeError for a dict pose unless wang= is given ({...}.get(pose) on a dict).
POSE_THROW = dict(h=(0.03, 0.92), n=(0.01, 0.80), p=(-0.01, 0.46), l1=[(0.12, 0.25), (0.20, 0.0)], l2=[(-0.08, 0.23), (-0.17, 0.0)],
                  a1=[(-0.12, 0.84), (-0.06, 0.99)], a2=[(0.13, 0.72), (0.24, 0.76)])
POSE_POINT = dict(h=(0.02, 0.92), n=(0.01, 0.80), p=(0.0, 0.46), l1=[(0.06, 0.24), (0.08, 0.0)], l2=[(-0.04, 0.24), (-0.07, 0.0)],
                  a1=[(0.14, 0.76), (0.28, 0.84)], a2=[(-0.06, 0.62), (-0.08, 0.48)])
POSE_RIDE_POINT = dict(h=(0.03, 0.92), n=(0.0, 0.80), p=(0.0, 0.44), l1=[(0.16, 0.30), (0.12, 0.02)],
                       a1=[(0.14, 0.74), (0.30, 0.84)], a2=[(-0.08, 0.62), (0.04, 0.56)])
POSE_RIDE_DRAW = dict(h=(0.04, 0.92), n=(0.01, 0.80), p=(0.0, 0.44), l1=[(0.16, 0.30), (0.12, 0.02)],
                      a1=[(-0.06, 0.76), (0.04, 0.82)], a2=[(0.16, 0.78), (0.32, 0.80)])
POSE_KNEEL = dict(h=(0.08, 0.72), n=(0.05, 0.61), p=(0.0, 0.30), l1=[(0.16, 0.30), (0.18, 0.0)], l2=[(-0.04, 0.05), (-0.20, 0.02)],
                  a1=[(0.14, 0.46), (0.22, 0.38)], a2=[(0.12, 0.50), (0.20, 0.42)])
POSE_BEND = dict(h=(0.14, 0.82), n=(0.10, 0.72), p=(0.0, 0.44), l1=[(0.05, 0.22), (0.07, 0.0)], l2=[(-0.04, 0.22), (-0.07, 0.0)],
                 a1=[(0.18, 0.56), (0.26, 0.46)], a2=[(0.14, 0.58), (0.20, 0.50)])
POSE_ARMS_UP = dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.05, 0.24), (0.08, 0.0)], l2=[(-0.05, 0.24), (-0.08, 0.0)],
                    a1=[(0.12, 0.90), (0.18, 1.04)], a2=[(-0.10, 0.90), (-0.16, 1.04)])
POSE_CRADLE = dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.03, 0.24), (0.05, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                   a1=[(0.06, 0.60), (0.16, 0.66)], a2=[(0.08, 0.64), (0.14, 0.70)])
POSE_GLOVE = dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.05, 0.24), (0.07, 0.0)], l2=[(-0.04, 0.24), (-0.07, 0.0)],
                  a1=[(0.10, 0.62), (0.22, 0.72)], a2=[(-0.06, 0.62), (-0.08, 0.48)])
POSE_HAUL = dict(h=(0.12, 0.84), n=(0.08, 0.73), p=(-0.04, 0.42), l1=[(0.12, 0.24), (0.22, 0.0)], l2=[(-0.10, 0.20), (-0.20, 0.0)],
                 a1=[(0.10, 0.66), (0.02, 0.76)], a2=[(0.06, 0.66), (-0.02, 0.74)])
POSE_HOLD2 = dict(h=(0.02, 0.92), n=(0.01, 0.80), p=(0.0, 0.46), l1=[(0.07, 0.24), (0.11, 0.0)], l2=[(-0.05, 0.24), (-0.09, 0.0)],
                  a1=[(0.12, 0.62), (0.18, 0.70)], a2=[(0.10, 0.64), (0.10, 0.54)])
POSE_KNEEL_AIM = dict(h=(0.05, 0.70), n=(0.03, 0.59), p=(0.0, 0.30), l1=[(0.16, 0.28), (0.18, 0.0)], l2=[(-0.04, 0.04), (-0.20, 0.02)],
                      a1=[(0.10, 0.52), (0.22, 0.58)], a2=[(0.14, 0.50), (0.12, 0.58)])


def body_pt(P, s, d, x, y):
    """A point in body units of a figure whose feet are under its pelvis (approximation from P['p'])."""
    px, py = P['p']
    return (px + d * x * s, py - (y - 0.46) * s)


# ------------------------------------------------------------------------------------------------- headgear
def hat(cv, kind, P, s, d=1, col=None, col2=None):
    """More headgear for the kit figure: call after person(..., head='none')."""
    hx, hy = P['h']
    rx, ry = s * 0.072, s * 0.082
    b = rx * 0.4
    if kind == 'wolf':                     # a wolf pelt over the helmet: muzzle over the brow, ears, pelt down the back
        fur = col or '#7a5a3a'
        S(cv, poly([(hx - d * rx * 0.6, hy - ry * 0.8), (hx - d * rx * 2.4, hy + ry * 2.8), (hx - d * rx * 0.9, hy + ry * 2.9), (hx + d * rx * 0.2, hy + ry * 0.2)]), darken(fur, 0.12), bv=b, gl=0.2, sh=0.15)
        S(cv, ell(hx - d * rx * 0.1, hy - ry * 0.45, rx * 1.2, ry * 0.85) * band(-9, hy - ry * 0.0), fur, bv=b, gl=0.25, sh=0)
        S(cv, ell(hx + d * rx * 0.95, hy - ry * 0.62, rx * 0.8, ry * 0.36), lighten(fur, 0.08), bv=b * 0.6, gl=0.3, sh=0)
        S(cv, union(poly([(hx - d * rx * 0.7, hy - ry * 1.0), (hx - d * rx * 0.5, hy - ry * 1.75), (hx - d * rx * 0.05, hy - ry * 1.15)]),
                    poly([(hx + d * rx * 0.0, hy - ry * 1.1), (hx + d * rx * 0.25, hy - ry * 1.8), (hx + d * rx * 0.55, hy - ry * 1.1)])), darken(fur, 0.05), bv=b * 0.4, gl=0.2, sh=0)
        D(cv, ell(hx + d * rx * 0.75, hy - ry * 0.85, rx * 0.14), '#1a1008')
        D(cv, ell(hx + d * rx * 1.72, hy - ry * 0.62, rx * 0.16), '#1a1008')
    elif kind == 'galea':                  # Roman bronze helmet: bowl, neck guard, cheek piece, crest knob
        m = col or '#c8963a'
        S(cv, union(ell(hx, hy - ry * 0.3, rx * 1.12, ry * 0.95) * band(-9, hy - ry * 0.1),
                    poly([(hx - d * rx * 0.6, hy - ry * 0.2), (hx - d * rx * 1.7, hy + ry * 0.25), (hx - d * rx * 1.5, hy + ry * 0.45), (hx - d * rx * 0.6, hy + ry * 0.2)]),
                    poly([(hx + d * rx * 0.1, hy - ry * 0.15), (hx + d * rx * 0.9, hy - ry * 0.1), (hx + d * rx * 0.6, hy + ry * 0.8), (hx + d * rx * 0.1, hy + ry * 0.6)])), m, bv=b, gl=0.8, sh=0)
        S(cv, ell(hx, hy - ry * 1.25, rx * 0.25, ry * 0.18), m, bv=b * 0.5, gl=0.8, sh=0)
    elif kind == 'crested':                # hoplite helmet with a transverse horse-hair crest
        m = col or '#c8963a'
        S(cv, union(ell(hx, hy - ry * 0.2, rx * 1.15, ry * 1.05) * band(-9, hy + ry * 0.8)), m, bv=b, gl=0.8, sh=0)
        D(cv, rect(hx + d * rx * 0.25 - (rx * 0.9 if d < 0 else 0), hy - ry * 0.25, hx + d * rx * 0.25 + (rx * 0.9 if d > 0 else 0), hy - ry * 0.05), '#1a1008')
        S(cv, union(ell(hx - d * rx * 0.1, hy - ry * 1.35, rx * 1.35, ry * 0.42), rect(hx - rx * 0.15, hy - ry * 1.3, hx + rx * 0.15, hy - ry * 0.9)), col2 or '#c8281e', bv=b * 0.6, gl=0.3, sh=0)
    elif kind == 'horned':                 # Sherden: bowl with two horns and a small disc on a stalk
        m = col or '#c8963a'
        for k in (-1, 1):
            S(cv, line([(hx + k * rx * 0.8, hy - ry * 0.7), (hx + k * rx * 1.7, hy - ry * 1.0), (hx + k * rx * 2.0, hy - ry * 1.7)], rx * 0.38), '#efe6d0', bv=b * 0.4, gl=0.5, sh=0)
        S(cv, ell(hx, hy - ry * 0.3, rx * 1.12, ry * 0.95) * band(-9, hy - ry * 0.05), m, bv=b, gl=0.8, sh=0)
        S(cv, union(rect(hx - rx * 0.1, hy - ry * 1.9, hx + rx * 0.1, hy - ry * 1.1), ell(hx, hy - ry * 2.05, rx * 0.42)), m, bv=b * 0.5, gl=0.8, sh=0)
    elif kind in ('nasal', 'pointed'):     # conical helmet with nasal bar / tall pointed (Turkic) helmet with aventail
        m = col or '#a0a8b0'
        tip = 1.55 if kind == 'nasal' else 2.1
        S(cv, poly([(hx - rx * 1.1, hy - ry * 0.15), (hx - rx * 0.8, hy - ry * 0.9), (hx, hy - ry * tip), (hx + rx * 0.8, hy - ry * 0.9), (hx + rx * 1.1, hy - ry * 0.15)]), m, bv=b, gl=0.8, sh=0)
        if kind == 'nasal':
            D(cv, rect(hx + d * rx * 0.6 - rx * 0.12, hy - ry * 0.2, hx + d * rx * 0.6 + rx * 0.12, hy + ry * 0.45), m)
        else:
            S(cv, poly([(hx - d * rx * 1.1, hy - ry * 0.2), (hx - d * rx * 1.3, hy + ry * 0.9), (hx - d * rx * 0.2, hy + ry * 0.7)]), col2 or '#7a7e86', bv=b * 0.5, gl=0.5, sh=0)
    elif kind == 'great_helm':
        m = col or '#b8bec6'
        S(cv, rrect(hx - rx * 1.15, hy - ry * 1.15, hx + rx * 1.15, hy + ry * 0.9, rx * 0.3), m, bv=b, gl=0.8, sh=0)
        D(cv, rect(hx + d * rx * 0.1 - (rx * 1.05 if d < 0 else 0), hy - ry * 0.35, hx + d * rx * 0.1 + (rx * 1.05 if d > 0 else 0), hy - ry * 0.18), '#141414')
        D(cv, rect(hx - rx * 0.1 + d * rx * 0.7, hy - ry * 0.1, hx + rx * 0.1 + d * rx * 0.7, hy + ry * 0.7), darken(m, 0.25))
    elif kind == 'bearskin':
        S(cv, union(rrect(hx - rx * 1.2, hy - ry * 2.7, hx + rx * 1.2, hy - ry * 0.1, rx * 0.9)), col or '#14141a', bv=b, gl=0.25, sh=0)
        cv.mul(lines([((hx - rx * 0.8 + i * rx * 0.4, hy - ry * 2.5), (hx - rx * 0.9 + i * rx * 0.45, hy - ry * 0.3)) for i in range(5)], mw(0.006, 0.0025)), 0.3)
        if col2:
            S(cv, line([(hx - d * rx * 0.9, hy - ry * 2.2), (hx - d * rx * 1.0, hy - ry * 0.8)], rx * 0.3), col2, bv=b * 0.3, gl=0.4, sh=0)
    elif kind == 'shako':
        S(cv, poly([(hx - rx * 0.95, hy - ry * 0.25), (hx - rx * 1.1, hy - ry * 2.0), (hx + rx * 1.1, hy - ry * 2.0), (hx + rx * 0.95, hy - ry * 0.25)]), col or '#1a1a20', bv=b * 0.6, gl=0.4, sh=0)
        S(cv, ell(hx + d * rx * 0.9, hy - ry * 0.3, rx * 0.7, ry * 0.14), '#101010', bv=b * 0.3, sh=0)
        if col2:
            S(cv, ell(hx, hy - ry * 2.3, rx * 0.3, ry * 0.4), col2, bv=b * 0.3, gl=0.4, sh=0)
    elif kind == 'lobster':                # English Civil War pot: bowl, peak with bars, lobster-tail neck guard
        m = col or '#8a9098'
        S(cv, union(ell(hx, hy - ry * 0.4, rx * 1.1, ry * 0.9) * band(-9, hy - ry * 0.2),
                    poly([(hx - d * rx * 0.7, hy - ry * 0.4), (hx - d * rx * 1.7, hy + ry * 0.7), (hx - d * rx * 0.9, hy + ry * 0.8), (hx - d * rx * 0.3, hy - ry * 0.2)]),
                    ell(hx + d * rx * 0.9, hy - ry * 0.35, rx * 0.8, ry * 0.16)), m, bv=b, gl=0.8, sh=0)
        D(cv, rect(hx + d * rx * 0.9 - rx * 0.08, hy - ry * 0.3, hx + d * rx * 0.9 + rx * 0.08, hy + ry * 0.6), darken(m, 0.2))
    elif kind == 'fur_cap':                # streltsy: tall coloured cap with a fur band
        S(cv, ell(hx, hy - ry * 0.95, rx * 1.05, ry * 1.0) * band(-9, hy - ry * 0.4), col or '#c8281e', bv=b, gl=0.3, sh=0)
        S(cv, rrect(hx - rx * 1.2, hy - ry * 0.8, hx + rx * 1.2, hy - ry * 0.25, ry * 0.25), col2 or '#5a3a22', bv=b, gl=0.15, sh=0)
    elif kind == 'feather_cap':            # flat black cap with a feather
        S(cv, ell(hx - d * rx * 0.1, hy - ry * 0.7, rx * 1.4, ry * 0.45), col or '#16161a', bv=b, gl=0.3, sh=0)
        S(cv, taper([(hx - d * rx * 0.4, hy - ry * 0.9), (hx - d * rx * 1.6, hy - ry * 1.9), (hx - d * rx * 2.4, hy - ry * 1.7)], rx * 0.5, rx * 0.2), col2 or '#2a2a30', bv=b * 0.3, gl=0.4, sh=0)
    elif kind == 'bonnet':                 # Scotch bonnet
        S(cv, ell(hx - d * rx * 0.1, hy - ry * 0.68, rx * 1.35, ry * 0.42), col or '#1e3a5a', bv=b, gl=0.3, sh=0)
        S(cv, ell(hx, hy - ry * 1.08, rx * 0.25), '#c8281e', bv=b * 0.3, gl=0.3, sh=0)
    elif kind in ('slouch', 'campaign', 'broad'):
        c_ = col or {'slouch': '#6a5a3a', 'campaign': '#8a6a3a', 'broad': '#1a1a1a'}[kind]
        w = {'slouch': 2.0, 'campaign': 2.1, 'broad': 2.3}[kind]
        S(cv, ell(hx, hy - ry * 0.45, rx * w, ry * 0.22), darken(c_, 0.1), bv=b * 0.4, gl=0.3, sh=0)
        if kind == 'campaign':
            S(cv, poly([(hx - rx * 0.85, hy - ry * 0.45), (hx - rx * 0.55, hy - ry * 1.4), (hx, hy - ry * 1.7), (hx + rx * 0.55, hy - ry * 1.4), (hx + rx * 0.85, hy - ry * 0.45)]), c_, bv=b, gl=0.3, sh=0)
        else:
            S(cv, ell(hx, hy - ry * 0.75, rx * 0.95, ry * 0.75) * band(-9, hy - ry * 0.45), c_, bv=b, gl=0.3, sh=0)
        if kind == 'slouch' and col2:
            S(cv, poly([(hx - d * rx * 0.4, hy - ry * 0.5), (hx - d * rx * 1.9, hy - ry * 0.5), (hx - d * rx * 1.6, hy - ry * 1.5)]), darken(c_, 0.05), bv=b * 0.4, gl=0.3, sh=0)
    elif kind == 'forage':                 # forage cap with the top sloping forward
        S(cv, union(poly([(hx - rx * 0.95, hy - ry * 0.35), (hx - rx * 0.95, hy - ry * 1.0), (hx + d * rx * 1.25, hy - ry * 1.35), (hx + rx * 0.95, hy - ry * 0.35)]),
                    ell(hx + d * rx * 0.9, hy - ry * 0.35, rx * 0.65, ry * 0.13)), col or '#1e2a4a', bv=b * 0.6, gl=0.3, sh=0)
    elif kind == 'fez':                    # zouave chechia with a tassel
        S(cv, poly([(hx - rx * 0.95, hy - ry * 0.3), (hx - rx * 0.8, hy - ry * 1.3), (hx + rx * 0.8, hy - ry * 1.3), (hx + rx * 0.95, hy - ry * 0.3)]), col or '#c8201e', bv=b * 0.6, gl=0.4, sh=0)
        S(cv, line([(hx, hy - ry * 1.3), (hx - d * rx * 0.9, hy - ry * 1.1), (hx - d * rx * 1.1, hy - ry * 0.5)], rx * 0.28), col2 or '#2a3a8a', bv=b * 0.3, gl=0.4, sh=0)
    elif kind in ('brodie', 'adrian'):
        m = col or ('#5a6048' if kind == 'brodie' else '#6a7a9a')
        if kind == 'brodie':
            S(cv, union(ell(hx, hy - ry * 0.5, rx * 1.85, ry * 0.25), ell(hx, hy - ry * 0.65, rx * 1.05, ry * 0.65) * band(-9, hy - ry * 0.5)), m, bv=b, gl=0.6, sh=0)
        else:
            S(cv, union(ell(hx, hy - ry * 0.45, rx * 1.5, ry * 0.2), ell(hx, hy - ry * 0.6, rx * 1.05, ry * 0.85) * band(-9, hy - ry * 0.45)), m, bv=b, gl=0.6, sh=0)
            S(cv, ell(hx, hy - ry * 1.42, rx * 0.65, ry * 0.18), lighten(m, 0.1), bv=b * 0.3, gl=0.6, sh=0)
    elif kind == 'straw':                  # sailor's straw hat
        S(cv, ell(hx, hy - ry * 0.55, rx * 1.75, ry * 0.2), col or '#f0e6c0', bv=b * 0.4, gl=0.4, sh=0)
        S(cv, rect(hx - rx * 0.9, hy - ry * 1.15, hx + rx * 0.9, hy - ry * 0.55), col or '#f0e6c0', bv=b * 0.4, gl=0.4, sh=0)
        D(cv, rect(hx - rx * 0.9, hy - ry * 0.75, hx + rx * 0.9, hy - ry * 0.6), col2 or '#1a1a2a')
    elif kind == 'bowler':
        S(cv, union(ell(hx, hy - ry * 0.45, rx * 1.4, ry * 0.18), ell(hx, hy - ry * 0.75, rx * 0.95, ry * 0.75) * band(-9, hy - ry * 0.45)), col or '#1a1a1c', bv=b, gl=0.4, sh=0)
    elif kind == 'flying':                 # leather flying helmet with goggles on the brow
        S(cv, ell(hx - d * rx * 0.1, hy - ry * 0.1, rx * 1.15, ry * 1.1) * (1 - ell(hx + d * rx * 0.55, hy + ry * 0.25, rx * 0.6, ry * 0.65)), col or '#5a3a22', bv=b, gl=0.4, sh=0)
        S(cv, ell(hx + d * rx * 0.5, hy - ry * 0.75, rx * 0.4, ry * 0.25), '#9ac8e0', bv=b * 0.4, gl=0.9, sh=0)
    elif kind == 'veil':                   # tagelmust: wrapped head and face veil
        c_ = col or '#2a2a6a'
        S(cv, union(ell(hx, hy - ry * 0.55, rx * 1.15, ry * 0.8), ell(hx + d * rx * 0.2, hy + ry * 0.35, rx * 1.0, ry * 0.55)), c_, bv=b, gl=0.3, sh=0)
        D(cv, rect(hx + d * rx * 0.1 - (rx * 0.9 if d < 0 else 0), hy - ry * 0.25, hx + d * rx * 0.1 + (rx * 0.9 if d > 0 else 0), hy - ry * 0.02), SKINS[3])
    elif kind == 'wig':                    # Egyptian black wig with a band
        S(cv, union(ell(hx - d * rx * 0.2, hy - ry * 0.3, rx * 1.2, ry * 0.85) * band(-9, hy), rect(hx - d * rx * 1.25 - rx * 0.2 * (d < 0), hy - ry * 0.3, hx - d * rx * 0.2, hy + ry * 1.2)),
          col or '#141012', bv=b, gl=0.3, sh=0)
        D(cv, rect(hx - rx * 1.2, hy - ry * 0.55, hx + rx * 1.0, hy - ry * 0.4), col2 or '#e8c040')
    elif kind == 'leather_cap':
        S(cv, ell(hx, hy - ry * 0.4, rx * 1.1, ry * 0.85) * band(-9, hy - ry * 0.15), col or '#7a5030', bv=b, gl=0.35, sh=0)
    elif kind == 'coif':
        S(cv, ell(hx - d * rx * 0.2, hy - ry * 0.05, rx * 1.3, ry * 1.25) * (1 - ell(hx + d * rx * 0.5, hy + ry * 0.15, rx * 0.65, ry * 0.7)), col or '#8a9098', bv=b, gl=0.5, sh=0)
    else:
        headgear(cv, kind, hx, hy, s, d, col)


# ------------------------------------------------------------------------------------------------- shields
def round_shield(cv, x, y, r, col='#c8963a', rim=None, boss=True, bosses=0, emblem=None):
    S(cv, ell(x, y, r), rgrad(x - r * 0.35, y - r * 0.4, r * 1.6, lighten(col, 0.3), darken(col, 0.3)), bv=r * 0.25, gl=0.7, sh=0.4)
    if rim is not None:
        S(cv, ring(x, y, r, r, r * 0.14), rim, bv=r * 0.05, gl=0.7, sh=0)
    for i in range(bosses):
        a = 2 * math.pi * i / bosses
        D(cv, ell(x + r * 0.7 * math.cos(a), y + r * 0.7 * math.sin(a), r * 0.08), lighten(col, 0.4))
    if emblem:
        emblem(x, y, r)
    if boss:
        S(cv, ell(x, y, r * 0.22), lighten(col, 0.2), bv=r * 0.1, gl=0.9, sh=0.2)


def scutum(cv, x, y, w, h, col='#a8281e', trim=GOLD, d=1, charge=None):
    """The curved rectangular Roman shield, seen from the front-side (curve shown by shading)."""
    m = rrect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, w * 0.12)
    S(cv, m, hgrad(lighten(col, 0.25) if d > 0 else darken(col, 0.35), darken(col, 0.35) if d > 0 else lighten(col, 0.25), x - w / 2, x + w / 2), bv=w * 0.18, gl=0.5, sh=0.45)
    S(cv, sub(m, rrect(x - w / 2 + w * 0.08, y - h / 2 + w * 0.08, x + w / 2 - w * 0.08, y + h / 2 - w * 0.08, w * 0.08)), trim, bv=w * 0.04, gl=0.7, sh=0)
    S(cv, union(rect(x - w * 0.06, y - h / 2 + w * 0.08, x + w * 0.06, y + h / 2 - w * 0.08)), darken(trim, 0.1), bv=w * 0.03, gl=0.6, sh=0)
    if charge:
        charge(x, y, w, h)
    S(cv, ell(x, y, w * 0.2, w * 0.18), lighten(trim, 0.15), bv=w * 0.06, gl=0.9, sh=0.2)


def kite(cv, x, y, w, h, col='#2a4a3a', rim='#c8ccd2'):
    m = poly([(x - w / 2, y - h * 0.38)] + bez((x - w / 2, y - h * 0.38), (x, y - h * 0.55), (x + w / 2, y - h * 0.38), 10) +
             bez((x + w / 2, y - h * 0.38), (x + w * 0.45, y + h * 0.1), (x, y + h / 2), 10) + bez((x, y + h / 2), (x - w * 0.45, y + h * 0.1), (x - w / 2, y - h * 0.38), 10))
    S(cv, m, rim, bv=w * 0.1, gl=0.6, sh=0.4)
    S(cv, blur(ndi.grey_erosion(m, size=(int(w * 0.12 * U) + 1,) * 2), 0.002), vgrad(lighten(col, 0.2), darken(col, 0.25), y - h / 2, y + h / 2), bv=w * 0.08, gl=0.4, sh=0, ol=0.3)


# ------------------------------------------------------------------------------------------------- arms (drawn plainly)
def along(p0, p1, t):
    return (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t)


def javelin(cv, butt, tip, w=0.012, head='#c8ccd2', shaft='#8a6a3a'):
    thin(cv, line([butt, along(butt, tip, 0.88)], mw(w, w * 0.4)), shaft, sh=0.25)
    ux, uy = tip[0] - butt[0], tip[1] - butt[1]
    L = math.hypot(ux, uy)
    nx, ny = -uy / L, ux / L
    a = along(butt, tip, 0.86)
    S(cv, poly([tip, (a[0] + nx * w * 1.4, a[1] + ny * w * 1.4), (a[0] - nx * w * 1.4, a[1] - ny * w * 1.4)]), head, bv=0.004, gl=0.8, sh=0.2)


def pole_head(cv, butt, tip, kind, w=0.016, shaft='#7a5a34', head='#c8ccd2'):
    """A pole weapon from butt to tip with an axe / berdiche / knife / pike head."""
    thin(cv, line([butt, tip], mw(w, w * 0.4)), shaft, sh=0.3)
    ux, uy = tip[0] - butt[0], tip[1] - butt[1]
    L = math.hypot(ux, uy)
    ux, uy = ux / L, uy / L
    nx, ny = -uy, ux

    def P(t, o):        # t along from the tip back, o sideways
        return (tip[0] - ux * t + nx * o, tip[1] - uy * t + ny * o)
    if kind == 'axe':      # broad bearded axe head
        S(cv, poly([P(0.02, 0.0), P(0.02, -0.05), P(-0.02, -0.11), P(0.12, -0.12), P(0.08, -0.04), P(0.09, 0.0)]), head, bv=0.008, gl=0.8, sh=0.3)
    elif kind == 'berdiche':
        S(cv, poly([P(-0.02, -0.01), P(0.06, -0.08), P(0.20, -0.08), P(0.26, -0.01), P(0.22, -0.01), P(0.10, -0.03)]), head, bv=0.006, gl=0.8, sh=0.3)
    elif kind == 'pike':
        S(cv, poly([P(-0.04, 0), P(0.04, 0.018), P(0.06, 0), P(0.04, -0.018)]), head, bv=0.004, gl=0.8, sh=0.2)
    elif kind == 'bayonet':
        S(cv, poly([P(-0.10, 0.0), P(0.0, 0.008), P(0.0, -0.008)]), head, bv=0.003, gl=0.8, sh=0.2)


def club(cv, p0, p1, w0=0.022, w1=0.05, col='#7a5030'):
    S(cv, taper([p0, p1], w0, w1), vgrad(lighten(col, 0.15), darken(col, 0.25), min(p0[1], p1[1]), max(p0[1], p1[1])), bv=0.01, gl=0.4, sh=0.35)
    for t in (0.55, 0.72, 0.88):
        q = along(p0, p1, t)
        D(cv, ell(q[0], q[1], w1 * 0.35), darken(col, 0.3))


def bow(cv, grip, h, d=1, string_to=None, col='#4a2a12', w=0.016):
    """A recurved bow held upright at grip; the string runs to string_to (drawn) or straight (braced)."""
    gx, gy = grip
    top, bot = (gx + d * h * 0.06, gy - h / 2), (gx + d * h * 0.06, gy + h / 2)
    pts = [top] + bez((gx - d * h * 0.06, gy - h * 0.40), (gx + d * h * 0.10, gy - h * 0.12), (gx, gy), 8) + bez((gx, gy), (gx + d * h * 0.10, gy + h * 0.12), (gx - d * h * 0.06, gy + h * 0.40), 8) + [bot]
    sp = string_to or (gx - d * h * 0.04, gy)
    thin(cv, lines([(top, sp), (bot, sp)], mw(0.005, 0.002)), '#f4ecd8', sh=0, ol=0.2)
    S(cv, taper(pts, w, w), col, bv=0.004, gl=0.5, sh=0.3)


def gun(cv, butt, muzzle, w=0.05, stock='#7a4a24', metal='#3a3a40', lock=None):
    st = along(butt, muzzle, 0.34)
    S(cv, taper([butt, st], w * 1.3, w * 0.7), stock, bv=0.008, gl=0.35, sh=0.35)
    S(cv, taper([st, muzzle], w * 0.5, w * 0.38), metal, bv=0.005, gl=0.7, sh=0.35)
    if lock:
        q = along(butt, muzzle, 0.36)
        D(cv, ell(q[0], q[1], w * 0.45), lock)


def knife(cv, grip, ang, s, blade='#d8dce2'):
    sword(cv, grip[0] + math.sin(math.radians(ang)) * s * 0.18, grip[1] - math.cos(math.radians(ang)) * s * 0.18, s, ang=-ang, blade=blade, hilt='#5a3a22')


def standard(cv, base, top, s, kind='eagle', col=GOLD):
    """A military standard on a pole (no flag): kind eagle | disc."""
    thin(cv, line([base, top], mw(0.014, 0.006)), '#6a4a2a', sh=0.3)
    x, y = top
    if kind == 'eagle':
        S(cv, union(ell(x, y - s * 0.05, s * 0.06, s * 0.09), poly([(x - s * 0.04, y - s * 0.08), (x - s * 0.22, y - s * 0.26), (x - s * 0.16, y - s * 0.02)]),
                    poly([(x + s * 0.04, y - s * 0.08), (x + s * 0.22, y - s * 0.26), (x + s * 0.16, y - s * 0.02)]), rect(x - s * 0.1, y + s * 0.02, x + s * 0.1, y + s * 0.06)),
          col, bv=0.006, gl=0.85, sh=0.35)
    else:
        S(cv, ell(x, y, s * 0.12), col, bv=0.008, gl=0.85, sh=0.35)


# ------------------------------------------------------------------------------------------------- animals
def cattle(cv, cx, base, u, d=1, col='#7a4a2a'):
    """A long-horned cow in side view, head low (u = body length)."""
    for k, dk in ((0.26, 0.35), (-0.30, 0.35), (0.20, 0), (-0.36, 0)):
        thin(cv, line([(cx + d * k * u, base - u * 0.30), (cx + d * (k + 0.03) * u, base)], u * 0.075), darken(col, dk), sh=0.1)
    body = union(ell(cx - d * u * 0.05, base - u * 0.42, u * 0.42, u * 0.17), ell(cx + d * u * 0.22, base - u * 0.46, u * 0.18, u * 0.18),
                 poly([(cx + d * u * 0.34, base - u * 0.58), (cx + d * u * 0.56, base - u * 0.46), (cx + d * u * 0.60, base - u * 0.30), (cx + d * u * 0.46, base - u * 0.32), (cx + d * u * 0.30, base - u * 0.36)]))
    S(cv, body, vgrad(lighten(col, 0.15), darken(col, 0.3), base - u * 0.62, base - u * 0.25), bv=0.012, gl=0.35, sh=0.35)
    D(cv, ell(cx + d * u * 0.58, base - u * 0.31, u * 0.05, u * 0.04), '#d8b8a0')
    S(cv, line([(cx + d * u * 0.36, base - u * 0.52), (cx + d * u * 0.20, base - u * 0.66), (cx + d * u * 0.12, base - u * 0.62)], u * 0.035), '#ece4d0', bv=0.004, gl=0.5, sh=0.1)
    S(cv, line([(cx + d * u * 0.44, base - u * 0.54), (cx + d * u * 0.52, base - u * 0.72), (cx + d * u * 0.62, base - u * 0.74)], u * 0.035), '#ece4d0', bv=0.004, gl=0.5, sh=0.1)
    D(cv, ell(cx + d * u * 0.46, base - u * 0.44, u * 0.02), '#101010')
    thin(cv, line([(cx - d * u * 0.46, base - u * 0.50), (cx - d * u * 0.52, base - u * 0.22)], u * 0.03), darken(col, 0.3), sh=0)


def bird(cv, x, y, s, col='#5a5a60', d=1, up=True):
    """A bird in flight (seen from the side, wings up or down)."""
    w = s * (0.5 if up else 0.5)
    m = union(ell(x, y, s * 0.18, s * 0.07), ell(x + d * s * 0.17, y - s * 0.03, s * 0.06),
              poly([(x - s * 0.05, y), (x + d * s * 0.05, y), (x - d * s * 0.15, y - (w if up else -w)), (x - d * s * 0.30, y - (w * 0.8 if up else -w * 0.8))]))
    S(cv, m, col, bv=0.004, gl=0.3, sh=0.2)


def falcon(cv, x, y, s, col='#7a7a80', breast='#e8e0d0', d=1, hood=None):
    """A falcon perched upright on a glove at (x, y), height s."""
    S(cv, union(ell(x, y - s * 0.42, s * 0.20, s * 0.34), poly([(x - d * s * 0.12, y - s * 0.2), (x - d * s * 0.28, y + s * 0.15), (x - d * s * 0.06, y)])), col, bv=0.01, gl=0.4, sh=0.35)
    D(cv, ell(x + d * s * 0.06, y - s * 0.38, s * 0.11, s * 0.22), breast)
    S(cv, ell(x + d * s * 0.04, y - s * 0.80, s * 0.12), hood or darken(col, 0.2), bv=0.006, gl=0.5, sh=0.2)
    S(cv, poly([(x + d * s * 0.14, y - s * 0.82), (x + d * s * 0.22, y - s * 0.78), (x + d * s * 0.14, y - s * 0.74)]), '#e8c040', bv=0.003, sh=0)
    if not hood:
        D(cv, ell(x + d * s * 0.08, y - s * 0.83, s * 0.025), '#101010')


# ================================================================================================= UB scenes
@unit('desert', 'ancient', tod='noon')
def hz_corvee_labourers(cv):
    K.pyramid(cv, 0.72, 0.70, 0.56, 0.40, col='#e0c080', steps=6, apex_shift=0.0)
    cv.over('#e8d0a0', band(0.0, 0.72) * 0.25)
    S(cv, union(rect(0.50, 0.66, 0.92, 0.80)), vgrad('#e8d4a8', '#a88a5a', 0.66, 0.80), bv=0.012, gl=0.2, sh=0.4)
    S(cv, poly([(0.46, 0.80), (0.94, 0.80), (0.92, 0.84), (0.48, 0.84)]), '#7a5030', bv=0.006, gl=0.3, sh=0.4)
    S(cv, poly([(0.44, 0.78), (0.48, 0.80), (0.48, 0.84), (0.44, 0.83)]), '#7a5030', bv=0.004, sh=0.2)
    pts = []
    for i, x in enumerate((0.12, 0.27)):
        P = person(cv, x, 0.93 - 0.01 * i, 0.48, d=-1, pose=POSE_HAUL, wang=80, coat=SKINS[3], legs=SKINS[3], skin=SKINS[3], head='hair')
        px, py = P['p']
        D(cv, poly([(px - 0.04, py - 0.03), (px + 0.04, py - 0.03), (px + 0.05, py + 0.05), (px - 0.05, py + 0.05)]), '#f4f0e4')
        pts.append(P['a1'][1])
    thin(cv, line([pts[0], pts[1], (0.47, 0.80)], mw(0.012, 0.005)), '#c8a870', sh=0.2)
    person(cv, 0.62, 0.66, 0.30, d=-1, pose='raise', coat='#f2ece0', legs=SKINS[2], skin=SKINS[2], head='hair', weapon_='staff', wang=88)


@unit('country', 'classical', tod='day')
def hz_velites(cv):
    s = 0.72
    P = person(cv, 0.44, 0.93, s, d=1, pose=POSE_THROW, wang=90, coat='#ece4d0', legs=SKINS[2], skin=SKINS[2], head='none', belt='#7a5030')
    hat(cv, 'wolf', P, s, 1, col='#6a4a30')
    hx, hy = P['a1'][1]
    javelin(cv, (hx - 0.22, hy + 0.05), (hx + 0.46, hy - 0.12), w=0.011)
    sx, sy = P['a2'][1]
    round_shield(cv, sx + 0.01, sy + 0.05, 0.12, col='#8a6a3a', rim='#5a4028', boss=True)


@unit('town', 'classical', tod='day')
def hz_korynephoroi(cv):
    K.columns(cv, 0.52, 0.98, 0.34, 0.80, n=4, col='#f2eee4')
    S(cv, rect(0.48, 0.28, 1.02, 0.34), '#f2eee4', bv=0.008, sh=0.3)
    s = 0.74
    P = person(cv, 0.36, 0.93, s, d=1, pose='shoulder', coat='#f4f0e6', legs=SKINS[2], skin=SKINS[2], head='hair', belt='#a8281e')
    hx, hy = P['a1'][1]
    club(cv, (hx + 0.03, hy + 0.06), (hx - 0.20, hy - 0.30), 0.026, 0.07, col='#7a4a24')


@unit('country', 'classical', tod='day')
def hz_legionary(cv):
    s = 0.74
    P = person(cv, 0.40, 0.93, s, d=1, pose=POSE_THROW, wang=90, coat='#8a9098', legs=SKINS[2], skin=SKINS[2], head='none', belt='#5a3a1e')
    hat(cv, 'galea', P, s, 1)
    hx, hy = P['a1'][1]
    javelin(cv, (hx - 0.18, hy + 0.06), (hx + 0.44, hy - 0.10), w=0.014, head='#9aa0a8', shaft='#7a5a34')
    px, py = P['p']
    sword(cv, px - 0.05, py + 0.02, 0.18, ang=-150, blade='#c8ccd2', hilt='#c8963a')
    sx, sy = P['a2'][1]
    scutum(cv, sx + 0.04, sy + 0.08, 0.22, 0.40, col='#b02a20', trim='#e0b040', d=1)


@unit('country', 'medieval', tod='day', clouds=0.5)
def hz_huscarls(cv):
    s = 0.74
    px = 0.40

    kite(cv, 0.30, 0.56, 0.18, 0.34, col='#2a5a3a', rim='#c8ccd2')
    P = person(cv, px, 0.93, s, d=1, pose=POSE_HOLD2, wang=90, coat='#8a9098', legs='#3a4a3a', skin=SKINS[1], head='none', belt='#5a3a1e')
    hat(cv, 'nasal', P, s, 1)
    hx, hy = P['a1'][1]
    pole_head(cv, (hx - 0.05, hy + 0.28), (hx + 0.10, hy - 0.40), 'axe', w=0.02, shaft='#8a6238', head='#d8dce2')


@unit('mountain', 'medieval', tod='day')
def hz_almogavars(cv):
    for (x, y, r) in ((0.12, 0.86, 0.10), (0.86, 0.84, 0.12)):
        S(cv, poly([(x - r * 1.4, y + 0.04), (x - r * 0.5, y - r), (x + r * 0.6, y - r * 0.8), (x + r * 1.4, y + 0.04)]), '#8a7a62', bv=0.02, sh=0.3)
    s = 0.74
    P = person(cv, 0.44, 0.93, s, d=1, pose=POSE_THROW, wang=90, coat='#b8763a', legs='#6a4424', skin=SKINS[2], head='none', belt='#3a2a1a')
    hat(cv, 'leather_cap', P, s, 1, col='#6a4424')
    hx, hy = P['a1'][1]
    javelin(cv, (hx - 0.20, hy + 0.05), (hx + 0.42, hy - 0.14), w=0.012)
    sx, sy = P['a2'][1]
    knife(cv, (sx, sy), 70, 0.18)


@unit('country', 'medieval', tod='dusk')
def hz_fire_pot_throwers(cv):
    s = 0.72
    P = person(cv, 0.42, 0.93, s, d=1, pose=POSE_THROW, wang=90, coat='#5a6a4a', legs='#3a3a2a', skin=SKINS[1], head='kettle', headc='#7a7e86', belt='#5a3a1e')
    hx, hy = P['a1'][1]
    S(cv, ell(hx, hy - 0.04, 0.06), rgrad(hx - 0.02, hy - 0.06, 0.08, '#d88a5a', '#7a3418'), bv=0.02, gl=0.5, sh=0.3)
    thin(cv, line([(hx, hy - 0.10), (hx - 0.02, hy - 0.15)], mw(0.008, 0.003)), '#3a2a1a', sh=0)
    glowdot(cv, hx - 0.02, hy - 0.155, 0.014, '#ffc040', 1.0)
    puffs(cv, [(hx - 0.06, hy - 0.20, 0.035), (hx - 0.12, hy - 0.25, 0.04), (hx - 0.18, hy - 0.28, 0.035)], '#9a9a9a', a=0.7, soft=2.0)
    for i in range(5):
        cv.add('#ffb030', ell(hx + 0.04 + 0.03 * math.cos(i * 1.7), hy - 0.16 - 0.03 * math.sin(i * 2.3), 0.006) * 0.9)
    S(cv, poly([(0.64, 0.80), (0.86, 0.80), (0.82, 0.93), (0.68, 0.93)]), '#9a7a4a', bv=0.01, gl=0.3, sh=0.4)
    cv.over('#6a4a2a', lines([((0.66 + 0.035 * i, 0.81), (0.69 + 0.03 * i, 0.92)) for i in range(6)], mw(0.006, 0.0025)) * 0.5)
    for x in (0.70, 0.78, 0.74):
        S(cv, ell(x, 0.78 + (0.0 if x != 0.74 else -0.04), 0.045), rgrad(x - 0.015, 0.76, 0.06, '#d88a5a', '#7a3418'), bv=0.016, gl=0.5, sh=0.3)


@unit('country', 'medieval', tod='night')
def hz_fire_lancers(cv):
    s = 0.72
    P = person(cv, 0.34, 0.93, s, d=1, pose='brace', coat='#7a1e1a', legs='#2a2020', skin=SKINS[1], head='none', armour='#3a2a22', wang=18)
    hat(cv, 'pointed', P, s, 1, col='#5a4a3a', col2='#7a1e1a')
    hx, hy = P['a1'][1]
    fire_lance(cv, hx + 0.12, hy - 0.04, 0.62, ang=-72)
    for k in range(3):
        D(cv, rect(P['p'][0] - 0.06, P['p'][1] - 0.18 + 0.05 * k, P['p'][0] + 0.06, P['p'][1] - 0.165 + 0.05 * k), '#c8963a')


@unit('country', 'medieval', tod='dusk')
def hz_thunderclap_trebuchet(cv):
    K.wall(cv, 0.74, 1.04, 0.76, 0.22, col='#8a8478', n=4)
    wood = '#7a5030'
    S(cv, union(line([(0.14, 0.92), (0.30, 0.42)], 0.04), line([(0.46, 0.92), (0.30, 0.42)], 0.04)), wood, bv=0.01, gl=0.3, sh=0.4)
    S(cv, rect(0.10, 0.88, 0.50, 0.92), darken(wood, 0.1), bv=0.006, sh=0.4)
    beam = line([(0.06, 0.62), (0.62, 0.18)], 0.035)
    S(cv, beam, '#8a5a34', bv=0.01, gl=0.4, sh=0.4)
    S(cv, ell(0.30, 0.43, 0.025), '#3a3a40', bv=0.006, gl=0.6, sh=0.2)
    thin(cv, lines([((0.06 + 0.02 * i, 0.62 - 0.015 * i), (0.04 + 0.05 * i, 0.90)) for i in range(5)], mw(0.007, 0.003)), '#c8a870', sh=0.1)
    thin(cv, line([(0.62, 0.18), (0.70, 0.16)], mw(0.008, 0.003)), '#c8a870', sh=0.1)
    cv.add('#ff9030', blur(line(bez((0.70, 0.16), (0.80, 0.10), (0.86, 0.24), 10), 0.012), 0.01) * 0.6)
    S(cv, ell(0.86, 0.26, 0.05), rgrad(0.85, 0.24, 0.06, '#5a5a60', '#141418'), bv=0.016, gl=0.7, sh=0.3)
    glowdot(cv, 0.83, 0.21, 0.014, '#ffb030', 1.0)
    puffs(cv, [(0.80, 0.18, 0.03), (0.75, 0.15, 0.025)], '#aaaaaa', a=0.6, soft=2.0)


@unit('town', 'classical', tod='night')
def hz_frumentarii(cv):
    S(cv, rect(0.62, 0.30, 0.98, 0.92), '#5a4a42', bv=0.01, sh=0.3)
    door = union(rect(0.70, 0.48, 0.90, 0.92), ell(0.80, 0.48, 0.10, 0.07))
    cv.over(vgrad('#ffd080', '#c87a20', 0.4, 0.92), door)
    cv.glow(door, '#ffb050', 0.06, 0.6)
    S(cv, union(ell(0.20, 0.88, 0.09, 0.06), rrect(0.12, 0.74, 0.28, 0.88, 0.04)), '#c8b080', bv=0.016, gl=0.3, sh=0.4)
    D(cv, rect(0.15, 0.73, 0.25, 0.76), '#8a6a3a')
    s = 0.72
    P = person(cv, 0.48, 0.93, s, d=-1, pose=POSE_CRADLE, wang=90, coat='#7a1e1a', legs='#4a3020', skin=SKINS[2], head='hair', cape='#5a0e10', belt='#3a2a1a')
    hx, hy = P['a1'][1]
    S(cv, rrect(hx - 0.06, hy - 0.04, hx + 0.02, hy + 0.04, 0.008), '#8a5a2a', bv=0.006, gl=0.4, sh=0.3)
    D(cv, rect(hx - 0.052, hy - 0.032, hx + 0.012, hy + 0.032), '#d8a040')
    S(cv, ell(hx - 0.02, hy, 0.016), '#b81e1e', bv=0.004, gl=0.6, sh=0.1)
    S(cv, rrect(P['p'][0] - 0.03, P['p'][1] - 0.02, P['p'][0] + 0.05, P['p'][1] + 0.06, 0.01), '#6a4424', bv=0.006, gl=0.3, sh=0.2)
    cv.add('#ffb050', blur(ell(0.62, 0.70, 0.12, 0.3), 0.04) * 0.25)


@unit('desert', 'medieval', tod='day')
def hz_barid_officers(cv):
    S(cv, rect(0.66, 0.52, 0.96, 0.76), '#f2ece0', bv=0.01, sh=0.3)
    S(cv, ell(0.81, 0.52, 0.12, 0.12) * band(0, 0.52), '#f8f6f0', bv=0.02, gl=0.4, sh=0.3)
    D(cv, union(rect(0.78, 0.62, 0.84, 0.76), ell(0.81, 0.62, 0.03)), '#5a4a3a', depth=-1)
    horse(cv, 0.86, 0.80, 0.20, d=-1, col='#8a5a34', head='high')                     # the fresh horse waiting at the door
    S(cv, poly([(0.84, 0.645), (0.90, 0.645), (0.895, 0.68), (0.845, 0.68)]), '#2a4a8a', bv=0.004, gl=0.3, sh=0.1)
    A, P = mounted(cv, 0.40, 0.92, 0.76, mount='horse', d=1, mcol='#e8e0d0', coat='#f4f0e6', legs='#f4f0e6', head='turban', headc='#2a4a8a',
                   gait='gallop', saddlecloth='#2a4a8a')
    hx, hy = P['a1'][1]
    letter(cv, hx + 0.03, hy - 0.03, 0.08, ang=-20)


@unit('meadow', 'classical', tod='day')
def hz_hippiatroi(cv):
    st = HLEGS['stand']
    fn = [(0.24, 0.56), (0.32, 0.36), (0.26, 0.24)]
    A = horse(cv, 0.60, 0.90, 0.46, d=-1, col='#a0582a', legs=(fn, st[1], st[2], st[3]), head='high')
    s = 0.66
    P = person(cv, 0.22, 0.93, s, d=1, pose=POSE_BEND, wang=90, coat='#5a2a6a', legs='#4a3a30', skin=SKINS[2], head='hair', belt=GOLD)
    D(cv, rect(P['n'][0] - 0.06, P['n'][1] + 0.01, P['n'][0] + 0.06, P['n'][1] + 0.03), GOLD)
    S(cv, rrect(0.06, 0.70, 0.16, 0.80, 0.02), '#7a4a24', bv=0.008, gl=0.3, sh=0.4)
    thin(cv, line([(0.08, 0.70), (0.13, 0.58)], mw(0.008, 0.003)), '#5a3418', sh=0)


@unit('workshop', 'medieval')
def hz_horse_leeches(cv):
    S(cv, rect(0.04, 0.30, 0.30, 0.76), '#6a5048', bv=0.01, sh=0.3)
    cv.over('#1a0e08', rect(0.08, 0.46, 0.26, 0.70))
    cv.glow(rect(0.10, 0.56, 0.24, 0.70), '#ff8a2a', 0.08, 1.0)
    cv.over('#ffb040', rect(0.11, 0.62, 0.23, 0.70) * 0.9)
    cv.add('#ff9a40', blur(ell(0.30, 0.80, 0.3, 0.2), 0.05) * 0.25)
    anvil(cv, 0.22, 0.86, 0.22, hammer=False)
    S(cv, arc(0.22, 0.735, 0.04, 0.035, 180, 360, mw(0.016, 0.006)), '#7a7e86', bv=0.004, gl=0.7, sh=0.2)
    thin(cv, union(line([(0.10, 0.78), (0.18, 0.745)], mw(0.01, 0.004)), line([(0.10, 0.79), (0.18, 0.76)], mw(0.01, 0.004))), '#3a3a40', sh=0.2)
    st = HLEGS['stand']
    horse(cv, 0.76, 0.88, 0.40, d=1, col='#c8a070', legs=(st[0], st[1], st[2], [(-0.22, 0.56), (-0.36, 0.40), (-0.48, 0.40)]), head='high')
    s = 0.62
    P = person(cv, 0.50, 0.93, s, d=1, pose=POSE_KNEEL, wang=90, coat='#e8dcc4', legs='#3a2a20', skin=SKINS[2], head='cap', headc='#3a2a20')
    n_, p_ = P['n'], P['p']
    S(cv, poly([(n_[0] - 0.03, n_[1] + 0.03), (n_[0] + 0.06, n_[1] + 0.03), (p_[0] + 0.12, p_[1] + 0.10), (p_[0] - 0.02, p_[1] + 0.10)]), '#7a4420', bv=0.008, gl=0.3, sh=0.15)


@unit('country', 'medieval', tod='day')
def hz_ingeniators(cv):
    K.wall(cv, 0.50, 1.04, 0.74, 0.40, col='#9a948a', n=5)
    thin(cv, lines([((x, 0.74), (x, 0.28)) for x in (0.60, 0.74, 0.88)] + [((0.56, y), (0.92, y)) for y in (0.40, 0.56)], mw(0.010, 0.004)), '#8a6a3a', sh=0.2)
    wood = '#8a5a30'
    S(cv, union(line([(0.56, 0.90), (0.70, 0.56)], 0.03), line([(0.86, 0.90), (0.70, 0.56)], 0.03), rect(0.52, 0.86, 0.92, 0.90)), wood, bv=0.008, gl=0.3, sh=0.4)
    S(cv, line([(0.58, 0.70), (0.90, 0.48)], 0.024), lighten(wood, 0.1), bv=0.006, gl=0.3, sh=0.3)
    s = 0.72
    P = person(cv, 0.30, 0.93, s, d=1, pose=POSE_CRADLE, wang=90, coat='#3a4a7a', legs='#5a3a22', skin=SKINS[1], head='cap', headc='#7a2a1e', belt='#6a4424')
    hx, hy = P['a1'][1]
    S(cv, rot(rect(hx - 0.08, hy - 0.10, hx + 0.10, hy + 0.04), -15, hx, hy), '#f2e6c4', bv=0.008, gl=0.3, sh=0.35)
    cv.over('#7a4a2a', rot(lines([((hx - 0.06, hy - 0.06), (hx + 0.06, hy - 0.06)), ((hx - 0.06, hy - 0.02), (hx + 0.08, hy - 0.02)), ((hx - 0.02, hy - 0.08), (hx + 0.04, hy))], mw(0.006, 0.0025)), -15, hx, hy) * 0.7)
    a2 = P['a2'][1]
    thin(cv, lines([(a2, (a2[0] - 0.04, a2[1] + 0.14)), (a2, (a2[0] + 0.03, a2[1] + 0.14))], mw(0.010, 0.004)), '#c8ccd2', sh=0.2)


@unit('town', 'classical', tod='night')
def hz_vigiles(cv):
    S(cv, rect(0.46, 0.16, 0.98, 0.86), '#7a5a48', bv=0.01, sh=0.3)
    for (x, y) in ((0.58, 0.30), (0.78, 0.30), (0.58, 0.52), (0.78, 0.52)):
        cv.over('#ffb040', rect(x - 0.05, y - 0.06, x + 0.05, y + 0.06))
    fl = union(ell(0.68, 0.18, 0.18, 0.12), ell(0.82, 0.12, 0.12, 0.10))
    cv.glow(fl, '#ff6a1a', 0.1, 0.9)
    K.flame(cv, 0.68, 0.30, 0.22)
    K.flame(cv, 0.86, 0.24, 0.16)
    thin(cv, line([(0.40, 0.42), (0.46, 0.40)], mw(0.012, 0.005)), '#3a3a40', sh=0.2)
    K.flame(cv, 0.39, 0.40, 0.07)
    s = 0.72
    P = person(cv, 0.26, 0.93, s, d=1, pose='walk', coat='#a8281e', legs='#4a3020', skin=SKINS[2], head='hair', belt='#5a3a1e')
    hx, hy = P['a2'][1]
    S(cv, union(poly([(hx - 0.05, hy + 0.02), (hx + 0.05, hy + 0.02), (hx + 0.04, hy + 0.12), (hx - 0.04, hy + 0.12)]), ell(hx, hy + 0.02, 0.05, 0.015)), '#6a3a1a', bv=0.008, gl=0.4, sh=0.3)
    thin(cv, arc(hx, hy + 0.02, 0.05, 0.05, 180, 360, mw(0.008, 0.003)), '#3a2a1a', sh=0)
    ax, ay = P['a1'][1]
    pole_head(cv, (ax - 0.04, ay + 0.06), (ax + 0.04, ay - 0.22), 'axe', w=0.016, head='#b8bec6')


@unit('country', 'medieval', tod='night', ground='#4a5a3a')
def hz_border_reivers(cv):
    S(cv, ell(0.80, 0.18, 0.06), '#fff6d8', bv=0.01, gl=0.5, sh=0, ol=0.2)
    cv.glow(ell(0.80, 0.18, 0.06), '#fff6d8', 0.05, 0.6)
    cattle(cv, 0.84, 0.86, 0.22, d=1, col='#6a4a32')
    cattle(cv, 0.74, 0.95, 0.28, d=1, col='#9a6a42')
    mounted(cv, 0.36, 0.93, 0.72, mount='horse', d=1, mcol='#4a3428', coat='#8a7a5a', legs='#4a4a3a', head='kettle', headc='#a0a8b0',
            gait='trot', weapon_='lance', saddlecloth=None)


@unit('desert', 'medieval', tod='night', ground='#c8a060')
def hz_khabir_guides(cv):
    for x in (0.72, 0.86):
        S(cv, ell(x, 0.68, 0.05, 0.03), '#3a2a20', bv=0.004, sh=0.1)
        thin(cv, lines([((x - 0.03, 0.68), (x - 0.03, 0.74)), ((x + 0.03, 0.68), (x + 0.03, 0.74))], mw(0.006, 0.0025)), '#3a2a20', sh=0)
        S(cv, line([(x + 0.04, 0.66), (x + 0.07, 0.62)], 0.012), '#3a2a20', bv=0.002, sh=0)
    u = 0.66 * 0.62
    A = camel(cv, 0.40, 0.93, u, d=1, col='#d0a060', legs='walk')
    sx, sy = A['seat']
    S(cv, poly([(sx - 0.07, sy - 0.02), (sx + 0.07, sy - 0.02), (sx + 0.06, sy + 0.08), (sx - 0.06, sy + 0.08)]), '#a8281e', bv=0.012, gl=0.25, sh=0.2)
    rs = 0.66 * 0.66
    P = person(cv, sx + 0.005, sy + rs * 0.40, rs, d=1, pose=POSE_RIDE_POINT, wang=70, coat='#3a3a8a', legs='#3a3a8a', head='none')
    hat(cv, 'veil', P, rs, 1, col='#26266a')


@unit('desert', 'medieval', tod='day')
def hz_ghulams(cv):
    for x, r in ((0.80, 0.07), (0.92, 0.05)):
        S(cv, rect(x - r, 0.62, x + r, 0.72), '#e8dcc4', bv=0.006, sh=0.2)
        S(cv, ell(x, 0.62, r, r) * band(0, 0.62), '#4a9aa8', bv=0.012, gl=0.5, sh=0.2)
    S(cv, union(rect(0.70, 0.46, 0.72, 0.64), ell(0.71, 0.46, 0.012)), '#e8dcc4', bv=0.004, sh=0.2)
    A = horse(cv, 0.42, 0.93, 0.46, d=1, col='#8a6a4a', legs='gallop', head='fwd', tail='flow')
    sx, sy = A['back']
    rs = 0.50
    P = person(cv, sx + 0.005, sy + rs * 0.40, rs, d=1, pose=POSE_RIDE_DRAW, wang=70, coat='#8a9098', legs='#5a3a22', head='none', armour='#a0a8b0')
    hat(cv, 'pointed', P, rs, 1, col='#c8ccd2', col2='#8a8e96')
    bow(cv, P['a2'][1], 0.30, d=1, string_to=P['a1'][1])


@unit('sea', 'classical', tod='day')
def hz_epibatai(cv):
    wl = 0.82
    S(cv, poly([(0.0, 0.76), (1.0, 0.74), (0.96, wl), (0.04, wl)]), vgrad('#3a2a22', '#141010', 0.74, wl), bv=0.01, gl=0.3, sh=0.4)
    D(cv, rect(0.0, 0.74, 1.0, 0.765), '#c8963a')
    thin(cv, lines([((0.06 + 0.06 * i, 0.80), (0.02 + 0.06 * i, 0.94)) for i in range(16)], mw(0.008, 0.003)), '#8a6a3a', sh=0.1)
    s = 0.70
    P = person(cv, 0.40, 0.755, s, d=1, pose='hold', coat='#c8a060', legs=SKINS[2], skin=SKINS[2], head='none', weapon_='spear', wang=86, armour='#d8a848')
    hat(cv, 'crested', P, s, 1)
    sx, sy = P['a2'][1]
    round_shield(cv, sx + 0.16, sy + 0.04, 0.15, col='#c8963a', rim='#e8c060')


@unit('interior', 'ancient')
def hz_midwives(cv):
    S(cv, poly([(0.64, 0.82), (0.90, 0.82), (0.86, 0.92), (0.68, 0.92)]), '#8a6a4a', bv=0.008, gl=0.3, sh=0.4)
    D(cv, ell(0.77, 0.82, 0.06, 0.015), '#3a2a1a', depth=-1)
    for x in (0.12, 0.24):
        S(cv, rect(x - 0.05, 0.84, x + 0.05, 0.92), '#7a5a3a', bv=0.006, sh=0.3)
    s = 0.74
    # art fix pass (the newborn read as a white loaf): a coloured dress for the midwife; the baby in a pale-blue
    # swaddle crossed by bands, a round pink face with closed eyes, cradled in both arms
    P = person(cv, 0.40, 0.93, s, d=1, pose=POSE_CRADLE, wang=90, coat='#a8583a', legs='#8a4630', skin=SKINS[3], head='none')
    hat(cv, 'wig', P, s, 1)
    hx, hy = P['a1'][1]
    bx, by = hx + 0.04, hy - 0.04
    wrap = rot(union(ell(bx, by, 0.10, 0.048), ell(bx + 0.07, by - 0.005, 0.055, 0.055)), -8, bx, by)
    S(cv, wrap, vgrad('#eef4fa', '#a8bcd4', by - 0.06, by + 0.05), bv=0.014, gl=0.4, sh=0.35)
    cv.over('#6a88b8', rot(lines([((bx - 0.07 + 0.035 * i, by - 0.045), (bx - 0.05 + 0.035 * i, by + 0.045)) for i in range(4)], mw(0.007, 0.003)), -8, bx, by) * wrap * 0.8)
    fx, fy = bx + 0.085, by - 0.015
    S(cv, ell(fx, fy, 0.036, 0.034), '#f2b8a0', bv=0.01, gl=0.35, sh=0.15)
    cv.over('#5a3a2a', lines([((fx - 0.018, fy - 0.004), (fx - 0.006, fy - 0.004)), ((fx + 0.006, fy - 0.004), (fx + 0.018, fy - 0.004))], mw(0.004, 0.0018)) * 0.9)
    cv.over('#e07a6a', ell(fx, fy + 0.016, 0.006, 0.003) * 0.8)


@unit('steppe', 'classical', tod='day')
def hz_falconers(cv):
    bird(cv, 0.80, 0.22, 0.10, col='#4a4a50', d=-1, up=False)
    s = 0.74
    P = person(cv, 0.40, 0.93, s, d=1, pose=POSE_GLOVE, wang=90, coat='#5a6a3a', legs='#5a4a30', skin=SKINS[1], head='cap', headc='#7a4a24', belt='#5a3a1e')
    hx, hy = P['a1'][1]
    S(cv, ell(hx, hy, 0.04), '#8a5a2a', bv=0.01, gl=0.3, sh=0.2)
    falcon(cv, hx + 0.01, hy - 0.01, 0.22, col='#6a6a70', d=1)
    S(cv, ell(hx + 0.05, hy - 0.24, 0.025), '#8a4a24', bv=0.004, gl=0.4, sh=0.1)


# dropped by the batch review (no longer a row of art_UB.tsv, 2026-11-28): the scene stays, unregistered
ICONS.pop('hz_huscarls', None)

if __name__ == '__main__':
    run('icons_r11_ub', ICONS, 'r11_ub', procs=4)
