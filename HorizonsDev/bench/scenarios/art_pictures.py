# Scenario for the bench hook (Python 2.4): pictures of any resource, improvement or natural wonder on any terrain.
#   ctl:scn_show = items separated by commas:  kind:name:terrain:block[:varieties]
#        kind    B = BONUS_<name>, I = IMPROVEMENT_<name>, F = FEATURE_<name>
#                C = a ground cover with something on every second plot, name = <feature>~<thing>: an improvement (does the engine
#                    draw it over the cover?), ROUTE_<name> (then a cross through the middle plot) or UNIT_<name>. Improvements of
#                    round 10 that are an extra layer of the tile (solar arrays, turbines) are placed as such
#                R = an improvement with a route, name = <improvement>~ROUTE_<name>: the route makes a cross through the middle plot
#                    The two things of C and R with a route are placed five seconds apart: first the improvement or cover, then the route;
#                    with ! before ROUTE_ the other way round (does the engine draw them in the order in which they came?)
#                N = a ground cover of Mars, the Moon or Venus with a net of roads on 7 x 5 plots, name = <feature>~ROUTE_<name>, block = letters: e = the cover ends in
#                    the middle (how do its roads meet those that the engine draws?), l = another net: two long lines that cross that end
#                    straight and diagonally, h = some plots are hills (Venus of C2C_Sol has none: covers do not bend), u = units and improvements
#                    stand on the roads, t = the same for net l on Mars and the Moon, o = the eastern half belongs to the player (does the border show?),
#                    r = the covers are laid over roads that are there already (else the roads are built five seconds
#                    after the covers), x = three roads vanish again at the end. Everything goes through the real functions of HzWorldwright
#                W = BUILDING_<name>: a city is founded there and gets the wonder
#                U = UNIT_<name>: the unit stands there (owned by the animals' player); block 3 = also its subdued form
#                    UNIT_SUBDUED_<name> two plots east of it
#        terrain TERRAIN_<terrain>;  + in front of it: water plot, ^ in front of it: hills
#        block   1 = one plot, 3 = the same thing on 3 x 3 plots (does the game turn the models? it does not for improvements)
#                3r = with a river from north to south along the east side of the middle column; 3u = with a rhinoceros south-west of the
#                middle (does the ground picture cover it?); 3b = with cattle south-east of it; 3p = the plot south of the middle is a mountain
#                (does the ground behind it shine through?); 3o = the plots belong to the player (border, colour). Together: 3rubpo
#        varieties  number of <FeatureVariety> entries of a feature (3 for the ground covers of round 12): the plots then get different ones,
#                as in the game (HzWorldwright: LOOK_TILE); without it all get the first. Never more than the art define has
#        example B:HZ_ALABASTER:PLAINS:3,B:HZ_OYSTERS:+COAST:1,I:HZ_SALT_PANS:+COAST:3
#   ctl:scn_all = <feature>:<terrain>,...  every version of a ground cover that carries a road (looks 3-106 path, 107-214 maglev), without any road of the
#        engine, on one field of 17 x 11 plots with a free plot between two of them: four pictures A_<cover>_<first look> for each cover, 9 in a row,
#        lowest number north-west (the order of hz_ft_venus_roads.versions)
#   ctl:scn_zooms = camera distances, default 0.07,0.18
#   ctl:scn_bare = 1: no city name bars, no unit flags
#   ctl:scn_wb = 1: also the WorldBuilder's page of a plot, with its list of features (three looks of a cover that has 215: tools/apply_core_patch_vr.py)
#   ctl:scn_pedia = pages of the Civilopedia,  kind:TYPE separated by commas (kinds: SHOTS.md);  ctl:scn_splash = BUILDING_<name>,...
# Run with autorun=0 turns=50 screenwidth=1600 screenheight=900 ctl:revpopup=0 ctl:wake=1 ctl:front=1
# "ctl:frontwhen=SCENARIO loaded". Pictures: <kind>_<name>_z07.png
from CvPythonExtensions import *
GC = CyGlobalContext()
ST = {"taken": [], "from": {}, "late": []}


