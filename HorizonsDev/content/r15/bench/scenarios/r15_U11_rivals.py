# Scenario for the bench hook (Python 2.4, tabs): round 15 U11 - decision 20's rival constants in a real run + the four
# rival stories (r14-bench, 2026-12-06; paper content/r15/BENCH_R15.md). Lines "R15V". Player save copy (go15 STAGE).
#   onStart: every team granted every enabled technology to column ctl:scn_col (180); AI_LAG set to ctl:scn_lag for the
#     session (the test stage's copy; nothing else changed, NO city or gold boost); player 0's capital gets a Worldship
#     Yard (gate of The Star Is Taken)
#   every turn: launches with the city / treasury before (last turn's snapshot) and after, the launch cities' size
#     afterwards (launch.tsv); for the four stories, per player: the rule now (HzVoyages.story + the XML gates), fired,
#     the event chosen and the gift seen in the picked city (stories.tsv)
#   harness: turn +ctl:scn_orphan: an AI with a ship under way is destroyed (killCities + killUnits) -> The Orphan Ship;
#     (if no AI has launched by then, one gets a ship made + consumed + its hall first - logged)
#     turn +ctl:scn_last: every star nobody has taken gets a ship made + consumed + hall, spread over AIs that have none
#     -> all twelve known -> The Last Ship
#   ends at +ctl:scn_max or ctl:scn_secs seconds.
from CvPythonExtensions import *
import os
import time
execfile(cfg.get("scn_lib", ""), globals())
ST = {"t0": None, "done": 0, "clock": None, "snap": {}, "csnap": {}, "lc": [], "fired": {}, "elig": {}, "dead": -1}
STORIES = ("RIVAL_SAIL", "STAR_TAKEN", "ORPHAN", "LAST_SHIP")


def note(s):
	log("R15V " + s)


def majors():
	out = []
	for i in range(GC.getMAX_PC_PLAYERS()):
		p = GC.getPlayer(i)
		if p.isAlive() and not p.isNPC() and not p.isMinorCiv() and p.getTeam() >= 0:
			out.append(i)
	return out


def largest(p):
	best = None
	for c in p.cities():
		if best is None or c.getPopulation() > best.getPopulation():
			best = c
	return best


SPEC = {}


def spec(ty):
	if not SPEC.has_key(ty):
		SPEC[ty] = GC.getInfoTypeForString(ty)
	return SPEC[ty]


def citySnap(i):
	out = {}
	p = GC.getPlayer(i)
	for c in p.cities():
		out[c.getID()] = (c.getCulture(i), c.getHappinessTimer(), c.getFreeSpecialistCount(spec("SPECIALIST_GREAT_ENGINEER")),
			c.getFreeSpecialistCount(spec("SPECIALIST_GREAT_SCIENTIST")), c.getPopulation(), asc(c.getName()))
	return out


def snapshot():
	for i in majors():
		p = GC.getPlayer(i)
		c = largest(p)
		ST["snap"][i] = (p.getGold(), c and c.getPopulation() or 0, c and cityName(c) or "-")
		ST["csnap"][i] = citySnap(i)


def gates(i, sKey):
	"""The XML gates of the trigger besides the Python rule: (ok, text)."""
	p = GC.getPlayer(i)
	T = GC.getTeam(p.getTeam())
	if sKey == "RIVAL_SAIL":
		return p.getBuildingCount(B("BUILDING_PALACE")) > 0 and T.isHasTech(GC.getInfoTypeForString("TECH_HZ_GENERATION_SHIPS"))
	if sKey == "STAR_TAKEN":
		return p.getBuildingCount(B("BUILDING_HZ_WORLDSHIP_YARD")) > 0
	if sKey == "ORPHAN":
		return p.getBuildingCount(B("BUILDING_PALACE")) > 0 and T.isHasTech(GC.getInfoTypeForString("TECH_HZ_INTERSTELLAR_LASER_LINKS"))
	if sKey == "LAST_SHIP":
		for k in UNITS.keys():
			if p.getBuildingCount(hallOf(k)) > 0:
				return True
		return False
	return False


