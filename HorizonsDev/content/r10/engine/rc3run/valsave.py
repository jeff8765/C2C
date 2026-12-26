# valsave.py: scenario for a LOADED save (ab.py): runs the full map validator once at the load and names, for every
# MISMATCH plot, its current layers (primary + the two complementary places), owner, worked state and whether the
# layer validator of that plot alone is clean; then the classifier of engine\ai\strata_ai_tests.py with "ever held a
# complementary" approximated by "holds one now".  (r10-bench, 2026-11-17, F9b-2: the soak's end validator printed raw
# lines only.)   Python 2.4, tabs.
from CvPythonExtensions import *
import os, re
GC = CyGlobalContext()
ST = {"done": 0}


def nm(i):
	if i is None or i < 0:
		return "-"
	return GC.getImprovementInfo(i).getType().replace("IMPROVEMENT_", "")


def onStart():
	try:
		run()
	except:
		fail("valsave")
	finish("valsave done")


def run():
	MAP = GC.getMap()
	v = MAP.plotByIndex(0).validateMapLayers(True)
	lines = [x for x in v.split(chr(10)) if x.strip()]
	log("VS validator: %d lines; last: %s" % (len(lines), lines and lines[-1][:200] or "-"))
	plots = {}
	for x in lines:
		m = re.search(r"MISMATCH plot (\d+),(\d+)", x)
		if m:
			k = (int(m.group(1)), int(m.group(2)))
			plots.setdefault(k, []).append(x[x.find("yield"):].strip())
	withComp = 0
	for k in sorted(plots.keys()):
		p = MAP.plot(k[0], k[1])
		c = [p.getAdditionalImprovementType(i) for i in range(2)]
		hasComp = c[0] >= 0 or c[1] >= 0
		withComp += hasComp
		worked = "-"
		try:
			worked = "being worked %s" % p.isBeingWorked()
			wc = p.getWorkingCity()
			if wc is not None and wc.getID() >= 0:
				worked = worked + " by " + wc.getName().encode("ascii", "replace")
		except:
			pass
		pv = p.validateLayers()
		log("VS plot %d,%d owner %d %s+[%s,%s] comp-now %s; city %s; plot validator %s; %s" % (k[0], k[1], p.getOwner(), nm(p.getImprovementType()), nm(c[0]), nm(c[1]), hasComp, worked, (pv.find("MISMATCH") < 0 and "clean") or pv.replace(chr(10), " | ")[:120], " | ".join(plots[k])))
	log("VS SUMMARY %d MISMATCH plots, %d of them hold a complementary now" % (len(plots), withComp))
