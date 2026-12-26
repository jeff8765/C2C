# -*- coding: utf-8 -*-
"""Round 10 ENGINE_MAP_GFX: where the models of the live improvements are, how big they are, and how they are drawn.

Read only. Reads the mod's improvement infos + improvement art defines (main XML and modules, zWIP skipped),
the plot LSystem, the modmod's improvement infos (bSecondaryLayer list, as DATA), and the FPK indexes of vanilla /
BtS / mod plus the loose Assets folders. Writes ONLY into this script's folder:

    models_table.tsv       one row per live improvement: art tag, NIF, where found, bytes, KFM, fScale,
                           bExtraAnimations, LSystem-drawn?, modmod secondary?
    models\<key>\...       copies of selected model files (for bounds), extracted from FPK / loose files
    models_bounds.txt      world-space bounds (after fScale) of the selected models

Usage: python -I model_survey.py table          (fast: XML + indexes, no model reads)
       python -I model_survey.py bounds         (extracts + measures the KEY models; ~1 min, single core)
"""
import os
import re
import sys
import glob
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
BTS = os.path.dirname(os.path.dirname(MOD))
CIV = os.path.dirname(BTS)
sys.path.insert(0, os.path.join(HZ, 'art'))
import fpk  # noqa: E402  (HZ/art/fpk.py: index reader, read only)

ARCH = [os.path.join(CIV, 'Assets', 'Art0.FPK'), os.path.join(BTS, 'Assets', 'Art0.FPK')] + \
       [os.path.join(MOD, 'Assets', n) for n in ('C2C0.FPK', 'C2C1.FPK', 'C2C2.FPK', 'C2C3.FPK', 'C2CPatch0.FPK')]
LOOSE = [os.path.join(CIV, 'Assets'), os.path.join(BTS, 'Assets'), os.path.join(MOD, 'Assets')]
MODMOD_IMP = os.path.join(HZ, 'content', 'r10', 'reference', 'modmod_pkg', 'Assets', 'XML', 'Terrain', 'CIV4ImprovementInfos.xml')


def parse(path):
    raw = open(path, 'rb').read().decode('utf-8', 'replace')
    raw = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group()), raw, flags=re.S)
    raw = re.sub(r'\sxmlns(:\w+)?="[^"]*"', '', raw)
    raw = re.sub(r'^\s*<\?xml[^>]*\?>', '', raw)
    raw = re.sub(r'<(/?)[A-Za-z_][\w.-]*:', r'<\1', raw)          # drop element prefixes
    raw = re.sub(r'\s[A-Za-z_][\w.-]*:[A-Za-z_][\w.-]*="[^"]*"', '', raw)  # drop prefixed attributes
    try:
        return ET.fromstring(raw)
    except ET.ParseError as ex:
        print('PARSE FAIL', path, ex, file=sys.stderr)
        return ET.fromstring('<x/>')


def t(e, name, d=''):
    c = e.find(name)
    return (c.text or '').strip() if c is not None and c.text else d


def xml_files(pattern):
    out = []
    for p in glob.glob(os.path.join(MOD, 'Assets', 'XML', '**', pattern), recursive=True) + \
            glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', pattern), recursive=True):
        if '\\zWIP\\' in p or '/zWIP/' in p:
            continue
        out.append(p)
    return sorted(set(out))


def improvements():
    imps = {}
    for f in xml_files('*CIV4ImprovementInfos.xml'):
        r = parse(f)
        for e in r.iter('ImprovementInfo'):
            typ = t(e, 'Type')
            if not typ:
                continue
            imps[typ] = dict(file=os.path.basename(f), art=t(e, 'ArtDefineTag'), water=t(e, 'bWaterImprovement') == '1',
                             gfx_only=t(e, 'bGraphicalOnly') == '1', upgrade=t(e, 'ImprovementUpgrade'),
                             pillage=t(e, 'ImprovementPillage'), places_feature=t(e, 'bPlacesFeature') == '1')
    return imps


