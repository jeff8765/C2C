# -*- coding: utf-8 -*-
"""animal_v2 - better bodies for the re-skinned animals of round 8 (December 2026).

The first version copied an animal of the game and painted it over: the sperm whale was a grey humpback, the dodo a grey
turkey, the stork a white flamingo.  Two ways to give them their own shape:

  * animated models (skin + skeleton): the VERTICES are moved in place by a function of the position, warp_nif().  Number and
    order of the vertices, triangles, texture coordinates, bone weights and the animations stay, so every movement still works.
    The file is changed only in the vertex, normal and bounding sphere bytes of the shapes that were warped (checked).
  * static models (one rigid shape, no animation): a new body from statue.Solid, unwrapped (meshkit.box_unwrap) and painted by
    position (texkit.bake), written with nifkit under the old file name.

Scenes: scenes_v2/hz_an_<key>.py -> out_v2/hz_an_<key>/ (the files of Assets/art/Units/Horizons/Animals/<key>), installed by
install_v2.py like every other model of the second version.
"""
import io
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [p for p in (HERE, os.path.join(HERE, 'scenes')) if p not in sys.path]
import _r8_gfx_animals_common as C   # noqa: E402
import glview                        # noqa: E402
import meshkit as mk                 # noqa: E402
import nifkit                        # noqa: E402
import sculpt as sc                  # noqa: E402
import texkit as tk                  # noqa: E402

DEV = os.path.dirname(HERE)
OUT = os.path.join(HERE, 'out_v2')
UNITS = os.path.join(os.path.dirname(DEV), 'Assets', 'art', 'Units', 'Horizons', 'Animals')
V1 = os.path.join(HERE, 'v1_art')


def first(key, f):
    """A file of the first version (kept by install_v2.py after the first install, otherwise the one in the game)."""
    p = os.path.join(V1, 'hz_an_' + key, 'live', f)
    return p if os.path.exists(p) else os.path.join(UNITS, key, f)


# ================================================================================================ vertices of a finished file
def raw_shapes(path):
    """[dict(name, n, off_v, off_n, off_b, v, f)] - byte offsets of vertices, normals, bounding sphere of every triangle shape"""
    from pyffi.formats.nif import NifFormat as N
    raw = open(path, 'rb').read()
    d = C.read_nif(path)
    out = []
    for b in d.blocks:
        if not isinstance(b, (N.NiTriShape, N.NiTriStrips)) or b.data is None:
            continue
        q = b.data
        v = np.array([[p.x, p.y, p.z] for p in q.vertices], np.float32)
        n = np.array([[p.x, p.y, p.z] for p in q.normals], np.float32)
        bv, bn = v.astype('<f4').tobytes(), n.astype('<f4').tobytes()
        a = raw.find(bv)
        if a < 0 or raw.find(bv, a + 1) >= 0:                     # not found or not unique: not a shape we could change
            continue
        assert raw[a + len(bv) + 2] == 1 and raw[a + len(bv) + 3:a + len(bv) + 3 + len(bn)] == bn, (path, b.name, 'normals are elsewhere')
        e = a + len(bv) + 3 + len(bn)
        if raw[a + len(bv) + 1] & 0x10:                           # tangents and binormals follow
            e += 2 * len(bn)
        cr = struct.unpack('<4f', raw[e:e + 16])
        assert abs(cr[3] - q.radius) < 1e-5 and abs(cr[0] - q.center.x) < 1e-5, (path, b.name, 'bounding sphere is elsewhere')
        f = np.array(q.get_triangles(), np.int64)
        out.append(dict(name=b.name.decode('latin1'), n=len(v), off_v=a, off_n=a + len(bv) + 3, off_b=e, v=v.astype(float), f=f, normals=n.astype(float)))
    return raw, out


def smooth_normals(v, f, old=None, crease=None):
    """area-weighted normals; vertices at the same place (cuts of the texture map) share one"""
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    key = np.unique(np.round(v, 4), axis=0, return_inverse=True)[1].ravel()
    acc = np.zeros((key.max() + 1, 3))
    for i in range(3):
        np.add.at(acc, key[f[:, i]], fn)
    n = acc[key]
    ln = np.linalg.norm(n, axis=1, keepdims=True)
    n = np.where(ln > 1e-12, n / np.maximum(ln, 1e-12), [0, 0, 1.0] if old is None else old)
    if old is not None and (n * old).sum(1).mean() < 0:           # strips can run the other way round
        n = -n
    return n


