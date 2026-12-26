# Scenario for the bench hook (Python 2.4, tabs): round 14 T10 - WHY the AI rarely builds round-14 buildings
# (r14-bench, 2026-12-06; paper content/r14/BENCH_R14.md). Installed game (round 14 live), the player's save copy, every
# seat AI. Lines "R14D". Method = round 9's Stage 5 (firmament_aidiag.py): the engine's city-AI log for one turn.
#   onStart  recalculateModifiers(); every civilization granted every enabled technology of era <= 7 (= T6's start);
#            measured cities: player 0's ctl:scn_big largest cities + the capitals of the three largest AI civilizations;
#            diag_candidates.tsv = every building each measured city can build (canConstruct bContinue=True, bypasses
#            the cache), its group (r14 / pack = other BUILDING_HZ_ / core), era of its tech, cost, turns, production;
#            the measured cities' queues are emptied and the city-AI log (BBAI.log) is switched on (level 3, in memory)
#   next turn: log off; what each measured city chose (queue)
#   30 turns: per turn the measured cities' production head; buildings completed in them; at the end every city of
#            every civilization: buildings gained since the start, by group (world_gain.tsv)
# ctl:scn_ref=<ref folder with r14_buildings.tsv>  ctl:scn_turns=30  ctl:scn_big=5
from CvPythonExtensions import *
import os
import time
GC = CyGlobalContext()
ST = {"t0": None, "on": 0, "cities": [], "grp": {}, "batch": {}, "era": {}, "start": {}, "hist": [], "done": 0, "have": {}}


def note(s):
	log("R14D " + s)


def asc(s):
	try:
		if isinstance(s, unicode):
			return s.encode("ascii", "replace")
		return str(s)
	except:
		return "?"


def wfile(name, lines):
	f = open(os.path.join(outdir, name), "w")
	f.write("\n".join(lines) + "\n")
	f.close()


def civs():
	return [p for p in xrange(GC.getMAX_PC_PLAYERS()) if GC.getPlayer(p).isAlive() and not GC.getPlayer(p).isNPC()]


def setCityLog(v):
	import BugOptions
	o = BugOptions.getOption("Autolog__LogLevelCityBBAI")
	f = getattr(o, "file", None)
	wasDirty = 1
	if f is not None:
		wasDirty = f.isDirty()
	o.setValue(v)
	if f is not None and not wasDirty:
		f.dirty = False
	GC.refreshOptionsBUG()
	note("city AI log level now %s (option reads %s; INI dirty before %s)" % (v, o.getValue(), wasDirty))


def prepare():
	r14 = {}
	p = os.path.join(cfg.get("scn_ref", ""), "r14_buildings.tsv")
	rows = open(p).read().replace("\r", "").split("\n")
	for r in rows[1:]:
		x = r.split("\t")
		if len(x) > 1:
			r14[x[0]] = x[1]
	for b in xrange(GC.getNumBuildingInfos()):
		ty = GC.getBuildingInfo(b).getType()
		if r14.has_key(ty):
			ST["grp"][b] = "r14"
			ST["batch"][b] = r14[ty]
		elif ty.startswith("BUILDING_HZ_"):
			ST["grp"][b] = "pack"
		else:
			ST["grp"][b] = "core"
		t = GC.getBuildingInfo(b).getPrereqAndTech()
		if t >= 0:
			ST["era"][b] = GC.getTechInfo(t).getEra()
		else:
			ST["era"][b] = -1


def grant(era):
	t0 = time.clock()
	want = [i for i in xrange(GC.getNumTechInfos()) if not GC.getTechInfo(i).isDisable() and GC.getTechInfo(i).getEra() <= era and GC.getTechInfo(i).getType() != "TECH_DUMMY"]
	done = {}
	n = 0
	for p in civs():
		tm = GC.getPlayer(p).getTeam()
		if done.has_key(tm):
			continue
		done[tm] = 1
		T = GC.getTeam(tm)
		for i in want:
			if not T.isHasTech(i):
				T.setHasTech(i, True, p, False, False)
				n += 1
	note("GRANT %d teams, era <= %d (%d technologies): %d grants in %.1f s" % (len(done), era, len(want), n, time.clock() - t0))


def arm(n):
	# T10c showed the granted civilizations' cities pushing city-defence units turn after turn (BBAI.log
	# "requests ... floating defender strength"), so their choice never reaches the building step: ctl:scn_def=N
	# gives every city of every civilization N units of the best city-defence unit it can train (UNITAI_CITY_DEFENSE)
	tot = 0
	kinds = {}
	for p in civs():
		pl = GC.getPlayer(p)
		c, it = pl.firstCity(False)
		while c:
			u = c.AI_bestUnitAI(UnitAITypes.UNITAI_CITY_DEFENSE)
			if u >= 0:
				for j in xrange(n):
					pl.initUnit(u, c.getX(), c.getY(), UnitAITypes.UNITAI_CITY_DEFENSE, DirectionTypes.DIRECTION_SOUTH)
					tot += 1
				ty = GC.getUnitInfo(u).getType()
				kinds[ty] = kinds.get(ty, 0) + 1
			c, it = pl.nextCity(it, False)
	note("ARMED %d units (%d per city): %s" % (tot, n, ", ".join(["%s x%d cities" % (k, v) for k, v in kinds.items()])))