def art_defines():
    arts = {}
    for f in xml_files('*ArtDefines_Improvement.xml'):
        r = parse(f)
        for e in r.iter('ImprovementArtInfo'):
            typ = t(e, 'Type')
            if typ:
                arts[typ] = dict(nif=t(e, 'NIF'), kfm=t(e, 'KFM'), scale=t(e, 'fScale', '1'), extra=t(e, 'bExtraAnimations', '0'),
                                 file=os.path.basename(f))
    return arts


def lsystem():
    r = parse(os.path.join(MOD, 'Assets', 'XML', 'Buildings', 'CIV4PlotLSystem.xml'))
    named = {}
    for n in r.iter('LNode'):
        for ar in n.findall('ArtRef'):
            imps, nif = [], None
            for a in ar.findall('Attribute'):
                if a.get('Class') == 'Improvement':
                    imps += [x.strip() for x in (a.text or '').split(',')]
                if a.get('Class') == 'Scalar' and (a.text or '').startswith('NIF:'):
                    nif = a.text[4:]
            for i in imps:
                if i.startswith('IMPROVEMENT_') and i != 'IMPROVEMENT_ALL':
                    named.setdefault(i, set()).add(nif)
    return named


def modmod_secondary():
    out = []
    if os.path.isfile(MODMOD_IMP):
        r = parse(MODMOD_IMP)
        for e in r.iter('ImprovementInfo'):
            if t(e, 'bSecondaryLayer') == '1':
                out.append(t(e, 'Type'))
    return out


def file_index():
    idx = {}
    for a in ARCH:
        if os.path.isfile(a):
            for name, (size, off) in fpk.read_index(a).items():
                idx[name] = ('fpk:' + os.path.basename(os.path.dirname(a)) + '/' + os.path.basename(a), size, a, off)
    for root in LOOSE:
        art = os.path.join(root, 'Art')
        if not os.path.isdir(art):
            art = os.path.join(root, 'art')
        for dp, dn, fn in os.walk(art):
            for f in fn:
                if f.lower().endswith(('.nif', '.kfm', '.kf')):
                    full = os.path.join(dp, f)
                    rel = os.path.relpath(full, root).replace('\\', '/').lower()
                    idx[rel] = ('loose:' + ('mod' if root.startswith(MOD) else ('bts' if root.startswith(BTS) else 'civ4')),
                                os.path.getsize(full), full, None)
    return idx


def norm(p):
    return p.replace('\\', '/').lower().split('::')[0]


