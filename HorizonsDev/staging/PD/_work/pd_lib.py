# -*- coding: utf-8 -*-
"""PD research library: merged model + compact building summaries (read-only on the mod)."""
import os, sys, re, json, collections
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(S, 'survey'))
import c2c_model as M
from lxml import etree

m = M.build()
T = m.text
techs = {}
for _t, _e in m.techs.items():
    techs[_t] = {
        'en': M.english(m, _e.get('Description')) or ('??' + str(_e.get('Description'))), 'era': _e.get('Era'),
        'x': int(_e.get('iGridX') or 0), 'y': int(_e.get('iGridY') or 0), 'cost': _e.get('iCost'),
        'enabled': _e.get('bDisable') != '1' and _t != 'TECH_DUMMY',
        'and': _e.list('AndPreReqs'), 'or': _e.list('OrPreReqs'),
    }
YN = ['F', 'P', 'C']
CN = ['gold', 'res', 'cult', 'esp']


def eng(key):
    v = M.english(m, key)
    return v if v is not None else '??' + str(key)


def nums(e, tag):
    el = e.el(tag)
    if el is None:
        return []
    out = []
    for c in M.kids(el):
        try:
            out.append(int(M.txt(c)))
        except Exception:
            out.append(0)
    return out


def yc(e, tag, names):
    v = nums(e, tag)
    return ' '.join('%+d%s' % (x, names[i]) for i, x in enumerate(v) if x)


def techlad(e):
    """tech yield ladder: returns {yield index: [(tech, x, value/100)]}"""
    el = e.el('TechYieldChanges')
    out = collections.defaultdict(list)
    if el is None:
        return out
    for tc in M.kids(el):
        tt = M.kidtxt(tc, 'PrereqTech')
        ys = M.kid(tc, 'TechYield')
        if ys is None:
            continue
        for i, c in enumerate(M.kids(ys)):
            v = int(M.txt(c) or 0)
            if v:
                out[i].append((tt, techs.get(tt, {}).get('x', -1), v / 100.0))
    return out


