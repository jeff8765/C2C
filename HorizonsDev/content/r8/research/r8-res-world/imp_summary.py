# -*- coding: utf-8 -*-
"""Compact improvement list: buildable improvements (have a build), era, validity, map categories, chain."""
import os, csv, collections
HERE = os.path.dirname(os.path.abspath(__file__))
def read(n):
    with open(os.path.join(HERE, n), encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))
imps = read("improvements.tsv"); builds = read("builds.tsv")
bimp = collections.defaultdict(list)
for b in builds:
    if b["imp"]: bimp[b["imp"]].append(b)
order = ["PREHISTORIC", "ANCIENT", "CLASSICAL", "MEDIEVAL", "RENAISSANCE", "INDUSTRIAL", "ATOMIC", "INFORMATION", "NANOTECH", "TRANSHUMAN", "GALACTIC"]
def ek(e):
    e2 = e.replace("(DISABLED)", "")
    return order.index(e2) if e2 in order else 99
rows = []
upgr_targets = set(i["upgrade"] for i in imps if i["upgrade"])
for i in imps:
    bl = bimp.get(i["Type"], [])
    kind = "build" if bl else ("upgrade-only" if i["Type"] in upgr_targets else "none")
    if i["bGraphical"] == "1" and kind == "build":
        kind = "placeholder(build changes terrain/feature)"
    valid = []
    if i["terrains"]: valid.append("T:" + i["terrains"].replace("TERRAIN_", ""))
    if i["features"]: valid.append("F:" + i["features"].replace("FEATURE_", ""))
    for flag, nm in (("bHills", "hills"), ("bPeak", "peak"), ("bFresh", "fresh"), ("bRiverSide", "river"), ("bWater", "WATER")):
        if i[flag] == "1": valid.append(nm)
    if int(i["bonuses"] or 0): valid.append("bonus x%s" % i["bonuses"])
    rows.append((ek(i["era"]), i["era"], i["Type"].replace("IMPROVEMENT_", ""), kind, ";".join(valid)[:150],
                 i["mapcats"].replace("MAPCATEGORY_", ""), i["upgrade"].replace("IMPROVEMENT_", ""), i["yields"],
                 "mil" if i["bMilitary"] == "1" else ("city" if i["bActsAsCity"] == "1" else ""), i["file"].split("\\")[-1],
                 ",".join(b["Type"] for b in bl)))
rows.sort()
with open(os.path.join(HERE, "imp_summary.tsv"), "w", encoding="utf-8", newline="\n") as f:
    f.write("era\tType\tkind\tvalid\tmapcats\tupgrade\tyields\tflag\tfile\tbuilds\n")
    for r in rows:
        f.write("\t".join(r[1:]) + "\n")
c = collections.Counter((r[1], r[3]) for r in rows)
for k in sorted(c, key=lambda k: (ek(k[0]), k[1])): print(k, c[k])
