# Scenario for the bench hook (Python 2.4, runs inside the game): functional test of round 5 "Epics" (world races and
# sagas). Needs cfg key scn_r5_lists = the file written by make_r5_lists.py. Lines start with R5. Errors show as
# HOOKERROR + traceback.
#
# Unlike CyPlayer.trigger() (which skips the player-level checks: techs, PrereqEvents, fired state), this test lets the
# engine's own per-turn event pass (CvPlayer::doEvents, iWeight -1 triggers) do the firing. It reconstructs every chain
# from the lists file (opening trigger -> quest -> trigger whose PrereqEvents is that quest -> the next quest opened by
# its choices' AdditionalEvents ...), and every turn it sets up the conditions of the CURRENT step of each chain only,
# so that steps complete one per turn and each can be checked:
#   onStart  cities, contacts, the opening techs of every chain
#   onTurn   for each chain: what happened during the last turn (quest opened / cleared, which choice, buildings
#            granted, the global quest in other players' logs), then the set-up for the next step
# One race is set up for ANOTHER civilization (the "loser test"): it must win, our quest must close, the trophy must
# go to its city. At the end a summary line per chain.
from CvPythonExtensions import *
GC = CyGlobalContext()
ST = {}


def T(s):
	return GC.getInfoTypeForString(s)


def readLists():
	rows = []
	for line in open(cfg["scn_r5_lists"]).read().split("\n"):
		if not line.strip():
			continue
		parts = line.split("\t")
		d = {}
		if len(parts) > 3:
			for kv in parts[3].split(";"):
				if kv.find("=") > 0:
					k, v = kv.split("=", 1)
					d[k] = v
		rows.append((parts[0], parts[1], int(parts[2]), d))
	return rows


def lst(d, k):
	v = d.get(k, "")
	if not v:
		return []
	return v.split(",")


def num(d, k):
	try:
		return int(d.get(k, "0") or 0)
	except:
		return 0


def short(s):
	for p in ("EVENTTRIGGER_HZ_", "EVENT_HZ_", "BUILDING_HZ_"):
		if s.startswith(p):
			return s[len(p):]
	return s


# ---------------------------------------------------------------- chains

def buildChains(rows):
	TRIG, EV = {}, {}
	order = []
	for kind, ty, era, d in rows:
		if kind == "T":
			TRIG[ty] = (era, d)
			order.append(ty)
		elif kind == "E":
			EV[ty] = d
	byPrereq = {}
	for ty in order:
		pre = lst(TRIG[ty][1], "prereq")
		if len(pre) == 1:
			byPrereq.setdefault(pre[0], []).append(ty)
	chains = []
	for ty in order:
		era, d = TRIG[ty]
		if lst(d, "prereq"):
			continue
		evs = lst(d, "events")
		q = None
		if evs and EV.get(evs[0], {}).get("quest") == "1":
			q = evs[0]
		elif evs:
			# world races: the opener's choice is a lasting OPEN event that opens the quest through AdditionalEvents
			for a in lst(EV.get(evs[0], {}), "adds"):
				an = a.split(":")[0]
				if EV.get(an, {}).get("quest") == "1":
					q = an
		if q is None:
			log("R5 note: %s has no prerequisite event and opens no quest - not a chain opener" % short(ty))
			continue
		steps = []
		seen = {}
		while q and not seen.has_key(q):
			seen[q] = 1
			nxt = byPrereq.get(q, [])
			if len(nxt) != 1:
				steps.append((q, None))
				log("R5 CHAIN ERROR %s: quest %s is completed by %d triggers %s" % (short(ty), short(q), len(nxt), [short(x) for x in nxt]))
				break
			t = nxt[0]
			steps.append((q, t))
			q2 = None
			for e in lst(TRIG[t][1], "events"):
				for a in lst(EV.get(e, {}), "adds"):
					an = a.split(":")[0]
					if EV.get(an, {}).get("quest") == "1":
						if q2 is not None and q2 != an:
							log("R5 CHAIN ERROR %s: choices of %s open different quests %s / %s" % (short(ty), short(t), short(q2), short(an)))
						q2 = an
			q = q2
		# a race is a chain whose finishing trigger is global (the first finisher closes it for everybody); since the
		# review the openers of races are per player, like the base game's own quests
		race = bool(steps and steps[0][1] and TRIG[steps[0][1]][1].get("glob") == "1")
		chains.append({"open": ty, "race": race, "steps": steps, "era": era, "pos": -1, "log": [], "set": {}, "done": 0})
	return TRIG, EV, chains


