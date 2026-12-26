"""Show techs (by display-name regex or TYPE) with x, era, prereqs and required_by as display names. Usage: python tq.py regex ..."""
import csv, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "techs_live.tsv"), encoding="utf-8"), delimiter="\t"))
T = {r["type"]: r for r in rows}
def nm(t):
    r = T.get(t)
    return "%s(%s)" % (r["name"], r["x"]) if r else t
for a in sys.argv[1:]:
    rx = re.compile(a, re.I)
    for r in rows:
        if r["dis"] == "1":
            continue
        if rx.fullmatch(r["type"]) or rx.search(r["name"]):
            print("%s [%s x%s y%s %s] OR: %s | AND: %s | -> %s" % (r["name"], r["era"][:4], r["x"], r["y"], r["type"],
                  ", ".join(nm(t) for t in r["or"].split()), ", ".join(nm(t) for t in r["and"].split()),
                  ", ".join(nm(t) for t in r["required_by"].split())))
