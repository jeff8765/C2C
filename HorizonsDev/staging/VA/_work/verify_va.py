# -*- coding: ascii -*-
"""Checker for Horizons batch VA (round 8 "Crescendo"): the staged civic files against the LIVE game XML (rounds 1-7
installed, round 7's civics and its category Justice included) and the round's rules.
Copied from round 7's staging\\TV\\_work\\verify_tv.py and adapted: no new civic option in this batch (rule E keeps
only "no tech-less civic in an old option"), the plan is content\\r8\\CIVICS_PLAN_R8.tsv, the names table is
content\\r8\\names_existing_r8.tsv, technologies of the round come from content\\r8\\TECH_DRAFT_R8.tsv / TECH_PLAN_R8.tsv,
attitude reason texts may carry the live placeholder  %D1_AttitudeChange:  and rule L reads round 7's Justice civics
(the category has no core civic).

    python verify_va.py            all checks; ends with  ERRORS: n   WARNINGS: m
    python verify_va.py --tables   also writes compare_VA.txt (every category with its live civics and the new ones side
                                   by side, plus a rough estimate of the AI's rating by the formulas of
                                   CvPlayerAI::AI_civicValue), compare_VA.md (the short form) and ..\\notes_VA.md
                                   (notes_VA.src.md with its two generated tables filled in)

It reads the GENERATED files (not the generator's table), so it is an independent check of what will be installed.
Read-only outside staging\\VA\\_work. Rules checked (AUTHOR_BRIEF_R8 "Civics", ROUND8_GUIDE 10, ROUND7_GUIDE "Civics",
ENGINE_FACTS_R7_CIVIC):
  A  files present, ASCII, well-formed; the text file validates against Civ4GameText.xsd and holds only Tag + English
  B  every tag is on the whitelist (ENGINE_FACTS_R7_CIVIC recommendation a) and every element path is one that live
     civics use (the live shape); nothing from the "Do NOT use" list, and not SpecialistCommercePercentChanges (ruled
     out on 2026-11-14, see FORBIDDEN_WHY); no tag twice; positional lists complete
  C  every type name resolves against the LIVE XML, exactly: buildings, units, unit combats, specialists, improvements,
     hurries, upkeeps, flavours, properties, civics, civic options; property lines only in the live constant form
  D  TechPrereq is a live ENABLED technology or a TECH_HZ_* of the round's plan
  E  CivicOptionType present and known; the new option has exactly one tech-less civic, it is the first of the option
     and carries no upkeep, no anarchy weight and no effect tag; no tech-less civic in an old option
  F  no entry for a live civic; Types unique, CIVIC_HZ_*, not used by anything live or by another staged batch
  G  the plan (CIVICS_PLAN_R8.tsv): the 14 VA rows, with Type, option, display name and technology
  H  texts: keys complete and not live, ASCII, no percent sign / angle brackets / ampersand, pedia 90-150 words,
     strategy one or two sentences without digits; display names not used by anything in the game
  I  value ranges of the whitelist table, by era class (early = Prehistoric to Classical, middle = Medieval to
     Industrial, late = Atomic and later) -> WARNING; the per-era live table of section 3 -> NOTE
  J  art_TV.tsv: one icon row per civic, id hz_civic_<name>
  K  design rules: an upkeep on every civic but the default, 2 to 4 effect lines (a maintenance line counted
     separately as part of the price), iInflation 0, growth above -100, iAIWeight on every property civic,
     at least one line the AI can see
  L  anarchy (coordinator's rule after stage 1 in the real game, 2026-11-14): only the effect-free default of the new
     option is free to adopt; every other civic of a live option has the iAnarchyLength that is most common among
     the non-default live civics of that option (zero not counted; on a tie the smaller value), every other civic
     of the new option at least 1
  M  iAIWeight: 2 to 10 as before; any other value only for a civic of BENCH_WEIGHTS; a civic listed there has
     exactly the weight listed, whatever its size
"""
import os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import live_va as L
from lxml import etree

TV = L.VA                  # the batch folder (name kept from the round-7 original)
HZ = L.HZ
R7 = os.path.join(HZ, 'content', 'r7')
R8 = os.path.join(HZ, 'content', 'r8')
BATCH = 'VA'
F_CIV = os.path.join(TV, 'Modules', 'Horizons', 'Horizons_VA_CIV4CivicInfos.xml')
F_TXT = os.path.join(TV, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_VA_CIV4GameText.xml')
F_ART = os.path.join(TV, 'art_VA.tsv')
NEW_OPTION = None           # this batch adds no civic option
JUSTICE = 'CIVICOPTION_HZ_JUSTICE'   # round 7's category (installed): every Justice civic needs a crime line
ATTITUDE_PREFIX = 'TXT_KEY_CIVIC_ATTITUDE_HZ_VA_'
ATTITUDE_FORM = re.compile(r'^%D1_AttitudeChange: "[^"%<>&]+"$')    # the live form, Civics_CIV4GameText.xml:1218

ERAS = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION', 'NANOTECH',
        'TRANSHUMAN', 'GALACTIC']
PLAN_ERA = {'STELLAR': 'GALACTIC'}  # the plan writes the display name of the last era


def era_class(era):
    i = ERAS.index(era)
    return 0 if i <= 2 else (1 if i <= 5 else 2)          # early / middle / late


# ------------------------------------------------------------------------------------------------ whitelist (ENGINE_FACTS a)
IDENTITY = ['CivicOptionType', 'Type', 'Description', 'Civilopedia', 'Strategy', 'Button', 'TechPrereq']
META = ['Upkeep', 'iAnarchyLength', 'iAIWeight', 'Flavors', 'WeLoveTheKing']
REV = ['iRevIdxLocal', 'iRevIdxNational', 'iRevIdxSwitchTo', 'iRevDemocracyLevel', 'iRevLaborFreedom', 'iRevReligiousFreedom',
       'iRevEnvironmentalProtection', 'bCanDoElection', 'bCommunism']
EFFECT = ['YieldModifiers', 'CapitalYieldModifiers', 'TradeYieldModifiers', 'CommerceModifiers', 'CapitalCommerceModifiers',
          'iDistanceMaintenanceModifier', 'iNumCitiesMaintenanceModifier', 'iHomeAreaMaintenanceModifier',
          'iOtherAreaMaintenanceModifier', 'iCorporationMaintenanceModifier', 'iCivicHappiness', 'iExtraHealth',
          'iWarWearinessModifier', 'BuildingHappinessChanges', 'BuildingHealthChanges', 'BuildingProductionModifiers',
          'UnitProductionModifiers', 'UnitCombatProductionModifiers', 'iMilitaryProductionModifier', 'iFreeExperience',
          'iGreatPeopleRateModifier', 'iGreatGeneralRateModifier', 'iWorkerSpeedModifier', 'iImprovementUpgradeRateModifier',
          'iTradeRoutes', 'iForeignTradeRouteModifier', 'iPopulationgrowthratepercentage', 'iFreeUnitUpkeepMilitaryPopPercent',
          'iFreeUnitUpkeepCivilianPopPercent', 'iInflation', 'Hurrys', 'SpecialistValids', 'FreeSpecialistCounts', 'iFreeSpecialist',
          'SpecialistExtraCommerces', 'ImprovementYieldChanges', 'iStateReligionHappiness',
          'iNonStateReligionHappiness', 'iStateReligionGreatPeopleRateModifier', 'iStateReligionUnitProductionModifier',
          'iStateReligionBuildingProductionModifier', 'iStateReligionFreeExperience', 'bStateReligion', 'bNoNonStateReligionSpread',
          'iLargestCityHappiness', 'iHappyPerMilitaryUnit', 'iCivicPercentAnger', 'iNationalCaptureProbabilityModifier',
          'iNationalCaptureResistanceModifier', 'bNoForeignTrade', 'bNoCorporations', 'bNoForeignCorporations', 'iMaxConscript',
          'bUpgradeAnywhere', 'iExpInBorderModifier', 'PropertyManipulators', 'CivicAttitudeChanges', 'iAttitudeShareMod']
FORBIDDEN = ['iLandmarkHappiness', 'iCorporationSpreadRate', 'iEnslavementChance', 'iFreedomFighterChange', 'bFreedomFighter',
             'Categories', 'fRevIdxDistanceMod', 'iCityLimit', 'iCityOverLimitUnhappy', 'bMilitaryFoodProduction', 'bPolicy',
             'BonusMintedPercents', 'BonusCommerceModifiers', 'BuildingCommerceChanges', 'TerrainYieldChanges',
             'ImprovementHappinessChanges', 'ImprovementHealthPercentChanges', 'SpecialistYieldPercentChanges',
             'iReligionSpreadRate', 'iDistantUnitSupportCostModifier', 'bNoUnhealthyPopulation', 'bBuildingOnlyHealthy',
             'bAllReligionsActive', 'bBansNonStateReligions',
             'SpecialistCommercePercentChanges']
