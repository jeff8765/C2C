# Scenario for the bench hook (Python 2.4): round 8 "Crescendo" INSTALLED (engine rebuilt7g) - Part 1 of the bench
# work: the load proof, Stage 1.1 and Stage 1.2.  Results: bench\CRESCENDO_TESTS.md.  ctl keys:
#   scn_mode=check  (new game, C2C_Sol Duel, AI play) at the start: counts of every kind against the validator's totals
#                   (scn_ref\kinds_expected.tsv, from r8tools\r8_counts.py), every Type of a round-8 batch resolves
#                   (scn_ref\r8_types.tsv), HzCrescendo.selfCheck(), the victories and their threshold buildings, every
#                   living player holds the default of each civic category of round 7 and round 8, the engine's tech
#                   tree -> tech_dump.tsv (compared offline with the weave: r8tools\r8_offline.py t1), then a test
#                   civilization researches everything canResearch allows round by round (reach.tsv) - the six
#                   founding technologies with bFirst, so that their religions are founded; then the run ends.
#   scn_mode=v60    every victory enabled, AI play: every game turn nobody has won; scn_turns (60) turns, then the end.
#   scn_mode=vpic   a picture run (unlocked session, autorun=0): the victory screen with the Destinies rows.
#   scn_ref=<folder>  where kinds_expected.tsv and r8_types.tsv lie
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
_D = os.path.dirname(cfg["scenario"])
execfile(os.path.join(_D, "tapestry_lib.py"), globals())		# helpers (addCiv, cityPlot, newCity, startCities ...)
execfile(os.path.join(_D, "crescendo_lib.py"), globals())		# R8 lines (ok / bad / note / check / run / summary)
P1 = {"mode": cfg.get("scn_mode", "check"), "turns": cfgInt("scn_turns", 60), "t0": None, "done": 0, "seen": [], "won": [],
	"ref": cfg.get("scn_ref", "")}
CIVOPT_DEFAULTS = (("CIVICOPTION_HZ_JUSTICE", "CIVIC_HZ_BLOOD_FEUD"), ("CIVICOPTION_HZ_FOREIGN", "CIVIC_HZ_ISOLATION"),
	("CIVICOPTION_HZ_PURPOSE", "CIVIC_HZ_ENDURANCE"))


def readTsv(name):
	p = os.path.join(P1["ref"], name)
	rows = open(p).read().replace("\r", "").split("\n")
	head = rows[0].split("\t")
	out = []
	for r in rows[1:]:
		if r.strip():
			out.append(dict(zip(head, r.split("\t"))))
	return out


# ------------------------------------------------------------------------------------------------ load proof
def logsAtStart():
	lines, fresh = missingTypes()
	if lines is None:
		note("LOAD", "Xml_MissingTypes.log cannot be read here")
	elif not lines:
		ok("LOAD", "Xml_MissingTypes.log: no file / empty - no type was missing at load")
	elif not fresh:
		ok("LOAD", "Xml_MissingTypes.log is older than this run (a left-over of an earlier run, %d lines): no type was missing at load" % len(lines))
	else:
		bad("LOAD", "Xml_MissingTypes.log was written during this game start: %d lines %s" % (len(lines), [l[:120] for l in lines[:6]]))
	pyErrCheck("LOAD")


def kinds():
	exp = readTsv("kinds_expected.tsv")
	nOk = 0
	rows = []
	for r in exp:
		kind = r["kind"]
		fn = getattr(GC, "getNum%ss" % kind, None)
		if fn is None:
			note("KIND", "%s: no GC.getNum%ss in this build - not compared (validator total %s)" % (kind, kind, r["live_total"]))
			continue
		n = fn()
		want = int(r["live_total"])
		rows.append("%s %d" % (kind, n))
		if n == want:
			nOk += 1
		else:
			bad("KIND", "%s: the engine holds %d, the installed XML defines %d distinct Types (round-8 new %s, merge %s)" % (kind, n, want,
				r["r8_new"], r["r8_merge"]))
	check("KIND", nOk == len(rows), "%d of %d kinds: the engine's count = the validator's total of the installed XML (core + switched-on "
		"modules): %s" % (nOk, len(rows), ", ".join(rows)))


