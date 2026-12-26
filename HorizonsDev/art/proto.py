"""Prototype: a handful of icons to judge whether the painter is good enough."""
import math, sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from paint import *


def bg_sky(cv, top, bottom, ground=None, horizon=0.74, sun=None, haze=None):
    cv.fill(vgrad(top, bottom, 0.0, horizon))
    n = noise(cv.rng, 5, 3)
    cv.over(lighten(bottom, 0.5), np.clip((n - 0.55) * 2.2, 0, 1) * 0.35 * (1 - YN))
    if sun:
        sx, sy, sr, sc = sun
        cv.add(sc, np.clip(1 - np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2) / (sr * 4), 0, 1) ** 2 * 0.7)
        cv.over(lighten(sc, 0.6), ell(sx, sy, sr, soft=1.5))
    if ground is not None:
        gm = rect(0, horizon, 1, 1, 1.0)
        g = vgrad(lighten(ground, 0.12), darken(ground, 0.35), horizon, 1.0)
        gn = noise(cv.rng, 14, 3)
        g = g * (0.85 + 0.3 * gn[..., None])
        cv.over(np.clip(g, 0, 1), gm)
        if haze is not None:
            cv.over(haze, np.clip(1 - np.abs(YN - horizon) / 0.07, 0, 1) * 0.45)


def bg_space(cv, tint='#0b1030', neb=None, nstars=70):
    cv.fill(vgrad(darken(tint, 0.45), tint))
    if neb:
        n = noise(cv.rng, 4, 4)
        cv.add(neb, np.clip((n - 0.45) * 2.0, 0, 1) * 0.55)
    for _ in range(nstars):
        x, y = cv.rng.random(), cv.rng.random()
        r = 0.0025 + 0.004 * cv.rng.random() ** 3
        b = 0.5 + 0.5 * cv.rng.random()
        cv.add((1.0, 0.97, 0.9), ell(x, y, r, soft=1.0) * b)


def planet(cv, cx, cy, r, base, bands=None, ringc=None, tilt=-18, spot=None, craters=0, atmo=None):
    disc = ell(cx, cy, r, soft=1.0)
    # banding
    col = np.broadcast_to(C(base), (R, R, 3)).copy()
    if bands:
        n = noise(cv.rng, 3, 2)
        yy = (YN - cy) / r + (n - 0.5) * 0.10
        for (y0, y1, c, a) in bands:
            t = np.clip(1 - np.abs((yy - (y0 + y1) / 2) / ((y1 - y0) / 2)), 0, 1) ** 0.6
            col = col * (1 - a * t[..., None]) + C(c) * (a * t[..., None])
    if craters:
        for _ in range(craters):
            a = cv.rng.random() * 6.283
            d = cv.rng.random() ** 0.7 * r * 0.8
            x, y = cx + d * math.cos(a), cy + d * math.sin(a)
            rr = r * (0.06 + 0.12 * cv.rng.random())
            cm = ell(x, y, rr, soft=1.2)
            col = col * (1 - 0.35 * cm[..., None])
            col = col + 0.18 * shift(cm, 0.006, 0.008)[..., None] * (1 - cm[..., None])
    if spot:
        sx, sy, srx, sry, sc = spot
        sm = ell(cx + sx * r, cy + sy * r, srx * r, sry * r, soft=2.0)
        col = col * (1 - sm[..., None]) + C(sc) * sm[..., None]
    # spherical shading (terminator)
    lx, ly = -0.55, -0.6
    dx, dy = (XN - cx) / r, (YN - cy) / r
    dz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    lam = np.clip(dx * lx + dy * ly + dz * 0.62, 0, 1.4)
    shade = 0.16 + 0.95 * lam
    if ringc is not None:
        # back half of ring
        rm = rot(sub(ell(cx, cy, r * 2.05, r * 0.52), ell(cx, cy, r * 1.35, r * 0.30)), tilt, cx, cy)
        back = rm * (rot(rect(0, 0, 1, cy), tilt, cx, cy))
        cv.over(darken(ringc, 0.25), back * 0.85)
    if atmo is not None:
        cv.add(atmo, np.clip(blur(disc, 0.03) * 1.0, 0, 1) * 0.5)
    cv.over(np.clip(col * shade[..., None], 0, 1), disc)
    # rim light
    rim = np.clip(sub(disc, ell(cx + 0.02 * r / 0.3, cy + 0.02 * r / 0.3, r * 0.97, soft=3.0)), 0, 1)
    cv.add(lighten(base, 0.5), rim * 0.5)
    if ringc is not None:
        front = rm * (rot(rect(0, cy, 1, 1), tilt, cx, cy))
        g = hgrad(lighten(ringc, 0.25), darken(ringc, 0.15), cx - r * 2, cx + r * 2)
        cv.over(g, front * 0.92)
        gap = rot(sub(ell(cx, cy, r * 1.72, r * 0.42), ell(cx, cy, r * 1.64, r * 0.39)), tilt, cx, cy)
        cv.mul(gap * front, 0.5)


