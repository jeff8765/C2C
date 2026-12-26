# Stage P run B (Python 2.4, tabs; r13-bench 2026-12-06): on a copy of D2_T40 again (= r13_P_A.py's helpers):
#   a Shelf Plain plot BESIDE salt water near a city (the seams to coast), its hover text (cursor point corrected from
#   run r13_PA2: the look-at plot is drawn at client (773, 507) of 1600 x 900), the globe view by zoom, and LAST a T0
#   story popup (an FD T0 trigger fired through the engine with DT's pacer answered True for that one call).
execfile(r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r13\bench\scenarios\r13_P_A.py", globals())


def shelfCoast(cx, cy):
	M = GC.getMap()
	SH = T("TERRAIN_HZ_SHELF")
	best = None
	for i in xrange(M.numPlots()):
		p = M.plotByIndex(i)
		if p.getTerrainType() != SH or p.isWater():
			continue
		kinds = {}
		water = 0
		sh = 0
		for q in around(p.getX(), p.getY(), 2):
			kinds[q.getTerrainType()] = 1
			if q.isWater() and not q.isLake():
				water += 1
			if q.getTerrainType() == SH:
				sh += 1
		if water < 3:
			continue
		near = 0
		for q in around(p.getX(), p.getY(), 3):
			if q.isCity():
				near = 1
		sc = len(kinds) * 3 + min(sh, 6) * 2 + near * 20 - dist(cx, cy, p.getX(), p.getY()) / 20.0
		if best is None or sc > best[0]:
			best = (sc, p.getX(), p.getY(), len(kinds), water, sh, near)
	return best


STORY = {}


def fireStory():
	import HzDeepTime
	pl = GC.getPlayer(0)
	orig = HzDeepTime.storyCanDo
	HzDeepTime.storyCanDo = lambda argsList: True
	try:
		for ty in ("EVENTTRIGGER_HZ_FD_T0_FOOTPRINTS_BY_LAKE_OTERO", "EVENTTRIGGER_HZ_FD_T0_LAKES_OF_WILLANDRA",
				"EVENTTRIGGER_HZ_FD_T0_THOSE_WHO_WAITED", "EVENTTRIGGER_HZ_FD_T0_CAVE_ABOVE_THE_FAR_SHORE"):
			d = None
			try:
				d = pl.initTriggeredData(T(ty), True, -1, -1, -1, -1, -1, -1, -1, -1, -1)
			except:
				fail("R13P story initTriggeredData")
			plog("STORY %s: triggered data %s" % (ty, d is not None))
			if d is not None:
				STORY["ty"] = ty
				break
	finally:
		HzDeepTime.storyCanDo = orig


def zoomTry(z):
	CyCamera().SetZoom(float(z))
	try:
		plog("ZOOM %.2f: camera zoom %.3f, isGlobeviewUp %s" % (z, CyCamera().GetZoom(), CyEngine().isGlobeviewUp()))
	except:
		plog("ZOOM %.2f" % z)


def onStart():
	try:
		noEvents()
		recLine("load B")
		c = capital0()
		cx, cy = c.getX(), c.getY()
		revealAll()
		deselect()
		sh = shelfCoast(cx, cy)
		plog("SPOTS shelf beside salt water %s" % (sh,))
		look(cx, cy, PLAY)
		wait(3)
		look(cx + 1, cy, PLAY)
		wait(float(cfg.get("scn_toastwait", "12")))
		if sh:
			interface("hideall")
			look(sh[1], sh[2], PLAY)
			shot("p2_shelf_coast_play")
			look(sh[1], sh[2], 0.18)
			shot("p2_shelf_coast_close")
			look(sh[1], sh[2], FAR)
			shot("p2_shelf_coast_far")
			interface("show")
			look(sh[1], sh[2], PLAY)
			wait(2)
			do(glide, 773, 507, 6)
			wait(3)
			do(mouseOver, "shelf hover")
			shot("p2_shelf_hover", differ=False, settle=0.5)
			wait(4)
		look(cx, cy, FAR)
		for z in (1.0, 1.6, 2.5):
			do(zoomTry, z)
			wait(3)
			shot("p2_zoom_%d" % int(z * 10))
		do(globe, True)
		wait(4)
		do(zoomTry, 2.5)
		wait(3)
		shot("p2_globe_view_b")
		do(globe, False)
		look(cx, cy, PLAY)
		wait(3)
		do(fireStory)
		wait(5)
		do(popupUp, "story")
		shot("p3_story_popup_T0", differ=False)
	except:
		fail("R13P B onStart")
	then_finish("R13P part B done")
