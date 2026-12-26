# Scenario for the bench hook (Python 2.4, tabs): round 13 Stage A1 = rivals baseline (RIVALS_ONE_CITY.md test B,
# baseline half): a NEW Giant C2C_Sol game at Snail, every seat AI (autorun=1), the player's options from the ini; as
# many turns as fit in ctl:scn_minutes of running; every ctl:scn_every turns per AI: cities, population, technologies,
# TECH_TRIBALISM, settle units built (unitBuilt, counted in memory) / alive, what the capital builds, research rate.
# ctl:scn_civs=18: if the world size gives fewer civilizations, the missing ones are added at GameStart with
# CyGame.addPlayer and a start like an existing AI's (its starting units; the free land plot with the best cached
# found value of player 1, at least 8 plots from every start) - said in the log. ctl:scn_human=1 (with autorun=0): player
# 0 is the human seat on AI autoplay, so that the GAME handicap is the human's (QuickHandicap). (r13-bench, 2026-12-05) Lines "R13A1B".
from CvPythonExtensions import *
import time
GC = CyGlobalContext()
SV = {"t0": None, "clock": None, "last": None, "turns": [], "built": {}, "trib": {}, "added": []}
CIVS = [("CIVILIZATION_MAYA", "LEADER_PACAL"), ("CIVILIZATION_INCA", "LEADER_HUAYNA_CAPAC"), ("CIVILIZATION_NETHERLANDS", "LEADER_WILHELMINA"),
	("CIVILIZATION_JAPAN", "LEADER_HIROHITO"), ("CIVILIZATION_FRANCE", "LEADER_JOANOFARC"), ("CIVILIZATION_JIVARO", "LEADER_CHIEF_HEAD_HUNTER"),
	("CIVILIZATION_CELT", "LEADER_BRENNUS"), ("CIVILIZATION_ZULU", "LEADER_SHAKA"), ("CIVILIZATION_OTTOMAN", "LEADER_SULEIMAN"),
	("CIVILIZATION_SIAM", "LEADER_RAMKHAM"), ("CIVILIZATION_EGYPT", "LEADER_HATSHEPSUT"), ("CIVILIZATION_HZ_NUBIA", "LEADER_HZ_AMANIRENAS"),
	("CIVILIZATION_HZ_HUNGARY", "LEADER_HZ_MATTHIAS"), ("CIVILIZATION_HZ_GRAN_COLOMBIA", "LEADER_HZ_BOLIVAR"), ("CIVILIZATION_CARTHAGE", "LEADER_DIDO"),
	("CIVILIZATION_HZ_TIBET", "LEADER_HZ_SONGTSEN_GAMPO"), ("CIVILIZATION_MONGOL", "LEADER_KUBLAI_KHAN"), ("CIVILIZATION_AMERICA", "LEADER_LINCOLN")]


def note(s):
	log("R13A1B " + s)


def T(s):
	return GC.getInfoTypeForString(s)


def majors():
	out = []
	for i in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(i)
		if pl.isAlive() and not pl.isNPC():
			out.append(i)
	return out


def freePlot(taken):
	# a free start plot: Earth land (Earth disk), not water / peak / hills, the best AI found value for player 1, at least 8 plots
	# from every taken start
	m = GC.getMap()
	best = None
	bv = 0
	p1 = GC.getPlayer(1)
	for i in xrange(m.numPlots()):
		p = m.plotByIndex(i)
		if p.isWater() or p.isPeak() or p.getNumUnits() > 0 or p.isCity():
			continue
		# Earth only (the C2C_Sol Earth disk, radius 0.29 x width around the grid centre, as the A2 probes)
		dx = p.getX() - (m.getGridWidth() - 1) / 2.0
		dy = p.getY() - (m.getGridHeight() - 1) / 2.0
		if dx * dx + dy * dy > (0.29 * m.getGridWidth()) ** 2:
			continue
		ok = True
		for x, y in taken:
			if max(abs(x - p.getX()), abs(y - p.getY())) < 8:
				ok = False
				break
		if not ok:
			continue
		try:
			v = p.getFoundValue(1)
		except:
			v = 0
		if v > bv:
			bv = v
			best = p
	return best, bv


