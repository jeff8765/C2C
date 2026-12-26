# Scenario for the bench hook (Python 2.4, tabs): round 13 Stage C2+ part 2 - review M2 / decision 31 (units never hold
# land) in the game, on a COPY of the C0 world-3 save (turn 114, T1 over; DT DM FD YA DX on the test stage)
# (r13-bench, 2026-12-05; paper content/r13/BENCH_R13.md). The units are placed only when DT's pulse is about to play
# their plots (r13_C2p3 showed units placed 90 turns ahead are lost to ordinary play first):
#   column 9 is given to player 0's team -> T2 is forecast and begins; from its stored walk (P["walk"], items
#   (phase, key, plot, pt, ter, feat, kind)):
#   MAIN  the first two neighbouring drowning items (target water) at least 20 items ahead: when the pulse's position is
#         within 14 items of them, a worker of player 0 on the first, a barbarian on the second, a barbarian stack of 3
#         on a land plot beside the worker (the engine's reshape path moves them)
#   CUT   a drowning item of the pulse's cut list (played on its last turn, DT's own _evacuate ladder): a unit of player
#         0 on it when the main walk has at most 14 items left
#   the test units' moves are used up at their owners' turn begin (they stay put); every _evacuate call is logged; per
#   turn after placing: the test units (alive, plot, MOVED, sharing a plot with a unit at war), hostile pairs that
#   involve a non-NPC seat anywhere on the map
# Lines "R13M".
from CvPythonExtensions import *
GC = CyGlobalContext()
SV = {"stage": 0, "test": [], "main": None, "cut": None, "placedMain": 0, "placedCut": 0, "evac": 0, "done": 0, "t": 0}
RING = [(0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1)]


def note(s):
	log("R13M " + s)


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


def atWar(a, b):
	ta = GC.getPlayer(a).getTeam()
	tb = GC.getPlayer(b).getTeam()
	return ta != tb and GC.getTeam(ta).isAtWar(tb)


def hostileShared():
	M = GC.getMap()
	out = []
	for i in xrange(M.numPlots()):
		p = M.plotByIndex(i)
		n = p.getNumUnits()
		if n < 2:
			continue
		owners = {}
		for k in xrange(n):
			owners[p.getUnit(k).getOwner()] = 1
		ow = owners.keys()
		for a in ow:
			for b in ow:
				if a < b and atWar(a, b) and not (GC.getPlayer(a).isNPC() and GC.getPlayer(b).isNPC()):
					out.append("(%d,%d) P%d+P%d" % (p.getX(), p.getY(), a, b))
	return out


def kind(names):
	for n in names:
		k = T(n)
		if k >= 0:
			return k
	return -1


def cityNear(x, y, d):
	for dx in xrange(-d, d + 1):
		for dy in xrange(-d, d + 1):
			q = P(x + dx, y + dy)
			if q is not None and q.isCity():
				return 1
	return 0


def wrapEvac():
	H = DT()
	orig = H._evacuate

	def evacLogged(r, p, i, toWater):
		before = []
		for k in xrange(p.getNumUnits()):
			u = p.getUnit(k)
			before.append((u.getOwner(), u.getID(), GC.getUnitInfo(u.getUnitType()).getType().replace("UNIT_", "")))
		res = orig(r, p, i, toWater)
		if before:
			after = []
			for o, uid, ty in before:
				u = GC.getPlayer(o).getUnit(uid)
				if u is None or u.isDead():
					after.append("P%d %s %d GONE" % (o, ty, uid))
				else:
					d = max(abs(u.getX() - p.getX()), abs(u.getY() - p.getY()))
					after.append("P%d %s %d -> (%d,%d) dist %d" % (o, ty, uid, u.getX(), u.getY(), d))
			note("EVACUATE turn %d plot (%d,%d) toWater %s: returned %s; %s" % (GC.getGame().getGameTurn(), p.getX(), p.getY(), toWater, res, "; ".join(after)))
		SV["evac"] += 1
		return res
	H._evacuate = evacLogged


def pickMain(Pu):
	M = GC.getMap()
	walk = Pu["walk"]
	pos = Pu.get("pos", 0)
	drown = {}
	for k in xrange(pos + 20, len(walk)):
		it = walk[k]
		if it[3] == 3 and not M.plotByIndex(it[2]).isWater():
			drown[it[2]] = k
	for i, k in drown.items():
		p = M.plotByIndex(i)
		x, y = p.getX(), p.getY()
		if cityNear(x, y, 2) or p.getNumUnits() > 0:
			continue
		for ex, ey in RING:
			q = P(x + ex, y + ey)
			if q is None:
				continue
			j = q.getY() * M.getGridWidth() + q.getX()
			if j not in drown or q.getNumUnits() > 0:
				continue
			for fx, fy in RING:
				s = P(x + fx, y + fy)
				if s is None or s.isWater() or s.isCity() or s.getNumUnits() > 0 or (s.getX(), s.getY()) == (q.getX(), q.getY()):
					continue
				return (i, k, j, drown[j], s.getX(), s.getY())
	return None


