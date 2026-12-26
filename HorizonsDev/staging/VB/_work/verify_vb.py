# -*- coding: ascii -*-
"""Static checks for batch VB (round 8: 20 civics, two in each of ten live categories, one of them the charter civic).

    python verify_vb.py            exit code 0 when there is no ERROR
    python selftest_vb.py          proves the checks bite: damaged copies of the batch, each must raise its ERROR

It reads the DELIVERED files (not the generator's table) and checks them against
  - the plan:            content\\r8\\CIVICS_PLAN_R8.tsv (rows of batch VB), TECH_DRAFT_R8.tsv / TECH_PLAN_R8.tsv
  - the LIVE game:       Assets\\XML and the MLF-enabled modules, rounds 1-7 of the pack included (buildings,
                         improvements, specialists, hurries, upkeeps, flavours, properties, civics, options, techs,
                         text keys), content\\r8\\names_existing_r8.tsv (display names of every kind, dead flags)
  - the other batches:   text keys and Types staged under HZ\\staging\\<other batches> (no key may be defined twice)
  - the engine rules:    content\\r7\\ENGINE_FACTS_R7_CIVIC.md (whitelist (a), template (b), traps (e)); the charter
                         rule of the brief (CvGame.cpp:7687, CvPlayer.cpp:8553)
  - the house rules:     content\\ROUND7_GUIDE.md "Civics", ROUND8_GUIDE.md 1.2-1.4 and 10, AGENT_RULES_R8.md 12

ERROR = must be fixed.  WARN = outside a sane range or otherwise unusual: every warning left is justified in
notes_VB.md.  INFO = for the reader. Structure and most checks follow staging\\TI\\_work\\verify_ti.py (round 7).
"""
import os, sys, re, glob, collections
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
STAGE = os.path.abspath(os.path.join(HERE, ".."))
for _a in sys.argv[1:]:
    if _a.startswith("--root="):          # selftest_vb.py points the checker at a damaged copy of the batch
        STAGE = os.path.abspath(_a[7:])
sys.path.insert(0, HERE)
import live_types as L
import compare_vb as CMP          # read_civics(), read_live_civics() and the AI estimate (batch TI's arithmetic)
M = L.M
HZ = L.HZ
R8 = os.path.join(HZ, "content", "r8")

BATCH = "VB"
CHARTER = "CIVIC_HZ_SOL_COMMONS"
# AI weights (first pass; reasons in notes_VB.md "AI"). A civic that is not listed must not carry the tag.
AI_WEIGHT = {
    "CIVIC_HZ_NATIONAL_INSURANCE": 3,       # its point is health, happiness and disease (counted only where lacking / unseen)
    "CIVIC_HZ_LONGEVITY_DIVIDEND": 3,       # health and great people; flat growth penalty sinks it in the AI's eyes
    "CIVIC_HZ_RIGHT_TO_DISCONNECT": 3,      # health and happiness are its whole point
    "CIVIC_HZ_MASS_HIGHER_EDUCATION": 3,    # education property
    "CIVIC_HZ_LIFELONG_LEARNING": 3,        # education property
    "CIVIC_HZ_DEBRIS_MITIGATION": 3,        # pollution property, building lines
    "CIVIC_HZ_PLANETARY_PROTECTION": 3,     # disease and pollution properties, health
    "CIVIC_HZ_PLANETARY_DEFENSE_COALITION": 2,   # happiness and attitude lines; as round 7's Solar Compact (+2)
}
# Round 11 language ladder (2026-11-28, content\r11\DECISIONS_R11.md decision 1): every Language civic is a clear step up
# from the one before it, so the two Language civics of this batch carry gold / research far above the whitelist's
# POS_MAX for their era. Their full CommerceModifiers are fixed here (gold, research, culture, espionage); a different
# value is an ERROR, and the POS_MAX warning does not apply to their gold and research. Language Academies has no
# iCivicHappiness any more (a value there is an ERROR).
LANGUAGE_LADDER = {
    "CIVIC_HZ_LANGUAGE_ACADEMIES": (31, 32, 6, 0),
    "CIVIC_HZ_PLAIN_LANGUAGE": (53, 53, 0, 0),
}
LADDER_NO_TAG = {"CIVIC_HZ_LANGUAGE_ACADEMIES": "iCivicHappiness"}
# lines every civic of a category carries in the live game (copied verbatim, as batch TI did)
NO, YES = "TXT_KEY_CIVIC_NO_SPEAK_SAME", "TXT_KEY_CIVIC_SPEAK_SAME"
LANGUAGE_BLOCK = [("CIVIC_NONVERBAL", -3, NO), ("CIVIC_NATIVE_LANGUAGE", -2, NO), ("CIVIC_TRADE_LANGUAGE", -1, NO),
                  ("CIVIC_CODIFIED", 1, YES), ("CIVIC_WORLD_LANGUAGE", 2, YES), ("CIVIC_UNIVERSAL_TRANSLATOR", 3, YES),
                  ("CIVIC_TELEPATHIC", 4, YES), ("CIVIC_XENOSEMIOTIC", 5, YES)]
