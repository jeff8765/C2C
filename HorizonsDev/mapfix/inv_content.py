# Tasks 3b/4: features, bonuses, improvements, builds, buildings (and worker units) vs. space terrains.
# Parses with ElementTree, so XML comments (C2C is full of commented-out entities) are ignored automatically.
import os
import re
import sys
import json
from collections import OrderedDict, defaultdict
from common import MOD, P2K, XMLT, SOL, parse, child_text, infos

ASSETS = os.path.join(MOD, "Assets")
ICE = ["TERRAIN_URANUS", "TERRAIN_UMBRIEL", "TERRAIN_NEPTUNE", "TERRAIN_TRITON"]

rows = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "terrain_rows.json")))
TERR = OrderedDict((r["type"], r) for r in rows)
SPACE = [t for (t, r) in TERR.items() if "MAPCATEGORY_EARTH" not in r["cats"] and r["cats"]]
sol_src = open(SOL).read()
PLACED = set(re.findall(r'T\("([A-Z0-9_]+)"\)', sol_src))


def find_files(suffixes):
    out = []
    for dp, dn, fn in os.walk(ASSETS):
        for f in fn:
            if f.lower().endswith(".xml") and any(s.lower() in f.lower() for s in suffixes):
                out.append(os.path.join(dp, f))
    return sorted(out)


def rel(p):
    return p[len(ASSETS) + 1:]


def cats(el):
    mc = el.find("MapCategoryTypes")
    if mc is None:
        return None
    return [c.text.strip().replace("MAPCATEGORY_", "") for c in mc.iter("MapCategoryType")]


def yields(el, tag="YieldChanges", item="iYieldChange"):
    y = el.find(tag)
    if y is None:
        return ""
    v = [c.text.strip() for c in y.iter(item)]
    while len(v) < 3:
        v.append("0")
    return "/".join(v)


section = sys.argv[1] if len(sys.argv) > 1 else "all"

# ------------------------------------------------------------------------------------------------ FEATURES
if section in ("all", "features"):
    print("=" * 110)
    print("FEATURES defined in P2K_CIV4FeatureInfos.xml")
    print("=" * 110)
    root = parse(os.path.join(P2K, "P2K_CIV4FeatureInfos.xml"))
    feats = infos(root, "FeatureInfo")
    tags = set()
    for f in feats:
        for c in f:
            tags.add(c.tag)
    print("child tags used:", sorted(tags))
    print("feature references in C2C_Sol.py source:", sorted(set(re.findall(r'FEATURE_[A-Z0-9_]+', sol_src))) or "NONE")
    print()
    print("%-34s %-6s %-7s %-8s %-9s %s" % ("feature", "iApp", "bNoCity", "bNoImpr", "yields", "valid terrains (TerrainBooleans)"))
    for f in feats:
        t = child_text(f, "Type")
        terrs = [tb.find("TerrainType").text.strip() for tb in f.iter("TerrainBoolean") if child_text(tb, "bTerrain", "0") == "1"]
        print("%-34s %-6s %-7s %-8s %-9s %s" % (t, child_text(f, "iAppearance", "-"), child_text(f, "bNoCity", "0"),
                                              child_text(f, "bNoImprovement", "0"), yields(f) or "-",
                                              ",".join(x.replace("TERRAIN_", "") for x in terrs)))
    # which features can sit on terrains the Sol map places
    print()
    print("Features whose TerrainBooleans include a terrain that C2C_Sol.py places:")
    for f in feats:
        t = child_text(f, "Type")
        terrs = [tb.find("TerrainType").text.strip() for tb in f.iter("TerrainBoolean") if child_text(tb, "bTerrain", "0") == "1"]
        hit = [x for x in terrs if x in PLACED]
        if hit:
            print("   %-32s on %s" % (t, ",".join(x.replace("TERRAIN_", "") for x in hit)))
    # core features that list space terrains
    print()
    print("Features in OTHER files listing any space terrain:")
    for p in find_files(["FeatureInfos"]):
        if p.endswith("P2K_CIV4FeatureInfos.xml"):
            continue
        root = parse(p)
        for f in infos(root, "FeatureInfo"):
            terrs = [tb.find("TerrainType").text.strip() for tb in f.iter("TerrainBoolean") if child_text(tb, "bTerrain", "0") == "1"]
            hit = [x for x in terrs if x in SPACE]
            if hit:
                print("   %s: %s -> %s (iAppearance=%s)" % (rel(p), child_text(f, "Type"), hit, child_text(f, "iAppearance", "-")))

