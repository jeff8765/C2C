"""Round 15 "The Long Voyages" - batch LP: 6 shared story pictures, of content/r15/staging/LP/_work/art_LP.tsv.
Painter r14-art-t5, 2026-12-06. Same convention as LS (round 11's @event: 256 x 256, wooden frame).
The daughter worlds' ground is plain (no invented surface of a real planet: these pictures serve every star).

    $env:PAINT_MODE='event'; python icons_r15_lp.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r15_lp/event
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import bez3                                                # noqa: F401
from icons_r11_wm import figure                                                  # noqa: F401
from icons_r15_lk import R, star_disc, star_point, body_disc, hull, dome, red_sky, plain_ground, WARM  # noqa: F401
from icons_r15_ls import seedship, dark_room                                     # noqa: F401
from icons_r15_lh import radio_dish                                              # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05


@event('space', 'transhuman', stars=70)
def hz_lp_second_town(cv):
    # (brief of 09:55) in black space: a new wheel habitat half built from curved hull plates, beside the long worldship
    # partly stripped to its ribs; small tugs and suited figures ferry plates and crates of soil; a dim star aside
    star_disc(cv, 0.88, 0.12, 0.03, '#ff8a4a', glow=3.0)
    # the worldship along the top: plated bow, bare ribs behind
    S(cv, rrect(0.02, 0.16, 0.42, 0.28, 0.05), vgrad('#c8904a', '#5a3a1e', 0.16, 0.28), bv=0.02, gl=0.5, sh=0.15, ol=0.4)
    cv.over('#8a7a6a', lines([((x, 0.16), (x, 0.28)) for x in np.arange(0.44, 0.80, 0.035)] + [((0.42, 0.17), (0.80, 0.17)), ((0.42, 0.27), (0.80, 0.27)),
                             ((0.42, 0.22), (0.80, 0.22))], 0.005))
    for x in (0.10, 0.22, 0.34):
        cv.glow(R(x, 0.21, x + 0.02, 0.23), WARM, 0.01, 0.6)
    # the wheel: plated on its left half, an open frame on its right
    cx, cy, rx, ry, th = 0.46, 0.66, 0.36, 0.22, 0.07
    rim = sub(ell(cx, cy, rx, ry), ell(cx, cy, rx - th, ry - th * 0.62))
    plated = rim * R(-1, -1, cx + 0.04, 2)
    S(cv, plated, vgrad('#c8a070', '#5a4028', cy - ry, cy + ry), bv=0.02, gl=0.5, sh=0.3, ol=0.5)
    cv.over('#4a3420', lines([((cx + rx * math.cos(t), cy + ry * math.sin(t)), (cx + (rx - th) * math.cos(t), cy + (ry - th * 0.62) * math.sin(t)))
                              for t in np.linspace(1.6, 4.7, 9)], 0.004) * plated * 0.8)
    frame = sub(rim, plated)
    cv.over('#b8c0ca', sub(frame, sub(ell(cx, cy, rx - 0.012, ry - 0.008), ell(cx, cy, rx - th + 0.012, ry - th * 0.62 + 0.008))))
    cv.over('#b8c0ca', lines([((cx + rx * math.cos(t), cy + ry * math.sin(t)), (cx + (rx - th) * math.cos(t), cy + (ry - th * 0.62) * math.sin(t)))
                              for t in np.linspace(-1.5, 1.5, 9)], 0.004))
    for t in (0.6, 2.2, 3.8, 5.4):
        cv.over('#8a929e', line([(cx, cy), (cx + (rx - th) * math.cos(t), cy + (ry - th * 0.62) * math.sin(t))], 0.008))
    S(cv, ell(cx, cy, 0.05, 0.035), '#8a929e', bv=0.01, gl=0.5, sh=0.2)
    for t in (2.4, 3.3, 4.2):
        glowdot(cv, cx + (rx - th / 2) * math.cos(t), cy + (ry - th * 0.31) * math.sin(t), 0.008, WARM, 0.9)
    # tugs carrying a plate and a crate, suited figures
    for (x, y, load) in ((0.70, 0.40, 'plate'), (0.20, 0.42, 'crate')):
        S(cv, R(x - 0.035, y - 0.02, x + 0.035, y + 0.02), '#d8dce4', bv=0.006, gl=0.6, sh=0.3)
        glowdot(cv, x - 0.04, y, 0.006, '#8ad8ff', 0.9)
        if load == 'plate':
            S(cv, sub(ell(x + 0.02, y + 0.09, 0.09, 0.05), ell(x + 0.02, y + 0.11, 0.09, 0.05)), '#c8a070', bv=0.008, gl=0.5, sh=0.2)
        else:
            S(cv, R(x - 0.03, y + 0.03, x + 0.03, y + 0.08), '#8a6a3a', bv=0.006, gl=0.3, sh=0.2)
            cv.over('#4a3020', R(x - 0.025, y + 0.03, x + 0.025, y + 0.04))
        cv.over('#c8ccd4', line([(x, y + 0.02), (x, y + 0.04)], 0.003))
    for (x, y, d) in ((0.84, 0.62, -1), (0.92, 0.74, -1)):
        figure(cv, x, y, 0.12, d=d, pose='carry', coat='#e8e4dc', legs='#d8d4cc', skin='#c8d0d8', hat='skull', hatc='#e8ecf0')
    S(cv, R(0.80, 0.50, 0.86, 0.54), '#8a6a3a', bv=0.004, gl=0.3, sh=0.2)


@event('lab', 'transhuman')
def hz_lp_ship_children(cv):
    # young people sitting on the floor round a tall slender robot with soft hands, holding up a tablet with a picture
    # of Earth; shelves of seed boxes and incubators behind
    for y in (0.16, 0.34):
        S(cv, R(0.02, y + 0.10, 0.98, y + 0.12), '#c8d4cc', bv=0.004, sh=0.2)
        for x in np.arange(0.04, 0.96, 0.09):
            S(cv, rrect(x, y + 0.02, x + 0.07, y + 0.10, 0.01), '#e8f0ec' if int(x * 100) % 2 else '#d8e8f0', bv=0.006, gl=0.5, sh=0.2, ol=0.35)
            glowdot(cv, x + 0.06, y + 0.04, 0.005, '#7ae8a0', 0.8)
    # the robot
    rx = 0.50
    S(cv, rrect(rx - 0.05, 0.36, rx + 0.05, 0.70, 0.04), vgrad('#ffffff', '#a8b4bc', 0.36, 0.70), bv=0.02, gl=0.6, sh=0.35, ol=0.45)
    S(cv, ell(rx, 0.30, 0.06, 0.065), '#f4f8f8', bv=0.02, gl=0.6, sh=0.3, ol=0.45)
    S(cv, rrect(rx - 0.04, 0.28, rx + 0.04, 0.32, 0.015), '#2a3a44', bv=0.004, gl=0.6, sh=0.1)
    cv.over('#7ae8d0', ells([(rx - 0.018, 0.30, 0.007, 0.007), (rx + 0.018, 0.30, 0.007, 0.007)]))
    for k in (-1, 1):
        limb(cv, [(rx + k * 0.035, 0.70), (rx + k * 0.04, 0.92)], 0.03, '#c8d0d6')
    limb(cv, [(rx - 0.05, 0.40), (rx - 0.12, 0.30), (rx - 0.14, 0.22)], 0.022, '#d8e0e4')
    limb(cv, [(rx + 0.05, 0.40), (rx + 0.12, 0.30), (rx + 0.14, 0.22)], 0.022, '#d8e0e4')
    S(cv, R(rx - 0.16, 0.08, rx + 0.16, 0.24), '#2a2e36', bv=0.008, gl=0.5, sh=0.3)
    cv.over('#06081a', R(rx - 0.145, 0.095, rx + 0.145, 0.225))
    K.planet(cv, rx, 0.16, 0.05, 'earth', light=(-0.6, -0.5))
    for k in (-1, 1):
        S(cv, ell(rx + k * 0.15, 0.22, 0.02), '#e8eef0', bv=0.006, gl=0.5, sh=0.2)
    # the young people sitting round
    for (x, d, s, coat, hat) in ((0.12, 1, 0.26, '#d86a4a', 'hair'), (0.27, 1, 0.24, '#4a8ad8', 'bun'), (0.73, -1, 0.25, '#6aa848', 'hair'),
                                  (0.88, -1, 0.27, '#d8a83a', 'long')):
        figure(cv, x, 0.96, s, d=d, pose='sit', coat=coat, legs='#3a4a5a', skin=SKINS[int(x * 10) % 4], hat=hat)


@event('night', 'transhuman', tod='night', horizon=0.66, ground='#1a2030')
def hz_lp_receivers(cv):
    # night: a large dish on a hill aimed up at the stars, a faint red star circled high; at its foot a lit hall with
    # tall windows, people inside watching a big screen with a single thin green line
    star_point(cv, 0.24, 0.14, 0.006, '#ff5a3a', 0.8, spikes=False)
    cv.over('#c84a3a', ring(0.24, 0.14, 0.03, 0.03, 0.004) * 0.8)
    hill = ell(0.70, 0.86, 0.50, 0.26) * band(-1, 0.86)
    cv.over('#141a26', hill)
    radio_dish(cv, 0.72, 0.62, 0.48, ang=-28)
    S(cv, R(0.04, 0.60, 0.62, 0.92), vgrad('#3a3e48', '#22252c', 0.60, 0.92), bv=0.01, gl=0.3, sh=0.4)
    S(cv, poly([(0.02, 0.60), (0.64, 0.60), (0.58, 0.55), (0.08, 0.55)]), '#2a2e36', bv=0.006, sh=0.2)
    for x in np.arange(0.08, 0.60, 0.085):
        w = R(x, 0.64, x + 0.05, 0.86)
        cv.over(vgrad('#ffe0a0', '#e8a050', 0.64, 0.86), w)
        cv.glow(w, WARM, 0.02, 0.4)
    # the big screen seen through the middle windows, the thin green line, people in silhouette
    cv.over('#06080a', R(0.25, 0.66, 0.42, 0.76))
    cv.over('#6aff7a', line([(0.26, 0.72), (0.41, 0.715)], 0.004))
    for (x, s) in ((0.14, 0.14), (0.20, 0.12), (0.32, 0.13), (0.48, 0.14), (0.54, 0.12)):
        figure(cv, x, 0.88, s, d=1 if x < 0.33 else -1, pose='stand', coat='#3a2a20', legs='#2a1e18', skin='#3a2a20', hat='hair', hatc='#2a1e18')


@event('space', 'transhuman', **dict(stars=80))
def hz_lp_instruments(cv):
    # close up on the front of a long hull: a small round instrument plate with a grid of tiny craters, lit by one
    # bright star; behind, the black sky with the nearest stars marked by thin rings
    for (x, y) in ((0.16, 0.18), (0.40, 0.10), (0.84, 0.26)):
        star_point(cv, x, y, 0.005, '#fff4e0', 0.8, spikes=False)
        cv.over('#8ac8ff', ring(x, y, 0.028, 0.028, 0.003) * 0.7)
    star_point(cv, 0.90, 0.08, 0.012, '#fff8e8', 1.0)
    S(cv, poly([(XL, 0.60), (0.70, 0.46), (1.10, 0.50), (1.10, 1.10), (XL, 1.10)]), vgrad('#b8c0ca', '#3a4048', 0.46, 1.0), bv=0.03, gl=0.5, sh=0.3)
    cv.over('#5a626e', lines([((x, 0.5 + (0.70 - x) * 0.16), (x - 0.10, 1.05)) for x in np.arange(0.0, 1.1, 0.14)], 0.004) * 0.5)
    cx, cy, r = 0.50, 0.72, 0.17
    S(cv, ell(cx, cy, r + 0.02, (r + 0.02) * 0.7), '#5a626e', bv=0.012, gl=0.4, sh=0.4)
    plate = ell(cx, cy, r, r * 0.7)
    S(cv, plate, rgrad(cx + 0.05, cy - 0.06, r * 1.5, '#f4f6f8', '#8a929e'), bv=0.02, gl=0.8, sh=0.2)
    cv.over('#6a727e', lines([((cx - r + k * r / 4, cy - r), (cx - r + k * r / 4, cy + r)) for k in range(1, 8)] +
                             [((cx - r, cy - r * 0.7 + k * r * 0.7 / 4), (cx + r, cy - r * 0.7 + k * r * 0.7 / 4)) for k in range(1, 8)], 0.003) * plate * 0.6)
    rng = cv.rng
    for _ in range(14):
        a, d = rng.random() * 6.283, math.sqrt(rng.random()) * 0.85
        x, y = cx + r * d * math.cos(a), cy + r * 0.7 * d * math.sin(a)
        D(cv, ell(x, y, 0.006 + 0.005 * rng.random()), '#5a626e', bv=0.003, depth=-1, ol=0.2)
    cv.add('#fff8e8', blur(ell(cx + 0.06, cy - 0.06, 0.08, 0.04), 0.03) * plate * 0.4)


@event('orbit', 'transhuman', stars=60)
def hz_lp_rival_sail(cv):
    # from a crowded observation deck, people watch a distant starship of another shape (a slim spindle behind a wide
    # round shield) leave towards a star; an unfinished ship frame in a dock with idle cranes in the foreground
    # fix pass: the departing ship larger - a slim spindle behind a wide round shield, drive glow at its tail
    star_point(cv, 0.92, 0.08, 0.010, '#fff0d0', 0.9)
    ang = 17
    a = math.radians(ang)
    tx, ty = 0.36, 0.25
    hx, hy = tx + 0.40 * math.cos(a), ty - 0.40 * math.sin(a)
    cv.glow(ell(tx - 0.01, ty + 0.003, 0.02), '#9ad8ff', 0.05, 0.9)
    cv.over('#e8f8ff', ell(tx - 0.01, ty + 0.003, 0.012))
    mx, my = (tx + hx) / 2, (ty + hy) / 2
    spindle = rot(union(ell(mx, my, 0.20, 0.012), ell(mx - 0.16, my, 0.035, 0.02)), ang, mx, my)
    S(cv, spindle, vgrad('#f0f2f4', '#7a828e', hy - 0.02, ty + 0.02), bv=0.008, gl=0.7, sh=0.3, ol=0.45)
    shield = rot(ell(hx, hy, 0.022, 0.085), ang, hx, hy)
    S(cv, shield, rgrad(hx + 0.01, hy - 0.03, 0.10, '#ffffff', '#9aa2ae'), bv=0.012, gl=0.8, sh=0.3, ol=0.5)
    # the dock and the unfinished frame
    S(cv, R(0.00, 0.44, 0.70, 0.47), '#6a727e', bv=0.004, sh=0.2)
    cv.over('#a8b0bc', lines([((x, 0.36), (x, 0.56)) for x in np.arange(0.06, 0.64, 0.06)] + [((0.04, 0.36), (0.64, 0.36)), ((0.04, 0.56), (0.64, 0.56))], 0.006))
    for x in (0.10, 0.52):
        cv.over('#d8a040', lines([((x, 0.56), (x, 0.28)), ((x, 0.28), (x + 0.16, 0.28)), ((x + 0.14, 0.28), (x + 0.14, 0.36))], 0.008))
    # the deck: rail and window bars, the crowd
    cv.over('#1a1c22', union(band(0.70, 2), R(-0.1, -0.1, 0.02, 2), R(0.98, -0.1, 1.1, 2), band(-0.1, 0.03)))
    cv.over('#8a7a4a', R(-0.1, 0.70, 1.1, 0.72))
    for i, (x, pose) in enumerate(((0.10, 'stand'), (0.22, 'point'), (0.34, 'stand'), (0.48, 'stand'), (0.62, 'point'), (0.74, 'stand'), (0.88, 'stand'))):
        figure(cv, x, 1.0, 0.30 + 0.02 * (i % 2), d=1, pose=pose, coat=('#5a6a8a', '#8a5a3a', '#4a6a4a', '#7a4a6a', '#6a6a70')[i % 5],
               legs='#2a2a30', skin=SKINS[i % 4], hat=('hair', 'bun', 'hair', 'long')[i % 4])


@event('space', 'transhuman', stars=0)
def hz_lp_daughter_worlds(cv):
    # rounded shelters half buried in rocky ground under a large dim red sun low on the horizon, a bright flare on its
    # edge; people in light suits walking to an open shelter door; long shadows; a black, star-filled airless sky (brief of 09:55)
    hz = 0.66
    cv.fill(vgrad('#020206', '#1a0a0e', 0.0, hz))
    K.stars(cv, 60, region=lambda x, y: y < hz - 0.08)
    sx, sy, sr = 0.70, hz - 0.05, 0.22
    cv.glow(ell(sx, sy, sr), '#ff6a3a', sr * 0.8, 0.5)
    cv.over(rgrad(sx - 0.05, sy - 0.05, sr * 1.3, '#ff9a5a', '#c83a1e'), ell(sx, sy, sr, soft=1.0) * band(-1, hz))
    fx, fy = sx - sr * 0.56, sy - sr * 0.56
    flare = ell(fx, fy, 0.03, 0.022) * ell(sx, sy, sr * 1.04)
    cv.glow(flare, '#fff0c0', 0.04, 0.95)
    cv.over('#fff8e0', flare)
    plain_ground(cv, hz, col='#4a3a3a', lit='#9a5a44')
    for (x, b, rx, ry) in ((0.16, 0.80, 0.14, 0.07), (0.44, 0.76, 0.11, 0.055), (0.86, 0.84, 0.12, 0.06)):
        m = ell(x, b, rx, ry) * band(-1, b)
        S(cv, m, vgrad('#e8dcd0', '#8a6a5a', b - ry, b), bv=0.015, gl=0.5, sh=0.35, ol=0.5)
        cv.over('#4a3a3a', poly([(x - rx, b), (x + rx, b), (x + rx * 1.2, b + 0.02), (x - rx * 1.2, b + 0.02)]))
        cv.over('#000000', poly([(x - rx, b), (x - rx - 0.18, b + 0.03), (x - rx - 0.12, b + 0.05), (x + rx * 0.5, b + 0.02)]) * 0.25)
    door = R(0.42, 0.72, 0.465, 0.76)
    cv.glow(door, WARM, 0.02, 0.7)
    cv.over(WARM, door)
    for (x, s) in ((0.56, 0.20), (0.64, 0.18), (0.72, 0.19)):
        figure(cv, x, 0.94, s, d=-1, pose='walk', coat='#e8e4dc', legs='#d8d4cc', skin='#c8d0d8', hat='skull', hatc='#e8ecf0')
        cv.over('#000000', poly([(x, 0.94), (x - 0.22, 0.97), (x - 0.20, 0.98), (x + 0.02, 0.95)]) * 0.25)


if __name__ == '__main__':
    run(__name__, ICONS, 'r15_lp', procs=4)
