# -*- coding: utf-8 -*-
"""review - consistency review of the round-6 landmark models (all read back from out/hz_nw_<name>/).

    python art3d/review.py table               measurements of every model (markdown)
    python art3d/review.py sheets [names]      contact sheets at game zoom on every terrain each wonder may stand on
                                               (terrains from the staged FeatureInfos) -> out/_review/sheet_<n>.png
    python art3d/review.py hills [names]       hill-plot check for wonders without bRequiresFlatlands on land
    python art3d/review.py one <NAME>          one wonder's row (all its terrains, larger) -> out/_review/one_<name>.png
    python art3d/review.py rough [names]       every land wonder on UNEVEN ground (coast drop 6 / inland / east dip /
                                               game zoom) -> out/_review/rough_<n>.png (env ROUGH_PREFIX renames)
    (env REVIEW_STAGED=1: render the packed copies in staging = what is installed)

Hill model (estimate - the exe's terrain builder is not readable): the game's hill heightmap tiles
(art/terrain/heightmap/hills/hill1_*.tga, 16 x 16, peak value 230) times fHillScale 0.13 = up to about 30 units of
relief. Two layouts are tested because we do not know how a tile maps onto a plot: (A) the tile is one quadrant,
mirrored four times, its corner (0,0) at the plot centre - the hump peaks at the centre and the ground falls about
30 units to the plot edges; (B) one tile spans the whole plot, its peak in a corner - the ground rises up to about
+17 towards one corner and falls about -13 towards the other, relative to the plot centre. The model stands at the
ground height of the plot centre (CvPlot::getPoint). Reported per wonder: HANG = how far the model's outer rim
(lowest geometry along its edge) stays above the ground (a visible gap if > ~2 units); BURIED = share of the model's
visible footprint where the ground rises above the model's top surface, and by how much at most.
"""
import glob
import json
import math
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
DEV = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import nifkit  # noqa: E402
import preview  # noqa: E402
import terrains  # noqa: E402
import texkit  # noqa: E402

OUT = os.path.join(HERE, 'out')
RDIR = os.path.join(OUT, '_review')
PLOT = 180.0


def wonders():
    rows = []
    for b in ('AN', 'AS'):
        p = os.path.join(DEV, 'staging', b, 'Modules', 'Horizons', 'Horizons_%s_CIV4FeatureInfos.xml' % b)
        s = re.sub(r'<!--.*?-->', '', open(p, encoding='utf-8').read(), flags=re.S)
        for e in re.findall(r'<FeatureInfo>(.*?)</FeatureInfo>', s, re.S):
            name = re.search(r'<Type>FEATURE_PLATY_HZ_NW_(\w+)</Type>', e).group(1)
            terr = [x.replace('TERRAIN_', '').lower() for x in re.findall(r'<TerrainType>(\w+)</TerrainType>', e)]
            flags = {f: bool(re.search(r'<%s>1</%s>' % (f, f), e)) for f in ('bCountsAsPeak', 'bRequiresFlatlands', 'bCoastalOnly')}
            rows.append(dict(batch=b, name=name, art='hz_nw_' + name.lower(), terrains=terr, **flags))
    return rows


STAGED = os.environ.get('REVIEW_STAGED') == '1'      # 1: render the copies packed into staging\<batch>\Assets\art


def nif_of(w):
    if STAGED:
        return os.path.join(DEV, 'staging', w['batch'], 'Assets', 'art', 'Terrain', 'Horizons', w['art'], w['art'] + '.nif')
    return os.path.join(OUT, w['art'], w['art'] + '.nif')


