# Scenario for the bench hook (Python 2.4, tabs): round 17 T3 - the player's save copy (turn 2046) with / without the
# round-17 test stage (r17-bench, 2026-12-19; paper content/r17/BENCH_R17.md). Built on content/r12/bench/scenarios/
# r12_profile.py (executed into this namespace: the hook's own "P <n> begin" lines time the turns; ctl:scn_turns,
# ctl:scn_keepauto=1 keeps player 0 on AI autoplay). Lines "R17S".
#   ctl:scn_state=1   state_load.tsv at the load (player 0: cities + building lists, civics, research + queue, techs, gold;
#                     every player), and state_end.tsv at the end
#   ctl:scn_recalc=1  GC.getGame().recalculateModifiers() after the load (= the "recalculate?" question answered Yes)
#                     and state_recalc.tsv
#   ctl:scn_census=1  buildable.tsv: every round-17 building each city of player 0 can build right now
#                     (canConstruct(b, False, False, False)), its hammers (getBuildingProductionNeeded), the city's turns
#                     (getBuildingProductionTurnsLeft) and production; wonders.tsv: every round-17 World / National
#                     Wonder: prerequisite technology known, cities that can build it now, built anywhere
#   ctl:scn_ailog=1   the capital's queue is emptied and the city-AI log (BBAI.log) switched on for the first turn
#                     (candidates in ai_candidates.tsv); off again at the next turn; the capital's choice logged
# ctl:scn_ref=<ref folder with r17_buildings.tsv>
from CvPythonExtensions import *
import os
import time
execfile(os.path.join(os.path.dirname(cfg.get("scenario")), "..", "..", "..", "r12", "bench", "scenarios", "r12_profile.py"), globals())
_r12_onStart = onStart
_r12_onTurn = onTurn
_r12_onPlayerBegin = onPlayerBegin
SV = {"r17": {}, "ailog": 0, "cap": None}


def note(s):
	log("R17S " + s)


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


def tname(i):
	if i < 0 or i >= GC.getNumTechInfos():
		return "NONE"
	return GC.getTechInfo(i).getType()


def loadRef():
	p = os.path.join(cfg.get("scn_ref", ""), "r17_buildings.tsv")
	rows = open(p).read().replace("\r", "").split("\n")
	head = rows[0].split("\t")
	ids = {}
	for b in xrange(GC.getNumBuildingInfos()):
		ids[GC.getBuildingInfo(b).getType()] = b
	for r in rows[1:]:
		if not r.strip():
			continue
		d = dict(zip(head, r.split("\t")))
		if ids.has_key(d["type"]):
			SV["r17"][ids[d["type"]]] = d


def cityList(pl):
	out = []
	c, it = pl.firstCity(False)
	while c:
		out.append(c)
		c, it = pl.nextCity(it, False)
	return out


