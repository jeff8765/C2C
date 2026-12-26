# -*- coding: ascii -*-
"""Private helpers of round-10 modeller r10-art-e (plan section 7, group E: survey, digs and works - eight compact
models that stand BESIDE a tile's primary improvement at the homes CN / CE / NW).

Builds on round 8's improvement helpers (`_r8_gfx_improvements_common`, imported read-only: Atlas, Builder, house,
post, lumpy, fence, decal, sun_shadow ...). What is new here:

    OUT_R10            art3d/out/r10/<name>/   (the brief's output folder)
    HOME               the homes in world units (grid unit = 15; CN (0,4), CE (5,0), CW (-5,0), NW (-4,4))
    contact_decal()    a small soft blended ground sheet under a model: contact shadow + ao from the solids, plus
                       an optional painted ground function (trampled earth, a dig's pit) - alpha 0 well before its
                       ragged rim, never a plate
    finish()           landmark.finish(..., out_root=OUT_R10) + review()
    review()           one sheet per model: close-up alone; the model AT ITS HOME on three plots whose primaries are
                       the live Mine.nif, Town.nif and the farm (oblique + game zoom x2); rough ground (drop 0 / 6)
    pack.py            (separate script `_r10e_pack.py`) verify all eight + copy for staging

Every model: built in world units (fScale / LSystem Scale 1), origin = the model's own centre at ground level, front
toward -y (the game camera looks north), static NIF 20.0.0.4, one 256 texture, 150-900 triangles; every solid that
touches the ground runs on down to z = -20 (round 8's flat-plot rule; at a home 60-75 units from the plot centre
the ground under a 30-unit model varies by a few units only).
"""
import math
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART3D = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
if ART3D not in sys.path:
    sys.path.insert(0, ART3D)
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import _r8_gfx_improvements_common as G  # noqa: E402
import landmark  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402
import preview  # noqa: E402
import texkit as tk  # noqa: E402

HZ = os.path.dirname(ART3D)
OUT_R10 = os.path.join(ART3D, 'out', 'r10')
LIVE_R10 = os.path.join(OUT_R10, '_live')
PLOT = 180.0
U = 15.0
HOME = {'CN': (0.0, 4 * U), 'CE': (5 * U, 0.0), 'CW': (-5 * U, 0.0), 'NW': (-4 * U, 4 * U), 'NE': (4 * U, 4 * U)}

# live stand-ins for the review (read-only copies; geometry from R10\research\eng_gfx\models, textures from the
# round-8 / round-9 extractions); Mine.nif's wooden part has no extracted texture and is left out of the pictures
_RES = os.path.join(HZ, 'content', 'r10', 'research', 'eng_gfx', 'models')
_LIVE_SRC = {
    'mine': [(os.path.join(_RES, 'mine', 'mine.nif'), 'mine.nif'),
             (os.path.join(ART3D, 'out', 'hz_r9_live', 'coremine', 'mine.dds'), 'mine.dds')],
    'town': [(os.path.join(_RES, 'town', 'town.nif'), 'town.nif')] +
            [(os.path.join(ART3D, 'out', 'hz_r8_live', 'hamlet', f), f) for f in
             ('citybld_an.dds', 'citybld_an_shadow.dds', 'cottage_window.dds')],
    'farm': [(os.path.join(ART3D, 'out', 'hz_r8_live', 'farm', f), f) for f in
             ('an_eu_farm01.nif', 'barn.dds', 'barn_diff256.dds', 'crops.dds', 'crops_irr.dds', 'crops_w.nif')],
}
_LIVE_NIF = {'mine': 'mine.nif', 'town': 'town.nif', 'farm': 'an_eu_farm01.nif'}


def live_models():
    for k, files in _LIVE_SRC.items():
        d = os.path.join(LIVE_R10, k)
        os.makedirs(d, exist_ok=True)
        for src, dst in files:
            p = os.path.join(d, dst)
            if not os.path.isfile(p):
                shutil.copyfile(src, p)


