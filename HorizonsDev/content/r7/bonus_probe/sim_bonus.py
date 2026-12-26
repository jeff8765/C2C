# -*- coding: utf-8 -*-
"""Round 7 engine research: OFFLINE simulation of the DLL's default bonus placement on C2C_Sol maps.

What it is
    The Sol map script does not override bonus placement, so the DLL's CvMapGenerator::addBonuses() places every map
    resource (after addFeatures, before the script's afterGeneration).  This script generates Sol maps with the
    emulator that proved map script revision 2 / 3 (HorizonsDev\\mapfix\\v2\\proofs: civstub.py + the unmodified
    CvMapGeneratorUtil.py + the installed PrivateMaps\\C2C_Sol.py) and then runs a PORT of
        CvMapGenerator::addBonuses / addUniqueBonusType / addNonUniqueBonusType / setBonusClusterValues /
        placeBonusWithCluster / canPlaceBonusAt / calculateNumBonusesToAdd   (CvMapGenerator.cpp 40-131, 563-758, 1003-1037)
        CvPlot::canHaveBonus                                                (CvPlot.cpp 2772-2855)
        CvArea::countNumUniqueBonusTypes                                    (CvArea.cpp 435-448)
    on that map, with the bonus XML of the INSTALLED mod (bonuses.tsv from bonus_tables.py) plus, optionally, new
    candidate resources from a JSON file.  Then the script's own afterGeneration runs (placeC2CBonuses swaps a few
    animals), and the copies of every resource are counted - the same moment at which the game prints its
    "[MGU] After adjustment" statistics, so the numbers can be compared with real runs (mapstats.tsv).

What it is not
    * Not the game.  The random numbers are Python's, not the game's sequence: only distributions are comparable.
    * Start normalisation (CvGame::normalizeAddFoodBonuses / normalizeAddExtras) is NOT simulated; neither are goody huts.
    * Only the Sol map script (the emulator knows no other).

Usage
    python sim_bonus.py --size 3 --seeds 1-6                      installed bonuses only, Standard
    python sim_bonus.py --size 0 --seeds 1-20 --players 2         Duel (compare with the 61 real Duel runs)
    python sim_bonus.py --size 3 --seeds 1-6 --extra cand.json    plus candidates (appended after the live ones)
    Output: a table on stdout and sim_<tag>.tsv next to this file.

Candidate file (JSON list); every key is optional except Type; names and defaults as in the bonus XML:
    {"Type": "BONUS_HZ_SAFFRON", "cls": "BONUSCLASS_LUXURY", "order": 4, "const": 100, "rands": [25,25,25,25],
     "iTilesPer": 128, "iUniqueRange": 0, "iGroupRange": 0, "iGroupRand": 0, "iMinAreaSize": 3,
     "iMinLatitude": 0, "iMaxLatitude": 90, "bArea": 0, "bHills": 1, "bFlatlands": 1, "bPeaks": 0,
     "bBonusCoastalOnly": 0, "bNoRiverSide": 0, "iMinLandPercent": 0, "iPlayer": 0,
     "terrains": ["TERRAIN_PLAINS"], "features": [], "featterrains": [], "mapcats": ["MAPCATEGORY_EARTH"]}
    A candidate may name a NEW class: {"class": "BONUSCLASS_HZ_SPICE", "iUniqueRange": 1} entries are read as classes.
"""
import argparse
import csv
import json
import os
import random
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
PROOFS = os.path.join(MOD, "HorizonsDev", "mapfix", "v2", "proofs")
SCRIPT = os.path.join(MOD, "PrivateMaps", "C2C_Sol.py")
sys.path.insert(0, PROOFS)
sys.path.insert(0, HERE)
import host3  # noqa: E402
from bonus_tables import files_for, parse, txt  # noqa: E402


class Bonus(object):
    pass


def load_classes():
    out = {}
    for f in files_for(r"CIV4BonusClassInfos\.xml$"):
        root = parse(f)
        for c in root.iter("BonusClassInfo"):
            out[txt(c, "Type")] = int(txt(c, "iUniqueRange", "0"))
    return out


