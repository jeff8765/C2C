# Scenario for the bench hook (Python 2.4): AI play in a NEW game with round 7 "Tapestry" (T5 / G5), the late start
# (T7) and the first half of the save round trip (T6).  Nothing is set up: the civilizations of the game play.
# Commands and results: bench\TAPESTRY_TESTS.md.  ctl keys:
#   scn_turns     turns to watch (default 60)
#   scn_boost     research bonus per turn on every palace, growing by scn_growth percent a turn (default 0 = none;
#                 13 percent).  A Prehistoric start reaches no civic and hardly a new technology in 60 turns; with
#                 the bonus the civilizations run through several eras, choosing every technology and civic themselves.
#   scn_savefile  at the end: the state is written to state_at_save.tsv and the game saved there (T6; load it with
#                 tapestry_roundtrip.py and compare with tapestry_offline.py roundtrip)
# T7 runs by itself when the game began in a later era (ini key Era=C2C_ERA_...).  The TX author's own probe
# (tapestry_probe.py, new-game mode: nobody may be asked by the Old Books) runs alongside when it lies next to this file.
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "tapestry_lib.py"), globals())
AI = {"done": 0, "civ": {}, "changes": {}, "nores": {}, "noresMax": {}, "probe": None, "boost": float(cfgInt("scn_boost", 0)),
	"boosted": {}, "perTurn": {}, "anarchy": {}, "own": {}}


def t7():
	GAME = GC.getGame()
	iStart = GAME.getStartEra()
	fl = newFlags()
	n = len(fl)
	for iP in pcPlayers():
		pl = GC.getPlayer(iP)
		team = GC.getTeam(pl.getTeam())
		missing = []
		later = []
		nOld = 0
		nNew = 0
		for i in xrange(n):
			info = GC.getTechInfo(i)
			if info.isDisable():
				continue
			if info.getEra() < iStart:
				if not team.isHasTech(i):
					missing.append(tshort(i))
				elif fl[i]:
					nNew += 1
				else:
					nOld += 1
			elif team.isHasTech(i):
				later.append(tshort(i))
		nCan = len([c for c in xrange(GC.getNumCivicInfos()) if isChoice(c) and pl.canDoCivics(c)])
		check("T7", not missing and (nNew > 0 or not numNew()), "late start in %s: player %d (%s, era %d) owns every enabled technology of the earlier "
			"eras at turn %d: %d old + %d new; missing: %s; owned of the start era or later: %s; new civics it could adopt: %d" % (
			eraType(iStart), iP, civName(pl), pl.getCurrentEra(), GAME.getGameTurn(), nOld, nNew, missing[:8], later[:6], nCan))
	gaps = gapsNow()
	if gaps:
		check("T7", not [1 for v in gaps.values() if v], "no player has a gap for the Old Books after the late start (gaps per player: %s)" % (
			sorted([(k, len(v)) for k, v in gaps.items()])))


def status(iTurn, tag):
	for iP in pcPlayers():
		pl = GC.getPlayer(iP)
		n, nNew = techCounts(pl.getTeam())
		log("R7 AI %s turn %d player %d (%s): era %d, %d cities, techs %d (new %d), research %s (rate %d), new civics in use %d, gold %d" % (
			tag, iTurn, iP, civName(pl), pl.getCurrentEra(), pl.getNumCities(), n, nNew, tshort(pl.getCurrentResearch()),
			pl.calculateResearchRate(-1), len([1 for c in civicsOf(pl) if isChoice(c)]), pl.getGold()))


def grownEmpires(n):
	"""every civilization starts with n cities of its own (stage 2: the AI's civic values count per city)"""
	taken = startCities()
	made = {}
	for iP in pcPlayers():
		pl = GC.getPlayer(iP)
		sp = pl.getStartingPlot()
		k = 0
		while pl.getNumCities() < n and k < n + 4:
			k += 1
			p = None
			if pl.getNumCities() == 0 and sp is not None and sp.getX() >= 0 and not sp.isCity() and not sp.isWater():
				p = sp
			if p is None:
				p = cityPlot(taken)
			if p is None:
				break
			newCity(pl, iP, p.getX(), p.getY(), 6, pl.getNumCities() == 0)
			taken.append((p.getX(), p.getY()))
		made[iP] = pl.getNumCities()
	note("setup", "grown empires: every civilization is given cities up to %d before the first turn: %s" % (n, sorted(made.items())))


