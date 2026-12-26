"""ns.py kw1 kw2 ... : case-insensitive substring search over names_existing_r8.tsv + all r8 scout candidate names.
Option --kinds=tech,building restricts kinds. Option --live drops dead/disabled entries."""
import csv, sys, glob
R8 = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/content/r8"
kinds = None
live = False
kws = []
for a in sys.argv[1:]:
    if a.startswith("--kinds="):
        kinds = set(a[8:].split(","))
    elif a == "--live":
        live = True
    else:
        kws.append(a.lower())
rows = []
for r in csv.reader(open(R8 + "/names_existing_r8.tsv", encoding="utf-8"), delimiter="\t"):
    if len(r) >= 3 and r[0] != "kind":
        r = r + [""] * 10
        rows.append((r[0], r[1], r[2], (r[5] + " " + r[6] + " " + r[9]).strip()))
for f in glob.glob(R8 + "/scout/candidates_*.tsv"):
    who = f.split("candidates_")[1][:-4]
    for r in csv.reader(open(f, encoding="utf-8"), delimiter="\t"):
        if len(r) > 3 and r[1].startswith("TECH_HZ"):
            rows.append(("scout", r[1], r[2], r[3] + " " + who))
for kw in kws:
    hits = [r for r in rows if (kw in r[2].lower() or kw in r[1].lower())
            and (not kinds or r[0] in kinds or (r[0] == "scout" and "tech" in kinds))
            and (not live or ("dead" not in r[3] and "disabled" not in r[3]))]
    print("== %s (%d)" % (kw, len(hits)))
    for h in hits[:30]:
        print("   %-9s %-48s %-42s %s" % h)
    if len(hits) > 30:
        print("   ...")
