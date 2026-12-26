"""namecheck.py "Name1" "Name2" ... : exact (case-insensitive) display-name and TECH_HZ_ type collision check against
names_existing_r7.tsv (all kinds) + r7 plan, plus near hits (substring)."""
import csv, sys, re
MOD = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
rows = []
for r in csv.reader(open(MOD + "/HorizonsDev/content/r7/names_existing_r7.tsv", encoding="utf-8"), delimiter="\t"):
    if len(r) >= 3 and r[0] != "kind":
        rows.append((r[0], r[1], r[2]))
for r in csv.reader(open(MOD + "/HorizonsDev/content/r7/TECH_PLAN_R7.tsv", encoding="utf-8"), delimiter="\t"):
    if r and r[1].startswith("TECH_HZ"):
        rows.append(("tech-r7", r[1], r[2]))
types = set(r[1] for r in rows)
for q in sys.argv[1:]:
    ql = q.lower()
    t = "TECH_HZ_" + re.sub(r"[^A-Z0-9]+", "_", q.upper()).strip("_")
    exact = [r for r in rows if r[2].lower() == ql]
    near = [r for r in rows if ql in r[2].lower() and r[2].lower() != ql]
    print("%-34s exact=%s typeclash=%s near=%s" % (q, [(e[0], e[1]) for e in exact] or "-", t in types,
          "; ".join("%s:%s" % (n[0][:5], n[2]) for n in near[:6]) or "-"))