def addCivs(want):
	have = majors()
	if len(have) >= want:
		note("civs %d >= %d, none added" % (len(have), want))
		return
	used = []
	for i in have:
		used.append(GC.getPlayer(i).getCivilizationType())
	taken = []
	for i in have:
		sp = GC.getPlayer(i).getStartingPlot()
		if sp is not None and sp.getX() >= 0:
			taken.append((sp.getX(), sp.getY()))
	ref = GC.getPlayer(have[-1])
	kit = []
	for u in ref.units():
		kit.append(u.getUnitType())
	note("adding %d civs; start kit (units of player %d): %s" % (want - len(have), have[-1], [GC.getUnitInfo(k).getType() for k in kit]))
	slot = 0
	for civ, ldr in CIVS:
		if len(majors()) >= want:
			break
		ic = T(civ)
		il = T(ldr)
		if ic < 0 or il < 0 or ic in used:
			continue
		while slot < GC.getMAX_PC_PLAYERS() and (GC.getPlayer(slot).isAlive() or GC.getPlayer(slot).isEverAlive()):
			slot += 1
		if slot >= GC.getMAX_PC_PLAYERS():
			note("no free slot")
			return
		try:
			GC.getGame().addPlayer(PlayerTypes(slot), LeaderHeadTypes(il), CivilizationTypes(ic), True)
			pl = GC.getPlayer(slot)
			p, v = freePlot(taken)
			if p is None:
				note("no start plot for %s" % civ)
				continue
			pl.setStartingPlot(p, True)
			taken.append((p.getX(), p.getY()))
			for k in kit:
				pl.initUnit(k, p.getX(), p.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
			used.append(ic)
			SV["added"].append(slot)
			note("added player %d %s / %s at (%d,%d) found value %d; alive %d units %d team %d" % (slot, civ, ldr, p.getX(), p.getY(), v,
				int(pl.isAlive()), pl.getNumUnits(), pl.getTeam()))
		except:
			fail("R13A1B addPlayer %s" % civ)
		slot += 1


def record(iTurn, tag):
	iTrib = T("TECH_TRIBALISM")
	nT = GC.getNumTechInfos()
	rows = []
	for i in majors():
		pl = GC.getPlayer(i)
		tm = GC.getTeam(pl.getTeam())
		nt = 0
		for t in xrange(nT):
			if tm.isHasTech(t):
				nt += 1
		if tm.isHasTech(iTrib) and i not in SV["trib"]:
			SV["trib"][i] = iTurn
		alive = 0
		for u in pl.units():
			if u.isFound():
				alive += 1
		prod = "-"
		if pl.getNumCities() > 0:
			try:
				prod = pl.getCapitalCity().getProductionName()
			except:
				prod = "?"
		try:
			rr = pl.calculateResearchRate(-1)
		except:
			rr = -1
		note("%s T%d P%d %-12s cities %d pop %d techs %d tribalism %s found-units built %d alive %d research %d units %d capital builds %s" % (
			tag, iTurn, i, pl.getCivilizationShortDescription(0)[:12], pl.getNumCities(), pl.getTotalPopulation(), nt,
			SV["trib"].get(i, "-"), SV["built"].get(i, 0), alive, rr, pl.getNumUnits(), prod))
		rows.append(pl.getNumCities())
	rows.sort()
	npc = 0
	npcBy = []
	for j in xrange(GC.getMAX_PLAYERS()):
		pj = GC.getPlayer(j)
		if pj.isAlive() and pj.isNPC():
			npc += pj.getNumUnits()
			npcBy.append("P%d %d" % (j, pj.getNumUnits()))
	note("%s T%d NPC units alive %d (%s)" % (tag, iTurn, npc, ", ".join(npcBy)))
	tt = SV["turns"][-int(cfg.get("scn_every", "50")):]
	mt = 0.0
	if tt:
		mt = sum(tt) / len(tt)
	note("%s T%d civs %d cities per civ median %s max %s; mean turn %.2f s over the last %d turns; wall %.0f s" % (tag, iTurn, len(rows),
		rows[len(rows) // 2], rows[-1], mt, len(tt), time.time() - SV["clock"]))


def onUnitBuilt(argsList):
	try:
		c, u = argsList[0], argsList[1]
		if u.isFound():
			o = u.getOwner()
			SV["built"][o] = SV["built"].get(o, 0) + 1
			note("BUILT T%d P%d %s in city (%d,%d)" % (GC.getGame().getGameTurn(), o, GC.getUnitInfo(u.getUnitType()).getType(), c.getX(), c.getY()))
	except:
		pass


def onBeginPlayerTurn(argsList):
	try:
		if argsList[1] == 0 and SV["t0"] is not None:
			GC.getGame().setAIAutoPlay(0, 100)
	except:
		pass


def onStart():
	G = GC.getGame()
	if cfg.get("scn_human") == "1":
		# autorun=0: player 0 is the HUMAN seat (so the game handicap is the human's, as in the player's game) and is
		# kept on AI autoplay from the first turn on (re-set at the start of each of its turns)
		G.setAIAutoPlay(0, 100)
		try:
			import CvEventInterface
			CvEventInterface.getEventManager().addEventHandler("BeginPlayerTurn", onBeginPlayerTurn)
		except:
			fail("R13A1B BeginPlayerTurn handler")
	SV["t0"] = G.getGameTurn()
	SV["clock"] = time.time()
	m = GC.getMap()
	if cfg.get("scn_handicap"):
		# the player's game: the human Chieftain, every AI Noble, GAME handicap Chieftain (it sets the AIs' iAI* values).
		# Under autorun player 0 is a disabled human: CvPlayer::setHandicap(h, True) -> CvGame::averageHandicaps counts
		# it (isHumanPlayer(true), CvPlayer.h 154; CvGame.cpp 10245-10263)
		try:
			GC.getPlayer(0).setHandicap(T(cfg["scn_handicap"]), True)
		except:
			fail("R13A1B setHandicap")
	note("START turn %d map %s %dx%d speed %s handicap %s; majors %d" % (SV["t0"], m.getMapScriptName(), m.getGridWidth(), m.getGridHeight(),
		GC.getGameSpeedInfo(G.getGameSpeedType()).getType(), GC.getHandicapInfo(G.getHandicapType()).getType(), len(majors())))
	try:
		addCivs(int(cfg.get("scn_civs", "18")))
	except:
		fail("R13A1B addCivs")
	try:
		import CvEventInterface
		CvEventInterface.getEventManager().addEventHandler("unitBuilt", onUnitBuilt)
	except:
		fail("R13A1B unitBuilt handler")
	for i in majors():
		pl = GC.getPlayer(i)
		sp = pl.getStartingPlot()
		note("player %d %s / %s handicap %s start (%d,%d) units %d" % (i, GC.getCivilizationInfo(pl.getCivilizationType()).getType(),
			GC.getLeaderHeadInfo(pl.getLeaderType()).getType(), GC.getHandicapInfo(pl.getHandicapType()).getType(), sp.getX(), sp.getY(), pl.getNumUnits()))
	record(SV["t0"], "rec")


def onTurn(iTurn):
	if SV["t0"] is None:
		return
	now = time.time()
	if SV["last"] is not None:
		SV["turns"].append(now - SV["last"])
	SV["last"] = now
	k = iTurn - SV["t0"]
	over = now - SV["clock"] > 60.0 * float(cfg.get("scn_minutes", "40"))
	if cfg.get("scn_until") and iTurn >= int(cfg["scn_until"]):
		over = True
	# A5 (2026-12-05): who is alive, every turn (a death is logged once); a save every ctl:scn_saveevery turns
	alive = {}
	for i in xrange(GC.getMAX_PLAYERS()):
		if GC.getPlayer(i).isAlive():
			alive[i] = 1
	prev = SV.get("alive")
	if prev is not None:
		for i in prev.keys():
			if i not in alive:
				pl = GC.getPlayer(i)
				note("DEATH turn %d: player %d %s (human seat %s, NPC %s) is no longer alive" % (iTurn, i, pl.getCivilizationShortDescription(0),
					int(pl.isHumanDisabled() or pl.isHuman()), int(pl.isNPC())))
		for i in alive.keys():
			if i not in prev:
				note("BIRTH turn %d: player %d %s alive" % (iTurn, i, GC.getPlayer(i).getCivilizationShortDescription(0)))
	SV["alive"] = alive
	se = int(cfg.get("scn_saveevery", "0"))
	if se > 0 and iTurn % se == 0 and cfg.get("scn_savedir"):
		try:
			sp = "%s/A5_T%03d.CivBeyondSwordSave" % (cfg["scn_savedir"], iTurn)
			t1 = time.clock()
			GC.getGame().saveGame(sp)
			note("SAVED turn %d %s in %.1f s" % (iTurn, sp, time.clock() - t1))
		except:
			fail("R13A1B save")
	if k % int(cfg.get("scn_every", "50")) == 0 or over:
		try:
			record(iTurn, "rec")
		except:
			fail("R13A1B record")
	if over:
		note("END after %d turns, %.0f s" % (k, now - SV["clock"]))
		SV["t0"] = None
		finish("R13A1B done")
