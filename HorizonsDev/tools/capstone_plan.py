# -*- coding: utf-8 -*-
"""Capstone wonders (2026-11-18), step 2: plan and apply.

    python tools/capstone_plan.py plan [--force]     -> content/balance/capstones/capstone_plan.json / .tsv (frozen)
    python tools/capstone_plan.py apply <roots>      write it (idempotent; same editor as tools/wonder_rebalance.py)
    python tools/capstone_plan.py check <roots>

Target: a capstone of ours is worth at least 1.5 x what it took to unlock it = 1.5 x (summed iCost of its prerequisite
wonders + its own) x the era's core World Wonder value per 1,000 hammers (content/balance/era_targets.tsv). Raised by
tools/wonder_rebalance.py's scale() (its own effects, proportional, capped; the space rules apply).
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wonder_rebalance as W  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), "content", "balance", "capstones")
PLAN = os.path.join(OUT, "capstone_plan.json")
FACTOR = 1.5


def plan():
    if os.path.isfile(PLAN) and "--force" not in sys.argv:
        print("frozen plan exists:", PLAN)
        sys.exit(1)
    tg = {}
    for l in io.open(os.path.join(os.path.dirname(OUT), "era_targets.tsv"), encoding="utf-8").read().splitlines()[1:]:
        p = l.split("\t")
        tg[p[0]] = float(p[2])
    tech_era, entries = W.load_game()
    bval = {}
    for t, L in entries.items():
        (rel, k), tech = W.effective(L)
        e = W.era_index(tech_era.get(tech, ""))
        if e >= 0:
            bval[t] = W.value(k, e)[0]
    plans = []
    lines = ["type\tera\tinvestment\tvalue_before\ttarget\tvalue_after\tnote\tedits"]
    for l in io.open(os.path.join(OUT, "capstones.tsv"), encoding="utf-8").read().splitlines()[1:]:
        p = l.split("\t")
        t, src, era, inv = p[0], p[1], "C2C_ERA_" + p[3], int(p[5])
        if src != "ours" or era not in tg:
            continue
        (rel, k), tech = W.effective(entries[t])
        e = W.ERAS.index(era)
        v0 = W.value(k, e, bval)[0]
        target = FACTOR * tg[era] * inv / 1000.0
        if v0 >= target * 0.97:
            continue
        edits, v1, note = W.scale(k, e, v0, target, bval, spread=True)
        if edits:
            plans.append(dict(type=t, rel=rel, era=era, cost=W.num(k, "iCost"), v_before=round(v0, 2), target=round(target, 2),
                              v_after=round(v1, 2), note=note, edits=edits))
            lines.append("%s\t%s\t%d\t%.1f\t%.1f\t%.1f\t%s\t%s" % (t, era[8:], inv, v0, target, v1, note,
                                                             "; ".join("%s %s->%s" % (x["tag"], x["old"], x["new"]) for x in edits)))
    json.dump(plans, io.open(PLAN, "w", encoding="utf-8"), indent=1)
    io.open(os.path.join(OUT, "capstone_plan.tsv"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("capstones raised: %d" % len(plans))
    print("\n".join(lines[1:]))


def run(roots, mode):
    plans = json.load(io.open(PLAN, encoding="utf-8"))
    by = {p["type"]: p for p in plans}
    order = W.schema_order()
    total, probs, seen = 0, [], set()
    for root in roots:
        for f in W.building_files(root):
            s = io.open(f, encoding="utf-8", errors="replace").read()
            hit = [t for t in by if ("<Type>%s</Type>" % t) in s]
            if not hit:
                continue
            n, pr = W.apply_file(f, by, order, mode)
            total += n
            probs += ["%s: %s" % (os.path.relpath(f, root), x) for x in pr]
            seen |= set(hit)
    print("%s: %d values written; %d of %d planned capstones found" % (mode, total, len(seen), len(by)))
    for x in probs[:40]:
        print("  " + x)
    return 1 if probs else 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "plan":
        plan()
    elif cmd in ("apply", "check"):
        sys.exit(run(sys.argv[2:], cmd))
    else:
        print(__doc__)
