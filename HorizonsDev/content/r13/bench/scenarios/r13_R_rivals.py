# Scenario for the bench hook (Python 2.4, tabs): round 13 Stage R - the rivals patch rebuilt16-rc1 against rebuilt15b on a
# COPY of the player's save (r13-bench, 2026-12-05; paper content/r13/BENCH_R13.md; engine paper content/r13/engine/ENGINE_BUILD_R16.md).
# BBAI logging IN MEMORY (CvAppInterface.getOptionINT wrapped, then CyGlobalContext.refreshOptionsBUG - as test A):
# city 2, player 2, unit ctl:scn_unitlog (3). Lines "R13R".
#   ctl:scn_mode=auto    every seat on AI autoplay (player 0 re-set at its turn start); ctl:scn_turns turns; census every
#                        ctl:scn_every turns; every city founded (cityBuilt) and every settler-kind unit trained (unitBuilt)
#   ctl:scn_mode=alone   the human seat is NOT on autoplay (run with ctl:endturn=1: the bench ends its turns); ctl:scn_turns
#   ctl:scn_mode=quick   (a NEW game) census at the start and at ctl:scn_turns, nothing else
from CvPythonExtensions import *
import time
GC = CyGlobalContext()
SV = {"t0": None, "built": {}, "cities": {}, "orig": []}
KEYS = {"Autolog__LogLevelCityBBAI": 2, "Autolog__LogLevelPlayerBBAI": 2, "Autolog__LogLevelUnitBBAI": 3}


def note(s):
	log("R13R " + s)


def wrapped(argsList):
	if argsList[0] in KEYS:
		return KEYS[argsList[0]]
	return SV["orig"][0](argsList)


def census(tag, iTurn):
	tot = 0
	for i in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(i)
		if not pl.isAlive() or pl.isNPC():
			continue
		nF = 0
		where = []
		for u in pl.units():
			if u.isFound():
				nF += 1
				where.append("%s@(%d,%d)" % (GC.getUnitInfo(u.getUnitType()).getType().replace("UNIT_", ""), u.getX(), u.getY()))
		prod = "-"
		if pl.getNumCities() > 0:
			try:
				prod = pl.getCapitalCity().getProductionName()
			except:
				prod = "?"
		tot += pl.getNumCities()
		note("%s T%d P%d %-12s human %d cities %d pop %d found-units alive %d %s built %d new cities %d capital builds %s" % (tag, iTurn, i,
			pl.getCivilizationShortDescription(0)[:12], int(pl.isHuman() or pl.isHumanDisabled()), pl.getNumCities(), pl.getTotalPopulation(), nF,
			" ".join(where[:4]), SV["built"].get(i, 0), len(SV["cities"].get(i, [])), prod))
	note("%s T%d all majors: %d cities" % (tag, iTurn, tot))


def onUnitBuilt(argsList):
	try:
		c, u = argsList[0], argsList[1]
		if u.isFound():
			o = u.getOwner()
			SV["built"][o] = SV["built"].get(o, 0) + 1
			note("BUILT T%d P%d %s in %s (%d,%d)" % (GC.getGame().getGameTurn(), o, GC.getUnitInfo(u.getUnitType()).getType(), c.getName(), c.getX(), c.getY()))
	except:
		pass


def onCityBuilt(argsList):
	try:
		c = argsList[0]
		o = c.getOwner()
		SV["cities"].setdefault(o, []).append(GC.getGame().getGameTurn())
		note("CITY T%d P%d %s founded %s at (%d,%d)" % (GC.getGame().getGameTurn(), o, GC.getPlayer(o).getCivilizationShortDescription(0), c.getName(), c.getX(), c.getY()))
	except:
		pass


def noDiplo(argsList):
	# mode alone: an AI's diplomacy screen (trade offer) holds the human turn for ever (r12 bench finding) - close it
	# unanswered (the human seat declines by silence) and log it
	try:
		note("DIPLO T%d comment %s from player %d - closed unanswered" % (GC.getGame().getGameTurn(), argsList[0], CyDiplomacy().getWhoTradingWith()))
	except:
		note("DIPLO comment closed")
	CyDiplomacy().closeScreen()


