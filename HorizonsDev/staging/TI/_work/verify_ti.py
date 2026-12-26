# -*- coding: ascii -*-
"""Static checks for batch TI (civics of economy and daily life + the new category Foreign Affairs).

    python verify_ti.py            exit code 0 when there is no ERROR
    python selftest_ti.py          proves the checks bite: 30 deliberately damaged copies, each must raise its ERROR

It reads the DELIVERED files (not the generator's table) and checks them against
  - the plan:            content\\r7\\CIVICS_PLAN_R7.tsv (rows of batch TI), TECH_PLAN_R7.tsv (+ draft and renames)
  - the LIVE game:       Assets\\XML and the MLF-enabled modules (buildings, units, unit combats, specialists,
                         improvements, hurries, upkeeps, flavours, properties, civics, civic options, techs, text keys)
  - the engine rules:    content\\r7\\ENGINE_FACTS_R7_CIVIC.md (whitelist (a), template (b), new category (c), traps (e))
  - the house rules:     content\\ROUND7_GUIDE.md "Civics", content\\AUTHOR_GUIDE.md "Text"

ERROR = must be fixed.  WARN = outside a sane range of the whitelist table or otherwise unusual: every warning that is
left is justified in notes_TI.md.  INFO = for the reader.
"""
import os, sys, re, collections
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
STAGE = os.path.abspath(os.path.join(HERE, ".."))
for _a in sys.argv[1:]:
    if _a.startswith("--root="):          # selftest_ti.py points the checker at a damaged copy of the batch
        STAGE = os.path.abspath(_a[7:])
sys.path.insert(0, HERE)
import live_types as L
import compare_ti as CMP          # read_civics() and the AI estimate (my arithmetic, see its head)
M = L.M
HZ = L.HZ
R7 = os.path.join(HZ, "content", "r7")

F_OPT = os.path.join(STAGE, "Modules", "Horizons", "Horizons_TI_CIV4CivicOptionInfos.xml")
F_CIV = os.path.join(STAGE, "Modules", "Horizons", "Horizons_TI_CIV4CivicInfos.xml")
F_TXT = os.path.join(STAGE, "XML", "GameText", "Modules", "Horizons", "Horizons_TI_CIV4GameText.xml")
F_ART = os.path.join(STAGE, "art_TI.tsv")
NEW_OPTION = "CIVICOPTION_HZ_FOREIGN"
# Decisions of the coordinator that are newer than the brief and than CIVICS_PLAN_R7.tsv.
DECIDED_ON = "2026-11-14"
OPTION_NAME = "Foreign Affairs"      # the brief said "Foreign Policy", which is also the name of a live technology
DECIDED_TECH = {"CIVIC_HZ_TRIBUTE": ("TECH_CHIEFDOM", "TECH_SLAVERY")}      # civic: (technology in the plan file, decided)
# AI weights: the first pass after stage 1 in the real game (bench findings F5; reasons in notes_TI.md 3.7). A civic that is
# not listed must not carry the tag. The whitelist's range for the tag (2..10, "to make a property-only civic attractive")
# does not apply to this table.
AI_WEIGHT = {
    "CIVIC_HZ_POOR_LAWS": 3, "CIVIC_HZ_BASIC_INCOME": 6,                              # as handed in: their point is a property
    "CIVIC_HZ_PALACE_ECONOMY": -4, "CIVIC_HZ_RAG_AND_BONE": -4, "CIVIC_HZ_GRAIN_DOLE": -3, "CIVIC_HZ_TRIBUTE": -3,
    "CIVIC_HZ_BALANCE_OF_POWER": -2, "CIVIC_HZ_RESIDENT_ALIENS": -1,                   # early civics the AI overrated
    "CIVIC_HZ_REMOTE_WORK": 7, "CIVIC_HZ_OPEN_LEARNING": 6, "CIVIC_HZ_SOLAR_COMPACT": 2,   # late civics the AI underrated
}
# Round 11 language ladder (2026-11-28, content\r11\DECISIONS_R11.md decision 1): every Language civic is a clear step up
# from the one before it, so the three Language civics of this batch carry gold / research far above the whitelist's
# POS_MAX for their era. Their full CommerceModifiers are fixed here (gold, research, culture, espionage); a different
# value is an ERROR, and the POS_MAX warning does not apply to their gold and research.
LANGUAGE_LADDER = {
    "CIVIC_HZ_SACRED_LANGUAGE": (22, 23, 5, 0),
    "CIVIC_HZ_VERNACULAR": (25, 26, 5, 0),
    "CIVIC_HZ_MULTILINGUALISM": (47, 47, 8, 0),
}


# One civic keeps the anarchy weight it was handed in with ("everything else stays", coordinator, 2026-11-14): Welfare's
# most common live weight is 0, but the live neighbours of this Information-era civic have 1 (Privatized) and 2 (Socialized).
ANARCHY_KEPT = {"CIVIC_HZ_BASIC_INCOME": 1}


def anarchy_rule(weights):
    """The anarchy weight of a new non-default civic (coordinator's rule of 2026-11-14, "like the live civics of its
    own category"): the most common weight of the live non-default civics of the category, the smaller value winning a
    tie; 0 where they mostly switch free. In a new category, which has no live civic, 1 (only its effect-free default
    switches free)."""
    cnt = collections.Counter(weights)
    if not cnt:
        return 1
    return max(sorted(cnt), key=lambda w: cnt[w])
NS_INFO = "x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml"
TEXT_ROOT_ATTR = {"{http://www.w3.org/2001/XMLSchema-instance}schemaLocation": "http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd"}
BUTTON = re.compile(r"^Art/Interface/Buttons/Horizons/(hz_civic_[a-z0-9_]+)\.dds$")

ERAS = ["PREHISTORIC", "ANCIENT", "CLASSICAL", "MEDIEVAL", "RENAISSANCE", "INDUSTRIAL", "ATOMIC", "INFORMATION",
        "NANOTECH", "TRANSHUMAN", "GALACTIC"]
BAND = dict((e, 0 if i < 3 else (1 if i < 6 else 2)) for i, e in enumerate(ERAS))       # early / middle / late

