"""Check the scout TSV: every from/also/to resolves to an enabled tech; also < cell, to >= from+2; era of the natural cell.
Usage: python checkrows.py <tsv>"""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "techs_live.tsv"), encoding="utf-8"), delimiter="\t"))
byname = {r["name"].lower(): r for r in rows if r["dis"] != "1"}
GATE = {19: "ANCIENT", 33: "CLASSICAL", 43: "MEDIEVAL", 53: "RENAISSANCE", 66: "INDUSTRIAL", 77: "ATOMIC", 94: "INFORMATION", 110: "NANOTECH", 122: "TRANSHUMAN", 135: "STELLAR"}
def era_of(x):
    e = "PREHISTORIC"
    for g in sorted(GATE):
        if x >= g:
            e = GATE[g]
    return e
cand = list(csv.DictReader(open(sys.argv[1], encoding="utf-8"), delimiter="\t"))
bad = 0
for c in cand:
    msgs = []
    def get(n):
        r = byname.get(n.strip().lower())
        if not r:
            msgs.append("UNKNOWN '%s'" % n)
        return r
    f = get(c["from"])
    also = [get(a) for a in c["also"].split(";") if a.strip()]
    to = [get(t) for t in c["to"].split(";") if t.strip()]
    if f:
        fx = int(f["x"])
        cell = fx + 1
        if cell in GATE:
            cell += 1
        e = era_of(cell)
        if e != c["era"]:
            msgs.append("era %s but natural cell x%d is %s" % (c["era"], cell, e))
        for a in also:
            if a and int(a["x"]) >= cell:
                msgs.append("also %s x%s not left of cell x%d" % (a["name"], a["x"], cell))
        for t in to:
            if t and int(t["x"]) < fx + 2:
                msgs.append("to %s x%s too close to from x%d" % (t["name"], t["x"], fx))
            elif t and int(t["x"]) <= cell:
                msgs.append("to %s x%s not right of natural cell x%d (needs inserted column)" % (t["name"], t["x"], cell))
        span = "from x%d -> cell x%d -> to %s" % (fx, cell, ",".join("x" + t["x"] for t in to if t))
    else:
        span = ""
    flag = "OK " if not msgs else "!! "
    if msgs:
        bad += 1
    print("%s%-6s %-30s %-12s %s %s" % (flag, c["domain"], c["name"], c["era"], span, "; ".join(msgs)))
print("rows", len(cand), "with issues", bad)
