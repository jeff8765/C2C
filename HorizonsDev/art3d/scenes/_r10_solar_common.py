# -*- coding: utf-8 -*-
"""Round 10 "Strata", model group A (agent r10-art-a): shared code of the five solar ground models
(A1 Solar Panels, A2 Photovoltaic Park, A3 Tandem-Cell Solar Park, A4 Colony Solar Array, A5 Rectenna Field).
Private to this group; the kit's own modules are not changed (Atlas / Builder / camera helpers are imported read-only
from round 8's improvement helpers).

Every Type is THREE separate pieces for the front band of a tile (plan section 7, home BAND):
    sw = grid (-4, -4)   s = grid (0, -4)   se = grid (4, -4)      (1 grid unit = about 15 world units)
Each piece is its own NIF with its origin at its own centre on the ground, so that the plot-art file can place it
on its own and the terrain under each piece decides its height. A fourth NIF, <name>.nif, holds the three pieces at
their band positions around the PLOT centre: it is the art define's model (pedia, the fall-back drawing, a single
ArtRef at translate 0,0 if the plot-art file does not take the three pieces).

Files per Type in art3d/out/r10/<name>/:
    <name>.nif  <name>_sw.nif  <name>_s.nif  <name>_se.nif  <name>.dds (+ .png master)
    <name>_preview.png (plot beside a mine / a town / a vertical farm, game zoom, rough ground, terrains)
    report.txt (counts, bounds, what was verified)

Rules kept (plan section 7, art3d README "no slabs"): no plate and no flat base; every post and block runs on down to
BASE (-40) below the origin, so a piece on falling ground never shows a floating foot; panels start at least 3
above the origin (flat plots vary +-2); rows have gaps through which the ground shows; pieces stay 10 units clear of
the centre square (|y| < 30 of the plot).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART3D = os.path.dirname(HERE)
if ART3D not in sys.path:
    sys.path.insert(0, ART3D)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402
import preview  # noqa: E402
import texkit as tk  # noqa: E402
from _r8_gfx_improvements_common import Atlas, Builder, quad_uv, rect_uv, _game_cam, _render, _sheet, h1  # noqa: E402,F401
from _r8_gfx_improvements_common import box_mask as box  # noqa: E402,F401  box(U, V, u0, u1, v0, v1) -> 0 / 1 mask

OUT = os.path.join(ART3D, 'out', 'r10')
LIVE = os.path.join(OUT, '_live')
PLOT = 180.0
GRID = 15.0
BASE = -40.0          # legs / walls run this far below the origin: on a hill the ground under a piece can fall
                      # 20+ units (rc3_gfx2 d1_h_close showed -14 legs ending in the air)
PIECES = ('sw', 's', 'se')
PIECE_GRID = {'sw': (-4.0, -4.0), 's': (0.0, -4.0), 'se': (4.0, -4.0)}


def C(h):
    return np.asarray(tk.C(h), np.float64)


# ================================================================================================ geometry
def _v2(a):
    a = np.asarray(a, np.float64)
    return a / np.linalg.norm(a)


def panel(B, A, part, c, along, w, L, tilt, zl, face, edge, back=None, thick=0.45, facing=(0.0, -1.0), bottom=True):
    """A tilted flat panel table (a slab, not a plate: it stands on posts, its low edge is zl above the ground).
    c = (x, y) centre of its footprint; along = 2D direction of the row; facing = 2D direction the face tilts
    toward (its low edge); w = length along the row, L = length up the slope, tilt in degrees.
    Face mapped onto swatch `face` (U along the row, V = 1 at the low edge), the four edges onto `edge`,
    the underside onto `back`. Returns (zl, zh)."""
    c = np.asarray(c, np.float64)
    a = _v2(along)
    f = _v2(facing)
    t = math.radians(tilt)
    d = L * math.cos(t)
    zh = zl + L * math.sin(t)
    n = np.array([f[0] * math.sin(t), f[1] * math.sin(t), math.cos(t)])

    def P(s, low):
        xy = c + a * s + f * (d / 2 if low else -d / 2)
        return np.array([xy[0], xy[1], zl if low else zh])
    top = [P(-w / 2, True), P(w / 2, True), P(w / 2, False), P(-w / 2, False)]
    bot = [p - n * thick for p in top]
    B.poly(part, np.array(top), quad_uv(A.uv(face)), out=n)
    if bottom:
        B.poly(part, np.array(bot[::-1]), quad_uv(A.uv(back or edge)), out=-n)
    # edges: low (front), high (back), two ends
    e = A.uv(edge)
    for i, j, o in ((0, 1, np.r_[f, 0]), (2, 3, np.r_[-f, 0]), (1, 2, np.r_[a, 0]), (3, 0, np.r_[-a, 0])):
        B.poly(part, np.array([bot[i], bot[j], top[j], top[i]]), quad_uv(e), out=o)
    return zl, zh


def post(B, A, part, x, y, ztop, w, cell, base=None, sides=4, rot=0.0):
    """A thin square (sides=4) or triangular (sides=3) post from `base` (below ground; default = the module's BASE
    at CALL time, so a band build can lower it) to ztop; no caps."""
    base = BASE if base is None else base
    r = w / math.sqrt(2) if sides == 4 else w / math.sqrt(3)
    ang = [math.radians(rot + 45 + k * 360.0 / sides) for k in range(sides)]
    pts = [np.array([x + r * math.cos(q), y + r * math.sin(q)]) for q in ang]
    uv = quad_uv(A.uv(cell))
    for k in range(sides):
        p0, p1 = pts[k], pts[(k + 1) % sides]
        mid = (p0 + p1) / 2 - np.array([x, y])
        B.poly(part, np.array([np.r_[p0, base], np.r_[p1, base], np.r_[p1, ztop], np.r_[p0, ztop]]), uv, out=np.r_[mid, 0])


def block(B, A, part, cx, cy, sx, sy, z1, front, side, top, back=None, base=None, roof=0.0, roof_cell=None):
    """A building block (hut, battery container) from `base` (below ground) to z1; `front` swatch on the south face,
    `side` on east / west, `back` (default side) on the north face; flat top or a mono-pitch roof rising `roof`
    toward the north (roof_cell). The walls are mapped with V = 1 at z = 0 (the part below ground repeats the
    bottom row of the swatch, never seen)."""
    base = BASE if base is None else base
    x0, x1, y0, y1 = cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2
    zs = z1
    zn = z1 + roof

    def wall(p, q, za, zb, cell, o):
        r = A.uv(cell)
        pts = np.array([[p[0], p[1], 0.0], [q[0], q[1], 0.0], [q[0], q[1], zb], [p[0], p[1], za]])
        uv = rect_uv(r, [0, 1, 1, 0], [1, 1, 1 - zb / max(za, zb), 1 - za / max(za, zb)])
        B.poly(part, pts, uv, out=o)
        # below ground: a plain strip down to base (keeps the block in the ground on falling terrain)
        pts = np.array([[p[0], p[1], base], [q[0], q[1], base], [q[0], q[1], 0.0], [p[0], p[1], 0.0]])
        B.poly(part, pts, rect_uv(r, [0, 1, 1, 0], [1, 1, 1, 1]), out=o)
    wall((x0, y0), (x1, y0), zs, zs, front, (0, -1, 0))
    wall((x1, y0), (x1, y1), zs, zn, side, (1, 0, 0))
    wall((x1, y1), (x0, y1), zn, zn, back or side, (0, 1, 0))
    wall((x0, y1), (x0, y0), zn, zs, side, (-1, 0, 0))
    B.poly(part, np.array([[x0, y0, zs], [x1, y0, zs], [x1, y1, zn], [x0, y1, zn]]), quad_uv(A.uv(roof_cell or top)), out=(0, 0, 1))


# ================================================================================================ painting
def frame_lines(U, V, iw, ih, nx, ny, px=1.0):
    """Masks (0..1) of a cell grid of nx x ny cells over the swatch, lines px texels wide."""
    gx = np.abs(((U * nx) + 0.5) % 1.0 - 0.5) * iw / nx
    gy = np.abs(((V * ny) + 0.5) % 1.0 - 0.5) * ih / ny
    return np.clip(px - np.minimum(gx, gy) + 0.5, 0, 1)


def border(U, V, iw, ih, px):
    d = np.minimum(np.minimum(U * iw, (1 - U) * iw), np.minimum(V * ih, (1 - V) * ih))
    return np.clip(px - d + 0.5, 0, 1)


def noise(U, V, iw, ih, scale, seed):
    P = tk.p3(U * iw, V * ih)
    return tk.fbm(P, 1.0 / scale, 3, seed).reshape(U.shape)


def lay(col, c, m):
    m = np.asarray(m, np.float64)[..., None]
    return col * (1 - m) + np.asarray(c, np.float64) * m


def solid(c):
    def fn(U, V, iw, ih):
        return np.broadcast_to(C(c), U.shape + (3,)).copy()
    return fn


def metal(c, seed=0, amp=0.06):
    def fn(U, V, iw, ih):
        n = noise(U, V, iw, ih, 6.0, seed) - 0.5
        return np.clip(C(c)[None, None, :] * (1 + amp * 2 * n[..., None]), 0, 1)
    return fn


# ================================================================================================ output
def write_type(name, pieces, A, parts_spec, notes=''):
    """pieces: {'sw': Builder, 's': Builder, 'se': Builder} in piece-local coordinates; parts_spec:
    [(part, kind, kwargs)]. Writes the texture, the three piece NIFs and the combined NIF (pieces at their band
    positions), all verified by nifkit.write (re-read, byte-identical round trip, field compare, verify)."""
    d = os.path.join(OUT, name)
    os.makedirs(d, exist_ok=True)
    tex = name + '.dds'
    alpha = (A.img[..., 3] < 0.999).any()
    fmt = 'dxt5' if alpha else 'dxt1'
    if alpha and any(k == 'cutout' for _, k, _ in parts_spec):
        r = save_cutout(A.img, os.path.join(d, tex))
    else:
        r = tk.save(A.img if alpha else A.img[..., :3], os.path.join(d, tex), fmt)
    v = tk.verify_dds(os.path.join(d, tex))
    lines = ['%s - written by scenes/%s.py (art3d kit, round 10 model group A)' % (name, name), '',
             'texture %s: %dx%d %s, %d mip levels, %d bytes; verified: decodes, full mip chain, colour PSNR %.1f dB / alpha %.1f dB vs master' % (
                 tex, r['w'], r['h'], r['fmt'].upper(), v['mips'], v['bytes'], v['psnr_rgb'], v['psnr_alpha'])]
    total = 0
    combined = {}
    for pc in PIECES:
        B = pieces[pc]
        parts = []
        gx, gy = PIECE_GRID[pc]
        off = np.array([gx * GRID, gy * GRID, 0.0])
        for part, kind, kw in parts_spec:
            if part not in B.P:
                continue
            m = B.mesh(part)
            parts.append(nifkit.Part(part, m, tex, kind=kind, **kw))
            combined.setdefault(part, []).append(mk.Mesh(m.v + off, m.f, uv=m.uv, n=m.n))
        nif = os.path.join(d, '%s_%s.nif' % (name, pc))
        rep = nifkit.write(nif, parts)
        lo, hi = rep['bounds']
        total += rep['tris']
        lines.append('piece %s: %s, %d blocks, %d triangles, %d vertices, %s; bounds x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (
            pc, os.path.basename(nif), rep['blocks'], rep['tris'], rep['verts'], rep['roundtrip'], lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
        for s in rep['shapes']:
            lines.append('    part %s: %d verts, %d tris (%d degenerate), props %s' % (s['name'], s['verts'], s['tris'], s['degenerate'], s['props']))
    parts = []
    for part, kind, kw in parts_spec:
        if part in combined:
            parts.append(nifkit.Part(part, mk.merge(combined[part]), tex, kind=kind, **kw))
    nif = os.path.join(d, name + '.nif')
    rep = nifkit.write(nif, parts)
    lo, hi = rep['bounds']
    lines.append('combined (art define): %s, %d blocks, %d triangles, %d vertices, %s; bounds x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (
        os.path.basename(nif), rep['blocks'], rep['tris'], rep['verts'], rep['roundtrip'], lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
    lines.append('triangles: %d in the three pieces together (= the combined model %d)' % (total, rep['tris']))
    if notes:
        lines += ['', notes]
    open(os.path.join(d, 'report.txt'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    return d


def save_cutout(img, path):
    """DXT5 with mip levels whose alpha is DITHERED to 0 / 255 at the coverage the averaged level has (ordered 4x4
    Bayer), instead of averaged: a fine wire mesh tested at alpha > 128 would otherwise vanish entirely in the
    smaller levels (its averaged alpha falls under the threshold) - this keeps it a see-through stipple at every
    distance. Level 0 is the painted master unchanged (texkit.verify_dds compares it). Same header as texkit.save."""
    import struct
    a = tk._u8(img)
    levels = tk.mip_chain(a)
    bayer = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16.0
    out = [levels[0]]
    for lv in levels[1:]:
        lv = lv.copy()
        h, w = lv.shape[:2]
        th = np.tile(bayer, (max(h // 4, 1) + 1, max(w // 4, 1) + 1))[:h, :w]
        cov = lv[..., 3] / 255.0
        lv[..., 3] = np.where(cov > th, 255, 0).astype(np.uint8)
        out.append(lv)
    body = b''.join(tk._encode_level(l, 'dxt5') for l in out)
    top = len(tk._encode_level(out[0], 'dxt5'))
    h, w = a.shape[:2]
    flags = tk.DDSD | tk.DDSD_LINEARSIZE | tk.DDSD_MIPMAPCOUNT
    hdr = b'DDS ' + struct.pack('<7I', 124, flags, h, w, top, 0, len(out)) + b'\0' * 44
    hdr += struct.pack('<2I4s5I', 32, 0x4, b'DXT5', 0, 0, 0, 0, 0)
    hdr += struct.pack('<4I', 0x401008, 0, 0, 0) + struct.pack('<I', 0)
    with open(path, 'wb') as fh:
        fh.write(hdr + body)
    Image.fromarray(a, 'RGBA').save(os.path.splitext(path)[0] + '.png')
    return dict(path=path, fmt='dxt5', w=w, h=h, mips=len(out), bytes=len(hdr) + len(body))


# ================================================================================================ review
STANDINS = {    # key -> (nif, scale): the live models the band stands beside (extracted by _r10_solar_live.py)
    'mine': ('mine_modern/mine_modern.nif', 1.0),
    'mine_old': ('mine/mine.nif', 1.0),
    'town': ('town/town.nif', 1.0),
    'vfarm': ('condenser/condenser.nif', 0.15),
    'soltown': ('soltown/soltown.nif', 1.0),
    'windmill_mod': ('windmill_mod/windmill_mod.nif', 1.0),
    'oilwell': ('oilwell/oilwell.nif', 1.0),
    'fishing_boats': ('fishing_boats/waterworked.nif', 1.0),
    'farm': ('../../hz_r8_live/farm/an_eu_farm01.nif', 1.0),       # round 8's extract of the live farm
    'crops': ('../../hz_r8_live/farm/crops_w.nif', 1.3),             # only its 4x4 field piece, scaled to fill the plot
}


def lab(spec):
    return '+'.join(spec) if isinstance(spec, tuple) else str(spec or 'nothing')


def stand(spec, dx=0.0, z=0.0):
    """spec: None, one key, or a tuple of keys drawn on the same plot."""
    if not spec:
        return []
    keys = (spec,) if isinstance(spec, str) else spec
    return [standin(k, (dx, 0.0, z)) for k in keys]


def standin(key, offset=(0.0, 0.0, 0.0)):
    rel, sc = STANDINS[key]
    p = os.path.normpath(os.path.join(LIVE, rel))
    m = preview.Model(p, sc, offset, label=key)
    m.shapes = [s for s in m.shapes if s['tex_name'] and nifkit.find_texture(p, s['tex_name']) is not None]
    if key == 'crops':
        m.shapes = [s for s in m.shapes if abs(s['v'][:, 1].mean() - offset[1]) < 20 and np.ptp(s['v'][:, 0]) > 150]
        for s in m.shapes:
            s['v'] = s['v'] + np.array([0.0, 0.0, 0.6])
    return m


def band(name, plot=(0.0, 0.0), ground=None):
    """The three piece models placed at their band positions on the plot whose centre is `plot`; with a
    RoughGround each piece stands at the ground height under its own centre (as the plot-art file places it)."""
    d = os.path.join(OUT, name)
    ms = []
    for pc in PIECES:
        gx, gy = PIECE_GRID[pc]
        x, y = plot[0] + gx * GRID, plot[1] + gy * GRID
        z = ground_z(ground, x, y) if ground is not None else 0.0
        ms.append(preview.Model(os.path.join(d, '%s_%s.nif' % (name, pc)), 1.0, (x, y, z), label=pc))
    return ms


def ground_z(g, x, y):
    s = g.shapes[0]
    v = s['v']
    n = int(round(math.sqrt(len(v))))
    X = v[:, 0].reshape(n, n)
    Y = v[:, 1].reshape(n, n)
    Z = v[:, 2].reshape(n, n)
    xs = X[0]
    ys = Y[:, 0]
    i = np.clip(np.searchsorted(xs, x) - 1, 0, n - 2) if xs[1] > xs[0] else None
    # rows may run either way in y
    if ys[1] > ys[0]:
        j = int(np.clip(np.searchsorted(ys, y) - 1, 0, n - 2))
    else:
        j = int(np.clip(np.searchsorted(-ys, -y) - 1, 0, n - 2))
    i = int(i)
    tx = (x - xs[i]) / (xs[i + 1] - xs[i])
    ty = (y - ys[j]) / (ys[j + 1] - ys[j])
    return float((Z[j, i] * (1 - tx) + Z[j, i + 1] * tx) * (1 - ty) + (Z[j + 1, i] * (1 - tx) + Z[j + 1, i + 1] * tx) * ty)


def review(name, terrains, centre='mine', west='vfarm', east='town', hill=True, extra_note=''):
    """<name>_preview.png: (1) close oblique of the plot (centre stand-in + the band), (2) the row of three plots
    (west stand-in, centre, east stand-in, each with the band) at game zoom enlarged x2, (3) rough ground with the
    pieces placed separately (relief 16 drop 6; hill relief 32), (4) game zoom on each terrain."""
    d = os.path.join(OUT, name)
    ss = 2
    tiles = []
    t0 = terrains[0]
    cen = stand(centre)
    ms = cen + band(name)
    cam = preview.oblique(target=(0, -35, 4.0), dist=300, pitch=42, W=760 * ss, H=430 * ss, fov=40)
    tiles.append(('%s: close oblique, %s at the centre (live stand-in), on %s' % (name, lab(centre), t0), _render(ms, cam, t0, ss)))
    row = []
    for key, dx in ((west, -PLOT), (centre, 0.0), (east, PLOT)):
        row += stand(key, dx)
        row += band(name, (dx, 0.0))
    cam = _game_cam(ss, W=760, H=420)
    b = _render(row, cam, t0, ss, grid=False)
    b = b.crop((b.width // 2 - 190, b.height // 2 - 85, b.width // 2 + 190, b.height // 2 + 85)).resize((760, 340), Image.LANCZOS)
    tiles.append(('game zoom (plot ~120 px) enlarged x2: %s | %s | %s, each with the band' % (lab(west), lab(centre), lab(east)), b))
    for relief, drop, rlab in ((16, 6, 'rough relief 16, drop 6 (coast-like)'), (32, 0, 'hill: relief 32, drop 0')) if hill else ((16, 6, 'rough relief 16, drop 6'),):
        g = preview.RoughGround(t0, float(relief), 3, 200.0, float(drop))
        ms = band(name, ground=g) + [g]
        ms += stand(centre, 0.0, ground_z(g, 0, 0))
        cam = preview.oblique(target=(0, -45, ground_z(g, 0, -60) + 4), dist=250, pitch=22, yaw=20, W=760 * ss, H=330 * ss, fov=40)
        tiles.append(('%s, pieces placed one by one at the ground under their centres; low view (pitch 22, yaw 20)' % rlab, _render(ms, cam, t0, ss)))
    strip = []
    for t in terrains:
        ms = cen + band(name)
        cam = _game_cam(ss, W=300, H=220)
        im = _render(ms, cam, t, ss, grid=False)
        im = im.crop((im.width // 2 - 75, im.height // 2 - 50, im.width // 2 + 75, im.height // 2 + 50)).resize((300, 200), Image.LANCZOS)
        ImageDraw.Draw(im).text((4, 4), t, fill=(255, 255, 255))
        strip.append(im)
    W = 300 * min(len(strip), 5) + 4 * (min(len(strip), 5) - 1)
    rows_ = (len(strip) + 4) // 5
    s = Image.new('RGB', (W, rows_ * 204), (30, 32, 36))
    for k, im in enumerate(strip):
        s.paste(im, ((k % 5) * 304, (k // 5) * 204))
    tiles.append(('game zoom x2 on every terrain it may stand on (centre: %s)' % (lab(centre),), s))
    out = _sheet(os.path.join(d, name + '_preview.png'), tiles)
    print(out)
    return out


def compare_all(names, out_png, terrain='grassland', centre='mine'):
    """The Types side by side at game zoom on one terrain (they must differ at a glance)."""
    ss = 2
    row = []
    xs = [(k - (len(names) - 1) / 2.0) * PLOT for k in range(len(names))]
    for nm, x in zip(names, xs):
        row += stand(centre, x)
        row += band(nm, (x, 0.0))
    cam = _game_cam(ss, W=1100, H=360)
    b = _render(row, cam, terrain, ss, grid=False)
    w = int(len(names) * 125 + 30)
    b = b.crop((b.width // 2 - w // 2, b.height // 2 - 80, b.width // 2 + w // 2, b.height // 2 + 80)).resize((w * 2, 320), Image.LANCZOS)
    return _sheet(out_png, [('game zoom x2 on %s, left to right: %s' % (terrain, ', '.join(names)), b)])


# ================================================================================================ merged band (2026-11-17)
# Picture run rc3_gfx7 (decision 40 context): the game draws only ONE of the three band pieces whatever the
# productions are called, and it places a model at the PLOT CENTRE's ground height (the front of a hill or coast tile
# lies far below: d1_m_close showed the -40 legs as tall stilts). So each band Type also gets ONE merged model in TILE
# coordinates, <name>_band.nif (origin = tile centre, the band along the front: x -85..85, y about -88..-35), drawn by
# one ArtRef at translate 0,0, scale 1. Its supports are SHORT (BAND_BASE): on falling ground the rows hover a little
# rather than stand on stilts (the coordinator's choice); on flat ground they end 6 under the origin.
BAND_BASE = -6.0
BAND_Y = -61.5          # centre line of the band (y -88..-35)
BAND_X = (-85.0, 85.0)


def write_band(name, B, parts_spec, notes=''):
    """<name>_band.nif beside the Type's other files, sharing its <name>.dds (written first by write_type)."""
    d = os.path.join(OUT, name)
    tex = name + '.dds'
    parts = [nifkit.Part(p, B.mesh(p), tex, kind=k, **kw) for p, k, kw in parts_spec if p in B.P]
    nif = os.path.join(d, name + '_band.nif')
    rep = nifkit.write(nif, parts)
    lo, hi = rep['bounds']
    line = 'band (one model, tile coordinates): %s, %d blocks, %d triangles, %d vertices, %s; bounds x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (
        os.path.basename(nif), rep['blocks'], rep['tris'], rep['verts'], rep['roundtrip'], lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])
    with open(os.path.join(d, 'report.txt'), 'a', encoding='utf-8') as f:
        f.write('\n' + line + '\n' + (notes + '\n' if notes else ''))
    print(line)
    return nif


