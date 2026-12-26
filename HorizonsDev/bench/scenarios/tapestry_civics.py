# Scenario for the bench hook (Python 2.4, runs inside the game): HOW THE AI VALUES THE NEW CIVICS of round 7 "Tapestry"
# in GROWN empires (Stage 2, step 6).  Commands and results: bench\TAPESTRY_TESTS.md.
#   For three AI leaders three empires each are set up - 2, 10 and 30 cities - and taken through three eras (every
#   technology up to the end of the Classical, the Renaissance and the Information era).  At each era every city gets
#   a land unit of that era (the engine's draft term otherwise adds about 1,100 points to every Military civic), then
#   CvPlayerAI::AI_civicValue is read for every civic the empire could adopt, category by category:
#       civic_values.tsv   leader, cities, era, category, civic, new, value, held, tech column
#   (the table for the coordinator and the findings are made offline: tapestry_offline.py civicvalues <run>).
#   ONE ERA PER GAME TURN: the engine caches AI_civicValue per player until the start of the player's next turn
#   (AI_doTurnPre), so an era's technologies and units are given at the start of a game turn and its values are read
#   at the start of the next one; a revolution timer keeps the empires from changing civics until the last era is read.
#   After the last era the AIs play scn_turns turns (default 4): which civics their first revolutions take.
# ctl keys: scn_leaders (three LEADER_* types, default below), scn_sizes (2,10,30), scn_eras (three C2C_ERA_* types),
# scn_turns (4), scn_pop (city size, default 8)
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "tapestry_lib.py"), globals())
CV = {"done": 0, "players": [], "lines": [], "taken": [], "civ": {}, "changes": {}, "turns": 0, "step": 0, "eras": [], "given": {}, "release": -1, "givenTurn": 0}
ERAS = cfg.get("scn_eras", "C2C_ERA_CLASSICAL,C2C_ERA_RENAISSANCE,C2C_ERA_INFORMATION").split(",")
SIZES = [int(x) for x in cfg.get("scn_sizes", "2,10,30").split(",")]


def leaders():
	"""three (civilization, leader) pairs: the ones asked for, else three ordinary civilizations nobody plays, each
	with its first leader - as different from each other as the flavours of their leaders allow"""
	want_ = [s for s in cfg.get("scn_leaders", "").split(",") if s]
	out = []
	used = {}
	for i in xrange(GC.getMAX_PLAYERS()):
		p = GC.getPlayer(i)
		if p.isAlive():
			used[p.getLeaderType()] = 1
	for s in want_:
		l = T(s)
		if l < 0:
			continue
		for c in xrange(GC.getNumCivilizationInfos()):
			if GC.getCivilizationInfo(c).isLeaders(l):
				out.append((c, l))
				break
	if len(out) >= 3:
		return out[:3]
	# else: the first unused leader of each of these civilizations (four of them played stage 1's AI games), until
	# three are found
	for cname_ in cfg.get("scn_civs", "CIVILIZATION_ROME,CIVILIZATION_KOREA,CIVILIZATION_HZ_KONGO,CIVILIZATION_HITTITES,CIVILIZATION_SCANDINAVIA,"
			"CIVILIZATION_EGYPT,CIVILIZATION_CHINA,CIVILIZATION_GREECE").split(","):
		c = T(cname_)
		if c < 0 or [1 for x in out if x[0] == c]:
			continue
		info = GC.getCivilizationInfo(c)
		for l in xrange(GC.getNumLeaderHeadInfos()):
			if not used.has_key(l) and info.isLeaders(l) and not [1 for x in out if x[1] == l]:
				out.append((c, l))
				break
		if len(out) >= 3:
			break
	return out[:3]


def freeSlot():
	for i in xrange(GC.getMAX_PC_PLAYERS()):
		p = GC.getPlayer(i)
		if not p.isEverAlive() and not p.isAlive():
			return i
	return -1