# ---------------------------------------------------------------- set-up helpers

def grant(team, iPlayer, techs):
	n = 0
	for t in techs:
		i = T(t)
		if i >= 0 and not team.isHasTech(i):
			team.setHasTech(i, True, iPlayer, False, False)
			n += 1
	return n


def earthPlot(avoid, dist=8):
	MAP = GC.getMap()
	for i in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(i)
		if p.isWater() or p.isCity() or p.isPeak() or p.getOwner() != -1:
			continue
		if GC.getTerrainInfo(p.getTerrainType()).getType() not in ("TERRAIN_GRASSLAND", "TERRAIN_PLAINS", "TERRAIN_LUSH"):
			continue
		ok = 1
		for (x, y) in avoid:
			if abs(x - p.getX()) < dist and abs(y - p.getY()) < dist:
				ok = 0
		if ok:
			return p
	return None


def spacePlot(terrain, avoid):
	MAP = GC.getMap()
	want = T(terrain)
	if want < 0:
		return None
	for i in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(i)
		if p.getTerrainType() != want or p.isCity() or p.getFeatureType() != -1:
			continue
		ok = 1
		for (x, y) in avoid:
			if abs(x - p.getX()) < 8 and abs(y - p.getY()) < 8:
				ok = 0
		if ok:
			return p
	return None


def newCity(pl, iPlayer, p, pop, culture=1000000):
	c = pl.initCity(p.getX(), p.getY())
	c.setCulture(iPlayer, culture, True)
	c.setPopulation(pop)
	ST.setdefault("avoid", []).append((p.getX(), p.getY()))
	return c


def cityFor(iPlayer, d):
	# the city whose map category fits the step: Earth capital unless the goal needs a space building
	pl = GC.getPlayer(iPlayer)
	key = "cap%d" % iPlayer
	cats = []
	for b in lst(d, "bld"):
		bi = T(b)
		if bi >= 0:
			info = GC.getBuildingInfo(bi)
			try:
				for j in xrange(info.getNumMapCategoryTypes()):
					cats.append(GC.getMapCategoryInfo(info.getMapCategoryType(j)).getType())
			except:
				pass
			break
	if cats and "MAPCATEGORY_EARTH" not in cats:
		for k in ("orb%d" % iPlayer, "deep%d" % iPlayer):
			if ST.has_key(k):
				return pl.getCity(ST[k])
	return pl.getCity(ST[key])


def prepBuilding(city, s):
	# the continuous requirements of a building (lines R of the lists file): its resource, one of its "or" resources,
	# and power - a building without them is switched off when the city's turn is processed
	r = ST.get("REQ", {}).get(s)
	if not r:
		return
	pl = GC.getPlayer(city.getOwner())
	team = GC.getTeam(pl.getTeam())
	for b in [r.get("bonus", "")] + lst(r, "orbonus")[:1]:
		bi = T(b)
		if not b or bi < 0:
			continue
		# a resource counts for nothing before its trade technology (CvCity::getNumBonuses)
		info = GC.getBonusInfo(bi)
		for ti in (info.getTechCityTrade(), info.getTechReveal()):
			if ti >= 0 and not team.isHasTech(ti):
				team.setHasTech(ti, True, city.getOwner(), False, False)
		if not city.hasBonus(bi):
			city.changeFreeBonus(bi, 1)
	if r.get("power") == "1" and not city.isPower():
		city.changePowerCount(1)


