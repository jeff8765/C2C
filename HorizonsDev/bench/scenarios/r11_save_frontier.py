# Scenario for the bench hook (Python 2.4), 2026-11-28, round 11 research: where does the player's current game stand
# in the tech tree?  READ ONLY - nothing in the game is changed and nothing is saved.
#   ctl:loadfile=<COPY of the save>   ctl:autoplay=0   ctl:scenario=<this file>   ctl:scn_out=<folder>
# Writes <scn_out>\frontier_dump.txt (tab separated rows, first field = row kind) and logs "FR ..." lines;
# "FRONTIER DONE" at the end.  The offline script content\r11\research\build_frontier.py turns the dump into
# SAVE_FRONTIER.md and save_techs.tsv.
from CvPythonExtensions import *
import os, time
GC = CyGlobalContext()
SV = {"ticks": 0, "done": 0}


def note(s):
	log("FR " + s)


def safe(fn, default):
	try:
		return fn()
	except:
		return default


def dump():
	out = []

	def s(x):
		if isinstance(x, unicode):
			return x.encode("utf-8")
		return str(x)

	def row(*a):
		out.append("\t".join([s(x) for x in a]))

	GAME = GC.getGame()
	MAP = GC.getMap()
	ap = GAME.getActivePlayer()
	pl = GC.getPlayer(ap)
	iTeam = pl.getTeam()
	team = GC.getTeam(iTeam)
	row("game", "turn", GAME.getGameTurn())
	row("game", "year", GAME.getGameTurnYear())
	row("game", "speed", GC.getGameSpeedInfo(GAME.getGameSpeedType()).getType())
	row("game", "handicap_game", GC.getHandicapInfo(GAME.getHandicapType()).getType())
	row("game", "map_script", safe(lambda: MAP.getMapScriptName(), "?"))
	row("game", "world_size", GC.getWorldInfo(MAP.getWorldSize()).getType())
	row("game", "map_wh", "%dx%d" % (MAP.getGridWidth(), MAP.getGridHeight()))
	row("game", "game_era", GC.getEraInfo(GAME.getCurrentEra()).getType())
	row("game", "start_era", GC.getEraInfo(GAME.getStartEra()).getType())
	for i in xrange(GC.getNumGameOptionInfos()):
		if GAME.isOption(i):
			row("option", GC.getGameOptionInfo(i).getType())
	# human player
	row("human", "id", ap)
	row("human", "name", pl.getName())
	row("human", "is_human", pl.isHuman())
	row("human", "autoplay", GAME.getAIAutoPlay(ap))
	row("human", "civ", GC.getCivilizationInfo(pl.getCivilizationType()).getType())
	row("human", "civ_desc", pl.getCivilizationShortDescription(0))
	row("human", "leader", GC.getLeaderHeadInfo(pl.getLeaderType()).getType())
	row("human", "handicap", GC.getHandicapInfo(pl.getHandicapType()).getType())
	row("human", "team", iTeam)
	row("human", "cities", pl.getNumCities())
	row("human", "population", pl.getTotalPopulation())
	row("human", "era", GC.getEraInfo(pl.getCurrentEra()).getType())
	row("human", "gold", pl.getGold())
	row("human", "gold_rate", safe(lambda: pl.calculateGoldRate(), "?"))
	row("human", "research_commerce", safe(lambda: pl.getCommerceRate(CommerceTypes.COMMERCE_RESEARCH), "?"))
	row("human", "research_rate", safe(lambda: pl.calculateResearchRate(-1), "?"))
	cur = pl.getCurrentResearch()
	row("human", "current_research", (cur >= 0 and GC.getTechInfo(cur).getType()) or "NONE")
	if cur >= 0:
		row("human", "current_progress", "%d/%d" % (team.getResearchProgress(cur), team.getResearchCost(cur)))
	for k in ("COMMERCE_GOLD", "COMMERCE_RESEARCH", "COMMERCE_CULTURE", "COMMERCE_ESPIONAGE"):
		ct = getattr(CommerceTypes, k)
		row("human", "percent_" + k, safe(lambda: pl.getCommercePercent(ct), "?"))
	# major teams (other than the human's)
	majors = []
	for iP in xrange(GC.getMAX_PC_PLAYERS()):
		q = GC.getPlayer(iP)
		if q.isAlive():
			if q.getTeam() != iTeam and q.getTeam() not in majors:
				majors.append(q.getTeam())
			row("player", iP, q.getName(), GC.getCivilizationInfo(q.getCivilizationType()).getType(),
				GC.getLeaderHeadInfo(q.getLeaderType()).getType(), q.getTeam(), int(q.isHuman()), q.getNumCities(),
				q.getTotalPopulation(), GC.getEraInfo(q.getCurrentEra()).getType(),
				safe(lambda: q.calculateResearchRate(-1), "?"))
	# techs
	for i in xrange(GC.getNumTechInfos()):
		ti = GC.getTechInfo(i)
		nAI = 0
		for t in majors:
			if GC.getTeam(t).isHasTech(i):
				nAI += 1
		qpos = safe(lambda: pl.getQueuePosition(i), -1)
		row("tech", ti.getType(), ti.getGridX(), ti.getGridY(), GC.getEraInfo(ti.getEra()).getType(),
			ti.getResearchCost(), team.getResearchCost(i), int(not ti.isDisable()), int(team.isHasTech(i)),
			int(cur == i), qpos, int(safe(lambda: pl.canResearch(i, False), False)), nAI,
			team.getResearchProgress(i), ti.getDescription())
	# per major team: highest gridX tech owned
	for t in [iTeam] + majors:
		tm = GC.getTeam(t)
		best = (-1, "")
		n = 0
		for i in xrange(GC.getNumTechInfos()):
			if tm.isHasTech(i):
				n += 1
				gx = GC.getTechInfo(i).getGridX()
				if gx > best[0]:
					best = (gx, GC.getTechInfo(i).getType())
		row("team", t, tm.getName(), n, best[0], best[1])
	# civics
	cur = []
	for o in xrange(GC.getNumCivicOptionInfos()):
		c = pl.getCivics(o)
		cur.append(c)
		row("civicopt", GC.getCivicOptionInfo(o).getType(), (c >= 0 and GC.getCivicInfo(c).getType()) or "NONE")
	for c in xrange(GC.getNumCivicInfos()):
		ci = GC.getCivicInfo(c)
		tp = ci.getTechPrereq()
		row("civic", ci.getType(), GC.getCivicOptionInfo(ci.getCivicOptionType()).getType(),
			(tp >= 0 and GC.getTechInfo(tp).getType()) or "NONE", int(tp < 0 or team.isHasTech(tp)),
			int(safe(lambda: pl.canDoCivics(c), False)), int(pl.isCivic(c)), ci.getDescription())
	row("human", "civic_upkeep_current", safe(lambda: pl.getCivicUpkeep(cur, True), "?"))
	return out


def onStart():
	try:
		t0 = time.clock()
		rows = dump()
		d = cfg.get("scn_out") or outdir
		if not os.path.isdir(d):
			os.makedirs(d)
		f = open(os.path.join(d, "frontier_dump.txt"), "w")
		for r in rows:
			f.write(r + "\n")
		f.close()
		note("dump %d rows in %.1f s -> %s" % (len(rows), time.clock() - t0, d))
	except:
		fail("r11_save_frontier dump")


def onUpdate():
	if SV["done"]:
		return
	SV["ticks"] += 1
	if SV["ticks"] < 5:
		return
	SV["done"] = 1
	log("FRONTIER DONE")
	finish("frontier")
