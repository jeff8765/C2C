# -*- coding: utf-8 -*-
"""terrains - the game's real terrain looks for the previewer.

    python terrains.py build      extract every terrain's textures, compose one plot tile per variant -> terrain/
    python terrains.py table      markdown table of the average colour per terrain (for README.md)
    import terrains; t = terrains.get('desert')       # or 'TERRAIN_DESERT'; dict with tiles, mean, water, space

How a plot of terrain looks, from the game's own files:
  * TerrainInfo <ArtDefineTag> -> TerrainArtInfo <Path> (the "blend" atlas) and <Detail> (CIV4ArtDefines_Terrain.xml,
    Pepper2000's P2K_CIV4ArtDefines_Terrain.xml).
  * The blend atlas is 4 cells wide; cells 1-14 are the transition pieces (with alpha), cells 15-32 the full-plot
    variants (TextureBlend15 = "15,0 16,0 ... 32,0"). One cell covers one plot.
  * Shaders/FX/Terrain_SplatTile.fx (ps_2_0 path): colour = base + (detail - 0.5) + (lightmap - 0.5), times fog of
    war. The detail texture is ADDED (signed), tiled fDetailTexScaling = 2 times faster than its texture coordinate
    (we tile it twice per plot - an assumption that only changes the grain, not the average). The terrain is not lit
    by the sun like models; the lightmap term is taken as neutral (0.5) here.
  * Water terrains: the same texture is the sea floor seen through the water plane (Water.fx, CIV4WaterPlaneInfos:
    Water.dds, alpha 0.5, texture repeat 1 / 0.0020822511 = 480 units).
Textures are looked up like the game: the mod's loose Assets, the mod's FPKs, then Beyond the Sword's and the base
game's Assets / FPKs.
"""
import json
import os
import re
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DEV = os.path.dirname(HERE)
MOD = os.path.dirname(DEV)
GAME = os.path.dirname(os.path.dirname(os.path.dirname(MOD)))          # ...\Sid Meier's Civilization IV Beyond the Sword
OUT = os.path.join(HERE, 'terrain')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(DEV, 'art'))
import texkit  # noqa: E402

TILE = 256
WATER_WORDS = ('COAST', 'SEA', 'OCEAN', 'LAKE', 'TRENCH', '_WATER')
OPEN_SPACE_ART = ('Space/SpaceBlend', 'transtellar')


def _archives():
    import fpk
    order = [os.path.join(GAME, 'Assets', 'Art0.FPK')]
    for d in (os.path.join(GAME, 'Warlords', 'Assets'), os.path.join(GAME, 'Beyond the Sword', 'Assets')):
        if os.path.isdir(d):
            order += sorted(os.path.join(d, f) for f in os.listdir(d) if f.lower().endswith('.fpk'))
    order += [os.path.join(MOD, 'Assets', n) for n in ('C2C0.FPK', 'C2C1.FPK', 'C2C2.FPK', 'C2C3.FPK', 'C2CPatch0.FPK')]
    idx = {}
    for a in order:
        if os.path.isfile(a):
            try:
                for name, (size, off) in fpk.read_index(a).items():
                    idx[name.lower()] = (a, size, off)
            except Exception as e:  # noqa: BLE001
                print('  cannot index %s: %s' % (a, e))
    return idx


_IDX = None


def fetch(path):
    """Bytes of an art file the way the game finds it; (bytes, where) or (None, None)."""
    global _IDX
    p = path.replace('\\', '/').lower()
    for root in (os.path.join(MOD, 'Assets'), os.path.join(GAME, 'Beyond the Sword', 'Assets'), os.path.join(GAME, 'Assets')):
        q = os.path.join(root, *p.split('/'))
        if os.path.exists(q):
            return open(q, 'rb').read(), 'loose ' + os.path.relpath(q, GAME)
    if _IDX is None:
        _IDX = _archives()
    if p in _IDX:
        a, size, off = _IDX[p]
        with open(a, 'rb') as f:
            f.seek(off)
            return f.read(size), os.path.relpath(a, GAME)
    return None, None


def _xml_entries(path, tag):
    s = open(path, encoding='utf-8', errors='replace').read()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    return re.findall(r'<%s>(.*?)</%s>' % (tag, tag), s, re.S)


def _val(e, t):
    m = re.search(r'<%s>([^<]*)</%s>' % (t, t), e)
    return m.group(1).strip() if m else None


def catalogue():
    A = os.path.join(MOD, 'Assets')
    art = {}
    for p in (os.path.join(A, 'XML', 'Art', 'CIV4ArtDefines_Terrain.xml'), os.path.join(A, 'Modules', 'Pepper2000', 'P2K_CIV4ArtDefines_Terrain.xml')):
        for e in _xml_entries(p, 'TerrainArtInfo'):
            art[_val(e, 'Type')] = dict(path=_val(e, 'Path'), detail=_val(e, 'Detail'))
    terr = {}
    for p, src in ((os.path.join(A, 'XML', 'Terrain', 'CIV4TerrainInfos.xml'), 'core'), (os.path.join(A, 'Modules', 'Pepper2000', 'P2K_CIV4TerrainInfos.xml'), 'P2K')):
        for e in _xml_entries(p, 'TerrainInfo'):
            t = _val(e, 'Type')
            a = _val(e, 'ArtDefineTag')
            if t and a in art:
                terr[t] = dict(art=a, source=src, **art[a])
    return terr


def _load(path):
    b, where = fetch(path)
    if b is None:
        return None, None
    tmp = os.path.join(OUT, '_tmp.dds')
    open(tmp, 'wb').write(b)
    img = texkit.load_dds(tmp).astype(np.float64) / 255.0
    os.remove(tmp)
    return img, where