def gift(i, before, now):
	"""The city whose culture / happy timer / free great specialists changed most: text."""
	best = None
	for cid, a in now.items():
		b = before.get(cid)
		if b is None:
			continue
		d = (a[0] - b[0], a[1] - b[1], a[2] - b[2], a[3] - b[3])
		score = abs(d[1]) * 1000 + abs(d[2]) * 100000 + abs(d[3]) * 100000 + abs(d[0])
		if best is None or score > best[0]:
			best = (score, a[5], d)
	if best is None:
		return "-"
	return "%s culture %+d happy timer %+d free GE %+d free GS %+d" % (best[1], best[2][0], best[2][1], best[2][2], best[2][3])


def stories(iTurn):
	M = HVmod()
	for i in majors():
		p = GC.getPlayer(i)
		now = None
		for sKey in STORIES:
			ty = "EVENTTRIGGER_HZ_LP_" + sKey
			iTr = GC.getInfoTypeForString(ty)
			rule = M.story(ty, i)
			g = gates(i, sKey)
			if rule and g and not ST["elig"].has_key((i, sKey)):
				ST["elig"][(i, sKey)] = iTurn
			if p.isTriggerFired(iTr) and not ST["fired"].has_key((i, sKey)):
				ev = []
				for n in (1, 2):
					iE = GC.getInfoTypeForString("EVENT_HZ_LP_%s_%d" % (sKey, n))
					t = p.getEventOccuredTurn(iE)
					if t >= 0:
						ev.append("%d@%d" % (n, t))
				if now is None:
					now = citySnap(i)
				gtxt = gift(i, ST["csnap"].get(i, {}), now)
				dg = p.getGold() - ST["snap"].get(i, (p.getGold(), 0, "-"))[0]
				ST["fired"][(i, sKey)] = iTurn
				line = "%d\t%d\t%s\tFIRED\tevent %s\teligible since %s\tgold %+d\t%s" % (iTurn, i, sKey, ev, ST["elig"].get((i, sKey)), dg, gtxt)
				wappend("stories.tsv", line)
				note("STORY " + line.replace("\t", " | "))


def onStart():
	G = GC.getGame()
	ST["t0"] = G.getGameTurn()
	ST["clock"] = time.clock()
	M = HVmod()
	D = M.D
	try:
		spyMessages()
		col = int(cfg.get("scn_col", "180"))
		teams = {}
		for i in majors():
			teams[GC.getPlayer(i).getTeam()] = 1
		n = 0
		for iT in teams.keys():
			n += grantTeam(iT, col)
		old = D.AI_LAG
		D.AI_LAG = int(cfg.get("scn_lag", "1"))
		cap = GC.getPlayer(0).getCapitalCity()
		cap.changeHasBuilding(B("BUILDING_HZ_WORLDSHIP_YARD"), True)
		note("START turn %d: granted %d to %d teams (columns <= %d); AI_LAG %d -> %d (x %d %% = %d turns); staged: gap %d margin %d gold %d%% max %d reserve %d period %d; P0 yard in %s" % (
			ST["t0"], n, len(teams), col, old, D.AI_LAG, M.speedPercent(), M._scaled(D.AI_LAG, M.speedPercent()), D.AI_GAP, D.AI_POP_MARGIN,
			D.AI_GOLD_PERCENT, D.AI_MAX_PER_TEAM, D.AI_RESERVE, D.AI_PERIOD, cityName(cap)))
		yards = [i for i in majors() if GC.getPlayer(i).getBuildingCount(B("BUILDING_HZ_WORLDSHIP_YARD")) > 0]
		note("YARDS players %s" % yards)
		snapshot()
	except:
		fail("R15V start")


def onPlayerBegin(iPlayer, iTurn):
	if iPlayer == 0:
		GC.getGame().setAIAutoPlay(0, 500)


