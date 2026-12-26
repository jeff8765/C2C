# COPY s5 by r10-bench (2026-11-17): the short S5 queue (queueNew) - the full queue is queueNew_full, unused.
# 2026-11-17 decision 40: D4a setup - site (d) is chosen (again) after every other site, at least 8 plots from all of
# them and from the capital (rc3_gfx7: the set-2 sites near (d) kept it in sight, so it never went into fog); the
# KFM checks K1: every art define of artdefine_overrides.tsv must have NO KFM and the override's model (decision 40).
# Base = r10-bench's rc3 copy (2026-11-17: + pickPair() when the greedy pickLand finds no two capital neighbours).
# 2026-11-17 r10-eng-probe after the rc3_gfx2 pictures (decision 36): D5 expects the pillage CHAIN (Stone ->
# Wooden Watchtower, then empty); picture set 2 (sites l-y, only when their Types are loaded): solar alone, the three
# solar rungs each beside a mine, town + solar, Airborne Wind, the five compact works models and both dig sites each
# beside a primary, the same-home pair Wayside Inn + Broadcast Mast (NW), and a windmill on flat land for the era art.
# Scenario for the bench hook (Python 2.4, tabs): round 10 "Strata", step E3 - drawing joined to the real layer state.
# PREPARED, NOT RUN (2026-11-16, r10-eng-probe).  Staging and commands: content\r10\ENGINE_GFX_BUILD.md section 6.
# Built on the probe scenario as the bench ran it (engine\probe\probe_gfx_v2.py: land sites picked greedily near the
# capital, mouse() steps answered by engine\probe\run\mouseserver.py) with r10-bench's two fixes taken over (the
# plot-type label order PEAK, HILLS, LAND, WATER; no CyUnit.isNone).
#
# Needs DLL rebuilt8-e3 (CyPlot.getDebugVisualInfo + core1 / core2's layer calls), the option entry and schema of
# core1 (core1\xml), core2's test content zDepend_Horizons_GX_CIV4ImprovementInfos.xml (+ Horizons_GL texts) and the
# generated plot-art file: gfx\out_v2\Assets\XML\Buildings\CIV4PlotLSystem.xml (layer table v2, with batch GL staged:
# all sites) or the E3 file gfx\out\... (make_layer_lsystem.py --v1: sites a-j, no CE / CW models of batch GL).
# New game, option ON (its default).
# Every layer is placed through the REAL rules: CyPlot.setImprovementType of a tagged type goes to a complementary
# place (core2's redirect); pillage = CyPlot.pillageImprovement(); removal = removeAdditionalImprovementType.
#
# Sites (owner player 0 unless said):
#   (a) Farm + Stone Watchtower (NW)          (b) Mine on hills + Wind Turbine (NE) + Stone Watchtower (NW)
#   (c) Town + Wind Turbine (NE)              (d) Forest, no primary + Stone Watchtower - FAR, unowned (fog per team)
#   (e) Fishing Boats + Sea Mill (NE)         (f) Farm + Windmill (NE, era art: industrial -> atomic)
#   (g) NO primary + Wind Turbine + Stone Watchtower, next to the capital = worked (decision 13 G15: proxies only,
#       no worked-land art)                   (h) Mine + Solar Panels (BAND: three front pieces SW S SE)
#   (i) Farm + Wind Turbine next to the capital, worked (the turbine turns)   (j) Farm + Groundwater Well (CW, west)
#       + Apiary (CE, east; only when batch GL is installed)   (k) Mine on hills + Qanat (CW) + Pumpjack (CE): the two side
#       homes beside a mine's heaps (only with batch GL; otherwise the site is left out)
# Checks (lines "E3 OK <name> ..." / "E3 FAIL <name> ..." / "E3 ..." in bench.log; the DLL's own lines in
# Logs\HorizonsVisualProxies.log):
#   D1 pictures of every site (default and close zoom) + overview      D2 animation frames of (i) and (b)
#   D3 era change of the owner: (b) mine and (f) windmill swap their era art; (g) (no primary) is redrawn too;
#      (y) a windmill without a primary on flat land (the rc3 picture of (f) in the atomic era showed the windmill's
#      art-define model at the centre instead of the atomic turbine at NE - a picture of the windmill alone decides)
#   D4 fog memory per team on (d): fogged + removed -> still drawn, active team remembers it, team 1 does not;
#      seen again -> gone       D5 pillage of (b): the newest layer follows its ImprovementPillage chain (decision 36:
#      INTENDED - Stone -> Wooden Watchtower), a second pillage empties the place
#   D6 counters after scripted selection / moves (+ real mouse hover / clicks when ctl:scn_mouse=1)
#   D7 save, then LEAVE TO THE MAIN MENU and load that save in the same process (CyInterface().exitingToMainMenu,
#      the hook's own loadfile call): map teardown with live proxies, a second game, and the layers redrawn after
#      load WITHOUT any call (the memory is saved now).  The scenario runs again on the load (flag file in outdir).
#   mode afterload (cfg scn_mode=afterload + scn_sites=<sites file>): the same D7 checks for a separate run 2 with
#      quickstart=1 "ctl:loadfile=<save>" (the bench's way of loading), if the in-process reload is not wanted.
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
ZD = float(cfg.get("scn_zdef", "0.28"))
ZC = float(cfg.get("scn_zclose", "0.12"))
PP = {"sites": {}}
ST = {"ok": 0, "fail": 0}
NAMES = "abcdefghij"
SAVE = os.path.join(outdir, "strata_gfx_d7.CivBeyondSwordSave")
SITES = os.path.join(outdir, "strata_gfx_sites.txt")
FLAG = os.path.join(outdir, "strata_gfx_reload.flag")
MSEQ = [0]
MHOLD = {}
RELOAD = {"t": None, "tries": 0}


def T(s):
	return GC.getInfoTypeForString(s)


def nm(e):
	if e < 0:
		return "-"
	return GC.getImprovementInfo(e).getType().replace("IMPROVEMENT_", "")


def plotAt(xy):
	return GC.getMap().plot(xy[0], xy[1])


def check(name, cond, text):
	if cond:
		ST["ok"] += 1
		log("E3 OK %s %s" % (name, text))
	else:
		ST["fail"] += 1
		log("E3 FAIL %s %s" % (name, text))