# ------------------------------------------------------------------------------------------------ BONUSES
if section in ("all", "bonuses"):
    print()
    print("=" * 110)
    print("BONUSES that list any space terrain (all *BonusInfos*.xml), with placement tags")
    print("=" * 110)
    merged = OrderedDict()
    for p in find_files(["BonusInfos"]):
        if "BonusClass" in p:
            continue
        root = parse(p)
        for b in infos(root, "BonusInfo"):
            t = child_text(b, "Type")
            d = merged.setdefault(t, dict(files=[], terr=[], fterr=[], feat=[], tags={}))
            d["files"].append(rel(p))
            for tb in b.iter("TerrainBoolean"):
                if child_text(tb, "bTerrain", "0") == "1":
                    d["terr"].append(tb.find("TerrainType").text.strip())
            for tb in b.iter("FeatureTerrainBoolean"):
                if child_text(tb, "bFeatureTerrain", "0") == "1":
                    d["fterr"].append(tb.find("TerrainType").text.strip())
            for fb in b.iter("FeatureBoolean"):
                if child_text(fb, "bFeature", "0") == "1":
                    d["feat"].append(fb.find("FeatureType").text.strip())
            for tag in ("iPlacementOrder", "iConstAppearance", "iTilesPer", "iPlayer", "iMinAreaSize", "iMinLatitude",
                        "iMaxLatitude", "bArea", "bHills", "bFlatlands", "bPeaks", "bNoRiverSide", "bNormalize", "TechReveal",
                        "iGroupRange", "iGroupRand", "iUniqueRange"):
                v = child_text(b, tag)
                if v is not None:
                    d["tags"][tag] = v
            r = b.find("Rands")
            if r is not None:
                d["tags"]["rands"] = "+".join((c.text or "0").strip() for c in r)
            mc = cats(b)
            if mc is not None:
                d["tags"]["cats"] = ",".join(mc)
            yc = yields(b)
            if yc:
                d["tags"]["yield"] = yc
    n_space = 0
    for t, d in merged.items():
        sp = [x for x in d["terr"] if x in SPACE]
        spf = [x for x in d["fterr"] if x in SPACE]
        if not sp and not spf:
            continue
        n_space += 1
        on_sol = [x for x in sp if x in PLACED]
        print("\n%s   [%s]" % (t, "; ".join(d["files"])))
        print("    tags: %s" % ", ".join("%s=%s" % kv for kv in d["tags"].items()))
        print("    TerrainBooleans (no feature): %s" % ",".join(x.replace("TERRAIN_", "") for x in d["terr"]))
        if d["feat"]:
            print("    FeatureBooleans: %s ON FeatureTerrain: %s" % (",".join(x.replace("FEATURE_", "") for x in d["feat"]),
                                                                    ",".join(x.replace("TERRAIN_", "") for x in d["fterr"])))
        print("    -> eligible terrains that C2C_Sol places (feature-less): %s" % (",".join(x.replace("TERRAIN_", "") for x in on_sol) or "NONE"))
        ice = [x for x in d["terr"] + d["fterr"] if x in ICE]
        print("    -> lists an ice-giant terrain: %s" % (ice or "no"))
    print("\nbonuses listing a space terrain:", n_space)

