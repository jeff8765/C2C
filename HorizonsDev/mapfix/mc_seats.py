# Monte-Carlo over map seeds of the dice-driven part (moon sprinkling), using the scripts' REAL code paths
# (SolTerrainGenerator.generateTerrainAtPlot, plus seatIceGiants for the patched script) but only on the plots of
# the gas/ice giants, so thousands of seeds are cheap.
#   - patched script: min / mean / max plots of TERRAIN_URANUS, UMBRIEL, NEPTUNE, TRITON over the seeds, and how
#     often the dice ALONE (before seatIceGiants) would have produced no moon.
#   - original script: how often Jupiter / Saturn end up missing one of their moons (pre-existing fragility).
# Usage: python mc_seats.py [--scale 4|1] [--seeds 2000]
import sys
import os
import math
from collections import Counter

import sol_harness as H
from common import SOL, HERE


def arg(name, default):
    if name in sys.argv:
        return sys.argv[sys.argv.index(name) + 1]
    return default


def setup(script, size, scale):
    w = H.WORLD
    w.script = script
    w.worldSize = size
    w.option = 0
    w.seed = 1
    cells = script.getGridSize([size])
    w.W = cells[0] * scale
    w.H = cells[1] * scale
    w.rand = H.MapRand(1)
    w.unknown_names = []
    w.plotTypes = [H.PlotTypes.PLOT_LAND] * (w.W * w.H)
    w.terrain = [-1] * (w.W * w.H)
    return w


def disc_plots(geo, name, W, Hh):
    out = []
    for b in geo.bodies:
        if b[0] != name:
            continue
        a = b[1] * math.pi / 180.0
        bx = geo.cx + math.cos(a) * b[2] * geo.rx
        by = geo.cy + math.sin(a) * b[2] * geo.ry
        r = b[3] * geo.rx
        for x in range(max(0, int(bx - r) - 2), min(W, int(bx + r) + 3)):
            for y in range(max(0, int(by - r) - 2), min(Hh, int(by + r) + 3)):
                hit = geo.bodyAt(x, y)
                if hit is not None and hit[0] == name:
                    out.append((x, y))
    return out


