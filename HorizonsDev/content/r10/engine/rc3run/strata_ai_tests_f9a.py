# COPY f9a by r10-bench (2026-11-17): + era log of every player (EAI F9A era ...) each turn on change.
# (was) COPY soak by r10-bench (2026-11-17, block F8): + proxy counters at each usage line, scn_saveevery=N (a save into outdir), scn_validate=1 (the full validator at the end).
# Scenario for the bench hook (Python 2.4): round 10 "Strata", step 10 (AI) - the tests of ENGINE_MAP_AI.md section E
# in a new game played by the AI.  PREPARED, NOT RUN by its author.  Commands / pass lines: R10\ENGINE_AI_BUILD.md 7.
# Needs rebuilt8-e2ai, core1's XML (option, texts, schema) and core2's merge file (tagged layers), option ON.
# The hook predefines log, cfg, fail, finish, outdir.  Lines: "EAI OK <test> ..." / "EAI FAIL <test> ..." / "EAI ...".
#   scn_mode=cityai   E1 / E2 / E3 / E4 / E5 / E7 / E10: every AI player gets the techs of the wind, solar and well lines;
#                     every worked bare land tile of an AI city gets a Farm (else a Mine) at the start; then scn_turns
#                     (default 30) turns of autoplay with a per-turn census of every AI-owned tile.
#                     scn_safe=1 switches "Workers leave old improvements" ON for every AI player (E2), 0 OFF (E3).
#   scn_mode=usage    "does the AI use it at all": no set-up; every scn_every (default 10) turns the complementary
#                     improvements per player; ends after scn_turns (default 100) turns.
from CvPythonExtensions import *
GC = CyGlobalContext()
ST = {"t0": None, "prev": {}, "changes": {}, "hist": {}, "back": {}, "ev": {}, "fail": 0, "ok": 0, "bestlogged": 0}
EVENTS = ("comp_added", "comp_upgraded", "comp_lost_with_primary_change", "comp_lost_other", "primary_replaced",
	"primary_removed", "primary_upgraded", "primary_added", "conflict_tiles", "well_beside_primary")


def T(s):
	return GC.getInfoTypeForString(s)


def cfgInt(key, default):
	try:
		return int(cfg.get(key, default))
	except:
		return default


def ok(name, text):
	ST["ok"] += 1
	log("EAI OK %s %s" % (name, text))


def bad(name, text):
	ST["fail"] += 1
	log("EAI FAIL %s %s" % (name, text))


def nm(e):
	if e < 0:
		return "NONE"
	return GC.getImprovementInfo(e).getType()


def upgradesOf(e):
	# every type reachable from e by upgrade edges (main + alternatives), at most 16 steps
	seen = {}
	front = [e]
	for k in range(16):
		nxt = []
		for x in front:
			info = GC.getImprovementInfo(x)
			cands = [info.getImprovementUpgrade()] + [info.getAlternativeImprovementUpgradeType(i) for i in range(info.getNumAlternativeImprovementUpgradeTypes())]
			for c in cands:
				if c >= 0 and not seen.has_key(c):
					seen[c] = 1
					nxt.append(c)
		front = nxt
	return seen


def classifyValidator(text):
	"""rc3 findings (ENGINE_RC3_FINDINGS.md items 1 and 2): two kinds of validator line are stale caches of the
	UNCHANGED engine, not layer faults. A yield line of a plot WITHOUT a complementary improvement that lies outside
	every current city radius of its owner (getWorkingCity() is None): player-wide yield changes (golden age, civics)
	reach only the plots of the cities' CURRENT radius (CvPlayer::updateYield -> CvCity::updateYield -> plots()).
	A plot-group zobrist line whose cached resource hash lags: CvCity::init adds no zobrist toggle (CvCity::kill
	has one), the hash is a hint that only decides whether bonuses are recounted. Returns (real lines, note lines)."""
	real = []
	notes = []
	for line in text.split("\n"):
		if line.find("MISMATCH") < 0:
			continue
		w = line.split()
		if line.find(" zobrist ") >= 0:
			notes.append(line)
			continue
		if len(w) >= 6 and w[1] == "plot" and w[3] == "yield":
			try:
				xy = w[2].split(",")
				p = GC.getMap().plot(int(xy[0]), int(xy[1]))
			except:
				p = None
			if p is not None and p.getNumAdditionalImprovements() == 0 and p.getWorkingCity() is None:
				notes.append(line)
				continue
		real.append(line)
	return real, notes


