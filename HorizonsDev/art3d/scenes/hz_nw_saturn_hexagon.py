# -*- coding: utf-8 -*-
"""Saturn's Hexagon (Saturn, terrain SATURN) - the six-sided jet stream round Saturn's north pole as a flat decal.

One blended sheet 3 units above the cloud deck, cut to a hexagonal outline (corners of the grid dropped where the
texture is fully clear). The 512 DXT5 texture is drawn analytically so the six sides stay EXACTLY straight:
* the jet: a pale cream band one twelfth of the hexagon's width, streaked along its length, edged by thin dark lines;
* nested hexagons inside it, alternating gold and blue-grey (the colours Cassini saw change with the seasons) and
  darkening towards the middle;
* the polar vortex: a small dark eye with bright spiral arms, exaggerated to about one seventh of the width;
* outside, a butterscotch halo with faint bands that fades into the mod's lemon-yellow Saturn terrain.
Vertices of the hexagon point east and west (flat sides to the north and south, facing the camera).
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

NAME = 'hz_nw_saturn_hexagon'
E = 88.0          # sheet half-extent
R = 74.0          # circumradius of the jet's centre line (vertex to vertex 148)
NORMALS = np.array([[np.cos(a), np.sin(a)] for a in np.radians([30, 90, 150])])


def hexr(X, Y):
    """1 on the hexagon of circumradius R (vertices at 0, 60 ... degrees), < 1 inside; straight sides."""
    p = np.stack([X, Y], -1)
    return np.abs(p @ NORMALS.T).max(-1) / (R * np.cos(np.radians(30)))


def texture(size=512):
    X, Y = c5.texel_world(size, E, E)
    h = hexr(X, Y)
    r = np.hypot(X, Y) / R
    th = np.arctan2(Y, X)
    px = 1.0 / (size / (2 * E)) / R            # one texel in h units (approx.)
    # coordinate along the perimeter: streaks run along the sides
    along = th * 6.0
    st = c5.fbm2(along * 1.5, h * 40.0, 1.0, 4, 3)
    st2 = c5.fbm2(along * 5.0, h * 90.0, 1.0, 3, 4)
    wav = c5.fbm2(X / 25.0, Y / 25.0, 1.0, 3, 9)
    # ---- inside: nested hexagons, gold / blue-grey, rounding off towards the pole, darkening inward
    hh = r + (h - r) * tk.smoothstep(0.25, 0.85, h) + 0.035 * (wav - 0.5)
    nest = 0.5 + 0.5 * np.cos((hh - 0.62) * 2 * np.pi * 2.6)
    gold = c5.ramp2(st, [(0.0, '#b08a4c'), (0.5, '#c8a466'), (1.0, '#dabd86')])
    blue = c5.ramp2(st, [(0.0, '#7a8790'), (1.0, '#9eaab0')])
    inner = c5.mix2(gold, blue, tk.smoothstep(0.35, 0.95, nest) * tk.smoothstep(0.3, 0.5, hh) * tk.smoothstep(0.95, 0.85, hh))
    inner = inner * (0.70 + 0.30 * tk.smoothstep(0.1, 0.8, hh))[..., None]
    # ---- the vortex: dark eye with bright spiral arms
    rv = np.hypot(X, Y) / 16.0
    tw = th + 3.5 * np.log(np.maximum(rv, 0.05))
    arms = 0.5 + 0.5 * np.cos(3 * tw + 2 * (st2 - 0.5))
    vort = c5.mix2(np.broadcast_to(tk.C('#3e3428'), inner.shape), np.broadcast_to(tk.C('#e4d2a6'), inner.shape),
                   (arms ** 3) * tk.smoothstep(0.25, 0.7, rv) * 0.85)
    vort = c5.mix2(vort, np.broadcast_to(tk.C('#2a221a'), inner.shape), tk.smoothstep(0.35, 0.0, rv))
    col = c5.mix2(inner, vort, tk.smoothstep(1.35, 0.9, rv))
    # ---- the jet band (straight edges) with thin dark edging lines
    w = 1.0 / 12.0 * 2 * R / (2 * R * np.cos(np.radians(30)))    # band width in h units (1/12 of the width)
    hw = w / 2
    band = c5.ramp2(st * 0.6 + st2 * 0.4, [(0.0, '#d8c494'), (0.5, '#ece0bc'), (1.0, '#fbf3dc')])
    inband = tk.smoothstep(hw + px, hw - px, np.abs(h - 1.0))
    edge = np.exp(-((np.abs(h - 1.0) - hw - 1.2 * px) / (1.4 * px)) ** 2)
    # ---- outside: butterscotch halo with bands fading into the lemon terrain
    out_b = 0.5 + 0.5 * np.sin(np.hypot(X, Y) / 4.5 + 3 * (wav - 0.5))     # latitude circles round the pole
    outside = c5.ramp2(out_b * 0.7 + st2 * 0.3, [(0.0, '#bf9a50'), (0.5, '#d9bb6c'), (1.0, '#efd88a')])
    col = c5.mix2(col, outside, tk.smoothstep(1.0 - hw, 1.0 + hw, h))
    col = c5.mix2(col, band, inband)
    col = c5.mix2(col, np.broadcast_to(tk.C('#6e5634'), col.shape), np.clip(edge, 0, 1) * 0.9)
    # ---- alpha: opaque inside and on the jet, halo fading out by h = 1.17 (and before the sheet's edge)
    a_in = tk.smoothstep(1.0 + hw + 3 * px, 1.0 + hw + px, h) * 0.97
    a_halo = tk.smoothstep(1.27, 1.03, 0.5 * (h + r) + 0.06 * (wav - 0.5)) * 0.8
    a = np.maximum(a_in, a_halo) * tk.smoothstep(E, E - 4, np.maximum(np.abs(X), np.abs(Y)))
    return c5.rgba(col, a)


def build():
    m = c5.decal_sheet(E, E, 41, 41, lambda X, Y: np.full(X.shape, 3.0), keep=lambda X, Y: 0.5 * (hexr(X, Y) + np.hypot(X, Y) / R) < 1.33)
    part = nifkit.Part('hexagon', m, NAME + '.dds', kind='blend', emissive=(0.05, 0.05, 0.05))
    print(mk.budget(m))
    d = landmark.finish(NAME, [part], {NAME + '.dds': (texture(), 'dxt5')}, terrain='saturn', refs=['uluru'])
    c5.button(NAME, 'saturn', target=(0.0, 0.0, 0.0), dist=290.0, pitch=80.0)
    c5.write_notes(NAME,
                   'the hexagon is drawn as a crisp analytic shape with dark edging lines on both sides of the cream jet and nested gold / blue-grey hexagons inside, and the polar vortex is about twice its real relative size, so six straight sides and a dark eye read even on the mod\'s lemon-yellow Saturn terrain',
                   'no relief and no motion; the real hexagon is a cloud band in a hazy, low-contrast atmosphere - the edging lines and blue-grey nesting are artistic emphasis, and the halo is butterscotch while the terrain is a much brighter lemon',
                   'whether the 3-unit float is enough over the Saturn plot and how the butterscotch halo looks against saturnblend.dds blending into neighbouring plots')
    return d


if __name__ == '__main__':
    build()
