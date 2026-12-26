# Scenario for the bench hook (Python 2.4): round 9 "Firmament" - the owed pictures (FIRMAMENT_TESTS.md, Stage 3 list).
# New C2C_Sol Duel game, player 0 HUMAN (autorun=0), the scene frozen at turn 0; debug mode instead of revealing.
#   (2) BR's 14 resources, each on a plot of its own terrain: alone, and on the next plot with its improvement; default
#       zoom and close; a Carbonaceous Asteroid on an asteroid-field plot and a Scattered-Disc Object on an Oort-cloud
#       plot; a unit on the Heliopause plot (does the sheet hide it?)
#   (1)(3) a cislunar habitat holding every BR resource: its city screen (resource bar with the row-13 glyphs, the build
#       list with the new icons); pedia pages: a charter, a National Wonder, two BR resources
#   (4) a World Wonder splash screen   (6) a BK guide page
#   (5) the survey popup: every BR copy taken off the map, the trigger fired for the human player
# Run: bench.py run ... autorun=0 screenwidth=1600 screenheight=900 ctl:revpopup=0 ctl:wake=1 ctl:front=1
#      "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=...\firmament_pictures.py"
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
_D = os.path.dirname(cfg["scenario"])
PP = {"taken": []}
ZD = float(cfg.get("scn_zdef", "0.28"))
ZC = float(cfg.get("scn_zclose", "0.06"))
LODES = ("GEOSTATIONARY_ARC", "LAGRANGE_POINT", "MINIMOON", "GRAVEYARD_ORBIT", "LOW_ENERGY_CORRIDOR", "EXTINCT_COMET", "CARBONACEOUS_ASTEROID",
	"EARTH_TROJAN", "TROJAN_SWARM", "CENTAUR_PLANETOID", "JUPITER_FAMILY_COMET", "SCATTERED_DISC_OBJECT", "GRAVITATIONAL_FOCUS", "HELIOPAUSE")


def T(s):
	return GC.getInfoTypeForString(s)


def readLists():
	rows = []
	for line in open(cfg.get("scn_lists", os.path.join(_D, "r9_lists.tsv")), "r").readlines():
		p = line.rstrip("\r\n").split("\t")
		if len(p) < 3:
			continue
		d = {}
		if len(p) > 3:
			for kv in p[3].split(";"):
				if kv.find("=") > 0:
					k, v = kv.split("=", 1)
					d[k] = v
		rows.append((p[0], p[1], p[2], d))
	return rows


def far(x, y, d):
	for a, b in PP["taken"]:
		if max(abs(a - x), abs(b - y)) < d:
			return False
	return True


def pairSite(terrs):
	MAP = GC.getMap()
	ids = [T(t) for t in terrs]
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		q = MAP.plot(p.getX() + 1, p.getY())
		ok = True
		for z in (p, q):
			if z is None or z.getX() < 0 or z.getTerrainType() not in ids or z.isCity() or z.getOwner() >= 0 or z.getNumUnits() > 0:
				ok = False
		if ok and far(p.getX(), p.getY(), 4):
			PP["taken"].append((p.getX(), p.getY()))
			return p, q
	return None, None


def clearBR():
	MAP = GC.getMap()
	ids = dict([(T("BONUS_HZ_" + n), 1) for n in LODES])
	n = 0
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if ids.has_key(p.getBonusType(-1)):
			p.setBonusType(-1)
			n += 1
	return n