def warp_nif(src, dst, fn, names):
    """Copy the model src to dst with the vertices of the shapes `names` moved: v' = fn(v, f)."""
    raw, sh = raw_shapes(src)
    b = bytearray(raw)
    done, spans = [], []
    for s in sh:
        if s['name'] not in names:
            continue
        v = np.asarray(fn(s['v'].copy(), s['f']), np.float64)
        assert v.shape == s['v'].shape and np.isfinite(v).all()
        n = smooth_normals(v, s['f'], s['normals'])
        c = (v.min(0) + v.max(0)) / 2
        r = float(np.linalg.norm(v - c, axis=1).max()) * 1.001
        b[s['off_v']:s['off_v'] + 12 * s['n']] = v.astype('<f4').tobytes()
        b[s['off_n']:s['off_n'] + 12 * s['n']] = n.astype('<f4').tobytes()
        b[s['off_b']:s['off_b'] + 16] = struct.pack('<4f', *c, r)
        spans += [(s['off_v'], 12 * s['n']), (s['off_n'], 12 * s['n']), (s['off_b'], 16)]
        done.append(s['name'])
    assert sorted(set(done)) == sorted(set(names)), (done, names)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, 'wb').write(bytes(b))
    # proof: only those bytes differ, and the file reads back with the same numbers
    a = np.frombuffer(raw, np.uint8).copy()
    q = np.frombuffer(open(dst, 'rb').read(), np.uint8).copy()
    assert len(a) == len(q)
    for o, k in spans:
        a[o:o + k] = q[o:o + k] = 0
    assert (a == q).all()
    _, back = raw_shapes(dst)
    assert [(s['name'], s['n'], len(s['f'])) for s in back] == [(s['name'], s['n'], len(s['f'])) for s in sh]
    return '%s: %s moved, %d bytes, the rest unchanged' % (os.path.basename(dst), ', '.join(done), len(raw))


# ================================================================================================ new bodies for static models
def tube(path, radii, col='#ffffff', seg=8, flat=1.0, tag=1.0, up=(0, 0, 1.0)):
    """A bent limb with a round (flat < 1: flattened) section; radii one number per point. Colour and tag go to the vertex colour."""
    p = np.asarray(path, float)
    n = len(p)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    a = np.cross(t, np.asarray(up, float))
    bad = np.linalg.norm(a, axis=1) < 0.05
    a[bad] = np.cross(t[bad], [0, 1.0, 0])
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b = np.cross(a, t)
    q = np.arange(seg) * 2 * np.pi / seg
    r = np.asarray(radii, float)[:, None, None]
    d = np.cos(q)[None, :, None] * a[:, None] + np.sin(q)[None, :, None] * b[:, None] * flat
    v = np.concatenate([(p[:, None] + r * d).reshape(-1, 3), p[:1] - t[:1] * radii[0] * 0.5, p[-1:] + t[-1:] * radii[-1] * 0.5])
    f = []
    for i in range(n - 1):
        for j in range(seg):
            k = (j + 1) % seg
            f += [(i * seg + j, i * seg + k, (i + 1) * seg + k), (i * seg + j, (i + 1) * seg + k, (i + 1) * seg + j)]
    for j in range(seg):
        k = (j + 1) % seg
        f += [(n * seg, k, j), (n * seg + 1, (n - 1) * seg + j, (n - 1) * seg + k)]
    m = mk.orient_outward(mk.Mesh(v, f)).smooth_normals()
    return m.colors(tuple(np.asarray(sc.C(col), float)) + (tag,))


def sheet(grid, c=None, tag=1.0, both=True):
    """A thin surface (n, m, 3), drawn from both sides; c = (n, m, 3) colours or paint coordinates for the vertex colour."""
    g = np.asarray(grid, float)
    n, m = g.shape[:2]
    i, j = np.mgrid[0:n - 1, 0:m - 1]
    a, b, d, e = (i * m + j).ravel(), (i * m + j + 1).ravel(), ((i + 1) * m + j + 1).ravel(), ((i + 1) * m + j).ravel()
    f = np.concatenate([np.stack([a, b, d], 1), np.stack([a, d, e], 1)])
    v = g.reshape(-1, 3)
    ok = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) > 1e-7
    col = np.concatenate([(np.ones((n * m, 3)) if c is None else np.asarray(c, float).reshape(-1, 3)), np.full((n * m, 1), float(tag))], 1)
    top = mk.Mesh(v, f[ok], c=col).smooth_normals()
    if top.n[:, 2].mean() < 0:
        top.flip()
    return mk.merge([top, top.copy().flip()]) if both else top