# Tags that are on the whitelist of the engine notes but were ruled out afterwards, with the reason.
FORBIDDEN_WHY = {
    # Found by author TI, ruled by the coordinator on 2026-11-14; both places read by me. The engine books the tag two
    # ways: at the civic switch CvPlayer::changeSpecialistCommercePercentChanges (CvPlayer.cpp:27757-27774) adds
    # specialists x value in hundredths to every city, while every later specialist change goes through
    # CvCity::processSpecialist (CvCity.cpp:5244-5263), which books base x (100 + value). After LEAVING such a civic a
    # city keeps a difference for every specialist assigned while it ran, until the next modifier recalculation.
    'SpecialistCommercePercentChanges': 'the engine books it two ways (CvPlayer.cpp:27757-27774 against CvCity.cpp:5244-5263): '
                                        'a city keeps a difference after the civic is left; use SpecialistValids or '
                                        'SpecialistExtraCommerces',
}
WHITELIST = set(IDENTITY + META + REV + EFFECT)
# iAIWeight set from the bench (the only place for a value outside 2..10): the number and its reason; a civic listed
# here must have exactly this weight. Source: stage 1 in the real game, 2026-11-14
# (HorizonsDev\bench\TAPESTRY_TESTS.md, findings F4 and F5; bench\out\r7a\civic_ai.tsv = CyPlayer.AI_civicValue of every
# civic for a two-city test empire with every technology; bench\out\r7late\logs\BBAI.log = the AI's own ratings at
# an Industrial-era start). The engine adds weight x cities to its rating (CvPlayerAI.cpp:13150). _work\bench_ai.py
# prints the medians behind the two positive weights; the coordinator cut those two from 42 and 17 to a cautious first
# step the same evening (a weight counts per city, and the figures come from a two-city empire).
BENCH_WEIGHTS = {}          # batch VA: no weight has been set from a bench run yet (round 7's three stay in TV)
MAINT = ('iDistanceMaintenanceModifier', 'iNumCitiesMaintenanceModifier')
# lines AI_civicValue has no term for (ENGINE_FACTS section 4, "Ignored")
AI_BLIND = set(['PropertyManipulators', 'iHomeAreaMaintenanceModifier', 'iOtherAreaMaintenanceModifier', 'iForeignTradeRouteModifier',
                'iNationalCaptureProbabilityModifier', 'iNationalCaptureResistanceModifier', 'SpecialistValids',
                'bStateReligion', 'bNoNonStateReligionSpread'])

# sane ranges of the whitelist table: (lo, hi) for one range, or [(lo, hi) early, middle, late]
# Penalties: the table names the BONUS range; a trade-off in the other direction is accepted down to the live values
# quoted in the same table ("trade-off lines -2..-20", military production to -20 as Pacifism, great people to -10 as
# Caste System / Technocracy). Whatever leaves these ranges is printed as a WARNING and must be justified in the notes.
RANGES = {
    'iAnarchyLength': [(1, 1), (1, 2), (1, 3)],
    'YieldModifiers': [(-5, 4), (-5, 6), (-5, 10)],
    'CapitalYieldModifiers': [(1, 5), (3, 5), (5, 15)],
    'TradeYieldModifiers': [(0, 4), (0, 5), (0, 10)],
    'CommerceModifiers': [(-5, 5), (-5, 7), (-20, 10)],
    'CapitalCommerceModifiers': [(-5, 5), (-5, 5), (-5, 10)],
    'iDistanceMaintenanceModifier': (-15, 20),
    'iNumCitiesMaintenanceModifier': (-15, 20),
    'iHomeAreaMaintenanceModifier': [(1, 5), (3, 10), (5, 20)],
    'iOtherAreaMaintenanceModifier': [(1, 5), (3, 10), (5, 20)],
    'iCorporationMaintenanceModifier': (-50, 30),
    'iCivicHappiness': [(-2, 3), (-2, 3), (-2, 8)],
    'iExtraHealth': (-2, 3),
    'iWarWearinessModifier': [(-20, 20), (-20, 20), (-50, 100)],
    'BuildingHappinessChanges': (-3, 3),
    'BuildingHealthChanges': (-3, 3),
    'BuildingProductionModifiers': (5, 20),
    'UnitProductionModifiers': (10, 20),
    'UnitCombatProductionModifiers': (10, 20),
    'iMilitaryProductionModifier': (-20, 20),
    'iFreeExperience': [(1, 2), (3, 7), (3, 10)],
    'iGreatPeopleRateModifier': (-10, 25),
    'iGreatGeneralRateModifier': (5, 35),
    'iWorkerSpeedModifier': [(5, 20), (5, 20), (5, 40)],
    'iImprovementUpgradeRateModifier': (3, 20),
    'iTradeRoutes': [(1, 1), (1, 1), (1, 2)],
    'iForeignTradeRouteModifier': [(5, 20), (5, 20), (5, 35)],
    'iPopulationgrowthratepercentage': (-25, 50),
    'iFreeUnitUpkeepMilitaryPopPercent': (10, 45),
    'iFreeUnitUpkeepCivilianPopPercent': (10, 45),
    'iInflation': (0, 0),
    'FreeSpecialistCounts': (1, 2),
    'iFreeSpecialist': (1, 2),
    'SpecialistExtraCommerces': (0, 1),
    'ImprovementYieldChanges': (0, 1),
    'iStateReligionHappiness': (1, 3),
    'iNonStateReligionHappiness': (-1, 1),
    'iStateReligionGreatPeopleRateModifier': (-20, 20),   # VA: a penalty down to the live -20 of Antireligion
                                                          # (CIV4CivicInfos.xml, CIVIC_ANTIRELIGION) is accepted
    'iStateReligionUnitProductionModifier': (5, 20),
    'iStateReligionBuildingProductionModifier': (5, 20),
    'iStateReligionFreeExperience': (1, 3),
    'iLargestCityHappiness': (-2, 2),
    'iHappyPerMilitaryUnit': (-1, 1),
    'iCivicPercentAnger': (-25, 20),
    'iNationalCaptureProbabilityModifier': [(-30, 30), (-30, 30), (-100, 100)],
    'iNationalCaptureResistanceModifier': [(-30, 30), (-30, 30), (-100, 100)],
    'iMaxConscript': (2, 7),
    'iExpInBorderModifier': (10, 50),
    'iAttitudeShareMod': (-1, 1),
    'CivicAttitudeChanges': (-3, 5),
    'iAIWeight': (2, 10),
    'Flavors': (0, 10),
    'iRevIdxLocal': (-3, 5),
    'iRevIdxNational': (-3, 3),
    'iRevIdxSwitchTo': (-200, 100),
}
PROP_RANGES = {   # property -> early / middle / late
    'PROPERTY_CRIME': [(-10, 5), (-10, 5), (-25, 5)],
    'PROPERTY_EDUCATION': [(2, 7), (2, 7), (2, 25)],
    'PROPERTY_DISEASE': [(-4, 5), (-4, 5), (-4, 5)],
    'PROPERTY_AIR_POLLUTION': [(2, 5), (-25, 5), (-50, 5)],
    'PROPERTY_WATER_POLLUTION': [(2, 5), (-25, 5), (-50, 5)],
}
# section 3 of the engine notes: what live civics of each era use
ERA_UPKEEP = {'PREHISTORIC': ['LOW'], 'ANCIENT': ['LOW', 'MEDIUM'], 'CLASSICAL': ['MEDIUM', 'LOW'], 'MEDIEVAL': ['MEDIUM', 'LOW'],
              'RENAISSANCE': ['MEDIUM', 'HIGH'], 'INDUSTRIAL': ['HIGH'], 'ATOMIC': ['HIGH', 'MEDIUM'], 'INFORMATION': ['HIGH'],
              'NANOTECH': ['HIGH', 'EXTREME'], 'TRANSHUMAN': ['HIGH'], 'GALACTIC': ['EXTREME', 'HIGH']}
ERA_YIELD = {'PREHISTORIC': 3, 'ANCIENT': 4, 'CLASSICAL': 6, 'MEDIEVAL': 5, 'RENAISSANCE': 6, 'INDUSTRIAL': 5, 'ATOMIC': 7,
             'INFORMATION': 6, 'NANOTECH': 5, 'TRANSHUMAN': 10, 'GALACTIC': 20}
ERA_COMMERCE = {'PREHISTORIC': 2, 'ANCIENT': 5, 'CLASSICAL': 5, 'MEDIEVAL': 5, 'RENAISSANCE': 7, 'INDUSTRIAL': 6, 'ATOMIC': 7,
                'INFORMATION': 7, 'NANOTECH': 20, 'TRANSHUMAN': 15, 'GALACTIC': 25}
ERA_MAINT = {'PREHISTORIC': (5, 25), 'ANCIENT': (5, 25), 'CLASSICAL': (2, 20), 'MEDIEVAL': (-5, 20), 'RENAISSANCE': (-10, 20),
             'INDUSTRIAL': (10, 20), 'ATOMIC': (5, 20), 'INFORMATION': (10, 15), 'NANOTECH': (-50, 10), 'TRANSHUMAN': (-15, 15),
             'GALACTIC': (-10, 60)}


# ------------------------------------------------------------------------------------------------ report
class Report(object):
    def __init__(self):
        self.rows = []

    def add(self, level, where, msg):
        self.rows.append((level, where, msg))

    def err(self, where, msg):
        self.add('ERROR', where, msg)

    def warn(self, where, msg):
        self.add('WARN', where, msg)

    def note(self, where, msg):
        self.add('NOTE', where, msg)

    def n(self, level):
        return sum(1 for r in self.rows if r[0] == level)


def kids(el):
    return [c for c in el if L.ln(c) is not None]


def paths(entry):
    """(path, element) for every descendant of an entry"""
    stack = [(entry, '')]
    while stack:
        cur, p = stack.pop()
        for c in kids(cur):
            p2 = (p + '/' + L.ln(c)) if p else L.ln(c)
            yield p2, c
            if len(c):
                stack.append((c, p2))


def parse_strict(path, rep, name):
    if not os.path.isfile(path):
        rep.err(name, 'file is missing')
        return None
    raw = open(path, 'rb').read()
    try:
        raw.decode('ascii')
    except UnicodeDecodeError as e:
        rep.err(name, 'non-ASCII byte at line %d' % (raw.count(b'\n', 0, e.start) + 1))
    if b'\r' in raw:
        rep.note(name, 'file has CR line ends')
    try:
        return etree.parse(path, etree.XMLParser(remove_comments=True, resolve_entities=False)).getroot()
    except etree.XMLSyntaxError as e:
        rep.err(name, 'XML is not well-formed: %s' % e)
        return None


