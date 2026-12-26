# -*- coding: utf-8 -*-
"""Geysers of Triton (Triton, terrain TRITON) - dark plumes that rise straight up and bend into tails blowing west.

Rework 2 (2026-11-13, after the kit owner's review "a blurred pink patch, plumes lie flat like brown pipes"; the first
version is backed up in M5's scratch folder backup_triton_v1). Rework 3 (evening, after the in-game pictures showed
thick dark bent pipes and a hard disc edge): plumes thin, tapered (3.5 -> 9 units) and at most 62 percent opaque; the
relief has an irregular outline, slopes to -34 and its rim is painted with tk.flat_look; the frost decal is a full soft
disc whose alpha is 0 beyond radius 84 (backup of rework 2: scratch backup_r2). The plumes are the subject:
* 'plumes' (blend, double-sided): three thin translucent dark columns rising straight up to a ceiling at 100 units, each a
  camera-facing card (the x-z plane: the game camera looks north and down, so it sees the full height; from straight
  above the columns are edge-on, accepted), a tight bend at the top and a short, thin tail blowing WEST 50-64 units at
  that height (camera-facing card + a flat sheet so the tail also shows from above) - air between tail and ground,
  columns dense and dark, tails thinner and paler, so the vertical reads first. Written north to south.
* 'ice' (opaque): bright nitrogen frost on a polar heightfield of crisp "cantaloupe" dimples (cells about 16 units,
  ridges 2.5 units high), floors kept above z 2.5 (flat plots rise up to 2 above their centre), sinking below the
  ground by radius 84. Baked 512 DXT1: white ridges, faintly pink-grey dimple floors painted as lit bowls (lit on
  their west wall, shaded on their east wall, as the game sun lights them), dark fans pointing NORTH-EAST (59 degrees
  from north; the low-level wind blows roughly opposite to the wind at plume height - Voyager 2, Hansen et al. 1990),
  a dark vent spot at each column's foot and a faint shadow streak on the ice under each tail; towards the rim the
  colours turn into the real Triton terrain's grey-blue (168, 170, 180).
* 'frost' (blend, z 2.5): a ring that carries that grey-blue out to radius 89 and fades into the terrain.
'frost' and 'plumes' share one 512 DXT5 atlas; 2 textures in all.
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

NAME = 'hz_nw_triton_geysers'
CEIL = 100.0
BEND = 9.0
PLUMES = [(52.0, 34.0, 62.0), (30.0, -8.0, 51.0), (62.0, -46.0, 41.0)]     # vent x, y, tail length (WEST) - ground marks
PLUME_CARDS = [(52.0, 34.0, 1.0), (30.0, -8.0, 0.82), (62.0, -46.0, 0.66)]  # vent x, y, scale: three heights
FAN_DIR = np.array([np.sin(np.radians(59.0)), np.cos(np.radians(59.0))])   # ground streaks: NE, 59 deg from north
SUN_XY = c5.SUN[:2] / np.linalg.norm(c5.SUN[:2])
CELL_PTS = mk.scatter(170, rect=(-100, 100, -100, 100), min_dist=14.0, seed=5)
TERRAIN_RGB = ['#9a9ea9', '#b4b8c3', '#cfd2db']                              # triton.dds dark / mean / light


# ------------------------------------------------------------------------------------------------ ground
def cell_fields(X, Y):
    """f1, f2 and the unit vector from the nearest cell centre (for bowl shading)."""
    P = np.stack([np.ravel(X), np.ravel(Y)], 1)
    d = np.sqrt(((P[:, None, :] - CELL_PTS[None, :, :]) ** 2).sum(-1))
    o = np.argsort(d, 1)
    f1 = d[np.arange(len(P)), o[:, 0]]
    f2 = d[np.arange(len(P)), o[:, 1]]
    v = P - CELL_PTS[o[:, 0]]
    v = v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-6)
    sh = np.shape(X)
    return f1.reshape(sh), f2.reshape(sh), v[:, 0].reshape(sh), v[:, 1].reshape(sh)


def rim_t(X, Y):
    """0 in the middle -> 1 at the rim: where the frost turns into the terrain's colour (irregular edge)."""
    n = c5.fbm2(X / 26.0, Y / 26.0, 1.0, 3, 15)
    return tk.smoothstep(38.0, 64.0, np.hypot(X, Y) + 22.0 * (n - 0.5))


