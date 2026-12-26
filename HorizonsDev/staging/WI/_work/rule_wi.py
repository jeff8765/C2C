# -*- coding: utf-8 -*-
"""Batch WI (read-only): the coordinator's rule of 2026-11-15, checked in every possible state of knowledge.

RULE: a WI improvement may be the worker AI's pick only on plots where no live improvement is valid; it must never
win by outvaluing a live improvement that stands on the plot (the player runs about 100 automated workers).

How the AI decides (CvCityAI::AI_findBestImprovementForPlot, notes_WI.md): among the improvements the player can
BUILD on the plot (build tech known, build not obsolete, gold on hand >= build cost: CvPlayer::canBuild 7630-7680,
per-terrain build techs of TerrainStructs), it takes the highest 10F + 8P + 6C of the plot's total yield (ties to the
live entry) and replaces what stands only with something worth more.

So for a WI improvement M, a plot shape (flat / hills: live improvements with bRequiresFlatlands are not valid on
hills) and every state of knowledge K, M violates the rule if
  (a) some live improvement L could stand there (its improvement and a build technology are in K) worth LESS than M,
  (b) and no live improvement that can surely be built in K (non-obsolete build - a build with an ObsoleteTech is
      counted as gone, the pessimistic case) is worth MORE than M,
  or (a) holds and M's build costs less gold than the cheapest live build worth more than M (an AI short of gold
      could then afford M but not the better live one).
States: K = the technologies GUARANTEED by M's technology and any subset of M's rungs (techclosure.py), and each of
those widened by everything one live improvement needs. Rungs counted: those whose technology is in K (both sides).
Any real state contains one of these and has at least these live rungs and live options, so this is the worst case.
Run: python rule_wi.py   (prints violations; RULE PROBLEMS n)
"""
import itertools, sys, os
import competitors as C
import wi_numbers as N
from techclosure import closure

D = C.D


def val(base_terrain, yields, rungs, K):
    y = C.add(D["terrain"][base_terrain]["yields"], yields)
    for t, ry in rungs:
        if t in K:
            y = C.add(y, ry)
    return C.value(y), y


def live_valid(terrain, shape):
    out = []
    for imp in C.candidates(terrain):
        v = D["imp"][imp]
        if shape == "hills" and v["flat"] == "1":
            continue
        out.append(imp)
    return out


def builds_of(imp, terrain):
    """[(needed techs, obsolete tech, cost)] of every live build of the improvement on this terrain"""
    res = []
    for b, v in D["build"].items():
        if v["imp"] != imp or v["terrainchange"] or v["featurechange"]:
            continue
        if D["tech"].get(v["tech"], {}).get("enabled") != "yes":
            continue
        if int(v["time"] or 0) >= 10000:
            continue
        need = [v["tech"]]
        for tt, tech in v.get("terrainstructs", []):
            if tt == terrain and tech:
                need.append(tech)
        res.append((need, v["obs"], int(v["cost"] or 0)))
    return res


def live_needs(imp, terrain):
    """technologies a live improvement needs to be built at all (its own + its cheapest-tech build)"""
    v = D["imp"][imp]
    bl = builds_of(imp, terrain)
    if not bl:
        return None
    need = min(bl, key=lambda b: len(b[0]))[0]
    return ([v["tech"]] if v["tech"] else []) + need


def check(verbose=False):
    problems = []
    report = []
    for m in N.IMPS:
        shapes = ["flat"] if (m["water"] or m.get("flat")) else ["flat", "hills"]
        worst_margin = None
        for terrain in m["terrains"]:
            for shape in shapes:
                lives = live_valid(terrain, shape)
                rung_sets = []
                for n in range(len(m["rungs"]) + 1):
                    rung_sets += list(itertools.combinations([t for t, _ in m["rungs"]], n))
                for S in rung_sets:
                    K0 = closure([m["tech"]] + list(S))
                    states = [K0]
                    for L in lives:
                        need = live_needs(L, terrain)
                        if need:
                            states.append(K0 | closure(need))
                    for K in states:
                        mv, my = val(terrain, m["yields"], m["rungs"], K)
                        standing = []
                        buildable = []
                        for L in lives:
                            v = D["imp"][L]
                            if v["tech"] and v["tech"] not in K:
                                continue
                            bl = [b for b in builds_of(L, terrain) if all(t in K for t in b[0])]
                            if not bl:
                                continue
                            lv, ly = val(terrain, v["yields"], v["techyields"], K)
                            standing.append((lv, L))
                            sure = [b for b in bl if not b[1]]
                            if sure:
                                buildable.append((lv, L, min(b[2] for b in sure)))
                        if not standing:
                            continue
                        lo = min(standing)[0]
                        better = [b for b in buildable if b[0] > mv]
                        best = max([b[0] for b in buildable] or [0])
                        margin = best - mv
                        if buildable and (worst_margin is None or margin < worst_margin[0]):
                            worst_margin = (margin, terrain, shape, mv, best)
                        if mv > lo:
                            if not better:
                                problems.append("%s on %s/%s: worth %d, beats standing %s (%d) and no surely "
                                                "buildable live improvement is worth more (best %d); rungs %s"
                                                % (m["key"], terrain, shape, mv, min(standing)[1], lo, best, S))
                            elif m["build"]["cost"] < min(b[2] for b in better):
                                problems.append("%s on %s/%s: build costs %d gold, less than the cheapest better "
                                                "live build (%d) - an AI short of gold would pick it over a standing "
                                                "%s" % (m["key"], terrain, shape, m["build"]["cost"],
                                                        min(b[2] for b in better), min(standing)[1]))
        report.append("  %-20s smallest margin below the best live improvement: %s" % (
            m["key"], "%d (%s %s: %d against %d)" % worst_margin if worst_margin else "no live improvement ever valid"))
    return problems, report


if __name__ == "__main__":
    probs, rep = check()
    for p in probs:
        print("RULE", p)
    print("\n".join(rep))
    print("RULE PROBLEMS %d" % len(probs))
    sys.exit(1 if probs else 0)
