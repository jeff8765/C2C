# -*- coding: ascii -*-
"""Batch VB helper (read-only): the comparison tables behind the design, written to _work\\compare_VB.md.

Adapted from staging\\TI\\_work\\compare_ti.py (round 7). For each of the ten categories VB touches: every LIVE civic
(the core file AND the installed round-7 module files Assets\\Modules\\Horizons\\Horizons_TI/TV_CIV4CivicInfos.xml) with
the new civics of the staged Horizons_VB_CIV4CivicInfos.xml placed among them, and for each new civic an ESTIMATE of
what the AI's rating function would give it and its live neighbours (within two eras).

The estimate is batch TI's arithmetic on the terms of CvPlayerAI::AI_civicValue (CvPlayerAI.cpp:13150-14331,
14799-14838; summary in the memory note on AI civic values) for a made-up peaceful empire of the civic's era - NOT a
run of the game. It leaves out happiness, health, corporations, the leader's flavours, attitude and everything the
function ignores (properties, foreign trade percent, capture, area maintenance). Order of magnitude only.

    python compare_vb.py
"""
import os, sys, re, collections
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import live_types as L
M = L.M
STAGE = os.path.abspath(os.path.join(HERE, ".."))
NEW_CIVICS = os.path.join(STAGE, "Modules", "Horizons", "Horizons_VB_CIV4CivicInfos.xml")
NEW_TEXT = os.path.join(STAGE, "XML", "GameText", "Modules", "Horizons", "Horizons_VB_CIV4GameText.xml")
LIVE_MODULE_CIVICS = [os.path.join(os.path.dirname(M.XML), "Modules", "Horizons", f)
                      for f in ("Horizons_TI_CIV4CivicInfos.xml", "Horizons_TV_CIV4CivicInfos.xml")]
FOR = "CIVICOPTION_HZ_FOREIGN"

ERAS = ["PREHISTORIC", "ANCIENT", "CLASSICAL", "MEDIEVAL", "RENAISSANCE", "INDUSTRIAL", "ATOMIC", "INFORMATION",
        "NANOTECH", "TRANSHUMAN", "GALACTIC", "COSMIC", "TRANSCENDENT", "FUTURE"]
# made-up empire per era: (cities, average city size)  - as batch TI
MODEL = {"PREHISTORIC": (3, 5), "ANCIENT": (6, 8), "CLASSICAL": (8, 11), "MEDIEVAL": (10, 14), "RENAISSANCE": (12, 18),
         "INDUSTRIAL": (15, 22), "ATOMIC": (18, 28), "INFORMATION": (20, 34), "NANOTECH": (22, 40), "TRANSHUMAN": (24, 50),
         "GALACTIC": (26, 60)}
UPKEEP = {"UPKEEP_LOW": (6, 20), "UPKEEP_MEDIUM": (12, 40), "UPKEEP_HIGH": (24, 60), "UPKEEP_EXTREME": (48, 80)}
IMPROVEMENTS_PER_CITY = {"IMPROVEMENT_FARM": 4.0, "IMPROVEMENT_PASTURE": 1.0, "IMPROVEMENT_MINE": 2.0,
                         "IMPROVEMENT_COTTAGE": 1.0, "IMPROVEMENT_PLANTATION": 0.5, "IMPROVEMENT_WORKSHOP": 0.5}
YIELDS = ("YieldModifiers", "CapitalYieldModifiers", "TradeYieldModifiers")
COMMERCES = ("CommerceModifiers", "CapitalCommerceModifiers", "SpecialistExtraCommerces")


def ns(t):
    return t.split("}", 1)[1] if "}" in t else t


def ints(el):
    out = []
    for k in el:
        try:
            out.append(int((k.text or "0").strip()))
        except ValueError:
            out.append(0)
    return tuple(out)


def strip_comments(path):
    s = open(path, encoding="utf-8", errors="replace").read()
    return re.sub(r"<!--.*?-->", lambda m: " " * len(m.group(0)), s, flags=re.S)


