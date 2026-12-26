# Scenario for the bench hook (Python 2.4, runs inside the game): the picture demo of SHOTS.md (2026-11-13).
# Uses shotlib.py (execfile'd by the hook before this file): look(), shot(), pedia(), splash(), city_screen() ...
# Lines start with SD (setup), SHOTCAM / SHOTUI (what the queue did) and SHOT (one per picture).
#   (a) the start area from the camera the game starts with, (b) three existing natural wonders placed next to the
#   capital, each at three zoom levels with the interface hidden, (c) Civilopedia: a Horizons building and a natural
#   wonder, (d) a Horizons world wonder's splash, (e) the capital's city screen, (f) an event popup.
GC = CyGlobalContext()
ST = {}


def T(s):
	return GC.getInfoTypeForString(s)


def ring(x0, y0, d):
	MAP = GC.getMap()
	res = []
	for dx in xrange(-d, d + 1):
		for dy in xrange(-d, d + 1):
			if max(abs(dx), abs(dy)) != d:
				continue
			x = x0 + dx
			y = y0 + dy
			if x < 0 or y < 0 or x >= MAP.getGridWidth() or y >= MAP.getGridHeight():
				continue
			p = MAP.plot(x, y)
			if p.isWater() or p.isCity():
				continue
			res.append(p)
	return res


def place(p, feature, terrain, plotType):
	p.setImprovementType(-1)
	p.setBonusType(-1)
	p.setFeatureType(-1, 0)
	p.setPlotType(plotType, True, True)
	p.setTerrainType(T(terrain), True, True)
	p.setFeatureType(T(feature), 0)
	log("SD %s at (%d,%d): feature now %s, terrain %s" % (feature, p.getX(), p.getY(),
		GC.getFeatureInfo(p.getFeatureType()).getType(), GC.getTerrainInfo(p.getTerrainType()).getType()))


def apiReport():
	cam = CyCamera()
	names = [n for n in dir(cam) if not n.startswith("_")]
	log("SD CyCamera: %s" % " ".join(names))
	ifc = CyInterface()
	names = [n for n in dir(ifc) if not n.startswith("_")]
	keep = [n for n in names if n.lower().find("popup") >= 0 or n.lower().find("city") >= 0 or n.lower().find("show") >= 0
		or n.lower().find("look") >= 0 or n.lower().find("screen") >= 0 or n.lower().find("dirty") >= 0]
	log("SD CyInterface (filtered): %s" % " ".join(keep))
	log("SD zoom %.3f, ortho? globe? interface %s" % (cam.GetZoom(), ifc.getShowInterface()))


def eventNow():
	pl = GC.getPlayer(ST["player"])
	i = T("EVENTTRIGGER_HZ_QA_FOOLS_GOLD")
	pl.trigger(i)
	log("SD trigger %d fired; human %s" % (i, pl.isHuman()))


def onStart():
	# the human player's game waits for input forever: whatever happens, end the run when the queue is done
	try:
		setup()
	except:
		fail("shots_demo setup")
	then_finish("pictures done")


def setup():
	GAME = GC.getGame()
	iPlayer = GAME.getActivePlayer()
	pl = GC.getPlayer(iPlayer)
	ST["player"] = iPlayer
	log("SD active player %d human %s humanDisabled %s autoplay %d debug %s" % (iPlayer, pl.isHuman(), pl.isHumanDisabled(),
		GAME.getAIAutoPlay(iPlayer), GAME.isDebugMode()))
	try:
		apiReport()
	except:
		fail("api report")
	sp = pl.getStartingPlot()
	x0, y0 = sp.getX(), sp.getY()
	cap = pl.initCity(x0, y0)
	cap.setPopulation(6)
	cap.changeHasBuilding(T("BUILDING_FIRE_PIT"), True)
	ST["cap"] = (x0, y0)
	log("SD capital %s at (%d,%d)" % (cap.getName(), x0, y0))
	ps = ring(x0, y0, 2)
	wonders = [("FEATURE_PLATY_ULURU", "TERRAIN_DESERT", PlotTypes.PLOT_LAND),
		("FEATURE_PLATY_FUJI", "TERRAIN_TUNDRA", PlotTypes.PLOT_LAND),
		("FEATURE_PLATY_VICTORIA_FALLS", "TERRAIN_LUSH", PlotTypes.PLOT_LAND)]
	placed = []
	# spread them round the ring: every third candidate
	step = max(1, len(ps) / 3)
	for k in xrange(min(3, len(ps))):
		p = ps[k * step]
		f, t, pt = wonders[k]
		place(p, f, t, pt)
		placed.append((f, p.getX(), p.getY()))
	revealAll()
	# ------------------------------------------------------------------ the picture queue
	wait(3)
	shot("a_start_default", settle=0)
	interface("hideall")
	look(x0, y0)
	shot("a_capital_no_interface")
	for f, x, y in placed:
		nm = f.replace("FEATURE_PLATY_", "").lower()
		look(x, y)
		shot("b_%s_zoom_default" % nm)
		zoom(0.5)
		shot("b_%s_zoom_0.5" % nm)
		zoom(0.25)
		shot("b_%s_zoom_0.25" % nm)
		zoom(1.0)
	interface("show")
	look(x0, y0)
	pedia("building", "BUILDING_HZ_HABITAT_ASSEMBLY_HALL")
	wait(2)
	shot("c_pedia_hz_habitat_assembly_hall")
	pedia("feature", "FEATURE_PLATY_ULURU")
	wait(1)
	shot("c_pedia_uluru")
	pedia_close()
	wait(1)
	shot("c_pedia_closed")
	splash("BUILDING_HZ_MOHOLE", cap)
	wait(1)
	shot("d_splash_mohole")
	wait(4)
	shot("d_splash_mohole_after_4s")
	splash_close()
	city_screen(cap)
	wait(2)
	shot("e_city_screen")
	city_close()
	do(eventNow)
	wait(3)
	shot("f_event_popup")
