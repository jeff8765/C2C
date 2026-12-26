# Scenario for the bench hook (Python 2.4, tabs): the engine probes Q1-Q10 of batch DT (round 13 "Deep Time",
# HzDeepTime.py) - see PROBES_DT.md next to this file for the order, the run lines and what to look for.
# Lines start with "DTP"; every check is "DTP PASS ..." / "DTP FAIL ..."; "DTP DONE <probe>" ends each probe.
#   ctl:scenario=<this file>  ctl:scn_dt=<probes, comma separated, e.g. Q6 or Q1,Q2,Q3,Q9>
#   ctl:scn_units=N   Q1: units put on the drowning plots first (0 / 5 / 20)
#   ctl:scn_n=N       Q1 / Q4: plots drowned (default 100); Q1: terrain retiles = 3 x N
#   ctl:scn_turns=N   Q7 / Q10: the turn on which the run reports and ends (Q7 default 50, Q10 default 120)
# Everything happens on the bench's own game (a new game or a COPY of a save that is never saved by this script).
from CvPythonExtensions import *
import time
GC = CyGlobalContext()
OCEAN = PlotTypes.PLOT_OCEAN
LAND = PlotTypes.PLOT_LAND
SV = {"sel": [], "t0": {}, "drowned": [], "cityNear": None, "q10": [], "maint": {}}


def note(s):
	log("DTP " + s)


def ok(name, b, detail=""):
	if b:
		note("PASS %s" % name)
	else:
		note("FAIL %s -- %s" % (name, detail))


def T(s):
	return GC.getInfoTypeForString(s)


def _int(k, d):
	try:
		return int(cfg.get(k, d))
	except:
		return int(d)


def ms(t0):
	return int((time.clock() - t0) * 1000)


def M():
	return GC.getMap()


def act():
	return GC.getGame().getActivePlayer()


def capital(iPlayer):
	c = GC.getPlayer(iPlayer).getCapitalCity()
	if c is None:
		for x in GC.getPlayer(iPlayer).cities():
			return x
		return None
	return c


def ring(x0, y0, r):
	out = []
	for dy in range(-r, r + 1):
		for dx in range(-r, r + 1):
			p = M().plot(x0 + dx, y0 + dy)
			if p is not None:
				out.append(p)
	return out


def saltCardinal(p):
	for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0)):
		q = M().plot(p.getX() + dx, p.getY() + dy)
		if q is not None and q.isWater() and not q.isLake():
			return True
	return False


def landUnitType():
	for s in ("UNIT_WARRIOR", "UNIT_SCOUT", "UNIT_WORKER", "UNIT_GATHERER"):
		u = T(s)
		if u >= 0:
			return u
	for i in range(GC.getNumUnitInfos()):
		if GC.getUnitInfo(i).getDomainType() == int(DomainTypes.DOMAIN_LAND):
			return i
	return -1


def seaCargoType():
	for i in range(GC.getNumUnitInfos()):
		info = GC.getUnitInfo(i)
		if info.getDomainType() == int(DomainTypes.DOMAIN_SEA) and info.getCargoSpace() > 0:
			return i
	return -1


def newUnit(iPlayer, iType, x, y):
	return GC.getPlayer(iPlayer).initUnit(iType, x, y, UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)


def coastTerrain():
	t = T("TERRAIN_COAST")
	if t < 0:
		t = T("TERRAIN_OCEAN")
	return t


def drownPlan(c, n):
	"""up to n land plots near city c that can drown outside-in by reshape (no area rebuild, no city)."""
	plan = []
	seen = {}
	for r in range(1, 16):
		for p in ring(c.getX(), c.getY(), r):
			k = M().plotNum(p.getX(), p.getY())
			if k in seen or p.isWater() or p.isCity() or p.isPeak():
				continue
			if saltCardinal(p) and not p.wouldRecalculateAreas(int(OCEAN)):
				seen[k] = 1
				plan.append(p)
				if len(plan) >= n:
					return plan
	return plan


