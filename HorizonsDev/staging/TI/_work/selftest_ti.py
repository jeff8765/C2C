# -*- coding: ascii -*-
"""Proves that verify_ti.py bites: each case damages a COPY of the delivered batch in one way and the checker must
answer with the expected ERROR text (and exit code 1). The real batch must pass with exit code 0.

    python selftest_ti.py          (writes only under _work\\_selftest, removed at the end)
"""
import os, sys, re, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
STAGE = os.path.abspath(os.path.join(HERE, ".."))
TMP = os.path.join(HERE, "_selftest")
CIV = os.path.join("Modules", "Horizons", "Horizons_TI_CIV4CivicInfos.xml")
OPT = os.path.join("Modules", "Horizons", "Horizons_TI_CIV4CivicOptionInfos.xml")
TXT = os.path.join("XML", "GameText", "Modules", "Horizons", "Horizons_TI_CIV4GameText.xml")
ART = "art_TI.tsv"


def sub(old, new, count=1):
    def f(s):
        assert s.count(old) >= 1, "selftest pattern not found: %r" % old[:60]
        return s.replace(old, new, count)
    return f


def rx(pat, new, flags=re.S):
    def f(s):
        out, n = re.subn(pat, new, s, count=1, flags=flags)
        assert n == 1, "selftest pattern not found: %r" % pat[:60]
        return out
    return f


def move_isolation(s):
    """put the default AFTER Tribute"""
    m = re.search(r"\t\t<CivicInfo>\n\t\t\t<CivicOptionType>CIVICOPTION_HZ_FOREIGN</CivicOptionType>\n\t\t\t<Type>CIVIC_HZ_ISOLATION</Type>.*?</CivicInfo>\n", s, re.S)
    iso = m.group(0)
    s = s.replace(iso, "")
    m2 = re.search(r"<Type>CIVIC_HZ_TRIBUTE</Type>.*?</CivicInfo>\n", s, re.S)
    return s[:m2.end()] + iso + s[m2.end():]