# ------------------------------------------------------------------------------------------------ IMPROVEMENTS
if section in ("all", "improvements"):
    print()
    print("=" * 110)
    print("IMPROVEMENTS (all *ImprovementInfos*.xml) valid on space terrain via TerrainMakesValids")
    print("=" * 110)
    imps = OrderedDict()
    tagset = set()
    for p in find_files(["ImprovementInfos"]):
        root = parse(p)
        for im in infos(root, "ImprovementInfo"):
            t = child_text(im, "Type")
            for c in im:
                tagset.add(c.tag)
            d = imps.setdefault(t, dict(files=[], terr=[], tags={}, feat=[], bonus=[]))
            d["files"].append(rel(p))
            for tv in im.iter("TerrainMakesValid"):
                if child_text(tv, "bMakesValid", "0") == "1":
                    d["terr"].append(tv.find("TerrainType").text.strip())
            for fv in im.iter("FeatureMakesValid"):
                if child_text(fv, "bMakesValid", "0") == "1":
                    d["feat"].append(fv.find("FeatureType").text.strip())
            for bs in im.iter("BonusTypeStruct"):
                if child_text(bs, "bBonusMakesValid", "0") == "1":
                    d["bonus"].append(child_text(bs, "BonusType"))
            for tag in ("PrereqTech", "bExtraterresial", "bWaterImprovement", "bHillsMakesValid", "bPeakMakesValid",
                        "bFreshWaterMakesValid", "bRiverSideMakesValid", "bNoFreshWater", "bRequiresFlatlands",
                        "bRequiresRiverSide", "bRequiresIrrigation", "bRequiresFeature", "bOutsideBorders", "bActsAsCity",
                        "ImprovementUpgrade", "ImprovementPillage", "iUniqueRange", "bGoody", "bPermanent", "bUpgradeRequiresFortify",
                        "bNotOnAnyBonus", "bCanMoveSeaUnits", "bZOCSource", "iCulture", "iCultureRange"):
                v = child_text(im, tag)
                if v is not None:
                    d["tags"][tag] = v
            mc = cats(im)
            if mc is not None:
                d["tags"]["cats"] = ",".join(mc)
            yc = yields(im)
            if yc:
                d["tags"]["yield"] = yc
            ty = []
            for tyc in im.iter("TechYieldChange"):
                ty.append("%s:%s" % (child_text(tyc, "PrereqTech", "?").replace("TECH_", ""), yields(tyc, "TechYields", "iYield")))
            if ty:
                d["tags"]["techyields"] = " ".join(ty)
    print("ImprovementInfo child tags seen:", sorted(tagset))
    by_terr = defaultdict(list)
    for t, d in imps.items():
        for x in d["terr"]:
            by_terr[x].append(t)
    print("\n-- improvements per space terrain (TerrainMakesValid) --")
    for x in SPACE:
        if x in PLACED or x in ICE:
            print("%-30s %2d  %s" % (x, len(by_terr.get(x, [])), ", ".join(i.replace("IMPROVEMENT_", "") for i in by_terr.get(x, []))))
    print("\n-- detail for improvements valid on Uranus / Umbriel / Neptune / Triton --")
    seen = []
    for x in ICE:
        for i in by_terr.get(x, []):
            if i in seen:
                continue
            seen.append(i)
            d = imps[i]
            print("\n%s  [%s]" % (i, "; ".join(d["files"])))
            print("    tags: %s" % ", ".join("%s=%s" % kv for kv in d["tags"].items()))
            print("    TerrainMakesValid: %s" % ",".join(z.replace("TERRAIN_", "") for z in d["terr"]))
            if d["feat"]:
                print("    FeatureMakesValid: %s" % ",".join(d["feat"]))
            if d["bonus"]:
                print("    BonusMakesValid: %s" % ",".join(d["bonus"]))
    # improvements that could be valid on ANY flat featureless land plot regardless of terrain
    print("\n-- improvements with NO terrain/feature/bonus/hill/river gate at all (valid anywhere if the DLL allows) --")
    for t, d in imps.items():
        g = d["tags"]
        if not d["terr"] and not d["feat"] and not d["bonus"] and not any(g.get(k) == "1" for k in ("bHillsMakesValid", "bPeakMakesValid", "bFreshWaterMakesValid", "bRiverSideMakesValid")):
            print("    %-40s %s" % (t, ", ".join("%s=%s" % kv for kv in g.items() if kv[0] in ("PrereqTech", "cats", "bGoody", "bWaterImprovement", "bActsAsCity", "bExtraterresial"))))
    json.dump(imps, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "imps.json"), "w"), indent=1)

