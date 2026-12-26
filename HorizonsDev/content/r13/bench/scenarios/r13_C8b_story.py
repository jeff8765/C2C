# Scenario for the bench hook (Python 2.4, tabs): round 13 Stage C8b - decision 34 b, DT's story pacer with small
# cities (r13-bench, 2026-12-05; paper content/r13/BENCH_R13.md). A copy of an Ice Age save, every seat on AI autoplay.
# HzDeepTime.storyCanDo (the trigger's PythonCanDo) is wrapped in memory: after each player's first call of a turn the
# pacer's memo (turn, pick) and the lane list of that turn are read. At each game turn start every player's DT stories
# are compared with the turn before (isTriggerFired): a story that is fired now and was not = fired in the turn before.
# Per player and turn: LANE = the lane list held a story the player had not had yet; PICK = the pacer chose one;
# FIRED = a DT story fired. A pick that fired nothing = a story the engine refused (or lost). Lines "R13B".
#   ctl:scn_turns=N (60)
from CvPythonExtensions import *
GC = CyGlobalContext()
SV = {"t0": None, "fired": {}, "seen": {}, "lanes": 0, "picks": 0, "fires": 0, "lost": [], "pops": [], "nolane": 0, "done": 0}


def note(s):
	log("R13B " + s)


def firedSet(DT, p):
	pl = GC.getPlayer(p)
	out = {}
	for k in DT._stories().keys():
		try:
			if pl.isTriggerFired(k):
				out[k] = 1
		except:
			pass
	return out


def majors():
	out = []
	for p in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(p)
		if pl.isAlive() and not pl.isNPC() and pl.getNumCities() > 0:
			out.append(p)
	return out


def onStart():
	import HzDeepTime
	DT = HzDeepTime
	G = GC.getGame()
	SV["t0"] = G.getGameTurn()
	orig = DT.storyCanDo

	def wrapped(argsList):
		r = orig(argsList)
		try:
			data = argsList[0]
			p = int(data.ePlayer)
			t = G.getGameTurn()
			if not SV["seen"].has_key((p, t)):
				memo = DT._storyMemo.get(p)
				lane = DT._storyTurn is not None and DT._storyTurn[0] == t and DT._storyTurn[1] or []
				pl = GC.getPlayer(p)
				due = [k for k in lane if not pl.isTriggerFired(k)]
				pops = [c.getPopulation() for c in DT._cities(pl)]
				SV["seen"][(p, t)] = (memo and memo[0] == t and memo[1] or -1, len(due), pops)
		except:
			fail("R13B wrap")
		return r
	DT.storyCanDo = wrapped
	G.setAIAutoPlay(0, 50)
	if cfg.get("scn_grant"):
		# as r13_C7: the technologies of one tech-tree column go to player 0's team (DT's state follows the lead)
		col = int(cfg["scn_grant"])
		tm = GC.getTeam(GC.getPlayer(0).getTeam())
		n = 0
		for i in xrange(GC.getNumTechInfos()):
			if GC.getTechInfo(i).getGridX() == col and not tm.isHasTech(i):
				tm.setHasTech(i, True, 0, False, False)
				n += 1
		note("GRANT turn %d: %d technologies of column %d" % (G.getGameTurn(), n, col))
	reqs = DT._storyReqs()
	per = {}
	for k, v in DT._stories().items():
		e = per.setdefault(v[0], [0, 0])
		e[0] += 1
		if reqs.get(k, (0,))[0] > 1:
			e[1] += 1
	note("STORIES per state (stories, of them with a minimum population over 1): %s" % sorted(per.items()))
	for p in majors():
		SV["fired"][p] = firedSet(DT, p)
	note("START turn %d; majors %d; DT stories %d; already fired per player %s" % (SV["t0"], len(majors()), len(DT._stories()),
		dict([(p, len(SV["fired"][p])) for p in majors()])))


def onPlayerBegin(iPlayer, iTurn):
	# r13_C8b stalled at player 0's turn 4: the load's autoplay setting runs out - re-set at its turn start (as r13_C5)
	if iPlayer == 0:
		GC.getGame().setAIAutoPlay(0, 50)


def onTurn(iTurn):
	if SV["t0"] is None or SV["done"]:
		return
	import HzDeepTime
	DT = HzDeepTime
	t = iTurn		# r13_C8b2: the pacer's pick of game turn t (players' doTurn) is fired before BeginGameTurn t
	for p in majors():
		now = firedSet(DT, p)
		new = [k for k in now.keys() if not SV["fired"].get(p, {}).has_key(k)]
		SV["fired"][p] = now
		s = SV["seen"].get((p, t))
		pick, due, pops = s or (-1, 0, [])
		if due:
			SV["lanes"] += 1
			SV["pops"].extend(pops)
		if pick >= 0:
			SV["picks"] += 1
		if new:
			SV["fires"] += len(new)
		if pick >= 0 and pick not in new:
			SV["lost"].append((t, p, GC.getEventTriggerInfo(pick).getType(), pops))
		if new and pick < 0:
			SV["nolane"] += 1
		if due or pick >= 0 or new:
			note("T%d P%d lane-due %d pick %s fired %s city sizes %s" % (t, p, due, pick >= 0 and GC.getEventTriggerInfo(pick).getType() or "-",
				[GC.getEventTriggerInfo(k).getType() for k in new], pops))
	if iTurn - SV["t0"] >= int(cfg.get("scn_turns", "60")):
		SV["done"] = 1
		ps = SV["pops"]
		note("SUMMARY turns %d-%d: lane turns that came (a player had a story due) %d; picks %d; DT stories fired %d; picks that fired nothing %d %s; fired without a pick %d; city sizes on lane turns: max %s, share of size 1 %s" % (
			SV["t0"], t, SV["lanes"], SV["picks"], SV["fires"], len(SV["lost"]), SV["lost"][:10], SV["nolane"], ps and max(ps) or "-",
			ps and ("%.2f" % (float(len([x for x in ps if x == 1])) / len(ps))) or "-"))
		then_finish("R13B done")
