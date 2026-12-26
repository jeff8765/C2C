"""tq.py name1 name2 ... : show live tech rows (x, era, or, and, required_by) for display names (case-insensitive, exact
or with trailing * prefix match)."""
import csv, sys, os
here = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.reader(open(here + "/techs_live.tsv", encoding="utf-8"), delimiter="\t"))[1:]
for q in sys.argv[1:]:
    ql = q.lower()
    hit = [r for r in rows if (r[1].lower().split(" [r7")[0] == ql) or (ql.endswith("*") and r[1].lower().startswith(ql[:-1]))]
    if not hit:
        print("!! not found:", q)
    for r in hit:
        print("%s | x%s y%s %s %s| OR: %s | AND: %s | REQ_BY: %s" % (r[1], r[3], r[4], r[2][:4], "DISABLED " if r[5] == "1" else "", r[7], r[8], r[9]))