CASES = [
    # (name, file, mutation, text the checker must print)
    ("unknown building in BuildingProductionModifiers", CIV, sub("<BuildingType>BUILDING_GRANARY</BuildingType>", "<BuildingType>BUILDING_GRANERY</BuildingType>"), "BUILDING_GRANERY is not a live building (trap 5"),
    ("unknown building in BuildingHappinessChanges", CIV, sub("<BuildingType>BUILDING_TAVERN</BuildingType>", "<BuildingType>BUILDING_TAVERNE</BuildingType>"), "BUILDING_TAVERNE is not a live building"),
    ("unknown improvement", CIV, sub("<ImprovementType>IMPROVEMENT_FARM</ImprovementType>", "<ImprovementType>IMPROVEMENT_FARMS</ImprovementType>"), "IMPROVEMENT_FARMS is not a live improvement"),
    ("unknown specialist", CIV, sub("<SpecialistType>SPECIALIST_MERCHANT</SpecialistType>", "<SpecialistType>SPECIALIST_TRADER</SpecialistType>"), "SPECIALIST_TRADER is not a live specialist"),
    ("unknown unit combat", CIV, sub("UNITCOMBAT_STEAM_SHIPS", "UNITCOMBAT_STEAMSHIPS"), "UNITCOMBAT_STEAMSHIPS is not a live unitcombat"),
    ("unknown property", CIV, sub("<PropertyType>PROPERTY_CRIME</PropertyType>", "<PropertyType>PROPERTY_CRIMES</PropertyType>"), "PROPERTY_CRIMES is not a live property"),
    ("unknown flavour", CIV, sub("<FlavorType>FLAVOR_GOLD</FlavorType>", "<FlavorType>FLAVOR_MONEY</FlavorType>"), "FLAVOR_MONEY is not a live flavor"),
    ("unknown upkeep", CIV, sub("<Upkeep>UPKEEP_LOW</Upkeep>", "<Upkeep>UPKEEP_TINY</Upkeep>"), "unknown Upkeep 'UPKEEP_TINY'"),
    ("unknown hurry", CIV, sub("<HurryType>HURRY_GOLD</HurryType>", "<HurryType>HURRY_CASH</HurryType>"), "HURRY_CASH is not a live hurry"),
    ("attitude toward an unknown civic", CIV, sub("<CivicType>CIVIC_HZ_SOFT_POWER</CivicType>", "<CivicType>CIVIC_HZ_SOFTPOWER</CivicType>"), "CIVIC_HZ_SOFTPOWER is neither a live civic nor defined in this file"),
    ("attitude reason text missing", CIV, sub("<Description>TXT_KEY_CIVIC_ATTITUDE_HZ_PACT</Description>", "<Description>TXT_KEY_CIVIC_ATTITUDE_HZ_PACTS</Description>"), "reason text TXT_KEY_CIVIC_ATTITUDE_HZ_PACTS exists neither live nor in the text file"),
    ("entry for a live civic", CIV, sub("<Type>CIVIC_HZ_TRIBUTE</Type>", "<Type>CIVIC_TRIBAL</Type>"), "entry for a LIVE civic"),
    ("Type twice", CIV, sub("<Type>CIVIC_HZ_TRIBUTE</Type>", "<Type>CIVIC_HZ_SOFT_POWER</Type>"), "Type twice in the file"),
    ("technology that does not exist", CIV, sub("<TechPrereq>TECH_HZ_TREATIES</TechPrereq>", "<TechPrereq>TECH_HZ_TREATY</TechPrereq>"), "is neither a live technology nor a TECH_HZ_* of the plan"),
    ("disabled technology", CIV, sub("<TechPrereq>TECH_SLAVERY</TechPrereq>", "<TechPrereq>TECH_TIME_TRAVEL</TechPrereq>"), "is a DISABLED technology"),
    ("Tribute back on Chiefdom (decision of 2026-11-14)", CIV, sub("<TechPrereq>TECH_SLAVERY</TechPrereq>", "<TechPrereq>TECH_CHIEFDOM</TechPrereq>"), "technology TECH_CHIEFDOM, the coordinator's decision of 2026-11-14 says TECH_SLAVERY"),
    ("category under its first name (decision of 2026-11-14)", TXT, sub("<English>Foreign Affairs</English>", "<English>Foreign Policy</English>"), "the option's name is 'Foreign Policy', the coordinator's decision"),
    ("new civic that switches free (rule of 2026-11-14)", CIV, sub("<TechPrereq>TECH_SLAVERY</TechPrereq>\n\t\t\t<iAnarchyLength>1</iAnarchyLength>", "<TechPrereq>TECH_SLAVERY</TechPrereq>\n\t\t\t<iAnarchyLength>0</iAnarchyLength>"), "iAnarchyLength 0, the rule of 2026-11-14 gives 1"),
    ("new civic with a weight where the live civics switch free", CIV, sub("<TechPrereq>TECH_HZ_SCRIBAL_SCHOOLS</TechPrereq>\n\t\t\t<iAnarchyLength>0</iAnarchyLength>", "<TechPrereq>TECH_HZ_SCRIBAL_SCHOOLS</TechPrereq>\n\t\t\t<iAnarchyLength>1</iAnarchyLength>"), "iAnarchyLength 1, the rule of 2026-11-14 gives 0"),
    ("AI weight that is not the table's", CIV, sub("<iAIWeight>-4</iAIWeight>", "<iAIWeight>4</iAIWeight>"), "iAIWeight 4, the weight table of 2026-11-14 says -4"),
    ("AI weight on a civic that has none in the table", CIV, sub("<iTradeRoutes>2</iTradeRoutes>", "<iTradeRoutes>2</iTradeRoutes>\n\t\t\t<iAIWeight>5</iAIWeight>"), "iAIWeight 5, the weight table of 2026-11-14 says +0"),
    ("old technology name of the draft", CIV, sub("<TechPrereq>TECH_HZ_HYPERTEXT</TechPrereq>", "<TechPrereq>TECH_HZ_WORLD_WIDE_WEB</TechPrereq>"), "TECH_HZ_WORLD_WIDE_WEB is neither a live technology"),
    ("tech-less civic in an old category", CIV, sub("<TechPrereq>TECH_HZ_BRICKMAKING</TechPrereq>", "<TechPrereq>NONE</TechPrereq>"), "tech-less civic in an OLD category"),
    ("default of the new category not first", CIV, move_isolation, "is not the FIRST entry of its category"),
    ("default of the new category with an effect", CIV, sub("<TechPrereq>NONE</TechPrereq>\n\t\t\t<iAnarchyLength>0</iAnarchyLength>", "<TechPrereq>NONE</TechPrereq>\n\t\t\t<iAnarchyLength>0</iAnarchyLength>\n\t\t\t<iTradeRoutes>1</iTradeRoutes>"), "the default of a new category must carry no effect tag"),
    ("default of the new category with upkeep", CIV, sub("<TechPrereq>NONE</TechPrereq>\n\t\t\t<iAnarchyLength>0</iAnarchyLength>", "<TechPrereq>NONE</TechPrereq>\n\t\t\t<iAnarchyLength>0</iAnarchyLength>\n\t\t\t<Upkeep>UPKEEP_LOW</Upkeep>"), "the default of a new category must carry no effect tag"),
    ("no tech-less civic in the new category", CIV, sub("<TechPrereq>NONE</TechPrereq>", "<TechPrereq>TECH_CHIEFDOM</TechPrereq>"), "needs exactly ONE tech-less civic"),
    ("CivicOptionType missing", CIV, sub("\t\t\t<CivicOptionType>CIVICOPTION_GARBAGE</CivicOptionType>\n", ""), "no <CivicOptionType> (trap 4)"),
    ("unknown category", CIV, sub("<CivicOptionType>CIVICOPTION_GARBAGE</CivicOptionType>", "<CivicOptionType>CIVICOPTION_WASTE</CivicOptionType>"), "unknown CivicOptionType CIVICOPTION_WASTE"),
    ("tag off the whitelist", CIV, sub("<iTradeRoutes>2</iTradeRoutes>", "<iTradeRoutes>2</iTradeRoutes>\n\t\t\t<iSharedCivicTradeRouteModifier>5</iSharedCivicTradeRouteModifier>"), "<iSharedCivicTradeRouteModifier> is not on the whitelist"),
    ("tag of the DO NOT USE list", CIV, sub("<iTradeRoutes>2</iTradeRoutes>", "<iTradeRoutes>2</iTradeRoutes>\n\t\t\t<iCityLimit>5</iCityLimit>"), "<iCityLimit> is on the DO NOT USE list"),
    ("inflation", CIV, sub("<iTradeRoutes>2</iTradeRoutes>", "<iTradeRoutes>2</iTradeRoutes>\n\t\t\t<iInflation>-10</iInflation>"), "iInflation must stay 0"),
    ("pair list in the wrong order", CIV, sub("<BuildingType>BUILDING_BANK</BuildingType>\n\t\t\t\t\t<iProductionModifier>20</iProductionModifier>", "<iProductionModifier>20</iProductionModifier>\n\t\t\t\t\t<BuildingType>BUILDING_BANK</BuildingType>"), "are not in a live order"),
    ("yield list too short", CIV, sub("<YieldModifiers>\n\t\t\t\t<iYield>2</iYield>\n\t\t\t\t<iYield>4</iYield>\n\t\t\t\t<iYield>0</iYield>", "<YieldModifiers>\n\t\t\t\t<iYield>2</iYield>\n\t\t\t\t<iYield>4</iYield>"), "<YieldModifiers> must hold exactly 3 <iYield>"),
    ("misspelt tag inside a list", CIV, sub("<iAmountPerTurn>-3</iAmountPerTurn>", "<iAmount>-3</iAmount>"), "does not occur in the live civic file"),
    ("growth tag that breaks the game", CIV, sub("<iPopulationgrowthratepercentage>30</iPopulationgrowthratepercentage>", "<iPopulationgrowthratepercentage>-100</iPopulationgrowthratepercentage>"), "breaks growth (trap 12)"),
    ("wrong button path", CIV, sub("Art/Interface/Buttons/Horizons/hz_civic_tribute.dds", "Art/Interface/Buttons/hz_civic_tribute.dds"), "<Button> is"),
    ("wrong text key in an entry", CIV, sub("<Strategy>TXT_KEY_CIVIC_HZ_TRIBUTE_STRATEGY</Strategy>", "<Strategy>TXT_KEY_CIVIC_HZ_TRIBUTE_STRAT</Strategy>"), "<Strategy> is TXT_KEY_CIVIC_HZ_TRIBUTE_STRAT"),
    ("option with an extra tag", OPT, sub("</Description>", "</Description>\n\t\t\t<bPolicy>1</bPolicy>"), "must hold Type and Description and nothing else"),
    ("text with a foreign-language child", TXT, sub("<English>Tribute</English>", "<English>Tribute</English>\n\t\t<French>Tribut</French>"), "is not exactly TEXT / Tag / English"),
    ("text not ASCII", TXT, sub("<English>Tribute</English>", "<English>Tribut\xe9</English>"), "not ASCII"),
    ("percent sign in a text", TXT, sub("up to thirty percent", "up to 30%"), "'%' in a text"),
    ("text key missing", TXT, rx(r"\t<TEXT>\n\t\t<Tag>TXT_KEY_CIVIC_HZ_TRIBUTE_STRATEGY</Tag>.*?</TEXT>\n", ""), "text key TXT_KEY_CIVIC_HZ_TRIBUTE_STRATEGY is missing"),
    ("name differs from the plan", TXT, sub("<English>Tribute</English>", "<English>Tributes</English>"), "the plan says 'Tribute'"),
    ("name collides with a live name", TXT, sub("<English>Corvee Labor</English>", "<English>Serfdom</English>"), "is already used by"),
    ("pedia too short", TXT, rx(r"(<Tag>TXT_KEY_CIVIC_HZ_TRIBUTE_PEDIA</Tag>\n\t\t<English>)[^<]*", r"\1Tribute is what the weak pay the strong."), "Civilopedia text has"),
    ("strategy of three sentences", TXT, rx(r"(<Tag>TXT_KEY_CIVIC_HZ_ISOLATION_STRATEGY</Tag>\n\t\t<English>)[^<]*", r"\1One. Two. Three."), "Strategy text has 3 sentences"),
    ("attitude text without the number placeholder", TXT, sub('%D1_AttitudeChange: "An attack on you is an attack on us"', '"An attack on you is an attack on us"'), "attitude reason is not of the live form"),
    ("stray text key", TXT, sub("</Civ4GameText>", "\t<TEXT>\n\t\t<Tag>TXT_KEY_CIVIC_HZ_NOBODY</Tag>\n\t\t<English>Nobody</English>\n\t</TEXT>\n</Civ4GameText>"), "is not used by any civic"),
    ("art row missing", ART, rx(r"hz_civic_tribute\t[^\n]*\n", "", 0), "the icon ids are not exactly one per civic"),
    ("language ladder value (round 11)", CIV, sub("<iCommerce>22</iCommerce>\n\t\t\t\t<iCommerce>23</iCommerce>", "<iCommerce>3</iCommerce>\n\t\t\t\t<iCommerce>23</iCommerce>"), "the round-11 language ladder says"),
]