def earthPlots():
	"""every unowned flat land plot of an ordinary Earth terrain, in map order"""
	MAP = GC.getMap()
	good = ("TERRAIN_GRASSLAND", "TERRAIN_PLAINS", "TERRAIN_LUSH", "TERRAIN_SCRUB", "TERRAIN_DESERT", "TERRAIN_TAIGA", "TERRAIN_TUNDRA", "TERRAIN_MUDDY",
		"TERRAIN_ROCKY", "TERRAIN_BARREN", "TERRAIN_MARSH", "TERRAIN_DUNES", "TERRAIN_SALT_FLATS", "TERRAIN_PERMAFROST")
	out = []
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if p.isWater() or p.isCity() or p.isPeak() or p.isImpassable() or p.getOwner() != -1:
			continue
		if GC.getTerrainInfo(p.getTerrainType()).getType() not in good:
			continue
		out.append((p.getX(), p.getY()))
	return out


def siteFor(spots, gap):
	for xy in spots:
		far = True
		for a in CV["taken"]:
			if dist(a, xy) < gap:
				far = False
				break
		if far:
			return xy
	return None


def setup():
	GAME = GC.getGame()
	pairs = leaders()
	if len(pairs) < 3:
		bad("setup", "fewer than three leaders found: %s" % pairs)
	CV["taken"] = startCities()
	spots = earthPlots()
	pop = cfgInt("scn_pop", 8)
	for c, l in pairs:
		for n in SIZES:
			slot = freeSlot()
			if slot < 0:
				bad("setup", "no free player slot")
				return
			GAME.addPlayer(slot, l, c, False)
			pl = GC.getPlayer(slot)
			pl.setAlive(True, False)
			made = 0
			for k in xrange(n):
				xy = siteFor(spots, 3) or siteFor(spots, 2)
				if xy is None:
					break
				city = newCity(pl, slot, xy[0], xy[1], pop, k == 0)
				CV["taken"].append(xy)
				made += 1
			CV["players"].append((slot, l, c, n, made))
			li = GC.getLeaderHeadInfo(l)
			note("setup", "player %d: %s of %s with %d cities (asked %d), population %d each; the leader's flavours %s" % (slot, li.getType(),
				GC.getCivilizationInfo(c).getType(), made, n, pop, [li.getFlavorValue(f) for f in xrange(GC.getNumFlavorTypes())]))
	check("setup", len(CV["players"]) == len(pairs) * len(SIZES) and not [1 for p in CV["players"] if p[3] != p[4]], "%d test empires stand (%d leaders x "
		"%s cities); %d Earth plots were free" % (len(CV["players"]), len(pairs), SIZES, len(spots)))


def grantEra(iP, iEra):
	team = GC.getTeam(GC.getPlayer(iP).getTeam())
	iCap = T("TECH_KARDASHEV_ASCENSION")
	n = 0
	for i in xrange(GC.getNumTechInfos()):
		info = GC.getTechInfo(i)
		if i != iCap and not info.isDisable() and info.getEra() <= iEra and not team.isHasTech(i):
			team.setHasTech(i, True, iP, False, False)
			n += 1
	return n


def eraUnit(iP):
	"""the strongest land fighting unit whose technology the player knows and which is not obsolete for it"""
	team = GC.getTeam(GC.getPlayer(iP).getTeam())
	best = -1
	bestV = 0
	for u in xrange(GC.getNumUnitInfos()):
		info = GC.getUnitInfo(u)
		if info.getDomainType() != DomainTypes.DOMAIN_LAND or info.getCombat() <= 0 or info.getProductionCost() <= 0:
			continue
		t = info.getPrereqAndTech()
		if t < 0 or not team.isHasTech(t):
			continue
		o = info.getObsoleteTech()
		if o >= 0 and team.isHasTech(o):
			continue
		if info.isFound() or info.getType().find("ANIMAL") >= 0 or info.getType().find("SUBDUED") >= 0:
			continue
		ai = info.getDefaultUnitAIType()
		if ai not in (int(UnitAITypes.UNITAI_ATTACK), int(UnitAITypes.UNITAI_CITY_DEFENSE), int(UnitAITypes.UNITAI_COUNTER),
				int(UnitAITypes.UNITAI_ATTACK_CITY), int(UnitAITypes.UNITAI_RESERVE)):
			continue
		if info.getMaxGlobalInstances() > 0 or info.getMaxPlayerInstances() > 0:
			continue
		v = info.getCombat() * 1000 + GC.getTechInfo(t).getGridX()
		if v > bestV:
			bestV = v
			best = u
	return best


