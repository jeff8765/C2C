# Scenario for the bench hook (Python 2.4, tabs): round 17 T4 (early-game pacing + AI uptake, NEW Giant C2C_Sol game at
# Snail) and T5 (late soak on the save copy with a scripted grant of technologies). r17-bench, 2026-12-19; paper
# content/r17/BENCH_R17.md. Lines "R17A". Every seat AI. Files in the run's out folder, APPENDED at every scan (a run
# that stalls keeps what it had):
#   stats.tsv  turn, player, civ, handicap, score, techs, cities, population, units, round-17 built (pairs), round-17
#              buildable now somewhere (distinct), anarchy
#   built.tsv  first scan a (player, round-17 building) stood in a city: turn, player, type, city, city map category
#   could.tsv  first scan a (player, round-17 building) was buildable in one of its cities
# keys: ctl:scn_ref=<ref folder>  ctl:scn_handicap=HANDICAP_X (every civilization set to it at the start)
#       ctl:scn_grant=all|<era>  every civilization granted every enabled technology (of era <= <era>) at the start
#       ctl:scn_noanarchy=1  anarchy turns of every civilization set to 0 at every turn start (the grant's civic switches)
#       ctl:scn_def=N  N best city-defence units per city after the grant     ctl:scn_recalc=1  recalculateModifiers()
#       ctl:scn_every=K  scan every K turns (default 10)    ctl:scn_secs=S  end after S s of turns    ctl:scn_maxturn=T
from CvPythonExtensions import *
import os
import time
GC = CyGlobalContext()
ST = {"t0": None, "w0": None, "done": 0, "r17": {}, "built": {}, "could": {}, "last": -1}
SPACE = {"LUNAR": ("TERRAIN_LUNAR_MARE", "TERRAIN_LUNAR_HIGHLAND", "TERRAIN_LUNAR_REGOLITH", "TERRAIN_LUNAR_RILLE", "TERRAIN_LUNAR_DOME"),
	"MARTIAN": ("TERRAIN_MARTIAN_PLAINS", "TERRAIN_MARTIAN_DESERT", "TERRAIN_MARTIAN_ROCKY", "TERRAIN_MARTIAN_BARREN", "TERRAIN_MARTIAN_DUNES",
		"TERRAIN_MARTIAN_PERMAFROST", "TERRAIN_MARTIAN_ICE"),
	"VENUSIAN": ("TERRAIN_VENUS_HIGHLANDS", "TERRAIN_VENUS_LOWLANDS", "TERRAIN_VENUS"),
	"CISLUNAR": ("TERRAIN_ORBIT", "TERRAIN_CISLUNAR_SPACE"),
	"SOLAR_SYSTEM": ("TERRAIN_INNER_SOLAR_SYSTEM",)}


def note(s):
	log("R17A " + s)


def asc(s):
	try:
		if isinstance(s, unicode):
			return s.encode("ascii", "replace")
		return str(s)
	except:
		return "?"


def app(name, lines, head):
	p = os.path.join(outdir, name)
	new = not os.path.isfile(p)
	f = open(p, "a")
	if new:
		f.write(head + "\n")
	if lines:
		f.write("\n".join(lines) + "\n")
	f.close()


def civs():
	out = []
	for p in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(p)
		if pl.isAlive() and not pl.isNPC():
			out.append(p)
	return out


def cities(pl):
	out = []
	c, it = pl.firstCity(False)
	while c:
		out.append(c)
		c, it = pl.nextCity(it, False)
	return out


def cityCat(c):
	t = GC.getTerrainInfo(c.plot().getTerrainType()).getType()
	for k, v in SPACE.items():
		if t in v:
			return k
	return "EARTH"


