# -*- coding: utf-8 -*-
"""nifkit - write, read and verify static landmark models for Civ4 BtS / C2C (Gamebryo NIF 20.0.0.4).

    import nifkit
    p = nifkit.Part('canyon', mesh, texture='hz_grand_canyon.dds', kind='opaque')
    nifkit.write('out/hz_grand_canyon/hz_grand_canyon.nif', [p])     # writes, then verify()s; raises on any problem

Kinds of material (values copied from proven Firaxis feature models, see NIF_NOTES.md and selftest()):
    'opaque'  no NiAlphaProperty, depth write on                       (Firaxis rockform1.nif, crater.nif minus alpha)
    'blend'   NiAlphaProperty 0x12ED (blend SRC_ALPHA / INV_SRC_ALPHA, alpha test GREATER threshold, sorted),
              threshold 0, plus NiZBufferProperty 0xD (depth test, NO depth write)    (Firaxis leafy01_01.nif shape 2)
    'cutout'  NiAlphaProperty 0x12ED with threshold 128, depth write on            (Firaxis burnt forest thr 100,
              leafy thr 150) - foliage cut-outs, hard edges
double_sided=True adds NiStencilProperty draw mode 3 (DRAW_BOTH), copied from Firaxis leafy01_01.nif.
Vertex colours (mesh.c) add NiVertexColorProperty flags 0x11 / SRC_AMB_DIF as in Firaxis leafy01_01.nif: the vertex
colour then REPLACES the material's ambient and diffuse colour (the texture is still multiplied in).

Block tree written (same order and field values as Firaxis' art/terrain/features/crater/crater.nif):
    NiNode 'Scene Root' [NiVertexColorProperty 0x1 SRC_IGNORE, NiZBufferProperty 0xF LESS_EQUAL]
      NiTriShape <part name> [NiTexturingProperty -> NiSourceTexture '<bare file name>.dds', NiMaterialProperty,
                              (NiAlphaProperty) (NiZBufferProperty) (NiStencilProperty) (NiVertexColorProperty)]
        NiTriShapeData (vertices, normals, 1 uv set, optional colours, triangles, centre / radius, CT_STATIC)

Command line:
    python nifkit.py dump <file.nif>        block tree with properties, counts, bounds
    python nifkit.py verify <file.nif>      re-read and check a written (or any) model
    python nifkit.py selftest               prove the writer against the Firaxis templates in templates/
"""
import io
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'vendor'))
if not hasattr(time, 'clock'):          # PyFFI 2.2.3 still calls time.clock (removed in Python 3.8)
    time.clock = time.perf_counter
from pyffi.formats.nif import NifFormat                     # noqa: E402
from pyffi.object_models.xml.array import Array as _PArray   # noqa: E402
from pyffi.object_models.xml.struct_ import StructBase as _PStruct  # noqa: E402

VERSION = 0x14000004          # 20.0.0.4, the version of every Firaxis BtS model
USER_VERSION = 0

# NiAlphaProperty flag bits (nif.xml): 0 blend on, 1-4 src func, 5-8 dst func, 9 test on, 10-12 test func, 13 no sorter
ALPHA_BLEND_TEST = 1 | (6 << 1) | (7 << 5) | (1 << 9) | (4 << 10)     # = 0x12ED  SRC_ALPHA, INV_SRC_ALPHA, GREATER
assert ALPHA_BLEND_TEST == 0x12ED
ALPHA_TEST_ONLY = (1 << 9) | (4 << 10)                                 # = 0x1200  no blend, test GREATER
NO_SORTER = 1 << 13                                                    # drawn at once in the order of the scene, not sorted at the end
KINDS = {
    #          alpha flags, alpha threshold, zbuffer flags (None = inherit the root's 0xF: test + write, LESS_EQUAL)
    'opaque': (None, None, None),
    'blend': (ALPHA_BLEND_TEST, 0, 0xD),
    'cutout': (ALPHA_BLEND_TEST, 128, None),
    # blended AND writing depth (Fuji, Kilimanjaro, Sinai: 0x12ED threshold 0 with the root's zbuffer 0xF): for soft
    # edges on solid things and for blended parts that stand above a water surface (see README, water landmarks)
    'blend_zw': (ALPHA_BLEND_TEST, 0, None),
    # Stage G1 (r12-bench3, 2026-12-02): alpha TEST only, NO blending (flags 0x1200: test on, GREATER) - not sorted
    # into the alpha pass; hard edge at the threshold; depth write from the root
    'cutout_nb': (ALPHA_TEST_ONLY, 128, None),
    # the ground piece of an improvement (see SCULPT_GUIDE.md, "two pieces"): drawn at once, not sorted, and without depth, so that it hides nothing
    'under': (ALPHA_BLEND_TEST | NO_SORTER, 0, 0xD),
    # only for experiments of stairs.py: the same without depth test; alpha test only; as the crops of the original farm
    'under_nt': (ALPHA_BLEND_TEST | NO_SORTER, 0, 0x0),
    'under_cut': (ALPHA_TEST_ONLY, 128, 0xD),
    'crop': (ALPHA_BLEND_TEST, 37, None),
    # tile art (TILE_ART_TYPE_TREES / HALF_TILING), as the original forests, fungus and ice: blended AND tested, not sorted, writes depth
    'tree': (ALPHA_BLEND_TEST | NO_SORTER, 106, None),
}


def f32(x):
    return float(np.float32(x))