def T(s):
	return GC.getInfoTypeForString(s)


def free(x, y, r, water):
	"""the plots of the square of radius r round x, y, or None when it touches an earlier one, a city or the map's edge"""
	MAP = GC.getMap()
	for a, b, c in ST["taken"]:
		if max(abs(a - x), abs(b - y)) <= r + c:
			return None
	out = []
	for dy in xrange(-r, r + 1):
		for dx in xrange(-r, r + 1):
			if not MAP.isPlot(x + dx, y + dy):
				return None
			q = MAP.plot(x + dx, y + dy)
			if q is None or q.isCity() or q.getNumUnits() > 0 or q.getOwner() >= 0:
				return None
			if max(abs(dx), abs(dy)) <= 1 and q.isWater() != bool(water):
				return None
			out.append(q)
	return out


def find(r, water):
	MAP = GC.getMap()
	key = (r, bool(water))
	k0 = ST["from"].get(key, 0)
	best = None
	for k in xrange(k0, MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if p.isWater() != bool(water):
			continue
		ps = free(p.getX(), p.getY(), r, water)
		if ps:
			n = len([q for q in ps if q.isWater() == bool(water)])
			if best is None or n > best[0]:
				best = (n, p, ps)
			if n == len(ps):
				ST["from"][key] = k + 1
				return best
	if k0:                                # nothing perfect further on: once more over the whole map
		ST["from"][key] = 0
		return find(r, water)
	return best


def animalPlayer():
	for i in xrange(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(i)
		if pl.isAlive() and pl.isNPC() and pl.getCivilizationType() >= 0 and GC.getCivilizationInfo(pl.getCivilizationType()).getType().find("ANIMAL") >= 0:
			return i
	return GC.getGame().getActivePlayer()


def putUnit(name, q):
	u = T("UNIT_" + name)
	if u < 0:
		return 0
	v = GC.getPlayer(animalPlayer()).initUnit(u, q.getX(), q.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
	try:
		v.getGroup().setActivityType(ActivityTypes.ACTIVITY_SLEEP)
	except:
		pass
	return v is not None


def putImprovement(q, i):
	"""the main improvement of the plot, or an extra layer (setImprovementType puts solar arrays, turbines ... there by itself)"""
	q.setImprovementType(i)
	return i in [q.getImprovementType()] + [q.getAdditionalImprovementType(k) for k in range(2)]


def putMain(q, kind, i, nVar):
	if kind in "IR":
		return putImprovement(q, i)
	q.setFeatureType(i, (q.getX() + 2 * q.getY()) % nVar)
	return q.getFeatureType() == i


def late():
	n = {}
	for item, f, a in ST["late"]:
		n.setdefault(item, []).append(f(*a) and 1 or 0)
	for item in n.keys():
		log("ART late %s: %d of %d" % (item, sum(n[item]), len(n[item])))


def cross(q, c, iR):
	if q.getX() == c.getX() or q.getY() == c.getY():
		q.setRouteType(iR)
		return q.getRouteType() == iR
	return True


def wonderCity(iB, q):
	G = GC.getGame()
	iP = G.getActivePlayer()
	G.setAIAutoPlay(iP, 1)                # no popups for the new city
	c = GC.getPlayer(iP).initCity(q.getX(), q.getY())
	c.setPopulation(4)
	c.changeHasBuilding(iB, True)
	G.setAIAutoPlay(iP, 0)
	return c.hasBuilding(iB)


def stage():
	out = []
	for item in [s.strip() for s in cfg.get("scn_show", "").split(",") if s.strip()]:
		try:
			place(item, out)
		except:
			fail("art pictures, item " + item)
	return out


NET = [(-3, 0), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (3, 0), (0, -1), (0, -2), (1, 1), (2, 2), (-1, -1), (-2, -2), (2, -1)]
NET_LINES = [(x, 2) for x in range(-3, 4)] + [(-3, 0), (-2, 0), (-1, 0), (0, 0), (1, -1), (2, -2), (-2, -1), (-2, -2)]
NET_HILLS = [(-2, 0), (-1, 0), (0, -1), (1, 1), (0, 1), (-1, -1), (3, 1), (-3, -2)]
NET_THINGS = [(-3, 0, "UNIT_VENUS_INFANTRY"), (0, 0, "UNIT_VENUS_WORKER"), (0, -1, "UNIT_MODERN_ARMOR"), (1, 0, "IMPROVEMENT_VENUS_SURFACE_MINE"),
	(2, -1, "IMPROVEMENT_HZ_AEROSTAT_HABITAT"), (-1, -1, "IMPROVEMENT_VENUS_AERIAL_FARM"), (2, 2, "IMPROVEMENT_COLONY_SOLAR_ARRAY")]


LINE_THINGS = {"MARS": [(-2, 0, "UNIT_MARTIAN_INFANTRY"), (-1, 2, "UNIT_MARTIAN_WORKER"), (0, 2, "IMPROVEMENT_MARTIAN_MINE"), (1, 2, "UNIT_MARTIAN_INFANTRY"),
	(2, 2, "IMPROVEMENT_COLONY_SOLAR_ARRAY"), (0, 0, "UNIT_MODERN_ARMOR"), (-1, 0, "IMPROVEMENT_MARTIAN_FARM")],
	"MOON": [(-2, 0, "UNIT_LUNAR_INFANTRY"), (-1, 2, "UNIT_LUNAR_WORKER"), (0, 2, "IMPROVEMENT_LUNAR_MINE"), (1, 2, "UNIT_LUNAR_INFANTRY"),
	(2, 2, "IMPROVEMENT_COLONY_SOLAR_ARRAY"), (0, 0, "UNIT_LUNAR_ROVER"), (-1, 0, "IMPROVEMENT_LUNAR_BASE")]}


def netLooks(item, ps, iF):
	"""what the script made of it: a cover with a road must show one (variety 3 and up), a cover without must not"""
	n = [len([q for q in ps if q.getFeatureType() == iF and (q.getRouteType() >= 0) == a and (2 < q.getFeatureVariety() < 215) == b])
		for a, b in ((True, True), (True, False), (False, False), (False, True))]
	log("ART NET %s: covers with a road that show it %d, that do not %d; without a road plain %d, with a road's look %d" % ((item,) + tuple(n)))
	if GC.getFeatureInfo(iF).getNumVarieties() < 100:
		return n[0] == 0 and n[3] == 0
	return n[1] == 0 and n[3] == 0


def netRoads(cx, cy, iR, cells):
	n = 0
	for dx, dy in cells:
		q = GC.getMap().plot(cx + dx, cy + dy)
		q.setRouteType(iR)               # the engine reports routeBuilt: HzWorldwright.onRouteBuilt gives the covers their looks
		n += q.getRouteType() == iR
	return n == len(cells)


def netGone(cx, cy, cells):
	import HzWorldwright as HW
	for dx, dy in cells:
		GC.getMap().plot(cx + dx, cy + dy).setRouteType(-1)      # no event: the pass of the next turn sees it
	return hasattr(HW, "coversSettle") and HW.coversSettle(False) > 0       # not in the version before 2026-12-24


def placeNet(item, out):
	import HzWorldwright as HW
	name, terr, flags = item.split(":")[1:4]
	iF, iR, it = T("FEATURE_" + name.split("~")[0]), T(name.split("~")[1]), T("TERRAIN_" + terr)
	b = find(4, False)
	if iF < 0 or iR < 0 or it < 0 or b is None:
		log("ART FAIL %s: %d %d %d" % (item, iF, iR, it))
		return
	c = b[1]
	cx, cy = c.getX(), c.getY()
	ST["taken"].append((cx, cy, 4))
	covers = []
	for q in b[2]:
		dx, dy = q.getX() - cx, q.getY() - cy
		q.setBonusType(-1)
		q.setFeatureType(-1, 0)
		q.setPlotType(("h" in flags and (dx, dy) in NET_HILLS) and PlotTypes.PLOT_HILLS or PlotTypes.PLOT_LAND, True, True)
		q.setTerrainType(TerrainTypes(it), True, True)
		if abs(dx) <= 3 and abs(dy) <= 2 and not ("e" in flags and dx > 0):
			covers.append(q)
	net = "l" in flags and NET_LINES or NET
	if "r" in flags:
		netRoads(cx, cy, iR, net)
	W = GC.getMap().getGridWidth()
	body, work = {"MART": ("MARS", "M1"), "LUNA": ("MOON", "L1")}.get(terr[:4], ("VENUS", "V1"))
	HW._bodySets.setdefault(body, set()).update([q.getY() * W + q.getX() for q in b[2]])
	if hasattr(HW, "_coverSet"):          # since 2026-12-25; before, only the plots of Venus counted
		if not HW._coverSet:
			HW._coverSet = set()
		HW._coverSet.update([q.getY() * W + q.getX() for q in b[2]])
	for q in covers:
		HW._solConvert({"kind": "feature", "to": iF, "id": work}, [q.getY() * W + q.getX(), q.getX(), q.getY(), it, -1, False], 0)
	if "r" not in flags:
		ST["late"].append((item, netRoads, (cx, cy, iR, net)))
	if "o" in flags:
		for q in b[2]:
			if q.getX() - cx >= 0:
				q.setOwner(GC.getGame().getActivePlayer())
	if "u" in flags or "t" in flags:
		for dx, dy, t in ("t" in flags and LINE_THINGS.get(body, NET_THINGS) or NET_THINGS):
			q = GC.getMap().plot(cx + dx, cy + dy)
			if t.startswith("UNIT_"):
				putUnit(t[5:], q)
			elif not putImprovement(q, T(t)):
				log("ART NET %s: %s not placed" % (item, t))
	if "x" in flags:
		ST["late"].append((item, netGone, (cx, cy, [(-2, 0), (1, 1), (0, -2)])))
	ST["late"].append((item, netLooks, (item, covers, iF)))
	log("ART %s at %d,%d: %d covers, %d varieties" % (item, cx, cy, len(covers), GC.getFeatureInfo(iF).getNumVarieties()))
	out.append(("N_%s_%s" % (name.replace("HZ_", "").replace("~", "_with_").lower(), flags), cx, cy))


SETS = [(3, 52), (55, 52), (107, 54), (161, 54)]


def fieldFill(cx, cy, name, terr, n0, n):
	"""the looks n0 .. n0 + n - 1 of a cover, on every second plot of every second row"""
	iF, it = T("FEATURE_" + name), T("TERRAIN_" + terr)
	MAP = GC.getMap()
	at = {}
	for k in xrange(n):
		at[(2 * (k % 9) - 8, 5 - 2 * (k / 9))] = n0 + k
	ok = 0
	for dy in xrange(-6, 7):
		for dx in xrange(-9, 10):
			if not MAP.isPlot(cx + dx, cy + dy):
				continue
			q = MAP.plot(cx + dx, cy + dy)
			if q.isCity():
				continue
			q.setBonusType(-1)
			q.setImprovementType(-1)
			q.setRouteType(-1)
			q.setFeatureType(-1, 0)               # the engine makes a new picture only for a new type
			if q.isWater() or q.isHills() or q.isPeak():
				q.setPlotType(PlotTypes.PLOT_LAND, True, True)
			if q.getTerrainType() != it:
				q.setTerrainType(TerrainTypes(it), True, True)
			if (dx, dy) in at:
				q.setFeatureType(iF, at[(dx, dy)])
				ok += q.getFeatureType() == iF and q.getFeatureVariety() == at[(dx, dy)]
	log("ART ALL %s: looks %d to %d on the field, %d of %d as asked" % (name, n0, n0 + n - 1, ok, n))


def allVersions():
	"""queue the pictures of ctl:scn_all"""
	items = [s.strip().split(":") for s in cfg.get("scn_all", "").split(",") if s.strip()]
	if not items:
		return
	b = find(9, False)
	if b is None:
		log("ART FAIL ALL: no free field")
		return
	cx, cy = b[1].getX(), b[1].getY()
	ST["taken"].append((cx, cy, 9))
	log("ART ALL field at %d,%d" % (cx, cy))
	for name, terr in items:
		if T("FEATURE_" + name) < 0 or T("TERRAIN_" + terr) < 0 or GC.getFeatureInfo(T("FEATURE_" + name)).getNumVarieties() < 215:
			log("ART FAIL ALL %s:%s: unknown, or a cover without road versions" % (name, terr))
			continue
		for n0, n in SETS:
			do(fieldFill, cx, cy, name, terr, n0, n)
			look(cx, cy, 0.42)
			wait(5)
			splash_close()
			do(hideEra)
			wait(1)
			shot("A_%s_%03d" % (name.replace("HZ_", "").lower(), n0))
			wait(1)


def place(item, out):
	if item.startswith("N:"):
		return placeNet(item, out)
	kind, name, terr, block, nVar = (item.split(":") + ["1", "1"][len(item.split(":")) - 3:])[:5]
	water = terr.startswith("+")
	hills = terr.startswith("^")
	river, beast, herd, peak, owned, block = "r" in block, "u" in block, "b" in block, "p" in block, "o" in block, block.rstrip("rubpo")
	first, name = name.find("~!") >= 0, name.replace("~!", "~")
	it = T("TERRAIN_" + terr.lstrip("+^"))
	iTop = -1
	if kind in "CR":
		top = name.split("~")[1]
		if top.startswith("ROUTE_") or top.startswith("UNIT_"):
			iTop = T(top)
		else:
			iTop = T("IMPROVEMENT_" + top)
	iX = T({"B": "BONUS_", "I": "IMPROVEMENT_", "F": "FEATURE_", "C": "FEATURE_", "R": "IMPROVEMENT_", "W": "BUILDING_", "U": "UNIT_"}[kind] + name.split("~")[0])
	if it < 0 or iX < 0 or (kind in "CR" and iTop < 0):
		log("ART FAIL %s: unknown terrain or thing (%d, %d, %d)" % (item, it, iX, iTop))
		return
	r = 1 + int(block) / 2
	b = find(r + 1, water) or find(r, water)
	if b is None:
		log("ART FAIL %s: no free place" % item)
		return
	n, c, ps = b
	ST["taken"].append((c.getX(), c.getY(), r + 1))
	for q in ps:
		q.setBonusType(-1)
		if q.getFeatureType() >= 0:
			q.setFeatureType(-1, 0)
		if q.isWater() == bool(water):
			if hills:
				if max(abs(q.getX() - c.getX()), abs(q.getY() - c.getY())) <= int(block) / 2:
					q.setPlotType(PlotTypes.PLOT_HILLS, True, True)
			elif not water and (q.isHills() or q.isPeak()):
				q.setPlotType(PlotTypes.PLOT_LAND, True, True)
			q.setTerrainType(TerrainTypes(it), True, True)
		if river and q.getX() == c.getX():
			q.setWOfRiver(True, CardinalDirectionTypes.CARDINALDIRECTION_SOUTH)
	h = int(block) / 2
	m = 0
	if peak:
		GC.getMap().plot(c.getX(), c.getY() - 1).setPlotType(PlotTypes.PLOT_PEAK, True, True)
	if owned:
		for q in ps:
			if max(abs(q.getX() - c.getX()), abs(q.getY() - c.getY())) <= h:
				q.setOwner(GC.getGame().getActivePlayer())
	if kind == "W":
		m = wonderCity(iX, c)
		ps = []
	elif kind == "U":
		m = putUnit(name, GC.getMap().plot(c.getX() - h, c.getY()))
		if h:
			m += putUnit("SUBDUED_" + name, GC.getMap().plot(c.getX() + 1, c.getY()))
		ps, h = [], 0
	for q in ps:
		if max(abs(q.getX() - c.getX()), abs(q.getY() - c.getY())) > h or q.isWater() != bool(water) or q.isPeak():
			continue
		if iTop >= 0 and top.startswith("ROUTE_"):
			a, b = (putMain, (q, kind, iX, int(nVar))), (cross, (q, c, iTop))
			if first:
				a, b = b, a
			m += a[0](*a[1]) and 1 or 0
			ST["late"].append((item, b[0], b[1]))
		elif kind == "B":
			q.setBonusType(iX)
			m += q.getBonusType(-1) == iX
		elif kind == "I":
			m += putMain(q, kind, iX, 1)
		else:
			m += putMain(q, kind, iX, int(nVar))
			if iTop < 0:
				continue
			ok = True
			if (q.getX() - c.getX() + q.getY() - c.getY()) % 2 == 0:
				if top.startswith("UNIT_"):
					ok = putUnit(top[5:], q)
				else:
					ok = putImprovement(q, iTop)
			if not ok or q.getFeatureType() != iX:
				log("ART %s: at %d,%d not placed, improvement %d, feature %d" % (item, q.getX(), q.getY(), q.getImprovementType(), q.getFeatureType()))
	if beast:
		putUnit("HZ_WOOLLY_RHINOCEROS", GC.getMap().plot(c.getX() - 1, c.getY() - 1))
	if herd:
		GC.getMap().plot(c.getX() + 1, c.getY() - 1).setBonusType(T("BONUS_COW"))
	log("ART %s at %d,%d: %d plot(s), seen as %s" % (item, c.getX(), c.getY(), m, kind == "B" and c.getBonusType(GC.getGame().getActiveTeam()) or "-"))
	out.append(("%s_%s%s" % (kind, name.replace("HZ_", "").replace("~", "_with_").lower(), (first and "_first" or "") + (hills and "_hills" or "") + (river and "_river" or "") + (peak and "_peak" or "") + (owned and "_owned" or "") + (h and "_3x3" or "")), c.getX(), c.getY()))


def closeDiplo():
	try:
		CyDiplomacy().closeScreen()
	except:
		pass


def hideEra():
	# a technology of a new era brings up "You have entered the ... era!" (run v2res2: it covered every picture)
	import CvScreenEnums
	for e in xrange(GC.getNumEraInfos()):
		try:
			CyGInterfaceScreen("EraMovieScreen" + str(e), CvScreenEnums.ERA_MOVIE_SCREEN).hideScreen()
		except:
			pass
	import CvScreensInterface
	t = CvScreensInterface.screenMap.get(12)       # CvScreenEnums.TECH_SPLASH
	if t is not None:
		try:
			t.getScreen().hideScreen()
		except:
			pass


def bare():
	CyEngine().setCityBillboardVisibility(False)
	CyEngine().setUnitFlagVisibility(False)


def quietUnits():
	pl = GC.getPlayer(GC.getGame().getActivePlayer())
	keep = None
	for u in list(pl.units()):
		if GC.getUnitInfo(u.getUnitType()).isFound():
			u.getGroup().setActivityType(ActivityTypes.ACTIVITY_SLEEP)
		elif keep is None:
			keep = u
	CyInterface().clearSelectionList()
	if keep is not None:
		CyInterface().selectUnit(keep, True, False, False)


def worldBuilderPage(x, y):
	import CvScreensInterface, WBPlotScreen
	page = WBPlotScreen.WBPlotScreen(CvScreensInterface.worldBuilderScreen)
	page.interfaceScreen(GC.getMap().plot(x, y))
	rows = {}
	for sText, iItem in WBPlotScreen.lFeatures:
		rows[iItem % 10000] = rows.get(iItem % 10000, 0) + 1
	n = [(GC.getFeatureInfo(i).getNumVarieties(), rows.get(i, 0), GC.getFeatureInfo(i).getType()) for i in xrange(GC.getNumFeatureInfos())]
	log("ART WORLDBUILDER list of features: %d rows for %d looks; many looks (looks, rows): %s; shorter than it should be: %s" % (len(WBPlotScreen.lFeatures),
		sum([a[0] for a in n]), [a for a in n if a[0] > 99], [a for a in n if a[0] < 100 and a[0] != a[1]]))
	many = [i for i in xrange(len(n)) if n[i][0] > 99]
	WBPlotScreen.lFeatures.sort(key=lambda row: (row[1] % 10000 not in many, row))       # those first, for the picture
	page.placeFeature()


def worldBuilderClose():
	import CvScreenEnums
	CyGInterfaceScreen("WBPlotScreen", CvScreenEnums.WB_PLOT).hideScreen()


def onStart():
	try:
		GAME = GC.getGame()
		iP = GAME.getActivePlayer()
		team = GC.getTeam(GC.getPlayer(iP).getTeam())
		for iT in xrange(GC.getMAX_PC_TEAMS()):
			if GC.getTeam(iT).isAlive() and iT != team.getID():
				team.meet(iT, False)
		# resources are drawn only when the active team knows the technology that reveals them
		n = 0
		for item in cfg.get("scn_show", "").split(","):
			if item.strip().startswith("B:"):
				b = T("BONUS_" + item.split(":")[1])
				t = b >= 0 and GC.getBonusInfo(b).getTechReveal() or -1
				if t >= 0 and not team.isHasTech(t):
					team.setHasTech(t, True, iP, False, False)
					n += 1
		log("ART %d revealing technologies given" % n)
		if not GAME.isDebugMode():
			GAME.toggleDebugMode()
		sites = stage()
		wait(5)
		do(late)
		wait(3)
		splash_close()
		wait(2)
		splash_close()
		do(closeDiplo)
		do(quietUnits)
		wait(1)
		do(closeDiplo)
		do(quietUnits)
		for k in xrange(4):
			splash_close()
			do(hideEra)
			wait(1)
		interface("hideall")
		if cfg.get("scn_bare", "") == "1":
			do(bare)
		wait(14)                      # the message lines of the first turn fade away
		zs = [z for z in cfg.get("scn_zooms", "0.07,0.18").split(",") if z]
		if sites:
			look(sites[0][1], sites[0][2], float(zs[0]))
			wait(1)
			shot("_throwaway_start", differ=False)
			wait(12)
		for name, x, y in sites:
			for z in zs:
				splash_close()
				do(hideEra)
				look(x, y, float(z))
				wait(2)
				shot("%s_z%s" % (name, z.split(".")[-1]), differ=(name, z) != (sites[0][0], zs[0]))     # the throwaway showed the same
				wait(1)
		allVersions()
		interface("show")
		if cfg.get("scn_wb", "") == "1" and sites:
			do(worldBuilderPage, sites[-1][1], sites[-1][2])
			wait(3)
			shot("WB_plot_page")
			do(worldBuilderClose)
			wait(2)
		for page in [s.strip() for s in cfg.get("scn_pedia", "").split(",") if s.strip()]:
			kind, ty = page.split(":")
			pedia(kind, ty)
			wait(3)
			do(hideEra)
			shot("P_%s_%s" % (kind, ty.replace("HZ_", "").lower()))
			pedia_close()
			wait(1)
		for ty in [s.strip() for s in cfg.get("scn_splash", "").split(",") if s.strip()]:
			splash("BUILDING_" + ty)
			wait(1)
			shot("S_%s" % ty.replace("HZ_", "").lower())
			wait(3)
			splash_close()
			wait(1)
	except:
		fail("art pictures onStart")
	then_finish("art pictures done")
