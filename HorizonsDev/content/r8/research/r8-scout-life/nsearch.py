"""Search display names / types of everything in names_existing_r7.tsv + round-7 plan.
Usage: python nsearch.py [-k kind] regex [regex ...]   (case-insensitive, matches name or type)"""
import csv, re, sys
MOD = r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
args = sys.argv[1:]
kind = None
if args and args[0] == "-k":
    kind = args[1]; args = args[2:]
rows = list(csv.DictReader(open(MOD + "/HorizonsDev/content/r7/names_existing_r7.tsv", encoding="utf-8"), delimiter="\t"))
for r in csv.DictReader(open(MOD + "/HorizonsDev/content/r7/TECH_PLAN_R7.tsv", encoding="utf-8"), delimiter="\t"):
    rows.append(dict(kind="tech", type=r["type"], name=r["name"], source="r7plan", hz_batch="TX", tech_era=r["era"], state=""))
for a in args:
    rx = re.compile(a, re.I)
    hits = [r for r in rows if (kind is None or r["kind"] == kind) and (rx.search(r["name"] or "") or rx.search(r["type"] or ""))]
    print("== %s (%d)" % (a, len(hits)))
    for r in hits[:40]:
        print("  %-10s %-45s %-40s %s %s %s" % (r["kind"], r["type"], r["name"], r.get("source", ""), r.get("tech_era", ""), r.get("state", "")))