GARBAGE_BLOCK = [("CIVIC_WASTE_TO_SEA", -1, "TXT_KEY_CIVIC_ATTITUDE_SEA_TRASH_TO_EVERYONE"),
                 ("CIVIC_WASTE_EXPORTATION", -1, "TXT_KEY_CIVIC_ATTITUDE_EXPORT_TRASH_TO_EVERYONE")]
MODERN_WORK_SPECIALISTS = ["SPECIALIST_SCIENTIST", "SPECIALIST_ENGINEER", "SPECIALIST_MERCHANT", "SPECIALIST_DOCTOR"]
FREE_LABOUR = [("BUILDING_WORLDVIEW_SLAVERY_ACTIVE", -3), ("BUILDING_EFFECT_EMANCIPATION_PROCLAMATION", 1)]

F_CIV = F_TXT = F_ART = F_NOTES = None


def set_paths():
    global F_CIV, F_TXT, F_ART, F_NOTES
    F_CIV = os.path.join(STAGE, "Modules", "Horizons", "Horizons_VB_CIV4CivicInfos.xml")
    F_TXT = os.path.join(STAGE, "XML", "GameText", "Modules", "Horizons", "Horizons_VB_CIV4GameText.xml")
    F_ART = os.path.join(STAGE, "art_VB.tsv")
    F_NOTES = os.path.join(STAGE, "notes_VB.md")


set_paths()
NS_INFO = "x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml"
TEXT_ROOT_ATTR = {"{http://www.w3.org/2001/XMLSchema-instance}schemaLocation": "http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd"}
BUTTON = re.compile(r"^Art/Interface/Buttons/Horizons/(hz_civic_[a-z0-9_]+)\.dds$")

ERAS = ["PREHISTORIC", "ANCIENT", "CLASSICAL", "MEDIEVAL", "RENAISSANCE", "INDUSTRIAL", "ATOMIC", "INFORMATION",
        "NANOTECH", "TRANSHUMAN", "GALACTIC"]
BAND = dict((e, 0 if i < 3 else (1 if i < 6 else 2)) for i, e in enumerate(ERAS))       # early / middle / late
E, MID, LATE = 0, 1, 2


def era_norm(s):
    s = (s or "").strip().upper().replace("C2C_ERA_", "")
    return "GALACTIC" if s == "STELLAR" else s


# ---- whitelist (a) of ENGINE_FACTS_R7_CIVIC.md (as batch TI) ---------------------------------------------------------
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
AI_SEES = set("""YieldModifiers CapitalYieldModifiers TradeYieldModifiers CommerceModifiers iTradeRoutes
iGreatPeopleRateModifier iGreatGeneralRateModifier iWorkerSpeedModifier iImprovementUpgradeRateModifier
iMilitaryProductionModifier iFreeUnitUpkeepMilitaryPopPercent iFreeUnitUpkeepCivilianPopPercent FreeSpecialistCounts
iFreeSpecialist ImprovementYieldChanges BuildingProductionModifiers UnitProductionModifiers UnitCombatProductionModifiers
SpecialistExtraCommerces iFreeExperience iAIWeight iStateReligionGreatPeopleRateModifier Hurrys""".split())
NEGATIVE_IS_GOOD = set("iDistanceMaintenanceModifier iNumCitiesMaintenanceModifier iWarWearinessModifier "
                       "iPopulationgrowthratepercentage".split())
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
    "iAttitudeShareMod": (-1, 1),
}
POS_MAX = {"YieldModifiers": (4, 6, 10), "CapitalYieldModifiers": (5, 5, 15), "TradeYieldModifiers": (4, 5, 10),
           "CommerceModifiers": (5, 7, 10), "CapitalCommerceModifiers": (5, 5, 10)}
UPKEEP_BAND = {E: {"UPKEEP_LOW"}, MID: {"UPKEEP_MEDIUM", "UPKEEP_HIGH"}, LATE: {"UPKEEP_HIGH", "UPKEEP_EXTREME"}}
UPKEEP_ERA = {"PREHISTORIC": {"UPKEEP_LOW"}, "ANCIENT": {"UPKEEP_LOW", "UPKEEP_MEDIUM"}, "CLASSICAL": {"UPKEEP_MEDIUM", "UPKEEP_LOW"},
              "MEDIEVAL": {"UPKEEP_MEDIUM", "UPKEEP_LOW"}, "RENAISSANCE": {"UPKEEP_MEDIUM", "UPKEEP_HIGH"}, "INDUSTRIAL": {"UPKEEP_HIGH"},
              "ATOMIC": {"UPKEEP_HIGH", "UPKEEP_MEDIUM"}, "INFORMATION": {"UPKEEP_HIGH"}, "NANOTECH": {"UPKEEP_HIGH", "UPKEEP_EXTREME"},
              "TRANSHUMAN": {"UPKEEP_HIGH"}, "GALACTIC": {"UPKEEP_EXTREME", "UPKEEP_HIGH"}}
