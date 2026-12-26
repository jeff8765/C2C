"""Coordinator's compact view of all scout candidates: one line per candidate, grouped by domain."""
import csv, glob, os, collections, sys
D = os.path.dirname(os.path.abspath(__file__))
rows = []
for f in sorted(glob.glob(os.path.join(D, "candidates_r11-scout-*.tsv"))):
    with open(f, encoding="utf-8", errors="replace", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            r["_scout"] = os.path.basename(f)[len("candidates_r11-scout-"):-4]
            rows.append(r)
ERA = ["ANCIENT", "CLASSICAL", "MEDIEVAL", "RENAISSANCE", "INDUSTRIAL", "ATOMIC", "INFORMATION", "NANOTECH", "TRANSHUMAN", "STELLAR"]
AB = dict(zip(ERA, ["Anc", "Cla", "Med", "Ren", "Ind", "Ato", "Inf", "Nan", "Tra", "Ste"]))
by = collections.OrderedDict()
for r in rows:
    by.setdefault((r["_scout"], r["domain"].strip().lower()), []).append(r)
types = collections.Counter(r["type"].strip() for r in rows)
names = collections.Counter(r["name"].strip().lower() for r in rows)
mode = sys.argv[1] if len(sys.argv) > 1 else "short"
for (sc, dom), rs in by.items():
    rs.sort(key=lambda r: (ERA.index(r["era"].strip().upper()) if r["era"].strip().upper() in ERA else 99))
    cnt = collections.Counter(r["rank"].strip()[:1] for r in rs)
    print("## %s (%s)  n=%d  A=%d B=%d C=%d" % (dom, sc, len(rs), cnt["A"], cnt["B"], cnt["C"]))
    if mode == "short":
        print("   " + "; ".join("%s %s[%s]%s" % (AB.get(r["era"].strip().upper(), r["era"][:3]), r["name"].strip(), r["rank"].strip()[:1], "*" if types[r["type"].strip()] > 1 or names[r["name"].strip().lower()] > 1 else "") for r in rs))
    else:
        for r in rs:
            print("   %s %s %-34s <- %-28s -> %s" % (r["rank"].strip()[:1], AB.get(r["era"].strip().upper(), "???"), r["name"].strip()[:34], r["from"].strip()[:28], r["to"].strip()[:70]))
print("total", len(rows), "dup types:", [t for t, c in types.items() if c > 1])
