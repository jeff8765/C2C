"""Round 14 census: live game (core XML + loaded modules) + round 13's staged batches.  Read only.

    python -I census_r14.py <out dir>

Loader = survey/c2c_model.py (lxml, comments dropped, MLF order, sparse merge) as round 13.
"""
import csv
import os
import re
import sys
from collections import Counter, defaultdict, OrderedDict

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as cm  # noqa: E402

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
leaves, _ = cm.module_leaf_dirs('listed')
TEXT, TSRC = cm.load_gametext()[:2]

STAGED = ['DT', 'DM', 'FD', 'YA', 'DX']
STEXT = {}
for b in STAGED:
    for base, dirs, files in os.walk(os.path.join(HZ, 'staging', b)):
        if '_work' in base:
            continue
        for f in files:
            if f.endswith('GameText.xml'):
                root = cm.parse_xml(os.path.join(base, f))
                for t in cm.descend(root, 'TEXT'):
                    tag = cm.kidtxt(t, 'Tag')
                    en = cm.kid(t, 'English')
                    if tag and en is not None:
                        inner = cm.kid(en, 'Text')
                        STEXT[tag] = cm.txt(inner) if inner is not None else cm.txt(en)


def eng(key):
    v = TEXT.get(key) if key else None
    if v is None and key:
        v = STEXT.get(key)
    return cm.clean_name(v) if v else ''


def files_for(suffix):
    suf = suffix.lower()
    core = []
    for base, dirs, files in os.walk(cm.XML):
        if 'Schema' in base or 'GameText' in base:
            continue
        for f in files:
            if f.lower().endswith(suf):
                core.append(os.path.join(base, f))
    core.sort(key=lambda p: (0 if os.path.basename(p).lower() == suf else 1, p.upper()))
    mods = []
    for d in leaves:
        mods += [p for p in cm.files_matching(d, suffix) if p.lower().endswith(suf)]
    return core + mods


CLASSES = OrderedDict([
    ('tech', ('CIV4TechInfos.xml', 'TechInfo')),
    ('building', ('CIV4BuildingInfos.xml', 'BuildingInfo')),
    ('unit', ('CIV4UnitInfos.xml', 'UnitInfo')),
    ('project', ('CIV4ProjectInfo.xml', 'ProjectInfo')),
    ('civic', ('CIV4CivicInfos.xml', 'CivicInfo')),
    ('civicoption', ('CIV4CivicOptionInfos.xml', 'CivicOptionInfo')),
    ('religion', ('CIV4ReligionInfo.xml', 'ReligionInfo')),
    ('corporation', ('CIV4CorporationInfo.xml', 'CorporationInfo')),
    ('improvement', ('CIV4ImprovementInfos.xml', 'ImprovementInfo')),
    ('bonus', ('CIV4BonusInfos.xml', 'BonusInfo')),
    ('specialist', ('CIV4SpecialistInfos.xml', 'SpecialistInfo')),
    ('promotion', ('CIV4PromotionInfos.xml', 'PromotionInfo')),
    ('feature', ('CIV4FeatureInfos.xml', 'FeatureInfo')),
    ('event', ('CIV4EventInfos.xml', 'EventInfo')),
])
D = {}
for k, (suf, tag) in CLASSES.items():
    D[k], _ = cm.load_infos(files_for(suf), tag)

# round 13 staged buildings / events (new Types only count)
sb_files = []
for b in STAGED:
    for base, dirs, files in os.walk(os.path.join(HZ, 'staging', b)):
        if '_work' in base:
            continue
        for f in files:
            if f.endswith('CIV4BuildingInfos.xml'):
                sb_files.append(os.path.join(base, f))
SB, _ = cm.load_infos(sb_files, 'BuildingInfo')
sev_files = [os.path.join(base, f) for b in STAGED for base, dirs, files in os.walk(os.path.join(HZ, 'staging', b))
             if '_work' not in base for f in files if f.endswith('CIV4EventInfos.xml')]
SE, _ = cm.load_infos(sev_files, 'EventInfo')


def src(e):
    p = (e.defined_in or '').lower()
    if '\\staging\\' in p:
        return 'r13'
    if '\\modules\\horizons\\' in p:
        return 'pack'
    if '\\modules\\' in p:
        return 'mod:' + os.path.relpath(e.defined_in, cm.MODULES).split(os.sep)[0]
    return 'core'


def s3(e):
    s = src(e)
    return s if s in ('pack', 'r13') else 'core'


def batch(e):
    m = re.search(r'Horizons_([A-Z]{2})_', os.path.basename(e.defined_in or ''))
    return m.group(1) if m else ''


def g(e, tag, d=''):
    v = e.get(tag)
    return d if v is None else v


def gi(e, tag, d=0):
    try:
        return int(e.get(tag))
    except (TypeError, ValueError):
        return d


