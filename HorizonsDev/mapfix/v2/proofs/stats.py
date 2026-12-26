# Python 3.  Aggregates driver result files over many seeds:  python stats.py <result file> [<result file> ...]
# -> stats_report.txt : minimum / maximum of every count that matters, per world size and Earth option,
#    and the sum of every "check." line (each must be zero or empty in every run).
import os
import sys

import host3

SIZES = ["Duel", "Tiny", "Small", "Standard", "Large", "Huge", "Giant", "Gigantic"]
OPTIONS = ["Standard Earth", "Large Earth", "Small Earth"]

# what the script promises on every map, with the minimum count asked for
TERRAIN_MIN = {
    "TERRAIN_ORBIT": 20, "TERRAIN_CISLUNAR_SPACE": 100, "TERRAIN_INNER_SOLAR_SYSTEM": 100, "TERRAIN_OUTER_SOLAR_SYSTEM": 100,
    "TERRAIN_TRANSNEPTUNIAN_SPACE": 20, "TERRAIN_ASTEROID_SURFACE": 6, "TERRAIN_KUIPER_BELT_OBJECT": 4,
    "TERRAIN_LUNAR_REGOLITH": 2, "TERRAIN_LUNAR_MARE": 2, "TERRAIN_LUNAR_HIGHLAND": 2, "TERRAIN_LUNAR_RILLE": 2, "TERRAIN_LUNAR_DOME": 1,
    "TERRAIN_SUN": 20, "TERRAIN_MERCURY": 5, "TERRAIN_VENUS": 2, "TERRAIN_VENUS_LOWLANDS": 2, "TERRAIN_VENUS_HIGHLANDS": 2,
    "TERRAIN_MARTIAN_ICE": 2, "TERRAIN_MARTIAN_PLAINS": 2, "TERRAIN_MARTIAN_BARREN": 2, "TERRAIN_MARTIAN_ROCKY": 1,
    "TERRAIN_MARTIAN_PERMAFROST": 1, "TERRAIN_MARTIAN_DESERT": 1, "TERRAIN_MARTIAN_DUNES": 1,
    "TERRAIN_JUPITER": 20, "TERRAIN_SATURN": 20, "TERRAIN_URANUS": 20, "TERRAIN_NEPTUNE": 20,
    "TERRAIN_IO": 5, "TERRAIN_EUROPA": 5, "TERRAIN_GANYMEDE": 9, "TERRAIN_CALLISTO": 9,
    "TERRAIN_TITAN": 19, "TERRAIN_METHANE_OCEAN": 2, "TERRAIN_ENCELADUS": 5, "TERRAIN_UMBRIEL": 9, "TERRAIN_TRITON": 9,
}
FEATURE_MIN = {
    "FEATURE_ASTEROIDS@NEA": 4, "FEATURE_ASTEROIDS@BELT": 8, "FEATURE_ASTEROIDS@OUTER": 4, "FEATURE_ASTEROIDS@TNO": 4,
    "FEATURE_OORT_CLOUD@OORT": 16, "FEATURE_SEDNOID@TNO": 4, "FEATURE_PLANETARY_RING@OUTER": 30, "FEATURE_SMALL_MOON@OUTER": 12,
    "FEATURE_CRATER_SMALL@BODY": 1, "FEATURE_CRATER_MEDIUM@BODY": 1,
}


def num(r, key, default=0):
    v = r.get(key)
    if v is None or v == "":
        return default
    return int(v)