def fans(X, Y):
    s = np.zeros(np.shape(X))
    src = [(px, py, 40.0) for (px, py, L) in PLUMES] + [(-62.0, -44.0, 58.0), (-34.0, 6.0, 52.0), (-70.0, 30.0, 40.0),
                                                         (-6.0, -66.0, 48.0), (-22.0, -34.0, 44.0), (8.0, 40.0, 36.0)]
    for (fx, fy, L) in src:
        dx, dy = X - fx, Y - fy
        a_ = dx * FAN_DIR[0] + dy * FAN_DIR[1]
        p_ = -dx * FAN_DIR[1] + dy * FAN_DIR[0]
        half = 1.6 + 0.16 * np.clip(a_, 0, None)
        s = np.maximum(s, tk.smoothstep(-1.0, 2.0, a_) * tk.smoothstep(L, 0.1 * L, a_) ** 1.3 * np.exp(-(p_ / half) ** 2))
    n = c5.fbm2((X * FAN_DIR[0] + Y * FAN_DIR[1]) / 20.0, (-X * FAN_DIR[1] + Y * FAN_DIR[0]) / 3.0, 1.0, 3, 21)
    return np.clip(s * (0.65 + 0.6 * n), 0, 1)


def tail_shadow(X, Y):
    """faint streak on the ice straight under each tail (sells the height), plus the vent spot."""
    s = np.zeros(np.shape(X))
    vent = np.zeros(np.shape(X))
    for (x0, y0, L) in PLUMES:
        xs = x0 - BEND
        t = np.clip((xs - X) / L, 0, 1)
        yc = y0 + 5.0 * t * t
        inside = tk.smoothstep(-0.02, 0.05, (xs - X) / L) * tk.smoothstep(1.0, 0.6, (xs - X) / L)
        s = np.maximum(s, inside * np.exp(-((Y - yc) / (3.0 + 5.0 * t)) ** 2))
        vent = np.maximum(vent, np.exp(-(np.hypot(X - x0, Y - y0) / 4.5) ** 2))
    return s, vent


def ground_colour(X, Y):
    f1, f2, vx, vy = cell_fields(X, Y)
    n = c5.fbm2(X / 7.0, Y / 7.0, 1.0, 4, 13)
    ridge = 1 - tk.smoothstep(0.0, 4.0, f2 - f1)
    bowl = np.clip(f1 / 9.0, 0, 1)
    lit = -(vx * SUN_XY[0] + vy * SUN_XY[1])                    # west inner wall faces the ESE sun
    floor = c5.ramp2(n, [(0.0, '#c9b9b9'), (0.5, '#d8cacb'), (1.0, '#e4dadb')])
    col = floor * (1 + 0.16 * lit * bowl * (1 - ridge))[..., None]
    col = c5.mix2(col, c5.ramp2(n, [(0.0, '#f2f2f5'), (1.0, '#ffffff')]), ridge)
    # bright frost patches
    fr = tk.smoothstep(0.58, 0.72, c5.fbm2(X / 24.0, Y / 24.0, 1.0, 3, 9))
    col = c5.mix2(col, np.broadcast_to(tk.C('#f4f6fb'), col.shape), 0.6 * fr)
    # NE fans, vent spots, shadows of the tails
    col = c5.mix2(col, np.broadcast_to(tk.C('#4a403e'), col.shape), 0.8 * fans(X, Y))
    sh, vent = tail_shadow(X, Y)
    col = col * (1 - 0.3 * sh)[..., None]
    col = c5.mix2(col, np.broadcast_to(tk.C('#2c2422'), col.shape), 0.9 * vent)
    # into the real terrain's grey-blue at the rim
    terr = c5.ramp2(c5.fbm2(X / 12.0, Y / 12.0, 1.0, 3, 17), [(0.0, TERRAIN_RGB[0]), (0.5, TERRAIN_RGB[1]), (1.0, TERRAIN_RGB[2])])
    return c5.mix2(col, terr, rim_t(X, Y)), ridge, bowl


