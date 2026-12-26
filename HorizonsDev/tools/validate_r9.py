# -*- coding: utf-8 -*-
"""Round 9 "Firmament" validator: the pack's validator with everything round 8 taught it, plus the round-9 rules.

    python validate_r9.py HZ\\staging\\<B> [HZ\\staging\\<B2> ...]
    python validate_r9.py --rules          the rule table (id, level, rule, guide section)
    python validate_r9.py --rules-md       rewrite VALIDATOR_R9.md from the table

Last line: "ERRORS: n  WARNINGS: m"; exit code 1 on any ERROR.

How: tools\\validate_r8.py (which patches tools\\hz_validate.py, hz_validate_r7.py and runs hz_validate_r8.py) is
imported read-only and run in this process; nothing under HZ\\tools is changed. On top of it:
  * the judging base is the INSTALLED game with the Horizons module (rounds 1-8): hz_refs_r9_installed.json, built by
    build_refs_r9.py (VALIDATOR_R9.md "Judging base" has the proof);
  * a filter for the live validator's false alarms on round-9 files (each case explained in Report9._keep);
  * the round-9 rules (R9-..., table RULES below, each with its guide section).
Proof-only switches: HZ_STAGING (another staging root for the names index and "other batches"), HZ_R9_DIR.
"""
import collections
import glob
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ['HZ_EXCLUDE'] = ''           # base A: the installed game WITH the Horizons module (see VALIDATOR_R9.md)
import hz_r9  # noqa: E402

TOOLS = os.path.join(hz_r9.HZ, 'tools')
if TOOLS not in sys.path:
    sys.path.insert(1, TOOLS)
import hz_r7  # noqa: E402
hz_r9.patch_cost_view(hz_r7)
import validate_r8 as V8  # noqa: E402   (patches the live validator; read-only import)
from lxml import etree  # noqa: E402

HV, V7, R8M = V8.HV, V8.V7, V8.R8
REFS = os.path.join(HERE, 'hz_refs_r9_installed.json')

# ============================================================================ the rule table
E, W, RV, I = 'ERROR', 'WARN', 'REVIEW', 'INFO'
RULES = collections.OrderedDict()


def rule(rid, level, section, text):
    RULES[rid] = (level, section, text)


rule('R9-BASE', I, 'brief B1', 'judged against the INSTALLED game with the Horizons module (rounds 1-8; '
     'hz_refs_r9_installed.json) plus every staged batch; a round-9 Type that is live is "Type already exists in the mod"')
# files and scope
rule('R9-F1', E, '7', 'files Horizons_<B>_CIV4<Kind>.xml of the folder\'s own batch: module files under Modules\\Horizons\\, '
     'texts under XML\\GameText\\Modules\\Horizons\\')
rule('R9-F2', E, 'DECISIONS 1, 6.3, 6.8', 'only buildings (all batches), trade goods (BI), resources / improvements / '
     'builds / their art defines (BR); no technologies, events, units, promotions, civics, Python')
rule('R9-F3', E, 'DECISIONS 1, 6.8', 'no merge entries (zDepend_) except BR\'s worker builds: UnitInfo of the three space '
     'workers with only Type, Builds (and FormationType restated, as batch OT)')
rule('R9-F4', E, '3', 'no batch refers to another round-9 batch\'s new Types')
rule('R9-F5', W, '7', '_work\\gen_<b>.py, _work\\verify_<b>.py and notes_<B>.md exist')
rule('R9-F6', E, 'DECISIONS 1, 24; tools R9_TOOLS', 'the support batches: BA (the round\'s Python) holds only its '
     'event trigger(s), events, texts, its registered Python files and its staged core-patch script; BK (generated '
     'guide) only concept pages, hints, texts and great-person merge entries of UnitInfo; neither holds a building, '
     'resource or any other Type; the content rules do not apply to them')
# map
rule('R9-M1', E, '2, 6.7, 6.9', 'MapCategoryTypes exactly CISLUNAR + SOLAR_SYSTEM; one of them alone only in BZ, BR and '
     'wonders with a terrain / feature gate')
rule('R9-M2', E, '2', 'never EARTH, LUNAR, MARTIAN, VENUSIAN, TITANIC, JOVIAN or any other category')
rule('R9-M3', W, '2, 6.7', 'terrain / feature gates (PrereqOrTerrain, PrereqAndTerrain, PrereqOrFeature) outside BZ, BR and '
     'wonders')
# technology, cost, shape
rule('R9-K1', E, '2, 4', 'PrereqTech is a live late technology (Nanotech, Transhuman, Stellar: SLOTS_R9 / TECH_DEPTH_R9)')
rule('R9-C1', E, '5', 'iCost = cost table at the technology\'s cost_col (rule_REG / rule_NW / rule_WW of '
     'cost_levels_r8.tsv; cost_col from SLOTS_R9 / TECH_DEPTH_R9), never the live column')
rule('R9-C2', W, '5', 'a World Wonder above rule_WW must be a megastructure: at most 1.5 x rule_WW and ending in 55 '
     '(ERROR if not; that it is a megastructure is by review)')
rule('R9-S1', E, '5', '<iHurryCostModifier>10000')
rule('R9-S2', E, '5', 'ordinary building: cost ratings size / count / materials / complexity 1, <iConquestProb>66')
rule('R9-S3', E, '5', 'National Wonder: <iMaxPlayerInstances>1, <bNeverCapture>1, count and materials ratings 0')
rule('R9-S4', E, '5', 'World Wonder: <iMaxGlobalInstances>1, <iConquestProb>100, <iAsset>20, <MovieDefineTag>')
rule('R9-S5', E, '5', '<Strategy>, <Flavors>, <Advisor> present')
rule('R9-S6', E, '5', 'no <iPrereqPopulation>: a big-city requirement is the one-time ConstructCondition Greater '
     'ATTRIBUTE_POPULATION')
rule('R9-S7', E, '3, 4, 6.9', 'class per batch: slot batches ordinary or National Wonder, BX / BY / BQ World Wonders only, '
     'BR ordinary')
# effects
rule('R9-E1', E, '5', 'flat commerce (CommerceChanges + YieldChanges commerce + TechCommerceChanges, positive parts) up '
     'to 40 / 60 / 90 by era; NW x2, WW x4')
rule('R9-E2', E, '5', 'flat production (YieldChanges production + TechYieldChanges production) up to 10 / 15 / 25; NW x2, '
     'WW x4')
rule('R9-E3', E, '5', 'happiness + health together (iHappiness, iHealth, area, global, bonus and tech changes; positive '
     'parts) up to 4 / 5 / 5; NW x2, WW x4')
rule('R9-E4', E, '5', 'specialist slots (SpecialistCounts) up to 2; NW x2, WW x4')
rule('R9-E5', W, '5', 'property sources about 10 to 35 a turn (WARN above 35; NW x2, WW x4) - as live buildings of the era '
     'is by review')
rule('R9-E6', E, '5, 6.3, 6.4, 6.6', 'percent modifiers: ordinary at most ONE of at most 3 (BG charter and last step 5; '
     'BI BonusProductionModifiers 5); NW at most 8; WW at most 15 in its city, 3 across the empire; no empire-wide '
     'modifier on an ordinary building')
rule('R9-E16', W, '5', 'percent modifiers that multiply no output (anarchy, war weariness, hurry anger, nuke, air, '
     'unit upgrade price, occupation, capture resistance): WARN above 3 / 8 / 15 - by review whether they count as "the '
     'like" of section 5')
rule('R9-E7', E, '5', 'iMaintenanceModifier no lower than -5 / -10 / -15 (ordinary / NW / WW)')
rule('R9-E8', E, '5, 6.6, 6.8', 'food: none (flat, percent, per citizen, plot yields, food kept, growth rate) except BH (flat, '
     'at most 15 a building, 120 the batch), the Granary charter line (120 the line), BR buildings (10 each)')
rule('R9-E9', E, '5, 6.6, 6.9', 'per-citizen effects (YieldPerPopChanges, CommercePerPopChanges, '
     'iHappinessPercentPerPopulation, iHealthPercentPerPopulation): none, except BG (charter one of at most 25, last step '
     'one of at most 25, Granary charter none), BH (two buildings happiness 2, two health 2), each wonder batch two World '
     'Wonders with one per-citizen commerce of at most 50')
rule('R9-E10', E, '5', 'forbidden: free technologies, free units (PropertySpawnUnit), golden ages, population gifts '
     '(iPopulationChange, iGlobalPopulationChange), work radius, VictoryThresholds / VictoryPrereq, any destiny station '
     'or Great-Filters building named')
rule('R9-E11', E, '5, 6.4, 6.6', 'trade routes: at most +1; only in BE (at most 8 buildings), the Free Port charter line '
     '(one building) and World Wonders; no iCoastalTradeRoutes / iGlobalTradeRoutes outside World Wonders')
rule('R9-E12', W, '5', 'free specialists (FreeSpecialistCounts, iFreeSpecialist, area / global) work without a citizen: '
     'a population gift in effect - by review')
rule('R9-E13', W, '5', 'yields on plots, bonuses or specialists (TerrainYieldChanges, PlotYieldChanges, BonusYieldChanges, '
     'SpecialistYieldChanges ...): scale with the city, not covered by the flat caps - by review')
rule('R9-E14', E, '6.5', 'no religious buildings (ReligionType, PrereqReligion, StateReligion, HolyCity, '
     'GlobalReligionCommerce, ReligionChanges ...)')
rule('R9-P1', E, 'DECISIONS 22', 'flammability only in the one-time form (Properties / iPropertyValue, as live '
     'buildings give it), never as a per-turn source (a PropertyManipulators PropertySource on PROPERTY_FLAMMABILITY: '
     'flammability has no decay, a per-turn source reaches every fire threshold within turns); crime, disease, '
     'education, tourism and pollution keep their per-turn sources')
rule('R9-GB1', E, 'DECISIONS 12', 'GlobalBuildingExtraCommerces on a National or World Wonder: at most 5 commerce per '
     'copy of the partner building, at most four such wonders per batch (inside these limits no warning)')
rule('R9-GB2', W, 'DECISIONS 12, 25', 'GlobalBuildingExtraCommerces: the partner building is one of the wonder\'s own '
     'batch or a live building an orbital city can build (orbital_buildings_now_r9.tsv); one of ANOTHER round-9 batch is '
     'an R9-GB1 error')
rule('R9-K2', W, 'DECISIONS 21', 'iMilitaryProductionModifier reaches only units with the military-production flag - of '
     'the space units four infantry kinds, no warship: a building that promises faster ships uses UnitCombatProdModifiers '
     'for the ship unit combats (BX\'s Fusion Drive Proving Ground, BY\'s Medusa); keep it only if the building means '
     'infantry')
rule('R9-E15', RV, '5', 'the deciding test:the round as a whole adds at most half of what the live late buildings of an '
     'orbital city add in research, gold and production, about as much in culture, happiness and health, at most 15 '
     'citizens to the food ceiling (slots_check_r9.py section 5 prints both sums, as live_sums_r9.py, and the ratios)')
# slots
rule('R9-L1', E, '4', 'slot plan: one building per slot of the batch; a deviation is a slot move - legal (WARN) if the '
     'same era and within three cost columns, at most six per batch; any other deviation, an empty slot, or a building '
     'on a technology without a slot is an ERROR')
rule('R9-L2', RV, '4', 'the subject honestly follows from the technology and the batch\'s theme; nothing repeats '
     'orbital_now; every slot move is listed in notes_<B>.md with its reason')
rule('R9-L3', E, '4, 6.6', 'National Wonders: 5 per slot batch, at least one per era; BG none')
# batches
rule('R9-BS1', E, '6.1', 'BS / BL: great-people points at most 3 a building; at most six buildings per batch with a '
     'great-people rate (points or modifier)')
rule('R9-BS2', RV, '6.1', 'BS / BL: a third of the batch does something besides research')
rule('R9-BM1', E, '6.2', 'BM: free experience (UnitCombatFreeExperiences, DomainFreeExperiences, iExperience, '
     'iGlobalExperience) at most 3 a building, at most eight such buildings; free experience outside BM, BG\'s Bastion '
     'line and wonders: WARN')
rule('R9-BM2', W, '6.2', 'BM: the Preparedness property on at most six buildings and only if batch YP\'s notes say it '
     'acts in space cities (by review)')
rule('R9-BI1', E, '6.3', 'BI: at most eight new trade goods BONUS_HZ_<NAME>, manufactured (no map placement, OP\'s shape)')
rule('R9-BI2', E, '6.3', 'BI: each new good made (ExtraFreeBonuses) by one or two buildings of the batch')
rule('R9-BI3', E, '6.3', 'BI: each new good used by at least two other buildings of the batch (PrereqBonuses / Bonus, '
     'BonusHappinessChanges, BonusHealthChanges, BonusProductionModifiers of at most 5)')
rule('R9-BI4', E, '6.3', 'BI: at least ten buildings make a LIVE resource')
rule('R9-BE1', W, '6.4', 'BE: a trade-route building says in its Strategy text that routes pay only in a city joined by '
     'trajectory routes')
rule('R9-BC1', E, '6.5', 'BC: great-people points at most 3 a building (National Wonder 6), at most ten buildings with '
     'great-people points')
rule('R9-G1', E, '6.6', 'BG: the eight charter Types exist, ordinary, both orbital categories, on Nanotech technologies '
     '(WARN beyond middle Nanotech, cost_col over 104)')
