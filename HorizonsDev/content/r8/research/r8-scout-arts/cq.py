# cq.py word ...  -> content (building/unit/bonus/...) whose name or type contains word, with its prereq techs
# cq.py -t "Tech Name" -> content whose prereqs mention that tech (exact display name)
import csv, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "content_prereqs.tsv"), encoding="utf-8"), delimiter="\t"))
a = sys.argv[1:]
if a[0] == "-t":
    for t in a[1:]:
        hits = [r for r in rows if any(x.split(":", 1)[1] == t for x in r["prereqs"].split("; ") if ":" in x)]
        print(f"## tech {t} ({len(hits)}): " + "; ".join(f"{r['kind'][:4]}:{r['name'] if r['name']!='?' else r['type']}" for r in hits))
else:
    for w in a:
        wl = w.lower()
        hits = [r for r in rows if wl in r["name"].lower() or wl in r["type"].lower()]
        print(f"## {w} ({len(hits)}): " + "; ".join(f"{r['kind'][:4]}:{r['name'] if r['name']!='?' else r['type']}<{r['prereqs']}>" for r in hits[:45]))