def giveEra(iEra, eraName):
	"""the technologies of the era and one land unit of the era per city, for every test empire"""
	for slot, l, c, n, made in CV["players"]:
		pl = GC.getPlayer(slot)
		got = grantEra(slot, iEra)
		u = eraUnit(slot)
		nU = 0
		if u >= 0:
			for city in pl.cities():
				pl.initUnit(u, city.getX(), city.getY(), UnitAITypes.UNITAI_CITY_DEFENSE, DirectionTypes.NO_DIRECTION)
				nU += 1
		uname = "none"
		if u >= 0:
			uname = GC.getUnitInfo(u).getType()
		CV["given"][slot] = (got, nU, uname)


def measure(iEra, eraName):
	"""the values of the era given ONE GAME TURN AGO (the engine's value cache was emptied at the start of the
	empire's turn in between)"""
	nO = GC.getNumCivicOptionInfos()
	for slot, l, c, n, made in CV["players"]:
		pl = GC.getPlayer(slot)
		got, nU, uname = CV["given"].get(slot, (0, 0, "none"))
		nVal = 0
		for o in xrange(nO):
			cur = pl.getCivics(o)
			for ci in xrange(GC.getNumCivicInfos()):
				info = GC.getCivicInfo(ci)
				if info.getCivicOptionType() != o or not pl.canDoCivics(ci):
					continue
				tx = -1
				if info.getTechPrereq() >= 0:
					tx = GC.getTechInfo(info.getTechPrereq()).getGridX()
				CV["lines"].append("%s\t%d\t%s\t%s\t%s\t%d\t%d\t%d\t%d" % (GC.getLeaderHeadInfo(l).getType(), made, eraName, otype(o), info.getType(),
					int(isNewCivic(ci)), pl.AI_civicValue(ci), int(cur == ci), tx))
				nVal += 1
		note("CV", "%s: player %d (%s, %d cities, in anarchy %s, revolution timer %d): %d technologies given a turn ago (now %d), %d x %s put into "
			"the cities, %d civic values read" % (eraName, slot, GC.getLeaderHeadInfo(l).getType(), pl.getNumCities(), pl.isAnarchy(),
			pl.getRevolutionTimer(), got, techCounts(pl.getTeam())[0], nU, uname, nVal))


def onStart():
	GAME = GC.getGame()
	CV["t0"] = GAME.getGameTurn()
	CV["turns"] = cfgInt("scn_turns", 4)
	log("R7 CIVICS start: game turn %d, map %s (%s), %d civics in %d categories; eras %s; empire sizes %s" % (CV["t0"], GC.getMap().getMapScriptName(),
		GC.getWorldInfo(GC.getMap().getWorldSize()).getType(), GC.getNumCivicInfos(), GC.getNumCivicOptionInfos(), ERAS, SIZES))
	if not GAME.isOption(GameOptionTypes.GAMEOPTION_NO_VASSAL_STATES):
		GAME.setOption(GameOptionTypes.GAMEOPTION_NO_VASSAL_STATES, True)
	run("setup", setup)
	CV["lines"].append("leader\tcities\tera\toption\tcivic\tnew\tvalue\theld\ttech_x")
	CV["eras"] = []
	for e in ERAS:
		if T(e) < 0:
			bad("CV", "era %s is not in the game" % e)
		else:
			CV["eras"].append(e)
	CV["step"] = 0
	CV["given"] = {}
	CV["release"] = -1
	# no revolution while the eras are measured (CvPlayer::canRevolution is false while the timer runs)
	for slot, l, c, n, made in CV["players"]:
		GC.getPlayer(slot).changeRevolutionTimer(60)
	CV["givenTurn"] = CV["t0"]
	if CV["eras"]:
		run("CV", giveEra, T(CV["eras"][0]), CV["eras"][0])
	for slot, l, c, n, made in CV["players"]:
		CV["civ"][slot] = civicsOf(GC.getPlayer(slot))


