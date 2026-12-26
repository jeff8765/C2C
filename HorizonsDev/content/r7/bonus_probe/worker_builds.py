# -*- coding: utf-8 -*-
"""Round 7 engine research: which live units carry which worker builds (for a new Earth tile improvement).
Writes worker_builds.tsv (unit, number of builds, has BUILD_FARM / MINE / PLANTATION / PASTURE / QUARRY / FISHING_BOATS ...).
Read-only."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bonus_tables import files_for, parse, txt, ASSETS, HERE

KEY = ["BUILD_FARM", "BUILD_MINE", "BUILD_PLANTATION", "BUILD_PASTURE", "BUILD_QUARRY", "BUILD_FISHING_BOATS", "BUILD_SEED_CAMP",
       "BUILD_ORCHARD", "BUILD_WINERY", "BUILD_COTTAGE", "BUILD_VERTICAL_FARM", "BUILD_HUNTING_CAMP", "BUILD_SCAVENGING_CAMP"]

def main():
    units = {}
    order = []
    for f in files_for(r"CIV4UnitInfos\.xml$"):
        root = parse(f)
        if root is None: continue
        for u in root.iter("UnitInfo"):
            t = txt(u, "Type")
            b = u.find("Builds")
            builds = [x.text.strip() for x in b] if b is not None else []
            if t not in units:
                units[t] = dict(builds=[], file=os.path.relpath(f, ASSETS), combat=txt(u, "Combat"), cls=txt(u, "Class"),
                                tech=txt(u, "PrereqTech"), domain=txt(u, "Domain"), obs=txt(u, "ObsoleteTech"))
                order.append(t)
            for x in builds:
                if x not in units[t]["builds"]:
                    units[t]["builds"].append(x)
    with open(os.path.join(HERE, "worker_builds.tsv"), "w", encoding="utf-8", newline="\n") as fo:
        fo.write("unit\tfile\tdomain\tPrereqTech\tnBuilds\t" + "\t".join(k[6:] for k in KEY) + "\tbuilds\n")
        n = 0
        for t in order:
            u = units[t]
            if not u["builds"]: continue
            n += 1
            fo.write("\t".join([t, u["file"], u["domain"], u["tech"], str(len(u["builds"]))] + [("1" if k in u["builds"] else "") for k in KEY] + [",".join(x[6:] for x in u["builds"])]) + "\n")
            print("%-34s %-14s %-28s builds %3d  %s" % (t[5:], u["domain"][7:], u["tech"][5:], len(u["builds"]), " ".join(k[6:] for k in KEY if k in u["builds"])))
    print(n, "units with builds")

if __name__ == "__main__":
    main()
