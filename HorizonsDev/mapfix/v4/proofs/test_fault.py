# Review DT note 11: the Ice Age pass is all or nothing. A setter raises at a chosen point inside iceAgePass; the
# finished map must then be the revision 3 map bit for bit (every plot array, rivers, climate rows, NO script data,
# same starts). python -B test_fault.py  -> results\fault_test.txt
import os
import sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import prove_v4 as P

CASES = [("setScriptData", 1), ("setScriptData", 700), ("setScriptData", "header"), ("setFeatureType", 1),
	("setTerrainType", 300), ("setPlotType", 50), ("setBonusType", 5), ("setClimateZone", 2), ("recalculateAreas", 1)]


def run(size, seed, players, method, k):
	ns = P.host3.namespace("stubdata_dt.py")
	ns["install_modules"](P.host3.load, P.host3.MGU_COPY)
	R = P.load_rules()
	script = ns["load_script"](P.host3.load, P.SCRIPT_V4)
	state = {"armed": False, "n": 0, "fired": False}
	cls = ns["CyMap"] if method in ("setClimateZone", "recalculateAreas") else ns["CyPlot"]
	orig_sd = ns["CyPlot"].setScriptData
	orig = getattr(cls, method)

	def sd(self, s):
		if s.startswith("HzDT1"):
			state["armed"] = True
		if method == "setScriptData" and state["armed"] and not state["fired"]:
			if (k == "header" and s.startswith("HzDT1H:")) or (k != "header" and s.startswith("HzDT1:")):
				state["n"] += 1
				if k == "header" or state["n"] == k:
					state["fired"] = True
					raise RuntimeError("injected")
		return orig_sd(self, s)

	def wrap(self, *a):
		if state["armed"] and not state["fired"]:
			state["n"] += 1
			if state["n"] == k:
				state["fired"] = True
				raise RuntimeError("injected")
		return orig(self, *a)

	ns["CyPlot"].setScriptData = sd
	if method != "setScriptData":
		setattr(cls, method, wrap)
	out = sys.stdout
	sys.stdout = open(os.devnull, "w")
	try:
		ns["generate_map"](script, size, (0, 0), seed, 0, 2, players, lambda s: None)
	finally:
		sys.stdout = out
	setattr(cls, method, orig)
	ns["CyPlot"].setScriptData = orig_sd
	snap = P.snapshot(ns)
	snap["starts"] = P.starts(ns, script, P.STARTS)
	return snap, state["fired"], getattr(script, "g_dtSummary", None)


if __name__ == "__main__":
	lines = []
	bad = 0
	for (size, seed, players) in ((3, 1, 8), (6, 2, 14)):
		_, _, _, v3, _, _ = P.generate("stubdata.py", P.SCRIPT_V3, size, seed, 0, players)
		ref = P.digest(v3)
		for (m, k) in CASES:
			s, fired, summ = run(size, seed, players, m, k)
			ok = fired and P.digest(s) == ref and s["starts"] == v3["starts"] and len(s["scriptData"]) == 0 and summ is None
			bad += not ok
			lines.append("size %d seed %d: fault in %s #%s -> fired %s, map = v3 %s, strings left %d, starts = v3 %s : %s" % (
				size, seed, m, k, fired, P.digest(s) == ref, len(s["scriptData"]), s["starts"] == v3["starts"], ok and "OK" or "FAIL"))
	lines.append("RESULT: %d of %d fault cases failed" % (bad, len(lines)))
	open(os.path.join(HERE, "results", "fault_test.txt"), "w").write("\n".join(lines) + "\n")
	print("\n".join(lines))