def civic_dict(e):
    """entry element -> OrderedDict tag -> element (first occurrence), plus the list of duplicates"""
    d = collections.OrderedDict()
    dup = []
    for c in kids(e):
        n = L.ln(c)
        if n in d:
            dup.append(n)
        else:
            d[n] = c
    return d, dup


def ints(el):
    return [int((c.text or '0').strip()) for c in kids(el)]


def pair_list(el):
    """[(type text, value int)] of a positional pair list"""
    out = []
    for item in kids(el):
        cs = kids(item)
        if len(cs) >= 2:
            try:
                out.append(((cs[0].text or '').strip(), int((cs[1].text or '0').strip())))
            except ValueError:
                out.append(((cs[0].text or '').strip(), None))
    return out


def prop_list(el):
    out = []
    for ps in kids(el):
        try:
            v = int(L.kidtxt(ps, 'iAmountPerTurn', ''))
        except ValueError:
            v = None
        out.append((L.kidtxt(ps, 'PropertyType', ''), v, ps))
    return out


def words(s):
    return len(s.split())


def sentences(s):
    return len(re.findall(r'[.!?](\s|$)', s))


def read_tsv(path):
    rows = []
    with open(path, encoding='utf-8') as f:
        head = f.readline().rstrip('\r\n').split('\t')
        for line in f:
            if line.strip():
                rows.append(dict(zip(head, line.rstrip('\r\n').split('\t'))))
    return head, rows


# ------------------------------------------------------------------------------------------------ the AI's rating, roughly
SCEN = [  # label, cities, citizens per city, era index (Ancient 1 ... Atomic 6 ... Transhuman 9)
    ('6 cities x 8', 6, 8, 2),
    ('15 x 15', 15, 15, 4),
    ('40 x 25', 40, 25, 6),
    ('40 x 30 Transhuman', 40, 30, 9),     # VA: most of the batch is Transhuman / Stellar
]
UPKEEP_PCT = {'UPKEEP_LOW': (6, 20), 'UPKEEP_MEDIUM': (12, 40), 'UPKEEP_HIGH': (24, 60), 'UPKEEP_EXTREME': (48, 80)}


def happy_value(n):
    if n > 0:
        return 250 if n >= 5 else 100 * n - 10 * n * n
    return 100 * n


