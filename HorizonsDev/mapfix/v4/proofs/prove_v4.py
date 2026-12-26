# Proofs for C2C_Sol.py revision 4 (Python 3 host; nothing outside this folder is written).
#   python -B prove_v4.py <size> <seed> [players]   -> results\r_s<size>_seed<seed>.json
# One process per map. For the map (size, seed) it generates:
#   v3   ..\..\v3\C2C_Sol.py, stubdata.py (no shelf terrain), option 0
#   H1   v4, stubdata_dt.py (shelf terrain present), options (0, 1) = Holocene
#   H2   v4, stubdata.py (shelf terrain MISSING), options (0, 0) = Ice Age wanted -> must fall back silently
#   H3   v4, stubdata_dt.py, option list (0,) only (a set-up without option 1) -> Holocene
#   I    v4, stubdata_dt.py, options (0, 0) = Ice Age
# and checks: H1 = H2 = H3 = v3 bit for bit (every plot array, river edges, climate rows, script data, starts);
# the Ice Age map's stored strings + header alone rebuild the Holocene baseline (= v3) and every state of
# decision 10; the map script's T0 is exactly the rules' T0 over that baseline; starts for 8/12/16/20 civs.
import hashlib
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
V4 = os.path.dirname(HERE)
SCRIPT_V3 = os.path.join(os.path.dirname(V4), "v3", "C2C_Sol.py")
SCRIPT_V4 = os.environ.get("DM_SCRIPT") or os.path.join(V4, "C2C_Sol.py")	# DM_SCRIPT: a variant (the before copy)
HZ = os.path.dirname(os.path.dirname(V4))
RULES = os.environ.get("DM_RULES") or os.path.join(HZ, "staging", "DM", "Python", "Contrib", "HzDeepTimeRules.py")
RULES_OLD = os.environ.get("DM_RULES_OLD")	# patch 13.1: the rules before it, for what a running game would keep
sys.path.insert(0, HERE)
import host3  # noqa: E402

STARTS = (8, 12, 16, 18, 20)
SEA = int(os.environ.get("DM_SEA", "2"))		# 2 = SEALEVEL_MEDIUM; the player plays 0 = SEALEVEL_VERY_LOW
RESDIR = os.environ.get("DM_RES", "results")
FIELDS = ("plotType", "terrain", "feature", "variety", "bonus", "improvement", "nOf", "wOf", "riverWE", "riverNS",
          "riverID", "climateZone")


def load_rules():
	m = type(sys)("HzDeepTimeRules")
	host3.load(RULES, m.__dict__)
	if os.environ.get("DM_SHIFT"):
		m.PARAMS["shift10"] = int(os.environ["DM_SHIFT"])	# comparison runs only (decision 29: 135 vs 180)
	sys.modules["HzDeepTimeRules"] = m
	return m


def snapshot(ns):
	G = ns["G"]
	d = {}
	for k in FIELDS:
		d[k] = [int(v) for v in getattr(G, k)]
	d["scriptData"] = dict(G.scriptData)
	d["landPlots"] = G.landPlots
	return d


def digest(snap):
	h = hashlib.sha1()
	for k in FIELDS:
		h.update((k + ":" + ",".join(str(v) for v in snap[k])).encode())
	h.update(repr(sorted(snap["scriptData"].items())).encode())
	return h.hexdigest()[:16]


def starts(ns, script, counts):
	G = ns["G"]
	n = G.numPlots
	out = {}
	fb = {}
	for p in counts:
		if hasattr(script, "g_dtStartFallbacks"):
			script.g_dtStartFallbacks = 0
		G.starting = [False] * n
		G.startPlots = {}
		G.foundDirty = {}
		G.numPlayers = p
		out[str(p)] = [int(v) for v in ns["assign_starts"](script, p, "model")]
		fb[str(p)] = getattr(script, "g_dtStartFallbacks", 0)
	G.starting = [False] * n
	G.startPlots = {}
	script._fallbacks = fb
	return out


def generate(data, script_path, size, seed, option, players):
	ns = host3.namespace(data)
	ns["install_modules"](host3.load, host3.MGU_COPY)
	R = load_rules()
	script = ns["load_script"](host3.load, script_path)
	ns["generate_map"](script, size, option, seed, 0, SEA, players, lambda s: None)
	snap = snapshot(ns)
	shelf = dict(getattr(script, "g_dtShelf", {}) or {})
	summary = getattr(script, "g_dtSummary", None)
	snap["starts"] = starts(ns, script, STARTS)
	return ns, script, R, snap, shelf, summary


