# Scenario for the bench hook (Python 2.4, tabs): round 13 Stage A2 = probes Q1 + Q5 + Q9, then Q2 and Q3
# (ENGINE_MAP_CLIMATE.md "Probes for the bench"), on a COPY of the player's save, every seat on AI autoplay
# (r13-bench, 2026-12-05; paper content\r13\BENCH_R13.md).
#   ctl:loadfile=<copy>  ctl:scenario=<this file>  ctl:scn_stage=2 (turns after the load before the stage)
#   ctl:scn_after=6 (turns played after the stage turn before the run ends)
# The stage runs in BeginGameTurn (the recipe's place): 300 land->land setTerrainType near the cold margin, 100 outside-in
# reshape(PLOT_OCEAN, -1) drownings (80 empty, 15 with 5 units, 5 with 20 units), 3 area cuts via setPlotType(bRecalc
# False) + ONE recalculateAreas (units moved first by setXY), maintenance sums around it; then Q2 (reshape(-1, -1) as a
# cache refresh) and Q3 (setXY of a loaded transport and of an AI stack). Lines start with "R13A2".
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


# ------------------------------------------------------------------ Q1 part 1: terrain near the cold margin
COLDER = {}


def colder(t):
	if not COLDER:
		ice = T("TERRAIN_ICE")
		COLDER[T("TERRAIN_PERMAFROST")] = ice
		COLDER[T("TERRAIN_TUNDRA")] = T("TERRAIN_PERMAFROST")
		COLDER[T("TERRAIN_TAIGA")] = T("TERRAIN_TUNDRA")
		COLDER[ice] = -1
	if t in COLDER:
		return COLDER[t]
	return T("TERRAIN_TAIGA")


def q1Terrain():
	m = GC.getMap()
	cy = (m.getGridHeight() - 1) / 2.0
	cand = []
	for i in xrange(m.numPlots()):
		p = m.plotByIndex(i)
		if p.isWater() or p.isPeak() or p.isCity() or not earth(p):
			continue
		if colder(p.getTerrainType()) < 0:
			continue
		cand.append((-abs(p.getY() - cy), i))
	cand.sort()
	cand = cand[:300]
	nU0 = 0
	for d, i in cand:
		nU0 += m.plotByIndex(i).getNumUnits()
	fDrop = fBack = iDrop = 0
	mx = 0.0
	tr = {}
	t0 = time.clock()
	for d, i in cand:
		a = time.clock()
		p = m.plotByIndex(i)
		old = p.getTerrainType()
		new = colder(old)
		f = p.getFeatureType()
		v = p.getFeatureVariety()
		if f >= 0:
			p.setFeatureType(-1, 0)
		p.setTerrainType(new, True, True)
		if f >= 0:
			if p.canHaveFeature(f):
				p.setFeatureType(f, v)
				fBack += 1
			else:
				fDrop += 1
		imp = p.getImprovementType()
		if imp >= 0 and not p.canHaveImprovement(imp, p.getTeam(), True):
			p.setImprovementType(-1)
			iDrop += 1
		k = "%s>%s" % (tname(old), tname(new))
		tr[k] = tr.get(k, 0) + 1
		dt = time.clock() - a
		if dt > mx:
			mx = dt
	tot = time.clock() - t0
	nU1 = 0
	for d, i in cand:
		nU1 += m.plotByIndex(i).getNumUnits()
	rows = [(abs(d), 0) for d, i in cand]
	note("Q1a %d setTerrainType land->land (feature lifted / put back) in %.3f s = %.2f ms per plot, max %.2f ms; rows from the centre %.1f .. %.1f" % (
		len(cand), tot, 1000.0 * tot / max(1, len(cand)), 1000.0 * mx, rows[-1][0], rows[0][0]))
	note("Q1a features put back %d, dropped %d; improvements dropped %d; units on the plots before %d after %d; changes %s" % (
		fBack, fDrop, iDrop, nU0, nU1, " ".join(["%s %d" % (k, v) for k, v in sorted(tr.items())])))
	return tot