def lst(e, tag):
    el = e.el(tag)
    return [] if el is None else [cm.txt(c) for c in cm.kids(el)]


def write(name, rows):
    if not rows:
        return
    with open(os.path.join(OUT, name), 'w', encoding='utf-8', errors='replace', newline='\n') as f:
        f.write('\t'.join(rows[0].keys()) + '\n')
        for r in rows:
            f.write('\t'.join(str(v).replace('\t', ' ').replace('\n', ' ') for v in r.values()) + '\n')


# ---------------- techs
T = {}
for t, e in D['tech'].items():
    T[t] = dict(col=gi(e, 'iGridX'), row=gi(e, 'iGridY'), era=g(e, 'Era').replace('C2C_ERA_', ''),
                dis=g(e, 'bDisable') == '1' or t == 'TECH_DUMMY', src=s3(e), name=eng(g(e, 'Description')), cost=gi(e, 'iCost'))
DIS = set(t for t, v in T.items() if v['dis'])
LIVE = {t: v for t, v in T.items() if not v['dis']}
MAXCOL = max(v['col'] for v in LIVE.values())
COLERA = {}
for c in range(1, MAXCOL + 1):
    eras = Counter(v['era'] for v in LIVE.values() if v['col'] == c)
    COLERA[c] = eras.most_common(1)[0][0] if eras else ''


def techcol(ts):
    ts = [x for x in ts if x and x != 'NONE']
    if not ts:
        return '', ''
    t = max(ts, key=lambda x: T.get(x, {'col': -1})['col'])
    return t, T[t]['col'] if t in T else ''


def dead(ts):
    return any(x in DIS or (x and x != 'NONE' and x not in T) for x in ts)


def bkind(e):
    gl, pl, tm = gi(e, 'iMaxGlobalInstances', -1), gi(e, 'iMaxPlayerInstances', -1), gi(e, 'iMaxTeamInstances', -1)
    kind = 'ww' if gl != -1 else ('nw' if pl != -1 or tm != -1 else 'bld')
    if g(e, 'SpecialBuildingType') == 'SPECIALBUILDING_C2C_CULTURE':
        kind = 'cult'
    if g(e, 'bAutoBuild') == '1' or gi(e, 'iCost', 0) <= 0:
        kind = 'auto'
    return kind


# ---------------- all live items with column
ITEMS = []   # (cls, kind, type, name, src, batch, tech, col, era)
for t, e in D['building'].items():
    techs = [g(e, 'PrereqTech')] + lst(e, 'TechTypes')
    tt, col = techcol(techs)
    ITEMS.append(dict(cls='building', kind=bkind(e), type=t, name=eng(g(e, 'Description')), src=s3(e), batch=batch(e), tech=tt, col=col,
                      dead=int(dead(techs)), cost=gi(e, 'iCost')))
for t, e in SB.items():
    if t in D['building']:
        continue
    techs = [g(e, 'PrereqTech')] + lst(e, 'TechTypes')
    tt, col = techcol(techs)
    ITEMS.append(dict(cls='building', kind=bkind(e), type=t, name=eng(g(e, 'Description')), src='r13', batch=batch(e), tech=tt, col=col,
                      dead=int(dead(techs)), cost=gi(e, 'iCost')))
for t, e in D['unit'].items():
    techs = [g(e, 'PrereqTech')] + lst(e, 'TechTypes')
    tt, col = techcol(techs)
    ITEMS.append(dict(cls='unit', kind='unit' if gi(e, 'iCost', -1) > 0 else 'unit_free', type=t, name=eng(g(e, 'Description')), src=s3(e),
                      batch=batch(e), tech=tt, col=col, dead=int(dead(techs)), cost=gi(e, 'iCost')))
for t, e in D['project'].items():
    techs = [g(e, 'TechPrereq')]
    tt, col = techcol(techs)
    ITEMS.append(dict(cls='project', kind='project', type=t, name=eng(g(e, 'Description')), src=s3(e), batch=batch(e), tech=tt, col=col,
                      dead=int(dead(techs)), cost=gi(e, 'iCost')))
for t, e in D['civic'].items():
    techs = [g(e, 'TechPrereq')]
    tt, col = techcol(techs)
    ITEMS.append(dict(cls='civic', kind='civic', type=t, name=eng(g(e, 'Description')), src=s3(e), batch=batch(e), tech=tt, col=col,
                      dead=int(dead(techs)), cost=0, option=g(e, 'CivicOptionType')))

# ---------------- A. density by column
dens = defaultdict(Counter)
for t, v in LIVE.items():
    dens[v['col']]['tech_' + v['src']] += 1
for it in ITEMS:
    if it['dead'] or it['col'] == '' or it['kind'] in ('unit_free',):
        continue
    dens[it['col']]['%s_%s' % (it['kind'], it['src'])] += 1