def giveFirst(city, names):
	# the first building of the list that is ACTIVE once given (the test knows techs of many eras at once, so early
	# buildings may already be obsolete or replaced); a building that stays inactive is taken away again
	last = None
	for s in names:
		i = T(s)
		if i < 0:
			continue
		prepBuilding(city, s)
		if city.hasBuilding(i) and city.isActiveBuilding(i):
			return "%s(already there, active)" % s.replace("BUILDING_", "")
		had = city.hasBuilding(i)
		if not had:
			city.changeHasBuilding(i, True)
		if city.isActiveBuilding(i):
			return "%s(active)" % s.replace("BUILDING_", "")
		if not had:
			city.changeHasBuilding(i, False)
		last = s
	if last:
		return "NONE OF THE LIST IS ACTIVE HERE (last tried %s)" % last.replace("BUILDING_", "")
	return "no building of the list exists"


def preparePlot(iPlayer, d, near):
	"""a plot that meets the step's plot conditions, owned by iPlayer if bOwnPlot; returns (plot, notes)"""
	MAP = GC.getMap()
	terr = lst(d, "terr")
	feat = lst(d, "feat")
	imp = lst(d, "imp")
	bon = lst(d, "bon")
	route = lst(d, "route")
	own = d.get("ownplot") == "1"
	ptype = d.get("plottype", "")
	notes = []
	# an existing plot that already has the terrain / feature / plot type (any owner unless bOwnPlot)
	if (terr or feat or ptype) and not own:
		for i in xrange(MAP.numPlots()):
			p = MAP.plotByIndex(i)
			if p.isCity():
				continue
			if ptype and int(p.getPlotType()) != int(ptype):
				continue
			if terr and GC.getTerrainInfo(p.getTerrainType()).getType() not in terr:
				continue
			if feat and (p.getFeatureType() < 0 or GC.getFeatureInfo(p.getFeatureType()).getType() not in feat):
				continue
			notes.append("found %s%s at %d,%d" % ("/".join(terr + feat), ptype and " plot type %s" % ptype or "", p.getX(), p.getY()))
			return p, notes
	# otherwise convert a plot next to `near`
	for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1), (2, 0), (0, 2), (-2, 0), (0, -2), (2, 1), (1, 2)):
		p = MAP.plot(near.getX() + dx, near.getY() + dy)
		if p is None or p.isCity():
			continue
		if own and p.getOwner() != iPlayer:
			continue
		if ST.get("used", {}).has_key((p.getX(), p.getY())):
			continue
		ST.setdefault("used", {})[(p.getX(), p.getY())] = 1
		if ptype:
			try:
				p.setPlotType(PlotTypes(int(ptype)), True, True)
			except:
				pass
		if terr:
			ti = T(terr[0])
			tname = terr[0]
			if tname.find("OCEAN") >= 0 or tname.find("SEA") >= 0 or tname.find("TRENCH") >= 0 or tname.find("COAST") >= 0 or tname.find("LAKE") >= 0:
				try:
					p.setPlotType(PlotTypes.PLOT_OCEAN, True, True)
				except:
					pass
			elif tname == "TERRAIN_PEAK":
				try:
					p.setPlotType(PlotTypes.PLOT_PEAK, True, True)
				except:
					pass
			p.setTerrainType(ti, True, True)
		if feat:
			p.setFeatureType(T(feat[0]), 0)
		if imp:
			p.setImprovementType(T(imp[0]))
		if bon:
			p.setBonusType(T(bon[0]))
		if route:
			p.setRouteType(T(route[0]))
		notes.append("prepared %d,%d (%s)" % (p.getX(), p.getY(), "/".join(terr[:1] + feat[:1] + imp[:1] + bon[:1] + route[:1]) or "plain"))
		return p, notes
	return None, ["no plot could be prepared"]


