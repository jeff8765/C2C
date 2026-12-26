# Scenario for the bench hook (Python 2.4): round 9 "Firmament" - Stage 5 follow-up: WHY the AI does (not) build round 9.
# Same game as firmament_ai.py (it is loaded first: same habitats at turn 1, same marks).  At turn scn_diag (counted
# like firmament_ai's marks): every orbital city's queue is written down and emptied, and the engine's own city-AI log
# is switched on (BUG option Autolog__LogLevelCityBBAI = 3, in memory only; the INI file's dirty flag is put back) for
# exactly one game turn, so BBAI.log holds AI_buildingValueThreshold's "base value" / "final value" for every
# candidate of every orbital city's next choice.  diag_candidates.tsv: per orbital city and buildable building:
# round 9 or not, cost, turns left (getBuildingProductionTurnsLeft) - the score the AI ranks by is
# final value * (100..125)% * 100 / (turns + 3) (CvCityAI.cpp 4237-4257).  The turn after: what the cities chose.
# Then "R9 AI DONE" (r9tools\aidiag.py joins the log and the table).
from CvPythonExtensions import *
import os
_D2 = os.path.dirname(cfg["scenario"])
execfile(os.path.join(_D2, "firmament_ai.py"), globals())
DG = {"turn": cfgInt("scn_diag", 30), "on": 0}


def setCityLog(v):
	import BugOptions
	o = BugOptions.getOption("Autolog__LogLevelCityBBAI")
	f = getattr(o, "file", None)
	wasDirty = 1
	if f is not None:
		wasDirty = f.isDirty()
	o.setValue(v)
	if f is not None and not wasDirty:
		f.dirty = False
	GC.refreshOptionsBUG()
	note("DIAG", "city AI log level now %s (option reads %s; INI dirty before %s)" % (v, o.getValue(), wasDirty))


def diagStart():
	lines = ["player\tcity\tbuilding\tround9\tbatch\tcost\tturns\tproduction\tdescription"]
	got = []
	for iP in players():
		pl = GC.getPlayer(iP)
		for c in pl.cities():
			if not isOrbital(c):
				continue
			prod = c.getYieldRate(1)
			before = [asc(c.getProductionName())]
			for i in xrange(GC.getNumBuildingInfos()):
				if c.hasBuilding(i) or not c.canConstruct(i, False, False, False):
					continue
				r9 = AI.get("r9", {}).has_key(i)
				lines.append("%d\t%s\t%s\t%d\t%s\t%d\t%d\t%d\t%s" % (iP, asc(c.getName()), GC.getBuildingInfo(i).getType(), r9 and 1 or 0,
					AI.get("r9", {}).get(i, ""), pl.getBuildingProductionNeeded(i), c.getBuildingProductionTurnsLeft(i, 0), prod, asc(GC.getBuildingInfo(i).getDescription())))
			c.clearOrderQueue()
			got.append("%d %s (production %d, was building %s)" % (iP, asc(c.getName()), prod, before[0]))
	wfile("diag_candidates.tsv", lines)
	note("DIAG", "orbital queues emptied for one choice each: %s" % "; ".join(got))
	setCityLog(3)
	DG["on"] = 1


def diagEnd():
	setCityLog(0)
	DG["on"] = 0
	res = []
	for iP in players():
		pl = GC.getPlayer(iP)
		for c in pl.cities():
			if not isOrbital(c):
				continue
			q = []
			for k in xrange(c.getOrderQueueLength()):
				o = c.getOrderFromQueue(k)
				if o.eOrderType == OrderTypes.ORDER_CONSTRUCT:
					nm = GC.getBuildingInfo(o.iData1).getType()
					if AI.get("r9", {}).has_key(o.iData1):
						nm = nm + " (R9 " + AI["r9"][o.iData1] + ")"
				elif o.eOrderType == OrderTypes.ORDER_TRAIN:
					nm = "unit " + GC.getUnitInfo(o.iData1).getType()
				else:
					nm = "order %d/%d" % (int(o.eOrderType), o.iData1)
				q.append(nm)
			res.append("%d %s: %s" % (iP, asc(c.getName()), ", ".join(q) or "(empty)"))
	note("DIAG", "the orbital cities chose: %s" % " | ".join(res))


_onTurnAI = onTurn


def onTurn(iTurn):
	if AI["done"] or AI["t0"] is None:
		return
	if DG["on"]:
		run("DIAG", diagEnd)
		AI["done"] = 1
		run("LOG", pyErrCheck, "LOG")
		log("R9 AI DONE")
		finish("firmament_aidiag done")
		return
	_onTurnAI(iTurn)
	if AI["seen"] == DG["turn"]:
		run("DIAG", diagStart)
