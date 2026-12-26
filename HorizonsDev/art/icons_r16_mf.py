"""Round 16 "Sunward" - batch MF: 4 feature buttons (berth, field, veil, quarry; the two builds share the field's and
the quarry's buttons) of content/r16/staging/MF/_work/art_MF.tsv, and the Collector Cohort's own unit button
(decision 12.2, button name hz_sw_collector_cohort from notes_MF.md). Painter r16-art, 2026-12-08.

The Cohort must not look like the live Swarm Rigger's button (hz_swarm_rigger: one white hexagonal film face-on in the
centre with three orange thruster pods): here a long carrier craft lying diagonally, a folded stack of films in its
bay and a zigzag (accordion-folded) chain of gold and silver films unfolding from its bow.

    python icons_r16_mf.py [ids] --procs 4                                                        -> out/r16_mf/icon
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import bez3                                                # noqa: F401
from icons_r15_lk import R                                                       # noqa: F401
from icons_r16_st import (lingrad, quad, quad_pts, film, flecks, sun, hexgrid, beam, GOLD_F, SILV_F,   # noqa: F401
                          SUN_CORE, SUN_MID, SUN_EDGE)

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


def mercury_ground(cv, hz, top='#c8c4c0', bot='#6a6460', craters=9, lit=(-1, 0)):
    """Mercury's pale grey cratered ground below horizon hz under a black sky."""
    cv.over(vgrad(top, bot, hz, 1.0), band(hz, 1.05))
    cv.img = np.clip(cv.img * (1 - 0.12 * band(hz, 1.05)[..., None] * noise(cv.rng, 14, 3)[..., None]), 0, 1)
    rng = cv.rng
    for _ in range(craters):
        x = rng.random()
        y = hz + 0.04 + (1.0 - hz) * rng.random() ** 0.8
        r_ = (0.015 + 0.04 * rng.random()) * (0.4 + (y - hz) / (1.0 - hz))
        e = ell(x, y, r_, r_ * 0.35)
        cv.mul(e, 0.30)
        cv.add('#ffffff', sub(shift(e, 0.0, r_ * 0.12), e) * 0.25)


def terraced_pit(cv, cx, cy, rx, ry, steps=4, rock='#3a3634', lip='#9a948e'):
    """A stepped quarry pit seen obliquely: concentric terraces, darker and smaller towards the floor."""
    S(cv, ell(cx, cy, rx * 1.08, ry * 1.10), lip, bv=0.008, gl=0.2, sh=0.0, ol=0.35)
    for k in range(steps):
        f = 1.0 - k / float(steps) * 0.78
        yc = cy + ry * (1 - f) * 0.45
        col = mix(rock, '#141210', k / float(steps))
        m = ell(cx, yc, rx * f, ry * f)
        cv.over(col, m)
        cv.add('#ffffff', sub(m, shift(ell(cx, yc, rx * f * 0.97, ry * f * 0.94), 0, ry * 0.05)) * 0.18 * band(-1, yc))
        cv.over('#000000', sub(shift(m, 0, ry * 0.06), m) * 0.0)
    return ell(cx, cy, rx, ry)


def mass_driver(cv, x0, y0, x1, y1, w, coils=9, col='#a8b0bc', coil='#c87a3a'):
    """A long straight launcher rail with ring coils along it, from (x0, y0) (base) to (x1, y1) (muzzle)."""
    S(cv, line([(x0, y0), (x1, y1)], w), lingrad(lighten(col, 0.2), darken(col, 0.3), (x0, y0), (x1, y1)), bv=w * 0.4, gl=0.6, sh=0.3, ol=0.55)
    a = math.atan2(y1 - y0, x1 - x0)
    nx, ny = -math.sin(a), math.cos(a)
    rs = Z()
    for k in range(coils):
        t = (k + 0.5) / coils
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        s_ = w * (1.5 - 0.5 * t)
        rs = union(rs, line([(x + nx * s_, y + ny * s_), (x - nx * s_, y - ny * s_)], w * 0.55))
    S(cv, rs, coil, bv=0.004, gl=0.6, sh=0.2, ol=0.5)


