def hz_hafting_bench():
    cv = Canvas(1117)
    K.interior(cv, '#1f2a1c', '#6a7c4c', cx=0.5, cy=0.12)
    # split-log bench: bark front, flat top with grain
    cv.shape(rect(-0.07, 0.90, 0.0, 1.03), '#4a3220', bevel=0.02, shadow=0.3)
    cv.shape(rect(1.0, 0.90, 1.07, 1.03), '#4a3220', bevel=0.02, shadow=0.3)
    cv.shape(rrect(-0.13, 0.80, 1.13, 0.955, 0.04), mottle(cv.rng, '#5e4026', 0.25, 14), bevel=0.04, depth=1.3, shadow=0.5)
    top = rrect(-0.13, 0.27, 1.13, 0.86, 0.035)
    cv.shape(top, mottle(cv.rng, '#c4955c', 0.12, 5), bevel=0.02, depth=0.9, shadow=0.2, gloss=0.1, grad=0.1)
    grain = [[(-0.13, y), (0.2, y + 0.012 * math.sin(i * 1.7)), (0.5, y - 0.01 * math.cos(i * 2.3)), (0.8, y + 0.012 * math.sin(i * 0.9)), (1.13, y)] for i, y in enumerate(np.arange(0.305, 0.85, 0.045))]
    cv.mul(segs(grain, 0.005, soft=1.0) * top, 0.2)
    cv.mul(ring(0.16, 0.40, 0.04, 0.022, 0.006) * top, 0.3)
    # the axe: wooden haft, polished greenstone head, sinew binding
    x0, y0, x1, y1 = 0.10, 0.80, 0.70, 0.40
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux                                                                 # points down-right, towards the blade
    hx, hy = x0 + (x1 - x0) * 0.88, y0 + (y1 - y0) * 0.88

    def P(a, b):
        return (hx + ux * a + nx * b, hy + uy * a + ny * b)

    head = poly([P(-0.045, -0.15), P(0.045, -0.15), P(0.068, 0.02), P(0.112, 0.20), P(0.07, 0.262), P(0.0, 0.282), P(-0.07, 0.262), P(-0.112, 0.20), P(-0.068, 0.02)], soft=1.8)
    cv.shape(head, mottle(cv.rng, '#4f7f74', 0.18, 10), bevel=0.05, depth=1.5, gloss=0.6, shadow=0.5, sh_off=(0.014, 0.024))
    cv.add('#ffffff', poly([P(-0.095, 0.205), P(0.095, 0.205), P(0.062, 0.255), P(0.0, 0.272), P(-0.062, 0.255)], soft=1.5) * 0.25)      # ground cutting edge
    cv.shape(stick(x0, y0, x1, y1, [(0, 0.045), (0.04, 0.06), (0.6, 0.056), (0.84, 0.078), (1.0, 0.07)]), '#6a4222', bevel=0.024, depth=1.4, gloss=0.25, shadow=0.5, sh_off=(0.012, 0.022))
    wraps = [[P(-0.088, -0.05), P(0.088, 0.04)], [P(-0.088, 0.04), P(0.088, -0.05)], [P(-0.09, -0.01), P(0.09, 0.075)], [P(-0.09, 0.075), P(0.09, -0.01)],
             [P(-0.082, -0.085), P(0.082, 0.0)], [P(-0.082, 0.0), P(0.082, -0.085)]]
    cv.shape(segs(wraps, 0.015), '#efe0bc', bevel=0.005, shadow=0.25, outline=0.5, ow=0.006, gloss=0.2)
    # loose end of the sinew and a spare coil
    cv.shape(segs([[P(-0.08, 0.04), P(-0.14, 0.10), P(-0.12, 0.19), P(-0.19, 0.24)]], 0.012), '#efe0bc', bevel=0.004, shadow=0.25, outline=0.5, ow=0.006)
    cv.shape(union(ring(0.33, 0.44, 0.058, 0.034, 0.015), ring(0.345, 0.435, 0.034, 0.019, 0.013)), '#e6d5ae', bevel=0.005, shadow=0.3, outline=0.5, ow=0.006)
    return fin(cv, 'bronze')


