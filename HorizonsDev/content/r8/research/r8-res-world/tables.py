# -*- coding: utf-8 -*-
"""r8-res-world: read-only dump of live terrains, features, builds, improvements, routes, spawns, techs, animal units.
Uses the round-7 probe loader (core XML first, then live modules in MLF order; comments are dropped by ElementTree).
Writes TSVs next to this file."""
import os, sys, re, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "r7", "bonus_probe"))
from bonus_tables import files_for, parse, txt, ASSETS

def lst(e, outer, inner=None):
    o = e.find(outer)
    if o is None:
        return []
    out = []
    for c in o:
        if inner and c.tag != inner:
            continue
        if len(c) == 0:
            out.append((c.text or "").strip())
        else:
            out.append(c)
    return out

def bools(e, outer, key, flag):
    o = e.find(outer)
    if o is None: return []
    r = []
    for c in o:
        if txt(c, flag, "0") == "1":
            r.append(txt(c, key))
    return r

def yields(e, tag):
    o = e.find(tag)
    if o is None: return ""
    return "/".join((c.text or "").strip() for c in o)

def load(fileregex, elname):
    d = collections.OrderedDict()
    merges = []
    for p in files_for(fileregex):
        root = parse(p)
        if root is None: continue
        rel = os.path.relpath(p, ASSETS)
        for e in root.iter(elname):
            t = txt(e, "Type")
            if t in d:
                merges.append((t, rel))
                d[t].append((rel, e))
            else:
                d[t] = [(rel, e)]
    return d, merges

