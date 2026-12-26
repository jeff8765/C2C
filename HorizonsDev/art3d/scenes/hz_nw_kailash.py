# -*- coding: utf-8 -*-
"""Mount Kailash: a near-symmetrical four-sided pyramid with a snow dome for a summit; its south face banded by
horizontal snow ledges and split by one vertical snow gully - the cross that pilgrims see from the south.

One part (opaque, 512 DXT1). The peak is a contour mesh (_m2_common.contour_mesh): 64 spokes, rings on the contours
of a rounded-square distance (superellipse p = 7) so the faces point to the compass points and the ledges are
crisp horizontal lines. Profile: a convex "domed tent" (z = TOP (1 - (d / D) ** 1.75)), terraced into ledges on the
faces; the south face carries a groove from just under the dome to the foot of the body.
Pass 2 (2026-11-13, after the kit owner's review "dark straight-sided plinth"; pass 1 is kept in
out/hz_nw_kailash/_prev_2026-11-13/): the banded body now stops at z = 42 and flares out (concave) into eleven buttresses
(the four corner ridges and seven more) and scree fans of different lengths, ending at an irregular outline, darker rock ribs on the
buttress crests, pale scree fans between them, the lowest flanks fading to a neutral grey-brown; everything off the
landmark sinks to z = -34 (review 2026-11-13, r6-3d). A prayer-flag pole with five lines of flags stands on the
south-east buttress (tiny boxes, baked colours).
Brief: HorizonsDev/staging/AN/art_AN.tsv (hz_nw_kailash): 0.85 plot, 1.2x a game mountain, exaggerate the bands and
the gully.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402
import texkit as tk  # noqa: E402
import _m2_common as c2  # noqa: E402

NAME = 'hz_nw_kailash'
TERRAINS = ['jagged', 'permafrost', 'tundra', 'rocky']
TOP = 98.0
D = 63.0            # the face meets the scree at about d = D
PSH = 7.0           # superellipse exponent: 2 = cone, large = square tower
LEDGE = 8.5         # ledge spacing on the faces
CROSS_Z = 58.0      # the broad snow ledge that makes the cross with the gully


def gully(x, y, d):
    """Depth (in distance units) of the south-face groove at (x, y)."""
    south = tk.smoothstep(0.0, -12.0, y)
    w = 3.2 + 0.05 * d
    return 4.0 * np.exp(-(x / w) ** 2) * south * tk.smoothstep(12, 24, d)


def peak_z(d):
    t = np.clip(d / D, 0, 1.2)
    z = TOP * np.clip(1 - t ** 1.75, 0, 1)
    face = tk.smoothstep(18, 30, z) * (1 - tk.smoothstep(80, 90, z))
    zt = mk.terrace(z, LEDGE, 0.55)
    return z + (zt - z) * 0.85 * face


FOOT_Z = 42.0                  # the banded body ends here; below it buttresses and scree aprons take over
D_FOOT = D * (1 - FOOT_Z / TOP) ** (1 / 1.75)
SPURS = [(45, 0.8), (135, 0.75), (225, 0.8), (315, 0.85), (12, 1.0), (98, 0.8), (168, 0.95), (200, 0.7), (342, 0.9),
         (250, 0.5), (290, 0.55)]


def ang_d(a, b):
    return np.abs((a - b + np.pi) % (2 * np.pi) - np.pi)


def spur_field(a):
    """0..1: how much a buttress runs out from the body at this angle (the four corner ridges and a few more)."""
    s = np.zeros(np.shape(a))
    for deg, w in SPURS:
        s = np.maximum(s, w * np.exp(-(ang_d(a, np.radians(deg)) / 0.16) ** 2))
    return s


def flare(X, Y, d):
    """Below FOOT_Z the body flares out (concave) into buttresses and scree aprons: the flare's length varies with
    the angle (long ridges at the spurs, short scree fans between), so the outline is irregular, not a square."""
    a = np.arctan2(Y, X)
    r = np.hypot(X, Y)
    rf = D_FOOT * c2.superellipse(PSH)(a)                              # the body's contour at z = FOOT_Z
    sp = spur_field(a)
    jit = 0.8 + 0.4 * c2.fbm2(np.cos(a) * 3, np.sin(a) * 3, 1.0, 2, 31)
    L = np.minimum((20 + 22 * sp) * jit, 72.0 - rf)   # in-game fix 2026-11-13: was 83 - rf (room for the toe)                    # never reaches the plot edge
    e = r - rf + (d - c2.sdist(X, Y, PSH)) * c2.superellipse(PSH)(a)   # the south cleft carries on down
    u = np.clip(e / L, 0, 1)
    z = FOOT_Z * (1 - u) ** (1.9 - 0.5 * sp) + 4.0 * sp * (1 - u) * u * 4   # buttress crests stand proud
    z += 2.2 * (c2.fbm2(X, Y, 1 / 6.0, 3, 21) - 0.5) * tk.smoothstep(0.5, 4, z)
    return z


def heights(X, Y):
    d0 = c2.sdist(X, Y, PSH)
    d = d0 + gully(X, Y, d0)
    zp = peak_z(d)
    # pass 2 (2026-11-13): the banded body ends at FOOT_Z and flares out into buttresses and scree aprons instead of
    # running down to the ground as a straight-sided plinth
    H = np.where(zp >= FOOT_Z, zp, flare(X, Y, d))
    H += 1.5 * (c2.fbm2(X, Y, 1 / 7.0, 3, 21) - 0.5) * tk.smoothstep(FOOT_Z, FOOT_Z + 6, H) * (1 - tk.smoothstep(80, 92, H))
    H = np.where(np.maximum(np.abs(X), np.abs(Y)) > 84.5, -34.0, H)
    # review 2026-11-13 (r6-3d): sink the off-landmark ground to -34 (was -4.5) - the wonder may stand on a hills
    # plot whose ground falls up to ~30 units towards the plot edge; a -4.5 apron would hang above it
    return np.where(H < 0.8, -34.0, H)


def flags():
    """A pole on the south-east spur with five lines of prayer flags (tiny boxes) running down to the ground."""
    px, py, ph = 44.0, -50.0, 15.0
    zb = float(heights(np.array([px]), np.array([py]))[0])
    parts = [mk.cylinder(0.7, ph + 2, seg=5, z0=zb - 2).colors((0, 1, 1, 1))]   # green = the pole
    top = np.array([px, py, zb + ph])
    for k, ang in enumerate(np.radians([200, 250, 300, 350, 40])):
        end = np.array([px + 22 * np.cos(ang), py + 22 * np.sin(ang), 0.0])
        end[2] = max(float(heights(np.array([end[0]]), np.array([end[1]]))[0]), 0.0) + 0.5
        for j in range(6):
            t = (j + 0.5) / 6
            p = top + (end - top) * t
            p[2] += -2.5 * np.sin(np.pi * t)                     # the line sags
            b = mk.box(2.2, 0.4, 1.8, z0=-0.9).rotate_z(np.degrees(ang)).translate(*p)
            b.colors(((j % 5) / 4.0, 0, 1, 1))                   # red channel = which colour, blue = flag tag
            parts.append(b)
    return mk.merge(parts)


FLAG_COLS = ['#2a62c9', '#f2f2f2', '#d0302a', '#2f9a48', '#e8c22a']


def shader(S):
    P, N = S['P'], S['N']
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    nz = N[:, 2]
    tag = S['C']
    d0 = c2.sdist(x, y, PSH)
    g = gully(x, y, d0)
    # rock: dark brown-grey conglomerate with fine horizontal striations
    zn = z + 1.2 * (tk.fbm(P, 1 / 14.0, 2, 3) - 0.5)
    stri = 0.5 + 0.5 * np.sin(zn * 2.1)
    rock = tk.mix(np.tile(tk.C('#3f332d'), (len(P), 1)), tk.C('#57483e'), stri * 0.6)
    rock = rock * (0.85 + 0.3 * tk.fbm(P, 1 / 3.0, 2, 9))[:, None]
    # scree and plateau: rust-brown and ochre scree (muted), bare brown-grey ground at the edge
    scree = tk.mix(np.tile(tk.C('#7a5240'), (len(P), 1)), tk.C('#94704e'), tk.fbm(P, 1 / 10.0, 3, 5))
    scree = scree * (0.82 + 0.3 * tk.fbm(P, 1 / 3.0, 2, 19))[:, None]
    # buttress crests and steep bits of the apron: dark rock ribs running down
    sp = spur_field(np.arctan2(y, x))
    rib = np.clip(tk.smoothstep(0.6, 0.35, nz) + sp * tk.smoothstep(8, 26, z) * 0.9, 0, 1)
    rib = rib * tk.smoothstep(0.3, 0.5, tk.fbm(P * np.array([1.0, 1.0, 0.3]), 1 / 4.0, 2, 28) + 0.15)
    scree = tk.mix(scree, rock * 1.1, rib * 0.75)
    # scree fans: lighter streaks running down between the buttresses
    fan = tk.smoothstep(0.55, 0.7, tk.fbm(P * np.array([1.0, 1.0, 0.25]), 1 / 4.0, 2, 27)) * (1 - sp)
    scree = tk.mix(scree, tk.C('#a89078'), fan * 0.5 * tk.smoothstep(26, 8, z))
    col = tk.mix(scree, rock, tk.smoothstep(FOOT_Z - 6, FOOT_Z + 2, z))
    # the lower flanks fade to a neutral grey-brown that sits on jagged, rocky, tundra and permafrost ground alike
    col = tk.mix(col, tk.C('#7c7369'), tk.smoothstep(22, 3, z) * 0.75)
    # snow ledges: the top of every ledge step holds a band of snow - continuous on the south face, broken elsewhere
    south = tk.smoothstep(-0.2, -0.75, N[:, 1] / np.maximum(np.hypot(N[:, 0], N[:, 1]), 1e-6)) * tk.smoothstep(0, -20, y)
    phase = ((zn + 0.6) % LEDGE) / LEDGE
    band = tk.smoothstep(0.7, 0.78, phase) * (1 - tk.smoothstep(0.93, 0.99, phase))
    broken = tk.smoothstep(0.45, 0.6, tk.fbm(P * np.array([0.3, 0.3, 1.0]), 1 / 6.0, 3, 17))
    band = band * (south + (1 - south) * broken * 0.35)
    cross = tk.smoothstep(4.0, 2.0, np.abs(zn - CROSS_Z)) * south
    flat = tk.smoothstep(0.75, 0.92, nz) * 0.7
    faces = tk.smoothstep(FOOT_Z - 5, FOOT_Z + 1, z)
    snow = np.maximum(np.maximum(band, cross), flat) * faces
    snow = np.maximum(snow, tk.smoothstep(83, 90, z + 4 * (tk.fbm(P, 1 / 8.0, 2, 2) - 0.5)))   # the dome
    snow = np.maximum(snow, tk.smoothstep(0.8, 2.0, g) * tk.smoothstep(20, 28, z))   # the gully
    col = tk.mix(col, tk.C('#eef0f6'), np.clip(snow, 0, 1))
    ao = PROBE.ao(P, N, radius=26, dirs=10, steps=8, strength=0.75)
    col = col * (0.62 + 0.38 * ao)[:, None]
    # prayer flags and pole (tagged geometry)
    isflag = tag[:, 2] > 0.5
    which = np.clip(np.round(tag[:, 0] * 4), 0, 4).astype(int)
    fc = np.array([tk.C(c) for c in FLAG_COLS])[which]
    fc = np.where((tag[:, 1] > 0.5)[:, None], tk.C('#6b5a44'), fc)
    col[isflag] = fc[isflag]
    return np.clip(col, 0, 1)


def build():
    global PROBE
    levels = np.r_[np.linspace(3, 20, 6), np.linspace(21.5, D_FOOT + 1.0, 21), np.linspace(D_FOOT + 3.2, 86, 14)]
    # in-game fix 2026-11-13: off the landmark the ground slopes on down below the game's ground (c2.toe; outermost ring stays at -34)
    peak = c2.contour_mesh(lambda X, Y: c2.toe(X, Y, heights(X, Y), rim_last=64), levels, n_theta=64, shape=c2.superellipse(PSH))
    peak.crease_normals(40)
    peak.c = np.tile([0.0, 0.0, 0.0, 1.0], (peak.nvert, 1))
    fl = flags()
    m = mk.merge([peak, fl])
    m = mk.box_unwrap(m, texels=512, pad_px=3)
    PROBE = tk.HeightProbe(mk.Mesh(peak.v, peak.f), res=256)
    img = tk.bake(m, 512, shader, ss=2)
    m.c = None
    print(mk.budget(m), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    notes = [
        'Exaggerated: the south-face cross - ledges every 8.5 units each carrying a snow band, a broad band at z 58, and a vertical groove 4 units deep filled with snow from under the dome down into the buttresses; the snow dome is pure white so the summit reads as a cap.',
        'Compromised: the real faces are not this regular and the gully and bands are far finer; below z = 42 the body flares into eleven buttresses and scree fans of invented lengths (pass 2, replacing the plinth); the prayer flags (five lines on a pole on the south-east buttress) are a few pixels at game zoom.',
        'Only the game can tell: whether the white bands survive the game\'s mip selection at default zoom (in the previewer they hold), and whether 100 units of mountain next to terrain peaks reads as sacred and singular rather than as one more peak.',
    ]
    return c2.finish(NAME, [nifkit.Part('kailash', m, NAME + '.dds')], {NAME + '.dds': (img, 'dxt1')},
                     TERRAINS, refs=('everest', 'fuji'), notes=notes,
                     btn=dict(terrain='jagged', pitch=18, zoom=1.0, target_z=0.5))


if __name__ == '__main__':
    build()
