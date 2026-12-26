# names.py word1 word2 ... -> rows of names_existing_r7.tsv whose name or type contains the word (case-insensitive)
# option -k kind1,kind2 restricts kinds; option -x exact name match
import csv, sys, os
P = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/content/r7/names_existing_r7.tsv"
rows = list(csv.DictReader(open(P, encoding="utf-8"), delimiter="\t"))
args = sys.argv[1:]
kinds = None
exact = False
if args and args[0] == "-k":
    kinds = set(args[1].split(",")); args = args[2:]
if args and args[0] == "-x":
    exact = True; args = args[1:]
if args and args[0] == "--kinds":
    from collections import Counter
    print(Counter(r["kind"] for r in rows)); sys.exit()
for w in args:
    wl = w.lower()
    if exact:
        hits = [r for r in rows if r["name"].lower() == wl]
    else:
        hits = [r for r in rows if wl in r["name"].lower() or wl in r["type"].lower()]
    if kinds:
        hits = [r for r in hits if r["kind"] in kinds]
    print(f"## {w} ({len(hits)}): " + "; ".join(f"{r['kind'][:4]}:{r['name']}[{r['tech_era'][:4]}{'|'+r['hz_batch'] if r['hz_batch'] else ''}{'|'+r['state'] if r['state'] else ''}]" for r in hits[:40]))
