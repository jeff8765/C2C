"""Dump techs for civic placement: draft r8 techs (all) and live enabled techs by era (selected eras)."""
import csv, sys
R8 = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r8"
out = open(R8 + r"\research\r8-civ-plan\techs.txt", "w", encoding="utf-8")
draft = list(csv.DictReader(open(R8 + r"\TECH_DRAFT_R8.tsv", encoding="utf-8"), delimiter="\t"))
out.write("== DRAFT r8 techs\n")
for d in draft:
    out.write("%s\t%s\t%s\t%s\t%s\t-> %s\n" % (d["thread"], d["era"], d["type"], d["name"], d["from"], d["to"]))
live = list(csv.DictReader(open(R8 + r"\tech_tree_r8.tsv", encoding="utf-8"), delimiter="\t"))
eras = sys.argv[1:] or ["Information", "Nanotech", "Transhuman", "Stellar"]
for e in eras:
    out.write("\n== LIVE enabled %s\n" % e)
    rows = [t for t in live if t["era"] == e and t["enabled"] == "yes"]
    rows.sort(key=lambda t: int(t["iGridX"] or 0))
    for t in rows:
        out.write("%s\t%s\t%s\t%s\t%s\n" % (t["iGridX"], t["type"], t["name"], t["source"], t["r7_thread"]))
out.close()