def ice_mesh():
    def h(X, Y, R, TH):
        f1, f2, _, _ = cell_fields(X, Y)
        ridge = 1 - tk.smoothstep(0.0, 4.0, f2 - f1)
        dimple = np.clip(1 - (f1 / 9.0) ** 2, 0, 1)
        relief = 2.5 * ridge - 0.8 * dimple
        # irregular outline; outside it the relief slopes down to -34 (rough-ground rule)
        Rn = R + 16.0 * (c5.fbm2(X / 24.0, Y / 24.0, 1.0, 3, 16) - 0.5)
        t = tk.smoothstep(74.0, 54.0, Rn)
        return (3.8 + relief * tk.smoothstep(66.0, 44.0, Rn)) * t - 34.0 * (1 - t)
    radii = list(np.arange(3.0, 78.0, 3.0)) + [80.0, 82.0, 84.0]
    return c5.polar_field(radii, 72, h)


def ice_shader_factory(m):
    probe = tk.HeightProbe(m, res=256)

    def shader(S):
        P, N = S['P'], S['N']
        col, ridge, bowl = ground_colour(P[:, 0], P[:, 1])
        ao = probe.ao(P, N, radius=10.0, dirs=8, steps=5)
        col = col * (0.82 + 0.18 * ao)[:, None]
        # towards the rim the slope diving under the ground is painted to RENDER like the flat ground (no lit lip)
        return tk.mix(col, tk.flat_look(col, N), rim_t(P[:, 0], P[:, 1]))
    return shader


def frost_rgba(w, h):
    yy, xx = (np.mgrid[0:h, 0:w] + 0.5)
    X = (xx / w - 0.5) * 2 * 89.0
    Y = (0.5 - yy / h) * 2 * 89.0
    col, _, _ = ground_colour(X, Y)
    R = np.hypot(X, Y)
    n2 = c5.fbm2(X / 22.0, Y / 22.0, 1.0, 3, 14)
    a = tk.smoothstep(82.0, 58.0, R + 12 * (n2 - 0.5)) * 0.92
    a *= tk.smoothstep(86.0, 80.0, R)                       # hard guarantee: nothing at the sheet's edge
    return c5.rgba(col, a)


# ------------------------------------------------------------------------------------------------ plumes
# ---- plumes as SMOKE: one camera-facing card per plume carrying a painted silhouette (rework 4, after in-game frames
# showed every ribbon version as a bent pipe): faint at the vent, widening as it rises, a soft rounded turn, and a tail
# that fans out several times wider than the column, ragged and fading to nothing.
SM_C, SM_R, SM_L = 92.0, 16.0, 62.0                 # generic plume: ceiling, radius of the turn, tail length
SM_X0, SM_X1, SM_Z1 = -(SM_R + SM_L + 20.0), 16.0, SM_C + 22.0     # card extent in plume-local x (west < 0) and z


def _smoke_path():
    pts, hw, dens = [], [], []
    for z in np.linspace(0.0, SM_C - SM_R, 40):
        f = z / SM_C
        pts.append((0.0, z)); hw.append(2.2 + 7.5 * f); dens.append(0.18 + 0.67 * tk.smoothstep(0.0, 0.75, f))
    for a in np.linspace(0, np.pi / 2, 16)[1:]:
        pts.append((-SM_R + SM_R * np.cos(a), SM_C - SM_R + SM_R * np.sin(a))); hw.append(9.7 + 3.0 * a / (np.pi / 2)); dens.append(0.85)
    for t in np.linspace(0, 1, 50)[1:]:
        pts.append((-SM_R - SM_L * t, SM_C - 7.0 * t ** 1.4)); hw.append(12.7 + 32.0 * t ** 0.8); dens.append(0.9 * (1 - t) ** 1.0)
    return np.array(pts), np.array(hw), np.array(dens)


def plume_rgba(w, h):
    yy, xx = (np.mgrid[0:h, 0:w] + 0.5)
    X = SM_X0 + xx / w * (SM_X1 - SM_X0)
    Z = SM_Z1 * (1 - yy / h)
    P, HW, DEN = _smoke_path()
    Q = np.stack([X.ravel(), Z.ravel()], 1).astype(np.float32)
    best = np.full(len(Q), 1e9, np.float32)
    bi = np.zeros(len(Q), np.int64)
    for i in range(len(P)):
        d = np.hypot(Q[:, 0] - P[i, 0], Q[:, 1] - P[i, 1])
        m = d < best
        best[m] = d[m]
        bi[m] = i
    best = best.reshape(X.shape)
    hw = HW[bi].reshape(X.shape)
    den = DEN[bi].reshape(X.shape)
    n = c5.fbm2(X / 9.0, Z / 9.0, 1.0, 4, 31)
    n2 = c5.fbm2(X / 4.0, Z / 4.0, 1.0, 3, 32)
    d = best + (hw / 9.0) * 7.0 * (n - 0.5)                      # ragged soft edge
    a = tk.smoothstep(hw, 0.3 * hw, d) * den * (0.75 + 0.45 * n2)
    a *= tk.smoothstep(0.0, 3.0, Z)                               # nothing at the very foot
    a *= tk.smoothstep(SM_X0, SM_X0 + 6, X) * tk.smoothstep(SM_X1, SM_X1 - 4, X) * tk.smoothstep(SM_Z1, SM_Z1 - 5, Z)
    col = c5.ramp2(n2 * 0.4 + 0.6 * tk.smoothstep(-SM_R, SM_X0, X), [(0.0, '#5a524b'), (0.4, '#6b625a'), (1.0, '#a8a29a')])
    return c5.rgba(col, np.clip(a, 0, 0.85))


