# Scenario for the bench hook (Python 2.4): round 9 "Firmament" - Stage 5 follow-up: WHY no AI worker improves a BR
# resource.  Same game as firmament_ai.py (loaded first; the map and random seeds are fixed, so the game is the one of
# run r9s5_r9).  At turn scn_br (counted like firmament_ai's marks), for every BR copy inside somebody's borders: the
# owner, the improvement it needs, that build's technology (known?), CyPlot.canBuild for the owner, the city whose
# work radius holds the plot (getWorkingCity), the owner's units that have the build (and where they are), the units
# with the build its orbital cities could train now, and the owner's worker count (AI_totalUnitAIs UNITAI_WORKER).
# Then "R9 AI DONE".
from CvPythonExtensions import *
import os
_D3 = os.path.dirname(cfg["scenario"])
execfile(os.path.join(_D3, "firmament_ai.py"), globals())
BRP = {"turn": cfgInt("scn_br", 10)}


def brProbe():
	MAP = GC.getMap()
	lists = AI.get("lists", [])
	imp4bonus = {}
	for r in lists:
		if r[0] == "R9I":
			for s in r[3].get("structs", "").split(","):
				if s:
					imp4bonus[s.split(":")[0]] = r[1]
	build4imp = {}
	for r in lists:
		if r[0] == "R9D":
			build4imp[r[3].get("imp", "")] = (r[1], r[3].get("tech", ""))
	brs = dict([(b, 1) for b in AI["br"]])
	nAll = 0
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		b = p.getBonusType(-1)
		if not brs.has_key(b):
			continue
		nAll += 1
		iO = p.getOwner()
		if iO < 0:
			continue
		pl = GC.getPlayer(iO)
		team = GC.getTeam(pl.getTeam())
		bt = GC.getBonusInfo(b).getType()
		imp = imp4bonus.get(bt, "?")
		build, tech = build4imp.get(imp, ("?", "?"))
		eB = T(build)
		eT = T(tech)
		hasT = eT >= 0 and team.isHasTech(eT)
		can = eB >= 0 and p.canBuild(eB, iO, False)
		wc = p.getWorkingCity()
		wcs = "none"
		if wc is not None:
			try:
				if wc.getOwner() >= 0:
					wcs = "%s (player %d, orbital %s)" % (asc(wc.getName()), wc.getOwner(), isOrbital(wc))
			except:
				wcs = "none (no city object)"
		units = []
		for u in pl.units():
			if eB >= 0 and GC.getUnitInfo(u.getUnitType()).hasBuild(BuildTypes(eB)):
				units.append("%s at (%d,%d)" % (GC.getUnitInfo(u.getUnitType()).getType(), u.getX(), u.getY()))
		trainable = {}
		withBuild = [iU for iU in xrange(GC.getNumUnitInfos()) if eB >= 0 and GC.getUnitInfo(iU).hasBuild(BuildTypes(eB))]
		for c in pl.cities():
			for iU in withBuild:
				# CyCity.canTrain(UnitTypes, bContinue, bTestVisible, bIgnoreCost, bIgnoreUpgrades)
				if c.canTrain(UnitTypes(iU), False, False, False, False):
					trainable[GC.getUnitInfo(iU).getType() + (isOrbital(c) and " (orbital city)" or " (other city)")] = 1
		notech = [GC.getUnitInfo(iU).getType() for iU in withBuild if GC.getUnitInfo(iU).getPrereqAndTech() >= 0
			and not team.isHasTech(GC.getUnitInfo(iU).getPrereqAndTech())]
		note("BR", "%s at (%d,%d) owner %d %s: improvement now %s; needs %s by %s, tech %s known %s; canBuild %s; work radius of %s; "
			"owner's workers (UNITAI_WORKER) %d; owner's units with the build %d %s; trainable now: %s; units with the build %d, "
			"their technology unknown: %s" % (
			bt.replace("BONUS_HZ_", ""), p.getX(), p.getY(), iO, civName(pl), p.getImprovementType(), imp, build, tech, hasT, can, wcs,
			pl.AI_totalUnitAIs(UnitAITypes.UNITAI_WORKER), len(units), units[:4], sorted(trainable.keys())[:6] or "none", len(withBuild),
			notech[:6]))
	note("BR", "BR copies on the map %d" % nAll)
	# charters: the heads need a Bernal Sphere in the city, 30 citizens and their technology
	eBer = T("BUILDING_HZ_BERNAL_SPHERE")
	heads = [T(r[1]) for r in lists if r[0] == "B" and r[1].startswith("BUILDING_HZ_CHARTER_") and r[3].get("incity", "") == "BUILDING_HZ_BERNAL_SPHERE"]
	bg = [T(r[1]) for r in lists if r[0] == "B" and r[2] == "BG"]
	for iP in players():
		pl = GC.getPlayer(iP)
		team = GC.getTeam(pl.getTeam())
		for c in pl.cities():
			if not isOrbital(c):
				continue
			techs = len([h for h in heads if team.isHasTech(GC.getBuildingInfo(h).getPrereqAndTech())])
			can = [GC.getBuildingInfo(h).getType().replace("BUILDING_HZ_", "") for h in heads if c.canConstruct(h, False, False, False)]
			has = [GC.getBuildingInfo(h).getType().replace("BUILDING_HZ_", "") for h in bg if c.hasBuilding(h)]
			q = asc(c.getProductionName())
			note("BR", "charters %d %s: pop %d, Bernal Sphere %s, charter heads with their technology %d of %d, can start %s, BG standing %s, building %s"
				% (iP, asc(c.getName()), c.getPopulation(), c.hasBuilding(eBer), techs, len(heads), can, has, q))


_onTurnAI2 = onTurn


def onTurn(iTurn):
	if AI["done"] or AI["t0"] is None:
		return
	_onTurnAI2(iTurn)
	if AI["seen"] % 30 == 0 or AI["seen"] == 10 or AI["seen"] == BRP["turn"]:
		note("BR", "probe at t+%d" % AI["seen"])
		run("BR", brProbe)
	if AI["seen"] == BRP["turn"]:
		AI["done"] = 1
		run("LOG", pyErrCheck, "LOG")
		log("R9 AI DONE")
		finish("firmament_aibr done")
