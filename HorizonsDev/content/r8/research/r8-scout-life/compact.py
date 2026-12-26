import csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
rows = [r for r in csv.DictReader(open(os.path.join(HERE, "techs_live.tsv"), encoding="utf-8"), delimiter="\t") if r["dis"] != "1"]
rows.sort(key=lambda r: (int(r["x"] or 0), int(r["y"] or 0)))
with open(os.path.join(HERE, "compact.txt"), "w", encoding="utf-8") as f:
    cur = None
    for r in rows:
        if r["x"] != cur:
            cur = r["x"]
            f.write("\n[%s %s] " % (r["x"], r["era"][:4]))
        f.write("%s%s; " % (r["name"], "*" if r["src"] == "hz" else ""))
print(len(rows))
