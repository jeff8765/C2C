# s8_sol.py: S8 scenario (r10-bench, 2026-11-17): a new C2C_Sol game - logs the map size, the Earth option, the plots
# of every terrain (the bodies: Sun, planets, moons, belts), every player's start plot and its terrain; then (cfg
# scn_pics=1) three pictures with the map revealed (Earth zoomed out, the Moon, Jupiter's corner) and after them sets
# autoplay for the bench's turn count (the run is started with autorun=0 so the pictures come first).
# Python 2.4, tabs.
from CvPythonExtensions import *
GC = CyGlobalContext()
CENT = {}


def T(s):
	return GC.getInfoTypeForString(s)


def info():
	G = CyGame()
	M = GC.getMap()
	W, H = M.getGridWidth(), M.getGridHeight()
	try:
		opt = M.getCustomMapOption(0)
	except:
		opt = -1
	log("S8 map %d x %d = %d plots, world %s, Earth option %s, speed %s" % (W, H, M.numPlots(),
		GC.getWorldInfo(M.getWorldSize()).getType(), opt, GC.getGameSpeedInfo(G.getGameSpeedType()).getType()))
	cnt = {}
	sx = {}
	sy = {}
	for i in range(M.numPlots()):
		p = M.plotByIndex(i)
		t = p.getTerrainType()
		cnt[t] = cnt.get(t, 0) + 1
		sx[t] = sx.get(t, 0) + p.getX()
		sy[t] = sy.get(t, 0) + p.getY()
	rows = []
	for t in cnt.keys():
		ty = GC.getTerrainInfo(t).getType().replace("TERRAIN_", "")
		rows.append((-cnt[t], ty))
		CENT[ty] = (sx[t] // cnt[t], sy[t] // cnt[t], cnt[t])
	rows.sort()
	log("S8 terrains (%d kinds): %s" % (len(rows), ", ".join(["%s %d" % (ty, -n) for (n, ty) in rows])))
	on = []
	for i in range(GC.getNumGameOptionInfos()):
		if G.isOption(i):
			on.append(str(i))
	log("S8 options ON (%d): %s" % (len(on), " ".join(on)))
	n = 0
	for i in range(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(i)
		if not pl.isAlive():
			continue
		n += 1
		sp = pl.getStartingPlot()
		if sp is None or sp.getX() < 0:
			log("S8 player %d %s: no starting plot" % (i, pl.getCivilizationShortDescription(0)))
			continue
		log("S8 player %d %s: start (%d,%d) terrain %s, area %d, cities %d" % (i, pl.getCivilizationShortDescription(0),
			sp.getX(), sp.getY(), GC.getTerrainInfo(sp.getTerrainType()).getType().replace("TERRAIN_", ""), sp.getArea(), pl.getNumCities()))
	log("S8 civ players alive: %d" % n)


def _autoplay():
	n = int(cfg.get("turns", "30"))
	CyGame().setAIAutoPlay(CyGame().getActivePlayer(), n + 5)
	log("S8 autoplay set for %d turns" % (n + 5))


def onStart():
	try:
		info()
	except:
		fail("s8 info")
	if cfg.get("scn_pics", "0") != "1":
		return
	revealAll()
	interface("hideall")
	wait(3)
	# Earth: the centroid of the civs' start plots
	xs = []
	ys = []
	for i in range(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(i)
		if pl.isAlive() and pl.getStartingPlot() is not None and pl.getStartingPlot().getX() >= 0:
			xs.append(pl.getStartingPlot().getX())
			ys.append(pl.getStartingPlot().getY())
	if xs:
		look(sum(xs) // len(xs), sum(ys) // len(ys), 0.95)
		wait(4)
		shot("s8_earth", differ=False)
	for ty, z, nm in (("LUNAR_HIGHLAND", 0.3, "s8_moon"), ("JUPITER", 0.45, "s8_jupiter")):
		if CENT.has_key(ty):
			look(CENT[ty][0], CENT[ty][1], z)
			wait(4)
			shot(nm, differ=False)
	do(_autoplay)