def types():
	rows = readTsv("r8_types.tsv")
	miss = []
	by = {}
	for r in rows:
		i = T(r["type"])
		by.setdefault(r["kind"], [0, 0])
		by[r["kind"]][0] += 1
		if i < 0:
			miss.append("%s %s (%s)" % (r["kind"], r["type"], r["batch"]))
		else:
			by[r["kind"]][1] += 1
	check("TYPES", not miss, "every Type a round-8 batch defines is in the engine: %d of %d (%s); missing: %s" % (len(rows) - len(miss),
		len(rows), ", ".join(["%s %d" % (k, v[1]) for k, v in sorted(by.items())]), miss[:10]))


def selfcheck():
	import HzCrescendo
	n = HzCrescendo.selfCheck()
	check("DA", n == 0, "HzCrescendo.selfCheck() = %s (problems; the details go to PythonDbg.log)" % n)


def victories():
	GAME = GC.getGame()
	n = GC.getNumVictoryInfos()
	names = [GC.getVictoryInfo(i).getType() for i in xrange(n)]
	hz = [i for i in xrange(n) if names[i].startswith("VICTORY_HZ_")]
	check("VIC", n == 15 and hz == [11, 12, 13, 14], "%d victories; VICTORY_HZ_* at indices %s: %s" % (n, hz, [names[i] for i in hz]))
	thr = {}
	for b in xrange(GC.getNumBuildingInfos()):
		info = GC.getBuildingInfo(b)
		for v in hz:
			if info.getVictoryThreshold(v) >= 1:
				thr.setdefault(v, []).append(info.getType())
	for v in hz:
		check("VIC", len(thr.get(v, [])) >= 1, "%s: %d threshold buildings %s; valid in this game: %s" % (names[v], len(thr.get(v, [])),
			[t.replace("BUILDING_HZ_", "") for t in thr.get(v, [])], GAME.isVictoryValid(v)))
	check("VIC", not [v for v in xrange(n) if not GAME.isVictoryValid(v)], "every victory is enabled in this new game: %s" % (
		[names[v] for v in xrange(n) if not GAME.isVictoryValid(v)] or "all 15"))


def defaults(tag):
	for optType, civType in CIVOPT_DEFAULTS:
		o = T(optType)
		c = T(civType)
		wrong = []
		nP = 0
		for iP in xrange(GC.getMAX_PLAYERS()):
			pl = GC.getPlayer(iP)
			if not pl.isAlive():
				continue
			nP += 1
			if pl.getCivics(o) != c:
				wrong.append("player %d: %s" % (iP, cname(pl.getCivics(o))))
		check(tag, o >= 0 and c >= 0 and not wrong, "every living player (%d, NPC included) holds %s in %s (option %d, civic %d) %s" % (nP, civType,
			optType, o, c, wrong[:5]))


def techDump():
	n = GC.getNumTechInfos()
	lines = ["index\ttype\tx\ty\tera\tcost\tdisabled\tor\tand"]
	for i in xrange(n):
		info = GC.getTechInfo(i)
		lines.append("%d\t%s\t%d\t%d\t%s\t%d\t%d\t%s\t%s" % (i, info.getType(), info.getGridX(), info.getGridY(), eraType(info.getEra()),
			info.getResearchCost(), int(info.isDisable()), " ".join([tname(j) for j in orList(i)]), " ".join([tname(j) for j in andList(i)])))
	p = wfile("tech_dump.tsv", lines)
	note("T1", "engine tree written: %d technologies -> %s (compare: r8tools\\r8_offline.py t1 <run>)" % (n, p))


# ------------------------------------------------------------------------------------------------- reach + founding
def founders():
	"""(religion, its founding technology) for the round-8 religions"""
	out = []
	for r in xrange(GC.getNumReligionInfos()):
		info = GC.getReligionInfo(r)
		if info.getType().startswith("RELIGION_HZ_"):
			out.append((r, info.getTechPrereq()))
	return out