def hz_tower_of_jericho():
    cv = Canvas(1201)
    K.sky(cv, 'noon', horizon=0.50, clouds=0.3, sun=(0.82, 0.15, 0.05, '#fff1b0'))
    K.hills(cv, 0.40, '#cfae86', 0.07, seed_scale=2)
    K.hills(cv, 0.47, '#b98f5e', 0.04)
    # the great town wall
    xs = np.linspace(XL, XR, 26)
    wl = poly([(x, 0.455 + 0.012 * math.sin(x * 47.0) + 0.008 * math.sin(x * 19.0)) for x in xs] + [(XR, 0.88), (XL, 0.88)], soft=1.0)
    cv.shape(wl, mottle(cv.rng, '#a48a6a', 0.2, 12), bevel=0.02, depth=1.0, shadow=0.3, gloss=0.05)
    masonry(cv, wl, XL, XR, 0.47, 0.88, rows=8, bw=0.085, strength=0.3, jit=0.8)
    ground_band(cv, 0.865, '#c2a06a', rough=0.2)
    for x, sz in ((0.12, 0.50), (0.895, 0.57)) + (((-0.15, 0.56), (1.17, 0.62), (-0.03, 0.42)) if WIDE else ()):
        K.tree(cv, x, 0.90, sz, 'palm', leaf='#4f8a3c')
    # the round tower, built against the wall
    tw = poly([(0.255, 0.895), (0.30, 0.335), (0.70, 0.335), (0.745, 0.895)], soft=1.0)
    cv.shape(tw, mottle(cv.rng, '#c2aa88', 0.16, 12), bevel=0.13, depth=0.8, shadow=0.45, sh_off=(0.03, 0.02), gloss=0.1, grad=0.08)
    masonry(cv, tw, 0.24, 0.76, 0.345, 0.895, rows=11, bw=0.075, strength=0.3, jit=0.7)
    cv.mul(tw * np.clip((XN - 0.52) / 0.24, 0, 1), 0.3)
    cv.shape(ell(0.5, 0.335, 0.20, 0.04), '#dcc8a6', bevel=0.012, shadow=0, outline=0.5, gloss=0.1)
    cv.mul(ell(0.5, 0.338, 0.14, 0.022), 0.2)
    cv.shape(union(rect(0.462, 0.775, 0.538, 0.90), ell(0.5, 0.775, 0.038, 0.02)), '#241810', bevel=0.012, depth=-1.2, shadow=0, outline=0.5, gloss=0)
    cv.shape(rect(0.445, 0.745, 0.555, 0.768), '#d6c2a0', bevel=0.008, shadow=0.2)      # lintel slab
    return fin(cv, 'gold', 'gold')