def write(name, cols, rows):
    with open(os.path.join(HERE, name), "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(cols) + "\n")
        for r in rows:
            f.write("\t".join(str(r.get(c, "")) for c in cols) + "\n")

# techs
techs, _ = load(r"CIV4TechInfos\.xml$", "TechInfo")
tech_era = {}
tech_dis = {}
for t, ents in techs.items():
    e = ents[-1][1]
    tech_era[t] = txt(e, "Era") or txt(ents[0][1], "Era")
    tech_dis[t] = txt(e, "bDisable", "0") == "1" or txt(e, "Era") == "" and False
def era(t):
    if not t: return ""
    s = tech_era.get(t, "?").replace("C2C_ERA_", "")
    if tech_dis.get(t): s += "(DISABLED)"
    return s

# terrains
ter, tm = load(r"CIV4TerrainInfos\.xml$", "TerrainInfo")
rows = []
for t, ents in ter.items():
    rel, e = ents[0]
    rows.append(dict(Type=t, file=rel, mapcats=",".join(lst(e, "MapCategoryTypes")), yields=yields(e, "Yields"),
                     bWater=txt(e, "bWater", "0"), bImpassable=txt(e, "bImpassable", "0"), bFound=txt(e, "bFound", "0"),
                     bFoundCoast=txt(e, "bFoundCoast", "0"), art=txt(e, "ArtDefineTag"), iMovement=txt(e, "iMovement"),
                     iHealthPercent=txt(e, "iHealthPercent"), nmerge=len(ents) - 1))
write("terrains.tsv", ["Type", "file", "mapcats", "yields", "bWater", "bImpassable", "bFound", "bFoundCoast", "iMovement", "iHealthPercent", "art", "nmerge"], rows)
print("terrains", len(rows), "merges", len(tm))

# features
fea, fm = load(r"CIV4FeatureInfos\.xml$", "FeatureInfo")
rows = []
for t, ents in fea.items():
    rel, e = ents[0]
    rows.append(dict(Type=t, file=rel, terrains=",".join(bools(e, "TerrainBooleans", "TerrainType", "bTerrain")),
                     mapcats=",".join(lst(e, "MapCategoryTypes")), yields=yields(e, "YieldChanges"),
                     bNoImprovement=txt(e, "bNoImprovement", "0"), bImpassable=txt(e, "bImpassable", "0"),
                     iGrowth=txt(e, "iGrowth"), iAppearance=txt(e, "iAppearance"), bGraphicalOnly=txt(e, "bGraphicalOnly", "0"),
                     art=txt(e, "ArtDefineTag"), iHealthPercent=txt(e, "iHealthPercent")))
write("features.tsv", ["Type", "file", "terrains", "mapcats", "yields", "bNoImprovement", "bImpassable", "iGrowth", "iAppearance", "bGraphicalOnly", "iHealthPercent", "art"], rows)
print("features", len(rows), "merges", len(fm))

# improvements
imp, im = load(r"CIV4ImprovementInfos\.xml$", "ImprovementInfo")
rows = []
for t, ents in imp.items():
    rel, e = ents[0]
    rows.append(dict(Type=t, file=rel, PrereqTech=txt(e, "PrereqTech"), era=era(txt(e, "PrereqTech")),
                     upgrade=txt(e, "ImprovementUpgrade"), iUpgradeTime=txt(e, "iUpgradeTime"), pillage=txt(e, "ImprovementPillage"),
                     terrains=",".join(bools(e, "TerrainMakesValids", "TerrainType", "bMakesValid")),
                     features=",".join(bools(e, "FeatureMakesValids", "FeatureType", "bMakesValid")),
                     mapcats=",".join(lst(e, "MapCategoryTypes")), yields=yields(e, "YieldChanges"),
                     bWater=txt(e, "bWaterImprovement", "0"), bHills=txt(e, "bHillsMakesValid", "0"), bPeak=txt(e, "bPeakMakesValid", "0"),
                     bFresh=txt(e, "bFreshWaterMakesValid", "0"), bRiverSide=txt(e, "bRiverSideMakesValid", "0"),
                     bNoFresh=txt(e, "bNoFreshWater", "0"), bRequiresFlat=txt(e, "bRequiresFlatlands", "0"),
                     bRequiresFeature=txt(e, "bRequiresFeature", "0"), bActsAsCity=txt(e, "bActsAsCity", "0"),
                     bMilitary=txt(e, "bMilitaryStructure", "0"), bZOC=txt(e, "bZOC", "0"), iDefense=txt(e, "iDefenseModifier"),
                     iCulture=txt(e, "iCulture"), bUniversal=txt(e, "bIsUniversalTradeBonusProvider", "0"),
                     bOutside=txt(e, "bOutsideBorders", "0"), bGraphical=txt(e, "bGraphicalOnly", "0"),
                     bPlacesBonus=txt(e, "bPlacesBonus", "0"), bonuses=len(lst(e, "BonusTypeStructs")),
                     FeatureChange=txt(e, "FeatureChangeType"), TerrainChange=txt(e, "TerrainChangeType"),
                     tags=",".join(sorted(set(c.tag for c in e))), nmerge=len(ents) - 1))
cols = ["Type", "file", "PrereqTech", "era", "upgrade", "iUpgradeTime", "pillage", "terrains", "features", "mapcats", "yields", "bWater",
        "bHills", "bPeak", "bFresh", "bRiverSide", "bNoFresh", "bRequiresFlat", "bRequiresFeature", "bActsAsCity", "bMilitary", "bZOC",
        "iDefense", "iCulture", "bUniversal", "bOutside", "bGraphical", "bPlacesBonus", "bonuses", "FeatureChange", "TerrainChange", "nmerge", "tags"]
write("improvements.tsv", cols, rows)
print("improvements", len(rows), "merges", len(im))

# builds
bld, bm = load(r"CIV4BuildInfos\.xml$", "BuildInfo")
rows = []
for t, ents in bld.items():
    rel, e = ents[0]
    ts = []
    o = e.find("TerrainStructs")
    if o is not None:
        for s in o:
            ts.append("%s:%s:%s" % (txt(s, "TerrainType"), txt(s, "PrereqTech"), txt(s, "iTime")))
    fr = []
    o = e.find("FeatureStructs")
    if o is not None:
        for s in o:
            fr.append("%s:%s:rm%s" % (txt(s, "FeatureType"), txt(s, "PrereqTech"), txt(s, "bRemove", "?")))
    rows.append(dict(Type=t, file=rel, PrereqTech=txt(e, "PrereqTech"), era=era(txt(e, "PrereqTech")), ObsoleteTech=txt(e, "ObsoleteTech"),
                     iTime=txt(e, "iTime"), iCost=txt(e, "iCost"), imp=txt(e, "ImprovementType"), route=txt(e, "RouteType"),
                     TerrainChange=txt(e, "TerrainChange"), FeatureChange=txt(e, "FeatureChange"), TerrainStructs=";".join(ts),
                     mapcats=",".join(lst(e, "MapCategoryTypes")), PrereqBonus=",".join(lst(e, "PrereqBonusTypes")),
                     bKill=txt(e, "bKill", "0"), nFeatureStructs=len(fr), featureStructs=";".join(fr)[:400]))
cols = ["Type", "file", "PrereqTech", "era", "ObsoleteTech", "iTime", "iCost", "imp", "route", "TerrainChange", "FeatureChange", "TerrainStructs",
        "mapcats", "PrereqBonus", "bKill", "nFeatureStructs", "featureStructs"]
write("builds.tsv", cols, rows)
print("builds", len(rows), "merges", len(bm))

# routes
rt, rm = load(r"CIV4RouteInfos\.xml$", "RouteInfo")
rows = []
for t, ents in rt.items():
    rel, e = ents[0]
    rows.append(dict(Type=t, file=rel, PrereqTech=txt(e, "PrereqTech") or ",".join(lst(e, "PrereqOrTechs") or []),
                     era=era(txt(e, "PrereqTech")), iValue=txt(e, "iValue"), iMovement=txt(e, "iMovement"), iFlatMovement=txt(e, "iFlatMovement"),
                     bonus=txt(e, "BonusType"), prereqOr=",".join(lst(e, "PrereqOrBonuses")), mapcats=",".join(lst(e, "MapCategoryTypes")),
                     bSeaTunnel=txt(e, "bSeaTunnel", "0"), yields=yields(e, "Yields"), tags=",".join(sorted(set(c.tag for c in e)))))
write("routes.tsv", ["Type", "file", "PrereqTech", "era", "iValue", "iMovement", "iFlatMovement", "bonus", "prereqOr", "mapcats", "bSeaTunnel", "yields", "tags"], rows)
print("routes", len(rows), "merges", len(rm))

# spawns
sp, sm = load(r"CIV4SpawnInfos\.xml$", "SpawnInfo")
rows = []
for t, ents in sp.items():
    rel, e = ents[0]
    rows.append(dict(Type=t, file=rel, unit=txt(e, "UnitType"), player=txt(e, "PlayerType"), iTurns=txt(e, "iTurns"), iGlobalTurns=txt(e, "iGlobalTurns"),
                     terrains=",".join(lst(e, "TerrainTypes")), features=",".join(lst(e, "FeatureTypes")), bonuses=",".join(lst(e, "BonusTypes")),
                     lat="%s..%s abs%s" % (txt(e, "iMinLatitude"), txt(e, "iMaxLatitude"), txt(e, "bLatitudeAbs")),
                     lon="%s..%s" % (txt(e, "iMinLongitude"), txt(e, "iMaxLongitude")),
                     start=txt(e, "iStartDate"), end=txt(e, "iEndDate"), prereq=txt(e, "PrereqTech") or txt(e, "TechPrereq"),
                     obs=txt(e, "ObsoleteTech"), tags=",".join(sorted(set(c.tag for c in e)))))
write("spawns.tsv", ["Type", "file", "unit", "player", "iTurns", "iGlobalTurns", "terrains", "features", "bonuses", "lat", "lon", "start", "end", "prereq", "obs", "tags"], rows)
print("spawns", len(rows), "merges", len(sm))

# units: animals
un, um = load(r"CIV4UnitInfos\.xml$", "UnitInfo")
rows = []
for t, ents in un.items():
    rel, e = ents[0]
    combat = txt(e, "Combat")
    subs = lst(e, "SubCombatTypes")
    if combat != "UNITCOMBAT_ANIMAL" and "UNITCOMBAT_ANIMAL" not in subs and "UNITCOMBAT_WILD" not in subs and not t.startswith("UNIT_ANIMAL") and "SUBDUED" not in t:
        continue
    rows.append(dict(Type=t, file=rel, combat=combat, subs=",".join(subs), art=",".join(lst(e, "UnitMeshGroups") and [] or []) ,
                     artdef=(e.find("UnitMeshGroups").find("UnitMeshGroup").findtext("ArtDefineTag") if e.find("UnitMeshGroups") is not None and e.find("UnitMeshGroups").find("UnitMeshGroup") is not None else ""),
                     PrereqTech=txt(e, "PrereqTech"), iCombat=txt(e, "iCombat"), domain=txt(e, "Domain"), iCost=txt(e, "iCost"),
                     mapcats=",".join(lst(e, "MapCategoryTypes")), nmerge=len(ents) - 1))
write("animal_units.tsv", ["Type", "file", "combat", "subs", "artdef", "PrereqTech", "iCombat", "domain", "iCost", "mapcats", "nmerge"], rows)
print("animal-ish units", len(rows))

write("tech_eras.tsv", ["Type", "era", "disabled"], [dict(Type=t, era=tech_era[t], disabled=int(bool(tech_dis[t]))) for t in techs])
