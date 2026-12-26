# Scenario for the bench hook (Python 2.4, tabs): round 14 T12 - engine rebuilt18 against rebuilt17 in the player's save
# copy (go14 kind STAGE / RELOAD, every seat AI). r14-bench, 2026-12-06; paper content/r14/BENCH_R14.md. Lines "R14G".
#   onStart: gbec.tsv (every GlobalBuildingExtraCommerces entry = the carriers); carriers_start.tsv (every city's carriers);
#            ctl:scn_clear=1 empties every city's queue of every civilization (all choose in the first turn);
#            ctl:scn_log=1 switches the city-AI log on (level 3) for the whole run; t12_marks.tsv = BBAI.log size at every
#            turn start (to cut the log into turns)
#   ctl:scn_turns turns, player 0 kept on AI autoplay; at the end carriers_end.tsv, BUILT lines per civilization;
#   ctl:scn_save=<path>: CyGame().saveGame(path) at the end (a NEW file outside the Saves folder)
from CvPythonExtensions import *
import os
import time
GC = CyGlobalContext()
SV = {"t0": None, "done": 0, "car": []}
BBAI = "C:/Users/jeffr/OneDrive/Documents/My Games/Beyond the Sword/Logs/BBAI.log"


def note(s):
	log("R14G " + s)


def wfile(name, lines):
	f = open(os.path.join(outdir, name), "w")
	f.write("\n".join(lines) + "\n")
	f.close()


def asc(s):
	try:
		if isinstance(s, unicode):
			return s.encode("ascii", "replace")
		return str(s)
	except:
		return "?"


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
	note("city AI log level now %s (option reads %s)" % (v, o.getValue()))


def mark(tag):
	sz = -1
	try:
		sz = os.path.getsize(BBAI)
	except:
		pass
	f = open(os.path.join(outdir, "t12_marks.tsv"), "a")
	f.write("%s\t%d\t%d\n" % (tag, GC.getGame().getGameTurn(), sz))
	f.close()


def civs():
	return [p for p in xrange(GC.getMAX_PC_PLAYERS()) if GC.getPlayer(p).isAlive() and not GC.getPlayer(p).isNPC()]


def carriers(name):
	L = []
	n = 0
	for p in xrange(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(p)
		if not pl.isAlive():
			continue
		c, it = pl.firstCity(False)
		while c:
			for b in SV["car"]:
				if c.hasBuilding(b):
					L.append("%d\t%s\t%d\t%d\t%s\t%d" % (p, asc(pl.getCivilizationShortDescription(0)), c.getX(), c.getY(), GC.getBuildingInfo(b).getType(), c.isActiveBuilding(b)))
					n += 1
			c, it = pl.nextCity(it, False)
	wfile(name, L)
	note("CARRIERS %s: %d city-carrier pairs" % (name, n))
	return L


def onStart():
	G = GC.getGame()
	SV["t0"] = G.getGameTurn()
	note("START turn %d engine %s" % (SV["t0"], cfg.get("scn_tag", "?")))
	try:
		L = []
		car = {}
		for b in xrange(GC.getNumBuildingInfos()):
			for x in GC.getBuildingInfo(b).getGlobalBuildingCommerceChanges():
				L.append("%s\t%s\t%d\t%d" % (GC.getBuildingInfo(b).getType(), GC.getBuildingInfo(int(x.eBuilding)).getType(), int(x.eCommerce), x.value))
				car[b] = 1
		wfile("gbec.tsv", L)
		wfile("btypes.tsv", ["%s\t%s\t%d\t%d" % (GC.getBuildingInfo(b).getType(), asc(GC.getBuildingInfo(b).getDescription()), GC.getBuildingInfo(b).getMaxGlobalInstances(), GC.getBuildingInfo(b).getMaxPlayerInstances()) for b in xrange(GC.getNumBuildingInfos())])
		SV["car"] = car.keys()
		SV["car"].sort()
		note("GBEC %d entries, %d carriers" % (len(L), len(SV["car"])))
		carriers("carriers_start.tsv")
		if cfg.get("scn_clear", "0") == "1":
			n = 0
			for p in civs():
				pl = GC.getPlayer(p)
				c, it = pl.firstCity(False)
				while c:
					c.clearOrderQueue()
					n += 1
					c, it = pl.nextCity(it, False)
			note("QUEUES emptied in %d cities" % n)
		if cfg.get("scn_log", "0") == "1":
			setCityLog(3)
		mark("start")
	except:
		fail("R14G start")


def onPlayerBegin(iPlayer, iTurn):
	if iPlayer == 0:
		GC.getGame().setAIAutoPlay(0, 50)


def onTurn(iTurn):
	if SV["t0"] is None or SV["done"]:
		return
	k = iTurn - SV["t0"]
	mark("turn%d" % k)
	if k >= int(cfg.get("scn_turns", "10")):
		SV["done"] = 1
		try:
			if cfg.get("scn_log", "0") == "1":
				setCityLog(0)
			carriers("carriers_end.tsv")
			sp = cfg.get("scn_save", "")
			if sp:
				t = time.clock()
				GC.getGame().saveGame(sp)
				note("SAVED %s (%.1f s, %d bytes)" % (sp, time.clock() - t, os.path.getsize(sp)))
		except:
			fail("R14G end")
		finish("R14G done")
