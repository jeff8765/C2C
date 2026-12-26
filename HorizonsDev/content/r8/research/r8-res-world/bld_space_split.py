# -*- coding: utf-8 -*-
"""Split bld_space.tsv (live, not disabled) by map category / terrain and by source (P2K+core, FutureBuildings, Horizons batch)."""
import os, csv, collections, re
HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "bld_space.tsv"), encoding="utf-8"), delimiter="\t"))
def src(f):
    if "Horizons" in f:
        m = re.search(r"Horizons_([A-Z]{2})_", f)
        return "HZ-" + (m.group(1) if m else "?")
    if "FutureBuildings" in f: return "FB"
    if "Pepper2000" in f: return "P2K"
    return "other"
cat = collections.defaultdict(collections.Counter)
ter = collections.defaultdict(collections.Counter)
for r in rows:
    if "DIS" in r["era"] or r["era"] == "DUMMY": continue
    s = src(r["file"])
    g = "HZ" if s.startswith("HZ") else s
    for c in [x for x in r["mapcats"].split(",") if x]:
        cat[c.replace("MAPCATEGORY_", "")][g] += 1
    for t in set([x for x in (r["orterr"] + "," + r["andterr"]).split(",") if x]):
        ter[t.replace("TERRAIN_", "")][g] += 1
print("map category -> live buildings by source (a building listing several categories counts in each)")
for c, v in sorted(cat.items(), key=lambda kv: -sum(kv[1].values())):
    print("  %-14s total %4d  %s" % (c, sum(v.values()), dict(v)))
print("terrain prereq -> live buildings by source")
for c, v in sorted(ter.items(), key=lambda kv: -sum(kv[1].values())):
    print("  %-22s total %4d  %s" % (c, sum(v.values()), dict(v)))
hz = collections.Counter(src(r["file"]) for r in rows if src(r["file"]).startswith("HZ") and "DIS" not in r["era"])
print("Horizons batches with space-keyed buildings:", dict(hz))
