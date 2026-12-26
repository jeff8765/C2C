# Scenario for the bench hook (Python 2.4): load-and-show test of the 3D spike (HorizonsDev\staging\_spike3d), and
# picture script for when the session is unlocked.  Lines start with S3D.  Uses shotlib (look / shot / pedia ...).
#   onStart: the three Types resolve; what the map script placed by itself; each feature put on a plot two plots from
#            the capital (terrain set first), canHaveFeature and plot yields before / after; map revealed; queue:
#            per feature interface hidden at zoom 0.5 and 0.25, interface shown, then the Civilopedia page.
#   onTurn:  camera on one of the plots, the features still there.
GC = CyGlobalContext()
ST = {"plots": []}
SPIKE = (("FEATURE_PLATY_HZ_TEST_CANYON", "TERRAIN_DESERT"), ("FEATURE_PLATY_HZ_TEST_PILLARS", "TERRAIN_GRASSLAND"),
	("FEATURE_PLATY_HZ_TEST_REDSPOT", "TERRAIN_DESERT"))


def T(s):
	return GC.getInfoTypeForString(s)


def yl(p):
	return [p.getYield(YieldTypes(k)) for k in (0, 1, 2)]


def where(i):
	MAP = GC.getMap()
	out = []
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if p.getFeatureType() == i:
			out.append("(%d,%d %s)" % (p.getX(), p.getY(), GC.getTerrainInfo(p.getTerrainType()).getType().replace("TERRAIN_", "")))
	return out


def setup():
	GAME = GC.getGame()
	iP = GAME.getActivePlayer()
	pl = GC.getPlayer(iP)
	MAP = GC.getMap()
	for ty, terr in SPIKE:
		i = T(ty)
		if i < 0:
			log("S3D %s does NOT resolve" % ty)
			continue
		info = GC.getFeatureInfo(i)
		terrs = [GC.getTerrainInfo(t).getType().replace("TERRAIN_", "") for t in xrange(GC.getNumTerrainInfos()) if info.isTerrain(t)]
		log("S3D %s = %d: '%s', terrains %s, yields %s, button %s; placed by the map script: %s" % (ty, i, info.getDescription(),
			terrs, [info.getYieldChange(k) for k in (0, 1, 2)], info.getButton(), where(i) or "nowhere"))
	sp = pl.getStartingPlot()
	cap = pl.initCity(sp.getX(), sp.getY())
	cap.setCulture(iP, 100000, True)
	cap.setPopulation(6)
	log("S3D capital %s at (%d,%d)" % (cap.getName(), sp.getX(), sp.getY()))
	ring = []
	for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2), (2, 2), (-2, -2), (2, -2), (-2, 2)):
		p = MAP.plot(sp.getX() + dx, sp.getY() + dy)
		if p is not None and not p.isCity():
			ring.append(p)
	for k in xrange(len(SPIKE)):
		ty, terr = SPIKE[k]
		i = T(ty)
		if i < 0 or k >= len(ring):
			continue
		p = ring[k]
		p.setFeatureType(-1, 0)
		p.setBonusType(-1)
		p.setImprovementType(-1)
		if p.isWater() or p.isHills() or p.isPeak():
			p.setPlotType(PlotTypes.PLOT_LAND, True, True)
		p.setTerrainType(T(terr), True, True)
		y0 = yl(p)
		can = p.canHaveFeature(i)
		p.setFeatureType(i, 0)
		log("S3D %s on (%d,%d) %s: canHaveFeature %s; plot yield %s -> %s; feature now %d, owner %d, workable %s, impassable %s" % (
			ty, p.getX(), p.getY(), terr, can, y0, yl(p), p.getFeatureType(), p.getOwner(), cap.canWork(p), p.isImpassable()))
		ST["plots"].append((ty, p.getX(), p.getY()))
	revealAll()
	log("S3D map revealed")
	wait(3)
	shot("s3d_start", settle=0)
	for ty, x, y in ST["plots"]:
		nm = ty.replace("FEATURE_PLATY_HZ_TEST_", "").lower()
		interface("hideall")
		look(x, y, 0.5)
		shot("%s_z050_clean" % nm)
		zoom(0.25)
		shot("%s_z025_clean" % nm)
		interface("show")
		shot("%s_z025_interface" % nm)
		zoom(0.5)
		shot("%s_z050_interface" % nm)
	for ty, x, y in ST["plots"]:
		pedia("feature", ty)
		wait(2)
		shot("pedia_%s" % ty.replace("FEATURE_PLATY_HZ_TEST_", "").lower())
	pedia_close()
	note("S3D picture queue done")


def onStart():
	try:
		setup()
	except:
		fail("spike3d setup")


def onTurn(iTurn):
	if not ST["plots"]:
		return
	try:
		ty, x, y = ST["plots"][iTurn % len(ST["plots"])]
		if _shotsBusy():
			ty = "(picture queue busy - camera left alone)"
		else:
			lookNow(x, y, 0.4)
		st = []
		for ty2, x2, y2 in ST["plots"]:
			p = GC.getMap().plot(x2, y2)
			st.append("%s %s %s" % (ty2.replace("FEATURE_PLATY_HZ_TEST_", ""), p.getFeatureType() == T(ty2), yl(p)))
		log("S3D turn %d: camera on %s; features in place: %s" % (iTurn, ty, "; ".join(st)))
	except:
		fail("spike3d turn")
