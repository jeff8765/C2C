# -*- coding: utf-8 -*-
"""survey_qa.py - look-ups in the live mod for batch QA (read-only).

    python survey_qa.py tech TECH_A TECH_B ...      era, grid x, prerequisites, disabled flag, English name
    python survey_qa.py techgrep REGEX               techs whose Type or English name matches
    python survey_qa.py bonus BONUS_A ...            placement rules of a resource (terrains, features, hills, latitude ...)
    python survey_qa.py bld REGEX [REGEX ...]        live buildings whose English name matches (compact)
    python survey_qa.py btype BUILDING_A ...         one building: tech, obsolete, replacements, class, map category
    python survey_qa.py feat                         features: Type + bNoBonus
A cache of the parsed live XML is kept in _work/survey_cache.pkl (delete it to refresh).
"""
import os, re, sys, pickle, csv
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
STAGING = os.path.dirname(OUT)
HZ = os.path.dirname(STAGING)
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')
CACHE = os.path.join(HERE, 'survey_cache.pkl')


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def val(el, name):
    for c in el:
        if ln(c) == name:
            return (c.text or '').strip()
    return None


def leaves(el, block, leaf):
    for c in el:
        if ln(c) == block:
            return [(x.text or '').strip() for x in c.iter() if ln(x) == leaf]
    return []


def parse(p):
    return etree.parse(p, etree.XMLParser(remove_comments=True, huge_tree=True, recover=True)).getroot()


def mlf_enabled_dirs():
    out = []

    def walk(d):
        mlf = os.path.join(d, 'MLF_CIV4ModularLoadingControls.xml')
        if not os.path.isfile(mlf):
            out.append(d)
            return
        root = parse(mlf)
        for m in root.iter():
            if ln(m) == 'Module':
                name, load = val(m, 'Directory'), val(m, 'bLoad')
                if name and load == '1':
                    walk(os.path.join(d, name))
    walk(os.path.join(ASSETS, 'Modules'))
    return out


def files_with_suffix(suffix):
    res = []
    for base, dirs, fs in os.walk(os.path.join(ASSETS, 'XML')):
        for f in fs:
            if f.lower().endswith(suffix.lower()):
                res.append(os.path.join(base, f))
    for d in mlf_enabled_dirs():
        if os.path.basename(d) == 'Horizons':
            continue
        for base, dirs, fs in os.walk(d):
            for f in fs:
                if f.lower().endswith(suffix.lower()):
                    res.append(os.path.join(base, f))
    return res


def build_cache():
    data = {'tech': {}, 'bonus': {}, 'building': {}, 'feature': {}}
    for f in files_with_suffix('CIV4TechInfos.xml'):
        for el in parse(f).iter():
            if ln(el) == 'TechInfo' and val(el, 'Type'):
                t = val(el, 'Type')
                data['tech'][t] = dict(era=val(el, 'Era'), x=int(val(el, 'iGridX') or 0), y=int(val(el, 'iGridY') or 0),
                                       andp=leaves(el, 'AndPreReqs', 'PrereqTech'), orp=leaves(el, 'OrPreReqs', 'PrereqTech'),
                                       disabled=val(el, 'bDisable') == '1', cost=val(el, 'iCost'), file=os.path.basename(f))
    for f in files_with_suffix('CIV4BonusInfos.xml'):
        for el in parse(f).iter():
            if ln(el) == 'BonusInfo' and val(el, 'Type'):
                t = val(el, 'Type')
                d = {}
                for k in ('BonusClassType', 'TechReveal', 'TechCityTrade', 'TechObsolete', 'iMinLatitude', 'iMaxLatitude', 'bHills',
                          'bFlatlands', 'bPeaks', 'bBonusCoastalOnly', 'bNoRiverSide', 'iMinAreaSize', 'iHealth', 'iHappiness',
                          'iTilesPer', 'iConstAppearance', 'bArea', 'iPlacementOrder'):
                    v = val(el, k)
                    if v is not None:
                        d[k] = v
                d['yields'] = leaves(el, 'YieldChanges', 'iYieldChange')
                d['terrains'] = [(x, y) for x, y in zip(leaves(el, 'TerrainBooleans', 'TerrainType'), leaves(el, 'TerrainBooleans', 'bTerrain'))]
                d['features'] = [(x, y) for x, y in zip(leaves(el, 'FeatureBooleans', 'FeatureType'), leaves(el, 'FeatureBooleans', 'bFeature'))]
                d['featureterrains'] = [(x, y) for x, y in zip(leaves(el, 'FeatureTerrainBooleans', 'TerrainType'), leaves(el, 'FeatureTerrainBooleans', 'bFeatureTerrain'))]
                d['mapcats'] = leaves(el, 'MapCategoryTypes', 'MapCategoryType')
                d['file'] = os.path.basename(f)
                data['bonus'].setdefault(t, []).append(d)
    for f in files_with_suffix('CIV4BuildingInfos.xml'):
        for el in parse(f).iter():
            if ln(el) == 'BuildingInfo' and val(el, 'Type'):
                t = val(el, 'Type')
                d = dict(tech=val(el, 'PrereqTech'), obs=val(el, 'ObsoleteTech'), cost=val(el, 'iCost'),
                         repl=leaves(el, 'ReplacementBuildings', 'BuildingType'), mapcats=leaves(el, 'MapCategoryTypes', 'MapCategoryType'),
                         desc=val(el, 'Description'), maxg=val(el, 'iMaxGlobalInstances'), maxp=val(el, 'iMaxPlayerInstances'),
                         andtechs=leaves(el, 'TechTypes', 'PrereqTech'), bonus=val(el, 'Bonus'),
                         prereqbld=leaves(el, 'PrereqInCityBuildings', 'BuildingType'), file=os.path.basename(f))
                data['building'].setdefault(t, []).append(d)
    for f in files_with_suffix('CIV4FeatureInfos.xml'):
        for el in parse(f).iter():
            if ln(el) == 'FeatureInfo' and val(el, 'Type'):
                data['feature'][val(el, 'Type')] = dict(nobonus=val(el, 'bNoBonus'), file=os.path.basename(f))
    pickle.dump(data, open(CACHE, 'wb'))
    return data