def foundSetup():
	# R2d: make the gate's work possible for every major (seat 0 included): the techs of every settler-kind unit
	# granted to every major team, then ONE settler-kind unit put in every major's capital (seat 0's too). AIs then
	# should log R1 / R2 / R3 / R4 lines; seat 0 (a human seat, not on autoplay) must log none.
	found = [i for i in xrange(GC.getNumUnitInfos()) if GC.getUnitInfo(i).isFound()]
	techs = {}
	for i in found:
		info = GC.getUnitInfo(i)
		t = info.getPrereqAndTech()
		if t >= 0:
			techs[t] = 1
		try:
			for j in xrange(GC.getNUM_UNIT_AND_TECH_PREREQS()):
				t = info.getPrereqAndTechs(j)
				if t >= 0:
					techs[t] = 1
		except:
			pass
	# only techs of the prehistoric era (r13_R2Xd2: air settlers' techs put every major in the Nanotech era - the gate
	# needs era <= 2), so only the plain settler-kind units become trainable
	for t in techs.keys():
		if GC.getTechInfo(t).getEra() > 0:
			del techs[t]
	n = 0
	for p in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(p)
		if not pl.isAlive() or pl.isNPC():
			continue
		tm = GC.getTeam(pl.getTeam())
		for t in techs.keys():
			if not tm.isHasTech(t):
				tm.setHasTech(t, True, p, False, False)
				n += 1
	note("FOUNDSETUP %d techs of %d settler-kind units granted (%d grants): %s" % (len(techs), len(found), n, [GC.getTechInfo(t).getType() for t in techs.keys()][:12]))
	for p in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(p)
		if not pl.isAlive() or pl.isNPC() or pl.getNumCities() == 0:
			continue
		ok = [i for i in found if pl.canTrain(i, False, False)]
		c = pl.getCapitalCity()
		k = (ok or found)[0]
		u = pl.initUnit(k, c.getX(), c.getY(), UnitAITypes.UNITAI_SETTLE, DirectionTypes.NO_DIRECTION)
		note("FOUNDSETUP P%d %s: can train %s; put %s %d in its capital %s" % (p, pl.getCivilizationShortDescription(0), [GC.getUnitInfo(i).getType() for i in ok][:4],
			GC.getUnitInfo(k).getType(), u.getID(), c.getName().encode("ascii", "replace")))


def onStart():
	import CvAppInterface
	if cfg.get("scn_mode", "auto") == "alone":
		import CvDiplomacyInterface
		CvDiplomacyInterface.beginDiplomacy = noDiplo
		if cfg.get("scn_noevents") == "1":
			# an EVENT popup (r13_R1g: EVENTTRIGGER_GREAT_STORY, turn 1889) holds the human turn until clicked: random
			# events off for this run, in memory (CvPlayer::doEvents returns at once, CvPlayer.cpp 22614-22619)
			GC.getGame().setOption(GameOptionTypes.GAMEOPTION_NO_EVENTS, True)
			note("NOEVENTS option now %d" % int(GC.getGame().isOption(GameOptionTypes.GAMEOPTION_NO_EVENTS)))
		GC.getGame().setAIAutoPlay(0, 0)
		if cfg.get("scn_foundtech"):
			try:
				foundSetup()
			except:
				fail("R13R foundSetup")
		p0 = GC.getPlayer(0)
		note("SEAT0 at start: autoplay off; isHuman %d isHumanDisabled %d cities %d era %d (%s) NPC %d" % (int(p0.isHuman()), int(p0.isHumanDisabled()), p0.getNumCities(),
			p0.getCurrentEra(), GC.getEraInfo(p0.getCurrentEra()).getType(), int(p0.isNPC())))
	KEYS["Autolog__LogLevelUnitBBAI"] = int(cfg.get("scn_unitlog", "3"))
	SV["orig"].append(CvAppInterface.getOptionINT)
	CvAppInterface.getOptionINT = wrapped
	GC.refreshOptionsBUG()
	G = GC.getGame()
	SV["t0"] = G.getGameTurn()
	SV["clock"] = time.clock()
	note("START mode %s turn %d; BBAI levels city / player / unit %s (in memory only); human seat 0 human %d" % (cfg.get("scn_mode", "auto"), SV["t0"],
		[CvAppInterface.getOptionINT((k, 0)) for k in ("Autolog__LogLevelCityBBAI", "Autolog__LogLevelPlayerBBAI", "Autolog__LogLevelUnitBBAI")],
		int(GC.getPlayer(0).isHuman())))
	try:
		import CvEventInterface
		em = CvEventInterface.getEventManager()
		em.addEventHandler("unitBuilt", onUnitBuilt)
		em.addEventHandler("cityBuilt", onCityBuilt)
	except:
		fail("R13R handlers")
	census("census", SV["t0"])


