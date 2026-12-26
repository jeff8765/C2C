# Scenario for the bench hook (Python 2.4): round 8 "Crescendo" - the player's save (a COPY), baselines 4b / 4c / 4d
# and their Stage 1-2 repeats.  Run with ab.py and "stop=^R8 SAVE DONE"; results: bench\CRESCENDO_TESTS.md.  ctl keys:
#   scn_mode=impr    4b: improvements and routes on player 0's plots, per type, at load and after every game turn;
#                    every plot of player 0 at load and at the end (plots_load.tsv / plots_end.tsv); player 0 stays on
#                    AI autoplay (run with ctl:killhuman=auto: only the automated units stay, as the player left them)
#   scn_mode=time    4c: player 0 stays on AI autoplay; the hook's T lines give the turn times
#   scn_mode=popups  4d: the AI plays the rest of the loaded turn for player 0; when the first other player starts its
#                    turn processing, player 0 becomes HUMAN again (autoplay 0), so every popup of the AI turns and of
#                    player 0's next turn is queued for it as for the player; scn_wait seconds after player 0's turn
#                    processing the game is saved to scn_savefile (count offline: bench\r8tools\savepopups.py); Python
#                    popups (CyPopupInfo.addPopup) and announced technologies are logged as they come
#   scn_turns=N      game turns to play (impr / time); scn_out=<folder> for the dump files (default: the run folder)
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "crescendo_lib.py"), globals())
SV = {"mode": cfg.get("scn_mode", "time"), "turns": cfgInt("scn_turns", 3), "t0": None, "seen": [], "done": 0, "wait": None,
	"human": 0, "acq": [], "py": [], "rows": [], "p0end": None}
OUTD = cfg.get("scn_out", outdir)


def wout(name, lines):
	p = os.path.join(OUTD, name)
	f = open(p, "w")
	f.write("\n".join(lines) + "\n")
	f.close()
	return p


def iname(i):
	if i < 0:
		return "NONE"
	return GC.getImprovementInfo(i).getType()


def rname(i):
	if i < 0:
		return "NONE"
	return GC.getRouteInfo(i).getType()


def plotsOf(iPlayer):
	MAP = GC.getMap()
	out = []
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if p.getOwner() == iPlayer:
			out.append(p)
	return out


def counts(tag):
	ps = plotsOf(0)
	imp = {}
	rou = {}
	for p in ps:
		i = p.getImprovementType()
		r = p.getRouteType()
		imp[i] = imp.get(i, 0) + 1
		rou[r] = rou.get(r, 0) + 1
	SV["rows"].append((tag, len(ps), imp, rou))
	note("IMPR", "%s: player 0 owns %d plots; improved %d (%d types), with a route %d" % (tag, len(ps), len(ps) - imp.get(-1, 0),
		len([1 for i in imp.keys() if i >= 0]), len(ps) - rou.get(-1, 0)))
	return ps


def snapshot(name):
	lines = ["x\ty\tterrain\tfeature\tbonus\timprovement\troute\tcity"]
	for p in plotsOf(0):
		ft = p.getFeatureType()
		bn = p.getBonusType(-1)
		lines.append("%d\t%d\t%s\t%s\t%s\t%s\t%s\t%d" % (p.getX(), p.getY(), GC.getTerrainInfo(p.getTerrainType()).getType(),
			ft >= 0 and GC.getFeatureInfo(ft).getType() or "NONE", bn >= 0 and GC.getBonusInfo(bn).getType() or "NONE",
			iname(p.getImprovementType()), rname(p.getRouteType()), int(p.isCity())))
	return wout(name, lines)


def imprTable():
	tags = [r[0] for r in SV["rows"]]
	keys = {}
	for r in SV["rows"]:
		for i in r[2].keys():
			keys[("I", i)] = 1
		for i in r[3].keys():
			keys[("R", i)] = 1
	lines = ["kind\ttype\t" + "\t".join(tags)]
	for k in sorted(keys.keys()):
		if k[0] == "I":
			nm = iname(k[1])
			vals = [str(r[2].get(k[1], 0)) for r in SV["rows"]]
		else:
			nm = rname(k[1])
			vals = [str(r[3].get(k[1], 0)) for r in SV["rows"]]
		lines.append("%s\t%s\t%s" % (["improvement", "route"][int(k[0] == "R")], nm, "\t".join(vals)))
	lines.append("plots\tOWNED\t" + "\t".join([str(r[1]) for r in SV["rows"]]))
	return wout("improvements_by_turn.tsv", lines)


def _onTechAcq(argsList):
	try:
		if int(argsList[1]) == 0:
			SV["acq"].append((GC.getGame().getGameTurn(), GC.getTechInfo(int(argsList[0])).getType(), bool(argsList[3]), GC.getPlayer(0).isHuman()))
	except:
		pass