# ------------------------------------------------------------------------------------------------ data to write
class Part(object):
    """One NiTriShape: geometry (a meshkit.Mesh or anything with .v .f .uv and optional .n .c) + one texture."""

    def __init__(self, name, mesh, texture, kind='opaque', double_sided=False, threshold=None,
                 ambient=(1.0, 1.0, 1.0), diffuse=(1.0, 1.0, 1.0), specular=(0.0, 0.0, 0.0), emissive=(0.0, 0.0, 0.0),
                 glossiness=10.0, alpha=1.0, prop=''):
        assert kind in KINDS, kind
        self.prop = prop                # text of a NiStringExtraData 'UserPropBuffer' (forests: OFFSETCOUNT / OFFSETn = x,y of every tree)
        self.name = name
        self.v = np.asarray(mesh.v, np.float64)
        self.f = np.asarray(mesh.f, np.int64)
        self.uv = np.asarray(mesh.uv, np.float64)
        n = getattr(mesh, 'n', None)
        if n is None:
            n = vertex_normals(self.v, self.f)
        self.n = np.asarray(n, np.float64)
        c = getattr(mesh, 'c', None)
        self.c = None if c is None else np.asarray(c, np.float64)
        if self.c is not None and self.c.shape[1] == 3:
            self.c = np.concatenate([self.c, np.ones((len(self.c), 1))], 1)
        self.texture = os.path.basename(texture)
        self.kind = kind
        self.double_sided = double_sided
        self.threshold = KINDS[kind][1] if threshold is None else int(threshold)
        self.ambient, self.diffuse, self.specular, self.emissive = ambient, diffuse, specular, emissive
        self.glossiness, self.alpha = glossiness, alpha


def vertex_normals(v, f):
    v = np.asarray(v, np.float64)
    f = np.asarray(f, np.int64)
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])     # area weighted, CCW = front
    n = np.zeros_like(v)
    for k in range(3):
        np.add.at(n, f[:, k], fn)
    ln = np.linalg.norm(n, axis=1, keepdims=True)
    n = np.where(ln > 1e-12, n / np.maximum(ln, 1e-12), np.array([0.0, 0.0, 1.0]))
    return n


# ------------------------------------------------------------------------------------------------ building
def _identity(b):
    b.rotation.set_identity()
    b.translation.x = b.translation.y = b.translation.z = 0.0
    b.scale = 1.0


def _color3(c, rgb):
    c.r, c.g, c.b = [f32(x) for x in rgb]


def _props(owner, props):
    owner.num_properties = len(props)
    owner.properties.update_size()
    for i, p in enumerate(props):
        owner.properties[i] = p


def _check_part(p):
    nv = len(p.v)
    assert p.v.ndim == 2 and p.v.shape[1] == 3 and nv > 0, ('vertices', p.name, p.v.shape)
    assert nv <= 65535, ('NiTriShapeData indices are 16 bit: at most 65535 vertices per part', p.name, nv)
    assert p.f.ndim == 2 and p.f.shape[1] == 3 and len(p.f) > 0, ('triangles', p.name, p.f.shape)
    assert p.f.min() >= 0 and p.f.max() < nv, ('triangle index out of range', p.name, p.f.min(), p.f.max(), nv)
    assert p.uv.shape == (nv, 2), ('uv', p.name, p.uv.shape)
    assert p.n.shape == (nv, 3), ('normals', p.name, p.n.shape)
    assert p.c is None or p.c.shape == (nv, 4), ('colours', p.name, p.c.shape)
    for a in (p.v, p.uv, p.n) + ((p.c,) if p.c is not None else ()):
        assert np.isfinite(a).all(), ('non-finite values', p.name)


def bounds(v):
    """Centre and radius as Gamebryo / PyFFI compute them: centre of the axis-aligned box, max distance from it."""
    v = np.asarray(v, np.float64)
    c = (v.min(0) + v.max(0)) / 2.0
    r = float(np.sqrt(((v - c) ** 2).sum(1)).max())
    return c, r


def build(parts, root_name='Scene Root'):
    """Return a PyFFI NifFormat.Data holding the model (nothing written yet)."""
    for p in parts:
        _check_part(p)
    root = NifFormat.NiNode()
    root.name = root_name.encode('ascii')
    root.flags = 2                      # as Firaxis crater.nif ('Scene Root' flags 2)
    _identity(root)
    vcp = NifFormat.NiVertexColorProperty()
    vcp.flags = 1
    vcp.vertex_mode = 0                 # SRC_IGNORE
    vcp.lighting_mode = 1               # EMI_AMB_DIF
    zbp = NifFormat.NiZBufferProperty()
    zbp.flags = 0xF                     # test + write
    zbp.function = 3                    # LESS_EQUAL
    _props(root, [vcp, zbp])
    root.num_children = len(parts)
    root.children.update_size()
    for i, p in enumerate(parts):
        root.children[i] = _shape(p)
    data = NifFormat.Data(version=VERSION, user_version=USER_VERSION)
    data.header.endian_type = 1         # ENDIAN_LITTLE (PyFFI's fresh header says big endian but writes little)
    data.roots = [root]
    return data


