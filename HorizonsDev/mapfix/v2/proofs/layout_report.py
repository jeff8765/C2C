# Python 3.  Geometry proofs for every world size and Earth-size option - no random numbers involved.
# The script's SolGeometry is built for each grid and checked with independent arithmetic:
#   python layout_report.py [script path]      -> layout_report.txt (+ layout_tables.json)
import json
import os
import sys

import host3

SIZES = ["Duel", "Tiny", "Small", "Standard", "Large", "Huge", "Giant", "Gigantic"]
OPTIONS = ["Standard Earth", "Large Earth", "Small Earth"]
V1_CELLS = [36, 42, 48, 56, 64, 72, 80, 88]


def lattice(X, Y, R):
    out = set()
    r = int(R) + 2
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            if dx * dx + dy * dy <= R * R:
                out.add((int(X) + dx, int(Y) + dy))
    return out


def cheb_gap(A, B):
    best = 10 ** 9
    for (ax, ay) in A:
        for (bx, by) in B:
            d = max(abs(ax - bx), abs(ay - by))
            if d < best:
                best = d
    return best


def fat_cross(radius):
    # the plots a city of that radius can work: plotDistance = max(dx,dy) + min(dx,dy)//2 <= radius
    out = set()
    for dx in range(-radius, radius + 1):
        for dy in range(-radius, radius + 1):
            if max(abs(dx), abs(dy)) + min(abs(dx), abs(dy)) // 2 <= radius:
                out.add((dx, dy))
    return out