def icon_pyramid():
    cv = Canvas(1)
    bg_sky(cv, '#3b78c2', '#f3d9a0', ground='#d6a857', horizon=0.76, sun=(0.78, 0.26, 0.07, '#fff1b0'))
    # far small pyramid
    cv.shape(poly([(0.14, 0.76), (0.30, 0.52), (0.46, 0.76)]), '#c79a55', bevel=0.02, shadow=0.2)
    cv.shape(poly([(0.30, 0.52), (0.46, 0.76), (0.36, 0.76)]), '#9a6f38', bevel=0, shadow=0, outline=0)
    # main pyramid: lit face + shadow face
    cv.shape(poly([(0.22, 0.80), (0.56, 0.24), (0.92, 0.80)]), '#e9bf6e', bevel=0.02, shadow=0.35)
    cv.shape(poly([(0.56, 0.24), (0.92, 0.80), (0.66, 0.80)]), '#a8763a', bevel=0, shadow=0, outline=0)
    cv.shape(poly([(0.56, 0.24), (0.585, 0.285), (0.535, 0.285)]), '#fff3c4', bevel=0.006, shadow=0, outline=0.3, gloss=0.6)
    cv.vignette(0.3)
    cv.grain()
    cv.frame('gold')
    cv.badge('gold')
    return cv


def icon_temple():
    cv = Canvas(2)
    bg_sky(cv, '#2f6fbf', '#cfe6f5', ground='#8a9a5b', horizon=0.80)
    st = '#ece4d2'
    # steps
    cv.shape(rect(0.12, 0.76, 0.88, 0.82), darken(st, 0.12), bevel=0.012)
    cv.shape(rect(0.16, 0.70, 0.84, 0.765), st, bevel=0.012, shadow=0.2)
    # columns
    for i in range(6):
        x = 0.215 + i * 0.114
        cv.shape(rrect(x - 0.03, 0.40, x + 0.03, 0.705, 0.012), st, bevel=0.022, depth=1.4, shadow=0.25, sh_off=(0.012, 0.004))
    cv.flat(rect(0.19, 0.42, 0.81, 0.70), '#1c2233', 0.0)
    # entablature + pediment
    cv.shape(rect(0.15, 0.345, 0.85, 0.405), lighten(st, 0.1), bevel=0.012)
    cv.shape(poly([(0.13, 0.35), (0.5, 0.17), (0.87, 0.35)]), st, bevel=0.03, depth=1.2)
    cv.shape(poly([(0.25, 0.325), (0.5, 0.215), (0.75, 0.325)]), '#b9a27a', bevel=0.012, shadow=0, outline=0.3, gloss=0.1)
    cv.vignette(0.3); cv.grain(); cv.frame('gold'); cv.badge('gold')
    return cv


def icon_dome():
    cv = Canvas(3)
    bg_sky(cv, '#5a3d8a', '#f6b07a', ground='#6b5a48', horizon=0.80, sun=(0.2, 0.62, 0.08, '#ffd9a0'))
    wall = '#e8dcc0'
    for x in (0.16, 0.84):
        cv.shape(rect(x - 0.028, 0.30, x + 0.028, 0.80), wall, bevel=0.018)
        cv.shape(poly([(x - 0.04, 0.30), (x, 0.17), (x + 0.04, 0.30)]), '#3a9c8c', bevel=0.015)
    cv.shape(rect(0.24, 0.55, 0.76, 0.80), wall, bevel=0.02)
    cv.shape(ell(0.5, 0.55, 0.23, 0.25) * rect(0, 0, 1, 0.555), '#2fa38f', bevel=0.07, depth=1.5, gloss=0.5)
    cv.shape(rect(0.485, 0.22, 0.515, 0.31), '#f1cc5a', bevel=0.01)
    cv.shape(ell(0.5, 0.215, 0.028), '#f7d96b', bevel=0.02, gloss=0.8)
    # door + windows
    cv.shape(union(rect(0.455, 0.66, 0.545, 0.80), ell(0.5, 0.66, 0.045)), '#3b2a25', bevel=0.01, shadow=0, gloss=0)
    for x in (0.32, 0.68):
        cv.shape(union(rect(x - 0.025, 0.64, x + 0.025, 0.72), ell(x, 0.64, 0.025)), '#40344a', bevel=0.008, shadow=0, gloss=0)
    cv.vignette(0.3); cv.grain(); cv.frame('gold'); cv.badge('gold')
    return cv