def counters(tag):
	# 0 proxy pointers normalised (must stay 0), 1 proxies alive, 2 builders alive, 3 created, 4 destroyed
	p = GC.getMap().plot(0, 0)
	c = [p.getDebugVisualInfo(i) for i in range(5)]
	log("E3 counters %s: hits %d proxies %d builders alive %d created %d destroyed %d" % (tag, c[0], c[1], c[2], c[3], c[4]))
	if c[0] != 0:
		ST["fail"] += 1
		log("E3 FAIL proxy-pointer %d proxy pointer(s) reached game code (see Logs\\HorizonsVisualProxies.log)" % c[0])
	if c[2] != c[3] - c[4]:
		ST["fail"] += 1
		log("E3 FAIL builder-balance alive %d != created %d - destroyed %d" % (c[2], c[3], c[4]))
	return c


def layers(p):
	return "%s + [%s, %s]" % (nm(p.getImprovementType()), nm(p.getAdditionalImprovementType(0)), nm(p.getAdditionalImprovementType(1)))


def memory(p, iTeam):
	return "[%s, %s]" % (nm(p.getRevealedAdditionalImprovementType(0, iTeam)), nm(p.getRevealedAdditionalImprovementType(1, iTeam)))


def plotLine(n):
	p = plotAt(PP["sites"][n])
	t = GC.getGame().getActiveTeam()
	log("E3 site %s (%d,%d) %s terrain %s feature %s layers %s memory(active) %s owner %d visible %s" % (n, p.getX(), p.getY(),
		["peak", "hills", "land", "water"][min(3, max(0, int(p.getPlotType())))], GC.getTerrainInfo(p.getTerrainType()).getType(),
		(p.getFeatureType() >= 0 and GC.getFeatureInfo(p.getFeatureType()).getType()) or "-", layers(p), memory(p, t),
		p.getOwner(), p.isVisible(t, False)))


def optionOn():
	try:
		return CyGame().isOption(GameOptionTypes.GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS)
	except:
		return False


# ------------------------------------------------------------------------------------------------------- mouse
def _mouseStep(kind, fx, fy, key):
	# a queue step that writes a mouse request for run\mouseserver.py and holds the queue until it is answered (20 s)
	import time
	d = os.path.join(outdir, "mouse")
	if not MHOLD.has_key(key):
		if not os.path.isdir(d):
			os.makedirs(d)
		MSEQ[0] += 1
		base = os.path.join(d, "%03d" % MSEQ[0])
		f = open(base + ".tmp", "w")
		f.write("%s %.4f %.4f\n" % (kind, fx, fy))
		f.close()
		os.rename(base + ".tmp", base + ".req")
		MHOLD[key] = (time.clock() + 20.0, base + ".res")
	tEnd, res = MHOLD[key]
	if os.path.isfile(res):
		txt = open(res).read().strip()
		if txt:
			log("E3 MOUSE %s %s %.3f %.3f: %s" % (key, kind, fx, fy, txt))
			return
	if time.clock() > tEnd:
		log("E3 MOUSE %s %s: no answer within 20 s" % (key, kind))
		return
	_SQ.insert(0, ("call", (_mouseStep, (kind, fx, fy, key))))


def mouse(kind, fx, fy, key):
	do(_mouseStep, kind, fx, fy, key)


# ------------------------------------------------------------------------------------------------------- sites
def landOk(p):
	return not (p is None or p.getX() < 0 or p.isWater() or p.isPeak() or p.isCity() or p.getNumUnits() > 0)


def landNeighbours(p):
	n = 0
	for dx in (-1, 0, 1):
		for dy in (-1, 0, 1):
			if dx or dy:
				q = GC.getMap().plot(p.getX() + dx, p.getY() + dy)
				if q is not None and q.getX() >= 0 and not q.isWater():
					n += 1
	return n


def pickPair(cx, cy):
	# r10-bench (copy for rc3, 2026-11-17): pickLand is greedy - its first pick (the nearest, e.g. due east) can block
	# every other neighbour (all within 1 of it), although a pair two apart exists (e.g. north-east + south-east).  On
	# the bench's det map (capital (52,11), sea to the west) that made the setup stop.  Try every pair.
	MAP = GC.getMap()
	cand = []
	for dx in (-1, 0, 1):
		for dy in (-1, 0, 1):
			if dx or dy:
				p = MAP.plot(cx + dx, cy + dy)
				if landOk(p):
					cand.append((p.getX(), p.getY()))
	for i in range(len(cand)):
		for j in range(i + 1, len(cand)):
			a, b = cand[i], cand[j]
			if max(abs(a[0] - b[0]), abs(a[1] - b[1])) >= 2:
				log("E3 setup: two neighbours of the capital two apart found by pair search: %s %s" % (a, b))
				return [a, b]
	return None


def pickLand(cx, cy, dmin, dmax, count, taken, minLand):
	MAP = GC.getMap()
	cand = []
	for dx in range(-dmax, dmax + 1):
		for dy in range(-dmax, dmax + 1):
			d = max(abs(dx), abs(dy))
			if d < dmin:
				continue
			p = MAP.plot(cx + dx, cy + dy)
			if landOk(p) and landNeighbours(p) >= minLand:
				cand.append((d, abs(dy), dx, p.getX(), p.getY()))
	cand.sort()
	out = []
	for c in cand:
		xy = (c[3], c[4])
		ok = True
		for t in taken + out:
			if max(abs(t[0] - xy[0]), abs(t[1] - xy[1])) < 2:
				ok = False
				break
		if ok:
			out.append(xy)
			if len(out) == count:
				return out
	return None


def findWater(cx, cy, taken):
	MAP = GC.getMap()
	best = None
	for dx in range(-9, 10):
		for dy in range(-9, 10):
			p = MAP.plot(cx + dx, cy + dy)
			if p is None or p.getX() < 0 or not p.isWater() or p.isLake() or p.getNumUnits() > 0:
				continue
			if (p.getX(), p.getY()) in taken:
				continue
			d = max(abs(dx), abs(dy))
			if d >= 2 and (best is None or d < best[0]):
				best = (d, p.getX(), p.getY())
	if best is None:
		return None
	return (best[1], best[2])