def measure(w):
    nif = nif_of(w)
    m = nifkit.load(nif)
    v = np.vstack([s['v'] for s in m['shapes']])
    water = all(terrains.get(t)['water'] for t in w['terrains'])
    floor = -20.0 if water else 0.5
    vis = v[v[:, 2] > floor]
    if not len(vis):
        vis = v
    tex = set()
    for s in m['shapes']:
        t = s['props']['textures'].get('base', (None,))[0]
        if t:
            tex.add(nifkit.find_texture(nif, t))
    tb = sum(os.path.getsize(t) for t in tex if t)
    sizes = []
    for t in tex:
        if t:
            i = nifkit.dds_info(t)
            sizes.append('%d%s' % (i['w'], i['fmt'][-1:] if i['fmt'].startswith('DXT') else 'u'))
    blended = [s['name'] for s in m['shapes'] if s['props']['alpha_flags'] is not None and s['props']['alpha_flags'] & 1]
    zw = [s['name'] for s in m['shapes'] if s['props']['alpha_flags'] is not None and s['props']['alpha_flags'] & 1 and s['props']['zflags'] & 2]
    meta = {}
    mp = os.path.join(OUT, w['art'], 'meta.json')
    if os.path.exists(mp):
        meta = json.load(open(mp))
    return dict(tris=sum(len(s['f']) for s in m['shapes']), parts=len(m['shapes']), blended=blended, blended_zw=zw,
                fx=(vis[:, 0].min(), vis[:, 0].max()), fy=(vis[:, 1].min(), vis[:, 1].max()),
                zmin=v[:, 2].min(), zmax=v[:, 2].max(), xyext=np.abs(v[:, :2]).max(), tex_bytes=tb, tex=sorted(sizes),
                nif_bytes=os.path.getsize(nif), water=water, meta=meta)


def table(names=None):
    print('| wonder | terrains | footprint x by y (visible) | z range | tris | parts | blended parts | textures | tex bytes | nif bytes |')
    print('|---|---|---|---|---|---|---|---|---|---|')
    for w in wonders():
        if names and w['name'] not in names:
            continue
        r = measure(w)
        print('| %s | %s | %.0f x %.0f | %.0f..%.0f | %d | %d | %s | %s | %d | %d |' % (
            w['name'], ' '.join(w['terrains']), r['fx'][1] - r['fx'][0], r['fy'][1] - r['fy'][0], r['zmin'], r['zmax'],
            r['tris'], r['parts'], ', '.join('%s%s' % (b, ' (zw)' if b in r['blended_zw'] else '') for b in r['blended']) or '-',
            ' '.join(r['tex']), r['tex_bytes'], r['nif_bytes']))


# ------------------------------------------------------------------------------------------------ sheets
def _game_cam(ss, W, H):
    dist = 1700.0
    for _ in range(3):
        cam = preview.oblique(target=(0, 0, 0), dist=dist, pitch=50, W=640 * ss, H=420 * ss, fov=40)
        p = cam.project(np.array([[-PLOT / 2, 0, 0], [PLOT / 2, 0, 0]]))
        dist *= (abs(p[0][1] - p[0][0]) / ss) / 120.0
    cam.W, cam.H = W * ss, H * ss            # same focal length, cropped around the plot: true game-zoom pixel size
    return cam


def _close_cam(ss, W, H):
    return preview.oblique(target=(0, 0, 20), dist=PLOT * 3.0, pitch=45, W=W * ss, H=H * ss, fov=38)


def render_row(w, everest, ss=2, cw=230, ch=170):
    """[close-up with Everest east of it on the first terrain] + [game zoom on each terrain]."""
    m = preview.Model(nif_of(w), 1.0)
    imgs = []
    t0 = w['terrains'][0]
    cam = _close_cam(ss, 300, ch)
    imgs.append((t0 + ' + everest', preview._to_im(preview._downsample(preview.render([m, everest], cam, t0), ss))))
    for t in w['terrains']:
        cam = _game_cam(ss, cw, ch)
        imgs.append((t, preview._to_im(preview._downsample(preview.render([m], cam, t), ss))))
    return imgs