# ------------------------------------------------------------------ Q1 part 2: outside-in drownings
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


def q1Drown():
	m = GC.getMap()
	iU = landUnitType()
	pool = drownPool()
	note("Q1b pool %d flat land plots within 3 cardinal steps of salt water (no city, river, resource); unit type %s; %s" % (
		len(pool), GC.getUnitInfo(iU).getType(), counts()))
	cls = {0: [0, 0.0, 0.0, 0, 0], 5: [0, 0.0, 0.0, 0, 0], 20: [0, 0.0, 0.0, 0, 0]}	# n, total s, max s, units, lost
	cut = []
	done = 0
	ter = {}
	fails = 0
	far = 0
	for rnd in xrange(4):
		prog = False
		for d, i in pool:
			if done >= 100:
				break
			p = m.plotByIndex(i)
			if p.isWater() or p.isCity() or not saltCard(p):
				continue
			if p.wouldRecalculateAreas(OCEAN):
				if i not in cut:
					cut.append(i)
				continue
			want = 0
			if done >= 95:
				want = 20
			elif done >= 80:
				want = 5
			if p.getNumUnits() > 0:
				continue
			ids = []
			if want:
				ids = makeUnits(p, want, iU, "Q1")
			a = time.clock()
			r = p.reshape(OCEAN, -1)
			dt = time.clock() - a
			if not r or not p.isWater():
				fails += 1
				continue
			prog = True
			done += 1
			c = cls[want]
			c[0] += 1
			c[1] += dt
			if dt > c[2]:
				c[2] = dt
			c[3] += len(ids)
			for rec in ids:
				s = unitState(rec)
				if s is None:
					c[4] += 1
				else:
					dd = max(abs(s[0] - rec[2]), abs(s[1] - rec[3]))
					if dd > far:
						far = dd
			k = tname(p.getTerrainType())
			ter[k] = ter.get(k, 0) + 1
		if done >= 100 or not prog:
			break
	tot = 0.0
	for w in (0, 5, 20):
		c = cls[w]
		tot += c[1]
		note("Q1b %2d units per plot: %3d plots, %.3f s total, %.2f ms mean, %.2f ms max; units %d, lost %d" % (
			w, c[0], c[1], 1000.0 * c[1] / max(1, c[0]), 1000.0 * c[2], c[3], c[4]))
	note("Q1b %d drownings in %.3f s (reshape time only); refused / not water %d; set aside (area cut) %d; new terrains %s; farthest unit move %d plots; %s" % (
		done, tot, fails, len(cut), " ".join(["%s %d" % (k, v) for k, v in sorted(ter.items())]), far, counts()))
	return tot, cut


# ------------------------------------------------------------------ Q9 + Q5: three area cuts, ONE recalculation
def findCuts(cut):
	m = GC.getMap()
	out = []
	for i in cut:
		p = m.plotByIndex(i)
		if not p.isWater() and not p.isCity() and p.wouldRecalculateAreas(OCEAN):
			ok = True
			for j in out:
				q = m.plotByIndex(j)
				if max(abs(q.getX() - p.getX()), abs(q.getY() - p.getY())) < 4:
					ok = False
			if ok:
				out.append(i)
		if len(out) >= 3:
			return out, "collected"
	src = "collected %d" % len(out)
	for i in xrange(m.numPlots()):
		if len(out) >= 3:
			break
		p = m.plotByIndex(i)
		if p.isWater() or p.isCity() or p.isPeak() or not earth(p) or not saltCard(p):
			continue
		if p.getBonusType(-1) >= 0 or not p.wouldRecalculateAreas(OCEAN):
			continue
		ok = True
		for j in out:
			q = m.plotByIndex(j)
			if max(abs(q.getX() - p.getX()), abs(q.getY() - p.getY())) < 4:
				ok = False
		if ok:
			out.append(i)
	return out, src + " + searched"


def landSides(p):
	# area ids of the land neighbours
	s = []
	for dx, dy in RING:
		q = P(p.getX() + dx, p.getY() + dy)
		if q is not None and not q.isWater():
			a = q.getArea()
			if a not in s:
				s.append(a)
	return s


