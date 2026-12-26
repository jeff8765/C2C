# Section B: shelf census and three draft low-sea rules on the generated maps
import collections
import sys
from common import maps, M, md_table, OCEAN
import shelf as S

size = int(sys.argv[1]) if len(sys.argv) > 1 else 6
ms = [M(d) for d in maps(size)]
out = []

# 1. coast plots by number of land neighbours
hist = collections.Counter()
for m in ms:
    for i in m.earth:
        if m.pt[i] == OCEAN and not m.lake[i]:
            n = S.land_nb(m, m.pt, i)
            if n:
                hist[n] += 1
nm = float(len(ms))
out.append("### Coast plots (sea in the land-capable zone, lakes excluded) by land neighbours, mean per map, size %d\n" % size)
out.append(md_table(["land neighbours"] + list(range(1, 9)) + ["all"], [["plots"] + ["%.0f" % (hist[k] / nm) for k in range(1, 9)] + ["%.0f" % (sum(hist.values()) / nm)]]))

# 2. straits and near islands
rows = []
for m in ms:
    comp, sizes = S.components(m, m.pt, False, m.earth)
    gaps = S.area_gaps(m, m.pt, comp, 7)
    cont = set(c for c, s in enumerate(sizes) if s >= 100)
    st = collections.Counter()
    for (a, b), (d, i, j) in gaps.items():
        if a in cont and b in cont:
            st[min(d - 1, 6)] += 1
    isl = collections.Counter()
    for c, s in enumerate(sizes):
        if c in cont:
            continue
        g = min([gaps[tuple(sorted((c, k)))][0] - 1 for k in cont if tuple(sorted((c, k))) in gaps] or [99])
        isl[g if g <= 3 else "far"] += 1
    rows.append([m.d["seed"], len(sizes), len(cont), ",".join(str(s) for s in sorted([sizes[c] for c in cont], reverse=True)),
                 st[1], st[2], st[3], "%d/%d/%d" % (st[4], st[5], st[6]), isl[1], isl[2], isl[3], isl["far"]])
out.append("\n### Land masses, straits between continents (>= 100 plots) and islands near them, per map\n")
out.append(md_table(["seed", "land areas", "continents", "continent sizes", "straits gap 1", "gap 2", "gap 3", "gap 4/5/6", 
                     "islands gap 1", "gap 2", "gap 3", "islands farther"], rows))

# 3. the rules
rows = []
agg = collections.defaultdict(list)
for m in ms:
    base = S.census_after(m, m.pt)
    agg["Holocene"].append((0, base, 0, 0))
    for r in sorted(S.RULES):
        sh = S.shelf(m, r)
        pt = S.apply(m, sh)
        c = S.census_after(m, pt)
        bridges = sum(1 for v in sh.values() if v >= 20)
        lostfeat = sum(1 for i in sh if m.feat[i])
        agg[r].append((len(sh), c, bridges, lostfeat))
for r in ["Holocene"] + sorted(S.RULES):
    L = agg[r]
    n = float(len(L))
    land0 = sum(x[1]["land"] for x in agg["Holocene"]) / n
    add = sum(x[0] for x in L) / n
    rows.append([r, "%.0f" % add, "%.1f" % (100 * add / land0), "%.1f" % (sum(x[2] for x in L) / n),
                 "%.1f" % (sum(x[1]["areas"] for x in L) / n), "%.1f" % (sum(x[1]["areas20"] for x in L) / n),
                 "%.0f" % (sum(x[1]["big"][0] for x in L) / n),
                 "%.1f" % (sum(x[1]["lakes"] for x in L) / n), "%.1f" % (sum(x[1]["lakePlots"] for x in L) / n),
                 "%.1f" % (sum(x[1]["seas"] for x in L) / n), "%.0f" % (sum(x[1]["seaPlots"] for x in L) / n),
                 "%.1f" % (sum(x[3] for x in L) / n)])
out.append("\n### Draft low-sea rules (mean per map over %d maps, size %d)\n" % (len(ms), size))
out.append("Rules: S1 = sea plot with >= 4 land neighbours falls dry, straits of 1 plot between land areas of >= 8 plots bridged; "
           "S2 = >= 3 neighbours, then a second pass >= 5 on the result, straits <= 2; S3 = >= 2 neighbours, second pass >= 5, straits <= 3. "
           "Land-capable zone only (the ocean rim stays sea), lakes untouched.\n")
out.append(md_table(["rule", "shelf plots", "% of Holocene land", "of them bridge plots", "land areas", "areas >= 20 plots",
                     "largest area", "enclosed lakes (< ocean min)", "lake plots", "inland seas", "inland sea plots", "water features lost"], rows))
open("out_b_s%d.md" % size, "w").write("\n".join(out) + "\n")
print("ok")
