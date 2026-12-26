# -*- coding: utf-8 -*-
"""Batch TR: run the engine researcher's offline placement port (content\\r7\\bonus_probe\\sim_bonus.py, used
read-only) on emulated C2C_Sol maps WITH and WITHOUT the 17 TR resources, and write the result tables HERE
(the probe's own main() writes next to itself, which this batch must not do).

    python run_sim.py <size> <seeds> <tag>            e.g.  python run_sim.py 3 1-12 std12
    -> sim_<tag>_TR.tsv   (every map resource, copies per map with the TR candidates appended)
       sim_<tag>_base.tsv (the same seeds without them)
       sim_<tag>_check.txt (live resources whose copies changed on any seed - must be empty - and the TR summary)
The candidates are read from cand_TR.json (written by ..\\gen_tr.py).
"""
import os
import statistics
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
PROBE = os.path.join(HZ, "content", "r7", "bonus_probe")
sys.path.insert(0, PROBE)
import sim_bonus as sb  # noqa: E402

PLAYERS = {0: 2, 1: 4, 2: 6, 3: 8, 4: 10, 5: 12, 6: 14, 7: 16}


def run_set(size, seeds, extra):
    bonuses = sb.load_bonuses(extra)
    res, stl, info = [], [], None
    for s in seeds:
        final, stats, info = sb.run(size, 0, s, 0, 2, PLAYERS[size], bonuses)
        res.append(final)
        stl.append(stats)
        sys.stderr.write("  size %d seed %d %s earth land %d\n" % (size, s, "TR" if extra else "base", info["earthLand"]))
    return bonuses, res, stl, info


def write(path, bonuses, res, stl):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("bonus\tclass\torder\tnew\tmin\tmedian\tmax\tmean\twanted_median\tstatic_plots_median\tper_seed\n")
        for b in bonuses:
            v = [r[b.idx] for r in res]
            w = [st[b.name]["wanted"] for st in stl if b.name in st]
            sp = [st[b.name]["static"] for st in stl if b.name in st]
            f.write("%s\t%s\t%d\t%s\t%d\t%g\t%d\t%.2f\t%g\t%g\t%s\n" % (
                b.name, b.cls.replace("BONUSCLASS_", ""), b.order, "1" if b.new else "", min(v), statistics.median(v), max(v),
                sum(v) / float(len(v)), statistics.median(w) if w else 0, statistics.median(sp) if sp else 0,
                ",".join(str(x) for x in v)))


def main():
    size = int(sys.argv[1])
    seeds = sb.parse_seeds(sys.argv[2])
    tag = sys.argv[3]
    cand = os.path.join(HERE, "cand_TR.json")
    t0 = time.time()
    bb, rb, sb_, _ = run_set(size, seeds, None)
    bt, rt, st, info = run_set(size, seeds, cand)
    write(os.path.join(HERE, "sim_%s_base.tsv" % tag), bb, rb, sb_)
    write(os.path.join(HERE, "sim_%s_TR.tsv" % tag), bt, rt, st)
    lines = []
    changed = 0
    for b in bb:                       # live resources: same index in both runs
        for k in range(len(seeds)):
            if rb[k][b.idx] != rt[k][b.idx]:
                changed += 1
                lines.append("LIVE CHANGED %s seed %d: %d -> %d" % (b.name, seeds[k], rb[k][b.idx], rt[k][b.idx]))
    lines.append("live resources compared: %d x %d seeds, changed cells: %d" % (len(bb), len(seeds), changed))
    for b in bt:
        if b.new:
            v = [r[b.idx] for r in rt]
            sp = [s[b.name]["static"] for s in st]
            lines.append("%-26s min %d  median %-4g max %d  mean %.2f  static plots median %g" % (
                b.name, min(v), statistics.median(v), max(v), sum(v) / float(len(v)), statistics.median(sp)))
    lines.append("size %d, seeds %s, grid %dx%d, %.0f s" % (size, sys.argv[2], info["W"], info["H"], time.time() - t0))
    with open(os.path.join(HERE, "sim_%s_check.txt" % tag), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print("END_OF_RUN")


if __name__ == "__main__":
    main()
