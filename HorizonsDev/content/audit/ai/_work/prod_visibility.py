# Classifies every building by the best AI build-choice bucket its XML effects can reach, following the live engine
# (c2cbuild19b = rebuilt19b, copies in _work/src):
#   PROD       a production-yield effect that lands in the PRODUCTION threshold bucket (CvCityAI.cpp 14418-14426 ->
#              AI_getBuildingProductionValue 15762 -> AI_buildingYieldValue 6311-6388) without needing a resource.
#              Only these can win the first building call (CvCityAI.cpp 1649, flags PRODUCTION, threshold 2).
#   PROD_COND  as PROD but only with a resource / vicinity resource / power (6370-6384).
#   FOOD       food-yield effect (FOOD bucket 14412-14416): food calls 2045/2174/2396 only.
#   ECON       commerce / happiness / health / espionage-defence effect in a GOLD/RESEARCH/CULTURE/HAPPY/HEALTHY/
#              ESPIONAGE bucket (economy calls 2628/2683/3447/3457, emergency calls 1659/1738/1808/2001).
#   DEF_EXP    only DEFENSE / EXPERIENCE / SPECIALIST bucket effects (not in the AI's economy flags, 996-1031).
#   ANY_ONLY   effects that only reach the no-threshold ANY bucket (properties, GPP, flavours not even that):
#              they count only in the general call 3587 or as a tie-break once a focus value is > 0 (GetValue 4588-4602).
#   NONE       no engine-valued effect (markers, Python-only effects, gates only).
#   NOT_CHOSEN iCost <= 0 or bAutoBuild: never in the AI's build choice (buildingMayHaveAnyValue 12651).
# Output: _work/building_visibility.tsv, _work/visibility_summary.tsv. Read-only on the game.
import os, re, sys, csv, collections
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
ASSETS = os.path.join(MOD, 'Assets')

def strip(t):
    return t.split('}', 1)[1] if '}' in t else t

def origin_of(path):
    rel = os.path.relpath(path, ASSETS).replace('\\', '/')
    if rel.startswith('Modules/Horizons/'):
        b = re.search(r'Horizons_([A-Z]{2})_', os.path.basename(path))
        return 'Horizons', (b.group(1) if b else '??')
    if rel.startswith('Modules/FutureBuildings'):
        return 'FutureBuildings', rel.split('/')[1]
    return 'core', ''

def num(t):
    try:
        return int((t or '0').strip())
    except ValueError:
        try:
            return float(t.strip())
        except Exception:
            return 0

def yield_vectors(el):
    """all vectors of iYield / iCommerce children found under el (each as a list of numbers)"""
    out = []
    for d in el.iter():
        kids = [c for c in d if strip(c.tag) in ('iYield', 'iCommerce', 'iTechYield', 'iTechCommerce')]
        if kids:
            out.append([num(c.text) for c in kids])
    return out

def any_pos(el):
    for d in el.iter():
        if d is el:
            continue
        if len(d) == 0:
            v = num(d.text)
            if isinstance(v, (int, float)) and v > 0:
                return True
    return False

def leaf(el):
    return num(el.text) if len(el) == 0 else 0

PROD_UNCOND = ('YieldChanges', 'YieldPerPopChanges', 'YieldModifiers', 'RiverPlotYieldChanges', 'TerrainYieldChanges',
               'PlotYieldChanges')
PROD_COND = ('BonusYieldModifiers', 'VicinityBonusYieldChanges')
COMMERCE_TAGS = ('CommerceChanges', 'CommercePerPopChanges', 'CommerceChangeDoubleTimes', 'CommerceModifiers',
                 'GlobalCommerceModifiers', 'SpecialistExtraCommerces', 'StateReligionCommerces',
                 'GlobalBuildingExtraCommerces', 'BonusCommercePercentChanges', 'BonusCommerceModifiers',
                 'TechCommerceChanges', 'BonusYieldChanges')
ECON_SCALAR_POS = ('iHappiness', 'iGlobalHappiness', 'iAreaHappiness', 'iStateReligionHappiness', 'iHealth',
                   'iGlobalHealth', 'iAreaHealth', 'iHealthPercentPerPopulation', 'iHappinessPercentPerPopulation',
                   'iEspionageDefense', 'iTradeRoutes', 'iCoastalTradeRoutes', 'iGlobalTradeRoutes',
                   'iTradeRouteModifier', 'iForeignTradeRouteModifier')
ECON_LISTS = ('BuildingHappinessChanges', 'BonusHappinessChanges', 'TechHappinessChanges', 'CommerceHappinesses',
              'BonusHealthChanges', 'TechHealthChanges')