PROPERTY = {   # property -> band -> (min, max) of the amount per turn; a positive crime / disease is a cost (live: up to +5)
    "PROPERTY_CRIME": {E: (-10, -2), MID: (-10, -2), LATE: (-25, -2)},
    "PROPERTY_EDUCATION": {E: (2, 7), MID: (2, 7), LATE: (2, 25)},
    "PROPERTY_DISEASE": {E: (-4, -2), MID: (-4, -2), LATE: (-4, -2)},
    "PROPERTY_AIR_POLLUTION": {E: (2, 5), MID: (-25, -5), LATE: (-50, -5)},
    "PROPERTY_WATER_POLLUTION": {E: (2, 5), MID: (-25, -5), LATE: (-50, -5)},
}
PROPERTY_COST_OK = {"PROPERTY_CRIME": 5, "PROPERTY_DISEASE": 5}     # live costs: Open Borders +4/+4, Open Habitats +5/+5
# the charter civic: tags whose positive value means nothing without a technology are banned, and so is every cost
# that a civilization without space cities would pay
CHARTER_OK = set("""iAnarchyLength iTradeRoutes iForeignTradeRouteModifier iAttitudeShareMod CivicAttitudeChanges
iCivicHappiness iExtraHealth iWarWearinessModifier YieldModifiers CommerceModifiers TradeYieldModifiers
BuildingHappinessChanges BuildingHealthChanges Flavors iAIWeight""".split())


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
    rows = open(os.path.join(R8, "CIVICS_PLAN_R8.tsv"), encoding="utf-8").read().splitlines()
    head = rows[0].split("\t")
    out = []
    for r in rows[1:]:
        if not r.strip():
            continue
        d = dict(zip(head, r.split("\t")))
        if d.get("batch") == BATCH:
            d["tech"] = d.get("tech", "").split(" ")[0]           # "TECH_HZ_STELLAR_COMMONS (scouted)"
            out.append(d)
    return out


def load_names_existing():
    """display name (normalised) -> [(kind, type, dead)] and the set of Types, from names_existing_r8.tsv."""
    names, types, dead = collections.defaultdict(list), set(), {}
    rows = open(os.path.join(R8, "names_existing_r8.tsv"), encoding="utf-8").read().splitlines()
    head = rows[0].split("\t")
    for r in rows[1:]:
        d = dict(zip(head, r.split("\t")))
        types.add(d.get("type", ""))
        dead[d.get("type", "")] = (d.get("dead", "") or "").strip()
        if d.get("name"):
            names[norm_name(d["name"])].append((d.get("kind"), d.get("type")))
    return names, types, dead


