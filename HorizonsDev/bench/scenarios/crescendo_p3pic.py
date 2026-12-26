# Scenario for the bench hook (Python 2.4): round 8 follow-up update (installed 21:09) - Part 3b.
#   scn_mode=check    (A) load proof: the culture unit combats carried by units and named "Culture Units (<people>)";
#                     every re-skinned animal and every new improvement put on the map once (no pictures)
#   scn_mode=animals  (B) per animal: donor, UNIT_HZ_<X>, UNIT_SUBDUED_HZ_<X> side by side, default and closest zoom,
#                     two frames a second apart
#   scn_mode=impr     (B) the 13 improvement models on their terrains, alone and in 3 x 3 blocks, default zoom and closer
# Run with autorun=0 (the scene stays at turn 0), screenwidth=1600 screenheight=900, ctl:revpopup=0, ctl:wake=1,
# ctl:front=1 ctl:frontwhen=SCENARIO loaded for pictures.
from CvPythonExtensions import *
GC = CyGlobalContext()
PP = {"mode": cfg.get("scn_mode", "check"), "taken": []}
ZD = float(cfg.get("scn_zdef", "0.28"))
ZC = float(cfg.get("scn_zclose", "0.06"))
ANIMALS = (	# (donor art define, new animal, sea)
	("UNIT_ANIMAL_JAGUAR", "LEOPARD", 0), ("UNIT_PANTHER", "PUMA", 0), ("UNIT_WOLF", "COYOTE", 0),
	("UNIT_MUSKOX", "WILD_YAK", 0), ("UNIT_MOOSE", "IRISH_ELK", 0), ("UNIT_WHITE_RHINO", "WOOLLY_RHINOCEROS", 0),
	("UNIT_WOMBAT", "DIPROTODON", 0), ("UNIT_SEALION_LAND", "ELEPHANT_SEAL", 0), ("UNIT_HUMPBACK_WHALE", "SPERM_WHALE", 1),
	("UNIT_GIANT_SQUID", "COMMON_OCTOPUS", 1), ("UNIT_VULTURE", "ANDEAN_CONDOR", 0), ("UNIT_BALLPYTHON", "GREEN_ANACONDA", 0),
	("UNIT_MACAW", "RESPLENDENT_QUETZAL", 0), ("UNIT_TURKEY", "DODO", 0), ("UNIT_FLAMINGO", "WHITE_STORK", 0),
	("UNIT_ARMADILLO", "PANGOLIN", 0))
EARTH = ("TERRAIN_GRASSLAND", "TERRAIN_PLAINS", "TERRAIN_LUSH", "TERRAIN_SCRUB", "TERRAIN_TUNDRA", "TERRAIN_DESERT")
SEA = ("TERRAIN_OCEAN", "TERRAIN_COAST")
IMPR = (	# (terrain, [(improvement, block)])
	("TERRAIN_GREEN_MARS", [("PIONEER_CRUST", 3), ("TUNDRA_MEADOW", 3), ("BOREAL_WOODLAND", 3), ("OPEN_SKY_FIELDS", 3), ("STEPPE_FARMSTEAD", 3),
		("OPEN_AIR_TOWNSHIP", 3), ("CRATER_LAKE", 1), ("FROST_HARDY_ORCHARD", 1), ("FIELDS_BESIDE_FARMSTEAD", 0)]),
	("TERRAIN_GREEN_MOON", [("REGOLITH_GARDENS", 1), ("REGOLITH_GARDENS", 3)]),
	("TERRAIN_COAST", [("SALT_PANS", 1), ("MUSSEL_BOUCHOTS", 1), ("SHELLFISH_PARKS", 1), ("SALT_PANS", 3), ("MUSSEL_BOUCHOTS", 3), ("SHELLFISH_PARKS", 3)]),
	("TERRAIN_VENUS", [("AEROSTAT_HABITAT", 1), ("AEROSTAT_HABITAT", 3)]))


def T(s):
	return GC.getInfoTypeForString(s)


def far(x, y, d):
	for a, b in PP["taken"]:
		if max(abs(a - x), abs(b - y)) < d:
			return False
	return True


def rowPlots(sea, n, terrains=None, d=5):
	"""n plots in a row (x, x+1 ...) all land (or all water), no city, no peak, d plots from earlier rows"""
	MAP = GC.getMap()
	ids = terrains and [T(t) for t in terrains] or None
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		ok = True
		ps = []
		for i in xrange(n):
			q = MAP.plot(p.getX() + i, p.getY())
			if q is None or q.isCity() or q.isPeak() or q.isWater() != bool(sea) or q.getNumUnits() > 0 or q.getOwner() >= 0:
				ok = False
				break
			if ids is not None and q.getTerrainType() not in ids:
				ok = False
				break
			ps.append(q)
		if ok and far(p.getX(), p.getY(), d):
			for q in ps:
				PP["taken"].append((q.getX(), q.getY()))
			return ps
	return None