def _shape(p):
    sh = NifFormat.NiTriShape()
    sh.name = p.name.encode('ascii')
    sh.flags = 30                       # as Firaxis crater.nif shape
    _identity(sh)
    tex = NifFormat.NiTexturingProperty()
    tex.apply_mode = 2                  # APPLY_MODULATE
    tex.texture_count = 7
    tex.has_base_texture = True
    src = NifFormat.NiSourceTexture()
    src.use_external = 1
    src.file_name = p.texture.encode('ascii')
    src.pixel_layout = 6                # PIX_LAY_DEFAULT
    src.use_mipmaps = 1                 # MIP_FMT_YES
    src.alpha_format = 3                # ALPHA_DEFAULT
    src.is_static = 1
    src.direct_render = True
    tex.base_texture.source = src
    tex.base_texture.clamp_mode = 3     # WRAP_S_WRAP_T
    tex.base_texture.filter_mode = 2    # FILTER_TRILERP
    tex.base_texture.uv_set = 0
    mat = NifFormat.NiMaterialProperty()
    mat.name = b'Material'
    _color3(mat.ambient_color, p.ambient)
    _color3(mat.diffuse_color, p.diffuse)
    _color3(mat.specular_color, p.specular)
    _color3(mat.emissive_color, p.emissive)
    mat.glossiness = f32(p.glossiness)
    mat.alpha = f32(p.alpha)
    props = [tex, mat]
    aflags, _thr, zflags = KINDS[p.kind]
    if aflags is not None:
        al = NifFormat.NiAlphaProperty()
        al.flags = aflags
        al.threshold = p.threshold
        props.append(al)
    if zflags is not None:
        zb = NifFormat.NiZBufferProperty()
        zb.flags = zflags
        zb.function = 3
        props.append(zb)
    if p.double_sided:
        st = NifFormat.NiStencilProperty()
        st.stencil_enabled = 0
        st.stencil_function = 4
        st.stencil_ref = 0
        st.stencil_mask = 4294967295
        st.fail_action = 0
        st.z_fail_action = 0
        st.pass_action = 3
        st.draw_mode = 3                # DRAW_BOTH
        props.append(st)
    if p.c is not None:
        vc = NifFormat.NiVertexColorProperty()
        vc.flags = 0x11
        vc.vertex_mode = 2              # SRC_AMB_DIF
        vc.lighting_mode = 1
        props.append(vc)
    _props(sh, props)
    if p.prop:
        ex = NifFormat.NiStringExtraData()
        ex.name = b'UserPropBuffer'
        ex.string_data = p.prop.encode('ascii')
        sh.num_extra_data_list = 1
        sh.extra_data_list.update_size()
        sh.extra_data_list[0] = ex
    sh.data = _shape_data(p)
    sh.has_shader = False
    return sh


def _shape_data(p):
    d = NifFormat.NiTriShapeData()
    nv = len(p.v)
    d.num_vertices = nv
    d.has_vertices = True
    d.vertices.update_size()
    for q, x in zip(d.vertices, p.v.astype(np.float32).tolist()):
        q.x, q.y, q.z = x
    d.has_normals = True
    d.normals.update_size()
    for q, x in zip(d.normals, _unit(p.n).astype(np.float32).tolist()):
        q.x, q.y, q.z = x
    c, r = bounds(p.v.astype(np.float32))
    d.center.x, d.center.y, d.center.z = [f32(x) for x in c]
    d.radius = f32(r * 1.0001 + 1e-4)          # never smaller than the true radius after float rounding
    if p.c is not None:
        d.has_vertex_colors = True
        d.vertex_colors.update_size()
        for q, x in zip(d.vertex_colors, np.clip(p.c, 0, 1).astype(np.float32).tolist()):
            q.r, q.g, q.b, q.a = x
    else:
        d.has_vertex_colors = False
    d.num_uv_sets = 1
    d.uv_sets.update_size()
    for q, x in zip(d.uv_sets[0], p.uv.astype(np.float32).tolist()):
        q.u, q.v = x
    d.consistency_flags = 16384        # CT_STATIC
    d.set_triangles([tuple(t) for t in p.f.tolist()])
    return d


def _unit(n):
    """Normalise rows that are not unit length already (unit rows are kept bit for bit)."""
    ln = np.linalg.norm(n, axis=1, keepdims=True)
    bad = np.abs(ln - 1.0) > 1e-5
    return np.where(bad, n / np.maximum(ln, 1e-12), n)


def to_bytes(data):
    s = io.BytesIO()
    data.write(s)
    return s.getvalue()


def write(path, parts, root_name='Scene Root', check_textures=True):
    """Build, write and verify a model. Returns verify()'s report. Textures must already be beside the nif."""
    data = build(parts, root_name)
    raw = to_bytes(data)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(raw)
    rep = verify(path, expect=parts, check_textures=check_textures)
    # the file on disk must also re-serialise to the very same bytes
    back = _read_data(path)
    assert to_bytes(back) == raw, 'PyFFI round trip of the written file is not byte-identical'
    diffs = compare(data, back)
    assert not diffs, 'written vs re-read differ: %s' % diffs[:10]
    rep['roundtrip'] = 'byte-identical, %d blocks equal field by field' % len(back.blocks)
    return rep


def rekind(path, part, kind):
    """Give one part of a finished model another kind of material; nothing else in the file changes. Returns True when it did change."""
    with open(path, 'rb') as f:
        raw = f.read()
    data = _read_data(path)
    assert to_bytes(data) == raw, '%s: PyFFI does not reproduce this file, left alone' % path
    sh = [b for b in data.blocks if type(b).__name__ in ('NiTriShape', 'NiTriStrips') and _name(b) == part]
    assert len(sh) == 1, '%s: %d parts called %s' % (path, len(sh), part)
    aflags, thr, zflags = KINDS[kind]
    old = [p for p in sh[0].properties if p is not None]
    keep = [p for p in old if type(p).__name__ not in ('NiAlphaProperty', 'NiZBufferProperty')]
    new = []
    if aflags is not None:
        al = NifFormat.NiAlphaProperty()
        al.flags, al.threshold = aflags, thr
        new.append(al)
    if zflags is not None:
        zb = NifFormat.NiZBufferProperty()
        zb.flags, zb.function = zflags, 3
        new.append(zb)
    _props(sh[0], keep[:2] + new + keep[2:])                # texture, material, alpha, depth, the rest: the order of _shape()
    out = to_bytes(data)
    if out == raw:
        return False
    with open(path + '.tmp', 'wb') as f:
        f.write(out)
    assert to_bytes(_read_data(path + '.tmp')) == out, '%s: the changed file does not read back' % path
    os.replace(path + '.tmp', path)
    return True


# ------------------------------------------------------------------------------------------------ reading
def _read_data(path):
    data = NifFormat.Data()
    with open(path, 'rb') as f:
        data.read(f)
    return data


