# driver.py - runs the map script through civstub's copy of the engine's map generation sequence and
# writes what came out as plain "key=value" lines.  Common subset of Python 2.4 and Python 3; exec'd by
# the host in the same namespace as civstub.py.  The host provides:
#     SCRIPT   path of the map script under test        MGU   path of the copy of CvMapGeneratorUtil.py
#     LOAD     function(path, dict) that executes a source file
#     JOBS     list of (size, option, seed, climate, sealevel, players, mode, dump) tuples
#              mode: "model" = stand-in found values, "zero" = every found value 0 (worst case), "none" = no starts
#              dump: 1 = add an ASCII picture of the map
#     OUT      output path                               PYTAG  text naming the interpreter
#
# Running the same JOBS under both interpreters must give byte-identical files (except the first line).

SPACE_FEATURES = ("FEATURE_ASTEROIDS", "FEATURE_OORT_CLOUD", "FEATURE_SEDNOID", "FEATURE_PLANETARY_RING",
	"FEATURE_SMALL_MOON", "FEATURE_CRATER_SMALL", "FEATURE_CRATER_MEDIUM", "FEATURE_CRATER_LARGE")

def cksum(lValues):
	s1 = 1
	s2 = 0
	for v in lValues:
		s1 = (s1 + int(v) + 7) % 65521
		s2 = (s2 + s1) % 65521
	return s2 * 65536 + s1

def format_exception():
	t = sys.exc_info()
	lines = ["%s: %s" % (getattr(t[0], "__name__", str(t[0])), t[1])]
	tb = t[2]
	while tb is not None:
		lines.append("  at %s:%d in %s" % (tb.tb_frame.f_code.co_filename, tb.tb_lineno, tb.tb_frame.f_code.co_name))
		tb = tb.tb_next
	return "\n".join(lines)

class Sink(object):
	def write(self, s):
		pass
	def flush(self):
		pass

def kind_names(script):
	d = {}
	for k in script.__dict__.keys():
		if k[:2] == "K_" and isinstance(script.__dict__[k], INT_TYPES):
			d[script.__dict__[k]] = k[2:]
	return d

def count_by(lKeys):
	d = {}
	for k in lKeys:
		d[k] = d.get(k, 0) + 1
	return d

def emit_counts(out, sPrefix, d):
	keys = list(d.keys())
	keys.sort()
	for k in keys:
		out.append("%s.%s=%d" % (sPrefix, k, d[k]))

def river_census(geo, kEarth):
	iEarth = 0
	iSpace = 0
	for i in range(G.numPlots):
		n = 0
		if G.nOf[i]:
			n += 1
		if G.wOf[i]:
			n += 1
		if n:
			if geo.kind[i] == kEarth:
				iEarth += n
			else:
				iSpace += n
	return (iEarth, iSpace)

