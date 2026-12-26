# -*- coding: utf-8 -*-
"""Maxwell Montes: the highest mountains of Venus (11 km), a folded massif in Ishtar Terra.

Brief (staging/AS/art_AS.tsv): about 1.2 times the game mountain; an elongated block 1.6 times as long as wide set
diagonally across the plot; a steep abrupt front on the western side and a long gentle slope on the eastern side; the
whole massif ribbed by parallel folded ridges and valleys along its length; a round crater with an inner ring
(Cleopatra) on the gentle slope; burnt-orange basalt, lighter ridges, darker valleys, the highest ridges with a pale
silvery "radar-bright" sheen (the metal frost of the Venus highlands); diffuse orange light.

One opaque part: a heightfield on a grid laid ALONG the massif (72 x 48 vertices over 172 x 112 units, the corners beyond the lens dropped in the massif's
own frame, then turned 45 degrees: long axis south-west to north-east) so the ridges follow grid rows and stay crisp
with few triangles; the steep front faces north-west (away from the game's camera and sun - the camera sees the
corrugated gentle slope, the crater and the silvery crest line), the gentle slope faces south-east. Top 98 units
(Everest's model 114). Everything below +0.5 is sunk to -4. Texture 512 DXT1 from box_unwrap (the front is steep).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import landmark  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402
import texkit as tk  # noqa: E402
import _m4_common as cm  # noqa: E402

NAME = 'hz_nw_maxwell_montes'
TERRAIN = 'venus_highlands'
HMAX = 98.0
LS, LT = 172.0, 112.0          # grid extent along / across the massif
ANG = 45.0                    # long axis turned from east towards north (south-west to north-east)
TC = -20.0                    # the crest line, on the north-west side of the centre line
PERIOD = 10.5                 # ridge spacing
CRATER = (6.0, 20.0, 9.0)     # (s, t, radius) of Cleopatra on the gentle slope


def local(X, Y):
    a = np.radians(ANG)
    s = X * np.cos(a) + Y * np.sin(a)
    t = X * np.sin(a) - Y * np.cos(a)          # t > 0: south-east (gentle) side
    return s, t


def ridge_phase(s, t):
    """Phase of the corrugation: ridges run along s, gently folded (sinuous) as real fold belts are."""
    return 2 * np.pi * (t + 3.5 * np.sin(s / 23.0 + 0.6) + 1.5 * np.sin(s / 9.0)) / PERIOD


def heights_local(s, t):
    # footprint: long along s with rounded, ragged ends (the ends taper over the last 30 units); the sides are the
    # steep front (north-west) and the foot of the gentle slope (south-east), both wandering with noise
    ns = tk.fbm(tk.p3(s * 0.5, 0.0 * s), 1 / 18.0, 3, 31).reshape(np.shape(s))
    nt = tk.fbm(tk.p3(0.0 * t, t * 0.5), 1 / 14.0, 3, 32).reshape(np.shape(s))
    half = 70.0 + 18.0 * (nt - 0.5) - 8.0 * np.clip(t / 40.0, 0, 1)
    g = tk.smoothstep(half, half - 34.0, np.abs(s - 2.0))
    t_front = -44.0 + 10.0 * (ns - 0.5)
    t_foot = 50.0 + 14.0 * (ns - 0.5) - 10.0 * (1 - g)
    front = tk.smoothstep(t_front, TC + 3.0, t) ** 1.3
    back = np.clip(1 - (t - TC) / (t_foot - TC), 0, 1) ** 1.1
    p = np.where(t < TC, front, back)
    # a broad summit: the top of the profile is flattened a little
    p = np.minimum(p * 1.12, 1.0)
    h = HMAX * g ** 0.8 * p
    # corrugation: parallel folded ridges, strongest on the gentle slope, sharp-crested
    ph = ridge_phase(s, t)
    rib = 1 - np.abs(np.sin(ph / 2))                                       # 0..1, sharp crests
    rib = rib ** 1.6
    vary = 0.55 + 0.9 * tk.fbm(tk.p3(s, t * 0.3), 1 / 20.0, 2, 41).reshape(np.shape(s))     # uneven ridges
    amp = (4.0 + 0.07 * h) * (t > TC - 6) * np.clip(g * 2.0, 0, 1) * vary
    h = h + amp * (rib - 0.4)
    # craggy relief: ridged noise (secondary summits, spurs on the front), stronger high up
    n = tk.fbm(tk.p3(s, t), 1 / 14.0, 3, 5).reshape(np.shape(s))
    rg = tk.ridged(tk.p3(s, t), 1 / 30.0, 2, 7).reshape(np.shape(s))
    h = h + (5.0 * (n - 0.5) + 7.0 * (rg - 0.35)) * tk.smoothstep(2, 30, h)
    # transverse gullies across the gentle slope break the corrugation into blocks
    gx = np.sin((s + 6.0 * np.sin(t / 11.0)) * 2 * np.pi / 31.0)
    gul = np.exp(-((gx - 1.0) / 0.12) ** 2) * (t > TC + 4) * tk.smoothstep(4, 25, h)
    h = h - 5.0 * gul
    # Cleopatra: a round crater with an inner ring on the gentle slope
    cs, ct, cr = CRATER
    d = np.hypot(s - cs, t - ct) / cr
    bowl = -11.0 * np.clip(1 - d * d, 0, 1) + 5.0 * np.exp(-((d - 1.0) / 0.22) ** 2) + 2.5 * np.exp(-((d - 0.45) / 0.12) ** 2)
    h = h + bowl * tk.smoothstep(10, 30, h)
    return np.where(h < 0.5, -4.0, h)


def build_mesh():
    S, T = mk.field(72, 48, LS, LT)
    # the grid's +y turns to the north-west; t is measured towards the south-east, so t = -y
    H = heights_local(S, -T)
    m = mk.heightfield(H, LS, LT, skirt=4.0, uv=False)
    m = cm.drop_sunk(m)
    # unwrap in the massif's own frame (charts fill the atlas instead of a turned bounding box), then turn it
    m.crease_normals(55.0)
    m = cm.drop_sunk(mk.box_unwrap(m, texels=512, pad_px=3))
    m.rotate_z(ANG)
    return m


def shader(S_):
    P, N = S_['P'], S_['N']
    s, t = local(P[:, 0], P[:, 1])
    z = P[:, 2]
    n1 = tk.fbm(P, 1 / 4.0, 3, 11)
    n2 = tk.fbm(P, 1 / 16.0, 3, 12)
    ph = ridge_phase(s, t)
    rib = (1 - np.abs(np.sin(ph / 2))) ** 1.6
    # burnt-orange basalt: valleys dark, ridges light
    col = tk.ramp(np.clip(rib * 0.85 + 0.25 * (n2 - 0.5), 0, 1), [(0.0, '#5e3c22'), (0.35, '#8a5c34'), (0.7, '#b0794a'), (1.0, '#c69560')])
    col = col * (0.9 + 0.2 * n1)[:, None]
    # steep front: darker, streaky rock
    steep = tk.smoothstep(0.75, 0.45, N[:, 2])
    col = tk.mix(col, tk.C('#6a4428') * (0.85 + 0.3 * n1)[:, None], steep * 0.6)
    # the radar-bright summit: silvery-white sheen on the high ridges
    hi = tk.smoothstep(HMAX * 0.42, HMAX * 0.7, z + 12 * (n2 - 0.5)) * (0.45 + 0.55 * rib)
    col = tk.mix(col, tk.C('#e4dccc') * (0.92 + 0.12 * n1)[:, None], np.clip(hi * 1.25, 0, 0.95))
    # the foot of the massif melts into the dark brown highland terrain
    col = tk.mix(col, cm.terrain_rgb(TERRAIN), tk.smoothstep(14, 2, z) * 0.75)
    ao = PROBE.ao(P, N, radius=26, dirs=10, steps=8, strength=0.9)
    col = col * (0.55 + 0.45 * ao)[:, None]
    # diffuse orange light under the clouds
    col = col * np.array([1.04, 0.97, 0.88])
    return np.clip(col, 0, 1)


def build():
    global PROBE
    m = build_mesh()
    # make sure the steep front ended up on the north-west side
    hi = m.v[m.v[:, 2] > HMAX * 0.6]
    print('summit centroid', hi[:, :2].mean(0).round(1))
    PROBE = tk.HeightProbe(m, res=320)
    img = tk.bake(m, 512, shader, ss=2)
    print(mk.budget(m), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    parts = [nifkit.Part('massif', m, NAME + '.dds', kind='opaque')]
    landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1')}, terrain=TERRAIN, refs=['everest', 'uluru'])
    cm.button(NAME, TERRAIN, pitch=40, frame=1.0, target_z=30.0, contrast=1.15)
    cm.notes(NAME,
             'the height (98 units: the real massif is 11 km on a 850 km block, about 1:80 - here 1:1.5), the steepness of the north-west front and the regularity of the fold ridges, and the silvery summit sheen',
             'Cleopatra crater is only 18 units wide (it must fit on the slope); the ridges are 10 units apart, so there are 9 of them where the real belt has dozens; the orange light is baked into the texture because the game lights Venus with the same white sun as Earth',
             'whether the orange cast clashes with the game\'s white sun on the dark Venus terrain, and whether a 98-unit massif on a flat plot looks right next to the terrain\'s own peaks')


if __name__ == '__main__':
    build()