def finish(meshes, texels, shader, ss=2):
    """One skin: unwrapped atlas, texture painted by shader(P, N, C) (C = vertex colours, 4th channel = tag) -> (mesh, image)"""
    m = mk.box_unwrap(mk.merge(meshes), texels=texels, pad_px=4)
    img = tk.bake(m, texels, lambda s: shader(s['P'], s['N'], s['C']), ss=ss, pad=10)
    m.c = None
    return m, img


def rebuild(src, dst, mesh, texture, emissive=(0.07, 0.067, 0.062)):
    """The static model src with a new body: the root node stays, its shapes give way to one new shape."""
    from pyffi.formats.nif import NifFormat as N
    d = C.read_nif(src)
    assert len(d.roots) == 1
    root = d.roots[0]
    vis = [c for c in root.children if c is not None and isinstance(c, (N.NiTriStrips, N.NiTriShape)) and not c.flags & 1]
    assert len(vis) == 1 and vis[0].skin_instance is None and not any(b.controller for b in vis + [root])
    part = nifkit.Part('body', mesh, texture, emissive=emissive)
    nifkit._check_part(part)
    sh = nifkit._shape(part)
    sh.flags = vis[0].flags
    root.num_children = 1
    root.children.update_size()
    root.children[0] = sh
    raw = nifkit.to_bytes(d)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, 'wb').write(raw)
    assert nifkit.to_bytes(nifkit._read_data(dst)) == raw, 'does not read back the same'
    lo, hi = mesh.v.min(0), mesh.v.max(0)
    return '%s: %d tris, %d verts, x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % ((os.path.basename(dst), len(mesh.f), len(mesh.v)) + tuple(np.stack([lo, hi], 1).ravel()))