KEYS = []
for k in ('tech', 'bld', 'nw', 'ww', 'cult', 'auto', 'unit', 'civic', 'project'):
    for s in ('core', 'pack', 'r13'):
        if any(dens[c]['%s_%s' % (k, s)] for c in dens):
            KEYS.append('%s_%s' % (k, s))
drows = []
for c in range(35, MAXCOL + 1):
    r = OrderedDict(col=c, era=COLERA[c])
    for k in KEYS:
        r[k] = dens[c][k]
    nt = r.get('tech_core', 0) + r.get('tech_pack', 0)
    nb = sum(r.get(k, 0) for k in KEYS if k.startswith(('bld_', 'nw_', 'ww_', 'cult_')))
    r['techs'] = nt
    r['all_buildings'] = nb
    r['ww_all'] = sum(r.get(k, 0) for k in KEYS if k.startswith('ww_'))
    r['bld_per_tech'] = round(nb / nt, 1) if nt else ''
    drows.append(r)
write('density_r14.tsv', drows)
# era sums (35+), plus whole-tree era sums for context
erows = []
for era in sorted(set(COLERA[c] for c in range(1, MAXCOL + 1) if COLERA[c]), key=lambda x: min(c for c in COLERA if COLERA[c] == x)):
    cols = [c for c in range(1, MAXCOL + 1) if COLERA[c] == era]
    r = OrderedDict(era=era, first=min(cols), last=max(cols), ncols=len(cols))
    for k in KEYS:
        r[k] = sum(dens[c][k] for c in cols)
    nt = r.get('tech_core', 0) + r.get('tech_pack', 0)
    nb = sum(r.get(k, 0) for k in KEYS if k.startswith(('bld_', 'nw_', 'ww_', 'cult_')))
    r['techs'] = nt
    r['techs_per_col'] = round(nt / len(cols), 1)
    r['all_buildings'] = nb
    r['bld_per_tech'] = round(nb / nt, 1) if nt else ''
    r['ww_all'] = sum(r.get(k, 0) for k in KEYS if k.startswith('ww_'))
    r['ww_per_col'] = round(r['ww_all'] / len(cols), 1)
    r['civics_all'] = sum(r.get(k, 0) for k in KEYS if k.startswith('civic_'))
    erows.append(r)
write('density_era_r14.tsv', erows)

# wonders 35+
wrows = []
for it in sorted(ITEMS, key=lambda x: (x['col'] if x['col'] != '' else 999, x['kind'], x['type'])):
    if it['dead'] or it['col'] == '' or it['col'] < 35 or it['kind'] not in ('ww', 'nw', 'cult', 'project'):
        continue
    wrows.append(OrderedDict(col=it['col'], era=COLERA[it['col']], kind=it['kind'], type=it['type'], name=it['name'], src=it['src'], batch=it['batch'],
                             tech=it['tech'], cost=it['cost']))
write('wonders_col35_r14.tsv', wrows)

# techs 35+ (names) and last column
trows = []
for t, v in sorted(LIVE.items(), key=lambda x: (x[1]['col'], x[1]['row'])):
    trows.append(OrderedDict(col=v['col'], row=v['row'], era=v['era'], type=t, name=v['name'], src=v['src'], cost=v['cost']))
write('techs_live_r14.tsv', trows)

# ---------------- B. civics
OPT = {}
for t, e in D['civicoption'].items():
    OPT[t] = dict(name=eng(g(e, 'Description')), src=s3(e), batch=batch(e))
crows = []
for it in ITEMS:
    if it['cls'] != 'civic':
        continue
    e = D['civic'][it['type']]
    crows.append(OrderedDict(option=it['option'], option_name=OPT.get(it['option'], {}).get('name', ''), option_src=OPT.get(it['option'], {}).get('src', ''),
                             type=it['type'], name=it['name'], src=it['src'], batch=it['batch'], tech=it['tech'] or 'NONE',
                             col=it['col'] if it['col'] != '' else 0, era=COLERA.get(it['col'], '') if it['col'] != '' else '-',
                             dead=it['dead'], anarchy=g(e, 'iAnarchyLength'), upkeep=g(e, 'Upkeep'), ai_weight=g(e, 'iAIWeight'),
                             file=os.path.basename(e.defined_in or '')))
