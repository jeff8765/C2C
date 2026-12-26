# Python 3.  The per-world-size tables in one place:  python summary_tables.py  -> summary_tables.txt
# Sources: layout_tables.json (geometry, no dice) and out_cross_py24.txt (the maps generated inside
# python24.dll with seed 1, medium sea level, temperate climate, "Standard Earth").
import json
import os

import host3

HERE = os.path.dirname(os.path.abspath(__file__))
SIZES = ["Duel", "Tiny", "Small", "Standard", "Large", "Huge", "Giant", "Gigantic"]
OPTIONS = ["Standard Earth", "Large Earth", "Small Earth"]
V1 = {"Duel": 20736, "Tiny": 28224, "Small": 36864, "Standard": 50176, "Large": 65536, "Huge": 82944, "Giant": 102400, "Gigantic": 123904}


def main():
    t = json.load(open(os.path.join(HERE, "layout_tables.json")))
    runs = host3.parse_runs(os.path.join(HERE, "out_cross_py24.txt"))
    base = {}
    for r in runs:
        if r["job.seed"] == "1" and r["job.option"] == "0" and r["job.mode"] == "model" and r["job.sealevel"] == "2" and r["job.climate"] == "0":
            base.setdefault(int(r["job.size"]), r)
    out = []
    w = out.append

    w("1. GRID AND EARTH  (Earth disc = land-capable zone + ocean rim; normal map = the mod's own grid for that world size)")
    w("%-9s %5s %9s %8s %9s %6s | %-26s %-26s %-26s" % ("size", "cells", "grid", "plots", "v1 plots", "% v1", "Standard Earth", "Large Earth", "Small Earth"))
    by = {}
    for r in t:
        by.setdefault(r["size"], {})[r["option"]] = r
    for s in SIZES:
        r0 = by[s]["Standard Earth"]
        cells = r0["W"] // 4
        cols = []
        for o in OPTIONS:
            r = by[s][o]
            cols.append("%6d = %5.1f%% (r %.3f)" % (r["earthDisc"], r["earthDiscVsNormal"], r["rings"]["rEarth"]))
        w("%-9s %5d %9s %8d %9d %6.1f | %-26s %-26s %-26s" % (s, cells, "%dx%d" % (r0["W"], r0["H"]), r0["plots"], V1[s], r0["shareOfV1"], cols[0], cols[1], cols[2]))
    w("   (Earth disc plots = share of a normal map of that world size; r = disc radius as a share of half the grid)")
    w("")

    kinds = ["EARTH", "RIM", "ORBIT", "CIS", "INNER", "NEA", "BELT", "OUTER", "TNO", "OORT", "BODY"]
    for o in OPTIONS:
        w("2. PLOTS PER ZONE, %s  (INNER, NEA and BELT are all inner-system terrain; BODY = Sun, Moon, planets, moons)" % o)
        w("%-9s %7s | %s" % ("size", "plots", " ".join("%6s" % k for k in kinds)))
        for s in SIZES:
            r = by[s][o]
            w("%-9s %7d | %s" % (s, r["plots"], " ".join("%6d" % r["kinds"][k] for k in kinds)))
        w("")

    order = ["SUN", "MOON", "MERCURY", "VENUS", "MARS", "JUPITER", "SATURN", "URANUS", "NEPTUNE", "IO", "EUROPA", "GANYMEDE", "CALLISTO",
             "TITAN", "ENCELADUS", "UMBRIEL", "TRITON"]
    for o in OPTIONS:
        w("3. PLOTS PER BODY, %s" % o)
        w("%-9s | %s" % ("size", " ".join("%4s" % k[:4] for k in order)))
        for s in SIZES:
            b = dict((x["name"], x["plots"]) for x in by[s][o]["bodies"])
            w("%-9s | %s" % (s, " ".join("%4d" % b[k] for k in order)))
        w("")

    w("4. FIXED EXTRAS, Standard Earth")
    w("%-9s %-11s %-13s %-8s %-15s %-12s %-11s %-9s" % ("size", "ring S / U", "small moons", "methane", "Titan city r.", "Mars ice", "start zone", "to space"))
    for s in SIZES:
        r = by[s]["Standard Earth"]
        rg = r["rings_"]
        radius = r["titanHoldsCityRadius3"] and 3 or 2
        w("%-9s %-11s %-13s %-8d %-15d %-12s %-11d %-9d" % (
            s, "%d / %d" % (rg["SATURN"]["ring"], rg["URANUS"]["ring"]),
            "/".join(str(rg[g]["smallMoons"]) for g in ("JUPITER", "SATURN", "URANUS", "NEPTUNE")),
            r["methaneSeas"], radius, "%d (%.0f%%)" % (r["marsIce"]["plots"], r["marsIce"]["share"]), r["startZone"], r["startZoneToSpace"]))
    w("   (ring = planetary-ring plots around Saturn / Uranus; small moons J/S/U/N; Titan city r. = rings a city at Titan's centre can work")
    w("    entirely on Titan; start zone = plots where a capital may go; to space = plots from the start zone to the nearest space plot)")
    w("")

    terr = ["TERRAIN_ORBIT", "TERRAIN_CISLUNAR_SPACE", "TERRAIN_INNER_SOLAR_SYSTEM", "TERRAIN_OUTER_SOLAR_SYSTEM", "TERRAIN_TRANSNEPTUNIAN_SPACE",
            "TERRAIN_ASTEROID_SURFACE", "TERRAIN_KUIPER_BELT_OBJECT", "TERRAIN_SUN", "TERRAIN_MERCURY",
            "TERRAIN_VENUS", "TERRAIN_VENUS_LOWLANDS", "TERRAIN_VENUS_HIGHLANDS",
            "TERRAIN_LUNAR_REGOLITH", "TERRAIN_LUNAR_MARE", "TERRAIN_LUNAR_HIGHLAND", "TERRAIN_LUNAR_RILLE", "TERRAIN_LUNAR_DOME",
            "TERRAIN_MARTIAN_PLAINS", "TERRAIN_MARTIAN_BARREN", "TERRAIN_MARTIAN_ROCKY", "TERRAIN_MARTIAN_PERMAFROST",
            "TERRAIN_MARTIAN_ICE", "TERRAIN_MARTIAN_DESERT", "TERRAIN_MARTIAN_DUNES",
            "TERRAIN_JUPITER", "TERRAIN_IO", "TERRAIN_EUROPA", "TERRAIN_GANYMEDE", "TERRAIN_CALLISTO",
            "TERRAIN_SATURN", "TERRAIN_TITAN", "TERRAIN_METHANE_OCEAN", "TERRAIN_ENCELADUS",
            "TERRAIN_URANUS", "TERRAIN_UMBRIEL", "TERRAIN_NEPTUNE", "TERRAIN_TRITON"]
    w("5. PLOTS PER TERRAIN (maps generated inside python24.dll: seed 1, Standard Earth, medium sea level, temperate)")
    w("%-30s %s" % ("terrain", " ".join("%8s" % s for s in SIZES)))
    for name in terr:
        w("%-30s %s" % (name.replace("TERRAIN_", ""), " ".join("%8s" % base[i].get("terrain." + name, "0") for i in range(8))))
    w("%-30s %s" % ("(Earth land)", " ".join("%8s" % base[i]["earth.landFinal"] for i in range(8))))
    w("%-30s %s" % ("(Earth water incl. rim)", " ".join("%8d" % (int(base[i]["earth.disc"]) - int(base[i]["earth.landFinal"])) for i in range(8))))
    w("%-30s %s" % ("(Earth land % of disc)", " ".join("%8.1f" % (int(base[i]["earth.landShareFinalPermille"]) / 10.0) for i in range(8))))
    w("")

    feats = ["FEATURE_ASTEROIDS@NEA", "FEATURE_ASTEROIDS@BELT", "FEATURE_ASTEROIDS@OUTER", "FEATURE_ASTEROIDS@TNO", "FEATURE_PLANETARY_RING@OUTER",
             "FEATURE_SMALL_MOON@OUTER", "FEATURE_SEDNOID@TNO", "FEATURE_OORT_CLOUD@OORT", "FEATURE_CRATER_SMALL@BODY", "FEATURE_CRATER_MEDIUM@BODY",
             "FEATURE_CRATER_LARGE@BODY"]
    w("6. SPACE FEATURES (same maps), feature@zone")
    w("%-30s %s" % ("feature", " ".join("%8s" % s for s in SIZES)))
    for name in feats:
        w("%-30s %s" % (name.replace("FEATURE_", ""), " ".join("%8s" % base[i].get("feature." + name, "0") for i in range(8))))
    w("")

    w("7. RIVERS, LAKES, STARTS (same maps)")
    rows = [("river edges on Earth", "rivers.edgesEarth.final"), ("river edges in space after the DLL's pass", "rivers.edgesSpace.afterDllRiverPass"),
            ("river edges in space at the end", "rivers.edgesSpace.final"), ("lakes made (Earth only)", "lakes.madeByScript"),
            ("civilizations placed", "job.players"), ("smallest distance between capitals", "starts.minStepDistance"),
            ("DLL start range without modifier", "starts.dllRangeWithoutModifier"), ("DLL start range with the script's modifier", "starts.dllRange"),
            ("map edge latitude (rescaled XML)", "latitude.top")]
    w("%-44s %s" % ("", " ".join("%8s" % s for s in SIZES)))
    for (label, key) in rows:
        w("%-44s %s" % (label, " ".join("%8s" % base[i].get(key, "-") for i in range(8))))
    with open(os.path.join(HERE, "summary_tables.txt"), "w", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
