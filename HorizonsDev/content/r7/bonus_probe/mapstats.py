# -*- coding: utf-8 -*-
"""Round 7 engine research: real bonus counts on maps the game generated during earlier bench runs.

CvMapGeneratorUtil.c2CMapReport() prints, for every map bonus, how many copies the finished map holds
("[MGU]   Bonus: #12 - BONUS_X ( North American - 3 ) ( European - 1 ) ...").  This script reads every
PythonDbg.log under HorizonsDev\\bench\\out, takes the LAST report of each log ("After adjustment") and
writes  mapstats.tsv : one row per bonus, one column group per map shape (grid + players).

Read-only.  Usage: python mapstats.py
"""
import os, re, sys, glob, statistics
from collections import defaultdict, OrderedDict

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
OUT = os.path.join(MOD, "HorizonsDev", "bench", "out")
HERE = os.path.dirname(os.path.abspath(__file__))

rx_size = re.compile(r"\[MGU\]\s+(\d+) Width x (\d+) Height = (\d+) Plots,\s+(\d+) Players")
rx_bonus = re.compile(r"\[MGU\]\s+Bonus: #\s*(\d+) - (BONUS_\w+) (.*)")
rx_region = re.compile(r"\( [A-Za-z ]+ - (\d+) \)")
rx_plots = re.compile(r"\[MGU\]\s+Plots: #(\d) - PLOT_\w+\s+\(\s*(\d+) \)")
rx_terr = re.compile(r"\[MGU\]\s+Terrain: #\s*\d+ - (TERRAIN_\w+) \( (\d+) \)")


def parse_log(path):
    """returns list of reports: dict(when, w, h, players, plots{}, terr{}, bonus{})"""
    reports = []
    cur = None
    try:
        f = open(path, "r", encoding="latin-1")
    except IOError:
        return reports
    with f:
        for line in f:
            if "[MGU]" not in line:
                continue
            if "C2C:Map Statistics" in line:
                continue
            m = rx_size.search(line)
            if m:
                cur = dict(w=int(m.group(1)), h=int(m.group(2)), players=int(m.group(4)), plots={}, terr={}, bonus=OrderedDict())
                reports.append(cur)
                continue
            if cur is None:
                continue
            m = rx_plots.search(line)
            if m:
                cur["plots"][int(m.group(1))] = int(m.group(2))
                continue
            m = rx_terr.search(line)
            if m:
                cur["terr"][m.group(1)] = int(m.group(2))
                continue
            m = rx_bonus.search(line)
            if m:
                cur["bonus"][m.group(2)] = sum(int(x) for x in rx_region.findall(m.group(3)))
    return reports


def main():
    groups = defaultdict(list)  # (w,h) -> list of (run, report)
    for log in sorted(glob.glob(os.path.join(OUT, "*", "logs", "PythonDbg.log"))):
        run = os.path.basename(os.path.dirname(os.path.dirname(log)))
        reps = parse_log(log)
        if not reps:
            continue
        last = reps[-1]  # "After adjustment"
        if not last["bonus"]:
            continue
        groups[(last["w"], last["h"])].append((run, last))
    keys = sorted(groups.keys(), key=lambda k: (k[0] * k[1], k))
    print("map shapes found (grid: runs; land+hills plots of first run; players):")
    for k in keys:
        runs = groups[k]
        r0 = runs[0][1]
        land = r0["plots"].get(1, 0) + r0["plots"].get(2, 0)
        space = sum(v for t, v in r0["terr"].items() if any(s in t for s in ("SPACE", "LUNAR", "MARS", "ASTEROID", "ORBIT", "VENUS", "JUPITER", "SATURN", "SUN", "OORT", "KUIPER", "NEPTUNE", "URANUS", "TITAN", "EUROPA", "MERCURY")))
        print("  %3dx%-3d: %3d runs, land+hills %5d, 'space-like' terrain plots %5d, players %s, e.g. %s" % (
            k[0], k[1], len(runs), land, space, sorted(set(r[1]["players"] for r in runs)), ", ".join(r[0] for r in runs[:6])))
    bonuses = []
    for k in keys:
        for run, rep in groups[k]:
            for b in rep["bonus"]:
                if b not in bonuses:
                    bonuses.append(b)
    with open(os.path.join(HERE, "mapstats.tsv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("bonus\t" + "\t".join("%dx%d n=%d min/med/max" % (k[0], k[1], len(groups[k])) for k in keys) + "\n")
        for b in bonuses:
            cells = []
            for k in keys:
                vals = [rep["bonus"].get(b) for run, rep in groups[k] if b in rep["bonus"]]
                if vals:
                    cells.append("%d/%g/%d" % (min(vals), statistics.median(vals), max(vals)))
                else:
                    cells.append("-")
            f.write(b + "\t" + "\t".join(cells) + "\n")
    print("wrote mapstats.tsv (%d bonuses, %d map shapes)" % (len(bonuses), len(keys)))


if __name__ == "__main__":
    main()