def reachWalk():
	GAME = GC.getGame()
	if not GAME.isOption(GameOptionTypes.GAMEOPTION_NO_VASSAL_STATES):
		GAME.setOption(GameOptionTypes.GAMEOPTION_NO_VASSAL_STATES, True)
	iW = addCiv(True, "REACH")
	if iW < 0:
		iW = addCiv(False, "REACH")
	if iW < 0:
		bad("REACH", "no test civilization")
		return
	pl = GC.getPlayer(iW)
	team = GC.getTeam(pl.getTeam())
	taken = startCities()
	p = cityPlot(taken)
	newCity(pl, iW, p.getX(), p.getY(), 12, True)
	fd = founders()
	fTech = {}
	for r, t in fd:
		fTech[t] = r
	note("FOUND", "the round-8 religions and their founding technologies: %s; founded at the start: %s" % (
		[(GC.getReligionInfo(r).getType(), tname(t)) for r, t in fd], [GC.getReligionInfo(r).getType() for r, t in fd if GAME.isReligionFounded(r)]))
	n = GC.getNumTechInfos()
	iCap = T("TECH_KARDASHEV_ASCENSION")
	rnd = {}
	for i in xrange(n):
		if team.isHasTech(i):
			rnd[i] = 0
	t0 = time.clock()
	r = 0
	capRound = -1
	founded = []
	while r < 800:
		L = [i for i in xrange(n) if not rnd.has_key(i) and pl.canResearch(i, True, False)]
		if not L:
			break
		r += 1
		for i in L:
			rnd[i] = r
			if i == iCap:
				capRound = r
				continue
			if fTech.has_key(i):
				# a founding technology: the team is the first to know it (bFirst), as when it is researched
				team.setHasTech(i, True, iW, True, False)
				rel = fTech[i]
				hc = GAME.getHolyCity(rel)
				founded.append((GC.getReligionInfo(rel).getType(), tname(i), GAME.isReligionFounded(rel), hc is not None and hc.getOwner() == iW, r))
			else:
				team.setHasTech(i, True, iW, False, False)
	dt = time.clock() - t0
	enabled = [i for i in xrange(n) if not GC.getTechInfo(i).isDisable()]
	unreached = [tname(i) for i in enabled if not rnd.has_key(i)]
	check("REACH", not unreached, "player %d (%s) gave itself everything canResearch(t, True, False) allowed: %d rounds, %.1f s, %d of %d enabled "
		"technologies reached; not reached: %s; the capstone became researchable in round %d" % (iW, civName(pl), r, dt, len(enabled) - len(unreached),
		len(enabled), unreached[:10], capRound))
	lines = ["type\tround\tera\tx\ty"]
	for i in xrange(n):
		info = GC.getTechInfo(i)
		lines.append("%s\t%d\t%s\t%d\t%d" % (info.getType(), rnd.get(i, -1), eraType(info.getEra()), info.getGridX(), info.getGridY()))
	wfile("reach.tsv", lines)
	viol = []
	for i in enabled:
		if not rnd.has_key(i) or rnd[i] == 0:
			continue
		for j in andList(i):
			if j >= 0 and not GC.getTechInfo(j).isDisable() and rnd.get(j, 9999) >= rnd[i]:
				viol.append("%s before AND %s" % (tname(i), tname(j)))
		lo = [j for j in orList(i) if j >= 0 and not GC.getTechInfo(j).isDisable()]
		if lo and not [j for j in lo if rnd.get(j, 9999) < rnd[i]]:
			viol.append("%s before all of its OR list" % tname(i))
	check("REACH", not viol, "every technology came after its AND prerequisites and after one of its OR prerequisites: %d violations %s" % (
		len(viol), viol[:6]))
	for rel, tech, bFounded, bHoly, rr in founded:
		check("FOUND", bFounded and bHoly, "%s: researching %s first (round %d) founded it: %s, holy city in the test civilization's city: %s" % (
			rel, tech, rr, bFounded, bHoly))
	check("FOUND", len(founded) == 6, "%d founding technologies were researched in the walk (6 expected)" % len(founded))
	req = []
	for i in xrange(n):
		for j in orList(i) + andList(i):
			if fTech.has_key(j):
				req.append("%s requires %s" % (tname(i), tname(j)))
	check("FOUND", not req, "no technology requires a founding technology (they are leaves): %s" % (req[:6] or "none"))


