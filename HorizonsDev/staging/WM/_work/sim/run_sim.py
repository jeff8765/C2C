# -*- coding: utf-8 -*-
"""Batch WM: run the round-7 offline placement port (content\\r7\\bonus_probe\\sim_bonus.py, used read-only) on emulated
C2C_Sol maps. The probe's live table is the game BEFORE round 7; the installed TR resources (also order 9, earlier in
the index) are therefore appended first from staging\\TR\\_work\\sim\\cand_TR.json, then WM's 14 (cand_WM.json, written by
..\\gen_wm.py) - the engine's real order. "base" = the same seeds with TR only.

    python run_sim.py <size> <seeds> <tag>        e.g.  python run_sim.py 3 1-8 std8     python run_sim.py 6 1-3 giant3
    -> sim_<tag>_WM.tsv, sim_<tag>_base.tsv, sim_<tag>_check.txt (resources whose copies changed on any seed: must be
       none except WM's own; the WM summary; eligible plots per WM resource = the input of the engine's count formula)
"""
import json
import os
import statistics
import sys
import tempfile
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
PROBE = os.path.join(HZ, "content", "r7", "bonus_probe")
sys.path.insert(0, PROBE)
import sim_bonus as sb  # noqa: E402

PLAYERS = {0: 2, 1: 4, 2: 6, 3: 8, 4: 10, 5: 12, 6: 14, 7: 16}
TR_CAND = os.path.join(HZ, "staging", "TR", "_work", "sim", "cand_TR.json")
WM_CAND = os.path.join(HERE, "cand_WM.json")


def cand_file(with_wm):
    data = json.load(open(TR_CAND, encoding="utf-8"))
    if with_wm:
        data += json.load(open(WM_CAND, encoding="utf-8"))
    fd, p = tempfile.mkstemp(suffix=".json", prefix="wm_cand_")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f)
    return p


AREA = []                   # per WM run: {bonus name: {land area id: copies}}, {area id: land plots}
_orig_add = sb.add_bonuses


def _add_and_keep(ns, bonuses, rng, players, stats):
    _orig_add(ns, bonuses, rng, players, stats)
    G = ns["G"]
    per, sizes = {}, {}
    for i, v in enumerate(G.bonus):
        if v >= 0 and bonuses[v].new and bonuses[v].name.startswith("BONUS_HZ_") and v >= len(bonuses) - 14:
            a = G.areaId[i]
            per.setdefault(bonuses[v].name, {})
            per[bonuses[v].name][a] = per[bonuses[v].name].get(a, 0) + 1
    for a in set(G.areaId):
        sizes[a] = G.areas[a][1]
    AREA.append((per, sizes))


sb.add_bonuses = _add_and_keep


def run_set(size, seeds, with_wm):
    path = cand_file(with_wm)
    try:
        bonuses = sb.load_bonuses(path)
    finally:
        os.remove(path)
    res, stl, infos = [], [], []
    for s in seeds:
        final, stats, info = sb.run(size, 0, s, 0, 2, PLAYERS[size], bonuses)
        res.append(final)
        stl.append(stats)
        infos.append(info)
        sys.stderr.write("  size %d seed %d %s earth land %d\n" % (size, s, "WM" if with_wm else "base", info["earthLand"]))
    return bonuses, res, stl, infos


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
    t0 = time.time()
    bb, rb, sb_, _ = run_set(size, seeds, False)
    bt, rt, st, infos = run_set(size, seeds, True)
    write(os.path.join(HERE, "sim_%s_base.tsv" % tag), bb, rb, sb_)
    write(os.path.join(HERE, "sim_%s_WM.tsv" % tag), bt, rt, st)
    base_names = [b.name for b in bb]
    changed = []
    for b in bb:
        for i in range(len(seeds)):
            if rb[i][b.idx] != rt[i][b.idx]:
                changed.append((b.name, seeds[i], rb[i][b.idx], rt[i][b.idx]))
    with open(os.path.join(HERE, "sim_%s_check.txt" % tag), "w", encoding="utf-8", newline="\n") as f:
        f.write("size %d seeds %s, %.0f s; earth land plots per seed: %s\n" % (size, sys.argv[2], time.time() - t0,
                                                                            ",".join(str(i["earthLand"]) for i in infos)))
        f.write("resources of the game (live + TR) whose copies changed with WM added: %d\n" % len(changed))
        for c in changed:
            f.write("  CHANGED %s seed %d: %d -> %d\n" % c)
        f.write("\nWM resources: min / median / max copies; wanted (engine count) median; eligible (static) plots median\n")
        for b in bt:
            if b.name in base_names:
                continue
            v = [r[b.idx] for r in rt]
            w = [s[b.name]["wanted"] for s in st if b.name in s]
            sp = [s[b.name]["static"] for s in st if b.name in s]
            f.write("  %-24s %d / %g / %d   wanted %g   eligible %g\n" % (b.name, min(v), statistics.median(v), max(v),
                                                                       statistics.median(w) if w else 0,
                                                                       statistics.median(sp) if sp else 0))
        f.write("\nWM copies per area (WM runs only; areas = land masses and water bodies as the engine counts them):\n")
        for k, (per, sizes) in enumerate(AREA[-len(seeds):]):
            f.write("  seed %d:\n" % seeds[k])
            for name in sorted(per):
                f.write("    %-24s %s\n" % (name, " ".join("a%d(%d plots):%d" % (a, sizes.get(a, 0), c)
                                                         for a, c in sorted(per[name].items(), key=lambda x: -x[1]))))
    print(open(os.path.join(HERE, "sim_%s_check.txt" % tag), encoding="utf-8").read())


if __name__ == "__main__":
    main()