def _name(b):
    n = getattr(b, 'name', b'')
    return n.decode('latin1') if isinstance(n, bytes) else str(n)


def _mat3(b):
    r = b.rotation
    return np.array([[r.m_11, r.m_12, r.m_13], [r.m_21, r.m_22, r.m_23], [r.m_31, r.m_32, r.m_33]], np.float64)


def _prop_info(props):
    """Effective render state from a {type name: block} dict of inherited properties."""
    info = dict(textures={}, alpha_flags=None, alpha_threshold=0, zflags=0xF, zfunc=3, draw_mode=0,
                vertex_mode=0, material=None)
    t = props.get('NiTexturingProperty')
    if t is not None:
        for slot in ('base', 'dark', 'detail', 'gloss', 'glow', 'bump_map', 'decal_0'):
            if getattr(t, 'has_' + slot + '_texture', False):
                td = getattr(t, slot + '_texture')
                src = td.source
                info['textures'][slot] = (src.file_name.decode('latin1') if src is not None else None, td.clamp_mode, td.uv_set)
        info['apply_mode'] = t.apply_mode
    a = props.get('NiAlphaProperty')
    if a is not None:
        info['alpha_flags'], info['alpha_threshold'] = a.flags, a.threshold
    z = props.get('NiZBufferProperty')
    if z is not None:
        info['zflags'], info['zfunc'] = z.flags, getattr(z, 'function', 3)
    s = props.get('NiStencilProperty')
    if s is not None:
        info['draw_mode'] = s.draw_mode
    vc = props.get('NiVertexColorProperty')
    if vc is not None:
        info['vertex_mode'] = getattr(vc, 'vertex_mode', 0)
    m = props.get('NiMaterialProperty')
    if m is not None:
        c = lambda x: (x.r, x.g, x.b)
        info['material'] = dict(ambient=c(m.ambient_color), diffuse=c(m.diffuse_color), specular=c(m.specular_color),
                                emissive=c(m.emissive_color), glossiness=m.glossiness, alpha=m.alpha)
    return info


def load(path):
    """Read any static NIF into a list of shapes in MODEL space (all node transforms applied):
    dict(name, type, v (N,3), n (N,3) or None, uv (N,2) or None, c (N,4) or None, f (M,3) CCW-front triangles,
    props: see _prop_info). Animated controllers and particle systems are ignored (reported in 'skipped')."""
    data = _read_data(path)
    shapes, skipped = [], []

    def walk(b, R, t, s, inherited):
        if not hasattr(b, 'rotation'):
            return
        # NIF stores rotations for row vectors: p' = (p * scale) @ R + translation
        lR, lt, ls = _mat3(b), np.array([b.translation.x, b.translation.y, b.translation.z]), b.scale
        nR = lR @ R
        nt = (lt * s) @ R + t
        ns = ls * s
        props = dict(inherited)
        for p in getattr(b, 'properties', []):
            if p is not None:
                props[type(p).__name__] = p
        tn = type(b).__name__
        if tn in ('NiTriShape', 'NiTriStrips'):
            d = b.data
            v = np.array([[q.x, q.y, q.z] for q in d.vertices], np.float64)
            vw = (v * ns) @ nR + nt
            n = None
            if d.has_normals:
                n = np.array([[q.x, q.y, q.z] for q in d.normals], np.float64) @ nR
            uv = np.array([[q.u, q.v] for q in d.uv_sets[0]], np.float64) if d.num_uv_sets & 63 else None
            c = np.array([[q.r, q.g, q.b, q.a] for q in d.vertex_colors], np.float64) if d.has_vertex_colors else None
            f = np.array(list(d.get_triangles()), np.int64).reshape(-1, 3)
            if np.linalg.det(nR) < 0:
                f = f[:, ::-1]
            shapes.append(dict(name=_name(b), type=tn, v=vw, n=n, uv=uv, c=c, f=f, props=_prop_info(props),
                               hidden=bool(b.flags & 1)))
        elif tn != 'NiNode':
            skipped.append(tn)
        for ch in getattr(b, 'children', []):
            if ch is not None:
                walk(ch, nR, nt, ns, props)

    for r in data.roots:
        walk(r, np.eye(3), np.zeros(3), 1.0, {})
    return dict(version=data.version, user_version=data.user_version, shapes=shapes, skipped=skipped,
                blocks=[type(b).__name__ for b in data.blocks])


# ------------------------------------------------------------------------------------------------ verification
def find_texture(nif_path, name):
    """Where the game would find a texture named in a model: the bare file name beside the nif (Civ4 also
    accepts the absolute leftovers of other people's PCs that some models carry - it falls back to the bare name)."""
    d = os.path.dirname(os.path.abspath(nif_path))
    base = name.replace('\\', '/').split('/')[-1].lower()
    for f in os.listdir(d):
        fl = f.lower()
        if fl == base or fl.endswith('__' + base):      # second form: files extracted by tools/fpk_extract.py
            return os.path.join(d, f)
    return None


def dds_info(path):
    import struct
    b = open(path, 'rb').read(128)
    assert b[:4] == b'DDS ', 'not a DDS file: %s' % path
    h, w, = struct.unpack_from('<2I', b, 12)
    mips = struct.unpack_from('<I', b, 28)[0]
    pf_flags, fourcc = struct.unpack_from('<I4s', b, 80)
    fmt = fourcc.decode('latin1') if pf_flags & 4 else 'RGB%d' % struct.unpack_from('<I', b, 88)[0]
    return dict(w=w, h=h, mips=mips, fmt=fmt, size=os.path.getsize(path))


