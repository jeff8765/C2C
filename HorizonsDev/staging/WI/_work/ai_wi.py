# -*- coding: utf-8 -*-
"""Batch WI (read-only): what the AI's workers (and automated workers) will put on a plain plot of each terrain
the batch touches, column by column of the live tech tree, with and without the batch.

The rule (DLL, notes_WI.md "What AI workers will do"): CvCityAI::AI_findBestImprovementForPlot values every
improvement the team can build on the plot at 10 x food + 8 x production + 6 x commerce of the plot's total yield
(nature + improvement + the team's rungs), takes the highest (ties: the lower improvement index, i.e. live content
before the module), and a worker replaces what stands there only when the winner is worth more.

Research order: the sweep assumes every technology of a column and before is known. `--jitter N` repeats the sweep
N times with every technology moved by up to +-4 columns at random (seeded), to find orders in which a plot would
be rebuilt back and forth (A -> B -> A). Output: _work/ai_wi_out.txt
"""
import sys, random, os
import competitors as C
import wi_numbers as N

HERE = os.path.dirname(os.path.abspath(__file__))
COLS = list(range(1, 151))


def mine_on(terrain):
    return [m for m in N.IMPS if terrain in m["terrains"]]


def tx(t, shift):
    x = C.tech_x(t)
    if x is None:
        raise SystemExit("unknown or disabled technology " + t)
    return x + shift.get(t, 0)


def ladder_value(base_terrain, imp_yields, rungs, col, shift):
    y = C.add(C.D["terrain"][base_terrain]["yields"], imp_yields)
    for t, ry in rungs:
        if tx(t, shift) <= col:
            y = C.add(y, ry)
    return y


def options(terrain, col, shift):
    """[(name, value, yields)] of everything buildable at this column, live first (index order)"""
    out = []
    for imp in C.candidates(terrain):
        v = C.D["imp"][imp]
        bx = [tx(C.D["build"][b]["tech"], shift) for _, b in C.live_builds_for(imp)]
        ax = max(min(bx), tx(v["tech"], shift) if v["tech"] else 0)
        if ax <= col:
            y = ladder_value(terrain, v["yields"], v["techyields"], col, shift)
            out.append((imp.replace("IMPROVEMENT_", ""), C.value(y), y))
    for m in mine_on(terrain):
        if tx(m["tech"], shift) <= col:
            y = ladder_value(terrain, m["yields"], m["rungs"], col, shift)
            out.append(("HZ_" + m["key"], C.value(y), y))
    return out


def sweep(terrain, shift, with_mine=True):
    seq = []          # [(col, pick, value)]
    for c in COLS:
        opts = options(terrain, c, shift)
        if not with_mine:
            opts = [o for o in opts if not o[0].startswith("HZ_") or o[0].startswith("HZ_HABITAT")
                    or o[0].startswith("HZ_MIRROR")]
        if not opts:
            continue
        best = None
        for o in opts:
            if best is None or o[1] > best[1]:
                best = o
        if best[1] <= 0:
            continue
        # a worker replaces what stands only with something worth MORE (CvUnitAI::AI_bestCityBuild acts on a value
        # above 0, the value being the gain over the plot as it is): an equal value keeps the standing improvement
        if seq:
            cur = [o for o in opts if o[0] == seq[-1][1]]
            if cur and cur[0][1] >= best[1]:
                continue
        if not seq or seq[-1][1] != best[0]:
            seq.append((c, best[0], best[1]))
    return seq


def chain_of(name):
    """an upgrade line counts as one: a stage replaced by its own next stage is growth, not a rebuild"""
    for m in N.IMPS:
        if "HZ_" + m["key"] == name and m.get("pillage"):
            return chain_of("HZ_" + m["pillage"])
    return name


def flipflops(seq):
    """A -> ... -> A where A or something in between is a WI improvement (live content's own back-and-forth,
    e.g. Manufacturing Complex / Modern Windmill on tundra, is reported in the live-only line and not counted)"""
    chains = []
    for c, p, v in seq:
        ch = chain_of(p)
        if not chains or chains[-1][1] != ch:
            chains.append((c, ch))
    bad = []
    for i, (c, ch) in enumerate(chains):
        for j in range(i):
            if chains[j][1] == ch:
                between = [x[1] for x in chains[j:i + 1]]
                if any(b.startswith("HZ_") and not b.startswith(("HZ_HABITAT", "HZ_MIRROR")) for b in between):
                    bad.append((c, ch))
                break
    return bad