def review_band(name, terrains, centre='mine'):
    """<name>_band_preview.png: the merged band as the game places it (one model at the plot centre's ground
    height): close oblique, game zoom row of three plots, coast-like and hill ground (rigid at the centre height),
    and game zoom per terrain."""
    d = os.path.join(OUT, name)
    nif = os.path.join(d, name + '_band.nif')
    ss = 2
    t0 = terrains[0]
    tiles = []
    ms = stand(centre) + [preview.Model(nif, 1.0)]
    cam = preview.oblique(target=(0, -35, 4.0), dist=300, pitch=42, W=760 * ss, H=430 * ss, fov=40)
    tiles.append(('%s_band: close oblique, %s at the centre, on %s' % (name, lab(centre), t0), _render(ms, cam, t0, ss)))
    row = []
    for dx in (-PLOT, 0.0, PLOT):
        row += stand(centre, dx) + [preview.Model(nif, 1.0, (dx, 0.0, 0.0))]
    cam = _game_cam(ss, W=760, H=420)
    b = _render(row, cam, t0, ss, grid=False)
    b = b.crop((b.width // 2 - 190, b.height // 2 - 85, b.width // 2 + 190, b.height // 2 + 85)).resize((760, 340), Image.LANCZOS)
    tiles.append(('game zoom x2: three plots, each %s + band' % lab(centre), b))
    for relief, drop, rl in ((16, 6, 'rough relief 16, drop 6 (coast-like)'), (32, 0, 'hill relief 32, drop 0')):
        g = preview.RoughGround(t0, float(relief), 3, 200.0, float(drop))
        z0 = ground_z(g, 0, 0)
        ms = [g, preview.Model(nif, 1.0, (0.0, 0.0, z0))] + stand(centre, 0.0, z0)
        cam = preview.oblique(target=(0, -50, z0), dist=260, pitch=24, yaw=15, W=760 * ss, H=330 * ss, fov=40)
        tiles.append(('%s: the band at the plot centre height (as the game places it); low view' % rl, _render(ms, cam, t0, ss)))
    strip = []
    for t in terrains:
        cam = _game_cam(ss, W=300, H=220)
        im = _render(stand(centre) + [preview.Model(nif, 1.0)], cam, t, ss, grid=False)
        im = im.crop((im.width // 2 - 75, im.height // 2 - 50, im.width // 2 + 75, im.height // 2 + 50)).resize((300, 200), Image.LANCZOS)
        ImageDraw.Draw(im).text((4, 4), t, fill=(255, 255, 255))
        strip.append(im)
    n = min(len(strip), 5)
    sh = Image.new('RGB', (304 * n - 4, ((len(strip) + 4) // 5) * 204), (30, 32, 36))
    for k, im in enumerate(strip):
        sh.paste(im, ((k % 5) * 304, (k // 5) * 204))
    tiles.append(('game zoom x2 per terrain', sh))
    out = _sheet(os.path.join(d, name + '_band_preview.png'), tiles)
    print(out)
    return out


def even(n, w, x0=-85.0, x1=85.0):
    """Centres of n tables of width w spread evenly over x0..x1 (the gaps come out equal)."""
    gap = (x1 - x0 - n * w) / max(n - 1, 1)
    return [x0 + w / 2 + k * (w + gap) for k in range(n)], gap