def loadRef():
	p = os.path.join(cfg.get("scn_ref", ""), "r17_buildings.tsv")
	rows = open(p).read().replace("\r", "").split("\n")
	head = rows[0].split("\t")
	ids = {}
	for b in xrange(GC.getNumBuildingInfos()):
		ids[GC.getBuildingInfo(b).getType()] = b
	for r in rows[1:]:
		if r.strip():
			d = dict(zip(head, r.split("\t")))
			if ids.has_key(d["type"]):
				ST["r17"][ids[d["type"]]] = d


def grant(era):
	t = time.clock()
	n = 0
	for p in civs():
		T = GC.getTeam(GC.getPlayer(p).getTeam())
		for i in xrange(GC.getNumTechInfos()):
			ti = GC.getTechInfo(i)
			if ti.isDisable() or ti.getType() == "TECH_DUMMY":
				continue
			if era >= 0 and ti.getEra() > era:
				continue
			if not T.isHasTech(i):
				T.setHasTech(i, True, p, False, False)
				n += 1
	note("GRANT era <= %d: %d grants to %d civilizations in %.1f s" % (era, n, len(civs()), time.clock() - t))


def arm(n):
	tot = 0
	for p in civs():
		pl = GC.getPlayer(p)
		for c in cities(pl):
			u = c.AI_bestUnitAI(UnitAITypes.UNITAI_CITY_DEFENSE)
			if u >= 0:
				for j in xrange(n):
					pl.initUnit(u, c.getX(), c.getY(), UnitAITypes.UNITAI_CITY_DEFENSE, DirectionTypes.DIRECTION_SOUTH)
					tot += 1
	note("ARMED %d city-defence units (%d per city)" % (tot, n))


def noAnarchy():
	n = 0
	for p in civs():
		pl = GC.getPlayer(p)
		a = pl.getAnarchyTurns()
		if a > 0:
			pl.changeAnarchyTurns(-a)
			n += 1
	return n


def scan(iTurn):
	t = time.clock()
	G = GC.getGame()
	srows = []
	brows = []
	crows = []
	bad = []
	for p in civs():
		pl = GC.getPlayer(p)
		T = GC.getTeam(pl.getTeam())
		nT = 0
		for i in xrange(GC.getNumTechInfos()):
			if T.isHasTech(i):
				nT += 1
		cs = cities(pl)
		nb = 0
		can = {}
		for c in cs:
			cat = cityCat(c)
			for b, d in ST["r17"].items():
				if c.hasBuilding(b):
					nb += 1
					if d["mapcat"].find(cat) < 0:
						bad.append((p, d["type"], asc(c.getName()), cat))
					if not ST["built"].has_key((p, b)):
						ST["built"][(p, b)] = iTurn
						brows.append("%d\t%d\t%s\t%s\t%s\t%s\t%s\t%s" % (iTurn, p, d["type"], d["batch"], d["kind"], asc(c.getName()), cat, d["mapcat"]))
				elif not can.has_key(b) and c.canConstruct(b, False, False, False):
					can[b] = 1
		for b in can.keys():
			if not ST["could"].has_key((p, b)):
				ST["could"][(p, b)] = iTurn
				d = ST["r17"][b]
				crows.append("%d\t%d\t%s\t%s\t%s" % (iTurn, p, d["type"], d["batch"], d["kind"]))
		srows.append("%d\t%d\t%s\t%s\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d" % (iTurn, p, asc(GC.getCivilizationInfo(pl.getCivilizationType()).getType()),
			GC.getHandicapInfo(pl.getHandicapType()).getType(), G.getPlayerScore(p), nT, len(cs), pl.getTotalPopulation(), pl.getNumUnits(), nb, len(can),
			pl.getAnarchyTurns()))
	app("stats.tsv", srows, "turn\tplayer\tciv\thandicap\tscore\ttechs\tcities\tpop\tunits\tr17_built\tr17_can\tanarchy")
	app("built.tsv", brows, "turn\tplayer\ttype\tbatch\tkind\tcity\tcity_cat\tmapcat")
	app("could.tsv", crows, "turn\tplayer\ttype\tbatch\tkind")
	if bad:
		note("SPACE RULE BROKEN %s" % bad[:6])
	note("SCAN %d: %d civilizations, round-17 pairs built %d (new %d), buildable %d (new %d) (%.1f s)" % (iTurn, len(srows), len(ST["built"]), len(brows),
		len(ST["could"]), len(crows), time.clock() - t))


