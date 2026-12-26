# -*- coding: utf-8 -*-
"""Maelstrom (Moskstraumen): a great funnel of dark green water, white foam wound into spiral arms, small eddies at its rim, two black skerries.

The water is one blended sheet, shaped as a real funnel: 1 above the origin at the rim, down to -4.6 in the throat (the
game's sea lies at -5.8 and hides everything below it). Foam and streaks are paint carried along by the flow."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import k_water as kw      # noqa: E402

NAME = 'hz_nw_maelstrom'
TERRAINS = ['coast_polar', 'sea_polar', 'coast', 'sea']
BOX = (-90.0, 90.0, -90.0, 90.0)
CX, CY = -3.0, 1.0
EDDIES = [(49.0, -56.0, 11.0, 1.0), (-72.0, 27.0, 9.0, 1.0), (30.0, 69.0, 8.0, -1.0), (-34.0, -68.0, 7.0, -1.0)]      # x, y, core, turn


def funnel(x, y):
    r = np.hypot(x - CX, y - CY)
    return 1.0 - 4.2 * np.exp(-(r / 17.0) ** 1.5) - 1.2 * np.exp(-(r / 40.0) ** 2)


def texture(n=1024):
    X, Y = kw.box_grid(n, BOX)
    dx = (BOX[1] - BOX[0]) / n
    m = n // 2
    gx, gy = kw.box_grid(m, BOX)
    # ---- the flow: a great vortex with inflow, small eddies, unrest
    r2 = (gx - CX) ** 2 + (gy - CY) ** 2
    psi = -0.5 * 2050.0 * np.log(r2 + 8.0 ** 2)
    for a, b, c, s in EDDIES:
        q = (gx - a) ** 2 + (gy - b) ** 2
        psi = psi - 0.5 * s * 330.0 * np.log(q + (0.35 * c) ** 2) * np.exp(-q / (2 * (1.5 * c) ** 2))
    psi = psi + (190.0 * fbm(gx, gy, 1 / 34.0, 2, 3) + 60.0 * fbm(gx, gy, 1 / 13.0, 2, 4)) * sstep(12, 45, np.sqrt(r2))
    pull = 640.0 / (r2 + 30.0)
    f = kw.Flow(gx, gy).add(psi, -(gx - CX) * pull, -(gy - CY) * pull)
    ax, ay = f.origin(1.0, 0.012, X, Y)                                     # long way: spiral arms
    bx, by = f.origin(0.16, 0.012, X, Y)                                    # short way: foam that is only pulled a little
    r = np.hypot(X - CX, Y - CY)
    keep = kw.sharp(ax, ay, dx)
    # ---- foam
    arms = fbm(ax, ay, 1 / 30.0, 2, 11) * keep(9.0)
    thin = ridge(ax, ay, 1 / 15.0, 3, 12) - 0.45
    fil = thin * keep(3.0) + 0.5 * fbm(ax, ay, 1 / 6.0, 3, 13) * keep(1.6)
    cover = 0.08 + 1.45 * arms + 0.85 * fil + 0.12 * sstep(14, 26, r) * sstep(62, 34, r) - 0.44 * sstep(44, 80, r) - 0.35 * sstep(15, 6, r)
    for a, b, c, s in EDDIES:
        q = np.hypot(X - a, Y - b) / c
        cover = cover + 0.34 * sstep(1.7, 0.7, q) * (0.6 + 1.2 * fil)
    # bubbles: holes of many sizes that open where the foam thins out, drawn long by the stream
    hx, hy = bx + 2.6 * fbm(X, Y, 1 / 9.0, 3, 14), by + 2.6 * fbm(X, Y, 1 / 9.0, 3, 24)
    f1, f2, cid = cells(hx, hy, 1 / 4.6, 15, 1.0)
    g1, g2, gid = cells(hx, hy, 1 / 1.9, 17, 1.0)
    hole = np.maximum(sstep(0.62, 0.20, f1) * (0.35 + 0.65 * cid), 0.62 * sstep(0.60, 0.25, g1) * (0.3 + 0.7 * gid))
    grain = fbm(bx, by, 1 / 1.6, 3, 25) * kw.sharp(bx, by, dx)(1.0)
    q = cover - 0.13 + 0.10 * grain                                          # how much foam there is; a hole needs thin foam to open
    foam = sstep(0.02, 0.20, q - 0.42 * hole)
    veil = 0.42 * sstep(-0.16, 0.16, q) * (0.55 + 0.9 * np.clip(fil + 0.2, 0, 1)) * (0.7 + 0.8 * grain)   # half drowned foam round it
    foam = np.clip(np.maximum(foam * (0.90 + 0.35 * grain), veil), 0, 1)
    lace = 1 - hole
    # ---- the surface: funnel, swells along the arms, chop
    H = funnel(X, Y) * 3.3 + 2.2 * kw.blur(arms, n / 200.0) + 0.55 * kw.blur(fil, n / 420.0) + 0.45 * foam
    chop = fbm(bx, by * 1.7, 1 / 6.5, 4, 21)
    H = H + chop * (0.40 + 0.35 * sstep(30, 70, r)) + 0.10 * fbm(X, Y * 2.0, 1 / 2.0, 3, 22)
    col = kw.water(H, dx, deep='#06282c', body='#17605f', sky='#9fc0cc', gloss=0.55)
    col = lerp(col, '#02090b', 0.93 * sstep(15.0, 3.0, r + 3 * arms))
    col = tint(col, 1 - 0.35 * sstep(30, 10, r))
    glide = sstep(0.05, 0.6, -cover) * sstep(70, 25, r)
    col = lerp(col, '#2f8784', 0.32 * glide * (0.6 + fil))                                      # smooth dark green tongues between the arms
    white = tint('#f1f8f8', kw.relief(H + 0.55 * lace * foam + 0.5 * grain * foam, dx, 0.30) * (0.88 + 0.12 * lace))
    col = lerp(col, white, 0.96 * foam * (1 - 0.5 * sstep(12, 5, r)))
    # ---- out into the open sea
    rip = kw.ripples(X, Y)
    sea = tint('#26426f', 1 + 0.16 * rip + 0.1 * chop)
    col = lerp(col, lerp(sea, white, foam), 0.75 * sstep(50, 82, r))
    a = sstep(86, 50, r + 12 * fbm(X, Y, 1 / 26.0, 3, 31) + 10 * fil)
    a = np.maximum(a * 0.97, 0.95 * foam * sstep(88, 60, r + 14 * fbm(X, Y, 1 / 18.0, 3, 32)))
    for p, q, c, s in EDDIES:
        a = np.maximum(a, 0.95 * sstep(1.9, 1.0, np.hypot(X - p, Y - q) / c + 0.3 * fil))
    a = a * sstep(90, 82, np.maximum(np.abs(X), np.abs(Y)))
    return kw.rgba(col, a)


def build(n=768):
    img = resize(texture(n * 4 // 3), 512)
    parts = [kw.decal('water', NAME + '.dds', img, BOX, 36, 36, funnel, 'blend', emissive=(0.05, 0.05, 0.05))]
    return kw.sea(parts, {NAME + '.dds': (img, 'dxt5')}, n, TERRAINS[0])


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
