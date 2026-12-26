# Helpers shared by the round-15 bench scenarios U5-U9 (Python 2.4, tabs; r14-bench 2026-12-06). Imported by the
# scenario with execfile(<this file>, globals()) so that log / fail / cfg / outdir of the hook are visible.
from CvPythonExtensions import *
import os
import time
GC = CyGlobalContext()
LIB = {"news": 0, "launch": 0, "bt": {}, "msgs": [], "wrapped": 0}
EARTH_LAND = ("TERRAIN_GRASSLAND", "TERRAIN_LUSH", "TERRAIN_PLAINS", "TERRAIN_BARREN", "TERRAIN_ROCKY", "TERRAIN_BADLAND",
	"TERRAIN_DESERT", "TERRAIN_SCRUB", "TERRAIN_TAIGA", "TERRAIN_TUNDRA", "TERRAIN_MARSH", "TERRAIN_MUDDY")


def asc(s):
	try:
		if isinstance(s, unicode):
			return s.encode("ascii", "replace")
		return str(s)
	except:
		return "?"


def B(ty):
	if not LIB["bt"]:
		for b in xrange(GC.getNumBuildingInfos()):
			LIB["bt"][GC.getBuildingInfo(b).getType()] = b
	return LIB["bt"].get(ty, -1)


def tname(i):
	if i < 0 or i >= GC.getNumTechInfos():
		return "NONE"
	return GC.getTechInfo(i).getType()


def cityName(c):
	if c is None:
		return "-"
	return "%s#%d" % (asc(c.getName()), c.getID())


def wappend(name, line):
	f = open(os.path.join(outdir, name), "a")
	f.write(line + "\n")
	f.close()


def HVmod():
	try:
		import HzVoyages
		return HzVoyages
	except:
		return None


class _IfaceSpy:
	"""Stands in for CyInterface inside HzVoyages only: logs every message the module sends, then sends it."""
	def addMessage(self, *a):
		try:
			LIB["msgs"].append((GC.getGame().getGameTurn(), a[0], asc(a[3])))
			wappend("messages.tsv", "%d\t%d\t%s" % (GC.getGame().getGameTurn(), a[0], asc(a[3])))
		except:
			pass
		return CyInterface().addMessage(*a)

	def __getattr__(self, name):
		return getattr(CyInterface(), name)


def spyMessages():
	M = HVmod()
	if M is None or LIB["wrapped"]:
		return
	M.CyInterface = _IfaceSpy
	LIB["wrapped"] = 1


def teamMarkers(iTeam):
	T = GC.getTeam(iTeam)
	out = []
	for ty in ("BUILDING_HZ_VOYAGE_FLEET_AWAY", "BUILDING_HZ_VOYAGE_LANDFALL"):
		out.append("%s %d" % (ty[18:], B(ty) >= 0 and T.getBuildingCount(B(ty)) or -1))
	return " ".join(out)


def ledgerRows():
	M = HVmod()
	if M is None:
		return []
	out = []
	for r in M.ledger(-1):
		out.append("%s:o%d L%d T%d D%d st%d next %s ai %d seed %d orphan %d" % (r["key"], r["owner"], r["L"], r["T"], r["D"], r["stage"],
			r["next"], r["ai"], r["seed"], r["orphan"]))
	return out


def record():
	M = HVmod()
	if M is None:
		return None
	try:
		return M._peek()
	except:
		return None


def logNew(tag):
	M = HVmod()
	if M is None:
		return
	for e in M.newsLog[LIB["news"]:]:
		note("NEWS %s" % (e,))
	LIB["news"] = len(M.newsLog)
	for e in M.launchLog[LIB["launch"]:]:
		note("LAUNCHLOG %s" % (e,))
	LIB["launch"] = len(M.launchLog)