def run_job(script, job, out):
	(iSize, iOption, iSeed, iClimate, iSeaLevel, iPlayers, sMode, iDump) = job
	out.append("RUN size=%d option=%d seed=%d climate=%d sealevel=%d players=%d mode=%s" % (iSize, iOption, iSeed, iClimate, iSeaLevel, iPlayers, sMode))
	# a fresh copy of the script per map, as the game does (module state must not leak between maps)
	script = load_script(LOAD, SCRIPT)
	stage = {}
	names = kind_names(script)
	kEarth = script.K_EARTH
	kRim = script.K_RIM

	def hook(sStage):
		geo = script.getGeometry()
		if sStage == "plots":
			stage["plots"] = G.plotType[:]
		elif sStage == "rivers":
			stage["riversBefore"] = river_census(geo, kEarth)
		elif sStage == "lakes":
			stage["riversAfter"] = river_census(geo, kEarth)
			iLakes = 0
			iTouch = 0
			iElsewhere = 0
			for i in range(G.numPlots):
				if G.plotType[i] == PLOT_OCEAN and stage["plots"][i] != PLOT_OCEAN:
					if geo.kind[i] != kEarth:
						iElsewhere += 1
						continue
					iLakes += 1
					# the DLL's rule: a lake is made only where no water is next to the plot
					for k in G.nb[i]:
						if k >= 0 and G.plotType[k] == PLOT_OCEAN:
							iTouch += 1
			stage["lakes"] = iLakes
			stage["lakesTouchingWater"] = iTouch
			stage["lakesOffEarth"] = iElsewhere

	generate_map(script, iSize, iOption, iSeed, iClimate, iSeaLevel, iPlayers, hook)
	geo = script.getGeometry()
	iW = G.W
	n = G.numPlots
	out.append("W=%d" % G.W)
	out.append("H=%d" % G.H)
	out.append("plots=%d" % n)
	out.append("rEarth=%.4f" % geo.rEarth)
	out.append("latitude.top=%d" % G.top)
	out.append("latitude.bottom=%d" % G.bottom)

	# zones
	kinds = {}
	for i in range(n):
		k = names[geo.kind[i]]
		kinds[k] = kinds.get(k, 0) + 1
	emit_counts(out, "kind", kinds)

	# bodies
	for j in range(len(geo.bodyName)):
		sName = geo.bodyName[j]
		lPlots = geo.bodyPlots[sName]
		out.append("body.%s=%d" % (sName, len(lPlots)))
		d = count_by([TERRAINS[G.terrain[i]][0] for i in lPlots])
		emit_counts(out, "bodyterrain.%s" % sName, d)
		iFound = 0
		for i in lPlots:
			if TERRAINS[G.terrain[i]][2] and G.plotType[i] != PLOT_OCEAN:
				iFound += 1
		out.append("bodyfoundable.%s=%d" % (sName, iFound))
	for (sName, bRing, lMoons, lSmall, a) in geo.giants:
		out.append("ringplots.%s=%d" % (sName, len(geo.ringPlots[sName])))
		out.append("smallmoonseats.%s=%d" % (sName, len(geo.smallMoonPlots[sName])))
	out.append("methaneplots=%d" % len(geo.methanePlots))

	# terrain: space terrains everywhere, Earth terrains by name too
	terr = {}
	for i in range(n):
		t = TERRAINS[G.terrain[i]][0]
		terr[t] = terr.get(t, 0) + 1
	emit_counts(out, "terrain", terr)

	# features by zone
	feat = {}
	mismatch = {}
	iBadTerrain = 0
	iSpaceOnEarth = 0
	iEarthInSpace = 0
	for i in range(n):
		f = G.feature[i]
		if f < 0:
			continue
		sF = FEATURES[f][0]
		k = geo.kind[i]
		key = "%s@%s" % (sF, names[k])
		feat[key] = feat.get(key, 0) + 1
		if not G.terrain[i] in FEATURE_TERRAINS[f]:
			if sF in SPACE_FEATURES or not (k == kEarth or k == kRim):
				iBadTerrain += 1
			else:
				# Earth: MGU places water features before placeC2CBonuses turns the water into its
				# climate variants; listed for information
				sKey = "%s@%s" % (sF, TERRAINS[G.terrain[i]][0])
				mismatch[sKey] = mismatch.get(sKey, 0) + 1
		bEarthZone = (k == kEarth or k == kRim)
		if sF in SPACE_FEATURES:
			if bEarthZone:
				iSpaceOnEarth += 1
		elif not bEarthZone:
			iEarthInSpace += 1
	emit_counts(out, "feature", feat)
	tot = {}
	for key in feat.keys():
		sF = key.split("@")[0]
		tot[sF] = tot.get(sF, 0) + feat[key]
	emit_counts(out, "featuretotal", tot)
	out.append("check.spaceFeatureOnInvalidTerrain=%d" % iBadTerrain)
	emit_counts(out, "info.earthFeatureVsFinalTerrain", mismatch)
	out.append("check.spaceFeatureOnEarth=%d" % iSpaceOnEarth)
	out.append("check.earthFeatureInSpace=%d" % iEarthInSpace)
	out.append("check.featureWithoutArtVariety=%d" % G.varietyTrouble)

	# Earth
	iLand = 0
	iHills = 0
	iPeaks = 0
	for i in geo.earthPlots:
		pt = G.plotType[i]
		if pt != PLOT_OCEAN:
			iLand += 1
			if pt == PLOT_HILLS:
				iHills += 1
			elif pt == PLOT_PEAK:
				iPeaks += 1
	iDisc = len(geo.earthPlots) + len(geo.rimPlots)
	iLand0 = 0
	for i in geo.earthPlots:
		if stage["plots"][i] != PLOT_OCEAN:
			iLand0 += 1
	out.append("earth.disc=%d" % iDisc)
	out.append("earth.landGenerated=%d" % iLand0)
	out.append("earth.landShareGeneratedPermille=%d" % ((iLand0 * 1000) // iDisc))
	out.append("earth.landFinal=%d" % iLand)
	out.append("earth.landShareFinalPermille=%d" % ((iLand * 1000) // iDisc))
	out.append("earth.hills=%d" % iHills)
	out.append("earth.peaks=%d" % iPeaks)
	iOpen = 0
	for i in geo.startPlots:
		if G.plotType[i] == PLOT_LAND or G.plotType[i] == PLOT_HILLS:
			iOpen += 1
	out.append("earth.startZonePlots=%d" % len(geo.startPlots))
	out.append("earth.startZoneOpen=%d" % iOpen)
	iRimLand = 0
	for i in geo.rimPlots:
		if G.plotType[i] != PLOT_OCEAN:
			iRimLand += 1
	out.append("check.rimLand=%d" % iRimLand)
	# land areas on Earth
	recalc_areas()
	sizes = {}
	for i in geo.earthPlots:
		if G.plotType[i] != PLOT_OCEAN:
			a = G.areaId[i]
			sizes[a] = sizes.get(a, 0) + 1
	lSizes = list(sizes.values())
	lSizes.sort()
	lSizes.reverse()
	out.append("earth.landAreas=%d" % len(lSizes))
	out.append("earth.biggestAreas=%s" % ",".join([str(v) for v in lSizes[:5]]))
	out.append("map.landPlots=%d" % G.landPlots)

	# space must be flat land, with Titan's seas the only water; categories must match the zone
	iSpaceWater = 0
	iSpaceRelief = 0
	iWrongCategory = 0
	methane = {}
	for i in geo.methanePlots:
		methane[i] = 1
	iMethaneTerrain = TERRAIN_INDEX["TERRAIN_METHANE_OCEAN"]
	iMethaneOk = 0
	for i in range(n):
		k = geo.kind[i]
		cats = TERRAINS[G.terrain[i]][4]
		if k == kEarth or k == kRim:
			if not "MAPCATEGORY_EARTH" in cats:
				iWrongCategory += 1
			continue
		if "MAPCATEGORY_EARTH" in cats:
			iWrongCategory += 1
		pt = G.plotType[i]
		if pt == PLOT_OCEAN:
			if i in methane and G.terrain[i] == iMethaneTerrain:
				iMethaneOk += 1
			else:
				iSpaceWater += 1
		elif pt != PLOT_LAND:
			iSpaceRelief += 1
	out.append("check.spaceWaterOtherThanMethane=%d" % iSpaceWater)
	out.append("check.spaceHillsOrPeaks=%d" % iSpaceRelief)
	out.append("check.terrainCategoryVsZone=%d" % iWrongCategory)
	out.append("titan.methaneSeas=%d" % iMethaneOk)
	iTitan = TERRAIN_INDEX["TERRAIN_TITAN"]
	iBadShore = 0
	for i in geo.methanePlots:
		for k in G.nb[i]:
			if k < 0 or G.terrain[k] != iTitan:
				iBadShore += 1
	out.append("check.methaneNeighbourNotTitan=%d" % iBadShore)
	out.append("check.plotTypeFlippedByTerrain=%d" % G.waterFlips)

	# rivers and lakes
	out.append("rivers.edgesEarth.afterDllRiverPass=%d" % stage["riversBefore"][0])
	out.append("rivers.edgesSpace.afterDllRiverPass=%d" % stage["riversBefore"][1])
	out.append("rivers.edgesEarth.afterAddLakes=%d" % stage["riversAfter"][0])
	out.append("rivers.edgesSpace.afterAddLakes=%d" % stage["riversAfter"][1])
	(iE, iS) = river_census(geo, kEarth)
	out.append("rivers.edgesEarth.final=%d" % iE)
	out.append("rivers.edgesSpace.final=%d" % iS)
	iLeft = 0
	for i in range(n):
		if geo.kind[i] != kEarth and (G.riverID[i] != -1 or G.cross[i] != 0 or G.riverWE[i] != -1 or G.riverNS[i] != -1):
			iLeft += 1
	out.append("check.riverTracesOutsideEarth=%d" % iLeft)
	out.append("lakes.madeByScript=%d" % stage["lakes"])
	out.append("check.lakeNextToWater=%d" % stage["lakesTouchingWater"])
	out.append("check.lakeOutsideEarth=%d" % stage["lakesOffEarth"])
	iLakePlots = 0
	iLakeTerrain = 0
	for i in geo.earthPlots:
		if G.plotType[i] == PLOT_OCEAN and is_lake(i):
			iLakePlots += 1
			if TERRAINS[G.terrain[i]][0] in ("TERRAIN_LAKE", "TERRAIN_LAKE_SHORE"):
				iLakeTerrain += 1
	out.append("lakes.earthLakePlotsFinal=%d" % iLakePlots)
	out.append("lakes.withLakeTerrain=%d" % iLakeTerrain)
	iFresh = 0
	for i in range(n):
		if geo.kind[i] != kEarth and geo.kind[i] != kRim and is_fresh_water(i):
			iFresh += 1
	out.append("check.freshWaterInSpace=%d" % iFresh)

	# climate
	zones = count_by([str(z) for z in G.climateZone])
	emit_counts(out, "climateZoneRows", zones)
	lLat = []
	for y in (0, int(geo.cy - geo.rEarth * geo.ry) + 1, int(geo.cy), int(geo.cy + geo.rEarth * geo.ry), G.H - 1):
		lLat.append("%d:%d" % (y, latitude(y * iW)))
	out.append("latitude.engineAtRows=%s" % ",".join(lLat))
	water = {}
	for i in geo.earthPlots + geo.rimPlots:
		if G.plotType[i] == PLOT_OCEAN:
			t = TERRAINS[G.terrain[i]][0]
			water[t] = water.get(t, 0) + 1
	emit_counts(out, "earthwater", water)

	# starting plots
	if sMode != "none":
		starts = assign_starts(script, iPlayers, sMode)
		start = {}
		for i in geo.startPlots:
			start[i] = 1
		iBad = 0
		lXY = []
		for i in starts:
			if i < 0 or not i in start or G.plotType[i] == PLOT_OCEAN or G.plotType[i] == PLOT_PEAK:
				iBad += 1
			lXY.append("%d/%d" % (i % iW, i // iW))
		iMin = 99999
		for a in range(len(starts)):
			for b in range(a + 1, len(starts)):
				d = max(abs(starts[a] % iW - starts[b] % iW), abs(starts[a] // iW - starts[b] // iW))
				if d < iMin:
					iMin = d
		out.append("starts.plots=%s" % ",".join(lXY))
		out.append("starts.distinct=%d" % len(count_by(starts)))
		out.append("check.badStarts=%d" % iBad)
		out.append("starts.minStepDistance=%d" % iMin)
		# 2026-11-17 (r10-tools): capitals on polar ground (TERRAIN_ICE / TERRAIN_PERMAFROST) and the non-polar
		# flat / hilly land of the start zone that was there to choose from
		lPolar = []
		for i in starts:
			if i >= 0 and TERRAINS[G.terrain[i]][0] in ("TERRAIN_ICE", "TERRAIN_PERMAFROST"):
				lPolar.append("%d/%d" % (i % iW, i // iW))
		iCand = 0
		for i in geo.startPlots:
			if G.plotType[i] != PLOT_OCEAN and G.plotType[i] != PLOT_PEAK and not TERRAINS[G.terrain[i]][0] in ("TERRAIN_ICE", "TERRAIN_PERMAFROST"):
				iCand += 1
		out.append("starts.polar=%d %s" % (len(lPolar), ",".join(lPolar)))
		out.append("starts.nonPolarCandidates=%d" % iCand)
		iPolarBad = 0
		if iCand >= len(starts):
			iPolarBad = len(lPolar)
		out.append("check.polarStartWithCandidates=%d" % iPolarBad)
		iRange = starting_plot_range()
		out.append("starts.dllRangeWithoutModifier=%d" % G.rawRange)
		out.append("starts.modifier=%d" % G.lastModifier)
		out.append("starts.dllRange=%d" % iRange)
		out.append("starts.modifierCalls=%d" % G.modifierCalls)

	# bookkeeping
	out.append("check.unknownInfoTypes=%s" % ",".join(G.unknownTypes))
	out.append("check.unknownDefines=%s" % ",".join(G.unknownDefines))
	out.append("check.randGetZero=%d" % G.randZero)
	out.append("engine.textOut=%d" % len(G.textOut))
	out.append("engine.fractals=%d/%d" % (G.fractalsInit, G.fractalsMade))
	out.append("engine.naturalWonderCalls=%d" % G.naturalWonderCalls)
	out.append("rng.calls=%d" % G.mapRng.calls)
	out.append("rng.seedAfter=%d" % G.mapRng.seed)
	lTags = []
	for k in G.randLog.keys():
		if k is not None and k[:3] == "Sol":
			lTags.append(k)
	lTags.sort()
	for k in lTags:
		out.append("rng.byTag.%s=%d" % (k.replace(" ", "_"), G.randLog[k]))
	out.append("sum.plotType=%d" % cksum(G.plotType))
	out.append("sum.terrain=%d" % cksum(G.terrain))
	out.append("sum.feature=%d" % cksum(G.feature))
	out.append("sum.variety=%d" % cksum(G.variety))
	out.append("sum.rivers=%d" % cksum(G.nOf + G.wOf))
	out.append("sum.bonus=%d" % cksum(G.bonus))
	out.append("sum.improvement=%d" % cksum(G.improvement))
	out.append("sum.starts=%d" % cksum(G.starting))

	if iDump:
		out.append("MAP")
		symbols = {"TERRAIN_SUN": "*", "TERRAIN_MERCURY": "m", "TERRAIN_JUPITER": "J", "TERRAIN_SATURN": "S", "TERRAIN_URANUS": "U",
			"TERRAIN_NEPTUNE": "N", "TERRAIN_IO": "i", "TERRAIN_EUROPA": "e", "TERRAIN_GANYMEDE": "g", "TERRAIN_CALLISTO": "c",
			"TERRAIN_TITAN": "T", "TERRAIN_ENCELADUS": "n", "TERRAIN_UMBRIEL": "u", "TERRAIN_TRITON": "t", "TERRAIN_METHANE_OCEAN": "~",
			"TERRAIN_ORBIT": "o", "TERRAIN_CISLUNAR_SPACE": ",", "TERRAIN_INNER_SOLAR_SYSTEM": ".", "TERRAIN_OUTER_SOLAR_SYSTEM": ":",
			"TERRAIN_TRANSNEPTUNIAN_SPACE": ";", "TERRAIN_ASTEROID_SURFACE": "A", "TERRAIN_KUIPER_BELT_OBJECT": "K",
			"TERRAIN_MARTIAN_ICE": "I"}
		fsym = {"FEATURE_ASTEROIDS": "a", "FEATURE_OORT_CLOUD": "%", "FEATURE_SEDNOID": "s", "FEATURE_PLANETARY_RING": "=",
			"FEATURE_SMALL_MOON": "@", "FEATURE_CRATER_SMALL": "x", "FEATURE_CRATER_MEDIUM": "x", "FEATURE_CRATER_LARGE": "X"}
		y = G.H - 1
		while y >= 0:
			row = []
			for x in range(iW):
				i = y * iW + x
				k = geo.kind[i]
				t = TERRAINS[G.terrain[i]][0]
				f = G.feature[i]
				if G.starting[i]:
					c = "$"
				elif f >= 0 and FEATURES[f][0] in fsym:
					c = fsym[FEATURES[f][0]]
				elif k == kEarth or k == kRim:
					pt = G.plotType[i]
					if pt == PLOT_OCEAN:
						if is_lake(i):
							c = "L"
						else:
							c = " "
					elif G.nOf[i] or G.wOf[i]:
						c = "r"
					elif pt == PLOT_PEAK:
						c = "^"
					elif pt == PLOT_HILLS:
						c = "h"
					else:
						c = "#"
				elif t in symbols:
					c = symbols[t]
				elif t[:13] == "TERRAIN_LUNAR":
					c = "M"
				elif t[:15] == "TERRAIN_MARTIAN":
					c = "R"
				elif t[:13] == "TERRAIN_VENUS":
					c = "V"
				else:
					c = "?"
				row.append(c)
			out.append("".join(row))
			y -= 1
		out.append("ENDMAP")
	out.append("END")

def main():
	out = ["driver under %s" % PYTAG]
	stdout = sys.stdout
	sys.stdout = Sink()
	try:
		try:
			install_modules(LOAD, MGU)
			out.append("stub methods checked against the DLL binding table: %d (argument count not determinable from source: %d)" % (len(API_CHECKED), len(API_UNVERIFIED)))
			for job in JOBS:
				try:
					run_job(None, job, out)
				except Exception:
					out.append("EXCEPTION " + format_exception())
					out.append("END")
		except Exception:
			out.append("EXCEPTION " + format_exception())
	finally:
		sys.stdout = stdout
	f = open(OUT, "w")
	f.write("\n".join(out) + "\n")
	f.close()

main()
