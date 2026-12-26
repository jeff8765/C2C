# Scenario for the bench hook (Python 2.4, tabs): round 13 Stage C8a - decision 34 a: units on DT's MAIN pulse path
# (r13-bench, 2026-12-05; paper content/r13/BENCH_R13.md). Everything in ONE Python call at load on a COPY of the C0
# world-3 save (no turn passes). Player 0 leaves autoplay first (a human seat: DT tells only a human seat).
# Each drowning goes through HzDeepTime._apply(rec, P, item, SA, bHeld) - the function DT's pulse calls per item -
# with an item built as the walk stores them (phase, key, plot, plot type, terrain, feature, kind, from-values);
# after the "turn" HzDeepTime._tellFar() runs as the pulse does after its walk. DT's _message is wrapped in memory to
# count the messages to player 0. Lines "R13D".
#   NEAR   P0 gatherer on A, a barbarian on B beside it, a barbarian stack of 3 on C: A and B drown by the main path
#          (no area rebuild): the gatherer must go to the nearest legal plot (not its city), no hostile pair
#   FAR    P0 group of two on F; every other land plot within 6 rings of F holds a barbarian (no legal plot near): F
#          drowns by the main path: the group goes 7+ plots and P0 is told ONCE (one group)
#   SPIT   a one-plot island with a P0 clubman: its drowning needs an area rebuild -> _apply returns 2 (held), then
#          _apply(..., bHeld True) as the pulse end does
from CvPythonExtensions import *
GC = CyGlobalContext()
RING = [(0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1)]
SV = {"test": [], "used": {}, "msgs": []}


def note(s):
	log("R13D " + s)


def P(x, y):
	m = GC.getMap()
	if x < 0 or y < 0 or x >= m.getGridWidth() or y >= m.getGridHeight():
		return None
	return m.plot(x, y)


def T(s):
	return GC.getInfoTypeForString(s)


def atWar(a, b):
	ta = GC.getPlayer(a).getTeam()
	tb = GC.getPlayer(b).getTeam()
	return ta != tb and GC.getTeam(ta).isAtWar(tb)


def hostileShared():
	M = GC.getMap()
	out = []
	for i in xrange(M.numPlots()):
		p = M.plotByIndex(i)
		if p.getNumUnits() < 2:
			continue
		ow = {}
		for k in xrange(p.getNumUnits()):
			ow[p.getUnit(k).getOwner()] = 1
		ks = ow.keys()
		for a in ks:
			for b in ks:
				if a < b and atWar(a, b):
					out.append("(%d,%d) P%d+P%d" % (p.getX(), p.getY(), a, b))
	return out


def cityNear(x, y, d):
	for dx in xrange(-d, d + 1):
		for dy in xrange(-d, d + 1):
			q = P(x + dx, y + dy)
			if q is not None and q.isCity():
				return 1
	return 0


def okLand(p):
	return p is not None and not p.isWater() and not p.isPeak() and not p.isCity() and p.getNumUnits() == 0 and \
		not SV["used"].has_key((p.getX(), p.getY())) and not cityNear(p.getX(), p.getY(), 2)


def coastal(p):
	for dx, dy in RING:
		q = P(p.getX() + dx, p.getY() + dy)
		if q is not None and q.isWater() and not q.isLake():
			return 1
	return 0


def reserve(p, r):
	for fx in xrange(-r, r + 1):
		for fy in xrange(-r, r + 1):
			SV["used"][(p.getX() + fx, p.getY() + fy)] = 1


def findTriple():
	M = GC.getMap()
	for i in xrange(M.numPlots()):
		a = M.plotByIndex(i)
		if not okLand(a) or not coastal(a) or not not a.wouldRecalculateAreas(3):
			continue
		for dx, dy in RING:
			b = P(a.getX() + dx, a.getY() + dy)
			if not okLand(b) or not coastal(b) or not not b.wouldRecalculateAreas(3):
				continue
			for ex, ey in RING:
				c = P(a.getX() + ex, a.getY() + ey)
				if c is None or (c.getX(), c.getY()) == (b.getX(), b.getY()) or not okLand(c):
					continue
				if max(abs(c.getX() - b.getX()), abs(c.getY() - b.getY())) != 1:
					continue
				for q in (a, b, c):
					reserve(q, 3)
				return a, b, c
	return None


