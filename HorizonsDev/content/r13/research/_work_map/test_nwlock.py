# Natural-wonder lock: put a FEATURE_PLATY_* on 40 plots that T0 would change; T0 must leave them and their 8 neighbours alone.
import sys
sys.dont_write_bytecode = True
from test_rules import load, R
d, g, tn, fn = load(6, 2)
nw = [k for k, f in enumerate(fn) if f.startswith("FEATURE_PLATY_")][0]
ctx = R.prepare(g, tn, fn, oceanMin=26)
S = R.state(ctx, 1000, 1000, 0)
pick = sorted(S)[::max(1, len(S) // 40)][:40]
g2 = dict(g)
g2["feat"] = list(g["feat"])
for i in pick:
	g2["feat"][i] = nw
ctx2 = R.prepare(g2, tn, fn, oceanMin=26)
S2 = R.state(ctx2, 1000, 1000, 0)
near = set(pick)
for i in pick:
	near.update(ctx2["nb"][i])
bad = [i for i in near if i in S2]
print("feature", fn[nw], "locked plots", len(near), "changed anyway", len(bad), "| T0 changes", len(S), "->", len(S2))
