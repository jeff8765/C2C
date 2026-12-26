# -*- coding: utf-8 -*-
"""Conamara Chaos: a field of broken ice rafts on Europa, shifted and turned in a frozen reddish slush.

Brief (staging/AS/art_AS.tsv): LOW RELIEF; eight to twelve flat-topped polygonal ice plates of very different sizes
(the largest about a third of the plot), slightly tilted and turned, 5-15 percent of the game mountain above a
lower, lumpy, hummocky reddish-brown matrix that fills the gaps (darker in the deepest gaps); one small twin-peaked
block higher than the rest; the plate tops keep fine parallel grooves, and two brown double ridges that once ran
straight across the area are now broken and offset from plate to plate; around it smooth cream-white ice crossed by
the same long brown double ridges.

How: the plates are the cells of a hand-seeded Voronoi diagram, inset by a gap, some dropped (open matrix); each
plate is then moved a few units and turned 4-18 degrees about its centre, extruded from below the ground to 6-12
units and tilted a little. The double ridges and the grooves are painted in each plate's ORIGINAL frame (the plate
id rides in a vertex colour used only for baking), so they line up across the field outside the chaos and come out
broken and offset on the moved plates - the very evidence that made Conamara famous. The matrix and the ice around
are one heightfield (44 x 44 over 176 units) whose edge sinks to -4 under the blue Europa terrain.
One opaque part, 512 DXT1 via box_unwrap.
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

NAME = 'hz_nw_conamara_chaos'
TERRAIN = 'europa'
SIZE = 176.0
GAP = 7.0
SEEDS = [(-6, 4), (-36, 28), (-12, 44), (22, 38), (44, 8), (32, -26), (6, -40), (-28, -32), (-48, -4),
         (-52, 30), (40, -50), (48, 38), (-14, -58), (14, -62), (62, -16), (-62, -30), (-30, 58), (60, 56),
         (-66, 56), (66, -58), (-62, -62), (6, 70)]
NPLATE = 14                        # only the first NPLATE seeds become plates; the rest just bound their cells
DROP = {9}                         # cells left as open matrix
RIDGES = [(np.radians(28.0), (0.0, 8.0)), (np.radians(112.0), (14.0, -6.0))]      # direction, a point on the line
rng = np.random.default_rng(5)


def clip(poly, n, c):
    """Sutherland-Hodgman: keep the part of the polygon with (p . n) <= c."""
    out = []
    k = len(poly)
    for i in range(k):
        a, b = poly[i], poly[(i + 1) % k]
        da, db = a @ n - c, b @ n - c
        if da <= 0:
            out.append(a)
        if da * db < 0:
            out.append(a + (b - a) * (da / (da - db)))
    return out


def plates():
    S = np.array(SEEDS, np.float64)
    oct_ = [np.array([np.cos(t), np.sin(t)]) * 82.0 for t in np.radians(np.arange(0, 360, 30) + 15)]
    out = []
    for i, s in enumerate(S[:NPLATE]):
        if i in DROP:
            continue
        poly = [p.copy() for p in oct_]
        for j, o in enumerate(S):
            if i == j:
                continue
            nrm = (o - s) / np.linalg.norm(o - s)
            m = (o + s) / 2
            poly = clip(poly, nrm, m @ nrm - GAP / 2)
            if len(poly) < 3:
                break
        # inset from the outer boundary as well, and keep only plates mostly inside the plot
        poly = np.array(poly)
        c = poly.mean(0)
        if len(poly) < 3 or np.hypot(*c) > 72:
            continue
        # slightly irregular edges: nudge the vertices
        poly = poly + rng.uniform(-1.5, 1.5, poly.shape)
        ang = rng.uniform(4, 18) * rng.choice([-1, 1])
        d = rng.uniform(2.5, 7.0, 2) * rng.choice([-1, 1], 2)
        h = rng.uniform(6.0, 12.0)
        tilt = rng.uniform(-0.07, 0.07, 2)
        out.append(dict(poly=poly, c=c, ang=ang, d=d, h=h, tilt=tilt))
    return out


PLATES = plates()


def moved(pl, pts):
    a = np.radians(pl['ang'])
    R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    return (pts - pl['c']) @ R.T + pl['c'] + pl['d']


def original(pl, pts):
    a = np.radians(pl['ang'])
    R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    return (pts - pl['c'] - pl['d']) @ R + pl['c']


def plate_mesh(i, pl):
    poly = moved(pl, pl['poly'])
    m = mk.extrude(poly, -3.0, pl['h'], caps=True)
    # drop the bottom cap (below the ground) and tilt the top
    keep = ~((m.v[m.f][:, :, 2] < -2.0).all(1))
    m.f = m.f[keep]
    c = poly.mean(0)
    up = m.v[:, 2] > 0
    m.v[up, 2] += pl['tilt'][0] * (m.v[up, 0] - c[0]) + pl['tilt'][1] * (m.v[up, 1] - c[1])
    m.uv = None
    m.crease_normals(40.0)
    return m.colors(((i + 1) / 32.0, 1.0, 0.0, 1.0))


def twin_peaks():
    """A small twin-peaked block of ice poking up higher than the plates."""
    out = []
    for (x, y, h, r) in [(17.0, 14.0, 22.0, 6.5), (24.0, 18.5, 18.0, 5.5)]:
        c = mk.cone(r, h + 3, seg=7, z0=-3.0)
        c.v[:, :2] += (c.v[:, 2:3] < 0) * rng.uniform(-0.8, 0.8, (len(c.v), 2))
        c.translate(x, y, 0)
        c.crease_normals(40.0)
        out.append(c.colors((0.99, 1.0, 0.0, 1.0)))
    return out


def chaos_radius(a):
    return 63.0 - 26.0 * (cm.fbm2(np.cos(a) * 3.5, np.sin(a) * 3.5, 1.0, 3, 23) - 0.5)


def matrix_heights(X, Y):
    """The hummocky matrix only, inside a ragged outline; outside it the ground sinks under the Europa terrain."""
    r = np.hypot(X, Y)
    a = np.arctan2(Y, X)
    hum = 1.2 + 2.6 * cm.fbm2(X, Y, 1 / 6.0, 3, 7)
    edge = chaos_radius(a)
    return hum - (hum + 4.0) * tk.smoothstep(edge - 3.0, edge + 4.0, r)


def ridge_strips():
    """The long double ridges continue outside the chaos across the Europa terrain: low strips with two crests,
    from the chaos edge to the plot edge (their sides dive under the terrain)."""
    out = []
    xs = np.array([-9.0, -5.0, -2.6, 0.0, 2.6, 5.0, 9.0])
    zs = np.array([-2.5, 0.25, 0.7, 0.45, 0.7, 0.25, -2.5])
    for ang, (px, py) in RIDGES:
        d = np.array([np.cos(ang), np.sin(ang)])
        nrm = np.array([-d[1], d[0]])
        for sgn in (-1, 1):
            # from inside the chaos edge to where the line leaves the plot
            t = np.arange(40.0, 140.0, 5.0)
            pts = np.array([px, py]) + sgn * t[:, None] * d
            inside = (np.abs(pts) < 86.0).all(1)
            t = t[inside]
            pts = pts[inside]
            if len(t) < 2:
                continue
            V = []
            for k, p in enumerate(pts):
                end = 1.0 - tk.smoothstep(len(t) - 2, len(t) - 1, k)          # dive at the plot edge
                for xo, zo in zip(xs, zs):
                    q = p + nrm * xo
                    V.append((q[0], q[1], zo * end - 2.0 * (1 - end)))
            V = np.array(V)
            n = len(xs)
            F = []
            for k in range(len(t) - 1):
                for j in range(n - 1):
                    a0, a1 = k * n + j, k * n + j + 1
                    b0, b1 = (k + 1) * n + j, (k + 1) * n + j + 1
                    F += [(a0, b0, b1), (a0, b1, a1)]
            m = mk.Mesh(V, F)
            if m.face_normals()[:, 2].mean() < 0:
                m.f = m.f[:, ::-1].copy()
            m.smooth_normals()
            out.append(m.colors((0.0, 0.0, 1.0, 1.0)))
    return out


def ridge_lines(x, y):
    """0..1: two brown double ridges, in whatever frame the coordinates are given."""
    m = np.zeros(len(x))
    for ang, (px, py) in RIDGES:
        nx, ny = -np.sin(ang), np.cos(ang)
        d = (x - px) * nx + (y - py) * ny
        dbl = np.exp(-((np.abs(d) - 2.6) / 1.2) ** 2)
        m = np.maximum(m, dbl)
    return m


def shader(S):
    P, N, C = S['P'], S['N'], S['C']
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    n1 = tk.fbm(P, 1 / 3.0, 3, 11)
    n2 = tk.fbm(P, 1 / 12.0, 3, 12)
    pid = np.round(C[:, 0] * 32).astype(int) - 1
    is_plate = C[:, 1] > 0.5
    # --- matrix: rough reddish brown, darker in the deepest gaps; cream ice plain around with its ridges
    mat = tk.mix(np.tile(tk.C('#6e4630'), (len(P), 1)), tk.C('#966042'), tk.smoothstep(0.8, 3.4, z))
    mat = mat * (0.82 + 0.3 * n1)[:, None]
    r = np.hypot(x, y)
    col = tk.mix(mat, cm.terrain_rgb(TERRAIN) * 0.9, tk.smoothstep(-1.0, -3.5, z))
    # the ridge strips outside: cream ice with two brown crests, edges into the terrain colour
    strip = C[:, 2] > 0.5
    rl = ridge_lines(x, y)
    # mostly the terrain's own colour (rendered flat under the game's light), only the two brown crests show
    sc = cm.flat_look(np.tile(cm.terrain_rgb(TERRAIN), (len(P), 1)) * (0.95 + 0.1 * n2)[:, None], N, 1.0)
    sc = tk.mix(sc, tk.C('#8a5a3c'), rl * tk.smoothstep(-0.5, 0.3, z))
    col = np.where(strip[:, None], sc, col)
    # --- plates: bluish-white tops with fine parallel grooves and the offset double ridges (in the plate's
    #     original frame), sides of bluish ice stained brown at the foot
    ox, oy = x.copy(), y.copy()
    for i, pl in enumerate(PLATES):
        sel = is_plate & (pid == i)
        if sel.any():
            o = original(pl, np.c_[x[sel], y[sel]])
            ox[sel], oy[sel] = o[:, 0], o[:, 1]
    groove = 0.5 + 0.5 * np.sin(((ox * np.cos(RIDGES[0][0] + 0.15) + oy * np.sin(RIDGES[0][0] + 0.15)) * 0
                                 + (-ox * np.sin(RIDGES[0][0] + 0.15) + oy * np.cos(RIDGES[0][0] + 0.15))) * 2 * np.pi / 3.2)
    top = tk.mix(np.tile(tk.C('#e2e6ec'), (len(P), 1)), tk.C('#c8d0dc'), (groove ** 4) * 0.6)
    top = tk.mix(top, tk.C('#a8744e'), ridge_lines(ox, oy) * 0.9)
    top = top * (0.95 + 0.08 * n1)[:, None]
    # brown staining creeping onto the plate tops from the matrix, patchy
    stain = tk.smoothstep(0.62, 0.78, tk.fbm(P, 1 / 5.0, 3, 71))
    top = tk.mix(top, tk.C('#b08a70'), stain * 0.55)
    side = tk.mix(np.tile(tk.C('#c4d2e2'), (len(P), 1)), tk.C('#8a6a54'), tk.smoothstep(4.0, 0.5, z) * 0.8)
    side = side * (0.88 + 0.2 * n1)[:, None]
    pcol = np.where((N[:, 2] > 0.8)[:, None], top, side)
    # twin peaks: plain ice, a bit greyer
    peak = C[:, 0] > 0.98
    pcol[peak] = tk.mix(np.tile(tk.C('#d4dae2'), (int(peak.sum()), 1)), tk.C('#9a8a7e'), tk.smoothstep(6.0, 0.0, z[peak]) * 0.7)
    col = np.where(is_plate[:, None], pcol, col)
    ao = PROBE.ao(P, N, radius=18, dirs=10, steps=8, strength=0.9)
    return np.clip(col * (0.6 + 0.4 * ao)[:, None], 0, 1)


def build():
    global PROBE
    X, Y = mk.field(44, 44, SIZE)
    base = mk.heightfield(matrix_heights(X, Y), SIZE, skirt=0, uv=False)
    base = cm.drop_sunk(base)
    base.crease_normals(60.0)
    base.colors((0.0, 0.0, 0.0, 1.0))
    pls = [plate_mesh(i, pl) for i, pl in enumerate(PLATES)]
    m = mk.merge([base] + pls + twin_peaks() + ridge_strips())
    m = mk.box_unwrap(m, texels=512, pad_px=3)
    PROBE = tk.HeightProbe(m, res=320)
    img = tk.bake(m, 512, shader, ss=2)
    m.c = None
    print('%d plates' % len(PLATES), mk.budget(m), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    parts = [nifkit.Part('chaos', m, NAME + '.dds', kind='opaque')]
    landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1')}, terrain=TERRAIN, refs=['everest', 'uluru'])
    cm.button(NAME, TERRAIN, pitch=62, frame=0.9, target_z=4.0, contrast=1.2)
    cm.notes(NAME,
             'the height of the rafts (6-12 units; the real ones stand 100-200 m above the matrix), their displacement and turn (2-7 units and 4-18 degrees) so the broken double ridges are visible, and the red-brown of the matrix',
             'twelve plates where the real field has hundreds of all sizes; the plates are prisms with flat cut sides instead of ragged cliffs; the cream ice plain around is painted on the model\'s own ground and fades into the light-blue Europa terrain',
             'whether the light-blue Europa terrain makes the cream-white plates and the brown matrix look foreign, and whether the offset ridges are still visible at the real zoom')


if __name__ == '__main__':
    build()
