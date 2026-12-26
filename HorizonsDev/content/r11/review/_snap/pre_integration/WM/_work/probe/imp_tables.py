# -*- coding: utf-8 -*-
"""Round 7 engine research: dump every LIVE improvement (core + loaded modules) with the bonuses it works.
Writes improvements.tsv, imp_bonus.tsv (one row per improvement x bonus), builds.tsv.  Read-only.
Also reports module entries that MERGE into an already-loaded improvement / build (same Type twice)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bonus_tables import files_for, parse, txt, ASSETS, HERE

def main():
    imps = {}
    order = []
    merges = []
    ib = []
    for p in files_for(r"CIV4ImprovementInfos\.xml$"):
        root = parse(p)
        if root is None: continue
        rel = os.path.relpath(p, ASSETS)
        for e in root.iter("ImprovementInfo"):
            t = txt(e, "Type")
            tags = sorted(set(c.tag for c in e))
            row = dict(Type=t, file=rel, art=txt(e, "ArtDefineTag"), PrereqTech=txt(e, "PrereqTech"),
                       upgrade=txt(e, "ImprovementUpgrade"), pillage=txt(e, "ImprovementPillage"),
                       iUpgradeTime=txt(e, "iUpgradeTime"), bWater=txt(e, "bWaterImprovement", "0"),
                       bPlacesBonus=txt(e, "bPlacesBonus", "0"), BonusChange=txt(e, "BonusChange"),
                       bNotOnAnyBonus=txt(e, "bNotOnAnyBonus", "0"), bUniversal=txt(e, "bIsUniversalTradeBonusProvider", "0"),
                       bActsAsCity=txt(e, "bActsAsCity", "0"), bOutsideBorders=txt(e, "bOutsideBorders", "0"),
                       hasProps=str(int(e.find("PropertyManipulators") is not None)),
                       iDepletionRand=txt(e, "iDepletionRand"),
                       mapcats=",".join(m.text.strip() for m in (e.find("MapCategoryTypes") if e.find("MapCategoryTypes") is not None else [])),
                       alt=",".join(m.text.strip() for m in (e.find("AlternativeImprovementUpgradeTypes") if e.find("AlternativeImprovementUpgradeTypes") is not None else [])),
                       tags=",".join(tags))
            bts = e.find("BonusTypeStructs")
            n = 0
            if bts is not None:
                for b in bts.findall("BonusTypeStruct"):
                    yc = b.find("YieldChanges")
                    ys = "/".join(y.text.strip() for y in yc.findall("iYieldChange")) if yc is not None else ""
                    ib.append(dict(imp=t, file=rel, bonus=txt(b, "BonusType"), valid=txt(b, "bBonusMakesValid", "0"),
                                   obsvalid=txt(b, "bObsoleteBonusMakesValid", "0"), trade=txt(b, "bBonusTrade", "0"),
                                   disc=txt(b, "iDiscoverRand", "0"), depl=txt(b, "iDepletionRand", "0"), yields=ys))
                    n += 1
            row["nBonus"] = str(n)
            if t in imps:
                merges.append((t, imps[t]["file"], rel, ",".join(tags)))
            else:
                order.append(t)
                imps[t] = row
    cols = ["idx", "Type", "file", "art", "PrereqTech", "upgrade", "alt", "pillage", "iUpgradeTime", "bWater", "bPlacesBonus",
            "BonusChange", "bNotOnAnyBonus", "bUniversal", "bActsAsCity", "bOutsideBorders", "hasProps", "iDepletionRand", "mapcats", "nBonus", "tags"]
    with open(os.path.join(HERE, "improvements.tsv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(cols) + "\n")
        for i, t in enumerate(order):
            r = imps[t]; r["idx"] = str(i)
            f.write("\t".join(r.get(c, "") for c in cols) + "\n")
    cols = ["imp", "file", "bonus", "valid", "obsvalid", "trade", "disc", "depl", "yields"]
    with open(os.path.join(HERE, "imp_bonus.tsv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(cols) + "\n")
        for r in ib:
            f.write("\t".join(r.get(c, "") for c in cols) + "\n")
    print("improvements:", len(order), " improvement x bonus rows:", len(ib))
    print("merge entries (Type seen twice):", len(merges))
    for m in merges: print("   ", m)

    builds = {}
    border = []
    bmerges = []
    for p in files_for(r"CIV4BuildInfos\.xml$"):
        root = parse(p)
        if root is None: continue
        rel = os.path.relpath(p, ASSETS)
        for e in root.iter("BuildInfo"):
            t = txt(e, "Type")
            row = dict(Type=t, file=rel, PrereqTech=txt(e, "PrereqTech"), ObsoleteTech=txt(e, "ObsoleteTech"),
                       iTime=txt(e, "iTime"), iCost=txt(e, "iCost"), imp=txt(e, "ImprovementType"), route=txt(e, "RouteType"),
                       bKill=txt(e, "bKill", "0"), tags=",".join(sorted(set(c.tag for c in e))))
            if t in builds:
                bmerges.append((t, builds[t]["file"], rel, row["tags"]))
            else:
                border.append(t); builds[t] = row
    cols = ["idx", "Type", "file", "PrereqTech", "ObsoleteTech", "iTime", "iCost", "imp", "route", "bKill", "tags"]
    with open(os.path.join(HERE, "builds.tsv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(cols) + "\n")
        for i, t in enumerate(border):
            r = builds[t]; r["idx"] = str(i)
            f.write("\t".join(r.get(c, "") for c in cols) + "\n")
    print("builds:", len(border), " merge entries:", len(bmerges))
    for m in bmerges: print("   ", m)

if __name__ == "__main__":
    main()