def findFar(cx, cy, taken):
	MAP = GC.getMap()
	for d in (9, 10, 8, 11):
		for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d), (d, d), (-d, -d), (d, -d), (-d, d)):
			p = MAP.plot(cx + dx, cy + dy)
			if p is None or p.getX() < 0 or p.isWater() or p.isPeak() or p.isCity() or p.getOwner() >= 0:
				continue
			q = MAP.plot(p.getX() + 1, p.getY())
			if q is None or q.isWater() or q.isPeak():
				continue
			if (p.getX(), p.getY()) not in taken:
				return (p.getX(), p.getY())
	return None


def clearPlot(p, plotType):
	p.clearImprovements()
	if p.getPlotType() != plotType:
		p.setPlotType(plotType, True, True)
	if plotType != PlotTypes.PLOT_OCEAN and p.getTerrainType() != T("TERRAIN_GRASSLAND"):
		p.setTerrainType(T("TERRAIN_GRASSLAND"), True, True)
	if p.getFeatureType() >= 0:
		p.setFeatureType(-1, 0)
	if p.getBonusType(-1) >= 0:
		p.setBonusType(-1)


def findFarFrom(cx, cy, others, dmin):
	# decision 40 / D4a: an unowned land plot (with a land neighbour east for the fog unit) at least dmin plots from
	# every other site and from the capital, searched outward from the capital
	MAP = GC.getMap()
	for d in range(8, 19):
		for dx in range(-d, d + 1):
			for dy in (-d, d):
				for ex, ey in ((dx, dy), (dy, dx)):
					p = MAP.plot(cx + ex, cy + ey)
					if p is None or p.getX() < 0 or p.isWater() or p.isPeak() or p.isCity() or p.getOwner() >= 0 or p.getNumUnits() > 0:
						continue
					q = MAP.plot(p.getX() + 1, p.getY())
					if q is None or q.getX() < 0 or q.isWater() or q.isPeak():
						continue
					ok = True
					for o in others:
						if max(abs(o[0] - p.getX()), abs(o[1] - p.getY())) < dmin:
							ok = False
							break
					if ok:
						return (p.getX(), p.getY())
	return None


def kfmOverrides():
	# K1 (decision 40): the art defines the game loaded for the overridden types must have NO KFM and the override's
	# model, else the exe crashes drawing their KFM-less static models.  This DLL's Python has no getKFM()
	# (CvArtInfoAsset exposes getButton / getPath only), so the check reads the art-define files the game loaded:
	# the core file, then every module file in folder order; a later definition replaces an earlier one.
	import re
	gfx = os.path.dirname(cfg["scenario"])
	ovp = os.path.join(gfx, "artdefine_overrides.tsv")
	mod = os.path.normpath(os.path.join(gfx, "..", "..", "..", "..", ".."))
	try:
		lines = open(ovp, "r").readlines()
	except IOError:
		log("E3 K1 no %s - the KFM checks are skipped" % ovp)
		return
	files = [os.path.join(mod, "Assets", "XML", "Art", "CIV4ArtDefines_Improvement.xml")]
	for root, dirs, names in os.walk(os.path.join(mod, "Assets", "Modules")):
		dirs.sort()
		names.sort()
		for n in names:
			if n.endswith("ArtDefines_Improvement.xml"):
				files.append(os.path.join(root, n))
	defs = {}
	for fp in files:
		try:
			raw = open(fp, "r").read()
		except IOError:
			continue
		raw = re.sub(r"(?s)<!--.*?-->", "", raw)
		for m in re.finditer(r"(?s)<ImprovementArtInfo>(.*?)</ImprovementArtInfo>", raw):
			body = m.group(1)
			ty = re.search(r"<Type>\s*([^<\s]+)\s*</Type>", body)
			if not ty:
				continue
			nif = re.search(r"<NIF>([^<]*)</NIF>", body)
			kfm = re.search(r"<KFM>([^<]*)</KFM>", body)
			defs[ty.group(1)] = ((nif and nif.group(1).strip()) or "", (kfm and kfm.group(1).strip()) or "", fp)
	for line in lines:
		p = line.rstrip("\r\n").split("\t")
		if line.startswith("#") or len(p) < 3 or p[0] == "art_define_type":
			continue
		tag, types, nif = p[0], p[1], p[2]
		d = defs.get(tag)
		api = ""
		try:
			ai = CyArtFileMgr().getImprovementArtInfo(tag)
			if hasattr(ai, "getKFM"):
				api = " (art info getKFM: %r)" % ai.getKFM()
		except:
			pass
		if d is None:
			check("K1 kfm-override-%s" % tag, False, "no art define %s in the loaded files" % tag)
			continue
		check("K1 kfm-override-%s" % tag, d[1] == "" and d[0].replace("\\", "/").lower() == nif.replace("\\", "/").lower(),
			"%s: NIF %s, KFM %r (want %s, no KFM) from %s%s" % (types, d[0], d[1], nif, os.path.basename(d[2]), api))


def helperUnit(pl):
	for u in list(pl.units()):
		if not GC.getUnitInfo(u.getUnitType()).isFound() and GC.getUnitInfo(u.getUnitType()).getDomainType() == DomainTypes.DOMAIN_LAND:
			return u
	return None


def grantTechs(types):
	team = GC.getTeam(GC.getPlayer(GC.getGame().getActivePlayer()).getTeam())
	for t in types:
		if t < 0:
			continue
		tech = GC.getImprovementInfo(t).getPrereqTech()
		if tech >= 0 and not team.isHasTech(tech):
			team.setHasTech(tech, True, GC.getGame().getActivePlayer(), False, False)