def plume_card(x0, y0, sc):
    """The camera-facing smoke card (x-z plane) for a plume at vent (x0, y0), scaled by sc (height and tail)."""
    nx, nz = 10, 8
    xs = np.linspace(SM_X0, SM_X1, nx + 1)
    zs = np.linspace(0.0, SM_Z1, nz + 1)
    v, uv, f = [], [], []
    for j, z in enumerate(zs):
        for i, x in enumerate(xs):
            v.append((x0 + x * sc, y0, 2.5 + z * sc)); uv.append(((x - SM_X0) / (SM_X1 - SM_X0), 1 - z / SM_Z1))
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i
            f += [(a, a + 1, a + nx + 2), (a, a + nx + 2, a + nx + 1)]
    m = mk.Mesh(np.array(v), np.array(f), uv=np.array(uv))
    nrm = np.array([0.0, -0.5, 0.85]) / np.linalg.norm([0.0, -0.5, 0.85])
    m.n = np.tile(nrm, (len(m.v), 1))                     # lit evenly by the sun from both sides (r6-3d)
    return m


def build():
    m = ice_mesh()
    img = tk.bake(m, 512, ice_shader_factory(m))
    # review 2026-11-13 (r6-3d): frost decal at z 2.5 (was 0.5) - flat plots rise up to 2 above their centre
    frost = c5.polar_field([14, 28, 42, 54, 64, 72, 78, 84, 89], 48, lambda X, Y, R, TH: np.full(np.shape(X), 2.5))
    c5.atlas(frost, 0.0, 0.5, 0.0, 1.0)
    ps = []
    for (x0, y0, sc) in sorted(PLUME_CARDS, key=lambda p: -p[1]):     # north first (far to near)
        ps.append(c5.atlas(plume_card(x0, y0, sc), 0.5, 1.0, 0.0, 1.0))
    plumes = mk.merge(ps)
    atl = np.concatenate([frost_rgba(256, 512), plume_rgba(256, 512)], 1)
    parts = [nifkit.Part('ice', m, NAME + '.dds'),
             nifkit.Part('frost', frost, NAME + '_fx.dds', kind='blend'),
             nifkit.Part('plumes', plumes, NAME + '_fx.dds', kind='blend', double_sided=True)]
    print(mk.budget([m, frost, plumes]))
    d = landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1'), NAME + '_fx.dds': (atl, 'dxt5')},
                        terrain='triton', refs=['uluru'])
    c5.button(NAME, 'triton', target=(10.0, 0.0, 45.0), dist=270.0, pitch=28.0)
    c5.write_notes(NAME,
                   'the plumes: thin, tapered, translucent dark streaks (3.5 units at the vent, 9 at the top, at most 62 percent opaque) 100 units tall (more than a mountain; the real ones rise 8 km) with a tight bend into short pale tails blowing west at one ceiling, a faint shadow streak under each tail and a dark vent spot at each foot; crisp bright cantaloupe dimples and dark north-east fans (the low-level wind, opposite to the wind aloft, as Voyager 2 saw)',
                   'the columns are single camera-facing cards (static): they read at full height from the game camera but are edge-on from straight above; tails were shortened (50-64 units) so the vertical dominates; the pink of the real nitrogen ice is reduced to a faint tint so the patch blends into the mod\'s grey-blue Triton terrain',
                   'whether the engine sorts the three blended plume cards against units on the plot as the previewer does, and how the white dimpled patch sits on the real triton.dds tiles')
    return d


if __name__ == '__main__':
    build()
