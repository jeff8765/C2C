# -*- coding: utf-8 -*-
"""Round 8, batch WA animal re-skins (r8-gfx-animals): shared helpers.

A re-skin = a copy of the donor's animal model(s) (the NIF and, where the donor has its own, the shader NIF) whose
textures are our own repainted ones, the textures themselves (same size, format and mip count as the donor's, painted
by code from the donor's own texture), any other texture the model finds in its own folder copied unchanged beside
it, and the donor's KFM + .kf animations left where they are (the unit art define names model and animation set
separately - live precedent ART_DEF_UNIT_JAGUAR: Art/Units/Animals/Jaguar/Panther.nif with
Art/Units/Panther/Panther.kfm; 3,517 of the 5,041 live unit art defines name a NIF of another name in another folder
than their KFM).

Files of the game:  where(rel), game_file(rel), folder(rel dir), extract(rel, dst)
Models:             read_nif, nif_textures, make_copy (binary splice of texture names and embedded pixels, proven
                    field by field with PyFFI), embedded(nif) / embedded_levels(nif, label)
Textures:           dds_levels(path), encode_levels(levels, fmt), write_dds_like(dst, donor dds, image) - the
                    donor's own header + our levels (DXT1 with 1-bit alpha supported: punch-through blocks)
Atlas + painting:   donor_shapes, texel_atlas (texel -> model-space position / normal / UV island), shading (fur
                    detail + broad form shading from the donor's luminance), blob / capsule / smooth / lay, worley3
Build + check:      build_reskin(spec, out_dir) -> manifest.json + report.txt; check_reskin(manifest, folder)
Pictures:           turntable(items, png, ...) (preview.py's renderer; embedded textures decoded for it)
"""
import io
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART3D = os.path.dirname(HERE)
HZ = os.path.dirname(ART3D)
sys.path.insert(0, ART3D)
sys.path.insert(0, os.path.join(HZ, 'art'))
import fpk          # noqa: E402  (HZ/art/fpk.py, read-only use)
import nifkit       # noqa: E402

GAME = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword"
MOD = os.path.join(GAME, 'Beyond the Sword', 'Mods', 'Caveman2Cosmos')
MOD_ASSETS = os.path.join(MOD, 'Assets')
OUT = os.path.join(ART3D, 'out')
DONORS = os.path.join(OUT, 'hz_r8_wa_donors')
STAGE = os.path.join(HZ, 'staging', 'WA', 'Assets', 'art', 'Units', 'Horizons', 'Animals')
RESKIN_DIR = 'Art/Units/Horizons/Animals'

_IDX = None


# ================================================================================================ game files
def _index():
    """{lower rel path: (kind, location, size, offset)} in the game's precedence order (first wins)."""
    global _IDX
    if _IDX is not None:
        return _IDX
    idx = {}

    def loose(assets, label):
        for cand in ('Art', 'art'):
            root = os.path.join(assets, cand)
            if os.path.isdir(root):
                for base, dirs, files in os.walk(root):
                    for f in files:
                        p = os.path.join(base, f)
                        rel = os.path.relpath(p, assets).replace(os.sep, '/').lower()
                        idx.setdefault(rel, (label, p, os.path.getsize(p), 0))
                return

    def fpks(paths, label):
        merged = {}
        for a in paths:                       # later archives override earlier ones
            if os.path.isfile(a):
                for name, (size, off) in fpk.read_index(a).items():
                    merged[name] = (label, a, size, off)
        for k, v in merged.items():
            idx.setdefault(k, v)

    loose(MOD_ASSETS, 'mod-loose')
    fpks([os.path.join(MOD_ASSETS, n) for n in ('C2C0.FPK', 'C2C1.FPK', 'C2C2.FPK', 'C2C3.FPK', 'C2CPatch0.FPK')],
         'mod-fpk')
    loose(os.path.join(GAME, 'Beyond the Sword', 'Assets'), 'bts-loose')
    loose(os.path.join(GAME, 'Warlords', 'Assets'), 'warlords-loose')
    loose(os.path.join(GAME, 'Assets'), 'vanilla-loose')
    fpks([os.path.join(GAME, 'Assets', 'Art0.FPK')], 'vanilla-fpk')
    _IDX = idx
    return idx


def where(rel):
    return _index().get(rel.replace('\\', '/').lower())


def game_file(rel):
    e = where(rel)
    if e is None:
        raise KeyError('not in the game: %s' % rel)
    kind, loc, size, off = e
    with open(loc, 'rb') as f:
        if kind.endswith('fpk'):
            f.seek(off)
        data = f.read(size)
    assert len(data) == size, rel
    return data, kind


def folder(rel_dir):
    """Every game file directly in a folder (lower-case rel paths)."""
    d = rel_dir.replace('\\', '/').lower().rstrip('/') + '/'
    return sorted(k for k in _index() if k.startswith(d) and '/' not in k[len(d):])


def extract(rel, dst):
    data, kind = game_file(rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, 'wb') as f:
        f.write(data)
    return kind


def bare(name):
    return name.replace('\\', '/').split('/')[-1]


# ================================================================================================ models
def read_nif(path):
    return nifkit._read_data(path)


def _read_bytes(raw):
    from pyffi.formats.nif import NifFormat
    data = NifFormat.Data()
    data.read(io.BytesIO(raw))
    return data


def nif_textures(path):
    data = read_nif(path)
    out = []
    for i, b in enumerate(data.blocks):
        if type(b).__name__ == 'NiSourceTexture':
            out.append((i, bytes(b.file_name).decode('latin1'), b.use_external))
    return out


PIXFMT = {4: 'DXT1', 5: 'DXT3', 6: 'DXT5'}     # Gamebryo NiPixelFormat order (nif.xml calls 5 "DXT5"; the sea lion's
#                                                format-5 data decodes as DXT3 - smooth 4-bit alpha matching its
#                                                external copy, see notes - so 5 is DXT3 here)


def _flat_pixels(pd):
    p = pd.pixel_data
    if len(p) and hasattr(p[0], '__len__'):
        return bytes(bytearray(p[0]))
    return bytes(bytearray(p))


def embedded(nif_path):
    """Embedded textures: [dict(block (NiSourceTexture index), label, pd_block, fmt, w, h, levels [(w, h, offset)],
    bytes)] - only the compressed (DXT) formats are supported."""
    data = read_nif(nif_path)
    blocks = list(data.blocks)
    out = []
    for i, b in enumerate(blocks):
        if type(b).__name__ == 'NiSourceTexture' and not b.use_external and b.pixel_data is not None:
            pd = b.pixel_data
            assert pd.pixel_format in PIXFMT, 'embedded pixel format %s not supported' % pd.pixel_format
            assert pd.num_faces == 1
            out.append(dict(block=i, label=bytes(b.file_name).decode('latin1'), pd_block=blocks.index(pd),
                            fmt=PIXFMT[pd.pixel_format], w=pd.mipmaps[0].width, h=pd.mipmaps[0].height,
                            levels=[(m.width, m.height, m.offset) for m in pd.mipmaps], bytes=_flat_pixels(pd)))
    return out