def onUpdate():
	# mode alone + ctl:scn_stallsave=<file>: a human turn that lasts longer than ctl:scn_stall seconds is saved once
	# (the save's popup queue tells what holds it - content/r13/bench/popcount_r13.py), then the run ends
	if SV.get("hb") is None or SV.get("stalled") or not cfg.get("scn_stallsave"):
		return
	if time.clock() - SV["hb"] < float(cfg.get("scn_stall", "90")):
		return
	SV["stalled"] = 1
	G = GC.getGame()
	from CvPythonExtensions import CyInterface
	pl = GC.getPlayer(0)
	note("STALL turn %d: human turn %.0f s old, active player %d, turn active %d, end-turn state %s, focused %s" % (G.getGameTurn(),
		time.clock() - SV["hb"], G.getActivePlayer(), int(pl.isTurnActive()), CyInterface().getEndTurnState(), CyInterface().isFocused()))
	G.saveGame(cfg["scn_stallsave"])
	note("STALL saved %s" % cfg["scn_stallsave"])
	finish("R13R stall saved")


def onPlayerBegin(iPlayer, iTurn):
	if iPlayer == 0:
		SV["hb"] = time.clock()
	elif iPlayer == 1:
		SV["hb"] = None
	if iPlayer == 0 and cfg.get("scn_mode", "auto") == "auto":
		GC.getGame().setAIAutoPlay(0, 50)


def canTrainCheck(iTurn):
	# the first turn each major can train a settler kind (CyPlayer.canTrain of any unit with isFound)
	if "found" not in SV:
		SV["found"] = [i for i in xrange(GC.getNumUnitInfos()) if GC.getUnitInfo(i).isFound()]
		SV["cantrain"] = {}
	for i in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(i)
		if i in SV["cantrain"] or not pl.isAlive() or pl.isNPC():
			continue
		for u in SV["found"]:
			if pl.canTrain(u, False, False):
				SV["cantrain"][i] = iTurn
				note("CANTRAIN T%d P%d %s can train %s (human %d)" % (iTurn, i, pl.getCivilizationShortDescription(0), GC.getUnitInfo(u).getType(), int(pl.isHuman() or pl.isHumanDisabled())))
				break


def defender(u, owner):
	# a unit of the owner that can fight on land (CyUnit has no canDefend): combat > 0, land domain, not an animal
	if u.getOwner() != owner:
		return False
	info = GC.getUnitInfo(u.getUnitType())
	try:
		if u.isAnimal():
			return False
	except:
		pass
	return info.getCombat() > 0 and info.getDomainType() == DomainTypes.DOMAIN_LAND


def onTurn(iTurn):
	if SV["t0"] is None:
		return
	if cfg.get("scn_mode") == "quick":
		canTrainCheck(iTurn)
	k = iTurn - SV["t0"]
	if cfg.get("scn_mode") == "alone" and cfg.get("scn_noevents") == "1":
		# r13_R2Xd4: an EVENTTRIGGER_BREAKTHROUGH popup held seat 0's turn 402 with the option set at the start - see
		# whether the option is still on each turn, and set it again
		if not GC.getGame().isOption(GameOptionTypes.GAMEOPTION_NO_EVENTS):
			GC.getGame().setOption(GameOptionTypes.GAMEOPTION_NO_EVENTS, True)
			note("NOEVENTS T%d was OFF again - set again" % iTurn)
	try:
		q = GC.getMap().plot(103, 101)
		if q.isCity():
			c = q.getPlotCity()
			nd = 0
			kinds = []
			for j in xrange(q.getNumUnits()):
				u = q.getUnit(j)
				if defender(u, c.getOwner()):
					nd += 1
					kinds.append(GC.getUnitInfo(u.getUnitType()).getType().replace("UNIT_", ""))
			note("QOSQO T%d owner P%d %s pop %d defenders on the plot %d %s" % (iTurn, c.getOwner(), c.getName(), c.getPopulation(), nd, " ".join(kinds[:6])))
		else:
			note("QOSQO T%d no city at (103,101)" % iTurn)
	except:
		pass
	if cfg.get("scn_garrison"):
		# every city of a gated-size AI major (1-3 cities): its own units on the city plot that can defend
		out = []
		for i in xrange(GC.getMAX_PC_PLAYERS()):
			pl = GC.getPlayer(i)
			if not pl.isAlive() or pl.isNPC() or pl.isHuman() or pl.isHumanDisabled() or pl.getNumCities() > 3:
				continue
			c, it = pl.firstCity(False)
			while c:
				q = c.plot()
				nd = 0
				for j in xrange(q.getNumUnits()):
					u = q.getUnit(j)
					if defender(u, i):
						nd += 1
				out.append("%s=%d" % (c.getName().encode("ascii", "replace").replace(" ", "_"), nd))
				c, it = pl.nextCity(it, False)
		note("GARRISON T%d %s" % (iTurn, " ".join(out)))
	ev = int(cfg.get("scn_every", "50"))
	if k > 0 and k % ev == 0:
		census("census", iTurn)
	if k >= int(cfg.get("scn_turns", "150")):
		if k % ev != 0:
			census("census", iTurn)
		note("END after %d turns" % k)
		SV["t0"] = None
		finish("R13R done")
