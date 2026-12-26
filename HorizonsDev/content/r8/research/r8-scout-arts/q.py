# q.py "Name1;Name2;..."  -> prereqs and dependents of the named techs (by display name, or TECH_ type)
# q.py -s word1 word2   -> substring search over tech names (case-insensitive)
import csv, sys, os
here = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(here, "techs_live.tsv"), encoding="utf-8"), delimiter="\t"))
by = {r["type"]: r for r in rows}
nm = lambda t: by[t]["name"] if t in by else t
byname = {}
for r in rows:
    byname.setdefault(r["name"].lower(), []).append(r)

def show(r):
    req = ", ".join(nm(x[:-3]) + x[-3:] for x in r["required_by"].split())
    print(f"{r['name']} = {r['type']} [{r['era'][:4]} x{r['x']} y{r['y']} c{r['cost']}{' DISABLED' if r['dis']=='1' else ''}] "
          f"OR:{','.join(nm(t) for t in r['or'].split())} AND:{','.join(nm(t) for t in r['and'].split())} -> {req}")

if sys.argv[1] == "-s":
    for w in sys.argv[2:]:
        hits = [r for r in rows if w.lower() in r["name"].lower() or w.lower() in r["type"].lower()]
        print(f"## {w}: " + "; ".join(f"{r['name']}({r['era'][:4]} x{r['x']}{' DIS' if r['dis']=='1' else ''})" for r in hits))
else:
    for w in sys.argv[1].split(";"):
        w = w.strip()
        rs = byname.get(w.lower(), []) or ([by[w]] if w in by else [])
        if not rs:
            print("NOT FOUND", w)
        for r in rs:
            show(r)