def sheets(names=None, per=10, prefix='sheet'):
    os.makedirs(RDIR, exist_ok=True)
    reg = json.load(open(os.path.join(HERE, 'ref', 'refs.json')))
    everest = preview.Model(os.path.join(HERE, 'ref', reg['everest']['nif']), reg['everest']['scale'], (PLOT, 0, 0))
    ws = [w for w in wonders() if not names or w['name'] in names]
    out = []
    for g in range(0, len(ws), per):
        group = ws[g:g + per]
        rows = []
        for w in group:
            rows.append((w, render_row(w, everest)))
            print('  rendered %s on %s' % (w['name'], ', '.join(w['terrains'])))
        ncol = max(len(r) for _, r in rows)
        cw = [300] + [230] * (ncol - 1)
        W = 150 + sum(cw) + 6 * ncol
        H = 24 + len(rows) * (170 + 18)
        im = Image.new('RGB', (W, H), (30, 32, 36))
        dr = ImageDraw.Draw(im)
        dr.text((6, 6), 'round 6 landmarks %d-%d: first image close-up next to Everest (fScale 1.4, east plot); then GAME ZOOM (plot about 120 px) on every allowed terrain' % (g + 1, g + len(group)), fill=(235, 235, 235))
        y = 24
        for w, row in rows:
            dr.text((6, y + 70), w['name'], fill=(235, 235, 235))
            dr.text((6, y + 86), w['batch'] + (' peak' if w['bCountsAsPeak'] else '') + ('' if w['bRequiresFlatlands'] else ' (hills ok)' if not terrains.get(w['terrains'][0])['water'] and w['batch'] == 'AN' else ''), fill=(170, 170, 170))
            x = 150
            for k, (label, img) in enumerate(row):
                im.paste(img, (x, y + 14))
                dr.text((x, y), label, fill=(200, 200, 200))
                x += img.width + 6
            y += 170 + 18
        p = os.path.join(RDIR, '%s_%d.png' % (prefix, g // per + 1))
        im.save(p)
        out.append(p)
        print(p)
    return out


def one(name):
    os.makedirs(RDIR, exist_ok=True)
    w = [x for x in wonders() if x['name'] == name][0]
    reg = json.load(open(os.path.join(HERE, 'ref', 'refs.json')))
    everest = preview.Model(os.path.join(HERE, 'ref', reg['everest']['nif']), reg['everest']['scale'], (PLOT, 0, 0))
    m = preview.Model(nif_of(w), 1.0)
    tiles = []
    for t in w['terrains']:
        cam = preview.oblique(target=(0, 0, 15), dist=PLOT * 2.4, pitch=45, W=420 * 2, H=300 * 2, fov=38)
        tiles.append((t + ' close', preview._to_im(preview._downsample(preview.render([m], cam, t), 2))))
        cam = _game_cam(2, 300, 200)
        tiles.append((t + ' game zoom', preview._to_im(preview._downsample(preview.render([m, everest], cam, t), 2))))
    W = 6 + 2 * (420 + 6) + 0
    H = 20 + len(w['terrains']) * (300 + 18)
    im = Image.new('RGB', (W, H), (30, 32, 36))
    dr = ImageDraw.Draw(im)
    dr.text((6, 4), name, fill=(235, 235, 235))
    for i, (label, img) in enumerate(tiles):
        r, c = divmod(i, 2)
        x, y = 6 + c * 426, 20 + r * 318
        dr.text((x, y), label, fill=(200, 200, 200))
        im.paste(img, (x, y + 14))
    p = os.path.join(RDIR, 'one_%s.png' % name.lower())
    im.save(p)
    print(p)
    return p


# ------------------------------------------------------------------------------------------------ hills
def _hill_tiles():
    tiles = []
    for i in range(1, 16):
        b, _ = terrains.fetch('art/terrain/heightmap/hills/hill1_%d.tga' % i)
        if b is None:
            continue
        import io
        a = np.asarray(Image.open(io.BytesIO(b)), np.float64)
        tiles.append(a * 0.13)                      # fHillScale
    return tiles


def _layouts(tile, n):
    """Terrain height over an n x n grid covering the plot (row 0 = south), relative to the plot centre."""
    out = []
    t = tile
    # (A) quadrant mirrored, (0,0) at the centre
    q = np.concatenate([t[::-1], t], 0)
    full = np.concatenate([q[:, ::-1], q], 1)                     # 32 x 32, peak at the middle
    for arr in (full,):
        out.append(('A', arr))
    # (B) whole tile over the plot, 4 orientations
    for k in range(4):
        out.append(('B%d' % k, np.rot90(t, k)))
    res = []
    for lab, arr in out:
        im = Image.fromarray(arr.astype(np.float32), 'F').resize((n, n), Image.BILINEAR)
        g = np.asarray(im, np.float64)
        g = g - g[n // 2, n // 2]
        res.append((lab, g))
    return res


def _topdown(nif, n, half):
    m = nifkit.load(nif)
    ztop = np.full((n, n), -np.inf)
    zbot = np.full((n, n), np.inf)
    for s in m['shapes']:
        v, f = s['v'], s['f']
        uv = np.stack([(v[:, 0] + half) / (2 * half), (v[:, 1] + half) / (2 * half)], 1)
        rows, cols, bary, face = texkit._raster_uv(uv, f, n)
        z = (v[f[face], 2] * bary).sum(1)
        np.maximum.at(ztop, (rows, cols), z)
        np.minimum.at(zbot, (rows, cols), z)
    return ztop, zbot             # row index grows with +y (uv v = y here)


def hills(names=None):
    tiles = _hill_tiles()
    n, half = 90, PLOT / 2
    print('hill tiles: %d, relief %.1f..%.1f units' % (len(tiles), min(t.min() for t in tiles), max(t.max() for t in tiles)))
    print('| wonder | rim bottom z (min..max) | HANG layout A (worst) | HANG layout B (worst) | BURIED layout B (worst share / height) |')
    print('|---|---|---|---|---|')
    res = {}
    for w in wonders():
        if w['bRequiresFlatlands'] or w['batch'] != 'AN' or terrains.get(w['terrains'][0])['water']:
            continue
        if names and w['name'] not in names:
            continue
        ztop, zbot = _topdown(nif_of(w), n, half)
        foot = np.isfinite(ztop)
        # the OUTSIDE: empty cells connected to the grid border (one-cell raster holes on near-vertical walls inside
        # the footprint are not outside); the rim is every footprint cell touching the outside
        out = np.zeros_like(foot)
        out[0, :], out[-1, :], out[:, 0], out[:, -1] = ~foot[0, :], ~foot[-1, :], ~foot[:, 0], ~foot[:, -1]
        while True:
            p = np.pad(out, 1)
            grow = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~foot & ~out
            if not grow.any():
                break
            out |= grow
        po = np.pad(out, 1, constant_values=True)
        rim = foot & (po[:-2, 1:-1] | po[2:, 1:-1] | po[1:-1, :-2] | po[1:-1, 2:])
        vis = foot & (ztop > 0.5)
        hangA, hangB, bur = 0.0, 0.0, (0.0, 0.0)
        for t in tiles:
            for lab, g in _layouts(t, n):
                hang = (zbot - g)[rim].max()
                if lab == 'A':
                    hangA = max(hangA, hang)
                else:
                    hangB = max(hangB, hang)
                    over = (g - ztop)[vis]
                    share = float((over > 0).mean()) if over.size else 0.0
                    if share > bur[0]:
                        bur = (share, float(over.max()))
        res[w['name']] = dict(rim=(float(zbot[rim].min()), float(zbot[rim].max())), hangA=float(hangA), hangB=float(hangB), buried=bur)
        print('| %s | %.0f..%.0f | %.1f | %.1f | %.0f %% / %.1f |' % (w['name'], zbot[rim].min(), zbot[rim].max(), hangA, hangB, bur[0] * 100, bur[1]))
    return res


def display_names():
    """NAME -> display name from the AN / AS tables of content/ROUND6_GUIDE.md."""
    s = open(os.path.join(DEV, 'content', 'ROUND6_GUIDE.md'), encoding='utf-8').read()
    return {m.group(1): m.group(2).strip() for m in re.finditer(r'^\| ([A-Z][A-Z0-9_]+) \| ([^|]+) \|', s, re.M)}


def poster(out_png=None, cols=7, cw=290, ch=200, ss=2,
           title='Atlas: 46 new landmark models - renders from the modelling toolkit, not game screenshots'):
    """All wonders in one picture: game-zoom view (plot about 120 px) on each wonder's first staged terrain, Earth
    first, then the Solar System, the plain name under each cell."""
    out_png = out_png or os.path.join(RDIR, 'poster_46.png')
    names = display_names()
    ws = wonders()
    groups = [('Wonders of nature - Earth (28)', [w for w in ws if w['batch'] == 'AN']),
              ('Wonders of the Solar System (18)', [w for w in ws if w['batch'] == 'AS'])]
    pad, lab, head = 8, 20, 30
    W = cols * (cw + pad) + pad
    H = 44 + sum(head + ((len(g) + cols - 1) // cols) * (ch + lab + pad) for _, g in groups) + pad
    im = Image.new('RGB', (W, H), (26, 28, 32))
    dr = ImageDraw.Draw(im)
    try:
        from PIL import ImageFont
        f_title = ImageFont.truetype('arial.ttf', 22)
        f_head = ImageFont.truetype('arial.ttf', 17)
        f_lab = ImageFont.truetype('arial.ttf', 14)
    except Exception:  # noqa: BLE001
        f_title = f_head = f_lab = None
    dr.text((pad, 10), title, fill=(240, 240, 240), font=f_title)
    y = 44
    for heading, group in groups:
        dr.text((pad, y + 6), heading, fill=(220, 200, 150), font=f_head)
        y += head
        for i, w in enumerate(group):
            r, c = divmod(i, cols)
            x0, y0 = pad + c * (cw + pad), y + r * (ch + lab + pad)
            m = preview.Model(nif_of(w), 1.0)
            cam = _game_cam(ss, cw, ch)
            img = preview._to_im(preview._downsample(preview.render([m], cam, w['terrains'][0]), ss))
            im.paste(img, (x0, y0))
            nm = names.get(w['name'], w['name'].replace('_', ' ').title())
            dr.text((x0 + 2, y0 + ch + 3), nm, fill=(235, 235, 235), font=f_lab)
            print('  %s on %s' % (nm, w['terrains'][0]))
        y += ((len(group) + cols - 1) // cols) * (ch + lab + pad)
    im.save(out_png)
    print(out_png, im.size)
    return out_png


def flats(names=None):
    """Flat-plot check: the game's 7 flat heightmap tiles (art/terrain/heightmap/flats, 62-66) put the ground up to 2
    units above or below the plot centre. For every land / space wonder: the share of its visible top surface (top
    above +0.5; rims meant to dive under the ground are excluded) where the ground of the worst flat tile and layout rises ABOVE it (terrain shows through), and by how
    much at most. Heightmap units are taken as world units (estimate)."""
    import io
    tiles = []
    for i in range(1, 8):
        b, _ = terrains.fetch('art/terrain/heightmap/flats/flat1_%d.tga' % i)
        tiles.append(np.asarray(Image.open(io.BytesIO(b)), np.float64))
    n, half = 90, PLOT / 2
    print('| wonder | worst share of visible surface under the ground | worst overshoot | lowest visible top |')
    print('|---|---|---|---|')
    res = {}
    for w in wonders():
        if names and w['name'] not in names:
            continue
        if terrains.get(w['terrains'][0])['water']:
            continue
        ztop, zbot = _topdown(nif_of(w), n, half)
        vis = np.isfinite(ztop) & (ztop > 0.5)          # surfaces meant to be seen (rims diving under the ground excluded)
        worst = (0.0, 0.0)
        for t in tiles:
            for lab, g in _layouts(t, n):
                over = (g - ztop)[vis]
                share = float((over > 0.05).mean()) if over.size else 0.0
                if share > worst[0] or (share == worst[0] and over.max() > worst[1]):
                    worst = (share, float(over.max()))
        res[w['name']] = worst
        print('| %s | %.1f %% | %.2f | %.2f |' % (w['name'], worst[0] * 100, worst[1], float(ztop[vis].min()) if vis.any() else 0))
    return res


# ------------------------------------------------------------------------------------------------ rough ground
_ROUGH = {}


def _rough(t, drop, dip):
    k = (t, drop, dip)
    if k not in _ROUGH:
        _ROUGH[k] = preview.RoughGround(t, 16.0, 1, dip, drop)
    return _ROUGH[k]


ROUGH_VIEWS = [('coast: ground 6 below origin, falls toward camera', 6.0, 200.0, 'close'),
               ('inland: ground 0 at centre, falls toward camera', 0.0, 200.0, 'close'),
               ('coast, falls to the east', 6.0, 110.0, 'close'),
               ('game zoom, coast', 6.0, 200.0, 'game')]


def rough(names=None, per=12, prefix='rough'):
    """Every wonder on UNEVEN ground (preview.RoughGround, no white plot square) - the check that would have caught
    the in-game square plates, disc walls and exposed sink walls (2026-11-13). Land wonders use their first land
    terrain; water-only wonders are skipped (flat sea floor + water plane, see sheets)."""
    os.makedirs(RDIR, exist_ok=True)
    ws = [w for w in wonders() if not names or w['name'] in names]
    out = []
    ss, cw, ch = 2, 300, 210
    for g in range(0, len(ws), per):
        group = ws[g:g + per]
        rows = []
        for w in group:
            land = [t for t in w['terrains'] if not terrains.get(t)['water']]
            if not land:
                print('  %s: water only - skipped' % w['name'])
                continue
            m = preview.Model(nif_of(w), 1.0)
            row = []
            for label, drop, dip, kind in ROUGH_VIEWS:
                cam = _close_cam(ss, cw, ch) if kind == 'close' else _game_cam(ss, cw, ch)
                row.append(preview._to_im(preview._downsample(preview.render([m, _rough(land[0], drop, dip)], cam, land[0]), ss)))
            rows.append((w, land[0], row))
            print('  rough: %s on %s' % (w['name'], land[0]))
            sys.stdout.flush()
        if not rows:
            continue
        W = 150 + len(ROUGH_VIEWS) * (cw + 6)
        H = 40 + len(rows) * (ch + 8)
        im = Image.new('RGB', (W, H), (30, 32, 36))
        dr = ImageDraw.Draw(im)
        dr.text((6, 6), 'round 6 landmarks on ROUGH ground (%s): relief 16, no plot square' % ('staged = installed copies' if STAGED else 'art3d/out'), fill=(235, 235, 235))
        for k, (label, _, _, _) in enumerate(ROUGH_VIEWS):
            dr.text((150 + k * (cw + 6), 22), label, fill=(200, 200, 200))
        y = 40
        for w, t, row in rows:
            dr.text((6, y + 80), w['name'], fill=(235, 235, 235))
            dr.text((6, y + 96), t, fill=(170, 170, 170))
            for k, img in enumerate(row):
                im.paste(img, (150 + k * (cw + 6), y))
            y += ch + 8
        p = os.path.join(RDIR, '%s_%d.png' % (prefix, g // per + 1))
        im.save(p)
        out.append(p)
        print(p)
        sys.stdout.flush()
    return out


if __name__ == '__main__':
    a = sys.argv[1:]
    cmd = a[0] if a else ''
    names = [x.upper() for x in a[1:]] or None
    if cmd == 'table':
        table(names)
    elif cmd == 'sheets':
        sheets(names)
    elif cmd == 'hills':
        hills(names)
    elif cmd == 'flats':
        flats(names)
    elif cmd == 'poster':
        poster()
    elif cmd == 'rough':
        rough(names, prefix=os.environ.get('ROUGH_PREFIX', 'rough'))
    elif cmd == 'one':
        one(a[1].upper())
    else:
        print(__doc__)
