# Stage P run A (Python 2.4, tabs; r13-bench 2026-12-06): pictures on a copy of bench\saves\D\D2_T40 (the INSTALLED
# game, Ice Age, Giant C2C_Sol, turn 40, the player's setup), P0 human, autoplay off. Lines "R13P ...".
#   P2  ice sheet + sea ice, Shelf Plain seams, P0's capital and ring (play zoom / far zoom), the globe view, the hover
#       text of a Shelf Plain plot (guarded GLIDE through input13.py), Woolly Rhinoceros / Irish Elk if any
#   P4  the forecast overlay (DT.overlay, = Alt+Ctrl+F) around the city with the most held (cyan) plots; World tab
#   P3  Ohalo II in P0's capital build queue (prereq granted) + the city screen, its splash; the question popup LAST
#   P7  (pedia) the Shelf Plain terrain page and the two guide pages
# ctl:scn_part=A (all the above) | Q (only the question popup) ; ctl:scn_noq=1 leaves the question out
execfile(r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r13\bench\scenarios\r13_P_lib.py", globals())

PLAY = 0.28
FAR = 0.6
CLOSE = 0.14


def capital0():
	c = GC.getPlayer(0).getCapitalCity()
	if c is None or c.getX() < 0:
		cs = cities(0)
		if cs:
			return cs[0]
		return None
	return c


def shelfSpot(cx, cy):
	M = GC.getMap()
	SH = T("TERRAIN_HZ_SHELF")
	best = None
	for i in xrange(M.numPlots()):
		p = M.plotByIndex(i)
		if p.getTerrainType() != SH or p.isWater():
			continue
		kinds = {}
		for q in around(p.getX(), p.getY(), 2):
			kinds[q.getTerrainType()] = 1
		near = 0
		for q in around(p.getX(), p.getY(), 4):
			if q.isCity():
				near = 1
		sc = len(kinds) * 10 + near * 15 - dist(cx, cy, p.getX(), p.getY()) / 10.0
		if best is None or sc > best[0]:
			best = (sc, p.getX(), p.getY(), len(kinds), near)
	return best


def iceSpot(cx, cy):
	M = GC.getMap()
	ICE = T("TERRAIN_ICE")
	FI = T("FEATURE_ICE")
	best = None
	for i in xrange(0, M.numPlots(), 3):
		p = M.plotByIndex(i)
		if p.getTerrainType() != ICE or p.isWater():
			continue
		nIce = 0
		nSea = 0
		nOther = 0
		for q in around(p.getX(), p.getY(), 3):
			if q.isWater() and q.getFeatureType() == FI:
				nSea += 1
			elif not q.isWater() and q.getTerrainType() == ICE:
				nIce += 1
			elif not q.isWater():
				nOther += 1
		if nIce < 4 or nSea < 4:
			continue
		near = 0
		for q in around(p.getX(), p.getY(), 6):
			if q.isCity():
				near = 1
		sc = min(nIce, nSea) + nOther / 2.0 + near * 10 - dist(cx, cy, p.getX(), p.getY()) / 20.0
		if best is None or sc > best[0]:
			best = (sc, p.getX(), p.getY(), nIce, nSea, nOther, near)
	return best


def animals(cx, cy):
	out = {}
	for ty in ("UNIT_HZ_WOOLLY_RHINOCEROS", "UNIT_HZ_IRISH_ELK"):
		iu = T(ty)
		best = None
		n = 0
		for ip in xrange(GC.getMAX_PLAYERS()):
			pl = GC.getPlayer(ip)
			if pl is None or not pl.isAlive():
				continue
			u, it = pl.firstUnit(False)
			while u:
				if u.getX() >= 0 and u.getUnitType() == iu:
					n += 1
					d = dist(cx, cy, u.getX(), u.getY())
					if best is None or d < best[0]:
						best = (d, u.getX(), u.getY(), ip)
				u, it = pl.nextUnit(it, False)
		out[ty] = (n, best)
	return out


def heldCity(held):
	"""the city with the most held (cyan) plots within 3 plots"""
	cs = allCities()
	cnt = {}
	for it in held:
		x, y = DT()._xy(it[2])
		for c in cs:
			if dist(c.getX(), c.getY(), x, y) <= 3:
				k = (c.getX(), c.getY(), c.getName(), c.getOwner())
				cnt[k] = cnt.get(k, 0) + 1
	best = None
	for k, v in cnt.items():
		if best is None or v > best[1]:
			best = (k, v)
	return best, len(cnt)


def globe(on):
	try:
		CyGame().doControl(ControlTypes.CONTROL_GLOBELAYER)
	except:
		fail("R13P globe toggle")
	try:
		plog("GLOBE toggled (wanted %s): isGlobeviewUp %s" % (on, CyEngine().isGlobeviewUp()))
	except:
		plog("GLOBE toggled (wanted %s)" % on)


def ohaloSetup(city):
	ib = T("BUILDING_HZ_OHALO_II")
	info = GC.getBuildingInfo(ib)
	pl = GC.getPlayer(city.getOwner())
	tm = GC.getTeam(pl.getTeam())
	t = info.getPrereqAndTech()
	if t >= 0 and not tm.isHasTech(t):
		GC.getGame().setAIAutoPlay(0, 1)		# no era popup for the human seat (r11 finding)
		tm.setHasTech(t, True, 0, False, False)
		GC.getGame().setAIAutoPlay(0, 0)
		plog("OHALO prereq %s granted" % GC.getTechInfo(t).getType())
	ok = city.canConstruct(ib, False, False, False)
	plog("OHALO %s canConstruct %s (prereq %s, Ice Age marker %s)" % (city.getName(), ok,
		t >= 0 and GC.getTechInfo(t).getType() or "-", city.hasBuilding(T("BUILDING_HZ_MARK_ICE_AGE"))))
	if ok:
		city.pushOrder(OrderTypes.ORDER_CONSTRUCT, ib, -1, False, False, False, True)
		plog("OHALO pushed to the head of the queue: %s" % city.getProductionName())


def question():
	r = DT()._ensure()
	was = r.get("ans", -1)
	r["ans"] = -1
	DT()._store(r)
	pl = GC.getPlayer(0)
	it = T("EVENTTRIGGER_HZ_DT_QUESTION")
	d = None
	try:
		d = pl.initTriggeredData(it, True, -1, -1, -1, -1, -1, -1, -1, -1, -1)
	except:
		fail("R13P question initTriggeredData")
	plog("QUESTION answer was %s, set -1 in the copy; canAsk %s; triggered data %s" % (was,
		DT().canAsk((Data0(it, 0),)), d is not None))


class Data0:
	def __init__(self, eTrigger, ePlayer):
		self.eTrigger = eTrigger
		self.ePlayer = ePlayer


def onTurn(iTurn):
	noEvents()


def onStart():
	try:
		noEvents()
		part = cfg.get("scn_part", "A")
		recLine("load")
		c = capital0()
		cx, cy = c.getX(), c.getY()
		plog("CAPITAL P0 %s (%d,%d) pop %d terrain %s" % (c.getName(), cx, cy, c.getPopulation(), tname(c.plot().getTerrainType())))
		revealAll()
		deselect()
		if part == "Q":
			look(cx, cy, PLAY)
			wait(3)
			look(cx + 1, cy, PLAY)
			wait(float(cfg.get("scn_toastwait", "12")))
			do(question)
			wait(5)
			do(popupUp, "question")
			shot("p3_question_popup", differ=False)
			wait(3)
			shot("p3_question_popup_b", differ=False)
			then_finish("R13P part Q done")
			return
		sh = shelfSpot(cx, cy)
		ic = iceSpot(cx, cy)
		an = animals(cx, cy)
		items, held, cnt = overlayCounts()
		hc, nHc = heldCity(held)
		plog("SPOTS shelf %s; ice %s; animals %s" % (sh, ic, an))
		plog("OVERLAY list: %d change plots by kind %s; held (cyan) %d around %d cities; best %s" % (len(items), cnt, len(held), nHc, hc))
		# P2 the capital, play zoom and far zoom
		look(cx, cy, PLAY)
		wait(3)
		look(cx + 1, cy, PLAY)
		wait(float(cfg.get("scn_toastwait", "12")))
		do(deselect)
		shot("p2_capital_play", differ=False)
		look(cx, cy, FAR)
		shot("p2_capital_far")
		interface("hideall")
		look(cx, cy, PLAY)
		shot("p2_capital_ring_clean")
		interface("show")
		if sh:
			look(sh[1], sh[2], PLAY)
			shot("p2_shelf_seams_play")
			interface("hideall")
			look(sh[1], sh[2], CLOSE)
			shot("p2_shelf_seams_close")
			interface("show")
			look(sh[1], sh[2], PLAY)
			wait(2)
			do(glide, 800, 450, 6)
			wait(3)
			do(mouseOver, "shelf hover")
			shot("p2_shelf_hover", differ=False, settle=0.5)
			wait(4)
		if ic:
			look(ic[1], ic[2], PLAY)
			shot("p2_ice_sheet_sea_ice_play")
			look(ic[1], ic[2], FAR)
			shot("p2_ice_sheet_sea_ice_far")
		for ty in ("UNIT_HZ_WOOLLY_RHINOCEROS", "UNIT_HZ_IRISH_ELK"):
			n, b = an[ty]
			if b:
				do(CyGame().toggleDebugMode)
				look(b[1], b[2], CLOSE)
				shot("p2_%s" % ty[8:].lower())
				do(CyGame().toggleDebugMode)
		look(cx, cy, FAR)
		do(globe, True)
		wait(4)
		shot("p2_globe_view")
		do(globe, False)
		wait(3)
		# P4 the overlay
		if hc:
			(hx, hy, hname, hown), hn = hc
			look(hx, hy, PLAY)
			do(overlayOn)
			shot("p4_overlay_held_city_play")
			look(hx, hy, FAR)
			shot("p4_overlay_held_city_far")
			do(overlayOff)
		look(cx, cy, FAR)
		do(overlayOn)
		shot("p4_overlay_capital_far")
		do(overlayOff)
		# P4 the World tab
		do(worldOpen)
		wait(3)
		shot("p4_world_tab_T40", differ=False)
		do(worldClose)
		wait(2)
		# P3 Ohalo II
		do(ohaloSetup, c)
		city_screen(c)
		wait(3)
		shot("p3_ohalo_city_screen", differ=False)
		city_close()
		wait(2)
		splash("BUILDING_HZ_OHALO_II", c)
		wait(1)
		shot("p3_ohalo_splash", differ=False)
		wait(4)
		shot("p3_ohalo_splash_panel", differ=False)
		do(wonderClose)
		wait(2)
		# pedia pages
		for kind, ty, nm in (("terrain", "TERRAIN_HZ_SHELF", "p7_pedia_shelf_plain"),
				("concept", "CONCEPT_HZ_DEEPTIME_ICE_AGE", "p7_pedia_guide_ice_age"),
				("concept", "CONCEPT_HZ_DEEPTIME_SEASONS", "p7_pedia_guide_seasons"),
				("building", "BUILDING_HZ_OHALO_II", "p3_pedia_ohalo"),
				("unit", "UNIT_HZ_WOOLLY_RHINOCEROS", "p2_pedia_woolly_rhinoceros")):
			pedia(kind, ty)
			wait(3)
			shot(nm, differ=False)
		pedia_close()
		wait(2)
		if not cfg.get("scn_noq"):
			look(cx, cy, PLAY)
			do(question)
			wait(5)
			do(popupUp, "question")
			shot("p3_question_popup", differ=False)
	except:
		fail("R13P onStart")
	then_finish("R13P part A done")
