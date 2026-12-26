# Arid inland plots (pluvial / green-desert candidates) by band, and their clusters
import collections
import sys
from common import maps, M, md_table, OCEAN, PEAK
import shelf as S

ARID = ("TERRAIN_DESERT", "TERRAIN_DUNES", "TERRAIN_SALT_FLATS", "TERRAIN_SCRUB", "TERRAIN_BARREN", "TERRAIN_BADLAND")
out = []
for size in (6, 3):
    ms = [M(d) for d in maps(size)]
    nm = float(len(ms))
    by = collections.Counter()
    inland = collections.Counter()
    cl = collections.Counter()
    for m in ms:
        pts = set()
        for i in m.earth:
            if m.pt[i] == OCEAN or m.pt[i] == PEAK or m.ter[i] not in ARID:
                continue
            b = m.band(i)
            by[b] += 1
            if any(m.pt[k] == OCEAN and not m.lake[k] for k in m.nb(i)):
                continue
            inland[b] += 1
            if 28.0 <= m.deg(i) <= 45.0:
                pts.add(i)
        # clusters of inland arid plots in 28-45 deg (8-connected)
        seen = set()
        for i in pts:
            if i in seen:
                continue
            st, n = [i], 0
            seen.add(i)
            while st:
                j = st.pop()
                n += 1
                for k in m.nb(j):
                    if k in pts and k not in seen:
                        seen.add(k)
                        st.append(k)
            cl["1-2" if n <= 2 else "3-6" if n <= 6 else "7+"] += 1
    out.append("### size %d: arid land (desert, dunes, salt flats, scrub, barren, badland) per band, mean per map" % size)
    out.append(md_table(["", ] + ["%d-%d" % (10 * b, 10 * b + 10) for b in range(5)],
                        [["all arid"] + ["%.0f" % (by[b] / nm) for b in range(5)], ["inland (no sea neighbour)"] + ["%.0f" % (inland[b] / nm) for b in range(5)]]))
    out.append("inland arid clusters in 28-45 deg, per map: " + ", ".join("%s plots: %.1f" % (k, cl[k] / nm) for k in ("1-2", "3-6", "7+")))
    out.append("")
open("out_arid.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