def aiPlayers():
	out = []
	for i in range(GC.getMAX_PC_PLAYERS()):
		p = GC.getPlayer(i)
		if p.isAlive() and not p.isHuman() and not p.isNPC():
			out.append(i)
	return out


def state(p):
	return (p.getImprovementType(), p.getAdditionalImprovementType(0), p.getAdditionalImprovementType(1), p.getOwner())


def census(iTurn):
	m = GC.getMap()
	ai = aiPlayers()
	perPlayer = {}
	WELL = T("IMPROVEMENT_GROUNDWATER_WELL")
	for i in range(m.numPlots()):
		p = m.plotByIndex(i)
		o = p.getOwner()
		if o not in ai:
			continue
		s = state(p)
		c = perPlayer.setdefault(o, [0, 0, 0, 0])	# primary only, primary + 1, primary + 2, complementary only
		n = p.getNumAdditionalImprovements()
		if n > 0 and s[0] < 0:
			c[3] += 1
		elif s[0] >= 0:
			c[n] += 1
		if p.getLandUseMarks() & p.getLandUseRefusals():
			ST["ev"]["conflict_tiles"] = ST["ev"].get("conflict_tiles", 0) + 1
			if ST["ev"]["conflict_tiles"] <= 5:
				log("EAI conflict tile (%d,%d): %s + %s, %s" % (p.getX(), p.getY(), nm(s[0]), nm(s[1]), nm(s[2])))
		old = ST["prev"].get(i)
		ST["prev"][i] = s
		if old is None or old[3] != s[3] or old[:3] == s[:3]:
			continue
		ST["changes"][i] = ST["changes"].get(i, 0) + 1
		# rc3 finding 3: an oscillation is a RETURN to a layer state the tile had before (A -> B -> A), not a count
		h = ST["hist"].setdefault(i, [tuple(old[:3])])
		if tuple(s[:3]) in h:
			ST["back"][i] = ST["back"].get(i, 0) + 1
			if ST["back"][i] <= 3:
				log("EAI E10 tile (%d,%d) went back to an earlier state %s" % (p.getX(), p.getY(), str(tuple(s[:3]))))
		h.append(tuple(s[:3]))
		oldC = [x for x in old[1:3] if x >= 0]
		newC = [x for x in s[1:3] if x >= 0]
		primaryChanged = old[0] != s[0]
		for x in newC:
			if x not in oldC:
				up = 0
				for y in oldC:
					if upgradesOf(y).has_key(x):
						up = 1
				ev(up and "comp_upgraded" or "comp_added", i, p, old, s)
				if not up and x == WELL and s[0] >= 0:
					ev("well_beside_primary", i, p, old, s)
		for y in oldC:
			if y not in newC and not [x for x in newC if upgradesOf(y).has_key(x)]:
				ev(primaryChanged and "comp_lost_with_primary_change" or "comp_lost_other", i, p, old, s)
		if primaryChanged:
			if old[0] < 0:
				ev("primary_added", i, p, old, s)
			elif s[0] < 0:
				ev("primary_removed", i, p, old, s)
			elif upgradesOf(old[0]).has_key(s[0]):
				ev("primary_upgraded", i, p, old, s)
			else:
				ev("primary_replaced", i, p, old, s)
	for o in ai:
		c = perPlayer.get(o, [0, 0, 0, 0])
		log("EAI T %d player %d tiles: primary only %d, +1 %d, +2 %d, complementary only %d" % (iTurn, o, c[0], c[1], c[2], c[3]))
	return perPlayer


def ev(kind, i, p, old, s):
	ST["ev"][kind] = ST["ev"].get(kind, 0) + 1
	if ST["ev"][kind] <= int(cfg.get("scn_evmax", "8")):
		log("EAI ev T %d %s (%d,%d) owner %d: %s+[%s,%s] -> %s+[%s,%s]" % (CyGame().getGameTurn(), kind, p.getX(), p.getY(), s[3], nm(old[0]), nm(old[1]), nm(old[2]), nm(s[0]), nm(s[1]), nm(s[2])))


