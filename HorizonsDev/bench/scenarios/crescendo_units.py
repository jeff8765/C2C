# Scenario for the bench hook (Python 2.4): round 8 "Crescendo", baseline 4a / Stage 2.3 - TRAINABLE UNITS per tech
# column.  New game (bench.py run ... quickstart=1 Map=C2C_Continents WorldSize=WORLDSIZE_DUEL); everything happens in
# onStart, then the run ends itself.  Results: bench\CRESCENDO_TESTS.md.
#   A test civilization (CIVILIZATION_AMERICA, the player's own, added in a free slot as round 7 did) gets ONE coastal
#   city (next to the largest water body) with 50 citizens that owns EVERY building, every resource (free bonus), every
#   religion and every corporation that will stay.  Then, for every tech column c of the tree (grid x of the enabled
#   technologies, ascending), it is given exactly the enabled technologies with grid x <= c (technologies the engine
#   hands out on top - free techs of buildings / first discoveries - are taken away again and counted) and the list of
#   units with CyCity.canTrain(u, False, False, False, False) is written.  canTrain applies the upgrade hiding rule
#   (a city cannot train a unit while ALL its upgrade targets are available, CvCity.cpp 2301): a live unit that vanishes
#   from a column where it was trainable after round 8's new upgrade edges is a content fault.
#   ctl scn_out=<folder>: where the dump files go (default: the run folder):
#     units_by_column.tsv   column, techs given, techs owned, units trainable, the unit Types
#     units_span.tsv        per unit: first / last column trainable, columns trainable, columns it vanished after appearing
#     tech_columns.tsv      every technology: Type, grid x, grid y, era, disabled
#     units_setup.txt       what the test city got
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "crescendo_lib.py"), globals())
OUTD = cfg.get("scn_out", outdir)


def findSlot():
	for i in xrange(GC.getMAX_PC_PLAYERS()):
		p = GC.getPlayer(i)
		if not p.isEverAlive() and not p.isAlive():
			return i
	return -1


def addAmerica():
	civ = T("CIVILIZATION_AMERICA")
	used = {}
	for i in xrange(GC.getMAX_PLAYERS()):
		p = GC.getPlayer(i)
		if p.isAlive():
			used[p.getLeaderType()] = 1
			if p.getCivilizationType() == civ and not p.isNPC():
				return i, "an existing player"
	slot = findSlot()
	lead = -1
	info = GC.getCivilizationInfo(civ)
	for l in xrange(GC.getNumLeaderHeadInfos()):
		if info.isLeaders(l) and not used.has_key(l):
			lead = l
			break
	if slot < 0 or lead < 0:
		return -1, "no slot / leader (slot %d, leader %d)" % (slot, lead)
	GC.getGame().addPlayer(slot, lead, civ, False)
	GC.getPlayer(slot).setAlive(True, False)
	return slot, "added (leader %s)" % GC.getLeaderHeadInfo(lead).getType()


def coastalPlot():
	"""a free coastal land plot next to the largest water area, away from every unit and city"""
	MAP = GC.getMap()
	best = None
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if p.isWater() or p.isCity() or p.isPeak() or p.isImpassable() or not p.isCoastal() or p.getNumUnits() > 0 or p.getOwner() != -1:
			continue
		far = True
		for dx in xrange(-3, 4):
			for dy in xrange(-3, 4):
				q = MAP.plot(p.getX() + dx, p.getY() + dy)
				if q is not None and (q.isCity() or q.getNumUnits() > 0 or q.getOwner() != -1):
					far = False
		if not far:
			continue
		w = 0
		for dx in xrange(-1, 2):
			for dy in xrange(-1, 2):
				q = MAP.plot(p.getX() + dx, p.getY() + dy)
				if q is not None and q.isWater():
					w = max(w, q.area().getNumTiles())
		if best is None or w > best[0]:
			best = (w, p)
	return best


def removeExtras(team, iPlayer, want, tag, extras):
	"""take away technologies the engine handed out on top (free techs) - they would falsify the column"""
	n = 0
	for t in xrange(GC.getNumTechInfos()):
		if team.isHasTech(t) and not want[t]:
			team.setHasTech(t, False, iPlayer, False, False)
			extras.append((tag, GC.getTechInfo(t).getType()))
			n += 1
	return n


