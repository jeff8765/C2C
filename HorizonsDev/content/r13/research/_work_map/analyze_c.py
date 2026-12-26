# Section C: glaciation parameter sets - plots changed per class, ice / tundra shares per thaw stage, start capacity
import collections
import sys
from common import maps, M, md_table, OCEAN, PEAK, HILLS, LAND
import glacial as GL

STAGES = (1.0, 0.8, 0.6, 0.4, 0.2, 0.0)
FOOD_T = {"TERRAIN_GRASSLAND": 2, "TERRAIN_LUSH": 3, "TERRAIN_PLAINS": 1, "TERRAIN_SCRUB": 1, "TERRAIN_TAIGA": 1,
          "TERRAIN_MARSH": 1, "TERRAIN_MUDDY": 1, "TERRAIN_LAKE": 2, "TERRAIN_LAKE_SHORE": 3}
FOOD_F = {"FEATURE_JUNGLE": -1, "FEATURE_SWAMP": -1, "FEATURE_FLOOD_PLAINS": 1, "FEATURE_OASIS": 3, "FEATURE_VERY_TALL_GRASS": 1}
POLAR = ("TERRAIN_ICE", "TERRAIN_PERMAFROST")
SPACING = 8          # smallest capital distance seen in the v3 proofs (polar_table.md: 8-12)


def view(m, st):
    pt = list(m.pt)
    ter = list(m.ter)
    ft = list(m.feat)
    for i, (p, t, f, c) in st.items():
        pt[i], ter[i], ft[i] = p, t, f
    return pt, ter, ft


def food(m, pt, ter, ft, i):
    if pt[i] == OCEAN:
        if ter[i] in ("TERRAIN_LAKE", "TERRAIN_LAKE_SHORE"):
            return FOOD_T[ter[i]]
        return 2 if (ter[i] or "").startswith("TERRAIN_COAST") or any(pt[k] != OCEAN for k in m.nb(i)) else 1
    if pt[i] == PEAK:
        return 0
    return max(0, FOOD_T.get(ter[i], 0) + FOOD_F.get(ft[i], 0))


def fat_cross(m, i):
    W = m.W
    x, y = i % W, i // W
    out = []
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) == 2 and abs(dy) == 2:
                continue
            xx, yy = x + dx, y + dy
            if 0 <= xx < W and 0 <= yy < m.H:
                out.append(yy * W + xx)
    return out


def good(m, pt, ter, i):
    """C2C_Sol.goodStartPlot + flat or hilly land"""
    if pt[i] == OCEAN or pt[i] == PEAK or ter[i] in POLAR:
        return False
    n = 0
    for k in m.nb(i):
        if pt[k] == OCEAN or pt[k] == PEAK or ter[k] in POLAR:
            continue
        n += 1
    return n >= 5


def starts_census(m, pt, ter, ft):
    zone = m.d["startZone"]
    cand = []
    for i in zone:
        if not good(m, pt, ter, i):
            continue
        f2 = sum(1 for k in fat_cross(m, i) if k != i and food(m, pt, ter, ft, k) >= 2)
        cand.append((f2, i))
    decent = [(f2, i) for (f2, i) in cand if f2 >= 8]
    decent.sort(reverse=True)
    picked = []
    W = m.W
    for f2, i in decent:
        if all(max(abs(i % W - j % W), abs(i // W - j // W)) >= SPACING for j in picked):
            picked.append(i)
    return len(cand), len(decent), len(picked)


def main():
    size = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    ms = [M(d) for d in maps(size)]
    out = []
    for pname in GL.PARAMS:
        cls_tot = collections.Counter()
        stage_rows = collections.defaultdict(lambda: collections.Counter())
        for m in ms:
            g = GL.Glacier(m, pname)
            for f in STAGES:
                st = g.state(f)
                pt, ter, ft = view(m, st)
                land = [i for i in m.earth if pt[i] != OCEAN]
                c = stage_rows[f]
                c["land"] += len(land)
                c["ice"] += sum(1 for i in land if ter[i] == "TERRAIN_ICE")
                c["cold"] += sum(1 for i in land if ter[i] in ("TERRAIN_ICE", "TERRAIN_PERMAFROST", "TERRAIN_TUNDRA", "TERRAIN_JAGGED"))
                c["changed"] += len(st)
                c["shelf"] += sum(1 for v in st.values() if v[3] == "shelf")
                c["lakes"] += sum(1 for v in st.values() if v[3] in ("pluvial lake", "green lake"))
                a, b, n = starts_census(m, pt, ter, ft)
                c["cand"] += a
                c["decent"] += b
                c["cap"] += n
                c["capmin"] = min(c["capmin"] or 999, n)
                if f == 1.0:
                    for v in st.values():
                        cls_tot[v[3]] += 1
        nm = float(len(ms))
        out.append("### %s %s (size %d, mean per map over %d maps)\n" % (pname, GL.PARAMS[pname], size, len(ms)))
        out.append("Plots changed at the glacial maximum, by class: " + ", ".join("%s %.0f" % (k, v / nm) for k, v in cls_tot.most_common()) + "\n")
        rows = []
        for f in STAGES:
            c = stage_rows[f]
            rows.append(["%.1f" % f, "%.0f" % (c["changed"] / nm), "%.0f" % (c["land"] / nm), "%.1f" % (100.0 * c["ice"] / c["land"]),
                         "%.1f" % (100.0 * c["cold"] / c["land"]), "%.0f" % (c["shelf"] / nm), "%.0f" % (c["lakes"] / nm),
                         "%.0f" % (c["cand"] / nm), "%.0f" % (c["decent"] / nm), "%.1f" % (c["cap"] / nm), c["capmin"]])
        out.append(md_table(["glacial fraction f", "plots differing from baseline", "Earth land", "ice % of land",
                             "ice+permafrost+tundra+jagged %", "dry shelf", "pluvial / green lakes", "good start plots",
                             "good + >= 8 two-food tiles", "starts packable at spacing 8 (mean)", "(min over maps)"], rows))
        out.append("")
    open("out_c_s%d.md" % size, "w").write("\n".join(out) + "\n")
    print("ok")


if __name__ == "__main__":
    main()