def verify(path, expect=None, check_textures=True):
    """Re-read a model from disk and check it. Raises AssertionError with the problems; returns a report dict."""
    problems = []
    data = _read_data(path)
    if data.version != VERSION or data.user_version != USER_VERSION:
        problems.append('version %s / user %s (want 20.0.0.4 / 0)' % (hex(data.version), data.user_version))
    rep = dict(path=path, blocks=len(data.blocks), shapes=[], tris=0, verts=0)
    geoms = [b for b in data.blocks if type(b).__name__ in ('NiTriShape', 'NiTriStrips')]
    lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
    for g in geoms:
        d = g.data
        nm = _name(g)
        nv = d.num_vertices
        if len(d.vertices) != nv or not d.has_vertices:
            problems.append('%s: vertex count %d vs %d' % (nm, len(d.vertices), nv))
        v = np.array([[q.x, q.y, q.z] for q in d.vertices], np.float64)
        if not np.isfinite(v).all():
            problems.append('%s: non-finite vertices' % nm)
        if d.has_normals:
            n = np.array([[q.x, q.y, q.z] for q in d.normals], np.float64)
            if len(n) != nv:
                problems.append('%s: normal count' % nm)
            ln = np.linalg.norm(n, axis=1)
            if np.abs(ln - 1).max() > 1e-3:
                problems.append('%s: normals not unit length (max dev %.4f)' % (nm, np.abs(ln - 1).max()))
        else:
            problems.append('%s: no normals (unlit in game)' % nm)
        if (d.num_uv_sets & 63) < 1 or len(d.uv_sets[0]) != nv:
            problems.append('%s: no / short uv set' % nm)
        if d.has_vertex_colors and len(d.vertex_colors) != nv:
            problems.append('%s: colour count' % nm)
        f = np.array(list(d.get_triangles()), np.int64).reshape(-1, 3)
        if type(g).__name__ == 'NiTriShape':
            if d.num_triangles != len(d.triangles) or d.num_triangle_points != 3 * d.num_triangles:
                problems.append('%s: triangle counts %d / %d / %d' % (nm, d.num_triangles, len(d.triangles), d.num_triangle_points))
        if len(f) and (f.min() < 0 or f.max() >= nv):
            problems.append('%s: triangle index out of range (%d..%d, %d vertices)' % (nm, f.min(), f.max(), nv))
        degenerate = int(((f[:, 0] == f[:, 1]) | (f[:, 1] == f[:, 2]) | (f[:, 0] == f[:, 2])).sum()) if len(f) else 0
        c, r = bounds(v)
        stored_c = np.array([d.center.x, d.center.y, d.center.z])
        dist = np.sqrt(((v - stored_c) ** 2).sum(1)).max()
        if dist > d.radius * 1.001 + 1e-3:
            problems.append('%s: stored bound (centre %s r %.2f) does not contain all vertices (needs %.2f)' % (nm, np.round(stored_c, 2), d.radius, dist))
        if np.abs(stored_c - c).max() > 1e-2 or abs(d.radius - r) > max(1e-2, r * 1e-3):
            problems.append('%s: stored bound centre %s r %.3f differs from recomputed %s r %.3f' % (nm, np.round(stored_c, 3), d.radius, np.round(c, 3), r))
        lo, hi = np.minimum(lo, v.min(0)), np.maximum(hi, v.max(0))
        texs = []
        for p in g.properties:
            if type(p).__name__ == 'NiTexturingProperty' and p.has_base_texture and p.base_texture.source is not None:
                texs.append(p.base_texture.source.file_name.decode('latin1'))
        rep['shapes'].append(dict(name=nm, verts=nv, tris=len(f), degenerate=degenerate, textures=texs,
                                  props=[type(p).__name__ for p in g.properties]))
        rep['tris'] += len(f)
        rep['verts'] += nv
    if not geoms:
        problems.append('no geometry')
    rep['bounds'] = (lo.tolist(), hi.tolist())
    if check_textures:
        rep['textures'] = {}
        for b in data.blocks:
            if type(b).__name__ == 'NiSourceTexture':
                nm = b.file_name.decode('latin1')
                if b.use_external != 1:
                    problems.append('texture %s is embedded, not external' % nm)
                if '/' in nm or '\\' in nm:
                    problems.append('texture %s carries a folder: use the bare file name' % nm)
                tp = find_texture(path, nm)
                if tp is None:
                    problems.append('texture %s not found beside the model' % nm)
                    continue
                inf = dds_info(tp)
                if inf['w'] & (inf['w'] - 1) or inf['h'] & (inf['h'] - 1):
                    problems.append('texture %s is %dx%d, not a power of two' % (nm, inf['w'], inf['h']))
                rep['textures'][nm] = inf
    if expect is not None:
        if len(expect) != len(geoms):
            problems.append('expected %d parts, file has %d' % (len(expect), len(geoms)))
        for p, g in zip(expect, geoms):
            d = g.data
            pre = p.name + ': '
            if _name(g) != p.name:
                problems.append(pre + 'name %s' % _name(g))
            v = np.array([[q.x, q.y, q.z] for q in d.vertices], np.float32)
            if v.shape != p.v.shape or not np.array_equal(v, p.v.astype(np.float32)):
                problems.append(pre + 'vertices differ')
            uv = np.array([[q.u, q.v] for q in d.uv_sets[0]], np.float32)
            if not np.array_equal(uv, p.uv.astype(np.float32)):
                problems.append(pre + 'uvs differ')
            n = np.array([[q.x, q.y, q.z] for q in d.normals], np.float32)
            pn = _unit(p.n).astype(np.float32)
            if not np.array_equal(n, pn):
                problems.append(pre + 'normals differ')
            f = np.array([[t.v_1, t.v_2, t.v_3] for t in d.triangles], np.int64)
            if not np.array_equal(f, p.f):
                problems.append(pre + 'triangles differ')
            if (p.c is None) == bool(d.has_vertex_colors):
                problems.append(pre + 'vertex colour presence differs')
            elif p.c is not None:
                c = np.array([[q.r, q.g, q.b, q.a] for q in d.vertex_colors], np.float32)
                if not np.array_equal(c, np.clip(p.c, 0, 1).astype(np.float32)):
                    problems.append(pre + 'vertex colours differ')
            pr = {type(q).__name__: q for q in g.properties}
            src = pr['NiTexturingProperty'].base_texture.source
            if src.file_name.decode('latin1') != p.texture:
                problems.append(pre + 'texture name')
            aflags, thr, zflags = KINDS[p.kind]
            al = pr.get('NiAlphaProperty')
            if (al is None) != (aflags is None) or (al is not None and (al.flags != aflags or al.threshold != p.threshold)):
                problems.append(pre + 'alpha property does not match kind %s' % p.kind)
            zb = pr.get('NiZBufferProperty')
            if (zb is None) != (zflags is None) or (zb is not None and zb.flags != zflags):
                problems.append(pre + 'zbuffer property does not match kind %s' % p.kind)
            if ('NiStencilProperty' in pr) != bool(p.double_sided):
                problems.append(pre + 'double-sidedness')
            if [e.string_data.decode('ascii') for e in g.extra_data_list if e is not None] != [p.prop] * bool(p.prop):
                problems.append(pre + 'UserPropBuffer')
    if problems:
        raise AssertionError('%s:\n  ' % path + '\n  '.join(problems))
    return rep