def read_civics(path=None):
    """Every civic of a civic file (default: the live core file) as dict(type, option, tech, upkeep, anarchy, eff)."""
    path = path or os.path.join(M.XML, "Civilizations", "CIV4CivicInfos.xml")
    root = ET.fromstring(strip_comments(path).encode("utf-8"))
    out = []
    for ci in root.iter():
        if ns(ci.tag) != "CivicInfo":
            continue
        c = {"eff": collections.OrderedDict(), "upkeep": None, "anarchy": 0, "tech": "NONE"}
        for ch in ci:
            t, kids, txt = ns(ch.tag), list(ch), (ch.text or "").strip()
            if t == "Type":
                c["type"] = txt
            elif t == "CivicOptionType":
                c["option"] = txt
            elif t == "TechPrereq":
                c["tech"] = txt or "NONE"
            elif t == "Upkeep":
                c["upkeep"] = txt if txt and txt != "NONE" else None
            elif t == "iAnarchyLength":
                c["anarchy"] = int(txt or 0)
            elif t == "Description":
                c["desc"] = txt
            elif t in ("Civilopedia", "Strategy", "Button", "Help", "WeLoveTheKing"):
                pass
            elif t in YIELDS or t in COMMERCES or t == "LandmarkYieldChanges":
                v = ints(ch)
                if any(v):
                    c["eff"][t] = v + (0,) * ((3 if t in YIELDS or t == "LandmarkYieldChanges" else 4) - len(v))
            elif t in ("ImprovementYieldChanges", "SpecialistCommercePercentChanges", "TerrainYieldChanges", "BuildingCommerceModifiers"):
                lst = [((k[0].text or "").strip(), ints(k[1])) for k in kids if len(k) > 1]
                if lst:
                    c["eff"][t] = lst
            elif t == "PropertyManipulators":
                lst = []
                for k in kids:
                    d = {ns(x.tag): x for x in k}
                    amt = d.get("iAmountPerTurn")
                    try:
                        n = int((amt.text or "").strip())
                    except (ValueError, AttributeError):
                        n = None
                    lst.append(((d["PropertyType"].text or "").strip(), n))
                if lst:
                    c["eff"][t] = lst
            elif t == "CivicAttitudeChanges":
                lst = [((k[0].text or "").strip(), int((k[1].text or "0").strip()), (k[2].text or "").strip()) for k in kids]
                if lst:
                    c["eff"][t] = lst
            elif kids:
                lst = []
                for k in kids:
                    try:
                        lst.append(((k[0].text or "").strip(), int((k[1].text or "0").strip())))
                    except (ValueError, IndexError):
                        pass
                lst = [x for x in lst if x[1] != 0]
                if lst:
                    c["eff"][t] = lst
            else:
                if txt in ("", "0", "NONE", "0.0", "0.00", "0.000"):
                    continue
                try:
                    c["eff"][t] = int(txt)
                except ValueError:
                    try:
                        c["eff"][t] = float(txt)
                    except ValueError:
                        c["eff"][t] = txt
        out.append(c)
    return out


def read_live_civics():
    """The live civics: the core file, then the installed round-7 module files (rounds 1-6 have none)."""
    out = read_civics()
    for p in LIVE_MODULE_CIVICS:
        if os.path.isfile(p):
            out += read_civics(p)
    return out


LABEL = {"iGreatPeopleRateModifier": "GP %+d%%", "iGreatGeneralRateModifier": "GG %+d%%",
         "iStateReligionGreatPeopleRateModifier": "state-rel GP %+d%%", "iDistanceMaintenanceModifier": "dist %+d",
         "iNumCitiesMaintenanceModifier": "cities %+d", "iHomeAreaMaintenanceModifier": "home %+d", "iOtherAreaMaintenanceModifier": "other %+d",
         "iCorporationMaintenanceModifier": "corp %+d", "iExtraHealth": "health %+d", "iFreeExperience": "XP %+d",
         "iWorkerSpeedModifier": "workers %+d%%", "iImprovementUpgradeRateModifier": "upgrades %+d%%",
         "iMilitaryProductionModifier": "mil prod %+d%%", "iFreeUnitUpkeepMilitaryPopPercent": "free mil upkeep %+d/100 pop",
         "iFreeUnitUpkeepCivilianPopPercent": "free civ upkeep %+d/100 pop", "iFreeUnitUpkeepMilitary": "free mil units %+d",
         "iFreeUnitUpkeepCivilian": "free civ units %+d", "iHappyPerMilitaryUnit": "happy per mil unit %+d",
         "iExpInBorderModifier": "XP in borders %+d%%", "iLargestCityHappiness": "largest cities happy %+d", "iCivicHappiness": "happy %+d",
         "iWarWearinessModifier": "WW %+d%%", "iFreeSpecialist": "free specialists %+d", "iTradeRoutes": "routes %+d",
         "bNoForeignTrade": "NO foreign trade", "bNoCorporations": "no corporations", "bNoForeignCorporations": "no foreign corporations",
         "iCivicPercentAnger": "anger %+d%% of pop", "iStateReligionHappiness": "state-rel happy %+d",
         "iNationalCaptureProbabilityModifier": "capture %+d%%", "iNationalCaptureResistanceModifier": "capture resist %+d%%",
         "iPopulationgrowthratepercentage": "food to grow %+d%%", "iAttitudeShareMod": "share attitude %+d",
         "iForeignTradeRouteModifier": "foreign trade %+d%%", "iInflation": "inflation %+d", "iHurryCostModifier": "hurry cost %+d%%",
         "iAIWeight": "AI weight %d", "iSharedCivicTradeRouteModifier": "shared-civic trade %+d%%", "bUpgradeAnywhere": "upgrade anywhere",
         "bFixedBorders": "fixed borders (option)", "iCivilianUnitUpkeepMod": "civilian unit upkeep %+d%%",
         "iLandmarkHappiness": "(landmark happy: dead tag)"}