def q9Cuts(cut):
	m = GC.getMap()
	iU = landUnitType()
	sel, src = findCuts(cut)
	note("Q9 cut plots (%s): %s" % (src, " ".join(["(%d,%d)%s" % (m.plotByIndex(i).getX(), m.plotByIndex(i).getY(),
		tname(m.plotByIndex(i).getTerrainType())) for i in sel])))
	if not sel:
		return
	plots = [m.plotByIndex(i) for i in sel]
	for k, p in enumerate(plots):
		n = (1, 5, 0)[k % 3]
		if n:
			makeUnits(p, n, iU, "Q9")
	moved = []
	tm = time.clock()
	for p in plots:
		tgt = None
		for dx, dy in RING:
			q = P(p.getX() + dx, p.getY() + dy)
			if q is None or q.isWater() or q.isPeak() or q.isCity():
				continue
			skip = False
			for r in plots:
				if r.getX() == q.getX() and r.getY() == q.getY():
					skip = True
			if skip:
				continue
			tgt = q
			if q.getNumUnits() == 0:
				break
		us = unitsOn(p)
		for iP, iID in us:
			u = GC.getPlayer(iP).getUnit(iID)
			if u is None or tgt is None:
				continue
			u.setXY(tgt.getX(), tgt.getY(), False, True, False)
			moved.append((iP, iID, tgt.getX(), tgt.getY()))
	tm = time.clock() - tm
	bad = 0
	for iP, iID, x, y in moved:
		u = GC.getPlayer(iP).getUnit(iID)
		if u is None or u.isDead() or u.getX() != x or u.getY() != y:
			bad += 1
	note("Q9 units moved off the cut plots by setXY: %d (own-made and any found), %.1f ms; not where sent %d" % (len(moved), 1000.0 * tm, bad))
	sides0 = [landSides(p) for p in plots]
	note("Q9 before: %s; flood fill (water 8 / 4 nb) %d / %d; land-neighbour area ids per cut plot %s" % (
		counts(), floodAreas(True), floodAreas(False), sides0))
	a0, per0 = maint("cached")
	dirtyMaint()
	a1, per1 = maint("fresh")
	tc = time.clock()
	for p in plots:
		p.setPlotType(OCEAN, False, True)
		n = P(p.getX(), p.getY() + 1)
		if n is not None and n.isNOfRiver():
			n.setNOfRiver(False, CardinalDirectionTypes.NO_CARDINALDIRECTION)
		w = P(p.getX() - 1, p.getY())
		if w is not None and w.isWOfRiver():
			w.setWOfRiver(False, CardinalDirectionTypes.NO_CARDINALDIRECTION)
	tc = time.clock() - tc
	tr = time.clock()
	m.recalculateAreas()
	tr = time.clock() - tr
	a2, per2 = maint("cached after")
	dirtyMaint()
	a3, per3 = maint("fresh after")
	diffs = []
	for i in sorted(per1.keys()):
		if per3.get(i, -1) != per1[i]:
			diffs.append("%d:%d>%d" % (i, per1[i], per3.get(i, -1)))
	note("Q5 3 x setPlotType(OCEAN, bRecalc False) + river edges %.1f ms; ONE recalculateAreas %.3f s (map %dx%d)" % (
		1000.0 * tc, tr, m.getGridWidth(), m.getGridHeight()))
	note("Q5 maintenance x100 totals: cached before %d, fresh before %d, cached after %d, fresh after %d (%+d = %+.2f percent); players changed: %s" % (
		a0, a1, a2, a3, a3 - a1, 100.0 * (a3 - a1) / max(1, a1), " ".join(diffs) or "none"))
	note("Q5 per player fresh before / after: %s" % " ".join(["%d:%d/%d" % (i, per1[i], per3.get(i, -1)) for i in sorted(per1.keys())]))
	sides1 = [landSides(p) for p in plots]
	note("Q9 after: %s; flood fill (water 8 / 4 nb) %d / %d; land-neighbour area ids per cut plot %s; cut plots now %s" % (
		counts(), floodAreas(True), floodAreas(False), sides1,
		" ".join(["%s/%s/area %d" % (tname(p.getTerrainType()), ["land", "water"][int(p.isWater())], p.getArea()) for p in plots])))
	lost = 0
	for iP, iID, x, y in moved:
		u = GC.getPlayer(iP).getUnit(iID)
		if u is None or u.isDead():
			lost += 1
	note("Q9 units lost after the recalculation: %d of %d" % (lost, len(moved)))
	tf = time.clock()
	ok = 0
	for p in plots:
		if p.reshape(-1, -1):
			ok += 1
	tf = time.clock() - tf
	note("Q9 refresh reshape(-1,-1) on the 3 cut plots: %d True, %.1f ms" % (ok, 1000.0 * tf))
	# the next stage: wouldRecalculateAreas and one more drowning beside each cut
	res = []
	for p in plots:
		for dx, dy in CARD:
			q = P(p.getX() + dx, p.getY() + dy)
			if q is None or q.isWater() or q.isCity():
				continue
			w = q.wouldRecalculateAreas(OCEAN)
			s = "(%d,%d) would %d" % (q.getX(), q.getY(), int(w))
			if not w and q.getNumUnits() == 0:
				na = m.getNumAreas()
				a = time.clock()
				r = q.reshape(OCEAN, -1)
				s += " reshape %d %.1f ms areas %d>%d" % (int(r), 1000.0 * (time.clock() - a), na, m.getNumAreas())
			res.append(s)
			break
	note("Q9 next stage beside the cuts: %s; %s; flood fill %d / %d" % ("; ".join(res), counts(), floodAreas(True), floodAreas(False)))
	return tr