def compare(a, b, ignore=()):
    """Field-by-field comparison of two PyFFI NIF datas (block lists in file order). Returns a list of differences
    'block#i Type.field[...]: x != y'. Links are compared by the index of the block they point to."""
    diffs = []
    ia = {id(x): i for i, x in enumerate(_block_list(a))}
    ib = {id(x): i for i, x in enumerate(_block_list(b))}
    la, lb = _block_list(a), _block_list(b)
    if [type(x).__name__ for x in la] != [type(x).__name__ for x in lb]:
        diffs.append('block types %s != %s' % ([type(x).__name__ for x in la], [type(x).__name__ for x in lb]))
        return diffs
    for i, (x, y) in enumerate(zip(la, lb)):
        _cmp(x, y, a, b, 'block#%d %s' % (i, type(x).__name__), diffs, ia, ib, ignore)
    return diffs


def _block_list(data):
    if data.blocks:
        return list(data.blocks)
    s = io.BytesIO()
    data.write(s)       # fills data.blocks in file order
    return list(data.blocks)


def _cmp(x, y, da, db, path, diffs, ia, ib, ignore):
    if any(k in path for k in ignore):
        return
    if isinstance(x, NifFormat.NiObject) or isinstance(y, NifFormat.NiObject):
        if path.count('.') > 0 or path.count('[') > 0:      # a link inside a block: compare the target's index
            if (x is None) != (y is None) or (x is not None and ia.get(id(x)) != ib.get(id(y))):
                diffs.append('%s: link %s != %s' % (path, ia.get(id(x)), ib.get(id(y))))
            return
    if isinstance(x, _PStruct):
        for att in x._get_filtered_attribute_list(da):
            _cmp(getattr(x, att.name), getattr(y, att.name), da, db, path + '.' + att.name, diffs, ia, ib, ignore)
        return
    if isinstance(x, (_PArray, list)):
        if len(x) != len(y):
            diffs.append('%s: length %d != %d' % (path, len(x), len(y)))
            return
        for k, (p, q) in enumerate(zip(x, y)):
            _cmp(p, q, da, db, '%s[%d]' % (path, k), diffs, ia, ib, ignore)
        return
    if x is None and y is None:
        return
    if isinstance(x, float) or isinstance(y, float):
        if np.float32(x) != np.float32(y):
            diffs.append('%s: %r != %r' % (path, x, y))
        return
    if x != y:
        diffs.append('%s: %r != %r' % (path, x, y))


