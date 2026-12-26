# -*- coding: utf-8 -*-
"""Private helpers of round-7 modeller B (map resources cork oak, yerba mate, betel). Not part of the kit.

* tag(mesh, kind, a, b, two_sided)  - material tag in the vertex colour (R = kind, G/B = free per-part values,
                                       A = 0.5 for parts that go into the double-sided part); stripped before export
* blob(...)                         - displaced low-poly ellipsoid (foliage clumps)
* column_profile(...)               - a solid of revolution through (z, r) rows (shrubs, nut bunches)
* curved_slab(...)                  - a thick curved shell (a slab of stripped bark)
* ribbon(...)                       - a flat strip along a 3D path (fronds, leaves), single sheet
* build(name, meshes, shader, ...)  - ONE 256 atlas for the opaque and the double-sided parts, baked, optional blended
                                       decal with its own small DXT5, landmark.finish
* review(name, terrains, hills)     - rough-ground checks (drop 0 / 6 / 12, hill relief) and a game-zoom sheet next to
                                       live resource models (coconut, mushrooms) on every terrain
* stage(name)                       - verify, copy nif + dds to staging\\TR, verify the copies
"""
import math
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
HZ = os.path.dirname(ART)
sys.path.insert(0, ART)
sys.path.insert(0, HERE)
import landmark  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402
import preview  # noqa: E402
import texkit as tk  # noqa: E402
from _m3_common import tube, limb  # noqa: E402,F401

OUT = os.path.join(ART, 'out')
STAGE = os.path.join(HZ, 'staging', 'TR', 'Assets', 'art', 'Terrain', 'Horizons')
LIVE = os.path.join(HZ, 'content', 'r7', 'bonus_probe', 'models')
PRECEDENTS = [(os.path.join(LIVE, 'art__terrain__resources__coconut', 'coconut.nif'), 1.0, 'coconut (live)'),
              (os.path.join(LIVE, 'art__terrain__resources__162)mushrooms', 'mushrooms.nif'), 0.6, 'mushrooms (live)')]


# ================================================================================================ geometry
def tag(m, kind, a=0.0, b=0.0, two_sided=False):
    return m.colors((kind, a, b, 0.5 if two_sided else 1.0))


def blob(rx, ry, rz, c, seed, amt=0.22, scale=1 / 6.0, seg=10, rings=6):
    e = mk.ellipsoid(rx, ry, rz, seg=seg, rings=rings)
    e = mk.displace(e, amt * min(rx, ry, rz), scale, 2, seed=seed)
    e.translate(*c)
    return e


def column_profile(rows, seg=10, cx=0.0, cy=0.0, top=True, wobble=0.0, seed=0):
    """Solid of revolution through rows [(z, r), ...] from bottom to top, closed with an apex at the top (open at the
    bottom: it stands in the ground). wobble: radial noise (fraction)."""
    rng = np.random.default_rng(seed)
    th = 2 * np.pi * np.arange(seg) / seg
    ph = rng.uniform(0, 2 * np.pi, 3)
    V = []
    for k, (z, r) in enumerate(rows):
        w = 1 + wobble * (0.5 * np.sin(2 * th + ph[0] + k) + 0.35 * np.sin(3 * th + ph[1] - k) + 0.15 * np.sin(5 * th + ph[2]))
        V.append(np.stack([cx + r * w * np.cos(th), cy + r * w * np.sin(th), np.full(seg, z)], 1))
    K = len(rows)
    f = []
    for k in range(K - 1):
        for j in range(seg):
            a, b = k * seg + j, k * seg + (j + 1) % seg
            f += [(a, b, b + seg), (a, b + seg, a + seg)]
    V = np.vstack(V)
    if top:
        apex = len(V)
        V = np.vstack([V, [[cx, cy, rows[-1][0] + 0.15 * rows[-1][1]]]])
        for j in range(seg):
            f.append(((K - 1) * seg + j, (K - 1) * seg + (j + 1) % seg, apex))
    return mk.Mesh(V, f).smooth_normals()


def curved_slab(width, height, thick, curve, kind, seg=6, rows=3):
    """A curved shell standing on z = 0 up to `height`, convex toward -y (the bark's outside faces -y), arc chord =
    width, sagitta = curve, closed (outer, inner, edges, top and bottom). Vertex colour channel B: 1 = outside face
    (grey bark), 0 = inside / cut faces (rust)."""
    xs = np.linspace(-width / 2, width / 2, seg + 1)
    sag = curve * (1 - (2 * xs / width) ** 2)
    zs = np.linspace(0, height, rows + 1)
    outer = [(x, -s, z) for z in zs for x, s in zip(xs, sag)]
    inner = [(x, -s + thick, z) for z in zs for x, s in zip(xs, sag)]
    n = seg + 1
    V = np.array(outer + inner, np.float64)
    o, i = 0, len(outer)
    f = []
    for r in range(rows):
        for j in range(seg):
            a, b, c, d = r * n + j, r * n + j + 1, (r + 1) * n + j + 1, (r + 1) * n + j
            f += [(o + a, o + b, o + c), (o + a, o + c, o + d)]           # outer, facing -y
            f += [(i + a, i + c, i + b), (i + a, i + d, i + c)]           # inner, facing +y
    for j in range(seg):                                                   # top and bottom rims
        a, b = rows * n + j, rows * n + j + 1
        f += [(o + a, o + b, i + b), (o + a, i + b, i + a)]
        a, b = j, j + 1
        f += [(o + a, i + b, o + b), (o + a, i + a, i + b)]
    for r in range(rows):                                                  # side edges
        a, d = r * n, (r + 1) * n
        f += [(o + a, o + d, i + d), (o + a, i + d, i + a)]
        a, d = r * n + seg, (r + 1) * n + seg
        f += [(o + a, i + d, o + d), (o + a, i + a, i + d)]
    m = mk.Mesh(V, f)
    mk.orient_outward(m)                       # the windings above are outward already; this only guards it
    c = np.zeros((len(V), 4))
    c[:, 0] = kind
    c[:i, 2] = 1.0
    c[:, 3] = 1.0
    m.c = c
    return m.crease_normals(40)