def wrapPopups():
	"""log every Python-made popup (CyPopupInfo.addPopup) - the exe's own class; its method can be replaced"""
	try:
		orig = CyPopupInfo.addPopup

		def counted(self, iPlayer):
			try:
				SV["py"].append((GC.getGame().getGameTurn(), int(iPlayer), int(self.getButtonPopupType()), asc(self.getText())[:60]))
			except:
				SV["py"].append((-1, int(iPlayer), -1, "?"))
			return orig(self, iPlayer)
		CyPopupInfo.addPopup = counted
		return True
	except:
		fail("wrap CyPopupInfo.addPopup")
		return False


def done(reason):
	if SV["done"]:
		return
	SV["done"] = 1
	if SV["mode"] == "impr":
		run("IMPR", snapshot, "plots_end.tsv")
		p = run("IMPR", imprTable)
		first, last = SV["rows"][0], SV["rows"][-1]
		lost = []
		for i, n in first[2].items():
			if i >= 0 and last[2].get(i, 0) < n:
				lost.append("%s %d -> %d" % (iname(i), n, last[2].get(i, 0)))
		note("IMPR", "after %d turns: improvement types with fewer plots than at load: %s" % (len(SV["seen"]), lost or "none"))
		note("IMPR", "table: %s" % p)
	run("LOG", pyErrCheck, "LOG")
	summary()
	note("SAVE", "done: %s" % reason)
	log("R8 SAVE DONE")


def onStart():
	GAME = GC.getGame()
	SV["t0"] = GAME.getGameTurn()
	pl = GC.getPlayer(0)
	note("SAVE", "mode %s, game turn %d, player 0: %d cities, %d units, human %s, autoplay %d" % (SV["mode"], SV["t0"], pl.getNumCities(),
		pl.getNumUnits(), pl.isHuman(), GAME.getAIAutoPlay(0)))
	if SV["mode"] == "impr":
		run("IMPR", counts, "load")
		run("IMPR", snapshot, "plots_load.tsv")
	if SV["mode"] == "popups":
		import CvEventInterface
		CvEventInterface.getEventManager().addEventHandler("techAcquired", _onTechAcq)
		note("POP", "Python popups are logged: %s" % wrapPopups())


def onPlayerBegin(iPlayer, iTurn):
	if SV["done"] or SV["t0"] is None:
		return
	GAME = GC.getGame()
	if SV["mode"] in ("impr", "time"):
		keepAutoplay(iPlayer, 50)
	elif SV["mode"] == "popups" and not SV["human"] and iPlayer != 0:
		SV["human"] = 1
		GAME.setAIAutoPlay(0, 0)
		note("POP", "player %d begins turn %d: player 0 is human again (isHuman %s, autoplay %d); %d popups and %d technologies logged so far" % (
			iPlayer, iTurn, GC.getPlayer(0).isHuman(), GAME.getAIAutoPlay(0), len(SV["py"]), len(SV["acq"])))


def onPlayerEnd(iPlayer, iTurn):
	if SV["done"] or SV["t0"] is None:
		return
	if SV["mode"] == "popups" and iPlayer == 0 and iTurn > SV["t0"] and SV["p0end"] is None:
		SV["p0end"] = iTurn
		SV["wait"] = time.time() + float(cfg.get("scn_wait", "15"))
		note("POP", "player 0's turn %d processed (human %s)" % (iTurn, GC.getPlayer(0).isHuman()))


def onTurn(iTurn):
	if SV["done"] or SV["t0"] is None or SV["mode"] not in ("impr", "time"):
		return
	SV["seen"].append(iTurn)
	if SV["mode"] == "impr":
		run("IMPR", counts, "t%d" % iTurn)
	if len(SV["seen"]) >= SV["turns"]:
		done("%d game turns" % len(SV["seen"]))


def onUpdate():
	if SV["done"] or SV["wait"] is None or time.time() < SV["wait"]:
		return
	SV["wait"] = None
	GAME = GC.getGame()
	ann = [a for a in SV["acq"] if a[2]]
	note("POP", "technologies team 0 acquired since the load: %d, announced %d (while human: %d): %s" % (len(SV["acq"]), len(ann),
		len([a for a in ann if a[3]]), [(a[0], a[1].replace("TECH_", "")) for a in ann][:40]))
	note("POP", "Python popups for player 0: %d %s; for others %d" % (len([p for p in SV["py"] if p[1] == 0]),
		[(p[0], p[2], p[3]) for p in SV["py"] if p[1] == 0][:40], len([p for p in SV["py"] if p[1] != 0])))
	sp = cfg.get("scn_savefile")
	if sp:
		t0 = time.clock()
		GAME.saveGame(sp)
		note("POP", "saved in %.1f s: %s (count its popups with bench\\r8tools\\savepopups.py)" % (time.clock() - t0, sp))
	done("popups")
