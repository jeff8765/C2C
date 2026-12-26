# Per-map-size plot-count report for a C2C_Sol-style script.
# Usage: python report.py <script.py> [--scale 4|1] [--seed N] [--options 0,1,2] [--geom]
import sys
import math
from collections import Counter, OrderedDict

import sol_harness as H


def arg(name, default):
    if name in sys.argv:
        return sys.argv[sys.argv.index(name) + 1]
    return default


def main():
    path = sys.argv[1]
    scale = int(arg("--scale", "4"))
    seed = int(arg("--seed", "1"))
    options = [int(v) for v in arg("--options", "0").split(",")]
    script = H.load_script(path)
    print("SCRIPT:", path)
    print("scale: getGridSize cells x %d = plots   seed=%d" % (scale, seed))

    for option in options:
        print("\n" + "=" * 118)
        print("EARTH-SIZE OPTION %d (rEarth=%s)" % (option, {0: 0.42, 1: 0.48, 2: 0.36}[option]))
        print("=" * 118)
        results = []
        fast = "--fast" in sys.argv
        for size in range(8):
            results.append(H.run_map(script, size, option=option, seed=seed, scale=scale, do_extras=not fast))

        # ---- geometry table
        print("\n[A] Body discs: centre (plot coords), radius (plots), plots captured / lattice points an unclipped disc would hold")
        hdr = "%-8s" % "body" + "".join("%-22s" % ("%s %dx%d" % (H.SIZE_NAMES[r.size], r.W, r.H)) for r in results)
        print(hdr)
        names = [b[0] for b in results[0].geo.bodies]
        for n in names:
            line = "%-8s" % n
            for r in results:
                c = r.centres[n]
                got = len(r.body_plots[n])
                flag = ""
                if not c["centre_in_grid"]:
                    flag = "!OUT"
                line += "%-22s" % ("(%.1f,%.1f) r%.2f %d/%d%s" % (c["bx"], c["by"], c["r"], got, c["unclipped"], flag))
            print(line)

        # ---- zones
        print("\n[B] Zone plot counts")
        print("%-8s" % "zone" + "".join("%-12s" % H.SIZE_NAMES[r.size] for r in results))
        for z in ("EARTH", "RIM", "CIS", "INNER", "OUTER", "TNO"):
            print("%-8s" % z + "".join("%-12d" % r.zone_count[z] for r in results))
        print("%-8s" % "total" + "".join("%-12d" % (r.W * r.H) for r in results))

        # ---- terrain table
        print("\n[C] Plot counts per terrain type (space terrains; then Earth terrains aggregated)")
        all_terr = []
        for r in results:
            for t in r.terr_count:
                if t not in all_terr:
                    all_terr.append(t)
        earth_terr = set(n for n in H.TERRAIN_NAMES[:42])
        space_order = [n for n in H.TERRAIN_NAMES if n in all_terr and n not in earth_terr]
        # also list the four ice-giant types even when absent
        for must in ("TERRAIN_URANUS", "TERRAIN_UMBRIEL", "TERRAIN_NEPTUNE", "TERRAIN_TRITON"):
            if must not in space_order:
                space_order.append(must)
        print("%-30s" % "terrain" + "".join("%-10s" % H.SIZE_NAMES[r.size] for r in results))
        for t in space_order:
            print("%-30s" % t + "".join("%-10d" % r.terr_count.get(t, 0) for r in results))
        print("%-30s" % "(Earth land terrains)" + "".join("%-10d" % sum(v for (k, v) in r.terr_count.items() if k in earth_terr and not H.TERRAIN_IS_WATER[k]) for r in results))
        print("%-30s" % "(Earth water terrains)" + "".join("%-10d" % sum(v for (k, v) in r.terr_count.items() if k in earth_terr and H.TERRAIN_IS_WATER[k]) for r in results))
        if any("<-1 INVALID>" in r.terr_count for r in results):
            print("%-30s" % "<-1 INVALID>" + "".join("%-10d" % r.terr_count.get("<-1 INVALID>", 0) for r in results))

        # ---- sanity lines
        print("\n[D] Sanity")
        print("unknown terrain names resolved to -1 :", sorted(set(n for r in results for n in r.unknown_names)))
        print("plots inside 2+ body discs           :", [len(r.multi_body) for r in results])
        print("terrain/plot water-ness mismatches   :", [r.waterness_flips for r in results])
        print("mapRand calls by label (STANDARD)    :", dict(results[3].rand_calls))
        if fast:
            continue
        print("valid start plots (all zones)        :", [r.n_valid_starts for r in results])
        print("valid start plots outside EARTH zone :", [r.n_valid_starts - r.start_zone_count["EARTH"] for r in results])
        print("valid start plots on water/peak      :", [len(r.start_bad) for r in results])
        print("feature logic reached, by zone       :", [dict(r.feature_plots_by_zone) for r in results][:1], "(first size shown)")
        print("space-zone plots reaching feature gen:", [sum(v for (k, v) in r.feature_plots_by_zone.items() if k not in ("EARTH", "RIM")) for r in results])


if __name__ == "__main__":
    main()
