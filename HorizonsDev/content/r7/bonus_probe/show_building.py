# -*- coding: utf-8 -*-
"""Round 7 engine research: print the bonus-related tags of live buildings (patterns for authors).
    python show_building.py BUILDING_INDIGO_GATHERER BUILDING_DYE_MAKER ...      (or a substring with --grep)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bonus_tables import files_for, parse, txt, ASSETS

KEEP = ("Type", "PrereqTech", "ObsoleteTech", "iCost", "Bonus", "PrereqBonuses", "VicinityBonus", "RawVicinityBonus", "PrereqVicinityBonuses",
        "PrereqRawVicinityBonuses", "FreeBonus", "iNumFreeBonuses", "ExtraFreeBonuses", "BonusHealthChanges", "BonusHappinessChanges",
        "BonusYieldModifiers", "BonusYieldChanges", "VicinityBonusYieldChanges", "BonusCommercePercentChanges", "BonusCommerceModifiers",
        "BonusProductionModifiers", "PrereqInCityBuildings", "PrereqOrBuildings", "ReplacementBuildings", "YieldChanges", "CommerceChanges",
        "iHealth", "iHappiness", "bAutoBuild", "PrereqOrTerrain", "PrereqAndTerrain", "PrereqOrFeature", "SpecialBuildingType", "MapCategoryTypes",
        "bRiver", "bWater", "bFreshWater", "ConstructCondition", "PrereqOrImprovement", "PrereqImprovement")

def flat(el, ind=0):
    out = []
    for ch in el:
        if len(ch) == 0:
            out.append("%s%s=%s" % ("  " * ind, ch.tag, (ch.text or "").strip()))
        else:
            out.append("%s%s:" % ("  " * ind, ch.tag))
            out.extend(flat(ch, ind + 1))
    return out

def main():
    args = sys.argv[1:]
    grep = None
    if args and args[0] == "--grep":
        grep = args[1]
        args = []
    for f in files_for(r"CIV4BuildingInfos\.xml$"):
        root = parse(f)
        if root is None: continue
        for b in root.iter("BuildingInfo"):
            t = txt(b, "Type")
            if (grep and grep in t) or t in args:
                print("=== %s   [%s]" % (t, os.path.relpath(f, ASSETS)))
                for ch in b:
                    if ch.tag in KEEP and ch.tag != "Type":
                        if len(ch) == 0:
                            print("   %s=%s" % (ch.tag, (ch.text or "").strip()))
                        else:
                            lines = flat(ch, 0)
                            print("   %s: %s" % (ch.tag, " | ".join(l.strip() for l in lines)[:260]))

if __name__ == "__main__":
    main()