def place(o, names, p, tag):
	k = -1
	for n in names:
		k = T(n)
		if k >= 0:
			break
	u = GC.getPlayer(o).initUnit(k, p.getX(), p.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
	SV["test"].append((o, u.getID(), tag, p.getX(), p.getY()))
	return u


def report(tag, first):
	out = []
	for o, uid, kd, x0, y0 in SV["test"][first:]:
		u = GC.getPlayer(o).getUnit(uid)
		if u is None or u.isDead():
			out.append("%s P%d GONE" % (kd, o))
			continue
		p = u.plot()
		war = [str(p.getUnit(k).getOwner()) for k in xrange(p.getNumUnits()) if atWar(o, p.getUnit(k).getOwner())]
		out.append("%s P%d (%d,%d) -> (%d,%d) dist %d %s%s%s group %d" % (kd, u.getOwner(), x0, y0, u.getX(), u.getY(), max(abs(u.getX() - x0), abs(u.getY() - y0)),
			p.isWater() and "WATER" or "land", p.isCity() and " CITY" or "", war and (" WITH ENEMY P" + ",".join(war)) or "", u.getGroupID()))
	note("%s: %s; hostile pairs on one plot over the map: %s" % (tag, "; ".join(out), hostileShared() or "none"))


def item(p):
	W = GC.getMap().getGridWidth()
	i = p.getY() * W + p.getX()
	return i, ("C8", 0, i, 3, T("TERRAIN_COAST"), -1, "drown", int(p.getPlotType()), p.getTerrainType(), p.getFeatureType())


def drown(DT, rec, Pd, p, bHeld, tag):
	i, it = item(p)
	r = DT._apply(rec, Pd, it, None, bHeld)
	note("%s _apply (%d,%d) bHeld %s -> %s; plot water %s" % (tag, p.getX(), p.getY(), bHeld, r, p.isWater()))
	return r


def onStart():
	try:
		import HzDeepTime
		import SdToolKit
		DT = HzDeepTime
		G = GC.getGame()
		G.setAIAutoPlay(0, 0)
		rec = SdToolKit.sdGetGlobal("Horizons", "deeptime")
		orig = DT._message

		def counted(iPlayer, text, x=-1, y=-1):
			SV["msgs"].append((iPlayer, x, y, text))
			return orig(iPlayer, text, x, y)
		DT._message = counted
		Pd = {"act": 1, "lost": {}}
		M = GC.getMap()
		note("START turn %d; P0 human %s; reshape counting: units on the plot just before the engine call; hostile pairs before: %s" % (
			G.getGameTurn(), GC.getPlayer(0).isHuman(), hostileShared() or "none"))
		# NEAR
		t = findTriple()
		if t is None:
			note("NEAR: no plot triple found")
		else:
			a, b, c = t
			first = len(SV["test"])
			iB = GC.getBARBARIAN_PLAYER()
			place(0, ["UNIT_GATHERER", "UNIT_WORKER"], a, "P0-gatherer")
			place(iB, ["UNIT_CLUBMAN", "UNIT_WARRIOR"], b, "barbarian")
			for q in xrange(3):
				place(iB, ["UNIT_CLUBMAN", "UNIT_WARRIOR"], c, "barb-stack")
			note("NEAR: P0 gatherer on A (%d,%d), barbarian on B (%d,%d), barbarian stack of 3 on C (%d,%d)" % (a.getX(), a.getY(), b.getX(), b.getY(), c.getX(), c.getY()))
			drown(DT, rec, Pd, a, False, "NEAR A")
			drown(DT, rec, Pd, b, False, "NEAR B")
			report("NEAR after", first)
			n = DT._tellFar()
			note("NEAR _tellFar told %d; messages to P0 so far %d" % (n, len([m for m in SV["msgs"] if m[0] == 0])))
		# FAR
		iB = GC.getBARBARIAN_PLAYER()
		f = None
		for i in xrange(M.numPlots()):
			q = M.plotByIndex(i)
			if not okLand(q) or not coastal(q) or not not q.wouldRecalculateAreas(3):
				continue
			land = []
			bad = 0
			for dx in xrange(-6, 7):
				for dy in xrange(-6, 7):
					z = P(q.getX() + dx, q.getY() + dy)
					if z is None or (dx, dy) == (0, 0) or z.isWater():
						continue				# r13_C8a: a peak is a plot DT may use (the group went to one) - blocked too
					if z.isCity() or z.getNumUnits() > 0 or SV["used"].has_key((z.getX(), z.getY())):
						bad = 1
						break
					land.append(z)
				if bad:
					break
			if not bad and 8 <= len(land) <= 60:
				f = (q, land)
				break
		if f is None:
			note("FAR: no plot found (coastal, no area rebuild, 8-60 land plots within 6, none a city or with units)")
		else:
			q, land = f
			# r13_C8a3: the barbarians are NOT at war with player 0 in this save (Python isAtWar False) - a plot with one
			# is legal for DT; the blockers belong to a seat at war with player 0
			iB = -1
			for k in [GC.getBARBARIAN_PLAYER()] + range(GC.getMAX_PLAYERS()):
				if k != 0 and GC.getPlayer(k).isAlive() and atWar(0, k):
					iB = k
					break
			if iB < 0:
				# nobody is at war with player 0 in this save (barbarians and animals included): player 0's team
				# declares war on player 1's team (a test copy) and player 1's units block
				t0 = GC.getPlayer(0).getTeam()
				GC.getTeam(t0).declareWar(GC.getPlayer(1).getTeam(), False, WarPlanTypes.NO_WARPLAN)
				if atWar(0, 1):
					iB = 1
			note("FAR: blockers of P%d (at war with P0 %s; barbarians at war with P0 %s)" % (iB, iB >= 0 and atWar(0, iB), atWar(0, GC.getBARBARIAN_PLAYER())))
			for z in land:
				place(iB, ["UNIT_CLUBMAN", "UNIT_WARRIOR"], z, "blocker")
			first = len(SV["test"])
			u1 = place(0, ["UNIT_CLUBMAN", "UNIT_WARRIOR"], q, "P0-far-1")
			u2 = place(0, ["UNIT_CLUBMAN", "UNIT_WARRIOR"], q, "P0-far-2")
			try:
				u2.joinGroup(u1.getGroup())
			except:
				note("FAR: joinGroup not available")
			note("FAR: P0 group of %d (groups %d / %d) on F (%d,%d); %d barbarians on every other land plot within 6" % (
				u1.getGroup().getNumUnits(), u1.getGroupID(), u2.getGroupID(), q.getX(), q.getY(), len(land)))
			before = {}
			for dx in xrange(-7, 8):
				for dy in xrange(-7, 8):
					z = P(q.getX() + dx, q.getY() + dy)
					if z is not None:
						before[(z.getX(), z.getY())] = (int(z.getPlotType()), z.getTerrainType(), z.getFeatureType(), z.getNumUnits())
			drown(DT, rec, Pd, q, False, "FAR F")
			report("FAR after", first)
			z = u1.plot()
			note("FAR destination (%d,%d) before %s now %s; in the blocked list %s; changed plots within 7: %s" % (z.getX(), z.getY(),
				before.get((z.getX(), z.getY())), (int(z.getPlotType()), z.getTerrainType(), z.getFeatureType(), z.getNumUnits()),
				len([x for x in land if (x.getX(), x.getY()) == (z.getX(), z.getY())]),
				[(k, before[k][:3], (int(P(k[0], k[1]).getPlotType()), P(k[0], k[1]).getTerrainType(), P(k[0], k[1]).getFeatureType())) for k in before.keys()
					if before[k][:3] != (int(P(k[0], k[1]).getPlotType()), P(k[0], k[1]).getTerrainType(), P(k[0], k[1]).getFeatureType())][:12]))
			k0 = len([m for m in SV["msgs"] if m[0] == 0])
			n = DT._tellFar()
			msgs = [m for m in SV["msgs"] if m[0] == 0][k0:]
			note("FAR _tellFar told %d; new messages to P0 %d: %s" % (n, len(msgs), [("(%d,%d)" % (m[1], m[2]), m[3].encode("ascii", "replace")) for m in msgs]))
			for z in land:
				for k in xrange(z.getNumUnits() - 1, -1, -1):
					v = z.getUnit(k)
					if v.getOwner() == iB:
						v.kill(False, -1)
			SV["test"] = [x for x in SV["test"] if x[2] != "blocker"]
		# SPIT
		s = None
		for i in xrange(M.numPlots()):
			q = M.plotByIndex(i)
			if okLand(q) and coastal(q):
				land = [P(q.getX() + dx, q.getY() + dy) for dx, dy in RING]
				land = [x for x in land if x is not None and not x.isWater()]
				if len(land) <= 3 and len([x for x in land if x.getNumUnits() == 0 and not x.isCity() and not x.isPeak()]) == len(land):
					s = (q, land)
					break
		if s is None:
			note("SPIT: no plot found")
		else:
			q, land = s
			for x in land:
				if not x.reshape(3, -1):
					x.setPlotType(PlotTypes.PLOT_OCEAN, False, True)
			M.recalculateAreas()
			first = len(SV["test"])
			place(0, ["UNIT_CLUBMAN", "UNIT_WARRIOR"], q, "P0-spit")
			note("SPIT: (%d,%d) made a one-plot island (%d land neighbours drowned first); P0 clubman on it" % (q.getX(), q.getY(), len(land)))
			r = drown(DT, rec, Pd, q, False, "SPIT main")
			if r == 2:
				drown(DT, rec, Pd, q, True, "SPIT held (pulse end)")
			M.recalculateAreas()
			report("SPIT after", first)
			n = DT._tellFar()
			note("SPIT _tellFar told %d" % n)
		note("MESSAGES to P0 in all: %d; DT skips %s" % (len([m for m in SV["msgs"] if m[0] == 0]), getattr(DT, "_skips", "n/a")))
		DT._message = orig
	except:
		fail("R13D")
	finish("R13D done")