def pickCities():
	pl = GC.getPlayer(0)
	cs = []
	c, it = pl.firstCity(False)
	while c:
		cs.append((c.getPopulation(), c.getID()))
		c, it = pl.nextCity(it, False)
	cs.sort()
	cs.reverse()
	out = [(0, i) for pop, i in cs[:int(cfg.get("scn_big", "5"))]]
	ai = []
	for p in civs():
		if p == 0:
			continue
		ai.append((GC.getPlayer(p).getTotalPopulation(), p))
	ai.sort()
	ai.reverse()
	for pop, p in ai[:3]:
		cap = GC.getPlayer(p).getCapitalCity()
		if cap:
			out.append((p, cap.getID()))
	ST["cities"] = out


def city(k):
	return GC.getPlayer(k[0]).getCity(k[1])


def snapshot(c):
	return [b for b in xrange(GC.getNumBuildingInfos()) if c.hasBuilding(b)]


def head(c):
	if c.getOrderQueueLength() <= 0:
		return "(empty)"
	o = c.getOrderFromQueue(0)
	if o.eOrderType == OrderTypes.ORDER_CONSTRUCT:
		b = o.iData1
		return "%s[%s]" % (GC.getBuildingInfo(b).getType(), ST["grp"].get(b, "?"))
	if o.eOrderType == OrderTypes.ORDER_TRAIN:
		# OrderData packs a unit order: the unit type is the low 16 bits of iData1 (CvStructs.h)
		u = o.iData1 & 0xFFFF
		try:
			return "unit " + GC.getUnitInfo(u).getType()
		except:
			return "unit #%d" % u
	return "order %d/%d" % (int(o.eOrderType), o.iData1)


def giveFirst():
	# ctl:scn_give=<tsv city \t building type>: T10f showed the measured cities choosing ONLY through the first call
	# "really easy production trumps everything" (AI_chooseBuilding(BUILDINGFOCUS_PRODUCTION, 2), CvCityAI.cpp 1649);
	# the buildings that scored above 0 there are given to the city first, so the log reaches the later focus calls
	p = cfg.get("scn_give", "")
	if not p:
		return
	want = {}
	for r in open(p).read().replace("\r", "").split("\n"):
		x = r.split("\t")
		if len(x) > 1:
			want.setdefault(x[0], {})[x[1]] = 1
	ix = {}
	for b in xrange(GC.getNumBuildingInfos()):
		ix[GC.getBuildingInfo(b).getType()] = b
	got = []
	for k in ST["cities"]:
		c = city(k)
		n = 0
		for ty in want.get(asc(c.getName()), {}).keys():
			b = ix.get(ty, -1)
			if b >= 0 and not c.hasBuilding(b):
				c.changeHasBuilding(b, True)
				n += 1
		got.append("%s %d" % (asc(c.getName()), n))
	note("GIVEN production-focus buildings: %s" % ", ".join(got))


def diagStart():
	giveFirst()
	lines =["player\tcity\tbuilding\tgroup\tbatch\tera\tcost\tturns\tproduction\tcan_cached\tdescription"]
	got = []
	for k in ST["cities"]:
		c = city(k)
		pl = GC.getPlayer(k[0])
		prod = c.getYieldRate(1)
		n = 0
		for i in xrange(GC.getNumBuildingInfos()):
			if c.hasBuilding(i) or not c.canConstruct(i, True, False, False):
				continue
			n += 1
			lines.append("%d\t%s\t%s\t%s\t%s\t%d\t%d\t%d\t%d\t%d\t%s" % (k[0], asc(c.getName()), GC.getBuildingInfo(i).getType(), ST["grp"][i],
				ST["batch"].get(i, "-"), ST["era"][i], pl.getBuildingProductionNeeded(i), c.getBuildingProductionTurnsLeft(i, 0), prod,
				c.canConstruct(i, False, False, False), asc(GC.getBuildingInfo(i).getDescription())))
		got.append("%d %s (pop %d, production %d, %d buildable, was building %s)" % (k[0], asc(c.getName()), c.getPopulation(), prod, n, head(c)))
		c.clearOrderQueue()
		ST["have"][k] = snapshot(c)
	wfile("diag_candidates.tsv", lines)
	# ctl:scn_clearall=1 (T12): every city of every civilization empties its queue too, so every city chooses (and is
	# logged) in the first logged turn
	if cfg.get("scn_clearall", "0") == "1":
		nq = 0
		for p in civs():
			pl = GC.getPlayer(p)
			c, it = pl.firstCity(False)
			while c:
				c.clearOrderQueue()
				nq += 1
				c, it = pl.nextCity(it, False)
		note("ALL queues emptied: %d cities" % nq)
	note("measured cities, queues emptied: %s" % "; ".join(got))
	setCityLog(3)
	ST["on"] = 1


