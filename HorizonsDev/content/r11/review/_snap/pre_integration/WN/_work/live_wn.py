# -*- coding: utf-8 -*-
"""Batch WN helper (read-only): index of the LIVE game data the batch builds on.

Uses the round-7 probe loader (core Assets\\XML first, then the live module folders in MLF order; ElementTree drops
comments, so commented-out entries never count). Writes _work\\live_wn.json; gen_wn.py and verify_wn.py import load().

    python live_wn.py                 rebuild live_wn.json
    python live_wn.py imp TYPE        print one improvement (all entries merged as summarised)
    python live_wn.py art TYPE        print one improvement art define (tag list)
    python live_wn.py terrain WORD    improvements valid on terrains whose Type contains WORD
    python live_wn.py carriers BUILD  units that carry a build
"""
import os, sys, json, collections, csv

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HZ, "content", "r7", "bonus_probe"))
from bonus_tables import files_for, parse, txt, ASSETS  # noqa: E402

OUT = os.path.join(HERE, "live_wn.json")
GRID = os.path.join(HZ, "content", "r11", "weave", "grid_after.tsv")


def lst(e, outer):
    o = e.find(outer)
    if o is None:
        return []
    return [(c.text or "").strip() for c in o if len(c) == 0]


def ylist(e, tag):
    o = e.find(tag)
    if o is None:
        return None
    return [int((c.text or "0").strip() or 0) for c in o]


def made_valid(e, outer, key, flag):
    o = e.find(outer)
    if o is None:
        return []
    return [txt(c, key) for c in o if txt(c, flag, "0") == "1"]


def collect(regex, el):
    d = collections.OrderedDict()
    for p in files_for(regex):
        root = parse(p)
        if root is None:
            continue
        rel = os.path.relpath(p, ASSETS)
        for e in root.iter(el):
            t = txt(e, "Type")
            if t:
                d.setdefault(t, []).append((rel, e))
    return d