def held(iTurn, k):
	for iP in pcPlayers():
		pl = GC.getPlayer(iP)
		log("R7 G5 held turn %d player %d (%s): %d cities, in anarchy %s, turns in anarchy so far %d; new civics held: %s" % (k, iP, civName(pl),
			pl.getNumCities(), pl.isAnarchy(), AI["anarchy"].get(iP, 0), [cshort(c)[3:] for c in civicsOf(pl) if isChoice(c)]))


def round7Owned(iP):
	"""(new buildings standing in the player's cities, kinds of them, new map resources it can use, plots of its
	land with a new resource, of those improved)"""
	pl = GC.getPlayer(iP)
	if not AI.has_key("r7b"):
		b = []
		r = []
		path = cfg.get("scn_lists", os.path.join(os.path.dirname(cfg["scenario"]), "r7_lists.tsv"))
		try:
			f = open(path, "r")
			for line in f.readlines():
				parts = line.split("\t")
				if len(parts) >= 3 and parts[0] == "B" and T(parts[1]) >= 0:
					b.append(T(parts[1]))
				if len(parts) >= 3 and parts[0] == "R" and T(parts[1]) >= 0:
					r.append(T(parts[1]))
			f.close()
		except:
			pass
		AI["r7b"] = b
		AI["r7r"] = r
	nB = 0
	kinds = {}
	for c in pl.cities():
		for i in AI["r7b"]:
			if c.hasBuilding(i):
				nB += 1
				kinds[i] = 1
	avail = [GC.getBonusInfo(b).getType().replace("BONUS_HZ_", "") for b in AI["r7r"] if pl.getNumAvailableBonuses(b) > 0]
	MAP = GC.getMap()
	nP = 0
	nI = 0
	for k in xrange(MAP.numPlots()):
		q = MAP.plotByIndex(k)
		if q.getOwner() == iP and q.getBonusType(-1) in AI["r7r"]:
			nP += 1
			if q.getImprovementType() >= 0:
				nI += 1
	return nB, len(kinds.keys()), avail, nP, nI


def onStart():
	GAME = GC.getGame()
	AI["t0"] = GAME.getGameTurn()
	AI["turns"] = cfgInt("scn_turns", 60)
	AI["acq0"] = 0
	log("R7 AI start: game turn %d, start era %s, map %s, %d tech infos (%d new), %d civics in %d categories, players %s, research bonus %d "
		"(+%d percent a turn), batch TX installed: %s" % (AI["t0"], eraType(GAME.getStartEra()), GC.getMap().getMapScriptName(), GC.getNumTechInfos(),
		numNew(), GC.getNumCivicInfos(), GC.getNumCivicOptionInfos(), [(i, civName(GC.getPlayer(i))) for i in pcPlayers()], AI["boost"],
		cfgInt("scn_growth", 13), tapestry() is not None))
	run("setup", watchTechs)
	if numNew():
		run("G1", defaultsHeld, "G1")
	if GAME.getStartEra() > 0:
		run("T7", t7)
	if cfgInt("scn_cities", 0) > 0:
		run("setup", grownEmpires, cfgInt("scn_cities", 0))
	for iP in pcPlayers():
		AI["civ"][iP] = civicsOf(GC.getPlayer(iP))
	status(AI["t0"], "start")
	AI["probe"] = probeLoad()
	probeCall(AI["probe"], "onStart")


