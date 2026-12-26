# Scenario for the bench hook (Python 2.4), 2026-12-04. The user: "Washington DC is on a river but the water pipes
# aren't working". Read only: dumps what the engine says about one city's fresh water and one building.
#   ctl:loadfile=<COPY of the save>   ctl:autoplay=0   ctl:scenario=<this file>
#   ctl:scn_city=Washington           (part of the city name, case ignored)
#   ctl:scn_building=BUILDING_WATER_PIPES
# Lines "FW ..." in the log; "FW DONE" at the end.
from CvPythonExtensions import *
GC = CyGlobalContext()

WARES = ["BONUS_COPPER_WARES", "BONUS_IRON_WARES", "BONUS_LEAD_WARES", "BONUS_ALUMINUM_WARES", "BONUS_STEEL_WARES",
	"BONUS_PLASTIC", "BONUS_NANOTUBES", "BONUS_WATERPROOF_CEMENT"]
DIRS = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]


def note(s):
	log("FW " + s)


def _try(label, fn, *args):
	try:
		note("%s = %s" % (label, fn(*args)))
	except Exception, e:
		note("%s FAILED %s" % (label, e))


def _plain(s):
	import re
	s = re.sub(r"<[^>]*>", "", s)
	return s.replace("\n", " | ").encode("ascii", "replace")


def _findCity(part):
	part = part.lower()
	out = []
	for iP in xrange(GC.getMAX_PLAYERS()):
		p = GC.getPlayer(iP)
		if not p.isAlive():
			continue
		for city in p.cities():
			if part in city.getName().lower():
				out.append(city)
	return out


def _dumpCity(city, iB):
	plot = city.plot()
	note("CITY %s owner=%d (%s) at %d,%d pop=%d" % (city.getName().encode("ascii", "replace"), city.getOwner(),
		GC.getPlayer(city.getOwner()).getName().encode("ascii", "replace"), city.getX(), city.getY(), city.getPopulation()))
	note("PLOT terrain=%s feature=%s isWater=%s isRiver=%s isRiverSide=%s isFreshWater=%s" % (
		GC.getTerrainInfo(plot.getTerrainType()).getType(),
		plot.getFeatureType() >= 0 and GC.getFeatureInfo(plot.getFeatureType()).getType() or "-",
		plot.isWater(), plot.isRiver(), plot.isRiverSide(), plot.isFreshWater()))
	for d in xrange(8):
		_try("riverCrossing %s" % DIRS[d], plot.isRiverCrossing, DirectionTypes(d))
	MAP = GC.getMap()
	for dy in (1, 0, -1):
		row = []
		for dx in (-1, 0, 1):
			q = MAP.plot(city.getX() + dx, city.getY() + dy)
			if q is None or q.getX() < 0:
				row.append("-")
				continue
			row.append("%s%s%s" % (GC.getTerrainInfo(q.getTerrainType()).getType().replace("TERRAIN_", ""),
				q.isRiver() and "+river" or "", q.isFreshWater() and "+fresh" or ""))
		note("AROUND dy=%+d %s" % (dy, "  ".join(row)))
	info = GC.getBuildingInfo(iB)
	note("BUILDING %s hasBuilding=%s isActiveBuilding=%s" % (info.getType(), city.hasBuilding(iB), city.isActiveBuilding(iB)))
	_try("canConstruct(normal)", city.canConstruct, iB, False, False, False)
	_try("canConstruct(visible)", city.canConstruct, iB, False, True, False)
	_try("getBuildingHealth", city.getBuildingHealth, iB)
	_try("city.getNumPopulationEmployed", city.getNumPopulationEmployed)
	_try("info.getPrereqPopulation", info.getPrereqPopulation)
	_try("info.getNumPopulationEmployed", info.getNumPopulationEmployed)
	_try("info.getMaxPopAllowed", info.getMaxPopAllowed)
	_try("info.isPrereqPower", info.isPrereqPower)
	_try("city.isPower", city.isPower)
	_try("info.isRequiresActiveCivics", info.isRequiresActiveCivics)
	for s in WARES:
		iBonus = GC.getInfoTypeForString(s)
		if iBonus >= 0:
			note("BONUS %s hasBonus=%s" % (s, city.hasBonus(iBonus)))
	_try("goodHealth", city.goodHealth)
	_try("badHealth", city.badHealth, False)
	try:
		note("HELP " + _plain(CyGameTextMgr().getBuildingHelp(iB, True, city, False, False, False)))
	except Exception, e:
		note("HELP FAILED %s" % e)
	# every fresh-water building the city has: active or not
	for j in xrange(GC.getNumBuildingInfos()):
		bj = GC.getBuildingInfo(j)
		if city.hasBuilding(j) and (bj.isFreshWater() or j == iB):
			note("HAS %s freshWaterNeeded=%s active=%s" % (bj.getType(), bj.isFreshWater(), city.isActiveBuilding(j)))


def onStart():
	iB = GC.getInfoTypeForString(cfg.get("scn_building", "BUILDING_WATER_PIPES"))
	cities = _findCity(cfg.get("scn_city", "Washington"))
	note("found %d cities" % len(cities))
	for city in cities:
		try:
			_dumpCity(city, iB)
		except Exception, e:
			import traceback
			note("ERROR %s %s" % (e, traceback.format_exc().replace("\n", " | ")))
	note("DONE")
	then_finish("fresh water probe done")