# ---- whitelist (a) of ENGINE_FACTS_R7_CIVIC.md --------------------------------------------------------------------
IDENT = ["CivicOptionType", "Type", "Description", "Civilopedia", "Strategy", "Button", "TechPrereq"]
WHITELIST = set("""Upkeep iAnarchyLength YieldModifiers CapitalYieldModifiers TradeYieldModifiers CommerceModifiers
CapitalCommerceModifiers iDistanceMaintenanceModifier iNumCitiesMaintenanceModifier iHomeAreaMaintenanceModifier
iOtherAreaMaintenanceModifier iCorporationMaintenanceModifier iCivicHappiness iExtraHealth iWarWearinessModifier
BuildingHappinessChanges BuildingHealthChanges BuildingProductionModifiers UnitProductionModifiers
UnitCombatProductionModifiers iMilitaryProductionModifier iFreeExperience iGreatPeopleRateModifier
iGreatGeneralRateModifier iWorkerSpeedModifier iImprovementUpgradeRateModifier iTradeRoutes iForeignTradeRouteModifier
iPopulationgrowthratepercentage iFreeUnitUpkeepMilitaryPopPercent iFreeUnitUpkeepCivilianPopPercent iInflation Hurrys
SpecialistValids FreeSpecialistCounts iFreeSpecialist SpecialistExtraCommerces SpecialistCommercePercentChanges
ImprovementYieldChanges iStateReligionHappiness iNonStateReligionHappiness iStateReligionGreatPeopleRateModifier
iStateReligionUnitProductionModifier iStateReligionBuildingProductionModifier iStateReligionFreeExperience bStateReligion
bNoNonStateReligionSpread iLargestCityHappiness iHappyPerMilitaryUnit iCivicPercentAnger
iNationalCaptureProbabilityModifier iNationalCaptureResistanceModifier bNoForeignTrade bNoCorporations
bNoForeignCorporations iMaxConscript bUpgradeAnywhere iExpInBorderModifier PropertyManipulators CivicAttitudeChanges
iAttitudeShareMod Flavors iAIWeight WeLoveTheKing iRevIdxLocal iRevIdxNational iRevIdxSwitchTo iRevDemocracyLevel
iRevLaborFreedom iRevReligiousFreedom iRevEnvironmentalProtection bCanDoElection bCommunism""".split())
DO_NOT_USE = set("""iLandmarkHappiness iCorporationSpreadRate iEnslavementChance iFreedomFighterChange bFreedomFighter
Categories fRevIdxDistanceMod iCityLimit iCityOverLimitUnhappy bMilitaryFoodProduction bPolicy BonusMintedPercents
BonusCommerceModifiers BuildingCommerceChanges TerrainYieldChanges ImprovementHappinessChanges
ImprovementHealthPercentChanges SpecialistYieldPercentChanges iReligionSpreadRate iDistantUnitSupportCostModifier
bNoUnhealthyPopulation bBuildingOnlyHealthy bAllReligionsActive bBansNonStateReligions""".split())
REV_ONLY = set("iRevIdxLocal iRevIdxNational iRevIdxSwitchTo iRevDemocracyLevel iRevLaborFreedom iRevReligiousFreedom "
               "iRevEnvironmentalProtection bCanDoElection bCommunism".split())
# list tag -> (record tag, type tag, kind of the type, value tag)
PAIRS = {
    "Hurrys": ("Hurry", "HurryType", "hurry", "bHurry"),
    "SpecialistValids": ("SpecialistValid", "SpecialistType", "specialist", "bValid"),
    "BuildingHappinessChanges": ("BuildingHappinessChange", "BuildingType", "building", "iHappinessChange"),
    "BuildingHealthChanges": ("BuildingHealthChange", "BuildingType", "building", "iHealthChange"),
    "BuildingProductionModifiers": ("BuildingProductionModifier", "BuildingType", "building", "iProductionModifier"),
    "UnitProductionModifiers": ("UnitProductionModifier", "UnitType", "unit", "iProductionModifier"),
    "UnitCombatProductionModifiers": ("UnitCombatProductionModifier", "UnitCombatType", "unitcombat", "iProductionModifier"),
    "FreeSpecialistCounts": ("FreeSpecialistCount", "SpecialistType", "specialist", "iFreeSpecialistCount"),
    "Flavors": ("Flavor", "FlavorType", "flavor", "iFlavor"),
}
FIXED = {"YieldModifiers": ("iYield", 3), "CapitalYieldModifiers": ("iYield", 3), "TradeYieldModifiers": ("iYield", 3),
         "CommerceModifiers": ("iCommerce", 4), "CapitalCommerceModifiers": ("iCommerce", 4), "SpecialistExtraCommerces": ("iCommerce", 4)}
# tags AI_civicValue counts (ENGINE_FACTS section 4); value > 0 means "good" unless listed in NEGATIVE_IS_GOOD
AI_SEES = set("""YieldModifiers CapitalYieldModifiers TradeYieldModifiers CommerceModifiers iTradeRoutes
iGreatPeopleRateModifier iGreatGeneralRateModifier iWorkerSpeedModifier iImprovementUpgradeRateModifier
iMilitaryProductionModifier iFreeUnitUpkeepMilitaryPopPercent iFreeUnitUpkeepCivilianPopPercent FreeSpecialistCounts
iFreeSpecialist ImprovementYieldChanges BuildingProductionModifiers UnitProductionModifiers UnitCombatProductionModifiers
SpecialistExtraCommerces iFreeExperience iAIWeight iStateReligionGreatPeopleRateModifier""".split())
NEGATIVE_IS_GOOD = set("iDistanceMaintenanceModifier iNumCitiesMaintenanceModifier iWarWearinessModifier "
                       "iPopulationgrowthratepercentage".split())

