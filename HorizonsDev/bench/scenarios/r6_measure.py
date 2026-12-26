# Measurements shared by atlas_check.py and atlas_save_probe.py (Python 2.4, in the game; execfile'd into the
# scenario's namespace, which provides log / cfg / fail).  2026-11-13, for review B.
#
# lottery(tag, iPlayer): the denominator of the random-event lottery (CvPlayer::doEvents, CvPlayer.cpp:22632-22676).
#   Per turn: with chance  EraInfo.iEventChancePerTurn / EVENT_PROBABILITY_ROLL_SIDES  a lottery is held among every
#   trigger whose getEventTriggerWeight > 0 AND whose initTriggeredData succeeds (plot / city / unit / building
#   conditions); a trigger of weight w then wins with w / W.  getEventTriggerWeight is NOT exposed to Python, so its
#   player-level test (isEventTriggerPossible, CvPlayer.cpp:23030-23167) is re-done here from the XML (Z rows of the
#   lists file): game-active (CyGame.isEventActive), ObsoleteTechs, not recurring and already fired, OrPreReqs,
#   AndPreReqs, PrereqEvents, Civic, iMinTreasury; then the weight with the unit / building multipliers.  Two
#   simplifications, said in the output: "already fired" is approximated by "one of its events has occurred for the
#   player" (isTriggerFired is not exposed), and the unit multiplier counts the player's units of the listed types.
#   Each player-level candidate is then tried with initTriggeredData(i, bFire=False): that is the engine's own
#   condition test; the data it leaves in the player's trigger list are harmless in a test game / save COPY.
def _zrows():
	if ST.has_key("_z"):
		return ST["_z"]
	out = []
	for line in open(cfg["scn_r6_lists"]).read().split("\n"):
		parts = line.split("\t")
		if len(parts) > 3 and parts[0] == "Z":
			d = {}
			for kv in parts[3].split(";"):
				if kv.find("=") > 0:
					k, v = kv.split("=", 1)
					d[k] = v
			out.append((parts[1], d))
	ST["_z"] = out
	return out


def _l(d, k):
	v = d.get(k, "")
	if not v:
		return []
	return v.split(",")


def _occurred(pl, events):
	for e in events:
		i = GC.getInfoTypeForString(e)
		if i >= 0 and pl.getEventOccured(i) is not None:
			return True
	return False