# ------------------------------------------------------------------------------------------------ BUILDS
if section in ("all", "builds"):
    print()
    print("=" * 110)
    print("BUILDS (worker actions) producing improvements valid on ice-giant terrains, and routes")
    print("=" * 110)
    imps = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "imps.json")))
    ice_imps = set(i for (i, d) in imps.items() if any(x in ICE for x in d["terr"]))
    builds = OrderedDict()
    tagset = set()
    for p in find_files(["BuildInfos"]):
        root = parse(p)
        for b in infos(root, "BuildInfo"):
            t = child_text(b, "Type")
            for c in b:
                tagset.add(c.tag)
            d = builds.setdefault(t, dict(files=[], tags={}))
            d["files"].append(rel(p))
            for tag in ("PrereqTech", "ObsoleteTech", "ImprovementType", "RouteType", "iTime", "iCost", "bKill", "TerrainChange", "FeatureChange"):
                v = child_text(b, tag)
                if v is not None:
                    d["tags"][tag] = v
            mc = cats(b)
            if mc is not None:
                d["tags"]["cats"] = ",".join(mc)
            ts = []
            for s in b.iter("TerrainStruct"):
                ts.append("%s(%s)" % (child_text(s, "TerrainType", "?"), child_text(s, "PrereqTech", "-")))
            if ts:
                d["tags"]["TerrainStructs"] = " ".join(ts)
            pb = []
            for s in b.iter("PlaceBonusType"):
                pb.append(child_text(s, "BonusType", "?") + ":" + ",".join(x.text.strip() for x in s.iter("TerrainType")))
            if pb:
                d["tags"]["PlaceBonus"] = " | ".join(pb)
    print("BuildInfo child tags seen:", sorted(tagset))
    print("\n-- builds whose ImprovementType is valid on an ice-giant terrain --")
    for t, d in builds.items():
        if d["tags"].get("ImprovementType") in ice_imps:
            print("    %-36s %s  [%s]" % (t, ", ".join("%s=%s" % kv for kv in d["tags"].items()), "; ".join(d["files"])))
    print("\n-- ice-giant improvements with NO build at all --")
    built = set(d["tags"].get("ImprovementType") for d in builds.values())
    for i in sorted(ice_imps):
        if i not in built:
            print("    %s (reachable only as an upgrade/pillage step or by events/Python)" % i)
    print("\n-- route builds in the P2K module --")
    for t, d in builds.items():
        if "RouteType" in d["tags"] and any("Pepper2000" in f for f in d["files"]):
            print("    %-30s %s" % (t, ", ".join("%s=%s" % kv for kv in d["tags"].items())))
    json.dump(builds, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "builds.json"), "w"), indent=1)

# ------------------------------------------------------------------------------------------------ BUILDINGS
if section in ("all", "buildings"):
    print()
    print("=" * 110)
    print("BUILDINGS with PrereqOrTerrain on ice-giant terrains (all *BuildingInfos*.xml)")
    print("=" * 110)
    by_terr = defaultdict(list)
    all_terr_use = defaultdict(int)
    info = {}
    for p in find_files(["BuildingInfos"]):
        if "SpecialBuildingInfos" in os.path.basename(p):
            continue
        try:
            root = parse(p)
        except Exception as e:
            print("   !! parse error", rel(p), e)
            continue
        for b in infos(root, "BuildingInfo"):
            t = child_text(b, "Type")
            ors = []
            for pot in b.iter("PrereqOrTerrain"):
                for pt in pot.iter("PrereqTerrain"):
                    if child_text(pt, "bPrereqTerrain", "0") == "1":
                        ors.append(child_text(pt, "TerrainType"))
            ands = []
            for pat in b.iter("PrereqAndTerrain"):
                for pt in pat.iter("PrereqTerrain"):
                    if child_text(pt, "bPrereqTerrain", "0") == "1":
                        ands.append(child_text(pt, "TerrainType"))
            if not ors and not ands:
                continue
            for x in ors:
                all_terr_use[x] += 1
            if any(x in ICE for x in ors + ands):
                mc = cats(b)
                rec = dict(file=rel(p), ors=ors, ands=ands, cats=mc, tech=child_text(b, "PrereqTech", "-"),
                           cost=child_text(b, "iCost", "-"), maxg=child_text(b, "iMaxGlobalInstances", ""),
                           maxp=child_text(b, "iMaxPlayerInstances", ""), force=child_text(b, "bForceOverwrite", ""))
                info.setdefault(t, []).append(rec)
                for x in set(ors + ands):
                    if x in ICE:
                        by_terr[x].append(t)
    for x in ICE:
        print("\n%s: %d buildings" % (x, len(set(by_terr[x]))))
    print()
    for t, recs in info.items():
        for rec in recs:
            only_ice = all(x in ICE for x in rec["ors"])
            print("%-46s tech=%-34s cost=%-6s cats=%s" % (t, rec["tech"], rec["cost"], ",".join(rec["cats"] or ["(none)"])))
            print("      OR-terrains: %s%s%s   [%s]%s" % (",".join(x.replace("TERRAIN_", "") for x in rec["ors"]),
                                                       rec["ands"] and ("  AND-terrains: " + ",".join(rec["ands"])) or "",
                                                       only_ice and "   <-- ONLY ice-giant terrains" or "",
                                                       rec["file"], rec["force"] and "  bForceOverwrite" or ""))
    print("\nPrereqOrTerrain usage count per space terrain (all building files):")
    for x in SPACE:
        if all_terr_use.get(x):
            print("    %-30s %d" % (x, all_terr_use[x]))
    json.dump(info, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ice_buildings.json"), "w"), indent=1)