def load_bonuses(extra_path):
    rows = [r for r in csv.DictReader(open(os.path.join(HERE, "bonuses.tsv"), encoding="utf-8"), delimiter="\t") if int(r["order"]) > -1]
    classes = load_classes()
    out = []
    for r in rows:
        b = Bonus()
        b.name = r["Type"]
        b.cls = r["cls"]
        b.order = int(r["order"])
        b.const = int(r["const"])
        b.rands = [int(x) for x in r["rands"].split("/")]
        b.player = int(r["iPlayer"])
        b.tiles = int(r["iTilesPer"])
        b.minland = int(r["iMinLandPercent"])
        b.uniq = int(r["iUniqueRange"])
        b.grange = int(r["iGroupRange"])
        b.grand = int(r["iGroupRand"])
        b.minarea = int(r["iMinAreaSize"])
        b.minlat = int(r["iMinLatitude"])
        b.maxlat = int(r["iMaxLatitude"])
        b.area = r["bArea"] == "1"
        b.hills = r["bHills"] == "1"
        b.flat = r["bFlatlands"] == "1"
        b.peaks = r["bPeaks"] == "1"
        b.coastal = r["bBonusCoastalOnly"] == "1"
        b.noriver = r["bNoRiverSide"] == "1"
        b.T = [x for x in r["terrains"].split(",") if x]
        b.F = [x for x in r["features"].split(",") if x]
        b.FT = [x for x in r["featterrains"].split(",") if x]
        b.cats = [x for x in r["mapcats"].split(",") if x]
        b.new = False
        out.append(b)
    if extra_path:
        for e in json.load(open(extra_path, encoding="utf-8")):
            if "class" in e:
                classes[e["class"]] = int(e.get("iUniqueRange", 0))
                continue
            b = Bonus()
            b.name = e["Type"]
            b.cls = e.get("cls", "BONUSCLASS_MISC")
            b.order = int(e.get("order", 7))
            b.const = int(e.get("const", 0))
            b.rands = list(e.get("rands", [0, 0, 0, 0]))
            b.player = int(e.get("iPlayer", 0))
            b.tiles = int(e.get("iTilesPer", 0))
            b.minland = int(e.get("iMinLandPercent", 0))
            b.uniq = int(e.get("iUniqueRange", 0))
            b.grange = int(e.get("iGroupRange", 0))
            b.grand = int(e.get("iGroupRand", 0))
            b.minarea = int(e.get("iMinAreaSize", 0))
            b.minlat = int(e.get("iMinLatitude", 0))
            b.maxlat = int(e.get("iMaxLatitude", 90))
            b.area = bool(e.get("bArea", 0))
            b.hills = bool(e.get("bHills", 0))
            b.flat = bool(e.get("bFlatlands", 0))
            b.peaks = bool(e.get("bPeaks", 0))
            b.coastal = bool(e.get("bBonusCoastalOnly", 0))
            b.noriver = bool(e.get("bNoRiverSide", 0))
            b.T = list(e.get("terrains", []))
            b.F = list(e.get("features", []))
            b.FT = list(e.get("featterrains", []))
            b.cats = list(e.get("mapcats", []))
            b.new = True
            out.append(b)
    for i, b in enumerate(out):
        b.idx = i
        if b.cls not in classes:
            raise SystemExit("unknown bonus class %s on %s" % (b.cls, b.name))
        b.clsrange = classes[b.cls]
    return out


FAT_CROSS = [(dx, dy) for dx in range(-3, 4) for dy in range(-3, 4) if not (abs(dx) == 3 and abs(dy) >= 2) and not (abs(dy) == 3 and abs(dx) >= 2)]
assert len(FAT_CROSS) == 37


