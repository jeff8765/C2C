# Scenario for the bench hook (Python 2.4, tabs): round 13 Stage A1, RIVALS_ONE_CITY.md test A - why the AIs build no
# settlers - on a COPY of the player's save, every seat on AI autoplay, BBAI logging at level 2 for city / player / unit
# (r13-bench, 2026-12-05; paper content/r13/BENCH_R13.md).
# The BUG option values are NOT written anywhere: CvAppInterface.getOptionINT is wrapped IN MEMORY (as the hook wraps
# getOptionBOOL) so that the three Autolog__LogLevel*BBAI keys read 2, then CyGlobalContext.refreshOptionsBUG() makes
# the DLL read them (CvGlobals.cpp 3016-3022). ctl:scn_turns=5. Lines start with "R13A1A".
from CvPythonExtensions import *
import time
GC = CyGlobalContext()
SV = {"t0": None}
KEYS = ("Autolog__LogLevelCityBBAI", "Autolog__LogLevelPlayerBBAI", "Autolog__LogLevelUnitBBAI")
ORIG = []


def note(s):
	log("R13A1A " + s)


def wrapped(argsList):
	if argsList[0] in KEYS:
		return 2
	return ORIG[0](argsList)


def census(tag):
	iTrib = GC.getInfoTypeForString("TECH_TRIBALISM")
	for i in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(i)
		if not pl.isAlive():
			continue
		nF = 0
		ages = []
		for u in pl.units():
			if u.isFound():
				nF += 1
				ages.append("%s@(%d,%d)" % (GC.getUnitInfo(u.getUnitType()).getType().replace("UNIT_", ""), u.getX(), u.getY()))
		cap = pl.getCapitalCity()
		prod = "-"
		if cap is not None and not pl.getNumCities() == 0:
			try:
				prod = cap.getProductionName()
			except:
				prod = "?"
		note("%s P%d %s cities %d pop %d tribalism %d found-units %d %s gold %d capital builds %s" % (tag, i, pl.getCivilizationShortDescription(0),
			pl.getNumCities(), pl.getTotalPopulation(), int(GC.getTeam(pl.getTeam()).isHasTech(iTrib)), nF, " ".join(ages), pl.getGold(), prod))


def onStart():
	import CvAppInterface
	ORIG.append(CvAppInterface.getOptionINT)
	CvAppInterface.getOptionINT = wrapped
	GC.refreshOptionsBUG()
	vals = [CvAppInterface.getOptionINT((k, 0)) for k in KEYS]
	SV["t0"] = GC.getGame().getGameTurn()
	note("START turn %d; BBAI levels now %s (in memory only); scn_turns %s" % (SV["t0"], vals, cfg.get("scn_turns", "5")))
	census("start")


def onPlayerBegin(iPlayer, iTurn):
	if iPlayer == 0:
		GC.getGame().setAIAutoPlay(0, 50)


def onTurn(iTurn):
	if SV["t0"] is None:
		return
	if iTurn - SV["t0"] >= int(cfg.get("scn_turns", "5")):
		census("end")
		SV["t0"] = None
		finish("R13A1A done")