PLAN = {
	# site: (primary or None, [complementaries in build order])
	"a": ("IMPROVEMENT_FARM", ["IMPROVEMENT_STONE_WATCHTOWER"]),
	"b": ("IMPROVEMENT_MINE", ["IMPROVEMENT_MODERN_WINDMILL", "IMPROVEMENT_STONE_WATCHTOWER"]),
	"c": ("IMPROVEMENT_TOWN", ["IMPROVEMENT_MODERN_WINDMILL"]),
	"d": (None, ["IMPROVEMENT_STONE_WATCHTOWER"]),
	"e": ("IMPROVEMENT_FISHING_BOATS", ["IMPROVEMENT_SEA_MILL"]),
	"f": ("IMPROVEMENT_FARM", ["IMPROVEMENT_WINDMILL"]),
	"g": (None, ["IMPROVEMENT_MODERN_WINDMILL", "IMPROVEMENT_STONE_WATCHTOWER"]),
	"h": ("IMPROVEMENT_MINE", ["IMPROVEMENT_SOLAR_PANELS"]),
	"i": ("IMPROVEMENT_FARM", ["IMPROVEMENT_MODERN_WINDMILL"]),
	"j": ("IMPROVEMENT_FARM", ["IMPROVEMENT_GROUNDWATER_WELL"]),
}
# layer table v2 (decision 24 item 1): the side homes CW / CE, with batch GL's Types; used only when they are loaded
PLAN_GL = {
	"j": ("IMPROVEMENT_FARM", ["IMPROVEMENT_GROUNDWATER_WELL", "IMPROVEMENT_HZ_APIARY"]),
	"k": ("IMPROVEMENT_MINE", ["IMPROVEMENT_HZ_QANAT", "IMPROVEMENT_HZ_PUMPJACK"]),
}
# picture set 2 (decision 36 item 4): site -> (primary, [complementaries], plot type "land" / "hills"); a site is used
# only when every Type it names is loaded (GS / GL batches staged)
SET2 = "lmnopqrstuvwxyzAB"
PLAN_SET2 = {
	"l": (None, ["IMPROVEMENT_SOLAR_PANELS"], "land"),				# solar ALONE: the blanketed tile
	"m": ("IMPROVEMENT_MINE", ["IMPROVEMENT_SOLAR_PANELS"], "hills"),		# the three rungs side by side, each beside a mine
	"n": ("IMPROVEMENT_MINE", ["IMPROVEMENT_HZ_PHOTOVOLTAIC_PARK"], "hills"),
	"o": ("IMPROVEMENT_MINE", ["IMPROVEMENT_HZ_TANDEM_SOLAR_PARK"], "hills"),
	"p": ("IMPROVEMENT_TOWN", ["IMPROVEMENT_SOLAR_PANELS"], "land"),			# town + solar band
	"q": ("IMPROVEMENT_FARM", ["IMPROVEMENT_HZ_AIRBORNE_WIND"], "land"),		# Airborne Wind Station (NW)
	"r": ("IMPROVEMENT_FARM", ["IMPROVEMENT_HZ_WAYSIDE_SHRINE"], "land"),		# compact works models, each beside a primary
	"s": ("IMPROVEMENT_FARM", ["IMPROVEMENT_HZ_WAYSIDE_INN", "IMPROVEMENT_HZ_BROADCAST_MAST"], "land"),	# same-home pair (NW)
	"t": ("IMPROVEMENT_MINE", ["IMPROVEMENT_HZ_PUMPJACK"], "hills"),
	"u": ("IMPROVEMENT_MINE", ["IMPROVEMENT_HZ_SEISMIC_SURVEY"], "hills"),
	"v": ("IMPROVEMENT_MINE", ["IMPROVEMENT_HZ_CARBON_CAPTURE"], "hills"),
	"w": ("IMPROVEMENT_FARM", ["IMPROVEMENT_ARCHEOLOGICAL_SITE"], "land"),
	"x": ("IMPROVEMENT_MINE", ["IMPROVEMENT_FOSSIL_DIG_SITE"], "hills"),
	"y": (None, ["IMPROVEMENT_WINDMILL"], "land"),
	# band stand-ins drawn as the live farm draws its houses: goal S piece + two szExtra pieces SW / SE - do all three show?
	"z": ("IMPROVEMENT_PASTURE", ["IMPROVEMENT_HZ_SHELTERBELT"], "land"),
	"A": ("IMPROVEMENT_FARM", ["IMPROVEMENT_HZ_TERRACES"], "hills"),
	"B": ("IMPROVEMENT_FARM", ["IMPROVEMENT_HZ_HEDGEROWS"], "land"),					# windmill era art on flat land (D3)
}


def placeAll():
	# through the real rules: the refusal code is logged (0 = allowed), the build is done in any case (the drawing is
	# under test, not the rule), and the result is checked
	for n in NAMES:
		p = plotAt(PP["sites"][n])
		prim, comps = PLAN[n]
		if prim:
			p.setImprovementType(T(prim))
		for c in comps:
			ref = p.getPlacementRefusal(T(c))
			p.setImprovementType(T(c))
			log("E3 place %s %s: refusal before %d -> %s" % (n, c, ref, layers(p)))
		got = [p.getAdditionalImprovementType(k) for k in range(2)]
		want = [T(c) for c in comps] + [-1] * (2 - len(comps))
		check("place-%s" % n, got == want and (prim is None or p.getImprovementType() == T(prim)), layers(p))
		v = p.validateLayers()
		check("validate-%s" % n, v.find("MISMATCH") < 0, v.replace("\n", " | ")[:300])
		plotLine(n)