def main():
    runs = []
    for path in sys.argv[1:]:
        got = host3.parse_runs(path)
        runs.extend(got)
    out = []
    out.append("%d runs from %s" % (len(runs), ", ".join(os.path.basename(p) for p in sys.argv[1:])))
    exc = [r for r in runs if r["EXCEPTION"]]
    out.append("runs that ended in an exception: %d" % len(exc))
    for r in exc[:5]:
        out.append("  " + r["EXCEPTION"].replace("\n", "\n  "))
    runs = [r for r in runs if not r["EXCEPTION"]]

    # 1. every check line, summed over all runs
    out.append("")
    out.append("CHECKS (sum over all runs; every one must be 0 / empty):")
    checks = {}
    for r in runs:
        for k, v in r.items():
            if k.startswith("check."):
                if v not in ("", "0"):
                    try:
                        checks[k] = checks.get(k, 0) + int(v)
                    except ValueError:
                        checks[k] = str(checks.get(k, "")) + " " + v
                else:
                    checks.setdefault(k, 0)
    failed = 0
    for k in sorted(checks):
        out.append("  %-42s %s" % (k, checks[k]))
        if checks[k] not in (0, ""):
            failed += 1

    # 2. promised terrains and features: minimum over all runs
    out.append("")
    out.append("PROMISED TERRAINS (fewest plots on any map / required minimum):")
    for t in sorted(TERRAIN_MIN):
        lo = min(num(r, "terrain." + t) for r in runs)
        hi = max(num(r, "terrain." + t) for r in runs)
        flag = lo >= TERRAIN_MIN[t] and "ok" or "FAIL"
        if flag == "FAIL":
            failed += 1
        out.append("  %-32s min %5d  max %5d   required >= %-3d %s" % (t, lo, hi, TERRAIN_MIN[t], flag))
    out.append("")
    out.append("PROMISED FEATURES (fewest on any map / required minimum), feature@zone:")
    for t in sorted(FEATURE_MIN):
        lo = min(num(r, "feature." + t) for r in runs)
        hi = max(num(r, "feature." + t) for r in runs)
        flag = lo >= FEATURE_MIN[t] and "ok" or "FAIL"
        if flag == "FAIL":
            failed += 1
        out.append("  %-32s min %5d  max %5d   required >= %-3d %s" % (t, lo, hi, FEATURE_MIN[t], flag))
    lo = min(num(r, "feature.FEATURE_CRATER_SMALL@BODY") + num(r, "feature.FEATURE_CRATER_MEDIUM@BODY") + num(r, "feature.FEATURE_CRATER_LARGE@BODY") for r in runs)
    out.append("  %-32s min %5d" % ("craters of any size on the Moon", lo))

    # 3. per size and option
    out.append("")
    out.append("PER WORLD SIZE AND EARTH OPTION (min..max over the seeds):")
    head = "%-9s %-14s %4s | %-11s %-9s %-9s %-11s | %-9s %-9s %-7s | %-7s %-9s %-7s | %-9s %-9s %-7s %-5s" % (
        "size", "option", "runs", "land % disc", "hills %", "peaks %", "start land", "riv.Earth", "riv.space", "lakes",
        "areas", "largest %", "methane", "asteroids", "Oort", "sednoid", "start")
    out.append(head)
    groups = {}
    for r in runs:
        groups.setdefault((int(r["job.size"]), int(r["job.option"])), []).append(r)

    def rng(vals, fmt="%d"):
        lo, hi = min(vals), max(vals)
        if lo == hi:
            return fmt % lo
        return (fmt + ".." + fmt) % (lo, hi)

    for key in sorted(groups):
        g = groups[key]
        land = [num(r, "earth.landShareFinalPermille") / 10.0 for r in g]
        hills = [100.0 * num(r, "earth.hills") / max(1, num(r, "earth.landFinal")) for r in g]
        peaks = [100.0 * num(r, "earth.peaks") / max(1, num(r, "earth.landFinal")) for r in g]
        largest = []
        for r in g:
            a = [int(v) for v in r["earth.biggestAreas"].split(",") if v]
            largest.append(100.0 * a[0] / max(1, num(r, "earth.landFinal")))
        starts = [num(r, "starts.minStepDistance", -1) for r in g if "starts.minStepDistance" in r]
        out.append("%-9s %-14s %4d | %-11s %-9s %-9s %-11s | %-9s %-9s %-7s | %-7s %-9s %-7s | %-9s %-9s %-7s %-5s" % (
            SIZES[key[0]], OPTIONS[key[1]], len(g),
            rng(land, "%.1f"), rng(hills, "%.0f"), rng(peaks, "%.0f"), rng([num(r, "earth.startZoneOpen") for r in g]),
            rng([num(r, "rivers.edgesEarth.final") for r in g]), rng([num(r, "rivers.edgesSpace.final") for r in g]),
            rng([num(r, "lakes.madeByScript") for r in g]),
            rng([num(r, "earth.landAreas") for r in g]), rng(largest, "%.0f"), rng([num(r, "titan.methaneSeas") for r in g]),
            rng([num(r, "featuretotal.FEATURE_ASTEROIDS") for r in g]), rng([num(r, "featuretotal.FEATURE_OORT_CLOUD") for r in g]),
            rng([num(r, "featuretotal.FEATURE_SEDNOID") for r in g]), starts and rng(starts) or "-"))
    out.append("  (riv.Earth / riv.space = river edges left on Earth / outside Earth at the end; start = smallest distance between two capitals)")

    # 4. land share by sea level (the option changes the target on purpose)
    out.append("")
    out.append("EARTH LAND SHARE OF THE DISC BY SEA LEVEL (target 33% - sea level change, i.e. 47 / 40 / 33 / 26 %):")
    by_sea = {}
    for r in runs:
        by_sea.setdefault(int(r["job.sealevel"]), []).append(num(r, "earth.landShareGeneratedPermille") / 10.0)
    for s in sorted(by_sea):
        v = by_sea[s]
        out.append("  sea level %d: %4d maps, land as generated %.1f%% .. %.1f%%" % (s, len(v), min(v), max(v)))
    final = [num(r, "earth.landShareFinalPermille") / 10.0 for r in runs if int(r["job.sealevel"]) == 2]
    if final:
        out.append("  medium sea level, after lakes: %.1f%% .. %.1f%% over %d maps" % (min(final), max(final), len(final)))

    # 5. the DLL river pass before the script's addLakes
    out.append("")
    v = [num(r, "rivers.edgesSpace.afterDllRiverPass") for r in runs]
    out.append("river edges the DLL's own river pass drew outside Earth: %d .. %d per map; left after the script's addLakes: %d .. %d"
               % (min(v), max(v), min(num(r, "rivers.edgesSpace.afterAddLakes") for r in runs), max(num(r, "rivers.edgesSpace.afterAddLakes") for r in runs)))
    v1 = [num(r, "rivers.edgesEarth.afterDllRiverPass") for r in runs]
    v2 = [num(r, "rivers.edgesEarth.afterAddLakes") for r in runs]
    out.append("river edges on Earth: %d .. %d as drawn, %d .. %d after the lakes (the DLL removes an edge where a lake lands next to it); maps with no river on Earth: %d"
               % (min(v1), max(v1), min(v2), max(v2), len([1 for x in v2 if x == 0])))

    # 6. start placement
    out.append("")
    modes = {}
    for r in runs:
        if "starts.plots" in r:
            modes.setdefault(r["job.mode"], []).append(r)
    for m in sorted(modes):
        g = modes[m]
        out.append("start placement, found values = %s: %d maps, %d capitals asked for, %d bad, all distinct: %s, smallest distance between two capitals %d .. %d"
                   % (m, len(g), sum(int(r["job.players"]) for r in g), sum(num(r, "check.badStarts") for r in g),
                      all(num(r, "starts.distinct") == int(r["job.players"]) for r in g),
                      min(num(r, "starts.minStepDistance") for r in g), max(num(r, "starts.minStepDistance") for r in g)))
    rr = [(num(r, "starts.dllRangeWithoutModifier"), num(r, "starts.dllRange"), int(r["job.size"])) for r in runs if "starts.dllRange" in r]
    for size in range(8):
        v = [x for x in rr if x[2] == size]
        if v:
            out.append("  %-9s DLL start range without the script's modifier %d..%d, with it %d..%d"
                       % (SIZES[size], min(x[0] for x in v), max(x[0] for x in v), min(x[1] for x in v), max(x[1] for x in v)))

    out.append("")
    out.append(failed == 0 and not exc and "RESULT: all checks zero, every promised terrain and feature present on every map"
               or "RESULT: FAIL (%d)" % (failed + len(exc)))
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stats_report.txt"), "w", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
