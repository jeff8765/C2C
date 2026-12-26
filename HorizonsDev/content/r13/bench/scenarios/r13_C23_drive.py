# Scenario for the bench hook (Python 2.4, tabs): round 13 Stages C2 + C3 on a COPY of the C1 Ice Age save (Giant 164 x 164
# C2C_Sol, Snail, 18 civs, turn 3; DT + DM on the test stage) (r13-bench, 2026-12-05; paper content/r13/BENCH_R13.md).
#   C2 (a) at load: a Shelf Plain plot near player 0's capital: CyPlayer.canFound for the human and an AI, found values,
#          a Tribe of player 0 on it: CyUnit.canFound
#      (b) a city of player 0 founded (initCity) on the land plot near the capital with the most Shelf Plain neighbours;
#          3 land units on shelf plots 2-3 from it, a work boat on the water nearest to it; every turn: the city's eight
#          neighbours stay land, the units alive and on land (or loaded), DT's messages (HzDeepTime.msgLog)
#      (c) driven to T5 (below): no TERRAIN_HZ_SHELF left, the held shelf plots end as PLAINS, maintenance and area
#          count around every area rebuild (DT's _applyHeld wrapped in memory), then 10 AI turns
#   C3 DRIVING = DT's own path: when the previous state's pulse is over, every technology of the next key column
#      (6, 9, 12, 15, 18 = T1..T5) is given to player 0's team with CyTeam.setHasTech (techAcquired fires as in play,
#      DT raises its lead column and forecasts); per turn: state, pulse step (HzDeepTime.pulseLog), plots that turned
#      water / land this turn, drownings next to a city (must be 0); the bench "T" lines give the turn times; at the
#      end the map against DT's stored baseline: differences only on held plots, plots changed by others (fx), kept
#      shelf (now PLAINS)
# ctl:scn_after=10 turns after T5's pulse; ctl:scn_save (optional) at the end. Lines "R13C".
from CvPythonExtensions import *
import time
GC = CyGlobalContext()
SV = {"stage": 0, "idx": 0, "cols": [6, 9, 12, 15, 18], "ids": ["T1", "T2", "T3", "T4", "T5"], "city": None, "units": [],
	"pt": None, "msg": 0, "plog": 0, "done": None, "viol": 0, "drowned": 0, "risen": 0, "granted": {}, "t5": None}
RING = [(0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1)]


def note(s):
	log("R13C " + s)


def T(s):
	return GC.getInfoTypeForString(s)


def DT():
	import HzDeepTime
	return HzDeepTime


def rec():
	import SdToolKit
	return SdToolKit.sdGetGlobal("Horizons", "deeptime")


def P(x, y):
	m = GC.getMap()
	if x < 0 or y < 0 or x >= m.getGridWidth() or y >= m.getGridHeight():
		return None
	return m.plot(x, y)


def tn(t):
	if t < 0:
		return "-"
	return GC.getTerrainInfo(t).getType().replace("TERRAIN_", "")