def analyse(script, ns, size, option):
    cells = script.getGridSize([size])
    W = cells[0] * ns["PLOTS_PER_CELL"][0]
    H = cells[1] * ns["PLOTS_PER_CELL"][1]
    g = script.SolGeometry(W, H, option)
    K = {}
    for k, v in script.__dict__.items():
        if k.startswith("K_") and isinstance(v, int):
            K[v] = k[2:]
    kind = g.kind
    fails = []
    notes = []

    def check(ok, text):
        if not ok:
            fails.append(text)

    res = {"size": SIZES[size], "option": OPTIONS[option], "W": W, "H": H, "plots": W * H}
    v1 = (V1_CELLS[size] * 4) ** 2
    res["v1plots"] = v1
    res["shareOfV1"] = round(100.0 * W * H / v1, 1)
    world = ns["WORLDS"][size]
    normal = world[6] * world[7] * 16
    res["normalMapPlots"] = normal

    rx = g.rx
    res["rings"] = {"rStart": g.rStart, "rLand": g.rLand, "rEarth": g.rEarth, "rOrbit": g.rOrbit, "rCis": g.rCis}
    res["ringsPlots"] = dict((k, round(v * rx, 2)) for k, v in res["rings"].items())
    check(0 < g.rStart < g.rLand < g.rEarth < g.rOrbit < g.rCis < 1.0, "ring radii out of order")
    check((g.rEarth - g.rLand) * rx >= 2.5 - 1e-9, "ocean rim thinner than 2.5 plots")
    check((g.rOrbit - g.rEarth) * rx >= 1.5 - 1e-9, "orbit ring thinner than 1.5 plots")

    counts = {}
    for k in kind:
        counts[K[k]] = counts.get(K[k], 0) + 1
    res["kinds"] = counts
    disc = counts.get("EARTH", 0) + counts.get("RIM", 0)
    res["earthDisc"] = disc
    res["earthDiscVsNormal"] = round(100.0 * disc / normal, 1)
    for name in ("EARTH", "RIM", "ORBIT", "CIS", "INNER", "NEA", "BELT", "OUTER", "TNO", "OORT", "BODY"):
        check(counts.get(name, 0) > 0, "no %s plots" % name)

    # which kinds touch which (8-neighbourhood)
    pairs = set()
    for y in range(H):
        for x in range(W):
            a = kind[y * W + x]
            for (dx, dy) in ((1, 0), (0, 1), (1, 1), (1, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < W and 0 <= yy < H:
                    b = kind[yy * W + xx]
                    if a != b:
                        pairs.add(tuple(sorted((K[a], K[b]))))
    res["touching"] = sorted("%s-%s" % p for p in pairs)
    allowed_for = {
        "EARTH": {"RIM"},
        "RIM": {"EARTH", "ORBIT"},
        "ORBIT": {"RIM", "CIS"},
        "CIS": {"ORBIT", "NEA", "BODY"},
    }
    for (a, b) in pairs:
        for (p, q) in ((a, b), (b, a)):
            if p in allowed_for:
                check(q in allowed_for[p], "%s plots touch %s plots" % (p, q))

    # bodies
    lat = {}
    bodies = []
    for j, name in enumerate(g.bodyName):
        X, Y, R = g.bodyX[j], g.bodyY[j], g.bodyR[j]
        check(X == int(X) and Y == int(Y), "%s: centre is not on a plot" % name)
        L = lattice(X, Y, R)
        lat[name] = L
        got = set((i % W, i // W) for i in g.bodyPlots[name])
        xs = [p[0] for p in L]
        ys = [p[1] for p in L]
        margin = min(min(xs), min(ys), W - 1 - max(xs), H - 1 - max(ys))
        check(margin >= 1, "%s: disc reaches the outermost row/column or beyond (margin %d)" % (name, margin))
        check(got == L, "%s: has %d plots, its full disc has %d (clipped or overlapped)" % (name, len(got), len(L)))
        for (x, y) in got:
            check(kind[y * W + x] == script.K_BODY, "%s: plot not marked as body" % name)
        d = ((X - g.cx) ** 2 + (Y - g.cy) ** 2) ** 0.5
        bodies.append({"name": name, "x": int(X), "y": int(Y), "radius": round(R, 2), "plots": len(got),
                       "edgeMargin": margin, "distPlots": round(d, 1), "distShare": round(d / rx, 3)})
    res["bodies"] = bodies

    names = list(g.bodyName)
    min_gap = None
    for a in range(len(names)):
        for b in range(a + 1, len(names)):
            gap = cheb_gap(lat[names[a]], lat[names[b]])
            if min_gap is None or gap < min_gap[0]:
                min_gap = (gap, names[a], names[b])
            check(gap >= 2, "%s and %s: fewer than one free plot between them (gap %d)" % (names[a], names[b], gap))
    res["closestBodies"] = "%s-%s: %d free plot(s) between" % (min_gap[1], min_gap[2], min_gap[0] - 1)

    owner = {}
    for name in names:
        for p in lat[name]:
            owner[p] = name
    planet_of = {}
    for (sName, bRing, lMoons, lSmall, a) in g.giants:
        planet_of[sName] = sName
        for m in lMoons:
            planet_of[m] = sName
    allowed_around = {"MOON": {"CIS"}}
    for n in ("SUN", "MERCURY", "VENUS", "MARS"):
        allowed_around[n] = {"INNER", "NEA", "BELT"}
    for n in planet_of:
        allowed_around[n] = {"OUTER"}
    for name in names:
        seen = set()
        for (x, y) in lat[name]:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    p = (x + dx, y + dy)
                    if p in lat[name]:
                        continue
                    if not (0 <= p[0] < W and 0 <= p[1] < H):
                        continue    # already reported as reaching the edge
                    seen.add(K[kind[p[1] * W + p[0]]])
        check(seen <= allowed_around[name], "%s touches %s" % (name, ",".join(sorted(seen - allowed_around[name]))))

    # Titan
    j = g.bodyIndex["TITAN"]
    tx, ty = int(g.bodyX[j]), int(g.bodyY[j])
    titan = lat["TITAN"]
    for radius in (1, 2, 3):
        inside = all((tx + dx, ty + dy) in titan for (dx, dy) in fat_cross(radius))
        res["titanHoldsCityRadius%d" % radius] = inside
    check(res["titanHoldsCityRadius2"], "Titan does not hold a radius-2 city cross")
    meth = [(i % W, i // W) for i in g.methanePlots]
    res["methaneSeas"] = len(meth)
    check(len(meth) >= 2, "fewer than two methane seas")
    check((tx, ty) not in meth, "Titan's centre plot is a sea")
    for a in range(len(meth)):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                check((meth[a][0] + dx, meth[a][1] + dy) in titan, "methane sea touches the edge of Titan")
        for b in range(a + 1, len(meth)):
            check(max(abs(meth[a][0] - meth[b][0]), abs(meth[a][1] - meth[b][1])) >= 2, "two methane seas side by side")
    res["titanWorkedByCentreCity"] = len([1 for (dx, dy) in fat_cross(2) if (tx + dx, ty + dy) in meth])

    # rings and small moons
    rings = {}
    for (sName, bRing, lMoons, lSmall, a) in g.giants:
        ring = set((i % W, i // W) for i in g.ringPlots[sName])
        seats = set((i % W, i // W) for i in g.smallMoonPlots[sName])
        touch = set()
        for (x, y) in lat[sName]:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    p = (x + dx, y + dy)
                    if p not in lat[sName]:
                        touch.add(p)
        check(len(seats) == len(lSmall), "%s: %d small-moon seats for %d bearings" % (sName, len(seats), len(lSmall)))
        check(seats <= touch, "%s: a small-moon seat does not touch the planet" % sName)
        check(not (ring & seats), "%s: ring and small-moon seats overlap" % sName)
        for p in ring | seats:
            check(kind[p[1] * W + p[0]] == script.K_OUTER, "%s: ring/seat plot is not outer-system space" % sName)
        if bRing:
            check(ring | seats == touch, "%s: ring is not closed (%d of %d plots)" % (sName, len(ring | seats), len(touch)))
        else:
            check(len(ring) == 0, "%s: unexpected ring" % sName)
        rings[sName] = {"ring": len(ring), "smallMoons": len(seats)}
    res["rings_"] = rings

    # Mars
    mars = lat["MARS"]
    ice = set((i % W, i // W) for i in g.marsIce)
    check(ice <= mars, "Mars ice outside Mars")
    top = max(p[1] for p in mars)
    bottom = min(p[1] for p in mars)
    check(any(p[1] == top for p in ice), "Mars: no ice in its northernmost row")
    check(any(p[1] == bottom for p in ice), "Mars: no ice in its southernmost row")
    north = len([p for p in ice if p[1] > g.bodyY[g.bodyIndex["MARS"]]])
    res["marsIce"] = {"plots": len(ice), "north": north, "south": len(ice) - north, "share": round(100.0 * len(ice) / len(mars), 1)}
    check(north >= 1 and len(ice) - north >= 1, "Mars: a pole without ice")

    # start zone
    start = set(g.startPlots)
    res["startZone"] = len(start)
    worst = 10 ** 9
    space = [(i % W, i // W) for i in range(W * H) if kind[i] not in (script.K_EARTH, script.K_RIM)]
    # distance from the start zone to space: enough to test the ring of start plots nearest to the edge
    edge_start = [i for i in g.startPlots if ((i % W - g.cx) ** 2 + (i // W - g.cy) ** 2) ** 0.5 >= g.rStart * rx - 1.5]
    near_space = [p for p in space if ((p[0] - g.cx) ** 2 + (p[1] - g.cy) ** 2) ** 0.5 <= g.rOrbit * rx + 1.5]
    for i in edge_start:
        x, y = i % W, i // W
        for (sx, sy) in near_space:
            d = max(abs(x - sx), abs(y - sy))
            if d < worst:
                worst = d
    res["startZoneToSpace"] = worst
    check(worst >= 7, "a start-zone plot is only %d plots from space" % worst)

    # corners
    corners = [dict(OUTER=0, TNO=0, OORT=0) for _ in range(4)]
    for i in range(W * H):
        n = K[kind[i]]
        if n in ("OUTER", "TNO", "OORT"):
            corners[g.corner(i)][n] += 1
    res["corners"] = corners
    for c in corners:
        check(c["TNO"] >= 8 and c["OORT"] >= 4, "a corner has too little trans-Neptunian space: %r" % c)

    res["fails"] = fails
    return res, g


def picture(script, g):
    K = dict((v, k[2:]) for k, v in script.__dict__.items() if k.startswith("K_") and isinstance(v, int))
    sym = {"EARTH": "#", "RIM": " ", "ORBIT": "o", "CIS": ",", "INNER": ".", "NEA": "'", "BELT": "b", "OUTER": ":", "TNO": ";", "OORT": "%"}
    letter = {"MOON": "M", "SUN": "*", "MERCURY": "m", "VENUS": "V", "MARS": "R", "JUPITER": "J", "SATURN": "S", "URANUS": "U",
              "NEPTUNE": "N", "IO": "i", "EUROPA": "e", "GANYMEDE": "g", "CALLISTO": "c", "TITAN": "T", "ENCELADUS": "n",
              "UMBRIEL": "u", "TRITON": "t"}
    cell = {}
    for name in g.bodyName:
        for i in g.bodyPlots[name]:
            cell[i] = letter[name]
    for i in g.marsIce:
        cell[i] = "I"
    for i in g.methanePlots:
        cell[i] = "~"
    for name in g.ringPlots:
        for i in g.ringPlots[name]:
            cell[i] = "="
        for i in g.smallMoonPlots[name]:
            cell[i] = "@"
    start = set(g.startPlots)
    rows = []
    for y in range(g.H - 1, -1, -1):
        row = []
        for x in range(g.W):
            i = y * g.W + x
            if i in cell:
                row.append(cell[i])
            elif i in start:
                row.append("+")
            else:
                row.append(sym[K[g.kind[i]]])
        rows.append("".join(row))
    return rows


def main():
    path = len(sys.argv) > 1 and sys.argv[1] or host3.SCRIPT_V2
    ns = host3.namespace()
    ns["install_modules"](host3.load, host3.MGU_COPY)
    script = ns["load_script"](host3.load, path)
    out = []
    tables = []
    total_fail = 0
    pictures = {}
    for size in range(8):
        for option in range(3):
            res, g = analyse(script, ns, size, option)
            tables.append(res)
            total_fail += len(res["fails"])
            out.append("=" * 100)
            out.append("%s, %s: grid %dx%d = %d plots (v1: %d, now %.1f%% of it)" % (res["size"], res["option"], res["W"], res["H"], res["plots"], res["v1plots"], res["shareOfV1"]))
            rp = res["ringsPlots"]
            out.append("  rings in plots from the centre: start zone %.1f | land %.1f | Earth disc %.1f | orbit %.1f | cislunar %.1f | half grid %.1f"
                       % (rp["rStart"], rp["rLand"], rp["rEarth"], rp["rOrbit"], rp["rCis"], g.rx))
            out.append("  Earth disc share of half the grid: %.3f;  Earth disc %d plots = %.1f%% of a normal %s map (%d)"
                       % (g.rEarth, res["earthDisc"], res["earthDiscVsNormal"], res["size"], res["normalMapPlots"]))
            out.append("  plots by kind: " + ", ".join("%s %d" % (k, res["kinds"][k]) for k in ("EARTH", "RIM", "ORBIT", "CIS", "INNER", "NEA", "BELT", "OUTER", "TNO", "OORT", "BODY")))
            out.append("  kinds that touch: " + " ".join(res["touching"]))
            out.append("  %-10s %5s %5s %7s %6s %7s %7s" % ("body", "x", "y", "radius", "plots", "margin", "dist"))
            for b in res["bodies"]:
                out.append("  %-10s %5d %5d %7.2f %6d %7d %7.3f" % (b["name"], b["x"], b["y"], b["radius"], b["plots"], b["edgeMargin"], b["distShare"]))
            out.append("  closest pair of bodies: " + res["closestBodies"])
            out.append("  Titan holds a city's work area of radius 1/2/3: %s/%s/%s; methane seas: %d (%d inside a radius-2 city at Titan's centre)"
                       % (res["titanHoldsCityRadius1"], res["titanHoldsCityRadius2"], res["titanHoldsCityRadius3"], res["methaneSeas"], res["titanWorkedByCentreCity"]))
            out.append("  rings / small moons: " + ", ".join("%s %d/%d" % (k, v["ring"], v["smallMoons"]) for k, v in res["rings_"].items()))
            out.append("  Mars ice: %(plots)d plots (%(north)d north, %(south)d south) = %(share).1f%% of Mars" % res["marsIce"])
            out.append("  start zone: %d plots, nearest space plot %d plots away" % (res["startZone"], res["startZoneToSpace"]))
            out.append("  corners (OUTER/TNO/OORT): " + "  ".join("%d/%d/%d" % (c["OUTER"], c["TNO"], c["OORT"]) for c in res["corners"]))
            if res["fails"]:
                for f in sorted(set(res["fails"])):
                    out.append("  FAIL: " + f)
            else:
                out.append("  all geometry checks passed")
            pictures[(size, option)] = picture(script, g)
    out.append("=" * 100)
    out.append("TOTAL FAILED CHECKS: %d" % total_fail)
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "layout_report.txt"), "w", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    with open(os.path.join(here, "layout_tables.json"), "w", newline="\n") as f:
        json.dump(tables, f, indent=1)
    for (size, option), rows in pictures.items():
        if option == 0 or size in (0, 3):
            with open(os.path.join(here, "layout_%s_opt%d.txt" % (SIZES[size].lower(), option)), "w", newline="\n") as f:
                f.write("\n".join(rows) + "\n")
    print("TOTAL FAILED CHECKS: %d" % total_fail)
    for t in tables:
        if t["fails"]:
            print(t["size"], "/", t["option"], ":", "; ".join(sorted(set(t["fails"]))[:6]))


if __name__ == "__main__":
    main()
