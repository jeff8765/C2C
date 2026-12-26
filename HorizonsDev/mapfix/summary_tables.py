# Compact before/after tables for the report (default Earth option, one seed).
# Usage: python summary_tables.py [--scale 4|1] [--seed 1]
import os
import sys
from collections import Counter

import sol_harness as H
from common import SOL, HERE


def arg(name, default):
    if name in sys.argv:
        return sys.argv[sys.argv.index(name) + 1]
    return default


scale = int(arg("--scale", "4"))
seed = int(arg("--seed", "1"))
orig = H.load_script(SOL)
new = H.load_script(os.path.join(HERE, "C2C_Sol_patched.py"))
A = [H.run_map(orig, s, option=0, seed=seed, scale=scale, do_extras=False) for s in range(8)]
B = [H.run_map(new, s, option=0, seed=seed, scale=scale, do_extras=False) for s in range(8)]

print("scale x%d, Earth option 0 (rEarth 0.42), seed %d; cell = before/after, single number = identical" % (scale, seed))
print("%-22s" % "grid (plots)" + "".join("%-12s" % ("%dx%d" % (r.W, r.H)) for r in A))
print("%-22s" % "world size" + "".join("%-12s" % H.SIZE_NAMES[r.size] for r in A))


def cell(a, b):
    if a == b:
        return "%d" % a
    return "%d/%d" % (a, b)


print("\n[1] plots inside each body disc (geometry; independent of the seed)")
for n in [b[0] for b in B[0].geo.bodies]:
    print("%-22s" % n + "".join("%-12s" % cell(len(a.body_plots[n]), len(b.body_plots[n])) for (a, b) in zip(A, B)))
print("%-22s" % "SATURN if unclipped" + "".join("%-12d" % b.centres["SATURN"]["unclipped"] for b in B))

print("\n[2] zone plot counts (identical before/after by construction of the patch; verified)")
for z in ("EARTH", "RIM", "CIS", "INNER", "OUTER", "TNO"):
    print("%-22s" % z + "".join("%-12s" % cell(a.zone_count[z], b.zone_count[z]) for (a, b) in zip(A, B)))

print("\n[3] plots per terrain type")
earth = set(H.TERRAIN_NAMES[:42])
names = [n for n in H.TERRAIN_NAMES if n not in earth and any(r.terr_count.get(n, 0) for r in A + B)]
for n in names:
    print("%-22s" % n.replace("TERRAIN_", "") + "".join("%-12s" % cell(a.terr_count.get(n, 0), b.terr_count.get(n, 0)) for (a, b) in zip(A, B)))
print("%-22s" % "(Earth land)" + "".join("%-12s" % cell(sum(v for (k, v) in a.terr_count.items() if k in earth and not H.TERRAIN_IS_WATER[k]),
                                                       sum(v for (k, v) in b.terr_count.items() if k in earth and not H.TERRAIN_IS_WATER[k])) for (a, b) in zip(A, B)))
print("%-22s" % "(Earth water)" + "".join("%-12s" % cell(sum(v for (k, v) in a.terr_count.items() if k in earth and H.TERRAIN_IS_WATER[k]),
                                                        sum(v for (k, v) in b.terr_count.items() if k in earth and H.TERRAIN_IS_WATER[k])) for (a, b) in zip(A, B)))
print("%-22s" % "invalid (-1)" + "".join("%-12s" % cell(a.terr_count.get("<-1 INVALID>", 0), b.terr_count.get("<-1 INVALID>", 0)) for (a, b) in zip(A, B)))