def maint():
	tot = 0
	for i in xrange(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(i)
		if not pl.isAlive():
			continue
		for c in pl.cities():
			tot += c.getMaintenanceTimes100()
	return tot


def cityPlots():
	out = {}
	M = GC.getMap()
	W = M.getGridWidth()
	for i in xrange(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(i)
		if not pl.isAlive():
			continue
		for c in pl.cities():
			out[c.getY() * W + c.getX()] = 1
	return out


def snap():
	M = GC.getMap()
	return [int(M.plotByIndex(i).getPlotType()) for i in xrange(M.numPlots())]


def shelfCount():
	M = GC.getMap()
	iS = T("TERRAIN_HZ_SHELF")
	n = 0
	for i in xrange(M.numPlots()):
		if M.plotByIndex(i).getTerrainType() == iS:
			n += 1
	return n


def wrapHeld():
	H = DT()
	orig = H._applyHeld

	def applyHeldMeasured(r, Pu, held, SA, SB):
		m0 = maint()
		a0 = GC.getMap().getNumAreas()
		t0 = time.clock()
		n = orig(r, Pu, held, SA, SB)
		dt = time.clock() - t0
		# maintenance is recomputed lazily: read it after asking every city (getMaintenanceTimes100 recalculates when dirty)
		m1 = maint()
		note("HELD pulse %s turn %d: %d held plots done of %d, _applyHeld %.2f s (incl. ONE recalculateAreas), areas %d -> %d, maintenance sum (x100) %d -> %d%s" % (
			Pu.get("id"), GC.getGame().getGameTurn(), n, len(held), dt, a0, GC.getMap().getNumAreas(), m0, m1, m0 != m1 and "  <-- CHANGED" or ""))
		return n
	H._applyHeld = applyHeldMeasured


def partA(cap):
	M = GC.getMap()
	iS = T("TERRAIN_HZ_SHELF")
	best = None
	bd = 999
	for i in xrange(M.numPlots()):
		p = M.plotByIndex(i)
		if p.getTerrainType() != iS or p.getNumUnits() > 0:
			continue
		d = max(abs(p.getX() - cap.getX()), abs(p.getY() - cap.getY()))
		if d < bd and d >= 3:
			best = p
			bd = d
	if best is None:
		note("C2a no Shelf Plain plot")
		return
	x = best.getX()
	y = best.getY()
	ai = 1
	note("C2a Shelf Plain (%d,%d), %d from the capital: canFound human P0 %s, AI P%d %s; found value P0 %d, P%d %d" % (x, y, bd,
		GC.getPlayer(0).canFound(x, y), ai, GC.getPlayer(ai).canFound(x, y), best.getFoundValue(0), ai, best.getFoundValue(ai)))
	u = GC.getPlayer(0).initUnit(T("UNIT_TRIBE"), x, y, UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
	note("C2a a Tribe of P0 on it: CyUnit.canFound(plot, False) %s, (plot, True) %s; an AI Tribe: %s" % (u.canFound(best, False), u.canFound(best, True), "-"))
	u2 = GC.getPlayer(ai).initUnit(T("UNIT_TRIBE"), x, y, UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
	note("C2a an AI Tribe (P%d) on it: canFound %s" % (ai, u2.canFound(best, False)))
	u.kill(False, -1)
	u2.kill(False, -1)


def partB(cap):
	M = GC.getMap()
	iS = T("TERRAIN_HZ_SHELF")
	cities = cityPlots()
	W = M.getGridWidth()
	best = None
	bn = 0
	for dx in xrange(-14, 15):
		for dy in xrange(-14, 15):
			p = P(cap.getX() + dx, cap.getY() + dy)
			if p is None or p.isWater() or p.isPeak() or p.getTerrainType() == iS or p.getNumUnits() > 0:
				continue
			near = 0
			for ex in xrange(-3, 4):
				for ey in xrange(-3, 4):
					q = P(p.getX() + ex, p.getY() + ey)
					if q is not None and q.isCity():
						near = 1
			if near:
				continue
			n = 0
			for ex, ey in RING:
				q = P(p.getX() + ex, p.getY() + ey)
				if q is not None and q.getTerrainType() == iS:
					n += 1
			if n > bn:
				best = p
				bn = n
	if best is None:
		note("C2b no land plot beside shelf within 14 of the capital")
		return
	c = GC.getPlayer(0).initCity(best.getX(), best.getY())
	SV["city"] = (best.getX(), best.getY())
	note("C2b test city %s of P0 founded at (%d,%d) %s with %d Shelf Plain neighbours: %s" % (c.getName(), best.getX(), best.getY(),
		tn(best.getTerrainType()), bn, " ".join(["(%d,%d)%s" % (best.getX() + ex, best.getY() + ey, tn(P(best.getX() + ex, best.getY() + ey).getTerrainType())) for ex, ey in RING])))
	k = 0
	for dist in (2, 3):
		for dx in xrange(-dist, dist + 1):
			for dy in xrange(-dist, dist + 1):
				if max(abs(dx), abs(dy)) != dist or k >= 3:
					continue
				q = P(best.getX() + dx, best.getY() + dy)
				if q is None or q.getTerrainType() != iS or q.isCity():
					continue
				u = GC.getPlayer(0).initUnit(T("UNIT_CLUBMAN"), q.getX(), q.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
				SV["units"].append((u.getID(), "land", q.getX(), q.getY()))
				k += 1
	wb = None
	bd = 99
	for dx in xrange(-4, 5):
		for dy in xrange(-4, 5):
			q = P(best.getX() + dx, best.getY() + dy)
			if q is None or not q.isWater() or q.isLake():
				continue
			d = max(abs(dx), abs(dy))
			if d < bd:
				wb = q
				bd = d
	if wb is not None:
		u = GC.getPlayer(0).initUnit(T("UNIT_WORKBOAT"), wb.getX(), wb.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
		SV["units"].append((u.getID(), "boat", wb.getX(), wb.getY()))
	note("C2b units placed: %s" % SV["units"])


def checkUnits(tag):
	pl = GC.getPlayer(0)
	out = []
	for uid, kind, x0, y0 in SV["units"]:
		u = pl.getUnit(uid)
		if u is None or u.getID() != uid or u.isDead():
			out.append("%d %s LOST" % (uid, kind))
			continue
		p = u.plot()
		out.append("%d %s at (%d,%d) %s%s" % (uid, kind, u.getX(), u.getY(), p.isWater() and "water" or "land", (kind == "land" and p.isWater() and not u.isCargo()) and " <-- ON WATER" or ""))
	note("UNITS %s: %s" % (tag, "; ".join(out)))


def checkCity(tag):
	if SV["city"] is None:
		return
	x, y = SV["city"]
	wet = []
	for ex, ey in RING:
		q = P(x + ex, y + ey)
		if q is not None and q.isWater():
			wet.append("(%d,%d)" % (q.getX(), q.getY()))
	note("CITY %s: test city (%d,%d) neighbours that are water: %s; neighbour terrains %s" % (tag, x, y, wet and " ".join(wet) or "none",
		" ".join([tn(P(x + ex, y + ey).getTerrainType()) for ex, ey in RING])))


def grant(col):
	t = GC.getTeam(GC.getPlayer(0).getTeam())
	n = 0
	for i in xrange(GC.getNumTechInfos()):
		if GC.getTechInfo(i).getGridX() == col and not t.isHasTech(i):
			t.setHasTech(i, True, 0, False, False)
			n += 1
	SV["granted"][col] = GC.getGame().getGameTurn()
	note("GRANT turn %d: %d technologies of column %d to P0's team" % (GC.getGame().getGameTurn(), n, col))


def onStart():
	G = GC.getGame()
	r = rec()
	if cfg.get("scn_mode") == "compare":
		try:
			compareTarget()
		except:
			fail("R13C compareTarget")
		try:
			compareBaseline()
			note("Shelf Plain %d; areas %d; record ep %s ph %s pulse %s kept %s hold %d fx %d" % (shelfCount(), GC.getMap().getNumAreas(), r.get("ep"), r.get("ph"),
				r.get("pulse"), repr(r.get("kept"))[:60], len(r.get("hold", {})), len(r.get("fx", {}))))
		except:
			fail("R13C compare")
		finish("R13C compare done")
		return
	note("START turn %d, record v=%s ice=%s ep=%s ph=%s ans=%s lead=%s base=%d; Shelf Plain %d; areas %d" % (G.getGameTurn(), r.get("v"), r.get("ice"),
		r.get("ep"), r.get("ph"), r.get("ans"), r.get("lead"), len(r.get("base", {})), shelfCount(), GC.getMap().getNumAreas()))
	note("the 5 HZ_SHELF plots of the Holocene regenerate (r13_C1d) on this Ice Age map: %s" % " ".join(["(%d,%d) pt%d %s" % (x, y,
		P(x, y).getPlotType(), tn(P(x, y).getTerrainType())) for x, y in ((107, 54), (66, 63), (113, 68), (95, 73), (85, 105))]))
	pl = GC.getPlayer(0)
	cap = pl.getCapitalCity()
	capP = GC.getMap().plot(cap.getX(), cap.getY())
	try:
		partA(capP)
	except:
		fail("R13C C2a")
	try:
		partB(capP)
	except:
		fail("R13C C2b")
	try:
		wrapHeld()
	except:
		fail("R13C wrap")
	checkCity("start")
	checkUnits("start")
	SV["pt"] = snap()
	SV["msg"] = len(DT().msgLog)
	SV["plog"] = len(DT().pulseLog)
	SV["clock"] = time.clock()
	SV["stage"] = 1


def onPlayerBegin(iPlayer, iTurn):
	if iPlayer == 0:
		GC.getGame().setAIAutoPlay(0, 50)


def perTurn(iTurn):
	H = DT()
	r = rec()
	for m in H.msgLog[SV["msg"]:]:
		t = m[2]
		try:
			if isinstance(t, unicode):
				t = t.encode("ascii", "replace")
			else:
				t = str(t)
		except:
			t = repr(t)
		note("MSG turn %d to P%d: %s" % (m[0], m[1], t))
	SV["msg"] = len(H.msgLog)
	for e in H.pulseLog[SV["plog"]:]:
		note("PULSE %s" % (e,))
	SV["plog"] = len(H.pulseLog)
	new = snap()
	old = SV["pt"]
	cities = cityPlots()
	M = GC.getMap()
	W = M.getGridWidth()
	nd = nr = 0
	viol = []
	for i in xrange(len(new)):
		if old[i] == new[i]:
			continue
		if new[i] == 3 and old[i] != 3:
			nd += 1
			x = i % W
			y = i // W
			for ex, ey in RING:
				if ((y + ey) * W + x + ex) in cities:
					viol.append("(%d,%d)" % (x, y))
					break
		elif old[i] == 3 and new[i] != 3:
			nr += 1
	SV["pt"] = new
	SV["drowned"] += nd
	SV["risen"] += nr
	SV["viol"] += len(viol)
	P0 = r.get("pulse")
	ps = "-"
	if P0:
		ps = "%s pos %d/%d bank %d credit %d span %d t0 %d" % (P0.get("id"), P0.get("pos"), P0.get("n"), P0.get("bank"), P0.get("credit"), P0.get("span"), P0.get("t0"))
	note("TURN %d ep %s ph %s q %s pulse %s lead %s; plot types: %d to water, %d to land this turn%s" % (iTurn, r.get("ep"), r.get("ph"), r.get("q"), ps,
		r.get("lead"), nd, nr, viol and ("; DROWNED NEXT TO A CITY: " + " ".join(viol)) or ""))
	if nd or nr:
		checkCity("turn %d" % iTurn)
		checkUnits("turn %d" % iTurn)


def compareBaseline():
	r = rec()
	M = GC.getMap()
	base = r.get("base", {})
	hold = r.get("hold", {})
	fx = r.get("fx", {})
	iPl = T("TERRAIN_PLAINS")
	same = held = other = keptShelf = unexplained = 0
	ex = []
	for i, b in base.items():
		p = M.plotByIndex(i)
		live = (int(p.getPlotType()), p.getTerrainType(), p.getFeatureType())
		if live[0] == b[0] and live[1] == b[1]:
			same += 1
		elif i in fx:
			other += 1
		elif i in hold:
			held += 1
		elif live[1] == iPl:
			keptShelf += 1
		else:
			unexplained += 1
			if len(ex) < 15:
				ex.append("(%d,%d) live pt%d %s / base pt%d %s" % (p.getX(), p.getY(), live[0], tn(live[1]), b[0], tn(b[1])))
	note("COMPARE at turn %d: %d baseline plots: %d back at the Holocene baseline (type + terrain), %d held, %d changed by others (fx %d), %d now PLAINS (kept shelf = new baseline, kept %s), %d unexplained %s" % (
		GC.getGame().getGameTurn(), len(base), same, held, other, len(fx), keptShelf, repr(r.get("kept"))[:80], unexplained, " ".join(ex)))


def compareTarget():
	# DT's own view: the live map against the rules' target of the dials the MAP holds (rec "map"), on every stored plot
	H = DT()
	r = rec()
	R = H._rules()
	S = H._world(r, tuple(r["map"]))
	M = GC.getMap()
	hold = r.get("hold", {})
	fx = r.get("fx", {})
	ok = held = other = bad = 0
	ex = []
	for i in r.get("base", {}).keys():
		p = M.plotByIndex(i)
		t = R.target(H._ctx, S, i)
		live = (int(p.getPlotType()), p.getTerrainType())
		if live == (t[0], t[1]):
			ok += 1
		elif i in hold:
			held += 1
		elif i in fx:
			other += 1
		else:
			bad += 1
			if len(ex) < 15:
				ex.append("(%d,%d) live pt%d %s / target pt%d %s" % (p.getX(), p.getY(), live[0], tn(live[1]), t[0], tn(t[1])))
	note("COMPARE-TARGET dials %s: %d stored plots: %d at the target, %d held, %d changed by others (fx), %d other %s" % (tuple(r["map"]),
		len(r.get("base", {})), ok, held, other, bad, " ".join(ex)))


def onTurn(iTurn):
	if SV["stage"] == 0:
		return
	try:
		perTurn(iTurn)
	except:
		fail("R13C perTurn")
	r = rec()
	if SV["stage"] == 1:
		k = SV["idx"]
		if k < len(SV["cols"]):
			prev = "T0"
			if k > 0:
				prev = SV["ids"][k - 1]
			if r.get("pulse") is None and not r.get("q") and r.get("ph") == prev:
				grant(SV["cols"][k])
				SV["idx"] = k + 1
		elif r.get("pulse") is None and not r.get("q") and r.get("ph") == "T5":
			SV["t5"] = iTurn
			note("T5 COMPLETE at turn %d (record kept %s); Shelf Plain left on the map %d; plot types so far: %d drowned, %d risen; drownings next to a city %d" % (
				iTurn, r.get("kept") is not None, shelfCount(), SV["drowned"], SV["risen"], SV["viol"]))
			checkCity("T5 complete")
			checkUnits("T5 complete")
			try:
				compareBaseline()
			except:
				fail("R13C compare")
			SV["stage"] = 2
	elif SV["stage"] == 2 and iTurn - SV["t5"] >= int(cfg.get("scn_after", "10")):
		note("END turn %d: %d AI turns after T5 played; Shelf Plain %d; areas %d" % (iTurn, iTurn - SV["t5"], shelfCount(), GC.getMap().getNumAreas()))
		try:
			compareBaseline()
		except:
			fail("R13C compare")
		if cfg.get("scn_save"):
			try:
				GC.getGame().saveGame(cfg["scn_save"])
				note("SAVED %s" % cfg["scn_save"])
			except:
				fail("R13C save")
		SV["stage"] = 3
		finish("R13C done")