def bestBuilds(iTurn):
	add = 0
	allb = 0
	for o in aiPlayers():
		pl = GC.getPlayer(o)
		for city in pl.cities():
			for idx in range(1, 37):
				q = city.getCityIndexPlot(idx)
				if q is None or q.getX() < 0 or q.getOwner() != o or not city.isWorkingPlot(q):
					continue
				if 1:
					b = city.AI_getBestBuild(idx)
					if b >= 0:
						allb += 1
						if q.isBuildAdditive(b):
							add += 1
							if add <= 5:
								log("EAI additive best build T %d (%d,%d) %s over %s, value %d" % (iTurn, q.getX(), q.getY(), GC.getBuildInfo(b).getType(), nm(q.getImprovementType()), city.AI_getBestBuildValue(idx)))
						if q.isBuildDestroyingComplementary(b):
							bad("E1-Q2 best-build-destroys", "T %d (%d,%d) %s" % (iTurn, q.getX(), q.getY(), GC.getBuildInfo(b).getType()))
	log("EAI best builds T %d: %d in all, %d additive" % (iTurn, allb, add))
	return add


def setupCityAI():
	techs = []
	for s in ("IMPROVEMENT_WINDMILL", "IMPROVEMENT_MODERN_WINDMILL", "IMPROVEMENT_SOLAR_PANELS", "IMPROVEMENT_GROUNDWATER_WELL", "IMPROVEMENT_FARM", "IMPROVEMENT_MINE"):
		if T(s) >= 0:
			techs.append(GC.getImprovementInfo(T(s)).getPrereqTech())
	FARM, MINE = T("IMPROVEMENT_FARM"), T("IMPROVEMENT_MINE")
	safe = cfgInt("scn_safe", 0)
	placed = 0
	for o in aiPlayers():
		pl = GC.getPlayer(o)
		team = GC.getTeam(pl.getTeam())
		for t in techs:
			if t >= 0 and not team.isHasTech(t):
				team.setHasTech(t, True, o, False, False)
		pl.setOption(PlayerOptionTypes.PLAYEROPTION_SAFE_AUTOMATION, safe == 1)
		for city in pl.cities():
			for idx in range(1, 37):
				q = city.getCityIndexPlot(idx)
				if q is None or q.getX() < 0 or q.isWater() or q.isCity() or q.getOwner() != o or q.getImprovementType() >= 0 or not city.isWorkingPlot(q):
					continue
				if q.canHaveImprovement(FARM, pl.getTeam(), False):
					q.setImprovementType(FARM)
					placed += 1
				elif q.canHaveImprovement(MINE, pl.getTeam(), False):
					q.setImprovementType(MINE)
					placed += 1
	log("EAI setup: %d AI players, safe automation %d, %d worked tiles given a farm or mine" % (len(aiPlayers()), safe, placed))


def finishCityAI():
	e = ST["ev"]
	log("EAI events %s" % ", ".join(["%s %d" % (k, e.get(k, 0)) for k in EVENTS]))
	osc = ST["back"].keys()
	busy = [i for i in ST["changes"].keys() if ST["changes"][i] > 2]
	safe = cfgInt("scn_safe", 0)
	if e.get("comp_added", 0) > 0:
		ok("E1 complementaries-added", "%d" % e.get("comp_added", 0))
	else:
		bad("E1 complementaries-added", "none in %d turns" % cfgInt("scn_turns", 30))
	if e.get("comp_lost_with_primary_change", 0) == 0:
		ok("E1-Q2 never-removed-for-a-primary", "0")
	else:
		bad("E1-Q2 never-removed-for-a-primary", "%d complementary improvements went with a primary change" % e["comp_lost_with_primary_change"])
	if e.get("conflict_tiles", 0) == 0:
		ok("E4 no-conflicting-tile", "0 tile-turns with a mark its other layer refuses")
	else:
		bad("E4 no-conflicting-tile", "%d tile-turns" % e["conflict_tiles"])
	if safe == 1:
		if e.get("primary_replaced", 0) == 0:
			ok("E2 safe-automation-replaces-no-primary", "comp added %d" % e.get("comp_added", 0))
		else:
			bad("E2 safe-automation-replaces-no-primary", "%d primaries replaced" % e["primary_replaced"])
	else:
		log("EAI E3 safe automation OFF: primaries replaced %d (each one is a build the AI valued higher; compare with E2)" % e.get("primary_replaced", 0))
	if len(osc) == 0:
		ok("E10 no-oscillation", "no tile went back to an earlier layer state (%d tiles changed more than twice, e.g. a fort removed and a pasture built: a note)" % len(busy))
	else:
		bad("E10 no-oscillation", "%d tiles went back to an earlier layer state" % len(osc))
	log("EAI comp_lost_other %d (pillage, features, depletion: look at the ev lines), wells beside a primary %d" % (e.get("comp_lost_other", 0), e.get("well_beside_primary", 0)))
	v = GC.getMap().plotByIndex(0).validateMapLayers(False)
	real, notes = classifyValidator(v)
	if notes:
		log("EAI NOTE validator: %d lines are stale caches of the unchanged engine (outer-ring yields, plot-group hint hash): %s" % (len(notes), " | ".join(notes[:6])))
	if len(real) == 0:
		ok("VALID map-validator", v.strip().split("\n")[-1])
	else:
		bad("VALID map-validator", " | ".join(real)[:2000])