rule('R9-G2', E, '6.6 (DECISIONS 10)', 'BG: no <PrereqNotInCityBuildings> anywhere in the batch - charters are not '
     'exclusive')
rule('R9-G3', E, '6.6', 'BG: a charter needs BUILDING_HZ_BERNAL_SPHERE in the city and the one-time gate of more than 30 '
     'citizens')
rule('R9-G4', E, '6.6', 'BG: four steps per charter, each needing the charter and the step before it; one-time gates of '
     'more than 40, 90, 160, 240; step 1 Nanotech, step 2 Transhuman, step 4 Stellar')
rule('R9-G5', W, '6.6', 'BG: the eight charters carry comparable Flavors weight (largest sum at most 1.5 x smallest)')
rule('R9-G6', RV, '6.6', 'BG: comparable worth; each charter\'s per-citizen effect is of its own output; texts tell a civic '
     'act (who asked, what part of the habitat\'s life it set apart)')
rule('R9-Z1', E, '6.7', 'BZ: every building belongs to one line: near-Earth (CISLUNAR alone), sunward (SOLAR_SYSTEM + '
     'PrereqOrTerrain TERRAIN_INNER_SOLAR_SYSTEM), belt and giants (TERRAIN_OUTER_SOLAR_SYSTEM), far dark '
     '(TERRAIN_TRANSNEPTUNIAN_SPACE); a feature gate (ASTEROIDS, PLANETARY_RING, OORT_CLOUD, SEDNOID, SMALL_MOON) may '
     'replace the terrain gate on at most eight buildings')
rule('R9-Z2', W, '6.7', 'BZ: line sizes 10 / 8 / 8 / 6; a feature-gated building counts with the line of its place '
     '(ASTEROIDS, PLANETARY_RING, SMALL_MOON: belt and giants; OORT_CLOUD, SEDNOID: far dark)')
rule('R9-R1', E, '6.8', 'BR resources: Type BONUS_HZ_<NAME>, Description / Civilopedia / ArtDefineTag by the naming rule, '
     'TechReveal and TechCityTrade a late technology')
rule('R9-R2', E, '6.8; ENGINE_FACTS_R7_BONUS T1-T7', 'BR resources: a terrain rule on space terrains only (ORBIT, '
     'CISLUNAR_SPACE, INNER / OUTER_SOLAR_SYSTEM, TRANSNEPTUNIAN_SPACE), a live class, iPlacementOrder 0..15, '
     'iConstAppearance above 0, no bNormalize, no MAPCATEGORY_EARTH')
rule('R9-R3', E, '6.8', 'BR resources: plot food change at most 1; health / happiness at most 1 (T11)')
rule('R9-R4', E, '6.8; ENGINE_FACTS_R7_BONUS T4; DECISIONS 11 Q-A', 'BR resources: a bonus art define in the '
     'batch\'s *_CIV4ArtDefines_Bonus.xml (a missing one crashes the game at start); FontButtonIndex an own glyph of '
     'font row 13 (-100 ... -76) or a shared live glyph (0 ... 249)')
rule('R9-R5', E, '6.8', 'BR buildings: each needs one of the batch\'s resources in the vicinity; one building per resource')
rule('R9-R6', E, '6.8, ROUND3_GUIDE (batch OT)', 'BR improvements IMPROVEMENT_HZ_ / builds BUILD_HZ_: every build makes a '
     'new improvement, every new improvement has a build, and the space workers get every build')
rule('R9-R8', E, '6.8; DECISIONS 11 Q-F', 'BR improvements: food 0 to 2 (on the plain plot and on each resource)')
rule('R9-R7', RV, '6.8; DECISIONS 11 Q-B, Q-D', 'the yield parity rule (never below the best live improvement of the '
     'terrain, at most 25 percent above); BR: an improvement does not beat the habitat chain for the AI\'s workers unless meant; '
     'prospectors_BR.md specifies the placement in a running game')
rule('R9-W1', E, '6.9', 'BX / BY / BQ: every building is a World Wonder of the batch\'s era')
rule('R9-W2', E, '6.9', 'one wonder per technology at most (within the batch; across staged wonder batches WARN)')
rule('R9-W3', W, '6.9', 'wonder count 16 / 18 / 21 (one or two over is fine)')
rule('R9-W4', W, '6.9', 'prefer technologies whose orb_wonders (TECH_DEPTH_R9) is 0')
rule('R9-W5', RV, '6.9', 'two thirds things a habitat builds, one third institutions; real proposals first')
rule('R9-W6', W, '6.9, 6.7', 'a wonder\'s terrain / feature gate is one of 6.7\'s (INNER / OUTER_SOLAR_SYSTEM, '
     'TRANSNEPTUNIAN_SPACE; ASTEROIDS, PLANETARY_RING, OORT_CLOUD, SEDNOID, SMALL_MOON); others (planet terrains) are '
     'checked for reach by review')
rule('R9-T1', E, '5', 'texts present: name, pedia and Strategy for every building; name and pedia for every resource, '
     'improvement and build')
rule('R9-T2', E, '5; AGENT_RULES 11', 'ASCII-only texts: no percent sign, no <, >, &, no long dashes, curly quotes or '
     'ellipsis characters (accented letters as numeric entities are fine)')
rule('R9-T3', W, '5', 'pedia 60 to 160 words (90-160 for a real proposal, 60-110 extrapolated)')
rule('R9-T4', W, '5', 'Strategy one or two sentences')
rule('R9-T5', RV, '5; AGENT_RULES 9-10', 'true history with sources in notes; sober hard science fiction; no living '
     'organisation, company or private person as a name')
rule('R9-A1', E, '7; ROUND8_GUIDE 14', 'art_<B>.tsv exists with header id kind subject brief')
rule('R9-A2', E, '5, 7, 6.8', 'an icon row for every building and new resource, a splash row for every World Wonder, '
     'glyph and model rows for every BR resource')
rule('R9-A3', W, 'ROUND8_GUIDE 14', 'art rows: id hz_<name>, a known kind, no row nothing points at')
rule('R9-N1', E, 'DECISIONS 4', 'a display name differs from every name of the pack (rounds 1-8), of the fixed charters and '
     'of the other round-9 batches (the mod\'s own names: the live validator\'s "English name ... already used")')


class Out(object):
    def __init__(self, rep):
        self.rep = rep

    def __call__(self, rid, f, t, msg, level=None):
        lvl, sec, _ = RULES[rid]
        level = level or lvl
        line = '%s %s (guide %s)' % (rid, msg, sec)
        if level == E:
            self.rep.err(f, t, line)
        else:
            self.rep.warn(f, t, line)


# ============================================================================ helpers
_orb_types = []


def hz_r9_orbital_types():
    """Types of orbital_buildings_now_r9.tsv (live buildings an orbital city can build today)"""
    if not _orb_types:
        out = set()
        if os.path.isfile(hz_r9.ORB_NOW):
            for line in io.open(hz_r9.ORB_NOW, encoding='utf-8-sig'):
                out.add(line.split('\t', 1)[0].strip())
        _orb_types.append(out)
    return _orb_types[0]
def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def kids(el):
    return [c for c in el if ln(c) is not None]


def txt(el):
    return (el.text or '').strip() if el is not None else None


def ival(el, d=None):
    try:
        return int(txt(el))
    except (TypeError, ValueError):
        return d


def leaf_ints(el):
    out = []
    if el is None:
        return out
    for c in el.iter():
        if ln(c) is None or len(kids(c)):
            continue
        try:
            out.append(int(txt(c)))
        except (TypeError, ValueError):
            pass
    return out


def seq(el, leaf):
    """ints of the direct children named leaf, in order (YieldChanges/iYield, CommerceChanges/iCommerce)"""
    if el is None:
        return []
    out = []
    for c in kids(el):
        if ln(c) == leaf:
            try:
                out.append(int(txt(c)))
            except (TypeError, ValueError):
                out.append(0)
    return out


def child(el, name):
    if el is None:
        return None
    for c in el:
        if ln(c) == name:
            return c
    return None


def idents(el):
    return [txt(c) for c in el.iter() if ln(c) is not None and not len(kids(c)) and txt(c) and HV.IDENT.match(txt(c))]


def list_values(el, leaf=None):
    if el is None:
        return []
    return [txt(c) for c in el.iter() if ln(c) is not None and not len(kids(c)) and txt(c) and (leaf is None or ln(c) == leaf)]


def pop_gates(tags):
    """Constants of every Greater(ATTRIBUTE_POPULATION, N) under ConstructCondition"""
    cc = tags.get('ConstructCondition')
    out = []
    if cc is None:
        return out
    for g in cc.iter():
        if ln(g) not in ('Greater', 'GreaterOrEqual'):
            continue
        sub = dict((ln(c), c) for c in kids(g))
        if txt(sub.get('AttributeType')) == 'ATTRIBUTE_POPULATION' and ival(sub.get('Constant')) is not None:
            out.append((ln(g), ival(sub.get('Constant'))))
    return out


def cats_of(tags):
    return [txt(c) for c in kids(tags['MapCategoryTypes'])] if 'MapCategoryTypes' in tags else []


def terrain_gates(tags):
    out = []
    for blk in ('PrereqOrTerrain', 'PrereqAndTerrain'):
        if blk in tags:
            out += [v for v in list_values(tags[blk], 'TerrainType')]
    return out


def feature_gates(tags):
    return list_values(tags.get('PrereqOrFeature'), 'FeatureType') if 'PrereqOrFeature' in tags else []


def bclass(tags):
    if txt(tags.get('iMaxGlobalInstances')) == '1':
        return 'WW'
    if txt(tags.get('iMaxPlayerInstances')) == '1':
        return 'NW'
    return 'REG'


CAPS = {  # era -> (commerce, production, happy+health, specialists)
    'Nanotech': (40, 10, 4, 2), 'Transhuman': (60, 15, 5, 2), 'Stellar': (90, 25, 5, 2)}
MULT = {'REG': 1, 'NW': 2, 'WW': 4}
ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
SPACE_TERRAINS = ('TERRAIN_ORBIT', 'TERRAIN_CISLUNAR_SPACE', 'TERRAIN_INNER_SOLAR_SYSTEM', 'TERRAIN_OUTER_SOLAR_SYSTEM',
                  'TERRAIN_TRANSNEPTUNIAN_SPACE')
BZ_TERRAIN = collections.OrderedDict([('TERRAIN_INNER_SOLAR_SYSTEM', 'sunward'), ('TERRAIN_OUTER_SOLAR_SYSTEM', 'belt'),
                                      ('TERRAIN_TRANSNEPTUNIAN_SPACE', 'far')])
BZ_SIZES = collections.OrderedDict([('near', 10), ('sunward', 8), ('belt', 8), ('far', 6)])
BZ_FEATURES = ('FEATURE_ASTEROIDS', 'FEATURE_PLANETARY_RING', 'FEATURE_OORT_CLOUD', 'FEATURE_SEDNOID',
               'FEATURE_SMALL_MOON')
# R9-Z2 (2026-11-16): the line a feature-gated BZ building counts with
BZ_FEATURE_LINE = {'FEATURE_ASTEROIDS': 'belt', 'FEATURE_PLANETARY_RING': 'belt', 'FEATURE_SMALL_MOON': 'belt',
                   'FEATURE_OORT_CLOUD': 'far', 'FEATURE_SEDNOID': 'far'}
SPACE_WORKERS = ('UNIT_SOLARSAIL_WORKER', 'UNIT_MAGSAIL_WORKER', 'UNIT_NANOWORKER')
# percent modifiers (section 5): scalar tags and list tags; "global" = across the empire
PCT_LOCAL_SCALAR = ('iGreatPeopleRateModifier', 'iMilitaryProductionModifier', 'iSpaceProductionModifier',
                    'iTradeRouteModifier', 'iForeignTradeRouteModifier', 'iGreatGeneralRateModifier',
                    'iDomesticGreatGeneralRateModifier', 'iWorkerSpeedModifier')
PCT_LOCAL_LIST = ('CommerceModifiers', 'DomainProductionModifiers', 'UnitCombatProdModifiers', 'UnitProductionModifiers',
                  'BuildingProductionModifiers', 'BonusProductionModifiers', 'BonusYieldModifiers',
                  'BonusCommercePercentChanges', 'TechCommerceModifiers', 'PowerYieldModifiers')
# percent modifiers that multiply no output (stability, defence, prices): WARN above the class cap (R9-E16)
PCT_OTHER = ('iAnarchyModifier', 'iWarWearinessModifier', 'iEnemyWarWearinessModifier', 'iHurryAngerModifier',
             'iNukeModifier', 'iAirModifier', 'iUnitUpgradePriceModifier', 'iOccupationTimeModifier',
             'iNationalCaptureResistanceModifier', 'iGlobalWarWearinessModifier')
PCT_GLOBAL_SCALAR = ('iGlobalGreatPeopleRateModifier', 'iGlobalSpaceProductionModifier', 'iGlobalHurryModifier',
                     'iGlobalMaintenanceModifier')
PCT_GLOBAL_LIST = ('GlobalCommerceModifiers', 'GlobalBuildingProductionModifiers', 'GlobalBuildingCostModifiers')
# yield lists whose first value is food: (tag, the element holding the iYield list)
FOOD_YIELD_BLOCKS = ('YieldChanges', 'YieldModifiers', 'YieldPerPopChanges', 'GlobalYieldModifiers', 'PlotYieldChanges',
                     'RiverPlotYieldChanges', 'GlobalSeaPlotYieldChanges', 'SeaPlotYieldChanges', 'TerrainYieldChanges',
                     'BonusYieldChanges', 'BonusYieldModifiers', 'TechYieldChanges', 'VicinityBonusYieldChanges',
                     'SpecialistYieldChanges', 'LocalSpecialistYieldChanges', 'PowerYieldModifiers')