# ------------------------------------------------------------------ Q2: reshape(-1, -1) refreshes a city's build list
WATB = []


def coastalCount(c):
	if not WATB:
		for i in xrange(GC.getNumBuildingInfos()):
			if GC.getBuildingInfo(i).isWater():
				WATB.append(i)
	ca = li = 0
	for i in WATB:
		if c.canConstruct(i, False, False, False):
			ca += 1
		if c.canConstruct(i, False, False, True):
			li += 1
	return ca, li


def snap(p):
	return (p.getPlotType(), p.getTerrainType(), p.getFeatureType(), p.getFeatureVariety(), p.getImprovementType(),
		p.getRouteType(), p.getBonusType(-1), p.getOwner(), p.getNumUnits(), int(p.isNOfRiver()), int(p.isWOfRiver()), p.getArea())


def q2Site(far):
	m = GC.getMap()
	for i in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(i)
		if not pl.isAlive():
			continue
		for c in pl.cities():
			cp = c.plot()
			if c.isCoastal(1) or not earth(cp):
				continue
			bad = False
			for f in far:
				if max(abs(f[0] - cp.getX()), abs(f[1] - cp.getY())) < 9:
					bad = True
			if bad:
				continue
			L = R = None
			for dx, dy in RING:
				q = P(cp.getX() + dx, cp.getY() + dy)
				if q is None or q.isWater() or q.isCity() or q.isPeak() or q.isHills():
					continue
				if L is None and q.getNumUnits() == 0 and not q.isRiver() and q.getBonusType(-1) < 0 and not q.wouldRecalculateAreas(OCEAN):
					L = q
				elif R is None and q.getNumUnits() == 0:
					R = q
			if L is not None and R is not None:
				return c, L, R
	return None


