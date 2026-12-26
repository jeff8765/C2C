# -*- coding: utf-8 -*-
"""Iguazu Falls: a broad green-brown river with wooded islands comes from the north and drops over a basalt shelf in a wide
horseshoe of many separate white falls in two steps, the Devil's Throat in the middle; jungle all round, mist, the river
below flows out to the south.

The falls are standing curtains with a picture of their own (kw.Wall) in front of the cliffs of the height map."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import k_water as kw      # noqa: E402
import trees_v2 as tv     # noqa: E402

NAME = 'hz_nw_iguazu_falls'
TERRAINS = ['lush', 'grassland', 'muddy']
RIM = [(-86, -50), (-71, -33), (-54, -23), (-37, -13), (-23, -2), (-15, 12), (-6, 25), (7, 27), (16, 17), (24, 1), (36, -9), (53, -19), (69, -30), (85, -48)]
TOP, BENCH, LOW = 29.0, 15.5, 3.0                                           # heights: upper river, step between the falls, river below
MID = 4.0                                                                   # x of the Devil's Throat


def falls(line, seed):
    """0..1 along the rim: where water comes over the edge. Many separate falls, one closed curtain in the throat."""
    rng = np.random.default_rng(seed)
    n, total = len(line.s), line.s[-1]
    f, x = np.zeros(n), 4.0
    while x < total:
        w, g = 1.5 + 6.0 * rng.random() ** 1.7, 1.5 + 3.9 * rng.random() ** 1.3
        f[(line.s > x) & (line.s < x + w)] = min(0.55 + 0.09 * w + 0.25 * rng.random(), 1.0)
        x += w + g
    px, py = line.P[:, 0], line.P[:, 1]
    throat = sstep(27, 21, np.abs(px - MID)) * sstep(-6, 3, py)
    f = np.maximum(f * (1 - 0.0 * throat), throat * (0.92 + 0.08 * np.sin(line.s * 0.9)))
    f = f * sstep(70, 60, np.abs(px))
    return np.clip(ndi.gaussian_filter1d(f, 0.55 / (total / n)), 0, 1), throat


def curtain(L, line, F, thr, z0, z1, seed, bend):
    """Wall with its colour and light: falls of white water between basalt with ferns."""
    w, h = 1024, 112
    W = kw.Wall(line.P, 0.0, 1.0, w, h)
    f = np.interp(np.linspace(0, 1, w), np.linspace(0, 1, len(F)), F)[None]
    z0, z1 = [np.interp(np.linspace(0, 1, w), np.linspace(0, 1, len(z)), z)[None] for z in (z0, z1)]
    lip = 0.86
    u, v = np.clip((W.t - lip) / (1 - lip), 0, 1), np.clip(W.t / lip, 0, 1)
    hh = np.maximum(z1 - z0, 0.1)
    s = W.S
    z = v * hh
    wob = 0.9 * fbm(s, z, 1 / 5.0, 4, seed) + 0.35 * fbm(s, z, 1 / 1.7, 3, seed + 1)
    # edges of a fall fray out downwards
    fs = ndi.gaussian_filter1d(f[0], 2.0)
    shift = np.clip((np.arange(w)[None] + (wob * 1.3 * (1.2 - v) * w / W.length)).round().astype(int), 0, w - 1)
    m = sstep(0.24, 0.50, fs[shift] + 0.16 * wob)
    strong = np.clip(fs[shift], 0, 1)
    ledge = 0.9 * (ridge(s * 0.35, z, 1 / 4.2, 3, seed + 2) - 0.45) + 0.8 * wob
    W.z = z0 + (hh + 0.30) * np.where(W.t > lip, 1.0, v ** 0.94)
    W.out = np.where(W.t > lip, 1.0 - 4.6 * u, 1.0 + m * (0.7 + bend * (1 - v) ** 0.6) + (1 - m) * (ledge * sstep(1.0, 0.85, v) - 0.8))
    W.build()
    lit = W.light(L.H, L.dx, L.size, ambient=0.62, ao=0.55)
    # ---- water: long white threads, clearer and greenish where it bends over the edge
    th = fbm(s * 1.0, z * 0.05 + 0.02 * s, 1 / 1.5, 4, seed + 3) + 0.6 * fbm(s, z * 0.12, 1 / 0.7, 3, seed + 4)
    burst = fbm(s, z, 1 / 3.0, 4, seed + 5) * sstep(0.7, 0.1, v)
    tone = np.clip(0.62 + 0.95 * th + 0.55 * burst + 0.22 * strong, 0, 1)
    wat = lerp(np.broadcast_to(C('#86a0a8'), (h, w, 3)), '#ffffff', tone)
    wat = lerp(wat, '#868c5a', 0.85 * sstep(0.88, 1.0, v) * (1 - 0.6 * tone))
    wat = wat * (0.68 + 0.38 * np.clip(lit, 0.35, 1.25))
    veil = sstep(-0.30, 0.12, th + 1.5 * (strong - 0.72) + 0.5 * (1 - v))          # weak falls are threads with the rock behind them
    # ---- rock: dark layered basalt, wet, with ferns and hanging green
    lay = fbm(s * 0.12, z, 1 / 2.4, 4, seed + 6)
    rock = lerp(np.broadcast_to(C('#4a4036'), (h, w, 3)), '#7c6a55', np.clip(0.45 + 1.2 * lay + 0.5 * wob, 0, 1))
    fern = 0.8 * sstep(0.0, 0.20, fbm(s, z * 0.7, 1 / 4.0, 4, seed + 7) + 0.25 * (v - 0.45))
    rock = lerp(rock, lerp('#2f4a18', '#6b8a34', np.clip(0.5 + 1.2 * fbm(s, z, 1 / 1.5, 3, seed + 8), 0, 1)), 0.85 * fern)
    rock = rock * np.clip(lit, 0, 1.3)
    img = lerp(rock, wat, m * veil)
    img = lerp(img, '#eef4f4', 0.55 * sstep(0.20, 0.0, v) * sstep(0.05, 0.5, ndi.gaussian_filter1d(f[0], 14))[None])        # spray at the foot
    # ---- the flat strip behind the edge: river or forest floor
    inland = 3.5 + 1.0 * u                                                     # the strip wears the finished colours of the ground behind it: no seam
    gx, gy = W.x[None] - W.nx[None] * inland, W.y[None] - W.ny[None] * inland
    at = [np.clip((90 - gy) / L.dx - 0.5, 0, L.n - 1), np.clip((gx + 90) / L.dx - 0.5, 0, L.n - 1)]
    flat = np.stack([ndi.map_coordinates(L.baked[..., c], at, order=1) for c in range(3)], -1)
    flat = lerp(flat, '#f4f8f6', m * np.clip(0.55 * (1 - u) ** 2.5 + 0.9 * th * (1 - 0.5 * u), 0, 1))
    img = np.where((W.t > lip)[..., None], flat, img)
    W.high = hh[0]
    img = img + 0.35 * (img - ndi.gaussian_filter(img, (1.0, 1.0, 0)))
    return W, shoulder(np.clip(img, 0, None))


def mist(w, h, seed, bow=False):
    rng = np.random.default_rng(seed)
    it = []
    for k in range(120):
        s = rng.random() ** 1.5
        it.append((w * (0.5 + 0.36 * rng.normal() * (0.55 + 0.35 * s)), h * (0.90 - 0.66 * s), h * (0.13 + 0.16 * s), 0.22 * (1 - 0.85 * s)))
    p = kw.puffs(h, w, it, seed=seed, ragged=0.5, shade=(0.74, 0.80, 0.82))
    y, x = np.mgrid[0:h, 0:w].astype(float)
    if bow:
        r = np.hypot((x - 0.66 * w) / 1.05, y - 1.22 * h) / h
        q = np.clip((r - 0.80) / 0.13, 0, 1)
        c = ramp(q, [(0.0, '#7a5bd6'), (0.25, '#4f8fe0'), (0.5, '#6fd07a'), (0.7, '#f0e36a'), (0.85, '#f2a24e'), (1.0, '#e8604e')])
        b = np.exp(-((q - 0.5) / 0.36) ** 2) * (np.abs(q - 0.5) < 0.5) * 0.30 * sstep(0.95, 0.55, y / h) * sstep(0.02, 0.25, y / h)
        p = kw.over(np.concatenate([c, b[..., None]], -1), p)
    p[..., 3] *= sstep(0, 0.20 * w, np.minimum(x, w - 1 - x)) * sstep(0, 0.12 * h, y) * sstep(h, 0.72 * h, y)
    return p


def build(n=768):
    L = Land(n, 180, 57)
    X, Y = L.X, L.Y
    ins = np.minimum(L.outline(86, 0.11, 1 / 40.0) + 4 * L.noise(15, 4, 50), 88.5 - L.R)
    rim = kw.Line(RIM)
    F1, throat = falls(rim, 12)
    away = sstep(17, 31, np.abs(rim.P[:, 0] - MID))
    step = away * (9.5 + 6.0 * fbm(rim.s, 0 * rim.s, 1 / 34.0, 2, 5))
    low = rim.shifted(ndi.gaussian_filter1d(step, 14) + 0.02)
    wx, wy = X + 1.6 * fbm(X, Y, 1 / 6.0, 3, 6), Y + 1.6 * fbm(X, Y, 1 / 6.0, 3, 7)
    d1, i1 = rim.at(X, Y)
    d2, i2 = low.at(X, Y)
    # the lower falls take up the upper ones, split a little further
    j = rim.at(low.P[:, 0][None], low.P[:, 1][None])[1][0]
    F2 = np.clip(F1[j] * sstep(-0.42, -0.05, fbm(low.s, 0 * low.s, 1 / 5.0, 2, 8) + 0.30 * throat[j]), 0, 1)
    F2 = ndi.gaussian_filter1d(F2, 0.5 / (low.s[-1] / len(low.s)))
    f1, f2 = F1[i1], F2[i2]
    # ---- the river below
    gorge = kw.Line([(4, 22), (3, 2), (0, -17), (-8, -36), (-6, -56), (4, -73), (3, -98)], 400)
    dg, ig = gorge.at(wx, wy)
    sg = gorge.s[ig]
    half = 8.0 + 5.5 * sstep(20, 70, sg) + 1.6 * L.noise(17, 3, 9)
    bank = np.abs(dg) - half
    # ---- heights
    ground = LOW + 5.5 * sstep(0, 11, bank) * (0.75 + 1.1 * L.noise(19, 4, 10)) + 1.0 * L.noise(7, 4, 11) * sstep(0, 5, bank)
    ground = ground + 6.0 * sstep(9, 0, np.abs(d2 + 5)) * sstep(3, 9, bank) * (1 - f2) * (0.6 + L.noise(8, 4, 12))             # scree and jungle at the foot
    ground = np.maximum(ground, LOW)
    bench = BENCH + 1.6 * L.noise(10, 4, 13) * (1 - f1)
    a1, a2 = sstep(-0.8, 0.8, d1 - 2.2), sstep(-0.8, 0.8, d2 - 2.2)
    isl = sstep(0.02, 0.10, fbm(X + 3, Y * 0.42, 1 / 13.0, 4, 14) + 0.10 * L.noise(5, 3, 15) - 0.02)
    river = sstep(3.5, 0.0, np.abs(X - MID + 0.16 * (Y - 20)) - (40 + 14 * L.noise(34, 3, 16) + 20 * sstep(40, 0, Y)))
    wat1 = lerp1(river * (1 - isl), sstep(0.25, 0.45, f1), sstep(17, 5, d1)) * (d1 > 0)
    top = TOP + (1 - wat1) * (0.9 + 1.7 * L.noise(9, 4, 17))
    H = lerp1(ground, bench, a2)
    H = lerp1(H, top, a1)
    L.H = H
    H0 = L.H.copy()
    north = sstep(0.15, 0.75, np.sin(L.A))
    L.foot(ins, 25, top=4.0, low=-3.0, rise=lerp1(1.35, 0.50, north), round_=5.0, curve=lerp1(0.030, 0.006, north))
    L.alpha = L.alpha * sstep(-1.0, 8.0, ins)
    # ---- masks
    L.D = np.clip(H0 - L.H, 0, 40) * sstep(2.5, 6.0, d1) * 0.9                    # the light sees the upper river run on level
    pl, be = (d1 > 0).astype(float), ((d1 <= 0) & (d2 > 0)).astype(float)
    go = 1 - pl - be
    thread = L.noise(5, 4, 18)
    wat2 = be * sstep(0.22, 0.5, f1 + 0.30 * thread)
    spl = go * sstep(0.2, 0.6, f2 + 0.3 * thread) * sstep(11.0, 3.0, -d2 + 6 * thread)
    wat3 = go * sstep(0.6, -0.6, bank)
    wat = np.clip(wat1 + wat2 + np.maximum(wat3, spl), 0, 1)
    jun = 1 - sstep(0.15, 0.6, wat)
    # ---- colours
    floor = tint(lerp('#365c1f', '#5b8632', np.clip(0.5 + 0.9 * L.noise(10, 5, 19), 0, 1)), 1 + 0.25 * L.photo('lush', 30))
    red = tint('#7d4a2c', 1 + 0.2 * L.photo('earth', 24))
    floor = lerp(floor, red, 0.55 * sstep(0.22, 0.42, L.noise(12, 5, 20)))
    tc, cov = L.trees(jun * sstep(2, 14, ins) * (1 - 0.75 * sstep(3.2, 0.8, np.abs(d1 - 1.0))) * (1 - 0.75 * sstep(3.2, 0.8, np.abs(d2 - 1.0))), 2.3, 1.6, 1.1, dark='#335a1f', light='#6f9a3b')
    tone = 1.05 + 0.60 * L.noise(16, 4, 21) + 0.25 * L.photo('lush', 26, 3)
    col = lerp(floor, tint(tc, tone), 0.96 * cov)
    flow1 = fbm(X * 1.1, Y * 0.30, 1 / 3.6, 4, 22)
    brown = tint(lerp('#4b5636', '#78805a', np.clip(0.5 + 1.1 * L.noise(24, 4, 23) + 0.5 * flow1, 0, 1)), 1 + 0.25 * flow1)          # green-brown water under a pale sky
    brown = lerp(brown, '#4c5f48', 0.5 * sstep(0.35, 0.95, wat1) * sstep(1.0, 0.95, wat1))
    rapid = np.clip(sstep(17, 2, d1) * (0.05 + 1.4 * flow1) + 0.5 * sstep(5.0, 1.0, d1) * (0.25 + flow1), 0, 1)
    c1 = lerp(brown, '#f3f5ec', 0.90 * rapid)
    c2 = lerp(tint('#8d9a72', 1 + 0.2 * thread), '#ffffff', np.clip(0.40 + 1.6 * thread, 0, 1))
    along = fbm(sg * 0.09, dg * 0.36, 1.0, 5, 24) + 0.5 * fbm(sg * 0.25, dg * 0.8, 1.0, 3, 25)
    c3 = lerp('#455a3c', '#7b8a62', np.clip(0.5 + 1.2 * along, 0, 1))
    fine = fbm(sg * 0.16, dg * 0.95, 1.0, 5, 26)
    froth = np.clip(sstep(44, 6, sg) * (0.50 + 1.5 * along + 0.7 * fine) + sstep(0.08, 0.42, along + 0.8 * fine) * sstep(130, 30, sg) * 0.62 + 0.95 * sstep(14, 3, -d2 + 9 * thread) * sstep(0.2, 0.5, f2), 0, 1)
    c3 = lerp(c3, '#f8fbf7', 0.95 * froth)
    c3 = lerp(c3, '#3d5230', 0.45 * sstep(-3.0, -0.3, bank) * (1 - froth))
    col = lerp(col, c1, np.clip(wat1, 0, 1))
    col = lerp(col, c2, np.clip(wat2, 0, 1))
    col = lerp(col, c3, np.maximum(wat3, 0.95 * spl))
    # ---- single big trees: jungle crowns and palms along the edges and on the islands
    fo = tv.Foliage(NAME, ['jungle', 'palm', 'jungle'], 5, '#6a5a48', {0: ('#1c3d14', '#6d9b38', '#3d3324'), 1: ('#2c5a1c', '#9fbd4c', '#6d5a38'), 2: ('#28491a', '#8db045', '#3d3324')})
    rng = np.random.default_rng(33)
    Hs = ndi.gaussian_filter(L.H, 0.8 / L.dx)
    put = []
    for _ in range(6000):
        x, y = rng.uniform(-78, 78), rng.uniform(-74, 74)
        r, c = int((90 - y) / L.dx), int((x + 90) / L.dx)
        if jun[r, c] < 0.95 or ins[r, c] < 19 or y > 58:
            continue
        near = min(abs(d1[r, c] - 3), abs(d2[r, c] - 3)) < 5 or abs(d2[r, c] + 6) < 3 or 1 < bank[r, c] < 6 or (d1[r, c] > 0 and river[r, c] > 0.5)
        if rng.random() > (1.0 if near else 0.10) or min(d1[r, c] % 1e9, 9) < 0:
            continue
        if min(abs(d1[r, c]), abs(d2[r, c])) < 2.2:
            continue
        if all((x - a) ** 2 + (y - b) ** 2 > 5.4 ** 2 for a, b in put):
            put.append((x, y))
            z, q = Hs[r, c], rng.random()
            if q < 0.34:
                fo.palm(x, y, z - 0.5, rng.uniform(6.5, 10), rng.uniform(3.2, 4.2), 1)
            elif q < 0.86:
                fo.bush(x, y, z - 0.8, rng.uniform(3.0, 4.6), 0 if rng.random() < 0.5 else 2, 1.0)
            else:
                fo.umbrella(x, y, z - 0.5, rng.uniform(6, 8), rng.uniform(3.6, 4.8), 0)
        if len(put) >= 62:
            break
    col = fo.shade(L, col, 0.42)
    parts, tex = L.finish(NAME, col, nvert=1850, vweight=1 + 0.8 * (np.abs(d1 - 2) < 4) + 0.6 * (np.abs(d2 - 2) < 4), ambient=0.56, ao_strength=0.6, sharpen=0.45)

    # ---- the curtains
    def sample(line, off):
        q = line.P - line.R * off
        r, c = np.clip((90 - q[:, 1]) / L.dx, 0, n - 1), np.clip((q[:, 0] + 90) / L.dx, 0, n - 1)
        return ndi.gaussian_filter1d(ndi.map_coordinates(Hs, [r, c], order=1), 6)
    atlas = np.zeros((512, 512, 4))
    atlas[..., 3] = 1
    k, e = 0, 0.5 / 512
    lo_z = np.minimum(sample(rim, -5.0), sample(rim, -3.0)) - 1.0
    for tag, line, F, z0, z1, sd in (('upper', rim, F1, lo_z, sample(rim, 4.5), 100), ('lower', low, F2, np.minimum(sample(low, -5.0), sample(low, -3.0)) - 1.0, sample(low, 4.5), 200)):
        same = tag == 'lower'
        W, img = curtain(L, line, F, None, z0, np.maximum(z1, z0 + 0.2), sd, 2.0)
        part = []
        ok = np.nonzero((W.high > 7.0) & (np.abs(W.x) < 70))[0]                    # only where there is a cliff
        q0, q2 = ok[0] / 1024.0, (ok[-1] + 1) / 1024.0
        for lo_, hi_ in ((q0, 0.5 * (q0 + q2)), (0.5 * (q0 + q2), q2)):
            a, b = int(lo_ * 1024), int(hi_ * 1024)
            atlas[k * 104:(k + 1) * 104, :, :3] = _fit(img[:, a:b], 512, 104)
            keep = W.mesh(48, 0, (e, k * 104 / 512 + e, 1 - e, (k + 1) * 104 / 512 - e), lo_, hi_, rows=[0, 9, 17, 30, 62, 111])
            part.append(keep)
            k += 1
        m = mk.merge(part)
        if same:                                                              # in the throat the upper curtain does it all; no walls where the ground is flat
            m = _drop(m, lambda c: (np.abs(c[:, 0] - MID) < 20) & (c[:, 1] > -5))
        m = _drop(m, lambda c: np.abs(c[:, 0]) > 76)
        parts.append(nifkit.Part(tag, m, NAME + '_b.dds'))
    atlas[416:512] = (1, 1, 1, 0)                                              # clear rows round the mist: small mip levels must not pick up the curtains
    atlas[428:502, 0:256] = mist(256, 74, 3, True)
    atlas[428:502, 256:512] = mist(256, 74, 4)
    tex[NAME + '_b.dds'] = (atlas, 'dxt5')
    fo.finish(parts, tex)
    glow = dict(emissive=(0.14, 0.14, 0.14), double_sided=True)
    ba, bb = (e, 428 / 512, 0.5 - e, 502 / 512), (0.5 + e, 428 / 512, 1 - e, 502 / 512)
    for i, (x, y, z, w, h, box) in enumerate([(MID, 13, LOW, 23, 50, ba), (MID - 2, -2, LOW, 21, 30, bb), (-48, -33, LOW + 1, 24, 22, bb), (52, -31, LOW + 1, 24, 22, bb)]):
        parts.append(kw.upright('mist%d' % i, NAME + '_b.dds', (x, y, z), -w, w, h, box, 1, 1, 0.0, 'blend', **glow))
    return parts, tex


def _fit(a, w, h):
    import cv2
    return cv2.resize(a.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)


def _drop(m, cut):
    """Mesh without the triangles whose middle fulfils cut(centres)."""
    f = m.f[~cut(m.v[m.f].mean(1))]
    idx, inv = np.unique(f.ravel(), return_inverse=True)
    return mk.Mesh(m.v[idx], inv.reshape(-1, 3), m.uv[idx], np.tile([0.0, 0.0, 1.0], (len(idx), 1)))


def lerp1(a, b, k):
    return a + (b - a) * k


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
