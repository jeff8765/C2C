# -*- coding: utf-8 -*-
"""Lists for the round-9 "Firmament" bench scenarios (r9-bench, 2026-11-16), read from the INSTALLED files
(Assets = the game with the test stage in place) - make_r8_lists.py's rows for round 9's batches plus what round 9 adds.

    python make_r9_lists.py            writes bench\\scenarios\\r9_lists.tsv and prints a summary

Rows (kind TAB Type TAB batch TAB key=value;...), as make_r8_lists.py, and:
  B  every BUILDING_HZ_* of BS BL BM BI BE BH BC BG BZ BR BX BY BQ, with the extra keys
       gbc   GlobalBuildingExtraCommerces as PARTNER:c0/c1/c2/c3,...
       ucp   UnitCombatProdModifiers as UNITCOMBAT:n,...
       ucx   UnitCombatFreeExperiences as UNITCOMBAT:n,...
       sprop static Properties as PROPERTY:n,...
       pms   PropertyManipulators constant sources as PROPERTY:n,...
       fbn   ExtraFreeBonuses with their counts as BONUS:n,...
  R9R  a resource of BR or BI: reveal, trade, order, art, terr, feat, cats, yc, build / improvement (BR)
  R9I  an improvement of BR: its BonusTypeStructs (BONUS:makesValid:trade:y0/y1/y2), terrain makes valid, upgrade
  R9D  a build of BR: its improvement, time
  R9W  a worker: every build any definition of it lists (core + modules; a merge entry is a union)
  R9T  another Type of round 9 (event trigger, event, concept page, hint) - must resolve
  C    counts per kind of the _HZ_ Types the installed pack defines (make_r8_lists.counts) + C R9:<kind> of round 9
"""
import importlib.util, io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('m8', os.path.join(HERE, 'make_r8_lists.py'))
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)
R9B = 'BS BL BM BI BE BH BC BG BZ BR BX BY BQ BA BK'.split()
M.R7 = re.compile(r'^Horizons_(%s)_' % '|'.join(R9B))
MDIR = M.MDIR = os.environ.get('R9_MDIR', M.MDIR)        # R9_MDIR: a scratch copy for a dry run before the stage is in
ln, kids, val, texts, ints = M.ln, M.kids, M.val, M.texts, M.ints
_brow8 = M.brow


def brow9(b):
    d = _brow8(b)
    g = []
    for lst in kids(b, 'GlobalBuildingExtraCommerces'):
        for e in lst:
            bt = val(e, 'BuildingType')
            cc = ints(e, 'CommerceChanges')
            g.append('%s:%s' % (bt, '/'.join(str(v) for v in (cc + [0, 0, 0, 0])[:4])))
    d['gbc'] = ','.join(g)
    u = []
    for lst in kids(b, 'UnitCombatProdModifiers'):
        for e in lst:
            u.append('%s:%s' % (val(e, 'UnitCombatProd'), val(e, 'iUnitCombatProdModifier', '0')))
    d['ucp'] = ','.join(u)
    x = []
    for lst in kids(b, 'UnitCombatFreeExperiences'):
        for e in lst:
            vals = [(c.text or '').strip() for c in e]
            if len(vals) == 2:
                x.append('%s:%s' % (vals[0], vals[1]))
    d['ucx'] = ','.join(x)
    sp = []
    for lst in kids(b, 'Properties'):
        for e in lst:
            sp.append('%s:%s' % (val(e, 'PropertyType'), val(e, 'iPropertyValue', '0')))
    d['sprop'] = ','.join(sp)
    pm = []
    for lst in kids(b, 'PropertyManipulators'):
        for e in lst:
            if ln(e) == 'PropertySource' and val(e, 'PropertySourceType') == 'PROPERTYSOURCE_CONSTANT':
                pm.append('%s:%s' % (val(e, 'PropertyType'), val(e, 'iAmountPerTurn', '0')))
    d['pms'] = ','.join(pm)
    fb = []
    for lst in kids(b, 'ExtraFreeBonuses'):
        for e in lst:
            fb.append('%s:%s' % (val(e, 'FreeBonus'), val(e, 'iNumFreeBonuses', '1')))
    d['fbn'] = ','.join(fb)
    for tag in ('iExperience', 'iBombardDefense', 'iAllCityDefense', 'iRevIdxLocal', 'iLineOfSight', 'iHappinessPercentPerPopulation'):
        v = val(b, tag, '0')
        if v not in ('', '0'):
            d['e_' + tag] = v
    return d


M.brow = brow9


def files(suffix):
    return [os.path.join(MDIR, f) for f in sorted(os.listdir(MDIR)) if M.R7.match(f) and f.endswith(suffix)]


def r9_resources():
    rows = []
    for f in files('_CIV4BonusInfos.xml'):
        batch = M.R7.match(os.path.basename(f)).group(1)
        for lst in ET.parse(f).getroot():
            for b in kids(lst, 'BonusInfo'):
                ty = val(b, 'Type')
                rows.append(('R9R', ty, batch, {'reveal': val(b, 'TechReveal'), 'trade': val(b, 'TechCityTrade'), 'cls': val(b, 'BonusClassType'),
                                               'order': val(b, 'iPlacementOrder', '-1'), 'art': val(b, 'ArtDefineTag'),
                                               'terr': ','.join(texts(b, ('TerrainBooleans', 'TerrainType'))),
                                               'fterr': ','.join(texts(b, ('FeatureTerrainBooleans', 'TerrainType'))),
                                               'feat': ','.join(texts(b, ('FeatureBooleans', 'FeatureType'))),
                                               'cats': ','.join(texts(b, ('MapCategoryTypes', 'MapCategoryType'))),
                                               'yc': ','.join(str(v) for v in ints(b, 'YieldChanges')), 'health': val(b, 'iHealth', '0'),
                                               'happy': val(b, 'iHappiness', '0')}))
    return rows