def summary(e):
    bits = []
    s = yc(e, 'YieldChanges', YN)
    if s:
        bits.append(s)
    s = yc(e, 'YieldModifiers', ['%F', '%P', '%C'])
    if s:
        bits.append(s)
    s = yc(e, 'CommerceChanges', CN)
    if s:
        bits.append(s)
    s = yc(e, 'CommerceModifiers', ['%gold', '%res', '%cult', '%esp'])
    if s:
        bits.append(s)
    for tag, lab in (('iHappiness', 'happy'), ('iHealth', 'health'), ('iGlobalHappiness', 'GLOBALhappy'), ('iGlobalHealth', 'GLOBALhealth'), ('iAreaHappiness', 'AREAhappy'), ('iAreaHealth', 'AREAhealth'),
                     ('iMaintenanceModifier', 'maint%'), ('iGlobalMaintenanceModifier', 'GLOBALmaint%'), ('iFreeTechs', 'freeTechs'), ('iTradeRoutes', 'tradeRoutes'), ('iGlobalTradeRoutes', 'GLOBALtradeRoutes'),
                     ('iGreatPeopleRateModifier', 'GPP%'), ('iGlobalGreatPeopleRateModifier', 'GLOBALGPP%'), ('iMilitaryProductionModifier', 'mil%'), ('iSpaceProductionModifier', 'spaceProd%'),
                     ('iGlobalSpaceProductionModifier', 'GLOBALspaceProd%'), ('iFoodKept', 'foodKept'), ('iDefense', 'def'), ('iPrereqPopulation', 'needPop'), ('iWorkableRadius', 'workRadius'),
                     ('iGlobalPopulationChange', 'GLOBALpop'), ('iPopulationChange', 'pop'), ('iGoldenAgeModifier', 'goldenAge%'), ('iGlobalHurryModifier', 'GLOBALhurry%'),
                     ('iGlobalExperience', 'GLOBALxp'), ('iWorkerSpeedModifier', 'worker%'), ('iGlobalWarWearinessModifier', 'GLOBALww%'), ('bPower', 'POWER'), ('bPrereqPower', 'needsPower'),
                     ('iNumPopulationEmployed', 'employs'), ('iAirlift', 'airlift'), ('iNukeModifier', 'nuke%'), ('iRevIdxLocal', 'revLocal'), ('iRevIdxNational', 'revNat'),
                     ('iEspionageDefense', 'espDef'), ('iGlobalGreatPeopleRateModifier', 'GLOBALgpp'), ('iAreaFreeSpecialist', 'AREAfreeSpec'), ('iGlobalFreeSpecialist', 'GLOBALfreeSpec'),
                     ('iFreeSpecialist', 'freeSpec'), ('iCoastalTradeRoutes', 'coastRoutes'), ('iTradeRouteModifier', 'tradeRoute%'), ('iForeignTradeRouteModifier', 'foreignTrade%'),
                     ('iHealRateChange', 'heal'), ('iGlobalResearchModifier', 'GLOBALres%'), ('iStateReligionHappiness', 'relHappy'), ('iAnarchyModifier', 'anarchy%'),
                     ('iGoldenAgeModifier', 'GA%'), ('iWarWearinessModifier', 'ww%'), ('iAllCityDefense', 'allCityDef'), ('iDistanceMaintenanceModifier', 'distMaint%'),
                     ('iNumCitiesMaintenanceModifier', 'numCityMaint%'), ('iCoinageModifier', 'coinage%')):
        v = e.get(tag)
        if v not in (None, '', '0'):
            bits.append('%s=%s' % (lab, v))
    lad = techlad(e)
    for i in sorted(lad):
        tot = sum(v for _, _, v in lad[i])
        bits.append('techLadder%s total %+g over %d rungs (x%s..x%s)' % (YN[i], tot, len(lad[i]), min(x for _, x, _ in lad[i]), max(x for _, x, _ in lad[i])))
    for tag in ('TechHappinessChanges', 'TechHealthChanges'):
        el = e.el(tag)
        if el is not None:
            tot = 0
            for c in M.kids(el):
                for cc in M.kids(c):
                    if M.ln(cc) in ('iHappiness', 'iHealth'):
                        tot += int(M.txt(cc) or 0)
            bits.append('%s total %+d' % (tag, tot))
    for tag in ('SpecialistCounts', 'FreeSpecialistCounts', 'ExtraFreeBonuses', 'GlobalBuildingExtraCommerces', 'BonusYieldModifiers', 'BonusCommerceModifiers', 'BonusHappinessChanges', 'BonusHealthChanges',
                'PropertyManipulators', 'UnitCombatFreeExperiences', 'DomainFreeExperiences', 'TechCommerceChanges', 'TechYieldModifiers', 'TechCommerceModifiers', 'GlobalBuildingProductionModifiers',
                'BuildingProductionModifiers', 'UnitProductionModifiers', 'SpecialistYieldChanges', 'LocalSpecialistYieldChanges', 'SpecialistCommerceChanges', 'LocalSpecialistCommerceChanges',
                'ImprovementFreeSpecialists', 'GlobalYieldModifiers', 'GlobalCommerceModifiers', 'AreaYieldModifiers', 'TerrainYieldChanges', 'ImprovementYieldChanges', 'PlotYieldChanges',
                'BonusYieldChanges', 'VicinityBonusYieldChanges', 'GlobalSeaPlotYieldChanges', 'CommercePerPopChanges', 'YieldPerPopChanges', 'GlobalBuildingCostModifiers', 'BuildingHappinessChanges',
                'GlobalBuildingExtraYields', 'BuildingYieldChanges', 'BuildingCommerceChanges', 'BuildingYieldModifiers', 'BuildingCommerceModifiers', 'GlobalBuildingYieldModifiers',
                'GlobalBuildingCommerceModifiers', 'FreeBuilding', 'FreeAreaBuilding', 'iFreeBuildingIncludedCivilizations', 'GreatPeopleUnitType', 'iGreatPeopleRateChange', 'FreePromotion',
                'FreePromoTypes', 'ReligionChanges', 'UnitCombatProdModifiers', 'UnitCombatExtraStrengths', 'HealUnitCombatTypes', 'iLineOfSight', 'CommerceAttacks', 'AidRateChanges',
                'TerrainYieldModifiers', 'OrbitalInfrastructure', 'bOrbital', 'bOrbitalInfrastructure', 'iGlobalMaintenanceModifier', 'NoEntryDefenseLevel'):
        el = e.el(tag)
        if el is not None:
            s = re.sub(r'\s+', '', etree.tostring(el, encoding='unicode'))
            s = re.sub(r' ?xmlns(:\w+)?="[^"]*"', '', s)
            s = re.sub(r'</?[A-Za-z0-9]+/?>', lambda mm: '|' if mm.group(0).startswith('</') else '', s)
            s = re.sub(r'\|+', '|', s).strip('|')
            if s not in ('', '0', 'NONE'):
                bits.append('%s{%s}' % (tag, s[:240]))
    return ' ; '.join(bits)