PLOT_YIELDS = ('PlotYieldChanges', 'RiverPlotYieldChanges', 'GlobalSeaPlotYieldChanges', 'SeaPlotYieldChanges',
               'TerrainYieldChanges', 'BonusYieldChanges', 'VicinityBonusYieldChanges', 'SpecialistYieldChanges',
               'LocalSpecialistYieldChanges', 'SpecialistCommerceChanges', 'LocalSpecialistCommerceChanges',
               'SpecialistExtraCommerces', 'GlobalBuildingExtraCommerces')
RELIGIOUS = ('ReligionType', 'PrereqReligion', 'StateReligion', 'bNeedStateReligionInCity', 'HolyCity', 'bNoHolyCity',
             'GlobalReligionCommerce', 'ReligionChanges', 'StateReligionCommerces', 'iStateReligionHappiness')
PER_POP = ('YieldPerPopChanges', 'CommercePerPopChanges', 'iHappinessPercentPerPopulation', 'iHealthPercentPerPopulation')
BAD_CHARS = {u'–': 'en dash', u'—': 'em dash', u'‘': 'curly quote', u'’': 'curly quote',
             u'“': 'curly quote', u'”': 'curly quote', u'…': 'ellipsis character', u' ': 'no-break space'}


def stations():
    out = set(V8.hz_r8.STATIONS) | set(['BUILDING_HZ_SWARM_FOUNDRY', 'BUILDING_HZ_FILTERS_VIGIL',
                                        'BUILDING_HZ_FILTERS_ACCEPTED', 'BUILDING_HZ_FILTERS_DECLINED'])
    return out


# ============================================================================ 1. the judging base
_orig_hv_load_refs = V8._orig_load_refs


def load_refs_installed():
    """HV.load_refs over hz_refs_r9_installed.json (the installed game, rounds 1-8 included)"""
    import json
    if not os.path.exists(REFS):
        raise SystemExit('%s is missing: run python build_refs_r9.py (about 15 s)' % REFS)
    R = json.load(io.open(REFS, encoding='utf-8'))
    ap = os.path.join(TOOLS, 'art_catalog.json')
    R['art'] = set(json.load(io.open(ap, encoding='utf-8')).keys()) if os.path.exists(ap) else set()
    R['types'] = set(R['types'])
    R['text_keys'] = set(R['text_keys'])
    R['names'] = set(R['names'])
    R['cost_base'] = dict((int(k), v) for k, v in R['cost_base'].items())
    for k in R['kinds']:
        R['kinds'][k]['values'] = set(R['kinds'][k]['values'])
    V7.prepare(R)
    hzmod = os.path.join(hz_r9.MOD, 'Assets', 'Modules', 'Horizons')
    try:
        newest = max(os.path.getmtime(p) for p in glob.glob(os.path.join(hzmod, '*.xml')))
        if newest > os.path.getmtime(REFS):
            RUN['notes'].append('the installed Horizons module is newer than hz_refs_r9_installed.json: run '
                                'python build_refs_r9.py')
    except (OSError, ValueError):
        pass
    return R


V8._orig_load_refs = load_refs_installed
RUN = {'notes': [], 'batches': []}


# ============================================================================ 2. false alarms of the live validator on round-9 files
def batch_of_file(path):
    m = re.match(r'^(?:zDepend_)?Horizons_([A-Z]{2})_', os.path.basename(path or ''), re.I)
    return m.group(1).upper() if m else None


def is_r9(path):
    return batch_of_file(path) in hz_r9.BATCHES


class Report9(V8.Report8):
    def _keep(self, level, f, entry, msg):
        k = super(Report9, self)._keep(level, f, entry, msg)
        if k is None or not is_r9(f):
            return k
        level, msg = k
        b = batch_of_file(f)
        t = entry or ''
        # BR's resources are MAP resources: the manufactured-bonus rules of the live check_bonus do not apply (R9-R1..R4)
        if b == 'BR' and t.startswith('BONUS_') and (msg.endswith('manufactured bonuses must not have any') or
                                                     msg.startswith('TechReveal and TechCityTrade differ')):
            return None
        # art that is painted after round 8 closes (DECISIONS 9): models and buttons are requested in art_<B>.tsv
        # (R9-A2); a missing file under the pack's art folders is a reminder, not an error, until then
        m = re.match(r'^art file not found for <[^>]*>: (.*)$', msg)
        if m and '/horizons/' in m.group(1).replace('\\', '/').lower():
            return 'WARN', msg + ' (painted after round 8 closes; requested in art_%s.tsv - R9-A2)' % b
        # one text named by two entries is one name (an improvement and its build)
        m = re.match(r'^English name "(.*)" is also used by (\S+) in staging$', msg)
        if m:
            dk = V8.RUN.get('desc_key', {})
            if dk.get(t) and dk.get(t) == dk.get(m.group(2)):
                return None
        # ART_DEF_MOVIE_HZ_<NAME>_<BATCH> when the plain define is taken (art\build_art.py movie_define, round 8)
        m = re.match(r'^MovieDefineTag must be (ART_DEF_MOVIE_\w+)$', msg)
        if m and V8.RUN.get('movie_tag', {}).get(t) == m.group(1) + '_' + b and \
                R8M.movie_suffix_ok(V8.RUN['movie_tag'][t], b):
            return None
        # the round-9 rules check the cost of every building (R9-C1); the live Earth-only check cannot apply
        return level, msg


HV.Report = Report9


# ============================================================================ 3. the round-9 checks
_prev_check_all = V7.check_all


def check_all(ctx):
    res = _prev_check_all(ctx)
    try:
        R9(ctx).run()
    except Exception:
        import traceback
        ctx.rep.err('validate_r9.py', '', 'TOOL FAULT in the round-9 checks (report to the tools agent): %s'
                    % traceback.format_exc().replace('\n', ' | '))
    return res


V7.check_all = check_all


class Batch(object):
    def __init__(self, code, root):
        self.code, self.root = code, root
        self.kind, self.title, self.size, self.era = hz_r9.BATCHES[code]
        self.files = []
        self.entries = collections.defaultdict(list)      # kind -> [info]


