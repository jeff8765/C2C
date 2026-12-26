# -*- coding: utf-8 -*-
"""preview - software renderer for landmark models, loaded back FROM THE .nif AND .dds FILES.

    python preview.py <model.nif> [out.png] [--scale S] [--terrain T [--terrain T2 ...]]
                      [--ref everest] [--ref uluru] ...      (reference models from ref/refs.json, placed in the
                                                             neighbouring plots east / west / north-east ...)
    python preview.py --refs [out.png]                       all reference models side by side (scale check)
    T = any terrain Type or its short name: desert, salt_flats, coast_tropical, lunar_highland, jupiter,
        outer_solar_system ... (python terrains.py table lists all 103). Several --terrain values -> a CONTACT SHEET:
        one row per terrain (oblique close-up + game zoom), written next to the normal sheet as <out>_terrains.png.

    import preview
    preview.sheet([('out/x/x.nif', 1.0)], 'out/x/preview.png', terrain='desert', refs=['everest'])
    preview.contact_sheet([('out/x/x.nif', 1.0)], 'out/x/terrains.png', ['desert', 'dunes'], refs=['uluru'])

The sheet shows three views of the same scene: OBLIQUE (camera 45 degrees down, looking north as in the game, close
zoom), TOP (straight down, orthographic) and GAME ZOOM (the oblique camera pulled back so that a plot is about 120
pixels wide - roughly the size of a plot at the game's default zoom on a 1080p screen; an estimate). Plot borders
(180 units, GlobalDefines PLOT_SIZE) are drawn on the ground; the landmark's own plot is outlined in white.

Ground (terrains.py): the terrain's real textures composed like Shaders/FX/Terrain_SplatTile.fx does it -
base cell + (detail - 0.5), one full-plot cell of the blend atlas per plot, NOT lit by the sun (the game's terrain is
shaded by a lightmap, taken as neutral here). Water terrains: the terrain texture is the sea floor at z = -24 and the
water plane is drawn at z = 0 (Water.fx: Water.dds tiled every 480 units + its glints, alpha 0.5, writes depth)
AFTER all shapes - parts under the surface show through it at half strength, as the mod's water wonders expect.
Blended parts ABOVE the surface that do not write depth (kind 'blend') get the water drawn over them wherever water
lies behind them; use kind 'blend_zw' there. Space terrains (Pepper2000): black sky; open-space terrains (SpaceBlend + starfield) are drawn as their flat
average colour without stars, with lighter plot lines.

What the renderer does like the game (fixed-function Gamebryo, from the model's properties):
  * lighting: one directional sun from art/terrain/lights/sunlight.nif (towards the sun (0.567, -0.434, 0.700), i.e.
    east-south-east, 44 degrees up; diffuse 0.95) + ambient 0.3; colour = texture x (emissive + ambient x material
    ambient + diffuse x material diffuse x max(0, N.L)); with a NiVertexColorProperty SRC_AMB_DIF the vertex colour
    replaces material ambient and diffuse.
  * back faces culled unless NiStencilProperty draw mode 3 (both sides; the back side is lit with the flipped normal).
  * NiAlphaProperty: alpha test (function + threshold) and SRC_ALPHA / INV_SRC_ALPHA blending; blended shapes are
    drawn after all opaque ones, sorted far to near by their bound centre, their triangles in file order; the
    NiZBufferProperty write bit decides whether they write depth.
  * textures sampled bilinearly from the mip level that matches the on-screen size (the DDS's own mip chain).
What it does NOT do: terrain relief and the blending between neighbouring terrains, the terrain lightmap, fog of war,
shadows, specular, water waves and coast fading, animation. Anything below the ground is hidden by the flat ground;
in the game the terrain is only roughly flat (flat plots vary by about 2 units in their heightmap).
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nifkit  # noqa: E402
import terrains as _terrains  # noqa: E402
import texkit  # noqa: E402

PLOT = 180.0
WATER_FLOOR = -24.0        # sea floor under a water plot: heightmap ocean 26 vs water height 50 (estimate, see README)
ALIASES = {'grass': 'grassland', 'rock': 'rocky', 'snow': 'ice', 'salt': 'salt_flats', 'space': 'outer_solar_system',
           'sea_floor': 'coast'}
SUN = np.array([0.567, -0.434, 0.700]) / np.linalg.norm([0.567, -0.434, 0.700])
SUN_DIFFUSE = 0.95
AMBIENT = 0.30
SKY = np.array([0.62, 0.72, 0.84])


# ================================================================================================ scene
class Model(object):
    def __init__(self, path, scale=1.0, offset=(0.0, 0.0, 0.0), label=None):
        m = nifkit.load(path)
        self.path, self.label = path, label or os.path.basename(path)
        self.shapes = []
        off = np.asarray(offset, np.float64)
        for s in m['shapes']:
            if s.get('hidden'):
                continue
            s = dict(s)
            s['v'] = s['v'] * scale + off
            tname = s['props']['textures'].get('base', (None,))[0]
            s['tex'] = _texture(path, tname)
            s['tex_name'] = tname
            self.shapes.append(s)
        self.skipped = m['skipped']


class RoughGround(object):
    """An UNEVEN textured terrain, 3 x 3 plots, drawn as a mesh instead of the flat plane (added 2026-11-13 after
    the first in-game pictures): the game's terrain is not flat around a landmark - it dips toward coasts and
    lower neighbours and rises toward hills - so ground plates, aprons sunk to -4 and vertical skirts that the flat
    preview hid show up as square slabs and walls. relief = the size of the bumps in model units; on top of them the
    ground falls away toward `dip` (a compass direction in degrees, 180 = south = toward the camera) like a coast,
    about relief/3 lower at the plot edge and relief lower one plot further. drop lowers the whole ground: the game
    puts the model's origin at the terrain height of the plot centre, but never below the water level, so on a coast
    the whole plot can lie several units BELOW the origin (in-game Dallol: its -4 plate floats in full view). drop 0 =
    an inland plot (ground 0 at the centre). 5 x 5 plots; it fades to z = self.base at its rim, where render()
    continues it as a flat plane. No white plot square: only faint plot lines."""

    def __init__(self, terrain, relief=16.0, seed=1, dip=200.0, drop=6.0, size=PLOT * 5, n=91, tex=1024):
        import meshkit
        g = Ground(terrain)
        self.path, self.skipped = 'ground', []
        self.label = 'rough %s ground (relief %g, drop %g, dip toward %g deg, seed %d)' % (g.name, relief, drop, dip, seed)
        X, Y = meshkit.field(n, n, size)
        P = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
        h = (texkit.fbm(P, 1 / 140.0, 3, seed) - 0.5) * 2 + 0.6 * (texkit.fbm(P, 1 / 55.0, 2, seed + 7) - 0.5)
        h = h.reshape(X.shape)
        h0 = float(h[n // 2, n // 2])
        H = (h - h0) / max(np.abs(h - h0).max(), 1e-6) * relief * 0.6
        a = math.radians(dip)
        d = (X * math.sin(a) + Y * math.cos(a)) / PLOT            # plots travelled toward the dip direction
        H = H - relief * 0.6 * np.clip(d, -1.0, 1.5) - drop
        self.base = -relief * 1.2 - drop
        r = np.maximum(np.abs(X), np.abs(Y))
        w = np.clip((size / 2 - r) / (PLOT * 0.5), 0, 1)
        w = w * w * (3 - 2 * w)
        H = H * w + self.base * (1 - w)
        m = meshkit.heightfield(H, size, skirt=0, uv=True)
        # texture: the terrain's own look sampled over the patch, faint plot lines, no white plot square
        j = (np.arange(tex) + 0.5) / tex
        TX = -size / 2 + j[None, :] * size
        TY = size / 2 - j[:, None] * size
        Q = np.stack([np.broadcast_to(TX, (tex, tex)).ravel(), np.broadcast_to(TY, (tex, tex)).ravel(), np.zeros(tex * tex)], 1)
        col = g.colour(Q)
        bx = (Q[:, 0] - PLOT / 2) % PLOT
        by = (Q[:, 1] - PLOT / 2) % PLOT
        line = np.minimum(np.minimum(bx, PLOT - bx), np.minimum(by, PLOT - by)) < 0.8
        col[line] = col[line] * 0.75 + (0.1 if g.dark else 0.0)
        img = np.concatenate([col.reshape(tex, tex, 3), np.ones((tex, tex, 1))], 2).astype(np.float32)
        levels = [img]
        while levels[-1].shape[0] > 1:
            a = levels[-1]
            levels.append(a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, 4).mean((1, 3)))
        # the terrain is shaded by a neutral lightmap, not by the sun: divide the sun term out on flat ground
        k = 1.0 / (AMBIENT + SUN_DIFFUSE * SUN[2])
        props = dict(textures={'base': ('ground', 3, 0)}, alpha_flags=None, alpha_threshold=0, zflags=0xF, zfunc=3,
                     draw_mode=0, vertex_mode=0,
                     material=dict(ambient=(k, k, k), diffuse=(k, k, k), specular=(0, 0, 0), emissive=(0, 0, 0), glossiness=10, alpha=1))
        self.shapes = [dict(name='ground', type='NiTriShape', v=m.v, n=m.n, uv=m.uv, c=None, f=m.f, props=props,
                            hidden=False, tex=levels, tex_name='(terrain %s)' % g.name)]
        self.terrain = terrain


_TEX = {}


def _texture(nif_path, name):
    if not name:
        return None
    p = nifkit.find_texture(nif_path, name)
    if p is None:
        print('  preview: texture %s of %s not found - drawn magenta' % (name, os.path.basename(nif_path)))
        return [np.array([[[1.0, 0.0, 1.0, 1.0]]])]
    if p not in _TEX:
        levels, _, _, _ = texkit.load_dds(p, all_levels=True)
        _TEX[p] = [l.astype(np.float32) / 255.0 for l in levels]
    return _TEX[p]


# ================================================================================================ camera
class Camera(object):
    def __init__(self, eye, target, W, H, fov=38.0, ortho_halfh=None):
        self.eye = np.asarray(eye, np.float64)
        self.W, self.H = W, H
        f = np.asarray(target, np.float64) - self.eye
        self.f = f / np.linalg.norm(f)
        up = np.array([0.0, 1.0, 0.0]) if abs(self.f[2]) > 0.999 else np.array([0.0, 0.0, 1.0])
        r = np.cross(self.f, up)
        self.r = r / np.linalg.norm(r)
        self.u = np.cross(self.r, self.f)
        self.ortho = ortho_halfh is not None
        if self.ortho:
            self.k = (H / 2.0) / ortho_halfh
        else:
            self.k = (H / 2.0) / math.tan(math.radians(fov) / 2)

    def project(self, p):
        q = p - self.eye
        x, y, z = q @ self.r, q @ self.u, q @ self.f
        if self.ortho:
            return self.W / 2 + x * self.k, self.H / 2 - y * self.k, z
        z = np.maximum(z, 1e-6)
        return self.W / 2 + x / z * self.k, self.H / 2 - y / z * self.k, z

    def rays(self):
        yy, xx = np.mgrid[0:self.H, 0:self.W].astype(np.float64)
        xx += 0.5
        yy += 0.5
        if self.ortho:
            o = self.eye + np.outer((xx - self.W / 2).ravel() / self.k, self.r) + np.outer(-(yy - self.H / 2).ravel() / self.k, self.u)
            d = np.tile(self.f, (o.shape[0], 1))
        else:
            d = np.outer((xx - self.W / 2).ravel() / self.k, self.r) + np.outer(-(yy - self.H / 2).ravel() / self.k, self.u) + self.f
            d /= np.linalg.norm(d, axis=1, keepdims=True)
            o = np.tile(self.eye, (d.shape[0], 1))
        return o, d


def oblique(target=(0, 0, 0), dist=900.0, pitch=45.0, yaw=0.0, W=800, H=600, fov=38.0):
    """Camera `pitch` degrees below horizontal, looking north (yaw 0) at target from `dist` units away."""
    t = np.asarray(target, np.float64)
    a, y = math.radians(pitch), math.radians(yaw)
    eye = t + dist * np.array([-math.sin(y) * math.cos(a), -math.cos(y) * math.cos(a), math.sin(a)])
    return Camera(eye, t, W, H, fov)


def top(center=(0, 0), halfh=PLOT * 1.5, W=600, H=600):
    c = np.array([center[0], center[1], 5000.0])
    return Camera(c, c - np.array([0, 0, 1.0]), W, H, ortho_halfh=halfh)


# ================================================================================================ rendering
def _sample(levels, uv, lod):
    lv = levels[int(np.clip(lod, 0, len(levels) - 1))]
    h, w = lv.shape[:2]
    x = uv[:, 0] * w - 0.5
    y = uv[:, 1] * h - 0.5
    x0 = np.floor(x).astype(np.int64)
    y0 = np.floor(y).astype(np.int64)
    fx, fy = (x - x0)[:, None], (y - y0)[:, None]
    x0m, x1m = x0 % w, (x0 + 1) % w
    y0m, y1m = y0 % h, (y0 + 1) % h
    return (lv[y0m, x0m] * (1 - fx) * (1 - fy) + lv[y0m, x1m] * fx * (1 - fy) +
            lv[y1m, x0m] * (1 - fx) * fy + lv[y1m, x1m] * fx * fy)


_FUNCS = {0: lambda a, t: np.ones_like(a, bool), 1: lambda a, t: a < t, 2: lambda a, t: a == t, 3: lambda a, t: a <= t,
          4: lambda a, t: a > t, 5: lambda a, t: a != t, 6: lambda a, t: a >= t, 7: lambda a, t: np.zeros_like(a, bool)}


class Ground(object):
    """The ground of one terrain type (see terrains.py and the module doc)."""

    def __init__(self, terrain):
        name = ALIASES.get(str(terrain).lower(), terrain)
        self.t = _terrains.get(name)
        self.name = self.t['type']
        self.water = self.t['water']
        self.space = self.t['source'] == 'P2K'
        self.open_space = self.t['open_space']
        self.floor_z = WATER_FLOOR if self.water else 0.0
        self.sky = np.zeros(3) if self.space else SKY
        self.dark = np.mean(self.t['mean']) < 60
        self.wp = _terrains.water_plane() if self.water else None

    def colour(self, P):
        if self.open_space:
            return np.tile(np.array(self.t['mean']) / 255.0, (len(P), 1))
        tiles = self.t['tiles']
        n = tiles[0].shape[0]
        gx = (P[:, 0] + PLOT / 2) / PLOT
        gy = (P[:, 1] + PLOT / 2) / PLOT
        ix, iy = np.floor(gx).astype(np.int64), np.floor(gy).astype(np.int64)
        u, v = gx - ix, 1.0 - (gy - iy)                         # v = 0 at the plot's north edge
        var = ((ix * 73856093) ^ (iy * 19349663)) % len(tiles)
        out = np.empty((len(P), 3))
        for k, tile in enumerate(tiles):
            m = var == k
            if m.any():
                out[m] = _bilinear_wrap(tile, u[m] * n - 0.5, v[m] * n - 0.5)
        return out

    def water_colour(self, P):
        img = self.wp['img']
        h, w = img.shape[:2]
        rep = self.wp['repeat_units']
        a = _bilinear_wrap(img, P[:, 0] / rep * w, -P[:, 1] / rep * h)
        b = _bilinear_wrap(img, P[:, 0] / rep * w * 1.37 + 0.31 * w, -P[:, 1] / rep * h * 1.37 + 0.17 * h)
        rgb = (a[:, :3] + b[:, :3]) / 2 + (a[:, 3] * b[:, 3])[:, None]       # Water.fx: lerp 0.5 + alpha glints
        return np.clip(rgb, 0, 1), self.wp['alpha']


def _bilinear_wrap(img, x, y):
    h, w = img.shape[:2]
    x0, y0 = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy = (x - x0)[:, None], (y - y0)[:, None]
    x0m, x1m, y0m, y1m = x0 % w, (x0 + 1) % w, y0 % h, (y0 + 1) % h
    return (img[y0m, x0m] * (1 - fx) * (1 - fy) + img[y0m, x1m] * fx * (1 - fy) +
            img[y1m, x0m] * (1 - fx) * fy + img[y1m, x1m] * fx * fy)


def _plot_lines(P, c, dark):
    # plot borders lie at 90 + k*180 on both axes: distance to the nearest one
    bx = (P[:, 0] - PLOT / 2) % PLOT
    bx = np.minimum(bx, PLOT - bx)
    by = (P[:, 1] - PLOT / 2) % PLOT
    by = np.minimum(by, PLOT - by)
    line = np.minimum(bx, by) < 1.4
    c[line] = c[line] * 0.55 + (0.22 if dark else 0.0)
    ax, ay = np.abs(P[:, 0]), np.abs(P[:, 1])
    inside = (ax <= PLOT / 2 + 1.6) & (ay <= PLOT / 2 + 1.6)
    on_edge = np.minimum(np.abs(ax - PLOT / 2), np.abs(ay - PLOT / 2)) < 1.6
    c[inside & on_edge] = np.array([0.97, 0.97, 0.97])      # the landmark's own plot
    return c


def _plane_hits(cam, o, d, z):
    with np.errstate(divide='ignore', invalid='ignore'):
        t = (z - o[:, 2]) / d[:, 2]
    hit = (np.abs(d[:, 2]) > 1e-9) & (t > 0)
    P = o + d * np.where(hit, t, 0)[:, None]
    depth = (P - cam.eye) @ cam.f
    return hit, P, depth


def render(models, cam, terrain='grassland', grid=True, ground=True):
    W, H = cam.W, cam.H
    G = Ground(terrain)
    col = np.zeros((H, W, 3))
    zb = np.full((H, W), np.inf)
    flat, zf = col.reshape(-1, 3), zb.reshape(-1)
    # ---- sky and ground (the sea floor on water plots)
    o, d = cam.rays()
    col[:] = G.sky
    rough = [m for m in models if isinstance(m, RoughGround)]
    if ground:
        hit, P, depth = _plane_hits(cam, o, d, rough[0].base if rough else G.floor_z)
        g = G.colour(P[hit])
        if grid and not G.water and not rough:
            g = _plot_lines(P[hit], g, G.dark)
        flat[hit] = g
        zf[hit] = depth[hit]
    # ---- opaque / cutout shapes, the water plane, then blended shapes far to near
    items = []
    for m in models:
        for s in m.shapes:
            fl = s['props']['alpha_flags']
            blend = fl is not None and (fl & 1)
            c = (s['v'].min(0) + s['v'].max(0)) / 2
            items.append((blend, -float((c - cam.eye) @ cam.f), s))
    items.sort(key=lambda x: (x[0], x[1]))
    for blend, _, s in items:
        _draw_shape(s, cam, col, zb, bool(blend))
    if ground and G.water:
        # the water plane last: the mod's own water wonders (Nukuoro's atoll 4-16 units under the surface, blended)
        # and Firaxis' fish (blended body under the surface) are made to be seen through it
        hit, P, depth = _plane_hits(cam, o, d, 0.0)
        front = hit & (depth < zf)
        wc, a = G.water_colour(P[front])
        if grid:
            wc = _plot_lines(P[front], wc, False)
        flat[front] = flat[front] * (1 - a) + wc * a
        zf[front] = depth[front]                                # Water.fx writes depth
    return np.clip(col, 0, 1)


def _draw_shape(s, cam, col, zb, blend):
    v, f = s['v'], s['f']
    if not len(f):
        return
    pr = s['props']
    sx, sy, sz = cam.project(v)
    n = s['n'] if s['n'] is not None else nifkit.vertex_normals(v, f)
    uv = s['uv'] if s['uv'] is not None else np.zeros((len(v), 2))
    vc = s['c']
    mat = pr['material'] or dict(ambient=(1, 1, 1), diffuse=(1, 1, 1), emissive=(0, 0, 0), alpha=1.0)
    amb, dif, emi = np.array(mat['ambient']), np.array(mat['diffuse']), np.array(mat['emissive'])
    malpha = mat.get('alpha', 1.0)
    use_vc = vc is not None and pr['vertex_mode'] == 2
    af = pr['alpha_flags']
    test = af is not None and (af >> 9) & 1
    tfunc = _FUNCS[(af >> 10) & 7] if af is not None else None
    zwrite = (pr['zflags'] >> 1) & 1
    ztest = pr['zflags'] & 1
    dm = pr['draw_mode']
    tex = s['tex']
    texw = tex[0].shape[1] if tex else 1
    texh = tex[0].shape[0] if tex else 1
    H, W = zb.shape
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    if cam.ortho:
        facing = (fn @ -cam.f) > 0
    else:
        facing = np.einsum('ij,ij->i', fn, cam.eye - v[f[:, 0]]) > 0
    for t in range(len(f)):
        front = facing[t]
        if dm == 3:
            flip = not front
        elif dm == 2:
            if front:
                continue
            flip = True
        else:
            if not front:
                continue
            flip = False
        i0, i1, i2 = f[t]
        x = np.array([sx[i0], sx[i1], sx[i2]])
        y = np.array([sy[i0], sy[i1], sy[i2]])
        z = np.array([sz[i0], sz[i1], sz[i2]])
        if (z <= 1e-3).any():
            continue
        x0, x1 = max(int(np.floor(x.min())), 0), min(int(np.ceil(x.max())), W - 1)
        y0, y1 = max(int(np.floor(y.min())), 0), min(int(np.ceil(y.max())), H - 1)
        if x1 < x0 or y1 < y0:
            continue
        den = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(den) < 1e-9:
            continue
        yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
        px, py = xx.ravel() + 0.5, yy.ravel() + 0.5
        l0 = ((y[1] - y[2]) * (px - x[2]) + (x[2] - x[1]) * (py - y[2])) / den
        l1 = ((y[2] - y[0]) * (px - x[2]) + (x[0] - x[2]) * (py - y[2])) / den
        l2 = 1 - l0 - l1
        ins = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
        if not ins.any():
            continue
        px, py = px[ins].astype(np.int64), py[ins].astype(np.int64)
        L = np.stack([l0[ins], l1[ins], l2[ins]], 1)
        if cam.ortho:
            depth = L @ z
            B = L
        else:
            iw = L / z
            depth = 1.0 / iw.sum(1)
            B = iw * depth[:, None]
        if ztest:
            ok = depth < zb[py, px] + 1e-4
            if not ok.any():
                continue
            px, py, depth, B = px[ok], py[ok], depth[ok], B[ok]
        tri = f[t]
        N = B @ n[tri]
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
        if flip:
            N = -N
        UV = B @ uv[tri]
        # mip level from texel / pixel area of this triangle
        if tex:
            ta = abs((uv[tri[1], 0] - uv[tri[0], 0]) * (uv[tri[2], 1] - uv[tri[0], 1]) - (uv[tri[2], 0] - uv[tri[0], 0]) * (uv[tri[1], 1] - uv[tri[0], 1])) * texw * texh / 2
            sa = abs(den) / 2
            lod = 0.5 * math.log2(max(ta / max(sa, 1e-6), 1.0))
            T = _sample(tex, UV, lod)
        else:
            T = np.ones((len(px), 4))
        if use_vc:
            VC = B @ vc[tri]
            a_col, d_col, va = VC[:, :3], VC[:, :3], VC[:, 3]
        else:
            a_col, d_col, va = amb[None, :], dif[None, :], 1.0
        lam = np.clip(N @ SUN, 0, None)[:, None]
        lit = emi[None, :] + a_col * AMBIENT + d_col * SUN_DIFFUSE * lam
        rgb = np.clip(T[:, :3] * lit, 0, 1)
        alpha = T[:, 3] * malpha * va
        if test:
            keep = tfunc(np.round(alpha * 255), pr['alpha_threshold'])
            if not keep.any():
                continue
            px, py, depth, rgb, alpha = px[keep], py[keep], depth[keep], rgb[keep], (alpha[keep] if np.ndim(alpha) else alpha)
        if blend:
            a = np.clip(np.broadcast_to(alpha, (len(px),)), 0, 1)[:, None]
            col[py, px] = rgb * a + col[py, px] * (1 - a)
        else:
            col[py, px] = rgb
        if zwrite:
            zb[py, px] = depth


# ================================================================================================ sheets
def _downsample(img, k):
    h, w = img.shape[0] // k, img.shape[1] // k
    return img[:h * k, :w * k].reshape(h, k, w, k, 3).mean((1, 3))


def _to_im(a):
    return Image.fromarray(np.clip(np.round(a * 255), 0, 255).astype(np.uint8), 'RGB')


def load_refs(names):
    reg = json.load(open(os.path.join(HERE, 'ref', 'refs.json')))
    slots = [(PLOT, 0), (-PLOT, 0), (PLOT, PLOT), (-PLOT, PLOT), (2 * PLOT, 0), (-2 * PLOT, 0)]
    out = []
    for i, nm in enumerate(names):
        r = reg[nm]
        dx, dy = slots[i % len(slots)]
        out.append(Model(os.path.join(HERE, 'ref', r['nif']), r['scale'], (dx, dy, 0), label='%s (x%g)' % (nm, r['scale'])))
    return out


def views(models, terrain='grass', ss=2, extent=None):
    """Render the three standard views; returns list of (label, PIL image)."""
    if extent is None:
        real = [m for m in models if not isinstance(m, RoughGround)]
        lo = np.min([s['v'].min(0) for m in real for s in m.shapes], axis=0)
        hi = np.max([s['v'].max(0) for m in real for s in m.shapes], axis=0)
        cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
        span = max(hi[0] - lo[0], hi[1] - lo[1], PLOT * 1.6)
    else:
        cx, cy, span = extent
    out = []
    W, H = 760, 560
    cam = oblique(target=(cx, cy, 15.0), dist=span * 1.35 + 100, pitch=45, W=W * ss, H=H * ss)
    out.append(('oblique, 45 degrees down, looking north', _to_im(_downsample(render(models, cam, terrain), ss))))
    cam = top(center=(cx, cy), halfh=span * 0.56, W=H * ss, H=H * ss)
    out.append(('top, straight down', _to_im(_downsample(render(models, cam, terrain), ss))))
    # game zoom: the plot about 120 px wide at the image centre
    dist = 1700.0
    for _ in range(3):
        cam = oblique(target=(0, 0, 0), dist=dist, pitch=50, W=640 * ss, H=420 * ss, fov=40)
        probe = cam.project(np.array([[-PLOT / 2, 0, 0], [PLOT / 2, 0, 0]]))
        width = abs(probe[0][1] - probe[0][0]) / ss
        dist *= width / 120.0
    out.append(('game zoom (plot about %d px wide)' % round(width), _to_im(_downsample(render(models, cam, terrain), ss))))
    return out


def _terrain_list(terrain):
    return [terrain] if isinstance(terrain, str) else list(terrain)


def with_rough(models, terrain, rough, seed=1, dip=200.0, drop=6.0):
    """models + an uneven ground (RoughGround) when rough (= relief) is set and the terrain is not water; water
    plots keep the flat sea floor and the water plane."""
    if not rough or Ground(terrain).water:
        return list(models)
    return list(models) + [RoughGround(terrain, float(rough), seed, dip, drop)]


def _frame(allm, rmods):
    if not rmods:
        return None
    lo = np.min([s['v'].min(0) for m in allm for s in m.shapes], axis=0)
    hi = np.max([s['v'].max(0) for m in allm for s in m.shapes], axis=0)
    return ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, max(hi[0] - lo[0], hi[1] - lo[1]) * 0.9)


def contact_sheet(items, out_png, terrains, refs=(), title=None, ss=2, rough=None, drop=6.0):
    """The same landmark on every terrain it may stand on: one row per terrain, oblique close-up + game zoom.
    rough = relief: draw each land terrain as uneven ground (RoughGround) instead of the flat plane."""
    models = [it if isinstance(it, Model) else Model(it[0], it[1]) for it in items]
    rmods = load_refs(list(refs)) if refs else []
    allm = models + rmods
    ext = _frame(allm, rmods)
    if ext is None:
        lo = np.min([s['v'].min(0) for m in allm for s in m.shapes], axis=0)
        hi = np.max([s['v'].max(0) for m in allm for s in m.shapes], axis=0)
        ext = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, max(hi[0] - lo[0], hi[1] - lo[1], PLOT * 1.6))
    cx, cy, span = ext
    rows = []
    for t in terrains:
        g = Ground(t)
        tm = with_rough(allm, t, rough, drop=drop)
        cam = oblique(target=(cx, cy, 15.0), dist=span * 1.35 + 100, pitch=45, W=520 * ss, H=360 * ss)
        a = _to_im(_downsample(render(tm, cam, t), ss))
        dist = 1700.0
        for _ in range(3):
            cam = oblique(target=(0, 0, 0), dist=dist, pitch=50, W=520 * ss, H=360 * ss, fov=40)
            p = cam.project(np.array([[-PLOT / 2, 0, 0], [PLOT / 2, 0, 0]]))
            dist *= (abs(p[0][1] - p[0][0]) / ss) / 120.0
        b = _to_im(_downsample(render(tm, cam, t), ss))
        kind = 'water: sea floor z %.0f, water plane z 0' % WATER_FLOOR if g.water else ('open space' if g.open_space else ('space body' if g.space else 'land'))
        if len(tm) > len(allm):
            kind += ', ROUGH ground relief %g drop %g' % (rough, drop)
        rows.append(('%s  (%s; ground average RGB %s)' % (g.name, kind, g.t['mean']), a, b))
    pad = 8
    w = 3 * pad + 1040
    h = 26 + len(rows) * (360 + 18 + pad)
    im = Image.new('RGB', (w, h), (30, 32, 36))
    dr = ImageDraw.Draw(im)
    tt = title or ', '.join(os.path.basename(m.path) for m in models)
    if rmods:
        tt += '   |   references: ' + ', '.join(m.label for m in rmods)
    dr.text((pad, 6), tt + '   |   left: oblique close-up, right: game zoom (plot about 120 px)', fill=(235, 235, 235))
    y = 26
    for label, a, b in rows:
        dr.text((pad, y), label, fill=(200, 200, 200))
        im.paste(a, (pad, y + 16))
        im.paste(b, (2 * pad + 520, y + 16))
        y += 360 + 18 + pad
    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    im.save(out_png)
    return out_png


def sheet(items, out_png, terrain='grassland', refs=(), title=None, ss=2, rough=None, drop=6.0):
    """items: list of (nif path, scale) or Model; writes a PNG with the three views (and the reference models in the
    neighbouring plots, if any). terrain: one terrain, or a list - the first is used for the three views and, when
    there are several, a contact sheet of all of them is written as <out>_terrains.png. rough = relief (e.g. 16):
    uneven ground 5 plots wide instead of the flat plane with the white plot square (see RoughGround)."""
    tl = _terrain_list(terrain)
    terrain = tl[0]
    models = [it if isinstance(it, Model) else Model(it[0], it[1]) for it in items]
    rmods = load_refs(list(refs)) if refs else []
    allm = models + rmods
    ext = _frame(allm, rmods)
    if len(tl) > 1:
        contact_sheet(models, os.path.splitext(out_png)[0] + '_terrains.png', tl, refs, title, rough=rough, drop=drop)
    title = (title or ', '.join(os.path.basename(m.path) for m in models)) + '   on %s' % Ground(terrain).name
    tm = with_rough(allm, terrain, rough, drop=drop)
    if len(tm) > len(allm):
        title += '   |   ' + tm[-1].label
    if ext is None:
        lo = np.min([s['v'].min(0) for m in allm for s in m.shapes], axis=0)
        hi = np.max([s['v'].max(0) for m in allm for s in m.shapes], axis=0)
        ext = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, max(hi[0] - lo[0], hi[1] - lo[1], PLOT * 1.6))
    vs = views(tm, terrain, ss, ext)
    pad = 8
    w = vs[0][1].width + vs[1][1].width + 3 * pad
    h = 26 + max(vs[0][1].height, vs[1][1].height) + vs[2][1].height + 22 * 2 + 3 * pad + 40
    im = Image.new('RGB', (w, h), (30, 32, 36))
    dr = ImageDraw.Draw(im)
    t = title or ', '.join(os.path.basename(m.path) for m in models)
    if rmods:
        t += '   |   references: ' + ', '.join(m.label for m in rmods) + ' (east / west plots)'
    dr.text((pad, 6), t, fill=(235, 235, 235))
    y = 26
    dr.text((pad, y), vs[0][0], fill=(200, 200, 200))
    dr.text((2 * pad + vs[0][1].width, y), vs[1][0], fill=(200, 200, 200))
    y += 16
    im.paste(vs[0][1], (pad, y))
    im.paste(vs[1][1], (2 * pad + vs[0][1].width, y))
    y += max(vs[0][1].height, vs[1][1].height) + pad
    dr.text((pad, y), vs[2][0], fill=(200, 200, 200))
    y += 16
    im.paste(vs[2][1], (pad, y))
    info = []
    for m in models:
        tris = sum(len(s['f']) for s in m.shapes)
        allv = np.vstack([s['v'] for s in m.shapes])
        info.append('%s: %d triangles, %d shapes; x %.0f..%.0f  y %.0f..%.0f  z %.0f..%.0f (plot = 180)' % (
            os.path.basename(m.path), tris, len(m.shapes), allv[:, 0].min(), allv[:, 0].max(), allv[:, 1].min(), allv[:, 1].max(), allv[:, 2].min(), allv[:, 2].max()))
        for s in m.shapes:
            pr = s['props']
            info.append('   %s: %d tris, texture %s, alpha %s, zflags 0x%X, draw mode %d' % (
                s['name'], len(s['f']), s['tex_name'], 'none' if pr['alpha_flags'] is None else '0x%04X thr %d' % (pr['alpha_flags'], pr['alpha_threshold']), pr['zflags'], pr['draw_mode']))
    tx = 2 * pad + vs[2][1].width
    for k, line in enumerate(info[:14]):
        dr.text((tx, y + 14 * k), line[:110], fill=(190, 190, 190))
    im = im.crop((0, 0, w, y + vs[2][1].height + pad))
    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    im.save(out_png)
    return out_png


def refs_sheet(out_png, terrain='grass'):
    """Every reference model on its own plot in a row, same camera: the scale check."""
    reg = json.load(open(os.path.join(HERE, 'ref', 'refs.json')))
    names = list(reg)
    models = []
    for i, nm in enumerate(names):
        r = reg[nm]
        models.append(Model(os.path.join(HERE, 'ref', r['nif']), r['scale'], ((i - (len(names) - 1) / 2) * PLOT, 0, 0), label=nm))
    ss = 2
    W, H = 1600, 420
    span = len(names) * PLOT
    cam = oblique(target=(0, 40, 30), dist=span * 0.66, pitch=30, W=W * ss, H=H * ss, fov=28)
    img = _to_im(_downsample(render(models, cam, terrain), ss))
    dr = ImageDraw.Draw(img)
    for i, m in enumerate(models):
        px, py, _ = cam.project(np.array([[(i - (len(names) - 1) / 2) * PLOT, -PLOT / 2 - 10, 0]]))
        allv = np.vstack([s['v'] for s in m.shapes])
        dr.text((px[0] / ss - 40, py[0] / ss + 4), '%s h=%.0f' % (m.label, allv[:, 2].max()), fill=(255, 255, 255))
    img.save(out_png)
    return out_png


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '--refs':
        print(refs_sheet(a[1] if len(a) > 1 else os.path.join(HERE, 'out', 'refs_scale.png')))
        sys.exit(0)
    if not a:
        print(__doc__)
        sys.exit(1)
    nif = a[0]
    out = a[1] if len(a) > 1 and not a[1].startswith('--') else os.path.splitext(nif)[0] + '_preview.png'
    scale, terrains, refs, rough, drop = 1.0, [], [], None, 6.0
    i = 1
    while i < len(a):
        if a[i] == '--scale':
            scale = float(a[i + 1]); i += 1
        elif a[i] == '--terrain':
            terrains.append(a[i + 1]); i += 1
        elif a[i] == '--ref':
            refs.append(a[i + 1]); i += 1
        elif a[i] == '--drop':                      # with --rough: ground this far below the origin (0 = inland)
            drop = float(a[i + 1]); i += 1
        elif a[i] == '--rough':                     # --rough [relief], default 16: uneven ground, no white square
            rough = 16.0
            if i + 1 < len(a) and not a[i + 1].startswith('--'):
                rough = float(a[i + 1]); i += 1
        i += 1
    print(sheet([(nif, scale)], out, terrains or ['grassland'], refs, rough=rough, drop=drop))
    if len(terrains) > 1:
        print(os.path.splitext(out)[0] + '_terrains.png')