def icon_uranus_station():
    cv = Canvas(4)
    bg_space(cv, '#081a33', neb='#1f5d7a')
    planet(cv, 0.36, 0.60, 0.30, '#9fe6ea', bands=[(-0.5, -0.2, '#c8f6f4', 0.5), (0.1, 0.45, '#7fd0dc', 0.5)],
           ringc=C('#cfeff2'), tilt=-78, atmo='#7fe9f2')
    # ring station
    cx, cy = 0.70, 0.30
    cv.glow(ell(cx, cy, 0.15), '#9fe8ff', 0.05, 0.35)
    tor = sub(ell(cx, cy, 0.17, 0.085), ell(cx, cy, 0.115, 0.045))
    cv.shape(tor, '#c9d3de', bevel=0.02, depth=1.5, gloss=0.6)
    cv.shape(line([(cx - 0.14, cy), (cx + 0.14, cy)], 0.014), '#8e9aa8', bevel=0.006, shadow=0, outline=0.3)
    cv.shape(ell(cx, cy, 0.04, 0.028), '#f2f6fa', bevel=0.015, gloss=0.7)
    for a in range(0, 360, 45):
        x = cx + 0.143 * math.cos(math.radians(a)); y = cy + 0.066 * math.sin(math.radians(a))
        cv.add('#ffe9a0', ell(x, y, 0.008, soft=1.2))
    cv.vignette(0.25); cv.grain(0.025); cv.frame('ice')
    return cv


def icon_neptune():
    cv = Canvas(5)
    bg_space(cv, '#050b2a', neb='#22308a')
    planet(cv, 0.52, 0.56, 0.36, '#2f55d8', bands=[(-0.6, -0.3, '#5f86f0', 0.5), (0.2, 0.5, '#2140b0', 0.6)],
           spot=(-0.25, 0.15, 0.28, 0.16, '#16257a'), atmo='#4f7cff')
    # small moon (Triton)
    planet(cv, 0.20, 0.22, 0.085, '#d9c9c2', craters=5)
    cv.vignette(0.25); cv.grain(0.025); cv.frame('azure'); cv.badge('silver')
    return cv


def icon_satellite():
    cv = Canvas(6)
    bg_space(cv, '#0a0f2c', neb='#5a2a7a')
    planet(cv, 0.5, 1.28, 0.62, '#2f7fd0', bands=[(-1.0, -0.8, '#e8f4ff', 0.6)], atmo='#6fb6ff')
    body = rot(rrect(0.40, 0.36, 0.60, 0.52, 0.02), -20)
    pan1 = rot(rect(0.10, 0.385, 0.37, 0.495), -20)
    pan2 = rot(rect(0.63, 0.385, 0.90, 0.495), -20)
    arm = rot(rect(0.36, 0.43, 0.64, 0.45), -20)
    cv.shape(arm, '#9aa4b0', bevel=0.006, shadow=0.2)
    for pm in (pan1, pan2):
        cv.shape(pm, '#2a4fb3', bevel=0.01, gloss=0.6, shadow=0.3)
    grid = np.zeros((R, R), np.float32)
    for k in range(1, 5):
        grid = union(grid, rot(rect(0.10 + k * 0.054, 0.385, 0.104 + k * 0.054, 0.495), -20), rot(rect(0.63 + k * 0.054, 0.385, 0.634 + k * 0.054, 0.495), -20))
    cv.over('#8fb0ff', grid * union(pan1, pan2) * 0.7)
    cv.shape(body, '#e2c36a', bevel=0.02, gloss=0.6)
    dish = rot(ell(0.5, 0.30, 0.075, 0.03), -20)
    cv.shape(dish, '#eef2f6', bevel=0.012, gloss=0.5)
    cv.shape(rot(rect(0.495, 0.30, 0.505, 0.37), -20), '#aeb6c0', bevel=0.004, shadow=0)
    cv.vignette(0.25); cv.grain(0.025); cv.frame('steel')
    return cv


if __name__ == '__main__':
    icons = [icon_pyramid(), icon_temple(), icon_dome(), icon_uranus_station(), icon_neptune(), icon_satellite()]
    n = len(icons)
    sheet = Image.new('RGB', (n * 262 + 6, 262 + 6 + 140), (38, 38, 42))
    for i, cv in enumerate(icons):
        sheet.paste(cv.render_big(256), (6 + i * 262, 6))
        small = cv.render()
        sheet.paste(small.convert('RGB'), (6 + i * 262, 272))
        sheet.paste(small.convert('RGB').resize((128, 128), Image.NEAREST), (6 + i * 262 + 70, 272))
    out = os.path.join(os.path.dirname(__file__), 'proto_sheet.png')
    sheet.save(out)
    print('saved', out)
