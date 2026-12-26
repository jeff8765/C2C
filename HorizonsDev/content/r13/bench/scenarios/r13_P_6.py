# Stage P run 6 (Python 2.4, tabs; r13-bench 2026-12-06): decision 30's land road in a NEW Ice Age game (C2C_Sol,
# sea level from -Extra SeaLevel=..., go13 -Kind PIC without -Save). Every seat plays ctl:scn_auto turns (P0 on AI
# autoplay, so the AI founds its capital), then P0 is human again and:
#   1. DT's record: rec["road"] / rec["roadMsg"] (did any city get a land road by itself?) - ROAD lines
#   2. if none: a small FINAL island joined by Shelf Plain (DT's own _finalLand / _finalArea / _roadFor on the T5
#      world) gets a P0 city (initCity under a one-call autoplay, so no naming popup); DT's founding hook holds its road
#   3. pictures: the road city (overlay of the final state drawn with DT's colours - NOT DT's own overlay, which shows
#      only the next queued state; T1 is not queued at T0), the message line, DT's own overlay (Alt+Ctrl+F) too
execfile(r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r13\bench\scenarios\r13_P_lib.py", globals())
ST = {"done": 0}


def onTurn(iTurn):
	noEvents()


def onPlayerBegin(iPlayer, iTurn):
	if iPlayer != 0 or ST["done"]:
		return
	n = int(cfg.get("scn_auto", "4"))
	if iTurn < n:
		GC.getGame().setAIAutoPlay(0, n - iTurn)
		return
	GC.getGame().setAIAutoPlay(0, 0)
	ST["done"] = 1
	try:
		phase2()
	except:
		fail("R13P 6 phase2")
		then_finish("R13P part 6 failed")


def roads(where):
	r = rec()
	road = r.get("road", {})
	cs = {}
	for j, lst in road.items():
		for ci in lst:
			cs[ci] = cs.get(ci, 0) + 1
	plog("ROAD %s: %d plots held for %d cities %s; roadMsg %s" % (where, len(road), len(cs), cs, r.get("roadMsg", {})))
	return cs


def plant():
	"""a P0 city on a small final island joined by shelf"""
	H = DT()
	r = H._ensure()
	SF = H._world(r, H._dialsOf(r, "T5"))
	zone = H._ctx["zone"]
	M = GC.getMap()
	SH = T("TERRAIN_HZ_SHELF")
	memo = {}
	seen = {}
	tried = 0
	cands = 0
	for j in xrange(M.numPlots()):
		p = M.plotByIndex(j)
		if j in seen or p.isWater() or p.isPeak() or p.getTerrainType() == SH or not zone[j] or p.isCity():
			continue
		if not H._finalLand(r, SF, j, memo):
			continue
		comp = H._finalArea(r, SF, j, memo, 40)
		for q in comp:
			seen[q] = 1
		if len(comp) >= 40 or len(comp) < 3:
			continue
		cands += 1
		# the island's best plot: not shelf, not beside another city, the most final land around
		best = None
		for q in comp:
			pq = M.plotByIndex(q)
			if pq.isWater() or pq.isPeak() or pq.getTerrainType() == SH or pq.isCity() or pq.getOwner() >= 0:
				continue
			sc = 0
			for k in H._neighbours(q):
				if k in comp:
					sc += 1
			if best is None or sc > best[0]:
				best = (sc, q)
		if best is None:
			continue
		tried += 1
		path = H._roadFor(r, best[1], SF, {})
		x, y = H._xy(best[1])
		far = 0
		for k in path:
			kx, ky = H._xy(k)
			if dist(x, y, kx, ky) >= 2:
				far += 1
		plog("ISLAND final size %d at (%d,%d): road %d shelf plots, %d of them beyond the doorstep ring" % (len(comp), x, y, len(path), far))
		if far and cfg.get("scn_found"):
			# found with P0's own founder unit (CvPlayer::found -> the cityBuilt event; initCity does not report it)
			pl = GC.getPlayer(0)
			u, it = pl.firstUnit(False)
			fu = None
			while u:
				if u.getX() >= 0 and u.isFound():
					fu = u
					break
				u, it = pl.nextUnit(it, False)
			if fu is None:
				plog("FOUND: P0 has no founder unit")
				return None
			fu.setXY(x, y, False, True, False)
			ok = fu.canFound(fu.plot(), False)
			fu.getGroup().pushMission(MissionTypes.MISSION_FOUND, -1, -1, 0, False, True, MissionAITypes.NO_MISSIONAI, fu.plot(), fu)
			plog("FOUND: P0's %s moved to (%d,%d), canFound %s, MISSION_FOUND pushed" % (fu.getName(), x, y, ok))
			ST["city"] = (x, y)
			return (x, y)
		if far:
			G = GC.getGame()
			G.setAIAutoPlay(0, 1)
			c = GC.getPlayer(0).initCity(x, y)
			G.setAIAutoPlay(0, 0)
			plog("PLANTED P0 city %s at (%d,%d) on a final island of %d plots (road %d plots)" % (c.getName(), x, y, len(comp), len(path)))
			ST["city"] = (x, y)
			try:
				r2 = H._ensure()
				SF2 = H._world(r2, H._dialsOf(r2, "T5"))
				ci = M.plotNum(x, y)
				memo2 = {}
				comp2 = H._finalArea(r2, SF2, ci, memo2, 40)
				p2 = H._roadFor(r2, ci, SF2, {})
				plog("DIAG after founding: Ice Age marker %s; roadTime %s; final area of the city now %d; _roadFor now %s; rec road %d" % (
					c.hasBuilding(T("BUILDING_HZ_MARK_ICE_AGE")), bool(H._roadTime(r2)), len(comp2), p2, len(r2.get("road", {}))))
				n2 = H._roadCity(r2, c)
				plog("DIAG _roadCity called directly: %s plots; rec road now %d; roadMsg %s" % (n2, len(H._records().get("road", {})), H._records().get("roadMsg", {})))
				plog("DIAG road plots of the search before founding: %s" % ([H._xy(k) for k in path],))
			except:
				fail("R13P 6 diag")
			return (x, y)
		if tried >= 200:
			break
	plog("PLANT: %d small final islands, %d road searches, none with a road" % (cands, tried))
	return None


def finalOverlay(on):
	"""the final state's changes (T5 dials against the map now) in DT's colours, held plots cyan"""
	H = DT()
	E = CyEngine()
	layer = PlotLandscapeLayers.PLOT_LANDSCAPE_LAYER_NUMPAD_HELP
	E.clearColoredPlots(layer)
	if not on:
		return
	r = H._ensure()
	main, cut = H._diff(r, tuple(r["map"]), tuple(H._dialsOf(r, "T5")))
	items, held = H._shown(r, main + cut, tuple(r["map"]))
	n = 0
	for it in items:
		col = H.D.OVERLAY_COLORS.get(it[6], "")
		if col:
			x, y = H._xy(it[2])
			E.addColoredPlotAlt(x, y, PlotStyles.PLOT_STYLE_BOX_FILL, layer, col, H.OVERLAY_ALPHA)
			n += 1
	for it in held:
		x, y = H._xy(it[2])
		E.addColoredPlotAlt(x, y, PlotStyles.PLOT_STYLE_BOX_FILL, layer, "COLOR_CYAN", H.OVERLAY_ALPHA)
	plog("FINAL OVERLAY drawn: %d change plots, %d held (cyan)" % (n, len(held)))


def phase2():
	recLine("phase 2")
	cs = roads("by itself")
	deselect()					# no revealAll: run r13_P6m3 - it opened a natural-wonder discovery screen over every picture
	xy = None
	if cs:
		ci = cs.keys()[0]
		xy = DT()._xy(ci)
		plog("ROAD city by itself at (%d,%d)" % xy)
	else:
		xy = plant()
		roads("after the plant")
	if xy is None:
		then_finish("R13P part 6: no road")
		return
	x, y = xy
	look(x, y, 0.28)
	wait(3)
	look(x + 1, y, 0.28)
	wait(12)
	do(roads, "12 s later")
	do(recLine, "12 s later")
	do(deselect)
	do(wonderClose)
	wait(2)
	shot("p6_road_city_message", differ=False)
	do(finalOverlay, True)
	shot("p6_road_final_overlay_play")
	look(x, y, 0.5)
	shot("p6_road_final_overlay_far")
	do(finalOverlay, False)
	look(x, y, 0.28)
	do(overlayOn)
	shot("p6_dt_overlay_now")
	do(overlayOff)
	then_finish("R13P part 6 done")


def phase2Safe():
	try:
		phase2()
	except:
		fail("R13P 6 phase2")
		then_finish("R13P part 6 failed")


def onStart():
	try:
		noEvents()
		recLine("start")
		plog("SEA LEVEL %s" % GC.getSeaLevelInfo(CyMap().getSeaLevel()).getType())
		ST["done"] = 1				# run r13_P6m2: autoplay ran out at turn 1 (research popup held the human turn) -
		wait(5)						# so phase 2 runs at turn 0 (Act I, T0), no turns played
		do(phase2Safe)
	except:
		fail("R13P 6 onStart")
