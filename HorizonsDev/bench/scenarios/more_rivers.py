# Scenario for the bench hook (Python 2.4), 2026-11-18, user request: "modify the map on my currently active save so
# that there are a bunch more rivers on the Earth - maybe four or five times as many river tiles".
#   ctl:loadfile=<COPY of the save>   ctl:autoplay=0   ctl:scenario=<this file>
#   ctl:scn_factor=4.5    target river tiles = factor x river tiles at load (Earth land only)
#   ctl:scn_out=<path>    where the edited game is saved (outside the player's Saves folder)
#   ctl:scn_seed=N        seed for picking river sources
# Earth = 4-connected flood from the map centre over every plot that is not TERRAIN_ORBIT (C2C_Sol: the orbit ring
# encloses the Earth disc and its ocean rim).  New rivers are drawn by the engine's own CvMapGenerator::doRiver from
# sources on Earth land; afterwards every river edge that touches a non-Earth plot is removed again (as C2C_Sol's
# addLakes does).  Lines "RIV ..." in the log; "RIVERS DONE" at the end.
from CvPythonExtensions import *
import random
import time
GC = CyGlobalContext()
SV = {"ticks": 0, "saved": 0, "edited": 0}


def note(s):
	log("RIV " + s)


def earthPlots():
	MAP = GC.getMap()
	W = MAP.getGridWidth()
	H = MAP.getGridHeight()
	tOrbit = GC.getInfoTypeForString("TERRAIN_ORBIT")
	start = (W // 2, H // 2)
	seen = {}
	stack = [start]
	while stack:
		x, y = stack.pop()
		if x < 0 or y < 0 or x >= W or y >= H or seen.has_key((x, y)):
			continue
		p = MAP.plot(x, y)
		if p.getTerrainType() == tOrbit:
			continue
		seen[(x, y)] = 1
		stack.extend([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)])
	return seen, W, H


def isRiverTile(p):
	return p.isRiverSide() or p.isRiver()


def countRivers(earth):
	MAP = GC.getMap()
	n = 0
	land = 0
	for (x, y) in earth.keys():
		p = MAP.plot(x, y)
		if p.isWater():
			continue
		land += 1
		if isRiverTile(p):
			n += 1
	return n, land


def countEdges(earth):
	MAP = GC.getMap()
	n = 0
	for (x, y) in earth.keys():
		p = MAP.plot(x, y)
		if p.isWOfRiver():
			n += 1
		if p.isNOfRiver():
			n += 1
	return n


def nearWater(x, y, r, earth):
	MAP = GC.getMap()
	for dx in xrange(-r, r + 1):
		for dy in xrange(-r, r + 1):
			if not earth.has_key((x + dx, y + dy)):
				return True
			if MAP.plot(x + dx, y + dy).isWater():
				return True
	return False


def nearRiver(x, y, r):
	MAP = GC.getMap()
	for dx in xrange(-r, r + 1):
		for dy in xrange(-r, r + 1):
			q = MAP.plot(x + dx, y + dy)
			if q is not None and q.getX() >= 0 and isRiverTile(q):
				return True
	return False


def stripOffEarth(earth, W, H):
	"""remove river edges on plots outside Earth or whose neighbour across the edge is outside Earth"""
	MAP = GC.getMap()
	eNone = CardinalDirectionTypes.NO_CARDINALDIRECTION
	n = 0
	for y in xrange(H):
		for x in xrange(W):
			inE = earth.has_key((x, y))
			p = MAP.plot(x, y)
			# WOfRiver = river on the plot's east edge; NOfRiver = on its south edge
			if p.isWOfRiver() and not (inE and earth.has_key((x + 1, y))):
				p.setWOfRiver(False, eNone)
				n += 1
			if p.isNOfRiver() and not (inE and earth.has_key((x, y - 1))):
				p.setNOfRiver(False, eNone)
				n += 1
	return n