def giveShip(i, sKey):
	p = GC.getPlayer(i)
	c = p.getCapitalCity()
	u = p.initUnit(GC.getInfoTypeForString(UNITS[sKey]), c.getX(), c.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
	u.kill(True, -1)
	c.changeHasBuilding(hallOf(sKey), True)
	note("HARNESS SHIP %s for player %d in %s" % (sKey, i, cityName(c)))


def orphanStep():
	M = HVmod()
	rec = record()
	cand = [e[1] for e in M.launchLog if GC.getPlayer(e[1]).isAlive()]
	if not cand:
		for i in majors():
			if i != 0 and GC.getPlayer(i).getTeam() != GC.getPlayer(0).getTeam():
				cand = [i]
				break
		for s in M.ships():
			if not GC.getGame().isUnitMaxedOut(s["unit"], 0):
				giveShip(cand[0], s["key"])
				break
	i = cand[0]
	p = GC.getPlayer(i)
	met = [j for j in majors() if j != i and GC.getTeam(GC.getPlayer(j).getTeam()).isHasMet(p.getTeam())]
	note("ORPHAN HARNESS: player %d (%s, team %d) destroyed; met by %s" % (i, asc(p.getCivilizationShortDescription(0)), p.getTeam(), met))
	ST["dead"] = i
	p.killCities()
	p.killUnits()
	note("ORPHAN after kill: alive %d cities %d" % (p.isAlive(), p.getNumCities()))


def lastStep():
	M = HVmod()
	free = [s["key"] for s in M.ships() if not GC.getGame().isUnitMaxedOut(s["unit"], 0)]
	rec = record()
	known = M._knownStars(rec)
	left = [k for k in UNITS.keys() if not known.has_key(k)]
	have = {}
	for i in majors():
		for k in UNITS.keys():
			if GC.getPlayer(i).getBuildingCount(hallOf(k)) > 0:
				have[i] = 1
	takers = [i for i in majors() if i != 0 and not have.has_key(i) and GC.getPlayer(i).getNumCities() > 0]
	note("LAST HARNESS: free stars %s, not yet known %s; players with a hall %s; takers %s" % (free, left, have.keys(), takers[:len(left)]))
	j = 0
	for k in left:
		giveShip(takers[j % len(takers)], k)
		j += 1


def onTurn(iTurn):
	if ST["t0"] is None or ST["done"]:
		return
	k = iTurn - ST["t0"]
	try:
		M = HVmod()
		nL = LIB["launch"]
		for e in M.launchLog[nL:]:
			t, i, sKey = e
			p = GC.getPlayer(i)
			b = ST["snap"].get(i, (0, 0, "-"))
			c = p.getCapitalCity()
			cc = None
			for x in p.cities():
				if x.hasBuilding(hallOf(sKey)):
					cc = x
			ST["lc"].append((i, cc.getID(), sKey, t))
			line = "%d\t%d\t%s\tbefore: largest %s pop %d gold %d\tafter: %s pop %d gold %d (paid about %d)" % (t, i, sKey, b[2], b[1], b[0], cityName(cc),
				cc.getPopulation(), p.getGold(), b[0] - p.getGold())
			wappend("launch.tsv", line)
			note("LAUNCH " + line.replace("\t", " | "))
		logNew("turn")
		stories(iTurn)
		if k == int(cfg.get("scn_orphan", "60")):
			orphanStep()
		if k == int(cfg.get("scn_last", "70")):
			lastStep()
		if ST["lc"] and k % 5 == 0:
			out = []
			for (i, cid, sKey, t) in ST["lc"]:
				n = -1
				if GC.getPlayer(i).isAlive():
					for c in GC.getPlayer(i).cities():
						if c.getID() == cid:
							n = c.getPopulation()
				out.append("%s p%d %d" % (sKey, i, n))
			note("LAUNCHCITIES turn %d: %s" % (iTurn, out))
		if k % 10 == 0:
			note("TURN %d k %d (%.0f s): launches %d; free %d; ledger %s; STATS %s" % (iTurn, k, time.clock() - ST["clock"], len(M.launchLog),
				M.freeStars(), ledgerRows(), M.STATS))
		snapshot()
		if k >= int(cfg.get("scn_max", "90")) or time.clock() - ST["clock"] > int(cfg.get("scn_secs", "1900")):
			ST["done"] = 1
			miss = []
			for i in majors() + [ST["dead"]]:
				if i < 0:
					continue
				for sKey in STORIES:
					f = ST["fired"].has_key((i, sKey))
					el = ST["elig"].has_key((i, sKey))
					if f != el:
						miss.append("%d %s fired %d eligible %d" % (i, sKey, f, el))
			note("END turn %d k %d: launches %d %s; stories fired %d; fired-vs-eligible mismatches %s; messages %d; STATS %s" % (iTurn, k,
				len(M.launchLog), M.launchLog, len(ST["fired"]), miss, len(LIB["msgs"]), M.STATS))
			finish("R15V done")
	except:
		fail("R15V turn %d" % k)