def hz_newgrange():
    cv = Canvas(1202)
    K.sky(cv, 'dawn', horizon=0.66, sun=(0.895, 0.565, 0.05, '#fff0c0'), clouds=0.45)
    K.hills(cv, 0.625, '#4f6f66', 0.03)
    ground_band(cv, 0.665, '#6a8f50', rough=0.2)
    mx, hw, base, top = 0.445, 0.405, 0.80, 0.405
    pts = [(mx - hw * math.cos(t), base - (base - top) * math.sin(t) ** 0.42) for t in np.linspace(0, math.pi, 30)]
    mound = poly(pts, soft=1.0)
    cv.shape(mound, mottle(cv.rng, '#5f9c4a', 0.14, 9), bevel=0.09, depth=1.1, shadow=0.35, gloss=0.08)
    # white quartz retaining wall studded with dark granite cobbles, kerbstones at its foot
    qw = mound * band(0.655, 0.81)
    cv.shape(qw, '#f1eee6', bevel=0.014, shadow=0.0, outline=0.45, gloss=0.2, grad=0.1)
    cob = [(mx - hw + 2 * hw * cv.rng.random(), 0.672 + 0.09 * cv.rng.random(), 0.0075) for _ in range(70)]
    cv.over('#5a5a62', dots(cob, soft=0.8) * qw * 0.8)
    kb = mound * band(0.772, 0.812)
    cv.shape(kb, '#8c8a86', bevel=0.012, shadow=0, outline=0.4)
    cv.mul(segs([[(x, 0.77), (x, 0.815)] for x in np.arange(mx - hw, mx + hw, 0.058)], 0.006) * kb, 0.4)
    # entrance, roof-box and the carved entrance stone
    cv.shape(rect(mx - 0.062, 0.652, mx + 0.062, 0.80), '#b8b2a6', bevel=0.012, shadow=0.2)
    cv.shape(rect(mx - 0.036, 0.705, mx + 0.036, 0.80), '#120c08', bevel=0.01, depth=-1.2, shadow=0, outline=0.4, gloss=0)
    cv.shape(rect(mx - 0.032, 0.664, mx + 0.032, 0.688), '#1a100a', bevel=0.006, depth=-1.0, shadow=0, outline=0.4, gloss=0)
    cv.shape(rrect(mx - 0.115, 0.782, mx + 0.115, 0.842, 0.02), '#9a9690', bevel=0.02, depth=1.3, shadow=0.35)
    cv.mul(union(*[ring(mx + dx, 0.812, r, r * 0.8, 0.005) for dx in (-0.065, 0.0, 0.065) for r in (0.008, 0.019)]), 0.4)
    # the midwinter sunrise beam reaching the roof-box
    X.beam(cv, 0.895, 0.565, mx + 0.01, 0.676, '#ffe9a0', 0.016, strength=0.8)
    cv.glow(ell(mx, 0.69, 0.03, 0.04), '#ffd27a', 0.03, 0.9)
    if WIDE:
        K.tree(cv, -0.16, 0.74, 0.3); K.tree(cv, 1.12, 0.76, 0.34)
        cv.shape(blob(cv.rng, 1.02, 0.80, 0.04, 0.05, n=8, jit=0.1), '#8c8a86', bevel=0.02, shadow=0.3)
    return fin(cv, 'gold', 'gold')