def build():
    data = {"imp": {}, "build": {}, "unit": {}, "art": {}, "terrain": [], "feature": [], "era": {}, "tech": {}}
    # technologies: live columns (x_old) from the weave's grid file, plus era and bDisable from the XML
    with open(GRID, encoding="utf-8") as f:
        for r in csv.DictReader((l for l in f if not l.startswith("#")), delimiter="\t"):
            data["tech"][r["type"]] = {"x_old": int(r["x_old"]) if r["x_old"] else None, "x_new": int(r["x_new"]) if r["x_new"] else None}
    for t, ents in collect(r"CIV4TechInfos\.xml$", "TechInfo").items():
        e = ents[0][1]
        d = data["tech"].setdefault(t, {})
        d["era"] = txt(e, "Era")
        d["disable"] = txt(e, "bDisable", "0") == "1"
        d["cost"] = int(txt(e, "iCost", "0") or 0)
        d["gridx"] = int(txt(e, "iGridX", "0") or 0)
    for t, ents in collect(r"CIV4EraInfos\.xml$", "EraInfo").items():
        e = ents[-1][1]
        data["era"][t] = {"build": int(txt(e, "iBuildPercent", "100") or 100)}
    for t, ents in collect(r"CIV4TerrainInfos\.xml$", "TerrainInfo").items():
        data["terrain"].append(t)
    for t, ents in collect(r"CIV4FeatureInfos\.xml$", "FeatureInfo").items():
        data["feature"].append(t)
    # improvements: every entry kept per file; the summary unites lists and lets a later given value win
    for t, ents in collect(r"CIV4ImprovementInfos\.xml$", "ImprovementInfo").items():
        s = {"files": [r for r, _ in ents], "terrains": [], "features": [], "bonuses": [], "rungs": [],
             "marks": [], "refuses": []}
        for rel, e in ents:
            for tag in ("PrereqTech", "ArtDefineTag", "ImprovementUpgrade", "ImprovementPillage", "Description"):
                v = txt(e, tag)
                if v:
                    s[tag] = v
            for tag in ("bWaterImprovement", "bRequiresFlatlands", "bHillsMakesValid", "bRiverSideMakesValid",
                        "bFreshWaterMakesValid", "bNoFreshWater", "bRequiresRiverSide", "bRequiresFeature",
                        "bPeakMakesValid", "bSecondaryLayer", "bExtraterresial", "bMilitaryStructure",
                        "bActsAsCity", "bCarriesIrrigation", "bGoody", "bPermanent", "bOutsideBorders",
                        "bZOC", "bSeaTunnel", "bGraphicalOnly", "bNotOnAnyBonus", "bCanMoveSeaUnits",
                        "bChangeRemove", "bRequiresIrrigation"):
                v = txt(e, tag)
                if v:
                    s[tag] = v
            for tag in ("iUpgradeTime", "iPillageGold", "iCulture", "iDefenseModifier", "iHappiness",
                        "iHealthPercent", "iAirBombDefense", "iAdvancedStartCost", "iImprovementPillage"):
                v = txt(e, tag)
                if v:
                    s[tag] = v
            y = ylist(e, "YieldChanges")
            if y is not None:
                s["yields"] = (y + [0, 0, 0])[:3]
            for k, v in (("RiverSideYieldChange", "river"), ("HillsYieldChanges", "hills"),
                         ("IrrigatedYieldChange", "irrigated")):
                y = ylist(e, k)
                if y is not None:
                    s[v] = (y + [0, 0, 0])[:3]
            s["terrains"] += [x for x in made_valid(e, "TerrainMakesValids", "TerrainType", "bMakesValid")
                              if x not in s["terrains"]]
            s["features"] += [x for x in made_valid(e, "FeatureMakesValids", "FeatureType", "bMakesValid")
                              if x not in s["features"]]
            o = e.find("BonusTypeStructs")
            if o is not None:
                for b in o:
                    if txt(b, "bBonusMakesValid", "0") == "1" and txt(b, "BonusType") not in s["bonuses"]:
                        s["bonuses"].append(txt(b, "BonusType"))
            o = e.find("TechYieldChanges")
            if o is not None:
                for c in o:
                    s["rungs"].append([txt(c, "PrereqTech"), (ylist(c, "TechYields") or [0, 0, 0]) + [0] * 3][:2])
                    s["rungs"][-1][1] = s["rungs"][-1][1][:3]
            s["marks"] += [x for x in lst(e, "LandUseMarks") if x not in s["marks"]]
            s["refuses"] += [x for x in lst(e, "RefusedLandUseMarks") if x not in s["refuses"]]
            s["props"] = s.get("props") or (e.find("PropertyManipulators") is not None)
            s["mapcats"] = lst(e, "MapCategoryTypes") or s.get("mapcats", [])
        data["imp"][t] = s
    for t, ents in collect(r"CIV4BuildInfos\.xml$", "BuildInfo").items():
        s = {"files": [r for r, _ in ents]}
        for rel, e in ents:
            for tag in ("PrereqTech", "ObsoleteTech", "ImprovementType", "RouteType", "iTime", "iCost", "bKill",
                        "HotKey", "EntityEvent", "Button", "TerrainChange", "FeatureChange", "bMode"):
                v = txt(e, tag)
                if v:
                    s[tag] = v
            o = e.find("FeatureStructs")
            if o is not None:
                s["feat"] = [[txt(c, "FeatureType"), txt(c, "PrereqTech"), txt(c, "iTime"), txt(c, "bRemove")]
                             for c in o]
            o = e.find("TerrainStructs")
            if o is not None:
                s["terr"] = [[txt(c, "TerrainType"), txt(c, "PrereqTech"), txt(c, "iTime")] for c in o]
        data["build"][t] = s
    for t, ents in collect(r"CIV4UnitInfos\.xml$", "UnitInfo").items():
        builds, form, other = [], None, {}
        cats, tech, disabled = [], None, False
        for rel, e in ents:
            builds += [b for b in lst(e, "Builds") if b not in builds]
            v = txt(e, "FormationType")
            if v:
                form = v
            for tag in ("CivilizationNames", "ExtraHoverText", "iAttackCombatModifier", "iDefenseCombatModifier"):
                if e.find(tag) is not None and (len(e.find(tag)) or txt(e, tag) not in ("", "0")):
                    other[tag] = True
            cats = lst(e, "MapCategoryTypes") or cats
            tech = txt(e, "PrereqTech") or tech
            if txt(e, "Domain"):
                other["domain"] = txt(e, "Domain")
            if txt(e, "Combat"):
                other["combat"] = txt(e, "Combat")
        if builds:
            data["unit"][t] = {"builds": builds, "formation": form, "loss": sorted(k for k in other if k[0] in "CEi"),
                               "mapcats": cats, "tech": tech, "files": [r for r, _ in ents],
                               "domain": other.get("domain")}
    for t, ents in collect(r"CIV4ArtDefines_Improvement\.xml$", "ImprovementArtInfo").items():
        rel, e = ents[-1]                       # art defines: a later entry REPLACES (copyNonDefaults is empty)
        data["art"][t] = {"file": rel, "tags": [[c.tag, (c.text or "").strip()] for c in e], "n": len(ents)}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=0)
    print("live_wn.json: %d improvements, %d builds, %d worker units, %d art defines, %d terrains, %d techs"
          % (len(data["imp"]), len(data["build"]), len(data["unit"]), len(data["art"]), len(data["terrain"]),
             len(data["tech"])))


def load():
    with open(OUT, encoding="utf-8") as f:
        return json.load(f)


def col(D, tech):
    return (D["tech"].get(tech) or {}).get("gridx")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        build()
        sys.exit(0)
    D = load()
    k, arg = sys.argv[1], sys.argv[2]
    if k == "imp":
        print(json.dumps(D["imp"][arg], indent=1))
        bl = [b for b, s in D["build"].items() if s.get("ImprovementType") == arg]
        for b in bl:
            print(b, json.dumps(D["build"][b]))
    elif k == "art":
        print(json.dumps(D["art"][arg], indent=1))
    elif k == "terrain":
        for t, s in D["imp"].items():
            ts = [x for x in s["terrains"] if arg in x]
            if ts:
                print("%-36s %-34s c%-4s %-12s %s rungs=%d %s" % (t, s.get("PrereqTech"), col(D, s.get("PrereqTech")),
                      s.get("yields"), ",".join(x.replace("TERRAIN_", "") for x in ts), len(s["rungs"]),
                      "W" if s.get("bWaterImprovement") == "1" else ""))
    elif k == "carriers":
        for u, s in D["unit"].items():
            if arg in s["builds"]:
                print(u, s["formation"], s["mapcats"], s["tech"], s["loss"])