# ===================================================================================== features
@building('stellar', 'space', frame='steel', stars=40)
def hz_sw_feat_berth(cv):
    # six small pale-blue station lights in a faint ring joined by a thin dotted circle; the Sun's edge at a corner
    sun(cv, 1.04, -0.04, 0.26, glow=0.7, halo=0.8)
    cx, cy, r = 0.46, 0.56, 0.26
    cv.over('#8ab8e8', ells([(cx + r * math.cos(t), cy + r * math.sin(t), mw(0.008, 0.004), mw(0.008, 0.004))
                             for t in np.linspace(0, 2 * math.pi, 37)[:-1]]) * 0.55)
    cv.add('#2a4a7a', blur(ell(cx, cy, r), 0.06) * 0.35)
    for k in range(6):
        t = math.radians(90 + 60 * k)
        x, y = cx + r * math.cos(t), cy + r * math.sin(t)
        cv.glow(ell(x, y, 0.02), '#7ac8ff', 0.04, 0.9)
        S(cv, ell(x, y, mw(0.026, 0.012)), rgrad(x - 0.008, y - 0.008, 0.03, '#ffffff', '#7ab8f0'), bv=0.006, gl=0.8, sh=0.2, ol=0.4)


@building('stellar', 'space', frame='steel', stars=25)
def hz_sw_feat_field(cv):
    # a curved band of many small silver and gold films, tilted to catch the light, sweeping across black space in front
    # of a large glowing Sun
    sun(cv, 0.30, 0.22, 0.30, glow=0.6, halo=1.0)
    path = bez3((0.02, 0.92), (0.30, 0.58), (0.70, 0.54), (1.00, 0.30), 11)
    for i, (x, y) in enumerate(path):
        if i in (0, len(path) - 1):
            continue
        s_ = 0.075 - 0.004 * i
        t = math.radians(30 + 12 * math.sin(i * 1.3))
        u = (s_ * math.cos(t), -s_ * math.sin(t) * 0.5)
        v = (s_ * 0.45 * math.sin(t + 0.6), s_ * 0.9)
        film(cv, x, y, u, v, face='gold' if i % 2 else 'silver', grid=0, sh=0.4, ol=0.6, glint=(i % 3 == 0))
    rng = cv.rng
    pts = [(x + rng.normal(0, 0.03), y + rng.normal(0, 0.03) + 0.06, rng.uniform(0, 180)) for (x, y) in path[1:-1] for _ in range(2)]
    flecks(cv, pts, mw(0.016, 0.008), sparkle=0.5)


@building('stellar', 'space', frame='steel', stars=15)
def hz_sw_feat_veil(cv):
    # the Sun's disc seen through a dark hexagonal lattice of collectors, its light dimmed to deep orange, gold glints
    # at the lattice nodes
    cx, cy, r = 0.50, 0.52, 0.40
    disc = sun(cv, cx, cy, r, glow=0.4, dim=0.55, halo=0.7)
    edge, node, cid = hexgrid(0.085, mw(0.016, 0.007), ang=8, ox=0.5, oy=0.5)
    # each cell a dark translucent film, a few left open (brighter)
    open_ = ((cid * 2654435761) % 7 == 0).astype(np.float32)
    cv.mul(disc * (1 - open_) * (1 - edge), 0.35)
    cv.over('#140a06', edge * disc * 0.92)
    cv.glow(node * disc, '#ffc860', 0.012, 0.8)
    cv.over('#ffe08a', node * disc)
    cv.add('#ff8a2a', sub(blur(disc, 0.02), disc) * 0.4)


