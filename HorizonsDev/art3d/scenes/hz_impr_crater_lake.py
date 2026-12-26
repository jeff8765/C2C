# -*- coding: utf-8 -*-
"""Crater Lake (batch WT, IMPROVEMENT_HZ_CRATER_LAKE) - tile improvement on FLAT green Mars / green Moon.

Row brief (art_WT.tsv): a small round lake filling most of the plot inside a low crater rim of reddish rock, reeds and
grass along the shore, a tiny jetty and a pump house on one side; water must sit below the rim, the rim must blend
softly into the green terrain (no square plate).

What stands on the plot: a lake about 105 units across (z 2.6 - above the +-2 units a flat plot's ground varies, so
the terrain never pokes through it) inside a low, slightly irregular crater rim (crest 7-10 units high, about 120
across). The rim is one annular heightfield: red rock and grass patches on the crest, wet mud at the waterline, and an
outer slope that turns into the terrain's own olive (painted with texkit.flat_look, so the game's sun does not set it
apart) and runs on down to z = -20 at r 88 - no plate, no wall, no edge. Reed beds in three arcs and grass tufts on the
rim (camera-facing cutout cards), a plank jetty on posts on the south shore, a small pump house outside the rim in the
south-east with its pipe over the crest into the water. The lake is opaque, its colour from deep blue in the middle to
green-blue shallows. Budget: about 1,900 triangles, one 256 x 256 DXT5 texture.

    python scenes\\hz_impr_crater_lake.py [quick|full|stage]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r8_gfx_improvements_common as G  # noqa: E402
from _r8_gfx_improvements_common import C  # noqa: E402
import meshkit as mk  # noqa: E402
import texkit as tk  # noqa: E402

NAME = 'hz_impr_crater_lake'
BATCH = 'WT'
RMAX = 88.0
ZW = 2.6                        # the water surface

A = G.Atlas(256)
A.add('rim', 0, 0, 128, 128, pad=3)
A.add('water', 128, 0, 64, 64, pad=3)
A.add('reeds', 192, 0, 64, 64, pad=1)
A.add('grass', 128, 64, 64, 64, pad=1)
A.grid(['planks', 'post', 'pump_wall', 'pump_end', 'pump_roof', 'pipe', 'stone', 'fascia', 'stone_dark'], 0, 128, 8, 32)
A.paint('reeds', G.p_reeds(seed=3, stems=16))
A.paint('grass', G.p_tuft(['#6f8a33', '#5e7a2b', '#86993d', '#4f6b26'], seed=4, blades=12))
A.paint('planks', G.p_wall_long('#8a6a45', n=2, seed=5, windows=(), plinth=1.0))
A.paint('post', G.p_flat('#5b4632', 0.08, 6))
A.paint('pump_wall', G.p_corrugated('#7c8a86', 7, ribs=18, door=(0.38, 0.62, 0.30)))
A.paint('pump_end', G.p_corrugated('#7c8a86', 8, ribs=14))
A.paint('pump_roof', G.p_corrugated('#4c5357', 9, ribs=12, along='U'))
A.paint('pipe', G.p_flat('#9aa2a4', 0.05, 10))
A.paint('stone', G.p_stone())
A.paint('fascia', G.p_flat('#d9d6cc', 0.03, 11))
A.paint('stone_dark', G.p_flat('#3b3833', 0.05, 12))


# ---------------------------------------------------------------- the crater (analytic, irregular in azimuth)
def wobble(th):
    P = np.stack([np.cos(th) * 1.3, np.sin(th) * 1.3, np.zeros_like(th)], -1).reshape(-1, 3)
    return 1.0 + 0.07 * (2 * tk.fbm(P, 1.0, 3, 21).reshape(np.shape(th)) - 1)


CREST = lambda th: 7.5 + 2.5 * (tk.fbm(np.stack([np.cos(th) * 2.0, np.sin(th) * 2.0, np.full(np.shape(th), 3.0)], -1).reshape(-1, 3), 1.0, 2, 22).reshape(np.shape(th)) - 0.5) * 2


def height(X, Y):
    r, th = np.hypot(X, Y), np.arctan2(Y, X)
    rr = r / wobble(th)
    zc = CREST(th)
    pts_r = [0, 44, 49, 54, 58.5, 61, 66, 72, 78, 88]
    out = np.empty_like(rr)
    for i in np.ndindex(rr.shape):
        zs = [-3.0, -3.0, -1.0, ZW + 0.6, zc[i] - 0.8, zc[i], zc[i] * 0.55, 0.0, -7.0, -20.0]
        out[i] = np.interp(rr[i], pts_r, zs)
    return out


def annulus(radii, nseg):
    a = np.linspace(0, 2 * np.pi, nseg, endpoint=False)
    R, Th = np.meshgrid(radii, a, indexing='ij')
    X, Y = R * np.cos(Th), R * np.sin(Th)
    Z = height(X, Y)
    v = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    f = []
    for k in range(len(radii) - 1):
        for j in range(nseg):
            jn = (j + 1) % nseg
            a0, a1, b0, b1 = k * nseg + j, k * nseg + jn, (k + 1) * nseg + j, (k + 1) * nseg + jn
            f += [(a0, b0, b1), (a0, b1, a1)]
    m = mk.Mesh(v, np.array(f, np.int64))
    if np.mean(m.face_normals()[:, 2]) < 0:
        m.f = m.f[:, ::-1].copy()
    return m.smooth_normals()


rim = annulus([46, 50, 53, 55.5, 58, 60.5, 63, 66.5, 70, 74, 79, 84, 88], 52)
u0, v0, u1, v1 = A.uv('rim')
rim.uv = np.stack([u0 + (u1 - u0) * (rim.v[:, 0] + RMAX) / (2 * RMAX), v0 + (v1 - v0) * (RMAX - rim.v[:, 1]) / (2 * RMAX)], 1)
B = G.Builder()
B.add_mesh('buildings', rim, local=False)

# the rim's colours, painted in world space on the swatch (normals from the analytic heights)
x0, y0, w0, h0, pd = A.rects['rim']
iw = w0 - 2 * pd
xs = -RMAX + (np.arange(iw) + 0.5) / iw * 2 * RMAX
XX, YY = np.meshgrid(xs, -xs)
ZZ = height(XX, YY)
gy, gx = np.gradient(ZZ, -xs, xs)
Nn = np.stack([-gx, -gy, np.ones_like(ZZ)], -1)
Nn /= np.linalg.norm(Nn, axis=-1, keepdims=True)
PP = np.stack([XX.ravel(), YY.ravel(), ZZ.ravel()], 1)
rock = G.mix_rgb(C('#8c4d34'), C('#6f4330'), tk.fbm(PP, 1 / 5.0, 3, 31).reshape(ZZ.shape)) * (0.85 + 0.3 * tk.fbm(PP, 1 / 1.4, 2, 32).reshape(ZZ.shape))[..., None]
grassc = G.mix_rgb(C('#6b7f2e'), C('#556c26'), tk.fbm(PP, 1 / 3.0, 2, 33).reshape(ZZ.shape))
gmask = tk.smoothstep(0.50, 0.60, tk.fbm(PP, 1 / 9.0, 3, 34).reshape(ZZ.shape)) * tk.smoothstep(0.75, 0.9, Nn[..., 2])
col = G.mix_rgb(rock, grassc, gmask)
mud = tk.smoothstep(ZW + 1.4, ZW + 0.2, ZZ)
col = G.mix_rgb(col, C('#4e4232'), mud * 0.9)
# the outer foot turns into the terrain's own colour, with the game's light divided out (it melts into the ground)
terr = tk.flat_look(tk.terrain_rgb('green_mars'), Nn.reshape(-1, 3)).reshape(ZZ.shape + (3,))
rr = np.hypot(XX, YY) / wobble(np.arctan2(YY, XX))
foot = tk.smoothstep(64.0, 73.0, rr + 3.0 * (tk.fbm(PP, 1 / 6.0, 2, 35).reshape(ZZ.shape) - 0.5))
col = G.mix_rgb(col, terr, foot)
A.put('rim', col)

# ---------------------------------------------------------------- the water
wd = mk.polar_heightfield([18, 34, 46, 58], 52, lambda X, Y: np.full(np.shape(X), ZW), skirt=0)
u0, v0, u1, v1 = A.uv('water')
wd.uv = np.stack([u0 + (u1 - u0) * (wd.v[:, 0] + 58) / 116, v0 + (v1 - v0) * (58 - wd.v[:, 1]) / 116], 1)
wd.n = np.tile([0.0, 0.0, 1.0], (len(wd.v), 1))
B.add_mesh('water', wd, local=False)


def p_water(U, V, iw, ih):
    """Depth: deep blue in the middle to green-blue shallows; a faint sheen of reflected sky toward the far (north)
    shore, where the game camera sees the water at a grazing angle; soft large wind patches, no small marks."""
    r = np.hypot(U - 0.5, V - 0.5) / 0.5 * 58
    col = tk.ramp(np.clip(r / 52, 0, 1).ravel(), [(0, '#1f4b70'), (0.55, '#26587a'), (0.85, '#2f6a7d'), (1.0, '#467f74')]).reshape(U.shape + (3,))
    col = G.mix_rgb(col, C('#7f9fb2'), np.clip(0.30 - V * 0.5, 0, 0.3))
    return col * (0.94 + 0.12 * G.noise_img(U, V, iw, ih, 0.05, 41))[..., None]


A.paint('water', p_water)

# ---------------------------------------------------------------- reeds and grass (camera-facing cutout cards)
rng = np.random.default_rng(7)
for (a0, a1, n) in ((100, 165, 13), (195, 245, 11), (290, 335, 10)):
    for i in range(n):
        th = math.radians(a0 + (a1 - a0) * (i + rng.uniform(-0.3, 0.3)) / max(n - 1, 1))
        rr0 = rng.uniform(51.0, 55.0) * wobble(np.array(th))
        x, y = rr0 * math.cos(th), rr0 * math.sin(th)
        h = rng.uniform(6.0, 8.5)
        a = rng.uniform(-60, -30)
        G.cards(B, A, 'cards', x, y, rng.uniform(4.0, 5.5), ZW + h, 'reeds', angles=(a, a + 70), z0=-2.0)
for i in range(26):
    th = rng.uniform(0, 2 * np.pi)
    rr0 = rng.uniform(58, 64) * wobble(np.array(th))
    x, y = rr0 * math.cos(th), rr0 * math.sin(th)
    z0 = float(height(np.array([[x]]), np.array([[y]]))[0, 0])
    a = rng.uniform(-60, -30)
    G.cards(B, A, 'cards', x, y, 3.6, z0 + 4.0, 'grass', angles=(a, a + 70), z0=z0 - 3.0)

# ---------------------------------------------------------------- jetty, pump house, pipe
th = math.radians(-96)
d = np.array([math.cos(th), math.sin(th)])
for i, rr0 in enumerate(np.linspace(42.0, 57.0, 5)):     # post() takes WORLD coordinates (it sets its own frame)
    for s_ in (-1.3, 1.3):
        G.post(B, A, 'buildings', rr0 * math.cos(th) - s_ * math.sin(th), rr0 * math.sin(th) + s_ * math.cos(th),
               ZW + 1.1, 0.32, 'post', seg=4, cap='post', rot=math.degrees(th) + 45)
B.set_frame(0, 0, math.degrees(th))
G.box(B, A, 'buildings', 50.0, 0.0, 16.0, 3.4, ZW + 1.1, ZW + 1.5, 'planks', 'planks', faces='nsewt')
B.set_frame()
pa = math.radians(-38)
px, py = 77 * math.cos(pa), 77 * math.sin(pa)
G.house(B, A, px, py, math.degrees(pa) + 90, 9.0, 7.0, 4.6, 7.4, ('pump_wall', 'pump_end'), 'pump_roof', porch=None,
        chimney=None, stone='stone')
pts = [(70.5, 1.2 + 2.2), (60.5, None), (55.0, None), (47.0, ZW - 0.4)]
pp = []
for rr0, z in pts:
    x, y = rr0 * math.cos(pa), rr0 * math.sin(pa)
    zz = z if z is not None else float(height(np.array([[x]]), np.array([[y]]))[0, 0]) + 0.9
    pp.append(np.array([x, y, zz]))
for p0, p1 in zip(pp[:-1], pp[1:]):
    dvec = p1 - p0
    L = np.linalg.norm(dvec)
    t = dvec / L
    nrm = np.cross(t, [0, 0, 1.0])
    nrm /= np.linalg.norm(nrm)
    up = np.cross(nrm, t)
    r_ = 0.5
    ring0 = [p0 + r_ * (np.cos(k * np.pi / 2) * nrm + np.sin(k * np.pi / 2) * up) for k in range(4)]
    ring1 = [p1 + r_ * (np.cos(k * np.pi / 2) * nrm + np.sin(k * np.pi / 2) * up) for k in range(4)]
    for k in range(4):
        kn = (k + 1) % 4
        quad = np.array([ring0[k], ring0[kn], ring1[kn], ring1[k]])
        B.poly('buildings', quad, G.quad_uv(A.uv('pipe')), out=quad.mean(0) - (p0 + p1) / 2, local=False)
PIPE_R = [47.0, 55.0, 60.5, 70.5]                       # the pipe's radii, increasing (pp is in the opposite order)
for rr0 in (66.0, 51.0):                                 # two supports under the pipe
    x, y = rr0 * math.cos(pa), rr0 * math.sin(pa)
    zt = np.interp(rr0, PIPE_R, [pp[3][2], pp[2][2], pp[1][2], pp[0][2]]) - 0.4
    G.post(B, A, 'buildings', x, y, zt, 0.25, 'post', seg=4)

PARTS = [('buildings', 'opaque', {}), ('water', 'opaque', {'emissive': (0.06, 0.08, 0.10)}), ('cards', 'cutout', {})]
NOTES = ('Crater Lake: opaque lake at z 2.6 in a low irregular red-rock rim (crest 5-10) whose outer slope turns into '
         'the terrain colour (flat_look) and sinks to -20 at r 88; reed arcs and grass tufts (cutout cards), plank '
         'jetty on posts, pump house outside the rim with a pipe over the crest. Solids run down to z = -20.')

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'quick'
    if mode == 'stage':
        G.stage(NAME, BATCH)
    elif mode == 'full':
        G.finish(NAME, B, A, PARTS, notes=NOTES)
        G.review(NAME, 'green_mars')
    else:
        G.quick(NAME, B, A, PARTS, dist=300)
