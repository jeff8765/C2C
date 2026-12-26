# Scenario for the bench hook (Python 2.4, tabs): round 13 Stage A2b - where the A2 stage time goes (see the block below).
# r13-bench 2026-12-05; paper content/r13\BENCH_R13.md. Helpers copied from r13_A2_stage.py.
from CvPythonExtensions import *
import time
GC = CyGlobalContext()
SV = {"t0": None, "stage": None, "q2": None, "made": [], "end": None}
CARD = [(0, 1), (1, 0), (0, -1), (-1, 0)]
RING = [(0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1)]
OCEAN = PlotTypes.PLOT_OCEAN


def note(s):
	log("R13A2 " + s)


def T(s):
	return GC.getInfoTypeForString(s)


def P(x, y):
	m = GC.getMap()
	if x < 0 or y < 0 or x >= m.getGridWidth() or y >= m.getGridHeight():
		return None
	return m.plot(x, y)


def tname(t):
	if t < 0:
		return "-"
	return GC.getTerrainInfo(t).getType().replace("TERRAIN_", "")


def earth(p):
	m = GC.getMap()
	cx = (m.getGridWidth() - 1) / 2.0
	cy = (m.getGridHeight() - 1) / 2.0
	r = 0.29 * m.getGridWidth()
	dx = p.getX() - cx
	dy = p.getY() - cy
	return dx * dx + dy * dy <= r * r


def salt(q):
	return q is not None and q.isWater() and not q.isLake()


def saltCard(p):
	for dx, dy in CARD:
		if salt(P(p.getX() + dx, p.getY() + dy)):
			return True
	return False


def landUnitType():
	for s in ("UNIT_WARRIOR", "UNIT_CLUBMAN", "UNIT_STONE_THROWER", "UNIT_SPEARMAN", "UNIT_WORKER", "UNIT_GATHERER"):
		if T(s) >= 0:
			return T(s)
	for i in xrange(GC.getNumUnitInfos()):
		if GC.getUnitInfo(i).getDomainType() == DomainTypes.DOMAIN_LAND:
			return i
	return -1


def shipType():
	for s in ("UNIT_GALLEY", "UNIT_TRIREME", "UNIT_KNARR", "UNIT_CARAVEL", "UNIT_TRANSPORT"):
		if T(s) >= 0 and GC.getUnitInfo(T(s)).getCargoSpace() >= 2:
			return T(s)
	best = -1
	bc = 10 ** 9
	for i in xrange(GC.getNumUnitInfos()):
		u = GC.getUnitInfo(i)
		if u.getDomainType() != DomainTypes.DOMAIN_SEA or u.getCargoSpace() < 2:
			continue
		ok = True
		try:
			if u.getSpecialCargo() >= 0:
				ok = False
		except:
			pass
		try:
			if u.getDomainCargo() not in (-1, int(DomainTypes.DOMAIN_LAND)):
				ok = False
		except:
			pass
		c = u.getProductionCost()
		if ok and c > 0 and c < bc:
			best = i
			bc = c
	return best


def unitOwner(p):
	o = p.getOwner()
	if o >= 0 and o < GC.getMAX_PC_PLAYERS() and GC.getPlayer(o).isAlive():
		return o
	return 0