def add_bonuses(ns, bonuses, rng, players, stats):
    """the port; writes ns['G'].bonus"""
    G = ns["G"]
    W, H, n = G.W, G.H, G.numPlots
    ws = G.worldSize
    PLOT_PEAK, PLOT_HILLS, PLOT_LAND, PLOT_OCEAN = ns["PLOT_PEAK"], ns["PLOT_HILLS"], ns["PLOT_LAND"], ns["PLOT_OCEAN"]
    TERRAINS, FEATURES = ns["TERRAINS"], ns["FEATURES"]
    TI, FI = ns["TERRAIN_INDEX"], ns["FEATURE_INDEX"]
    if G.areasDirty:
        ns["recalc_areas"]()
    areaId, areas = G.areaId, G.areas
    pt, terrain, feature, bonus = G.plotType, G.terrain, G.feature, G.bonus
    nobonus = [("bNoBonus" in f[3]) for f in FEATURES]
    aspeak = [("bCountsAsPeak" in f[3]) for f in FEATURES]
    terrcats = [set(t[4]) for t in TERRAINS]
    lat_row = [ns["latitude"](y * W) for y in range(H)]

    # CvPlot::updatePotentialCityWork: some land plot inside the 37-plot city cross
    land = [p != PLOT_OCEAN for p in pt]
    pcw = [False] * n
    for i in range(n):
        if land[i]:
            pcw[i] = True
            continue
        x, y = i % W, i // W
        for dx, dy in FAT_CROSS:
            xx, yy = x + dx, y + dy
            if 0 <= xx < W and 0 <= yy < H and land[yy * W + xx]:
                pcw[i] = True
                break
    coastal_cache = {}
    river_cache = {}
    CyPlot = ns["CyPlot"]
    is_coastal = ns["is_coastal"]

    clsOf = [b.cls for b in bonuses]
    numTotal = [0] * len(bonuses)
    numLand = [0] * len(bonuses)
    uniqueOnArea = {}       # area -> set of bArea bonus indices present

    def static_list(b):
        T = [False] * len(TERRAINS)
        FT = [False] * len(TERRAINS)
        F = [False] * len(FEATURES)
        for x in b.T:
            if x in TI:
                T[TI[x]] = True
        for x in b.FT:
            if x in TI:
                FT[TI[x]] = True
        for x in b.F:
            if x in FI:
                F[FI[x]] = True
        cats = set(b.cats)
        mask = bytearray(n)
        lst = []
        for i in range(n):
            if not pcw[i]:
                continue
            f = feature[i]
            if f >= 0 and nobonus[f]:
                continue
            t = terrain[i]
            if not T[t] and (f < 0 or not F[f] or not FT[t]):
                continue
            p = pt[i]
            if p == PLOT_HILLS:
                if not b.hills:
                    continue
            elif p == PLOT_PEAK or (f >= 0 and aspeak[f]):
                if not b.peaks:
                    continue
            elif p == PLOT_LAND:
                if not b.flat:
                    continue
            if b.coastal:
                c = coastal_cache.get(i)
                if c is None:
                    c = coastal_cache[i] = is_coastal(i, -1)
                if not c:
                    continue
            if b.noriver:
                c = river_cache.get(i)
                if c is None:
                    c = river_cache[i] = CyPlot(i).isRiverSide()
                if c:
                    continue
            if b.minarea > 1 and areas[areaId[i]][1] < b.minarea:
                continue
            la = lat_row[i // W]
            if la > b.maxlat or la < b.minlat:
                continue
            if cats and terrcats[t] and not (cats & terrcats[t]):
                continue
            mask[i] = 1
            lst.append(i)
        return mask, lst

    def place(i, b):
        bonus[i] = b.idx
        numTotal[b.idx] += 1
        if land[i]:
            numLand[b.idx] += 1
        if b.area:
            uniqueOnArea.setdefault(areaId[i], set()).add(b.idx)

    def can_place_at(i, b):
        # CvMapGenerator::canPlaceBonusAt after canHaveBonus (the caller checked the static part and that the plot is free)
        if not land[i] and numLand[b.idx] * 100 // (numTotal[b.idx] + 1) < b.minland:
            return False
        x, y = i % W, i // W
        a = areaId[i]
        r0 = b.clsrange
        if r0 > 0:
            r0 += (ws + 1) // 2
            for dx in range(-r0, r0 + 1):
                xx = x + dx
                if xx < 0 or xx >= W:
                    continue
                for dy in range(-r0, r0 + 1):
                    if dx == 0 and dy == 0:
                        continue
                    yy = y + dy
                    if yy < 0 or yy >= H:
                        continue
                    k = yy * W + xx
                    if areaId[k] == a:
                        o = bonus[k]
                        if o != -1 and (o == b.idx or clsOf[o] == b.cls):
                            return False
        elif r0 < 0:
            r0 = 0
        r1 = b.uniq
        if r1 > 0:
            r1 += ws
            if r1 > r0:
                for dx in range(-r1, r1 + 1):
                    xx = x + dx
                    if xx < 0 or xx >= W:
                        continue
                    for dy in range(-r1, r1 + 1):
                        if -r0 <= dy <= r0 and -r0 <= dx <= r0:
                            continue
                        yy = y + dy
                        if yy < 0 or yy >= H:
                            continue
                        k = yy * W + xx
                        if areaId[k] == a and bonus[k] == b.idx:
                            return False
        return True

    def cluster_values(b):
        gr, grand = b.grange, b.grand
        if gr > 0:
            if grand < 1:
                gr = 0
            elif ws // 3 > 0:
                gr += ws // 3
                grand -= grand * gr // (gr + 4)
                if grand < 0:
                    grand = 1
        return gr, grand, gr + (ws + 1) // 2

    def place_with_cluster(b, mask, cands, gr, grand, maxc, count, area):
        cands = [i for i in cands if area is None or areaId[i] == area]
        rng.shuffle(cands)
        for i in cands:
            if bonus[i] != -1 or not can_place_at(i, b):
                continue
            place(i, b)
            count -= 1
            icl = 0
            brk = False
            x, y = i % W, i // W
            for dx in range(-gr, gr + 1):
                if count == 0 or brk:
                    break
                xx = x + dx
                for dy in range(-gr, gr + 1):
                    if count == 0:
                        break
                    yy = y + dy
                    if xx < 0 or xx >= W or yy < 0 or yy >= H:
                        continue
                    k = yy * W + xx
                    if (area is None or areaId[k] == area) and mask[k] and bonus[k] == -1 and rng.randrange(100) < grand:
                        place(k, b)
                        count -= 1
                        icl += 1
                        if icl == maxc:
                            brk = True
                            break
            if count == 0:
                break
        return count

    def num_to_add(b, cands):
        base = b.const
        for r in b.rands:
            if r > 0:
                base += rng.randrange(r)
        base += players * b.player
        possible = 0
        if b.tiles > 0:
            for i in cands:
                if bonus[i] == -1:
                    possible += 1
            base += possible * 1000 // (b.tiles * (ws + 7))
        base //= 100
        return max(1, base), possible

    for order in range(16):
        for b in bonuses:
            if b.order != order:
                continue
            mask, cands = static_list(b)
            count, possible = num_to_add(b, cands)
            wanted = count
            gr, grand, maxc = cluster_values(b)
            if maxc > count:
                maxc = count
            if b.area:
                tried = set()
                byArea = {}
                for i in cands:
                    byArea.setdefault(areaId[i], []).append(i)
                while True:
                    best, bestv = None, 0
                    for a in range(len(areas)):
                        if a in tried:
                            continue
                        v = areas[a][1] // (len(uniqueOnArea.get(a, ())) + 1)
                        if v > bestv:
                            bestv, best = v, a
                    if best is None:
                        break
                    tried.add(best)
                    if best in byArea:
                        count = place_with_cluster(b, mask, byArea[best], gr, grand, maxc, count, best)
                    if count == 0:
                        break
            else:
                count = place_with_cluster(b, mask, cands, gr, grand, maxc, count, None)
            stats[b.name] = dict(wanted=wanted, possible=possible, static=len(cands), placed=wanted - count)


def run(size, option, seed, climate, sealevel, players, bonuses, verbose=False):
    ns = host3.namespace("stubdata.py")
    # tell the emulator about the candidates (indices after the live map bonuses)
    live = len(ns["BONUSES"])
    for b in bonuses[live:]:
        ns["BONUSES"].append((b.name, b.minlat, b.maxlat, b.order))
        ns["BONUS_INDEX"][b.name] = b.idx
        ns["INFO_TYPES"][b.name] = b.idx
        ns["MAP_BONUSES"].append(b.idx)
    for i, b in enumerate(bonuses[:live]):
        assert ns["BONUSES"][i][0] == b.name, (i, ns["BONUSES"][i][0], b.name)
    ns["install_modules"](ns["LOAD"], host3.MGU_COPY)
    script = ns["load_script"](ns["LOAD"], SCRIPT)
    rng = random.Random(seed * 7919 + 13)
    stats = {}

    class Sink(object):
        def write(self, s):
            pass

        def flush(self):
            pass

    def hook(stage):
        if stage == "features":
            add_bonuses(ns, bonuses, rng, players, stats)

    old = sys.stdout
    if not verbose:
        sys.stdout = Sink()
    try:
        ns["generate_map"](script, size, option, seed, climate, sealevel, players, hook)
    finally:
        sys.stdout = old
    G = ns["G"]
    final = [0] * len(bonuses)
    for v in G.bonus:
        if v >= 0:
            final[v] += 1
    geo = script.getGeometry()
    info = dict(W=G.W, H=G.H, earthLand=sum(1 for i in geo.earthPlots if G.plotType[i] != ns["PLOT_OCEAN"]),
                earthPlots=len(geo.earthPlots) + len(geo.rimPlots), top=G.top)
    return final, stats, info


def parse_seeds(s):
    out = []
    for part in s.split(","):
        if "-" in part:
            a, b = part.split("-")
            out.extend(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", type=int, default=3)
    ap.add_argument("--option", type=int, default=0)
    ap.add_argument("--seeds", default="1-4")
    ap.add_argument("--climate", type=int, default=0)
    ap.add_argument("--sealevel", type=int, default=2)
    ap.add_argument("--players", type=int, default=-1)
    ap.add_argument("--extra", default=None)
    ap.add_argument("--tag", default=None)
    ap.add_argument("--only-new", action="store_true")
    a = ap.parse_args()
    players = a.players if a.players >= 0 else {0: 2, 1: 4, 2: 6, 3: 8, 4: 10, 5: 12, 6: 14, 7: 16}[a.size]
    bonuses = load_bonuses(a.extra)
    seeds = parse_seeds(a.seeds)
    results = []
    statsl = []
    t0 = time.time()
    info = None
    for s in seeds:
        final, stats, info = run(a.size, a.option, s, a.climate, a.sealevel, players, bonuses)
        results.append(final)
        statsl.append(stats)
        sys.stderr.write("seed %d done (%.0f s) grid %dx%d earth land %d\n" % (s, time.time() - t0, info["W"], info["H"], info["earthLand"]))
    # real numbers for comparison
    real = {}
    mp = os.path.join(HERE, "mapstats.tsv")
    key = "%dx%d" % (info["W"], info["H"])
    if os.path.exists(mp):
        rows = list(csv.reader(open(mp, encoding="utf-8"), delimiter="\t"))
        col = [i for i, h in enumerate(rows[0]) if h.startswith(key + " ")]
        if col:
            for r in rows[1:]:
                real[r[0]] = r[col[0]]
    tag = a.tag or ("size%d_%s%s" % (a.size, a.seeds.replace(",", "_"), "_extra" if a.extra else ""))
    out = os.path.join(HERE, "sim_%s.tsv" % tag)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("bonus\tclass\torder\tnew\tsim_min\tsim_median\tsim_max\tsim_mean\twanted_median\tstatic_plots_median\treal_min/med/max(%s)\n" % key)
        print("%-32s %-10s %2s  %-14s %-7s %-7s %s" % ("bonus", "class", "o", "sim min/med/max", "wanted", "static", "real min/med/max " + key))
        for b in bonuses:
            vals = [r[b.idx] for r in results]
            w = [st[b.name]["wanted"] for st in statsl if b.name in st]
            sp = [st[b.name]["static"] for st in statsl if b.name in st]
            line = [b.name, b.cls.replace("BONUSCLASS_", ""), str(b.order), "1" if b.new else "", str(min(vals)), "%g" % statistics.median(vals), str(max(vals)),
                    "%.1f" % (sum(vals) / len(vals)), "%g" % (statistics.median(w) if w else 0), "%g" % (statistics.median(sp) if sp else 0), real.get(b.name, "")]
            f.write("\t".join(line) + "\n")
            if a.only_new and not b.new:
                continue
            print("%-32s %-10s %2d  %-14s %-7s %-7s %s%s" % (b.name[6:], line[1], b.order, "%s/%s/%s" % (line[4], line[5], line[6]), line[8], line[9], real.get(b.name, ""), "   <== NEW" if b.new else ""))
    print("wrote", out, "(%d seeds, %.0f s)" % (len(seeds), time.time() - t0))


if __name__ == "__main__":
    main()