def _level_sizes(w, h, n, fmt):
    bs = 8 if fmt.upper() == 'DXT1' else 16
    out = []
    for lv in range(n):
        lw, lh = max(w >> lv, 1), max(h >> lv, 1)
        out.append(max(1, (lw + 3) // 4) * max(1, (lh + 3) // 4) * bs)
    return out


def decode_levels(raw, w, h, n, fmt):
    """Decode n DXT levels from a byte string -> list of (h, w, 4) uint8."""
    import texkit as tk
    out, off = [], 0
    for lv, size in enumerate(_level_sizes(w, h, n, fmt)):
        lw, lh = max(w >> lv, 1), max(h >> lv, 1)
        img, used = tk._decode_blocks(raw[off:off + size], lw, lh, fmt.upper())
        assert used == size
        out.append(img)
        off += size
    assert off == len(raw), 'levels use %d of %d bytes' % (off, len(raw))
    return out


def embedded_levels(nif_path, label):
    for e in embedded(nif_path):
        if bare(e['label']).lower() == bare(label).lower():
            return decode_levels(e['bytes'], e['w'], e['h'], len(e['levels']), e['fmt'])
    raise KeyError(label)


def _diff_blocks(diffs):
    out = set()
    for d in diffs:
        h = d.split(' ', 1)[0]
        out.add((int(h[6:]) if h.startswith('block#') else -1, 'file_name' in d.split(':', 1)[0]))
    return out


IGNORE_PIX = ('NiPixelData.pixel_data',)


def make_copy(src, dst, names=None, pixels=None):
    """Copy the NIF src to dst with NiSourceTexture file names replaced (names: old bare name, case-insensitive ->
    new bare name; for an embedded texture this is its label) and embedded pixel data replaced (pixels: old label ->
    new bytes of exactly the same length, i.e. same size, format and mip levels).

    PyFFI re-serialises Firaxis' skinned unit models with a different BLOCK ORDER (same content, not byte-identical -
    found on Panther.nif), so the copy is a binary splice: a NIF 20.0.0.4 stores a file name as a length-prefixed
    string (u32 + bytes) and no block sizes or offsets in its header (block sizes exist from 20.2.0.7 on), and embedded
    pixels as one contiguous byte array. Asserted proofs:
      1. every byte outside the replaced strings / pixel arrays is the donor's,
      2. PyFFI reads the copy; donor and copy differ field by field ONLY in the replaced file names (nifkit.compare,
         pixel arrays compared as bytes), and in the pixel arrays exactly as intended,
      3. same block count and block types in the same order.
    -> report dict."""
    names = dict((bare(k).lower(), v) for k, v in (names or {}).items())
    pixels = dict((bare(k).lower(), v) for k, v in (pixels or {}).items())
    raw = open(src, 'rb').read()
    donor = read_nif(src)
    blocks = list(donor.blocks)
    cur = raw
    done_pix = []
    for e in embedded(src):
        key = bare(e['label']).lower()
        if key in pixels:
            new = pixels[key]
            assert len(new) == len(e['bytes']), 'new pixels %d bytes, donor %d' % (len(new), len(e['bytes']))
            assert cur.count(e['bytes']) == 1, 'embedded pixel array not unique in the file'
            k = cur.find(e['bytes'])
            cur = cur[:k] + new + cur[k + len(new):]
            done_pix.append((e['pd_block'], e['label'], k))
    assert len(done_pix) == len(pixels), 'embedded textures not found: %s' % sorted(pixels)
    targets = []
    for i, b in enumerate(blocks):
        if type(b).__name__ == 'NiSourceTexture':
            old = bytes(b.file_name)
            key = bare(old.decode('latin1')).lower()
            if key in names and names[key].encode('latin1') != old:
                targets.append((i, old, names[key].encode('latin1')))
    splices = []
    for i, old, new in targets:
        pat = struct.pack('<I', len(old)) + old
        hit = None
        start = 0
        while True:
            k = cur.find(pat, start)
            if k < 0:
                break
            cand = cur[:k] + struct.pack('<I', len(new)) + new + cur[k + len(pat):]
            try:
                diffs = nifkit.compare(donor, _read_bytes(cand), ignore=IGNORE_PIX)
            except Exception:                  # noqa: BLE001  - not the field: the parse fails
                diffs = None
            if diffs is not None:
                bl = _diff_blocks(diffs)
                done = set(s[0] for s in splices)
                if all(fn and (j == i or j in done) for j, fn in bl) and (i, True) in bl:
                    hit = (k, cand)
                    break
            start = k + 1
        assert hit is not None, 'file name %r of block %d not found as a length-prefixed string' % (old, i)
        k, cand = hit
        assert cand[:k] == cur[:k] and cand[k + 4 + len(new):] == cur[k + len(pat):]
        splices.append((i, old, new, k))
        cur = cand
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    with open(dst, 'wb') as f:
        f.write(cur)
    back = read_nif(dst)
    bb = list(back.blocks)
    assert [type(b).__name__ for b in bb] == [type(b).__name__ for b in blocks], 'block list changed'
    diffs = nifkit.compare(donor, back, ignore=IGNORE_PIX)
    want = set(i for i, _, _, _ in splices)
    bad = [d for d in diffs if not (d.startswith('block#') and int(d.split(' ', 1)[0][6:]) in want and
                                    'file_name' in d.split(':', 1)[0])]
    assert not bad, 'copy differs from donor beyond the texture names: %s' % bad[:5]
    assert len(diffs) == len(want), diffs
    pix_changed = []
    for j, (a, b) in enumerate(zip(blocks, bb)):
        if type(a).__name__ == 'NiPixelData':
            fa, fb = _flat_pixels(a), _flat_pixels(b)
            if fa != fb:
                pix_changed.append(j)
                assert any(j == p for p, _, _ in done_pix), 'pixel data of block %d changed unexpectedly' % j
                lab = [l for p, l, _ in done_pix if p == j][0]
                assert fb == pixels[bare(lab).lower()], 'pixel data of block %d is not what was meant' % j
    assert sorted(pix_changed) == sorted(p for p, _, _ in done_pix), (pix_changed, done_pix)
    return dict(src=src, dst=dst, changed=[(i, o.decode('latin1'), n.decode('latin1'), k) for i, o, n, k in splices],
                pixels=[(p, l) for p, l, _ in done_pix], size_donor=len(raw), size_copy=len(cur), blocks=len(bb),
                field_diffs=diffs)


def retexture(src, dst, mapping):
    """make_copy with names only (kept for the look tool)."""
    return make_copy(src, dst, names=mapping)


def verify_problems(path, check_textures=False):
    """nifkit.verify's problem lines ([] when it passes)."""
    try:
        nifkit.verify(path, check_textures=check_textures)
        return []
    except AssertionError as e:
        return [l.strip() for l in str(e).splitlines()[1:]]


def verify_pair(donor, copy):
    """nifkit.verify (geometry: counts, index ranges, normals, bounds) on the copy and on the donor: the copy may
    only show the donor's own findings. Textures are checked by check_textures(). -> (copy problems, donor
    problems, verdict)"""
    pc = verify_problems(copy)
    pd = verify_problems(donor)
    extra = [p for p in pc if p not in pd]
    return pc, pd, ('OK' if not extra else 'FAIL: ' + '; '.join(extra))


def check_textures(nif_path, donor_rel_dir):
    """Every EXTERNAL texture the model names must lie beside it (case-insensitive bare name), unless the donor's
    own game folder lacks it as well (then the copy behaves exactly as the donor). -> list of lines; raises."""
    d = os.path.dirname(os.path.abspath(nif_path))
    have = dict((f.lower(), f) for f in os.listdir(d))
    lines = []
    for i, name, ext in nif_textures(nif_path):
        b = bare(name)
        if not ext:
            lines.append('%s: embedded' % b)
            continue
        if b.lower() in have:
            hd = dds_header(os.path.join(d, have[b.lower()]))
            assert hd['w'] & (hd['w'] - 1) == 0 and hd['h'] & (hd['h'] - 1) == 0, b
            lines.append('%s: beside the model (%dx%d %s)' % (b, hd['w'], hd['h'], hd['fmt']))
        else:
            assert where(donor_rel_dir + '/' + b) is None, '%s missing beside %s although the donor has it' % (b, nif_path)
            lines.append('%s: not beside the model - nor beside the donor in the game (same as the donor)' % b)
    return lines


# ================================================================================================ textures
def dds_header(path_or_bytes):
    b = path_or_bytes if isinstance(path_or_bytes, bytes) else open(path_or_bytes, 'rb').read(128)
    assert b[:4] == b'DDS '
    flags, h, w, pitch, depth, mips = struct.unpack_from('<6I', b, 8)
    pf_flags, fourcc, bits = struct.unpack_from('<I4sI', b, 80)
    masks = struct.unpack_from('<4I', b, 92)
    caps = struct.unpack_from('<I', b, 108)[0]
    fmt = fourcc.decode('latin1') if pf_flags & 4 else 'RGB%d%s' % (bits, 'A' if pf_flags & 1 else '')
    return dict(flags=flags, w=w, h=h, pitch=pitch, mips=mips, pf_flags=pf_flags, fmt=fmt, bits=bits, masks=masks,
                caps=caps)


def dds_levels(path):
    """-> (header dict, [levels (h,w,4) uint8], raw level bytes list)."""
    raw = open(path, 'rb').read()
    hd = dds_header(raw[:128])
    n = max(1, hd['mips'])
    sizes = _level_sizes(hd['w'], hd['h'], n, hd['fmt'])
    assert 128 + sum(sizes) == len(raw), '%s: %d bytes, levels need %d' % (path, len(raw), 128 + sum(sizes))
    levels = decode_levels(raw[128:], hd['w'], hd['h'], n, hd['fmt'])
    chunks, off = [], 128
    for s in sizes:
        chunks.append(raw[off:off + s])
        off += s
    return hd, levels, chunks


def _u8(img):
    import numpy as np
    a = np.asarray(img)
    if a.dtype != np.uint8:
        a = np.clip(np.round(np.asarray(a, np.float64) * 255.0), 0, 255).astype(np.uint8)
    if a.shape[2] == 3:
        a = np.concatenate([a, np.full(a.shape[:2] + (1,), 255, np.uint8)], 2)
    return a


def _c565(c):
    import numpy as np
    c = c.astype(np.int64)
    return np.stack([((c >> 11) & 31) * 255 // 31, ((c >> 5) & 63) * 255 // 63, (c & 31) * 255 // 31], -1)


def _to565(rgb):
    import numpy as np
    r = np.clip(np.round(rgb[..., 0] * 31 / 255.0), 0, 31).astype(np.int64)
    g = np.clip(np.round(rgb[..., 1] * 63 / 255.0), 0, 63).astype(np.int64)
    b = np.clip(np.round(rgb[..., 2] * 31 / 255.0), 0, 31).astype(np.int64)
    return (r << 11) | (g << 5) | b


def encode_dxt1(level):
    """DXT1 for one level (h,w,4) uint8. Blocks without transparent texels: texkit's 4-colour encoder; blocks with
    texels of alpha < 128: 3-colour + transparent (punch-through) mode, c0 <= c1, index 3 = transparent."""
    import numpy as np
    import texkit as tk
    p = tk._pad4(level)
    out = np.frombuffer(tk._dxt.encode_dxt1(np.ascontiguousarray(p[..., :3])), np.uint8).reshape(-1, 8).copy()
    blk = tk._blocks(p).astype(np.int64)                     # (n, 16, 4)
    trans = blk[:, :, 3] < 128
    sel = np.nonzero(trans.any(1))[0]
    if len(sel):
        b = blk[sel]
        t = trans[sel]
        lum = b[:, :, 0] * 3 + b[:, :, 1] * 6 + b[:, :, 2]
        big = 10 ** 6
        lo_i = np.where(t, big, lum).argmin(1)
        hi_i = np.where(t, -big, lum).argmax(1)
        ar = np.arange(len(sel))
        c_lo = _to565(b[ar, lo_i, :3].astype(np.float64))
        c_hi = _to565(b[ar, hi_i, :3].astype(np.float64))
        allt = t.all(1)
        c_lo[allt] = 0
        c_hi[allt] = 0
        c0 = np.minimum(c_lo, c_hi)
        c1 = np.maximum(c_lo, c_hi)
        p0, p1 = _c565(c0), _c565(c1)
        p2 = (p0 + p1) // 2
        pal = np.stack([p0, p1, p2], 1)                       # (n, 3, 3)
        d = ((b[:, :, None, :3] - pal[:, None, :, :]) ** 2).sum(-1)   # (n, 16, 3)
        idx = d.argmin(2)
        idx[t] = 3
        bits = (idx.astype(np.uint64) << (2 * np.arange(16, dtype=np.uint64))[None, :]).sum(1)
        res = np.zeros((len(sel), 8), np.uint8)
        res[:, 0] = c0 & 255
        res[:, 1] = c0 >> 8
        res[:, 2] = c1 & 255
        res[:, 3] = c1 >> 8
        for k in range(4):
            res[:, 4 + k] = ((bits >> np.uint64(8 * k)) & np.uint64(255)).astype(np.uint8)
        out[sel] = res
    return out.tobytes()


def encode_levels(levels, fmt):
    import texkit as tk
    fmt = fmt.lower()
    if fmt == 'dxt1':
        return [encode_dxt1(l) for l in levels]
    return [tk._encode_level(l, fmt) for l in levels]


def mip_levels(img, n, alpha_levels=None):
    """img (H,W,3|4) -> n levels (uint8 RGBA) by texkit.mip_chain; alpha_levels (list of (h,w) uint8) overrides the
    alpha of each level (e.g. the donor's exact cut-out alpha)."""
    import texkit as tk
    lv = tk.mip_chain(_u8(img))[:n]
    assert len(lv) == n, 'only %d levels for %d' % (len(lv), n)
    if alpha_levels is not None:
        for i in range(n):
            lv[i] = lv[i].copy()
            lv[i][..., 3] = alpha_levels[i]
    return lv


def build_texture_bytes(img, fmt, w, h, n, donor_levels=None, donor_chunks=None, alpha='donor'):
    """Our levels in the donor's layout. alpha='donor': every level takes the donor's alpha (DXT1: its decoded
    1-bit alpha; DXT3 / DXT5: the donor's alpha half-blocks are kept byte for byte); alpha='image': ours.
    -> (list of level bytes, list of decoded intended levels)."""
    import numpy as np
    assert img.shape[0] == h and img.shape[1] == w, 'image %s, donor %dx%d' % (img.shape[:2], w, h)
    al = [l[..., 3] for l in donor_levels] if (alpha == 'donor' and donor_levels is not None) else None
    lv = mip_levels(img, n, al)
    enc = encode_levels(lv, fmt)
    if alpha == 'donor' and fmt.lower() in ('dxt3', 'dxt5') and donor_chunks is not None:
        kept = []
        for mine, theirs in zip(enc, donor_chunks):
            a = np.frombuffer(mine, np.uint8).reshape(-1, 16).copy()
            b = np.frombuffer(theirs, np.uint8).reshape(-1, 16)
            a[:, :8] = b[:, :8]
            kept.append(a.tobytes())
        enc = kept
    return enc, lv


def write_dds_like(dst, donor_path, img, alpha='donor'):
    """Write our texture with the donor's own 128-byte header and our levels in exactly its layout (size, format,
    mip count); a .png master of the intended top level beside it. -> report dict."""
    import numpy as np
    from PIL import Image
    raw = open(donor_path, 'rb').read()
    hd, dlv, dch = dds_levels(donor_path)
    n = max(1, hd['mips'])
    enc, lv = build_texture_bytes(np.asarray(img), hd['fmt'], hd['w'], hd['h'], n, dlv, dch, alpha)
    body = b''.join(enc)
    assert len(body) == len(raw) - 128
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    with open(dst, 'wb') as f:
        f.write(raw[:128] + body)
    top = lv[0].copy()
    if hd['fmt'] == 'DXT1':
        top[top[..., 3] < 128] = 0                 # what a punch-through texel decodes to
    Image.fromarray(top, 'RGBA').save(os.path.splitext(dst)[0] + '.png')
    return check_dds(dst, donor_path)


def check_dds(path, donor_path):
    """Our texture against the donor's: identical header bytes and size, every level decodes, the alpha of every
    level equals the donor's when it was kept, PSNR of the top level against the .png master (if there)."""
    import numpy as np
    from PIL import Image
    import texkit as tk
    a, b = open(path, 'rb').read(), open(donor_path, 'rb').read()
    assert a[:128] == b[:128], 'header differs from the donor %s' % donor_path
    assert len(a) == len(b), 'size differs from the donor'
    hd, lv, _ = dds_levels(path)
    _, dlv, _ = dds_levels(donor_path)
    same_alpha = all(np.array_equal(x[..., 3], y[..., 3]) for x, y in zip(lv, dlv))
    rep = dict(path=path, fmt=hd['fmt'], w=hd['w'], h=hd['h'], mips=hd['mips'], bytes=len(a), donor_alpha=same_alpha)
    mp = os.path.splitext(path)[0] + '.png'
    if os.path.isfile(mp):
        m = np.asarray(Image.open(mp).convert('RGBA')).astype(np.float64)
        d = lv[0].astype(np.float64)
        op = m[..., 3] >= 128
        mse = ((m[op][:, :3] - d[op][:, :3]) ** 2).mean() if op.any() else 0.0
        rep['psnr_rgb'] = 99.0 if mse == 0 else 10 * np.log10(255.0 ** 2 / mse)
        # a sanity gate against a broken encode (DXT1 on fine black-and-gold patterns at 128 px gives ~27 dB)
        assert rep['psnr_rgb'] >= 24, 'colour PSNR vs master only %.1f dB' % rep['psnr_rgb']
        if hd['fmt'] == 'DXT1':
            assert np.array_equal(m[..., 3] >= 128, d[..., 3] >= 128), 'DXT1 alpha differs from the master'
    if hd['mips'] > 1:
        try:
            tk.verify_dds(path, master=os.path.splitext(path)[0] + '.png' if os.path.isfile(mp) else None)
            rep['texkit_verify'] = 'OK'
        except AssertionError as e:
            rep['texkit_verify'] = 'NOTE: %s' % e
    return rep


def embedded_bytes_like(nif_path, label, img, alpha='donor'):
    """New pixel bytes for an embedded texture in exactly its layout. -> (bytes, intended levels)."""
    import numpy as np
    for e in embedded(nif_path):
        if bare(e['label']).lower() == bare(label).lower():
            n = len(e['levels'])
            dlv = decode_levels(e['bytes'], e['w'], e['h'], n, e['fmt'])
            sizes = _level_sizes(e['w'], e['h'], n, e['fmt'])
            dch, off = [], 0
            for s in sizes:
                dch.append(e['bytes'][off:off + s])
                off += s
            for (lw, lh, o), s0 in zip(e['levels'], [sum(sizes[:i]) for i in range(n)]):
                assert o == s0, 'mip offsets differ from the DXT layout'
            enc, lv = build_texture_bytes(np.asarray(img), e['fmt'], e['w'], e['h'], n, dlv, dch, alpha)
            body = b''.join(enc)
            assert len(body) == len(e['bytes'])
            return body, lv
    raise KeyError(label)


# ================================================================================================ atlas
def donor_shapes(nif_path, R=None, t=None):
    """Visible textured shapes of a model in its bind pose (nifkit.load: node transforms applied, skinning not),
    optionally turned into our canonical frame (x = side, y = front (-) to back (+), z = up): p' = p @ R + t."""
    import numpy as np
    m = nifkit.load(nif_path)
    out = []
    for s in m['shapes']:
        if s['uv'] is None or not s['props']['textures'].get('base') or s.get('hidden'):
            continue
        s = dict(s)
        if R is not None:
            R = np.asarray(R, np.float64)
            s['v'] = s['v'] @ R + (np.zeros(3) if t is None else np.asarray(t, np.float64))
            if s['n'] is not None:
                s['n'] = s['n'] @ R
        out.append(s)
    return out


def uv_islands(shape):
    """Connected UV islands of a shape: per triangle an island number, islands numbered by size (0 = largest)."""
    import numpy as np
    uv, f = shape['uv'], shape['f']
    parent = list(range(len(f)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    key = {}
    for t, tri in enumerate(f):
        for i in tri:
            k = (int(round(uv[i, 0] * 8192)), int(round(uv[i, 1] * 8192)))
            if k in key:
                ra, rb = find(t), find(key[k])
                if ra != rb:
                    parent[ra] = rb
            else:
                key[k] = t
    roots = [find(t) for t in range(len(f))]
    order = sorted(set(roots), key=lambda r: -roots.count(r))
    num = dict((r, i) for i, r in enumerate(order))
    return np.array([num[r] for r in roots], np.int64)


def texel_atlas(shapes, size, ss=4, wrap=False):
    """For a texture of size (int: square, or (w, h)): per texel the mean model-space position and normal of the
    surface it paints (several triangles may share texels - mirrored halves - so x is folded to |x| and N.x to
    |N.x|), and coverage. wrap=True: uvs outside 0..1 are folded back (tiling textures).
    -> dict(P (h,w,3), N (h,w,3), inward (h,w): N.x towards the midline (+1 = faces the midline, e.g. the inside of
    a leg), cov (h,w) 0..1, hits, face / shape / island (first triangle's) or -1, shape_ids per texel)."""
    import numpy as np
    import texkit as tk
    w, h = (size, size) if isinstance(size, int) else size
    S = max(w, h) * ss
    kx, ky = S // w, S // h
    accP = np.zeros((S, S, 3))
    accN = np.zeros((S, S, 3))
    accI = np.zeros((S, S))
    cnt = np.zeros((S, S))
    face = np.full((S, S), -1, np.int64)
    shp = np.full((S, S), -1, np.int64)
    isl = np.full((S, S), -1, np.int64)
    for si, s in enumerate(shapes):
        v, n, uv, f = s['v'], s['n'], s['uv'], s['f']
        il = uv_islands(s)
        if wrap:
            uvw = uv - np.floor(uv)
            uvw = np.where(uvw >= 1.0, uvw - 1e-6, uvw)
        else:
            uvw = uv - np.floor(uv.min(0))
        rows, cols, bary, fc = tk._raster_uv(uvw, f, S)
        P = (v[f[fc]] * bary[:, :, None]).sum(1)
        N = (n[f[fc]] * bary[:, :, None]).sum(1)
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
        inward = -np.sign(P[:, 0]) * N[:, 0]
        P[:, 0] = np.abs(P[:, 0])
        N[:, 0] = np.abs(N[:, 0])
        np.add.at(accP, (rows, cols), P)
        np.add.at(accN, (rows, cols), N)
        np.add.at(accI, (rows, cols), inward)
        np.add.at(cnt, (rows, cols), 1)
        first = face[rows, cols] < 0
        face[rows[first], cols[first]] = fc[first]
        shp[rows[first], cols[first]] = si
        isl[rows[first], cols[first]] = il[fc[first]] + 1000 * si
    m = cnt > 0
    cov = m.reshape(h, ky, w, kx).mean((1, 3))
    wt = np.maximum(cnt.reshape(h, ky, w, kx).sum((1, 3)), 1e-9)
    P = accP.reshape(h, ky, w, kx, 3).sum((1, 3)) / wt[..., None]
    N = accN.reshape(h, ky, w, kx, 3).sum((1, 3)) / wt[..., None]
    N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12)
    inw = accI.reshape(h, ky, w, kx).sum((1, 3)) / wt
    hits = cnt.reshape(h, ky, w, kx).max((1, 3))
    isub = isl.reshape(h, ky, w, kx).transpose(0, 2, 1, 3).reshape(h, w, kx * ky)
    island = np.full((h, w), -1, np.int64)
    best = np.zeros((h, w), np.int64)
    for i in np.unique(isl[isl >= 0]):
        c = (isub == i).sum(2)
        upd = c > best
        island[upd] = i
        best = np.maximum(best, c)
    return dict(P=P, N=N, inward=inw, cov=cov, hits=hits, face=face[::ky, ::kx], shape=shp[::ky, ::kx],
                island=island)


def bleed(img, mask, n=8):
    """Grow the colours of the covered texels (mask) into the uncovered ones (n steps), so filtering and mip levels
    do not pull unrelated colours into the seams."""
    import texkit as tk
    return tk._bleed(img, mask, n)


# ================================================================================================ painting
def upsample(img, size):
    """Donor texture (H,W,3|4 uint8) -> float RGB 0..1 at size (int = square, or (w, h)), bicubic."""
    import numpy as np
    from PIL import Image
    w, h = (size, size) if isinstance(size, int) else size
    im = Image.fromarray(np.ascontiguousarray(img[..., :3]))
    return np.asarray(im.resize((w, h), Image.BICUBIC), np.float64) / 255.0


def upsample_alpha(img, size):
    import numpy as np
    from PIL import Image
    w, h = (size, size) if isinstance(size, int) else size
    im = Image.fromarray(np.ascontiguousarray(img[..., 3]))
    return np.asarray(im.resize((w, h), Image.BILINEAR), np.float64) / 255.0


def downsample(img, w, h):
    """Box filter an (H,W,C) float image down to (h, w) (integer factors)."""
    H, W = img.shape[:2]
    return img.reshape(h, H // h, w, W // w, -1).mean((1, 3))


def gblur(a, sigma):
    """Separable gaussian blur of a 2D array (reflect at the borders)."""
    import numpy as np
    r = max(1, int(3 * sigma))
    x = np.arange(-r, r + 1)
    k = np.exp(-0.5 * (x / sigma) ** 2)
    k /= k.sum()
    out = np.pad(a, r, mode='reflect')
    out = np.apply_along_axis(lambda m: np.convolve(m, k, 'valid'), 0, out)
    out = np.apply_along_axis(lambda m: np.convolve(m, k, 'valid'), 1, out)
    return out


def masked_blur(a, mask, sigma):
    """Blur only over the masked texels (normalised convolution), so islands do not take in the background."""
    import numpy as np
    m = mask.astype(np.float64)
    num = gblur(a * m, sigma)
    den = gblur(m, sigma)
    return np.where(den > 1e-6, num / np.maximum(den, 1e-6), a)


def luminance(rgb):
    return rgb[..., 0] * 0.30 + rgb[..., 1] * 0.59 + rgb[..., 2] * 0.11


def shading(rgb, mask, sigma, ref_mask=None, detail_pow=0.6, detail_clip=(0.6, 1.45), broad_pow=0.35,
            broad_clip=(0.65, 1.45)):
    """Split a donor texture's luminance into fur DETAIL (L / local mean: strokes, small creases) and BROAD painted
    shading (local mean / the reference region's median: the painter's form shading and occlusion), both softened.
    -> (detail, broad, L) arrays; a repaint is colour * broad * detail."""
    import numpy as np
    L = luminance(rgb)
    Lb = masked_blur(L, mask, sigma)
    detail = np.clip((L + 0.05) / (Lb + 0.05), *detail_clip) ** detail_pow
    ref = np.median(Lb[(ref_mask if ref_mask is not None else mask) > 0])
    broad = np.clip((Lb + 0.05) / (ref + 0.05), *broad_clip) ** broad_pow
    return detail, broad, L


def smooth(e0, e1, x):
    import numpy as np
    t = np.clip((np.asarray(x, np.float64) - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def blob(P, centre, radii, soft=0.6):
    """Soft ellipsoid mask in model space: 1 inside (normalised radius < 1 - soft/2), 0 beyond 1 + soft/2."""
    import numpy as np
    q = (P - np.asarray(centre, np.float64)) / np.asarray(radii, np.float64)
    r = np.sqrt((q ** 2).sum(-1))
    return smooth(1 + soft / 2, 1 - soft / 2, r)


def capsule(P, a, b, radius, soft=0.6):
    """Soft capsule mask around the segment a-b (model space)."""
    import numpy as np
    a = np.asarray(a, np.float64)
    b = np.asarray(b, np.float64)
    ab = b - a
    t = np.clip(((P - a) * ab).sum(-1) / (ab @ ab), 0, 1)
    d = np.sqrt(((P - (a + t[..., None] * ab)) ** 2).sum(-1)) / radius
    return smooth(1 + soft / 2, 1 - soft / 2, d)


def lay(col, colour, mask):
    """Paint colour (rgb 0..255 tuple or (H,W,3) 0..1 array) over col where mask (0..1)."""
    import numpy as np
    c = np.asarray(colour, np.float64)
    if c.ndim == 1 and c.max() > 1.0:
        c = c / 255.0
    m = np.clip(mask, 0, 1)[..., None]
    return col * (1 - m) + c * m


def rgb(h):
    import numpy as np
    return np.array(h, np.float64) / 255.0


def mix3(a, b, c, t):
    """Colour ramp a (t=0) -> b (t=0.5) -> c (t=1) over a (H,W) field t; a, b, c rgb 0..1."""
    import numpy as np
    t = np.clip(t, 0, 1)[..., None]
    lo = a + (b - a) * np.clip(t * 2, 0, 1)
    return np.where(t < 0.5, lo, b + (c - b) * np.clip(t * 2 - 1, 0, 1))


def fbm3(P, scale, octaves=3, seed=0):
    """texkit.fbm over an (H,W,3) position field."""
    import texkit as tk
    sh = P.shape[:2]
    return tk.fbm(P.reshape(-1, 3), scale, octaves, seed).reshape(sh)


def worley3(P, cell, seed=0, jitter=0.85):
    """3D cellular noise over an (H,W,3) position field with feature points on a jittered grid of `cell` units:
    -> (F1, F2, id) distances to the nearest / second nearest point (model units) and the nearest point's hash
    0..1. Patterns made from it (rosettes, blotches, scales) are continuous across UV seams because they live in
    model space."""
    import numpy as np
    import texkit as tk
    sh = P.shape[:-1]
    p = P.reshape(-1, 3) / cell
    i0 = np.floor(p).astype(np.int64)
    best1 = np.full(len(p), np.inf)
    best2 = np.full(len(p), np.inf)
    bid = np.zeros(len(p))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = i0 + np.array([dx, dy, dz])
                jit = np.stack([tk._hash3(c[:, 0], c[:, 1], c[:, 2], seed + k * 7919) for k in range(3)], 1)
                q = c + 0.5 + (jit - 0.5) * jitter
                d = np.sqrt(((p - q) ** 2).sum(1)) * cell
                hid = tk._hash3(c[:, 0], c[:, 1], c[:, 2], seed + 31337)
                closer = d < best1
                best2 = np.where(closer, best1, np.minimum(best2, d))
                bid = np.where(closer, hid, bid)
                best1 = np.where(closer, d, best1)
    return best1.reshape(sh), best2.reshape(sh), bid.reshape(sh)


def surface_points(shapes, spacing, seed=0, where=None, half=True):
    """Feature points spread evenly over the model's SURFACE (dart throwing: candidates sampled by triangle area,
    accepted when no accepted point lies within 0.8 x spacing). half=True samples the x >= 0 half only and folds
    x to |x|, matching texel_atlas' folded positions (a symmetric coat). where(P) -> bool filters candidates.
    -> (n, 3) points."""
    import numpy as np
    rng = np.random.default_rng(seed)
    tris = []
    for s in shapes:
        v, f = s['v'], s['f']
        t = v[f]
        if half:
            t = t[t[:, :, 0].mean(1) >= -1e-6]
        tris.append(t)
    T = np.concatenate(tris)
    area = 0.5 * np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)
    n_cand = int(max(200, 12 * area.sum() / spacing ** 2))
    pick = rng.choice(len(T), n_cand, p=area / area.sum())
    r1, r2 = rng.random(n_cand), rng.random(n_cand)
    s1 = np.sqrt(r1)
    C3 = (T[pick, 0] * (1 - s1)[:, None] + T[pick, 1] * (s1 * (1 - r2))[:, None] + T[pick, 2] * (s1 * r2)[:, None])
    if half:
        C3[:, 0] = np.abs(C3[:, 0])
    if where is not None:
        C3 = C3[where(C3)]
    acc = []
    cell = spacing * 0.8
    grid = {}
    for p in C3:
        key = tuple(np.floor(p / cell).astype(int))
        ok = True
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for q in grid.get((key[0] + dx, key[1] + dy, key[2] + dz), ()):
                        if ((p - q) ** 2).sum() < cell * cell:
                            ok = False
                            break
                    if not ok:
                        break
                if not ok:
                    break
            if not ok:
                break
        if ok:
            acc.append(p)
            grid.setdefault(key, []).append(p)
    return np.array(acc)


def surface_worley(P, pts, chunk=20000):
    """Distances from every texel position (H,W,3) to the nearest and second-nearest surface point and the nearest
    one's index: (F1, F2, idx) - a cellular pattern that lives on the skin (continuous across UV seams)."""
    import numpy as np
    sh = P.shape[:-1]
    Q = P.reshape(-1, 3)
    F1 = np.empty(len(Q))
    F2 = np.empty(len(Q))
    idx = np.empty(len(Q), np.int64)
    pp = (pts ** 2).sum(1)
    for a in range(0, len(Q), chunk):
        q = Q[a:a + chunk]
        d = np.maximum((q ** 2).sum(1)[:, None] - 2 * q @ pts.T + pp[None, :], 0)
        part = np.argpartition(d, 1, axis=1)[:, :2]
        d0 = np.take_along_axis(d, part, 1)
        o = np.argsort(d0, 1)
        part = np.take_along_axis(part, o, 1)
        d0 = np.take_along_axis(d0, o, 1)
        F1[a:a + chunk] = np.sqrt(d0[:, 0])
        F2[a:a + chunk] = np.sqrt(d0[:, 1])
        idx[a:a + chunk] = part[:, 0]
    return F1.reshape(sh), F2.reshape(sh), idx.reshape(sh)


def island_of(A, probes):
    """{role: island number} from probe points in texel coordinates of the atlas (x, y) - asserts they hit."""
    import numpy as np
    out = {}
    isl = A['island']
    h, w = isl.shape
    for role, (x, y) in probes.items():
        x, y = int(x), int(y)
        i = int(isl[y, x])
        r = 1
        while i < 0 and r <= max(2, w // 40):          # the nearest covered texel within a few texels
            ys, xs = np.mgrid[max(0, y - r):min(h, y + r + 1), max(0, x - r):min(w, x + r + 1)]
            hit = isl[ys, xs] >= 0
            if hit.any():
                d = (ys - y) ** 2 + (xs - x) ** 2
                d = np.where(hit, d, 10 ** 9)
                j = np.unravel_index(d.argmin(), d.shape)
                i = int(isl[ys[j], xs[j]])
            r += 1
        assert i >= 0, 'probe %s at (%s, %s) hits no island' % (role, x, y)
        out[role] = i
    return out


# ================================================================================================ build + check
def build_reskin(spec, out_dir):
    """spec = dict(
         key, art (donor art define), donor_rel (the donor model's game folder), donor_dir (extracted copy),
         nifs = [(donor nif, our nif)],
         external = {donor texture: (our texture, image (H,W,3|4) float or uint8, alpha 'donor' | 'image')},
         embedded = {donor label: (our label, image, alpha)},
         copies = [donor textures copied unchanged beside our model (it finds them in its own folder)],
         notes = [...])
    Writes our textures (the donor's header + our levels), the copies, our models (make_copy), manifest.json and
    report.txt; then check_reskin() on the result. -> report lines."""
    import shutil
    os.makedirs(out_dir, exist_ok=True)
    lines = ['re-skin %s (donor %s)' % (spec['key'], spec['art'])]
    names = {}
    for old, (new, img, alpha) in spec.get('external', {}).items():
        r = write_dds_like(os.path.join(out_dir, new), os.path.join(spec['donor_dir'], old), img, alpha)
        names[old] = new
        lines.append('texture %s: %dx%d %s, %d mip levels, %d bytes; header and size = donor %s; alpha %s; PSNR vs '
                     'master %.1f dB' % (new, r['w'], r['h'], r['fmt'], r['mips'], r['bytes'], old,
                                         'the donor\'s' if r['donor_alpha'] else 'ours', r.get('psnr_rgb', 0)))
    for old in spec.get('copies', []):
        shutil.copyfile(os.path.join(spec['donor_dir'], old), os.path.join(out_dir, old))
        lines.append('texture %s: the donor\'s, copied unchanged (the model finds it beside itself)' % old)
    pix = {}
    emb_new = {}
    for old, (new, img, alpha) in spec.get('embedded', {}).items():
        src0 = os.path.join(spec['donor_dir'], spec['nifs'][0][0])
        body, lv = embedded_bytes_like(src0, old, img, alpha)
        pix[old] = body
        names[old] = new
        emb_new[old] = new
        from PIL import Image
        top = lv[0].copy()
        Image.fromarray(top, 'RGBA').save(os.path.join(out_dir, '_embedded_%s.png' % os.path.splitext(new)[0]))
        lines.append('embedded texture %s -> %s: %dx%d, %d levels, %d bytes, same layout as the donor\'s' % (
            old, new, top.shape[1], top.shape[0], len(lv), len(body)))
    for old, new in spec['nifs']:
        src = os.path.join(spec['donor_dir'], old)
        mine = dict((k, v) for k, v in pix.items() if any(bare(e['label']).lower() == bare(k).lower()
                                                           for e in embedded(src)))
        rep = make_copy(src, os.path.join(out_dir, new), names, mine)
        lines.append('model %s: copy of %s (%d -> %d bytes); names %s; embedded pixels replaced in %d block(s); '
                     'field by field nothing else differs' % (
                         new, old, rep['size_donor'], rep['size_copy'],
                         ', '.join('%s -> %s' % (o, n) for _, o, n, _ in rep['changed']) or 'none',
                         len(rep['pixels'])))
    man = dict(key=spec['key'], art=spec['art'], donor_rel=spec['donor_rel'], nifs=spec['nifs'],
               external=dict((k, v[0]) for k, v in spec.get('external', {}).items()),
               embedded=emb_new, copies=list(spec.get('copies', [])))
    with open(os.path.join(out_dir, 'manifest.json'), 'w', encoding='utf-8') as f:
        json.dump(man, f, indent=1)
    lines += check_reskin(man, out_dir, out_dir)
    lines += list(spec.get('notes', []))
    with open(os.path.join(out_dir, 'report.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    return lines


def files_of(man):
    if man.get('second'):                               # a body of its own since December 2026 (animal_v2.py)
        return list(man['second']['files'])
    return [n for _, n in man['nifs']] + list(man['external'].values()) + list(man['copies'])


def check_reskin(man, folder_, out_dir):
    """Check a re-skin folder (the out folder or the staged copy) against the donor: every model a copy that
    differs only as meant, geometry checks as the donor's, every texture it names beside it, our textures with the
    donor's header / size / layout, copies byte-identical to the donor's, and (when folder_ != out_dir) every file
    byte-identical to the out folder's. -> lines; raises on any failure."""
    import filecmp
    import numpy as np
    ddir = os.path.join(DONORS, man['art'])
    lines = []
    for f in files_of(man):
        p = os.path.join(folder_, f)
        assert os.path.isfile(p), 'missing %s' % p
        if os.path.normcase(os.path.abspath(folder_)) != os.path.normcase(os.path.abspath(out_dir)):
            assert filecmp.cmp(p, os.path.join(out_dir, f), shallow=False), '%s differs from %s' % (p, out_dir)
    if man.get('second'):
        # December 2026: no longer a copy of the donor but a body (or a card) of its own, made by man['second']['scene'] with
        # animal_v2.py and put here by install_v2.py (which writes and removes this entry): every model reads, every texture is there
        import animal_v2
        extra = sorted(f for f in os.listdir(folder_) if f.lower().endswith(('.nif', '.dds')) and f not in files_of(man))
        assert not extra, 'unexpected files %s' % extra
        return ['check %s: second version (%s), %d triangles, %d files' % (man['key'], man['second']['scene'], animal_v2.check(folder_)['tris'], len(files_of(man)))]
    for old, new in man['nifs']:
        d, c = os.path.join(ddir, old), os.path.join(folder_, new)
        pc, pd, verdict = verify_pair(d, c)
        assert verdict == 'OK', verdict
        donor, copy = read_nif(d), read_nif(c)
        diffs = nifkit.compare(donor, copy, ignore=IGNORE_PIX)
        assert all('NiSourceTexture.file_name' in x for x in diffs), diffs
        npix = 0
        for a, b in zip(list(donor.blocks), list(copy.blocks)):
            if type(a).__name__ == 'NiPixelData' and _flat_pixels(a) != _flat_pixels(b):
                npix += 1
        assert npix == len([1 for e in embedded(d) if e['label'] in man['embedded']])
        tl = check_textures(c, man['donor_rel'])
        rep = nifkit.verify(c, check_textures=False) if not pc else None
        lines.append('check %s: %s; %d name(s) and %d embedded texture(s) differ from %s; textures: %s' % (
            new, ('verify OK, %d triangles' % rep['tris']) if rep else 'verify: only the donor\'s own findings (%s)'
            % '; '.join(pc), len(diffs), npix, old, '; '.join(tl)))
    for old, new in man['external'].items():
        r = check_dds(os.path.join(folder_, new), os.path.join(ddir, old))
        lines.append('check %s: %dx%d %s, %d mips, %d bytes, header = donor %s, alpha %s%s' % (
            new, r['w'], r['h'], r['fmt'], r['mips'], r['bytes'], old, 'as the donor' if r['donor_alpha'] else 'ours',
            ', texkit.verify_dds %s' % r['texkit_verify'] if 'texkit_verify' in r else ''))
    for old in man['copies']:
        assert filecmp.cmp(os.path.join(folder_, old), os.path.join(ddir, old), shallow=False), old
        lines.append('check %s: byte-identical to the donor\'s' % old)
    return lines


def stage(out_dir):
    """Copy a finished re-skin (manifest.json in out_dir) to staging/WA/Assets/art/Units/Horizons/Animals/<key>/ and
    check the COPIES. Only the files of the manifest are copied (no png, no manifest)."""
    import shutil
    man = json.load(open(os.path.join(out_dir, 'manifest.json'), encoding='utf-8'))
    check_reskin(man, out_dir, out_dir)                 # the sources must pass first
    dst = os.path.join(STAGE, man['key'])
    os.makedirs(dst, exist_ok=True)
    for f in os.listdir(dst):
        assert f in files_of(man), 'unexpected file %s in %s' % (f, dst)
    for f in files_of(man):
        shutil.copyfile(os.path.join(out_dir, f), os.path.join(dst, f))
    lines = check_reskin(man, dst, out_dir)
    return dst, lines


def art_paths(man):
    """The art define paths of a staged re-skin: {NIF: ..., SHADERNIF: ...} (SHADERNIF = the shader model when the
    donor has its own, else the same model)."""
    nifs = [n for _, n in man['nifs']]
    base = '%s/%s/' % (RESKIN_DIR, man['key'])
    fx = [n for n in nifs if n.lower().endswith('_fx.nif')]
    plain = [n for n in nifs if not n.lower().endswith('_fx.nif')]
    return {'NIF': base + plain[0], 'SHADERNIF': base + (fx[0] if fx else plain[0])}


# ================================================================================================ pictures
def _model(nif, sc, label=''):
    """preview.Model with embedded textures decoded (the previewer itself only loads files beside the model)."""
    import numpy as np
    import preview as pv
    m = pv.Model(nif, sc, (0, 0, 0), label=label)
    emb = dict((bare(e['label']).lower(), e) for e in embedded(nif))
    for s in m.shapes:
        tn = s.get('tex_name')
        if tn and bare(tn).lower() in emb:
            e = emb[bare(tn).lower()]
            lv = decode_levels(e['bytes'], e['w'], e['h'], len(e['levels']), e['fmt'])
            s['tex'] = [l.astype(np.float32) / 255.0 for l in lv]
    return m


VIEWS = ('side', 'other_side', 'three_quarter', 'front', 'top', 'below')


def _camera(vname, span, zc, W, H):
    import preview as pv
    d = span * 4.0
    if vname == 'side':              # from the east (+x), nearly level
        return pv.Camera((d, 0, zc + d * 0.12), (0, 0, zc), W, H, ortho_halfh=span * 0.36)
    if vname == 'other_side':        # from the west
        return pv.Camera((-d, 0, zc + d * 0.12), (0, 0, zc), W, H, ortho_halfh=span * 0.36)
    if vname == 'three_quarter':     # from the south-east, about 40 degrees down (roughly the game's camera)
        return pv.Camera((d * 0.55, -d * 0.85, zc + d * 0.85), (0, 0, zc), W, H, ortho_halfh=span * 0.4)
    if vname == 'front':             # from the south (-y, where the head of most donors points)
        return pv.Camera((0, -d, zc + d * 0.2), (0, 0, zc), W, H, ortho_halfh=span * 0.36)
    if vname == 'back':
        return pv.Camera((0, d, zc + d * 0.2), (0, 0, zc), W, H, ortho_halfh=span * 0.36)
    if vname == 'top':
        return pv.Camera((0, 0, zc + d), (0, 0, zc), W, H, ortho_halfh=span * 0.55)
    if vname == 'below':             # from under the animal (no ground drawn)
        return pv.Camera((0.01, -d * 0.25, zc - d), (0, 0, zc), W, H, ortho_halfh=span * 0.55)
    raise KeyError(vname)


def turntable(items, out_png, title='', terrain='grassland', views=VIEWS, game=True, cell=(300, 220), focus=None,
              game_yaw=90.0, frame=None):
    """items: [(nif path, scale, label)] or [(nif, scale, label, R)] with R a row-vector rotation into the
    canonical frame (head -y, up +z). One row per view; per row one cell per item, every item alone in front of the
    same camera (ortho, the model centred). game=True adds a last row: all items side by side on the terrain under
    preview.py's game-zoom camera (a plot about 120 px wide), 200 units apart, turned game_yaw degrees."""
    import numpy as np
    from PIL import Image, ImageDraw
    import preview as pv
    ss = 2
    cw, ch = cell
    models = []

    def turn(m, R):
        if R is None:
            return
        R = np.asarray(R, np.float64)
        for s in m.shapes:
            s['v'] = s['v'] @ R
            if s['n'] is not None:
                s['n'] = s['n'] @ R

    for it in items:
        nif, sc, label = it[:3]
        m = _model(nif, sc, label)
        if getattr(it, 'exclude', None):
            m.shapes = [s for s in m.shapes if s['name'] not in it.exclude]
        turn(m, it[3] if len(it) > 3 else None)
        allv = np.vstack([s['v'] for s in m.shapes])
        c = (allv.min(0) + allv.max(0)) / 2
        if focus is not None:        # close-up: focus = ((x, y, z) in the model's own canonical units, span)
            c = np.asarray(focus[0], np.float64) * sc
        for s in m.shapes:
            s['v'] = s['v'] - np.array([c[0], c[1], 0.0])
        models.append((m, allv - np.array([c[0], c[1], 0.0])))
    span = max(max(a.max(0)[:2] - a.min(0)[:2]) for _, a in models)
    zc = float(np.mean([(a[:, 2].max() + a[:, 2].min()) for _, a in models])) * 0.5
    if frame is not None:
        span, zc = frame
    if focus is not None:
        span = focus[1]
        zc = focus[0][2] * items[0][1]
    rows = []
    for vname in views:
        cells = []
        for m, _ in models:
            cam = _camera(vname, span, zc, cw * ss, ch * ss)
            img = pv.render([m], cam, terrain, grid=False, ground=False)
            cells.append(pv._to_im(img.reshape(ch, ss, cw, ss, 3).mean((1, 3))))
        rows.append((vname, cells))
    if game:
        placed = []
        n = len(models)
        a = np.radians(game_yaw)
        Rg = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1.0]])   # row vectors: p @ R
        for i, it in enumerate(items):
            nif, sc, label = it[:3]
            m = _model(nif, sc, label)
            if getattr(it, 'exclude', None):
                m.shapes = [s for s in m.shapes if s['name'] not in it.exclude]
            turn(m, it[3] if len(it) > 3 else None)
            off = np.array([(i - (n - 1) / 2.0) * 200.0, 0, 0])
            for s in m.shapes:
                s['v'] = s['v'] @ Rg + off
                if s['n'] is not None:
                    s['n'] = s['n'] @ Rg
            placed.append(m)
        d = 1700.0
        gw, gh = max(cw * n, 520), 300
        for _ in range(3):
            cam = pv.oblique(target=(0, 0, 0), dist=d, pitch=50, W=gw * ss, H=gh * ss, fov=40)
            p = cam.project(np.array([[-pv.PLOT / 2, 0, 0], [pv.PLOT / 2, 0, 0]]))
            d *= (abs(p[0][1] - p[0][0]) / ss) / 120.0
        img = pv.render(placed, cam, terrain)
        rows.append(('game zoom on %s (plot about 120 px; items 200 units apart, left to right, turned %g degrees)' %
                     (terrain, game_yaw), [pv._to_im(img.reshape(gh, ss, gw, ss, 3).mean((1, 3)))]))
    pad = 6
    Wt = max(sum(c.width for c in cells) + pad * (len(cells) + 1) for _, cells in rows)
    Ht = 22 + sum(max(c.height for c in cells) + 16 + pad for _, cells in rows)
    sheet = Image.new('RGB', (Wt, Ht), (30, 32, 36))
    dr = ImageDraw.Draw(sheet)
    dr.text((pad, 4), (title + '   |   ' if title else '') + '   /   '.join(it[2] for it in items), fill=(235, 235, 235))
    y = 22
    for name, cells in rows:
        dr.text((pad, y), name, fill=(200, 200, 200))
        x = pad
        for c in cells:
            sheet.paste(c, (x, y + 14))
            x += c.width + pad
        y += max(c.height for c in cells) + 16 + pad
    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    sheet.save(out_png)
    return out_png


def art_scale(art_type):
    """fScale of an art define: ours from the staged WA file, a donor's from WA's snapshot."""
    import xml.etree.ElementTree as ET
    for p in (os.path.join(HZ, 'staging', 'WA', 'Modules', 'Horizons', 'Horizons_WA_CIV4ArtDefines_Unit.xml'),
              os.path.join(HZ, 'staging', 'WA', '_work', 'donors_wa.snapshot')):
        for e in ET.parse(p).getroot().iter('UnitArtInfo'):
            if e.findtext('Type') == art_type:
                return float(e.findtext('fScale'))
    raise KeyError(art_type)


def donor_image(nif, donor_dir, tex):
    """Level 0 of a donor texture (embedded in the model or the file beside it) -> (h,w,4) uint8, 'embedded'|'file'."""
    for e in embedded(nif):
        if bare(e['label']).lower() == bare(tex).lower():
            return decode_levels(e['bytes'], e['w'], e['h'], len(e['levels']), e['fmt'])[0], 'embedded'
    hd, lv, _ = dds_levels(os.path.join(donor_dir, tex))
    return lv[0], 'file'


def run_scene(cfg, paint, previews=True):
    """Paint and build one re-skin.
    cfg = dict(key, art (donor art define), donor_rel, nifs [(donor, ours)], textures {donor tex: (our tex, factor)},
               copies [..], wrap (atlas uv wrap), ss (atlas supersampling), shading_from {donor tex: (art, tex)}
               (another game texture of the same layout to take the shading from), focus ((x,y,z), span) for a
               close-up sheet, notes [..], exclude [shape names left out of the atlas and previews])
    paint(tex, ctx) -> (H,W,3) RGB or (H,W,4) RGBA float at the work size (factor x the donor's), where
               ctx = dict(src (H,W,3) donor colour, alpha (H,W) donor alpha, A atlas, donor (level 0 uint8),
                          k factor, w/h donor size). RGBA = our own alpha (cut-outs), RGB = the donor's alpha.
    -> report lines."""
    import numpy as np
    key = cfg['key']
    out = os.path.join(OUT, 'hz_r8_wa_' + key)
    ddir = os.path.join(DONORS, cfg['art'])
    nif0 = os.path.join(ddir, cfg['nifs'][0][0])
    shapes = [s for s in donor_shapes(nif0) if s['name'] not in cfg.get('exclude', ())]
    external, emb = {}, {}
    for tex, (ours, k) in cfg['textures'].items():
        lv0, kind = donor_image(nif0, ddir, tex)
        h, w = lv0.shape[:2]
        W, H = w * k, h * k
        shade_src = lv0
        if tex in cfg.get('shading_from', {}):
            a2, t2 = cfg['shading_from'][tex]
            shade_src = dds_levels(os.path.join(DONORS, a2, t2))[1][0]
            assert shade_src.shape == lv0.shape
        src = upsample(shade_src, (W, H))
        alpha = upsample_alpha(lv0, (W, H))
        sh = [s for s in shapes if bare(s['props']['textures']['base'][0]).lower() == bare(tex).lower()]
        A = texel_atlas(sh, (W, H), ss=cfg.get('ss', 2), wrap=cfg.get('wrap', False))
        ctx = dict(src=src, alpha=alpha, A=A, donor=lv0, k=k, w=w, h=h, tex=tex, shapes=sh, all_shapes=shapes)
        img = np.asarray(paint(tex, ctx), np.float64)
        own_alpha = img.shape[2] == 4
        cov = A['cov'] > 0
        if own_alpha:              # colour AND alpha grow into the unused texels (filtering reads them at edges)
            rgba = bleed(img[..., :4].copy(), cov, 4 * k)
            small = downsample(rgba, w, h)
        else:
            rgb = bleed(np.concatenate([img[..., :3], np.ones((H, W, 1))], -1), cov, 4 * k)[..., :3]
            small = downsample(rgb, w, h)
        mode = 'image' if own_alpha else 'donor'
        os.makedirs(os.path.join(out, '_look'), exist_ok=True)
        from PIL import Image
        Image.fromarray(np.clip(np.round(img[..., :3] * 255), 0, 255).astype(np.uint8)).save(
            os.path.join(out, '_look', 'paint_%s.png' % os.path.splitext(ours)[0]))
        if kind == 'embedded':
            emb[tex] = (ours, small, mode)
        else:
            external[tex] = (ours, small, mode)
    spec = dict(key=key, art=cfg['art'], donor_rel=cfg['donor_rel'], donor_dir=ddir, nifs=cfg['nifs'],
                external=external, embedded=emb, copies=cfg.get('copies', []), notes=cfg.get('notes', []))
    lines = build_reskin(spec, out)
    if previews:
        sc = cfg.get('preview_scale') or art_scale('ART_DEF_UNIT_HZ_' + key.upper())
        mine = os.path.join(out, cfg['nifs'][0][1])
        items = [(nif0, sc, 'donor %s' % cfg['art'].replace('ART_DEF_UNIT_', '')), (mine, sc, 'hz_' + key)]
        items += cfg.get('extra_items', [])
        if cfg.get('exclude'):
            items = [_Filtered(it, cfg['exclude']) for it in items]
        lines.append('sheet: ' + turntable(items, os.path.join(out, 'sheet_%s.png' % key), title='hz_%s at fScale %g' %
                                           (key, sc), terrain=cfg.get('terrain', 'grassland')))
        if cfg.get('focus'):
            lines.append('close-up: ' + turntable(items[:2], os.path.join(out, 'closeup_%s.png' % key),
                                                  title='hz_%s close-up' % key,
                                                  views=('front', 'side', 'three_quarter', 'top'), game=False,
                                                  cell=(300, 240), focus=cfg['focus']))
    with open(os.path.join(out, 'report.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    return lines


class _Filtered(tuple):
    """A turntable item whose model leaves out some shapes (e.g. the whale's wave sheets)."""
    def __new__(cls, it, exclude):
        t = tuple.__new__(cls, it)
        t.exclude = tuple(exclude)
        return t


def finish_reskin(name, donor_dir, nif_map, tex_map, images, out_dir, notes=(), key=None, art=None, donor_rel=None):
    """Kept for the puma scene: external textures only, alpha from the donor."""
    spec = dict(key=key or name.replace('hz_', ''), art=art or os.path.basename(donor_dir), donor_rel=donor_rel,
                donor_dir=donor_dir, nifs=nif_map,
                external=dict((old, (new, images[new], 'donor')) for old, new in tex_map.items()), notes=notes)
    return build_reskin(spec, out_dir)


if __name__ == '__main__':
    # python _r8_gfx_animals_common.py where <rel> ... | folder <rel dir> | textures <nif>
    cmd = sys.argv[1]
    if cmd == 'where':
        for r in sys.argv[2:]:
            print(r, where(r))
    elif cmd == 'folder':
        for r in sys.argv[2:]:
            for k in folder(r):
                print('%-70s %s' % (k, where(k)[0]))
    elif cmd == 'textures':
        for p in sys.argv[2:]:
            print(p, nif_textures(p))