SHORT = {"YieldModifiers": "Y", "CapitalYieldModifiers": "capital Y", "TradeYieldModifiers": "trade Y", "CommerceModifiers": "C",
         "CapitalCommerceModifiers": "capital C", "SpecialistExtraCommerces": "per specialist C", "LandmarkYieldChanges": "(landmark Y: option)"}
REV = re.compile(r"^[ifb]Rev|^bCommunism|^bCanDoElection|^bFreeSpeech|^fRev")


def nm(t):
    for p in ("BUILDING_", "IMPROVEMENT_", "SPECIALIST_", "PROPERTY_", "UNITCOMBAT_", "UNIT_", "CIVIC_HZ_", "CIVIC_", "FEATURE_",
              "SPECIALBUILDING_", "TERRAIN_", "HURRY_"):
        if t.startswith(p):
            t = t[len(p):]
            break
    return t.lower().replace("_", " ")


def short(eff, maxlist=5):
    o = []
    for tag, v in eff.items():
        if REV.match(tag) or tag == "Flavors":
            continue
        if tag in LABEL:
            o.append(LABEL[tag] % v if "%" in LABEL[tag] else LABEL[tag])
        elif tag in SHORT:
            o.append(SHORT[tag] + " " + "/".join("%d" % x for x in v))
        elif tag == "Hurrys":
            o.append("gold hurry" if v and v[0][0] == "HURRY_GOLD" else "hurry " + nm(v[0][0]))
        elif tag == "SpecialistValids":
            o.append("unlimited " + "/".join(nm(s) for s, n in v))
        elif tag in ("ImprovementYieldChanges", "TerrainYieldChanges"):
            o.append("; ".join("%s %s" % (nm(i), "/".join("%+d" % y for y in ys)) for i, ys in v[:maxlist]) + (" ..." if len(v) > maxlist else ""))
        elif tag in ("SpecialistCommercePercentChanges", "BuildingCommerceModifiers"):
            o.append("; ".join("%s commerce %s%%" % (nm(s), "/".join("%d" % x for x in cs)) for s, cs in v[:maxlist]) + (" ..." if len(v) > maxlist else ""))
        elif tag == "PropertyManipulators":
            o.append("; ".join("%s %s" % (nm(p), "%+d" % n if n is not None else "(formula)") for p, n in v))
        elif tag == "CivicAttitudeChanges":
            ks = set(k for a, b, k in v)
            if ks == {"TXT_KEY_CIVIC_NO_SPEAK_SAME", "TXT_KEY_CIVIC_SPEAK_SAME"}:
                o.append("Language attitude block")
            elif v[0][0] == "CIVIC_WASTE_TO_SEA" and len(v) >= 2:
                o.append("Garbage attitude block" + ("".join(", %+d %s" % (n, nm(cv)) for cv, n, k in v[2:])))
            else:
                o.append("attitude " + ", ".join("%+d %s" % (n, nm(cv)) for cv, n, k in v))
        elif isinstance(v, list):
            lab = {"BuildingHappinessChanges": "happy", "BuildingHealthChanges": "health", "BuildingProductionModifiers": "build%",
                   "UnitProductionModifiers": "train%", "UnitCombatProductionModifiers": "train%", "FreeSpecialistCounts": "free",
                   "FeatureHappinessChanges": "happy", "SpecialBuildingNotRequireds": "not required"}.get(tag, tag)
            o.append(lab + " " + ", ".join("%+d %s" % (n, nm(t)) for t, n in v[:maxlist]) + (" ... (%d)" % len(v) if len(v) > maxlist else ""))
        else:
            o.append("%s %s" % (tag, v))
    return "; ".join(o)