def run(root):
    """The checker in this process (its live reference data is loaded once), output captured."""
    import io, contextlib, traceback
    sys.path.insert(0, HERE)
    import verify_ti
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try:
            code = verify_ti.main(root)
        except Exception:
            code = 99
            traceback.print_exc(file=buf)
    return code, buf.getvalue()


def main():
    code, out = run(STAGE)
    last = out.strip().splitlines()[-1] if out.strip() else ""
    print("%-58s %s" % ("the delivered batch", "PASS (" + last + ")" if code == 0 else "FAIL: exit %d" % code))
    bad = 0 if code == 0 else 1
    for name, rel, mut, expect in CASES:
        if os.path.isdir(TMP):
            shutil.rmtree(TMP)
        for f in (CIV, OPT, TXT, ART):
            os.makedirs(os.path.dirname(os.path.join(TMP, f)), exist_ok=True)
            shutil.copyfile(os.path.join(STAGE, f), os.path.join(TMP, f))
        p = os.path.join(TMP, rel)
        s = open(p, "rb").read().decode("latin-1")
        s2 = mut(s)
        assert s2 != s, name
        open(p, "wb").write(s2.encode("latin-1"))
        code, out = run(TMP)
        ok = code == 1 and expect in out
        bad += 0 if ok else 1
        print("%-58s %s" % (name, "caught" if ok else "NOT CAUGHT (exit %d)" % code))
        if not ok:
            print("\n".join("      " + l for l in out.splitlines() if l.startswith("ERROR"))[:1500])
    if os.path.isdir(TMP):
        shutil.rmtree(TMP)
    print("selftest_ti: %d cases, %d not caught" % (len(CASES), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