ECON_BOOL = ('bNoUnhappiness', 'bNoUnhealthyPopulation', 'bBuildingOnlyHealthy')
ECON_NAMED = ('FoundsCorporation', 'GlobalReligionCommerce', 'GlobalCorporationCommerce')
DEF_EXP_POS = ('iDefense', 'iBombardDefense', 'iAllCityDefense', 'iExperience', 'iGlobalExperience', 'iLineOfSight',
               'iAdjacentDamagePercent', 'iMinDefense', 'iNoEntryDefenseLevel', 'iLocalRepel', 'iNumUnitFullHeal',
               'iLocalDynamicDefense', 'iOccupationTimeModifier', 'iInvestigation')
DEF_EXP_LISTS = ('UnitCombatFreeExperiences', 'DomainFreeExperiences', 'FreePromoTypes', 'SpecialistCounts',
                 'FreeSpecialistCounts', 'UnitCombatExtraStrengths')
ANY_TAGS = ('PropertyManipulators', 'Properties', 'iGreatPeopleRateChange', 'iGreatPeopleRateModifier',
            'iGlobalGreatPeopleRateModifier', 'ExtraFreeBonuses', 'iMilitaryProductionModifier',
            'DomainProductionModifiers', 'UnitCombatProdModifiers', 'UnitProductionModifiers',
            'BuildingProductionModifiers', 'GlobalBuildingProductionModifiers', 'iSpaceProductionModifier',
            'iGlobalSpaceProductionModifier', 'iFoodKept', 'iWorkerSpeedModifier', 'HealUnitCombatTypes',
            'iHealRateChange', 'iFreeTechs', 'iGlobalPopulationChange', 'iPopulationgrowthratepercentage',
            'iGlobalPopulationgrowthratepercentage', 'GlobalYieldModifiers', 'AreaYieldModifiers', 'FreeBuilding',
            'FreeAreaBuilding', 'ReligionChanges', 'iAirlift', 'iAirUnitCapacity', 'FreeTraitTypes',
            'iAreaFreeSpecialist', 'iGlobalFreeSpecialist', 'ImprovementFreeSpecialists', 'SpecialistYieldChanges',
            'SpecialistCommerceChanges', 'iEnemyWarWearinessModifier', 'bGovernmentCenter', 'bMapCentering',
            'iGlobalFreeSpecialist')
SKIP_BUCKETS = ()

def classify(bi):
    d = {strip(c.tag): c for c in bi}
    reasons = []
    cost = num(d['iCost'].text) if 'iCost' in d else 0
    auto = 'bAutoBuild' in d and num(d['bAutoBuild'].text) == 1
    limited = any(t in d and num(d[t].text) > 0 for t in ('iMaxGlobalInstances', 'iMaxTeamInstances', 'iMaxPlayerInstances'))
    world = 'iMaxGlobalInstances' in d and num(d['iMaxGlobalInstances'].text) > 0
    cls = set()
    for t in PROD_UNCOND:
        if t in d:
            for v in yield_vectors(d[t]):
                if len(v) > 1 and v[1] > 0:
                    cls.add('PROD'); reasons.append(t + '[prod]')
                if len(v) > 0 and v[0] > 0:
                    cls.add('FOOD'); reasons.append(t + '[food]')
                if len(v) > 2 and v[2] > 0:
                    cls.add('ECON'); reasons.append(t + '[commerce]')
    for t in PROD_COND:
        if t in d:
            for v in yield_vectors(d[t]):
                if len(v) > 1 and v[1] > 0:
                    cls.add('PROD_COND'); reasons.append(t + '[prod]')
                if len(v) > 0 and v[0] > 0:
                    cls.add('FOOD'); reasons.append(t + '[food]')
                if len(v) > 2 and v[2] > 0:
                    cls.add('ECON'); reasons.append(t + '[commerce]')
    if ('bPower' in d and num(d['bPower'].text) == 1) or ('PowerBonus' in d and (d['PowerBonus'].text or '').strip() not in ('', 'NONE')):
        cls.add('PROD_COND'); reasons.append('power')
    for t in COMMERCE_TAGS:
        if t in d and any_pos(d[t]):
            cls.add('ECON'); reasons.append(t)
    for t in ECON_SCALAR_POS:
        if t in d and leaf(d[t]) > 0:
            cls.add('ECON'); reasons.append(t)
    for t in ('iMaintenanceModifier', 'iWarWearinessModifier', 'iGlobalWarWearinessModifier', 'iHurryCostModifier',
              'iGlobalMaintenanceModifier', 'iAreaMaintenanceModifier', 'iDistanceMaintenanceModifier',
              'iNumCitiesMaintenanceModifier'):
        if t in d and leaf(d[t]) < 0:
            reasons.append(t + '<0')
            if t in ('iWarWearinessModifier', 'iGlobalWarWearinessModifier'):
                cls.add('ECON')
            # maintenance modifiers and hurry cost: filter only, no value (12907-12919, 12734)
    for t in ECON_LISTS:
        if t in d and any_pos(d[t]):
            cls.add('ECON'); reasons.append(t)
    for t in ECON_BOOL:
        if t in d and leaf(d[t]) == 1:
            cls.add('ECON'); reasons.append(t)
    for t in ECON_NAMED:
        if t in d and (d[t].text or '').strip() not in ('', 'NONE', '0'):
            cls.add('ECON'); reasons.append(t)
    for t in DEF_EXP_POS:
        if t in d and leaf(d[t]) > 0:
            cls.add('DEF_EXP'); reasons.append(t)
    for t in DEF_EXP_LISTS:
        if t in d and any_pos(d[t]):
            cls.add('DEF_EXP'); reasons.append(t)
    for t in ANY_TAGS:
        if t in d and (any_pos(d[t]) or (len(d[t]) == 0 and (d[t].text or '').strip() not in ('', '0', 'NONE', '-1'))):
            cls.add('ANY_ONLY'); reasons.append(t)
    if cost <= 0 or auto:
        best = 'NOT_CHOSEN'
    else:
        best = 'NONE'
        for c in ('PROD', 'PROD_COND', 'FOOD', 'ECON', 'DEF_EXP', 'ANY_ONLY'):
            if c in cls:
                best = c
                break
    return best, cost, limited, world, reasons