def live(key, offset=(0.0, 0.0, 0.0)):
    live_models()
    p = os.path.join(LIVE_R10, key, _LIVE_NIF[key])
    m = preview.Model(p, 1.0, offset, label=key)
    m.shapes = [s for s in m.shapes if s['tex_name'] and os.path.isfile(os.path.join(os.path.dirname(p), os.path.basename(s['tex_name'])))]
    return m


# ================================================================================================ ground decal
def contact_decal(B, A, cell, R, solids=('solid',), ground=None, shade=0.55, z=2.5, seed=0, rim=0.80, n=6):
    """A soft square sheet of half-width R at height z under the model: the sun shadow and ambient occlusion of the
    solid parts (as round 8's farmstead), over an optional painted ground: ground(X, Y) -> (rgb (...,3), alpha (...)).
    The alpha fades out along a ragged rim from rim * R on (an irregular blob, never a square)."""
    X, Y = G.decal_points(A, cell, R)
    P = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    if ground is not None:
        rgb, a = ground(X, Y)
    else:
        rgb, a = np.zeros(X.shape + (3,)), np.zeros(X.shape)
    meshes = [B.mesh(p) for p in solids if p in B.P]
    vis, ao, inside = G.sun_shadow(meshes, X, Y, z, res=256)
    sh = np.clip(shade * (1 - vis) + 0.45 * (1 - ao), 0, 0.7)
    rgb, a = G.over(np.broadcast_to(G.C('#1d1a14'), rgb.shape), sh, rgb, a)
    wob = tk.fbm(P, 1 / (R * 0.35), 3, seed + 41).reshape(X.shape) - 0.5
    r = np.hypot(X / R, Y / R) + 0.22 * wob
    a = a * tk.smoothstep(1.0, rim, r)
    A.put(cell, np.concatenate([rgb, a[..., None]], -1))
    B.add_mesh('decal', G.square_decal_mesh(R, z, A, cell, n=n), local=False)


def earth_patch(base='#6d5a40', alt='#8a7656', seed=0, amount=0.85, radius=None, sx=1.0, sy=1.0):
    """A trampled-earth ground function for contact_decal: noisy bare earth, alpha `amount` inside an irregular
    ellipse of `radius` (scaled by sx, sy), fading over 30 % of it."""
    def f(X, Y):
        P = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
        nz = tk.fbm(P, 1 / 2.5, 3, seed).reshape(X.shape)
        big = tk.fbm(P, 1 / 9.0, 2, seed + 3).reshape(X.shape)
        rgb = G.mix_rgb(G.C(base), G.C(alt), np.clip(big * 1.4 - 0.2, 0, 1)) * (0.82 + 0.3 * nz)[..., None]
        R = radius if radius else max(np.abs(X).max(), np.abs(Y).max())
        d = np.hypot(X / (R * sx), Y / (R * sy)) + 0.25 * (big - 0.5)
        a = amount * tk.smoothstep(1.0, 0.7, d)
        return rgb, a
    return f


# ================================================================================================ small pieces
def bar(B, A, part, p0, p1, r, cell, seg=4):
    """A straight round / square bar from p0 to p1 (WORLD coordinates) - poles, beams, pipes, cables."""
    p0, p1 = np.asarray(p0, np.float64), np.asarray(p1, np.float64)
    d = p1 - p0
    L = np.linalg.norm(d)
    d = d / L
    a = np.cross(d, [0, 0, 1.0])
    if np.linalg.norm(a) < 1e-6:
        a = np.array([1.0, 0, 0])
    a /= np.linalg.norm(a)
    b = np.cross(d, a)
    ang = np.linspace(0, 2 * np.pi, seg, endpoint=False) + np.pi / seg
    ring = [np.cos(t) * a + np.sin(t) * b for t in ang]
    u0, v0, u1, v1 = A.uv(cell)
    for i in range(seg):
        j = (i + 1) % seg
        pts = np.array([p0 + r * ring[i], p0 + r * ring[j], p1 + r * ring[j], p1 + r * ring[i]])
        uvs = np.array([[u0 + (u1 - u0) * i / seg, v1], [u0 + (u1 - u0) * (i + 1) / seg, v1],
                        [u0 + (u1 - u0) * (i + 1) / seg, v0], [u0 + (u1 - u0) * i / seg, v0]])
        B.poly(part, pts, uvs, out=(ring[i] + ring[j]), local=False)


