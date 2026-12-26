"""namesearch.py kw1 kw2 ... : case-insensitive substring search over names_existing_r7.tsv + r7 plan names.
Prints kind, type, name, era/state. Option --kinds=tech,building to restrict."""
import csv, sys
MOD = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
kinds = None
kws = []
for a in sys.argv[1:]:
    if a.startswith("--kinds="):
        kinds = set(a[8:].split(","))
    else:
        kws.append(a.lower())
rows = []
for r in csv.reader(open(MOD + "/HorizonsDev/content/r7/names_existing_r7.tsv", encoding="utf-8"), delimiter="\t"):
    if len(r) >= 3 and r[0] != "kind":
        rows.append((r[0], r[1], r[2], (r[5] if len(r) > 5 else "") + " " + (r[6] if len(r) > 6 else "")))
for r in csv.reader(open(MOD + "/HorizonsDev/content/r7/TECH_PLAN_R7.tsv", encoding="utf-8"), delimiter="\t"):
    if r and r[1].startswith("TECH_HZ"):
        rows.append(("tech-r7", r[1], r[2], r[3]))
for kw in kws:
    hits = [r for r in rows if (kw in r[2].lower() or kw in r[1].lower()) and (not kinds or r[0].split("-")[0] in kinds)]
    print("== %s (%d)" % (kw, len(hits)))
    for h in hits[:40]:
        print("   %-10s %-45s %-40s %s" % h)
    if len(hits) > 40:
        print("   ...")