def plotsFor(p, n, dmin=5):
	tid = {}
	for t in xrange(GC.getNumTerrainInfos()):
		tid[t] = GC.getTerrainInfo(t).getType()
	sp = GC.getPlayer(p).getStartingPlot()
	M = CyMap()
	cand = []
	for i in xrange(M.numPlots()):
		x = M.plotByIndex(i)
		if x.isWater() or x.isPeak() or x.isCity():
			continue
		if x.getOwner() != -1 and x.getOwner() != p:
			continue
		if tid.get(x.getTerrainType()) not in EARTH_LAND:
			continue
		cand.append((plotDistance(x.getX(), x.getY(), sp.getX(), sp.getY()), x.getX(), x.getY()))
	cand.sort()
	out = []
	for d, x, y in cand:
		ok = 1
		for (ax, ay) in out:
			if plotDistance(x, y, ax, ay) < dmin:
				ok = 0
				break
		if ok:
			out.append((x, y))
			if len(out) >= n:
				break
	return out


def grantTeam(iTeam, col):
	T = GC.getTeam(iTeam)
	n = 0
	for i in xrange(GC.getNumTechInfos()):
		ti = GC.getTechInfo(i)
		if ti.isDisable() or ti.getGridX() > col or ti.getType() == "TECH_DUMMY" or T.isHasTech(i):
			continue
		T.setHasTech(i, True, 0, False, False)
		n += 1
	return n


def depart(iPlayer, pCity, sKey):
	"""Make the ship unit in the city and push the real Depart mission (it runs on the player's next active turn)."""
	pl = GC.getPlayer(iPlayer)
	iUnit = GC.getInfoTypeForString(_unitOf(sKey))
	u = pl.initUnit(iUnit, pCity.getX(), pCity.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
	u.getGroup().pushMission(MissionTypes(GC.getInfoTypeForString("MISSION_HZ_DEPART")), -1, -1, 0, False, True,
		MissionAITypes.NO_MISSIONAI, pCity.plot(), u)
	note("DEPART pushed turn %d player %d %s in %s (unit %d)" % (GC.getGame().getGameTurn(), iPlayer, sKey, cityName(pCity), iUnit))


UNITS = {"ALPHA_CENTAURI": "UNIT_HZ_WORLDSHIP_ALPHA_CENTAURI", "BARNARDS_STAR": "UNIT_HZ_WORLDSHIP_BARNARDS_STAR",
	"EPSILON_ERIDANI": "UNIT_HZ_WORLDSHIP_EPSILON_ERIDANI", "ROSS_128": "UNIT_HZ_WORLDSHIP_ROSS_128",
	"TAU_CETI": "UNIT_HZ_WORLDSHIP_TAU_CETI", "TEEGARDENS_STAR": "UNIT_HZ_WORLDSHIP_TEEGARDENS_STAR",
	"LALANDE_21185": "UNIT_HZ_SEEDSHIP_LALANDE_21185", "GLIESE_1061": "UNIT_HZ_SEEDSHIP_GLIESE_1061",
	"LUYTENS_STAR": "UNIT_HZ_SEEDSHIP_LUYTENS_STAR", "WOLF_1061": "UNIT_HZ_SEEDSHIP_WOLF_1061",
	"GLIESE_1002": "UNIT_HZ_SEEDSHIP_GLIESE_1002", "TRAPPIST_1": "UNIT_HZ_SEEDSHIP_TRAPPIST_1"}


def _unitOf(sKey):
	return UNITS[sKey]


def hallOf(sKey):
	return B("BUILDING_HZ_DEPARTURE_" + sKey)


def markersOf(iPlayer):
	pl = GC.getPlayer(iPlayer)
	cap = pl.getCapitalCity()
	out = []
	for sKey in UNITS.keys():
		for n in range(1, 5):
			b = B("BUILDING_HZ_LV_%s_S%d" % (sKey, n))
			if b < 0 or pl.getBuildingCount(b) <= 0:
				continue
			c, it = pl.firstCity(False)
			while c:
				if c.hasBuilding(b):
					where = "cap"
					if cap is None or c.getID() != cap.getID():
						where = cityName(c)
					out.append("%s_S%d@%s" % (sKey, n, where))
				c, it = pl.nextCity(it, False)
	out.sort()
	return out