# ------------------------------------------------------------------------------------------------ dump
def dump(path, out=sys.stdout):
    data = _read_data(path)
    w = out.write
    w('%s  version %s user %d, %d blocks\n' % (os.path.basename(path), hex(data.version), data.user_version, len(data.blocks)))

    def props(b, ind):
        for p in getattr(b, 'properties', []):
            if p is None:
                continue
            t = type(p).__name__
            s = ind + '  [%s]' % t
            if t == 'NiTexturingProperty':
                s += ' apply=%d' % p.apply_mode
                for slot in ('base', 'dark', 'detail', 'gloss', 'glow', 'bump_map', 'decal_0'):
                    if getattr(p, 'has_' + slot + '_texture', False):
                        td = getattr(p, slot + '_texture')
                        s += ' %s=%s' % (slot, td.source.file_name.decode('latin1') if td.source is not None else None)
            elif t == 'NiAlphaProperty':
                f = p.flags
                s += ' flags=0x%04X blend=%d src=%d dst=%d test=%d func=%d nosort=%d threshold=%d' % (
                    f, f & 1, (f >> 1) & 15, (f >> 5) & 15, (f >> 9) & 1, (f >> 10) & 7, (f >> 13) & 1, p.threshold)
            elif t == 'NiMaterialProperty':
                c = lambda v: '(%.2f %.2f %.2f)' % (v.r, v.g, v.b)
                s += ' amb%s dif%s spec%s emi%s gloss %.1f alpha %.2f' % (c(p.ambient_color), c(p.diffuse_color), c(p.specular_color), c(p.emissive_color), p.glossiness, p.alpha)
            elif t == 'NiZBufferProperty':
                s += ' flags=0x%X test=%d write=%d' % (p.flags, p.flags & 1, (p.flags >> 1) & 1)
            elif t == 'NiVertexColorProperty':
                s += ' flags=0x%X vertex_mode=%s lighting_mode=%s' % (p.flags, p.vertex_mode, p.lighting_mode)
            elif t == 'NiStencilProperty':
                s += ' draw_mode=%d' % p.draw_mode
            w(s + '\n')

    def walk(b, ind):
        if not hasattr(b, 'rotation'):
            w(ind + '(%s)\n' % type(b).__name__)
            return
        t = type(b).__name__
        ctl = (' controller=' + type(b.controller).__name__) if getattr(b, 'controller', None) is not None else ''
        w('%s%s "%s" flags=%d T=(%.1f %.1f %.1f) S=%.3f%s\n' % (ind, t, _name(b), b.flags, b.translation.x, b.translation.y, b.translation.z, b.scale, ctl))
        for e in getattr(b, 'extra_data_list', []):
            if e is not None:
                w('%s  {%s "%s" = %s}\n' % (ind, type(e).__name__, _name(e), getattr(e, 'integer_data', getattr(e, 'string_data', ''))))
        props(b, ind)
        if t in ('NiTriShape', 'NiTriStrips'):
            d = b.data
            f = list(d.get_triangles())
            v = np.array([[q.x, q.y, q.z] for q in d.vertices])
            w('%s  %s: %d vertices, %d triangles, normals=%s colours=%s uv sets=%d, min %s max %s, bound c=(%.1f %.1f %.1f) r=%.1f\n' % (
                ind, type(d).__name__, len(v), len(f), d.has_normals, d.has_vertex_colors, d.num_uv_sets & 63,
                np.round(v.min(0), 1), np.round(v.max(0), 1), d.center.x, d.center.y, d.center.z, d.radius))
        for c in getattr(b, 'children', []):
            if c is not None:
                walk(c, ind + '  ')

    for r in data.roots:
        walk(r, '')
    m = load(path)
    if m['shapes']:
        allv = np.vstack([s['v'] for s in m['shapes']])
        w('model space: %d triangles, x %.1f..%.1f  y %.1f..%.1f  z %.1f..%.1f\n' % (
            sum(len(s['f']) for s in m['shapes']), allv[:, 0].min(), allv[:, 0].max(), allv[:, 1].min(), allv[:, 1].max(), allv[:, 2].min(), allv[:, 2].max()))
    if m['skipped']:
        w('not geometry (ignored by load()): %s\n' % sorted(set(m['skipped'])))


# ------------------------------------------------------------------------------------------------ self test
def _parts_from(path, kinds=None):
    """Re-create Part objects from an existing model's NiTriShapes (local coordinates, as stored)."""
    class M(object):
        pass
    data = _read_data(path)
    parts = []
    for g in [b for b in data.blocks if type(b).__name__ == 'NiTriShape']:
        d = g.data
        m = M()
        m.v = np.array([[q.x, q.y, q.z] for q in d.vertices])
        m.n = np.array([[q.x, q.y, q.z] for q in d.normals])
        m.uv = np.array([[q.u, q.v] for q in d.uv_sets[0]])
        m.f = np.array([[t.v_1, t.v_2, t.v_3] for t in d.triangles])
        m.c = np.array([[q.r, q.g, q.b, q.a] for q in d.vertex_colors]) if d.has_vertex_colors else None
        pr = {type(q).__name__: q for q in g.properties}
        mat = pr['NiMaterialProperty']
        c3 = lambda x: (x.r, x.g, x.b)
        tex = pr['NiTexturingProperty'].base_texture.source.file_name.decode('latin1') if 'NiTexturingProperty' in pr else 'none.dds'
        al = pr.get('NiAlphaProperty')
        kind = 'opaque' if al is None else ('blend' if 'NiZBufferProperty' in pr else 'cutout')
        parts.append(Part(_name(g), m, tex, kind=kind, double_sided='NiStencilProperty' in pr,
                          threshold=None if al is None else al.threshold, ambient=c3(mat.ambient_color),
                          diffuse=c3(mat.diffuse_color), specular=c3(mat.specular_color), emissive=c3(mat.emissive_color),
                          glossiness=mat.glossiness, alpha=mat.alpha))
    return data, parts