def pickCut(Pu):
	M = GC.getMap()
	for it in Pu.get("cut", []) or []:
		if it[3] == 3:
			p = M.plotByIndex(it[2])
			if not p.isWater() and not cityNear(p.getX(), p.getY(), 2) and p.getNumUnits() == 0:
				return it[2]
	return None


def place(o, k, x, y, tag):
	u = GC.getPlayer(o).initUnit(k, x, y, UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
	SV["test"].append((o, u.getID(), tag, x, y))
	return u


def checkTest(tag):
	out = []
	for o, uid, kd, x0, y0 in SV["test"]:
		u = GC.getPlayer(o).getUnit(uid)
		if u is None or u.isDead():
			out.append("%s P%d %d LOST" % (kd, o, uid))
			continue
		p = u.plot()
		share = []
		for k in xrange(p.getNumUnits()):
			v = p.getUnit(k)
			if v.getOwner() != o and atWar(o, v.getOwner()):
				share.append("P%d" % v.getOwner())
		mv = ""
		if (u.getX(), u.getY()) != (x0, y0):
			mv = " MOVED %d" % max(abs(u.getX() - x0), abs(u.getY() - y0))
		out.append("%s P%d at (%d,%d)%s %s%s" % (kd, u.getOwner(), u.getX(), u.getY(), mv, p.isWater() and "water" or "land", share and (" SHARES WITH " + ",".join(share)) or ""))
	note("TEST UNITS %s: %s" % (tag, "; ".join(out)))


def isTest(u):
	try:
		for o, uid, kd, x0, y0 in SV["test"]:
			if u.getOwner() == o and u.getID() == uid:
				return kd
	except:
		pass
	return None


def plotsState():
	if not SV["main"]:
		return ""
	M = GC.getMap()
	i, k, j, k2, sx, sy = SV["main"]
	a = M.plotByIndex(i)
	b = M.plotByIndex(j)
	c = GC.getMap().plot(sx, sy)
	return "worker plot %s, barbarian plot %s, stack plot %s" % (a.isWater() and "water" or "land", b.isWater() and "water" or "land", c.isWater() and "water" or "land")


def evKilled(argsList):
	try:
		u = argsList[0]
		kd = isTest(u)
		if kd:
			att = -1
			try:
				att = int(argsList[1])
			except:
				pass
			note("EVENT unitKilled turn %d: test %s P%d %d at (%d,%d), attacker player %d; %s" % (GC.getGame().getGameTurn(), kd, u.getOwner(), u.getID(), u.getX(), u.getY(), att, plotsState()))
	except:
		fail("R13M evKilled")


def evLost(argsList):
	try:
		u = argsList[0]
		kd = isTest(u)
		if kd:
			note("EVENT unitLost turn %d: test %s P%d %d at (%d,%d); %s" % (GC.getGame().getGameTurn(), kd, u.getOwner(), u.getID(), u.getX(), u.getY(), plotsState()))
	except:
		fail("R13M evLost")


def evCombat(argsList):
	try:
		w, l = argsList[0], argsList[1]
		if isTest(w) or isTest(l):
			note("EVENT combat turn %d: winner P%d %s (%s), loser P%d %s (%s) at (%d,%d)" % (GC.getGame().getGameTurn(), w.getOwner(), GC.getUnitInfo(w.getUnitType()).getType(),
				isTest(w), l.getOwner(), GC.getUnitInfo(l.getUnitType()).getType(), isTest(l), l.getX(), l.getY()))
	except:
		fail("R13M evCombat")


def onStart():
	G = GC.getGame()
	r = rec()
	note("START turn %d ep %s ph %s pulse %s; barbarian player %d" % (G.getGameTurn(), r.get("ep"), r.get("ph"), r.get("pulse") and r["pulse"].get("id"), GC.getBARBARIAN_PLAYER()))
	t = GC.getTeam(GC.getPlayer(0).getTeam())
	n = 0
	for i in xrange(GC.getNumTechInfos()):
		if GC.getTechInfo(i).getGridX() == 9 and not t.isHasTech(i):
			t.setHasTech(i, True, 0, False, False)
			n += 1
	note("GRANT turn %d: %d technologies of column 9" % (G.getGameTurn(), n))
	try:
		wrapEvac()
		import CvEventInterface
		em = CvEventInterface.getEventManager()
		em.addEventHandler("unitKilled", evKilled)
		em.addEventHandler("unitLost", evLost)
		em.addEventHandler("combatResult", evCombat)
	except:
		fail("R13M wrap")
	SV["msg"] = len(DT().msgLog)
	SV["stage"] = 1


def onPlayerBegin(iPlayer, iTurn):
	if iPlayer == 0:
		GC.getGame().setAIAutoPlay(0, 50)
		if SV["test"] and not SV["done"]:
			try:
				checkTest("P0 begin turn %d (after DT's turn start); %s" % (iTurn, plotsState()))
			except:
				fail("R13M p0 check")
	for o, uid, kd, x0, y0 in SV["test"]:
		if o == iPlayer:
			u = GC.getPlayer(o).getUnit(uid)
			if u is not None and not u.isDead():
				try:
					u.finishMoves()
				except:
					pass


def onTurn(iTurn):
	if SV["stage"] == 0 or SV["done"]:
		return
	H = DT()
	r = rec()
	for m in H.msgLog[SV["msg"]:]:
		t = m[2]
		try:
			if isinstance(t, unicode):
				t = t.encode("ascii", "replace")
		except:
			pass
		note("MSG turn %d to P%d: %s" % (m[0], m[1], t))
	SV["msg"] = len(H.msgLog)
	Pu = r.get("pulse")
	M = GC.getMap()
	W = M.getGridWidth()
	iB = GC.getBARBARIAN_PLAYER()
	tgt = cfg.get("scn_pulse", "T3")
	if tgt == "T3" and not SV.get("g12") and r.get("ph") == "T2" and Pu is None and not r.get("q"):
		tm = GC.getTeam(GC.getPlayer(0).getTeam())
		n12 = 0
		for ti in xrange(GC.getNumTechInfos()):
			if GC.getTechInfo(ti).getGridX() == 12 and not tm.isHasTech(ti):
				tm.setHasTech(ti, True, 0, False, False)
				n12 += 1
		SV["g12"] = iTurn
		note("GRANT turn %d: %d technologies of column 12 (T2 over)" % (iTurn, n12))
	if Pu and Pu.get("id") == tgt:
		pos = Pu.get("pos", 0)
		n = len(Pu["walk"])
		if SV["main"] is None:
			SV["main"] = pickMain(Pu) or ()
			SV["cut"] = pickCut(Pu)
			note("PICK turn %d pulse %s pos %d/%d: main %s, cut plot %s (cut list %d items)" % (iTurn, tgt, pos, n, SV["main"], SV["cut"], len(Pu.get("cut", []) or [])))
		if SV["main"] and not SV["placedMain"] and pos >= SV["main"][1] - 14:
			i, k, j, k2, sx, sy = SV["main"]
			a = M.plotByIndex(i)
			b = M.plotByIndex(j)
			place(0, kind(["UNIT_GATHERER", "UNIT_WORKER"]), a.getX(), a.getY(), "worker")
			place(iB, kind(["UNIT_CLUBMAN", "UNIT_WARRIOR"]), b.getX(), b.getY(), "barbarian")
			for q in xrange(3):
				place(iB, kind(["UNIT_CLUBMAN", "UNIT_WARRIOR"]), sx, sy, "enemy-stack")
			SV["placedMain"] = iTurn
			note("PLACED MAIN turn %d pos %d: worker P0 on (%d,%d) item %d, barbarian on (%d,%d) item %d, barbarian stack of 3 on (%d,%d)" % (iTurn, pos, a.getX(), a.getY(), k,
				b.getX(), b.getY(), k2, sx, sy))
		if SV["cut"] is not None and not SV["placedCut"] and pos >= n - 14:
			c = M.plotByIndex(SV["cut"])
			if c.isWater():
				note("cut plot (%d,%d) is water already" % (c.getX(), c.getY()))
				SV["placedCut"] = -1
			else:
				place(0, kind(["UNIT_CLUBMAN", "UNIT_WARRIOR"]), c.getX(), c.getY(), "cut-plot unit")
				SV["placedCut"] = iTurn
				note("PLACED CUT turn %d pos %d/%d: P0 unit on (%d,%d)" % (iTurn, pos, n, c.getX(), c.getY()))
		note("TURN %d pulse %s pos %d/%d" % (iTurn, tgt, pos, n))
	if SV["test"]:
		checkTest("turn %d" % iTurn)
		hs = hostileShared()
		if hs:
			note("HOSTILE (a non-NPC seat involved) share a plot: %s" % " ".join(hs[:10]))
	if r.get("ph") == cfg.get("scn_pulse", "T3") and Pu is None and SV["main"] is not None:
		SV["t"] += 1
		if SV["t"] >= 2:
			note("END turn %d: T2 over; _evacuate calls %d" % (iTurn, SV["evac"]))
			SV["done"] = 1
			finish("R13M done")