optorder = list(D['civicoption'].keys())
crows.sort(key=lambda r: (optorder.index(r['option']) if r['option'] in optorder else 99, r['col'], r['type']))
write('civics_r14.tsv', crows)
orows = []
for i, (t, v) in enumerate(OPT.items()):
    cs = [r for r in crows if r['option'] == t and not r['dead']]
    cols = sorted(set(r['col'] for r in cs))
    gaps = []
    prev = None
    for c in cols:
        if prev is not None:
            gaps.append((c - prev, prev, c))
        prev = c
    gaps.sort(reverse=True)
    last = max(cols) if cols else 0
    orows.append(OrderedDict(index=i, option=t, name=v['name'], src=v['src'], batch=v['batch'], civics=len(cs), dead=len([r for r in crows if r['option'] == t and r['dead']]),
                             pack_civics=len([r for r in cs if r['src'] == 'pack']), first_col=min(cols) if cols else '', last_col=last,
                             tail_gap=MAXCOL - last, longest_gaps=' '.join('%d(%d-%d)' % x for x in gaps[:3])))
write('civic_options_r14.tsv', orows)

# ---------------- C. pack batches: buildings per batch, column span, capstones
WONDER = set(it['type'] for it in ITEMS if it['cls'] == 'building' and it['kind'] in ('ww', 'nw'))
BUILD = {}
for t, e in list(D['building'].items()) + [(t, e) for t, e in SB.items() if t not in D['building']]:
    BUILD[t] = e
brow = []
bybatch = defaultdict(list)
for it in ITEMS:
    if it['src'] in ('pack', 'r13') and it['cls'] in ('building', 'unit', 'project', 'civic'):
        bybatch[it['batch']].append(it)
for b, its in sorted(bybatch.items()):
    live = [i for i in its if not i['dead'] and i['col'] != '']
    cols = [i['col'] for i in live]
    caps = ['%s "%s" c%s' % (i['type'], i['name'], i['col']) for i in live if i['kind'] == 'nw']
    for i in []:
        e = BUILD[i['type']]
        pre = []
        for tag in ('PrereqAmountBuildings', 'PrereqInCityBuildings', 'PrereqOrBuildings'):
            el = e.el(tag)
            if el is not None:
                for c in cm.kids(el):
                    bt = cm.kidtxt(c, 'BuildingType') or cm.txt(c)
                    if bt:
                        pre.append(bt.strip())
        if len([p for p in pre if p in WONDER]) >= 2:
            caps.append('%s "%s" c%s' % (i['type'], i['name'], i['col']))
    brow.append(OrderedDict(batch=b, src=its[0]['src'], bld=sum(1 for i in live if i['kind'] == 'bld'), nw=sum(1 for i in live if i['kind'] == 'nw'),
                            ww=sum(1 for i in live if i['kind'] == 'ww'), units=sum(1 for i in live if i['cls'] == 'unit'),
                            projects=sum(1 for i in live if i['cls'] == 'project'), civics=sum(1 for i in live if i['cls'] == 'civic'),
                            other=sum(1 for i in live if i['kind'] in ('auto', 'cult', 'unit_free')), dead=sum(1 for i in its if i['dead']),
                            col_min=min(cols) if cols else '', col_max=max(cols) if cols else '',
                            capstones=' | '.join(caps)[:400],
                            ww_names='; '.join(i['name'] for i in live if i['kind'] == 'ww')[:900]))
write('pack_batches_r14.tsv', brow)

# ---------------- names dump (for candidate checks)
nrows = []
for k in ('tech', 'building', 'unit', 'project', 'civic', 'civicoption', 'religion', 'corporation', 'improvement', 'bonus', 'specialist',
          'promotion', 'feature'):
    for t, e in D[k].items():
        nrows.append(OrderedDict(cls=k, type=t, name=eng(g(e, 'Description')), src=s3(e)))
for t, e in SB.items():
    if t not in D['building']:
        nrows.append(OrderedDict(cls='building', type=t, name=eng(g(e, 'Description')), src='r13'))
write('names_live_r14.tsv', nrows)

# all game text (live + staged) for the grep checks: key \t english (one line)
with open(os.path.join(OUT, 'gametext_live_r14.tsv'), 'w', encoding='utf-8', newline='\n') as f:
    for kk, v in list(TEXT.items()) + list(STEXT.items()):
        if v:
            f.write('%s\t%s\n' % (kk, re.sub(r'\s+', ' ', v)))

# headline numbers
tot = Counter()
for it in ITEMS:
    if not it['dead'] and it['kind'] != 'unit_free':
        tot['%s_%s' % (it['kind'], it['src'])] += 1
print('maxcol', MAXCOL, 'live techs', len(LIVE), 'disabled', len(DIS), 'by src', Counter(v['src'] for v in LIVE.values()))
print('last col techs', [(t, v['name']) for t, v in LIVE.items() if v['col'] == MAXCOL])
print('totals', sorted(tot.items()))
print('civic options', len(OPT), 'civics', len(crows), 'live', len([r for r in crows if not r['dead']]))
print('staged r13 new buildings', len([t for t in SB if t not in D['building']]), 'staged events', len(SE))
print('text keys live', len(TEXT), 'staged', len(STEXT))