def lottery(tag, iPlayer, r6batches=None):
	GAME = GC.getGame()
	pl = GC.getPlayer(iPlayer)
	team = GC.getTeam(pl.getTeam())
	era = pl.getCurrentEra()
	chance = GC.getEraInfo(era).getEventChancePerTurn()
	sides = GC.getDefineINT("EVENT_PROBABILITY_ROLL_SIDES")
	W1 = W2 = n1 = n2 = nForced = nMult = 0
	won = []
	r6 = []
	r6set = {}
	if r6batches is not None:
		for r in ST.get("rows", []):
			if r[0] == "T" and r[3].get("batch") in r6batches:
				r6set[r[1]] = r[3].get("batch")
	for ty, d in _zrows():
		i = GC.getInfoTypeForString(ty)
		if i < 0:
			continue
		w = int(d.get("w", "0") or 0)
		if w == 0 or not GAME.isEventActive(i):
			continue
		bad_ = 0
		for t in _l(d, "obs"):
			j = GC.getInfoTypeForString(t)
			if j >= 0 and team.isHasTech(j):
				bad_ = 1
				break
		if bad_ or (d.get("rec") != "1" and _occurred(pl, _l(d, "events"))):
			continue
		ort = [GC.getInfoTypeForString(t) for t in _l(d, "ort")]
		if ort and not [j for j in ort if j >= 0 and team.isHasTech(j)]:
			continue
		if [t for t in _l(d, "andt") if GC.getInfoTypeForString(t) < 0 or not team.isHasTech(GC.getInfoTypeForString(t))]:
			continue
		if [e for e in _l(d, "prereq") if GC.getInfoTypeForString(e) < 0 or pl.getEventOccured(GC.getInfoTypeForString(e)) is None]:
			continue
		if d.get("civic") and (GC.getInfoTypeForString(d["civic"]) < 0 or not pl.isCivic(GC.getInfoTypeForString(d["civic"]))):
			continue
		if int(d.get("treasury", "0") or 0) > 0 and pl.getGold() < int(d["treasury"]):
			continue
		if w < 0:
			nForced += 1
			continue
		if d.get("bmul") == "1" and _l(d, "bld"):
			nMult += 1
			w = w * sum([pl.getBuildingCount(GC.getInfoTypeForString(b)) for b in _l(d, "bld") if GC.getInfoTypeForString(b) >= 0])
		if d.get("umul") == "1" and _l(d, "units"):
			nMult += 1
			want = [GC.getInfoTypeForString(u) for u in _l(d, "units")]
			w = w * len([u for u in pl.units() if u.getUnitType() in want])
		if w <= 0:
			continue
		n1 += 1
		W1 += w
		okInit = False
		try:
			data = pl.initTriggeredData(i, False, -1, -1, -1, -1, -1, -1, -1, -1, -1)
			okInit = data is not None
		except:
			okInit = False
		if okInit:
			# the data stay in the player's trigger list (bFire False): mark them as ours by the counter only
			n2 += 1
			W2 += w
			won.append((w, ty))
		if r6set.has_key(ty):
			r6.append("%s(%s) w%d %s" % (ty.replace("EVENTTRIGGER_HZ_", ""), r6set[ty], w, (okInit and "conditions met") or "conditions NOT met"))
	won.sort()
	won.reverse()
	log("R6 LOT %s player %d, era %s: event chance per turn %d / %d (EraInfo iEventChancePerTurn / EVENT_PROBABILITY_ROLL_SIDES)" % (
		tag, iPlayer, GC.getEraInfo(era).getType(), chance, sides))
	log("R6 LOT %s player-level (getEventTriggerWeight > 0, re-done from the XML): %d triggers, W1 = %d; with their plot / city conditions met (initTriggeredData): %d triggers, W = %d; forced (weight -1) possible: %d; multiplied weights: %d" % (
		tag, n1, W1, n2, W2, nForced, nMult))
	log("R6 LOT %s ten heaviest in the lottery: %s" % (tag, ", ".join(["%s %d" % (t.replace("EVENTTRIGGER_", ""), w) for w, t in won[:10]]) or "none"))
	if W2 > 0 and sides > 0:
		p60 = 100.0 * chance / sides * 60.0 / W2
		log("R6 LOT %s a weight-60 trigger (once possible) wins %.3f percent of turns = about one turn in %.0f" % (tag, p60, (p60 > 0 and 100.0 / p60) or 0))
	if r6batches is not None:
		log("R6 LOT %s round-6 triggers possible at player level now (%d): %s" % (tag, len(r6), "; ".join(r6) or "none"))
	return W2


# scanCost(tag): what an iWeight -1 trigger costs per turn (coordinator, 2026-11-13).  A -1 trigger is tried every
# turn for every player that passes the player-level tests: CvPlayer::doEvents -> trigger(i) -> initTriggeredData(i,
# bFire True) - for a plot-picking trigger without bPickCity that is a scan of every map plot (CvPlayer.cpp:21082-
# 21093) before any Python hook runs.  Timed here with initTriggeredData(i, bFire False), the same code path without
# the firing: the 46 wonder stories (EVENTTRIGGER_HZ_AV_* / _AW_*) for player 0 and for a civilization that owns none
# of the wonder plots, and the AO report triggers (bPickCity + BuildingsRequired: no map scan) for comparison.
# A successful call leaves its trigger data in the player's list (harmless in a test game / save COPY), so the
# repetitions are kept small for player 0.
def _storyOwnerSet():
	MAP = GC.getMap()
	owners = {}
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		f = p.getFeatureType()
		if f >= 0 and GC.getFeatureInfo(f).getType().startswith("FEATURE_PLATY_HZ_NW_") and p.getOwner() >= 0:
			owners[p.getOwner()] = owners.get(p.getOwner(), 0) + 1
	return owners


def _timeScans(iPlayer, trigs, reps):
	import time
	pl = GC.getPlayer(iPlayer)
	n = hits = 0
	t0 = time.clock()
	for r in xrange(reps):
		for i in trigs:
			d = pl.initTriggeredData(i, False, -1, -1, -1, -1, -1, -1, -1, -1, -1)
			n += 1
			if d is not None:
				hits += 1
	dt = time.clock() - t0
	return dt, n, hits


