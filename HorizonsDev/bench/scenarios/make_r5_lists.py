# -*- coding: utf-8 -*-
"""Writes bench/scenarios/r5_lists.tsv for the in-game test epics_check.py: every event trigger, event and building of
the round-5 batches (world races, sagas) with the conditions the test has to set up and the effects it has to see.
Run before a test run:   python bench/scenarios/make_r5_lists.py [batch ...]
Line format (tab separated):  kind  Type  era  key=value;key=value ...   (list values comma separated)
  kind T = trigger, E = event, B = building"""
import io, json, os, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(HERE))
STAGING = os.path.join(HZ, 'staging')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
ERAS = R['eras']
BATCHES = [a.upper() for a in sys.argv[1:]] or ['SR', 'SA', 'SB']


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
    """every leaf text value starting with `prefix` anywhere inside the child block `name`"""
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


def props(el, name):
    """PROPERTY_X:value pairs of a property block (any nesting: the property type and the next integer value)"""
    c = kid(el, name)
    out = []
    if c is None:
        return out
    cur = None
    for d in c.iter():
        if ln(d) is None or len(d):
            continue
        v = (d.text or '').strip()
        if v.startswith('PROPERTY_'):
            cur = v
        elif cur and v.lstrip('-').isdigit():
            out.append('%s:%s' % (cur, v))
            cur = None
    return out


def chances(el, name):
    """EVENT_X:chance pairs of an EventChance list (ClearEvents, AdditionalEvents)"""
    c = kid(el, name)
    out = []
    if c is None:
        return out
    for ec in c:
        if ln(ec) is None:
            continue
        ev, ch = '', ''
        for d in ec.iter():
            if ln(d) == 'Event':
                ev = (d.text or '').strip()
            elif ln(d) in ('iEventChance', 'iChance'):
                ch = (d.text or '').strip()
        if ev:
            out.append('%s:%s' % (ev, ch or '?'))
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
    d = dict(batch=b, cats=values(e, 'MapCategoryTypes', 'MAPCATEGORY_'), cost=txt(e, 'iCost'),
             tech=txt(e, 'PrereqTech'))
    lines.append('B\t%s\t%d\t%s' % (T, era_of(txt(e, 'PrereqTech')), fmt(d)))
for b, e in infos('_CIV4UnitInfos.xml', 'UnitInfo'):
    T = txt(e, 'Type')
    d = dict(batch=b, tech=txt(e, 'PrereqTech'), cats=values(e, 'MapCategoryTypes', 'MAPCATEGORY_'),
             domain=txt(e, 'Domain'))
    lines.append('U\t%s\t%d\t%s' % (T, era_of(txt(e, 'PrereqTech')), fmt(d)))
for b, e in infos('_CIV4EventInfos.xml', 'EventInfo'):
    T = txt(e, 'Type')
    d = dict(batch=b, quest=txt(e, 'bQuest'), glob=txt(e, 'bGlobal'), city=txt(e, 'bPickCity'),
             clears=chances(e, 'ClearEvents'), adds=chances(e, 'AdditionalEvents'),
             bld=txt(e, 'Building'), bldch=txt(e, 'iBuildingChange'), gold=txt(e, 'iGold'),
             golden=txt(e, 'bGoldenAge'), unit=txt(e, 'FreeUnit'), nunit=txt(e, 'iNumFreeUnits'),
             techpct=txt(e, 'iTechPercent'), happyturns=txt(e, 'iHappyTurns'), culture=txt(e, 'iCulture'))
    lines.append('E\t%s\t-1\t%s' % (T, fmt(d)))