class R9(object):
    def __init__(self, ctx):
        self.ctx = ctx
        self.R = ctx.R
        self.rep = ctx.rep
        self.o = Out(ctx.rep)
        self.st = ctx.staged_text
        self.slots = hz_r9.load_slots()
        self.depth = hz_r9.load_depth()
        self.cost = hz_r9.load_cost_levels()
        self.batches = []
        self.support = []
        for r in ctx.roots:
            b = os.path.basename(os.path.normpath(os.path.abspath(r)))
            if b in hz_r9.BATCHES:
                self.batches.append(self.collect(b, r))
            elif b in getattr(hz_r9, 'SUPPORT_BATCHES', {}):
                self.support.append((b, r))
        RUN['batches'] = [x.code for x in self.batches] + [b + ' (' + hz_r9.SUPPORT_BATCHES[b][0] + ')' for b, r in self.support]

    def support_rules(self):
        """R9-F6: what a support batch (BA, BK) may hold."""
        for b, root in self.support:
            kind, title, allowed, pyfiles = hz_r9.SUPPORT_BATCHES[b]
            parser = etree.XMLParser(remove_comments=True, recover=True, huge_tree=True)
            for base, dirs, fs in os.walk(root):
                dirs[:] = [d for d in dirs if not d.startswith('_') and d != '__pycache__']
                for f in fs:
                    p = os.path.join(base, f)
                    relp = os.path.relpath(p, root).replace(os.sep, '/')
                    if relp.startswith('Python/'):
                        if relp not in pyfiles:
                            self.o('R9-F6', self.ctx.relname(p), '', '%s is not a registered file of batch %s (%s)'
                                   % (relp, b, ', '.join(pyfiles) or 'no Python'))
                        continue
                    if not f.lower().endswith('.xml'):
                        continue
                    k = HV.kind_of(p)
                    if k in (None, 'TEXT'):
                        continue
                    if k not in allowed:
                        self.o('R9-F6', self.ctx.relname(p), '', 'a %s file in batch %s (%s holds only %s)'
                               % (k, b, title, ', '.join(allowed)))
                        continue
                    if k == 'UnitInfo' and not f.lower().startswith('zdepend'):
                        self.o('R9-F6', self.ctx.relname(p), '', 'units of batch %s: only great-person merge entries '
                                                                  '(zDepend_)' % b)
            if b == 'BA' and not os.path.isfile(os.path.join(root, '_work', 'apply_core_patch_ba.py')):
                self.o('R9-F6', b, '', 'staging\\BA\\_work\\apply_core_patch_ba.py (the core-patch script) is missing')

    # ---------------------------------------------------------------- reading
    def collect(self, b, root):
        bt = Batch(b, root)
        parser = etree.XMLParser(remove_comments=True, recover=True, huge_tree=True)
        for base, dirs, fs in os.walk(root):
            dirs[:] = [d for d in dirs if not d.startswith('_')]
            for f in fs:
                if not f.lower().endswith('.xml'):
                    continue
                p = os.path.join(base, f)
                bt.files.append(p)
                k = HV.kind_of(p)
                if k in (None, 'TEXT'):
                    continue
                try:
                    r = etree.parse(p, parser).getroot()
                except Exception:
                    continue
                if r is None:
                    continue
                for el in r.iter():
                    if ln(el) != k:
                        continue
                    tags = collections.OrderedDict()
                    for c in kids(el):
                        tags.setdefault(ln(c), c)
                    t = txt(tags.get('Type'))
                    if not t:
                        continue
                    bt.entries[k].append({'type': t, 'file': p, 'rn': self.ctx.relname(p), 'tags': tags, 'el': el,
                                          'merge': f.lower().startswith('zdepend')})
        return bt

    def name(self, info):
        d = txt(info['tags'].get('Description'))
        return self.st[d][0] if d and d in self.st else None

    def tech(self, t):
        """(era name, cost_col) of a technology; era '' when it is not late"""
        if t in self.slots:
            return self.slots[t]['era'], self.slots[t]['cost_col']
        if t in self.depth:
            return self.depth[t].get('era', ''), hz_r9._int(self.depth[t].get('cost_col'))
        rec = self.R['techs'].get(t)
        if rec:
            return hz_r9.ERA_OF_TYPE.get(rec.get('era'), ''), rec.get('cc')
        return '', None

    def buildings(self, bt):
        return [i for i in bt.entries.get('BuildingInfo', []) if not i['merge']]

    # ---------------------------------------------------------------- run
    def run(self):
        others = self.other_r9_types()
        self._others = others
        for bt in self.batches:
            self.files(bt, others)
            for i in self.buildings(bt):
                self.building(bt, i)
            self.slot_plan(bt)
            self.batch_rules(bt)
            self.texts(bt)
            self.art(bt)
        self.support_rules()
        self.names()

    # ---------------------------------------------------------------- F
    def other_r9_types(self):
        """Type -> batch of every OTHER staged round-9 batch (HZ_STAGING), minus the batches of this run"""
        mine = set(bt.code for bt in self.batches)
        out = {}
        parser = etree.XMLParser(remove_comments=True, recover=True, huge_tree=True)
        for b in hz_r9.R9_BATCHES:
            if b in mine:
                continue
            d = os.path.join(hz_r9.STAGING, b, 'Modules')
            for p in glob.glob(os.path.join(d, '**', '*.xml'), recursive=True):
                if os.path.basename(p).lower().startswith('zdepend') or 'artdefines' in p.lower():
                    continue
                try:
                    r = etree.parse(p, parser).getroot()
                except Exception:
                    continue
                if r is None:
                    continue
                for el in r.iter():
                    if ln(el) == 'Type' and el.getparent() is not None and txt(el):
                        out.setdefault(txt(el), b)
        # this run's batches against each other too
        for bt in self.batches:
            for k, lst in bt.entries.items():
                for i in lst:
                    if not i['merge']:
                        out.setdefault(i['type'], bt.code)
        return out

    def files(self, bt, others):
        o, b = self.o, bt.code
        allowed = {'BuildingInfo'}
        if b == 'BI':
            allowed |= {'BonusInfo'}
        if b == 'BR':
            allowed |= {'BonusInfo', 'ImprovementInfo', 'BuildInfo', 'BonusArtInfo', 'ImprovementArtInfo'}
        for p in bt.files:
            fl = os.path.basename(p)
            rn = self.ctx.relname(p)
            rel = os.path.relpath(p, bt.root).replace('\\', '/')
            fb = batch_of_file(p)
            if fb != b:
                o('R9-F1', rn, '', 'file %s is not named Horizons_%s_... (or zDepend_Horizons_%s_...)' % (fl, b, b))
            k = HV.kind_of(p)
            if k == 'TEXT':
                if not rel.lower().startswith('xml/gametext/modules/horizons/'):
                    o('R9-F1', rn, '', 'a text file belongs under XML\\GameText\\Modules\\Horizons\\ (found %s)' % rel)
                continue
            if not rel.lower().startswith('modules/horizons/'):
                o('R9-F1', rn, '', 'a module file belongs under Modules\\Horizons\\ (found %s)' % rel)
            merge = fl.lower().startswith('zdepend')
            if merge:
                if b != 'BR' or k != 'UnitInfo':
                    o('R9-F3', rn, '', 'merge file %s: round 9 changes no existing entry (only BR gives the space '
                                       'workers its builds)' % fl)
                continue
            if k is not None and k not in allowed:
                o('R9-F2', rn, '', 'file of kind %s in batch %s (allowed here: %s)' % (k, b, ', '.join(sorted(allowed))))
        for d in ('Python', 'Assets/Python'):
            if os.path.isdir(os.path.join(bt.root, d)):
                o('R9-F2', b, '', 'a Python folder in the batch (no Python in round 9)')
        # BR's worker merges
        for i in bt.entries.get('UnitInfo', []):
            if not i['merge']:
                continue
            if i['type'] not in SPACE_WORKERS:
                o('R9-F3', i['rn'], i['type'], 'merge entry for a unit that is not one of the space workers %s'
                  % ', '.join(SPACE_WORKERS))
            for tag in i['tags']:
                if tag not in ('Type', 'Builds', 'FormationType'):
                    o('R9-F3', i['rn'], i['type'], '<%s> in a worker merge entry: a restated tag replaces the live value'
                      % tag)
            if txt(i['tags'].get('FormationType')) not in (None, 'FORMATION_TYPE_DEFAULT'):
                o('R9-F3', i['rn'], i['type'], '<FormationType> must be restated as FORMATION_TYPE_DEFAULT (batch OT)')
            if 'FormationType' not in i['tags']:
                o('R9-F3', i['rn'], i['type'], '<FormationType>FORMATION_TYPE_DEFAULT</FormationType> missing: read() '
                                               'leaves it empty when absent (batch OT, CvUnitInfo.cpp 4362 / 5854)')
        # F4: Types of other round-9 batches
        for k, lst in bt.entries.items():
            for i in lst:
                for pth, c in HV.paths_of(i['el']):
                    v = txt(c)
                    if not v or len(kids(c)) or ln(c) == 'Type':
                        continue
                    ob = others.get(v)
                    if ob and ob != b:
                        o('R9-F4', i['rn'], i['type'], '<%s> names %s of round-9 batch %s' % (pth, v, ob))
        # F5
        lb = b.lower()
        for rel in ('_work/gen_%s.py' % lb, '_work/verify_%s.py' % lb, 'notes_%s.md' % b):
            if not os.path.exists(os.path.join(bt.root, rel)):
                o('R9-F5', b, '', '%s is missing' % rel.replace('/', '\\'))

    # ---------------------------------------------------------------- one building
    def building(self, bt, i):
        o, b = self.o, bt.code
        t, tags, rn = i['type'], i['tags'], i['rn']
        cls = bclass(tags)
        cats = cats_of(tags)
        tg, fg = terrain_gates(tags), feature_gates(tags)
        # ---- map
        bad = [c for c in cats if c not in ORBITAL]
        if bad:
            o('R9-M2', rn, t, 'MapCategoryTypes holds %s' % ', '.join(bad))
        orb = [c for c in cats if c in ORBITAL]
        if sorted(orb) != sorted(ORBITAL):
            if not orb:
                o('R9-M1', rn, t, 'no orbital category (MapCategoryTypes: %s)' % (', '.join(cats) or 'none'))
            elif b == 'BZ' or b == 'BR':
                pass        # R9-Z1 / BR judge single categories
            elif bt.kind == 'wonders':
                if not (tg or fg):
                    o('R9-M1', rn, t, 'a wonder with %s alone needs a terrain or feature gate' % orb[0])
            else:
                o('R9-M1', rn, t, '%s alone: only BZ, BR and gated wonders list one orbital category' % orb[0])
        if (tg or fg) and b not in ('BZ', 'BR') and bt.kind != 'wonders':
            o('R9-M3', rn, t, 'terrain / feature gate %s outside BZ / BR / wonders' % ', '.join(tg + fg))
        if bt.kind == 'wonders':
            odd = [x for x in tg if x not in BZ_TERRAIN] + [x for x in fg if x not in BZ_FEATURES]
            if odd:
                o('R9-W6', rn, t, 'gate %s is not one of the terrains / features of guide 6.7: can an orbital city have '
                                  'it in reach? (slots_check_r9.py section 4 lists the unreachable ones)'
                  % ', '.join(odd))
        # ---- technology and cost
        pt = txt(tags.get('PrereqTech'))
        era, cc = self.tech(pt) if pt else ('', None)
        late = pt in self.slots or pt in self.depth
        if not late:
            o('R9-K1', rn, t, 'PrereqTech %s is not a late technology of SLOTS_R9 / TECH_DEPTH_R9' % pt)
        if pt and pt in self.R['techs'] and not self.R['techs'][pt].get('enabled'):
            pass        # the live validator reports a disabled technology
        tts = list_values(tags.get('TechTypes'), None) if 'TechTypes' in tags else []
        for x in tts:
            e2, c2 = self.tech(x)
            if c2 is not None and cc is not None and c2 > cc:
                era, cc = e2, c2
        cost = ival(tags.get('iCost'))
        rule_ = self.cost.get(cc) if cc is not None else None
        if cost is not None and cost > 0:
            if rule_ is None:
                o('R9-C1', rn, t, 'no cost row for cost_col %s of %s in cost_levels_r8.tsv' % (cc, pt))
            else:
                want = rule_[cls]
                if cost != want:
                    if cls == 'WW' and want < cost <= want * 1.5 and cost % 100 == 55:
                        o('R9-C2', rn, t, 'iCost %d above rule_WW %d (cost_col %d): accepted for a megastructure only'
                          % (cost, want, cc))
                    elif cls == 'WW' and cost > want:
                        o('R9-C2', rn, t, 'iCost %d: a megastructure costs at most 1.5 x %d = %d, ending in 55'
                          % (cost, want, int(want * 1.5)), level=E)
                    else:
                        o('R9-C1', rn, t, 'iCost %d; %s has cost_col %s -> rule_%s %d' % (cost, pt, cc, cls, want))
        elif cost is None or cost <= 0:
            o('R9-C1', rn, t, 'iCost %s: every round-9 building is built' % txt(tags.get('iCost')))
        # ---- shape
        if txt(tags.get('iHurryCostModifier')) != '10000':
            o('R9-S1', rn, t, '<iHurryCostModifier> is %s' % (txt(tags.get('iHurryCostModifier')) or 'missing'))
        ratings = dict((x, txt(tags.get(x))) for x in ('iCostSizeModifier', 'iCostCountModifier',
                                                        'iCostMaterialsModifier', 'iCostComplexityModifier'))
        if cls == 'REG':
            badr = ['%s %s' % (k, v or 'missing') for k, v in ratings.items() if v != '1']
            if badr:
                o('R9-S2', rn, t, 'cost ratings must be 1: %s' % ', '.join(badr))
            if txt(tags.get('iConquestProb')) != '66':
                o('R9-S2', rn, t, '<iConquestProb> is %s; 66' % (txt(tags.get('iConquestProb')) or 'missing'))
        elif cls == 'NW':
            if txt(tags.get('bNeverCapture')) != '1':
                o('R9-S3', rn, t, '<bNeverCapture>1 missing')
            for x in ('iCostCountModifier', 'iCostMaterialsModifier'):
                if ratings[x] != '0':
                    o('R9-S3', rn, t, '<%s> is %s; 0 for a National Wonder' % (x, ratings[x] or 'missing'))
        else:
            if txt(tags.get('iConquestProb')) != '100':
                o('R9-S4', rn, t, '<iConquestProb> is %s; 100' % (txt(tags.get('iConquestProb')) or 'missing'))
            if txt(tags.get('iAsset')) != '20':
                o('R9-S4', rn, t, '<iAsset> is %s; 20' % (txt(tags.get('iAsset')) or 'missing'))
            if not txt(tags.get('MovieDefineTag')):
                o('R9-S4', rn, t, 'no <MovieDefineTag> (no splash)')
        if txt(tags.get('iMaxGlobalInstances')) == '1' and txt(tags.get('iMaxPlayerInstances')) == '1':
            o('R9-S4', rn, t, 'both instance limits are 1')
        for x in ('Strategy', 'Flavors', 'Advisor'):
            if x not in tags:
                o('R9-S5', rn, t, '<%s> missing' % x)
        if 'iPrereqPopulation' in tags:
            o('R9-S6', rn, t, '<iPrereqPopulation>%s: use the one-time ConstructCondition (ROUND3_GUIDE tag table)'
              % txt(tags['iPrereqPopulation']))
        if bt.kind == 'slots' and cls == 'WW':
            o('R9-S7', rn, t, 'a World Wonder in a slot batch (wonders belong to BX / BY / BQ)')
        if b == 'BR' and cls != 'REG':
            o('R9-S7', rn, t, 'BR\'s buildings are ordinary (one per resource)')
        if bt.kind == 'wonders':
            if cls != 'WW':
                o('R9-W1', rn, t, 'class %s in a wonder batch' % cls)
            if era and era != bt.era:
                o('R9-W1', rn, t, 'technology %s is %s; batch %s is %s' % (pt, era, b, bt.era))
        # ---- effects
        self.effects(bt, i, cls, era or 'Nanotech')

    # ---------------------------------------------------------------- effects
    def role(self, bt, t):
        """BG: ('charter', word) | ('step', word, n) | None"""
        return getattr(self, '_bg_roles', {}).get(t)

    def effects(self, bt, i, cls, era):
        o, b = self.o, bt.code
        t, tags, rn = i['type'], i['tags'], i['rn']
        mult = MULT[cls]
        cap_c, cap_p, cap_hh, cap_sp = [x * mult for x in CAPS[era]]
        if cls == 'WW':
            # 2026-11-18, the user: "increase the wonders to era equivalent in power for all eras" - World Wonders were
            # raised to the median strength of the core C2C wonders of their era (tools/wonder_rebalance.py,
            # content/balance/README.md). Flat commerce / production of a World Wonder may now reach 12 x an
            # ordinary building (was 4 x); the structural rules (no food, per-citizen effects, percent modifiers,
            # trade routes) are unchanged and the rebalance keeps them.
            cap_c, cap_p = CAPS[era][0] * 12, CAPS[era][1] * 12
        ys = seq(tags.get('YieldChanges'), 'iYield') + [0, 0, 0]
        cs = seq(tags.get('CommerceChanges'), 'iCommerce')
        tech_c = []
        if 'TechCommerceChanges' in tags:
            for blk in kids(tags['TechCommerceChanges']):
                tech_c += seq(child(blk, 'CommerceChanges'), 'iCommerce')
        tech_y = []
        if 'TechYieldChanges' in tags:
            for blk in kids(tags['TechYieldChanges']):
                tech_y.append(seq(child(blk, 'YieldChanges'), 'iYield') + [0, 0, 0])
        com = sum(x for x in cs if x > 0) + max(ys[2], 0) + sum(x for x in tech_c if x > 0) + \
            sum(max(y[2], 0) for y in tech_y)
        if com > cap_c:
            o('R9-E1', rn, t, 'flat commerce %d; cap %d (%s, %s)' % (com, cap_c, era, cls))
        prod = max(ys[1], 0) + sum(max(y[1], 0) for y in tech_y)
        if prod > cap_p:
            o('R9-E2', rn, t, 'flat production %d; cap %d (%s, %s)' % (prod, cap_p, era, cls))
        hh = 0
        for x in ('iHappiness', 'iHealth', 'iAreaHappiness', 'iAreaHealth', 'iGlobalHappiness', 'iGlobalHealth'):
            v = ival(tags.get(x), 0)
            hh += max(v, 0)
        for blk in ('BonusHappinessChanges', 'BonusHealthChanges', 'TechHappinessChanges', 'TechHealthChanges',
                    'BuildingHappinessChanges'):
            if blk in tags:
                hh += sum(v for v in leaf_ints(tags[blk]) if v > 0)
        if hh > cap_hh:
            o('R9-E3', rn, t, 'happiness + health %d; cap %d (%s, %s)' % (hh, cap_hh, era, cls))
        sp = sum(v for v in leaf_ints(tags.get('SpecialistCounts')) if v > 0) if 'SpecialistCounts' in tags else 0
        if sp > cap_sp:
            o('R9-E4', rn, t, 'specialist slots %d; cap %d' % (sp, cap_sp))
        free_sp = [x for x in ('FreeSpecialistCounts', 'iFreeSpecialist', 'iAreaFreeSpecialist', 'iGlobalFreeSpecialist',
                               'ImprovementFreeSpecialists') if x in tags and any(v for v in leaf_ints(tags[x]))]
        if free_sp:
            o('R9-E12', rn, t, 'free specialists (%s)' % ', '.join(free_sp))
        pm = tags.get('PropertyManipulators')
        if pm is not None:
            for src in kids(pm):
                # decision 22 (2026-11-15; tools 2026-11-16): flammability never as a per-turn source - any source
                # form on PROPERTY_FLAMMABILITY (CvPropertySourceConstant adds its amount every turn; flammability is
                # not source-drain and has no decay, CIV4PropertyInfos.xml)
                if ln(src) == 'PropertySource' and txt(child(src, 'PropertyType')) == 'PROPERTY_FLAMMABILITY':
                    o('R9-P1', rn, t, 'PROPERTY_FLAMMABILITY as a per-turn source (%s %s a turn): give it in the '
                                      'one-time <Properties> form' % (txt(child(src, 'PropertySourceType')) or '?',
                                                                       txt(child(src, 'iAmountPerTurn')) or '?'))
                v = ival(child(src, 'iAmountPerTurn'))
                if v is not None and abs(v) > 35 * mult:
                    o('R9-E5', rn, t, '%s %+d a turn (WARN above %d)' % (txt(child(src, 'PropertyType')) or '?', v,
                                                                         35 * mult))
        # ---- percent modifiers
        role = self.role(bt, t)
        local, glob_ = [], []
        for x in PCT_LOCAL_SCALAR:
            v = ival(tags.get(x), 0)
            if v:
                local.append((x, v))
        for x in PCT_LOCAL_LIST:
            if x in tags:
                for v in leaf_ints(tags[x]):
                    if v:
                        local.append((x, v))
        ym = seq(tags.get('YieldModifiers'), 'iYield') + [0, 0, 0]
        for idx, nm in ((1, 'production'), (2, 'commerce')):
            if ym[idx]:
                local.append(('YieldModifiers %s' % nm, ym[idx]))
        for x in PCT_GLOBAL_SCALAR:
            v = ival(tags.get(x), 0)
            if v:
                glob_.append((x, v))
        for x in PCT_GLOBAL_LIST:
            if x in tags:
                for v in leaf_ints(tags[x]):
                    if v:
                        glob_.append((x, v))
        gym = seq(tags.get('GlobalYieldModifiers'), 'iYield') + [0, 0, 0]
        for idx, nm in ((1, 'production'), (2, 'commerce')):
            if gym[idx]:
                glob_.append(('GlobalYieldModifiers %s' % nm, gym[idx]))
        if cls == 'REG':
            cap = 3
            if role and (role[0] == 'charter' or (role[0] == 'step' and role[2] == 4)):
                cap = 5
            n = len(local) + len(glob_)
            if n > 1:
                o('R9-E6', rn, t, '%d percent modifiers (%s): an ordinary building has at most one'
                  % (n, ', '.join('%s %+d' % kv for kv in local + glob_)))
            for x, v in local:
                c = 5 if (x in ('BonusProductionModifiers', 'BonusYieldModifiers') and b == 'BI') else cap
                if abs(v) > c:
                    o('R9-E6', rn, t, '%s %+d percent; at most %d' % (x, v, c))
            for x, v in glob_:
                o('R9-E6', rn, t, '%s %+d: an empire-wide modifier on an ordinary building (it would stack once per '
                                  'city)' % (x, v))
        elif cls == 'NW':
            for x, v in local + glob_:
                c = 8 if (x, v) in local else 3
                if abs(v) > c:
                    o('R9-E6', rn, t, '%s %+d percent; a National Wonder at most %d%s' % (
                        x, v, c, '' if (x, v) in local else ' across the empire'))
        else:
            for x, v in local:
                if abs(v) > 15:
                    o('R9-E6', rn, t, '%s %+d percent; a World Wonder at most 15 in its city' % (x, v))
            for x, v in glob_:
                if abs(v) > 3:
                    o('R9-E6', rn, t, '%s %+d percent; a World Wonder at most 3 across the empire' % (x, v))
        ocap = {'REG': 3, 'NW': 8, 'WW': 15}[cls]
        for x in PCT_OTHER:
            v = ival(tags.get(x), 0)
            if abs(v) > ocap:
                o('R9-E16', rn, t, '%s %+d percent (above %d)' % (x, v, ocap))
        mm = ival(tags.get('iMaintenanceModifier'), 0)
        floor = {'REG': -5, 'NW': -10, 'WW': -15}[cls]
        if mm < floor:
            o('R9-E7', rn, t, 'iMaintenanceModifier %d; no lower than %d' % (mm, floor))
        dm = ival(tags.get('iDistanceMaintenanceModifier'), 0)
        if dm < floor:
            o('R9-E7', rn, t, 'iDistanceMaintenanceModifier %d; no lower than %d' % (dm, floor))
        # ---- food (collected per batch in batch_rules; here: forms)
        food = []
        flat_food = max(ys[0], 0)
        for blk in FOOD_YIELD_BLOCKS:
            el = tags.get(blk)
            if el is None:
                continue
            if blk in ('YieldChanges', 'YieldModifiers', 'YieldPerPopChanges', 'GlobalYieldModifiers', 'PlotYieldChanges',
                       'RiverPlotYieldChanges', 'GlobalSeaPlotYieldChanges', 'SeaPlotYieldChanges', 'PowerYieldModifiers'):
                lists = [el]
            else:       # nested: every inner yield list (TerrainYieldChange/YieldChanges, BonusYieldChange/YieldChanges ...)
                lists = [x for x in el.iter() if ln(x) is not None and any(ln(c) == 'iYield' for c in kids(x))]
            for yl in lists:
                v = seq(yl, 'iYield')
                if v and v[0] > 0 and not (blk == 'YieldChanges'):
                    food.append('%s food %+d' % (blk, v[0]))
        for x in ('iFoodKept', 'iPopulationgrowthratepercentage'):
            v = ival(tags.get(x), 0)
            if (x == 'iFoodKept' and v > 0) or (x == 'iPopulationgrowthratepercentage' and v < 0):
                food.append('%s %+d' % (x, v))
        i['_food'] = (flat_food, food)
        # ---- per citizen
        pp = []
        for idx, nm in enumerate(('food', 'production', 'commerce')):
            v = (seq(tags.get('YieldPerPopChanges'), 'iYield') + [0, 0, 0])[idx]
            if v:
                pp.append(('yield ' + nm, v))
        for idx, nm in enumerate(('gold', 'research', 'culture', 'espionage')):
            v = (seq(tags.get('CommercePerPopChanges'), 'iCommerce') + [0, 0, 0, 0])[idx]
            if v:
                pp.append(('commerce ' + nm, v))
        for x in ('iHappinessPercentPerPopulation', 'iHealthPercentPerPopulation'):
            v = ival(tags.get(x), 0)
            if v:
                pp.append((x, v))
        i['_pp'] = pp
        # ---- forbidden
        forb = []
        for x in ('iFreeTechs', 'bGoldenAge', 'iGoldenAgeModifier', 'iPopulationChange', 'iGlobalPopulationChange',
                  'iWorkableRadius'):
            if x in tags and txt(tags[x]) not in ('0', ''):
                forb.append('<%s>%s' % (x, txt(tags[x])))
        for x in ('PropertySpawnUnit', 'VictoryThresholds', 'VictoryPrereq'):
            if x in tags:
                forb.append('<%s>' % x)
        st = stations()
        named = [v for v in idents(i['el']) if v in st]
        if named:
            forb.append('names the destiny / Great-Filters building(s) %s' % ', '.join(sorted(set(named))))
        if forb:
            o('R9-E10', rn, t, 'forbidden: %s' % '; '.join(forb))
        rel = [x for x in RELIGIOUS if x in tags and (len(kids(tags[x])) or txt(tags[x]) not in ('0', '', 'NONE'))]
        if rel:
            o('R9-E14', rn, t, 'religious tags %s' % ', '.join(rel))
        # decision 12: a National / World Wonder may add commerce to every copy of a partner building (R9-GB1 / GB2
        # judge it); on an ordinary building it stays a review item (R9-E13)
        gbec = 'GlobalBuildingExtraCommerces' in tags and any(leaf_ints(tags['GlobalBuildingExtraCommerces']))
        plot = [x for x in PLOT_YIELDS if x in tags and any(leaf_ints(tags[x]))
                and not (x == 'GlobalBuildingExtraCommerces' and cls in ('NW', 'WW'))]
        if plot:
            o('R9-E13', rn, t, '%s' % ', '.join(plot))
        i['_gbec'] = bool(gbec and cls in ('NW', 'WW'))
        if i['_gbec']:
            own = set(x['type'] for x in self.buildings(bt))
            for e in kids(tags['GlobalBuildingExtraCommerces']):
                pb = txt(child(e, 'BuildingType'))
                vals = [v for v in leaf_ints(e) if v]
                tot = sum(v for v in vals if v > 0)
                if tot > 5 or any(v < 0 for v in vals):
                    o('R9-GB1', rn, t, '%s: %s commerce per copy; at most 5 (and none negative)'
                      % (pb or '?', '+'.join('%d' % v for v in vals) or '0'))
                # decision 25 (2026-11-16): the partner is a building of the wonder's own batch OR a live building an
                # orbital city can build (orbital_buildings_now_r9.tsv) - never one of another round-9 batch
                ob = getattr(self, '_others', {}).get(pb)
                if pb not in own and ob and ob != b:
                    o('R9-GB1', rn, t, 'partner %s is a building of round-9 batch %s (decision 25: own batch or live)'
                      % (pb, ob))
                elif pb not in own and pb not in hz_r9_orbital_types():
                    o('R9-GB2', rn, t, 'partner %s is neither a building of batch %s nor a live building an orbital city '
                                       'can build (orbital_buildings_now_r9.tsv)' % (pb or '?', b))
        if ival(tags.get('iMilitaryProductionModifier'), 0):
            o('R9-K2', rn, t, 'iMilitaryProductionModifier %+d builds no ship (decision 21: '
                              'UnitCombatProdModifiers for the ship unit combats, unless it means infantry)'
              % ival(tags.get('iMilitaryProductionModifier'), 0))
        # ---- trade routes (collected in batch_rules)
        tr = ival(tags.get('iTradeRoutes'), 0)
        i['_tr'] = tr
        for x in ('iCoastalTradeRoutes', 'iGlobalTradeRoutes'):
            v = ival(tags.get(x), 0)
            if v and cls != 'WW':
                o('R9-E11', rn, t, '<%s>%d outside a World Wonder' % (x, v))
            elif v > 1:
                o('R9-E11', rn, t, '<%s>%d: at most +1' % (x, v))
        if tr > 1:
            o('R9-E11', rn, t, '<iTradeRoutes>%d: at most +1' % tr)
        # ---- great people, experience (collected per batch)
        i['_gp'] = ival(tags.get('iGreatPeopleRateChange'), 0)
        i['_gpm'] = ival(tags.get('iGreatPeopleRateModifier'), 0)
        xp = []
        for blk in ('UnitCombatFreeExperiences', 'DomainFreeExperiences'):
            if blk in tags:
                xp += [v for v in leaf_ints(tags[blk]) if v]
        for x in ('iExperience', 'iGlobalExperience'):
            v = ival(tags.get(x), 0)
            if v:
                xp.append(v)
        i['_xp'] = xp
        i['_cls'] = cls
        i['_era'] = era

    # ---------------------------------------------------------------- slots
    def slot_plan(self, bt):
        o, b = self.o, bt.code
        if bt.kind != 'slots':
            return
        owed = hz_r9.slots_of(b, self.slots)
        have = collections.Counter()
        where = collections.defaultdict(list)
        for i in self.buildings(bt):
            pt = txt(i['tags'].get('PrereqTech'))
            have[pt] += 1
            where[pt].append(i)
        surplus, deficit = [], []
        for t in set(owed) | set(have):
            d = have[t] - owed[t]
            if d > 0:
                surplus += [t] * d
            elif d < 0:
                deficit += [t] * (-d)

        def legal(s, d):
            es, cs = self.tech(s)
            ed, cd = self.tech(d)
            return s in self.slots and es == ed and es and cs is not None and cd is not None and abs(cs - cd) <= 3
        # maximum matching surplus -> deficit (augmenting paths; at most a few dozen items)
        match = {}

        def aug(si, seen):
            for dj, d in enumerate(deficit):
                if dj in seen or not legal(surplus[si], d):
                    continue
                seen.add(dj)
                if dj not in match or aug(match[dj], seen):
                    match[dj] = si
                    return True
            return False
        for si in range(len(surplus)):
            aug(si, set())
        moved_s = set(match.values())
        moves = [(surplus[si], deficit[dj]) for dj, si in match.items()]
        for s, d in sorted(moves):
            names = ', '.join(x['type'] for x in where[s])
            o('R9-L1', b, s, 'slot move: %s -> %s (%s, cost_col %s -> %s) - building(s) on %s: %s'
              % (d, s, self.tech(s)[0], self.tech(d)[1], self.tech(s)[1], s, names), level=W)
        if len(moves) > 6:
            o('R9-L1', b, '', '%d slot moves; at most six per batch' % len(moves), level=E)
        for si, s in enumerate(surplus):
            if si in moved_s:
                continue
            if s not in self.slots:
                why = 'a technology without any slot (not in SLOTS_R9.tsv)'
            elif owed[s]:
                why = 'more buildings than the %d slot(s) of %s there, and no empty slot of the same era within three ' \
                      'cost columns to move from' % (owed[s], b)
            else:
                why = 'no slot of %s there, and no empty slot of the same era within three cost columns to move from' % b
            o('R9-L1', b, s, 'building(s) %s on %s: %s' % (', '.join(x['type'] for x in where[s]), s, why), level=E)
        left = collections.Counter(d for dj, d in enumerate(deficit) if dj not in match)
        for d, n in sorted(left.items()):
            o('R9-L1', b, d, '%d empty slot(s) on %s (%s, %s)' % (n, d, self.slots.get(d, {}).get('name', ''),
                                                                 self.tech(d)[0]), level=E)
        tot = sum(owed.values())
        nb = len(self.buildings(bt))
        if nb != tot:
            RUN['notes'].append('%s: %d buildings for %d slots' % (b, nb, tot))
        # National Wonders
        nws = [i for i in self.buildings(bt) if bclass(i['tags']) == 'NW']
        if b == 'BG':
            for i in nws:
                o('R9-L3', i['rn'], i['type'], 'a National Wonder in BG (none in this batch)')
        else:
            if len(nws) != 5:
                o('R9-L3', b, '', '%d National Wonders; 5 per batch' % len(nws))
            eras = set(self.tech(txt(i['tags'].get('PrereqTech')))[0] for i in nws)
            for e in hz_r9.ERAS:
                if e not in eras:
                    o('R9-L3', b, '', 'no National Wonder in the %s era' % e)

    # ---------------------------------------------------------------- per batch
    def batch_rules(self, bt):
        o, b = self.o, bt.code
        bs = self.buildings(bt)
        # decision 12: at most four wonders per batch with GlobalBuildingExtraCommerces
        gw = [i['type'] for i in bs if i.get('_gbec')]
        if len(gw) > 4:
            o('R9-GB1', b, '', '%d wonders with GlobalBuildingExtraCommerces (%s); at most four per batch'
              % (len(gw), ', '.join(gw)))
        # BG first assigns roles (charter / step n) that the effect rules read - so it ran before? no: roles are
        # computed in prepare_bg (called from run via batch order); effects that need roles are re-checked here
        if b == 'BG':
            self.bg(bt)
        # ---- food
        flat_total = 0
        for i in bs:
            flat, forms = i.get('_food', (0, []))
            allowed_flat = (b == 'BH') or (b == 'BR') or (b == 'BG' and self._granary(i))
            if flat and not allowed_flat:
                o('R9-E8', i['rn'], i['type'], 'flat food %+d' % flat)
            if allowed_flat:
                cap = 15 if b == 'BH' else (10 if b == 'BR' else None)
                if cap is not None and flat > cap:
                    o('R9-E8', i['rn'], i['type'], 'flat food %d; at most %d a building' % (flat, cap))
                flat_total += flat
            for f in forms:
                if 'iFoodKept' in f and allowed_flat:
                    o('R9-E8', i['rn'], i['type'], '%s: food kept in a food batch - by review' % f, level=W)
                elif 'YieldPerPopChanges' in f:
                    pass    # reported by R9-E9
                else:
                    o('R9-E8', i['rn'], i['type'], f)
        if b == 'BH' and flat_total > 120:
            o('R9-E8', b, '', 'flat food over the batch %d; at most 120' % flat_total)
        # ---- per citizen
        self.per_pop(bt)
        # ---- trade routes
        trs = [i for i in bs if i.get('_tr', 0) > 0]
        for i in trs:
            ok = b == 'BE' or i.get('_cls') == 'WW' or (b == 'BG' and self._line_word(i) == 'FREE_PORT')
            if not ok:
                o('R9-E11', i['rn'], i['type'], '+%d trade route: only BE, the Free Port charter line and World Wonders'
                  % i['_tr'])
            if b == 'BE':
                s = self.st.get(txt(i['tags'].get('Strategy')) or '', ('', ''))[0].lower()
                if 'trajector' not in s:
                    o('R9-BE1', i['rn'], i['type'], 'the Strategy text does not say that routes pay only in a city joined '
                                                    'by trajectory routes')
        if b == 'BE' and len(trs) > 8:
            o('R9-E11', b, '', '%d buildings with a trade route; at most 8' % len(trs))
        if b == 'BG':
            fp = [i for i in trs if self._line_word(i) == 'FREE_PORT']
            if len(fp) > 1:
                o('R9-E11', b, '', 'the Free Port line has %d trade-route buildings; one' % len(fp))
        # ---- great people
        if b in ('BS', 'BL', 'BC'):
            cap1 = 3
            for i in bs:
                c = 6 if (b == 'BC' and i.get('_cls') == 'NW') else cap1
                if i.get('_gp', 0) > c:
                    o('R9-BS1' if b != 'BC' else 'R9-BC1', i['rn'], i['type'], 'great-people points %d; at most %d'
                      % (i['_gp'], c))
            if b in ('BS', 'BL'):
                n = sum(1 for i in bs if i.get('_gp') or i.get('_gpm'))
                if n > 6:
                    o('R9-BS1', b, '', '%d buildings with a great-people rate; at most six' % n)
            else:
                n = sum(1 for i in bs if i.get('_gp'))
                if n > 10:
                    o('R9-BC1', b, '', '%d buildings with great-people points; at most ten' % n)
        # ---- experience
        xpb = [i for i in bs if i.get('_xp')]
        for i in xpb:
            if b == 'BM' or (b == 'BG' and self._line_word(i) == 'BASTION'):
                if max(i['_xp']) > 3:
                    o('R9-BM1', i['rn'], i['type'], 'free experience %d; at most 3' % max(i['_xp']))
            elif i.get('_cls') != 'WW':
                o('R9-BM1', i['rn'], i['type'], 'free experience outside BM / the Bastion line', level=W)
        if b == 'BM' and len(xpb) > 8:
            o('R9-BM1', b, '', '%d buildings with free experience; at most eight' % len(xpb))
        if b == 'BM':
            prep = [i for i in bs if 'PROPERTY_HZ_PREPAREDNESS' in idents(i['el'])]
            if prep:
                o('R9-BM2', b, '', '%d buildings use Preparedness (%s): at most six, and only if YP\'s notes say it acts '
                                   'in space' % (len(prep), ', '.join(x['type'] for x in prep[:6])),
                  level=E if len(prep) > 6 else W)
        if b == 'BI':
            self.bi(bt)
        if b == 'BZ':
            self.bz(bt)
        if b == 'BR':
            self.br(bt)
        if bt.kind == 'wonders':
            self.wonders(bt)

    def per_pop(self, bt):
        o, b = self.o, bt.code
        bs = self.buildings(bt)
        wonder_pp = []
        bh_h, bh_he = [], []
        for i in bs:
            pp = i.get('_pp', [])
            if not pp:
                continue
            t, rn = i['type'], i['rn']
            desc = ', '.join('%s %+d' % kv for kv in pp)
            if b == 'BG':
                role = self.role(bt, t)
                if role is None:
                    o('R9-E9', rn, t, 'per-citizen effect (%s) on a BG building that is no charter and no last step' % desc)
                elif role[0] == 'charter' or (role[0] == 'step' and role[2] == 4):
                    if role[1] == 'GRANARY' and role[0] == 'charter':
                        o('R9-E9', rn, t, 'the Granary charter carries no per-citizen effect (flat food instead): %s' % desc)
                    elif len(pp) > 1:
                        o('R9-E9', rn, t, '%d per-citizen effects (%s); one' % (len(pp), desc))
                    for k, v in pp:
                        if abs(v) > 25:
                            o('R9-E9', rn, t, '%s %+d; at most 25 hundredths' % (k, v))
                        if k == 'yield food' and role[1] != 'GRANARY':
                            o('R9-E9', rn, t, 'per-citizen food outside the Granary line')
                else:
                    o('R9-E9', rn, t, 'per-citizen effect (%s) on step %d of a line (only the charter and the last step)'
                      % (desc, role[2]))
            elif b == 'BH':
                ok = True
                for k, v in pp:
                    if k == 'iHappinessPercentPerPopulation' and 0 < v <= 2:
                        bh_h.append(t)
                    elif k == 'iHealthPercentPerPopulation' and 0 < v <= 2:
                        bh_he.append(t)
                    else:
                        ok = False
                if not ok:
                    o('R9-E9', rn, t, 'per-citizen effect %s: BH may only have happiness or health of 2 percent per '
                                      'population' % desc)
            elif bt.kind == 'wonders':
                if i.get('_cls') == 'WW' and len(pp) == 1 and pp[0][0].startswith('commerce ') and 0 < pp[0][1] <= 50:
                    wonder_pp.append(t)
                else:
                    o('R9-E9', rn, t, 'per-citizen effect %s: a wonder may carry ONE per-citizen commerce of at most 50'
                      % desc)
            else:
                o('R9-E9', rn, t, 'per-citizen effect %s: forbidden in batch %s' % (desc, b))
        if len(bh_h) > 2:
            o('R9-E9', b, '', '%d buildings with happiness per population (%s); two' % (len(bh_h), ', '.join(bh_h)))
        if len(bh_he) > 2:
            o('R9-E9', b, '', '%d buildings with health per population (%s); two' % (len(bh_he), ', '.join(bh_he)))
        if len(wonder_pp) > 2:
            o('R9-E9', b, '', '%d wonders with a per-citizen commerce (%s); two' % (len(wonder_pp), ', '.join(wonder_pp)))

    # ---------------------------------------------------------------- BG
    def prepare_bg(self, bt):
        """roles: charter Type -> ('charter', word); step -> ('step', word, n) by following PrereqInCityBuildings"""
        roles = {}
        bs = dict((i['type'], i) for i in self.buildings(bt))
        for w, t in zip(hz_r9.CHARTER_WORDS, hz_r9.CHARTERS):
            if t in bs:
                roles[t] = ('charter', w)
        for t, i in bs.items():
            if t in roles:
                continue
            need = set(list_values(i['tags'].get('PrereqInCityBuildings'), 'BuildingType'))
            ch = [x for x in need if x in hz_r9.CHARTERS]
            if len(ch) == 1:
                roles[t] = ('step', hz_r9.CHARTER_WORDS[hz_r9.CHARTERS.index(ch[0])], None)
        # step numbers: a step's previous step is the other line building it needs
        for t, r in list(roles.items()):
            if r[0] != 'step':
                continue
            n, cur, seen = 1, t, set()
            while True:
                need = set(list_values(bs[cur]['tags'].get('PrereqInCityBuildings'), 'BuildingType'))
                prev = [x for x in need if roles.get(x, ('',))[0] == 'step' and roles[x][1] == r[1] and x not in seen]
                if not prev:
                    break
                seen.add(cur)
                cur = prev[0]
                n += 1
                if n > 8:
                    break
            roles[t] = ('step', r[1], n)
        self._bg_roles = roles
        return roles

    def _line_word(self, i):
        r = getattr(self, '_bg_roles', {}).get(i['type'])
        return r[1] if r else None

    def _granary(self, i):
        return self._line_word(i) == 'GRANARY'

    def bg(self, bt):
        o = self.o
        roles = self._bg_roles
        bs = dict((i['type'], i) for i in self.buildings(bt))
        for t in hz_r9.CHARTERS:
            if t not in bs:
                o('R9-G1', 'BG', t, 'charter %s is not staged' % t)
        for k, lst in bt.entries.items():
            for i in lst:
                if 'PrereqNotInCityBuildings' in i['tags']:
                    o('R9-G2', i['rn'], i['type'], '<PrereqNotInCityBuildings> (%s): charters are not exclusive'
                      % ', '.join(list_values(i['tags']['PrereqNotInCityBuildings'], 'BuildingType')))
        flav = {}
        lines = collections.defaultdict(list)
        for t, i in bs.items():
            r = roles.get(t)
            tags, rn = i['tags'], i['rn']
            gates = pop_gates(tags)
            pic = set(list_values(tags.get('PrereqInCityBuildings'), 'BuildingType'))
            if r is None:
                o('R9-G4', rn, t, 'neither a charter nor a step of a charter line (PrereqInCityBuildings names exactly '
                                  'one charter)')
                continue
            if r[0] == 'charter':
                if bclass(tags) != 'REG':
                    o('R9-G1', rn, t, 'a charter is an ordinary building')
                if sorted(cats_of(tags)) != sorted(ORBITAL):
                    o('R9-G1', rn, t, 'a charter lists both orbital categories')
                era, cc = self.tech(txt(tags.get('PrereqTech')))
                if era != 'Nanotech':
                    o('R9-G1', rn, t, 'technology %s is %s; charters are early to middle Nanotech'
                      % (txt(tags.get('PrereqTech')), era or 'not late'))
                elif cc is not None and cc > 104:
                    o('R9-G1', rn, t, 'cost_col %d: later than middle Nanotech (99-104)' % cc, level=W)
                if hz_r9.FIRST_HULL not in pic:
                    o('R9-G3', rn, t, '%s not in <PrereqInCityBuildings>' % hz_r9.FIRST_HULL)
                if ('Greater', 30) not in gates:
                    o('R9-G3', rn, t, 'no one-time gate Greater ATTRIBUTE_POPULATION 30 (found %s)'
                      % (', '.join('%s %d' % g for g in gates) or 'none'))
                flav[t] = sum(v for v in leaf_ints(tags.get('Flavors')) if v > 0) if 'Flavors' in tags else 0
            else:
                lines[r[1]].append((r[2], t, i))
        want_gate = {1: 40, 2: 90, 3: 160, 4: 240}
        for w, ct in zip(hz_r9.CHARTER_WORDS, hz_r9.CHARTERS):
            steps = sorted(lines.get(w, []), key=lambda x: x[0])
            if ct in bs and len(steps) != 4:
                o('R9-G4', 'BG', ct, 'the line has %d step(s); four' % len(steps))
            nums = collections.Counter(n for n, t, i in steps)
            for n, c in nums.items():
                if c > 1:
                    o('R9-G4', 'BG', ct, '%d buildings are step %d of the line (each step needs the step before it)'
                      % (c, n))
            for n, t, i in steps:
                tags, rn = i['tags'], i['rn']
                gates = pop_gates(tags)
                if n in want_gate and ('Greater', want_gate[n]) not in gates:
                    o('R9-G4', rn, t, 'step %d: one-time gate Greater ATTRIBUTE_POPULATION %d expected (found %s)'
                      % (n, want_gate[n], ', '.join('%s %d' % g for g in gates) or 'none'))
                if n > 4:
                    o('R9-G4', rn, t, 'step %d: a line has four steps' % n)
                era = self.tech(txt(tags.get('PrereqTech')))[0]
                want_era = {1: ('Nanotech',), 2: ('Transhuman',), 3: ('Transhuman', 'Stellar'), 4: ('Stellar',)}.get(n)
                if want_era and era not in want_era:
                    o('R9-G4', rn, t, 'step %d is %s; expected %s' % (n, era or 'not late', ' or '.join(want_era)))
        if flav:
            lo, hi = min(flav.values()), max(flav.values())
            if lo <= 0 or hi > 1.5 * lo:
                o('R9-G5', 'BG', '', 'charter Flavors weights %s' % ', '.join('%s %d' % (k[len('BUILDING_HZ_CHARTER_'):], v)
                                                                            for k, v in sorted(flav.items())))
        # Granary line food
        tot = sum(i.get('_food', (0, []))[0] for i in bs.values() if self._granary(i))
        if tot > 120:
            o('R9-E8', 'BG', '', 'the Granary line gives %d flat food; at most 120' % tot)

    # ---------------------------------------------------------------- BI
    def bi(self, bt):
        o = self.o
        goods = [i for i in bt.entries.get('BonusInfo', []) if not i['merge']]
        if len(goods) > 8:
            o('R9-BI1', 'BI', '', '%d new trade goods; at most eight' % len(goods))
        gset = set(i['type'] for i in goods)
        for i in goods:
            if not i['type'].startswith('BONUS_HZ_'):
                o('R9-BI1', i['rn'], i['type'], 'a new good is BONUS_HZ_<NAME>')
        makers = collections.defaultdict(list)
        users = collections.defaultdict(set)
        live_makers = []
        for i in self.buildings(bt):
            tags = i['tags']
            made = list_values(tags.get('ExtraFreeBonuses'), 'FreeBonus') + \
                list_values(tags.get('ExtraFreeBonuses'), 'BonusType')
            for m_ in made:
                makers[m_].append(i['type'])
            if any(m_ not in gset for m_ in made):
                live_makers.append(i['type'])
            for blk in ('PrereqBonuses', 'Bonus', 'BonusHappinessChanges', 'BonusHealthChanges',
                        'BonusProductionModifiers', 'BonusYieldModifiers', 'PrereqVicinityBonuses',
                        'PrereqRawVicinityBonuses'):
                if blk not in tags:
                    continue
                for g in [v for v in idents(tags[blk]) if v in gset] + ([txt(tags[blk])] if txt(tags[blk]) in gset else []):
                    if i['type'] not in makers.get(g, []):
                        users[g].add(i['type'])
            for blk in ('BonusProductionModifiers', 'BonusYieldModifiers'):
                for v in leaf_ints(tags.get(blk)):
                    if abs(v) > 5:
                        o('R9-BI3', i['rn'], i['type'], '%s %+d; at most 5' % (blk, v))
        for g in sorted(gset):
            n = len(makers.get(g, []))
            if not 1 <= n <= 2:
                o('R9-BI2', 'BI', g, 'made by %d building(s); one or two' % n)
            u = users.get(g, set()) - set(makers.get(g, []))
            if len(u) < 2:
                o('R9-BI3', 'BI', g, 'used by %d other building(s) of the batch; at least two' % len(u))
        if len(live_makers) < 10:
            o('R9-BI4', 'BI', '', '%d buildings make a live resource; at least ten' % len(live_makers))

    # ---------------------------------------------------------------- BZ
    def bz(self, bt):
        o = self.o
        lines = collections.Counter()
        feat = 0
        for i in self.buildings(bt):
            tags, t, rn = i['tags'], i['type'], i['rn']
            cats = [c for c in cats_of(tags) if c in ORBITAL]
            tg, fg = terrain_gates(tags), feature_gates(tags)
            if cats == ['MAPCATEGORY_CISLUNAR']:
                if tg or fg:
                    o('R9-Z1', rn, t, 'a near-Earth building carries a terrain / feature gate')
                lines['near'] += 1
            elif cats == ['MAPCATEGORY_SOLAR_SYSTEM']:
                if fg:
                    badf = [f for f in fg if f not in BZ_FEATURES]
                    if badf:
                        o('R9-Z1', rn, t, 'feature gate %s is not one of %s' % (', '.join(badf), ', '.join(BZ_FEATURES)))
                    feat += 1
                    # 2026-11-16 (tools, brief item 2): a feature-gated building counts with the line of its place -
                    # asteroids, rings and small moons with "the belt and the giants" (BZ's own table counts its
                    # small-moon building there), Oort and sednoid features with "the far dark"; a mixed or unknown
                    # gate is still counted apart
                    fl = set(BZ_FEATURE_LINE.get(f) for f in fg)
                    if len(fl) == 1 and None not in fl:
                        k = fl.pop()
                        lines[k] += 1
                        lines[k + '_feature'] += 1
                    else:
                        lines['feature'] += 1
                    if tg:
                        o('R9-Z1', rn, t, 'a feature gate replaces the terrain gate (both found)', level=W)
                elif len(set(tg)) == 1 and tg[0] in BZ_TERRAIN:
                    lines[BZ_TERRAIN[tg[0]]] += 1
                    if 'PrereqOrTerrain' not in tags:
                        o('R9-Z1', rn, t, 'the terrain gate must be PrereqOrTerrain')
                else:
                    o('R9-Z1', rn, t, 'SOLAR_SYSTEM alone needs exactly one PrereqOrTerrain of %s or a feature gate '
                                      '(found %s)' % (', '.join(BZ_TERRAIN), ', '.join(tg) or 'none'))
            else:
                o('R9-Z1', rn, t, 'MapCategoryTypes %s: a BZ building lists CISLUNAR alone or SOLAR_SYSTEM alone'
                  % (', '.join(cats_of(tags)) or 'none'))
        if feat > 8:
            o('R9-Z1', 'BZ', '', '%d feature-gated buildings; at most eight' % feat)
        for k, n in BZ_SIZES.items():
            if lines[k] != n:
                o('R9-Z2', 'BZ', '', 'line %s has %d buildings%s; the guide says %d%s' % (
                    k, lines[k], (' (%d of them feature-gated)' % lines[k + '_feature'])
                    if lines[k + '_feature'] else '', n,
                    (' (%d buildings with another feature gate counted apart)' % lines['feature'])
                    if lines['feature'] else ''))

    # ---------------------------------------------------------------- BR
    def br(self, bt):
        o = self.o
        bonuses = [i for i in bt.entries.get('BonusInfo', []) if not i['merge']]
        arts = set(i['type'] for i in bt.entries.get('BonusArtInfo', []))
        live_cls = self.R['kinds'].get('BonusInfo', {}).get('values', set())
        bset = set(i['type'] for i in bonuses)
        for i in bonuses:
            t, tags, rn = i['type'], i['tags'], i['rn']
            name = t[len('BONUS_HZ_'):] if t.startswith('BONUS_HZ_') else None
            if name is None:
                o('R9-R1', rn, t, 'Type must be BONUS_HZ_<NAME>')
                name = t.split('BONUS_', 1)[-1]
            for tag, want in (('Description', 'TXT_KEY_BONUS_HZ_' + name),
                              ('Civilopedia', 'TXT_KEY_BONUS_HZ_%s_PEDIA' % name),
                              ('ArtDefineTag', 'ART_DEF_BONUS_HZ_' + name)):
                if txt(tags.get(tag)) != want:
                    o('R9-R1', rn, t, '<%s> is %s; %s' % (tag, txt(tags.get(tag)) or 'missing', want))
            for tag in ('TechReveal', 'TechCityTrade'):
                v = txt(tags.get(tag))
                if not v:
                    o('R9-R1', rn, t, '<%s> missing' % tag)
                elif v not in self.slots and v not in self.depth:
                    o('R9-R1', rn, t, '<%s> %s is not a late technology' % (tag, v))
            ters = [x for x in list_values(tags.get('TerrainBooleans'), 'TerrainType')] + \
                list_values(tags.get('FeatureTerrainBooleans'), 'TerrainType')
            if not ters and 'FeatureBooleans' not in tags:
                o('R9-R2', rn, t, 'no terrain rule: the resource can stand nowhere')
            for x in ters:
                if x not in SPACE_TERRAINS:
                    o('R9-R2', rn, t, 'terrain %s is not a space terrain (%s)' % (x, ', '.join(SPACE_TERRAINS)))
            cls = txt(tags.get('BonusClassType'))
            if not cls:
                o('R9-R2', rn, t, 'missing <BonusClassType> (T6)')
            elif cls not in live_cls and cls not in self.R['types']:
                o('R9-R2', rn, t, '%s is not a live bonus class' % cls)
            order = ival(tags.get('iPlacementOrder'))
            if order is None or not 0 <= order <= 15:
                o('R9-R2', rn, t, '<iPlacementOrder> must be 0..15 (T7; found %s)' % txt(tags.get('iPlacementOrder')))
            if (ival(tags.get('iConstAppearance'), 0) or 0) <= 0:
                o('R9-R2', rn, t, '<iConstAppearance> must be above 0')
            if txt(tags.get('bNormalize')) == '1':
                o('R9-R2', rn, t, '<bNormalize>1 (T3)')
            cats = cats_of(tags)
            if 'MAPCATEGORY_EARTH' in cats:
                o('R9-R2', rn, t, 'MAPCATEGORY_EARTH on a resource of open space')
            ys = seq(tags.get('YieldChanges'), 'iYieldChange') + [0, 0, 0]      # a bonus's plot yields
            if abs(ys[0]) > 1:
                o('R9-R3', rn, t, 'plot food %+d; at most 1' % ys[0])
            for x in ('iHealth', 'iHappiness'):
                if abs(ival(tags.get(x), 0) or 0) > 1:
                    o('R9-R3', rn, t, '<%s> %s; at most 1 (T11)' % (x, txt(tags.get(x))))
            if txt(tags.get('ArtDefineTag')) not in arts:
                o('R9-R4', rn, t, 'art define %s is not in the batch\'s *_CIV4ArtDefines_Bonus.xml'
                  % txt(tags.get('ArtDefineTag')))
        # buildings: one per resource, needing it in the vicinity
        per = collections.Counter()
        for i in self.buildings(bt):
            tags = i['tags']
            need = set()
            for blk in ('PrereqVicinityBonuses', 'PrereqRawVicinityBonuses', 'RawVicinityBonus', 'VicinityBonus'):
                if blk in tags:
                    need |= set(v for v in idents(tags[blk]) if v in bset)
                    if txt(tags[blk]) in bset:
                        need.add(txt(tags[blk]))
            if not need:
                o('R9-R5', i['rn'], i['type'], 'needs none of the batch\'s resources in the vicinity '
                                               '(PrereqVicinityBonuses / PrereqRawVicinityBonuses / RawVicinityBonus)')
            for x in need:
                per[x] += 1
        for x in sorted(bset):
            if per[x] != 1:
                o('R9-R5', 'BR', x, '%d building(s) need it; one per resource' % per[x])
        # improvements and builds
        imps = [i for i in bt.entries.get('ImprovementInfo', []) if not i['merge']]
        builds = [i for i in bt.entries.get('BuildInfo', []) if not i['merge']]
        iset = set(i['type'] for i in imps)
        made = set()
        for i in builds:
            if not i['type'].startswith('BUILD_HZ_'):
                o('R9-R6', i['rn'], i['type'], 'Type must start with BUILD_HZ_')
            im = txt(i['tags'].get('ImprovementType'))
            if im not in iset:
                o('R9-R6', i['rn'], i['type'], 'ImprovementType %s is not a new improvement of the batch' % im)
            made.add(im)
        for i in imps:
            if not i['type'].startswith('IMPROVEMENT_HZ_'):
                o('R9-R6', i['rn'], i['type'], 'Type must start with IMPROVEMENT_HZ_')
            if i['type'] not in made:
                o('R9-R6', i['rn'], i['type'], 'no build makes it')
            yc = i['tags'].get('YieldChanges')
            fv = (seq(yc, 'iYieldChange') or seq(yc, 'iYield') or [0])[0] if yc is not None else 0
            if fv > 2:
                o('R9-R8', i['rn'], i['type'], 'improvement food %+d; 0 to 2' % fv)
            for st in kids(i['tags'].get('BonusTypeStructs')) if 'BonusTypeStructs' in i['tags'] else []:
                fb = (seq(child(st, 'YieldChanges'), 'iYieldChange') or [0])[0]
                if fb > 2:
                    o('R9-R8', i['rn'], i['type'], '%s: food %+d on the resource; 0 to 2'
                      % (txt(child(st, 'BonusType')), fb))
        for i in bt.entries.get('BonusArtInfo', []):
            fi = ival(i['tags'].get('FontButtonIndex'))
            if fi is None or not (-100 <= fi <= -76 or 0 <= fi <= 249 or fi == -364):
                o('R9-R4', i['rn'], i['type'], '<FontButtonIndex> %s: own glyph in font row 13 (-100 ... -76; BR\'s '
                                               'cells -100 ... -87) or a shared live glyph (0 ... 249)'
                  % txt(i['tags'].get('FontButtonIndex')))
        given = collections.defaultdict(set)
        for i in bt.entries.get('UnitInfo', []):
            if i['merge']:
                given[i['type']] |= set(list_values(i['tags'].get('Builds'), 'BuildType'))
        for i in builds:
            miss = [w for w in SPACE_WORKERS if i['type'] not in given.get(w, ())]
            if miss:
                o('R9-R6', i['rn'], i['type'], 'not given to %s (zDepend_Horizons_BR_CIV4UnitInfos.xml)' % ', '.join(miss))
        if not os.path.exists(os.path.join(bt.root, 'prospectors_BR.md')):
            o('R9-R7', 'BR', '', 'prospectors_BR.md is missing', level=W)

    # ---------------------------------------------------------------- wonders
    def wonders(self, bt):
        o, b = self.o, bt.code
        bs = self.buildings(bt)
        per = collections.defaultdict(list)
        for i in bs:
            per[txt(i['tags'].get('PrereqTech'))].append(i['type'])
        for t, lst in sorted(per.items()):
            if len(lst) > 1:
                o('R9-W2', b, t, '%d wonders on %s: %s' % (len(lst), t, ', '.join(lst)))
            d = self.depth.get(t)
            if d and (hz_r9._int(d.get('orb_wonders')) or 0) > 0:
                o('R9-W4', b, t, '%s already has %s orbital wonder(s) (TECH_DEPTH_R9 orb_wonders)' % (t, d.get('orb_wonders')))
        # across the other staged wonder batches
        for ob in hz_r9.WONDER_BATCHES:
            if ob == b:
                continue
            p = os.path.join(hz_r9.STAGING, ob, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % ob)
            if not os.path.exists(p):
                continue
            try:
                s = io.open(p, encoding='utf-8', errors='replace').read()
            except OSError:
                continue
            s = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)
            for t in set(re.findall(r'<PrereqTech>(\w+)</PrereqTech>', s)):
                if t in per:
                    o('R9-W2', b, t, 'batch %s also has a wonder on %s' % (ob, t), level=W)
        n = len(bs)
        if n < bt.size or n > bt.size + 2:
            o('R9-W3', b, '', '%d wonders; the target is %d (one or two over is fine)' % (n, bt.size),
              level=E if n > bt.size + 2 else W)

    # ---------------------------------------------------------------- texts
    def texts(self, bt):
        o = self.o
        for k, lst in bt.entries.items():
            if k not in ('BuildingInfo', 'BonusInfo', 'ImprovementInfo', 'BuildInfo'):
                continue
            for i in lst:
                if i['merge']:
                    continue
                t, tags, rn = i['type'], i['tags'], i['rn']
                need = [('Description', 'name'), ('Civilopedia', 'pedia')]
                if k == 'BuildingInfo':
                    need.append(('Strategy', 'Strategy'))
                for tag, what in need:
                    key = txt(tags.get(tag))
                    if k == 'BuildInfo' and tag == 'Civilopedia':
                        continue
                    if not key:
                        o('R9-T1', rn, t, 'no <%s> (%s text)' % (tag, what))
                    elif key in self.st and not self.st[key][0].strip():
                        o('R9-T1', rn, t, '%s text %s is empty' % (what, key))
                if k == 'BuildingInfo':
                    pk = txt(tags.get('Civilopedia'))
                    if pk in self.st:
                        words = len(re.sub(r'\[[^\]]*\]', ' ', self.st[pk][0]).split())
                        if not 60 <= words <= 160:
                            o('R9-T3', rn, t, 'pedia has %d words (60-160)' % words)
                    sk = txt(tags.get('Strategy'))
                    if sk in self.st:
                        s = re.sub(r'\[[^\]]*\]', ' ', self.st[sk][0]).strip()
                        n = len([x for x in re.split(r'(?<=[.!?])\s+', s) if x.strip()])
                        if n > 2:
                            o('R9-T4', rn, t, 'Strategy has %d sentences (one or two)' % n)
        # every text of the batch's GameText files
        mine = set()
        for p in bt.files:
            if HV.kind_of(p) == 'TEXT':
                mine.add(self.ctx.relname(p))
        for key, (eng, rn) in self.st.items():
            if rn not in mine:
                continue
            bad = []
            if '%' in eng:
                bad.append('a percent sign (write "percent")')
            for ch in '<>&':
                if ch in eng:
                    bad.append('"%s"' % ch)
            for ch, nm in BAD_CHARS.items():
                if ch in eng:
                    bad.append(nm)
            if bad:
                o('R9-T2', rn, key, 'text holds %s' % ', '.join(sorted(set(bad))))

    # ---------------------------------------------------------------- art
    def art(self, bt):
        o, b = self.o, bt.code
        p = os.path.join(bt.root, 'art_%s.tsv' % b)
        need = collections.OrderedDict()
        for i in self.buildings(bt):
            t = i['type']
            if t.startswith('BUILDING_HZ_'):
                need[('hz_' + t[len('BUILDING_HZ_'):].lower(), 'icon')] = t
            if bclass(i['tags']) == 'WW':
                mv = txt(i['tags'].get('MovieDefineTag')) or ''
                base = R8M.movie_suffix_ok(mv, b) or mv
                nm = base[len('ART_DEF_MOVIE_HZ_'):].lower() if base.startswith('ART_DEF_MOVIE_HZ_') else \
                    t[len('BUILDING_HZ_'):].lower()
                need[('hz_' + nm, 'splash')] = t
        bon = [i for i in bt.entries.get('BonusInfo', []) if not i['merge']]
        br_names = []
        for i in bon:
            nm = i['type'][len('BONUS_HZ_'):].lower() if i['type'].startswith('BONUS_HZ_') else i['type'].lower()
            if b == 'BR':
                br_names.append((nm, i['type']))
            else:
                need[('hz_' + nm, 'icon')] = i['type']
        # buttons the XML points at (BR's art defines)
        for (aid, kind), what in R8M.art_needs(b, [x for x in bt.files if 'artdefines' in x.lower()], []).items():
            need.setdefault((aid, kind), what)
        if not os.path.exists(p):
            if need:
                o('R9-A1', b, '', 'art_%s.tsv is missing (%d pictures needed)' % (b, len(need)))
            return
        rn = self.ctx.relname(p)
        try:
            head = io.open(p, encoding='utf-8-sig').readline().rstrip('\r\n').split('\t')
        except OSError:
            head = []
        if head[:4] != ['id', 'kind', 'subject', 'brief']:
            o('R9-A1', rn, '', 'header is %s; "id kind subject brief"' % ' '.join(head))
        have = collections.defaultdict(set)
        for r in hz_r9.read_tsv(p) or []:
            aid, kind = r.get('id', ''), r.get('kind', '')
            if not re.match(r'^hz_[a-z0-9]+(_[a-z0-9]+)*$', aid):
                o('R9-A3', rn, aid or '?', 'id must be lower-case hz_<name>')
                continue
            if kind not in R8M.ART_KINDS8:
                o('R9-A3', rn, aid, 'kind %r is not one of %s' % (kind, ', '.join(R8M.ART_KINDS8)))
                continue
            if kind in have[aid]:
                o('R9-A3', rn, aid, '%s requested twice' % kind)
            have[aid].add(kind)
            if b == 'BI' and kind == 'glyph':
                o('R9-A3', rn, aid, 'a glyph for a trade good (OP\'s goods have none)')
        for (aid, kind), what in need.items():
            if kind not in have.get(aid, ()):
                o('R9-A2', rn, aid, 'no %s row (for %s)' % (kind, what))
        for nm, t in br_names:
            for kind in ('glyph', 'model'):
                if not any(kind in ks and nm in aid for aid, ks in have.items()):
                    o('R9-A2', rn, t, 'no %s row for the resource (id containing "%s", e.g. hz_%s_%s)'
                      % (kind, nm, {'glyph': 'glyph', 'model': 'bn'}[kind], nm))
        need_ids = set(a for a, k in need)
        for aid, ks in sorted(have.items()):
            for k in ks:
                if k in ('icon', 'splash') and aid not in need_ids and not any(nm in aid for nm, _t in br_names):
                    o('R9-A3', rn, aid, '%s row that nothing of the batch points at' % k)

    # ---------------------------------------------------------------- names
    def names(self):
        try:
            import names_r9
            N = names_r9.N
        except Exception as e:
            RUN['notes'].append('name index not available: %s' % e)
            return
        if '_ix' not in RUN:
            ix, _b = names_r9.build_index(skip=None)
            RUN['_ix'] = ix
        ix = RUN['_ix']
        for bt in self.batches:
            for k in ('BuildingInfo', 'BonusInfo', 'ImprovementInfo', 'BuildInfo'):
                for i in bt.entries.get(k, []):
                    if i['merge']:
                        continue
                    nm = self.name(i)
                    if not nm:
                        continue
                    key = N.keyof(nm)
                    if not key:
                        continue
                    t = i['type']
                    dkey = txt(i['tags'].get('Description'))
                    hits = []
                    for j in ix.by_key.get(key, ()):
                        r = ix.recs[j]
                        if r[3] == t or dkey == 'TXT_KEY_' + (r[3] or ''):
                            continue
                        if r[4] == 'plan':
                            continue
                        if r[4] == 'staged' and r[5] == bt.code:
                            continue
                        if r[4] == 'live' and '_HZ_' not in (r[3] or '') and 'Horizons' not in (r[5] or ''):
                            continue        # the mod's own names: the live validator reports them
                        hits.append(r)
                    for r in hits[:4]:
                        self.o('R9-N1', i['rn'], t, 'name "%s" is also %s %s "%s" (%s %s)'
                               % (nm, r[2], r[3], r[1], r[4], r[5]))


