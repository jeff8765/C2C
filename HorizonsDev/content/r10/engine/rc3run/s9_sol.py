# s9_sol.py: S9 scenario (r10-bench, 2026-11-17): a new C2C_Sol game at the shifted sea levels.  Counts Earth (every
# plot whose terrain is not a space / body terrain): land (flat / hills / peaks), water inside the rim, lakes; whether
# any Earth land plot touches a space plot (Earth closed by ocean); every civ's start (terrain, land) and the smallest
# distance between two starts; round 6's natural wonders on the map (Earth / space, the three coastal-only ones).
# Then one picture of Earth zoomed out: only EARTH plots WITHOUT a natural wonder are revealed (plot by plot), so no
# discovery popup is raised; then autoplay for the bench's turn count, and the wonders are counted again at the end.
# Python 2.4, tabs.
from CvPythonExtensions import *
GC = CyGlobalContext()
SPACE = ("SUN", "MERCURY", "VENUS", "LUNAR", "MARTIAN", "ASTEROID", "JUPITER", "IO", "EUROPA", "GANYMEDE", "CALLISTO",
	"SATURN", "TITAN", "ENCELADUS", "URANUS", "UMBRIEL", "NEPTUNE", "TRITON", "KUIPER", "METHANE", "SOLAR_SYSTEM",
	"CISLUNAR", "TRANSNEPTUNIAN", "ORBIT", "OORT", "COMET")
PREFIX = "FEATURE_PLATY_HZ_NW_"
COASTAL = ("MAELSTROM", "TWELVE_APOSTLES", "GREAT_BLUE_HOLE")
ST = {}


def isSpace(p):
	ty = GC.getTerrainInfo(p.getTerrainType()).getType()[8:]
	for s in SPACE:
		if ty.startswith(s) or ty.find(s) >= 0:
			return True
	return False


def wonders(tag):
	try:
		import HzAtlas
		earthNames = HzAtlas.EARTH_NAMES
	except:
		earthNames = ()
	M = GC.getMap()
	found = {}
	for i in range(M.numPlots()):
		p = M.plotByIndex(i)
		f = p.getFeatureType()
		if f < 0:
			continue
		ty = GC.getFeatureInfo(f).getType()
		if ty.startswith(PREFIX):
			n = ty[len(PREFIX):]
			found.setdefault(n, []).append((p.getX(), p.getY(), isSpace(p) and "space" or "Earth"))
	e = [n for n in found.keys() if n in earthNames]
	s = [n for n in found.keys() if n not in earthNames]
	e.sort()
	s.sort()
	log("S9 wonders %s: %d types on the map (%d Earth, %d space); Earth: %s" % (tag, len(found), len(e), len(s), " ".join(e)))
	log("S9 wonders %s: space: %s" % (tag, " ".join(s)))
	for n in COASTAL:
		log("S9 wonders %s: coastal-only %s: %s" % (tag, n, found.get(n, "NOT PLACED")))
	return found


def info():
	M = GC.getMap()
	W, H = M.getGridWidth(), M.getGridHeight()
	log("S9 map %d x %d, Earth option %s, sea level %s" % (W, H, M.getCustomMapOption(0), GC.getSeaLevelInfo(M.getSeaLevel()).getType()))
	flat = hills = peaks = water = lakes = touching = 0
	for i in range(M.numPlots()):
		p = M.plotByIndex(i)
		if isSpace(p):
			continue
		if p.isWater():
			water += 1
			if p.isLake():
				lakes += 1
			continue
		if p.isPeak():
			peaks += 1
		elif p.isHills():
			hills += 1
		else:
			flat += 1
		for dx in (-1, 0, 1):
			for dy in (-1, 0, 1):
				q = M.plot(p.getX() + dx, p.getY() + dy)
				if q is not None and q.getX() >= 0 and (dx or dy) and isSpace(q):
					touching += 1
	log("S9 Earth: land %d (flat %d, hills %d, peaks %d), water %d (of it lake plots %d); land-to-space contacts %d" % (
		flat + hills + peaks, flat, hills, peaks, water, lakes, touching))
	starts = []
	for i in range(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(i)
		if not pl.isAlive():
			continue
		sp = pl.getStartingPlot()
		if sp is None or sp.getX() < 0:
			log("S9 player %d: no starting plot" % i)
			continue
		starts.append((sp.getX(), sp.getY()))
		log("S9 player %d %s: start (%d,%d) %s, water %s, space %s" % (i, pl.getCivilizationShortDescription(0), sp.getX(), sp.getY(),
			GC.getTerrainInfo(sp.getTerrainType()).getType().replace("TERRAIN_", ""), sp.isWater(), isSpace(sp)))
	best = None
	for a in range(len(starts)):
		for b in range(a + 1, len(starts)):
			d = plotDistance(starts[a][0], starts[a][1], starts[b][0], starts[b][1])
			if best is None or d < best[0]:
				best = (d, starts[a], starts[b])
	log("S9 civs placed %d; smallest start distance %s" % (len(starts), best))
	ST["starts"] = starts


def _reveal():
	G = CyGame()
	t = G.getActiveTeam()
	M = GC.getMap()
	n = 0
	for i in range(M.numPlots()):
		p = M.plotByIndex(i)
		if isSpace(p):
			continue
		f = p.getFeatureType()
		if f >= 0 and GC.getFeatureInfo(f).getType().find("_PLATY_") >= 0:
			continue
		p.setRevealed(t, True, False, -1)
		n += 1
	log("S9 revealed %d Earth plots (natural wonder plots left unrevealed)" % n)


def _autoplay():
	n = int(cfg.get("turns", "20"))
	CyGame().setAIAutoPlay(CyGame().getActivePlayer(), n + 5)
	ST["t0"] = CyGame().getGameTurn()
	log("S9 autoplay set for %d turns" % (n + 5))


def onTurn(iTurn):
	if ST.has_key("t0") and iTurn - ST["t0"] == int(cfg.get("turns", "20")) - 1:
		wonders("at turn %d" % iTurn)


def onStart():
	try:
		info()
		wonders("at the start")
	except:
		fail("s9 info")
	starts = ST.get("starts", [])
	if starts:
		do(_reveal)
		interface("hideall")
		wait(3)
		look(sum([s[0] for s in starts]) // len(starts), sum([s[1] for s in starts]) // len(starts), 0.95)
		wait(5)
		shot("s9_earth", differ=False)
		interface("show")
	do(_autoplay)
