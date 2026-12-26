# Offline check of staging\DM\Python\Contrib\HzDeepTimeRules.py on the dumped emulator maps (Python 3).
import sys, json, os, time
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HZ, "staging", "DM", "Python", "Contrib"))
import HzDeepTimeRules as R


def grid_of(d):
	W, H = d["W"], d["H"]
	n = W * H
	zone = [0] * n
	for i in d["rimPlots"]:
		zone[i] = 1
	for i in d["earthPlots"]:
		zone[i] = 2
	river = [0] * n
	for i in range(n):
		x, y = i % W, i // W
		if d["nOf"][i] or d["wOf"][i]:
			river[i] = 1
		# a plot is river side if the edge is on any side (N of the plot below / W of the plot to the right)
		for (dx, dy) in ((0, 1), (-1, 0)):
			xx, yy = x + dx, y + dy
			if 0 <= xx < W and 0 <= yy < H:
				j = yy * W + xx
				if (dy and d["nOf"][j]) or (dx and d["wOf"][j]):
					river[i] = 1
	return {"W": W, "H": H, "wrapX": 0, "wrapY": 0, "pt": d["plotType"], "ter": d["terrain"], "feat": d["feature"],
		"zone": zone, "river": river}


def load(size, seed):
	d = json.load(open(os.path.join(HERE, "map_s%d_seed%d_c0_sea2.json" % (size, seed))))
	tn = list(d["TERRAINS"]) + ["TERRAIN_HZ_SHELF"]
	return d, grid_of(d), tn, d["FEATURES"]


def census(ctx, S):
	N = ctx["N"]
	land = ice = cold = shelf = lakes = 0
	n = ctx["W"] * ctx["H"]
	for i in range(n):
		if ctx["zone"][i] != 2:
			continue
		p, t, f = R.target(ctx, S, i)
		nm = N.tname(t)
		if p != 3:
			land += 1
			ice += nm == "ICE"
			cold += nm in ("ICE", "PERMAFROST", "TUNDRA", "JAGGED")
			shelf += ctx["pt"][i] == 3
		elif ctx["pt"][i] != 3:
			lakes += 1
	return land, ice, cold, shelf, lakes


if __name__ == "__main__" and not "repro" in sys.argv:
	for size, seeds in ((6, range(1, 9)), (3, range(1, 4))):
		for seed in seeds:
			d, g, tn, fn = load(size, seed)
			t0 = time.time()
			ctx = R.prepare(g, tn, fn, oceanMin={6: 26, 3: 14}[size])
			tp = time.time() - t0
			assert R.state(ctx, 0, 0, 0) == {}
			assert R.world(ctx, 0, 0, 0, 0, 0) == {}
			S = R.state(ctx, 1000, 1000, 0)
			c0 = census(ctx, {})
			c1 = census(ctx, S)
			L = ctx["lines"]
			print("s%d seed%d prep %.2fs lines %s %s shelf %d pluv %d | base land %d ice %d cold %d | T0 changed %d land %d ice %.1f%% cold %.1f%% shelf %d lakes %d"
				% (size, seed, tp, L[0], L[1], len(ctx["shelf"]), len(ctx["pluvial"]), c0[0], c0[1], c0[2], len(S), c1[0],
				100.0 * c1[1] / c1[0], 100.0 * c1[2] / c1[0], c1[3], c1[4]))


def repro(size, seed):
	"live map = T0 applied; stored = HzDT1 strings; the run time rebuilds every state from those alone"
	d, g, tn, fn = load(size, seed)
	om = {6: 26, 3: 14}[size]
	ctx = R.prepare(g, tn, fn, oceanMin=om)
	S0 = R.state(ctx, 1000, 1000, 0)
	live = dict(g)
	live["pt"], live["ter"], live["feat"] = list(g["pt"]), list(g["ter"]), list(g["feat"])
	strings = {}
	for i in sorted(S0):
		strings[i] = R.packPlot(g["pt"][i], g["ter"][i], g["feat"][i], 0, -1, -1, ctx["shelf"].get(i, 0))
		live["pt"][i], live["ter"][i], live["feat"][i] = S0[i]
	head = R.packHeader(ctx)
	# --- run time: only `live`, the strings and the header
	stored = dict((i, R.unpackPlot(s)) for (i, s) in strings.items())
	b = R.baseline(live, stored)
	b["zone"] = R.earthZone(b, tn)
	ctx2 = R.prepare(b, tn, fn, oceanMin=om, header=R.unpackHeader(head), stored=stored)
	bad = 0
	combos = [(c, s, gr, 0, 0) for (_, c, s, gr, _) in R.STATES] + [(0, 0, 1, r, dr) for r in (-2, -1, 1, 2) for dr in (-1, 0, 1, 2)]
	for (c, s, gr, r, dr) in combos:
		if R.world(ctx, c, s, gr, r, dr) != R.world(ctx2, c, s, gr, r, dr):
			bad += 1
	kinds = []
	prev = S0
	for (name, c, s, gr, col) in R.STATES[1:]:
		S = R.state(ctx2, c, s, gr)
		D = R.diff(ctx2, prev, S)
		k = {}
		for e in D:
			k[e[6]] = k.get(e[6], 0) + 1
		late = sum(1 for e in D if e[0] == 4 and e[1] >= 1000)
		kinds.append("%s:%d(%s; cut %d)" % (name, len(D), ",".join("%s %d" % kv for kv in sorted(k.items())), late))
		prev = S
	print("s%d seed%d stored %d header %d chars, mismatching states %d/%d, zone diff %d" % (size, seed, len(strings), len(head),
		bad, len(combos), sum(1 for i in range(len(b["zone"])) if bool(b["zone"][i]) != bool(g["zone"][i]))))
	print("   " + " | ".join(kinds))


if __name__ == "__main__" and "repro" in sys.argv:
	for (size, seed) in ((6, 2), (6, 5), (3, 1)):
		repro(size, seed)
