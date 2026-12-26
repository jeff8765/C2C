# -*- coding: utf-8 -*-
"""Great Dark Spot (Neptune, terrain NEPTUNE) - the dark storm Voyager 2 saw in 1989, as two blended layers.

* 'deck' (z 3): a 172 x 150 sheet; the dark oval (120 x 60 units, 2 : 1, a little north of centre) - deep blue body,
  darker core, soft edge - on a lighter azure field (so it separates from the dark mottles of the mod's Neptune
  terrain) and faint lighter bands, fading out to the rim. The companion
  clouds' faint shadows are painted onto it (offset away from the game's sun).
* 'clouds' (z 7.5, 4.5 units higher - about 5 percent of a mountain): brilliant white, streaky, lenticular companion
  clouds in an arc hugging the oval's SOUTHERN edge and a long streamer trailing beyond its EASTERN end. Its sheet
  covers only the south-east, so its bound centre lies nearer the camera than the deck's and the sorter draws it
  second (both previews checked).
Textures 512 DXT5 (deck) + 256 DXT5 (clouds).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import _m5_common as c5  # noqa: E402  M5's private helpers
import landmark  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402
import texkit as tk  # noqa: E402

NAME = 'hz_nw_great_dark_spot'
EX, EY = 86.0, 75.0
CX, CY, RX, RY = -8.0, 10.0, 60.0, 30.0
ZD, ZC = 3.0, 7.5
CL = (-60.0, 88.0, -48.0, 14.0)        # cloud sheet rectangle x0 x1 y0 y1


def ell(X, Y):
    xn, yn = (X - CX) / RX, (Y - CY) / RY
    return np.hypot(xn, yn), np.arctan2(yn, xn)


def cloud_mask(X, Y):
    rn, th = ell(X, Y)
    wob = c5.fbm2(X / 18.0, Y / 18.0, 1.0, 3, 35) - 0.5
    south = tk.smoothstep(0.05, -0.55, np.sin(th))
    # broken arc along the southern edge, a little outside the oval, wavy and of varying width
    arc = np.exp(-((rn - 1.13 - 0.10 * wob) / (0.11 + 0.07 * (wob + 0.5))) ** 2) * south
    arc2 = np.exp(-((rn - 1.42 - 0.12 * wob) / 0.07) ** 2) * tk.smoothstep(-0.3, -0.8, np.sin(th)) * tk.smoothstep(0.5, -0.4, np.cos(th)) * 0.9
    # bright clump at the south-west flank (the brightest companion in Voyager's images)
    clump = np.exp(-(((X - (CX - 28)) / 22.0) ** 2 + ((Y - (CY - 32)) / 8.0) ** 2))
    # streamer trailing east from the oval's eastern end, drifting south and spreading
    xe = X - (CX + RX * 0.7)
    yc = CY - 12.0 - 0.12 * np.clip(xe, 0, None) + 3 * wob
    w = 5.0 + 0.07 * np.clip(xe, 0, None)
    tail = np.exp(-((Y - yc) / w) ** 2) * tk.smoothstep(-12, 4, xe) * tk.smoothstep(87, 55, X)
    tail2 = np.exp(-((Y - yc + 10.0) / 2.2) ** 2) * tk.smoothstep(0, 22, xe) * tk.smoothstep(84, 50, X) * 0.8
    base = np.maximum.reduce([arc, arc2, clump, tail, tail2])
    # streaky, lenticular, broken: noise stretched east-west, thresholded into separate wisps
    st = c5.fbm2(X / 30.0, Y / 2.2, 1.0, 4, 31)
    st2 = c5.fbm2(X / 9.0, Y / 1.4, 1.0, 3, 32)
    brk = tk.smoothstep(0.35, 0.6, c5.fbm2(X / 22.0, Y / 9.0, 1.0, 3, 33))
    m = base * (0.3 + 1.0 * st) * (0.6 + 0.6 * st2) * (0.6 + 0.4 * brk)
    return np.clip(tk.smoothstep(0.10, 0.5, m), 0, 1)


def deck_texture(size=512):
    X, Y = c5.texel_world(size, EX, EY)
    rn, th = ell(X, Y)
    n1 = c5.fbm2(X / 16.0, Y / 6.0, 1.0, 4, 3)
    n2 = c5.fbm2(X / 35.0, Y / 35.0, 1.0, 3, 4)
    # azure deck with faint lighter bands
    band = 0.5 + 0.5 * np.sin(Y / 9.0 + 3 * (n2 - 0.5))
    deck = c5.ramp2(band * 0.7 + n1 * 0.3, [(0.0, '#2a44b4'), (0.5, '#3a5cc4'), (1.0, '#5d86da')])
    # a lighter azure field round the storm (Voyager's spot sat in brighter cloud) so the dark oval separates from the
    # dark mottles of the mod's Neptune terrain
    near = tk.smoothstep(2.1, 1.1, rn + 0.25 * (n2 - 0.5))
    deck = c5.mix2(deck, c5.ramp2(n1, [(0.0, '#5a86d8'), (1.0, '#8cb0ec')]), 0.8 * near)
    # a pale grey-blue collar hugging the oval (review: lift the dark spot off the deep-blue terrain)
    collar = np.exp(-((rn - 1.12) / 0.16) ** 2)
    deck = c5.mix2(deck, c5.ramp2(n1, [(0.0, '#9fb3d6'), (1.0, '#c3d1ea')]), 0.75 * collar)
    # the oval: dark blue body, darker core, slight swirl
    tw = th + 1.5 * (1 - np.clip(rn, 0, 1))
    sw = c5.fbm2(rn * 5.0, np.cos(tw) * 2.0, 1.0, 4, 7, Z=np.sin(tw) * 2.0)
    oval = c5.ramp2(sw, [(0.0, '#141c52'), (0.5, '#1e2c6e'), (1.0, '#2c4088')])
    oval = c5.mix2(oval, np.broadcast_to(tk.C('#0c1240'), oval.shape), tk.smoothstep(0.55, 0.15, rn) * 0.8)
    edge = tk.smoothstep(1.05, 0.85, rn + 0.06 * (n1 - 0.5))
    col = c5.mix2(deck, oval, edge)
    # faint shadows of the companion clouds (cast away from the sun)
    dx, dy = c5.shadow_offset(ZC - ZD)
    sh = cloud_mask(X + dx * 1.3, Y + dy * 1.3)
    col = col * (1 - 0.35 * sh)[..., None]
    d = (np.abs(X / EX) ** 3 + np.abs(Y / EY) ** 3) ** (1 / 3.0) + 0.1 * (n2 - 0.5)
    a = np.maximum(tk.smoothstep(0.98, 0.6, d) * np.maximum(0.4 * (0.5 + band), 0.8 * near), edge * 0.97 * tk.smoothstep(1.0, 0.85, d))
    a = np.maximum(a, 0.8 * sh * tk.smoothstep(1.0, 0.85, d))
    return c5.rgba(col, a)


def cloud_texture(size=256):
    X, Y = c5.texel_rect(size, *CL)
    m = cloud_mask(X, Y)
    n = c5.fbm2(X / 10.0, Y / 3.0, 1.0, 3, 40)
    col = c5.ramp2(n, [(0.0, '#dfe6f4'), (1.0, '#ffffff')])
    # soften to nothing before the sheet's edge
    x0, x1, y0, y1 = CL
    fade = tk.smoothstep(0, 5, np.minimum.reduce([X - x0, x1 - X, Y - y0, y1 - Y]))
    return c5.rgba(col, np.clip(m * 1.15, 0, 0.98) * fade)


def build():
    deck = c5.decal_sheet(EX, EY, 33, 29, lambda X, Y: np.full(X.shape, ZD))
    clouds = c5.rect_sheet(*CL, 30, 13, lambda X, Y: np.full(X.shape, ZC))
    parts = [nifkit.Part('deck', deck, NAME + '.dds', kind='blend', emissive=(0.04, 0.04, 0.05)),
             nifkit.Part('clouds', clouds, NAME + '_clouds.dds', kind='blend', emissive=(0.12, 0.12, 0.12))]
    print(mk.budget([deck, clouds]))
    d = landmark.finish(NAME, parts, {NAME + '.dds': (deck_texture(), 'dxt5'), NAME + '_clouds.dds': (cloud_texture(), 'dxt5')},
                        terrain='neptune', refs=['uluru'])
    c5.button(NAME, 'neptune', target=(6.0, -4.0, 0.0), dist=215.0, pitch=70.0)
    c5.write_notes(NAME,
                   'the oval is near-black navy against the mod\'s saturated blue Neptune and the white companion clouds are pure white, 4.5 units above the deck with a painted shadow, so "dark eye with a white brow" reads at game zoom',
                   'two blended layers instead of real cloud volume; the storm is drawn as Voyager 2 saw it in 1989 (it was gone by 1994), the clouds are static and their shadow is painted for the game sun only',
                   'whether the engine sorts the two blended layers like the previewer (cloud sheet\'s bound centre is south-east of and higher than the deck\'s), and how the 4.5-unit gap reads at the game\'s camera angle')
    return d


if __name__ == '__main__':
    build()