for b, e in infos('_CIV4EventTriggerInfos.xml', 'EventTriggerInfo'):
    T = txt(e, 'Type')
    andt = values(e, 'AndPreReqs', 'TECH_')
    ort = values(e, 'OrPreReqs', 'TECH_')
    era = max([era_of(t) for t in andt] + ([min(era_of(t) for t in ort)] if ort else []) + [0])
    d = dict(batch=b, andt=andt, ort=ort, obs=values(e, 'ObsoleteTechs', 'TECH_'), events=values(e, 'Events', 'EVENT_'),
             prereq=values(e, 'PrereqEvents', 'EVENT_'), glob=txt(e, 'bGlobal'),
             bld=values(e, 'BuildingsRequired', 'BUILDING_'), nbld=txt(e, 'iNumBuildings'),
             minpop=txt(e, 'iMinPopulation'), maxpop=txt(e, 'iMaxPopulation'), treasury=txt(e, 'iMinTreasury'),
             plots=txt(e, 'iNumPlotsRequired'), plottype=txt(e, 'iPlotType'), ownplot=txt(e, 'bOwnPlot'),
             terr=values(e, 'TerrainsRequired', 'TERRAIN_'), feat=values(e, 'FeaturesRequired', 'FEATURE_'),
             imp=values(e, 'ImprovementsRequired', 'IMPROVEMENT_'), bon=values(e, 'BonusesRequired', 'BONUS_'),
             route=values(e, 'RoutesRequired', 'ROUTE_'), units=values(e, 'UnitsRequired', 'UNIT'),
             nunits=txt(e, 'iNumUnits'), onplot=txt(e, 'bUnitsOnPlot'), city=txt(e, 'bPickCity'),
             nrel=txt(e, 'iNumReligions'), rels=values(e, 'ReligionsRequired', 'RELIGION_'),
             ncorp=txt(e, 'iNumCorporations'), corps=values(e, 'CorporationsRequired', 'CORPORATION_'),
             holy=txt(e, 'bHolyCity'), hq=txt(e, 'bHeadquarters'),
             recurring=txt(e, 'bRecurring'), weight=txt(e, 'iWeight'), percent=txt(e, 'iPercentGamesActive'),
             angry=txt(e, 'iAngry'), unhealthy=txt(e, 'iUnhealthy'), civic=txt(e, 'Civic'),
             minprop=props(e, 'PrereqMinProperties'), maxprop=props(e, 'PrereqMaxProperties'),
             pminprop=props(e, 'PrereqPlayerMinProperties'), pmaxprop=props(e, 'PrereqPlayerMaxProperties'),
             landmass=txt(e, 'iMinOurLandmass'))
    lines.append('T\t%s\t%d\t%s' % (T, era, fmt(d)))
# ---- continuous requirements of every building a trigger asks for (so that the test can make it ACTIVE in its city):
#      Bonus (needed), PrereqBonuses (one of), bPrereqPower.  Read from the live mod (core + modules) and the staging.
need = set()
for l in lines:
    if l.startswith('T\t'):
        for kv in l.split('\t')[3].split(';'):
            if kv.startswith('bld='):
                need.update(kv[4:].split(','))
MOD = os.path.dirname(HZ)
import glob
srcs = glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Buildings', '*_CIV4BuildingInfos.xml')) + \
    glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*_CIV4BuildingInfos.xml'), recursive=True)
req = {}
for f in srcs:
    try:
        root = etree.parse(f, etree.XMLParser(remove_comments=True, huge_tree=True, recover=True)).getroot()
    except Exception:
        continue
    for e in root.iter():
        if ln(e) != 'BuildingInfo':
            continue
        T = txt(e, 'Type')
        if T not in need:
            continue
        r = req.setdefault(T, {'bonus': '', 'orbonus': [], 'power': ''})
        if txt(e, 'Bonus'):
            r['bonus'] = txt(e, 'Bonus')
        ob = values(e, 'PrereqBonuses', 'BONUS_')
        if ob:
            r['orbonus'] = ob
        if txt(e, 'bPrereqPower') == '1':
            r['power'] = '1'
for T in sorted(req):
    r = req[T]
    if r['bonus'] or r['orbonus'] or r['power']:
        lines.append('R\t%s\t-1\t%s' % (T, fmt(r)))
out = os.path.join(HERE, 'r5_lists.tsv')
io.open(out, 'w', encoding='ascii', newline='\n').write('\n'.join(lines) + '\n')
kinds = {}
for l in lines:
    kinds[l[0]] = kinds.get(l[0], 0) + 1
print('wrote %s: %s' % (out, ', '.join('%s %d' % (k, n) for k, n in sorted(kinds.items()))))
