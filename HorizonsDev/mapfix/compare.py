# Before/after proof: runs the ORIGINAL and the PATCHED script on identical worlds and checks, per map size,
#   1. plot types identical                      2. zone of every plot identical
#   3. the 7 pre-existing bodies keep exactly the same plot sets
#   4. Uranus/Neptune discs: non-empty, fully inside the grid (captured == unclipped lattice count)
#   5. no plot lies in two body discs
#   6. the terrain FAMILY of every plot is unchanged except on the new Uranus/Neptune plots, which were
#      OUTER/TNO-family before (so nothing was taken from Earth, the rim, cislunar space, the inner ring or a body)
#   7. at least one TERRAIN_URANUS, TERRAIN_UMBRIEL, TERRAIN_NEPTUNE and TERRAIN_TRITON plot
# Usage: python compare.py [--scale 4|1] [--options 0,1,2] [--seeds 1,2]
import sys
import math
import os
from collections import Counter

import sol_harness as H
from common import SOL, HERE


def arg(name, default):
    if name in sys.argv:
        return sys.argv[sys.argv.index(name) + 1]
    return default


FAMILY = {}
for n in H.TERRAIN_NAMES[:42]:
    FAMILY[n] = "EARTH"
for n in H.TERRAIN_NAMES:
    if n in FAMILY:
        continue
    if n.startswith("TERRAIN_LUNAR_"):
        FAMILY[n] = "MOON"
    elif n.startswith("TERRAIN_MARTIAN_"):
        FAMILY[n] = "MARS"
    elif n.startswith("TERRAIN_VENUS"):
        FAMILY[n] = "VENUS"
FAMILY.update({
    "TERRAIN_SUN": "SUN", "TERRAIN_MERCURY": "MERCURY",
    "TERRAIN_JUPITER": "JUPITER", "TERRAIN_IO": "JUPITER", "TERRAIN_EUROPA": "JUPITER", "TERRAIN_GANYMEDE": "JUPITER", "TERRAIN_CALLISTO": "JUPITER",
    "TERRAIN_SATURN": "SATURN", "TERRAIN_TITAN": "SATURN", "TERRAIN_ENCELADUS": "SATURN",
    "TERRAIN_URANUS": "URANUS", "TERRAIN_UMBRIEL": "URANUS",
    "TERRAIN_NEPTUNE": "NEPTUNE", "TERRAIN_TRITON": "NEPTUNE",
    "TERRAIN_CISLUNAR_SPACE": "CIS",
    "TERRAIN_INNER_SOLAR_SYSTEM": "INNER", "TERRAIN_ASTEROID_SURFACE": "INNER",
    "TERRAIN_OUTER_SOLAR_SYSTEM": "OUTER",
    "TERRAIN_TRANSNEPTUNIAN_SPACE": "TNO", "TERRAIN_KUIPER_BELT_OBJECT": "TNO",
})
OLD_BODIES = ["MOON", "SUN", "MERCURY", "VENUS", "MARS", "JUPITER", "SATURN"]
ICE = ["URANUS", "NEPTUNE"]


def fam(t):
    return FAMILY[H.TERRAIN_NAMES[t]]