def ybox(B, A, part, x, y, rot, sx, sy, z0, z1, side, top, front=None, base=G.BASE, faces='nsewt'):
    """A box in a turned frame, sides running on down to `base`; front = a swatch for the south face only."""
    B.set_frame(x, y, rot)
    if front is None:
        G.box(B, A, part, 0, 0, sx, sy, z0, z1, side, top, under=side, base=base, faces=faces)
    else:
        G.box(B, A, part, 0, 0, sx, sy, z0, z1, side, top, under=side, base=base, faces=faces.replace('s', ''))
        G.box(B, A, part, 0, 0, sx, sy, z0, z1, front, None, under=side, base=base, faces='s')
    B.set_frame()


def fbox(B, A, part, x, y, z, rot, sx, sy, sz, cell, top=None, faces='nsewtb', pitch=0.0):
    """A floating box (no run to the ground) centred at (x, y, z), turned `rot` about z and `pitch` about local x
    (the walking beam); all six faces unless `faces` says otherwise."""
    hx, hy, hz = sx / 2.0, sy / 2.0, sz / 2.0
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    Rz = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1.0]])
    Ry = np.array([[cp, 0, -sp], [0, 1, 0], [sp, 0, cp]])          # pitch: +x end goes up for pitch > 0
    M = Rz @ Ry
    c = np.array([x, y, z], np.float64)

    def W(p):
        return np.asarray(p, np.float64) @ M.T + c
    F = {'s': ([(-hx, -hy, -hz), (hx, -hy, -hz), (hx, -hy, hz), (-hx, -hy, hz)], (0, -1, 0)),
         'n': ([(hx, hy, -hz), (-hx, hy, -hz), (-hx, hy, hz), (hx, hy, hz)], (0, 1, 0)),
         'e': ([(hx, -hy, -hz), (hx, hy, -hz), (hx, hy, hz), (hx, -hy, hz)], (1, 0, 0)),
         'w': ([(-hx, hy, -hz), (-hx, -hy, -hz), (-hx, -hy, hz), (-hx, hy, hz)], (-1, 0, 0)),
         't': ([(-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)], (0, 0, 1)),
         'b': ([(-hx, hy, -hz), (hx, hy, -hz), (hx, -hy, -hz), (-hx, -hy, -hz)], (0, 0, -1))}
    for k in faces:
        pts, o = F[k]
        cellk = top if (k == 't' and top) else cell
        B.poly(part, W(pts), G.quad_uv(A.uv(cellk)), out=np.asarray(o, np.float64) @ M.T, local=False)