_orig_run = R9.run


def _run_with_bg(self):
    for bt in self.batches:
        if bt.code == 'BG':
            self.prepare_bg(bt)
    _orig_run(self)


R9.run = _run_with_bg


# ============================================================================ the rule table as text
NOTES_MD = r'''
## How to run

    python HZ\tools\validate_r9.py HZ\staging\<B> [HZ\staging\<B2> ...]     about 30 s
    python HZ\tools\validate_r9.py --rules | --rules-md                     this table
    python HZ\tools\names_r9.py "Name" | TYPE | TYPE="Name" | --batch <B> [--mine <B>]
    python HZ\tools\slots_check_r9.py                                       the whole round
    python HZ\tools\selftest_r9.py                                          the proof (fixtures\)
    python HZ\tools\build_refs_r9.py        rebuild the judging base after the game changes

The last line is `ERRORS: n  WARNINGS: m`; exit code 1 on any ERROR. ERROR = must be fixed; WARN = fix or accept
consciously (say so in notes_<B>.md); REVIEW = no mechanical check, the reviewer judges; INFO = how the tool works.
A line `R9-.. TOOL FAULT` means the tool is wrong: say so in your notes and go on.
'''


def rules_text(md=False):
    out = []
    if md:
        out.append('# Round 9 validator - the rules\n')
        out.append('Written by `python validate_r9.py --rules-md` from the rule table in `validate_r9.py` (do not edit '
                   'by hand; the notes below the table come from `VALIDATOR_R9_notes.md`). The live validator '
                   '(`tools\\hz_validate.py`) with round 7\'s and round 8\'s additions (`tools\\validate_r8.py`) runs '
                   'first, unchanged except for the filter named in R9-BASE and the notes; then the rules below. Every '
                   'message carries its rule id.\n')
        out.append('| id | level | rule | guide section |')
        out.append('|---|---|---|---|')
        for rid, (lvl, sec, text) in RULES.items():
            out.append('| %s | %s | %s | %s |' % (rid, lvl, text.replace('|', '/'), sec.replace('|', '/')))
        out.append(NOTES_MD)
    else:
        for rid, (lvl, sec, text) in RULES.items():
            out.append('%-8s %-6s %s  [guide %s]' % (rid, lvl, text, sec))
    return '\n'.join(out) + '\n'