@building('stellar', 'space', frame='steel', stars=30)
def hz_sw_feat_quarry(cv):
    # a stepped dark pit cut into pale grey cratered ground, a long thin rail launcher rising from its rim, a stream of
    # small ore pellets flying off into black space
    hz = 0.42
    mercury_ground(cv, hz, craters=7)
    terraced_pit(cv, 0.38, 0.72, 0.30, 0.13, steps=4)
    mass_driver(cv, 0.58, 0.66, 0.80, 0.26, mw(0.030, 0.012), coils=5)
    S(cv, poly([(0.54, 0.70), (0.66, 0.70), (0.62, 0.62), (0.56, 0.62)]), '#6a727e', bv=0.006, sh=0.3)
    for k in range(4):
        t = (k + 1) / 4.0
        glowdot(cv, 0.80 + 0.11 * t, 0.26 - 0.17 * t, mw(0.020 - 0.003 * k, 0.008 - 0.001 * k), '#ffd8a0', 1.0)


# ===================================================================================== unit
@unit('space', 'stellar', stars=45)
def hz_sw_collector_cohort(cv):
    # a stubby carrier craft (lower left), its open bay holding a folded stack of films; from its bow an accordion of
    # wide gold and silver films unfolds in a zigzag towards the upper right; two thrusters glowing at the stern
    a = math.radians(18)
    ca, sa = math.cos(a), math.sin(a)

    def P(u, v, cx=0.28, cy=0.70):
        return (cx + u * ca + v * sa, cy - u * sa + v * ca)
    # the accordion: sheets hinged edge to edge, alternately steep and flat, each a little larger
    hx, hy = P(0.19, -0.04)
    depth = (0.050, 0.050)                       # half the sheet's width, seen running into the picture
    for k, (ang, L) in enumerate(((80, 0.13), (20, 0.16), (80, 0.17), (20, 0.18))):
        t = math.radians(ang)
        dx, dy = L * math.cos(t), -L * math.sin(t)
        film(cv, hx + dx / 2 + depth[0], hy + dy / 2 + depth[1], (dx / 2, dy / 2), depth,
             face='gold' if k % 2 == 0 else 'silver', grid=2, sh=0.35, ol=0.6, glint=(k == 1))
        hx, hy = hx + dx, hy + dy
    # the hull: a squat service module at the stern, a wider bay section, a short bow collar
    S(cv, poly([P(-0.08, -0.085), P(0.16, -0.085), P(0.20, -0.05), P(0.20, 0.05), P(0.16, 0.085), P(-0.08, 0.085)]),
      lingrad('#eef2f6', '#4a525e', P(0, -0.09), P(0, 0.09)), bv=0.014, gl=0.6, sh=0.45, ol=0.6)
    S(cv, poly([P(-0.24, -0.065), P(-0.08, -0.065), P(-0.08, 0.065), P(-0.24, 0.065)]),
      lingrad('#c8ccd4', '#2e343c', P(0, -0.07), P(0, 0.07)), bv=0.012, gl=0.5, sh=0.3, ol=0.6)
    # the folded stack in the bay: thin alternating gold / silver layers
    for k in range(7):
        v0 = -0.060 + k * 0.0172
        col = GOLD_F[1] if k % 2 == 0 else SILV_F[0]
        cv.over(col, poly([P(-0.04, v0), P(0.14, v0), P(0.14, v0 + 0.012), P(-0.04, v0 + 0.012)]))
    D(cv, union(line([P(-0.045, -0.066), P(-0.045, 0.066)], mw(0.010, 0.004)), line([P(0.145, -0.066), P(0.145, 0.066)], mw(0.010, 0.004))), '#8a929e')
    for v in (-0.035, 0.035):
        x, y = P(-0.26, v)
        S(cv, ell(x, y, mw(0.026, 0.012)), '#4a5058', bv=0.004, sh=0.1)
        cv.glow(ell(*P(-0.29, v), mw(0.022, 0.01)), '#7ad0ff', 0.05, 0.9)


if __name__ == '__main__':
    run(__name__, ICONS, 'r16_mf', procs=4)