def cyl(B, A, part, x, y, r, z0, z1, cell, seg=10, cap=None, axis=None):
    """An upright cylinder side from z0 to z1 at (x, y) (world), u around, v down the swatch; cap = top swatch.
    axis = (p0, p1): a cylinder along any axis instead (tanks lying down, drums, pipes)."""
    if axis is None:
        p0, p1 = np.array([x, y, z0], np.float64), np.array([x, y, z1], np.float64)
    else:
        p0, p1 = np.asarray(axis[0], np.float64), np.asarray(axis[1], np.float64)
    d = p1 - p0
    d = d / np.linalg.norm(d)
    a = np.cross(d, [0, 0, 1.0]) if abs(d[2]) < 0.99 else np.array([1.0, 0, 0])
    a /= np.linalg.norm(a)
    b = np.cross(d, a)
    ang = np.linspace(0, 2 * np.pi, seg + 1)
    u0, v0, u1, v1 = A.uv(cell)
    for i in range(seg):
        r0 = np.cos(ang[i]) * a + np.sin(ang[i]) * b
        r1 = np.cos(ang[i + 1]) * a + np.sin(ang[i + 1]) * b
        pts = np.array([p0 + r * r0, p0 + r * r1, p1 + r * r1, p1 + r * r0])
        uu0, uu1 = u0 + (u1 - u0) * i / seg, u0 + (u1 - u0) * (i + 1) / seg
        nrm = np.array([r0, r1, r1, r0])
        B.poly(part, pts, np.array([[uu0, v1], [uu1, v1], [uu1, v0], [uu0, v0]]), out=r0 + r1, normal=nrm, local=False)
    if cap:
        for end, sgn in ((p1, 1), (p0, -1)) if axis is not None else ((p1, 1),):
            pts = np.array([end + r * (np.cos(t) * a + np.sin(t) * b) for t in ang[:-1]])
            uv = G.rect_uv(A.uv(cap), 0.5 + 0.5 * np.cos(ang[:-1]), 0.5 - 0.5 * np.sin(ang[:-1]))
            B.poly(part, pts, uv, out=d * sgn, local=False)


def ribbon(B, A, part, p0, p1, width, cell, cam_pitch=50.0, segs=1):
    """A camera-facing flat strip from p0 to p1 (world): its face turned toward the game camera (from the south,
    pitch 50 down). For a cable / tether seen from the game's fixed camera: ONE strip (crossed cards show edges)."""
    p0, p1 = np.asarray(p0, np.float64), np.asarray(p1, np.float64)
    view = np.array([0.0, -math.cos(math.radians(cam_pitch)), math.sin(math.radians(cam_pitch))])   # toward the camera
    d = p1 - p0
    side = np.cross(d, view)
    side = side / np.linalg.norm(side) * width / 2.0
    u0, v0, u1, v1 = A.uv(cell)
    for k in range(segs):
        a = p0 + d * k / segs
        b = p0 + d * (k + 1) / segs
        va, vb = v1 + (v0 - v1) * k / segs, v1 + (v0 - v1) * (k + 1) / segs
        pts = np.array([a - side, a + side, b + side, b - side])
        B.poly(part, pts, np.array([[u0, va], [u1, va], [u1, vb], [u0, vb]]), out=view, local=False)


# ================================================================================================ output and review
def finish(name, B, A, spec, home, terrains=('grassland', 'plains', 'desert', 'tundra'), notes='', review_it=True):
    """spec: [(part, kind, kwargs)]; one shared texture <name>.dds (DXT5 when the atlas has alpha, else DXT1).
    Writes OUT_R10/<name>/ with the kit's own checks (landmark.finish re-reads everything) and the review sheet."""
    tex = name + '.dds'
    fmt = 'dxt5' if (A.img[..., 3] < 0.999).any() else 'dxt1'
    parts = [nifkit.Part(p, B.mesh(p), tex, kind=k, **kw) for p, k, kw in spec if p in B.P]
    tris = B.tris()
    print('triangles per part:', tris, 'total', sum(tris.values()))
    d = landmark.finish(name, parts, {tex: (A.img if fmt == 'dxt5' else A.img[..., :3], fmt)}, terrain=list(terrains),
                        refs=(), out_root=OUT_R10, notes=notes + '\nhome %s, triangles %s' % (home, tris))
    if review_it:
        review(name, home, terrains[0])
    return d


def _cam_game(ss, target=(0.0, 0.0, 0.0), W=640, H=420):
    return G._game_cam(ss, W=W, H=H, target=target)


def _render(models, cam, terrain, ss, grid=True):
    return preview._to_im(preview._downsample(preview.render(models, cam, terrain, grid=grid), ss))