def main():
	size = int(sys.argv[1])
	seed = int(sys.argv[2])
	players = int(sys.argv[3]) if len(sys.argv) > 3 else {6: 14, 3: 8}.get(size, 8)
	res = {"size": size, "seed": seed, "players": players}

	_, _, _, v3, _, _ = generate("stubdata.py", SCRIPT_V3, size, seed, 0, players)
	ref = digest(v3)
	res["v3"] = ref
	for name, data, opt in (("H1", "stubdata_dt.py", (0, 1)), ("H2", "stubdata.py", (0, 0)), ("H3", "stubdata_dt.py", (0,))):
		_, scr, _, s, shelf, summ = generate(data, SCRIPT_V4, size, seed, opt, players)
		same = digest(s) == ref and s["starts"] == v3["starts"] and s["landPlots"] == v3["landPlots"]
		res[name] = {"same_as_v3": same, "digest": digest(s), "starts_same": s["starts"] == v3["starts"],
			"summary": summ, "shelf": len(shelf)}

	ns, script, R, ice, shelf, summ = generate("stubdata_dt.py", SCRIPT_V4, size, seed, (0, 0), players)
	G = ns["G"]
	n = G.numPlots
	W = G.W
	tn = [t[0] for t in ns["TERRAINS"]]
	fn = [f[0] for f in ns["FEATURES"]]
	geo = script.getGeometry()
	res["I"] = {"summary": summ, "shelf": len(shelf), "digest": digest(ice)}

	# ---- the run time's view: only the live map, the plot strings and the header
	sd = ice["scriptData"]
	head = R.unpackHeader(sd.get(0, ""))
	stored = {}
	for i, s in sd.items():
		v = R.unpackPlot(s)
		if v is not None:
			stored[i] = v
	live = {"W": W, "H": G.H, "wrapX": 0, "wrapY": 0, "pt": ice["plotType"], "ter": ice["terrain"], "feat": ice["feature"]}
	base = R.baseline(live, stored)
	base["zone"] = R.earthZone(base, tn)
	base["river"] = [0] * n
	# rivers are not touched by the pass, so the run time can read them from the live map
	for i in range(n):
		if base["zone"][i] and base["pt"][i] != 3 and ns["CyPlot"](i).isRiverSide():
			base["river"][i] = 1
	featOk = {}
	for f in range(len(fn)):
		featOk[f] = dict((t, 1) for t in ns["FEATURE_TERRAINS"][f].keys())
	om = ns["WORLDS"][size][3]
	ctx_rt = R.prepare(base, tn, fn, featOk, None, om, head, stored)

	# baseline = the Holocene map (v3) in plot type, terrain, feature; stored variety / bonus / improvement = v3's
	bad_base = sum(1 for i in range(n) if (base["pt"][i], base["ter"][i], base["feat"][i]) !=
		(v3["plotType"][i], v3["terrain"][i], v3["feature"][i]))
	bad_extra = sum(1 for i, v in stored.items() if (v[4], v[5]) != (v3["bonus"][i], v3["improvement"][i])
		or (v3["feature"][i] >= 0 and v[3] != v3["variety"][i]))
	# the map script's own context, over the true Holocene map (v3), for comparison
	zone = [0] * n
	riv = [0] * n
	for i in geo.rimPlots:
		zone[i] = 1
	for i in geo.earthPlots:
		zone[i] = 2
	v3grid = {"W": W, "H": G.H, "wrapX": 0, "wrapY": 0, "pt": v3["plotType"], "ter": v3["terrain"], "feat": v3["feature"],
		"zone": zone, "river": base["river"]}
	ctx_ms = R.prepare(v3grid, tn, fn, featOk, None, om)
	S0 = R.state(ctx_rt, *R.STATES[0][1:4])
	bad_live = sum(1 for i in range(n) if R.target(ctx_rt, S0, i) != (ice["plotType"][i], ice["terrain"][i], ice["feature"][i]))
	states = {}
	bad_states = 0
	for (sid, c, s, g, col) in R.STATES:
		a = R.state(ctx_rt, c, s, g)
		b = R.state(ctx_ms, c, s, g)
		states[sid] = a
		if a != b:
			bad_states += 1
	bad_m = 0
	for r in (-2, -1, 1, 2):
		for dr in (-1, 0, 1, 2):
			if R.world(ctx_rt, 0, 0, 1, r, dr) != R.world(ctx_ms, 0, 0, 1, r, dr):
				bad_m += 1
	res["repro"] = {"stored": len(stored), "header": head is not None, "baseline_mismatch": bad_base,
		"stored_extra_mismatch": bad_extra, "live_vs_T0_mismatch": bad_live, "state_mismatch": bad_states,
		"margin_mismatch": bad_m, "states_compared": len(R.STATES), "margins_compared": 16}

	# ---- stats (as MAP_ICEAGE C3) at T0 and at the Holocene, Earth plots only
	def census(pt, ter):
		land = ice_ = cold = 0
		for i in geo.earthPlots:
			if pt[i] != 3:
				land += 1
				nm = tn[ter[i]]
				ice_ += nm == "TERRAIN_ICE"
				cold += nm in ("TERRAIN_ICE", "TERRAIN_PERMAFROST", "TERRAIN_TUNDRA", "TERRAIN_JAGGED")
		return land, ice_, cold
	res["stats"] = {"holocene": census(v3["plotType"], v3["terrain"]), "T0": census(ice["plotType"], ice["terrain"]),
		"shelf_dry": sum(1 for i in shelf), "shelf_terrain": sum(1 for i in geo.earthPlots if tn[ice["terrain"][i]] == "TERRAIN_HZ_SHELF"),
		"pluvial_lakes": sum(1 for i in geo.earthPlots if v3["plotType"][i] != 3 and ice["plotType"][i] == 3),
		"seaice_new": sum(1 for i in range(n) if fn[ice["feature"][i]] == "FEATURE_ICE" and v3["feature"][i] != ice["feature"][i]
			if ice["feature"][i] >= 0),
		"natural_wonders": sum(1 for i in range(n) if ice["feature"][i] >= 0 and "PLATY" in fn[ice["feature"][i]]),
		"diffs": dict((STATE, len(R.diff(ctx_rt, states[prev], states[STATE]))) for (prev, STATE) in
			(("T0", "T1"), ("T1", "T2"), ("T2", "T3"), ("T3", "T4"), ("T4", "T5")))}

	# ---- starts on the Ice Age map
	bad = []
	for p, lst in ice["starts"].items():
		for i in lst:
			if i < 0:
				bad.append((p, i, "DLL fallback"))
				continue
			nm = tn[ice["terrain"][i]]
			nsh = sum(1 for k in ns["G"].nb[i] if k in shelf) if hasattr(ns["G"], "nb") else -1
			if i in shelf or nm in ("TERRAIN_HZ_SHELF", "TERRAIN_ICE", "TERRAIN_PERMAFROST") or nsh > 3:
				bad.append((p, i, nm, nsh))
	# decision 21: every capital judged on the Holocene land (= the v3 map of the same seed)
	import v3_start_areas
	harea = v3_start_areas.areas(v3["plotType"], geo.earthPlots, ns["G"].nb)
	earth = set(geo.earthPlots)

	def ring_perm(i):
		c = 0
		for dy in range(-2, 3):
			for dx in range(-2, 3):
				j = i + dy * W + dx
				if (dx or dy) and j in earth and v3["plotType"][j] != 3:
					c += 1
		return c

	POOR = ("TERRAIN_ICE", "TERRAIN_PERMAFROST", "TERRAIN_TUNDRA", "TERRAIN_JAGGED", "TERRAIN_HZ_SHELF")

	def ring_good(i, snap):
		"non-cold land of rings 1-2: not water, peak, ice, permafrost, tundra, jagged, Shelf Plain or a dry shelf plot (T0 for 'ice')"
		c = 0
		for dy in range(-2, 3):
			for dx in range(-2, 3):
				j = i + dy * W + dx
				if (dx or dy) and j in earth and snap["plotType"][j] not in (0, 3) and tn[snap["terrain"][j]] not in POOR and j not in shelf:
					c += 1
		return c

	res["capitals"] = dict((p, [(i, ring_good(i, ice)) for i in lst]) for p, lst in ice["starts"].items())
	d21 = {}
	for label, st in (("ice", ice["starts"]), ("v3", v3["starts"])):
		for p, lst in st.items():
			cap = [(harea.get(i, 0), ring_perm(i), i) for i in lst if i >= 0]
			d21[label + p] = {"minArea": min(c[0] for c in cap), "minRing": min(c[1] for c in cap),
				"worstArea": min(cap), "worstRing": min(cap, key=lambda c: (c[1], c[0], c[2])),
				"under40": sum(1 for c in cap if c[0] < 40)}
	res["d21"] = d21
	res["fallbacks"] = script._fallbacks
	res["starts"] = {"bad": bad, "n": dict((p, len(l)) for p, l in ice["starts"].items()),
		"terrains": dict((p, sorted(set(tn[ice["terrain"][i]].replace("TERRAIN_", "") for i in l if i >= 0))) for p, l in ice["starts"].items())}

	# ---- patch 13.1 g / h: the sea ice the rules place (water with FEATURE_ICE where the Holocene map has none)
	fIce = fn.index("FEATURE_ICE")
	disc = [i for i in range(n) if base["zone"][i]]

	def iceSet(ctx, S):
		out = set()
		for i in disc:
			(p, t, f) = R.target(ctx, S, i)
			if p == 3 and f == fIce and ctx["feat"][i] != fIce:
				out.add(i)
		return out

	def iceStats(ctx, S):
		ice_ = iceSet(ctx, S)
		touch = 0
		for i in ice_:
			for k in ctx["nb"][i]:
				if ctx["zone"][k] and R.target(ctx, S, k)[0] != 3:
					touch += 1
					break
		edge = {0: {}, 1: {}}
		for i in ice_:
			h = ctx["hemi"][i]
			x = i % W
			a = ctx["a"][i]
			if x not in edge[h] or a < edge[h][x]:
				edge[h][x] = a
		lat = [len(set(edge[h].values())) for h in (0, 1)]
		return {"n": len(ice_), "beside_land": touch, "edge_latitudes": lat, "columns": [len(edge[0]), len(edge[1])]}

	si = {}
	for (sid, c, s_, g, col) in R.STATES:
		si[sid] = iceStats(ctx_rt, states[sid])
	for r in (1, 2, 3):
		si["holo_rows+%d" % r] = iceStats(ctx_ms, R.world(ctx_ms, 0, 0, 1, r, 0))
	if RULES_OLD:
		Ro = type(sys)("HzDeepTimeRules_old")
		host3.load(RULES_OLD, Ro.__dict__)
		ctx_o = Ro.prepare(base, tn, fn, featOk, None, om, head, stored)
		So = Ro.state(ctx_o, *Ro.STATES[0][1:4])
		oldT0 = iceSet(ctx_o, So)
		anyNew = set()
		for sid in states:
			anyNew |= iceSet(ctx_rt, states[sid])
		# a running Ice Age game in T0 that loads the new rules: DT plays only diff items between new states, so a plot
		# the old T0 iced and no new state ices is never named again (its ice stays); same for its water terrain
		tStuck = 0
		for i in disc:
			to = Ro.target(ctx_o, So, i)
			tn0 = R.target(ctx_rt, states["T0"], i)
			if to[0] == 3 and to[1] != tn0[1] and all(R.target(ctx_rt, states[k], i)[1] == tn0[1] for k in states):
				tStuck += 1
		si["old"] = {"stuck_ice": len(oldT0 - anyNew), "stuck_water_terrain": tStuck}
		for (sid, c, s_, g, col) in Ro.STATES:
			si["old"][sid] = iceStats(ctx_o, Ro.state(ctx_o, c, s_, g))
		cm = Ro.prepare(v3grid, tn, fn, featOk, None, om)
		for r in (1, 2, 3):
			si["old"]["holo_rows+%d" % r] = iceStats(cm, Ro.world(cm, 0, 0, 1, r, 0))
	res["seaice"] = si

	if os.environ.get("DM_DUMP"):
		res["dump"] = {"pt": ice["plotType"], "ter": ice["terrain"], "feat": ice["feature"], "nOf": ice["nOf"], "wOf": ice["wOf"],
			"disc": sorted(geo.earthPlots + geo.rimPlots), "TERRAINS": tn, "FEATURES": fn, "shelf": sorted(shelf),
			"states": dict((k, sorted([i, list(v)] for i, v in st.items())) for k, st in states.items()),
			"base": [base["pt"], base["ter"], base["feat"]], "starts": ice["starts"]}
	os.makedirs(os.path.join(HERE, RESDIR), exist_ok=True)
	with open(os.path.join(HERE, RESDIR, "r_s%d_seed%d.json" % (size, seed)), "w") as f:
		json.dump(res, f)
	print(json.dumps(dict((k, v) for k, v in res.items() if k != "dump")))


if __name__ == "__main__":
	main()