# ---- sane ranges of the whitelist table: tag -> (min, max) or {band: (min, max)} ------------------------------------
E, MID, LATE = 0, 1, 2
RANGES = {
    "iDistanceMaintenanceModifier": (-15, 20), "iNumCitiesMaintenanceModifier": (-15, 20),
    "iHomeAreaMaintenanceModifier": {E: (1, 5), MID: (3, 10), LATE: (5, 20)},
    "iOtherAreaMaintenanceModifier": {E: (1, 5), MID: (3, 10), LATE: (5, 20)},
    "iCorporationMaintenanceModifier": (-50, 30),
    "iCivicHappiness": {E: (-2, 3), MID: (-2, 3), LATE: (-2, 8)},
    "iExtraHealth": (-2, 3),
    "iWarWearinessModifier": {E: (-20, 20), MID: (-20, 20), LATE: (-50, 100)},
    "iMilitaryProductionModifier": (5, 20),
    "iFreeExperience": {E: (1, 2), MID: (3, 7), LATE: (3, 10)},
    "iGreatPeopleRateModifier": (5, 25), "iGreatGeneralRateModifier": (5, 35),
    "iWorkerSpeedModifier": {E: (5, 20), MID: (5, 20), LATE: (5, 40)},
    "iImprovementUpgradeRateModifier": (3, 20),
    "iTradeRoutes": {E: (1, 1), MID: (1, 1), LATE: (1, 2)},
    "iForeignTradeRouteModifier": {E: (5, 20), MID: (5, 20), LATE: (5, 35)},
    "iFreeUnitUpkeepMilitaryPopPercent": (10, 45), "iFreeUnitUpkeepCivilianPopPercent": (10, 45),
    "iFreeSpecialist": (1, 2),
    "iStateReligionHappiness": (1, 3), "iNonStateReligionHappiness": (-1, 1),
    "iStateReligionGreatPeopleRateModifier": (5, 20), "iStateReligionUnitProductionModifier": (5, 20),
    "iStateReligionBuildingProductionModifier": (5, 20), "iStateReligionFreeExperience": (1, 2),
    "iLargestCityHappiness": (-2, 2), "iHappyPerMilitaryUnit": (-1, 1), "iCivicPercentAnger": (-25, 20),
    "iNationalCaptureProbabilityModifier": {E: (-30, 30), MID: (-30, 30), LATE: (-30, 100)},
    "iNationalCaptureResistanceModifier": {E: (-30, 30), MID: (-30, 30), LATE: (-30, 100)},
    "iMaxConscript": (2, 7), "iExpInBorderModifier": (10, 50),
    "iAttitudeShareMod": (-1, 1), "iAIWeight": (2, 10),
    "iRevIdxLocal": (-3, 5), "iRevIdxNational": (-3, 3), "iRevIdxSwitchTo": (-200, 100),
    "iRevLaborFreedom": (-10, 4), "iRevDemocracyLevel": (-30, 20), "iRevReligiousFreedom": (-20, 8),
    "iRevEnvironmentalProtection": (-1, 10),
}
POS_MAX = {   # largest positive value per band (smaller is never a problem)
    "YieldModifiers": (4, 6, 10), "CapitalYieldModifiers": (5, 5, 15), "TradeYieldModifiers": (4, 5, 10),
    "CommerceModifiers": (5, 7, 10), "CapitalCommerceModifiers": (5, 5, 10),
}
UPKEEP_BAND = {E: {"UPKEEP_LOW"}, MID: {"UPKEEP_MEDIUM", "UPKEEP_HIGH"}, LATE: {"UPKEEP_HIGH", "UPKEEP_EXTREME"}}
UPKEEP_ERA = {   # "most common" column of the per-era table, ENGINE_FACTS section 3
    "PREHISTORIC": {"UPKEEP_LOW"}, "ANCIENT": {"UPKEEP_LOW", "UPKEEP_MEDIUM"}, "CLASSICAL": {"UPKEEP_MEDIUM", "UPKEEP_LOW"},
    "MEDIEVAL": {"UPKEEP_MEDIUM", "UPKEEP_LOW"}, "RENAISSANCE": {"UPKEEP_MEDIUM", "UPKEEP_HIGH"}, "INDUSTRIAL": {"UPKEEP_HIGH"},
    "ATOMIC": {"UPKEEP_HIGH", "UPKEEP_MEDIUM"}, "INFORMATION": {"UPKEEP_HIGH"}, "NANOTECH": {"UPKEEP_HIGH", "UPKEEP_EXTREME"},
    "TRANSHUMAN": {"UPKEEP_HIGH"}, "GALACTIC": {"UPKEEP_EXTREME", "UPKEEP_HIGH"}}
ANARCHY = {E: (1, 1), MID: (1, 2), LATE: (1, 3)}
PROPERTY = {   # property -> band -> (min, max) of the amount per turn
    "PROPERTY_CRIME": {E: (-10, -2), MID: (-10, -2), LATE: (-25, -2)},
    "PROPERTY_EDUCATION": {E: (2, 7), MID: (2, 7), LATE: (2, 25)},
    "PROPERTY_DISEASE": {E: (-4, -2), MID: (-4, -2), LATE: (-4, -2)},
    "PROPERTY_AIR_POLLUTION": {E: (2, 5), MID: (-25, -5), LATE: (-50, -5)},
    "PROPERTY_WATER_POLLUTION": {E: (2, 5), MID: (-25, -5), LATE: (-50, -5)},
}


class Report(object):
    def __init__(self):
        self.e, self.w, self.i = [], [], []

    def err(self, who, msg):
        self.e.append("ERROR  %-34s %s" % (who, msg))

    def warn(self, who, msg):
        self.w.append("WARN   %-34s %s" % (who, msg))

    def info(self, who, msg):
        self.i.append("INFO   %-34s %s" % (who, msg))


def ln(el):
    return etree.QName(el).localname if isinstance(el.tag, str) else None


def kids(el):
    return [c for c in el if isinstance(c.tag, str)]


def txt(el):
    return (el.text or "").strip()


def norm_name(s):
    s = re.sub(r"\[[^\]]*\]", "", s or "").strip().lower()
    s = re.sub(r"^(the|le|la) ", "", s)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def live_shapes():
    """From the live core civic file: every element path below CivicInfo, and for 'record' elements (children of
    different names) the child-name sequences that occur."""
    root = M.parse_xml(os.path.join(M.XML, "Civilizations", "CIV4CivicInfos.xml"))
    paths, records = collections.Counter(), collections.defaultdict(set)

    def walk(el, path):
        names = [M.ln(c) for c in M.kids(el)]
        if names and len(set(names)) > 1:
            records[path].add(tuple(names))
        for c in M.kids(el):
            p = path + "/" + M.ln(c) if path else M.ln(c)
            paths[p] += 1
            walk(c, p)
    for ci in M.descend(root, "CivicInfo"):
        for c in M.kids(ci):
            paths[M.ln(c)] += 1
            walk(c, M.ln(c))
    return paths, records


def load_plan():
    rows = open(os.path.join(R7, "CIVICS_PLAN_R7.tsv"), encoding="utf-8").read().splitlines()
    head = rows[0].split("\t")
    return [dict(zip(head, r.split("\t"))) for r in rows[1:] if r.strip() and r.split("\t")[0] == "TI"]


_CACHE = {}


def reference():
    """Everything read from the live game and the plan (loaded once; selftest_ti.py calls main() many times)."""
    if not _CACHE:
        live, files = L.load_all()
        _CACHE["live"] = live
        _CACHE["techs"] = L.tech_table(live["tech"])
        _CACHE["hz"] = L.plan_techs()
        _CACHE["text"] = M.load_gametext()[0]
        _CACHE["plan"] = load_plan()
        _CACHE["shapes"] = live_shapes()
        _CACHE["lv"] = CMP.read_civics()
        _CACHE["xsd"] = etree.XMLSchema(etree.parse(os.path.join(M.XML, "Schema", "Civ4GameText.xsd")))
    return _CACHE


def print_report(rep):
    for l in rep.i + rep.w + rep.e:
        print(l)