def review(name, home, terrain='grassland', extra_rows=()):
    """OUT_R10/<name>/review.png: (1) close-up alone; (2) game zoom x2 of three plots: the model at its home beside
    the live Mine.nif (west), Town.nif (middle), the farm (east); (3) oblique close-up of the mine plot; (4) rough
    ground (relief 16, drop 0 and 6) with the mine."""
    d = os.path.join(OUT_R10, name)
    nif = os.path.join(d, name + '.nif')
    hx, hy = HOME[home]
    ss = 2
    tiles = []
    m0 = preview.Model(nif, 1.0)
    cam = preview.oblique(target=(0, 0, 7.0), dist=120, pitch=40, W=520 * ss, H=380 * ss, fov=40)
    tiles.append(('%s alone, close (pitch 40) on %s' % (name, terrain), _render([m0], cam, terrain, ss)))
    row = []
    for k, dx in (('mine', -PLOT), ('town', 0.0), ('farm', PLOT)):
        row.append(live(k, (dx, 0, 0)))
        row.append(preview.Model(nif, 1.0, (dx + hx, hy, 0.0)))
    cam = _cam_game(ss)
    g = _render(row, cam, terrain, ss)
    g = g.crop((g.width // 2 - 290, g.height // 2 - 110, g.width // 2 + 290, g.height // 2 + 95)).resize((1040, 368), Image.LANCZOS)
    tiles.append(('game zoom x2 (plot ~120 px): at home %s beside the live mine | town | farm' % home, g))
    mm = [live('mine'), preview.Model(nif, 1.0, (hx, hy, 0.0))]
    cam = preview.oblique(target=(hx * 0.5, hy * 0.5, 6.0), dist=300, pitch=45, W=520 * ss, H=380 * ss, fov=40)
    tiles.append(('oblique: home %s on the mine plot' % home, _render(mm, cam, terrain, ss)))
    tm = preview.with_rough([preview.Model(nif, 1.0)], terrain, 16, drop=0)
    cam = preview.oblique(target=(0, 0, 5.0), dist=110, pitch=30, yaw=25, W=520 * ss, H=380 * ss, fov=40)
    tiles.append(('rough ground relief 16 drop 0, low view', _render(tm, cam, terrain, ss)))
    tm = preview.with_rough([preview.Model(nif, 1.0)], terrain, 16, drop=6)
    tiles.append(('rough ground relief 16 drop 6, low view', _render(tm, cam, terrain, ss)))
    for t in extra_rows:
        tiles.append(t)
    out = G._sheet(os.path.join(d, 'review.png'), tiles, cols=1)
    print(out)
    return out


def quick(name, B, A, spec, home, terrain='grassland'):
    """Iteration: write the files (nifkit.write checks them) and only the review sheet."""
    d = os.path.join(OUT_R10, name)
    os.makedirs(d, exist_ok=True)
    tex = name + '.dds'
    fmt = 'dxt5' if (A.img[..., 3] < 0.999).any() else 'dxt1'
    tk.save(A.img if fmt == 'dxt5' else A.img[..., :3], os.path.join(d, tex), fmt)
    parts = [nifkit.Part(p, B.mesh(p), tex, kind=k, **kw) for p, k, kw in spec if p in B.P]
    nifkit.write(os.path.join(d, name + '.nif'), parts)
    print('quick: triangles', B.tris(), 'total', sum(B.tris().values()))
    return review(name, home, terrain)


def main(name, B, A, spec, home, notes, terrains=('grassland', 'plains', 'desert', 'tundra')):
    mode = sys.argv[1] if len(sys.argv) > 1 else 'quick'
    if mode == 'full':
        finish(name, B, A, spec, home, terrains, notes)
    else:
        quick(name, B, A, spec, home, terrains[0])


# ================================================================================================ the dig pit (E1, E2)
_SUN = np.array([0.567, -0.434, 0.700])


def dig_pit(cx, cy, w, d, steps=2, step_w=1.6, floor='#5a4632', walls=('#8a6c4a', '#6e5438'), rim='#7d6648',
            spoil='#8a7151', grid=True, floor_fn=None, seed=0, margin=6.0):
    """A ground function (for contact_decal) that PAINTS a stepped excavation, since nothing can be cut below the
    terrain: a rectangle w x d centred (cx, cy) whose edge steps down `steps` times (each tread step_w wide), every
    riser a thin band lit or shaded by the game's sun by the way it faces (a wall facing east / south is lit), the
    floor with an optional string grid; round it a margin of trodden spoil fading out. floor_fn(X, Y, inside) ->
    (rgb, mask) paints finds on the floor (wall footings, bones)."""
    def f(X, Y):
        P = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
        nz = tk.fbm(P, 1 / 1.6, 3, seed).reshape(X.shape)
        big = tk.fbm(P, 1 / 7.0, 2, seed + 1).reshape(X.shape)
        dx, dy = X - cx, Y - cy
        # signed distance inside the rectangle (positive inside), per side
        ins = np.minimum(w / 2 - np.abs(dx), d / 2 - np.abs(dy))
        side_x = (w / 2 - np.abs(dx)) < (d / 2 - np.abs(dy))          # nearest wall is an east / west one
        # wall normals pointing INTO the pit: west wall faces east (+x) etc.
        nx = np.where(side_x, -np.sign(dx), 0.0)
        ny = np.where(side_x, 0.0, -np.sign(dy))
        lit = 0.55 + 0.6 * np.clip(nx * _SUN[0] + ny * _SUN[1], -1, 1)
        rgb = G.mix_rgb(G.C(spoil), G.C(rim), np.clip(big * 1.5 - 0.2, 0, 1)) * (0.8 + 0.3 * nz)[..., None]
        # trodden spoil round the pit: an irregular oval, never the rectangle's shape, fading softly
        ell = np.hypot(dx / (w / 2 + margin), dy / (d / 2 + margin)) + 0.35 * (big - 0.5)
        a = 0.7 * tk.smoothstep(1.0, 0.55, ell) * (0.75 + 0.5 * nz)
        depth = np.zeros(X.shape)
        for k in range(steps + 1):
            e = k * step_w
            band = (ins > e) & (ins <= e + 0.55)
            depth = np.where(ins > e, k + 1, depth)
            wc = G.C(walls[min(k, len(walls) - 1)]) * lit[..., None] * (0.85 + 0.25 * nz)[..., None]
            rgb = np.where(band[..., None], wc, rgb)
        tread_col = G.mix_rgb(G.C(rim), G.C(floor), np.clip(depth / (steps + 1.0), 0, 1)) * (0.85 + 0.25 * nz)[..., None]
        on_tread = np.zeros(X.shape, bool)
        for k in range(steps + 1):
            e = k * step_w
            on_tread |= (ins > e + 0.55) & (ins <= e + step_w) & (k < steps)
        rgb = np.where(on_tread[..., None], tread_col, rgb)
        flo = ins > steps * step_w + 0.55
        fcol = G.C(floor) * (0.85 + 0.25 * nz)[..., None]
        # the shadow of the lit-side wall falls on the floor along the walls the sun cannot reach (west / north side)
        sh = tk.smoothstep(2.2, 0.0, ins - steps * step_w) * np.clip(-(nx * _SUN[0] + ny * _SUN[1]), 0, 1)
        fcol = fcol * (1 - 0.35 * sh)[..., None]
        if grid:
            gx = np.abs(np.modf((dx + 50) / 3.0)[0] - 0.5) > 0.47
            gy = np.abs(np.modf((dy + 50) / 3.0)[0] - 0.5) > 0.47
            fcol = G.lay(fcol, '#e8e2d2', ((gx | gy) & flo) * 0.75)
        if floor_fn is not None:
            frgb, fm = floor_fn(X, Y, flo)
            fcol = fcol * (1 - fm[..., None]) + frgb * fm[..., None]
        rgb = np.where(flo[..., None], fcol, rgb)
        a = np.where(ins > 0, 0.97, a)
        return rgb, a
    return f