def main():
    files = []
    for root, dirs, fs in os.walk(ASSETS):
        for f in fs:
            if f.lower().endswith('.xml') and 'buildinginfos' in f.lower():
                files.append(os.path.join(root, f))
    files.sort()
    rows = []
    seen = set()
    for p in files:
        org, batch = origin_of(p)
        try:
            tree = ET.parse(p)
        except Exception as e:
            sys.stderr.write('PARSE FAIL %s %s\n' % (p, e))
            continue
        for bi in tree.getroot().iter():
            if strip(bi.tag) != 'BuildingInfo':
                continue
            typ = None
            hasdesc = False
            for ch in bi:
                if strip(ch.tag) == 'Type':
                    typ = (ch.text or '').strip()
                if strip(ch.tag) == 'Description':
                    hasdesc = True
            if not typ or not hasdesc or (typ, org) in seen:
                continue   # definition rows only (a merge row without Description modifies an earlier entry)
            seen.add((typ, org))
            best, cost, limited, world, reasons = classify(bi)
            rows.append((typ, org, batch, 'world' if world else ('limited' if limited else 'regular'), cost, best,
                         ' '.join(sorted(set(reasons)))))
    with open(os.path.join(HERE, 'building_visibility.tsv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['Type', 'origin', 'batch', 'kind', 'iCost', 'best_bucket', 'reasons'])
        w.writerows(rows)
    order = ['PROD', 'PROD_COND', 'FOOD', 'ECON', 'DEF_EXP', 'ANY_ONLY', 'NONE', 'NOT_CHOSEN']
    summ = collections.Counter((r[1], r[3], r[5]) for r in rows)
    with open(os.path.join(HERE, 'visibility_summary.tsv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['origin', 'kind', 'total'] + order + ['pct_PROD', 'pct_PROD_or_COND'])
        for org in ('core', 'FutureBuildings', 'Horizons'):
            for kind in ('regular', 'limited', 'world', 'ALL'):
                kinds = ('regular', 'limited', 'world') if kind == 'ALL' else (kind,)
                c = [sum(summ[(org, k, o)] for k in kinds) for o in order]
                chosen = sum(c[:-1])
                tot = sum(c)
                pp = 100.0 * c[0] / chosen if chosen else 0
                pc = 100.0 * (c[0] + c[1]) / chosen if chosen else 0
                w.writerow([org, kind, tot] + c + ['%.1f' % pp, '%.1f' % pc])
                print(org, kind, tot, dict(zip(order, c)), 'PROD%% of choosable %.1f, +cond %.1f' % (pp, pc))
    # per Horizons batch
    pb = collections.defaultdict(collections.Counter)
    for r in rows:
        if r[1] == 'Horizons':
            pb[r[2]][r[5]] += 1
    with open(os.path.join(HERE, 'visibility_by_batch.tsv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['batch', 'total'] + order)
        for b in sorted(pb):
            w.writerow([b, sum(pb[b].values())] + [pb[b][o] for o in order])

main()