def setup():
	GAME = GC.getGame()
	iP = GAME.getActivePlayer()
	pl = GC.getPlayer(iP)
	team = GC.getTeam(pl.getTeam())
	for i in xrange(GC.getNumTechInfos()):
		if not GC.getTechInfo(i).isDisable() and not team.isHasTech(i):
			team.setHasTech(i, True, iP, False, False)
	for iT in xrange(GC.getMAX_PC_TEAMS()):
		if GC.getTeam(iT).isAlive() and iT != team.getID():
			team.meet(iT, False)
	for c in pl.cities():
		PP["taken"].append((c.getX(), c.getY()))
	rows = readLists()
	terr = dict([(r[1], [x for x in r[3].get("terr", "").split(",") if x]) for r in rows if r[0] == "R9R" and r[2] == "BR"])
	imp = {}
	for r in rows:
		if r[0] == "R9I":
			for st in r[3].get("structs", "").split(","):
				if st:
					imp[st.split(":")[0]] = r[1]
	n0 = clearBR()
	log("R9 PIC %d BR copies of the new map taken off (the survey test needs them gone)" % n0)
	sites = []
	only = [x for x in cfg.get("scn_only", "").split(",") if x]
	for n in LODES:
		if only and n not in only:
			continue
		b = "BONUS_HZ_" + n
		p, q = pairSite(terr[b])
		if p is None:
			log("R9 PIC no pair of %s plots for %s" % (terr[b], n))
			continue
		for z in (p, q):
			if z.getFeatureType() >= 0:
				z.setFeatureType(-1, 0)
			z.setBonusType(T(b))
		q.setImprovementType(T(imp[b]))
		sites.append((n.lower(), p.getX(), p.getY()))
		log("R9 PIC %s at (%d,%d) alone, (%d,%d) with %s, terrain %s" % (n, p.getX(), p.getY(), q.getX(), q.getY(), imp[b], GC.getTerrainInfo(p.getTerrainType()).getType()))
		if n == "HELIOPAUSE":
			u = pl.initUnit(T("UNIT_SOLARSAIL_WORKER"), p.getX(), p.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
			log("R9 PIC a Solarsail worker on the Heliopause plot: %s" % (u is not None))
	if only:
		PP["only"] = 1
		return sites
	# feature plots
	for n, feat in (("CARBONACEOUS_ASTEROID", "FEATURE_ASTEROIDS"), ("SCATTERED_DISC_OBJECT", "FEATURE_OORT_CLOUD")):
		p, q = pairSite(terr["BONUS_HZ_" + n])
		if p is None or T(feat) < 0:
			continue
		for z in (p, q):
			z.setFeatureType(T(feat), 0)
			z.setBonusType(T("BONUS_HZ_" + n))
		q.setImprovementType(T(imp["BONUS_HZ_" + n]))
		sites.append(("%s_on_%s" % (n.lower(), feat[8:].lower()), p.getX(), p.getY()))
		log("R9 PIC %s on %s at (%d,%d) / (%d,%d)" % (n, feat, p.getX(), p.getY(), q.getX(), q.getY()))
	# the habitat
	cp, cq = pairSite(["TERRAIN_CISLUNAR_SPACE"])
	c = pl.initCity(cp.getX(), cp.getY())
	c.setPopulation(60)
	c.setCulture(iP, 20000, True)		# run r9_pictures: 50,000,000 spread the borders over the map - natural-wonder discovery popups
	for t in ("BUILDING_SPACE_COLONY_CISLUNAR", "BUILDING_HZ_BERNAL_SPHERE", "BUILDING_HZ_STANFORD_TORUS"):
		if T(t) >= 0:
			c.changeHasBuilding(T(t), True)
	for n in LODES:
		c.changeFreeBonus(T("BONUS_HZ_" + n), 1)
	for g in ("CARBONYL_IRON", "FREEFALL_BEARINGS", "EPITAXY_WAFERS", "FABBER_KITS"):
		c.changeFreeBonus(T("BONUS_HZ_" + g), 1)
	PP["city"] = c.getID()
	log("R9 PIC habitat %s at (%d,%d), 60 citizens, every BR resource and BI good handed to it; has Lagrange Point %s" % (c.getName(), c.getX(), c.getY(),
		c.hasBonus(T("BONUS_HZ_LAGRANGE_POINT"))))
	return sites


def _noUnits():
	pl = GC.getPlayer(GC.getGame().getActivePlayer())
	for u in list(pl.units()):
		if GC.getUnitInfo(u.getUnitType()).isFound():
			u.getGroup().setActivityType(ActivityTypes.ACTIVITY_SLEEP)
	CyInterface().clearSelectionList()


def _closeDiplo():
	try:
		CyDiplomacy().closeScreen()
	except:
		pass


def _cityTabs(tab, bonus):
	import CvScreensInterface
	import CvScreenEnums
	mi = CvScreensInterface.mainInterface
	screen = CyGInterfaceScreen("MainInterface", CvScreenEnums.MAIN_INTERFACE)
	mi.openCityTab(screen, tab)
	if bonus is not None:
		mi.iShowBonus = bonus
		mi.buildCityListRight(screen, mi.InCity)
	log("R9 PIC city screen: tab %d, right list %s" % (tab, bonus))


def _queueR9():
	c = GC.getPlayer(GC.getGame().getActivePlayer()).getCity(PP["city"])
	c.pushOrder(OrderTypes.ORDER_CONSTRUCT, T("BUILDING_HZ_CHARTER_ACADEMY"), -1, False, False, True, True)
	log("R9 PIC habitat producing: %s" % c.getProductionName())


def _survey():
	pl = GC.getPlayer(GC.getGame().getActivePlayer())
	n = clearBR()
	log("R9 PIC survey: %d BR copies taken off the map for the question" % n)
	import HzFirmament
	log("R9 PIC survey: canSurvey-relevant counts - BR copies missing %d of %d" % (len(HzFirmament._missingLodes()), len(HzFirmament._lodes())))
	pl.trigger(T("EVENTTRIGGER_HZ_LODES_SURVEY"))


def onStart():
	try:
		GAME = GC.getGame()
		if not GAME.isDebugMode():
			GAME.toggleDebugMode()
		iP = GAME.getActivePlayer()
		# while player 0 is on AI autoplay, every popup of the setup (era changes from the granted technologies, natural
		# wonders discovered) is dropped (CvPlayer::addPopup ignores non-human players); then it is human again
		GAME.setAIAutoPlay(iP, 1)
		sites = setup()
		if PP.has_key("city"):
			_queueR9()
		GAME.setAIAutoPlay(iP, 0)
		log("R9 PIC setup done with player %d on autoplay; human again: %s" % (iP, GC.getPlayer(iP).isHuman()))
		wait(5)
		splash_close()
		wait(2)
		splash_close()
		do(_closeDiplo)
		do(_noUnits)
		interface("hideall")
		wait(4)
		if sites:
			look(sites[0][1], sites[0][2], ZD)
			wait(1)
			shot("_throwaway_start", differ=False)
			wait(10)
		for name, x, y in sites:
			for z, zn in ((ZD, "default"), (ZC, "close")):
				splash_close()
				look(x, y, z)
				wait(4)
				splash_close()
				wait(1)
				shot("model_%s_%s" % (name, zn))
		interface("show")
		if PP.get("only"):
			then_finish("firmament pictures (only %s) done" % cfg.get("scn_only"))
			return
		wait(2)
		c = GC.getPlayer(GAME.getActivePlayer()).getCity(PP["city"])
		look(c.getX(), c.getY(), ZD)
		wait(2)
		city_screen(c)
		wait(4)
		do(_cityTabs, 2, 1)
		wait(3)
		shot("city_screen_buildings_mapbonuses")
		do(_cityTabs, 3, 2)
		wait(3)
		shot("city_screen_wonders_products")
		city_close()
		wait(2)
		for kind, ty in (("building", "BUILDING_HZ_CHARTER_ACADEMY"), ("building", "BUILDING_HZ_COMMONS_BROADCASTING_TRUST"),
				("bonus", "BONUS_HZ_LAGRANGE_POINT"), ("bonus", "BONUS_HZ_HELIOPAUSE"), ("concept", "CONCEPT_HZ_FIRMAMENT_OVERVIEW"),
				("concept", "CONCEPT_HZ_FIRMAMENT_CHARTERS")):
			pedia(kind, ty)
			wait(3)
			shot("pedia_%s" % ty.lower())
			pedia_close()
			wait(1)
		splash("BUILDING_HZ_GLASERS_POWERSAT", c)
		wait(1)
		shot("splash_glasers_powersat_0s")
		wait(5)
		shot("splash_glasers_powersat_5s")
		splash_close()
		wait(2)
		do(_survey)
		wait(4)
		shot("survey_popup")
		wait(2)
		shot("survey_popup_b", differ=False)
	except:
		fail("firmament pictures onStart")
	then_finish("firmament pictures done")