def main():
    scale = int(arg("--scale", "4"))
    options = [int(v) for v in arg("--options", "0").split(",")]
    seeds = [int(v) for v in arg("--seeds", "1").split(",")]
    orig = H.load_script(SOL)
    new = H.load_script(os.path.join(HERE, "C2C_Sol_patched.py"))
    all_ok = True
    print("scale x%d   options %s   seeds %s" % (scale, options, seeds))
    hdr = "%-9s %-9s %-3s %-4s | %-18s %-18s | %-12s %-12s | %-9s %-8s | %s" % (
        "size", "grid", "opt", "seed", "URANUS gas+Umbriel", "NEPTUNE gas+Triton", "U from O/T", "N from O/T", "gapOther", "gapEdge", "checks")
    print(hdr)
    for option in options:
        for seed in seeds:
            for size in range(8):
                a = H.run_map(orig, size, option=option, seed=seed, scale=scale, do_extras=False)
                b = H.run_map(new, size, option=option, seed=seed, scale=scale, do_extras=False)
                W, Hh = a.W, a.H
                fails = []
                if a.plotTypes != b.plotTypes:
                    fails.append("plotTypes differ")
                if a.zones != b.zones:
                    fails.append("zones differ")
                for n in OLD_BODIES:
                    if a.body_plots[n] != b.body_plots[n]:
                        fails.append("%s plot set changed" % n)
                if a.body_plots["URANUS"] or a.body_plots["NEPTUNE"]:
                    fails.append("original unexpectedly has ice-giant plots")
                ice_idx = {}
                for n in ICE:
                    pl = b.body_plots[n]
                    if not pl:
                        fails.append("%s has no plots" % n)
                    if len(pl) != b.centres[n]["unclipped"]:
                        fails.append("%s clipped %d/%d" % (n, len(pl), b.centres[n]["unclipped"]))
                    for (x, y) in pl:
                        if not (0 <= x < W and 0 <= y < Hh):
                            fails.append("%s plot out of grid" % n)
                    ice_idx[n] = set(y * W + x for (x, y) in pl)
                if b.multi_body:
                    fails.append("%d plots in 2+ discs" % len(b.multi_body))
                if a.bodyat_mismatch or b.bodyat_mismatch:
                    fails.append("bodyAt disagrees with independent disc test (%d/%d)" % (a.bodyat_mismatch, b.bodyat_mismatch))
                if b.unknown_names:
                    fails.append("unknown terrain names %s" % b.unknown_names)
                # family diff
                changed = set(i for i in range(W * Hh) if fam(a.terrain[i]) != fam(b.terrain[i]))
                all_ice = ice_idx["URANUS"] | ice_idx["NEPTUNE"]
                if changed != all_ice:
                    fails.append("family changed on %d plots outside the new discs, %d disc plots unchanged" % (len(changed - all_ice), len(all_ice - changed)))
                src = {}
                for n in ICE:
                    c = Counter(fam(a.terrain[i]) for i in ice_idx[n])
                    src[n] = c
                    if set(c) - set(["OUTER", "TNO"]):
                        fails.append("%s took plots from %s" % (n, dict(c)))
                    zc = Counter(a.zones[i] for i in ice_idx[n])
                    if set(zc) - set(["OUTER", "TNO"]):
                        fails.append("%s lies in zones %s" % (n, dict(zc)))
                # family totals
                fa = Counter(fam(t) for t in a.terrain)
                fb = Counter(fam(t) for t in b.terrain)
                for f in ("EARTH", "MOON", "SUN", "MERCURY", "VENUS", "MARS", "JUPITER", "SATURN", "CIS", "INNER"):
                    if fa[f] != fb[f]:
                        fails.append("family %s count %d -> %d" % (f, fa[f], fb[f]))
                if fa["OUTER"] - fb["OUTER"] != src["URANUS"]["OUTER"] + src["NEPTUNE"]["OUTER"]:
                    fails.append("OUTER bookkeeping")
                if fa["TNO"] - fb["TNO"] != src["URANUS"]["TNO"] + src["NEPTUNE"]["TNO"]:
                    fails.append("TNO bookkeeping")
                # required terrains
                tc = b.terr_count
                for t in ("TERRAIN_URANUS", "TERRAIN_UMBRIEL", "TERRAIN_NEPTUNE", "TERRAIN_TRITON"):
                    if tc.get(t, 0) < 1:
                        fails.append("no %s" % t)
                # Earth terrain identical plot-by-plot? (RNG stream shifts, so only report)
                earth_same = all(a.terrain[i] == b.terrain[i] for i in range(W * Hh) if a.zones[i] in ("EARTH", "RIM"))
                # gaps
                others = []
                for n in OLD_BODIES:
                    others.extend(b.body_plots[n])
                gap_other = 1e9
                gap_edge = 1e9
                for n in ICE:
                    for (x, y) in b.body_plots[n]:
                        gap_edge = min(gap_edge, x, y, W - 1 - x, Hh - 1 - y)
                    # distance to nearest other-body plot (only Jupiter/Saturn/Mars/Venus can be remotely near)
                    for (x, y) in b.body_plots[n]:
                        for (ox, oy) in others:
                            d = math.hypot(x - ox, y - oy)
                            if d < gap_other:
                                gap_other = d
                ok = not fails
                all_ok = all_ok and ok
                print("%-9s %-9s %-3d %-4d | %-18s %-18s | %-12s %-12s | %-9.1f %-8d | %s%s" % (
                    H.SIZE_NAMES[size], "%dx%d" % (W, Hh), option, seed,
                    "%d + %d = %d" % (tc.get("TERRAIN_URANUS", 0), tc.get("TERRAIN_UMBRIEL", 0), len(b.body_plots["URANUS"])),
                    "%d + %d = %d" % (tc.get("TERRAIN_NEPTUNE", 0), tc.get("TERRAIN_TRITON", 0), len(b.body_plots["NEPTUNE"])),
                    "%d/%d" % (src["URANUS"]["OUTER"], src["URANUS"]["TNO"]),
                    "%d/%d" % (src["NEPTUNE"]["OUTER"], src["NEPTUNE"]["TNO"]),
                    gap_other, gap_edge,
                    ok and "PASS" or ("FAIL: " + "; ".join(fails)),
                    earth_same and "  (Earth terrain bit-identical)" or "  (Earth terrain differs plot-wise: RNG stream shift)"))
    print("\nOVERALL:", all_ok and "ALL CHECKS PASS" or "FAILURES PRESENT")


if __name__ == "__main__":
    main()
