"""Round 17 Stage C (r17-tools, 2026-12-19): the numbers of round 17, counted from the staging mirror HZ\\staging\\<B>
(the files the live assembly gathers) and the census of R17\\research. Writes R17\\COUNTS_R17.md and
R17\\tools\\_stagec\\items_r17.json (one row per building, used by the guide and the catalogue). Read-only otherwise.

    python -B counts_r17.py [--staging <root>]
"""
import collections
import csv
import json
import os
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
R17 = os.path.normpath(os.path.join(HERE, '..'))
HZ = os.path.normpath(os.path.join(R17, '..', '..'))
STAGING = sys.argv[sys.argv.index('--staging') + 1] if '--staging' in sys.argv else os.path.join(HZ, 'staging')
PROD = os.path.join(HZ, 'art', 'prod')
OUT_MD = os.path.join(R17, 'COUNTS_R17.md')
OUT_J = os.path.join(HERE, '_stagec', 'items_r17.json')
CODES = ['FP', 'FQ', 'FH', 'FL', 'FM', 'FR', 'FI', 'FT', 'FU', 'FO', 'FS']
ERAS = ['C2C_ERA_PREHISTORIC', 'C2C_ERA_ANCIENT', 'C2C_ERA_CLASSICAL', 'C2C_ERA_MEDIEVAL', 'C2C_ERA_RENAISSANCE',
        'C2C_ERA_INDUSTRIAL', 'C2C_ERA_ATOMIC', 'C2C_ERA_INFORMATION', 'C2C_ERA_NANOTECH', 'C2C_ERA_TRANSHUMAN',
        'C2C_ERA_GALACTIC']
ERA_SHORT = dict(zip(ERAS, ['PRE', 'ANC', 'CLA', 'MED', 'REN', 'IND', 'ATO', 'INF', 'NAN', 'TRA', 'GAL']))
GATE_TAGS = ('Bonus', 'PrereqBonuses', 'PrereqOrBonuses', 'PrereqBonus', 'PrereqVicinityBonus', 'PrereqOrVicinityBonuses')


def ln(t):
    return t.split('}')[-1] if isinstance(t, str) else ''


def kids(e):
    return dict((ln(c.tag), c) for c in e)


def txt(e, tag):
    c = kids(e).get(tag)
    return (c.text or '').strip() if c is not None else ''


def ival(s):
    try:
        return int(s)
    except (TypeError, ValueError):
        return 0


def production(e):
    """True when any yield tag of the building gives production (index 1) - value_r17.production's rule."""
    for c in e:
        if 'Yield' not in ln(c.tag):
            continue
        sub = list(c)
        if sub and all(ln(x.tag) == 'iYield' for x in sub):
            if len(sub) > 1 and ival(sub[1].text) > 0:
                return True
            continue
        for ent in sub:
            ys = [ival(x.text) for x in ent.iter() if ln(x.tag) == 'iYield']
            if len(ys) > 1 and ys[1] > 0:
                return True
    return False


def yields(e, tag):
    c = kids(e).get(tag)
    if c is None:
        return [0, 0, 0]
    v = [ival(x.text) for x in c if ln(x.tag) == 'iYield']
    return (v + [0, 0, 0])[:3]


def commerces(e, tag):
    c = kids(e).get(tag)
    if c is None:
        return [0, 0, 0, 0]
    v = [ival(x.text) for x in c if ln(x.tag) == 'iCommerce']
    return (v + [0, 0, 0, 0])[:4]


def texts(b):
    out = {}
    d = os.path.join(STAGING, b, 'XML', 'GameText', 'Modules', 'Horizons')
    for p in sorted(os.listdir(d)):
        for el in ET.parse(os.path.join(d, p)).getroot().iter():
            if ln(el.tag) == 'TEXT':
                k = dict((ln(c.tag), (c.text or '').strip()) for c in el)
                if k.get('Tag'):
                    out[k['Tag']] = k.get('English', '')
    return out


