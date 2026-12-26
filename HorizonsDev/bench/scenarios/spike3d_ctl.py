# Scenario for the bench hook (Python 2.4): negative-control runs for the 3D spike (2026-11-13).  Identical in every
# run: capital on the starting plot, three plots beside it set to the spike's terrains, the spike features put there if
# their Types exist (run A has none), map revealed, camera on one of the three plots every turn.  No pictures, so the
# run length is the same in every run.  Lines start with S3C.
GC = CyGlobalContext()
ST = {"plots": []}
SPIKE = (("FEATURE_PLATY_HZ_TEST_CANYON", "TERRAIN_DESERT"), ("FEATURE_PLATY_HZ_TEST_PILLARS", "TERRAIN_GRASSLAND"),
	("FEATURE_PLATY_HZ_TEST_REDSPOT", "TERRAIN_DESERT"))


def T(s):
	return GC.getInfoTypeForString(s)


def setup():
	GAME = GC.getGame()
	iP = GAME.getActivePlayer()
	pl = GC.getPlayer(iP)
	MAP = GC.getMap()
	sp = pl.getStartingPlot()
	cap = pl.initCity(sp.getX(), sp.getY())
	cap.setCulture(iP, 100000, True)
	cap.setPopulation(6)
	ring = []
	for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
		p = MAP.plot(sp.getX() + dx, sp.getY() + dy)
		if p is not None and not p.isCity():
			ring.append(p)
	for k in xrange(min(len(SPIKE), len(ring))):
		ty, terr = SPIKE[k]
		p = ring[k]
		p.setFeatureType(-1, 0)
		p.setBonusType(-1)
		p.setImprovementType(-1)
		if p.isWater() or p.isHills() or p.isPeak():
			p.setPlotType(PlotTypes.PLOT_LAND, True, True)
		p.setTerrainType(T(terr), True, True)
		i = T(ty)
		if i >= 0:
			p.setFeatureType(i, 0)
		ST["plots"].append((p.getX(), p.getY()))
		log("S3C %s = %d at (%d,%d): feature on plot %d" % (ty, i, p.getX(), p.getY(), p.getFeatureType()))
	revealAll()


def onStart():
	try:
		setup()
	except:
		fail("spike3d_ctl setup")


def onTurn(iTurn):
	if not ST["plots"]:
		return
	try:
		x, y = ST["plots"][iTurn % len(ST["plots"])]
		lookNow(x, y, 0.4)
	except:
		fail("spike3d_ctl turn")
