# -*- coding: utf-8 -*-
"""Batch TR: census of the Earth disc of emulated C2C_Sol maps - what terrain / relief / feature combinations exist,
how many plots each has and how many of them are still free when the placement reaches order 9 (after every live
map resource).  Uses the engine researcher's offline port (content\\r7\\bonus_probe\\sim_bonus.py) read-only.

    python census.py [size] [seeds]         e.g.  python census.py 3 1-6     -> census_size3.tsv in this folder
"""
import collections
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
PROBE = os.path.join(HZ, "content", "r7", "bonus_probe")
sys.path.insert(0, PROBE)
import sim_bonus as sb  # noqa: E402


def main():
    size = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    seeds = sb.parse_seeds(sys.argv[2]) if len(sys.argv) > 2 else [1, 2, 3, 4]
    players = {0: 2, 1: 4, 2: 6, 3: 8, 4: 10, 5: 12, 6: 14, 7: 16}[size]
    bonuses = sb.load_bonuses(None)
    tot = collections.Counter()
    free = collections.Counter()
    lat = collections.defaultdict(collections.Counter)
    for s in seeds:
        ns = sb.host3.namespace("stubdata.py")
        ns["install_modules"](ns["LOAD"], sb.host3.MGU_COPY)
        script = ns["load_script"](ns["LOAD"], sb.SCRIPT)
        rng = sb.random.Random(s * 7919 + 13)
        stats = {}
        snap = {}

        class Sink(object):
            def write(self, x):
                pass

            def flush(self):
                pass

        def hook(stage):
            if stage == "features":
                sb.add_bonuses(ns, bonuses, rng, players, stats)
                G = ns["G"]
                snap["terrain"] = list(G.terrain)
                snap["feature"] = list(G.feature)
                snap["plot"] = list(G.plotType)
                snap["bonus"] = list(G.bonus)

        old = sys.stdout
        sys.stdout = Sink()
        try:
            ns["generate_map"](script, size, 0, s, 0, 2, players, hook)
        finally:
            sys.stdout = old
        G = ns["G"]
        geo = script.getGeometry()
        T = ns["TERRAINS"]
        F = ns["FEATURES"]
        names = {ns["PLOT_PEAK"]: "peak", ns["PLOT_HILLS"]: "hill", ns["PLOT_LAND"]: "flat", ns["PLOT_OCEAN"]: "water"}
        for i in list(geo.earthPlots) + list(geo.rimPlots):
            t = T[snap["terrain"][i]][0][8:]
            f = F[snap["feature"][i]][0][8:] if snap["feature"][i] >= 0 else "-"
            p = names[snap["plot"][i]]
            key = (t, p, f)
            tot[key] += 1
            if snap["bonus"][i] == -1:
                free[key] += 1
            lat[key][ns["latitude"](i)] += 1
        sys.stderr.write("seed %d done\n" % s)
    n = float(len(seeds))
    out = os.path.join(HERE, "census_size%d.tsv" % size)
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("terrain\trelief\tfeature\tplots_per_map\tfree_at_order9\tlatitudes(lat:plots)\n")
        for key, v in sorted(tot.items(), key=lambda kv: (-kv[1])):
            ls = " ".join("%d:%.0f" % (la, c / n) for la, c in sorted(lat[key].items()) if c / n >= 0.5)
            fh.write("%s\t%s\t%s\t%.1f\t%.1f\t%s\n" % (key[0], key[1], key[2], v / n, free[key] / n, ls))
    print("wrote", out)


if __name__ == "__main__":
    main()