def placeUnit(pl, d, p):
	# the first unit of the list whose domain fits the plot
	for u in lst(d, "units"):
		ui = T(u)
		if ui < 0:
			continue
		dom = GC.getUnitInfo(ui).getDomainType()
		if p.isWater() and dom != DomainTypes.DOMAIN_SEA:
			continue
		if not p.isWater() and dom == DomainTypes.DOMAIN_SEA:
			continue
		pl.initUnit(ui, p.getX(), p.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
		return u
	u = lst(d, "units")[:1]
	if u and T(u[0]) >= 0:
		pl.initUnit(T(u[0]), p.getX(), p.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
		return u[0] + "(domain does not fit)"
	return "no unit"


def setup(iPlayer, ty, d):
	"""make the step's conditions true for player iPlayer; returns a description"""
	pl = GC.getPlayer(iPlayer)
	team = GC.getTeam(pl.getTeam())
	notes = []
	k = grant(team, iPlayer, lst(d, "andt") + lst(d, "ort")[:1])
	if k:
		notes.append("%d techs" % k)
	city = cityFor(iPlayer, d)
	if lst(d, "bld"):
		n = max(1, num(d, "nbld"))
		if d.get("city") == "1" or n <= 1:
			notes.append(giveFirst(city, lst(d, "bld")))
		else:
			# empire count: the sum of the listed buildings over all cities must reach n
			have = 0
			for b in lst(d, "bld"):
				if T(b) >= 0:
					have += pl.getBuildingCount(T(b))
			made = 0
			cities = []
			(loopCity, it) = pl.firstCity(False)
			while loopCity:
				cities.append(loopCity)
				(loopCity, it) = pl.nextCity(it, False)
			for c in cities:
				for b in lst(d, "bld"):
					bi = T(b)
					if have + made >= n:
						break
					if bi >= 0 and not c.hasBuilding(bi):
						prepBuilding(c, b)
						c.changeHasBuilding(bi, True)
						made += 1
			while have + made < n:
				p = earthPlot(ST.get("avoid", []), 4)
				if p is None:
					break
				c = newCity(pl, iPlayer, p, 6, 50000)
				for b in lst(d, "bld"):
					bi = T(b)
					if have + made >= n:
						break
					if bi >= 0:
						prepBuilding(c, b)
						c.changeHasBuilding(bi, True)
						made += 1
			notes.append("empire count %d of the list (had %d, gave %d)" % (n, have, made))
	if num(d, "minpop"):
		need = num(d, "minpop") + 1
		if d.get("city") == "1":
			if city.getPopulation() < need:
				city.setPopulation(need)
		elif pl.getTotalPopulation() < need:
			city.setPopulation(city.getPopulation() + need - pl.getTotalPopulation())
		notes.append("population for %s" % d.get("minpop"))
	for pv in lst(d, "minprop"):
		pn, v = pv.split(":")
		try:
			city.getProperties().setValueByProperty(T(pn), int(v) * 4 + 100)
			notes.append("%s %d" % (pn, int(v) * 4 + 100))
		except:
			notes.append("could not set %s" % pn)
	for pv in lst(d, "maxprop"):
		pn, v = pv.split(":")
		try:
			city.getProperties().setValueByProperty(T(pn), min(0, int(v)) - 100)
			notes.append("%s low" % pn)
		except:
			notes.append("could not set %s" % pn)
	if lst(d, "pminprop") or lst(d, "pmaxprop"):
		notes.append("PLAYER PROPERTIES NOT SET (test cannot)")
	if num(d, "angry") < 0:
		gap = city.unhappyLevel(0) - city.happyLevel() - num(d, "angry") + 10
		if gap > 0:
			city.changeExtraHappiness(gap)
		notes.append("happiness +%d" % max(gap, 0))
	if num(d, "unhealthy") < 0:
		gap = city.badHealth(False) - city.goodHealth() - num(d, "unhealthy") + 10
		if gap > 0:
			city.changeExtraHealth(gap)
		notes.append("health +%d" % max(gap, 0))
	if num(d, "nrel"):
		rels = lst(d, "rels")
		if not rels:
			rels = [GC.getReligionInfo(i).getType() for i in xrange(GC.getNumReligionInfos())]
		k = 0
		for r in rels:
			if k >= num(d, "nrel"):
				break
			ri = T(r)
			if ri >= 0:
				if not city.isHasReligion(ri):
					city.setHasReligion(ri, True, False, False)
				k += 1
		notes.append("%d religions" % k)
	if num(d, "ncorp"):
		corps = lst(d, "corps")
		if not corps:
			corps = [GC.getCorporationInfo(i).getType() for i in xrange(GC.getNumCorporationInfos())]
		k = 0
		for r in corps:
			if k >= num(d, "ncorp"):
				break
			ri = T(r)
			if ri >= 0:
				if not city.isHasCorporation(ri):
					city.setHasCorporation(ri, True, False, False)
				k += 1
		notes.append("%d corporations" % k)
	if d.get("civic"):
		ci = T(d["civic"])
		pl.setCivics(GC.getCivicInfo(ci).getCivicOptionType(), ci)
		notes.append("civic")
	if num(d, "treasury") and pl.getGold() < num(d, "treasury") + 10:
		pl.changeGold(num(d, "treasury") + 10 - pl.getGold())
		notes.append("gold")
	nplots = num(d, "plots")
	if nplots:
		first = None
		for j in xrange(nplots):
			p, pn = preparePlot(iPlayer, d, city)
			notes += pn
			if p is None:
				break
			if first is None:
				first = p
			if d.get("onplot") == "1":
				notes.append("unit " + placeUnit(pl, d, p))
	elif num(d, "nunits") and lst(d, "units"):
		notes.append("unit " + placeUnit(pl, d, city.plot()))
	return "; ".join(notes) or "nothing to set up"


# ---------------------------------------------------------------- per-turn check

def occurred(iP, ev):
	i = T(ev)
	if i < 0:
		return False
	return GC.getPlayer(iP).getEventOccured(i) is not None


def cityBuildings(iP, names):
	pl = GC.getPlayer(iP)
	out = []
	(c, it) = pl.firstCity(False)
	while c:
		for b in names:
			bi = T(b)
			if bi >= 0 and c.hasBuilding(bi):
				out.append("%s in %s" % (short(b), c.getName()))
		(c, it) = pl.nextCity(it, False)
	return out


def others(iPlayer):
	out = []
	for iP in xrange(GC.getMAX_PC_PLAYERS()):
		if iP != iPlayer and GC.getPlayer(iP).isAlive():
			out.append(iP)
	return out


def eventBuildings(evs):
	# buildings granted by the choices themselves or by a non-quest follow-up they apply (SB's crowns)
	out = []
	for e in evs:
		d = ST["EV"].get(e, {})
		cands = [d.get("bld")]
		for a in lst(d, "adds"):
			ad = ST["EV"].get(a.split(":")[0], {})
			if ad.get("quest") != "1":
				cands.append(ad.get("bld"))
		for b in cands:
			if b and b not in out:
				out.append(b)
	return out


def diag(iP, t, d):
	# why a step has not fired: every condition the lists file knows, as the engine sees it now
	pl = GC.getPlayer(iP)
	team = GC.getTeam(pl.getTeam())
	out = []
	miss = [x for x in lst(d, "andt") if T(x) >= 0 and not team.isHasTech(T(x))]
	if miss:
		out.append("techs missing %s" % miss)
	for q in lst(d, "prereq"):
		if not occurred(iP, q):
			out.append("prereq %s not occurred" % short(q))
	city = cityFor(iP, d)
	if lst(d, "bld"):
		st = []
		for b in lst(d, "bld")[:6]:
			bi = T(b)
			if bi >= 0 and city.hasBuilding(bi):
				st.append("%s active=%s" % (b.replace("BUILDING_", ""), city.isActiveBuilding(bi)))
		tot = 0
		for b in lst(d, "bld"):
			if T(b) >= 0:
				tot += pl.getBuildingCount(T(b))
		out.append("in %s: %s; empire count %d (needs %s)" % (city.getName(), st or "none of the list", tot, d.get("nbld", "1")))
	if num(d, "minpop"):
		out.append("pop %d / total %d (needs %d)" % (city.getPopulation(), pl.getTotalPopulation(), num(d, "minpop")))
	if num(d, "angry"):
		out.append("happy margin %d (needs %d)" % (city.happyLevel() - city.unhappyLevel(0), -num(d, "angry")))
	if num(d, "unhealthy"):
		out.append("health margin %d (needs %d)" % (city.goodHealth() - city.badHealth(False), -num(d, "unhealthy")))
	if num(d, "nrel"):
		out.append("religions in city %d" % city.getReligionCount())
	if num(d, "plots"):
		MAP = GC.getMap()
		n = 0
		nu = 0
		for i in xrange(MAP.numPlots()):
			p = MAP.plotByIndex(i)
			if lst(d, "terr") and GC.getTerrainInfo(p.getTerrainType()).getType() not in lst(d, "terr"):
				continue
			if lst(d, "feat") and (p.getFeatureType() < 0 or GC.getFeatureInfo(p.getFeatureType()).getType() not in lst(d, "feat")):
				continue
			if d.get("plottype", "") and int(p.getPlotType()) != int(d["plottype"]):
				continue
			if d.get("ownplot") == "1" and p.getOwner() != iP:
				continue
			n += 1
			for k in xrange(p.getNumUnits()):
				u = p.getUnit(k)
				if u.getOwner() == iP and u.getUnitType() in [T(x) for x in lst(d, "units")]:
					nu += 1
		out.append("matching plots %d, with our listed units %d" % (n, nu))
	return "; ".join(out) or "no condition the test knows is unmet"


def logStep(ch, j, iTurn, who):
	q, t = ch["steps"][j]
	if t is None or ch["set"].get("logged%d" % j):
		return
	evs = lst(ST["TRIG"][t][1], "events")
	took = [short(e) for e in evs if occurred(who, e)]
	blds = cityBuildings(who, eventBuildings(evs))
	extra = ""
	if ch["race"]:
		left = [iP for iP in others(who) if occurred(iP, q)]
		extra = "; quest still open in %d other players' logs" % len(left)
		if who != ST["me"]:
			extra += "; our own quest still open: %s" % occurred(ST["me"], q)
	log("R5 %s: turn %d step %d %s DONE -> chose %s; quest %s cleared %s; buildings of its choices in the winner's cities: %s%s" % (
		short(ch["open"]), iTurn, j + 1, short(t), took or "?", short(q), not occurred(who, q), blds or "-", extra))
	ch["set"]["logged%d" % j] = 1


def check(ch, iTurn):
	who = ch.get("who", ST["me"])
	steps = ch["steps"]
	name = short(ch["open"])
	pos = ch["pos"]
	if ch["done"]:
		return
	# which quest of the chain is open for the player now (cleared quests are gone, so at most one)
	cur = -1
	for j in xrange(len(steps)):
		if occurred(who, steps[j][0]):
			cur = j
	if pos == -1 and cur == -1:
		# no quest open: either the chain has not opened yet, or it opened and finished within one turn (the choices'
		# events stay "occurred" for two turns, so look for them)
		last = -1
		for j in xrange(len(steps)):
			t = steps[j][1]
			if t is not None and [e for e in lst(ST["TRIG"][t][1], "events") if occurred(who, e)]:
				last = j
		if last == len(steps) - 1:
			log("R5 %s: turn %d opened and finished within one turn" % (name, iTurn))
			for j in xrange(len(steps)):
				logStep(ch, j, iTurn, who)
			ch["done"] = 1
			ch["pos"] = len(steps)
			log("R5 %s: COMPLETE (turn %d)" % (name, iTurn))
			return
		ch["waited"] = ch.get("waited", 0) + 1
		if ch["waited"] == 3:
			log("R5 %s: OPENING NEVER FIRED (turn %d)" % (name, iTurn))
		return
	if pos == -1:
		extra = ""
		if ch["race"]:
			seen = [iP for iP in others(ST["me"]) if occurred(iP, steps[0][0])]
			extra = "; %d of %d other players have joined it too" % (len(seen), len(others(ST["me"])))
		log("R5 %s: turn %d quest %s OPEN for player %d%s" % (name, iTurn, short(steps[0][0]), who, extra))
	if cur == -1:
		# every quest of the chain is gone: the steps from the last open one to the end were completed
		for j in xrange(max(pos, 0), len(steps)):
			logStep(ch, j, iTurn, who)
		ch["done"] = 1
		ch["pos"] = len(steps)
		log("R5 %s: COMPLETE (turn %d)" % (name, iTurn))
		return
	for j in xrange(max(pos, 0), cur):
		logStep(ch, j, iTurn, who)
	ch["pos"] = cur
	q, t = steps[cur]
	if t is None:
		return
	if ch["set"].get(cur):
		ch["set"][cur] = ch["set"][cur] + 1
		if ch["set"][cur] == 4:
			log("R5 %s: STUCK at step %d %s for 3 turns after its set-up; %s" % (name, cur + 1, short(t), diag(who, t, ST["TRIG"][t][1])))
		return
	era, d = ST["TRIG"][t]
	try:
		desc = setup(who, t, d)
	except:
		fail("setup " + t)
		desc = "SET-UP FAILED"
	ch["set"][cur] = 1
	log("R5 %s: turn %d set up step %d %s for player %d: %s" % (name, iTurn, cur + 1, short(t), who, desc))


# ---------------------------------------------------------------- entry points

def onStart():
	GAME = GC.getGame()
	iPlayer = GAME.getActivePlayer()
	ST["me"] = iPlayer
	pl = GC.getPlayer(iPlayer)
	team = GC.getTeam(pl.getTeam())
	try:
		log("R5 game option NO_EVENTS: %s" % GAME.isOption(GameOptionTypes.GAMEOPTION_NO_EVENTS))
	except:
		log("R5 game option NO_EVENTS: unknown")
	rows = readLists()
	TRIG, EV, chains = buildChains(rows)
	ST["TRIG"], ST["EV"], ST["chains"] = TRIG, EV, chains
	ST["REQ"] = {}
	for kind, ty, era, d in rows:
		if kind == "R":
			ST["REQ"][ty] = d
	log("R5 lists: %d triggers, %d events, %d chains (%d races, %d sagas)" % (len(TRIG), len(EV), len(chains),
		len([c for c in chains if c["race"]]), len([c for c in chains if not c["race"]])))
	for ch in chains:
		log("R5 chain %s: %s" % (short(ch["open"]), " > ".join(["%s/%s" % (short(q), t and short(t) or "?") for q, t in ch["steps"]])))
	p = earthPlot([])
	c = newCity(pl, iPlayer, p, 30)
	ST["cap%d" % iPlayer] = c.getID()
	p2 = earthPlot(ST["avoid"])
	if p2 is not None:
		ST["second%d" % iPlayer] = newCity(pl, iPlayer, p2, 15).getID()
	q = spacePlot("TERRAIN_CISLUNAR_SPACE", ST["avoid"])
	if q is not None:
		o = newCity(pl, iPlayer, q, 60)
		if T("BUILDING_SPACE_COLONY_CISLUNAR") >= 0:
			o.changeHasBuilding(T("BUILDING_SPACE_COLONY_CISLUNAR"), True)
		ST["orb%d" % iPlayer] = o.getID()
		q2 = spacePlot("TERRAIN_INNER_SOLAR_SYSTEM", ST["avoid"])
		if q2 is not None:
			dsc = newCity(pl, iPlayer, q2, 60)
			if T("BUILDING_SPACE_COLONY_DEEP_SPACE") >= 0:
				dsc.changeHasBuilding(T("BUILDING_SPACE_COLONY_DEEP_SPACE"), True)
			ST["deep%d" % iPlayer] = dsc.getID()
	log("R5 cities: %s" % ", ".join(["%s=%s" % (k, v) for k, v in ST.items() if k[:3] in ("cap", "sec", "orb", "dee")]))
	# contacts, and a city for one other civilization (the loser test)
	loser = None
	for iP in others(iPlayer):
		team.meet(GC.getPlayer(iP).getTeam(), False)
		if loser is None:
			loser = iP
	races = [ch for ch in chains if ch["race"]]
	if loser is not None and races:
		lp = GC.getPlayer(loser)
		pp = earthPlot(ST["avoid"])
		if pp is not None:
			lc = newCity(lp, loser, pp, 30)
			ST["cap%d" % loser] = lc.getID()
			races.sort(lambda a, b: cmp(a["era"], b["era"]))
			races[0]["who"] = loser
			# the other civilization must know the opening technology itself to join the race
			try:
				desc = setup(loser, races[0]["open"], TRIG[races[0]["open"]][1])
			except:
				fail("setup loser opener")
				desc = "SET-UP FAILED"
			log("R5 loser test: race %s is set up for player %d (city %s): %s" % (short(races[0]["open"]), loser, lc.getName(), desc))
	# the opening conditions of every chain (techs, and for the Sol-map races a colony of the right kind): the races
	# open for everybody when the first civilization meets them
	for ch in chains:
		era, d = TRIG[ch["open"]]
		try:
			desc = setup(iPlayer, ch["open"], d)
		except:
			fail("setup opener " + ch["open"])
			desc = "SET-UP FAILED"
		log("R5 opener %s: %s" % (short(ch["open"]), desc))
	ST["turn0"] = GAME.getGameTurn()


def onTurn(iTurn):
	if not ST.has_key("chains"):
		return
	for ch in ST["chains"]:
		try:
			check(ch, iTurn)
		except:
			fail("check " + ch["open"])
	left = [ch for ch in ST["chains"] if not ch["done"]]
	if not left and not ST.get("summary"):
		summary(iTurn)
	elif iTurn - ST["turn0"] >= int(cfg.get("scn_r5_turns", "14")) and not ST.get("summary"):
		summary(iTurn)


def summary(iTurn):
	ST["summary"] = 1
	ok = 0
	for ch in ST["chains"]:
		n = len(ch["steps"])
		got = len([1 for k in ch["set"].keys() if str(k).startswith("logged")])
		if ch["done"]:
			ok += 1
		log("R5 SUMMARY %s (%s, player %d): %d of %d steps done%s" % (short(ch["open"]), ch["race"] and "race" or "saga",
			ch.get("who", ST["me"]), got, n, ch["done"] and ", complete" or ", NOT COMPLETE"))
	log("R5 SUMMARY all: %d of %d chains complete at turn %d" % (ok, len(ST["chains"]), iTurn))
	# quests of this round still open in any player's log, and every event-only building of the round now standing
	for iP in [ST["me"]] + others(ST["me"]):
		open_ = [short(e) for e, d in ST["EV"].items() if d.get("quest") == "1" and occurred(iP, e)]
		if open_:
			log("R5 SUMMARY player %d still has open quests: %s" % (iP, ", ".join(open_)))
	blds = []
	for kind, ty, era, d in readLists():
		if kind == "B":
			blds.append(ty)
	for iP in [ST["me"]] + others(ST["me"]):
		got = cityBuildings(iP, blds)
		if got:
			log("R5 SUMMARY player %d holds %d round-5 buildings: %s" % (iP, len(got), ", ".join(got)))