def onTurn(iTurn):
	if AI["done"] or not AI.has_key("t0"):
		return
	try:
		probeCall(AI["probe"], "onTurn", iTurn)
		k = iTurn - AI["t0"]
		fl = newFlags()
		# what every team acquired in the turn that just ended
		for a in R7["acq"][AI["acq0"]:]:
			key = (a[2], a[0])
			AI["perTurn"][key] = AI["perTurn"].get(key, 0) + 1
		AI["acq0"] = len(R7["acq"])
		for iP in pcPlayers():
			pl = GC.getPlayer(iP)
			cur = civicsOf(pl)
			old = AI["civ"].get(iP)
			if old is not None:
				for o in xrange(len(cur)):
					if cur[o] != old[o]:
						AI["changes"].setdefault(iP, []).append((iTurn, o, old[o], cur[o]))
						tag = ""
						if isNewCivic(cur[o]):
							tag = " [a new civic]"
						log("R7 G5 turn %d player %d (%s): %s: %s -> %s%s" % (iTurn, iP, civName(pl), oshort(o), cshort(old[o]), cshort(cur[o]), tag))
			AI["civ"][iP] = cur
			if pl.isAnarchy():
				AI["anarchy"][iP] = AI["anarchy"].get(iP, 0) + 1
			if pl.getNumCities() > 0 and pl.getCurrentResearch() == -1:
				AI["nores"][iP] = AI["nores"].get(iP, 0) + 1
				if AI["nores"][iP] > AI["noresMax"].get(iP, 0):
					AI["noresMax"][iP] = AI["nores"][iP]
				if AI["nores"][iP] == 2:
					note("T5", "turn %d: player %d (%s) has had no research for two turns in a row (anarchy %d, techs it could research now: %d)" % (
						iTurn, iP, civName(pl), pl.getAnarchyTurns(), GC.getTeam(pl.getTeam()).getNumAdjacentResearch()))
			else:
				AI["nores"][iP] = 0
			if AI["boost"] > 0 and boostResearch(pl, int(AI["boost"])):
				AI["boosted"][iP] = AI["boosted"].get(iP, 0) + 1
		if AI["boost"] > 0:
			AI["boost"] = AI["boost"] * (100 + cfgInt("scn_growth", 13)) / 100.0
		if k % 10 == 0:
			status(iTurn, "status")
		if k > 0 and k % 20 == 0:
			held(iTurn, k)
		if k >= AI["turns"]:
			finishAI(iTurn)
	except:
		fail("R7 AI onTurn")
		bad("AI", "exception in onTurn %d" % iTurn)
		finishAI(iTurn)


def t6write():
	GAME = GC.getGame()
	fl = newFlags()
	own = 0
	use = 0
	queued = 0
	for iP in pcPlayers():
		pl = GC.getPlayer(iP)
		own += techCounts(pl.getTeam())[1]
		use += len([1 for c in civicsOf(pl) if isChoice(c)])
		queued += len([1 for i in xrange(len(fl)) if fl[i] and pl.isResearchingTech(i)])
	pl = GC.getPlayer(pcPlayers()[0])
	if numNew() and use == 0:
		for c in xrange(GC.getNumCivicInfos()):
			if isChoice(c) and pl.canDoCivics(c):
				o = GC.getCivicInfo(c).getCivicOptionType()
				note("T6", "no civilization runs a new civic: %s set by script for player %d in %s (was %s)" % (cshort(c), pl.getID(), oshort(o), cshort(pl.getCivics(o))))
				pl.setCivics(o, c)
				use += 1
				break
	if numNew() and queued == 0:
		for i in xrange(len(fl)):
			if fl[i] and pl.canResearch(i, False, True):
				note("T6", "no new technology in a research queue: %s appended to player %d's queue (pushResearch %s)" % (tshort(i), pl.getID(), pl.pushResearch(i, False)))
				queued += 1
				break
	nLines = dumpState("state_at_save.tsv")
	sp = cfg.get("scn_savefile")
	t = time.clock()
	GAME.saveGame(sp)
	dt = time.clock() - t
	try:
		sz = os.path.getsize(sp)
	except:
		sz = -1
	check("T6", sz > 50000 and (not numNew() or (own > 0 and use > 0 and queued > 0)), "game saved to %s at the start of game turn %d: %d bytes "
		"in %.2f s; in it: new technologies owned (players x techs) %d, new civics in use %d, new technologies in a research queue %d; "
		"state written (%d lines)" % (sp, GAME.getGameTurn(), sz, dt, own, use, queued, nLines))