def unitsOf(iPlayer):
	try:
		return list(GC.getPlayer(iPlayer).units())
	except:
		return []

# ------------------------------------------------------------------ Q6: GameStart, the plot strings, the record


def q6(where):
	p0 = M().plotByIndex(0)
	s = p0.getScriptData()
	n = 0
	for i in range(M().numPlots()):
		if M().plotByIndex(i).getScriptData()[:6] == "HzDT1:":
			n += 1
	rec = None
	try:
		import SdToolKit
		rec = SdToolKit.sdGetGlobal("Horizons", "deeptime")
	except:
		pass
	dt = None
	try:
		import sys
		dt = sys.modules.get("HzDeepTime")
	except:
		pass
	iP = act()
	note("Q6 %s: turn %d, header on plot 0 %s, HzDT1 strings %d, record %s, HzDeepTime loaded %s, units of the active player %d, cities %d"
		% (where, GC.getGame().getGameTurn(), s[:7] == "HzDT1H:", n,
		rec is not None and "v=%s ice=%s base=%d ep=%s q=%s" % (rec.get("v"), rec.get("ice"), len(rec.get("base", {})), rec.get("ep"), rec.get("q")),
		dt is not None, GC.getPlayer(iP).getNumUnits(), GC.getPlayer(iP).getNumCities()))
	if dt is not None:
		ok("Q6 %s: DT activated (with DT installed)" % where, rec is not None and rec.get("v") == 1)
		ok("Q6 %s: no HzDT1 string left once DT activated" % where, rec is None or (n == 0 and s[:7] != "HzDT1H:"), n)

# ------------------------------------------------------------------ Q1: one stage's cost


def q1():
	iP = act()
	c = capital(iP)
	if c is None:
		note("Q1 no city - skipped")
		return
	N = _int("scn_n", 100)
	nU = _int("scn_units", 0)
	plan = drownPlan(c, N)
	note("Q1 %d plots planned near %s (%d, %d); %d units" % (len(plan), c.getName(), c.getX(), c.getY(), nU))
	uType = landUnitType()
	placed = []
	for k in range(min(nU, len(plan))):
		u = newUnit(iP, uType, plan[k].getX(), plan[k].getY())
		if u is not None:
			placed.append(u.getID())
	# 3 x N terrain retiles on land nearby (not drowning, not city): tundra, timed
	tTundra = T("TERRAIN_TUNDRA")
	inPlan = {}
	for p in plan:
		inPlan[M().plotNum(p.getX(), p.getY())] = 1
	ret = []
	for r in range(1, 20):
		for p in ring(c.getX(), c.getY(), r):
			k = M().plotNum(p.getX(), p.getY())
			if k in inPlan or p.isWater() or p.isCity() or p.isPeak():
				continue
			ret.append(p)
			inPlan[k] = 1
			if len(ret) >= 3 * N:
				break
		if len(ret) >= 3 * N:
			break
	t0 = time.clock()
	for p in ret:
		p.setTerrainType(tTundra, True, True)
	tTer = ms(t0)
	cT = coastTerrain()
	nUnits0 = GC.getPlayer(iP).getNumUnits()
	t0 = time.clock()
	done = 0
	refused = 0
	for p in plan:
		if p.reshape(int(OCEAN), cT):
			done += 1
			SV["drowned"].append((p.getX(), p.getY()))
		else:
			refused += 1
	tRe = ms(t0)
	alive = 0
	onLand = 0
	for u in unitsOf(iP):
		if u.getID() in placed:
			alive += 1
			if not u.plot().isWater():
				onLand += 1
	note("Q1 %d setTerrainType in %d ms; %d reshape(OCEAN) in %d ms (%d refused); placed units %d: alive %d, on land %d; player units %d -> %d"
		% (len(ret), tTer, done, tRe, refused, len(placed), alive, onLand, nUnits0, GC.getPlayer(iP).getNumUnits()))
	ok("Q1 every placed unit alive and on land", alive == len(placed) and onLand == alive, "%d / %d / %d" % (len(placed), alive, onLand))
	SV["cityNear"] = (c.getOwner(), c.getID())
	SV["t0"]["q1turn"] = GC.getGame().getGameTurn()
	note("DONE Q1")