def onStart():
	G = GC.getGame()
	ST["t0"] = G.getGameTurn()
	try:
		loadRef()
	except:
		fail("R17A ref")
	note("START turn %d; round-17 types in the engine %d; civilizations %d; game handicap %s; keys handicap %s grant %s noanarchy %s def %s recalc %s every %s secs %s maxturn %s" % (
		ST["t0"], len(ST["r17"]), len(civs()), GC.getHandicapInfo(G.getHandicapType()).getType(), cfg.get("scn_handicap", "-"), cfg.get("scn_grant", "-"),
		cfg.get("scn_noanarchy", "-"), cfg.get("scn_def", "-"), cfg.get("scn_recalc", "-"), cfg.get("scn_every", "10"), cfg.get("scn_secs", "-"),
		cfg.get("scn_maxturn", "-")))
	h = cfg.get("scn_handicap", "")
	if h:
		try:
			hi = GC.getInfoTypeForString(h)
			for p in civs():
				GC.getPlayer(p).setHandicap(hi, True)
			note("HANDICAP every civilization set to %s (%d); game handicap now %s; player 1 reads %s" % (h, hi, GC.getHandicapInfo(G.getHandicapType()).getType(),
				GC.getHandicapInfo(GC.getPlayer(civs()[0]).getHandicapType()).getType()))
		except:
			fail("R17A handicap")
	if cfg.get("scn_recalc") == "1":
		try:
			t = time.clock()
			G.recalculateModifiers()
			note("RECALC done in %.1f s" % (time.clock() - t))
		except:
			fail("R17A recalc")
	g = cfg.get("scn_grant", "")
	if g:
		try:
			if g == "all":
				grant(-1)
			else:
				grant(int(g))
		except:
			fail("R17A grant")
	if int(cfg.get("scn_def", "0")) > 0:
		try:
			arm(int(cfg.get("scn_def", "0")))
		except:
			fail("R17A arm")
	try:
		ter = {}
		for p in civs():
			for c in cities(GC.getPlayer(p)):
				k = "%s:%s" % (cityCat(c), GC.getTerrainInfo(c.plot().getTerrainType()).getType())
				ter[k] = ter.get(k, 0) + 1
		note("CITY TERRAINS %s" % sorted(ter.items()))
		scan(ST["t0"])
	except:
		fail("R17A scan start")


def onPlayerBegin(iPlayer, iTurn):
	if iPlayer == 0:
		GC.getGame().setAIAutoPlay(0, 50)


def onTurn(iTurn):
	if ST["t0"] is None or ST["done"]:
		return
	if ST["w0"] is None:
		ST["w0"] = time.time()
	if cfg.get("scn_noanarchy") == "1":
		try:
			n = noAnarchy()
			if n:
				note("ANARCHY cleared for %d civilizations (turn %d)" % (n, iTurn))
		except:
			fail("R17A noanarchy")
	k = iTurn - ST["t0"]
	el = time.time() - ST["w0"]
	end = (cfg.get("scn_secs") and el >= float(cfg.get("scn_secs"))) or (cfg.get("scn_maxturn") and iTurn >= int(cfg.get("scn_maxturn")))
	if k % int(cfg.get("scn_every", "10")) == 0 or end:
		try:
			scan(iTurn)
		except:
			fail("R17A scan %d" % iTurn)
	if end:
		ST["done"] = 1
		note("END turn %d after %d turns, %.0f s of turns; round-17 pairs built %d, buildable %d" % (iTurn, k, el, len(ST["built"]), len(ST["could"])))
		finish("R17A done")
