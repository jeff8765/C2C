# -*- coding: utf-8 -*-
"""Round 9 "Firmament", batch BR: helpers shared by the 14 open-space resource models (scenes/hz_bn_<name>.py).
NOT part of the kit; the kit's modules are not modified.

What these models are (BR_STAGE1.md 5, art_BR.tsv): they stand on EMPTY space plots - no terrain to blend into, the
game draws a black starfield there. So: no ground, no plate; every model floats free around the plot centre; bodies
centred at z ~45 like the live asteroids (z 31-70), Halley and Arrokoth (seen in the real game 2026-11-13,
bench/out/r6pic_nw4/shots/nw_halley_z08.png, nw_arrokoth_z18.png); "places" as small solid markers or craft plus
thin self-lit blended lines.

Lessons from earlier rounds that shape the helpers (art3d/README.md, memory note c2c-3d-model-pipeline):
* Blended, emissive cards DO read over the game's starfield (Halley's jets, coma and glow disc in the real frames).
* Crossed cards are seen edge-on as hard lines; a constant-width ribbon with a hard edge reads as a pipe. So every
  line here is ONE ribbon turned towards the game camera (pitch ~50 degrees, looking north: `facing_ribbon`), with a
  soft gaussian profile across and alpha fading to 0 at both ends (`strip_rgba`).
* An alpha mean below ~0.1 in a colour close to the ground is invisible: lines keep a bright core (alpha 0.7-0.9).
* Flat decals on space ground at z >= 2.5 (flat plots rise up to 2 units above the centre).
* Glow parts: kind 'blend' (no depth write), double-sided, emissive ~1 with ambient / diffuse low, so their colour
  is the texture's own whatever the game sun does. Bodies get a small emissive lift (0.08-0.15) so their night
  side does not vanish into black.
"""
import json
import math
import os
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
for p in (ART, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
import _m5_common as c5  # noqa: E402
import landmark  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402
import preview  # noqa: E402
import texkit as tk  # noqa: E402

OUT = os.path.join(ART, 'out')
LIVE = os.path.join(OUT, 'hz_r9_live')
PITCH = 50.0                                                     # the previewer's game-zoom pitch
VIEW = np.array([0.0, -math.cos(math.radians(PITCH)), math.sin(math.radians(PITCH))])   # model -> game camera
SUN = c5.SUN                                                     # towards the game's sun (ESE, 44 degrees up)
ANTISUN_FLAT = np.array([-SUN[0], -SUN[1], 0.0]) / math.hypot(SUN[0], SUN[1])           # west-north-west
CZ = 45.0                                                        # body centre height (art_BR.tsv rows)

GLOW = dict(kind='blend', double_sided=True, ambient=(0.12, 0.12, 0.12), diffuse=(0.12, 0.12, 0.12),
            emissive=(0.95, 0.95, 0.95))
HAZE = dict(kind='blend', double_sided=True, ambient=(0.3, 0.3, 0.3), diffuse=(0.3, 0.3, 0.3),
            emissive=(0.7, 0.7, 0.7))

# the 14 resources: terrain zone (BR notes), live improvement model + scale (BR's improvement art defines)
RES = {
    'geostationary_arc': ('orbit', 'starbase', 0.3, 'Geostationary Platform'),
    'lagrange_point': ('cislunar_space', 'starbase', 0.2, 'Lagrange Depot'),
    'minimoon': ('cislunar_space', 'coremine', 0.6, 'Capture Rig'),
    'graveyard_orbit': ('cislunar_space', 'starbase', 0.15, 'Salvage Tender'),
    'low_energy_corridor': ('outer_solar_system', 'lighthouse', 0.6, 'Corridor Beacon'),
    'extinct_comet': ('inner_solar_system', 'coremine', 0.8, 'Asteroid Processing Rig'),
    'carbonaceous_asteroid': ('inner_solar_system', 'coremine', 0.8, 'Asteroid Processing Rig'),
    'earth_trojan': ('inner_solar_system', 'coremine', 0.8, 'Asteroid Processing Rig'),
    'trojan_swarm': ('outer_solar_system', 'coremine', 1.0, 'Trojan Mining Station'),
    'centaur_planetoid': ('outer_solar_system', 'condenser', 0.15, 'Volatile Extraction Rig'),
    'jupiter_family_comet': ('outer_solar_system', 'condenser', 0.15, 'Volatile Extraction Rig'),
    'scattered_disc_object': ('transneptunian_space', 'condenser', 0.2, 'Ice Dwarf Station'),
    'gravitational_focus': ('transneptunian_space', 'soltown', 0.6, 'Focal Station'),
    'heliopause': ('transneptunian_space', 'lighthouse', 0.8, 'Heliopause Station'),
}
LIVE_NIF = {'starbase': 'starbase/Starbase.nif', 'coremine': 'coremine/coremine.nif',
            'condenser': 'condenser/condenser.nif', 'lighthouse': 'lighthouse/lighthouse.nif',
            'soltown': 'soltown/soltown.nif', 'oort': 'oort/asteroids_01_01.nif'}


# ================================================================================================ geometry
def _unitv(a):
    a = np.asarray(a, np.float64)
    return a / max(np.linalg.norm(a), 1e-12)


def facing_ribbon(path, widths, view=VIEW):
    """A ribbon along a 3D path that turns its face towards the game camera everywhere (side = tangent x view).
    uv: u across 0..1, v along 0..1 (by arc length). Normals = view (uniform look); front faces the camera."""
    path = np.asarray(path, np.float64)
    t = np.gradient(path, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-12)
    side = np.cross(t, view)
    ln = np.linalg.norm(side, axis=1, keepdims=True)
    side = np.where(ln > 1e-6, side / np.maximum(ln, 1e-12), np.array([1.0, 0.0, 0.0]))
    w = np.broadcast_to(np.asarray(widths, np.float64), (len(path),))
    m = c5.ribbon3d(path, w, side)
    m.n = np.tile(_unitv(view), (len(m.v), 1))
    fn = m.face_normals()
    if (fn @ view).mean() < 0:
        m.f = m.f[:, ::-1].copy()
    return m


def billboard(c, w, h, view=VIEW, spin=0.0):
    """A quad centred at c facing the camera; uv 0..1 (image top row along screen-up)."""
    ux = np.array([1.0, 0.0, 0.0])
    uy = _unitv(np.cross(view, ux))
    if spin:
        a = math.radians(spin)
        ux, uy = ux * math.cos(a) + uy * math.sin(a), -ux * math.sin(a) + uy * math.cos(a)
    m = c5.quad(c[0], c[1], c[2], w / 2.0, h / 2.0, ux, uy)
    m.n = np.tile(_unitv(view), (4, 1))
    return m


def flat_disc(r, z=2.5, seg=24, cx=0.0, cy=0.0, ry=None):
    """A soft decal on the space ground (z >= 2.5), uv 0..1 over its square."""
    m = mk.disc(1.0, seg, z)
    m.v[:, 0] = m.v[:, 0] * r + cx
    m.v[:, 1] = m.v[:, 1] * (r if ry is None else ry) + cy
    m.uv = np.stack([(m.v[:, 0] - cx) / (2 * r) + 0.5, 0.5 - (m.v[:, 1] - cy) / (2 * (r if ry is None else ry))], 1)
    return m


def ellipse_path(a, b, n=64, closed=True, start=0.0, stop=360.0):
    t = np.radians(np.linspace(start, stop, n + (1 if closed else 0)))
    return np.stack([a * np.cos(t), b * np.sin(t), np.zeros_like(t)], 1)


def rot_x(P, deg):
    a = math.radians(deg)
    R = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    return np.asarray(P) @ R.T


def rot_z(P, deg):
    a = math.radians(deg)
    R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    return np.asarray(P) @ R.T


def rot_y(P, deg):
    a = math.radians(deg)
    R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    return np.asarray(P) @ R.T


def transform(m, rot=None, t=(0.0, 0.0, 0.0)):
    """Rotate (3x3, column-vector convention) then translate a mesh in place."""
    if rot is not None:
        m.v = m.v @ np.asarray(rot).T
        if m.n is not None:
            m.n = m.n @ np.asarray(rot).T
    m.v = m.v + np.asarray(t, np.float64)
    return m


def R(rx=0.0, ry=0.0, rz=0.0):
    """Rotation matrix (column vectors): about x, then y, then z (degrees)."""
    ax, ay, az = (math.radians(x) for x in (rx, ry, rz))
    Rx = np.array([[1, 0, 0], [0, math.cos(ax), -math.sin(ax)], [0, math.sin(ax), math.cos(ax)]])
    Ry = np.array([[math.cos(ay), 0, math.sin(ay)], [0, 1, 0], [-math.sin(ay), 0, math.cos(ay)]])
    Rz = np.array([[math.cos(az), -math.sin(az), 0], [math.sin(az), math.cos(az), 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def rock(rx, ry, rz, seed, seg=32, rings=16, disp=0.12, scale=1 / 12.0, pits=5, pit_r=(0.18, 0.3), pit_d=0.08,
         lumps=0, lump_h=0.1):
    """A lumpy body: ellipsoid + fbm displacement (fraction of the mean radius) + round pits + gaussian lumps."""
    m = mk.ellipsoid(rx, ry, rz, seg=seg, rings=rings)
    rm = (rx + ry + rz) / 3.0
    m.smooth_normals()
    rng = np.random.RandomState(seed)
    for _ in range(lumps):
        c = m.v[rng.randint(len(m.v))].copy()
        d = np.linalg.norm(m.v - c, axis=1)
        r = rng.uniform(0.35, 0.6) * rm
        m.v += m.n * (lump_h * rm * np.clip(1 - (d / r) ** 2, 0, 1) ** 2)[:, None]
    m.smooth_normals()
    mk.displace(m, disp * rm, scale, octaves=4, seed=seed)
    for _ in range(pits):
        c = m.v[rng.randint(len(m.v))].copy()
        d = np.linalg.norm(m.v - c, axis=1)
        r = rng.uniform(*pit_r) * rm
        prof = -pit_d * rm * np.clip(1 - (d / r) ** 2, 0, 1) ** 1.5 + 0.25 * pit_d * rm * np.exp(-((d - r) / (0.15 * r)) ** 2)
        m.v += m.n * prof[:, None]
    return m.smooth_normals()


def pebble(r, seed, seg=8, rings=4, squash=(1.0, 0.8, 0.7), disp=0.18):
    """A tiny low-poly rock (for swarms, grains, boulders)."""
    m = mk.ellipsoid(r * squash[0], r * squash[1], r * squash[2], seg=seg, rings=rings)
    rng = np.random.RandomState(seed)
    m.v = m.v * (1 + disp * (rng.rand(len(m.v), 1) - 0.5) * 2)
    return m.smooth_normals()


def uv_into(m, rect, axis='z'):
    """Planar uvs of a small hard-surface piece squeezed into an atlas swatch rect = (u0, u1, v0, v1)."""
    mk.planar_uv(m, axis)
    return c5.atlas(m, *rect)


def uv_const(m, u, v):
    m.uv = np.tile([u, v], (len(m.v), 1)).astype(np.float64)
    return m


# ================================================================================================ textures
def strip_rgba(w, h, core_rgb, halo_rgb, core=0.10, halo=0.33, a_core=0.9, a_halo=0.28, fade=0.12, fade1=None,
               streak=0.0, seed=1):
    """Glow strip: u across (columns), v along (rows). A bright narrow core and a soft halo, alpha 0 at both ends
    (fade = fraction of the length) and at both sides."""
    yy, xx = (np.mgrid[0:h, 0:w] + 0.5)
    u = xx / w - 0.5
    v = yy / h
    ac = np.exp(-(u / core) ** 2)
    ah = np.exp(-(u / halo) ** 2)
    side = tk.smoothstep(0.5, 0.42, np.abs(u))
    f1 = fade if fade1 is None else fade1
    ends = tk.smoothstep(0.0, max(fade, 1e-3), v) * tk.smoothstep(1.0, 1.0 - max(f1, 1e-3), v)
    a = (a_core * ac + a_halo * ah) * side * ends
    if streak:
        a = a * (1 - streak + streak * c5.fbm2(u * 4, v * 9, 1.0, 3, seed) * 1.6)
    t = np.clip(ac * 1.2, 0, 1)
    col = c5.mix2(np.broadcast_to(tk.C(halo_rgb), a.shape + (3,)), np.broadcast_to(tk.C(core_rgb), a.shape + (3,)), t)
    return c5.rgba(col, np.clip(a, 0, 1))


def radial_rgba(size, inner_rgb, outer_rgb, a_max=0.35, power=2.0, ring=None, noise=0.0, seed=3):
    """Round soft glow, alpha a_max at the centre falling to 0 at the rim (ring=(r, width, alpha): a bright ring)."""
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5)
    u, v = xx / size * 2 - 1, yy / size * 2 - 1
    r = np.hypot(u, v)
    a = np.clip(1 - r, 0, 1) ** power * a_max
    if noise:
        a = a * (1 - noise + noise * 1.6 * c5.fbm2(u * 3, v * 3, 1.0, 3, seed))
    if ring is not None:
        rr, rw, ra = ring
        a = np.maximum(a, ra * np.exp(-((r - rr) / rw) ** 2))
    col = c5.mix2(np.broadcast_to(tk.C(outer_rgb), a.shape + (3,)), np.broadcast_to(tk.C(inner_rgb), a.shape + (3,)), np.clip(1 - r * 1.3, 0, 1))
    return c5.rgba(col, np.clip(a, 0, 1))


def swatch(size, rgb, var=0.06, seed=1, grid=None, grid_rgb=None, scale=0.15):
    """A solid colour patch with slight noise; grid = cells per side for solar-cell lines."""
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5)
    n = c5.fbm2(xx * scale, yy * scale, 1.0, 3, seed)
    col = np.broadcast_to(tk.C(rgb), (size, size, 3)) * (1 + var * 2 * (n - 0.5))[..., None]
    if grid:
        g = ((xx / size * grid) % 1.0 < 0.12) | ((yy / size * grid) % 1.0 < 0.12)
        col = np.where(g[..., None], np.broadcast_to(tk.C(grid_rgb or '#c0c4cc'), col.shape), col)
    return np.concatenate([np.clip(col, 0, 1), np.ones((size, size, 1))], -1)


def rock_shader(stops, seed=5, scale=1 / 10.0, fine=1 / 3.5, spots=(), spot_rgb='#d8d2c4', spot_r=3.0,
                rim_rgb=None, rim=0.0, patches=None):
    """Albedo for a body: fbm ramp + optional bright spots (list of points) + a tint on the night side (rim) +
    patches(P, N, n) -> (rgb, weight) callback."""
    def shader(S):
        P, N = S['P'], S['N']
        n = tk.fbm(P, scale, 4, seed)
        n2 = tk.fbm(P, fine, 3, seed + 1)
        col = tk.ramp(0.7 * n + 0.3 * n2, stops)
        if patches is not None:
            rgb, wgt = patches(P, N, n, n2)
            col = tk.mix(col, rgb, np.clip(wgt, 0, 1))
        for p in spots:
            d = np.linalg.norm(P - np.asarray(p), axis=1)
            col = tk.mix(col, tk.C(spot_rgb), 0.85 * np.exp(-(d / spot_r) ** 2))
        if rim_rgb is not None and rim > 0:
            night = np.clip(-(N @ SUN), 0, 1) ** 1.2
            col = tk.mix(col, tk.C(rim_rgb), rim * night)
        return col * (0.88 + 0.24 * (n2 - 0.5))[:, None]
    return shader


def bake_body(m, size, shader):
    mu = mk.box_unwrap(m, texels=size)
    img = tk.bake(mu, size, shader)
    mu.c = None
    return mu, img


def atlas_img(size, tiles):
    """tiles: list of (x0, y0, img) in pixels, placed into a transparent size x size RGBA image."""
    a = np.zeros((size, size, 4))
    for x0, y0, im in tiles:
        h, w = im.shape[:2]
        a[y0:y0 + h, x0:x0 + w] = im
    return a


def rect_of(size, x0, y0, w, h, inset=0.0):
    """uv rect (u0, u1, v0, v1) of a pixel tile, optionally inset by a few pixels."""
    return ((x0 + inset) / size, (x0 + w - inset) / size, (y0 + inset) / size, (y0 + h - inset) / size)


# ================================================================================================ finish
def finish(key, parts, textures, notes):
    """landmark.finish (writes nif + dds + previews + report, all re-read and verified), then notes.txt."""
    name = 'hz_bn_' + key
    terrain = RES[key][0]
    meshes = [p for p in parts]
    print(mk.budget([_P(p) for p in meshes]))
    d = landmark.finish(name, parts, textures, terrain=[terrain], refs=['asteroids'], meta={'fScale': 1.0})
    c5.write_notes(name, *notes)
    v = nifkit.verify(os.path.join(d, name + '.nif'))                 # raises on any problem
    print('verify: %s ok, %d blocks, %d triangles' % (name, v['blocks'], v['tris']))
    return d


class _P(object):
    def __init__(self, p):
        self.ntri, self.nvert = len(p.f), len(p.v)


# ================================================================================================ review renders
class StarGround(object):
    """A flat starfield 7 x 7 plots at z = 0 for the review sheets: the game draws open space as SpaceBlend +
    StarField detail = black with small bright stars (real frames bench/out/r6pic_nw4/shots/nw_halley_z08.png);
    the kit's previewer draws plain black. Faint plot lines like the previewer's."""

    def __init__(self, size=180 * 7, tex=2048, seed=7, density=0.010, lines=True):
        rng = np.random.RandomState(seed)
        img = np.zeros((tex, tex, 3), np.float32)
        n = int(tex * tex * density)
        ys, xs = rng.randint(0, tex, n), rng.randint(0, tex, n)
        b = rng.uniform(0.25, 0.85, n) ** 1.6
        tint = np.stack([np.ones(n), rng.uniform(0.8, 1.0, n), rng.uniform(0.75, 1.0, n)], 1)
        img[ys, xs] = (b[:, None] * tint).astype(np.float32)
        if lines:
            j = (np.arange(tex) + 0.5) / tex * size - size / 2
            on = (np.abs(((j - 90) % 180) - 90) > 89.0)
            img[on, :] = np.maximum(img[on, :], 0.07)
            img[:, on] = np.maximum(img[:, on], 0.07)
        rgba = np.concatenate([img, np.ones((tex, tex, 1), np.float32)], 2)
        levels = [rgba]
        while levels[-1].shape[0] > 1:
            a = levels[-1]
            levels.append(a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, 4).mean((1, 3)))
        h = size / 2
        v = np.array([[-h, -h, 0.4], [h, -h, 0.4], [h, h, 0.4], [-h, h, 0.4]], np.float64)
        uv = np.array([[0, 1], [1, 1], [1, 0], [0, 0]], np.float64)
        f = np.array([[0, 1, 2], [0, 2, 3]])
        k = 1.0 / (preview.AMBIENT + preview.SUN_DIFFUSE * preview.SUN[2])
        props = dict(textures={'base': ('stars', 3, 0)}, alpha_flags=None, alpha_threshold=0, zflags=0xF, zfunc=3,
                     draw_mode=0, vertex_mode=0,
                     material=dict(ambient=(k, k, k), diffuse=(k, k, k), specular=(0, 0, 0), emissive=(0, 0, 0), glossiness=10, alpha=1))
        self.path, self.label, self.skipped = 'stars', 'starfield', []
        self.shapes = [dict(name='stars', type='NiTriShape', v=v, n=np.tile([0, 0, 1.0], (4, 1)), uv=uv, c=None, f=f,
                            props=props, hidden=False, tex=levels, tex_name='(starfield)')]


def live_model(key, scale, offset=(0.0, 0.0, 0.0)):
    """A live improvement / feature model. The Starbase is a unit model whose colour map sits in the DETAIL slot
    (no base texture): the previewer would draw it white, so its Starbase_DIFF.dds is put in."""
    p = os.path.join(LIVE, LIVE_NIF[key])
    m = preview.Model(p, scale, offset, label='%s x%g' % (key, scale))
    if key == 'starbase':
        for s in m.shapes:
            s['tex'] = preview._texture(p, 'Starbase_DIFF.dds')
            s['tex_name'] = 'Starbase_DIFF.dds (detail slot)'
            s['props'] = dict(s['props'], alpha_flags=None)
    return m


def ref_model(name, offset=(0.0, 0.0, 0.0)):
    reg = json.load(open(os.path.join(ART, 'ref', 'refs.json')))
    r = reg[name]
    return preview.Model(os.path.join(ART, 'ref', r['nif']), r['scale'], offset, label=name)


def res_model(key, offset=(0.0, 0.0, 0.0)):
    name = 'hz_bn_' + key
    return preview.Model(os.path.join(OUT, name, name + '.nif'), 1.0, offset, label=key)


def game_cam(target=(0.0, 0.0, 0.0), W=640, H=420, plot_px=120.0, ss=2, pitch=PITCH):
    dist = 1700.0
    for _ in range(3):
        cam = preview.oblique(target=target, dist=dist, pitch=pitch, W=W * ss, H=H * ss, fov=40)
        pr = cam.project(np.array([[target[0] - 90, target[1], target[2]], [target[0] + 90, target[1], target[2]]]))
        width = abs(pr[0][1] - pr[0][0]) / ss
        dist *= width / plot_px
    return cam


def render_im(models, cam, ss=2, terrain='outer_solar_system'):
    img = preview.render(models, cam, terrain, grid=False)
    return preview._to_im(preview._downsample(img, ss))
