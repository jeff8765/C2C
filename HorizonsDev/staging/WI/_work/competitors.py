# -*- coding: utf-8 -*-
"""Batch WI helper (read-only): what the AI's workers can put on a plain plot of each terrain, by tech column.

For every terrain asked for: every LIVE improvement that is valid there by TerrainMakesValids (no bonus, no feature,
flat land, no fresh water, no river), not military, not a placeholder, with a build on an enabled technology. Its yield
at column X = terrain + YieldChanges + every TechYieldChange whose tech column (iGridX of the live tree) is <= X.
AI value = 10 x food + 8 x production + 6 x commerce (OutputRatios::CalculateOutputValue, see notes_WI.md).
Run:  python competitors.py TERRAIN_COAST TERRAIN_TUNDRA ...   (prints the ladder of every live candidate)
"""
import sys
import live_index

D = live_index.load()
W = (10, 8, 6)


def tech_x(t):
    if not t:
        return 0
    v = D["tech"].get(t)
    if v is None:
        return None
    if v["enabled"] != "yes":
        return None
    return v["x"]


def add(a, b):
    a = list(a or [0, 0, 0]) + [0, 0, 0]
    b = list(b or [0, 0, 0]) + [0, 0, 0]
    return [a[i] + b[i] for i in range(3)]


def value(y):
    return sum(W[i] * y[i] for i in range(3))


_LB = {}
_CAND = {}


def live_builds_for(imp):
    if imp in _LB:
        return _LB[imp]
    out = []
    for b, v in D["build"].items():
        if v["imp"] == imp and v["terrainchange"] == "" and v["featurechange"] == "":
            x = tech_x(v["tech"])
            if x is None:
                continue
            if int(v["time"] or 0) >= 10000:
                continue
            out.append((x, b))
    _LB[imp] = sorted(out)
    return _LB[imp]


def candidates(terrain):
    """live improvements valid on a plain plot of this terrain"""
    if terrain in _CAND:
        return _CAND[terrain]
    t = D["terrain"][terrain]
    water = "MAPCATEGORY_AQUATIC" in t["mapcats"]  # water plots carry the AQUATIC category (no bWater tag in C2C)
    res = []
    for k, v in D["imp"].items():
        if v["military"] == "1" or v["graphical"] == "1" or v["reqfeat"] == "1":
            continue
        if (v["water"] == "1") != water:
            continue
        if terrain not in v["terrains"]:
            continue
        x_imp = tech_x(v["tech"])
        if x_imp is None:
            continue
        bl = live_builds_for(k)
        if not bl:
            continue
        res.append(k)
    _CAND[terrain] = res
    return res


def imp_yield(imp, x, terrain, table=None):
    """total plot yield (terrain + improvement + rungs <= x); table = dict of our own improvements"""
    v = (table or {}).get(imp) or D["imp"][imp]
    y = add(D["terrain"][terrain]["yields"], v["yields"])
    for tech, ty in v["techyields"]:
        tx = tech_x(tech) if not tech.startswith("@") else int(tech[1:])
        if tx is not None and tx <= x:
            y = add(y, ty)
    return y


def avail_x(imp, table=None):
    v = (table or {}).get(imp)
    if v is not None:
        return v["x"]
    xs = [x for x, b in live_builds_for(imp)]
    xi = tech_x(D["imp"][imp]["tech"]) or 0
    return max(min(xs), xi) if xs else None


def ladder(terrain, cols):
    out = {}
    for imp in candidates(terrain):
        ax = avail_x(imp)
        out[imp] = [(c, imp_yield(imp, c, terrain), value(imp_yield(imp, c, terrain))) if c >= ax else (c, None, None)
                    for c in cols]
    return out


if __name__ == "__main__":
    cols = [20, 31, 36, 42, 45, 50, 56, 63, 67, 71, 76, 80, 87, 95, 100, 108, 115, 122, 125, 129, 131, 134, 136, 138,
            141, 144, 145, 147, 149]
    for ter in sys.argv[1:]:
        print("==", ter, D["terrain"][ter]["yields"])
        for imp, row in ladder(ter, cols).items():
            print("  %-34s from x%s: %s" % (imp.replace("IMPROVEMENT_", ""), avail_x(imp),
                  " ".join("%d:%s" % (c, val) for c, y, val in row if val is not None)))