def other_staged():
    """Text keys and Types defined by the OTHER staged batches (HZ\\staging\\<XX>\\...)."""
    keys, types = {}, {}
    for d in glob.glob(os.path.join(HZ, "staging", "*")):
        b = os.path.basename(d)
        if b == BATCH or not os.path.isdir(d) or not re.match(r"^[A-Z0-9]{2,3}$", b):
            continue
        for f in glob.glob(os.path.join(d, "XML", "GameText", "**", "*.xml"), recursive=True):
            try:
                s = open(f, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
            for k in re.findall(r"<Tag>\s*([A-Z0-9_]+)\s*</Tag>", s):
                keys.setdefault(k, b)
        for f in glob.glob(os.path.join(d, "Modules", "**", "*.xml"), recursive=True):
            try:
                s = open(f, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
            for t in re.findall(r"<Type>\s*([A-Z0-9_]+)\s*</Type>", s):
                types.setdefault(t, b)
    return keys, types


_CACHE = {}


def reference():
    if not _CACHE:
        live, files = L.load_all()
        _CACHE["live"] = live
        _CACHE["techs"] = L.tech_table(live["tech"])
        _CACHE["hz"] = L.plan_techs()
        _CACHE["text"] = M.load_gametext()[0]
        _CACHE["plan"] = load_plan()
        _CACHE["shapes"] = live_shapes()
        _CACHE["lv"] = CMP.read_live_civics()
        _CACHE["names"] = load_names_existing()
        _CACHE["others"] = other_staged()
        _CACHE["xsd"] = etree.XMLSchema(etree.parse(os.path.join(M.XML, "Schema", "Civ4GameText.xsd")))
    return _CACHE


def print_report(rep):
    for l in rep.i + rep.w + rep.e:
        print(l)


def tech_era(tech, techs, hz):
    if tech in techs:
        return techs[tech]["era"], techs[tech]["enabled"], "live"
    if tech in hz:
        return era_norm(hz[tech]["era"]), True, hz[tech]["source"]
    return None, False, None


def main(stage=None):
    global STAGE
    if stage:
        STAGE = os.path.abspath(stage)
    set_paths()
    rep = Report()
    for f in (F_CIV, F_TXT, F_ART):
        if not os.path.isfile(f):
            print("ERROR  missing file", f)
            return 1
    ref = reference()
    live, techs, hz, text, plan = ref["live"], ref["techs"], ref["hz"], ref["text"], ref["plan"]
    live_paths, live_records = ref["shapes"]
    names_existing, types_existing, dead_flag = ref["names"]
    other_keys, other_types = ref["others"]
    all_live_types = set()
    for k, d in live.items():
        all_live_types |= set(d)

    # ------------------------------------------------------------------------------------------------ raw file checks
    parsed = {}
    for f in (F_CIV, F_TXT, F_ART):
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
        if f == F_CIV and re.search(rb"^ +<", raw, re.M):
            rep.err(who, "indentation with spaces (the house style is tabs)")
        if f != F_ART:
            try:
                parsed[f] = etree.parse(f)
            except etree.XMLSyntaxError as ex:
                rep.err(who, "not well-formed XML: %s" % ex)
    if len(parsed) < 2:
        print_report(rep)
        print("verify_vb: ERRORS %d   WARNINGS %d   (stopped: a file could not be parsed)" % (len(rep.e), len(rep.w)))
        return 1
    if glob.glob(os.path.join(STAGE, "Modules", "Horizons", "*CivicOptionInfos*")):
        rep.err("Modules", "batch VB adds no category: there must be no CivicOptionInfos file")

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
        if k in other_keys:
            rep.err(k, "text key is also defined by staged batch %s" % other_keys[k])
        if not re.match(r"^TXT_KEY_[A-Z0-9_]+$", k):
            rep.err(k, "text key is not of the form TXT_KEY_...")
        if v != v.strip() or "  " in v or "\n" in v or "\t" in v:
            rep.err(k, "text has leading / trailing / double white space or a line break")
        for ch in "<>&":
            if ch in v:
                rep.err(k, "text contains %r" % ch)
        if re.search(r"\[[A-Z_=0-9]+\]", v):
            rep.warn(k, "markup in a civic text")
        if "--" in v or " - " in v:
            rep.err(k, "a dash used as a long dash (ROUND8_GUIDE 1.2: no long dashes)")
        if k.startswith("TXT_KEY_CIVIC_ATTITUDE_HZ_"):
            if not k.startswith("TXT_KEY_CIVIC_ATTITUDE_HZ_VB_"):
                rep.err(k, "attitude reason keys of this batch are TXT_KEY_CIVIC_ATTITUDE_HZ_VB_<X>")
            if not re.match(r'^%D1_AttitudeChange: "[^"%]+"$', v):
                rep.err(k, 'attitude reason is not of the live form  %%D1_AttitudeChange: "..."  : %s' % v)
        elif "%" in v:
            rep.err(k, "'%' in a text (write 'percent')")
        if re.search(r"\b(he|him|his|she|her|hers)\b", v, re.I) and not k.endswith("_PEDIA"):
            rep.warn(k, "a gendered pronoun in a rules text")

    # ------------------------------------------------------------------------------------------------ the civic file
    croot = parsed[F_CIV].getroot()
    who = os.path.basename(F_CIV)
    if croot.tag != "{%s}Civ4CivicInfos" % NS_INFO:
        rep.err(who, "root is %s" % croot.tag)
    if [ln(c) for c in kids(croot)] != ["CivicInfos"]:
        rep.err(who, "root must hold exactly one CivicInfos")
    entries = [c for c in croot.iter() if ln(c) == "CivicInfo"]
    known_options = set(live["civicoption"])
    civs = collections.OrderedDict()
    used_keys = set()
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
        elif t in all_live_types or t in types_existing:
            rep.err(t, "Type already exists in the live game")
        if t in other_types:
            rep.err(t, "Type is also defined by staged batch %s" % other_types[t])
        if not re.match(r"^CIVIC_HZ_[A-Z0-9_]+$", t):
            rep.err(t, "Type is not CIVIC_HZ_<NAME>")
        civs[t] = {"el": ci, "tags": d, "line": ci.sourceline}
        if [ln(c) for c in ch[:len(IDENT)]] != IDENT:
            rep.err(t, "the entry does not start with %s in this order" % " ".join(IDENT))
        opt = txt(d["CivicOptionType"]) if "CivicOptionType" in d else ""
        if not opt:
            rep.err(t, "no <CivicOptionType> (trap 4)")
        elif opt not in known_options:
            rep.err(t, "unknown CivicOptionType %s (it must be a LIVE category)" % opt)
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
        era, enabled, src = tech_era(tech, techs, hz)
        if tech in ("NONE", ""):
            rep.err(t, "no technology: a tech-less civic in an old category (ROUND7_GUIDE Civics)")
        elif src is None:
            rep.err(t, "TechPrereq %s is neither a live technology nor a TECH_HZ_* of the round-8 plan or draft (trap 3)" % tech)
        elif not enabled:
            rep.err(t, "TechPrereq %s is a DISABLED technology (dead content)" % tech)
        elif src != "live":
            rep.info(t, "TechPrereq %s is a round-8 technology (%s): it must be emitted by the weave tool before install" % (tech, src))
        civs[t]["era"] = era
        band = BAND.get(era, E)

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
                p, x = [], sub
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
                    p, x = [], rec
                    while x is not ci:
                        p.append(ln(x))
                        x = x.getparent()
                    p = "/".join(reversed(p))
                    if tuple(names) not in live_records.get(p, set()):
                        rep.err(t, "<%s>: children %s are not in a live order" % (p, names))
        civs[t]["effect_tags"] = effect_tags

        # scalars
        civs[t]["scalars"] = {}
        for name in effect_tags:
            c = d[name]
            if len(kids(c)):
                continue
            v = txt(c)
            if name == "Upkeep":
                civs[t]["upkeep"] = v
                if v not in live["upkeep"]:
                    rep.err(t, "unknown Upkeep %r" % v)
                elif era and v not in (UPKEEP_BAND[band] | UPKEEP_ERA.get(era, set())):
                    rep.warn(t, "Upkeep %s is unusual for the %s era (band %s, most common %s)" % (
                        v[7:], era.title(), "/".join(sorted(x[7:] for x in UPKEEP_BAND[band])),
                        "/".join(sorted(x[7:] for x in UPKEEP_ERA.get(era, [])))))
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
            civs[t]["scalars"][name] = iv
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
                elif not (-25 <= iv <= -5 or 5 <= iv <= 50):
                    rep.warn(t, "iPopulationgrowthratepercentage %+d is outside -25..-5 / +5..+50" % iv)
                continue
            if name == "iAIWeight":
                if not -10 <= iv <= 10:
                    rep.err(t, "iAIWeight %d: per-city weights stay within -10..10 (ROUND8_GUIDE 10)" % iv)
                continue
            if name == "iMilitaryProductionModifier" and -10 <= iv < 0:
                continue                                       # live trade-off form (Green -5, round 7's Solar Compact -10)
            r = RANGES.get(name)
            if r is None:
                rep.warn(t, "<%s> has no range in the whitelist table" % name)
                continue
            lo, hi = r[band] if isinstance(r, dict) else r
            if not lo <= iv <= hi:
                rep.warn(t, "%s %+d is outside the whitelist's sane range %+d..%+d" % (name, iv, lo, hi))
        if "Upkeep" not in effect_tags:
            civs[t]["upkeep"] = None
            if t != CHARTER:
                rep.err(t, "no <Upkeep>: a civic is a choice with a price (only the charter civic is exempt)")
        if t in LADDER_NO_TAG and LADDER_NO_TAG[t] in d:
            rep.err(t, "<%s> is present: the round-11 language ladder removed it" % LADDER_NO_TAG[t])
        try:
            have_w = int(txt(d["iAIWeight"])) if "iAIWeight" in d else 0
        except ValueError:
            have_w = None
        want_w = AI_WEIGHT.get(t, 0)
        if have_w != want_w:
            rep.err(t, "iAIWeight %s, the weight table says %+d" % (have_w, want_w))

        # positional lists
        civs[t]["fixed"] = {}
        for name, (child, nfix) in FIXED.items():
            if name not in d:
                continue
            vals = kids(d[name])
            if [ln(v) for v in vals] != [child] * nfix:
                rep.err(t, "<%s> must hold exactly %d <%s>" % (name, nfix, child))
                continue
            nums = [int(txt(v)) for v in vals]
            civs[t]["fixed"][name] = nums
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
                    if x > mx:
                        rep.warn(t, "%s value %+d is above the whitelist's %d for the %s era" % (name, x, mx, (era or "?").title()))
                    if x < 0:
                        floor = -5 if ERAS.index(era or "PREHISTORIC") <= ERAS.index("ATOMIC") else -20
                        if x < floor:
                            rep.warn(t, "%s trade-off value %d is below %d" % (name, x, floor))

        # pair lists
        civs[t]["pairs"] = {}
        for name, (recname, ttag, kind, vtag) in PAIRS.items():
            if name not in d:
                continue
            seen, lst = set(), []
            for r_ in kids(d[name]):
                kk = kids(r_)
                if ln(r_) != recname or [ln(k) for k in kk] != [ttag, vtag]:
                    rep.err(t, "<%s>: entry is not %s / %s / %s" % (name, recname, ttag, vtag))
                    continue
                ty, val = txt(kk[0]), txt(kk[1])
                if ty not in live[kind]:
                    rep.err(t, "<%s>: %s is not a live %s%s" % (name, ty, kind,
                            " (trap 5: silent, lands on another building)" if name == "BuildingProductionModifiers" else ""))
                elif dead_flag.get(ty):
                    rep.err(t, "<%s>: %s is dead content (%s)" % (name, ty, dead_flag[ty]))
                if kind in ("building", "unit") and ty in live[kind]:
                    pt = live[kind][ty].get("PrereqTech")
                    if pt and pt in techs and not techs[pt]["enabled"]:
                        rep.err(t, "<%s>: %s needs the DISABLED technology %s (dead content)" % (name, ty, pt))
                if ty in seen:
                    rep.err(t, "<%s>: %s listed twice" % (name, ty))
                seen.add(ty)
                try:
                    iv = int(val)
                except ValueError:
                    rep.err(t, "<%s>: value %r is not an integer" % (name, val))
                    continue
                lst.append((ty, iv))
                if name in ("Hurrys", "SpecialistValids") and iv != 1:
                    rep.err(t, "<%s>: flag must be 1" % name)
                if name in ("BuildingHappinessChanges", "BuildingHealthChanges") and not (-3 <= iv <= 3 and iv != 0):
                    (rep.err if abs(iv) > 5 else rep.warn)(t, "%s %s %+d is outside 1..3" % (name, ty, iv))
                if name == "BuildingProductionModifiers" and not 5 <= iv <= 20:
                    rep.warn(t, "BuildingProductionModifiers %s %+d is outside 5..20" % (ty, iv))
                if name == "Flavors" and not 1 <= iv <= 10:
                    rep.warn(t, "Flavors %s %d is outside 1..10" % (ty, iv))
            civs[t]["pairs"][name] = lst
        civs[t]["improvements"] = []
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
                elif dead_flag.get(ty):
                    rep.err(t, "ImprovementYieldChanges: %s is dead content" % ty)
                else:
                    pt = live["improvement"][ty].get("PrereqTech")
                    if pt and pt in techs and not techs[pt]["enabled"]:
                        rep.err(t, "ImprovementYieldChanges: %s needs the DISABLED technology %s" % (ty, pt))
                if ty in seen:
                    rep.err(t, "ImprovementYieldChanges: %s listed twice" % ty)
                seen.add(ty)
                ys = [int(txt(y)) for y in kids(kk[1])]
                civs[t]["improvements"].append((ty, ys))
                if any(abs(y) > 1 for y in ys):
                    rep.warn(t, "ImprovementYieldChanges %s: a value above 1" % ty)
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
                    a = int(am)
                    if pr in PROPERTY_COST_OK and 0 < a <= PROPERTY_COST_OK[pr]:
                        rep.info(t, "%s %+d per turn: a cost in the live form (Open Borders +4, Open Habitats +5)" % (pr, a))
                    elif not lo <= a <= hi:
                        rep.warn(t, "%s %+d per turn is outside the whitelist's %+d..%+d for the %s era" % (pr, a, lo, hi, (era or "?").title()))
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

    for t, c in civs.items():
        for cv, val, key in c["attitudes"]:
            if cv not in live["civic"] and cv not in civs:
                rep.err(t, "CivicAttitudeChanges: %s is neither a live civic nor defined in this file (silently dropped in pass 3)" % cv)

    # ------------------------------------------------------------------------------------------------ plan
    if len(plan) != 20:
        rep.err("plan", "expected 20 rows of batch VB in CIVICS_PLAN_R8.tsv, found %d" % len(plan))
    plan_by = dict((r["type"], r) for r in plan)
    for t in civs:
        if t not in plan_by:
            rep.err(t, "not in the plan for batch VB")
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
        if c.get("tech") != r["tech"]:
            rep.err(t, "technology %s, the plan says %s" % (c.get("tech"), r["tech"]))
        if c.get("era") and c["era"] != era_norm(r["era"]):
            rep.err(t, "its technology %s is of the %s era, the plan says %s" % (c.get("tech"), c["era"], r["era"]))
        if (r.get("charter", "").strip() == "yes") != (t == CHARTER):
            rep.err(t, "charter flag of the plan and this checker's CHARTER disagree")

    # ------------------------------------------------------------------------------------------------ categories
    lv = ref["lv"]
    live_by_opt = collections.defaultdict(list)
    for c in lv:
        live_by_opt[c["option"]].append(c)
    cnt_opt = collections.Counter(c.get("option") for c in civs.values())
    for opt, n in cnt_opt.items():
        if n != 2:
            rep.err(opt, "%d civics of batch VB in this category; the plan has two per category" % n)
    for opt in sorted(cnt_opt):
        mine = [(t, c) for t, c in civs.items() if c.get("option") == opt]
        live_w = [int(x["anarchy"] or 0) for x in live_by_opt.get(opt, []) if x["tech"] not in ("NONE", "", None)]
        cnt_w = collections.Counter(live_w)
        rule = max(sorted(cnt_w), key=lambda w: cnt_w[w]) if cnt_w else 1
        rep.info(opt, "anarchy weight of a new civic: %d (live non-default civics: %s)" % (
            rule, ", ".join("%d x weight %d" % (cnt_w[w], w) for w in sorted(cnt_w))))
        for t, c in mine:
            a = c.get("anarchy")
            if a is None:
                rep.err(t, "no iAnarchyLength: the category's rule gives %d" % rule)
            elif a != rule:
                rep.err(t, "iAnarchyLength %d, the category's rule (most common live weight) gives %d" % (a, rule))
        n_total = len(mine) + len(live_by_opt.get(opt, []))
        if n_total > 18:
            rep.warn(opt, "%d civics in the category with round 7 and batch VB (icon display fits 18 at 1,123 pixels); "
                          "batch VA / VP do not touch this category" % n_total)

    # house patterns of the categories
    for t, c in civs.items():
        opt = c.get("option")
        att = [(a, b, k) for a, b, k in c["attitudes"]]
        if opt == "CIVICOPTION_LANGUAGE" and att[:len(LANGUAGE_BLOCK)] != LANGUAGE_BLOCK:
            rep.err(t, "a Language civic carries the live Language attitude block first, verbatim")
        if opt == "CIVICOPTION_GARBAGE" and att[:len(GARBAGE_BLOCK)] != GARBAGE_BLOCK:
            rep.err(t, "a Garbage civic carries the live Garbage attitude block first, verbatim")
        if opt == "CIVICOPTION_WORKFORCE" and c["era"] in ERAS and ERAS.index(c["era"]) >= ERAS.index("INDUSTRIAL"):
            sv = [s for s, n in c["pairs"].get("SpecialistValids", [])]
            if sv != MODERN_WORK_SPECIALISTS:
                rep.err(t, "an industrial-age Workforce civic keeps scientists / engineers / merchants / doctors unlimited "
                           "(the player's megacities depend on it): %s" % sv)
            bh = dict(c["pairs"].get("BuildingHappinessChanges", []))
            for b, n in FREE_LABOUR:
                if bh.get(b) != n:
                    rep.err(t, "an industrial-age Workforce civic carries the live slavery line %s %+d" % (b, n))
        if opt == "CIVICOPTION_CURRENCY" and "HURRY_GOLD" not in [h for h, n in c["pairs"].get("Hurrys", [])]:
            rep.err(t, "every live Currency civic after the Classical era allows HURRY_GOLD: dropping it would take a "
                       "power away from a player who switches")

    # ------------------------------------------------------------------------------------------------ the charter
    if CHARTER not in civs:
        rep.err(CHARTER, "the charter civic is missing")
    else:
        c = civs[CHARTER]
        if c.get("option") != "CIVICOPTION_HZ_FOREIGN":
            rep.err(CHARTER, "the charter civic belongs to Foreign Affairs (plan)")
        if c.get("upkeep"):
            rep.err(CHARTER, "the charter civic may be forced on anyone: no Upkeep")
        for name in c["effect_tags"]:
            if name not in CHARTER_OK and name != "Upkeep":
                rep.err(CHARTER, "<%s> is not allowed on the charter civic (needs a technology to make sense, or a cost "
                                 "for everybody)" % name)
        for name, v in c["scalars"].items():
            if name in ("iAnarchyLength", "iAIWeight"):
                continue
            if (name == "iWarWearinessModifier" and v > 0) or (name != "iWarWearinessModifier" and v < 0):
                rep.err(CHARTER, "<%s> %+d is a cost that a forced civilization would pay" % (name, v))
        for name, nums in c["fixed"].items():
            if any(x < 0 for x in nums):
                rep.err(CHARTER, "<%s> has a negative value: a cost for everybody" % name)
        for name in ("BuildingHappinessChanges", "BuildingHealthChanges"):
            for b, n in c["pairs"].get(name, []):
                if n > 0:
                    rep.err(CHARTER, "%s +%d on %s: a positive line that needs a technology" % (name, n, b))
                    continue
                pt = live["building"].get(b, {}).get("PrereqTech") if b in live["building"] else None
                if not pt or pt not in techs or ERAS.index(techs[pt]["era"]) < ERAS.index("INFORMATION"):
                    rep.err(CHARTER, "%s %d on %s: a cost may sit only on a space-age building (its technology %s)" % (name, n, b, pt))
        for cv, n, k in c["attitudes"]:
            if n > 0:
                rep.warn(CHARTER, "positive attitude line toward %s (lines act on the AI that runs the charter)" % cv)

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
            rep.err(t, "display name %r is already a live text: %s" % (name, ", ".join(hit[:4])))
        hit2 = names_existing.get(norm_name(name))
        if hit2:
            rep.err(t, "display name %r is in names_existing_r8.tsv: %s" % (name, ", ".join("%s %s" % x for x in hit2[:4])))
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
        if len(strat.split()) > 60:
            rep.err(t, "Strategy text is %d words (the pack's validator warns above 60)" % len(strat.split()))
        if not pedia.endswith("."):
            rep.err(t, "Civilopedia text does not end with a full stop")
    for nme, cnt in my_names.items():
        if cnt > 1:
            rep.err("names", "display name %r used %d times in the batch" % (nme, cnt))
    for k in mytext:
        if k not in used_keys:
            rep.err(k, "text key is not used by any civic or attitude line of the batch")

    # ------------------------------------------------------------------------------------------------ art requests
    rows = open(F_ART, encoding="ascii").read().splitlines()
    if rows[0].split("\t") != ["id", "kind", "subject", "brief"]:
        rep.err("art_VB.tsv", "header is not id / kind / subject / brief")
    art = collections.OrderedDict()
    for r_ in rows[1:]:
        p = r_.split("\t")
        if len(p) != 4:
            rep.err("art_VB.tsv", "row with %d columns: %s" % (len(p), r_[:50]))
            continue
        if p[0] in art:
            rep.err("art_VB.tsv", "id twice: %s" % p[0])
        art[p[0]] = p
        if p[1] != "icon":
            rep.err(p[0], "art kind is %r, civics need 'icon'" % p[1])
        if len(p[3].split()) < 25:
            rep.err(p[0], "art brief is too short for a painter (%d words)" % len(p[3].split()))
    want = ["hz_civic_" + t[len("CIVIC_HZ_"):].lower() for t in civs]
    if list(art) != want:
        rep.err("art_VB.tsv", "the icon ids are not exactly one per civic in file order (missing %s, extra %s)" % (
            sorted(set(want) - set(art)), sorted(set(art) - set(want))))

    # ------------------------------------------------------------------------------------------------ notes
    if not os.path.isfile(F_NOTES):
        rep.err("notes_VB.md", "missing")
    else:
        notes = open(F_NOTES, encoding="utf-8").read()
        for t in civs:
            nme = mytext.get("TXT_KEY_" + t, "")
            if nme and nme not in notes:
                rep.err("notes_VB.md", "does not mention %s" % nme)
        if "## Sources" not in notes:
            rep.err("notes_VB.md", "no '## Sources' section")

    # ------------------------------------------------------------------------------------------------ AI
    mine_read = CMP.read_civics(F_CIV)
    by_t = dict((c["type"], c) for c in mine_read)
    for t, c in civs.items():
        r_ = by_t.get(t)
        if r_ is None:
            continue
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
            if tot < base:
                rep.warn(t, "AI estimate %.0f is below an empty civic's %d for a peaceful %s-era model empire "
                            "(batch TI's arithmetic; see compare_VB.md)" % (tot, base, era.title()))

    # ------------------------------------------------------------------------------------------------ report
    print_report(rep)
    print("verify_vb: %d civics (%s)" % (len(civs), ", ".join("%s %d" % (k.replace("CIVICOPTION_", ""), v) for k, v in cnt_opt.items())))
    print("verify_vb: %d text keys, %d icon requests; plan rows %d; round-8 technologies known %d (%s); other staged "
          "batches: %d text keys, %d Types" % (len(mytext), len(art), len(plan), len(hz),
          ", ".join("%s %d" % kv for kv in collections.Counter(v["source"] for v in hz.values()).items()),
          len(other_keys), len(other_types)))
    print("verify_vb: live types checked against: " + ", ".join("%s %d" % (k, len(v)) for k, v in live.items()))
    print("verify_vb: ERRORS %d   WARNINGS %d   (INFO %d)" % (len(rep.e), len(rep.w), len(rep.i)))
    return 1 if rep.e else 0


if __name__ == "__main__":
    sys.exit(main())