def r9_improvements():
    rows = []
    for f in files('_CIV4ImprovementInfos.xml'):
        batch = M.R7.match(os.path.basename(f)).group(1)
        for lst in ET.parse(f).getroot():
            for e in kids(lst, 'ImprovementInfo'):
                rows.append(('R9I', val(e, 'Type'), batch, {'structs': ','.join(M.structs(e)), 'tmv': ','.join(texts(e, ('TerrainMakesValids', 'TerrainMakesValid', 'TerrainType'))),
                                                             'up': val(e, 'ImprovementUpgrade'), 'art': val(e, 'ArtDefineTag'),
                                                             'yc': ','.join(str(v) for v in ints(e, 'YieldChanges'))}))
    for f in files('_CIV4BuildInfos.xml'):
        batch = M.R7.match(os.path.basename(f)).group(1)
        for lst in ET.parse(f).getroot():
            for e in kids(lst, 'BuildInfo'):
                rows.append(('R9D', val(e, 'Type'), batch, {'imp': val(e, 'ImprovementType'), 'time': val(e, 'iTime', '0'),
                                                             'tech': val(e, 'PrereqTech')}))
    return rows


WORKERS = ('UNIT_SOLARSAIL_WORKER', 'UNIT_MAGSAIL_WORKER', 'UNIT_NANOWORKER')


def r9_workers():
    defs = M.all_defs('UnitInfos.xml', 'UnitInfo')
    rows = []
    for u in WORKERS:
        allb = []
        per = []
        for f, e in defs.get(u, []):
            bs = texts(e, ('Builds', 'BuildType'))
            per.append('%s:%d' % (os.path.basename(f), len(bs)))
            for x in bs:
                if x not in allb:
                    allb.append(x)
        rows.append(('R9W', u, '-', {'builds': ','.join(allb), 'files': ','.join(per)}))
    return rows


def r9_others():
    rows = []
    for suffix, tag in (('_CIV4EventTriggerInfos.xml', 'EventTriggerInfo'), ('_CIV4EventInfos.xml', 'EventInfo'),
                        ('_CIV4NewConceptInfos.xml', 'NewConceptInfo'), ('_CIV4Hints.xml', 'HintInfo')):
        for f in files(suffix):
            batch = M.R7.match(os.path.basename(f)).group(1)
            for lst in ET.parse(f).getroot():
                for e in kids(lst, tag):
                    ty = val(e, 'Type') or val(e, 'Text')
                    rows.append(('R9T', ty, batch, {'kind': tag, 'desc': val(e, 'Description') or val(e, 'Text')}))
    return rows


if __name__ == '__main__':
    b, tagcount = M.buildings()
    r = r9_resources()
    im = r9_improvements()
    w = r9_workers()
    o = r9_others()
    c = M.counts()
    m = M.terrains()
    out = []
    for kind, ty, batch, d in b + r + im + w + o + m:
        out.append('%s\t%s\t%s\t%s' % (kind, ty, batch, ';'.join('%s=%s' % (k, v) for k, v in sorted(d.items()) if v not in ('', '0', None))))
    for k in sorted(c):
        out.append('C\t%s\t-\tn=%d' % (k, c[k]))
    per = {}
    for kind, ty, batch, d in b:
        per[batch] = per.get(batch, 0) + 1
    out.append('C\tR9:BuildingInfo\t-\tn=%d' % len(b))
    out.append('C\tR9:BonusInfo\t-\tn=%d' % len(r))
    out.append('C\tR9:ImprovementInfo\t-\tn=%d' % len([x for x in im if x[0] == 'R9I']))
    out.append('C\tR9:BuildInfo\t-\tn=%d' % len([x for x in im if x[0] == 'R9D']))
    io.open(os.path.join(HERE, 'r9_lists.tsv'), 'w', encoding='ascii', newline='\n').write('\n'.join(out) + '\n')
    print('buildings %d (%s)' % (len(b), ' '.join('%s %d' % kv for kv in sorted(per.items()))))
    print('  world wonders %d, national wonders %d, ConstructCondition %d, PrereqInCity %d, raw vicinity %d, PrereqBonuses/Bonus %d, '
          'terrain gate %d, feature gate %d, gbc %d, ucp %d, sprop %d, pms %d, fbn %d' % (
              len([1 for x in b if x[3].get('ww')]), len([1 for x in b if x[3].get('nw')]), len([1 for x in b if x[3].get('cond')]),
              len([1 for x in b if x[3].get('incity')]), len([1 for x in b if x[3].get('raw')]),
              len([1 for x in b if x[3].get('bonus') or x[3].get('orbonus')]), len([1 for x in b if x[3].get('terr')]),
              len([1 for x in b if x[3].get('feat')]), len([1 for x in b if x[3].get('gbc')]), len([1 for x in b if x[3].get('ucp')]),
              len([1 for x in b if x[3].get('sprop')]), len([1 for x in b if x[3].get('pms')]), len([1 for x in b if x[3].get('fbn')])))
    oth = {}
    for x in b:
        for t in x[3].get('other', '').split(','):
            if t:
                oth[t] = oth.get(t, 0) + 1
    print('  requirement tags the sweep does not set up: %s' % sorted(oth.items()))
    print('resources %d, improvements %d, builds %d, workers %s, other Types %d' % (len(r), len([x for x in im if x[0] == 'R9I']),
          len([x for x in im if x[0] == 'R9D']), [(x[1], len(x[3]['builds'].split(','))) for x in w], len(o)))
    print('pack Types per kind (installed): %s' % sorted(c.items()))
