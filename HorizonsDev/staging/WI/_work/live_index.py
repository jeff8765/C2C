# -*- coding: utf-8 -*-
"""Batch WI helper (read-only): index of the LIVE game data this batch builds on.

Uses the round-7 probe loader (core Assets\\XML first, then live module folders in MLF order; ElementTree drops
comments). Writes _work\\live_index.json next to this file; other WI scripts import load().
Run:  python live_index.py            (rebuild the json)
      python live_index.py imp TYPE   (print one improvement)   ... unit / build / route / terrain / tech / art
"""
import os, sys, json, csv, collections
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HZ, "content", "r7", "bonus_probe"))
from bonus_tables import files_for, parse, txt, ASSETS  # noqa: E402

OUT = os.path.join(HERE, "live_index.json")


def lst(e, outer):
    o = e.find(outer)
    if o is None:
        return []
    return [(c.text or "").strip() for c in o if len(c) == 0]


def ylist(e, tag):
    o = e.find(tag)
    if o is None:
        return None
    return [int((c.text or "0").strip()) for c in o]


def bools(e, outer, key, flag):
    o = e.find(outer)
    if o is None:
        return []
    r = []
    for c in o:
        if txt(c, flag, "0") == "1":
            r.append(txt(c, key))
    return r


def collect(regex, el):
    d = collections.OrderedDict()
    for p in files_for(regex):
        root = parse(p)
        if root is None:
            continue
        rel = os.path.relpath(p, ASSETS)
        for e in root.iter(el):
            t = txt(e, "Type")
            d.setdefault(t, []).append((rel, e))
    return d