def q2():
	A = q2Site([])
	if A is None:
		note("Q2 no land-locked city with a free flat neighbour found")
		return
	B = q2Site([(A[0].getX(), A[0].getY())])
	rows = []
	for tag, site in (("A", A), ("B", B)):
		if site is None:
			continue
		c, L, R = site
		ca0, li0 = coastalCount(c)
		a = time.clock()
		L.setPlotType(OCEAN, True, True)
		dt = time.clock() - a
		ca1, li1 = coastalCount(c)
		rows.append([tag, c, L, R, ca0, li0, ca1, li1, dt])
		note("Q2 city %s %s (%d,%d) owner %d: 1-plot water at (%d,%d) by setPlotType(OCEAN, True, True) %.1f ms -> %s, isCoastal(1) %d; coastal buildings cached/live %d/%d -> %d/%d; queue %d" % (
			tag, c.getName(), c.getX(), c.getY(), c.getOwner(), L.getX(), L.getY(), 1000.0 * dt, tname(L.getTerrainType()),
			int(c.isCoastal(1)), ca0, li0, ca1, li1, c.getOrderQueueLength()))
	if not rows:
		return
	r = rows[0]
	c, R = r[1], r[3]
	s0 = snap(R)
	a = time.clock()
	ok = R.reshape(-1, -1)
	dt = time.clock() - a
	s1 = snap(R)
	ca2, li2 = coastalCount(c)
	note("Q2 A: reshape(-1,-1) on (%d,%d) returned %s in %.2f ms; plot unchanged %s; coastal cached/live now %d/%d (was %d/%d stale)" % (
		R.getX(), R.getY(), ok, 1000.0 * dt, s0 == s1, ca2, li2, r[6], r[7]))
	if s0 != s1:
		note("Q2 A plot snapshot before %s after %s" % (s0, s1))
	if len(rows) > 1:
		b = rows[1]
		ca3, li3 = coastalCount(b[1])
		note("Q2 B (control, no refresh): coastal cached/live %d/%d" % (ca3, li3))
	SV["q2"] = [(x[0], x[1].getX(), x[1].getY()) for x in rows]


def q2Next(iTurn):
	if not SV["q2"]:
		return
	for tag, x, y in SV["q2"]:
		cp = P(x, y)
		c = None
		if cp is not None and cp.isCity():
			c = cp.getPlotCity()
		if c is None:
			note("Q2 next turn %d: city %s gone" % (iTurn, tag))
			continue
		ca, li = coastalCount(c)
		qs = []
		for k in xrange(c.getOrderQueueLength()):
			o = c.getOrderFromQueue(k)
			qs.append("%d:%d" % (int(o.eOrderType), o.iData1))
		note("Q2 next turn %d: city %s coastal cached/live %d/%d (after its doTurn); queue %s" % (iTurn, tag, ca, li, " ".join(qs)))


