# Scenario for the bench hook (Python 2.4, tabs): round 15 U9 / U10 - removal and return, a save from before round 15
# (r14-bench, 2026-12-06; paper content/r15/BENCH_R15.md). Lines "R15Z". Works with and without the stage:
#   onStart: is HzVoyages there; the raw record in SdToolKit (Horizons / voyages) - entries per player; the ledger rows if
#     the module is there; Departure Halls and LV markers by Type (-1 = the Type is unknown to this XML)
#   ends after ctl:scn_max turns (default 2) with the same dump.
from CvPythonExtensions import *
import os
import time
GC = CyGlobalContext()
ST = {"t0": None, "done": 0}


def note(s):
	log("R15Z " + s)


def dump(tag):
	G = GC.getGame()
	try:
		import HzVoyages
		M = HzVoyages
	except:
		M = None
	raw = None
	try:
		import SdToolKit
		raw = SdToolKit.sdGetGlobal("Horizons", "voyages")
	except:
		raw = "SdToolKit error"
	ents = []
	if isinstance(raw, dict):
		for iP, pr in raw.get("p", {}).items():
			for k, e in pr.get("ships", {}).items():
				ents.append("%s:p%s L%s st%s" % (k, iP, e.get("L"), e.get("st")))
	ents.sort()
	note("DUMP %s turn %d: HzVoyages %s; raw record %s t0 %s old %s; entries %d %s" % (tag, G.getGameTurn(), M is not None,
		type(raw).__name__, isinstance(raw, dict) and raw.get("t0") or "-", isinstance(raw, dict) and raw.get("old") or "-", len(ents), ents))
	if M is not None:
		try:
			note("REPORT %s %s" % (tag, M.report()))
		except:
			fail("R15Z report")
	nB = GC.getNumBuildingInfos()
	halls = []
	marks = 0
	unknown = 0
	for b in xrange(nB):
		ty = GC.getBuildingInfo(b).getType()
		if ty.startswith("BUILDING_HZ_DEPARTURE_"):
			n = 0
			for i in range(GC.getMAX_PC_PLAYERS()):
				if GC.getPlayer(i).isAlive():
					n += GC.getPlayer(i).getBuildingCount(b)
			if n:
				halls.append("%s %d" % (ty[22:], n))
		if ty.startswith("BUILDING_HZ_LV_"):
			for i in range(GC.getMAX_PC_PLAYERS()):
				if GC.getPlayer(i).isAlive():
					marks += GC.getPlayer(i).getBuildingCount(b)
	if GC.getInfoTypeForString("BUILDING_HZ_LV_LALANDE_21185_S1") < 0:
		unknown = 1
	note("BUILDINGS %s: halls %s; LV markers in cities %d; LV Types unknown to this XML %d; techs %d buildings %d" % (tag, halls, marks, unknown,
		GC.getNumTechInfos(), nB))


def onStart():
	ST["t0"] = GC.getGame().getGameTurn()
	try:
		dump("load")
	except:
		fail("R15Z start")


def onPlayerBegin(iPlayer, iTurn):
	if iPlayer == 0:
		GC.getGame().setAIAutoPlay(0, 50)


def onTurn(iTurn):
	if ST["t0"] is None or ST["done"]:
		return
	k = iTurn - ST["t0"]
	try:
		if k >= int(cfg.get("scn_max", "2")):
			ST["done"] = 1
			dump("end")
			finish("R15Z done")
	except:
		fail("R15Z turn %d" % k)
