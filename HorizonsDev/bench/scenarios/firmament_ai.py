# Scenario for the bench hook (Python 2.4): round 9 "Firmament" - Stage 5 of content\r9\BENCH_BRIEF_R9.md: an AI game.
# bench.py run, new game, all AI (C2C_Sol Standard, a Nanotech start).  Results: bench\FIRMAMENT_TESTS.md.
# At the start every AI civilization gets one cislunar habitat (colony core, 20 citizens) so that orbital cities exist
# from turn 0 - the same in the round-8 baseline game (scn_base=1).  Every scn_every turns, per civilization: cities /
# orbital cities, live late (Nanotech+) buildings standing in orbital cities; with round 9 also: round-9 buildings
# whose technology the civilization knows, buildable in its orbital cities (canConstruct), built, in production,
# charters; the cheapest buildable one against the city's production (turns); what the orbital cities build instead;
# BR resources inside the civilization's borders and BR improvements on the map.  After scn_turns: "R9 AI DONE".
# Lines "R9 AI ..." (information) / "R9 OK" / "R9 FAIL"; table ai_marks.tsv.
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
_D = os.path.dirname(cfg["scenario"])
execfile(os.path.join(_D, "firmament_lib.py"), globals())
AI = {"t0": None, "turns": cfgInt("scn_turns", 100), "every": cfgInt("scn_every", 10), "base": cfg.get("scn_base", "0") == "1", "done": 0, "rows": [],
	"seen": 0}
CAT = {}


def readLists():
	rows = []
	for line in open(cfg.get("scn_lists", os.path.join(_D, "r9_lists.tsv")), "r").readlines():
		p = line.rstrip("\r\n").split("\t")
		if len(p) < 3:
			continue
		d = {}
		if len(p) > 3:
			for kv in p[3].split(";"):
				if kv.find("=") > 0:
					k, v = kv.split("=", 1)
					d[k] = v
		rows.append((p[0], p[1], p[2], d))
	for r in rows:
		if r[0] == "M":
			CAT[r[1]] = [x for x in r[3].get("cats", "").split(",") if x]
	AI["lists"] = rows
	if not AI["base"]:
		AI["r9"] = dict([(T(r[1]), r[2]) for r in rows if r[0] == "B" and T(r[1]) >= 0])
		AI["br"] = [T(r[1]) for r in rows if r[0] == "R9R" and r[2] == "BR"]
		AI["brimp"] = dict([(T(r[1]), 1) for r in rows if r[0] == "R9I"])


def cats(p):
	return CAT.get(GC.getTerrainInfo(p.getTerrainType()).getType(), [])


def isOrbital(c):
	cs = cats(c.plot())
	return "MAPCATEGORY_CISLUNAR" in cs or ("MAPCATEGORY_SOLAR_SYSTEM" in cs and len(cs) == 1)


def players():
	return [i for i in xrange(GC.getMAX_PC_PLAYERS()) if GC.getPlayer(i).isAlive() and not GC.getPlayer(i).isNPC()]


def boost():
	MAP = GC.getMap()
	ti = T("TERRAIN_CISLUNAR_SPACE")
	taken = []
	for i in xrange(GC.getMAX_PLAYERS()):
		for c in GC.getPlayer(i).cities():
			taken.append((c.getX(), c.getY()))
	core = T("BUILDING_SPACE_COLONY_CISLUNAR")
	got = []
	for iP in players():
		for k in xrange(MAP.numPlots()):
			p = MAP.plotByIndex(k)
			if p.getTerrainType() != ti or p.isCity() or p.getOwner() != -1 or p.getFeatureType() >= 0:
				continue
			if [1 for (x, y) in taken if max(abs(x - p.getX()), abs(y - p.getY())) < 5]:
				continue
			c = GC.getPlayer(iP).initCity(p.getX(), p.getY())
			c.setPopulation(12)
			c.setCulture(iP, 50000, True)
			if core >= 0:
				c.changeHasBuilding(core, True)
			taken.append((p.getX(), p.getY()))
			got.append("%d %s (%d,%d)" % (iP, asc(c.getName()), p.getX(), p.getY()))
			break
	note("AI", "boost: one cislunar habitat of 12 citizens with its colony core for each civilization: %s" % ", ".join(got))


def lateLive(i):
	if not AI["base"] and AI["r9"].has_key(i):
		return False
	t = GC.getBuildingInfo(i).getPrereqAndTech()
	return t >= 0 and GC.getTechInfo(t).getEra() >= AI["eNano"]