def ai_estimate(c, era):
    """(per-city part, flat part, total, inflation) of batch TI's reading of AI_civicValue for the era's model empire."""
    C, s = MODEL.get(era, MODEL["GALACTIC"])
    P = C * s
    e = c["eff"]
    g = lambda k, d=0: e.get(k, d)
    per, flat = 6.0 + g("iAIWeight"), 0.0
    if c["upkeep"] in UPKEEP:
        pp, cc = UPKEEP[c["upkeep"]]
        flat -= 0.8 * max(1.0, max(0, P - 8) * pp / 100.0 + max(0, C - 1) * cc / 100.0)
    per += g("iGreatPeopleRateModifier") / 10.0
    units = 3 * C
    mult = 100 - 1000.0 / (10 + min(100, units))
    flat += (g("iGreatGeneralRateModifier") * mult / 10.0)
    flat -= (g("iDistanceMaintenanceModifier") + g("iNumCitiesMaintenanceModifier")) * max(0, C - 3) / 8.0
    flat += g("iFreeExperience") * P * 12 / 100.0 * 1.2
    flat += g("iWorkerSpeedModifier") * C / 15.0
    per += g("iImprovementUpgradeRateModifier") / 50.0
    per += g("iMilitaryProductionModifier") * 125 / 500.0
    flat += g("iFreeUnitUpkeepMilitaryPopPercent") * P / 300.0 + g("iFreeUnitUpkeepCivilianPopPercent") * P / 200.0
    flat += g("iFreeUnitUpkeepMilitary") / 2.0 + g("iFreeUnitUpkeepCivilian") / 2.0
    flat += sum(n for t, n in g("UnitCombatProductionModifiers", [])) * 2 / 3.0
    flat += sum(n for t, n in g("BuildingProductionModifiers", [])) * 2 / 5.0
    flat += sum(n for t, n in g("UnitProductionModifiers", [])) * 2 / 5.0
    gr = g("iPopulationgrowthratepercentage")
    if gr:
        flat += -gr * 60 * (ERAS.index(era) * 2 + 3) / 100.0
    sh = g("iAttitudeShareMod")
    flat += sh * (3 if sh > 0 else 4)
    per += 12 * (g("iFreeSpecialist") + sum(n for t, n in g("FreeSpecialistCounts", [])))
    per -= g("iWarWearinessModifier") / 50.0
    y, cy, ty = g("YieldModifiers", (0, 0, 0)), g("CapitalYieldModifiers", (0, 0, 0)), g("TradeYieldModifiers", (0, 0, 0))
    cap = (3 * 1.5 * s, 2 * 1.5 * s, 3 * 1.5 * s)
    w = (3.0, 2.0, 4.0 / 3)
    for i in range(3):
        t = y[i] * C / 2.0 + cy[i] * cap[i] / 80.0 + ty[i] * C / 11.0
        for imp, ys in g("ImprovementYieldChanges", []):
            t += (ys[i] if i < len(ys) else 0) * (IMPROVEMENTS_PER_CITY.get(imp, 0.3) * C + C / 2.0)
        flat += t * w[i]
    cm, cc_, sx = g("CommerceModifiers", (0, 0, 0, 0)), g("CapitalCommerceModifiers", (0, 0, 0, 0)), g("SpecialistExtraCommerces", (0, 0, 0, 0))
    cw = (1.0, 1.1, 0.5, 0.5)
    for i in range(4):
        t = cm[i] * C / 3.0 + cc_[i] / 2.0
        if i == 3:
            t *= 0.2
        t += sx[i] * P / 15.0
        flat += t * cw[i]
    per += g("iTradeRoutes") * 2
    if g("bNoForeignTrade"):
        flat -= 3 * 2 * C
    sg = g("iStateReligionGreatPeopleRateModifier")
    flat += sg * (C / 2.0) / 20.0 + sg / 4.0
    return per, flat, per * C + flat, g("iInflation")