def reqs(e):
    bits = []
    for tag, lab in (('PrereqInCityBuildings', 'inCity'), ('PrereqOrBuildings', 'orBld'), ('PrereqNotInCityBuildings', 'notWith'), ('PrereqBonuses', 'orBonus')):
        el = e.el(tag)
        if el is not None:
            bits.append('%s[%s]' % (lab, ','.join(M.txt(c).replace('BUILDING_', '').replace('BONUS_', '') for c in M.kids(el))))
    if e.get('Bonus'):
        bits.append('bonus[%s]' % e.get('Bonus').replace('BONUS_', ''))
    el = e.el('PrereqAmountBuildings')
    if el is not None:
        bits.append('amount[%s]' % ','.join('%sx%s' % (M.kidtxt(c, 'BuildingType').replace('BUILDING_', ''), M.kidtxt(c, 'iNumBuildingNeeded')) for c in M.kids(el)))
    for tag, lab in (('PrereqOrTerrain', 'orTerrain'), ('PrereqAndTerrain', 'andTerrain'), ('PrereqOrFeature', 'orFeature'), ('PrereqOrImprovement', 'orImprovement')):
        el = e.el(tag)
        if el is not None:
            bits.append('%s[%s]' % (lab, ','.join(M.txt(next(iter(M.kids(c)))).replace('TERRAIN_', '').replace('FEATURE_', '').replace('IMPROVEMENT_', '') for c in M.kids(el))))
    el = e.el('ConstructCondition')
    if el is not None:
        ids = [M.txt(c) for c in el.iter() if M.ln(c) == 'ID']
        bits.append('cond[%s]' % ','.join(i.replace('BONUS_', '').replace('BUILDING_', '') for i in ids))
    el = e.el('ReplacementBuildings')
    if el is not None:
        bits.append('replacedBy[%s]' % ','.join(M.txt(c).replace('BUILDING_', '') for c in M.kids(el)))
    if e.get('ObsoleteTech'):
        bits.append('obsolete[%s]' % e.get('ObsoleteTech'))
    if e.get('bAutoBuild') == '1':
        bits.append('AUTOBUILD')
    if e.get('VictoryPrereq'):
        bits.append('victoryPrereq[%s]' % e.get('VictoryPrereq'))
    return ' '.join(bits)


rows = []
for t, e in m.buildings.items():
    cats = e.list('MapCategoryTypes')
    pt = e.get('PrereqTech')
    live = (pt is None) or (pt in techs and techs[pt]['enabled'])
    for x in e.list('TechTypes'):
        if x in techs and not techs[x]['enabled']:
            live = False
    cls = 'WW' if e.get('iMaxGlobalInstances') == '1' else ('NW' if e.get('iMaxPlayerInstances') == '1' else 'REG')
    rows.append({'t': t, 'e': e, 'cats': cats, 'pt': pt, 'live': live, 'cls': cls, 'x': techs.get(pt, {}).get('x', -1),
                 'src': os.path.basename(e.defined_in), 'patched': [os.path.basename(p) for p in e.patched_by]})

SOL = set(['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM'])


def is_sol(r):
    return (not r['cats']) or any(c in SOL for c in r['cats'])


def cat_s(r):
    return ','.join(c.replace('MAPCATEGORY_', '')[:4] for c in r['cats']) if r['cats'] else 'ANY'


def line(r, strategy=False):
    e = r['e']
    td = techs.get(r['pt'], {})
    s = '%s | %s | %s | %s x%s %s | cost %s | %s%s\n     EFFECT: %s\n     REQ: %s\n' % (
        r['t'].replace('BUILDING_', ''), eng(e.get('Description')), r['cls'], td.get('en'), r['x'], (td.get('era') or '').replace('C2C_ERA_', '')[:5], e.get('iCost'), cat_s(r),
        (' patched:' + ','.join(r['patched'])) if r['patched'] else '', summary(e), reqs(e))
    if strategy and e.get('Strategy'):
        s += '     STRAT: %s\n' % (T.get(e.get('Strategy')) or '')
    return s


live_sol = [r for r in rows if r['live'] and is_sol(r)]


BYT = dict((r['t'], r) for r in rows)
