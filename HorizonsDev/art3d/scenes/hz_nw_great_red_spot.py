# -*- coding: utf-8 -*-
"""Great Red Spot (Jupiter, terrain JUPITER) - final landmark, grown from the sample scenes/great_red_spot.py.

One blended decal (kind 'blend', sorted, no depth write) over 172 x 148 units of the plot, floating 3 units above the
cloud deck at its rim and rising in a very slight dome to 6 units over the storm. Texture 512 DXT5, everything painted:
* the oval (126 x 90 units, 1.4 : 1, centred a little east so the wake has room in the west): calm salmon core,
  brick-red body with spiral streaks turning ANTICLOCKWISE seen from above, a darker eye wall, a thin cream collar
  (the "Red Spot Hollow");
* the cloud bands outside follow potential flow round the oval (they bulge round it north and south) - dark brown
  South Equatorial Belt to the north, cream South Tropical Zone to the south;
* a turbulent, swirling wake of white and brown eddies trailing off to the WEST;
* alpha fades to nothing towards a rounded-rectangle rim, with noise, so it melts into Jupiter's banded terrain.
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

NAME = 'hz_nw_great_red_spot'
EX, EY = 86.0, 76.0            # decal half-extent
CX, RX, RY = 16.0, 60.0, 43.0  # the oval


def zfun(X, Y):
    rn = np.hypot((X - CX) / RX, Y / RY)
    return 3.0 + 3.0 * np.clip(1 - rn * rn, 0, 1)


def texture(size=512):
    X, Y = c5.texel_world(size, EX, EY)
    xn, yn = (X - CX) / RX, Y / RY
    rn = np.hypot(xn, yn)
    th = np.arctan2(yn, xn)
    # ---- inside: anticlockwise spiral (angle advances inward), visible arms + fine streaks
    tw = th + 4.0 * (1 - np.clip(rn, 0, 1)) ** 1.2
    s1 = c5.fbm2(rn * 6.0, np.cos(tw) * 2.0, 1.0, 5, 3, Z=np.sin(tw) * 2.0)
    s2 = c5.fbm2(rn * 26.0, np.cos(tw) * 9, 1.0, 3, 8, Z=np.sin(tw) * 9)
    arms = 0.5 + 0.5 * np.sin(2 * tw + rn * 7.0 + 4 * (s1 - 0.5))
    s = np.clip(0.30 * s1 + 0.20 * s2 + 0.60 * arms ** 1.5, 0, 1)
    core = c5.ramp2(s, [(0.0, '#a5452c'), (0.6, '#be5a3c'), (1.0, '#d27556')])
    body = c5.ramp2(s, [(0.0, '#8a2717'), (0.35, '#b03a22'), (0.7, '#cf6538'), (1.0, '#eaa678')])
    col = c5.mix2(core, body, tk.smoothstep(0.18, 0.40, rn))
    # dark eye wall then the pale collar
    col = col * (1 - 0.35 * np.exp(-((rn - 0.82) / 0.055) ** 2))[..., None]
    collar = c5.ramp2(s2, [(0.0, '#e6cda8'), (1.0, '#f8eedb')])
    col = c5.mix2(col, collar, tk.smoothstep(0.87, 0.95, rn))
    # ---- outside: bands deflected round the oval (potential flow round a cylinder)
    r2 = np.maximum(rn * rn, 1e-6)
    psi = np.where(rn > 1, yn * (1 - 1 / r2), 0.0)
    turb = c5.fbm2(X / 30.0, Y / 30.0, 1.0, 4, 11)
    lat = psi * RY + 7 * (turb - 0.5)            # stream "latitude" in units
    fine = 0.5 + 0.5 * np.sin(lat / 2.6 + 2.5 * c5.fbm2(X / 10.0, Y / 40.0, 1.0, 3, 5))
    north = c5.ramp2(fine, [(0.0, '#5e3220'), (0.45, '#8a4e30'), (1.0, '#c08a5c')])      # S. Equatorial Belt
    south = c5.ramp2(fine, [(0.0, '#c9a77c'), (0.5, '#e8d8bc'), (1.0, '#fbf4e6')])      # S. Tropical Zone
    band = c5.mix2(south, north, tk.smoothstep(6, 20, lat))
    band = c5.mix2(band, c5.ramp2(fine, [(0.0, '#a8794e'), (1.0, '#d9bf98')]), tk.smoothstep(-14, -30, lat))
    # thin white streams hugging the collar
    hug = np.exp(-((rn - 1.07) / 0.06) ** 2) * (rn > 1)
    band = c5.mix2(band, np.broadcast_to(tk.C('#fbf5ea'), band.shape), 0.7 * hug)
    # ---- the wake: turbulent eddies trailing to the west (and along the north-west flank)
    wx = np.clip((-xn - 0.75) / 1.2, 0, 1)
    wy = np.abs(yn - 0.25 - 0.25 * wx)
    wmask = tk.smoothstep(0.0, 0.25, wx) * tk.smoothstep(1.15, 0.6, wy)
    q1 = c5.fbm2(X / 18.0, Y / 18.0, 1.0, 4, 21)
    q2 = c5.fbm2(X / 18.0 + 5.2, Y / 18.0 + 1.3, 1.0, 4, 22)
    edd = c5.fbm2(X / 11.0 + 5 * q1, Y / 11.0 + 5 * q2, 1.0, 5, 23)
    swirl = 0.5 + 0.5 * np.sin(12 * edd + 4 * q1)
    wake = c5.ramp2(swirl, [(0.0, '#5a301c'), (0.3, '#9a6440'), (0.62, '#dcc6a2'), (1.0, '#fffaf0')])
    band = c5.mix2(band, wake, wmask)
    col = c5.mix2(band, col, tk.smoothstep(1.02, 0.97, rn))
    # ---- alpha: solid storm, translucent surroundings fading to a noisy rounded-rectangle rim
    d = (np.abs(X / EX) ** 3 + np.abs(Y / EY) ** 3) ** (1 / 3.0) + 0.12 * (turb - 0.5)
    near = tk.smoothstep(2.0, 1.1, rn)
    a_out = tk.smoothstep(0.99, 0.72, d) * np.maximum(0.55 + 0.35 * near, 0.92 * wmask)
    a = np.maximum(a_out, tk.smoothstep(1.06, 0.98, rn) * 0.98 * tk.smoothstep(1.0, 0.85, d))
    return c5.rgba(col, a)


def build():
    m = c5.decal_sheet(EX, EY, 37, 33, zfun)
    part = nifkit.Part('red_spot', m, NAME + '.dds', kind='blend', emissive=(0.05, 0.05, 0.05))
    print(mk.budget(m))
    d = landmark.finish(NAME, [part], {NAME + '.dds': (texture(), 'dxt5')}, terrain='jupiter', refs=['uluru'])
    c5.button(NAME, 'jupiter', target=(2.0, 0.0, 0.0), dist=300.0, pitch=72.0)
    c5.write_notes(NAME,
                   'the red is deeper and more saturated than Juno/Voyager colour (brick 180,60,40 instead of salmon) and the cream collar and dark eye wall are drawn as crisp rings, so the oval pops against the mod\'s khaki-yellow Jupiter bands; the bands bulge visibly round it',
                   'static texture (no slow rotation); the wake and bands are painted on a flat translucent sheet, so there is no relief at all apart from a 3-unit dome',
                   'how the translucent rim blends with the real jupiter.dds banding and tiling scale, and whether other blended things (units\' selection circles, borders) sort cleanly over a 172-unit sheet')
    return d


if __name__ == '__main__':
    build()