def finishAI(iTurn):
	if AI["done"]:
		return
	AI["done"] = 1
	try:
		fl = newFlags()
		status(iTurn, "end")
		got = {}
		for a in R7["acq"]:
			if fl[a[1]]:
				got.setdefault(a[2], []).append((a[0], a[1]))
		adopters = 0
		for iP in pcPlayers():
			pl = GC.getPlayer(iP)
			n, nNew = techCounts(pl.getTeam())
			mine = got.get(pl.getTeam(), [])
			first = "-"
			if mine:
				first = "%s in turn %d" % (tshort(mine[0][1]), mine[0][0])
			most = 0
			for key, v in AI["perTurn"].items():
				if key[0] == pl.getTeam() and v > most:
					most = v
			if numNew() and AI["turns"] >= 30:
				check("T5", len(mine) > 0 and AI["noresMax"].get(iP, 0) < 2, "player %d (%s): %d technologies, %d new; acquired during play: %d "
					"new (first: %s); most technologies in one turn: %d; longest run of turns without research: %d; research now %s" % (iP,
					civName(pl), n, nNew, len(mine), first, most, AI["noresMax"].get(iP, 0), tshort(pl.getCurrentResearch())))
			else:
				check("T5", AI["noresMax"].get(iP, 0) < 2, "player %d (%s): %d technologies; most in one turn: %d; longest run of turns without "
					"research: %d" % (iP, civName(pl), n, most, AI["noresMax"].get(iP, 0)))
			ch = AI["changes"].get(iP, [])
			turnsCh = {}
			for c in ch:
				turnsCh[c[0]] = 1
			back = 0
			for k in xrange(len(ch)):
				for j in xrange(k):
					if ch[j][1] == ch[k][1] and ch[j][2] == ch[k][3] and ch[j][3] == ch[k][2] and ch[k][0] - ch[j][0] <= 5:
						back += 1
						break
			window = 0
			ts = sorted(turnsCh.keys())
			for t in ts:
				w = len([x for x in ts if t <= x < t + 10])
				if w > window:
					window = w
			newAd = [c for c in ch if isChoice(c[3])]
			if newAd:
				adopters += 1
			# a FAIL only for flipping: a revolution in 8 or more of some 10 turns, or two changes taken straight back
			# (the baseline game without round 7 had up to 4 revolutions in its first 10 turns: dry run r7dryB)
			check("G5", back < 2 and window < 8, "player %d (%s): %d civic changes in %d revolutions over %d turns; most revolutions in "
				"any 10 turns: %d; changes taken back within 5 turns: %d; TURNS IN ANARCHY %d; new civics adopted: %d %s; in use now: %s" % (iP,
				civName(pl), len(ch), len(ts), iTurn - AI["t0"], window, back, AI["anarchy"].get(iP, 0), len(newAd), [cshort(c[3])[3:] for c in newAd][:10],
				[cshort(c)[3:] for c in civicsOf(pl) if isChoice(c)]))
			if numNew():
				nB, nKinds, avail, nP, nI = round7Owned(iP)
				note("R7OWN", "player %d (%s): %d cities; round-7 buildings standing %d (%d kinds); new map resources it can use: %d %s; plots of its "
					"land with a new resource: %d, improved: %d" % (iP, civName(pl), pl.getNumCities(), nB, nKinds, len(avail), avail, nP, nI))
				AI["own"][iP] = (nB, len(avail), nI)
		if numNew() and AI["turns"] >= 30:
			check("G5", adopters > 0, "civilizations that adopted a new civic by themselves: %d of %d" % (adopters, len(pcPlayers())))
			if cfg.get("scn_own") == "1":
				nob = [iP for iP in pcPlayers() if AI["own"].get(iP, (0, 0, 0))[0] == 0]
				check("R7OWN", not nob, "every civilization has built round-7 buildings by itself (without: %s); civilizations that can use a new map "
					"resource: %d, that have improved a plot with one: %d of %d" % (nob, len([1 for v in AI["own"].values() if v[1] > 0]),
					len([1 for v in AI["own"].values() if v[2] > 0]), len(pcPlayers())))
		if AI["boosted"]:
			note("T5", "research bonus applied (turns per player): %s; last value %d" % (sorted(AI["boosted"].items()), int(AI["boost"])))
		hz = tapestry()
		if hz is not None:
			asked = [(iP, oldBooksAsked(GC.getPlayer(iP))) for iP in pcPlayers() if oldBooksAsked(GC.getPlayer(iP))]
			gaps = sorted([(k, len(v)) for k, v in gapsNow().items() if v])
			check("TX", hz.grantLog == [] and hz._errors == [] and not asked, "the Old Books in a new game over %d turns: nobody asked %s, nothing "
				"entered %s, no entry point failed %s; gaps at the end: %s" % (iTurn - AI["t0"], asked, hz.grantLog, hz._errors, gaps))
			run("TXB", probeResult, AI["probe"])
		run("LOG", pyErrCheck, "LOG")
		if cfg.get("scn_savefile"):
			run("T6", t6write)
	except:
		fail("R7 AI finish")
		bad("AI", "exception in the final report")
	summary()
	finish("tapestry_ai done")