# ------------------------------------------------------------------ Q3: setXY of a loaded transport and of a stack
def q3():
	m = GC.getMap()
	iS = shipType()
	iU = landUnitType()
	if iS < 0:
		note("Q3 no cargo ship type found")
	else:
		W1 = W2 = None
		for i in xrange(m.numPlots()):
			p = m.plotByIndex(i)
			if not salt(p) or not earth(p) or p.getNumUnits() > 0 or p.isImpassable():
				continue
			q = P(p.getX() + 3, p.getY())
			if q is not None and salt(q) and q.getNumUnits() == 0 and q.getArea() == p.getArea() and not q.isImpassable():
				W1, W2 = p, q
				break
		if W1 is None:
			note("Q3 no water pair found")
		else:
			pl = GC.getPlayer(0)
			ship = pl.initUnit(iS, W1.getX(), W1.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
			SV["made"].append((0, ship.getID(), W1.getX(), W1.getY(), "Q3"))
			cargo = []
			for k in xrange(2):
				u = pl.initUnit(iU, W1.getX(), W1.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
				SV["made"].append((0, u.getID(), W1.getX(), W1.getY(), "Q3"))
				u.setTransportUnit(ship, True)
				cargo.append(u.getID())
			st0 = []
			for iID in cargo:
				u = pl.getUnit(iID)
				st0.append("%d cargo %d at (%d,%d)" % (iID, int(u.isCargo()), u.getX(), u.getY()))
			note("Q3 ship %s id %d at (%d,%d) cargo %d; land units %s" % (GC.getUnitInfo(iS).getType(), ship.getID(), W1.getX(), W1.getY(),
				ship.getCargo(), "; ".join(st0)))
			a = time.clock()
			ship.setXY(W2.getX(), W2.getY(), False, True, False)
			dt = time.clock() - a
			st1 = []
			okc = 0
			for iID in cargo:
				u = pl.getUnit(iID)
				if u is None or u.isDead():
					st1.append("%d GONE" % iID)
					continue
				t = u.getTransportUnit()
				tid = -1
				if t is not None and not u.isDead() and u.isCargo():
					tid = t.getID()
				st1.append("%d cargo %d transport %d at (%d,%d)" % (iID, int(u.isCargo()), tid, u.getX(), u.getY()))
				if u.getX() == W2.getX() and u.getY() == W2.getY() and u.isCargo():
					okc += 1
			ship2 = pl.getUnit(ship.getID())
			note("Q3 transport setXY -> (%d,%d) %.2f ms: ship at (%d,%d) cargo %d; land units %s; cargo followed %d of 2" % (
				W2.getX(), W2.getY(), 1000.0 * dt, ship2.getX(), ship2.getY(), ship2.getCargo(), "; ".join(st1), okc))
	# a stack: an existing AI group of 3+ land units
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
			tgt = None
			for dx, dy in RING:
				q = P(hp.getX() + dx, hp.getY() + dy)
				if q is not None and not q.isWater() and not q.isPeak() and not q.isCity() and q.getNumUnits() == 0 and q.getArea() == hp.getArea() and not q.isImpassable():
					tgt = q
					break
			if tgt is not None:
				grp = (i, g, h, tgt)
				break
		if grp is not None:
			break
	if grp is None:
		note("Q3 no AI group of 3+ land units with a free neighbour found")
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
	h.setXY(tgt.getX(), tgt.getY(), True, True, False)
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
	note("Q3 stack: player %d group %d of %d units (head %s) at (%d,%d) setXY(bGroup True) -> (%d,%d) %.2f ms: %d of %d units arrived; group ids after %s" % (
		iP, gid, len(mem), GC.getUnitInfo(h.getUnitType()).getType(), hp.getX(), hp.getY(), tgt.getX(), tgt.getY(), 1000.0 * dt, okm, len(mem), gids))


def killMade():
	n = 0
	for rec in SV["made"]:
		u = GC.getPlayer(rec[0]).getUnit(rec[1])
		if u is not None and not u.isDead():
			u.kill(False, -1)
			n += 1
	note("killed %d of the %d units made by the probes; %s" % (n, len(SV["made"]), counts()))


def stage(iTurn):
	note("STAGE turn %d begins; %s; flood fill (water 8 / 4 nb) %d / %d" % (iTurn, counts(), floodAreas(True), floodAreas(False)))
	t0 = time.clock()
	ta = q1Terrain()
	tb, cut = q1Drown()
	tr = q9Cuts(cut)
	ts = time.clock() - t0
	note("STAGE total %.3f s (terrain %.3f, drownings %.3f, recalculation %s)" % (ts, ta, tb, tr))
	for nm, fn in (("Q2", q2), ("Q3", q3)):
		try:
			fn()
		except:
			fail("R13A2 " + nm)
	killMade()


def onStart():
	G = GC.getGame()
	SV["t0"] = G.getGameTurn()
	SV["stage"] = SV["t0"] + int(cfg.get("scn_stage", "2"))
	SV["end"] = SV["stage"] + int(cfg.get("scn_after", "6"))
	m = GC.getMap()
	note("START turn %d map %dx%d %s ocean min area %d; stage at turn %d, end at %d; %s" % (SV["t0"], m.getGridWidth(), m.getGridHeight(),
		m.getMapScriptName(), GC.getWorldInfo(m.getWorldSize()).getOceanMinAreaSize(), SV["stage"], SV["end"], counts()))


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
			fail("R13A2 stage")
	elif iTurn == SV["stage"] + 1:
		try:
			q2Next(iTurn)
		except:
			fail("R13A2 q2Next")
	if iTurn > SV["stage"]:
		note("TURN %d %s" % (iTurn, counts()))
	if iTurn >= SV["end"]:
		SV["t0"] = None
		finish("R13A2 done")
