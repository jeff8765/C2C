# Scenario for the bench hook (Python 2.4, tabs): round 14 T11 - engine rebuilt17 against rebuilt16 on the player's save
# copy (go14 kind STAGE / RELOAD, every seat AI). r14-bench, 2026-12-06; paper content/r14/BENCH_R14.md. Lines "R14V".
# dump_<tag>.tsv = the complete per-city commerce state of EVERY city of every player (key player / x / y):
#   C rows: commerce rate, base commerce rate, commerce rate modifier per commerce; yields; happy / unhappy; good / bad health
#   B rows: per building it has: getBuildingCommerceByBuilding per commerce, the stored per-building change
#           (getBuildingCommerceChange), active flag
#   P rows: per player gold / research / culture / espionage rate, gold
# gbec.tsv: every building's GlobalBuildingExtraCommerces (target, commerce, value) - to explain a difference offline
#   onStart: dump "load"; ctl:scn_recalc=1: recalculateModifiers() -> dump "recalc1", again -> dump "recalc2"
#   then ctl:scn_turns turns (player 0 kept on AI autoplay); at the end dump "end"; ctl:scn_save=<path>: dump "presave"
#   and CyGame().saveGame(path) at the end
from CvPythonExtensions import *
import os
import time
GC = CyGlobalContext()
SV = {"t0": None, "done": 0}
NC = 4


def note(s):
	log("R14V " + s)


def wfile(name, lines):
	p = os.path.join(outdir, name)
	f = open(p, "w")
	f.write("\n".join(lines) + "\n")
	f.close()
	return p