# ------------------------------------------------------------------------------------------------ the hooks
def onStart():
	GAME = GC.getGame()
	P1["t0"] = GAME.getGameTurn()
	note("P1", "mode %s, game turn %d, map %s, players %s, options %s" % (P1["mode"], P1["t0"], GC.getMap().getMapScriptName(),
		[(i, civName(GC.getPlayer(i))) for i in pcPlayers()], [GC.getGameOptionInfo(o).getType().replace("GAMEOPTION_", "")
		for o in xrange(GC.getNumGameOptionInfos()) if GAME.isOption(o)]))
	if P1["mode"] == "check":
		run("LOAD", logsAtStart)
		run("KIND", kinds)
		run("TYPES", types)
		run("DA", selfcheck)
		run("VIC", victories)
		run("DEF", defaults, "DEF")
		run("T1", techDump)
		run("REACH", reachWalk)
		run("LOG", pyErrCheck, "LOG")
		summary()
		log("R8 P1 DONE")
		finish("crescendo_p1 check done")
	elif P1["mode"] == "v60":
		run("VIC", victories)
		import CvEventInterface
		CvEventInterface.getEventManager().addEventHandler("victory", _onVictory)
	elif P1["mode"] == "vpic":
		run("VPIC", vpic)


def _onVictory(argsList):
	P1["won"].append((GC.getGame().getGameTurn(), list(argsList)))
	note("V60", "VICTORY EVENT %s" % (list(argsList),))


def onTurn(iTurn):
	if P1["mode"] != "v60" or P1["done"] or P1["t0"] is None:
		return
	GAME = GC.getGame()
	P1["seen"].append(iTurn)
	cd = []
	for iTeam in xrange(GC.getMAX_TEAMS()):
		t = GC.getTeam(iTeam)
		if t.isAlive():
			for v in xrange(GC.getNumVictoryInfos()):
				if t.getVictoryCountdown(v) >= 0:
					cd.append((iTeam, GC.getVictoryInfo(v).getType(), t.getVictoryCountdown(v)))
	if GAME.getWinner() != -1 or GAME.getGameState() != 0 or P1["won"] or cd:
		bad("V60", "game turn %d: winner %d, victory %d, game state %d, victory events %s, countdowns %s" % (iTurn, GAME.getWinner(), GAME.getVictory(),
			GAME.getGameState(), P1["won"], cd))
	if len(P1["seen"]) >= P1["turns"]:
		P1["done"] = 1
		check("V60", GAME.getWinner() == -1 and not P1["won"], "%d game turns of AI play with all %d victories enabled (turns %d-%d): nobody has won "
			"(winner %d, game state %d, victory events %d)" % (len(P1["seen"]), GC.getNumVictoryInfos(), P1["seen"][0], iTurn, GAME.getWinner(),
			GAME.getGameState(), len(P1["won"])))
		run("LOG", pyErrCheck, "LOG")
		summary()
		log("R8 P1 DONE")
		finish("crescendo_p1 v60 done")


# ------------------------------------------------------------------------------------------------ the picture run
def showVictory():
	import CvScreensInterface
	CvScreensInterface.showVictoryScreen()


def closeVictory():
	import CvScreenEnums
	CyGInterfaceScreen("VictoryScreen", CvScreenEnums.VICTORY_SCREEN).hideScreen()


def destinyRowsNow():
	import HzCrescendo
	pl = GC.getPlayer(GC.getGame().getActivePlayer())
	rows = HzCrescendo.destinyRows(pl.getTeam(), -1)
	check("VPIC", len(rows) > 0, "HzCrescendo.destinyRows(own team, no rival) answers %d rows: %s" % (len(rows), [(r[0], asc(r[1])[:40], asc(r[2])[:30]) for r in rows][:14]))


def vpic():
	GAME = GC.getGame()
	pl = GC.getPlayer(GAME.getActivePlayer())
	for u in list(pl.units()):
		if GC.getUnitInfo(u.getUnitType()).isFound():
			u.getGroup().setActivityType(ActivityTypes.ACTIVITY_SLEEP)
	CyInterface().clearSelectionList()
	for i in xrange(GC.getNumTechInfos()):
		if pl.getCurrentResearch() < 0 and pl.canResearch(i, True, True):
			pl.pushResearch(i, True)
	run("VPIC", destinyRowsNow)
	note("VPIC", "Mastery (VICTORY_TOTAL) valid: %s" % GAME.isVictoryValid(T("VICTORY_TOTAL")))
	wait(float(cfg.get("scn_frontwait", "10")))
	do(showVictory)
	wait(4)
	shot("victory_screen")
	do(closeVictory)
	wait(1)
	do(pyErrCheck, "VPIC")
	then_finish("crescendo_p1 vpic done")