def onTurn(iTurn):
	if CV["done"] or not CV.has_key("t0"):
		return
	if CV["step"] < len(CV["eras"]):
		# the era given at the start of the last game turn is read now, then the next one is given
		if iTurn <= CV["givenTurn"]:
			return		# the first call comes before any empire has played: the first era, too, waits one full turn
		e = CV["eras"][CV["step"]]
		moved = [slot for slot, l, c, n, made in CV["players"] if civicsOf(GC.getPlayer(slot)) != CV["civ"].get(slot)]
		check("CV", not moved, "%s: no test empire changed a civic while the eras are measured %s" % (e, moved))
		run("CV", measure, T(e), e)
		CV["step"] += 1
		if CV["step"] < len(CV["eras"]):
			e = CV["eras"][CV["step"]]
			run("CV", giveEra, T(e), e)
			CV["givenTurn"] = iTurn
		else:
			wfile("civic_values.tsv", CV["lines"])
			check("CV", len(CV["lines"]) > 1000, "%d civic values written to civic_values.tsv (%d empires x %d eras, one era per game turn)" % (
				len(CV["lines"]) - 1, len(CV["players"]), len(CV["eras"])))
			for slot, l, c, n, made in CV["players"]:
				pl = GC.getPlayer(slot)
				pl.changeRevolutionTimer(-pl.getRevolutionTimer())
				CV["civ"][slot] = civicsOf(pl)
			CV["release"] = iTurn
			log("R7 CV the revolution timers are off from game turn %d on" % iTurn)
		return
	k = iTurn - CV["release"]
	for slot, l, c, n, made in CV["players"]:
		pl = GC.getPlayer(slot)
		cur = civicsOf(pl)
		old = CV["civ"].get(slot)
		if old is not None:
			ch = []
			for o in xrange(len(cur)):
				if cur[o] != old[o]:
					tag = ""
					if isNewCivic(cur[o]):
						tag = " [new]"
					ch.append("%s: %s -> %s%s" % (oshort(o), cshort(old[o]), cshort(cur[o]), tag))
			if ch:
				CV["changes"].setdefault(slot, []).append((iTurn, ch))
				log("R7 CV turn %d player %d (%s, %d cities) changes %d civics, anarchy %d turns: %s" % (iTurn, slot, GC.getLeaderHeadInfo(l).getType(), made,
					len(ch), pl.getAnarchyTurns(), "; ".join(ch)))
		CV["civ"][slot] = cur
	if k >= CV["turns"]:
		CV["done"] = 1
		for slot, l, c, n, made in CV["players"]:
			pl = GC.getPlayer(slot)
			held = [cshort(ci) for ci in civicsOf(pl) if isNewCivic(ci) and GC.getCivicInfo(ci).getTechPrereq() >= 0]
			note("CV", "after %d turns player %d (%s, %d cities): %d revolutions; new civics held: %s" % (k, slot, GC.getLeaderHeadInfo(l).getType(), made,
				len(CV["changes"].get(slot, [])), held or "none"))
		run("LOG", pyErrCheck, "LOG")
		summary()
		finish("tapestry_civics done")