def makeUnits(p, n, iType, tag):
	iP = unitOwner(p)
	pl = GC.getPlayer(iP)
	ids = []
	for k in xrange(n):
		u = pl.initUnit(iType, p.getX(), p.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
		ids.append((iP, u.getID(), p.getX(), p.getY(), tag))
	SV["made"].extend(ids)
	return ids


def unitState(rec):
	iP, iID = rec[0], rec[1]
	u = GC.getPlayer(iP).getUnit(iID)
	if u is None:
		return None
	if u.isDead():
		return None
	return (u.getX(), u.getY())


def unitsOn(p):
	out = []
	for i in xrange(p.getNumUnits()):
		u = p.getUnit(i)
		out.append((u.getOwner(), u.getID()))
	return out


def counts():
	m = GC.getMap()
	nU = 0
	for i in xrange(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(i)
		if pl.isAlive():
			nU += pl.getNumUnits()
	return "land plots %d, areas %d (land %d), units %d" % (m.getLandPlots(), m.getNumAreas(), m.getNumLandAreas(), nU)


def maint(tag):
	tot = 0
	per = {}
	for i in xrange(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(i)
		if not pl.isAlive() or pl.getNumCities() == 0:
			continue
		s = 0
		for c in pl.cities():
			s += c.getMaintenanceTimes100()
		tot += s
		per[i] = s
	return tot, per


def dirtyMaint():
	# CvCity::setPopulation marks the owner's maintenance dirty (r12 P4 recipe)
	for i in xrange(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(i)
		if not pl.isAlive() or pl.getNumCities() == 0:
			continue
		for c in pl.cities():
			c.changePopulation(1)
			c.changePopulation(-1)
			break


def floodAreas(diagWater):
	# independent area count: land 8-neighbour; water 8- or 4-neighbour
	m = GC.getMap()
	W = m.getGridWidth()
	H = m.getGridHeight()
	n = W * H
	seen = [0] * n
	wat = [0] * n
	for i in xrange(n):
		wat[i] = int(m.plotByIndex(i).isWater())
	k = 0
	for s in xrange(n):
		if seen[s]:
			continue
		k += 1
		seen[s] = 1
		st = [s]
		w = wat[s]
		nb = RING
		if w and not diagWater:
			nb = CARD
		while st:
			i = st.pop()
			x = i % W
			y = i // W
			for dx, dy in nb:
				xx = x + dx
				yy = y + dy
				if xx < 0 or yy < 0 or xx >= W or yy >= H:
					continue
				j = yy * W + xx
				if not seen[j] and wat[j] == w:
					seen[j] = 1
					st.append(j)
	return k




# ================================================================== A2b: where the stage time goes (r13-bench, 2026-12-05)
# Same save copy, stage in BeginGameTurn of load turn +2. Lines "R13A2 B...".
#   B1 setTerrainType land->land: polar vs temperate plots, bGfx False vs True, with / without a city within 3
#   B2 setFeatureType(-1) and back alone (plots with a feature, terrain untouched)
#   B3 drowning: reshape(OCEAN, -1) vs setPlotType(OCEAN, True, False) vs setPlotType(OCEAN, True, True), split by
#      "a city within 3" (reshape refreshes the cities within 3)
#   B4 Q9 again: one cut, units moved TWO plots away, recalculation, then reshape drownings beside the cut
#   B5 Q3 stack again: every member setXY(bGroup True)
def cityNear(p, r):
	for dx in xrange(-r, r + 1):
		for dy in xrange(-r, r + 1):
			q = P(p.getX() + dx, p.getY() + dy)
			if q is not None and q.isCity():
				return True
	return False


def statLine(tag, xs):
	if not xs:
		return "%s n 0" % tag
	xs = list(xs)
	xs.sort()
	return "%s n %d mean %.2f ms median %.2f max %.2f" % (tag, len(xs), 1000.0 * sum(xs) / len(xs), 1000.0 * xs[len(xs) // 2], 1000.0 * xs[-1])


def b1():
	m = GC.getMap()
	cy = (m.getGridHeight() - 1) / 2.0
	pol = []
	tem = []
	for i in xrange(m.numPlots()):
		p = m.plotByIndex(i)
		if p.isWater() or p.isPeak() or p.isCity() or not earth(p) or p.getFeatureType() >= 0:
			continue
		t = p.getTerrainType()
		d = abs(p.getY() - cy)
		if t in (T("TERRAIN_PERMAFROST"), T("TERRAIN_TUNDRA")) and d > 30:
			pol.append(i)
		elif t in (T("TERRAIN_GRASSLAND"), T("TERRAIN_PLAINS")) and d < 20:
			tem.append(i)
	res = {}
	for nm, lst in (("polar", pol[:80]), ("temperate", tem[:200])):
		for k, i in enumerate(lst):
			p = m.plotByIndex(i)
			g = k % 2 == 1
			near = cityNear(p, 3)
			old = p.getTerrainType()
			new = T("TERRAIN_ICE")
			if nm == "temperate":
				new = T("TERRAIN_TAIGA")
			a = time.clock()
			p.setTerrainType(new, True, g)
			dt = time.clock() - a
			key = "%s gfx %d city3 %d" % (nm, int(g), int(near))
			res.setdefault(key, []).append(dt)
	for k in sorted(res.keys()):
		note("B1 setTerrainType " + statLine(k, res[k]))


def b2():
	m = GC.getMap()
	xs = {}
	n = 0
	for i in xrange(m.numPlots()):
		if n >= 60:
			break
		p = m.plotByIndex(i)
		f = p.getFeatureType()
		if p.isWater() or p.isCity() or f < 0 or not earth(p):
			continue
		n += 1
		near = cityNear(p, 4)
		v = p.getFeatureVariety()
		a = time.clock()
		p.setFeatureType(-1, 0)
		d1 = time.clock() - a
		a = time.clock()
		p.setFeatureType(f, v)
		d2 = time.clock() - a
		xs.setdefault("remove city4 %d" % int(near), []).append(d1)
		xs.setdefault("put back city4 %d" % int(near), []).append(d2)
	for k in sorted(xs.keys()):
		note("B2 setFeatureType " + statLine(k, xs[k]))


def b3():
	m = GC.getMap()
	pool = drownPool()
	xs = {}
	ways = ["reshape", "setPlotType gfx 0", "setPlotType gfx 1"]
	n = 0
	for d, i in pool:
		if n >= 90:
			break
		p = m.plotByIndex(i)
		if p.isWater() or p.isCity() or p.getNumUnits() > 0 or not saltCard(p) or p.wouldRecalculateAreas(OCEAN):
			continue
		w = ways[n % 3]
		near = cityNear(p, 3)
		a = time.clock()
		if w == "reshape":
			p.reshape(OCEAN, -1)
		elif w == "setPlotType gfx 0":
			p.setPlotType(OCEAN, True, False)
		else:
			p.setPlotType(OCEAN, True, True)
		dt = time.clock() - a
		if not p.isWater():
			continue
		n += 1
		xs.setdefault("%s city3 %d" % (w, int(near)), []).append(dt)
	for k in sorted(xs.keys()):
		note("B3 drown " + statLine(k, xs[k]))
	note("B3 after: %s; flood fill (water 8 / 4 nb) %d / %d" % (counts(), floodAreas(True), floodAreas(False)))


def b4():
	m = GC.getMap()
	iU = landUnitType()
	sel = None
	for i in xrange(m.numPlots()):
		p = m.plotByIndex(i)
		if p.isWater() or p.isCity() or p.isPeak() or not earth(p) or not saltCard(p) or p.getBonusType(-1) >= 0:
			continue
		if p.getNumUnits() == 0 and p.wouldRecalculateAreas(OCEAN):
			sel = p
			break
	if sel is None:
		note("B4 no cut plot found")
		return
	makeUnits(sel, 3, iU, "B4")
	# two plots away, land, not a city
	tgt = None
	for dx in (-2, -1, 0, 1, 2):
		for dy in (-2, -1, 0, 1, 2):
			if max(abs(dx), abs(dy)) != 2:
				continue
			q = P(sel.getX() + dx, sel.getY() + dy)
			if tgt is None and q is not None and not q.isWater() and not q.isPeak() and not q.isCity():
				tgt = q
	us = unitsOn(sel)
	for iP, iID in us:
		GC.getPlayer(iP).getUnit(iID).setXY(tgt.getX(), tgt.getY(), False, True, False)
	note("B4 cut (%d,%d): %d units moved to (%d,%d); before %s; land-neighbour areas %s" % (sel.getX(), sel.getY(), len(us), tgt.getX(), tgt.getY(),
		counts(), landSides(sel)))
	sel.setPlotType(OCEAN, False, True)
	a = time.clock()
	m.recalculateAreas()
	note("B4 recalculateAreas %.3f s; after %s; flood fill %d / %d; land-neighbour areas %s" % (time.clock() - a, counts(), floodAreas(True), floodAreas(False),
		landSides(sel)))
	lost = 0
	for iP, iID in us:
		u = GC.getPlayer(iP).getUnit(iID)
		if u is None or u.isDead():
			lost += 1
	res = []
	for dx, dy in CARD:
		q = P(sel.getX() + dx, sel.getY() + dy)
		if q is None or q.isWater() or q.isCity() or q.getNumUnits() > 0:
			continue
		w = q.wouldRecalculateAreas(OCEAN)
		s = "(%d,%d) would %d" % (q.getX(), q.getY(), int(w))
		if not w:
			na = m.getNumAreas()
			a = time.clock()
			r = q.reshape(OCEAN, -1)
			s += " reshape %d %.1f ms water %d areas %d>%d" % (int(r), 1000.0 * (time.clock() - a), int(q.isWater()), na, m.getNumAreas())
		res.append(s)
	note("B4 units lost %d of %d; next stage beside the cut: %s; flood fill %d / %d" % (lost, len(us), "; ".join(res) or "no free land neighbour",
		floodAreas(True), floodAreas(False)))


def b5():
	grp = None
	for i in xrange(1, GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(i)
		if not pl.isAlive():
			continue
		for g in pl.groups():
			if g.getNumUnits() < 3:
				continue
			h = g.getHeadUnit()
			if h is None or h.getDomainType() != DomainTypes.DOMAIN_LAND:
				continue
			hp = h.plot()
			if hp.isWater():
				continue
			for dx, dy in RING:
				q = P(hp.getX() + dx, hp.getY() + dy)
				if q is not None and not q.isWater() and not q.isPeak() and not q.isCity() and q.getNumUnits() == 0 and q.getArea() == hp.getArea() and not q.isImpassable():
					grp = (i, g, h, q)
					break
			if grp is not None:
				break
		if grp is not None:
			break
	if grp is None:
		note("B5 no group found")
		return
	iP, g, h, tgt = grp
	gid = h.getGroupID()
	hp = h.plot()
	mem = []
	for k in xrange(hp.getNumUnits()):
		u = hp.getUnit(k)
		if u.getOwner() == iP and u.getGroupID() == gid:
			mem.append(u.getID())
	pl = GC.getPlayer(iP)
	a = time.clock()
	for iID in mem:
		pl.getUnit(iID).setXY(tgt.getX(), tgt.getY(), True, True, False)
	dt = time.clock() - a
	okm = 0
	gids = []
	for iID in mem:
		u = pl.getUnit(iID)
		if u is None or u.isDead():
			continue
		if u.getX() == tgt.getX() and u.getY() == tgt.getY():
			okm += 1
		if u.getGroupID() not in gids:
			gids.append(u.getGroupID())
	ng = pl.getSelectionGroup(gid)
	nn = -1
	try:
		nn = ng.getNumUnits()
	except:
		pass
	note("B5 stack: player %d group %d of %d units at (%d,%d), EVERY member setXY(bGroup True) -> (%d,%d) %.2f ms: %d of %d arrived; group ids after %s; group size now %d" % (
		iP, gid, len(mem), hp.getX(), hp.getY(), tgt.getX(), tgt.getY(), 1000.0 * dt, okm, len(mem), gids, nn))


def stage(iTurn):
	note("B STAGE turn %d begins; %s" % (iTurn, counts()))
	for nm, fn in (("B1", b1), ("B2", b2), ("B3", b3), ("B4", b4), ("B5", b5)):
		a = time.clock()
		try:
			fn()
		except:
			fail("R13A2 " + nm)
		note("%s took %.2f s" % (nm, time.clock() - a))
	killMade()


def onStart():
	G = GC.getGame()
	SV["t0"] = G.getGameTurn()
	SV["stage"] = SV["t0"] + int(cfg.get("scn_stage", "2"))
	SV["end"] = SV["stage"] + int(cfg.get("scn_after", "2"))
	note("B START turn %d; stage at %d, end at %d; %s" % (SV["t0"], SV["stage"], SV["end"], counts()))


def onPlayerBegin(iPlayer, iTurn):
	if iPlayer == 0:
		GC.getGame().setAIAutoPlay(0, 50)


def onTurn(iTurn):
	if SV["t0"] is None:
		return
	if iTurn == SV["stage"]:
		try:
			stage(iTurn)
		except:
			fail("R13A2 B stage")
	if iTurn >= SV["end"]:
		SV["t0"] = None
		finish("R13A2 B done")


# Q1 helpers needed by b3 (copied from r13_A2_stage.py)
def drownPool():
	m = GC.getMap()
	W = m.getGridWidth()
	dist = {}
	front = []
	for i in xrange(m.numPlots()):
		p = m.plotByIndex(i)
		if p.isWater() or not earth(p):
			continue
		if saltCard(p):
			dist[i] = 1
			front.append(i)
	for d in (2, 3):
		nxt = []
		for i in front:
			x = i % W
			y = i // W
			for dx, dy in CARD:
				q = P(x + dx, y + dy)
				if q is None or q.isWater():
					continue
				j = q.getY() * W + q.getX()
				if j not in dist:
					dist[j] = d
					nxt.append(j)
		front = nxt
	pool = []
	for i, d in dist.items():
		p = m.plotByIndex(i)
		if not p.isFlatlands() or p.isCity() or p.isRiver() or p.getBonusType(-1) >= 0:
			continue
		pool.append((d, i))
	pool.sort()
	return pool


def landSides(p):
	s = []
	for dx, dy in RING:
		q = P(p.getX() + dx, p.getY() + dy)
		if q is not None and not q.isWater():
			a = q.getArea()
			if a not in s:
				s.append(a)
	return s


def killMade():
	n = 0
	for rec in SV["made"]:
		u = GC.getPlayer(rec[0]).getUnit(rec[1])
		if u is not None and not u.isDead():
			u.kill(False, -1)
			n += 1
	note("killed %d of the %d units made by the probes; %s" % (n, len(SV["made"]), counts()))
