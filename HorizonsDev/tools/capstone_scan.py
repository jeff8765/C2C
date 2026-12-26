# -*- coding: utf-8 -*-
"""Capstone wonders (2026-11-18, user: "bump up the benefits of the capstone wonders like cradle of humankind, they take
a lot of work to get, similar to Valley of Kings and Las Vegas Strip, they should be worth quite a bit").

    python tools/capstone_scan.py       -> content/balance/capstones/capstones.tsv

A capstone = a building whose prerequisites (PrereqAmountBuildings, PrereqInCityBuildings, PrereqOrBuildings - the OR
list counts as its cheapest member) include at least two World or National Wonders. "Investment" = the summed iCost of
those prerequisite wonders (times iNumBuildingNeeded) plus its own iCost; value = tools/wonder_rebalance.py's model.
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wonder_rebalance as W  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), "content", "balance", "capstones")


def main():
    tech_era, entries = W.load_game()
    info = {}
    for t, L in entries.items():
        (rel, k), tech = W.effective(L)
        info[t] = (rel, k, tech, W.era_index(tech_era.get(tech, "")))

    def is_wonder(t):
        if t not in info:
            return False
        k = info[t][1]
        return W.text(k.get("iMaxGlobalInstances")) == "1" or W.text(k.get("iMaxPlayerInstances")) == "1"

    def cost(t):
        return max(W.num(info[t][1], "iCost"), 0) if t in info else 0

    bval = {}
    for t, (rel, k, tech, e) in info.items():
        if e >= 0:
            bval[t] = W.value(k, e)[0]
    rows = []
    for t, (rel, k, tech, e) in info.items():
        if e < 0 and not W.text(k.get("bAutoBuild")) == "1":
            pass
        req = []
        c = k.get("PrereqAmountBuildings")
        if c is not None:
            for pb in c:
                kk = {W.local(x.tag): x for x in pb}
                bt = W.text(kk.get("BuildingType"))
                try:
                    n = int(W.text(kk.get("iNumBuildingNeeded")) or 1)
                except ValueError:
                    n = 1
                req.append((bt, n))
        c = k.get("PrereqInCityBuildings")
        if c is not None:
            req += [(W.text(x), 1) for x in c]
        c = k.get("PrereqOrBuildings")
        if c is not None:
            opts = [W.text(x) for x in c if is_wonder(W.text(x))]
            if opts:
                req.append((min(opts, key=cost), 1))
        wreq = [(b, n) for b, n in req if is_wonder(b)]
        if len(wreq) < 2:
            continue
        ee = e
        if ee < 0:     # auto-built capstones without a tech: the era of their latest prerequisite
            ee = max([info[b][3] for b, n in wreq if b in info] + [0])
        inv = sum(cost(b) * n for b, n in wreq) + cost(t)
        v, parts = W.value(k, ee, bval)
        src = "ours" if ("Modules/Horizons/" in rel or "Modules/FutureBuildings/" in rel) else "core"
        kind = "WW" if W.text(k.get("iMaxGlobalInstances")) == "1" else ("NW" if W.text(k.get("iMaxPlayerInstances")) == "1" else "REG")
        rows.append(dict(type=t, src=src, kind=kind, era=W.ERAS[ee][8:], e=ee, own=cost(t), inv=inv, v=v, r=1000.0 * v / max(inv, 1),
                         n=len(wreq), auto=W.text(k.get("bAutoBuild")) == "1", req=",".join("%s%s" % (b, "x%d" % n if n > 1 else "") for b, n in wreq),
                         parts="; ".join("%s %.1f" % kv for kv in sorted(parts.items(), key=lambda kv: -abs(kv[1]))[:6])))
    os.makedirs(OUT, exist_ok=True)
    lines = ["type\tsrc\tkind\tera\town_cost\tinvestment\tvalue\tper1000_invested\tn_wonders\tauto\trequires\tparts"]
    for r in sorted(rows, key=lambda r: (r["e"], r["src"], r["r"])):
        lines.append("%s\t%s\t%s\t%s\t%d\t%d\t%.1f\t%.2f\t%d\t%d\t%s\t%s" % (r["type"], r["src"], r["kind"], r["era"], r["own"], r["inv"], r["v"], r["r"],
                                                                     r["n"], r["auto"], r["req"], r["parts"]))
    io.open(os.path.join(OUT, "capstones.tsv"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    import statistics
    for s in ("core", "ours"):
        L = [r["r"] for r in rows if r["src"] == s]
        print("%s: %d capstones, value per 1000 invested median %.2f" % (s, len(L), statistics.median(L) if L else 0))


if __name__ == "__main__":
    main()
