# -*- coding: utf-8 -*-
"""Great Blue Hole: an almost perfect circle of very dark blue in a pale turquoise ring of coral reef, patch reefs and sand round it.

Everything is one picture that floats on the sea: the game hides whatever lies under its water. The picture is made from
a map of the sea floor (sand, coral, depth) seen through clear water."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import k_water as kw      # noqa: E402

NAME = 'hz_nw_great_blue_hole'
TERRAINS = ['coast_tropical', 'sea_tropical']
BOX = (-90.0, 90.0, -90.0, 90.0)
CX, CY, R0 = -1.0, 3.0, 41.0
GAPS = [(math.radians(38), 0.105), (math.radians(197), 0.085)]            # two ways through the ring


def texture(n=1024):
    X, Y = kw.box_grid(n, BOX)
    dx = (BOX[1] - BOX[0]) / n
    x, y = X - CX, Y - CY
    a, r = np.arctan2(y, x), np.hypot(x, y)
    ca, sa = np.cos(a), np.sin(a)

    def around(k, o, seed, z=0.0):
        return fbm3(np.stack([ca * k, sa * k, np.broadcast_to(z, a.shape)], -1), 1.0, o, seed)
    lip = R0 * (1 + 0.016 * around(1.1, 2, 1) + 0.010 * around(5.0, 3, 2))
    d = r - lip                                                             # units outside the lip
    gap = np.zeros_like(a)
    for g, w in GAPS:
        q = np.mod(a - g - 0.012 * np.maximum(d, 0) / 3 + math.pi, 2 * math.pi) - math.pi
        gap = np.maximum(gap, sstep(1.25, 0.55, np.abs(q + 0.02 * around(6.0, 3, 3, d / 9.0)) / w))
    # ---- the sea floor: depth in metres
    big, mid = fbm(X, Y, 1 / 44.0, 3, 4), fbm(X, Y, 1 / 15.0, 4, 5)
    width = 17.0 + 7.0 * around(1.3, 3, 6) + 2.5 * around(6.0, 3, 7)                      # how far the reef ring reaches out
    sand = 2.2 + 1.5 * mid + 1.6 * big + 0.13 * np.maximum(d - width, 0) + 2.6 * sstep(56, 88, r + 9 * big)
    ring = sstep(1.6, 4.2, d) * sstep(width + 3.0, width - 4.5, d) * (1 - gap)
    # coral: heads and patches, drawn out into spurs and grooves on the outer slope
    wx, wy = warp(X, Y, 2.2, 1 / 9.0, 8, 3)
    f1, f2, cid = cells(wx, wy, 1 / 4.6, 9, 1.0)
    g1, g2, gid = cells(wx, wy, 1 / 2.1, 10, 1.0)
    heads = np.clip(0.32 + 1.35 * fbm(wx, wy, 1 / 5.5, 5, 23) + 0.42 * sstep(0.50, 0.22, f1 + 0.35 * (cid - 0.5)) + 0.30 * sstep(0.52, 0.25, g1) * (gid > 0.45), 0, 1.4)
    spur = around(26.0, 2, 11, d / 16.0)
    dens = 0.62 * sstep(0.10, 0.50, 0.42 + 0.75 * mid + 0.35 * fbm(X, Y, 1 / 6.0, 3, 12)) + 0.65 * sstep(0.02, 0.34, spur) * sstep(6.0, 12.0, d)
    coral = np.clip(ring * (0.25 + dens) * (0.55 + 0.75 * heads), 0, 1)
    # patch reefs in the lagoon, each with its bare halo of sand
    p1, p2, pid = cells(*warp(X, Y, 6.0, 1 / 20.0, 13, 3), 1 / 15.0, 14, 1.0)
    pr = p1 * 15.0 / (2.6 + 5.2 * pid ** 2) + 0.45 * fbm(X, Y, 1 / 4.0, 3, 15)
    patch = sstep(1.15, 0.80, pr) * (pid > 0.34) * sstep(width + 2, width + 8, d)
    halo = sstep(2.0, 1.25, pr) * (1 - patch) * (pid > 0.34) * sstep(width + 2, width + 8, d)
    weed = sstep(0.06, 0.42, fbm(X, Y, 1 / 19.0, 4, 16) - 0.05) * sstep(width - 1, width + 8, d) * (1 - halo) * 0.75       # turtle grass
    depth = sand * (1 - 0.70 * coral) - 1.1 * patch
    # ---- the hole: a wall that falls away; the camera looks north and sees more of the north side
    wall = 1.6 + 6.2 * np.clip(sa, 0, 1) ** 1.3 + 1.2 * np.clip(-ca, 0, 1)
    t = np.clip(-d / wall, 0, 9)
    ledge = 0.10 * np.sin(t * 9.0 + 2.0 * around(4.0, 3, 17)) * sstep(0.05, 0.4, t)
    hole = 1.6 + 46.0 * np.clip(t + ledge, 0, 1.6) ** 1.7 + 30.0 * sstep(1.2, 4.0, t)
    inside = sstep(0.8, -0.4, d)
    depth = np.maximum(depth, 0.35) * (1 - inside) + hole * inside
    # ---- what lies on the floor
    tex = fbm(X, Y, 1 / 2.2, 4, 18)
    floor = tint('#f6efd8', 1 + 0.05 * tex + 0.05 * mid)
    floor = lerp(floor, '#5c6a3c', 0.75 * weed)
    cc = ramp(np.clip(cid + 0.35 * tex, 0, 1), [(0.0, '#6f5c38'), (0.3, '#927a4b'), (0.55, '#7d7a45'), (0.8, '#b09a68'), (1.0, '#5d5534')])
    floor = lerp(floor, tint(cc, 1 + 0.45 * tex), np.clip(coral * 1.15, 0, 1))
    floor = lerp(floor, tint('#5a5a38', 1 + 0.5 * tex), 0.9 * patch)
    # ---- seen through clear water: red goes first, then green; what comes back from the deep is blue
    k = np.array([0.42, 0.075, 0.052])
    tr = np.exp(-depth[..., None] * k)
    deep = lerp(np.broadcast_to(C('#16698a'), floor.shape), '#041a4e', sstep(6, 40, depth))
    deep = lerp(deep, '#02103a', sstep(40, 90, depth))
    col = floor * tr + deep * (1 - tr)
    B = 2.4 * coral + 1.6 * patch - 0.10 * np.minimum(depth, 12)
    col = tint(col, kw.relief(B, dx, 0.26))
    # ---- surface: the game's own ripples, surf where the swell from the east meets the ring
    rip = kw.ripples(X, Y)
    col = col + (0.030 + 0.045 * inside + 0.03 * sstep(60, 85, r))[..., None] * rip[..., None] * np.array([0.7, 0.95, 1.0])
    front = np.exp(-((d - width + 1.2 + 2.0 * mid) / 1.25) ** 2) + 0.55 * np.exp(-((d - width + 5.0 + 3.0 * mid) / 0.9) ** 2)
    east = sstep(-0.35, 0.65, ca * 0.95 - sa * 0.30 + 0.45 * around(2.0, 3, 19))
    foam = np.clip(front * east * (1 - gap) * (0.35 + 1.25 * sstep(-0.12, 0.35, fbm(X, Y, 1 / 3.2, 4, 20))), 0, 1)
    col = lerp(col, '#fbffff', 0.92 * foam)
    col = np.clip(col + 0.35 * (col - kw.blur(col, n / 420.0)), 0, 1)
    # ---- the lagoon runs out into the game's sea
    sea = tint('#2a6c88', 1 + 0.10 * rip)
    col = lerp(col, sea, 0.70 * sstep(62, 86, r + 8 * big))
    al = sstep(88, 63, r + 13 * fbm(X, Y, 1 / 22.0, 4, 21) + 4 * fbm(X, Y, 1 / 6.0, 3, 22))
    al = al * sstep(90, 84, np.maximum(np.abs(X), np.abs(Y)))
    return kw.rgba(col, al)


def build(n=768):
    img = resize(texture(n * 4 // 3), 512)
    parts = [kw.decal('reef', NAME + '.dds', img, BOX, 20, 20, 1.0, 'blend', emissive=(0.05, 0.05, 0.05))]
    return kw.sea(parts, {NAME + '.dds': (img, 'dxt5')}, n, TERRAINS[0])


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