def donorUnit(tag):
	best = -1
	for u in xrange(GC.getNumUnitInfos()):
		try:
			ai = GC.getUnitInfo(u).getArtInfo(0, False)
			try:
				t = ai.getTag()
			except:
				t = ai.getType()
			if t == tag:
				ty = GC.getUnitInfo(u).getType()
				if best < 0 or (ty.find("SUBDUED") < 0 and GC.getUnitInfo(best).getType().find("SUBDUED") >= 0):
					best = u
		except:
			pass
	return best


def npcAnimalPlayer():
	for i in xrange(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(i)
		if pl.isAlive() and pl.isNPC() and pl.getCivilizationType() >= 0 and GC.getCivilizationInfo(pl.getCivilizationType()).getType().find("ANIMAL") >= 0:
			return i
	return GC.getGame().getActivePlayer()


def place(iP, u, p):
	if u < 0:
		return None
	pl = GC.getPlayer(iP)
	v = pl.initUnit(u, p.getX(), p.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
	try:
		v.getGroup().setActivityType(ActivityTypes.ACTIVITY_SLEEP)
	except:
		pass
	return v


def animals(bShots):
	iA = npcAnimalPlayer()
	iH = GC.getGame().getActivePlayer()
	log("R8 ANIMAL owner of the placed animals: player %d (%s, NPC %s)" % (iA, GC.getPlayer(iA).getCivilizationDescription(0), GC.getPlayer(iA).isNPC()))
	rows = []
	only = [s for s in cfg.get("scn_only", "").split(",") if s]
	for tag, x, sea in ANIMALS:
		if only and x not in only:
			continue
		ps = rowPlots(sea, 3, sea and SEA or EARTH, 4)
		if ps is None:
			log("R8 FAIL ANIMAL %s: no free row of 3 %s plots" % (x, ["land", "sea"][sea]))
			continue
		for q in ps:
			if q.getFeatureType() >= 0:
				q.setFeatureType(-1, 0)
		d = T(tag)	# the live donor unit (its art define is the re-skin's donor)
		n = T("UNIT_HZ_" + x)
		s = T("UNIT_SUBDUED_HZ_" + x)
		a = place(iA, d, ps[0])
		b = place(iA, n, ps[1])
		c = place(iA, s, ps[2])	# r8p3_animals: a unit of player 0 revealed natural wonders - their discovery popups covered frames
		log("R8 ANIMAL %s: donor %s (%s), new %s, subdued %s at %d,%d (%s)" % (x, d >= 0 and GC.getUnitInfo(d).getType() or "NONE", tag,
			b is not None, c is not None, ps[1].getX(), ps[1].getY(), GC.getTerrainInfo(ps[1].getTerrainType()).getType()))
		rows.append((x, ps[1].getX(), ps[1].getY()))
	return rows


def improvements():
	MAP = GC.getMap()
	out = []
	for terr, items in IMPR:
		it = T(terr)
		base = {"TERRAIN_GREEN_MARS": ("TERRAIN_GREEN_MARS", "TERRAIN_MARTIAN_BARREN", "TERRAIN_MARTIAN_DESERT", "TERRAIN_MARTIAN_PLAINS", "TERRAIN_MARTIAN_ROCKY", "TERRAIN_MARTIAN_DUNES"),
			"TERRAIN_GREEN_MOON": ("TERRAIN_GREEN_MOON", "TERRAIN_LUNAR_REGOLITH", "TERRAIN_LUNAR_MARE", "TERRAIN_LUNAR_HIGHLAND", "TERRAIN_LUNAR_DOME"),
			"TERRAIN_COAST": ("TERRAIN_COAST",), "TERRAIN_VENUS": ("TERRAIN_VENUS", "TERRAIN_VENUS_LOWLANDS", "TERRAIN_VENUS_HIGHLANDS")}[terr]
		for name, block in items:
			sea = terr == "TERRAIN_COAST" and block == 1 or 0
			if name == "FIELDS_BESIDE_FARMSTEAD":
				ps = rowPlots(0, 2, base, 3) or rowPlots(0, 2, EARTH, 3)
				if ps is None:
					log("R8 FAIL IMPR FIELDS beside FARMSTEAD: no plots")
					continue
				for q, nm in ((ps[0], "OPEN_SKY_FIELDS"), (ps[1], "STEPPE_FARMSTEAD")):
					flat(q, it)
					q.setImprovementType(T("IMPROVEMENT_HZ_" + nm))
				out.append(("fields_beside_farmstead", ps[0].getX(), ps[0].getY()))
				continue
			if terr == "TERRAIN_COAST":
				# coast plots in a row of 3 (3 x 3 blocks need 3 rows of coast: take a row of 3 and its neighbours that are coast)
				ps = rowPlots(1, block == 3 and 3 or 1, ("TERRAIN_COAST",), 5)
			else:
				ps = rowPlots(0, 3, base, 4) or rowPlots(0, 3, EARTH, 4)	# the body is small: Earth land made into it
			if ps is None:
				log("R8 FAIL IMPR %s on %s: no free plots" % (name, terr))
				continue
			c = ps[len(ps) / 2]
			cells = [c]
			if block == 3:
				cells = []
				for dx in (-1, 0, 1):
					for dy in (-1, 0, 1):
						q = MAP.plot(c.getX() + dx, c.getY() + dy)
						if q is not None and not q.isCity():
							cells.append(q)
			iImp = T("IMPROVEMENT_HZ_" + name)
			n = 0
			for q in cells:
				if terr == "TERRAIN_COAST":
					if not q.isWater():
						continue
					q.setTerrainType(TerrainTypes(it), True, True)
				else:
					flat(q, it)
				q.setImprovementType(iImp)
				n += q.getImprovementType() == iImp
				PP["taken"].append((q.getX(), q.getY()))
			if terr == "TERRAIN_COAST":
				# a live fishing-boats plot beside it
				for dx in (2, -2, 0):
					q = MAP.plot(c.getX() + dx, c.getY() + (dx == 0 and 2 or 0))
					if q is not None and q.isWater():
						q.setTerrainType(TerrainTypes(it), True, True)
						q.setImprovementType(T("IMPROVEMENT_FISHING_BOATS"))
						break
			log("R8 IMPR %s %s on %s at %d,%d: %d plots set" % (name, block == 3 and "3x3" or "alone", terr, c.getX(), c.getY(), n))
			out.append(("%s_%s" % (name.lower(), block == 3 and "3x3" or "alone"), c.getX(), c.getY()))
	return out


def flat(q, it):
	if q.getFeatureType() >= 0:
		q.setFeatureType(-1, 0)
	if q.isHills() or q.isPeak():
		q.setPlotType(PlotTypes.PLOT_LAND, True, True)
	if q.getTerrainType() != it:
		q.setTerrainType(TerrainTypes(it), True, True)


def check():
	n = 0
	bad = []
	desc = []
	for uc in xrange(GC.getNumUnitCombatInfos()):
		ty = GC.getUnitCombatInfo(uc).getType()
		if not ty.startswith("UNITCOMBAT_HZ_CULTURE_"):
			continue
		n += 1
		e = UnitCombatTypes(uc)
		us = [u for u in xrange(GC.getNumUnitInfos()) if GC.getUnitInfo(u).hasUnitCombat(e)]
		d = GC.getUnitCombatInfo(uc).getDescription()
		if not us or not d.startswith("Culture Units ("):
			bad.append((ty, len(us), d))
		if len(desc) < 3:
			desc.append("%s: %d unit(s) e.g. %s, named %r" % (ty, len(us), us and GC.getUnitInfo(us[0]).getType() or "-", d))
	if bad:
		log("R8 FAIL CULTURE %d culture unit combats, not carried / not named 'Culture Units (...)': %s" % (n, bad))
	else:
		log("R8 OK CULTURE all %d culture unit combats are carried by units and named 'Culture Units (<people>)': %s" % (n, desc))


def _closeDiplo():
	try:
		CyDiplomacy().closeScreen()
	except:
		pass


def _noUnits():
	iP = GC.getGame().getActivePlayer()
	pl = GC.getPlayer(iP)
	us = list(pl.units())
	scout = None
	for u in us:
		if GC.getUnitInfo(u.getUnitType()).isFound():
			u.getGroup().setActivityType(ActivityTypes.ACTIVITY_SLEEP)
		elif scout is None:
			scout = u
	CyInterface().clearSelectionList()
	if scout is not None:
		CyInterface().selectUnit(scout, True, False, False)


def onStart():
	try:
		GAME = GC.getGame()
		if PP["mode"] == "check":
			check()
			animals(False)
			improvements()
			log("R8 CHECK all placed")
			wait(3)
			then_finish("p3 check done")
			return
		# r8p3_animals: a placed unit met the AI and its first-contact diplomacy screen covered every frame - meet
		# everybody first, without diplomacy
		t0 = GC.getTeam(GC.getPlayer(GAME.getActivePlayer()).getTeam())
		for iT in xrange(GC.getMAX_PC_TEAMS()):
			if GC.getTeam(iT).isAlive() and iT != t0.getID():
				t0.meet(iT, False)
		if not GAME.isDebugMode():
			GAME.toggleDebugMode()
		if PP["mode"] == "animals":
			sites = animals(True)
		else:
			sites = improvements()
		wait(5)
		splash_close()
		wait(2)
		splash_close()
		do(_closeDiplo)
		do(_noUnits)
		wait(1)
		do(_closeDiplo)
		do(_noUnits)
		interface("hideall")
		wait(4)
		if cfg.get("scn_reverse") == "1":
			sites.reverse()
		if sites:
			look(sites[0][1], sites[0][2], ZD)
			wait(1)
			shot("_throwaway_start", differ=False)
			wait(12)
		for name, x, y in sites:
			for z, zn in ((ZD, "default"), (ZC, "close")):
				splash_close()
				look(x, y, z)
				wait(2)
				shot("%s_%s_a" % (name.lower(), zn))
				wait(1)
				shot("%s_%s_b" % (name.lower(), zn), differ=False)
		interface("show")
	except:
		fail("p3 pictures onStart")
	then_finish("p3 %s done" % PP["mode"])