def main():
    live, files = L.load_all()
    techs = L.tech_table(live["tech"])
    text, src, conflicts, tfiles, n = M.load_gametext()
    hz = L.plan_techs()

    def tinfo(t):
        if t == "NONE":
            return "-", -1
        if t in techs:
            return techs[t]["era"], techs[t]["x"]
        if t in hz:
            return hz[t]["era"].upper().replace("STELLAR", "GALACTIC"), hz[t]["x"]
        return "?", None

    lv = read_live_civics()
    for c in lv:
        c["name"] = M.clean_name(text.get(c.get("desc", ""), "")) or c["type"]
        c["new"] = False
    mytext = {}
    for t in ET.parse(NEW_TEXT).getroot():
        d = dict((ns(x.tag), x.text or "") for x in t)
        mytext[d.get("Tag")] = d.get("English")
    new = read_civics(NEW_CIVICS)
    for c in new:
        c["name"] = mytext.get(c.get("desc", ""), c["type"])
        c["new"] = True
    out = ["# Batch VB - comparison tables", "",
           "Generated by `_work\\compare_vb.py` from the live civic files (core + installed round 7) and the staged",
           "`Horizons_VB_CIV4CivicInfos.xml`. Grid columns (x) of the live tree; a round-8 technology shows `x?` until the",
           "architect's plan has its column. Effects: Y = yield modifiers food/production/commerce, C = commerce modifiers",
           "gold/research/culture/espionage, dist / cities = maintenance modifiers (+ is a cost). Revolution-only tags and",
           "flavours are left out. **Bold** rows are the new civics.", ""]
    opts = list(collections.OrderedDict((c["option"], 1) for c in lv))
    mine = set(c["option"] for c in new)
    summary = []
    for opt in opts:
        if opt not in mine:
            continue
        rows = [c for c in lv if c["option"] == opt] + [c for c in new if c["option"] == opt]

        def key(c):
            era, x = tinfo(c["tech"])
            ei = ERAS.index(era) if era in ERAS else -1
            return (ei, 999 if x is None else x, 1 if c["new"] else 0)
        rows.sort(key=key)
        out += ["## %s" % opt.replace("CIVICOPTION_HZ_FOREIGN", "Foreign Affairs (round 7)").replace("CIVICOPTION_", "").title(), "",
                "| Civic | Technology (era, x) | Upkeep, anarchy | Effects |", "|---|---|---|---|"]
        for c in rows:
            era, x = tinfo(c["tech"])
            t = "%s (%s, x%s)" % (c["tech"].replace("TECH_", ""), era.title(), "?" if x is None else x) if c["tech"] != "NONE" else "none (default)"
            b = "**" if c["new"] else ""
            dis = " TECH DISABLED" if c["tech"] in techs and not techs[c["tech"]]["enabled"] else ""
            out.append("| %s%s%s | %s%s | %s, %d | %s |" % (b, c["name"], b, t, dis, (c["upkeep"] or "-").replace("UPKEEP_", ""),
                                                          c["anarchy"], short(c["eff"]) or "(nothing)"))
        out.append("")
        out += ["AI estimate (batch TI's arithmetic, not a run). Each new civic and the live civics within two eras, all rated",
                "for the same made-up empire of the NEW civic's era; `per city x cities + flat = total`.", "",
                "| New civic (era: cities x size) | Civic | per city | flat | total | rank |", "|---|---|---|---|---|---|"]
        for c in [r for r in rows if r["new"]]:
            era, x = tinfo(c["tech"])
            if era not in MODEL:
                continue
            ei = ERAS.index(era)
            near = [r for r in rows if r is c or (not r["new"] and ((tinfo(r["tech"])[0] in ERAS and abs(ERAS.index(tinfo(r["tech"])[0]) - ei) <= 2)
                                                                    or r["tech"] == "NONE"))]
            near = [r for r in near if not (r["tech"] in techs and not techs[r["tech"]]["enabled"])]
            vals = [(r, ai_estimate(r, era)) for r in near]
            order = sorted(vals, key=lambda rv: -rv[1][2])
            rank = [r for r, v in order].index(c) + 1
            others = [v[2] for r, v in vals if r is not c and r["tech"] != "NONE"]
            med = sorted(others)[len(others) // 2] if others else 0
            summary.append((c["name"], era, ai_estimate(c, era)[2], med, rank, len(vals)))
            first = True
            for r, (per, flat, tot, infl) in vals:
                b = "**" if r is c else ""
                out.append("| %s | %s%s%s | %.1f | %.0f | %.0f | %s |" % (
                    "%s (%s: %d x %d)" % (c["name"], era.title(), MODEL[era][0], MODEL[era][1]) if first else "",
                    b, r["name"], b, per, flat, tot, ("%d of %d" % (rank, len(vals))) if r is c else (("inflation %+d" % infl) if infl else "")))
                first = False
        out.append("")
    out += ["## Summary", "", "| New civic | era | estimate | median of the live neighbours | rank |", "|---|---|---|---|---|"]
    for nme, era, tot, med, rank, nn in summary:
        out.append("| %s | %s | %.0f | %.0f | %d of %d |" % (nme, era.title(), tot, med, rank, nn))
    p = os.path.join(HERE, "compare_VB.md")
    with open(p, "w", encoding="ascii", errors="replace", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    print("wrote", p, len(out), "lines")
    for nme, era, tot, med, rank, nn in summary:
        print("%-28s %-12s est %7.0f  live median %7.0f  rank %d/%d" % (nme, era, tot, med, rank, nn))


if __name__ == "__main__":
    main()