def edit():
	GAME = GC.getGame()
	MAP = GC.getMap()
	pl = GC.getPlayer(GAME.getActivePlayer())
	note("game turn %d, active player %d human %s, autoplay %d, map %dx%d, script %s" % (GAME.getGameTurn(), GAME.getActivePlayer(), pl.isHuman(),
		GAME.getAIAutoPlay(GAME.getActivePlayer()), MAP.getGridWidth(), MAP.getGridHeight(), MAP.getMapScriptName()))
	earth, W, H = earthPlots()
	n0, land = countRivers(earth)
	note("Earth plots %d (of %d on the map), land %d, river tiles at load %d (%.1f %%)" % (len(earth), W * H, land, n0, 100.0 * n0 / max(1, land)))
	if len(earth) > W * H * 0.6 or land < 50:
		note("FAIL Earth detection looks wrong - nothing changed")
		return False
	note("river edges at load %d" % countEdges(earth))
	factor = float(cfg.get("scn_factor", "4.5"))
	target = int(n0 * factor)
	note("target %d river tiles" % target)
	rnd = random.Random(int(cfg.get("scn_seed", "20261118")))
	land_ = [(x, y) for (x, y) in earth.keys() if not MAP.plot(x, y).isWater()]
	land_.sort()
	# sources: hills / peaks first (as the engine's own first pass), then any inland plot
	hills = [xy for xy in land_ if MAP.plot(xy[0], xy[1]).isHills() or MAP.plot(xy[0], xy[1]).isPeak()]
	rnd.shuffle(hills)
	rest = [xy for xy in land_ if not (MAP.plot(xy[0], xy[1]).isHills() or MAP.plot(xy[0], xy[1]).isPeak())]
	rnd.shuffle(rest)
	gen = CyMapGenerator()
	tries = 0
	n = n0
	t0 = time.clock()
	sinceCount = 0
	for spacing, waterR, pool in ((3, 3, hills), (2, 2, hills), (2, 2, rest), (1, 2, rest), (1, 1, hills + rest), (0, 1, hills + rest), (0, 0, hills + rest), (-1, 0, hills + rest)):
		for (x, y) in pool:
			if n >= target:
				break
			if nearWater(x, y, waterR, earth) or nearRiver(x, y, spacing):
				continue
			p = MAP.plot(x, y)
			tries += 1
			gen.doRiver(p, CardinalDirectionTypes.NO_CARDINALDIRECTION)
			sinceCount += 1
			# a full recount is a few thousand calls: do it less often while far from the target
			if sinceCount >= max(1, min(25, (target - n) // 40)):
				sinceCount = 0
				n, _ = countRivers(earth)
		n, _ = countRivers(earth)
		note("pass spacing %d / water %d done: %d sources tried so far, river tiles %d (%.1f s)" % (spacing, waterR, tries, n, time.clock() - t0))
		if n >= target:
			break
	made = tries
	cut = stripOffEarth(earth, W, H)
	n, _ = countRivers(earth)
	note("doRiver called %d times (%d river sources), %d off-Earth edges removed; river tiles now %d (x%.2f, %.1f %% of Earth land)" % (tries, made, cut, n,
		float(n) / max(1, n0), 100.0 * n / max(1, land)))
	# a few checks: no river edge touches water on both... (doRiver refuses water itself); none off Earth
	off = 0
	for y in xrange(H):
		for x in xrange(W):
			if not earth.has_key((x, y)):
				p = MAP.plot(x, y)
				if p.isWOfRiver() or p.isNOfRiver():
					off += 1
	note("river edges on non-Earth plots after the edit: %d; river edges on Earth now %d" % (off, countEdges(earth)))
	# cities on rivers now
	nc = 0
	nr = 0
	for iP in xrange(GC.getMAX_PLAYERS()):
		q = GC.getPlayer(iP)
		if q.isAlive():
			for c in q.cities():
				nc += 1
				if isRiverTile(c.plot()):
					nr += 1
	note("cities %d, on a river %d" % (nc, nr))
	return True


def onStart():
	try:
		SV["edited"] = edit() and 1 or 2
	except:
		fail("more_rivers edit")
		SV["edited"] = 2


def onUpdate():
	if SV["saved"] or not SV["edited"]:
		return
	SV["ticks"] += 1
	if SV["ticks"] < 20:
		return
	SV["saved"] = 1
	if SV["edited"] == 1:
		sp = cfg["scn_out"]
		t0 = time.clock()
		GC.getGame().saveGame(sp)
		note("saved in %.1f s: %s" % (time.clock() - t0, sp))
	log("RIVERS DONE")
	finish("rivers")