def main(stage=None):
    global STAGE, F_OPT, F_CIV, F_TXT, F_ART
    if stage:
        STAGE = os.path.abspath(stage)
        F_OPT = os.path.join(STAGE, "Modules", "Horizons", "Horizons_TI_CIV4CivicOptionInfos.xml")
        F_CIV = os.path.join(STAGE, "Modules", "Horizons", "Horizons_TI_CIV4CivicInfos.xml")
        F_TXT = os.path.join(STAGE, "XML", "GameText", "Modules", "Horizons", "Horizons_TI_CIV4GameText.xml")
        F_ART = os.path.join(STAGE, "art_TI.tsv")
    rep = Report()
    for f in (F_OPT, F_CIV, F_TXT, F_ART):
        if not os.path.isfile(f):
            print("ERROR  missing file", f)
            return 1
    ref = reference()
    live, techs, hz, text, plan = ref["live"], ref["techs"], ref["hz"], ref["text"], ref["plan"]
    live_paths, live_records = ref["shapes"]
    all_live_types = set()
    for k, d in live.items():
        all_live_types |= set(d)

    # ------------------------------------------------------------------------------------------------ raw file checks
    parsed = {}
    for f in (F_OPT, F_CIV, F_TXT, F_ART):
        raw = open(f, "rb").read()
        who = os.path.basename(f)
        try:
            raw.decode("ascii")
        except UnicodeDecodeError as ex:
            rep.err(who, "not ASCII: %s" % ex)
        if b"\r" in raw:
            rep.warn(who, "carriage returns in the file")
        if f != F_ART and not raw.startswith(b"<?xml version='1.0' encoding='UTF-8'?>\n"):
            rep.err(who, "first line is not the XML declaration of the house skeleton")
        if f in (F_OPT, F_CIV) and re.search(rb"^ +<", raw, re.M):
            rep.err(who, "indentation with spaces (the house style is tabs)")
        if f != F_ART:
            try:
                parsed[f] = etree.parse(f)
            except etree.XMLSyntaxError as ex:
                rep.err(who, "not well-formed XML: %s" % ex)
    if len(parsed) < 3:
        print_report(rep)
        print("verify_ti: ERRORS %d   WARNINGS %d   (stopped: a file could not be parsed)" % (len(rep.e), len(rep.w)))
        return 1

    # ------------------------------------------------------------------------------------------------ the text file
    troot = parsed[F_TXT].getroot()
    who = os.path.basename(F_TXT)
    if troot.tag != "{http://www.firaxis.com}Civ4GameText":
        rep.err(who, "root is %s, not Civ4GameText in the Firaxis namespace" % troot.tag)
    if dict(troot.attrib) != TEXT_ROOT_ATTR:
        rep.err(who, "root attributes differ from the validated skeleton: %s" % dict(troot.attrib))
    xsd = ref["xsd"]
    if not xsd.validate(parsed[F_TXT]):
        for e in list(xsd.error_log)[:20]:
            rep.err(who, "schema: line %d: %s" % (e.line, e.message))
    mytext = collections.OrderedDict()
    for t in troot:
        if not isinstance(t.tag, str):
            rep.err(who, "comment or processing instruction inside the text file (line %s)" % t.sourceline)
            continue
        names = [ln(c) for c in kids(t)]
        if ln(t) != "TEXT" or names != ["Tag", "English"]:
            rep.err(who, "line %d: entry is not exactly TEXT / Tag / English (%s: %s)" % (t.sourceline, ln(t), names))
            continue
        tag, eng = kids(t)
        if len(kids(eng)):
            rep.err(who, "%s: <English> has child elements" % txt(tag))
        if txt(tag) in mytext:
            rep.err(who, "text key twice: %s" % txt(tag))
        mytext[txt(tag)] = eng.text or ""
    for k, v in mytext.items():
        if k in text:
            rep.err(k, "text key already exists in the live game (it would be overridden)")
        if not re.match(r"^TXT_KEY_[A-Z0-9_]+$", k):
            rep.err(k, "text key is not of the form TXT_KEY_...")
        if v != v.strip() or "  " in v or "\n" in v or "\t" in v:
            rep.err(k, "text has leading / trailing / double white space or a line break")
        for ch in "<>&":
            if ch in v:
                rep.err(k, "text contains %r" % ch)
        if re.search(r"\[[A-Z_=0-9]+\]", v):
            rep.warn(k, "markup in a civic text")
        if "--" in v:
            rep.warn(k, "double hyphen (a long dash in disguise)")
        if k.startswith("TXT_KEY_CIVIC_ATTITUDE_HZ_"):
            if not re.match(r'^%D1_AttitudeChange: "[^"%]+"$', v):
                rep.err(k, 'attitude reason is not of the live form  %%D1_AttitudeChange: "..."  : %s' % v)
        elif "%" in v:
            rep.err(k, "'%' in a text (write 'percent')")

    # ------------------------------------------------------------------------------------------------ the option file
    oroot = parsed[F_OPT].getroot()
    who = os.path.basename(F_OPT)
    my_options = []
    if oroot.tag != "{%s}Civ4CivicOptionInfos" % NS_INFO:
        rep.err(who, "root is %s" % oroot.tag)
    infos = [c for c in oroot.iter() if ln(c) == "CivicOptionInfo"]
    if [ln(c) for c in kids(oroot)] != ["CivicOptionInfos"] or len(infos) != 1:
        rep.err(who, "expected exactly one CivicOptionInfos / CivicOptionInfo")
    for inf in infos:
        names = [ln(c) for c in kids(inf)]
        if names != ["Type", "Description"]:
            rep.err(who, "CivicOptionInfo must hold Type and Description and nothing else (found %s)" % names)
            continue
        t, d = [txt(c) for c in kids(inf)]
        my_options.append(t)
        if t != NEW_OPTION:
            rep.err(who, "option Type is %s, the plan says %s" % (t, NEW_OPTION))
        if t in live["civicoption"] or t in all_live_types:
            rep.err(who, "option Type %s already exists in the live game" % t)
        if d != "TXT_KEY_" + t:
            rep.err(who, "option Description is %s, expected TXT_KEY_%s" % (d, t))
        for key in (d, "TXT_KEY_CIVICOPTION_ABBR_" + t[len("CIVICOPTION_"):]):
            if key not in mytext:
                rep.err(who, "text key %s is missing from the text file" % key)
        if mytext.get(d) != OPTION_NAME:
            rep.err(who, "the option's name is %r, the coordinator's decision of %s says %r" % (mytext.get(d), DECIDED_ON, OPTION_NAME))
        ab = mytext.get("TXT_KEY_CIVICOPTION_ABBR_" + t[len("CIVICOPTION_"):], "")
        if not (2 <= len(ab) <= 6):
            rep.warn(who, "column title %r is not 2-6 characters (the live ones are 3-5, e.g. 'Govt.', 'Img.')" % ab)

    # ------------------------------------------------------------------------------------------------ the civic file
    croot = parsed[F_CIV].getroot()
    who = os.path.basename(F_CIV)
    if croot.tag != "{%s}Civ4CivicInfos" % NS_INFO:
        rep.err(who, "root is %s" % croot.tag)
    if [ln(c) for c in kids(croot)] != ["CivicInfos"]:
        rep.err(who, "root must hold exactly one CivicInfos")
    entries = [c for c in croot.iter() if ln(c) == "CivicInfo"]
    known_options = set(live["civicoption"]) | set(my_options)
    civs = collections.OrderedDict()           # type -> dict of what was read
    used_keys = set(["TXT_KEY_" + o for o in my_options] + ["TXT_KEY_CIVICOPTION_ABBR_" + o[len("CIVICOPTION_"):] for o in my_options])
    for ci in entries:
        ch = kids(ci)
        d = collections.OrderedDict()
        for c in ch:
            if ln(c) in d:
                rep.err("line %d" % c.sourceline, "tag <%s> twice in one entry" % ln(c))
            d[ln(c)] = c
        t = txt(d["Type"]) if "Type" in d else "(line %d)" % ci.sourceline
        if "Type" not in d:
            rep.err(t, "entry without <Type>")
            continue
        if t in civs:
            rep.err(t, "Type twice in the file")
        if t in live["civic"]:
            rep.err(t, "entry for a LIVE civic (trap 6: the merge loses its unit lists and attitude texts)")
        elif t in all_live_types:
            rep.err(t, "Type already exists in the live game as something else")
        if not re.match(r"^CIVIC_HZ_[A-Z0-9_]+$", t):
            rep.err(t, "Type is not CIVIC_HZ_<NAME>")
        civs[t] = {"el": ci, "tags": d, "line": ci.sourceline}
        if [ln(c) for c in ch[:len(IDENT)]] != IDENT:
            rep.err(t, "the entry does not start with %s in this order" % " ".join(IDENT))
        # identity
        opt = txt(d["CivicOptionType"]) if "CivicOptionType" in d else ""
        if not opt:
            rep.err(t, "no <CivicOptionType> (trap 4)")
        elif opt not in known_options:
            rep.err(t, "unknown CivicOptionType %s" % opt)
        civs[t]["option"] = opt
        key = "TXT_KEY_" + t
        for tag, want in (("Description", key), ("Civilopedia", key + "_PEDIA"), ("Strategy", key + "_STRATEGY")):
            got = txt(d[tag]) if tag in d else None
            if got != want:
                rep.err(t, "<%s> is %s, expected %s" % (tag, got, want))
            if want not in mytext:
                rep.err(t, "text key %s is missing from the text file" % want)
            used_keys.add(want)
        b = txt(d["Button"]) if "Button" in d else ""
        m = BUTTON.match(b)
        if not m or m.group(1) != "hz_civic_" + t[len("CIVIC_HZ_"):].lower():
            rep.err(t, "<Button> is %r, expected Art/Interface/Buttons/Horizons/hz_civic_%s.dds" % (b, t[len("CIVIC_HZ_"):].lower()))
        tech = txt(d["TechPrereq"]) if "TechPrereq" in d else "NONE"
        civs[t]["tech"] = tech
        era = None
        if tech in ("NONE", ""):
            era = None
        elif tech in techs:
            if not techs[tech]["enabled"]:
                rep.err(t, "TechPrereq %s is a DISABLED technology" % tech)
            era = techs[tech]["era"]
        elif tech in hz:
            era = hz[tech]["era"]
        else:
            rep.err(t, "TechPrereq %s is neither a live technology nor a TECH_HZ_* of the plan (trap 3: the civic would be free from turn 0)" % tech)
        civs[t]["era"] = era
        band = BAND.get(era, E)

        # every tag: whitelist and live shape
        effect_tags = []
        for c in ch:
            name = ln(c)
            if name in IDENT:
                continue
            if name in DO_NOT_USE:
                rep.err(t, "<%s> is on the DO NOT USE list" % name)
                continue
            if name not in WHITELIST:
                rep.err(t, "<%s> is not on the whitelist" % name)
                continue
            if name not in live_paths:
                rep.err(t, "<%s> is not used by the live civic file" % name)
            effect_tags.append(name)
            for sub in c.iter():
                if sub is c or not isinstance(sub.tag, str):
                    continue
                p = []
                x = sub
                while x is not ci:
                    p.append(ln(x))
                    x = x.getparent()
                p = "/".join(reversed(p))
                if p not in live_paths:
                    rep.err(t, "tag path <%s> does not occur in the live civic file" % p)
            for rec in c.iter():
                if not isinstance(rec.tag, str):
                    continue
                names = [ln(k) for k in kids(rec)]
                if len(set(names)) > 1:
                    p = []
                    x = rec
                    while x is not ci:
                        p.append(ln(x))
                        x = x.getparent()
                    p = "/".join(reversed(p))
                    if tuple(names) not in live_records.get(p, set()):
                        rep.err(t, "<%s>: children %s are not in a live order (live: %s)" % (p, names, sorted(live_records.get(p, []))[:3]))
        civs[t]["effect_tags"] = effect_tags

        # scalars
        for name in effect_tags:
            c = d[name]
            if len(kids(c)):
                continue
            v = txt(c)
            if name == "Upkeep":
                if v not in live["upkeep"]:
                    rep.err(t, "unknown Upkeep %r" % v)
                elif era and v not in (UPKEEP_BAND[band] | UPKEEP_ERA.get(era, set())):
                    rep.warn(t, "Upkeep %s is unusual for the %s era (whitelist band %s, most common %s)" % (
                        v[7:], era.title(), "/".join(sorted(x[7:] for x in UPKEEP_BAND[band])), "/".join(sorted(x[7:] for x in UPKEEP_ERA.get(era, [])))))
                continue
            if name == "WeLoveTheKing":
                if v not in text:
                    rep.err(t, "WeLoveTheKing text key %s does not exist" % v)
                continue
            try:
                iv = int(v)
            except ValueError:
                rep.err(t, "<%s> is not an integer: %r" % (name, v))
                continue
            if name == "iAnarchyLength":
                civs[t]["anarchy"] = iv
                continue
            if name.startswith("b"):
                if iv != 1:
                    rep.err(t, "<%s> is a flag: write 1 or leave the tag out" % name)
                continue
            if iv == 0:
                rep.warn(t, "<%s> is 0: leave the tag out" % name)
                continue
            if name == "iInflation":
                rep.err(t, "iInflation must stay 0 (trap 10)")
                continue
            if name == "iPopulationgrowthratepercentage":
                if iv <= -100:
                    rep.err(t, "iPopulationgrowthratepercentage <= -100 breaks growth (trap 12)")
                elif not (-25 <= iv <= -5 or 10 <= iv <= 50):
                    rep.warn(t, "iPopulationgrowthratepercentage %+d is outside -25..-5 / +10..+50" % iv)
                continue
            if name == "iAIWeight":
                continue                                    # checked against the table AI_WEIGHT below
            r = RANGES.get(name)
            if r is None:
                rep.warn(t, "<%s> has no range in the whitelist table" % name)
                continue
            lo, hi = r[band] if isinstance(r, dict) else r
            if not lo <= iv <= hi:
                rep.warn(t, "%s %+d is outside the whitelist's sane range %+d..%+d" % (name, iv, lo, hi))

        # the AI weight is the table's, and only the table's
        try:
            have_w = int(txt(d["iAIWeight"])) if "iAIWeight" in d else 0
        except ValueError:
            have_w = None
        want_w = AI_WEIGHT.get(t, 0)
        if have_w != want_w:
            rep.err(t, "iAIWeight %s, the weight table of %s says %+d" % (have_w, DECIDED_ON, want_w))
        elif want_w:
            rep.info(t, "iAIWeight %+d (weight table of %s: %s)" % (want_w, DECIDED_ON,
                     "an early civic the AI overrated" if want_w < 0 else "the AI cannot see its main line or rated it low"))

        # positional lists of fixed length
        for name, (child, nfix) in FIXED.items():
            if name not in d:
                continue
            vals = kids(d[name])
            if [ln(v) for v in vals] != [child] * nfix:
                rep.err(t, "<%s> must hold exactly %d <%s>" % (name, nfix, child))
                continue
            nums = [int(txt(v)) for v in vals]
            if not any(nums):
                rep.warn(t, "<%s> is all zero: leave the tag out" % name)
            ladder = name == "CommerceModifiers" and t in LANGUAGE_LADDER
            if ladder and tuple(nums) != LANGUAGE_LADDER[t]:
                rep.err(t, "CommerceModifiers %s, the round-11 language ladder says %s" % (tuple(nums), LANGUAGE_LADDER[t]))
            if name in POS_MAX:
                for i, x in enumerate(nums):
                    if ladder and i < 2:
                        continue                               # the language ladder's gold / research (above)
                    mx = POS_MAX[name][band]
                    if name == "YieldModifiers" and i == 1 and band == LATE:
                        mx = 20
                    if x > mx:
                        rep.warn(t, "%s value %+d is above the whitelist's %d for the %s era" % (name, x, mx, (era or "?").title()))
                    if x < 0:
                        floor = -5 if ERAS.index(era or "PREHISTORIC") <= ERAS.index("ATOMIC") else -20
                        if name == "CommerceModifiers":
                            floor = -5 if ERAS.index(era or "PREHISTORIC") <= ERAS.index("ATOMIC") else -20
                        if x < floor:
                            rep.warn(t, "%s trade-off value %d is below %d" % (name, x, floor))
            elif name == "SpecialistExtraCommerces" and max(nums) > 1:
                rep.warn(t, "SpecialistExtraCommerces above 1")

        # pair lists
        for name, (recname, ttag, kind, vtag) in PAIRS.items():
            if name not in d:
                continue
            seen = set()
            for r_ in kids(d[name]):
                kk = kids(r_)
                if ln(r_) != recname or [ln(k) for k in kk] != [ttag, vtag]:
                    rep.err(t, "<%s>: entry is not %s / %s / %s" % (name, recname, ttag, vtag))
                    continue
                ty, val = txt(kk[0]), txt(kk[1])
                if ty not in live[kind]:
                    rep.err(t, "<%s>: %s is not a live %s%s" % (name, ty, kind, " (trap 5: silent, lands on another building)" if name == "BuildingProductionModifiers" else ""))
                if ty in seen:
                    rep.err(t, "<%s>: %s listed twice" % (name, ty))
                seen.add(ty)
                try:
                    iv = int(val)
                except ValueError:
                    rep.err(t, "<%s>: value %r is not an integer" % (name, val))
                    continue
                if name in ("Hurrys", "SpecialistValids") and iv != 1:
                    rep.err(t, "<%s>: flag must be 1" % name)
                if name in ("BuildingHappinessChanges", "BuildingHealthChanges") and not (-3 <= iv <= 3 and iv != 0):
                    (rep.err if abs(iv) > 5 else rep.warn)(t, "%s %s %+d is outside 1..3" % (name, ty, iv))
                if name == "BuildingProductionModifiers" and not 5 <= iv <= 20:
                    rep.warn(t, "BuildingProductionModifiers %s %+d is outside 5..20" % (ty, iv))
                if name in ("UnitProductionModifiers", "UnitCombatProductionModifiers") and not 10 <= iv <= 20:
                    rep.warn(t, "%s %s %+d is outside 10..20" % (name, ty, iv))
                if name == "FreeSpecialistCounts" and not 1 <= iv <= 2:
                    rep.warn(t, "FreeSpecialistCounts %s %d is outside 1..2" % (ty, iv))
                if name == "Flavors" and not 1 <= iv <= 10:
                    rep.warn(t, "Flavors %s %d is outside 1..10" % (ty, iv))
                if name == "BuildingProductionModifiers" and ty in live["building"]:
                    ob = live["building"][ty].get("ObsoleteTech")
                    pt = live["building"][ty].get("PrereqTech")
                    for tk, label in ((ob, "obsolete"), ):
                        if tk and tk in techs and era and techs[tk]["era"] in ERAS and ERAS.index(techs[tk]["era"]) < ERAS.index(era):
                            rep.warn(t, "%s is %s (%s, %s) before the civic's era" % (ty, label, tk, techs[tk]["era"].title()))
                    if pt and pt in techs and era and techs[pt]["era"] in ERAS and ERAS.index(techs[pt]["era"]) > ERAS.index(era) + 1:
                        rep.info(t, "%s needs %s (%s), more than one era after the civic" % (ty, pt, techs[pt]["era"].title()))
        if "ImprovementYieldChanges" in d:
            seen = set()
            for r_ in kids(d["ImprovementYieldChanges"]):
                kk = kids(r_)
                if ln(r_) != "ImprovementYieldChange" or [ln(k) for k in kk] != ["ImprovementType", "ImprovementYields"] \
                        or [ln(k) for k in kids(kk[1])] != ["iYield"] * 3:
                    rep.err(t, "ImprovementYieldChanges: not the live shape")
                    continue
                ty = txt(kk[0])
                if ty not in live["improvement"]:
                    rep.err(t, "ImprovementYieldChanges: %s is not a live improvement" % ty)
                if ty in seen:
                    rep.err(t, "ImprovementYieldChanges: %s listed twice" % ty)
                seen.add(ty)
                for y in kids(kk[1]):
                    if abs(int(txt(y))) > 1:
                        rep.warn(t, "ImprovementYieldChanges %s: value %s is above 1" % (ty, txt(y)))
        if "SpecialistCommercePercentChanges" in d:
            rep.warn(t, "SpecialistCommercePercentChanges is booked two ways by the engine (CvPlayer.cpp:27757-27774 adds hundredths per "
                        "specialist at the switch, CvCity.cpp:5244-5263 adds a percent of the base on every later assignment): totals drift "
                        "until a recalculation - see notes_TI.md, engine findings")
            for r_ in kids(d["SpecialistCommercePercentChanges"]):
                kk = kids(r_)
                if ln(r_) != "SpecialistCommercePercentChange" or [ln(k) for k in kk] != ["SpecialistType", "SpecialistCommercePercents"] \
                        or [ln(k) for k in kids(kk[1])] != ["iCommercePercent"] * 4:
                    rep.err(t, "SpecialistCommercePercentChanges: not the live shape")
                    continue
                if txt(kk[0]) not in live["specialist"]:
                    rep.err(t, "SpecialistCommercePercentChanges: %s is not a live specialist" % txt(kk[0]))
                for y in kids(kk[1]):
                    if int(txt(y)) and not 25 <= int(txt(y)) <= 100:
                        rep.warn(t, "SpecialistCommercePercentChanges %s: %s is outside 25..100" % (txt(kk[0]), txt(y)))
        civs[t]["props"] = []
        if "PropertyManipulators" in d:
            for r_ in kids(d["PropertyManipulators"]):
                kk = kids(r_)
                if ln(r_) != "PropertySource" or [ln(k) for k in kk] != ["PropertySourceType", "PropertyType", "GameObjectType", "RelationType", "iAmountPerTurn"]:
                    rep.err(t, "PropertyManipulators: not the live five-line form")
                    continue
                st, pr, go, rl, am = [txt(k) for k in kk]
                if (st, go, rl) != ("PROPERTYSOURCE_CONSTANT", "GAMEOBJECT_CITY", "RELATION_ASSOCIATED"):
                    rep.err(t, "PropertyManipulators: only PROPERTYSOURCE_CONSTANT / GAMEOBJECT_CITY / RELATION_ASSOCIATED is live")
                if pr not in live["property"]:
                    rep.err(t, "PropertyManipulators: %s is not a live property" % pr)
                elif pr not in PROPERTY:
                    rep.warn(t, "PropertyManipulators: no live civic uses %s" % pr)
                else:
                    lo, hi = PROPERTY[pr][band]
                    if not lo <= int(am) <= hi:
                        rep.warn(t, "%s %+d per turn is outside the whitelist's %+d..%+d for the %s era" % (pr, int(am), lo, hi, (era or "?").title()))
                civs[t]["props"].append((pr, int(am)))
        civs[t]["attitudes"] = []
        if "CivicAttitudeChanges" in d:
            seen = set()
            for r_ in kids(d["CivicAttitudeChanges"]):
                kk = kids(r_)
                if ln(r_) != "CivicAttitudeChange" or [ln(k) for k in kk] != ["CivicType", "iAttitudeChange", "Description"]:
                    rep.err(t, "CivicAttitudeChanges: entry is not CivicType / iAttitudeChange / Description")
                    continue
                cv, val, key = [txt(k) for k in kk]
                civs[t]["attitudes"].append((cv, int(val), key))
                if cv in seen:
                    rep.err(t, "CivicAttitudeChanges: %s listed twice" % cv)
                seen.add(cv)
                if not -3 <= int(val) <= 5 or int(val) == 0:
                    rep.warn(t, "CivicAttitudeChanges %s %+d is outside -3..+5" % (cv, int(val)))
                if key in mytext:
                    used_keys.add(key)
                elif key not in text:
                    rep.err(t, "CivicAttitudeChanges: reason text %s exists neither live nor in the text file" % key)

    # attitude targets resolve against live civics and the civics of THIS file (pass 3 drops unknown names silently)
    for t, c in civs.items():
        for cv, val, key in c["attitudes"]:
            if cv not in live["civic"] and cv not in civs:
                rep.err(t, "CivicAttitudeChanges: %s is neither a live civic nor defined in this file (silently dropped in pass 3)" % cv)

    # ------------------------------------------------------------------------------------------------ plan
    if len(plan) != 41:
        rep.err("plan", "expected 41 rows of batch TI in CIVICS_PLAN_R7.tsv, found %d" % len(plan))
    plan_by = dict((r["type"], r) for r in plan)
    for t in civs:
        if t not in plan_by:
            rep.err(t, "not in the plan for batch TI")
    for r in plan:
        t = r["type"]
        if t not in civs:
            rep.err(t, "planned civic is missing")
            continue
        c = civs[t]
        if c.get("option") != r["option"]:
            rep.err(t, "category %s, the plan says %s" % (c.get("option"), r["option"]))
        if mytext.get("TXT_KEY_" + t) != r["name"]:
            rep.err(t, "name %r, the plan says %r" % (mytext.get("TXT_KEY_" + t), r["name"]))
        if t in DECIDED_TECH and r["tech"] in DECIDED_TECH[t]:
            want = DECIDED_TECH[t][1]
            if r["tech"] != want:
                rep.info(t, "technology %s by the coordinator's decision of %s (CIVICS_PLAN_R7.tsv still says %s)" % (want, DECIDED_ON, r["tech"]))
            if c.get("tech") != want:
                rep.err(t, "technology %s, the coordinator's decision of %s says %s" % (c.get("tech"), DECIDED_ON, want))
        elif c.get("tech") != r["tech"]:
            rep.warn(t, "technology %s, the plan says %s (allowed with a reason in the notes)" % (c.get("tech"), r["tech"]))
        if c.get("era") and c["era"].upper() != r["era"].upper():
            rep.err(t, "its technology %s is of the %s era, the plan says %s" % (c.get("tech"), c["era"], r["era"]))
    order_plan = [r["type"] for r in plan if r["option"] == NEW_OPTION]
    order_file = [t for t, c in civs.items() if c.get("option") == NEW_OPTION]
    if order_plan != order_file:
        rep.err(NEW_OPTION, "the Foreign Affairs civics are not in the plan's order: %s" % order_file)

    # ------------------------------------------------------------------------------------------------ categories
    lv = ref["lv"]
    live_by_opt = collections.defaultdict(list)
    for c in lv:
        live_by_opt[c["option"]].append(c)
    for opt in sorted(set(c.get("option") for c in civs.values())):
        mine = [(t, c) for t, c in civs.items() if c.get("option") == opt]
        techless = [t for t, c in mine if c["tech"] in ("NONE", "")]
        if opt in my_options:
            first_t, first = mine[0]
            if len(techless) != 1:
                rep.err(opt, "a new category needs exactly ONE tech-less civic (trap 2), found %s" % techless)
            elif techless[0] != first_t:
                rep.err(opt, "the tech-less civic %s is not the FIRST entry of its category" % techless[0])
            else:
                extra = [x for x in first["effect_tags"] if x != "iAnarchyLength"]
                if extra:
                    rep.err(first_t, "the default of a new category must carry no effect tag, no upkeep, no flavours (found %s)" % extra)
                if first.get("anarchy", 0) != 0:
                    rep.err(first_t, "the default must have iAnarchyLength 0")
            if not 8 <= len(mine) <= 10:
                rep.warn(opt, "%d civics in the new category (the engine notes speak of one default and 7-9 others)" % len(mine))
        else:
            if techless:
                rep.err(opt, "tech-less civic in an OLD category: %s" % techless)
            if opt not in live["civicoption"]:
                rep.err(opt, "unknown category")
        # anarchy weight: the coordinator's rule of 2026-11-14 (bench finding F4), see anarchy_rule()
        live_w = [int(x["anarchy"] or 0) for x in live_by_opt.get(opt, []) if x["tech"] not in ("NONE", "", None)]
        rule = anarchy_rule(live_w)
        cnt_w = collections.Counter(live_w)
        rep.info(opt, "anarchy weight of a new civic: %d (live non-default civics: %s)" % (
            rule, ", ".join("%d x weight %d" % (cnt_w[w], w) for w in sorted(cnt_w)) or "none, a new category"))
        for t, c in mine:
            if c["tech"] in ("NONE", ""):
                continue
            a = c.get("anarchy")
            want_a = ANARCHY_KEPT.get(t, rule)
            if t in ANARCHY_KEPT and want_a != rule:
                rep.info(t, "iAnarchyLength %d kept as handed in (the category's rule gives %d; its live neighbours of the era have a weight)" % (want_a, rule))
            if a is None:
                rep.err(t, "no iAnarchyLength: the rule of %s gives %d for this category" % (DECIDED_ON, want_a))
            elif a != want_a:
                rep.err(t, "iAnarchyLength %d, the rule of %s gives %d for this category" % (a, DECIDED_ON, want_a))
        n_total = len(mine) + len(live_by_opt.get(opt, []))
        if n_total > 18:
            rep.warn(opt, "%d civics in the category with batch TI alone (icon display fits 18 on a 1,123 pixel screen)" % n_total)

    # ------------------------------------------------------------------------------------------------ texts per civic
    live_names = collections.defaultdict(list)
    for k, v in text.items():
        if v and len(v) < 60 and not k.endswith(("_PEDIA", "_STRATEGY", "_HELP", "_QUOTE")):
            live_names[norm_name(v.split(":")[0])].append(k)
    my_names = collections.Counter()
    for t, c in civs.items():
        key = "TXT_KEY_" + t
        name, pedia, strat = mytext.get(key, ""), mytext.get(key + "_PEDIA", ""), mytext.get(key + "_STRATEGY", "")
        my_names[norm_name(name)] += 1
        hit = live_names.get(norm_name(name))
        if hit:
            rep.err(t, "display name %r is already used by %s" % (name, ", ".join(hit[:4])))
        wc = len(pedia.split())
        if not 90 <= wc <= 150:
            rep.err(t, "Civilopedia text has %d words (90-150)" % wc)
        sents = [s for s in re.split(r"(?<=[.!?])\s+", strat) if s]
        if not 1 <= len(sents) <= 2:
            rep.err(t, "Strategy text has %d sentences (one or two)" % len(sents))
        if re.search(r"\d", strat):
            rep.err(t, "Strategy text quotes a number (say it in words)")
        if not strat.endswith("."):
            rep.err(t, "Strategy text does not end with a full stop")
        if len(strat) > 420:
            rep.warn(t, "Strategy text is %d characters long (it is shown on the civics screen)" % len(strat))
        if not pedia.endswith("."):
            rep.err(t, "Civilopedia text does not end with a full stop")
    for nme, cnt in my_names.items():
        if cnt > 1:
            rep.err("names", "display name %r used %d times in the batch" % (nme, cnt))
    for o in my_options:
        nm_ = mytext.get("TXT_KEY_" + o, "")
        hit = live_names.get(norm_name(nm_))
        if hit:
            rep.warn(o, "the category name %r is also the display name of %s (the name is the coordinator's)" % (nm_, ", ".join(hit[:3])))
    for k in mytext:
        if k not in used_keys:
            rep.err(k, "text key is not used by any civic, option or attitude line of the batch")

    # ------------------------------------------------------------------------------------------------ art requests
    rows = open(F_ART, encoding="ascii").read().splitlines()
    if rows[0].split("\t") != ["id", "kind", "subject", "brief"]:
        rep.err("art_TI.tsv", "header is not id / kind / subject / brief")
    art = collections.OrderedDict()
    for r_ in rows[1:]:
        p = r_.split("\t")
        if len(p) != 4:
            rep.err("art_TI.tsv", "row with %d columns: %s" % (len(p), r_[:50]))
            continue
        if p[0] in art:
            rep.err("art_TI.tsv", "id twice: %s" % p[0])
        art[p[0]] = p
        if p[1] != "icon":
            rep.err(p[0], "art kind is %r, civics need 'icon'" % p[1])
        if len(p[3].split()) < 15:
            rep.err(p[0], "art brief is too short for a painter (%d words)" % len(p[3].split()))
    want = ["hz_civic_" + t[len("CIVIC_HZ_"):].lower() for t in civs]
    if list(art) != want:
        rep.err("art_TI.tsv", "the icon ids are not exactly one per civic in file order (missing %s, extra %s)" % (
            sorted(set(want) - set(art)), sorted(set(art) - set(want))))

    # ------------------------------------------------------------------------------------------------ AI
    mine_read = CMP.read_civics(F_CIV)
    by_t = dict((c["type"], c) for c in mine_read)
    for t, c in civs.items():
        if c["tech"] in ("NONE", ""):
            continue
        r_ = by_t[t]
        good = []
        for tag, v in r_["eff"].items():
            if tag in AI_SEES:
                if isinstance(v, int) and v > 0 or isinstance(v, tuple) and any(x > 0 for x in v) \
                        or isinstance(v, list) and any((x[1] if isinstance(x[1], int) else max(x[1])) > 0 for x in v):
                    good.append(tag)
            elif tag in NEGATIVE_IS_GOOD and isinstance(v, int) and v < 0:
                good.append(tag)
        if not good:
            rep.err(t, "no line the AI can see as a gain (it would rate the civic like an empty one minus its upkeep)")
        era = c["era"]
        if era in CMP.MODEL:
            per, flat, tot, infl = CMP.ai_estimate(r_, era)
            base = 6 * CMP.MODEL[era][0]
            c["ai"] = (tot, base)
            if tot < base:
                rep.warn(t, "my AI estimate (%.0f) is below an empty civic's (%d) for a peaceful %s-era empire" % (tot, base, era.title()))
        benefit = [p for p in c["props"] if (p[0] in ("PROPERTY_CRIME", "PROPERTY_DISEASE", "PROPERTY_AIR_POLLUTION", "PROPERTY_WATER_POLLUTION") and p[1] < 0)
                   or (p[0] == "PROPERTY_EDUCATION" and p[1] > 0)]
        if benefit:
            w = r_["eff"].get("iAIWeight", 0)
            rep.info(t, "property gain the AI cannot see: %s; iAIWeight %d" % (", ".join("%s %+d" % (p[0][9:].lower(), p[1]) for p in benefit), w))
        rev = [x for x in c["effect_tags"] if x in REV_ONLY]
        if rev:
            rep.info(t, "Revolution-only tags (inert without that game option): %s" % ", ".join(rev))

    # ------------------------------------------------------------------------------------------------ report
    print_report(rep)
    cnt = collections.Counter(c.get("option") for c in civs.values())
    print("verify_ti: %d civics (%s)" % (len(civs), ", ".join("%s %d" % (k.replace("CIVICOPTION_", ""), v) for k, v in cnt.items())))
    print("verify_ti: %d text keys, %d icon requests, option %s; plan rows %d; plan technologies %d (%s)" % (
        len(mytext), len(art), ", ".join(my_options), len(plan), len(hz),
        ", ".join("%s %d" % kv for kv in collections.Counter(v["source"] for v in hz.values()).items())))
    print("verify_ti: live types checked against: " + ", ".join("%s %d" % (k, len(v)) for k, v in live.items()))
    print("verify_ti: ERRORS %d   WARNINGS %d   (INFO %d)" % (len(rep.e), len(rep.w), len(rep.i)))
    return 1 if rep.e else 0


if __name__ == "__main__":
    sys.exit(main())
