# Sections E and F: (E) clamping a pass that runs after the start plots exist; (F) Act II margins on the baseline
import collections
from common import maps, M, md_table, OCEAN, PEAK, HILLS
import glacial as GL

ms = [M(d) for d in maps(6)]
nm = float(len(ms))
out = []
ROWDEG = None

# ---------------- E: the G2L glacial maximum laid over a map whose 16 capitals already exist
rows = []
for N in (2, 3, 4, 5):
    inside = 0
    total = 0
    starts_hit = 0
    starts_cold = 0
    for m in ms:
        starts = m.d["starts"]["16"]
        st = GL.Glacier(m, "G2L lobed").state(1.0)
        total += len(st)
        W = m.W
        near = set()
        for s in starts:
            for i in st:
                if max(abs(i % W - s % W), abs(i // W - s // W)) <= N:
                    near.add(i)
            if any(max(abs(i % W - s % W), abs(i // W - s // W)) <= N for i in st):
                starts_hit += 1
            if any(st[i][1] in ("TERRAIN_ICE", "TERRAIN_PERMAFROST") and max(abs(i % W - s % W), abs(i // W - s // W)) <= N for i in st):
                starts_cold += 1
        inside += len(near)
    rows.append([N, "%.0f" % (total / nm), "%.0f" % (inside / nm), "%.1f" % (100.0 * inside / total), "%.1f" % (starts_hit / nm), "%.1f" % (starts_cold / nm)])
out.append("### E: G2L maximum over a Giant map with 16 capitals placed first (mean per map)\n")
out.append(md_table(["clamp radius N", "plots the pass would change", "of them within N of a capital", "%", "capitals with any change within N", "capitals with new ice / permafrost within N"], rows))

# where the 16 capitals sit (nominal latitude) on the Holocene map
lat = collections.Counter()
for m in ms:
    for s in m.d["starts"]["16"]:
        lat[min(8, int(m.deg(s) // 10))] += 1
out.append("\nCapitals (16 civs, emulator start finder) per 10-degree band, all 8 maps: " + ", ".join("%d-%d: %d" % (10 * b, 10 * b + 10, lat[b]) for b in range(9)))

# ---------------- F: Act II margins measured on the Holocene map
out.append("\n### F: Act II margin plots on the Holocene map (mean per Giant map)\n")
rows = []
for m in ms:
    pass
row_deg = 90.0 / (ms[0].rpl)
for k in (1, 2):
    for sign, name in ((1, "colder"), (-1, "warmer")):
        n_cold = 0
        n_tree = 0
        for m in ms:
            d = sign * k * row_deg
            for i in m.earth:
                if m.pt[i] == OCEAN:
                    continue
                lat = m.deg(i)
                if GL.band(lat, d) != GL.band(lat, 0.0):
                    n_cold += 1
                # tree line: the poleward edge of forest = the taiga / tundra line (TAIGA..TUNDRA band holds the forests)
                if (lat >= GL.TUNDRA - d) != (lat >= GL.TUNDRA):
                    n_tree += 1
        rows.append(["%d row%s %s" % (k, "s" if k > 1 else "", name), "%.0f" % (n_cold / nm), "%.0f" % (n_tree / nm)])
out.append("One row at Giant = %.2f nominal degrees.\n" % row_deg)
out.append(md_table(["shift", "land plots whose cold band changes (all four lines)", "land plots crossing the tundra line (tree line)"], rows))

ARID = ("TERRAIN_DESERT", "TERRAIN_DUNES", "TERRAIN_SALT_FLATS", "TERRAIN_SCRUB", "TERRAIN_BARREN", "TERRAIN_BADLAND")
c = collections.Counter()
for m in ms:
    arid = set(i for i in m.earth if m.pt[i] != OCEAN and m.ter[i] in ARID)
    landw = set(i for i in m.earth if m.pt[i] != OCEAN and m.pt[i] != PEAK and m.deg(i) < GL.TAIGA)
    c["arid"] += len(arid)
    edge_in = set(i for i in arid if any(k in landw and k not in arid for k in m.nb(i)))
    c["arid edge (arid next to non-arid)"] += len(edge_in)
    ring1 = set(k for i in arid for k in m.nb(i) if k in landw and k not in arid)
    c["non-arid ring 1 (would dry first)"] += len(ring1)
    ring2 = set(k for i in ring1 for k in m.nb(i) if k in landw and k not in arid and k not in ring1)
    c["non-arid ring 2"] += len(ring2)
    lakes = set(i for i in m.disc if m.pt[i] == OCEAN and m.lake[i])
    c["lake plots"] += len(lakes)
    c["land next to a lake (lake could grow)"] += len(set(k for i in lakes for k in m.nb(i) if m.pt[k] != OCEAN and k in m.earth))
    wet = set(i for i in m.earth if m.pt[i] != OCEAN and (m.ter[i] in ("TERRAIN_MARSH", "TERRAIN_MUDDY") or m.feat[i] in ("FEATURE_SWAMP", "FEATURE_PEAT_BOG", "FEATURE_FLOOD_PLAINS")))
    c["marsh / muddy / swamp / bog / flood plains"] += len(wet)
    c["land next to them"] += len(set(k for i in wet for k in m.nb(i) if m.pt[k] != OCEAN and k in m.earth and k not in wet))
    polarw = set(i for i in m.disc if m.pt[i] == OCEAN and not m.lake[i] and (m.ter[i] or "").endswith("_POLAR"))
    c["polar water (sea ice possible: FEATURE_ICE)"] += len(polarw)
    c["polar water within 2 rows of the 66.5 deg line"] += sum(1 for i in polarw if m.deg(i) < 66.5 + 2 * row_deg)
    c["temperate water within 2 rows below that line"] += sum(1 for i in m.disc if m.pt[i] == OCEAN and not m.lake[i] and 66.5 - 2 * row_deg <= m.deg(i) < 66.5)
    c["river-side land in 0-50 deg"] += sum(1 for i in m.earth if m.pt[i] != OCEAN and (m.d["nOf"][i] or m.d["wOf"][i]) and m.deg(i) < 50)
out.append("\n" + md_table(["margin", "plots per map"], [[k, "%.0f" % (v / nm)] for k, v in c.items()]))
open("out_ef.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
