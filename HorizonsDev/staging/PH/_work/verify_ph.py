# -*- coding: ascii -*-
"""Batch PH's own rules (read-only). Reads the GENERATED XML (not the generator) and checks:
quotas (20 WW + 4 NW, 6-8 per era, >= 3 named-world wonders), one wonder per technology, live late technology,
prices = house rule at cost_col (independent read of cost_levels_r8 + TECH_DEPTH_R9), the round-9 space caps
(ROUND9_GUIDE 5: flat commerce / production / happiness+health / specialists x4 for WW, x2 for NW; percent caps;
maintenance; no food; per-citizen commerce on at most 2 WW and at most 50; trade routes at most +1; no forbidden
tags), shape tags, the era-median value per 1,000 hammers (tools/wonder_rebalance.py value()), every text key, an
icon and a splash per building, a source line per building in notes_PH.md.

    python verify_ph.py        last line: VERIFY PH: errors N, warnings M
"""
import csv, io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
PH = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(PH))
sys.path.insert(0, os.path.join(HZ, 'tools'))
import wonder_rebalance as WR          # read-only use of value()

ERR, WARN = [], []


def rd(p):
    with io.open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


DEPTH = dict((r['type'], r) for r in rd(os.path.join(HZ, 'content', 'r9', 'TECH_DEPTH_R9.tsv')))
RULE = {}
for r in rd(os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')):
    if r.get('cost_col') and r.get('rule_WW'):
        RULE.setdefault(int(r['cost_col']), (int(r['rule_NW']), int(r['rule_WW'])))
MEDIAN = {'Nanotech': 1.64, 'Transhuman': 5.50, 'Stellar': 6.15}
ERA_IX = {'Nanotech': 8, 'Transhuman': 9, 'Stellar': 10}
CAP_C = {'Nanotech': 40, 'Transhuman': 60, 'Stellar': 90}
CAP_P = {'Nanotech': 10, 'Transhuman': 15, 'Stellar': 25}
CAP_HH = {'Nanotech': 4, 'Transhuman': 5, 'Stellar': 5}
NAMED = {'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_TITANIC'}
FORBIDDEN = ('iFreeTechs', 'iGlobalPopulationChange', 'iPopulationChange', 'bGoldenAge', 'PropertySpawnUnit',
             'VictoryThresholds', 'VictoryPrereq', 'iFoodKept', 'YieldPerPopChanges', 'iPrereqPopulation',
             'iCoastalTradeRoutes', 'iGlobalTradeRoutes', 'ReligionType', 'PrereqReligion')


def local(t):
    return t.split('}')[-1]


def ints(el):
    return [int(x.text) for x in el] if el is not None else []


bx = ET.parse(os.path.join(PH, 'Modules', 'Horizons', 'Horizons_PH_CIV4BuildingInfos.xml')).getroot()
tx = ET.parse(os.path.join(PH, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_PH_CIV4GameText.xml')).getroot()
texts = {}
for t in tx.iter():
    if local(t.tag) == 'TEXT':
        k = dict((local(c.tag), (c.text or '')) for c in t)
        texts[k.get('Tag')] = k.get('English', '')
art = rd(os.path.join(PH, 'art_PH.tsv'))
notes = io.open(os.path.join(PH, 'notes_PH.md'), encoding='utf-8').read()
src_part = notes.split('## 4. Sources', 1)[1] if '## 4. Sources' in notes else ''

per_era = {}
techs = {}
named = 0
percap = 0
n = {'WW': 0, 'NW': 0}
for b in bx.iter():
    if local(b.tag) != 'BuildingInfo':
        continue
    k = WR.kids(b)
    T = WR.text(k.get('Type'))
    cls = 'WW' if k.get('iMaxGlobalInstances') is not None else ('NW' if k.get('iMaxPlayerInstances') is not None
                                                                    else '?')
    if cls == '?':
        ERR.append('%s: neither World nor National Wonder' % T)
        continue
    n[cls] += 1
    tech = WR.text(k.get('PrereqTech'))
    if tech not in DEPTH:
        ERR.append('%s: %s is not a live late technology (TECH_DEPTH_R9)' % (T, tech))
        continue
    era = DEPTH[tech]['era']
    per_era.setdefault(era, []).append(T)
    if tech in techs:
        ERR.append('%s: second wonder on %s (also %s)' % (T, tech, techs[tech]))
    techs[tech] = T
    cats = [WR.text(x) for x in k.get('MapCategoryTypes')]
    if 'MAPCATEGORY_EARTH' in cats or not cats:
        ERR.append('%s: Earth or no map category' % T)
    if set(cats) & NAMED:
        named += 1
        if len(cats) != 1:
            ERR.append('%s: a named-world wonder lists exactly one category' % T)
    elif cats not in (['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM'], ['MAPCATEGORY_CISLUNAR']):
        ERR.append('%s: categories %s' % (T, cats))
    # price
    nw, ww = RULE[int(DEPTH[tech]['cost_col'])]
    cost = WR.num(k, 'iCost')
    if cls == 'NW' and cost != nw:
        ERR.append('%s: iCost %d != rule_NW %d' % (T, cost, nw))
    if cls == 'WW' and cost != ww:
        if cost > ww * 1.5 or cost % 100 != 55:
            ERR.append('%s: iCost %d != rule_WW %d and not a megastructure price' % (T, cost, ww))
        else:
            WARN.append('%s: megastructure price %d = %.2f x rule_WW' % (T, cost, cost / float(ww)))
    # shape
    if WR.num(k, 'iHurryCostModifier') != 10000:
        ERR.append('%s: iHurryCostModifier' % T)
    for tag in ('Strategy', 'Flavors', 'Advisor', 'MovieDefineTag', 'ArtDefineTag', 'Civilopedia', 'Description'):
        if k.get(tag) is None:
            ERR.append('%s: no %s' % (T, tag))
    if cls == 'WW':
        if WR.num(k, 'iConquestProb') != 100 or WR.num(k, 'iAsset') != 20:
            ERR.append('%s: WW shape (iConquestProb 100, iAsset 20)' % T)
    else:
        if WR.text(k.get('bNeverCapture')) != '1' or WR.num(k, 'iCostCountModifier') != 0 or \
                WR.num(k, 'iCostMaterialsModifier') != 0:
            ERR.append('%s: NW shape (bNeverCapture 1, count / materials ratings 0)' % T)
    for tag in FORBIDDEN:
        if k.get(tag) is not None:
            ERR.append('%s: forbidden tag %s' % (T, tag))
    # caps (x4 WW, x2 NW)
    m = 4 if cls == 'WW' else 2
    com = sum(x for x in ints(k.get('CommerceChanges')) if x > 0)
    yl = ints(k.get('YieldChanges')) + [0, 0, 0]
    if yl[0] > 0:
        ERR.append('%s: food' % T)
    com += max(yl[2], 0)
    if com > CAP_C[era] * m:
        ERR.append('%s: flat commerce %d > %d' % (T, com, CAP_C[era] * m))
    if yl[1] > CAP_P[era] * m:
        ERR.append('%s: flat production %d > %d' % (T, yl[1], CAP_P[era] * m))
    hh = sum(max(WR.num(k, t), 0) for t in ('iHappiness', 'iHealth', 'iGlobalHappiness', 'iGlobalHealth',
                                            'iAreaHappiness', 'iAreaHealth'))
    if hh > CAP_HH[era] * m:
        ERR.append('%s: happiness + health %d > %d' % (T, hh, CAP_HH[era] * m))
    spc = k.get('SpecialistCounts')
    sc = sum(int(x.text) for x in spc.iter() if local(x.tag) == 'iSpecialistCount') if spc is not None else 0
    if sc > 2 * m:
        ERR.append('%s: %d specialist slots' % (T, sc))
    pct = [x for tag in ('CommerceModifiers', 'YieldModifiers') for x in ints(k.get(tag)) if x]
    pcap = 15 if cls == 'WW' else 8
    if any(x > pcap for x in pct):
        ERR.append('%s: percent modifier above %d' % (T, pcap))
    for tag in ('GlobalCommerceModifiers', 'GlobalYieldModifiers'):
        if any(x > 3 for x in ints(k.get(tag))):
            ERR.append('%s: empire-wide percent above 3' % T)
    if WR.num(k, 'iMaintenanceModifier') < (-15 if cls == 'WW' else -10):
        ERR.append('%s: maintenance modifier' % T)
    if WR.num(k, 'iTradeRoutes') > 1 or (cls == 'NW' and WR.num(k, 'iTradeRoutes') > 0):
        ERR.append('%s: trade routes' % T)
    pp = ints(k.get('CommercePerPopChanges'))
    if pp:
        percap += 1
        if cls != 'WW' or max(pp) > 50 or sum(1 for x in pp if x) > 1:
            ERR.append('%s: per-citizen commerce must be one of at most 50 on a World Wonder' % T)
    for src in (k.get('PropertyManipulators') or []):
        for a in src.iter():
            if local(a.tag) == 'iAmountPerTurn' and abs(int(a.text)) > 35 * m:
                WARN.append('%s: property source %s' % (T, a.text))
    # value per 1,000 hammers
    v, parts = WR.value(k, ERA_IX[era])
    per_k = v / cost * 1000.0
    if cls == 'WW' and per_k < MEDIAN[era]:
        ERR.append('%s: value %.2f per 1,000 hammers below the %s median %.2f' % (T, per_k, era, MEDIAN[era]))
    print('  %-2s %-10s %-40s cost %6d value %6.1f = %5.2f / 1000 (median %.2f)' % (cls, era, T, cost, v, per_k,
                                                                                    MEDIAN[era]))
    # texts, art, sources
    key = 'TXT_KEY_' + T
    for kk in (key, key + '_PEDIA', key + '_STRATEGY'):
        if not texts.get(kk):
            ERR.append('%s: text %s missing' % (T, kk))
    words = len(texts.get(key + '_PEDIA', '').split())
    if not 90 <= words <= 160:
        WARN.append('%s: pedia %d words' % (T, words))
    if re.search(r'\d', texts.get(key + '_STRATEGY', '')):
        ERR.append('%s: digits in Strategy' % T)
    aid = 'hz_' + T[len('BUILDING_HZ_'):].lower()
    kinds = set(r['kind'] for r in art if r['id'] == aid)
    if kinds != {'icon', 'splash'}:
        ERR.append('%s: art rows %s' % (T, sorted(kinds)))
    if T not in src_part:
        ERR.append('%s: no source line in notes_PH.md section 4' % T)

if (n['WW'], n['NW']) != (20, 4):
    ERR.append('counts WW %d NW %d (want 20 + 4)' % (n['WW'], n['NW']))
for era in ('Nanotech', 'Transhuman', 'Stellar'):
    c = len(per_era.get(era, []))
    if not 6 <= c <= 8:
        ERR.append('%s: %d wonders (want 6-8)' % (era, c))
if named < 3:
    ERR.append('only %d named-world wonders' % named)
if percap > 2:
    ERR.append('%d wonders with per-citizen commerce (at most 2)' % percap)
print('eras: %s; named-world wonders %d; per-citizen commerce %d' % (
    ', '.join('%s %d' % (e, len(v)) for e, v in sorted(per_era.items())), named, percap))
for w in WARN:
    print('WARN ' + w)
for e in ERR:
    print('ERROR ' + e)
print('VERIFY PH: errors %d, warnings %d' % (len(ERR), len(WARN)))
sys.exit(1 if ERR else 0)
