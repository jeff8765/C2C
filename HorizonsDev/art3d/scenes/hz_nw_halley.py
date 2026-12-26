# -*- coding: utf-8 -*-
"""Halley's Comet (terrains OUTER_SOLAR_SYSTEM, TRANSNEPTUNIAN_SPACE) - a dark peanut nucleus floating in open space.

Parts:
* 'nucleus' (opaque): a lumpy peanut 92 x 50 x 46 units (about 15 : 8 : 8 like Giotto's 15 x 8 x 8 km), pinched at
  its waist, with hills and pits; long axis turned 25 degrees from east and tilted, centred at z 48 like the mod's
  asteroids (z 31-70). Baked 512 DXT1 (box_unwrap atlas): matte black-brown with slightly paler patches and bright
  vent spots on the sunward side.
* 'coma' (blend, double-sided): the faint bluish glow round the nucleus (three crossed radial-gradient cards, 140 x 80
  units, alpha at most 0.3), a short faint tail pointing away from the game's sun (west-north-west; README: pick a
  diagonal) as two crossed ribbons, and a faint pale glow disc on the plane under the body (z 1) so the eye can
  place it over its plot - the black ground gives no other cue.
* 'jets' (blend, double-sided): three thin bright jets on the sunward (east-south-east) side, each three crossed
  cards fanning out from 3.5 to 24 units over 44 units - artistic licence, as the brief says: out here the real
  comet is frozen.
'coma' and 'jets' share one 512 DXT5 atlas. Written order inside each blended part: far to near.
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

NAME = 'hz_nw_halley'
CZ = 48.0
SUN = c5.SUN
TAIL = np.array([-SUN[0], -SUN[1], 0.0]) / np.hypot(SUN[0], SUN[1])


def nucleus():
    m = mk.ellipsoid(46.0, 25.0, 23.0, seg=56, rings=28)
    x = m.v[:, 0]
    pinch = 1 - 0.24 * np.exp(-((x - 4.0) / 15.0) ** 2)            # waist a little off-centre
    bulge = 1 + 0.08 * np.tanh(x / 20.0)                           # one end fatter
    m.v[:, 1] *= pinch * bulge
    m.v[:, 2] *= pinch * bulge
    m.smooth_normals()
    mk.displace(m, 3.2, 1 / 16.0, octaves=4, seed=3)
    # a few round pits
    rng = np.random.RandomState(2)
    for _ in range(7):
        c = m.v[rng.randint(len(m.v))]
        d = np.linalg.norm(m.v - c, axis=1)
        r = rng.uniform(5, 9)
        m.v -= m.n * (2.2 * np.clip(1 - (d / r) ** 2, 0, 1) ** 1.5)[:, None]
    m.smooth_normals()
    m.rotate_y(-10.0)
    m.rotate_z(25.0)
    m.translate(0, 0, CZ)
    return m.smooth_normals()


def jet_sites(m, k=3):
    s = m.n @ SUN
    cand = np.where(s > 0.72)[0]
    rng = np.random.RandomState(5)
    picks = []
    for i in rng.permutation(cand):
        if all(np.linalg.norm(m.v[i] - m.v[j]) > 16 for j in picks):
            picks.append(i)
        if len(picks) == k:
            break
    return picks


def nucleus_shader(sites):
    def shader(S):
        P, N = S['P'], S['N']
        n = tk.fbm(P, 1 / 12.0, 4, 7)
        n2 = tk.fbm(P, 1 / 4.0, 3, 8)
        col = tk.ramp(n * 0.7 + 0.3 * n2, [(0.0, '#2a2622'), (0.45, '#3a3530'), (0.75, '#4c4640'), (1.0, '#6a625a')])
        for p in sites:
            d = np.linalg.norm(P - p, axis=1)
            col = tk.mix(col, tk.C('#b8b2a6'), 0.8 * np.exp(-(d / 4.0) ** 2))
        # concavity darkening from the noise displacement
        return col * (0.85 + 0.3 * (n2 - 0.5))[:, None]
    return shader


def coma_rgba(w, h):
    yy, xx = (np.mgrid[0:h, 0:w] + 0.5)
    u, v = xx / w * 2 - 1, yy / h * 2 - 1
    r = np.hypot(u, v)
    n = c5.fbm2(u * 3, v * 3, 1.0, 3, 3)
    a = np.clip(1 - r, 0, 1) ** 2.0 * (0.85 + 0.3 * n) * 0.4
    col = c5.mix2(np.broadcast_to(tk.C('#a9c4f0'), a.shape + (3,)), np.broadcast_to(tk.C('#f4f8ff'), a.shape + (3,)), np.clip(1 - r * 1.4, 0, 1))
    return c5.rgba(col, a)


def tail_rgba(w, h):
    yy, xx = (np.mgrid[0:h, 0:w] + 0.5)
    s = xx / w                      # along the tail (u)
    t = yy / h                      # across (v)
    streak = c5.fbm2(s * 3.0, t * 12.0, 1.0, 3, 11)
    a = np.exp(-((t - 0.5) / (0.18 + 0.12 * s)) ** 2) * tk.smoothstep(0.0, 0.12, s) * (1 - s) ** 1.1 * (0.6 + 0.5 * streak) * 0.5
    col = np.broadcast_to(tk.C('#dfe8ff'), a.shape + (3,))
    return c5.rgba(col, a)


def jet_rgba(w, h):
    yy, xx = (np.mgrid[0:h, 0:w] + 0.5)
    u = xx / w
    s = 1 - yy / h
    streak = c5.fbm2(u * 6.0, s * 2.0, 1.0, 3, 21)
    a = np.exp(-((u - 0.5) / (0.1 + 0.2 * s)) ** 2) * (1 - s) ** 1.3 * tk.smoothstep(0.0, 0.05, s) * (0.6 + 0.5 * streak)
    col = np.broadcast_to(tk.C('#f6f8ff'), a.shape + (3,))
    return c5.rgba(col, np.clip(a * 0.95, 0, 0.9))


def glow_rgba(w, h):
    yy, xx = (np.mgrid[0:h, 0:w] + 0.5)
    u, v = xx / w * 2 - 1, yy / h * 2 - 1
    r = np.hypot(u, v)
    a = np.clip(1 - r, 0, 1) ** 1.6 * 0.28
    return c5.rgba(np.broadcast_to(tk.C('#8fa8d8'), a.shape + (3,)), a)


def build():
    m = nucleus()
    sites = [m.v[i].copy() for i in jet_sites(m)]
    site_n = [m.n[i].copy() for i in jet_sites(m)]
    mu = mk.box_unwrap(m, texels=512)
    img = tk.bake(mu, 512, nucleus_shader(sites))
    # ---- coma + tail + ground glow (atlas: coma top-left, glow top-right, tail bottom half)
    co = []
    gl = c5.quad(0, 0, 1.0, 62.0, 62.0, (1, 0, 0), (0, 1, 0))
    co.append((1e3, c5.atlas(gl, 0.75, 1.0, 0.0, 0.5)))                     # the plane first (farthest from the eye)
    tdir = TAIL
    tside = np.array([-tdir[1], tdir[0], 0.0])
    L = 84.0
    path = np.array([[tdir[0] * L * t, tdir[1] * L * t, CZ + 10.0 * t] for t in np.linspace(0, 1, 9)])
    widths = 22.0 + 30.0 * np.linspace(0, 1, 9)
    for side in (tside, np.array([0.0, 0.0, 1.0])):
        rib = c5.ribbon3d(path, widths, np.tile(side, (9, 1)))
        rib.uv = rib.uv[:, ::-1].copy()                                        # u along the tail, v across
        co.append((float(path[:, 1].mean()), c5.atlas(rib, 0.0, 1.0, 0.5, 1.0)))
    for (ux, uy) in (((1, 0, 0), (0, 1, 0)), ((1, 0, 0), (0, 0, 1)), ((0, 1, 0), (0, 0, 1))):
        q = c5.quad(0, 0, CZ, 70.0 if ux[0] else 60.0, 60.0 if uy[1] else 40.0, ux, uy)
        co.append((0.0, c5.atlas(q, 0.0, 0.5, 0.0, 0.5)))
    co.sort(key=lambda it: -it[0])
    coma = mk.merge([q for _, q in co])
    # ---- jets on the sunward side
    js = []
    for p, nn in zip(sites, site_n):
        d = nn + SUN
        cc = c5.crossed_cards(3.5, 24.0, 44.0, n=3, rows=4)
        cc.translate(0, 0, -1.5)
        c5.align_z_to(cc, d)
        cc.translate(*p)
        js.append((float(p[1]), c5.atlas(cc, 0.5, 0.75, 0.0, 0.5)))
    js.sort(key=lambda it: -it[0])
    jets = mk.merge([j for _, j in js])
    # atlas: top-left coma (256 x 256), top: jet (128 x 256) and ground glow (128 x 256), bottom half tail (512 x 256)
    atl = np.zeros((512, 512, 4))
    atl[:256, :256] = coma_rgba(256, 256)
    atl[:256, 256:384] = jet_rgba(128, 256)
    atl[:256, 384:] = glow_rgba(128, 256)
    atl[256:, :] = tail_rgba(512, 256)
    parts = [nifkit.Part('nucleus', mu, NAME + '.dds'),
             nifkit.Part('coma', coma, NAME + '_fx.dds', kind='blend', double_sided=True, emissive=(0.55, 0.6, 0.7)),
             nifkit.Part('jets', jets, NAME + '_fx.dds', kind='blend', double_sided=True, emissive=(0.7, 0.72, 0.75))]
    print(mk.budget([mu, coma, jets]))
    d = landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1'), NAME + '_fx.dds': (atl, 'dxt5')},
                        terrain=['outer_solar_system', 'transneptunian_space'], refs=['uluru'])
    c5.button(NAME, 'outer_solar_system', target=(4.0, 0.0, CZ + 4.0), dist=165.0, pitch=35.0)
    c5.write_notes(NAME,
                   'size (92 units long - a 15 km nucleus would be a speck) and the comet cues: three bright sunward jets, a bluish coma glow and a faint anti-sunward tail, plus a faint glow disc on the plane under it; the nucleus is lifted from Halley\'s real 4 percent albedo to a dark grey-brown so the game sun can model it against black space',
                   'out at Neptune\'s distance Halley is frozen and inactive - jets, coma and tail are licence; the tail points west-north-west (away from the game\'s fixed sun), not away from the Sol map\'s central Sun; coma and tail are crossed cards, so their edges show from some angles',
                   'how the faint blended coma and glow read over the black starfield (they may vanish or look like a grey square), and whether the double-sided cards sort cleanly against the nucleus and units')
    return d


if __name__ == '__main__':
    build()