def stateFile(tag):
	t0 = time.clock()
	lines = []
	nT = GC.getNumTechInfos()
	nB = GC.getNumBuildingInfos()
	P = GC.getPlayer(0)
	TM = GC.getTeam(P.getTeam())
	cur = P.getCurrentResearch()
	lines.append("P0\tturn\t%d" % GC.getGame().getGameTurn())
	lines.append("P0\tcurrent_research\t%s\tprogress %d\tqueue length %d" % (tname(cur), cur >= 0 and TM.getResearchProgress(cur) or 0,
		P.getLengthResearchQueue()))
	q = []
	for i in xrange(nT):
		if P.isResearchingTech(i):
			q.append((P.getQueuePosition(i), tname(i)))
	q.sort()
	lines.append("P0\tqueue\t%s" % " ".join(["%d:%s" % x for x in q]))
	known = [i for i in xrange(nT) if TM.isHasTech(i)]
	lines.append("P0\ttechs\t%d" % len(known))
	lines.append("P0\tgold\t%d" % P.getGold())
	lines.append("P0\tcivics\t%s" % " ".join([GC.getCivicInfo(P.getCivics(o)).getType() for o in xrange(GC.getNumCivicOptionInfos()) if P.getCivics(o) >= 0]))
	can = [tname(i) for i in xrange(nT) if not TM.isHasTech(i) and P.canResearch(i, True, False)]
	lines.append("P0\tcan_research\t%d\t%s" % (len(can), " ".join(can)))
	nbt = 0
	n17 = 0
	for c in cityList(P):
		bl = [GC.getBuildingInfo(b).getType() for b in xrange(nB) if c.hasBuilding(b)]
		nbt += len(bl)
		qq = []
		for k in xrange(c.getOrderQueueLength()):
			od = c.getOrderFromQueue(k)
			qq.append("%d:%d" % (od.eOrderType, od.iData1 & 0xFFFF))
		lines.append("CITY\t%s\tpop %d\t%d buildings\tqueue %s\t%s" % (asc(c.getName()), c.getPopulation(), len(bl), " ".join(qq), " ".join(bl)))
	for p in xrange(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(p)
		if not pl.isAlive():
			continue
		for c in cityList(pl):
			for b in SV["r17"].keys():
				if c.hasBuilding(b):
					n17 += 1
	lines.append("P0\tbuildings_total\t%d" % nbt)
	for p in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(p)
		if not pl.isAlive():
			continue
		tm = GC.getTeam(pl.getTeam())
		lines.append("PLAYER\t%d\tcities %d\ttechs %d\tresearch %s\tgold %d\tcivics %s" % (p, pl.getNumCities(), len([i for i in xrange(nT) if tm.isHasTech(i)]),
			tname(pl.getCurrentResearch()), pl.getGold(), " ".join([str(pl.getCivics(o)) for o in xrange(GC.getNumCivicOptionInfos())])))
	lines.append("R17\tround-17 buildings in the engine %d; in any city %d" % (len(SV["r17"]), n17))
	wfile("state_%s.tsv" % tag, lines)
	note("STATE %s turn %d: P0 research %s (progress %d, queue %d: %s), techs %d, cities %d, buildings %d, gold %d, can research %d; r17 in cities %d (%.1f s)" % (
		tag, GC.getGame().getGameTurn(), tname(cur), cur >= 0 and TM.getResearchProgress(cur) or 0, P.getLengthResearchQueue(), q[:4], len(known),
		P.getNumCities(), nbt, P.getGold(), len(can), n17, time.clock() - t0))


def census():
	t0 = time.clock()
	P = GC.getPlayer(0)
	TM = GC.getTeam(P.getTeam())
	rows = ["city\tpop\tproduction\ttype\tbatch\tkind\thammers\tturns"]
	per = []
	canW = {}
	for c in cityList(P):
		prod = c.getYieldRate(1)
		n = 0
		h = 0
		for b, d in SV["r17"].items():
			if not c.canConstruct(b, False, False, False):
				continue
			if d["kind"] != "ORD":
				canW[b] = canW.get(b, 0) + 1
			hm = P.getBuildingProductionNeeded(b)
			tl = c.getBuildingProductionTurnsLeft(b, 0)
			rows.append("%s\t%d\t%d\t%s\t%s\t%s\t%d\t%d" % (asc(c.getName()), c.getPopulation(), prod, d["type"], d["batch"], d["kind"], hm, tl))
			n += 1
			h += hm
		per.append((asc(c.getName()), c.getPopulation(), prod, n, h, c.isCapital()))
	wfile("buildable.tsv", rows)
	for x in per:
		note("BUILDABLE %s pop %d production %d: %d round-17 buildings, %d hammers%s" % (x[0], x[1], x[2], x[3], x[4], x[5] and " (capital)" or ""))
	built = {}
	for p in xrange(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(p)
		if not pl.isAlive():
			continue
		for c in cityList(pl):
			for b in SV["r17"].keys():
				if c.hasBuilding(b):
					built[b] = built.get(b, 0) + 1
	wr = ["type\tbatch\tkind\tprereq_tech\ttech_known\tcities_can_build_now\tbuilt_anywhere"]
	for b, d in SV["r17"].items():
		if d["kind"] == "ORD":
			continue
		ti = GC.getBuildingInfo(b).getPrereqAndTech()
		wr.append("%s\t%s\t%s\t%s\t%d\t%d\t%d" % (d["type"], d["batch"], d["kind"], tname(ti), ti >= 0 and TM.isHasTech(ti), canW.get(b, 0), built.get(b, 0)))
	wfile("wonders.tsv", wr)
	ww = [SV["r17"][b]["type"] for b in canW.keys() if SV["r17"][b]["kind"] == "WW"]
	nw = [SV["r17"][b]["type"] for b in canW.keys() if SV["r17"][b]["kind"] == "NW"]
	note("WONDERS open now: World %d %s; National %d %s" % (len(ww), ww, len(nw), nw))
	note("CENSUS %d cities, %d (city, building) pairs (%.1f s)" % (len(per), len(rows) - 1, time.clock() - t0))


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


def aiStart():
	P = GC.getPlayer(0)
	cap = P.getCapitalCity()
	if cap is None:
		note("AILOG no capital")
		return
	SV["cap"] = cap.getID()
	rows = ["city\ttype\tdesc\tgroup\tbatch\tkind\thammers\tturns\tproduction"]
	for b in xrange(GC.getNumBuildingInfos()):
		if not cap.canConstruct(b, True, False, False):
			continue
		info = GC.getBuildingInfo(b)
		d = SV["r17"].get(b)
		grp = "core"
		if d:
			grp = "r17"
		elif info.getType().startswith("BUILDING_HZ_"):
			grp = "pack"
		rows.append("%s\t%s\t%s\t%s\t%s\t%s\t%d\t%d\t%d" % (asc(cap.getName()), info.getType(), asc(info.getDescription()), grp, d and d["batch"] or "-",
			d and d["kind"] or "-", P.getBuildingProductionNeeded(b), cap.getBuildingProductionTurnsLeft(b, 0), cap.getYieldRate(1)))
	wfile("ai_candidates.tsv", rows)
	setCityLog(3)
	q = cap.getOrderQueueLength()
	cap.clearOrderQueue()
	note("AILOG capital %s: queue of %d emptied (log on first); %d candidates (%d round 17)" % (asc(cap.getName()), q, len(rows) - 1,
		len([r for r in rows if r.find("\tr17\t") > 0])))
	SV["ailog"] = 1


def aiStop(bLast):
	cap = GC.getPlayer(0).getCity(SV["cap"])
	if bLast:
		setCityLog(0)
		SV["ailog"] = 2
	else:
		SV["ailog"] = 3
	qq = []
	for k in xrange(cap.getOrderQueueLength()):
		od = cap.getOrderFromQueue(k)
		nm = "?"
		if od.eOrderType == OrderTypes.ORDER_CONSTRUCT:
			nm = GC.getBuildingInfo(od.iData1 & 0xFFFF).getType()
		elif od.eOrderType == OrderTypes.ORDER_TRAIN:
			nm = GC.getUnitInfo(od.iData1 & 0xFFFF).getType()
		qq.append(nm)
	note("AILOG capital %s chose: %s" % (asc(cap.getName()), qq))
	if not bLast:
		# a second logged choice on a fresh turn: the queue emptied again, the log stays on one more turn
		cap.clearOrderQueue()
		note("AILOG capital queue emptied again for a second logged turn")


def onStart():
	_r12_onStart()
	G = GC.getGame()
	try:
		loadRef()
		note("START turn %d; round-17 types in the engine %d; recalc %s census %s ailog %s" % (G.getGameTurn(), len(SV["r17"]), cfg.get("scn_recalc", "0"),
			cfg.get("scn_census", "0"), cfg.get("scn_ailog", "0")))
	except:
		fail("R17S ref")
	if cfg.get("scn_state") == "1":
		try:
			stateFile("load")
		except:
			fail("R17S state load")
	if cfg.get("scn_recalc") == "1":
		try:
			t = time.clock()
			G.recalculateModifiers()
			note("RECALC recalculateModifiers() done in %.2f s" % (time.clock() - t))
			if cfg.get("scn_state") == "1":
				stateFile("recalc")
		except:
			fail("R17S recalc")
	if cfg.get("scn_census") == "1":
		try:
			census()
		except:
			fail("R17S census")
	if cfg.get("scn_ailog") == "1":
		try:
			aiStart()
		except:
			fail("R17S ailog start")


def onPlayerBegin(iPlayer, iTurn):
	_r12_onPlayerBegin(iPlayer, iTurn)


def onTurn(iTurn):
	if SV["ailog"] in (1, 3) and TV["t0"] is not None and iTurn > TV["t0"]:
		try:
			aiStop(SV["ailog"] == 3)
		except:
			fail("R17S ailog stop")
	if not TV["done"] and TV["t0"] is not None and iTurn - TV["t0"] >= _int("scn_turns", "12") and cfg.get("scn_state") == "1":
		try:
			stateFile("end")
		except:
			fail("R17S state end")
	_r12_onTurn(iTurn)
