"""Round 12 "Worldwright" - batch KB, painter r12-art-a: the 17 marker buttons (icon only; seen in the city screen).

One emblem family on a dark round ground, silver frame without badge (round 8's marker finish):
    spade in a new channel       = channel segments        (hz_mark_channels_*, hz_mark_empire_channels_*)
    lock gates between banks     = canal tiles             (hz_mark_canal_*, hz_mark_empire_canal_*)
    dike round a wedge of land   = reclaimed plots         (hz_mark_reclaimed_*, hz_mark_empire_reclaimed_*)
    wave in a round banked lake  = reservoir plots         (hz_mark_reservoir_*, hz_mark_empire_reservoir_*)
    flattened hill and a blade   = levelled hills          (hz_mark_levelled_2)
The threshold is shown without digits: a CITY marker carries that many round pips (1-6); an EMPIRE marker has a gold
ring round its ground and counts in tally marks - a gold diamond for five, a round pip for one (30 = six diamonds).

    python icons_r12_kb4.py [ids] [--procs 4]          -> art/out/r12_kb4/icon, big, sheets, lint
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r12_kb1 import water, dilate_                                       # noqa: F401

ICONS = {}
CX, CY, R = 0.50, 0.44, 0.355
EARTH, EARTH_D, GRASS, WATER_T, WATER_B = '#a8783e', '#6a4624', '#6aa848', '#7ac4ec', '#2a6aa8'

GROUNDS = {'channels': ('#2a2018', '#4a3a28'), 'canal': ('#1a2028', '#3a4656'), 'reclaimed': ('#14262a', '#2a4a50'),
           'reservoir': ('#141a30', '#2a3a60'), 'levelled': ('#28201a', '#54402e')}


def ground(cv, kind, empire):
    dark, hot = GROUNDS[kind]
    K.interior(cv, '#101216', '#2a2e36', 0.5, 0.45)
    S(cv, ell(CX, CY, R + 0.02), rgrad(CX - 0.1, CY - 0.12, R * 1.4, hot, dark), bv=0.03, gl=0.2, sh=0.45, ol=0.6)
    if empire:
        S(cv, ring(CX, CY, R + 0.025, R + 0.025, mw(0.04, 0.016)), vgrad('#ffe48a', '#a8781e', CY - R, CY + R), bv=0.012, gl=0.8, sh=0.3, ol=0.5)
    else:
        S(cv, ring(CX, CY, R + 0.02, R + 0.02, mw(0.022, 0.008)), vgrad('#e8ecf0', '#7a828c', CY - R, CY + R), bv=0.006, gl=0.6, sh=0.2, ol=0.5)
    return ell(CX, CY, R)


def tally(cv, n, empire):
    """Round pips (city: n of them) or gold diamonds for fives + round pips for ones (empire), centred under the disc."""
    marks = ['o'] * n if not empire else ['d'] * (n // 5) + ['o'] * (n % 5)
    k = len(marks)
    gap = 0.088 if k <= 6 else 0.07
    y = 0.885
    for i, t in enumerate(marks):
        x = 0.5 + (i - (k - 1) / 2) * gap
        if t == 'd':
            S(cv, poly([(x, y - 0.042), (x + 0.032, y), (x, y + 0.042), (x - 0.032, y)]), vgrad('#fff0a8', '#b8861e', y - 0.04, y + 0.04), bv=0.008, gl=0.8, sh=0.35, ol=0.6)
        else:
            S(cv, ell(x, y, 0.028), rgrad(x - 0.01, y - 0.01, 0.04, '#ffffff', '#a8b0b8') if not empire else rgrad(x - 0.01, y - 0.01, 0.04, '#fff4c8', '#c8962a'), bv=0.01, gl=0.8, sh=0.35, ol=0.6)


# ===================================================================================== the five emblems
def em_channels(cv, disc):
    """A short new channel cut through grass, water running in from a river; a spade stuck in its bank."""
    cv.over(GRASS, disc)
    cv.over('#4a8a34', disc * band(CY + 0.12, 1.0) * 0.5)
    water(cv, disc * band(-9, CY - 0.20), 0.0, CY - 0.2, WATER_T, WATER_B, rip=0)
    path = [(0.30, CY - 0.24), (0.40, CY - 0.02), (0.58, CY + 0.30)]
    S(cv, taper(path, 0.12, 0.17) * disc, EARTH, bv=0.01, gl=0.15, sh=0.2, ol=0.5)
    water(cv, taper(path, 0.07, 0.10) * disc, CY - 0.25, CY + 0.3, WATER_T, WATER_B, rip=0)
    cv.add('#ffffff', line([(0.33, CY - 0.18), (0.38, CY - 0.08)], mw(0.012, 0.005)) * 0.5)
    # the spade
    ang = -18
    bx, by = 0.66, CY + 0.06
    blade = rot(union(rect(bx - 0.07, by, bx + 0.07, by + 0.12), ell(bx, by + 0.12, 0.07, 0.05) * band(by + 0.12, 9)), ang, bx, by)
    S(cv, blade * band(-9, CY + 0.15), vgrad('#e8ecf0', '#7a828c', by, by + 0.15), bv=0.012, gl=0.8, sh=0.4, ol=0.6)
    shaft = rot(rect(bx - 0.018, by - 0.30, bx + 0.018, by + 0.01), ang, bx, by)
    S(cv, shaft, '#b8884a', bv=0.008, gl=0.4, sh=0.35, ol=0.6)
    gx, gy = bx - math.sin(math.radians(ang)) * 0.31, by - 0.31 * math.cos(math.radians(ang))
    S(cv, rot(rect(gx - 0.06, gy - 0.02, gx + 0.06, gy + 0.02), ang, gx, gy), '#b8884a', bv=0.008, gl=0.4, sh=0.35, ol=0.6)
    S(cv, ell(bx - 0.01, CY + 0.15, 0.09, 0.03) * disc, EARTH_D, bv=0.006, sh=0.1)


def em_canal(cv, disc):
    """A straight canal between stone banks with a pair of lock gates and a small boat."""
    cv.over(GRASS, disc)
    y0, y1 = CY - 0.12, CY + 0.12
    S(cv, rect(0, y0 - 0.05, 1, y1 + 0.05) * disc, '#b8b2a4', bv=0.008, gl=0.2, sh=0.3, ol=0.5)
    cv.over('#6a665c', lines([((x, y0 - 0.05), (x, y0)) for x in np.arange(0.1, 0.9, 0.05)] + [((x, y1), (x, y1 + 0.05)) for x in np.arange(0.12, 0.9, 0.05)], mw(0.006, 0.0025)) * disc * 0.6)
    water(cv, rect(0, y0, 1, y1) * disc, y0, y1, WATER_T, WATER_B, rip=0)
    cv.over('#1a4a7a', rect(0.5, y0, 1, y1) * disc * 0.25)
    gx = 0.56
    for k in (-1, 1):
        g = poly([(gx, CY + k * 0.12), (gx - 0.06, CY + k * 0.01), (gx - 0.035, CY + k * 0.005), (gx + 0.025, CY + k * 0.12)])
        S(cv, g, '#7a5030', bv=0.006, gl=0.3, sh=0.35, ol=0.6)
        S(cv, line([(gx + 0.01, CY + k * 0.14), (gx + 0.16, CY + k * 0.22)], mw(0.03, 0.012)) * disc, '#8a5a34', bv=0.006, gl=0.3, sh=0.35, ol=0.6)
    bx = 0.30
    S(cv, poly([(bx - 0.12, CY - 0.035), (bx + 0.09, CY - 0.035), (bx + 0.14, CY), (bx + 0.09, CY + 0.035), (bx - 0.12, CY + 0.035)]), '#c8a060', bv=0.01, gl=0.4, sh=0.3, ol=0.6)
    D(cv, rect(bx - 0.08, CY - 0.02, bx + 0.02, CY + 0.02), '#7a4a28')
    cv.add('#ffffff', line([(bx - 0.25, CY), (bx - 0.13, CY)], mw(0.01, 0.004)) * 0.5)


def em_reclaimed(cv, disc):
    """A wedge of new green land, ringed by a low dike, pushing out into the blue sea."""
    water(cv, disc, CY - R, CY + R, WATER_T, WATER_B, rip=0)
    cv.add('#ffffff', lines([((x, y), (x + 0.07, y)) for x, y in ((0.62, CY - 0.20), (0.70, CY - 0.05), (0.66, CY + 0.12), (0.30, CY - 0.26))], mw(0.012, 0.005)) * disc * 0.55)
    wedge = poly([(CX - R - 0.05, CY - 0.10), (0.48, CY - 0.06), (0.74, CY + 0.10), (0.56, CY + 0.30), (CX - R - 0.05, CY + R + 0.05)])
    dike = dilate_(wedge, 0.03) * disc
    S(cv, dike, vgrad('#c89a5a', EARTH_D, CY - 0.1, CY + R), bv=0.012, gl=0.2, sh=0.4, ol=0.6)
    S(cv, wedge * disc, vgrad('#8ac85a', '#4a8a2e', CY - 0.1, CY + R), bv=0.008, gl=0.2, sh=0.0, ol=0.4)
    cv.over('#3a7ac0', lines([((0.20, CY + 0.08), (0.60, CY + 0.12)), ((0.20, CY + 0.18), (0.52, CY + 0.22))], mw(0.010, 0.004)) * wedge * disc * 0.8)


def em_reservoir(cv, disc):
    """A small round lake held by an earth bank beside a winding river; a wave on the lake."""
    cv.over(GRASS, disc)
    river = [(0.78, CY - R - 0.05), (0.70, CY - 0.10), (0.82, CY + 0.10), (0.72, CY + R + 0.05)]
    water(cv, taper(bez(river[0], (0.62, CY - 0.05), river[3], 14), 0.05, 0.08) * disc, CY - R, CY + R, WATER_T, WATER_B, rip=0)
    lx, ly, lr = 0.42, CY + 0.01, 0.20
    S(cv, ell(lx, ly, lr + 0.05, (lr + 0.05) * 0.9), vgrad('#c89a5a', EARTH_D, ly - lr, ly + lr), bv=0.016, gl=0.2, sh=0.45, ol=0.6)
    water(cv, ell(lx, ly, lr, lr * 0.88), ly - lr, ly + lr, WATER_T, WATER_B, rip=0)
    wave = [(lx - 0.13 + t * 0.26, ly + 0.02 - 0.05 * math.sin(t * math.pi * 2.0)) for t in np.linspace(0, 1, 20)]
    S(cv, line(wave, mw(0.035, 0.014)), '#f4fbff', bv=0.008, gl=0.6, sh=0.2, ol=0.4)
    S(cv, line([(lx + 0.18, ly - 0.10), (0.66, ly - 0.08)], mw(0.03, 0.012)), '#8a6a44', bv=0.006, gl=0.2, sh=0.2, ol=0.5)


def em_levelled(cv, disc):
    """A hill cut flat on top, its earth spread into a low plain, a bulldozer blade in front."""
    cv.over('#8ab0d0', disc * band(-9, CY + 0.02))
    cv.over(GRASS, disc * band(CY + 0.02, 9))
    hill = poly([(0.14, CY + 0.06), (0.30, CY - 0.16), (0.56, CY - 0.16), (0.70, CY + 0.06)])
    S(cv, hill, vgrad('#c89a5a', EARTH_D, CY - 0.16, CY + 0.06), bv=0.01, gl=0.2, sh=0.35, ol=0.6)
    cv.over('#e8d0a0', rect(0.30, CY - 0.17, 0.56, CY - 0.145))
    cv.over('#6a4626', lines([((0.24, CY - 0.06), (0.62, CY - 0.06)), ((0.19, CY + 0.0), (0.66, CY + 0.0))], mw(0.006, 0.0025)) * hill * 0.5)
    S(cv, ell(0.76, CY + 0.08, 0.13, 0.04) * disc, '#b8884a', bv=0.008, gl=0.2, sh=0.3, ol=0.5)
    blade = poly(bez((0.24, CY + 0.12), (0.46, CY + 0.06), (0.70, CY + 0.12), 12) + bez((0.70, CY + 0.26), (0.46, CY + 0.20), (0.24, CY + 0.26), 12))
    S(cv, blade, vgrad('#ffd85a', '#c8901a', CY + 0.06, CY + 0.26), bv=0.012, gl=0.6, sh=0.4, ol=0.6)
    S(cv, rect(0.24, CY + 0.245, 0.70, CY + 0.275), '#5a5a60', bv=0.004, gl=0.5, sh=0.2, ol=0.5)


EMBLEMS = {'channels': em_channels, 'canal': em_canal, 'reclaimed': em_reclaimed, 'reservoir': em_reservoir, 'levelled': em_levelled}

MARKERS = [('hz_mark_channels_3', 'channels', 3, False), ('hz_mark_channels_6', 'channels', 6, False),
           ('hz_mark_canal_2', 'canal', 2, False), ('hz_mark_canal_4', 'canal', 4, False),
           ('hz_mark_reclaimed_3', 'reclaimed', 3, False), ('hz_mark_reclaimed_6', 'reclaimed', 6, False),
           ('hz_mark_reservoir_1', 'reservoir', 1, False), ('hz_mark_reservoir_2', 'reservoir', 2, False),
           ('hz_mark_levelled_2', 'levelled', 2, False),
           ('hz_mark_empire_channels_12', 'channels', 12, True), ('hz_mark_empire_channels_30', 'channels', 30, True),
           ('hz_mark_empire_canal_4', 'canal', 4, True), ('hz_mark_empire_canal_10', 'canal', 10, True),
           ('hz_mark_empire_reclaimed_8', 'reclaimed', 8, True), ('hz_mark_empire_reclaimed_20', 'reclaimed', 20, True),
           ('hz_mark_empire_reservoir_3', 'reservoir', 3, True), ('hz_mark_empire_reservoir_8', 'reservoir', 8, True)]


def _marker(name, kind, n, empire):
    def scene():
        cv = Canvas(seed_of(name))
        disc = ground(cv, kind, empire)
        EMBLEMS[kind](cv, disc)
        cv.over('#000000', blur(sub(ell(CX, CY, R + 0.01), ell(CX - 0.01, CY - 0.015, R - 0.02)), 0.01) * disc * 0.35)
        tally(cv, n, empire)
        return fin(cv, 'silver')
    scene.__name__ = name
    ICONS[name] = scene
    return scene


for _n, _k, _c, _e in MARKERS:
    globals()[_n] = _marker(_n, _k, _c, _e)


if __name__ == '__main__':
    run(__name__, ICONS, 'r12_kb4', procs=4)