def onStart():
	mode = cfg.get("scn_mode", "cityai")
	try:
		opt = CyGame().isOption(GameOptionTypes.GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS)
	except:
		opt = False
	log("EAI START mode %s, option %s" % (mode, opt))
	ST["t0"] = CyGame().getGameTurn()
	if mode == "cityai":
		setupCityAI()
	census(ST["t0"])


ERAS = {}


def eraLog(iTurn):
	# F9a: the era of every alive player each turn when it changes (the active player marked)
	GC_ = CyGlobalContext()
	act = CyGame().getActivePlayer()
	for i in range(GC_.getMAX_PC_PLAYERS()):
		pl = GC_.getPlayer(i)
		if not pl.isAlive():
			continue
		e = pl.getCurrentEra()
		if ERAS.get(i) != e:
			tag = ""
			if i == act:
				tag = " (ACTIVE player)"
			log("EAI F9A era T %d player %d%s: %s -> %s" % (iTurn, i, tag, ERAS.get(i), GC_.getEraInfo(e).getType()))
			ERAS[i] = e


def onPlayerBegin(iPlayer, iTurn):
	# F9a: a loaded save - the hook's autoplay of player 0 is reset before player 0's next turn (bench fact,
	# crescendo_lib.keepAutoplay), so it is set again at the start of every player-0 turn
	if iPlayer == 0 and ST.get("t0") is not None:
		CyGame().setAIAutoPlay(0, 50)


def onTurn(iTurn):
	try:
		eraLog(iTurn)
	except:
		log("EAI F9A era log failed")
	if ST["t0"] is None:
		return
	n = iTurn - ST["t0"]
	mode = cfg.get("scn_mode", "cityai")
	if mode == "cityai":
		census(iTurn)
		if n in (1, 5, 10):
			bestBuilds(iTurn)
		if n >= cfgInt("scn_turns", 30):
			finishCityAI()
			log("EAI SUMMARY ok %d fail %d" % (ST["ok"], ST["fail"]))
			log("EAI DONE")
			ST["t0"] = None
			finish("eai cityai")
	else:
		if n % cfgInt("scn_every", 10) == 0 or n >= cfgInt("scn_turns", 100):
			per = census(iTurn)
			tot = 0
			for o in per.keys():
				tot += per[o][1] + 2 * per[o][2] + per[o][3]
			log("EAI USE T %d: %d complementary improvements on AI land" % (iTurn, tot))
			try:
				c = [GC.getMap().plot(0, 0).getDebugVisualInfo(i) for i in range(5)]
				log("EAI SOAK counters T %d: proxy pointers %d, proxies alive %d, builders alive %d, created %d, destroyed %d" % (iTurn, c[0], c[1], c[2], c[3], c[4]))
			except:
				pass
		se = cfgInt("scn_saveevery", 0)
		if se > 0 and n > 0 and n % se == 0:
			import os
			sp = os.path.join(outdir, "soak_t%d.CivBeyondSwordSave" % iTurn)
			GC.getGame().saveGame(sp)
			log("EAI SOAK saved %s" % sp)
		if n >= cfgInt("scn_turns", 100):
			if cfg.get("scn_validate", "0") == "1":
				v = GC.getMap().plotByIndex(0).validateMapLayers(True)
				log("EAI SOAK validator at the end: %s" % v.replace(chr(10), " | ")[:3000])
			log("EAI DONE")
			ST["t0"] = None
			finish("eai usage")