def hz_skara_brae():
    cv = Canvas(1203)
    K.sky(cv, 'storm', horizon=0.29, clouds=0.6)
    K.sea(cv, '#587486', 0.29, waves=0.6)
    cv.over('#e9eef0', band(0.385, 0.41, 2.5) * 0.7)                                  # surf on the bay
    ridge(cv, [(XL, 0.44), (0.0, 0.425), (0.3, 0.395), (0.6, 0.405), (1.0, 0.43), (XR, 0.45)], '#6f9a4c', bevel=0.03, shadow=0.15)

    def house(cx, cy, rx, ry, full=True):
        rim = ell(cx, cy, rx, ry)
        cv.shape(rim, mottle(cv.rng, '#a79e8e', 0.2, 16), bevel=0.02, depth=1.0, shadow=0.2, gloss=0.05)
        cv.mul(segs([[(cx - rx, cy + ry * k), (cx + rx, cy + ry * k)] for k in np.linspace(-0.9, 0.9, 9)], 0.005) * rim, 0.22)
        inner = ell(cx, cy + ry * 0.05, rx * 0.80, ry * 0.76)
        cv.shape(inner, '#5c5248', bevel=0.02, depth=-1.2, shadow=0, outline=0.5, gloss=0, grad=0)
        cv.mul(segs([[(cx - rx, cy + ry * k), (cx + rx, cy + ry * k)] for k in np.linspace(-0.7, 0.3, 7)], 0.005) * inner, 0.3)
        floor = ell(cx, cy + ry * 0.26, rx * 0.74, ry * 0.56)
        cv.shape(floor * inner, '#8a7860', bevel=0.012, shadow=0, outline=0.35, gloss=0, grad=0)
        if not full:
            return
        s = rx / 0.42
        # stone dresser against the back wall
        dx, dy = cx, cy - ry * 0.02
        dr = union(*[rect(dx + k * 0.105 * s - 0.012 * s, dy - 0.115 * s, dx + k * 0.105 * s + 0.012 * s, dy) for k in (-1, 0, 1)],
                   *[rect(dx - 0.135 * s, dy - yy * s - 0.016 * s, dx + 0.135 * s, dy - yy * s) for yy in (0.0, 0.058, 0.115)])
        cv.shape(dr, '#d4cdbe', bevel=0.007, shadow=0.35, outline=0.6, gloss=0.1)
        # central hearth and the two box beds
        cv.shape(poly([(cx - 0.065 * s, cy + ry * 0.22), (cx + 0.065 * s, cy + ry * 0.22), (cx + 0.08 * s, cy + ry * 0.50), (cx - 0.08 * s, cy + ry * 0.50)]), '#b9b2a4',
                 bevel=0.008, shadow=0.25, outline=0.5)
        cv.over('#2a1810', poly([(cx - 0.045 * s, cy + ry * 0.27), (cx + 0.045 * s, cy + ry * 0.27), (cx + 0.055 * s, cy + ry * 0.45), (cx - 0.055 * s, cy + ry * 0.45)]) * 0.9)
        K.flame(cv, cx, cy + ry * 0.44, 0.09 * s)
        for sg in (-1, 1):
            bed = poly([(cx + sg * 0.13 * s, cy + ry * 0.12), (cx + sg * 0.27 * s, cy + ry * 0.06), (cx + sg * 0.285 * s, cy + ry * 0.42), (cx + sg * 0.14 * s, cy + ry * 0.52)])
            cv.shape(bed, '#c4bcac', bevel=0.007, shadow=0.25, outline=0.5)
            cv.over('#6c5a3c', poly([(cx + sg * 0.15 * s, cy + ry * 0.17), (cx + sg * 0.255 * s, cy + ry * 0.125), (cx + sg * 0.265 * s, cy + ry * 0.39), (cx + sg * 0.158 * s, cy + ry * 0.46)]) * 0.9)
        cv.shape(rect(cx - 0.035 * s, cy + ry * 0.80, cx + 0.035 * s, cy + ry * 1.04), '#3a3028', bevel=0.008, depth=-1.0, shadow=0, outline=0.4, gloss=0)   # entrance passage

    house(0.85, 0.475, 0.16, 0.075, full=False)
    house(0.16, 0.455, 0.13, 0.06, full=False)
    if WIDE:
        house(-0.14, 0.60, 0.17, 0.10, full=False); house(1.16, 0.64, 0.18, 0.11, full=False)
    house(0.5, 0.68, 0.42, 0.255)
    return fin(cv, 'gold', 'gold')


def hz_step_pyramid():
    cv = Canvas(1204)
    K.sky(cv, 'noon', ground='#d8b06c', horizon=0.80, sun=(0.80, 0.155, 0.055, '#fff4c0'), clouds=0.25)
    if WIDE:
        K.pyramid(cv, -0.08, 0.74, 0.22, 0.13, '#d0b684'); K.pyramid(cv, 1.12, 0.74, 0.18, 0.10, '#d0b684')
    K.pyramid(cv, 0.5, 0.725, 0.79, 0.50, '#e4cf9f', steps=6)
    # panelled enclosure wall with bastions
    cv.shape(rect(XL, 0.715, XR, 0.875), '#ecdcb6', bevel=0.014, shadow=0.35, gloss=0.1)
    bast = [rect(x - 0.045, 0.69, x + 0.045, 0.88) for x in np.arange(-0.19, XR, 0.23)]
    cv.shape(union(*bast), '#f2e4c2', bevel=0.012, shadow=0.3, gloss=0.1)
    nich = [[(x, 0.735), (x, 0.862)] for x in np.arange(XL, XR, 0.0383)]
    cv.mul(segs(nich, 0.011, soft=0.8) * rect(XL, 0.72, XR, 0.87), 0.26)
    cv.shape(rect(XL, 0.708, XR, 0.728), '#f6ebcf', bevel=0.006, shadow=0.15, outline=0.35)
    cv.shape(rect(0.714, 0.765, 0.754, 0.88), '#2a1c12', bevel=0.008, depth=-1.2, shadow=0, outline=0.4, gloss=0)     # the single doorway
    ground_band(cv, 0.872, '#d2a862', rough=0.2)
    return fin(cv, 'gold', 'gold')