def dump(tag):
	t0 = time.clock()
	nB = GC.getNumBuildingInfos()
	bt = [GC.getBuildingInfo(b).getType() for b in xrange(nB)]
	L = []
	nc = 0
	nb = 0
	for p in xrange(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(p)
		if not pl.isAlive():
			continue
		L.append("P\t%d\t%s\tgold %d" % (p, " ".join([str(pl.getCommerceRate(CommerceTypes(k))) for k in xrange(NC)]), pl.getGold()))
		c, it = pl.firstCity(False)
		while c:
			nc += 1
			key = "%d\t%d\t%d" % (p, c.getX(), c.getY())
			L.append("C\t%s\tcomm %s\tbase %s\tmod %s\tyield %s\thappy %d/%d\thealth %d/%d" % (key,
				" ".join([str(c.getCommerceRate(k)) for k in xrange(NC)]),
				" ".join([str(c.getBaseCommerceRate(k)) for k in xrange(NC)]),
				" ".join([str(c.getCommerceRateModifier(k)) for k in xrange(NC)]),
				" ".join([str(c.getYieldRate(k)) for k in xrange(3)]),
				c.happyLevel(), c.unhappyLevel(0), c.goodHealth(), c.badHealth(False)))
			for b in xrange(nB):
				if not c.hasBuilding(b):
					continue
				nb += 1
				L.append("B\t%s\t%s\t%s\t%s\t%d" % (key, bt[b], " ".join([str(c.getBuildingCommerceByBuilding(k, b)) for k in xrange(NC)]),
					" ".join([str(c.getBuildingCommerceChange(b, k)) for k in xrange(NC)]), c.isActiveBuilding(b)))
			c, it = pl.nextCity(it, False)
	wfile("dump_%s.tsv" % tag, L)
	note("DUMP %s turn %d: %d cities, %d city-buildings, %d lines (%.1f s)" % (tag, GC.getGame().getGameTurn(), nc, nb, len(L), time.clock() - t0))


def gbec():
	L = []
	for b in xrange(GC.getNumBuildingInfos()):
		for x in GC.getBuildingInfo(b).getGlobalBuildingCommerceChanges():
			L.append("%s\t%s\t%d\t%d" % (GC.getBuildingInfo(b).getType(), GC.getBuildingInfo(int(x.eBuilding)).getType(), int(x.eCommerce), x.value))
	wfile("gbec.tsv", L)
	note("GBEC %d entries" % len(L))


SRCS = (("BUILDING_HZ_CAPSTONE_DEED", (("BUILDING_HZ_NOTARYS_OFFICE", (1, 0, 0, 0)), ("BUILDING_HZ_CADASTRAL_OFFICE", (1, 0, 0, 0)), ("BUILDING_HZ_PARCEL_MAP_OFFICE", (0, 1, 0, 0))), 1),
	("BUILDING_HZ_CAPSTONE_MEASURE", (("BUILDING_HZ_WEIGH_HOUSE", (1, 0, 0, 0)), ("BUILDING_HZ_SCALE_WORKS", (0, 1, 0, 0)), ("BUILDING_HZ_WEIGHTS_AND_MEASURES_OFFICE", (1, 0, 0, 0)),
		("BUILDING_HZ_HALLMARKING_HALL", (1, 0, 0, 0))), 1),
	("BUILDING_HZ_CAPSTONE_INDEX", (("BUILDING_HZ_CLASSIFIED_READING_ROOM", (0, 4, 1, 0)), ("BUILDING_HZ_LIBRARY_SCHOOL", (0, 4, 0, 0)), ("BUILDING_HZ_DOCUMENTATION_CENTRE", (0, 4, 0, 0))), 1),
	("BUILDING_HZ_INDEX_MEDICUS", (("BUILDING_HOSPITAL", (0, 2, 0, 0)), ("BUILDING_MEDICAL_CLINIC", (0, 2, 0, 0)), ("BUILDING_HEALTHCARE_MEGACOMPLEX", (0, 2, 0, 0))), 0))


def gtest():
	# (g) on the save: player 0's cities; every target building of a capstone given to every city (Index Medicus: the
	# cities' own Hospitals / Clinics / Megacomplexes, none given); the source in the first, middle and last city of
	# player 0's city order; add -> recalc -> recalc -> remove; every (city, target): delta = XML value once if active
	bt = {}
	for b in xrange(GC.getNumBuildingInfos()):
		bt[GC.getBuildingInfo(b).getType()] = b
	pl = GC.getPlayer(0)
	cs = []
	c, it = pl.firstCity(False)
	while c:
		cs.append(c.getID())
		c, it = pl.nextCity(it, False)
	n = len(cs)
	rows = []
	res = []

	def comm(c, b):
		return [c.getBuildingCommerceByBuilding(k, b) for k in xrange(NC)]

	def read(tg):
		d = {}
		for i in cs:
			c = pl.getCity(i)
			for ty, w in tg:
				if c.hasBuilding(bt[ty]):
					d[(i, ty)] = (comm(c, bt[ty]), c.isActiveBuilding(bt[ty]))
		return d
	for src, tg, give in SRCS:
		if give:
			for i in cs:
				for ty, w in tg:
					pl.getCity(i).changeHasBuilding(bt[ty], True)
		else:
			# Index Medicus: r16_T11e2 showed a recalculation's building checks disabling Hospitals (bonus Furniture,
			# prerequisite bonuses Bricks / Cement, construct condition Pharmaceuticals) and Index Medicus itself
			# (population 10, Abstracting Service or Citation Index Office in the city): every city gets those bonuses
			# free and a Hospital; the source cities get a Library + an Abstracting Service and population >= 10
			nbon = 0
			for bn in ("BONUS_FURNITURE", "BONUS_BRICKS", "BONUS_CEMENT", "BONUS_PHARMACEUTICALS"):
				ib = GC.getInfoTypeForString(bn)
				if ib < 0:
					continue
				for i in cs:
					pl.getCity(i).changeFreeBonus(ib, 1)
					nbon += 1
			for i in cs:
				pl.getCity(i).changeHasBuilding(bt["BUILDING_HOSPITAL"], True)
			for k in (0, n / 2, n - 1):
				c = pl.getCity(cs[k])
				for ty in ("BUILDING_LIBRARY", "BUILDING_HZ_ABSTRACTING_SERVICE"):
					c.changeHasBuilding(bt[ty], True)
				if c.getPopulation() < 10:
					c.changePopulation(10 - c.getPopulation())
			note("G Index Medicus set-up: %d free bonuses, Hospitals in %d cities, source cities prepared" % (nbon, n))
		for pn, k in (("first", 0), ("middle", n / 2), ("last", n - 1)):
			sc = pl.getCity(cs[k])
			bef = read(tg)
			sc.changeHasBuilding(bt[src], True)
			aft = read(tg)
			t = time.clock()
			GC.getGame().recalculateModifiers()
			t1 = time.clock() - t
			rec = read(tg)
			GC.getGame().recalculateModifiers()
			rec2 = read(tg)
			sc.changeHasBuilding(bt[src], False)
			off = read(tg)
			want = {}
			for ty, w in tg:
				want[ty] = list(w)
			bad = 0
			nact = 0
			for key in sorted(bef.keys()):
				w = want[key[1]]
				if not aft[key][1]:
					w = [0] * NC
				else:
					nact += 1
				dl = [aft[key][0][j] - bef[key][0][j] for j in xrange(NC)]
				ok = dl == w and rec[key][0] == aft[key][0] and rec2[key][0] == rec[key][0] and off[key][0] == bef[key][0] and rec[key][1] == aft[key][1]
				if not ok:
					bad += 1
				rows.append("%s %s city %d (%d of %d) id%d %s active %d/%d before=%s after=%s recalc=%s recalc2=%s removed=%s delta=%s want=%s %s" % (src, pn, k + 1, cs.index(key[0]) + 1, n,
					key[0], key[1], aft[key][1], rec[key][1], bef[key][0], aft[key][0], rec[key][0], rec2[key][0], off[key][0], dl, w, ok and "ok" or "BAD"))
			r = "G %s source %s (city %d of %d): %d city-building pairs (%d active), %d BAD; recalc %.1f s" % (src, pn, k + 1, n, len(bef), nact, bad, t1)
			note(r)
			res.append(r)
	wfile("gtest_rows.tsv", rows)


def onStart():
	G = GC.getGame()
	SV["t0"] = G.getGameTurn()
	note("START turn %d engine %s recalc %s" % (SV["t0"], cfg.get("scn_tag", "?"), cfg.get("scn_recalc", "0")))
	try:
		gbec()
		dump("load")
		if cfg.get("scn_recalc", "0") == "1":
			t = time.clock()
			G.recalculateModifiers()
			note("RECALC 1 %.2f s" % (time.clock() - t))
			dump("recalc1")
			t = time.clock()
			G.recalculateModifiers()
			note("RECALC 2 %.2f s" % (time.clock() - t))
			dump("recalc2")
	except:
		fail("R14V start")


def onPlayerBegin(iPlayer, iTurn):
	if iPlayer == 0:
		GC.getGame().setAIAutoPlay(0, 50)


def onTurn(iTurn):
	if SV["t0"] is None or SV["done"]:
		return
	k = iTurn - SV["t0"]
	if k >= int(cfg.get("scn_turns", "10")):
		SV["done"] = 1
		try:
			dump("end")
			sp = cfg.get("scn_save", "")
			if sp:
				dump("presave")
				t = time.clock()
				GC.getGame().saveGame(sp)
				note("SAVED %s (%.1f s, %d bytes)" % (sp, time.clock() - t, os.path.getsize(sp)))
			if cfg.get("scn_gtest", "0") == "1":
				t = time.clock()
				gtest()
				note("GTEST done %.1f s" % (time.clock() - t))
		except:
			fail("R14V end")
		finish("R14V done")
