# -*- coding: utf-8 -*-
"""Batch WN: the worker-AI rule, checked by a column sweep (read-only).

The worker AI weighs an improvement by the plot yields it gives (CvCityAI::AI_findBestImprovementForPlot,
CvCityAI.cpp 10111-10237, CvValueService::CalculateCityPlotValue; taken as 10 food + 8 production + 6 commerce as in
batch WI); health, defence and irrigation are not weighed there. The loop runs from the highest improvement index
down and keeps a later one on a tie (>=), so a tie goes to the LOWER index = live content. Columns: the NEW grid
(weave\grid_after.tsv x_new; round-11 technologies from TECH_PLAN_R11.tsv, provisional ones as gen_wn.py says).
Rule of this batch (the round-8 coordinator's rule for WI, kept): on every terrain where it is valid, a WN improvement
is worth AT MOST the best live primary improvement that is ALWAYS buildable there (valid by terrain or hills alone,
no irrigation / fresh water / river / feature / bonus needed, build technology known, build not obsolete) - at every
column from its own on, with its rungs counted up to JITTER columns early. Where no live primary is buildable it is
the AI's pick (a gap filled) - reported, not an error.

    python rule_wn.py                    the WN table (gen_wn.WN) against the live game -> RULE PROBLEMS n
    python rule_wn.py show TERRAIN [h]   best always-buildable live primary per column on a terrain (h = hills)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import live_wn as L

JITTER = 4
D = L.load()
SKIP_PREFIX = ("IMPROVEMENT_BONUS_", "IMPROVEMENT_TERRAFORM", "IMPROVEMENT_PLANT_", "IMPROVEMENT_PLACE_")


def col(t):
    v = (D["tech"].get(t) or {}).get("x_new") if t else None
    return 999 if v is None else v


def value(y, hp=0):
    return 10 * y[0] + 8 * y[1] + 6 * y[2]


def builds_of(imp):
    return [b for b in D["build"].values() if b.get("ImprovementType") == imp]


def live_candidates(terrain, hills, water):
    """live primaries valid on the terrain by terrain (or hills) alone, with their live builds"""
    out = []
    for t, s in D["imp"].items():
        if t.startswith(SKIP_PREFIX) or t.startswith("IMPROVEMENT_HZ_WN"):
            continue
        if s.get("bSecondaryLayer") == "1" or s.get("bMilitaryStructure") == "1" or s.get("bGoody") == "1":
            continue
        if s.get("bRequiresIrrigation") == "1" or s.get("bRequiresRiverSide") == "1" or s.get("bRequiresFeature") == "1":
            continue
        if (s.get("bWaterImprovement") == "1") != water:
            continue
        if hills and s.get("bRequiresFlatlands") == "1":
            continue
        ok = terrain in s["terrains"] or (hills and s.get("bHillsMakesValid") == "1")
        if not ok:
            continue
        if s.get("mapcats") and not any(c in ("MAPCATEGORY_EARTH",) for c in s["mapcats"]) and terrain in \
                [x for x in D["terrain"] if not x.startswith(("TERRAIN_MARTIAN", "TERRAIN_LUNAR"))] and False:
            continue
        bl = builds_of(t)
        if not bl:
            continue
        if (D["tech"].get(s.get("PrereqTech")) or {}).get("disable"):
            continue
        out.append((t, s, bl))
    return out


def best_live(terrain, hills, water, c):
    best, who = None, None
    for t, s, bl in live_candidates(terrain, hills, water):
        if col(s.get("PrereqTech")) > c:
            continue
        if not any(col(b.get("PrereqTech")) <= c and col(b.get("ObsoleteTech")) > c for b in bl):
            continue
        y = list(s.get("yields") or [0, 0, 0])
        for tech, ys in s["rungs"]:
            if col(tech) <= c:
                y = [a + b for a, b in zip(y, ys)]
        v = value(y)
        if best is None or v > best:
            best, who = v, t
    return best, who


def show(terrain, hills):
    water = terrain in ("TERRAIN_COAST", "TERRAIN_LAKE", "TERRAIN_LAKE_SHORE", "TERRAIN_OCEAN", "TERRAIN_SEA") or \
        terrain.startswith(("TERRAIN_COAST", "TERRAIN_OCEAN", "TERRAIN_SEA", "TERRAIN_LAKE"))
    for c in range(20, 171, 5):
        b, w = best_live(terrain, hills, water, c)
        print("c%-4d %6s  %s" % (c, b, w))


def check(WN, verbose=True):
    """-> (problems, lines)"""
    probs, lines = [], []
    for m in WN:
        c0 = m["col"]
        tlist = list(m["terrains"]) + (["<hills>"] if m.get("hills") else [])
        for terr in tlist:
            hills = terr == "<hills>"
            plots = [(terr, hills)] if not hills else [(x, True) for x in ("TERRAIN_GRASSLAND", "TERRAIN_PLAINS",
                                                                          "TERRAIN_TUNDRA", "TERRAIN_DESERT",
                                                                          "TERRAIN_SCRUB", "TERRAIN_TAIGA")]
            for tt, hh in plots:
                worst, gap_cols = None, []
                for c in range(c0, 171):
                    y = list(m["yields"])
                    for tech, ys, rc in m["rungs_col"]:
                        if rc <= c + JITTER:
                            y = [a + b for a, b in zip(y, ys)]
                    v = value(y)
                    b, w = best_live(tt, hh, m["water"], c)
                    if b is None or b <= 0:     # nothing live, or only zero-yield pseudo improvements (planting)
                        gap_cols.append(c)
                        continue
                    margin = b - v
                    if worst is None or margin < worst[0]:
                        worst = (margin, c, w, v, b)
                    if margin < 0:
                        probs.append("%s on %s%s at column %d: worth %.1f > best live %s %.1f"
                                     % (m["key"], tt, " hills" if hh else "", c, v, w, b))
                        break
                gaps = ("gap (AI's pick) columns %d-%d" % (gap_cols[0], gap_cols[-1])) if gap_cols else "no gap"
                if worst:
                    lines.append("%-18s %-26s smallest margin %5.1f at c%d (%s %.1f vs %s %.1f); %s"
                                 % (m["key"], tt.replace("TERRAIN_", "") + (" hills" if hh else ""), worst[0], worst[1],
                                    m["key"], worst[3], worst[2].replace("IMPROVEMENT_", ""), worst[4], gaps))
                else:
                    lines.append("%-18s %-26s no live primary at any column (AI's pick everywhere)"
                                 % (m["key"], tt.replace("TERRAIN_", "") + (" hills" if hh else "")))
    return probs, lines


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "show":
        show(sys.argv[2], len(sys.argv) > 3)
        sys.exit(0)
    import gen_wn
    probs, lines = check(gen_wn.rule_rows())
    for l in lines:
        print(l)
    for p in probs:
        print("RULE PROBLEM", p)
    print("RULE PROBLEMS %d" % len(probs))