def onStart():
	t0 = time.clock()
	setup = []
	iP, how = addAmerica()
	note("U", "test civilization: player %d, %s" % (iP, how))
	if iP < 0:
		bad("U", "no test civilization")
		finish("units: no test civilization")
		return
	pl = GC.getPlayer(iP)
	team = GC.getTeam(pl.getTeam())
	bp = coastalPlot()
	if bp is None:
		bad("U", "no free coastal plot")
		finish("units: no coastal plot")
		return
	plot = bp[1]
	city = pl.initCity(plot.getX(), plot.getY())
	city.setPopulation(50)
	city.setCulture(iP, 5000, True)
	setup.append("player %d %s / %s, city %s at (%d, %d), largest adjacent water area %d tiles, coastal %s, population %d" % (iP,
		civName(pl), GC.getLeaderHeadInfo(pl.getLeaderType()).getType(), asc(city.getName()), plot.getX(), plot.getY(), bp[0],
		city.isCoastal(20), city.getPopulation()))
	# every building
	nB = GC.getNumBuildingInfos()
	t1 = time.clock()
	nGiven = 0
	notHeld = []
	for b in xrange(nB):
		if not city.hasBuilding(b):
			try:
				city.changeHasBuilding(b, True)
				nGiven += 1
			except:
				notHeld.append(GC.getBuildingInfo(b).getType())
	for b in xrange(nB):
		if not city.hasBuilding(b) and GC.getBuildingInfo(b).getType() not in notHeld:
			notHeld.append(GC.getBuildingInfo(b).getType())
	setup.append("buildings: %d infos, %d given in %.1f s, not held afterwards %d: %s" % (nB, nGiven, time.clock() - t1, len(notHeld), " ".join(notHeld)))
	nBon = 0
	for b in xrange(GC.getNumBonusInfos()):
		city.changeFreeBonus(b, 1)
		if city.hasBonus(b):
			nBon += 1
	setup.append("bonuses: %d infos, %d connected after the free bonus" % (GC.getNumBonusInfos(), nBon))
	nRel = 0
	for r in xrange(GC.getNumReligionInfos()):
		city.setHasReligion(r, True, False, False)
		if city.isHasReligion(r):
			nRel += 1
	nCor = 0
	for c in xrange(GC.getNumCorporationInfos()):
		city.setHasCorporation(c, True, False, False)
	cors = [GC.getCorporationInfo(c).getType() for c in xrange(GC.getNumCorporationInfos()) if city.isHasCorporation(c)]
	setup.append("religions %d of %d; corporations that stayed %d of %d: %s" % (nRel, GC.getNumReligionInfos(), len(cors), GC.getNumCorporationInfos(), " ".join(cors)))
	# the columns
	nT = GC.getNumTechInfos()
	grid = []
	tl = ["tech\tgrid_x\tgrid_y\tera\tdisabled"]
	for t in xrange(nT):
		info = GC.getTechInfo(t)
		tl.append("%s\t%d\t%d\t%d\t%d" % (info.getType(), info.getGridX(), info.getGridY(), info.getEra(), int(info.isDisable())))
		if not info.isDisable():
			grid.append((info.getGridX(), t))
	wfile2("tech_columns.tsv", tl)
	cols = []
	for x, t in grid:
		if x not in cols:
			cols.append(x)
	cols.sort()
	nU = GC.getNumUnitInfos()
	utype = [GC.getUnitInfo(u).getType() for u in xrange(nU)]
	want = [False] * nT
	extras = []
	rows = ["column\ttechs_given\ttechs_owned\tunits_trainable\tunits"]
	seen = {}
	t2 = time.clock()
	removeExtras(team, iP, want, "start", extras)
	for c in cols:
		for x, t in grid:
			if x == c:
				want[t] = True
				if not team.isHasTech(t):
					team.setHasTech(t, True, iP, False, False)
		removeExtras(team, iP, want, "col %d" % c, extras)
		missing = [GC.getTechInfo(t).getType() for t in xrange(nT) if want[t] and not team.isHasTech(t)]
		if missing:
			bad("U", "column %d: %d technologies did not stick: %s" % (c, len(missing), missing[:6]))
		units = []
		for u in xrange(nU):
			if city.canTrain(UnitTypes(u), False, False, False, False):
				units.append(utype[u])
				seen.setdefault(utype[u], []).append(c)
		nOwn = len([1 for t in xrange(nT) if team.isHasTech(t)])
		rows.append("%d\t%d\t%d\t%d\t%s" % (c, len([1 for w in want if w]), nOwn, len(units), " ".join(units)))
	wfile2("units_by_column.tsv", rows)
	span = ["unit\tfirst_col\tlast_col\tn_cols\tvanished_after_appearing"]
	nVan = 0
	for u in utype:
		cs = seen.get(u)
		if not cs:
			continue
		i0 = cols.index(cs[0])
		i1 = cols.index(cs[-1])
		gaps = [c for c in cols[i0:i1 + 1] if c not in cs]
		after = [c for c in cols[i1 + 1:]]
		if after:
			nVan += 1
		span.append("%s\t%d\t%d\t%d\t%s" % (u, cs[0], cs[-1], len(cs), ",".join([str(c) for c in gaps]) + ["", " | gone from %d" % (after and after[0] or 0)][int(bool(after))]))
	wfile2("units_span.tsv", span)
	setup.append("columns %d (%d..%d), %d enabled technologies, extras taken away %d %s" % (len(cols), cols[0], cols[-1], len(grid), len(extras), extras[:20]))
	setup.append("units ever trainable %d of %d; %d of them are gone again by the last column (upgrade hiding / obsolete)" % (len(seen), nU, nVan))
	wfile2("units_setup.txt", setup)
	for s in setup:
		note("U", s[:600])
	check("U", len(seen) > 300 and not [1 for r in rows[1:] if r.split("\t")[1] != r.split("\t")[2]], "%d columns walked in %.1f s: %d units trainable at some column; "
		"techs owned = techs given in every column" % (len(cols), time.clock() - t2, len(seen)))
	note("U", "done in %.1f s; files in %s" % (time.clock() - t0, OUTD))
	summary()
	log("R8 UNITS DONE")
	finish("crescendo_units done")


def wfile2(name, lines):
	p = os.path.join(OUTD, name)
	f = open(p, "w")
	f.write("\n".join(lines) + "\n")
	f.close()
	return p