def setup():
	GAME = GC.getGame()
	iP = GAME.getActivePlayer()
	pl = GC.getPlayer(iP)
	MAP = GC.getMap()
	log("E3 map %d x %d; option MAP_MULTIPLE_IMPROVEMENTS %s" % (MAP.getGridWidth(), MAP.getGridHeight(), optionOn()))
	if not optionOn():
		log("E3 the option is OFF: complementary types would be primaries - stop (install core1's option entry)")
		return False
	global NAMES
	gl = [T(x) for k in PLAN_GL.keys() for x in [PLAN_GL[k][0]] + PLAN_GL[k][1]]
	if -1 in gl:
		log("E3 batch GL is not installed: no Apiary on (j), no site (k) - the side homes CW / CE are seen only with the well")
	else:
		PLAN.update(PLAN_GL)
		NAMES = "abcdefghijk"
		log("E3 batch GL installed: (j) gets an Apiary (CE), site (k) mine + Qanat (CW) + Pumpjack (CE)")
	set2 = ""
	for n in SET2:
		prim, comps, kind = PLAN_SET2[n]
		if -1 in [T(x) for x in ([prim] + comps) if x]:
			log("E3 set 2: site (%s) left out - a Type of %s is not loaded" % (n, [prim] + comps))
			continue
		set2 += n
		PLAN[n] = (prim, comps)
	PP["set2"] = set2
	types = []
	for n in NAMES:
		prim, comps = PLAN[n]
		types += [T(x) for x in ([prim] + comps) if x]
	if -1 in types:
		log("E3 a type of the plan is missing from the XML - stop")
		return False
	grantTechs(types)
	sp = pl.getStartingPlot()
	c = pl.initCity(sp.getX(), sp.getY())
	PP["cap"] = (c.getX(), c.getY())
	pl.setCurrentEra(T("C2C_ERA_INDUSTRIAL"))
	S = PP["sites"]
	gi = pickLand(c.getX(), c.getY(), 1, 1, 2, [], 4) or pickLand(c.getX(), c.getY(), 1, 1, 2, [], 0) or pickPair(c.getX(), c.getY())
	if gi is None:
		log("E3 no two land plots next to the capital - stop")
		return False
	S["g"], S["i"] = gi
	rest = pickLand(c.getX(), c.getY(), 3, 7, 8, list(gi), 6) or pickLand(c.getX(), c.getY(), 3, 8, 8, list(gi), 4) or pickLand(c.getX(), c.getY(), 3, 9, 8, list(gi), 0)
	if rest is None:
		log("E3 not seven land plots 3-9 from the capital - stop")
		return False
	for n, xy in zip("abcfhjk", rest):
		S[n] = xy
	taken = [S[n] for n in S.keys()] + [PP["cap"]]
	w = findWater(c.getX(), c.getY(), taken)
	if w is None:
		w = rest[7]
		clearPlot(plotAt(w), PlotTypes.PLOT_OCEAN)
		plotAt(w).setTerrainType(T("TERRAIN_COAST"), True, True)
		log("E3 no sea plot near the capital: (%d,%d) turned into coast" % w)
	S["e"] = w
	d = findFar(c.getX(), c.getY(), taken + [w])
	if d is None:
		log("E3 no far land plot for (d) - stop")
		return False
	S["d"] = d
	set2 = PP["set2"]
	if set2:
		taken2 = [S[n] for n in S.keys()] + [PP["cap"]]
		extra = None
		k = len(set2)
		while k > 0 and extra is None:
			extra = pickLand(c.getX(), c.getY(), 3, 13, k, taken2, 0)
			if extra is None:
				k -= 1
		if extra is None:
			set2 = ""
		else:
			if k < len(set2):
				log("E3 set 2: land for %d of %d sites only - left out: %s" % (k, len(set2), set2[k:]))
			set2 = set2[:k]
			for n, xy in zip(set2, extra):
				S[n] = xy
		PP["set2"] = set2
		NAMES = NAMES + set2
		log("E3 set 2 sites: %s" % " ".join(["%s(%d,%d)" % (n, S[n][0], S[n][1]) for n in set2]))
	# site C: one band water type on a legal tile near the capital - Floating Solar on a lake, else a Wave-Energy
	# Converter on open ocean (their terrain lists, CONTENT_R10.tsv); left out when neither exists or is loaded
	wantC = []
	for ty, terrs in (("IMPROVEMENT_HZ_FLOATING_SOLAR", ("TERRAIN_LAKE", "TERRAIN_LAKE_SHORE")),
			("IMPROVEMENT_HZ_WAVE_CONVERTER", ("TERRAIN_OCEAN", "TERRAIN_OCEAN_POLAR", "TERRAIN_OCEAN_TROPICAL", "TERRAIN_SEA_DEEP",
			"TERRAIN_SEA_DEEP_POLAR", "TERRAIN_SEA_DEEP_TROPICAL"))):
		if T(ty) >= 0:
			wantC.append((ty, [T(x) for x in terrs if T(x) >= 0]))
	usedC = [S[n] for n in S.keys()] + [PP["cap"]]
	for ty, ids in wantC:
		hit = None
		for dd in range(2, 13):
			for dx in range(-dd, dd + 1):
				for dy in (-dd, dd):
					for ex, ey in ((dx, dy), (dy, dx)):
						q = MAP.plot(c.getX() + ex, c.getY() + ey)
						if hit is None and q is not None and q.getX() >= 0 and q.isWater() and q.getTerrainType() in ids and q.getNumUnits() == 0:
							ok = True
							for o in usedC:
								if max(abs(o[0] - q.getX()), abs(o[1] - q.getY())) < 2:
									ok = False
							if ok:
								hit = (q.getX(), q.getY())
			if hit is not None:
				break
		if hit is not None:
			S["C"] = hit
			PLAN["C"] = (None, [ty])
			NAMES = NAMES + "C"
			log("E3 set 2: site (C) %s on %s at (%d,%d)" % (ty, GC.getTerrainInfo(MAP.plot(hit[0], hit[1]).getTerrainType()).getType(), hit[0], hit[1]))
			break
	if "C" not in NAMES:
		log("E3 set 2: no lake / open-ocean tile within 12 of the capital (or the types are not loaded) - no water band site")
	# D4a (decision 40): (d) at least 8 plots from every other site and from the capital, chosen after all of them
	others = [S[n] for n in S.keys() if n != "d"] + [PP["cap"]]
	near = [n for n in S.keys() if n != "d" and max(abs(S[n][0] - S["d"][0]), abs(S[n][1] - S["d"][1])) < 8]
	if near:
		d2 = findFarFrom(c.getX(), c.getY(), others, 8)
		if d2 is None:
			log("E3 D4: (d) %s is within 8 of %s and no better plot was found - D4 may not fog" % (S["d"], near))
		else:
			log("E3 D4: (d) moved from %s to %s (was within 8 of %s)" % (S["d"], d2, near))
			S["d"] = d2
	for n in "acfgij":
		clearPlot(plotAt(S[n]), PlotTypes.PLOT_LAND)
	for n in "bhk":
		clearPlot(plotAt(S[n]), PlotTypes.PLOT_HILLS)
	clearPlot(plotAt(S["d"]), PlotTypes.PLOT_LAND)
	plotAt(S["d"]).setFeatureType(T("FEATURE_FOREST"), 0)
	plotAt(S["e"]).clearImprovements()
	for n in "abcefghijk":
		plotAt(S[n]).setOwner(iP)
	for n in PP["set2"]:
		clearPlot(plotAt(S[n]), (PLAN_SET2[n][2] == "hills" and PlotTypes.PLOT_HILLS) or PlotTypes.PLOT_LAND)
		plotAt(S[n]).setOwner(iP)
	if "C" in NAMES:
		plotAt(S["C"]).clearImprovements()
		plotAt(S["C"]).setOwner(iP)
	c.setPopulation(12)		# every plot of the capital's radius worked: (g) and (i)
	# the fog unit beside (d), the P7 unit
	u = helperUnit(pl)
	if u is None:
		u = pl.initUnit(T("UNIT_WARRIOR"), c.getX(), c.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
	PP["fogunit"] = u.getID()
	u.setXY(S["d"][0] + 1, S["d"][1], False, True, False)
	u2 = pl.initUnit(u.getUnitType(), c.getX(), c.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
	PP["p7unit"] = u2.getID()
	PP["p7from"] = None
	for dx, dy in ((-1, 0), (0, -1), (1, 0), (-1, -1), (1, -1), (0, 1), (-1, 1), (1, 1)):
		q = MAP.plot(S["b"][0] + dx, S["b"][1] + dy)
		if landOk(q) and (q.getX(), q.getY()) not in [S[n] for n in S.keys()]:
			PP["p7from"] = (q.getX(), q.getY())
			break
	placeAll()
	kfmOverrides()
	f = open(SITES, "w")
	for n in NAMES:
		f.write("%s %d %d\n" % (n, S[n][0], S[n][1]))
	f.close()
	log("E3 sites: %s; written to %s" % (" ".join(["%s(%d,%d)" % (n, S[n][0], S[n][1]) for n in NAMES]), SITES))
	return True


def readSites():
	global NAMES
	names = ""
	for line in open(cfg.get("scn_sites", SITES), "r").readlines():
		p = line.split()
		if len(p) == 3:
			PP["sites"][p[0]] = (int(p[1]), int(p[2]))
			names += p[0]
	NAMES = names		# the sites of the game that was saved (k only when batch GL was installed)


# ------------------------------------------------------------------------------------------------------- steps
def _noUnits():
	pl = GC.getPlayer(GC.getGame().getActivePlayer())
	for u in list(pl.units()):
		if GC.getUnitInfo(u.getUnitType()).isFound():
			u.getGroup().setActivityType(ActivityTypes.ACTIVITY_SLEEP)
	CyInterface().clearSelectionList()


def _expectDrawn(tag):
	# every site that shows a complementary must have that many proxy builders: counted from the active team's memory
	t = GC.getGame().getActiveTeam()
	n = 0
	for k in NAMES:
		p = plotAt(PP["sites"][k])
		for s in range(2):
			if p.getRevealedAdditionalImprovementType(s, t) >= 0:
				n += 1
	c = counters(tag)
	check("drawn-%s" % tag.replace(" ", "-"), c[2] >= n, "builders alive %d, remembered complementaries on the sites %d" % (c[2], n))


def _era(name):
	GAME = GC.getGame()
	iP = GAME.getActivePlayer()
	c0 = counters("before era")
	GAME.setAIAutoPlay(iP, 1)		# no era popup for the human player during the picture run
	GC.getPlayer(iP).setCurrentEra(T(name))
	GAME.setAIAutoPlay(iP, 0)
	log("E3 D3 owner era now %s" % name)
	counters("after era %s" % name)


def _moveFogUnit(toCapital):
	GAME = GC.getGame()
	iP = GAME.getActivePlayer()
	u = GC.getPlayer(iP).getUnit(PP["fogunit"])
	S = PP["sites"]
	GAME.setAIAutoPlay(iP, 1)
	if toCapital:
		u.setXY(PP["cap"][0], PP["cap"][1], False, True, False)
	else:
		u.setXY(S["d"][0] + 1, S["d"][1], False, True, False)
	GAME.setAIAutoPlay(iP, 0)
	plotLine("d")


def _otherTeam():
	me = GC.getGame().getActiveTeam()
	for i in range(GC.getMAX_PC_TEAMS()):
		if i != me and GC.getTeam(i).isAlive():
			return i
	return -1


def _fogSetup():
	# team 1 sees (d) once (reveal copies the truth into ITS memory), then (d) is hidden from it again
	p = plotAt(PP["sites"]["d"])
	o = _otherTeam()
	PP["other"] = o
	if o >= 0:
		p.setRevealed(o, True, False, -1)
		log("E3 D4 team %d memory of (d) after it saw it: %s (truth %s)" % (o, memory(p, o), layers(p)))


def _removeFogged():
	p = plotAt(PP["sites"]["d"])
	t = GC.getGame().getActiveTeam()
	WT = T("IMPROVEMENT_STONE_WATCHTOWER")
	p.removeAdditionalImprovementType(WT)
	check("D4a fog-memory-kept", p.getRevealedAdditionalImprovementType(0, t) == WT and p.getAdditionalImprovementType(0) == -1,
		"truth %s, active team remembers %s" % (layers(p), memory(p, t)))
	o = PP.get("other", -1)
	if o >= 0:
		check("D4b other-team-memory", p.getRevealedAdditionalImprovementType(0, o) == WT,
			"team %d (does not see the plot) remembers %s" % (o, memory(p, o)))
	plotLine("d")


def _seenAgain():
	p = plotAt(PP["sites"]["d"])
	t = GC.getGame().getActiveTeam()
	check("D4c seen-again-forgets", p.getRevealedAdditionalImprovementType(0, t) == -1, "active team remembers %s" % memory(p, t))
	counters("D4 seen again")


def _pillageOnce(k):
	# decision 36: a pillaged complementary follows its own ImprovementPillage chain (INTENDED); a place whose pillage
	# target is no complementary Type empties (core2 step 7).  The expectation is computed from the XML.
	p = plotAt(PP["sites"]["b"])
	c0 = counters("before pillage %d" % k)
	before = layers(p)
	old = p.getAdditionalImprovementType(1)
	tgt = -1
	if old >= 0:
		tgt = GC.getImprovementInfo(old).getImprovementPillage()
		if tgt >= 0 and not GC.getImprovementInfo(tgt).isSecondaryLayer():
			tgt = -1
	p.pillageImprovement()
	check("D5 pillage-%d-newest-layer" % k, p.getAdditionalImprovementType(1) == tgt and p.getAdditionalImprovementType(0) == T("IMPROVEMENT_MODERN_WINDMILL"),
		"%s -> %s (expected place 2 = %s)" % (before, layers(p), nm(tgt)))
	c1 = counters("after pillage %d" % k)
	if tgt < 0:
		check("D5 pillage-%d-builder-destroyed" % k, c1[4] > c0[4], "destroyed %d -> %d" % (c0[4], c1[4]))
	else:
		check("D5 pillage-%d-builder-kept" % k, c1[2] == c0[2], "builders alive %d -> %d (the proxy draws the pillage target)" % (c0[2], c1[2]))


def _pillage():
	_pillageOnce(1)


def _p7():
	GAME = GC.getGame()
	iP = GAME.getActivePlayer()
	u = GC.getPlayer(iP).getUnit(PP["p7unit"])
	S = PP["sites"]
	fr = PP.get("p7from") or S["b"]
	GAME.setAIAutoPlay(iP, 1)
	u.setXY(fr[0], fr[1], False, True, False)
	GAME.setAIAutoPlay(iP, 0)
	CyInterface().selectUnit(u, True, False, False)
	u.getGroup().pushMission(MissionTypes.MISSION_MOVE_TO, S["b"][0], S["b"][1], 0, False, True, MissionAITypes.NO_MISSIONAI, u.plot(), u)
	log("E3 D6 unit %d at (%d,%d) selected, ordered onto (b)" % (u.getID(), u.getX(), u.getY()))
	counters("D6 after select + move order")


def _p7where(tag):
	u = GC.getPlayer(GC.getGame().getActivePlayer()).getUnit(PP["p7unit"])
	sid = -1
	try:
		sel = CyInterface().getHeadSelectedUnit()
		if sel is not None and sel.getID() >= 0:
			sid = sel.getID()
	except:
		pass
	log("E3 D6 %s: unit at (%d,%d); head selected unit %d" % (tag, u.getX(), u.getY(), sid))
	counters("D6 %s" % tag)


def _save():
	counters("before save")
	GC.getGame().saveGame(SAVE)
	try:
		sz = os.path.getsize(SAVE)
	except:
		sz = -1
	t = GC.getGame().getActiveTeam()
	f = open(SITES + ".memory", "w")
	for n in NAMES:
		p = plotAt(PP["sites"][n])
		f.write("%s %d %d %d %d\n" % (n, p.getAdditionalImprovementType(0), p.getAdditionalImprovementType(1),
			p.getRevealedAdditionalImprovementType(0, t), p.getRevealedAdditionalImprovementType(1, t)))
	f.close()
	log("E3 D7 saved %s (%d bytes), layers + memory in %s" % (SAVE, sz, SITES + ".memory"))


def _reloadSelf():
	# leave this game to the main menu and load the save in the same process (the hook's own loadfile call);
	# onUpdate retries with the other flag after 60 s, as the hook does
	import time
	f = open(FLAG, "w")
	f.write("reload\n")
	f.close()
	RELOAD["t"] = time.clock()
	RELOAD["tries"] += 1
	log("E3 D7 exitingToMainMenu(%s, %s) with %d proxies alive (teardown of a map with live proxies)" % (SAVE, RELOAD["tries"] % 2 == 0, counters("before teardown")[1]))
	CyInterface().exitingToMainMenu(SAVE, RELOAD["tries"] % 2 == 0)


def onUpdate():
	import time
	if RELOAD["t"] is not None and time.clock() - RELOAD["t"] > 60.0 and RELOAD["tries"] < 4:
		log("E3 D7 no load after 60 s - retry")
		_reloadSelf()


def pictures(prefix, names=None):
	S = PP["sites"]
	for n in (names or NAMES):
		for z, zn in ((ZD, "default"), (ZC, "close")):
			look(S[n][0], S[n][1], z)
			wait(3)
			shot("%s_%s_%s" % (prefix, n, zn))


# screen points (fractions of the 1600x900 client area) at the CLOSE zoom with the camera on a plot (run 1b, probe)
PT_CENTRE = (0.494, 0.433)
PT_NE = (0.6125, 0.25)
PT_NW = (0.405, 0.23)


def _s5Hover(n):
	# the plot under the pointer, as the game's own help text builder sees it (logged for the report)
	try:
		p = plotAt(PP["sites"][n])
		log("E3 S5 hover site %s layers %s" % (n, layers(p)))
	except:
		log("E3 S5 hover log failed")


def queueNew():
	# S5 short queue (r10-bench, 2026-11-17): pictures of sites l m i w x z (lower case names only) + one overview,
	# then the mouse on the bench's own window: hover over the stacked tile (b) and one left click, a frame each.
	S = PP["sites"]
	interface("hideall")
	wait(4)
	look(S["i"][0], S["i"][1], ZC)
	wait(2)
	shot("_throwaway_start", differ=False)
	wait(10)
	pictures("s5", [n for n in "lmiwxz" if n in NAMES])
	look(S["c"][0], S["c"][1], 0.4)
	wait(3)
	shot("s5_overview")
	interface("show")
	wait(3)
	look(S["b"][0], S["b"][1], ZC)
	wait(4)
	mouse("move", 0.5, 0.95, "park0")
	wait(1)
	mouse("move", PT_CENTRE[0], PT_CENTRE[1], "hover_b_centre")
	do(_s5Hover, "b")
	wait(3)
	shot("s5_hover_b", differ=False)
	mouse("lclick", PT_CENTRE[0], PT_CENTRE[1], "lclick_b_centre")
	wait(3)
	shot("s5_click_b", differ=False)
	mouse("move", 0.5, 0.95, "park")
	do(CyInterface().clearSelectionList)
	then_finish("strata_gfx s5 done")


def queueNew_full():
	S = PP["sites"]
	interface("hideall")
	wait(4)
	look(S["i"][0], S["i"][1], ZC)
	wait(2)
	shot("_throwaway_start", differ=False)
	wait(10)
	pictures("d1")
	do(_expectDrawn, "D1 after the camera visited every site")
	look(S["c"][0], S["c"][1], 0.4)
	wait(3)
	shot("d1_overview")
	# D2 animation: (i) worked (turns), (b) not worked (rest pose)
	for n in ("i", "g", "b"):
		look(S[n][0], S[n][1], ZC)
		wait(3)
		shot("d2_%s_frame1" % n, differ=False)
		wait(0.5)
		shot("d2_%s_frame2" % n, differ=False)
		wait(2)
		shot("d2_%s_frame3" % n, differ=False)
	# D3 era
	d3 = ("b", "f", "g") + tuple([n for n in "ly" if n in NAMES])
	for n in d3:
		look(S[n][0], S[n][1], ZC)
		wait(3)
		shot("d3_%s_industrial" % n, differ=False)
	do(_era, "C2C_ERA_ATOMIC")
	wait(3)
	for n in d3:
		look(S[n][0], S[n][1], ZC)
		wait(3)
		shot("d3_%s_atomic" % n, differ=False)
	# D4 fog memory per team
	do(_fogSetup)
	look(S["d"][0], S["d"][1], ZC)
	wait(3)
	shot("d4_d_visible", differ=False)
	do(_moveFogUnit, True)
	wait(3)
	shot("d4_d_fogged")
	do(_removeFogged)
	wait(3)
	shot("d4_d_fogged_removed", differ=False)
	do(_moveFogUnit, False)
	wait(3)
	do(_seenAgain)
	shot("d4_d_seen_again")
	# D5 pillage
	look(S["b"][0], S["b"][1], ZC)
	wait(3)
	shot("d5_b_before", differ=False)
	do(_pillage)
	wait(3)
	shot("d5_b_after_pillage", differ=False)
	do(_pillageOnce, 2)
	wait(3)
	shot("d5_b_after_pillage2", differ=False)
	# D6 selection / moves
	interface("show")
	look(S["b"][0], S["b"][1], ZC)
	wait(2)
	do(_p7)
	wait(4)
	do(_p7where, "after the move order")
	shot("d6_b_unit", differ=False)
	if cfg.get("scn_mouse", "0") == "1":
		for n in "abcg":
			look(S[n][0], S[n][1], ZC)
			wait(3)
			for key, pt in (("centre", PT_CENTRE), ("ne", PT_NE), ("nw", PT_NW)):
				mouse("move", pt[0], pt[1], "hover_%s_%s" % (n, key))
				wait(2.5)
				shot("d6h_%s_%s" % (n, key), differ=False)
			do(counters, "D6 hover %s" % n)
		look(S["b"][0], S["b"][1], ZC)
		wait(3)
		for kind, pt, key in (("lclick", PT_CENTRE, "lclick_b_centre"), ("lclick", PT_NE, "lclick_b_ne"), ("rclick", PT_NW, "rclick_b_nw"),
				("lclick", PT_NW, "lclick_b_nw")):
			mouse(kind, pt[0], pt[1], key)
			wait(3)
			do(_p7where, "after %s" % key)
			shot("d6m_%s" % key, differ=False)
		mouse("move", 0.5, 0.9, "park")
	do(CyInterface().clearSelectionList)
	do(counters, "D6 end")
	# D7: save, leave to the main menu, load it in the same process
	do(_save)
	wait(2)
	do(_reloadSelf)


def afterLoad(tag):
	# the save's layers and memory, compared with what was written before the save; drawn without any call
	readSites()
	t = GC.getGame().getActiveTeam()
	want = {}
	try:
		for line in open(cfg.get("scn_sites", SITES) + ".memory", "r").readlines():
			p = line.split()
			if len(p) == 5:
				want[p[0]] = [int(x) for x in p[1:]]
	except:
		log("E3 D7 no memory file next to the sites file")
	for n in NAMES:
		p = plotAt(PP["sites"][n])
		got = [p.getAdditionalImprovementType(0), p.getAdditionalImprovementType(1),
			p.getRevealedAdditionalImprovementType(0, t), p.getRevealedAdditionalImprovementType(1, t)]
		if want.has_key(n):
			check("D7a %s-layers-and-memory-loaded" % n, got == want[n], "%s, memory %s (saved %s)" % (layers(p), memory(p, t), want[n]))
		plotLine(n)
	counters("D7 %s right after load" % tag)
	interface("hideall")
	wait(4)
	look(PP["sites"]["b"][0], PP["sites"]["b"][1], ZD)
	wait(2)
	shot("_throwaway_load", differ=False)
	wait(10)
	pictures("d7_%s" % tag)
	do(_expectDrawn, "D7 after load and the camera visited every site")
	do(lambda: log("E3 SUMMARY ok %d fail %d" % (ST["ok"], ST["fail"])))


def onStart():
	try:
		GAME = GC.getGame()
		if GAME.isDebugMode():
			GAME.toggleDebugMode()		# debug mode shows the TRUE layers and would hide the fog test
		p0 = GC.getMap().plot(0, 0)
		if not hasattr(p0, "getDebugVisualInfo") or not hasattr(p0, "getRevealedAdditionalImprovementType"):
			log("E3 this is not the rebuilt8-e3 DLL (no getDebugVisualInfo / layer calls) - stop")
			then_finish("strata_gfx: wrong DLL")
			return
		iP = GAME.getActivePlayer()
		if cfg.get("scn_mode", "new") == "afterload":
			afterLoad("run2")
		elif os.path.isfile(FLAG):
			os.remove(FLAG)
			log("E3 D7 the save was loaded in the same process after leaving to the main menu: no crash at the teardown")
			afterLoad("reload")
		else:
			counters("start (new game: no proxy may exist)")
			GAME.setAIAutoPlay(iP, 1)		# every popup of the setup is dropped (CvPlayer::addPopup)
			ok = setup()
			GAME.setAIAutoPlay(iP, 0)
			if not ok:
				then_finish("strata_gfx: setup failed")
				return
			do(_noUnits)
			queueNew()
			return		# no then_finish: the run continues in the reloaded game
	except:
		fail("strata_gfx onStart")
	then_finish("strata_gfx %s done" % cfg.get("scn_mode", "new"))