def ribbon(path, widths, up=None, twist=None):
    """A single-sheet strip along a 3D path (K,3) with half-widths (K,): the strip lies across `up` x tangent, i.e.
    flat when up = (0, 0, 1). UV: u across (0..1), v along (0..1). Wind it so its normal points up-ish."""
    P = np.asarray(path, np.float64)
    W = np.asarray(widths, np.float64)
    K = len(P)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    up = np.array([0.0, 0.0, 1.0]) if up is None else np.asarray(up, np.float64)
    V, UV = [], []
    for k in range(K):
        s = np.cross(T[k], up)
        if np.linalg.norm(s) < 1e-6:
            s = np.cross(T[k], [1.0, 0.0, 0.0])
        s /= np.linalg.norm(s)
        if twist is not None:
            nrm = np.cross(s, T[k])
            s = s * math.cos(twist[k]) + nrm * math.sin(twist[k])
        V += [P[k] - s * W[k], P[k] + s * W[k]]
        t = k / (K - 1.0)
        UV += [(0.0, t), (1.0, t)]
    f = []
    for k in range(K - 1):
        a = 2 * k
        f += [(a, a + 1, a + 3), (a, a + 3, a + 2)]
    m = mk.Mesh(np.array(V), f, uv=np.array(UV))
    if m.face_normals()[:, 2].mean() < 0:
        m.f = m.f[:, ::-1].copy()
    return m.smooth_normals()


def split(m, face_mask):
    f = m.f[face_mask]
    used = np.unique(f)
    remap = -np.ones(len(m.v), np.int64)
    remap[used] = np.arange(len(used))
    return mk.Mesh(m.v[used], remap[f], None if m.uv is None else m.uv[used], None if m.n is None else m.n[used],
                   None if m.c is None else m.c[used])


# ================================================================================================ build
def build(name, meshes, shader, terrains, decal=None, texels=256, notes='', probe_filter=None):
    """meshes: tagged meshes (tag()). shader(S, probe) -> rgb. decal: (mesh, rgba image) for a 'blend' part.
    probe_filter(C) -> bool per vertex: which vertices build the height probe (default all)."""
    m = mk.merge(meshes)
    m = mk.box_unwrap(m, texels=texels, pad_px=3)
    if probe_filter is not None:
        keep = probe_filter(m.c)
        pm = split(m, keep[m.f].all(1))
    else:
        pm = m
    probe = tk.HeightProbe(pm, res=256)
    img = tk.bake(m, texels, lambda S: shader(S, probe), ss=2)
    two = m.c[m.f[:, 0], 3] < 0.75
    parts = []
    one = split(m, ~two)
    one.c = None
    parts.append(nifkit.Part('plant', one, name + '.dds', kind='opaque'))
    if two.any():
        ds = split(m, two)
        ds.c = None
        parts.append(nifkit.Part('leaves', ds, name + '.dds', kind='opaque', double_sided=True))
    textures = {name + '.dds': (img[..., :3], 'dxt1')}
    if decal is not None:
        dm, dimg = decal
        dm.c = None
        parts.append(nifkit.Part('ground', dm, name + '_ground.dds', kind='blend'))
        textures[name + '_ground.dds'] = (dimg, 'dxt5')
    print(mk.budget([mk.Mesh(p.v, p.f) for p in parts]),
          '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    return landmark.finish(name, parts, textures, terrain=terrains, refs=(), notes=notes)


def decal_disc(radius, z=3.0, seg=28, rings=4, seed=0, cx=0.0, cy=0.0, rx=1.0, ry=1.0):
    """A flat round sheet for a blended ground decal (planar uv over its own square extent)."""
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    V = [np.array([[cx, cy, z]])]
    for k in range(1, rings + 1):
        t = k / rings
        V.append(np.stack([cx + radius * rx * t * np.cos(a), cy + radius * ry * t * np.sin(a), np.full(seg, z)], 1))
    V = np.vstack(V)
    f = [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)]
    for k in range(1, rings):
        b0, b1 = 1 + (k - 1) * seg, 1 + k * seg
        for j in range(seg):
            jn = (j + 1) % seg
            f += [(b0 + j, b1 + j, b1 + jn), (b0 + j, b1 + jn, b0 + jn)]
    m = mk.Mesh(V, f, n=np.tile([0.0, 0.0, 1.0], (len(V), 1)))
    R = radius * max(rx, ry)
    mk.planar_uv(m, extent=(cx - R, cx + R, cy - R, cy + R))
    return m