def worldSnap():
	d = {}
	for p in civs():
		pl = GC.getPlayer(p)
		c, it = pl.firstCity(False)
		while c:
			d[(p, c.getID())] = snapshot(c)
			c, it = pl.nextCity(it, False)
	return d


def onStart():
	G = GC.getGame()
	ST["t0"] = G.getGameTurn()
	note("START turn %d" % ST["t0"])
	try:
		prepare()
		t = time.clock()
		G.recalculateModifiers()
		note("RECALC %.1f s" % (time.clock() - t))
		grant(7)
		if int(cfg.get("scn_def", "0")) > 0:
			arm(int(cfg.get("scn_def", "0")))
		pickCities()
		t = time.clock()
		ST["start"] = worldSnap()
		note("world snapshot %d cities %.1f s" % (len(ST["start"]), time.clock() - t))
		if int(cfg.get("scn_diag", "0")) == 0:
			diagStart()
		else:
			for x in ST["cities"]:
				ST["have"][x] = snapshot(city(x))
	except:
		fail("R14D start")


def onPlayerBegin(iPlayer, iTurn):
	if iPlayer == 0:
		GC.getGame().setAIAutoPlay(0, 50)


def onTurn(iTurn):
	if ST["t0"] is None or ST["done"] or iTurn <= ST["t0"]:
		return
	k = iTurn - ST["t0"]
	try:
		# ctl:scn_diag=K (K > 0): the queues are emptied and the city-AI log switched on at turn t0+K, for
		# ctl:scn_diaglen turns (default 1); a log of several turns holds every choice the cities make meanwhile
		dg = int(cfg.get("scn_diag", "0"))
		an = [p for p in civs() if GC.getPlayer(p).isAnarchy()]
		note("ANARCHY turn %d: %d of %d civilizations (%s); anarchy turns of player 0: %d" % (iTurn, len(an), len(civs()),
			",".join([str(p) for p in an]), GC.getPlayer(0).getAnarchyTurns()))
		# ctl:scn_diag=-1: start the logged diagnosis on the first turn no measured civilization is in anarchy
		# (CvCityAI::AI_chooseProduction returns at once in anarchy, CvCityAI.cpp 811)
		if dg < 0 and not ST.has_key("onat"):
			busy = [x for x in ST["cities"] if GC.getPlayer(x[0]).isAnarchy()]
			if not busy:
				dg = k
		if dg > 0 and k == dg and not ST.has_key("onat"):
			diagStart()
			ST["onat"] = k
		elif ST["on"] and k - ST.get("onat", 0) >= int(cfg.get("scn_diaglen", "1")):
			setCityLog(0)
			ST["on"] = 0
		if ST["on"] or k - ST.get("onat", 0) <= int(cfg.get("scn_diaglen", "1")):
			note("CHOSEN (turn %d): %s" % (iTurn, " | ".join(["%d %s: %s" % (x[0], asc(city(x).getName()), head(city(x))) for x in ST["cities"]])))
		for x in ST["cities"]:
			c = city(x)
			now = snapshot(c)
			old = ST["have"].get(x, [])
			oldd = {}
			for b in old:
				oldd[b] = 1
			new = [b for b in now if not oldd.has_key(b)]
			ST["have"][x] = now
			ST["hist"].append("%d\t%d\t%s\t%s\t%s" % (iTurn, x[0], asc(c.getName()), head(c),
				" ".join(["%s[%s]" % (GC.getBuildingInfo(b).getType(), ST["grp"][b]) for b in new])))
	except:
		fail("R14D turn")
	aft = int(cfg.get("scn_after", "0"))
	if k >= int(cfg.get("scn_turns", "30")) or (aft > 0 and ST.has_key("onat") and k >= ST["onat"] + aft):
		ST["done"] = 1
		try:
			wfile("city_history.tsv", ["turn\tplayer\tcity\tproducing\tcompleted_this_turn"] + ST["hist"])
			end = worldSnap()
			rows = ["player\tcity\tbuilding\tgroup\tbatch\tera"]
			for key, bl in end.items():
				s = {}
				for b in ST["start"].get(key, []):
					s[b] = 1
				for b in bl:
					if not s.has_key(b):
						rows.append("%d\t%d\t%s\t%s\t%s\t%d" % (key[0], key[1], GC.getBuildingInfo(b).getType(), ST["grp"][b], ST["batch"].get(b, "-"), ST["era"][b]))
			wfile("world_gain.tsv", rows)
			note("END turn %d: world gains %d" % (iTurn, len(rows) - 1))
		except:
			fail("R14D end")
		finish("R14D done")
