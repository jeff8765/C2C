# Task 6 support: content that depends on things the Sol map never places
#   - buildings gated (PrereqOrTerrain) ONLY on terrains absent from the map
#   - buildings gated on space FEATURES (PrereqOrFeature) - the map places no space features at all
#   - improvements valid only via space features / bonuses
import os
import re
import json
from collections import defaultdict, OrderedDict
from common import MOD, P2K, SOL, parse, child_text, infos

ASSETS = os.path.join(MOD, "Assets")
HERE = os.path.dirname(os.path.abspath(__file__))
rows = json.load(open(os.path.join(HERE, "terrain_rows.json")))
TERR = OrderedDict((r["type"], r) for r in rows)
SPACE = set(t for (t, r) in TERR.items() if "MAPCATEGORY_EARTH" not in r["cats"] and r["cats"])
EARTHT = set(t for (t, r) in TERR.items() if t not in SPACE)
PLACED = set(re.findall(r'T\("([A-Z0-9_]+)"\)', open(SOL).read()))
ICE = set(["TERRAIN_URANUS", "TERRAIN_UMBRIEL", "TERRAIN_NEPTUNE", "TERRAIN_TRITON"])

# techs
tech = {}
for dp, dn, fn in os.walk(ASSETS):
    for f in fn:
        if f.lower().endswith(".xml") and "techinfos" in f.lower():
            root = parse(os.path.join(dp, f))
            for t in infos(root, "TechInfo"):
                d = tech.setdefault(child_text(t, "Type"), {})
                if child_text(t, "bDisable") is not None:
                    d["bDisable"] = child_text(t, "bDisable")

p2k_feats = set()
root = parse(os.path.join(P2K, "P2K_CIV4FeatureInfos.xml"))
for f in infos(root, "FeatureInfo"):
    p2k_feats.add(child_text(f, "Type"))

only_absent = defaultdict(list)
feat_gated = defaultdict(list)
nb = 0
for dp, dn, fn in os.walk(ASSETS):
    for f in fn:
        if not (f.lower().endswith(".xml") and "buildinginfos" in f.lower()) or "specialbuilding" in f.lower():
            continue
        p = os.path.join(dp, f)
        try:
            root = parse(p)
        except Exception as e:
            print("parse error", p, e)
            continue
        for b in infos(root, "BuildingInfo"):
            nb += 1
            t = child_text(b, "Type")
            tk = child_text(b, "PrereqTech", "")
            if tech.get(tk, {}).get("bDisable") == "1" or tk == "TECH_DUMMY":
                continue
            ors = [child_text(pt, "TerrainType") for pot in b.iter("PrereqOrTerrain") for pt in pot.iter("PrereqTerrain") if child_text(pt, "bPrereqTerrain", "0") == "1"]
            if ors and all(x in SPACE for x in ors):
                absent = [x for x in ors if x not in PLACED]
                present = [x for x in ors if x in PLACED]
                if not present:
                    only_absent[tuple(sorted(set(ors)))].append(t)
            fe = []
            for pof in b.iter("PrereqOrFeature"):
                for pf in pof.iter("PrereqFeature"):
                    if child_text(pf, "bPrereqFeature", "0") == "1":
                        fe.append(child_text(pf, "FeatureType"))
            fe = [x for x in fe if x in p2k_feats]
            if fe:
                feat_gated[tuple(sorted(set(fe)))].append((t, tuple(ors)))
print("building entries scanned:", nb)
print("\nLIVE buildings whose PrereqOrTerrain lists ONLY space terrains that C2C_Sol.py never places (name list references T()):")
tot = 0
for k, v in sorted(only_absent.items(), key=lambda kv: -len(kv[1])):
    tot += len(v)
    print("  %-70s %3d  e.g. %s" % (",".join(x.replace("TERRAIN_", "") for x in k), len(v), ", ".join(x.replace("BUILDING_", "") for x in v[:4])))
print("  total:", tot)
print("\nNOTE: Uranus/Umbriel/Neptune/Triton are *referenced* by the script (so not in the list above) but receive 0 plots; see inv_buildings.txt")

print("\nLIVE buildings with PrereqOrFeature on a P2K space feature (the Sol map places no space features):")
tot = 0
for k, v in sorted(feat_gated.items(), key=lambda kv: -len(kv[1])):
    tot += len(v)
    print("  %-60s %3d  e.g. %s" % (",".join(x.replace("FEATURE_", "") for x in k), len(v), ", ".join(x[0].replace("BUILDING_", "") for x in v[:5])))
print("  total:", tot)

imps = json.load(open(os.path.join(HERE, "imps.json")))
print("\nImprovements whose ONLY validators are space features/bonuses (no TerrainMakesValid):")
for t, d in imps.items():
    if not d["terr"] and (any(x in p2k_feats for x in d["feat"])):
        print("  %-40s feat=%s bonus=%s tech=%s" % (t, d["feat"], d["bonus"], d["tags"].get("PrereqTech")))
print("\nImprovements with FeatureMakesValid on P2K features (all):")
for t, d in imps.items():
    ff = [x for x in d["feat"] if x in p2k_feats]
    if ff:
        print("  %-40s feat=%s terr=%s" % (t, ff, [x.replace("TERRAIN_", "") for x in d["terr"]]))