def read_tsv(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def names():
    out = {}
    for r in read_tsv(os.path.join(HERE, 'names_existing_r17.tsv')):
        if r['kind'] in ('tech', 'era', 'building', 'bonus', 'terrain', 'feature', 'unitcombat', 'specialist'):
            out.setdefault(r['type'], r['name'])
    return out


def items():
    refs = json.load(open(os.path.join(HERE, 'hz_refs_r17.json'), encoding='utf-8'))
    out = []
    files = []
    for b in CODES:
        tx = texts(b)
        art = {}
        d = os.path.join(STAGING, b, 'Modules', 'Horizons')
        for f in sorted(os.listdir(d)):
            files.append((b, f))
            if f.endswith('_CIV4ArtDefines_Building.xml'):
                for el in ET.parse(os.path.join(d, f)).getroot().iter():
                    if ln(el.tag) == 'BuildingArtInfo':
                        art[txt(el, 'Type')] = txt(el, 'Button')
        for f in sorted(os.listdir(os.path.join(STAGING, b, 'XML', 'GameText', 'Modules', 'Horizons'))):
            files.append((b, f))
        for f in sorted(os.listdir(d)):
            if not f.endswith('_CIV4BuildingInfos.xml'):
                continue
            for e in ET.parse(os.path.join(d, f)).getroot().iter():
                if ln(e.tag) != 'BuildingInfo':
                    continue
                t = txt(e, 'Type')
                cls = 'WW' if txt(e, 'iMaxGlobalInstances') == '1' else ('NW' if txt(e, 'iMaxPlayerInstances') == '1' else 'REG')
                tech = txt(e, 'PrereqTech')
                rt = refs['techs'][tech]
                button = art.get(txt(e, 'ArtDefineTag'), '')
                pid = os.path.splitext(os.path.basename(button.replace('\\', '/')))[0].lower()
                gates = []
                for g in GATE_TAGS:
                    c = kids(e).get(g)
                    if c is None:
                        continue
                    vals = [(x.text or '').strip() for x in c.iter() if (x.text or '').strip().startswith('BONUS_')]
                    gates += vals
                water = [k for k in ('bWater', 'bRiver', 'bFreshWater') if txt(e, k) == '1']
                terr = [(x.text or '').strip() for x in e.iter() if ln(x.tag) in ('TerrainType', 'FeatureType')]
                out.append(dict(
                    b=b, type=t, cls=cls, tech=tech, era=rt['era'], col=rt['gx'], name=tx.get(txt(e, 'Description'), ''),
                    strat=tx.get(txt(e, 'Strategy'), ''), pedia=tx.get(txt(e, 'Civilopedia'), ''),
                    help=tx.get(txt(e, 'Help'), '') if txt(e, 'Help') else '',
                    cost=ival(txt(e, 'iCost')), obsolete=txt(e, 'ObsoleteTech'),
                    cats=[(x.text or '').strip() for x in e.iter() if ln(x.tag) == 'MapCategoryType'],
                    prod=production(e), gates=gates, water=water, terrain=terr,
                    power=txt(e, 'bPrereqPower') == '1', movie=txt(e, 'MovieDefineTag'), pid=pid,
                    yc=yields(e, 'YieldChanges'), ym=yields(e, 'YieldModifiers'),
                    cc=commerces(e, 'CommerceChanges'), cm=commerces(e, 'CommerceModifiers'),
                    happy=ival(txt(e, 'iHappiness')), health=ival(txt(e, 'iHealth')),
                    gpp=ival(txt(e, 'iGreatPeopleRateChange')), gp=txt(e, 'GreatPeopleUnitType'),
                    xp=ival(txt(e, 'iExperience')), defense=ival(txt(e, 'iDefense')),
                    routes=ival(txt(e, 'iTradeRoutes')), routemod=ival(txt(e, 'iTradeRouteModifier'))))
    for g in ('FG',):
        for sub in (('Modules', 'Horizons'), ('XML', 'GameText', 'Modules', 'Horizons')):
            for f in sorted(os.listdir(os.path.join(STAGING, g, *sub))):
                files.append((g, f))
    return out, files


def census():
    rows = read_tsv(os.path.join(R17, 'research', 'thin_techs_r17.tsv'))
    summ = {}
    for line in open(os.path.join(R17, 'research', 'THIN_SUMMARY_R17.txt'), encoding='utf-8'):
        p = line.split()
        if len(p) >= 7 and (p[0] in ERA_SHORT.values() or p[0] == 'all'):
            summ[p[0]] = dict(techs=int(p[1]), per=p[2], none=int(p[3]), one=int(p[4]), thin=int(p[5]), need=int(p[6]),
                              ww=p[7] if len(p) > 7 else '')
    return rows, summ


def main():
    its, files = items()
    nm = names()
    plan, summ = census()
    os.makedirs(os.path.dirname(OUT_J), exist_ok=True)
    # pictures
    miss = []
    for i in its:
        i['icon'] = os.path.isfile(os.path.join(PROD, 'icon', i['pid'] + '.png'))
        i['splash'] = os.path.isfile(os.path.join(PROD, 'splash', i['pid'] + '.png')) if i['cls'] != 'REG' else None
        if not i['icon']:
            miss.append('icon ' + i['pid'])
        if i['cls'] != 'REG' and not i['splash']:
            miss.append('splash ' + i['pid'])
        i['tech_name'] = nm.get(i['tech'], i['tech'])
        i['era_name'] = nm.get(i['era'], i['era'])
    json.dump(its, open(OUT_J, 'w', encoding='utf-8'), indent=0, ensure_ascii=True)

    techs = set(i['tech'] for i in its)
    plan_need = dict((r['tech'], ival(r['need'])) for r in plan)
    per_tech = collections.Counter(i['tech'] for i in its)
    unmet = [t for t, n in plan_need.items() if per_tech[t] < n]
    off_plan = sorted(techs - set(plan_need))
    over = [t for t in techs if t in plan_need and per_tech[t] > plan_need[t]]
    K = collections.Counter(i['cls'] for i in its)
    reg = [i for i in its if i['cls'] == 'REG']
    n_icons = sum(1 for i in its if i['icon'])
    n_spl = sum(1 for i in its if i['splash'])

    L = []
    w = L.append
    w('# Round 17 "Mosaic" - the numbers (from the staging mirror, %s)' % __import__('time').strftime('%Y-%m-%d %H:%M'))
    w('')
    w('Counted by `content\\r17\\tools\\counts_r17.py` from the staging mirror `HZ\\staging\\<B>` (the files the live assembly')
    w('gathers; `sync_staging_r17.py check` = 0 differ), the census of `content\\r17\\research` and the pictures in `HZ\\art\\prod`.')
    w('A World Wonder (WW) is a building with iMaxGlobalInstances 1, a National Wonder (NW) one with iMaxPlayerInstances 1;')
    w('B are ordinary buildings. The era of a building is the era of its technology (`PrereqTech`). Round 17 adds no')
    w('technology, civic, unit or other kind. After the live install these numbers are to be re-counted from `HZ\\final`.')
    w('')
    w('## The census (decision 1, FLOOR = 2)')
    w('')
    w('A building COUNTS for its technology when it is buildable, general (no religion, corporation or civic gate) and')
    w('worthwhile (value per 1,000 hammers at or above the 25th percentile of the core buildings of its class and era).')
    w('The 35 religion-founding technologies are exempt.')
    w('')
    w('| Era | Technologies | items per tech | with none | with one | thin | new items |')
    w('|---|---:|---:|---:|---:|---:|---:|')
    for e in ERAS:
        s = summ.get(ERA_SHORT[e])
        if s:
            w('| %s | %d | %s | %d | %d | %d | %d |' % (nm.get(e, e), s['techs'], s['per'], s['none'], s['one'], s['thin'], s['need']))
    s = summ['all']
    w('| **All** | %d | %s | %d | %d | %d | %d |' % (s['techs'], s['per'], s['none'], s['one'], s['thin'], s['need']))
    w('')
    w('## By kind')
    w('')
    w('| Kind | Number |')
    w('|---|---:|')
    w('| Technologies that got items (plan rows met) | %d (%d of %d) |' % (len(techs), len(plan_need) - len(unmet), len(plan_need)))
    w('| Buildings, all | %d |' % len(its))
    w('| - World Wonders | %d |' % K['WW'])
    w('| - National Wonders | %d |' % K['NW'])
    w('| - ordinary buildings | %d |' % K['REG'])
    w('| - - with production (decision 4.5) | %d of %d = %.2f |' % (sum(1 for i in reg if i['prod']), len(reg),
                                                                   sum(1 for i in reg if i['prod']) / float(len(reg))))
    w('| - - that go obsolete (ObsoleteTech) | %d |' % sum(1 for i in reg if i['obsolete'] and i['obsolete'] != 'NONE'))
    w('| Wonders that go obsolete | %d |' % sum(1 for i in its if i['cls'] != 'REG' and i['obsolete'] and i['obsolete'] != 'NONE'))
    w('| Buildings with a resource gate | %d |' % sum(1 for i in its if i['gates']))
    w('| Buildings that need water (coast / river / fresh water) | %d |' % sum(1 for i in its if i['water']))
    w('| Buildings that need a terrain or feature | %d |' % sum(1 for i in its if i['terrain']))
    w('| Buildings that need power | %d |' % sum(1 for i in its if i['power']))
    w('| Space-only buildings (FS, no MAPCATEGORY_EARTH) | %d |' % sum(1 for i in its if 'MAPCATEGORY_EARTH' not in i['cats']))
    w('| Guide pages (FG, Pedia "Mosaic") / hints | 18 / 12 |')
    w('| Files of the unit (module XML + text) | %d (%d batch folders) |' % (len(files), len(set(b for b, f in files))))
    w('| Painted pictures | %d buttons, %d splashes (all World and National Wonders, decision 16) |' % (n_icons, n_spl))
    w('| Movie defines in the shared `Horizons_CIV4ArtDefines_Movie.xml` | %d |' % sum(1 for i in its if i['movie']))
    w('')
    if unmet or off_plan:
        w('**Plan problems:** unmet %s; off plan %s' % (' '.join(unmet) or '-', ' '.join(off_plan) or '-'))
        w('')
    w('Plan rows with one item more than `need` (decision 4.1, a true World Wonder): %d.' % len(over))
    w('')
    w('## By era')
    w('')
    w('| Era | Technologies | World Wonders | National Wonders | Buildings | all | cost (hammers, min-max) |')
    w('|---|---:|---:|---:|---:|---:|---|')
    for e in ERAS:
        x = [i for i in its if i['era'] == e]
        if not x:
            continue
        k = collections.Counter(i['cls'] for i in x)
        w('| %s | %d | %d | %d | %d | %d | %s-%s |' % (nm.get(e, e), len(set(i['tech'] for i in x)), k['WW'], k['NW'], k['REG'],
                                                    len(x), '{:,}'.format(min(i['cost'] for i in x)),
                                                    '{:,}'.format(max(i['cost'] for i in x))))
    w('| **All** | %d | %d | %d | %d | %d | |' % (len(techs), K['WW'], K['NW'], K['REG'], len(its)))
    w('')
    w('## By batch')
    w('')
    w('| Batch | Title | Columns | Technologies | Buildings | WW | NW | B | B with production | Buttons | Splashes |')
    w('|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|')
    reg_t = dict((r['code'], r) for r in read_tsv(os.path.join(R17, 'BATCHES_R17.tsv')))
    for b in CODES:
        x = [i for i in its if i['b'] == b]
        k = collections.Counter(i['cls'] for i in x)
        rb = [i for i in x if i['cls'] == 'REG']
        cols = [i['col'] for i in x]
        w('| %s | %s | %d-%d | %d | %d | %d | %d | %d | %d (%.2f) | %d | %d |' % (
            b, reg_t[b]['title'].replace('Mosaic - ', ''), min(cols), max(cols), len(set(i['tech'] for i in x)), len(x),
            k['WW'], k['NW'], k['REG'], sum(1 for i in rb if i['prod']), sum(1 for i in rb if i['prod']) / float(len(rb)),
            sum(1 for i in x if i['icon']), sum(1 for i in x if i['splash'])))
    w('| FG | guide pages and hints | - | 0 | 0 | 0 | 0 | 0 | - | 0 | 0 |')
    w('| **All** | | 1-184 | %d | %d | %d | %d | %d | %d (%.2f) | %d | %d |' % (
        len(techs), len(its), K['WW'], K['NW'], K['REG'], sum(1 for i in reg if i['prod']),
        sum(1 for i in reg if i['prod']) / float(len(reg)), n_icons, n_spl))
    w('')
    w('## Space (FS: Nanotech, Transhuman, Stellar)')
    w('')
    fs = [i for i in its if i['b'] == 'FS']
    cat = collections.Counter(c for i in fs for c in i['cats'])
    w('| Map category | Buildings that may stand there |')
    w('|---|---:|')
    for c, n in sorted(cat.items(), key=lambda kv: -kv[1]):
        w('| %s | %d |' % (c.replace('MAPCATEGORY_', '').replace('_', ' ').title(), n))
    w('')
    w('%d of the %d FS buildings may be built on Earth; %d only in space.' % (
        sum(1 for i in fs if 'MAPCATEGORY_EARTH' in i['cats']), len(fs), sum(1 for i in fs if 'MAPCATEGORY_EARTH' not in i['cats'])))
    w('')
    w('## Pictures')
    w('')
    w('Every building has its painted button (`Art/Interface/Buttons/Horizons/hz_<id>.dds`, master `HZ\\art\\prod\\icon\\hz_<id>.png`);')
    w('every World and National Wonder its splash (`Art/Movies/Horizons/hz_<id>.dds`, master `HZ\\art\\prod\\splash`).')
    w('Present: %d of %d buttons, %d of %d splashes. Missing: %s.' % (n_icons, len(its), n_spl, K['WW'] + K['NW'],
                                                                     ', '.join(miss) or 'none'))
    w('')
    open(OUT_MD, 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
    print('COUNTS: %d buildings (REG %d, NW %d, WW %d), %d techs, plan unmet %d, off plan %d, files %d, icons %d, splashes %d, missing %d'
          % (len(its), K['REG'], K['NW'], K['WW'], len(techs), len(unmet), len(off_plan), len(files), n_icons, n_spl, len(miss)))
    return 1 if (unmet or off_plan or miss) else 0


if __name__ == '__main__':
    sys.exit(main())