# ================================================================================================ painting
def paint(nif, exclude, size, fn, ss=2):
    """Texture (size x size) of a model by position: fn(P, N, A) -> (H, W, 3) or (H, W, 4) in 0..1; A = the atlas of the kit"""
    sh = [s for s in C.donor_shapes(nif) if s['name'] not in exclude]
    A = C.texel_atlas(sh, (size, size), ss=ss)
    img = np.asarray(fn(A['P'], A['N'], A), np.float64)
    cov = A['cov'] > 0
    if img.shape[2] == 3:
        img = np.concatenate([img, np.ones(img.shape[:2] + (1,))], -1)
    return np.clip(C.bleed(img, cov, max(6, size // 32)), 0, 1)


def streaks(P, along, across, seed, octaves=3):
    """noise drawn out along one axis: P / (across, along, across)"""
    return C.fbm3(P / np.array([across, along, across]), 1.0, octaves, seed)


def _hash2(i, j, seed):
    h = np.sin(i * 127.1 + j * 311.7 + seed * 74.7) * 43758.5453
    return h - np.floor(h)


def locks(across, along, width, length, seed=1):
    """Shaggy wool: rows of pointed locks that hang over the row below.  across / along = coordinates on the skin (along = down the
    hair).  -> (light 0..1: dark at the root and in the gaps, bright at the tip; one random number 0..1 per lock)"""
    best, rid = np.zeros_like(across), np.zeros_like(across)
    done = np.zeros(across.shape, bool)
    shade = np.ones_like(across)
    s = along / length
    for up in (1, 0):                                               # the upper row lies on top
        j = np.floor(s) - up
        a = across / width + 0.5 * (j % 2) + 0.35 * _hash2(j, 0 * j, seed)
        i = np.floor(a)
        r = _hash2(i, j, seed + 3)
        u = a - i - 0.5 + 0.16 * (r - 0.5)
        reach = 1.35 + 0.50 * _hash2(i, j, seed + 9)                # length of this lock in rows
        v = np.clip((s - j) / reach, 0, 1)
        u = u + 0.10 * np.sin(v * 4 + r * 6.3)                      # a slight wave
        hw = 0.56 * np.clip(1 - np.maximum(v - 0.40, 0) / 0.60, 0, 1) ** 0.75
        ins = np.abs(u) < hw
        if up == 0:
            ins = np.ones_like(done)
        e = np.clip(np.abs(u) / np.maximum(hw, 1e-3), 0, 1)
        lit = (0.30 + 0.70 * v ** 0.8) * (1 - 0.45 * e ** 3) * (0.86 + 0.28 * r)
        m = ins & ~done
        best = np.where(m, lit * shade, best)
        rid = np.where(m, r, rid)
        shade = np.where(np.abs(u) < hw * 1.35 + 0.05, 0.70, 1.0)   # shadow of the upper lock on the lower one
        done |= ins
    return np.clip(best, 0, 1.15), rid


def dents(P, cell, r, seed):
    """round marks: 1 in the middle of a cell, 0 outside the radius r (parts of a cell)"""
    d = C.worley3(P, cell, seed)
    d = d[0] if isinstance(d, tuple) else d
    return np.clip(1 - d / (r * cell), 0, 1)


# ================================================================================================ pictures
def pictures(items, out, terrain, scale, views=((0, 25), (90, 12), (45, 35), (20, 62)), cell=(560, 400), plot=None, lift=0.0, names=None):
    """items: [(nif, label)]: one row per model, one column per (yaw, pitch), last column at the default zoom of the game"""
    from PIL import Image, ImageDraw
    V = glview.View()
    W, H = cell
    im = Image.new('RGB', ((W + 6) * len(views), (H + 20) * len(items)), (20, 22, 26))
    d = ImageDraw.Draw(im)
    for r, (nif, lab) in enumerate(items):
        sh = [s for s in V.model(nif, scale, (0, 0, lift)) if names is None or s['name'] in names]
        lo, hi = np.min([s['lo'] for s in sh], 0), np.max([s['hi'] for s in sh], 0)
        span = float(np.linalg.norm(hi - lo))
        px = plot or 180.0 * 0.86 * W / span
        for c, (yaw, pitch) in enumerate(views):
            g = V.draw(sh, terrain, W, H, px, pitch=pitch, yaw=yaw, target=tuple((lo + hi) / 2), drop=0.0, relief=4.0)
            im.paste(g, (c * (W + 6), r * (H + 20) + 16))
        iw, ih = 190, 140
        g = V.draw(sh, terrain, iw, ih, 118, pitch=50, yaw=45, target=tuple((lo + hi) / 2), drop=0.0, relief=4.0)
        im.paste(g, (im.size[0] - iw - 8, r * (H + 20) + 16 + H - ih))
        d.text((4, r * (H + 20) + 2), '%s: %d tris, %.0f x %.0f x %.0f units' % (lab, sum(s['tris'] for s in sh), *(hi - lo)), fill=(235, 235, 235))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    im.save(out)
    print(out, im.size)


# ================================================================================================ files
def save_textures(key, textures):
    """textures: {file: (image 0..1, fmt)}"""
    d = os.path.join(OUT, 'hz_an_' + key)
    os.makedirs(d, exist_ok=True)
    rep = []
    for fn, (img, fmt) in textures.items():
        r = tk.save(img, os.path.join(d, fn), fmt)
        v = tk.verify_dds(os.path.join(d, fn), min_rgb=24.0)
        rep.append('%s %d %s %.0f dB' % (fn, r['w'], fmt, v['psnr_rgb']))
    return '; '.join(rep)


def check(folder):
    """For install_v2.py: every model of the folder reads, its textures lie beside it, the textures decode."""
    tris = 0
    for f in sorted(os.listdir(folder)):
        p = os.path.join(folder, f)
        if f.lower().endswith('.nif'):
            m = nifkit.load(p)
            for s in m['shapes']:
                assert np.isfinite(s['v']).all() and (not len(s['f']) or s['f'].max() < len(s['v'])), (f, s['name'])
                if s.get('hidden'):
                    continue
                tris += len(s['f'])
                nm = s['props']['textures'].get('base', (None,))[0]
                if nm:
                    assert nifkit.find_texture(p, nm) or nm.lower() in ('tiger_blink.dds', 'environment_fx_bluemetal.dds'), (f, 'texture missing', nm)
        elif f.lower().endswith('.dds'):
            tk.verify_dds(p, min_rgb=24.0)
    assert tris
    return dict(tris=tris)
