# -*- coding: utf-8 -*-
"""Balance audit 2026-12-12: value model for EVERY building of the installed game -> building_values.tsv (+ baseline /
fix tables) in HorizonsDev\\content\\audit\\balance.  Read-only for the game.

    python _work\\audit_values.py              regenerate every table from the caches (rebuilt when missing)
    python _work\\audit_values.py --reload     re-read the installed XML first (about 5 minutes)

The model is tools\\wonder_rebalance.py's value() (era tables U / B / P, weights, per-citizen at 300 for space-only
buildings), imported unchanged, with these extensions (README in BALANCE_AUDIT.md, section "Method"):
  * properties valued through the game's own threshold ladders (CIV4PropertyInfos PropertyBuildings, class PropModel):
    a per-turn source a moves the city's steady state by a / decay (x 0.7 where the property diffuses to plots); the
    value is the expected change of the ladder buildings' value over an operating window of city levels (rung
    buildings valued by this same model); static Properties: FLAMMABILITY (no decay) at 1/3 of the crime slope
    (AI weights -50 / -150), other static values are one-time impulses that decay away = 0;
  * ExtraFreeBonuses on non-wonders 1.0 u per bonus (one copy per trade network is enough);
  * about 30 more tags ordinary buildings use (EXTRA below), each with a stated weight;
  * gold upkeep (negative CommerceChanges gold) shown apart; negative effects count negative everywhere;
  * gates (bonus, terrain, coast, river, religion, civic, space ...), life (columns until obsolete / replaced),
    UNMODELLED reasons (tags the model cannot price, Python / event references, culture-unit, markers).
"""
import bisect
import collections
import io
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
HZ = os.path.normpath(os.path.join(OUT, '..', '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HZ, 'tools'))
import load as L          # noqa: E402
import refs as R          # noqa: E402
import wonder_rebalance as WR   # noqa: E402

ERAS = WR.ERAS
ERA_SHORT = ['PRE', 'ANC', 'CLA', 'MED', 'REN', 'IND', 'ATO', 'INF', 'NAN', 'TRA', 'GAL', 'COS', 'TRS']
U, B, P, W, CW = WR.U, WR.B, WR.P, WR.W, WR.CW
CITIES = WR.CITIES
SNAIL = 6                       # the player's game speed: hammer cost 600 % (content\r16\research\CENSUS_SWARM.md C2a)
CLASS_MULT = {'ordinary': 1, 'national wonder': 2, 'world wonder': 6}

# operating windows of GOOD properties (the levels a city of the era typically spans; bad ones: PropModel)
PROP_WINDOW = {
    'PROPERTY_EDUCATION': [250, 500, 1000, 1000, 2500, 2500, 5000, 7500, 10000, 15000, 20000, 25000, 35000],
    'PROPERTY_TOURISM': [25, 50, 100, 250, 250, 500, 750, 1000, 1500, 3000, 3000, 3000, 3000],
    'PROPERTY_HZ_PREPAREDNESS': [1300] * 13,
}
PROP_WINDOW_DEFAULT = [1000] * 13
PROP_TAGS = ('Properties', 'PropertiesAllCities', 'PropertyManipulators')

UNMODELLED_TAGS = ('FoundsCorporation', 'GlobalCorporationCommerce', 'HolyCity', 'GlobalReligionCommerce',
                   'ReligionChanges', 'PropertySpawnUnit', 'PropertySpawnProperty', 'VictoryThresholds', 'VictoryPrereq',
                   'iSpaceProductionModifier', 'iGlobalSpaceProductionModifier', 'FreeTraitTypes', 'iWorkableRadius',
                   'iAirUnitCapacity', 'iAirlift', 'bAllowsNukes', 'DiploVoteType', 'bForceTeamVoteEligible',
                   'bGovernmentCenter', 'bCapital', 'StateReligionCommerces', 'ImprovementFreeSpecialists',
                   'iGlobalHurryModifier', 'GlobalBuildingCostModifiers', 'iUnitUpgradePriceModifier', 'iAnarchyModifier',
                   'iGoldenAgeModifier', 'TechCommerceModifiers', 'GlobalSeaPlotYieldChanges', 'iGlobalFreeSpecialist',
                   'iAreaFreeSpecialist', 'UnitCombatExtraStrengths', 'bProtectedCulture', 'iHurryAngerModifier',
                   'VicinityBonusYieldChanges', 'iEnemyWarWearinessModifier', 'CommerceHappinesses',
                   'TechSpecialistChanges', 'SpecialistExtraCommerces', 'iNumUnitFullHeal', 'FreeAreaBuilding',
                   'bOrbitalInfrastructure', 'bForceAllTradeRoutes',
                   # military / defence / crime-unit tags: no peacetime yield, valued 0 by this model
                   'iAirModifier', 'iNukeModifier', 'bZoneOfControl', 'iLocalRepel', 'iDamageAttackerChance',
                   'iDamageToAttacker', 'bDamageAllAttackers', 'MayDamageAttackingUnitCombatTypes', 'iNoEntryDefenseLevel',
                   'iMinDefense', 'iRiverDefensePenalty', 'iAdjacentDamagePercent', 'iLineOfSight', 'iInvestigation',
                   'iInsidiousness', 'iBuildingDefenseRecoverySpeedModifier', 'iCityDefenseRecoverySpeedModifier',
                   'iOccupationTimeModifier', 'iNationalCaptureResistanceModifier')
GATE_TAGS = [('space', None), ('terrain', ('PrereqOrTerrain', 'PrereqAndTerrain')),
             ('bonus', ('Bonus', 'PrereqBonuses', 'RawVicinityBonus', 'VicinityBonus', 'PrereqVicinityBonuses',
                        'PrereqRawVicinityBonuses')),
             ('coast', ('bWater',)), ('river', ('bRiver',)), ('freshwater', ('bFreshWater',)),
             ('feature', ('PrereqOrFeature',)), ('improvement', ('PrereqOrImprovement',)),
             ('religion', ('PrereqReligion', 'StateReligion', 'bNeedStateReligionInCity', 'ReligionType')),
             ('civic', ('PrereqAndCivics', 'PrereqOrCivics', 'bRequiresActiveCivics')),
             ('corporation', ('PrereqCorporation',)), ('population', ('iPrereqPopulation', 'ConstructCondition')),
             ('latitude', ('iMinLatitude', 'iMaxLatitude')), ('power', ('bPrereqPower',)),
             ('heritage', ('PrereqOrHeritage',)), ('area', ('iMinAreaSize',))]


# --------------------------------------------------------------------------------------------- small helpers
def to_el(tag, v):
    el = ET.Element(tag)
    if isinstance(v, str):
        el.text = v
    else:
        for t2, v2 in v:
            el.append(to_el(t2, v2))
    return el


def ival(v, default=0):
    try:
        return int(v)
    except (TypeError, ValueError):
        return default


def leaves(v):
    """(tag, text) of every leaf below a plain value"""
    if isinstance(v, str):
        return []
    out = []
    for t, x in v:
        if isinstance(x, str):
            out.append((t, x))
        else:
            out += leaves(x)
    return out


def ints_in(v, prefix='i'):
    return [ival(x) for t, x in leaves(v) if t.startswith(prefix) and re.match(r'^-?\d+$', x or '')]


def arr(v):
    if not isinstance(v, list):
        return []
    return [ival(x) for t, x in v if isinstance(x, str)]


def pctl(sorted_vals, x):
    if not sorted_vals:
        return None
    i = bisect.bisect_left(sorted_vals, x)
    j = bisect.bisect_right(sorted_vals, x)
    return 100.0 * (i + j) / 2.0 / len(sorted_vals)


def q(sorted_vals, f):
    if not sorted_vals:
        return None
    k = (len(sorted_vals) - 1) * f
    lo, hi = int(math.floor(k)), int(math.ceil(k))
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (k - lo)


# --------------------------------------------------------------------------------------------- the game
class Game(object):
    def __init__(self, reload=False):
        d = L.load(rebuild=reload)
        self.recs = d['recs']
        self.text = d['text']
        self.refs = R.load(rebuild=reload)
        self.batch_round = json.load(io.open(os.path.join(HERE, 'cache', 'batch_round.json'), encoding='utf-8'))
        self.cost_cols = json.load(io.open(os.path.join(HERE, 'cache', 'cost_cols.json'), encoding='utf-8'))
        self.house = {}
        for line in io.open(os.path.join(HZ, 'survey', 'house_cost_rule.txt'), encoding='utf-8'):
            p = line.rstrip('\n').split('\t')
            if p and p[0].isdigit():
                nums = [x for x in p[1:] if x.isdigit()]
                if nums:
                    self.house[int(p[0])] = int(nums[0])
        self.techs = {}
        for (k, t), r in self.recs.items():
            if k == 'tech':
                tg = r['tags']
                e = tg.get('Era', '')
                self.techs[t] = {'era': min(ERAS.index(e), 12) if e in ERAS else (12 if e == 'C2C_ERA_FUTURE' else -1),
                                 'x': ival(tg.get('iGridX'), -1), 'disabled': tg.get('bDisable') == '1'}
        self.tech_pre = {}
        for (k, t), r in self.recs.items():
            if k == 'tech':
                pre = set()
                for tag in ('OrPreReqs', 'AndPreReqs'):
                    if isinstance(r['tags'].get(tag), list):
                        pre.update(x for _, x in r['tags'][tag] if isinstance(x, str))
                self.tech_pre[t] = pre
        self._anc = {}
        self.b = {t: r for (k, t), r in self.recs.items() if k == 'building'}
        self.props = {t: r['tags'] for (k, t), r in self.recs.items() if k == 'property'}

    def ancestors(self, t):
        """every technology that must be known before t (AND prerequisites, and OR lists - one of them at least;
        an OR member counts only when it is the only member)"""
        if t in self._anc:
            return self._anc[t]
        self._anc[t] = set()
        out = set()
        r = self.recs.get(('tech', t))
        if r:
            ands = [x for _, x in r['tags'].get('AndPreReqs', []) or [] if isinstance(x, str)]
            ors = [x for _, x in r['tags'].get('OrPreReqs', []) or [] if isinstance(x, str)]
            req = ands + (ors if len(ors) == 1 else [])
            for x in req:
                out.add(x)
                out |= self.ancestors(x)
        self._anc[t] = out
        return out

    def name(self, t):
        key = self.b[t]['tags'].get('Description')
        s = self.text.get(key or '', '') or ''
        s = re.sub(r'\[[A-Z_0-9]+\]', '', s.split(':')[0] if ':' in s and len(s.split(':')[0]) > 2 else s)
        return re.sub(r'\s+', ' ', s).strip() or t


# --------------------------------------------------------------------------------------------- value model
def base_value(tg, e, bval, wonder):
    """wonder_rebalance.value() + the ordinary-building extensions, WITHOUT the property tags"""
    k = {n: to_el(n, v) for n, v in tg.items() if n not in PROP_TAGS}
    v, parts = WR.value(k, e, bval)
    parts = dict(parts)
    u, b = U[e], B[e]
    pop = WR.SPACE_POP if WR.is_space(k) else P[e]

    def add(key, x):
        if x:
            parts[key] = parts.get(key, 0.0) + x

    # plot yields: wonder_rebalance counts 4 tiles for EVERY listed terrain (a Harbor listing 7 water terrains became
    # 28 tiles); here the tiles of all listed terrains together are capped at 60 % of the city's citizens
    for tag in ('TerrainYieldChanges', 'PlotYieldChanges', 'RiverPlotYieldChanges', 'SeaPlotYieldChanges'):
        if tag in parts and isinstance(tg.get(tag), list):
            ents = tg[tag]
            if ents and all(isinstance(x, str) for _, x in ents):     # a plain yield array (SeaPlotYieldChanges)
                ents = [('x', ents)]
            per = []
            for _, ent in ents:
                ys = [ival(x) for t2, x in leaves(ent) if t2 == 'iYield']
                per.append(sum(W[i] * y for i, y in enumerate(ys[:3])))
            if per:
                tiles = min(4.0 * len(per), 0.6 * pop)
                parts[tag] = tiles * sum(per) / len(per)
    # GlobalBuildingExtraCommerces: wonder_rebalance assumes 6 copies of EVERY listed building (a guild naming 12
    # buildings = 72 copies); here all listed buildings together count at most 1.5 copies per city
    gbe = tg.get('GlobalBuildingExtraCommerces')
    if 'GlobalBuildingExtraCommerces' in parts and isinstance(gbe, list) and gbe:
        per = []
        for _, ent in gbe:
            ccs = [ival(x) for t2, x in leaves(ent) if t2 == 'iCommerce']
            per.append(sum(CW[i] * x for i, x in enumerate(ccs[:4])))
        parts['GlobalBuildingExtraCommerces'] = sum(per) / len(per) * min(len(per) * CITIES * 0.6, CITIES * 1.5)
    if not wonder and 'ExtraFreeBonuses' in parts:          # one copy per trade network is enough
        parts['ExtraFreeBonuses'] = 1.0 * u * len(tg['ExtraFreeBonuses'])
    cc = arr(tg.get('CommerceChanges'))
    if 'CommerceChangeDoubleTimes' in tg:
        add('CommerceChangeDoubleTimes', 0.25 * sum(CW[i] * x for i, x in enumerate(cc[:4]) if x > 0))
    add('iFreeSpecialist', 1.0 * u * ival(tg.get('iFreeSpecialist')))
    for tag, w_ in (('BonusHappinessChanges', 0.7), ('BonusHealthChanges', 0.5)):
        if isinstance(tg.get(tag), list):
            add(tag, 0.5 * w_ * u * sum(ints_in(tg[tag])))
    add('iStateReligionHappiness', 0.7 * 0.7 * u * ival(tg.get('iStateReligionHappiness')))
    if isinstance(tg.get('TechYieldChanges'), list):          # hundredths, once a (later) tech is known: half weight
        for _, ent in tg['TechYieldChanges']:
            ys = [ival(x) for t2, x in leaves(ent) if t2 == 'iYield']
            add('TechYieldChanges', 0.5 * sum(W[i] * y / 100.0 for i, y in enumerate(ys[:3])))
    for tag, w_ in (('TechHappinessChanges', 0.7), ('TechHealthChanges', 0.5)):
        if isinstance(tg.get(tag), list):
            add(tag, 0.5 * w_ * u * sum(ints_in(tg[tag])))
    if isinstance(tg.get('UnitCombatFreeExperiences'), list):
        add('UnitCombatFreeExperiences', 0.05 * u * sum(ints_in(tg['UnitCombatFreeExperiences'])))
    if isinstance(tg.get('DomainFreeExperiences'), list):
        add('DomainFreeExperiences', 0.08 * u * sum(ints_in(tg['DomainFreeExperiences'])))
    if isinstance(tg.get('FreePromoTypes'), list):
        add('FreePromoTypes', 0.3 * u * len(tg['FreePromoTypes']))
    if isinstance(tg.get('HealUnitCombatTypes'), list):
        add('HealUnitCombatTypes', 0.1 * u * len(tg['HealUnitCombatTypes']))
    add('iRevIdxLocal', -0.05 * u * ival(tg.get('iRevIdxLocal')))
    add('iRevIdxNational', -0.05 * u * ival(tg.get('iRevIdxNational')) * CITIES * 0.5)
    for tag, share, scope in (('GlobalBuildingProductionModifiers', 0.05, CITIES * 0.5),
                              ('BuildingProductionModifiers', 0.05, 1), ('UnitProductionModifiers', 0.3 * 0.15, 1),
                              ('UnitCombatProdModifiers', 0.3 * 0.3, 1), ('DomainProductionModifiers', 0.3 * 0.5, 1)):
        if isinstance(tg.get(tag), list):
            add(tag, share * b * scope * sum(x for x in ints_in(tg[tag])) / 100.0)
    if isinstance(tg.get('BonusYieldChanges'), list):
        for _, ent in tg['BonusYieldChanges']:
            ys = [ival(x) for t2, x in leaves(ent) if t2 == 'iYield']
            add('BonusYieldChanges', 0.5 * sum(W[i] * y for i, y in enumerate(ys[:3])))
    add('iGreatGeneralRateModifier', 0.005 * u * ival(tg.get('iGreatGeneralRateModifier')))
    add('iPopulationgrowthratepercentage', 0.2 * b * ival(tg.get('iPopulationgrowthratepercentage')) / 100.0)
    for tag, sub, ww in (('SpecialistYieldChanges', 'iYield', W), ('SpecialistCommerceChanges', 'iCommerce', CW)):
        if isinstance(tg.get(tag), list):
            for _, ent in tg[tag]:
                ys = [ival(x) for t2, x in leaves(ent) if t2 == sub]
                add(tag, sum(ww[i] * y for i, y in enumerate(ys[:len(ww)])) * CITIES * 0.5)
    for tag, sub, ww in (('LocalSpecialistYieldChanges', 'iYield', W), ('LocalSpecialistCommerceChanges', 'iCommerce', CW)):
        if isinstance(tg.get(tag), list):
            for _, ent in tg[tag]:
                ys = [ival(x) for t2, x in leaves(ent) if t2 == sub]
                add(tag, sum(ww[i] * y for i, y in enumerate(ys[:len(ww)])) * pop / 4.0 * 0.5)
    py = arr(tg.get('PowerYieldModifiers'))
    add('PowerYieldModifiers', 0.7 * sum(W[i] * x / 100.0 * b for i, x in enumerate(py[:3])))
    add('bProvidesFreshWater', 0.5 * u * (1 if tg.get('bProvidesFreshWater') == '1' else 0))
    add('bPower', 1.0 * u * (1 if tg.get('bPower') == '1' else 0))
    add('iHealRateChange', 0.02 * u * ival(tg.get('iHealRateChange')))
    add('iLocalDynamicDefense', ival(tg.get('iLocalDynamicDefense')) / 100.0 * 2.0 * u)
    return parts


class PropModel(object):
    """value of property changes, per era, from the game's own threshold ladders (CIV4PropertyInfos PropertyBuildings).
    A per-turn source a moves the city's steady state by dV = a / decay (x 0.7 where the property diffuses to plots).
    Its value is the expected change of the ladder's building values, L(V0 + dV) - L(V0), with the city's level V0
    uniform over an operating window: bad properties (ladder value falls) [0, first active rung + 250] and never below 0
    (a city cannot lose more than it has); good properties [0, PROP_WINDOW of the era]."""

    def __init__(self, g, era_of, bval):
        self.g = g
        self.decay, self.diffuse, self.rungs, self.win, self.bad = {}, {}, {}, {}, {}
        self.memo = {}
        for p, tg in g.props.items():
            dec, dif = None, 1.0
            for typ, body in tg.get('PropertyManipulators', []) if isinstance(tg.get('PropertyManipulators'), list) else []:
                dd = dict(x for x in body if isinstance(x[1], str)) if isinstance(body, list) else {}
                if dd.get('PropertySourceType') == 'PROPERTYSOURCE_DECAY' and dd.get('GameObjectType') == 'GAMEOBJECT_CITY':
                    dec = ival(dd.get('iPercent')) / 100.0
                if (typ == 'PropertyPropagator' and dd.get('GameObjectType') == 'GAMEOBJECT_CITY'
                        and dd.get('TargetObjectType') == 'GAMEOBJECT_PLOT'):
                    dif = 0.7
            self.decay[p], self.diffuse[p] = dec, dif
            rungs = []
            for _, pb in tg.get('PropertyBuildings', []) if isinstance(tg.get('PropertyBuildings'), list) else []:
                dd = dict(pb)
                bt = dd.get('BuildingType')
                lo, hi = ival(dd.get('iMinValue')), ival(dd.get('iMaxValue'), 10 ** 9)
                if bt in g.b and lo > -10 ** 6:
                    rungs.append((lo, hi, bt))
            for e in range(13):
                rs = []
                for lo, hi, bt in rungs:
                    if era_of.get(bt, 0) > e:
                        continue
                    rs.append((lo, hi, bt, sum(base_value(g.b[bt]['tags'], e, bval, False).values())))
                self.rungs[(p, e)] = rs
                total = sum(x[3] for x in rs)
                self.bad[(p, e)] = total < 0
                if self.bad[(p, e)]:
                    self.win[(p, e)] = min(x[0] for x in rs) + 250
                else:
                    self.win[(p, e)] = (PROP_WINDOW.get(p) or PROP_WINDOW_DEFAULT)[e]
        # FLAMMABILITY has no ladder and no decay (a standing level read by fire events): one point = 1/3 of the mean
        # crime slope over its window (AI weights -50 / -150 in CIV4PropertyInfos)
        self.slope_flam = {}
        for e in range(13):
            w = self.win.get(('PROPERTY_CRIME', e), 250)
            self.slope_flam[e] = (self.level('PROPERTY_CRIME', e, w) - self.level('PROPERTY_CRIME', e, 0)) / float(w) / 3.0

    def level(self, p, e, V):
        key = (p, e, int(round(V)))
        if key in self.memo:
            return self.memo[key]
        act = dict((bt, val) for lo, hi, bt, val in self.rungs.get((p, e), []) if lo <= V <= hi)
        live = [bt for bt in act if not (set(x for _, x in self.g.b[bt]['tags'].get('ReplacementBuildings', [])
                                             or []) & set(act))]
        r = sum(act[bt] for bt in live)
        self.memo[key] = r
        return r

    def delta(self, p, e, dV):
        if not self.rungs.get((p, e)):
            return 0.0
        w = self.win[(p, e)]
        n = 200                  # fine grid: the ladder is a step function (10 points gave +-20 jumps for 12 crime)
        tot = 0.0
        for i in range(n + 1):
            v0 = w * i / float(n)
            tot += self.level(p, e, max(v0 + dV, 0.0)) - self.level(p, e, v0)
        return tot / (n + 1)

    def value(self, tg, e, pop):
        parts = {}
        if 'space' in gates(tg):
            # every property threshold building is MAPCATEGORY_EARTH only (memory c2c-megacity-engine-facts): crime,
            # disease, pollution, education and tourism levels never act in an orbital / space city
            return parts

        def add(key, x):
            if x:
                parts[key] = parts.get(key, 0.0) + x
        for tag, scope in (('PropertyManipulators', 1.0),):
            pm = tg.get(tag)
            if not isinstance(pm, list):
                continue
            for typ, body in pm:
                if typ != 'PropertySource' or not isinstance(body, list):
                    continue
                dd = dict((a, b) for a, b in body)
                if dd.get('PropertySourceType') != 'PROPERTYSOURCE_CONSTANT':
                    continue
                if any(a in ('RelationType', 'GameObjectType') and b not in ('GAMEOBJECT_CITY',) for a, b in body
                       if isinstance(b, str)):
                    continue                    # acts on plots / units / other objects: left out
                p = dd.get('PropertyType')
                amt = dd.get('iAmountPerTurn')
                if isinstance(amt, list):       # <Mult><AttributeType>ATTRIBUTE_POPULATION</AttributeType><Constant>c
                    lv = dict(leaves(amt))
                    a = ival(lv.get('Constant')) * (pop if 'POPULATION' in (lv.get('AttributeType') or '') else 1)
                else:
                    a = ival(amt)
                dec = self.decay.get(p) or 0.05
                add(tag, self.delta(p, e, a / dec * self.diffuse.get(p, 1.0)) * scope)
        for tag, scope in (('Properties', 1.0), ('PropertiesAllCities', CITIES * 0.7)):
            pr = tg.get(tag)
            if not isinstance(pr, list):
                continue
            for _, body in pr:
                dd = dict(body) if isinstance(body, list) else {}
                if dd.get('PropertyType') == 'PROPERTY_FLAMMABILITY':   # no decay: a standing level
                    add(tag, self.slope_flam[e] * ival(dd.get('iPropertyValue')) * scope)
        return parts


NEG_GOOD = ('iMaintenanceModifier', 'iGlobalMaintenanceModifier', 'iWarWearinessModifier', 'iGlobalWarWearinessModifier',
            'iRevIdxLocal', 'iRevIdxNational', 'iHurryAngerModifier')
SKIP_FINE = ('iCost', 'iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier',
             'iHurryCostModifier', 'iAsset', 'iConquestProb', 'fVisibilityPriority', 'iMaxGlobalInstances',
             'iMaxPlayerInstances', 'iMaxTeamInstances', 'iPrereqPopulation', 'iMinAreaSize', 'iDCMAirbombMission',
             'iPower', 'iMinLatitude', 'iMaxLatitude', 'Flavors', 'iAIWeight', 'iCitiesPrereq', 'iTeamsPrereq',
             'iLevelPrereq', 'iExtraPlayerInstances', 'iObsoleteSafeDistance', 'PrereqAmountBuildings',
             'BonusProductionModifiers')


def fine_benefits(tg, bad_props):
    """component -> amount of every BENEFIT, at the finest level the XML has (array index, keyed entry, property type),
    signed so that larger = better; used only for the DOMINATED test (compare like with like)"""
    out = {}

    def put(k, x):
        if x > 0:
            out[k] = out.get(k, 0) + x
    for tag, v in tg.items():
        if tag in SKIP_FINE or tag in PROP_TAGS:
            continue
        sign = -1 if tag in NEG_GOOD else 1
        if isinstance(v, str):
            if tag.startswith('i') and re.match(r'^-?\d+$', v):
                put(tag, sign * int(v))
            elif tag.startswith('b') and v == '1' and tag not in ('bNukeImmune', 'bNeverCapture', 'bForceOverwrite',
                                                                    'bWater', 'bRiver', 'bFreshWater', 'bPrereqPower',
                                                                    'bAutoBuild', 'bTeamShare', 'bForceNoPrereqScaling'):
                put(tag, 1)
            continue
        if v and all(isinstance(x, str) for _, x in v):
            if all(re.match(r'^-?\d+$', x or '') for _, x in v):
                for i, (_, x) in enumerate(v):
                    put('%s[%d]' % (tag, i), sign * int(x))
            continue
        for _, ent in v:
            if isinstance(ent, str):
                continue
            key = next((x for t2, x in ent if isinstance(x, str) and not re.match(r'^-?\d+$', x)), '?')
            nums = [(t2, x) for t2, x in leaves(ent) if re.match(r'^-?\d+$', x or '')]
            for j, (t2, x) in enumerate(nums):
                put('%s:%s:%d' % (tag, key, j), sign * int(x))
    pm = tg.get('PropertyManipulators')
    for typ, body in pm if isinstance(pm, list) else []:
        if typ == 'PropertySource' and isinstance(body, list):
            dd = dict((a, b) for a, b in body)
            a = dd.get('iAmountPerTurn')
            a = ival(a) if isinstance(a, str) else ival(dict(leaves(a)).get('Constant'))
            p = dd.get('PropertyType')
            put('PM:%s' % p, -a if p in bad_props else a)
    pr = tg.get('Properties')
    for _, body in pr if isinstance(pr, list) else []:
        dd = dict(body) if isinstance(body, list) else {}
        put('PR:%s' % dd.get('PropertyType'), -ival(dd.get('iPropertyValue')))
    return out


# --------------------------------------------------------------------------------------------- classification
def origin_of(g, src):
    if src.startswith('Horizons:'):
        b = src.split(':')[1]
        return 'Horizons-r%02d-%s' % (g.batch_round.get(b, 99), b)
    if src == 'module:FutureBuildings':
        return 'FutureBuildings'
    return 'core'


def ours(origin):
    return origin != 'core'


def tech_reqs(tg):
    ts = []
    if tg.get('PrereqTech') and tg.get('PrereqTech') != 'NONE':
        ts.append(tg['PrereqTech'])
    if isinstance(tg.get('TechTypes'), list):
        ts += [x for _, x in tg['TechTypes'] if isinstance(x, str)]
    return ts


def classify(g, t, tg):
    icost = ival(tg.get('iCost'), -1)
    techs = tech_reqs(tg)
    why = []
    if icost <= 0:
        why.append('no cost')
    if tg.get('bAutoBuild') == '1':
        why.append('auto-built')
    if 'WONDER_OF_NATURE' in t:
        why.append('natural-wonder marker')
    if any(g.techs.get(x, {}).get('disabled') for x in techs) or any(x not in g.techs for x in techs) \
            or 'TECH_DUMMY' in techs:
        why.append('tech disabled / missing')
    if why:
        return 'marker-trophy-unbuildable', why
    if ival(tg.get('iMaxGlobalInstances'), -1) >= 1:
        return 'world wonder', []
    if ival(tg.get('iMaxTeamInstances'), -1) >= 1:
        return 'team project', []
    if ival(tg.get('iMaxPlayerInstances'), -1) >= 1:
        return 'national wonder', []
    return 'ordinary', []


GATE_ITEM = re.compile(r'^(BONUS|TERRAIN|FEATURE|IMPROVEMENT|RELIGION|CIVIC|CORPORATION|HERITAGE|MAPCATEGORY)_')


def gate_items(tg):
    """the specific requirements (bonus, terrain, ... Types and the coast / river / fresh-water flags) of a building"""
    out = set()
    for name, tags in GATE_TAGS:
        for x in tags or ():
            v = tg.get(x)
            if isinstance(v, str):
                if GATE_ITEM.match(v):
                    out.add(v)
                elif v == '1' and x.startswith('b'):
                    out.add(x)
            elif isinstance(v, list):
                out.update(y for k_, y in leaves(v) if GATE_ITEM.match(y))
    cats = [x for _, x in tg.get('MapCategoryTypes', [])] if isinstance(tg.get('MapCategoryTypes'), list) else []
    out.update(c for c in cats if c != 'MAPCATEGORY_EARTH')
    return out


def gates(tg):
    out = []
    cats = [x for _, x in tg.get('MapCategoryTypes', [])] if isinstance(tg.get('MapCategoryTypes'), list) else []
    if cats and 'MAPCATEGORY_EARTH' not in cats:
        out.append('space')
    for name, tags in GATE_TAGS:
        if tags and any(tg.get(x) not in (None, '', '0', 'NONE', []) for x in tags):
            out.append(name)
    return out


# --------------------------------------------------------------------------------------------- main
CTX = {}          # the last run's game, base values and property model (tools/building_raise.py re-values with them)


def value_parts(tg, e, cls):
    """the value parts of a (possibly edited) building entry at era e - the same sum run() makes"""
    wonder = cls in ('world wonder', 'national wonder', 'team project')
    pop = WR.SPACE_POP if 'space' in gates(tg) else P[e]
    parts = base_value(tg, e, CTX['bval0'], wonder)
    for k, v in CTX['pm'].value(tg, e, pop).items():
        parts[k] = parts.get(k, 0.0) + v
    return {k: v for k, v in parts.items() if abs(v) > 1e-9}


def reset_flags(rows):
    for r in rows:
        r['flags'] = []
        for k in ('dominated_by', 'dups', 'pos', 'pct', 'p25', 'p50', 'p95', 'peer_span'):
            r.pop(k, None)


def run(reload=False):
    g = Game(reload)
    info = {}
    for t, r in g.b.items():
        tg = r['tags']
        techs = tech_reqs(tg)
        best = None
        for x in techs:
            tt = g.techs.get(x)
            if tt and (best is None or tt['x'] > g.techs[best]['x']):
                best = x
        e = g.techs[best]['era'] if best else -1
        info[t] = dict(tech=best or '', e=e, x=g.techs[best]['x'] if best else -1)
    era_of = {t: max(i['e'], 0) for t, i in info.items()}
    # pass 1: base values (FreeBuilding needs the free building's value)
    bval0 = {}
    for t, r in g.b.items():
        e = era_of[t]
        bval0[t] = sum(WR.value({n: to_el(n, v) for n, v in r['tags'].items() if n not in PROP_TAGS}, e)[1].values())
    pm = PropModel(g, era_of, bval0)
    CTX.update(g=g, bval0=bval0, pm=pm, era_of=era_of)
    BAD_PROPS_SEEN.update(p for (p, e), bad in pm.bad.items() if bad and e == 8)
    enables = collections.Counter()          # buildings that need this one in the city (construction prerequisites)
    for t, r in g.b.items():
        need = set()
        for tag in ('PrereqInCityBuildings', 'PrereqOrBuildings', 'PrereqAmountBuildings'):
            for x in leaves(r['tags'].get(tag, [])) if isinstance(r['tags'].get(tag), list) else []:
                if x[1] in g.b:
                    need.add(x[1])
        for x in need:
            enables[x] += 1
    bonus_need = collections.Counter()       # manufactured / map bonus -> buildings that need it to be built / to work
    for t, r in g.b.items():
        tg = r['tags']
        need = set()
        if tg.get('Bonus') and tg['Bonus'] != 'NONE':
            need.add(tg['Bonus'])
        for tag in ('PrereqBonuses', 'ConstructCondition'):
            if isinstance(tg.get(tag), list):
                need.update(x for k_, x in leaves(tg[tag]) if x.startswith('BONUS_'))
        for x in need:
            bonus_need[x] += 1
    rows = []
    for t, r in g.b.items():
        tg = r['tags']
        i = info[t]
        e = max(i['e'], 0)
        cls, why = classify(g, t, tg)
        if i['e'] < 0 and cls != 'marker-trophy-unbuildable':
            cls, why = 'marker-trophy-unbuildable', ['no technology']
        wonder = cls in ('world wonder', 'national wonder', 'team project')
        pop = WR.SPACE_POP if 'space' in gates(tg) else P[e]
        parts = base_value(tg, e, bval0, wonder)
        for k, v in pm.value(tg, e, pop).items():
            parts[k] = parts.get(k, 0.0) + v
        parts = {k: v for k, v in parts.items() if abs(v) > 1e-9}
        v = sum(parts.values())
        icost = ival(tg.get('iCost'), -1)
        origin = origin_of(g, r['src'])
        mods = []
        for f in r['force']:
            if f[0] != r['src']:
                mods.append('%s(overwrite)' % f[0].replace('Horizons:', '').replace('module:', ''))
        for m in r['merges']:
            mods.append('%s(merge)' % m[0].replace('Horizons:', '').replace('module:', ''))
        if r['force'] and origin == 'core':
            # a core Type rewritten by a module: origin follows the ORIGINAL definer (load order: core first)
            pass
        cc = arr(tg.get('CommerceChanges'))
        upkeep = -cc[0] if cc and cc[0] < 0 else 0
        unmod = [x for x in UNMODELLED_TAGS if tg.get(x) not in (None, '', '0', 'NONE', [])]
        if t in g.refs:
            unmod.append('named by ' + ', '.join(sorted(set(x.split(':')[0] for x in g.refs[t]))))
        if '_CULTURE_' in t:
            unmod.append('culture-unit building')
        if enables[t] >= 3:
            unmod.append('prerequisite of %d buildings' % enables[t])
        supplied = [x for k_, x in leaves(tg.get('ExtraFreeBonuses', [])) if x.startswith('BONUS_')] \
            if isinstance(tg.get('ExtraFreeBonuses'), list) else []
        if tg.get('FreeBonus', 'NONE') not in ('NONE', ''):
            supplied.append(tg['FreeBonus'])
        nb = sum(bonus_need[x] for x in set(supplied))
        if nb >= 3:
            unmod.append('supplies %s needed by %d buildings' % ('/'.join(sorted(set(supplied)))[:60], nb))
        if cls == 'marker-trophy-unbuildable':
            unmod.append('marker: ' + '/'.join(why))
        # life: columns until ObsoleteTech or the earliest replacement building's tech
        ends = []
        ob = tg.get('ObsoleteTech')
        if ob and ob in g.techs and g.techs[ob]['disabled']:
            ob = None                           # a disabled tech is never researched: the building never goes obsolete
        if ob and ob in g.techs:
            ends.append(g.techs[ob]['x'])
        for _, rb in tg.get('ReplacementBuildings', []) if isinstance(tg.get('ReplacementBuildings'), list) else []:
            if rb in info and info[rb]['x'] >= 0:
                ends.append(info[rb]['x'])
        life = (min(ends) - i['x']) if ends and i['x'] >= 0 else None
        # obsolete on arrival: the ObsoleteTech is the building's own tech or a prerequisite of it (certain), or sits
        # in the same or an earlier tech column (likely: most players know it first)
        doa = ''
        if ob and ob in g.techs and i['tech']:
            if ob == i['tech'] or ob in g.ancestors(i['tech']):
                doa = 'certain'
            elif g.techs[ob]['x'] <= i['x']:
                doa = 'likely'
        cc_col = None
        if i['tech']:
            cc_col = max(g.cost_cols.get(x, -1) for x in tech_reqs(tg) if x in g.techs)
        house = g.house.get(cc_col, None) if cc_col is not None and cc_col >= 0 else None
        if house and cls in CLASS_MULT:
            house *= CLASS_MULT[cls]
        else:
            house = None
        rows.append(dict(type=t, name=g.name(t), origin=origin, src=r['src'], mods=';'.join(mods), cls=cls, e=e,
                         tech=i['tech'], x=i['x'], icost=icost, house=house, upkeep=upkeep, v=v, parts=parts,
                         per1000=(1000.0 * v / icost) if icost > 0 else None, gates=gates(tg), life=life,
                         unmod=unmod, enables=enables[t], doa=doa, xr=any('XR' in f[0] for f in r['force']), tg=tg, flags=[]))
    return g, rows


def on_house_rule(r):
    """iCost within 0.5-2 x the house cost rule (survey/house_cost_rule.txt) of its class and tech column; keeps the
    313 Pepper2000 space buildings costed at 0.1-0.4 x (e.g. Cislunar Labs 528 hammers at column 146) out of the
    baselines"""
    return r['house'] is None or 0.5 <= r['icost'] / float(r['house']) <= 2.0


def peers_baseline(rows):
    """core peers per (class, era): core buildings, not rewritten by our XR batch, not culture-unit buildings, buildable,
    costed by the house rule (on_house_rule);
    clones (same value per 1000 and same cost, e.g. the 18 guilds) count once"""
    base = collections.defaultdict(list)
    for r in rows:
        if r['origin'] == 'core' and not r['xr'] and '_CULTURE_' not in r['type'] and r['cls'] in ('ordinary', 'national wonder', 'world wonder') \
                and r['per1000'] is not None and on_house_rule(r):
            base[(r['cls'], r['e'])].append((round(r['per1000'], 2), r['icost']))
    for k in base:
        base[k] = sorted(x[0] for x in set(base[k]))
    return base


def peer_list(base, cls, e):
    """the era's peers; with fewer than 8, the neighbouring eras are added"""
    vals = list(base.get((cls, e), []))
    span = 0
    while len(vals) < 8 and span < 4:
        span += 1
        vals = []
        for ee in range(e - span, e + span + 1):
            vals += base.get((cls, ee), [])
    return sorted(vals), span


BAD_PROPS_SEEN = set()      # properties whose ladder loses value (filled by run())


def flag(rows):
    base = peers_baseline(rows)
    for r in rows:
        r['pct'] = None
        if r['per1000'] is None or r['cls'] not in ('ordinary', 'national wonder', 'world wonder'):
            if r['unmod']:
                r['flags'].append('UNMODELLED')
            continue
        vals, span = peer_list(base, r['cls'], r['e'])
        r['peer_span'] = span
        r['pct'] = pctl(vals, r['per1000'])
        r['p25'], r['p50'], r['p95'] = q(vals, 0.25), q(vals, 0.5), q(vals, 0.95)
        if '_CULTURE_' in r['type']:          # culture-unit buildings: placed by a unit, judged by nobody here
            r['flags'].append('UNMODELLED')
            continue
        weak = r['per1000'] < r['p25'] or r['v'] <= 0.05 * U[r['e']]
        strong = [x for x in r['unmod'] if not x.startswith('named by')]
        if r['v'] < 0:
            r['flags'].append('NET-NEGATIVE')
        if weak:
            r['flags'].append('UNMODELLED' if r['unmod'] else 'FOR-SHOW')
        elif strong:
            r['flags'].append('UNMODELLED')
        if r['per1000'] > r['p95']:
            r['flags'].append('OVERPOWERED')
        if r.get('doa'):
            r['flags'].append('OBSOLETE-ON-ARRIVAL')
        elif r['life'] is not None and r['life'] < 4:
            r['flags'].append('SHORT-LIVED')
    # DOMINATED: same class, available at the same or an earlier column, no more gates, cost <=, every positive part >=
    by_cls = collections.defaultdict(list)
    for r in rows:
        if r['cls'] in ('ordinary', 'national wonder', 'world wonder') and r['icost'] > 0 and '_CULTURE_' not in r['type']:
            r['pos'] = fine_benefits(r['tg'], BAD_PROPS_SEEN)
            by_cls[r['cls']].append(r)
    for cls, L_ in by_cls.items():
        idx = collections.defaultdict(list)
        for o in L_:
            for k in o['pos']:
                idx[k].append(o)
        for r in L_:
            if not ours(r['origin']) or not r['pos']:
                continue
            top = max(r['pos'], key=lambda k: r['pos'][k])
            req = set(x for _, x in r['tg'].get('PrereqInCityBuildings', []) or []) | \
                set(x for _, x in r['tg'].get('PrereqOrBuildings', []) or [])
            mine_rep = set(x for _, x in r['tg'].get('ReplacementBuildings', []) or [])
            gs = gate_items(r['tg'])
            space = 'space' in r['gates']
            for o in idx[top]:
                if o is r or o['x'] > r['x'] or o['icost'] > r['icost'] or o['x'] < 0:
                    continue
                if o['xr']:
                    continue        # our own replacement targets (batch XR) absorb our buildings by design
                if ('space' in o['gates']) != space or not (gate_items(o['tg']) <= gs):
                    continue
                if o['type'] in mine_rep or r['type'] in set(x for _, x in o['tg'].get('PrereqInCityBuildings', []) or []):
                    continue
                if o['type'] in req:
                    continue
                if all(o['pos'].get(k, 0.0) >= v - 1e-9 for k, v in r['pos'].items()) and o['v'] >= r['v'] - 1e-6 and \
                        (o['v'] > r['v'] + 1e-6 or o['icost'] < r['icost'] or o['x'] < r['x']):
                    r['flags'].append('DOMINATED')
                    r['dominated_by'] = o['type']
                    break
    # NEAR-DUPLICATE among ours: same era + class + requirements, same part keys, every part and the cost within 10 %
    grp = collections.defaultdict(list)
    for r in rows:
        if ours(r['origin']) and r['cls'] in ('ordinary', 'national wonder', 'world wonder') and r['parts'] \
                and '_CULTURE_' not in r['type']:
            # same places too: per-body variants (FutureBuildings7's Luna / Mars / Jupiter ... chains) are not duplicates
            grp[(r['cls'], r['e'], tuple(sorted(r['parts'])), frozenset(gate_items(r['tg'])))].append(r)
    for k, L_ in grp.items():
        for a_i, a in enumerate(L_):
            for b in L_[a_i + 1:]:
                if all(abs(a['parts'][p] - b['parts'][p]) <= 0.10 * max(abs(a['parts'][p]), abs(b['parts'][p]))
                       for p in a['parts']) and abs(a['icost'] - b['icost']) <= 0.10 * max(a['icost'], b['icost']):
                    for x, y in ((a, b), (b, a)):
                        if 'NEAR-DUPLICATE' not in x['flags']:
                            x['flags'].append('NEAR-DUPLICATE')
                        x.setdefault('dups', []).append(y['type'])
    return base


def write(g, rows, base):
    part_cols = sorted(set(k for r in rows for k in r['parts']),
                       key=lambda k: -sum(1 for r in rows if k in r['parts']))
    head = ['type', 'name', 'origin', 'modified_by', 'class', 'era', 'tech', 'tech_col', 'cost', 'icost', 'house_cost',
            'cost_vs_house', 'upkeep', 'value_per_turn', 'value_per_1000h', 'payback_turns', 'pct_vs_core_peers',
            'peer_p25', 'peer_median', 'peer_p95', 'flags', 'gates', 'life_cols', 'obsolete_on_arrival', 'unmodelled', 'related',
            'main_tags'] \
        + ['v_' + c for c in part_cols]
    lines = ['\t'.join(head)]
    for r in sorted(rows, key=lambda r: (r['origin'] == 'core', r['origin'], r['e'], r['type'])):
        main = sorted(r['parts'].items(), key=lambda kv: -abs(kv[1]))[:3]
        related = []
        if r.get('dominated_by'):
            related.append('dominated by ' + r['dominated_by'])
        if r.get('dups'):
            related.append('near-dup of ' + ','.join(r['dups'][:3]))

        def f(x, d=2):
            return '' if x is None else ('%.*f' % (d, x))
        lines.append('\t'.join([
            r['type'], r['name'], r['origin'], r['mods'], r['cls'], ERA_SHORT[r['e']], r['tech'], str(r['x']),
            str(r['icost'] * SNAIL) if r['icost'] > 0 else '', str(r['icost']), str(r['house'] or ''),
            f(r['icost'] / float(r['house']) if r['house'] and r['icost'] > 0 else None),
            str(r['upkeep']), f(r['v']), f(r['per1000']),
            f(1.1 * r['icost'] / r['v'], 0) if r['icost'] > 0 and r['v'] > 0 else '',
            f(r.get('pct'), 0), f(r.get('p25')), f(r.get('p50')), f(r.get('p95')),
            ','.join(r['flags']), ','.join(r['gates']), '' if r['life'] is None else str(r['life']), r.get('doa') or '',
            '; '.join(r['unmod']), '; '.join(related),
            '; '.join('%s %.1f' % kv for kv in main)] + [f(r['parts'].get(c)) if c in r['parts'] else '' for c in part_cols]))
    io.open(os.path.join(OUT, 'building_values.tsv'), 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
    # baseline
    bl = ['class\tera\tcore_n\tp25\tmedian\tp75\tp95\tmedian_value_per_turn']
    for cls in ('ordinary', 'national wonder', 'world wonder'):
        for e in range(13):
            vals = base.get((cls, e), [])
            vpt = sorted(r['v'] for r in rows if r['origin'] == 'core' and not r['xr'] and r['cls'] == cls and r['e'] == e
                         and r['per1000'] is not None)
            if vals:
                bl.append('%s\t%s\t%d\t%.2f\t%.2f\t%.2f\t%.2f\t%.2f' % (cls, ERA_SHORT[e], len(vals), q(vals, .25),
                                                                        q(vals, .5), q(vals, .75), q(vals, .95), q(vpt, .5)))
    io.open(os.path.join(OUT, 'core_baseline.tsv'), 'w', encoding='utf-8', newline='\n').write('\n'.join(bl) + '\n')
    return part_cols


if __name__ == '__main__':
    g, rows = run('--reload' in sys.argv)
    base = flag(rows)
    write(g, rows, base)
    if os.path.isfile(os.path.join(HERE, 'report.py')):
        import report
        report.main(g, rows, base)
