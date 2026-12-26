# Section A: Earth census and terrain / feature per 10-degree band (nominal degrees = script latitude x 90)
import collections
import sys
from common import maps, M, md_table, OCEAN, PEAK, HILLS

out = []


def census(size, label):
    ms = [M(d) for d in maps(size)]
    rows = []
    for m in ms:
        land = [i for i in m.earth if m.pt[i] != OCEAN]
        water = [i for i in m.disc if m.pt[i] == OCEAN]
        lake = [i for i in water if m.lake[i]]
        coast = [i for i in water if not m.lake[i] and any(m.pt[k] != OCEAN for k in m.nb(i))]
        ocean = len(water) - len(lake) - len(coast)
        rows.append((m.d["seed"], len(m.disc), len(m.earth), len(land), sum(1 for i in land if m.pt[i] == HILLS),
                     sum(1 for i in land if m.pt[i] == PEAK), len(coast), ocean, len(lake),
                     sum(1 for i in land if m.d["nOf"][i] or m.d["wOf"][i])))
    out.append("### %s (%d maps, medium sea level, temperate)\n" % (label, len(ms)))
    head = ["seed", "disc", "land-capable", "land", "hills", "peaks", "coast (sea next to land)", "open water", "lake plots", "land plots with a river edge"]
    out.append(md_table(head, rows))
    d0 = ms[0].d
    out.append("\ngrid %dx%d, Earth centre (%.1f, %.1f), disc radius %.1f plots, land-capable radius %.1f plots, engine latitude top/bottom %d/%d\n"
               % (d0["W"], d0["H"], d0["cx"], d0["cy"], d0["rEarth"] * d0["ry"], d0["rLand"] * d0["ry"], d0["top"], d0["bottom"]))
    return ms


def bands(ms, label):
    nm = float(len(ms))
    B = range(9)
    terr = collections.defaultdict(lambda: [0] * 9)
    feat = collections.defaultdict(lambda: [0] * 9)
    base = collections.defaultdict(lambda: [0] * 9)
    englat = [set() for _ in B]
    rows_in = [set() for _ in B]
    for m in ms:
        for i in m.disc:
            b = m.band(i)
            englat[b].add(m.d["lat"][i])
            rows_in[b].add(i // m.W)
            base["disc"][b] += 1
            if m.pt[i] == OCEAN:
                base["lake" if m.lake[i] else "sea"][b] += 1
                if m.feat[i]:
                    feat["(water) " + m.feat[i]][b] += 1
                continue
            base["land"][b] += 1
            terr[m.ter[i]][b] += 1
            if m.pt[i] == HILLS:
                base["hills"][b] += 1
            if m.pt[i] == PEAK:
                base["peaks"][b] += 1
            if m.feat[i]:
                feat[m.feat[i]][b] += 1
    head = ["per map (mean)"] + ["%d-%d" % (10 * b, 10 * b + 10) for b in B]
    rows = [["rows of the disc (per half)"] + [len(rows_in[b]) // 2 for b in B]]
    rows.append(["engine latitude (CyPlot.getLatitude)"] + ["%d-%d" % (min(englat[b]), max(englat[b])) if englat[b] else "-" for b in B])
    for k in ("disc", "sea", "lake", "land", "hills", "peaks"):
        rows.append([k] + ["%.0f" % (base[k][b] / nm) for b in B])
    for k in sorted(terr, key=lambda k: -sum(terr[k])):
        rows.append([k.replace("TERRAIN_", "")] + ["%.0f" % (terr[k][b] / nm) for b in B])
    for k in sorted(feat, key=lambda k: -sum(feat[k])):
        if sum(feat[k]) / nm < 1:
            continue
        rows.append([k.replace("FEATURE_", "f:")] + ["%.0f" % (feat[k][b] / nm) for b in B])
    out.append("### %s: plots per 10-degree band (both hemispheres together)\n" % label)
    out.append(md_table(head, rows))
    out.append("")


g = census(6, "Giant 164x164")
s = census(3, "Standard 124x124")
bands(g, "Giant")
bands(s, "Standard")
# where the bands start (script latitude fraction): ice / permafrost / tundra / taiga for temperate climate
out.append("MGU thresholds (temperate): ice 0.70 (63 deg), permafrost 0.633 (57 deg), tundra 0.60 (54 deg), taiga 0.55 (49.5 deg)")
open("out_a.md", "w").write("\n".join(out) + "\n")
print("ok")
