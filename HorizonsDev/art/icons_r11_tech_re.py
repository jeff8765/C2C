"""Round 11 "Grandeur" - technology icons of thread RE (the Feast), painter r11-art-t2.

    python icons_r11_tech_re.py [ids] [--procs 4]      -> art/out/r11_tech_re/icon, big, sheets, lint
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
T = 'RE'


def scale_pts(pts, cx, cy, k):
    return [(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in pts]


def burst(cv, x, y, r, col, n=14, w=None):
    """a firework burst: radial streaks with bright tips"""
    w = w or mw(0.012, 0.005)
    segs = [((x + r * 0.25 * math.cos(a), y + r * 0.25 * math.sin(a)), (x + r * math.cos(a), y + r * math.sin(a)))
            for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    cv.glow(ell(x, y, r * 0.5), col, r * 0.6, 0.6)
    cv.add(col, lines(segs, w) * 0.95)
    for (_, (tx, ty)) in segs:
        cv.add(lighten(col, 0.6), ell(tx, ty, r * 0.07))


# ------------------------------------------------------------------------------------------------ ancient
@tech('ancient', thread=T)
def hz_tech_new_year_festivals(cv):
    # the god's statue carried in procession through a gate of blue glazed brick (Babylon's Akitu)
    lapis = '#2a4aa8'
    door = union(rect(0.33, 0.42, 0.67, 0.77), ell(0.5, 0.42, 0.17, 0.15))
    wall = union(rect(0.10, 0.22, 0.90, 0.76), *[rect(x, 0.15, x + 0.07, 0.23) for x in np.arange(0.10, 0.86, 0.105)])
    S(cv, sub(wall, door), vgrad('#3a62c8', '#1a2a70', 0.15, 0.76), bv=0.012, gl=0.3, sh=0.45)
    cv.over('#7a9ae0', lines([((0.10, y), (0.90, y)) for y in np.arange(0.27, 0.76, 0.05)], mw(0.006, 0.0025)) * sub(wall, door) * 0.45)
    D(cv, sub(union(rect(0.10, 0.24, 0.90, 0.265), rect(0.10, 0.70, 0.90, 0.725)), door), '#e8c050')
    for x in (0.17, 0.25, 0.75, 0.83):                                  # rosettes of the frieze
        D(cv, star(x, 0.34, 0.03, 8, 0.55), '#f4ead0')
        D(cv, ell(x, 0.34, 0.012), '#e8a030')
    cv.over('#140e08', door)
    cv.glow(ell(0.5, 0.56, 0.1, 0.16), '#ffcc60', 0.08, 0.5)
    # the statue: robed body, beard, the horned crown of divinity
    gold = vgrad('#fff0a0', '#b07a1a', 0.30, 0.76)
    S(cv, poly([(0.44, 0.48), (0.56, 0.48), (0.61, 0.76), (0.39, 0.76)]), gold, bv=0.02, gl=0.7, sh=0.4)
    S(cv, ell(0.5, 0.445, 0.05, 0.05), gold, bv=0.015, gl=0.7, sh=0.3)
    D(cv, poly([(0.46, 0.46), (0.54, 0.46), (0.525, 0.56), (0.475, 0.56)]), '#1e2a6a')
    D(cv, rect(0.43, 0.60, 0.57, 0.63), '#1e2a6a')
    for y in (0.32, 0.37):                                                # the horns of divinity
        for k in (-1, 1):
            S(cv, taper(bez((0.5 + k * 0.03, y + 0.02), (0.5 + k * 0.12, y + 0.02), (0.5 + k * 0.13, y - 0.05), 10), 0.026, 0.008), '#f0d060', bv=0.006, gl=0.8, sh=0.3)
    S(cv, poly([(0.455, 0.41), (0.545, 0.41), (0.535, 0.27), (0.465, 0.27)]), gold, bv=0.01, gl=0.8, sh=0.3)
    S(cv, ell(0.5, 0.265, 0.035, 0.018), '#f0d060', bv=0.006, gl=0.8, sh=0.2)
    # the carrying poles
    S(cv, rect(0.18, 0.76, 0.82, 0.80), '#7a4a24', bv=0.008, gl=0.4, sh=0.4)
    for x in (0.18, 0.82):
        S(cv, ell(x, 0.78, 0.022), GOLD, bv=0.008, gl=0.7, sh=0.2)


# ------------------------------------------------------------------------------------------------ classical
@tech('classical', thread=T)
def hz_tech_civic_festivals(cv):
    # a Panathenaic prize amphora: black-figure runner on terracotta, an olive sprig
    cx = 0.48
    prof = [(0.12, 0.085), (0.30, 0.08), (0.36, 0.17), (0.48, 0.215), (0.60, 0.20), (0.72, 0.14), (0.80, 0.07), (0.84, 0.06)]
    body = poly([(cx + w, y) for y, w in prof] + [(cx - w, y) for y, w in reversed(prof)])
    terra = rgrad(cx - 0.08, 0.40, 0.4, '#f09a58', '#9a3e14')
    for k in (-1, 1):                                                   # handles
        S(cv, line(bez((cx + k * 0.075, 0.18), (cx + k * 0.25, 0.17), (cx + k * 0.17, 0.36), 16), mw(0.03, 0.012)), '#1a1410', bv=0.008, gl=0.5, sh=0.35)
    S(cv, body, terra, bv=0.04, gl=0.5, sh=0.45)
    S(cv, union(rect(cx - 0.12, 0.84, cx + 0.12, 0.88), rect(cx - 0.11, 0.10, cx + 0.11, 0.13)), '#1a1410', bv=0.008, gl=0.6, sh=0.3)
    cv.over('#1a1410', union(rect(0, 0.12, 1, 0.31), rect(0, 0.68, 1, 0.86)) * body * 0.95)          # black neck and foot
    cv.over('#f09a58', lines([((cx - 0.06, 0.26), (cx + 0.06, 0.26))], mw(0.008, 0.003)) * 0.8)
    for x in np.arange(cx - 0.17, cx + 0.18, 0.04):                     # tongue pattern on the shoulder
        cv.over('#1a1410', ell(x, 0.335, 0.012, 0.02) * body * 0.9)
    # the runner (black figure)
    blk = '#140e0a'
    m = union(ell(0.485, 0.405, 0.03),
              lines([[(0.48, 0.44), (0.465, 0.55)], [(0.465, 0.55), (0.535, 0.60), (0.555, 0.68)], [(0.465, 0.55), (0.415, 0.61), (0.36, 0.60)],
                     [(0.478, 0.46), (0.54, 0.49), (0.565, 0.44)], [(0.478, 0.46), (0.42, 0.45), (0.39, 0.50)]], mw(0.026, 0.01)))
    cv.over(blk, m)
    # olive sprig
    stem = bez((0.12, 0.90), (0.14, 0.66), (0.26, 0.54), 14)
    thin(cv, line(stem, mw(0.012, 0.005)), '#5a4a2a')
    for i, (x, y) in enumerate(stem[2::2]):
        k = 1 if i % 2 else -1
        S(cv, X.leaf(x + k * 0.03, y, 0.09, 30 if k > 0 else 150), '#6a8a3a', bv=0.012, gl=0.4, sh=0.3)


# ------------------------------------------------------------------------------------------------ medieval
@tech('medieval', thread=T)
def hz_tech_carnival_season(cv):
    # a gilded Venetian half-mask on a stick, the tricorn above, a crimson ribbon
    pts = [(0.18, 0.40), (0.34, 0.43), (0.5, 0.47), (0.66, 0.43), (0.82, 0.40), (0.78, 0.54), (0.64, 0.64), (0.52, 0.60),
           (0.48, 0.60), (0.36, 0.64), (0.22, 0.54)]
    for k, (a, b) in enumerate((((0.24, 0.55), (0.10, 0.84)), ((0.76, 0.55), (0.66, 0.86)))):
        thin(cv, line(bez(a, ((a[0] + b[0]) / 2 - 0.08, (a[1] + b[1]) / 2), b, 14), mw(0.03, 0.012)), '#a8182a', sh=0.3)
    S(cv, line([(0.30, 0.60), (0.18, 0.92)], mw(0.026, 0.01)), GOLD, bv=0.008, gl=0.8, sh=0.4)          # the handle
    S(cv, poly(scale_pts(pts, 0.5, 0.52, 1.1)), vgrad('#fff0a0', '#b07a1a', 0.36, 0.66), bv=0.015, gl=0.8, sh=0.45)
    eyes = union(rot(ell(0.38, 0.505, 0.07, 0.035), -12, 0.38, 0.505), rot(ell(0.62, 0.505, 0.07, 0.035), 12, 0.62, 0.505))
    S(cv, sub(poly(pts), eyes), rgrad(0.42, 0.44, 0.4, '#ffffff', '#c8ccd8'), bv=0.025, gl=0.9, sh=0, ol=0.5)
    cv.over('#1a0c14', eyes)
    for k in (-1, 1):                                                     # gilded scrolls on the cheeks
        D(cv, arc(0.5 + k * 0.17, 0.57, 0.05, 0.03, 180, 360, mw(0.012, 0.005)), '#d8a030')
    D(cv, arc(0.5, 0.44, 0.06, 0.03, 200, 340, mw(0.012, 0.005)), '#d8a030')
    # the tricorn
    S(cv, union(ell(0.5, 0.25, 0.15, 0.09), poly([(0.20, 0.32), (0.5, 0.16), (0.80, 0.32), (0.5, 0.37)])), '#1c1820', bv=0.02, gl=0.5, sh=0.4)
    D(cv, line([(0.21, 0.32), (0.5, 0.365), (0.79, 0.32)], mw(0.014, 0.006)), GOLD)
    S(cv, ell(0.5, 0.32, 0.03), '#a8182a', bv=0.008, gl=0.6, sh=0.2)


# ------------------------------------------------------------------------------------------------ renaissance
@tech('renaissance', thread=T)
def hz_tech_pleasure_gardens(cv):
    # Vauxhall by night: through an arch of clipped hedge, fireworks over the lamp-hung gravel walk
    outer = union(rect(0.08, 0.42, 0.92, 0.90), ell(0.5, 0.42, 0.42, 0.34) * band(-9, 0.42))
    inner = union(rect(0.22, 0.44, 0.78, 0.90), ell(0.5, 0.44, 0.28, 0.24) * band(-9, 0.44))
    S(cv, sub(outer, inner), vgrad('#5a9a40', '#1e4a1e', 0.08, 0.90), bv=0.03, gl=0.3, sh=0.45)
    cv.over('#2a5a24', blur(sub(outer, inner) * np.clip(noise(cv.rng, 40, 2) - 0.45, 0, 1) * 2, 0.004) * 0.6)
    cv.over(vgrad('#0e1640', '#2a3a7a', 0.18, 0.74), inner)
    K.stars(cv, 12, region=lambda x, y: 0.24 < x < 0.76 and 0.2 < y < 0.6)
    burst(cv, 0.46, 0.36, 0.14, '#ffd060', n=16)
    burst(cv, 0.64, 0.30, 0.07, '#ff7050', n=10)
    burst(cv, 0.32, 0.30, 0.055, '#a0e0ff', n=9)
    cv.over(vgrad('#e8d8a0', '#c8a860', 0.64, 0.90), poly([(0.46, 0.64), (0.54, 0.64), (0.78, 0.90), (0.22, 0.90)]))     # the gravel walk
    S(cv, sub(outer, inner) * band(0.88, 2), '#1e4a1e', bv=0.0, gl=0, sh=0, ol=0)
    for a_ in np.linspace(185, 355, 9):                                       # lamps hung round the arch
        x, y = 0.5 + 0.30 * math.cos(math.radians(a_)), 0.44 + 0.26 * math.sin(math.radians(a_))
        glowdot(cv, x, y + 0.02, 0.018, '#ffcf60', 0.9)
    for y in (0.54, 0.66, 0.78):
        for x in (0.20, 0.80):
            glowdot(cv, x, y, 0.016, '#ffcf60', 0.9)


# ------------------------------------------------------------------------------------------------ industrial
@tech('industrial', thread=T)
def hz_tech_world_exhibitions(cv):
    # a palace of iron and glass: the long nave and the barrel-vaulted transept, pennants along the ridge
    glass = vgrad('#e4f4ff', '#6a9ac0', 0.30, 0.78)
    nave = union(rect(0.07, 0.50, 0.93, 0.76), rect(0.13, 0.42, 0.87, 0.51))
    vault = union(ell(0.5, 0.46, 0.22, 0.22) * band(-9, 0.46), rect(0.28, 0.45, 0.72, 0.76))
    S(cv, nave, glass, bv=0.012, gl=0.7, sh=0.45)
    S(cv, vault, glass, bv=0.02, gl=0.8, sh=0.3)
    iron = '#3a4250'
    grid = lines([((x, 0.40), (x, 0.76)) for x in np.arange(0.10, 0.92, 0.035)] + [((0.05, y), (0.95, y)) for y in (0.51, 0.59, 0.67)], mw(0.006, 0.0025))
    cv.over(iron, grid * union(nave, vault) * 0.7)
    for i in range(9):                                                      # the vault's ribs
        a = 180 + 22.5 * i
        cv.over(iron, line([(0.5 + 0.10 * math.cos(math.radians(a)), 0.46 + 0.10 * math.sin(math.radians(a))),
                            (0.5 + 0.22 * math.cos(math.radians(a)), 0.46 + 0.22 * math.sin(math.radians(a)))], mw(0.007, 0.003)) * 0.8)
    S(cv, ring(0.5, 0.46, 0.22, 0.22, mw(0.016, 0.006)) * band(-9, 0.46), '#d8dce4', bv=0.004, gl=0.6, sh=0)
    D(cv, ell(0.5, 0.46, 0.10) * band(-9, 0.46), '#f6fbff')
    D(cv, rect(0.44, 0.62, 0.56, 0.76), '#2a3444', depth=-1)                     # the great door
    S(cv, rect(0.04, 0.76, 0.96, 0.79), '#8a8478', bv=0.006, sh=0.3)
    for x, y in ((0.18, 0.42), (0.34, 0.27), (0.5, 0.24), (0.66, 0.27), (0.82, 0.42)):
        thin(cv, line([(x, y), (x, y - 0.12)], mw(0.008, 0.003)), '#2a2a2a', sh=0.2)
        S(cv, poly([(x, y - 0.12), (x + 0.07, y - 0.10), (x, y - 0.075)]), '#d8282a', bv=0.004, gl=0.4, sh=0.2)


# ------------------------------------------------------------------------------------------------ atomic
@tech('atomic', thread=T)
def hz_tech_mega_events(cv):
    # a white festival tower with a golden sun face rising through the lattice roof (Osaka, 1970)
    roof = union(rect(0.04, 0.50, 0.30, 0.57), rect(0.70, 0.50, 0.96, 0.57))
    S(cv, roof, '#d8dce2', bv=0.008, gl=0.4, sh=0.4)
    cv.over('#7a8a98', lines([((x, 0.50), (x + 0.035, 0.57)) for x in np.arange(0.04, 0.96, 0.035)] +
                             [((x + 0.035, 0.50), (x, 0.57)) for x in np.arange(0.04, 0.96, 0.035)], mw(0.006, 0.0025)) * roof * 0.8)
    tower = union(poly([(0.42, 0.20), (0.58, 0.20), (0.66, 0.88), (0.34, 0.88)]),
                  line(bez((0.43, 0.46), (0.28, 0.46), (0.24, 0.32), 12), mw(0.06, 0.024)),
                  line(bez((0.57, 0.46), (0.72, 0.46), (0.76, 0.32), 12), mw(0.06, 0.024)))
    S(cv, tower, hgrad('#ffffff', '#b8c0c8', 0.34, 0.66), bv=0.03, gl=0.6, sh=0.45)
    cv.over('#d8282a', lines([[(0.44, 0.52), (0.52, 0.58), (0.46, 0.66), (0.56, 0.74), (0.50, 0.86)],
                              [(0.30, 0.34), (0.36, 0.42), (0.42, 0.44)], [(0.70, 0.34), (0.64, 0.42), (0.58, 0.44)]], mw(0.012, 0.005)) * tower * 0.9)
    S(cv, ell(0.5, 0.20, 0.11), rgrad(0.47, 0.16, 0.14, '#fff6b0', '#c88a10'), bv=0.03, gl=0.8, sh=0.4)
    for a in range(0, 360, 30):                                                 # the sun's rays
        cv.over('#c88a10', line([(0.5 + 0.115 * math.cos(math.radians(a)), 0.20 + 0.115 * math.sin(math.radians(a))),
                                 (0.5 + 0.14 * math.cos(math.radians(a)), 0.20 + 0.14 * math.sin(math.radians(a)))], mw(0.012, 0.005)))
    D(cv, union(ell(0.46, 0.185, 0.018, 0.01), ell(0.54, 0.185, 0.018, 0.01), arc(0.5, 0.215, 0.03, 0.012, 20, 160, mw(0.01, 0.004))), '#5a3a0a')
    S(cv, rect(0.04, 0.565, 0.96, 0.585), '#9aa4ae', bv=0.004, sh=0.3)


# ------------------------------------------------------------------------------------------------ transhuman
@tech('transhuman', thread=T)
def hz_tech_station_festivals(cv):
    # a feast in a habitat ring: the long table under paper garlands, stars and the planet in the big window
    cv.over(vgrad('#c8ccd4', '#6a7080', 0.0, 1.0), rect(-1, -1, 2, 2))
    win = ell(0.5, 0.40, 0.36, 0.26)
    cv.over('#05081a', win)
    K.stars(cv, 22, region=lambda x, y: ((x - 0.5) / 0.36) ** 2 + ((y - 0.40) / 0.26) ** 2 < 1)
    cv.over(rgrad(0.36, 0.56, 0.30, '#5aa0e0', '#0a2a5a'), ell(0.40, 0.70, 0.34) * win)
    S(cv, ring(0.5, 0.40, 0.36, 0.26, mw(0.035, 0.014)), '#e8ecf0', bv=0.012, gl=0.7, sh=0.4)
    cols = ('#e84a4a', '#f0c040', '#4ac0e0', '#a0e060', '#e870c0')
    gar = bez((0.10, 0.20), (0.5, 0.44), (0.90, 0.20), 18)
    thin(cv, line(gar, mw(0.008, 0.003)), '#f4f0e0', sh=0)
    for i, (x, y) in enumerate(gar[1:-1:2]):
        S(cv, poly([(x - 0.025, y), (x + 0.025, y), (x, y + 0.06)]), cols[i % 5], bv=0.004, gl=0.4, sh=0.2, ol=0.4)
    # the table: white cloth, plates, a cake with candles, cups
    S(cv, poly([(0.06, 0.66), (0.94, 0.66), (0.98, 0.76), (0.02, 0.76)]), '#f6f2e8', bv=0.01, gl=0.4, sh=0.45)
    S(cv, rect(0.02, 0.76, 0.98, 0.84), vgrad('#f0e8d8', '#b8a888', 0.76, 0.84), bv=0.008, gl=0.2, sh=0.4)
    for x in (0.14, 0.30, 0.70):
        D(cv, ell(x, 0.71, 0.06, 0.022), '#d8dce4')
    S(cv, union(rect(0.42, 0.58, 0.58, 0.70), ell(0.5, 0.70, 0.08, 0.02), ell(0.5, 0.58, 0.08, 0.02)), '#f0c890', bv=0.012, gl=0.5, sh=0.35)
    D(cv, ell(0.5, 0.58, 0.08, 0.02), '#fff4f0')
    for x in (0.46, 0.5, 0.54):
        D(cv, rect(x - 0.006, 0.53, x + 0.006, 0.58), '#e84a4a')
        glowdot(cv, x, 0.52, 0.01, '#ffd060', 0.9)
    for x in (0.22, 0.84):
        S(cv, union(rect(x - 0.02, 0.62, x + 0.02, 0.70), ell(x, 0.62, 0.02, 0.008)), '#c8e0f0', bv=0.006, gl=0.8, sh=0.3)


if __name__ == '__main__':
    run('icons_r11_tech_re', ICONS, 'r11_tech_re', procs=4)