def main():
    jitter = 0
    if "--jitter" in sys.argv:
        jitter = int(sys.argv[sys.argv.index("--jitter") + 1])
    terrains = []
    for m in N.IMPS:
        for t in m["terrains"]:
            if t not in terrains:
                terrains.append(t)
    lines = []
    picked = dict((m["key"], []) for m in N.IMPS)
    problems = 0
    for t in terrains:
        base = sweep(t, {}, with_mine=False)
        seq = sweep(t, {})
        lines.append("== %s %s" % (t, C.D["terrain"][t]["yields"]))
        lines.append("   live only : " + " > ".join("x%d %s %d" % s for s in base))
        lines.append("   with WI   : " + " > ".join("x%d %s %d" % s for s in seq))
        ff = flipflops(seq)
        if ff:
            problems += 1
            lines.append("   PROBLEM back-and-forth: %s" % ff)
        for i, (c, p, v) in enumerate(seq):
            if p.startswith("HZ_") and p[3:] in picked:
                end = seq[i + 1][0] - 1 if i + 1 < len(seq) else 150
                picked[p[3:]].append("%s x%d-%d" % (t.replace("TERRAIN_", ""), c, end))
    lines.append("")
    lines.append("Where the AI picks each WI improvement (plain plot, column order). Since the coordinator's rule of")
    lines.append("2026-11-15 a WI improvement may win only where no live improvement is valid yet (rule_wi.py proves it")
    lines.append("for every state of knowledge); 'only by hand' = a player's option wherever it stands:")
    for k, v in picked.items():
        lines.append("  %-20s %s" % (k, "; ".join(v) if v else "only by hand (a live improvement is valid wherever it is)"))
    # the player's situation: the best live improvement already stands on the plot (automation built it)
    lines.append("")
    lines.append("The player's game - the best live improvement already stands; what automation does when a WI")
    lines.append("improvement becomes available (columns from the end of the Transhuman era to Kardashev Ascension):")
    for t in terrains:
        mine = mine_on(t)
        for c in (134, 136, 138, 142, 144, 147, 149):
            opts = options(t, c, {})
            live = [o for o in opts if not o[0].startswith("HZ_") or o[0].startswith(("HZ_HABITAT", "HZ_MIRROR"))]
            wi = [o for o in opts if o not in live]
            if not live or not wi:
                continue
            stand = max(live, key=lambda o: o[1])
            top = max(wi, key=lambda o: o[1])
            verdict = "kept" if top[1] < stand[1] else "REPLACED"
            if verdict != "kept":
                problems += 1
            if c in (134, 149) or verdict != "kept":
                lines.append("  %-28s x%d standing %s %d, best WI %s %d -> %s" % (
                    t.replace("TERRAIN_", ""), c, stand[0], stand[1], top[0], top[1], verdict))
    if jitter:
        rnd = random.Random(8)
        techs = set()
        for m in N.IMPS:
            techs.add(m["tech"])
            techs.update(t for t, _ in m["rungs"])
        for t in terrains:
            for imp in C.candidates(t):
                techs.update(tt for tt, _ in C.D["imp"][imp]["techyields"])
                techs.add(C.D["imp"][imp]["tech"])
        techs.discard("")
        techs = sorted(techs)
        bad = {}
        from techclosure import guaranteed
        order = sorted(techs, key=lambda tt: C.tech_x(tt) or 0)
        for i in range(jitter):
            # random order that respects prerequisites: a technology never comes before one it guarantees
            raw = dict((tt, rnd.randint(-4, 4)) for tt in techs)
            newx = {}
            for tt in order:
                nx = C.tech_x(tt) + raw[tt]
                for a in guaranteed(tt):
                    if a != tt and a in newx:
                        nx = max(nx, newx[a])
                newx[tt] = nx
            shift = dict((tt, newx[tt] - C.tech_x(tt)) for tt in techs)
            for t in terrains:
                ff = flipflops(sweep(t, shift))
                if ff:
                    bad.setdefault(t, []).append(ff[0])
        lines.append("")
        lines.append("Jitter (%d random research orders, +-4 columns, prerequisites respected): terrains with a "
                     "back-and-forth rebuild:" % jitter)
        for t, v in bad.items():
            lines.append("  %s in %d orders, e.g. %s" % (t, len(v), v[:3]))
        if not bad:
            lines.append("  none")
    out = "\n".join(lines)
    print(out)
    with open(os.path.join(HERE, "ai_wi_out.txt"), "w", encoding="utf-8") as f:
        f.write(out + "\n")
    print("\nAI PROBLEMS %d" % problems)
    return problems


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