def _full_cells(atlas):
    h, w = atlas.shape[:2]
    c = w // 4
    cells = []
    for k in range(14, (h // c) * 4):
        r, q = divmod(k, 4)
        cell = atlas[r * c:(r + 1) * c, q * c:(q + 1) * c]
        if cell.shape[:2] == (c, c) and cell[..., 3].mean() > 0.97:
            cells.append(cell[..., :3])
    if not cells:          # not an atlas: use the whole picture
        cells = [atlas[..., :3]]
    return cells


def _resize(a, n):
    im = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))
    return np.asarray(im.resize((n, n), Image.BILINEAR if im.width < n else Image.LANCZOS), np.float64) / 255.0


def build():
    os.makedirs(OUT, exist_ok=True)
    db = {}
    for t, info in sorted(catalogue().items()):
        base, bw = _load(info['path']) if info['path'] else (None, None)
        if base is None:
            print('%-34s base texture %s NOT FOUND' % (t, info['path']))
            continue
        det, dw = _load(info['detail']) if info['detail'] else (None, None)
        cells = _full_cells(base)[:4]
        if det is not None:
            d = _resize(det[..., :3], TILE // 2)
            d = np.tile(d, (2, 2, 1)) - 0.5            # detail tiled twice per plot, signed
        else:
            d = np.zeros((TILE, TILE, 3))
        tiles = [np.clip(_resize(c, TILE) + d, 0, 1) for c in cells]
        strip = np.concatenate(tiles, 1)
        fn = t.lower() + '.png'
        Image.fromarray(np.round(strip * 255).astype(np.uint8)).save(os.path.join(OUT, fn))
        allp = np.concatenate([x.reshape(-1, 3) for x in tiles])
        water = any(wd in t for wd in WATER_WORDS)
        space = any(s.lower() in (info['path'] or '').lower() for s in OPEN_SPACE_ART)
        db[t] = dict(short=t.replace('TERRAIN_', '').lower(), art=info['art'], base=info['path'], base_from=bw,
                     detail=info['detail'], detail_from=dw, variants=len(tiles), tile=fn,
                     mean=[round(float(x) * 255) for x in allp.mean(0)], std=[round(float(x) * 255) for x in allp.std(0)],
                     base_mean=[round(float(x) * 255) for x in np.concatenate([c.reshape(-1, 3) for c in cells]).mean(0)],
                     detail_mean=None if det is None else [round(float(x) * 255) for x in det[..., :3].reshape(-1, 3).mean(0)],
                     water=water, open_space=space, source=info['source'])
        print('%-34s mean %s std %s  base %s  detail %s %s%s' % (t, db[t]['mean'], db[t]['std'], bw, dw or 'MISSING',
                                                              ' WATER' if water else '', ' SPACE' if space else ''))
    w, ww = _load('Art/Terrain/Water/Water.dds')
    if w is not None:
        Image.fromarray(np.round(np.clip(w, 0, 1) * 255).astype(np.uint8), 'RGBA').save(os.path.join(OUT, '_water.png'))
        db['_WATER_PLANE'] = dict(texture='Art/Terrain/Water/Water.dds', found=ww, alpha=0.5, repeat_units=1 / 0.0020822511,
                                  mean=[round(float(x) * 255) for x in w[..., :3].reshape(-1, 3).mean(0)])
    json.dump(db, open(os.path.join(OUT, 'terrains.json'), 'w'), indent=1)
    print('%d terrains -> %s' % (len(db), OUT))


_DB = None
_CACHE = {}


def db():
    global _DB
    if _DB is None:
        p = os.path.join(OUT, 'terrains.json')
        if not os.path.exists(p):
            build()
        _DB = json.load(open(p))
    return _DB


def resolve(name):
    d = db()
    n = name.upper()
    if not n.startswith('TERRAIN_'):
        n = 'TERRAIN_' + n
    if n in d:
        return n
    raise KeyError('unknown terrain %s (python terrains.py table lists them)' % name)


def get(name):
    t = resolve(name)
    if t not in _CACHE:
        e = dict(db()[t])
        strip = np.asarray(Image.open(os.path.join(OUT, e['tile'])).convert('RGB'), np.float64) / 255.0
        n = e['variants']
        e['tiles'] = [strip[:, i * TILE:(i + 1) * TILE] for i in range(n)]
        e['type'] = t
        _CACHE[t] = e
    return _CACHE[t]


def water_plane():
    e = db().get('_WATER_PLANE')
    if not e:
        return None
    if '_water' not in _CACHE:
        _CACHE['_water'] = np.asarray(Image.open(os.path.join(OUT, '_water.png')).convert('RGBA'), np.float64) / 255.0
    return dict(e, img=_CACHE['_water'])


def table(names=None):
    d = db()
    rows = ['| terrain | average RGB | std | blend texture (source) | detail texture | kind |', '|---|---|---|---|---|---|']
    for t in (names or sorted(k for k in d if not k.startswith('_'))):
        e = d[t]
        kind = 'water (sea floor)' if e['water'] else ('open space' if e['open_space'] else ('space body' if e['source'] == 'P2K' else 'land'))
        rows.append('| %s | %d %d %d | %d %d %d | %s | %s | %s |' % (t.replace('TERRAIN_', ''), *e['mean'], *e['std'],
                    e['base'].split('/')[-1], (e['detail'] or '-').split('/')[-1] + ('' if e['detail_from'] else ' (missing)'), kind))
    return '\n'.join(rows)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'build':
        build()
    elif len(sys.argv) > 1 and sys.argv[1] == 'table':
        print(table(['TERRAIN_' + a.upper() for a in sys.argv[2:]] or None))
    else:
        print(__doc__)