# ================================================================================================ review
def _zoom_crop(models, terrain, rough=None, drop=6.0, ss=2, crop=(360, 220), up=2):
    tm = preview.with_rough(models, terrain, rough, drop=drop)
    cam = None
    dist = 1700.0
    for _ in range(3):
        cam = preview.oblique(target=(0, 0, 0), dist=dist, pitch=50, W=640 * ss, H=420 * ss, fov=40)
        p = cam.project(np.array([[-preview.PLOT / 2, 0, 0], [preview.PLOT / 2, 0, 0]]))
        dist *= (abs(p[0][1] - p[0][0]) / ss) / 120.0
    img = preview._to_im(preview._downsample(preview.render(tm, cam, terrain), ss))
    cx, cy = img.width // 2, img.height // 2
    w, h = crop
    im = img.crop((cx - w // 2, cy - h // 2 - 15, cx + w // 2, cy + h // 2 - 15))
    return im.resize((w * up, h * up), Image.NEAREST)


def review(name, terrains, hills=True):
    """Writes out/<name>/review/: rough_drop{0,6,12}.png (+ rough_hill.png) on the first terrain, and zoom.png:
    game-zoom crops (x2) on every terrain with live coconut (west) and mushrooms (east) as neighbours."""
    d = os.path.join(OUT, name)
    rd = os.path.join(d, 'review')
    os.makedirs(rd, exist_ok=True)
    nif = os.path.join(d, name + '.nif')
    t0 = terrains[0]
    outs = []
    for drop in (0, 6, 12):
        outs.append(preview.sheet([(nif, 1.0)], os.path.join(rd, 'rough_drop%d.png' % drop), t0, (), rough=16, drop=drop,
                                  title='%s rough drop %d' % (name, drop)))
    if hills:
        outs.append(preview.sheet([(nif, 1.0)], os.path.join(rd, 'rough_hill.png'), t0, (), rough=32, drop=12,
                                  title='%s hill-like relief 32, drop 12' % name))
    me = preview.Model(nif, 1.0)
    neigh = [preview.Model(p, s, (dx, 0, 0), label=l) for (p, s, l), dx in zip(PRECEDENTS, (-180.0, 180.0))]
    tiles = []
    for t in terrains:
        tiles.append((t, _zoom_crop([me] + neigh, t)))
    tiles.append((t0 + ' rough drop 12', _zoom_crop([me] + neigh, t0, rough=16, drop=12)))
    W = tiles[0][1].width
    H = tiles[0][1].height
    cols = 2
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (W + 8) + 8, rows * (H + 24) + 8), (30, 32, 36))
    dr = ImageDraw.Draw(sheet)
    for k, (t, im) in enumerate(tiles):
        x, y = 8 + (k % cols) * (W + 8), 8 + (k // cols) * (H + 24)
        dr.text((x, y), '%s - game zoom x2; west: coconut, east: mushrooms (live)' % t, fill=(220, 220, 220))
        sheet.paste(im, (x, y + 16))
    z = os.path.join(rd, 'zoom.png')
    sheet.save(z)
    outs.append(z)
    print('\n'.join(outs))
    return outs


# ================================================================================================ stage
def stage(name):
    d = os.path.join(OUT, name)
    files = [name + '.nif'] + sorted(f for f in os.listdir(d) if f.endswith('.dds') and not f.endswith('_button.dds'))
    rep = []
    for f in files:
        p = os.path.join(d, f)
        if f.endswith('.nif'):
            r = nifkit.verify(p)
        else:
            r = tk.verify_dds(p)
        rep.append('source %s: %s' % (f, _ok(r)))
    dst = os.path.join(STAGE, name)
    os.makedirs(dst, exist_ok=True)
    for f in files:
        shutil.copyfile(os.path.join(d, f), os.path.join(dst, f))
    for f in files:
        p = os.path.join(dst, f)
        r = nifkit.verify(p) if f.endswith('.nif') else tk.verify_dds(p)
        same = open(p, 'rb').read() == open(os.path.join(d, f), 'rb').read()
        rep.append('staged %s: %s, identical bytes %s' % (f, _ok(r), same))
    print('\n'.join(rep))
    return rep


def _ok(r):
    if isinstance(r, dict):
        prob = r.get('problems')
        if prob:
            return 'PROBLEMS %s' % prob
        return 'ok ' + ', '.join('%s=%s' % (k, v) for k, v in r.items() if k in ('tris', 'verts', 'mips', 'bytes', 'w', 'h', 'fmt', 'blocks'))
    return str(r)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'review':
        review(sys.argv[2], sys.argv[3].split(','), hills=True)
    elif cmd == 'stage':
        stage(sys.argv[2])
