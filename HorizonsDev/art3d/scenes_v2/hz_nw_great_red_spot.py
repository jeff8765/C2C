# -*- coding: utf-8 -*-
"""Great Red Spot: a brick-red oval wound into tight spirals, in a pale collar, with folded white and brown festoons streaming behind it."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import k_water as kw      # noqa: E402

NAME = 'hz_nw_great_red_spot'
TERRAINS = ['jupiter']
BOX = (-90.0, 90.0, -84.0, 84.0)
CX, CY, RX, RY = 18.0, -2.0, 55.0, 38.0
WHITE = [(-37.0, -60.0, 11.5, 7.0), (-68.0, -53.0, 6.5, 4.0), (24.0, -66.0, 7.0, 4.2)]            # white ovals in the south
U0 = 1.0


def bend(x, y, a, b, rx, ry):
    """Where the stream that passes the oval at (x, y) runs far away from it (flow round a cylinder)."""
    r2 = np.maximum(((x - a) / rx) ** 2 + ((y - b) / ry) ** 2, 1e-6)
    return b + (y - b) * np.clip(1 - 1 / r2, 0, 1)


def stream(x, y):
    """(stream function, latitude of the stream, radius in the oval). Jets: westwards north of the spot, eastwards south of it."""
    rn = np.hypot((x - CX) / RX, (y - CY) / RY)
    lat = np.where(rn > 1, bend(x, y, CX, CY, RX, RY), CY) - CY
    psi = U0 * 52 / math.pi * (np.cos(math.pi * np.clip(lat, -104, 104) / 52) - 1)
    return psi + 47.0 * np.clip(1 - rn ** 3.6, 0, 1), lat, rn                     # the rim turns fastest, the heart is calm: that winds the streaks up


def texture(n=1024):
    X, Y0 = kw.box_grid(n, BOX)
    Y = Y0
    for a, b, rx, ry in WHITE:
        Y = np.where(np.hypot((X - a) / rx, (Y0 - b) / ry) > 1, bend(X, Y, a, b, rx, ry), Y)
    gx, gy = kw.box_grid(n // 2, BOX)
    psi = stream(gx, gy)[0]
    wake = sstep(-16, -48, gx - 0.7 * (gy - 16)) * sstep(-20, -4, gy) * sstep(60, 38, gy)                # the churned belt behind (west of) the spot
    wake = np.maximum(wake, 0.36 * sstep(24, 36, gy) * sstep(60, 48, gy))
    wake = wake * sstep(1.0, 1.25, stream(gx, gy)[2])
    f = kw.Flow(gx, gy)
    for k in range(4):
        f.add(psi + wake * (30.0 * fbm(gx, gy * 1.3, 1 / 37.0, 1, 40 + 7 * k) + 7.0 * fbm(gx, gy * 1.3, 1 / 16.0, 1, 90 + 7 * k)))
    x0, y0 = f.origin(17.0, 1.0, X, Y)
    p0, lat, r0 = stream(x0, y0)
    keep = kw.sharp(x0, y0, (BOX[1] - BOX[0]) / n)                                           # 0 where the folds are finer than the picture
    rn = stream(X, Y)[2]
    calm = 1 - ndi.map_coordinates(wake, [np.clip((BOX[3] - Y) / (BOX[3] - BOX[2]) * (n // 2) - 0.5, 0, n // 2 - 1), np.clip((X - BOX[0]) / (BOX[1] - BOX[0]) * (n // 2) - 0.5, 0, n // 2 - 1)], order=1)
    lat = lat + 3.2 * fbm(x0, y0, 1 / 26.0, 2, 5)
    # ---- the paint before the flow took it: belts, streaks, patches
    st = fbm(x0, y0 * 1.5, 1 / 10.0, 3, 11) * keep(2.5)
    fine = fbm(x0, y0 * 2.0, 1 / 4.0, 3, 12) * calm * keep(1.0)
    s = np.clip(0.5 + 1.0 * st + 0.40 * fine, 0, 1)
    belt = ramp(s, [(0.0, '#64331d'), (0.3, '#8f4f2a'), (0.55, '#b87844'), (0.78, '#dcb283'), (1.0, '#f6ead4')])
    zone = ramp(s, [(0.0, '#d2ad7c'), (0.35, '#ead4ad'), (0.7, '#f7edd8'), (1.0, '#fffaf0')])
    stb = ramp(s, [(0.0, '#8d6238'), (0.5, '#c49a66'), (1.0, '#ecd9b4')])
    khaki = ramp(s, [(0.0, '#a08850'), (0.5, '#c8b57c'), (1.0, '#e6dcae')])
    col = lerp(zone, belt, sstep(5, 13, lat))
    col = lerp(col, khaki, sstep(43, 56, lat))
    col = lerp(col, stb, sstep(-24, -30, lat) * sstep(-46, -39, lat))
    col = lerp(col, khaki, sstep(-56, -68, lat))
    # churned clouds: big patches of white and rust folded into each other
    pat = (fbm(x0, y0, 1 / 23.0, 2, 21) + 0.18 * st) * keep(8.0) + 0.02
    fold = ramp(np.clip(0.5 + 1.7 * pat, 0, 1), [(0.0, '#5f3520'), (0.25, '#94592f'), (0.45, '#cb9c65'), (0.58, '#f3e6cb'), (1.0, '#fffdf5')])
    w0 = sstep(-4, -30, x0) * sstep(-18, -4, y0) * sstep(62, 44, y0)
    col = lerp(col, fold, 0.95 * np.clip(np.maximum(w0, 1 - calm), 0, 1))
    # ---- the oval: red paint wound up by the vortex, dark thread, pale collar
    sp = np.clip(0.48 + 0.85 * fbm(x0, y0 * 1.3, 1 / 17.0, 3, 31) + 0.42 * fbm(x0, y0, 1 / 5.0, 3, 32) * keep(1.2) + 0.30 * fbm(X, Y, 1 / 9.0, 4, 37), 0, 1)
    red = ramp(sp, [(0.0, '#7a2112'), (0.3, '#a2381c'), (0.55, '#c4532c'), (0.8, '#df8551'), (1.0, '#f3bb8b')])
    core = ramp(sp, [(0.0, '#862715'), (0.5, '#ae4127'), (1.0, '#cd6a43')])
    red = lerp(red, core, sstep(0.55, 0.25, rn))
    red = lerp(red, '#74240f', 0.60 * np.exp(-((rn - 0.90) / 0.05) ** 2))
    collar = ramp(np.clip(0.5 + 1.5 * st + 0.5 * fine, 0, 1), [(0.0, '#cfa677'), (0.35, '#eedcbd'), (0.6, '#f9f0de'), (1.0, '#fffdf6')])
    edge = rn + 0.045 * fbm(X, Y, 1 / 15.0, 4, 34)
    col = lerp(col, collar, sstep(1.34, 1.08, edge + 0.22 * st) * 0.95)
    col = lerp(col, red, sstep(1.01, 0.95, edge))
    for a, b, rx, ry in WHITE:
        q = np.hypot((X - a) / rx, (Y0 - b) / ry) + 0.05 * fbm(X, Y0, 1 / 5.0, 3, 35)
        col = lerp(col, '#94603a', 0.75 * np.exp(-((q - 1.10) / 0.14) ** 2))
        col = lerp(col, tint('#fffaf0', 0.97 - 0.10 * q ** 2 + 0.05 * fbm(X, Y0 * 1.6, 1 / 6.0, 2, 36)), sstep(1.02, 0.88, q))
    # ---- thickness: bright clouds stand higher, light from the south-east
    dx = (BOX[1] - BOX[0]) / n
    lum = kw.blur(col @ np.array([0.35, 0.5, 0.15]), n / 700.0)
    h = 2.6 * lum + 3.2 * kw.blur(lum, n / 180.0) + 2.4 * np.exp(-((rn - 1.08) / 0.15) ** 2) - 1.6 * np.clip(1 - rn * rn, 0, 1)
    col = tint(col, kw.relief(h, dx, 0.32))
    col = np.clip(col + 0.5 * (col - kw.blur(col, n / 420.0)), 0, 1)
    # ---- melts into the cloud deck along its own streaks
    d = (np.abs(X / 90.0) ** 3.2 + np.abs(Y0 / 84.0) ** 3.2) ** (1 / 3.2)
    a = sstep(1.0, 0.66, d + 0.18 * fbm(x0 * 0.25, lat, 1 / 9.0, 3, 51) + 0.06 * fbm(X, Y0, 1 / 7.0, 3, 52))
    a = np.maximum(a, sstep(1.20, 1.04, edge)) * sstep(1.0, 0.94, d)
    return kw.rgba(col, a)


def build(n=768):
    img = resize(texture(n * 4 // 3), 512)
    z = lambda X, Y: 3.0 + 3.0 * np.clip(1 - ((X - CX) / RX) ** 2 - ((Y - CY) / RY) ** 2, 0, 1)
    return [kw.decal('red_spot', NAME + '.dds', img, BOX, 26, 24, z, 'blend', emissive=(0.05, 0.05, 0.05))], {NAME + '.dds': (img, 'dxt5')}


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