def ai_estimate(d, C, pop, era, tight):
    """Rough copy of CvPlayerAI::AI_civicValue (Sources\\CvPlayerAI.cpp:13084-15248) for a peaceful AI without the
    Revolution option. d = tag -> element. Assumptions (not from the game): average production multiplier 120 percent,
    warmonger factor 100 percent, 3 military units and 1 worker per city, commerce weights gold 100 / research 120 /
    culture 60 / espionage 12, capital tile yields 40 / 30 / 50, the state religion in 7 of 10 cities and one other
    religion per city, a named building in half the cities, half a tile per city of every named improvement, leader
    flavours 0 (the flavour term is listed apart). tight = every city at net happiness 0 (else a surplus of 5).
    The draft (14180-14205) is counted as at peace, for a conscript as strong as the best land unit yet built, on a
    standard world: (cities + 10) x 0.5 x 100 / 75. (In a test empire that owns every technology while the world has
    built only early units this term alone is about 1,100 - bench r7a - which is why every civic with a draft
    stands near 1,200 in civic_ai.tsv.)
    Not estimated: health lines, corporation lines, attitude lines, the state-religion production family, buildings
    that a civic allows (13749-13906).
    Lines of CvPlayerAI.cpp behind each term: base 6 per city and iAIWeight 13150; upkeep x 0.8 13159; great people 13167;
    great generals 13170-13178; maintenance 13179-13186; free experience 13199; unit combat / building / unit production
    13535, 13548; growth 13619; free specialists 13733, 14233; war weariness 14225; yields 14247-14280 (improvements
    14265); commerce 14301-14322 (per specialist 14310); happiness 14340-14428 with the capped quadratic of 13069-13081;
    building happiness 14470-14490; trade routes 14815-14831.
    """
    P = C * pop

    def i(tag):
        el = d.get(tag)
        try:
            return int((el.text or '0').strip()) if el is not None else 0
        except ValueError:
            return 0

    def lst(tag, n):
        el = d.get(tag)
        v = ints(el) if el is not None else []
        return (v + [0] * n)[:n]
    v = 6.0 * C + i('iAIWeight') * C
    up = d.get('Upkeep')
    if up is not None and (up.text or '').strip() in UPKEEP_PCT:
        pp, cp = UPKEEP_PCT[up.text.strip()]
        v -= 0.8 * max(1, max(0, (P - 8) * pp // 100) + max(0, (C - 1) * cp // 100))
    v += i('iGreatPeopleRateModifier') * C / 10.0
    gg = 100 - 1000.0 / (10 + min(100, 3 * C))
    v += i('iGreatGeneralRateModifier') * gg / 10 + i('iDomesticGreatGeneralRateModifier') * gg / 20
    v -= (i('iDistanceMaintenanceModifier') + i('iNumCitiesMaintenanceModifier')) * max(0, C - 3) / 8.0
    if i('iFreeExperience') > 0:
        v += i('iFreeExperience') * P * 12 / 100.0 * 1.2
    v += i('iWorkerSpeedModifier') * C / 15.0
    v += i('iImprovementUpgradeRateModifier') * C / 50.0
    v += i('iMilitaryProductionModifier') * C / 500.0 * 100 / 100
    v += i('iFreeUnitUpkeepCivilian') / 2.0 + i('iFreeUnitUpkeepMilitary') / 2.0
    v += i('iFreeUnitUpkeepCivilianPopPercent') * P / 200.0 + i('iFreeUnitUpkeepMilitaryPopPercent') * P / 300.0
    v -= i('iMilitaryUnitUpkeepMod') * 3 * C
    for tag, f in (('UnitCombatProductionModifiers', 2 / 3.0), ('BuildingProductionModifiers', 0.4), ('UnitProductionModifiers', 0.4)):
        if d.get(tag) is not None:
            v += sum((n or 0) for t, n in pair_list(d[tag])) * f
    g = i('iPopulationgrowthratepercentage')
    if g:
        v += -g * 0.30 * (era * 2 + 3)          # 15 turns to grow, happiness factor 2, normalised per city by the DLL
    a = i('iAttitudeShareMod')
    v += a * (4 if a < 0 else 3)
    if d.get('FreeSpecialistCounts') is not None:
        v += sum(max(0, n or 0) for t, n in pair_list(d['FreeSpecialistCounts'])) * 12 * C
    v += i('iFreeSpecialist') * 12 * C
    el = d.get('SpecialistCommercePercentChanges')
    if el is not None:
        for item in kids(el):
            for sub in kids(item):
                if len(sub):
                    v += sum(ints(sub)) * P / 500.0
    v -= i('iWarWearinessModifier') * C / 50.0
    y = lst('YieldModifiers', 3)
    cy = lst('CapitalYieldModifiers', 3)
    ty = lst('TradeYieldModifiers', 3)
    imp = [0.0, 0.0, 0.0]
    el = d.get('ImprovementYieldChanges')
    if el is not None:
        for item in kids(el):
            for sub in kids(item):
                if len(sub):
                    iy = (ints(sub) + [0, 0, 0])[:3]
                    for k in range(3):
                        imp[k] += 1.2 * iy[k] * (0.5 * C + C / 2.0)
    capy = (40, 30, 50)
    mult = (3.0, 2.0, 4 / 3.0)
    for k in range(3):
        v += (y[k] * C / 2.0 + cy[k] * capy[k] / 80.0 + ty[k] * C / 11.0 + imp[k]) * mult[k]
    c = lst('CommerceModifiers', 4)
    cc = lst('CapitalCommerceModifiers', 4)
    se = lst('SpecialistExtraCommerces', 4)
    w = (1.0, 1.2, 0.6, 0.6)
    for k in range(4):
        t = c[k] * C / 3.0 + cc[k] / 2.0
        if k == 3:
            t *= 0.2
        t += se[k] * P / 15.0
        v += t * w[k]
    v += i('iTradeRoutes') * 2 * C
    if i('iMaxConscript') > 0:
        v += (C + 10) * 0.5 * 100 / 75.0
    # happiness: per city the change in the capped quadratic, times 3 / 25, times cities
    dh = float(i('iCivicHappiness'))
    dh += i('iStateReligionHappiness') * 0.7 + i('iNonStateReligionHappiness') * 1.0 + i('iHappyPerMilitaryUnit') * 2
    dh -= i('iCivicPercentAnger') * pop / 100.0
    dh += i('iLargestCityHappiness') * min(C, 6) / float(C)
    bh = 0.0
    if d.get('BuildingHappinessChanges') is not None:
        vals = [n or 0 for t, n in pair_list(d['BuildingHappinessChanges'])]
        # a chain counts once: take the mean of the named values, in half the cities
        if vals:
            bh = sum(vals) / float(len(vals)) * 0.5
            v += bh * C / 2.0                    # "+0.5 per city that does not yet have that building", for one chain
    dh += bh
    now = 0 if tight else 5
    lo = int(dh // 1)
    frac = dh - lo
    hv = (1 - frac) * (happy_value(now + lo) - happy_value(now)) + frac * (happy_value(now + lo + 1) - happy_value(now))
    v += C * 3 * hv / 25.0
    fl = 0
    if d.get('Flavors') is not None:
        fl = sum(n or 0 for t, n in pair_list(d['Flavors']))
    return v, fl


_OTHER = []        # filled once per process: (types, texts) of the other staged batches
_NAMES = []        # filled once per process: (head, rows) of names_existing_r7.tsv


def other_staged():
    """Civic and civic-option Types and all text keys that the OTHER staged batches define -> ({type: batch}, {key: batch})."""
    if _OTHER:
        return _OTHER[0]
    other_types, other_texts = {}, {}
    stag = os.path.join(HZ, 'staging')
    for b in sorted(os.listdir(stag)):
        if b == BATCH or not os.path.isdir(os.path.join(stag, b)):
            continue
        for base, dirs, files in os.walk(os.path.join(stag, b)):
            for f in files:
                fl = f.lower()
                if not fl.endswith('.xml'):
                    continue
                if not (fl.endswith('_civ4civicinfos.xml') or fl.endswith('_civ4civicoptioninfos.xml') or 'civ4gametext' in fl):
                    continue
                try:
                    r = L.parse(os.path.join(base, f))
                except Exception:
                    continue
                for el in r.iter():
                    n = L.ln(el)
                    if n in ('CivicInfo', 'CivicOptionInfo'):
                        other_types[L.kidtxt(el, 'Type', '')] = b
                    elif n == 'TEXT':
                        other_texts[L.kidtxt(el, 'Tag', '')] = b
    _OTHER.append((other_types, other_texts))
    return _OTHER[0]


def names_table():
    """names_existing_r8.tsv (every Type and display name of the game today, rounds 1-7 included) -> (head, rows); empty
    when the file is missing."""
    if not _NAMES:
        p = os.path.join(R8, 'names_existing_r8.tsv')
        _NAMES.append(read_tsv(p) if os.path.isfile(p) else ([], []))
    return _NAMES[0]


# ------------------------------------------------------------------------------------------------ main
def main(argv):
    rep = Report()
    live = L.Live()
    techs = live.techs()
    plan_draft, plan_final = L.plan_techs()
    plan_techs = dict(plan_draft)
    plan_techs.update(plan_final)

    # ---- A: parse
    rc = parse_strict(F_CIV, rep, 'CivicInfos')
    rt = parse_strict(F_TXT, rep, 'GameText')
    if rc is None or rt is None:
        return finish(rep)
    for root, want, name in ((rc, 'Civ4CivicInfos', 'CivicInfos'), (rt, 'Civ4GameText', 'GameText')):
        if L.ln(root) != want:
            rep.err(name, 'root element is %s, expected %s' % (L.ln(root), want))
    for root, name in ((rc, 'CivicInfos'),):
        if 'x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml' not in (root.tag if isinstance(root.tag, str) else ''):
            rep.err(name, 'root namespace must be x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml (module folder depth)')
    if os.path.isdir(os.path.join(TV, 'Modules', 'Horizons')):
        for f in os.listdir(os.path.join(TV, 'Modules', 'Horizons')):
            if f.lower().endswith('_civ4civicoptioninfos.xml'):
                rep.err(f, 'batch VA adds no civic option: this file must not exist')

    # ---- texts (A, H)
    try:
        sch = etree.XMLSchema(etree.parse(os.path.join(L.XML, 'Schema', 'Civ4GameText.xsd')))
        doc = etree.parse(F_TXT)
        if not sch.validate(doc):
            for e in list(sch.error_log)[:20]:
                rep.err('GameText', 'schema, line %d: %s' % (e.line, e.message))
    except (IOError, OSError, etree.XMLSchemaParseError) as e:
        rep.warn('GameText', 'could not validate against Civ4GameText.xsd: %s' % e)
    texts = collections.OrderedDict()
    for te in kids(rt):
        if L.ln(te) != 'TEXT':
            rep.err('GameText', 'unexpected element <%s> under the root' % L.ln(te))
            continue
        names = [L.ln(c) for c in kids(te)]
        if names != ['Tag', 'English']:
            rep.err('GameText', 'a TEXT entry must hold exactly <Tag> then <English> (found %s)' % ', '.join(names))
            continue
        k = (kids(te)[0].text or '').strip()
        v = kids(te)[1].text or ''
        if k in texts:
            rep.err(k, 'text key defined twice')
        if len(kids(te)[1]):
            rep.err(k, '<English> must be plain text')
        texts[k] = v
    live_texts = live.texts()
    for k, v in texts.items():
        if k in live_texts:
            rep.err(k, 'text key already exists in the game')
        if not v.strip():
            rep.err(k, 'empty text')
        if v != v.strip() or '  ' in v or '\n' in v or '\t' in v:
            rep.err(k, 'stray white space in the text')
        if any(ord(ch) > 126 or ord(ch) < 32 for ch in v):
            rep.err(k, 'non-ASCII or control character')
        attitude = k.startswith(ATTITUDE_PREFIX)
        if attitude:
            # an attitude reason: the live form with its placeholder, nothing else may carry a percent sign
            if not ATTITUDE_FORM.match(v):
                rep.err(k, 'an attitude reason must read %D1_AttitudeChange: "..." (the live form) with no other % < > &')
            body = v.split(':', 1)[1] if ':' in v else v
            for ch in '%<>&[]':
                if ch in body:
                    rep.err(k, 'forbidden character %r' % ch)
        else:
            for ch in '%<>&[]':
                if ch in v:
                    rep.err(k, 'forbidden character %r' % ch)
        if '--' in v:
            rep.err(k, 'double hyphen (a long dash in disguise)')
        if not k.startswith('TXT_KEY_CIVIC_HZ_') and not attitude:
            rep.err(k, 'text key outside the naming rule (TXT_KEY_CIVIC_HZ_* / %s*)' % ATTITUDE_PREFIX)

    # ---- options (E): this batch adds none
    live_options = live.types('civicoption')
    new_options = []

    # ---- live reference sets (C)
    ref = {
        'BuildingType': live.types('building'), 'UnitType': live.types('unit'), 'UnitCombatType': live.types('unitcombat'),
        'SpecialistType': live.types('specialist'), 'ImprovementType': live.types('improvement'), 'HurryType': live.types('hurry'),
        'FlavorType': live.flavors(), 'PropertyType': live.types('property'), 'FeatureType': live.types('feature'),
    }
    live_civics = live.types('civic')
    live_upkeeps = live.types('upkeep')
    binfo = live.infos('building')
    # the live shape: every element path of the core civic file, with the number of uses
    shape = collections.Counter()
    for t, (e, f) in live.infos('civic').items():
        if os.sep + 'Modules' + os.sep in f:
            continue
        for p, c in paths(e):
            shape[p] += 1
    # L: the iAnarchyLength that the non-default live civics of each option have most often (zero not counted). Core
    # civics only - except for an option with no core civic at all (round 7's Justice), where its installed module
    # civics are the live ones.
    core_opts = set(L.kidtxt(e, 'CivicOptionType', '') for t, (e, f) in live.infos('civic').items()
                    if os.sep + 'Modules' + os.sep not in f)
    an_count = collections.defaultdict(collections.Counter)
    for t, (e, f) in live.infos('civic').items():
        o_ = L.kidtxt(e, 'CivicOptionType', '')
        if (os.sep + 'Modules' + os.sep in f and o_ in core_opts) or (L.kidtxt(e, 'TechPrereq', 'NONE') or 'NONE') == 'NONE':
            continue
        if techs.get(L.kidtxt(e, 'TechPrereq', ''), {}).get('disabled'):
            continue                                   # dead content (a civic on a disabled technology)
        try:
            a = int(L.kidtxt(e, 'iAnarchyLength', '0') or 0)
        except ValueError:
            a = 0
        if a > 0:
            an_count[L.kidtxt(e, 'CivicOptionType', '')][a] += 1
    live_anarchy = {}
    for o, cnt in an_count.items():
        top = max(cnt.values())
        live_anarchy[o] = min(k for k, n in cnt.items() if n == top)
    # other staged batches that hold civics (cross-batch collisions)
    other_types, other_texts = other_staged()
    for k in texts:
        if k in other_texts:
            rep.err(k, 'text key is also defined by staged batch %s' % other_texts[k])

    # ---- the plan (G)
    head, plan_rows = read_tsv(os.path.join(R8, 'CIVICS_PLAN_R8.tsv'))
    plan = collections.OrderedDict((r['type'], r) for r in plan_rows if r['batch'] == BATCH)
    names_head, names_rows = names_table()
    name_owner = collections.defaultdict(list)
    type_owner = {}
    for r in names_rows:
        name_owner[r.get('name', '').strip().lower()].append('%s %s' % (r.get('kind', ''), r.get('type', '')))
        type_owner[r.get('type', '')] = r.get('kind', '')
    if not names_rows:
        rep.warn('names', 'names_existing_r8.tsv not found: display names checked against live text only')

    # ---- civics (B-F, I, K)
    civics = []
    container = kids(rc)[0] if kids(rc) else None
    if container is None or L.ln(container) != 'CivicInfos':
        rep.err('CivicInfos', 'missing <CivicInfos>')
        return finish(rep)
    for e in kids(container):
        if L.ln(e) != 'CivicInfo':
            rep.err('CivicInfos', 'unexpected element <%s>' % L.ln(e))
            continue
        d, dup = civic_dict(e)
        t = (d['Type'].text or '').strip() if 'Type' in d else '?'
        civics.append((t, d, e))
        for n in dup:
            rep.err(t, 'tag <%s> appears twice' % n)
    seen = set()
    by_option = collections.OrderedDict()
    used_buildings = collections.OrderedDict()
    for t, d, e in civics:
        w = t
        # F
        if t in seen:
            rep.err(w, 'Type defined twice in this file')
        seen.add(t)
        if t in live_civics:
            rep.err(w, 'this civic is LIVE: a module entry for a live civic merges into it and loses lists (trap 6)')
        if not t.startswith('CIVIC_HZ_'):
            rep.err(w, 'Type must start with CIVIC_HZ_')
        if t in type_owner:
            rep.err(w, 'Type is already used in the game (%s)' % type_owner[t])
        if t in other_types:
            rep.err(w, 'Type is also defined by staged batch %s' % other_types[t])
        # B: whitelist and live shape
        for tag in d:
            if tag in FORBIDDEN_WHY:
                rep.err(w, '<%s> must not be used: %s' % (tag, FORBIDDEN_WHY[tag]))
            elif tag in FORBIDDEN:
                rep.err(w, '<%s> is on the "Do NOT use" list' % tag)
            elif tag not in WHITELIST:
                rep.err(w, '<%s> is not on the whitelist' % tag)
        for p, c in paths(e):
            if shape[p] == 0:
                rep.err(w, 'element path <%s> is not used by any live civic (not the live shape)' % p)
            if not len(c) and (c.text is None or not c.text.strip()):
                rep.err(w, '<%s> is empty' % p)
        for tag, n in (('YieldModifiers', 3), ('CapitalYieldModifiers', 3), ('TradeYieldModifiers', 3), ('CommerceModifiers', 4),
                       ('CapitalCommerceModifiers', 4), ('SpecialistExtraCommerces', 4)):
            if tag in d:
                cs = kids(d[tag])
                want = 'iYield' if n == 3 else 'iCommerce'
                if len(cs) != n or any(L.ln(c) != want for c in cs):
                    rep.err(w, '<%s> must hold exactly %d <%s> values (found %d)' % (tag, n, want, len(cs)))
                elif not any(ints(d[tag])):
                    rep.err(w, '<%s> is all zeros' % tag)
        # identity
        for tag in IDENTITY:
            if tag not in d:
                rep.err(w, 'missing <%s>' % tag)
        opt = (d['CivicOptionType'].text or '').strip() if 'CivicOptionType' in d else ''
        if opt not in live_options and opt not in new_options:
            rep.err(w, 'CivicOptionType %r is not a live option nor the new one (trap 4)' % opt)
        by_option.setdefault(opt, []).append(t)
        for tag, want in (('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_%s_PEDIA' % t), ('Strategy', 'TXT_KEY_%s_STRATEGY' % t)):
            v = (d[tag].text or '').strip() if tag in d else ''
            if v != want:
                rep.err(w, '<%s> must be %s (found %s)' % (tag, want, v or 'nothing'))
            if want not in texts:
                rep.err(w, 'text key %s is missing' % want)
        want = 'Art/Interface/Buttons/Horizons/hz_civic_%s.dds' % t[len('CIVIC_HZ_'):].lower()
        if 'Button' in d and (d['Button'].text or '').strip() != want:
            rep.err(w, '<Button> must be %s' % want)
        # D: technology
        tech = (d['TechPrereq'].text or '').strip() if 'TechPrereq' in d else ''
        era = None
        if tech in ('', 'NONE'):
            tech = 'NONE'
        elif tech in techs:
            if techs[tech]['disabled']:
                rep.err(w, 'TechPrereq %s is a DISABLED technology' % tech)
            era = techs[tech]['era'].replace('C2C_ERA_', '')
        elif tech in plan_techs:
            era = plan_techs[tech]
            if tech not in plan_final:
                rep.note(w, 'TechPrereq %s: in TECH_DRAFT_R8.tsv (Type final), not yet in TECH_PLAN_R8.tsv' % tech)
        else:
            rep.err(w, 'TechPrereq %s is neither a live technology nor a TECH_HZ_* of the plan: the civic would be free from '
                       'turn 0 (trap 3)' % tech)
        if era is not None and era not in ERAS:
            rep.err(w, 'technology era %s is not an era of the game in use' % era)
            era = None
        # G: plan
        row = plan.get(t)
        if row is None:
            rep.err(w, 'not one of the VA rows of CIVICS_PLAN_R8.tsv')
        else:
            if row['option'] != opt:
                rep.err(w, 'plan says option %s, entry says %s' % (row['option'], opt))
            if texts.get('TXT_KEY_' + t) != row['name']:
                rep.err(w, 'plan says display name %r, text file says %r' % (row['name'], texts.get('TXT_KEY_' + t)))
            if row['tech'] != tech:
                rep.warn(w, 'technology differs from the plan (%s, plan %s): needs a reason in the notes' % (tech, row['tech']))
            pera = PLAN_ERA.get(row['era'].upper(), row['era'].upper())
            if era is not None and pera != era:
                rep.warn(w, 'plan says era %s, the technology %s is %s' % (row['era'], tech, era.title()))
        # E: default / upkeep / anarchy
        effects = [k for k in d if k in EFFECT and k != 'iInflation']
        if tech == 'NONE':
            if opt in live_options:
                rep.err(w, 'a tech-less civic in an OLD option would become available to everybody at once')
            extra = [k for k in d if k not in IDENTITY]
            if extra:
                rep.err(w, 'the default of a new option must carry no upkeep, no anarchy weight and no effect tag (found %s)'
                        % ', '.join(extra))
        else:
            if 'Upkeep' not in d:
                rep.err(w, 'no <Upkeep>: every civic but the default has a price')
            elif (d['Upkeep'].text or '').strip() not in live_upkeeps:
                rep.err(w, 'Upkeep %s is not a live upkeep type' % (d['Upkeep'].text or '').strip())
            try:
                an = int((d['iAnarchyLength'].text or '0').strip()) if 'iAnarchyLength' in d else 0
            except ValueError:
                an = -1
            if an < 1:
                rep.err(w, 'iAnarchyLength %d: only the effect-free default of a new option may be free to adopt (rule of '
                           '2026-11-14)' % an)
            elif opt in live_anarchy and an != live_anarchy[opt]:
                rep.err(w, 'iAnarchyLength %d: the live civics of %s have %d (the most common value among the non-default '
                           'ones; rule of 2026-11-14)' % (an, opt, live_anarchy[opt]))
            elif opt not in live_anarchy:
                rep.err(w, 'iAnarchyLength: the option %s has no live non-default civic with an anarchy weight to follow' % opt)
            else:
                rep.note(w, 'iAnarchyLength %d = the most common value of the live civics of %s' % (an, opt.replace('CIVICOPTION_', '')))
        # C: type names in lists
        for p, c in paths(e):
            leaf = p.rsplit('/', 1)[-1]
            v = (c.text or '').strip()
            if len(c):
                continue
            if leaf in ref and '/' in p:
                if v not in ref[leaf]:
                    rep.err(w, '<%s>: %s is not a live %s' % (p, v, leaf[:-4].lower()))
                elif leaf == 'BuildingType':
                    used_buildings.setdefault(v, []).append((t, p.split('/')[0], tech))
            elif p == 'PropertyManipulators/PropertySource/PropertySourceType' and v != 'PROPERTYSOURCE_CONSTANT':
                rep.err(w, 'property source %s: only the live constant form is allowed' % v)
            elif p == 'PropertyManipulators/PropertySource/GameObjectType' and v != 'GAMEOBJECT_CITY':
                rep.err(w, 'property line on %s: only GAMEOBJECT_CITY is the live form' % v)
            elif p == 'PropertyManipulators/PropertySource/RelationType' and v != 'RELATION_ASSOCIATED':
                rep.err(w, 'property relation %s: only RELATION_ASSOCIATED is the live form' % v)
            elif p == 'CivicAttitudeChanges/CivicAttitudeChange/CivicType' and v not in live_civics and v not in seen | set(
                    x[0] for x in civics):
                rep.err(w, 'attitude line names %s, which is neither a live civic nor one of this file' % v)
            elif p == 'CivicAttitudeChanges/CivicAttitudeChange/Description' and v not in live_texts and v not in texts:
                rep.err(w, 'attitude reason text %s is not defined' % v)
        if 'PropertyManipulators' in d:
            for ps in kids(d['PropertyManipulators']):
                got = [L.ln(c) for c in kids(ps)]
                if got != ['PropertySourceType', 'PropertyType', 'GameObjectType', 'RelationType', 'iAmountPerTurn']:
                    rep.err(w, 'property line must hold PropertySourceType, PropertyType, GameObjectType, RelationType, '
                               'iAmountPerTurn in that order (found %s)' % ', '.join(got))
        for tag in ('BuildingHappinessChanges', 'BuildingHealthChanges', 'BuildingProductionModifiers', 'UnitProductionModifiers',
                    'UnitCombatProductionModifiers', 'SpecialistValids', 'FreeSpecialistCounts', 'Hurrys', 'Flavors'):
            if tag in d:
                pl = pair_list(d[tag])
                if not pl:
                    rep.err(w, '<%s> is empty' % tag)
                names_ = [a for a, b in pl]
                if len(names_) != len(set(names_)):
                    rep.err(w, '<%s> names a type twice' % tag)
                if any(b is None or b == 0 for a, b in pl):
                    rep.err(w, '<%s> has an entry without a value' % tag)
        if 'WeLoveTheKing' in d:
            v = (d['WeLoveTheKing'].text or '').strip()
            if v not in live_texts and v not in texts:
                rep.err(w, 'WeLoveTheKing text %s is not defined' % v)
        # I: ranges
        if era is not None:
            ec = era_class(era)

            def rng(tag, prop=None):
                r = (PROP_RANGES if prop else RANGES).get(prop or tag)
                if r is None:
                    return None
                return r[ec] if isinstance(r, list) else r

            def check(tag, vals, label=None, prop=None):
                r = rng(tag, prop)
                if r is None:
                    return
                for x in vals:
                    if x is None or x == 0:
                        continue
                    if not r[0] <= x <= r[1]:
                        rep.warn(w, '%s %+d is outside the whitelist range %d..%d for %s civics'
                                 % (label or tag, x, r[0], r[1], ('early', 'middle', 'late')[ec]))
            for tag, c in d.items():
                if tag in ('YieldModifiers', 'CapitalYieldModifiers', 'TradeYieldModifiers', 'CommerceModifiers',
                           'CapitalCommerceModifiers', 'SpecialistExtraCommerces'):
                    check(tag, ints(c))
                elif tag == 'PropertyManipulators':
                    for prop, v, ps in prop_list(c):
                        check(tag, [v], '%s per turn' % prop, prop)
                        if prop not in PROP_RANGES:
                            rep.warn(w, 'property %s has no range in the whitelist table' % prop)
                elif tag in ('BuildingHappinessChanges', 'BuildingHealthChanges', 'BuildingProductionModifiers',
                             'UnitProductionModifiers', 'UnitCombatProductionModifiers', 'FreeSpecialistCounts', 'Flavors'):
                    check(tag, [b for a, b in pair_list(c)])
                elif tag in RANGES and tag != 'iAIWeight' and not len(c):
                    try:
                        check(tag, [int((c.text or '0').strip())])
                    except ValueError:
                        rep.err(w, '<%s> is not a number' % tag)
            # the per-era live table (notes only)
            if 'Upkeep' in d:
                u = (d['Upkeep'].text or '').strip().replace('UPKEEP_', '')
                if u not in ERA_UPKEEP[era]:
                    rep.note(w, 'upkeep %s: live %s civics use %s' % (u, era.title(), ' / '.join(ERA_UPKEEP[era])))
            for tag, table in (('YieldModifiers', ERA_YIELD), ('CommerceModifiers', ERA_COMMERCE)):
                if tag in d:
                    for x in ints(d[tag]):
                        if x > table[era]:
                            rep.note(w, '%s %+d: live %s civics stop at %+d' % (tag, x, era.title(), table[era]))
            for tag in MAINT:
                if tag in d:
                    x = int((d[tag].text or '0').strip())
                    lo, hi = ERA_MAINT[era]
                    if not lo <= x <= hi:
                        rep.note(w, '%s %+d: live %s civics run %+d..%+d (a bonus of -5..-15 is allowed by the whitelist)'
                                 % (tag, x, era.title(), lo, hi))
        # K: design rules
        if 'iInflation' in d and int((d['iInflation'].text or '0').strip()) != 0:
            rep.err(w, 'iInflation must stay 0 (trap 10)')
        if 'iPopulationgrowthratepercentage' in d and int(d['iPopulationgrowthratepercentage'].text) <= -100:
            rep.err(w, 'iPopulationgrowthratepercentage must stay above -100 (trap 12)')
        if tech != 'NONE':
            profile = [k for k in effects if k not in MAINT and k != 'bStateReligion']
            maint = [k for k in effects if k in MAINT]
            if not 2 <= len(profile) <= 4:
                rep.warn(w, '%d effect lines beside maintenance (the guide asks for two to four): %s' % (len(profile), ', '.join(profile)))
            if len(profile) + len(maint) > 5:
                rep.warn(w, '%d effect tags in all' % (len(profile) + len(maint)))
            visible = [k for k in effects if k not in AI_BLIND]
            if not visible:
                rep.err(w, 'no line the AI can see')
            aiw = None
            if 'iAIWeight' in d:
                try:
                    aiw = int((d['iAIWeight'].text or '0').strip())
                except ValueError:
                    rep.err(w, '<iAIWeight> is not a number')
            if t in BENCH_WEIGHTS:
                if aiw != BENCH_WEIGHTS[t][0]:
                    rep.err(w, 'the bench weight of this civic is iAIWeight %+d (%s); found %s' % (BENCH_WEIGHTS[t][0], BENCH_WEIGHTS[t][1], aiw))
                else:
                    rep.note(w, 'iAIWeight %+d, set from the bench: %s' % (aiw, BENCH_WEIGHTS[t][1]))
            elif aiw is not None and not 2 <= aiw <= 10:
                rep.warn(w, 'iAIWeight %+d is outside 2..10 and the civic is not in BENCH_WEIGHTS' % aiw)
            if aiw is not None and abs(aiw) > 60:
                rep.err(w, 'iAIWeight %+d: more than 60 a city either way cannot be meant' % aiw)
            if 'PropertyManipulators' in d:
                if aiw is None:
                    rep.err(w, 'a property civic needs <iAIWeight> 2-10 (the AI does not see properties)')
            elif aiw is not None and t not in BENCH_WEIGHTS:
                rep.note(w, 'iAIWeight on a civic without a property line')
            if opt == JUSTICE and not any(p == 'PROPERTY_CRIME' and (v or 0) < 0 for p, v, ps in
                                          (prop_list(d['PropertyManipulators']) if 'PropertyManipulators' in d else [])):
                rep.err(w, 'a Justice civic without a crime-lowering line (every live Justice civic has one)')
            neg = False
            for k in effects:
                c = d[k]
                if len(c):
                    if k in ('YieldModifiers', 'CommerceModifiers', 'TradeYieldModifiers', 'CapitalYieldModifiers',
                             'CapitalCommerceModifiers'):
                        neg = neg or any(x < 0 for x in ints(c))
                    elif k in ('BuildingHappinessChanges', 'BuildingHealthChanges'):
                        neg = neg or any((b or 0) < 0 for a, b in pair_list(c))
                    elif k == 'PropertyManipulators':
                        neg = neg or any(p == 'PROPERTY_CRIME' and (v or 0) > 0 for p, v, ps in prop_list(c))
                else:
                    x = int((c.text or '0').strip())
                    if k in ('iDistanceMaintenanceModifier', 'iNumCitiesMaintenanceModifier', 'iWarWearinessModifier',
                             'iCivicPercentAnger', 'iPopulationgrowthratepercentage'):
                        neg = neg or x > 0
                    elif k.startswith('i'):
                        neg = neg or x < 0
            if not neg:
                rep.note(w, 'no negative line: the price is the upkeep alone (%s)' % ((d['Upkeep'].text or '').strip()
                                                                                      if 'Upkeep' in d else 'none'))

    # ---- E: per option
    for opt, lst_ in by_option.items():
        techless = [t for t, d, e in civics if t in lst_ and (d.get('TechPrereq') is None or (d['TechPrereq'].text or '').strip() in ('', 'NONE'))]
        if opt in new_options:
            if len(techless) != 1:
                rep.err(opt, 'a new option needs exactly one tech-less civic (found %d): without one the game crashes (trap 2)' % len(techless))
            elif lst_[0] != techless[0]:
                rep.err(opt, 'the tech-less default %s must be the FIRST civic of the option in the file (first is %s)' % (techless[0], lst_[0]))
        elif techless:
            rep.err(opt, 'tech-less civic(s) in an old option: %s' % ', '.join(techless))
    for o in new_options:
        if o not in by_option:
            rep.err(o, 'the new option has no civic at all')
    # ---- G: plan completeness
    for t in plan:
        if t not in seen:
            rep.err(t, 'in the plan (batch VA) but not in the civic file')
    if len(civics) != len(plan):
        rep.err('CivicInfos', '%d civics in the file, %d VA rows in the plan' % (len(civics), len(plan)))
    # VA: two civics per category, as the plan has them
    for opt, lst_ in by_option.items():
        want_n = sum(1 for r in plan.values() if r['option'] == opt)
        if len(lst_) != want_n:
            rep.err(opt, '%d civics in the file, %d in the plan' % (len(lst_), want_n))

    # ---- H: texts per civic, names
    want_keys = set()
    for t, d, e in civics:
        nk, pk, sk = 'TXT_KEY_' + t, 'TXT_KEY_%s_PEDIA' % t, 'TXT_KEY_%s_STRATEGY' % t
        want_keys.update([nk, pk, sk])
        if 'WeLoveTheKing' in d:
            want_keys.add((d['WeLoveTheKing'].text or '').strip())
        for p, c in paths(e):
            if p == 'CivicAttitudeChanges/CivicAttitudeChange/Description':
                want_keys.add((c.text or '').strip())
        name = texts.get(nk, '')
        if pk in texts and not 90 <= words(texts[pk]) <= 150:
            rep.err(pk, 'pedia has %d words (90 to 150)' % words(texts[pk]))
        if sk in texts:
            s = texts[sk]
            if not 1 <= sentences(s) <= 2:
                rep.err(sk, 'strategy has %d sentences (one or two)' % sentences(s))
            if re.search(r'\d', s):
                rep.err(sk, 'strategy quotes a number (describe the effect in words)')
            if words(s) > 45:
                rep.warn(sk, 'strategy has %d words (it is shown on the civics screen)' % words(s))
        owners = [o for o in name_owner.get(name.strip().lower(), []) if not o.endswith(' ' + t)]
        if owners:
            rep.err(nk, 'display name %r is already used in the game by %s' % (name, ', '.join(owners[:4])))
        for k2, v2 in live_texts.items():
            pass
    dn = collections.Counter(texts.get('TXT_KEY_' + t, '').lower() for t, d, e in civics)
    for n, c in dn.items():
        if c > 1:
            rep.err('GameText', 'display name %r used by %d new civics' % (n, c))
    for k in texts:
        if k not in want_keys:
            rep.warn(k, 'text key is not referenced by any entry of this batch')
    if not names_rows:
        live_names = set(v.strip().lower() for k, v in live_texts.items() if len(v) < 60)
        for t, d, e in civics:
            if texts.get('TXT_KEY_' + t, '').strip().lower() in live_names:
                rep.err('TXT_KEY_' + t, 'display name equals a live text')

    # ---- buildings named in lists: what they are (C, notes)
    for b, uses in used_buildings.items():
        be = binfo[b][0]
        bt = L.kidtxt(be, 'PrereqTech', 'NONE')
        td = techs.get(bt)
        if td is not None and td['disabled']:
            rep.warn(b, 'named by %s, but its technology %s is disabled (dead building)' % (uses[0][0], bt))
        if L.kidtxt(be, 'iMaxGlobalInstances', '-1') not in ('-1', '0') or L.kidtxt(be, 'iMaxPlayerInstances', '-1') not in ('-1', '0'):
            rep.note(b, 'named by %s: a wonder (the AI ignores happiness lines on limited buildings)' % uses[0][0])
        if os.sep + 'Horizons' + os.sep in binfo[b][1]:
            rep.note(b, 'named by %s: an installed Horizons building of an earlier round' % uses[0][0])
        for t, tag, tech in uses:
            if tech in techs and td is not None and td['x'] > techs[tech]['x'] + 25:
                rep.note(b, '%s <%s>: the building arrives at %s (x%d), long after the civic (x%d)' % (t, tag, bt, td['x'], techs[tech]['x']))

    # ---- J: art
    if not os.path.isfile(F_ART):
        rep.err('art_VA.tsv', 'file is missing')
    else:
        raw = open(F_ART, 'rb').read()
        try:
            raw.decode('ascii')
        except UnicodeDecodeError:
            rep.err('art_VA.tsv', 'non-ASCII byte')
        ahead, arows = read_tsv(F_ART)
        if ahead != ['id', 'kind', 'subject', 'brief']:
            rep.err('art_VA.tsv', 'header must be id / kind / subject / brief (found %s)' % ' / '.join(ahead))
        ids = [r.get('id', '') for r in arows]
        want_ids = ['hz_civic_' + t[len('CIVIC_HZ_'):].lower() for t, d, e in civics]
        for i_ in want_ids:
            if ids.count(i_) != 1:
                rep.err('art_VA.tsv', 'expected exactly one row with id %s (found %d)' % (i_, ids.count(i_)))
        for r in arows:
            if r.get('id') not in want_ids:
                rep.err('art_VA.tsv', 'row %s does not belong to a civic of this batch' % r.get('id'))
            if r.get('kind') != 'icon':
                rep.err('art_VA.tsv', '%s: kind must be icon' % r.get('id'))
            if len(r) != 4 or not r.get('subject', '').strip() or len(r.get('brief', '').split()) < 20:
                rep.err('art_VA.tsv', '%s: needs a subject and a brief of at least 20 words' % r.get('id'))
        subj = collections.Counter(r.get('subject', '').lower() for r in arows)
        for s, c in subj.items():
            if c > 1:
                rep.err('art_VA.tsv', 'subject %r used %d times (the icons of one batch must differ)' % (s, c))

    if '--tables' in argv:
        tables(civics, live, techs, plan_techs, texts)
    return finish(rep, civics, by_option, texts)


_TREE = []


def tech_x(tech, techs):
    """grid column for ordering, in the live tree after round 7's weave (content\\r8\\tech_tree_r8.tsv); a round-8
    technology (~): one column right of its latest prerequisite (columns or / and of TECH_PLAN_R8.tsv), else of its
    "from" technology in TECH_DRAFT_R8.tsv. (The plan's x_new is a column of the NEW tree and its cost_col one of the
    old core grid; neither compares with tech_tree_r8.tsv.)"""
    if not _TREE:
        _TREE.append(L.tree_r8())
    tree = _TREE[0]
    if tech in tree:
        return tree[tech]['x'], ''
    p = os.path.join(R8, 'TECH_PLAN_R8.tsv')
    if os.path.isfile(p):
        head, rows = read_tsv(p)
        for r in rows:
            if r.get('type') == tech and r.get('round') == '8':
                xs = [tree[q]['x'] for q in (r.get('or', '') + ' ' + r.get('and', '')).split() if q in tree]
                if xs:
                    return max(xs) + 1, '~'
    p = os.path.join(R8, 'TECH_DRAFT_R8.tsv')
    if os.path.isfile(p):
        by_name = dict((v['name'].lower(), v['x']) for k, v in tree.items())
        head, rows = read_tsv(p)
        for r in rows:
            if r.get('type') == tech:
                xs = [by_name[n.strip().lower()] for n in r.get('from', '').split(',') if n.strip().lower() in by_name]
                if xs:
                    return max(xs) + 1, '~'
    return 999, '~'


def effect_text(d):
    """one line of every non-default effect of a civic (live or new), for the comparison table"""
    out = []
    for tag, c in d.items():
        if tag in IDENTITY or tag in ('Upkeep', 'iAnarchyLength', 'Flavors', 'WeLoveTheKing', 'Help') or tag.startswith('iRev') \
                or tag.startswith('fRev') or tag in ('bCanDoElection', 'bCommunism', 'bFreeSpeech', 'iCityLimit', 'iCityOverLimitUnhappy',
                                                     'bFixedBorders'):
            continue
        if len(c):
            if tag == 'PropertyManipulators':
                s = ', '.join('%s %s' % (p.replace('PROPERTY_', '').lower(), ('%+d' % v) if v is not None else '(per citizen)')
                              for p, v, ps in prop_list(c))
            elif L.ln(kids(c)[0]) in ('iYield', 'iCommerce'):
                v = ints(c)
                if not any(v):
                    continue
                s = '/'.join(str(x) for x in v)
            else:
                items = []
                for item in kids(c):
                    vals = [(x.text or '').strip() for x in item.iter() if x is not item and not len(x) and (x.text or '').strip()]
                    vals = [x for x in vals if not x.startswith('TXT_KEY')]
                    if vals:
                        nm = vals[0].split('_', 1)[1].title().replace('_', ' ') if '_' in vals[0] else vals[0]
                        items.append('%s %s' % (nm, '/'.join(vals[1:])))
                if not items:
                    continue
                s = '; '.join(items[:6]) + (' ... (%d in all)' % len(items) if len(items) > 6 else '')
            out.append('%s %s' % (tag, s))
        else:
            v = (c.text or '').strip()
            if v in ('', '0', 'NONE', '0.0'):
                continue
            out.append('%s %s' % (tag, v))
    return out


def brief(d):
    """the effect lines of a civic in a few words (for the markdown table of the notes)"""
    def i(tag):
        el = d.get(tag)
        try:
            return int((el.text or '0').strip()) if el is not None and not len(el) else 0
        except ValueError:
            return 0

    def lst(tag):
        el = d.get(tag)
        v = ints(el) if el is not None else []
        return '/'.join(str(x) for x in v) if any(v) else ''
    out = []
    for tag, label in (('YieldModifiers', 'Y'), ('CapitalYieldModifiers', 'capital Y'), ('TradeYieldModifiers', 'trade Y'),
                       ('CommerceModifiers', 'C'), ('CapitalCommerceModifiers', 'capital C'), ('SpecialistExtraCommerces', 'per specialist')):
        if lst(tag):
            out.append('%s %s' % (label, lst(tag)))
    if i('iDistanceMaintenanceModifier') or i('iNumCitiesMaintenanceModifier'):
        out.append('maintenance %+d/%+d' % (i('iDistanceMaintenanceModifier'), i('iNumCitiesMaintenanceModifier')))
    for tag, label in (('iCivicHappiness', 'happy %+d'), ('iLargestCityHappiness', 'largest cities %+d'), ('iCivicPercentAnger', 'anger %+d%%'),
                       ('iHappyPerMilitaryUnit', 'happy per unit %+d'), ('iExtraHealth', 'health %+d'), ('iWarWearinessModifier', 'WW %+d'),
                       ('iGreatPeopleRateModifier', 'GP %+d'), ('iGreatGeneralRateModifier', 'GG %+d'), ('iFreeExperience', 'XP %+d'),
                       ('iMilitaryProductionModifier', 'military %+d'), ('iWorkerSpeedModifier', 'workers %+d'),
                       ('iImprovementUpgradeRateModifier', 'upgrades %+d'), ('iTradeRoutes', 'routes %+d'),
                       ('iPopulationgrowthratepercentage', 'food to grow %+d%%'), ('iMaxConscript', 'draft %d'),
                       ('iFreeUnitUpkeepMilitaryPopPercent', 'free military upkeep %d'), ('iFreeUnitUpkeepCivilianPopPercent', 'free civilian upkeep %d'),
                       ('iMilitaryUnitUpkeepMod', 'unit upkeep %+d%%'), ('iFreeSpecialist', '%d free specialist'),
                       ('iStateReligionHappiness', 'SR happy %+d'), ('iNonStateReligionHappiness', 'other religions happy %+d'),
                       ('iStateReligionBuildingProductionModifier', 'SR buildings %+d'), ('iStateReligionUnitProductionModifier', 'SR units %+d'),
                       ('iStateReligionGreatPeopleRateModifier', 'SR GP %+d'), ('iCorporationMaintenanceModifier', 'corporations %+d'),
                       ('iAIWeight', 'AI weight %d')):
        if i(tag):
            out.append(label % i(tag))
    for tag, label in (('bStateReligion', 'state religion'), ('bNoNonStateReligionSpread', 'no other religions spread'),
                       ('bMilitaryFoodProduction', 'units built with food'), ('bNoCorporations', 'no corporations'),
                       ('bNoForeignTrade', 'no foreign trade'), ('bNoForeignCorporations', 'no foreign corporations')):
        if i(tag):
            out.append(label)
    for tag, label in (('FreeSpecialistCounts', 'free'), ('SpecialistValids', 'unlimited')):
        pl = [(t, n) for t, n in pair_list(d[tag]) if n] if d.get(tag) is not None else []
        if pl:
            out.append('%s %s' % (label, ', '.join(('%d ' % n if tag == 'FreeSpecialistCounts' else '') + t.replace('SPECIALIST_', '').title()
                                                    for t, n in pl)))
    for tag, label in (('BuildingHappinessChanges', 'happy'), ('BuildingHealthChanges', 'health'), ('BuildingProductionModifiers', 'production'),
                       ('UnitProductionModifiers', 'production'), ('UnitCombatProductionModifiers', 'production')):
        if d.get(tag) is not None:
            pl = [(t, n) for t, n in pair_list(d[tag]) if n]
            if not pl:
                continue
            names = [t.split('_', 1)[1].replace('_', ' ').title() for t, n in pl]
            vals = sorted(set(n for t, n in pl))
            v = ('%+d' % vals[0]) if len(vals) == 1 else '%+d..%+d' % (vals[0], vals[-1])
            who = ' / '.join(names) if len(names) <= 4 else '%s and %d more' % (names[0], len(names) - 1)
            out.append('%s %s (%s)' % (label, v, who))
    for tag, label in (('ImprovementYieldChanges', 'improvement yields'), ('SpecialistCommercePercentChanges', 'specialist commerce percent'),
                       ('BuildingCommerceModifiers', 'building commerce'), ('Hurrys', 'hurry')):
        if d.get(tag) is not None and kids(d[tag]):
            items = kids(d[tag])
            first = [(x.text or '').strip() for x in items[0].iter() if x is not items[0] and not len(x) and (x.text or '').strip()]
            nm = first[0].split('_', 1)[1].replace('_', ' ').title() if first else ''
            out.append('%s (%s%s)' % (label, nm, ' and %d more' % (len(items) - 1) if len(items) > 1 else ''))
    if d.get('PropertyManipulators') is not None:
        out.append(', '.join('%s %s' % (p.replace('PROPERTY_', '').lower(), ('%+d' % v) if v is not None else 'per citizen')
                             for p, v, ps in prop_list(d['PropertyManipulators'])))
    return '; '.join(out)


def tables(civics, live, techs, plan_techs, texts):
    """compare_VA.txt: per category the live civics and the new ones in tech order, with the rough AI rating"""
    out = []
    w = out.append
    w('Batch VA - comparison tables (written by verify_va.py --tables; rough AI ratings, see ai_estimate() for the assumptions)')
    w('AI columns: estimated AI_civicValue for an empire of %s; first number = cities have happiness to spare, second = every'
      % ' | '.join(s[0] for s in SCEN))
    w('city at its happiness limit. "fl" = sum of the civic\'s flavour values (added once per point of leader flavour).')
    w('x = tech column in the live tree after round 7 (tech_tree_r8.tsv; ~ = a round-8 technology placed one column right of')
    w('its "from" technology in TECH_DRAFT_R8.tsv). "r7" = a Horizons civic of round 7, installed and live.')
    live_tx = live.texts()
    new_by_opt = collections.OrderedDict()
    for t, d, e in civics:
        new_by_opt.setdefault((d['CivicOptionType'].text or '').strip(), []).append((t, d))
    md = []
    for opt, news in new_by_opt.items():
        rows = []
        for t, (e, f) in live.infos('civic').items():
            if L.kidtxt(e, 'CivicOptionType') != opt:
                continue
            d, dup = civic_dict(e)
            tech = L.kidtxt(e, 'TechPrereq', 'NONE') or 'NONE'
            if tech in techs and techs[tech]['disabled']:
                continue
            x = tech_x(tech, techs)[0] if tech != 'NONE' else -1
            era = techs[tech]['era'].replace('C2C_ERA_', '') if tech in techs else '-'
            kind = 'r7' if os.sep + 'Modules' + os.sep in f else 'live'
            rows.append((x, '', kind, live_tx.get(L.kidtxt(e, 'Description', ''), t), tech, era, d))
        for t, d in news:
            tech = (d['TechPrereq'].text or 'NONE').strip()
            x, mark = tech_x(tech, techs) if tech != 'NONE' else (-1, '')
            era = techs[tech]['era'].replace('C2C_ERA_', '') if tech in techs else plan_techs.get(tech, '-')
            rows.append((x, mark, 'NEW', texts.get('TXT_KEY_' + t, t), tech, era, d))
        rows.sort(key=lambda r: (r[0], r[2] == 'NEW'))
        w('')
        w('=' * 150)
        w('%s' % opt)
        w('=' * 150)
        for x, mark, kind, name, tech, era, d in rows:
            up = (d['Upkeep'].text or '').strip().replace('UPKEEP_', '') if 'Upkeep' in d else '-'
            an = (d['iAnarchyLength'].text or '0').strip() if 'iAnarchyLength' in d else '0'
            est = []
            fl = 0
            for label, C, pop, era_i in SCEN:
                a, fl = ai_estimate(d, C, pop, era_i, False)
                b, fl = ai_estimate(d, C, pop, era_i, True)
                est.append('%5d /%5d' % (round(a), round(b)))
            w('%-4s x%s%-4s %-26s %-11s %-34s upkeep %-7s anarchy %s   AI %s  fl %d'
              % (kind, mark, x if x >= 0 else '-', name[:26], era.title()[:11], tech, up, an, ' | '.join(est), fl))
            eff = effect_text(d)
            line = '          '
            for s in eff:
                if len(line) + len(s) > 148:
                    w(line.rstrip())
                    line = '          '
                line += s + '; '
            if line.strip():
                w(line.rstrip().rstrip(';'))
        # the markdown table of the notes: the new civics and the live ones within two eras of one of them
        new_eras = [ERAS.index(r[5]) for r in rows if r[2] == 'NEW' and r[5] in ERAS]
        md.append('')
        md.append('### %s' % opt.replace('CIVICOPTION_', '').replace('HZ_', '').title())
        md.append('')
        md.append('| | x | civic | era | upkeep | lines | AI 15 x 15, Renaissance (spare / tight) | AI 40 x 30, Transhuman (spare / tight) |')
        md.append('|---|---|---|---|---|---|---|---|')
        for x, mark, kind, name, tech, era, d in rows:
            if kind in ('live', 'r7'):
                if era in ERAS:
                    if not any(abs(ERAS.index(era) - ne) <= 2 for ne in new_eras):
                        continue
                elif tech != 'NONE':
                    continue
            up = (d['Upkeep'].text or '').strip().replace('UPKEEP_', '').replace('NONE', '-') if 'Upkeep' in d else '-'
            a, fl = ai_estimate(d, 15, 15, 4, False)
            b, fl = ai_estimate(d, 15, 15, 4, True)
            a2, fl = ai_estimate(d, 40, 30, 9, False)
            b2, fl = ai_estimate(d, 40, 30, 9, True)
            nm = ('**%s**' % name) if kind == 'NEW' else (name + (' (r7)' if kind == 'r7' else ''))
            md.append('| %s | %s%s | %s | %s | %s | %s | %d / %d | %d / %d |' % (
                'new' if kind == 'NEW' else '', mark, x if x >= 0 else '-', nm, era.title() if era != '-' else 'default',
                up.title() if up != '-' else '-', brief(d) or '-', round(a), round(b), round(a2), round(b2)))
    open(os.path.join(HERE, 'compare_VA.txt'), 'w', encoding='ascii', errors='replace', newline='\n').write('\n'.join(out) + '\n')
    open(os.path.join(HERE, 'compare_VA.md'), 'w', encoding='ascii', errors='replace', newline='\n').write('\n'.join(md) + '\n')
    print('written: compare_VA.txt (%d lines), compare_VA.md (%d lines)' % (len(out), len(md)))
    # the notes: notes_VA.src.md with its two generated tables filled in from the staged files
    src = os.path.join(HERE, 'notes_VA.src.md')
    if os.path.isfile(src):
        ct = ['| category | civic | technology | era | upkeep | effect lines |', '|---|---|---|---|---|---|']
        for t, d, e in civics:
            opt = (d['CivicOptionType'].text or '').strip().replace('CIVICOPTION_', '').replace('HZ_', '').title()
            tech = (d['TechPrereq'].text or 'NONE').strip() if 'TechPrereq' in d else 'NONE'
            era = techs[tech]['era'].replace('C2C_ERA_', '') if tech in techs else plan_techs.get(tech, '-')
            up = (d['Upkeep'].text or '').strip().replace('UPKEEP_', '').title() if 'Upkeep' in d else '-'
            ct.append('| %s | %s | %s | %s | %s | %s |' % (opt, texts.get('TXT_KEY_' + t, t), tech if tech != 'NONE' else '(none: the default)',
                                                       era.title() if era != '-' else '-', up,
                                                       brief(d) or 'no effect, no upkeep, no anarchy'))
        text = open(src, encoding='ascii').read()
        for mark in ('<<CIVIC_TABLE>>', '<<COMPARE_TABLES>>'):
            if text.count(mark) != 1:
                print('notes_VA.src.md: marker %s must occur exactly once - notes_VA.md NOT written' % mark)
                return
        text = text.replace('<<CIVIC_TABLE>>', '\n'.join(ct)).replace('<<COMPARE_TABLES>>', '\n'.join(md).strip())
        open(os.path.join(TV, 'notes_VA.md'), 'w', encoding='ascii', errors='replace', newline='\n').write(text)
        print('written: notes_VA.md (%d lines)' % (text.count('\n') + 1))


def finish(rep, civics=None, by_option=None, texts=None):
    order = {'ERROR': 0, 'WARN': 1, 'NOTE': 2}
    for level, where, msg in sorted(rep.rows, key=lambda r: order[r[0]]):
        print('%-5s [%s] %s' % (level, where, msg))
    if civics is not None:
        print('')
        print('civics: %d in %d options (%s)' % (len(civics), len(by_option), ', '.join(
            '%s %d' % (o.replace('CIVICOPTION_', '').title(), len(v)) for o, v in by_option.items())))
        print('text keys: %d; pedia words %d..%d' % (len(texts), min(words(v) for k, v in texts.items() if k.endswith('_PEDIA')),
                                                    max(words(v) for k, v in texts.items() if k.endswith('_PEDIA'))))
    print('ERRORS: %d   WARNINGS: %d   NOTES: %d' % (rep.n('ERROR'), rep.n('WARN'), rep.n('NOTE')))
    return 1 if rep.n('ERROR') else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