# ============================================================================ main
def main(argv):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    if '--rules' in argv:
        print(rules_text())
        return 0
    if '--rules-md' in argv:
        p = os.path.join(HERE, 'VALIDATOR_R9.md')
        tmp = p + '.tmp'
        with io.open(tmp, 'w', encoding='utf-8', newline='\n') as f:
            f.write(rules_text(md=True))
            extra = os.path.join(HERE, 'VALIDATOR_R9_notes.md')
            if os.path.exists(extra):
                f.write('\n' + io.open(extra, encoding='utf-8').read())
        os.replace(tmp, p)
        print('wrote %s (%d rules)' % (p, len(RULES)))
        return 0
    roots = [a for a in argv if not a.startswith('--')]
    if not roots:
        print(__doc__)
        return 2
    for r in roots:
        if not os.path.isdir(r):
            print('no such folder: %s' % r)
            return 2
    V8.RUN['plan'] = V8.hz_r8.load_tech_plan()[0]
    buf = io.StringIO()
    real = sys.stdout
    sys.stdout = buf
    try:
        HV.main(argv)
    finally:
        sys.stdout = real
    lines = buf.getvalue().rstrip('\n').split('\n')
    lines = [x for x in lines if not x.startswith('ERRORS:')]
    print('\n'.join(lines))
    print('round 9: judged against the installed game with rounds 1-8 (R9-BASE); batches %s; %d rules '
          '(validate_r9.py --rules)' % (' '.join(RUN['batches']) or 'none of BS..BQ', len(RULES)))
    for n in RUN['notes']:
        print('round 9 note: ' + n)
    rep = V8.RUN.get('rep')
    ne = rep.count('ERROR') if rep else 0
    nw = rep.count('WARN') if rep else 0
    print('ERRORS: %d  WARNINGS: %d' % (ne, nw))
    return 1 if ne else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