def mark(tag):
	MAP = GC.getMap()
	lines = []
	for iP in players():
		pl = GC.getPlayer(iP)
		team = GC.getTeam(pl.getTeam())
		orb = [c for c in pl.cities() if isOrbital(c)]
		nLate = 0
		for c in orb:
			for i in xrange(GC.getNumBuildingInfos()):
				if c.hasBuilding(i) and lateLive(i):
					nLate += 1
		row = {"turn": tag, "player": iP, "civ": civName(pl), "era": pl.getCurrentEra(), "cities": pl.getNumCities(), "orbital": len(orb),
			"orbpop": sum([c.getPopulation() for c in orb]), "late_live_in_orbital": nLate,
			"late_live_buildable_in_orbital": sum([lateBuildable(c, pl) for c in orb]), "orbprod": sum([c.getYieldRate(1) for c in orb])}
		if not AI["base"]:
			known = [i for i in AI["r9"].keys() if GC.getBuildingInfo(i).getPrereqAndTech() >= 0 and team.isHasTech(GC.getBuildingInfo(i).getPrereqAndTech())]
			can = 0
			built = 0
			charters = 0
			queued = 0
			cheapest = None
			for c in orb:
				prod = max(1, c.getYieldRate(1))
				for i in known:
					if c.hasBuilding(i):
						built += 1
						if AI["r9"][i] == "BG":
							charters += 1
					elif c.canConstruct(i, True, False, False):
						can += 1
						cost = pl.getBuildingProductionNeeded(i)
						t_ = cost / prod
						if cheapest is None or t_ < cheapest[0]:
							cheapest = (t_, GC.getBuildingInfo(i).getType().replace("BUILDING_HZ_", ""), cost, prod, asc(c.getName()))
				for k in xrange(c.getOrderQueueLength()):
					o = c.getOrderFromQueue(k)
					if o.eOrderType == OrderTypes.ORDER_CONSTRUCT and AI["r9"].has_key(o.iData1):
						queued += 1
			brIn = 0
			for b in AI["br"]:
				pass
			row.update({"r9_tech_known": len(known), "r9_buildable": can, "r9_built": built, "charters": charters, "r9_queued": queued,
				"cheapest": cheapest and "%s %d hammers / %d a turn = %d turns in %s" % (cheapest[1], cheapest[2], cheapest[3], cheapest[0], cheapest[4]) or "-",
				"orbital_build": ", ".join(["%s: %s" % (asc(c.getName()), asc(c.getProductionName())) for c in orb][:4])})
		lines.append(row)
		AI["rows"].append(row)
	if not AI["base"]:
		nBR = 0
		nImp = 0
		owned = 0
		brs = dict([(b, 1) for b in AI["br"]])
		for k in xrange(MAP.numPlots()):
			p = MAP.plotByIndex(k)
			b = p.getBonusType(-1)
			if brs.has_key(b):
				nBR += 1
				if p.getOwner() >= 0:
					owned += 1
				if AI["brimp"].has_key(p.getImprovementType()):
					nImp += 1
		note("AI", "%s: BR copies %d, inside somebody's borders %d, with their BR improvement %d" % (tag, nBR, owned, nImp))
	for r in lines:
		note("AI", "%s: %s" % (tag, "; ".join(["%s=%s" % (k, r[k]) for k in sorted(r.keys()) if k not in ("turn",)])))


def writeTable():
	if not AI["rows"]:
		return
	keys = sorted(AI["rows"][0].keys())
	lines = ["\t".join(keys)]
	for r in AI["rows"]:
		lines.append("\t".join([str(r.get(k, "")) for k in keys]))
	wfile("ai_marks.tsv", lines)


def _built(argsList):
	try:
		c, b = argsList[0], int(argsList[1])
		r9 = AI.get("r9", {})
		if r9.has_key(b):
			pl = GC.getPlayer(c.getOwner())
			AI.setdefault("built", []).append((GC.getGame().getGameTurn(), c.getOwner(), GC.getEraInfo(pl.getCurrentEra()).getType().replace("C2C_ERA_", ""),
				GC.getBuildingInfo(b).getType().replace("BUILDING_HZ_", ""), r9[b], isOrbital(c)))
	except:
		pass


def lateBuildable(c, pl):
	"""live Nanotech+ buildings the city could start now (canConstruct), and the cheapest in turns"""
	n = 0
	for i in xrange(GC.getNumBuildingInfos()):
		if not c.hasBuilding(i) and lateLive(i) and c.canConstruct(i, True, False, False):
			n += 1
	return n


def onStart():
	GAME = GC.getGame()
	AI["t0"] = GAME.getGameTurn()
	AI["eNano"] = T("C2C_ERA_NANOTECH")
	readLists()
	log("R9 AI start: turn %d, map %s (%s), era %s, baseline %s, players %s" % (AI["t0"], GC.getMap().getMapScriptName(),
		GC.getWorldInfo(GC.getMap().getWorldSize()).getType(), GC.getEraInfo(GAME.getStartEra()).getType(), AI["base"],
		[(i, civName(GC.getPlayer(i))) for i in players()]))
	if not AI["base"]:
		import CvEventInterface
		CvEventInterface.getEventManager().addEventHandler("buildingBuilt", _built)


def onTurn(iTurn):
	if AI["done"] or AI["t0"] is None:
		return
	AI["seen"] += 1
	n = AI["seen"]
	if n == 1:
		# run r9s5_r9 (11:28): a habitat given in onStart became each civilization's FIRST city, and the AIs' settlers
		# then founded nothing on Earth - the habitats are given after the AIs have founded their capitals
		run("AI", boost)
		run("AI", mark, "t+1 (habitats given)")
		return
	if n % AI["every"] == 0:
		run("AI", mark, "t+%d" % n)
		run("AI", writeTable)
	if n >= AI["turns"]:
		AI["done"] = 1
		if not AI["base"]:
			b = AI.get("built", [])
			note("AI", "round-9 buildings completed in the game: %d %s" % (len(b), b[:60]))
		run("LOG", pyErrCheck, "LOG")
		summary()
		log("R9 AI DONE")
		finish("firmament_ai done")
