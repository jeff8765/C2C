# -*- coding: utf-8 -*-
"""Writes bench/scenarios/r4_lists.tsv for the in-game test curiosities_check.py: every building, unit and event
trigger of the round-4 batches with its era (index into the era list of hz_refs.json) and the conditions the test
has to set up.  Run before a test run:   python bench/scenarios/make_r4_lists.py
Line format (tab separated):  kind  Type  era  key=value;key=value ...   (list values comma separated)"""
import io, json, os, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(HERE))
STAGING = os.path.join(HZ, 'staging')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
ERAS = R['eras']
BATCHES = ['QF', 'QC', 'QP', 'QA', 'QH', 'QZ']


def ln(el):
    return el.tag.rsplit('}', 1)[-1] if isinstance(el.tag, str) else None


def kid(el, name):
    for c in el:
        if ln(c) == name:
            return c
    return None


def txt(el, name, default=''):
    c = kid(el, name)
    return (c.text or '').strip() if c is not None and c.text else default


def values(el, name, prefix=''):
    """every text value starting with `prefix` anywhere inside the child block `name`"""
    c = kid(el, name)
    out = []
    if c is not None:
        for d in c.iter():
            if ln(d) is None:
                continue
            v = (d.text or '').strip()
            if v and v.startswith(prefix) and len(d) == 0:
                out.append(v)
    return out


def era_of(tech):
    t = R['techs'].get(tech)
    return ERAS.index(t['era']) if t else -1


def infos(suffix, node):
    out = []
    for b in BATCHES:
        d = os.path.join(STAGING, b, 'Modules', 'Horizons')
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            if f.endswith(suffix) and not f.lower().startswith('zdepend'):
                root = etree.parse(os.path.join(d, f), etree.XMLParser(remove_comments=True)).getroot()
                out += [(b, e) for e in root.iter() if ln(e) == node]
    return out


def fmt(d):
    return ';'.join('%s=%s' % (k, ','.join(v) if isinstance(v, list) else v) for k, v in d.items() if v not in ('', [], None))


lines = []
for b, e in infos('_CIV4BuildingInfos.xml', 'BuildingInfo'):
    T = txt(e, 'Type')
    techs = [txt(e, 'PrereqTech')] + values(e, 'TechTypes', 'TECH_')
    era = max([era_of(t) for t in techs if t] or [-1])
    cls = 'WW' if txt(e, 'iMaxGlobalInstances') == '1' else ('NW' if txt(e, 'iMaxPlayerInstances') == '1' else 'B')
    d = dict(batch=b, cls=cls, tech=txt(e, 'PrereqTech'), cats=values(e, 'MapCategoryTypes', 'MAPCATEGORY_'),
             incity=values(e, 'PrereqInCityBuildings', 'BUILDING_'), orb=values(e, 'PrereqOrBuildings', 'BUILDING_'),
             amount=values(e, 'PrereqAmountBuildings', 'BUILDING_'), bonus=([txt(e, 'Bonus')] if txt(e, 'Bonus') else []) + values(e, 'PrereqBonuses', 'BONUS_'),
             cost=txt(e, 'iCost'), nocost=('1' if txt(e, 'iCost') in ('', '-1') else ''))
    lines.append('B\t%s\t%d\t%s' % (T, era, fmt(d)))
for b, e in infos('_CIV4UnitInfos.xml', 'UnitInfo'):
    T = txt(e, 'Type')
    d = dict(batch=b, tech=txt(e, 'PrereqTech'), cats=values(e, 'MapCategoryTypes', 'MAPCATEGORY_'),
             bld=sorted(set(values(e, 'PrereqBuildings', 'BUILDING_') + values(e, 'PrereqAndBuildings', 'BUILDING_') +
                            values(e, 'PrereqOrBuildings', 'BUILDING_') + values(e, 'TrainCondition', 'BUILDING_'))),
             cost=txt(e, 'iCost'))
    lines.append('U\t%s\t%d\t%s' % (T, era_of(txt(e, 'PrereqTech')), fmt(d)))
for b, e in infos('_CIV4EventTriggerInfos.xml', 'EventTriggerInfo'):
    T = txt(e, 'Type')
    andt = values(e, 'AndPreReqs', 'TECH_')
    ort = values(e, 'OrPreReqs', 'TECH_')
    era = max([era_of(t) for t in andt] + ([min(era_of(t) for t in ort)] if ort else []) + [0])
    d = dict(batch=b, andt=andt, ort=ort, obs=values(e, 'ObsoleteTechs', 'TECH_'), events=values(e, 'Events', 'EVENT_'),
             bld=values(e, 'BuildingsRequired', 'BUILDING_'), nbld=txt(e, 'iNumBuildings'),
             minpop=txt(e, 'iMinPopulation'), maxpop=txt(e, 'iMaxPopulation'), treasury=txt(e, 'iMinTreasury'),
             plots=txt(e, 'iNumPlotsRequired'), plottype=txt(e, 'iPlotType'), ownplot=txt(e, 'bOwnPlot'),
             terr=values(e, 'TerrainsRequired', 'TERRAIN_'), feat=values(e, 'FeaturesRequired', 'FEATURE_'),
             imp=values(e, 'ImprovementsRequired', 'IMPROVEMENT_'), bon=values(e, 'BonusesRequired', 'BONUS_'),
             route=values(e, 'RoutesRequired', 'ROUTE_'), units=values(e, 'UnitsRequired', 'UNIT'),
             nunits=txt(e, 'iNumUnits'), city=txt(e, 'bPickCity'), other=txt(e, 'bPickOtherPlayerCity'),
             otherwar=txt(e, 'bOtherPlayerWar'), recurring=txt(e, 'bRecurring'), weight=txt(e, 'iWeight'),
             percent=txt(e, 'iPercentGamesActive'), angry=txt(e, 'iAngry'), unhealthy=txt(e, 'iUnhealthy'),
             minprop=values(e, 'PrereqMinProperties', 'PROPERTY_'), civic=txt(e, 'Civic'))
    lines.append('T\t%s\t%d\t%s' % (T, era, fmt(d)))
out = os.path.join(HERE, 'r4_lists.tsv')
io.open(out, 'w', encoding='ascii', newline='\n').write('\n'.join(lines) + '\n')
kinds = {}
for l in lines:
    kinds[l[0]] = kinds.get(l[0], 0) + 1
print('wrote %s: %s' % (out, ', '.join('%s %d' % (k, n) for k, n in sorted(kinds.items()))))