def load():
    if os.path.isfile(CACHE):
        return pickle.load(open(CACHE, 'rb'))
    return build_cache()


def tech_names():
    res = {}
    p = os.path.join(HZ, 'survey', 'tech_coverage.tsv')
    for row in csv.reader(open(p, encoding='utf-8', errors='replace'), delimiter='\t'):
        if row and row[0].startswith('TECH_'):
            res[row[0]] = row[1]
    return res


def bld_names():
    res = {}
    p = os.path.join(HZ, 'survey', 'buildings_all.tsv')
    for row in csv.reader(open(p, encoding='utf-8', errors='replace'), delimiter='\t'):
        if row and row[0].startswith('BUILDING_'):
            res[row[0]] = row
    return res


def main(argv):
    D = load()
    cmd = argv[0]
    if cmd == 'tech':
        nm = tech_names()
        for t in argv[1:]:
            i = D['tech'].get(t)
            if not i:
                print('%s: NOT FOUND' % t)
                continue
            print('%s (%s) era=%s x=%d y=%d cost=%s disabled=%s and=%s or=%s' % (
                t, nm.get(t, '?'), i['era'], i['x'], i['y'], i['cost'], i['disabled'], i['andp'], i['orp']))
    elif cmd == 'techgrep':
        nm = tech_names()
        rx = re.compile(argv[1], re.I)
        for t, i in sorted(D['tech'].items(), key=lambda kv: kv[1]['x']):
            if rx.search(t) or rx.search(nm.get(t, '')):
                print('%-40s %-28s %-12s x=%-3d dis=%d and=%s or=%s' % (t, nm.get(t, '?')[:28], i['era'], i['x'], i['disabled'],
                                                                      ','.join(x[5:] for x in i['andp']), ','.join(x[5:] for x in i['orp'])))
    elif cmd == 'bonus':
        for b in argv[1:]:
            for d in D['bonus'].get(b, []):
                print(b, d['file'])
                for k, v in sorted(d.items()):
                    if k != 'file':
                        print('    %s: %s' % (k, v))
            if b not in D['bonus']:
                print('%s: NOT FOUND' % b)
    elif cmd == 'bld':
        rows = bld_names()
        nm = tech_names()
        for rx in argv[1:]:
            r = re.compile(rx, re.I)
            for t, row in rows.items():
                if r.search(row[1]):
                    # Type EnglishName Class SubClass PrereqTech TechEra TechGridX iCost ... EffTech EffEra EffGridX ObsoleteTech
                    print('%-46s %-34s %-3s tech=%s(x%s) eff=%s(x%s) obs=%s cost=%s map=%s' % (
                        t, row[1][:34], row[2], row[4][5:], row[6], row[22][5:] if len(row) > 22 else '', row[24] if len(row) > 24 else '',
                        row[25][5:] if len(row) > 25 else '', row[7], row[10]))
    elif cmd == 'btype':
        for b in argv[1:]:
            for d in D['building'].get(b, []):
                print(b, d)
    elif cmd == 'feat':
        for f, d in sorted(D['feature'].items()):
            print(f, d)
    elif cmd == 'refresh':
        build_cache()
        print('cache rebuilt')


if __name__ == '__main__':
    main(sys.argv[1:])