def build():
    data = {}
    # techs: from the survey table (enabled, era, grid) + cost columns
    techs = {}
    with open(os.path.join(HZ, "content", "r8", "tech_tree_r8.tsv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            techs[r["type"]] = dict(name=r["name"], era=r["era"], x=int(r["iGridX"] or 0), cost=r["iCost"],
                                    enabled=r["enabled"], source=r["source"], andp=r["and_prereqs"],
                                    orp=r["or_prereqs"])
    with open(os.path.join(HZ, "content", "r7", "cost_columns.tsv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["type"] in techs:
                techs[r["type"]]["cost_col"] = int(r["cost_col"])
    data["tech"] = techs

    ter = {}
    for t, ents in collect(r"CIV4TerrainInfos\.xml$", "TerrainInfo").items():
        rel, e = ents[0]
        ter[t] = dict(file=rel, yields=ylist(e, "Yields"), water=txt(e, "bWater", "0"), found=txt(e, "bFound", "0"),
                      mapcats=lst(e, "MapCategoryTypes"), art=txt(e, "ArtDefineTag"), desc=txt(e, "Description"))
    data["terrain"] = ter

    feats = {}
    for t, ents in collect(r"CIV4FeatureInfos\.xml$", "FeatureInfo").items():
        rel, e = ents[0]
        feats[t] = dict(file=rel, yields=ylist(e, "YieldChanges"), terrains=bools(e, "TerrainBooleans", "TerrainType", "bTerrain"),
                        noimp=txt(e, "bNoImprovement", "0"), mapcats=lst(e, "MapCategoryTypes"))
    data["feature"] = feats

    imps = {}
    for t, ents in collect(r"CIV4ImprovementInfos\.xml$", "ImprovementInfo").items():
        rel, e = ents[0]
        ty = []
        o = e.find("TechYieldChanges")
        if o is not None:
            for c in o:
                ty.append([txt(c, "PrereqTech"), ylist(c, "TechYields") or []])
        r = dict(file=rel, nent=len(ents), tech=txt(e, "PrereqTech"), yields=ylist(e, "YieldChanges"),
                 techyields=ty, terrains=bools(e, "TerrainMakesValids", "TerrainType", "bMakesValid"),
                 features=bools(e, "FeatureMakesValids", "FeatureType", "bMakesValid"),
                 upgrade=txt(e, "ImprovementUpgrade"), pillage=txt(e, "ImprovementPillage"),
                 upgtime=txt(e, "iUpgradeTime"), water=txt(e, "bWaterImprovement", "0"),
                 outside=txt(e, "bOutsideBorders", "0"), graphical=txt(e, "bGraphicalOnly", "0"),
                 military=txt(e, "bMilitaryStructure", "0"), hills=txt(e, "bHillsMakesValid", "0"),
                 fresh=txt(e, "bFreshWaterMakesValid", "0"), flat=txt(e, "bRequiresFlatlands", "0"),
                 reqfeat=txt(e, "bRequiresFeature", "0"), art=txt(e, "ArtDefineTag"), mapcats=lst(e, "MapCategoryTypes"),
                 nbonus=len(e.find("BonusTypeStructs")) if e.find("BonusTypeStructs") is not None else 0,
                 props=e.find("PropertyManipulators") is not None, health=txt(e, "iHealthPercent"),
                 happy=txt(e, "iHappiness"), culture=txt(e, "iCulture"), defense=txt(e, "iDefenseModifier"),
                 pillagegold=txt(e, "iPillageGold"), airbomb=txt(e, "iAirBombDefense"),
                 advstart=txt(e, "iAdvancedStartCost"), tags=sorted(set(c.tag for c in e)),
                 desc=txt(e, "Description"), pedia=txt(e, "Civilopedia"),
                 rivers=[ylist(e, "RiverSideYieldChanges"), ylist(e, "IrrigatedYieldChanges")],
                 peakimp=txt(e, "bPeakImprovement", "0"), notonbonus=txt(e, "bNotOnAnyBonus", "0"),
                 reqirr=txt(e, "bRequiresIrrigation", "0"), nofresh=txt(e, "bNoFreshWater", "0"))
        imps[t] = r
    data["imp"] = imps

    builds = {}
    for t, ents in collect(r"CIV4BuildInfos\.xml$", "BuildInfo").items():
        rel, e = ents[0]
        builds[t] = dict(file=rel, tech=txt(e, "PrereqTech"), obs=txt(e, "ObsoleteTech"), time=txt(e, "iTime"),
                         cost=txt(e, "iCost"), kill=txt(e, "bKill", "0"), imp=txt(e, "ImprovementType"),
                         route=txt(e, "RouteType"), terrainchange=txt(e, "TerrainChange"),
                         featurechange=txt(e, "FeatureChange"), hotkey=txt(e, "HotKey"), button=txt(e, "Button"),
                         mapcats=lst(e, "MapCategoryTypes"), tags=sorted(set(c.tag for c in e)),
                         nfeat=len(e.find("FeatureStructs")) if e.find("FeatureStructs") is not None else 0,
                         terrainstructs=[[txt(c, "TerrainType"), txt(c, "PrereqTech")]
                                         for c in (e.find("TerrainStructs") if e.find("TerrainStructs") is not None else [])])
    data["build"] = builds

    routes = {}
    for t, ents in collect(r"CIV4RouteInfos\.xml$", "RouteInfo").items():
        rel, e = ents[0]
        routes[t] = dict(file=rel, value=txt(e, "iValue"), move=txt(e, "iMovement"), flat=txt(e, "iFlatMovement"),
                         bonus=txt(e, "BonusType"), orbonus=lst(e, "PrereqOrBonuses"), yields=ylist(e, "Yields"),
                         tags=sorted(set(c.tag for c in e)), desc=txt(e, "Description"), button=txt(e, "Button"),
                         advstart=txt(e, "iAdvancedStartCost"))
    data["route"] = routes

    units = {}
    for t, ents in collect(r"CIV4UnitInfos\.xml$", "UnitInfo").items():
        rel, e = ents[0]
        bl = []
        for _, ee in ents:
            for b in lst(ee, "Builds"):
                if b not in bl:
                    bl.append(b)
        if not bl:
            continue
        units[t] = dict(file=rel, nent=len(ents), domain=txt(e, "Domain"), tech=txt(e, "PrereqTech"),
                        obs=txt(e, "ObsoleteTech"), mapcats=lst(e, "MapCategoryTypes"), builds=bl,
                        upgrades=lst(e, "UnitUpgrades"), cost=txt(e, "iCost"), formation=txt(e, "FormationType"),
                        civnames=e.find("CivilizationNames") is not None, hover=txt(e, "ExtraHoverText"),
                        att=txt(e, "iAttackCombatModifier"), dfn=txt(e, "iDefenseCombatModifier"),
                        workrate=txt(e, "iWorkRate"), moves=txt(e, "iMoves"), desc=txt(e, "Description"),
                        prereqbld=lst(e, "PrereqAndBuildings") + lst(e, "PrereqOrBuildings"))
    data["unit"] = units

    art = {}
    for p in files_for(r"CIV4ArtDefines_Improvement\.xml$"):
        root = parse(p)
        if root is None:
            continue
        for a in root.iter("ImprovementArtInfo"):
            art[txt(a, "Type")] = dict(file=os.path.relpath(p, ASSETS), nif=txt(a, "NIF"), kfm=txt(a, "KFM"),
                                       scale=txt(a, "fScale"), iscale=txt(a, "fInterfaceScale"),
                                       button=txt(a, "Button"), extra=txt(a, "bExtraAnimations"),
                                       tags=[c.tag for c in a])
    data["impart"] = art

    rmodels = []
    for p in files_for(r"CIV4RouteModelInfos\.xml$"):
        root = parse(p)
        if root is None:
            continue
        for a in root.iter("RouteModelInfo"):
            rmodels.append(dict(file=os.path.relpath(p, ASSETS), route=txt(a, "RouteType"), model=txt(a, "ModelFile"),
                                lateral=txt(a, "ModelFileKey")))
    data["routemodel"] = rmodels

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=0)
    print("wrote", OUT, {k: len(v) for k, v in data.items()})


def load():
    with open(OUT, encoding="utf-8") as f:
        return json.load(f)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        build()
    else:
        d = load()
        kind = {"imp": "imp", "unit": "unit", "build": "build", "route": "route", "terrain": "terrain",
                "tech": "tech", "art": "impart", "feature": "feature"}[sys.argv[1]]
        for k in sys.argv[2:]:
            v = d[kind].get(k)
            print(k, json.dumps(v, indent=1) if v is not None else "NOT FOUND")