def table():
    imps, arts, ls, sec = improvements(), art_defines(), lsystem(), set(modmod_secondary())
    idx = file_index()
    rows = []
    for typ in sorted(imps):
        i = imps[typ]
        a = arts.get(i['art'], {})
        nif = a.get('nif', '')
        hit = idx.get(norm(nif)) if nif else None
        kfm = a.get('kfm', '')
        khit = idx.get(norm(kfm)) if kfm else None
        rows.append([typ, i['file'], i['art'], nif, hit[0] if hit else ('MISSING' if nif else '-'), str(hit[1]) if hit else '',
                     kfm, 'yes' if khit else ('MISSING' if kfm else '-'), a.get('scale', ''), a.get('extra', ''),
                     'L' if typ in ls else '', 'SEC' if typ in sec else '', 'water' if i['water'] else '',
                     'gfxonly' if i['gfx_only'] else '', 'placesfeat' if i['places_feature'] else ''])
    with open(os.path.join(HERE, 'models_table.tsv'), 'w', encoding='ascii', errors='replace') as f:
        f.write('\t'.join(['type', 'file', 'art', 'nif', 'where', 'bytes', 'kfm', 'kfm?', 'fScale', 'bExtraAnim',
                           'lsystem', 'modmod_sec', 'water', 'gfxonly', 'placesfeature']) + '\n')
        for r in rows:
            f.write('\t'.join(r) + '\n')
    # summary
    n = len(rows)
    with_nif = [r for r in rows if r[3]]
    sizes = [int(r[5]) for r in rows if r[5]]
    uniq = {}
    for r in rows:
        if r[5]:
            uniq[norm(r[3])] = int(r[5])
    animated = [r for r in rows if r[7] == 'yes']
    print('improvements', n, 'with NIF', len(with_nif), 'found', len(sizes), 'missing', sum(1 for r in rows if r[4] == 'MISSING'))
    print('distinct NIF files', len(uniq), 'bytes total', sum(uniq.values()), 'median', sorted(uniq.values())[len(uniq) // 2] if uniq else 0,
          'max', max(uniq.values()) if uniq else 0)
    print('with KFM (animated)', len(animated), 'bExtraAnimations=1', sum(1 for r in rows if r[9] == '1'))
    print('LSystem-drawn', sum(1 for r in rows if r[10]), 'modmod secondary', sorted(sec))
    print('where:', {w: sum(1 for r in rows if r[4].startswith(w)) for w in ('fpk', 'loose', 'MISSING', '-')})
    print('LSystem improvements not in the infos:', sorted(set(ls) - set(imps)))
    return rows


KEY = {
    # key: improvement type whose art define NIF is measured (plus the LSystem NIFs listed separately below)
    'windmill': 'IMPROVEMENT_WINDMILL', 'wind_turbine': 'IMPROVEMENT_MODERN_WINDMILL', 'watermill': 'IMPROVEMENT_WATERMILL',
    'hydro_dam': 'IMPROVEMENT_HYDRO_DAM', 'wooden_watchtower': 'IMPROVEMENT_WOODEN_WATCHTOWER',
    'stone_watchtower': 'IMPROVEMENT_STONE_WATCHTOWER', 'steel_watchtower': 'IMPROVEMENT_STEEL_WATCHTOWER',
    'radar_tower': 'IMPROVEMENT_RADAR_TOWER', 'radio_tower': 'IMPROVEMENT_RADIO_TOWER', 'well': 'IMPROVEMENT_GROUNDWATER_WELL',
    'solar': 'IMPROVEMENT_SOLAR_PANELS', 'solar_fuel': 'IMPROVEMENT_SOLAR_FUEL_ARRAY', 'vertical_farm': 'IMPROVEMENT_VERTICAL_FARM',
    'fort': 'IMPROVEMENT_FORT', 'mine': 'IMPROVEMENT_MINE', 'farm': 'IMPROVEMENT_FARM', 'town': 'IMPROVEMENT_TOWN',
    'cottage': 'IMPROVEMENT_COTTAGE', 'quarry': 'IMPROVEMENT_QUARRY', 'pasture': 'IMPROVEMENT_PASTURE',
    'workshop': 'IMPROVEMENT_WORKSHOP', 'sea_mill': 'IMPROVEMENT_SEA_MILL', 'tidal': 'IMPROVEMENT_TIDAL_HARNESS',
    'fishing_boats': 'IMPROVEMENT_FISHING_BOATS', 'lumbermill': 'IMPROVEMENT_LUMBERMILL', 'plantation': 'IMPROVEMENT_PLANTATION',
    'command_bunker': 'IMPROVEMENT_COMMAND_BUNKER', 'archaeological': 'IMPROVEMENT_ARCHEOLOGICAL_SITE',
    'desert_windmill': 'IMPROVEMENT_DESERT_WINDMILL', 'core_mine': 'IMPROVEMENT_CORE_MINE', 'shaft_mine': 'IMPROVEMENT_SHAFT_MINE',
    'modern_mine': 'IMPROVEMENT_MODERN_MINE', 'geothermal': 'IMPROVEMENT_GEOTHERMAL_FACTORY',
}
EXTRA_NIFS = {   # LSystem-placed pieces (path as in CIV4PlotLSystem.xml), scale 1 unless the ArtRef says otherwise
    'ls_mine_modern': 'Art/Structures/Improvements/Mine/Mine_Modern.nif',
    'ls_mine': 'Art/Structures/Improvements/Mine/Mine.nif',
    'ls_fort': 'Art/Structures/Improvements/Fort/eu_an_fort.nif',
    'ls_crops_4x4': 'Art/Structures/Improvements/Farm/crops_w.nif',
}


def bounds():
    sys.path.insert(0, os.path.join(HZ, 'art3d'))
    import numpy as np
    import nifkit  # read only use: nifkit.load
    imps, arts = improvements(), art_defines()
    idx = file_index()
    outdir = os.path.join(HERE, 'models')
    os.makedirs(outdir, exist_ok=True)
    lines = []
    todo = []
    for key, typ in KEY.items():
        i = imps.get(typ)
        if not i:
            lines.append('%-18s %s not live' % (key, typ))
            continue
        a = arts.get(i['art'], {})
        todo.append((key, typ, a.get('nif', ''), float(a.get('scale', '1') or 1), a.get('kfm', '')))
    for key, nif in EXTRA_NIFS.items():
        todo.append((key, '(lsystem)', nif, 1.0, ''))
    for key, typ, nif, scale, kfm in todo:
        hit = idx.get(norm(nif))
        if not hit:
            lines.append('%-18s %-34s %s NOT FOUND' % (key, typ, nif))
            continue
        where, size, src, off = hit
        d = os.path.join(outdir, key)
        os.makedirs(d, exist_ok=True)
        dst = os.path.join(d, os.path.basename(norm(nif)))
        if off is None:
            data = open(src, 'rb').read()
        else:
            with open(src, 'rb') as f:
                f.seek(off)
                data = f.read(size)
        open(dst, 'wb').write(data)
        try:
            m = nifkit.load(dst)
        except Exception as ex:  # noqa: BLE001
            lines.append('%-18s %-34s %s %s bytes %d READ FAIL %s' % (key, typ, nif, where, size, str(ex)[:80]))
            continue
        vs = [s['v'] for s in m['shapes'] if len(s['v']) and not s['hidden']]
        if not vs:
            lines.append('%-18s %-34s %s %s no visible geometry; skipped %s' % (key, typ, nif, where, sorted(set(m['skipped']))[:6]))
            continue
        v = np.vstack(vs) * scale
        tris = sum(len(s['f']) for s in m['shapes'])
        lo, hi = v.min(0), v.max(0)
        # footprint: extent of geometry above 3 units (ignores flat ground plates / shadows)
        above = v[v[:, 2] > 3.0]
        if len(above):
            alo, ahi = above.min(0), above.max(0)
            foot = 'x %.0f..%.0f y %.0f..%.0f' % (alo[0], ahi[0], alo[1], ahi[1])
        else:
            foot = 'flat'
        names = sorted(set(s['name'] for s in m['shapes']))[:8]
        lines.append('%-18s %-34s scale %.2f  %s  bytes %d  tris %d  kfm %s\n    world x %.0f..%.0f  y %.0f..%.0f  z %.0f..%.0f  '
                     '(%.0f x %.0f)  above-z3 %s  shapes %d %s skipped %s' % (
                         key, typ, scale, nif, size, tris, kfm or '-', lo[0], hi[0], lo[1], hi[1], lo[2], hi[2],
                         hi[0] - lo[0], hi[1] - lo[1], foot, len(m['shapes']), names, sorted(set(m['skipped']))[:6]))
    with open(os.path.join(HERE, 'models_bounds.txt'), 'w', encoding='ascii', errors='replace') as f:
        f.write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    if sys.argv[1:] == ['table']:
        table()
    elif sys.argv[1:] == ['bounds']:
        bounds()
    else:
        print(__doc__)