# ------------------------------------------------------------------ Q2: reshape(-1, -1) as a refresh


def q2():
	iP = act()
	c = capital(iP)
	if c is None:
		return
	bCoast0 = c.isCoastal(10)
	harb = -1
	for s in ("BUILDING_HARBOR", "BUILDING_HARBOUR", "BUILDING_FISHING_BOATS_HUT"):
		if T(s) >= 0:
			harb = T(s)
			break
	can0 = harb >= 0 and c.canConstruct(harb, False, False, True)
	# drown a plot next to the city if the city is not coastal yet (one reshape), then refresh its neighbours
	if not bCoast0:
		for p in ring(c.getX(), c.getY(), 1):
			if not p.isCity() and not p.isWater() and saltCardinal(p) and not p.wouldRecalculateAreas(int(OCEAN)):
				p.reshape(int(OCEAN), coastTerrain())
				break
	ts = []
	same = 0
	n = 0
	for p in ring(c.getX(), c.getY(), 2):
		if p.isCity():
			continue
		v = (p.getPlotType(), p.getTerrainType(), p.getFeatureType())
		t0 = time.clock()
		r = p.reshape(-1, -1)
		ts.append(int((time.clock() - t0) * 1000000))
		if r and v == (p.getPlotType(), p.getTerrainType(), p.getFeatureType()):
			same += 1
		n += 1
	ts.sort()
	can1 = harb >= 0 and c.canConstruct(harb, False, False, True)
	note("Q2 reshape(-1,-1) on %d plots: %d returned True with nothing changed; median %d us, max %d us; city coastal %s -> %s; can build %s %s -> %s"
		% (n, same, ts[len(ts) // 2], ts[-1], bCoast0, c.isCoastal(10), harb, can0, can1))
	ok("Q2 refresh changes nothing", same == n, "%d of %d" % (same, n))
	note("DONE Q2")

# ------------------------------------------------------------------ Q3: setXY of a transport with cargo, and of one unit of a stack


def q3():
	iP = act()
	c = capital(iP)
	if c is None:
		return
	sType = seaCargoType()
	lType = landUnitType()
	water = None
	for p in ring(c.getX(), c.getY(), 1):
		if p.isWater() and not p.isLake():
			water = p
			break
	far = None
	for r in range(2, 6):
		for p in ring(c.getX(), c.getY(), r):
			if p.isWater() and not p.isLake() and not p.isImpassable() and p.getNumUnits() == 0:
				far = p
				break
		if far is not None:
			break
	if sType < 0 or water is None or far is None or not c.isCoastal(10):
		note("Q3 skipped: sea cargo type %d, water %s, far %s, coastal %s" % (sType, water is not None, far is not None, c.isCoastal(10)))
		return
	ship = newUnit(iP, sType, c.getX(), c.getY())
	cargo = []
	for k in range(min(2, ship.cargoSpace())):
		u = newUnit(iP, lType, c.getX(), c.getY())
		u.setTransportUnit(ship)
		cargo.append(u)
	t0 = time.clock()
	ship.setXY(far.getX(), far.getY(), False, True, False)
	tMove = int((time.clock() - t0) * 1000000)
	follow = 0
	for u in cargo:
		tr = u.getTransportUnit()
		if u.getX() == far.getX() and u.getY() == far.getY() and tr is not None:
			follow += 1
	note("Q3 transport moved by setXY in %d us; cargo %d, followed %d" % (tMove, len(cargo), follow))
	ok("Q3 cargo follows its transport", follow == len(cargo), "%d of %d" % (follow, len(cargo)))
	# a stack of three on one land plot; setXY of ONE with bGroup False
	land = None
	for p in ring(c.getX(), c.getY(), 2):
		if not p.isWater() and not p.isCity() and not p.isPeak() and p.getNumUnits() == 0:
			land = p
			break
	if land is None:
		note("DONE Q3")
		return
	st = []
	for k in range(3):
		st.append(newUnit(iP, lType, c.getX(), c.getY()))
	st[0].setXY(land.getX(), land.getY(), False, True, False)
	stay = 0
	for u in st[1:]:
		if u.getX() == c.getX() and u.getY() == c.getY():
			stay += 1
	note("Q3 stack: one of three moved alone (bGroup False); the other two stayed: %d" % stay)
	ok("Q3 bGroup False moves one unit only", stay == 2 and st[0].getX() == land.getX(), stay)
	note("DONE Q3")

# ------------------------------------------------------------------ Q9 + Q5: the cut-plot path, recalculateAreas


def maint():
	out = {}
	for i in range(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(i)
		if pl.isAlive():
			out[i] = pl.getTotalMaintenance()
	return out


def q5():
	m0 = maint()
	a0 = M().getNumAreas()
	t0 = time.clock()
	M().recalculateAreas()
	t = ms(t0)
	m1 = maint()
	diff = [(i, m0[i], m1.get(i)) for i in m0.keys() if m0[i] != m1.get(i)]
	note("Q5 recalculateAreas on %d x %d in %d ms; areas %d -> %d; players whose maintenance changed: %s"
		% (M().getGridWidth(), M().getGridHeight(), t, a0, M().getNumAreas(), diff))
	ok("Q5 every player's maintenance kept (E2)", not diff, diff)
	SV["maint"] = m1
	note("DONE Q5")


def q9():
	iP = act()
	c = capital(iP)
	cand = None
	best = 99999
	x0 = 0
	y0 = 0
	if c is not None:
		x0 = c.getX()
		y0 = c.getY()
	for i in range(M().numPlots()):
		p = M().plotByIndex(i)
		if p.isWater() or p.isCity() or p.isPeak() or not saltCardinal(p):
			continue
		if p.wouldRecalculateAreas(int(OCEAN)):
			d = abs(p.getX() - x0) + abs(p.getY() - y0)
			if d < best:
				best = d
				cand = p
	if cand is None:
		note("Q9 no plot whose drowning rebuilds the areas - skipped")
		return
	x = cand.getX()
	y = cand.getY()
	u = newUnit(iP, landUnitType(), x, y)
	uid = u.getID()
	a0 = M().getNumAreas()
	m0 = maint()
	# B.3: move the units off by Python, setPlotType without recalculation, terrain, river edges, ONE recalculation
	dest = None
	for dx, dy in ((0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1)):
		q = M().plot(x + dx, y + dy)
		if q is not None and not q.isWater() and not q.isImpassable():
			dest = q
			break
	t0 = time.clock()
	for k in range(cand.getNumUnits() - 1, -1, -1):
		v = cand.getUnit(k)
		if v.isCargo():
			continue
		if dest is None:
			v.kill(False, -1)
		else:
			v.setXY(dest.getX(), dest.getY(), False, True, False)
	cand.setPlotType(OCEAN, False, True)
	cand.setTerrainType(coastTerrain(), False, True)
	if cand.isNOfRiver():
		cand.setNOfRiver(False, CardinalDirectionTypes.NO_CARDINALDIRECTION)
	if cand.isWOfRiver():
		cand.setWOfRiver(False, CardinalDirectionTypes.NO_CARDINALDIRECTION)
	t1 = time.clock()
	M().recalculateAreas()
	tR = ms(t1)
	r = cand.reshape(-1, -1)
	tAll = ms(t0)
	alive = None
	for v in unitsOf(iP):
		if v.getID() == uid:
			alive = v
	m1 = maint()
	diff = [(i, m0[i], m1.get(i)) for i in m0.keys() if m0[i] != m1.get(i)]
	note("Q9 cut plot (%d, %d) %d from the capital: areas %d -> %d; recalculateAreas %d ms, all %d ms; refresh %s; unit %s; maintenance changed %s"
		% (x, y, best, a0, M().getNumAreas(), tR, tAll, r, alive is not None and "at (%d, %d) water %s" % (alive.getX(), alive.getY(), alive.plot().isWater()), diff))
	ok("Q9 the unit moved by Python survives on land", alive is not None and not alive.plot().isWater())
	ok("Q9 the plot is water with its own area", cand.isWater() and cand.area() is not None)
	ok("Q9 wouldRecalculateAreas sane afterwards (the plot back to land would rebuild)", cand.wouldRecalculateAreas(int(LAND)), "")
	ok("Q9 maintenance kept", not diff, diff)
	note("DONE Q9")

# ------------------------------------------------------------------ Q4: pictures of many changes, fog, minimap


def q4():
	iP = act()
	c = capital(iP)
	if c is None:
		return
	plan = drownPlan(c, _int("scn_n", 120))
	for p in plan:
		p.reshape(int(OCEAN), coastTerrain())
	note("Q4 %d plots drowned in one turn near (%d, %d)" % (len(plan), c.getX(), c.getY()))
	look(c.getX(), c.getY(), 0.35)
	shot("q4_live_now")
	wait(3)
	shot("q4_live_3s", False)
	# fogged: a revealed, not visible coast plot of the active team
	iTeam = GC.getPlayer(iP).getTeam()
	fog = None
	for i in range(M().numPlots()):
		p = M().plotByIndex(i)
		if p.isRevealed(iTeam, False) and not p.isVisible(iTeam, False) and not p.isWater() and saltCardinal(p) and not p.isCity():
			fog = p
			break
	if fog is not None:
		n = 0
		for p in ring(fog.getX(), fog.getY(), 2):
			if not p.isWater() and not p.isCity() and saltCardinal(p) and not p.wouldRecalculateAreas(int(OCEAN)):
				if p.reshape(int(OCEAN), coastTerrain()):
					n += 1
		note("Q4 %d fogged plots drowned at (%d, %d)" % (n, fog.getX(), fog.getY()))
		look(fog.getX(), fog.getY(), 0.35)
		shot("q4_fogged")
	note("Q4 then: save as a NEW file by hand or ctl, reload it, picture the same places (q4_reload_*); the minimap is in every frame")
	note("DONE Q4")

# ------------------------------------------------------------------ Q8 (adapted): the forecast overlay


def q8():
	iP = act()
	c = capital(iP)
	E = CyEngine()
	layer = PlotLandscapeLayers.PLOT_LANDSCAPE_LAYER_NUMPAD_HELP
	pts = []
	for r in range(1, 14):
		for p in ring(c.getX(), c.getY(), r):
			pts.append(p)
	pts = pts[:500]
	t0 = time.clock()
	E.clearColoredPlots(layer)
	for k in range(len(pts)):
		col = ("COLOR_BLUE", "COLOR_WHITE", "COLOR_GREEN", "COLOR_YELLOW")[k % 4]
		E.addColoredPlotAlt(pts[k].getX(), pts[k].getY(), PlotStyles.PLOT_STYLE_BOX_FILL, layer, col, 0.35)
	note("Q8 %d coloured plots in %d ms" % (len(pts), ms(t0)))
	look(c.getX(), c.getY(), 0.35)
	shot("q8_overlay")
	try:
		import HzDeepTime
		n = HzDeepTime.overlay(True)
		note("Q8 HzDeepTime.overlay(True) coloured %d plots (0 = nothing forecast now)" % n)
		shot("q8_dt_overlay", False)
	except:
		note("Q8 HzDeepTime not installed - the module overlay not tried")
	note("Q8 by hand: press Alt+Ctrl+F twice in the game (the exe may own the chord: UNVERIFIED) - on, then off")
	note("DONE Q8")

# ------------------------------------------------------------------ Q7: NPC units after N turns; Q10: DT live


def npcCount():
	out = []
	for i in range(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(i)
		if pl.isAlive() and pl.isNPC():
			out.append((i, pl.getNumUnits()))
	return out


def _wrapDT():
	try:
		import HzDeepTime
	except:
		note("Q10 HzDeepTime not installed - skipped")
		return False
	for nm in ("_pulseStep", "_begin", "_context"):
		setattr(HzDeepTime, nm, _timed(getattr(HzDeepTime, nm), nm))
	return True


def _timed(f, nm):
	def wrap(*a, **k):
		t0 = time.clock()
		r = f(*a, **k)
		SV["q10"].append((GC.getGame().getGameTurn(), nm, ms(t0)))
		return r
	return wrap


def q10turn(iTurn):
	"""every 2 turns team 0 gets every tech of the next column: the DLL fires techAcquired, DT schedules."""
	col = SV.setdefault("col", 0)
	if iTurn % 2 == 0 and col < 85:
		col += 1
		SV["col"] = col
		t = GC.getTeam(GC.getPlayer(act()).getTeam())
		for i in range(GC.getNumTechInfos()):
			if GC.getTechInfo(i).getGridX() == col and not t.isHasTech(i):
				t.setHasTech(i, True, act(), False, False)
	try:
		import HzDeepTime
		pl = HzDeepTime.pulseLog
		last = ""
		if pl:
			last = pl[-1]
		mine = [x for x in SV["q10"] if x[0] == iTurn]
		note("Q10 turn %d column %d state %s pulse %s timings %s" % (iTurn, col, HzDeepTime.hzDeepTimeState(), last, mine))
	except:
		pass

# ------------------------------------------------------------------ hooks


def onStart():
	SV["sel"] = [s.strip().upper() for s in cfg.get("scn_dt", "Q6").split(",") if s.strip()]
	note("probes %s" % SV["sel"])
	for q in SV["sel"]:
		try:
			if q == "Q6":
				q6("onStart")
			elif q == "Q1":
				q1()
			elif q == "Q2":
				q2()
			elif q == "Q3":
				q3()
			elif q == "Q5":
				q5()
			elif q == "Q9":
				q9()
			elif q == "Q4":
				q4()
			elif q == "Q8":
				q8()
			elif q == "Q7":
				note("Q7 NPC units at start %s" % npcCount())
			elif q == "Q10":
				_wrapDT()
		except:
			fail("probe %s" % q)


def onPlayerBegin(iPlayer, iTurn):
	if "Q6" in SV["sel"] and iTurn <= 1 and iPlayer == act() and not SV.get("q6b"):
		SV["q6b"] = 1
		q6("first player turn")


def onTurn(iTurn):
	if "Q1" in SV["sel"] or "Q5" in SV["sel"] or "Q9" in SV["sel"]:
		if iTurn <= SV["t0"].get("q1turn", iTurn) + 3:
			note("Q1/Q5/Q9 turn %d done (the bench logs its turn time)" % iTurn)
		m = maint()
		if SV["maint"] and m != SV["maint"]:
			note("Q5 maintenance after turn %d: %s" % (iTurn, m))
	if "Q10" in SV["sel"]:
		q10turn(iTurn)
		if iTurn >= _int("scn_turns", 120):
			note("DONE Q10")
			finish("Q10 done")
	if "Q7" in SV["sel"] and iTurn >= _int("scn_turns", 50):
		note("Q7 NPC units at turn %d: %s" % (iTurn, npcCount()))
		note("DONE Q7")
		finish("Q7 done")