def selftest():
    """Prove the writer against Firaxis models (templates/):
    1. crater.nif: rebuild it from its own geometry with build(); after copying over the few values nifkit sets on
       purpose differently (names, alpha flags, bound, shape translation) the rebuilt bytes must equal the original file
       exactly - so every other field nifkit writes is what Firaxis' exporter wrote.
    2. leafy01_01.nif / lunar crater: the NiZBufferProperty 0xD, NiStencilProperty and NiVertexColorProperty blocks that
       nifkit adds for 'blend', double_sided and vertex colours equal the Firaxis blocks field by field.
    3. A random model with every option goes through write() (byte-identical PyFFI round trip, field-by-field equality
       with the in-memory data, verify())."""
    T = os.path.join(HERE, 'templates')
    ok = True
    # 1 -----------------------------------------------------------------------
    src = os.path.join(T, 'firaxis_crater.nif')
    orig, parts = _parts_from(src)
    raw0 = open(src, 'rb').read()
    built = build(parts)
    to_bytes(built)
    ob = {type(b).__name__: b for b in orig.blocks}
    bb = {type(b).__name__: b for b in built.blocks}
    pre = compare(orig, built)
    # the deliberate differences:
    bb['NiTriShape'].name = ob['NiTriShape'].name
    bb['NiTriShape'].translation.z = ob['NiTriShape'].translation.z
    bb['NiMaterialProperty'].name = ob['NiMaterialProperty'].name
    bb['NiAlphaProperty'].flags = ob['NiAlphaProperty'].flags
    bb['NiTriShapeData'].radius = ob['NiTriShapeData'].radius
    bb['NiTriShapeData'].center.x, bb['NiTriShapeData'].center.y, bb['NiTriShapeData'].center.z = (
        ob['NiTriShapeData'].center.x, ob['NiTriShapeData'].center.y, ob['NiTriShapeData'].center.z)
    raw1 = to_bytes(built)
    same = raw1 == raw0
    print('1. Firaxis crater.nif rebuilt by nifkit.build(): %d field differences before aligning the deliberate ones:' % len(pre))
    for d in pre:
        print('     ' + d)
    if not same:
        k = next((i for i, (x, y) in enumerate(zip(raw0, raw1)) if x != y), min(len(raw0), len(raw1)))
        print('   first differing byte at %d (lengths %d / %d); remaining field differences: %s' % (k, len(raw0), len(raw1), compare(orig, built)[:20]))
    print('   after aligning them the rebuilt file is %s' % ('BYTE-IDENTICAL to the original (%d bytes)' % len(raw0) if same else 'DIFFERENT'))
    ok &= same
    # 2 -----------------------------------------------------------------------
    leafy = _read_data(os.path.join(T, 'firaxis_leafy01_01.nif'))
    lunar = _read_data(os.path.join(T, 'lunar_crater.nif'))

    class M(object):
        pass
    m = M()
    m.v = np.array([[0, 0, 0], [10, 0, 0], [0, 10, 0]], float)
    m.f = np.array([[0, 1, 2]])
    m.uv = np.array([[0, 0], [1, 0], [0, 1]], float)
    m.n = None
    m.c = np.array([[1, 0.5, 0.25, 1]] * 3, float)
    d2 = build([Part('t', m, 'x.dds', kind='blend', double_sided=True)])
    to_bytes(d2)
    mine = {}
    for b in d2.blocks:
        mine.setdefault(type(b).__name__, []).append(b)
    checks = [('NiZBufferProperty 0xD (blend)', mine['NiZBufferProperty'][1], leafy.blocks[14], True),
              ('NiStencilProperty DRAW_BOTH', mine['NiStencilProperty'][0], leafy.blocks[10], True),
              ('NiVertexColorProperty SRC_AMB_DIF', mine['NiVertexColorProperty'][1], leafy.blocks[8], True),
              ('root NiVertexColorProperty', mine['NiVertexColorProperty'][0], leafy.blocks[2], True),
              ('root NiZBufferProperty', mine['NiZBufferProperty'][0], leafy.blocks[1], True),
              ('(info) stencil of the C2C lunar crater model', mine['NiStencilProperty'][0],
               [b for b in lunar.blocks if type(b).__name__ == 'NiStencilProperty'][0], False)]
    print('2. property blocks nifkit adds vs the Firaxis blocks (art/terrain/features/treeleafy/leafy01_01.nif):')
    for label, x, y, must in checks:
        diffs = []
        _cmp(x, y, d2, leafy, type(x).__name__, diffs, {}, {}, ())
        print('     %-45s %s' % (label, 'equal field by field' if not diffs else 'differs: %s' % diffs))
        if must:
            ok &= not diffs
    al = mine['NiAlphaProperty'][0]
    burnt = _read_data(os.path.join(T, 'burnt_forest_4way.nif'))
    ba = [b for b in burnt.blocks if type(b).__name__ == 'NiAlphaProperty'][0]
    print('     %-45s flags 0x%04X (Firaxis burnt forest 0x%04X, threshold %d)' % ('NiAlphaProperty (blend / cutout)', al.flags, ba.flags, ba.threshold))
    ok &= al.flags == ba.flags
    # 3 -----------------------------------------------------------------------
    import tempfile
    rng = np.random.default_rng(7)
    m = M()
    m.v = rng.normal(0, 50, (300, 3))
    m.f = rng.integers(0, 300, (500, 3))
    m.f = m.f[(m.f[:, 0] != m.f[:, 1]) & (m.f[:, 1] != m.f[:, 2]) & (m.f[:, 0] != m.f[:, 2])]
    m.uv = rng.random((300, 2))
    m.n = None
    m.c = rng.random((300, 4))
    m2 = M()
    m2.v, m2.f, m2.uv, m2.n, m2.c = m.v * 0.5, m.f, m.uv, None, None
    d = tempfile.mkdtemp()
    _write_dummy_dds(os.path.join(d, 'a.dds'))
    _write_dummy_dds(os.path.join(d, 'b.dds'))
    rep = write(os.path.join(d, 't.nif'), [Part('one', m, 'a.dds', kind='cutout', double_sided=True),
                                          Part('two', m2, 'b.dds', kind='blend'), Part('three', m2, 'a.dds')])
    print('3. write() of a 3-part test model with every option: %s; %d blocks, %d triangles, textures %s' % (
        rep['roundtrip'], rep['blocks'], rep['tris'], sorted(rep['textures'])))
    print('SELFTEST %s' % ('PASSED' if ok else 'FAILED'))
    return ok


def _write_dummy_dds(path):
    import struct
    hdr = b'DDS ' + struct.pack('<7I', 124, 0x81007, 4, 4, 8, 0, 0) + b'\0' * 44
    hdr += struct.pack('<2I4s5I', 32, 4, b'DXT1', 0, 0, 0, 0, 0) + struct.pack('<4I', 0x1000, 0, 0, 0) + struct.pack('<I', 0)
    open(path, 'wb').write(hdr + b'\0' * 8)


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == 'dump':
        dump(sys.argv[2])
    elif len(sys.argv) == 3 and sys.argv[1] == 'verify':
        r = verify(sys.argv[2])
        print('OK %s: %d blocks, %d triangles, %d vertices, bounds %s' % (r['path'], r['blocks'], r['tris'], r['verts'],
                                                                         [[round(x, 1) for x in b] for b in r['bounds']]))
        for s in r['shapes']:
            print('   %s' % s)
        for k, v in r.get('textures', {}).items():
            print('   texture %s: %s' % (k, v))
    elif len(sys.argv) == 2 and sys.argv[1] == 'selftest':
        sys.exit(0 if selftest() else 1)
    else:
        print(__doc__)