def main():
    scale = int(arg("--scale", "4"))
    nseeds = int(arg("--seeds", "2000"))
    orig = H.load_script(SOL)
    new = H.load_script(os.path.join(HERE, "C2C_Sol_patched.py"))
    T = H.TERRAIN_INDEX

    print("PATCHED script, scale x%d, %d seeds per size (min/mean/max plots over seeds)" % (scale, nseeds))
    print("%-9s %-9s | %-6s %-16s %-16s %-10s | %-6s %-16s %-16s %-10s" % (
        "size", "grid", "Udisc", "TERRAIN_URANUS", "TERRAIN_UMBRIEL", "dice0moon", "Ndisc", "TERRAIN_NEPTUNE", "TERRAIN_TRITON", "dice0moon"))
    worst = dict(TERRAIN_URANUS=10 ** 9, TERRAIN_UMBRIEL=10 ** 9, TERRAIN_NEPTUNE=10 ** 9, TERRAIN_TRITON=10 ** 9)
    for size in range(8):
        w = setup(new, size, scale)
        gen = new.SolTerrainGenerator()
        geo = gen.geo
        W, Hh = w.W, w.H
        plots = {"URANUS": disc_plots(geo, "URANUS", W, Hh), "NEPTUNE": disc_plots(geo, "NEPTUNE", W, Hh)}
        stats = {}
        for (planet, tg, tm) in (("URANUS", "TERRAIN_URANUS", "TERRAIN_UMBRIEL"), ("NEPTUNE", "TERRAIN_NEPTUNE", "TERRAIN_TRITON")):
            gs = []
            ms = []
            dice_zero = 0
            for seed in range(nseeds):
                w.rand = H.MapRand(seed * 2654435761 % (2 ** 31) + size)
                gen.mapRand = w.rand
                gen.icePlots = {"URANUS": [], "NEPTUNE": []}
                data = [0] * (W * Hh)
                for (x, y) in plots[planet]:
                    data[y * W + x] = gen.generateTerrainAtPlot(x, y)
                pre_m = sum(1 for (x, y) in plots[planet] if data[y * W + x] == T[tm])
                if pre_m == 0:
                    dice_zero += 1
                gen.seatIceGiants(data)
                g = sum(1 for (x, y) in plots[planet] if data[y * W + x] == T[tg])
                m = sum(1 for (x, y) in plots[planet] if data[y * W + x] == T[tm])
                assert g + m == len(plots[planet])
                gs.append(g)
                ms.append(m)
            stats[planet] = (len(plots[planet]), min(gs), sum(gs) / float(len(gs)), max(gs), min(ms), sum(ms) / float(len(ms)), max(ms), dice_zero)
            worst[tg] = min(worst[tg], min(gs))
            worst[tm] = min(worst[tm], min(ms))
        u = stats["URANUS"]
        n = stats["NEPTUNE"]
        print("%-9s %-9s | %-6d %-16s %-16s %-10s | %-6d %-16s %-16s %-10s" % (
            H.SIZE_NAMES[size], "%dx%d" % (W, Hh),
            u[0], "%d / %.1f / %d" % (u[1], u[2], u[3]), "%d / %.1f / %d" % (u[4], u[5], u[6]), "%.1f%%" % (100.0 * u[7] / nseeds),
            n[0], "%d / %.1f / %d" % (n[1], n[2], n[3]), "%d / %.1f / %d" % (n[4], n[5], n[6]), "%.1f%%" % (100.0 * n[7] / nseeds)))
    print("worst case over all sizes and seeds:", worst)
    print("GUARANTEE (>=1 of each on every map):", all(v >= 1 for v in worst.values()) and "HOLDS" or "VIOLATED")

    print("\nORIGINAL script, scale x%d, %d seeds per size: share of maps where a listed moon gets ZERO plots (pre-existing, untouched by the fix)" % (scale, nseeds))
    print("%-9s | %-8s %-34s | %-8s %-10s %-10s" % ("size", "Jdisc", "Jupiter: any of Io/Eur/Gan/Cal missing", "Sdisc", "no Titan", "no Encel."))
    for size in range(8):
        w = setup(orig, size, scale)
        gen = orig.SolTerrainGenerator()
        geo = gen.geo
        W, Hh = w.W, w.H
        pj = disc_plots(geo, "JUPITER", W, Hh)
        ps = disc_plots(geo, "SATURN", W, Hh)
        jm = [T["TERRAIN_IO"], T["TERRAIN_EUROPA"], T["TERRAIN_GANYMEDE"], T["TERRAIN_CALLISTO"]]
        miss_j = 0
        miss_t = 0
        miss_e = 0
        for seed in range(nseeds):
            w.rand = H.MapRand(seed * 40503 + size)
            gen.mapRand = w.rand
            cj = Counter(gen.generateTerrainAtPlot(x, y) for (x, y) in pj)
            cs = Counter(gen.generateTerrainAtPlot(x, y) for (x, y) in ps)
            if any(cj.get(t, 0) == 0 for t in jm):
                miss_j += 1
            if cs.get(T["TERRAIN_TITAN"], 0) == 0:
                miss_t += 1
            if cs.get(T["TERRAIN_ENCELADUS"], 0) == 0:
                miss_e += 1
        print("%-9s | %-8d %-34s | %-8d %-10s %-10s" % (H.SIZE_NAMES[size], len(pj), "%.1f%%" % (100.0 * miss_j / nseeds), len(ps),
                                                       "%.1f%%" % (100.0 * miss_t / nseeds), "%.1f%%" % (100.0 * miss_e / nseeds)))


if __name__ == "__main__":
    main()