def scanCost(tag, reps=5):
	MAP = GC.getMap()
	stories = []
	reports = []
	for i in xrange(GC.getNumEventTriggerInfos()):
		ty = GC.getEventTriggerInfo(i).getType()
		if ty.startswith("EVENTTRIGGER_HZ_AV_") or ty.startswith("EVENTTRIGGER_HZ_AW_"):
			stories.append(i)
	for r in ST.get("rows", []):
		if r[0] == "T" and r[3].get("batch") == "AO" and r[3].get("city") == "1":
			i = GC.getInfoTypeForString(r[1])
			if i >= 0:
				reports.append(i)
	owners = _storyOwnerSet()
	alive = [i for i in xrange(GC.getMAX_PC_PLAYERS()) if GC.getPlayer(i).isAlive() and GC.getPlayer(i).getNumCities() > 0]
	other = None
	for i in alive:
		if i != 0 and not owners.has_key(i):
			other = i
			break
	log("R6 COST %s map %dx%d = %d plots, %d civilizations with cities; wonder plots owned per player %s" % (
		tag, MAP.getGridWidth(), MAP.getGridHeight(), MAP.numPlots(), len(alive), owners))
	for who, reps_ in ((0, max(1, reps // 2)), (other, reps)):
		if who is None:
			log("R6 COST %s no civilization without a wonder plot" % tag)
			continue
		dt, n, hits = _timeScans(who, stories, reps_)
		if n:
			ms = 1000.0 * dt / n
			log("R6 COST %s wonder stories, player %d: %d scans in %.3f s = %.3f ms per trigger-scan (%d succeeded); 46 stories x %d civilizations = %.3f s per game turn" % (
				tag, who, n, dt, ms, hits, len(alive), ms * len(stories) * len(alive) / 1000.0))
	if reports:
		dt, n, hits = _timeScans((other is not None and other) or 0, reports, reps)
		if n:
			log("R6 COST %s AO-style bPickCity + BuildingsRequired triggers (%d), player %s: %.3f ms per call (%d of %d succeeded)" % (
				tag, len(reports), (other is not None and other) or 0, 1000.0 * dt / n, hits, n))


# gpInSpace(city, iPlayer): what the Earth-only great people can do in a space city (review B).
def gpInSpace(city, iPlayer):
	pl = GC.getPlayer(iPlayer)
	MAP = GC.getMap()
	# something to hurry: the first building the city can construct
	pushed = "-"
	if not city.isProduction():
		for b in xrange(GC.getNumBuildingInfos()):
			if city.canConstruct(b, False, False, False):
				city.pushOrder(OrderTypes.ORDER_CONSTRUCT, b, -1, False, False, False, True)
				pushed = GC.getBuildingInfo(b).getType()
				break
	for ut in ("UNIT_SCIENTIST", "UNIT_GREAT_ENGINEER", "UNIT_ARTIST"):
		iU = GC.getInfoTypeForString(ut)
		if iU < 0:
			log("R6 GPS %s not in the game" % ut)
			continue
		u = pl.initUnit(iU, city.getX(), city.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
		g = u.getGroup()
		p = city.plot()
		disc = g.canStartMission(int(MissionTypes.MISSION_DISCOVER), -1, -1, p, False)
		joins = []
		for s in xrange(GC.getNumSpecialistInfos()):
			if GC.getUnitInfo(iU).getGreatPeoples(s):
				joins.append("%s %s" % (GC.getSpecialistInfo(s).getType().replace("SPECIALIST_", ""), g.canStartMission(int(MissionTypes.MISSION_JOIN), s, -1, p, False)))
		golden = g.canStartMission(int(MissionTypes.MISSION_GOLDEN_AGE), -1, -1, p, False)
		hurry = u.canHurry(p, False)
		moves = 0
		nbr = 0
		for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
			q = MAP.plot(city.getX() + dx, city.getY() + dy)
			if q is None:
				continue
			nbr += 1
			if u.canEnterPlot(q, False, False, False):
				moves += 1
		log("R6 GPS %s in %s (%s): canDiscover %s, join as great specialist %s, golden age %s, hurry %s (city builds %s%s), can enter %d of %d neighbouring plots" % (
			ut, city.getName(), GC.getTerrainInfo(p.getTerrainType()).getType(), disc, joins or "no specialist", golden, hurry,
			city.getProductionName(), (pushed != "-" and ", pushed by the test") or "", moves, nbr))
		u.kill(False, -1)
