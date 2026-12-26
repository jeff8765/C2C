# Scenario for the bench hook (Python 2.4, tabs): round 13 review M2 / decision 31, DIRECT (r13-bench, 2026-12-05;
# paper content/r13/BENCH_R13.md). r13_M2b / M2c showed that test units placed a few turns ahead are taken by ordinary
# play (animals, barbarians) before DT reaches their plots; here everything happens inside ONE Python call at load, on a
# COPY of the C0 world-3 save, the way DT's pulse does it (no turn passes in between):
#   ENGINE  the main path of DT's pulse: CyPlot.reshape(OCEAN, -1) (rebuilt15b hzReshape: units moved by the engine) on
#           two neighbouring coastal land plots A / B with a P0 gatherer on A, a barbarian clubman on B and a barbarian
#           stack of 3 on a land plot C beside both
#   DT      DT's own ladder: HzDeepTime._evacuate(rec, plot, index, True) then setPlotType(OCEAN, False, True), the held
#           path, on two more such plots with the same units
#   SPIT    a coastal plot S whose land neighbours are first made ocean (no units on them), a P0 clubman on S, then
#           S.reshape(OCEAN, -1): the unit must go to land elsewhere (no land in reach)
#   after each: every test unit's owner / plot / distance / alive, any plot holding units of two sides at war (the whole
#   map), and DT's "no plot it may enter" line (PythonDbg) if it comes. Lines "R13D".
from CvPythonExtensions import *
GC = CyGlobalContext()
RING = [(0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1)]
SV = {"test": [], "used": {}}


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
					for fx in xrange(-3, 4):
						for fy in xrange(-3, 4):
							SV["used"][(q.getX() + fx, q.getY() + fy)] = 1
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


def report(tag, first):
	out = []
	for o, uid, kd, x0, y0 in SV["test"][first:]:
		u = GC.getPlayer(o).getUnit(uid)
		if u is None or u.isDead():
			out.append("%s P%d GONE" % (kd, o))
			continue
		p = u.plot()
		war = [str(p.getUnit(k).getOwner()) for k in xrange(p.getNumUnits()) if atWar(o, p.getUnit(k).getOwner())]
		out.append("%s P%d (%d,%d) -> (%d,%d) dist %d %s%s" % (kd, u.getOwner(), x0, y0, u.getX(), u.getY(), max(abs(u.getX() - x0), abs(u.getY() - y0)),
			p.isWater() and "WATER" or "land", war and (" WITH ENEMY P" + ",".join(war)) or ""))
	note("%s: %s; hostile pairs on one plot over the map: %s" % (tag, "; ".join(out), hostileShared() or "none"))


def group(tag):
	t = findTriple()
	if t is None:
		note("%s: no plot triple found" % tag)
		return None
	a, b, c = t
	first = len(SV["test"])
	iB = GC.getBARBARIAN_PLAYER()
	place(0, ["UNIT_GATHERER", "UNIT_WORKER"], a, "P0-worker")
	place(iB, ["UNIT_CLUBMAN", "UNIT_WARRIOR"], b, "barbarian")
	for q in xrange(3):
		place(iB, ["UNIT_CLUBMAN", "UNIT_WARRIOR"], c, "barb-stack")
	note("%s: worker P0 on A (%d,%d), barbarian on B (%d,%d), barbarian stack of 3 on C (%d,%d)" % (tag, a.getX(), a.getY(), b.getX(), b.getY(), c.getX(), c.getY()))
	return a, b, c, first


def onStart():
	try:
		import HzDeepTime
		import SdToolKit
		rec = SdToolKit.sdGetGlobal("Horizons", "deeptime")
		M = GC.getMap()
		W = M.getGridWidth()
		note("START turn %d; hostile pairs on one plot before: %s" % (GC.getGame().getGameTurn(), hostileShared() or "none"))
		g = group("ENGINE")
		if g:
			a, b, c, first = g
			ra = a.reshape(3, -1)
			rb = b.reshape(3, -1)
			note("ENGINE reshape(OCEAN) A %s B %s" % (ra, rb))
			report("ENGINE after", first)
		g = group("DT")
		if g:
			a, b, c, first = g
			for q in (a, b):
				i = q.getY() * W + q.getX()
				ok = HzDeepTime._evacuate(rec, q, i, True)
				q.setPlotType(PlotTypes.PLOT_OCEAN, False, True)
				note("DT _evacuate (%d,%d) returned %s; plot now water %s" % (q.getX(), q.getY(), ok, q.isWater()))
			report("DT after", first)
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
			ring2 = 0
			for dx in xrange(-2, 3):
				for dy in xrange(-2, 3):
					z = P(q.getX() + dx, q.getY() + dy)
					if z is not None and not z.isWater() and (dx, dy) != (0, 0):
						ring2 += 1
			first = len(SV["test"])
			place(0, ["UNIT_CLUBMAN", "UNIT_WARRIOR"], q, "P0-spit")
			note("SPIT: (%d,%d) made a one-plot island (%d land neighbours drowned first; land within 2 now %d); P0 clubman on it" % (q.getX(), q.getY(), len(land), ring2))
			r = q.reshape(3, -1)
			if not r:
				i = q.getY() * W + q.getX()
				ok = HzDeepTime._evacuate(rec, q, i, True)
				q.setPlotType(PlotTypes.PLOT_OCEAN, False, True)
				note("SPIT reshape refused (an area rebuild: DT holds such a plot for the pulse end) -> DT's held path: _evacuate %s, setPlotType" % ok)
			else:
				note("SPIT reshape(OCEAN) True")
			M.recalculateAreas()
			report("SPIT after", first)
	except:
		fail("R13D")
	finish("R13D done")
