# -*- coding: utf-8 -*-
"""The Dyson swarm on the map (round 16, folder hz_sw): the mirrors round the Sun and the quarries on Mercury they are made of.

films   the places, sizes and tilts of the mirrors are those of content/r16/look/models/make_models_r16.py (the bands run on from plot
        to plot, so they must not move); new is what they look like: square sails, gilded honeycombs, ribbed discs, winged panels
cuts    quarries sculpted as real relief: A a strip mine, B a stepped open pit with a haul road, C a pit that breaks into the hollow crust
stay    berth, veils and glow are copied from the first version

    python scenes_v2/hz_sw.py films|a|b|c [v=0,1] pic=OUT.png [t=TERRAIN] [n=320]   look (n=320: quick)
    python scenes_v2/hz_sw.py save                                              everything -> out_v2/hz_sw/
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import k_space as ks      # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILM = 'hz_sw_film.dds'
GLOW = 0.7                # as in the first version: mirrors shine by themselves


def first():
    """folder with the first version of all files"""
    for d in (os.path.join(HERE, 'v1_art', 'hz_sw', 'live'), os.path.join(HERE, '..', '..', 'Assets', 'art', 'Terrain', 'Horizons', 'hz_sw')):
        if os.path.isdir(d):
            return d
    raise SystemExit('no first version of hz_sw found')


# ------------------------------------------------------------------------------------------------------------------ mirrors
def _cell(kind, base, k=512):
    """one mirror, k x k x 4, painted large"""
    y, x = np.mgrid[0:k, 0:k].astype(float)
    x, y = (x + 0.5) / k * 2 - 1, (y + 0.5) / k * 2 - 1
    r, a = np.hypot(x, y), np.arctan2(y, x)
    base = np.asarray(base)
    white = np.array([1.0, 1.0, 1.0])
    soft = 2.5 / k
    glint = 0.84 + 0.30 * np.exp(-((x * 0.8 + y * 0.6 + 0.25) / 0.34) ** 2)                      # one band of sunlight over the face
    if kind == 'sail':                                                                       # four triangles on two booms, hollow edges
        e = 0.95 - 0.13 * (1 - np.clip(np.minimum(np.abs(x), np.abs(y)) / 0.95, 0, 1) ** 2)
        d = e - np.maximum(np.abs(x), np.abs(y))
        q = np.where(np.abs(x) > np.abs(y), np.where(x > 0, 0.80, 0.97), np.where(y > 0, 0.70, 1.06))
        m = np.maximum(np.abs(x), np.abs(y))
        q = q * (1 - 0.10 * (np.abs(m * 7 % 1 - 0.5) > 0.44)) * (0.90 + 0.16 * m)
        col = base * (q * glint)[..., None]
        boom = sstep(0.040, 0.022, np.abs(np.abs(x) - np.abs(y)) / 1.414)
        col = lerp(col, white, 0.85 * boom)
        col = lerp(col, '#2f3844', sstep(0.125, 0.110, r))
        col = lerp(col, '#ffffff', sstep(0.060, 0.045, r))
        al = np.maximum(sstep(0, soft * 2, d), boom * (np.maximum(np.abs(x), np.abs(y)) < 0.97))
    elif kind == 'comb':                                                                     # honeycomb of 18 hexagons round a dark eye
        s = 0.225
        best, ident = np.full(x.shape, 9.0), np.zeros(x.shape)
        eye = np.zeros(x.shape, bool)
        for i in range(-2, 3):
            for j in range(-2, 3):
                if abs(i + j) > 2:
                    continue
                cx, cy = s * math.sqrt(3) * (i + j / 2.0), s * 1.5 * j
                dx, dy = np.abs(x - cx), np.abs(y - cy)
                h = np.maximum(dx * 2 / math.sqrt(3), dx / math.sqrt(3) + dy) / s                # 1 at the edge of the hexagon
                on = h < best
                ident = np.where(on, (i * 7 + j * 13 + 50) * 0.618 % 1, ident)
                eye = np.where(on, (i == 0) & (j == 0), eye)
                best = np.where(on, h, best)
        q = (0.80 + 0.32 * ident) * glint * (1.04 - 0.16 * best)
        col = base * q[..., None]
        col = lerp(col, '#3a2c18' if base[2] < 0.6 else '#39404c', sstep(0.90, 0.955, best) * 0.85)
        col = np.where(eye[..., None], np.array([0.16, 0.14, 0.13]) + 0.5 * sstep(0.45, 0.30, best)[..., None], col)
        al = sstep(1.03, 1.0, best)
    elif kind == 'disc':                                                                     # sixteen gores between ribs, a bright hoop
        g = (a / (2 * np.pi) * 16) % 1
        i = np.floor(a / (2 * np.pi) * 16) % 16
        q = (0.78 + 0.26 * ((i * 0.618) % 1)) * glint * (0.96 + 0.10 * np.cos(2 * np.pi * (g - 0.5)))
        rr = 0.93 - 0.045 * np.sin(np.pi * g)                                                # the film sags a little between the ribs
        col = base * q[..., None]
        rib = sstep(0.016, 0.008, np.minimum(g, 1 - g) * r * 2 * np.pi / 16)
        col = lerp(col, white, 0.70 * rib)
        col = lerp(col, tint(base, 0.55), sstep(0.03, 0.01, np.abs(r - 0.52)))
        col = lerp(col, white, 0.80 * sstep(rr - 0.075, rr - 0.045, r))
        col = lerp(col, '#2f3844', sstep(0.13, 0.115, r))
        al = sstep(0, soft * 2, rr - r)
    else:                                                                                    # two wings of cells on a truss
        u, v = (np.abs(x) - 0.10) / 0.84, (y + 0.90) / 1.80
        on = (u > 0) & (u < 1) & (v > 0) & (v < 1)
        cu, cv = u * 5 % 1, v * 4 % 1
        ident = ((np.floor(u * 5) * 5 + np.floor(v * 4) * 11 + (x > 0) * 3) * 0.618) % 1
        q = (0.82 + 0.28 * ident) * glint
        col = base * q[..., None]
        gap = np.minimum(np.minimum(cu, 1 - cu) * 0.84 / 5, np.minimum(cv, 1 - cv) * 1.8 / 4)
        col = lerp(col, tint(base, 0.40), sstep(0.020, 0.010, gap))
        truss = (np.abs(x) < 0.10) & (np.abs(y) < 0.97)
        bars = np.abs(((y + np.abs(x) * 2) * 6) % 1 - 0.5) > 0.32
        col = np.where(truss[..., None], np.where(bars[..., None], 0.92, 0.34), col)
        al = np.where(on | truss, 1.0, 0.0)
    return np.concatenate([np.clip(col, 0, 1), np.clip(al, 0, 1)[..., None]], -1)


KINDS = ['sail', 'comb', 'disc', 'wing']
SILVER, GOLD = (0.88, 0.92, 1.00), (1.00, 0.80, 0.38)


def atlas(n=128):
    """silver mirrors in the upper row, gilded ones below; colour runs on under the cut edge"""
    import cv2
    rows = []
    for base in (SILVER, GOLD):
        row = []
        for kind in KINDS:
            c = _cell(kind, base).astype(np.float32)
            a = cv2.resize(c[..., 3], (n - 4, n - 4), interpolation=cv2.INTER_AREA)
            rgb = cv2.resize(c[..., :3] * c[..., 3:], (n - 4, n - 4), interpolation=cv2.INTER_AREA) / np.maximum(a, 1e-3)[..., None]
            rgb = np.where((a > 0.05)[..., None], rgb, np.asarray(base, np.float32) * 0.8)
            row.append(np.pad(np.concatenate([rgb, a[..., None]], -1), ((2, 2), (2, 2), (0, 0)), constant_values=0))
        rows.append(np.concatenate(row, 1))
    out = np.concatenate(rows, 0)
    edge = out[..., 3] <= 0
    out[edge, :3] = np.repeat([[np.asarray(SILVER) * 0.8] * 1, [np.asarray(GOLD) * 0.8] * 1], n, 0)[np.nonzero(edge)[0], 0]
    return np.clip(out, 0, 1)


def restyle(m, seed):
    """Every mirror (4 corners) gets one of the four looks; three of them are as high as wide."""
    rng = np.random.default_rng(seed)
    v, uv = np.array(m.v, float), np.array(m.uv, float)
    for k in range(0, len(v), 4):
        c = v[k:k + 4].mean(0)
        ux, uy = (v[k + 1] - v[k]) / 2, (v[k + 3] - v[k]) / 2
        gold = uv[k:k + 4, 0].min() >= 0.49
        w = 2 * np.linalg.norm(ux)
        what = int(rng.choice(4, p=[0.34, 0.12, 0.30, 0.24] if not gold else [0.18, 0.46, 0.20, 0.16]))
        if what < 3:
            ux = ux * 0.84
            uy = uy * np.linalg.norm(ux) / np.linalg.norm(uy)
        elif w > 0:
            uy = uy * 1.06
        v[k], v[k + 1], v[k + 2], v[k + 3] = c - ux - uy, c + ux - uy, c + ux + uy, c - ux + uy
        x0, y0, e = what / 4.0, 0.5 if gold else 0.0, 1.0 / 512
        uv[k:k + 4] = [(x0 + e, y0 + 0.5 - 2 * e), (x0 + 0.25 - e, y0 + 0.5 - 2 * e), (x0 + 0.25 - e, y0 + 2 * e), (x0 + e, y0 + 2 * e)]
    m.v, m.uv = v, uv
    return m


def films():
    """{name: mesh} for all 25 mirror models"""
    import importlib.util
    p = os.path.join(HERE, '..', 'content', 'r16', 'look', 'models', 'make_models_r16.py')
    s = importlib.util.spec_from_file_location('make_models_r16', p)
    g = importlib.util.module_from_spec(s)
    s.loader.exec_module(g)
    assert g.STYLE == 'swarm2' and g.FILM_EMISSIVE == GLOW
    out = {'hz_sw_films_new': restyle(g.p_films_new(), 1)}
    for i, lab in enumerate('abc'):
        b = [restyle(g.p_swarm2(o, lab), 10 * i + o + 2) for o in (0, 1)]
        for o in range(8):
            out['hz_sw_films_%s_o%d' % (lab, o)] = b[o % 2].rotated(90 * (o // 2))
    return out


def film_part(m):
    return nifkit.Part('films', mk.Mesh(m.v, m.f, m.uv, None), FILM, kind='cutout_nb', double_sided=True, emissive=(GLOW,) * 3)


# ------------------------------------------------------------------------------------------------------------------ quarries
#        half axes, depth, benches, share of the floor, share of the relief in the mesh, top of the swell
PIT = {0: dict(rx=60, ry=34, p=3.4, deep=5.5, nb=2, floor=0.62, k=0.62, hi=6.5),
       1: dict(rx=57, ry=44, p=2.4, deep=15.0, nb=5, floor=0.30, k=0.40, hi=8.5),
       2: dict(rx=60, ry=50, p=2.2, deep=26.0, nb=7, floor=0.24, k=0.27, hi=9.5)}


def _wrap(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


def cut(level, v, n=640):            # n = 320 for a quick look
    S = PIT[level]
    L = Land(n, 180, 1640 + 10 * level + v)
    X, Y = L.X, L.Y
    rot = math.radians([18, -26][v] + 9 * level)
    cx, cy = [(-3, 2), (4, -2)][v]
    c, s = math.cos(rot), math.sin(rot)
    U, V = (X - cx) * c + (Y - cy) * s, -(X - cx) * s + (Y - cy) * c
    a, r = np.arctan2(V / S['ry'], U / S['rx']), np.hypot(U, V)
    q = (np.abs(U / S['rx']) ** S['p'] + np.abs(V / S['ry']) ** S['p']) ** (1 / S['p'])
    q = q * (1 + 0.075 * L.noise(34, 4, 1) + 0.018 * L.noise(7, 3, 2))                             # 1 = the crest
    size = 0.5 * (S['rx'] + S['ry'])
    # ---- benches: the face is short and steep, the tread wide
    t = np.clip((1 - q) / (1 - S['floor']), 0, 1)
    k = t * S['nb']
    f = k - np.floor(k)
    step = np.where(t >= 1, S['nb'], np.floor(k) + sstep(0.0, 0.34, f))
    face = np.where((t > 0) & (t < 1), sstep(0.0, 0.06, f) * sstep(0.38, 0.28, f), 0.0)
    G = -S['deep'] * step / S['nb']
    bench = np.floor(k)
    # ---- the haul road winds down as one long ramp
    turn = [0.0, 0.85, 1.35][level]
    a0 = [0.9, 2.6][v]
    road = np.zeros(X.shape)
    if level:
        d = np.abs(_wrap(a - (a0 + turn * 2 * np.pi * t))) * np.maximum(r, 3)
        road = sstep(3.6, 2.4, d) * (t > 0.0) * (t < 1)
        G = G * (1 - road) + road * (-S['deep'] * t)
        face = face * (1 - road)
    rough = 0.35 * L.noise(5, 4, 3) + 0.22 * L.noise(2.2, 3, 4)
    G = G + rough * (0.5 + 0.9 * face)
    inside = sstep(1.0, 0.985, q)
    # ---- outside: a low bank of overburden, tipped heaps in two fans, the swell of the ground
    out = np.maximum(q - 1, 0) * size
    G = G + (1 - inside) * (1.5 * np.exp(-((out - 2.6) / 2.2) ** 2) + 0.7 * L.noise(16, 4, 5) * sstep(2, 14, out))
    heap, tip, flat, brink = [np.zeros(X.shape) for _ in range(4)]                             # spoil dumps: flat-topped banks in two lifts, lobed and gullied
    lob = 2.8 * L.noise(15, 2, 21) + 0.45 * L.noise(6, 2, 22)
    gully = np.convolve(np.random.default_rng(77 + 10 * level + v).normal(size=900), np.hanning(17), 'same') / 2.4
    dozer = []
    banks = [[(1.72, 0.62), (-1.38, 0.46)], [(-1.30, 0.64), (1.86, 0.44)]][v]                  # on the long sides; the tracks leave at the ends
    for i, (ang, wide) in enumerate(banks[:1 + (level > 0)]):
        ua, wa, half = _wrap(a - ang) * (size + 14), out - 15.0, wide * (size + 14)
        din = 10.5 - np.hypot(np.maximum(np.abs(ua) - (half - 10.5), 0), wa) + lob               # distance inside the foot, units
        side = sstep(0, 0.8, din) * sstep(5.6, 4.2, din) + sstep(6.6, 7.2, din) * sstep(9.6, 8.8, din)
        h = (3.3 + 0.5 * level) * (0.60 * sstep(-0.3, 5.4, din) + 0.40 * sstep(6.2, 9.8, din))
        h = h + 0.17 * side * np.interp(ua + 0.7 * L.noise(7, 2, 26 + i), np.linspace(-90, 90, 900), gully)
        heap, tip = np.maximum(heap, h), np.maximum(tip, sstep(-0.4, 1.6, din))
        flat = np.maximum(flat, np.maximum(sstep(9.2, 10.0, din), sstep(5.0, 5.6, din) * sstep(6.8, 6.2, din)))
        brink = np.maximum(brink, np.exp(-((din - 5.1) / 0.45) ** 2) + np.exp(-((din - 9.3) / 0.45) ** 2))
        k_ = np.argmin(np.hypot(ua - 0.35 * half * (1 if i else -1), wa + 0.5) + 99 * (out <= 0))
        dozer.append((X.flat[k_], Y.flat[k_], ang + rot))
    heap = L.blur(heap, 0.6)
    G = G + heap
    if level == 0:                                                                           # strip mine: long furrows on the floor
        fur = np.abs(((V + 1.2 * L.noise(22, 3, 6)) / 4.4) % 1 - 0.5) * 2
        G = G + inside * sstep(0.9, 1.0, t) * 1.5 * (0.5 - fur) * sstep(1.05, 0.8, np.abs(U) / (S['rx'] * 0.60))
    # ---- the mass driver: a straight track with coils from the crest to the edge of the plot
    tracks, metal, coil = np.full(X.shape, 99.0), np.zeros(X.shape), np.zeros(X.shape)
    for i, ang in enumerate([[0.16, 3.32], [3.02, -0.14]][v][:1 + (level > 0)]):
        dx_, dy_ = math.cos(ang + rot), math.sin(ang + rot)
        al, w = (X - cx) * dx_ + (Y - cy) * dy_, -(X - cx) * dy_ + (Y - cy) * dx_
        start = sstep(0.93, 0.99, q) * (al > 0)
        tracks = np.where(start > 0.5, np.minimum(tracks, np.abs(w)), tracks)
        metal = np.maximum(metal, sstep(0.55, 0.30, np.abs(np.abs(w) - 1.15)) * start)
        coil = np.maximum(coil, (np.abs((al / 5.6) % 1 - 0.5) < 0.13) * (np.abs(w) < 2.7) * start)
    bed = sstep(5.0, 3.2, tracks)
    G = G * (1 - 0.8 * bed) + 0.5 * bed + 0.5 * metal + 1.2 * coil
    # ---- the hollow: the floor has fallen into the dark
    hole = np.zeros(X.shape)
    if level == 2:
        hr = 11.5 * (1 + 0.16 * L.noise(11, 3, 7) + 0.05 * L.noise(4, 3, 8))
        hd = np.hypot(U + 2, V - 1)
        hole = sstep(hr + 0.8, hr - 0.8, hd)
        crack = np.zeros(X.shape)
        for i in range(7):                                                                   # cracks run out from it
            b = i * 0.897 + 0.3
            crack = np.maximum(crack, sstep(0.75, 0.2, np.abs(_wrap(np.arctan2(V - 1, U + 2) - b - 0.18 * L.noise(6, 3, 20 + i))) * hd) * sstep(hr + 9, hr, hd) * (hd > hr))
        G = G * (1 - hole) - 62 * hole - 1.6 * crack
    # ---- machines on the benches
    rng = np.random.default_rng(1700 + 10 * level + v)
    yellow, lamp = np.zeros(X.shape), np.zeros(X.shape)
    want, got = [6, 9, 12][level], 0
    for _ in range(4000):
        x, y = rng.uniform(-60, 60, 2)
        i, j = int((90 - y) / L.dx), int((x + 90) / L.dx)
        if got == want or not (0.05 < t[i, j] and hole[i, j] < 0.1 and face[i, j] < 0.05 and (road[i, j] > 0.8 or 0.55 < f[i, j] < 0.85 or (t[i, j] >= 1 and level < 2))):
            continue
        b = rng.uniform(0, math.pi)
        p, w = (X - x) * math.cos(b) + (Y - y) * math.sin(b), -(X - x) * math.sin(b) + (Y - y) * math.cos(b)
        box = (np.abs(p) < 2.0) & (np.abs(w) < 1.25)
        yellow = np.maximum(yellow, box * (1.0 - 0.45 * (p > 0.9)))
        lamp = np.maximum(lamp, np.exp(-(np.hypot(p - 3.4, w * 1.2) / 2.1) ** 2) * (0.6 + 0.4 * rng.random()))
        got += 1
    for x, y, b in dozer:                                                                      # one pushes the dust about on each dump
        p, w = (X - x) * math.cos(b) + (Y - y) * math.sin(b), -(X - x) * math.sin(b) + (Y - y) * math.cos(b)
        yellow = np.maximum(yellow, ((np.abs(p) < 1.9) & (np.abs(w) < 1.25)) * (1.0 - 0.45 * (p > 0.9)))
    G = G + 2.0 * (yellow > 0)
    # ---- the mesh carries part of the depth, the light all of it
    geo = L.outline(90, 0.04, 1 / 34.0, 1)
    ks.seat(L, np.maximum(G, -S['deep'] - 1.5), geo, 30, hi=S['hi'], top=2.6, low=-9, rise=0.20, curve=0.012, k=S['k'], north=4)
    L.H = np.maximum(L.H, np.where(q < 1.05, 0.8, -20))
    L.D = G - L.H
    base = L.outline(80, 0.16, 1 / 26.0)
    L.alpha = np.maximum(L.fade(base, 30, 0.7, 3), sstep(6.0, 3.0, tracks) * sstep(90, 80, np.maximum(np.abs(X), np.abs(Y)))) * L.fade(geo, 14, 0.35, 5)
    L.alpha = np.maximum(L.alpha, sstep(1.12, 1.03, q))
    L.alpha = np.maximum(L.alpha, tip)                                                         # the dumps stand on solid ground
    L.alpha = np.maximum(L.alpha, 0.005 * (geo > 1))
    # ---- colours: pale dust above, dark graphite rock and rusty bands below
    dust = lerp('#b7b5c6', '#d3d1e2', 0.5 + 0.9 * L.noise(24, 5, 9))                                    # the ground of Mercury is pale lavender
    col = lerp(dust, '#98949f', 0.60 * sstep(1.55, 1.03, q + 0.12 * L.noise(12, 4, 10)))
    z = -G / 26.0
    band = z * 9 + 0.35 * L.noise(26, 3, 11)
    layer = ramp(np.clip(z + 0.035 * np.sin(band * 6.28), 0, 1), [(0, '#a19da5'), (0.12, '#827d84'), (0.28, '#6e645f'), (0.42, '#7b6148'), (0.55, '#544d4f'), (0.75, '#3d393d'), (1, '#29272b')])
    tread = lerp(layer, '#a39da2', [0.55, 0.42, 0.34][level])
    pit = lerp(tread, tint(layer, 1.05), face)
    vein = face * sstep(0.30, 0.55, L.noise(9, 4, 12)) * (np.mod(bench, 3) == 1)
    pit = lerp(pit, '#d8a94a', 0.75 * vein)
    col = lerp(col, pit, inside)
    col = lerp(col, '#d9d6df', 0.75 * np.exp(-((q - 1.012) / 0.014) ** 2))                             # fresh edge
    spoil = lerp(['#b9b4c1', '#b1abb5', '#a69fa7'][level], ['#d0ccda', '#c8c2cd', '#bdb6be'][level], np.clip(0.5 + 0.9 * L.noise(9, 4, 23), 0, 1))
    spoil = lerp(tint(spoil, 1 + 0.10 * np.clip(heap / 5.0, 0, 1)), '#d6d2df', 0.55 * flat)
    col = lerp(col, lerp(spoil, '#e2dfea', 0.55 * np.clip(brink, 0, 1)), 0.92 * tip)
    col = lerp(col, '#b9b2b2', 0.70 * road * (1 - 0.5 * sstep(0.7, 0.3, np.abs(np.abs(d) - 1.3)) if level else 0))
    col = lerp(col, '#8f8a94', 0.70 * bed)
    col = lerp(col, '#eef1f6', 0.95 * metal)
    col = lerp(col, '#e4e6ec', 0.90 * coil)
    col = np.where((yellow > 0)[..., None], lerp('#7a5a16', '#ffc52e', yellow), col)
    col = lerp(col, '#050506', hole)
    col = tint(col, 1 + (0.15 * L.photo('crag', 40) + 0.10 * L.photo('pebble', 24)) * (1 - np.maximum(metal, coil)) * (1 - hole))
    col = tint(col, 1 + 0.10 * np.clip(L.cavity(1.0) / 0.5, -1.4, 1))
    em = (lamp * (1 - (yellow > 0)))[..., None] * C('#ffd890') * [0.16, 0.30, 0.55][level]
    if level == 2:                                                                           # lamps on the lip of the hollow, a last ember far down
        em = em + (np.exp(-(hd / 5.0) ** 2) * 0.35)[..., None] * C('#ff6a1e')
        for i in range(14):
            b = i * 2 * np.pi / 14
            rr = 15.5
            em = em + np.exp(-(np.hypot(U + 2 - rr * math.cos(b), V - 1 - rr * math.sin(b)) / 0.85) ** 2)[..., None] * C('#ffe6b0') * 0.9
    return L.finish('hz_sw_cut_%s_v%d' % ('abc'[level], v), col, nvert=560, emissive=em, vweight=1 + 1.5 * (q < 1.12), ambient=0.38, ao_strength=0.80, ao_radius=14,
                    elevation=36, sky=(0.99, 1.0, 1.04), sun=(1.03, 1.0, 0.95), sun_soft=0.05)


# ------------------------------------------------------------------------------------------------------------------ output
def show(what, o):
    import glview
    from PIL import Image
    out = o['pic']
    pics = []
    if what == 'films':
        F, tex = films(), {FILM: (atlas(), 'dxt5')}
        Image.fromarray((np.concatenate([tex[FILM][0][..., :3] * tex[FILM][0][..., 3:] + 0.08 * (1 - tex[FILM][0][..., 3:])] * 1, 0) * 255).astype(np.uint8)).resize((1024, 512)).save(out[:-4] + '_atlas.png')
        for name in o.get('m', 'hz_sw_films_new,hz_sw_films_a_o0,hz_sw_films_b_o1,hz_sw_films_c_o0').split(','):
            q = out[:-4] + '_t.png'
            glview.quick([film_part(F[name])], tex, [o.get('t', 'INNER_SOLAR_SYSTEM')], q, zoom=1.0, label=name, compare=os.path.join(first(), name + '.nif'))
            pics.append(Image.open(q).convert('RGB'))
            os.remove(q)
    else:
        for v in [int(x) for x in o.get('v', '0,1').split(',')]:
            parts, tex = cut('abc'.index(what), v, int(o.get('n', 640)))
            q = out[:-4] + '_t.png'
            glview.quick(parts, tex, [o.get('t', 'MERCURY')], q, zoom=1.0, label='cut %s v%d' % (what, v), compare=os.path.join(first(), 'hz_sw_cut_%s_v%d.nif' % (what, v)))
            pics.append(Image.open(q).convert('RGB'))
            os.remove(q)
    w = max(p.width for p in pics)
    O = Image.new('RGB', (w, sum(p.height + 4 for p in pics)))
    y = 0
    for p in pics:
        O.paste(p, (0, y))
        y += p.height + 4
    O.save(out)
    print(out, O.size)


def save_all():
    import shutil
    d = os.path.join(OUT2, 'hz_sw')
    os.makedirs(d, exist_ok=True)
    old = first()
    rep = []
    F = films()
    new = {n + '.nif': [film_part(m)] for n, m in F.items()}
    tex = {FILM: (atlas(), 'dxt5')}
    for level in range(3):
        for v in range(2):
            p, t = cut(level, v)
            new['hz_sw_cut_%s_v%d.nif' % ('abc'[level], v)] = p
            tex.update(t)
    for f in sorted(os.listdir(old)):                                                        # what stays as it was
        if f.lower().endswith(('.nif', '.dds')) and f not in new and f not in tex and f != 'hz_sw_cut.dds':
            shutil.copy2(os.path.join(old, f), os.path.join(d, f))
            rep.append('%-26s as it was' % f)
    for fn, (img, fmt) in sorted(tex.items()):
        r = tk.save(img, os.path.join(d, fn), fmt)
        q = tk.verify_dds(os.path.join(d, fn), min_rgb=26.0)
        rep.append('%-26s %d x %d %s %.0f dB' % (fn, r['w'], r['h'], fmt, q['psnr_rgb']))
    for fn, parts in sorted(new.items()):
        q = nifkit.write(os.path.join(d, fn), parts)
        rep.append('%-26s %4d tris' % (fn, q['tris']))
    want = {f for f in os.listdir(old) if f.lower().endswith(('.nif', '.dds'))} - {'hz_sw_cut.dds'} | set(tex)
    for f in os.listdir(d):
        if f.lower().endswith(('.nif', '.dds')) and f not in want:
            os.remove(os.path.join(d, f))
    for f in sorted(os.listdir(d)):
        if f.endswith('.nif'):
            nifkit.verify(os.path.join(d, f))
    with open(os.path.join(d, 'report.txt'), 'w') as f:
        f.write('\n'.join(rep) + '\n')
    print('\n'.join(rep))


if __name__ == '__main__':
    A = sys.argv[1:]
    O_ = dict(x.split('=', 1) for x in A if '=' in x)
    if 'save' in A:
        save_all()
    else:
        for w_ in [x for x in A if x in ('films', 'a', 'b', 'c')]:
            show(w_, O_)
